"""Offline recovery exemplars and native four-lane acceptance gate."""
import argparse
import json
import zipfile
from pathlib import Path
import adaptive_solar as a
import selection_loop as s

CASES=("short-A","short-B","late-A","late-B")


def fixture(parent):
    ref=s.parent_prefix(parent);results=[]
    with zipfile.ZipFile(parent) as z:
        def read(name):
            png=z.read("expanded-A/"+name);s.require(s.sha(png)==ref["images"][name],"fixture image mismatch");return png
        stale=read("021_place_solar_release.png");ready=read("026_category_factory.png")
        for timing,examples in (("short",[stale]*3+[ready]*2),("late",[ready]*2),("short",[ready,stale,ready,ready])):
            planner=a.Planner(timing)
            for _ in range(8):s.require(planner.observe(read(s.image_names(planner.steps)[-1])) not in ("ABORT","STOP"),"early fixture failed")
            for png in examples:cmd=planner.observe(png)
            s.require(cmd=="STOP","fixture did not recover")
            # Third case explicitly exercises loss of confirmation, not the native short lane.
            if examples[0]==stale or timing=="late":a.check_plan(planner.steps,timing,planner.log)
            results.append(dict(timing=timing,final_frame=sum(x["frames"] for x in planner.steps),decisions=planner.log))
        planner=a.Planner("short")
        for _ in range(8):planner.observe(read(s.image_names(planner.steps)[-1]))
        for _ in range(10):cmd=planner.observe(stale)
        s.require(cmd=="ABORT" and len(planner.log)==18 and sum(x["frames"] for x in planner.steps)==702,"exhaustion fixture failed")
    return dict(status="ADAPTIVE_SOLAR_FIXTURE_VALID",native_executed=False,examples=results,exhaustion=dict(command=cmd,frame=702,decisions=18),scope="archived stale/ready exemplars, synthetic observation ordering; not native timing predictions")


def verify(parent,root=None,case=None):
    if root is None:return fixture(parent)
    ref=s.parent_prefix(parent);reports=[];first={}
    from ingest_run import protocol
    import telemetry,observe_events
    for lane in ((case,) if case else CASES):
        timing=lane.split("-")[0];runs=list((root/lane).glob("pt3a5-*/pt1-*"));s.require(len(runs)==1,"expected one run: "+lane);r=runs[0]
        read=lambda n:(r/n).read_bytes();obj=lambda n:json.loads(read(n))
        planner=a.Planner(timing)
        for i in range(1,a.MAX_DECISIONS+1):
            name=s.image_names(planner.steps)[-1];frame=sum(x["frames"] for x in planner.steps)
            s.require(read(f"decision-{i:02d}.ready").decode()==f"{frame} {name[:-4]}\n","ready marker mismatch")
            cmd=planner.observe(read(name))
            s.require(cmd!="ABORT","recomputed policy refused")
            if cmd=="STOP":break
        s.require(cmd=="STOP","policy not confirmed")
        steps=planner.steps;frames=a.check_plan(steps,timing,planner.log);m=obj("manifest.json");v=obj("adaptive-report.json")
        s.require(m["settle_timing"]==timing and m["interactive_transport"]==7 and m["steps"]==s.normalized(steps) and obj("final-scenario.json")==steps,"schedule mismatch")
        s.require(v["status"]=="ADAPTIVE_SOLAR_VALID" and v["timing"]==timing and v["native_session_continuous"] is True and v["issued"]==list(planner.history) and v["final_frame"]==frames and v["decisions"]==planner.log==obj("decisions.json"),"native verdict differs")
        tr=telemetry.inspect(r,m);s.require(tr["status"]=="TELEMETRY_VALID" and not tr["errors"] and tr==obj("telemetry-report.json"),"scalar report differs")
        s.require(observe_events.derive(tr,m)==obj("events.json"),"events differ")
        images=obj("report.json")["screenshots"];s.require(all(s.sha(read(n))==h for n,h in images.items()),"image hash differs")
        snap=dict(images=images,png=read(s.image_names(steps)[-1]),inputs=s.csv_rows(read("inputs.csv")),rows=tr["observations"])
        s.check_snapshot(snap,steps);a.b.check_reference(ref,snap)
        outcome=a.b.check_outcome(snap["rows"]);s.require(outcome==v["retrospective_outcome"]==a.b.check_outcome(ref["rows"][:649]),"solar outcome differs")
        protocol(obj("process.json"),s.BOOT,frames)
        s.require(len(list(r.glob("decision-*.ready")))==len(planner.log) and not (r/"decision.fifo").exists(),"transport cleanup")
        if timing in first:
            prior=first[timing]
            for n in ("inputs.csv","telemetry.csv","telemetry-report.json","events.json","decisions.json","adaptive-report.json","final-scenario.json"):
                s.require((prior/n).read_bytes()==read(n),"pair differs: "+n)
            s.require(json.loads((prior/"report.json").read_text())["screenshots"]==images,"pair images differ")
        else:first[timing]=r
        reports.append(dict(lane=lane,frames=frames,observations=frames+1,pngs=len(images),markers=len(planner.log),settling=[dict(frame=d["replay_frames"],confirmed=d["confirmed"],command=d["command"]) for d in planner.log[8:]],outcome=outcome))
    return dict(status="ADAPTIVE_SOLAR_LANE_MATCHED" if case else "ADAPTIVE_SOLAR_VARIATION_MATCHED",native_executed=True,reference_prefix_frames=588,runs=reports)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("parent",type=Path);p.add_argument("--output-root",type=Path);p.add_argument("--case",choices=CASES);args=p.parse_args()
    try:
        s.require(args.output_root is not None or args.case is None,"case requires output root")
        print(json.dumps(verify(args.parent,args.output_root,args.case),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print("REFUSED: "+str(exc));return 1
    return 0

if __name__=="__main__":raise SystemExit(main())
