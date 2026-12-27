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


ENGLISH_LABELS = {
    'HARAKAT ENERGIYASI':'KINETIC ENERGY',
    'TEZLIK   /   VAQT':'SPEED   /   TIME',
    'OYDAN CHIQISH TEZLIGI':'LUNAR ESCAPE SPEED',
    'YER':'EARTH', 'OY':'MOON', 'TORTISH KUCHI':'GRAVITY',
    'AYLANISH':'SPINNING', 'TO‘XTADI':'STOPPED', 'EKVATOR':'EQUATOR',
    'INERSIYA':'INERTIA', 'AKS ETGAN NUR':'REFLECTED LIGHT',
    'SONIYA':'SECONDS', 'DAQIQA':'MINUTES', 'VAQT':'TIME',
    'YORUG‘LIK':'LIGHT', 'TOVUSH':'SOUND', 'QALAM':'PENCIL',
    'NUR OLDIN KELADI':'LIGHT ARRIVES FIRST',
}
english_diagram = False


def english_label(text):
    if text in ENGLISH_LABELS:
        return ENGLISH_LABELS[text]
    return (text.replace(' KM/SOAT',' KM/H').replace(' KUN',' DAYS')
            .replace(' DAQIQA',' MINUTES').replace(' MLN KM',' MILLION KM')
            .replace(',', '.').replace('300 000', '300,000').replace('1 000', '1,000'))


def label(x,y,text,size,col=WHITE,width=650):
    if english_diagram:
        text=english_label(text)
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


def actor(x,y,scale,t,pose,act=None):
    pen.save()
    pen.translate(x,y)
    pen.scale(scale,scale)
    moving=pose in ('run','walk')
    stride=2*pi*t*(2.65 if pose=='run' else 1.06)
    wave=sin(stride) if moving else 0
    bob=(abs(wave)*13 if moving else 2*sin(4*t))
    lean={'run':31,'brake':-32,'walk':6,'tired':25}.get(pose,0)
    if act:
        level=act['level']
        lean+=level*{'afraid':-16,'curious':12,'sad':8,'determined':10}.get(act['emotion'],0)
        bob+=act['pulse']*{'happy':8,'surprised':10,'sad':-6}.get(act['emotion'],0)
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
        if pose=="carry":
            continue
        ex,ey=shoulder[0]-side*(44*wave if moving else 26),shoulder[1]+38
        hand=(ex+(38 if moving else 0),ey+(-side*wave*34 if moving else 37))
        if pose=='brake':
            hand=(ex+55,ey-27)
        if pose=='wave' and side==1:
            ey-=49
            hand=(ex+22*sin(t*8)+19,ey-39)
        if act and not moving and pose!='brake':
            lift={'afraid':1,'surprised':1,'happy':.88,'determined':.57,'curious':.52 if side==1 else .08}.get(act['emotion'],0)
            angle=lift*level*2.25
            ex,ey=shoulder[0]+side*39*sin(.4+.62*angle),shoulder[1]+39*cos(.4+.62*angle)
            hand=ex+side*39*sin(angle*1.4),ey+39*cos(angle*1.4)
        line([shoulder,(ex,ey),hand],15,INK)
        line([shoulder,(ex,ey)],20,RED if side==1 else 'bb412d')
        circle(*hand,9,INK)
    hx,hy=shoulder[0]+lean*.37,shoulder[1]-47
    circle(hx,hy,43,'ffcd93')
    circle(hx+1,hy+1,41,INK)
    if act:
        from animation.acting import draw_face
        import sys
        draw_face(sys.modules[__name__],hx+13,hy,t,act,WHITE)
        pen.restore()
        return hx*scale,hy*scale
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


def action(kind,p,t,language="uz",word=0):
    if kind.startswith("how_"):
        from how import episodes
        _, name, number = kind.split("_")
        episodes[name](int(number),p,t)
        return
    if kind.startswith("lab_"):
        from lab import episodes
        _, name, number = kind.split("_")
        episodes[name](int(number),p,t)
        return
    if kind.startswith("new_"):
        from wonders import episodes
        _, name, number = kind.split("_")
        episodes[name](int(number),p,t)
        return
    if kind.startswith("story_"):
        from stories import scene
        _, name, number = kind.split("_")
        scene(name,int(number),p,t)
        return
    if kind.startswith("tick_"):
        time_story(kind[5:],p,t,language,word)
        return
    if kind.startswith("luna_"):
        lunar(kind[5:],p,t)
        return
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


