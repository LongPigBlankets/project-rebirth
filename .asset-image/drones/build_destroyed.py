"""Construct the destroyed review model from the approved regular Blender file."""
import ast
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

OUT = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(OUT/'builds/drone-regular-v1.blend'))
scene=bpy.context.scene
asset=bpy.data.collections['Utility drone | regular']
asset.name='Utility drone | destroyed'
root=bpy.data.objects['Drone_regular']
root.name='Drone_destroyed'
root['reference']='drone-destroyed-v2.png'
V=Vector
rng=random.Random(794)
# Share the original component primitives without executing its scene builder.
source=ast.parse((OUT/'build_regular.py').read_text())
names={'empty','mesh','loft','rect','axes','plate','cylinder','beam','finish'}
defs=[node for node in source.body if isinstance(node,ast.FunctionDef) and node.name in names]
exec(compile(ast.Module(body=defs,type_ignores=[]),'drone primitives','exec'))
mats=bpy.data.materials
ivory=mats['Warm ivory | worn powder coat']
graphite=mats['Graphite enamel | cast alloy']
dark=mats['Slotted elastomer and seams']
steel=mats['Machined dark steel']
primer=mats['Exposed primer | small edge chips']
carbon=mats['Rotor | satin graphite composite']
fibre=finish('Fracture | exposed laminate',(.31,.23,.13),(.62,.49,.31),.15,.78,200)
alloy=finish('Torn shell | dirty aluminium',(.16,.14,.105),(.43,.35,.24),.7,.54,120)

def remove(ob):
    bpy.data.objects.remove(ob,do_unlink=True)

def centre(ob):
    return sum((V(v) for v in ob.bound_box),V((0,0,0)))/8

def tube(name,points,radius,mat,parent):
    curve=bpy.data.curves.new(name,'CURVE')
    curve.dimensions='3D';curve.bevel_depth=radius;curve.bevel_resolution=2;curve.use_fill_caps=True
    spline=curve.splines.new('POLY');spline.points.add(len(points)-1)
    for pt,p in zip(spline.points,points):pt.co=(*p,1)
    ob=bpy.data.objects.new(name,curve);asset.objects.link(ob);ob.parent=parent;curve.materials.append(mat)
    return ob

def rotation_y(deg):
    return Matrix.Rotation(math.radians(deg),4,'Y')

def rotation_z(deg):
    return Matrix.Rotation(math.radians(deg),4,'Z')

def update_geom(ob, name, rings, mat, parent):
    new=loft(name,rings,mat,.00022,parent)
    remove(ob)
    return new

bpy.context.view_layer.update()
original=list(asset.objects)
body=empty('Airframe | right flank settled',root)
pose=Matrix.Translation((-.008,.002,-.079)) @ rotation_y(13) @ Matrix.Rotation(math.radians(-1.5),4,'X')
body.matrix_basis=pose
gear=empty('Landing gear | collapsed right',root)
pod=empty('Detached front right motor | debris',root)
debris=empty('Detached shell and blade fragments',root)
pivots={side:bpy.data.objects[side+' rotor pivot'] for side in ('Front left','Front right','Rear left','Rear right')}
# Rigid transform maps the original detached motor's centre and axis onto the ground beside the wreck.
old_pod=V((.389,-.388,.296))
pod_rotation=rotation_z(39) @ Matrix.Rotation(math.radians(78),4,'X')
pod_pose=Matrix.Translation((.376,-.326,0)) @ pod_rotation @ Matrix.Translation(-old_pod)
pod.matrix_basis=pod_pose
bare='Rear right'
folded='Front right'
skid_prefix=('Tubular landing runner','Replaceable skid toe','Toe wear collar','Splayed leg','Lower leg socket','Upper clamp sleeve','Bushed leg pivot')
optic_prefix=('Yaw ','Gimbal bridge','Camera gimbal cheek','Pitch trunnion','Survey camera body','Camera bezel surround','Coaxial lens housing','Domed objective lens')
for ob in original:
    if ob.parent!=root:continue
    name=ob.name
    c=centre(ob) if ob.type=='MESH' else ob.location
    screw=name.startswith(('Captive screw head','Hex socket'))
    if name.startswith(skid_prefix) or (screw and c.z<.03):
        remove(ob)
        continue
    if name.startswith(folded+' |') or ob==pivots[folded] or (screw and (V(c[:2])-V(old_pod[:2])).length<.066):
        if name.endswith(('main square boom','distal clevis','hull socket')) or (screw and c.z<.325 and (V(c[:2])-V(old_pod[:2])).length>.054):
            remove(ob)
        else:
            ob.parent=pod
        continue
    if screw and c.x>.145 and c.y<-.150 and .283<c.z<.333:
        remove(ob)
        continue
    ob.parent=body
    # The optical package is displaced upward by impact, still attached to its yaw isolator.
    if name.startswith(optic_prefix) or (screw and abs(c.x)<.070 and c.z<.135):
        for v in ob.data.vertices:
            rise=max(0,min(1,(.165-v.co.z)/.09))
            v.co.z+=.048*rise
            v.co.y-=.046*rise
            v.co.x-=.014*rise

