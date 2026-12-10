"""PT2C.5: bounded continuous Storage placement and withheld-response diagnostic."""
import argparse
import json
import os
from pathlib import Path
import threading
import time
import tempfile
import selection_loop as s
from continuous_selection import send
from placement_policy import perceive, decide, COMMANDS

MAX_FRAMES=1068
WALL=30
STALL=10
WAIT_TIMEOUT=5
VERSION="PT1 headless mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 protocol 2"


def install(run,m):
    """Insert bounded rendezvous into the exact generated dense replay."""
    import telemetry
    telemetry.install(run,m,per_frame=True,infrastructure=True)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    s.require(s.sha(engine.encode())==m["engine_sha256"],"generated engine mismatch")
    hook='local function on_keys()\n'
    old='if step>#Cfg.steps then finish("REPLAY_COMPLETE","visual review required");return end'
    new='if step>#Cfg.steps then next_command(string.format("%03d_%s",step-1,s.label));if finished then return end end'
    s.require(engine.count(hook)==engine.count(old)==1,"unknown replay hook")
    engine=engine.replace(hook,(s.HERE/"placement_hook.lua").read_text()+"\n"+hook,1).replace(old,new,1)
    m["scalar_engine_sha256"]=m["engine_sha256"]
    m["engine_sha256"]=s.sha(engine.encode());m["interactive_transport"]=2
    (run/"run.lua").write_text(config+"\n"+engine)
    s.write_json(run/"manifest.json",m)


def extension(index,cmd):
    specs={"RIGHT":("right","RIGHT",18,30),"SELECT":("a","A",18,30),"LEFT":("left","LEFT",6,18),"PLACE":("place","A",18,90)}
    label,key,hold,release=specs[cmd];stem=f"policy_{index:02d}_"
    return [dict(label=stem+label,frames=hold,keys=[key]),dict(label=stem+"release",frames=release,keys=[])]


