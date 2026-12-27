import unittest
from types import SimpleNamespace
import numpy as np
from animation import sound_design as sd


class SoundTests(unittest.TestCase):
    def test_sources(self):
        for kind in sd.KINDS:
            with self.subTest(kind=kind):
                a=sd.foley(kind,22050,32)
                self.assertTrue(np.isfinite(a).all())
                self.assertEqual(a[0],0)
                self.assertAlmostEqual(np.abs(a).max(),0 if kind=='quiet' else 1)
                np.testing.assert_array_equal(a,sd.foley(kind,22050,32))

    def test_reference_and_manual(self):
        args=({},['river','rain'],'rain')
        self.assertEqual(sd.choose({},*args),'rain')
        self.assertEqual(sd.choose({'sound':'quiet'},*args),'quiet')
        self.assertEqual(sd.choose({'sound':'bird'},*args),'bird')

    def test_stereo_timing_and_headroom(self):
        hz=22050
        voice=np.zeros(hz*3)
        voice[:hz//2]=.8
        clock=SimpleNamespace(edges=[0,1,2],focus=[0,1],frames=[15,63],fps=30,boundaries=[0,60,90])
        out,report=sd.mix(voice,voice*0,hz,['bird','paper'],clock,[{},{}],[],'cinema')
        self.assertEqual([e['frame'] for e in report['events']],[15,63])
        self.assertEqual(out.shape,(3*hz,2))
        self.assertLessEqual(abs(out).max(),.801)
        np.testing.assert_array_equal(out[:hz//2,0],out[:hz//2,1])
        self.assertGreater(np.std(out[:,0]-out[:,1]),.0001)
        self.assertGreater(np.std(out[hz//2:hz]),.001)

    def test_speech_duck_and_release(self):
        hz=22050
        x=np.zeros(3*hz)
        x[hz:2*hz]=.12
        envelope=sd.duck(x,hz)
        self.assertLess(envelope[0],.01)
        self.assertGreater(envelope[hz-150],.5)
        self.assertAlmostEqual(envelope[hz+300],1)
        self.assertGreater(envelope[2*hz+200],envelope[-1])
