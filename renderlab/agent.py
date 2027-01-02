"""Loopback-only Blender queue, paired with a one-session code. Run as a normal user."""
import base64
import pro
import json
import os
import secrets
import subprocess
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from render import BASE,PALETTES,blender,render,stats,MODES,benchmark,settings,identity

REPO='nizomovakmal2525-cpu/Quvonch_projects'
ORIGIN='https://nizomovakmal2525-cpu.github.io'
HOST='127.0.0.1:4899'
ROOT=Path(os.environ['QV_ROOT'])/'Renders' if os.getenv('QV_ROOT') else Path.home()/'QuvonchRender'
CODE=secrets.token_urlsafe(20)
WEB=(BASE/'web_worker.py').exists() and (BASE/'1-times').exists()
BRIDGE=None
if WEB:
    import web_queue
    if (BASE/'bridge.py').exists():
        from bridge import Bridge
        BRIDGE=Bridge()
LOCK=threading.RLock()
jobs=[]


def gh(*args,data=None):
    return subprocess.check_output(['gh',*args],input=data,timeout=600 if data else 180,stderr=subprocess.PIPE)


def seal(uid,raw):
    pub=serialization.load_pem_public_key((BASE/'media.pem').read_bytes())
    oaep=padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None)
    key=os.urandom(32)
    iv=os.urandom(12)
    path='inbox/'+uid+'.bin'
    return pub.encrypt(key,oaep)+iv+AESGCM(key).encrypt(iv,raw,path.encode())


def dispatch(uid,mode,color):
    gh('workflow','run','production.yml','--repo',REPO,'--ref','main','-f','mode='+mode,
       '-f','redraw_id='+uid,'-f','orbit_color='+color)


def wait_for_import(uid):
    # Actions keeps only one pending production run. Do not dispatch the
    # next queued film until this exact UUID has finished on the runner.
    until=time.monotonic()+4500
    while time.monotonic()<until:
        time.sleep(20)
        result=gh('run','list','--repo',REPO,'--workflow','production.yml','--limit','50',
                  '--json','displayTitle,status,conclusion')
        row=next((r for r in json.loads(result) if r['displayTitle']=='Gravity Lab '+uid),None)
        if row and row['status']=='completed':
            if row['conclusion']!='success':
                raise RuntimeError('Actions failed')
            return
    raise TimeoutError('Actions')


def upload(uid,video,summary=None):
    raw=video.read_bytes()
    if summary:
        payload=json.dumps(summary,separators=(',',':')).encode()
        raw=b'QVP2'+len(payload).to_bytes(4,'big')+payload+raw
    path='repos/'+REPO+'/contents/films-v2/inbox/'+uid+'.bin'
    payload=dict(branch='youtube-state',message='Stage encrypted Blender render',
                 content=base64.b64encode(seal(uid,raw)).decode())
    gh('api','-X','PUT',path,'--input','-',data=json.dumps(payload).encode())


def failure_reason(exc,phase):
    detail=(getattr(exc,'stderr',None) or b'').decode(errors='ignore').lower()
    if '401' in detail or 'gh auth login' in detail or 'bad credentials' in detail:
        return 'GitHub hisobiga qayta kiring (gh auth login)'
    if '403' in detail or 'permission denied' in detail:
        return 'GitHub ruxsatlari yoki API limitini tekshiring (403)'
    if isinstance(exc,subprocess.TimeoutExpired) or 'timeout' in detail:
        return 'GitHub javobini kutish vaqti tugadi'
    if isinstance(exc,FileNotFoundError) and phase=='uploading':
        return 'Tayyor MP4 fayli yoki GitHub CLI topilmadi'
    if phase=='uploading':
        return 'Video tayyor. GitHub’ga yuklash amalga oshmadi'
    if phase in ('uploaded','processing'):
        return 'GitHub Actions importini tekshiring'
    return 'Terminal va render.log faylini tekshiring'


