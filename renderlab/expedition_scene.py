"""Five animated dioramas driven by the original narration timecodes."""
from mathutils import Matrix
from math import tau,sqrt
episode=int((base/'episode').read_text())
order=json.loads((base/'times').read_text())[2]
teal=mat('Lagoon',(.019,.31,.35),.32)
red=mat('Vermilion',(.94,.071,.025),.21)
black=mat('Occultation',(.0001,.0002,.0005))
leaf=mat('Canopy',(.08,.52,.13),.1)
brass=mat('Honey',(.99,.47,.063),.31,.15)
peach=mat('Cloud',(.89,.48,.24),0,.19)
for m in (black,):
    m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=0
def terrain(name,lo,hi,scale):
    m=mat(name,lo,.08,.13)
    n=m.node_tree.nodes;L=m.node_tree.links
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=6
    ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
    for e,k,rgb in zip(r.elements,(.39,.61),(lo,hi)):
        e.position=k;e.color=(*rgb,1)
    if name=='Ocean planet':r.elements[0].position=.51;r.elements[1].position=.524
    p=n.get('Principled BSDF')
    L.new(tex.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs[0],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.08
    L.new(tex.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs[0],p.inputs['Normal'])
    return m
terra=terrain('Ocean planet',(.008,.07,.36),(.18,.59,.27),3.7)
venus=terrain('Sulfur',(.54,.13,.024),(1,.8,.4),5)
dust=terrain('Basalt',(.07,.054,.043),(.59,.43,.29),10)
shapes={}
for name in ('orb','box','ring','rod','gem','puck'):
    if name=='orb':b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24)
    if name=='box':b.ops.mesh.primitive_cube_add(size=2)
    if name=='ring':b.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=10,minor_radius=.042)
    if name in ('rod','puck'):b.ops.mesh.primitive_cylinder_add(vertices=64)
    if name=='gem':b.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
    o=b.context.object
    if name in ('puck','box'):
        bevel=o.modifiers.new('Chamfer','BEVEL');bevel.width=.081;bevel.segments=3
        b.ops.object.modifier_apply(modifier=bevel.name)
    if name in ('orb','ring'):b.ops.object.shade_smooth()
    o.data.materials.append(snow);shapes[name]=o.data;b.data.objects.remove(o,do_unlink=True)
pool={};count={}
# Linked meshes share the original Cycles geometry. Only dirty changed transforms.
fast=False
transforms={}
skipped=0
identity=Matrix.Identity(4)
def tr(x=0,y=0,z=0,k=1,a=0,beta=0,roll=0):
    return Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(beta,4,'Z')@Matrix.Rotation(roll,4,'X')@Matrix.Scale(k,4)
def put(shape,m,x,y,z,w,d=None,h=None,rot=None):
    key=(shape,m);j=count.get(key,0);count[key]=j+1
    arr=pool.setdefault(key,[])
    if j==len(arr):
        ob=b.data.objects.new(m.name,shapes[shape]);s.collection.objects.link(ob)
        ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=m;arr.append(ob)
    global skipped
    ob=arr[j]
    if not fast or ob.hide_render:ob.hide_render=False
    matrix=A@Matrix.Translation((x,y,z))@(rot if rot is not None else identity)@Matrix.Diagonal((w,d or w,h or w,1))
    if fast:
        # Blender Matrix.__eq__ is approximate. Keep all subpixel motion.
        key=tuple(v for row in matrix for v in row)
        if transforms.get(ob)==key:
            skipped+=1
            return
        transforms[ob]=key
    ob.matrix_world=matrix
def ball(*a):put('orb',*a)
def box(*a):put('box',*a)
def ring(m,x,y,z,r,tilt=pi/2):put('ring',m,x,y,z,r,r,r,tr(roll=tilt))
def beam(m,f,g,r):
    v=Vector(g)-Vector(f)
    if v.length>.0001:put('rod',m,*((Vector(f)+Vector(g))*.5),r,r,v.length*.5,v.to_track_quat('Z','Y').to_matrix().to_4x4())
def light(x,y,z,e,col,size):
    b.ops.object.light_add(type='AREA',location=(x,y,z))
    l=b.context.object;l.data.energy=e;l.data.color=col;l.data.size=size;l.rotation_euler=Vector((-x,-y,-z)).to_track_quat('-Z','Y').to_euler()
