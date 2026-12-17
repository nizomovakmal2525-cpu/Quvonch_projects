"""Procedural night streets and articulated actors, in 720 x 1280 coordinates."""
import math
from math import sin, cos, pi
import random
from functools import lru_cache
import cairocffi as ca

GOLD='ffd279'
WHITE='fff7e8'
INK='100f1c'
RED='ff623c'
BLUE='81deff'
KINDS='city run race meter track ball freeze distance brake energy stop walk end'.split()


@lru_cache(None)
def rgb(color):
    return tuple(v/255 for v in bytes.fromhex(color))


def paint(col, alpha=1):
    pen.set_source_rgba(*rgb(col),alpha)


def circle(x,y,r,col,alpha=1):
    pen.arc(x,y,r,0,2*pi)
    paint(col,alpha)
    pen.fill()


def box(x,y,w,h,col,alpha=1):
    pen.rectangle(x,y,w,h)
    paint(col,alpha)
    pen.fill()


def line(points,w,col,alpha=1):
    pen.move_to(*points[0])
    for point in points[1:]:
        pen.line_to(*point)
    pen.set_line_width(w)
    paint(col,alpha)
    pen.stroke()


def glow(x,y,r,col,a):
    g=ca.RadialGradient(x,y,0,x,y,r)
    for p,k in [(0,1),(.35,.43),(1,0)]:
        g.add_color_stop_rgba(p,*rgb(col),k*a)
    pen.set_source(g)
    pen.arc(x,y,r,0,2*pi)
    pen.fill()


def gradient(colors):
    g=ca.LinearGradient(0,0,0,1280)
    for p,col in colors:
        g.add_color_stop_rgb(p,*rgb(col))
    pen.set_source(g)
    pen.paint()


def font(size):
    pen.select_font_face('DejaVu Sans',ca.FONT_SLANT_NORMAL,ca.FONT_WEIGHT_BOLD)
    pen.set_font_size(size)


def label(x,y,text,size,col=WHITE,width=650):
    font(size)
    length=pen.text_extents(text)[4]
    if length>width:
        font(size*width/length)
        length=width
    for dy,color in [(3,INK),(0,col)]:
        pen.move_to(x-length/2,y+dy)
        paint(color)
        pen.show_text(text)
    pen.new_path()


def sky(t,diagram):
    gradient([(0,'080e20'),(.53,'162741' if diagram else '634461'),
              (.70,'12203b' if diagram else 'fda073'),(1,'111122')])
    rng=random.Random(37)
    for i in range(90):
        circle(rng.randrange(720),rng.randrange(800),rng.uniform(.5,2),WHITE,.45+.3*sin(i+t*2))
    if diagram:
        for x in range(0,721,60):
            box(x,0,1,1280,BLUE,.045)
        for y in range(0,1280,60):
            box(0,y,720,1,BLUE,.045)
    else:
        glow(551,393,191,'ffc491',.47)
        circle(551,393,43,'fff3da')


def street(scroll):
    for layer,(step,depth,color) in enumerate([(79,.09,'50374f'),(133,.26,'32283f'),(194,.69,'211e32')]):
        base=math.floor(scroll*depth/step)
        for i in range(base-1,base+int(720/step)+2):
            x=i*step-scroll*depth
            rng=random.Random(i*100+layer)
            top=rng.randint(433+layer*65,677+layer*38)
            w=step-12
            box(x,top,w,902-top,color)
            box(x+17,top-17,w*.25,20,color)
            box(x,top,w,3,'e6a997',.45)
            for row in range(top+23,865,36+layer*18):
                for j in range(3):
                    wx=x+10+j*(w-10)/3
                    lit=rng.random()<.32
                    box(wx,row,w*.19,17+layer*10,GOLD if lit else INK,.88 if lit else .43)
                    if lit and layer==2:
                        glow(wx+14,row+16,60,GOLD,.19)
    box(0,900,720,380,'171528')
    box(0,899,720,4,'ffa97e')
    for i in range(-1,6):
        box(i*180-scroll%180,971,92,5,'ebc7ba',.45)
    for x in range(0,720,90):
        line([(x,900),(x+(x-360)*1.4,1279)],1,'715071',.17)


