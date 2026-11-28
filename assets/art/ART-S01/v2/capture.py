#!/usr/bin/env python3
"""ART-S01 capture client for local Scene Composer 2.2 RC1 (stdlib only)."""
import argparse, hashlib, json, re, time
from pathlib import Path, PurePosixPath
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['preflight','review','production','clay','depth'])
    p.add_argument('--port', type=int, default=8766)
    p.add_argument('--prefix', default='', help='Kit path relative to backend project root')
    p.add_argument('--out', type=Path, required=True, help='New evidence directory')
    p.add_argument('--timeout', type=int, default=1800, help='Per-job polling deadline in seconds')
    a=p.parse_args(); prefix=PurePosixPath(a.prefix)
    if prefix.is_absolute() or '..' in prefix.parts: p.error('Use a confined relative prefix')
    if a.out.exists(): p.error('Choose a new output directory')
    base=f'http://127.0.0.1:{a.port}'; http=build_opener(ProxyHandler({}),NoRedirect())
    def request(path, data=None):
        payload=None if data is None else json.dumps(data,allow_nan=False).encode()
        with http.open(Request(base+path,data=payload,headers={'X-Scene-Composer':'1','Content-Type':'application/json'}),timeout=120) as r:
            return r.read()
    def call(tool, **args):
        return json.loads(request('/api/agent/call', {'tool':tool,'arguments':args}))
    def write_json(path,value): path.write_text(json.dumps(value,indent=2)+'\n')
    def download(jid,name,dest):
        data=request(f'/api/render/{jid}/{name}'); dest.write_bytes(data)
        return hashlib.sha256(data).hexdigest()
    a.out.mkdir(parents=True)
    status=json.loads(request('/api/status')); write_json(a.out/'service-status.json',status)
    if a.mode!='preflight' and not status['blenderAvailable']: raise SystemExit('Blender unavailable; install or set BLENDER_BIN on backend.')
    prod=a.mode in ('preflight','production'); states=('powered','unpowered') if a.mode in ('preflight','production','review') else ('powered',)
    for asset in ('warehouse','plant','workshop'):
        for state in states:
            stem=f'prod-{asset}-{state}' if prod else f'review-{asset}-65e-{state}'
            path=str(prefix/(stem+'.json')); scene=call('get_scene',path=path); rev=scene['revision']; m=scene['scene']
            check=call('validate_scene',path=path); bounds=call('analyze_scene',path=path,revision=rev)
            if check['revision']!=rev or not check['valid'] or bounds['counts'].get('frustum-candidate')!=1 or bounds['assetWarnings']:
                raise RuntimeError(f'{path}: preflight rejected')
            item=bounds['items'][0]; size=item['camera']['pixelSize']; bbox=item['bounds']['size']
            if prod and (abs(size[0]-256)>.01 or any(abs(bbox[i]-2)>.001 for i in (0,2)) or m['settings']['width']!=512 or m['settings']['height']!=512 or not m['settings']['transparent'] or m['settings']['ground']):
                raise RuntimeError(f'{path}: production dimensions/flags differ')
            dest=a.out/stem; dest.mkdir(); write_json(dest/'scene.json',m); write_json(dest/'spatial.json',bounds)
            assets=[call('inspect_asset',path=str(prefix/x['path'])) for x in m['assets']]; write_json(dest/'assets.json',assets)
            print(stem, size, flush=True)
            if a.mode=='preflight': continue
            if a.mode in ('clay','depth'):
                job=call('preview_scene',path=path,revision=rev,mode=a.mode,edge=640,engine='cycles',samples=16,depth_near=4,depth_far=10)
            else:
                job=call('render_scene',path=path,revision=rev,engine='cycles',samples=128 if prod else 32)
            jid=job['id']; assert re.fullmatch('[a-f0-9]{32}',jid)
            write_json(dest/'submission.json',job); deadline=time.monotonic()+a.timeout
            while True:
                result=call('render_status',id=jid)
                if result['state']!='running': break
                if time.monotonic()>deadline: raise TimeoutError(f'{jid}: still running; inspect backend before resubmitting')
                time.sleep(2)
            write_json(dest/'status.json',result)
            if result['state']!='done':
                try: download(jid,'blender.log',dest/'blender.log')
                except OSError: pass
                raise RuntimeError(f'{jid}: {result}')
            hashes={name:download(jid,name,dest/name) for name in ('render.png','blender.log')}
            if a.mode=='production': hashes['scene.blend']=download(jid,'scene.blend',dest/'scene.blend')
            if result.get('production'): hashes['production.zip']=download(jid,'production.zip',dest/'production.zip')
            write_json(dest/'sha256.json',hashes)
            if call('get_scene',path=path,summary_only=True)['revision']!=rev or [call('inspect_asset',path=str(prefix/x['path'])) for x in m['assets']]!=assets:
                raise RuntimeError(f'{path}: source changed during capture; do not approve output')

if __name__=='__main__': main()
