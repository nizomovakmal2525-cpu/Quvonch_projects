"""Original procedural Foley. Timing comes from the same clock as the animation."""
import json
import math
import re
import subprocess

import numpy as np

PROFILES={'gentle':.63,'balanced':1.,'cinema':1.32}
RULES={
    'thunder':'thunder|lightning|storm|momaqaldiroq|гром',
    'rain':'rain|rainfall|raindrops|yomg.ir|дождь',
    'bird':'bird|birds|chirp|songbird|qush|птица',
    'leaf':'leaf|leaves|rustle|barg|листья',
    'wind':'wind|breeze|gust|shamol|ветер',
    'river':'stream|river|brook|daryo|река',
    'wave':'ocean|waves|sea|surf|dengiz|море',
    'drop':'drip|drop|droplet|splash|tomchi|капля',
    'foot':'steps|footsteps|walking|walk|qadam|шаги',
    'paper':'paper|letter|page|book|xat|kitob|бумага',
    'tick':'clock|watch|tick|ticking|soat|часы',
    'pulse':'pulse|heartbeat|heart|yurak|сердце',
    'impact':'crash|break|hit|slam|impact|zarba|удар',
    'air':'fly|flight|rush|speed|fast|tezlik|скорость',
    'rise':'rise|climb|lift|upward|ko.tarilish|подъём',
}
KINDS=(*RULES,'quiet')


def choose(scene,row,words,focus):
    override=scene.get('sound')
    if override in KINDS:
        return override
    for text in (focus,' '.join(words),row.get('subject',''),row.get('hero','')):
        for name,pattern in RULES.items():
            if re.search(r'\b(?:'+pattern+r')\b',text,re.I):
                return name
    cue=row.get('cue')
    return cue if cue in KINDS else {'race':'air','lift':'rise','freeze':'tick','fall':'impact'}.get(scene.get('motion'),'quiet')


def foley(kind,hz,seed):
    """Shape separate bands of noise and transient resonances, without audio assets."""
    rng=np.random.default_rng(seed)
    length={'wind':2.8,'thunder':2.7,'rain':2.9,'wave':2.7,'river':2.6,
            'leaf':1.55,'bird':1.28,'drop':.68,'impact':.64,'air':.85,'paper':.74}.get(kind,1.15)
    t=np.arange(round(length*hz))/hz
    out=np.zeros_like(t)
    if kind=='quiet':
        return out

    def band(lo,hi):
        f=np.fft.rfftfreq(len(t),1/hz)
        weight=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**4)
        noise=np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)))*weight,n=len(t))
        return noise/(np.std(noise)+1e-9)

    def strike(at,freq,decay,gain=1,sweep=0):
        i=int(hz*at)
        u=t[:len(out[i:i+int(hz*decay*6)])]
        out[i:i+len(u)]+=gain*np.minimum(1,u*850)*np.exp(-u/decay)*np.sin(
            math.tau*(freq*u+sweep*u*u/2))

    if kind in ('rain','river','drop'):
        if kind=='rain':
            out+=.43*band(1600,7200)+.28*band(350,1700)
        elif kind=='river':
            out+=.64*band(175,1040)+.16*band(1300,4400)
        for _ in range({'drop':4,'river':90,'rain':190}[kind]):
            start=rng.uniform(.005,length-.1) if kind!='drop' else rng.choice([.01,.22,.38])
            strike(start,rng.uniform(480,1750),rng.uniform(.009,.046),rng.uniform(.3,1.6),7800)
    elif kind in ('wind','wave','air','rise'):
        swell=np.sin(math.pi*t/length)**1.7
        out+=(band(80,580)+.3*band(530,2000))*swell
        if kind=='wave':
            out+=band(1280,5200)*np.sin(math.pi*(t/length)**1.7)**2*.75
        if kind=='rise':
            out+=swell*np.sin(math.tau*(130*t+310*t*t))
        if kind=='wind':
            out*=.84+.16*np.sin(9*t+np.cos(3*t))
    elif kind=='thunder':
        out+=band(42,165)*np.exp(-t*.94)*(1+.3*np.sin(19*t))
        out+=band(220,3200)*np.exp(-t*14)*.48
        strike(.019,127,.19,1,-88)
        out+=np.roll(out,int(.31*hz))*.34
    elif kind in ('paper','leaf'):
        for _ in range(3 if kind=='paper' else 16):
            out+=band(790,6500)*np.exp(-((t-rng.uniform(0,length))/rng.uniform(.018,.11))**2)
    elif kind=='bird':
        for start,freq,slope in ((.02,2450,6200),(.23,3210,-5700),(.76,2650,4500)):
            u=np.maximum(0,t-start)
            out+=np.sin(math.tau*(freq*u+slope*u*u/2+1.6*np.sin(u*41)))*np.sin(math.pi*np.minimum(1,u/.165))**2
    elif kind in ('foot','impact','pulse','tick'):
        for i,at in enumerate({'foot':[0,.38,.77],'impact':[0],'pulse':[0,.19,.79,.97],'tick':[0,.5,1]}[kind]):
            if kind=='tick':
                strike(at,1550+i%2*540,.016)
                strike(at,730,.032,.55)
            else:
                strike(at,129-i%2*21,.085,1,-138)
                if kind!='pulse':
                    out+=band(180,2100 if kind=='impact' else 760)*np.exp(-((t-at-.029)/.033)**2)*.63
    else:
        raise ValueError(kind)
    out*=np.clip(t/.006,0,1)*np.clip((length-t)/.18,0,1)
    return out/max(np.max(np.abs(out)),1e-8)


