"""Short science episodes. The renderer supplies one Cairo context per frame."""
from math import pi, sin, cos
import art as a
from art import (BLUE, GOLD, WHITE, INK, RED, actor, box, circle, glow,
                 gradient, label, line, oval, planet, sky, street)


def arrow(x,y,length,col=GOLD):
    end=x+length
    line([(x,y),(end,y)],6,col)
    line([(end-16,y-13),(end,y),(end-16,y+13)],6,col)


def sun(x,y,r,t):
    glow(x,y,r*2.4,GOLD,.76)
    circle(x,y,r,'ff9445')
    circle(x,y,r*.91,'ffe395')
    for j in range(16):
        angle=j*pi/8+t*.15
        line([(x+cos(angle)*r*k,y+sin(angle)*r*k) for k in (1.12,1.23)],4,GOLD)


def orbit(p,t,dark):
    oval(360,660,294,205,'425276')
    oval(360,660,291,202,'101934')
    if dark:
        circle(360,660,78,'573759')
        circle(360,660,75,INK)
    else:
        sun(360,660,74,t)
    x,y=360+292*cos(2*pi*p),660+203*sin(2*pi*p)
    planet(x,y,53,0 if not dark else t*4)
    if not dark:
        circle(x+34,y,6,GOLD)
    label(360,957,'TORTISH KUCHI' if dark else f'{round(p*365)} KUN',36,BLUE)


def sea(y,t,amp):
    for j,col in enumerate(('337cb1','205284','122f5b')):
        points=[(x,y+45*j+amp*sin(x*.012-2*t+j)) for x in range(-10,741,10)]
        a.pen.move_to(-10,1280)
        for point in points:
            a.pen.line_to(*point)
        a.pen.line_to(740,1280)
        a.paint(col)
        a.pen.fill()
        line(points,4,BLUE,.75)


def yer(i,p,t):
    sky(t,True)
    if i in (0,2,5):
        planet(360,633,221,8*(min(t,2) if i==0 else t))
        angle=p*1.46 if i==5 else 0
        w=221*cos(angle)
        y=633-221*sin(angle)
        oval(360,y,w,16,GOLD)
        oval(360,y,w*.98,11,'25477d')
        circle(360+w*sin(t*3),y,10,WHITE)
        if i==0:
            label(360,951,'AYLANISH' if t<2 else 'TO‘XTADI',42,RED if t>=2 else BLUE)
        elif i==2:
            arrow(130,911,450*p+20)
            label(360,973,'EKVATOR',29)
        else:
            label(360,948,f'{round(1670*cos(angle))} KM/SOAT',42)
    elif i==4:
        sky(t,False)
        street(0)
        sea(958-p*382,t,28+92*p)
    elif i==6:
        orbit(p,t,False)
    else:
        sky(t,False)
        street(min(t,2)*224 if i==1 else 0)
        if i==1:
            a.bus(316+min(62,max(0,t-2)*290))
            label(360,479,'INERSIYA',45,BLUE)
            if t>2:
                arrow(261,578,205)
        elif i==3:
            x=138+740*p*p
            actor(x,923,.92,t,'shock')
            for offset in (95,200):
                circle(x+offset,886,39,WHITE)
                circle(x+offset,886,35,INK)
                line([(x+offset,886),(x+offset+27*cos(16*t),886+27*sin(16*t))],3,BLUE)
            line([(x+95,886),(x+131,825),(x+166,886),(x+95,886),(x+181,826),(x+200,886)],6,RED)
            for j in range(12):
                u=(t*700+j*173)%860-120
                line([(u,476+j*37),(u+96,476+j*37)],3,WHITE,.55)
        else:
            box(0,0,720,1000,INK,.58)
            actor(150+350*p,935,1.21,t,'walk')
            for j in range(4):
                glow(54+197*j,727,88,GOLD,.4)


def quyosh(i,p,t):
    sky(t,True)
    if i in (0,7):
        r=145+30*p
        sun(360,628,r,t)
        if i==0:
            circle(10+350*min(1,p*1.8),628,r+2,'101931')
        else:
            label(360,936,'− 8 DAQIQA',48,GOLD)
    elif i in (1,4):
        sky(t,False)
        gradient([(0,'3558ad'),(.6,'8ad4f6'),(1,'ffdba8')])
        sun(518,464,79,t)
        if i==4:
            u=min(1,max(0,(p-.33)*6))
            box(0,0,720,1280,'080921',u)
            for j in range(124):
                circle((j*257)%719,(j*163)%896,1+j%3,WHITE,u*(.65+.3*sin(j+t)))
        street(0)
        actor(273,929,1.32,t,'shock' if i==4 else 'wave')
    elif i in (2,3):
        sun(113,636,79,t)
        planet(602,636,75,t)
        line([(201,636),(513,636)],3,BLUE)
        u=min(1,p*1.18)
        glow(201+312*u,636,72,GOLD,.96)
        circle(201+312*u,636,11,WHITE)
        if i==2:
            label(360,873,f'{round(150*u)} MLN KM',47)
        else:
            sec=int(u*500)
            label(360,848,f'{sec//60:02}:{sec%60:02}',76,GOLD)
            label(360,915,'≈ 300 000 KM/S',32,BLUE)
    elif i==5:
        planet(360,657,193,t,True)
        circle(360,657,205,'12203b',min(1,p*1.4))
        label(360,937,'AKS ETGAN NUR',36,BLUE)
    else:
        orbit(p,t,True)


