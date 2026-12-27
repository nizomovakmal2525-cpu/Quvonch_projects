"""One private performance study. Retrying this ID reuses its saved Bella take."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.9.5/v1')
SHOTS="""star sun hills bob push afraid|Afraid of night|afraid|What if the smallest star in the sky was afraid of the dark?
star cloud sky rock pan sad|A hiding place|hid|Every evening she hid behind a cloud until the sun came back.
child star night bob steady surprised|A little voice|called|One night a little boy looked up and called out for help.
star home hills grow push curious|A tiny wish|home|He just needed one small light to find his way back home.
star child night rise track determined|One brave breath|brave|Still shaking she took one brave breath and lit up the sky.
child home garden bob push relieved|Safe at last|smiled|At his door he smiled and she stopped wishing for the morning."""


def order(i):
    uid=str(uuid.uuid5(GROUP,str(i)))
    title='What If a Star Was Afraid of the Dark?'
    lines=[]; cards=[]; scenes=[]
    for line in SHOTS.splitlines():
        keys,label,cue,text=line.split('|')
        hero,companion,backdrop,action,camera,emotion=keys.split()
        cards.append(dict(hero=hero,companion=companion,backdrop=backdrop,action=action,
                          camera=camera,emotion=emotion,drawing=[]))
        scenes.append(dict(label=label,cueWord=cue,symbol='⭐',setting='nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz='Yulduzcha qorong‘idan qo‘rqsa-chi?',
              tags='star, fear of the dark, courage, picture book, crayon animation, bedtime story, what if',
              description='A tiny star hides every night. Then a lost boy asks for the one thing only she can give.\n#WhatIf #Shorts #Animation',
              script=script,cards=cards,scenes=scenes)
    now=int(time.time()*1000)
    settings=dict(style='op09',ratio='9:16',seconds=30,fps=30,quality=1080,acting='expressive',
                  captionStyle='dynamic',music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='acting:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=script),plan


if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,1,'actingDemo'))