def duck(voice,hz):
    # 10 ms RMS windows, look ahead 30 ms, then gradually release over pauses.
    block=round(hz*.01)
    frames=np.pad(voice,(0,-len(voice)%block)).reshape(-1,block)
    activity=np.clip(np.sqrt(np.mean(frames**2,axis=1))/.039,0,1)
    for i in range(len(activity)-2,-1,-1):
        activity[i]=max(activity[i],activity[i+1]*.76)
    for i in range(1,len(activity)):
        activity[i]=max(activity[i],activity[i-1]*.956)
    return np.interp(np.arange(len(voice))/block, np.arange(len(activity)),activity)


def mix(voice,music,hz,words,clock,scenes,rows,profile):
    events=[]
    fx=np.zeros((len(voice),2),dtype=np.float32)
    for i,(a,b) in enumerate(zip(clock.edges,clock.edges[1:])):
        idx=clock.focus[i]
        kind=choose(scenes[i],rows[i] if rows else {},words[a:b],words[idx])
        at=clock.frames[idx]
        events.append(dict(kind=kind,frame=at,word=idx))
        if kind=='quiet':
            continue
        sound=foley(kind,hz,417+i)
        start=round(hz*at/clock.fps)
        stop=min(len(fx),round(hz*clock.boundaries[i+1]/clock.fps)+hz//6,start+len(sound))
        sound=sound[:stop-start]
        fade=min(len(sound),round(hz*.11))
        sound[-fade:]*=np.linspace(1,0,fade)
        pan=np.linspace(-.25,.25,len(sound))*(1 if i%2 else -1)
        gain=min(.18,.035/(np.sqrt(np.mean(sound**2))+1e-8))*PROFILES[profile]
        for j,side in enumerate((-1,1)):
            fx[start:stop,j]+=sound*gain*np.sqrt(1+side*pan)
    activity=duck(voice,hz)
    fx*=(1-.55*activity[:,None])
    bed=music*(1-.50*activity)
    combined=(voice+bed)[:,None]+fx
    peak=float(np.max(np.abs(combined)))
    combined*=min(1,.80/max(peak,1e-8))
    return combined,dict(profile=profile,events=events)


def measure(path):
    # EBU R128 integrated loudness and oversampled true peak, after AAC encoding.
    proc=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-vn','-af',
                         'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],
                        stderr=subprocess.PIPE,text=True,check=True)
    metrics=json.loads(proc.stderr[proc.stderr.rfind('{'):proc.stderr.rfind('}')+1])
    return float(metrics['input_i']),float(metrics['input_tp'])
