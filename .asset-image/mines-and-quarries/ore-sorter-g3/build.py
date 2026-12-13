"""Editable Ore Sorter G3 and its sectional review scene. All dimensions in metres."""
import ast
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
repo = mine.parents[1]
rng = random.Random(310)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = '01 | Complete twin-track sorter'
scene.unit_settings.system = 'METRIC'
group = None

def reuse(path, names):
    definitions = [node for node in ast.parse(path.read_text()).body
                   if isinstance(node, ast.FunctionDef) and node.name in names.split()]
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), 'exec'), globals())

reuse(mine/'mine-control-g1/build.py', 'collection material textured')
reuse(repo/'.asset-image/pickups/build_pickup.py', 'setup finish mesh box rod line loft slab empty')
reuse(mine/'mine-control-g2/build.py', 'surface camera light')
steel = surface('Blasted structural steel', [(.048,.056,.056),(.095,.108,.11),(.17,.14,.10)], 6,.59)
reuse(mine/'mine-control-g2/build.py', 'girder')
reuse(mine/'pit-development-g1/build.py', 'folded rock')
reuse(mine/'ore-sorter-g1/build.py', 'trough bolt')
reuse(mine/'ore-sorter-g2/build.py', 'conveyor motor post')
bright = material('Zinc fasteners', (.42,.43,.40), .38,.70)
cast = surface('Worn manganese liner', [(.15,.12,.10),(.29,.25,.20),(.38,.35,.28)], 9,.55)
belt = surface('Black rubber carcass', [(.017,.021,.022),(.061,.061,.059)], 14, axes=(2,6,3))
iron = surface('Deep green machine enamel', [(.024,.075,.046),(.056,.17,.09),(.10,.225,.13)], 5,.39)
shell = surface('Warm grey instrument cowl', [(.23,.245,.23),(.40,.415,.39)], 5,.46)
zinc = surface('Galvanised stair and canopy', [(.18,.20,.20),(.40,.45,.46)], 6,.59)
concrete = surface('Slab and footings', [(.20,.195,.17),(.34,.33,.30),(.43,.415,.38)], 8)
yellow = material('Safety ochre', (.80,.43,.027),.39,.32)
ink = material('Instrument graphite', (.020,.027,.028),.52)
ivory = material('Enamel lettering', (.91,.90,.80),.44)
lens = material('Coated optical lens', (.042,.16,.19),.12,.55)
lamp = material('Inspection light', (.97,.86,.61),.32)
bs = lamp.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value = (1,.77,.44,1)
bs.inputs['Emission Strength'].default_value = 2.8
rockm = [surface('Ironstone',[(.17,.055,.025),(.43,.16,.053)],9),
         surface('Light stone',[(.20,.18,.14),(.46,.40,.32)],9),
         surface('Grey gangue',[(.13,.15,.16),(.35,.37,.36)],9)]
route_colors = {k:material('Route enamel '+k,c,.39,.27) for k,c in
                [('R',(.66,.115,.046)),('1',(.08,.46,.59)),('2',(.73,.46,.065)),('3',(.29,.39,.15))]}
asset = collection('Ore Sorter G3 | module',scene)
asset.asset_mark()
asset['footprint_m'] = [16,10]
asset['technology_level'] = 4

def section(name):
    global coll
    coll = collection(name)
    asset.children.link(coll)
    return coll

def stones(name, n, point, materials=rockm):
    for i in range(n):
        x,y,z=point()
        r=rng.uniform(.048,.107)
        rock(name,x,y,z+r*.61,r*1.21,r,r*.68,rng.choice(materials))

def label(name, text, loc, size, rot=(0,0,0), mat=ivory):
    font=bpy.data.curves.new(name,'FONT')
    font.body=text; font.size=size; font.align_x='CENTER'; font.align_y='CENTER'
    obj=setup(bpy.data.objects.new(name,font),name,mat)
    obj.location=loc; obj.rotation_euler=rot
    return obj

def span(name,a,b,r,mat=steel):
    return rod(name,a,b,r,mat,14)

