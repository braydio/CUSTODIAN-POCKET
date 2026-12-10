"""PT2B.1 offline diagnostic contract for immutable accepted RC35E packets.
Not a live adapter, coherent snapshot, fair projection or generic oracle.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROM="1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1"
ELF="7e0d144d8415de6327d5bddd8697a2577d02dd40146462b7dc387caafff3fc5e"
RUNNER="3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d"
CASES={
    "movement":("014f2764debee19cfa1e34d3d1be0438e54282945b1383b4dd1bb6dbdd4ee4f7","dense-A",611,"core"),
    "economy":("0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971","expanded-A",1740,"infrastructure"),
    "transfer":("034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280","tile-A",3426,"infrastructure"),
    "patrol":("1e7f9f8a693215e1222d6eae05de3a13e5db9eb46811cb007959d3cb510e1e01","patrol-A",910,"infrastructure"),
}
SCHEMAS={"core":"b5fe739933d4d55d6e2783c892c8b3bc92a706a1a7085cd6612f57244200c43a",
         "infrastructure":"e1d32f1a65cc5841232434ca0c9608e084a731ece3dbc84483fcc29019f88ec4",
         "transfer":"c4205573563d801ca7a3f3bc8398b3208f7c0668f91d2335d348c6ab565d3de6",
         "patrol":"c56f222b20359fe0a7ba9b3231773cebf0584a008c157b6da87c6cc745b4fdf5"}
META=("checkpoint","relative_frame","emulator_frame")
GROUPS={"game":("mode","menu_confirm","tick","world_clock","raid_active"),
        "operator":("px","py","dir","hp","stamina","attack_kind","locomotion"),
        "inventory":("scrap","stone","metal","components"),
        "infrastructure":("active_count","power_gen","power_used","power_demand","battery_count","battery_capacity","battery_charge","battery_draw","energy_stored","store","solar_watts","tech_level","research_at","research_ticks","raid_target","raid_number")}
TILES={"solar":(34,94),"extractor":(32,94),"storage":(30,94),"west":(32,93),"south":(31,93)}
TILE_FIELDS=("building","machine_in","machine_out","machine_progress","belt_item","power")
PATROL_FIELDS=("x","y","hp","state","alert","wind","cool","raid","kind")


def require(ok,message):
    if not ok: raise ValueError(message)


def digest(b): return hashlib.sha256(b).hexdigest()


def parse_rows(raw,fields):
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8")))
    require(reader.fieldnames is not None and len(reader.fieldnames)==len(fields) and set(reader.fieldnames)==set(fields),"unexpected CSV fields")
    out=[]
    for r in reader:
        require(set(r)==set(fields) and all(v is not None for v in r.values()),"malformed CSV row")
        out.append({k:v if k=="checkpoint" else int(v) for k,v in r.items()})
    return out


def group(values):
    return {"availability":"sampled" if values is not None else "not_sampled","values":values}


def observation(row,action,tile=None,patrol=None):
    groups={k:group({f:row[f] for f in fields} if all(f in row for f in fields) else None) for k,fields in GROUPS.items()}
    groups["structures"]=group(None if tile is None else {k:{"cell":list(xy),"raw":{f:tile[k+"_"+f] for f in TILE_FIELDS}} for k,xy in TILES.items()})
    groups["hostiles"]=group(None if patrol is None else {"slot_0":{"raw":{f:patrol[f] for f in PATROL_FIELDS}}})
    return {"contract_version":1,"access":"privileged_diagnostic_only","consistency":"raw_frame_end_not_atomic",
            **{k:row[k] for k in META},"input":action,"groups":groups}


def normalize(case,path):
    require(case in CASES,"unsupported case")
    expected,prefix,frames,profile=CASES[case]
    raw=path.read_bytes()
    require(digest(raw)==expected,"unapproved archive SHA-256")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None,"invalid ZIP")
        def get(n): return z.read(prefix+"/"+n)
        def obj(n): return json.loads(get(n))
        m=obj("manifest.json"); rr=obj("runner-report.json"); tr=obj("telemetry-report.json")
        require(m["release"]=="RC35E" and m["rom_sha256"]==ROM and m["telemetry_elf_sha256"]==ELF and m["initial_save_sha256"] is None,"release identity")
        require(m.get("telemetry_profile","core")==profile and m["telemetry_schema_sha256"]==SCHEMAS[profile] and m["telemetry_sampling"]=="every_frame","scalar profile identity")
        require(rr["runner_sha256"]==RUNNER and rr["termination"]=="COMPLETED" and rr["source_rom_unchanged"] and tr["status"]=="TELEMETRY_VALID" and not tr["errors"],"incomplete evidence")
        fields=META+tuple(f for k,fs in GROUPS.items() if k!="infrastructure" or profile=="infrastructure" for f in fs)
        rows=parse_rows(get("telemetry.csv"),fields)
        require(len(rows)==frames+1 and rows==tr["observations"],"scalar count/report mismatch")
        schedule=[{"label":s["label"],"mask":s["mask"]} for s in m["steps"] for _ in range(s["frames"])]
        inputs=list(csv.DictReader(io.StringIO(get("inputs.csv").decode())))
        require(len(inputs)==len(schedule)==frames,"input count mismatch")
        for i,(r,a) in enumerate(zip(inputs,schedule),1):
            require((int(r["relative_frame"]),int(r["emulator_frame"]),int(r["requested_mask"]),int(r["observed_mask"]),r["label"])==(i,659+i,a["mask"],a["mask"],a["label"]),"input alignment mismatch")
        require(all(r["relative_frame"]==i and r["emulator_frame"]==(660 if i==0 else 659+i) for i,r in enumerate(rows)),"scalar frame alignment")
        extra=None; extra_name=None
        if case=="transfer":
            require(m["tile_schema_sha256"]==SCHEMAS[case] and obj("tile-report.json")["status"]=="TRANSFER_SEMANTICS_VALID","tile identity/verdict")
            extra_name="tiles.csv"; extra=parse_rows(get(extra_name),META+tuple(t+"_"+f for t in TILES for f in TILE_FIELDS))
        if case=="patrol":
            require(m["patrol_schema_sha256"]==SCHEMAS[case] and obj("patrol-report.json")["status"]=="PATROL_CONTACT_VALID","patrol identity/verdict")
            extra_name="patrol.csv"; extra=parse_rows(get(extra_name),META+PATROL_FIELDS)
        if extra is not None:
            require(len(extra)==len(rows) and all(all(a[k]==b[k] for k in META) for a,b in zip(rows,extra)),"extra stream alignment")
        obs=[observation(r,None if i==0 else schedule[i-1],extra[i] if case=="transfer" else None,extra[i] if case=="patrol" else None) for i,r in enumerate(rows)]
        events=[]
        for ev in obj("events.json")["events"]:
            i=ev["relative_frame"]; f=ev["field"]
            require(0<i<=frames and ev["emulator_frame"]==rows[i]["emulator_frame"] and ev["action"]==schedule[i-1]["label"] and (ev["previous"],ev["observed"])==(rows[i-1][f],rows[i][f]) and rows[i-1][f]!=rows[i][f],"raw event mismatch")
            events.append({"kind":"sampled_scalar_change","interpretation":"raw_not_causal",**ev})
        facts=[]
        # Scope these retrospective checks to accepted immutable lanes only.
        if case in ("economy","transfer"):
            for label,debit,cache in (("solar",585,(1,4,0,0,0)),("extractor",669,(2,4,2,2,0)),("storage",964,(3,4,2,2,1))):
                i=next(j for j in range(debit+1,frames+1) if rows[j]["tick"]>rows[debit]["tick"])
                keys=("active_count","power_gen","power_demand","power_used","store")
                require(tuple(rows[i][k] for k in keys)==cache,"accepted construction cache mismatch")
                facts.append({"kind":"construction_cache_verified","structure":label,"debit_frame":debit,"relative_frame":i,"values":dict(zip(keys,cache)),"rule":"first_subsequent_tick_after_recorded_debit"})
        if case=="transfer":
            start=frames-900
            a,b=extra[start]["storage_machine_in"],extra[-1]["storage_machine_in"]
            require((a,b)==(2,6) and all((r["scrap"],r["stone"])==(2,1) for r in rows[start:]),"accepted transfer mismatch")
            facts.append({"kind":"storage_accumulation_verified","start_frame":start,"relative_frame":frames,"before":a,"after":b,"delta":b-a,"rule":"accepted_neutral_window"})
        if case=="patrol":
            for i in range(731,frames+1):
                if rows[i]["hp"]<rows[i-1]["hp"]:
                    facts.append({"kind":"player_hp_decrease_sampled","relative_frame":i,"before":rows[i-1]["hp"],"after":rows[i]["hp"],"rule":"passive_contact_window_no_unique_attribution"})
        lineage={"case":case,"archive_sha256":expected,"run_member_prefix":prefix,"rom_sha256":ROM,"elf_sha256":ELF,"engine_sha256":m["engine_sha256"],"scalar_schema_sha256":SCHEMAS[profile],"extra_schema_sha256":SCHEMAS[case] if extra is not None else None,"streams":{"telemetry.csv":digest(get("telemetry.csv")),"inputs.csv":digest(get("inputs.csv")),"events.json":digest(get("events.json")),**({extra_name:digest(get(extra_name))} if extra_name else {})}}
    return {"contract_version":1,"access":"privileged_diagnostic_only","policy_eligible":False,"lineage":lineage,"frame_count":frames,"observation_count":len(obs),"observations":obs,"sampled_events":events,"retrospective_facts":facts,"scope":"immutable accepted archive projection; facts are offline, not live state or causal attribution"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("case",choices=CASES); p.add_argument("archive",type=Path); p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        result=normalize(a.case,a.archive)
        data=(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode()
        with a.output.open("xb") as f: f.write(data)
    except (OSError,ValueError,KeyError,TypeError,IndexError,StopIteration,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc)); return 1
    print(json.dumps({"status":"DIAGNOSTIC_CONTRACT_VALID","case":a.case,"observations":result["observation_count"],"sampled_events":len(result["sampled_events"]),"retrospective_facts":len(result["retrospective_facts"]),"output_sha256":digest(data)},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
