import unittest
from unittest.mock import patch
import adaptive_extractor_industry as x


class AdaptiveExtractorIndustryTests(unittest.TestCase):
    def placed(self,timing="short"):
        p=x.Planner(timing)
        p.early.anchor=[106,56]
        p.early.base.history=x.e.ep.COMMANDS
        p.early.steps=[dict(label="prefix",frames=x.e.PRESS+x.e.TIMINGS[timing],keys=[])]
        p.steps=p.early.steps
        return p

    def observe(self,p,ready=True,transition="REOPEN_FACTORY"):
        v=dict(cursor=p.early.anchor,menu=dict(context="placement_tool",tool="extractor",site="invalid" if ready else "place_prompt"),inventory_3_3=ready,power_2_4=ready,solar={})
        with patch.object(x.e.ep,"perceive",return_value=v),patch.object(x.policy,"perceive",return_value={"early":v}),patch.object(x.policy,"decide",return_value=transition):
            return p.observe(b"fixture")

    def test_handoff_only_after_two_confirmations(self):
        p=self.placed()
        self.assertEqual(self.observe(p,False),"WAIT_EXTRACTOR")
        self.assertEqual(self.observe(p),"WAIT_EXTRACTOR")
        self.assertIsNone(p.handoff)
        self.assertEqual(self.observe(p),"REOPEN_FACTORY")
        self.assertEqual(p.handoff,918)
        self.assertEqual(p.early.log[-1]["command"],"STOP")
        self.assertEqual(p.log[-1]["command"],"REOPEN_FACTORY")
        self.assertIs(p.log[-1]["extractor_confirmation"],True)
        self.assertEqual(p.history,x.j.COMMANDS[:16])
        self.assertEqual(p.steps[-2:],x.j.route()[35:37])

    def test_handoff_refuses_joined_guard(self):
        p=self.placed();self.observe(p)
        with self.assertRaisesRegex(ValueError,"handoff refused"):self.observe(p,transition="ABORT")
        self.assertIsNone(p.handoff)

    def test_confirmation_loss_does_not_advance(self):
        p=self.placed("late")
        for ready in (True,False,True):self.assertEqual(self.observe(p,ready),"WAIT_EXTRACTOR")
        self.assertIsNone(p.handoff)
        self.assertEqual(self.observe(p),"REOPEN_FACTORY")

    def test_wrong_industry_command_refused(self):
        p=self.placed();self.observe(p);self.observe(p)
        before=list(p.steps)
        with self.assertRaisesRegex(ValueError,"unexpected industry command"):p.append("PLACE_EXTRACTOR",{})
        self.assertEqual(p.steps,before)

    def test_hook_preserves_neutral_budget_and_handoff_order(self):
        for timing in x.e.TIMINGS:
            h=x.hook(timing)
            self.assertIn("decision<=60",h)
            self.assertIn('assert(decision<32 and total+12<=1020',h)
            self.assertIn('assert(cmd=="REOPEN_FACTORY" and extractor_polls>=1',h)
            self.assertIn('string.format("extractor_poll_%02d",decision),frames=12,mask=0',h)
            self.assertIn('finish("REPLAY_COMPLETE","adaptive industry complete")',h)
            self.assertNotIn('adaptive extractor confirmed',h)

    def test_outcome_keeps_prefix_and_independent_delivery(self):
        rows=list(range(10));tiles=list(range(10));steps=[dict(label="a",frames=9,keys=[])]
        with patch.object(x.e,"check_outcome",return_value={"extractor":True}) as early,patch.object(x.c,"check_outcome",return_value={"delivery":{"status":"TRANSFER_SEMANTICS_VALID"}}) as delivery:
            self.assertEqual(x.outcome(rows,tiles,steps,4),{"bootstrap":{"extractor":True},"delivery":{"status":"TRANSFER_SEMANTICS_VALID"}})
            early.assert_called_once_with(rows[:5],tiles[:5])
            delivery.assert_called_once_with(rows,tiles,x.s.normalized(steps))


if __name__=="__main__":unittest.main()
