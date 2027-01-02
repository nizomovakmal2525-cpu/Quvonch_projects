"""Saturn expedition. 36 narration cues drive a single persistent Cycles scene."""
import bpy as b
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
import sys,random,json,bisect,time
base=Path(sys.argv[sys.argv.index('--')+1])
proof='--proof' in sys.argv
clip='--clip' in sys.argv
test=proof or clip
T=json.loads((base/'times').read_text())[0]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x,s.render.resolution_y=(512,288) if proof else (1280,720) if clip else (1920,1080)
s.render.fps=24
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.use_persistent_data=True
s.cycles.samples=3 if proof else 5 if clip else 12
s.cycles.max_bounces=2
s.cycles.use_denoising=not test
s.cycles.use_adaptive_sampling=False
if hasattr(s.cycles,'use_auto_tile'):s.cycles.use_auto_tile=False
if not test and '--eevee' not in sys.argv:
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX' and 'RTX 3050' in d.name
    chosen=[d.name for d in prefs.devices if d.use]
    if not chosen:raise RuntimeError('RTX 3050 OptiX unavailable')
    print('ULTRA RTX OPTIX',chosen,flush=True)
    s.cycles.device='GPU'
    if hasattr(s.cycles,'denoising_use_gpu'):
        s.cycles.denoising_use_gpu=True
    print('GPU denoise requested:',getattr(s.cycles,'denoising_use_gpu',False),flush=True)
s.world=b.data.worlds.new('Midnight')
s.world.color=(.004,.009,.027)
s.view_settings.view_transform='AgX'
rng=random.Random(45)
def mat(name,rgb,metal=0,shine=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=.31
    if shine:
        p.inputs['Emission Color'].default_value=(*rgb,1)
        p.inputs['Emission Strength'].default_value=shine
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
snow=mat('Porcelain',(.76,.87,1),.28)
navy=mat('Glass',(.009,.028,.068),.73)
gold=mat('Gold',(.86,.32,.055),.68)
mint=mat('Telemetry',(.01,.88,.7),0,3)
fire=mat('Solar rim',(1,.43,.08),0,6)
white=mat('Stars',(.72,.86,1),0,4)
blue=mat('Blue marble',(.013,.21,.75),.18,.28)
rock=mat('Frost',(.42,.66,.9),.16,.1)
sand=mat('Sand',(.72,.53,.34),.17)
def group(name):
    o=b.data.objects.new(name,None)
    s.collection.objects.link(o)
    return o
def obj(parent,m,xyz,d,kind='ball'):
    if kind=='ball':b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28)
    elif kind=='ice':b.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
    else:b.ops.mesh.primitive_cube_add(size=2)
    o=b.context.object
    o.parent=parent
    o.location=xyz
    o.scale=d
    o.data.materials.append(m)
    if kind=='ball':
        for f in o.data.polygons:f.use_smooth=True
    return o
def copy(o,parent):
    a=o.copy()
    s.collection.objects.link(a)
    a.parent=parent
    return a
def mesh(root,name,V,F,m):
    data=b.data.meshes.new(name)
    data.from_pydata(V,[],F)
    a=b.data.objects.new(name,data)
    s.collection.objects.link(a)
    a.parent=root
    a.data.materials.append(m)
    return a
def band(parent,m,r,w,z=0):
    V=[];F=[]
    for k in range(256):
        angle=k*pi/128
        for R in [r,r+w]:V.append((R*cos(angle),R*sin(angle),z))
        j=k*2;F.append((j,j+1,(j+3)%512,(j+2)%512))
    return mesh(parent,'Orbit',V,F,m)
for loc,power,col in [((-6,-5,8),3.7,(1,.80,.57)),((5,4,4),4,(.35,.59,1)),((2,-5,-3),.64,(.33,.58,1))]:
    b.ops.object.light_add(type='SUN',location=loc)
    a=b.context.object;a.data.energy=power;a.data.color=col;a.data.angle=.12
    a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.lens=40
cam.data.clip_end=200
V=[];F=[]
for j in range(3800):
    x,y,z=rng.uniform(-62,62),rng.uniform(37,61),rng.uniform(-40,40)
    r=rng.uniform(.009,.054)
    V.extend([(x-r,y,z),(x,y,z+r),(x+r,y,z),(x,y,z-r)])
    F.append(tuple(range(j*4,j*4+4)))
mesh(None,'Distant stars',V,F,white)
sat=group('Saturn')
globe=obj(sat,sand,(0,0,0),(2,2,1.81))
for i in range(15):
    globe.data.materials.append(mat('Clouds',(.85-.13*cos(i*5),.52+.14*sin(i*4),.25+.09*sin(i*4)),.02,.08))