light(-5,-5,8,1150,(1,.81,.65),6)
light(4,3,5,1600,(.29,.75,1),4)
light(5,-6,1,460,(.53,.69,1),5)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=46
s.world.color=[None,(.29,.096,.039),(.004,.01,.034),(.006,.012,.034),(.002,.056,.089),(.006,.011,.033)][episode]
def field():
    vs=[];fs=[]
    for _ in range(1150):
        x,y,z=rng.uniform(-38,38),rng.uniform(14,32),rng.uniform(-23,24);r=rng.uniform(.007,.039)
        j=len(vs);vs.extend([(x-r,y,z-r),(x+r,y,z-r),(x,y,z+r)]);fs.append((j,j+1,j+2))
    mesh=b.data.meshes.new('Sky');mesh.from_pydata(vs,[],fs);mesh.materials.append(white)
    s.collection.objects.link(b.data.objects.new('Sky',mesh))
if episode!=1:field()
def scout(x,y,z,k,a=0):
    global A
    old=A;A=A@tr(x,y,z,k,a)
    ball(snow,0,0,.34,.69,.52,.59);ball(navy,0,-.29,.35,.61,.31,.43)
    box(teal,0,0,-.43,.42,.29,.34);box(gold,0,-.3,-.44,.28,.06,.13)
    for j in [-1,1]:
        ball(mint,j*.23,-.59,.38,.053,.03,.115)
        ball(gold,.66*j,0,.34,.11,.24,.23)
        ball(snow,.55*j,0,-.43+.13*sin(3*t+j),.14,.17,.29)
        ball(navy,.24*j,-.04,-.86,.17,.24,.18)
    A=old
def craft(x,y,z,k,plane=False,a=0):
    global A
    old=A;A=A@tr(x,y,z,k,a,.22,.28*sin(.73*t))
    ball(snow,0,0,0,2.62,.31,.32);ball(navy,1.25,0,.16,.55,.3,.2)
    for side in [-1,1]:
        box(snow,-.47,side*.97,0,.68,1.05,.052,tr(beta=.55*side))
        ball(navy,-1.19,.79*side,-.21,.86,.23,.22)
        ball(fire,-2.04,.79*side,-.21,.17+.1*sin(17*t),.16,.15)
        ball(red,-1.18,1.84*side,0,.21,.099,.083)
    box(red,-1.98,0,.44,.34,.056,.58,tr(a=-.49))
    for j in range(10):ball(mint if not plane else navy,-1.34+.206*j,-.298,.051,.061)
    if not plane:
        for j in range(3):put('puck',gold,-1.33+.17*j,0,0,.35,.35,.048,tr(a=pi/2))
    A=old
def clouds():
    for j in range(47):
        ball(peach,(j*7.212-t*.25)%26-13,2+j%5*1.72,-2.82+sin(j*14)*.78,3.3,1.93,.91+.26*cos(j))
def city(x,y,z,k,a=0):
    global A
    old=A;A=A@tr(x,y,z,k,a,t*.12)
    ball(brass,0,0,1.2,2.85,1.51,.91)
    for j in range(11):
        u=j*pi/11
        ball(snow,2.21*cos(u),0,1.22,.067,1.54*sqrt(1-(.78*cos(u))**2),.94*sqrt(1-(.78*cos(u))**2))
    for j in [-1,1]:
        beam(gold,(1.89*j,0,.82),(1.34*j,0,-.83),.047)
    put('puck',navy,0,0,-.99,2,1.53,.19);ring(mint,0,0,-.96,1.64,0)
    for j in range(18):
        u=j*tau/18;h=.28+.17*cos(j*9)
        box(snow,1.34*cos(u),.93*sin(u),h-.8,.155,.158,h)
        ball(mint,1.34*cos(u),.93*sin(u),2*h-.8,.076)
    ball(teal,0,0,-1.15,1.32,1,.55);A=old
