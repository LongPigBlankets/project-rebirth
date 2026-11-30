"""Build the damaged review variant from the approved regular pickup v3."""
from pathlib import Path
import math
import random
import runpy
import sys

import bpy
from mathutils import Vector

folder = Path(__file__).resolve().parent
approved = folder / 'builds' / 'pickup-regular-v3.blend'
bpy.ops.wm.open_mainfile(filepath=str(approved))
scene = bpy.context.scene
vehicle = bpy.data.collections['Pickup | regular']
vehicle.name = 'Pickup | damaged'
root = bpy.data.objects['Pickup_regular']
root.name = 'Pickup_damaged'
root['source_variant'] = approved.name
rng = random.Random(325)
camera = scene.camera
original_camera = camera.matrix_world.copy()

def find(prefix):
    return [obj for obj in vehicle.objects if obj.name.startswith(prefix)]

def one(prefix):
    objs = find(prefix)
    assert len(objs) == 1, prefix
    return objs[0]

def bounds(obj):
    coords = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return [(min(v[k] for v in coords), max(v[k] for v in coords)) for k in range(3)]

def new_obj(name, data, mat):
    obj = bpy.data.objects.new(name, data)
    vehicle.objects.link(obj)
    obj.parent = root
    data.materials.append(mat)
    return obj

def mesh(name, vertices, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    return new_obj(name, data, mat)

def line(name, points, radius, mat):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 2
    data.use_fill_caps = True
    spline = data.splines.new('POLY')
    spline.points.add(len(points)-1)
    for k,(point,xyz) in enumerate(zip(spline.points,points)):
        point.co = (*xyz,1)
        point.radius = 1-.65*k/(len(points)-1)
    return new_obj(name,data,mat)

def material(name, color, metal, rough):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return mat

def bell(v, centre, width):
    return math.exp(-((v-centre)/width)**2)

def smooth(a,b,x):
    t=min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)

def bonnet(p):
    x,y,z=p
    # Oblique compression folds run back from the leading edge, with an
    # outward kink and a lifted edge near the struck lamp. Hinge end stays put.
    zone=smooth(-.32,.43,x)*(1-smooth(-1.54,-.952,y))
    crease=x-.53-.22*(y+1.77)
    rise=(.085*bell(crease,0,.10)-.059*bell(crease,-.17,.105)
          +.052*bell(crease,.22,.066)-.029*bell(crease,.108,.059))
    lift=.064*smooth(.57,.84,x)*bell(y,-1.77,.40)
    # Short, broken creases fan across the front edge around the principal buckle.
    cross=y+1.89-.28*(x-.45)
    ripple=(.036*bell(cross,.026,.040)-.022*bell(cross,-.053,.052))*bell(x,.50,.30)
    rise+=ripple
    spread=.016*math.sin((y+2)*16)*bell(crease,.11,.28)
    delta=Vector((zone*spread,zone*.034*bell(y,-2.08,.32),zone*(rise+lift)))
    scar=zone*(.68*bell(crease,-.012,.032)+.52*bell(crease,.216,.024))*.91
    return delta,min(.96,scar+.55*bell(cross,.025,.016)*bell(x,.51,.27))

def wing(p):
    x,y,z=p
    zone=(1-smooth(-1.28,-.925,y))*smooth(.565,.79,x)
    # A broad dent behind the headlamp with two converging ridges around it.
    diagonal=z-(1.13+.23*(y+1.70))
    ridge=bell(diagonal,.008,.033)*bell(y,-1.65,.38)
    trough=bell(diagonal,-.082,.094)*bell(y,-1.69,.31)
    second=bell(z-(1.05-.38*(y+1.60)),0,.046)*bell(y,-1.39,.26)
    lip=smooth(-1.97,-1.84,y)*(1-smooth(-1.67,-1.49,y))
    corner=bell(y,-2.014,.126)
    dx=zone*(-.128*trough+.053*ridge-.068*second+.024*corner)
    dz=zone*(-.060*bell(y,-1.77,.27)*smooth(1.00,1.22,z)
             -.076*corner-.034*lip*bell(z,.83,.15)+.024*ridge)
    crumple=bell(y,-1.92,.105)*bell(z,1.015,.182)
    dx+=zone*.021*crumple*math.sin(36*(z-1.01)-10*(y+1.9))
    dy=zone*(.040*corner+.018*ridge)
    wear=zone*(.90*ridge+.52*second+.41*corner+.26*lip*bell(z,.88,.16))
    return Vector((dx,dy,dz)),wear

