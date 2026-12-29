"""Original orbital laboratory. Run with Blender -b -t 4 -P gravity.py -- folder."""
import bpy as b
import math, random, sys, json, time
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from pro import Recorder
root=Path(sys.argv[sys.argv.index('--')+1])
cfg=json.loads((root/'plan.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
mode=cfg.get('engine','legacy')
eevee=mode=='eevee'
try:s.render.engine='BLENDER_EEVEE_NEXT' if eevee else 'CYCLES'
except TypeError:s.render.engine='BLENDER_EEVEE'
gpu=cfg.get('gpu',False)
if gpu and not eevee:
    prefs=b.context.preferences.addons['cycles'].preferences
    for backend in ['OPTIX','CUDA']:
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
        except (TypeError,RuntimeError):
            continue
        for device in prefs.devices:
            device.use=device.type==backend
        if any(d.use for d in prefs.devices):
            print('Studio GPU',backend,[d.name for d in prefs.devices if d.use],flush=True)
            s.cycles.device='GPU'
            break
    else:
        raise RuntimeError('OptiX / CUDA unavailable')
s.cycles.samples=cfg.get('samples',2)
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.cycles.use_adaptive_sampling=mode=='adaptive'
if mode=='adaptive':
    s.cycles.adaptive_min_samples=4
    s.cycles.adaptive_threshold=.005
if eevee and hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):
    s.eevee.taa_render_samples=8
s.render.use_persistent_data=True
if mode not in ('legacy','sequence'):
    # This scene has neither compositor nodes nor video strips.
    s.render.use_compositing=False
    s.render.use_sequencer=False
    if hasattr(s.cycles,'use_auto_tile'):s.cycles.use_auto_tile=False
s.render.resolution_x=cfg['width']
s.render.resolution_y=cfg['width']*16//9
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.fps=cfg['fps']
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Deep space')
s.world.color=(.004,.009,.035)
if mode not in ('legacy','sequence') and not eevee:
    s.cycles.use_light_tree=False
    if hasattr(getattr(s.world,'cycles',None),'sampling_method'):s.world.cycles.sampling_method='NONE'
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.lens=54
cam.data.clip_end=300
mats={}
def material(hexcode):
    if hexcode in mats:return mats[hexcode]
    m=b.data.materials.new(hexcode)
    mats[hexcode]=m
    m.use_nodes=True
    if mode not in ('legacy','sequence') and not eevee and hasattr(getattr(m,'cycles',None),'emission_sampling'):m.cycles.emission_sampling='NONE'
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    def op(kind,a,c):
        n=nodes.new('ShaderNodeMath')
        n.operation=kind
        for i,v in enumerate([a,c]):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:link(v,n.inputs[i])
        return n.outputs[0]
    rgb=[(v/255)**2.2 for v in bytes.fromhex(hexcode[-6:])]
    em=nodes.new('ShaderNodeEmission')
    if hexcode.startswith('+'):
        em.inputs[0].default_value=(*rgb,1)
        em.inputs[1].default_value=1.6
    else:
        normal=nodes.new('ShaderNodeNewGeometry').outputs['Normal']
        dot=nodes.new('ShaderNodeVectorMath')
        dot.operation='DOT_PRODUCT'
        link(normal,dot.inputs[0])
        dot.inputs[1].default_value=(-.55,-.42,.72)
        light=op('ADD',.27,op('MAXIMUM',dot.outputs['Value'],0))
        fres=nodes.new('ShaderNodeLayerWeight').outputs['Facing']
        rim=op('POWER',fres,4)
        mix=nodes.new('ShaderNodeMixRGB')
        mix.blend_type='ADD'
        mix.inputs[1].default_value=(*rgb,1)
        mix.inputs[2].default_value=(.16,.52,.86,1)
        link(rim,mix.inputs[0])
        link(mix.outputs[0],em.inputs[0])
        link(light,em.inputs[1])
    link(em.outputs[0],nodes.get('Material Output').inputs[0])
    return m

def empty(parent=None,pos=(0,0,0)):
    obj=b.data.objects.new('Pivot',None)
    s.collection.objects.link(obj)
    obj.parent=parent
    obj.location=pos
    return obj

cache={}
def obj(parent,pos,scale,color,kind='sphere',rot=(0,0,0)):
    key=(kind,color) if mode in ('legacy','cached','sequence') else kind
    if key not in cache:
        if kind=='sphere':b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20)
        elif kind=='rock':b.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
        elif kind=='disc':b.ops.mesh.primitive_cylinder_add(vertices=80,depth=2)
        elif kind=='box':b.ops.mesh.primitive_cube_add(size=2)
        else:b.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=float(kind),major_segments=80,minor_segments=10)
        o=b.context.object
        if kind not in ('box','rock'):
            for f in o.data.polygons:f.use_smooth=kind!='disc' or len(f.vertices)==4
        o.data.materials.append(material(color))
        cache[key]=o.data
    else:
        o=b.data.objects.new(str(kind),cache[key])
        s.collection.objects.link(o)
        if mode not in ('legacy','cached','sequence'):
            o.material_slots[0].link='OBJECT'
            o.material_slots[0].material=material(color)
    o.parent=parent
    o.location=pos
    o.scale=scale if isinstance(scale,tuple) else (scale,)*3
    o.rotation_euler=rot
    return o