def staged(uid):
    # A timed-out PUT may have committed. Never overwrite an existing UUID.
    path='repos/'+REPO+'/contents/films-v2/inbox/'+uid+'.bin?ref=youtube-state'
    try:
        return int(gh('api',path,'--jq','.size').strip())>0
    except subprocess.CalledProcessError as exc:
        if b'HTTP 404' in (exc.stderr or b''):return False
        raise


def transfer(job,video,recover=False):
    uid=job['id']
    update(job,'uploading')
    for attempt in range(3):
        try:
            if (recover or attempt) and staged(uid):break
            upload(uid,video,job.get('summary'))
            break
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
            message=getattr(exc,'stderr',None) or b''
            if attempt==2 or any(code in message for code in (b'HTTP 401',b'HTTP 403',b'HTTP 413')):
                raise
            time.sleep(2**(attempt+1))
    job['uploaded']=True
    update(job,'uploaded')


def save():
    tmp=ROOT/'queue.tmp'
    tmp.write_text(json.dumps(jobs))
    tmp.replace(ROOT/'queue.json')


def update(job,status):
    with LOCK:
        job.update(status=status)
        save()
        if BRIDGE:BRIDGE.event(job,status)


def baseline(cfg,items):
    for item in reversed(items):
        if item['status']!='sent' or not item.get('local') or item.get('profile','ultra')!='ultra':continue
        folder=ROOT/item['id']
        try:
            plan=json.loads((folder/'plan.json').read_text())
            if plan.get('resumed') or any(plan.get(k)!=v for k,v in cfg.items()):continue
            times=pro.timings(folder) or pro.legacy_times(folder/'render.log')
            if len(times)==720:return pro.reference(times,cfg['shots'])
        except (OSError,ValueError):continue
    return []


def work():
    while True:
        time.sleep(1)
        with LOCK:
            job=next((j for j in jobs if j['status']=='queued'),None)
            if not job:continue
            uid=job['id']
            folder=ROOT/uid
            folder.mkdir(exist_ok=True)
            job.pop('reason',None)
            update(job,'starting')
        try:
            if job.get('web'):
                web_queue.run(ROOT,job,update)
                continue
            local=job.setdefault('local',job['mode']=='gpu' or bool(job['mode']=='auto' and blender() and (stats() or {}).get('free',0)>=1400))
            if local:
                if not job.get('uploaded') and not job.get('test') and job.get('summary'):
                    transfer(job,folder/'orbit.mp4',recover=True)
                elif not job.get('uploaded'):
                    if not blender():raise FileNotFoundError('Blender')
                    if (stats() or {}).get('free',0)<3500:
                        update(job,'vram')
                        continue
                    job['started']=time.time()
                    update(job,'rendering')
                    cfg=settings(True,job['color'])
                    if cfg['width']!=1080:
                        update(job,'vram')
                        continue
                    profile=job.get('profile','ultra')
                    test=None
                    automatic=profile=='pro' and not (folder/'plan.json').exists()
                    if job.get('test') or automatic:
                        def progress(stage,sub):
                            with LOCK:
                                if (folder/'stop').exists():raise InterruptedError()
                                job.update(stage=stage,sub=str(sub.relative_to(folder)),testing=True)
                        if automatic:
                            report=benchmark(folder,cfg,progress,automatic=True)
                        else:
                            report=benchmark(folder,cfg,progress)
                        with LOCK:
                            if (folder/'stop').exists():raise InterruptedError()
                            job.pop('sub',None)
                            job.update(report=report,testing=False)
                            if job.get('test'):
                                update(job,'tested')
                                continue
                            job.update(stage=report['engine'],codec=report['codec'],started=time.time())
                            save()
                        test=job
                    with LOCK:
                        items=[j for j in jobs if not j.get("web")]
                    history=baseline(cfg,items)
                    if profile not in ('ultra','pro','rtx'):
                        sig=identity(cfg)
                        test=next((j for j in reversed(items) if j['status']=='tested'
                                   and j['report']['signature']==sig),None)
                    if (folder/'stop').exists():raise InterruptedError()
                    def live(row):
                        with LOCK:
                            if 'switch' in row:job.update(stage='legacy',switch=row['switch'])
                            elif 'piped' in row:job.update(row)
                            else:job['sensors']=row
                    with pro.Monitor(folder,live):
                        video=render(folder,True,job['color'],profile,test and test['report'],
                                     test and ROOT/test['id'],history,live)
                    job['summary']=json.loads((folder/'report.json').read_text())
                    plan=json.loads((folder/'plan.json').read_text())
                    job.update(stage=plan.get('engine','legacy'),codec=plan.get('codec','x264'))
                    if (folder/'stop').exists():raise InterruptedError()
                    transfer(job,video)
                else:
                    update(job,'uploaded')
                dispatch(uid,'orbit-import',job['color'])
            else:
                dispatch(uid,'orbit-cloud',job['color'])
            update(job,'processing')
            wait_for_import(uid)
            update(job,'sent')
        except InterruptedError:
            update(job,'stopped')
        except Exception as exc:
            job['reason']=failure_reason(exc,job['status'])
            print('Render:',uid,type(exc).__name__,job['reason'].encode('ascii','replace').decode(),flush=True)
            update(job,'error')


