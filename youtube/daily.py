"""Schedule private uploads for public release at the owner’s selected time in Asia/Tashkent."""
import base64
import hashlib
import json
import os
import secrets
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from nacl.public import SealedBox
from private_test import recipient, refresh, submit

ZONE = ZoneInfo('Asia/Tashkent')
UTC = timezone.utc
VAULT = Path('docs/vault')
TRANSPORT = '427a459315135d6bc1202a35e88da0fcd8db72f6'
MANUAL = set([
    "02eb370fdd450d0209226dd07088d159fac426a42c6ba3ec20441dd0c5427b9c",
    "a10286e09af337611ab2c233cff373bd064bb7dac8726fa7818b079cb1c37c23",
    "bc89ff7a2d831658d964a3ad142a5c1b6ff0b5c94443c74d691654157e4b549e",
    "a4e9210699dcc9edf3f3df4649fe23d5eea431008b1b1f4555a88508b5322fa7"
])
LIMIT = 10
DEFAULT_TIME = '04:00'
decode = base64.b64decode


def notice(text):
    print('::notice::'+text, flush=True)


def ident(src):
    return hashlib.sha256(src.encode()).hexdigest()


def next_slot(now, release=DEFAULT_TIME):
    hour,minute = map(int,release.split(':'))
    start = now.astimezone(ZONE).replace(hour=hour, minute=minute, second=0, microsecond=0)
    if start-now < timedelta(minutes=10):
        start += timedelta(days=1)
    return start


def target(now, release=DEFAULT_TIME):
    start = next_slot(now,release)
    if start-now <= timedelta(hours=8):
        return start.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def day(stamp):
    return datetime.fromisoformat(stamp.replace('Z','+00:00')).astimezone(ZONE).date().isoformat()


def booked(state, publish):
    date = day(publish)
    return sum(day(at)==date for v in state.values() if (at:=v.get('counted_for') or v.get('publish')))


def credit_first_release(state):
    # The owner published the single trial manually for the Dec 20 Tashkent batch.
    for item in state.values():
        if item['status']=='trial':
            item.update(status='manual_public', counted_for='2026-12-19T23:00:00Z')
            return True
    return False


def choose(rows, state, checked, publish, seed=None, limit=LIMIT):
    used = {v['digest'] for v in state.values()}
    remaining = limit-booked(state,publish)
    pool = {}
    used.update(r['digest'] for r in rows if r['src'] in checked)
    for row in rows:
        if row.get('_rank',0) is not None and row['src'] not in state and row['digest'] not in used:
            pool[row['digest']] = row
    # A keyed shuffle makes the forecast repeatable for a day, even after a partial upload.
    seed = (seed or secrets.token_hex()).encode()
    date = day(publish)
    def rank(row):
        import hmac
        return row.get('_rank',0), hmac.digest(seed, ('queue:'+date+':'+row['digest']).encode(), 'sha256')
    return sorted(pool.values(),key=rank)[:max(0,remaining)]


def fetch_files(names):
    # Scheduled polls only need the catalog plus selected media from the pinned checkout.
    if os.getenv('PARTIAL_MEDIA')=='1':
        paths = ['/docs/vault/'+ident(n)+'.bin' for n in names if not n.startswith('films/')]
        if paths:
            subprocess.run(['git','sparse-checkout','add','--stdin'],input='\n'.join(paths)+'\n',
                           text=True,check=True,capture_output=True,timeout=240)