white='EAF3FA';dark='192844';mint='+47F8FD';gold=cfg.get('accent','FF803B')
hero=empty()
head=empty(hero,(0,0,1.45))
obj(head,(0,0,0),(.54,.47,.495),white)
obj(head,(0,-.22,0),(.51,.355,.388),dark)
obj(head,(0,-.266,0),(.47,.335,.34),'081835')
obj(head,(-.25,-.53,.175),(.086,.015,.028),'+8FCDE5',rot=(0,-.3,0))
obj(head,(0,0,-.466),(.34,.34,.06),gold,'disc')
obj(hero,(0,0,.77),(.38,.285,.45),white)
obj(hero,(0,.258,.81),(.35,.18,.36),dark,'box')
obj(hero,(0,-.26,.82),(.192,.04,.125),dark,'box')
obj(hero,(0,-.304,.845),(.127,.01,.026),mint,'box')
obj(hero,(0,-.304,.775),(.075,.01,.012),gold,'box')
arms=[];legs=[];eyes=[]
for sign in (-1,1):
    eyes.append(obj(head,(.156*sign,-.584,0),(.042,.017,.083),mint))
    obj(head,(sign*.51,0,0),(.09,.19,.21),gold)
    obj(head,(sign*.59,0,0),(.022,.115,.124),dark)
    arm=empty(hero,(sign*.386,0,.94))
    arms.append(arm)
    obj(arm,(0,0,-.21),(.132,.139,.285),white)
    obj(arm,(0,0,-.38),(.136,.136,.062),gold,'disc')
    obj(arm,(0,-.025,-.52),(.14,.16,.155),dark)
    leg=empty(hero,(.18*sign,0,.53))
    legs.append(leg)
    obj(leg,(0,0,-.19),(.152,.154,.25),white)
    obj(leg,(0,-.062,-.404),(.18,.233,.125),dark)
    obj(leg,(0,-.08,-.467),(.16,.2,.06),gold)
obj(head,(.39,.059,.36),(.016,.016,.18),dark,'disc')
beacon=obj(head,(.39,.059,.563),.052,mint)
obj(None,(0,0,-.25),(3.5,3.5,.23),dark,'disc')
obj(None,(0,0,-.051),(3.35,3.35,.05),'405475','disc')
for r in (1.22,2.98,3.36):
    obj(None,(0,0,0),r,mint if r!=2.98 else '8199AF',.007)
for i in range(48):
    a=2*pi*i/48
    obj(None,(2.72*cos(a),2.72*sin(a),.008),(.16 if i%4==0 else .06,.022,.006),gold if i%4==0 else white,'box',(0,0,a))
shadow=obj(None,(0,0,.01),(.75,.42,.008),'15213B')
rng=random.Random(49)
for i in range(200):
    obj(None,(rng.uniform(-54,54),34,rng.uniform(-15,55)),rng.uniform(.012,.067),rng.choice(['+5992CE','+BEE6FF','+FFE7AD']),'rock')
for i in range(70):
    a=rng.random()*pi
    r=rng.uniform(5,19)
    obj(None,(r*cos(a),r*sin(a),-.6),(1.7,1.6,rng.uniform(.6,2.6)),rng.choice(['405175','273651','586086']),'rock',(rng.random(),0,a))
planet=empty()
orb=obj(planet,(0,0,0),4,'6885FC')
rings=empty(planet)
for r,c in [(5,'FFC974'),(5.45,'C5946D'),(6.05,'FFF1AD'),(6.32,'F69258')]:
    obj(rings,(0,0,0),(r,r,.55),c,.033)
spots=[]
for i in range(46):
    a=rng.random()*2*pi
    lat=rng.uniform(-1.3,1.3)
    v=Vector((cos(a)*cos(lat),sin(a)*cos(lat),sin(lat)))
    o=obj(planet,v*3.95,(rng.uniform(.28,1.04),rng.uniform(.16,.53),.126),'82D8CE')
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    spots.append(o)
# Independent material slots keep shared geometry inexpensive.
def paint(o,color):
    o.material_slots[0].link='OBJECT'
    o.material_slots[0].material=material(color)
palettes=[('448BD7','81E1AF'),('E97749','AD382C'),('A1B2CD','64728B'),('EEAC68','B77246'),('D58A38','F9BC57'),('448BD7','81E1AF')]
fps=cfg['fps']
bands=empty(planet)
for j,z in enumerate([-2.2,-1.55,-.7,.06,.49,1.48,2.14]):
    r=math.sqrt(16-z*z)
    obj(bands,(0,0,z),(r,r,r*1.55),['965544','FFEAC6','B46A48','FFE1AE'][j%4],.044)
