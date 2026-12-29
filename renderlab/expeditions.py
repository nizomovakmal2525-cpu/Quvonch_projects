"""One owner-only queue. Retry sync on relaunch without re-rendering completed videos."""
from resources import ULTRA,cpu_limit
from dataclasses import replace
from saturn import run
from pathlib import Path
import os,traceback
names=['Venus','Eclipse','Twins','Ocean','Spin']
if __name__=='__main__':
    mode=replace(ULTRA,name='Ultra RTX Max')
    limits=(mode,cpu_limit(mode))
    failed=[]
    for n,name in enumerate(names,1):
        print(f'[{n}/5] {name} / Ultra RTX Max')
        try:
            run(name,n,limits)
        except Exception:
            traceback.print_exc()
            folder=Path(os.environ['QV_ROOT'])/'Renders'/f'{name}-RTX-v1'
            if not (folder/f'{name}-1080p.mp4').exists():raise
            print('Asl MP4 tayyor. Kutubxona uchun shu dasturni qayta oching.')
            failed.append(name)
    if failed:raise RuntimeError('Qayta yuborish kerak: '+', '.join(failed))
    print('Beshta video tayyor. Long kutubxonasini oching.')