def draw(surface,kind,title,words,index,p,t,language="uz"):
    global pen, english_diagram
    english_diagram=language.startswith("en")
    pen=ca.Context(surface)
    pen.set_line_cap(ca.LINE_CAP_ROUND)
    pen.set_line_join(ca.LINE_JOIN_ROUND)
    if kind in ('freeze','stop','race','ball','luna_end','luna_drop'):
        # Zoom toward the important action, leaving captions in screen space.
        z = 1 + (.31 if kind=='freeze' else .13) * (1-(1-p)**3)
        pen.save()
        pen.translate(360,738)
        pen.scale(z,z)
        pen.translate(-360,-738)
        action(kind,p,t,language,index)
        pen.restore()
    else:
        action(kind,p,t,language,index)
    english_diagram=False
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


KINDS.extend('luna_'+name for name in 'jump earth gravity height hoop clock drop land escape end'.split())


def oval(x,y,w,h,color,alpha=1):
    pen.save()
    pen.translate(x,y)
    pen.scale(w,h)
    circle(0,0,1,color,alpha)
    pen.restore()


def planet(x,y,r,t,moon=False):
    glow(x,y,r*1.65,WHITE if moon else BLUE,.42)
    circle(x,y,r+2,WHITE)
    pen.save()
    pen.arc(x,y,r,0,2*pi)
    pen.clip()
    circle(x,y,r,'aab2cb' if moon else '3289da')
    pen.translate(x,y)
    pen.scale(r,r)
    rng=random.Random(17)
    if moon:
        for _ in range(18):
            circle(rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(.04,.18),'7483a1',.62)
    else:
        pen.rotate(-.35)
        for i in range(26):
            u=(rng.random()*2.6+.07*t)%2.6-1.3
            oval(u,rng.uniform(-1,1),.27,.10,'76dbbe' if i<14 else WHITE,.79)
    circle(.55,.54,1.14,'10122b',.58)
    pen.restore()


def landscape(t,kind):
    gradient([(0,'060922'),(.55,'182954'),(.7,'875e93'),(1,'1e2041')])
    rng=random.Random(88)
    for i in range(143):
        circle(rng.randrange(720),rng.randrange(804),rng.uniform(.5,2.4),WHITE,.61+.32*sin(i+2*t))
    if kind not in ('drop','land','clock','hoop'):
        planet(553,425,75,t)
    elif kind=='hoop':
        planet(100,461,55,t)
    elif kind in ('drop','land'):
        planet(360,428,64,t)
    for i,col in enumerate(('544e7b','777598','a3a1c1')):
        y=740+i*48
        for x in range(-30,800,42):
            top=y-rng.randrange(20,127)
            line([(x,top),(x+9,top+3)],4,'efd4ef')
            pen.move_to(x-135,y)
            pen.line_to(x,top)
            pen.line_to(x+103,y)
            paint(col)
            pen.fill()
            pen.move_to(x,top)
            pen.line_to(x+103,y)
            pen.line_to(x-14,y)
            paint('343658',.56)
            pen.fill()
        box(0,y,720,1280-y,col)
    box(0,846,720,434,'656785')
    for i in range(42):
        x,y=rng.randrange(720),rng.randrange(847,1220)
        r=rng.randrange(5,52)
        oval(x,y+3,r,r*.19,'a2a0b9')
        oval(x,y,r,r*.19,'3a3e61')
    box(0,997,720,283,INK,.59)


