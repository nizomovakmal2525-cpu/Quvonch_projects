"""Render a speech-paced storyboard using the Studio character, voice and scene toolkit."""
import json
import re
import math
import subprocess
import wave
from pathlib import Path
from bisect import bisect_right
import numpy as np
import cairocffi as ca
import art as a
from animation import styles, word_sync
from atlas import movie as m

MOTIONS=['orbit','fall','multiply','wave','compare','race','grow','lift','pendulum','freeze']
SIZES={'9:16':(720,1280),'16:9':(1280,720),'1:1':(720,720)}

def dimensions(s):
    return tuple(v*s['quality']//720 for v in SIZES[s['ratio']])

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))

def align_english(samples,words,info=None):
    """Force the known script onto Bella's actual speech, including pauses."""
    from pocketsphinx import Decoder
    decoder=Decoder(lm=None,loglevel='FATAL')
    for word,phones in [('cilia','S IH L IY AH'),('eardrum','IH R D R AH M')]:
        if not decoder.lookup_word(word):
            decoder.add_word(word,phones)
    tokens=[re.sub("[^a-z']","",w.lower().replace("’","'")) for w in words]
    known=[i for i,w in enumerate(tokens) if w and decoder.lookup_word(w)]
    if len(known)<len(words)*.85:
        return None
    pcm=subprocess.check_output(['ffmpeg','-v','error','-f','s16le','-ar','22050','-i','-',
                                 '-ar','16000','-f','s16le','-'],input=samples)
    decoder.set_align_text(' '.join(tokens[i] for i in known))
    decoder.start_utt()
    decoder.process_raw(pcm,False,True)
    decoder.end_utt()
    frames=[seg.start_frame/100 for seg in decoder.seg() if not seg.word.startswith(('<','['))]
    if len(frames)!=len(known) or not frames:
        return None
    duration=len(samples)/44100
    starts=np.interp(np.arange(len(words)),[-1,*known,len(words)],[0,*frames,duration])
    if np.all(np.diff(starts)>0) and starts[-1]<duration and duration-starts[-1]<3:
        if info is not None:
            info.update(source='speech',matched=len(known))
        return starts


def word_boundaries(text,n):
    """One segmentation for both narration timing and illustration selection."""
    words=text.split()
    if n<1 or len(words)<n:
        raise ValueError('Too few words for storyboard')
    paragraphs=[x.split() for x in text.splitlines() if x.strip()]
    if len(paragraphs)==n:
        return np.cumsum([len(x) for x in paragraphs])[:-1].tolist()
    ends=[i for i in range(1,len(words)) if words[i-1][-1] in '.!?']
    boundaries=[]
    for j in range(1,n):
        target=len(words)*j//n
        first=boundaries[-1]+1 if boundaries else 1
        options=[i for i in ends if first<=i<=len(words)-(n-j)
                 and abs(i-target)<.45*len(words)/n]
        boundaries.append(min(options,key=lambda i:abs(i-target),default=max(first,target)))
    return boundaries


