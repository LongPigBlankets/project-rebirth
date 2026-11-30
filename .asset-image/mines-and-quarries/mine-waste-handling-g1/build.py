"""Mine Waste Handling G1. Metric review source, south-facing reject port."""
import ast
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
V=Vector
rng=random.Random(597)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='01 | Complete yard'
scene.unit_settings.system='METRIC'

def helpers(path,names):
    wanted=set(names.split())
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in wanted]
    assert len(nodes)==len(wanted),path
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())

helpers(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line loft slab')
helpers(mine/'mine-control-g1/build.py','collection material textured')
helpers(mine/'mine-control-g2/build.py','surface camera light masonry')
helpers(mine/'shaft-depth-works-g1/build.py','flange bolt label elbow_run')
helpers(mine/'mine-support-g1/build.py','rubble')
helpers(mine/'concentrate-beneficiation-g1/build.py','section block ripple trough')
helpers(mine/'concentrate-beneficiation-g2/build.py','rect profile cyl tab rail motor pumph grating')
group=None
faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
asset=collection('Mine Waste Handling G1 | 20 m yard',scene)
asset.asset_mark()
asset['footprint_m']=[20.,20.]
asset['technology']='TL2'
steel=surface('Oxidised iron',[(.035,.044,.044),(.102,.118,.116),(.179,.124,.081)],6,.60,.54)
helpers(mine/'mine-control-g2/build.py','girder')
bright=material('Galvanised fasteners',(.43,.445,.41),.43,.71)
zinc=surface('Spangled galvanised sheet',[(.185,.22,.225),(.40,.425,.42),(.56,.565,.511)],5,.69,.43)
cast=surface('Worn plate',[(.076,.072,.063),(.179,.126,.083),(.228,.201,.160)],7,.53,.56)
green=surface('Worn pump enamel',[(.07,.13,.109),(.171,.239,.183),(.238,.202,.139)],6,.44,.55)
darkgreen=material('Cast motor fins',(.079,.127,.10),.53,.39)
yellow=material('Faded amber paint',(.633,.38,.094),.55,.31)
cream=material('Enamel lettering',(.83,.78,.62),.61)
red=material('Valve enamel',(.39,.141,.069),.53,.38)
blue=surface('Decant return blue-grey',[(.068,.159,.171),(.134,.258,.267)],5,.34,.54)
mortar=surface('Mineral-stained mortar',[(.154,.151,.118),(.239,.232,.176)],10)
cement=surface('Cast bench and concrete caps',[(.233,.232,.195),(.352,.343,.282),(.455,.444,.365)],8,.03,.86)
concrete=cement
apron=surface('Worn concrete apron',[(.18,.173,.145),(.273,.268,.227),(.36,.345,.285)],5,.02,.93)
earth=surface('Quarry fines',[(.093,.091,.070),(.182,.17,.131),(.28,.258,.195)],9)
roof=surface('Oxide and grey galvanised roofing',[(.138,.077,.046),(.209,.184,.137),(.336,.35,.338)],4,.52,.7)
bricks=[surface('Fired clay brick '+str(i),[(.161*k,.075*k,.042*k),(.311*k,.152*k,.083*k),(.383*k,.244*k,.141*k)],9) for i,k in enumerate((.76,.92,1.03,1.14))]
blocks=[surface('Breeze block '+str(i),[(.165*k,.159*k,.138*k),(.315*k,.305*k,.258*k)],7) for i,k in enumerate((.83,.97,1.08))]
rocks=[surface('Fractured waste rock '+str(i),[(.083*k,.086*k,.080*k),(.257*k,.261*k,.235*k),(.324*k,.302*k,.255*k)],8) for i,k in enumerate((.53,.69,.81,1.05))]
mud=surface('Silt and settled fines',[(.103,.077,.048),(.276,.191,.089)],9)
dirty=surface('Ochre suspended fines',[(.245,.125,.045),(.326,.171,.066),(.368,.202,.099)],3,.10,.27)
clear=material('Grey-green decanted water',(.135,.243,.215),.20,.19)
bs=clear.node_tree.nodes['Principled BSDF']
bs.inputs['Transmission Weight'].default_value=.36
bs.inputs['IOR'].default_value=1.333

def mark(name,xyz):
    obj=empty('Port_'+name)
    obj.location=xyz
    return obj
def pipe(name,points,r=.1,mat=None,bend=.19):
    return elbow_run(name,points,r,mat or zinc,bend)
def valve(name,xy,z,r=.16):
    x,y=xy
    cyl(name+' valve stem',x,y,z,z+.20,.030,bright)
    ring=[(x+r*math.cos(j*math.tau/24),y+r*math.sin(j*math.tau/24),z+.22) for j in range(24)]
    line(name+' handwheel',ring,.019,red,True)
    for j in range(3):rod(name+' spoke',(x,y,z+.22),ring[j*8],.011,red)
def wall(name,axis,fixed,a,b,lo,hi,palette=bricks,width=.29):
    masonry(name,axis,fixed,a,b,lo,hi,width,palette,.45 if palette is bricks else .74,.18 if palette is bricks else .34)
def cap(name,axis,fixed,a,b,z,width=.35):
    count=max(1,round((b-a)/1.30))
    for j in range(count):
        mid=a+(j+.5)*(b-a)/count
        if axis=='X':rect(name,mid,fixed,z,(b-a)/count-.013,width,.09,cement)
        else:rect(name,fixed,mid,z,width,(b-a)/count-.013,.09,cement)
def sign(text,x,y,z,w):
    rect('Stamped enamel plate',x,y,z,w,.025,.22,green,.011)
    label(text,x,y-.016,z,.116,cream)

section('01 | Bench, divided yard and slab openings')
# The slab is genuinely excavated. Its top never crosses a basin or low inlet.
cuts=[(-9.36,-4.58,-8.30,4.88),(-3.56,3.93,-6.53,7.48),(-10,-3.54,5.05,6.05)]
xs=sorted({-10,10,*(v for r in cuts for v in r[:2])})
ys=sorted({-10,10,*(v for r in cuts for v in r[2:])})
for l,r in zip(xs,xs[1:]):
    for a,b in zip(ys,ys[1:]):
        if any(x0<(l+r)/2<x1 and y0<(a+b)/2<y1 for x0,x1,y0,y1 in cuts): continue
        block('Concrete bench',l,r,a,b,-2.49,.08,apron,.003)
for x in (-7.6,-3.6,.4,4.4,8.4):
    rect('Apron expansion joint',x,-8.92,.081,.017,2.08,.004,steel,0)
for y in (-6.8,-4.1,-1.4,1.3,4.,6.7):
    rect('Apron expansion joint',7.05,y,.083,5.78,.016,.004,steel,0)
block('Rock bay floor',-9.36,-4.58,-8.30,4.88,-1.62,-1.19,cement)
block('Basin raft',-3.56,3.93,-6.53,7.48,-2.48,-2.32,cement)
block('Inlet trench floor',-10,-3.55,5.05,6.05,-1.32,-.98,cement)
for y in (5.07,6.03):rect('Trench lining',-6.78,y,-.43,6.43,.07,1.05,cement)

section('02 | Sorter receiving chute, dry tip and cart access')
dry_feed=mark('rock_reject_in',(-7,-10,.80))
dry_chute=trough('Dry rock receiving chute',(-7,-10,.80),(-7,-7.24,-.12),.72,1.18,.35)
for y in (-9.56,-8.66):
    z=.80-(y+10)*.92/2.76
    for x in (-7.29,-6.71):
        rect('Chute sole plate',x,y,.105,.24,.24,.05,zinc)
        rect('Chute stand',x,y,(z+.08)/2,.091,.105,z-.08,steel)
    girder('Chute stand knee',(-7.28,y,.15),(-6.71,y,z-.047),.06,.06,steel)
for x in (-7.345,-6.655):
    rect('Bulk connector cheek',x,-9.96,.903,.032,.08,.205,yellow)
for x in (-9.27,-4.67):
    wall('Retaining blocks','Y',x,-8.30,1.14,-1.18,1.11,blocks,.28)
    cap('Cast coping','Y',x,-8.30,1.14,1.155,.36)
    for y in (-7.78,-5.31,-2.85,-.39):
        rect('Retaining buttress',x,y,.02,.47,.43,2.20,cement)
for x0,x1 in ((-9.33,-7.64),(-6.36,-4.58)):
    wall('Dry headwall','X',-8.22,x0,x1,-1.19,.87,blocks)
for x in (-8.79,-5.11):
    rect('Stop-board slot',x,-1.73,-.19,.14,.20,1.99,steel)
for j in range(4):
    rect('Removable iron stop board',-6.95,-1.72,-1.04+j*.235,3.59,.096,.227,cast)
for x in (-8.36,-5.57):
    line('Board lift handle',[(x-.08,-1.78,-.23),(x-.08,-1.83,-.11),(x+.08,-1.83,-.11),(x+.08,-1.78,-.23)],.019,bright)
slab('Cart collection ramp',[(-9.35,-1.60,-1.15),(-4.59,-1.60,-1.15),(-4.59,4.88,.08),(-9.35,4.88,.08)],(0,0,-.11),cement)
for j in range(22):
    y=-1.42+j*.29;z=-1.15+(y+1.60)*1.23/6.48
    rod('Ramp traction groove',(-9.17,y,z+.006),(-4.78,y,z+.006),.009,cast,8)
def pile(x,y):
    core=max(0.,1.-((x+6.94)/2.27)**2-((y+4.88)/2.95)**2)
    return -1.12+1.78*core+.048*math.sin(x*6+y*2)*core
ripple('Core of reject rock pile',-9.10,-4.85,-7.96,-1.77,pile,rocks[0],27,38)
for i in range(960):
    x=rng.uniform(-9.04,-4.9);y=rng.uniform(-7.91,-1.81);z=pile(x,y)
    size=rng.uniform(.12,.41)*(1.12 if z>-.8 else .72)
    stone=rubble('Broken mine rock',(x,y,z+.045),(size*1.18,size,size*.85),rng.choice(rocks))
    stone.rotation_euler=(rng.uniform(-.43,.43),rng.uniform(-.37,.37),rng.uniform(0,math.tau))
for j in range(13):
    y=rng.uniform(-9.84,-7.33);x=-7+rng.uniform(-.19,.18)
    rubble('Stone in dry chute',(x,y,.80-(y+10)*.92/2.76+.036),(.112,.14,.082),rng.choice(rocks))
sign('ROCK TIP',-5.42,-8.385,.60,.91)

section('03 | Recessed slurry launder, settling basin and decant weir')
primary_z,decant_z=-.72,-1.04
slurry_feed=mark('tailings_in',(-10,5.55,-.28))
wet_chute=trough('Recessed slurry inlet',(-10,5.55,-.28),(-2.91,5.55,-.59),.56,.64,.21)
ripple('Slurry moving in its own trough',-10,-2.92,5.295,5.805,
       lambda x,y:-.247-(x+10)*.31/7.09+.006*math.sin(x*10),dirty,42,6)
for x in (-9.52,-7.54,-5.56,-3.81):
    h=-.28-(x+10)*.31/7.09-.035
    rect('Wet channel saddle',x,5.55,h-.038,.12,.78,.076,steel)
    for y in (5.29,5.81):rect('Launder support leg',x,y,(-.98+h)/2,.07,.07,h+.98,steel)
for y in (5.02,6.08):
    rail('Low channel guarding',(-9.93,y,.081),(-3.75,y,.081))
# West wall breaks at the low feed so the launder can actually cross it.
for a,b in ((-6.52,5.04),(6.06,7.48)):
    wall('West basin lining','Y',-3.47,a,b,-2.32,.20)
    cap('Masonry coping','Y',-3.47,a,b,.245)
wall('Below inlet opening','Y',-3.47,5.04,6.06,-2.32,-.61)
wall('East basin lining','Y',3.83,-6.52,7.48,-2.32,.20)
cap('Masonry coping','Y',3.83,-6.52,7.48,.245)
for y in (-6.42,7.38):
    wall('Brick end wall','X',y,-3.54,3.92,-2.32,.20)
    cap('End coping','X',y,-3.54,3.92,.245)
for a,b in ((-3.34,-.83),(.68,3.68)):
    wall('Weir side pier','X',.41,a,b,-2.32,.085)
    cap('Weir coping','X',.41,a,b,.13)
wall('Lowered decant sill','X',.41,-.83,.68,-2.32,-.77)
block('Iron weir crest',-.84,.69,.256,.56,-.785,-.738,cast)
def wet_surface(z):
    return lambda x,y:z+.007*math.sin(7*x+3*y)+.004*math.sin(5*y-x)
ripple('Dirty settling cell',-3.325,3.685,.552,7.237,wet_surface(primary_z),dirty,75,66)
ripple('Decant water surface',-3.325,3.685,-6.275,.266,wet_surface(decant_z),clear,74,67)
slab('Overflow sheet',[(-.815,.56,-.710),(.665,.56,-.710),(.665,.252,-.720),(-.815,.252,-.720)],(0,0,-.018),dirty)
slab('Falling decant water',[(-.815,.261,-.72),(.665,.261,-.72),(.635,.125,-1.045),(-.785,.125,-1.045)],(0,.011,0),clear)
for j in range(24):
    x=-.78+j*.06
    rod('Water threads at weir',(x,.256,-.724),(x+.012,.136,-1.035),.006,zinc,8)
slab('Slurry entering basin',[(-2.94,5.30,-.550),(-2.94,5.80,-.550),(-2.81,5.79,-.731),(-2.81,5.31,-.731)],(0,0,-.014),dirty)
# Reserve a higher north approach, with a manual drop chute into the same first cell.
high_feed=mark('upper_tailings_in',(-1.26,10,.64))
trough('Raised tailings drop',(-1.26,10,.64),(-1.26,6.83,.316),.48,.52,.18)
for y in (9.63,8.23):
    h=.64-(10-y)*.324/3.17
    for x in (-1.45,-1.07):
        rect('Bolt-down drop chute bracket',x,y,(h+.08)/2,.067,.078,h-.08,steel)
        for z in (.29,.40,.51):bolt((x,y-.047,z),(0,-1,0),.012)
# Light, dark railings like the concept. One opening serves the suction pipe.
for a,b in [((-3.53,-6.63),(3.90,-6.63)),((-3.70,-6.55),(-3.70,4.84)),
            ((4.08,-6.54),(4.08,-4.29)),((4.08,-3.01),(4.08,7.49)),
            ((-3.59,7.63),(-1.66,7.63)),((-.86,7.63),(3.99,7.63))]:
    start,end=V((*a,.08)),V((*b,.08))
    for dz in (.52,1.02):
        rod('Basin rail',start+V((0,0,dz)),end+V((0,0,dz)),.024,steel,16)
    n=math.ceil((end-start).length/1.65)
    for j in range(n+1):
        v=start.lerp(end,j/n)
        rod('Basin stanchion',v,v+V((0,0,1.035)),.028,steel)
        rect('Bolted rail foot',v.x,v.y,.106,.145,.145,.052,zinc)
# A dedicated suction riser can withdraw settled sludge without dipping into the decant cell.
pipe('Sludge extraction riser',[(2.91,6.52,-2.18),(2.91,6.52,.68),(3.13,6.52,.68),(3.13,7.93,.68),(3.13,7.93,.51)],.091,cast)
flange('Capped sludge cleanout',(3.13,7.93,.49),(0,0,1),.142)
rect('Cleanout coupling stand',3.13,7.93,.28,.17,.17,.39,steel)
sign('SETTLING  /  DECANT',.12,-6.604,-.02,1.67)

section('04 | Water return pump, strainer and corrugated shelter')
su,dis=pumph('Decant transfer',5.64,-3.66,.76,1.37)
sx,sy=2.65,-3.66
strainer_top,strainer_bottom=-1.38,-1.93
pipe('Continuous suction pipe',[(sx,sy,strainer_top),(sx,sy,.76),su],.100,blue,.25)
flange('Suction line flange',(4.42,sy,.76),(1,0,0),.164)
flange('Strainer neck',(sx,sy,strainer_top),(0,0,1),.146)
for z in (strainer_bottom,-1.70,strainer_top):
    cyl('Pump strainer retaining band',sx,sy,z-.018,z+.018,.212,bright)
cyl('Strainer bottom cap',sx,sy,strainer_bottom-.028,strainer_bottom,.215,cast)
profile('Strainer top reducer',sx,sy,[(strainer_top-.028,.21),(strainer_top+.031,.117)],zinc,32)
for j in range(32):
    a=math.tau*j/32
    x=sx+.201*math.cos(a);y=sy+.201*math.sin(a)
    rod('Slotted intake basket rod',(x,y,strainer_bottom),(x,y,strainer_top),.010,bright,8)
for z in (-1.84,-1.78,-1.61,-1.53,-1.46):
    pts=[(sx+.202*math.cos(j*math.tau/36),sy+.202*math.sin(j*math.tau/36),z) for j in range(36)]
    line('Strainer screen wire',pts,.006,steel,True)
pipe('Process water return',[dis,(5.64,sy,1.39),(5.64,-5.33,1.39),(5.64,-5.33,.68),(10,-5.33,.68)],.102,blue,.18)
for x in (6.21,7.61,9.42):
    rect('Water line stool',x,-5.33,.319,.091,.12,.476,steel)
    rect('Water line shoe',x,-5.33,.556,.23,.17,.049,zinc)
    flange('Return pipe joint',(x+.10,-5.33,.68),(1,0,0),.156)
valve('Return isolation',(7.29,-5.33),.77)
mark('process_water_out',(10,-5.33,.68))
for x in (5.03,7.80):
    for y in (-4.66,-2.42):
        h=2.47+(y+4.66)*.14
        rect('Shelter base',x,y,.14,.27,.26,.12,cement)
        rect('Angle post',x,y,(h+.19)/2,.078,.085,h-.19,steel)
        girder('Canopy knee',(x,y,h-.43),(x+(.38 if x<6 else -.38),y,h-.075),.063,.067,steel)
for y in (-4.66,-3.54,-2.42):
    h=2.47+(y+4.66)*.14
    rect('Canopy purlin',6.41,y,h,3.31,.075,.095,steel)
for x in (5.03,7.80):
    girder('Canopy rafter',(x,-4.83,2.40),(x,-2.25,2.76),.083,.105,steel)
for panel in range(4):
    vs=[];fs=[]
    for j in range(53):
        x=4.64+panel*.892+j*.892/52
        for y in (-5.03,-2.04):
            z=2.57+(y+4.66)*.14+.038*math.cos(j*math.tau/6.5)
            vs.append((x,y,z+panel*.0014))
        if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
    ob=mesh('Overlapping corrugated iron sheet',vs,fs,roof)
    ob.modifiers.new('Sheet edge','SOLIDIFY').thickness=.015
rect('Pump switch box',7.73,-2.46,1.31,.48,.21,.62,green)
for j,m in enumerate((red,green,yellow)):
    rod('Push button',(7.63+j*.095,-2.57,1.32),(7.63+j*.095,-2.59,1.32),.026,m,16)
pipe('Motor conduit',[(7.73,-2.44,1.04),(7.73,-2.44,.24),(6.46,-2.44,.24),(6.46,-3.43,.24),(6.46,-3.43,.70)],.027,steel,.059)

section('05 | Gas reception, cyclone and removable dust drum')
gx,gy=5.69,3.65
def collar(name,x,y,z,r,mat=zinc):
    cyl(name,x,y,z-.029,z+.029,r,mat,64)
def shell_joint(name,x,y,z,r,n=14):
    collar(name,x,y,z,r)
    for j in range(n):
        a=j*math.tau/n
        bolt((x+(r-.045)*math.cos(a),y+(r-.045)*math.sin(a),z+.032),(0,0,1),.022)
def ductbracket(x,y,top):
    rect('Iron duct pedestal base',x,y,.145,.35,.37,.13,cement)
    rect('Duct support column',x,y,(top+.21)/2,.12,.14,top-.21,steel)
    rect('Duct saddle bearer',x,y,top,.54,.17,.073,zinc)
for x in (gx-.93,gx+.93):
    for y in (gy-.90,gy+.90):
        rect('Cyclone support footing',x,y,.17,.49,.51,.18,cement)
        rect('Column sole plate',x,y,.293,.38,.41,.063,zinc)
        rect('Riveted column web',x,y,2.02,.097,.16,3.48,steel)
        for dy in (-.085,.085):rect('Rolled frame flange',x,y+dy,2.02,.16,.025,3.48,steel)
        for dx in (-.12,.12):
            for dy in (-.14,.14):bolt((x+dx,y+dy,.326),(0,0,1),.024)
    girder('Frame side diagonal',(x,gy-.90,.37),(x,gy+.90,3.70),.083,.093,steel)
    rect('Cyclone saddle frame',x,gy,3.73,.17,2.10,.18,steel)
for y in (gy-.90,gy+.90):rect('Cyclone transverse bearer',gx,y,3.73,2.02,.18,.18,steel)
profile('Galvanised cyclone',gx,gy,[(1.62,.221),(1.78,.264),(3.69,1.01),(3.77,1.073),(5.51,1.073),(5.64,.96),(5.88,.46)],zinc)
for z,r in ((1.70,.268),(2.50,.57),(3.77,1.115),(4.60,1.088),(5.50,1.11)):
    if z in (3.77,5.50):shell_joint('Riveted cyclone seam',gx,gy,z,r,22)
    else:collar('Rolled shell joint',gx,gy,z,r)
for j in range(11):
    a=math.tau*j/11
    rod('Cyclone folded seam',(gx+1.073*math.cos(a),gy+1.073*math.sin(a),3.82),
        (gx+1.073*math.cos(a),gy+1.073*math.sin(a),5.47),.010,bright,8)
profile('Dust drum',gx,gy,[(.25,.38),(.28,.452),(1.20,.452),(1.26,.435)],green,48)
for z in (.33,.62,1.10,1.255):collar('Drum strengthening hoop',gx,gy,z,.464,steel)
profile('Dust drum lid and flexible docking sleeve',gx,gy,[(1.252,.445),(1.32,.27),(1.39,.214),(1.66,.214)],cast,40)
for z in (1.40,1.46,1.52,1.58):collar('Docking sleeve fold',gx,gy,z,.229,cast)
rect('Dust drum trolley',gx,gy,.218,1.03,1.05,.09,zinc)
for x in (gx-.37,gx+.37):
    for y in (gy-.38,gy+.38):
        rod('Drum trolley wheel',(x-.039,y,.147),(x+.039,y,.147),.066,cast,20)
sign('DUST',gx,gy-.46,.87,.45)
mark('mine_exhaust_in',(10,1,1.55))
pipe('Dusty mine exhaust inlet',[(10,1,1.55),(4.87,1,1.55),(4.87,1,4.97),(4.87,3.34,4.97)],.252,zinc,.44)
rect('Tangential entry transition',4.87,3.22,4.97,.55,.74,.57,zinc,.038)
for x in (9.71,7.95,6.02):
    flange('Exhaust joint',(x,1,1.55),(1,0,0),.30)
for x in (6.68,9.18):ductbracket(x,1,1.267)
for z in (2.28,4.27):flange('Vertical duct joint',(4.87,1,z),(0,0,1),.30)
pipe('Cyclone outlet to lower scrubber',[(gx,gy,5.85),(gx,gy,6.58),(gx,5.60,6.58),
     (7.47,5.60,6.58),(7.47,5.60,2.10),(8.58,5.60,2.10)],.262,zinc,.40)
for p,n in [((gx,gy,6.04),(0,0,1)),((gx,4.75,6.58),(0,1,0)),((6.68,5.60,6.58),(1,0,0)),
            ((7.47,5.60,5.70),(0,0,1)),((7.47,5.60,3.26),(0,0,1))]:
    flange('Flanged gas duct',p,n,.316)
ductbracket(6.93,5.60,6.28)

section('06 | Compatible gas scrubber, stack and isolated liquor services')
vx,vy=8.59,6.10
block('Scrubber containment floor',7.65,9.95,4.59,8.72,.08,.203,cement)
for y in (4.65,8.65):rect('Wash liquor bund',8.80,y,.354,2.30,.115,.30,cement)
for x in (7.71,9.89):rect('Wash liquor bund',x,6.65,.354,.115,3.94,.30,cement)
profile('Scrubber shell and dished head',vx,vy,[(.204,.70),(.34,.85),(1.05,.90),(3.86,.90),(4.00,.82),(4.17,.62),(4.25,.29)],green)
for z,r in ((.35,.89),(1.10,.916),(3.24,.924),(3.86,.945)):
    shell_joint('Scrubber bolted joint',vx,vy,z,r,14)
rod('Scrubber access neck',(vx,vy-.83,2.44),(vx,vy-.97,2.44),.284,green,40)
flange('Scrubber manway',(vx,vy-.99,2.44),(0,-1,0),.337)
line('Scrubber cover pull',[(vx-.09,vy-1.04,2.47),(vx-.09,vy-1.12,2.47),(vx+.09,vy-1.12,2.47),(vx+.09,vy-1.04,2.47)],.020,bright)
profile('Treated exhaust stack',vx,vy,[(4.21,.30),(4.37,.255),(6.81,.255),(6.89,.275)],zinc)
for z in (4.39,5.39,6.72):collar('Stack collar',vx,vy,z,.29,steel)
for j in range(3):
    a=j*math.tau/3; x=vx+.23*math.cos(a);y=vy+.23*math.sin(a)
    rod('Cowl standoff',(x,y,6.85),(x,y,7.13),.026,steel)
profile('Stack rain cowl',vx,vy,[(7.09,.424),(7.115,.42),(7.27,.05)],zinc)
# Positive flow comes from the upstream exhaust duct; the wet skid has its own liquid loop.
profile('Spent wash liquor sump',8.62,7.99,[(.205,.37),(.32,.48),(1.41,.48),(1.47,.41),(1.53,.19)],zinc)
for z in (.36,1.39):collar('Wash sump rim',8.62,7.99,z,.505)
pipe('Scrubber drain to sump',[(8.62,6.89,.70),(8.62,7.58,.70)],.080,cast)
su2,dis2=pumph('Wash recirculation',9.16,7.46,.64,.77)
pipe('Recirculation suction',[(8.82,7.65,.64),(8.82,7.46,.64),su2],.057,steel)
pipe('Scrubber liquor spray header',[dis2,(9.16,7.46,1.14),(9.50,7.46,1.14),(9.50,6.68,1.14),(9.50,6.68,3.54),(9.16,6.63,3.54)],.054,green)
pipe('Spent liquor draw off',[(8.62,8.40,.53),(8.62,9.05,.53),(10,9.05,.53)],.068,green)
valve('Spent wash isolation',(9.42,9.05),.57,.135)
mark('spent_scrubber_liquor_out',(10,9.05,.53))
# Other gas is transferred through a closed branch before the treatment equipment.
pipe('Separate gas transfer',[(8.45,1,1.55),(8.45,1,2.13),(8.45,1.86,2.13),(10,1.86,2.13)],.108,steel,.19)
flange('Gas take-off valve body',(9.31,1.86,2.13),(1,0,0),.166)
valve('Transfer gas',(9.31,1.86),2.22)
mark('gas_transfer_out',(10,1.86,2.13))
# Hold incompatible liquid in a closed receiver on its own curbed pad in the dry service corner.
block('Holding tank curb bed',5.13,8.44,-9.1,-6.46,.08,.168,cement)
for y in (-9.04,-6.52):rect('Holding pad bund',6.78,y,.28,3.31,.110,.22,cement)
for x in (5.19,8.38):rect('Holding pad bund',x,-7.78,.28,.11,2.52,.22,cement)
hx,hy=6.80,-7.75
for x in (hx-.71,hx+.71):
    rect('Holding tank saddle',x,hy,.46,.20,.92,.58,steel)
rod('Isolated liquor holding tank',(5.66,hy,1.13),(7.94,hy,1.13),.619,green,56)
for x in (5.69,6.10,7.48,7.90):rod('Holding tank band',(x-.027,hy,1.13),(x+.027,hy,1.13),.641,zinc,48)
cyl('Holding tank hatch',hx,hy,1.64,1.81,.235,zinc)
pipe('Separate process liquor inlet',[(10,-7.75,.53),(8.54,hy,.53),(8.54,hy,1.13),(7.87,hy,1.13)],.076,cast)
flange('Liquor inlet union',(9.02,hy,.53),(1,0,0),.131)
mark('segregated_liquor_in',(10,hy,.53))
sign('LIQUOR  /  HOLD',hx,hy-.61,1.12,1.21)
pipe('Segregated liquor collection',[(7.83,hy,.93),(8.19,hy,.93),(8.19,-8.69,.93),(8.19,-8.69,.51),(10,-8.69,.51)],.076,cast)
valve('Liquor collection valve',(9.18,-8.69),.56,.135)
mark('segregated_liquor_out',(10,-8.69,.51))
for dz in (.52,1.02):
    rod('Rail spanning suction connection',(4.08,-4.29,.08+dz),(4.08,-3.01,.08+dz),.024,steel)
# Take-off before the main isolator allows a separate transfer destination.
flange('Collector line isolator',(7.63,1,1.55),(1,0,0),.315)
valve('Collector isolator',(7.63,1),1.85,.165)

section('07 | Yard implements')
def append_collection(path,name):
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        assert name in src.collections,name
        dst.collections=[name]
    return dst.collections[0]
def instance(name,source,dest,offset,angle=0):
    obj=bpy.data.objects.new(name,None)
    obj.instance_type='COLLECTION';obj.instance_collection=source
    dest.objects.link(obj);obj.location=offset;obj.rotation_euler.z=angle
    return obj
barrow=append_collection(repo/'.asset-image/wheelbarrow/builds/wheelbarrow-v1.blend','Wheelbarrow | regular')
instance('Crew wheelbarrow',barrow,coll,(-6.3,4.44,.09),math.radians(81))
rod('Shovel handle',(-4.27,-7.27,.31),(-4.67,-7.20,1.35),.031,cast)
slab('Shovel blade',[(-4.43,-7.27,.36),(-4.16,-7.27,.36),(-4.05,-7.29,.12),(-4.19,-7.30,.09)],(0,.019,0),zinc)
# Review fixtures and independent scenes. The source yard collection excludes neighbouring machines.
coll=collection('Review | quarry daylight',scene)
world=bpy.data.worlds.new('Neutral quarry daylight');world.use_nodes=True;scene.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.67,.75,.83,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.38
light('Diffuse afternoon sun',(-12,-11,19),11600,9,(1.,.89,.76),(0,0,.8))
light('Open sky',(10,-7,11),5400,9,(.77,.88,1.),(2,0,1.))
light('Warm quarry bounce',(-2,12,13),6000,8,(1.,.93,.80),(2,0,1.6))
block('Lowest ground',-100,100,-100,100,-2.61,-2.50,earth,0)
land=collection('Review | level outside bench',scene)
coll=land
for x0,x1,y0,y1 in [(-100,-10,-100,100),(10,100,-100,100),(-10,10,-100,-10),(-10,10,10,100)]:
    block('Quarry surface',x0,x1,y0,y1,-2.50,-.038,earth,0)
coll=collection('Review | cameras',scene)
whole=camera('Complete three-route yard',(0,0,1.0),(14,-28,21),29.4)
wetcam=camera('Slurry intake to two settling cells',(-1.52,2.43,-.21),(-9,-14,13),18.8)
gascam=camera('Exhaust, dust collection and gas washing',(7.12,4.46,3.46),(8,-14,7),14.15)
plan=camera('20 m site layout',(0,0,0),(0,0,26),31.5);plan.rotation_euler=(0,0,0)
# Camera clipping exposes the actual submerged geometry at y=-4.02 m.
cutcam=camera('Section at pump suction',(4.70,-3.66,.15),(0,-12,0),8.42)
cutcam.data.clip_start=11.64
joincam=camera('Working sorter to dry receiving lip',(-7.13,-9.42,.62),(3.28,6.85,5.21),5.85)
wjoincam=camera('Separate beneficiation slurry connection',(-9.62,5.52,-.22),(-4.5,-7.5,5.4),7.55)
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True
scene.render.resolution_x=1536;scene.render.resolution_y=1056;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.39
scene.camera=whole
pair=scene.copy();pair.name='02 | Upstream connections'
pair.collection.children.unlink(land)
coll=collection('Review | neighbouring machines',pair)
sorter=append_collection(repo/'art_source/ore_sorter/ore_sorter_g1.blend','Ore Sorter G1 | complete asset')
jig=append_collection(repo/'art_source/concentrate_beneficiation/concentrate_beneficiation_g1.blend','Concentrate Beneficiation G1 | physical hand jig')
def authored_matrix(obj):
    transform=obj.matrix_basis.copy()
    while obj.parent:
        transform=obj.parent.matrix_basis @ obj.matrix_parent_inverse @ transform
        obj=obj.parent
    return transform

def connect(name,source,marker,receiver):
    ref=source.all_objects[marker]
    offset=receiver.location-authored_matrix(ref).translation
    inst=instance(name,source,coll,offset)
    bpy.context.view_layer.update()
    assert (offset+authored_matrix(ref).translation-receiver.location).length<.0001
    assert all(abs(n/2-round(n/2))<.001 for n in offset[:2]),offset
    return inst
sorter_instance=connect('Installed Ore Sorter G1',sorter,'Port_reject_out',dry_feed)
jig_instance=connect('Installed Concentrate Beneficiation G1',jig,'Port_tailings_out',slurry_feed)
# Provide a level background around both upstream assets, keeping the jig excavation open.
for a,b,c,d in [(-75,-22,-75,75),(-22,-10,-75,2),(-22,-10,10,75),(-10,75,-75,-10),
                (-10,75,10,75),(10,75,-10,10)]:
    block('Connection review terrain',a,b,c,d,-2.50,-.038,earth,0)

section_view=scene.copy();section_view.name='03 | Suction cross-section'
section_view.collection.children.unlink(land)
coll=collection('Review | water section and dimension lines',section_view)
glass=material('Section tint',(.16,.37,.33),.42)
nt=glass.node_tree
mix=nt.nodes.new('ShaderNodeMixShader');transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
mix.inputs[0].default_value=.15
nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
# Fill the cut from inside the basin. Ordinary exterior lighting cannot reach
# faces revealed only by the camera near plane.
light('Underwater section fill',(1.6,-5.42,-1.56),145,1.8,(.80,.92,.99),(2.7,-3.65,-1.62))
light('Basket side fill',(3.38,-5.24,-1.83),54,.7,(1,.89,.73),(2.66,-3.66,-1.7))
def section_ink(name,rgb):
    m=material(name,rgb)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(*rgb,1)
    bs.inputs['Emission Strength'].default_value=.95
    return m
cut_concrete=section_ink('Section concrete',(.29,.266,.21))
hatch=section_ink('Section hatching',(.160,.147,.117))
measure=section_ink('Measured water cover',(.82,.90,.80))
front=-4.012
mesh('Sliced apron and retaining wall',[(3.68,front,-2.49),(11,front,-2.49),(11,front,.08),(3.68,front,.08)],[(0,1,2,3)],cut_concrete)
for i in range(23):
    left=3.69+i*.32
    h=min(2.54,(10.9-left)*3)
    if h>.03:rod('Hatched foundation',(left,front-.003,-2.48),(left+h/3,front-.003,-2.48+h),.007,hatch,8)
mesh('Sliced basin bed',[(-3.32,front,-2.49),(3.68,front,-2.49),(3.68,front,-2.32),(-3.32,front,-2.32)],[(0,1,2,3)],cut_concrete)
layers=section_view.view_layers[0].layer_collection.children[asset.name]
for layer in layers.children:
    if layer.name.startswith(('05 |','06 |')):layer.exclude=True
mesh('Water column in section',[(-3.32,front,-2.32),(3.68,front,-2.32),(3.68,front,decant_z),(-3.32,front,decant_z)],[(0,1,2,3)],glass)
rod('Decant level in section',(-3.32,front,decant_z),(3.68,front,decant_z),.012,blue,12)
for z in (decant_z,strainer_top+.031):rod('Section tick',(1.93,front,z),(2.19,front,z),.011,measure,10)
rod('Strainer submergence dimension',(2.06,front,decant_z),(2.06,front,strainer_top+.031),.009,measure,10)
label('0.31 m',1.69,front-.006,-1.23,.131,measure)
# Do not bake render scenery or the section tint into the asset collection.
bpy.context.window.scene=scene
bpy.context.view_layer.update()
bounds=[o.matrix_world@V(p) for o in asset.all_objects if o.type in {'MESH','FONT','CURVE'} for p in o.bound_box]
span=[(min(p[i] for p in bounds),max(p[i] for p in bounds)) for i in range(3)]
assert all(abs(n-e)<.003 for pair_,wanted in zip(span,[(-10,10),(-10,10)]) for n,e in zip(pair_,wanted)),span
def mouth_vertices(obj,axis,val):
    matrix=authored_matrix(obj)
    return [matrix@v.co for v in obj.data.vertices if abs((matrix@v.co)[axis]-val)<.0001]
def lip(obj,axis,val):
    verts=mouth_vertices(obj,axis,val)
    top=max(v.z for v in verts)
    edge=[v for v in verts if abs(v.z-top)<.0001]
    return sum(edge,V((0,0,0)))/len(edge)
dry_lip=lip(dry_chute[0],1,-10)
sort_liner=sorter.all_objects['Reject delivery liner']
sort_lip=sorter_instance.location+lip(sort_liner,1,2)
wet_lip=lip(wet_chute[0],0,-10)
assert (dry_lip-sort_lip).length<.001 and (dry_lip-dry_feed.location).length<.001
assert (wet_lip-slurry_feed.location).length<.001
basket_high=max((o.matrix_world@V(p)).z for o in asset.all_objects if o.name.startswith(('Pump strainer retaining','Strainer top reducer','Slotted intake basket','Strainer screen wire')) for p in o.bound_box)
assert decant_z-basket_high>.30 and strainer_bottom-.028+2.32>.35
assert primary_z>decant_z and wet_lip.z>primary_z
print('Verified yard bounds, dry lip, slurry lip, basket cover and bed clearance:',span,tuple(dry_lip),tuple(wet_lip),decant_z-basket_high,strainer_bottom-.028+2.32,flush=True)
shots=[('whole',scene,whole),('slurry',scene,wetcam),('gas',scene,gascam),('pump-section',section_view,cutcam),
       ('sorter-handoff',pair,joincam),('slurry-handoff',pair,wjoincam),('plan',scene,plan)]
scene.camera=whole;scene.render.filepath='//renders/mine-waste-handling-g1-whole.png'
pair.camera=joincam;section_view.camera=cutcam
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'mine-waste-handling-g1.blend'),compress=True)
selected=set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else set()
for name,sc,cam in shots:
    if selected and name not in selected: continue
    bpy.context.window.scene=sc;sc.camera=cam;sc.render.filepath='//renders/mine-waste-handling-g1-'+name+'.png'
    bpy.ops.render.render(write_still=True,scene=sc.name)
