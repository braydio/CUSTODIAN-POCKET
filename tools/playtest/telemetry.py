"""PT1.3A/PT2A pilot: read-only RC35E checkpoint telemetry, exact-ROM scoped."""
import csv
import io
import json
from pathlib import Path
import re
import pt1

SCHEMA=pt1.HERE/"telemetry"/"rc35e.schema.json"
INFRA_SCHEMA=pt1.HERE/"telemetry"/"rc35e.infrastructure.schema.json"
HOOK="local function screenshot(name)\n"
META=["checkpoint","relative_frame","emulator_frame"]
FRAME_CAP=4096
FRAME_HOOK="        if offset==s.frames then\n"

def schema_for(manifest):
    profile=manifest.get("telemetry_profile","core")
    if profile not in ("core","infrastructure"):
        raise ValueError("unknown telemetry profile")
    raw=(INFRA_SCHEMA if profile=="infrastructure" else SCHEMA).read_bytes()
    s=json.loads(raw)
    if (s.get("profile","core")!=profile or s["schema"]!=1 or s["release"]!=manifest["release"] or
        s["rom_sha256"]!=manifest["rom_sha256"] or s["rom_crc32"]!=manifest["rom_crc32"]):
        raise ValueError("no approved telemetry schema for this ROM")
    seen=set()
    names=set()
    for f in s["fields"]:
        a=f["address"]
        if (not re.fullmatch(r"[a-z][a-z0-9_]*",f["name"]) or f["name"] in names or
            type(a) is not int or a%4 or not 0x03000000<=a<=0x03007ffc or a in seen or
            f["bytes"]!=4 or f["encoding"] not in ("i32le","u32le") or f["min"]>f["max"]):
            raise ValueError("invalid telemetry scalar schema")
        names.add(f["name"]);seen.add(a)
    if not 1<=len(seen)<=32:
        raise ValueError("telemetry field budget exceeded")
    return s,pt1.sha(raw)

def install(run,manifest,per_frame=False,infrastructure=False):
    if infrastructure:
        if not per_frame:
            raise ValueError("infrastructure pilot requires per-frame sampling")
        manifest["telemetry_profile"]="infrastructure"
    s,hash_=schema_for(manifest)
    base=(pt1.HERE/"replay.lua").read_text()
    script=(run/"run.lua").read_text()
    if base.count(HOOK)!=1 or not script.endswith(base) or pt1.sha(base.encode())!=manifest["engine_sha256"]:
        raise ValueError("unrecognized replay engine for telemetry hook")
    if per_frame and sum(step["frames"] for step in manifest["steps"])>FRAME_CAP:
        raise ValueError("per-frame telemetry exceeds 4096-frame pilot budget")
    fields=s["fields"]
    header=",".join(META+[f["name"] for f in fields])
    lines=['local function observe_checkpoint(name)',
           '    local path=Cfg.out.."/telemetry.csv"',
           '    local f=assert(io.open(path,total==0 and "w" or "a"))',
           '    if total==0 then assert(f:write("'+header+'\\n")) end',
           '    local row={name,tostring(total),tostring(emu:currentFrame())}']
    for i,f in enumerate(fields):
        lines.append("    local v%d=emu:read32(0x%08x)"%(i,f["address"]))
        if f["encoding"]=="i32le":
            lines.append("    if v%d>=2147483648 then v%d=v%d-4294967296 end"%(i,i,i))
        # Python expands only the variable index; Lua owns its %d placeholder.
        lines.append(f'    row[#row+1]=string.format("%d",v{i})')
    lines.extend(['    assert(f:write(table.concat(row,",").."\\n"))',
                  '    assert(f:close())','end',HOOK.rstrip(),'    observe_checkpoint(name)'])
    engine=base.replace(HOOK,"\n".join(lines)+"\n",1)
    if per_frame:
        if engine.count(FRAME_HOOK)!=1:
            raise ValueError("unrecognized replay frame hook")
        # Boundary screenshots already sample; sample all other frames once.
        engine=engine.replace(FRAME_HOOK,
            '        if offset~=s.frames then observe_checkpoint(string.format("frame_%05d",total)) end\n'+FRAME_HOOK,1)
        manifest["telemetry_sampling"]="every_frame"
    (run/"run.lua").write_text(script[:-len(base)]+engine)
    manifest["base_engine_sha256"]=manifest["engine_sha256"]
    manifest["engine_sha256"]=pt1.sha(engine.encode())
    manifest["telemetry_schema_sha256"]=hash_
    manifest["telemetry_elf_sha256"]=s["elf_sha256"]
    (run/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return s

def inspect(run,manifest):
    """Verify complete checkpoint alignment and scalar ranges, not gameplay success."""
    errors=[]
    observed=[]
    try:
        schema,hash_=schema_for(manifest)
        if manifest.get("telemetry_schema_sha256")!=hash_ or manifest.get("telemetry_elf_sha256")!=schema["elf_sha256"]:
            raise ValueError("telemetry schema identity mismatch")
        fields=schema["fields"]
        with (run/"inputs.csv").open(newline="") as f:
            trace=list(csv.DictReader(f))
        sampling=manifest.get("telemetry_sampling","checkpoint")
        if sampling not in ("checkpoint","every_frame"):
            raise ValueError("unknown sampling mode")
        expected=[("000_initial",0)]
        total=0
        for i,step in enumerate(manifest["steps"],1):
            end=total+step["frames"]
            if sampling=="every_frame":
                if end>FRAME_CAP:
                    raise ValueError("per-frame telemetry exceeds pilot budget")
                expected.extend(("frame_%05d"%j,j) for j in range(total+1,end))
            total=end
            expected.append(("%03d_%s"%(i,step["label"]),total))
        with (run/"telemetry.csv").open(newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=META+[f["name"] for f in fields]:
                raise ValueError("telemetry header mismatch")
            rows=list(reader)
        if len(rows)!=len(expected) or len(trace)!=total:
            raise ValueError("telemetry or replay count mismatch")
        first=int(trace[0]["emulator_frame"])
        for row,(label,rel) in zip(rows,expected):
            absolute=int(row["emulator_frame"])
            if (None in row or row["checkpoint"]!=label or int(row["relative_frame"])!=rel or
                (absolute not in (first-1,first) if rel==0 else absolute!=int(trace[rel-1]["emulator_frame"]))):
                raise ValueError("checkpoint/frame mismatch: "+label)
            values={}
            for field in fields:
                k=field["name"];v=int(row[k])
                if not field["min"]<=v<=field["max"]:
                    raise ValueError("out-of-range "+k+" at "+label)
                values[k]=v
            observed.append({"checkpoint":label,"relative_frame":rel,"emulator_frame":absolute,**values})
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        errors.append(str(exc))
    return {"status":"TELEMETRY_VALID" if not errors else "TELEMETRY_INVALID",
            "scope":"read-only privileged scalar observations; no player-visible fairness claim",
            "sampling":manifest.get("telemetry_sampling","checkpoint"),
            **({"profile":"infrastructure"} if manifest.get("telemetry_profile")=="infrastructure" else {}),
            "errors":errors,"observations":observed,
            "gameplay_acceptance":"NOT_ASSESSED","state_determinism":"NOT_ASSESSED"}

def compare_csv(a,b):
    """Independent fixed-origin pilot: compare complete telemetry files bytewise."""
    return (a/"telemetry.csv").read_bytes()==(b/"telemetry.csv").read_bytes()
