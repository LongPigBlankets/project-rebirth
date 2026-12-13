"""Build the liquid tanker review model from the installed regular tractor."""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

base = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(base.parents[1] / 'art_source/trailer_trucks/flatbed_regular.blend'))
scene = bpy.context.scene
parts = bpy.data.collections['Articulated truck | regular']
parts.name = 'Articulated truck | liquid'
tractor = bpy.data.objects['Tractor']
trailer = bpy.data.objects['Trailer | kingpin pivot']
root = bpy.data.objects['Flatbed_regular']
root.name = 'Liquid_tanker'
root['cargo'] = 'liquid'
frame = trailer.matrix_world.inverted() @ tractor.matrix_world
for ob in list(trailer.children):
    if ob.name.startswith(('Weathered deck plank', 'Countersunk deck fixing', 'Fine deck grain',
                           'Lengthwise deck scoring', 'Elongated timber knot', 'Headboard',
                           'Lashing pocket', 'Welded lip', 'Bed perimeter upper rolled edge')):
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

alloy = material('Brushed road tanker aluminium', (.59,.58,.55), .77,.39,.075)
blue = material('Muted blue enamel identification stripe', (.052,.19,.29), .38,.42)
zinc = material('Walkway and supports | galvanised steel', (.34,.35,.34), .72,.44)
brushed = material('Draw latches and hatch dogs', (.50,.50,.47), .81,.31)
rubber = material('Road hose | black EPDM', (.030,.032,.031), .05,.65)
iron = bpy.data.materials['Chassis | dark iron']
amber = material('Butterfly lever | ochre enamel', (.60,.28,.038), .38,.48)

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

# A single shell runs continuously into two elliptical dished heads. The blue
# enamel is a band of faces on the barrel itself, with no floating overlay.
cx, cz = 1.28, 2.65
rz = 1.19
front, rear, dish = 3.38,15.46,.48
profile = []
for i in range(1,17):
    a=i*pi/32
    profile.append((front-dish*cos(a),sin(a)))
profile += [(rear,1)]
for i in range(1,16):
    a=i*pi/32
    profile.append((rear+dish*sin(a),cos(a)))
angles=sorted(set([tau*j/128 for j in range(128)]+[v%tau for a in (-.060,.094) for v in (a,pi-a)]))
n=len(angles)
vertices=[(cx*k*cos(a),y,cz+rz*k*sin(a)) for y,k in profile for a in angles]
faces=[]
painted=[]
for i in range(len(profile)-1):
    for j,a in enumerate(angles):
        nex=(j+1)%n
        faces.append((i*n+j,i*n+nex,(i+1)*n+nex,(i+1)*n+j))
        mid=(a+(angles[nex] if nex else tau))/2
        if i==15 and -.060 < sin(mid) < .094:
            painted.append(len(faces)-1)
for end,y,ring in [(0,front-dish,0),(1,rear+dish,len(profile)-1)]:
    pole=len(vertices)
    vertices.append((0,y,cz))
    for j in range(n):
        a,b=ring*n+j,ring*n+(j+1)%n
        faces.append((pole,b,a) if not end else (pole,a,b))
# Angular winding above points inward along the barrel.
shell=mesh('Oval cargo vessel | spun heads and continuous barrel',vertices,[tuple(reversed(f)) for f in faces],alloy)
shell.data.materials.append(blue)
for p in shell.data.polygons:
    p.use_smooth=True
for i in painted:
    shell.data.polygons[i].material_index=1