def air(i,p):
    global A
    clouds();ball(fire,-6,13,3,1.42)
    if i in (0,15,23,24,25,26,27):
        city(-3,6,.5,.75);scout(2,0,.02,1.16,.19*sin(t))
        A=tr(-.8,0,0,1,.16*(i in (0,15,27)))
        box(navy,0,0,-1.35,3.85,1.45,.17)
        if i>=24:
            x=.52*sin(t)*(i>=26);z=1.35-2.23*min(1,(p*2)**2) if i<26 else -.8
            ball(gold,x,0,z,.34)
            if i>=26:beam(snow,(x,0,z),(0,0,1.6),.016);box(teal,0,.23,0,.04,.02,1.65)
        elif i==23:
            A=A@tr(a=.15,roll=1.13);box(snow,0,0,0,1.54,.99,.035);ball(venus,-.81,0,.055,.57,.57,.032)
            for j in range(4):box(gold,.56,.52-.32*j,.06,.54,.035,.014)
        else:
            x=-1.35+2.5*p;put('puck',snow,x,0,-.49,.64,.64,.69);ring(gold,x,0,.185,.63,0)
            put('rod',dust,x,0,.197,.59,.59,.012);ring(snow,x+.59,0,-.52,.42)
    elif i in (2,3,5,6):
        ball(venus,2.6,6,-1.6,5.23,5.23,5.23,tr(beta=t*.11));craft(-3+4*p,-.3,1-.98*p,.69)
    elif 8<=i<=12:
        for j in (-1,1):
            z=.5+j*(p-.33)*1.64
            ball(teal if j==1 else brass,1.71*j,0,z,1.13,1.13,1.32)
            beam(snow,(1.71*j,0,z-1),(1.71*j,0,z-2),.028)
            box(navy,1.71*j,0,z-2,.31,.29,.29)
        scout(0,-.8,-1,.58)
    elif i in (13,14,16,17,18,19):
        for j in range(7):
            for l in range(4):
                x=(j-3)*.94+(l%2)*.47
                put('rod',red if (j,l)==(2,2) else teal,x,.8,(l-1.5)*.97,.49,.49,.25,tr(roll=pi/2))
                ball(fire if (j,l)==(2,2) else mint,x,.5,(l-1.5)*.97,.088)
        scout(2-p,-1,.3*sin(t),.89,.2)
        if i>=18:box(gold,-2+3*p,-.32,-1.44,.84,.35,.37)
    else:
        city(.35,.2,.25+.42*cos(p*pi),1.05,.17*sin(t*.8))
        if i in (20,21,7):scout(-3+1.7*p,-1,-.32,.76,.3)
        if i==21:ball(snow,-2.35,0,.7,.1+p,.1+p,.1+p)
        if i in (4,22):city(-5,5,1,.49);city(4,6,-.8,.59)
def shadow(i,p):
    global A
    if i in (0,1,2,12,19,20,23):
        ball(fire,4,12,2.89,1.51);ball(black,4.4+(.4 if i!=23 else 2*p),10,2.74,1.48)
        for j in range(58):
            put('gem',dust if j%2 else sand,(j*4.76-4*t)%28-14,j%9,-4.2,3.4,3,1.2+.99*sin(j))
        if i in (1,2):ball(black,9*p-4,2,-2.66,3,3,.13)
        else:
            craft(-1.42+2.8*p,0,.32*sin(t),1.18,True)
            if i==20:put('puck',navy,.5,0,.53,.29,.29,.62,tr(a=-.47))
    elif i in (3,4,5,6,17,18,21,22):
        ball(fire,0,0,0,1.84)
        dx={3:3.47*(1-p),4:3*p,5:2.65*(1-p),6:.46*(1-p),17:.34*(1-p),22:-.78*p}.get(i,0)
        ball(black,dx,-3,0,1.26 if i==6 else 1.47)
        if i>=17:
            for j in range(42):
                a=j*tau/42+t*.014;r=2.35+.14*sin(12*j+t*.6)
                ball(fire if j%3 else white,r*sin(a),1,r*cos(a),.049,.08,.19+.17*cos(31*j),tr(a=a))
    elif i in (7,8,9,10):
        ball(fire,-3.88,1,0,1.07);ball(dust,-.7,0,.3*sin(t),.49+.11*cos(t))
        ball(terra,2.72,0,0,1.63,1.63,1.63,tr(beta=t*.26))
        for j in [-1,1]:beam(fire,(-4,0,1.3*j),(1.5,0,.08*j+.37*sin(t)),.016)
    elif i in (11,16):
        box(navy,0,0,-1.57,4.7,4,.12)
        for j in range(9):
            x=j%3*1.9-1.9;y=j//3*1.92-1.91
            put('puck',fire,x,y,-1.42,.82,.82,.025);put('puck',navy,x+.67-.56*p,y,-1.36,.78,.78,.027)
            beam(gold,(-1,0,2),(x,y,-1.44),.018)
    else:
        x=(p-.5)*3;put('puck',teal,x,.6,0,2.25,2.25,.2,tr(roll=pi/2))
        for z in [0,1.58]:beam(mint,(-4,0,z),(4,0,z),.021)
        craft(.84*x,-.43,(1-p)*1.58 if i>=24 else 0,.62,True)
