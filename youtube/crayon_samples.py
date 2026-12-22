"""Private picture book editions with stable billing checkpoints."""
import time
import uuid

GROUP=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/4.8.2/picturebook/v1')
EDITIONS=[
('What If a Seed Planted You Instead?', 'Agar urug‘ sizni ekib qo‘ysa-chi?', 'seed, garden, kindness, storybook, crayon art, what if, bedtime story, nature',"""
seed child garden rock|A sunflower seed dug a hole and planted me instead of itself.
child seed garden bob|It tucked my cold feet under a blanket of deliciously warm soil.
rain child garden dive|Then it watered my head until little rivers ran down my nose.
sun sprout hills rise|By breakfast my fingers were reaching for the sun like tiny green shoots.
sprout child garden grow|Two leaves poked through my sleeves and tickled the backs of my hands.
bee flower sky glide|A fuzzy bee landed on my thumb and asked where breakfast was.
flower bee garden grow|I opened my other hand and a pink flower unfolded inside it.
bird seed hills glide|A hungry bird came looking for the seed that had planted me.
tree bird garden grow|So I stretched my arms into branches and offered the bird a home.
seed tree night bob|That night the little seed fell asleep safely underneath my roots.
"""),
('What If the Last Snowflake Refused to Melt?', 'Agar oxirgi qor parchasi erishni istamasa-chi?', 'snowflake, water cycle, seasons, spring, what if, storybook, winter, animation',"""
snowflake mountain snow tumble|The last snowflake of winter was running away from spring.
snowman snowflake snow rock|Her snowman had already lost his nose and both of his buttons.
sun snowman hills rise|The sun peeked over the hill and even his smile slipped away.
leaf snowflake garden rock|She hid beneath a leaf but the leaf was warm as toast.
drop leaf garden dive|Six tiny frozen arms curled into one perfectly round drop of water.
river drop hills glide|A little stream carried her past the places she used to know.
cloud sun sky rise|Weeks later she rose as invisible vapor and joined a cloud high above.
rain flower hills dive|She came back as rain and landed on a thirsty flower.
flower drop garden grow|That summer the flower saved a little space for her on every petal.
snowflake flower night bob|When winter finally returned she landed there again with six new arms.
"""),
('What If a Paper Boat Could Deliver One Wish?', 'Agar qog‘oz qayiq bitta tilakni yetkazsa-chi?', 'paper boat, ocean, friendship, crayon, what if, storybook, adventure, kindness',"""
boat child sea rock|A paper boat with a wish folded inside sailed straight out of my hands.
child home hills bob|We had just moved to the coast and I wanted someone to play with.
river boat hills glide|I watched the little boat bump down the stream behind our new house.
shore boat sea rock|At the rocky shore a wave lifted it over the very last stone.
fish boat sea dive|A yellow fish swam underneath and read the writing through the paper.
boat fish sea glide|She pushed the boat toward the one place where she knew children lived.
island home sea grow|Across the bay there was an island with a single house on it.
cloud island sky glide|Before the boat could reach the island a cloud swallowed the afternoon sun.
rain boat sea dive|Heavy drops began to fill the folds and the paper started coming apart.
whale boat sea rise|A little whale lifted the sinking boat on the tip of his nose.
lighthouse star night bob|Just then a lighthouse blinked three times from the other side of the bay.
shell boat sea rock|The boat slipped onto the sand beside a bright pink shell.
child shell hills rise|A child collecting shells found my wish and wrote something on the back.
sail lighthouse sea glide|By morning a real sailboat was coming toward me carrying a new friend.
kite child sky rise|Together we turned the soggy old letter into the tail of a kite.
rainbow kite hills grow|Our wish was still flying long after the little boat had disappeared.
""")]

def order(i):
    title,uz,tags,body=EDITIONS[i]
    cards=[]
    lines=[]
    for n,line in enumerate(body.strip().splitlines()):
        args,text=line.split('|')
        hero,companion,backdrop,action=args.split()
        cards.append(dict(hero=hero,companion=companion,backdrop=backdrop,action=action,
                          camera=['push','pan','steady','track'][n%4],drawing=[]))
        lines.append(text)
    script='\n'.join(lines)
    plan=dict(title=title,uz=uz,tags=tags,description=lines[0]+'\nAn original Quvonch Studio crayon picture book.\n#WhatIf #Storytime #Animation',
              script=script,cards=cards,scenes=[dict(label=r['hero'].title(),symbol='⭐',setting='nature',motion='grow') for r in cards])
    uid=str(uuid.uuid5(GROUP,str(i)))
    now=int(time.time()*1000)
    s=dict(style='op09',ratio='16:9' if i==2 else '9:16',seconds=len(lines)*5,fps=24,quality=1080,
           music=True,effects=True,subtitles=True,review=False,language='en',publish='library')
    return dict(id=uid,group=str(GROUP),created=now,changed=now,priority=now,version='book:'+uid,
                topic=title,action='start',settings=s,mode='script',script=script),plan

if __name__=='__main__':
    import news_samples
    raise SystemExit(news_samples.main(order,len(EDITIONS),'bookDemo'))
