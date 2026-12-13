"""Build the gas carrier review model from the installed regular tractor."""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

base = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(base.parents[1] / 'art_source/trailer_trucks/flatbed_regular.blend'))
scene = bpy.context.scene
parts = bpy.data.collections['Articulated truck | regular']
parts.name = 'Articulated truck | gas'
tractor = bpy.data.objects['Tractor']
trailer = bpy.data.objects['Trailer | kingpin pivot']
root = bpy.data.objects['Flatbed_regular']
root.name = 'Gas_trailer'
root['cargo'] = 'gas'
frame = trailer.matrix_world.inverted() @ tractor.matrix_world
for ob in list(trailer.children):
    if ob.name.startswith(('Weathered deck plank', 'Countersunk deck fixing', 'Fine deck grain',
                           'Lengthwise deck scoring', 'Elongated timber knot', 'Headboard',
                           'Lashing pocket', 'Welded lip', 'Bed perimeter upper rolled edge')):
        bpy.data.objects.remove(ob, do_unlink=True)

def material(name, color, metal, rough, variation=.12):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    coord = tree.nodes.new('ShaderNodeTexCoord')
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5
    noise.inputs['Detail'].default_value = 4
    tree.links.new(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    for elem, factor in zip(ramp.color_ramp.elements, (1-variation,1+variation)):
        elem.color = (*(min(1,c*factor) for c in color),1)
    tree.links.new(noise.outputs['Fac'], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs['Base Color'])
    return m

def attach(name, data, mat):
    ob = bpy.data.objects.new(name,data)
    parts.objects.link(ob)
    ob.parent = trailer
    ob.matrix_parent_inverse = frame
    data.materials.append(mat)
    return ob

def mesh(name, vertices, faces, mat, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    ob = attach(name,data,mat)
    if bevel:
        edge = ob.modifiers.new('Rolled edges','BEVEL')
        edge.width = bevel
        edge.segments = 3
        ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob

def prism(name, ring, offset, mat, bevel=0):
    n = len(ring)
    vertices = ring + [Vector(p)+Vector(offset) for p in ring]
    faces = [tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return mesh(name,vertices,faces,mat,bevel)

def box(name, pos, dims, mat, bevel=.006):
    x,y,z = pos
    a,b,c = (v/2 for v in dims)
    return prism(name,[(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c)],(0,0,2*c),mat,bevel)

def tube(name, points, radius, mat):
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=3
    data.use_fill_caps=True
    spline=data.splines.new('POLY')
    spline.points.add(len(points)-1)
    for point,co in zip(spline.points,points):
        point.co=(*co,1)
    return attach(name,data,mat)

def disc(name,x,y,z,r,h,mat,sides=48):
    ring=[(x+r*cos(tau*k/sides),y+r*sin(tau*k/sides),z) for k in range(sides)]
    ob=prism(name,ring,(0,0,h),mat,min(.005,h/5))
    for poly in list(ob.data.polygons)[2:]:
        poly.use_smooth=True
    return ob

# The tank and both end frames ride on the trailer bogie and kingpin.
charcoal = material('Container steel | worn graphite paint', (.071,.081,.086), .56,.49,.32)
corner = material('Corner castings | battered grey steel',(.170,.163,.151),.70,.44,.31)
cream = material('Tank jacket | ivory enamel',(.72,.682,.59),.43,.37,.09)
seam = material('Jacket seam | rubbed ivory',(.46,.435,.368),.51,.40)
zinc = material('Fasteners | dull zinc',(.40,.40,.37),.74,.37)
ochre = material('Valve handle | safety yellow',(.83,.425,.047),.32,.42)
black = material('Protected fitting recess',(.032,.033,.030),.28,.53)
# Restrained flecks of oxidised paint, scaled in metres. The shell and its
# container have different degrees of wear, like the approved reference.
def flecks(mat, rust_color, scale, threshold):
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    bs=nodes.get('Principled BSDF')
    old=bs.inputs['Base Color'].links[0].from_socket
    tex=nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=3.5
    tex.inputs['Roughness'].default_value=.67
    links.new(next(n for n in nodes if n.type=='TEX_COORD').outputs['Object'],tex.inputs['Vector'])
    mask=nodes.new('ShaderNodeValToRGB')
    mask.color_ramp.elements[0].position=threshold
    mask.color_ramp.elements[1].position=threshold+.05
    links.new(tex.outputs['Fac'],mask.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB')
    links.new(old,mix.inputs[1])
    mix.inputs[2].default_value=(*rust_color,1)
    links.new(mask.outputs[0],mix.inputs[0])
    links.new(mix.outputs[0],bs.inputs['Base Color'])
flecks(charcoal,(.31,.175,.084),31,.625)
flecks(cream,(.35,.235,.16),30,.596)

y_front,y_rear=4.20,15.87
xpost=1.145
bottom,top=1.52,3.81
zc=(bottom+top)/2
radius=1.035
dome=.60
front_tangent,rear_tangent=5.05,15.02
assert abs((top-bottom)-2*xpost)<.001

# Skin extends from pole to pole. Extra rings on the straight section keep
# its shading cylindrical where the smoothly dished ends meet the jacket.
n=112
rings=[]
for i in range(1,25):
    a=i*pi/48
    rings.append((front_tangent-dome*cos(a),radius*sin(a)))
for i in range(1,41):
    rings.append((front_tangent+(rear_tangent-front_tangent)*i/40,radius))
for i in range(1,24):
    a=i*pi/48
    rings.append((rear_tangent+dome*sin(a),radius*cos(a)))
verts=[(r*cos(tau*j/n),y,zc+r*sin(tau*j/n)) for y,r in rings for j in range(n)]
faces=[]
for i in range(len(rings)-1):
    for j in range(n):
        k=i*n+j
        nxt=i*n+(j+1)%n
        faces.append((k,k+n,nxt+n,nxt))
for ring,y,front in [(0,front_tangent-dome,True),(len(rings)-1,rear_tangent+dome,False)]:
    pole=len(verts)
    verts.append((0,y,zc))
    for j in range(n):
        a=ring*n+j
        b=ring*n+(j+1)%n
        faces.append((pole,a,b) if front else (pole,b,a))
shell=mesh('Single gas vessel | domed heads',verts,faces,cream)
for polygon in shell.data.polygons:
    polygon.use_smooth=True
for y in (front_tangent,7.54,10.03,12.52,rear_tangent):
    for delta,r,finish in [(-.007,.005,seam),(.007,.006,cream)]:
        tube('Rolled jacket seam',[(radius*cos(tau*j/n),y+delta,zc+radius*sin(tau*j/n)) for j in range(n+1)],r,finish)

# Model the oval sockets in the corner fittings as wells. Each sleeve has
# an actual lip and a dark inset back instead of a flat painted circle.
def socket(name, origin, normal, horiz, width, height):
    at=Vector(origin)
    normal=Vector(normal)
    horiz=Vector(horiz)
    up=normal.cross(horiz).normalized()
    rings=[]
    for w,h,depth in [(width,height,0),(width*.80,height*.78,.002),(width*.67,height*.69,-.014)]:
        rings.append([at+normal*depth+horiz*(w*cos(tau*j/28))+up*(h*sin(tau*j/28)) for j in range(28)])
    faces=[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j) for i in range(2) for j in range(28)]
    ob=mesh(name,sum(rings,[]),faces+[tuple(range(56,84))],corner)
    ob.data.materials.append(black)
    for poly in list(ob.data.polygons)[28:]:
        poly.material_index=1

corner_parts=[]
for y in (y_front,y_rear):
    sy=-1 if y==y_front else 1
    for z in (bottom,top):
        box('End portal | transverse beam',(0,y,z),(2*xpost,.159,.155),charcoal,.012)
    for side in (-1,1):
        x=side*xpost
        box('End portal | upright',(x,y,zc),(.150,.161,top-bottom),charcoal,.013)
        for z,sz in ((bottom,1),(top,-1)):
            # Web gussets sit tight in each inner corner of the end opening.
            triangle=[(x-side*.065,y-.045,z+sz*.065),(x-side*.30,y-.045,z+sz*.065),(x-side*.065,y-.045,z+sz*.32)]
            prism('End portal knee gusset',triangle,(0,.09,0),charcoal,.005)
            block=box('Corner casting',(x,y,z),(.235,.25,.23),corner,.024)
            corner_parts.append(block)
            # Boolean bore through the casting side to reveal the oval socket well.
            for normal,horiz,distance in [((side,0,0),(0,side,0),.1175),((0,sy,0),(-sy,0,0),.125)]:
                norm=Vector(normal)
                h=Vector(horiz)
                v=norm.cross(h)
                centre=Vector((x,y,z))+norm*distance
                ring=[centre+norm*.016+h*(.045*cos(tau*i/28))+v*(.058*sin(tau*i/28)) for i in range(28)]
                cutter=prism('Socket recess tool',ring[::-1],-norm*.047,black)
                mod=block.modifiers.new('Inset casting aperture','BOOLEAN')
                mod.operation='DIFFERENCE'
                mod.object=cutter
                block.modifiers.move(len(block.modifiers)-1,0)
                bpy.context.view_layer.objects.active=block
                bpy.ops.object.modifier_apply(modifier=mod.name)
                bpy.data.objects.remove(cutter,do_unlink=True)
                socket('Recessed casting socket',centre+norm*.001,normal,horiz,.049,.062)
        box('Trailer lock bolster',(x,y,1.409),(.25,.30,.09),corner,.010)
for x in (-xpost,xpost):
    for z in (bottom,top):
        box('Longitudinal corner rail',(x,(y_front+y_rear)/2,z),(.145,y_rear-y_front,.143),charcoal,.013)
# End rings are part of the container frame. Their inner faces share the
# barrel radius. Each corner web flares from the post into a curved shoe.
def ring_segments(y, width, inner, outer):
    verts=[]
    for dy,r in [(-width/2,inner),(-width/2,outer),(width/2,outer),(width/2,inner)]:
        verts.extend((r*cos(tau*j/n),y+dy,zc+r*sin(tau*j/n)) for j in range(n))
    faces=[(k*n+j,((k+1)%4)*n+j,((k+1)%4)*n+(j+1)%n,k*n+(j+1)%n)
           for k in range(4) for j in range(n)]
    ob=mesh('Bearing collar | inner face seated on barrel',verts,faces,corner,.002)
    return ob

def polar_point(r, angle, y):
    return Vector((r*cos(angle),y,zc+r*sin(angle)))

def corner_web(y, angle, post_y, ring_outer):
    # The curved inner side follows the collar. The outer pair of vertices
    # seats along the inner diagonal of the rectangular corner rail.
    spread=pi/14
    side=1 if cos(angle)>0 else -1
    up=1 if sin(angle)>0 else -1
    outer=Vector((side*(xpost-.025),post_y,zc+up*(xpost-.025)))
    across=Vector((-sin(angle),0,cos(angle)))
    section=[polar_point(ring_outer-.004,angle+spread-2*spread*i/16,y) for i in range(17)]
    section.extend([outer-.061*across,outer+.061*across])
    # Use two triangulated skins because the inner arc and the corner are
    # at different stations along the length of the trailer.
    # Fan to the corresponding side of the tongue to avoid crossing.
    faces=[(i,i+1,18) for i in range(8)]+[(i,i+1,17) for i in range(8,16)]+[(8,17,18)]
    count=len(section)
    depth=.095
    a=[v-Vector((0,depth/2,0)) for v in section]
    b=[v+Vector((0,depth/2,0)) for v in section]
    closed=faces+[tuple(count+j for j in reversed(f)) for f in faces]
    closed += [(j,count+j,count+(j+1)%count,(j+1)%count) for j in range(count)]
    return mesh('Corner frame to curved bearing shoe',a+b,closed,charcoal,.004)

end_collars=[]
for station,post in [(front_tangent+.13,y_front+.052),(rear_tangent-.39,y_rear-.052)]:
    end_collars.append(ring_segments(station,.235,radius,radius+.043))
    for angle in (pi/4,3*pi/4,5*pi/4,7*pi/4):
        corner_web(station,angle,post,radius+.043)

# The two intermediate bearing stations directly tie the longitudinal rails
# into the tank as well. Leave the broad open sides and valve trays visible.
for station in (8.10,13.53):
    for angle in (pi/4,3*pi/4,5*pi/4,7*pi/4):
        corner_web(station,angle,station,radius+.004)

# Both ring bores use the barrel's angular subdivisions. Check the actual
# mesh contact around the whole circumference before the valve cuts.
from mathutils.bvhtree import BVHTree
skin=BVHTree.FromPolygons([v.co for v in shell.data.vertices],
                          [list(p.vertices) for p in shell.data.polygons])
for collar in end_collars:
    for row in (0,3):
        for j in range(n):
            p=collar.data.vertices[row*n+j].co
            assert skin.find_nearest(p)[3]<.00002, 'Gap at end bearing collar'

for y in (5.65,8.10,10.63,13.53):
    box('Saddle crossmember',(0,y,bottom),(2.30,.16,.14),charcoal,.009)
    for side in (-1,1):
        # The rolled pad follows the vessel and carries it into the crossbeam.
        xs=[.19+.61*i/24 for i in range(25)]
        rim=[(side*x,y-.092,zc-sqrt(radius**2-x*x)+.008) for x in xs]
        profile=[(side*.19,y-.092,1.58),(side*.84,y-.092,1.58),(side*.84,y-.092,rim[-1][2])]+rim[::-1]
        prism('Vessel saddle cheek',profile,(0,.184,0),charcoal,.009)
        box('Saddle hold-down foot',(side*1.06,y,1.606),(.29,.27,.037),corner,.012)
        for dy in (-.089,.089):
            disc('Saddle hex fixing',side*1.10,y+dy,1.624,.021,.015,zinc,6)
box('Air line coupling panel',(0,4.315,1.505),(.82,.080,.255),corner)
# Each fitting is protected by a tray recessed into a domed shoulder.
def service_tray(y,direction):
    angle=-.04 if direction<0 else 1.40
    x=radius*sin(angle)
    yy=y+direction*dome*cos(angle)
    normal=Vector((sin(angle)/radius,direction*cos(angle)/dome,0)).normalized()
    horiz=Vector((-normal.y,normal.x,0))
    up=Vector((0,0,1))
    centre=Vector((x,yy,zc-.01))
    def point(u,v,depth):
        return centre+horiz*u+up*v+normal*depth
    def outline(w,h,r,depth):
        pts=[]
        for sx,sz,start in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]:
            for k in range(7):
                a=start+k*pi/12
                pts.append(point(sx*(w-r)+r*cos(a),sz*(h-r)+r*sin(a),depth))
        return pts
    # Cut the shell to seat the tray at its actual depth.
    cutter=prism('Tray opening tool',outline(.190,.220,.052,-.16),normal*.30,black)
    cut=shell.modifiers.new('Shoulder service opening','BOOLEAN')
    cut.operation='DIFFERENCE'
    cut.object=cutter
    bpy.context.view_layer.objects.active=shell
    bpy.ops.object.modifier_apply(modifier=cut.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    rings=[outline(.204,.234,.062,-.072),outline(.204,.234,.062,.016),outline(.178,.208,.046,.020),outline(.166,.196,.041,-.078)]
    count=len(rings[0])
    faces=[(i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j) for i in range(3) for j in range(count)]
    tray=mesh('Recessed end service tray',sum(rings,[]),faces+[tuple(range(3*count,4*count))],corner)
    tray.data.materials.append(black)
    tray.data.polygons[-1].material_index=1
    def pin(name,u,v,d0,d1,r,finish):
        tube(name,[point(u,v,d0),point(u,v,d1)],r,finish)
    pin('Valve gland',0,-.055,-.080,-.025,.106,black)
    pin('Round valve flange',0,-.055,-.029,-.002,.087,zinc)
    pin('Recessed blanking cap',0,-.055,-.004,.006,.059,corner)
    for j in range(8):
        a=tau*j/8
        pin('Flange retaining bolt',.070*cos(a),-.055+.070*sin(a),-.002,.009,.010,zinc)
    tube('Valve spindle',[point(-.075,.015,-.040),point(-.075,.104,-.040)],.021,zinc)
    tube('Yellow lever',[point(-.075,.104,-.04),point(.109,.104,-.040)],.018,ochre)
    for u in (-.184,.184):
        for v in (-.172,.172):
            pin('Tray rim fixing',u,v,.017,.024,.010,zinc)
service_tray(front_tangent,-1)
service_tray(rear_tangent,1)

bpy.context.view_layer.update()
axles=[ob for ob in parts.objects if ob.type=='EMPTY' and ob.name.endswith(' wheel')]
assert len(axles)==12 and len({round(ob.matrix_world.translation.y,3) for ob in axles})==6
rear_of_cab=max((bpy.data.objects['Cab rear bulkhead'].matrix_world@Vector(p)).y for p in bpy.data.objects['Cab rear bulkhead'].bound_box)
assert bottom+.072 < zc-radius and top-.072 > zc+radius
for angle in (0,pi/6,-pi/6):
    trailer.rotation_euler.z=angle
    bpy.context.view_layer.update()
    clearance=min((ob.matrix_world@Vector(p)).y for ob in corner_parts for p in ob.bound_box)-rear_of_cab
    assert clearance>.15
    print('Portal clearance to cab',round(angle*180/pi),round(clearance,3))
trailer.rotation_euler.z=0
bpy.context.view_layer.update()
cam=scene.camera
focus=Vector((0,4,2))
cam.location=focus+Vector((86,-54,4.6))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
points=[ob.matrix_world@Vector(p) for ob in parts.objects if ob.type in {'MESH','CURVE'} for p in ob.bound_box]
for _ in range(2):
    co=[world_to_camera_view(scene,cam,p) for p in points]
    x0,x1=min(p.x for p in co),max(p.x for p in co)
    y0,y1=min(p.y for p in co),max(p.y for p in co)
    cam.data.shift_x+=(x0+x1)/2-.5
    cam.data.shift_y+=((y0+y1)/2-.5)*scene.render.resolution_y/scene.render.resolution_x
    cam.data.lens*=min(.966/(x1-x0),.91/(y1-y0))
    bpy.context.view_layer.update()
scene.render.filepath='//../renders/gas-v2.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/gas-v2.blend'),compress=True)
bpy.ops.render.render(write_still=True)
# Detail view from the tail keeps the cab clear of the nearer end frame.
focus=tractor.matrix_world@Vector((0,y_rear-.60,zc-.06))
cam.location=focus+Vector((4.8,7.5,2.6))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=5.95
cam.data.shift_x=0
cam.data.shift_y=0
scene.render.resolution_x=1300
scene.render.resolution_y=900
scene.render.filepath=str(base/'renders/gas-v2-end-bracing.png')
bpy.ops.render.render(write_still=True)