def bumper(p):
    x,y,z=p
    amount=smooth(.36,.95,x)
    twist=bell(x,.81,.105)
    return Vector((-.022*amount,.092*amount-.050*twist,
                   -.073*amount+.042*twist+.19*amount*(y+2.13))), .54*amount

def warp(obj, deform, resolution=0):
    if obj.type=='CURVE':
        for spline in obj.data.splines:
            for pt in spline.points:
                world=obj.matrix_world @ pt.co.xyz
                delta,_=deform(world)
                pt.co=(*(obj.matrix_world.inverted_safe() @ (world+delta)),pt.co.w)
        return
    if resolution:
        mod=obj.modifiers.new('Additional sheet metal vertices','SUBSURF')
        mod.subdivision_type='SIMPLE'
        mod.levels=resolution
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.shape_key_add(name='Unstruck panel')
    key=obj.shape_key_add(name='Corner impact')
    wear=obj.data.attributes.get('Enamel wear')
    inv=obj.matrix_world.inverted_safe()
    for vert in obj.data.vertices:
        world=obj.matrix_world @ vert.co
        delta,scuff=deform(world)
        key.data[vert.index].co=inv @ (world+delta)
        if wear and scuff:
            current=wear.data[vert.index].value
            wear.data[vert.index].value=min(.97,max(current,scuff))
    key.value=1
    obj.data.update()

warp(one('Crowned single-piece bonnet pressing'),bonnet,2)
for obj in find('Fine bonnet shut line'):
    if bounds(obj)[0][1]>0: warp(obj,bonnet)
for prefix in ('Pressed quarter with rolled arch','Rolled fender hem','Rolled upper wing shoulder','Wheelhouse return'):
    for obj in find(prefix):
        b=bounds(obj)
        if b[0][0]>.5 and b[1][1]<0:
            warp(obj,wing,2 if prefix.startswith('Pressed quarter') else 1)
for prefix in ('Deep wraparound chrome bumper','Bumper corner return','Bumper coach bolt'):
    for obj in find(prefix):
        warp(obj,bumper,2 if obj.name.startswith('Deep wrap') else 0)

# Trace details onto evaluated surfaces so they follow the pressed metal
# and the glazing, including the original slope and the compound curves.
bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
def surface_hit(obj, origin, direction):
    ev=obj.evaluated_get(graph)
    inv=ev.matrix_world.inverted_safe()
    hit,p,n,_=ev.ray_cast(inv@Vector(origin),inv.to_3x3()@Vector(direction))
    if not hit: return None
    return ev.matrix_world@p

rear=next(o for o in find('Pressed quarter with rolled arch') if bounds(o)[0][0]>.5 and bounds(o)[1][0]>0)
def rear_x(y,z):
    hit=surface_hit(rear,(1.4,y,z),(-1,0,0))
    assert hit is not None, (y,z)
    return hit.x

sheet=material('Brushed, weathered repair sheet',(.252,.230,.199),.72,.59)
tree=sheet.node_tree
bs=tree.nodes.get('Principled BSDF')
coord=tree.nodes.new('ShaderNodeTexCoord')
coord.object=root
noise=tree.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=26
noise.inputs['Detail'].default_value=5
tree.links.new(coord.outputs['Object'],noise.inputs[0])
ramp=tree.nodes.new('ShaderNodeValToRGB')
for el,col,pos in [(ramp.color_ramp.elements[0],(.167,.151,.13),.21),
                   (ramp.color_ramp.elements[1],(.325,.305,.282),.79)]:
    el.position=pos; el.color=(*col,1)
tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
tree.links.new(ramp.outputs[0],bs.inputs['Base Color'])
bump=tree.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.21
bump.inputs['Distance'].default_value=.0025
tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
tree.links.new(bump.outputs[0],bs.inputs['Normal'])
darksteel=material('Weathered fastener heads',(.133,.113,.085),.67,.51)

