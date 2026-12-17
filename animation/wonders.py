"""Animated diagrams and landscapes for the second English collection."""
from math import sin, cos, pi, tau
import art as a
from art import (BLUE, GOLD, WHITE, INK, RED, actor, box, circle, glow,
                 gradient, label, line, oval, planet, sky, street)
from stories import sun

MINT='7affce'
CORAL='ff8651'


def ease(v):
    u=max(0,min(1,v))
    return u*u*(3-2*u)


def arc(x,y,r,start,end,width,col,opacity=1):
    a.pen.arc(x,y,r,start,end)
    a.pen.set_line_width(width)
    a.paint(col,opacity)
    a.pen.stroke()


def hills(t,base,colors):
    for j,col in enumerate(colors):
        for x in range(-5,730,5):
            y=base+j*64+45*sin(x*.013+j*4+t*.03)+22*cos(x*.032+j)
            box(x,y,6,1280-y,col)


def hole(x,y,r,t):
    glow(x,y,r*2.4,CORAL,.8)
    for j in range(14):
        arc(x,y,r+6+j*2,t*.6+j,t*.6+j+2,3,GOLD,.35)
    circle(x,y,r+5,WHITE)
    circle(x,y,r,'040316')
    for j in range(7):
        line([(x+r*1.87*cos(k*.04),y+r*(.24*sin(k*.04)+.025*j-.07-.14*cos(k*.04)))
              for k in range(79)],4,GOLD if j%2 else CORAL,.78)


def blackhole(i,p,t):
    sky(t,True)
    if i==0:
        u=ease((p-.14)*3)
        if u<1:
            sun(360,640,146-120*u,t)
        if u:
            hole(360,640,104*u,t)
        planet(120+500*p,874-45*sin(pi*p),47,t)
    elif i==1:
        sun(177,609,100,t)
        hole(535,609,74,t)
        label(360,618,'=',66)
        for x in (177,535):
            label(x,820,'1 SOLAR MASS',30,BLUE)
    elif i==2:
        street(t*16)
        hole(360,531,115,t)
        line([(244,692),(244,710),(476,710),(476,692)],4,BLUE)
        label(360,763,'6 KM',42)
        actor(80+p*566,953,.55,t,'run')
    elif i==3:
        oval(360,642,291,204,BLUE,.6)
        oval(360,642,287,200,'111c36')
        hole(360,642,81,t)
        planet(360+289*cos(tau*p),642+202*sin(tau*p),51,t)
        label(360,938,'1 YEAR',40,MINT)
    elif i==4:
        hole(114,632,51,t)
        planet(579,632,102,t)
        for j in range(4):
            x=195+285*p+j*66
            if x<476:
                glow(x,632,48,GOLD,.95)
                line([(x-28,632),(x,632)],7,GOLD)
        label(360,856,f'{round(500*(1-p))} SECONDS',49,GOLD)
    else:
        planet(360,632,194,t)
        circle(360,632,193,'d1f4ff',.65*p)
        for k in range(80):
            x=(k*137+18*sin(t+k))%720
            y=326+(k*89+t*74)%614
            circle(x,y,2+k%4,WHITE,p)
        label(360,930,'NO DAYLIGHT',42,BLUE)


def rings(i,p,t):
    sky(t,False if i in (3,4) else True)
    if i<3:
        a.pen.save()
        a.pen.translate(360,640)
        a.pen.rotate(-.32)
        for side in (-1,1):
            if side==1:
                planet(0,0,137,t)
            for j in range(18):
                r=182+j*9
                if j in (6,7,14):
                    continue
                col=(GOLD,WHITE,CORAL)[j%3]
                def point(q):
                    return r*cos(q),side*r*.41*sin(q)
                line([point(pi*k/80) for k in range(81)],6,col,.35 if i!=2 else .16)
                for k in range(8):
                    q=(k*.7854+j*19+t*(182/r)**1.5)%tau
                    if (q<pi)==(side==1):
                        circle(*point(q*side),3 if i!=1 else (j%5+3),col)
                if i==2 and j in (0,17):
                    q=(t*(182/r)**1.5)%tau
                    if (q<pi)==(side==1):
                        x,y=point(q*side)
                        glow(x,y,47,MINT,1)
                        circle(x,y,12,MINT)
        a.pen.restore()
        label(360,957,['EARTH','DUST + ROCK','INNER ORBIT  •  FASTER'][i],37,BLUE)
    else:
        for j in range(24):
            col=(GOLD,WHITE,CORAL)[j%3]
            if j in (7,8,19):
                continue
            def height(x):
                bend=(x-360)**2*.0018
                if i==3:
                    return 434+x*.36+j*.55
                return 385+j*5+bend+25*cos(p*pi)
            line([(x,height(x)) for x in range(-5,730,5)],5,col,.69)
            if i==5:
                x=115+435*p
                line([(xx,height(xx)) for xx in range(int(x)-70,int(x)+70,4)],7,'101934',.97)
        hills(t,780,['534068','322444','17152d'])
        actor(360,950,.67,t,'stand')


