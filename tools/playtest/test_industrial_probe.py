import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from PIL import Image
import industrial_probe as p

def rows(values):
    scalar = [dict(mode=1,active_count=5,power_gen=4,power_used=2,power_demand=2,
                   scrap=2,stone=1,metal=0,components=0,raid_active=0) for _ in values]
    tiles = [dict(storage_machine_in=v,storage_building=13,extractor_power=2,
                  extractor_machine_out=4,west_belt_item=1,south_belt_item=1) for v in values]
    return scalar,tiles

class IndustrialProbeTests(unittest.TestCase):
    def test_capacity_schedule_exact_prefix_and_neutral_suffix(self):
        base=[p.step("observe_transfer",3600)]
        prefix,full=p.scenario(base,"capacity")
        self.assertEqual(prefix,base)
        self.assertEqual(sum(s["frames"] for s in full),7800)
        self.assertEqual([s["frames"] for s in full[1:]],[3600,600])
        self.assertTrue(all(s["keys"]==[] for s in full[1:]))

    def test_factory_schedule_uses_navigation_only(self):
        base=[p.step("reopen_for_storage_release",990),p.step("later",1)]
        prefix,full=p.scenario(base,"factory")
        self.assertEqual(prefix,base[:1])
        self.assertEqual(sum(s["frames"] for s in full),1242)
        self.assertEqual([s["keys"][0] for s in full[1:] if s["keys"]],list(p.DIRECTIONS))
        self.assertEqual(len(full),15)

    def test_wrong_prefix_refused(self):
        with self.assertRaises(ValueError):
            p.scenario([p.step("wrong",3600)],"capacity")
        with self.assertRaises(ValueError):
            p.scenario([p.step("reopen_for_storage_release",989)],"factory")

    def test_saturation_stable_and_upstream_evidence(self):
        s,t=rows([6]+list(range(7,21))+[20]*600)
        x=p.capacity_outcome(s,t,0)
        self.assertEqual(x["finding"],"CAPACITY_STABLE_600_PLUS_FRAMES")
        self.assertEqual(x["first_full_frame"],14)
        self.assertEqual(x["stable_full_observations"],601)
        self.assertEqual(x["stable_full_extractor_output_max"],4)
        self.assertEqual(x["stable_full_west_raw_samples"],601)

    def test_capacity_does_not_invent_success(self):
        for values,expected in (([6,7,8],"CAPACITY_NOT_REACHED_WITHIN_BUDGET"),
                               ([6,20,20],"CAPACITY_REACHED_SHORT_DWELL")):
            s,t=rows(values)
            self.assertEqual(p.capacity_outcome(s,t,0)["finding"],expected)

    def test_overflow_or_unexplained_decrease_flagged(self):
        for values in ([6,20,21],[6,9,8]):
            s,t=rows(values)
            self.assertEqual(p.capacity_outcome(s,t,0)["finding"],"CAPACITY_INVARIANT_FAILED")

    def test_power_interruption_is_separate_finding(self):
        s,t=rows([6,7,7,6])
        s[2]["power_gen"]=2
        x=p.capacity_outcome(s,t,0)
        self.assertEqual(x["finding"],"CAPACITY_WINDOW_INTERRUPTED")
        self.assertEqual(x["first_disruption_frame"],2)

    def test_factory_observation_distinguishes_navigation_and_state_change(self):
        prefix=[p.step("reopen_for_storage_release",1)]
        full=prefix+[p.step("right",1,["RIGHT"]),p.step("release",1)]
        s=[dict(scrap=3,stone=3,metal=0,components=0,active_count=2,store=0) for _ in range(4)]
        entry={"category":"factory","highlight":"extractor","context":"catalogue"}
        other={"category":"factory","highlight":None,"context":"catalogue"}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ("001_reopen_for_storage_release.png","003_release.png"):
                Image.new("RGB",(240,160)).save(root/name)
            with patch.object(p,"menu_view",side_effect=[entry,other]):
                self.assertEqual(p.factory_outcome(root,prefix,full,s)["finding"],"FACTORY_NAVIGATION_CAPTURED")
            s[-1]["scrap"]=2
            with patch.object(p,"menu_view",side_effect=[entry,other]):
                self.assertEqual(p.factory_outcome(root,prefix,full,s)["finding"],"FACTORY_NAVIGATION_STATE_CHANGED")

if __name__=="__main__":
    unittest.main()
