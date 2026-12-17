"""Science shorts, collection three."""
from math import sin,cos,pi,tau
import art as a
from art import (BLUE, GOLD, WHITE, INK, RED, actor, box, circle, glow,
                 gradient, label, line, oval, planet, sky, street)
from wonders import hills, arc, ease, MINT, CORAL
from stories import sun

VIOLET='bc93ff'
SPECTRUM=('ff574f','ff9a4b','ffe259','48e4a2','38baff','8883ff','cc82ff')


def note(text,col=WHITE):
    box(68,883,584,77,INK,.85)
    label(360,936,text,38,col,548)


def arrow(x,y,dx,dy,col):
    u=(dx*dx+dy*dy)**.5
    if u<1:
        return
    line([(x,y),(x+dx,y+dy)],5,col)
    for s in (-1,1):
        line([(x+dx,y+dy),(x+dx-(17*dx+s*11*dy)/u,y+dy-(17*dy-s*11*dx)/u)],5,col)


def aurora(i,p,t):
    sky(t,True)
    if i in (0,6):
        for x in range(0,728,6):
            h=600+73*sin(x*.012+t)+31*sin(x*.025-t*1.5)
            for k in range(12):
                c=MINT if i==0 else (VIOLET if k<2 else MINT if k<7 else 'ff547a')
                box(x,h-k*18,7,20,c,.77*(1-k/12)**2)
        hills(t,774,['416496','192b50','0d142e'])
        actor(300,947,.62,t,'stand')
    if i in (1,2,3,4):
        if i<3:
            sun(18,620,149,t)
            for j in range(64):
                x=150+(j*71+t*129)%498
                y=620+sin(j*4)*164
                if i==2 and x>350:
                    y+=(1 if y>620 else -1)*166*ease((x-350)/150)
                line([(x-13,y),(x,y)],4,GOLD,.75)
        x=538 if i<3 else 217 if i==3 else 360
        if i>1:
            for side in (-1,1):
                for k in range(4):
                    w=154+k*30
                    if i==3 and side>0:
                        w+=173
                    for sign in (-1,1):
                        def path(u):
                            return x+side*(33+w*sin(u)),620+sign*(68+w*.64*sin(2*u))*cos(u*.72)
                        line([path(j*pi/100) for j in range(51)],3,BLUE,.54)
                        if i>=3:
                            circle(*path(1.57*(1-(t*.53+k*.28)%1)),7,MINT)
        planet(x,620,97,t)
        if i>=3:
            glow(x+36,543,72,MINT,.85)
        note(['','SOLAR WIND','MAGNETIC FIELD','MAGNETIC TAIL','POLAR REGIONS'][i],MINT)
    if i==5:
        q=(t*.47)%1
        glow(360,615,248,MINT,.35)
        for j in range(8):
            u=t+j*pi/4
            circle(360+47*cos(u),615+47*sin(u),30,BLUE if j%2 else VIOLET)
        circle(40+310*min(1,2*q),615,11,GOLD)
        if q>.5:
            arc(360,615,80+355*(q-.5),0,tau,12,MINT,2-2*q)
            glow(360,615,238,MINT,2-2*q)
        note('OXYGEN',MINT)
    if i==7:
        planet(360,632,211,t)
        for j in range(104):
            u=t*.2+j*tau/104
            x,y=360+123*cos(u),524+67*sin(u)
            line([(x,y),(x,y-19-13*sin(u*7+t))],6,MINT,.8)
        note('AURORAL OVAL',MINT)