def mars(i,p,t):
    if i==5:
        sky(t,True)
    if i==2:
        sky(t,True)
        for x,r,name in [(185,108,'EARTH'),(539,72,'MARS')]:
            sun(x,594,r,t)
            label(x,823,name,41,BLUE)
        return
    for side in range(2 if i==5 else 1):
        a.pen.save()
        earth=side==1
        if i==5:
            a.pen.rectangle(side*360,310,360,680)
            a.pen.clip()
        x=180+side*360 if i==5 else 434-150*p
        y=546+194*p if i!=1 else 461
        gradient([(0,'21477c' if earth else '662e39'),(.53,'70b5eb' if earth else 'e99561'),
                  (.8,'f7a26c' if earth else 'ac5142'),(1,INK)])
        if i!=1:
            glow(x,y,345 if i!=5 else 207,GOLD if earth else '368af9',1)
            glow(x,y,203,GOLD if earth else BLUE,1)
        circle(x,y,53 if earth else 35,GOLD if earth else WHITE)
        if i in (1,3,4):
            for j in range(130):
                circle((j*77-t*32)%720,334+j*93%478+sin(j+t)*13,1+j%4,GOLD,.48)
        if i==3:
            line([(x,y),(618,814)],4,WHITE,.65)
        hills(t,769,['a34537','74303a','32182c'] if not earth else ['505880','1c3053','11182c'])
        if i==5:
            label(x,906,'EARTH' if earth else 'MARS',42)
        else:
            a.astronaut(153,955,.68,0,t,True)
        a.pen.restore()


def echo(i,p,t):
    gradient([(0,'142342'),(.5,'866b90'),(.8,'f6ab72'),(1,INK)])
    glow(532,428,174,GOLD,.65)
    circle(532,428,55,'fff7cd')
    hills(t,752,['d47651','994060','452340'])
    for x,y,w in [(0,771,209),(570,475,160),(627,425,108)]:
        box(x,y,w,1280-y,'753644')
        for k in range(13):
            box(x,y+k*41,w,9+8*sin(k),'a65740',.79)
        box(x-9,y,w+18,17,'ffb474')
    actor(124,765,.74,t,'stand')
    q=p if i!=1 else p*.49
    if i==2:
        q=.28+.43*p
    x=174+396*(1-abs(q*2-1))
    col=BLUE if q>.5 else GOLD
    line([(174,619),(x,619)],3,col,.55)
    for k in range(4):
        r=26+k*18
        start=-.9 if q<.5 else pi-.9
        arc(x-r*cos(start+.9),619,r,start,start+1.8,5,col,.92-k*.13)
    if i==2:
        glow(570,619,100,WHITE,max(0,1-abs(p-.51)*8))
    box(83,379,494,83,INK,.83)
    label(330,439,['HELLO!','343 M/S','REFLECTION','2 SECONDS','686 ÷ 2','4 SECONDS'][i],45)
    if i>2:
        line([(156,802),(156,821),(570,821),(570,802)],5,MINT)
        label(360,898,['686 M TOTAL','343 M','686 M' if p>.53 else '?'][i-3],49,GOLD)
    else:
        label(360,896,'ECHO' if q>.5 else 'SOUND',43,col)


def eclipse(i,p,t):
    sky(t,i!=1)
    if i==1:
        street(0)
        box(297,467,126,426,'382b4b')
        line([(360,467),(360,366)],7,WHITE)
        for y in range(485,801,40):
            for x in range(315,411,32):
                box(x,y,16,20,GOLD)
        x=108+252*ease(2*p)
        line([(x,935),(x,506)],157,'ed9465')
        oval(x,495,55,64,'ffceab')
        line([(x+51,771),(x+125,775),(x+128,951)],103,'d97653')
        return
    if i in (2,3):
        sun(69,627,137,t)
        x=424
        y=627+(p-.5)*111 if i==3 else 627
        planet(609,627,87,t)
        for sign in (-1,1):
            line([(166,627+sign*105),(x,y+sign*37),(536,y+(y-627)*.43+sign*7)],3,GOLD)
        planet(x,y,35,t,True)
        if i==3:
            circle(537,y+(y-627)*.43,13,INK,.8)
        label(360,875,'SIZE AND DISTANCE' if i==2 else 'PATH OF TOTALITY',38,BLUE)
        return
    r=162
    x=360+(-290+290*ease(p*1.7)) if i==0 else 360+26*(p-.5)
    glow(360,638,355,GOLD,.85)
    if i==4:
        for j in range(96):
            u=j*tau/96
            length=210+31*sin(j*12+t)+52*cos(2*u)
            line([(360+cos(u)*k,638+sin(u)*k) for k in (153,length)],9,WHITE,.24)
        glow(360,638,304,WHITE,1)
    circle(360,638,r+4,WHITE)
    circle(360,638,r,GOLD)
    circle(x,638,146 if i==5 else 168,'070a1c')
    if i==5:
        label(360,928,'USE ECLIPSE GLASSES',33,BLUE)
    if i==4:
        label(360,928,'SOLAR CORONA',35,WHITE)