for f in globe.data.polygons:f.material_index=1+int(abs(f.center.z)*14)
for k in range(142):
    r=2.38+k*.016
    if 3.83<r<4 or 4.24<r<4.27:continue
    v=rng.uniform(.38,1)*(.45 if r<2.96 else 1)
    band(sat,mat('Ice belt',(v,.84*v,.69*v),.07,.27),r,.0162 if k%8 else .009)
bot=group('Scout')
obj(bot,snow,(0,0,0),(.79,.67,.73))
obj(bot,navy,(0,-.335,.04),(.718,.47,.575))
for sign in [-1,1]:
    obj(bot,mint,(sign*.215,-.783,.065),(.049,.035,.14))
    obj(bot,gold,(sign*.73,0,.03),(.155,.34,.36))
    obj(bot,navy,(sign*.6,.16,-.45),(.26,.46,.23))
    obj(bot,mint,(sign*.6,.45,-.45),(.16,.43,.135))
    obj(bot,snow,(sign*.82,.12,-.3),(.24,.25,.1),'box')
obj(bot,gold,(-.31,0,.77),(.022,.022,.27))
obj(bot,fire,(-.31,0,1.04),(.063,)*3)
grain=obj(None,rock,(0,0,0),(.1,)*3,'ice')
earth=group('Earth')
obj(earth,blue,(0,0,0),(1,)*3)
land=mat('Continents',(.1,.64,.4))
for k in range(18):
    x=.38*cos(k*2.4)+.24*sin(k*.8);z=.57*sin(k*2.5)
    obj(earth,land,(x,-(1-x*x-z*z)**.5,z),(.23,.084,.17),'ice')
pan=group('Pan')
obj(pan,sand,(0,0,0),(1.5,1.31,1.16),'ice')
obj(pan,sand,(0,0,0),(1.84,1.67,.26),'ice')
probe=group('Cassini')
obj(probe,gold,(0,0,0),(.52,.58,.66),'box')
obj(probe,snow,(0,0,.84),(1.15,1.15,.21))
obj(probe,navy,(0,0,1.15),(.05,.05,.31))
for k in [-1,1]:
    obj(probe,navy,(k*.93,0,-.18),(.49,.28,.11),'box')
    obj(probe,gold,(k*1.41,0,-.18),(.21,.33,.27),'box')
halo=group('Eclipse')
obj(halo,mat('Shadow',(.001,.002,.005)),(0,0,0),(2,)*3)
rim=band(halo,fire,2,.018);rim.rotation_euler.x=pi/2
for i in range(11):band(halo,sand,2.4+.22*i,.02)
trains=[]
for n in [0,1]:
    g=group('Express');trains.append(g)
    for j in range(-4,5):
        obj(g,snow,(j*2.62,0,0),(1.28,.54,.5),'box')
        for k in range(-2,3):obj(g,navy,(j*2.62+k*.48,-.54,.1),(.19,.02,.21),'box')
        obj(g,mint if n==0 else fire,(j*2.62,-.54,-.28),(1.27,.025,.035),'box')
        for k in [-1,1]:obj(g,navy,(j*2.62+k*.85,-.28,-.48),(.17,.19,.17))
field=group('Ice')
rocks=[]
for j in range(460):
    if j<6:
        o=obj(field,rock,(0,0,0),(1,)*3,'ice')
        for v in o.data.vertices:v.co*=rng.uniform(.75,1.2)
    else:o=copy(rocks[j%6][0],field)
    rocks.append((o,rng.uniform(-9,9),rng.uniform(-4,12),rng.random(),rng.random()))
def place(o,x,y,z,r=1,rot=(0,0,0)):
    o.location=(x,y,z);o.scale=(r,)*3;o.rotation_euler=rot
