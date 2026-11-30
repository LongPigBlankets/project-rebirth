"""Build the gas carrier review model from the installed regular tractor."""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt
import bpy
from mathutils import Vector, Matrix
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
                           'Lashing pocket', 'Welded lip', 'Bed perimeter upper rolled edge', 'Deck transverse joist', 'Continuous steel rub rail', 'Rub rail rivet', 'Amber side marker', 'Side marker rubber seal')):
        bpy.data.objects.remove(ob, do_unlink=True)

import sys
sys.path.insert(0, str(base))
from forward_deck import extend_front
extend_front(tractor, trailer)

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
    ob.parent = parent
    ob.matrix_parent_inverse = basis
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

navy=material('Deep blue intermodal frame',(.020,.060,.127),.42,.42,.20)
white=material('Warm white satin cladding',(.84,.842,.80),.27,.36,.025)
silver=material('Stainless banding and catwalk',(.45,.47,.47),.75,.36)
ink=material('Charcoal stencil',(.024,.029,.031),.05,.60)
red=material('Freight operator oxide red',(.44,.042,.038),.11,.47)
yellow=material('Equipment marker yellow',(.82,.49,.045),.24,.42)
iron=bpy.data.materials['Chassis | dark iron']
# Two longitudinal 20 ft positions on the approved articulated chassis.
length,width,height=6.058,2.438,2.591
gap=.076
first_end,load_z=3.39,1.50
front_centre=first_end+length/2
rear_centre=front_centre+length+gap
parent,basis=trailer,frame
half_x=width/2
front,rear=-length/2,length/2
cast_x,cast_y,cast_z=.162,.178,.138
post=half_x-cast_x/2
fy,ry=front+cast_y/2,rear-cast_y/2
low,high=cast_z/2,height-cast_z/2
lock_rows=[centre+offset for centre in (front_centre,rear_centre) for offset in (fy,ry)]
# Carry the forward bolster back to the two original chassis beams.
for x in (-.563,.563):
    box('Forward bolster subframe',(x,3.94,1.318),(.16,1.16,.12),iron,.012)
for y in lock_rows:
    box('Skeletal chassis bolster',(0,y,1.363),(2.45,.22,.119),iron,.013)
    for s in (-1,1):
        box('Bolster road reflector',(s*1.229,y,1.367),(.012,.095,.041),yellow,.005)
seats=[]
for y in lock_rows:
    for x in (-post,post):
        seats.append(box('Twistlock seat',(x,y,(1.4225+load_z)/2),(.21,.20,load_z-1.4225),silver))
        tube('Twistlock handle',[(x*.87,y,1.46),(x*.87,y+.14,1.46),(x*.91,y+.14,1.46)],.012,yellow)
for ob in trailer.children:
    if ob.name.startswith('Trailer air line coupling'): ob.location.z-=.15
for ob in tractor.children:
    if ob.name.startswith('Suspended coiled service hose'):
        for spline in ob.data.splines:
            for i, point in enumerate(spline.points): point.co.z -= .15*i/(len(spline.points)-1)
box('Tractor hose connection panel',(0,3.414,1.34),(.82,.095,.20),iron)
unit=bpy.data.objects.new('Rear ISO tank container',None)
parts.objects.link(unit)
unit.parent=trailer
unit.matrix_parent_inverse=frame
unit.location=(0,rear_centre,load_z)
unit['nominal_length_ft']=20
parent,basis=unit,Matrix.Identity(4)
# Build in container-local coordinates with the origin on the underside.
zc=1.29
r=1.157
shoulder=2.68
end_cap=.21
segments=128
profile=[(-shoulder-end_cap*cos(i*pi/40),r*sin(i*pi/40)) for i in range(1,21)]
profile.extend([(y,r) for y in (-2.64,-1.5,0,1.5,2.64,shoulder)])
profile.extend((shoulder+end_cap*sin(i*pi/40),r*cos(i*pi/40)) for i in range(1,20))
vs=[(rr*cos(tau*j/segments),y,zc+rr*sin(tau*j/segments)) for y,rr in profile for j in range(segments)]
faces=[]
for i in range(len(profile)-1):
    for j in range(segments):
        a=i*segments+j
        b=i*segments+(j+1)%segments
        faces.append((a,a+segments,b+segments,b))
for ring,y,d in [(0,-shoulder-end_cap,-1),(len(profile)-1,shoulder+end_cap,1)]:
    pole=len(vs)
    vs.append((0,y,zc))
    for j in range(segments):
        a,b=ring*segments+j,ring*segments+(j+1)%segments
        faces.append((pole,a,b) if d<0 else (pole,b,a))
