"""TL2 quarry block breaker. Metres, east receiving bed, west discharge."""
import math
import random
from pathlib import Path
import bpy
from mathutils import Vector

folder = Path(__file__).resolve().parent
project = folder.parents[1]
kind = 'block_processing_station_g1'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'
rng = random.Random(47)

def material(name, color, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Roughness'].default_value = .67 if metal else .87
    p.inputs['Metallic'].default_value = metal
    return m

iron = material('Graphite cast iron', (.095,.11,.10), .52)
edge = material('Worn unpainted steel', (.30,.29,.25), .57)
ochre = material('Ochre machine casting', (.52,.28,.094), .36)
brass = material('Grease cups and bronze', (.51,.34,.14), .52)
wood = material('Oiled sleeper timber', (.24,.143,.076))
brick = [material('Kiln brick '+str(i), (.30+i*.031,.109+i*.012,.062+i*.009)) for i in range(3)]
cement = material('Concrete', (.38,.36,.31))
floor = material('Compacted stone', (.235,.22,.18))
roof = material('Oxidised corrugated iron', (.27,.285,.26), .33)
slate = material('Host rock', (.23,.22,.205))
lime = material('Fresh limestone', (.63,.585,.47))
static = []
group = static

def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    group.append(obj)
    return obj

def box(name, center, size, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    ob=finish(name,mat)
    ob.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=ob.modifiers.new('Casting edge','BEVEL'); mod.width=bevel; mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob

def rod(name,a,b,r,mat,n=12):
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(Vector(a)+Vector(b))*.5)
    ob=finish(name,mat); ob.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return ob

def girder(name,a,b,w,h,mat):
    d=Vector(b)-Vector(a)
    ob=box(name,(Vector(a)+Vector(b))*.5,(w,h,d.length),mat)
    ob.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return ob

def plate(name, verts, faces, mat):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    ob=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat); group.append(ob)
    return ob

def pivot(name,p):
    obj=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(obj);obj.location=p
    return obj

box('Working apron',(0,0,-.045),(8,8,.09),floor,.03)
# The arriving trolley runs between the bed's outer bearing rails.
for x in [.19,1.81]:
    box('Bed sleeper',(x,.796,.155),(.27,3.48,.31),wood,.024)
    box('Wear plate',(x,.796,.354),(.29,3.45,.102),iron,.012)
    for y in [-.75,.1,1.55,2.32]: rod('Coach bolt',(x,y,.398),(x,y,.414),.038,edge,6)
for x in [-.28,2.37]:
    for y in [-.93,2.54]:
        box('Portal column shoe',(x,y,.09),(.42,.46,.18),cement,.02)
        box('Iron column',(x,y,1.65),(.135,.16,3.03),iron)
        for dx in [-.083,.083]: box('Column flange',(x+dx,y,1.65),(.031,.225,3.03),edge)
        girder('Knee brace',(x,y,2.50),(x+(.57 if x<1 else -.57),y,3.06),.095,.11,iron)
for y in [-.93,2.54]:
    box('Portal beam',(1.045,y,3.12),(2.94,.19,.22),iron,.02)
for x in [-.28,1.0,2.37]: box('Travelling hoist runway',(x,.805,3.13),(.14,3.71,.21),edge)
box('Chain hoist carriage',(1,.85,2.98),(.42,.54,.18),ochre,.04)
rod('Loading chain',(.92,.85,2.9),(.92,.85,2.04),.016,iron)
rod('Return chain',(1.08,.85,2.9),(1.08,.85,2.04),.016,iron)
rod('Hoist block',(.90,.85,2.04),(1.1,.85,2.04),.081,ochre)
# Jaw breaker on masonry bearings with an open feed mouth and replaceable teeth.
for x in [-2.55,-1.0]:
    for y in [-1.83,-.18]:
        box('Pier foundation',(x,y,.11),(.73,.66,.22),cement,.035)
        for j in range(6):
            for k in [-1,1]:
                dx,dy=(k*.159,0) if j%2==0 else (0,k*.139)
                size=(.305,.542,.12) if j%2==0 else (.625,.26,.12)
                box('Bonded brick pier',(x+dx,y+dy,.285+j*.13),size,rng.choice(brick))
for y in [-1.83,-.18]:
    box('Crusher soleplate',(-1.78,y,1.01),(2.46,.26,.16),iron)
    points=[(-2.79,1.05),(-.82,1.05),(-.65,2.32),(-2.58,2.59)]
    vs=[(x,y+t,z) for t in [-.095,.095] for x,z in points]
    plate('Cast cheek',vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],ochre)
    for x,z in [(-2.51,2.35),(-.89,2.14),(-1.05,1.23),(-2.49,1.23)]:
        rod('Cheek bolt',(x,y-.125,z),(x,y+.125,z),.067,edge,6)
for x0,x1 in [(-2.57,-2.23),(-.77,-2.10)]:
    for i in range(12):
        y=-1.69+i*.124
        girder('Jaw liner tooth',(x0,y,2.34),(x1,y,1.19),.09,.116,edge)
rod('Eccentric shaft',(-1.15,-2.44,1.92),(-1.15,.34,1.92),.125,edge)
wheels=[]
group=wheels
for y in [-2.14,.13]:
    bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=8,location=(-1.15,y,1.92),rotation=(math.pi/2,0,0),major_radius=.71,minor_radius=.085)
    finish('Flywheel rim',iron)
    for j in range(8):
        a=math.tau*j/8
        rod('Flywheel spoke',(-1.15,y,1.92),(-1.15+.67*math.cos(a),y,1.92+.67*math.sin(a)),.044,ochre,8)
    rod('Keyed hub',(-1.15,y-.12,1.92),(-1.15,y+.12,1.92),.16,iron)
