"""PT3A.8: two adaptive placement boundaries, one continuous industrial objective."""
import argparse, io, json, os, tempfile, threading, time, zipfile
from pathlib import Path
from types import SimpleNamespace
from PIL import Image
import adaptive_extractor as e
from adaptive_extractor import s, c, tile, send, VERSION

PARENT_SHA="176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2"
MAX_FRAMES=3696
MAX_DECISIONS=60
SPLIT=len(e.ep.COMMANDS)
CASES=e.CASES
frames=e.frames
j=c.j
policy=c.policy


class Planner:
    def __init__(self,timing):
        self.timing=timing;self.early=e.Planner(timing);self.steps=self.early.steps
        self.log=[];self.history=();self.previous=None;self.handoff=None;self.terminal=False

    def append(self,cmd,v):
        n=len(self.history)
        s.require(n<len(j.COMMANDS) and cmd==j.COMMANDS[n],"unexpected industry command")
        self.steps=self.steps+j.route()[j.ENDS[n]:j.ENDS[n+1]]
        self.history+=(cmd,);self.previous=v
        s.require(frames(self.steps)<=MAX_FRAMES,"frame budget exhausted")

    def observe(self,png):
        f=frames(self.steps);i=len(self.log)+1
        s.require(not self.terminal and f<=MAX_FRAMES and i<=MAX_DECISIONS,"decision budget/terminal state")
        if self.handoff is None:
            cmd=self.early.observe(png);self.steps=self.early.steps
            entry=dict(self.early.log[-1]);self.history=self.early.history
            if cmd=="STOP":
                v=policy.perceive(png)
                cmd=policy.decide(v,self.history,dict(early={"cursor":self.early.anchor}))
                s.require(cmd=="REOPEN_FACTORY","confirmed extractor handoff refused")
                self.handoff=f
                entry.update(command=cmd,extractor_confirmation=True)
                self.append(cmd,v)
        else:
            v=policy.perceive(png);cmd=policy.decide(v,self.history,self.previous)
            entry=dict(stage=i,replay_frames=f,screenshot_sha256=s.sha(png),history=list(self.history),view=v,command=cmd,phase="industry")
            if cmd not in ("STOP","ABORT"):self.append(cmd,v)
        self.log.append(entry)
        self.terminal=cmd in ("STOP","ABORT")
        return cmd


def lane_root(z,lane):
    names=[n for n in z.namelist() if n.startswith("native/"+lane+"/") and n.endswith("/manifest.json")]
    s.require(len(names)==1,"reference lane missing")
    return names[0].rsplit("/",1)[0]+"/"


def reference(parent,industry,timing):
    base=e.reference(industry)
    s.require(s.sha(parent.read_bytes())==PARENT_SHA,"wrong accepted PT3A.7 archive")
    with zipfile.ZipFile(parent) as z:
        s.require(z.testzip() is None,"invalid extractor archive")
        root=lane_root(z,timing+"-A");get=lambda n:z.read(root+n);obj=lambda n:json.loads(get(n))
        p=e.Planner(timing);log=obj("decisions.json");steps=obj("final-scenario.json")
        for _ in log:cmd=p.observe(get(s.image_names(p.steps)[-1]))
        s.require(cmd=="STOP" and p.log==log and p.steps==steps,"reference decisions differ")
        f=e.check_plan(p,base)
        s.require(f=={"short":942,"late":990}[timing],"reference boundary")
        images=obj("report.json")["screenshots"]
        s.require(all(s.sha(get(n))==h for n,h in images.items()),"reference image hash")
        rows=obj("telemetry-report.json")["observations"];tiles=e.tile_rows(get("tiles.csv"))
        snap=dict(images=images,png=get(s.image_names(steps)[-1]),inputs=s.csv_rows(get("inputs.csv")),rows=rows)
        s.check_snapshot(snap,steps);s.check_prefix(base["snap"],snap)
        s.require(tiles[:e.PRESS+1]==base["tiles"],"reference tile prefix")
        outcome=e.check_outcome(rows,tiles)
        s.require(outcome==obj("adaptive-extractor-report.json")["retrospective_outcome"],"reference outcome")
        return dict(steps=steps,log=log,snap=snap,tiles=tiles,frames=f,outcome=outcome,root=root)


