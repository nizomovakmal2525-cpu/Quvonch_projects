"""Vertical What If series. Run from animation with PYTHONPATH including that folder."""
from pathlib import Path
import math,sys,subprocess,wave,random,io,tempfile
from math import pi,tau,sin,cos
from functools import lru_cache
from bisect import bisect_right
import numpy as np
import cairocffi as ca
from PIL import Image,ImageFont,ImageDraw
import art as a
from art import label,box,circle,line,oval,actor,planet,gradient,glow,WHITE,BLUE,INK,GOLD,RED
from lab import arrow,station
from wonders import arc,MINT,hills,CORAL
from stories import sea,sun
from sound import Narrator,mix

ROOT=Path(__file__).parent
FPS=16
FONT=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)

@lru_cache(None)
def icon(symbol):
    img=Image.new('RGBA',(160,160))
    ImageDraw.Draw(img).text((0,0),symbol,font=FONT,embedded_color=True)
    assert img.getbbox(),symbol
    b=io.BytesIO()
    img.crop(img.getbbox()).save(b,format='PNG')
    b.seek(0)
    return ca.ImageSurface.create_from_png(b)

def sprite(symbol,x,y,size,angle=0):
    im=icon(symbol)
    pen=a.pen
    pen.save()
    pen.translate(x,y)
    pen.rotate(angle)
    k=size/max(im.get_width(),im.get_height())
    pen.scale(k,k)
    pen.set_source_surface(im,-im.get_width()/2,-im.get_height()/2)
    pen.paint()
    pen.restore()

def surface():
    return ca.ImageSurface(ca.FORMAT_RGB24,720,1280)

def context(image):
    a.pen=ca.Context(image)
    a.pen.set_line_cap(ca.LINE_CAP_ROUND)
    a.pen.set_line_join(ca.LINE_JOIN_ROUND)

def background(num,j,hue):
    image=surface()
    context(image)
    rng=random.Random(num*10+j)
    gradient([(0,'080d21'),(.42,hue),(.68,'202242'),(.83,'0c1022'),(1,'060919')])
    glow(360,552,349,BLUE,.16)
    for _ in range(99):
        circle(rng.randrange(720),rng.randrange(950),rng.uniform(.6,2.1),WHITE,rng.uniform(.12,.62))
    if num<=7 or 36<=num<=42:
        for layer,c in enumerate(['303454','181a36']):
            for x in range(-7,730,68):
                y=rng.randint(658,756)+55*layer
                box(x,y,61,922-y,c)
                for k in range(6):
                    for w in range(3):
                        if rng.random()>.5:
                            box(x+8+w*17,y+10+19*k,8,9,GOLD,.36)
        box(0,901,720,22,INK)
    elif 15<=num<=21 or 29<=num<=35 or 52<=num<=57:
        hills(0,774,['356577','19374d','0e1934'])
    else:
        for r in (147,215,284):
            arc(360,589,r,0,tau,2,WHITE,.085)
    gradient_overlay=ca.LinearGradient(0,845,0,1040)
    gradient_overlay.add_color_stop_rgba(0,.035,.048,.108,0)
    gradient_overlay.add_color_stop_rgba(1,.035,.048,.108,1)
    a.pen.rectangle(0,845,720,435)
    a.pen.set_source(gradient_overlay)
    a.pen.fill()
    return image

def caps(words):
    a.font(44)
    groups=[]
    for k,w in enumerate(words):
        size=min(621,a.pen.text_extents(w.upper())[4])
        if not groups or len(groups[-1])>=4 or sum(x[2]+14 for x in groups[-1])+size>624:
            groups.append([])
        groups[-1].append((k,w.upper(),size))
    return [g for g in groups for _ in g]

