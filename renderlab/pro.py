"""Render telemetry shared by the Windows agent and Blender (standard library only)."""
import json
import re
import statistics
import subprocess
import threading
import time
from pathlib import Path


def reference(times,shots):
    # Skip the first frame in each shot (kernel compilation / new materials).
    medians=[]
    for shot in shots:
        values=[times[k] for k in sorted(times) if shot['start']<=k<shot['end']]
        if len(values)<4:return []
        medians.append(statistics.median(values[1:]))
    return medians


def legacy_times(path):
    matches=re.findall(r"(?m)^(\d+):(\d+\.\d+)\s+render\s+\| Saved: .*?(\d{4})\.jpg'",path.read_text(errors='replace'))
    if [int(k) for m,s,k in matches]!=list(range(720)):return {}
    ends=[60*int(m)+float(s) for m,s,k in matches]
    return {i:b-a for i,(a,b) in enumerate(zip([0]+ends,ends))}


class Guard:
    """Two consecutive 15-frame windows prevent one costly frame causing a switch."""
    def __init__(self):
        self.window=[]
    def slow(self,seconds,expected):
        if not expected:return False
        self.window.append(seconds/expected)
        self.window=self.window[-30:]
        return len(self.window)==30 and min(statistics.median(self.window[:15]),
            statistics.median(self.window[15:]))>1.15


class Recorder:
    def __init__(self,root,cfg):
        self.root=root
        self.cfg=cfg
        self.guard=Guard()
        self.start=time.perf_counter()
    def begin(self):
        self.start=time.perf_counter()
    def finish(self,k):
        elapsed=time.perf_counter()-self.start
        engine=self.cfg.get('engine','legacy')
        with (self.root/'frames.csv').open('a') as f:
            f.write(f'{k},{elapsed:.6f},{engine}\n')
        refs=self.cfg.get('reference')
        if refs and not self.cfg.get('warned'):
            i=next(i for i,s in enumerate(self.cfg['shots']) if s['start']<=k<s['end'])
            if self.guard.slow(elapsed,refs[i]):
                self.cfg['warned']=True
                (self.root/'slow').write_text(str(k+1))
                if engine=='legacy' or k>=689:return False
                (self.root/'switch').write_text(str(k+1))
                return True
        return False


def timings(folder):
    data={}
    path=folder/'frames.csv'
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                k,t,source=line.split(',')
                if source=='reuse':continue
                data[int(k)]=float(t)
            except ValueError:continue
    return data


def sample():
    fields='temperature.gpu,clocks.current.graphics,power.draw,utilization.gpu,memory.used'
    line=subprocess.check_output(['nvidia-smi','--query-gpu='+fields,'--format=csv,noheader,nounits'],
        timeout=3,text=True,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).splitlines()[0]
    row={}
    for key,val in zip(('temp','mhz','watts','load','memory'),line.split(',')):
        try:row[key]=float(val)
        except ValueError:pass
    return row


class Monitor:
    def __init__(self,folder,live):
        self.folder=folder
        self.live=live
        self.stop=threading.Event()

    def watch(self):
        while not self.stop.is_set():
            try:
                row=sample()
                self.live(row)
                with (self.folder/'gpu.jsonl').open('a') as f:
                    f.write(json.dumps(dict(row,at=time.time()))+'\n')
            except (OSError,IndexError,ValueError,subprocess.SubprocessError):pass
            self.stop.wait(3)

    def __enter__(self):
        self.thread=threading.Thread(target=self.watch,daemon=True)
        self.thread.start()
        return self

    def __exit__(self,*args):
        self.stop.set()
        self.thread.join(4)


def summary(folder,plan,seconds,encoded):
    times=timings(folder)
    rows=[]
    path=folder/'gpu.jsonl'
    if path.exists():
        for line in path.read_text().splitlines():
            try:rows.append(json.loads(line))
            except ValueError:pass
    peaks={}
    for key in ('temp','mhz','watts','load','memory'):
        values=[r[key] for r in rows if key in r]
        if values:peaks[key]=max(values)
    result=dict(benchmarkSeconds=plan.get('benchmarkSeconds',0),seconds=round(seconds,2),encode=round(encoded,2),profile=plan.get('profile','ultra'),
        engine=plan['engine'],codec=plan['codec'],switch=plan.get('switch'),peaks=peaks,
        reused=plan.get('reused',0),measured=len(times),resumed=plan.get('resumed',False),slow=(folder/'slow').exists(),
        median=round(statistics.median(times.values()),3) if times else None,
        shots=[round(sum(t for k,t in times.items() if s['start']<=k<s['end']),2) for s in plan['shots']])
    if plan.get('profile')=='rtx':
        result.update(parallel=plan.get('parallel',False),trial=plan.get('trial','unavailable'))
    (folder/'report.json').write_text(json.dumps(result,indent=2))
    return result
