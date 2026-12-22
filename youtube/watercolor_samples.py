"""Three field journals for the private library, with immutable order IDs."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.8.3/journal/v1')
EDITIONS=[
('What If You Had to Fly to a Forest You Had Never Seen?', 'Hech ko‘rmagan o‘rmoningizga uchib borishingiz kerak bo‘lsa-chi?', 'monarch butterfly, migration, Mexico, milkweed, butterfly life cycle, nature, watercolor, what if',"""
monarch meadow push|A map without roads|The monarch|This butterfly is flying toward a forest that neither of its parents ever visited.
migration mist pan|Autumn departure|Southbound|Millions of eastern monarchs begin this extraordinary journey every autumn.
compass meadow still|A moving compass|Sun position|One of their most important navigation tools is the position of the sun overhead.
cloud mist tilt|The passing hours|Internal clock|As the sun moves across the sky an internal clock helps them correct their course.
forest alpine pan|High in Mexico|Fir forest|Their destination is a patchwork of cool mountain forests high in the heart of Mexico.
roost wood push|Winter together|Sheltered branches|Thousands settle together on fir branches until the trees seem to grow leaves of copper.
blossom meadow pull|North again|Nectar|When spring arrives the surviving adults feed on nectar and begin flying back toward the north.
milkweed meadow tilt|The next flight|Milkweed|Along the way females lay their tiny eggs on the leaves of a very particular plant.
larva mist push|A hungry traveler|Milkweed specialist|The caterpillars that hatch here eat milkweed and grow too large for their skins.
chrysalis meadow still|A quiet change|Chrysalis|Inside each green chrysalis a tiny traveler takes shape with a fresh pair of wings.
migration meadow pull|A family relay|Several generations|Several generations complete the return trip before another butterfly sets off for that unseen forest.
"""),
('What If a Forest Stood Between You and a Storm?', 'Agar siz bilan bo‘ron o‘rtasida o‘rmon bo‘lsa-chi?', 'mangrove, coast, storm, roots, fish, tidal forest, watercolor, what if',"""
storm coast pull|Before landfall|A living shoreline|Imagine a storm approaching your house through a forest standing in the sea.
mangrove coast tilt|An unusual tree|Red mangrove|Red mangroves thrive where salt water overwhelms many other trees.
roots coast push|Under the canopy|Prop roots|Their arching roots grip the soft mud like a crowd of stilts.
wave coast pan|The first wave|Incoming swell|Watch a wave approach the shore and meet the first row of these tangled wooden arches.
roots mist still|A slower path|Water resistance|Water pushes around each obstacle and some of the energy of the wave turns into turbulence.
mud coast tilt|Between tides|Fine sediment|In calmer pockets between the roots tiny grains of sediment can settle onto the bottom.
seedling coast push|A new arrival|Young mangrove|A drifting young mangrove may lodge in the mud and eventually grow roots of its own.
fish coast pan|A hidden nursery|Juvenile fish|Small fish shelter among the roots where larger hunters have a harder time following them.
bird coast pull|At low tide|Feeding grounds|When the tide retreats hungry birds arrive to search the exposed shallows for their next meal.
shore coast still|A partial shield|Forest width|How much protection a forest offers depends on its width and the shape of the shore.
shore mist pan|Beyond the trees|No guarantee|Even a healthy coastal forest cannot stop every flood so never ignore a storm evacuation warning.
"""),
('What If You Walked Through a Forest Before It Existed?', 'O‘rmon paydo bo‘lishidan avval u yerda yursangiz-chi?', 'glacier, ecology, succession, forest, Alaska, ice, soil, watercolor',"""
ice alpine push|A hidden landscape|Glacial ice|This forest was once buried under a river of ice.
glacier alpine pull|A retreating edge|Exposed rock|As the glacier shrinks its edge retreats uphill and daylight reaches the ground again.
moraine tundra pan|What the ice left|Glacial debris|The ice leaves boulders and gravel and finely ground rock behind.
wind tundra still|First arrivals|Wind dispersal|A gust of wind can carry the seeds of a future landscape across this empty ground.
rain alpine tilt|A difficult start|Runoff|Many seeds wash away in the rain or land on rock too bare to hold water.
lichen tundra push|Life on stone|Lichen|On some exposed stones patches of lichen spread slowly across the surface like tiny painted islands.
moss tundra still|Holding moisture|Moss cushions|In damp corners little cushions of moss hold moisture and catch fragments of drifting material.
fireweed meadow pan|A brief summer|Wildflowers|Wildflowers color patches of open ground during the short northern summer.
alder meadow tilt|A quiet partnership|Alder|Alder shrubs have a remarkable advantage in places where the young soil contains very little nitrogen.
roots wood push|Beneath the surface|Root nodules|Bacteria living in nodules on their roots turn nitrogen from the air into usable compounds.
meadow tundra pull|Building soil|Organic matter|Each year fallen leaves and dead stems supply organic matter as they slowly break down.
spruce meadow tilt|The first shade|Young spruce|A young spruce can now find a foothold and gradually raise its branches above the shrubs.
forest wood pan|A cooler floor|Less sunlight|As neighboring trees grow closer together less sunlight reaches the plants on the forest floor.
deer wood still|A new visitor|Shelter|The patchwork of clearings and sheltered woods offers food and cover to animals such as deer.
river alpine pan|A different future|Changing channels|A shifting river can sweep away part of this new community and start the process again.
lake alpine pull|Many possible paths|Glacial basin|Some hollows fill with water and become lakes instead of ever growing a stand of trees.
canopy mist push|A living clock|Ecological succession|A forest is only one possible ending to a story that begins when the ice lets go.
""")]

def order(i):
    title,uz,tags,body=EDITIONS[i]
    cards=[]
    lines=[]
    scenes=[]
    for line in body.strip().splitlines():
        keys,label,note,text=line.split('|')
        subject,habitat,camera=keys.split()
        cards.append(dict(subject=subject,habitat=habitat,camera=camera,note=note,strokes='[]'))
        scenes.append(dict(label=label,symbol='🌎',setting='nature',motion='grow'))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,tags=tags,description=lines[0]+'\n'+lines[-1]+'\nAn original watercolor field journal by Quvonch Studio.\n#WhatIf #Nature #Watercolor',
              script=script,cards=cards,scenes=scenes)
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    s=dict(style='op10',ratio='16:9' if i==2 else '9:16',seconds=len(lines)*5,fps=30,quality=1080,
           music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='journal:'+uid,
                topic=title,action='start',settings=s,mode='script',script=script),plan

if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'waterDemo'))
