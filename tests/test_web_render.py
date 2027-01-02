import sys,base64,unittest,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'renderlab'))
import web_queue as q

class WebRenderTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.jobs=[]
        self.code=base64.b64encode(bytes(32)).decode()
    def add(self,kind,**params):
        q.enqueue(self.root,self.jobs,dict(action=kind,monitor=self.code,**params))
    def test_five(self):
        for _ in range(2):self.add('film',episodes=[1,2,3,4,5])
        self.assertEqual(len(self.jobs),5)
        self.assertEqual(q.directory(self.root,self.jobs[0]),self.root/'Venus-RTX-v1')
        self.add('compare')
        self.assertNotEqual(q.directory(self.root,self.jobs[0]),q.directory(self.root,self.jobs[-1]))
    def test_control(self):
        self.add('film',episodes=[2])
        j=self.jobs[0]
        d=q.directory(self.root,j)
        d.mkdir()
        (d/'frames').mkdir()
        frame=d/'frames/0000.jpg'
        frame.write_bytes(b'original')
        j['status']='rendering'
        q.control(self.root,j,'pause')
        self.assertTrue((d/'web.pause').exists())
        q.control(self.root,j,'resume')
        self.assertFalse((d/'web.pause').exists())
        self.assertEqual(frame.read_bytes(),b'original')
    def test_engines(self):
        self.add('film',episodes=[1])
        self.jobs[0].pop('engine',None)  # migrated queue
        self.add('film',episodes=[1],engine='eevee')
        self.add('film',episodes=[1],engine='cycles')
        self.add('engines')
        self.assertEqual(len(self.jobs),3)
        self.assertEqual([q.directory(self.root,j).name for j in self.jobs[:2]],['Venus-RTX-v1','Venus-EEVEE-v1'])
        self.assertEqual(self.jobs[2]['total'],60)
        self.assertNotIn(q.directory(self.root,self.jobs[2]),[q.directory(self.root,j) for j in self.jobs[:2]])
        with self.assertRaises(ValueError):self.add('film',episodes=[2],engine='bad')
    def test_bad(self):
        for n in [0,6,False,'foo']:
            with self.assertRaises(ValueError):self.add('film',episodes=[n])
        with self.assertRaises(ValueError):self.add('stage',title='No input')
        self.assertFalse(self.jobs)
if __name__=='__main__':unittest.main()