def rainbow(i,p,t):
    if i in (0,1,5,6,7):
        gradient([(0,'122244'),(.56,'509adb'),(.83,'ffc590'),(1,INK)])
        for j in range(90):
            x=j*79%720
            y=341+(j*43+t*173)%508
            line([(x,y),(x-2,y+10)],2,WHITE,.47)
        x=360+(p-.5)*150 if i==6 else 360
        if i!=1:
            for j,col in enumerate(SPECTRUM):
                arc(x,642 if i==7 else 798,262-j*10,0,tau,11,col,.91)
        if i!=7:
            hills(t,775,['438f8b','226375','132a41'])
            if i==1:
                sun(146,525,76,t)
                for k in range(3):
                    arrow(220,523+k*37,298,91,GOLD)
            if i==5:
                line([(360,788),(600,788)],4,WHITE)
                line([(360,788),(555,612)],4,WHITE)
                arc(360,788,110,-.733,0,5,GOLD)
                label(533,737,'42°',42)
            actor(x if i!=0 else 114+455*p,936,.62,t,'run' if i==0 else 'walk' if i==6 else 'stand')
        else:
            glow(x,642,181,WHITE,.34)
            for j in range(17):
                oval((j*193+t*16)%800-51,836+42*sin(j),79,33,WHITE,.48)
    else:
        sky(t,True)
        glow(360,614,315,BLUE,.5)
        circle(360,614,201,BLUE,.24)
        arc(360,614,201,0,tau,4,BLUE)
        line([(25,484),(207,484)],6,WHITE)
        for j,c in enumerate(SPECTRUM):
            pts=[(207,484),(560,600+j*5),(325+j*6,813),(59,740+j*9)]
            for k in range(i-1):
                x,y=pts[k]
                end=pts[k+1]
                f=ease(p*3) if k==i-2 else 1
                line([(x,y),(x+(end[0]-x)*f,y+(end[1]-y)*f)],4,c if i>2 else WHITE)
        note(['REFRACTION','DISPERSION','REFLECTION'][i-2],BLUE)


def station(x,y,t):
    a.pen.save()
    a.pen.translate(x,y)
    a.pen.rotate(.14*sin(t)-.26)
    box(-114,-6,228,12,WHITE)
    for j in [-102,-58,23,67]:
        box(j,-53,37,106,GOLD)
        for k in range(7):
            box(j+2,-50+15*k,33,12,'38469c')
    box(-17,-36,34,72,'a1c8e7')
    circle(0,0,17,WHITE)
    circle(0,0,10,INK)
    a.pen.restore()


def orbit(i,p,t):
    sky(t,True)
    if i in (0,1,6):
        planet(360,1430,636,t)
        station(369+76*sin(t*.78),540+37*cos(t),t)
        if i==1:
            arrow(359,636,0,135,GOLD)
            note('~90% GRAVITY',GOLD)
        elif i==6:
            a.astronaut(181,702+41*cos(t),.8,.64,t,True)
            circle(257+14*sin(t),572+36*cos(t),17,RED)
            note('FREE FALL',BLUE)
    elif i in (2,3):
        planet(360,1130,436,t)
        line([(85,850),(124,548),(215,739)],72,'575477')
        actor(131,538,.46,t,'stand')
        def throw(q):
            return 165+(236 if i==2 else 446)*q,481+(214 if i==2 else 292)*q*q
        u=min(1,p*1.28)
        for k in range(28):
            if k/28<u:
                circle(*throw(k/28),4,WHITE)
        circle(*throw(u),18,GOLD)
        note('MORE SPEED' if i==3 else 'NO AIR')
    else:
        planet(360,619,169,t)
        arc(360,619,254,0,tau,3,BLUE,.57)
        u=tau*p-pi/2
        x,y=360+254*cos(u),619+254*sin(u)
        if i==4:
            circle(x,y,17,GOLD)
            arrow(x,y,-107*sin(u),107*cos(u),MINT)
        else:
            a.pen.save()
            a.pen.translate(x,y)
            a.pen.scale(.58,.58)
            station(0,0,t)
            a.pen.restore()
        if i==7:
            sun(86,447,41,t)
            note(f'{min(16,1+int(p*16))} / 16 SUNRISES',GOLD)
        else:
            note('90 MINUTES' if i==5 else 'ORBIT',MINT)


