"""PT3A.2 offline decision exemplars and native prefix/pair validation."""
import argparse,json,zipfile
from pathlib import Path
import bootstrap_session as b
from bootstrap_policy import perceive,decide,COMMANDS
import selection_loop as s


def decisions(read,steps,ends):
    names=s.image_names(steps); history=(); previous=None; log=[]
    for i,end in enumerate(ends,1):
        png=read(names[end]);view=perceive(png);cmd=decide(view,history,previous)
        s.require(cmd==(COMMANDS+('STOP',))[i-1],"visual decision differs: "+str(i))
        log.append(dict(stage=i,replay_frames=sum(x['frames'] for x in steps[:end]),screenshot_sha256=s.sha(png),history=list(history),view=view,command=cmd))
        if cmd!='STOP':history+=(cmd,);previous=view
    return log


def fixture(parent):
    ref=s.parent_prefix(parent);steps=b.route()
    with zipfile.ZipFile(parent) as z:
        # The terminal example is an actual earlier solar confirmation, not a
        # native capture at the new end frame. Do not predict its full PNG hash.
        names=s.image_names(steps);terminal='026_category_factory.png'
        def read(name):
            actual=terminal if name==names[-1] else name
            png=z.read('expanded-A/'+actual);s.require(s.sha(png)==ref['images'][actual],"fixture image mismatch");return png
        log=decisions(read,steps,b.ENDS)
    return dict(status='BOOTSTRAP_FIXTURE_VALID',native_executed=False,terminal_example=terminal,terminal_example_relative_frame=624,planned_final_frame=648,decisions=log,reference_outcome=b.check_outcome(ref['rows'][:627]))


def verify(parent,root=None,trial=None):
    result=fixture(parent)
    if root is None:return result
    ref=s.parent_prefix(parent);steps=b.route();first=None;reports=[]
    for lane in ((trial,) if trial else ('A','B')):
        runs=list((root/lane).glob('pt3a2-*/pt1-*'));s.require(len(runs)==1,'expected one native run: '+lane);r=runs[0]
        read=lambda name:(r/name).read_bytes()
        obj=lambda name:json.loads(read(name))
        log=decisions(read,steps,b.ENDS);v=obj('bootstrap-report.json')
        s.require(v['status']=='SOLAR_BOOTSTRAP_VALID' and v['native_session_continuous'] is True and v['final_frame']==b.MAX_FRAMES and v['issued']==list(COMMANDS),'native verdict')
        s.require(v['decisions']==log==obj('decisions.json'),'native decision log differs')
        s.require(obj('final-scenario.json')==steps and obj('manifest.json')['steps']==s.normalized(steps),'native schedule differs')
        rows=[{k:x if k=='checkpoint' else int(x) for k,x in t.items()} for t in s.csv_rows(read('telemetry.csv'))]
        tr=obj('telemetry-report.json');s.require(tr['status']=='TELEMETRY_VALID' and not tr['errors'] and tr['observations']==rows,'native scalar report differs')
        images=obj('report.json')['screenshots'];s.require(all(s.sha(read(n))==h for n,h in images.items()),'native image hash differs')
        snap=dict(images=images,png=read(s.image_names(steps)[-1]),inputs=s.csv_rows(read('inputs.csv')),rows=rows)
        s.check_snapshot(snap,steps);b.check_reference(ref,snap)
        outcome=b.check_outcome(rows);s.require(outcome==v['retrospective_outcome']==result['reference_outcome'],'native outcome differs')
        proc=obj('process.json');s.require(proc['status']=='EXITED' and proc['returncode']==0 and proc['reaped'] and proc['cleanup_marker'] and not proc['signals'] and proc['heartbeat_count']==46 and proc['last_progress']=={'phase':'replay','frames':648},'native process gate')
        s.require(len(list(r.glob('decision-*.ready')))==9 and not (r/'decision.fifo').exists(),'native transport cleanup')
        for entry,end in zip(log,b.ENDS):
            s.require(read(f'decision-{entry["stage"]:02d}.ready').decode()==f'{entry["replay_frames"]} {s.image_names(steps)[end][:-4]}\n','ready marker mismatch')
        if first:
            for n in ('inputs.csv','telemetry.csv','telemetry-report.json','events.json','decisions.json','bootstrap-report.json','final-scenario.json'):
                s.require((first/n).read_bytes()==read(n),'pair differs: '+n)
            s.require(json.loads((first/'report.json').read_text())['screenshots']==images,'pair images differ')
        first=r;reports.append(dict(lane=lane,final_screenshot_sha256=log[-1]['screenshot_sha256'],outcome=outcome))
    return dict(status='BOOTSTRAP_REFERENCE_MATCHED' if trial else 'BOOTSTRAP_PAIR_MATCHED',native_executed=True,reference_prefix_frames=588,final_frame=648,runs=reports)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parent',type=Path);p.add_argument('--output-root',type=Path);p.add_argument('--trial',choices=['A']);a=p.parse_args()
    try:
        s.require(a.output_root is not None or a.trial is None,'trial requires output root')
        print(json.dumps(verify(a.parent,a.output_root,a.trial),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print('REFUSED: '+str(exc));return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
