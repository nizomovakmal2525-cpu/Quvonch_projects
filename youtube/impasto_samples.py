"""Library-only English palette knife editions."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.8.4/oil/v1')
EDITIONS=[
('What If Every City Light Went Out for One Night?', 'Shahardagi barcha chiroqlar bir kechaga o‘chsa-chi?', 'night sky, light pollution, stars, city lights, astronomy, oil painting, impasto, what if',"""
skyline city midnight pull|Lights out|Every light in the city goes out and a second city appears above your head.
street city blue pan|The last glow|Moments ago thousands of streetlamps hid it from your eyes.
clouds city dusk drift|A ceiling of light|Low clouds scatter artificial light back toward the ground.
window interior midnight push|At the window|From your window the darkness looks empty at first except for a few bright points.
clock interior amber tilt|Give it time|Your eyes need time to adjust so give them about thirty minutes away from bright screens.
stars space midnight push|Faint signals|As your night vision improves faint stars begin to fill the gaps between the brighter ones.
constellation space blue pan|A familiar pattern|The familiar outline of the Big Dipper suddenly looks lost in a crowd of tiny lights.
moon hills midnight tilt|A natural lantern|A bright moon would still wash out many of those stars even without a single streetlight.
galaxy space midnight pull|Our galaxy|But on a clear moonless night you might finally see the pale band of our own galaxy.
dawn city amber drift|First light|At dawn the scattered light of our nearest star starts hiding all the others again.
skyline ocean blue pan|Still there|The second city never went anywhere and tonight you know exactly where to look for it.
"""),
('What If the Sun Never Set All Summer?', 'Yoz bo‘yi quyosh botmasa-chi?', 'midnight sun, Arctic, Earth tilt, seasons, northern summer, astronomy, impasto, what if',"""
clock interior midnight push|Almost midnight|Your clock is about to strike midnight but the sun is still shining outside.
sun polar amber tilt|The turn|Watch closely as it skims the horizon and begins to climb instead of disappearing.
mountain polar scarlet pan|North of the Arctic Circle|Far enough north this can happen every single night for weeks during the summer.
earth space blue drift|A tilted planet|The secret is our planet leaning about twenty three and a half degrees on its axis.
orbit space midnight pull|A year in motion|As Earth travels around the sun its axis keeps pointing in nearly the same direction.
snow polar blue tilt|Facing the light|In June the northern end of that axis leans toward the sun throughout each rotation.
cabin hills amber push|An endless afternoon|A cabin near the pole can travel a full circle without ever entering the night.
boat polar dusk pan|A late crossing|You could sail across a quiet bay at midnight and still see your shadow.
window interior amber pull|Time for sleep|People often use thick curtains to give their bedrooms the darkness the sky cannot provide.
moon polar midnight drift|The other extreme|Six months later the same tilt can leave the sun below the horizon for weeks.
dawn polar scarlet tilt|One long day|At the North Pole itself sunrise and sunset are separated by roughly half a year.
"""),
('What If the Last Lighthouse Went Dark Tonight?', 'Oxirgi mayoq bugun tunda o‘chsa-chi?', 'navigation, lighthouse, Fresnel lens, sea, sailing, coastal safety, impasto, what if',"""
beam ocean midnight push|One missing flash|The light on the headland misses a flash and the entire crew turns to look.
boat ocean blue pan|The crossing|Imagine you are sailing toward an unfamiliar harbor on a cold moonless night.
harbor city dusk tilt|Which light is home?|Hundreds of ordinary lights along the waterfront make it hard to recognize the entrance.
lighthouse hills midnight pull|A signal with a name|A lighthouse helps because it has a distinctive pattern that sailors can learn to recognize.
clock interior dusk push|Count the seconds|One tower might flash twice every ten seconds while another shows a single long flash.
chart interior midnight pan|Printed in the chart|A nautical chart lists those characteristics beside the symbol marking each light on the coast.
lantern interior amber push|Inside the lantern|To understand how a little lamp can reach so far step inside the lantern room.
lens interior blue tilt|A lighter lens|A traditional Fresnel lens divides a thick curved lens into a series of thinner sections.
beam hills scarlet drift|A moving beam|These sections redirect spreading light into a narrower beam that can sweep across the water.
waves ocean blue pull|Across the waves|A sailor sees a flash each time that bright beam points toward the boat.
fog ocean midnight pan|A wall of fog|Dense fog can scatter the light long before it reaches anyone on the deck.
rocks ocean dusk tilt|Hidden danger|And a missing signal does not mean the rocks beneath the tower have gone away.
chart ocean midnight push|Another way to see|Modern crews also use satellite positioning and electronic charts to check where they are.
boat hills midnight drift|An independent check|Radar can reveal the shape of a headland even when the sky and sea blend together.
bridge city blue pan|A second bearing|A visible landmark such as a bridge offers another way to compare the view with the chart.
harbor ocean amber pull|A safe return|The crew can still reach the harbor by checking several independent sources of information.
lighthouse ocean dusk tilt|The value of a light|What disappears with the last lighthouse is one precious way to double check the others.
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
        scenes.append(dict(label=label,symbol='🌎',setting='nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,tags=tags,description=lines[0]+'\n'+lines[-1]+'\nAn original palette knife film by Quvonch Studio.\n#WhatIf #Nature #Impasto',
              script=script,cards=cards,scenes=scenes)
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    s=dict(style='op11',ratio='16:9' if i==2 else '9:16',seconds=len(lines)*5,fps=24,quality=1080,
           music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='oil:'+uid,
                topic=title,action='start',settings=s,mode='script',script=script),plan

if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'oilDemo'))
