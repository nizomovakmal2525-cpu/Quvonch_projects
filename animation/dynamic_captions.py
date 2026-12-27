"""Burn short, shot-aware phrases on the same frame clock as the artwork."""
import re
import subprocess
from PIL import ImageFont


def enabled(s):
    return s.get('subtitles',False) and s.get('captionStyle','dynamic')!='native'


def stamp(frame,fps):
    # libass truncates floating-point PTS to milliseconds. Put each switch
    # strictly between the preceding and target frames, including exact 10ms ticks.
    cs=max(0,(frame*100-1)//fps)
    return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'


def attach(cmd,folder,s,words,clock,w,h):
    if not enabled(s):
        return
    mint=s.get('captionStyle')=='mint'
    accent='A4FF54' if mint else '45DFFF'
    portrait=h>w
    size=round(min(w*.076,h*(.039 if portrait else .068)))
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',size)
    limit=w*(.76 if portrait else .86)
    x,y=round(w*(.465 if portrait else .5)),round(h*(.705 if portrait else .79))
    clean=[re.sub(r'[\\{}\x00-\x1f]', '',word if mint else word.upper()) for word in words]
    frames=clock.frames
    fps=clock.fps
    groups=[]
    for start,stop in zip(clock.edges,clock.edges[1:]):
        a=start
        while a<stop:
            b=a+1
            while b<min(stop,a+(4 if mint else 3)):
                if (clean[b-1].endswith(('.',',','?','!',':',';')) or
                    frames[b]-frames[b-1]>.68*fps or font.getlength(' '.join(clean[a:b+1]))>limit):
                    break
                b+=1
            if b==stop-1 and b-a>=3 and font.getlength(' '.join(clean[b-1:stop]))<=limit:
                b-=1
            end=frames[b] if b<len(words) else clock.boundaries[-1]
            groups.append([a,b,min(end,frames[b-1]+round(.85*fps))])
            a=b
    clock.report.update(groups=groups,captionStyle='mint' if mint else 'dynamic')
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Words,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H001C1111,&H60090008,-1,0,0,0,100,100,0,0,1,{size*.085:.2f},{size*.046:.2f},5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events=[]
    for a,b,end in groups:
        scale=min(100,int(100*limit/max(1,font.getlength(' '.join(clean[a:b])))))
        for i in range(a,b):
            finish=frames[i+1] if i+1<b else end
            line=clean[a:b]
            line[i-a]=rf'{{\1c&H{accent}&}}'+line[i-a]+r'{\1c&HFFFFFF&}'
            # Bounce the entire phrase gently on entry, keep word positions stable within it.
            pop=rf'\fscx{scale}\fscy100'
            if i==a and finish-frames[i]>=fps*.14:
                pop=rf'\fscx{int(scale*.95)}\fscy95\t(0,100,{pop})'
            tags=rf'{{\pos({x},{y}){pop}}}'
            events.append(f"Dialogue: 0,{stamp(frames[i],fps)},{stamp(finish,fps)},Words,,0,0,0,,{tags}{' '.join(line)}\n")
    path=folder/'words.ass'
    path.write_text(ass+''.join(events),encoding='utf-8')
    if not re.fullmatch(r'[\w./ -]+',str(path)):
        raise ValueError('Invalid rendering directory')
    cmd[-1:-1]=['-vf',f"ass=filename='{path}'"]


def verify(path,report):
    import numpy as np
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',
        'scale=540:960,crop=540:90:0:632','-pix_fmt','rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,90,540,3)
    if len(frames)!=30*report['fps']:
        raise ValueError('Expected 30 seconds')
    r,g,b=frames[report['frames']].transpose(3,0,1,2)
    bright=((g>190)&(r<145)&(b>100)) if report['captionStyle']=='mint' else ((r>200)&(g>165)&(b<130))
    hits=int((bright.sum(axis=(1,2))>5).sum())
    report['accentFrames']=hits
    print(f"::notice::Captions {report['captionStyle']} accent at {hits}/{len(r)} word starts, "
          f"{len(report['groups'])} phrases, {len(frames)} frames, aligned {report['matched']}, "
          f"max rounding {report['maxMs']} ms",flush=True)
