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
