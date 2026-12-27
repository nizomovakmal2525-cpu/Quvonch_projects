"""Three library-only QV editions. Persistent IDs preserve Bella billing checkpoints."""
import json
import os
import time
import uuid
from pathlib import Path

EDITIONS=[
('What If the Sun Went Dark Right Now?', 'Agar Quyosh hozir so‘nib qolsa nima bo‘ladi?',
 'sunlight, light speed, space, astronomy, solar system, Earth, physics, what if','9:16','NASA / Sun Facts',"""
intro|Solar blackout|A thought experiment|Darkness|Delayed|The Sun just went dark, but your shadow is still on the ground!
orbit|One astronomical unit|Average Earth to Sun distance|150 M|kilometres|On average, sunlight travels nearly one hundred and fifty million kilometres to reach Earth.
board|Light has a speed limit|In a vacuum, approximately|300,000|km per second|Even light only covers about three hundred thousand kilometres each second in a vacuum.
route|The last light is in transit|Distance divided by speed|500|seconds|Divide those numbers and the last light needs about five hundred seconds to arrive.
dial|The delay at home|Sunlight still reaches Earth|8 min 20 s|approximately|For roughly eight minutes and twenty seconds, your garden would still look completely normal.
file|A receipt from the past|The final photons arrive|Last light|then darkness|Only when the last photons arrived would the bright disk disappear from our sky.
verdict|A shadow with a memory|Every view is delayed|Time lag|built into light|That shadow at your feet was proof of what the Sun was doing eight minutes ago.
"""),
('What If You Heard Thunder Before Seeing Lightning?', 'Agar chaqmoqdan oldin momaqaldiroqni eshitsangiz-chi?',
 'thunder, lightning, weather, speed of sound, storm safety, science, distance, what if','9:16','NOAA / Lightning Safety',"""
intro|Two signals|One distant storm|Thunder|before light|Thunder first, lightning second — a storm can trick you about which flash made that sound.
wave|One sudden expansion|Hot air creates a pressure wave|Thunder|a sound wave|Lightning heats the air along its path and sudden expansion launches a pressure wave.
route|The flash wins|Light outruns sound|Light|almost instant|From the same distant strike, light always reaches your eyes before thunder reaches your ears.
board|Count the delay|An approximate distance rule|3 SEC|per kilometre|As a rough guide, three seconds of delay means about one kilometre of distance.
dial|An earlier strike|About three kilometres away|9 SEC|of travel time|A strike three kilometres away could send you a rumble about nine seconds later.
file|Two flashes overlap|The first sound meets a new flash|Strike 2|different bolt|If another bolt flashes just after that rumble, you might pair the sound with the wrong bolt.
verdict|When thunder roars|Go indoors immediately|Indoors|do not wait|Never wait outside to time it, because hearing thunder means you should already be indoors.
recap|The right pairing|Two signals, two strikes|Flash first|sound follows|The sound never beat the light, you simply heard the previous strike before seeing the next one.
"""),
('What If You Could Weigh Yourself on the Moon?', 'Agar Oyda vazningizni o‘lchasangiz nima bo‘ladi?',
 'Moon, lunar gravity, weight, mass, inertia, astronauts, space science, what if','16:9','NASA / Moon Facts',"""
intro|A lunar weigh-in|Three experiments|Moon lab|weight and mass|Your scale just lost five sixths of its reading, yet every atom of your body is still there.
orbit|A different pull|Earth and its natural satellite|The Moon|a weaker pull|Imagine carrying the same spring scale from Earth to the Moon.
file|What the scale senses|A spring responds to force|Force|not atom count|Inside that scale, a spring compresses when your feet press down, moving the dial.
board|A familiar reading|Mass of our imaginary astronaut|60 kg|body mass|Suppose your mass is sixty kilograms and you stand on Earth.
verdict|Count the matter|Kilograms measure mass|Mass|measured in kg|Kilograms measure mass, while scientists use a different unit for weight.
file|Name the force|The unit of force|Newton|symbol N|That unit is the newton, named after Isaac Newton.
dial|Gravity on Earth|Downward acceleration near sea level|9.8|metres per second²|Near sea level, gravity adds about nine point eight metres per second to a falling object's speed every second.
board|The force under your feet|Mass multiplied by acceleration|588 N|on Earth|Multiply sixty by nine point eight and your weight comes to about five hundred and eighty-eight newtons.
moon|Changing worlds|The Moon has less surface gravity|1.62|metres per second²|On the Moon, that acceleration drops to about one point six two metres per second squared.
bars|Compare the surface pull|Earth is the full length|16.5%|relative to Earth|That gives you about sixteen and a half percent of the gravitational pull you felt back home.
board|A new force reading|Same person on the lunar surface|97 N|approximately|Your weight is now roughly ninety-seven newtons, so the spring barely compresses compared with before.
file|A misleading dial|Earth calibration on the Moon|About 10|on the kg dial|An ordinary Earth-calibrated spring scale might display about ten kilograms, even though your mass never changed.
cart|Try a sideways push|A cart on a level track|Inertia|still the same|Now stand on a cart on a level track and try a sideways push.
verdict|The test that reveals mass|Ignore friction and use equal force|Same push|same acceleration|Ignoring friction, the same force on the same load produces the same sideways acceleration.
recap|What changed on the Moon|Weight falls while mass stays fixed|60 kg|still you|Your weight changed, but the push reveals the same sixty kilograms of mass.
""")]
GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.8.1/news/v1')


