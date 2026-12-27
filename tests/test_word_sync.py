import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.extend(str(Path(__file__).resolve().parents[1]/p) for p in ('animation','youtube','.'))
from animation import methods,word_sync
import production
import sync_samples


class Timing(unittest.TestCase):
    def test_motion_tracks_irregular_words(self):
        for fps in (24,30,60):
            times=[.15,.48,.69,1.72,2.02,2.36,3.12]
            clock=word_sync.Clock('a tiny bird flies over the sea'.split(),times,
                [0,2.02,4],[0,4,7],[dict(label='Sky',cueWord='Bird!'),dict(label='Sea')],dict(fps=fps))
            for i,k in enumerate(clock.frames):
                j,progress,beat=clock.at(k)
                self.assertEqual(j,int(i>=4))
                self.assertEqual(beat['index'],i-clock.edges[j])
                self.assertAlmostEqual(beat['phase'],0)
                self.assertLess(k/fps-times[i],1/fps)
            self.assertEqual(clock.at(0)[2]['index'],-1)
            self.assertAlmostEqual(clock.at(clock.frames[2])[1],.5)
            self.assertEqual(clock.at(clock.frames[2])[2]['hit'],0)
            for a,b in zip(clock.boundaries,clock.boundaries[1:]):
                track=[clock.at(k)[1] for k in range(a,b)]
                self.assertEqual(track,sorted(track))
                self.assertLess(track[-1],1)

    def test_collision_and_fallback(self):
        clock=word_sync.Clock(['a','b','c'],[.25,.26,.28],[0,1],[0,3],[dict(label='X')],dict(fps=24))
        self.assertEqual(clock.frames,[6,7,8])
        self.assertEqual(clock.report['source'],'estimate')

    @patch.object(methods,'guide')
    def test_bella_samples(self,guide):
        self.assertEqual(len(sync_samples.EDITIONS),2)
        for i in range(2):
            c,p=sync_samples.order(i)
            s=c['settings']
            production.check_plan(p,s,[])
            self.assertEqual((s['ratio'],s['seconds'],s['publish']),('9:16',30,'library'))
            shots=methods.storyboard(p)
            for shot,scene,card in zip(shots,p['scenes'],p['cards'],strict=True):
                self.assertIn(scene['cueWord'],shot['narration'].split())
                shot['card']=card
            self.assertTrue(methods.program(s['style'],shots,s,'')['design']['rows'])