def tides(i,p,t):
    from stories import sea
    sky(t,True)
    if i in (0,7):
        gradient([(0,'271d49'),(.51,'ff946c'),(.74,'ffe19b'),(1,'af6d40')])
        sun(516,510,71,t)
        box(0,568,720,159,'558ab1')
        box(0,690,720,590,'daa669')
        for x in (212,312,412):
            h=110 if x!=312 else 169
            box(x,817-h,104,h,'b87a44')
            box(x,817-h,84,h,'ffcf84')
            for j in range(3):
                box(x+j*39,800-h,24,23,'ffcf84')
        arc(356,809,32,pi,tau,26,'874132')
        line([(350,646),(350,562)],5,INK)
        line([(356,578),(411,581+6*sin(t*5))],23,RED)
        if i==0:
            sea(956-339*ease(p),t,18)
        else:
            sea(898+26*sin(t),t,11)
            actor(116,834,.68,t,'stand')
    else:
        if i==5:
            sun(30,603,95,t)
        oval(341,604,159+ease(p)*42+(36 if i==6 else 0),148,BLUE,.67)
        planet(341,604,138,t*4)
        planet(621,604,52,t,True)
        if i in (1,2):
            for x,w in [(192,39),(340,70),(472,106)]:
                arrow(x,604,w,0,GOLD)
        else:
            u=tau*p
            circle(341+137*cos(u),604+137*sin(u),10,GOLD)
            if i==5:
                line([(108,604),(671,604)],3,WHITE,.55)
        note(['','STRONGER PULL','WEAKER PULL','TWO BULGES','24 H 50 MIN','ALIGNED','SPRING TIDES'][i],BLUE)


def venus_disk(x,y,r,t):
    glow(x,y,1.6*r,CORAL,.75)
    circle(x,y,r,'ffd196')
    a.pen.save()
    a.pen.arc(x,y,r,0,tau)
    a.pen.clip()
    for j in range(16):
        line([(x+r*k/20,y+r*(j/8-1+.09*sin(k*.19+t+j*.32))) for k in range(-21,22)],r*.065,'d67b45',.6)
    circle(x+.68*r,y+.55*r,r,INK,.44)
    a.pen.restore()


def venus(i,p,t):
    sky(t,True)
    if i==4:
        gradient([(0,'532232'),(.53,'f48d36'),(.77,'ffde86'),(1,'44253b')])
        sun(124+467*p,783-277*sin(pi*p),59,t)
        hills(t,778,['a45233','73364b','392338'])
        label(139,912,'WEST',41)
        label(574,912,'EAST',41)
    elif i in (0,2):
        venus_disk(360,605,193,t)
        u=tau*p
        arc(360,605,215,0,u+.001,5,GOLD)
        circle(360+150*cos(u),605+150*sin(u),14,WHITE)
        note('VENUS' if i==0 else f'{round(243*p)} EARTH DAYS',GOLD)
    elif i in (3,5,7):
        if i==3:
            planet(181,617,113,t)
            venus_disk(537,617,113,t)
        for j,x in enumerate((181,537)):
            u=tau*p*((-1 if not j else 1) if i==3 else (1 if not j else 243/117))
            arc(x,617,141,0,tau,4,GOLD,.5)
            line([(x,617),(x+141*cos(u),617+141*sin(u))],5,WHITE)
            circle(x+141*cos(u),617+141*sin(u),12,MINT)
            label(x,835,(['EARTH','VENUS'] if i==3 else ['SPIN','SOLAR DAY'])[j],36)
            if i!=3:
                label(x,629,['243','117'][j],61,GOLD)
        if i!=3:
            note('EARTH DAYS',BLUE)
    else:
        u=-tau*p*(1 if i==1 else 117/225)
        sun(360,614,81,t)
        arc(360,614,224,0,tau,3,WHITE,.54)
        x,y=360+224*cos(u),614+224*sin(u)
        venus_disk(x,y,61,t)
        if i==6:
            line([(360,614),(x,y)],4,GOLD)
            circle(x-56*cos(tau*p*117/243),y-56*sin(tau*p*117/243),10,MINT)
        note(f'{round((225 if i==1 else 117)*p)} EARTH DAYS',GOLD)


