"""Scene direction shared by the Studio renderers."""
import math
import re

MOODS=('curious','surprised','afraid','sad','determined','happy','relieved','calm')
MODES=('auto','soft','expressive','native')
CLUES={
    'afraid':'afraid|fear|scared|danger|terrified|shiver|trembl|qo.rq|страш|боя',
    'sad':'sad|alone|lost|tears|cry|lonely|missed|yolg.iz|груст',
    'surprised':'sudden|shock|burst|surpris|unexpected|vanish|birdan|вдруг',
    'relieved':'safe|relief|finally|home|breathe|nihoyat|наконец',
    'determined':'brave|decid|try|fight|risk|courage|push|jur.at|решил',
    'happy':'happy|laugh|smile|dance|cheer|joy|quvon|радост',
    'curious':'why|what|wonder|notice|curious|qiziq|почему',
}
FACES={'seed','flower','fruit','bee','sun','cloud','rain','snowman','drop','boat',
       'sail','fish','whale','star','child'}


def choose(text,explicit=None):
    if explicit in MOODS:
        return explicit
    for mood,pattern in CLUES.items():
        if re.search(r'(?<!\w)(?:'+pattern+')',text.lower()):
            return mood
    return 'calm'


def direct(clock,s,rows,roles):
    mode=s.get('acting','auto')
    if mode=='native':
        return []
    result=[]
    for i,(row,role) in enumerate(zip(rows,roles,strict=True)):
        if role not in FACES and role not in ('classic','stick'):
            result.append(None)
            continue
        name=row.get('emotion')
        mood=choose(row.get('narration',''),name)
        result.append(dict(role=role,emotion=mood,cue=clock.frames[clock.focus[i]],
                           strength={'auto':.82,'expressive':1.,'soft':.52}[mode]))
    if any(result):
        clock.report.update(acting=result)
    return result


def reaction(info,beat):
    if not info:
        return None
    # Anticipate the spoken cue, settle more slowly than the initial reaction.
    dt=beat['hit']
    pulse=math.exp(-((dt/(.26 if dt<0 else .57))**2))
    return dict(emotion=info['emotion'],level=info['strength']*(.58+.42*pulse),pulse=pulse)


def draw_face(art,x,y,t,act,color):
    """Draw at the head origin, including a short eyelid closure between reactions."""
    m=act['emotion']
    level=act['level']
    pulse=act['pulse']
    tilt,height,smile={
        'afraid':(-3,1.22,-1),'surprised':(0,1.28,0),'curious':(0,1,.35),
        'sad':(-3,.7,-1),'determined':(3,.76,.1),'relieved':(-1,.48,.9),
        'happy':(0,.78,1),'calm':(0,1,.4)
    }[m]
    blink=min(1,abs(t%3.1-1.6)*12+pulse)
    for side in (-1,1):
        xx=x+side*10
        yy=y-9-level*(4 if m=='curious' and side>0 or m=='surprised' else 0)
        art.line([(xx-5*side,yy+tilt*level),(xx,yy-1),(xx+5*side,yy-tilt*level)],2.3,color)
        if blink<.22 or m in ('happy','relieved') and pulse>.55:
            art.line([(xx-4,y),(xx,y-2),(xx+4,y)],2.5,color)
        else:
            art.oval(xx+1.6*level,y,3.5,max(1,5*height*blink),color)
    if m in ('afraid','surprised'):
        art.oval(x,y+12,4,2+3*level,color)
    else:
        art.line([(x-7,y+12),(x,y+12+4*smile*level),(x+7,y+12)],2.7,color)
