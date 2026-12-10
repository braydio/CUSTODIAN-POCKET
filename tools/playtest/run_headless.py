"""PT1.2B.2B: supervised, disposable headless replay."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import pt1
from probe_runtime import capture
from supervisor import supervise
from flash_fixture import prepare_fixture, inspect_fixture
import telemetry
import observe_events
import tile_observation
import patrol_observation

SOURCE_COMMIT="26b7884bc25a5933960f3cdcd98bac1ae14d42e2"

def disposition(process,report,frames,source_unchanged):
    if process["status"]!="EXITED":
        return process["status"]
    rc=process["returncode"]
    if rc==5: return "FRAME_BUDGET_EXHAUSTED"
    if rc==6: return "CANCEL_REQUESTED"
    if rc==3: return "NATIVE_START_ERROR"
    if rc==4: return "NATIVE_REPLAY_ERROR"
    if rc!=0: return "NATIVE_PROCESS_ERROR"
    if not process["reaped"] or not process["cleanup_marker"] or process["last_progress"]!={"phase":"replay","frames":frames}:
        return "PROTOCOL_INCOMPLETE"
    if report["errors"] or not source_unchanged:
        return "EVIDENCE_INVALID"
    return "COMPLETED"

def execute(runner, rom, validation, scenario, output, boot=180, budget=None,
            wall=180.0, stall=10.0, cancel_after=None, flash=False, resume_from=None, suspend_after=None, observe=False, per_frame=False, infrastructure=False, tiles=False, patrol=False):
    runner=runner.resolve(strict=True)
    if not runner.is_file() or not os.access(runner,os.X_OK):
        raise ValueError("runner must be an executable built from headless/CMakeLists.txt")
    if not 0<=boot<=1200 or budget is not None and not 1<=budget<=pt1.MAX_FRAMES:
        raise ValueError("invalid boot or replay frame budget")
    if not math.isfinite(wall) or not 0.1<=wall<=180 or not math.isfinite(stall) or not 0.1<=stall<=60:
        raise ValueError("invalid wall/stall time limit")
    if suspend_after is not None and cancel_after is not None:
        raise ValueError("choose one fault diagnostic")
    if patrol and (not infrastructure or tiles):
        raise ValueError("--patrol-telemetry requires infrastructure profile without tile telemetry")
    if tiles and not infrastructure:
        raise ValueError("--tile-telemetry requires --infrastructure-telemetry")
    if infrastructure and not (observe and per_frame):
        raise ValueError("--infrastructure-telemetry requires --telemetry --frame-telemetry")
    if per_frame and not observe:
        raise ValueError("--frame-telemetry requires --telemetry")
    if observe and flash:
        raise ValueError("PT1.3A telemetry pilot requires no-save mode")
    if resume_from is not None and not flash:
        raise ValueError("cold copy requires --flash-fixture")
    run=pt1.prepare(rom,validation,scenario,output)
    print(run,flush=True)
    manifest=json.loads((run/"manifest.json").read_text())
    frames=sum(s["frames"] for s in manifest["steps"])
    budget=frames if budget is None else budget
    if cancel_after is not None and not 1<=cancel_after<=min(budget,frames-1):
        raise ValueError("cancel threshold must precede replay completion and be within budget")
    if suspend_after is not None and not 1<=suspend_after<=min(budget,frames-1):
        raise ValueError("suspension threshold must precede replay completion and be within budget")
    fixture=prepare_fixture(run,manifest,resume_from) if flash else None
    if observe:
        telemetry.install(run,manifest,per_frame=per_frame,infrastructure=infrastructure)
    if tiles:
        tile_observation.install(run,manifest,scenario)
    if patrol:
        patrol_observation.install(run,manifest)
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
    if version["status"]!="EXITED" or version["returncode"]!=0 or identity!="PT1 headless mGBA 0.10.5 source "+SOURCE_COMMIT+" protocol 2":
        result={"status":"RUNNER_REFUSED","version_probe":version,"native_replay":"NOT_RUN","expected_protocol_version":2}
    else:
        e={"emulator_version":"mGBA 0.10.5 (source build)","frontend":"PT1 headless",
           "runner_id":identity+"; binary sha256 "+fingerprint,
           "bios":"default mGBA BIOS emulation; no external BIOS",
           "settings_id":"fresh HOME/XDG; FLASH1M run-local fixture" if flash else "fresh HOME/XDG; no persistent save backing; adapter defaults",
           "start_screen":"unverified until screenshot review",
           "start_trigger":f"core reset; {boot} boot frames; load generated Lua; runFrame"}
        (run/"environment.json").write_text(json.dumps(e,indent=2)+"\n")
        command=[str(runner),manifest["rom"],str(boot),str(budget)]
        if flash: command.append("--flash-fixture")
        process=supervise(command,run,env,boot=boot,budget=budget,wall=wall,stall=stall,cancel_after=cancel_after,suspend_after=suspend_after)
        try:
            report=pt1.report(run)
        except (OSError,ValueError,KeyError,TypeError) as exc:
            report={"status":"INCOMPLETE_OR_FAILED","errors":["report validation error: "+str(exc)]}
            (run/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        try:
            source_unchanged=pt1.sha(rom.read_bytes())==manifest["rom_sha256"]
        except OSError:
            source_unchanged=False
        termination=disposition(process,report,frames,source_unchanged)
        flash_report=inspect_fixture(*fixture,process) if fixture is not None else None
        if flash_report is not None and termination=="COMPLETED" and not all(flash_report[k] for k in ("ready","valid_size","source_unchanged")):
            termination="FLASH_FIXTURE_INVALID"
        observation=telemetry.inspect(run,manifest) if observe else None
        if observation is not None:
            (run/"telemetry-report.json").write_text(json.dumps(observation,indent=2)+"\n")
            if termination=="COMPLETED" and observation["errors"]:
                termination="TELEMETRY_INVALID"
        event_status=None
        if per_frame and termination=="COMPLETED":
            try:
                events=observe_events.derive(observation,manifest)
                (run/"events.json").write_text(json.dumps(events,indent=2)+"\n")
                event_status=events["status"]
            except (OSError,ValueError,KeyError,TypeError) as exc:
                termination="EVENTS_INVALID"
                event_status="EVENTS_INVALID"
                (run/"events.json").write_text(json.dumps({"status":event_status,"error":str(exc)},indent=2)+"\n")
        tile_status=None
        if tiles and termination=="COMPLETED":
            tile_report=tile_observation.inspect(run,manifest,scenario,observation)
            (run/"tile-report.json").write_text(json.dumps(tile_report,indent=2)+"\n")
            tile_status=tile_report["status"]
            if tile_status!="TRANSFER_SEMANTICS_VALID":
                termination="TILE_SEMANTICS_INVALID"
        patrol_status=None
        if patrol and termination=="COMPLETED":
            patrol_report=patrol_observation.inspect(run,manifest,observation)
            (run/"patrol-report.json").write_text(json.dumps(patrol_report,indent=2)+"\n")
            patrol_status=patrol_report["status"]
            if patrol_status!="PATROL_CONTACT_VALID":
                termination="PATROL_SEMANTICS_INVALID"
        result={"status":"REPLAY_EVIDENCE_COMPLETE" if termination=="COMPLETED" else "INCOMPLETE_OR_FAILED",
                "patrol_status":patrol_status,
                "tile_status":tile_status,
                "event_status":event_status,
                "telemetry_status":None if observation is None else observation["status"],
                "flash_fixture":flash_report,"persistence_acceptance":"NOT_ASSESSED",
                "termination":termination,"source_rom_unchanged":source_unchanged,
                "runner_sha256":fingerprint,"version":identity,
                "command":[runner.name,*command[1:]],
                "process":process,"report":report,"frame_budget":budget,
                "limits":{"wall_seconds":wall,"stall_seconds":stall,"grace_seconds":2.0,"output_bytes":65536,"protocol_bytes":131072,"cancel_after_frames":cancel_after,"suspend_after_frames":suspend_after},
                "gameplay_acceptance":"NOT_ASSESSED","state_determinism":"NOT_ASSESSED",
                "native_cleanup":"MARKER_OBSERVED" if process["cleanup_marker"] else "NOT_OBSERVED"}
    (run/"runner-report.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("runner","rom","validation","scenario"):
        p.add_argument("--"+k,required=True,type=Path)
    p.add_argument("--output",type=Path,default=pt1.HERE/"runs")
    p.add_argument("--boot-frames",type=int,default=180)
    p.add_argument("--budget",type=int,help="optional lower budget for deliberate incomplete replay")
    p.add_argument("--wall-seconds",type=float,default=180)
    p.add_argument("--stall-seconds",type=float,default=10)
    p.add_argument("--cancel-after-frames",type=int,help="diagnostic: request SIGTERM on first qualifying replay heartbeat")
    p.add_argument("--flash-fixture",action="store_true",help="enable isolated 128 KiB flash fixture for exact RC34C.3")
    p.add_argument("--resume-from",type=Path,help="completed managed flash run directory, never a personal .sav")
    p.add_argument("--suspend-after-frames",type=int,help="diagnostic: SIGSTOP own runner at qualifying replay heartbeat; watchdog must terminate")
    p.add_argument("--telemetry",action="store_true",help="read-only RC35E diagnostic checkpoint scalars")
    p.add_argument("--frame-telemetry",action="store_true",help="sample every replay frame, up to 4096 frames; requires --telemetry")
    p.add_argument("--infrastructure-telemetry",action="store_true",help="opt-in exact RC35E infrastructure scalars; requires dense telemetry")
    p.add_argument("--tile-telemetry",action="store_true",help="fixed RC35E transfer-route cell observations; requires infrastructure profile")
    p.add_argument("--patrol-telemetry",action="store_true",help="fixed sentinel observation on exact RC35E patrol schedule")
    a=p.parse_args()
    try:
        r=execute(a.runner,a.rom,a.validation,a.scenario,a.output,
                  boot=a.boot_frames,budget=a.budget,wall=a.wall_seconds,
                  stall=a.stall_seconds,cancel_after=a.cancel_after_frames,
                  flash=a.flash_fixture,resume_from=a.resume_from,
                  suspend_after=a.suspend_after_frames,observe=a.telemetry,per_frame=a.frame_telemetry,infrastructure=a.infrastructure_telemetry,tiles=a.tile_telemetry,patrol=a.patrol_telemetry)
    except (OSError,ValueError,KeyError) as exc:
        print("REFUSED: "+str(exc),file=sys.stderr);return 2
    print(json.dumps(r,indent=2))
    return 0 if r["status"]=="REPLAY_EVIDENCE_COMPLETE" else 1

if __name__=="__main__":
    raise SystemExit(main())
