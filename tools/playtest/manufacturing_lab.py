"""PT3C.2: bounded legal-input manufacturing route calibration and native evidence.

Local route data is supplied explicitly; no arbitrary Lua, memory writes, save
editing, or oracle-driven decisions. A successful replay is not a gameplay pass.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch
import zipfile

import industrial_probe as p
import headless_recording as h
import adaptive_recording as r
import pt1
import telemetry
import tile_observation as tile
import observe_events
from supervisor import supervise
from ingest_run import protocol

C1_SHA = "6ca0ec9d59997e66b49898bd386aa7e183b223a0d815c883f617f0dc26b2f0f7"
SCENARIOS = {"capacity":"fb30135c5961f68ef8d2ef4903f2f8d3dc403a51edb4cae03e4781e0c1b976cb",
             "factory":"70a705f850f800e10bed623dec2e041820e650ca18e9d0f3e08cbf9c6316f66a"}
VIDEOS = ("9f830a8e37d8617dc02370098a078cd25142377413fa9dccb68ed79960c6190c",
          "bb5a77adf64d70bfd1dcd599fb8486b56a88d95ebe9065b2c84d8bd1717291b0")
SOURCE_SHA = "d10524754599d896e618ad85a40118bb1e01963b57a7711c85736c4a651fd51e"
GAME_SHA = "eb3ea74c6ce1da53bd0619e49999b9fbaaf77490b4c66abcb41d98a83e6c1961"
PHASES = ("acquire", "solar", "build", "insert", "observe", "collect")
CAP = 18000
MAX_DISCOVERY = 8
FIELDS = ("building","machine_in","machine_out","machine_progress","belt_item","power")
META = tuple(tile.META)

def scenario_bytes(obj):
    return (json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()

def preflight(evidence,parent,industry,packet,output):
    output.mkdir(parents=True,exist_ok=False)
    p.preflight(evidence,parent,industry,output/"industrial")
    for case,digest in SCENARIOS.items():
        h.require(h.file_sha(output/"industrial"/(case+"-scenario.json"))==digest,
                  "PT3C.1 scenario digest differs: "+case)
    h.require(h.file_sha(packet)==C1_SHA,"wrong PT3C.1 archive")
    with zipfile.ZipFile(packet) as z:
        names=z.namelist()
        h.require(len(names)==len(set(names))==204 and z.testzip() is None,"PT3C.1 ZIP integrity")
        mp4s=[h.sha(z.read(n)) for n in names if n.endswith(".mp4")]
        h.require(sorted(mp4s)==sorted(VIDEOS),"PT3C.1 video digests")
    result={"status":"MANUFACTURING_PREFLIGHT_VALID","native_executed":False,
            "packet_sha256":C1_SHA,"scenario_sha256":SCENARIOS,"source_archive_expected_sha256":SOURCE_SHA}
    h.write_json(output/"preflight.json",result)
    return result

def source_audit(source,output):
    h.require(h.file_sha(source)==SOURCE_SHA,"wrong RC35E source archive")
    output.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(source) as z:
        names=[n for n in z.namelist() if Path(n).name=="game.c"]
        h.require(len(names)==1,"expected one exact game.c")
        data=z.read(names[0])
        h.require(h.sha(data)==GAME_SHA,"game.c digest mismatch")
        # Copy only source text for local inspection, never execute archive code.
        (output/"game.c").write_bytes(data)
        for name in ("ui_rc4.h","approachability.h","persistence.h"):
            found=[n for n in z.namelist() if Path(n).name==name]
            if len(found)==1:
                (output/name).write_bytes(z.read(found[0]))
    result={"status":"MANUFACTURING_SOURCE_VERIFIED","source_sha256":SOURCE_SHA,"game_c_sha256":GAME_SHA}
    h.write_json(output/"source-receipt.json",result)
    return result

def plan_steps(base,plan,final):
    h.require(type(plan) is dict and set(plan)=={"schema","fabricator","phases"} and plan["schema"]==1,
              "plan schema")
    anchor=plan["fabricator"]
    h.require(type(anchor) is dict and set(anchor)=={"x","y","kind"} and
              all(type(anchor[k]) is int for k in anchor),"fabricator anchor schema")
    h.require(0<=anchor["x"]<127 and 0<=anchor["y"]<127 and
              0<anchor["kind"]<=255 and anchor["kind"] not in (11,12,13,25,26),"fabricator anchor/kind")
    phases=plan["phases"]
    h.require(type(phases) is list and 1<=len(phases)<=len(PHASES),"phase count")
    h.require(not final or len(phases)==len(PHASES),"final plan must contain all six phases")
    result=list(base);bounds={};total=sum(s["frames"] for s in result)
    for idx,phase in enumerate(phases):
        h.require(type(phase) is dict and set(phase)=={"name","steps"} and phase["name"]==PHASES[idx],
                  "phase order")
        steps=phase["steps"]
        h.require(type(steps) is list and steps,"empty phase")
        lo=total
        for j,s in enumerate(steps,1):
            h.require(type(s) is dict and set(s)=={"frames","keys"},"step schema")
            result.append({"label":"mfg_%s_%03d"%(phase["name"],j),"frames":s["frames"],"keys":s["keys"]})
            pt1.steps(result)
            total+=s["frames"]
            h.require(total<=CAP,"manufacturing frame budget")
        h.require(steps[-1]["keys"]==[],"phase must end with released controls")
        if phase["name"]=="observe":
            h.require(all(s["keys"]==[] for s in steps) and total-lo>=300,"neutral production window")
        bounds[phase["name"]]=(lo,total)
    return result,bounds

def extra_install(run,m,anchor):
    schema=json.loads(p.a.j.TILE_SCHEMA.read_text())
    h.require(h.file_sha(p.a.j.TILE_SCHEMA)==p.a.j.TILE_SHA,"calibration schema")
    idx=anchor["y"]*128+anchor["x"]
    lines=['local function observe_fabricator(name)',
           '    local f=assert(io.open(Cfg.out.."/fabricator.csv",total==0 and "w" or "a"))',
           '    if total==0 then assert(f:write("'+",".join(META+FIELDS)+'\\n")) end',
           '    local row={name,tostring(total),tostring(emu:currentFrame())}']
    for field in schema["arrays"]:
        addr=field["address"]
        expr=('math.floor(emu:read8(0x%08x)/%d)%%4'%(addr+idx//4,4**(idx%4))
              if field["encoding"]=="packed2" else 'emu:read8(0x%08x)'%(addr+idx))
        lines.append('    row[#row+1]=string.format("%d",'+expr+')')
    lines+=['    assert(f:write(table.concat(row,",").."\\n"))','    assert(f:close())','end']
    config,engine=(run/"run.lua").read_text().split("\n",1)
    h.require(h.sha(engine.encode())==m["engine_sha256"],"engine identity")
    target="local function observe_checkpoint(name)\n"
    engine=h.replace_once(engine,target,"\n".join(lines)+"\n"+target+"    observe_fabricator(name)\n")
    m["engine_sha256"]=h.sha(engine.encode())
    m["fabricator_anchor"]=anchor
    (run/"run.lua").write_text(config+"\n"+engine)
    h.write_json(run/"manifest.json",m)

def extra_rows(run,scalar):
    with (run/"fabricator.csv").open(newline="") as f:
        reader=csv.DictReader(f)
        h.require(reader.fieldnames==list(META+FIELDS),"fabricator columns")
        rows=[{k:v if k=="checkpoint" else int(v) for k,v in x.items()} for x in reader]
    h.require(len(rows)==len(scalar),"fabricator count")
    for t,s in zip(rows,scalar):
        h.require(all(t[k]==s[k] for k in META),"fabricator alignment")
        h.require(all(0<=t[k]<=(3 if k=="power" else 15 if k=="belt_item" else 255)
                      for k in FIELDS),"fabricator value range")
    return rows

def outcome(scalar,extra,bounds,anchor):
    """Separate measured phases; conservative 2 scrap -> 1 metal candidate oracle."""
    def ends(name):
        lo,hi=bounds[name]
        return scalar[lo],scalar[hi],extra[lo],extra[hi]
    checks={};metrics={}
    if "acquire" in bounds:
        b,e,_,_=ends("acquire")
        checks["initial_metal_acquired"]=e["metal"]>b["metal"]
        metrics["acquire_inventory"]={k:[b[k],e[k]] for k in ("scrap","stone","metal","components")}
    if "solar" in bounds:
        b,e,_,_=ends("solar")
        checks["generation_expanded"]=e["power_gen"]>=8 and e["active_count"]>b["active_count"]
        metrics["solar_power"]=[b["power_gen"],e["power_gen"]]
    if "build" in bounds:
        b,e,t,u=ends("build")
        checks["new_powered_fabricator_anchor"]=(t["building"]==0 and u["building"]==anchor["kind"]
            and u["power"]==2 and e["active_count"]==b["active_count"]+1
            and e["power_demand"]==b["power_demand"]+3 and e["power_gen"]>=e["power_demand"]
            and e["power_used"]==e["power_demand"] and u["machine_out"]==0)
        metrics["build_inventory_delta"]={k:e[k]-b[k] for k in ("scrap","stone","metal","components")}
        metrics["build_power"]={k:e[k] for k in ("power_gen","power_used","power_demand")}
    if "insert" in bounds:
        b,e,t,u=ends("insert")
        lo,hi=bounds["insert"]
        checks["input_debit_and_buffer"]=b["scrap"]-e["scrap"]>=2 and any(
            x["machine_in"]>t["machine_in"] for x in extra[lo+1:hi+1])
        metrics["insert_scrap_delta"]=e["scrap"]-b["scrap"]
    if "observe" in bounds:
        b,e,t,u=ends("observe")
        lo,hi=bounds["observe"]
        # Permit completion during insertion, but require another observed
        # output increase during the neutral interval to call this confirmed.
        first=next((i for i in range(lo+1,hi+1)
                    if extra[i]["machine_out"]>extra[i-1]["machine_out"]),None)
        checks["neutral_output_growth"]=first is not None and u["machine_out"]>t["machine_out"]
        checks["neutral_recipe_evidence"]= (t["machine_in"]-u["machine_in"] ==
            2*(u["machine_out"]-t["machine_out"]) and u["machine_out"]>t["machine_out"])
        checks["neutral_power_and_inventory_stable"]=all(
            x["building"]==anchor["kind"] and x["power"]==2 and
            all(s[k]==b[k] for k in ("scrap","metal","stone","components","active_count"))
            for x,s in zip(extra[lo:hi+1],scalar[lo:hi+1]))
        metrics["production"]={"first_output_increase_frame":first,
            "input":[t["machine_in"],u["machine_in"]],"output":[t["machine_out"],u["machine_out"]],
            "progress_max":max(x["machine_progress"] for x in extra[lo:hi+1])}
    if "collect" in bounds:
        b,e,t,u=ends("collect")
        produced=t["machine_out"]-u["machine_out"]
        checks["metal_collected_from_buffer"]=produced>0 and e["metal"]-b["metal"]==produced
        metrics["collection"]={"metal_delta":e["metal"]-b["metal"],"buffer_decrease":produced}
    complete=tuple(bounds)==PHASES
    status=("MANUFACTURING_TRACE_CANDIDATE_PASS" if complete and all(checks.values()) else
            "MANUFACTURING_OBJECTIVE_NOT_CONFIRMED" if complete else "MANUFACTURING_ROUTE_DISCOVERY")
    return {"finding":status,"checks":checks,"metrics":metrics,
            "scope":"source-calibrated or visually reviewed anchor; sampled raw buffers, no claim of general conservation"}

def execute(evidence,plan,runner,rom,validation,root,case,final=False):
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    h.require(case not in (".","..") and (case in ("final-A","final-B") if final else
              case in tuple("discovery-%02d"%i for i in range(1,MAX_DISCOVERY+1))),"case ID")
    dest=root/case
    h.require(not dest.exists(),"case already exists")
    if not final:
        prior=sum(1 for x in root.iterdir() if x.name.startswith("discovery-"))
        h.require(prior<MAX_DISCOVERY,"discovery run limit")
    else:
        h.require(shutil.disk_usage(root).free>=3*1024**3,"need 3 GiB free")
    base,images,data=p.reference(evidence)
    plan_obj=json.loads(plan.read_text())
    full,bounds=plan_steps(base,plan_obj,final)
    if final:
        digest=h.sha(scenario_bytes(plan_obj))
        candidates=[]
        for directory in root.glob("discovery-*"):
            for report in directory.glob("pt1-*/manufacturing-report.json"):
                x=json.loads(report.read_text())
                if x.get("plan_sha256")==digest and x.get("outcome",{}).get("finding")=="MANUFACTURING_TRACE_CANDIDATE_PASS":
                    candidates.append(report)
        h.require(candidates,"final route needs a matching successful discovery trace")
        if case=="final-B":
            prior=list((root/"final-A").glob("pt1-*/manufacturing-report.json"))
            h.require(len(prior)==1,"final-A required before final-B")
            x=json.loads(prior[0].read_text())
            h.require(x.get("plan_sha256")==digest and x.get("outcome",{}).get("finding")=="MANUFACTURING_TRACE_CANDIDATE_PASS",
                      "final-A route or outcome mismatch")
    count=sum(s["frames"] for s in full)
    runner,rom,validation,ffmpeg,ffprobe,env,receipt=r.runtime(runner,rom,validation,root)
    dest.mkdir()
    h.write_json(dest/"plan.json",plan_obj)
    h.write_json(dest/"scenario.json",full)
    run=pt1.prepare(rom,validation,dest/"scenario.json",dest)
    print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text())
    with patch.object(telemetry,"FRAME_CAP",CAP):
        telemetry.install(run,m,per_frame=True,infrastructure=True)
    tile.install(run,m,p.a.j.SCENARIO,p.a.j.TILE_SCHEMA)
    extra_install(run,m,plan_obj["fabricator"])
    if final:
        config,engine=(run/"run.lua").read_text().split("\n",1)
        (run/"video").mkdir()
        new=r.adaptive_engine(engine)
        m["engine_sha256"]=h.sha(new.encode())
        (run/"run.lua").write_text(config+"\n"+new)
        h.write_json(run/"manifest.json",m)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config",
          "XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state",
          "XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for d in dirs.values(): d.mkdir(mode=0o700,parents=True)
    env={**env,**{k:str(v) for k,v in dirs.items()}}
    h.write_json(run/"recording-environment.json",receipt)
    proc=supervise([str(runner),m["rom"],str(p.a.s.BOOT),str(count)],run,env,
                   boot=p.a.s.BOOT,budget=count,wall=180,stall=20)
    h.write_json(run/"process.json",proc)
    protocol(proc,p.a.s.BOOT,count)
    rep=pt1.report(run)
    h.require(not rep["errors"],"replay invalid")
    p.prefix_match(run,base,images,data,rep)
    with patch.object(telemetry,"FRAME_CAP",CAP):
        tr=telemetry.inspect(run,m)
    h.require(tr["status"]=="TELEMETRY_VALID","scalar trace")
    scalar=tr["observations"]
    snap={"images":rep["screenshots"],"png":(run/p.a.s.image_names(full)[-1]).read_bytes(),
          "inputs":p.a.s.csv_rows((run/"inputs.csv").read_bytes()),"rows":scalar}
    p.a.s.check_snapshot(snap,full)
    p.aligned_tiles(run,scalar)
    extra=extra_rows(run,scalar)
    result={"status":"MANUFACTURING_EVIDENCE_VALID","case":case,"final":final,"frames":count,
            "plan_sha256":h.file_sha(dest/"plan.json"),"prefix_parity":True,
            "outcome":outcome(scalar,extra,bounds,plan_obj["fabricator"])}
    h.write_json(run/"telemetry-report.json",tr)
    h.write_json(run/"events.json",observe_events.derive(tr,m))
    if final:
        hashes=h.frame_index(run,m["steps"],rep["screenshots"])
        h.write_json(run/"video-frame-index.json",{"first":0,"last":count,"sha256":hashes})
        video=run/"gameplay.mp4"
        h.run_checked([ffmpeg,"-nostdin","-v","error","-n","-framerate",h.RATE,
            "-start_number","1","-i","video/frame_%05d.png","-frames:v",str(count),
            "-vf","scale=480:320:flags=neighbor","-c:v","libx264","-crf","18",
            "-pix_fmt","yuv420p","-video_track_timescale","262144","-movflags","+faststart",video.name],
            run,env,180)
        h.write_json(run/"video-probe.json",r.video_check(run,ffmpeg,ffprobe,env,count))
        result["video_sha256"]=h.file_sha(video)
    h.require(h.file_sha(rom)==p.a.s.ROM_SHA,"source ROM changed")
    h.write_json(run/"manufacturing-report.json",result)
    return result

def verify(evidence,root):
    base,images,data=p.reference(evidence)
    results=[]; first=None
    for case in ("final-A","final-B"):
        dest=root/case
        paths=list(dest.glob("pt1-*"))
        h.require(len(paths)==1,"expected one final run")
        run=paths[0]
        plan=json.loads((dest/"plan.json").read_text())
        full,bounds=plan_steps(base,plan,True)
        m=json.loads((run/"manifest.json").read_text())
        h.require(m["steps"]==pt1.steps(full) and m["fabricator_anchor"]==plan["fabricator"],"final manifest")
        count=sum(s["frames"] for s in full)
        protocol(json.loads((run/"process.json").read_text()),p.a.s.BOOT,count)
        rep=json.loads((run/"report.json").read_text())
        h.require(rep["status"]=="REPLAY_EVIDENCE_COMPLETE" and not rep["errors"],"final replay")
        p.prefix_match(run,base,images,data,rep)
        with patch.object(telemetry,"FRAME_CAP",CAP):
            tr=telemetry.inspect(run,m)
        h.require(tr["status"]=="TELEMETRY_VALID","final scalar")
        scalar=tr["observations"]
        snap={"images":rep["screenshots"],"png":(run/p.a.s.image_names(full)[-1]).read_bytes(),
              "inputs":p.a.s.csv_rows((run/"inputs.csv").read_bytes()),"rows":scalar}
        p.a.s.check_snapshot(snap,full)
        p.aligned_tiles(run,scalar)
        extra=extra_rows(run,scalar)
        verdict=outcome(scalar,extra,bounds,plan["fabricator"])
        hashes=h.frame_index(run,m["steps"],rep["screenshots"])
        h.require(json.loads((run/"video-frame-index.json").read_text())==
                  {"first":0,"last":count,"sha256":hashes},"frame index")
        report=json.loads((run/"manufacturing-report.json").read_text())
        expected={"status":"MANUFACTURING_EVIDENCE_VALID","case":case,"final":True,"frames":count,
                  "plan_sha256":h.file_sha(dest/"plan.json"),"prefix_parity":True,"outcome":verdict,
                  "video_sha256":h.file_sha(run/"gameplay.mp4")}
        h.require(report==expected,"final outcome reconstruction")
        h.inspect_video(json.loads((run/"video-probe.json").read_text()),count)
        identity=(h.file_sha(dest/"plan.json"),hashes,
                  tuple(h.file_sha(run/n) for n in ("inputs.csv","telemetry.csv","tiles.csv","fabricator.csv")),verdict)
        if first is None: first=identity
        else: h.require(first==identity,"final repeat divergence")
        results.append(report)
    return {"status":"MANUFACTURING_REPEAT_EVIDENCE_MATCHED","native_executed":True,
            "finding":results[0]["outcome"]["finding"],"runs":results}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="mode",required=True)
    for mode in ("preflight","source","discover","final","verify"):
        s=sub.add_parser(mode)
        if mode=="source":
            s.add_argument("--source",type=Path,required=True)
            s.add_argument("--output",type=Path,required=True)
            continue
        s.add_argument("--evidence",type=Path,required=True)
        s.add_argument("--output" if mode=="preflight" else "--root",type=Path,required=True)
        if mode=="preflight":
            for name in ("parent","industry","packet"):
                s.add_argument("--"+name,type=Path,required=True)
        if mode in ("discover","final"):
            for name in ("plan","runner","rom","validation"):
                s.add_argument("--"+name,type=Path,required=True)
            s.add_argument("--case",required=True)
    args=vars(parser.parse_args());mode=args.pop("mode")
    try:
        if mode in ("discover","final"): result=execute(**args,final=mode=="final")
        else: result={"preflight":preflight,"source":source_audit,"verify":verify}[mode](**args)
    except (OSError,ValueError,KeyError,TypeError,IndexError,RuntimeError,StopIteration,
            subprocess.SubprocessError,zipfile.BadZipFile) as exc:
        print("REFUSED:",exc);return 1
    print(json.dumps(result,indent=2,sort_keys=True));return 0

if __name__=="__main__":
    raise SystemExit(main())