def actor(x,y,scale,t,pose):
    pen.save()
    pen.translate(x,y)
    pen.scale(scale,scale)
    moving=pose in ('run','walk')
    stride=2*pi*t*(2.65 if pose=='run' else 1.06)
    wave=sin(stride) if moving else 0
    bob=(abs(wave)*13 if moving else 2*sin(4*t))
    lean={'run':31,'brake':-32,'walk':6,'tired':25}.get(pose,0)
    hip=(0,-113-bob)
    shoulder=(lean,-187-bob+(20 if pose=='tired' else 0))
    line([(-61,0),(62,0)],12,INK,.65)
    for side in (-1,1):
        if moving:
            extent=76 if pose=='run' else 42
            foot=(side*extent*wave,-7-max(0,side*cos(stride))*(68 if pose=='run' else 22))
        else:
            foot=(side*(73 if pose=='brake' else 22),-7)
        dx,dy=foot[0],foot[1]-hip[1]
        length=math.hypot(dx,dy)
        bend=math.sqrt(max(0,56**2-(length/2)**2))
        knee=(dx/2+dy*bend/length,hip[1]+dy/2-dx*bend/length)
        for w,col in [(16,'b69696'),(13,INK)]:
            line([hip,knee,foot],w,col)
        line([foot,(foot[0]+15,foot[1])],13,INK)
        line([(foot[0]-4,foot[1]+6),(foot[0]+19,foot[1]+6)],3,GOLD)
    for side in (-1,1):
        if side==1:
            line([shoulder,hip],42,RED)
            line([(shoulder[0]-12,shoulder[1]),(-12,hip[1])],4,'ffbd83')
        ex,ey=shoulder[0]-side*(44*wave if moving else 26),shoulder[1]+38
        hand=(ex+(38 if moving else 0),ey+(-side*wave*34 if moving else 37))
        if pose=='brake':
            hand=(ex+55,ey-27)
        if pose=='wave' and side==1:
            ey-=49
            hand=(ex+22*sin(t*8)+19,ey-39)
        line([shoulder,(ex,ey),hand],15,INK)
        line([shoulder,(ex,ey)],20,RED if side==1 else 'bb412d')
        circle(*hand,9,INK)
    hx,hy=shoulder[0]+lean*.37,shoulder[1]-47
    circle(hx,hy,43,'ffcd93')
    circle(hx+1,hy+1,41,INK)
    for ex in (hx+3,hx+26):
        if (t+.8)%3.1<.12:
            box(ex-4,hy,8,2,WHITE)
        else:
            circle(ex,hy,4.6,WHITE)
    if pose in ('brake','shock'):
        circle(hx+15,hy+16,6,WHITE)
    else:
        line([(hx+8,hy+14),(hx+15,hy+18),(hx+22,hy+14)],3,WHITE)
    pen.restore()


def bus(x):
    pen.save()
    pen.translate(x,690)
    line([(-145,95),(145,95)],161,'de774b')
    box(-204,29,407,88,'23324b')
    for j in range(5):
        box(-196+j*81,35,67,75,'76a1b1')
    circle(151,69,23,INK)
    circle(158,66,4,WHITE)
    circle(168,66,4,WHITE)
    box(-210,135,414,8,GOLD)
    for j in [-141,140]:
        circle(j,178,37,INK)
        circle(j,178,18,'8b7784')
    glow(207,135,83,GOLD,.7)
    pen.restore()


def ball(x,y,t):
    pen.save()
    pen.translate(x,y)
    pen.rotate(-t*6)
    circle(0,0,38,'ffaf38')
    for a in range(4):
        pen.rotate(pi/2)
        line([(-36,0),(36,0)],3,'733f38')
        line([(-26,25),(0,17),(26,25)],3,'733f38')
    pen.restore()


def diagram(kind,p,t):
    u=min(1,p*1.35)
    if kind=='meter':
        for i in range(51):
            a=pi*(.85+i*.026)
            def point(r):
                return (360+r*cos(a),672+r*sin(a))
            line([point(212 if i%5 else 190),point(230)],5,GOLD if i<=50*u else '46516b')
        a=pi*(.85+u*1.3)
        line([(360,672),point(172)],7,RED)
        circle(360,672,15,WHITE)
        label(360,851,f'{27.78*u:.1f}'.replace('.',',')+' M/S',73,GOLD)
    elif kind=='energy':
        for i,(name,factor,color) in enumerate([('1×',1,BLUE),('2×',4,GOLD)]):
            y=541+i*188
            label(103,y+17,name,47)
            box(169,y-41,432,82,WHITE,.08)
            box(169,y-41,108*factor*u,82,color)
            label(657,y+16,str(factor)+'×',36,color)
        label(360,895,'HARAKAT ENERGIYASI',28)
    else:
        duration,distance=(3.6,100) if kind=='track' else (.5,13.89)
        label(360,497,f'{duration*u:.2f} S'.replace('.',','),62,BLUE)
        for x in range(90,631,54):
            box(x,832,2,27,WHITE,.65)
        line([(90,832),(630,832)],3,WHITE)
        line([(90,832),(90+540*u,832)],8,GOLD)
        actor(90+540*u,814,.69,t,'run' if u<1 else 'stand')
        label(360,929,f'{distance*u:.1f} M'.replace('.',','),46,GOLD)