def order(i):
    title,uz,tags,ratio,source,body=EDITIONS[i]
    cards=[]
    lines=[]
    category=['SUNLIGHT','WEATHER','MOON LAB'][i]
    for line in body.strip().splitlines():
        kind,headline,detail,value,unit,text=line.split('|')
        lines.append(text)
        cards.append(dict(kind=kind if kind not in ('intro','recap') else 'verdict',title=headline,
                          detail=detail,category=category,value=value,unit=unit,source=source,
                          fraction=.165 if kind=='bars' else 0))
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,description=lines[0]+'\n\n'+lines[-1]+'\n'+source+'\n#WhatIf #Science',
              tags=tags,script=script,cards=cards,
              scenes=[dict(label=r['title'],symbol='🌎',setting='space',motion='compare') for r in cards])
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    s=dict(style='op08',ratio=ratio,seconds=len(lines)*5,fps=30,quality=1080,review=False,
           music=True,effects=True,subtitles=True,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='news:'+uid,
                topic=title,action='start',settings=s,mode='script',script=script),plan


def main(make=order,count=len(EDITIONS),marker='newsDemo'):
    import production as prod
    os.environ['METHOD_TEST']='1'
    auth=json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker=json.loads(prod.SealedBox(prod.recipient(auth['refresh_token'],prod.TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    store=prod.Films(worker['sync'])
    state=store.load()
    os.environ['VIBI_API_KEY']=prod.api_key()
    v=prod.Vibi()
    titles=[r['title'] for r in prod.Library(worker).rows]
    errors=0
    for i in range(count):
        c,plan=make(i)
        if c['id'] not in state['jobs']:
            prod.reconcile(state,c)
            state['jobs'][c['id']].update(sample=True,plan=plan,**{marker:True})
        j=state['jobs'][c['id']]
        if j['status']=='ready':
            uid=c['id']
            row=next(r for r in state['rows'] if r['id']==uid)
            if not j.get(marker) or row['style']!=c['settings']['style']:
                raise ValueError('Wrong edition')
            if marker=='qualityDemo':
                from animation import frame_quality
                import tempfile
                with tempfile.TemporaryDirectory() as folder:
                    path=Path(folder)/'film.mp4'
                    path.write_bytes(store.read(uid+'.mp4'))
                    qc=frame_quality.scan(path,c['settings'],row['wordSync'])
                    if qc!=row.get('quality'):
                        if state!=store.load():
                            raise prod.Hold('Navbat o‘zgardi')
                        row['quality']=qc
                        store.save(state)
            if ((marker=='newsDemo' and not j.get('newsRail'))
                    or (marker=='syncDemo' and j.get('syncRevision',0)<(3 if row['style']=='op12' else 2))):
                prod.redraw(store,state,uid)
                state=store.load()
                j=state["jobs"][uid]
                row=next(r for r in state["rows"] if r["id"]==uid)
            print(f"::notice::QV {i+1} ready {j['director']['score']}/100 {row['seconds']:.2f}s {j['director']['scores']}")
            continue
        if j['plan']!=plan or j['settings']!=c['settings'] or not j.get(marker):
            raise ValueError('Edition changed')
        try:
            prod.process(store,state,j,c,v,titles)
            print(f"::notice::QV {i+1} {j['status']} {j['director']['score']}/100 {state['rows'][0]['seconds']:.2f}s")
        except Exception as exc:
            errors+=1
            label=str(exc) if isinstance(exc,(prod.Hold,prod.methods.Rejected)) else type(exc).__name__
            if hasattr(exc,'code'):
                label+=f' {exc.code} at {j.get("stage")}'
            j.update(status='error',stage=label)
            store.save(state)
            print(f'::error::QV {i+1} {label}')
    return errors


if __name__=='__main__':
    raise SystemExit(main())
