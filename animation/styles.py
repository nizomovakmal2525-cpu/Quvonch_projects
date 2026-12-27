"""Original vector scenes for Studio. Camera easing ported from Lemo-Opuscar
core/lib.js (439b98a, SecondFirst Pty Ltd, see LEMO-MIT.txt)."""
from math import sin, cos, pi, tau, exp, sqrt
import art as a
from art import line, box, circle, oval, glow, label, WHITE, INK, GOLD, BLUE
from atlas.movie import sprite

COLORS={'scale':('0b1029','342065','fbc87e'),'stick':('16203e','643f68','ffbc61'),
        'micro':('03242d','075153','8dffbb'),'blueprint':('061a32','0e457a','62ebff'),
        'wave':('100f23','252047','6effca')}
MINT='5bffd2'
PINK='ff7799'


def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)


def spring(t,k=7,z=.35):
    return 1-exp(-z*k*t)*cos(k*sqrt(1-z*z)*t*1.6)


def ring(x,y,r,col,w=2,alpha=1,start=0,end=tau):
    c=a.pen
    c.new_path()
    c.arc(x,y,r,start,end)
    c.set_line_width(w)
    a.paint(col,alpha)
    c.stroke()


def ground(style,w,h,j):
    top,low,col=COLORS[style]
    a.gradient([(0,top),(h/2100,low),(h/1280,top)])
    if style in ('blueprint','wave'):
        for x in range(0,w,32):
            line([(x,0),(x,h)],1,col,.13 if x%160==0 else .048)
        for y in range(0,h,32):
            line([(0,y),(w,y)],1,col,.13 if y%160==0 else .048)
    else:
        for k in range(112):
            x=(k*317+j*79)%w
            y=(k*k*39+13*k)%h
            circle(x,y,.6+k%4*.4,WHITE,.18+.13*(k%5))


def orbit(j,t,p):
    c=a.pen
    c.save()
    c.rotate([-.33,-.16,-.02,-.46,.25][j%5]+.04*sin(t*.6))
    squash=[.30,.58,.015,.44,.25][j%5]
    for front in (False,True):
        if front:
            a.planet(0,0,122,t*1.8)
            if j%5==3:
                c.save()
                c.arc(0,0,122,0,tau)
                c.clip()
                line([(-140,-40),(140,-40)],30,INK,.58)
                c.restore()
        start=0 if front else pi
        c.save()
        c.scale(1,squash)
        for i in range(14):
            ring(0,0,158+i*8,GOLD if i%3 else WHITE,6,.16 if i in (3,9) else .72,start,start+pi)
        c.restore()
        for i in range(70):
            r=155+((i*37)%116)
            u=(i*2.4+t*1.3*(170/r)**1.5)%tau
            if (u<pi)==front:
                circle(r*cos(u),r*squash*sin(u),1.7+i%4,WHITE if i%3 else 'dc8846',.92)
    if j%5==4:
        sprite('🛰️',190-340*p,-195+375*p,83,.4+t*.2)
    c.restore()


def jumper(j,t,p,act=None):
    c=a.pen
    u=smooth(p)
    a.planet(-184,-136,44,t)
    y=166
    if j==0:
        height=280*smooth(p*1.6-.2)
    elif j==4:
        height=255*sin(pi*u)
    else:
        height=160+55*sin(t*.6) if j!=3 else 120+200*u
    x=-75+155*u
    c.save()
    c.translate(0,y+210)
    c.arc(0,0,214,0,tau)
    c.clip()
    circle(0,0,214,'ac90ab')
    for i in range(17):
        xx=190*sin(i*5.7)
        yy=-195+12*i
        oval(xx,yy,18+i%4*8,8+i%3*5,'795c85')
        oval(xx,yy-3,16+i%4*8,6+i%3*5,'57486b')
    c.restore()
    ring(0,y+210,214,'ffd1b0',5,.95,pi,2*pi)
    if j in (1,2):
        line([(-212,134),(212,134)],2,WHITE,.55)
        for xx in [-212,212]:
            line([(xx,120),(xx,148)],3,WHITE)
        label(0,115,'1 km' if j==1 else '≈ 0.5 m/s',26,GOLD)
    if j==4:
        line([(0,162),(x,76-height)],4,MINT)
        circle(0,162,9,GOLD)
    if j==0 and height<90:
        for i in range(12):
            circle(x+sin(i)*height,155-height*.55*abs(cos(i)),4,GOLD,1-height/90)
    c.save()
    c.translate(x,166-height)
    c.rotate(.18*sin(t))
    astra(0,0,1,t,'wave' if j%2 else 'shock',act)
    c.restore()


