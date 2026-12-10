"""PT3A.7: continuous solar bootstrap, then bounded screen-only extractor settling."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import zipfile
from PIL import Image
import adaptive_industry as c
import extractor_policy as ep
import selection_loop as s
import tile_observation as tile
from continuous_selection import send, VERSION

PARENT_SHA="b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435"
TIMINGS={"short":6,"late":90}
PRESS=888
POLL=12
MAX_FRAMES=1020
MAX_DECISIONS=32
CASES=("short-A","short-B","late-A","late-B")
STATS=("active_count","power_gen","power_used","power_demand","store")
META=("checkpoint","relative_frame","emulator_frame")


def frames(steps):
    return sum(x["frames"] for x in steps)


class Planner:
    """The controller can only append neutral polls after the extractor press."""
    def __init__(self,timing):
        self.timing=timing
        self.base=c.Planner("short")
        self.steps=self.base.steps
        self.log=self.base.log
        self.anchor=None
        self.streak=0
        self.terminal=False

    @property
    def history(self):
        return self.base.history

    def observe(self,png):
        i=len(self.log)+1
        f=frames(self.steps)
        s.require(not self.terminal and i<=MAX_DECISIONS and f<=MAX_FRAMES,"decision budget/terminal state")
        if self.anchor is None:
            cmd=self.base.observe(png)
            self.steps=self.base.steps
            if cmd=="PLACE_EXTRACTOR":
                self.anchor=self.log[-1]["view"]["early"]["cursor"]
                s.require(self.anchor is not None and self.steps[-1]["label"]=="place_extractor_release" and frames(self.steps[:-1])==PRESS,"extractor boundary")
                self.steps=self.steps[:-1]+[dict(self.steps[-1],frames=TIMINGS[self.timing])]
            if cmd=="ABORT":self.terminal=True
            return cmd
        view=ep.perceive(png)
        confirmed=ep.decide(view,ep.COMMANDS,{"cursor":self.anchor})=="STOP"
        self.streak=self.streak+1 if confirmed else 0
        if self.streak==2:cmd="STOP"
        elif f+POLL<=MAX_FRAMES and i<MAX_DECISIONS:
            cmd="WAIT_EXTRACTOR"
            self.steps=self.steps+[dict(label=f"extractor_poll_{i:02d}",frames=POLL,keys=[])]
        else:cmd="ABORT"
        self.log.append(dict(stage=i,replay_frames=f,screenshot_sha256=s.sha(png),history=list(self.history),view=view,phase="extractor_settle",confirmed=confirmed,consecutive_confirmations=self.streak,command=cmd))
        self.terminal=cmd in ("STOP","ABORT")
        return cmd


def tile_rows(raw):
    reader=csv.DictReader(io.StringIO(raw.decode()))
    s.require(reader.fieldnames==tile.columns(),"tile columns")
    return [{k:v if k=="checkpoint" else int(v) for k,v in row.items()} for row in reader]


def reference(parent):
    s.require(s.sha(parent.read_bytes())==PARENT_SHA,"wrong accepted PT3A.6 archive")
    with zipfile.ZipFile(parent) as z:
        s.require(z.testzip() is None,"invalid parent ZIP")
        found=[n for n in z.namelist() if n.startswith("native/short-A/") and n.endswith("/manifest.json")]
        s.require(len(found)==1,"parent short-A manifest")
        root=found[0].rsplit("/",1)[0]+"/"
        get=lambda n:z.read(root+n)
        obj=lambda n:json.loads(get(n))
        old=obj("final-scenario.json")
        i=next(i for i,x in enumerate(old) if x["label"]=="place_extractor")
        prefix=old[:i+1]
        s.require(frames(prefix)==PRESS and old[i+1]==dict(label="place_extractor_release",frames=90,keys=[]),"parent extractor press boundary")
        names=s.image_names(prefix)
        settled=s.image_names(old[:i+2])[-1]
        images={n:get(n) for n in names+[settled]}
        hashes=obj("report.json")["screenshots"]
        s.require(all(s.sha(b)==hashes[n] for n,b in images.items()),"parent image hash")
        rows=obj("telemetry-report.json")["observations"]
        tiles=tile_rows(get("tiles.csv"))
        snap=dict(images={n:hashes[n] for n in names},png=images[names[-1]],inputs=s.csv_rows(get("inputs.csv"))[:PRESS],rows=rows[:PRESS+1])
        s.check_snapshot(snap,prefix)
        log=[d for d in obj("decisions.json") if d["replay_frames"]<PRESS]
        s.require(log[-1]["command"]=="PLACE_EXTRACTOR" and log[-1]["replay_frames"]==882,"parent decision boundary")
        return dict(prefix=prefix,snap=snap,tiles=tiles[:PRESS+1],log=log,images=images,stale=images[names[-1]],settled=images[settled],reference_outcome=check_outcome(rows[:979],tiles[:979]))


def check_plan(p,ref):
    n=len(ref["prefix"])
    s.require(p.steps[:n]==ref["prefix"],"prefix schedule mismatch")
    s.require(p.steps[n]==dict(label="place_extractor_release",frames=TIMINGS[p.timing],keys=[]),"wrong initial release")
    tail=p.steps[n+1:]
    start=len(ref["log"])+1
    s.require(p.log[:start-1]==ref["log"],"prefix decisions differ")
    s.require(tail==[dict(label=f"extractor_poll_{i:02d}",frames=POLL,keys=[]) for i in range(start,start+len(tail))],"nonneutral or malformed poll schedule")
    suffix=p.log[start-1:]
    s.require(len(tail)>=1 and len(suffix)==len(tail)+1 and [d["command"] for d in suffix]==["WAIT_EXTRACTOR"]*len(tail)+["STOP"],"extractor command sequence")
    s.require([d["confirmed"] for d in suffix[-2:]]==[True,True] and suffix[-1]["consecutive_confirmations"]==2,"two confirmations required")
    if p.timing=="short":s.require(suffix[0]["confirmed"] is False,"short lane did not exercise stale observation")
    s.require(frames(p.steps)<=MAX_FRAMES and len(p.log)<=MAX_DECISIONS,"budget")
    return frames(p.steps)


def check_outcome(rows,tiles):
    s.require(len(rows)==len(tiles) and len(rows)>919,"missing aligned observations")
    for i,(r,t) in enumerate(zip(rows,tiles)):
        s.require(r["relative_frame"]==i and all(r[k]==t[k] for k in META),"tile/scalar alignment")
        for name in tile.TILES:
            for field in tile.FIELDS:
                val=t[name+"_"+field]
                s.require(0<=val<=(3 if field=="power" else 15 if field=="belt_item" else 255),"tile value range")
    solar=c.a.b.check_outcome(rows[:643])
    inv=lambda r:(r["scrap"],r["stone"])
    changes=[i for i in range(883,len(rows)) if inv(rows[i])!=inv(rows[i-1])]
    s.require(inv(rows[882])==(8,6) and changes==[887] and inv(rows[-1])==(3,3),"extractor debit")
    tick=next(i for i in range(888,len(rows)) if rows[i]["tick"]>rows[887]["tick"])
    s.require(tick==919,"extractor first later tick")
    s.require(all(t["solar_building"]==11 for t in tiles[617:]),"solar anchor not retained")
    s.require(all(t["extractor_building"]==0 for t in tiles[:887]) and all(t["extractor_building"]==12 for t in tiles[887:]),"extractor anchor transition")
    for r,t in zip(rows[tick:],tiles[tick:]):
        s.require(tuple(r[k] for k in STATS)==(2,4,2,2,0) and r["mode"]==2,"settled extractor aggregate")
        s.require((t["solar_building"],t["extractor_building"],t["extractor_power"],t["storage_building"],t["west_building"],t["south_building"])==(11,12,2,0,0,0),"calibrated anchor/power")
    return dict(solar=solar,extractor=dict(debit_frame=887,first_later_tick=919,inventory=[3,3],active_count=2,power_gen=4,power_used=2,power_demand=2,store=0,solar_anchor=[34,94],extractor_anchor=[32,94]))


def start_fixture(ref,timing):
    p=Planner(timing)
    for _ in ref["log"]:
        cmd=p.observe(ref["images"][s.image_names(p.steps)[-1]])
    s.require(cmd=="PLACE_EXTRACTOR" and p.log==ref["log"],"accepted prefix visual policy changed")
    return p


def fixture(parent):
    ref=reference(parent)
    examples=[]
    for timing,seq in (("short",[False,False,False,True,True]),("late",[True,True]),("short",[False,True,False,True,True])):
        p=start_fixture(ref,timing)
        for ready in seq:cmd=p.observe(ref["settled"] if ready else ref["stale"])
        s.require(cmd=="STOP","fixture terminal")
        f=check_plan(p,ref)
        examples.append(dict(timing=timing,sequence=seq,frames=f,decisions=len(p.log),suffix=p.log[len(ref["log"]):]))
    p=start_fixture(ref,"short")
    while not p.terminal:cmd=p.observe(ref["stale"])
    s.require(cmd=="ABORT" and frames(p.steps)<=MAX_FRAMES and not any(x["keys"] for x in p.steps[len(ref["prefix"]):]),"exhaustion did not fail closed")
    return dict(status="EXTRACTOR_SETTLE_FIXTURE_VALID",native_executed=False,examples=examples,exhaustion=dict(command=cmd,frames=frames(p.steps),decisions=len(p.log)),reference_outcome=ref["reference_outcome"],scope="actual accepted PNG exemplars replayed at synthetic observation boundaries; no native timing prediction")


def hook(timing):
    text=c.hook("short")
    old='label="place_extractor_release",frames=90,mask=0'
    s.require(text.count(old)==1,"extractor release hook")
    text=text.replace(old,f'label="place_extractor_release",frames={TIMINGS[timing]},mask=0')
    old="local decision,progress,polls=0,0,0"
    s.require(text.count(old)==1,"progress hook")
    text=text.replace(old,old+"\nlocal extractor_polls=0")
    old="decision<=50"
    s.require(text.count(old)==1,"decision hook")
    text=text.replace(old,f"decision<={MAX_DECISIONS}")
    old="    if progress==#route_commands then"
    new='''    if progress==15 then
        if cmd=="STOP" then
            assert(extractor_polls>=1,"premature extractor stop")
            finish("REPLAY_COMPLETE","adaptive extractor confirmed");return
        end
        assert(cmd=="WAIT_EXTRACTOR" and decision<32 and total+12<=1020,"extractor settle budget exhausted")
        extractor_polls=extractor_polls+1
        table.insert(Cfg.steps,{label=string.format("extractor_poll_%02d",decision),frames=12,mask=0})
        return
    end
'''
    s.require(text.count(old)==1,"terminal hook")
    return text.replace(old,new+old)


def install(run,m,timing):
    c.install(run,m,"short")
    config,engine=(run/"run.lua").read_text().split("\n",1)
    old=c.hook("short")
    s.require(s.sha(engine.encode())==m["engine_sha256"] and engine.count(old)==1,"generated engine mismatch")
    engine=engine.replace(old,hook(timing),1)
    m.update(engine_sha256=s.sha(engine.encode()),interactive_transport=9,extractor_settle_timing=timing)
    (run/"run.lua").write_text(config+"\n"+engine)
    s.write_json(run/"manifest.json",m)


def control(run,stop,state,deadline,timing):
    p=Planner(timing)
    state["planner"]=p
    try:
        for i in range(1,MAX_DECISIONS+1):
            req=run/f"decision-{i:02d}.ready"
            while not req.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError("decision request missing")
            now=time.monotonic()
            name=s.image_names(p.steps)[-1]
            s.require(req.read_text()==f"{frames(p.steps)} {name[:-4]}\n","decision boundary mismatch")
            with (run/name).open("rb") as f:png=f.read(1024*1024+1)
            cmd=p.observe(png)
            s.write_json(run/"decisions.json",p.log)
            send(run/"decision.fifo",i,cmd,stop,min(deadline,now+5))
            if cmd=="STOP":state["selected"]=True;return
            if cmd=="ABORT":raise ValueError("extractor visual confirmation refused")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state["error"]=str(exc)


def raw_review(run,p,ref):
    import telemetry,observe_events
    from ingest_run import protocol
    m=json.loads((run/"manifest.json").read_text())
    f=check_plan(p,ref)
    s.require(m["rom_sha256"]==s.ROM_SHA and m["initial_save_sha256"] is None,"ROM/save identity")
    s.require((run/"result.txt").read_text().splitlines()==["REPLAY_COMPLETE",str(f),"adaptive extractor confirmed"],"native result")
    s.require(m["interactive_transport"]==9 and m["settle_timing"]=="short" and m["extractor_settle_timing"]==p.timing and m["tile_route_template_sha256"]==c.j.SCENARIO_SHA and m["steps"]==s.normalized(p.steps),"manifest schedule identity")
    s.require(s.sha(c.j.TILE_SCHEMA.read_bytes())==c.j.TILE_SHA,"tile schema identity")
    _,h=tile.schema_for(m,c.j.SCENARIO,c.j.TILE_SCHEMA)
    s.require(h==m["tile_schema_sha256"],"tile manifest identity")
    proc=json.loads((run/"process.json").read_text())
    protocol(proc,s.BOOT,f)
    s.require(not (run/"decision.fifo").exists() and len(list(run.glob("decision-*.ready")))==len(p.log),"transport cleanup")
    tr=telemetry.inspect(run,m)
    s.require(tr["status"]=="TELEMETRY_VALID" and not tr["errors"],"scalar trace")
    ev=observe_events.derive(tr,m)
    im={}
    names=s.image_names(p.steps)
    s.require(set(x.name for x in run.glob("*.png"))==set(names),"PNG set")
    for name in names:
        png=(run/name).read_bytes()
        with Image.open(io.BytesIO(png)) as image:
            image.load()
            s.require(image.format=="PNG" and image.size==(240,160),"PNG identity")
        im[name]=s.sha(png)
    snap=dict(images=im,png=(run/names[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=tr["observations"])
    s.check_snapshot(snap,p.steps)
    s.check_prefix(ref["snap"],snap)
    tiles=tile_rows((run/"tiles.csv").read_bytes())
    s.require(tiles[:PRESS+1]==ref["tiles"],"tile prefix")
    outcome=check_outcome(snap["rows"],tiles)
    for i,d in enumerate(p.log,1):
        marker=(run/f"decision-{i:02d}.ready").read_text()
        ff,name=marker.strip().split()
        s.require(marker==f"{d['replay_frames']} {name}\n" and int(ff)==d["replay_frames"] and im[name+".png"]==d["screenshot_sha256"],"ready marker")
    return tr,ev,im,outcome


def execute(runner,rom,validation,parent,output,timing):
    import pt1
    from supervisor import supervise
    from probe_runtime import capture
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    ref=reference(parent)
    output.mkdir(parents=True,exist_ok=True)
    root=Path(tempfile.mkdtemp(prefix="pt3a7-",dir=output.resolve()))
    scenario=root/"seed.json"
    s.write_json(scenario,ref["prefix"][:5])
    run=pt1.prepare(rom,validation,scenario,root)
    print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text())
    install(run,m,timing)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for path in dirs.values():path.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; generated adaptive extractor Lua"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600)
    stop=threading.Event();state={}
    worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+30,timing),daemon=True)
    worker.start()
    try:proc=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=30,stall=10)
    finally:stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",proc)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        p=state["planner"]
        m["steps"]=s.normalized(p.steps)
        s.write_json(run/"manifest.json",m)
        s.write_json(run/"final-scenario.json",p.steps)
        rep=pt1.report(run)
        s.require(not rep["errors"],"native replay invalid")
        tr,ev,im,outcome=raw_review(run,p,ref)
        s.require(rep["screenshots"]==im and s.sha(rom.read_bytes())==s.ROM_SHA,"native artifact identity")
        s.write_json(run/"telemetry-report.json",tr)
        s.write_json(run/"events.json",ev)
        verdict=dict(status="ADAPTIVE_EXTRACTOR_VALID",native_session_continuous=True,timing=timing,final_frame=frames(p.steps),decisions=p.log,retrospective_outcome=outcome)
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration) as exc:
        verdict=dict(status="ADAPTIVE_EXTRACTOR_FAILED",error=str(exc),decisions=state["planner"].log if "planner" in state else [])
    s.write_json(run/"adaptive-extractor-report.json",verdict)
    return verdict


def verify(parent,root,case=None):
    ref=reference(parent)
    first={};reports=[]
    for lane in ((case,) if case else CASES):
        timing=lane.split("-")[0]
        runs=list((root/lane).glob("pt3a7-*/pt1-*"))
        s.require(len(runs)==1,"expected one run: "+lane)
        run=runs[0];p=Planner(timing)
        for i in range(1,MAX_DECISIONS+1):
            name=s.image_names(p.steps)[-1]
            s.require((run/f"decision-{i:02d}.ready").read_text()==f"{frames(p.steps)} {name[:-4]}\n","ready boundary")
            cmd=p.observe((run/name).read_bytes())
            s.require(cmd!="ABORT","reconstructed visual policy refused")
            if cmd=="STOP":break
        s.require(cmd=="STOP","missing terminal stop")
        tr,ev,im,outcome=raw_review(run,p,ref)
        obj=lambda n:json.loads((run/n).read_text())
        rep=obj("report.json")
        s.require(rep["status"]=="REPLAY_EVIDENCE_COMPLETE" and rep["expected_frames"]==rep["recorded_frames"]==frames(p.steps) and not rep["errors"] and rep["rom_sha256"]==s.ROM_SHA,"replay report identity")
        s.require(obj("final-scenario.json")==p.steps and obj("decisions.json")==p.log and obj("telemetry-report.json")==tr and obj("events.json")==ev and obj("report.json")["screenshots"]==im,"reconstructed reports differ")
        verdict=dict(status="ADAPTIVE_EXTRACTOR_VALID",native_session_continuous=True,timing=timing,final_frame=frames(p.steps),decisions=p.log,retrospective_outcome=outcome)
        s.require(verdict==obj("adaptive-extractor-report.json"),"native verdict differs")
        if timing in first:
            for name in ("inputs.csv","telemetry.csv","tiles.csv","telemetry-report.json","events.json","decisions.json","final-scenario.json","adaptive-extractor-report.json"):
                s.require((first[timing]/name).read_bytes()==(run/name).read_bytes(),"pair differs: "+name)
            s.require(json.loads((first[timing]/"report.json").read_text())["screenshots"]==im,"pair PNG hashes differ")
        else:first[timing]=run
        reports.append(dict(lane=lane,frames=frames(p.steps),observations=frames(p.steps)+1,pngs=len(im),markers=len(p.log),confirmations=[d["replay_frames"] for d in p.log if d.get("phase")=="extractor_settle" and d["confirmed"]],outcome=outcome))
    return dict(status="ADAPTIVE_EXTRACTOR_LANE_MATCHED" if case else "ADAPTIVE_EXTRACTOR_VARIATION_MATCHED",native_executed=True,reference_prefix_frames=PRESS,runs=reports)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    sub=a.add_subparsers(dest="mode",required=True)
    f=sub.add_parser("fixture");f.add_argument("parent",type=Path)
    v=sub.add_parser("verify");v.add_argument("parent",type=Path);v.add_argument("--output-root",type=Path,required=True);v.add_argument("--case",choices=CASES)
    r=sub.add_parser("run")
    for name in ("runner","rom","validation","parent","output"):r.add_argument("--"+name,type=Path,required=True)
    r.add_argument("--timing",choices=TIMINGS,required=True)
    args=a.parse_args()
    try:
        if args.mode=="fixture":
            for timing in TIMINGS:hook(timing)
            result=fixture(args.parent)
        elif args.mode=="verify":result=verify(args.parent,args.output_root,args.case)
        else:result=execute(args.runner,args.rom,args.validation,args.parent,args.output,args.timing)
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc));return 1
    print(json.dumps(result,indent=2,sort_keys=True))
    return 1 if result["status"]=="ADAPTIVE_EXTRACTOR_FAILED" else 0

if __name__=="__main__":raise SystemExit(main())