shell=mesh('Single cylindrical jacket with shallow dished ends',vs,faces,white)
for face in shell.data.polygons:face.use_smooth=True

def band(station,band_width):
    rings=[[(rr*cos(tau*j/segments),station+dy,zc+rr*sin(tau*j/segments)) for j in range(segments)]
           for dy,rr in [(-band_width/2,r),(-band_width/2+.003,r+.008),(band_width/2-.003,r+.008),(band_width/2,r)]]
    faces=[(i*segments+j,(i+1)*segments+j,(i+1)*segments+(j+1)%segments,i*segments+(j+1)%segments) for i in range(3) for j in range(segments)]
    ob=mesh('Flush stainless jacket band',sum(rings,[]),faces,silver)
    for f in ob.data.polygons:f.use_smooth=True
for y in (-2.53,-1.25,.35,1.72,2.56):
    band(y,.036)

def plate(name,xz,y,dy,mat):
    # Pick the winding that gives outward normals at both ends.
    area=sum(x*z2-x2*z for (x,z),(x2,z2) in zip(xz,xz[1:]+xz[:1]))
    ring=[(x,y,z) for x,z in xz]
    if area*dy>0:ring.reverse()
    return prism(name,ring,(0,dy,0),mat,.006)

def oval_hole(block,centre,normal,horizontal,w,h):
    # Bore all the way into the corner casting; the hollow interior is dark.
    normal=Vector(normal)
    across=Vector(horizontal)
    up=normal.cross(across)
    p=Vector(centre)
    loop=[p+normal*.012+across*(w*cos(i*tau/32))+up*(h*sin(i*tau/32)) for i in reversed(range(32))]
    cutter=prism('Casting aperture tool',loop,-normal*.047,ink)
    mod=block.modifiers.new('Open lifting socket','BOOLEAN')
    mod.object=cutter
    block.modifiers.move(len(block.modifiers)-1,0)
    bpy.context.view_layer.objects.active=block
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    mesh('Dark interior of corner socket',[p-normal*.034+across*(w*.99*cos(i*tau/32))+up*(h*.99*sin(i*tau/32)) for i in range(32)],[tuple(range(32))],ink)

for x in (-post,post):
    for z in (low,high):
        box('Continuous blue side rail',(x,0,z),(.127,ry-fy,.128),navy,.010)
for sign,y in ((-1,fy),(1,ry)):
    for z in (low,high):
        box('Container end sill',(0,y,z),(2*post,.126,.130),navy,.010)
    for side in (-1,1):
        x=side*post
        box('Load-bearing corner post',(x,y,zc),(.13,.145,high-low),navy,.010)
        for d,z in ((1,low),(-1,high)):
            block=box('Lift and lock corner casting',(x,y,z),(cast_x,cast_y,cast_z),navy,.012)
            oval_hole(block,(x+side*cast_x/2,y,z),(side,0,0),(0,side,0),.036,.045)
            oval_hole(block,(x,y+sign*cast_y/2,z),(0,sign,0),(-sign,0,0),.037,.044)
            oval_hole(block,(x,y,z-d*cast_z/2),(0,0,-d),(1,0,0),.036,.055)
            # Full triangular end plates run forward to the matching shell
            # shoulder. Their inner edges share the barrel's angular mesh.
            mid=(pi/4 if side>0 else 3*pi/4) if d<0 else (7*pi/4 if side>0 else 5*pi/4)
            angles=[mid+(j-9)*tau/segments for j in range(19)]
            xyz=[(r*cos(a),zc+r*sin(a)) for a in angles]

            near=xyz+[(x,z)]
            # End face has broad clipped white octagonal cladding on top of these webs.
            plate('Corner-to-jacket end sheet',near,sign*(shoulder-.015),sign*(abs(y)-shoulder+.04),navy)
    end_y=sign*(abs(y)-.078)
    w,h,clip=1.105,1.176,.42
    outline=[(-w+clip,zc-h),(w-clip,zc-h),(w,zc-h+clip),(w,zc+h-clip),(w-clip,zc+h),(-w+clip,zc+h),(-w,zc+h-clip),(-w,zc-h+clip)]
    plate('Clipped octagonal end jacket',outline,end_y,-sign*.074,white)
    # A broad, shallow circular pressing gives the end panel a dished centre.
    radii=[(.996,.002),(.948,.017),(.856,.040),(.67,.059),(.35,.070),(.012,.073)]
    loops=[[(rr*cos(tau*j/96),end_y+sign*dist,zc+rr*sin(tau*j/96)) for j in range(96)] for rr,dist in radii]
    ff=[(i*96+j,i*96+(j+1)%96,(i+1)*96+(j+1)%96,(i+1)*96+j) for i in range(len(loops)-1) for j in range(96)]
    ff.append(tuple(range((len(loops)-1)*96,len(loops)*96)))
    ob=mesh('Shallow pressed end cover',sum(loops,[]),[tuple(reversed(f)) for f in ff] if sign>0 else ff,white)
    for f in ob.data.polygons:f.use_smooth=True

