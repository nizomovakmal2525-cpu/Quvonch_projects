"""Collection four. Everyday physics, in eight shots per episode."""
from math import sin,cos,pi,tau
import art as a
from art import (WHITE,BLUE,INK,GOLD,RED,circle,oval,box,line,gradient,
                 glow,label,actor,sky,street,planet)
from wonders import arc,ease,MINT,CORAL,hills
from lab import arrow,note,VIOLET
from stories import sun


def poly(points,col,alpha=1):
    a.pen.move_to(*points[0])
    for xy in points[1:]:
        a.pen.line_to(*xy)
    a.pen.close_path()
    a.paint(col,alpha)
    a.pen.fill()


def corn(x,y,r,t):
    for k in range(7):
        u=t*.45+k*tau/7
        circle(x+.64*r*cos(u),y+.64*r*sin(u),r*(.45+.1*sin(4*k)),GOLD if k==3 else WHITE)
    circle(x,y,.61*r,'ffedb4')
    circle(x+.14*r,y+.21*r,r*.23,'bc6330')


def popcorn(i,p,t):
    gradient([(0,'260e28'),(.58,'7d3439'),(.94,'231129'),(1,INK)])
    glow(360,609,360,CORAL,.48)
    if i==0:
        for j in range(13):
            v=(t*.58+j*.37)%1
            corn(185+j*29+39*sin(j*16+v),759-1510*v*(1-v),28+j%3*6,t+j)
        box(146,728,428,165,'cf4534')
        for j in range(6):
            box(155+j*73,738,39,144,'ffecc9')
        line([(124,728),(595,728)],26,'ffbb6c')
        oval(360,891,216,18,'782636')
        return
    u=ease((p-.25)*4) if i==5 else int(i==6)
    if u<1:
        oval(360,611,175,209,'aa421c')
        oval(360,603,161,191,'ffa329')
        oval(360,611,137,163,'ffdc8b')
        for j in range(49):
            x=360+110*sin(7*j)*cos(j*3)
            y=610+128*sin(3*j)
            r=9+6*sin(j+t)
            circle(x,y,r,WHITE,.55)
            if i in (2,3,4,7) and j%3==0:
                circle(x,y+9*sin(t*4+j),9+4*sin(t+j),BLUE if i==2 else WHITE)
        if i in (3,4):
            for s in (-1,1):
                arrow(360+s*90,610,s*(60+16*sin(t*5)),0,RED)
            for x in range(237,489,46):
                glow(x,816+11*cos(x+t*6),67,RED,1)
        if i==7:
            line([(370,403),(346,440),(385,455),(367,488)],9,INK)
            for k in range(12):
                q=(k*.27+t*.67)%1
                circle(366+q*36*sin(k),418-111*q,9*q+4,WHITE,1-q)
    if u:
        corn(360,602,214*u,t)
        for k in range(13):
            v=k*tau/13
            if i==5:
                line([(360+cos(v)*r*u,602+sin(v)*r*u) for r in (231,277)],6,GOLD)
            else:
                circle(360+142*cos(v),602+130*sin(v),9+4*sin(t+k),CORAL,.65)
    note(['','HARD SHELL','WATER','STEAM','SOFT STARCH','EXPANSION','AIR POCKETS','STEAM LEAK'][i],GOLD)


def ice(x,y,scale,angle=0):
    a.pen.save()
    a.pen.translate(x,y)
    a.pen.rotate(angle)
    a.pen.scale(scale,scale)
    poly([(-139,10),(-41,-79),(4,-24),(52,-46),(143,5),(201,175),
          (140,274),(24,306),(-141,233),(-192,111)],'d4fcff')
    poly([(-41,-79),(4,-24),(143,5),(24,306),(-70,123)],'80c7e9')
    poly([(52,-46),(143,5),(201,175),(111,220)],'67a4cc')
    poly([(-139,10),(-70,123),(24,306),(-141,233)],'99dfef')
    a.pen.restore()


