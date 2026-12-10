"""PT2A.2: independent profiles and expanded diagnostic semantics."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import pt1
import telemetry
import observe_events

class InfrastructureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run=Path(self.tmp.name)
        self.core=json.loads(telemetry.SCHEMA.read_text())
        self.infra=json.loads(telemetry.INFRA_SCHEMA.read_text())
        base=(pt1.HERE/"replay.lua").read_bytes()
        self.m={k:self.core[k] for k in ("release","rom_sha256","rom_crc32")}
        self.m.update(engine_sha256=pt1.sha(base),steps=[{"label":"build","frames":2,"mask":1}])
        (self.run/"run.lua").write_bytes(b"PT1_CONFIG={}\n"+base)
    def fixture(self):
        telemetry.install(self.run,self.m,per_frame=True,infrastructure=True)
        fields=self.infra["fields"]
        base={f["name"]:f["min"] for f in fields}
        base.update(mode=1,px=504,py=1544,hp=100,stamina=100,scrap=8,stone=8,solar_watts=4)
        rows=[]
        for i,label in enumerate(("000_initial","frame_00001","001_build")):
            r=dict(base)
            if i:
                r.update(active_count=1,power_gen=4,scrap=4,stone=6)
            rows.append([label,i,10 if i==0 else 9+i,*[r[f["name"]] for f in fields]])
        with (self.run/"telemetry.csv").open("w",newline="") as out:
            w=csv.writer(out);w.writerow(telemetry.META+[f["name"] for f in fields]);w.writerows(rows)
        (self.run/"inputs.csv").write_text(
            "relative_frame,emulator_frame,requested_mask,observed_mask,label\n"
            "1,10,1,1,build\n2,11,1,1,build\n")
    def test_profile_preserves_core_and_identity(self):
        self.assertEqual(self.infra["fields"][:16],self.core["fields"])
        for key in ("release","rom_sha256","rom_crc32","elf_sha256","source_sha256"):
            self.assertEqual(self.infra[key],self.core[key])
        self.assertEqual(len(self.infra["fields"]),32)
        telemetry.install(self.run,self.m,per_frame=True,infrastructure=True)
        self.assertEqual(self.m["telemetry_profile"],"infrastructure")
        self.assertEqual((self.run/"run.lua").read_text().count("emu:read32("),32)
        self.assertNotIn("emu:write",(self.run/"run.lua").read_text())
    def test_default_profile_unchanged(self):
        telemetry.install(self.run,self.m,per_frame=True)
        self.assertNotIn("telemetry_profile",self.m)
        self.assertEqual(self.m["telemetry_schema_sha256"],pt1.sha(telemetry.SCHEMA.read_bytes()))
        self.assertEqual((self.run/"run.lua").read_text().count("emu:read32("),16)
    def test_profile_requires_dense_and_refuses_unknown(self):
        with self.assertRaises(ValueError):
            telemetry.install(self.run,self.m,infrastructure=True)
        self.m["telemetry_profile"]="unknown"
        with self.assertRaises(ValueError):
            telemetry.schema_for(self.m)
    def test_signed_sentinels_and_expanded_event_summary(self):
        self.fixture()
        r=telemetry.inspect(self.run,self.m)
        self.assertEqual(r["status"],"TELEMETRY_VALID",r["errors"])
        self.assertEqual(r["observations"][0]["research_at"],-1)
        self.assertEqual(r["observations"][0]["raid_target"],-1)
        e=observe_events.derive(r,self.m)
        self.assertEqual(e["profile"],"infrastructure")
        self.assertEqual(e["actions"][0]["infrastructure"]["power_gen"],{"start":0,"end":4,"min":0,"max":4})
        self.assertEqual([(x["previous"],x["observed"]) for x in e["events"] if x["field"]=="active_count"],[(0,1)])
    def test_wrong_profile_or_schema_hash_rejected(self):
        self.fixture()
        r=telemetry.inspect(self.run,self.m)
        with self.assertRaises(ValueError):
            observe_events.derive({**r,"profile":"core"},self.m)
        self.m["telemetry_schema_sha256"]=pt1.sha(telemetry.SCHEMA.read_bytes())
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")

if __name__=="__main__":
    unittest.main()