# Lower the rear-right arm as one assembly at its crushed root, preserving sockets and fasteners.
arm_anchor=V((.147,.158,.2675))
bare_drop=empty('Bare motor arm | bent at root',body)
drop=Matrix.Translation(arm_anchor) @ rotation_y(11) @ Matrix.Translation(-arm_anchor)
bare_drop.matrix_basis=drop
for ob in list(body.children):
    c=centre(ob) if ob.type=='MESH' else ob.location
    if ob.name.startswith(bare+' |') or ob==pivots[bare] or (ob.name.startswith(('Captive screw head','Hex socket')) and c.x>.155 and c.y>.163 and c.z>.245):
        ob.parent=bare_drop
# Exposed spindle after both blades and the clamping strap have torn away.
for child in list(pivots[bare].children):
    remove(child)
for j in range(3):
    z=.379+j*.0017
    cylinder('Bare hub | shaft thread',(.389,.388,z),(.389,.388,z+.0008),.0099,steel,32,bevel=.00018,parent=bare_drop)

def fracture(blade,reach):
    # Copy the approved airfoil up to a jagged, capped fracture cross section.
    coords=[v.co.copy() for v in blade.data.vertices]
    sections=[coords[j:j+8] for j in range(0,len(coords),8)]
    sign=1 if sections[0][0].x>0 else -1
    idx=next(i for i,s in enumerate(sections) if abs(s[0].x)>reach)
    inside=sections[idx-1]; outside=sections[idx]
    rim=[]
    for a,b in zip(inside,outside):
        distance=reach+rng.uniform(-.008,.007)
        fraction=(distance-abs(a.x))/(abs(b.x)-abs(a.x))
        rim.append(a.lerp(b,fraction))
    parent=blade.parent
    result=update_geom(blade,'Blade | snapped laminate',sections[:idx]+[rim],carbon,parent)
    result.data.materials.append(fibre)
    result.data.polygons[-1].material_index=1
    for i in range(18):
        a=rim[i%8].lerp(rim[(i+1)%8],rng.random())
        b=a+V((sign*rng.uniform(.003,.011),rng.uniform(-.003,.003),rng.uniform(-.001,.002)))
        cylinder('Frayed blade end',a,b,rng.uniform(.00025,.00065),fibre,5,r2=.00009,bevel=0,parent=parent)

for side,lengths,angle in [('Front left',(.093,.050),4),('Rear left',(.212,.024),56),('Front right',(0,.075),14)]:
    pivot=pivots[side];pivot.rotation_euler.z=math.radians(angle)
    blades=sorted((o for o in pivot.children if o.name.startswith('Blade |')),key=lambda o:centre(o).x)
    for blade,reach in zip(blades,lengths):
        if reach==0:remove(blade)
        elif reach<.211:fracture(blade,reach)

