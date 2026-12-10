"""PT3C.1: RC35E gameplay probes for storage capacity and factory catalogue."""
import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch
import zipfile

from PIL import Image
import adaptive_recording as r
import headless_recording as h
import adaptive_extractor_industry as a
import pt1
import telemetry
import tile_observation as tile
import observe_events
from menu_perception import menu_view, REGIONS
from supervisor import supervise
from ingest_run import protocol

CASES = ("capacity", "factory")
CAP = 7800
BASE = 3600
FACTORY_BOUNDARY = 990
CAPACITY = 20
DIRECTIONS = ("RIGHT", "DOWN", "LEFT", "DOWN", "RIGHT", "DOWN", "LEFT")

def reference(evidence):
    h.archive_check(evidence)
    with zipfile.ZipFile(evidence) as z:
        prefix, steps, images = r.baseline(z, "short-A")
        data = {name: z.read(prefix + name) for name in
                ("inputs.csv", "telemetry.csv", "tiles.csv", "telemetry-report.json", "report.json")}
        h.require(sum(s["frames"] for s in steps) == BASE and len(images) == 93, "short baseline")
        h.require(all(h.sha(z.read(prefix + n)) == digest for n, digest in images.items()),
                  "baseline checkpoint payload")
        return steps, images, data

def step(label, frames, keys=()):
    return {"label":label, "frames":frames, "keys":list(keys)}

def scenario(steps, case):
    if case == "capacity":
        prefix = steps
        suffix = [step("wait_for_storage_capacity",3600), step("observe_capacity_dwell",600)]
        h.require(sum(s["frames"] for s in prefix) == BASE and prefix[-1]["label"] == "observe_transfer",
                  "wrong capacity prefix")
    elif case == "factory":
        matches = [i for i,s in enumerate(steps) if s["label"] == "reopen_for_storage_release"]
        h.require(len(matches) == 1, "factory prefix boundary")
        prefix = steps[:matches[0]+1]
        h.require(sum(s["frames"] for s in prefix) == FACTORY_BOUNDARY, "factory prefix frames")
        suffix = []
        for i,key in enumerate(DIRECTIONS,1):
            suffix += [step("factory_nav_%02d_%s"%(i,key.lower()),6,[key]),
                       step("factory_nav_%02d_release"%i,30)]
    else:
        raise ValueError("unknown case")
    result = prefix + suffix
    pt1.steps(result)
    h.require(sum(s["frames"] for s in result) <= CAP, "probe frame budget")
    return prefix, result

def preflight(evidence, parent, industry, output):
    output.mkdir(parents=True,exist_ok=False)
    lineage = h.lineage(evidence,parent,industry,output/"lineage")
    steps, images, _ = reference(evidence)
    cases = {}
    for case in CASES:
        prefix, full = scenario(steps,case)
        h.write_json(output/(case+"-scenario.json"),full)
        cases[case] = {"prefix_frames":sum(s["frames"] for s in prefix),
                       "frames":sum(s["frames"] for s in full),
                       "checkpoints":len(full)+1,
                       "scenario_sha256":h.file_sha(output/(case+"-scenario.json"))}
    result = {"status":"INDUSTRIAL_PROBE_PREFLIGHT_VALID","native_executed":False,
              "lineage":lineage["status"],"cases":cases}
    h.write_json(output/"preflight.json",result)
    return result

def prefix_match(run, prefix, images, data, report):
    boundary = sum(s["frames"] for s in prefix)
    for name, count in (("inputs.csv",boundary+1),("telemetry.csv",boundary+2),("tiles.csv",boundary+2)):
        actual = (run/name).read_bytes().splitlines()
        expected = data[name].splitlines()
        h.require(len(actual)>=count and len(expected)>=count and actual[:count]==expected[:count],
                  "baseline raw prefix divergence: "+name)
    for name in a.s.image_names(prefix):
        h.require(report["screenshots"][name] == images[name], "baseline screenshot divergence: "+name)

