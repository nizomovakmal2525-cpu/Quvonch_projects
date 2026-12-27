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