def tunnel(i,p,t):
    sky(t,True)
    if i==1:
        planet(360,608,188,t)
        note('NO AIR  •  NO SPIN',MINT)
        return
    for k,c in enumerate(('4ea4f9','65d5c0','a84e38','f47b38','ffbe54','fff3ad')):
        circle(360,632,[234,223,209,147,94,51][k],c)
    for k in range(3):
        arc(360,632,111+k*39,.18,pi-.18,3,WHITE,.3)
    box(327,389,66,484,INK)
    start,end=[(0,.43),(0,1),(0,.28),(.28,.48),(.41,.59),(.5,.89),(.74,1),(1,2)][i]
    u=start+p*(end-start)
    y=632-234*cos(pi*u)
    if i in (3,4,5):
        for x in (257,461):
            arrow(x,y,0,(632-y)*.81,BLUE)
    a.astronaut(360,y+33,.31,.3,t,True)
    if i==6:
        note(f'{round(42*u)} MINUTES',GOLD)
    else:
        note(['STRAIGHT THROUGH','','ACCELERATING','WEAKER GRAVITY','MAXIMUM SPEED','SLOWING DOWN','','ROUND TRIP'][i],MINT)


def flake(x,y,r,u,branches,irregular=False):
    a.pen.save()
    a.pen.translate(x,y)
    a.pen.rotate(u)
    for j in range(6):
        a.pen.rotate(pi/3)
        length=r*(.86 if irregular and j==2 else 1)
        line([(0,0),(0,-length)],max(2,r*.046),WHITE)
        for k in range(branches):
            at=(.33+.21*k)*length
            d=(.26-.05*k)*r
            for s in (-1,1):
                if irregular and j==4 and s==1 and k==2:
                    continue
                line([(0,-at),(s*d,-at-d*.6)],r*.033,BLUE)
                if branches==3:
                    line([(s*d*.55,-at-d*.33),(s*d*.55,-at-d*.76)],r*.024,WHITE)
    a.pen.restore()


def snow(i,p,t):
    gradient([(0,'101738'),(.5,'2d608a'),(.78,'22436a'),(1,'0b1531')])
    for k in range(75):
        circle((k*173+25*sin(k+t))%720,(k*71+t*(30+k%41))%1280,1+k%4,WHITE,.52)
    glow(360,615,316,BLUE,.56)
    if i in (2,3,4):
        r=112+45*p
        pts=[(360+r*cos(j*pi/3),612+r*sin(j*pi/3)) for j in range(6)]
        line(pts+[pts[0]],11,WHITE)
        for j,(x,y) in enumerate(pts):
            circle(x,y,31 if i==2 else 13,BLUE)
            if i==2:
                for s in (-1,1):
                    circle(x+31*cos(j*pi/3+s),y+31*sin(j*pi/3+s),15,WHITE)
            if i==4:
                line([(x,y),(x+(x-360)*.53*p,y+(y-612)*.53*p)],11,WHITE)
        note(['','', 'ICE STRUCTURE','6 SIDES','6 CORNERS'][i],BLUE)
    else:
        if i in (0,6):
            hills(t,824,['43649a','23375c','182b4a'])
        if i==1:
            for k in range(15):
                q=1-(p*2+k*.13)%1
                circle(360+231*q*cos(k*7),618+231*q*sin(k*7),7,BLUE)
        r=46+167*ease(p) if i in (1,5) else 211
        flake(360,601+47*sin(p*pi),r,t*.16,3 if i!=1 else 1,i==7)
        if i==6:
            note('TEMPERATURE + HUMIDITY',BLUE)
        if i==7:
            u=t*.16+pi
            arc(360+183*sin(u),601+47*sin(p*pi)-183*cos(u),44,0,tau,4,GOLD)


episodes=dict(aurora=aurora,rainbow=rainbow,orbit=orbit,tides=tides,venus=venus,tunnel=tunnel,snow=snow)