def aligned_tiles(run, scalar):
    rows = a.e.tile_rows((run/"tiles.csv").read_bytes())
    h.require(len(rows)==len(scalar),"tile/scalar counts")
    for t,s in zip(rows,scalar):
        h.require(all(t[k]==s[k] for k in tile.META),"tile/scalar frame alignment")
        for name in tile.TILES:
            for field in tile.FIELDS:
                value=t[name+"_"+field]
                h.require(0<=value<=(3 if field=="power" else 15 if field=="belt_item" else 255),
                          "tile value range")
    return rows

def capacity_outcome(scalar, tiles, boundary=BASE):
    h.require(len(scalar)==len(tiles) and len(tiles)>boundary, "missing capacity observations")
    baseline = scalar[boundary]
    values = [t["storage_machine_in"] for t in tiles[boundary:]]
    h.require(values[0]==6, "wrong initial storage")
    fields = ("mode","active_count","power_gen","power_demand","power_used","scrap","stone","metal","components")
    disruption = next((i for i in range(boundary+1,len(scalar)) if
        any(scalar[i][k]!=baseline[k] for k in fields) or scalar[i]["raid_active"]!=baseline["raid_active"]
        or tiles[i]["storage_building"]!=13 or tiles[i]["extractor_power"]!=2),None)
    stable_end = (disruption-1 if disruption is not None else len(tiles)-1)
    stable = values[:stable_end-boundary+1]
    first_full = next((boundary+i for i,v in enumerate(stable) if v==CAPACITY),None)
    decrease = next((boundary+i for i in range(1,len(stable)) if stable[i]<stable[i-1]),None)
    overflow = next((boundary+i for i,v in enumerate(values) if v>CAPACITY),None)
    dwell = 0 if first_full is None else stable_end-first_full+1
    if overflow is not None or decrease is not None:
        finding = "CAPACITY_INVARIANT_FAILED"
    elif disruption is not None:
        finding = "CAPACITY_WINDOW_INTERRUPTED"
    elif first_full is None:
        finding = "CAPACITY_NOT_REACHED_WITHIN_BUDGET"
    elif dwell < 600:
        finding = "CAPACITY_REACHED_SHORT_DWELL"
    else:
        finding = "CAPACITY_STABLE_600_PLUS_FRAMES"
    changes = [{"frame":boundary+i,"stock":v} for i,v in enumerate(values)
               if i==0 or v!=values[i-1]]
    full_rows = tiles[first_full:stable_end+1] if first_full is not None else []
    return {"finding":finding,"start_stock":values[0],"final_stock":values[-1],
            "max_stock":max(values),"first_full_frame":first_full,"stable_full_observations":dwell,
            "first_disruption_frame":disruption,"first_decrease_frame":decrease,"first_overflow_frame":overflow,
            "stock_changes":changes,"stable_full_extractor_output_max":
            max((t["extractor_machine_out"] for t in full_rows),default=None),
            "stable_full_west_raw_samples":sum(t["west_belt_item"]==1 for t in full_rows),
            "stable_full_south_raw_samples":sum(t["south_belt_item"]==1 for t in full_rows),
            "scope":"raw storage count and sampled upstream cargo; no exact conservation or causal backpressure claim"}

def factory_outcome(run, prefix, full, scalar):
    n = len(prefix)
    boundary = sum(s["frames"] for s in prefix)
    fields = ("scrap","stone","metal","components","active_count","store")
    changes = [i for i in range(boundary+1,len(scalar)) if
               any(scalar[i][k]!=scalar[boundary][k] for k in fields)]
    captures = []
    indices = [n] + list(range(n+2,len(full)+1,2))
    for i in indices:
        name = "%03d_%s.png"%(i,full[i-1]["label"])
        b = (run/name).read_bytes()
        view = menu_view(b)
        with Image.open(io.BytesIO(b)) as source:
            im=source.convert("RGB")
            panel=h.sha(im.crop((0,38,240,148)).tobytes())
            box,_=REGIONS["ready"]
            readiness=h.sha(im.crop(box).tobytes())
        captures.append({"file":name,"frame":sum(s["frames"] for s in full[:i]),
                         "view":view,"panel_sha256":panel,"readiness_crop_sha256":readiness})
    h.require(captures[0]["view"]["category"]=="factory" and
              captures[0]["view"]["highlight"]=="extractor","known factory entry not recognized")
    if changes:
        finding="FACTORY_NAVIGATION_STATE_CHANGED"
    elif any(x["view"]["context"]!="catalogue" or x["view"]["category"]!="factory" for x in captures):
        finding="FACTORY_NAVIGATION_CONTEXT_DIVERGED"
    else:
        finding="FACTORY_NAVIGATION_CAPTURED"
    return {"finding":finding,"captures":captures,"inventory_or_structure_change_frames":changes,
            "distinct_panel_hashes":len({x["panel_sha256"] for x in captures}),
            "scope":"menu navigation only; unrecognized item labels and costs require visual review; no crafting claim"}

