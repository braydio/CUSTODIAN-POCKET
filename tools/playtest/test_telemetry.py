"""Offline telemetry tests: synthetic traces, not native evidence."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pt1
import telemetry

class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run=Path(self.tmp.name)
        self.schema=json.loads(telemetry.SCHEMA.read_text())
        base=(pt1.HERE/"replay.lua").read_bytes()
        self.m={k:self.schema[k] for k in ("release","rom_sha256","rom_crc32")}
        self.m.update(engine_sha256=pt1.sha(base),
                      steps=[{"label":"walk","frames":2,"mask":16}])
        (self.run/"run.lua").write_bytes(b"PT1_CONFIG={}\n"+base)
    def fixture(self):
        telemetry.install(self.run,self.m)
        (self.run/"inputs.csv").write_text(
            "relative_frame,emulator_frame,requested_mask,observed_mask,label\n"
            "1,10,16,16,walk\n2,11,16,16,walk\n")
        self.header=telemetry.META+[f["name"] for f in self.schema["fields"]]
        values=[f["min"] for f in self.schema["fields"]]
        self.rows=[["000_initial",0,10,*values],["001_walk",2,11,*values]]
        self.write()
    def write(self):
        with (self.run/"telemetry.csv").open("w",newline="") as f:
            w=csv.writer(f);w.writerow(self.header);w.writerows(self.rows)
    def test_install_exact_rom_read_only(self):
        old=self.m["engine_sha256"]
        telemetry.install(self.run,self.m)
        s=(self.run/"run.lua").read_text()
        self.assertEqual(s.count("emu:read32("),16)
        self.assertNotIn("emu:write",s)
        self.assertEqual(self.m["base_engine_sha256"],old)
        self.assertNotEqual(self.m["engine_sha256"],old)
        self.assertEqual(self.m["telemetry_elf_sha256"],self.schema["elf_sha256"])
    def test_generated_lua_preserves_integer_format(self):
        telemetry.install(self.run,self.m)
        lines=(self.run/"run.lua").read_text().splitlines()
        actual=[line.strip() for line in lines if line.strip().startswith("row[#row+1]=")]
        expected=[f'row[#row+1]=string.format("%d",v{i})'
                  for i in range(len(self.schema["fields"]))]
        self.assertEqual(actual,expected)
        for i,field in enumerate(self.schema["fields"]):
            self.assertIn(f'    local v{i}=emu:read32(0x{field["address"]:08x})',lines)
    def test_unknown_rom_refused(self):
        self.m["rom_sha256"]="0"*64
        with self.assertRaises(ValueError): telemetry.install(self.run,self.m)
    def test_outside_iwram_refused(self):
        s=self.schema
        s["fields"][0]["address"]=0x04000000
        p=self.run/"bad.json";p.write_text(json.dumps(s))
        with patch.object(telemetry,"SCHEMA",p):
            with self.assertRaises(ValueError): telemetry.schema_for(self.m)
    def test_valid_aligned_trace(self):
        self.fixture()
        r=telemetry.inspect(self.run,self.m)
        self.assertEqual(r["status"],"TELEMETRY_VALID")
        self.assertEqual(len(r["observations"]),2)
        self.assertEqual(r["state_determinism"],"NOT_ASSESSED")
    def test_wrong_frame_or_missing_row(self):
        self.fixture()
        self.rows[1][2]=12;self.write()
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")
        self.rows.pop();self.write()
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")
    def test_range_or_identity_violation(self):
        self.fixture()
        self.rows[1][self.header.index("stamina")]=101;self.write()
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")
        self.rows[1][self.header.index("stamina")]=100;self.write()
        self.m["telemetry_schema_sha256"]="bad"
        self.assertEqual(telemetry.inspect(self.run,self.m)["status"],"TELEMETRY_INVALID")

if __name__=="__main__":
    unittest.main()
