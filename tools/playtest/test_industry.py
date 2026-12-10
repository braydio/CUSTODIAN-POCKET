import unittest
from PIL import Image
import industry_policy as p
import industry_session as s


class IndustryTests(unittest.TestCase):
    def test_pinned_route(self):
        route=s.route()
        self.assertEqual((len(route),sum(x['frames'] for x in route),len(s.ENDS)),(85,3426,25))
        self.assertEqual(route[:38],s.s.seed())
        self.assertEqual(len(p.RULES),len(p.COMMANDS)-5)

    def test_all_post_storage_guards(self):
        for n,rule in enumerate(p.RULES,6):
            v=dict(rule,cursor=[100,50]);prev={'cursor':[100,58] if n in (14,15) else [108,50] if n in (16,21) else [100,50]}
            self.assertEqual(p.decide(v,p.COMMANDS[:n],prev),p.COMMANDS[n] if n<len(p.COMMANDS) else 'STOP')
            for k in rule:
                self.assertEqual(p.decide(dict(v,**{k:None}),p.COMMANDS[:n],prev),'ABORT')

    def test_cursor_motion_required(self):
        for n in (14,15,16,21):
            v=dict(p.RULES[n-6],cursor=[100,50])
            self.assertEqual(p.decide(v,p.COMMANDS[:n],{'cursor':[100,50]}),'ABORT')
            self.assertEqual(p.decide(v,p.COMMANDS[:n],{'cursor':None}),'ABORT')
        for n in (17,22):
            v=dict(p.RULES[n-6],cursor=[100,50])
            self.assertEqual(p.decide(v,p.COMMANDS[:n],{'cursor':[101,50]}),'ABORT')

    def test_unknown_cursor_and_history(self):
        v=dict(p.RULES[7],cursor=None)
        self.assertEqual(p.decide(v,p.COMMANDS[:13],None),'ABORT')
        with self.assertRaises(ValueError):p.decide(v,('PLACE',),None)

    def test_unique_belt_outline(self):
        im=Image.new('RGB',(240,160));color=p.storage.COLORS['invalid']
        def draw(x,y):
            for i in range(16):
                for pt in ((x+i,y),(x+i,y+15),(x,y+i),(x+15,y+i)):im.putpixel(pt,color)
        draw(116,66);self.assertEqual(p.belt_cursor(im,'invalid'),[116,66]);draw(20,30);self.assertIsNone(p.belt_cursor(im,'invalid'))

    def test_generated_hook_fixed_route(self):
        hook=s.hook();self.assertEqual(hook.count('command='),24);self.assertIn('assert(cmd==spec.command',hook);self.assertIn('emu:setKeys(0)',hook);self.assertNotIn('emu:write',hook)

if __name__=='__main__':unittest.main()