def inspect(run, evidence, case):
    steps, images, data = reference(evidence)
    prefix, full = scenario(steps,case)
    m=json.loads((run/"manifest.json").read_text())
    count=sum(s["frames"] for s in full)
    h.require(m["steps"]==pt1.steps(full) and m["rom_sha256"]==a.s.ROM_SHA and
              m["initial_save_sha256"] is None and m["telemetry_sampling"]=="every_frame" and
              m["tile_schema_sha256"]==a.j.TILE_SHA,"probe manifest identity")
    protocol(json.loads((run/"process.json").read_text()),a.s.BOOT,count)
    rep=json.loads((run/"report.json").read_text())
    h.require(rep["status"]=="REPLAY_EVIDENCE_COMPLETE" and not rep["errors"] and
              rep["expected_frames"]==rep["recorded_frames"]==count,"probe replay report")
    prefix_match(run,prefix,images,data,rep)
    with patch.object(telemetry,"FRAME_CAP",CAP):
        tr=telemetry.inspect(run,m)
    h.require(tr["status"]=="TELEMETRY_VALID" and not tr["errors"],"scalar trace")
    scalar=tr["observations"]
    snap={"images":rep["screenshots"],"png":(run/a.s.image_names(full)[-1]).read_bytes(),
          "inputs":a.s.csv_rows((run/"inputs.csv").read_bytes()),"rows":scalar}
    a.s.check_snapshot(snap,full)
    tiles=aligned_tiles(run,scalar)
    hashes=h.frame_index(run,m["steps"],rep["screenshots"])
    if case=="capacity":
        # The original transfer oracle remains scoped to the original schedule.
        delivery=tile.evaluate(tiles[:BASE+1],scalar[:BASE+1],pt1.steps(prefix))
        h.require(delivery["status"]=="TRANSFER_SEMANTICS_VALID","baseline transfer")
        outcome=capacity_outcome(scalar,tiles)
    else:
        outcome=factory_outcome(run,prefix,full,scalar)
    result={"status":"INDUSTRIAL_PROBE_EVIDENCE_VALID","case":case,"native_executed":True,
            "frames":count,"checkpoints":len(rep["screenshots"]),"native_pngs":len(hashes),
            "prefix_frames":sum(s["frames"] for s in prefix),"prefix_parity":True,"outcome":outcome}
    return tr, observe_events.derive(tr,m), {"first":0,"last":count,"sha256":hashes}, result

def native_dir(root,case):
    paths=list((root/case).glob("pt1-*"))
    h.require(len(paths)==1,"expected one run for "+case)
    return paths[0]