def pose(f):
    global A,t,u
    A=tr();count.clear();t=f/24;j=max(0,min(len(order)-1,bisect.bisect(T,t)-1))
    u=t-T[j];i=order[j];p=max(0,(t-T[j])/(T[j+1]-T[j]))
    angle=(p-.5)*(.34 if j%2 else -.4)
    if episode==2 and i in (3,4,5,6,17,18,21,22):angle=0
    high=episode==2 and i in (11,16)
    cam.location=(12*sin(angle),-12.6+1.24*p if not high else -6,9 if high else .25 if episode==2 else 1.72+.83*sin(p*pi+j))
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    [None,air,shadow,flight,sea,station][episode](i,p)
    for k,lst in pool.items():
        for ob in lst[count.get(k,0):]:
            if not fast or not ob.hide_render:ob.hide_render=True
def clock(x,z,k,speed,m):
    global A
    old=A;A=A@tr(x,0,z,k)
    put('puck',navy,0,0,0,1,1,.19,tr(roll=pi/2))
    ring(m,0,-.21,0,1)
    for j in range(12):
        a=j*pi/6;box(snow,.87*sin(a),-.21,.87*cos(a),.026,.02,.077,tr(a=a))
    for h,r in [(speed,.74),(speed/12,.43)]:beam(m,(0,-.25,0),(r*sin(u*h),-.25,r*cos(u*h)),.039)
    ball(gold,0,-.27,0,.083);A=old
def flight(i,p):
    global A
    if i in (0,6,19,22,23):
        for j in [-1,1]:
            scout(2*j,.24,.69+.15*sin(t*2+j),1.04,j*.14)
            x=j*1.84
            for l,m in enumerate([gold,peach,red,snow]):put('puck',m,x,-.38,-1.49+l*.15,1.04,1.04,.093)
            for a in range(8 if i>=22 and j==-1 else 1):
                X=x+.18*a-.63 if i>=22 and j==-1 else x
                put('rod',teal,X,-.38,-.71,.054,.054,.29)
                ball(fire,X,-.38,-.32,.058,.055,.11+.035*sin(t*17+a))
        if i==6:ball(mint,3*p-1.5,-1,.62,.11)
    elif i in (1,4,5,12):
        clock(-2,0,1.51,4.3,fire);clock(2,0,1.51,4.3/7.09,mint)
        if i==1:craft(-2+4*p,-1,-1.66,.4)
    elif i in (24,25,21):
        for a,h in [((-2,0,-2),(-2,0,2)),((-2,0,2),(2,0,0)),((2,0,0),(-2,0,-2))]:
            beam(fire if a[0]==h[0] else mint,a,h,.028)
        ball(terra,-2,0,4*p-2,.34);craft(2-8*abs(.5-p),0,4*p-2,.27,False,-.46 if p<.5 else -2.68)
    elif 8<=i<=11:
        n=1 if i<10 else 5
        for j in [-1,1]:box(teal,0,0,1.52*j,3.65,1.22,.11);box(snow,0,-1.22,1.52*j,3.63,.04,.08)
        for j in range(n):
            x=-3+6*j/n if n>1 else 0;y=x+6/n if n>1 else x
            z=(-1)**j*1.4
            beam(mint,(x,0,z),(y,0,-z),.018)
        ball(fire,6*p-3 if n>1 else 0,0,(abs(2*((p*(n if n>1 else 5)/2)%1)-1)*2-1)*1.4,.13)
        if i in (9,11):clock(-3,0,.64,4,fire)
    elif i==13:
        scout(1.6,0,0,1.46,.15*sin(t))
        clock(-1.66,0,1.42,2,mint)
        put('puck',snow,.9,-1,-.65,.45,.45,.49);ring(gold,.49,-1,-.6,.27)
    else:
        ball(terra,-4.35,2,0,1.76,1.76,1.76,tr(beta=t*.16));ball(red,4.08,1,0,.72);ring(fire,4.08,1,0,.75)
        rev=i in (18,20);x=(1-2*rev)*(p-.5)*4.5
        craft(x,-.3,.36*sin(t),.62,False,pi*rev)
        if i in (16,17,18,7,15):
            for j in range(8):
                X=-3.1+6.9*p-j*(.51 if rev else 2.67)
                if -3.1<X<2.98:box(mint,X,-1,.72,.18,.04,.14)
        else:
            for j in range(30):
                X=(t*5+j*7.3)%14-7;beam(rock,(X,3,2.61*sin(j)),(X-.8,3,2.61*sin(j)),.008)
