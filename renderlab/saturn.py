"""One local, resumable Saturn master. No YouTube dispatch."""
import json,os,shutil,subprocess,time,uuid
from pathlib import Path
from resources import select,cpu_limit,Monitor
from agent import upload,dispatch,wait_for_import
from render import BASE,blender,blender_env,ffmpeg,Pipeline,video_args
N=7200

def valid(path):
    if not path.exists() or path.stat().st_size<1024:return False
    with path.open('rb') as fp:
        fp.seek(-2,2)
        return fp.read()==bytes([255,217])

def sync(folder,video,episode=None,stage=False):
    ticket=folder/'upload.json'
    job=json.loads(ticket.read_text()) if ticket.exists() else {}
    if job.get('ready'):
        print('Kutubxonaga yuklangan',job['id'])
        return
    if not job:
        uid=str(uuid.uuid4())
        header={'expedition':episode} if episode else None
        if stage:header=dict(stage=json.loads((folder/'title.json').read_text()),frames=int((folder/'count').read_text()))
        upload(uid,video,header)
        job={'id':uid}
        ticket.write_text(json.dumps(job))
    dispatch(job['id'],'saturn-import','mint')
    print('GitHub Actions orqali Long kutubxonasiga yuborildi',job['id'])
    wait_for_import(job['id'])
    job['ready']=True
    ticket.write_text(json.dumps(job))
    print('Tayyor. Long kutubxonasini yangilang.')