def execute(evidence, runner, rom, validation, root, case):
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    dest=root/case
    h.require(not dest.exists(),"case already exists; no retry")
    h.require(shutil.disk_usage(root).free>=3*1024**3,"need 3 GiB free")
    steps,_,_=reference(evidence)
    prefix,full=scenario(steps,case)
    count=sum(s["frames"] for s in full)
    runner,rom,validation,ffmpeg,ffprobe,env,receipt=r.runtime(runner,rom,validation,root)
    dest.mkdir()
    source=dest/"scenario.json"
    h.write_json(source,full)
    run=pt1.prepare(rom,validation,source,dest)
    print(run,flush=True)
    m=json.loads((run/"manifest.json").read_text())
    h.require(h.file_sha(a.j.SCENARIO)==a.j.SCENARIO_SHA and h.file_sha(a.j.TILE_SCHEMA)==a.j.TILE_SHA,
              "calibration route/schema mismatch")
    with patch.object(telemetry,"FRAME_CAP",CAP):
        telemetry.install(run,m,per_frame=True,infrastructure=True)
    tile.install(run,m,a.j.SCENARIO,a.j.TILE_SCHEMA)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    h.require(h.sha(engine.encode())==m["engine_sha256"],"engine identity")
    (run/"video").mkdir()
    new=r.adaptive_engine(engine)
    m["recording_parent_engine_sha256"]=m["engine_sha256"]
    m["engine_sha256"]=h.sha(new.encode())
    m["probe_case"]=case
    m["probe_telemetry_cap"]=CAP
    m["tile_route_template_sha256"]=a.j.SCENARIO_SHA
    (run/"run.lua").write_text(config+"\n"+new)
    h.write_json(run/"manifest.json",m)
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config",
        "XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state",
        "XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values():
        p.mkdir(mode=0o700,parents=True)
    env={**env,**{k:str(v) for k,v in dirs.items()}}
    h.write_json(run/"recording-environment.json",receipt)
    proc=supervise([str(runner),m["rom"],str(a.s.BOOT),str(count)],run,env,
                   boot=a.s.BOOT,budget=count,wall=180,stall=20)
    h.write_json(run/"process.json",proc)
    protocol(proc,a.s.BOOT,count)
    rep=pt1.report(run)
    h.require(not rep["errors"],"fixed replay failed")
    tr,events,index,result=inspect(run,evidence,case)
    for name,obj in (("telemetry-report.json",tr),("events.json",events),
                     ("video-frame-index.json",index)):
        h.write_json(run/name,obj)
    video=run/"gameplay.mp4"
    h.run_checked([ffmpeg,"-nostdin","-v","error","-n","-framerate",h.RATE,
        "-start_number","1","-i","video/frame_%05d.png","-frames:v",str(count),
        "-vf","scale=480:320:flags=neighbor","-c:v","libx264","-crf","18",
        "-pix_fmt","yuv420p","-video_track_timescale","262144","-movflags","+faststart",video.name],
        run,env,180)
    h.write_json(run/"video-probe.json",r.video_check(run,ffmpeg,ffprobe,env,count))
    result["video_sha256"]=h.file_sha(video)
    h.require(h.file_sha(rom)==a.s.ROM_SHA,"source ROM changed")
    h.write_json(run/"industrial-probe-report.json",result)
    return result

def verify(evidence,root):
    results=[]
    for case in CASES:
        run=native_dir(root,case)
        tr,events,index,result=inspect(run,evidence,case)
        for name,obj in (("telemetry-report.json",tr),("events.json",events),("video-frame-index.json",index)):
            h.require(json.loads((run/name).read_text())==obj,"reconstructed report differs: "+name)
        result["video_sha256"]=h.file_sha(run/"gameplay.mp4")
        h.inspect_video(json.loads((run/"video-probe.json").read_text()),result["frames"])
        h.require(json.loads((run/"industrial-probe-report.json").read_text())==result,"probe verdict changed")
        results.append(result)
    return {"status":"INDUSTRIAL_PROBE_EVIDENCE_MATCHED","native_executed":True,"runs":results,
            "scope":"fixed legal-input probes; findings separate from evidence validity"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    for mode in ("preflight","run","verify"):
        s=sub.add_parser(mode)
        s.add_argument("--evidence",type=Path,required=True)
        s.add_argument("--output" if mode=="preflight" else "--root",type=Path,required=True)
        if mode=="preflight":
            for name in ("parent","industry"):
                s.add_argument("--"+name,type=Path,required=True)
        elif mode=="run":
            for name in ("runner","rom","validation"):
                s.add_argument("--"+name,type=Path,required=True)
            s.add_argument("--case",choices=CASES,required=True)
    args=vars(p.parse_args())
    mode=args.pop("mode")
    try:
        result={"preflight":preflight,"run":execute,"verify":verify}[mode](**args)
    except (OSError,ValueError,KeyError,TypeError,IndexError,RuntimeError,StopIteration,
            subprocess.SubprocessError,zipfile.BadZipFile) as exc:
        print("REFUSED:",exc)
        return 1
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
