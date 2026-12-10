"""PT2A.1: per-frame observation and event regression cases."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import pt1
import telemetry
import observe_events

class DenseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run=Path(self.tmp.name)
        self.schema=json.loads(telemetry.SCHEMA.read_text())
        base=(pt1.HERE/"replay.lua").read_bytes()
        self.m={k:self.schema[k] for k in ("release","rom_sha256","rom_crc32")}
        self.m.update(engine_sha256=pt1.sha(base),steps=[
            {"label":"walk","frames":2,"mask":16},
            {"label":"attack","frames":2,"mask":2}])
        (self.run/"run.lua").write_bytes(b"PT1_CONFIG={}\n"+base)
    def fixture(self):
        telemetry.install(self.run,self.m,per_frame=True)
        fields=[f["name"] for f in self.schema["fields"]]
        self.header=telemetry.META+fields
        base={f["name"]:f["min"] for f in self.schema["fields"]}
        base.update(mode=1,px=504,py=1544,hp=100,stamina=100)
        self.rows=[]
        labels=["000_initial","frame_00001","001_walk","frame_00003","002_attack"]
        for i,label in enumerate(labels):
            r=dict(base)
            r.update(px=[504,509,513,513,513][i],tick=i//2,
                     locomotion=[0,1,0,3,0][i],attack_kind=[0,0,0,4,0][i],
                     stamina=[100,100,100,70,71][i])
            self.rows.append([label,i,10 if i==0 else 9+i,*[r[k] for k in fields]])
        self.write()
        (self.run/"inputs.csv").write_text(
            "relative_frame,emulator_frame,requested_mask,observed_mask,label\n"
            "1,10,16,16,walk\n2,11,16,16,walk\n3,12,2,2,attack\n4,13,2,2,attack\n")
    def write(self):
        with (self.run/"telemetry.csv").open("w",newline="") as f:
            w=csv.writer(f);w.writerow(self.header);w.writerows(self.rows)
    def test_generator_single_sample_per_frame(self):
        telemetry.install(self.run,self.m,per_frame=True)
        s=(self.run/"run.lua").read_text()
        self.assertIn('if offset~=s.frames then observe_checkpoint(string.format("frame_%05d",total)) end',s)
        self.assertEqual(s.count("emu:read32("),16)
        self.assertEqual(self.m["telemetry_sampling"],"every_frame")
        self.assertNotIn("emu:write",s)
    def test_cap_refusal(self):
        self.m["steps"]=[{"label":"long","frames":4097,"mask":0}]
        with self.assertRaises(ValueError):
            telemetry.install(self.run,self.m,per_frame=True)
    def test_complete_dense_trace(self):
        self.fixture()
        r=telemetry.inspect(self.run,self.m)
        self.assertEqual(r["status"],"TELEMETRY_VALID")
        self.assertEqual(r["sampling"],"every_frame")
        self.assertEqual(len(r["observations"]),5)
    def test_missing_or_mislabeled_sample_rejected(self):
        self.fixture()
        self.rows[1][0]="001_walk";self.write()
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")
        self.rows.pop(1);self.write()
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")
    def test_events_capture_transient_attack_and_motion(self):
        self.fixture()
        r=observe_events.derive(telemetry.inspect(self.run,self.m),self.m)
        walk,attack=r["actions"]
        self.assertEqual(walk["delta_x"],9)
        self.assertEqual(walk["sampled_manhattan_path_px"],9)
        self.assertEqual(walk["frames_with_position_change"],2)
        self.assertEqual(walk["locomotion_states_observed"],[0,1])
        self.assertEqual(attack["attack_kinds_observed"],[0,4])
        self.assertEqual(attack["stamina_min_including_start"],70)
        self.assertEqual(attack["stamina_end"],71)
        self.assertEqual([(e["relative_frame"],e["previous"],e["observed"]) for e in r["events"] if e["field"]=="attack_kind"],[(3,0,4),(4,4,0)])
        self.assertEqual(r["gameplay_acceptance"],"NOT_ASSESSED")
    def test_events_reject_invalid_or_sparse(self):
        self.fixture()
        r=telemetry.inspect(self.run,self.m)
        for bad in ({**r,"sampling":"checkpoint"},{**r,"status":"TELEMETRY_INVALID"},{**r,"observations":r["observations"][:-1]}):
            with self.assertRaises(ValueError): observe_events.derive(bad,self.m)

if __name__=="__main__":
    unittest.main()