def run(name='Saturn',episode=None,settings=None,web=False,stage=None,count=N,engine='cycles'):
    assert engine in ('cycles','eevee')
    backend='EEVEE' if engine=='eevee' else 'OPTIX'
    N=count
    folder=stage or Path(os.environ['QV_ROOT'])/'Renders'/(name+('-EEVEE-v1' if engine=='eevee' else '-RTX-v1'))
    frames=folder/'frames'
    frames.mkdir(exist_ok=True,parents=True)
    if episode:
        from max_frames import inventory
        if (folder/'episode').exists() and (folder/'episode').read_text()!=str(episode):
            raise RuntimeError('Boshqa film papkasi. Kadrlar saqlandi.')
        if (folder/'times').exists() and (folder/'times').read_bytes()!=(BASE/f'{episode}-times').read_bytes():
            raise RuntimeError('Eski vaqtlar mos kelmadi. Kadrlar saqlandi.')
        (folder/'episode').write_text(str(episode))
        for asset in ['times','words.ass','voice.wav']:
            shutil.copyfile(BASE/f'{episode}-{asset}',BASE/asset)
    if not stage:shutil.copyfile(BASE/'times',folder/'times')
    final=folder/f'{name}-1080p.mp4'
    small=folder/f'{name}-Studio.mp4'
    os.chdir(BASE)
    if settings:mode,limiter=settings
    else:
        mode=select()
        limiter=cpu_limit(mode)
    threads=mode.threads()
    print(mode.name, 'CPU',str(mode.percent)+'%' if limiter=='job' else limiter)
    print(f'GPU {mode.warm} C: sekinlashadi, {mode.stop} C: pauza, {mode.resume} C: davom etadi')
    os.environ['OMP_NUM_THREADS']=str(threads)
    os.environ['QV_THREADS']=str(threads)
    def ff(*args):
        subprocess.run([ffmpeg(),'-hide_banner','-nostdin','-v','error','-y','-xerror','-filter_threads',str(threads),'-threads',str(threads),*map(str,args)],check=True)
    if not final.exists():
        if not blender():raise RuntimeError('Blender topilmadi')
        if not stage:ff('-f','lavfi','-i','color=size=320x180:rate=24','-vf','ass=words.ass','-frames:v','1','-f','null','-')
        if episode or stage:
            from max_frames import inventory,save
            existing=inventory(frames,N)
            start=next((i for i in range(N) if i not in existing),N)
            (folder/'max-encode.ready').unlink(missing_ok=True)
            print(f'Saqlangan {len(existing)} / {N}. Yangi kadrlar {N-len(existing)}.')
        else:
            start=next((i for i in range(N) if not valid(frames/f'{i:04}.jpg')),N)
            existing=set(range(start))
        if shutil.disk_usage(folder).free < (N-len(existing))*1500000+2200000000:
            raise RuntimeError('D diskda joy yetarli emas')
        print(mode.name,'/',backend,'/ 1920 x 1080 / 24 fps')
        print('Davom etish',start,'/',N)
        if web:save(folder/'web-live.json',dict(total=N,frames=len(existing)))
        then=time.monotonic()
        encoding={}
        pipe=Pipeline(frames,N,encoding.update)
        pipe.max_bytes=600000000
        pipe.filters=['-threads',str(threads),'-vf','null' if stage else 'ass=words.ass']
        monitor=Monitor(folder,mode)
        try:
            with monitor:
                if not (episode or stage) or start==N:pipe.thread.start()
                if start<N:
                    with (folder/'render.log').open('ab') as log:
                        with subprocess.Popen([blender(),'-b','-t',str(threads),'--factory-startup','--python-exit-code','1',
                             '-P',str(BASE/('stage_scene.py' if stage else 'saturn_scene.py')),'--',str(folder),str(start)]+(['--eevee'] if engine=='eevee' else []),
                             env=blender_env(),stdout=log,stderr=log) as proc:
                            try:
                                i=start
                                began=None
                                initial=0
                                selected='sinov'
                                next_live=time.monotonic()
                                while proc.poll() is None:
                                    if monitor.error:raise monitor.error
                                    while i<N and valid(frames/f'{i:04}.jpg'):i+=1
                                    if (episode or stage) and pipe.thread.ident is None and (folder/'max-encode.ready').exists():
                                        selected=(folder/'max-encode.ready').read_text()
                                        print('\nMax tanlovi:',selected)
                                        pipe.thread.start()
                                        began=time.monotonic()
                                        initial=i
                                    if (episode or stage) and began and i>initial:
                                        now=time.monotonic()
                                        new=i-initial-sum(initial<=old<i for old in existing)
                                        speed=(now-began)/max(new,1)
                                        left=N-i-sum(old>=i for old in existing)
                                        eta=round(speed*left/60)
                                        print(f'Kadr {N-left}/{N}  {speed:.2f} s/kadr  ~{eta} min  {monitor.message}  ',end='\r',flush=True)
                                        if web:
                                            save(folder/'web-live.json',dict(frames=N-left,total=N,seconds=round(speed,2),eta=eta,mode=selected))
                                        if now>=next_live:
                                            next_live=now+10
                                            with (folder/'max-live.jsonl').open('a') as trace:
                                                trace.write(json.dumps(dict(time=time.time(),mode=selected,complete=N-left,remainingMinutes=eta,
                                                    secondsPerFrame=speed,gpu=monitor.message,encoding=encoding.copy()))+'\n')
                                    else:
                                        print(f'Kadr {i}/{N}   {int(time.monotonic()-then)} s   {monitor.message}   ',end='\r',flush=True)
                                    time.sleep(2)
                            except BaseException:
                                proc.terminate()
                                raise
                            if proc.returncode:raise RuntimeError(backend+' / Blender: '+str(folder/'render.log'))
            if pipe.thread.ident is None:pipe.thread.start()
            if not all(valid(frames/f'{i:04}.jpg') for i in range(N)):raise RuntimeError('Kadrlar yetishmayapti')
        except BaseException:
            if pipe.thread.ident is not None:pipe.finish(abort=True)
            raise
        print(f'{N}/{N}')
        parallel=pipe.finish()
        if not parallel:
            print('MP4 qayta kodlanmoqda')
            ff('-framerate','24','-i',frames/'%04d.jpg',*pipe.filters,*video_args('stream',N,pipe.output))
        temp=folder/'master.tmp.mp4'
        ff('-i',pipe.output,'-i',folder/'source.mp4' if stage else BASE/'voice.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-ar','44100',
           '-movflags','+faststart','-af','apad','-t',str(N/24),temp)
        ff('-i',temp,'-map','0:v','-map','0:a','-f','null','-')
        temp.replace(final)
        (folder/'report.json').write_text(json.dumps(dict(frames=N,profile=mode.name,backend=backend if start<N else 'cached',
            cpuLimit=mode.percent,limiter=limiter,threads=threads,peakGPU=monitor.load,peakTemp=monitor.peak,coolingPauses=monitor.pauses,
            resumedAt=start,retained=len(existing),elapsed=time.monotonic()-then,parallel=parallel,codec=pipe.codec if parallel else 'x264',
            nvencTrial=pipe.trial),indent=2))
    if web:
        from max_frames import save
        save(folder/'web-live.json',dict(total=N,frames=N))
        (folder/'web.sync').touch()
    print('Asl video:',final)
    if not small.exists():
        tmp=folder/'studio.tmp.mp4'
        rate=min(1350,int(438000/(N/24))-128)
        if rate<100:raise ValueError('Studio fayl hajmi')
        ff('-i',final,'-vf','scale=if(gt(iw\\,ih)\\,1280\\,720):if(gt(iw\\,ih)\\,720\\,1280):flags=lanczos','-c:v','libx264','-threads',str(threads),'-preset','fast','-crf','17',
           '-maxrate',f'{rate}k','-bufsize','1900k','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',tmp)
        if tmp.stat().st_size>60000000:raise RuntimeError('Studio fayl hajmi')
        tmp.replace(small)
    sync(folder,small,episode,bool(stage))

if __name__=='__main__':
    run()
