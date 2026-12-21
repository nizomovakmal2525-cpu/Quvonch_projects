"""Match a shot to the words spoken during it, even if a model split a sentence."""
import re
from math import sin,pi,cos
import art as a
from art import line,circle,box,label,WHITE,BLUE,GOLD,INK,glow
from animation.styles import MINT,PINK,ring
from animation.story import city,gravity
from animation.ocean import CUES

# Reusable illustrated subjects. Prefer the spoken subject over a shifted model label.
SUBJECTS=[
 ('electric pumps','fill','PUMPING WATER'), ('traffic lights|intersection','traffic','TRAFFIC LIGHTS'),
 ('train|carriage','train','RAIL TRANSPORT'),
 ('hospital','hospital','HOSPITAL'),
 ('midnight','night','MIDNIGHT'), ('milky way','stars','MILKY WAY'),
 ('solar panels|rooftop systems','solar','ROOFTOP SOLAR'),
 ('freezer.*forty eight','ice','48 HOURS'),
 ('refrigerator.*four hours','ice','4 HOURS'),
 ('tank.*fill|pumps start','fill','REFILLING'),
 ('water tower|tank.*battery','tank','STORED ENERGY'),
 ('shower|flush|tower drains','drain','WATER PRESSURE'),
 ('glass of water|kitchen tap','glass','WATER SUPPLY'),
 ('cell towers|towers.*batteries|network|overloaded|neighbors.*idea','signal','NETWORK LOAD'),
 ('phone|call','mobile','PHONE SIGNAL'),
 ('lights go out|power grid|blackout','blackout','POWER GRID'),
 ('generators|balance demand','motor','GENERATORS'),
 ('independently|circuits','lights','LOCAL POWER'),
]
def match(scenes,text,english=True):
    groups=[g for g in text.splitlines() if g.strip()]
    if len(groups)!=len(scenes):
        return scenes
    result=[]
    seen={}
    rules=[('ocean',CUES),('subject',SUBJECTS)] if english else []
    for group,source in zip(groups,scenes):
        scene=dict(source)
        for field,options in rules:
            hits=[(key,label) for pattern,key,label in options
                  if re.search(r'\b(?:'+pattern+r')\b',group,re.I)]
            if hits:
                key,caption=min(hits,key=lambda hit:seen.get(hit[0],0))
                scene.update({field:key,'label':caption})
                break
        else:
            shot=scene.get('cutaway')
            key=shot if shot and shot!='none' else scene.get('symbol','')
        # A returning subject becomes a new shot with its own animated detail.
        count=seen.get(key,0)
        seen[key]=count+1
        if count:
            scene['revisit']=count
        result.append(scene)
    return result


def paint(key,text,t,p):
    if key in ('solar','motor','lights','night'):
        gravity(key,text,t,p)
    elif key in ('blackout','hospital','stars'):
        if key=='stars':
            for i in range(320):
                x=(i*67)%1100-550
                y=(i*i*37)%400-222
                circle(x,y,1+i%3*.55,WHITE,.65+.35*sin(i+t))
            for i in range(130):
                glow(i*8-520,95-i*2+sin(27*i)*50,44,BLUE,.12)
        city(p,max(0,10-17*p) if key=='blackout' else 0)
        if key=='hospital':
            box(-115,-168,230,374,'164875')
            box(-62,-90,124,40,PINK)
            box(-20,-132,40,124,PINK)
            for i in range(12):
                box(-77+i%3*59,28+40*(i//3),36,26,GOLD if p>.22 else INK)
    elif key in ('glass','tank','drain','fill'):
        h={'tank':.84,'drain':.95-.85*p,'fill':.12+.83*p,'glass':.1+.75*p}[key]
        if key=='glass':
            line([(-290,-177),(0,-177),(0,-128)],32,WHITE)
            line([(0,-120),(0,166-h*249)],13,BLUE)
            for i in range(7):circle(0,-124+(i*37+270*t)%(275-h*249),9,MINT)
        else:
            for d in (-1,1):
                line([(d*126,68),(d*157,207)],12,WHITE)
                line([(d*126,68),(-d*157,207)],5,BLUE)
            a.pen.save()
            a.pen.translate(0,-91)
        box(-169,166-h*249,338,h*249,BLUE,.66)
        line([(x,166-h*249+4*sin(t*5+x*.045)) for x in range(-169,170,3)],6,MINT)
        line([(-173,-90),(-173,170),(173,170),(173,-90)],9,WHITE)
        if key!='glass':
            line([(-183,-90),(0,-126),(183,-90)],9,WHITE)
            a.pen.restore()
    elif key=='mobile':
        box(-115,-197,230,398,WHITE)
        box(-105,-187,210,378,INK)
        for i in range(4):box(-81+i*13,-131-i*10,9,13+i*10,MINT)
        for i in range(3):ring(0,30,35+(t*55+23*i)%69,BLUE,4,.5)
        circle(0,30,32,PINK)
        label(0,42,'×',38,WHITE)
    elif key=='signal':
        for d in [-1,1]:
            line([(d*86,190),(0,-130)],11,WHITE)
            for i in range(4):
                r=35+(t*95+57*i)%249
                q=0 if d>0 else pi
                ring(0,-105,r,BLUE if p<.5 else PINK,8,1-r/330,q-.39,q+.39)
        circle(0,-105,19,GOLD)
    elif key=='traffic':
        box(-85,-192,170,387,INK)
        for i,col in enumerate([PINK,GOLD,MINT]):
            circle(0,i*120-119,49,col,1 if p<.19 and not i else .18)
        for d in [-1,1]:
            x=d*(465-253*(1-(1-p)**4))
            box(x-86,107,172,54,BLUE)
            box(x-44,67,88,48,WHITE)
            for k in [-1,1]:circle(x+53*k,164,20,INK)
    elif key=='train':
        x=-530+610*(1-(1-p)**4)
        for i in range(3):
            left=x+(i-1)*300-146
            box(left,-82,291,177,WHITE)
            for k in range(4):box(left+11+69*k,-64,57,76,GOLD if p>.4 else INK)
            for k in [54,233]:circle(left+k,104,27,INK)
        line([(-600,132),(600,132)],9,BLUE)
    else:
        for i in range(6):
            q=i*pi/3+t*.2
            line([(0,0),(153*cos(q),153*sin(q))],12,BLUE)
            for d in [-1,1]:
                line([(95*cos(q),95*sin(q)),(143*cos(q+d*.33),143*sin(q+d*.33))],8,WHITE)
        ring(0,0,185,MINT,9,1,-pi/2,2*pi*p-pi/2)
