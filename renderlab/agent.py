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
LOCK=threading.RLock()
jobs=[]


def gh(*args,data=None):
    return subprocess.check_output(['gh',*args],input=data,timeout=180)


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


def save():
    tmp=ROOT/'queue.tmp'
    tmp.write_text(json.dumps(jobs))
    tmp.replace(ROOT/'queue.json')


def update(job,status):
    with LOCK:
        job.update(status=status)
        save()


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
            update(job,'starting')
        try:
            local=job.setdefault('local',job['mode']=='gpu' or bool(job['mode']=='auto' and blender() and (stats() or {}).get('free',0)>=1400))
            if local:
                if not blender():raise FileNotFoundError('Blender')
                if not job.get('uploaded'):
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
                        items=list(jobs)
                    history=baseline(cfg,items)
                    if profile not in ('ultra','pro'):
                        sig=identity(cfg)
                        test=next((j for j in reversed(items) if j['status']=='tested'
                                   and j['report']['signature']==sig),None)
                    if (folder/'stop').exists():raise InterruptedError()
                    def live(row):
                        with LOCK:
                            if 'switch' in row:job.update(stage='legacy',switch=row['switch'])
                            else:job['sensors']=row
                    with pro.Monitor(folder,live):
                        video=render(folder,True,job['color'],profile,test and test['report'],
                                     test and ROOT/test['id'],history,live)
                    job['summary']=json.loads((folder/'report.json').read_text())
                    plan=json.loads((folder/'plan.json').read_text())
                    job.update(stage=plan.get('engine','legacy'),codec=plan.get('codec','x264'))
                    if (folder/'stop').exists():raise InterruptedError()
                    update(job,'uploading')
                    upload(uid,video,job.get("summary"))
                    job['uploaded']=True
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
            print('Render:',uid,type(exc).__name__,flush=True)
            update(job,'error')


def command(body):
    with LOCK:
        action=body.get('action')
        if action in ('add','benchmark'):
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
            if action=='pause' and current=='rendering':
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
    return dict(autoTest=True,pro=True,turbo=True,gpu=stats(),blender=bool(blender()),items=items)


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
        threading.Thread(target=work,daemon=True).start()
        server.serve_forever()
