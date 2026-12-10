import io
import unittest
from PIL import Image
from menu_perception import menu_view
from storage_policy import recommend


def view(**changes):
    return dict(version=1,context="unknown",category=None,highlight=None,readiness=None,tool=None,site=None) | changes


class StoragePolicyTests(unittest.TestCase):
    def test_extractor_to_storage_navigation(self):
        v=view(context="catalogue",category="factory",highlight="extractor",readiness="need_materials")
        self.assertEqual(recommend(v)["keys"],["RIGHT"])
        self.assertEqual(recommend(v,("RIGHT",))["status"],"WAIT")

    def test_storage_confirmation_only_when_ready(self):
        v=view(context="catalogue",category="factory",highlight="storage",readiness="ready")
        self.assertEqual(recommend(v,("RIGHT",))["keys"],["A"])
        self.assertEqual(recommend(v,("RIGHT","A"))["status"],"WAIT")
        for readiness in (None,"need_materials"):
            self.assertEqual(recommend(dict(v,readiness=readiness))["status"],"WAIT")

    def test_selected_does_not_place(self):
        for site in ("invalid","place_prompt"):
            r=recommend(view(context="placement_tool",tool="storage",site=site),("RIGHT","A"))
            self.assertEqual((r["status"],r["keys"]),("SELECTED",[]))
        self.assertEqual(recommend(view(context="placement_tool",tool="extractor",site="place_prompt"))["status"],"WAIT")

    def test_unknown_and_other_catalogue_wait(self):
        for v in (view(),view(context="catalogue"),view(context="catalogue",category="factory")):
            self.assertEqual(recommend(v)["keys"],[])

    def test_refuse_extra_input_and_history(self):
        with self.assertRaises(ValueError): recommend(dict(view(),hp=100))
        for history in (("A","A"),("RIGHT","RIGHT"),("LEFT",),["RIGHT"]):
            with self.assertRaises(ValueError): recommend(view(),history)

    def test_unknown_pixels_and_invalid_image(self):
        b=io.BytesIO();Image.new("RGB",(240,160)).save(b,format="PNG")
        self.assertEqual(menu_view(b.getvalue()),view())
        with self.assertRaises(ValueError): menu_view(b"")


if __name__=="__main__":
    unittest.main()
