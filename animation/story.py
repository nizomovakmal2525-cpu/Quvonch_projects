"""Word-cued shots for the two original landscape stories. 1280 x 720."""
from bisect import bisect_right
from math import sin,cos,pi,tau,exp
import re
import art as a
from art import line,box,circle,label,oval,glow,WHITE,INK,GOLD,BLUE
from animation.styles import MINT,PINK,ring,gear,hoist,ground,smooth

# Each cut is tied to the first spoken word of its cue, in script order.
POWER = """
it is seven|night|7 PM
everyone is cooking|homes|PEAK DEMAND
somewhere under|drop|UNDER YOUR STREET
a second later|lights|POWER RESTORED
where did|dial|FROM GRAVITY?
rewind|sun|12 PM
solar panels|solar|SURPLUS POWER
instead of|motor|FOLLOW THE CURRENT
inside the shaft|tower|THE SHAFT
its only|block|100 METRIC TONS
sixty small|cars|60 CARS
the motor winds|lift|CHARGING
at the top|brake|LOCKED
the motor switches|dial|MOTOR OFF
stored in|high|ENERGY AT HEIGHT
for hours|clock|ZERO MOTOR POWER
at dinner|night|7 PM
the block descends|drop|CONTROLLED DESCENT
the cable turns|motor|GENERATING
the harder|brake|RESISTANCE
but can|homes|HOW MANY HOMES?
multiply|math|MASS × GRAVITY × HEIGHT
for a drop|high|100 METERS
ninety eight|energy|98 MILLION JOULES
that sounds|dial|HOW MUCH IS THAT?
divide by|math|98 ÷ 3.6
twenty seven kilowatt|energy|≈ 27 kWh
at a steady|homes|1 kW EACH
twenty seven homes|lights|27 HOMES
just one hour|clock|ONE HOUR
make the block|race|DOUBLE SPEED
twice the power|motor|2× POWER
the catch|race|HALF THE TIME
you have changed|energy|SAME ENERGY
a shaft ten|tower|1 KILOMETER
ten times as much|lift|10× STORAGE
but the cable|block|MORE WEIGHT
the structure|gear|MORE STRESS
friction|loss|ENERGY LOST
so the secret|drop|GRAVITY
it is an empty|tower|HEIGHT
a machine|motor|TWO DIRECTIONS
until the moment|lights|POWER ON DEMAND
"""
AUDIO = """
you are sitting|jet|WINDOW SEAT
you put on|phones|NOISE CANCELING
press a button|switch|ON
and the deep|quiet|WHERE DID IT GO?
here is|jet|THE ENGINE IS STILL ON
another sound|double|MORE SOUND?
so how|zero|LESS NOISE?
imagine one|jet|STEADY HUM
air molecules|air|AIR IN MOTION
the pressure|meter|PRESSURE
draw those|trace|ONE WAVE
now play|double|A SECOND NOTE
if both|air|PUSH TOGETHER
add together|sum|IN PHASE
the peaks|trace|DOUBLE AMPLITUDE
you hear|meter|LOUDER
slide the second|shift|SHIFT THE WAVE
stop when|zero|PEAK MEETS DIP
one sound|air|EQUAL AND OPPOSITE
add those|zero|ADD THEM UP
the result|flat|FLAT LINE
at this particular|quiet|ONE POINT IN SPACE
your eardrum|air|NO PRESSURE CHANGE
real headphones|phones|OUTSIDE MICROPHONE
a processor|chip|COMPUTE THE INVERSE
so that|zero|OPPOSITE PRESSURE
some designs|quiet|INSIDE MICROPHONE
consider a low|trace|100 Hz
each cycle|timer|10 ms
half a cycle|shift|5 ms
for a steady|zero|PEAK TO DIP
now try|fast|1,000 Hz
half a cycle|timer|0.5 ms
even a small|error|TIMING ERROR
move the ear|phones|DISTANCE MATTERS
a sudden clap|burst|A SUDDEN CLAP
it contains|fast|MANY FREQUENCIES
that is why|phones|A SOFT SEAL
it physically|quiet|PASSIVE ISOLATION
take the headphones|jet|STILL ROARING
you have not|air|SOUND TRAVELS ON
two tiny pockets|quiet|RIGHT AT YOUR EARS
"""

class Director:
    def __init__(self,style,words,starts,seconds):
        self.style=style
        text=' '.join(re.sub('[^a-z]','',w.lower()) for w in words)
        cursor=0
        self.times=[]
        self.shots=[]
        for row in (POWER if style=='blueprint' else AUDIO).strip().splitlines():
            cue,shot,title=row.split('|')
            at=text.index(cue,cursor)
            cursor=at+len(cue)
            self.times.append(float(starts[text[:at].count(' ')]))
            self.shots.append((shot,title))
        self.times[0]=0
        self.times.append(seconds)

    def paint(self,now):
        i=bisect_right(self.times,now)-1
        t=now-self.times[i]
        p=t/(self.times[i+1]-self.times[i])
        shot,title=self.shots[i]
        ground(self.style,1280,720,i)
        col=BLUE if self.style=='blueprint' else MINT
        c=a.pen
        c.save()
        c.translate(640,335)
        zoom=1+.085*(smooth(p) if i%2 else 1-smooth(p))
        c.scale(zoom,zoom)
        if self.style=='blueprint':
            gravity(shot,title,t,p)
        else:
            acoustic(shot,title,t,p)
        c.restore()
        box(0,0,1280,92,INK,.8)
        label(640,66-10*exp(-8*t),title,52,col,1140)
        return col

