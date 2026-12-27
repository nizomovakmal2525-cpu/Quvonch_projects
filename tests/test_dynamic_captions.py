import tempfile
import unittest
from pathlib import Path

from animation import dynamic_captions as captions
from animation.word_sync import Clock


class TestCaptions(unittest.TestCase):
    def test_groups_are_shot_aware_and_frame_accurate(self):
        words=['See','this,','now','a','very','long'*10,'{\\pos(1,1)}']
        for fps in (24,30,60):
            settings=dict(fps=fps,subtitles=True,captionStyle='mint')
            clock=Clock(words,[.1,.3,.5,.8,1.2,2.3,2.7],[0,.8,4],[0,3,7],
                        [dict(label='See'),dict(label='long')],settings)
            with tempfile.TemporaryDirectory() as d:
                cmd=['ffmpeg','out.mp4']
                captions.attach(cmd,Path(d),settings,words,clock,1080,1920)
                text=(Path(d)/'words.ass').read_text()
            self.assertNotIn(r'\pos(1,1)',text)
            groups=clock.report['groups']
            self.assertEqual([a for a,b,end in groups],[0,2,3,5,6])
            self.assertEqual(text.count('Dialogue:'),len(words))
            for f in clock.frames:
                self.assertIn('Dialogue: 0,'+captions.stamp(f,fps)+',',text)
            self.assertLess(groups[2][2],clock.frames[5])

    def test_no_switch_on_frame_boundary(self):
        for fps in (24,30,60):
            for frame in range(1,180*fps+1):
                h,m,s=captions.stamp(frame,fps).split(':')
                cs=int(h)*360000+int(m)*6000+round(float(s)*100)
                self.assertLess((frame-1)*100,cs*fps)
                self.assertLess(cs*fps,frame*100)

    def test_original_and_disabled(self):
        for s in [dict(subtitles=False),dict(subtitles=True,captionStyle='native')]:
            cmd=['ffmpeg','out.mp4']
            captions.attach(cmd,None,s,None,None,1280,720)
            self.assertEqual(cmd,['ffmpeg','out.mp4'])
