"""Fixed local scenes only. No remote scripts, paths or Blender files."""
import json, os, shutil, subprocess, time, tempfile, re, hashlib
from pathlib import Path

if __package__:
    from . import pro
else:
    import pro

BASE=Path(__file__).resolve().parent
PALETTES={'amber':'FF803B','mint':'29DBB0','rose':'FF507A'}

def blender():
    if exe:=shutil.which('blender'):
        return exe
    root=Path(os.getenv('ProgramFiles','C:/Program Files'))/'Blender Foundation'
    return next((str(p) for p in sorted(root.glob('Blender */blender.exe'),reverse=True)),None)

def stats():
    try:
        fields='name,memory.free,memory.total,utilization.gpu,temperature.gpu'
        line=subprocess.check_output(['nvidia-smi','--query-gpu='+fields,'--format=csv,noheader,nounits'],
            text=True,timeout=4,stderr=subprocess.DEVNULL).splitlines()[0]
        name,free,total,usage,temp=line.split(', ')
        return dict(name=name,free=int(free),total=int(total),usage=int(usage),temp=int(temp))
    except (OSError,ValueError,IndexError,subprocess.SubprocessError):
        return None

def settings(gpu,accent):
    info=stats() if gpu else None
    if gpu and (not info or info['free']<1400):
        raise ValueError('VRAM')
    rich=gpu and info['free']>=3500
    return dict(width=1080 if rich else 720,samples=6 if rich else 2,fps=24,
        gpu=gpu,accent=PALETTES[accent],shots=json.loads((BASE/'shots.json').read_text()))

def blender_env():
    env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ('KEY','SECRET','TOKEN','AUTH','PASSWORD'))}
    if root:=os.getenv('QV_ROOT'):
        base=Path(root)
        env.update(BLENDER_USER_CONFIG=str(base/'Blender/Config'),
                   BLENDER_USER_SCRIPTS=str(base/'Blender/Scripts'),
                   BLENDER_USER_DATAFILES=str(base/'Blender/Data'),
                   BLENDER_USER_RESOURCES=str(base/'Blender'),
                   BLENDER_USER_CACHE=str(base/'Cache/Blender'),
                   LOCALAPPDATA=str(base/'Cache'),APPDATA=str(base/'Blender'))
    return env


def ffmpeg():
    if os.getenv('QV_ROOT'):
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    encoder=shutil.which('ffmpeg')
    if not encoder:
        from imageio_ffmpeg import get_ffmpeg_exe
        encoder=get_ffmpeg_exe()
    return encoder


MODES=('ultra','balanced','turbo','pro')
FRAMES=[k for start in (68,165,267,428,522,675) for k in range(start,start+5)]
ENGINES=('legacy','cached','batch','adaptive','eevee')


def run_blender(folder,plan,control):
    plan.update(control=str(control))
    (folder/'plan.json').write_text(json.dumps(plan))
    with (folder/'render.log').open('a') as log:
        subprocess.run([blender(),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
                        '-P',str(BASE/'gravity.py'),'--',str(folder)],stdout=log,stderr=log,check=True,
                        env=blender_env())
    if (control/'stop').exists():
        raise InterruptedError()


