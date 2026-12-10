"""PT2A.3 fixed-cell raw tile samples; RC35E first-transfer only."""
import csv
import json
import pt1

SCHEMA=pt1.HERE/"telemetry"/"rc35e.transfer.schema.json"
HOOK="local function observe_checkpoint(name)\n"
META=["checkpoint","relative_frame","emulator_frame"]
FIELDS=("building","machine_in","machine_out","machine_progress","belt_item","power")
TILES=("solar","extractor","storage","west","south")

def schema_for(m,scenario,schema_path=None):
    # Resolve the legacy default at call time; explicit route schemas take precedence.
    schema_path=SCHEMA if schema_path is None else schema_path
    raw=schema_path.read_bytes()
    s=json.loads(raw)
    if (s["schema"]!=1 or s["release"]!=m["release"] or s["rom_sha256"]!=m["rom_sha256"]
        or s["elf_sha256"]!=m["telemetry_elf_sha256"] or m.get("telemetry_profile")!="infrastructure"
        or m.get("telemetry_sampling")!="every_frame" or s["scenario_sha256"]!=pt1.sha(scenario.read_bytes())):
        raise ValueError("tile observation requires exact RC35E transfer scenario and infrastructure profile")
    if (s["map_width"],s["map_height"])!=(128,128) or tuple(t["name"] for t in s["tiles"])!=TILES or tuple(a["name"] for a in s["arrays"])!=FIELDS:
        raise ValueError("invalid tile schema shape")
    for a in s["arrays"]:
        size=4096 if a["name"]=="power" else 16384
        if a["bytes"]!=size or a["encoding"]!=("packed2" if size==4096 else "u8") or not 0x02000000<=a["address"]<=0x02040000-size:
            raise ValueError("invalid tile array range")
    if any(not (0<=t["x"]<128 and 0<=t["y"]<128) for t in s["tiles"]):
        raise ValueError("invalid tile coordinates")
    return s,pt1.sha(raw)

def columns():
    return META+[t+"_"+f for t in TILES for f in FIELDS]

def install(run,m,scenario,schema_path=None):
    s,h=schema_for(m,scenario,schema_path)
    script=(run/"run.lua").read_text()
    config,engine=script.split("\n",1)
    if pt1.sha(engine.encode())!=m["engine_sha256"] or engine.count(HOOK)!=1:
        raise ValueError("unrecognized generated telemetry engine")
    lines=['local function observe_tiles(name)',
           '    local f=assert(io.open(Cfg.out.."/tiles.csv",total==0 and "w" or "a"))',
           '    if total==0 then assert(f:write("'+",".join(columns())+'\\n")) end',
           '    local row={name,tostring(total),tostring(emu:currentFrame())}']
    for tile in s["tiles"]:
        i=tile["y"]*128+tile["x"]
        for a in s["arrays"]:
            if a["encoding"]=="packed2":
                expr=f'math.floor(emu:read8(0x{a["address"]+i//4:08x})/{4**(i%4)})%4'
            else:
                expr=f'emu:read8(0x{a["address"]+i:08x})'
            lines.append(f'    row[#row+1]=string.format("%d",{expr})')
    lines+=['    assert(f:write(table.concat(row,",").."\\n"))','    assert(f:close())','end',HOOK.rstrip(),'    observe_tiles(name)']
    engine=engine.replace(HOOK,"\n".join(lines)+"\n",1)
    (run/"run.lua").write_text(config+"\n"+engine)
    m["scalar_engine_sha256"]=m["engine_sha256"]
    m["engine_sha256"]=pt1.sha(engine.encode())
    m["tile_schema_sha256"]=h
    (run/"manifest.json").write_text(json.dumps(m,indent=2)+"\n")

