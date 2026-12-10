"""Fixture/reference comparison for the fixed continuous placement objective."""
import argparse
import json
import zipfile
from pathlib import Path
import placement_session as p
import selection_loop as s
from placement_policy import perceive, decide, COMMANDS


def expected(parent):
    s.require(s.sha(parent.read_bytes())==s.PARENT_SHA,"wrong accepted economy archive")
    steps=s.seed();log=[];history=();previous=None
    with zipfile.ZipFile(parent) as z:
        s.require(z.testzip() is None,"invalid accepted archive")
        prefix="expanded-A/"
        def get(n):return z.read(prefix+n)
        m=json.loads(get("manifest.json"));report=json.loads(get("report.json"));source_steps=m["steps"][:48]
        original=["000_initial.png"]+[f"{i:03d}_{a['label']}.png" for i,a in enumerate(source_steps,1)]
        for i in range(1,7):
            frame=sum(x["frames"] for x in steps);name=original[len(steps)];png=get(name)
            s.require(s.sha(png)==report["screenshots"][name],"reference screenshot mismatch")
            view=perceive(png);cmd=decide(view,history,previous)
            s.require(cmd==(COMMANDS+("STOP",))[i-1],"fixture decision differs")
            log.append(dict(stage=i,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(history),view=view,command=cmd))
            if cmd=="STOP":break
            steps+=p.extension(i,cmd);history+=(cmd,);previous=view["cursor"]
        s.require([(a["mask"],a["frames"]) for a in s.normalized(steps)]==[(a["mask"],a["frames"]) for a in source_steps],"reference masks or timing differ")
        total=sum(a["frames"] for a in steps);names=s.image_names(steps)
        labels={a["label"]:b["label"] for a,b in zip(source_steps,s.normalized(steps))}
        checkpoints={a[:-4]:b[:-4] for a,b in zip(original,names)}
        inputs=[dict(r,label=labels[r["label"]]) for r in s.csv_rows(get("inputs.csv"))[:total]]
        rows=[dict(r,checkpoint=checkpoints.get(r["checkpoint"],r["checkpoint"])) for r in json.loads(get("telemetry-report.json"))["observations"][:total+1]]
        images={new:report["screenshots"][old] for new,old in zip(names,original)}
        for new,old in zip(names,original):s.require(s.sha(get(old))==images[new],"reference image mismatch")
        snap=dict(images=images,inputs=inputs,rows=rows,png=get(original[-1]));s.check_snapshot(snap,steps)
        outcome=p.check_placement(rows,steps)
    return steps,log,snap,outcome


def verify(parent,output=None,trial=None):
    steps,log,ref,outcome=expected(parent)
    result=dict(status="PLACEMENT_FIXTURE_VALID",native_executed=False,frames=1068,observations=len(ref["rows"]),images=len(ref["images"]),decisions=log,retrospective_outcome=outcome)
    if output is None:return result
    for lane in ((trial,) if trial else ("A","B")):
        runs=list((output/lane).glob("pt2c5-*/pt1-*"));s.require(len(runs)==1,"expected one native run: "+lane);r=runs[0]
        verdict=json.loads((r/"selection-report.json").read_text());s.require(verdict["status"]=="CONTINUOUS_PLACEMENT_VALID" and verdict["native_session_continuous"] is True and verdict["final_frame"]==1068 and verdict["issued"]==list(COMMANDS),"native verdict differs")
        s.require(verdict["decisions"]==log and verdict["retrospective_outcome"]==outcome,"native decision/outcome differs")
        s.require(json.loads((r/"final-scenario.json").read_text())==steps,"native schedule differs")
        t=json.loads((r/"telemetry-report.json").read_text());s.require(t["status"]=="TELEMETRY_VALID" and not t["errors"] and t["observations"]==ref["rows"],"native scalar report differs")
        raw=[{k:v if k=="checkpoint" else int(v) for k,v in row.items()} for row in s.csv_rows((r/"telemetry.csv").read_bytes())]
        s.require(raw==ref["rows"] and s.csv_rows((r/"inputs.csv").read_bytes())==ref["inputs"],"native raw streams differ")
        images=json.loads((r/"report.json").read_text())["screenshots"];s.require(images==ref["images"],"native image report differs")
        for name,h in images.items():s.require(s.sha((r/name).read_bytes())==h,"native image hash differs")
        proc=json.loads((r/"process.json").read_text());s.require(proc["status"]=="EXITED" and proc["returncode"]==0 and proc["reaped"] and proc["cleanup_marker"] and not proc["signals"] and proc["heartbeat_count"]==60 and proc["last_progress"]=={"phase":"replay","frames":1068},"native process gate")
        s.require(len(list(r.glob("decision-*.ready")))==6 and not (r/"decision.fifo").exists(),"native rendezvous cleanup")
        if lane=="A":first=r
        else:
            for n in ("decisions.json","selection-report.json","inputs.csv","telemetry.csv","telemetry-report.json","events.json","final-scenario.json"):
                s.require((first/n).read_bytes()==(r/n).read_bytes(),"pair differs: "+n)
    result.update(status="PLACEMENT_REFERENCE_MATCHED" if trial else "PLACEMENT_PAIR_MATCHED",native_executed=True)
    return result


def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("parent",type=Path);a.add_argument("--output-root",type=Path);a.add_argument("--trial",choices=["A"]);args=a.parse_args()
    try:
        s.require(args.output_root is not None or args.trial is None,"trial requires output root")
        print(json.dumps(verify(args.parent,args.output_root,args.trial),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print("REFUSED: "+str(exc));return 1
    return 0

if __name__=="__main__":raise SystemExit(main())
