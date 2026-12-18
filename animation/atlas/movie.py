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
    elif 15<=num<=21 or 29<=num<=35:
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

questions=(ROOT/'questions.txt').read_text().splitlines()
if __name__=='__main__':
    num=sys.argv[1]
    row=(ROOT/f'{5+(int(num)-1)//7}.txt').read_text().splitlines()[(int(num)-1)%7]
    render(row,Path('/tmp/atlas/tracks'),Path('/tmp/atlas/out'))
