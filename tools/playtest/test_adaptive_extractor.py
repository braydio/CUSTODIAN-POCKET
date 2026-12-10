import unittest
from unittest.mock import patch
import adaptive_extractor as e


class AdaptiveExtractorTests(unittest.TestCase):
    def placed(self, timing="short", f=None):
        p=e.Planner(timing)
        p.anchor=[106,56]
        p.base.history=e.ep.COMMANDS
        p.steps=[dict(label="fixture_prefix",frames=f if f is not None else e.PRESS+e.TIMINGS[timing],keys=[])]
        return p

    def observe(self,p,ready=True,cursor=None):
        v=dict(cursor=p.anchor if cursor is None else cursor,
               menu=dict(context="placement_tool",tool="extractor",site="invalid" if ready else "place_prompt"),
               inventory_3_3=ready,power_2_4=ready,solar={})
        with patch.object(e.ep,"perceive",return_value=v):
            return p.observe(b"fixture")

    def test_two_confirmations(self):
        p=self.placed()
        self.assertEqual(self.observe(p,False),"WAIT_EXTRACTOR")
        self.assertEqual(self.observe(p),"WAIT_EXTRACTOR")
        self.assertEqual(self.observe(p),"STOP")
        self.assertEqual(p.streak,2)
        self.assertTrue(all(x["keys"]==[] for x in p.steps))
        self.assertEqual(e.frames(p.steps),918)

    def test_confirmation_loss_resets(self):
        p=self.placed()
        for ready in (True,False,True):
            self.assertEqual(self.observe(p,ready),"WAIT_EXTRACTOR")
        self.assertEqual(p.streak,1)
        self.assertEqual(self.observe(p),"STOP")

    def test_cursor_change_cannot_confirm(self):
        p=self.placed()
        self.assertEqual(self.observe(p,True,[108,56]),"WAIT_EXTRACTOR")
        self.assertEqual(p.streak,0)

    def test_budget_refuses(self):
        p=self.placed(f=1014)
        self.assertEqual(self.observe(p,False),"ABORT")
        self.assertEqual(e.frames(p.steps),1014)
        self.assertTrue(p.terminal)

    def test_terminal_refuses_further_input(self):
        p=self.placed("late")
        self.observe(p);self.observe(p)
        with self.assertRaisesRegex(ValueError,"terminal state"):
            self.observe(p)

    def test_lua_bounds_and_neutral_polls(self):
        for timing,release in e.TIMINGS.items():
            h=e.hook(timing)
            self.assertIn('label="place_extractor_release",frames=%d,mask=0'%release,h)
            self.assertIn("if progress==15 then",h)
            self.assertIn('cmd=="WAIT_EXTRACTOR" and decision<32 and total+12<=1020',h)
            self.assertIn('string.format("extractor_poll_%02d",decision),frames=12,mask=0',h)
            self.assertIn('assert(extractor_polls>=1,"premature extractor stop")',h)


if __name__=="__main__":unittest.main()
