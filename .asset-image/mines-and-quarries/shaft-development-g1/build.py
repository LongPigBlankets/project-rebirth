"""Shaft Development G1. Build in background Blender; shared geometry in four review scenes."""
from pathlib import Path
import ast
import json
import math
import random

import bpy
from mathutils import Vector, noise

base=Path(__file__).resolve().parent
repo=base.parents[2]
mine=base.parent
rng=random.Random(816)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat=bpy.context.scene
flat.name='01 | Flat ground'
hill=bpy.data.scenes.new('02 | Hillside')
cut=bpy.data.scenes.new('03 | Shaft cutaway')
detail=bpy.data.scenes.new('04 | First landing')
junction=bpy.data.scenes.new('05 | Cart tipping at pit transfer')
scenes=(flat,hill,cut,detail,junction)
for sc in scenes: sc.unit_settings.system='METRIC'

def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','setup empty finish box mesh rod line loft slab')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface light camera')
steel=surface('Forged black iron',[(.025,.026,.023),(.075,.074,.062),(.152,.111,.071)],6,.55,.54)
iron=surface('Oiled fasteners',[(.09,.09,.08),(.22,.20,.16)],8,.65,.43)
stone=surface('Grey concrete with aggregate',[(.18,.17,.15),(.34,.32,.27),(.42,.40,.35)],10)
mortar=surface('Mortar bed',[(.115,.104,.09),(.23,.22,.18)],13)
brick=[surface('Reclaimed brick '+str(i),[(.16*k,.052*k,.031*k),(.35*k,.145*k,.076*k)],8) for i,k in enumerate((.74,.87,1,1.2))]
wood={}
for axis in range(3):
    for i,k in enumerate((.76,.90,1.,1.18)):
        grain=[11,11,11];grain[axis]=.6
        wood[axis,i]=surface('Sawn oak %d.%d'%(axis,i),[(.084*k,.059*k,.039*k),(.238*k,.166*k,.101*k),(.36*k,.276*k,.192*k)],4,0,.83,tuple(grain))
sage=surface('Miners green enamel',[(.023,.055,.048),(.055,.115,.089)],5,.23,.57)
ivory=material('Signwriting | warm ivory',(.83,.70,.45),.54,.12)
earth=surface('Gravel and mine spoil',[(.126,.108,.08),(.29,.25,.18),(.43,.38,.30)],10)
rockmat=surface('Laminated host rock',[(.07,.065,.056),(.177,.16,.13),(.32,.29,.24)],4,axes=(1.8,1.8,6))
grass=surface('Thin hillside sod',[(.066,.067,.037),(.14,.153,.071),(.245,.225,.125)],5)
gold=material('Guarded lamp glass',(.84,.51,.16),.41)
bs=gold.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(1,.56,.18,1);bs.inputs['Emission Strength'].default_value=2.4
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(mine/'mine-control-g2/build.py','girder masonry')
core=collection('Shaft | permanent works',*scenes)
skin=collection('Shaft | foreground lining removed for section',flat,hill,junction)
core.asset_mark();asset=collection('Shaft Development G1 | complete module')
asset.children.link(core);asset.children.link(skin);asset.asset_mark()
asset.asset_data.description='5 × 5 m collar, manway, gated first landing and crosscut. Guided ore cart cage and removable east cart transfer siding.'
coll=core;group=None
def timber(name,loc,dims,edge=.012):
    axis=max(range(3),key=lambda i:dims[i])
    return box(name,loc,dims,wood[axis,rng.randrange(4)],edge)
def timber_brace(name,a,b,w=.13,d=.14):
    return girder(name,a,b,w,d,wood[2,1])
def bolt(p,normal,r=.025):
    p=Vector(p);n=Vector(normal)
    rod('Domed washer',p,p+n*.009,r*1.43,steel,12,.001)
    rod('Forged bolt head',p+n*.009,p+n*.028,r,iron,6,.002)
