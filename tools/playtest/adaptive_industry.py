"""PT3A.6: confirmed solar handoff into the complete guarded production route."""
import argparse,json,os,tempfile,threading,time,zipfile
from pathlib import Path
import adaptive_solar as a
import joined_session as j
import joined_policy as policy
import selection_loop as s
import tile_observation
from continuous_selection import send,VERSION

PARENT_SHA="96a1b561e0eba0ebe161851531f5c33bfa4236656088dc29795453eb27b23de9"
JOINED_SHA="07dfe4a2dfe9880ec6cf3cbcb2f15ca2dd662715bbd7b8f59319167b398c3485"
MAX_FRAMES=3696
MAX_DECISIONS=50
WALL=60
STALL=10
route=j.route


class Planner:
    def __init__(self,timing):
        self.solar=a.Planner(timing);self.steps=self.solar.steps;self.history=();self.previous=None;self.log=[];self.joined=False;self.full=route()

    def observe(self,png):
        i=len(self.log)+1;frame=sum(x['frames'] for x in self.steps)
        s.require(i<=MAX_DECISIONS and frame<=MAX_FRAMES,'decision budget exhausted')
        if not self.joined:
            cmd=self.solar.observe(png);self.steps=self.solar.steps
            entry=dict(self.solar.log[-1],phase='solar')
            if cmd=='STOP':
                # The adaptive planner independently confirmed the same placement twice.
                self.history=tuple(a.p.COMMANDS);v=policy.perceive(png)
                cmd=policy.decide(v,self.history,dict(early={'solar':{'cursor':self.solar.anchor}}))
                s.require(cmd=='REOPEN_POWER','confirmed solar handoff refused')
                self.joined=True;entry.update(command=cmd,solar_confirmation=True)
                self.append(cmd,v)
        else:
            v=policy.perceive(png);cmd=policy.decide(v,self.history,self.previous)
            entry=dict(stage=i,replay_frames=frame,screenshot_sha256=s.sha(png),history=list(self.history),view=v,command=cmd,phase='industry')
            if cmd not in ('STOP','ABORT'):self.append(cmd,v)
        self.log.append(entry);return cmd

    def append(self,cmd,v):
        n=len(self.history);s.require(cmd==j.COMMANDS[n],'unexpected joined command')
        self.steps=self.steps+self.full[j.ENDS[n]:j.ENDS[n+1]];self.history+=(cmd,);self.previous=v
        s.require(sum(x['frames'] for x in self.steps)<=MAX_FRAMES,'frame budget exhausted')


def reference(path,timing):
    s.require(s.sha(path.read_bytes())==PARENT_SHA,'wrong accepted adaptive archive')
    with zipfile.ZipFile(path) as z:
        s.require(z.testzip() is None,'invalid parent archive')
        names=[n for n in z.namelist() if n.startswith('native/'+timing+'-A/') and n.endswith('/adaptive-report.json')];s.require(len(names)==1,'missing parent lane')
        root=names[0].rsplit('/',1)[0]+'/'
        def get(n):return z.read(root+n)
        steps=json.loads(get('final-scenario.json'));log=json.loads(get('decisions.json'));images=json.loads(get('report.json'))['screenshots']
        p=a.Planner(timing)
        for _ in log:cmd=p.observe(get(s.image_names(p.steps)[-1]))
        s.require(cmd=='STOP' and p.log==log and p.steps==steps and a.check_plan(steps,timing,log)==642,'parent adaptive plan differs')
        for n,h in images.items():s.require(s.sha(get(n))==h,'parent screenshot hash')
        snap=dict(images=images,png=get(s.image_names(steps)[-1]),inputs=s.csv_rows(get('inputs.csv')),rows=json.loads(get('telemetry-report.json'))['observations'])
        s.check_snapshot(snap,steps);a.b.check_outcome(snap['rows'])
        return snap,dict(steps=steps,log=log,root=root)


def check_plan(steps,timing,log,prior):
    n=len(prior['log']);solar_log=[{k:v for k,v in d.items() if k not in ('phase','solar_confirmation')} for d in log[:n]]
    s.require(solar_log[-1]['command']=='REOPEN_POWER' and log[n-1].get('solar_confirmation') is True,'missing confirmed handoff')
    solar_log[-1]['command']='STOP'
    s.require(solar_log==prior['log'],'adaptive prefix decisions differ')
    s.require(steps==prior['steps']+route()[21:],'unexpected final route')
    s.require(a.check_plan(prior['steps'],timing,solar_log)==642,'bad solar prefix')
    s.require([d['command'] for d in log[n:]]==list(j.COMMANDS[9:])+['STOP'],'unexpected industry commands')
    return sum(x['frames'] for x in steps)