def action(kind,p,t):
    if kind in ('meter','energy','track','distance'):
        sky(t,True)
        diagram(kind,p,t)
        return
    sky(t,False)
    scroll={'run':1450,'race':1950,'walk':120,'ball':155}.get(kind,0)*t
    if kind=='brake':
        scroll=1500*(1-(1-p)**3)
    street(scroll)
    if kind=='race':
        bus(950-1370*p)
    if kind in ('run','race','brake'):
        for i in range(23):
            x=800-(t*1290+i*143)%1070
            y=538+i*19
            line([(x,y),(x+60+i*3,y)],2,WHITE,.27*(1-p if kind=='brake' else 1))
    x,scale,pose=351,1.26,'stand'
    if kind in ('run','race'):
        x,pose=140+420*p,'run'
    elif kind=='walk':
        x,pose=82+540*p,'walk'
    elif kind in ('ball','freeze'):
        x,pose=162,'shock'
        ball(780-330*p if kind=='ball' else 450,891,t if kind=='ball' else 0)
        if kind=='freeze':
            glow(450,889,110,RED,.37)
            label(448,737,'!',86,RED)
    elif kind=='brake':
        x,pose=100+315*(1-(1-p)**3),'brake'
        for i in range(38):
            q=(p*6+i*.071)%1
            circle(x+80-q*330,929-210*q*(1-q)*(1+i%3),4*(1-q),GOLD,(1-q)*(1-p))
    elif kind=='stop':
        x,pose=410,'tired'
        ball(667-955*min(1,p*2),953,t)
    elif kind=='end':
        pose='wave'
        label(360,336,'TEZLIK   /   VAQT',40,BLUE)
    elif kind=='city':
        scale=1.05+p*.41
        glow(x,690,284,GOLD,.31)
    actor(x,933,scale,t,pose)


def captions(words,index):
    font(43)
    groups=[[]]
    for i,word in enumerate(words):
        w=word.upper()
        if groups[-1] and (len(groups[-1])>=4 or
                sum(item[2]+14 for item in groups[-1])+pen.text_extents(w)[4]>639):
            groups.append([])
        groups[-1].append((i,w,min(630,pen.text_extents(w)[4])))
    group=next(g for g in groups if g[0][0]<=index<=g[-1][0])
    x=360-(sum(item[2] for item in group)+14*(len(group)-1))/2
    for i,w,width in group:
        label(x+width/2,1065,w,43,GOLD if i==index else WHITE,width)
        x+=width+14


def draw(surface,kind,title,words,index,p,t):
    global pen
    pen=ca.Context(surface)
    pen.set_line_cap(ca.LINE_CAP_ROUND)
    pen.set_line_join(ca.LINE_JOIN_ROUND)
    if kind in ('freeze','stop','race','ball'):
        # Zoom toward the important action, leaving captions in screen space.
        z = 1 + (.31 if kind=='freeze' else .13) * (1-(1-p)**3)
        pen.save()
        pen.translate(360,738)
        pen.scale(z,z)
        pen.translate(-360,-738)
        action(kind,p,t)
        pen.restore()
    else:
        action(kind,p,t)
    vignette=ca.RadialGradient(360,645,230,360,645,755)
    vignette.add_color_stop_rgba(0,0,0,0,0)
    vignette.add_color_stop_rgba(1,0,0,0,.62)
    pen.set_source(vignette)
    pen.paint()
    glow(360,258,243,GOLD,.09)
    label(360,262+24*math.exp(-10*t),title,64,GOLD)
    captions(words,index)
    if t<.13:
        box(0,0,720,1280,'ffe0b1',.19*(1-t/.13))