# Front-right boom has folded underneath. Its torn hollow end faces the loose pod.
fold_start=V((.144,-.151,.239)); elbow=V((.175,-.175,.187)); end=V((.134,-.234,.148))
for a,b in [(fold_start,elbow),(elbow,end)]:
    part=beam('Front right | buckled boom remnant',a,b,.034,.029,graphite);part.parent=body
tube('Severed boom cable',[end,end+V((.007,-.009,-.003)),end+V((.005,-.018,-.010))],.0021,dark,body)

# Rebuild both runner assemblies on the ground. The right struts buckle at the knee.
for side in (-1,1):
    x=-.213 if side<0 else .185
    rail=[V((x,-.273,.012)),V((x,-.171,.012)),V((x+.008*(side>0),.085,.012)),
          V((x+.035*(side>0),.182,.012)),V((x+.060*(side>0),.251,.021 if side>0 else .012))]
    for i,(a,b) in enumerate(zip(rail,rail[1:])):
        cylinder('Grounded runner tube',a,b,.012,graphite,32,bevel=.0008,parent=gear)
        if side>0 and i>0:cylinder('Creased runner coupling',a,a+(b-a).normalized()*.012,.0128,steel,24,parent=gear)
    for a,b in [(rail[0],rail[0].lerp(rail[1],.23)),(rail[-1],rail[-1].lerp(rail[-2],.25))]:
        cylinder('Abraded skid end',a,b,.01195,dark,32,parent=gear)
    for fore in (-1,1):
        top_point=pose @ V((side*.130,fore*.140,.174))
        foot=V((x+(.030 if side>0 and fore>0 else 0),fore*.176,.016))
        knee=foot.lerp(top_point,.46)+V((.035 if side>0 else -.004,.051*fore if side>0 else .002,.004))
        for a,b in [(foot,knee),(knee,top_point)]:
            cylinder('Bent skid strut' if side>0 else 'Loaded skid strut',a,b,.0089,graphite,24,parent=gear)
        cylinder('Leg socket on saddle',foot,foot.lerp(knee,.38),.0121,steel,24,parent=gear)
        cylinder('Upper clevis',top_point,top_point.lerp(knee,.34),.0135,graphite,24,parent=gear)
        if side>0:cylinder('Rolled buckling crease',knee,knee.lerp(top_point,.20),.0105,steel,24,parent=gear)

# Tear the visible right-hand upper sheet open. Its two lips curl in opposite directions.
def delete_panel(name):
    remove(bpy.data.objects[name])
corner_name='Pressed ivory hull | strip 2 face 1'
corner=bpy.data.objects[corner_name]
corner_pts=[v.co.copy() for v in corner.data.vertices[4:8]]
delete_panel(corner_name)
delete_panel('Pressed ivory hull | strip 2 face 2')
original_tub=bpy.data.objects['Dark gasketed instrument tub']
bm=bmesh.new();bm.from_mesh(original_tub.data)
faces=[f for f in bm.faces if f.calc_center_median().x>.128 and f.calc_center_median().z>.29 and f.calc_center_median().y<.12]
bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(original_tub.data);bm.free()
# Remove the front lower service cover on the impacted face and the hardware attached to it.
for ob in list(body.children):
    if ob.type!='MESH':continue
    c=centre(ob)
    if c.x>.163 and -.20<c.y<-.013 and .183<c.z<.279 and ob.name.startswith(('Removable lower cheek','Bay cover gasket','Captive screw head','Hex socket')):
        remove(ob)
zs=[.232,.248,.262,.282,.300,.319,.337,.350,.366,.386,.412]
path=[-.212,-.195,-.165,-.171,-.126,-.136,-.108,-.118,-.084,-.083,-.057]
gap=[.014,.025,.037,.039,.041,.038,.033,.030,.023,.015,.005]
def skin(z):
    t=(z-.232)/.180
    return .175-.0268*t, -.222+.112*t,.202-.032*t
