"""PT2A.4: version-bound, privileged sentinel slot 0 observation pilot."""
import csv
import json
import pt1

SCHEMA=pt1.HERE/"telemetry"/"rc35e.patrol.schema.json"
HOOK="local function observe_checkpoint(name)\n"
META=["checkpoint","relative_frame","emulator_frame"]
LAYOUT=(("x",0,2,0,2047),("y",2,2,0,2047),("hp",12,1,0,8),
        ("state",15,1,0,1),("alert",16,1,0,120),("wind",17,1,0,36),
        ("cool",19,1,0,30),("raid",20,1,0,1),("kind",25,1,0,4))
FIELDS=[f[0] for f in LAYOUT]
SCHEDULE=(("settle",120,0),("confirm",20,1),("release",120,0),
          ("confirm_new_world",20,1),("wait_for_world",210,0),
          ("approach_east",120,16),("approach_north",60,64),("approach_patrol",60,16),
          ("observe_patrol_1",60,0),("observe_patrol_2",60,0),("observe_patrol_3",60,0))

def schema_for(m):
    raw=SCHEMA.read_bytes()
    s=json.loads(raw)
    if (s["schema"]!=1 or s["release"]!=m["release"] or s["rom_sha256"]!=m["rom_sha256"]
        or s["elf_sha256"]!=m["telemetry_elf_sha256"] or m.get("telemetry_profile")!="infrastructure"
        or m.get("telemetry_sampling")!="every_frame" or m.get("initial_save_sha256") is not None
        or tuple((x["label"],x["frames"],x["mask"]) for x in m["steps"])!=SCHEDULE):
        raise ValueError("patrol pilot requires exact RC35E fresh patrol scenario and infrastructure profile")
    if (s["base"],s["bytes"],s["stride"],s["slots"],s["observed_slot"])!=(0x0203b108,286,26,11,0):
        raise ValueError("unapproved enemy pool layout")
    if tuple(tuple(f[k] for k in ("name","offset","width","min","max")) for f in s["fields"])!=LAYOUT:
        raise ValueError("unapproved enemy field layout")
    return s,pt1.sha(raw)

def install(run,m):
    s,h=schema_for(m)
    config,engine=(run/"run.lua").read_text().split("\n",1)
    if pt1.sha(engine.encode())!=m["engine_sha256"] or engine.count(HOOK)!=1:
        raise ValueError("unrecognized generated engine")
    lines=['local function observe_patrol(name)',
           '    local f=assert(io.open(Cfg.out.."/patrol.csv",total==0 and "w" or "a"))',
           '    if total==0 then assert(f:write("'+",".join(META+FIELDS)+'\\n")) end',
           '    local row={name,tostring(total),tostring(emu:currentFrame())}']
    for name,offset,width,lo,hi in LAYOUT:
        a=s["base"]+offset
        expr=f"emu:read8(0x{a:08x})"
        if width==2:
            expr+=f"+256*emu:read8(0x{a+1:08x})"
            lines.append(f"    local v_{name}={expr}")
            lines.append(f"    if v_{name}>=32768 then v_{name}=v_{name}-65536 end")
            expr=f"v_{name}"
        lines.append(f'    row[#row+1]=string.format("%d",{expr})')
    lines+=['    assert(f:write(table.concat(row,",").."\\n"))','    assert(f:close())',
            'end',HOOK.rstrip(),'    observe_patrol(name)']
    engine=engine.replace(HOOK,"\n".join(lines)+"\n",1)
    (run/"run.lua").write_text(config+"\n"+engine)
    m["scalar_engine_sha256"]=m["engine_sha256"]
    m["engine_sha256"]=pt1.sha(engine.encode())
    m["patrol_schema_sha256"]=h
    (run/"manifest.json").write_text(json.dumps(m,indent=2)+"\n")

def evaluate(rows,scalar,steps):
    def require(ok,msg):
        if not ok: raise ValueError(msg)
    require(tuple((s["label"],s["frames"],s["mask"]) for s in steps)==SCHEDULE,"wrong patrol schedule")
    total=sum(s["frames"] for s in steps)
    require(len(rows)==len(scalar)==total+1,"incomplete patrol trace")
    for i,(r,c) in enumerate(zip(rows,scalar)):
        require(r["relative_frame"]==i and all(r[k]==c[k] for k in META),"patrol/scalar alignment mismatch")
        for name,_,_,lo,hi in LAYOUT:
            require(lo<=r[name]<=hi,"patrol field out of bounds: "+name)
    initial=rows[0]
    require((initial["x"],initial["y"],initial["hp"],initial["kind"],initial["raid"],initial["alert"])==(712,1448,4,0,0,0),"unexpected sentinel reset")
    require(all((r["hp"],r["kind"],r["raid"])==(4,0,0) for r in rows),"sentinel identity/HP changed")
    require(all(c["raid_active"]==0 and c["raid_number"]==0 for c in scalar),"unexpected raid")
    wait=sum(s["frames"] for s in steps if not s["label"].startswith("observe_patrol_"))
    require(all(c["mode"]==1 for c in scalar[wait:]),"not in world during passive wait")
    require(scalar[wait]["hp"]==100,"player damage before wait")
    alerts=[i for i in range(1,len(rows)) if rows[i]["alert"]>0 and rows[i]["state"]==1]
    winds=[i for i in range(wait+1,len(rows)) if rows[i-1]["wind"]==0 and rows[i]["wind"]>0]
    damage=[{"relative_frame":i,"emulator_frame":scalar[i]["emulator_frame"],
             "before":scalar[i-1]["hp"],"after":scalar[i]["hp"]}
            for i in range(wait+1,len(rows)) if scalar[i]["hp"]<scalar[i-1]["hp"]]
    require(bool(alerts) and bool(winds),"no active alert/windup observed")
    require(bool(damage) and 0<scalar[-1]["hp"]<100,"no surviving player damage during passive wait")
    require(all((r["px"],r["py"])==(scalar[wait]["px"],scalar[wait]["py"]) for r in scalar[wait:]),"player moved during passive wait")
    require(all(a["hp"]>=b["hp"] for a,b in zip(scalar[wait:],scalar[wait+1:])),"unexpected healing")
    require(any(w<damage[0]["relative_frame"] for w in winds) or rows[wait]["wind"]>0,"no preceding sentinel windup sampled")
    return {"status":"PATROL_CONTACT_VALID","first_alert_frame":alerts[0],
            "idle_start_frame":wait,"windup_entry_frames":winds,"player_hp_decreases":damage,
            "final_player_hp":scalar[-1]["hp"],"final_sentinel_hp":rows[-1]["hp"],
            "scope":"sampled fixed-slot patrol alert/windup and coincident player HP loss; no unique causal attribution, raid, fair perception or balance verdict"}

def inspect(run,m,observation):
    try:
        _,h=schema_for(m)
        if h!=m.get("patrol_schema_sha256") or observation["status"]!="TELEMETRY_VALID" or observation["errors"]:
            raise ValueError("wrong patrol schema or invalid scalar trace")
        with (run/"patrol.csv").open(newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=META+FIELDS: raise ValueError("patrol header mismatch")
            rows=[{k:(v if k=="checkpoint" else int(v)) for k,v in r.items()} for r in reader]
        return evaluate(rows,observation["observations"],m["steps"])
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        return {"status":"PATROL_CONTACT_INVALID","error":str(exc)}