from bisect import bisect_right
cuts=[shot['end'] for shot in cfg['shots']]
previous=None

def pose(k):
    global previous
    i=bisect_right(cuts,k)
    shot=cfg['shots'][i]
    a,bound=shot['start'],shot['end']
    if i!=previous:
        previous=i
        colors=palettes[shot['body']]
        paint(orb,colors[0])
        for o in spots:paint(o,colors[1])
        bands.scale=(1,)*3 if i==3 else (.001,)*3
        for o in spots:o.hide_render=i in (3,4)
        rings.rotation_euler=(.28,.35*(-1)**i,.03)
        rings.scale=(1,)*3 if shot['body']==4 else (.001,)*3
    u=(k-a)/(bound-a)
    t=(k-a)/fps
    g=shot['g']
    launch=shot['launch']
    dt=t-launch
    flight=6/g
    height=max(0,3*dt-.5*g*dt*dt) if dt>0 else 0
    jump=sin(pi*dt/flight) if 0<dt<flight else 0
    bend=max(0,1-abs(dt+.13)/.17)+max(0,1-abs(dt-flight-.12)/.15)
    hero.location.z=height+.024
    hero.scale.z=1-.2*bend
    hero.rotation_euler=(.08*bend,.08*sin(4*t),.34*sin(3*u+i))
    head.rotation_euler=(.08*sin(t*3)+.14*jump,.09*sin(t*2),.21*sin(4*u))
    for j,sign in enumerate((-1,1)):
        arms[j].rotation_euler=(.25*sin(t*4),-sign*(.27+1.87*jump+.13*sin(5*t)+.48*bend),0)
        legs[j].rotation_euler=(sign*.5*jump,-sign*(.05+.36*jump),0)
        eyes[j].scale.z=.01 if .73<t%2.4<.81 else .083+.032*jump
    shadow.scale=(.76/(1+height*.48),.48/(1+height*.48),.008)
    angle=(u-.5)*shot['orbit']+.12*sin(i*3)
    distance=(7.3+min(5,9/g))*(1-.13*u)
    if i==0:distance-=3.5*max(0,1-u*3)**2
    if i==5:
        distance+=u*3
        hero.rotation_euler.y+=max(0,dt)*.75
    target=Vector((0,0,1.05+height*(.95 if i==5 else .78)))
    cam.location=(distance*sin(angle),-distance*cos(angle),target.z+shot['lift']+.58*cos(pi*u))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    planet.location=cam.location+cam.rotation_euler.to_matrix()@Vector(((-1)**i*(4.2-2.6*u),6.95-.9*u,-24))
    planet.scale=(1.42,)*3
    planet.rotation_euler=(.06,.22*i,.47*u+i)


control=Path(cfg.get('control',root))
def checkpoint():
    while (control/'pause').exists() and not (control/'stop').exists():
        time.sleep(.25)
    if (control/'stop').exists():
        os._exit(0)

def target_path(k):
    return root/f'{k:04}.jpg'

def complete(k):
    path=target_path(k)
    if not path.exists() or path.stat().st_size<1000:
        return False
    with path.open('rb') as f:
        f.seek(-2,2)
        return f.read()==bytes.fromhex('ffd9')

import os
todo=[k for k in cfg.get('frames',range(cuts[-1])) if not complete(k)]
clock=Recorder(root,cfg)
if mode in ('legacy','cached'):
    for k in todo:
        checkpoint()
        clock.begin()
        pose(k)
        s.render.filepath=str(target_path(k))
        b.ops.render.render(write_still=True)
        print('FRAME',k,flush=True)
        if clock.finish(k):break
elif todo:
    # Render one continuous sequence. Map dense Blender time back to the
    # original speech clock, including skipped benchmark and resumed frames.
    s.frame_start=1
    s.frame_end=len(todo)
    s.render.filepath=str(root/'batch_####')
    s.render.use_overwrite=True
    prepared=None
    def before(scene,*args):
        global prepared
        checkpoint()
        if (root/'switch').exists():os._exit(0)
        clock.begin()
        prepared=None
        pose(todo[scene.frame_current-1])
        prepared=scene.frame_current

    def saved(scene,*args):
        n=scene.frame_current
        if prepared!=n:
            raise RuntimeError('Missing pose')
        k=todo[n-1]
        Path(scene.render.frame_path(frame=n)).replace(target_path(k))
        print('FRAME',k,flush=True)

        clock.finish(k)
    b.app.handlers.frame_change_pre.append(before)
    b.app.handlers.render_write.append(saved)
    try:
        b.ops.render.render(animation=True)
    finally:
        b.app.handlers.frame_change_pre.remove(before)
        b.app.handlers.render_write.remove(saved)
    if not (root/'switch').exists() and not all(complete(k) for k in todo):
        raise RuntimeError('Missing frames')