def streak(x,y,size):
    for j in range(30,0,-1):
        circle(x+j*size*6,y-j*size*4,(31-j)*.48*size,CORAL,(31-j)*.026)
    glow(x,y,71*size,GOLD,1)
    circle(x,y,9*size,WHITE)


def meteor(i,p,t):
    sky(t,True)
    if i in (0,5):
        gradient([(0,'060924'),(.55,'203565'),(.78,'cd737f'),(1,INK)])
        for j in range(131):
            circle(j*257%720,j*157%821,1+j%3*.53,WHITE,.57+.32*cos(t*3+j))
        for j in range(1 if i==0 else 9):
            q=(p*1.65+j*.29)%1
            streak(810-q*990+j*26,312+q*571-j*14,1.3 if not j else .52)
        hills(t,803,['393558','1c1932','0a0f27'])
        actor(305,958,.54,t,'stand')
    elif i in (1,2):
        sun(360,637,63,t)
        for j in range(180):
            q=j*tau/180
            circle(350+278*cos(q),549+146*sin(q)+6*sin(j*37),2+j%3,GOLD,.72)
        if i==1:
            x,y=350+278*cos(p*tau),549+146*sin(p*tau)
            for k in range(30):
                circle(x+(x-360)*k*.022,y+(y-637)*k*.022,k*.65+5,BLUE,.12)
            planet(x,y,29,t,True)
        else:
            arc(360,637,205,0,tau,3,BLUE,.5)
            planet(360+205*cos(tau*p),637+205*sin(tau*p),37,t)
        label(360,935,'COMET' if i==1 else 'ANNUAL SHOWER',40,BLUE)
    else:
        planet(360,1710,900,t)
        arc(360,1710,920,4,5.6,15,BLUE,.38)
        x=581-446*p
        y=412+320*p
        streak(x,y,2.4)
        for j in range(45):
            u=(j*.73+t*1.7)%1
            circle(x+245*u,y-169*u+64*sin(j)*u,4*(1-u),GOLD)
        if i==3:
            circle(x,y,21,'905349')
        label(360,923,'HYPERSONIC' if i==3 else 'GLOWING GAS',43)


def gravity(i,p,t):
    sky(t,False)
    street(t*6)
    if i in (3,4):
        for j,x in enumerate([191,520]):
            box(x-80,397,160,78,INK,.87)
            label(x,456,['1 G','2 G'][j],61,BLUE if not j else GOLD)
            q=(p*2)%1
            if i==3:
                u=min(1,q*(j+1)*1.2)
                y=908-889*u*(1-u)/(j+1)
                actor(x,y,.69,t,'stand')
                line([(x-85,908-222/(j+1)),(x+85,908-222/(j+1))],4,MINT)
            else:
                y=544+328*min(1,q*q*1.45*(j+1))
                a.ball(x,y,t)
                label(x,947,'100%' if not j else '71%',39)
        return
    if i==5 or (i==0 and p<.4):
        box(101,766,519,108,'702f45')
        box(91,721,539,67,'fff7db')
        oval(192,706,97,36,WHITE)
        for x in (111,589):
            box(x,856,22,61,INK)
        a.pen.save()
        a.pen.translate(535,669+4*sin(t*4))
        a.pen.rotate(-pi/2)
        actor(0,0,1.08,t,'stand')
        a.pen.restore()
        box(309,611,320,156,'378db4')
        for x in range(324,623,26):
            box(x,612,8,151,BLUE,.55)
        label(360,477,'2 G',69,GOLD)
        return
    if i==2:
        box(246,637,116,163,'3b4e70')
        box(238,698,72,80,'527693')
        label(272,747,'5 KG',24)
    actor(360,917,1.13,t,'tired')
    for x in (147,563):
        y=544+126*ease(2*p)+12*sin(4*t)
        line([(x,480),(x,y),(x-16,y-16)],8,GOLD)
        line([(x,y),(x+16,y-16)],8,GOLD)
    box(103,363,514,76,INK,.85)
    label(360,414,['2 G','2× WEIGHT','FEELS LIKE 10 KG'][i],49,BLUE)


episodes=dict(blackhole=blackhole,rings=rings,mars=mars,echo=echo,
              eclipse=eclipse,meteor=meteor,gravity=gravity)
