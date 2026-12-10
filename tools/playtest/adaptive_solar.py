"""PT3A.5 bounded observation-driven solar settling, with two capture timings."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import bootstrap_session as b
import bootstrap_policy as p
import selection_loop as s
from continuous_selection import send, VERSION

TIMINGS={"short":6,"late":42}
POLL=12
PRESS_END=588
MAX_FRAMES=702
MAX_DECISIONS=18


def prefix(timing):
    steps=b.route()
    steps[-1]=dict(steps[-1],frames=TIMINGS[timing])
    return steps


class Planner:
    """Only current PNG, own command history and prior visible cursor enter decisions."""
    def __init__(self,timing):
        self.full=prefix(timing);self.steps=self.full[:5];self.history=()
        self.previous=None;self.anchor=None;self.streak=0;self.log=[]

    def observe(self,png):
        i=len(self.log)+1;frame=sum(x["frames"] for x in self.steps)
        s.require(i<=MAX_DECISIONS and frame<=MAX_FRAMES,"decision budget exhausted")
        v=p.perceive(png);extra=[];n=len(self.history)
        if n<len(p.COMMANDS):
            cmd=p.decide(v,self.history,self.previous);confirmed=None
            if cmd!="ABORT":
                s.require(cmd==p.COMMANDS[n],"unexpected early command")
                extra=self.full[b.ENDS[n]:b.ENDS[n+1]]
                if cmd=="PLACE":self.anchor=v["cursor"]
        else:
            # No more non-neutral input is permitted after the single placement.
            confirmed=p.decide(v,p.COMMANDS,{"cursor":self.anchor})=="STOP"
            self.streak=self.streak+1 if confirmed else 0
            if self.streak>=2:cmd="STOP"
            elif i<MAX_DECISIONS and frame+POLL<=MAX_FRAMES:
                cmd="WAIT";extra=[dict(label=f"solar_poll_{i:02d}",frames=POLL,keys=[])]
            else:cmd="ABORT"
        self.log.append(dict(stage=i,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(self.history),view=v,confirmed=confirmed,consecutive_confirmations=self.streak,command=cmd))
        if extra:self.steps=self.steps+extra;self.history+=(cmd,)
        self.previous=v
        return cmd


def hook(timing):
    text=b.hook();old='label="place_solar_release",frames=60,mask=0'
    s.require(text.count(old)==1,"unexpected release hook")
    text=text.replace(old,f'label="place_solar_release",frames={TIMINGS[timing]},mask=0')
    text=text.replace('#route_commands+1,"decision budget exhausted"',f'{MAX_DECISIONS},"decision budget exhausted"')
    old='''    if decision==#route_commands+1 then
        assert(cmd=="STOP","expected terminal stop")
        finish("REPLAY_COMPLETE","bootstrap observation complete");return
    end'''
    new='''    if decision>#route_commands then
        if cmd=="STOP" then
            assert(decision>=#route_commands+2,"premature stop")
            finish("REPLAY_COMPLETE","adaptive solar confirmed");return
        end
        assert(cmd=="WAIT" and decision<18 and total+12<=702,"settle budget exhausted")
        table.insert(Cfg.steps,{label=string.format("solar_poll_%02d",decision),frames=12,mask=0})
        return
    end'''
    s.require(text.count(old)==1,"unexpected terminal hook")
    return text.replace(old,new)


def install(run,m,timing):
    b.install(run,m)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    old=b.hook();s.require(s.sha(engine.encode())==m["engine_sha256"] and engine.count(old)==1,"unexpected generated bootstrap engine")
    engine=engine.replace(old,hook(timing),1)
    m["engine_sha256"]=s.sha(engine.encode());m["interactive_transport"]=7;m["settle_timing"]=timing
    (run/"run.lua").write_text(config+"\n"+engine);s.write_json(run/"manifest.json",m)


def control(run,stop,state,deadline,timing):
    planner=Planner(timing);state.update(steps=planner.steps,decisions=planner.log)
    try:
        for i in range(1,MAX_DECISIONS+1):
            request=run/f"decision-{i:02d}.ready"
            while not request.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError("native decision request missing")
            now=time.monotonic();frame=sum(x["frames"] for x in planner.steps);name=s.image_names(planner.steps)[-1]
            s.require(request.read_text()==f"{frame} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f:png=f.read(1024*1024+1)
            cmd=planner.observe(png);s.write_json(run/"decisions.json",planner.log)
            send(run/"decision.fifo",i,cmd,stop,min(deadline,now+5))
            state.update(steps=planner.steps,issued=list(planner.history))
            if cmd=="STOP":state["selected"]=True;return
            if cmd=="ABORT":state["error"]="visual settling not confirmed within budget";return
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state["error"]=str(exc)


def check_plan(steps,timing,log):
    s.require(steps[:21]==prefix(timing),"wrong initial route")
    tail=steps[21:]
    s.require(all(x==dict(label=f"solar_poll_{i:02d}",frames=POLL,keys=[]) for i,x in enumerate(tail,9)),"nonneutral or malformed settling suffix")
    total=sum(x["frames"] for x in steps)
    s.require(total<=MAX_FRAMES and len(log)==9+len(tail) and len(tail)>=1,"settling budget/count mismatch")
    s.require([x["command"] for x in log]==list(p.COMMANDS)+["WAIT"]*len(tail)+["STOP"],"settling command history mismatch")
    s.require(log[-2]["confirmed"] is True and log[-1]["confirmed"] is True and log[-1]["consecutive_confirmations"]==2,"missing consecutive visual confirmations")
    if timing=="short":s.require(log[8]["confirmed"] is False,"short lane did not exercise unconfirmed observation")
    return total


def execute(runner,rom,validation,parent,output,timing):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    ref=s.parent_prefix(parent)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt3a5-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,prefix(timing)[:5])
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m,timing)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for path in dirs.values():path.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; generated adaptive solar Lua"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600)
    stop=threading.Event();state={};worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+30,timing),daemon=True)
    worker.start()
    try:process=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=30,stall=10)
    finally:stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",process)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        steps=state["steps"];frames=check_plan(steps,timing,state["decisions"])
        m["steps"]=s.normalized(steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",steps)
        protocol(process,s.BOOT,frames)
        report=pt1.report(run);s.require(not report["errors"],"native trace invalid")
        observation=telemetry.inspect(run,m);s.write_json(run/"telemetry-report.json",observation);s.require(not observation["errors"],"scalar trace invalid")
        s.write_json(run/"events.json",observe_events.derive(observation,m))
        snap=dict(images=report["screenshots"],png=(run/s.image_names(steps)[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=observation["observations"])
        s.check_snapshot(snap,steps);b.check_reference(ref,snap)
        s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="ADAPTIVE_SOLAR_VALID",timing=timing,native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],final_frame=frames,retrospective_outcome=b.check_outcome(snap["rows"]))
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:verdict=dict(status="ADAPTIVE_SOLAR_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"adaptive-report.json",verdict);return verdict


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):a.add_argument("--"+k,type=Path,required=True)
    a.add_argument("--timing",choices=TIMINGS,required=True);args=a.parse_args()
    try:r=execute(args.runner,args.rom,args.validation,args.parent,args.output,args.timing)
    except (OSError,ValueError,KeyError,TypeError) as exc:print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]=="ADAPTIVE_SOLAR_VALID" else 1

if __name__=="__main__":raise SystemExit(main())
