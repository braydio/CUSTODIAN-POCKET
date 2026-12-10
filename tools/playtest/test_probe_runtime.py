"""Synthetic process tests; never start mGBA or load a game."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from probe_runtime import capture

@unittest.skipUnless(os.name=="posix","POSIX process groups required")
class CaptureTests(unittest.TestCase):
    def run_child(self, script, **kwargs):
        with tempfile.TemporaryDirectory() as d:
            return capture([sys.executable,"-c",script],Path(d),
                           {"PATH":os.defpath,"LC_ALL":"C"},**kwargs)
    def test_success(self):
        r=self.run_child("print('probe ready')")
        self.assertEqual((r["status"],r["returncode"]),("EXITED",0))
        self.assertIn("probe ready",r["output"])
    def test_nonzero(self):
        r=self.run_child("import sys; print('bad flag',file=sys.stderr); sys.exit(7)")
        self.assertEqual((r["status"],r["returncode"]),("EXITED",7))
        self.assertIn("bad flag",r["output"])
    def test_timeout(self):
        r=self.run_child("import time; time.sleep(30)",timeout=0.5)
        self.assertEqual(r["status"],"TIMEOUT")
        self.assertLess(r["returncode"],0)
    def test_output_limit(self):
        r=self.run_child("import sys; sys.stdout.write('x'*20000); sys.stdout.flush()",cap=1024)
        self.assertEqual(r["status"],"OUTPUT_LIMIT")
        self.assertEqual(len(r["output"]),1024)

if __name__=="__main__":
    unittest.main()