for sign in (-1,1):
    verts=[]; faces=[]; flash=[]
    for i,z in enumerate(zs):
        x,a,b=skin(z);tear=max(a+.0007,path[i]+sign*gap[i])
        y=a if sign<0 else b
        flare=(.013 if sign<0 else .006)*math.sin(math.pi*i/(len(zs)-1))
        lip=V((x+flare,tear,z+sign*.0013))
        row=[V((x,y,z)),V((x+.001,.40*y+.60*tear,z)),lip,V((lip.x-.0037,tear-sign*.002,z-.001))]
        verts.extend(row)
        if i:
            for j in range(3):
                k=4*(i-1)+j
                faces.append((k,k+1,k+5,k+4))
                if j==2:flash.append(len(faces)-1)
    ob=mesh('Jagged right shell | folded fracture lip',verts,faces,ivory,.00055,parent=body)
    ob.data.materials.append(alloy)
    for i in flash:ob.data.polygons[i].material_index=1
# Extend the opening across the lower half of the forward bevel. Leave teeth
# attached to the pale outer sheet with a darker return along each broken edge.
lo_front,lo_side,hi_side,hi_front=corner_pts
ripped=[]
for i,t in enumerate([0,.10,.19,.32,.41,.53,.62,.74,.82,1.]):
    outer=lo_front.lerp(hi_front,t)
    inner=lo_side.lerp(hi_side,t)
    width=[.07,.23,.18,.39,.29,.74,.68,.92,.98,1.][i]
    lip=outer.lerp(inner,width)+V((.004,.0001,.0008))*math.sin(math.pi*t)
    ripped.extend([outer,lip,lip+V((-.003,.002,-.0013))])
faces=[]
for i in range(9):
    j=i*3; faces.extend([(j,j+1,j+4,j+3),(j+1,j+2,j+5,j+4)])
patch=mesh('Torn front cheek | pinched leading edge',ripped,faces,ivory,.00045,parent=body)
patch.data.materials.append(alloy)
for f in list(patch.data.polygons)[1::2]:f.material_index=1
# Dark interior and internal components are set back behind the actual opening.
verts=[(.138,-.213,.228),(.138,.195,.228),(.121,.175,.414),(.121,-.120,.414)]
mesh('Recessed interior tray',verts,[(0,1,2,3)],dark,parent=body)
for i in range(3):
    t=i*.006
    points=[(.148,-.133+t,.223),(.150,-.123+t,.258),(.148,-.094+t,.282),
            (.141,-.093+t,.329),(.138,-.067+t,.351),(.133,-.063+t,.393)]
    tube('Loom inside torn cheek',points,.0036,dark if i!=1 else graphite,body)
for i in range(3):
    d=i*.007
    points=[(.149,-.206+d,.216),(.151,-.194+d,.243),(.153,-.169+d,.267),
            (.151,-.157+d,.277),(.152,-.146+d,.311),(.143,-.114+d,.332),
            (.141,-.104+d,.350),(.136,-.089+d,.382)]
    tube('Exposed ribbed harness',points,.0035,graphite if i!=1 else dark,body)
    if i==1:
        for a,b in zip(points[2:6],points[3:7]):
            a,b=V(a),V(b)
            for step in range(4):
                q=a.lerp(b,step/4)
                cylinder('Worn loom sleeve ribs',q,q+(b-a).normalized()*.0015,.0041,steel,12,bevel=.0001,parent=body)
for z,y in [(.256,-.150),(.327,-.111)]:
    cylinder('Internal retainer boss',(.140,y,z),(.146,y,z),.009,steel,parent=body)
# A thin branching hairline starts at the top of the tear and runs over the roof.
def scar(name, pts, width, mat, parent):
    vs=[];fs=[]
    for i,p in enumerate(pts):
        p=V(p)
        d=V(pts[min(i+1,len(pts)-1)])-V(pts[max(i-1,0)])
        offset=V((-d.y,d.x,0)).normalized()*width*(.16 if i in (0,len(pts)-1) else rng.uniform(.55,1))
        vs.extend((p-offset,p+offset))
        if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
    return mesh(name,vs,fs,mat,parent=parent)
