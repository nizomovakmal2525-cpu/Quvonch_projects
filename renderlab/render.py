"""Fixed local scenes only. No remote scripts, paths or Blender files."""
import json, os, shutil, subprocess
from pathlib import Path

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


def render(folder,gpu,accent):
    plan=folder/'plan.json'
    if not plan.exists():
        plan.write_text(json.dumps(settings(gpu,accent)))
    with (folder/'render.log').open('a') as log:
        subprocess.run([blender(),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
                        '-P',str(BASE/'gravity.py'),'--',str(folder)],stdout=log,stderr=log,check=True,
                        env=blender_env())
    if (folder/'stop').exists():
        raise InterruptedError()
    return encode(folder)

def encode(folder):
    if len(list(folder.glob('????.jpg')))!=720:
        raise ValueError('Incomplete sequence')
    out=folder/'orbit.mp4'
    encoder=ffmpeg()
    subprocess.run([encoder,'-v','error','-nostdin','-y','-framerate','24','-i',str(folder/'%04d.jpg'),
        '-frames:v','720','-an','-c:v','libx264','-crf','16','-maxrate','7000k','-bufsize','8000k',
        '-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
    return out


def ffmpeg():
    if os.getenv('QV_ROOT'):
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    encoder=shutil.which('ffmpeg')
    if not encoder:
        from imageio_ffmpeg import get_ffmpeg_exe
        encoder=get_ffmpeg_exe()
    return encoder
