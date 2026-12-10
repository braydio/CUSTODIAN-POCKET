import unittest
import io
import tempfile
from pathlib import Path
from PIL import Image
import placement_policy as p
import placement_session as s


def view(site="invalid",cursor=None,inventory=None,online=False,**menu):
    m=dict(version=1,context="placement_tool",category=None,highlight=None,readiness=None,tool="storage",site=site)|menu
    return dict(menu=m,cursor=cursor,visible_inventory=inventory,outpost_online=online)


class PlacementTests(unittest.TestCase):
    def test_initial_selection(self):
        for i,(item,readiness,cmd) in enumerate((("extractor","need_materials","RIGHT"),("storage","ready","SELECT"))):
            v=view(context="catalogue",category="factory",highlight=item,readiness=readiness,tool=None,site=None)
            self.assertEqual(p.decide(v,p.COMMANDS[:i]),cmd)
        self.assertEqual(p.decide(view(context="catalogue",category="factory",highlight="storage",readiness="need_materials"),("RIGHT",)),"ABORT")

    def test_position_and_placement(self):
        for i,(x,site,prev,cmd) in enumerate(((106,"invalid",None,"LEFT"),(98,"invalid",[106,56],"LEFT"),(90,"place_prompt",[98,56],"PLACE")),2):
            self.assertEqual(p.decide(view(site,[x,56],[3,3]),p.COMMANDS[:i],prev),cmd)

    def test_no_progress_wrong_site_or_unaffordable_refused(self):
        for v,prev in ((view("invalid",[106,56],[3,3]),[106,56]),(view("invalid",[98,57],[3,3]),[106,56]),(view("invalid",[98,56],[0,1]),[106,56]),(view("place_prompt",[98,56],[3,3]),[106,56])):
            self.assertEqual(p.decide(v,p.COMMANDS[:3],prev),"ABORT")
        self.assertEqual(p.decide(view("invalid",[90,56],[3,3]),p.COMMANDS[:4],[98,56]),"ABORT")

    def test_post_placement_requires_fresh_combined_evidence(self):
        for v in (view("invalid",[90,56],[3,3],True),view("invalid",[90,56],[0,1]),view("invalid",[91,56],[0,1],True),view("place_prompt",[90,56],[0,1],True)):
            self.assertEqual(p.decide(v,p.COMMANDS,[90,56]),"ABORT")
        self.assertEqual(p.decide(view("invalid",[90,56],[0,1],True),p.COMMANDS,[90,56]),"STOP")

    def test_outline_unique_and_complete(self):
        im=Image.new("RGB",(240,160));color=p.COLORS["invalid"]
        def draw(x,y):
            for i in range(32):
                for point in ((x+i,y),(x+i,y+31),(x,y+i),(x+31,y+i)):im.putpixel(point,color)
        draw(106,56);self.assertEqual(p.cursor(im,"invalid"),[106,56]);self.assertIsNone(p.cursor(im,"place_prompt"))
        draw(10,60);self.assertIsNone(p.cursor(im,"invalid"));im.putpixel((10,60),(0,0,0));self.assertEqual(p.cursor(im,"invalid"),[106,56]);im.putpixel((110,56),(0,0,0));self.assertIsNone(p.cursor(im,"invalid"))

    def test_invalid_history_and_unknown_screen(self):
        with self.assertRaises(ValueError):p.decide(view(),("LEFT",))
        b=io.BytesIO();Image.new("RGB",(240,160)).save(b,format="PNG")
        self.assertEqual(p.decide(p.perceive(b.getvalue()),()),"ABORT")

    def fixture(self):
        steps=s.s.seed()
        for i,cmd in enumerate(p.COMMANDS,1):steps+=s.extension(i,cmd)
        pre=dict(mode=2,scrap=3,stone=3,active_count=2,store=0,power_gen=4,power_used=2,power_demand=2,tick=10)
        rows=[dict(pre) for _ in range(1069)]
        for i in range(964,1069):rows[i].update(scrap=0,stone=1,active_count=0,store=0)
        for i in range(997,1069):rows[i].update(active_count=3,store=1,tick=11)
        return rows,steps

    def test_rebuild_gate_not_raw_release_assumption(self):
        rows,steps=self.fixture();r=s.check_placement(rows,steps)
        self.assertEqual((r["debit_frame"],r["first_later_tick_frame"]),(964,997))
        rows[997]["active_count"]=0
        with self.assertRaisesRegex(ValueError,"settled placement"):s.check_placement(rows,steps)

    def test_extra_debit_refused(self):
        rows,steps=self.fixture();rows[1000]["scrap"]=1
        with self.assertRaisesRegex(ValueError,"exactly one"):s.check_placement(rows,steps)

    def test_withheld_requires_exact_stopped_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);name="038_reopen_for_storage_release.png";png=b"fixture"
            (r/name).write_bytes(png);(r/"decision-01.ready").write_text("816 038_reopen_for_storage_release\n")
            (r/"inputs.csv").write_text("relative_frame\n1\n")
            (r/"telemetry.csv").write_text("checkpoint,relative_frame\ninitial,0\n")
            ref=dict(images={name:s.s.sha(png)},inputs=[{"relative_frame":"1"}],rows=[dict(checkpoint="initial",relative_frame=0)])
            proc=dict(status="STALL_TIMEOUT",reaped=True,returncode=-9,last_progress=dict(phase="replay",frames=810),signals=["SIGTERM","SIGKILL"],cleanup_marker=False)
            state=dict(withheld={"command":"RIGHT"})
            self.assertEqual(s.check_withheld(r,proc,state,ref)["status"],"WITHHELD_COMMAND_WATCHDOG_VALID")
            with self.assertRaisesRegex(ValueError,"watchdog"):s.check_withheld(r,dict(proc,last_progress=dict(phase="replay",frames=840)),state,ref)
            (r/"inputs.csv").write_text("relative_frame\n1\n2\n")
            with self.assertRaisesRegex(ValueError,"input trace"):s.check_withheld(r,proc,state,ref)

    def test_extension_masks_and_lengths(self):
        steps=s.s.seed()
        for i,cmd in enumerate(p.COMMANDS,1):steps+=s.extension(i,cmd)
        self.assertEqual((sum(a["frames"] for a in steps),len(steps)),(1068,48))
        self.assertEqual([a["keys"] for a in steps[-10:]],[['RIGHT'],[],['A'],[],['LEFT'],[],['LEFT'],[],['A'],[]])

if __name__=="__main__":unittest.main()