def draw_scene(n,j,t,p,icons,color):
    symbol=icons[j]
    u=1-(1-min(1,p*8))**3
    q=t*.8
    x=360+33*sin(q)
    y=551+15*sin(t*1.5)
    if n>=51:
        return frontier(n,j,t,p,icons,color)
    if n<=7:
        if n==1:
            actor(119+p*480,897,.99,t,'walk' if j!=2 else 'run')
            for k in range(6):
                v=(t+k/6)%1
                sprite('🪙',127+465*v,738-82*sin(pi*v),29)
            steps=[0,24,100,10000,1000000,1000100]
            amount=round(steps[j]+(steps[j+1]-steps[j])*min(1,p*1.65))
            label(360,389,f'${amount:,}',53,MINT)
        elif n==2:
            nights=[0,0,10,20,27,30]
            k=round(nights[j]+(nights[j+1]-nights[j])*min(1,p*2.3))
            label(360,391,f'${.01*(2**k):,.2f}',47,MINT)
            for i in range(21):
                h=14+139*(i/20)**4*min(1,p*2)
                box(101+i*25,877-h,17,h,color,.9 if i<=k*.7 else .25)
        elif n==3:
            actor(172+336*max(0,p-.18),903,.78,max(0,t-1),'walk')
            box(62,646,535,259,INK,.56)
            actor(172+p*336,903,.78,t,'walk')
        elif n in (4,7):
            for k in range(60):
                v=k*pi/30
                circle(360+202*cos(v),560+202*sin(v),4,color,.8 if k<60*p else .23)
            actor(135,902,.64,t,'stand')
            label(439,853,f'{int(60*(1-p if n==4 else p)):02} '+('SEC' if n==4 else 'MIN'),47)
        elif n==5:
            if j in (2,3):
                planet(360,769,129,t)
            else:
                for l in (136,588):
                    oval(l,785,55,122,color,.4)
                actor(136+452*min(1,p*4),892,.74,t,'run')
        else:
            for k in range(4):
                r=(t*100+76*k)%303
                arc(360,525,r+1,0,tau,3,color,1-r/304)
            actor(482,909,.77,t,'stand')
        sprite(symbol,x,y,168*u+5,.07*sin(t*2))
    elif n<=14:
        if n==8:
            planet(360,627,141,t)
            for k in (0,1):
                v=q*(1.12-.68*k)+j
                planet(360+(212+84*k)*cos(v),627+(146+k*67)*sin(v),42-16*k,t,True)
        elif n in (9,13,14):
            if n==14:sun(139,623,74,t)
            else:planet(139,623,85,t)
            sprite('🔵' if n==14 else '🪐' if n==9 else '⭐',579,623,151,.23)
            for k in range(6):
                v=(t*.31+k*.036)%1
                circle(225+270*v,623,3+k*.9,color)
            label(360,820,('LIGHT YEARS' if n==13 else 'RADIO WAVES' if n==9 else 'SPEED OF LIGHT'),33)
        elif n==10:
            for i,c in enumerate(('c77858','ffe2ac','ce8267','a15240','f9bc83','763746')):
                circle(360,1076,549-i*57,c)
            for i in range(4):
                oval((i*177+t*31)%780-30,676+38*sin(i),103,18,'fbc790',.67)
            sprite('🛰',368,567+214*p,94,t*.57)
        elif n==11:
            sprite('🪐',530,462,193,.24)
            sea(746,t,19)
            sprite('⛵',231+147*p,687+13*sin(t*2),145,.1*sin(t*2))
        else:
            sun(354+187*cos(pi*p),652-121*sin(2*pi*p),72,t)
            hills(t,727,['875348','553941','241d37'])
        sprite(symbol,x,425,110*u+3,.08*sin(t))
    elif n<=21:
        animal=icons[0]
        if n in (16,18,20,21):
            for k in range(23):
                v=(t*.17+k*.735)%1
                arc((k*139)%720,864-496*v,3+k%9,0,tau,2,BLUE,.52)
            sea(845,t,13)
        if n==15:
            for k in range(6):
                sprite('🌻',58+124*k,798+28*sin(t+k),106,.1*sin(k+t))
        if n==17:
            sea(766,t,15)
            for k in range(10):
                v=(t*2+k*.1)%1
                circle(421-198*v,743-145*sin(pi*v),5,BLUE)
        if n==19:
            glow(360,620,264,GOLD,.46)
            for x1 in [264,457]:
                oval(x1,538,51,32,MINT)
                oval(x1,538,8+20*p,29,INK)
        if n==15 and j in (2,3):
            for k in range(6):
                arc(58+124*k,785+28*sin(t+k),24,0,tau,7,'ce8cff',.87)
        if n==16 and j in (1,2,3):
            for k in range(13):
                circle(116+18*k,595+19*sin(t+0.4*k),12,RED)
                circle(116+18*k,595+19*sin(t+0.4*k),7,WHITE)
        if n==17:
            for k in range(6):
                v=(t*2+k*.17)%1
                arc(252+148*sin(q),746,1+71*v,pi,tau,3,BLUE,1-v)
            sprite(animal,360+143*sin(q),652-38*abs(sin(7*t)),164,.1*cos(t*7))
        elif n==18 and j in (2,3):
            for side in (-1,1):
                oval(360+side*67,594,48,21,WHITE)
                circle(360+side*67,594,12,INK)
                if side*sin(t)>.0:
                    box(360+side*67-51,566,102,55,'1b2f50')
                    arc(360+side*67,572,34,.28,pi-.28,6,WHITE)
            sprite(animal,360+100*sin(q),739,149)
        elif n==20:
            for k in range(7):
                for h in range(3):
                    box(161+k*58,551+h*57,54,53,[MINT,RED,GOLD][(k+h+j)%3],.16+.15*cos(t+k))
            sprite(animal,360+143*sin(q),658+39*sin(q*2),192,.18*cos(q))
            glow(360+143*sin(q),658+39*sin(q*2),129,[GOLD,RED,MINT,BLUE,WHITE][j],.6)
        elif n==21 and j in (1,2,3):
            planet(360,638,146,t)
            for k in range(4):
                arc(360,624,158+22*k,0,tau,3,MINT,.46)
            sprite(animal,360+202*cos(q),624+183*sin(q),96,q)
        else:
            sprite(animal,360+143*sin(q),671+46*sin(q*2),192,.18*cos(q))
        if j:sprite(symbol,360-100*sin(q),438,128*u+5,-.1*cos(t))
    else:
        extra(n,j,t,p,icons,color)