def soundtrack(folder,source,s,text,scenes=None,custom=False,direction=None):
    hz=22050
    samples=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(source),
        '-ar',str(hz),'-ac','1','-f','s16le','-'])
    data=np.frombuffer(samples,dtype='<i2').astype(float)
    if not len(data) or np.std(data)<25 or len(data)>hz*max(30,2*s['seconds']):
        raise ValueError('voice')
    # Fit short demos only. Leave shorter takes at natural speed for a musical tail.
    if s.get('sampleShort') and len(data)>hz*29.45:
        tempo=len(data)/(hz*29.30)
        samples=subprocess.check_output(['ffmpeg','-loglevel','error','-ar',str(hz),'-ac','1',
            '-f','s16le','-i','pipe:0','-af',f'atempo={tempo}','-f','s16le','-'],input=samples)
        data=np.frombuffer(samples,dtype='<i2').astype(float)
        if len(data)>hz*29.8:
            raise ValueError('demo voice too long')
    # Leave room for the first consonant and final breath.
    frames=math.ceil((len(data)/hz+.55)*s['fps'])
    if s.get('sampleShort'):
        frames=30*s['fps']
    seconds=frames/s['fps']
    s['seconds']=seconds
    data*=.78/np.max(abs(data))
    words=text.split()
    starts=None
    s["_alignment"]=dict(source="estimate",matched=0)
    if s.get('language')=='en':
        try:
            starts=align_english(samples,words,s["_alignment"])
        except (RuntimeError,ValueError,TypeError):
            pass
    if starts is None:
        print("Using estimated caption times",flush=True)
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
    starts+=.15
    audio=np.zeros(round(seconds*hz))
    audio[int(.15*hz):int(.15*hz)+len(data)]=data
    from animation import sound_design
    s.pop('_sound',None)
    profile=s.get('soundProfile','balanced')
    designed=s['effects'] and profile!='native' and bool(scenes)
    if designed:
        voice=audio
        audio=np.zeros_like(voice)
    def note(at,f,length,amp,slide=0):
        start=int(at*hz)
        part=audio[start:start+int(length*hz)]
        t=np.arange(len(part))/hz
        part+=amp*np.sin(math.tau*(f*t+slide*t*t))*np.exp(-4*t/length)*np.minimum(1,t*100)
    bulletin=s.get('style')=='op08'
    book=s.get('style')=='op09'
    journal=s.get('style')=='op10'
    oil=s.get('style')=='op11'
    urban=s.get('style')=='op12'
    if s['music'] and urban:
        # Original three-beat street waltz, bass and offbeat chord answers.
        for i,at in enumerate(np.arange(0,seconds,.5)):
            root=146.83*2**([0,5,2,7][i//3%4]/12)
            if i%3==0:
                note(at,root*.5,.97,.044)
            else:
                for semitone in [3 if i//3%4 in (0,2) else 4,7,14]:
                    note(at,root*2**(semitone/12),.48,.012)
            if i%12 not in (4,8,11):
                note(at,293.66*2**([0,3,7,5,0,9,10,7,0,5,2,0][i%12]/12),.74,.016)
    elif s['music'] and oil:
        # Plucked fifths, with a higher bell answering the first phrase.
        for i,at in enumerate(np.arange(0,seconds,.5)):
            if i%16==15:continue
            pitch=196*2**([0,7,10,14,5,12,15,19,3,10,14,19,0,7,12,7][i%16]/12)
            level=.027 if i%4 else .036
            for mult,gain in ((1,1),(2.002,.33),(3.01,.12)):
                note(at,pitch*mult,.92/mult,level*gain)
            if not i%4:
                note(at,pitch*.5,1.7,.035)
            if i%8==6:
                note(at,pitch*2,1.48,.012)
    elif s['music'] and journal:
        for i,at in enumerate(np.arange(0,seconds,.55)):
            if i%24>=21:
                continue
            pitch=220*2**([0,7,14,16,12,9,5,12,19,16,14,7][i%12]/12)
            note(at,pitch,1.95,.031)
            note(at,pitch*2.002,.74,.009)
            if i%6==0:
                note(at,pitch/2,3.25,.034)
    elif s['music'] and book:
        for i,at in enumerate(np.arange(0,seconds,.41)):
            degree=[0,4,7,12,9,7,2,5,9,14,12,7][i%12]
            pitch=329.63*2**(degree/12)
            note(at,pitch,1.12,.028)
            note(at,pitch*2.01,.38,.008)
            if i%3==0:
                note(at,pitch/4,1.24,.038)
    elif s['music'] and bulletin:
        # Original two-bar D minor desk theme at 120 BPM.
        for i,at in enumerate(np.arange(0,seconds,.25)):
            root=[146.83,116.54,130.81,110][i//8%4]
            factor=.68 if at>seconds*.45 else 1
            f=root*[2,3,4,3][i%4]
            note(at,f,.19,.031*factor)
            note(at,f*2,.11,.011*factor)
            if i%2==0:
                note(at,root/2,.41,.042)
                note(at,86 if i%4==0 else 196,.13,.042,-160)
            if i%8==0:
                for mult in [1,1.5,2]:note(at,root*mult,1.85,.018)
    elif s['music'] and direction:
        from collections import Counter
        mood=Counter(row['mood'] for row in direction).most_common(1)[0][0]
        beat,root,steps={
            'wonder':(.44,196,[0,7,14,12,4,9,16,7]),
            'calm':(.62,174.61,[0,4,7,12,9,7,4,2]),
            'playful':(.29,220,[0,12,4,7,9,4,14,7]),
            'tension':(.35,146.83,[0,7,3,8,0,7,2,3])
        }[mood]
        for i,at in enumerate(np.arange(0,seconds,beat)):
            pitch=root*2**(steps[i%8]/12)
            note(at,pitch,beat*2.8,.032)
            if i%4==0:
                note(at,root*.5*2**([0,5,7,0][i//4%4]/12),beat*4,.047)
    elif s['music']:
        for i,at in enumerate(np.arange(0,seconds,.39)):
            note(at,[196,293.66,392,440,174.61,261.63,349.23,392][i%8],1.2,.036)
            if i%4==0:note(at,[98,87.3,65.4,73.4][i//4%4],1.4,.06)
    n=len(scenes or []) or 5
    boundaries=word_boundaries(text,n)
    cuts=[0]+[starts[i] for i in boundaries]+[seconds]
    if s['effects'] and not designed:
        for i,at in enumerate(cuts[:-1]):
            if urban:
                start=int(at*hz)
                buf=audio[start:start+int(min(.83,cuts[i+1]-at)*hz)]
                t=np.arange(len(buf))/hz
                noise=np.random.default_rng(541+i).normal(0,.012,len(buf))
                buf+=np.convolve(noise,[.32,.49,-.31,-.5],'same')*np.sin(22*t)**4*np.exp(-2*t)
                if direction and direction[i].get('subject') in ('tram','bicycle','cyclist','clock'):
                    for delta in (.32,.59):
                        note(at+delta,1046,.53,.022)
                        note(at+delta,2099,.23,.008)
                continue
            if oil:
                # A short blade scrape at each cut, followed by a soft contact.
                start=int(at*hz)
                buf=audio[start:start+int(.32*hz)]
                t=np.arange(len(buf))/hz
                noise=np.random.default_rng(i+100).normal(0,.009,len(buf))
                buf+=np.convolve(noise,[.44,.38,-.1,-.35,-.37],'same')*np.sin(math.pi*t/.32)**2
                note(at+.28,160,.095,.028,-280)
                if direction and direction[i].get('subject') in ('beam','lens','stars','clock'):
                    for j in range(2):
                        note(at+.5+j,660*2**(j/3),.56,.023)
                continue
            if journal:
                for j,phase in enumerate((0,.16,.38,.59)):
                    offset=int(hz*(at+phase*(cuts[i+1]-at)))
                    part=audio[offset:offset+int(hz*(.57 if j<2 else .28))]
                    if len(part)<10:
                        continue
                    t=np.arange(len(part))/hz
                    grain=np.random.default_rng(42*i+j).normal(0,.011,len(t))
                    part+=np.convolve(grain,[.25,.4,.25,-.25,-.4,-.25],'same')*np.sin(math.pi*t*hz/len(t))**2*(.7+.25*np.cos(t*73))
                if direction and direction[i].get('habitat')=='coast':
                    note(at+.26,746,.32,.012,-49)
                continue
            if book:
                start=int(at*hz)
                buf=audio[start:start+int(min(.95,cuts[i+1]-at)*hz)]
                t=np.arange(len(buf))/hz
                grain=np.random.default_rng(i).normal(0,.017,len(buf))
                buf+=np.convolve(grain,[.5,.5,-.5,-.5],'same')*np.sin(t*19)**4*np.exp(-2*t)
                if direction and direction[i]['backdrop']=='night':
                    for j in range(3):note(at+.3+j*.25,880*2**(j/4),.72,.022)
                continue
            if bulletin and direction:
                kind=direction[i]['kind']
                span=cuts[i+1]-at
                note(at,135,.32,.073,-155)
                if i in (0,n-1):
                    for j,f in enumerate((587,880,1175)):
                        note(at+min(span*.68,(1.5 if not i else 0)+j*.42),f,.28,.047)
                elif kind=='board':
                    for j in range(5):note(at+.06*j,680+43*j,.045,.039,-360)
                elif kind=='verdict':
                    note(at+.21,165,.24,.072,-180)
                    note(at+.22,1050,.05,.032)
                else:
                    for j in range(7):note(at,200+17*j,.34,.012,480)
                continue
            if direction:
                cue=direction[i]['cue']
                span=cuts[i+1]-at
                if cue=='impact':
                    note(at+span*.45,140,.26,.095,-190)
                    note(at+span*.45,670,.065,.045,-290)
                elif cue=='tick':
                    for j in range(3):
                        note(at+span*(.24+.14*j),680+110*j,.09,.052,-160)
                elif cue=='rise':
                    note(at,225,min(span,.9),.064,510)
                elif cue=='air':
                    for z in range(8):
                        note(at+.36*span,240+17*z,min(.95,span*.6),.013,-88)
                elif cue=='pulse':
                    for phase in (.15,.52):
                        note(at+span*phase,320,.44,.07,-80)
                continue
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
    if custom and s.get('style')=='wave' and s['effects']:
        from animation.story import Director
        track=Director('wave',words,starts,seconds)
        for i,(shot,_) in enumerate(track.shots):
            if shot not in ('jet','shift','sum','trace','zero','error'):
                continue
            left,right=[round(at*hz) for at in track.times[i:i+2]]
            u=np.arange(right-left)/hz
            fade=np.minimum(1,np.minimum(u,u[-1]-u)*8)
            carrier=math.tau*(105 if shot=='jet' else 164)*u
            signal=np.sin(carrier)
            if shot=='jet':
                signal+=.35*np.sin(2*carrier)
            elif shot!='trace':
                offset={'shift':math.pi*u/u[-1],'zero':math.pi,'error':math.pi+.5*np.sin(3*u)}.get(shot,0)
                signal+=np.sin(carrier+offset)
            audio[left:right]+=.033*fade*signal
    if designed:
        clock=word_sync.Clock(words,starts,cuts,[0,*boundaries,len(words)],scenes,s)
        audio,s['_sound']=sound_design.mix(voice,audio,hz,words,clock,scenes,direction,profile)
    fade=np.linspace(1,0,hz//4)
    audio[-len(fade):]*=fade[:,None] if designed else fade
    target=folder/'mix.wav'
    def write(gain):
        with wave.open(str(target),'wb') as out:
            out.setparams((2 if designed else 1,2,hz,0,'NONE',''))
            out.writeframes((np.clip(audio*gain,-1,1)*32767).astype('<i2').tobytes())
    write(1)
    if designed:
        loudness,peak=sound_design.measure(target)
        gain=min(-16-loudness,-2-peak,6)
        write(10**(gain/20))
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
            'run' if mode=='race' else 'walk' if p<.32 else 'shock' if p<.74 else 'wave',scene.get('_acting'))
    a.pen.restore()

def render(folder,source,s,plan,progress=lambda n:None,*,patch=None):
    folder=Path(folder)
    words=plan['script'].split()
    starts,cuts=patch.timing(s['fps']) if patch else soundtrack(folder,source,s,plan['script'],plan['scenes'],plan.get('custom',False))
    scenes=plan['scenes']
    if not plan.get('custom'):
        from animation.visual_cues import match
        edges=[0,*word_boundaries(plan['script'],len(scenes)),len(words)]
        groups=[' '.join(words[i:j]) for i,j in zip(edges,edges[1:])]
        scenes=match(scenes,'\n'.join(groups),english=s['language']=='en')
    n=len(scenes)
    clock=word_sync.Clock(words,starts,cuts,[0,*word_boundaries(plan['script'],n),len(words)],plan['scenes'],s)
    from animation import dynamic_captions
    from animation.camera import Camera
    plan['wordSync']=clock.report
    if s.get('_sound'):
        clock.report['sound']=s['_sound']
    style=s.get('style','classic')
    camera=Camera(clock,s,scenes,[style]*n)
    from animation import acting
    rows=[dict(scene,narration=' '.join(words[a:b])) for scene,a,b in zip(scenes,clock.edges,clock.edges[1:])]
    roles=[None if any(row.get(k) for k in ('revisit','ocean','subject')) or
           style=='stick' and row.get('cutaway') not in (None,'none') else style for row in rows]
    cast=acting.direct(clock,s,rows,roles)
    w,h=dimensions(s)
    fps=s['fps']
    frames=round(s['seconds']*fps)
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
    director=None
    if landscape and plan.get('custom') and style in ('blueprint','wave'):
        from animation.story import Director
        director=Director(style,words,starts,s['seconds'])
    last=-1
    selected=patch.frames(clock,camera) if patch else range(frames)
    dynamic_captions.attach(cmd,folder,s,words,clock,w,h)
    if patch:
        cmd=patch.compose(cmd,folder,s,clock)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for k in selected:
            now=k/fps
            j,p,beat=clock.at(k)
            t=(k-clock.boundaries[j])/fps
            scene=scenes[j]
            if cast and cast[j]:
                scene=dict(scene,_acting=acting.reaction(cast[j],beat))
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
            lens=camera.at(k)
            c.save()
            if lens:
                c.translate(width*((1-lens['z'])/2+lens['x']),height*((1-lens['z'])/2+lens['y']))
                c.scale(lens['z'],lens['z'])
            if director:
                accent=director.paint(now)
            elif style!='classic' or any(k in scene for k in ('ocean','subject','revisit')):
                palette='blueprint' if style=='classic' else style
                accent=styles.draw(palette,scene,j,t,p,width,height,plan.get('custom',False))
            else:
                c.save()
                c.scale(width/720,height/1280)
                c.set_source_surface(bg)
                c.paint()
                c.restore()
                c.save()
                if landscape:c.translate(280,-250)
                elif not vertical:
                    c.translate(73,-237)
                    c.scale(.80,.80)
                action(scene,p,t,accent)
                c.restore()
            c.restore()
            if not director:
                x=width/2
                top=156 if vertical else 70
                a.label(x,top,scene['label'].upper(),47 if vertical else 36,accent,614)
                if vertical and now<3.5:
                    parts=plan['title'].upper().split()
                    br=min(range(1,len(parts)),key=lambda i:abs(len(' '.join(parts[:i]))-len(' '.join(parts[i:]))),default=1)
                    for l,part in enumerate([parts[:br],parts[br:]]):
                        a.label(x,top+(l+1)*54,' '.join(part),45,a.WHITE,629)
            a.box(0,height-6,width*now/s['seconds'],6,accent)
            if s['subtitles'] and not dynamic_captions.enabled(s):
                idx=max(0,bisect_right(clock.frames,k)-1)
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

def verify(out,s,poster_at=1):
    info=probe(out)
    video=next(r for r in info['streams'] if r['codec_type']=='video')
    audio=next(r for r in info['streams'] if r['codec_type']=='audio')
    if (video['width'],video['height'])!=dimensions(s) or video['codec_name']!='h264' or audio['codec_name']!='aac':
        raise ValueError('format')
    if abs(float(info['format']['duration'])-s['seconds'])>.12 or int(video['nb_frames'])!=round(s['fps']*s['seconds']):
        raise ValueError('duration')
    report=subprocess.run(['ffmpeg','-nostdin','-xerror','-i',str(out),'-vf','blackdetect=d=0.35:pix_th=0.04',
           '-af','volumedetect','-f','null','-'],capture_output=True,check=True).stderr
    if b'black_start:' in report or b'max_volume: -inf' in report:raise ValueError('black')
    poster=out.with_suffix('.jpg')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(poster_at),'-i',str(out),'-vf','scale=480:-2','-frames:v','1',str(poster)],check=True)
    return poster