def deck(name,xa,xb,ya,yb,z,width=.185):
    count=math.ceil((xb-xa)/width);pitch=(xb-xa)/count
    for j in range(count):
        x=xa+(j+.5)*pitch
        timber(name,(x,(ya+yb)/2,z-.05),(pitch-.009,yb-ya,.10),.005)
        for y in (ya+.066,yb-.066):
            rod('Deck spike',(x,y,z),(x,y,z+.004),.010,iron,8,0)
def rail(a,b,z,base_z=None):
    if base_z is None: base_z=z
    length=(Vector(b)-Vector(a)).length
    steps=math.ceil(length/1.34)
    for j in range(steps+1):
        x,y=Vector(a).lerp(Vector(b),j/steps)
        box('Bolted rail foot',(x,y,base_z+.018),(.135,.135,.036),steel,.004)
        rod('Guardrail post',(x,y,base_z+.02),(x,y,z+.97),.031,steel,16)
        for h in (.5,.94):
            rod('Pipe clamp',(x,y,z+h-.023),(x,y,z+h+.023),.043,iron,12)
    for h in (.50,.94):
        rod('Guard tube',(*a,z+h),(*b,z+h),.025,steel,16)
def gate(name,hinge,width,angle):
    """Leaf swings around a vertical hinge; local +X points to the latch."""
    global group
    x,y,z=hinge
    for xx in (x-.054,x+width+.057):
        box('Gate foot',(xx,y,z+.015),(.132,.14,.03),steel,.003)
        box('Gate post',(xx,y,z+.49),(.077,.083,.98),steel)
    g=empty(name);g.location=hinge;group=g
    for zz in (.13,.87):
        box('Gate rail',(width/2,0,zz),(width,.047,.053),steel,.006)
    for j in range(7):
        xx=.025+(width-.05)*j/6
        rod('Gate picket',(xx,0,.13),(xx,0,.875),.015,steel)
    girder('Diagonal gate brace',(.03,.012,.15),(width-.035,.012,.85),.035,.03,steel)
    for zz in (.23,.75):
        box('Strap hinge',(width*.16,-.026,zz),(width*.32,.027,.046),iron,.004)
        rod('Hinge knuckle',(0,0,zz-.046),(0,0,zz+.046),.035,iron)
    box('Lift latch',(width-.056,-.034,.8),(.118,.04,.042),iron)
    group=None
    g.rotation_euler.z=0;g.keyframe_insert(data_path='rotation_euler',frame=1)
    g.rotation_euler.z=math.radians(angle);g.keyframe_insert(data_path='rotation_euler',frame=31)
    return g

# Deck over an actual aperture. Four strip foundations leave both compartments open.
for a,b in ((-2.5,-1.49),(1.31,2.5)):
    box('Strip foundation',((a+b)/2,0,-.15),(b-a,4.50,.48),stone)
for y in (-1.66,1.746):
    box('Collar cross footing',(-.09,y,-.15),(2.82,1.01,.48),stone)
for y in (-1.54,1.62):
    masonry('Brick bearing across deck','X',y,-2.29,2.29,.07,.30,.36,brick,.255,.076)
for x in (-1.73,1.59):
    masonry('Lateral brick bearing','Y',x,-1.33,1.40,.07,.30,.28,brick,.255,.076)
deck('West side deck',-2.30,-1.45,-1.80,1.98,.42)
deck('East side deck',1.29,2.30,-1.80,1.98,.42)
deck('Front approach deck',-1.45,1.29,-1.80,-1.10,.42)
deck('Rear ladder approach',-1.45,1.29,1.12,1.98,.42)
for j in range(3):
    y=-2.39+j*.235;h=.14*(j+1)
    box('Entrance step',(-.92,y,h/2),(1.08,.216,h),stone,.018)

