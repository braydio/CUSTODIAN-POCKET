import unittest
import extractor_policy as p
import extractor_session as e


def view(**kw):
    return dict(solar=dict(context='unknown',power_category=None,item=None,ready=False,inventory='8/6',power='0/4'),menu=dict(context='placement_tool',tool='extractor',site='invalid',category=None,highlight=None,readiness=None),cursor=[100,56],belts_north=False,inventory_3_3=False,power_2_4=False)|kw


class ExtractorTests(unittest.TestCase):
    def test_exact_accepted_prefix_and_new_route(self):
        steps=e.route();self.assertEqual(steps[:21],e.bootstrap.route())
        self.assertEqual((len(steps),sum(x['frames'] for x in steps),len(e.ENDS)),(35,984,16))
        self.assertEqual(e.hook().count('command='),15)
        self.assertEqual(steps[-1],dict(label='place_extractor_release',frames=90,keys=[]))

    def test_catalogue_requires_category_highlight_and_ready(self):
        v=view(solar=dict(context='catalogue',power_category='power',item='solar',ready=True))
        self.assertEqual(p.decide(v,p.COMMANDS[:9],None),'BELTS')
        v['solar']['ready']=False;self.assertEqual(p.decide(v,p.COMMANDS[:9],None),'ABORT')
        v=view(menu=dict(context='catalogue'),belts_north=True,solar=dict(ready=True))
        self.assertEqual(p.decide(v,p.COMMANDS[:10],None),'FACTORY')
        self.assertEqual(p.decide(dict(v,belts_north=False),p.COMMANDS[:10],None),'ABORT')
        v=view(menu=dict(context='catalogue',category='factory',highlight='extractor',readiness='ready'))
        self.assertEqual(p.decide(v,p.COMMANDS[:11],None),'SELECT_EXTRACTOR')
        v['menu']['readiness']='need_materials';self.assertEqual(p.decide(v,p.COMMANDS[:11],None),'ABORT')

    def test_cursor_and_valid_site(self):
        v=view();self.assertEqual(p.decide(v,p.COMMANDS[:12],None),'LEFT')
        self.assertEqual(p.decide(v,p.COMMANDS[:13],view(cursor=[116,56])),'LEFT')
        self.assertEqual(p.decide(v,p.COMMANDS[:13],view()),'ABORT')
        self.assertEqual(p.decide(v,p.COMMANDS[:14],view(cursor=[116,56])),'ABORT')
        v['menu']['site']='place_prompt';self.assertEqual(p.decide(v,p.COMMANDS[:14],view(cursor=[116,56])),'PLACE_EXTRACTOR')

    def test_terminal_requires_materials_and_power(self):
        v=view(inventory_3_3=True,power_2_4=True)
        self.assertEqual(p.decide(v,p.COMMANDS[:15],view()),'STOP')
        for k in ('inventory_3_3','power_2_4'):
            self.assertEqual(p.decide(dict(v,**{k:False}),p.COMMANDS[:15],view()),'ABORT')
        self.assertEqual(p.decide(v,p.COMMANDS[:15],view(cursor=[116,56])),'ABORT')

    def rows(self):
        rows=[]
        for i in range(985):
            a=dict(scrap=8,stone=8,active_count=0,power_gen=0,power_used=0,power_demand=0,store=0,mode=2,tick=0)
            if 518<=i<585:a['scrap']=12
            if i>=585:a.update(scrap=8,stone=6)
            if i>=617:a.update(active_count=1,power_gen=4,tick=1)
            if i>=892:a.update(scrap=3,stone=3,active_count=0,power_gen=0)
            if i>=930:a.update(active_count=2,power_gen=4,power_used=2,power_demand=2,tick=2)
            rows.append(a)
        return rows

    def test_oracle_waits_for_first_later_tick(self):
        rows=self.rows();v=e.check_outcome(rows);self.assertEqual((v['debit_frame'],v['first_later_tick_frame']),(892,930))
        rows[930]['power_used']=0
        with self.assertRaisesRegex(ValueError,'not settled'):e.check_outcome(rows)

    def test_oracle_rejects_extra_or_early_debit(self):
        rows=self.rows();rows[980]['scrap']=4
        with self.assertRaisesRegex(ValueError,'unexpected extractor debit'):e.check_outcome(rows)
        rows=self.rows();rows[888]['stone']=3
        with self.assertRaises(ValueError):e.check_outcome(rows)

if __name__=='__main__':unittest.main()
