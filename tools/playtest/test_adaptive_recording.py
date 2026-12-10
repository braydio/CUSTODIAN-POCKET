import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import adaptive_recording as r

class AdaptiveRecordingTests(unittest.TestCase):
    def test_actual_generated_engines_preserve_every_existing_byte(self):
        base = (r.a.s.HERE / "replay.lua").read_text()
        for timing in ("short", "late"):
            with self.subTest(timing=timing), tempfile.TemporaryDirectory() as tmp:
                run = Path(tmp)
                config = "PT1_CONFIG={}\n"
                manifest = {"release":"RC35E", "rom_sha256":r.a.s.ROM_SHA,
                            "rom_crc32":"f808a8a4", "engine_sha256":r.h.sha(base.encode()),
                            "steps":[{"label":"idle","frames":1,"mask":0}]}
                (run / "run.lua").write_text(config + base)
                r.instrument(r.a.install, run, manifest, timing)
                engine = (run / "run.lua").read_text().split("\n",1)[1]
                init = '    emu:screenshot(Cfg.out.."/video/frame_00000.png")\n'
                frame = '        emu:screenshot(Cfg.out..string.format("/video/frame_%05d.png",total))\n'
                self.assertEqual(engine.count(init),1)
                self.assertEqual(engine.count(frame),1)
                self.assertLess(engine.index("total=total+1"),engine.index(frame))
                self.assertLess(engine.index(frame),engine.index("if offset==s.frames"))
                self.assertEqual(r.h.sha(engine.replace(init,"").replace(frame,"").encode()),
                                 manifest["recording_parent_engine_sha256"])
                self.assertEqual(r.h.sha(engine.encode()),manifest["engine_sha256"])
                self.assertTrue((run / "video").is_dir())
                self.assertEqual(manifest["interactive_transport"],10)
                self.assertEqual(manifest["telemetry_sampling"],"every_frame")

    def test_direct_capture_never_calls_telemetry_wrapper(self):
        engine = (r.a.s.HERE / "replay.lua").read_text()
        out = r.adaptive_engine(engine)
        self.assertEqual(out.count('screenshot("000_initial")'),1)
        self.assertNotIn('screenshot("video/',out)
        self.assertNotIn('screenshot(string.format("video/',out)
        self.assertEqual(out.count("emu:screenshot(Cfg.out"),3)

    def test_missing_or_duplicate_hook_refused(self):
        with self.assertRaises(ValueError):
            r.adaptive_engine("invalid")
        engine = (r.a.s.HERE / "replay.lua").read_text()
        with self.assertRaises(ValueError):
            r.adaptive_engine(engine + engine)

    def test_index_valid_and_boundary_divergence(self):
        hashes = ["a"*64,"b"*64,"c"*64]
        steps = [{"label":"idle","frames":2}]
        checkpoints = {"000_initial.png":hashes[0],"001_idle.png":hashes[2]}
        index = {"first":0,"last":2,"sha256":hashes}
        self.assertEqual(r.check_index(index,steps,checkpoints,2),hashes)
        with self.assertRaisesRegex(ValueError,"checkpoint index mismatch"):
            r.check_index(index,steps,dict(checkpoints,**{"001_idle.png":hashes[1]}),2)
        with self.assertRaisesRegex(ValueError,"length/range"):
            r.check_index(dict(index,last=1),steps,checkpoints,2)

    def test_bad_frame_hash_refused(self):
        with self.assertRaisesRegex(ValueError,"invalid frame hash"):
            r.check_index({"first":0,"last":1,"sha256":["bad","b"*64]},[],{},1)

    def test_unique_archive_member_refuses_ambiguity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.zip"
            with zipfile.ZipFile(path,"w") as z:
                z.writestr("one/test.json","one")
                z.writestr("two/test.json","two")
                z.writestr("unique.txt","yes")
            with zipfile.ZipFile(path) as z:
                self.assertEqual(r.unique(z,"unique.txt"),b"yes")
                for name in ("test.json","missing"):
                    with self.assertRaises(ValueError):
                        r.unique(z,name)

    def test_wrong_b1_packet_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.zip"
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError,"wrong PT3B.1 packet"):
                r.b1_index(path,path)

    def test_native_dir_requires_exactly_one_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                r.native_dir(root,"short-A")
            p = root / "short-A" / "pt3a8-one" / "pt1-one"
            p.mkdir(parents=True)
            self.assertEqual(r.native_dir(root,"short-A"),p)
            (p.parent / "pt1-two").mkdir()
            with self.assertRaises(ValueError):
                r.native_dir(root,"short-A")

if __name__ == "__main__":
    unittest.main()
