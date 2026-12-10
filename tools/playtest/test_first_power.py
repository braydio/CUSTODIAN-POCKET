"""Synthetic cache reconstruction checks; no ROM or emulator required."""
import copy
import unittest
from check_first_power import evaluate, CACHE, STAGES


class EconomySemanticTests(unittest.TestCase):
    def fixture(self):
        labels=["harvest_scrap_release","place_solar","place_solar_release","solar_settle",
                "place_extractor","place_extractor_release","extractor_settle",
                "place_storage","place_storage_release","storage_settle","exit_build",
                "exit_build_release","collect_output_release"]
        steps=[{"label":s,"frames":1} for s in labels]
        base=dict(mode=2,tick=0,scrap=12,stone=8,battery_count=0,battery_capacity=0,
                  battery_charge=0,battery_draw=0,energy_stored=0,research_at=-1,
                  research_ticks=0,tech_level=0,raid_target=-1,raid_number=0,raid_active=0)
        base.update(dict.fromkeys(CACHE,0))
        rows=[]
        for i in range(len(steps)+1):
            r=dict(base,relative_frame=i)
            for debit,(_,_,after,want) in zip((2,5,8),STAGES):
                if i>=debit:
                    r.update(scrap=after[0],stone=after[1])
                    if i>=debit+2:
                        r.update(dict(zip(CACHE,want)),tick=debit)
                    else:
                        r["active_count"]=0
            if i>=12: r["mode"]=1
            if i==13: r["scrap"]=4
            rows.append(r)
        return rows,steps

    def test_accepts_intermediate_cache_reset(self):
        rows,steps=self.fixture()
        r=evaluate(rows,steps)
        self.assertEqual(r["status"],"ECONOMY_SEMANTICS_VALID")
        self.assertEqual([s["first_later_tick_frame"] for s in r["construction"]],[4,7,10])
        self.assertEqual(r["construction"][0]["release_cache"]["active_count"],0)

    def test_refuses_wrong_cache_at_first_later_tick(self):
        rows,steps=self.fixture(); rows[4]["power_gen"]=0
        with self.assertRaisesRegex(ValueError,"first subsequent tick"):
            evaluate(rows,steps)

    def test_refuses_missing_successor(self):
        rows,steps=self.fixture(); rows[4]["tick"]=0
        with self.assertRaisesRegex(ValueError,"no subsequent simulation tick"):
            evaluate(rows,steps)

    def test_refuses_wrong_material_debit(self):
        rows,steps=self.fixture(); rows[3]["scrap"]=9
        with self.assertRaisesRegex(ValueError,"inventory gate"):
            evaluate(rows,steps)

    def test_refuses_inactive_sentinel_violation(self):
        rows,steps=self.fixture(); rows[10]["raid_target"]=5
        with self.assertRaisesRegex(ValueError,"sentinel mismatch"):
            evaluate(rows,steps)


if __name__=="__main__":
    unittest.main()