class Library:
    def __init__(self, worker):
        self.key = serialization.load_der_private_key(decode(worker['pk']), None)
        self.envelopes = json.loads(Path('youtube/media-keys.json').read_text())
        self.index = json.loads((VAULT/'index.json').read_text())
        fetch_files(self.index['groups'])
        self.rows = []
        for group in self.index['groups']:
            for row in json.loads(self.read(group)):
                row['digest'] = self.index[ident(row['src'])]
                self.rows.append(row)

    def read(self, name):
        if name.startswith('films/'):
            data = self.films.read(getattr(self,'film_paths',{}).get(name,name[6:]))
            if hashlib.sha256(data).hexdigest()!=self.film_hashes[name]:
                raise ValueError('Film integrity')
            return data
        key = ident(name)
        data = (VAULT/(key+'.bin')).read_bytes()
        aes = self.key.decrypt(decode(self.envelopes[key]), padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
        result = AESGCM(aes).decrypt(data[384:396], data[396:], name.encode())
        if hashlib.sha256(result).hexdigest()!=self.index[key]:
            raise ValueError('Integrity')
        return result


class Ledger:
    """Optimistic writes on a separate branch. Reserve before POST, never retry ambiguous uploads."""
    def __init__(self, worker):
        self.aes = AESGCM(decode(worker['ledger']))
        self.url = 'https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/contents/'
        result = self.request('?ref=youtube-state')
        self.sha = result['sha']
        raw = decode(result['content'])
        self.state = json.loads(self.aes.decrypt(raw[:12],raw[12:],b'yt-state'))

    def request(self, query='', data=None, file='records.bin'):
        headers = {'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'}
        req = urllib.request.Request(self.url+file+query,headers=headers,
            method='PUT' if data else 'GET',data=json.dumps(data).encode() if data else None)
        with urllib.request.urlopen(req,timeout=35) as resp:
            return json.load(resp)

    def save(self):
        iv = os.urandom(12)
        raw = iv+self.aes.encrypt(iv,json.dumps(self.state).encode(),b'yt-state')
        result = self.request(data=dict(message='Update encrypted upload ledger',
            sha=self.sha,branch='youtube-state',content=base64.b64encode(raw).decode()))
        self.sha = result['content']['sha']


def sync(code, state, write=True):
    updates = [[name,r['timestamp']] for name,r in state.items() if 'timestamp' in r] if write else []
    result = subprocess.run(['node','youtube/marks.mjs'], input=json.dumps(dict(sync=code,updates=updates)),
        capture_output=True,text=True,env={'PATH':os.environ['PATH']},timeout=45,check=True)
    data = json.loads(result.stdout)
    if data['reads']<2 or (updates and not data['writes']):
        raise RuntimeError('Sync unavailable')
    return set(data['uploaded'])


def control(sync_code, init=False):
    result = subprocess.run(['node','youtube/control.mjs'],
        input=json.dumps(dict(sync=sync_code,init=init)),capture_output=True,text=True,
        env={'PATH':os.environ['PATH']},timeout=55,check=True)
    switch = json.loads(result.stdout)
    if not switch or not switch['confirmed']:
        raise RuntimeError('Upload switch not confirmed')
    if type(switch['limit']) is not int or not 1<=switch['limit']<=100:
        raise ValueError('Invalid limit')
    datetime.strptime(switch['time'],'%H:%M')
    return switch


def panel_data(worker, library, state, checked, now, limit=LIMIT, release=DEFAULT_TIME):
    entries = []
    for src,r in state.items():
        if r.get('publish') or r.get('counted_for'):
            entries.append(dict(src=src,at=r.get('publish') or r.get('counted_for'),
                                status=r.get('visibility',r['status']),id=r.get('id')))
    start = next_slot(now,release)
    taken = set(checked)
    for offset in range(4):
        at = (start+timedelta(days=offset)).astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
        for row in choose(library.rows,state,taken,at,worker['sync'],limit):
            entries.append(dict(src=row['src'],at=at,status='forecast'))
            taken.add(row['src'])
    # The browser can immediately recompute a preview after a settings edit, without the signing key.
    orders = {}
    today = now.astimezone(ZONE)
    for offset in range(5):
        at = (today+timedelta(days=offset)).isoformat()
        orders[day(at)] = [r['src'] for r in choose(library.rows,state,checked,at,worker['sync'],
                                                    len(library.rows)+len(state))]
    return dict(updated=now.isoformat(),entries=entries,orders=orders,limit=limit,time=release)


def publish_panel(worker, library, ledger, checked, setting):
    panel = panel_data(worker,library,ledger.state,checked,datetime.now(UTC),setting['limit'],setting['time'])
    iv = os.urandom(12)
    aes = AESGCM(hashlib.sha256(('youtube-panel:'+worker['sync']).encode()).digest())
    blob = iv+aes.encrypt(iv,json.dumps(panel).encode(),None)
    request = dict(branch='youtube-state',message='Refresh encrypted publication calendar',
                   content=base64.b64encode(blob).decode())
    try:
        request['sha'] = ledger.request('?ref=youtube-state',file='panel.bin')['sha']
    except urllib.error.HTTPError as err:
        if err.code!=404:
            raise
    ledger.request(data=request,file='panel.bin')
    notice('Owner calendar updated')


def accepted(result, publish, channel):
    status = result.get('status') or {}
    return (bool(result.get('id')) and result['snippet']['channelId']==channel
            and status.get('uploadStatus') in ('uploaded','processed')
            and status.get('privacyStatus')=='private'
            and bool(status.get('publishAt'))
            and datetime.fromisoformat(status['publishAt'].replace('Z','+00:00')) ==
                datetime.fromisoformat(publish.replace('Z','+00:00')))


def schedule(token, worker, library, ledger, checked, publish, limit=LIMIT, release=DEFAULT_TIME):
    state = ledger.state
    if any(v['status'] in ('pending','blocked') for v in state.values()):
        raise RuntimeError('Unconfirmed upload requires review')
    selected = choose(library.rows,state,checked,publish,worker['sync'],limit)
    fetch_files(row['src'] for row in selected)
    for i,row in enumerate(selected):
        src = row['src']
        if i:
            checked |= sync(worker['sync'],state,False)
        if src in checked:
            continue
        video = library.read(src)
        job = dict(row,tags=[t.strip() for t in row['tags'].split(',') if t.strip()])
        latest = control(worker['sync'])
        if not latest['enabled'] or latest.get('time',DEFAULT_TIME)!=release or latest.get('limit',LIMIT)!=limit:
            notice('Upload settings changed. Recalculate on next poll.')
            return
        if target(datetime.now(UTC),release)!=publish:
            break
        record = dict(status='pending',publish=publish,digest=row['digest'])
        state[src] = record
        ledger.save()
        try:
            result = submit(token,job,video,publish)
        except urllib.error.HTTPError as e:
            if e.code in (400,401,403,429):
                del state[src]
                ledger.save()
                try:
                    reason = json.loads(e.read())['error']['errors'][0]['reason']
                    if reason=='uploadLimitExceeded':
                        print('::warning::YouTube channel upload limit reached. Remaining slots will be retried before cutoff.')
                        return
                    if reason in ('quotaExceeded','invalidPublishAt','forbidden',
                                  'insufficientPermissions','invalidTags','invalidTitle','invalidDescription'):
                        print('::error::YouTube '+reason)
                except Exception:
                    pass
            raise
        ok = accepted(result,publish,worker['channel'])
        record.update(status='scheduled' if ok else 'blocked',id=result.get('id'))
        if result.get('id') and result['status'].get('uploadStatus') in ('uploaded','processed'):
            record['timestamp'] = int(time.time()*1000)
        ledger.save()
        if not ok:
            print('::error::YouTube did not confirm the exact release time and channel. Stopping.')
            raise RuntimeError()
        notice('YouTube accepted schedule '+publish+' for item '+str(i+1))


def verify_release(token,state,now):
    # Ask Google for only the status of recently scheduled videos. Never change them.
    recent = [r for r in state.values() if r['status']=='scheduled' and r.get('visibility') not in ('public','accessible') and
              now-timedelta(hours=24) < datetime.fromisoformat(r['publish'].replace('Z','+00:00')) <= now]
    if not recent:
        return
    ids = {r['id'] for r in recent}
    query = urllib.parse.urlencode({'part':'status','id':','.join(ids),'fields':'items(id,status/privacyStatus)'})
    req = urllib.request.Request('https://www.googleapis.com/youtube/v3/videos?'+query,
                                 headers={'Authorization':'Bearer '+token})
    try:
        with urllib.request.urlopen(req,timeout=30) as res:
            items = json.load(res)['items']
        visible = {v['id'] for v in items if v['status']['privacyStatus']=='public'}
        for item in recent:
            item['visibility']='public' if item['id'] in visible else 'unknown'
        notice(f'YouTube reports {len(visible)} public videos out of {len(ids)} scheduled')
    except urllib.error.HTTPError as err:
        if err.code!=403:
            raise
        # The upload-only scope may not permit videos.list. Test anonymous visibility.
        visible=set()
        for vid in ids:
            query=urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+vid,'format':'json'})
            try:
                with urllib.request.urlopen('https://www.youtube.com/oembed?'+query,timeout=15) as res:
                    if json.load(res).get('title'):
                        visible.add(vid)
            except urllib.error.URLError:
                pass
        for item in recent:
            item['visibility']='accessible' if item['id'] in visible else 'unknown'
        notice(f'Anonymous playback metadata available for {len(visible)} of {len(ids)}. Exact visibility unverified.')
    if visible!=ids:
        print('::error::Check missed releases in YouTube Studio, including any API project restrictions.')
        raise RuntimeError('Release check failed')