# Split shaft. Continuous posts, horizontal lagging, iron fishplates and bearing straps.
bottom=-5.10;floor_z=-3.53
for x in (-1.49,-.25,1.30):
    for y in (-1.075,1.116):
        coll=skin if y<0 and x<-.3 else core
        timber('Longitudinal collar post',(x,y,(bottom+.64)/2),(.15,.17,.64-bottom))
        for z in (.52,-1.35,-3.37):
            box('Iron collar strap',(x,y,z),(.166,.185,.122),steel,.005)
            bolt((x,y-.095,z),(0,-1,0),.019)
coll=core
for j in range(25):
    z=bottom+.113+j*.222
    if z>.36: break
    timber('Back wall lagging',(-.095,1.216,z),(2.97,.126,.215))
    if floor_z-.12 < z < floor_z+1.55:
        for ya,yb in ((-1.113,-.55),(.55,1.157)):
            timber('East lining beside goods door',(1.386,(ya+yb)/2,z),(.122,yb-ya,.215))
    else: timber('East wall lagging',(1.386,.022,z),(.122,2.27,.215))
    coll=skin
    timber('West wall lagging',(-1.563,.022,z),(.122,2.27,.215))
    # Keep a real, head-height portal in the front wall of the ladder compartment.
    if not floor_z<z+.108 or z-.108>floor_z+2.05:
        timber('Manway front lining',(-.875,-1.172,z),(1.20,.114,.215))
    timber('Lift front lining',(.525,-1.172,z),(1.55,.114,.215))
    coll=core
for x in (-1.49,-.25,1.30):
    timber('Strapped long collar cap',(x,.025,.522),(.155,2.38,.21))
    for y in (-.82,.08,.96):
        box('Folded iron keeper',(x,y,.629),(.174,.132,.018),steel,.003)
        bolt((x,y,.639),(0,0,1),.020)
for y in (-1.075,1.116):
    # North cap has a break at the ladder so a worker steps straight between its stiles.
    left=-1.48 if y<0 else -.26
    timber('Transverse collar sill',((left+1.30)/2,y,.515),(1.30-left,.16,.19))
for z in (-4.68,-2.65,-.73,.17):
    timber('Back set crossbeam',(-.105,1.058,z),(2.88,.108,.145))
    if not floor_z-.12 < z < floor_z+1.55: timber('East set wale',(1.249,.018,z),(.10,2.17,.145))
for z in (-4.68,-2.65,-.73):
    coll=skin
    timber('West set wale',(-1.441,.018,z),(.10,2.17,.145))
coll=core

# Fixed separator along the hoist side of the walking compartment.
for z in (-4.71,-2.96,-1.74,-.46):
    timber('Partition girt',(-.25,.02,z),(.092,2.12,.115))
for j in range(9):
    y=-.95+j*.245
    box('Partition slat',(-.25,y,-2.15),(.064,.088,5.25),wood[2,j%4],.004)
# Surface perimeter including an entrance, and edge protection on three sides of the shaft.
rail((-2.20,-1.67),(-1.53,-1.67),.42)
rail((-.35,-1.67),(2.19,-1.67),.42)
rail((-2.20,-1.58),(-2.20,1.87),.42)
rail((2.19,-1.58),(2.19,-.62),.42)
rail((2.19,.62),(2.19,1.87),.42)
rail((-2.13,1.88),(2.11,1.88),.42)
gate('Surface entrance gate',(-1.45,-1.44,.42),1.027,-84)
rail((-.25,-.96),(-.25,.98),.62)
rail((-.15,1.13),(1.23,1.13),.62)
# Hinged service panels at the lift opening allow the future winding module to unload.
rail((1.30,-.96),(1.30,-.61),.62)
rail((1.30,.61),(1.30,1.0),.62)
rail((-.16,-1.08),(1.22,-1.08),.62)
rail((-1.493,-.98),(-1.493,.98),.62)
rail((-1.40,-1.075),(-.35,-1.075),.62)

