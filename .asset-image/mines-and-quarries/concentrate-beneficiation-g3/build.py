"""Editable 20 x 12 metre TL4–5 beneficiation plant and maintenance sequence."""
import ast
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
repo = mine.parents[1]
V = Vector
rng = random.Random(303)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

def helpers(path, names):
    selected = set(names.split())
    nodes = [n for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in selected]
    assert len(nodes) == len(selected), path
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())

helpers(repo/'.asset-image/pickups/build_pickup.py','setup empty mesh box rod line finish loft slab')
helpers(mine/'mine-control-g1/build.py','collection material textured')
helpers(mine/'mine-control-g2/build.py','surface camera light')
helpers(mine/'shaft-depth-works-g1/build.py','bolt flange elbow_run label')
helpers(mine/'concentrate-beneficiation-g1/build.py','section block ripple trough')
helpers(mine/'concentrate-beneficiation-g2/build.py','rect tab grating pumph motor cyl profile')

# Append the editable machines rather than proxy geometry. Each skid keeps its original metric scale.
g2 = mine/'concentrate-beneficiation-g2/concentrate-beneficiation-g2.blend'
with bpy.data.libraries.load(str(g2), link=False) as (src,dst):
    dst.collections = [n for n in src.collections if n.startswith('Concentrate Beneficiation G2')]
asset = dst.collections[0]
scene.collection.children.link(asset)
asset.name = 'Concentrate Beneficiation G3 | mineral processing plant'
asset['footprint_m'] = [20.,12.]
asset['technology'] = 'TL4–5'
asset.asset_data.description = 'Gravity separation, chemical leaching and electrochemically conditioned flotation'
group = None
for cname in list(asset.children):
    level = int(cname.name[:2])
    coll = cname
    origin = empty('Skid origin | '+cname.name)
    origin.location = (-5,-1.12,0) if level in (6,7) else (-2,0,0)
    for obj in list(cname.objects):
        if obj == origin:
            continue
        name = obj.name
        discard = name.startswith(('Cast process slab','Expansion joint','Perimeter steel channel','Skid edge','Embedded assembly rail',
                                   'West feed','Elevator casing','Feed lift flight','Lift gearmotor','Lift leg',
                                   'Wash water to jig','Filtrate delivery','Leach bottom to pump','Tank bottom nozzle',
                                   'Pipe stool','Slurry pipe stool','Clamped pipe shoe','Pressure feed to fixed head','P-203 press feed'))
        # Six fasteners on the obsolete tank nozzle in the G2 press assembly.
        if level == 6 and name.startswith('Galvanised hex bolt') and (obj.location-V((-.65,.87,1))).length < .18:
            discard = True
        if name == 'Filtrate':
            discard = True
        if discard:
            bpy.data.objects.remove(obj,do_unlink=True)
        elif obj.parent is None:
            obj.parent = origin
    # Existing identification datums lived with the old control station rather than their machines.
    for name,pos in {'SortedFeed':(-10,-1,.80),'DenseConcentrateSkip':(-7.08,-4.64,.60),
                     'Tailings':(-9.26,-5.98,.42),'CakeSkip':(-2.75,-3.59,.825)}.items():
        marker=cname.objects.get(name)
        if marker:
            marker.parent=None
            marker.location=pos
    for obj in cname.objects:
        if obj.type=='FONT':
            for old,new in [('J-201','J-301'),('V-202','V-302'),('R-202','R-302'),('FP-203','FP-303')]:
                obj.data.body=obj.data.body.replace(old,new)

def old(name):
    return bpy.data.materials[name]

steel=old('Graphite hot rolled steel')
helpers(mine/'mine-control-g2/build.py','girder')
cast=old('Black rubber and wet wear plate')
green=old('Sea green machine enamel')
darkgreen=old('Teal polypropylene plates')
silver=old('Buff grey tank enamel')
bright=old('Bright steel')
zinc=old('Galvanised deck')
yellow=old('Ochre safety enamel')
blue=old('Process water blue')
cream=old('Ivory markings')
concrete=old('Broom finished concrete')
water=old('Dark wash water')
tail=old('Fine suspended tailings')
red=old('Oxide red paint')
liner=surface('Grey composite tank shells',[(.27,.31,.32),(.49,.54,.54),(.62,.65,.62)],6,.17,.48)
graphite=surface('Ribbed graphite plates',[(.023,.030,.033),(.056,.065,.068),(.094,.101,.098)],14,.31,.48)
copper=material('Tinned copper contacts with exposed palms',(.48,.21,.086),.34,.65)
foam=surface('Mineral froth',[(.39,.335,.21),(.64,.57,.40),(.83,.79,.65)],18,.07,.54)
screen=material('HMI glass',(.033,.127,.16),.25,.35)
earth=surface('Quarry bench',[(.12,.112,.093),(.204,.194,.153),(.285,.268,.213)],10)
section('08 | Slab, drain channels and revised connections')
block('Continuous process slab',-10,10,-6,6,-.32,.08,concrete,.028)
for x in (-6,-2,2,6):
    rect('Slab control joint',x,0,.081,.014,11.86,.003,cast,0)
