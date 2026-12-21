"""Check alignment against actual narration when generated scene labels drift."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.extend(str(Path(__file__).resolve().parents[1]/x) for x in ('animation','youtube','.'))
import production
from animation import showcase,visual_cues

class VisualCues(unittest.TestCase):
    def test_shifted_labels_follow_audio(self):
        scenes=[dict(label='Laptop'),dict(label='Train'),dict(label='Other')]
        mapped=visual_cues.match(scenes,'Traffic lights go dark.\n\nA hospital starts up.\nOther.')
        self.assertEqual([s.get('subject') for s in mapped],['traffic','hospital',None])
        self.assertEqual(scenes[0],dict(label='Laptop'))
        self.assertEqual(visual_cues.match(scenes,'Only one paragraph'),scenes)

    def test_recover_previous_motion_names(self):
        c,p=showcase.order('blueprint',0)
        p['scenes'][0]['motion']='brake'
        p['scenes'][1]['motion']='gear'
        with patch.object(production.film.m,'icon'):
            production.check_plan(p,c['settings'],[])
        self.assertEqual([s['motion'] for s in p['scenes'][:2]],['freeze','orbit'])
        p['scenes'][0]['motion']='unsupported'
        with self.assertRaises(production.Hold):
            production.check_plan(p,c['settings'],[])

    def test_revisits_and_distinct_shots(self):
        rows=[dict(label='Generic',symbol='🐟') for _ in range(4)]
        mapped=visual_cues.match(rows,'A red starfish.\nA flashlight.\nRed starfish.\nA flashlight.')
        self.assertEqual([r['ocean'] for r in mapped],['star','beam','star','beam'])
        self.assertEqual([r.get('revisit',0) for r in mapped],[0,0,1,1])
        self.assertFalse(any('revisit' in r for r in rows))

    def test_unformatted_script_keeps_boundaries(self):
        text='The train stops. A hospital shines. The phone rings.'
        self.assertEqual(production.film.word_boundaries(text,3),[3,6])
        self.assertEqual(production.film.word_boundaries('A train.\nThe hospital stays lit.\nA mobile phone.',3),[2,6])

    def test_ocean_storyboard(self):
        from animation import ocean,styles
        import cairocffi as ca
        self.assertEqual(len(set(key for _,key,_ in ocean.CUES)),len(ocean.CUES))
        surface=ca.ImageSurface(ca.FORMAT_RGB24,320,180)
        for _,key,_ in ocean.CUES:
            for t in (0,.5,.99):
                production.film.m.context(surface)
                production.film.a.pen.scale(.25,.25)
                styles.draw('blueprint',dict(ocean=key),0,t*4,t,1280,720,False)