def main():
    auth = json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker = json.loads(SealedBox(recipient(auth['refresh_token'],TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    token = refresh(auth)
    library = Library(worker)
    from film_store import Films
    library.films = Films(worker['sync'])
    from autopilot import prioritize
    films = library.films.load()
    additions = [v for v in films['rows'] if v.get('eligible')]
    library.film_paths = {v['src']:v['media']+'.mp4' for v in additions if v.get('media')}
    library.film_hashes = {v['src']:v['digest'] for v in additions}
    library.rows.extend(additions)
    prioritize(library.rows,films.get("pilot",{}))
    ledger = Ledger(worker)
    state = ledger.state
    initial = len(state)
    for row in library.rows:
        if ident(row['src']) in MANUAL:
            state.setdefault(row['src'],dict(status='manual',digest=row['digest'],timestamp=1797702243000))
    if credit_first_release(state) or len(state)!=initial:
        ledger.save()
    sync(worker['sync'],state)
    checked = sync(worker['sync'],state,False)
    required = {n for n,v in state.items() if 'timestamp' in v}
    notice(f'{len(library.rows)} catalog entries, {len(checked)} synchronized upload marks')
    if not required.issubset(checked):
        print('::warning::Some uploaded items are unchecked. Ledger will still exclude them.')
    check = os.environ.get('MODE')=='check'
    init = False
    if check:
        try:
            ledger.request('?ref=youtube-state',file='panel.bin')
        except urllib.error.HTTPError as err:
            if err.code!=404:
                raise
            init = True
    setting = control(worker['sync'],init)
    enabled,limit,release = setting['enabled'],setting['limit'],setting['time']
    publish = target(datetime.now(UTC),release)
    if publish:
        available = len(choose(library.rows,state,checked,publish,worker['sync'],limit))
        notice(f'{booked(state,publish)} counted toward local day, {available} slots to fill')
    notice('New uploads '+('enabled' if enabled else 'paused'))
    try:
        if check:
            fetch_files(row['src'] for row in library.rows)
            for row in library.rows:
                library.read(row['src'])
            notice('All videos verified. No uploads in check mode.')
        elif publish and enabled:
            try:
                schedule(token,worker,library,ledger,checked,publish,limit,release)
            finally:
                sync(worker['sync'],state)
                checked = sync(worker['sync'],state,False)
                notice(f'{len(checked)} upload marks read back after synchronization')
                count = sum(r.get('publish')==publish and r['status']=='scheduled' for r in state.values())
                notice(f'{count} scheduled for {publish}')
        elif not publish:
            before = [r.get("visibility") for r in state.values()]
            try:
                verify_release(token,state,datetime.now(UTC))
            finally:
                if before != [r.get('visibility') for r in state.values()]:
                    ledger.save()
    finally:
        publish_panel(worker,library,ledger,checked,setting)


if __name__=='__main__':
    try:
        main()
    except urllib.error.HTTPError as err:
        print('::error::HTTP '+str(err.code)+' from '+urllib.parse.urlsplit(err.url).hostname)
        raise SystemExit(1)
    except Exception as err:
        import traceback
        print('::error::'+type(err).__name__+' at '+','.join(str(f.lineno) for f in traceback.extract_tb(err.__traceback__) if f.filename.endswith('daily.py')))
        raise SystemExit(1)
