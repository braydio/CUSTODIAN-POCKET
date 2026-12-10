"""PT3A.4 supervised joined world-entry production objective."""
import argparse
import zipfile
import json
import os
from pathlib import Path
import threading
import time
import tempfile
import selection_loop as s
from continuous_selection import send, VERSION
from joined_policy import perceive, decide, COMMANDS
import extractor_session as extractor
import tile_observation
import bootstrap_session as bootstrap

SCENARIO=s.HERE/"scenarios"/"rc35e-joined-transfer.json"
TILE_SCHEMA=s.HERE/"telemetry"/"rc35e.joined-transfer.schema.json"
TILE_SHA="a1f55fac77055fceb27f8eb97ad8c1c02018336e39c0f6c5370d824a629cc0a7"
SCENARIO_SHA="335b158ea5b68b545cdc10711649c2fb61b1ad234e46067924d411a0082a3577"
ENDS=extractor.ENDS+(37,39,41,43,45,47,49,50,52,55,57,59,61,63,65,67,69,71,73,75,77,79,81,83,84)
MAX_FRAMES=3642
WALL=60
STALL=10


EXTRACTOR_SHA="b45f790781537d131e643bb7836310c3e66fbd913bccf1525ef07d6753c9ce4a"


def route():
    raw=SCENARIO.read_bytes();s.require(s.sha(raw)==SCENARIO_SHA,"wrong joined route")
    steps=json.loads(raw)
    s.require(steps==extractor.route()+json.loads(extractor.SCENARIO.read_text())[36:] and len(steps)==84 and sum(a["frames"] for a in steps)==MAX_FRAMES and len(ENDS)==len(COMMANDS)+1,"invalid joined route")
    return steps


def reference(path):
    s.require(s.sha(path.read_bytes())==EXTRACTOR_SHA,"wrong accepted extractor archive")
    with zipfile.ZipFile(path) as z:
        s.require(z.testzip() is None,"invalid extractor ZIP")
        def get(n):return z.read("A/"+n)
        images=json.loads(get("report.json"))["screenshots"]
        for n,h in images.items():s.require(s.sha(get(n))==h,"reference image hash")
        steps=extractor.route();snap=dict(images=images,png=get(s.image_names(steps)[-1]),inputs=s.csv_rows(get("inputs.csv")),rows=json.loads(get("telemetry-report.json"))["observations"])
        s.check_snapshot(snap,steps);extractor.check_outcome(snap["rows"])
        return snap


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
    if cmd=="ABORT" then finish("ERROR","joined observation refused");return end
    if decision==#route_commands+1 then
        assert(cmd=="STOP","expected terminal stop")
        finish("REPLAY_COMPLETE","joined observation complete");return
    end
    local spec=route_commands[decision]
    assert(cmd==spec.command,"unexpected command order")
    for _,entry in ipairs(spec.steps) do table.insert(Cfg.steps,entry) end
end
'''


def install(run,m):
    import telemetry
    telemetry.install(run,m,per_frame=True,infrastructure=True)
    s.require(s.sha(TILE_SCHEMA.read_bytes())==TILE_SHA,"wrong joined tile schema")
    tile_observation.install(run,m,SCENARIO,TILE_SCHEMA)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    s.require(s.sha(engine.encode())==m["engine_sha256"],"generated engine mismatch")
    target='local function on_keys()\n';old='if step>#Cfg.steps then finish("REPLAY_COMPLETE","visual review required");return end'
    new='if step>#Cfg.steps then next_command(string.format("%03d_%s",step-1,s.label));if finished then return end end'
    s.require(engine.count(target)==engine.count(old)==1,"unknown replay hook")
    m["tile_engine_sha256"]=m["engine_sha256"]
    engine=engine.replace(target,hook()+"\n"+target,1).replace(old,new,1)
    m["engine_sha256"]=s.sha(engine.encode());m["interactive_transport"]=6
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


def check_outcome(rows,tiles,steps):
    s.require(len(rows)==MAX_FRAMES+1 and steps==s.normalized(route()),"incomplete joined observations")
    early=extractor.check_outcome(rows[:985])
    delivery=tile_observation.evaluate(tiles,rows,steps)
    s.require(delivery["status"]=="TRANSFER_SEMANTICS_VALID","delivery invalid")
    return dict(bootstrap=early,delivery=delivery)


def execute(runner,rom,validation,parent,output):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    ref=reference(parent)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt3a4-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,route()[:5])
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():p.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; generated interactive joined Lua"))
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
        s.check_snapshot(snap,steps);s.check_prefix(ref,snap)
        tile=tile_observation.inspect(run,m,SCENARIO,observation,TILE_SCHEMA);s.write_json(run/"tile-report.json",tile)
        s.require(tile["status"]=="TRANSFER_SEMANTICS_VALID","tile transfer invalid: "+str(tile))
        tiles=[{k:v if k=="checkpoint" else int(v) for k,v in r.items()} for r in s.csv_rows((run/"tiles.csv").read_bytes())]
        outcome=check_outcome(snap["rows"],tiles,m["steps"]);s.require(outcome["delivery"]==tile,"tile report mismatch")
        s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="JOINED_INDUSTRY_VALID",native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],final_frame=MAX_FRAMES,retrospective_outcome=outcome,scope="world-entry seed; joined fixed visual route; delivery independently verified")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:verdict=dict(status="JOINED_INDUSTRY_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"joined-report.json",verdict);return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    try:r=execute(a.runner,a.rom,a.validation,a.parent,a.output)
    except (OSError,ValueError,KeyError,TypeError) as exc:print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]=="JOINED_INDUSTRY_VALID" else 1

if __name__=="__main__":raise SystemExit(main())
