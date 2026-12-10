"""PT2B.2 integration gate using immutable archives; scratch copies only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
import ingest_run as i
import observation_contract as c

ARCHIVES={"movement":"PT2A1-dense-telemetry-evidence.zip","economy":"PT2A2-paced-economy-evidence.zip",
          "transfer":"PT2A3-first-conveyor-transfer-evidence.zip","patrol":"PT2A4-patrol-contact-evidence.zip"}
EXPECTED={"movement":(612,16,0,12),"economy":(1741,30,0,55),"transfer":(3427,48,626,85),"patrol":(911,12,200,11)}


def stage(z,prefix,dest):
    dest.mkdir()
    m=json.loads(z.read(prefix+"/manifest.json")); i.schedule(m["steps"])
    names=list(i.ARTIFACTS)+["000_initial.png"]+[f"{n:03d}_{s['label']}.png" for n,s in enumerate(m["steps"],1)]
    for key,csvname,reportname,_,_ in i.EXTRAS.values():
        if key in m: names.extend([csvname,reportname])
    for name in names:
        (dest/name).write_bytes(z.read(prefix+"/"+name))


def rejection(run,name,change,expected):
    p=run/name; original=p.read_bytes() if p.exists() else None
    try:
        replacement=change(original)
        if replacement is None: p.unlink()
        else: p.write_bytes(replacement)
        try: i.ingest(run)
        except (ValueError,OSError,KeyError,TypeError) as e:
            if expected not in str(e): raise AssertionError(f"unexpected refusal for {name}: {e}") from e
            return
        raise AssertionError("corruption accepted: "+name)
    finally:
        if original is None: p.unlink(missing_ok=True)
        else: p.write_bytes(original)


def json_change(b,change):
    v=json.loads(b);change(v);return json.dumps(v).encode()


def verify(root):
    results=[]
    with tempfile.TemporaryDirectory(prefix="pt2b2-") as d:
        scratch=Path(d); runs={}
        for case,name in ARCHIVES.items():
            path=root/name;gold=c.normalize(case,path)
            with zipfile.ZipFile(path) as z:
                run=scratch/case;stage(z,c.CASES[case][1],run);runs[case]=run
            r=i.ingest(run)
            assert r["observations"]==gold["observations"] and r["sampled_events"]==gold["sampled_events"]
            assert r["retrospective_facts"]==[] and r["policy_eligible"] is False
            counts=(r["observation_count"],len(r["sampled_events"]),len(r["sampled_extension_events"]),len(r["action_summaries"]))
            assert counts==EXPECTED[case],(case,counts)
            for repeat in (1,2):
                output=scratch/f"{case}-{repeat}.json"
                proc=subprocess.run([sys.executable,str(Path(i.__file__).resolve()),str(run),"--output",str(output)],capture_output=True,text=True,timeout=30)
                assert proc.returncode==0,proc.stdout+proc.stderr
                assert json.loads(output.read_bytes())==r
            a=scratch/f"{case}-1.json";b=scratch/f"{case}-2.json"
            assert a.read_bytes()==b.read_bytes()
            results.append(dict(case=case,counts=list(counts),output_sha256=c.digest(a.read_bytes()),run_id=r["run_id"]))
        # Additional actual run not selected by the golden normalizer; no tile stream.
        with zipfile.ZipFile(root/ARCHIVES["transfer"]) as z:
            control=scratch/"transfer-control";stage(z,"control-C",control)
        r=i.ingest(control); assert r["capabilities"]["structures"]=="not_sampled" and all(x["groups"]["structures"]["values"] is None for x in r["observations"])
        assert r["run_id"]!=i.ingest(runs["transfer"])["run_id"]
        core=runs["movement"];tile=runs["transfer"]
        rejection(core,"manifest.json",lambda b:json_change(b,lambda v:v.update(engine_sha256="0"*64)),"unsupported schema/engine")
        rejection(core,"inputs.csv",lambda b:b.replace(b"1,660,0,0,settle",b"1,660,0,1,settle",1),"input alignment")
        rejection(core,"events.json",lambda b:json_change(b,lambda v:v["events"].pop()),"event/action report")
        rejection(core,"telemetry.csv",lambda b:b.splitlines(keepends=True)[0],"scalar evidence")
        rejection(core,"runner-report.json",lambda b:json_change(b,lambda v:v["process"].update(cleanup_marker=False)),"incomplete native process")
        rejection(core,"000_initial.png",lambda b:b[:-1]+b"X","checkpoint image mismatch")
        rejection(core,"patrol.csv",lambda b:b"unexpected", "undeclared extension")
        rejection(tile,"tiles.csv",lambda b:None,"tiles.csv")
        rejection(tile,"tile-report.json",lambda b:json_change(b,lambda v:v.update(storage_raw_final=99)),"extension evidence mismatch")
        existing=scratch/"movement-1.json";before=existing.read_bytes()
        p=subprocess.run([sys.executable,str(Path(i.__file__).resolve()),str(core),"--output",str(existing)],capture_output=True,text=True,timeout=30)
        assert p.returncode==1 and existing.read_bytes()==before
        return {"status":"INGESTION_FIXTURES_VALID","cases":results,"additional_control":"transfer-control-C","corruption_refusals":9,"exclusive_output_refusal":True,"golden_projection_match":True}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);a=p.parse_args()
    print(json.dumps(verify(a.root),indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
