"""Two private 30-second Shorts narrated by Bella."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.8.5/street/v1')
EDITIONS=[
('What If Your Street Went Car-Free for a Day?', 'Ko‘changiz bir kun avtomobilsiz qolsa-chi?', 'car free, urban planning, street design, city life, walkable cities, urban sketch, what if',"""
car avenue morning follow|The last engine|Your street just lost every car, so what sound comes back first?
bird park morning pan|Above the traffic|From across the road you can finally hear a single bird singing.
crossing square morning follow|On foot|Your neighbor walks straight across to the bakery without waiting for a gap.
bench square noon push|Two parking spaces|Two empty parking spaces become a place to sit and talk.
market oldtown sunset crane|Market hour|By sunset a fruit seller has turned another space into a tiny market.
cafe square evening pull|Tables outside|Tomorrow the cars come back, but which of these spaces would you keep?
"""),
('What If a River Was Flowing Under Your Street?', 'Ko‘changiz ostidan daryo oqayotgan bo‘lsa-chi?', 'hidden river, buried stream, water, urban history, city, pen and wash, what if',"""
grate avenue rain push|Listen closely|You hear a river under your feet, but where did it go?
map oldtown morning pull|An older map|On an old map a blue line runs right through your street.
bridge canal morning pan|Before the road|A stone bridge once carried people over a stream right here.
tunnel canal noon push|Out of sight|Workers buried the stream in a brick tunnel and built the road above.
rain square rain crane|A sudden shower|When heavy rain fills that tunnel the water can flood the street.
river canal evening pull|Back in daylight|Some cities have opened those tunnels and brought entire rivers back into daylight.
""")]

def order(i):
    title,uz,tags,body=EDITIONS[i]
    cards=[]
    lines=[]
    scenes=[]
    for line in body.strip().splitlines():
        keys,label,text=line.split('|')
        subject,habitat,tone,camera=keys.split()
        cards.append(dict(subject=subject,habitat=habitat,camera=camera,tone=tone,geometry='[]'))
        scenes.append(dict(label=label,symbol='🌎',setting="city",motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,tags=tags,description=lines[0]+'\n'+lines[-1]+'\nAn original pen and wash journal by Quvonch Studio.\n#WhatIf #UrbanSketch #PenAndWash',
              script=script,cards=cards,scenes=scenes)
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    s=dict(style='op12',ratio='9:16',seconds=30,fps=24,quality=1080,
           music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='urban:'+uid,
                topic=title,action='start',settings=s,mode='script',script=script),plan

if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'urbanDemo'))
