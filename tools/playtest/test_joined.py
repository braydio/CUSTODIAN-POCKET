import json
import unittest
from unittest.mock import patch
import joined_policy as p
import joined_session as j
import tile_observation as t


class JoinedTests(unittest.TestCase):
    def test_route_and_seed(self):
        steps=j.route();self.assertEqual(steps[:35],j.extractor.route());self.assertEqual((len(steps),sum(a['frames'] for a in steps),len(j.ENDS)),(84,3642,41))
        self.assertEqual(j.hook().count('command='),40)

    def test_transition_requires_completed_early_policy(self):
        n=len(p.early.COMMANDS);view={'early':{},'industry':{}}
        for answer,expected in (('STOP','REOPEN_FACTORY'),('ABORT','ABORT')):
            with patch.object(p.early,'decide',return_value=answer):self.assertEqual(p.decide(view,p.COMMANDS[:n],None),expected)

    def test_industry_history_scoped(self):
        n=len(p.early.COMMANDS)+1
        with patch.object(p.industry,'decide',return_value='RIGHT') as call:
            self.assertEqual(p.decide({'industry':{}},p.COMMANDS[:n],None),'RIGHT');call.assert_called_once_with({},(),None)
        with self.assertRaises(ValueError):p.decide({},('PLACE',),None)

    def test_terminal_empty_or_one_not_unknown(self):
        v=dict(p.industry.RULES[-1]);history=p.COMMANDS
        for label,expected in (('output_empty','STOP'),('output_one','STOP'),(None,'ABORT')):
            self.assertEqual(p.decide({'industry':dict(v,label=label)},history,None),expected)
        self.assertEqual(p.decide({'industry':dict(v,inventory='4/1')},history,None),'ABORT')

    def test_schema_bound_to_exact_route(self):
        d=json.loads(j.TILE_SCHEMA.read_text());m=dict(release=d['release'],rom_sha256=d['rom_sha256'],telemetry_elf_sha256=d['elf_sha256'],telemetry_profile='infrastructure',telemetry_sampling='every_frame')
        self.assertEqual(t.schema_for(m,j.SCENARIO,j.TILE_SCHEMA)[1],j.TILE_SHA)
        with self.assertRaises(ValueError):t.schema_for(m,j.SCENARIO)
        with self.assertRaises(ValueError):t.schema_for(m,j.extractor.SCENARIO,j.TILE_SCHEMA)
        self.assertEqual(t.schema_for(m,j.extractor.SCENARIO)[0]['arrays'],d['arrays'])

    def test_outcome_checks_prefix_and_delivery(self):
        with self.assertRaises(ValueError):j.check_outcome([],[],[])
        rows=[{}]*(j.MAX_FRAMES+1);steps=j.s.normalized(j.route())
        with patch.object(j.extractor,'check_outcome',return_value={'early':True}) as early,patch.object(t,'evaluate',return_value={'status':'TRANSFER_SEMANTICS_VALID'}) as delivery:
            self.assertEqual(j.check_outcome(rows,[],steps)['bootstrap'],{'early':True});early.assert_called_once_with(rows[:985]);delivery.assert_called_once_with([],rows,steps)
        with patch.object(j.extractor,'check_outcome',return_value={}),patch.object(t,'evaluate',return_value={'status':'TRANSFER_SEMANTICS_INVALID'}):
            with self.assertRaises(ValueError):j.check_outcome(rows,[],steps)

if __name__=='__main__':unittest.main()
