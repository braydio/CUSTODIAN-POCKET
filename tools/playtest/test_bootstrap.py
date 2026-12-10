import unittest
import bootstrap_policy as p
import bootstrap_session as b


class BootstrapTests(unittest.TestCase):
    def test_route_reduces_seed_and_settles(self):
        steps=b.route();self.assertEqual((len(steps),sum(x['frames'] for x in steps),len(b.ENDS)),(21,648,9))
        self.assertEqual(sum(x['frames'] for x in steps[:5]),490)
        self.assertEqual(steps[-1],dict(label='place_solar_release',frames=60,keys=[]))
        self.assertEqual(b.hook().count('command='),8)

    def test_every_guard_required(self):
        for n,rule in enumerate(p.RULES):
            v=dict(rule,cursor=[124,56]);prev=dict(cursor=[124,64] if n in (6,7) else [124,56])
            self.assertEqual(p.decide(v,p.COMMANDS[:n],prev),(p.COMMANDS+('STOP',))[n])
            for key in rule:self.assertEqual(p.decide(dict(v,**{key:None}),p.COMMANDS[:n],prev),'ABORT')

    def test_cursor_progress_and_history(self):
        v=dict(p.RULES[6],cursor=[124,56])
        for prev in (None,dict(cursor=None),dict(cursor=[124,56]),dict(cursor=[125,64])):
            self.assertEqual(p.decide(v,p.COMMANDS[:6],prev),'ABORT')
        with self.assertRaises(ValueError):p.decide(v,('PLACE',),None)

    def rows(self):
        rows=[]
        for i in range(649):
            a=dict(scrap=8,stone=8,active_count=0,power_gen=0,power_used=0,power_demand=0,store=0,mode=2,tick=0)
            if 518<=i<585:a['scrap']=12
            if i>=585:a.update(scrap=8,stone=6)
            if i>=617:a.update(active_count=1,power_gen=4,tick=1)
            rows.append(a)
        return rows

    def test_source_grounded_settling(self):
        rows=self.rows();self.assertEqual(b.check_outcome(rows)['first_later_tick_frame'],617)
        rows[617]['power_gen']=0
        with self.assertRaisesRegex(ValueError,'not settled'):b.check_outcome(rows)

    def test_extra_debit_and_wrong_harvest_refused(self):
        rows=self.rows();rows[640]['scrap']=7
        with self.assertRaisesRegex(ValueError,'transition count'):b.check_outcome(rows)
        rows=self.rows();rows[520]['scrap']=11
        with self.assertRaises(ValueError):b.check_outcome(rows)

    def test_no_subsequent_tick_refused(self):
        rows=self.rows()
        for row in rows:row['tick']=0
        with self.assertRaisesRegex(ValueError,'not settled'):b.check_outcome(rows)

if __name__=='__main__':unittest.main()