# Ladder faces north. Climb through the stiles onto the north deck; at the foot step
# straight back south onto the landing, through its gate and into the crosscut.
ladder_x=-.88;ladder_y=.835
for x in (ladder_x-.285,ladder_x+.285):
    box('Iron ladder stile',(x,ladder_y,(floor_z+.54)/2),(.050,.06,.54-floor_z),steel,.008)
    pts=[(x,ladder_y,.48),(x,ladder_y,1.22)]
    for i in range(13):
        a=math.pi*i/12
        pts.append((x,ladder_y+.134*(1-math.cos(a)),1.22+.134*math.sin(a)))
    pts.append((x,ladder_y+.268,.43))
    line('Step-through handhold',pts,.026,iron)
    for z in (-3.22,-2.11,-.93,.18):
        box('Ladder standoff',(x,1.015,z),(.048,.31,.046),steel,.004)
for j in range(14):
    z=floor_z+.18+j*.286
    rod('Ladder rung',(ladder_x-.287,ladder_y,z),(ladder_x+.287,ladder_y,z),.023,iron,16,.002)
for j in range(5):
    box('Top step-through grate bar',(ladder_x,.874+j*.05,.407),(.507,.029,.026),iron,.002)
deck('First landing and crosscut floor',-1.48,-.27,-2.49,1.11,floor_z,.145)
timber('Landing wall ledger',(-1.487,-.70,floor_z-.66),(.133,3.57,.18))
for y in (-2.30,-1.10,-.12,.91):
    timber('Landing bearer',(-.87,y,floor_z-.18),(1.28,.147,.16))
    timber_brace('Landing cantilever knee',(-1.48,y,floor_z-.67),(-.78,y,floor_z-.22))
# The landing ends against the partition; all of it lies west of the bucket compartment.
lower_gate=gate('Landing gate | swings toward crosscut',(-1.402,-.50,floor_z),.995,-85)
for y in (-1.08,-2.38):
    for x in (-1.49,-.256):
        coll=skin if y<-1.6 and x<-1 else core
        timber('Crosscut jamb',(x,y,floor_z+1.005),(.133,.142,2.01))
    coll=core if y> -1.6 else skin
    timber('Crosscut lintel',(-.873,y,floor_z+2.073),(1.38,.16,.145))
coll=core
for j in range(10):
    y=-2.415+j*.137
    coll=skin
    timber('Crosscut roof lagging',(-.875,y,floor_z+2.20),(1.38,.132,.103))
    coll=core
    timber('Crosscut east lagging',(-.185,y,floor_z+1.02),(.08,.131,2.20))
    coll=skin
    timber('Crosscut west lagging',(-1.56,y,floor_z+1.02),(.08,.131,2.20))
coll=core
# Two guarded work lamps against the wall; routed cable follows the timbering.
def lamp(x,y,z):
    box('Lamp backplate',(x,y+.048,z),(.151,.055,.26),steel,.008)
    rod('Amber lamp lens',(x,y,z-.083),(x,y,z+.081),.051,gold,20)
    for h in (-.099,.095):
        rod('Cast lamp end',(x,y,z+h-.015),(x,y,z+h+.016),.069,iron,20)
    for j in range(6):
        a=math.tau*j/6;dx=.060*math.cos(a);dy=.060*math.sin(a)
        rod('Lamp cage',(x+dx,y+dy,z-.090),(x+dx,y+dy,z+.095),.005,steel)
lamp(-1.31,1.054,-1.98)
lamp(-.38,-1.19,-1.75)
line('Protected lamp conduit',[(-1.32,1.12,.27),(-1.32,1.12,-1.98)],.012,steel)

# Enamel sign by the public entrance, painted icon and legible letters on the approach side.
for x in (-.186,.615):
    timber('Mine sign standard',(x,-1.742,.96),(.071,.077,1.13))
box('Mine sign enamel rim',(.215,-1.794,1.25),(.975,.060,.435),ivory,.022)
box('Green enamel face',(.215,-1.83,1.25),(.951,.023,.409),sage,.016)
def signtext(value,x,z,size):
    data=bpy.data.curves.new(value,'FONT');data.body=value;data.align_x='CENTER';data.align_y='CENTER';data.size=size;data.extrude=.0007
    ob=bpy.data.objects.new(value,data);setup(ob,value,ivory);ob.location=(x,-1.844,z);ob.rotation_euler.x=math.pi/2