def scene(name,i,p,t):
    globals()[name](i,p,t)


def sub(x,y,t):
    glow(x,y,177,GOLD,.21)
    oval(x,y,104,61,'f69945')
    box(x-30,y-82,55,28,GOLD)
    circle(x+30,y,51,INK)
    circle(x+30,y,42,BLUE)
    circle(x+30,y,31,INK)
    for dx in (23,43):
        circle(x+dx,y,4,WHITE)
    line([(x-108,y-39*sin(15*t)),(x-108,y+39*sin(15*t))],10,GOLD)
    for j in range(8):
        q=(t*.55+j/8)%1
        circle(x-113-q*125,y-125*q*q,6,BLUE,.6*(1-q))
    for j in range(20):
        line([(x+95,y),(x+384,y-90+j*10)],10,GOLD,.055)


def okean(i,p,t):
    gradient([(0,'116183' if i<2 else '081a34'),(.59,'072644'),(1,'020912')])
    for j in range(74):
        circle((j*137+12*sin(t+j))%720,(j*241-t*23)%1280,1+j%3,BLUE,.33)
    if i<2:
        for j in range(8):
            line([(j*123,0),(j*123-233,860)],48,BLUE,.045)
        sub(190+156*p,453+322*p,t)
        label(360,936,f'{int((i+p)*100)} M',46,GOLD)
    elif i in (2,3):
        if i==2:
            sub(173,701+22*sin(t),t)
        x=585 if i==2 else 470-109*p
        y=692+25*sin(t)
        a.pen.save()
        a.pen.translate(x,y)
        if i==2:
            a.pen.scale(.46,.46)
        for k in (-1,1):
            line([(109,0),(194,62*k*cos(4*t))],39,'51659d')
        oval(0,0,155,111,'3d557e')
        line([(-115,25),(-29,25)],46,INK)
        for j in range(5):
            line([(-118+j*21,6),(-113+j*21,20)],6,WHITE)
        circle(-76,-43,27,GOLD)
        circle(-83,-43,15,INK)
        line([(0,-90),(-42,-184),(-155,-206),(-200,-124)],8,BLUE)
        glow(-200,-124,155,'64ffe2',.7+.26*sin(5*t))
        circle(-200,-124,20,WHITE)
        a.pen.restore()
    elif i==4:
        glow(360,658,277,BLUE,.45)
        circle(360,658,124,WHITE)
        circle(360,658,111,INK)
        a.actor(360,743,.57,t,'wave')
        for j in range(8):
            a.pen.save()
            a.pen.translate(360,658)
            a.pen.rotate(j*pi/4)
            arrow(-265,0,93+18*sin(4*t))
            a.pen.restore()
        label(360,964,'+1 ATM / 10 M',34)
    elif i==5:
        sea(405,t,8)
        line([(67,929),(656,929)],6,BLUE)
        for start,end,col in [(70,650,'687697'),(370,650,'364165')]:
            a.pen.move_to(start,925)
            a.pen.line_to(370,925-415*min(1,p*2))
            a.pen.line_to(end,925)
            a.paint(col)
            a.pen.fill()
        label(351,463,'≈ 2 KM',42,GOLD)
    else:
        for j in range(20):
            oval(j*45,1000,80,95+23*sin(j),'203548')
        sub(236,603+110*p,t)
        for j in range(4):
            x=110+j*135+56*p
            for k in range(6):
                y=893-14*sin(k*.6)-7*sin(t*5+j)
                circle(x+8*k,y,9-k*.55,'ffa87c')
                line([(x+8*k,y),(x+8*k+5*sin(t*9+k),y+15)],2,GOLD)
            circle(x+42,y,3,INK)
        if i==6:
            label(360,434,'> 1 000 ATM',55,BLUE)


def bolt(x,y,h,t):
    points=[(x+27*sin(j*17+int(10*t)),y+j*h/12) for j in range(13)]
    for width,alpha in [(45,.09),(22,.23),(9,.6),(4,1)]:
        line(points,width,WHITE,alpha)


