"""Two private narration sync tests. Each cue is a word from its line."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.3/v1')
EDITIONS=[
('op12','What If Your City Lost Every Clock?', 'Shahardagi barcha soatlar yo‘qolsa-chi?', 'clocks, city, time, shadows, sundial, urban sketch, what if, science',"""
clock square morning push|No more time|clock|What if every clock in your city went blank at sunrise?
bakery oldtown morning pan|First clue|bread|You smell fresh bread but the baker always starts at different times.
tram depot noon follow|Too late|tram|You try counting passing trains until one late tram ruins everything.
tree park noon crane|A moving hand|shadow|Then you notice a tree casting a shadow across the empty park.
bench park sunset pull|Mark the spot|shortest|From a bench you mark where that shadow gets shortest each day.
skyline avenue evening pan|Look up|sky|You just found local noon with a giant clock in the sky.
"""),
('op10','What If a Butterfly Had to Find a Forest It Had Never Seen?', 'Kapalak o‘zi ko‘rmagan o‘rmonni qanday topadi?', 'monarch butterfly, migration, forest, nature, animal navigation, watercolor, what if, science',"""
monarch meadow push|A tiny pilot|butterfly|Imagine being a butterfly with a ticket to a forest in Mexico.
migration meadow pull|No guide|miles|You have thousands of miles to fly and nobody shows you where.
compass alpine tilt|Flying by daylight|sun|For a monarch the sun can point the way like a compass.
cloud mist pan|A moving target|moves|But the sun moves across the sky while you travel south.
forest wood push|The secret|clock|An internal clock helps you adjust your course toward the distant forest.
roost wood still|Home at last|trees|You land among the trees where your ancestors spent last winter.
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
           captionStyle=("dynamic","mint")[i],music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='captions:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'captionDemo'))