def sonar(x,y,z,r):
    for j in range(3):
        k=((t*.23+j/3)%1)*r+.051
        ring(mint,x,y,z,k)
def vessel(x,y,z,k):
    global A
    old=A;A=A@tr(x,y,z,k,0,-.23)
    ball(brass,0,0,0,1.66,.76,.72);box(teal,-.1,0,.69,.42,.31,.33)
    beam(snow,(0,0,1),(0,0,1.38),.036);ball(fire,0,0,1.4,.096)
    for j in [-1,0,1]:
        ball(navy,.78*j,-.67,.09,.281,.142,.28);ring(mint,.78*j,-.78,.09,.237)
    for j in [-1,1]:
        beam(navy,(-1,.44*j,-.67),(1,.44*j,-.67),.078)
        beam(gold,(.55,.44*j,-.67),(.55,0,0),.095)
    ball(white,1.58,0,.1,.19);ring(teal,-1.61,0,0,.37,0)
    for j in range(3):
        a=t*2+j*tau/3;beam(snow,(-1.84,0,0),(-1.84,.47*sin(a),.47*cos(a)),.051)
    A=old
def sea(i,p):
    global A
    if i in (11,12,14,15,16,17,22):
        for j,(x,z,r) in enumerate([(-1,0,1.95),(1,0,1.95),(0,2.15,.48)]):
            if j>int(i>=15)+int(i in (16,17,22)):continue
            ring([mint,fire,white][j],x,0,z,r*(.76+.24*p))
            ball(brass,x,0,z,.16)
            beam(teal,(x,0,z),(x+r*sin(t),0,z+r*cos(t)),.021)
        if i==12:ring(snow,-1,0,0,1.95,t)
        if i>=15:ball(fire,0,0,1.68,.18)
        if i in (15,16):ball(fire,0,0,-1.68,.18)
        if i>=17:vessel(2.83*(1-p),-.31,1.61,.34)
    elif i in (4,5,6,19,21,24):
        if i==24:clock(-2.13,0,1.41,3,fire);clock(2.13,0,1.41,3.02,mint);return
        for j in range(64):
            a=j-23-7*sin(t*.9)
            r=.12+abs(cos(j*4+t*3))*(1.01*pow(2,-a*a/18)+1.87*pow(2,-(a-19)**2/26))
            box(mint if a<10 else fire,(j-32)*.122,0,0,.041,.22,r)
        box(snow,7.5*(p-.5),-.35,0,.017,.02,2)
    else:
        for j in range(45):put('gem',teal if j%3 else dust,((j*7.823)%16)-8,j%5-1,-2.62+.23*sin(6*j),1.32,1.64,.54+.26*cos(j))
        for j in range(22):ball(rock,4.34*cos(j*68),1+j%3,(j*1.67+t*.48)%6-3,.036)
        if i in (1,2,18,23):
            vessel(-.3 if i!=18 else -6+3*p,0,-.64,1.44)
            if i==18:scout(2-2*p,-1,0,.83,.14)
            if i in (2,23):sonar(-.27,.21,1.32,2)
            return
        for x in ([-2.54,2.14] if i==25 else [-2.54]):
            z=1.48+.11*sin(2*t)
            ball(red,x,0,z,1.29,.36,.29);box(snow,x,0,z+.34,.576,.26,.23)
            box(navy,x,0,z+.39,.43,.27,.085);beam(snow,(x,0,z),(x,0,.55),.019);ball(mint,x,0,.53,.11)
        if i==25:sonar(-2.54,0,.55,4.5);return
        vessel(1.77,0,-1.31,.8)
        if i in (0,3,7):sonar(1.73,.35,-.2,4.51)
        else:
            beam(mint,(-2.54,0,.53),(1.74,0,-.21),.019)
            ball(white,1.74-p*4.28,0,-.21+.74*p,.13)
            if i==13:beam(fire,(1.74,0,.53),(1.74,0,-.21),.023);beam(fire,(-2.54,0,.53),(1.74,0,.53),.023)
            if i==20:beam(fire,(1.74,0,-.21),(-.34,0,1.6),.018);beam(fire,(-.34,0,1.6),(-2.54,0,.53),.018)
