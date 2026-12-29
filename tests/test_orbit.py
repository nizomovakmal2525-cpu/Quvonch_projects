import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization as ser
from cryptography.exceptions import InvalidTag

sys.path.extend(['renderlab','animation','youtube','.'])
import agent,render,orbit


class Orbit(unittest.TestCase):
    def test_ranges(self):
        shots=json.loads(Path('renderlab/shots.json').read_text())
        self.assertEqual([k for shot in shots for k in range(shot['start'],shot['end'])],list(range(720)))
        self.assertEqual([shot['g'] for shot in shots],orbit.G)
        self.assertTrue(all(0<shot['launch']<(shot['end']-shot['start'])/24 for shot in shots))

    def test_vram(self):
        for free,width in [(1450,720),(4400,1080)]:
            with patch.object(render,'stats',return_value=dict(free=free)):
                self.assertEqual(render.settings(True,'mint')['width'],width)
        with patch.object(render,'stats',return_value=None):
            with self.assertRaises(ValueError):
                render.settings(True,'rose')
        self.assertFalse(render.settings(False,'rose')['gpu'])

    def test_authenticated_import(self):
        key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        worker=dict(pk=base64.b64encode(key.private_bytes(ser.Encoding.DER,ser.PrivateFormat.PKCS8,ser.NoEncryption())))
        store=MagicMock()
        with patch.object(agent.serialization,'load_pem_public_key',return_value=key.public_key()):
            store.request.return_value=agent.seal('uid',b'video')
        self.assertEqual(orbit.read_upload(store,worker,'uid'),b'video')
        with self.assertRaises(InvalidTag):orbit.read_upload(store,worker,'other')

    def test_controls(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(agent,'ROOT',Path(tmp)),patch.object(agent,'jobs',[]),patch.object(agent,'stats',return_value=None):
            with self.assertRaises(ValueError):agent.command(dict(action='add',mode='shell',color='amber'))
            with self.assertRaises(ValueError):agent.command(dict(action='add',mode='gpu',color='../file'))
            data=agent.command(dict(action='add',mode='gpu',color='amber'))
            uid=data['items'][0]['id']
            root=Path(tmp)/uid
            root.mkdir()
            agent.update(agent.jobs[0],'rendering')
            agent.jobs[0]['started']=0
            for action in ['pause','resume','stop']:
                agent.command(dict(action=action,id=uid))
                self.assertEqual((root/'pause').exists(),action=='pause')
            self.assertTrue((root/'stop').exists())

    def test_local_public_key_matches(self):
        self.assertEqual(Path('renderlab/media.pem').read_bytes(),Path('youtube/media.pem').read_bytes())

    def test_turbo_selection(self):
        self.assertEqual(len(set(render.FRAMES)),30)
        for shot in json.loads(Path('renderlab/shots.json').read_text()):
            self.assertEqual(sum(shot['start']<=k<shot['end'] for k in render.FRAMES),5)
        rows=dict(legacy=dict(seconds=80,exact=True),cached=dict(seconds=69,exact=True),
                  batch=dict(seconds=58,minimum=.999055,mean=.99977),
                  adaptive=dict(error=True),eevee=dict(seconds=10,minimum=.998,mean=.9999))
        self.assertEqual(render.choose(rows,'turbo'),'batch')
        self.assertEqual(render.choose(rows,'balanced'),'cached')
        self.assertEqual(render.choose(rows,'ultra'),'legacy')
        rows['batch']['mean']=.9994
        rows['cached']['seconds']=79
        self.assertEqual(render.choose(rows,'turbo'),'legacy')

    def test_benchmark_never_publishes(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(agent,'ROOT',Path(tmp)),patch.object(agent,'jobs',[]),\
             patch.object(agent,'stats',return_value=dict(free=5000)),patch.object(agent,'blender',return_value='b'),\
             patch.object(agent,'settings',return_value=dict(width=1080)),patch.object(agent,'benchmark',return_value={'ok':True}),\
             patch.object(agent,'upload') as upload,patch.object(agent,'dispatch') as dispatch,\
             patch.object(agent.time,'sleep',side_effect=[None,StopIteration]):
            for args in [dict(action='benchmark',mode='cloud'),dict(action='add',profile='other',mode='gpu')]:
                with self.assertRaises(ValueError):agent.command(dict(args,color='mint'))
            agent.command(dict(action='benchmark',mode='gpu',color='mint'))
            with self.assertRaises(StopIteration):agent.work()
            row=agent.command(dict(action='status'))['items'][0]
            self.assertEqual((row['status'],row['frames']),('tested',30))
            upload.assert_not_called()
            dispatch.assert_not_called()

    def test_pro_timing_and_switch(self):
        import pro
        guard=pro.Guard()
        for n in range(30):
            self.assertEqual(guard.slow(1.2,1),n==29)
        guard=pro.Guard()
        self.assertFalse(any(guard.slow(t,1) for t in [4]+[1]*50))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            plan=dict(engine='cached',codec='nvenc')
            def draw(root,cfg,control):
                if cfg['engine']=='cached':
                    (root/'switch').write_text('104')
                    (root/'0000.jpg').write_bytes(b'original')
                else:self.assertEqual((root/'0000.jpg').read_bytes(),b'original')
            with patch.object(render,'run_blender',side_effect=draw) as run:
                render.guarded_render(folder,plan,lambda row:None)
                self.assertEqual(run.call_count,2)
                self.assertEqual((plan['engine'],plan['codec'],plan['switch']),('legacy','x264',104))

    def test_pro_quality_and_cache(self):
        import hashlib
        rows=dict(legacy=dict(exact=True,seconds=12),batch=dict(exact=False,minimum=1,mean=1,seconds=4))
        self.assertEqual(render.choose(rows,'pro'),'legacy')
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'reuse').mkdir()
            (root/'reuse/0068.jpg').write_bytes(b'original')
            (root/'reuse/0069.jpg').write_bytes(b'changed')
            digest=hashlib.sha256(b'original').hexdigest()
            (root/'reuse.json').write_text(json.dumps(dict(signature='ok',hashes={'68':digest,'69':digest})))
            self.assertEqual(render.reuse_frames(root,root,'wrong'),0)
            self.assertEqual(render.reuse_frames(root,root,'ok'),1)
            self.assertFalse((root/'0069.jpg').exists())

    def test_pro_report_and_telegram(self):
        import autopilot,pro,os
        with patch.object(pro.subprocess,'check_output',return_value='66, 1820, N/A, 78, 910'):
            self.assertEqual(pro.sample(),dict(temp=66,mhz=1820,load=78,memory=910))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            plan=dict(engine='legacy',codec='x264',profile='pro',switch=104,shots=render.settings(False,'mint')['shots'])
            (folder/'frames.csv').write_text('0,1.50,cached\n')
            (folder/'gpu.jsonl').write_text('{"temp":66}\n{"temp":72}\n')
            data=pro.summary(folder,plan,426.75,4)
            self.assertEqual(data['peaks']['temp'],72)
            self.assertEqual(data['shots'][0],1.5)
            video=folder/'orbit.mp4'
            video.write_bytes(b'video')
            with patch.object(agent,'seal',return_value=b'abc') as seal,patch.object(agent,'gh'):
                agent.upload('uid',video,data)
                self.assertEqual(orbit.unpack(seal.call_args.args[1]),(data,b'video'))
            self.assertEqual(orbit.unpack(b'old'),(None,b'old'))
            with self.assertRaises(ValueError):orbit.unpack(b'QVP2')
            state=dict(jobs={'id':dict(renderMessage=orbit.render_message(data))})
            with patch.dict(os.environ,TELEGRAM_CHAT_ID='1',TELEGRAM_BOT_TOKEN='test'),patch('requests.post') as post:
                post.return_value.json.return_value={'ok':True}
                autopilot.send_render(state,'id')
                autopilot.send_render(state,'id')
                post.assert_called_once()
                self.assertIn('104',post.call_args.kwargs['json']['text'])

    def test_auto_pro_pipeline(self):
        from contextlib import nullcontext
        for case in ('new','resume','cancel'):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as tmp,patch.object(agent,'ROOT',Path(tmp)),\
                 patch.object(agent,'jobs',[]),patch.object(agent,'stats',return_value=dict(free=5000)),\
                 patch.object(agent,'blender',return_value='b'),patch.object(agent,'settings',return_value=dict(width=1080)),\
                 patch.object(agent,'benchmark') as bench,patch.object(agent,'render') as draw,\
                 patch.object(agent.pro,'Monitor',return_value=nullcontext()),patch.object(agent,'upload') as upload,\
                 patch.object(agent,'dispatch') as dispatch,patch.object(agent,'wait_for_import'),\
                 patch.object(agent.time,'sleep',side_effect=[None,StopIteration]):
                state=agent.command(dict(action='add',mode='gpu',color='mint',profile='pro'))
                self.assertTrue(state['autoTest'])
                uid=state['items'][0]['id']
                root=Path(tmp)/uid
                root.mkdir()
                if case=='resume':(root/'plan.json').write_text('{}')
                result=dict(engine='cached',codec='x264',automatic=True)
                def measure(folder,cfg,progress,automatic):
                    self.assertTrue(automatic)
                    progress('legacy',folder/'sub')
                    item=agent.command(dict(action='status'))['items'][0]
                    self.assertTrue(item['testing'])
                    if case=='cancel':agent.command(dict(action='stop',id=uid))
                    return result
                def produce(folder,gpu,color,profile,report,bank,*args):
                    self.assertEqual(report,result if case=='new' else None)
                    self.assertEqual(bank,root if case=='new' else None)
                    (folder/'report.json').write_text('{}')
                    (folder/'plan.json').write_text('{}')
                    return folder/'orbit.mp4'
                bench.side_effect=measure
                draw.side_effect=produce
                with self.assertRaises(StopIteration):agent.work()
                self.assertEqual(bench.call_count,int(case!='resume'))
                self.assertEqual(agent.jobs[0]['status'],'stopped' if case=='cancel' else 'sent')
                for call in (draw,upload,dispatch):
                    self.assertEqual(call.call_count,int(case!='cancel'))

    def test_resume_existing_mp4(self):
        import subprocess
        for exists in (False,True):
            with self.subTest(exists=exists),tempfile.TemporaryDirectory() as tmp,patch.object(agent,'ROOT',Path(tmp)),\
                 patch.object(agent,'jobs',[]),patch.object(agent,'stats',return_value=None),patch.object(agent,'blender',return_value=None),\
                 patch.object(agent,'render') as draw,patch.object(agent,'benchmark') as bench,patch.object(agent,'gh') as gh,\
                 patch.object(agent,'dispatch') as dispatch,patch.object(agent,'wait_for_import'),\
                 patch.object(agent.time,'sleep',side_effect=[None,StopIteration]):
                row=agent.command(dict(action='add',mode='gpu',profile='pro',color='mint'))['items'][0]
                uid=row['id']
                root=Path(tmp)/uid
                root.mkdir()
                (root/'orbit.mp4').write_bytes(b'done')
                agent.jobs[0].update(status='error',summary=dict(seconds=667.7),local=True)
                gh.side_effect=[b'1500'] if exists else [subprocess.CalledProcessError(1,'gh',stderr=b'HTTP 404'),b'ok']
                agent.command(dict(action='resume',id=uid))
                with self.assertRaises(StopIteration):agent.work()
                self.assertEqual(agent.jobs[0]['status'],'sent')
                self.assertEqual(gh.call_count,1 if exists else 2)
                draw.assert_not_called()
                bench.assert_not_called()
                dispatch.assert_called_once_with(uid,'orbit-import','mint')

    def test_timeout_after_commit(self):
        import subprocess
        job=dict(id='unused')
        with patch.object(agent,'save'),patch.object(agent,'upload',side_effect=subprocess.TimeoutExpired('gh',1)) as send,\
             patch.object(agent,'staged',return_value=True),patch.object(agent.time,'sleep'):
            agent.transfer(job,None)
            self.assertTrue(job['uploaded'])
            send.assert_called_once()

    def test_rtx_trial_needs_speed_and_all_frames(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            for i in range(30):(path/f'{i:04}.jpg').write_bytes(b'test')
            for duration,minimum,expected in [(1,.99,True),(1,.98,False),(3,.99,False)]:
                with patch.object(render,'encode'),patch.object(render,'metric',side_effect=[[minimum]+[1]*29,[.99]*30]),\
                     patch.object(render.time,'perf_counter',side_effect=[0,duration,5,7]):
                    self.assertEqual(render.codec_trial(path),expected)

    def test_rtx_queue_and_report(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(agent,'ROOT',Path(tmp)),patch.object(agent,'jobs',[]),patch.object(agent,'stats',return_value=None):
            with self.assertRaises(ValueError):agent.command(dict(action='add',mode='cloud',profile='rtx',color='mint'))
            result=agent.command(dict(action='add',mode='gpu',profile='rtx',color='mint'))
            self.assertTrue(result['ultraRTX'])
            self.assertEqual(result['items'][0]['profile'],'rtx')
            plan=dict(engine='sequence',codec='nvenc',profile='rtx',parallel=True,trial='passed',
                      shots=render.settings(False,'mint')['shots'])
            data=render.pro.summary(Path(tmp),plan,410,3.45)
            payload=json.dumps(data).encode()
            report,raw=orbit.unpack(b'QVP2'+len(payload).to_bytes(4,'big')+payload+b'mp4')
            self.assertEqual(raw,b'mp4')
            self.assertIn('Parallel MP4',orbit.render_message(report))

    def test_rtx_incomplete_stream_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(render,'settings',return_value=dict(width=1080,shots=[])),\
             patch.object(render,'Pipeline') as pipeline,patch.object(render,'guarded_render') as draw,patch.object(render,'encode') as encode:
            folder=Path(tmp)
            for i in range(720):(folder/f'{i:04}.jpg').touch()
            pipeline.return_value.finish.return_value=False
            pipeline.return_value.trial='unavailable'
            encode.return_value=folder/'x264.mp4'
            encode.return_value.write_bytes(b'fallback')
            video=render.render(folder,True,'mint','rtx')
            self.assertEqual(draw.call_args.args[1]['engine'],'sequence')
            self.assertEqual(video.read_bytes(),b'fallback')
            encode.assert_called_once_with(folder,720,'x264')
            self.assertFalse(json.loads((folder/'report.json').read_text())['parallel'])
