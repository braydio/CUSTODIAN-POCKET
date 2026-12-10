"""Synthetic pixel recognition and information-boundary regression tests."""
import io
import unittest
from PIL import Image, PngImagePlugin
import player_perception as p


def encode(im,metadata=None):
    f=io.BytesIO();im.save(f,format="PNG",pnginfo=metadata);return f.getvalue()


def hud(hp=42,sta=36,warning=False):
    im=Image.new("RGB",p.SIZE,p.BG)
    for x,y,w,pattern,color in ((4,14,18,p.HEART,p.WARN if warning else p.CYAN),(4,28,24,p.STA,p.MUTED)):
        for j,bits in enumerate(pattern):
            for i in range(w):
                im.putpixel((x+i,y+j),color if (bits>>i)&1 else p.BG)
    for x,y,w,h,n,color in ((22,18,42,4,hp,p.WARN if warning else p.CYAN),(28,31,36,3,sta,p.WARN if warning else p.GOLD)):
        for j in range(h):
            for i in range(w): im.putpixel((x+i,y+j),color if i<n else p.EMPTY)
    return im


class PerceptionTests(unittest.TestCase):
    def test_full_and_partial_meter(self):
        r=p.perceive(encode(hud(33,25)))
        self.assertEqual(r["screen_context"],"hud_visible")
        self.assertEqual(r["health_meter"],dict(availability="visible",filled_px=33,width_px=42))
        self.assertEqual(r["stamina_meter"]["filled_px"],25)
        self.assertIn("exact_health",r["unknown_features"])

    def test_warning_and_visible_zero(self):
        r=p.perceive(encode(hud(0,5,True)))
        self.assertEqual(r["health_meter"]["filled_px"],0)
        self.assertEqual(r["stamina_meter"]["filled_px"],5)

    def test_unknown_screen_not_empty_meter(self):
        r=p.perceive(encode(Image.new("RGB",p.SIZE)))
        self.assertEqual(r["screen_context"],"unknown")
        self.assertIsNone(r["health_meter"]["filled_px"])

    def test_guard_missing_and_bar_discontinuity(self):
        im=hud();im.putpixel((7,17),p.BG)
        self.assertEqual(p.perceive(encode(im))["screen_context"],"unknown")
        im=hud();im.putpixel((30,18),p.EMPTY)
        r=p.perceive(encode(im))
        self.assertIsNone(r["health_meter"]["filled_px"])
        self.assertEqual(r["stamina_meter"]["filled_px"],36)

    def test_metadata_is_not_perception(self):
        im=hud();m=PngImagePlugin.PngInfo();m.add_text("diagnostic",'{"hp":1,"future_action":"A","raid_active":1}')
        plain,decorated=encode(im),encode(im,m)
        self.assertNotEqual(plain,decorated)
        self.assertEqual(p.perceive(plain),p.perceive(decorated))

    def test_current_frame_only_no_carry_forward(self):
        a=encode(hud());b=encode(Image.new("RGB",p.SIZE))
        first=p.perceive(a);self.assertIsNone(p.perceive(b)["health_meter"]["filled_px"])
        self.assertEqual(p.perceive(a),first)

    def test_wrong_input_refused(self):
        for bad in ({"hp":100},b"",b"x"*(p.MAX_PNG+1),encode(Image.new("RGB",(1,1)))):
            with self.subTest(type=type(bad)),self.assertRaises(ValueError): p.perceive(bad)

    def test_visible_feature_changes_with_pixels(self):
        self.assertNotEqual(p.perceive(encode(hud(42,36))),p.perceive(encode(hud(33,36))))

if __name__=="__main__":
    unittest.main()