def station(i,p):
    global A
    if i in (0,1,8,9,13,16,17,22,23):
        for side in [-1,1]:
            box(teal,0,0,2.34*side,5.4,3,.19);box(mint,0,-2.9,2.15*side,5,.028,.034)
            for j in range(8):
                x=(j-3.5)*1.25;h=.58+.34*cos(j*2)
                box(rock,x,2.5,(2.14-h)*side,.45,.38,h)
                for a in range(3):box(fire,x,2.09,side*(2-h*.47*a),.35,.034,.041)
                if abs(x)>3:
                    beam(gold,(x,0,2.18*side),(x,0,1.48*side),.064)
                    put('gem',leaf,x,0,1.19*side,.43,.43,.56)
        if i in (1,22,23):
            scout(-.51,0,-.96,1.1,.21*sin(t))
            A=tr(3.2-6.4*p,0,1.74,.8,pi)
            for j in [-1,1]:
                ring(navy,j*.68,0,0,.5);ring(snow,j*.68,0,0,.43)
                for a in range(6):beam(teal,(j*.68,0,0),(j*.68+.47*sin(a*pi/3+u*2),0,.47*cos(a*pi/3+u*2)),.019)
                beam(red,(j*.68,0,0),(0,0,.43),.06)
            scout(0,0,1.06,.61,-.16);return
        scout(1.39,0,-1.11+(1.58*abs(sin(2*pi*p)) if i==13 else .045*sin(t)),.95)
        if i==0:
            A=tr(-1,0,.32-2.29*min(1,(p*2)**2),1,.75*max(0,1-2*p))
            box(mint,0,0,0,1,.11,.07)
            for j in range(8):box(snow,.55+.053*j,0,.17,.024,.083,.11)
        elif i!=13:
            ball(brass,-1.98+(p*2 if i>=16 else p*.64),-.24,.42-2.14*min(1,(p*2)**2) if i<16 else .39*sin(t*.64),.43)
        return
    A=tr(.34,0,0,1,.099*t if i not in (10,21) else 0,.23+.22*cos(p*pi))
    for r,m in [(2.02,navy),(2.18,snow),(2.34,navy),(2.48,gold)]:ring(m,0,0,0,r)
    for j in range(36):
        a=j*tau/36
        x=sin(a);z=cos(a)
        box(teal,2.24*x,0,2.24*z,.16,.32,.218,tr(a=a))
        box(mint,2.24*x,-.33,2.24*z,.112,.02,.068,tr(a=a))
        if j%6==0:beam(snow,(0,0,0),(2*x,0,2*z),.064)
        elif j%3==0:put('gem',leaf,x*1.85,0,z*1.85,.14,.19,.21,tr(a=a))
        else:box(snow,x*1.87,0,z*1.87,.094,.19,.15,tr(a=a))
    put('puck',navy,0,0,0,.59,.59,.51,tr(roll=pi/2));ring(fire,0,-.53,0,.42)
    if i in (11,12,14,15,24,25,3):
        h={11:1-.2*p,12:.5,14:.5-.2*p,15:.3,24:.3-.12*p,25:.18-.16*p}.get(i,1-.9*p)
        box(red,0,-.35,-2*h,.21,.23,.24);box(fire,0,-.59,-2*h,.12,.02,.12)
    if i in (6,7,10,20,21):
        x=4*p if i in (10,21) else 0
        ball(red,x,-.54,1.88,.148);beam(mint,(0,-.55,1.88),(x,-.55,1.88 if x else 0),.027)
    A=tr()
    if i in (18,19):craft(-3.74+3*p,-1.34,0,.55)
