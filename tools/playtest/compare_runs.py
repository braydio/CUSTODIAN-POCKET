"""PT1.1: compare two fresh, complete runs; no emulator or gameplay mutations."""
import argparse
import csv
import json
from pathlib import Path
import re
import pt1

REQUIRED_ENV = ("emulator_version", "frontend", "runner_id", "bios",
                "settings_id", "start_screen", "start_trigger")
IDENTITY = ("release", "rom_sha256", "rom_crc32", "validation_sha256",
            "initial_save_sha256", "engine_sha256", "steps")

def inspect(run):
    m = json.loads((run/"manifest.json").read_text(encoding="utf-8"))
    if m.get("schema") != 1 or not re.fullmatch(r"pt1-[0-9a-f]{32}\.gba", m["rom"]):
        raise ValueError("unsupported manifest or ROM filename")
    if m["initial_save_sha256"] is not None:
        raise ValueError("PT1.1 control requires fresh runs without input saves")
    # Revalidate normalized schedule rather than trusting a stored report.
    raw = []
    for s in m["steps"]:
        mask = s["mask"]
        if type(mask) is not int or not 0 <= mask <= 1023:
            raise ValueError("invalid mask")
        raw.append({"label":s["label"], "frames":s["frames"],
                    "keys":[k for k,v in pt1.KEYS.items() if mask & v]})
    if pt1.steps(raw) != m["steps"]:
        raise ValueError("noncanonical schedule")
    e = json.loads((run/"environment.json").read_text(encoding="utf-8"))
    if not isinstance(e,dict) or any(not isinstance(e.get(k),str) or not e[k].strip() for k in REQUIRED_ENV):
        raise ValueError("environment metadata missing")
    r = pt1.report(run)
    if r["errors"]:
        raise ValueError("; ".join(r["errors"]))
    with (run/"inputs.csv").open(newline="",encoding="utf-8") as f:
        first = int(next(csv.DictReader(f))["emulator_frame"])
    return m,e,r,first

def compare(a,b):
    if a.resolve() == b.resolve():
        return {"status":"INVALID_EVIDENCE","reason":"two distinct runs required"}
    try:
        x,y = inspect(a),inspect(b)
    except (OSError,ValueError,KeyError,TypeError,StopIteration) as exc:
        return {"status":"INVALID_EVIDENCE","reason":str(exc)}
    m,e,r,f = x
    n,g,s,h = y
    diff = [k for k in IDENTITY if m.get(k)!=n.get(k)]
    if e!=g: diff.append("environment")
    if f!=h: diff.append("first_emulator_frame")
    if diff:
        return {"status":"INCOMPARABLE","differences":diff}
    names = list(r["screenshots"])
    changed = [k for k in names if r["screenshots"][k]!=s["screenshots"].get(k)]
    return {"status":"DIVERGED" if changed else "MATCHED_BOUNDARIES",
            "release":m["release"],"rom_sha256":m["rom_sha256"],
            "frames":r["recorded_frames"],"checkpoints":len(names),
            "first_emulator_frame":f,"changed_checkpoints":changed,
            "first_changed_checkpoint":changed[0] if changed else None,
            "scope":"PNG byte hashes at scripted boundaries; not whole-state determinism",
            "gameplay_acceptance":"NOT_ASSESSED"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run_a",type=Path)
    p.add_argument("run_b",type=Path)
    args=p.parse_args()
    result=compare(args.run_a,args.run_b)
    print(json.dumps(result,indent=2))
    return {"MATCHED_BOUNDARIES":0,"DIVERGED":1,"INCOMPARABLE":2,"INVALID_EVIDENCE":3}[result["status"]]

if __name__=="__main__":
    raise SystemExit(main())
