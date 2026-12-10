"""Offline PT2C.3 harness: reconstructed scratch prefixes of accepted captures.
The fixture simulates the stage adapter; it does not execute the emulator or
provide native acceptance. Only the native selection_loop CLI can do that.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import tempfile
import zipfile
import selection_loop as s
import telemetry
import observe_events


def verify(path):
    raw=path.read_bytes()
    s.require(s.sha(raw)==s.PARENT_SHA,"wrong accepted economy archive")
    with zipfile.ZipFile(io.BytesIO(raw)) as z, tempfile.TemporaryDirectory(prefix="pt2c3-fixture-") as tmp:
        prefix="expanded-A/"
        def get(n): return z.read(prefix+n)
        parent_manifest=json.loads(get("manifest.json")); parent_report=json.loads(get("report.json"))
        parent_inputs=s.csv_rows(get("inputs.csv")); parent_scalars=s.csv_rows(get("telemetry.csv"))
        parent_steps=parent_manifest["steps"]
        # The mock adapter checks requested masks and lengths against captured
        # prefixes; the policy receives no labels from the original suffix.
        def capture(steps,index):
            schedule=s.normalized(steps);n=len(steps);frames=sum(a["frames"] for a in steps)
            s.require([(a["frames"],a["mask"]) for a in schedule]==[(a["frames"],a["mask"]) for a in parent_steps[:n]],"fixture lacks requested action sequence")
            run=Path(tmp)/f"stage-{index:02d}";run.mkdir()
            manifest=dict(parent_manifest,steps=schedule)
            s.write_json(run/"manifest.json",manifest)
            (run/"environment.json").write_bytes(get("environment.json"))
            new_names=s.image_names(steps)
            old_names=["000_initial.png"]+[f"{i:03d}_{a['label']}.png" for i,a in enumerate(parent_steps[:n],1)]
            hashes={}
            for new,old in zip(new_names,old_names):
                b=get(old);s.require(s.sha(b)==parent_report["screenshots"][old],"parent screenshot hash")
                (run/new).write_bytes(b);hashes[new]=s.sha(b)
            labels={a["label"]:b["label"] for a,b in zip(parent_steps,schedule)}
            check_labels={a[:-4]:b[:-4] for a,b in zip(old_names,new_names)}
            inputs=[dict(r,label=labels[r["label"]]) for r in parent_inputs[:frames]]
            scalars=[dict(r,checkpoint=check_labels.get(r["checkpoint"],r["checkpoint"])) for r in parent_scalars[:frames+1]]
            for name,rows in (("inputs.csv",inputs),("telemetry.csv",scalars)):
                with (run/name).open("w",newline="") as f:
                    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            (run/"result.txt").write_text(f"REPLAY_COMPLETE\n{frames}\nvisual review required\n")
            report=dict(parent_report,expected_frames=frames,recorded_frames=frames,screenshots=hashes)
            s.write_json(run/"report.json",report)
            tr=telemetry.inspect(run,manifest);s.require(tr["status"]=="TELEMETRY_VALID","fixture scalar validation")
            s.write_json(run/"telemetry-report.json",tr)
            s.write_json(run/"events.json",observe_events.derive(tr,manifest))
            rr=json.loads(get("runner-report.json"))
            records=[]
            for phase,count in (("boot",s.BOOT),("replay",frames)):
                seq=list(range(0,count+1,30))
                if seq[-1]!=count:seq.append(count)
                records.extend(f"PT1_PROGRESS {phase} {i}\n" for i in seq)
            rr["process"].update(protocol_output="".join(records)+"PT1_CLEANUP complete\n",heartbeat_count=len(records),last_progress=dict(phase="replay",frames=frames))
            rr.update(report=report,frame_budget=frames)
            s.write_json(run/"runner-report.json",rr)
            snap=s.load_stage(run,steps)
            if index==1:s.check_prefix(s.parent_prefix(path),snap)
            return snap
        verdict=s.drive(capture)
        s.require(verdict["status"]=="STORAGE_SELECTION_VALID" and verdict["issued"]==["RIGHT","A"] and verdict["neutral_waits"]==0,"fixture decision loop failed")
        return {"status":"SELECTION_REPLAY_FIXTURE_VALID","native_executed":False,"fixture_scope":"reconstructed accepted screenshot/trace prefixes and simulated completion records","selection":verdict}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("archive",type=Path);a=p.parse_args()
    try:print(json.dumps(verify(a.archive),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc));return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