def iceberg(i,p,t):
    gradient([(0,'123566'),(.48,'edbbaa'),(.8,'133454'),(1,INK)])
    if i in (1,2):
        sky(t,True)
        if i==1:
            for j,x in enumerate((192,528)):
                y=611+(1-2*j)*39*ease(p*2)
                box(x-107,y-127,214,165,BLUE if j else '397fca')
                box(x-124,y+39,248,16,WHITE)
                label(x,y-38,'ICE' if j else 'SEA',44)
                label(x,817,'LESS' if j else 'MORE',34,GOLD)
            note('SAME VOLUME')
        else:
            for j in range(6):
                u=j*pi/3+t*.14
                for k in range(3):
                    x=360+(69+71*k)*cos(u)
                    y=613+(69+71*k)*sin(u)
                    circle(x,y,24,BLUE)
                    for s in (-1,1):
                        circle(x+25*cos(u+s),y+25*sin(u+s),11,WHITE)
            note('OPEN STRUCTURE',BLUE)
        return
    sun(547,393,48,t)
    y=539+6*sin(t*2)
    box(0,y,720,1280-y,'154c7a')
    if i==0:
        x=51+136*p
        poly([(x-69,y-33),(x+80,y-33),(x+41,y),(x-46,y)],RED)
        box(x-38,y-74,79,41,WHITE)
        box(x-23,y-62,52,16,INK)
    ice(435 if i==0 else 360,y-122*(1-ease(p*2)) if i==3 else y+6*sin(t*2),
        1.19 if i==6 else .97,1.86*ease(p) if i==7 else .035*sin(t))
    box(0,y,720,1280-y,'004689',.49)
    for j in range(6):
        line([(x,y+j*21+6*sin(x*.05+t*2+j)) for x in range(0,725,5)],3,BLUE,.72/(j+1))
    if i in (3,4):
        arrow(271,484,0,159,GOLD)
        arrow(443,778,0,-159*ease(2*p),MINT)
    if i==5:
        label(361,719,'~90%',75,WHITE)
    note(['BELOW THE SURFACE','','','DISPLACEMENT','BALANCED FORCES','BY VOLUME','UNDERWATER SHELF','ROLLING ICE'][i],BLUE)


def frame(x,y,w,h,r,col):
    a.pen.new_path()
    for j,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        a.pen.arc(x+dx*(w/2-r),y+dy*(h/2-r),r,j*pi/2,(j+1)*pi/2)
    a.pen.close_path()
    a.paint(col)
    a.pen.fill()


def windows(i,p,t):
    sky(t,True)
    if i in (0,1,7):
        for k,c in enumerate(('5f6987','c8d4e2','95a3bd','263450')):
            frame(360,618,442-k*28,532-k*29,145-k*9,c)
        a.pen.save()
        frame(360,618,324,405,110,'66bdeb')
        # Clip clouds to the oval pane.
        a.pen.new_path()
        a.pen.save()
        a.pen.translate(360,618)
        a.pen.scale(158,201)
        a.pen.arc(0,0,1,0,tau)
        a.pen.restore()
        a.pen.clip()
        for k in range(37):
            oval((k*71-t*46)%570+90,614+98*sin(k)+p*95,52,23,WHITE,.8)
        poly([(100,667),(491,551),(504,567),(148,774)],'ced8ec')
        poly([(466,558),(482,503),(505,567)],RED)
        a.pen.restore()
        if i==1:
            note('LOWER PRESSURE OUTSIDE',BLUE)
    elif i in (2,5):
        r=156+26*(p if i==2 else .5-.5*cos(tau*p*2))
        circle(360,608,r,BLUE,.23)
        arc(360,608,r,0,tau,14,WHITE)
        for k in range(10):
            u=k*tau/10
            arrow(360+91*cos(u),608+91*sin(u),(r-106)*cos(u),(r-106)*sin(u),GOLD)
        note('CABIN PRESSURE' if i==2 else 'REPEATED LOADING',GOLD)
    else:
        r=9 if i==4 else 12+80*ease(p) if i==6 else 23
        frame(360,611,526,452,39,'34517a')
        for j in range(7):
            for sign in (-1,1):
                line([(x,610+sign*(31+j*19+109*min(1,max(0,(181-abs(x-360))/(r+38))))) for x in range(108,618,4)],4,BLUE,.68)
        frame(360,611,204,248,r,WHITE)
        frame(360,611,184,228,max(1,r-10),INK)
        for s in (-1,1):
            arrow(360+s*202,610,s*87,0,GOLD)
            for z in (-1,1):
                glow(360+s*100,611+z*121,75,RED if i==4 else MINT,.8+.2*cos(t*4))
        if i==4:
            q=ease(p*1.4)
            line([(461,489),(464+25*q,488-26*q),(470+16*q,480-40*q),(474+62*q,480-77*q)],5,RED)
        note({3:'LOAD PATHS',4:'HIGH STRESS',6:'ROUNDED CORNERS'}[i])


