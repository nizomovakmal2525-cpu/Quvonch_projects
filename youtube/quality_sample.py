"""One library-only, 30-second frame quality test with a stable ID for retries."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.7/v1')
SHOTS="""car avenue morning pull|One quiet morning|vanished|What if every car in your city vanished for one day?
bird park morning push|A hidden choir|birds|The first surprise might be how many birds you can hear.
cyclist avenue noon follow|Open streets|bike|You ride your bike downtown without waiting behind a single car.
market square noon crane|Room to grow|market|The market spills into the spaces where people used to park.
courier oldtown sunset pan|A new route|courier|A courier walks across the square with a letter for you.
tram depot evening follow|Tomorrow morning|tram|As the evening tram rolls past you wonder which trips really needed a car."""


def order(i):
    uid=str(uuid.uuid5(GROUP,str(i)))
    title='What If Every Car in Your City Vanished for a Day?'
    lines=[]; cards=[]; scenes=[]
    for line in SHOTS.splitlines():
        keys,label,cue,text=line.split('|')
        subject,habitat,tone,camera=keys.split()
        cards.append(dict(subject=subject,habitat=habitat,tone=tone,camera=camera,geometry='[]'))
        scenes.append(dict(label=label,cueWord=cue,sound=['air','bird','wind','quiet','foot','tick'][len(scenes)],symbol='🌎',setting='city',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz='Shahringizdagi barcha avtomobillar bir kunga yo‘qolsa-chi?',
              tags='car free day, city life, bicycle, street sounds, urban sketch, what if',
              description=lines[0]+' '+lines[1]+'\n#WhatIf #CityLife #Shorts',
              script=script,cards=cards,scenes=scenes)
    now=int(time.time()*1000)
    settings=dict(style='op12',ratio='9:16',seconds=30,fps=30,quality=1080,cameraMode='cinema',
                  captionStyle='dynamic',music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='quality:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,1,'qualityDemo'))
