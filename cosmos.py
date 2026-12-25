import bpy, math, random, sys, os
from mathutils import Vector
from math import sin, cos, pi
random.seed(42)
preview = '--preview' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE_NEXT'
s.render.resolution_x = 960 if preview else 7680
s.render.resolution_y = 540 if preview else 4320
s.render.resolution_percentage = 100
s.render.fps = 30
s.frame_start, s.frame_end = 1, 900
s.world = bpy.data.worlds.new('Space')
s.world.color = (0.005, 0.008, 0.018)
def mat(name, color, glow=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=.3
    p.inputs['Emission Color'].default_value=(*color,1)
    p.inputs['Emission Strength'].default_value=glow
    return m
blue=mat('Lives',(.08,.45,.9),.35)
cyan=mat('Agency',(.12,.65,1),1.2)
gold=mat('History',(1,.55,.08),2)
white=mat('Stars',(.7,.85,1),3)
def sphere(name,r,p,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=p)
    o=bpy.context.object; o.name=name; o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth=True
    return o
def direction():
    z=random.uniform(-1,1); a=random.uniform(0,2*pi)
    return Vector((math.sqrt(1-z*z)*cos(a),math.sqrt(1-z*z)*sin(a),z))
def arrow(name,m,r):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=1)
    shaft=bpy.context.object; shaft.name=name+' shaft'; shaft.data.materials.append(m)
    bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=r*3,depth=1)
    tip=bpy.context.object; tip.name=name+' tip'; tip.data.materials.append(m)
    return shaft,tip
def place(a,p,v,f):
    length=max(v.length,.0001); d=v.normalized() if v.length else Vector((0,0,1))
    head=min(length*.3,.35)
    for o,loc,l in [(a[0],p+d*(length-head)/2,length-head),(a[1],p+d*(length-head/2),head)]:
        o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.scale.z=l
        for prop in ('location','rotation_quaternion','scale'): o.keyframe_insert(data_path=prop,frame=f)
bodies=[]
for i in range(110):
    p=direction()*random.random()**(1/3)*4
    m=1+20*random.random()**3
    bodies.append((sphere('Life %03d'%i,.09*m**(1/3),p,blue),arrow('Agency %03d'%i,cyan,.012),p,direction(),m,random.random()*2*pi))
# Shared star mesh keeps the scene lightweight.
star=sphere('Star',.045,(0,0,0),white)
for i in range(1000):
    o=star.copy(); o.data=star.data; s.collection.objects.link(o); o.location=direction()*random.uniform(40,90); o.scale*=random.uniform(.4,2)
star.hide_render=True
for p,power in [((8,-10,12),2200),((-8,4,6),1700),((0,8,-5),1100)]:
    bpy.ops.object.light_add(type='AREA',location=p); o=bpy.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=8; o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object; s.camera=cam; cam.data.lens=36; cam.data.clip_end=200
result=arrow('Collective momentum',gold,.055)
center=Vector((0,0,0)); trail=[]
for f in range(1,901,3):
    t=(f-1)/30; total=Vector((0,0,0)); mass=0
    for o,a,p,d,m,phase in bodies:
        v=(d*.65+Vector((.45,.16,.12))+Vector((sin(t*.6+phase),cos(t*.5+phase),sin(t*.4+phase)))*.22)
        total+=m*v; mass+=m
        pos=center+p+Vector((sin(t*.6+phase),cos(t*.5+phase),sin(t*.4+phase)))*.25
        o.location=pos; o.keyframe_insert(data_path='location',frame=f)
        place(a,pos,v*1.1,f)
    mean=total/mass
    place(result,center,mean*6,f)
    trail.append(center.copy())
    angle=2*pi*t/30; elevation=.35+.45*sin(angle)
    cam.location=center+Vector((cos(angle)*cos(elevation),sin(angle)*cos(elevation),sin(elevation)))*15
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_euler',frame=f)
    center+=mean*.1
# Animate a growing trajectory with individually revealed segments.
for i in range(1,len(trail)):
    a,b=trail[i-1],trail[i]; d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.035,depth=d.length,location=(a+b)/2)
    o=bpy.context.object; o.data.materials.append(gold); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    o.hide_render=True; o.keyframe_insert(data_path='hide_render',frame=1)
    o.hide_render=False; o.keyframe_insert(data_path='hide_render',frame=1+3*i)
s.frame_set(1)
folder=os.path.abspath('output/preview' if preview else 'output/full')
os.makedirs(folder,exist_ok=True)
s.render.image_settings.file_format='PNG'
s.render.filepath=folder+os.sep
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'cosmos.blend'))
if '--render' in sys.argv or preview:
    bpy.ops.render.render(animation=True)
