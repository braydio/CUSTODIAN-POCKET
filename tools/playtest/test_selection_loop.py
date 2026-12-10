"""Offline unit tests for bounded selection orchestration; no native execution."""
import unittest
import io
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
import selection_loop as s


def view(**kwargs):
    return dict(version=1,context="unknown",category=None,highlight=None,readiness=None,tool=None,site=None) | kwargs

EXTRACTOR=view(context="catalogue",category="factory",highlight="extractor",readiness="need_materials")
STORAGE=view(context="catalogue",category="factory",highlight="storage",readiness="ready")
SELECTED=view(context="placement_tool",tool="storage",site="invalid")


class MockCapture:
    def __init__(self,views,mutation=None):
        self.views=views;self.calls=[];self.seen={};self.mutation=mutation

    def capture(self,steps,index):
        self.calls.append(steps)
        names=s.image_names(steps); images={n:s.sha(n.encode()) for n in names}
        expected=[(a["label"],a["mask"]) for a in s.normalized(steps) for _ in range(a["frames"])]
        rows=[dict(relative_frame=i,emulator_frame=s.BOOT if i==0 else s.BOOT+i-1,mode=2,scrap=3,stone=3,active_count=2,store=0,power_gen=4,power_used=2,power_demand=2) for i in range(len(expected)+1)]
        inputs=[dict(relative_frame=i,emulator_frame=s.BOOT+i-1,requested_mask=mask,observed_mask=mask,label=label) for i,(label,mask) in enumerate(expected,1)]
        png=names[-1].encode();self.seen[png]=self.views[index-1]
        snap=dict(images=images,png=png,inputs=inputs,rows=rows)
        if self.mutation:self.mutation(index,snap)
        return snap

    def perceive(self,png): return self.seen[png]


class SelectionLoopTests(unittest.TestCase):
    def run_mock(self,views,mutation=None,policy=s.recommend):
        m=MockCapture(views,mutation)
        return s.drive(m.capture,perception=m.perceive,policy=policy),m

    def test_success_only_issues_two_commands(self):
        r,m=self.run_mock([EXTRACTOR,STORAGE,SELECTED])
        self.assertEqual(r["status"],"STORAGE_SELECTION_VALID")
        self.assertEqual(r["issued"],["RIGHT","A"])
        self.assertEqual([d["replay_frames"] for d in r["decisions"]],[816,864,912])
        self.assertEqual(r["replay_frames_executed"],2592)
        self.assertEqual([x["keys"] for x in m.calls[-1][s.PREFIX_STEPS:]],[ ["RIGHT"],[],["A"],[] ])
        self.assertFalse(r["native_session_continuous"])

    def test_unknown_waits_bounded_and_neutral(self):
        r,m=self.run_mock([view(),view(),view()])
        self.assertEqual(r["status"],"SELECTION_NOT_CONFIRMED")
        self.assertEqual(r["issued"],[])
        self.assertEqual(r["neutral_waits"],2)
        self.assertEqual([d["replay_frames"] for d in r["decisions"]],[816,846,876])
        self.assertTrue(all(not x["keys"] for x in m.calls[-1][s.PREFIX_STEPS:]))

    def test_unchanged_menu_waits_without_repeating(self):
        r,m=self.run_mock([EXTRACTOR,EXTRACTOR,STORAGE,STORAGE,SELECTED])
        self.assertEqual(r["status"],"STORAGE_SELECTION_VALID")
        self.assertEqual(r["neutral_waits"],2)
        self.assertEqual([x["keys"] for x in m.calls[-1][s.PREFIX_STEPS:] if x["keys"]],[["RIGHT"],["A"]])
        self.assertEqual(r["final_frame"],972)

    def test_prefix_divergence_stops(self):
        for key in ("rows","images","inputs"):
            def mutate(i,snap):
                if i==2:
                    if key=="rows": snap["rows"][2]["scrap"]=99
                    elif key=="images": snap["images"]["000_initial.png"]="0"*64
                    else: snap["inputs"][1]["observed_mask"]=999
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,"prefix differs|stage input alignment"):
                self.run_mock([EXTRACTOR,STORAGE],mutate)

    def test_unaffordable_storage_does_not_select(self):
        blocked=dict(STORAGE,readiness="need_materials")
        r,m=self.run_mock([EXTRACTOR,blocked,blocked,blocked])
        self.assertEqual(r["issued"],["RIGHT"])
        self.assertEqual(r["status"],"SELECTION_NOT_CONFIRMED")

    def test_invalid_policy_command_refused(self):
        def bad(v,h):return {"status":"RECOMMEND","keys":["A"],"hold_frames":18,"release_frames":30}
        with self.assertRaisesRegex(ValueError,"unsafe selection recommendation"):
            self.run_mock([EXTRACTOR],policy=bad)

    def test_retrospective_oracle_rejects_placement(self):
        def mutate(i,snap):
            if i==3: snap["rows"][-1]["scrap"]=0
        with self.assertRaisesRegex(ValueError,"selection altered"):
            self.run_mock([EXTRACTOR,STORAGE,SELECTED],mutate)

    def test_false_selected_without_commands_refused(self):
        with self.assertRaisesRegex(ValueError,"both policy commands"):
            self.run_mock([SELECTED])

    def test_cli_forwards_paths_and_returns_failure(self):
        args=["selection_loop.py"]+[a for name in ("runner","rom","validation","parent","output") for a in ("--"+name,name)]
        with patch("sys.argv",args),patch.object(s,"execute",return_value={"status":"SELECTION_NOT_CONFIRMED"}) as execute,redirect_stdout(io.StringIO()):
            self.assertEqual(s.main(),1)
        execute.assert_called_once_with(*(Path(k) for k in ("runner","rom","validation","parent","output")))

    def test_stale_final_capture_refused(self):
        def mutate(i,snap): snap["png"]=b"old capture"
        with self.assertRaisesRegex(ValueError,"fresh final screenshot mismatch"):
            self.run_mock([EXTRACTOR],mutate)

if __name__=="__main__":
    unittest.main()
