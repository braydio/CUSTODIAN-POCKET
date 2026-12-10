"""PT3A.4 independent native gate and offline visual exemplars."""
import argparse,json,zipfile
from pathlib import Path
import joined_session as j
from joined_policy import perceive,decide,COMMANDS
import selection_loop as s
import tile_observation as tile

TRANSFER_SHA="034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280"


def decisions(read):
    steps=j.route();names=s.image_names(steps);history=();prev=None;log=[]
    for i,end in enumerate(j.ENDS,1):
        png=read(names[end]);v=perceive(png);cmd=decide(v,history,prev)
        s.require(cmd==(COMMANDS+('STOP',))[i-1],"visual decision differs: "+str(i))
        log.append(dict(stage=i,replay_frames=sum(x['frames'] for x in steps[:end]),screenshot_sha256=s.sha(png),history=list(history),view=v,command=cmd))
        if cmd!='STOP':history+=(cmd,);prev=v
    return log


def fixture(parent,transfer):
    ref=j.reference(parent);s.require(s.sha(transfer.read_bytes())==TRANSFER_SHA,"wrong transfer archive")
    with zipfile.ZipFile(parent) as a,zipfile.ZipFile(transfer) as b:
        m=json.loads(b.read('tile-A/manifest.json'));old=['000_initial.png']+[f'{i:03d}_{x["label"]}.png' for i,x in enumerate(m['steps'],1)]
        images=json.loads(b.read('tile-A/report.json'))['screenshots']
        def read(name):
            end=int(name[:3]);png=a.read('A/'+name) if end<=35 else b.read('tile-A/'+old[end+1]);h=ref['images'][name] if end<=35 else images[old[end+1]]
            s.require(s.sha(png)==h,'exemplar image hash mismatch');return png
        log=decisions(read)
        rows=json.loads(b.read('tile-A/telemetry-report.json'))['observations'];tiles=[{k:v if k=='checkpoint' else int(v) for k,v in r.items()} for r in s.csv_rows(b.read('tile-A/tiles.csv'))]
        outcome=tile.evaluate(tiles,rows,m['steps']);s.require(outcome==json.loads(b.read('tile-A/tile-report.json')),'old delivery fixture mismatch')
    return dict(status='JOINED_FIXTURE_VALID',native_executed=False,planned_frames=j.MAX_FRAMES,decisions=log,old_reference_delivery=outcome,scope='accepted extractor prefix and old transfer suffix exemplars; not new suffix native evidence')


def verify(parent,transfer,root=None,trial=None):
    result=fixture(parent,transfer)
    if root is None:return result
    ref=j.reference(parent);steps=j.route();first=None;reports=[]
    from ingest_run import protocol
    import telemetry,observe_events
    for lane in ((trial,) if trial else ('A','B')):
        runs=list((root/lane).glob('pt3a4-*/pt1-*'));s.require(len(runs)==1,'expected one native run: '+lane);r=runs[0]
        read=lambda name:(r/name).read_bytes();obj=lambda name:json.loads(read(name))
        log=decisions(read);v=obj('joined-report.json');m=obj('manifest.json')
        s.require(v['status']=='JOINED_INDUSTRY_VALID' and v['native_session_continuous'] is True and v['final_frame']==j.MAX_FRAMES and v['issued']==list(COMMANDS),'native verdict')
        s.require(v['decisions']==log==obj('decisions.json'),'native decisions differ')
        s.require(obj('final-scenario.json')==steps and m['steps']==s.normalized(steps),'native schedule differs')
        tr=telemetry.inspect(r,m);s.require(tr['status']=='TELEMETRY_VALID' and not tr['errors'] and tr==obj('telemetry-report.json'),'scalar report differs')
        s.require(observe_events.derive(tr,m)==obj('events.json'),'event report differs')
        images=obj('report.json')['screenshots'];s.require(all(s.sha(read(n))==h for n,h in images.items()),'native image hash differs')
        snap=dict(images=images,png=read(s.image_names(steps)[-1]),inputs=s.csv_rows(read('inputs.csv')),rows=tr['observations'])
        s.check_snapshot(snap,steps);s.check_prefix(ref,snap)
        s.require(s.sha(j.TILE_SCHEMA.read_bytes())==j.TILE_SHA,'joined schema identity')
        t=tile.inspect(r,m,j.SCENARIO,tr,j.TILE_SCHEMA);s.require(t['status']=='TRANSFER_SEMANTICS_VALID' and t==obj('tile-report.json'),'tile report differs')
        tiles=[{k:x if k=='checkpoint' else int(x) for k,x in q.items()} for q in s.csv_rows(read('tiles.csv'))]
        outcome=j.check_outcome(snap['rows'],tiles,m['steps']);s.require(outcome==v['retrospective_outcome'],'native outcome differs')
        proc=obj('process.json');protocol(proc,660,j.MAX_FRAMES)
        s.require(len(list(r.glob('decision-*.ready')))==len(j.ENDS) and not (r/'decision.fifo').exists(),'native transport cleanup')
        for entry,end in zip(log,j.ENDS):
            s.require(read(f'decision-{entry["stage"]:02d}.ready').decode()==f'{entry["replay_frames"]} {s.image_names(steps)[end][:-4]}\n','ready marker mismatch')
        if first:
            for n in ('inputs.csv','telemetry.csv','telemetry-report.json','events.json','tiles.csv','tile-report.json','decisions.json','joined-report.json','final-scenario.json'):
                s.require((first/n).read_bytes()==read(n),'pair differs: '+n)
            s.require(json.loads((first/'report.json').read_text())['screenshots']==images,'pair images differ')
        first=r;reports.append(dict(lane=lane,final_screenshot_sha256=log[-1]['screenshot_sha256'],outcome=outcome))
    return dict(status='JOINED_REFERENCE_MATCHED' if trial else 'JOINED_PAIR_MATCHED',native_executed=True,reference_prefix_frames=984,final_frame=j.MAX_FRAMES,runs=reports)


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('transfer',type=Path);a.add_argument('--output-root',type=Path);a.add_argument('--trial',choices=['A']);args=a.parse_args()
    try:
        s.require(args.output_root is not None or args.trial is None,'trial requires output root')
        print(json.dumps(verify(args.parent,args.transfer,args.output_root,args.trial),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print('REFUSED: '+str(exc));return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