def fit(path,folder):
    dst=folder/'take.wav'
    original=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
    ratio=original/max(48.4,min(55.1,original))
    subprocess.run(['ffmpeg','-v','error','-i',str(path),'-af',f'atempo={ratio:.6f}','-ar','22050','-ac','1',str(dst)],check=True)
    return dst

def render(row,tracks,out):
    num,title,uz,tags,icons,*beats=row.split('|')
    n=int(num)
    icons=icons.replace('\ufe0f','')
    assert len(icons)==5,(num,icons)
    question='What if '+title+'?'
    beats[0]=question+' '+beats[0]
    voice=Narrator('en-us',168)
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        take=fit(tracks/(num+'.mp3'),folder)
        data,starts=voice.speak(' '.join(beats),take)
        lead=.64
        starts+=lead
        end=lead+len(data)/voice.hz
        frames=round((end+2.6)*FPS)
        assert 50<=frames/FPS<=59,frames
        print(num,frames/FPS,flush=True)
        audio=folder/'audio.wav'
        with wave.open(str(audio),'wb') as w:
            w.setparams((1,2,voice.hz,0,'NONE',''))
            w.writeframes(mix([(lead,'atlas',data)],voice.hz,frames,FPS))
        img=surface()
        context(img)
        words=' '.join(beats).split()
        groups=caps(words)
        cuts=[0]+[starts[sum(len(b.split()) for b in beats[:i])] for i in range(1,5)]+[end]
        accent=[MINT,GOLD,BLUE,'ffab89','bfb1ff'][n%5]
        with subprocess.Popen(['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr0','-s','720x1280','-r',str(FPS),'-i','pipe:0','-i',str(audio),'-c:v','libx264','-preset','veryfast','-crf','21','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-ar','44100','-movflags','+faststart',str(out/(num+'.mp4'))],stdin=subprocess.PIPE) as enc:
            last=-1
            for k in range(frames):
                now=k/FPS
                j=min(4,bisect_right(cuts,now)-1)
                t=now-cuts[j]
                p=min(1,t/(cuts[j+1]-cuts[j]))
                if last!=j:
                    bg=background(n,j,['493064','164863','6b3040','17565b','352e66'][(j+n)%5])
                    last=j
                context(img)
                a.pen.set_source_surface(bg)
                a.pen.paint()
                a.pen.set_line_cap(ca.LINE_CAP_ROUND)
                a.pen.set_line_join(ca.LINE_JOIN_ROUND)
                draw_scene(n,j,t,p,icons,accent)
                label(360,174,'WHAT IF' if j==0 else tags.split(',')[j].upper(),42,accent,590)
                if j==0:
                    parts=(title+'?').upper().split()
                    br=min(range(1,len(parts)),key=lambda i:abs(len(' '.join(parts[:i]))-len(' '.join(parts[i:]))))
                    for l,part in enumerate((parts[:br],parts[br:])):
                        label(360,239+58*l,' '.join(part),53,WHITE,610)
                else:
                    label(360,251,tags.split(',')[0].upper(),56,WHITE,600)
                for ii in range(5):
                    box(90+ii*109,329,100,5,WHITE,.2)
                    if ii<=j:box(90+ii*109,329,100*(p if j==ii else 1),5,accent)
                if now<end:
                    idx=max(0,bisect_right(starts,now)-1)
                    group=groups[idx]
                    x=360-(sum(v[2] for v in group)+14*(len(group)-1))/2
                    for ix,w,width in group:
                        label(x+width/2,1046,w,44,accent if ix==idx else WHITE,width)
                        x+=width+14
                else:
                    label(360,1017,'YOUR TURN',32,accent)
                    label(360,1084,questions[n-1],44,WHITE,632)
                if t<.16:box(0,0,720,1280,WHITE,.13*(1-t/.16))
                enc.stdin.write(img.get_data())
            enc.stdin.close()
            assert enc.wait()==0

