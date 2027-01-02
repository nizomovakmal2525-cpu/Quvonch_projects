import base64,datetime,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'renderlab'))
import bridge as b

class Session(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.j=[]
        self.save=Mock()
        self.s=b.Bridge()
        self.s.toggle(True,True)
        self.t=time.time()
        self.r=dict(actor=dict(id=b.OWNER),triggering_actor=dict(id=b.OWNER),
                    run_number=1,event='workflow_dispatch',head_branch='main',
                    path='.github/workflows/'+b.FLOW,run_attempt=1,status='completed',conclusion='success',
                    created_at=datetime.datetime.fromtimestamp(self.t,datetime.timezone.utc).isoformat())
        b.web.KEY=bytes(32)

    def dispatch(self,cmd,**kwargs):
        run=dict(self.r,display_title='QV1/'+self.s.session+'/'+cmd)
        run.update(kwargs)
        self.s.apply(run,self.root,self.j,self.save,self.t)

    def test_reject(self):
        for args in [dict(actor=dict(id=3)),dict(triggering_actor=None),dict(run_attempt=2),
                     dict(status='queued'),dict(event='push'),dict(head_branch='other'),
                     dict(conclusion='failure'),dict(created_at='2020-01-01T00:00:00Z'),
                     dict(display_title='QV1/0123456789abcdef/film/1/cycles')]:
            self.dispatch('film/1/cycles',**args)
        for c in ['film/6/cycles','film/1/blender','film/../../eevee','stage/1/cycles',
                  'engines/2/cycles','resume/1/cycles','tested/1/cycles','ping/1/cycles']:
            self.dispatch(c)
        self.s.toggle(False)
        self.dispatch('engines/1/cycles')
        self.assertEqual(self.j,[])
        self.save.assert_not_called()

    def test_order(self):
        self.dispatch('film/1/eevee')
        self.dispatch('film/2/cycles')
        self.assertEqual(len(self.j),1)
        j=self.j[0]
        d=b.web.directory(self.root,j)
        self.assertEqual(d.name,'Venus-EEVEE-v1')
        d.mkdir()
        (d/'original').write_text('retained')
        j['status']='rendering'
        self.dispatch('pause/'+j['id']+'/cycles',run_number=2)
        self.assertTrue((d/'web.pause').exists())
        self.dispatch('resume/'+j['id']+'/cycles',run_number=3)
        self.assertFalse((d/'web.pause').exists())
        self.assertEqual((d/'original').read_text(),'retained')
        self.dispatch('engines/1/cycles',run_number=4)
        self.assertEqual(self.j[-1]['total'],60)
        self.s.event(j,'sent')
        self.assertEqual(self.s.outbox.get_nowait(),(self.s.session,'sent','1','eevee'))
        self.s.toggle(False)
        self.s.event(j,'error')
        self.assertTrue(self.s.outbox.empty())
if __name__=='__main__':unittest.main()
