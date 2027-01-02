"""Owner-paired local jobs. Only encrypted, read-only progress leaves the workstation."""
import base64,json,os,subprocess,sys,time,uuid,threading
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from render import BASE,stats
changed=threading.Event()

NAMES=('Venus','Eclipse','Twins','Ocean','Spin')
TITLES=('Venera','Quyosh tutilishi','Egizaklar','Okean','Kosmik stansiya')
KEY=None
ACTIVE={'queued','starting','rendering','paused','processing','vram'}
def directory(root,j):
    return root/(NAMES[j['episode']-1]+('-EEVEE-v1' if j.get('engine')=='eevee' else '-RTX-v1') if j['web']=='film' else j['id'])

def read(path):
    try:return json.loads(path.read_text())
    except (ValueError,OSError):return {}

def enqueue(root,jobs,body,source=None):
    global KEY
    kind=body['action']
    key=base64.b64decode(body['monitor'],validate=True)
    if len(key)!=32:raise ValueError()
    KEY=key
    if kind=='monitor':return
    if kind not in ('film','compare','engines','stage'):raise ValueError()
    engine=body.get('engine','cycles') if kind in ('film','stage') else 'cycles'
    if engine not in ('cycles','eevee'):raise ValueError()
    episodes=body.get('episodes') if kind=='film' else [1]
    if not isinstance(episodes,list) or not 1<=len(episodes)<=5 or any(type(i)!=int or not 1<=i<=5 for i in episodes):raise ValueError()
    if kind=='stage' and (not source or source[4:8]!=b'ftyp'):raise ValueError()
    for i in episodes:
        existing=next((j for j in reversed(jobs) if j.get('web')==kind and j['episode']==i and j.get('engine','cycles')==engine and kind!='stage'),None)
        if existing and (existing['status'] in ACTIVE or existing['status']=='sent'):continue
        if existing and existing['status']!='tested':
            existing.update(status='queued',reason='')
            continue
        if sum(j['status'] in ACTIVE for j in jobs)>=12:raise ValueError()
        uid=str(uuid.uuid4())
        title=TITLES[i-1] if kind=='film' else '30 kadr · Venus'
        if kind=='stage':
            title=str(body['title']).strip()[:100]
            if not title:raise ValueError()
            d=root/uid
            d.mkdir()
            (d/'source.mp4').write_bytes(source)
        jobs.append(dict(web=kind,engine=engine,episode=i,status='queued',id=uid,title=title,total=60 if kind in ('compare','engines') else 7200 if kind=='film' else 0))

def control(root,j,action):
    d=directory(root,j)
    state=j['status']
    if action=='pause' and state=='rendering' and d.exists():
        (d/'web.pause').touch()
        j['status']='paused'
    elif action=='resume' and state in ('paused','error','vram'):
        (d/'web.pause').unlink(missing_ok=True)
        j.update(status='rendering' if state=='paused' else 'queued',reason='')
    elif action=='stop' and state=='queued':j['status']='stopped'
    else:raise ValueError()

def snapshot(root,jobs):
    result=[]
    for j in jobs:
        if not j.get('web'):continue
        d=directory(root,j)
        item=j.copy()
        if item['status'] in ('rendering','paused','processing','error'):
            item.update(read(d/'web-live.json'))
            if item['status']=='rendering' and (d/'web.sync').exists():item['status']='processing'
        if j['web'] in ('compare','engines'):item['result']=read(d/'comparison.json')
        if item['status'] in ('sent','tested'):item['frames']=item['total']
        result.append(item)
    return result[-20:]

def run(root,j,update):
    d=directory(root,j)
    d.mkdir(parents=True,exist_ok=True)
    for name in ('web.pause','web.sync','web-live.json'):(d/name).unlink(missing_ok=True)
    if j['web']=='stage':(d/'title.json').write_text(json.dumps(j['title']))
    update(j,'rendering')
    args=[sys.executable,'-u',str(BASE/'web_worker.py'),j['web'],str(j['episode']),str(d),j.get('engine','cycles')]
    proc=subprocess.run(args,cwd=BASE)
    if proc.returncode:
        j['reason']='Render jurnalini tekshiring. '+d.name
        update(j,'error')
    else:
        data=read(d/'web-live.json')
        j['total']=data.get('total') or j['total']
        update(j,'tested' if j['web'] in ('compare','engines') else 'sent')

def publish(gh,repo,root,jobs,lock,bridge=None):
    path='repos/'+repo+'/contents/films-v2/web-status.bin'
    previous=None
    while True:
        changed.wait(5)
        changed.clear()
        if not KEY:continue
        with lock:
            items=snapshot(root,jobs)
            state=bridge.state() if bridge else {}
        online=bool(state.get('session'))
        if not items and not online and previous is None:continue
        now=int(time.time())
        raw=json.dumps([items,state])
        if not online and previous==raw and not any(j['status'] in ACTIVE for j in items):continue
        iv=os.urandom(12)
        sealed=iv+AESGCM(KEY).encrypt(iv,json.dumps(dict(time=now,items=items,bridge=state,gpu=stats() if online else None)).encode(),b'web-pro')
        body=dict(branch='youtube-state',message='Update encrypted render progress',content=base64.b64encode(sealed).decode())
        try:
            try:body['sha']=gh('api',path+'?ref=youtube-state','--jq','.sha').decode().strip()
            except subprocess.CalledProcessError as e:
                if b'404' not in (e.stderr or b''):raise
            gh('api','-X','PUT',path,'--input','-',data=json.dumps(body).encode())
            previous=raw
        except (OSError,subprocess.SubprocessError):print('Telefon uchun holat yuborilmadi. Qayta uriniladi.',flush=True)
        changed.wait(85 if online else 115)