# Plate conforms under the fasteners, bridging the shallow swage in between.
def plate_point(u,v):
    y=2.075+.437*u-.009*(v-.5)
    z=.853+.384*v+.009*(u-.5)
    base=rear_x(y,z)
    # Soft, shallow hammer marks on the salvage sheet.
    waviness=.0016*math.sin(u*9+v*7)*math.sin(math.pi*u)*math.sin(math.pi*v)
    return Vector((base+.0055+waviness,y,z))
rows=23; cols=27
verts=[plate_point(i/(cols-1),j/(rows-1)) for j in range(rows) for i in range(cols)]
faces=[(j*cols+i,j*cols+i+1,(j+1)*cols+i+1,(j+1)*cols+i)
       for j in range(rows-1) for i in range(cols-1)]
patch=mesh('Bare steel rear quarter repair',verts,faces,sheet)
for f in patch.data.polygons: f.use_smooth=True
mod=patch.modifiers.new('Turned plate edge','SOLIDIFY'); mod.thickness=.004

def rivet(point):
    vs=[]; faces=[]
    for depth,rad in [(0,.011),(.003,.011),(.006,.0075),(.007,.002)]:
        vs.extend([(point.x+depth,point.y+rad*math.cos(i*math.tau/14),point.z+rad*math.sin(i*math.tau/14)) for i in range(14)])
    for j in range(3):
        faces.extend([(14*j+i,14*j+(i+1)%14,14*(j+1)+(i+1)%14,14*(j+1)+i) for i in range(14)])
    faces.append(tuple(range(42,56)))
    mesh('Domed repair rivet',vs,faces,darksteel)
for u,v in [(.054,.06),(.52,.055),(.952,.058),(.954,.50),(.948,.942),(.495,.948),(.052,.943),(.046,.51)]:
    rivet(plate_point(u,v))

# Star fracture centred low in the near corner of the laminated windscreen.
glass=one('Windscreen safety glass')
crackmat=material('Scattered light in cracked glass',(.38,.43,.44),.14,.36)
def glass_point(x,z):
    p=surface_hit(glass,(x,-2,z),(0,1,0))
    if p is not None: p.y-=.0014
    return p
cx=.616; cz=1.412
angles=[i*math.tau/16+rng.uniform(-.095,.095) for i in range(16)]
spokes=[]
for i,a in enumerate(angles):
    dx=math.cos(a); dz=.80*math.sin(a)
    length=rng.uniform(.12,.235) if dz>=0 else rng.uniform(.065,.141)
    points=[]
    for j in range(8):
        r=.002+length*j/7
        kink=rng.uniform(-.007,.007)*j/7
        p=glass_point(cx+r*dx-kink*dz,cz+r*dz+kink*dx)
        if p is None: break
        points.append(p)
    if len(points)>1:
        line('Laminated glass radial fracture',points,.00115 if i%4 else .00175,crackmat)
        if len(points)>5 and i%2:
            p=points[4]
            q=glass_point(p.x+.052*math.cos(a+.39),p.z+.050*math.sin(a+.39))
            if q is not None: line('Fine branching fracture',[p,q],.0010,crackmat)
    spokes.append((dx,dz))
for band,rad in enumerate([.014,.028,.047,.070,.099]):
    pts=[]
    for dx,dz in spokes:
        radius=rad*rng.uniform(.81,1.17)
        pts.append(glass_point(cx+radius*dx,cz+radius*dz))
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)]
        if p is not None and q is not None and rng.random()>(.06+.105*band):
            mid=glass_point((p.x+q.x)*.5+rng.uniform(-.002,.002),(p.z+q.z)*.5+.002)
            if mid is not None: line('Short glass cross fracture',[p,mid,q],.0010 if band>1 else .0015,crackmat)