def city(p,lit):
    for i in range(9):
        x=(i-4)*121
        h=120+(i*89)%154
        box(x-55,206-h,110,h,'102341')
        line([(x-54,206),(x-54,206-h),(x+54,206-h),(x+54,206)],3,BLUE,.7)
        for r in range(int(h/36)):
            for k in range(3):
                on=i<lit and (k+r+i)%5!=0
                box(x-42+31*k,220-h+33*r,20,19,GOLD if on else BLUE,1 if on else .09)
    line([(-580,206),(580,206)],4,BLUE)

def gravity(shot,title,t,p):
    c=a.pen
    if shot in ('night','lights','sun'):
        day=shot=='sun'
        x=-330+550*smooth(p) if day else 327
        glow(x,-118,225,GOLD if day else BLUE,.65)
        circle(x,-118,56,GOLD if day else WHITE)
        if not day:circle(x-20,-135,49,'122f51')
        city(p,10*smooth(1.5*p) if shot=='lights' else 0)
    elif shot=='solar':
        glow(-370,-123,155,GOLD,.8)
        circle(-370,-123,50,GOLD)
        for i in range(8):
            x=-430+i*64
            y=-55+((t*150+i*33)%120)
            line([(x,y),(x+45,y+33)],5,GOLD)
        for i in range(14):
            for r in range(4):
                x=i*65-458-r*18
                box(x,66+r*36,62,32,BLUE,.42+.28*sin(i+t*4))
                line([(x,66+r*36),(x+62,66+r*36)],2,WHITE)
        gear(395,-58,84,t*2,GOLD)
    elif shot in ('tower','lift','high','drop'):
        c.translate(0,-12)
        c.scale(.79,.79)
        hoist({'tower':8 if 'KILO' in title else 1,'lift':2,'high':3,'drop':4}[shot],t,p)
        for d in [-1,1]:
            for i in range(12):
                box(d*412-87,i*41-244,174,34,'37628c',.45)
                line([(d*412-67,i*41-240),(d*412-37,i*41-218)],3,BLUE,.4)
    elif shot=='homes':
        for i in range(27):
            x=i%9*115-460
            y=i//9*118-108
            box(x-39,y,78,62,'1b4c72')
            line([(x-50,y),(x,y-37),(x+50,y)],7,WHITE)
            box(x-15,y+12,30,34,GOLD if i<27*p else BLUE,.96)
    elif shot=='cars':
        for i in range(60):
            x=i%10*100-450
            y=i//10*62-136
            box(x-40,y,80,22,GOLD if i<60*p else BLUE)
            box(x-19,y-14,38,14,WHITE)
            for d in (-1,1):circle(x+d*25,y+22,9,INK)
    elif shot in ('motor','gear','brake'):
        angle=0 if shot=='brake' else t*(3 if '2×' in title else 1.6)
        gear(-105,1,140,angle,GOLD)
        gear(132,1,92,-angle*1.5,BLUE)
        for d in [-1,1]:
            x=d*(365-86*smooth(p))
            if shot=='brake':
                box(x-22,-95,44,190,PINK)
                continue
            for k in range(6):
                circle(d*(296+(t*124+k*39)%234),0,8,MINT)
    elif shot=='block':
        for x in (-153,153):
            line([(x,-235),(x,-51)],14,WHITE)
        box(-237,-51,474,188,BLUE)
        box(-220,-34,440,154,'1c4460')
        label(0,80,'100 t',100,WHITE)
    elif shot=='race':
        for i in range(2):
            x=i*434-217
            box(x-84,-175,168,355,INK)
            box(x-70,-166+min(1,p*(i+1))*264,140,72,[BLUE,GOLD][i])
            label(x,224,['1×','2×'][i],35,WHITE)
    elif shot in ('clock','dial'):
        ring(0,0,161,BLUE,10)
        for k in range(12):
            line([(r*cos(k*pi/6),r*sin(k*pi/6)) for r in [132,154]],6,WHITE)
        angle=p*tau-pi/2
        line([(0,0),(119*cos(angle),119*sin(angle))],9,GOLD)
        circle(0,0,16,WHITE)
    elif shot=='math':
        label(0,-30,'100,000 × 9.81 × 100' if 'MASS' in title else '98 MJ  ÷  3.6',78,WHITE,1030)
        box(-399,44,798*smooth(p*2),5,BLUE)
        if p>.45: label(0,145,'98,100,000 J' if 'MASS' in title else '≈ 27 kWh',65,GOLD)
    else:
        box(-411,-107,822,214,WHITE)
        box(-400,-96,800,192,INK)
        box(411,-40,29,80,WHITE)
        n=20-5*p if shot=='loss' else 20*smooth(2*p)
        for i in range(20):
            box(-390+i*39,-86,32,172,MINT if i<n else PINK,1 if i<n else .35)


