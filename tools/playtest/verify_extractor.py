"""Reference-exemplar and native acceptance gates; no predicted new PNG hash."""
import argparse,json,zipfile,io
from pathlib import Path
from PIL import Image
import extractor_session as e
import extractor_policy as p
import selection_loop as s
from menu_perception import REGIONS

TRANSFER_SHA="034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280"


def decisions(read):
    steps=e.route();names=s.image_names(steps);history=();prev=None;log=[]
    for i,end in enumerate(e.ENDS,1):
        png=read(names[end]);v=p.perceive(png);cmd=p.decide(v,history,prev)
        s.require(cmd==(p.COMMANDS+('STOP',))[i-1],"visual decision differs: "+str(i))
        log.append(dict(stage=i,replay_frames=sum(x['frames'] for x in steps[:end]),screenshot_sha256=s.sha(png),history=list(history),view=v,command=cmd))
        if cmd!='STOP':history+=(cmd,);prev=v
    return log


def fixture(bootstrap,economy,transfer):
    e.reference(bootstrap);s.require(s.sha(economy.read_bytes())==s.PARENT_SHA and s.sha(transfer.read_bytes())==TRANSFER_SHA,"wrong exemplar archive")
    names=s.image_names(e.route());exemplars={23:'013_power_category_release.png',29:'029_select_extractor_release.png',31:'031_extractor_left_1_release.png',33:'033_extractor_left_2_release.png',35:'036_settle_after_extractor.png'}
    with zipfile.ZipFile(bootstrap) as a,zipfile.ZipFile(economy) as b,zipfile.ZipFile(transfer) as c:
        def read(name):
            end=int(name[:3])
            if end<=21:return a.read('A/'+name)
            if end==25:return c.read('tile-A/060_belts_group_release.png')
            if end==27:
                # Synthetic UI-only Ready example. Source host rendering was
                # independently checked; this is not a native screenshot.
                im=Image.open(io.BytesIO(b.read('expanded-A/038_reopen_for_storage_release.png'))).convert('RGB')
                ready=Image.open(io.BytesIO(b.read('expanded-A/013_power_category_release.png'))).convert('RGB');box=REGIONS['ready'][0]
                im.paste(ready.crop(box),box[:2]);out=io.BytesIO();im.save(out,format='PNG');return out.getvalue()
            return b.read('expanded-A/'+exemplars[end])
        log=decisions(read)
    # Avoid a cross-Pillow compression hash requirement for synthetic PNG.
    return dict(status='EXTRACTOR_FIXTURE_VALID',native_executed=False,planned_frames=984,synthetic_factory_ready=True,decisions=[dict(stage=d['stage'],replay_frames=d['replay_frames'],command=d['command'],view=d['view']) for d in log])


def verify(bootstrap,economy,transfer,root=None,trial=None):
    result=fixture(bootstrap,economy,transfer)
    if root is None:return result
    ref=e.reference(bootstrap);steps=e.route();first=None;reports=[]
    from ingest_run import protocol
    for lane in ((trial,) if trial else ('A','B')):
        runs=list((root/lane).glob('pt3a3-*/pt1-*'));s.require(len(runs)==1,'expected one native run: '+lane);r=runs[0]
        read=lambda name:(r/name).read_bytes();obj=lambda name:json.loads(read(name))
        log=decisions(read);v=obj('extractor-report.json')
        s.require(v['status']=='EXTRACTOR_BOOTSTRAP_VALID' and v['native_session_continuous'] is True and v['final_frame']==984 and v['issued']==list(p.COMMANDS),'native verdict')
        s.require(v['decisions']==log==obj('decisions.json'),'native decision log differs')
        s.require(obj('final-scenario.json')==steps and obj('manifest.json')['steps']==s.normalized(steps),'native schedule differs')
        rows=[{k:x if k=='checkpoint' else int(x) for k,x in t.items()} for t in s.csv_rows(read('telemetry.csv'))]
        tr=obj('telemetry-report.json');s.require(tr['status']=='TELEMETRY_VALID' and not tr['errors'] and tr['observations']==rows,'native scalar report differs')
        images=obj('report.json')['screenshots'];s.require(all(s.sha(read(n))==h for n,h in images.items()),'native image hash differs')
        snap=dict(images=images,png=read(s.image_names(steps)[-1]),inputs=s.csv_rows(read('inputs.csv')),rows=rows)
        s.check_snapshot(snap,steps);s.check_prefix(ref,snap)
        outcome=e.check_outcome(rows);s.require(outcome==v['retrospective_outcome'],'native outcome differs')
        proc=obj('process.json');protocol(proc,660,984)
        s.require(len(list(r.glob('decision-*.ready')))==16 and not (r/'decision.fifo').exists(),'native transport cleanup')
        for entry,end in zip(log,e.ENDS):
            s.require(read(f'decision-{entry["stage"]:02d}.ready').decode()==f'{entry["replay_frames"]} {s.image_names(steps)[end][:-4]}\n','ready marker mismatch')
        if first:
            for n in ('inputs.csv','telemetry.csv','telemetry-report.json','events.json','decisions.json','extractor-report.json','final-scenario.json'):
                s.require((first/n).read_bytes()==read(n),'pair differs: '+n)
            s.require(json.loads((first/'report.json').read_text())['screenshots']==images,'pair images differ')
        first=r;reports.append(dict(lane=lane,final_screenshot_sha256=log[-1]['screenshot_sha256'],outcome=outcome))
    return dict(status='EXTRACTOR_REFERENCE_MATCHED' if trial else 'EXTRACTOR_PAIR_MATCHED',native_executed=True,reference_prefix_frames=648,final_frame=984,runs=reports)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('bootstrap','economy','transfer'):a.add_argument(k,type=Path)
    a.add_argument('--output-root',type=Path);a.add_argument('--trial',choices=['A']);args=a.parse_args()
    try:
        s.require(args.output_root is not None or args.trial is None,'trial requires output root')
        print(json.dumps(verify(args.bootstrap,args.economy,args.transfer,args.output_root,args.trial),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print('REFUSED: '+str(exc));return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