def astronaut(x,y,s,j,t,wave=False):
    pen.save()
    pen.translate(x,y)
    pen.scale(s,s)
    box(-43,-154,80,86,'667899')
    for side in (-1,1):
        knee=(side*(20+16*j),-44)
        ankle=(side*(22+10*j),-10)
        line([(side*15,-88),knee,ankle],26,'e2e7ef')
        line([ankle,(ankle[0]+side*12,-10)],18,INK)
        line([(side*29,-144),(side*56,-113-41*j),
              (side*73,-91-j*111-(18*sin(t*8) if wave and side==1 else 0))],23,WHITE)
        circle(side*73,-91-j*111-(18*sin(t*8) if wave and side==1 else 0),13,RED)
    line([(0,-146),(0,-99)],65,WHITE)
    box(-31,-117,62,13,RED)
    box(-19,-149,38,24,INK)
    box(-14,-143,15,5,BLUE)
    circle(11,-140,3,GOLD)
    circle(0,-195,59,WHITE)
    oval(0,-194,52,46,'f5924a')
    oval(1,-191,48,42,INK)
    oval(-26,-215,12,5,'899bc2')
    for side in (-1,1):
        circle(side*17,-191,5,WHITE)
    line([(-7,-178),(0,-174),(7,-178)],3,WHITE)
    pen.restore()


def leap(time,g=1.62):
    # Equal take-off velocity, chosen for a 0.50 m terrestrial jump.
    return max(0,math.sqrt(9.81)*time-.5*g*time*time) if time>0 else 0


def lunar(kind,p,t):
    if kind in ('gravity','escape'):
        sky(t,True)
        if kind=='gravity':
            for x,name,num,m in [(185,'YER','9,81',False),(535,'OY','1,62',True)]:
                planet(x,538,114,t,m)
                label(x,374,name,39)
                y=693+(195 if not m else 32)*min(1,p*3)
                line([(x,686),(x,y)],7,GOLD)
                line([(x-14,y-12),(x,y),(x+14,y-12)],6,GOLD)
                label(x,969,num+' m/s²',38,BLUE)
        else:
            planet(360,775,161,t,True)
            glow(360,600,70,GOLD,.5)
            q=min(1,p*1.35)
            for i in range(17):
                circle(360,590-i*13*q,3,GOLD)
            y=590-222*q
            line([(342,y+21),(360,y),(378,y+21)],6,GOLD)
            label(360,973,'OYDAN CHIQISH TEZLIGI',29,BLUE)
        return
    if kind=='earth':
        sky(t,False)
        street(0)
        actor(338,932-134*leap((p-.24)*1.4,9.81),1.15,t,'stand')
        line([(436,932),(436,865)],5,GOLD)
        label(538,907,'0,5 m',37)
        return
    landscape(t,kind)
    if kind in ('drop','land'):
        astronaut(360,930,.86,0,t)
        dt=max(0,t-1.27) if kind=='land' else 0
        y=min(896,483+207*dt*dt)+(8*sin(t*3) if kind=='drop' else 0)
        for x in (148,572):
            oval(x,937,52,8,INK,.5)
            if x==148:
                line([(x-18,y+38),(x+24,y-50)],6,GOLD)
                for i in range(12):
                    line([(x-12+i*3,y+23-i*6),(x-41+i*4,y+9-i*6)],6,WHITE)
                    line([(x-12+i*3,y+23-i*6),(x+23+i*2,y+18-i*6)],6,WHITE)
            else:
                line([(x,y+32),(x,y-49)],14,'e99551')
                box(x-45,y-64,90,33,'bdd8ee')
                box(x-45,y-64,90,7,WHITE)
            if y>=896:
                glow(x,934,90,GOLD,.66)
        return
    if kind=='clock':
        dt=max(0,t-1.2)
        for x,g,name in [(175,9.81,'YER'),(535,1.62,'OY')]:
            label(x,381,name,39)
            label(x,444,f'{min(dt,2*math.sqrt(9.81)/g):.2f} s'.replace('.',','),43,GOLD)
            oval(x,935,82,11,INK,.53)
            h=leap(dt,g)
            astronaut(x,935-h*94,.59,min(1,h*2),t)
        return
    x=288 if kind=='hoop' else 350
    if kind=='hoop':
        box(586,442,14,488,'3a4157')
        box(570,435,24,154,WHITE)
        for i in range(6):
            line([(422+i*27,529),(442+i*19,595)],3,WHITE)
        line([(415,524),(574,524)],10,RED)
    if kind=='height':
        for i in range(4):
            y=933-i*134
            line([(108,y),(145,y)],4,GOLD)
            label(69,y+9,str(i)+'m',27)
        box(126,531,3,402,GOLD)
    dt=(p-.11)*4.82
    h=leap(dt) if kind!='end' else 0
    oval(x,934,103-14*h,14,INK,.66-.13*h)
    astronaut(x,933-h*134,.86 if kind!='end' else 1.55,
              min(1,h*1.4) if kind!='end' else .99,t,kind=='end')
    if kind=='end':
        box(95,555,7,370,WHITE)
        for i in range(126):
            box(102+i,556+6*sin(i/23),1.2,85,RED)
        label(163,615,'Q',38)
    if 0<dt<.92:
        for i in range(36):
            u=dt*(1+i%4*.16)
            circle(x+(-1)**i*(32+(60+i*3)*u),932-155*u*(1-u),3,WHITE,max(0,1-u))