# Narrow flakes stay on the work-hardened ridges. Trace them onto the
# deformed outer sheet, leaving most of the blue paint between the folds.
abrasion=material('Freshly abraded steel',(.371,.337,.279),.64,.50)
undercoat=material('Thin oxide at old paint breaks',(.165,.083,.039),.31,.72)
hood=one('Crowned single-piece bonnet pressing')
front=next(o for o in find('Pressed quarter with rolled arch') if bounds(o)[0][0]>.5 and bounds(o)[1][1]<0)
def add_flakes(name, obj, patches, longitudinal):
    buckets=[([],[]),([],[])]
    for u,v,length,width,slope in patches:
        points=[]
        for step,side in [(0,0),(.18,-.48),(.53,-.36),(.80,-.19),(1,0),(.66,.48),(.26,.32)]:
            a=u+length*step
            b=v+length*step*slope+width*side
            if longitudinal:
                origin=(b,a,1.72); direction=(0,0,-1)
            else:
                origin=(1.31,a,b); direction=(-1,0,0)
            p=surface_hit(obj,origin,direction)
            if p is None: break
            p-=Vector(direction)*.0014
            points.append(p)
        if len(points)==7:
            vs,fs=buckets[0 if rng.random()<.68 else 1]
            j=len(vs); vs.extend(points); fs.append(tuple(range(j,j+7)))
    for (vs,fs),mat in zip(buckets,(abrasion,undercoat)):
        if fs: mesh(name,vs,fs,mat)
hood_flakes=[]
for i in range(205):
    y=rng.uniform(-2.08,-1.46)
    centre=rng.choice([.53,.53,.75,.36])+.22*(y+1.77)
    x=centre+rng.gauss(0,.026)
    hood_flakes.append((y,x,rng.uniform(.006,.045),rng.uniform(.002,.009),rng.uniform(.06,.39)))
for i in range(92):
    x=rng.uniform(.14,.83)
    y=-1.88+.28*(x-.45)+rng.gauss(0,.014)
    hood_flakes.append((y,x,rng.uniform(.004,.015),rng.uniform(.002,.009),rng.uniform(1.1,2.6)))
add_flakes('Chipped bonnet fold highlights',hood,hood_flakes,True)
wing_flakes=[]
for i in range(210):
    y=rng.uniform(-2.035,-1.19)
    z=1.138+.23*(y+1.70)+rng.gauss(0,.020)
    wing_flakes.append((y,z,rng.uniform(.005,.033),rng.uniform(.002,.009),rng.uniform(.05,.44)))
add_flakes('Scuffs on crumpled wing',front,wing_flakes,False)
# Shallow horizontal scrape marks break the sheen on the salvaged quarter patch.
scratch=material('Scoured repair sheet',(.329,.299,.257),.63,.53)
vs=[]; fs=[]
for k in range(79):
    u=rng.uniform(.04,.87); v=rng.uniform(.07,.92)
    length=rng.uniform(.025,.134); slope=rng.uniform(-.03,.042)
    points=[]
    for du,dv in ((0,0),(length*.24,.002),(length,slope),(length*.59,slope*.58-.0007)):
        q=plate_point(u+du,v+dv); q.x+=.0019; points.append(q)
    start=len(vs); vs.extend(points); fs.append(tuple(range(start,start+4)))
mesh('Scouring on bare metal patch',vs,fs,scratch)
# A folded seam has a dark inner surface visible through the sprung bonnet gap.
inside=material('Inner wing in shadow',(.023,.025,.024),.35,.75)
vs=[]
for i in range(39):
    y=-2.055+1.10*i/38
    z=1.125+.193*(y+2.055)/1.10
    vs.extend([(.729,y,z-.036),(.797,y,z-.038),(.864,y,z-.094)])
mesh('Inner wing under damaged shut line',vs,[(3*i+j,3*i+j+1,3*i+3+j+1,3*i+3+j) for i in range(38) for j in range(2)],inside)

asset_name='pickup-damaged-v2'
if '--grille-pass' in sys.argv:
    runpy.run_path(str(folder/'damaged_grille.py'),init_globals=globals())
    asset_name='pickup-damaged-v3'

# Check that editing the panels has preserved the four hub pivots and studio view.
pivots=find('Front right wheel pivot')+find('Rear right wheel pivot')+find('Front left wheel pivot')+find('Rear left wheel pivot')
assert len(pivots)==4
assert abs(abs(pivots[0].location.y-pivots[1].location.y)-2.86)<.001
assert all(abs(o.location.z-.416)<.001 for o in pivots)
assert camera.matrix_world==original_camera
scene.render.filepath=f'//../renders/{asset_name}.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'builds'/f'{asset_name}.blend'))
scene.render.filepath=str(folder/'renders'/f'{asset_name}.png')
bpy.ops.render.render(write_still=True)
