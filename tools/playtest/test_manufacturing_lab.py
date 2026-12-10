import unittest
import manufacturing_lab as m

def phase(name, keys=(), frames=6):
    return {"name":name,"steps":[{"frames":frames,"keys":list(keys)},{"frames":6,"keys":[]}]}

def plan(phases):
    return {"schema":1,"fabricator":{"x":40,"y":94,"kind":14},"phases":phases}

class ManufacturingLabTests(unittest.TestCase):
    def test_partial_legal_plan_keeps_prefix(self):
        base=[{"label":"seed","frames":12,"keys":[]}]
        steps,bounds=m.plan_steps(base,plan([phase("acquire",["RIGHT"])]),False)
        self.assertEqual(steps[:1],base)
        self.assertEqual(bounds,{"acquire":(12,24)})
        self.assertEqual(steps[1]["label"],"mfg_acquire_001")

    def test_final_requires_all_phases(self):
        with self.assertRaisesRegex(ValueError,"all six"):
            m.plan_steps([],plan([phase("acquire")]),True)

    def test_refuses_wrong_order_or_illegal_input(self):
        for phases in ([phase("solar")],[phase("acquire",["LEFT","RIGHT"])],
                       [phase("acquire",["CHEAT"])]):
            with self.assertRaises(ValueError):
                m.plan_steps([],plan(phases),False)

    def test_observation_must_be_neutral_and_long_enough(self):
        prefix=[phase(n) for n in m.PHASES[:4]]
        for bad in (phase("observe",["A"],300),phase("observe",[],20)):
            with self.assertRaisesRegex(ValueError,"neutral production"):
                m.plan_steps([],plan(prefix+[bad]),False)
        steps,bounds=m.plan_steps([],plan(prefix+[phase("observe",[],300),phase("collect",["A"])]),True)
        self.assertEqual(tuple(bounds),m.PHASES)
        self.assertGreaterEqual(bounds["observe"][1]-bounds["observe"][0],300)

    def test_anchor_not_known_other_building_or_out_of_bounds(self):
        for x,k in ((128,14),(40,12),(40,0)):
            p=plan([phase("acquire")]);p["fabricator"].update(x=x,kind=k)
            with self.assertRaisesRegex(ValueError,"anchor/kind"):
                m.plan_steps([],p,False)

    def test_measured_manufacturing_candidate(self):
        scalar=[];extra=[]
        for i in range(7):
            scalar.append(dict(scrap=[8,12,8,6,4,4,4][i],stone=3,
                metal=[0,2,2,1,1,1,2][i],components=0,active_count=[5,5,6,7,7,7,7][i],
                power_gen=[4,4,8,8,8,8,8][i],power_used=2 if i<3 else 5,
                power_demand=2 if i<3 else 5))
            extra.append(dict(building=0 if i<3 else 14,power=0 if i<3 else 2,
                machine_in=2 if i==4 else 0,machine_out=1 if i==5 else 0,machine_progress=0))
        bounds={n:(i,i+1) for i,n in enumerate(m.PHASES)}
        x=m.outcome(scalar,extra,bounds,{"kind":14})
        self.assertEqual(x["finding"],"MANUFACTURING_TRACE_CANDIDATE_PASS")
        self.assertTrue(all(x["checks"].values()))
        scalar[-1]["metal"]=1
        self.assertEqual(m.outcome(scalar,extra,bounds,{"kind":14})["finding"],
                         "MANUFACTURING_OBJECTIVE_NOT_CONFIRMED")

    def test_collection_alone_does_not_establish_production(self):
        scalar=[dict(scrap=4,stone=2,metal=0,components=0)]*2
        x=m.outcome(scalar,[{},{}],{"acquire":(0,1)},{"kind":14})
        self.assertEqual(x["finding"],"MANUFACTURING_ROUTE_DISCOVERY")
        self.assertFalse(x["checks"]["initial_metal_acquired"])

    def test_scenario_canonical_encoding(self):
        self.assertEqual(m.scenario_bytes({"z":1,"a":2}),b'{\n  "a": 2,\n  "z": 1\n}\n')

if __name__=="__main__":
    unittest.main()
