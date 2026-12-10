import unittest
from unittest.mock import patch
import adaptive_solar as a


class AdaptiveTests(unittest.TestCase):
    def placed(self,timing="short"):
        p=a.Planner(timing);p.steps=a.prefix(timing);p.history=a.p.COMMANDS;p.anchor=[124,56]
        p.log=[dict(command=cmd) for cmd in p.history];return p

    def view(self,ready):
        return dict(a.p.RULES[8 if ready else 7],cursor=[124,56])

    def observe(self,p,ready):
        with patch.object(a.p,"perceive",return_value=self.view(ready)):return p.observe(b"mock")

    def test_initial_timing_preserves_press(self):
        self.assertEqual(a.prefix("short")[:20],a.prefix("late")[:20]);self.assertEqual(sum(x["frames"] for x in a.prefix("short")[:20]),588)
        self.assertEqual([a.prefix(t)[-1]["frames"] for t in a.TIMINGS],[6,42])

    def test_stale_wait_never_repeats_placement(self):
        p=self.placed();self.assertEqual(self.observe(p,False),"WAIT");self.assertEqual(p.steps[-1],dict(label="solar_poll_09",frames=12,keys=[]))
        self.assertEqual(self.observe(p,True),"WAIT");self.assertEqual(self.observe(p,True),"STOP")
        self.assertEqual(a.check_plan(p.steps,"short",p.log),618)

    def test_confirmation_reset(self):
        p=self.placed("late")
        for ready in (True,False,True):self.assertEqual(self.observe(p,ready),"WAIT")
        self.assertEqual(self.observe(p,True),"STOP");self.assertEqual(p.streak,2)
        self.assertEqual(a.check_plan(p.steps,"late",p.log),666)

    def test_unknown_or_moved_cursor_never_confirms(self):
        p=self.placed()
        for view in ({},dict(self.view(True),cursor=[125,56])):
            with patch.object(a.p,"perceive",return_value=view):self.assertEqual(p.observe(b"mock"),"WAIT")
        self.assertEqual(p.streak,0)

    def test_wait_budget_exhausts(self):
        p=self.placed()
        for _ in range(9):self.assertEqual(self.observe(p,False),"WAIT")
        self.assertEqual(self.observe(p,False),"ABORT");self.assertEqual(sum(x["frames"] for x in p.steps),702)
        self.assertTrue(all(not x["keys"] for x in p.steps[21:]))

    def test_plan_refuses_mutation(self):
        p=self.placed("late");self.observe(p,True);self.observe(p,True)
        p.steps[-1]=dict(p.steps[-1],keys=["A"])
        with self.assertRaisesRegex(ValueError,"nonneutral"):a.check_plan(p.steps,"late",p.log)

    def test_hook_only_neutral_after_placement(self):
        for timing in a.TIMINGS:
            h=a.hook(timing);self.assertEqual(h.count("command="),8);self.assertIn('frames=12,mask=0',h);self.assertIn('total+12<=702',h);self.assertIn('premature stop',h)

if __name__=="__main__":unittest.main()