def astra(x,y,size,t,pose,act=None):
    c=a.pen
    c.save()
    c.translate(x,y)
    c.scale(size,size)
    head=a.actor(0,0,.54,t,pose,act)
    if head:
        c.translate(head[0],head[1]+134)
    circle(0,-134,38,WHITE)
    oval(4,-134,31,24,'192447')
    if act:
        from animation.acting import draw_face
        draw_face(a,4,-135,t,act,MINT)
        c.restore()
        return
    oval(-9,-146,12,4,BLUE)
    for xx in (-7,13):
        oval(xx,-132,3,6,MINT)
    c.restore()


def specimen(j,t,p):
    c=a.pen
    c.save()
    ring(0,0,250,MINT,3,.58)
    ring(0,0,260,WHITE,1,.44)
    c.arc(0,0,249,0,tau)
    c.clip()
    circle(0,0,250,'032e38')
    for i in range(59):
        x=260*sin(58*i+t*.096)+5*sin(3*t+i)
        y=260*cos(35*i+t*.12)
        r=2+(i%6)**2*.55
        circle(x,y,r,MINT,.14)
        ring(x,y,r,BLUE,1,.42)
    c.save()
    c.translate(52*sin(t*.75),42*cos(t*.62))
    c.rotate(t*.38-.7)
    size=[.83,1.34,.56,.35,.95-.85*p][j%5]
    c.scale(size,size)
    for i in range(84):
        u=tau*i/84
        x,y=81*cos(u),157*sin(u)
        v=u+.63*sin(7*t-12*u)
        line([(x,y),(x+18*cos(v),y+18*sin(v))],2,MINT,.9)
    for i in range(4):
        oval(0,0,82-i*3,158-i*4,MINT,.24 if not i else .1)
    for i in range(24):
        circle(56*sin(i*1.9+t*.32),112*cos(i*1.9+t*.32),2+i%6,'cef88b',.62)
    oval(0,-28,33,53,'15706f')
    oval(0,-28,29,49,'ffba83',.82)
    oval(-5,-34,19,33,'ff7d81')
    for x,y in [(19,81),(-18,-102)]:
        circle(x,y,14+4*sin(t*3),WHITE,.7)
        circle(x,y,11+4*sin(t*3),'13666e')
    c.restore()
    if j in (2,3):
        xx=-125+230*(min(1,p*2) if j==2 else p)
        line([(xx-i,85+11*sin(i*.18-12*t)) for i in range(0,115,3)],3,GOLD)
        oval(xx,85,37,16,GOLD)
        oval(xx+5,84,23,9,'e37652')
    c.restore()
    for i in range(60):
        u=i*pi/30
        r=276 if i%5==0 else 267
        line([(262*cos(u),262*sin(u)),(r*cos(u),r*sin(u))],2,WHITE,.55)


def gear(x,y,r,t,col):
    c=a.pen
    c.save()
    c.translate(x,y)
    c.rotate(t)
    for i in range(12):
        c.rotate(pi/6)
        box(-r*.09,-r*1.13,r*.18,r*.26,col,.95)
    ring(0,0,r*.86,col,r*.19)
    for i in range(6):
        c.rotate(pi/3)
        line([(0,0),(0,r*.83)],r*.1,col)
    circle(0,0,r*.25,col)
    circle(0,0,r*.1,INK)
    c.restore()