def encode(folder,n,codec):
    out=folder/(codec+'.mp4')
    opts=['-c:v','libx264','-crf','16']
    if codec=='nvenc':
        opts=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','14','-b:v','0']
    subprocess.run([ffmpeg(),'-v','error','-nostdin','-y','-framerate','24','-i',str(folder/'%04d.jpg'),
        '-frames:v',str(n),'-an',*opts,'-maxrate','7000k','-bufsize','8000k',
        '-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
    return out


def identity(cfg):
    # Invalidate cached measurements after hardware, renderer or scene changes.
    files=[BASE/'gravity.py',BASE/'render.py',BASE/'pro.py',Path(blender()),Path(ffmpeg())]
    signature=[(str(p),p.stat().st_size,p.stat().st_mtime_ns) for p in files]
    return hashlib.sha256(json.dumps([signature,cfg,(stats() or {}).get('name')],sort_keys=True).encode()).hexdigest()


def pixels(folder):
    # Blender embeds timestamps in JPEG metadata. Hash decoded pixels only.
    return subprocess.check_output([ffmpeg(),'-nostdin','-v','error','-framerate','24',
        '-i',str(folder/'%04d.jpg'),'-pix_fmt','rgb24','-f','hash','-'])


def metric(source,candidate):
    # Compare each decoded frame with the same full-resolution JPEG input.
    args=['-framerate','24','-i',str(source/'%04d.jpg')]
    other=['-i',str(candidate)] if candidate.is_file() else ['-framerate','24','-i',str(candidate/'%04d.jpg')]
    log=subprocess.run([ffmpeg(),'-nostdin','-v','error',*args,*other,
        '-filter_complex','[0:v]format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]ssim=stats_file=-',
        '-f','null','-'],capture_output=True,check=True).stdout
    scores=[float(x) for x in re.findall(rb'All:([0-9.]+)',log)]
    if len(scores)!=len(FRAMES):
        raise ValueError('Incomplete comparison')
    return scores


def choose(rows,profile):
    if profile=='ultra':
        return 'legacy'
    engines=ENGINES if profile=='turbo' else ENGINES[:3]
    ref=rows['legacy']['seconds']
    viable=[]
    for k in engines:
        row=rows.get(k,{})
        if row.get('exact') or (profile=='turbo' and row.get('minimum',0)>=.999 and row.get('mean',0)>=.9995):
            if row['seconds']<.97*ref:viable.append(k)
    return min(viable,key=lambda k:rows[k]['seconds'],default='legacy')


def benchmark(folder,cfg,progress,*,automatic=False):
    began=time.perf_counter()
    profile='pro' if automatic else 'turbo'
    # Pro permits only exact Cycles output and the original x264 settings.
    engines=ENGINES[:3] if automatic else ENGINES
    rows={}
    refs=[]
    signature=identity(cfg)
    device=''
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        for engine in engines:
            if (folder/'stop').exists():
                raise InterruptedError()
            sub=Path(tmp)/engine
            sub.mkdir()
            progress(engine,sub)
            start=time.perf_counter()
            try:
                run_blender(sub,dict(cfg,frames=FRAMES,engine=engine),folder)
                seconds=time.perf_counter()-start
                with (folder/'benchmark.log').open('a') as log:
                    log.write(engine+' '+str(round(seconds,3))+'s\n')
                    for line in (sub/'render.log').read_text(errors='replace').splitlines():
                        if line.startswith('Studio GPU '):
                            log.write(line+'\n')
                            if engine=='legacy':device=line.removeprefix('Studio GPU ')[:150]
                # Use a dense test sequence for FFmpeg. Sparse source indices
                # never overlap 0..29.
                for i,k in enumerate(FRAMES):
                    (sub/f'{k:04}.jpg').rename(sub/f'{i:04}.jpg')
                if engine=='legacy':
                    reference=sub
                    baseline=pixels(reference)
                    refs=pro.reference(pro.timings(sub),cfg['shots'])
                identical=engine=='legacy' or pixels(sub)==baseline
                scores=[1]*len(FRAMES) if identical else metric(reference,sub)
                rows[engine]=dict(seconds=round(seconds,3),exact=identical,
                    minimum=min(scores),mean=sum(scores)/len(scores))
            except (ValueError,OSError,subprocess.CalledProcessError):
                if (folder/'stop').exists():raise InterruptedError()
                if (sub/'render.log').exists():
                    shutil.copyfile(sub/'render.log',folder/(engine+'-error.log'))
                if engine=='legacy':raise
                rows[engine]=dict(error=True)
        codecs={}
        use_nvenc=False
        if not automatic:
            selected=Path(tmp)/choose(rows,'turbo')
            measures={}
            for name in ['x264','nvenc']:
                if (folder/'stop').exists():raise InterruptedError()
                progress(name,selected)
                start=time.perf_counter()
                try:
                    out=encode(selected,len(FRAMES),name)
                    elapsed=time.perf_counter()-start
                    scores=measures[name]=metric(reference,out)
                    codecs[name]=dict(seconds=round(elapsed,3),minimum=min(scores),
                        mean=round(sum(scores)/len(scores),6))
                except (ValueError,OSError,subprocess.CalledProcessError):
                    codecs[name]=dict(error=True)
            x,n=codecs.values()
            use_nvenc=not (n.get('error') or x.get('error')) and n['seconds']<x['seconds'] and all(a>=b for a,b in zip(measures['nvenc'],measures['x264']))
        # Keep exact, full-resolution benchmark stills for the matching job only.
        bank=folder/'reuse'
        bank.mkdir(exist_ok=True)
        hashes={}
        for i,k in enumerate(FRAMES):
            raw=(reference/f'{i:04}.jpg').read_bytes()
            (bank/f'{k:04}.jpg').write_bytes(raw)
            hashes[str(k)]=hashlib.sha256(raw).hexdigest()
        (folder/'reuse.json').write_text(json.dumps(dict(signature=signature,hashes=hashes,times=pro.timings(reference))))
    result=dict(reference=refs,device=device,signature=signature,frames=len(FRAMES),rows=rows,codecs=codecs,
                automatic=automatic,elapsed=round(time.perf_counter()-began,2),
                engine=choose(rows,profile),codec='nvenc' if use_nvenc else 'x264')
    (folder/'benchmark.json').write_text(json.dumps(result,indent=2))
    return result


def reuse_frames(folder,bank,sig):
    if not bank:return 0
    count=0
    try:
        info=json.loads((bank/'reuse.json').read_text())
        if info['signature']!=sig:return 0
        for k in FRAMES:
            name=f'{k:04}.jpg'
            raw=(bank/'reuse'/name).read_bytes()
            if hashlib.sha256(raw).hexdigest()==info['hashes'][str(k)]:
                seconds=info.get('times',{}).get(str(k),0)
                (folder/name).write_bytes(raw)
                with (folder/'frames.csv').open('a') as f:
                    f.write(f'{k},{seconds:.6f},reuse\n')
                count+=1
    except (OSError,KeyError,ValueError):pass
    return count


def guarded_render(folder,plan,live):
    marker=folder/'switch'
    if not marker.exists():
        run_blender(folder,plan,folder)
    if marker.exists():
        plan.update(engine='legacy',codec='x264',switch=int(marker.read_text()),slow=True)
        (folder/'plan.json').write_text(json.dumps(plan))
        marker.unlink()
        live(dict(switch=plan['switch']))
        # Blender skips all complete JPEGs, including frames before the switch.
        run_blender(folder,plan,folder)


def render(folder,gpu,accent,profile='ultra',report=None,bank=None,history=None,live=lambda row:None):
    path=folder/'plan.json'
    if path.exists():
        plan=json.loads(path.read_text())
        plan.update(resumed=True)
        plan.setdefault('engine','legacy')
        plan.setdefault('codec','x264')
    else:
        plan=settings(gpu,accent)
        if gpu and plan['width']!=1080:raise ValueError('VRAM')
        engine,codec='legacy','x264'
        refs=history or []
        reused=0
        if gpu and profile!='ultra' and report and report['signature']==identity(plan):
            refs=history or report.get('reference',[])
            if len(refs)==len(plan['shots']):
                engine=choose(report['rows'],profile)
                if profile=='turbo':codec=report['codec']
                if profile=='pro':
                    reused=reuse_frames(folder,bank,report['signature'])
        if profile=='pro' and report and report.get('automatic'):
            if not reused and report['signature']!=identity(plan):
                raise ValueError('Benchmark configuration changed')
            plan['benchmarkSeconds']=report['elapsed']
        plan.update(engine=engine,codec=codec,profile=profile,reference=refs,reused=reused)
    start=time.perf_counter()
    guarded_render(folder,plan,live)
    elapsed=time.perf_counter()-start
    if len(list(folder.glob('????.jpg')))!=720:
        raise ValueError('Incomplete sequence')
    start=time.perf_counter()
    try:
        video=encode(folder,720,plan.get('codec','x264'))
    except subprocess.CalledProcessError:
        if plan.get('codec')!='nvenc':raise
        video=encode(folder,720,'x264')
        plan['codec']='x264'
        path.write_text(json.dumps(plan))
    if gpu:pro.summary(folder,plan,elapsed,time.perf_counter()-start)
    return video.replace(folder/'orbit.mp4')