suns=[o for o in s.objects if o.type=='LIGHT']
power_levels=[o.data.energy for o in suns]
def pose(f):
    for sun,power in zip(suns,power_levels):sun.data.energy=power
    t=(f-1)/24
    i=max(0,bisect.bisect(T,t)-1)
    u=max(0,t-T[i]);p=u/(T[i+1]-T[i])
    q=p*p*(3-2*p)
    for o in [sat,bot,pan,earth,probe,field,halo,*trains]:o.location=(0,0,-200)
    cam.location=(1.85*sin(.35*u+i),-12+1.6*q,1.2+.72*cos(t*.6))
    cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    place(grain,5.6-1.94*u,-3.4,.8-.16*u,.115,(u,u*.5,0)) if i==0 and u<4 else place(grain,0,0,-200)
    if i in [0,1,2,3,4,5,6,7,11,15,17,23,32,33]:
        place(sat,2 if i not in (6,7,11,17,32) else 0,3,0,1.4 if i in (0,1,4,15,23,33) else 1, (.2+.17*sin(t*.25),.25*cos(.15*t),t*.02))
        if i in (11,17,32):sat.rotation_euler=(1.08,.15,t*.1)
        if i==1:place(sat,3,4,-1,2.4+q,(.26,.38,0))
        if i==7:sat.rotation_euler=(.58*(1-q)-cam.location.z/14,0,0)
    if i in (0,2,3,5,7,9,11,14,15,16,17,18,22,23,34):
        place(bot,-2.75+q*2,-2,.25*sin(t*2),.76 if i in (7,11,17) else 1,(.1,.18*cos(t),.53+.46*sin(.75*t)))
        if i==9:place(bot,0,-1,2-4*q,.65,(.4,0,.12))
        if i in (11,17):place(bot,3.1*cos(u*.52),-2,1.77*sin(u*.52),.46)
    if i in (2,8,34,35):
        if i==2:sat.location.z=-200
        place(earth,2 if i<34 else -2,0,0,1.57 if i<34 else .06+.18*(1-q),(.1,.15,.4*sin(t)))
    if i==23:
        sat.location.x=2-2*q
        for sun in suns:sun.data.energy*=max(.025,1-q*1.54)
    if i in (12,13):
        for j,o in enumerate(trains):place(o,((u*(-6 if i==13 and j else 1.7))%2.62)-1.31,0,1-j*2)
    if i in (19,20,21):place(pan,1.35-q,0,0,(.5+q) if i==19 else (1.26 if i==20 else .6),(.16,.17*sin(u),t*.48))
    if i in (30,31,34,35):place(halo,0 if i<34 else 2.7,2,0,1.18,(0,.21,.05*sin(t)))
    if i in (32,33):place(probe,-2.6+2*q,-2,.6*cos(t*.57),.63 if i==32 else 1.16,(.54+.65*q,.31,t*.53))
    if i in (3,4,5,8,9,10,14,15,16,18,20,21,22,23,24,25,26,27,28,29,31):
        place(field,0,0,0,1,(.12,.15*cos(t*.46),0))
        for j,(o,x,y,z,v) in enumerate(rocks):
            X=(x+u*(.27 if i in (10,16,22) else .81)+9)%18-9
            Y=(y-u*(2 if i==4 else .42)+4)%16-4
            Z=(z-.5)*(.34 if i in (3,8,9,15,23) else 6)
            r=.023+.125*v**3
            if i in (18,21,22):
                Z=(1 if z>.5 else -1)*(1+abs(z-.5)*3)+.26*sin(X*2-u)
                if i==22 and j%6==0:Z*=.24
            if 24<=i<=29:
                weight=[q,q,1,.55+.43*cos(u),1,1][i-24]
                Y=1+(y-3)*.18
                Z=(j%9-4)*.71+(z-.5)*(1-.95*weight)
                r=.04+v*.095
                X=(X+Z*.34*u+9)%18-9
                Z+=(.42 if i<26 else .42-.81*(q if i==26 else 1))*X
                if i>=28:Z*=.28+.72*(q if i==28 else 1-q)
            if i in (20,31):Y+=4; r*=.45
            if j==0 and i in (5,10,14,16):
                X=1.35 if i!=14 else 5-4*q
                Y=-1;Z=.12;r=1.3 if i!=14 else .6
            place(o,X,Y,Z,r,(z+t*.19,v*5,t*.12+v))
if proof:
    for i in range(36):
        pose(int((T[i]+T[i+1])*12))
        s.render.filepath=str(base/f'test{i:02}.jpg')
        b.ops.render.render(write_still=True)
else:
    s.frame_start=0 if clip else int(sys.argv[sys.argv.index('--')+2])
    s.frame_end=191 if clip else 7199
    s.render.filepath=str(base/'frames'/'####')
    s.render.frame_map_old=s.render.frame_map_new=100
    def update(scene,*_):
        if not test:
            while True:
                try:
                    status=json.loads((base/'temperature.json').read_text())
                except (OSError,ValueError):
                    status={}
                if time.time()-status.get('time',0)>15:
                    # Blender can swallow exceptions raised by frame handlers.
                    print('Temperature monitor stopped',flush=True)
                    import os
                    os._exit(3)
                if status.get('state')!='cool':break
                time.sleep(.5)
            if status['state']!='normal':time.sleep(.45)
        pose(scene.frame_current+1)
    b.app.handlers.frame_change_pre.append(update)
    b.ops.render.render(animation=True)
