"""Offline harness tests; not native emulator acceptance."""
import tempfile
import unittest
from pathlib import Path
import hashlib
import json
import csv
import struct
import zlib
import pt1

def png():
    def chunk(k,b):
        return struct.pack(">I",len(b))+k+b+struct.pack(">I",zlib.crc32(k+b)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",240,160,8,2,0,0,0))+chunk(b"IDAT",zlib.compress((b"\0"+b"\0"*720)*160))+chunk(b"IEND",b"")

class PT1Tests(unittest.TestCase):
    def test_bad_schedules(self):
        for keys in [["RIGHT","LEFT"],["NOT_A_KEY"],["A","A"]]:
            with self.assertRaises(ValueError):
                pt1.steps([{"label":"bad","frames":2,"keys":keys}])
        with self.assertRaises(ValueError):
            pt1.steps([{"label":"../x","frames":2,"keys":[]}])
        self.assertEqual(pt1.steps([{"label":"sprint","frames":2,"keys":["A","RIGHT"]}])[0]["mask"],17)
    def test_prepare_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            rom=d/"original.gba";data=bytearray(192);data[189]=(-0x19)&255
            rom.write_bytes(data)
            v=d/"validation.json";v.write_text(json.dumps({"release":"mock","rom_bytes":192,"rom_sha256":hashlib.sha256(data).hexdigest()}))
            sav=d/"original.sav";sav.write_bytes(b"fixture save")
            scenario=d/"scenario.json";scenario.write_text(json.dumps([{"label":"walk","frames":2,"keys":["RIGHT"]}]))
            run=pt1.prepare(rom,v,scenario,d/"runs",sav)
            m=json.loads((run/"manifest.json").read_text())
            self.assertNotEqual(run/m["rom"],rom)
            self.assertEqual((run/m["rom"]).with_suffix(".sav").read_bytes(),sav.read_bytes())
            self.assertTrue(pt1.report(run)["errors"])
            (run/"inputs.csv").write_text("relative_frame,emulator_frame,requested_mask,observed_mask,label\n1,11,16,16,walk\n2,12,16,16,walk\n")
            (run/"result.txt").write_text("REPLAY_COMPLETE\n2\nvisual review required\n")
            for n in ("000_initial.png","001_walk.png"):
                (run/n).write_bytes(png())
            self.assertEqual(pt1.report(run)["status"],"REPLAY_EVIDENCE_COMPLETE")
            (run/"inputs.csv").write_text("relative_frame,emulator_frame,requested_mask,observed_mask,label\n1,11,16,16,walk\n2,13,16,0,walk\n")
            self.assertTrue(pt1.report(run)["errors"])
            self.assertEqual(sav.read_bytes(),b"fixture save")
            with self.assertRaises(ValueError):
                rom.write_bytes(b"wrong")
                pt1.prepare(rom,v,scenario,d/"runs")
if __name__=="__main__":
    unittest.main()
