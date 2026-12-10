"""Offline fixture and native reference/pair gate for PT3A.1."""
import argparse,json,zipfile
from pathlib import Path
import selection_loop as s
import industry_session as session
from industry_policy import perceive,decide,COMMANDS
import tile_observation

TRANSFER_SHA="034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280"


def fixture(path):
    s.require(s.sha(path.read_bytes())==TRANSFER_SHA,"wrong transfer archive")
    steps=session.route();names=s.image_names(steps);log=[];history=();previous=None
    with zipfile.ZipFile(path) as z:
        s.require(z.testzip() is None,"archive integrity")
        def get(n):return z.read("tile-A/"+n)
        manifest=json.loads(get("manifest.json"));s.require(manifest["steps"]==s.normalized(steps),"reference schedule")
        images=json.loads(get("report.json"))["screenshots"]
        for name in names:s.require(s.sha(get(name))==images[name],"reference image identity")
        for i,end in enumerate(session.ENDS,1):
            png=get(names[end]);view=perceive(png);cmd=decide(view,history,previous)
            s.require(cmd==(COMMANDS+("STOP",))[i-1],"fixture command differs: "+str(i))
            log.append(dict(stage=i,replay_frames=sum(a["frames"] for a in steps[:end]),screenshot_sha256=s.sha(png),history=list(history),view=view,command=cmd))
            if cmd!="STOP":history+=(cmd,);previous=view
        scalar=json.loads(get("telemetry-report.json"))["observations"]
        tiles=[{k:v if k=="checkpoint" else int(v) for k,v in r.items()} for r in s.csv_rows(get("tiles.csv"))]
        outcome=tile_observation.evaluate(tiles,scalar,manifest["steps"])
        s.require(outcome==json.loads(get("tile-report.json")),"reference delivery verdict")
        streams={n:get(n) for n in ("inputs.csv","telemetry.csv","telemetry-report.json","events.json","tiles.csv","tile-report.json")}
    return dict(status="INDUSTRY_FIXTURE_VALID",native_executed=False,frames=3426,decisions=log,retrospective_outcome=outcome),images,streams


def verify(path,root=None,trial=None):
    result,images,streams=fixture(path)
    if root is None:return result
    first=None
    for lane in ((trial,) if trial else ("A","B")):
        runs=list((root/lane).glob("pt3a1-*/pt1-*"));s.require(len(runs)==1,"expected one run: "+lane);r=runs[0]
        v=json.loads((r/"industry-report.json").read_text());s.require(v["status"]=="INDUSTRIAL_OBJECTIVE_VALID" and v["native_session_continuous"] is True and v["final_frame"]==3426 and v["issued"]==list(COMMANDS),"native objective verdict")
        s.require(v["decisions"]==result["decisions"] and v["retrospective_outcome"]==result["retrospective_outcome"],"native decisions/outcome differ")
        s.require(json.loads((r/"final-scenario.json").read_text())==session.route(),"native final schedule")
        for n,expected in streams.items():
            data=(r/n).read_bytes();s.require((json.loads(data)==json.loads(expected) if n.endswith(".json") else data==expected),"reference stream differs: "+n)
        s.require(json.loads((r/"report.json").read_text())["screenshots"]==images,"reference image report differs")
        for n,h in images.items():s.require(s.sha((r/n).read_bytes())==h,"native image hash differs")
        proc=json.loads((r/"process.json").read_text());s.require(proc["status"]=="EXITED" and proc["returncode"]==0 and proc["reaped"] and proc["cleanup_marker"] and not proc["signals"] and proc["heartbeat_count"]==139 and proc["last_progress"]=={"phase":"replay","frames":3426},"native process gate")
        s.require(len(list(r.glob("decision-*.ready")))==len(session.ENDS) and not (r/"decision.fifo").exists(),"native transport cleanup")
        for entry,end in zip(result["decisions"],session.ENDS):
            s.require((r/f'decision-{entry["stage"]:02d}.ready').read_text()==f'{entry["replay_frames"]} {session.s.image_names(session.route())[end][:-4]}\n',"ready marker mismatch")
        if first:
            for n in (*streams,"decisions.json","industry-report.json","final-scenario.json"):
                s.require((first/n).read_bytes()==(r/n).read_bytes(),"pair stream differs: "+n)
        first=r
    result.update(status="INDUSTRY_REFERENCE_MATCHED" if trial else "INDUSTRY_PAIR_MATCHED",native_executed=True)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("archive",type=Path);p.add_argument("--output-root",type=Path);p.add_argument("--trial",choices=["A"]);a=p.parse_args()
    try:
        s.require(a.output_root is not None or a.trial is None,"trial requires output root")
        print(json.dumps(verify(a.archive,a.output_root,a.trial),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:print("REFUSED: "+str(exc));return 1
    return 0

if __name__=="__main__":raise SystemExit(main())