for y in (-5.85,5.85):
    for i in range(29):
        rect('Apron edge stripe',-9.60+i*.68,y,.085,.44,.064,.004,yellow,0)
# Rise diagonally from the west tile-centre mouth into the existing fixed jig.
trough('West feed',(-10,-1,.80),(-9.60,-1,.76),.66,.74,.14)
low,high=V((-9.65,-1,.73)),V((-8.82,-2,1.59))
belt=high-low
across=V((-belt.y,belt.x,0)).normalized()
trough('Elevator casing',low,high,.75,.75,.18)
for j in range(14):
    centre=low+belt*((j+.5)/14)+V((0,0,.048))
    girder('Feed lift flight',centre-across*.34,centre+across*.34,.043,.07,cast)
for fraction in (.29,.77):
    centre=low+belt*fraction
    for sign in (-1,1):
        foot=centre+across*(sign*.26)
        rect('Lift leg',foot.x,foot.y,(centre.z+.08)/2,.095,.11,centre.z-.08,steel)
drive=low+belt*.82+across*.34
rod('Lift drive shaft',drive-across*.32,drive+across*.18,.064,bright)
motor('Lift gearmotor',drive+across*.16,across,.34,.13)
trough('Extended jig reject discharge',(-9.26,-4.98,.639),(-9.26,-5.98,.421),.52,.52,.15)
ripple('Tailings at module edge',-9.5,-9.02,-5.98,-4.98,lambda x,y:.445+(y+5.98)*.217,tail,8,16)
elbow_run('North service water to jig',[(2.22,5.99,.68),(2.22,4.75,.68),(2.22,4.75,3.68),(-8.10,4.75,3.68),(-8.10,.52,3.68),(-8.10,.52,2.65),(-8.10,-.84,2.65),(-8.10,-.84,1.77)],.069,blue,.17)
# The rightmost water rack saddle moves with the shortened main.
for ob in asset.all_objects:
    if ob.name.startswith(('Pipe rack post','Header cross-arm','Water header union')) and ob.location.x>5:
        ob.location.x-=2.
su,dis=pumph('P-303 press feed',-3.63,-.75,.57)
elbow_run('Leach to press pump',[(-2.65,1.04,1),(-2.65,.44,1),(-3.88,.44,1),(-3.88,-.75,1),(-3.88,-.75,.57),su],.094,zinc)
flange('Tank bottom union',(-2.65,.875,1),(0,-1,0),.16)
elbow_run('Press pressure feed',[dis,(-3.63,-.75,1.80),(-4.94,-.75,1.80),(-4.94,-2.86,1.80),(-4.59,-2.86,1.80)],.094,zinc)
for y in (-1.23,-2.59):
    rect('Fixed head pipe support',-4.94,y,.899,.10,.10,1.64,steel)
elbow_run('Filtrate receiver delivery',[ (.36,-4.71,.53),(.71,-4.71,.53),(.71,-5.16,.53),(.71,-5.99,.53)],.071,zinc)
# Protected below-grade slurry crossings keep stairs, skip tracks and the service aisle clear.
elbow_run('Conditioning supply from concentrate transfer',[(-3.80,-1.06,.98),(-3.45,-1.06,.98),(-3.45,-1.06,-.15),(3.95,-1.06,-.15),(3.95,-3.65,-.15),(3.95,-3.65,1.01),(4.54,-3.65,1.01)],.084,zinc)
flange('Conditioning isolation valve',(-3.55,-1.06,.98),(1,0,0),.14)
cyl('Isolation spindle',-3.55,-1.06,1.05,1.21,.024,bright)
rect('Valve handle',-3.55,-1.06,1.22,.24,.035,.037,yellow)
for x,y in ((3.95,-3.65),(-3.45,-1.06)):
    rect('Grouted trench penetration',x,y,.105,.30,.30,.05,steel)

