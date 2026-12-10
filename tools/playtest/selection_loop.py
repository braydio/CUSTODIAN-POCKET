"""PT2C.3: native decision-driven prefix replays, not a persistent session."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
import time
import zipfile
from menu_perception import menu_view
from storage_policy import recommend

HERE=Path(__file__).resolve().parent
PREFIX_SHA="11b6170bb32e5eb7b3b1a78167863c27e44baef4e093e54e61bb552a2c3c6902"
PARENT_SHA="0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971"
ROM_SHA="1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1"
RUNNER_SHA="3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d"
VALIDATION_SHA="6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0"
PREFIX_STEPS=38
PREFIX_FRAMES=816
BOOT=660
MAX_STAGES=5
MAX_WAITS=2
WALL_SECONDS=120
WAIT_FRAMES=30
KEYS="A B SELECT START RIGHT LEFT UP DOWN R L".split()


def require(ok,message):
    if not ok: raise ValueError(message)


def sha(b): return hashlib.sha256(b).hexdigest()


def write_json(path,data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


def normalized(steps):
    return [dict(label=s["label"],frames=s["frames"],mask=sum(1<<KEYS.index(k) for k in s["keys"])) for s in steps]


def seed():
    raw=(HERE/"scenarios"/"rc35e-first-power-paced.json").read_bytes()
    require(sha(raw)==PREFIX_SHA,"wrong accepted seed scenario")
    s=json.loads(raw)[:PREFIX_STEPS]
    require(len(s)==PREFIX_STEPS and sum(x["frames"] for x in s)==PREFIX_FRAMES and s[-1]["label"]=="reopen_for_storage_release" and not s[-1]["keys"],"invalid seed prefix")
    return s


def image_names(steps):
    return ["000_initial.png"]+[f"{i:03d}_{s['label']}.png" for i,s in enumerate(steps,1)]


def check_snapshot(snap,steps):
    total=sum(s["frames"] for s in steps)
    names=image_names(steps)
    require(set(snap["images"])==set(names),"checkpoint set differs from requested schedule")
    require(sha(snap["png"])==snap["images"][names[-1]],"fresh final screenshot mismatch")
    require(len(snap["inputs"])==total and len(snap["rows"])==total+1,"stage count mismatch")
    require(all(r["relative_frame"]==i and r["emulator_frame"]==(BOOT if i==0 else BOOT+i-1) for i,r in enumerate(snap["rows"])),"stage frame origin mismatch")
    # Native adapter additionally validates every input/mask via ingest_run.
    expected=[(s["label"],s["mask"]) for s in normalized(steps) for _ in range(s["frames"])]
    for i,(r,(label,mask)) in enumerate(zip(snap["inputs"],expected),1):
        require((int(r["relative_frame"]),int(r["emulator_frame"]),int(r["requested_mask"]),int(r["observed_mask"]),r["label"])==(i,BOOT+i-1,mask,mask,label),"stage input alignment")


def check_prefix(previous,current):
    require(current["inputs"][:len(previous["inputs"])]==previous["inputs"],"replayed input prefix differs")
    require(current["rows"][:len(previous["rows"])]==previous["rows"],"replayed scalar prefix differs")
    require(all(current["images"].get(n)==h for n,h in previous["images"].items()),"replayed screenshot prefix differs")


def check_outcome(rows):
    # Separate retrospective evaluator, never used by the policy.
    expected={"mode":2,"scrap":3,"stone":3,"active_count":2,"store":0,"power_gen":4,"power_used":2,"power_demand":2}
    require(all(all(r[k]==v for k,v in expected.items()) for r in rows[PREFIX_FRAMES:]),"selection altered inventory/infrastructure or left build mode")
    return expected


def drive(capture,record=lambda log:None,perception=menu_view,policy=recommend):
    """Each capture is a fresh complete native prefix replay in production.

    Only current decoded screen features and previously executed selection
    commands enter policy. Evidence prefix checks gate replay continuity.
    """
    steps=seed();history=();waits=0;prior=None;log=[];frames_executed=0
    for index in range(1,MAX_STAGES+1):
        snap=capture(steps,index)
        check_snapshot(snap,steps)
        if prior is not None: check_prefix(prior,snap)
        frames=sum(s["frames"] for s in steps);frames_executed+=frames
        view=perception(snap["png"])
        action=policy(view,history)
        log.append({"stage":index,"replay_frames":frames,"screenshot_sha256":sha(snap["png"]),"history":list(history),"view":view,"recommendation":action})
        record(log)
        status=action.get("status")
        if status=="SELECTED":
            require(action.get("keys")==[] and view["context"]=="placement_tool" and view["tool"]=="storage" and view["site"] in ("invalid","place_prompt"),"invalid visible confirmation")
            require(history==("RIGHT","A"),"selection was not achieved by both policy commands")
            outcome=check_outcome(snap["rows"])
            return {"status":"STORAGE_SELECTION_VALID","method":"fresh_verified_prefix_replays","native_session_continuous":False,"decisions":log,"issued":list(history),"neutral_waits":waits,"replay_frames_executed":frames_executed,"final_frame":frames,"retrospective_outcome":outcome,"scope":"selected tool only; no placement, no persistent session or policy sandbox claim"}
        if index==MAX_STAGES: break
        if status=="WAIT":
            require(action.get("keys")==[],"WAIT must be neutral")
            if waits>=MAX_WAITS: break
            waits+=1
            extra=[dict(label=f"policy_{index:02d}_wait",frames=WAIT_FRAMES,keys=[])]
        elif status=="RECOMMEND":
            key=action.get("keys")
            require(action.get("hold_frames")==18 and action.get("release_frames")==30,"unexpected policy timing")
            if key==["RIGHT"]:
                require(history==() and view["context"]=="catalogue" and view["category"]=="factory" and view["highlight"]=="extractor","unexpected navigation")
            elif key==["A"]:
                require(history==("RIGHT",) and view["context"]=="catalogue" and view["category"]=="factory" and view["highlight"]=="storage" and view["readiness"]=="ready","unsafe selection recommendation")
            else: raise ValueError("unsupported policy action")
            extra=[dict(label=f"policy_{index:02d}_{key[0].lower()}",frames=18,keys=key),dict(label=f"policy_{index:02d}_release",frames=30,keys=[])]
            history=history+(key[0],)
        else: raise ValueError("unsupported policy status")
        steps=steps+extra
        prior=snap
    return {"status":"SELECTION_NOT_CONFIRMED","method":"fresh_verified_prefix_replays","decisions":log,"issued":list(history),"neutral_waits":waits,"replay_frames_executed":frames_executed}


def csv_rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def load_stage(run,steps):
    # Existing accepted evidence ingester checks raw reports, masks, engine,
    # protocol and scalar bounds. Never expose its output to policy.
    from ingest_run import ingest
    contract=ingest(run)
    m=json.loads((run/"manifest.json").read_text())
    require(m["steps"]==normalized(steps) and contract["capabilities"]["scalar_profile"]=="infrastructure" and contract["capabilities"]["extension"] is None,"wrong stage schedule/profile")
    t=json.loads((run/"telemetry-report.json").read_text())
    return {"images":contract["lineage"]["screenshots"],"png":(run/image_names(steps)[-1]).read_bytes(),"inputs":csv_rows((run/"inputs.csv").read_bytes()),"rows":t["observations"]}


def parent_prefix(path):
    raw=path.read_bytes();require(sha(raw)==PARENT_SHA,"wrong accepted economy archive")
    names=image_names(seed());prefix="expanded-A/"
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None,"invalid accepted archive")
        m=json.loads(z.read(prefix+"manifest.json"))
        require(m["steps"][:PREFIX_STEPS]==normalized(seed()),"parent schedule mismatch")
        report=json.loads(z.read(prefix+"report.json"))
        images={n:report["screenshots"][n] for n in names}
        png=z.read(prefix+names[-1]);require(sha(png)==images[names[-1]],"parent image hash mismatch")
        return {"images":images,"png":png,"inputs":csv_rows(z.read(prefix+"inputs.csv"))[:PREFIX_FRAMES],"rows":json.loads(z.read(prefix+"telemetry-report.json"))["observations"][:PREFIX_FRAMES+1]}


def execute(runner,rom,validation,parent,output):
    from run_headless import execute as replay
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,expected in ((runner,RUNNER_SHA),(rom,ROM_SHA),(validation,VALIDATION_SHA)):
        require(path.is_file() and sha(path.read_bytes())==expected,"pinned artifact mismatch: "+path.name)
    expected=parent_prefix(parent)
    output.mkdir(parents=True,exist_ok=True)
    root=Path(tempfile.mkdtemp(prefix="pt2c3-",dir=output.resolve()))
    print(root,flush=True)
    deadline=time.monotonic()+WALL_SECONDS
    def capture(steps,index):
        remaining=deadline-time.monotonic()
        require(remaining>=1,"selection wall budget exhausted")
        stage=root/f"stage-{index:02d}";stage.mkdir()
        scenario=stage/"scenario.json";write_json(scenario,steps)
        r=replay(runner,rom,validation,scenario,stage,boot=BOOT,wall=min(20,remaining),stall=min(10,remaining),observe=True,per_frame=True,infrastructure=True)
        require(r["termination"]=="COMPLETED","native stage failed: "+r["termination"])
        runs=[p for p in stage.iterdir() if p.is_dir() and p.name.startswith("pt1-")]
        require(len(runs)==1,"unexpected stage run directory")
        snap=load_stage(runs[0],steps)
        if index==1: check_prefix(expected,snap)
        return snap
    try:
        verdict=drive(capture,lambda log:write_json(root/"decisions.json",log))
        require(time.monotonic()<=deadline,"selection wall budget exhausted")
        require(sha(rom.read_bytes())==ROM_SHA,"source cartridge changed")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        verdict={"status":"SELECTION_GATE_FAILED","error":str(exc)}
    write_json(root/"selection-report.json",verdict)
    return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    try: r=execute(a.runner,a.rom,a.validation,a.parent,a.output)
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True))
    return 0 if r["status"]=="STORAGE_SELECTION_VALID" else 1

if __name__=="__main__":
    raise SystemExit(main())
