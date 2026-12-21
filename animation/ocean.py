"""Reusable deep-sea illustrations, selected by the subject of a spoken paragraph."""
from math import sin,cos,pi,tau,exp
import art as a
from art import line,box,circle,oval,label,glow,WHITE,INK,GOLD,BLUE
from animation.styles import MINT,PINK,ring,smooth

CUES=[
 ('foam cells|souvenir cup','cells','CRUSHED CELLS'),
 ('foam cup','cup','BEFORE THE DIVE'),
 ('challenger deep|mariana trench','map','WESTERN PACIFIC'),
 ('deepest place|deepest point','depth','HOW DEEP?'),
 ('support ship|release cable','ship','CAST OFF'),
 ('twice.*pressure|pressure.*twice','gauge','DOUBLE PRESSURE'),
 ('air bubble','bubble','TRAPPED AIR'),
 ('flashlight','beam','WHITE LIGHT'),
 ('red starfish','star','FADING RED'),
 ('absorbs red|blue light','spectrum','LIGHT ABSORPTION'),
 ('twilight zone','twilight','TWILIGHT ZONE'),
 ('lanternfish','fish','LANTERNFISH'),
 ('camouflage|silhouette','hide','COUNTERILLUMINATION'),
 ('sunlight is gone|midnight zone','dark','MIDNIGHT ZONE'),
 ('blue sparks|bioluminescence','sparks','BIOLUMINESCENCE'),
 ('anglerfish|dangling lure','lure','A LIVING TRAP'),
 ('marine snow','snow','MARINE SNOW'),
 ('above freezing|ocean temperature','cold','NEAR FREEZING'),
 ('shipwreck','wreck','WRECK DEPTH'),
 ('sides of the trench|trench walls','canyon','HADAL ZONE'),
 ('sonar|returning echo','ping','ECHO SOUNDING'),
 ('round trip','echo','DISTANCE FROM TIME'),
 ('thousand atmospheres','load','EXTREME PRESSURE'),
 ('spherical hull|pressure hull','hull','INSIDE THE SPHERE'),
 ('landing skids|soft sediment','mud','TOUCHDOWN'),
 ('amphipods','crust','LIFE AT THE BOTTOM'),
]

def polygon(points,color,alpha=1):
    c=a.pen
    c.move_to(*points[0])
    for v in points[1:]:c.line_to(*v)
    c.close_path()
    a.paint(color,alpha)
    c.fill()

def fish(x,y,r,t,color,lights=False):
    c=a.pen
    c.save()
    c.translate(x,y)
    c.scale(r,r)
    z=16*sin(t*6)
    polygon([(-71,0),(-125,-41+z),(-112,0),(-125,42+z)],color)
    polygon([(-52,-18),(-19,-56),(26,-26)],color)
    oval(0,0,88,34,color)
    oval(0,14,63,16,BLUE,.25)
    polygon([(12,0),(-32,11+6*sin(t*5)),(-5,-9)],BLUE,.6)
    circle(55,-6,11,GOLD)
    circle(57,-6,7,INK)
    circle(59,-9,2,WHITE)
    if lights:
        for i in range(8):
            xx=i*14-52
            yy=28-xx*xx*.003
            glow(xx,yy,16,MINT,.64)
            circle(xx,yy,3,MINT)
    c.restore()

def sub(x,y,r,t):
    c=a.pen
    c.save()
    c.translate(x,y)
    c.scale(r,r)
    for d in (-1,1):
        line([(d*47,31),(d*65,69)],9,WHITE)
    line([(-87,70),(89,70)],9,BLUE)
    box(-102,-24,60,47,'cf5e24')
    oval(-112,0,7,35*abs(sin(t*11))+3,WHITE)
    oval(0,0,94,54,'ef752d')
    oval(0,-12,87,40,GOLD)
    box(-39,-65,35,15,WHITE)
    circle(34,-4,46,'345268')
    circle(34,-4,37,INK)
    circle(34,-4,31,'207fa3')
    oval(26,-15,17,9,BLUE,.7)
    for k in range(8):circle(34+41*cos(k*pi/4),-4+41*sin(k*pi/4),2,WHITE)
    circle(86,19,6,WHITE)
    glow(86,19,26,GOLD,.7)
    c.restore()