def acoustic(shot,title,t,p):
    if shot=='jet':
        # Fan behind a cabin window. Counter-rotating highlights on the casing.
        for i in range(17):
            x=600-(i*127+t*380)%1200
            y=i*29-224
            line([(x,y),(x+79,y)],3,BLUE,.28)
        circle(0,0,207,WHITE)
        circle(0,0,187,INK)
        for i in range(22):
            q=i*tau/22+t*2.8
            line([(r*cos(q+.002*r),r*sin(q+.002*r)) for r in range(35,180,12)],14,BLUE,.84)
        circle(0,0,47,MINT)
        circle(0,0,33,INK)
        for d in [-1,1]:
            for i in range(4):
                r=223+(i*60+t*133)%240
                q=pi if d<0 else 0
                ring(0,0,r,PINK,6,1-(r-223)/252,q-.38,q+.38)
    elif shot in ('phones','quiet'):
        ring(0,5,165,WHITE,24,1,pi,tau)
        ring(0,5,140,MINT,6,1,pi,tau)
        for d in [-1,1]:
            x=d*(169+30*(1-smooth(p*2)))
            box(x-38,-11,76,148,WHITE)
            box(x-25,-4,50,135,'2b3957')
            box(x-14,14,28,74,MINT)
            for k in range(5):
                r=42+(k*56-t*104)%280
                q=pi if d<0 else 0
                ring(x,64,r,PINK,6,.8-r/500,q-.43,q+.43)
        ring(0,48,108,BLUE,3,.8)
        line([(x,48+sin(x*.08-t*4)*(2 if shot=='quiet' else 32)) for x in range(-91,92)],5,GOLD)
    elif shot=='switch':
        for x in range(-155,156):
            box(x,-91,2,182,MINT,.67)
        for x in [-155,155]:circle(x,0,91,MINT,.67)
        circle(-155+310*smooth(p*2),0,77,WHITE)
        glow(155,0,155,MINT,.6*smooth(p*2))
    elif shot=='chip':
        for d in [-1,1]:
            for k in range(7):
                y=k*40-120
                line([(d*142,y),(d*278,y),(d*350,y*1.6),(d*492,y*1.6)],3,BLUE)
                circle(d*492,y*1.6,7,MINT)
                circle(d*210+((t*102+k*23)%118-59),y,6,GOLD)
        box(-154,-154,308,308,MINT)
        box(-143,-143,286,286,INK)
        label(0,23,'DSP',75,WHITE)
    elif shot=='air':
        for i in range(33):
            x=i*29-464
            phase=x*.024-t*4
            for j in range(10):
                circle(x+31*sin(phase)+sin(t+j),j*32-144+4*sin(i+j+t),6,
                       PINK if cos(phase)<-.42 else MINT,.84)
    elif shot in ('meter','timer'):
        ring(0,35,181,BLUE,11,1,pi*.78,pi*2.22)
        for i in range(31):
            q=pi*(.78+i*.048)
            line([(r*cos(q),35+r*sin(q)) for r in (150,170)],5,PINK if i>23 else WHITE)
        q=pi*(.78+1.44*(p if shot=='timer' else .5+.45*sin(t*5)))
        line([(0,35),(143*cos(q),35+143*sin(q))],10,GOLD)
        circle(0,35,21,GOLD)
        label(0,184,title if shot=='timer' else 'SOUND LEVEL',42,WHITE)
    elif shot in ('burst','fast','flat','trace'):
        for i in range(3):
            pts=[]
            for x in range(-510,511,3):
                v=sin(x*(.15 if shot=='fast' else .019)-t*4)
                if shot=='burst':
                    v=sin(x*.45)*cos(x*.21)*exp(-((x+450-900*p)/75)**2)
                if shot=='flat':v=0
                pts.append((x,(145-i*6)*v))
            line(pts,13 if i==0 else 6,MINT,.23 if i<2 else 1)
        circle(*pts[int(p*(len(pts)-1))],12,GOLD)
    else:
        phase=pi*({'shift':smooth(p),'zero':1,'error':1+.29*sin(3*t)}.get(shot,0))
        for k,col in enumerate([MINT,PINK,GOLD]):
            y=(k-1)*135
            line([(-441,y),(461,y)],2,WHITE,.26)
            label(-489,y+10,['A','B','='][k],36,col)
            pts=[]
            for x in range(-433,460,4):
                u=x*.021-t*3
                v,w=sin(u),sin(u+phase)
                pts.append((x,y+43*(v,w,v+w)[k]))
            line(pts,6,col)