signtext('MINE',.37,1.29,.166);signtext('SHAFT 01',.37,1.16,.069)
for pts in [[(-.158,1.14),(.016,1.35)],[(-.183,1.32),(.005,1.14)],[(-.052,1.36),(-.014,1.37),(.043,1.35),(.087,1.31)]]:
    line('Painted crossed tools',[(x,-1.846,z) for x,z in pts],.008,ivory)
slab('Shovel emblem',[(-.211,-1.846,1.34),(-.187,-1.846,1.366),(-.137,-1.846,1.329),(-.154,-1.846,1.30),(-.176,-1.846,1.30)],(0,-.003,0),ivory)
for x in (-.235,.664):
    for z in (1.077,1.425): bolt((x,-1.843,z),(0,-1,0),.008)
exec(compile((base/'cart-transfer.py').read_text(),str(base/'cart-transfer.py'),'exec'))
# The design envelope is measured independently of terrain, cameras and section scenery.
bpy.context.window.scene=flat
def world_extents(obj):
    pts=[obj.matrix_world@Vector(p) for p in obj.bound_box]
    return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
def overlaps(a,b,lo,hi):
    return all(a[i]<hi[i]-.001 and b[i]>lo[i]+.001 for i in range(3))
bucket_min=(.025,-.70,bottom-.05);bucket_max=(1.115,.70,1.65)
walk_min=(-1.28,-2.49,floor_z+.035);walk_max=(-.49,.58,floor_z+1.93)
objects=[o for col in (core,skin) for o in col.objects if o.type in ('CURVE','MESH','FONT')]
for frame in (1,31):
    flat.frame_set(frame)
    for ob in objects:
        lo,hi=world_extents(ob)
        assert lo[0]>=-2.501 and hi[0]<=2.501 and lo[1]>=-2.501 and hi[1]<=2.501, (ob.name,lo,hi)
        assert not overlaps(lo,hi,bucket_min,bucket_max), ('Lift clearance',ob.name)
        if frame==31: assert not overlaps(lo,hi,walk_min,walk_max),('Open travel path',ob.name,lo,hi)
leaf=list(lower_gate.children)
for f in range(1,32):
    flat.frame_set(f)
    for ob in leaf:
        lo,hi=world_extents(ob)
        assert hi[0]<bucket_min[0],('Gate sweeps into lift',f,ob.name)
flat.frame_set(1)
# Terrain surrounds the excavation. Flat/hillside are reviews of the same 5 m square.
def land(x,y,hillsite):
    outer=max(abs(x)-2.50,abs(y)-2.50,0)
    relief=min(outer,1)
    n=noise.noise_vector(Vector((x*.82,y*.82,1.48))).x
    h=-.015+.060*n*relief
    if hillsite:
        # A diagonal hill crosses the site. A level worker approach is cut in
        # from the southeast; masonry under the apron is exposed downhill.
        h=min(1.90,max(-.82,(y*.37-x*.28+.04)))
        cut_edge=max(y-2.00,-x-2.34)
        if h>0: h*=max(0,min(1,cut_edge/.80))
        walk=max(0,1-max(0,abs(x+.92)-.54)*1.8)
        if y<-1.25: h=max(h,-.28*max(0,-2.49-y)-.72*(1-walk))
        h+=.056*n*relief
    return h