def check_plan(p,ref):
    n=len(ref["log"])
    prefix=[dict(d) for d in p.log[:n]]
    s.require(len(prefix)==n and prefix[-1].pop("extractor_confirmation",False) is True and prefix[-1]["command"]=="REOPEN_FACTORY","missing confirmed handoff")
    prefix[-1]["command"]="STOP"
    s.require(prefix==ref["log"] and p.handoff==ref["frames"],"adaptive extractor decisions differ")
    s.require(p.steps==ref["steps"]+j.route()[j.ENDS[SPLIT]:],"dynamic route differs")
    s.require([d["command"] for d in p.log[n:]]==list(j.COMMANDS[SPLIT+1:])+["STOP"] and p.history==j.COMMANDS,"industry command sequence differs")
    s.require(frames(p.steps)<=MAX_FRAMES and len(p.log)<=MAX_DECISIONS,"budget")
    return frames(p.steps)


def hook(timing):
    text=e.hook(timing)
    s.require(text.count("decision<=32")==1,"decision budget hook")
    text=text.replace("decision<=32",f"decision<={MAX_DECISIONS}",1)
    old='''    if progress==15 then
        if cmd=="STOP" then
            assert(extractor_polls>=1,"premature extractor stop")
            finish("REPLAY_COMPLETE","adaptive extractor confirmed");return
        end
        assert(cmd=="WAIT_EXTRACTOR" and decision<32 and total+12<=1020,"extractor settle budget exhausted")
        extractor_polls=extractor_polls+1
        table.insert(Cfg.steps,{label=string.format("extractor_poll_%02d",decision),frames=12,mask=0})
        return
    end'''
    new='''    if progress==15 then
        if cmd=="WAIT_EXTRACTOR" then
            assert(decision<32 and total+12<=1020,"extractor settle budget exhausted")
            extractor_polls=extractor_polls+1
            table.insert(Cfg.steps,{label=string.format("extractor_poll_%02d",decision),frames=12,mask=0})
            return
        end
        assert(cmd=="REOPEN_FACTORY" and extractor_polls>=1,"premature extractor handoff")
    end'''
    s.require(text.count(old)==1,"extractor handoff hook")
    return text.replace(old,new,1)


def install(run,m,timing):
    e.install(run,m,timing)
    config,engine=(run/"run.lua").read_text().split("\n",1);old=e.hook(timing)
    s.require(s.sha(engine.encode())==m["engine_sha256"] and engine.count(old)==1,"generated engine mismatch")
    engine=engine.replace(old,hook(timing),1)
    m.update(engine_sha256=s.sha(engine.encode()),interactive_transport=10)
    (run/"run.lua").write_text(config+"\n"+engine);s.write_json(run/"manifest.json",m)