def hoist(j,t,p):
    c=a.pen
    ink='7edfff'
    u=smooth(p)
    lift=[1-u,u,u,1,1-u,.85,.4,1-(p*2)%1,u,1-u][j%10]
    y=123-290*lift
    for x in (-100,100):
        line([(x,-176),(x,202)],5,ink)
        for k in range(10):
            yy=-165+37*k
            line([(x,yy),(x*1.24,yy+18),(x,yy+37)],2,ink,.68)
    for k in range(12):
        yy=-170+k*32
        line([(-74,yy),(74,yy)],1,ink,.25)
    gear(0,-216,40,lift*8,WHITE)
    gear(76,-216,32,-lift*8,GOLD)
    for x in (-36,36):
        line([(x,-214),(x,y)],3,WHITE)
    box(-72,y,144,69,'153765')
    for i in range(3):
        box(-66+i*45,y+5,41,59,ink,.56)
    line([(-72,y),(-72,y+69),(72,y+69),(72,y),(-72,y)],3,WHITE)
    label(0,y+44,'100 t',25,WHITE)
    line([(-172,-165),(-172,190)],2,WHITE,.72)
    for k in range(11):
        line([(-172,k*35-165),(-156,k*35-165)],2,WHITE,.7)
    label(-222,20,'1 km' if j==8 else '100 m',21,WHITE,83)
    for k in range(10):
        box(164,120-k*25,63,19,MINT if k<round(10*lift) else ink,1 if k<round(10*lift) else .18)
    line([(194,-136),(194,-213),(118,-213)],2,MINT)
    for i in range(4):
        circle(194,-205+((t*45 if j in (1,2,8) else -t*45)+i*18)%72,3,GOLD)
    if j in (1,2):
        circle(-192,-204,22,GOLD)
        for i in range(12):
            ang=pi*i/6+t*.25
            line([(-192+r*cos(ang),-204+r*sin(ang)) for r in (28,37)],3,GOLD)
    else:
        for i in range(10):
            x=i*48-240
            h=27+(i*23)%38
            box(x,270-h,41,h,'15375e')
            for k in range(6):
                box(x+6+11*(k%3),276-h+10*(k//3),6,6,GOLD,.25+.75*(i<=10*(1-lift)))
    if j in (5,6,7):
        box(-108,221,216,44,"061a32",.98)
        label(0,252,['98 MJ','27 kWh','2× P   /   ½ t'][j-5],26,GOLD)


def sound(j,t,p):
    c=a.pen
    if j in (0,5,8,9):
        c.save()
        c.translate(0,-124)
        ring(0,14,87,WHITE,15,1,pi,tau)
        ring(0,14,72,PINK,4,1,pi,tau)
        for d in (-1,1):
            line([(88*d,10),(88*d,58)],30,MINT)
            line([(68*d,10),(68*d,58)],13,WHITE)
            for i in range(3):
                r=25+(t*58+i*33)%99
                ring(105*d,30,r,PINK,4,1-r/132,(-.7 if d>0 else pi-.7),(.7 if d>0 else pi+.7))
        c.restore()
    offset=pi*([.1,0,0,smooth(p),1,1,1,1+.22*sin(t*2),.7,1][j%10])
    freq=.04 if j!=7 else .04+.095*smooth(p)
    def wave(x,phase):
        return sin(x*freq-t*3+phase)
    single=j in (0,5,8,9)
    for k,(y,col) in enumerate(zip((24,100,192) if single else (-146,0,152),(MINT,PINK,GOLD))):
        line([(-252,y),(252,y)],2,WHITE,.32)
        amp=23 if single else 44
        points=[]
        for x in range(-236,237,3):
            v=wave(x,0)
            w=wave(x,offset)
            if j==8:
                v+=sin(x*.57)*exp(-((x-330*p+150)/20)**2)
            points.append((x,y+amp*(v,w,v+w)[k]))
        line(points,10,col,.11)
        line(points,4,col)
        circle(*points[int(p*(len(points)-1))],6,WHITE)
        label(-270,y+7,['A','B','='][k],22,col)
    if j in (4,6,9):
        label(0,254,'A + B = 0',24,GOLD)


def draw(style,scene,j,t,p,w,h,custom):
    c=a.pen
    if scene.get('ocean') and not scene.get('revisit'):
        from animation.ocean import draw as ocean
        return ocean(scene['ocean'],t,p,w,h)
    ground(style,w,h,j)
    accent=COLORS[style][2]
    c.save()
    c.translate(640 if w>h else w/2,338 if w>h else 647 if h>w else 350)
    size=(.84 if w>h else 1 if h>w else .60)
    zoom=size*(.93+.11*smooth(p)+.04*spring(t*2))
    c.scale(zoom,zoom)
    c.translate(10*sin(t*.39+j),7*cos(t*.5))
    shot=scene.get('cutaway')
    if scene.get('revisit') and not custom:
        # Alternate a moving detail, comparison and orbital view, instead of replaying a clip.
        turn=scene['revisit']
        # Change the camera path as well as the composition on successive returns.
        angle=(turn-1)*2.39996
        c.translate(62*sin(angle)*cos(pi*p),48*cos(angle)*sin(pi*p))
        c.rotate(.25*sin(angle)*(2*p-1))
        sign=1 if turn%2 else -1
        span=180 if w>h else 95
        x=sign*span*(2*smooth(p)-1)
        if turn%3==1:
            ring(0,0,184,accent,6,.75,-pi/2,tau*p-pi/2)
            sprite(scene['symbol'],0,0,185+117*smooth(p),.14*sin(t))
        elif turn%3==2:
            for side in [-1,1]:
                sprite(scene['symbol'],side*span,0,153+75*side*sin(pi*p),0)
            line([(0,-130),(0,130)],4,accent)
        else:
            for k in range(6):
                circle(x-19*k*sign,79*sin(t-.15*k),16-k*2,accent,.75-k*.1)
            sprite(scene['symbol'],x,79*sin(t),206,.22*cos(t))
    elif scene.get('subject') and not custom:
        from animation.visual_cues import paint
        if w<=h:c.scale(.56,.56)
        paint(scene['subject'],scene['label'],t,p)
    elif not custom and shot in ('jet','phones','quiet','chip','air','burst','flat','trace','shift','zero',
                                'solar','motor','gear','brake','night','lights','energy'):
        from animation.story import acoustic,gravity
        if w<=h:
            c.scale(.55,.55)
        if shot in ('solar','motor','gear','brake','night','lights','energy'):
            gravity(shot,'',t,p)
        else:
            acoustic(shot,'',t,p)
    elif custom and style=='stick':
        jumper(j,t,p,scene.get('_acting'))
    elif custom:
        {'scale':orbit,'stick':jumper,'micro':specimen,'blueprint':hoist,'wave':sound}[style](j,t,p)
    else:
        if style=='scale':
            a.planet(0,0,115,t)
            ring(0,0,213,accent,2,.5)
        elif style=='micro':
            specimen(j,t,p)
        elif style=='stick':
            astra(-137,212,1.35,t,'run' if scene['motion']=='race' else 'wave',scene.get('_acting'))
        elif style=='blueprint':
            gear(-120,55,100,t*.7,BLUE)
            gear(60,160,96,-t*.7,WHITE)
        else:
            sound(3,t,p)
        q=t*1.2
        x,y,r={'orbit':(213*cos(q),213*sin(q),97),'fall':(42,-190+338*((p*3)%1)**2,129),
            'wave':(80,67*sin(q),147),'lift':(70,130-310*p,144),
            'race':(-120+320*p,31,126),'pendulum':(170*sin(q),90*cos(q),134),
            'freeze':(210*min(.5,p),-60,150)}.get(scene['motion'],(85,-65,85+108*p))
        if scene['motion']=='multiply':
            for i in range(1+int(p*7)):
                sprite(scene['symbol'],150*cos(i*pi/4),150*sin(i*pi/4),76)
        else:
            if scene['motion']=='compare':
                sprite(scene['symbol'],-125,-65,84)
            sprite(scene['symbol'],x,y,r,.12*sin(q))
    c.restore()
    return accent


def annotation(style,j,t,p):
    """Second track of changing measurements for the two landscape stories."""
    c=a.pen
    c.save()
    c.translate(270,474)
    mint=COLORS[style][2]
    if style=='blueprint':
        items=['GRID  /  19:00','SOLAR  /  12:00','100,000 kg','BRAKE  /  LOCKED',
               'GENERATOR  /  ON','E = m × g × h','98 MJ ÷ 3.6','SPEED × 2','HEIGHT × 10','STORAGE  /  GRAVITY']
        values=[1-p,p,p,1,1-p,p,p,1-(2*p)%1,p,1-p]
        for k in range(24):
            box(-184+k*15,14,11,20,GOLD if k<round(24*values[j]) else BLUE,
                1 if k<round(24*values[j]) else .23)
    else:
        items=['ENGINE  /  CABIN','PRESSURE  /  TIME','A + A = 2A','PHASE  /  0° → 180°','A − A = 0',
               'MIC  →  DSP  →  EAR','100 Hz  /  5 ms','1,000 Hz  /  0.5 ms','TRANSIENT','LOCAL CANCELLATION']
        for k in range(39):
            size=(1.5 if j in (4,9) else 5+16*abs(sin(t*3+k*.26))*abs(cos(t*.4+k*.3)))
            box(-172+k*9,23-size,5,2*size,PINK if k>23 else MINT,.9)
    label(0,-13,items[j],22,mint,420)
    c.restore()
