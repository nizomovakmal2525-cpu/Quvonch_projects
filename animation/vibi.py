"""Vibi ElevenLabs client. Keep task IDs to resume paid work after interruption."""
import hashlib
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://api.vibi.pro'


class Vibi:
    def __init__(self, cache=ROOT/'.vibi-cache'):
        load_dotenv(ROOT/'.env', interpolate=False)
        self.key = os.getenv('VIBI_API_KEY', '').strip()
        if not self.key:
            raise SystemExit('VIBI_API_KEY sozlanmagan. Kalitni Secrets yoki mahalliy .env orqali kiriting.')
        self.voice = os.getenv('VIBI_VOICE_ID', '21m00Tcm4TlvDq8ikWAM')
        self.model = os.getenv('VIBI_MODEL_ID', 'eleven_v3')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', self.voice):
            raise ValueError('VIBI_VOICE_ID noto‘g‘ri')
        self.cache = cache

    def request(self, url, body=None, audio=False):
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Vibi audio manzili xavfsiz emas.')
        headers = {'xi-api-key': self.key} if parsed.netloc == 'api.vibi.pro' else {}
        try:
            response = requests.request('GET' if body is None else 'POST', url, json=body,
                                        headers=headers, timeout=60, allow_redirects=False)
            if not 200 <= response.status_code < 300:
                if body and os.getenv('GITHUB_ACTIONS'):
                    for label in ('voice','language','uzbek','model','invalid','minimum','credit',
                                  'balance','insufficient','required','support','length','permission',
                                  'provider','plan','subscription','short','character','disabled','limit'):
                        if label in response.text.lower():
                            print('::notice::Request error category '+label)
                raise RuntimeError(f'Vibi HTTP {response.status_code}')
            if audio:
                if not response.content or 'json' in response.headers.get('Content-Type',''):
                    raise RuntimeError('Vibi audio olinmadi.')
                return response.content
            return response.json()
        except requests.RequestException:
            raise RuntimeError('Vibi bilan aloqa uzildi. Qayta yuborishdan oldin tarixni tekshiring.') from None

    def speak(self, text, language='uz'):
        body = dict(provider='elevenlabs', model_id=self.model, text=text, language_code=language)
        digest = hashlib.sha256(json.dumps([self.voice, body],sort_keys=True).encode()).hexdigest()
        self.cache.mkdir(mode=0o700, exist_ok=True)
        audio = self.cache/(digest+'.audio')
        job = self.cache/(digest+'.id')
        if audio.exists():
            return audio
        if not job.exists():
            with job.open('x') as handle:
                result = self.request(BASE+'/v1/text-to-speech/'+self.voice, body)
                handle.write(str(result.get('id') or ''))
        task = job.read_text().strip()
        if not re.fullmatch(r'[A-Za-z0-9_-]+', task):
            raise RuntimeError('So‘rov holati noma’lum. Vibi tarixini tekshiring: '+job.name)
        for _ in range(90):
            info = self.request(BASE+'/v1/history/'+task)
            if info['status'] in ('completed','done'):
                data = self.request(info['result']['audio_url'], audio=True)
                tmp = audio.with_suffix('.part')
                tmp.write_bytes(data)
                tmp.replace(audio)
                return audio
            if info['status'] in ('failed','error','cancelled'):
                raise RuntimeError('Vibi vazifasi bajarilmadi. Tarixni tekshiring: '+job.name)
            time.sleep(2)
        raise TimeoutError('Vibi hali tayyor emas. Shu buyruqni takrorlab davom eting.')


if __name__ == '__main__':
    client = Vibi()
    client.request(BASE+'/v1/auth/me')
    print('Vibi API ulanishi tasdiqlandi.')
