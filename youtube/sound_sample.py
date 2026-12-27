"""A single library-only field recording story with a stable retry ID."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.6/v1')
SHOTS="""wind meadow pan|First warning|wind|Close your eyes and listen to the wind before a storm.
canopy wood push|A thousand drums|leaves|Listen as the leaves begin to shake against each other overhead.
storm alpine pull|A distant crack|thunder|That low roll of thunder means lightning could already be close.
rain mist tilt|Under cover|rain|From inside a sturdy building you hear rain tapping on the roof.
river wood pan|The rush|river|Water races down the hillside and the river grows louder below.
bird meadow still|One last clue|bird|Much later a bird starts singing again before you even open your eyes."""


def order(i):
    uid=str(uuid.uuid5(GROUP,str(i)))
    title='What If You Could Hear a Storm With Your Eyes Closed?'
    lines=[]; cards=[]; scenes=[]
    for line in SHOTS.splitlines():
        keys,label,cue,text=line.split('|')
        subject,habitat,camera=keys.split()
        cards.append(dict(subject=subject,habitat=habitat,camera=camera,note=cue.capitalize(),strokes='[]'))
        scenes.append(dict(label=label,cueWord=cue,symbol='🌎',setting='nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz='Ko‘zingizni yumib bo‘ron yaqinlashayotganini eshita olsangiz-chi?',
              tags='storm, sound design, nature sounds, rain, forest, watercolor, what if',
              description='Listen for six sounds as a storm moves through a mountain forest. Can you recognize them without looking?\n#WhatIf #Nature #Shorts',
              script=script,cards=cards,scenes=scenes)
    now=int(time.time()*1000)
    settings=dict(style='op10',ratio='9:16',seconds=30,fps=30,quality=1080,soundProfile='cinema',
                  captionStyle='mint',music=False,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='sound:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,1,'soundDemo'))