def evaluate(rows,scalar,steps):
    if len(rows)!=len(scalar) or not rows:
        raise ValueError("missing tile observations")
    for r,c in zip(rows,scalar):
        if any(r[k]!=c[k] for k in META):
            raise ValueError("tile/scalar alignment mismatch")
        for t in TILES:
            for f in FIELDS:
                value=r[t+"_"+f]
                limit=3 if f=="power" else 15 if f=="belt_item" else 255
                if not 0<=value<=limit:
                    raise ValueError("tile value out of range")
    bounds={};total=0
    for step in steps:
        bounds[step["label"]]=(total,total+step["frames"])
        total+=step["frames"]
    if len(rows)!=total+1:
        raise ValueError("tile count differs from schedule")
    def require(ok,msg):
        if not ok: raise ValueError(msg)
    stages=[]
    for label,tile,kind,before,after in (
        ("place_solar","solar",11,12,8),("place_extractor","extractor",12,8,3),
        ("place_storage","storage",13,3,0),("place_west","west",26,4,3),("place_south","south",25,3,2)):
        lo=bounds[label][0]; hi=bounds[label+"_release"][1]
        require(scalar[lo]["scrap"]==before and scalar[hi]["scrap"]==after,label+": inventory gate")
        changes=[i for i in range(lo+1,hi+1) if scalar[i]["scrap"]!=scalar[i-1]["scrap"]]
        require(len(changes)==1,label+": debit gate")
        d=changes[0]
        # Placement precedes synchronous status(); next tick only after return.
        nxt=next((i for i in range(d+1,min(total,d+120)+1) if scalar[i]["tick"]>scalar[d]["tick"]),None)
        require(nxt is not None and rows[nxt][tile+"_building"]==kind,label+": anchor kind at subsequent tick")
        require(all(r[tile+"_building"]==kind for r in rows[nxt:]),label+": anchor not retained")
        stages.append({"action":label,"debit_frame":d,"first_later_tick":nxt,"kind":kind})
    start=bounds["place_south"][0]; end=bounds["observe_transfer"][1]
    require(rows[start]["storage_machine_in"]==0,"storage nonempty before route completed")
    require(rows[end]["storage_machine_in"]>0 and rows[end]["storage_machine_in"]<=20,"no valid delivered stock")
    require(scalar[end]["scrap"]==2 and scalar[end]["stone"]==1 and scalar[end]["mode"]==1,"final inventory/mode")
    require(scalar[end]["power_gen"]==4 and scalar[end]["power_used"]==2 and scalar[end]["power_demand"]==2 and scalar[end]["active_count"]==5,"final aggregate state")
    require(rows[end]["extractor_power"]==2,"extractor power state")
    require(all(s["mask"]==0 for s in steps if s["label"]=="observe_transfer"),"transfer wait is not idle")
    wait=bounds["observe_transfer"][0]
    require(rows[end]["storage_machine_in"]>rows[wait]["storage_machine_in"],"no additional delivery during idle")
    require(all((c["scrap"],c["stone"],c["mode"])==(2,1,1) for c in scalar[wait:end+1]),"carried inventory/mode changed during idle")
    require(all(0<=a["storage_machine_in"]<=b["storage_machine_in"]<=20 for a,b in zip(rows[wait:end],rows[wait+1:end+1])),"storage stock decreased or exceeded capacity during idle")
    payload={t:[r["relative_frame"] for r in rows if r[t+"_belt_item"]==1 and r[t+"_building"] in (25,26)] for t in ("west","south")}
    require(all(payload.values()),"missing observed raw cargo on a route belt")
    return {"status":"TRANSFER_SEMANTICS_VALID","stages":stages,
            "storage_raw_final":rows[end]["storage_machine_in"],"storage_raw_at_wait_start":rows[bounds["observe_transfer"][0]]["storage_machine_in"],
            "belt_raw_sample_counts":{t:len(v) for t,v in payload.items()},
            "first_belt_raw_frames":{t:v[0] for t,v in payload.items()},
            "scope":"fixed legal-input two-belt route; asynchronous raw bytes; no exact conservation or general atomicity claim"}

def inspect(run,m,scenario,observation,schema_path=None):
    try:
        _,h=schema_for(m,scenario,schema_path)
        if h!=m.get("tile_schema_sha256") or observation["status"]!="TELEMETRY_VALID":
            raise ValueError("wrong tile schema or invalid scalar observations")
        with (run/"tiles.csv").open(newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=columns(): raise ValueError("tile header mismatch")
            rows=[{k:(v if k=="checkpoint" else int(v)) for k,v in row.items()} for row in reader]
        return evaluate(rows,observation["observations"],m["steps"])
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        return {"status":"TRANSFER_SEMANTICS_INVALID","error":str(exc)}