def built_belt(name,start,end,width,r=.11,cleats=False,drive=True):
    """Place the shared G2 belt assembly in its local pulley coordinate system."""
    global group
    a,b=Vector(start),Vector(end)
    dx,dy=b.x-a.x,b.y-a.y
    mount=empty(name)
    group=mount
    length=math.hypot(dx,dy)
    conveyor(name,0,0,length,b.z-a.z,width,r,cleats)
    if drive:
        # Bevel drive and load-bearing seat below the head shaft.
        y=1+width/2+.21
        motor(name+' motor',length-.32,y,b.z-a.z)
        box('Bevel gearbox',(length,y,b.z-a.z),(.23,.22,.24),iron,.018)
        span('Head shaft coupling',(length,1+width/2,b.z-a.z),(length,y,b.z-a.z),.058,bright)
        for x in (length-.50,length-.14):
            girder('Motor seat bracket',(x,1+width/2,b.z-a.z-.18),(x,y+.14,b.z-a.z-.18),.066,.072,steel)
    group=None
    yaw=math.atan2(dy,dx)
    mount.rotation_euler.z=yaw
    mount.location=(a.x+math.sin(yaw),a.y-math.cos(yaw),a.z)
    return mount

def trestle(x,y,z,spread):
    for yy in (y-spread,y+spread): post('Portal leg',x,yy,z-.075)
    box('Bolted crosshead',(x,y,z-.07),(.15,2*spread+.15,.15),steel,.008)
    if z>1.8:
        for side in (-1,1):
            girder('Knee brace',(x,y+side*spread,z-.70),(x,y+side*(spread-.43),z-.13),.065,.075,steel)

def arrows(name,x,y,z,direction,mat,size=.22):
    dx,dy=direction; nx,ny=-dy,dx
    mesh(name,[(x+dx*size,y+dy*size,z),
               (x-dx*size+nx*size*.7,y-dy*size+ny*size*.7,z),
               (x-dx*size-nx*size*.7,y-dy*size-ny*size*.7,z)],[(0,1,2)],mat)