scar('Fracture continuing across roof',[(.146,-.038,.416),(.134,-.044,.416),(.130,-.060,.416),(.117,-.062,.416),(.112,-.079,.416),(.094,-.087,.416)],.00115,dark,body)
# Scatter lies on the floor directly beside the ripped structure.
verts=[];faces=[]
for i in range(31):
    x=rng.uniform(.18,.308);y=rng.uniform(-.246,.095);radius=rng.uniform(.0018,.0095)
    start=len(verts)
    for j in range(5):
        ang=math.tau*j/5+rng.uniform(-.17,.17)
        verts.append((x+radius*math.cos(ang),y+.60*radius*math.sin(ang),.00045+rng.random()*.00045))
    verts.append((x,y,.001+radius*.18))
    faces.extend([(start+j,start+(j+1)%5,start+5) for j in range(5)])
mesh('Loose ivory paint and casing chips',verts,faces,ivory,parent=debris)
pts=[(-.314,-.340,.0013),(-.272,-.320,.0015),(-.256,-.317,.0018),(-.259,-.324,.0021),(-.250,-.330,.0018),(-.260,-.331,.0015),(-.252,-.339,.0015),(-.305,-.349,.0011),(-.316,-.347,.0012)]
piece=loft('Snapped composite tip beside left skid',[pts,[(x,y,z+.002) for x,y,z in pts]],carbon,.0004,debris)
piece.data.materials.append(fibre)
for idx in range(3,7):piece.data.polygons[idx].material_index=1

def min_z(group):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    low=float('inf')
    for ob in group.children_recursive:
        if ob.type not in ('MESH','CURVE'):continue
        obj=ob.evaluated_get(graph);me=obj.to_mesh()
        low=min(low,min((obj.matrix_world@v.co).z for v in me.vertices))
        obj.to_mesh_clear()
    return low
# Break up the flat enamel around the lip with small directional scuffs and exposed primer.
for ob in list(body.children):
    if ob.type!='MESH' or not ob.name.startswith(('Jagged right shell','Torn front cheek','Ochre front access hatch')):
        continue
    ob.data.calc_loop_triangles()
    candidates=[tri for tri in ob.data.loop_triangles if tri.area>.000035 and (tri.normal.x>.23 or tri.normal.y<-.44)]
    if not candidates: continue
    verts=[]; faces=[]
    for k in range(140):
        tri=rng.choices(candidates,weights=[t.area for t in candidates],k=1)[0]
        a,b,c=(ob.data.vertices[i].co for i in tri.vertices)
        u,v=rng.random(),rng.random()
        if u+v>1:u,v=1-u,1-v
        q=a+(b-a)*u+(c-a)*v+tri.normal*.00023
        sideways=tri.normal.cross(V((.04,.14,1))).normalized()
        along=tri.normal.cross(sideways).normalized()
        size=rng.uniform(.0004,.0036); width=rng.uniform(.00013,.00065)
        j=len(verts)
        verts.extend((q-along*size,q+sideways*width,q+along*size*.9+sideways*.0002,q-sideways*width*.55))
        faces.append((j,j+1,j+2,j+3))
    mesh('Scuffs in the surviving enamel',verts,faces,primer,parent=body)
gear.location.z-=min_z(gear)
pod.location.z-=min_z(pod)
# Rest the rear pod on the ground while keeping the loaded skid and hull pose fixed.
for _ in range(3):
    z=min_z(bare_drop)
    if abs(z)<.0006:break
    drop=Matrix.Translation(arm_anchor) @ rotation_y(11+math.degrees(z/.23)) @ Matrix.Translation(-arm_anchor) @ (Matrix.Translation(arm_anchor) @ rotation_y(-11) @ Matrix.Translation(-arm_anchor)) @ drop
    bare_drop.matrix_basis=drop
bpy.context.view_layer.update()
print('GROUND', {g.name:round(min_z(g),5) for g in (body,gear,pod,debris)},flush=True)
cam=scene.camera
cam.location=(1.16,-1.69,.90)
cam.rotation_euler=(V((.018,-.045,.153))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=53
scene.render.filepath='//../renders/drone-destroyed-v1.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'builds/drone-destroyed-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