def control(run,stop,state,deadline,timing):
    p=Planner(timing);state["planner"]=p
    try:
        for i in range(1,MAX_DECISIONS+1):
            req=run/f"decision-{i:02d}.ready"
            while not req.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError("decision request missing")
            now=time.monotonic();name=s.image_names(p.steps)[-1]
            s.require(req.read_text()==f"{frames(p.steps)} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f:png=f.read(1024*1024+1)
            cmd=p.observe(png);s.write_json(run/"decisions.json",p.log)
            send(run/"decision.fifo",i,cmd,stop,min(deadline,now+5))
            if cmd=="STOP":state["selected"]=True;return
            if cmd=="ABORT":raise ValueError("visual objective refused")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state["error"]=str(exc)


def outcome(rows,tiles,steps,handoff):
    early=e.check_outcome(rows[:handoff+1],tiles[:handoff+1])
    delivery=c.check_outcome(rows,tiles,s.normalized(steps))["delivery"]
    return dict(bootstrap=early,delivery=delivery)


def fixture(parent,industry):
    cases=[]
    for timing in e.TIMINGS:
        ref=reference(parent,industry,timing);p=Planner(timing)
        with zipfile.ZipFile(parent) as a,zipfile.ZipFile(industry) as b:
            for _ in ref["log"]:cmd=p.observe(a.read(ref["root"]+s.image_names(p.steps)[-1]))
            s.require(cmd=="REOPEN_FACTORY","fixture handoff")
            root=lane_root(b,"short-A");obj=lambda n:json.loads(b.read(root+n))
            log=obj("decisions.json");hashes=obj("report.json")["screenshots"]
            for d in log:
                if d["replay_frames"]<=978:continue
                marker=b.read(root+f"decision-{d['stage']:02d}.ready").decode().strip().split()
                png=b.read(root+marker[1]+".png")
                s.require(s.sha(png)==d["screenshot_sha256"]==hashes[marker[1]+".png"],"suffix exemplar hash")
                cmd=p.observe(png);s.require(cmd==d["command"],"suffix exemplar decision")
            s.require(cmd=="STOP","fixture terminal")
            f=check_plan(p,ref)
            rows=obj("telemetry-report.json")["observations"];tiles=e.tile_rows(b.read(root+"tiles.csv"))
            old=tile.evaluate(tiles,rows,obj("manifest.json")["steps"])
            s.require(old==obj("tile-report.json"),"old delivery fixture mismatch")
            cases.append(dict(timing=timing,frames=f,decisions=len(p.log),pngs=len(s.image_names(p.steps)),handoff=p.handoff,decision_log=p.log,old_delivery=old))
    return dict(status="ADAPTIVE_EXTRACTOR_INDUSTRY_FIXTURE_VALID",native_executed=False,examples=cases,scope="accepted extractor timing PNGs and old industry suffix exemplars; not native shifted-suffix evidence")


def review(run,p,ref):
    import telemetry,observe_events
    from ingest_run import protocol
    obj=lambda n:json.loads((run/n).read_text())
    m=obj("manifest.json");f=check_plan(p,ref)
    s.require(m["rom_sha256"]==s.ROM_SHA and m["initial_save_sha256"] is None and m["interactive_transport"]==10 and m["settle_timing"]=="short" and m["extractor_settle_timing"]==p.timing and m["tile_route_template_sha256"]==j.SCENARIO_SHA and m["steps"]==s.normalized(p.steps),"manifest identity")
    s.require((run/"result.txt").read_text().splitlines()==["REPLAY_COMPLETE",str(f),"adaptive industry complete"],"native result")
    protocol(obj("process.json"),s.BOOT,f)
    s.require(not (run/"decision.fifo").exists() and len(list(run.glob("decision-*.ready")))==len(p.log),"transport cleanup")
    tr=telemetry.inspect(run,m);s.require(tr["status"]=="TELEMETRY_VALID" and not tr["errors"],"scalar trace")
    ev=observe_events.derive(tr,m)
    im={};names=s.image_names(p.steps)
    s.require(set(x.name for x in run.glob("*.png"))==set(names),"PNG set")
    for name in names:
        png=(run/name).read_bytes()
        with Image.open(io.BytesIO(png)) as image:
            image.load();s.require(image.format=="PNG" and image.size==(240,160),"PNG identity")
        im[name]=s.sha(png)
    snap=dict(images=im,png=(run/names[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=tr["observations"])
    s.check_snapshot(snap,p.steps);s.check_prefix(ref["snap"],snap)
    tiles=e.tile_rows((run/"tiles.csv").read_bytes())
    s.require(tiles[:ref["frames"]+1]==ref["tiles"],"tile prefix")
    s.require(s.sha(j.SCENARIO.read_bytes())==j.SCENARIO_SHA and s.sha(j.TILE_SCHEMA.read_bytes())==j.TILE_SHA,"route/schema identity")
    t=tile.inspect(run,m,j.SCENARIO,tr,j.TILE_SCHEMA)
    out=outcome(snap["rows"],tiles,p.steps,p.handoff)
    s.require(t["status"]=="TRANSFER_SEMANTICS_VALID" and t==out["delivery"] and out["bootstrap"]==ref["outcome"],"native delivery or bootstrap")
    for i,d in enumerate(p.log,1):
        marker=(run/f"decision-{i:02d}.ready").read_text();ff,name=marker.strip().split()
        s.require(marker==f"{d['replay_frames']} {name}\n" and int(ff)==d["replay_frames"] and im[name+".png"]==d["screenshot_sha256"],"ready marker")
    rep=obj("report.json")
    s.require(rep["status"]=="REPLAY_EVIDENCE_COMPLETE" and rep["expected_frames"]==rep["recorded_frames"]==f and not rep["errors"] and rep["rom_sha256"]==s.ROM_SHA and rep["screenshots"]==im,"replay report identity")
    verdict=dict(status="ADAPTIVE_EXTRACTOR_INDUSTRY_VALID",native_session_continuous=True,timing=p.timing,handoff_frame=p.handoff,final_frame=f,decisions=p.log,retrospective_outcome=out)
    return tr,ev,t,verdict,im


def execute(runner,rom,validation,parent,industry,output,timing):
    import pt1
    from supervisor import supervise
    from probe_runtime import capture
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    ref=reference(parent,industry,timing)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt3a8-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,ref["steps"][:5])
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m,timing)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for path in dirs.values():path.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; adaptive solar and extractor to industry"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600);stop=threading.Event();state={}
    worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+60,timing),daemon=True);worker.start()
    try:proc=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=60,stall=10)
    finally:stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",proc)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        p=state["planner"];m["steps"]=s.normalized(p.steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",p.steps)
        rep=pt1.report(run);s.require(not rep["errors"],"native replay invalid")
        tr,ev,t,verdict,im=review(run,p,ref)
        s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        for n,data in (("telemetry-report.json",tr),("events.json",ev),("tile-report.json",t)):s.write_json(run/n,data)
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration) as exc:
        verdict=dict(status="ADAPTIVE_EXTRACTOR_INDUSTRY_FAILED",error=str(exc),decisions=state["planner"].log if "planner" in state else [])
    s.write_json(run/"adaptive-extractor-industry-report.json",verdict)
    return verdict