# Walkway grating falls inside the corner-post height. The service ladder
# occupies the inset right-hand edge as viewed from the rear.
walk_z=2.475
for y in (-2.82,-1.55,-.27,1.11,2.79):
    box('Walkway bearer',(-.78,y,walk_z-.033),(.77,.056,.057),navy)
    if abs(y)<shoulder:
        seat=zc+sqrt(r*r-.485**2)-.007
        box('Walkway bearer seat',(-.485,y,(seat+walk_z-.033)/2),(.081,.062,walk_z-.033-seat),silver)
for i in range(14):
    box('Galvanised open grating bar',(-1.059+i*.049,0,walk_z),(.012,5.72,.035),silver,.002)
for i in range(80):
    box('Grating cross strip',(-.745,-2.84+i*.0717,walk_z+.012),(.661,.009,.014),silver,.001)
for x in (-1.002,-.615):
    box('Ladder stile',(x,ry+.018,1.32),(.035,.053,2.36),silver)
    for z in (.22,1.23,2.40):
        box('Ladder mounting foot',(x,ry-.046,z),(.055,.135,.030),silver)
for i in range(10):
    box('Rear ladder non-slip rung',(-.8085,ry+.023,.211+i*.249),(.393,.047,.029),silver,.005)
disc('Top access neck',0,.14,2.40,.247,.080,silver)
disc('Top hatch cover',0,.14,2.479,.265,.040,navy)
for j in range(8):
    a=tau*j/8
    disc('Hatch clamp',.23*cos(a),.14+.23*sin(a),2.516,.019,.014,silver,6)
for z in (.25,.55):
    box('Discharge cabinet mounting rail',(.14,ry-.068,z),(.85,.12,.043),navy)
cab_y=ry-.020
box('Recessed lower service cabinet',(.14,cab_y-.03,.36),(.75,.20,.43),silver,.024)
box('Cabinet door gasket',(.14,cab_y+.072,.36),(.706,.010,.378),ink)
box('Cabinet door',(.14,cab_y+.080,.36),(.693,.011,.365),silver)
box('Cabinet latch',(.415,cab_y+.091,.36),(.037,.016,.097),ink)
for z in (.257,.459):
    box('Cabinet hinge',(-.217,cab_y+.086,z),(.038,.018,.057),silver)
# Side graphics are mapped onto the barrel curve in metres, so all of the
# lettering contacts the jacket across its full height.
def stencil(text,height,u,z,face,finish):
    data=bpy.data.curves.new('Stencil artwork','FONT')
    data.body=text
    data.size=height
    data.align_x='CENTER'
    data.align_y='CENTER'
    tmp=attach('Stencil artwork',data,finish)
    bpy.context.view_layer.update()
    geo=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp,do_unlink=True)
    if face!='rear' and height>.20:
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(geo)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
        bm.to_mesh(geo)
        bm.free()
    for v in geo.vertices:
        a,b=v.co.x,v.co.y
        if face=='rear':
            xx=u-a
            zz=z+b
            radial=sqrt(xx**2+(zz-zc)**2)
            depth=.074
            for (r1,h1),(r2,h2) in zip(radii,radii[1:]):
                if r2<=radial<=r1:depth=h2+(h1-h2)*(radial-r2)/(r1-r2)
            v.co=(xx,ry-.078+depth+.004,zz)
        else:
            angle=(z+b-zc)/r
            v.co=(face*(r+.003)*cos(angle),u+face*a,zc+(r+.003)*sin(angle))
    ob=bpy.data.objects.new('Livery | '+text,geo)
    parts.objects.link(ob)
    ob.parent=unit
for side in (-1,1):
    stencil('REBIRTH',.345,-.42,1.38,side,red)
    stencil('INTERMODAL',.100,-.42,1.15,side,ink)
    stencil('RBTU  024681',.105,1.08,1.67,side,ink)
    stencil('GAS   /   20',.086,1.08,1.49,side,navy)
stencil('RBTU  024681',.117,.02,1.98,'rear',ink)
stencil('INTERMODAL',.085,.02,1.82,'rear',ink)
stencil('REBIRTH',.147,.13,1.55,'rear',red)
box('Service placard',(.43,ry-.001,1.16),(.293,.013,.308),silver)
for i in range(5):
    box('Etched placard line',(.43,ry+.007,1.24-i*.032),(.210-i%2*.047,.005,.006),ink,.001)