def chute_boot(name,x,y,ztop,zbottom,mat):
    """Open-sided cutaway is made by hiding the separate inspection covers."""
    top=[(x+dx*.41,y+dy*.66,ztop-.365*dx*.41) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    low=[(x+dx*.32,y+dy*.38,zbottom) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    # Keep the boot at full width throughout the moving leaf's swept volume.
    # Only the terminal (ungated) hopper can taper directly from its rim.
    knee_z = ztop+.365*.41-.84
    rings = [top, [(vx,vy,knee_z) for vx,vy,_ in top], low] if not name.endswith('to 2') else [top,low]
    for upper,lower in zip(rings,rings[1:]):
        for j in range(4):
            k=(j+1)%4
            ob=slab(name+' liner',[upper[j],upper[k],lower[k],lower[j]],(0,0,-.022),cast)
            if j in (0,1):
                coll.objects.unlink(ob); skins.objects.link(ob)
    for yy in (-.65,.65):
        line('Painted throat rim',[(x-.40,y+yy,ztop+.149),(x+.40,y+yy,ztop-.149)],.027,mat)

section('01 | Foundations and conveyor trestles')
box('16 x 10 metre bench',(0,0,.055),(16,10,.11),concrete,.021)
for x in (-4.15,-2.45,-.10):
    for y in (-1.5,1.5):trestle(x,y,3.50,.88)
for y in (-1.5,1.5):
    for x0,x1 in ((-4.15,-2.45),(-2.45,-.1)):
        girder('Longitudinal diagonal',(x0,y+.88,.48),(x1,y+.88,2.93),.076,.09,steel)
for x in (-7.40,-6.2,-4.77):
    trestle(x,0,.55+(x+7.43)*1.68,.59)

section('02 | Feed lift and twin gravity splitter')
trough('West bulk receiving shoe',(-8,0,.80),(-7.45,0,.61),.82,.90,.19)
built_belt('Pocket elevator',(-7.53,0,.46),(-4.78,0,4.99),.96,.13,True)
for side in (-1,1):
    girder('Elevator sideboard',(-7.53,side*.51,.65),(-4.78,side*.51,5.18),.045,.19,iron)
for y in (-1.5,1.5):
    # Each branch starts on its own half of the lift head and empties over a belt tail.
    trough('Split feed branch',(-4.73,math.copysign(.22,y),5.02),(-3.80,y,3.81),.45,1.01,.32)
    for dy in (-.30,.30):
        girder('Branch saddle',(-3.90,y+dy,3.60),(-4.35,y*.62+dy,4.37),.065,.068,steel)
for y in (-1.5,1.5):
    sign=math.copysign(1,y)
    a,b=Vector((-4.73,.22*sign,5.02)),Vector((-3.80,y,3.81))
    normal=Vector((-(b.y-a.y),b.x-a.x,0)).normalized()
    edges=[]
    for t in (.02,.63):
        m=a.lerp(b,t)+Vector((0,0,.325))
        width=.45+(.56*t)
        edges.append([m-normal*width/2,m+normal*width/2])
    slab('Forked distributor shroud',[edges[0][0],edges[1][0],edges[1][1],edges[0][1]],(0,0,.032),shell)
    p0=a.lerp(b,.70); p1=a.lerp(b,.93)
    for j in range(12):
        u=rng.random(); at=p0.lerp(p1,u)+normal*rng.uniform(-.23,.23)
        stones('Mixed feed inside branch',1,lambda:(at.x,at.y,at.z+.01))
box('Divider knife',(-4.61,0,5.12),(.42,.035,.29),bright,.003)
section('03 | Raised optical belts and representative feed')
lanes={'A':1.5,'B':-1.5}
for lane,y in lanes.items():
    built_belt('Track '+lane,(-4.32,y,3.50),(.43,y,3.50),1.46,.17)
    for sy in (-.785,.785):
        box('Raised belt skirt',(-1.99,y+sy,3.73),(4.7,.048,.21),steel,.008)
    stones('Mixed rock on '+lane,95,lambda:(rng.uniform(-3.83,.43),y+rng.uniform(-.60,.60),3.672))
for i in range(37):
    x=rng.uniform(-7.40,-4.82)
    stones('Lift pocket contents',1,lambda:(x,rng.uniform(-.34,.34),.46+(x+7.53)*4.53/2.75+.21))

skins=section('04 | Removable covers, gates and scanner cladding')
for lane,y in lanes.items():
    # Cross-section of the folded top, extruded along the belt; both tunnel ends are open.
    xs=(-1.97,-.31)
    profile=[(-1.00,4.55),(-1.00,4.97),(-.72,5.29),(.72,5.29),(1.00,4.97),(1.00,4.55)]
    for (y0,z0),(y1,z1) in zip(profile,profile[1:]):
        slab('Faceted sensor cowl',[(xs[0],y+y0,z0),(xs[1],y+y0,z0),(xs[1],y+y1,z1),(xs[0],y+y1,z1)],(0,0,-.046),shell)
    # Chamfered front surround leaves a sightline to the lens and the inspection lights.
    for x in (xs[0],xs[1]):
        def face(points):
            slab('Bolted portal fascia',[(x,y+dy,z) for dy,z in points],(.044,0,0),shell)
        face([(-.99,4.66),(-.99,4.96),(-.72,5.28),(.72,5.28),(.99,4.96),(.99,4.66),(.84,4.66),(.76,4.84),(-.76,4.84),(-.84,4.66)])
        for side in (-1,1):
            face([(side*1.00,3.78),(side*.86,3.78),(side*.82,4.66),(side*1.00,4.69)])
        for dy in (-.75,-.35,.35,.75):
            rod('Cowl seam fastener',(x-.012,y+dy,4.97),(x+.056,y+dy,4.97),.022,bright,6)
    for side in (-1,1):
        yy=y+side*.98
        box('Sensor service case',(-1.14,yy,4.16),(1.68,.12,.90),iron,.028)
        box('Latched service door',(-1.14,yy+side*.070,4.17),(1.41,.036,.68),iron,.021)
        for j in range(6):
            box('Pressed louvre',(-1.48,yy+side*.094,4.00+j*.045),(.39,.026,.019),ink,.003)
        span('Door handle',(-.64,yy+side*.138,4.05),(-.64,yy+side*.138,4.29),.018,bright)
        for x in (-1.90,-.38):
            for z in (3.83,4.45,4.79):
                rod('Panel bolt',(x,yy,z),(x,yy+side*.084,z),.026,bright,6)
section('05 | Optics, cables and lane identification')
for lane,y in lanes.items():
    for x in (-1.83,-.39):
        for side in (-1,1):
            box('Bridge stanchion',(x,y+side*.91,4.14),(.095,.10,1.39),steel,.009)
        box('Optical bridge crosshead',(x,y,4.81),(.12,1.91,.11),steel)
    girder('Sensor backbone',(-1.90,y,4.82),(-.36,y,4.82),.12,.14,steel)
    box('Line scan camera',(-.68,y,4.63),(.43,.37,.35),ink,.021)
    rod('Focus barrel',(-.68,y,4.45),(-.68,y,4.31),.13,steel,32)
    rod('Coated objective',(-.68,y,4.312),(-.68,y,4.302),.105,lens,32)
    for dy in (-.55,.55):
        box('LED inspection bar',(-.77,y+dy,4.48),(.81,.135,.095),shell)
        box('Strip diffuser',(-.77,y+dy,4.427),(.75,.103,.025),lamp)
        line('Lamp supply',[(-.7,y+dy,4.52),(-.8,y+dy,4.75),(-.8,y,4.82)],.015,ink)
    box('Lane tag carrier',(-.248,y,4.95),(.035,.95,.23),steel,.009)
    label('Lane ID','TRACK '+lane,(-.227,y,4.95),.155,(math.pi/2,0,math.pi/2))
    for j in range(3):
        line('Armoured field lead',[(-.73,y,4.81),(-1.87,y,4.81),(-1.87,y+.84,4.79),(-1.87,y+.84,3.41),(-3.31,y+.84,3.41-j*.035),(-3.31,y+.84,1.04)],.016,ink)

# Parallel gravity pans. Three independently actuated trapdoors per track; the last
# stream falls off the end. Station order keeps the outboard product belts clear.
stations=[('R',1.00),('1',2.36),('3',3.72),('2',5.08)]
def pan_z(x): return 3.61-(x-.52)*.365
cross_top=1.41
routes={lane:{} for lane in lanes}
gates=section('12 | Working selector leaves')
leaf_parts={}
side_parts=[]
routing=section('06 | Selector rails and 8 receiving throats')
for lane,y in lanes.items():
    for dy in (-.71,.71):
        girder('Pan longitudinal sill',(.51,y+dy,pan_z(.51)),(4.68,y+dy,pan_z(4.68)),.07,.14,steel)
        for x in (.37,3.03,4.45):
            # Outboard posts lie in the spaces between cross conveyors.
            post('Pan support',x,y+dy,pan_z(x)-.065)
    existing=set(routing.objects)
    last=.49
    for key,x in stations:
        start=x-.41
        if start>last:
            trough('Fixed pan between drop openings',(last,y,pan_z(last)),(start,y,pan_z(start)),1.26,1.26,.14)
        tint=route_colors[key]
        chute_boot(lane+' to '+key,x,y,pan_z(x),cross_top+.12,tint)
        if key!='2':
            # Put the hinge at the upstream edge; a closed leaf completes the pan,
            # and an open leaf tips into its own throat. Actuator sits outside both.
            span('Gate spindle',(start,y-.78,pan_z(start)),(start,y+.80,pan_z(start)),.045,bright)
            box('Rotary gate actuator',(start,y+.83,pan_z(start)),(.22,.20,.19),tint,.018)
            # Bolted outboard actuator, coaxial with the gate spindle, with a conduit to the switch bank.
            side=y+.86
            rod('Pneumatic rotary housing',(start,side,pan_z(start)),(start,side+.16,pan_z(start)),.109,steel,24)
            rod('Index cap',(start,side+.16,pan_z(start)),(start,side+.184,pan_z(start)),.082,tint,16)
            line('Valve loom',[(start+.07,side+.04,pan_z(start)),(start+.16,side+.06,pan_z(start)-.14),
                               (start+.33,side+.06,pan_z(start)-.16)],.021,ink)
            coll=skins
            for dy in (-.72,.72):
                a,b=x-.42,x+.42
                slab('Selector cheek plate',[(a,y+dy,pan_z(a)-.06),(b,y+dy,pan_z(b)-.06),
                     (b,y+dy,pan_z(b)+.20),(a,y+dy,pan_z(a)+.20)],(0,.026,0),shell)
                for xx in (a+.10,b-.10):
                    rod('Wear plate bolt',(xx,y+dy-.012,pan_z(xx)+.08),(xx,y+dy+.039,pan_z(xx)+.08),.024,bright,6)
            coll=gates
            hinge=empty(lane+' gate '+key+' pivot')
            group=hinge
            length=.82*math.sqrt(1+.365**2)
            box('Hinged liner '+lane+' '+key,(length/2,0,-.018),(length,1.245,.036),cast,.005)
            for dy in (-.53,.53):
                box('Inlaid edge of moving plate',(length/2,dy,.001),(length-.015,.030,.002),tint,.0008)
            leaf_parts[lane,key]=hinge
            group=None
            hinge.location=(start,y,pan_z(start))
            hinge.rotation_euler.y=math.atan(.365)
            hinge['closed_angle_deg']=math.degrees(math.atan(.365))
            hinge['open_angle_deg']=62.
            if (lane,key) in [('A','R'),('B','3')]:hinge.rotation_euler.y=math.radians(62)
            coll=routing
        else:
            # The terminal hopper is always open; nothing can continue beyond it.
            box('Terminal pan backstop',(x+.40,y,pan_z(x)+.12),(.045,1.33,.48),steel,.005)
        routes[lane][key]=(x,y)
        last=x+.41
    if lane=='B':
        side_parts.extend(set(routing.objects)-existing)
        for (owner,key),pivot in leaf_parts.items():
            if owner==lane:side_parts.extend([pivot,*pivot.children])
    coll=skins
    for xx in (1.55,2.93,4.25):
        for j in range(5):
            x=xx+rng.uniform(-.10,.10)
            stones('Rock in transfer pan',1,lambda:(x,y+rng.uniform(-.45,.45),pan_z(x)+.008))
    coll=routing
    motor('Vibrating transfer pan drive',2.96,y-.87,pan_z(2.96)-.11)

collectors=section('07 | Four shared collector conveyors and the ore takeaways')
def cross_belt(key,x,start_y,end_y):
    name='Common collector '+key
    built_belt(name,(x,start_y,cross_top-.093),(x,end_y,cross_top-.093),.78,.093)
    for xx in (x-.425,x+.425):
        box('Collector skirt',(xx,(start_y+end_y)/2,cross_top+.071),(.033,abs(end_y-start_y),.145),steel,.004)
        box('Collector route stripe',(xx,(start_y+end_y)/2,cross_top+.15),(.048,abs(end_y-start_y),.026),route_colors[key],.003)
    end_support = end_y if key=='R' else math.copysign(.97 if key=='2' else 3.01,end_y)
    for yy in (start_y,end_support):
        for dx in (-.45,.45):
            post('Cross collector foot',x+dx,yy,cross_top-.18)

cross_belt('R',1.00,-2.22,4.12)
cross_belt('1',2.36,-2.22,4.00)
cross_belt('3',3.72,2.22,-4.00)
for sign in (-1,1):
    cross_belt('2',5.08,sign*2.22,sign*.31)
    trough('Central product merge',(5.08,sign*.31,1.37),(5.08,sign*.065,1.16),.70,.51,.105)
trough('Common reject lip',(1,4.10,1.37),(1,5,.8),.78,.82,.15)

ore_y={'1':4.,'2':0.,'3':-4.}
head_x={'1':2.36,'2':5.08,'3':3.72}
for key,y in ore_y.items():
    x0=head_x[key]-.39
    built_belt('Ore '+key+' dispatch',(x0,y,.981),(7.30,y,.981),.98,.093)
    for x in (x0+.08,6.76):
        trestle(x,y,.91,.57)
    for dy in (-.55,.55):
        box('Product guide',( (x0+7.3)/2,y+dy,1.14),(7.3-x0,.046,.16),steel,.004)
        box('Product route stripe',((x0+7.3)/2,y+dy,1.221),(7.3-x0,.048,.025),route_colors[key],.004)
    trough('Open ore '+key+' discharge',(7.29,y,1.037),(8,y,.80),.96,.82,.17)
    for yy in (y-.51,y+.51):
        girder('Discharge knee',(7.02,yy,.55),(7.65,yy,.93),.052,.07,steel)
    for dy in (-.55,.55):
        box('Lip tag mounting tab',(7.90,y+dy,.79),(.11,.065,.36),steel,.006)
    box('Underlip name board',(7.94,y,.628),(.050,1.17,.265),route_colors[key],.008)
    label('Product stencil','ORE '+key,(7.971,y,.628),.198,(math.pi/2,0,math.pi/2))
    stones('Ore '+key+' sample',30,lambda:(rng.uniform(x0+.29,7.26),y+rng.uniform(-.37,.37),1.078),
           [rockm[0],rockm[1]])
for dx in (-.48,.48):
    box('Reject board bracket',(1+dx,4.88,.76),(.06,.08,.34),steel)
box('Underlip reject board',(1,4.95,.63),(1.13,.05,.25),route_colors['R'],.007)
label('Reject stencil','REJECT',(1,4.979,.63),.17,(math.pi/2,0,math.pi))
stones('Waste sample',30,lambda:(1+rng.uniform(-.30,.30),rng.uniform(2.1,4.04),cross_top+.005),[rockm[2]])

station=section('08 | Sheltered operator and access stair')
# Service landing occupies the south aisle, outside the downstream collector bank.
deck=1.92
for x in (-4.64,-2.56,-.47):
    for y in (-4.48,-2.69):post('Grating support',x,y,deck-.065)
for y in (-4.53,-2.65):
    box('Deck bearer',(-2.55,y,deck-.075),(4.35,.105,.16),steel)
for j in range(82):
    x=-4.72+j*.053
    box('Tread grating bar',(x,-3.59,deck),(.026,1.91,.065),zinc,.002)
for y in (-4.38,-4.0,-3.62,-3.24,-2.85):
    box('Grating cross tie',(-2.56,y,deck-.029),(4.38,.035,.039),steel,.002)
def rail(points):
    for x,y,z in points:span('Handrail post',(x,y,z),(x,y,z+1.04),.032,yellow)
    for h in (.54,1.04):
        line('Continuous guardrail',[(x,y,z+h) for x,y,z in points],.029,yellow)
rail([(x,-4.49,deck) for x in (-4.66,-3.24,-1.78,-.42)])
rail([(-4.66,y,deck) for y in (-4.49,-3.62,-2.69)])
rail([(x,-2.69,deck) for x in (-4.66,-3.24,-1.78,-.42)])
for y in (-3.99,-2.99):
    girder('Stair channel',(-.41,y,deck-.10),(2.56,y,.12),.105,.122,steel)
    rail([(-.42,y,deck),(.97,y,1.06),(2.55,y,.19)])
for i in range(10):
    x=-.25+i*.297;z=deck-(i+1)*.176
    box('Grated stair tread',(x,-3.49,z),(.303,1.06,.050),steel,.005)
    box('Nosing insert',(x+.137,-3.49,z+.031),(.03,1.05,.011),yellow,.001)
for y0,y1 in [(-4.49,-3.99),(-2.99,-2.69)]:
    rail([(-.42,y0,deck),(-.42,y1,deck)])
for x in (-4.44,-1.46):
    for y in (-4.42,-2.77):
        box('Operator canopy post',(x,y,3.12),(.105,.105,2.40),steel)
        girder('Canopy knee',(x,y,3.93),(x+(.28 if x<-3 else -.28),y,4.26),.048,.055,steel)
box('HMI enclosure',(-3.81,-4.19,2.95),(1.01,.31,.81),shell,.033)
box('Monitor gasket',(-3.81,-4.02,3.02),(.77,.046,.47),ink,.018)
box('Monitor glass',(-3.81,-3.992,3.02),(.68,.014,.37),lens,.008)
for i in range(4):
    box('HMI channel trace',(-3.82,-3.981,2.92+i*.062),(.48-i*.055,.008,.011),ivory,.001)
for x in (-4.12,-3.51):
    box('Desk bracket',(x,-4.22,2.29),(.060,.14,.72),steel)
for j,m in enumerate((yellow,route_colors['3'],route_colors['R'])):
    rod('Operator pushbutton',(-3.95+.13*j,-4.04,2.68),(-3.95+.13*j,-3.99,2.68),.032,m)
for j,m in enumerate((route_colors['3'],yellow,route_colors['R'])):
    rod('Signal tower segment',(-3.13,-4.25,3.09+j*.10),(-3.13,-4.25,3.18+j*.10),.062,m,20)
span('Beacon stem',(-3.14,-4.25,2.87),(-3.14,-4.25,3.09),.029,steel)
box('Signal bracket',(-3.28,-4.25,2.87),(.40,.12,.045),steel)
cover=section('09 | Operator canopy sheet')
for y in (-4.41,-3.58,-2.77):
    box('Canopy purlin',(-2.94,y,4.26+.088*(y+4.42)),(3.55,.080,.096),steel)
for j in range(5):
    x0=-4.76+j*.735
    folded('Lapped corrugated canopy',lambda x,y,h:(x,y,4.32+.088*(y+4.42)+h),x0,x0+.735,
           lambda x:-2.51,lambda x:-4.72,zinc)
for j in range(12):
    x=-4.65+j*.31
    for y in (-4.42,-2.78):rod('Roof fixing',(x,y,4.32+.088*(y+4.42)),(x,y,4.36+.088*(y+4.42)),.016,bright,8)

section('10 | Bulk interface markers')
ports={'mixed_in':((-8,0,.8),'west',[0,2]),
       'reject_out':((1,5,.8),'north',[4,0])}
for key,y in ore_y.items():
    port_id='primary_ore_out' if key=='1' else 'ore_'+key+'_out'
    ports[port_id]=((8,y,.8),'east',[7,int((4-y)/2)])
for name,(point,facing,offset) in ports.items():
    ob=empty('Port_'+name);ob.location=point
    ob['direction']=facing;ob['kind']='in' if name=='mixed_in' else 'out'
    ob['transport_class']='bulk';ob['tile_offset']=offset

# Only the sectional review scene shows these explanatory marks.
marks=section('11 | Section key and flow arrows (review only)')
for lane,y in lanes.items():
    for key,x in stations:
        mat=route_colors[key]
        box('Section route tag',(x,y+.58,pan_z(x)+.15),(.76,.35,.034),ink,.022)
        box('Gate key stripe',(x-.34,y+.58,pan_z(x)+.175),(.07,.31,.01),mat,.001)
        label('Gate identifier',lane+' / '+key,(x,y+.58,pan_z(x)+.17),.19)
        if key!='2' and leaf_parts[lane,key].rotation_euler.y<math.radians(45):
            arrows('Forward over closed leaf',x,y,pan_z(x)+.06,(1,0),mat,.115)
            continue
        # Coloured vertical section witness descends inside the actual liner to the common belt.
        drop_y=y-.13
        top=pan_z(x)-.055
        span('Drop witness',(x,drop_y,cross_top+.18),(x,drop_y,top),.024,mat)
        tip_z=cross_top+.055
        mesh('Section arrow head',[(x,drop_y,tip_z)]+[(x+.09*math.cos(i*math.tau/10),drop_y+.09*math.sin(i*math.tau/10),tip_z+.20) for i in range(10)],[(0,1+i,1+(i+1)%10) for i in range(10)],mat)
    for x in (-2.3,-.8):
        arrows('Inspection to decisions',x,y,3.70,(1,0),ivory,.17)
for key,x in stations:
    direction=-1 if key=='3' else 1
    positions = [-.77,.03,.77,2.58,3.29] if key in ('R','1') else [.77,.03,-.77,-2.58,-3.29] if key=='3' else [-.85,.85]
    for yy in positions:
        d=direction if key!='2' else -math.copysign(1,yy)
        arrows('Cross collector travel',x,yy,cross_top+.024,(0,d),route_colors[key],.19)
for key,y in ore_y.items():
    for x in (head_x[key]+.66,6.65,7.66):
        arrows('Product travel',x,y,1.088 if x<7.3 else .946,(1,0),route_colors[key],.17)
    box('Section outlet plaque',(7.60,y+.70,1.10),(.79,.40,.035),ink,.018)
    box('Product tag stripe',(7.25,y+.70,1.121),(.06,.38,.009),route_colors[key],.002)
    label('Product trace legend','ORE '+key,(7.60,y+.70,1.124),.18)
box('Section waste plaque',(.08,4.69,1.01),(1.12,.37,.035),ink,.012)
label('Waste trace legend','REJECT',(.08,4.69,1.033),.19)

studio=collection('Review | lighting and ground',scene);coll=studio
ground=surface('Mineral hardstanding',[(.115,.102,.083),(.185,.171,.144),(.262,.24,.192)],8)
box('Review gravel',(0,0,-.08),(100,100,.14),ground,0)
world=bpy.data.worlds.new('Overcast mine daylight');world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.52,.56,.61,1);bg.inputs[1].default_value=.48
scene.world=world
for name,pos,power,size,color in [('Diffuse sun',(5,7,12),4700,9,(1,.91,.79)),('Sky fill',(-6,-2,10),3800,8,(.81,.89,1)),('Front',(9,-8,6),2300,6,(1,.92,.84))]:
    light(name,pos,power,size,color,(0,0,1.6))
whole=camera('Complete | four outlets',(0,0,1.96),(15,13,10.2),20.65)
cut=camera('Section | paired gate banks',(2.55,0,1.23),(2.4,-8.4,16.9),17.25)
plan=camera('Routing plan',(2.02,0,1),(0,-.001,24),16.8)
plan.rotation_euler=(0,0,0)
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
slug='ore-sorter-g3'
views=[(scene,whole,'whole'),(scene.copy(),cut,'cutaway'),(scene.copy(),plan,'routing-plan')]
for n,(sc,cam,key) in enumerate(views):
    sc.use_fake_user=True;sc.camera=cam
    if n:sc.name='0'+str(n+1)+' | '+key
    layers=sc.view_layers[0].layer_collection.children[asset.name].children
    if n:
        layers[skins.name].exclude=True;layers[cover.name].exclude=True
    else:layers[marks.name].exclude=True
    sc.render.filepath='//renders/'+slug+'-'+key+'.png'
# A longitudinal section of track B uses the actual machine parts in their working pose.
side=bpy.data.scenes.new('04 | Track B pass and drop')
side.use_fake_user=True;side.world=world
side.collection.children.link(studio)
show=collection('Section | Track B exposed',side)
for obj in side_parts:show.objects.link(obj)
coll=show
side_cam=camera('Across track B', (2.91,-1.5,2.70),(.25,-9,4.55),6.10)
side.camera=side_cam
# In this view positions share a common plane normal to the lens.
from mathutils import Euler
def callout(text,x,z,size):
    ob=label('Explanation',text,(x,-1.67,z),size)
    ob.rotation_euler=side_cam.rotation_euler.copy()
    return ob
for key,x in stations:
    caption={'R':'REJECT  /  CLOSED','1':'ORE 1  /  CLOSED','3':'ORE 3  /  OPEN','2':'ORE 2  /  END'}[key]
    zz=pan_z(x)+.65
    obj=callout(caption,x,zz,.108)
    back=box('Section label backing',(0,0,0),(1.27,.245,.024),ink,.017)
    back.rotation_euler=obj.rotation_euler.copy()
    back.location=obj.location-obj.rotation_euler.to_matrix()@Vector((0,0,.023))
    if key in ('R','1'):
        for along in (-.17,.12):
            # A flush arrow follows the incline of the closed floor.
            obj=mesh('Travel mark on closed floor',[(x+along+.09,-1.50,pan_z(x+along+.09)+.008),
                (x+along-.06,-1.50+.067,pan_z(x+along-.06)+.008),
                (x+along-.06,-1.50-.067,pan_z(x+along-.06)+.008)],[(0,1,2)],ivory)
# Include a short visible section of the actual cross belts using a render clip
# alternative: link the original belt meshes, which run across the viewing direction.
for obj in collectors.objects:
    if ' belt' in obj.name and obj.parent and 'Common collector' in obj.parent.name:
        show.objects.link(obj)
        if obj.parent.name not in show.objects:show.objects.link(obj.parent)
side.render.engine='CYCLES';side.cycles.samples=18;side.cycles.use_denoising=True
side.render.resolution_x=1440;side.render.resolution_y=800;side.render.resolution_percentage=100
side.view_settings.look=scene.view_settings.look
side.render.filepath='//renders/'+slug+'-gate-section.png'
views.append((side,side_cam,'gate-section'))
bpy.context.window.scene=scene;bpy.context.view_layer.update()
sys.path.insert(0,str(repo/'tools'))
import asset_contract
for name,(point,facing,offset) in ports.items():
    x,h,gz=asset_contract.position(dict(direction=facing,offset=offset,height=.8),[8,5])
    assert (Vector(point)-Vector((x,-gz,h))).length<.0001
for lane,connections in routes.items():
    assert set(connections)=={'R','1','2','3'}
    for key,(x,y) in connections.items():
        assert abs(y)==1.5 and abs(x-dict(stations)[key])<.001
        assert pan_z(x)-.15 > cross_top+.12
        if key!='2':
            open_floor=pan_z(x-.41)-.82*math.sqrt(1+.365**2)*math.sin(math.radians(62))
            assert open_floor>cross_top+.14
            pivot=leaf_parts[lane,key]
            leaf=next(o for o in pivot.children if o.name.startswith('Hinged liner'))
            # Compare the actual closed wear-plate surface endpoints with the adjoining pan.
            closed=Euler((0,math.atan(.365),0)).to_matrix()
            for vertex in leaf.data.vertices:
                q=leaf.location+vertex.co
                if abs(q.z)<.00001:
                    v=pivot.location+closed@q
                    assert min(abs(v.x-(x-.41)),abs(v.x-(x+.41)))<.0001
                    assert abs(v.z-pan_z(v.x))<.0001 and abs(v.y-y)<.66
            assert (pan_z(x-.41)-open_floor)<.84
assert cross_top-.185>1.075+.12 # lower return clears product conveyor at crossover
# All permanent visible mesh fits the placement rectangle. Review labels are excluded.
deps=bpy.context.evaluated_depsgraph_get()
lo=[float('inf')]*2;hi=[-float('inf')]*2
for obj in asset.all_objects:
    if obj.type not in {'MESH','FONT','CURVE'} or obj.name in marks.objects: continue
    ev=obj.evaluated_get(deps)
    geo=ev.to_mesh()
    for vertex in geo.vertices:
        v=ev.matrix_world@vertex.co
        assert abs(v.x)<=8.025 and abs(v.y)<=5.025,(obj.name,tuple(v))
        for i in (0,1):
            lo[i]=min(lo[i],v[i]);hi[i]=max(hi[i],v[i])
    ev.to_mesh_clear()
for i,r in enumerate([8.,5.]):assert lo[i]>=-r-.025 and hi[i]<=r+.025,(lo,hi)
print('Verified 16 x 10 m footprint, eight routes, gate clearance and five 0.80 m mouths',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/(slug+'.blend')),compress=True)
for sc,_,_ in views:
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True,scene=sc.name)
