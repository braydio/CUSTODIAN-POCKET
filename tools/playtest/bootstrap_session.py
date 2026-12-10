"""PT3A.2 supervised early solar bootstrap with a neutral settling interval."""
import argparse
import json
import os
from pathlib import Path
import threading
import time
import tempfile
import selection_loop as s
from continuous_selection import send, VERSION
from bootstrap_policy import perceive, decide, COMMANDS

SCENARIO=s.HERE/"scenarios"/"rc35e-first-transfer.json"
SCENARIO_SHA="c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b"
ENDS=(5,7,9,11,13,15,17,19,21)
MAX_FRAMES=648
WALL=30
STALL=10


def route():
    raw=SCENARIO.read_bytes();s.require(s.sha(raw)==SCENARIO_SHA,"wrong transfer route identity")
    steps=json.loads(raw)[:21]
    s.require(steps==s.seed()[:21] and steps[-1]["label"]=="place_solar_release","invalid bootstrap source")
    steps[-1]=dict(steps[-1],frames=60)
    s.require(sum(a["frames"] for a in steps)==MAX_FRAMES and len(ENDS)==len(COMMANDS)+1,"invalid bootstrap route")
    return steps


def hook():
    full=route();specs=[]
    for i,cmd in enumerate(COMMANDS):
        steps=s.normalized(full[ENDS[i]:ENDS[i+1]])
        items=','.join('{label="%s",frames=%d,mask=%d}'%(x['label'],x['frames'],x['mask']) for x in steps)
        specs.append('{command="%s",steps={%s}}'%(cmd,items))
    return 'local route_commands={'+','.join(specs)+'}\n'+'''local decision=0
local function next_command(name)
    emu:setKeys(0)
    decision=decision+1
    assert(decision<=#route_commands+1,"decision budget exhausted")
    local stem=string.format("decision-%02d",decision)
    local f=assert(io.open(Cfg.out.."/"..stem..".tmp","w"))
    assert(f:write(tostring(total)," ",name,"\\n"));assert(f:close())
    assert(os.rename(Cfg.out.."/"..stem..".tmp",Cfg.out.."/"..stem..".ready"))
    local pipe=assert(io.open(Cfg.out.."/decision.fifo","r"))
    local line=pipe:read("*l");pipe:close()
    local seq,cmd=(line or ""):match("^(%d+) ([A-Z_]+)$")
    assert(tonumber(seq)==decision,"wrong decision sequence")
    if cmd=="ABORT" then finish("ERROR","bootstrap observation refused");return end
    if decision==#route_commands+1 then
        assert(cmd=="STOP","expected terminal stop")
        finish("REPLAY_COMPLETE","bootstrap observation complete");return
    end
    local spec=route_commands[decision]
    assert(cmd==spec.command,"unexpected command order")
    for _,entry in ipairs(spec.steps) do table.insert(Cfg.steps,entry) end
end
'''


def install(run,m):
    import telemetry
    telemetry.install(run,m,per_frame=True,infrastructure=True)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    s.require(s.sha(engine.encode())==m["engine_sha256"],"generated engine mismatch")
    target='local function on_keys()\n';old='if step>#Cfg.steps then finish("REPLAY_COMPLETE","visual review required");return end'
    new='if step>#Cfg.steps then next_command(string.format("%03d_%s",step-1,s.label));if finished then return end end'
    s.require(engine.count(target)==engine.count(old)==1,"unknown replay hook")
    m["scalar_engine_sha256"]=m["engine_sha256"]
    engine=engine.replace(target,hook()+"\n"+target,1).replace(old,new,1)
    m["engine_sha256"]=s.sha(engine.encode());m["interactive_transport"]=4
    (run/"run.lua").write_text(config+"\n"+engine);s.write_json(run/"manifest.json",m)