def extra(n,j,t,p,icons,color):
    sym=icons[j]
    x=360+44*sin(t)
    if 22<=n<=28:
        if n==22:
            m=round([0,1,10,30,42][j]+[1,9,20,12,0][j]*min(1,p*1.53))
            for i in range(min(18,m+1)):
                box(186,821-i*13,348,11,BLUE if i%2 else WHITE)
            label(360,913,f'{m} FOLDS',44,GOLD)
        elif n==23:
            for r in range(8):
                for k in range(8):
                    xx,yy=202+k*39,552+39*r
                    box(xx,yy,39,39,'b8773f' if (r+k)%2 else 'ffe5a3')
                    if k+r*8<=p*64:
                        oval(xx+20,yy+19,7,13,INK,.85)
            label(360,927,'2 × 2 × 2 × …',40)
        elif n in (24,26,27):
            planet(360,673,158,t)
            u=t*.45
            if n==26:
                arc(360,673,160+54*p,0,tau,6,GOLD)
                arrow(360,674,158+54*p,0,MINT)
            else:
                for k in range(1 if n==24 else 8):
                    v=u if n==24 else k*pi/4
                    a.pen.save()
                    a.pen.translate(360,673)
                    a.pen.rotate(v)
                    actor(0,-159-(0 if n==24 else abs(sin(3*t))*48),.29,t,'walk' if n==24 else 'stand')
                    a.pen.restore()
        elif n==25:
            s=round([0,1000,1000000,1000000000,1000000000][j]+[1000,999000,999000000,0,0][j]*min(1,1.6*p))
            label(360,664,f'{s:,}',66,color)
            actor(344,911,.66,t,'tired')
        else:
            p=([0,0,10,50,100][j]+[0,10,40,50,0][j]*min(1,p*1.7))/100
            planet(360,1249,530,t)
            for k in range(12):
                box(344,444+k*34,11,18,WHITE,.5)
            sprite('🚗',359,805-328*p,125,pi/2)
            label(360,927,f'{int(100*p)} KM',47)
        sprite(sym,509 if n==28 else x,437,119,.1*sin(t))
    elif n==29:
        sun(361,632,81,t)
        u=t*.52+j
        arc(360,632,231,0,tau,4,BLUE,.6)
        x,y=360+231*cos(u),632+231*sin(u)
        planet(x,y,67,t)
        line([(x,y-91),(x,y+91)],4,WHITE)
        sprite(sym,360,399,107)
    elif n==30:
        sea(482,t,23)
        for i in range(4):
            sprite('🐟',711-(i*158+t*45)%756,664+i*56+12*sin(t*2+i),82)
        sprite(sym,360+120*cos(t*.57),553,129,.2*sin(t))
    elif n==31:
        sprite('☁',360,435,187)
        if j in (2,3):
            circle(360,565+p*152,102+73*p,BLUE,.83)
            oval(310,514+p*152,31,17,WHITE,.72)
        else:
            for i in range(54):
                x,y=(i*187)%720,461+(i*71+t*217)%427
                line([(x,y),(x-4,y+17)],3,BLUE)
        sprite(sym,484,792,105)
    elif n==32:
        actor(257,885,.81,t,'walk')
        for i in range(21):
            oval((106*i+t*45)%1000-120,463+17*i,161,64,WHITE,.16)
        sprite(sym,x,531,142)
    elif n==33:
        for k in range(7):
            arc(157,814,(k*61+76*t)%432+1,-pi/2,0,5,CORAL,.65)
        line([(89,800),(121,777),(152,847),(176,740),(222,842),(244,784),(375,805)],6,RED)
        arrow(161,741,332,-243,MINT)
        sprite(sym,522,483,152,.09*sin(13*t))
        actor(533,875,.55,t,'stand')
    elif n in (34,35):
        if n==34:glow(370,578,397,MINT,.94)
        for k in range(10):
            oval(15+79*k,461+28*sin(t+k),116,83,'4d6470' if n==34 else BLUE,.85 if n==34 else .78*(1-p))
        if n==34:
            for k in range(42):
                circle((k*111)%720,524+(94*k+t*262)%360,4,WHITE)
        else:
            for k in range(6):
                arrow(102+k*108,826,0,-112-148*p,GOLD)
        sprite(sym,x,640,146)
    else:
        later(n,j,t,p,icons,color)

