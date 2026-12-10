"""PT1.2B.2A supervisor and completion verdict tests, no ROM required."""
import os
from pathlib import Path
import signal
import sys
import tempfile
import unittest

from supervisor import supervise
from run_headless import disposition

@unittest.skipUnless(os.name=="posix","POSIX process groups required")
class SupervisorTests(unittest.TestCase):
    def child(self,body,**kw):
        # Mock the real inherited dedicated protocol pipe; stdout/stderr stay logs.
        body="import os\ndef emit(s):\n os.write(int(os.environ['PT1_PROTOCOL_FD']),(s+'\\n').encode())\n"+body
        defaults=dict(boot=0,budget=60,wall=8,stall=3,grace=0.2)
        defaults.update(kw)
        with tempfile.TemporaryDirectory() as d:
            return supervise([sys.executable,"-u","-c",body],Path(d),
                             {"PATH":os.defpath,"LC_ALL":"C"},**defaults)
    def test_complete(self):
        r=self.child("emit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0');emit('PT1_PROGRESS replay 30');emit('PT1_PROGRESS replay 60');emit('PT1_CLEANUP complete')")
        self.assertEqual(r["status"],"EXITED")
        self.assertEqual(r["returncode"],0)
        self.assertEqual(r["last_progress"],{"phase":"replay","frames":60})
        self.assertEqual(r["heartbeat_count"],4)
        self.assertTrue(r["cleanup_marker"] and r["reaped"])
        self.assertEqual(r["signals"],[])
    def test_chatter_is_not_progress(self):
        r=self.child("import time\nemit('PT1_PROGRESS boot 0')\nwhile True:\n print('log chatter');time.sleep(.02)",stall=1.5)
        self.assertEqual(r["status"],"STALL_TIMEOUT")
        self.assertTrue(r["reaped"])
        self.assertIn("SIGTERM",r["signals"])
    def test_wall_timeout_with_progress(self):
        r=self.child("import time\nemit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0')\nfor i in range(1,61):\n time.sleep(.05);emit('PT1_PROGRESS replay '+str(i))",wall=1.5,stall=3)
        self.assertEqual(r["status"],"WALL_TIMEOUT")
        self.assertTrue(r["reaped"])
        self.assertGreater(r["heartbeat_count"],2)
    def test_graceful_cancel(self):
        body=("import signal,sys,time\n"
              "def stop(a,b):\n emit('PT1_CLEANUP complete');sys.exit(6)\n"
              "signal.signal(signal.SIGTERM,stop)\n"
              "emit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0');emit('PT1_PROGRESS replay 30')\n"
              "time.sleep(30)")
        r=self.child(body,cancel_after=30)
        self.assertEqual((r["status"],r["returncode"]),("CANCEL_REQUESTED",6))
        self.assertTrue(r["cleanup_marker"] and r["reaped"])
        self.assertEqual(r["signals"],["SIGTERM"])
    def test_escalate_ignoring_term(self):
        r=self.child("import signal,time\nsignal.signal(signal.SIGTERM,signal.SIG_IGN)\nemit('PT1_PROGRESS boot 0');time.sleep(30)",stall=1.5)
        self.assertEqual(r["status"],"STALL_TIMEOUT")
        self.assertEqual(r["last_progress"],{"phase":"boot","frames":0})
        self.assertEqual(r["signals"],["SIGTERM","SIGKILL"])
        self.assertEqual(r["returncode"],-signal.SIGKILL)
        self.assertTrue(r["reaped"])
        self.assertFalse(r["cleanup_marker"])
    def test_suspended_owned_child_escalates(self):
        r=self.child("import time\nemit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0');emit('PT1_PROGRESS replay 30');time.sleep(30)",stall=1.5,suspend_after=30)
        self.assertEqual(r["status"],"STALL_TIMEOUT")
        self.assertEqual(r["last_progress"],{"phase":"replay","frames":30})
        self.assertEqual(r["signals"],["SIGSTOP","SIGTERM","SIGKILL"])
        self.assertTrue(r["reaped"])
        self.assertEqual(r["returncode"],-signal.SIGKILL)
        self.assertFalse(r["cleanup_marker"])
    def test_mixed_emulator_logs_cannot_corrupt_progress(self):
        r=self.child("import sys\nemit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0')\n"
                     "sys.stdout.write('DMA partial');sys.stdout.flush()\n"
                     "sys.stderr.write('PT1_PROGRESS replay 99999\\n');sys.stderr.flush()\n"
                     "emit('PT1_PROGRESS replay 30');sys.stdout.write(' DMA continued\\n')\n"
                     "emit('PT1_PROGRESS replay 60');emit('PT1_CLEANUP complete')")
        self.assertEqual(r["status"],"EXITED")
        self.assertEqual(r["last_progress"],{"phase":"replay","frames":60})
        self.assertEqual(r["heartbeat_count"],4)
        self.assertTrue(r["cleanup_marker"])
        self.assertIn("DMA partial",r["output"])
        self.assertNotIn("99999",r["protocol_output"])
    def test_log_only_fake_progress_cannot_complete(self):
        r=self.child("print('PT1_PROGRESS boot 0');print('PT1_PROGRESS replay 0');print('PT1_CLEANUP complete')")
        self.assertEqual(r["status"],"EXITED")
        self.assertEqual(r["heartbeat_count"],0)
        self.assertFalse(r["cleanup_marker"])
        self.assertEqual(disposition(r,{"errors":[]},60,True),"PROTOCOL_INCOMPLETE")
    def test_truncated_protocol_record(self):
        r=self.child("import os\nos.write(int(os.environ['PT1_PROTOCOL_FD']),b'PT1_PROGRESS boot 0')")
        self.assertEqual(r["status"],"PROTOCOL_ERROR")
        self.assertTrue(r["reaped"])
    def test_bad_progress(self):
        r=self.child("import time\nemit('PT1_PROGRESS boot 0');emit('PT1_PROGRESS replay 0');emit('PT1_PROGRESS replay 31');time.sleep(30)")
        self.assertEqual(r["status"],"PROTOCOL_ERROR")
        self.assertTrue(r["reaped"])
    def test_output_limit(self):
        r=self.child("print('x'*20000)",cap=1024)
        self.assertEqual(r["status"],"OUTPUT_LIMIT")
        self.assertLessEqual(len(r["output"]),1024)
        self.assertTrue(r["reaped"])

class DispositionTests(unittest.TestCase):
    def test_only_complete_evidence_passes(self):
        p={"status":"EXITED","returncode":0,"reaped":True,"cleanup_marker":True,
           "last_progress":{"phase":"replay","frames":60}}
        report={"errors":[]}
        self.assertEqual(disposition(p,report,60,True),"COMPLETED")
        self.assertEqual(disposition({**p,"status":"CANCEL_REQUESTED"},report,60,True),"CANCEL_REQUESTED")
        self.assertEqual(disposition({**p,"returncode":5},report,60,True),"FRAME_BUDGET_EXHAUSTED")
        self.assertEqual(disposition({**p,"cleanup_marker":False},report,60,True),"PROTOCOL_INCOMPLETE")
        self.assertEqual(disposition(p,{"errors":["bad trace"]},60,True),"EVIDENCE_INVALID")
        self.assertEqual(disposition(p,report,60,False),"EVIDENCE_INVALID")

if __name__=="__main__":
    unittest.main()
