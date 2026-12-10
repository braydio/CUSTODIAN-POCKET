import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import parallel_recording as p

def receipt():
    workers = {"short-A":100, "late-A":200}
    identities = {c: {"pid":pid+1,"ppid":pid,"pgrp":pid+1,"session":pid+1,
                       "start_ticks":1,"state":"S"} for c,pid in workers.items()}
    return {"workers":workers,"overlap_sample":{"observed_ns":30,"native":identities},
            "intervals":{c:{"worker_pid":pid,"native_pid":pid+1,
                            "start_ns":10 if c=="short-A" else 20,
                            "end_ns":40 if c=="short-A" else 50,
                            "reaped":True,"status":"EXITED","returncode":0}
                         for c,pid in workers.items()}}

class ParallelRecordingTests(unittest.TestCase):
    def test_cpu_plan_reserves_headroom(self):
        self.assertEqual(p.cpu_plan([7,2,5,1,4,3]),{"short-A":[1,2],"late-A":[3,4]})
        self.assertEqual(p.cpu_plan([9,2,4,6]),{"short-A":[2],"late-A":[4]})
        with self.assertRaises(ValueError):
            p.cpu_plan([1])

    def test_proc_identity_current_process(self):
        info=p.proc_identity(os.getpid())
        self.assertEqual(info["pid"],os.getpid())
        self.assertEqual(info["ppid"],os.getppid())
        self.assertGreater(info["start_ticks"],0)

    def test_live_identity_rejects_reuse_and_zombie(self):
        identity={"pid":101,"ppid":100,"pgrp":101,"session":101,"start_ticks":5,"state":"S"}
        with patch.object(p,"proc_identity",return_value=identity):
            self.assertTrue(p.live_native(identity,100))
            self.assertFalse(p.live_native(identity,200))
        for change in ({"state":"Z"},{"start_ticks":6},{"session":100}):
            with patch.object(p,"proc_identity",return_value=dict(identity,**change)):
                self.assertFalse(p.live_native(identity,100))

    def test_batch_overlap_accepts_owned_reaped_children(self):
        self.assertEqual(p.batch_overlap(receipt()),20)

    def test_batch_overlap_rejects_missing_outside_or_failed(self):
        for change in ("missing","outside","failed","same_pid"):
            r=receipt()
            if change=="missing": r["overlap_sample"]=None
            if change=="outside": r["overlap_sample"]["observed_ns"]=45
            if change=="failed": r["intervals"]["late-A"]["returncode"]=1
            if change=="same_pid": r["overlap_sample"]["native"]["late-A"]["pid"]=101
            with self.subTest(change=change), self.assertRaises(ValueError):
                p.batch_overlap(r)

    def test_member_case_isolation_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.zip"
            with zipfile.ZipFile(path,"w") as z:
                z.writestr("lanes/short-A/captures/report.json","short")
                z.writestr("lanes/late-A/captures/report.json","late")
                z.writestr("lanes/late-A/a/index.json","a")
                z.writestr("lanes/late-A/b/index.json","b")
            with zipfile.ZipFile(path) as z:
                self.assertEqual(p.member(z,"short-A","report.json"),b"short")
                self.assertEqual(p.member(z,"late-A","report.json"),b"late")
                with self.assertRaises(ValueError):
                    p.member(z,"late-A","index.json")

    def test_atomic_and_barrier(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p.atomic(root/"late-A-ready.json",{"worker_pid":200})
            p.wait_barrier(root,"short-A")
            self.assertEqual(p.read(root/"short-A-ready.json"),{"worker_pid":os.getpid()})
            self.assertFalse(list(root.glob("*.tmp")))

    def test_overlap_sample_checks_both_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            r=receipt()
            self.assertIsNone(p.overlap_sample(root,r["workers"]))
            for c,i in r["overlap_sample"]["native"].items():
                p.atomic(root/(c+"-native.json"),{"identity":i,"worker_pid":r["workers"][c]})
            with patch.object(p,"live_native",return_value=True) as live:
                self.assertIsNotNone(p.overlap_sample(root,r["workers"]))
                self.assertEqual(live.call_count,4)
            with patch.object(p,"live_native",side_effect=[True,True,False]):
                self.assertIsNone(p.overlap_sample(root,r["workers"]))

if __name__=="__main__":
    unittest.main()
