"""PT2B.2: read-only ingestion of completed, trusted-local RC35E dense runs.
Consistency verification, not cryptographic attestation or gameplay acceptance.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import re
import stat
import struct

import observation_contract as c
import pt1
import telemetry
import observe_events
import tile_observation
import patrol_observation

VERSION="PT1 headless mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 protocol 2"
VALIDATION="6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0"
BASE="025b8707ee83fc14597ebee771848f946ee9422595f7f8e7cd9e597e552ed247"
ENGINES={"core":"308c759d4e38aa65337a671c91a568b4152e04083cb406a23ef0de8a5d8f30ab",
         "infrastructure":"a0a1bbb83e1f083d277052961fb9d1b8ceb93da4faa84e0f301ed7d5ad2eefa9",
         "transfer":"dedb3b78d0972c7713123605a53476ca21b640114406d8af8083c0558c055cca",
         "patrol":"ba42d1f1a6edb89ff6e6aa5a636966ca06d16708f90a5278a717547ba0405582"}
ARTIFACTS=("manifest.json","environment.json","inputs.csv","result.txt","report.json",
           "runner-report.json","telemetry.csv","telemetry-report.json","events.json")
EXTRAS={"transfer":("tile_schema_sha256","tiles.csv","tile-report.json","tile_status","TRANSFER_SEMANTICS_VALID"),
        "patrol":("patrol_schema_sha256","patrol.csv","patrol-report.json","patrol_status","PATROL_CONTACT_VALID")}
require=c.require


def schedule(steps):
    require(isinstance(steps,list) and 1<=len(steps)<=200,"invalid step count")
    labels=set(); out=[]
    for s in steps:
        label,frames,mask=s["label"],s["frames"],s["mask"]
        require(isinstance(label,str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,40}",label) and label not in labels,"invalid action label")
        require(type(frames) is int and 1<=frames<=3600 and len(out)+frames<=4096,"invalid dense frame budget")
        require(type(mask) is int and 0<=mask<=1023 and mask&48!=48 and mask&192!=192,"invalid controller mask")
        labels.add(label); out.extend({"label":label,"mask":mask} for _ in range(frames))
    return out


def capabilities(m):
    profile=m.get("telemetry_profile","core")
    require(profile in ("core","infrastructure") and m.get("telemetry_sampling")=="every_frame","unsupported scalar profile/sampling")
    selected=[k for k,v in EXTRAS.items() if v[0] in m]
    require(len(selected)<=1 and (not selected or profile=="infrastructure"),"incompatible extension profiles")
    extra=selected[0] if selected else None
    require(m["telemetry_schema_sha256"]==c.SCHEMAS[profile] and m["engine_sha256"]==ENGINES[extra or profile] and m["base_engine_sha256"]==BASE,"unsupported schema/engine identity")
    if extra:
        require(m[EXTRAS[extra][0]]==c.SCHEMAS[extra] and m["scalar_engine_sha256"]==ENGINES[profile],"unsupported extension identity")
    return profile,extra


def read(run,name,limit=16*1024*1024):
    # Fixed known filenames only; trusted local directory, no concurrent writer.
    p=run/name; info=p.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_size<=limit,"nonregular or oversized artifact: "+name)
    return p.read_bytes()


def protocol(process,boot,frames):
    require(type(boot) is int and 0<=boot<=1200,"invalid boot count")
    require(process["status"]=="EXITED" and process["returncode"]==0 and process["protocol_version"]==2 and process["reaped"] is True and process["cleanup_marker"] is True and process["signals"]==[],"incomplete native process")
    expected=[]
    for phase,n in (("boot",boot),("replay",frames)):
        seq=list(range(0,n+1,30))
        if seq[-1]!=n: seq.append(n)
        expected.extend(f"PT1_PROGRESS {phase} {i}\n" for i in seq)
    require(process["protocol_output"]=="".join(expected)+"PT1_CLEANUP complete\n" and process["heartbeat_count"]==len(expected) and process["last_progress"]=={"phase":"replay","frames":frames},"invalid native progress sequence")


def extension_events(rows,actions,extra):
    events=[]
    if rows is None: return events
    fields=tuple(t+"_"+f for t in c.TILES for f in c.TILE_FIELDS) if extra=="transfer" else c.PATROL_FIELDS
    for i,(before,after) in enumerate(zip(rows,rows[1:]),1):
        for f in fields:
            if before[f]!=after[f]:
                events.append({"kind":"sampled_extension_change","interpretation":"raw_not_causal",
                               "extension":extra,"field":f,"relative_frame":i,"emulator_frame":after["emulator_frame"],
                               "action":actions[i-1]["label"],"previous":before[f],"observed":after[f]})
    return events


def ingest(run):
    run=Path(run)
    require(run.is_dir() and not run.is_symlink(),"run must be a local directory")
    raw={n:read(run,n) for n in ARTIFACTS}
    def obj(n): return json.loads(raw[n])
    m=obj("manifest.json"); rr=obj("runner-report.json"); env=obj("environment.json"); report=obj("report.json")
    require(m["schema"]==1 and m["release"]=="RC35E" and m["rom_sha256"]==c.ROM and m["rom_crc32"]=="f808a8a4" and m["validation_sha256"]==VALIDATION and m["telemetry_elf_sha256"]==c.ELF and m["initial_save_sha256"] is None,"unsupported release or save identity")
    profile,extra=capabilities(m)
    actions=schedule(m["steps"]); frames=len(actions)
    require(rr["runner_sha256"]==c.RUNNER and rr["version"]==VERSION and rr["termination"]=="COMPLETED" and rr["status"]=="REPLAY_EVIDENCE_COMPLETE" and rr["source_rom_unchanged"] is True and rr["flash_fixture"] is None and rr["telemetry_status"]=="TELEMETRY_VALID" and rr["event_status"]=="DIAGNOSTIC_EVENTS_DERIVED","unsupported runner or incomplete replay")
    require(env["runner_id"]==VERSION+"; binary sha256 "+c.RUNNER and env["settings_id"]=="fresh HOME/XDG; no persistent save backing; adapter defaults","unsupported runtime settings")
    match=re.fullmatch(r"core reset; (\d+) boot frames; load generated Lua; runFrame",env["start_trigger"])
    require(match is not None,"unknown boot trigger")
    boot=int(match[1]); protocol(rr["process"],boot,frames)
    require(raw["result.txt"].decode().splitlines()==["REPLAY_COMPLETE",str(frames),"visual review required"],"invalid result marker")
    require(rr["report"]==report and report["status"]=="REPLAY_EVIDENCE_COMPLETE" and not report["errors"] and report["release"]==m["release"] and report["rom_sha256"]==c.ROM and report["expected_frames"]==report["recorded_frames"]==frames,"invalid replay report")
    names=["000_initial.png"]+[f"{i:03d}_{s['label']}.png" for i,s in enumerate(m["steps"],1)]
    require(set(report["screenshots"])==set(names),"checkpoint image set mismatch")
    for n in names:
        b=read(run,n,512*1024)
        require(len(b)>=33 and b[:8]==b"\x89PNG\r\n\x1a\n" and b[12:16]==b"IHDR" and struct.unpack(">II",b[16:24])==(240,160) and b.endswith(b"IEND\xaeB\x60\x82") and c.digest(b)==report["screenshots"][n],"checkpoint image mismatch: "+n)
    reader=csv.DictReader(io.StringIO(raw["inputs.csv"].decode()))
    require(reader.fieldnames==["relative_frame","emulator_frame","requested_mask","observed_mask","label"],"input header mismatch")
    trace=list(reader); require(len(trace)==frames,"input count mismatch")
    first=int(trace[0]["emulator_frame"]); require(first==boot,"unexpected frame origin")
    for i,(r,a) in enumerate(zip(trace,actions),1):
        require(None not in r and (int(r["relative_frame"]),int(r["emulator_frame"]),int(r["requested_mask"]),int(r["observed_mask"]),r["label"])==(i,first+i-1,a["mask"],a["mask"],a["label"]),"input alignment mismatch")
    tr=telemetry.inspect(run,m)
    require(tr["status"]=="TELEMETRY_VALID" and not tr["errors"] and tr==obj("telemetry-report.json"),"scalar evidence mismatch")
    events=observe_events.derive(tr,m)
    require(events==obj("events.json"),"event/action report mismatch")
    rows=tr["observations"]; ext=None
    for kind,(key,csvname,reportname,status,verdict) in EXTRAS.items():
        if kind!=extra:
            require(not (run/csvname).exists() and not (run/csvname).is_symlink() and not (run/reportname).exists() and not (run/reportname).is_symlink() and rr.get(status) is None,"undeclared extension artifacts")
            continue
        raw[csvname]=read(run,csvname);raw[reportname]=read(run,reportname)
        if kind=="transfer":
            scenario=pt1.HERE/"scenarios"/"rc35e-first-transfer.json"
            keys="A B SELECT START RIGHT LEFT UP DOWN R L".split()
            expected=[dict(label=s["label"],frames=s["frames"],mask=sum(1<<keys.index(k) for k in s["keys"])) for s in json.loads(scenario.read_text())]
            require(m["steps"]==expected,"unsupported transfer schedule")
            check=tile_observation.inspect(run,m,scenario,tr)
            fields=c.META+tuple(t+"_"+f for t in c.TILES for f in c.TILE_FIELDS)
        else:
            check=patrol_observation.inspect(run,m,tr);fields=c.META+c.PATROL_FIELDS
        require(rr.get(status)==verdict and check["status"]==verdict and check==obj(reportname),"extension evidence mismatch")
        ext=c.parse_rows(raw[csvname],fields)
        require(len(ext)==len(rows) and all(all(a[k]==b[k] for k in c.META) for a,b in zip(rows,ext)),"extension alignment mismatch")
    obs=[c.observation(r,None if i==0 else actions[i-1],ext[i] if extra=="transfer" else None,ext[i] if extra=="patrol" else None) for i,r in enumerate(rows)]
    sampled=[{"kind":"sampled_scalar_change","interpretation":"raw_not_causal",**e} for e in events["events"]]
    lineage={"artifacts":{n:c.digest(b) for n,b in raw.items()},"screenshots":report["screenshots"],"rom_sha256":c.ROM,"elf_sha256":c.ELF,"engine_sha256":m["engine_sha256"],"runner_sha256":c.RUNNER}
    run_id=c.digest(json.dumps(lineage,sort_keys=True,separators=(",",":")).encode())
    return {"contract_version":1,"ingestion_version":1,"access":"privileged_diagnostic_only","policy_eligible":False,
            "status":"RUN_EVIDENCE_CONSISTENT","run_id":run_id,"lineage":lineage,"frame_count":frames,"observation_count":len(obs),
            "capabilities":{"scalar_profile":profile,"extension":extra,"structures":"five_fixed_cells" if extra=="transfer" else "not_sampled","hostiles":"slot_0_only" if extra=="patrol" else "not_sampled","cache_consistency":"may_be_in_flight"},
            "observations":obs,"sampled_events":sampled,"sampled_extension_events":extension_events(ext,actions,extra),
            "action_summaries":events["actions"],"retrospective_facts":[],"gameplay_acceptance":"NOT_ASSESSED",
            "scope":"trusted local completed dense RC35E run evidence; no ROM/binary rehash, atomicity, authentication or causal inference"}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("run",type=Path);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    try:
        out=ingest(a.run);data=(json.dumps(out,sort_keys=True,separators=(",",":"))+"\n").encode()
        with a.output.open("xb") as f: f.write(data)
    except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError) as exc:
        print("REFUSED: "+str(exc));return 1
    print(json.dumps({"status":out["status"],"frames":out["frame_count"],"observations":out["observation_count"],"scalar_events":len(out["sampled_events"]),"extension_events":len(out["sampled_extension_events"]),"output_sha256":c.digest(data)},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
