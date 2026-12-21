"""Original English scripts. One paragraph per shot."""
import uuid

DATA = {
'scale': ('What If Earth Wore Rings Made of Rock?', 'Agar Yerning tosh halqalari bo‘lsa-chi?', 'Earth, rings, orbits, astronomy, gravity, satellites', '''
A second sunrise|What if a glowing arch stretched from one horizon to the other, every single night? Look up. Earth has rings.
Millions of orbits|Imagine millions of rocky fragments circling above the equator. Each follows its own orbit. The closer rocks race ahead of the distant ones.
On the equator|Your view depends on where you stand. At the equator, you see the thin edge of the rings slicing across the sky.
Winter shadow|Travel north and the line opens into a band. As the seasons change, that band could cast a moving shadow across Earth.
Crossing the ring|Now try launching a satellite through it. Even a pebble could hit like a bullet. Beautiful from below. A traffic nightmare above.
'''),
'stick': ('What If One Jump Took You Off an Asteroid?', 'Bitta sakrashda asteroiddan chiqib ketsangiz-chi?', 'asteroid, escape speed, space, physics, astronaut', '''
One small jump|You step out onto a tiny asteroid, bend your knees and jump. Ten seconds later, the ground is still getting farther away.
A tiny world|Imagine a round asteroid just one kilometer across, about twice as dense as water. We will ignore its spin.
Half a meter per second|Here, escape speed is only about half a meter per second. A person on Earth can jump upward several times faster.
No landing|Push off that hard and the asteroid still pulls you back. But its pull gets weaker with distance. You never land.
A lifeline|Your best friend out here might be a tether. Clip in before you jump, because waving your arms in a vacuum will not bring you home.
'''),
'micro': ('What If You Could Swim Inside a Drop of Pond Water?', 'Bir tomchi suv ichida suza olsangiz-chi?', 'pond water, microscopy, viscosity, paramecium, science', '''
A living ocean|Shrink to the size of a bacterium and dive into a single drop of pond water. Something huge glides past you.
A thousand oars|It is a paramecium. Those rippling hairs are cilia. They beat in coordinated waves, like thousands of tiny oars.
No coasting|You try to follow. One strong kick, and you stop almost instantly. At this scale, water resistance dominates your inertia.
A spinning tail|Watch a bacterium instead. A tiny motor spins a helical filament. Like a corkscrew, it drives the cell through the water.
Back to scale|Now zoom out. The giant, the swimmer and their entire ocean fit on the tip of a leaf. How many worlds did you walk past today?
'''),
'blueprint': ('What If an Elevator Could Power Your Neighborhood?', 'Lift mahallaga elektr bera olsa-chi?', 'gravity battery, energy storage, electric motor, engineering, grid', '''
The lights go out|It is seven in the evening. The sun has gone down, everyone is cooking dinner, and your neighborhood needs electricity. Somewhere under your street, a huge block starts to fall. A second later, the lights are back. Where did that power come from?
Run the clock back|Rewind to noon. Solar panels are making more electricity than the neighborhood can use. Instead of wasting it, imagine sending that extra power to a motor at the top of an old mine shaft.
One heavy passenger|Inside the shaft hangs a steel cage. Its only passenger is a block weighing one hundred metric tons. That is roughly the mass of sixty small cars. The motor winds a cable around a drum and lifts the block.
Lock it in place|At the top, a mechanical brake holds everything still. The motor switches off. The energy is now stored in the position of the block. It could sit there for hours without needing a motor to keep it up.
Reverse the motor|At dinner time, the controls release the brake. The block descends slowly. The cable turns the drum, and the motor now acts as a generator. The harder the generator pushes back, the more carefully you can control the descent.
Count the energy|But can one block really power a neighborhood? Multiply the mass in kilograms by the acceleration of gravity and the height. For a drop of one hundred meters, you get about ninety eight million joules.
Just 27 kilowatt-hours|That sounds enormous. Divide by three point six million and you get about twenty seven kilowatt hours, before any losses. At a steady one kilowatt per home, that is enough for twenty seven homes for just one hour.
Power versus time|Make the block descend twice as fast and you can get roughly twice the power. The catch? You run out of height in half the time. You have changed the rate of delivery, not the amount stored.
Go deeper|A shaft ten times deeper could store ten times as much energy with the same block. But the cable gets heavier. The structure needs to be stronger, and every moving part needs inspection. Friction and electrical losses take their share.
The real battery|So the secret is not a magical falling block. It is an empty space with a lot of height, a machine that can run both ways, and a place to put energy until the moment you need it.
'''),
'wave': ('What If Two Sounds Could Make Silence?', 'Ikkita tovush sukunat yaratishi mumkinmi?', 'sound waves, headphones, noise cancellation, frequency, interference', '''
The loudest trick|You are sitting beside an airplane engine. You put on headphones, press a button, and the deep roar almost disappears. Here is the strange part. The headphones just made another sound. So how did adding noise make your world quieter?
Air under pressure|Imagine one steady note from the engine. Air molecules move back and forth. The pressure at your ear rises a little, drops a little, then rises again. Draw those changes over time and a wave appears on the screen.
Stack two waves|Now play a second copy of that note. If both waves push at the same moment, the pressure changes add together. The peaks grow taller and the dips get deeper. You hear a louder note. So far, no surprises.
Half a cycle|Slide the second wave sideways. Stop when its peaks line up with the dips of the first wave. One sound is trying to raise the pressure by exactly the amount the other sound is trying to lower it.
Meet in the middle|Add those two numbers at every instant. The result is a flat line. At this particular point, for this one perfect note, the changing pressure disappears. Your eardrum has nothing from that note to follow.
Listen first|Real headphones use microphones to sample the noise around you. A processor works out what the speaker should play so that the two sounds arrive at your ear with opposite pressure changes. Some designs also measure what is left inside the ear cup.
Timing is everything|Consider a low hum at one hundred cycles per second. Each cycle lasts ten milliseconds. Half a cycle is five milliseconds. For a steady tone, that shift is enough to turn every peak into a dip.
A moving target|Now try a tone ten times higher. Half a cycle takes only half a millisecond. Even a small timing error matters. Move the ear cup slightly, and the distance the sound travels can change the result.
The sudden clap|A sudden clap is harder still. It contains many frequencies and arrives without warning. That is why a soft seal around your ears still matters. It physically blocks some of the sound that the electronics struggle to cancel.
A pocket of quiet|Take the headphones off and the engine is still roaring. You have not silenced the whole aircraft. You have made two tiny pockets of quiet, right where the sound would otherwise reach your ears.
''')}


def order(style,stamp):
    title,uz,tags,body=DATA[style]
    shots=[line.split('|') for line in body.strip().splitlines()]
    wide=len(shots)>5
    group=uuid.uuid5(uuid.NAMESPACE_URL,'quvonch/studio/4.5/v1')
    uid=str(uuid.uuid5(group,style))
    settings=dict(quality=1080,fps=30,seconds=180 if wide else 55,ratio='16:9' if wide else '9:16',
                  review=False,music=True,effects=True,subtitles=True,language='en',style=style,publish='library')
    plan=dict(title=title,uz=uz,tags=tags,script='\n'.join(x[1] for x in shots),
              description=shots[0][1]+'\n\n'+shots[-1][1]+'\n#WhatIf #Science'+('' if wide else ' #Shorts'),
              scenes=[dict(label=x[0],setting='space',symbol='🌎',motion='grow') for x in shots])
    return dict(id=uid,group=str(group),created=stamp,changed=stamp,priority=stamp,version='sample:'+uid,
                topic=title,action='start',settings=settings,mode='script',script=plan['script']),plan
