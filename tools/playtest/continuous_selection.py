"""PT2C.4: one bounded native replay with screen-driven decision rendezvous."""
import argparse
import errno
import json
import os
from pathlib import Path
import threading
import time
import tempfile
import selection_loop as s
from menu_perception import menu_view
from storage_policy import recommend

MAX_FRAMES=972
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
    engine=engine.replace(hook,(s.HERE/"interactive_hook.lua").read_text()+"\n"+hook,1).replace(old,new,1)
    m["scalar_engine_sha256"]=m["engine_sha256"]
    m["engine_sha256"]=s.sha(engine.encode());m["interactive_transport"]=1
    (run/"run.lua").write_text(config+"\n"+engine)
    s.write_json(run/"manifest.json",m)


def choose(view,history,waits,index):
    a=recommend(view,history);status=a["status"]
    if status=="SELECTED":
        s.require(history==("RIGHT","A") and a["keys"]==[],"premature selection")
        return a,"STOP",[],history,waits
    s.require(index<5,"decision budget exhausted")
    label=f"policy_{index:02d}_"
    if status=="WAIT":
        s.require(waits<2 and a["keys"]==[],"wait budget exhausted")
        return a,"WAIT",[dict(label=label+"wait",frames=30,keys=[])],history,waits+1
    key=a["keys"];s.require(status=="RECOMMEND" and (a["hold_frames"],a["release_frames"])==(18,30),"invalid recommendation")
    s.require((key==["RIGHT"] and history==() and view["context"]=="catalogue" and view["category"]=="factory" and view["highlight"]=="extractor") or (key==["A"] and history==("RIGHT",) and view["context"]=="catalogue" and view["category"]=="factory" and view["highlight"]=="storage" and view["readiness"]=="ready"),"unsafe command")
    return a,key[0],[dict(label=label+key[0].lower(),frames=18,keys=key),dict(label=label+"release",frames=30,keys=[])],history+(key[0],),waits


def send(path,index,cmd,stop,deadline):
    data=f"{index} {cmd}\n".encode("ascii")
    while not stop.is_set() and time.monotonic()<deadline:
        try: fd=os.open(path,os.O_WRONLY|os.O_NONBLOCK)
        except OSError as exc:
            if exc.errno!=errno.ENXIO: raise
            stop.wait(.01);continue
        try: s.require(os.write(fd,data)==len(data),"short command write")
        finally: os.close(fd)
        return
    raise ValueError("command rendezvous timed out")


def control(run,stop,state,deadline):
    steps=s.seed();history=();waits=0;log=[]
    state.update(steps=steps,decisions=log)
    try:
        for index in range(1,6):
            request=run/f"decision-{index:02d}.ready"
            while not request.exists():
                if stop.wait(.01) or time.monotonic()>=deadline: raise ValueError("native decision request missing")
            now=time.monotonic();frame=sum(x["frames"] for x in steps);name=s.image_names(steps)[-1]
            s.require(request.read_text()==f"{frame} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f: png=f.read(1024*1024+1)
            view=menu_view(png);a,cmd,extra,history2,waits2=choose(view,history,waits,index)
            s.require(frame+sum(x["frames"] for x in extra)<=MAX_FRAMES,"frame budget exhausted")
            entry=dict(stage=index,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(history),view=view,recommendation=a)
            send(run/"decision.fifo",index,cmd,stop,min(deadline,now+WAIT_TIMEOUT))
            log.append(entry);steps=steps+extra;history=history2;waits=waits2
            state.update(steps=steps,issued=list(history),neutral_waits=waits)
            s.write_json(run/"decisions.json",log)
            if cmd=="STOP":state["selected"]=True;return
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc: state["error"]=str(exc)


def execute(runner,rom,validation,parent,output):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    reference=s.parent_prefix(parent)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt2c4-",dir=output.resolve()))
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
    stop=threading.Event();state={};worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+WALL),daemon=True)
    worker.start()
    try: process=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=WALL,stall=STALL)
    finally: stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",process)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        steps=state["steps"];m["steps"]=s.normalized(steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",steps)
        frames=sum(x["frames"] for x in steps);protocol(process,s.BOOT,frames)
        report=pt1.report(run);s.require(not report["errors"],"native trace invalid")
        observation=telemetry.inspect(run,m);s.write_json(run/"telemetry-report.json",observation);s.require(not observation["errors"],"scalar trace invalid")
        s.write_json(run/"events.json",observe_events.derive(observation,m))
        snap=dict(images=report["screenshots"],png=(run/s.image_names(steps)[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=observation["observations"])
        s.check_snapshot(snap,steps);s.check_prefix(reference,snap)
        outcome=s.check_outcome(snap["rows"]);s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="CONTINUOUS_SELECTION_VALID",native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],neutral_waits=state["neutral_waits"],final_frame=frames,retrospective_outcome=outcome,scope="one native session; selection only; not OS policy isolation")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc: verdict=dict(status="CONTINUOUS_SELECTION_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"selection-report.json",verdict);return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    try:r=execute(a.runner,a.rom,a.validation,a.parent,a.output)
    except (OSError,ValueError,KeyError,TypeError) as exc: print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]=="CONTINUOUS_SELECTION_VALID" else 1

if __name__=="__main__":raise SystemExit(main())
