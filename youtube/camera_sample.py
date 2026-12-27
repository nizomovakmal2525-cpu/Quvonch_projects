"""One library-only, 30-second camera test with a stable ID for retries."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.4/v1')
SHOTS="""lighthouse ocean dusk push|A vanishing tower|bottom|What if a lighthouse disappeared from the bottom up without sinking?
boat ocean blue pan|Leaving port|boat|Take a boat straight out to sea on a clear evening.
waves ocean midnight tilt|Look closely|waves|At first you might blame the waves for hiding the base.
beam ocean amber push|One last flash|light|Keep sailing and even the light eventually slips below the horizon.
earth space midnight pull|The hidden curve|curve|The ocean follows the curve of Earth while light travels almost straight.
harbor ocean scarlet pan|Try it higher|higher|Climb higher on your boat and that distant harbor light can appear again."""


def order(i):
    uid=str(uuid.uuid5(GROUP,str(i)))
    title='What If a Lighthouse Vanished From the Bottom Up?'
    lines=[]; cards=[]; scenes=[]
    for line in SHOTS.splitlines():
        keys,label,cue,text=line.split('|')
        subject,habitat,tone,camera=keys.split()
        cards.append(dict(subject=subject,habitat=habitat,tone=tone,camera=camera,geometry='[]'))
        scenes.append(dict(label=label,cueWord=cue,symbol='🌎',setting='nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz='Mayoq pastdan boshlab g‘oyib bo‘lsa-chi?',
              tags='lighthouse, ocean, earth curvature, horizon, science, oil painting, what if',
              description=lines[0]+' '+lines[1]+'\n#WhatIf #Science #Shorts',
              script=script,cards=cards,scenes=scenes)
    now=int(time.time()*1000)
    settings=dict(style='op11',ratio='9:16',seconds=30,fps=30,quality=1080,cameraMode='cinema',
                  captionStyle='dynamic',music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='camera:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,1,'cameraDemo'))
