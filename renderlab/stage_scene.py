"""Orbital cinema. The input remains intact as a movie texture inside a spatial set."""
stage_count=int((base/'count').read_text())
movie=b.data.images.load(str(base/'screen.mp4'))
movie.source='MOVIE'
w,h=movie.size
if not w or not h:raise RuntimeError('Movie decoder')
vertical=w<h
if vertical:s.render.resolution_x,s.render.resolution_y=1080,1920
aspect=9/16 if vertical else 16/9
x=min(3.55,3.55/max(1,aspect)*w/h)
z=x*h/w
if z>3.55/max(1,aspect):z=3.55/max(1,aspect);x=z*w/h
b.ops.mesh.primitive_plane_add(size=2,rotation=(pi/2,0,0))
screen=b.context.object
screen.scale=(x,z,1)
m=b.data.materials.new('Cinema')
m.use_nodes=True
n=m.node_tree.nodes
tex=n.new('ShaderNodeTexImage')
tex.image=movie
tex.image_user.frame_duration=stage_count
tex.image_user.frame_start=0
tex.image_user.use_auto_refresh=True
shader=n.new('ShaderNodeEmission')
m.node_tree.links.new(tex.outputs[0],shader.inputs[0])
m.node_tree.links.new(shader.outputs[0],n.get('Material Output').inputs[0])
screen.data.materials.append(m)
s.view_settings.view_transform='Standard'
def block(a,y,c,w,d,h,material):
    b.ops.mesh.primitive_cube_add(size=2,location=(a,y,c))
    ob=b.context.object
    ob.scale=(w,d,h)
    ob.data.materials.append(material)
    return ob
block(0,.28,0,x+.15,.23,z+.15,navy)
for sign in [-1,1]:
    block(sign*(x+.08),0,0,.018,.02,z+.08,mint)
    block(0,0,sign*(z+.08),x+.08,.02,.018,mint)
    for j in range(7):
        block(sign*(x+.31),.2,j*.22-.66,.12,.12,.027,fire if j==3 else snow)
for j in range(4):
    b.ops.mesh.primitive_torus_add(major_radius=4.8+j*.6,minor_radius=.043,
        location=(0,1+j,0),rotation=(pi/2,.3,.1*j))
    b.context.object.data.materials.append(gold if j%2 else mint)
for j in range(42):
    b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.04+rng.random()*.36,
        location=(rng.uniform(-9,9),rng.uniform(2,7),rng.uniform(-8,8)))
    b.context.object.data.materials.append(rock)
b.ops.object.light_add(type='AREA',location=(0,-4,4))
lamp=b.context.object
lamp.data.energy=600
lamp.data.size=5
lamp.rotation_euler=(-lamp.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.lens=46
transforms={}
fast=False
order=[0]
def pose(f):
    t=f/24
    cam.location=(.86*sin(.73*t),-11.4+.44*sin(t*.52),.32*cos(.49*t))
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