# Enamel equipment marker alongside the service identification.
for half,y,finish in [(.12,ry-.008,ink),(.091,ry-.004,yellow)]:
    x=-.29
    z=1.55
    vertices=[(x-half,y,z-half*.63),(x+half,y,z-half*.63),(x,y,z+half*1.20)]
    mesh('Service warning triangle',vertices,[(2,1,0)],finish)
bpy.context.view_layer.update()
road_objects=set(parts.objects)-set(unit.children)-{unit}
assert len([ob for ob in road_objects if ob.type=='EMPTY' and ob.name.endswith(' wheel')])==12
assert len([ob for ob in unit.children if ob.name.startswith('Lift and lock corner casting')])==8
extents=[unit.matrix_world.inverted()@ob.matrix_world@Vector(point) for ob in unit.children if ob.type=='MESH' for point in ob.bound_box]
for axis,expected in enumerate((width,length,height)):
    size=max(p[axis] for p in extents)-min(p[axis] for p in extents)
    assert abs(size-expected)<.004,(axis,size,expected)
# Share geometry and materials; the two removable loads have separate pivots
# and serial stencils. Both service ends face away from the centre gap.
rear_unit=unit
front_unit=rear_unit.copy()
parts.objects.link(front_unit)
front_unit.name='Front ISO tank container'
front_unit.location.y=front_centre
front_unit.rotation_euler.z=pi
for source in list(rear_unit.children):
    if source.name.startswith('Livery | RBTU'):
        continue
    copy=source.copy()
    parts.objects.link(copy)
    copy.parent=front_unit
unit=parent=front_unit
for side in (-1,1):
    stencil('RBTU  024682',.105,1.08,1.67,side,ink)
stencil('RBTU  024682',.117,.02,1.98,'rear',ink)
bpy.context.view_layer.update()
# Match every lower casting centre at the sole plane to a distinct seat top.
def bound_points(ob):
    return [ob.matrix_world@Vector(p) for p in ob.bound_box]
def cap_centre(ob,top):
    pts=bound_points(ob)
    z=(max if top else min)(p.z for p in pts)
    return sum((p for p in pts if abs(p.z-z)<.0001),Vector())/4
seat_centres=[cap_centre(ob,True) for ob in seats]
for tank in (front_unit,rear_unit):
    lower=[ob for ob in tank.children if ob.name.startswith('Lift and lock corner casting') and cap_centre(ob,False).z<load_z+.02]
    assert len(lower)==4
    for casting in lower:
        point=cap_centre(casting,False)
        closest=min(seat_centres,key=lambda c:(c-point).length)
        assert (closest-point).length<.001
        seat_centres.remove(closest)
assert not seat_centres
def world_extent(tank):
    return [tank.matrix_world@p for p in extents]
actual_gap=min(p.y for p in world_extent(rear_unit))-max(p.y for p in world_extent(front_unit))
assert abs(actual_gap-gap)<.001
back=max(p.y for p in bound_points(bpy.data.objects['Cab rear bulkhead']))
for angle in (0,pi/6,-pi/6):
    trailer.rotation_euler.z=angle
    bpy.context.view_layer.update()
    assert min(p.y for p in world_extent(front_unit))-back>.10
trailer.rotation_euler.z=0
bpy.context.view_layer.update()
print('Eight corner seats aligned; container gap in metres:',round(actual_gap,3))
def fit(target,offset,obs):
    cam=scene.camera
    cam.location=target+Vector(offset)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0
    bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted()
    pts=[inv@ob.matrix_world@Vector(p) for ob in obs if ob.type in ('MESH','CURVE') for p in ob.bound_box]
    xmin,xmax=min(p.x for p in pts),max(p.x for p in pts)
    ymin,ymax=min(p.y for p in pts),max(p.y for p in pts)
    aspect=scene.render.resolution_x/scene.render.resolution_y
    cam.data.ortho_scale=max((xmax-xmin)/.94,(ymax-ymin)*aspect/.90)
    cam.location+=cam.rotation_euler.to_matrix()@Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
scene.render.resolution_x=2000
scene.render.resolution_y=820
fit(tractor.matrix_world@Vector((0,8.1,1.8)),(25,-13,6.6),parts.objects)
from forward_deck import follow_service_sockets
follow_service_sockets(tractor,trailer)
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//../renders/gas-v5.png'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/gas-v5.blend'),compress=True)
bpy.ops.render.render(write_still=True)