def cup(x,y,r):
    c=a.pen
    c.save()
    c.translate(x,y)
    c.scale(r,r)
    polygon([(-92,-100),(92,-100),(62,107),(-62,107)],WHITE)
    oval(0,107,62,10,WHITE)
    polygon([(43,-100),(92,-100),(62,107),(25,107)],BLUE,.43)
    oval(0,-100,97,22,WHITE)
    oval(0,-100,85,14,'75a7b9')
    circle(0,7,40,'176e86')
    line([(-30,6),(-16,-6),(0,6),(16,-6),(30,6)],6,MINT)
    c.restore()

def draw(key,t,p,w,h):
    c=a.pen
    deep=key in 'dark sparks lure snow cold wreck canyon ping echo load hull mud crust'.split()
    top,mid=('083451','04172d') if deep else ('15748b','093859')
    if key in ('ship','twilight','hide','cells'):top='75dfdf'
    if key in ('dark','lure','sparks'):top,mid='041328','03091a'
    a.gradient([(0,top),(h*.45/1280,mid),(h/1280,'030919')])
    if not deep:
        for k in range(7):
            x=k*221+50*sin(t*.6+k)
            polygon([(x,0),(x+68,0),(x-188,h),(x-390,h)],MINT,.034)
    for i in range(83):
        circle((i*313+t*6)%w,(i*137-t*(5+i%9))%h,1+i%3*.5,BLUE,.14+.13*sin(t+i))
    c.save()
    c.translate(w/2,338 if w>h else 630 if h>w else 355)
    r=(1 if w>h else .59)*(1+.035*smooth(p))
    c.scale(r,r)
    u=smooth(p)
    if key=='cup':
        cup(-235,0,1.45)
        line([(-43,0),(66,0),(43,-23),(66,0),(43,23)],7,MINT)
        cup(257,119*u,1.45-1.09*u)
        line([(-424,168),(424,168)],4,BLUE)
    elif key=='cells':
        oval(-300,144,196,57,'e9a27d')
        cup(-278,55,.36)
        line([(-244,46),(62,-104)],2,WHITE)
        circle(230,0,193,WHITE)
        circle(230,0,185,INK)
        for i in range(-3,4):
            for j in range(-3,4):
                if i*i+j*j<=10:
                    oval(230+i*49,j*(49-26*u),22,22-15*u,MINT,.8)
    elif key=='map':
        for i in range(9):
            line([(-510,i*51-205),(510,i*51-205)],1,BLUE,.34)
        for i in range(17):
            line([(i*62-496,-203),(i*62-496,204)],1,BLUE,.3)
        for x,y,r in [(-308,-75,45),(-285,15,30),(-232,99,39),(-388,133,18),(-31,-180,25),(-12,-150,15)]:
            polygon([(x+cos(k*.45)*r*(1+.4*sin(k*4)),y+sin(k*.45)*r*1.5) for k in range(14)],'57bc9e')
        line([(219+82*cos(i*.019),i-173) for i in range(330)],10,'04152b')
        for i in range(3):ring(148,113,10+(t*34+i*32)%96,GOLD,3)
        circle(148,113,10,PINK)
        label(-27,121,'11° N   142° E',29,WHITE,221)
    elif key in ('depth','canyon'):
        if key=='canyon':
            c.rotate(-.18)
            c.scale(.76,1.4)
        for d in (-1,1):
            for k in range(3):
                polygon([(d*700,-350),(d*700,375),(d*(48+64*k),375)]+[(d*(90+67*k+i*11+17*sin(i)),287-i*19) for i in range(36)],['155570','103752','09243e'][k])
        if key=='depth':
            for i in range(8):box(-4,i*38-195,8,21,BLUE,.58)
            sub(0,-151+295*u,.55,t)
        else:
            c.scale(1.31,.714)
            sub(0,26+22*sin(t),1.03,t)
            for i in range(10):
                x=256+i*26
                y=(i*97-125*t)%540-270
                oval(x,y,20,8,BLUE,.15)
    elif key=='ship':
        y=-127+7*sin(t*2)
        polygon([(-260,y-48),(240,y-48),(173,y+14),(-209,y+14)],'ec6544')
        box(-157,y-99,163,52,WHITE)
        for i in range(5):box(-142+i*30,y-88,19,21,INK)
        line([(100,y-47),(100,y-128),(179,y-128)],7,WHITE)
        line([(179,y-128),(179,y+64-108*u)],4,INK)
        line([(x,y+6*sin(x*.034+t*2)) for x in range(-700,701,5)],5,MINT)
        sub(179,y+100+184*u,.67,t)
    elif key=='gauge':
        circle(0,0,195,'0d2036')
        ring(0,0,194,WHITE,9)
        for i in range(41):
            q=pi*(.75+1.5*i/40)
            line([(r*cos(q),r*sin(q)) for r in (141 if i%5==0 else 155,170)],5,BLUE if i<27 else PINK)
        q=pi*(.75+1.5*(1+u)/3)
        line([(0,0),(133*cos(q),133*sin(q))],10,GOLD)
        circle(0,0,16,WHITE)
        label(0,109,f'{1+u:.1f} atm',36,WHITE)
    elif key=='bubble':
        ring(0,0,169,BLUE,2,.45)
        r=169/(1+u)**(1/3)
        circle(0,0,r,MINT,.13)
        ring(0,0,r,MINT,5)
        ring(0,0,r*.83,WHITE,9,.75,3.72,4.56)
        label(0,26,f'{100/(1+u):.0f}%',52,WHITE)
        for d in [-1,1]:
            x=d*(346-u*120)
            line([(x+75*d,0),(x,0),(x+26*d,-24),(x,0),(x+26*d,24)],7,GOLD)
    elif key in ('star','beam'):
        if key=='beam':
            c.translate(-50,4)
            c.scale(1.22,1.22)
        for i in range(20):oval(-550+i*56,142+36*sin(i*8),75,53,'195175')
        light=u if key=='beam' else 1-u
        if key=='beam':
            polygon([(-425,-165),(306,-168),(153,227)],WHITE,.17*light)
            glow(79,0,312,GOLD,.4*light)
            line([(-525,-206),(-425,-165)],49,GOLD)
        pts=[(76+(175 if i%2==0 else 66)*sin(i*pi/5),-5-(175 if i%2==0 else 66)*cos(i*pi/5)) for i in range(10)]
        polygon(pts,'292f41')
        polygon(pts,'ff573c',light)
        for k in range(5):
            for r in range(20,143,19):circle(76+r*sin(k*tau/5),-5-r*cos(k*tau/5),5,GOLD,.14+.8*light)
    elif key=='spectrum':
        for k,col in enumerate(['ff504a','ff9747',GOLD,MINT,'4bc8ff','ae90ff']):
            x=k*131-330
            end=-185+[93,141,206,296,377,251][k]*min(1,2*p)
            line([(x,-195),(x,end)],24,col,.74)
            glow(x,end,62,col,.7)
            circle(x,end,10,WHITE)
    elif key=='twilight':
        for i in range(6):
            fish(387-(t*78+i*94)%790,67*sin(i)+i*26-168,.35+i*.04,t+i,'174360')
        for k in range(22):
            y=-244+k*24
            line([(365,y),(394 if k%5 else 422,y)],3,BLUE)
        label(235,0,'200 m',48,WHITE)
        sub(-125,9+119*u,1.17,t)
    elif key=='fish':
        fish(-176+325*p,26*sin(t),3.05,t,'306494',True)
    elif key=='hide':
        glow(0,0,430,MINT,.62)
        for i in range(9):
            q=i*tau/9+t*.09
            line([(0,0),(640*cos(q),640*sin(q))],20,MINT,.045)
        fish(0,0,2.27,t,'062744')
        oval(-27,4,303,134,MINT,.58*u)
        glow(-27,0,313,'a2ffff',.85*u)
    elif key=='dark':
        sub(-266,5*sin(t),1.4,t)
        polygon([(-148,24),(583,-187),(583,248)],GOLD,.35*max(0,1-3*p))
        box(-700,-360,1400,800,'010512',.68*smooth(3*p))
        glow(-223,0,80,BLUE,.36)
        circle(-224,-8,5,PINK)
    elif key=='sparks':
        for i in range(34):
            x=501*sin(3*i+.18*t)
            y=195*cos(7*i+.27*t)
            f=(1+sin(i*27+4*t))*.5
            glow(x,y,20+60*f,'0aabff',f)
            circle(x,y,2+5*f,MINT,f)
    elif key=='lure':
        oval(-241,48,224,149,'363765')
        polygon([(-98,20),(12,-73),(10,182),(-115,101)],INK)
        for i in range(7):
            x=-100+14*i
            y=19-i*11
            polygon([(x,y),(x+11,y-8),(x+16,y+36)],WHITE)
            polygon([(x,103+9*i),(x+12,111+9*i),(x+17,71+9*i)],WHITE)
        circle(-171,-14,28,GOLD)
        circle(-163,-14,19,INK)
        line([(-264+410*k/90,-80-111*sin(k*pi/90)+12*sin(t+k*.03)) for k in range(91)],8,'8780ac')
        glow(146,-80,108,MINT,.8)
        circle(146,-80,18,WHITE)
        c.save()
        c.scale(-1,1)
        fish(-472+319*u,-17+21*sin(t),.69,t,BLUE)
        c.restore()
    elif key=='snow':
        ring(0,0,239,'235573',30)
        ring(0,0,217,BLUE,3)
        for i in range(16):
            circle(239*sin(i*pi/8),239*cos(i*pi/8),6,INK)
        for i in range(160):
            x=200*sin(i*17)+8*sin(i+t)
            y=(i*33+t*(19+i%67))%435-217
            if x*x+y*y<43400:oval(x,y,1+i%5,2+i%3,WHITE,.34+.11*(i%6))
    elif key=='cold':
        ring(-107,118,56,WHITE,8)
        line([(-135,69),(-135,-181),(-81,-181),(-81,69)],7,WHITE)
        circle(-107,118,44,BLUE)
        line([(-107,92),(-107,-152+212*u)],28,BLUE)
        for i in range(12):box(-53,-167+21*i,23 if i%2 else 36,3,WHITE)
        label(190,19,f'{17-14*u:.0f} °C',79,MINT)
    elif key=='wreck':
        c.save()
        c.rotate(.14)
        polygon([(-370,0),(264,0),(392,-75),(281,117),(-269,117)],'5b4854')
        box(-228,-71,432,74,'415262')
        for k in range(4):box(-195+97*k,-149,50,79,'664b4a')
        for i in range(14):circle(i*43-279,39,7,INK)
        c.restore()
        polygon([(-510,-215),(-290+389*p,199),(12+389*p,199)],BLUE,.15)
        sub(-430,-140,.57,t)
    elif key=='ping':
        sub(0,-137,.92,t)
        for i in range(4):
            r=27+(t*150+i*74)%291
            ring(0,-110,r,MINT,5,1-r/391,.95,2.19)
        line([(x,183+24*sin(x*.015)+12*sin(x*.029)) for x in range(-590,591,5)],12,BLUE)
    elif key=='echo':
        line([(-343,-162),(-343,169),(-156,169),(-156,-162)],3,BLUE)
        y=-162+331*(1-abs(2*p-1))
        circle(-343 if p<.5 else -156,y,14,MINT)
        box(-444,169,403,10,GOLD)
        label(186,-42,f'{2*p:.1f} s',68,MINT)
        label(186,76,'1,500 m/s × 2 s ÷ 2',44,WHITE)
        if p>.72:label(186,156,'≈ 1,500 m',54,GOLD)
    elif key=='load':
        circle(0,0,108,BLUE)
        circle(0,0,93,INK)
        label(0,16,'1,000+',44,WHITE)
        for i in range(12):
            c.save()
            c.rotate(i*pi/6)
            x=139+46*(1+cos(t*4))
            line([(x+52,0),(x,0),(x+19,-14),(x,0),(x+19,14)],6,PINK)
            c.restore()
    elif key=='hull':
        ring(0,0,192,BLUE,34)
        ring(0,0,172,WHITE,3)
        circle(0,0,166,'274760')
        circle(0,-48,54,GOLD)
        oval(0,-45,46,33,INK)
        for d in (-1,1):circle(d*16,-48,5,MINT)
        oval(0,66,69,62+4*sin(4*t),GOLD)
        box(-113,72,226,49,'132437')
        line([(x,96+11*sin(.09*x+4*t)) for x in range(-96,97,3)],3,MINT)
    elif key=='mud':
        polygon([(-700,130),(700,130),(700,400),(-700,400)],'735850')
        sub(0,-99+119*smooth(2*p),1.56,t)
        if p>.44:
            f=(p-.44)*1.78
            for i in range(75):
                x=(-1 if i%2 else 1)*(100+i*5*f)
                circle(x,134-155*f*abs(sin(9*i)),13+40*f,'f6bc80',.26*(1-f))
    elif key=='crust':
        for k in range(20):oval(-550+k*57,161+27*sin(k),62,41,'76544d')
        c.translate(-214+371*p,32+5*sin(t*7))
        for k in range(9):
            x=143-k*37
            y=k*k*2.4-15*k
            z=16*cos(k-8*t)
            line([(x,y),(x+z,53),(x+z-28,90)],5,'f29f87')
            oval(x,y,34,52-3*k,'ffaa8d')
            oval(x,y-12,28,24-1.4*k,'ffcead')
        circle(156,-17,10,INK)
        for d in (-1,1):line([(161,-16),(233,-69+24*d),(309,-43+d*32+19*sin(t*4))],4,GOLD)
    c.restore()
    return MINT