section('09 | Lined conditioning cells and removable electrode packs')
cell_x=6.30
rows=(-3.57,-1.03,1.51)
slots=(5.16,6.30,7.44)
# All dimensions below are common to the seated packs and the free-standing service rack.
pack_w, pack_d, pack_h=.90,1.28,1.12
seat_z=.65
lip_z=1.79

def cassette(name):
    for i in range(12):
        x=-.404+i*.0735
        rect(name+' graphite electrode',x,0,.555,.043,1.14,1.06,graphite,.012)
        polarity=1 if i%2 else -1
        rect(name+' graphite top shield',x,0,1.107,.046,1.16,.079,graphite,.008)
        rect(name+' copper terminal palm',x,polarity*.631,1.119,.045,.181,.054,copper,.005)
        rect(name+' isolated bearing shoe',x,-polarity*.631,1.119,.045,.181,.054,cast,.005)
    for y in (-.63,.63):
        rect(name+' insulating comb',0,y,1.065,.92,.067,.044,cast,.007)
        rect(name+' lower insulating spacer',0,y*.91,.084,.88,.058,.115,cast,.007)
        for x in (-.408,.408):
            rect(name+' captive frame tie',x,y*.91,.60,.047,.045,1.08,bright,.004)
    for x in (-.35,.35):
        for y in (-.50,.50):
            line(name+' lifting eye',[(x-.041,y,1.14),(x-.041,y,1.218),(x,y,1.252),(x+.041,y,1.218),(x+.041,y,1.14)],.014,bright)

def pose_root(name,loc):
    r=empty(name)
    r.location=loc
    return r

moving_pack=None
for i,y in enumerate(rows):
    tag='EC-30'+str(4+i)
    for x in (4.69,7.89):
        for yy in (y-.74,y+.74):
            rect('Cell mounting pad',x,yy,.17,.41,.38,.18,steel)
            rect('Cell mounting shoe',x,yy,.30,.23,.24,.18,zinc)
    rect('Lined cell bottom',cell_x,y,.435,3.60,1.92,.19,liner)
    for side in (-1,1):
        yy=y+side*.925
        rect('Lined cell face',cell_x,yy,1.079,3.61,.115,1.365,liner)
        rect('Replaceable wear liner',cell_x,yy-side*.071,1.04,3.46,.046,1.35,graphite)
        rect('Stainless cell rim',cell_x,yy,1.752,3.66,.165,.076,zinc)
        for x in (4.57,5.18,5.76,6.30,6.84,7.42,8.02):
            rect('Vertical wall stiffener',x,yy+side*.068,1.06,.073,.078,1.24,zinc)
            bolt((x,yy+side*.114,1.60),(0,side,0),.027)
    for side in (-1,1):
        x=cell_x+side*1.755
        rect('Cell end cladding',x,y,1.07,.12,1.80,1.35,liner)
        rect('End top rail',x,y,1.75,.175,1.86,.08,zinc)
    ripple('Conditioning slurry',4.64,7.96,y-.835,y+.835,lambda x,y:1.578+.008*math.sin(11*x+7*y),water,20,12)
    for yy in (y-.68,y+.68):
        rect('Insulated terminal ledge',cell_x,yy,1.678,3.35,.22,.095,cast)
        rect('Continuous polarity bus',cell_x,yy,1.734,3.35,.15,.038,copper,.005)
    for j,x in enumerate(slots):
        root=pose_root('Electrode cassette %d.%d'%(i+1,j+1),(x,y,seat_z))
        group=root
        cassette('E%d-%d'%(i+1,j+1))
        group=None
        if (i,j)==(1,1):
            moving_pack=root
    tab(tag+'   /   CONDITIONING',cell_x,y-.996,1.43,1.54)
    # Both polarities leave through independent insulated boots and enter guarded terminal rails.
    for k,side in enumerate((-1,1)):
        yy=y+side*.68
        rect('Touch guard over terminal feed',4.77,yy,1.746,.49,.26,.16,liner,.035)
        elbow_run('Insulated DC supply',[(4.10,yy,.27),(4.10,yy,1.28),(4.29,yy,1.28),(4.29,yy,1.72),(4.77,yy,1.72)],.057,cast,.14)
        rod('Cable gland',(4.53,yy,1.72),(4.63,yy,1.72),.075,copper,16)
    if i<2:
        y2=rows[i+1]
        elbow_run('Cell transfer spool',[(7.78,y+.93,1.39),(7.78,y2-.93,1.39)],.091,zinc)
        flange('Transfer flanges',(7.78,(y+y2)/2,1.39),(0,1,0),.141)

