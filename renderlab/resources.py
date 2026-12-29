"""Resource limits for the local Saturn process tree. No machine-wide settings."""
import ctypes
import json
import os
import subprocess
import threading
import time
from dataclasses import dataclass

@dataclass(frozen=True)
class Mode:
    name: str
    percent: int
    warm: int
    stop: int
    resume: int
    def threads(self):
        return max(1,min(4 if self.percent==35 else 8,(os.cpu_count() or 2)*self.percent//100))

BALANCED=Mode('Balanced',35,74,80,73)
ULTRA=Mode('Ultra RTX',65,78,83,76)

def select():
    import msvcrt
    print('\n1  Balanced   | CPU 35% | kundalik ish uchun')
    print('2  Ultra RTX  | CPU 65% | tezroq render uchun')
    print('1 yoki 2 ni bosing. 10 soniyadan keyin Balanced boshlanadi.')
    until=time.monotonic()+10
    while time.monotonic()<until:
        if msvcrt.kbhit():
            key=msvcrt.getwch()
            if key=='2':return ULTRA
            if key in ('1','\r'):break
        time.sleep(.08)
    return BALANCED

def cpu_limit(mode):
    """All children inherit the job. If nesting fails, restrict CPU affinity."""
    from ctypes import wintypes as w
    dll=ctypes.WinDLL('kernel32',use_last_error=True)
    def bind(name,result,*args):
        fn=getattr(dll,name)
        fn.restype=result
        fn.argtypes=args
        return fn
    handle=w.HANDLE
    proc=bind('GetCurrentProcess',handle)()
    if mode==BALANCED:
        bind('SetPriorityClass',w.BOOL,handle,w.DWORD)(proc,0x4000)
    job=bind('CreateJobObjectW',handle,w.LPVOID,w.LPCWSTR)(None,None)
    if job:
        # JobObjectCpuRateControlInformation: ENABLE | HARD_CAP, hundredths of a percent.
        info=(w.DWORD*2)(5,mode.percent*100)
        configure=bind('SetInformationJobObject',w.BOOL,handle,ctypes.c_int,w.LPVOID,w.DWORD)
        assign=bind('AssignProcessToJobObject',w.BOOL,handle,handle)
        if configure(job,15,info,ctypes.sizeof(info)) and assign(job,proc):
            # Keep this job handle alive until the launcher process terminates.
            return 'job'
        bind('CloseHandle',w.BOOL,handle)(job)
    size=ctypes.c_size_t
    mask,system=size(),size()
    if not bind('GetProcessAffinityMask',w.BOOL,handle,ctypes.POINTER(size),ctypes.POINTER(size))(
            proc,ctypes.byref(mask),ctypes.byref(system)):
        raise ctypes.WinError(ctypes.get_last_error())
    cpus=[1<<i for i in range(mask.value.bit_length()) if mask.value & (1<<i)]
    count=max(1,len(cpus)*mode.percent//100)
    if not bind('SetProcessAffinityMask',w.BOOL,handle,size)(proc,sum(cpus[:count])):
        raise ctypes.WinError(ctypes.get_last_error())
    return 'affinity:'+str(count)

def sensor():
    try:
        text=subprocess.check_output(['nvidia-smi','--query-gpu=name,temperature.gpu,utilization.gpu,memory.used',
            '--format=csv,noheader,nounits'],stderr=subprocess.DEVNULL,text=True,timeout=4)
        for line in text.splitlines():
            name,temp,load,used=map(str.strip,line.split(','))
            if 'RTX 3050' in name and temp.isdigit() and 0<int(temp)<120:
                return dict(temp=int(temp),load=int(load) if load.isdigit() else None,used=used)
    except (OSError,ValueError,subprocess.SubprocessError):
        pass
    return {}

def thermal(mode,temp,paused):
    if temp is None:return 'unknown'
    if temp>=mode.stop or (paused and temp>mode.resume):return 'cool'
    if temp>=mode.warm:return 'slow'
    return 'normal'

class Monitor:
    def __init__(self,folder,mode):
        self.mode=mode
        self.folder=folder
        self.path=folder/'temperature.json'
        self.stop=threading.Event()
        self.worker=threading.Thread(target=self.run,daemon=True)
        self.peak=self.load=self.pauses=self.missing=0
        self.state='normal'
        self.message=''
        self.error=None

    def tick(self):
        values=sensor()
        temp=values.get('temp')
        next_state=thermal(self.mode,temp,self.state=='cool')
        if temp is None:
            self.missing+=1
            if self.state=='cool':next_state='cool'
        else:self.missing=0
        if self.missing>=4:raise RuntimeError("RTX 3050 harorati olinmadi. nvidia-smi ni tekshiring.")
        if next_state=='cool' and self.state!='cool':self.pauses+=1
        self.state=next_state
        self.peak=max(self.peak,temp or 0)
        self.load=max(self.load,values.get('load') or 0)
        status=dict(time=time.time(),state=self.state,**values)
        tmp=self.path.with_suffix('.tmp')
        tmp.write_text(json.dumps(status))
        for attempt in range(5):
            try:
                tmp.replace(self.path)
                break
            except PermissionError:
                if attempt==4:raise
                time.sleep(.05)
        self.message='RTX 3050  {} C  GPU {}%  {}'.format(temp or '?',values.get('load','?'),
            dict(normal='Render',slow='Sekinlashdi',cool='Sovish pauzasi',unknown='Sensor kutilmoqda')[self.state])

    def run(self):
        try:
            while not self.stop.wait(3):self.tick()
        except Exception as e:self.error=e

    def __enter__(self):
        self.tick()
        print(self.message)
        self.worker.start()
        return self

    def __exit__(self,*args):
        self.stop.set()
        self.worker.join(6)
