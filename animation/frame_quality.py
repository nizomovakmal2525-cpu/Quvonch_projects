"""Streaming visual checks on the decoded delivery, independent of the AI storyboard review."""
import json
import math
import subprocess
import numpy as np


def ranges(mask, minimum=1):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    for a,b in edges.reshape(-1,2):
        if b-a>=minimum:
            yield int(a),int(b)


def frames(path,w,h):
    # Pass through presentation order without allowing FFmpeg to synthesize missing frames.
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0',
         '-vf',f'scale={w}:{h}:flags=area','-vsync','0','-pix_fmt','rgb24','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as process:
        try:
            while raw:=process.stdout.read(w*h*3):
                if len(raw)!=w*h*3:
                    raise ValueError('Incomplete frame')
                yield np.frombuffer(raw,dtype=np.uint8).reshape(h,w,3)
            if process.wait():
                raise ValueError('Decode failure')
        finally:
            if process.poll() is None:
                process.kill()


def inspect(stream,count,fps,cuts,sync):
    """Range ends are exclusive. Keep only two images and scalar measurements."""
    if cuts[0]!=0 or cuts[-1]!=count or any(a>=b for a,b in zip(cuts,cuts[1:])):
        raise ValueError('Invalid shot boundaries')
    luma=np.zeros(count)
    motion=np.zeros(count)
    blank=np.zeros(count,dtype=bool)
    flash=np.zeros(count,dtype=bool)
    active=np.zeros(count,dtype=bool)
    accent=np.zeros(count,dtype=bool)
    for first,_,end in sync.get('groups',[]):
        active[sync['frames'][first]:end]=True
    mint=sync.get('captionStyle')=='mint'
    prev=older=None
    n=0
    for i,img in enumerate(stream):
        if i>=count:
            raise ValueError('Extra frame')
        h,w,_=img.shape
        # Measure the illustration separately, so moving captions cannot hide a freeze.
        y=.705 if h>w else .79
        core=img[int(h*.14):int(h*(y-.07)),w//16:-w//16].astype(np.int16)
        gray=(core[:,:,0]*3+core[:,:,1]*6+core[:,:,2])//10
        luma[i]=gray.mean()
        blank[i]=gray.std()<1.1
        if prev is not None:
            motion[i]=np.abs(core-prev).mean()
        if older is not None and min(motion[i-1],motion[i])>38:
            # Allow ordinary subject motion across the flash, but require the
            # surrounding frames to be much closer than either adjacent step.
            baseline=np.abs(core-older).mean()
            contrast=min(abs(luma[i-1]-luma[i-2]),abs(luma[i-1]-luma[i]))
            flash[i-1]=contrast>40 and baseline<min(24,.34*contrast)
        if active[i]:
            r,g,b=img[int(h*(y-.05)):int(h*(y+.05)),:].transpose(2,0,1)
            color=((g>178)&(r<155)&(b>100)) if mint else ((r>190)&(g>158)&(b<143))
            accent[i]=np.count_nonzero(color)>=3
        older,prev=prev,core
        n+=1
    if n!=count:
        raise ValueError('Missing frame')
    problems=[]
    def add(kind,start,end,hold=False):
        problems.append(dict(kind=kind,start=start,end=end,hold=hold))
    for start,end in ranges(blank):
        value=luma[start:end].mean()
        kind='black' if value<12 else 'white' if value>244 else 'flat'
        if kind!='flat' or end-start>=fps*.25:
            add(kind,start,end,end-start>=fps*.65)
    for start,end in ranges(flash & ~blank):
        add('flash',start,end,True)
    for start,end in ranges(active & ~accent):
        add('caption',start,end,end-start>=fps)
    scenes=[]
    for a,b in zip(cuts,cuts[1:]):
        delta=motion[a+1:b]
        for lo,hi in ranges(delta<.105,math.ceil(.85*fps)):
            if not blank[a+lo:a+hi+1].any():
                add('freeze',a+lo,a+hi+1,hi-lo>=fps*2)
        scenes.append(dict(start=a,end=b,motion=round(float(delta.mean()),2) if len(delta) else 0))
    problems.sort(key=lambda r:(not r['hold'],r['start']))
    for shot in scenes:
        shot['alerts']=sum(p['start']<shot['end'] and p['end']>shot['start'] for p in problems)
    return dict(frames=n,fps=fps,shots=scenes,issues=problems[:60],total=len(problems),
                held=any(p['hold'] for p in problems),captionFrames=int(active.sum()),
                colored=int(accent.sum()))


def scan(path,s,sync):
    fps=s['fps']
    count=round(fps*s['seconds'])
    w,h={'9:16':(216,384),'16:9':(384,216),'1:1':(288,288)}[s['ratio']]
    cuts=sync.get('boundaries',[0,count])
    report=inspect(frames(path,w,h),count,fps,cuts,sync)
    # Recheck short gaps in the full-size caption strip. Downsampling can erase
    # the colored interior of narrow glyphs. Bound the cost on corrupt inputs.
    gaps=[r for r in report['issues'] if r['kind']=='caption' and r['end']==r['start']+1]
    for gap in gaps[:6]:
        y=.705 if h>w else .79
        raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(gap['start']/fps),
            '-i',str(path),'-frames:v','1','-vf',f'crop=iw:ih*.1:0:ih*{y-.05}',
            '-pix_fmt','rgb24','-f','rawvideo','-'])
        r,g,b=np.frombuffer(raw,dtype=np.uint8).reshape(-1,3).T
        color=((g>190)&(r<145)&(b>100)) if sync.get('captionStyle')=='mint' else ((r>200)&(g>165)&(b<130))
        if np.count_nonzero(color)>15:
            report['colored']+=1
            report['issues'].remove(gap)
            report['total']-=1
            for shot in report['shots']:
                if shot['start']<=gap['start']<shot['end']:
                    shot['alerts']-=1
    # Check real timestamps too. Frame count alone can conceal a duplicated timestamp.
    pts=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)])
    times=np.array([float(x['best_effort_timestamp_time']) for x in json.loads(pts)['frames']])
    if len(times)!=count or not np.isfinite(times).all() or np.any(np.diff(times)<=0):
        raise ValueError('Invalid frame timing')
    error=np.abs(times-np.arange(count)/fps)
    report['timingMs']=round(float(error.max()*1000),3)
    if error.max()>.5/fps:
        bad=int(error.argmax())
        report['issues'].insert(0,dict(kind='timing',start=bad,end=bad+1,hold=True))
        report['total']+=1
        report['held']=True
    print(f"::notice::Frame QC {count} frames, {len(cuts)-1} shots, "
          f"accent {report['colored']}/{report['captionFrames']}, timing {report['timingMs']} ms, "
          f"alerts {report['total']}, hold {report['held']} {report['issues'][:4]}",flush=True)
    return report