def chaqmoq(i,p,t):
    sky(t,True)
    if i in (0,4,6,7):
        sky(t,False)
        street(0)
        box(0,0,720,1000,'121630',.66)
        flash=t%3<.36 if i==0 else t<.46
        if flash:
            glow(356,635,460,BLUE,.84)
            bolt(360,362,497,t)
        a.rain(t,False)
        if i==0:
            for j in range(4):
                r=15+(t*150+j*74)%300
                a.pen.arc(360,614,r,0,2*pi)
                a.paint(BLUE,1-r/330)
                a.pen.set_line_width(4)
                a.pen.stroke()
        else:
            for x in (71,647):
                box(x,325,22,602,INK)
            box(71,325,598,21,INK)
            box(71,902,598,28,INK)
            box(349,325,22,600,INK)
            if i==6:
                a.actor(290+82*p,957,1.45,t,'stand')
            else:
                a.dial(360,632,154,int(min(6,6.7*p)) if i==4 else 30,t)
                label(360,946,'SONIYA' if i==4 else 'DAQIQA',28,GOLD)
    elif i==1:
        for j in range(6):
            r=20+(t*132+j*49)%301
            oval(360,657,r,.84*r,'ff8b52',.074)
        bolt(360,403,477,t)
        for j in range(38):
            d=(j*55+t*140)%286
            circle(360+cos(j)*d,657+sin(j)*d,5,GOLD,1-d/300)
    else:
        u=min(1,p*1.26)
        for y,col,v,name in [(536,GOLD,min(1,u*13),'YORUG‘LIK'),(788,BLUE,u,'TOVUSH')]:
            line([(93,y),(627,y)],5,WHITE,.3)
            glow(93+534*v,y,80,col,.64)
            circle(93+534*v,y,15,col)
            label(360,y-68,name,35,col)
        label(360,946,['NUR OLDIN KELADI','1 S  ≈  343 M','', '6 S  ≈  2 KM'][i-2],39)


def ant(x,y,s,t):
    a.pen.save()
    a.pen.translate(x,y)
    a.pen.scale(s,s)
    for j in range(6):
        dx=(j-2.5)*14
        line([(0,0),(dx,-13),(dx*1.6+7*sin(t*12+j),35)],5,INK)
    for dx,r in [(-48,33),(0,20),(43,27)]:
        circle(dx,0,r,'582834')
        circle(dx-3,-5,r*.75,'2c1625')
    for j in (-1,1):
        line([(47,0),(58+j*23,-58),(84+j*30,-75+12*sin(t*4))],4,INK)
    circle(54,-6,5,WHITE)
    a.pen.restore()


def chumoli(i,p,t):
    gradient([(0,'301936'),(.58,'df7374'),(.74,'ffcf95'),(1,'602838')])
    glow(490,504,270,GOLD,.65)
    for j in range(12):
        circle(j*66,395+46*sin(t+j),8,GOLD,.47)
    box(0,867,720,414,'884536')
    for j in range(4):
        box(0,890+42*j,720,4,'5c3041',.56)
    if i==0:
        s=1.76-1.31*min(1,p*2)
        a.actor(330,887,s,t,'shock')
        ant(611-120*p,856,.95,t)
        label(360,381,'5 MM',54,GOLD)
    elif i==1:
        circle(484,704,167,'d77a34')
        circle(484,704,150,'ffd08a')
        circle(484,704,62,INK)
        a.actor(103+p*139,896,.71,t,'walk')
        label(360,432,'QALAM',36)
    elif i==2:
        oval(438,797,188,83,'399bab')
        oval(438,735,185,143,'5cd9ee',.94)
        oval(399,652+6*sin(t*3),71,21,WHITE,.62)
        glow(472,791,116,BLUE,.85)
        a.actor(90+94*p,893,.67,t,'shock')
    elif i in (3,7):
        if i==7:
            oval(360,865,427,165,'eee1d2')
            a.actor(473,837,1.34,t,'shock')
            ant(98+p*123,833,.48,t)
            oval(279,841,24,17,'cc813d')
        else:
            a.actor(111,891,.82,t,'wave')
            ant(285+212*p,843,1.55,t)
            oval(654,862,52,32,'ffc366')
    elif i in (4,5):
        line([(93,836),(625,836)],5,GOLD)
        for j in range(11):
            box(90+j*53,829,3,21,WHITE)
        a.actor(98+499*p,819,.56,t,'run')
        label(360,523,'1 M ÷ 5 MM' if i==4 else '200 × 1,7 M',53)
        label(360,633,'200×' if i==4 else '340 M',74,GOLD)
    else:
        x=456+11*sin(54*t)*p
        line([(x,496),(x,807)],303,INK)
        line([(x,501),(x,802)],276,'373052')
        label(x,529,'07:00',59)
        circle(x,750,74,'35b978')
        line([(x-33,723),(x-18,759),(x+24,780)],16,WHITE)
        a.actor(116+99*p,906,.63,t,'shock')