def command(body,source=None):
    with LOCK:
        action=body.get('action')
        if BRIDGE and action=='bridge':
            if body.get('enabled') is True:
                web_queue.enqueue(ROOT,jobs,dict(action='monitor',monitor=body['monitor']))
            BRIDGE.toggle(body['enabled'],body.get('telegram',False))
            web_queue.changed.set()
        elif WEB and action in ('film','compare','engines','stage','monitor'):
            web_queue.enqueue(ROOT,jobs,body,source)
            save()
        elif action in ('add','benchmark'):
            test=action=='benchmark'
            profile=body.get('profile','ultra')
            if profile not in MODES or ((test or profile!='ultra') and body.get('mode')!='gpu'):
                raise ValueError()
            if body.get('mode') not in ('auto','gpu','cloud') or body.get('color') not in PALETTES:
                raise ValueError()
            if sum(j['status'] not in ('sent','stopped','tested') for j in jobs)>=10:
                raise ValueError()
            jobs.append(dict(id=str(uuid.uuid4()),test=test,profile=profile,mode=body['mode'],color=body['color'],status='queued'))
            save()
        elif action!='status':
            job=next(j for j in jobs if j['id']==body['id'])
            folder=ROOT/job['id']
            current=job['status']
            if job.get('web'):
                web_queue.control(ROOT,job,action)
                save()
            elif action=='pause' and current=='rendering':
                (folder/'pause').touch()
                update(job,'paused')
            elif action=='resume' and current in ('paused','vram','error'):
                (folder/'pause').unlink(missing_ok=True)
                update(job,'rendering' if current=='paused' else 'queued')
            elif action=='stop' and current in ('queued','rendering','paused','vram','error'):
                folder.mkdir(exist_ok=True)
                (folder/'stop').touch()
                (folder/'pause').unlink(missing_ok=True)
                update(job,'stopped')
            else:raise ValueError()
        items=[]
        for j in jobs[-30:]:
            if j.get('web'):continue
            directory=ROOT/j['id']/j.get('sub','')
            count=30 if j['status']=='tested' else len(list(directory.glob('????.jpg')))
            eta=round((720-count)*(time.time()-j['started'])/count) if count and not (j.get('test') or j.get('testing')) and j['status']=='rendering' else None
            item=dict(j,frames=count,eta=eta)
            item.pop('sub',None)
            if j['status']=='rendering' and not (j.get('test') or j.get('testing')):
                item['slow']=(directory/'slow').exists()
                durations=pro.timings(directory)
                if durations:
                    item['last']=durations[max(durations)]
            items.append(item)
        web=web_queue.snapshot(ROOT,jobs) if WEB else None
    return dict(web=web,bridge=BRIDGE.state() if BRIDGE else None,eeveePro=WEB,ultraRTX=True,retryUpload=True,autoTest=True,pro=True,turbo=True,gpu=stats(),blender=bool(blender()),items=items)


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass

    def allowed(self):
        return self.headers.get('Origin')==ORIGIN and self.headers.get('Host')==HOST and self.path=='/queue'

    def respond(self,status,data):
        self.send_response(status)
        self.send_header('Access-Control-Allow-Origin',ORIGIN)
        self.send_header('Access-Control-Allow-Headers','Content-Type, X-Studio-Code')
        self.send_header('Access-Control-Allow-Methods','POST')
        self.send_header('Access-Control-Allow-Private-Network','true')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type','application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_OPTIONS(self):
        self.respond(200 if self.allowed() else 403,{})

    def do_POST(self):
        if not self.allowed() or not secrets.compare_digest(self.headers.get('X-Studio-Code',''),CODE):
            return self.respond(403,{})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if WEB and self.headers.get('Content-Type')=='application/octet-stream':
                size=int.from_bytes(self.rfile.read(4),'big')
                if not 0<size<=1024 or not size+12<length<=200*1024*1024:raise ValueError()
                meta=json.loads(self.rfile.read(size))
                if meta['action']!='stage':raise ValueError()
                data=self.rfile.read(length-4-size)
                if len(data)!=length-4-size:raise ValueError()
                value=command(meta,data)
            else:
                if not 0<length<=1024:raise ValueError()
                value=command(json.loads(self.rfile.read(length)))
        except (StopIteration,KeyError,ValueError,AttributeError,TypeError):
            return self.respond(400,{})
        self.respond(200,value)