for sc,hillsite in ((flat,False),(hill,True)):
    coll=collection('Review earth | '+sc.name,sc);group=None
    if hillsite:
        for x in (-2.26,1.54,2.20):
            for y in (-1.83,-.55,.74):
                h=land(x,y,True)
                if h>=-.19: continue
                box('Stepped rock-bound concrete foot',(x,y,h+.037),(.48,.49,.156),stone,.014)
                masonry('Exposed downhill pier','X',y,x-.20,x+.20,h+.10,.09,.35,brick,.205,.076)
    # Include ring breakpoints in the grid: the surface never covers the opening.
    xs=sorted(set([i*.2 for i in range(-48,49)]+[-1.61,1.47]))
    ys=sorted(set([i*.2 for i in range(-48,49)]+[-1.28,1.31]))
    vs=[(x,y,land(x,y,hillsite)) for y in ys for x in xs];fs=[];indices=[]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            x=(xs[i]+xs[i+1])/2;y=(ys[j]+ys[j+1])/2
            if -1.61<x<1.47 and -1.28<y<1.31: continue
            k=j*len(xs)+i
            fs.append((k,k+1,k+1+len(xs),k+len(xs)))
            indices.append(0)
    ob=mesh('Terrain around open excavation',vs,fs,earth);ob.data.materials.append(grass)
    for poly in ob.data.polygons: poly.use_smooth=True
    if hillsite:
        # Blend turf into the mineral cut across vertices, without a grid-shaped boundary.
        turf=earth.copy();turf.name='Mixed quarry gravel and hillside turf';nt=turf.node_tree
        attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Turf'
        bs=nt.nodes.get('Principled BSDF');base_socket=bs.inputs['Base Color']
        original=base_socket.links[0].from_socket;blend=nt.nodes.new('ShaderNodeMixRGB')
        nt.links.new(original,blend.inputs[1]);blend.inputs[2].default_value=(.12,.143,.077,1)
        nt.links.new(attr.outputs['Fac'],blend.inputs[0]);nt.links.new(blend.outputs[0],base_socket)
        ob.data.materials[0]=turf
        colors=ob.data.attributes.new('Turf','FLOAT','POINT')
        for v in ob.data.vertices:
            x,y,z=v.co
            val=noise.noise_vector(Vector((x*.9,y*.9,1.1))).x
            colors.data[v.index].value=max(0,min(.95,(z-.55)*1.12+.34*val))
    for xa,xb,ya,yb in ((-9.6,9.6,-9.6,-9.6),(-9.6,9.6,9.6,9.6),(-9.6,-9.6,-9.6,9.6),(9.6,9.6,-9.6,9.6)):
        vs=[];fs=[]
        for j in range(61):
            t=j/60;x=xa+(xb-xa)*t;y=ya+(yb-ya)*t
            vs.extend([(x,y,bottom-.20),(x,y,land(x,y,hillsite))])
            if j: fs.append((2*j-2,2*j-1,2*j+1,2*j))
        mesh('Soil section',vs,fs,rockmat)
    def pebble(x,y,r):
        z=land(x,y,hillsite)
        pts=[(x,y,z+r*.48)]
        for j in range(6):
            a=math.tau*j/6;q=r*rng.uniform(.70,1.08)
            pts.append((x+q*math.cos(a),y+q*.7*math.sin(a),z+r*rng.uniform(-.09,.12)))
        return mesh('Angular gravel',pts,[(0,j+1,(j+1)%6+1) for j in range(6)],rockmat)
    for j in range(210):
        x=rng.uniform(-4.7,4.7);y=rng.uniform(-4.4,4.4)
        if abs(x)>2.52 or abs(y)>2.53: pebble(x,y,rng.uniform(.029,.14))
# Retained rock cheeks in the section leave both the lift and the crosscut visibly open.
coll=collection('Review | geological section',cut,detail);group=None
def section_rock(name,xa,xb,ya,yb,z0,z1):
    # Horizontally bedded, slightly irregular cut rock reveals actual shaft depth.
    vs=[];fs=[]
    for side in range(4):
        corners=((xa,ya),(xb,ya),(xb,yb),(xa,yb))
        a=Vector(corners[side]);b=Vector(corners[(side+1)%4])
        start=len(vs);segments=12;levels=36
        for j in range(levels+1):
            for i in range(segments+1):
                x,y=a.lerp(b,i/segments);z=z0+(z1-z0)*j/levels
                k=noise.noise_vector(Vector((x*1.4,y*1.6,z*3.8)))
                vs.append((x+.087*k.x,y+.079*k.y,z+.041*k.z))
                q=start+j*(segments+1)+i
                if j and i: fs.extend(((q-segments-2,q-segments-1,q),(q-segments-2,q,q-1)))
    mesh(name,vs,fs,rockmat)