# Fine rolling grain runs down the sides of the formed sheet.
tree=alloy.node_tree
coords=next(n for n in tree.nodes if n.type=='TEX_COORD')
stretch=tree.nodes.new('ShaderNodeVectorMath')
stretch.operation='MULTIPLY'
stretch.inputs[1].default_value=(65,300,6)
tree.links.new(coords.outputs['Object'],stretch.inputs[0])
grain=tree.nodes.new('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value=1.5
tree.links.new(stretch.outputs[0],grain.inputs['Vector'])
finish=tree.nodes.new('ShaderNodeMapRange')
finish.inputs['To Min'].default_value=.30
finish.inputs['To Max'].default_value=.50
tree.links.new(grain.outputs['Fac'],finish.inputs[0])
tree.links.new(finish.outputs[0],tree.nodes.get('Principled BSDF').inputs['Roughness'])
for ob in trailer.children:
    if ob.name.startswith('Continuous steel rub rail'):
        for slot in ob.material_slots:
            slot.material=zinc

# Underframe adapter, front hose sockets and shaped cradles welded to the crossmembers.
for ob in trailer.children:
    if ob.name.startswith('Trailer air line coupling'): ob.location.z-=.15
for ob in tractor.children:
    if ob.name.startswith('Suspended coiled service hose'):
        for spline in ob.data.splines:
            for i,point in enumerate(spline.points): point.co.z-=.15*i/(len(spline.points)-1)
box('Air connection panel',(0,3.415,1.355),(.82,.080,.255),zinc)
for y in (3.75,7.12,9.85,12.25,15.15):
    box('Saddle bearer',(0,y,1.43),(2.47,.18,.095),zinc)
    # Split the cradle into two cheeks where the vessel bottom meets the bearer.
    for s in (-1,1):
        arc=[(s*(.31+i*.85/24),y-.058,cz-rz*sqrt(1-((.31+i*.85/24)/cx)**2)+.012) for i in range(25)]
        ring=[(s*.31,y-.058,1.475),(s*1.20,y-.058,1.475),(s*1.20,y-.058,arc[-1][2])]+arc[::-1]
        if s>0: ring.reverse()
        prism('Contoured tank saddle cheek',ring,(0,.116,0),zinc,.012)
        box('Saddle foot',(s*1.06,y,1.49),(.32,.28,.041),brushed)
        for dy in (-.10,.10):
            disc('Saddle bolt',s*1.13,y+dy,1.508,.023,.018,iron,6)

for y in (front,rear):
    tube('Flush head-to-shell weld',[(cx*1.001*cos(a*tau/128),y,cz+rz*1.001*sin(a*tau/128)) for a in range(129)],.007,alloy)

# Walkway on the near shoulder leaves both centreline hatches accessible.
walk_z = 3.865
for y in (4.08,5.9,7.9,9.9,11.9,13.9,15.24):
    for x in (.37,.68):
        foot=cz+rz*sqrt(1-(x/cx)**2)
        box('Walkway leg',(x,y,(foot+walk_z)/2),(.045,.048,walk_z-foot),zinc)
    box('Walkway cross bearer',(.525,y,walk_z-.012),(.42,.046,.03),zinc)
for x in (.32,.73):
    box('Walkway edge angle',(x,9.66,walk_z+.015),(.024,11.31,.044),zinc)
for k in range(8):
    box('Open grating longitudinal bar',(.35+k*.05,9.66,walk_z+.015),(.012,11.30,.026),zinc,.002)
for k in range(136):
    box('Anti-slip grating cross bar',(.525,4.01+k*.0835,walk_z+.026),(.39,.010,.012),zinc,.001)
# Low folding rail, with a landing gate left open at the rear ladder.
for y in (4.04,5.86,7.70,9.54,11.38,13.22,14.59):
    tube('Walkway folding stanchion',[(.715,y,walk_z+.035),(.715,y,4.065)],.014,brushed)
    box('Rail hinge shoe',(.715,y,walk_z+.044),(.057,.087,.048),zinc)
tube('Walkway guard tube',[(.715,4.04,3.98),(.715,4.04,4.028),(.715,4.077,4.065),(.715,14.55,4.065),(.715,14.59,4.025),(.715,14.59,3.98)],.019,brushed)

for y in (6.18,13.28):
    disc('Manway weld collar',0,y,3.79,.31,.098,zinc)
    disc('Manway gasket',0,y,3.882,.324,.020,rubber)
    disc('Manway lid',0,y,3.901,.324,.043,alloy)
    disc('Spun hatch crown',0,y,3.941,.267,.021,brushed)
    for j in range(8):
        a=tau*j/8
        x,yy=.307*cos(a),y+.307*sin(a)
        disc('Hatch clamp pivot',x,yy,3.887,.024,.081,zinc,12)
        disc('Manway hex dog',x,yy,3.961,.030,.021,brushed,6)
    tube('Hatch lifting handle',[(-.084,y,3.965),(-.084,y,4.002),(-.065,y,4.02),(.065,y,4.02),(.084,y,4.002),(.084,y,3.965)],.014,brushed)

# The rails wrap around the shoulder and terminate at the grate. Rungs
# follow that same curved climbing surface, with room for toes behind them.
def ladder_path(y):
    return [(1.32,y,1.42),(1.35,y,1.70),(1.398,y,2.50),(1.397,y,2.83),
            (1.359,y,3.10),(1.28,y,3.37),(1.13,y,3.63),(.95,y,3.855),
            (.83,y,3.995),(.77,y,4.045),(.73,y,4.045),(.69,y,4.01),(.69,y,3.89)]
for y in (14.69,15.15):
    tube('Rolled ladder stringer',ladder_path(y),.023,brushed)
    for z,x in ((1.48,1.327),(2.73,1.396),(3.52,1.194)):
        anchor=cx*sqrt(1-((z-cz)/rz)**2) if z>1.5 else 1.25
        tube('Ladder stand-off',[(anchor-.01,y,z),(x,y,z)],.018,zinc)
for z in (1.52,1.80,2.08,2.36,2.64,2.92,3.19,3.44,3.67,3.86):
    path=ladder_path(0)
    a,b=next((a,b) for a,b in zip(path,path[1:]) if a[2]<=z<=b[2])
    x=a[0]+(b[0]-a[0])*(z-a[2])/(b[2]-a[2])
    tube('Serrated ladder rung',[(x,14.69,z),(x,15.15,z)],.016,zinc)

# The locker and three capped lengths of hose hang behind the side guards.
box('Side hose and coupling locker',(.946,8.03,1.01),(.40,1.52,.55),zinc,.029)
for y in (7.67,8.39):
    box('Locker door seal',(1.151,y,1.011),(.014,.70,.481),rubber,.018)
    box('Folded locker door',(1.163,y,1.011),(.019,.687,.467),alloy,.017)
    box('Locker latch pocket',(1.176,y+.245,1.04),(.012,.077,.091),iron,.008)
    box('Paddle handle',(1.186,y+.245,1.04),(.015,.042,.053),brushed,.005)
for y in (9.03,10.12,11.12):
    box('Hose rack mounting strap',(1.035,y,1.014),(.23,.048,.60),zinc)
for z in (.835,1.006,1.177):
    tube('Stowed liquid transfer hose',[(1.056,8.90,z),(1.056,11.25,z)],.068,rubber)
    for k in range(73):
        y=8.98+k*.030
        tube('Spiral hose reinforcement',[(1.056+.068*cos(tau*j/16),y+.029*j/16,z+.068*sin(tau*j/16)) for j in range(17)],.0038,iron)
    for y in (8.88,11.22):
        tube('Hose end ferrule',[(1.056,y,z),(1.056,y+.075,z)],.077,brushed)

# Product outlet on the front head, with a valve low enough to reach.
outlet_before=set(trailer.children)
tube('Lower discharge neck',[(.36,3.59,1.91),(.36,3.53,1.87),(.36,3.46,1.87)],.072,alloy)
tube('Discharge flange',[(.36,3.49,1.87),(.36,3.445,1.87)],.11,zinc)
tube('Capped front discharge',[(.36,3.45,1.87),(.36,3.33,1.87)],.074,iron)
tube('Valve stem',[(.36,3.40,1.91),(.36,3.40,2.01)],.022,brushed)
tube('Butterfly valve lever',[(.36,3.40,2.012),(.52,3.40,2.012)],.017,amber)

for fitting in set(trailer.children)-outlet_before:
    fitting.location.y-=.50
bpy.context.view_layer.update()
assert len([ob for ob in parts.objects if ob.type=='EMPTY' and ob.name.endswith(' wheel')])==12
# Turn the trailer on its existing kingpin and measure the closest forward
# extent of the vessel against the back plane of the rigid approved cab.
cab=bpy.data.objects['Cab rear bulkhead']
back=max((cab.matrix_world@Vector(p)).y for p in cab.bound_box)
for angle in (0,pi/6,-pi/6):
    trailer.rotation_euler.z=angle
    bpy.context.view_layer.update()
    clearance=min((shell.matrix_world@v.co).y for v in shell.data.vertices)-back
    assert clearance>.12, clearance
    print('Tank clearance to cab back plane',round(angle*180/pi),round(clearance,3))
trailer.rotation_euler.z=0
bpy.context.view_layer.update()
# Keep the reference angle, widen the frame slightly for the new crown.
cam=scene.camera
focus=Vector((0,4,2))
cam.location=focus+Vector((83,-58,3.8))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
points=[ob.matrix_world@Vector(p) for ob in parts.objects if ob.type in {'MESH','CURVE'} for p in ob.bound_box]
for _ in range(2):
    coord=[world_to_camera_view(scene,cam,p) for p in points]
    x0,x1=min(p.x for p in coord),max(p.x for p in coord)
    y0,y1=min(p.y for p in coord),max(p.y for p in coord)
    cam.data.shift_x+=(x0+x1)/2-.5
    cam.data.shift_y+=((y0+y1)/2-.5)*scene.render.resolution_y/scene.render.resolution_x
    cam.data.lens*=min(.966/(x1-x0),.91/(y1-y0))
    bpy.context.view_layer.update()
scene.render.filepath='//../renders/liquid-v2.png'
from forward_deck import follow_service_sockets
follow_service_sockets(tractor,trailer)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/liquid-v2.blend'),compress=True)
bpy.ops.render.render(write_still=True)
