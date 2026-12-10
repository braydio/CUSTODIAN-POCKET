import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import continuous_selection as c
import selection_loop as s


def view(**kw):
    return dict(version=1,context="unknown",category=None,highlight=None,readiness=None,tool=None,site=None)|kw


class ContinuousTests(unittest.TestCase):
    def test_selection_commands(self):
        a,cmd,steps,h,w=c.choose(view(context="catalogue",category="factory",highlight="extractor"),(),0,1)
        self.assertEqual((cmd,h,w),('RIGHT',('RIGHT',),0));self.assertEqual([x['frames'] for x in steps],[18,30])
        a,cmd,steps,h,w=c.choose(view(context="catalogue",category="factory",highlight="storage",readiness="ready"),h,w,2)
        self.assertEqual((cmd,h),('A',('RIGHT','A')))
        self.assertEqual(c.choose(view(context="placement_tool",tool="storage",site="invalid"),h,w,3)[1:3],('STOP',[]))

    def test_wait_budget(self):
        self.assertEqual(c.choose(view(),(),0,1)[1],"WAIT")
        with self.assertRaisesRegex(ValueError,"wait budget"):c.choose(view(),(),2,3)
        with self.assertRaisesRegex(ValueError,"decision budget"):c.choose(view(),(),0,5)

    def test_premature_stop(self):
        with self.assertRaisesRegex(ValueError,"premature"):c.choose(view(context="placement_tool",tool="storage",site="invalid"),(),0,1)

    def test_fifo_real_rendezvous(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fifo";os.mkfifo(p,0o600);received=[]
            def reader():
                with p.open() as f: received.append(f.readline())
            t=threading.Thread(target=reader,daemon=True);t.start()
            c.send(p,1,"RIGHT",threading.Event(),time.monotonic()+1);t.join(1)
            self.assertEqual(received,["1 RIGHT\n"])

    def test_no_reader_bounded(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fifo";os.mkfifo(p,0o600)
            with self.assertRaisesRegex(ValueError,"timed out"):c.send(p,1,"RIGHT",threading.Event(),time.monotonic()+.05)

    def test_wrong_request_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"decision-01.ready").write_text("815 wrong\n");state={}
            c.control(p,threading.Event(),state,time.monotonic()+1)
            self.assertEqual(state['error'],"decision boundary mismatch")
            self.assertEqual(state['decisions'],[])

    def test_missing_request_refused(self):
        with tempfile.TemporaryDirectory() as d:
            state={};c.control(Path(d),threading.Event(),state,time.monotonic()+.05)
            self.assertEqual(state['error'],"native decision request missing")

if __name__=='__main__':unittest.main()
