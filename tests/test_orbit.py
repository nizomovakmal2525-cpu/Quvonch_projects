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
            store.request.return_value=base64.b64encode(agent.seal('uid',b'video'))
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