section('10 | Dry rectifier, covered conductors and local HMI')
rect('Rectifier plinth',2.55,-1.09,.195,1.28,2.13,.23,concrete)
rect('Ventilated DC rectifier',2.55,-1.09,1.38,1.18,2.0,2.14,liner,.052)
for i in range(2):
    y=-1.59+i*.99
    rect('Removable cabinet leaf',3.15,y,1.39,.035,.93,2.01,zinc,.018)
    for j in range(14):
        rect('Intake louvre',3.175,y,.60+j*.073,.045,.70,.027,steel,.005)
    cyl('Cooling fan aperture',2.55,y,2.45,2.49,.34,cast)
    for j in range(7):
        xx=2.55+(j-3)*.075
        rod('Fan guard',(xx,y-.21,2.50),(xx,y+.21,2.50),.009,bright)
rect('Rectifier isolator face',2.55,-2.105,1.41,.74,.059,.80,zinc)
tab('DC   /   RECTIFIER',2.55,-2.14,1.63,.61)
rect('Local disconnect',2.55,-2.18,1.27,.12,.078,.22,red)
# The guarded trunk lies between the cell shells and the clear marked west aisle.
rect('Insulated cable trench cover',4.10,-1.04,.14,.27,7.14,.12,zinc)
for side in (-1,1):
    elbow_run('DC bus in entries',[(3.10,-1.1+side*.18,.53),(3.44,-1.1+side*.18,.53),(3.44,-1.1+side*.18,-.08),(4.10,-1.1+side*.18,-.08),(4.10,-1.1+side*.18,.21)],.064,cast)
for y in rows:
    for sign in (-1,1):
        cyl('Terminal trench gland',4.10,y+sign*.68,.194,.29,.072,steel)
rect('HMI base',2.48,-3.30,.13,.52,.46,.10,zinc)
rect('HMI pedestal',2.48,-3.30,.65,.24,.23,1.04,steel)
rect('Operator terminal',2.48,-3.30,1.43,.78,.30,.62,liner,.045)
rect('Recessed screen',2.44,-3.46,1.46,.51,.025,.33,screen,.012)
for i,w in enumerate((.33,.20,.29)):
    rect('Trend indicator',2.40,-3.475,1.54-i*.071,w,.006,.014,cream,.003)
rod('HMI emergency stop',(2.76,-3.46,1.27),(2.76,-3.52,1.27),.046,red,20)
for x in (3.10,3.86):
    rect('Dry aisle edge',x,-1.26,.088,.044,7.35,.007,yellow,.001)

section('11 | Flotation, froth launder and product receiver')
fx,fy=6.28,4.37
for x in (4.97,7.58):
    for y in (3.81,4.90):
        rect('Flotation foot',x,y,.13,.35,.33,.10,zinc)
        rect('Flotation leg',x,y,.59,.17,.17,.84,steel)
rect('Flotation floor',fx,fy,.99,3.47,1.88,.16,green)
for yy in (3.48,5.26):
    rect('Flotation side wall',fx,yy,1.66,3.50,.12,1.36,green)
    rect('Flotation rim',fx,yy,2.34,3.53,.15,.07,zinc)
rect('Feed end of flotation box',4.58,fy,1.65,.13,1.76,1.37,green)
rect('Concentrate overflow weir',7.97,fy,1.54,.091,1.80,1.16,zinc)
elbow_run('Conditioned pulp delivery',[(6.30,2.415,1.16),(6.30,2.77,1.16),(5.23,2.77,1.16),(5.23,3.50,1.16)],.11,zinc)
for y in (2.53,3.32):
    flange('Conditioned slurry joint',(6.30 if y<3 else 5.23,y,1.16),(0,1,0),.166)