def hook(timing):
    text=j.hook();old='label="place_solar_release",frames=60,mask=0'
    s.require(text.count(old)==1,'unexpected solar release');text=text.replace(old,f'label="place_solar_release",frames={a.TIMINGS[timing]},mask=0')
    text=text.replace('local decision=0','local decision,progress,polls=0,0,0').replace('decision<=#route_commands+1','decision<=50')
    old='''    if decision==#route_commands+1 then
        assert(cmd=="STOP","expected terminal stop")
        finish("REPLAY_COMPLETE","joined observation complete");return
    end
    local spec=route_commands[decision]'''
    new='''    if progress==8 then
        if cmd=="WAIT" then
            assert(polls<9 and total+12<=702,"solar settle budget exhausted")
            polls=polls+1
            table.insert(Cfg.steps,{label=string.format("solar_poll_%02d",decision),frames=12,mask=0})
            return
        end
        assert(polls>=1,"premature handoff")
    end
    if progress==#route_commands then
        assert(cmd=="STOP","expected terminal stop")
        finish("REPLAY_COMPLETE","adaptive industry complete");return
    end
    progress=progress+1
    local spec=route_commands[progress]'''
    s.require(text.count(old)==1,'unexpected joined hook');return text.replace(old,new)


def install(run,m,timing):
    j.install(run,m);config,engine=(run/'run.lua').read_text().split('\n',1);old=j.hook()
    s.require(s.sha(engine.encode())==m['engine_sha256'] and engine.count(old)==1,'unexpected engine')
    engine=engine.replace(old,hook(timing),1);m.update(engine_sha256=s.sha(engine.encode()),interactive_transport=8,settle_timing=timing,tile_route_template_sha256=j.SCENARIO_SHA)
    (run/'run.lua').write_text(config+'\n'+engine);s.write_json(run/'manifest.json',m)


def control(run,stop,state,deadline,timing):
    p=Planner(timing);state.update(steps=p.steps,decisions=p.log)
    try:
        for i in range(1,MAX_DECISIONS+1):
            request=run/f'decision-{i:02d}.ready'
            while not request.exists():
                if stop.wait(.01) or time.monotonic()>=deadline:raise ValueError('native decision request missing')
            now=time.monotonic();frame=sum(x['frames'] for x in p.steps);name=s.image_names(p.steps)[-1]
            s.require(request.read_text()==f'{frame} {name[:-4]}\n','decision boundary mismatch')
            with (run/name).open('rb') as f:png=f.read(1024*1024+1)
            cmd=p.observe(png);s.write_json(run/'decisions.json',p.log)
            send(run/'decision.fifo',i,cmd,stop,min(deadline,now+5));state.update(steps=p.steps,issued=list(p.history))
            if cmd=='STOP':state['selected']=True;return
            if cmd=='ABORT':state['error']='visual objective refused';return
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:state['error']=str(exc)


def check_outcome(rows,tiles,steps):
    # Route-template identity is independent of the approved dynamic schedule.
    solar=a.b.check_outcome(rows[:643]);delivery=tile_observation.evaluate(tiles,rows,steps)
    s.require(delivery['status']=='TRANSFER_SEMANTICS_VALID','delivery invalid')
    for stage,count,used,store in zip(delivery['stages'],(1,2,3,4,5),(0,2,2,2,2),(0,0,1,1,1)):
        r=rows[stage['first_later_tick']]
        s.require((r['active_count'],r['power_gen'],r['power_used'],r['power_demand'],r['store'])==(count,4,used,used,store),'settled aggregate differs: '+stage['action'])
    return dict(solar=solar,delivery=delivery)


