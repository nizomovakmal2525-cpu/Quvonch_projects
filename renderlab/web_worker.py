"""One job per child so the Windows CPU cap also covers Blender and encoders."""
import os,json,sys,subprocess,shutil
from pathlib import Path
from dataclasses import replace
from resources import Monitor,ULTRA,cpu_limit
from render import BASE,blender,blender_env,ffmpeg
from web_queue import NAMES
import saturn

def prepare(d):
    movie=d/'screen.mp4'
    if not movie.exists():
        tmp=d/'normalized.tmp.mp4'
        log=d/'normalize.txt'
        subprocess.run([ffmpeg(),'-nostdin','-v','error','-y','-progress',str(log),'-protocol_whitelist','file',
            '-f','mov','-i',str(d/'source.mp4'),'-vf','fps=24,scale=trunc(iw/2)*2:trunc(ih/2)*2',
            '-c:v','libx264','-threads','3','-crf','10','-preset','veryfast','-g','24','-pix_fmt','yuv420p',
            '-an',str(tmp)],check=True)
        n=int([r[6:] for r in log.read_text().splitlines() if r.startswith('frame=')][-1])
        if not 30<=n<=24*3600:raise ValueError('Video uzunligi')
        (d/'count').write_text(str(n))
        tmp.replace(movie)
    (d/'times').write_text('[[0,1]]')
    return int((d/'count').read_text())

def main(kind,episode,d,engine='cycles'):
    mode=replace(ULTRA,name='Web Pro Max')
    settings=mode,cpu_limit(mode)
    if kind=='engines':
        import engine_test
        engine_test.run(d,mode)
    elif kind=='film':
        saturn.run(NAMES[episode-1],episode,settings,web=True,engine=engine)
    elif kind=='compare':
        shutil.copyfile(BASE/'1-times',d/'times')
        (d/'episode').write_text('1')
        (d/'frames').mkdir(exist_ok=True)
        with Monitor(d,mode), (d/'render.log').open('ab') as log:
            subprocess.run([blender(),'-b','-t',str(mode.threads()),'--factory-startup','--python-exit-code','1','-P',
                            str(BASE/'saturn_scene.py'),'--',str(d),'0','--compare'],env=blender_env(),stdout=log,stderr=log,check=True)
        if not (d/'comparison.json').is_file():raise RuntimeError('Test failed')
    else:
        saturn.run('Studio',settings=settings,web=True,engine=engine,stage=d,count=prepare(d))

if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]),Path(sys.argv[3]),*sys.argv[4:])
