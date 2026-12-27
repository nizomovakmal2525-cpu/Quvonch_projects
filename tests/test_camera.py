import unittest
from types import SimpleNamespace

from animation.camera import Camera


class CameraTest(unittest.TestCase):
    def make(self, mode='auto', style='op11', cue=50):
        clock=SimpleNamespace(boundaries=[0,100,200,300,400,500],fps=30,report={},
                              focus=list(range(5)),frames=[cue,145,240,330,460])
        rows=[dict(camera=k) for k in ('push','push','pan','tilt','follow')]
        rows[-1]['subject']='boat'
        return Camera(clock,dict(cameraMode=mode),rows,[style]*5)

    def test_coverage_and_sequence(self):
        for mode in ['auto','gentle','cinema']:
            cam=self.make(mode)
            self.assertEqual([r['move'] for r in cam.shots],['push','pull','pan','tilt','track'])
            for k in range(500):
                lens=cam.at(k)
                self.assertGreaterEqual((lens['z']-1)/2+1e-8,max(abs(lens['x']),abs(lens['y'])))
                if k%100:
                    for axis in ('x','y','z'):
                        self.assertLess(abs(lens[axis]-cam.at(k-1)[axis]),.008)

    def test_cue_and_intensity(self):
        self.assertGreater(self.make(cue=25).at(40)['z'],self.make(cue=70).at(40)['z'])
        self.assertGreater(self.make('cinema').at(99)['z'],self.make('gentle').at(99)['z'])
        self.assertLess(self.make(style='classic').at(99)['z'],1.04)

    def test_original_and_locked(self):
        self.assertIsNone(self.make('native').at(21))
        for key in ('op08','op09'):
            self.assertIsNone(self.make(style=key).at(23))