def ambulance(x,y,t):
    frame(x,y,216,101,13,WHITE)
    frame(x+116,y+22,79,58,12,WHITE)
    frame(x+79,y-15,48,44,6,'244468')
    box(x-107,y+22,253,14,RED)
    box(x-53,y-36,16,48,RED)
    box(x-69,y-20,48,16,RED)
    for j in (-65,103):
        circle(x+j,y+51,25,INK)
        circle(x+j,y+51,11,'93a3c3')
    box(x-16,y-65,32,16,RED)
    glow(x,y-61,62,RED,.6+.4*sin(t*12))


def siren(i,p,t):
    if i==7:
        sky(t,True)
        sun(360+134*sin(t),492,68,t)
        for j in range(86):
            box(100+6*j,694,6,67,('7345ec','327fff','46dda6','feeb62','ff7b45','fc4242')[j//15])
        for x in (187,269,379,455):
            box(x+49*sin(t),694,7,67,INK)
        note('SPECTRAL SHIFT',VIOLET)
        return
    sky(t,i in (2,3,4,5))
    if i in (0,1,6):
        street(t*65 if i==6 else 0)
    box(0,807,720,464,'262539')
    for j in range(8):
        box((j*122-(t*244 if i==6 else 0))%976-128,887,71,7,GOLD)
    x=[-95+909*p,183,360,128+418*p,109+250*p,339+288*p,333][i]
    speed=0 if i in (1,2,6) else 53
    for k in range(10):
        q=k+(t*2)%1
        arc(x-q*speed*.5,631,55*q+.01,0,tau,4,BLUE if i!=5 else GOLD,.9*(1-k/10))
    if i!=6:
        actor(99 if i==5 else 624,799,.6,t,'stand')
    ambulance(x,738,t)
    note(['PASSING BY','STEADY PITCH','WAVE FRONTS','MOVING SOURCE','HIGHER PITCH','LOWER PITCH','SAME SPEED'][i],GOLD)


def volcano(i,p,t):
    gradient([(0,'190e33'),(.49,'8b414b'),(.76,'fd8c49'),(1,INK)])
    if i in (2,3):
        frame(360,672,246,359,72,'84c1ce')
        frame(360,496,107,179,24,'84c1ce')
        frame(360,684,211,293,57,'8d3f23')
        box(286,393-(97*ease(p*2) if i==3 else 0),148,59,RED)
        for j in range(40):
            q=(j*.39+t*.36)%1
            x=360+sin(7*j)*min(78,37+max(0,525-(410*q)))
            y=792-(426 if i==3 else 206)*q
            circle(x,y,(5+10*q if i==3 else 4),GOLD,.91)
        note('SEALED' if i==2 else 'PRESSURE DROPS')
        return
    hills(t,722,['753847','402339','251b31'])
    glow(360,530,232,RED,.71)
    poly([(-60,877),(212,653),(308,545),(412,545),(508,653),(788,877)],'362338')
    for j in range(8):
        x=320+j*11
        line([(x,552),(x+26*(j-4),680),(x+72*(j-4),861)],9,'634053',.46)
    if i in (1,5):
        oval(360,787,162,69,RED)
        line([(360,783),(360,536)],85,'ff662e')
        for k in range(19):
            q=(k*.37+t*(.12 if i==5 else .29))%1
            circle(360+21*sin(k*3),790-231*q,6+q*(17 if i==5 else 6),GOLD)
        if i==5:
            box(307,525,106,48,'623b49')
        note('MAGMA' if i==1 else 'TRAPPED GAS',CORAL)
    if i in (0,4,7):
        for j in (-1,1):
            pts=[(360+j*(26+282*q/100)+12*sin(q*.19),540+309*q/100) for q in range(101)]
            part=pts[:max(2,int(101*ease(p*1.9)))]
            line(part,26,RED)
            line(part,8,GOLD)
        if i==4:
            note('LAVA',CORAL)
    if i==6 or i in (0,7) and p>.45:
        u=ease(p*2) if i==6 else ease((p-.45)*3)
        for j in range(51):
            q=(j*.17+t*.46)%1
            circle(360+176*sin(j)*q*u,544-186*q*u,(13+41*q)*u,'453a51' if j%3 else '715667',.89)
        for j in range(24):
            v=(t*.81+.31*j)%1
            circle(360+v*245*sin(j)*u,546-661*v*(1-v)*u,5,GOLD)
        note('ASH CLOUD' if i==6 else 'EXPLOSIVE ERUPTION',GOLD)


def dial(x,y,r,angle):
    circle(x,y,r+10,GOLD)
    circle(x,y,r,INK)
    for k in range(60):
        u=k*tau/60
        line([(x+r*q*sin(u),y-r*q*cos(u)) for q in (.85 if k%5==0 else .91,.96)],3,WHITE)
    for k,letter in enumerate('NESW'):
        u=k*pi/2
        label(x+.72*r*sin(u),y-.72*r*cos(u)+12,letter,31,GOLD)
    a.pen.save()
    a.pen.translate(x,y)
    a.pen.rotate(angle)
    for s in (-1,1):
        poly([(-18,0),(0,s*r*.68),(18,0)],RED if s<0 else WHITE)
    circle(0,0,11,GOLD)
    a.pen.restore()


def compass(i,p,t):
    sky(t,True)
    if i in (0,7):
        gradient([(0,'112140'),(.57,'397373'),(.87,'153033'),(1,INK)])
        for j in range(20):
            x=j*39
            y=418+141*sin(j*63)
            for k in range(3):
                poly([(x,y+k*92),(x-87,y+253+k*92),(x+87,y+253+k*92)],'144242' if j%2 else '205553')
    if i in (2,3):
        planet(352,602,162,t)
        if i==2:
            for r,c in [(149,'793c3b'),(103,RED),(51,GOLD)]:
                circle(352,602,r,c)
            for k in range(25):
                u=k*tau/25+t
                circle(352+78*cos(u),602+78*sin(u),7+2*sin(k),GOLD)
            note('LIQUID OUTER CORE',GOLD)
        else:
            for j in range(3):
                for s in (-1,1):
                    line([(352+s*(42+(183+39*j)*sin(q*pi/80)),602-(154+53*j)*cos(q*pi/80)) for q in range(81)],3,MINT)
            note('MAGNETIC FIELD',MINT)
        return
    if i==4:
        for x in range(51,700,72):
            arrow(x-52,827,146,-451,BLUE)
    angle=.31+1.47*cos(t*5)*max(0,1-2*p)**3
    if i in (5,6):
        angle=.64+.09*sin(t)
        line([(360,341),(360,855)],4,WHITE,.6)
        arc(360,617,245,-pi/2,-pi/2+angle,7,MINT)
        label(255,371,'TRUE',33)
        label(564,419,'MAGNETIC',29,MINT)
        note('DECLINATION' if i==6 else 'TWO NORTHS',BLUE)
    if i==7:
        angle=.1+1.48*ease(2*p)
        x=734-148*ease(2*p)
        box(x,581,62,64,RED)
        box(x+62,581,62,64,WHITE)
    dial(348 if i==7 else 360,615,174 if i==7 else 208,angle)
    if i==1:
        note('MAGNETIZED NEEDLE',GOLD)


def soap(x,y,r,t):
    glow(x,y,1.37*r,BLUE,.22)
    circle(x,y,r,BLUE,.12)
    for j,c in enumerate((MINT,VIOLET,'ff92cc',BLUE)):
        u=t*.26+j*pi/2
        arc(x,y,r,u,u+pi/2,6,c)
    arc(x,y,r*.84,3.7,4.32,10,WHITE,.85)
    arc(x,y,r*.91,.4,1.19,6,VIOLET)
    circle(x-r*.3,y-r*.52,.063*r,WHITE)


def bubble(i,p,t):
    gradient([(0,'180e36'),(.56,'29335a'),(.81,'461d51'),(1,INK)])
    for j in range(31):
        circle(j*61%720,317+(j*83-t*26)%609,3+j%8,VIOLET,.21)
    if i==0:
        line([(357,949),(357,777)],16,GOLD)
        line([(241,777),(241,543),(475,543),(475,777),(241,777)],13,GOLD)
        soap(360+75*sin(p*pi),656-233*p,65+65*p,t)
    if i==1:
        box(67,531,586,159,'338ac6')
        for s in (-1,1):
            for j in range(19):
                x=83+j*31
                line([(x,611+90*s),(x+5*sin(j+t*3),611+147*s)],5,GOLD)
                circle(x,611+86*s,12,MINT)
        label(360,629,'WATER',46)
        note('SOAP MOLECULES',GOLD)
    if i in (2,3,5):
        r=175+12*cos(4*t)*(1-p)
        soap(360,610,r,t)
        if i!=5:
            for j in range(8):
                u=j*pi/4
                d=249 if i==2 else 73
                arrow(360+d*cos(u),610+d*sin(u),(r-d)*cos(u),(r-d)*sin(u),GOLD)
        note({2:'SURFACE TENSION',3:'AIR PRESSURE',5:'MINIMUM AREA'}[i],MINT)
    if i==4:
        for k in (0,1):
            x,y=91+50*k,550-50*k
            line([(x,y),(x+170,y),(x+170,y+170),(x,y+170),(x,y)],5,BLUE)
        for x in (91,261):
            for y in (550,720):
                line([(x,y),(x+50,y-50)],4,BLUE)
        soap(515,612,112,t)
        note('EQUAL VOLUME')
    if i==6:
        for s in (-1,1):
            a.pen.save()
            a.pen.rectangle(360 if s==1 else 0,306,360,611)
            a.pen.clip()
            soap(360+s*(205-102*ease(p*2)),614,143,t)
            a.pen.restore()
        if p>.4:
            line([(360,515),(360,713)],5,WHITE)
        note('SHARED WALL',BLUE)
    if i==7:
        for x,y in [(360,614)]+[(360+166*cos(j*pi/3),614+166*sin(j*pi/3)) for j in range(6)]:
            pts=[(x+96*sin(j*pi/3),y+96*cos(j*pi/3)) for j in range(7)]
            poly(pts,VIOLET,.19+.08*sin(t+x))
            line(pts,5,MINT)
            arc(x,y,66,3.62,4.21,6,WHITE,.81)


episodes=dict(popcorn=popcorn,iceberg=iceberg,windows=windows,siren=siren,
              volcano=volcano,compass=compass,bubble=bubble)
