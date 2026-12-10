"""PT1.2B.1: prepare and run a trusted local headless adapter in a fresh run."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import pt1
from probe_runtime import capture

def execute(runner, rom, validation, scenario, output, boot=180, budget=None):
    runner=runner.resolve(strict=True)
    if not runner.is_file() or not os.access(runner,os.X_OK):
        raise ValueError("runner must be an executable built from headless/CMakeLists.txt")
    if not 0<=boot<=1200 or budget is not None and not 1<=budget<=pt1.MAX_FRAMES:
        raise ValueError("invalid boot or replay frame budget")
    run=pt1.prepare(rom,validation,scenario,output)
    print(run,flush=True)
    manifest=json.loads((run/"manifest.json").read_text())
    frames=sum(s["frames"] for s in manifest["steps"])
    budget=frames if budget is None else budget
    # Never use inherited home/config or graphical session. This is isolation,
    # not an OS security sandbox. Only use the trusted adapter built locally.
    dirs={k:run/".runtime"/v for k,v in {"HOME":"home","XDG_CONFIG_HOME":"config",
          "XDG_DATA_HOME":"data","XDG_CACHE_HOME":"cache","XDG_STATE_HOME":"state",
          "XDG_RUNTIME_DIR":"runtime","TMPDIR":"tmp"}.items()}
    for p in dirs.values(): p.mkdir(mode=0o700,parents=True)
    env={"PATH":os.defpath,"LC_ALL":"C",**{k:str(v) for k,v in dirs.items()}}
    version=capture([str(runner),"--version"],run,env)
    identity=version["output"].strip()
    fingerprint=pt1.sha(runner.read_bytes())
    if version["status"]!="EXITED" or version["returncode"]!=0 or not re.fullmatch(r"PT1 headless mGBA 0\.10\.5 source [0-9a-f]{40}",identity):
        result={"status":"RUNNER_REFUSED","version_probe":version,"native_replay":"NOT_RUN"}
    else:
        e={"emulator_version":"mGBA 0.10.5 (source build)","frontend":"PT1 headless",
           "runner_id":identity+"; binary sha256 "+fingerprint,
           "bios":"default mGBA BIOS emulation; no external BIOS",
           "settings_id":"fresh HOME/XDG; no persistent save backing; adapter defaults",
           "start_screen":"unverified until screenshot review",
           "start_trigger":f"core reset; {boot} boot frames; load generated Lua; runFrame"}
        (run/"environment.json").write_text(json.dumps(e,indent=2)+"\n")
        command=[str(runner),manifest["rom"],str(boot),str(budget)]
        process=capture(command,run,env,timeout=180,cap=65536)
        report=pt1.report(run)
        result={"status":"REPLAY_EVIDENCE_COMPLETE" if process["status"]=="EXITED" and process["returncode"]==0 and not report["errors"] else "INCOMPLETE_OR_FAILED",
                "runner_sha256":fingerprint,"version":identity,
                "command":[runner.name,manifest["rom"],str(boot),str(budget)],
                "process":process,"report":report,"frame_budget":budget,
                "gameplay_acceptance":"NOT_ASSESSED","native_cleanup":"NOT_ASSESSED"}
    (run/"runner-report.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","scenario"):
        p.add_argument("--"+k,required=True,type=Path)
    p.add_argument("--output",type=Path,default=pt1.HERE/"runs")
    p.add_argument("--boot-frames",type=int,default=180)
    p.add_argument("--budget",type=int,help="optional lower budget for deliberate incomplete replay")
    a=p.parse_args()
    try:
        r=execute(a.runner,a.rom,a.validation,a.scenario,a.output,a.boot_frames,a.budget)
    except (OSError,ValueError,KeyError) as exc:
        print("REFUSED: "+str(exc),file=sys.stderr);return 2
    print(json.dumps(r,indent=2))
    return 0 if r["status"]=="REPLAY_EVIDENCE_COMPLETE" else 1

if __name__=="__main__":
    raise SystemExit(main())
