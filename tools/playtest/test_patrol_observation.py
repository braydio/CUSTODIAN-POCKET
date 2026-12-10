"""PT2A.4 fixed patrol generator and semantic regression tests."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pt1
import patrol_observation as p

class PatrolTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.run=Path(d.name)
        self.schema=json.loads(p.SCHEMA.read_text())
        self.steps=[dict(label=l,frames=n,mask=k) for l,n,k in p.SCHEDULE]
        self.m={"release":self.schema["release"],"rom_sha256":self.schema["rom_sha256"],
                "telemetry_elf_sha256":self.schema["elf_sha256"],
                "telemetry_profile":"infrastructure","telemetry_sampling":"every_frame",
                "initial_save_sha256":None,"steps":self.steps}
        engine="local function observe_checkpoint(name)\nend\n"
        self.m["engine_sha256"]=pt1.sha(engine.encode())
        (self.run/"run.lua").write_text("PT1_CONFIG={}\n"+engine)

    def test_pinned_parent_and_schedule_identity(self):
        parent=json.loads((pt1.HERE/"telemetry"/"rc35e.infrastructure.schema.json").read_text())
        for k in ("release","rom_sha256","elf_sha256","source_sha256"):
            self.assertEqual(self.schema[k],parent[k])
        raw=json.loads((pt1.HERE/"scenarios"/"rc35e-patrol-contact.json").read_text())
        masks={k:1<<i for i,k in enumerate("A B SELECT START RIGHT LEFT UP DOWN R L".split())}
        self.assertEqual(tuple((s["label"],s["frames"],sum(masks[k] for k in s["keys"])) for s in raw),p.SCHEDULE)

    def test_exact_generator(self):
        p.install(self.run,self.m)
        s=(self.run/"run.lua").read_text()
        self.assertEqual(s.count("emu:read8("),11)
        self.assertIn("emu:read8(0x0203b108)+256*emu:read8(0x0203b109)",s)
        self.assertIn("if v_x>=32768 then v_x=v_x-65536 end",s)
        self.assertIn('row[#row+1]=string.format("%d",emu:read8(0x0203b114))',s)
        self.assertNotIn("emu:write",s)
        self.assertEqual(self.m["patrol_schema_sha256"],pt1.sha(p.SCHEMA.read_bytes()))

    def test_wrong_rom_profile_schedule_or_layout(self):
        for changes in ({"rom_sha256":"0"*64},{"telemetry_profile":"core"},
                        {"initial_save_sha256":"1"*64},{"steps":[]},{"telemetry_elf_sha256":"2"*64}):
            with self.assertRaises(ValueError): p.schema_for({**self.m,**changes})
        bad=self.run/"bad.json"
        bad.write_text(json.dumps({**self.schema,"base":0x02000000}))
        with patch.object(p,"SCHEMA",bad):
            with self.assertRaises(ValueError): p.schema_for(self.m)

    def fixture(self):
        rows=[];scalar=[]
        for i in range(911):
            meta=dict(checkpoint="sample",relative_frame=i,emulator_frame=660 if i==0 else 659+i)
            r=dict(x=712,y=1448,hp=4,state=int(i>=710),alert=120 if i>=710 else 0,
                   wind=8 if 750<=i<755 else 0,cool=0,raid=0,kind=0)
            c=dict(hp=90 if i>=755 else 100,mode=1,px=668,py=1409,raid_active=0,raid_number=0)
            rows.append({**meta,**r});scalar.append({**meta,**c})
        return rows,scalar

    def test_contact_measurements(self):
        r,c=self.fixture()
        v=p.evaluate(r,c,self.steps)
        self.assertEqual(v["status"],"PATROL_CONTACT_VALID")
        self.assertEqual(v["first_alert_frame"],710)
        self.assertEqual(v["idle_start_frame"],730)
        self.assertEqual(v["windup_entry_frames"],[750])
        self.assertEqual(v["player_hp_decreases"],[dict(relative_frame=755,emulator_frame=1414,before=100,after=90)])

    def test_missing_windup_or_damage(self):
        r,c=self.fixture()
        for row in r:row["wind"]=0
        with self.assertRaisesRegex(ValueError,"alert/windup"): p.evaluate(r,c,self.steps)
        r,c=self.fixture()
        for row in c:row["hp"]=100
        with self.assertRaisesRegex(ValueError,"player damage"): p.evaluate(r,c,self.steps)

    def test_alignment_and_range(self):
        r,c=self.fixture();r[1]["emulator_frame"]+=1
        with self.assertRaisesRegex(ValueError,"alignment"): p.evaluate(r,c,self.steps)
        r,c=self.fixture();r[1]["x"]=2048
        with self.assertRaisesRegex(ValueError,"out of bounds"): p.evaluate(r,c,self.steps)

    def test_idle_invariants(self):
        r,c=self.fixture();c[800]["px"]+=1
        with self.assertRaisesRegex(ValueError,"moved"): p.evaluate(r,c,self.steps)
        r,c=self.fixture();r[800]["raid"]=1
        with self.assertRaisesRegex(ValueError,"identity"): p.evaluate(r,c,self.steps)

if __name__=="__main__":
    unittest.main()