ripple('Flotation froth blanket',4.65,7.995,3.55,5.19,lambda x,y:2.14+.024*math.sin(16*x)*math.cos(11*y),foam,84,40)
# Low poly bubbles batched as one mesh to preserve highlights at review zoom.
verts=[];faces=[]
for i in range(1150):
    x=rng.uniform(4.70,7.95);y=rng.uniform(3.60,5.13);r=rng.uniform(.020,.065)
    z=2.145+.024*math.sin(16*x)*math.cos(11*y)
    b=len(verts);verts.append((x,y,z+r*.80))
    for j in range(7):
        a=j*math.tau/7;verts.append((x+r*math.cos(a),y+r*math.sin(a),z-.006))
    faces.extend((b,b+1+j,b+1+(j+1)%7) for j in range(7))
mesh('Mineralised froth bubbles',verts,faces,foam)
for y in (3.53,5.20):
    rect('Flotation drive bridge bearer',5.75,y,2.42,.63,.13,.15,zinc)
rect('Agitator bridge',5.75,fy,2.48,.63,1.88,.14,steel)
motor('Flotation aerator',(5.75,fy,2.55),(0,0,1),.48,.17)
cyl('Aerator shaft',5.75,fy,1.28,2.43,.062,bright)
elbow_run('Aerator intake snorkel',[(5.57,fy,2.53),(5.32,fy,2.53),(5.32,fy,2.96)],.069,zinc)
cyl('Intake cap',5.32,fy,2.94,3.00,.116,cast)
# Froth spills over a broad lip into a sloping transverse collection channel.
slab('Froth overflow apron',[(7.94,3.56,2.136),(7.94,5.17,2.136),(8.16,5.17,1.94),(8.16,3.56,1.94)],(0,0,-.02),foam)
trough('Froth launder',(8.20,5.29,1.91),(8.20,3.18,1.54),.44,.44,.21)
ripple('Rich concentrate launder',8.00,8.40,3.20,5.27,lambda x,y:1.564+(y-3.18)*.175,foam,12,22)
for y in (3.55,4.96):
    h=1.54+(y-3.18)*.175-.025
    rect('Launder pedestal',8.2,y,(h+.08)/2,.11,.12,h-.08,steel)
profile('Rich concentrate receiver',8.20,2.85,[(.10,.28),(.17,.44),(.99,.48),(1.06,.48)],green)
cyl('Concentrate receiver crown',8.20,2.85,1.056,1.075,.44,old('Dewatered filter cake'))
elbow_run('Concentrate delivery',[(8.58,2.85,.45),(9.98,2.85,.45)],.074,zinc)
elbow_run('Flotation tailings',[(6.86,5.25,1.18),(6.86,5.62,1.18),(6.86,5.62,.54),(6.86,5.99,.54)],.086,green)
flange('Tailings outlet union',(6.86,5.88,.54),(0,1,0),.144)

section('12 | Overhead travelling crane and cassette maintenance rack')
rail_x=(3.97,9.66)
run_ends=(-5.15,2.77)
beam_z=5.02
def beam(name,a,b,depth,flange_width,paint):
    a,b=V(a),V(b)
    mid=(a+b)/2
    along_x=abs(a.x-b.x)>abs(a.y-b.y)
    length=(a-b).length
    for offset in (-depth/2,depth/2):
        dims=(length,flange_width,.044) if along_x else (flange_width,length,.044)
        box(name+' flange',mid+V((0,0,offset)),dims,paint,.007)
    dims=(length,.044,depth) if along_x else (.044,length,depth)
    box(name+' web',mid,dims,paint,.004)

for x in rail_x:
    for y in run_ends:
        rect('Crane pier',x,y,.26,.58,.58,.36,concrete)
        rect('Bolted column shoe',x,y,.475,.47,.47,.07,steel)
        for dx in (-.17,.17):
            for dy in (-.17,.17):
                bolt((x+dx,y+dy,.52),(0,0,1),.03)
        rect('Portal column',x,y,2.66,.24,.25,4.34,yellow,.025)
        inside=1 if y<0 else -1
        girder('Runway knee brace',(x,y,3.91),(x,y+inside*.75,4.80),.115,.14,yellow)
    beam('Yellow runway girder',(x,-5.53,4.90),(x,3.08,4.90),.34,.23,yellow)
    rect('Bridge travel rail',x,-1.225,5.111,.067,8.60,.039,bright)
    for y in (-5.41,2.98):
        rect('Bridge rail end stop',x,y,5.23,.18,.10,.23,cast)
