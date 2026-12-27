"""Two private narration sync tests. Each cue is a word from its line."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.2/v1')
EDITIONS=[
('op12','What If a Letter Arrived From Tomorrow?', 'Ertangi kundan xat kelsa-chi?', 'time travel, letter, tomorrow, time loop, urban sketch, mystery, short story, what if',"""
letter oldtown morning push|A strange date|tomorrow|This letter has your name and a date from tomorrow on it.
clock square noon pull|One warning|eight|Inside you find a warning to leave the square before eight tonight.
tram avenue sunset follow|Last ride|tram|You rush to the last tram but the doors are already shut.
lamp park evening crane|A sudden glow|lights|Then a street lamp lights up beside a path you never noticed.
bridge canal evening pan|Safe at last|bridge|You cross a stone bridge and find a pen and some paper.
postbox depot morning push|Your handwriting|mail|Now you know who wrote that letter as you mail it to yourself.
"""),
('op10','What If You Followed One Drop of Water for a Thousand Years?', 'Bir tomchi suvni ming yil kuzatsangiz-chi?', 'water cycle, ice, glacier, river, ocean, cloud, watercolor, what if',"""
cloud mist pan|A tiny passenger|cloud|Your next drink could start inside a cloud above a mountain.
ice tundra push|A cold landing|freezes|One tiny drop freezes and falls as part of a snowflake.
glacier alpine pull|A thousand winters|ice|Deep under fresh snow the ice could stay trapped for a thousand years.
river wood tilt|The escape|river|One warm summer it melts and runs into a river below.
wave coast pan|Out at sea|ocean|The current takes it to the ocean where sunlight turns water into vapor.
rain meadow still|Back to you|rain|It cools into tiny drops again and falls as rain near your home.
""")]


def order(i):
    style,title,uz,tags,body=EDITIONS[i]
    lines=[]; cards=[]; scenes=[]
    for line in body.strip().splitlines():
        keys,label,cue,text=line.split('|')
        subject,habitat,*rest=keys.split()
        card=dict(subject=subject,habitat=habitat,camera=rest[-1])
        if style=='op12':
            card.update(tone=rest[0],geometry='[]')
        else:
            card.update(note=cue.capitalize(),strokes='[]')
        cards.append(card)
        scenes.append(dict(label=label,cueWord=cue,symbol='🌎',setting='city' if style=='op12' else 'nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,tags=tags,description=lines[0]+' '+lines[1]+'\n#WhatIf #Shorts #Animation',
              script=script,cards=cards,scenes=scenes)
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    settings=dict(style=style,ratio='9:16',seconds=30,fps=30,quality=1080,
           music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='sync:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'syncDemo'))
