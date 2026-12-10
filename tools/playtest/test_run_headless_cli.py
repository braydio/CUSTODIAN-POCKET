"""Exercise the real launcher entry point, including argument forwarding."""
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import run_headless

class LauncherCLITests(unittest.TestCase):
    def invoke(self, extra=(), status="REPLAY_EVIDENCE_COMPLETE"):
        argv=["run_headless.py","--runner","runner","--rom","rom.gba",
              "--validation","validation.json","--scenario","scenario.json",*extra]
        with patch.object(sys,"argv",argv), \
             patch.object(run_headless,"execute",return_value={"status":status}) as execute, \
             contextlib.redirect_stdout(io.StringIO()) as output:
            rc=run_headless.main()
        execute.assert_called_once()
        self.assertEqual(execute.call_args.args[:4],tuple(map(Path,["runner","rom.gba","validation.json","scenario.json"])))
        self.assertIn(status,output.getvalue())
        return rc,execute.call_args.kwargs

    def test_default_no_save(self):
        rc,kw=self.invoke()
        self.assertEqual(rc,0)
        self.assertEqual(kw,dict(boot=180,budget=None,wall=180,stall=10,
                                 cancel_after=None,flash=False,resume_from=None,
                                 suspend_after=None,observe=False,per_frame=False,infrastructure=False,tiles=False,patrol=False))

    def test_blank_and_cold_copy(self):
        rc,kw=self.invoke(["--flash-fixture"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["flash"])
        self.assertIsNone(kw["resume_from"])
        rc,kw=self.invoke(["--flash-fixture","--resume-from","prior"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["flash"])
        self.assertEqual(kw["resume_from"],Path("prior"))

    def test_suspend_diagnostic(self):
        rc,kw=self.invoke(["--flash-fixture","--suspend-after-frames","60",
                           "--stall-seconds","1"],"INCOMPLETE_OR_FAILED")
        self.assertEqual(rc,1)
        self.assertEqual(kw["suspend_after"],60)
        self.assertEqual(kw["stall"],1)
        self.assertTrue(kw["flash"])
        self.assertIsNone(kw["cancel_after"])

    def test_budget_and_cancel_forwarding(self):
        rc,kw=self.invoke(["--boot-frames","90","--budget","90",
                           "--wall-seconds","20","--cancel-after-frames","30"],
                          "INCOMPLETE_OR_FAILED")
        self.assertEqual(rc,1)
        self.assertEqual((kw["boot"],kw["budget"],kw["wall"],kw["cancel_after"]),(90,90,20,30))
        self.assertIsNone(kw["suspend_after"])

    def test_telemetry_forwarding(self):
        rc,kw=self.invoke(["--telemetry"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["observe"])
        self.assertFalse(kw["flash"])

    def test_frame_telemetry_forwarding(self):
        rc,kw=self.invoke(["--telemetry","--frame-telemetry"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["observe"] and kw["per_frame"])
    def test_infrastructure_forwarding(self):
        rc,kw=self.invoke(["--telemetry","--frame-telemetry","--infrastructure-telemetry"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["observe"] and kw["per_frame"] and kw["infrastructure"])
    def test_tile_forwarding(self):
        rc,kw=self.invoke(["--telemetry","--frame-telemetry","--infrastructure-telemetry","--tile-telemetry"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["observe"] and kw["per_frame"] and kw["infrastructure"] and kw["tiles"])
    def test_patrol_forwarding(self):
        rc,kw=self.invoke(["--telemetry","--frame-telemetry","--infrastructure-telemetry","--patrol-telemetry"])
        self.assertEqual(rc,0)
        self.assertTrue(kw["observe"] and kw["per_frame"] and kw["infrastructure"] and kw["patrol"])
        self.assertFalse(kw["tiles"])
    def test_subprocess_refuses_missing_runner_cleanly(self):
        # Execute the actual script (not a mocked main); no emulator or ROM needed.
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            r=subprocess.run([sys.executable,str(Path(run_headless.__file__).resolve()),
                              "--runner",str(p/"missing-runner"),"--rom",str(p/"missing.gba"),
                              "--validation",str(p/"missing.json"),"--scenario",str(p/"missing-scenario.json"),
                              "--output",str(p/"runs")],capture_output=True,text=True,timeout=10)
            self.assertEqual(r.returncode,2,r.stderr)
            self.assertIn("REFUSED:",r.stderr)
            self.assertNotIn("Traceback",r.stderr)
            self.assertFalse((p/"runs").exists())

if __name__=="__main__":
    unittest.main()