def verify(parent,industry,root,case=None):
    reports=[];first={}
    for lane in ((case,) if case else CASES):
        timing=lane.split("-")[0];ref=reference(parent,industry,timing)
        runs=list((root/lane).glob("pt3a8-*/pt1-*"));s.require(len(runs)==1,"expected one run: "+lane)
        run=runs[0];p=Planner(timing)
        for i in range(1,MAX_DECISIONS+1):
            name=s.image_names(p.steps)[-1]
            s.require((run/f"decision-{i:02d}.ready").read_text()==f"{frames(p.steps)} {name[:-4]}\n","ready boundary")
            cmd=p.observe((run/name).read_bytes());s.require(cmd!="ABORT","reconstructed policy refused")
            if cmd=="STOP":break
        s.require(cmd=="STOP","missing stop");tr,ev,t,v,im=review(run,p,ref)
        obj=lambda n:json.loads((run/n).read_text())
        for n,data in (("telemetry-report.json",tr),("events.json",ev),("tile-report.json",t),("adaptive-extractor-industry-report.json",v),("final-scenario.json",p.steps),("decisions.json",p.log)):s.require(obj(n)==data,"reconstructed report differs: "+n)
        if timing in first:
            for n in ("inputs.csv","telemetry.csv","tiles.csv","telemetry-report.json","tile-report.json","events.json","decisions.json","final-scenario.json","adaptive-extractor-industry-report.json"):
                s.require((first[timing]/n).read_bytes()==(run/n).read_bytes(),"pair differs: "+n)
            s.require(json.loads((first[timing]/"report.json").read_text())["screenshots"]==im,"pair images differ")
        else:first[timing]=run
        reports.append(dict(lane=lane,frames=frames(p.steps),observations=frames(p.steps)+1,pngs=len(im),markers=len(p.log),handoff=p.handoff,outcome=v["retrospective_outcome"]))
    return dict(status="ADAPTIVE_EXTRACTOR_INDUSTRY_LANE_MATCHED" if case else "ADAPTIVE_EXTRACTOR_INDUSTRY_VARIATION_MATCHED",native_executed=True,runs=reports)


def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="mode",required=True)
    f=sub.add_parser("fixture");f.add_argument("parent",type=Path);f.add_argument("industry",type=Path)
    v=sub.add_parser("verify");v.add_argument("parent",type=Path);v.add_argument("industry",type=Path);v.add_argument("--output-root",type=Path,required=True);v.add_argument("--case",choices=CASES)
    r=sub.add_parser("run")
    for n in ("runner","rom","validation","parent","industry","output"):r.add_argument("--"+n,type=Path,required=True)
    r.add_argument("--timing",choices=e.TIMINGS,required=True);args=a.parse_args()
    try:
        if args.mode=="fixture":
            for timing in e.TIMINGS:hook(timing)
            result=fixture(args.parent,args.industry)
        elif args.mode=="verify":result=verify(args.parent,args.industry,args.output_root,args.case)
        else:result=execute(args.runner,args.rom,args.validation,args.parent,args.industry,args.output,args.timing)
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration,zipfile.BadZipFile) as exc:print("REFUSED: "+str(exc));return 1
    print(json.dumps(result,indent=2,sort_keys=True))
    return 1 if result["status"]=="ADAPTIVE_EXTRACTOR_INDUSTRY_FAILED" else 0

if __name__=="__main__":raise SystemExit(main())