def execute(runner,rom,validation,parent,output,timing):
    import pt1,telemetry,observe_events
    from supervisor import supervise
    from probe_runtime import capture
    from ingest_run import protocol
    runner=runner.resolve(strict=True);rom=rom.resolve(strict=True);validation=validation.resolve(strict=True)
    for path,h in ((runner,s.RUNNER_SHA),(rom,s.ROM_SHA),(validation,s.VALIDATION_SHA)):
        s.require(s.sha(path.read_bytes())==h,"pinned artifact mismatch: "+path.name)
    ref,prior=reference(parent,timing)
    output.mkdir(parents=True,exist_ok=True);root=Path(tempfile.mkdtemp(prefix="pt3a6-",dir=output.resolve()))
    scenario=root/"seed.json";s.write_json(scenario,route()[:5])
    run=pt1.prepare(rom,validation,scenario,root);print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text());install(run,m,timing)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config","XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state","XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():p.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    v=capture([str(runner),"--version"],run,env)
    s.require(v["status"]=="EXITED" and v["returncode"]==0 and v["output"].strip()==VERSION,"runner version refused")
    s.write_json(run/"environment.json",dict(runner_id=VERSION+"; binary sha256 "+s.RUNNER_SHA,settings_id="fresh HOME/XDG; no persistent save backing; adapter defaults",start_trigger="core reset; 660 boot frames; generated adaptive industry Lua"))
    fifo=run/"decision.fifo";os.mkfifo(fifo,0o600)
    stop=threading.Event();state={};worker=threading.Thread(target=control,args=(run,stop,state,time.monotonic()+WALL,timing),daemon=True)
    worker.start()
    try:process=supervise([str(runner),m["rom"],str(s.BOOT),str(MAX_FRAMES)],run,env,boot=s.BOOT,budget=MAX_FRAMES,wall=WALL,stall=STALL)
    finally:stop.set();worker.join(timeout=2);fifo.unlink()
    s.write_json(run/"process.json",process)
    try:
        s.require(not worker.is_alive() and state.get("selected") and "error" not in state,"controller incomplete: "+str(state.get("error")))
        steps=state["steps"];frames=check_plan(steps,timing,state["decisions"],prior)
        m["steps"]=s.normalized(steps);s.write_json(run/"manifest.json",m);s.write_json(run/"final-scenario.json",steps)
        protocol(process,s.BOOT,frames)
        report=pt1.report(run);s.require(not report["errors"],"native trace invalid")
        observation=telemetry.inspect(run,m);s.write_json(run/"telemetry-report.json",observation);s.require(not observation["errors"],"scalar trace invalid")
        s.write_json(run/"events.json",observe_events.derive(observation,m))
        snap=dict(images=report["screenshots"],png=(run/s.image_names(steps)[-1]).read_bytes(),inputs=s.csv_rows((run/"inputs.csv").read_bytes()),rows=observation["observations"])
        s.check_snapshot(snap,steps);s.check_prefix(ref,snap)
        tile=tile_observation.inspect(run,m,j.SCENARIO,observation,j.TILE_SCHEMA);s.write_json(run/"tile-report.json",tile)
        s.require(tile["status"]=="TRANSFER_SEMANTICS_VALID","tile transfer invalid: "+str(tile))
        tiles=[{k:v if k=="checkpoint" else int(v) for k,v in r.items()} for r in s.csv_rows((run/"tiles.csv").read_bytes())]
        outcome=check_outcome(snap["rows"],tiles,m["steps"]);s.require(outcome["delivery"]==tile,"tile report mismatch")
        s.require(s.sha(rom.read_bytes())==s.ROM_SHA,"source ROM changed")
        verdict=dict(status="ADAPTIVE_INDUSTRY_VALID",native_session_continuous=True,decisions=state["decisions"],issued=state["issued"],final_frame=frames,timing=timing,retrospective_outcome=outcome,scope="adaptive solar confirmation followed by guarded fixed route; delivery independently verified")
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:verdict=dict(status="ADAPTIVE_INDUSTRY_FAILED",error=str(exc),decisions=state.get("decisions",[]))
    s.write_json(run/"adaptive-industry-report.json",verdict);return verdict


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","parent","output"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--timing",choices=a.TIMINGS,required=True);args=p.parse_args()
    try:r=execute(args.runner,args.rom,args.validation,args.parent,args.output,args.timing)
    except (OSError,ValueError,KeyError,TypeError) as exc:print("REFUSED: "+str(exc));return 1
    print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["status"]=="ADAPTIVE_INDUSTRY_VALID" else 1

if __name__=="__main__":raise SystemExit(main())
