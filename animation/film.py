"""Render a five-beat storyboard using the Studio character, voice and scene toolkit."""
import json
import math
import subprocess
import wave
from pathlib import Path
from bisect import bisect_right
import numpy as np
import cairocffi as ca
import art as a
from animation import styles
from atlas import movie as m

MOTIONS=['orbit','fall','multiply','wave','compare','race','grow','lift','pendulum','freeze']
SIZES={'9:16':(720,1280),'16:9':(1280,720),'1:1':(720,720)}

def dimensions(s):
    return tuple(v*s['quality']//720 for v in SIZES[s['ratio']])

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))

def soundtrack(folder,source,s,text,scenes=None):
    hz=22050
    seconds=s['seconds']
    duration=float(probe(source)['format']['duration'])
    tempo=duration/(seconds-1.1)
    if not .63<=tempo<=1.55:
        raise ValueError('voice_length')
    samples=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(source),'-af',
        f'atempo={tempo:.7f},aresample={hz}','-ac','1','-f','s16le','-'])
    data=np.frombuffer(samples,dtype='<i2').astype(float)
    if not len(data) or np.std(data)<25 or len(data)>hz*(seconds-.28):
        raise ValueError('voice')
    data*=.78/np.max(abs(data))
    words=text.split()
    # Follow syllable weights and snap word boundaries to nearby low-energy frames.
    weights=np.array([max(2,len(w)**.8)+(2 if w[-1] in '.?!,' else 0) for w in words])
    starts=np.cumsum(weights)-weights
    starts*=len(data)/hz/weights.sum()
    hop=220
    levels=np.abs(data[:len(data)//hop*hop].reshape(-1,hop)).mean(axis=1)
    for i in range(1,len(starts)):
        x=starts[i]*hz/hop
        options=np.arange(max(0,int(x)-9),min(len(levels),int(x)+10))
        if len(options):
            starts[i]=max(starts[i-1]+.035,options[np.argmin(levels[options]/.07+((options-x)/8)**2)]*hop/hz)
    if len(starts)!=len(words) or not np.all(np.diff(starts)>0) or starts[-1]>=len(data)/hz:
        raise ValueError('caption timing')
    starts+=.25
    audio=np.zeros(seconds*hz)
    audio[hz//4:hz//4+len(data)]=data
    def note(at,f,length,amp,slide=0):
        start=int(at*hz)
        part=audio[start:start+int(length*hz)]
        t=np.arange(len(part))/hz
        part+=amp*np.sin(math.tau*(f*t+slide*t*t))*np.exp(-4*t/length)*np.minimum(1,t*100)
    if s['music']:
        for i,at in enumerate(np.arange(0,seconds,.39)):
            note(at,[196,293.66,392,440,174.61,261.63,349.23,392][i%8],1.2,.036)
            if i%4==0:note(at,[98,87.3,65.4,73.4][i//4%4],1.4,.06)
    n=len(scenes or []) or 5
    groups=[x.split() for x in text.splitlines() if x.strip()]
    boundaries=(np.cumsum([len(x) for x in groups])[:-1] if len(groups)==n
                else [len(words)*i//n for i in range(1,n)])
    cuts=[0]+[starts[i] for i in boundaries]+[seconds]
    if s['effects']:
        for i,at in enumerate(cuts[:-1]):
            freq={'scale':210,'stick':160,'blueprint':98,'wave':275,'micro':452}.get(s.get('style'),130)
            note(at,freq+i*12,.38,.105,390)
            if s.get('style')=='blueprint':
                for z in range(5):
                    note(at+.4+z*.21,700-66*z,.065,.055,-300)
            if s.get('style')=='micro':
                for z in range(4):
                    note(at+.31+z*.16,480+z*160,.13,.042,950)
            if s.get('style')=='wave':
                note(at+.38,220,.85,.056,0)
                note(at+.38,223,.85,.056,0)
            if s.get('style')=='scale':
                note(at+.5,92,1.4,.08,-30)
            if s.get('style')=='stick':
                note(at+.38,155,.32,.09,980)
            note(at+.11,587+i*55,.32,.06,-150)
    audio[-(hz//4):]*=np.linspace(1,0,hz//4)
    with wave.open(str(folder/'mix.wav'),'wb') as out:
        out.setparams((1,2,hz,0,'NONE',''))
        out.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
    return starts,cuts

def action(scene,p,t,accent):
    mode=scene['motion']
    def draw(x,y,size,angle=0):
        m.sprite(scene['symbol'],x,y,size,angle)
    a.pen.save()
    a.pen.translate(360,620)
    zoom=1+.06*math.sin(p*math.pi)
    a.pen.scale(zoom,zoom)
    a.pen.translate(-360,-620)
    q=t*1.7
    x=400+26*math.cos(q)
    y=570+21*math.sin(q)
    a.glow(x,y,198,accent,.24)
    if mode=='orbit':
        a.planet(380,615,129,t)
        for i in range(32):
            theta=q-i*.048
            a.circle(380+225*math.cos(theta),615+167*math.sin(theta),4,accent,1-i/32)
        draw(380+225*math.cos(q),615+167*math.sin(q),91,q*.4)
    elif mode=='fall':
        u=(p*3)%1
        a.line([(260,832),(610,832)],7,accent)
        draw(420,451+322*(2*u-1)**2,111,t)
    elif mode=='multiply':
        count=2**min(5,int(p*6))
        for i in range(count):
            col=math.ceil(math.sqrt(count))
            draw(409+(i%col-(col-1)/2)*390/col,604+(i//col-(math.ceil(count/col)-1)/2)*358/col,305/col,.15*math.sin(q+i))
    elif mode=='wave':
        for i in range(4):
            a.line([(k,679+i*20+49*math.sin(k/56-q-i*.45)) for k in range(18,705,6)],5,accent,.88-i*.16)
        draw(390,583+49*math.sin(390/56-q),146,.31*math.cos(390/56-q))
    elif mode=='compare':
        draw(252,572,119)
        draw(513,572,130+95*p)
        m.arrow(308,738,163,0,accent)
    elif mode=='race':
        for i in range(8):
            xx=690-(t*300+71*i)%585
            a.line([(xx,465+i*46),(xx-65,465+i*46)],4,accent,.34)
        draw(147+424*p,542,153)
    elif mode=='pendulum':
        angle=.9*math.cos(2.6*t)
        xx=365+291*math.sin(angle)
        yy=418+291*math.cos(angle)
        a.line([(365,418),(xx,yy)],5,accent)
        a.circle(365,418,11,a.WHITE)
        draw(xx,yy,102,angle)
    elif mode=='lift':
        draw(x,749-295*p,155)
        m.arrow(567,714,0,-224,accent)
    elif mode=='freeze':
        draw(205+350*min(.6,p),590,147,min(t,1))
        if p>.35:
            for xx in [367,410]:a.box(xx,721,24,67,accent)
    else:
        draw(x,y,73+185*p,.16*math.sin(q))
    a.actor(108+65*p if mode!='race' else 115+325*p,875,.78,t,
            'run' if mode=='race' else 'walk' if p<.32 else 'shock' if p<.74 else 'wave')
    a.pen.restore()

def render(folder,source,s,plan,progress=lambda n:None):
    folder=Path(folder)
    words=plan['script'].split()
    starts,cuts=soundtrack(folder,source,s,plan['script'],plan['scenes'])
    n=len(plan['scenes'])
    style=s.get('style','classic')
    w,h=dimensions(s)
    fps=s['fps']
    frames=s['seconds']*fps
    vertical=w<h
    landscape=w>h
    width,height=SIZES[s['ratio']]
    image=ca.ImageSurface(ca.FORMAT_RGB24,w,h)
    m.context(image)
    captions=m.caps(words)
    out=folder/'film.mp4'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0',
         '-i',str(folder/'mix.wav'),'-map_metadata','-1','-c:v','libx264','-preset','veryfast','-crf','20',
         '-maxrate','1850k' if s['seconds']>59 else '4200k','-bufsize','6000k','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-movflags','+faststart',str(out)]
    last=-1
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for k in range(frames):
            now=k/fps
            j=min(n-1,bisect_right(cuts,now)-1)
            t=now-cuts[j]
            p=t/max(.001,cuts[j+1]-cuts[j])
            scene=plan['scenes'][j]
            if j!=last:
                progress(j)
                if style=='classic':
                    accent=[m.MINT,a.GOLD,a.BLUE,'ffab89','bfb1ff'][j%5]
                    bg=m.background({'space':8,'city':1,'nature':15}.get(scene['setting'],8),j%5,
                                    ['493064','164863','6b3040','17565b','352e66'][j%5])
                last=j
            m.context(image)
            c=a.pen
            c.scale(w/width,h/height)
            if style!='classic':
                accent=styles.draw(style,scene,j,t,p,width,height,plan.get('custom',False))
                if landscape and plan.get("custom") and style in ("blueprint","wave"):
                    styles.annotation(style,j,t,p)
            else:
                c.save()
                c.scale(width/720,height/1280)
                c.set_source_surface(bg)
                c.paint()
                c.restore()
                c.save()
                if landscape:c.translate(520,-250)
                elif not vertical:
                    c.translate(73,-237)
                    c.scale(.80,.80)
                action(scene,p,t,accent)
                c.restore()
            x=width/2 if not landscape else 270
            top=165 if vertical else 254 if landscape else 64
            a.label(x,top,scene['label'].upper(),35 if vertical else 28,accent,463 if landscape else 614)
            parts=plan['title'].upper().split()
            br=min(range(1,len(parts)),key=lambda i:abs(len(' '.join(parts[:i]))-len(' '.join(parts[i:]))),default=1)
            for l,part in enumerate([parts[:br],parts[br:]]):
                a.label(x,top+(l+1)*(55 if vertical else 43),' '.join(part),49 if vertical else 37,a.WHITE,473 if landscape else 629)
            bar=450/n
            for ii in range(n):
                xx=x-221+bar*ii
                yy=top+(149 if vertical else 107)
                a.box(xx,yy,(bar-8),4,a.WHITE,.26)
                if ii<=j:a.box(xx,yy,(bar-8)*(p if ii==j else 1),4,accent)
            if s['subtitles']:
                idx=max(0,bisect_right(starts,now)-1)
                group=captions[idx]
                span=sum(v[2] for v in group)+14*(len(group)-1)
                if span>640:raise ValueError('subtitle')
                xx=(width-span)/2
                yy=1030 if vertical else 648
                a.box(xx-15,yy-51,span+30,72,a.INK,.84)
                for ix,word,size in group:
                    lift=6*math.sin(math.pi*min(1,max(0,(now-starts[ix])*4))) if ix==idx else 0
                    a.label(xx+size/2,yy-lift,word,44,accent if ix==idx else a.WHITE,size)
                    xx+=size+14
            if t<.15:a.box(0,0,width,height,a.WHITE,.10*(1-t/.15))
            encoder.stdin.write(image.get_data())
        encoder.stdin.close()
        if encoder.wait():raise ValueError('encode')
    return out

def verify(out,s):
    info=probe(out)
    video=next(r for r in info['streams'] if r['codec_type']=='video')
    audio=next(r for r in info['streams'] if r['codec_type']=='audio')
    if (video['width'],video['height'])!=dimensions(s) or video['codec_name']!='h264' or audio['codec_name']!='aac':
        raise ValueError('format')
    if abs(float(info['format']['duration'])-s['seconds'])>.12 or int(video['nb_frames'])!=s['fps']*s['seconds']:
        raise ValueError('duration')
    report=subprocess.run(['ffmpeg','-nostdin','-xerror','-i',str(out),'-vf','blackdetect=d=0.35:pix_th=0.04',
           '-af','volumedetect','-f','null','-'],capture_output=True,check=True).stderr
    if b'black_start:' in report or b'max_volume: -inf' in report:raise ValueError('black')
    poster=out.with_suffix('.jpg')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','1','-i',str(out),'-vf','scale=480:-2','-frames:v','1',str(poster)],check=True)
    return poster