bridge=pose_root('Crane longitudinal travel',(0,0,0))
group=bridge
for x in rail_x:
    rect('Rolling end carriage',x,0,5.36,.29,1.08,.25,yellow)
    for y in (-.35,.35):
        rod('Crane wheel axle',(x-.14,y,5.255),(x+.14,y,5.255),.124,steel,24)
    motor('Bridge travel gearmotor',(x-.11,.27,5.43),(1,0,0),.26,.091)
for y in (-.24,.24):
    beam('Cross travel bridge',(3.79,y,5.57),(9.83,y,5.57),.39,.18,yellow)
    rect('Trolley rail',6.81,y,5.79,6.03,.063,.039,bright)
for x in (4.10,9.48):
    rect('Gantry end diaphragm',x,0,5.57,.14,.58,.30,yellow)
rect('Enclosed crane power track',6.81,.349,5.59,5.73,.087,.115,cast)
trolley=pose_root('Crane transverse travel',(0,0,0))
trolley.parent=bridge
group=trolley
rect('Trolley chassis',0,0,5.96,.75,.81,.16,steel)
for x in (-.245,.245):
    for y in (-.24,.24):
        rod('Trolley wheel',(x,y-.075,5.89),(x,y+.075,5.89),.084,bright,20)
rod('Grooved hoist drum',(-.255,0,5.80),(.255,0,5.80),.14,green,36)
for i in range(13):
    x=-.231+i*.037
    rod('Drum winding',(x,0,5.80),(x+.012,0,5.80),.149,steel,24)
motor('Wire rope hoist drive',(.27,0,5.81),(1,0,0),.33,.112)
rect('Sliding power pickup',.13,.35,5.67,.20,.085,.087,steel)
elbow_run('Hoist electrical whip',[(.13,.36,5.69),(.13,.48,5.86),(.43,.48,5.99),(.43,.04,5.98),(.43,.04,5.89)],.024,cast,.073)
group=None
rack_x,rack_y=8.88,-2.32
for x in (rack_x-.38,rack_x+.38):
    for y in (rack_y-.54,rack_y+.54):
        rect('Rack footplate',x,y,.127,.225,.22,.091,zinc)
        rect('Cassette service stand',x,y,.43,.092,.09,.53,green)
    rect('Service rack bearer',x,rack_y,.704,.11,1.46,.11,green)
    rect('Replaceable rack seating strip',x,rack_y,.7715,.098,1.29,.025,cast,.003)
    for y in (rack_y-.70,rack_y+.70):
        rect('Rack guide stop',x,y,.818,.13,.075,.16,yellow)
rect('Rack cross tie',rack_x,rack_y,.43,.82,.07,.09,green)
rack_seat=.759
# Sling roots and spreader follow the cassette. Two variable-length falls stay connected to the hook.
group=moving_pack
rect('Cassette lift spreader',0,0,1.66,.87,.16,.082,yellow)
for x in (-.35,.35):
    for y in (-.50,.50):
        rod('Lower lifting strop',(x,y,1.25),(x,0,1.64),.015,steel)
    rod('Two leg bridle',(x,0,1.69),(0,0,2.04),.017,steel)
line('Safety hook',[(0,0,2.145),(-.042,0,2.103),(-.04,0,2.03),(.01,0,2.004),(.065,0,2.055)],.022,yellow)
rod('Lower rope block axle',(0,-.079,2.20),(0,.079,2.20),.092,steel,24)
rect('Hook swivel',0,0,2.14,.081,.082,.14,yellow)
group=trolley
falls=[]
for x in (-.071,.071):
    root=pose_root('Wire rope fall',(x,0,5.76));root.parent=trolley
    group=root
    rod('Hoist rope',(0,0,0),(0,0,-1),.012,bright,12)
    falls.append(root)
group=None
travel_z=2.28
poses=[(1,6.30,rows[1],seat_z),(36,6.30,rows[1],travel_z),
       (67,rack_x,rows[1],travel_z),(87,rack_x,rack_y,travel_z),(116,rack_x,rack_y,rack_seat)]
for f,x,y,z in poses:
    moving_pack.location=(x,y,z)
    bridge.location.y=y
    trolley.location.x=x
    for item in (moving_pack,bridge,trolley):
        item.keyframe_insert(data_path='location',frame=f)
    for root in falls:
        root.scale.z=5.76-(z+2.20)
        root.keyframe_insert(data_path='scale',frame=f)
scene.frame_start=1;scene.frame_end=116
for f,s in [(1,'Seated and isolated'),(36,'Clear cell lip'),(67,'Clear cell bank'),(87,'Over rack'),(116,'Seated on service rack')]:
    scene.timeline_markers.new(s,frame=f)

