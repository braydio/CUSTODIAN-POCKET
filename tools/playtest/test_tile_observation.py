"""Fixed tile telemetry offline contract tests."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pt1
import tile_observation as t

class TileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run=Path(self.tmp.name)
        self.scenario=self.run/"scenario.json"
        self.scenario.write_text("[]")
        self.schema=json.loads(t.SCHEMA.read_text())
        self.schema["scenario_sha256"]=pt1.sha(self.scenario.read_bytes())
        schema_path=self.run/"schema.json"
        schema_path.write_text(json.dumps(self.schema))
        self.addCleanup(patch.stopall)
        patch.object(t,"SCHEMA",schema_path).start()
        engine="local function observe_checkpoint(name)\nend\n"
        (self.run/"run.lua").write_text("PT1_CONFIG={}\n"+engine)
        self.m={k:self.schema[k] for k in ("release","rom_sha256")}
        self.m.update(telemetry_elf_sha256=self.schema["elf_sha256"],telemetry_profile="infrastructure",
                      telemetry_sampling="every_frame",engine_sha256=pt1.sha(engine.encode()))

    def test_generated_addresses_and_packed_power(self):
        t.install(self.run,self.m,self.scenario)
        s=(self.run/"run.lua").read_text()
        self.assertEqual(s.count("emu:read8("),30)
        self.assertNotIn("emu:write",s)
        self.assertIn('observe_tiles(name)',s)
        self.assertEqual(self.m["tile_schema_sha256"],pt1.sha(t.SCHEMA.read_bytes()))
        for tile in self.schema["tiles"]:
            i=tile["y"]*128+tile["x"]
            for a in self.schema["arrays"]:
                address=a["address"]+(i//4 if a["encoding"]=="packed2" else i)
                self.assertIn(f"emu:read8(0x{address:08x})",s)
                if a["encoding"]=="packed2":
                    self.assertIn(f"math.floor(emu:read8(0x{address:08x})/{4**(i%4)})%4",s)

    def write_fixture_trace(self):
        rows,scalar,steps=self.fixture()
        self.m["steps"]=steps
        with (self.run/"tiles.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=t.columns())
            writer.writeheader();writer.writerows(rows)
        return {"status":"TELEMETRY_VALID","observations":scalar}

    def test_default_schema_resolved_for_install_and_inspect(self):
        self.assertEqual(t.schema_for(self.m,self.scenario)[1],pt1.sha(t.SCHEMA.read_bytes()))
        t.install(self.run,self.m,self.scenario)
        observation=self.write_fixture_trace()
        self.assertEqual(t.inspect(self.run,self.m,self.scenario,observation)["status"],"TRANSFER_SEMANTICS_VALID")
        self.scenario.write_text("[1]")
        self.assertEqual(t.inspect(self.run,self.m,self.scenario,observation)["status"],"TRANSFER_SEMANTICS_INVALID")

    def test_explicit_schema_takes_precedence_and_remains_pinned(self):
        alternate=self.run/"alternate.json"
        alternate.write_text(json.dumps({**self.schema,"scope":"explicit schema test"}))
        t.install(self.run,self.m,self.scenario,alternate)
        self.assertEqual(self.m["tile_schema_sha256"],pt1.sha(alternate.read_bytes()))
        observation=self.write_fixture_trace()
        self.assertEqual(t.inspect(self.run,self.m,self.scenario,observation,alternate)["status"],"TRANSFER_SEMANTICS_VALID")
        self.assertEqual(t.inspect(self.run,self.m,self.scenario,observation)["status"],"TRANSFER_SEMANTICS_INVALID")
        self.scenario.write_text("[1]")
        self.assertEqual(t.inspect(self.run,self.m,self.scenario,observation,alternate)["status"],"TRANSFER_SEMANTICS_INVALID")

    def test_wrong_profile_and_scenario_refused(self):
        with self.assertRaises(ValueError):
            t.schema_for({**self.m,"telemetry_profile":"core"},self.scenario)
        self.scenario.write_text("[1]")
        with self.assertRaises(ValueError):
            t.schema_for(self.m,self.scenario)

    def fixture(self):
        stages=[("place_solar","solar",11,8),("place_extractor","extractor",12,3),
                ("place_storage","storage",13,0),("place_west","west",26,3),
                ("place_south","south",25,2)]
        steps=[]; scalar=[]; rows=[]
        c=dict(scrap=12,stone=8,tick=0,mode=2,power_gen=0,power_used=0,power_demand=0,active_count=0)
        r={k:0 for k in t.columns()[3:]}
        def sample(label):
            i=len(rows)
            meta=dict(checkpoint=label,relative_frame=i,emulator_frame=i+660)
            rows.append({**r,**meta});scalar.append({**c,**meta})
        def step(label,mask):
            steps.append(dict(label=label,frames=1,mask=mask));sample(label)
        sample("000_initial")
        for label,tile,kind,after in stages:
            if tile=="west":
                c.update(scrap=4);step("collect_output_release",0)
            c.update(scrap=after);r[tile+"_building"]=kind
            step(label,1)
            c["tick"]+=1
            if tile=="west":r["west_belt_item"]=1
            if tile=="south":r["south_belt_item"]=1
            step(label+"_release",0)
        c.update(stone=1,mode=1,power_gen=4,power_used=2,power_demand=2,active_count=5)
        r["extractor_power"]=2
        step("leave_belt_build_release",0)
        r["storage_machine_in"]=3
        step("observe_transfer",0)
        return rows,scalar,steps

    def test_valid_transfer(self):
        r,c,s=self.fixture()
        self.assertEqual(t.evaluate(r,c,s)["storage_raw_final"],3)

    def test_missing_cargo_or_wrong_kind_refused(self):
        r,c,s=self.fixture()
        for row in r:row["west_belt_item"]=0
        with self.assertRaisesRegex(ValueError,"missing observed raw cargo"):
            t.evaluate(r,c,s)
        r,c,s=self.fixture()
        r[-1]["west_building"]=0
        with self.assertRaisesRegex(ValueError,"anchor not retained"):
            t.evaluate(r,c,s)

    def test_idle_stock_and_inventory_invariants(self):
        r,c,s=self.fixture()
        r[-2]["storage_machine_in"]=r[-1]["storage_machine_in"]
        with self.assertRaisesRegex(ValueError,"no additional delivery"):
            t.evaluate(r,c,s)
        r,c,s=self.fixture()
        c[-2]["scrap"]=3
        with self.assertRaisesRegex(ValueError,"inventory/mode changed during idle"):
            t.evaluate(r,c,s)

    def test_alignment_and_no_delivery_refused(self):
        r,c,s=self.fixture()
        r[2]["emulator_frame"]+=1
        with self.assertRaisesRegex(ValueError,"alignment"):
            t.evaluate(r,c,s)
        r,c,s=self.fixture()
        r[-1]["storage_machine_in"]=0
        with self.assertRaisesRegex(ValueError,"no valid delivered"):
            t.evaluate(r,c,s)

if __name__=="__main__":
    unittest.main()
