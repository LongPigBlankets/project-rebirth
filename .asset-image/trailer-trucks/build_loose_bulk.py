"""Build the loose bulk tipper review model from the installed regular tractor."""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt, exp
import random
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

base = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(base.parents[1] / 'art_source/trailer_trucks/flatbed_regular.blend'))
scene = bpy.context.scene
parts = bpy.data.collections['Articulated truck | regular']
parts.name = 'Articulated truck | loose bulk'
tractor = bpy.data.objects['Tractor']
trailer = bpy.data.objects['Trailer | kingpin pivot']
root = bpy.data.objects['Flatbed_regular']
root.name = 'Loose_bulk_tipper'
root['cargo'] = 'loose_bulk'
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

rng=random.Random(1530)
parent,basis=trailer,frame
blue=material('Tipper | fleet blue enamel',(.055,.136,.282),.44,.51,.20)
rib=material('Formed rails | blue steel',(.072,.165,.314),.56,.49,.25)
navy=material('Lower rail | ink blue',(.034,.059,.087),.48,.52)
canvas=material('Cover | silver grey coated fabric',(.49,.52,.53),.11,.77,.09)
binding=material('Cover | graphite reinforced hems',(.085,.099,.106),.15,.69)
liner=material('Load box | oxidised scoured plate',(.195,.157,.124),.62,.56,.44)
black=material('Hydraulic cylinder | graphite',(.047,.050,.046),.62,.35,.22)
chrome=material('Ram stages | brushed steel',(.47,.49,.48),.82,.25)
pinmetal=material('Pivot pin | dull zinc',(.285,.267,.219),.72,.43)
rust=material('Ochre scratches',(.277,.176,.085),.34,.69)
iron=bpy.data.materials['Chassis | dark iron']
def weather(mat,amount):
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    underlying=bs.inputs['Base Color'].links[0].from_socket
    coord=next(n for n in nt.nodes if n.type=='TEX_COORD')
    scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(1.5,1.8,.64)
    nt.links.new(coord.outputs['Object'],scale.inputs[0])
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=29
    noise.inputs['Detail'].default_value=3.2
    nt.links.new(scale.outputs[0],noise.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=amount
    ramp.color_ramp.elements[1].position=amount+.055
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(underlying,mix.inputs[1]);mix.inputs[2].default_value=(.245,.146,.078,1)
    nt.links.new(ramp.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0025;bump.inputs['Strength'].default_value=.19
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
for m,t in ((blue,.64),(rib,.635),(liner,.60)): weather(m,t)

def empty(name,owner,origin,transform):
    ob=bpy.data.objects.new(name,None);parts.objects.link(ob)
    ob.parent=owner;ob.matrix_parent_inverse=transform;ob.location=origin
    ob.empty_display_size=.20
    return ob

def use(owner):
    global parent,basis
    bpy.context.view_layer.update()
    parent=owner;basis=owner.matrix_world.inverted()@tractor.matrix_world

def beam(name,a,b,w,h,m,bevel=.008):
    a,b=Vector(a),Vector(b);axis=(b-a).normalized()
    ref=Vector((1,0,0)) if abs(axis.x)<.9 else Vector((0,1,0))
    u=(ref-axis*ref.dot(axis)).normalized()*w/2
    v=axis.cross(u).normalized()*h/2
    return prism(name,[a-u-v,a+u-v,a+u+v,a-u+v],b-a,m,bevel)

def plate(name,outline,thickness,mat):
    # Consistent face winding, including the mirrored side cheek.
    outline=[Vector(p) for p in outline];thickness=Vector(thickness)
    if (outline[1]-outline[0]).cross(outline[2]-outline[1]).dot(thickness)<0:
        outline.reverse()
    return prism(name,outline,thickness,mat,.005)

def pin(name,x,y,z,length,r,mat):
    return tube(name,[(x-length/2,y,z),(x+length/2,y,z)],r,mat)

pivot=Vector((0,15.63,1.535))
bed=empty('Tipper body | rear trunnion',trailer,pivot,frame)
use(trailer)
box('Upright service coupling panel',(0,3.415,1.515),(.85,.080,.25),iron)
for y in (3.55,15.63):
    box('Hoist and trunnion crosshead',(0,y,1.39),(2.21,.25,.16),iron,.016)
for x in (-.86,.86):
    box('Fixed trunnion bracket',(x,pivot.y,1.465),(.14,.31,.25),iron,.018)
    pin('Main bronze pivot bush',x,pivot.y,pivot.z,.18,.105,pinmetal)
    pin('Trunnion | keeper washer',x+.093*(1 if x>0 else -1),pivot.y,pivot.z,.020,.070,chrome)
for y in (5.36,8.61,12.48,15.08):
    for x in (-.72,.72):
        box('Tipping frame support pad',(x,y,1.45),(.27,.31,.094),black)
use(bed)
z0,z1=1.565,3.895
x0,x1=1.085,1.290
f0,f1=4.12,3.06
r0,r1=15.76,15.84
def wall_x(z):
    return x0+(x1-x0)*(z-z0)/(z1-z0)
def front_y(z):
    return f0+(f1-f0)*(z-z0)/(z1-z0)
box('Wear floor',(0,(f0+r0)/2,z0+.021),(2*x0,r0-f0,.042),liner,.009)
for x in (-.72,.72):
    box('Body longitudinal subframe',(x,(f0+r0)/2,1.529),(.14,r0-f0,.072),iron)
    box('Body pivot eye',(x,pivot.y,1.53),(.17,.25,.14),iron,.015)
pin('Continuous rear hinge shaft',0,pivot.y,pivot.z,1.94,.063,chrome)
for side in (-1,1):
    rings=[(side*x0,f0,z0),(side*x0,r0,z0),(side*x1,r1,z1),(side*x1,f1,z1)]
    sidewall=plate('Flared sidewall | steel',rings,(-side*.028,0,0),blue)
    sidewall.data.materials.append(liner)
    for poly in sidewall.data.polygons:
        if poly.normal.x*side<-.8:poly.material_index=1
    beam('Rolled upper side lip',(side*x1,f1,z1),(side*x1,r1,z1),.115,.126,rib,.013)
    beam('Folded lower side sill',(side*x0,f0,z0+.045),(side*x0,r0,z0+.045),.114,.13,rib)
    waist=z0+.36
    for z in (z0+.09,waist):
        y0=front_y(z)
        beam('Lower rubbing rail',(side*(wall_x(z)+.022),y0+.02,z),(side*(wall_x(z)+.022),r0-.02,z),.074,.115,navy)
    for i in range(15):
        t=i/14
        lower=f0+.07+(r0-f0-.15)*t
        upper=max(f1+.07,min(r1-.10,f1+.07+(r1-f1-.17)*t))
        if i not in (0,14):
            upper=max(upper,lower-.24)
        middle=upper if i>1 else lower+(upper-lower)*.29
        # Each pressed channel has a broad kicked foot and a narrow upper spine.
        section=[(-.092,-.003),(-.092,.009),(-.073,.014),(-.057,.083),(.057,.083),(.073,.014),(.092,.009),(.092,-.003)]
        vertices=[]
        for z,y,depth in ((z0+.065,lower,.23),(waist+.08,middle,1),(z1-.055,upper,1)):
            vertices.extend((side*(wall_x(z)+d*depth),y+dy,z) for dy,d in section)
        faces=[tuple(reversed(range(8))),tuple(range(16,24))]
        for row in (0,8):
            faces.extend((row+j,row+(j+1)%8,row+(j+1)%8+8,row+j+8) for j in range(8))
        mesh('Pressed side channel with kicked foot',vertices,faces,rib,.004)
    # Sparse chipped paint streaks accumulate at the sill and the sloping front.
    vs=[];fs=[]
    for i in range(780):
        z=z0+.11+(z1-z0-.21)*rng.random()**2.7
        y=rng.uniform(front_y(z)+.06,r0-.06)
        dz=rng.uniform(.004,.033);dy=rng.uniform(.006,.055)
        tri=[(y,z),(y+dy*.65,z+dz*.5),(y+dy,z+dz),(y+dy*.49,z+dz*.82)]
        k=len(vs);vs.extend((side*(wall_x(h)+.0015),yy,h) for yy,h in tri);fs.append((k,k+1,k+2,k+3))
    mesh('Side paint abrasion',vs,fs,rust)
frontwall=plate('Sloped front bulkhead',[(-x0,f0,z0),(x0,f0,z0),(x1,f1,z1),(-x1,f1,z1)],(0,.037,0),blue)
beam('Front upper coping',(-x1,f1,z1),(x1,f1,z1),.127,.125,rib)
for x in (-.91,-.55,.55,.91):
    beam('Front pressed rib',(x,f0-.026,z0+.034),(x,f1-.020,z1-.05),.094,.088,rib)
for z in (2.54,3.49):
    y=front_y(z)-.046
    beam('Front reinforcing channel',(-1.04,y,z),(1.04,y,z),.098,.102,rib)

gate_at=Vector((0,15.845,z1-.008))
gate=empty('Tailgate | upper pivot',bed,gate_at,basis)
use(gate)
gateplate=plate('Top-hung tapered tailgate',[(-x0,r0,z0+.04),(x0,r0,z0+.04),(x1,r1,z1),(-x1,r1,z1)],(0,.040,0),blue)
for z in (z0+.11,2.2,3.03,z1-.038):
    t=(z-z0)/(z1-z0);xx=wall_x(z);y=r0+(r1-r0)*t+.055
    beam('Gate transverse channel',(-xx,y,z),(xx,y,z),.087,.078,rib)
# Paired pressed panels and the central stile share the top-hung tailgate.
for x in (-.54,.54):
    for z in (1.90,2.62,3.42):
        y=r0+(r1-r0)*(z-z0)/(z1-z0)
        box('Inset tailgate panel',(x,y+.045,z),(.85,.025,.47),blue,.016)
for x in (-1.00,0,1.00):
    beam('Gate pressed upright',(x,r0+.058,z0+.1),(x,r1+.058,z1-.04),.084,.11,rib)
for side in (-1,1):
    beam('Gate corner stile',(side*x0,r0+.043,z0+.045),(side*x1,r1+.040,z1-.035),.095,.10,rib)
    pin('Gate hinge barrel',side*.98,gate_at.y,gate_at.z,.25,.068,pinmetal)
    pin('Gate keeper roller',side*(x0+.055),r0+.023,z0+.16,.14,.06,pinmetal)
use(bed)
for side in (-1,1):
    for xx in (.795,1.155):
        box('Gate hinge lug',(side*xx,gate_at.y,gate_at.z-.058),(.081,.155,.19),rib,.021)
    pin('Gate hinge spindle',side*.98,gate_at.y,gate_at.z,.49,.037,chrome)
    for z in (1.72,2.65):
        xx=side*(wall_x(z)+.075)
        for y in (15.10,15.69):
            box('Tailgate linkage guide',(xx,y,z),(.11,.072,.091),rib)
        tube('Side closure linkage',[(xx,15.06,z),(xx,15.76,z)],.018,pinmetal)
    x=side*(x0+.058)
    plate('Forged lower gate latch',[(x,15.51,1.68),(x,15.59,1.64),(x,15.79,1.655),(x,15.86,1.748),(x,15.81,1.763),(x,15.76,1.708)],(side*.04,0,0),iron)
    pin('Latch pivot',x,15.585,1.682,.11,.035,chrome)

# Rear quarter ladder, with the bottom steps behind the last axle.
for y in (15.38,15.74):
    points=[(wall_x(z)+.19,y,z) for z in (1.53,2.55,3.76)]
    points.extend([(x1+.18,y,z1+.055),(x1+.06,y,z1+.09),(x1+.035,y,z1+.055)])
    tube('Blue ladder upright and return',points,.031,rib)
    for z in (1.63,2.64,3.66):
        tube('Ladder stand-off',[(wall_x(z),y,z),(wall_x(z)+.19,y,z)],.029,rib)
for i in range(8):
    z=1.59+.295*i
    tube('Rear quarter ladder rung',[(wall_x(z)+.19,y,z) for y in (15.38,15.74)],.023,pinmetal)
use(trailer)
for z in (.50,.79,1.09,1.37):
    box('Rear chassis access tread',(1.195,15.68,z),(.22,.34,.045),pinmetal,.011)
for y in (15.54,15.82):
    tube('Chassis step bracket',[(.93,y,1.38),(1.106,y,1.38),(1.106,y,.49)],.032,iron)
use(bed)

# Two bow covers on one continuous body. The aft cover is partly gathered.
rail_z=z1+.094
half_span=x1+.064
for side in (-1,1):
    x=side*half_span
    beam('Sliding bow track',(x,f1,rail_z-.052),(x,r1,rail_z-.052),.071,.065,navy)
def arch(y,extra=0):
    points=[]
    for k in range(33):
        angle=-pi/2+pi*k/32
        points.append((half_span*sin(angle),y,rail_z+(.405+extra)*max(0,cos(angle))))
    return points
def canopy(name,rows):
    verts=[]
    for y,rise in rows:
        verts.extend(arch(y,rise))
    faces=[(j*33+i,j*33+i+1,(j+1)*33+i+1,(j+1)*33+i) for j in range(len(rows)-1) for i in range(32)]
    ob=mesh(name,verts,faces,canvas)
    for face in ob.data.polygons: face.use_smooth=True
    thick=ob.modifiers.new('Coated fabric thickness','SOLIDIFY')
    thick.thickness=.009
    for side in (-1,1):
        x=side*half_span
        for j in range(len(rows)-1):
            y,rise=rows[j];end,endrise=rows[j+1]
            plate('Silver side valance',[(x,y,rail_z),(x,end,rail_z),(x,end,rail_z-.19+endrise*.26),(x,y,rail_z-.19+rise*.26)],(side*.008,0,0),canvas)
        tube('Valance bound edge',[(x,y,rail_z-.19+rise*.26) for y,rise in rows],.014,binding)
def bow(y,edge=False):
    tube('Transverse cover hem' if edge else 'Transverse welded seam',arch(y,.003),.022 if edge else .009,binding if edge else canvas)
    for side in (-1,1):
        box('Sliding bow guide shoe',(side*half_span,y,rail_z-.016),(.088,.121,.078),navy)
def deployed(start,end,count):
    rows=[]
    for i in range(count):
        left=start+(end-start)*i/count
        right=start+(end-start)*(i+1)/count
        rows.extend([(left,0),((left+right)/2,-.020)])
        bow(left,i==0)
    rows.append((end,0))
    bow(end,True)
    canopy('Deployed silver bow cover',rows)
deployed(f1+.045,9.37,8)
deployed(13.51,r1-.09,4)
folds=[]
for i in range(7):
    y=12.88+.105*i
    folds.append((y,0))
    if i<6:folds.append((y+.0525,-.112))
    bow(y,i==0)
canopy('Gathered aft cover pleats',folds)
for y in (f1+.046,r1-.091):
    outline=arch(y)+[(half_span,y,rail_z-.035),(-half_span,y,rail_z-.035)]
    plate('Arched end weather flap',outline,(0,.016,0),binding)

# Hoist follows both pins. Each telescopic section slides the same share
# of the change in eye-to-eye length, while retaining the retracted overlap.
low=Vector((0,3.55,1.51));high=Vector((0,3.08,3.37))
use(trailer)
a=empty('Hoist lower pin',trailer,low,basis)
for side in (-1,1):
    plate('Galvanised hoist cradle gusset',[(side*.38,3.43,1.53),(side*.38,3.65,1.54),(side*.38,4.16,1.34),(side*.38,3.43,1.34)],(side*.064,0,0),pinmetal)
    beam('Diagonal mounting cheek support',(side*.54,4.12,1.33),(side*.27,3.57,1.46),.095,.10,iron)
    pin('Lower trunnion cap',side*.316,low.y,low.z,.053,.087,pinmetal)
for x in (-.23,.23):
    box('Lower trunnion ear',(x,low.y,1.48),(.125,.36,.27),iron,.029)
pin('Lower hoist gudgeon',0,low.y,low.z,.59,.065,chrome)
for s in (-1,1):
    tube('Hydraulic supply hose',[(s*.52,4.05,1.41),(s*.46,3.80,1.45),(s*.36,3.59,1.59),(s*.29,3.52,1.66),(s*.15,3.50,1.70)],.018,black)
use(bed)
b=empty('Hoist upper pin',bed,high,basis)
for side in (-1,1):
    x=side*.203
    plate('Galvanised headboard clevis',[(x,front_y(3.70)+.02,3.70),(x,front_y(3.02)+.02,3.02),(x,high.y-.04,3.25),(x,high.y-.12,3.38)],(side*.078,0,0),pinmetal)
    beam('Splayed headboard stiffener',(side*.85,front_y(2.77)-.03,2.77),(side*.26,front_y(3.45)-.03,3.45),.10,.09,rib)
    pin('Headboard clevis keeper',side*.298,high.y,high.z,.046,.09,chrome)
pin('Upper hoist gudgeon',0,high.y,high.z,.615,.062,chrome)
aim=a.constraints.new('DAMPED_TRACK');aim.target=b;aim.track_axis='TRACK_Z'
parent,basis=a,Matrix.Identity(4)
closed=(high-low).length
tube('Lower hydraulic barrel',[(0,0,.06),(0,0,1.28)],.155,black)
for zz in (.13,1.21):
    tube('Cylinder gland collar',[(0,0,zz-.04),(0,0,zz+.04)],.181,pinmetal)
for i in range(1,5):
    start=1.24+(closed-1.24)*(i-1)/4
    end=1.24+(closed-1.24)*i/4
    radius=.153-i*.023
    stage=tube('Telescopic hoist stage',[(0,0,start-.93),(0,0,end)],radius,chrome if i>1 else black)
    driver=stage.driver_add('location',2).driver
    var=driver.variables.new();var.name='length';var.type='LOC_DIFF'
    var.targets[0].id=a;var.targets[1].id=b
    driver.expression=f'(length-{closed:.9f})*{i}/4'
# A truck in travel pose carries a single selectable load surface.
use(bed)
gravel=[material('Aggregate | '+str(i),col,.025,.91,.36) for i,col in enumerate([
    (.165,.157,.145),(.24,.238,.223),(.31,.30,.272),(.105,.11,.113),(.20,.185,.169),(.34,.337,.312)])]
def heap(x,y):
    return (2.98+.76*exp(-((x+.12)/.93)**2-((y-10.45)/2.68)**2)
            +.47*exp(-((x-.09)/.79)**2-((y-13.2)/1.47)**2)
            +.39*exp(-((x-.16)/.81)**2-((y-7.4)/1.63)**2)+.021*sin(11*x+3*y))
vs=[];fs=[];slots=[]
nx,ny=40,170
for j in range(ny+1):
    for i in range(nx+1):
        xx=-1.175+2.35*i/nx; yy=3.60+(15.72-3.60)*j/ny
        if i not in (0,nx):xx+=rng.uniform(-.017,.017)
        if j not in (0,ny):yy+=rng.uniform(-.023,.023)
        z=heap(xx,yy)+rng.uniform(-.026,.026)
        # Clip to the tapered bulkhead at the front edge.
        yy=max(yy,front_y(z)+.041)
        vs.append((xx,yy,z))
for j in range(ny):
    for i in range(nx):
        k=j*(nx+1)+i
        fs.extend([(k,k+1,k+nx+2),(k,k+nx+2,k+nx+1)]);slots.extend(rng.choices(range(5),k=2))
for i in range(15500):
    x=rng.uniform(-1.18,1.18); y=rng.uniform(3.59,15.7); z=heap(x,y)
    if y<front_y(z)+.09 or abs(x)>wall_x(z)-.08:continue
    size=rng.uniform(.011,.051);ang=rng.uniform(0,tau)
    k=len(vs); base_mat=rng.randrange(len(gravel))
    for t in range(5):
        aa=ang+t*tau/5
        radius=size*rng.uniform(.70,1.24)
        vs.append((x+radius*cos(aa),y+radius*1.18*sin(aa),z+rng.uniform(-.015,.008)))
    vs.append((x+size*.12,y+size*.15,z+size*rng.uniform(.56,1.1)))
    for j in range(5):
        fs.append((k+j,k+(j+1)%5,k+5));slots.append(base_mat)
load=mesh('Gravel | removable heaped aggregate',vs,fs,gravel[0])
for mat in gravel[1:]:load.data.materials.append(mat)
load.data.polygons.foreach_set('material_index',slots)
assert max(v[2] for v in vs)<z1
# Keep the crown and front corners clear of the cab through articulation.
cab=bpy.data.objects['Cab rear bulkhead']
back=max((cab.matrix_world@Vector(v)).y for v in cab.bound_box)
for angle in (0,-pi/6,pi/6):
    trailer.rotation_euler.z=angle
    bpy.context.view_layer.update()
    assert min((frontwall.matrix_world@v.co).y for v in frontwall.data.vertices)>back+.10
trailer.rotation_euler.z=0
assert len([o for o in parts.objects if o.type=='EMPTY' and o.name.endswith(' wheel')])==12
bpy.context.view_layer.update()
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
scene.render.resolution_x=2172
scene.render.resolution_y=790
fit(tractor.matrix_world@Vector((0,8,1.8)),(40,-20,8.0),parts.objects)
scene.render.filepath='//../renders/loose-bulk-v3.png'
from forward_deck import follow_service_sockets
follow_service_sockets(tractor,trailer)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/loose-bulk-v3.blend'),compress=True)
bpy.ops.render.render(write_still=True)
scene.render.resolution_x=1850
scene.render.resolution_y=900
fit(tractor.matrix_world@Vector((0,8,2)),(23,20,16),parts.objects)
scene.render.filepath=str(base/'renders/loose-bulk-v3-rear.png')
bpy.ops.render.render(write_still=True)