section('13 | Process interfaces')
for name,point in [('Flotation concentrate',(9.98,2.85,.45)),('Flotation tailings',(6.86,5.99,.54)),
                   ('Press filtrate',(.71,-5.99,.53)),('Wash water',(2.22,5.99,.68))]:
    marker=empty(name)
    marker.location=point

def check_assembly():
    scene.frame_set(1)
    bounds=[obj.matrix_world@V(v) for obj in asset.all_objects if obj.type in {'MESH','CURVE','FONT'} for v in obj.bound_box]
    spans=[(min(v[i] for v in bounds),max(v[i] for v in bounds)) for i in range(3)]
    print('G3 source bounds:',spans,flush=True)
    assert all(abs(n-e)<.004 for pair,goal in zip(spans,[(-10,10),(-6,6)]) for n,e in zip(pair,goal)),spans
    assert all(3.79+.5<x<9.83-.5 for x in (*slots,rack_x))
    assert all(-5.53+.54<y<3.08-.54 for y in (*rows,rack_y))
    def world_corners(obj):
        return [obj.matrix_world@V(v) for v in obj.bound_box]
    chute=world_corners(bpy.data.objects['Dense concentrate chute | worn liner'])
    skip=[v for o in asset.all_objects if o.name.startswith('Direct concentrate skip') for v in world_corners(o)]
    tip=min(v.y for v in chute)
    assert min(v.y for v in skip)<tip<max(v.y for v in skip)
    assert min(v.x for v in skip)<min(v.x for v in chute)<max(v.x for v in chute)<max(v.x for v in skip)
    for f in range(1,117):
        scene.frame_set(f)
        p=moving_pack.matrix_world.translation
        t=trolley.matrix_world.translation
        assert (p.xy-t.xy).length<.002,(f,p,t)
        for fall in falls:
            assert abs((fall.matrix_world@V((0,0,-1))).z-p.z-2.20)<.002
        if 36<=f<=87:
            assert p.z-lip_z>.46
        if f==116:
            assert (p-V((rack_x,rack_y,rack_seat))).length<.001
            plates=[v for child in moving_pack.children if 'graphite electrode' in child.name for v in world_corners(child)]
            pads=[v for o in asset.all_objects if o.name.startswith('Replaceable rack seating strip') for v in world_corners(o)]
            assert abs(min(v.z for v in plates)-max(v.z for v in pads)) < .001
    print('Verified all nine cassette seats within crane travel, 116 rig poses, rack seating and physical bypass outlet.',flush=True)

check_assembly()
scene.frame_set(36)
coll=collection('Review only | light, cameras and terrain',scene)
block('Quarry bench',-70,70,-70,70,-.51,-.325,earth,.01)
world=bpy.data.worlds.new('Overcast quarry daylight')
world.use_nodes=True
scene.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.79,.83,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.50
light('Daylight',(-8,-10,16),9200,9,(1,.93,.82),(0,0,1.6))
light('Sky',(11,-6,11),5800,9,(.84,.93,1),(2,0,1.8))
light('Rim',(-5,9,11),5700,8,(1,.92,.78),(0,0,1.9))
whole=camera('Front overview',(0,0,2.13),(5.1,-26,14.2),24.4)
cellcam=camera('Cassette lift',(6.50,.05,2.30),(6.8,-11,6.15),12.10)
rackcam=camera('Service rack, east side',(7.24,-1.56,2.18),(10.2,-6.8,6.6),10.4)
wetcam=camera('Gravity and chemical lines',(-4.06,-.30,1.66),(-5.20,-15,8.8),14.9)
plan=camera('Overhead process layout',(0,0,0),(0,0,24),21.6);plan.rotation_euler=(0,0,0)
scene.render.engine='CYCLES'
scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.render.resolution_x=1536;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.68
shots=[('whole',whole,36),('cell-bank',cellcam,36),('rack',rackcam,116),('jig-and-press',wetcam,1),('plan',plan,1)]
def set_shot(s,cam,frame):
    scene.frame_set(frame)
    scene.camera=cam
    scene.render.filepath='//renders/concentrate-beneficiation-g3-'+s+'.png'
set_shot(*shots[0])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'concentrate-beneficiation-g3.blend'),compress=True)
for shot in shots:
    set_shot(*shot)
    bpy.ops.render.render(write_still=True)
