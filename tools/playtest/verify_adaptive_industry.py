"""PT3A.6 offline composed exemplars and independent native acceptance."""
import argparse,json,zipfile
from pathlib import Path
import adaptive_industry as c
import selection_loop as s
import tile_observation as tile

CASES=('short-A','short-B','late-A','late-B')


def examples(parent,joined,timing):
    ref,prior=c.reference(parent,timing);s.require(s.sha(joined.read_bytes())==c.JOINED_SHA,'wrong joined archive')
    with zipfile.ZipFile(parent) as a,zipfile.ZipFile(joined) as z:
        p=c.Planner(timing);images={};old=s.image_names(c.route());old_hashes=json.loads(z.read('A/report.json'))['screenshots']
        for name,h in ref['images'].items():images[name]=a.read(prior['root']+name);s.require(s.sha(images[name])==h,'parent image mismatch')
        for _ in prior['log']:cmd=p.observe(images[s.image_names(p.steps)[-1]])
        s.require(cmd=='REOPEN_POWER','fixture handoff refused')
        offset=len(prior['steps'])-21
        for n in range(9,len(c.j.ENDS)):
            end=c.j.ENDS[n];names=s.image_names(p.steps)
            for k in range(len(images),len(names)):
                source=old[k-offset];png=z.read('A/'+source);s.require(s.sha(png)==old_hashes[source],'joined image mismatch');images[names[k]]=png
            cmd=p.observe(images[names[-1]]);s.require(cmd!='ABORT','fixture suffix refused')
        s.require(cmd=='STOP','fixture did not finish');frames=c.check_plan(p.steps,timing,p.log,prior)
        rows=json.loads(z.read('A/telemetry-report.json'))['observations'];tiles=[{k:v if k=='checkpoint' else int(v) for k,v in r.items()} for r in s.csv_rows(z.read('A/tiles.csv'))]
        outcome=tile.evaluate(tiles,rows,s.normalized(c.route()));s.require(outcome==json.loads(z.read('A/tile-report.json')),'old tile outcome mismatch')
    return p,images,dict(timing=timing,frames=frames,pngs=len(images),decisions=len(p.log),decision_log=p.log,old_delivery=outcome)


def fixture(parent,joined):
    return dict(status='ADAPTIVE_INDUSTRY_FIXTURE_VALID',native_executed=False,examples=[examples(parent,joined,t)[2] for t in c.a.TIMINGS],scope='actual adaptive prefix plus prior joined suffix exemplars; suffix timing is not native evidence')


def verify(parent,joined,root=None,case=None):
    if root is None:return fixture(parent,joined)
    s.require(s.sha(joined.read_bytes())==c.JOINED_SHA,'wrong joined archive')
    from ingest_run import protocol
    import telemetry,observe_events
    reports=[];first={}
    for lane in ((case,) if case else CASES):
        timing=lane.split('-')[0];ref,prior=c.reference(parent,timing)
        runs=list((root/lane).glob('pt3a6-*/pt1-*'));s.require(len(runs)==1,'expected one native run: '+lane);r=runs[0]
        read=lambda n:(r/n).read_bytes();obj=lambda n:json.loads(read(n));p=c.Planner(timing)
        for i in range(1,c.MAX_DECISIONS+1):
            frame=sum(x['frames'] for x in p.steps);name=s.image_names(p.steps)[-1]
            s.require(read(f'decision-{i:02d}.ready').decode()==f'{frame} {name[:-4]}\n','marker mismatch')
            cmd=p.observe(read(name));s.require(cmd!='ABORT','native policy refused')
            if cmd=='STOP':break
        s.require(cmd=='STOP','missing terminal stop');frames=c.check_plan(p.steps,timing,p.log,prior);m=obj('manifest.json');v=obj('adaptive-industry-report.json')
        s.require(m['interactive_transport']==8 and m['settle_timing']==timing and m['tile_route_template_sha256']==c.j.SCENARIO_SHA and m['steps']==s.normalized(p.steps) and obj('final-scenario.json')==p.steps,'schedule identity')
        s.require(v['status']=='ADAPTIVE_INDUSTRY_VALID' and v['timing']==timing and v['native_session_continuous'] is True and v['final_frame']==frames and v['issued']==list(p.history) and v['decisions']==p.log==obj('decisions.json'),'native verdict differs')
        tr=telemetry.inspect(r,m);s.require(tr['status']=='TELEMETRY_VALID' and not tr['errors'] and tr==obj('telemetry-report.json'),'scalar report differs')
        s.require(observe_events.derive(tr,m)==obj('events.json'),'events differ')
        images=obj('report.json')['screenshots'];s.require(all(s.sha(read(n))==h for n,h in images.items()),'image hash differs')
        snap=dict(images=images,png=read(s.image_names(p.steps)[-1]),inputs=s.csv_rows(read('inputs.csv')),rows=tr['observations']);s.check_snapshot(snap,p.steps);s.check_prefix(ref,snap)
        s.require(s.sha(c.j.TILE_SCHEMA.read_bytes())==c.j.TILE_SHA,'tile schema identity')
        t=tile.inspect(r,m,c.j.SCENARIO,tr,c.j.TILE_SCHEMA);s.require(t['status']=='TRANSFER_SEMANTICS_VALID' and t==obj('tile-report.json'),'tile report differs')
        tiles=[{k:x if k=='checkpoint' else int(x) for k,x in q.items()} for q in s.csv_rows(read('tiles.csv'))]
        outcome=c.check_outcome(snap['rows'],tiles,m['steps']);s.require(outcome==v['retrospective_outcome'],'outcome differs')
        protocol(obj('process.json'),s.BOOT,frames);s.require(len(list(r.glob('decision-*.ready')))==len(p.log) and not (r/'decision.fifo').exists(),'transport cleanup')
        if timing in first:
            for n in ('inputs.csv','telemetry.csv','telemetry-report.json','tiles.csv','tile-report.json','events.json','decisions.json','adaptive-industry-report.json','final-scenario.json'):
                s.require((first[timing]/n).read_bytes()==read(n),'pair differs: '+n)
            s.require(json.loads((first[timing]/'report.json').read_text())['screenshots']==images,'pair images differ')
        else:first[timing]=r
        reports.append(dict(lane=lane,frames=frames,observations=frames+1,pngs=len(images),markers=len(p.log),outcome=outcome))
    return dict(status='ADAPTIVE_INDUSTRY_LANE_MATCHED' if case else 'ADAPTIVE_INDUSTRY_VARIATION_MATCHED',native_executed=True,reference_prefix_frames=642,runs=reports)


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('joined',type=Path);a.add_argument('--output-root',type=Path);a.add_argument('--case',choices=CASES);args=a.parse_args()
    try:
        s.require(args.output_root is not None or args.case is None,'case requires output root');print(json.dumps(verify(args.parent,args.joined,args.output_root,args.case),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print('REFUSED: '+str(exc));return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