def control(run,stop,state,deadline,withhold=False):
    steps=s.seed();history=();previous=None;log=[]
    state.update(steps=steps,decisions=log)
    try:
        for index in range(1,7):
            request=run/f"decision-{index:02d}.ready"
            while not request.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError("native decision request missing")
            now=time.monotonic();frame=sum(x["frames"] for x in steps);name=s.image_names(steps)[-1]
            s.require(request.read_text()==f"{frame} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f:png=f.read(1024*1024+1)
            view=perceive(png);cmd=decide(view,history,previous)
            entry=dict(stage=index,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(history),view=view,command=cmd)
            if withhold:
                s.require(index==1 and cmd=="RIGHT","fault requires recognized initial catalogue")
                state["withheld"]=entry;s.write_json(run/"withheld.json",entry);return
            extra=extension(index,cmd) if cmd in COMMANDS else []
            s.require(frame+sum(x["frames"] for x in extra)<=MAX_FRAMES,"frame budget exhausted")
            send(run/"decision.fifo",index,cmd,stop,min(deadline,now+WAIT_TIMEOUT))
            log.append(entry);steps=steps+extra;state.update(steps=steps,issued=list(history))
            s.write_json(run/"decisions.json",log)
            if cmd=="ABORT":state["error"]="visual objective not confirmed";return
            if cmd=="STOP":state["selected"]=True;return
            history=history+(cmd,);previous=view["cursor"];state["issued"]=list(history)
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state["error"]=str(exc)


def check_placement(rows,steps):
    # Independent retrospective gate; no diagnostic field enters perception.
    total=sum(x["frames"] for x in steps)
    s.require(total==1068 and len(rows)==total+1,"unexpected placement length")
    before={"mode":2,"scrap":3,"stone":3,"active_count":2,"store":0,"power_gen":4,"power_used":2,"power_demand":2}
    after={**before,"scrap":0,"stone":1,"active_count":3,"store":1}
    s.require(all(all(r[k]==v for k,v in before.items()) for r in rows[816:961]),"pre-placement state changed")
    changes=[i for i in range(961,total+1) if (rows[i]["scrap"],rows[i]["stone"])!=(rows[i-1]["scrap"],rows[i-1]["stone"])]
    s.require(len(changes)==1 and 961<=changes[0]<=978,"expected exactly one placement debit in press")
    d=changes[0];s.require(all((r["scrap"],r["stone"])==(0,1) for r in rows[d:]),"wrong placement materials")
    nxt=next((i for i in range(d+1,total+1) if rows[i]["tick"]>rows[d]["tick"]),None)
    s.require(nxt is not None and all(all(r[k]==v for k,v in after.items()) for r in rows[nxt:]),"settled placement outcome invalid")
    return dict(debit_frame=d,first_later_tick_frame=nxt,settled=after)


def check_withheld(run,process,state,reference):
    s.require(state.get("withheld") and "error" not in state,"first decision not withheld")
    s.require(process["status"]=="STALL_TIMEOUT" and process["reaped"] and process["returncode"]!=0 and process["last_progress"] in ({"phase":"replay","frames":810},{"phase":"replay","frames":816}) and "SIGTERM" in process["signals"],"withheld watchdog did not stop at first decision")
    s.require((run/"decision-01.ready").read_text()=="816 038_reopen_for_storage_release\n" and len(list(run.glob("decision-*.ready")))==1,"wrong withheld boundary")
    s.require(s.csv_rows((run/"inputs.csv").read_bytes())==reference["inputs"],"withheld input trace differs")
    s.require(all(s.sha((run/name).read_bytes())==h for name,h in reference["images"].items()),"withheld screenshot differs")
    scalars=[{k:v if k=="checkpoint" else int(v) for k,v in row.items()} for row in s.csv_rows((run/"telemetry.csv").read_bytes())]
    s.require(scalars==reference["rows"],"withheld scalar prefix differs")
    s.require(not (run/"decision.fifo").exists(),"FIFO not removed")
    return dict(status="WITHHELD_COMMAND_WATCHDOG_VALID",decision=state["withheld"],last_progress=process["last_progress"],returncode=process["returncode"],signals=process["signals"],cleanup_marker=process["cleanup_marker"],reaped=True,scope="intentional incomplete diagnostic; not gameplay success")


def execute(runner,rom,validation,parent,output,withhold=False):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    reference=s.parent_prefix(parent)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt2c5-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,s.seed())
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():p.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; load generated interactive Lua; runFrame"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600)
    stop=threading.Event();state={};worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+WALL,withhold),daemon=True)
    worker.start()
    try: process=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=WALL,stall=STALL)
    finally: stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",process)
    try:
        if withhold:
            s.require(not worker.is_alive() and s.sha(rom.read_bytes())==s.ROM_SHA,"fault cleanup incomplete")
            verdict=check_withheld(run,process,state,reference);s.write_json(run/"selection-report.json",verdict);return verdict
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        steps=state["steps"];m["steps"]=s.normalized(steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",steps)
        frames=sum(x["frames"] for x in steps);protocol(process,s.BOOT,frames)
        report=pt1.report(run);s.require(not report["errors"],"native trace invalid")
        observation=telemetry.inspect(run,m);s.write_json(run/"telemetry-report.json",observation);s.require(not observation["errors"],"scalar trace invalid")
        s.write_json(run/"events.json",observe_events.derive(observation,m))
        snap=dict(images=report["screenshots"],png=(run/s.image_names(steps)[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=observation["observations"])
        s.check_snapshot(snap,steps);s.check_prefix(reference,snap)
        outcome=check_placement(snap["rows"],steps);s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="CONTINUOUS_PLACEMENT_VALID",native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],final_frame=frames,retrospective_outcome=outcome,scope="one native session; fixed Storage placement; not OS policy isolation")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc: verdict=dict(status="CONTINUOUS_PLACEMENT_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"selection-report.json",verdict);return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--withhold-first",action="store_true",help="intentional incomplete watchdog diagnostic on the first decision")
    a=p.parse_args()
    try:r=execute(a.runner,a.rom,a.validation,a.parent,a.output,a.withhold_first)
    except (OSError,ValueError,KeyError,TypeError) as exc: print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]==("WITHHELD_COMMAND_WATCHDOG_VALID" if a.withhold_first else "CONTINUOUS_PLACEMENT_VALID") else 1

if __name__=="__main__":raise SystemExit(main())