KINDS.extend('tick_'+k for k in 'watch rain slip pause run save help restart party final'.split())


def dial(x,y,r,n,t,english=False):
    pen.save()
    pen.translate(x,y)
    pen.scale(r/200,r/200)
    box(-83,-320,166,640,'2d354d')
    for i in (-1,1):
        box(-68,i*249,136,4,'4d6280')
    glow(0,0,325,BLUE,.5)
    box(192,-26,29,52,RED)
    for radius,col in [(208,'65768c'),(199,WHITE),(192,INK),(179,'122940')]:
        circle(0,0,radius,col)
    for i in range(60):
        a=pi*i/30
        line([(sin(a)*149,-cos(a)*149),(sin(a)*164,-cos(a)*164)],5,
             GOLD if i<n*6 else '405971')
    label(0,-46,'TIME' if english else 'VAQT',28,BLUE)
    label(0,41,f'00:{n:02}',79)
    glow(0,93,44,RED,.6+.28*sin(4*t))
    circle(0,93,19,RED)
    pen.restore()


def cake(x,y,s,angle=0,flame=0):
    pen.save()
    pen.translate(x,y)
    pen.rotate(angle)
    pen.scale(s,s)
    line([(-82,0),(82,0)],10,WHITE)
    box(-69,-61,138,56,'e56b87')
    box(-69,-32,138,10,'ffe2b5')
    for j in range(-60,61,20):
        line([(j,-59),(j,-49+6*sin(j))],20,'fff4df')
    for j in (-53,-27,27,53):
        circle(j,-73,9,'f33955')
        line([(j,-80),(j+4,-87)],3,'80ce9e')
    box(-6,-108,12,44,BLUE)
    if flame:
        glow(0,-126,94,GOLD,.7)
        oval(0,-123,10,17+3*sin(flame*12),GOLD)
        circle(0,-118,6,WHITE)
    pen.restore()


def dad(x,y,tilt,t):
    pen.save()
    pen.translate(x,y)
    pen.rotate(tilt)
    for side in (-1,1):
        foot=(side*42+40*tilt,-12)
        line([(0,-134),(side*36,-79),foot],22,INK)
        line([foot,(foot[0]+19,-10)],17,INK)
    line([(0,-211),(0,-135)],66,'428ac2')
    line([(-12,-210),(36,-158),(96,-166)],18,INK)
    line([(-12,-210),(36,-158)],25,'5db1de')
    circle(0,-280,57,GOLD)
    circle(1,-279,55,INK)
    for i in (0,32):
        circle(i,-282,6,WHITE)
        oval(i,-282,15,15,BLUE,.23)
    line([(14,-282),(18,-282)],3,BLUE)
    if tilt>.1:
        circle(17,-251,8,WHITE)
    else:
        line([(6,-253),(16,-247),(26,-253)],4,WHITE)
    pen.restore()


def rain(t,frozen):
    for i in range(125):
        v=(i*173+t*(590+90*(i%5)))%990
        u=(i*251-v*.18)%720
        if frozen:
            oval(u,v,2+i%3,4+i%4,BLUE,.63)
            circle(u-1,v-2,1,WHITE)
        else:
            line([(u,v),(u-4,v+24)],2,BLUE,.52)


