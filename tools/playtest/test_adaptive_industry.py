import unittest
from unittest.mock import patch
import adaptive_industry as c


class AdaptiveIndustryTests(unittest.TestCase):
    def placed(self,timing='short'):
        p=c.Planner(timing);p.solar.steps=c.a.prefix(timing);p.solar.history=c.a.p.COMMANDS;p.solar.anchor=[124,56]
        p.solar.log=[dict(command=cmd) for cmd in p.solar.history];p.log=list(p.solar.log);p.steps=p.solar.steps;return p

    def observe(self,p,ready,transition='REOPEN_POWER'):
        view=dict(c.a.p.RULES[8 if ready else 7],cursor=[124,56])
        with patch.object(c.a.p,'perceive',return_value=view),patch.object(c.policy,'perceive',return_value={'early':{'solar':view}}),patch.object(c.policy,'decide',return_value=transition):
            return p.observe(b'fixture')

    def test_wait_then_confirmed_handoff(self):
        p=self.placed();self.assertEqual(self.observe(p,False),'WAIT');self.assertEqual(self.observe(p,True),'WAIT')
        self.assertFalse(p.joined);self.assertEqual(p.steps[-1]['keys'],[])
        self.assertEqual(self.observe(p,True),'REOPEN_POWER');self.assertTrue(p.joined)
        self.assertEqual(p.solar.log[-1]['command'],'STOP');self.assertEqual(p.log[-1]['command'],'REOPEN_POWER');self.assertEqual(p.history,c.j.COMMANDS[:9]);self.assertEqual(p.steps[-2:],c.route()[21:23])

    def test_handoff_refuses_failed_joined_guard(self):
        p=self.placed();self.observe(p,True)
        with self.assertRaisesRegex(ValueError,'handoff refused'):self.observe(p,True,'ABORT')
        self.assertFalse(p.joined)

    def test_lost_confirmation_does_not_advance(self):
        p=self.placed('late')
        for ready in (True,False,True):self.assertEqual(self.observe(p,ready),'WAIT')
        self.assertFalse(p.joined);self.assertEqual(self.observe(p,True),'REOPEN_POWER')

    def test_hook_bounded_neutral_polls(self):
        for timing in c.a.TIMINGS:
            h=c.hook(timing);self.assertEqual(h.count('command='),40);self.assertIn('if progress==8 then',h);self.assertIn('frames=12,mask=0',h);self.assertIn('total+12<=702',h);self.assertIn('polls>=1',h)

    def test_append_refuses_wrong_command(self):
        p=self.placed();self.observe(p,True);self.observe(p,True);before=list(p.steps)
        with self.assertRaisesRegex(ValueError,'unexpected joined command'):p.append('PLACE',{})
        self.assertEqual(p.steps,before)

    def test_independent_aggregate_gate(self):
        rows=[dict(active_count=n,power_gen=4,power_used=u,power_demand=u,store=t) for n,u,t in zip((1,2,3,4,5),(0,2,2,2,2),(0,0,1,1,1))]
        verdict=dict(status='TRANSFER_SEMANTICS_VALID',stages=[dict(first_later_tick=i,action=str(i)) for i in range(5)])
        with patch.object(c.a.b,'check_outcome',return_value={'solar':True}),patch.object(c.tile_observation,'evaluate',return_value=verdict):
            self.assertEqual(c.check_outcome(rows,[],[])['delivery'],verdict);rows[3]['active_count']=2
            with self.assertRaisesRegex(ValueError,'settled aggregate differs'):c.check_outcome(rows,[],[])

if __name__=='__main__':unittest.main()
