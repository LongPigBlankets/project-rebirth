"""Revise the v2 wreck with a blown right rear tyre and a settled chassis."""
from math import atan2, cos, radians, sin, tau
from pathlib import Path
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

folder = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder/'builds'/'pickup-destroyed-v2.blend'))
scene = bpy.context.scene
collection = bpy.data.collections['Pickup | destroyed']
frame = bpy.data.objects['Settled chassis']
rear = bpy.data.objects['Rear right wheel pivot']
opposite = bpy.data.objects['Rear left wheel pivot']
front = bpy.data.objects['Front right wheel pivot']
far_front = bpy.data.objects['Front left wheel pivot']
rng = random.Random(614)

def floor_height(objs):
    graph = bpy.context.evaluated_depsgraph_get()
    low = 100
    for obj in objs:
        if obj.type != 'MESH':
            continue
        ev = obj.evaluated_get(graph)
        verts = ev.data.vertices
        low = min(low, min((ev.matrix_world @ v.co).z for v in verts))
    return low

def clamp(t):
    return max(0,min(1,t))

def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)

# Roll and pitch the rigid chassis about the diagonal between the exposed
# front drum and the far rear hub. This holds the damaged front joint in place.
diagonal = (opposite.location-front.location).normalized()
support = front.location.copy()
settle = Matrix.Translation(support) @ Matrix.Rotation(radians(6.8),4,diagonal) @ Matrix.Translation(-support)
old_frame=frame.matrix_world.copy()
old_rear = rear.location.copy()
frame.matrix_world = settle @ old_frame
rear.location = settle @ old_rear
axle = (rear.location-opposite.location).normalized()
camber = Vector((1,0,0)).rotation_difference(axle)
for pivot in (rear,opposite):
    pivot.rotation_mode='QUATERNION'
    pivot.rotation_quaternion=camber
bpy.context.view_layer.update()
# Align the rear wheel at the original ride height allowing for its small camber.
opposite.location.z-=floor_height(opposite.children)
bpy.context.view_layer.update()
mat = rear.matrix_world.copy()
inverse = mat.inverted()

def deflate(p):
    x,y,z=p
    r=(y*y+z*z)**.5
    a=atan2(z,y)
    outer=smooth((r-.215)/.181)
    # Most of the sidewall loses tension. The bead stays seated on the rim.
    radius_loss=outer*(.040+.021*(1+cos(2*a-.6))*.5+.014*sin(3*a)**2)
    y *= 1-radius_loss/max(.001,r)
    z *= 1-radius_loss/max(.001,r)
    load=smooth((-z-.09)/.18)
    x += (1 if x>=0 else -1)*load*(.020+.061*smooth((abs(x)-.035)/.095))*smooth((r-.216)/.059)
    y *= 1+.118*load*outer
    q=mat@Vector((x,y,z))
    # Flatten the footprint in ground coordinates, including the wheel camber.
    if q.z<.013:
        q.z=.0015+.0115*smooth(max(0,q.z)/.013)
    return inverse@q

def torn(p):
    x,y,z=p
    r=(y*y+z*z)**.5
    a=atan2(z,y)%tau
    # One long, asymmetric rupture from the forward shoulder around the sole.
    start=2.40+.14*sin(r*55)+.25*(.32-r)
    end=4.27+.16*cos(r*59)
    inside=smooth((a-start)/.14)*smooth((end-a)/.17)
    return inside>.01 and x>.135-.158*inside and r>.225+.018*sin(7*a)**2

rubber_parts=[obj for obj in rear.children if obj.name.startswith(('Rounded tyre carcass','Mould seam','Four rows of broken road tread'))]
carcass=next(o for o in rubber_parts if o.name.startswith('Rounded tyre carcass'))
tyre_mat=carcass.data.materials[0]
tread_mat=next(o for o in rubber_parts if o.name.startswith('Four rows')).data.materials[0]
# Operate on the actual sidewall and tread so that the hole exposes the rim.
for obj in rubber_parts:
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    matrix=obj.matrix_local.copy()
    local=matrix.inverted_safe()
    if obj.name.startswith('Four rows'):
        # Each tread block is a separate eight-vertex island.
        bm.verts.ensure_lookup_table()
        doomed=[]
        for i in range(0,len(bm.verts),8):
            verts=[bm.verts[j] for j in range(i,i+8)]
            centre=sum((matrix@v.co for v in verts),Vector())/8
            if torn(centre): doomed.extend(verts)
        bmesh.ops.delete(bm,geom=doomed,context='VERTS')
    else:
        doomed=[f for f in bm.faces if torn(matrix@f.calc_center_median())]
        bmesh.ops.delete(bm,geom=doomed,context='FACES')
    for v in bm.verts:
        v.co=local@deflate(matrix@v.co)
    bm.to_mesh(obj.data)
    obj.data.update()
    bm.free()

def wheel_mesh(name,vs,faces,material):
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);collection.objects.link(ob);ob.parent=rear
    data.materials.append(material)
    return ob

def cord(name,points,material,r):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=1
    data.use_fill_caps=True
    sp=data.splines.new('POLY');sp.points.add(len(points)-1)
    for v,p in zip(sp.points,points):v.co=(*p,1)
    ob=bpy.data.objects.new(name,data);collection.objects.link(ob);ob.parent=rear
    data.materials.append(material)

