import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
import numpy as np

sys.path.extend(str(Path(__file__).resolve().parents[1]/x) for x in ('animation','youtube','.'))
from animation import film,showcase,story
import production

class SpeechTests(unittest.TestCase):
    def test_speed_and_cues(self):
        hz=22050
        # A known tone must have the same sample count and pitch after mixing.
        pcm=(15000*np.sin(np.arange(3*hz)*2*np.pi*440/hz)).astype('<i2')
        for fps in (24,30,60):
            with tempfile.TemporaryDirectory() as root:
                cfg=dict(language='en',fps=fps,seconds=180,music=False,effects=False)
                with patch.object(film.subprocess,'check_output',return_value=pcm.tobytes()), \
                     patch.object(film,'align_english',return_value=np.array([0.,1.,2.])):
                    starts,cuts=film.soundtrack(Path(root),None,cfg,'one two\nthree',[{},{}])
                self.assertAlmostEqual(cuts[1],2.15)
                self.assertGreaterEqual(cfg['seconds'],3.55)
                self.assertLess(cfg['seconds'],3.55+1/fps)
                with wave.open(root+'/mix.wav') as audio:
                    data=np.frombuffer(audio.readframes(audio.getnframes()),'<i2')
                begin=int(.15*hz)
                np.testing.assert_allclose(data[begin:begin+len(pcm)],pcm.astype(float)*.78*32767/15000,atol=2)

    def test_cues_in_order(self):
        for style in ('blueprint','wave'):
            c,p=showcase.order(style,0)
            words=p['script'].split()
            director=story.Director(style,words,range(len(words)),len(words))
            self.assertTrue(np.all(np.diff(director.times)>0))
            self.assertGreaterEqual(len(director.shots),40)
            self.assertEqual(production.scene_count(c['settings']),36)