if __name__=='__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    if os.getenv('QV_ROOT'):
        import tempfile
        import sys
        from render import ffmpeg
        base=Path(os.environ['QV_ROOT']).resolve()
        paths=[Path(sys.prefix),Path(tempfile.gettempdir()),Path(ffmpeg()),ROOT,BASE]
        if not all(p.resolve().drive==base.drive for p in paths):
            raise SystemExit("D disk sozlamalarini tekshiring. Agent ishga tushmadi.")
        print("D drive OK - Python, Temp, FFmpeg, Renders, Agent",flush=True)
    if (ROOT/'queue.json').exists():
        jobs=json.loads((ROOT/'queue.json').read_text())
        for job in jobs:
            if str(uuid.UUID(job['id']))!=job['id']:raise ValueError()
            if job['status'] not in ('sent','stopped','queued','tested'):
                (ROOT/job['id']/'pause').unlink(missing_ok=True)
                job['status']='error'
    try:
        server=ThreadingHTTPServer(('127.0.0.1',4899),Handler)
    except OSError as exc:
        raise SystemExit("4899 porti ochilmadi. Eski agent oynasini yoping va qayta urining. "+str(exc))
    with server:
        print('Quvonch Studio / Render Studio\nUlanish kodi:',CODE,'\nKodni faqat Studio oynasida kiriting.',flush=True)
        if os.name=='nt' and not os.getenv('CI'):
            import webbrowser
            print('3D - Render Studio tugmasini bosing. Sayt manzili:',ORIGIN+'/Quvonch_projects/library/')
            threading.Thread(target=webbrowser.open,args=(ORIGIN+'/Quvonch_projects/library/',),daemon=True).start()
        if BRIDGE:
            threading.Thread(target=BRIDGE.listen,args=(gh,REPO,ROOT,jobs,LOCK,save),daemon=True).start()
        if WEB:threading.Thread(target=web_queue.publish,args=(gh,REPO,ROOT,jobs,LOCK,BRIDGE),daemon=True).start()
        threading.Thread(target=work,daemon=True).start()
        server.serve_forever()