def later(n,j,t,p,icons,color):
    icon=icons[j]
    x=360+44*sin(t*.86)
    if n in (36,41):
        box(0,539,720,311,'121825')
        if n==36:
            box(264,370,194,526,'121825')
            for k in range(4):
                x1=133+447*(k%2)
                y1=424 if k<2 else 865
                circle(x1,y1,32,INK)
                circle(x1,y1,23,MINT if j<4 or k%2==0 else RED)
            sprite('🚗',660-239*min(1,3*p),654,91)
            sprite('🚕',51+259*min(1,3*p),744,96,pi)
            sprite('🚙',369,433+132*min(1,4*p),94,-pi/2)
        else:
            for k in range(12):
                pos=(k%6*138-52*t)%828-57
                y=620+k//6*144
                sprite(['🚙','🚗','🚕'][k%3],pos,y,93)
                if abs(pos-700*p)<145:
                    glow(pos+38,y,45,RED,.95)
            arrow(222,829,245,0,GOLD)
        sprite(icon,360,432,107)
    elif n==37:
        p=([0,0,0,6000,8849][j]+[0,0,6000,2849,0][j]*min(1,p*1.25))/8849
        hills(t,757,['485e7a','263c5b','151932'])
        sprite('🏔',396,703,286)
        line([(205,402),(205,874)],6,WHITE)
        sprite('🛗',205,829-376*p,116)
        label(470,519,f'{round(8849*p):,} M',46,color)
        sprite(icon,439,410,81)
    elif n==38:
        sprite('🚲',354,757,265)
        for i in range(8):
            u=i*tau/8+t*4
            circle(354+46*cos(u),802+46*sin(u),6,GOLD)
        for k in range(7):
            sprite('💡',111+82*k,601,54+10*sin(k+t*4))
        label(360,905,['100 W','10 × 10 W','2,000 W','1 MW','100 W'][j],45,color)
        sprite(icon,x,447,114)
    elif n==39:
        for i in range(9):
            arc(168,803,1+(t*95+i*64)%580,-1.52,-.04,4,color,.6)
        for k in range(5):
            box(347,531+k*61,59,58,'5b6680',.94)
        sprite('📡',155,815,109)
        sprite('📱',544+41*cos(t),698,108)
        sprite(icon,x,434,114)
    elif n==40:
        for k in range(70):
            x1=165+k%10*40
            y1=541+k//10*39
            box(x1,y1,36,35,[RED,BLUE,MINT,GOLD][(k*7+int(t*4))%4],.32+.61*sin(k*.2+t)**2)
        label(360,905,['4K VIDEO','24 MB','720 MB/S','60+ TB','COMPRESSION'][j],44,GOLD)
        sprite(icon,x,437,106)
    elif n==42:
        planet(360,677,176,t)
        arc(360,677,207,0,tau,4,BLUE)
        u=t*tau/7
        sprite('🚄',360+207*cos(u),677+207*sin(u),120,u+pi/2)
        sprite(icon,360,415,96)
        label(360,938,'40,000 KM/H',42)
    elif n in (43,44):
        if n==43:
            station(360,681,t)
            for k in range(14):
                circle(360+191*cos(k+t*.46),643+162*sin(k+t*.5),4+k%4,GOLD)
            planet(360,1522,712,t)
        else:
            hills(t,714,['94afc4','506284','1d2848'])
            poly=[(109,885),(299,592),(391,701),(492,605),(689,893)]
            line(poly,18,WHITE)
            label(360,862,['SEA LEVEL','100°C','~70°C','COOKING TIME','PRESSURE'][j],43)
        sprite(icon,x,474+28*sin(t),165,.16*cos(t))
    elif n in (45,46):
        box(0,759,720,201,'462f36')
        for i in range(9):
            v=sin(i)*152
            line([(360,745),(360+v*.59,811),(360+v,905-26*sin(i*7))],6,'dfad70')
        h=max(.025,(j+p)/5) if n==45 else 1
        line([(360,759),(360,759-267*h)],17,MINT)
        for i in range(6):
            s=1 if i%2 else -1
            oval(360+s*64*h,750-44*(i+1)*h,72*h,24*h,'5acc83')
        if n==46 or j<3:
            sprite('💧',360,864-342*(t*.28%1),44)
        sprite(icon,505,460+26*sin(t),97)
        sun(138,465,46,t)
    elif n==47:
        planet(142,681,111,t)
        planet(585,556,75,t,True)
        v=1-abs(2*(t*.32%1)-1)
        line([(224,639),(511,564)],4,RED,.7)
        circle(224+287*v,639-75*v,10,WHITE)
        sprite(icon,344,445,115)
        label(360,872,'ROUND TRIP',42,GOLD)
    elif n==48:
        for k in range(67):
            h=8+abs(83*sin(t*4+k*(.62 if j==2 else .25))*(.48+.6*sin(k*.05+t)))
            box(62+9*k,684-h,6,2*h,color)
        sprite(icon,360,473,159,.07*sin(t*3))
        label(360,908,['HELLO','VIBRATION','FREQUENCY','AMPLITUDE','VOICEPRINT'][j],43)
    elif n==49:
        for i in range(5):
            sprite('☁',160+i*101+14*sin(t),537+33*sin(t+i),172)
        for k in range(27):
            circle(163+k*71%404,585+(k*55+t*102)%214,5,BLUE)
        sprite(icon,360,792,135)
        label(360,921,['HOW HEAVY?','1 KM³','0.5 G / M³','500,000 KG','RISING AIR'][j],41)
    else:
        box(89,370,542,524,'fff4d3')
        box(112,395,496,415,'472945')
        for k in range(14):
            circle(134+k*35,429+19*sin(k),7,GOLD,.65+.32*sin(t+k))
        for k in range(2+j//2):
            actor(196+k*103,789,.48+.14*(k%2),t+k,'stand')
        sprite(icon,x,542,135,.09*cos(t))
        label(360,867,['ONE WORD','CAMERA','FAMILY','WHO IS MISSING?','20 YEARS LATER'][j],32,INK)

def frontier(n,j,t,p,icons,color):
    phase=t*2
    w=sin(phase)
    k=icons[j]
    def ripple(x,y,r,c):
        for i in range(4):
            f=(i*.25+t*.55)%1
            arc(x,y,5+r*f,0,tau,4,c,.84*(1-f))
    def card(s):
        box(106,855,508,72,'0a1129',.92)
        label(360,903,s,36,color,476)
    def particles(x,y,r,c,count=22):
        for i in range(count):
            ang=i*2.4+t*.45
            d=r*(.6+i/count*.4)
            circle(x+d*cos(ang),y+d*sin(ang),3+i%5,c,.45+.35*sin(i+t))
    if n==51:
        sea(420,t,9)
        for i in range(26):
            circle(32+(131*i)%650,790-(43*i+34*t)%340,2+i%6,WHITE,.36)
        box(0,746,720,116,'b68e63')
        oval(398,750,173,34,'debc87')
        sprite('🐟',407,774,86,.09*w)
        ripple(408,752,190,MINT)
        sprite('🦈',380+170*cos(t*.59),580+31*w,220,.12*w)
        if j: sprite(k,139,674,78+7*w)
        card(['UNDER THE SAND','TINY VOLTAGES','JELLY FILLED CANALS','A LIVING DETECTOR','CLOSE RANGE'][j])
    elif n==52:
        if j in (1,2,3):
            # A small axolotl with branching gills and a developing limb.
            oval(360,644,83,118,'eb87a0')
            for side in [-1,1]:
                for h in [-1,0,1]:
                    x=360+side*135
                    line([(x,529+27*h),(x+side*73,529+83*h)],18,'ef638b')
                    for i in range(3):
                        xx=x+side*(32+i*15)
                        yy=529+(51+i*11)*h
                        line([(xx,yy),(xx+side*10,yy-17)],7,'ffadbc')
                for y in (634,722):
                    u=.12+.88*p if side==1 and y==634 else 1
                    x=360+side*(51+87*u)
                    line([(360+side*48,y),(x,y+37*u)],25,'ffafc3')
                    for d in (-1,0,1):
                        line([(x,y+37*u),(x+side*20*u,y+(42+16*d)*u)],9,'ffafc3')
            oval(360,525,151,94,'ffc0cf')
            for x in (289,431):
                circle(x,518,16,INK)
                circle(x-5,514,5,WHITE)
            arc(360,539,27,.4,pi-.4,6,INK)
            particles(491,669,53,MINT)
            if j>=2:sprite(k,151,706,96,.15*w)
        else:
            sprite(k,360,599+14*w,265)
            particles(360,599,216,MINT)
        card(['ONE MISSING DIGIT','AXOLOTL','NEW CELLS','POSITION SIGNALS','JUST THE TIP'][j])
    elif n==53:
        box(0,661,720,180,'764849')
        for i in range(4):
            line([(x,697+i*30+(11-i*2)*sin(x*.045-phase*3)) for x in range(0,730,5)],4,GOLD,.84-i*.15)
        sprite('🐘',533+19*w,569+6*w,192)
        actor(161,660,.78,t,'stand')
        for i in range(3):
            arc(499,621,40+((i*105+85*t)%315),pi*.97,pi*1.22,5,MINT,.6)
        sprite('🚚' if j==4 else k,620-520*p if j==4 else 308,565+13*w,138 if j==4 else 81)
        card(['A SILENT ROAD','LOW FREQUENCY','SOIL VIBRATIONS','SENSITIVE FEET','TRAFFIC NOISE'][j])
    elif n==54:
        box(50,740,620,26,'d4966c')
        for x in (100,580):box(x,766,32,85,'905151')
        f=(t*.39)%1
        if j in (0,3):
            sprite('✋',331,424+229*sin(pi*f)**2,180,-.5)
            jump=max(0,sin(pi*(f-.24)/.76))
            sprite('🪰',330+228*jump,684-230*jump,119,w*.23)
        elif j==4:
            sprite('🏓',150,640,144,w*.44)
            sprite('🏓',558,644,144,pi+w*.44)
            circle(360+175*sin(t*4),676-126*abs(cos(t*4)),22,WHITE)
        else:
            for i in range(9):circle(104+i*64,464,21,GOLD,.58+.37*sin(i+phase*2))
            sprite(k,360+61*w,610,184)
        card(['FAST ESCAPE','LIGHT PULSES','RAPID CHANGES','TAKEOFF','REACTION TIME'][j])
    elif n==55:
        oval(359,752,287,75,'3caade')
        for i in range(6):
            f=(i/6+.26*t)%1
            if j>2:f=1-f
            sprite('💧',176+i*74,773-f*175,41)
        sprite('🐸',361,561+14*w,218)
        if j: sprite(k,555,474+20*w,107)
        for i in range(4):
            x=166+i*127
            arrow(x,710 if j<3 else 636,0,-66 if j<3 else 66,MINT)
        card(['A DAMP TOWEL','WATER IN','ACROSS A MEMBRANE','DRY AIR','WATER OUT'][j])
    elif n==56:
        if j==4:
            line([(581,804),(581,441),(499,441)],16,INK)
            glow(499,476,265,GOLD,.85)
            sprite('💡',499,470,87)
        for i in range(9):
            x=102+(i*137)%515+33*cos(t+i)
            y=602+146*sin(1.36*i+t*.74)
            lum=(.5+.5*cos(phase*2+i))**3
            glow(x,y,87,MINT,lum)
            for side in (-1,1):oval(x+side*12,y-17,9,12+5*sin(t*27),WHITE,.62)
            oval(x,y-9,9,16,INK)
            circle(x,y,10,'e6ff67',.28+.72*lum)
        sprite(k,352+18*w,580,124,.12*w)
        card(['NO BATTERIES','LITTLE HEAT','LUCIFERIN','FLASH AND REPLY','CITY LIGHTS'][j])
    elif n==57:
        box(47,403,626,30,'ffd09c')
        if j in (0,4):
            a.pen.save()
            a.pen.translate(564-408*p,435)
            a.pen.rotate(pi)
            actor(0,0,1.02,t,'walk')
            a.pen.restore()
            sprite('🦎',144+434*p,784,126,w*.15)
        else:
            for i in range(11):
                x=113+i*49
                y=440+(max(0,1-i/10-p)*207 if j==3 else 7+3*w)
                line([(x,699),(x+12,y+46)],11,'80cfb2')
                for b in [-1,0,1]:
                    line([(x+12,y+51),(x+10+b*15,y)],5,MINT)
                    circle(x+10+b*15,y,6,GOLD)
            box(92,691,545,39,'80cfb2')
            sprite(k,360,785,84,.1*w)
        card(['NO GLUE','MILLIONS OF TIPS','TINY FORCES','PEEL TO RELEASE','HUMAN WEIGHT'][j])
    elif n==58:
        moon=j!=1
        if moon:
            planet(536,467,62,t)
            oval(360,901,643,137,'9296ae')
            for i in range(7):oval(92+i*84,815-32*sin(i*.53),20,6,'697696')
        else:
            hills(t,770,['407b87','316468','29534e'])
        f=(t%3)/2.3
        for i,x in enumerate((205,501)):
            fraction=min(1,f*(1 if moon else (.84 if not i else 2.4)))
            y=432+277*(fraction**2 if moon or i else fraction)
            sprite(['🪶','🔨'][i],x+(30*w if not moon and not i else 0),y,110,.13*w)
            if fraction>=1:oval(x,765,37,6,GOLD)
        if j==3:sprite('🚀',353,567,103)
        card(['PLACE YOUR BET','EARTH • AIR DRAG','SAME ACCELERATION','APOLLO 15 • 1971','A PERFECT TIE'][j])
    elif n==59:
        if j in (1,2,3):
            planet(360,628,179,t*3)
            for i in range(2):
                y=628-149*i
                r=183-i*85
                line([(360-r,y),(360+r,y)],4,WHITE,.74)
                sprite('✈',360+r*(1-2*(t*.26%1)),y-19,76,pi*1.25)
        else:
            sun(452,668+(max(0,p-.5)*222 if j==4 else 0),79,t)
            sea(693,t,7)
            sprite('✈',366+97*cos(t*.58),495+12*w,157,-2.32 if j==0 else .7)
        card(['FROZEN SUNSET','1,700 KM/H','SHORTER CIRCLES','840 KM/H • WEST','TURN EAST'][j])
    elif n==60:
        arc(360,588,210,0,tau,24,'7987ac')
        arc(360,588,196,0,tau,8,WHITE)
        planet(360,655,113,t)
        if j in (0,2,3):
            sprite('😢' if j==0 else '👁',341,574,202)
            x=406+(201*p if j==3 else 0)
            y=625+10*w-(97*p if j==3 else 0)
            circle(x,y,21+31*p,BLUE,.85)
            circle(x-9,y-13,7,WHITE)
        else:
            sprite(k,360+175*cos(t*.58),585+168*sin(t*.58),94,.2*t)
            sprite('💧',351+175*cos(t*.58-.64),585+161*sin(t*.58-.64),52)
        card(['NO TEAR TRACK','ORBITAL FREE FALL','WATER CLINGS','A FLOATING TEAR','GRAB A TOWEL'][j])
    elif n==61:
        if j==1:
            for i,x in enumerate((219,499)):
                box(x-75,483,150,205,WHITE,.15)
                box(x-70,498,140,184,[BLUE,GOLD][i],.68)
                label(x,755,['100%','69%'][i],45)
                sprite(['💧','🪐'][i],x,585,113,w*.11)
        else:
            y=540+37*w
            if j in (0,4):
                sprite('🛁',360,731,296)
                y=498+140*min(p*2,1)+12*w
            sprite('🪐',360,y,267+.8*j,.15*sin(t))
            if j==2:particles(360,578,205,GOLD,41)
            if j==3:
                for i in range(8):
                    angle=i*tau/8
                    arrow(360+210*cos(angle),569+210*sin(angle),-62*cos(angle),-62*sin(angle),BLUE)
            if j==4:sprite('🦆',513+21*w,719,86)
        card(['A GIANT TUB','EQUAL VOLUMES','H + HE','COMPRESSION','NO SOLID SHELL'][j])
    elif n==62:
        a.pen.save()
        a.pen.rectangle(0,350,720,503)
        a.pen.clip()
        hills(t,781,['435d81','283857','182146'])
        actor(284,822,.46,t,'stand')
        v=[1.54,.5,1,1.72,1.72][j]
        x=97+(t*.21%1)*535
        for i in range(10):
            r=(i*23+t*83)%230
            arc(x-r*v,555,r+1,0,tau,3,BLUE,.78*(1-r/276))
        if v>1:
            for d in (-1,1):
                line([(x,555),(x-340,555+d*340/math.sqrt(v*v-1))],5,GOLD,.83)
        sprite('✈',x-11,553,113,.78)
        if j==4 and x>440:sprite('💥',293,642,83+11*w)
        a.pen.restore()
        card(['A DELAYED BANG','BELOW MACH 1','MACH 1','SHOCK FRONT','BOOM • BOOM'][j])
    elif n==63:
        if j<3:
            box(69,403,582,404,'166057')
            for i in range(11):box(89+i*54,424,3,363,WHITE,.44)
            for y in (421,787):box(89,y,543,4,WHITE)
            sprite('🏀',145,601,99,w*.21)
            x=224+255*min(1,p*2)
            line([(194,604),(x,604)],3,GOLD)
            circle(x,604,6,BLUE)
            if j:
                line([(x,604),(470,521)],3,MINT)
                circle(470,509,92,INK)
                planet(470,509,43,t)
                if j==2:planet(470+71*cos(t),509+71*sin(t),11,0,True)
        else:
            sprite('🏀',114,595,76,w*.3)
            line([(160,595),(549,595)],3,WHITE,.6)
            sprite(k,574,595,99)
            sprite('🚶' if j==3 else '✈',183+p*321,549,68,0 if j==3 else .73)
        card(['A SMALLER SUN','EARTH • 26 M','MOON • 7 CM','NEPTUNE • 780 M','NEXT STAR • 7,000 KM'][j])
    elif n==64:
        if j in (0,3):
            sun(147 if j==0 else 335,480 if j==0 else 674,81,t)
            hills(t,691,['bf7563','7f4760','452855'])
            if j==0:
                line([(397,701),(193,745)],16,INK)
                line([(397,701),(397,530)],12,WHITE)
                sprite('⏱',547,476,95,.16*w)
            else:sprite('🏠',493,686,161)
        else:
            sun(66,593,78,t)
            planet(424,594,163,0)
            a.pen.move_to(424,431)
            a.pen.arc(424,594,163,-pi/2,pi/2)
            a.paint('090c20',.86)
            a.pen.fill()
            for i in range(6):arrow(145,503+36*i,94,0,GOLD)
            if j==2:sprite('❄',506,600,95,.33*t)
            if j==4:
                for i in range(10):
                    f=(i/10+t*.2)%1
                    circle(424+159*cos(f*tau),594+73*sin(f*tau),8,MINT)
        card(['A STILL SHADOW','ONE SPIN PER ORBIT','PERMANENT NIGHT','FOREVER AT DUSK','MOVING HEAT'][j])
    elif n==65:
        box(49,367,622,459,'36233f')
        for i in range(8):
            for m in range(6):box(54+i*77,372+m*75,74,72,'59395d')
        box(288,378,347,388,'d9a87c')
        box(300,391,323,361,'253960')
        line([(314,528),(422,407)],12,WHITE,.14)
        line([(335,550),(464,408)],5,WHITE,.18)
        actor(170,823,.89,t,'stand')
        if j<4:
            actor(478,738,.83,t,'stand')
            sprite('✋',545,541+25*w,62,.3*w)
        else:sprite('👧',464,606+7*w,151)
        if j==1:
            box(313,559,101,9,GOLD)
            sprite('🔑',359,526,56)
        elif j==2:
            sprite('🔑',417-139*p,553+226*p*p,87,t)
        elif j>=3:
            a.pen.save()
            a.pen.translate(267,680+11*w)
            a.pen.rotate(-.13)
            box(-82,-113,164,226,'fff4df')
            if j==3:
                box(-69,-101,138,164,'635577')
                sprite('👧',0,-12,112)
            else:
                for i,v in enumerate(['NOW','HIDE','THE KEY']):label(0,-39+i*46,v,29,INK,146)
            a.pen.restore()
        card(['OUT OF SYNC','THE MISSING SHELF','A BRASS KEY','DECADES AGO','YOUR HANDWRITING'][j])
questions=(ROOT/'questions.txt').read_text().splitlines()
if __name__=='__main__':
    num=sys.argv[1]
    row,=[line for path in ROOT.glob('[0-9]*.txt') for line in path.read_text().splitlines() if line.startswith(num+'|')]
    render(row,Path('/tmp/atlas/tracks'),Path('/tmp/atlas/out'))