def time_story(kind,p,t,language,word):
    english=language.startswith("en")
    def ease(x):
        q=min(1,max(0,x))
        return q*q*(3-2*q)
    if kind in ('watch','final'):
        sky(t,True)
        dial(360,630,183+23*p,10 if kind=='watch' else 0,t,english)
        labels=('ONE CHANCE','TIME UP') if english else ('BIR MARTA','00 SONIYA')
        label(360,978,labels[kind=='final'],28,GOLD)
        return
    if kind=='party':
        gradient([(0,'180e2a'),(.6,'74304d'),(1,'251731')])
        for i in range(11):
            x=i*72
            y=333+84*sin(i*pi/10)
            glow(x,y,55,GOLD,.48)
            circle(x,y,8,GOLD)
        dad(126,867,0,t)
        actor(567,855,1.18,t,'wave')
        actor(358,840,1.03,t,'stand')
        for i in (318,395):
            circle(i,582,16,'ff83ac')
        box(0,889,720,400,'2b1725')
        box(0,889,720,14,'b76250')
        cake(360,881,1.51,flame=t if p<.59 else 0)
        if p>=.59:
            for i in range(8):
                q=(p-.59)*2.4-i*.06
                if q>0:
                    circle(360+q*80+sin(q*9)*14,708-132*q,5+q*11,WHITE,.4*(1-q))
        return
    frozen=kind in ('pause','run','save','help')
    sky(0 if frozen else t,False)
    street(42)
    box(0,0,720,995,'102749',.52)
    oval(397,935,208,18,'5898c2',.49)
    oval(387,932,145,8,BLUE,.35)
    if frozen:
        glow(380,730,550,BLUE,.25)
        start,end={'pause':(10,9),'run':(9,6),'save':(6,3),'help':(3,0)}[kind]
        n=math.ceil(start+(end-start)*p)
        if kind=='help':
            n=max(0,3-int(max(0,p-.60)*8))
            if english:
                n=min(3,17-word) if p<.987 else 0
        dial(360,424,85,n,t,english)
    rain(.36 if frozen else t,frozen)
    tilt=.48
    dx=261
    cx,cy,angle=490,863,.32
    if kind=='rain':
        dx=109+152*p
        tilt=0
        cx,cy,angle=dx+98,759+5*sin(t*6),0
    if kind=='slip':
        q=ease((p-.16)/.84)
        tilt*=q
        cx,cy,angle=359+131*(1-(1-q)**2),759-310*q*(1-q)+104*q*q,.32*q
    if kind=='restart':
        tilt*=1-ease(p*4)
    dad(dx,930,tilt,t)
    if kind=='run':
        pen.save()
        pen.translate(780-211*ease(p*1.5),940)
        pen.scale(-1,1)
        actor(0,0,1,t,'run' if p<.66 else 'tired')
        pen.restore()
    if kind in ('save','help','restart'):
        q=ease(p*2.3) if kind=='save' else 1
        x=569-74*q
        actor(x,940,1,t,'carry')
        cx,cy,angle=490+117*q,863-130*q,.32*(1-q)
        line([(x+16,771),(x+41,820),(cx,cy+10)],15,INK)
        if kind=='save':
            line([(x-10,765),(x-30,840)],15,INK)
        if kind in ('help','restart'):
            reach=ease(p*3) if kind=='help' else 1
            line([(x-10,765),(x-59,793),(436+reach*(dx+95+170*tilt-436),794-26*reach)],15,INK)
    cake(cx,cy,.84,angle)
    if kind=='pause':
        glow(490,840,132,GOLD,.25+.2*sin(t*4))
        pen.arc(490,825,111,0,2*pi*min(1,2*p))
        paint(GOLD,.8)
        pen.set_line_width(3)
        pen.stroke()
    if kind=='restart':
        label(358,474,'?!',86+6*sin(t*4),GOLD)

KINDS.extend(f'story_{name}_{i}' for name in ('yer','quyosh','okean','chaqmoq','chumoli') for i in range(8))

KINDS.extend(f'new_{name}_{i}' for name in
             'blackhole rings mars echo eclipse meteor gravity'.split() for i in range(6))

KINDS.extend(f'lab_{name}_{i}' for name in
             'aurora rainbow orbit tides venus tunnel snow'.split() for i in range(8))

KINDS.extend(f'how_{name}_{i}' for name in
             'popcorn iceberg windows siren volcano compass bubble'.split() for i in range(8))
