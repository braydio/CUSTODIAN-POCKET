"""PT1: prepare disposable input replays and validate evidence. Python 3.9+."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import struct
import uuid
import zlib

HERE = Path(__file__).resolve().parent
KEYS = {k: 1 << i for i, k in enumerate(
    "A B SELECT START RIGHT LEFT UP DOWN R L".split())}
MAX_FRAMES = 36000
SMOKE = [
    {"label":"settle","frames":120,"keys":[]},
    {"label":"confirm","frames":2,"keys":["A"]},
    {"label":"release","frames":120,"keys":[]},
    {"label":"walk_right","frames":12,"keys":["RIGHT"]},
    {"label":"stop","frames":8,"keys":[]},
    {"label":"walk_left","frames":12,"keys":["LEFT"]},
    {"label":"sprint_right","frames":12,"keys":["A","RIGHT"]},
    {"label":"release_sprint","frames":12,"keys":[]},
    {"label":"punch","frames":2,"keys":["B"]},
    {"label":"recovery","frames":45,"keys":[]},
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def steps(raw):
    if not isinstance(raw, list) or not 1 <= len(raw) <= 200:
        raise ValueError("scenario must be a list of 1..200 steps")
    out = []
    labels = set()
    for s in raw:
        label, frames, keys = s["label"], s["frames"], s["keys"]
        if not isinstance(label,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", label) or label in labels:
            raise ValueError("invalid or duplicate label")
        if type(frames) is not int or not 1 <= frames <= 3600:
            raise ValueError("frames must be integer 1..3600")
        if not isinstance(keys,list) or len(set(keys)) != len(keys) or any(k not in KEYS for k in keys):
            raise ValueError("invalid keys")
        if {"LEFT","RIGHT"} <= set(keys) or {"UP","DOWN"} <= set(keys):
            raise ValueError("opposed directions")
        labels.add(label)
        out.append({"label":label,"frames":frames,"mask":sum(KEYS[k] for k in keys)})
    if sum(s["frames"] for s in out) > MAX_FRAMES:
        raise ValueError("scenario exceeds frame budget")
    return out

def lua_string(s):
    # Numeric escapes preserve arbitrary UTF-8 and never inject Lua code.
    return '"' + ''.join("\\%03d" % b for b in s.encode("utf-8")) + '"'

def prepare(rom, validation, scenario, output, save=None):
    data = rom.read_bytes()
    v = json.loads(validation.read_text(encoding="utf-8"))
    expected = v.get("rom_sha256") or v.get("sha256")
    if not expected or sha(data) != expected.lower():
        raise ValueError("ROM does not match validation SHA-256")
    if len(data) != v["rom_bytes"] or len(data)<192 or (sum(data[160:190])+0x19)&255:
        raise ValueError("ROM size/header mismatch")
    schedule = steps(json.loads(scenario.read_text(encoding="utf-8")) if scenario else SMOKE)
    run = output.resolve() / ("pt1-" + uuid.uuid4().hex)
    run.mkdir(parents=True, exist_ok=False)
    copy = run / (run.name + ".gba")
    copy.write_bytes(data)
    if save:
        copy.with_suffix(".sav").write_bytes(save.read_bytes())
    crc = "%08x" % (zlib.crc32(data)&0xffffffff)
    manifest = {"schema":1,"release":v.get("release"),"rom":copy.name,
                "rom_sha256":sha(data),"rom_crc32":crc,
                "validation_sha256":sha(validation.read_bytes()),
                "initial_save_sha256":sha(save.read_bytes()) if save else None,
                "steps":schedule,"engine_sha256":sha((HERE/"replay.lua").read_bytes())}
    (run/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    ls = ",".join("{label=%s,frames=%d,mask=%d}"%(lua_string(s["label"]),s["frames"],s["mask"]) for s in schedule)
    config = "PT1_CONFIG={out=%s,crc32=%s,steps={%s}}\n"%(lua_string(run.as_posix()),lua_string(crc),ls)
    (run/"run.lua").write_text(config+(HERE/"replay.lua").read_text(encoding="utf-8"),encoding="utf-8")
    return run

def report(run):
    m = json.loads((run/"manifest.json").read_text(encoding="utf-8"))
    errors = []
    if sha((run/m["rom"]).read_bytes()) != m["rom_sha256"]:
        errors.append("ROM changed")
    expected = [(s["label"],s["mask"]) for s in m["steps"] for _ in range(s["frames"])]
    result = run/"result.txt"
    status = result.read_text(encoding="utf-8").splitlines() if result.exists() else []
    if len(status)<3 or status[0]!="REPLAY_COMPLETE" or status[1]!=str(len(expected)):
        errors.append("no complete replay marker")
    rows = []
    if (run/"inputs.csv").exists():
        with (run/"inputs.csv").open(newline="",encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    if len(rows)!=len(expected):
        errors.append("frame count mismatch")
    first = None
    for i,(r,(label,mask)) in enumerate(zip(rows,expected),1):
        try:
            actual=int(r["emulator_frame"])
            if first is None: first=actual
            if (int(r["relative_frame"])!=i or actual!=first+i-1 or
                int(r["requested_mask"])!=mask or int(r["observed_mask"])!=mask or r["label"]!=label):
                raise ValueError("mismatch")
        except (KeyError,TypeError,ValueError):
            errors.append("input/frame mismatch at row "+str(i))
            break
    images = ["000_initial.png"]+["%03d_%s.png"%(i,s["label"]) for i,s in enumerate(m["steps"],1)]
    hashes = {}
    for name in images:
        p=run/name
        b=p.read_bytes() if p.is_file() else b""
        if len(b)<33 or b[:8]!=b"\x89PNG\r\n\x1a\n" or b[12:16]!=b"IHDR" or struct.unpack(">II",b[16:24])!=(240,160) or not b.endswith(b"IEND\xaeB\x60\x82"):
            errors.append("missing or invalid 240x160 PNG: "+name)
        else:
            hashes[name]=sha(b)
    summary={"status":"REPLAY_EVIDENCE_COMPLETE" if not errors else "INCOMPLETE_OR_FAILED",
             "release":m["release"],"rom_sha256":m["rom_sha256"],"expected_frames":len(expected),
             "recorded_frames":len(rows),"screenshots":hashes,"errors":errors,
             "gameplay_acceptance":"NOT_ASSESSED","native_audio_save_fps_acceptance":"NOT_ASSESSED"}
    (run/"report.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("prepare")
    for k in ("rom","validation"): a.add_argument("--"+k,required=True,type=Path)
    a.add_argument("--scenario",type=Path)
    a.add_argument("--save",type=Path,help="optional explicit disposable copy of an existing save")
    a.add_argument("--output",type=Path,default=HERE/"runs")
    r=sub.add_parser("report")
    r.add_argument("run",type=Path)
    args=p.parse_args()
    if args.command=="prepare":
        run=prepare(args.rom,args.validation,args.scenario,args.output,args.save)
        print(run)
        print("Open ONLY the unique .gba copy in a separate mGBA session; load run.lua while paused.")
    else:
        result=report(args.run)
        print(json.dumps(result,indent=2))
        return int(bool(result["errors"]))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