group=static
# Feed apron from the split bed to the jaw. A short cleated elevator raises the fragments.
a=(.30,-.12,.40);b=(-.87,-1.02,2.45)
for dy in [-.29,.29]:
    girder('Elevator cheek',(a[0],a[1]+dy,a[2]),(b[0],b[1]+dy,b[2]),.10,.12,iron)
girder('Canvas elevator',a,b,.53,.08,wood)
for j in range(13):
    mid=Vector(a).lerp(Vector(b),j/12)
    rod('Apron flight',mid+Vector((0,-.29,0)),mid+Vector((0,.29,0)),.037,edge,8)
# Below the jaw, oversize stays on the sizing grate for rebreaking.
for i in range(14):
    y=-1.43+i*.073
    rod('Sizing grate · 50 mm clear',(-2.46,y,1.14),(-3.04,y,.98),.0115,edge,8)
box('Retaining lip for oversize',(-3.06,-.96,1.065),(.065,1.06,.17),iron)
for y in [-1.48,-.44]:
    girder('Grate side retainer',(-2.46,y,1.22),(-3.04,y,1.065),.045,.20,iron)
girder('Discharge lip',(-2.4,-1,1.01),(-3.98,-1,.78),.85,.065,iron)
for y in [-1.43,-.57]:
    girder('Folded chute side',(-2.46,y,1.12),(-3.98,y,.89),.058,.16,edge)
# Engine and belt drive with a mesh guard, service bench and lean-to.
box('Engine plinth',(-.17,-2.98,.18),(1.4,.86,.36),cement,.035)
box('Engine crankcase',(-.15,-2.97,.59),(1.02,.62,.47),iron,.08)
for h in range(5):box('Cylinder cooling fin',(-.33,-2.97,.87+h*.055),(.46,.49,.032),edge)
rod('Exhaust riser',(-.51,-2.95,1.1),(-.51,-2.95,1.59),.045,iron)
rod('Engine output shaft',(-.20,-2.70,.78),(-.20,-2.21,.78),.065,edge)
rod('Drive pulley',(-.20,-2.31,.78),(-.20,-2.23,.78),.16,iron,28)
rod('Driven pulley',(-1.15,-2.32,1.92),(-1.15,-2.22,1.92),.35,iron,36)
# External tangents to the two pulley rims, both in the belt plane.
centres=[Vector((-.20,.78)),Vector((-1.15,1.92))]
axis=(centres[1]-centres[0]).normalized()
normal=Vector((-axis.y,axis.x))
offset=(.16-.35)/(centres[1]-centres[0]).length
for sign in [-1,1]:
    tangent=axis*offset+normal*sign*math.sqrt(1-offset*offset)
    start=centres[0]+tangent*.16;end=centres[1]+tangent*.35
    girder('Flat drive belt',(start.x,-2.27,start.y),(end.x,-2.27,end.y),.065,.036,wood)
for j in range(13):
    x=-1.95+j*.155
    rod('Drive guard grille',(x,-2.43,.87),(x,-2.43,2.03),.016,edge,8)
for z in [.87,2.03]:box('Guard frame',(-1.02,-2.43,z),(1.98,.045,.046),iron)
for x in [-3.26,-.38]:
    for y in [1.68,3.27]:
        box('Tool shed post',(x,y,1.29),(.12,.12,2.58),wood)
for x in [-3.26,-.38]:girder('Lean-to rafter',(x,1.45,2.45),(x,3.53,2.85),.10,.14,wood)
verts=[]
for j in range(99):
    x=-3.48+j*.034
    for y in [1.40,3.59]:verts.append((x,y,2.46+(y-1.4)*.18+.025*math.cos(j*math.pi/2)))
plate('Corrugated tool canopy',verts,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(98)],roof)
box('Tool bench',(-1.88,2.86,.90),(2.37,.66,.12),wood,.02)
for x in [-2.93,-.82]:
    for y in [2.63,3.09]:box('Bench leg',(x,y,.43),(.105,.105,.86),wood)
for j in range(7):
    rod('Plug and feather',(-2.64+j*.23,2.73,.97),(-2.58+j*.23,2.96,1.02),.026,edge,6)
# Two runtime load states, both positioned along the material route.
chunks=[]
group=chunks
for j in range(31):
    x=rng.uniform(.20,1.79);y=rng.uniform(-.46,2.02)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x,y,.59+rng.uniform(0,.13)))
    ob=finish('Split stones',rng.choice([lime,lime,slate]));ob.scale=(rng.uniform(.13,.32),rng.uniform(.14,.36),rng.uniform(.14,.25))
sized=[]
group=sized
for j in range(135):
    x=rng.uniform(-3.94,-2.59);y=rng.uniform(-1.35,-.65)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.011,.025),location=(x,y,.81+(x+3.98)*.147+rng.uniform(.0,.025)))
    finish('Sized mixed feed',rng.choice([lime,lime,slate]))
ports=[pivot('Port_cradle_in',(4,3,.405)),pivot('Port_mixed_out',(-4,-1,.8))]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/(kind+'.blend')),compress=True)
def join(parts,name,origin):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();ob=bpy.context.object
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    bpy.context.scene.cursor.location=origin;bpy.ops.object.origin_set(type='ORIGIN_CURSOR');ob.name=name
for pieces,label,centre in [(static,'Frame',(0,0,0)),(wheels,'Flywheels',(-1.15,0,1.92)),(chunks,'SplitStones',(0,0,0)),(sized,'SizedFeed',(0,0,0))]:
    join(pieces,label,centre)
bpy.ops.export_scene.gltf(filepath=str(project/'assets/buildings/block_processing_station'/(kind+'.glb')),export_format='GLB',export_yup=True,export_animations=False)
