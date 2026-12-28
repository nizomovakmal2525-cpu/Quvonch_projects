"""Encrypted, role-specific media outside the Pages deployment."""
import base64
import gzip
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def digest(data):
    return hashlib.sha256(data).digest()

def key(sync, guest=False):
    seed = digest(('youtube-panel:'+sync).encode()) if guest else sync.encode()
    return digest(b'film-v1:'+seed)

def crypt(sync, path, data, guest=False):
    iv = os.urandom(12)
    return iv+AESGCM(key(sync,guest)).encrypt(iv,data,path.encode())

def decrypt(sync,path,data,guest=False):
    return AESGCM(key(sync,guest)).decrypt(data[:12],data[12:],path.encode())

class Films:
    def __init__(self,sync):
        self.sync=sync
        self.base='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/contents/films-v2/'
        self.branch='youtube-state'
        self.shas={}

    def request(self,path,body=None,raw=False):
        headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'}
        if raw:
            headers['Accept']='application/vnd.github.raw+json'
        req=urllib.request.Request(self.base+path+('' if body else '?ref='+self.branch),
          headers=headers,method='PUT' if body else 'GET',data=json.dumps(body).encode() if body else None)
        with urllib.request.urlopen(req,timeout=100) as resp:
            return resp.read() if raw else json.load(resp)

    def read(self,path,missing=False):
        try:
            raw=self.request(path,raw=True)
        except urllib.error.HTTPError as e:
            if missing and e.code==404:
                return None
            raise
        return decrypt(self.sync,path,base64.b64decode(raw),path.startswith('view/'))

    def write(self,path,data):
        if path not in self.shas:
            try:
                self.shas[path]=self.request(path)['sha']
            except urllib.error.HTTPError as e:
                if e.code!=404:
                    raise
        raw=base64.b64encode(crypt(self.sync,path,data,path.startswith('view/')))
        body=dict(branch=self.branch,message='Update encrypted Studio media',content=base64.b64encode(raw).decode())
        if path in self.shas:
            body['sha']=self.shas[path]
        for attempt in range(3):
            try:
                result=self.request(path,body)
                self.shas[path]=result['content']['sha']
                return
            except urllib.error.HTTPError as exc:
                if attempt==2 or exc.code not in (409,429,500,502,503,504):
                    raise
                time.sleep(3*(attempt+1))
                # A timed-out upload might have actually committed. Never overwrite a newer revision.
                try:
                    latest=self.request(path)['sha']
                except urllib.error.HTTPError as missing:
                    if missing.code!=404 or 'sha' in body:
                        raise
                    continue
                if latest!=body.get('sha'):
                    if self.read(path)!=data:
                        raise
                    self.shas[path]=latest
                    return

    def load(self):
        raw=self.read('index.bin',True)
        return json.loads(gzip.decompress(raw)) if raw else dict(jobs={},rows=[])

    def save(self,state):
        def encode(data):
            return gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
        self.write('index.bin',encode(state))
        guest=dict(jobs={k:{f:v[f] for f in ('title','status','progress','created','stage','id') if f in v}
                         for k,v in state['jobs'].items()},
                   rows=[{k:v for k,v in row.items() if k not in ('cost','digest','publishMode','eligible','archive','renderStats')}
                         for row in state['rows']])
        if 'pilot' in state and 'history' in state['pilot']:
            from autopilot import public
            guest['pilot']=public(state['pilot'])
        for job in guest['jobs'].values():
            if job['status']=='error':
                job['stage']='Xato'
        self.write('view/index.bin',encode(guest))
