import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch,MagicMock
import sys

sys.path.extend(['animation','youtube','.'])
import scene_editor as editor
from animation import frame_quality
from animation.scene_patch import Patch


class Revisions(unittest.TestCase):
    def setUp(self):
        self.store=MagicMock()
        self.store.read.return_value=b'video'
        self.digest=hashlib.sha256(b'video').hexdigest()
        self.row=dict(id='uid',digest='old',bytes=1,quality=dict(held=False,shots=[{}],issues=[]),
                      wordSync={},created=1)
        self.version=dict(base='old',media='v2',digest=self.digest,bytes=5,
                          quality=dict(held=False),wordSync={},created=2)
        self.job=dict(id='uid',editor=dict(candidate=self.version),status='ready',version='a',changed=0)
        self.state=dict(rows=[self.row],jobs={'uid':self.job})
        self.cmd=dict(action='scene-apply',base='old',target='v2',confirm=True,id='uid',version='b',changed=1)

    def test_confirm_restore_replay(self):
        with patch.object(editor.previews,'render',return_value=b'preview'):
            editor.run(self.store,self.state,{'uid':self.cmd})
        self.assertEqual(self.row['media'],'v2')
        self.assertEqual(len(self.job['editor']['history']),2)
        self.assertEqual(self.store.write.call_count,2)
        editor.run(self.store,self.state,{'uid':self.cmd})
        self.assertEqual(self.store.save.call_count,1)
        self.store.read.return_value=b'original'
        self.job['editor']['history'][0]['digest']=hashlib.sha256(b'original').hexdigest()
        editor.process(self.store,self.state,dict(self.cmd,action='scene-restore',base=self.digest,target='uid'))
        self.assertEqual(self.row['media'],'uid')
        self.assertEqual(self.row['bytes'],1)

    def test_confirmation_and_source_required(self):
        for change in [dict(confirm=False),dict(base='other'),dict(target='other')]:
            with self.assertRaises((ValueError,StopIteration)):
                editor.process(self.store,self.state,dict(self.cmd,**change))
        self.row['eligible']=True
        self.version['quality']['held']=True
        with self.assertRaises(ValueError):
            editor.process(self.store,self.state,self.cmd)
        self.store.write.assert_not_called()

    def test_two_attempts_never_apply(self):
        self.row['digest']=self.digest
        qc=dict(held=True,shots=[dict(alerts=1)],issues=[dict(kind='freeze')],total=1)
        out=MagicMock()
        out.read_bytes.return_value=b'new'
        with patch.object(editor,'render',return_value=(out,{},dict(quality=qc))) as render, \
                patch.object(editor.film,'verify',return_value=out):
            version=editor.draft(self.store,self.job,self.row,0,'')
        self.assertEqual(render.call_count,2)
        self.assertTrue(version['review'])
        self.assertEqual(self.row['digest'],self.digest)

    def test_only_selected_frames_and_same_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            src=folder/'source.mp4'
            dst=folder/'new.mp4'
            ff=['ffmpeg','-v','error','-y']
            subprocess.run(ff+['-f','lavfi','-i','color=blue:s=96x96:r=24:d=3','-f','lavfi',
                '-i','sine=duration=3','-c:v','libx264','-c:a','aac',str(src)],check=True)
            cmd=ff+['-f','lavfi','-i','color=red:s=96x96:r=24:d=1','-i','unused',
                '-c:v','libx264','-c:a','aac',str(dst)]
            clock=MagicMock(report={},boundaries=[0,24,48,72],frames=[0,24,48])
            for i in range(3):
                part=Patch(dict(boundaries=clock.boundaries,frames=clock.frames),i,'push',1)
                expected=part.frames(clock,MagicMock(shots=[]))
                subprocess.run(part.compose(cmd,folder,{},clock),check=True)
                frames=list(frame_quality.frames(dst,32,32))
                self.assertEqual(len(frames),72)
                self.assertEqual([n for n,f in enumerate(frames) if f[0,0,0]>120],list(expected))
                def audio(path):
                    return subprocess.check_output(ff+['-i',str(path),'-vn','-c:a','copy','-f','adts','-'])
                self.assertEqual(audio(src),audio(dst))