fabric=bpy.data.materials.new('Dusty frayed tyre cord')
fabric.diffuse_color=(.155,.131,.091,1);fabric.use_nodes=True
shader=fabric.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=fabric.diffuse_color;shader.inputs['Roughness'].default_value=.94

# Ragged rubber tongues originate at the surviving outer shoulder. Some hang
# alongside the rim, while the heavy lower piece folds outward onto the floor.
def above_ground(v,height):
    p=mat@v
    p.z=max(height,p.z)
    return inverse@p

def flap(a,direction,length,width,spread,drop):
    n=17; rows=[]
    for j in range(n):
        t=j/(n-1)
        angle=a+direction*length*t
        curl=sin(t*2.7)
        left=.035
        right=.134
        middle=(left+right)/2+spread*t*t
        w=width*(1-.47*t+.085*sin(22*t))
        radius=.387+.006*sin(32*t)-.011*t
        row=[]
        for k in range(5):
            f=k/4
            rr=radius+sin(tau*.5*f)*.008
            p=deflate(Vector((middle+w*(f-.5),rr*cos(angle),rr*sin(angle))))
            p.x+=.034*curl*t
            p.y-=.046*t*t
            p.z-=drop*t*t
            row.append(above_ground(p,.004))
        rows.append(row)
    vs=[p for row in rows for p in row]
    fs=[(5*j+k,5*j+k+1,5*j+k+6,5*j+k+5) for j in range(n-1) for k in range(4)]
    o=wheel_mesh('Peeled tread and split rubber casing',vs,fs,tread_mat)
    m=o.modifiers.new('Rubber thickness','SOLIDIFY');m.thickness=.005
    for k in range(5):
        i=5*(n-1)+k;start=vs[i];tip=start+Vector((rng.uniform(-.009,.02),rng.uniform(-.030,.020),-.026-rng.random()*.021))
        cord('Frayed belt at torn tread',[start,above_ground(start.lerp(tip,.48)+Vector((.004,0,.005)),.003),above_ground(tip,.003)],fabric,.0018)
    for j in range(1,n-1,2):
        # Short staggered tread grooves continue onto the peeled portion.
        cord('Tread rib on loose casing',[above_ground(rows[j][0]+Vector((0,0,.002)),.004),above_ground(rows[j][2]+Vector((0,0,.002)),.004),above_ground(rows[j+1][4]+Vector((0,0,.002)),.004)],tyre_mat,.004)

flap(2.30,1,1.09,.112,.072,.116)
flap(4.49,-1,.66,.116,.088,.044)
for i in range(21):
    a=2.60+i*.071+rng.uniform(-.018,.018)
    r=.230+rng.uniform(0,.008)
    p=deflate(Vector((.136,r*cos(a),r*sin(a))))
    q=above_ground(p+Vector((rng.uniform(.001,.018),rng.uniform(-.023,.009),-rng.uniform(.012,.045))),.003)
    cord('Exposed sidewall cord',[p,p.lerp(q,.52)+Vector((.003,-.003,0)),q],fabric,rng.uniform(.0012,.002))
# Position each axle tube between its actual hub centres, allowing for the
# different heights at each end. Preserve the tube radius and endpoint inset.
bpy.context.view_layer.update()
for suffix,left,right in [('',far_front,front),('.001',opposite,rear)]:
    obj=bpy.data.objects['Axle housing'+suffix]
    world=obj.matrix_world.copy(); inv=world.inverted_safe()
    points=[world@v.co for v in obj.data.vertices]
    n=len(points)//2
    a=sum(points[:n],Vector())/n; b=sum(points[n:],Vector())/n
    to_left=left.location.copy();to_right=right.location.copy()
    if a.x>b.x: to_left,to_right=to_right,to_left
    direction=(to_right-to_left).normalized()
    to_left+=direction*.032;to_right-=direction*.032
    rot=(b-a).normalized().rotation_difference(direction)
    for i,v in enumerate(obj.data.vertices):
        anchor,out=(a,to_left) if i<n else (b,to_right)
        v.co=inv@(out+rot@(points[i]-anchor))
    obj.data.update()
    diff=bpy.data.objects['Differential'+suffix]
    m=diff.matrix_world.copy();m.translation=(to_left+to_right)*.5
    diff.matrix_world=m

bpy.context.view_layer.update()
contacts={o.name:floor_height(o.children) for o in (front,far_front,opposite,rear)}
for name,z in contacts.items():
    print('Ground contact',name,round(z,4))
    assert -.0035<=z<=.0045,(name,z)
rail=frame.matrix_world.to_3x3()@Vector((1,0,0))
print('Chassis side tilt',round(atan2(-rail.z,(rail.x**2+rail.y**2)**.5)*360/tau,2),'degrees')
print('Rear-right hub drop',round(old_rear.z-rear.location.z,3),'m')
assert (old_rear.z-rear.location.z)>.15 and rail.z<-.08
scene.camera=bpy.data.objects['Wreck front three-quarter']
scene.render.filepath='//../renders/pickup-destroyed-v3.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'builds'/'pickup-destroyed-v3.blend'))
for view,suffix in [('Wreck front three-quarter',''),('Wreck rear three-quarter','-rear')]:
    scene.camera=bpy.data.objects[view]
    scene.render.filepath=str(folder/'renders'/('pickup-destroyed-v3'+suffix+'.png'))
    bpy.ops.render.render(write_still=True)