def control(run,stop,state,deadline):
    full=route();steps=full[:5];history=();previous=None;log=[]
    state.update(steps=steps,decisions=log)
    try:
        for index in range(1,len(ENDS)+1):
            request=run/f"decision-{index:02d}.ready"
            while not request.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError("native decision request missing")
            now=time.monotonic();frame=sum(x["frames"] for x in steps);name=s.image_names(steps)[-1]
            s.require(request.read_text()==f"{frame} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f:png=f.read(1024*1024+1)
            view=perceive(png);cmd=decide(view,history,previous)
            expected=COMMANDS[index-1] if index<=len(COMMANDS) else "STOP"
            s.require(cmd in (expected,"ABORT"),"unexpected policy command")
            log.append(dict(stage=index,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(history),view=view,command=cmd))
            s.write_json(run/"decisions.json",log)
            send(run/"decision.fifo",index,cmd,stop,min(deadline,now+5))
            if cmd=="ABORT":state["error"]="visual objective not confirmed";return
            if cmd=="STOP":state["selected"]=True;return
            steps=steps+full[ENDS[index-1]:ENDS[index]];history+=(cmd,);previous=view
            state.update(steps=steps,issued=list(history))
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state["error"]=str(exc)


def check_outcome(rows):
    # Retrospective only. Fixture may check the observed reference up to 626;
    # the native caller separately validates the full 648-frame schedule.
    s.require(len(rows)>=618,"incomplete settled solar observations")
    inv=lambda r:(r["scrap"],r["stone"])
    changes=[i for i in range(491,len(rows)) if inv(rows[i])!=inv(rows[i-1])]
    s.require(inv(rows[490])==(8,8) and len(changes)==2,"unexpected inventory transition count")
    harvest,debit=changes
    s.require(511<=harvest<=522 and 583<=debit<=588,"wrong harvest or placement window")
    s.require(all(inv(r)==(12,8) for r in rows[harvest:debit]) and all(inv(r)==(8,6) for r in rows[debit:]),"wrong material delta")
    keys=("active_count","power_gen","power_used","power_demand","store")
    s.require(all(tuple(r[k] for k in keys)==(0,0,0,0,0) for r in rows[490:debit]),"unexpected infrastructure before placement")
    nxt=next((i for i in range(debit+1,len(rows)) if rows[i]["tick"]>rows[debit]["tick"]),None)
    expected=(1,4,0,0,0)
    s.require(nxt is not None and all(tuple(r[k] for k in keys)==expected and r["mode"]==2 for r in rows[nxt:]),"solar allocation not settled")
    return dict(harvest_frame=harvest,debit_frame=debit,first_later_tick_frame=nxt,settled=dict(zip(keys,expected)),inventory=[8,6])


def check_reference(reference,snap):
    # Compare through the solar press only; new neutral release changes the suffix.
    names=s.image_names(route()[:20]);prefix={"images":{n:reference["images"][n] for n in names},"inputs":reference["inputs"][:588],"rows":reference["rows"][:589]}
    s.check_prefix(prefix,snap)


def execute(runner,rom,validation,parent,output):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    reference=s.parent_prefix(parent)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt3a2-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,route()[:5])
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():p.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; generated interactive bootstrap Lua"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600)
    stop=threading.Event();state={};worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+WALL),daemon=True)
    worker.start()
    try:process=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=WALL,stall=STALL)
    finally:stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",process)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        steps=state["steps"];s.require(steps==route(),"final route differs")
        m["steps"]=s.normalized(steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",steps)
        protocol(process,s.BOOT,MAX_FRAMES)
        report=pt1.report(run);s.require(not report["errors"],"native trace invalid")
        observation=telemetry.inspect(run,m);s.write_json(run/"telemetry-report.json",observation);s.require(not observation["errors"],"scalar trace invalid")
        s.write_json(run/"events.json",observe_events.derive(observation,m))
        snap=dict(images=report["screenshots"],png=(run/s.image_names(steps)[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=observation["observations"])
        s.check_snapshot(snap,steps);check_reference(reference,snap)
        s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="SOLAR_BOOTSTRAP_VALID",native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],final_frame=MAX_FRAMES,retrospective_outcome=check_outcome(snap["rows"]),scope="world-entry seed; fixed visually gated harvest/solar route with neutral settling; no general planner")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:verdict=dict(status="SOLAR_BOOTSTRAP_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"bootstrap-report.json",verdict);return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    try:r=execute(a.runner,a.rom,a.validation,a.parent,a.output)
    except (OSError,ValueError,KeyError,TypeError) as exc:print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]=="SOLAR_BOOTSTRAP_VALID" else 1

if __name__=="__main__":raise SystemExit(main())
