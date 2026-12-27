"""Synthetic arrays exercise known defects without ordering any extra videos."""
import unittest
import numpy as np
from animation.frame_quality import inspect


class FrameQC(unittest.TestCase):
    @staticmethod
    def picture(i):
        y,x=np.indices((96,54))
        return np.repeat((((x+i)%54)*3+40).astype('uint8')[:,:,None],3,axis=2)

    def test_gaps(self):
        for count in (8,12):
            with self.assertRaises(ValueError):
                inspect((self.picture(i) for i in range(count)),10,30,[0,10],{})

    def test_diagnostic_frames(self):
        def feed():
            for i in range(150):
                if i==8:
                    yield np.zeros((96,54,3),dtype='uint8')
                elif i==14:
                    yield np.full((96,54,3),255,dtype='uint8')
                elif i==21:
                    yield self.picture(i)+55
                elif 42<=i<118:
                    a=self.picture(42)
                    a[68,:,:]=i
                    yield a
                else:
                    yield self.picture(i)
        q=inspect(feed(),150,30,[0,35,150],{})
        self.assertTrue(q['held'])
        self.assertEqual({x['kind']:x['start'] for x in q['issues']},
                         {'black':8,'white':14,'flash':21,'freeze':42})
        self.assertEqual([r['alerts'] for r in q['shots']],[3,1])

    def test_captions_and_gaps(self):
        def feed():
            for i in range(90):
                a=self.picture(i)
                if i<25:
                    a[66:70,20:30]=[255,220,50]
                yield a
        q=inspect(feed(),90,30,[0,90],dict(groups=[[0,1,25],[1,2,80]],frames=[5,40]))
        self.assertEqual((q['colored'],q['captionFrames']),(20,60))
        self.assertEqual(q['issues'],[dict(kind='caption',start=40,end=80,hold=True)])

    def test_short_hold_resets_at_cut(self):
        q=inspect((self.picture(0) for i in range(40)),40,30,[0,20,40],{})
        self.assertEqual(q['issues'],[])
        self.assertFalse(q['held'])
