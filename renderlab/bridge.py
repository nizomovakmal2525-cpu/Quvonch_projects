"""Session-scoped Blender requests from the owner only."""
import base64,datetime,json,queue,re,secrets,subprocess,threading,time
import web_queue as web

FLOW='render-bridge.yml'
OWNER=278768397
def parse(r,session,now):
    if not session or not re.fullmatch('[a-f0-9]{16}',session):return
    expected=dict(event='workflow_dispatch',head_branch='main',path='.github/workflows/'+FLOW,
                  run_attempt=1,conclusion='success',status='completed')
    if any(r.get(k)!=v for k,v in expected.items()):return
    if any((r.get(k) or {}).get('id')!=OWNER for k in ('actor','triggering_actor')):return
    try:
        age=now-datetime.datetime.fromisoformat(r['created_at'].replace('Z','+00:00')).timestamp()
        prefix,tag,action,target,engine=r['display_title'].split('/')
    except (ValueError,KeyError,AttributeError):return
    if not -30<=age<=600 or prefix!='QV1' or tag!=session:return
    if action=='film':
        if not re.fullmatch('[1-5]',target) or engine not in ('cycles','eevee'):return
    elif action=='engines':
        if target!='1' or engine!='cycles':return
    elif action in ('pause','resume'):
        if engine!='cycles' or not re.fullmatch('[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}',target):return
    else:return
    return action,target,engine

class Bridge:
    def __init__(self):
        self.session=''
        self.last=self.poll=0
        self.message=''
        self.telegram=False
        self.outbox=queue.Queue()
        self.wake=threading.Event()

    def toggle(self,enabled,notify=False):
        if type(enabled)!=bool or type(notify)!=bool:raise ValueError()
        self.session=secrets.token_hex(8) if enabled else ''
        self.last=self.poll=0
        self.telegram=enabled and notify
        self.message=''
        self.wake.set()

    def state(self):
        return dict(session=self.session,telegram=self.telegram,last=self.last,poll=self.poll,message=self.message)

    def apply(self,r,root,jobs,save,now):
        request=parse(r,self.session,now)
        number=r.get('run_number')
        if not request or type(number)!=int or number<=self.last:return
        action,target,engine=request
        if action in ('pause','resume'):
            j=next((j for j in jobs if j['id']==target and j.get('web') in ('film','engines')),None)
            if not j or j['status'] not in (('rendering',) if action=='pause' else ('paused','error')):
                raise ValueError()
            if action=='pause' and (web.directory(root,j)/'web.sync').exists():raise ValueError()
            web.control(root,j,action)
        else:
            for j in jobs:
                if j.get('web')!=action:continue
                if action=='film' and (j['episode']!=int(target) or j.get('engine','cycles')!=engine):continue
                if j['status'] in web.ACTIVE or j['status']=='sent':raise ValueError()
            web.enqueue(root,jobs,dict(action=action,episodes=[int(target)],engine=engine,
                monitor=base64.b64encode(web.KEY).decode()))
        save()
        self.last=number
        self.message=f'#{number} · {action} · qabul qilindi'

    def event(self,j,status):
        if self.telegram and j.get('web') in ('film','engines') and status in ('sent','tested','error'):
            self.outbox.put((self.session,status,str(j['episode']),j.get('engine','cycles')))
            self.wake.set()

    def listen(self,gh,repo,root,jobs,lock,save):
        path=f'repos/{repo}/actions/workflows/{FLOW}/runs?branch=main&event=workflow_dispatch&per_page=50'
        while True:
            self.wake.wait(25)
            self.wake.clear()
            with lock:tag=self.session
            if not tag:continue
            try:
                runs=json.loads(gh('api',path))['workflow_runs']
                with lock:
                    if self.session!=tag:continue
                    self.poll=int(time.time())
                    for r in sorted(runs,key=lambda x:x['run_number']):
                        if r['run_number']<=self.last:continue
                        if r['display_title'].startswith('QV1/'+tag+'/') and r['status']!='completed':
                            if time.time()-datetime.datetime.fromisoformat(r['created_at'].replace('Z','+00:00')).timestamp()<600:break
                        try:self.apply(r,root,jobs,save,time.time())
                        except ValueError:
                            self.last=r['run_number']
                            self.message=f'#{self.last} · vazifa holati mos emas yoki takror'
            except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
                if self.session==tag:self.message='GitHub bilan aloqa yo‘q. Qayta tekshiriladi.'
            while not self.outbox.empty():
                sid,status,target,engine=self.outbox.get()
                if sid!=self.session or not self.telegram:continue
                try:
                    gh('workflow','run',FLOW,'--repo',repo,'--ref','main','-f','session='+sid,
                       '-f','operation='+status,'-f','target='+target,'-f','engine='+engine)
                except (OSError,subprocess.SubprocessError):self.message='Telegram vazifasi yuborilmadi.'
