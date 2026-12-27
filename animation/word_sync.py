"""Convert absolute speech onsets to one animation clock, shared by Cairo and Canvas."""
from bisect import bisect_right
import math
import re


def token(word):
    return re.sub(r'[^\w]', '', word.casefold())


class Clock:
    def __init__(self, words, starts, cuts, edges, scenes, settings):
        self.fps=settings['fps']
        self.cuts=cuts
        self.edges=edges
        self.frames=[math.ceil(float(t)*self.fps-1e-8) for t in starts]
        if (len(words)!=len(self.frames) or len(cuts)!=len(edges) or len(scenes)+1!=len(edges)
                or edges[0]!=0 or edges[-1]!=len(words) or self.frames[-1]>=round(cuts[-1]*self.fps)):
            raise ValueError('Invalid speech track')
        # When two words land in one frame, preserve order without shifting a scene boundary.
        self.boundaries=[0]+[self.frames[i] for i in edges[1:-1]]+[round(cuts[-1]*self.fps)]
        self.focus=[]
        for j,scene in enumerate(scenes):
            a,b=edges[j:j+2]
            if b<=a or self.boundaries[j+1]-self.boundaries[j]<b-a:
                raise ValueError('Speech too dense for frame rate')
            for i in range(a,b):
                low=self.frames[i-1]+1 if i>a else self.boundaries[j]
                self.frames[i]=max(low,min(self.frames[i],self.boundaries[j+1]-(b-i)))
            center=(a+b-1)/2
            cue=token(scene.get('cueWord',''))
            labels={token(x) for x in scene['label'].split() if len(token(x))>2}
            def rank(i):
                w=token(words[i])
                return (bool(cue and w==cue),w in labels,len(w)>3,-abs(i-center))
            self.focus.append(max(range(a,b),key=rank))
        self.report=dict(boundaries=self.boundaries,fps=self.fps,frames=self.frames,focus=self.focus,
                         maxMs=round(max(abs(f/self.fps-t) for f,t in zip(self.frames,starts))*1000,2),
                         **settings.get('_alignment',dict(source='estimate',matched=0)))

    def at(self,k):
        j=bisect_right(self.boundaries,k)-1
        a,b=self.edges[j:j+2]
        first,last=self.boundaries[j:j+2]
        i=bisect_right(self.frames,k,a,b)-1
        focus=self.focus[j]
        if i<a:
            return j,0.,dict(index=-1,phase=0,hit=(k-self.frames[focus])/self.fps)
        end=self.frames[i+1] if i+1<b else last
        phase=(k-self.frames[i])/(end-self.frames[i])
        # Each onset advances one beat. Ease the beat, but leave ambient time continuous.
        x=i-a+phase*(.55+.45*phase*(3-2*phase))
        pivot=focus-a
        u=x/(b-a)
        if 0<pivot<b-a-1:
            # Strongest action crosses its midpoint exactly on the cue word.
            u=.5*x/pivot if x<=pivot else .5+.5*(x-pivot)/(b-a-pivot)
        return j,u,dict(index=i-a,phase=phase,hit=(k-self.frames[focus])/self.fps)


def verify_sample(path, report):
    """Measure actual encoded changes, separately for animation and subtitle regions."""
    import subprocess
    import numpy as np
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf','scale=180:320',
                                 '-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,320,180,3)
    idx=report['frames']
    if len(frames)!=30*report['fps'] or not 0<idx[0]<=idx[-1]<len(frames):
        raise ValueError('Sample frame range')
    diff=np.abs(frames[idx].astype('int16')-frames[np.array(idx)-1])
    def changed(top,bottom):
        return int(((diff[:,top:bottom]>10).sum(axis=(1,2,3))>=5).sum())
    band=(210,242) if report.get('groups') else (248,320)
    report.update(moving=changed(44,band[0]),captionChanges=changed(*band))
    print(f"::notice::Word sync {report['source']} {report['matched']}/{len(idx)} · "
          f"frame rounding max {report['maxMs']} ms · {len(frames)} frames · "
          f"visual changes {report['moving']} · caption changes {report['captionChanges']}",flush=True)
