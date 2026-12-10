"""RC35E paced economy: verify construction at a source-grounded later tick.

Offline only. Raw observations remain asynchronous, including transient cache
resets. This check is specific to this scenario and is not a generic oracle.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROM="1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1"
SCENARIO="11b6170bb32e5eb7b3b1a78167863c27e44baef4e093e54e61bb552a2c3c6902"
CORE_SCHEMA="b5fe739933d4d55d6e2783c892c8b3bc92a706a1a7085cd6612f57244200c43a"
ELF="7e0d144d8415de6327d5bddd8697a2577d02dd40146462b7dc387caafff3fc5e"
RUNNER="3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d"
SCHEMA="e1d32f1a65cc5841232434ca0c9608e084a731ece3dbc84483fcc29019f88ec4"
STAGES=(
    ("place_solar",(12,8),(8,6),(1,4,0,0,0)),
    ("place_extractor",(8,6),(3,3),(2,4,2,2,0)),
    ("place_storage",(3,3),(0,1),(3,4,2,2,1)),
)
CACHE=("active_count","power_gen","power_demand","power_used","store")


def require(condition,message):
    if not condition:
        raise ValueError(message)


def evaluate(rows,steps):
    bounds={}; total=0
    for step in steps:
        label=step["label"]
        require(label not in bounds,"duplicate action")
        bounds[label]=(total,total+step["frames"])
        total+=step["frames"]
    require(len(rows)==total+1 and all(r["relative_frame"]==i for i,r in enumerate(rows)),"incomplete dense sequence")
    def inventory(r): return (r["scrap"],r["stone"])
    def cache(r): return tuple(r[k] for k in CACHE)
    require(inventory(rows[bounds["harvest_scrap_release"][1]])==(12,8),"harvest inventory")
    result=[]
    for i,(label,before,after,want) in enumerate(STAGES):
        start=bounds[label][0]
        end=bounds[label+"_release"][1]
        limit=bounds[STAGES[i+1][0]][0] if i+1<len(STAGES) else bounds["exit_build"][0]
        require(start<end<=limit,"invalid construction windows")
        require(inventory(rows[start])==before and inventory(rows[end])==after,label+": inventory gate")
        changes=[j for j in range(start+1,end+1) if inventory(rows[j])!=inventory(rows[j-1])]
        require(len(changes)==1,label+": expected exactly one material debit")
        debit=changes[0]
        require(all(inventory(r)==after for r in rows[debit:limit+1]),label+": unexpected inventory change")
        tick=rows[debit]["tick"]
        successor=next((j for j in range(debit+1,limit+1) if rows[j]["tick"]!=tick),None)
        require(successor is not None and rows[successor]["tick"]>tick,label+": no subsequent simulation tick before next stage")
        require(cache(rows[successor])==want,label+": incorrect cache at first subsequent tick")
        require(all(cache(r)==want for r in rows[successor:limit+1]),label+": cache changed before next stage")
        result.append({"action":label,"debit_frame":debit,"debit_tick":tick,
                       "release_frame":end,"release_cache":dict(zip(CACHE,cache(rows[end]))),
                       "first_later_tick_frame":successor,"later_tick":rows[successor]["tick"],
                       "settled_cache":dict(zip(CACHE,want)),"verified_through":limit})
    require(rows[bounds["exit_build_release"][1]]["mode"]==1,"build mode not exited")
    collection=rows[bounds["collect_output_release"][1]]
    require(collection["scrap"]>0 and collection["stone"]==1,"collection failed")
    require(all(cache(r)==STAGES[-1][3] for r in rows[result[-1]["first_later_tick_frame"]:]),"final cache not retained")
    inactive={"battery_count":0,"battery_capacity":0,"battery_charge":0,"battery_draw":0,
              "energy_stored":0,"research_at":-1,"research_ticks":0,"tech_level":0,
              "raid_target":-1,"raid_number":0,"raid_active":0}
    require(all(all(r[k]==v for k,v in inactive.items()) for r in rows),"inactive-field sentinel mismatch")
    return {"status":"ECONOMY_SEMANTICS_VALID","construction":result,
            "final_scrap":collection["scrap"],"final_stone":collection["stone"],
            "inactive_fields":inactive,"scope":"specific RC35E paced economy; not general atomic observations"}


def verify_archive(path):
    """Check the existing allowlisted packet without extraction or mutation."""
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None,"ZIP integrity failure")
        names=z.namelist()
        require(len(names)==len(set(names)),"duplicate ZIP member")
        scenario=z.read("scenario/rc35e-first-power-paced.json")
        require(hashlib.sha256(scenario).hexdigest()==SCENARIO,"wrong paced scenario")
        masks={k:1<<i for i,k in enumerate("A B SELECT START RIGHT LEFT UP DOWN R L".split())}
        schedule=[{"label":s["label"],"frames":s["frames"],"mask":sum(masks[k] for k in s["keys"])} for s in json.loads(scenario)]
        expected=[(s["label"],s["mask"]) for s in schedule for _ in range(s["frames"])]
        baseline=None; expanded=None; verdicts=[]
        for prefix in ("core-control-C","expanded-A","expanded-B"):
            def raw(name): return z.read(prefix+"/"+name)
            def obj(name): return json.loads(raw(name))
            m=obj("manifest.json"); r=obj("runner-report.json"); t=obj("telemetry-report.json")
            require(m["rom_sha256"]==ROM and m["release"]=="RC35E" and m["telemetry_elf_sha256"]==ELF and m["initial_save_sha256"] is None,"wrong release/ELF/save")
            require(m["steps"]==schedule and r["runner_sha256"]==RUNNER and r["source_rom_unchanged"],"wrong schedule/runner/ROM integrity")
            proc=r["process"]
            require(proc["protocol_version"]==2 and proc["returncode"]==0 and proc["reaped"] and proc["cleanup_marker"] and proc["heartbeat_count"]==82 and not proc["signals"],"native process gate")
            inputs=list(csv.DictReader(io.StringIO(raw("inputs.csv").decode())))
            require(len(inputs)==len(expected)==1740,"input count mismatch")
            for i,(row,(label,mask)) in enumerate(zip(inputs,expected),1):
                require((int(row["relative_frame"]),int(row["emulator_frame"]),int(row["requested_mask"]),int(row["observed_mask"]),row["label"])==(i,659+i,mask,mask,label),"input trace mismatch")
            require(r["termination"]=="COMPLETED" and t["status"]=="TELEMETRY_VALID" and not t["errors"] and t["sampling"]=="every_frame","incomplete replay")
            data=[{k:(v if k=="checkpoint" else int(v)) for k,v in row.items()} for row in csv.DictReader(io.StringIO(raw("telemetry.csv").decode()))]
            require(data==t["observations"] and len(data)==1741,"CSV/report mismatch")
            require(all(row["relative_frame"]==i and (row["emulator_frame"] in (659,660) if i==0 else row["emulator_frame"]==659+i) for i,row in enumerate(data)),"observation frame mismatch")
            images=obj("report.json")["screenshots"]
            require(len(images)==56 and all(hashlib.sha256(raw(n)).hexdigest()==h for n,h in images.items()),"PNG hash mismatch")
            if baseline is None:
                require(m.get("telemetry_profile","core")=="core" and m["telemetry_schema_sha256"]==CORE_SCHEMA,"wrong control profile")
                baseline=(m["steps"],data,raw("inputs.csv"),images)
            else:
                require(m.get("telemetry_profile")=="infrastructure" and m["telemetry_schema_sha256"]==SCHEMA,"wrong expanded schema")
                require(m["steps"]==baseline[0] and [{k:row[k] for k in baseline[1][0]} for row in data]==baseline[1],"core projection differs")
                require(raw("inputs.csv")==baseline[2] and images==baseline[3],"input/visual divergence")
                pair=(raw("telemetry.csv"),raw("events.json"))
                if expanded is None: expanded=pair
                else: require(pair==expanded,"expanded repeatability mismatch")
                verdicts.append({"run":prefix,**evaluate(data,m["steps"])})
    return {"status":"PACED_ECONOMY_VALID","archive_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"runs":verdicts}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    a=p.parse_args()
    try: print(json.dumps(verify_archive(a.archive),indent=2))
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile) as exc:
        print(json.dumps({"status":"ECONOMY_SEMANTICS_INVALID","error":str(exc)}));return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
