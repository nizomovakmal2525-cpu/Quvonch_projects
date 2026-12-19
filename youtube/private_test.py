"""Manual private trial. Accept only the chosen encrypted file. No upload retry."""
import base64, hashlib, json, os, time, urllib.request, urllib.parse, urllib.error
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from nacl.public import PrivateKey, PublicKey, SealedBox

DIGEST = '38a8345ea89291e798f0ded3f242debdc9dd80640732f9255579d257759977a3'
VAULT = Path('docs/vault')


def recipient(refresh, revision):
    return PrivateKey(HKDF(algorithm=hashes.SHA256(), length=32,
        salt=bytes.fromhex(revision), info=b'Quvonch private trial media transport v1'
        ).derive(refresh.encode()))


def media(job):
    src = job['src'].encode()
    blob = (VAULT / (hashlib.sha256(src).hexdigest()+'.bin')).read_bytes()
    data = AESGCM(base64.b64decode(job['key'])).decrypt(blob[384:396],blob[396:],src)
    if hashlib.sha256(data).hexdigest()!=DIGEST or time.time() > job['expires']:
        raise ValueError()
    return data


def refresh(auth):
    token = urllib.parse.urlencode(dict(client_id=auth['client_id'],
        client_secret=auth['client_secret'],refresh_token=auth['refresh_token'],
        grant_type='refresh_token')).encode()
    with urllib.request.urlopen('https://oauth2.googleapis.com/token', token, timeout=30) as r:
        response = json.load(r)
    if 'https://www.googleapis.com/auth/youtube.upload' not in response['scope'].split():
        raise ValueError()
    return response['access_token']


def submit(token, job, video, publish_at=None):
    snippet = {k:job[k] for k in ('title','description','tags')}
    snippet.update(categoryId='27', defaultLanguage='en', defaultAudioLanguage='en')
    metadata = {'snippet':snippet, 'status':{'privacyStatus':'private'}}
    if publish_at:
        snippet.update(defaultLanguage=job['language'],defaultAudioLanguage=job['language'])
        metadata['status']['publishAt']=publish_at
    boundary = os.urandom(24).hex()
    marker = b'--'+boundary.encode()
    body = (marker+b'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'+
            json.dumps(metadata).encode()+b'\r\n'+marker+
            b'\r\nContent-Type: video/mp4\r\n\r\n'+video+b'\r\n'+marker+b'--\r\n')
    req = urllib.request.Request(
        'https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status&uploadType=multipart&notifySubscribers=false',
        body, {'Authorization':'Bearer '+token,
               'Content-Type':'multipart/related; boundary='+boundary})

    with urllib.request.urlopen(req,timeout=150) as r:
        result = json.load(r)
    return {k:result.get(k) for k in ('id','status','snippet')}


def main():
    auth = json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    key = recipient(auth['refresh_token'], os.environ['GITHUB_SHA'])
    packet = os.environ.pop('PACKET','')
    if not packet:
        print('::notice::Transport '+bytes(key.public_key).hex())
        return
    job = json.loads(SealedBox(key).decrypt(base64.b64decode(packet)))
    reply = SealedBox(PublicKey(bytes.fromhex(job['reply'])))
    result = submit(refresh(auth),job,media(job))
    receipt = base64.b64encode(reply.encrypt(json.dumps(result).encode())).decode()
    print('::notice::Receipt '+receipt,flush=True)
    if not result['id'] or result['status']['privacyStatus']!='private':
        raise ValueError()
    print('::notice::YouTube confirmed private visibility')


if __name__ == '__main__':
    try:
        main()
    except urllib.error.HTTPError as e:
        print('::error::Google returned HTTP %d' % e.code)
        raise SystemExit(1)
    except Exception as e:
        print('::error::Stopped (%s). Check receipt before any retry.' % type(e).__name__)
        raise SystemExit(1)
