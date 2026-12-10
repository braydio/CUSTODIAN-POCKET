import tempfile
from pathlib import Path
import unittest
from PIL import Image
import headless_recording as h

class HeadlessRecordingTests(unittest.TestCase):
    def test_hook_uses_completed_frame_and_initial(self):
        engine = (h.pt1.HERE / "replay.lua").read_text()
        new = h.recording_engine(engine)
        self.assertEqual(new.count('screenshot("video/frame_00000")'), 1)
        self.assertEqual(new.count('screenshot(string.format("video/frame_%05d",total))'), 1)
        self.assertLess(new.index("total=total+1"), new.index('screenshot(string.format("video/'))
        self.assertLess(new.index('screenshot(string.format("video/'), new.index("if offset==s.frames"))
        self.assertEqual(new.replace('    screenshot("video/frame_00000")\n', '')
                         .replace('        screenshot(string.format("video/frame_%05d",total))\n', ''), engine)

    def test_hook_refuses_missing_or_duplicate_anchor(self):
        with self.assertRaises(ValueError):
            h.recording_engine("not a replay engine")
        with self.assertRaises(ValueError):
            h.replace_once("x x", "x", "y")

    def test_frame_index_and_checkpoint_parity(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            (run / "video").mkdir()
            paths = [run / "video" / ("frame_%05d.png" % i) for i in range(3)]
            for i, p in enumerate(paths):
                Image.new("RGB", (240, 160), (i, 0, 0)).save(p)
            hashes = [h.png_hash(p) for p in paths]
            steps = [{"label":"idle","frames":2,"mask":0}]
            checkpoints = {"000_initial.png":hashes[0], "001_idle.png":hashes[2]}
            self.assertEqual(h.frame_index(run, steps, checkpoints), hashes)
            with self.assertRaisesRegex(ValueError, "checkpoint mismatch"):
                h.frame_index(run, steps, dict(checkpoints, **{"001_idle.png":hashes[1]}))
            paths[1].unlink()
            with self.assertRaisesRegex(ValueError, "missing or extra"):
                h.frame_index(run, steps, checkpoints)

    def test_png_size_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.png"
            Image.new("RGB", (1, 1)).save(p)
            with self.assertRaisesRegex(ValueError, "invalid native frame"):
                h.png_hash(p)

    def test_probe_checks_count_rate_and_stream(self):
        s = {"codec_name":"h264","width":480,"height":320,
             "nb_read_frames":"3600","avg_frame_rate":h.RATE}
        h.inspect_video({"streams":[s]}, 3600)
        for change in ({"nb_read_frames":"3599"}, {"avg_frame_rate":"60/1"},
                       {"width":240}, {"codec_name":"mpeg4"}):
            with self.assertRaises(ValueError):
                h.inspect_video({"streams":[dict(s, **change)]}, 3600)
        with self.assertRaises(ValueError):
            h.inspect_video({"streams":[s,s]}, 3600)

    def test_wrong_evidence_refused_before_native(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "untrusted.zip"
            path.write_bytes(b"not the pinned evidence")
            with self.assertRaisesRegex(ValueError, "wrong superseding"):
                h.archive_check(path)

if __name__ == "__main__":
    unittest.main()