section_rock('Back rock shoulder',-2.02,1.90,1.31,1.70,bottom-.10,-.1)
section_rock('East rock below goods drift',1.47,1.93,-1.30,1.34,bottom-.10,floor_z-.18)
section_rock('East rock above goods drift',1.47,1.93,-1.30,1.34,floor_z+1.60,-.1)
section_rock('East rock beside drift',1.47,1.93,.61,1.34,floor_z-.18,floor_z+1.60)
exec(compile((base/'pit-siding.py').read_text(),str(base/'pit-siding.py'),'exec'))
# Studio cameras; extra detail view is for checking the gate clearance at the first landing.
for sc,key,target,offset,scale in [
    (flat,'flat',(.02,-.03,.92),(4.5,-8,5.3),8.45),
    (hill,'hillside',(-.05,.15,.82),(5.5,-7.8,3.6),9.3),
    (cut,'cutaway',(-.08,.06,-.93),(.7,-10.6,2.0),10.1),
    (junction,'pit-handoff',(2.9,0,.85),(1.6,-9,6),5.9),
    (detail,'landing',(-.78,-.18,-2.85),(-3.55,-4.55,2.18),3.95)]:
    coll=collection('Review lighting | '+key,sc);group=None
    world=bpy.data.worlds.new('Diffuse stone backdrop '+key);world.use_nodes=True
    bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.53,.49,.435,1);bg.inputs[1].default_value=.70;sc.world=world
    lights=[('Broad daylight',(-4,-5,8),980,6,(1,.93,.83)),('Skylight',(5,-1,6),580,6,(.83,.90,1)),('Edge light',(0,6,6),1150,5,(1,.93,.81))]
    if sc in (cut,detail):
        lights+=[('Section fill',(-3,-4,-1.4),270,4,(1,.88,.77)),('Crosscut fill',(-1,-3,-2.5),105,2,(1,.87,.68))]
    for name,loc,power,size,color in lights: light(name,loc,power,size,color,target)
    sc.camera=camera(key,target,offset,scale)
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
    sc.render.resolution_x=1380 if sc!=cut else 1140
    sc.render.resolution_y=1000 if sc!=cut else 1340
    sc.render.resolution_percentage=100;sc.view_settings.look='AgX - Medium High Contrast'
    sc.frame_end=60;sc.frame_set(60 if sc==junction else 31 if sc in (cut,detail) else 1)
    sc.render.filepath='//renders/shaft-development-g1-v2-'+key+'.png'
# A wide paired view uses the same placement and approved pit source as the detail.
pair=junction.copy();pair.name='06 | Shaft to pit overview'
coll=collection('Review only | paired overview camera',pair);group=None
pair.camera=camera('Complete shaft and pit', (2.8,.0,1.14),(1.4,-12,8.7),14.25)
pair.render.filepath='//renders/shaft-development-g1-v2-pit-pair.png'
pair.frame_set(60)
scenes=(*scenes,pair)
bpy.context.window.scene=flat;flat.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'shaft-development-g1-v2.blend'),compress=True)
(base/'clearances-v2.json').write_text(json.dumps({'footprint_m':[5,5],'first_landing_from_deck_m':.42-floor_z,
    'clear_bucket_envelope_m':[1.09,1.40],'gate_open_deg':85,'clear_walking_prism_m':[.79,1.895],
    'gate_sweep_frames_checked':31,'rail_tread_height_m':.8,'rail_gauge_centres_m':.48,'junction_gap_m':gap},indent=2)+'\n')
for sc in scenes:
    bpy.context.window.scene=sc;sc.frame_set(60 if sc in (junction,pair) else 31 if sc in (cut,detail) else 1)
    bpy.ops.render.render(write_still=True,scene=sc.name)
