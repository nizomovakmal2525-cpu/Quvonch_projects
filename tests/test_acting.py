import unittest
from types import SimpleNamespace
from animation import acting
from animation.methods import crayon


class ActingTests(unittest.TestCase):
    def test_timing_and_no_face(self):
        clock=SimpleNamespace(frames=[5,34,62],focus=[1,2],report={})
        rows=[{'narration':'A lost friend'},{'emotion':'happy'}]
        cast=acting.direct(clock,{},rows,['child','home'])
        self.assertEqual(cast[0]['emotion'],'sad')
        self.assertEqual(cast[0]['cue'],34)
        self.assertIsNone(cast[1])
        self.assertEqual(acting.direct(clock,{'acting':'native'},rows,['child','star']),[])
        levels=[acting.reaction(cast[0],dict(hit=t))['level'] for t in (-1,0,1)]
        self.assertGreater(levels[1],max(levels[::2]))

    def test_manual_overrides_ai(self):
        card=dict(hero='star',companion='cloud',backdrop='sky',action='rock',
                  camera='pan',emotion='happy',drawing=[])
        shot=dict(index=0,narration='She was afraid.',emotion='sad',label='Cloud',card=card)
        p=crayon.program([shot],{},'',None)
        self.assertEqual(p['design']['rows'][0]['emotion'],'sad')

    def test_cairo_faces(self):
        from animation import film
        import cairocffi as ca
        for role in ['classic','stick']:
            drawings=set()
            for mood in acting.MOODS:
                image=ca.ImageSurface(ca.FORMAT_RGB24,300,350)
                film.m.context(image)
                actor=film.a.actor if role=='classic' else film.styles.astra
                actor(150,320,1,1,'wave',dict(emotion=mood,level=1,pulse=1))
                drawings.add(bytes(image.get_data()))
            self.assertEqual(len(drawings),len(acting.MOODS))
