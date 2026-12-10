"""Offline PT1.1 repeatability gates; synthetic evidence, not native execution."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import pt1
from compare_runs import compare, REQUIRED_ENV
from test_pt1 import png

class CompareTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.rom = self.root/"fixture.gba"
        data = bytearray(192)
        data[189] = (-0x19)&255
        self.rom.write_bytes(data)
        self.validation = self.root/"validation.json"
        self.validation.write_text(json.dumps({
            "release":"mock", "rom_bytes":192,
            "rom_sha256":hashlib.sha256(data).hexdigest()}))
        self.scenario = self.root/"scenario.json"
        self.scenario.write_text(json.dumps([
            {"label":"walk","frames":2,"keys":["RIGHT"]}]))
    def run_fixture(self):
        r = pt1.prepare(self.rom,self.validation,self.scenario,self.root/"runs")
        (r/"environment.json").write_text(json.dumps({k:"fixture" for k in REQUIRED_ENV}))
        (r/"inputs.csv").write_text("relative_frame,emulator_frame,requested_mask,observed_mask,label\n1,11,16,16,walk\n2,12,16,16,walk\n")
        (r/"result.txt").write_text("REPLAY_COMPLETE\n2\nvisual review required\n")
        for name in ("000_initial.png","001_walk.png"):
            (r/name).write_bytes(png())
        return r
    def test_matches(self):
        a,b = self.run_fixture(),self.run_fixture()
        self.assertEqual(compare(a,b)["status"],"MATCHED_BOUNDARIES")
        self.assertEqual(compare(a,a)["status"],"INVALID_EVIDENCE")
    def test_diverged(self):
        a,b = self.run_fixture(),self.run_fixture()
        # Different valid PNG encoding: the comparator intentionally checks byte hashes.
        import struct,zlib
        tag=b"tEXt"; data=b"Note\x00different"
        chunk=struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
        image=png()
        (b/"001_walk.png").write_bytes(image[:-12]+chunk+image[-12:])
        result=compare(a,b)
        self.assertEqual(result["status"],"DIVERGED")
        self.assertEqual(result["first_changed_checkpoint"],"001_walk.png")
    def test_incomparable(self):
        a,b = self.run_fixture(),self.run_fixture()
        env=json.loads((b/"environment.json").read_text())
        env["frontend"]="other"
        (b/"environment.json").write_text(json.dumps(env))
        self.assertEqual(compare(a,b)["status"],"INCOMPARABLE")
    def test_invalid(self):
        a,b = self.run_fixture(),self.run_fixture()
        (b/"001_walk.png").unlink()
        self.assertEqual(compare(a,b)["status"],"INVALID_EVIDENCE")
        (b/"001_walk.png").write_bytes(png())
        (b/"inputs.csv").write_text("relative_frame,emulator_frame,requested_mask,observed_mask,label\n1,11,16,16,walk\n2,13,16,16,walk\n")
        self.assertEqual(compare(a,b)["status"],"INVALID_EVIDENCE")

    def set_origin(self, run, first, second=None, second_mask=16):
        if second is None:
            second = first+1
        (run/"inputs.csv").write_text(
            "relative_frame,emulator_frame,requested_mask,observed_mask,label\n"
            f"1,{first},16,16,walk\n2,{second},16,{second_mask},walk\n")
    def change_png(self, run, name):
        import struct,zlib
        tag=b"tEXt"; data=b"Note\x00changed"
        chunk=struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
        (run/name).write_bytes(png()[:-12]+chunk+png()[-12:])
    def test_relative_origin_matches(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(a,4363)
        self.set_origin(b,6939)
        result=compare(a,b)
        self.assertEqual(result["status"],"MATCHED_BOUNDARIES")
        self.assertEqual(result["first_emulator_frames"],{"a":4363,"b":6939,"b_minus_a":2576})
        self.assertEqual(result["frame_alignment"],"relative")
        self.assertEqual(result["state_determinism"],"NOT_ASSESSED")
    def test_relative_origin_diverged(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(b,6939)
        self.change_png(b,"001_walk.png")
        self.assertEqual(compare(a,b)["status"],"DIVERGED")
    def test_relative_origin_initial_mismatch(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(b,6939)
        self.change_png(b,"000_initial.png")
        result=compare(a,b)
        self.assertEqual(result["status"],"INCOMPARABLE")
        self.assertIn("initial_checkpoint",result["differences"])
    def test_strict_origin(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(b,6939)
        result=compare(a,b,strict_frame_origin=True)
        self.assertEqual(result["status"],"INCOMPARABLE")
        self.assertIn("first_emulator_frame",result["differences"])
        self.assertEqual(compare(a,a,strict_frame_origin=True)["status"],"INVALID_EVIDENCE")
    def test_offset_does_not_hide_gap(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(b,6939,6941)
        self.assertEqual(compare(a,b)["status"],"INVALID_EVIDENCE")
    def test_offset_does_not_hide_wrong_input(self):
        a,b=self.run_fixture(),self.run_fixture()
        self.set_origin(b,6939,second_mask=0)
        self.assertEqual(compare(a,b)["status"],"INVALID_EVIDENCE")

if __name__=="__main__":
    unittest.main()
