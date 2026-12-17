import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from vibi import Vibi


@patch.dict(os.environ, {'VIBI_API_KEY':'mock-only'})
class VibiTests(unittest.TestCase):
    @patch('vibi.requests.request')
    def test_render_and_reuse(self, request):
        from make import render
        wav = subprocess.check_output(['ffmpeg','-v','error','-f','lavfi','-i',
                                      'sine=duration=0.5','-f','wav','-'])
        request.side_effect = [
            Mock(status_code=200,json=lambda: {'id':'123'}),
            Mock(status_code=200,json=lambda: {'status':'completed',
                 'result':{'audio_url':'https://cdn.example.org/audio'}}),
            Mock(status_code=200,content=wav,headers={})]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            script = path/'sample.json'
            script.write_text('{"voice":"uz","rate":170,"scenes":[["city","TEST","Salom"]]}')
            client = Vibi(path/'cache')
            with patch('vibi.Vibi', return_value=client):
                render(script,path/'test.mp4',vibi=True)
            self.assertTrue((path/'test.mp4').stat().st_size)
            self.assertEqual(client.speak('Salom').read_bytes(), wav)
        self.assertEqual(request.call_count,3)
        self.assertEqual(request.call_args_list[0].kwargs['headers'], {'xi-api-key':'mock-only'})
        self.assertEqual(request.call_args.kwargs['headers'], {})

    @patch('vibi.requests.request')
    def test_no_resubmit_on_uncertain_response(self, request):
        request.return_value = Mock(status_code=503)
        with tempfile.TemporaryDirectory() as tmp:
            client = Vibi(Path(tmp))
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    client.speak('Salom')
        self.assertEqual(request.call_count,1)
