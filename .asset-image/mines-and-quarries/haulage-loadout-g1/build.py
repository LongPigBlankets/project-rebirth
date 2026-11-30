"""Rebuild the TL2 yard and its vehicle fit scenes. Run in background Blender."""
import ast
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
repo = base.parents[2]
mine = base.parent
rng = random.Random(237)
bpy.ops.wm.read_factory_settings(use_empty=True)
hero = bpy.context.scene
hero.name = '01 | Pickup at raised dock'
cart_view = bpy.data.scenes.new('02 | Motorised cart at dock')
reverse = bpy.data.scenes.new('03 | Three direct feeds')
overhead = bpy.data.scenes.new('04 | Rail and vehicle plan')
docked = bpy.data.scenes.new('05 | Ore sorter mating faces')
scenes = (hero, cart_view, reverse, overhead, docked)
for sc in scenes:
    sc.unit_settings.system = 'METRIC'

def reuse(file, names):
    nodes = [n for n in ast.parse(file.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(file), 'exec'), globals())

reuse(repo/'.asset-image/pickups/build_pickup.py', 'empty setup finish mesh box slab rod line loft')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
steel = surface('Riveted bin plate | blue-black iron',[(.027,.032,.035),(.085,.098,.099),(.15,.138,.111)],5,.56,.55)
edge = surface('Rolled angles | dark graphite',[(.03,.034,.032),(.071,.080,.077),(.22,.17,.105)],6,.63,.55)
bright = material('Cut and rubbed steel',(.32,.31,.273),.43,.68)
oxide = surface('Hoisting iron | red oxide primer',[(.106,.042,.022),(.286,.085,.043),(.43,.17,.086)],6,.43,.59)
yellow = surface('Aged ochre enamel',[(.28,.15,.044),(.58,.34,.088),(.73,.53,.22)],7,.23,.62)
concrete = surface('Load-bearing cast concrete',[(.21,.20,.172),(.39,.378,.33),(.47,.465,.408)],10)
mortar = surface('Grey bedding mortar',[(.14,.14,.12),(.32,.31,.27)],9)
bricks = [surface('Reclaimed red brick '+str(i),[(.16*f,.054*f,.03*f),(.39*f,.17*f,.087*f)],7) for i,f in enumerate((.72,.9,1.,1.22))]
gravel = surface('Wheel lane | crushed stone',[(.12,.105,.082),(.29,.267,.214),(.40,.384,.32)],22)
ore = surface('Ironstone',[(.125,.042,.022),(.40,.156,.047),(.54,.28,.11)],6)
stone = surface('Broken host rock',[(.09,.099,.095),(.27,.29,.274),(.39,.382,.335)],7)
umber = surface('Ore skip | worn plate',[(.095,.068,.043),(.237,.167,.098),(.345,.225,.117)],7,.48,.64)
wire = material('Greased wire rope',(.073,.064,.052),.46,.61)
port_paint = material('Bulk fitting | sage band',(.33,.41,.275),.65,.18)
faces = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(mine/'mine-control-g2/build.py','masonry girder')
reuse(mine/'pit-development-g1/build.py','rock')
works = coll = collection('Haulage and Loadout G1 | module only', *scenes)
works.asset_mark()
works.asset_data.description='TL2 rail-mounted hand cranes, three bulk receiving cells and a vehicle dock on an 8 × 12 m yard.'
root = group = empty('Haulage and Loadout G1')
root['footprint_m'] = [8,12]

# The dock ends flush at the east site boundary. Vehicles stop on adjoining terrain.
inlet_gain = 1.0
bin_gain = 2.25
dock_shift = inlet_gain + bin_gain
bin_back = -3.21 + inlet_gain
bin_front = -1.43 + dock_shift
bin_center = (bin_back + bin_front)/2
bin_span = bin_front-bin_back
specs={row['id']:row for row in json.loads((repo/'data/catalog/buildings.json').read_text())}
sorter=specs['ore_sorter_g1']
discharge=next(p for p in sorter['ports'] if p['id']=='primary_ore_out')
feed_height=float(discharge['height'])
dock_edge=.75+dock_shift
root['inlet_approach_gain_m']=inlet_gain
root['cubby_width_gain_m']=bin_gain

def section(name, parent=None):
    global group
    group = empty(name)
    group.parent = parent or root
    return group

def pin(name, position, normal, radius=.025):
    a = Vector(position)
    return rod(name,a,a+Vector(normal)*.023,radius,bright,8,.002)

def plate_wall(name, x, lo, hi, z0,z1, mat):
    box(name,(x,(lo+hi)/2,(z0+z1)/2),(.07,hi-lo,z1-z0),mat,.009)

def wheel_y(name, x,y,z,r,mat,width=.085):
    return rod(name,(x,y-width/2,z),(x,y+width/2,z),r,mat,24,.003)

section('Footprint')
box('8 × 12 m gravel bench',(0,0,-.094),(8,12,.188),gravel,.025)
section('Raised dock and access').location.x=dock_shift
masonry('Dock brick retaining wall','Y',.57,-5.0,5.72,.07,.71,.27,bricks,.32,.085)
box('Continuous concrete strip footing',(-.44,.36,.066),(2.38,10.84,.132),concrete,.015)
for i in range(9):
    y=-4.44+i*1.19
    box('Precast dock slab',(-.46,y,.765),(2.42,1.18,.17),concrete,.012)
for x in (-1.47,-.55):
    masonry('Under-deck pier strip','Y',x,-5.0,5.72,.115,.70,.23,bricks,.32,.093)
for i in range(5):
    z=(i+1)*.17
    box('Dock end stair',(-.84,-5.87+i*.203,z/2),(.94,.215,z),concrete,.008)
for x in (-1.33,-.35):
    for y,z in ((-5.9,.17),(-5.03,.85)):
        rod('Stair stanchion',(x,y,z),(x,y,z+.87),.028,edge)
    girder('Stair handrail',(x,-5.94,1.02),(x,-4.96,1.76),.045,.045,edge)
for i in range(6):
    box('Rub rail at truck dock',(.735,-4.32+i*1.78,.70),(.03,1.60,.13),edge,.006)
for y in (-4.60,1.60,4.68):
    box('Dock edge alignment mark',(.67,y,.853),(.10,.46,.006),yellow,.001)

def channel(name, a, b, half, depth, mat):
    # U-shaped, open transfer fitting running along x.
    x,y,z=a; xx,yy,zz=b
    slab(name+' bed',[(x,y-half,z),(xx,yy-half,zz),(xx,yy+half,zz),(x,y+half,z)],(0,0,-.032),mat)
    for s in (-1,1):
        slab(name+' cheek',[(x,y+s*half,z),(xx,yy+s*half,zz),(xx,yy+s*half,zz+depth),(x,y+s*half,z+depth)],(0,-s*.023,0),mat)

def gate(cy):
    # A rack-driven sliding gate closes a real opening in the front plate.
    for s in (-1,1):
        box('Gate runner',(-1.367,cy+s*.318,1.67),(.111,.052,.72),edge,.004)
    box('Gated discharge blade',(-1.36,cy,1.70),(.046,.57,.58),steel,.007)
    x=-1.253; y=cy+.23
    box('Rack on gate',(x-.056,y,1.71),(.072,.054,.55),bright,.002)
    for j in range(9):
        box('Rack tooth',(x-.014,y,1.49+j*.049),(.032,.066,.015),edge,.002)
    wheel_y('Gate pinion',x+.048,y,1.79,.078,oxide)
    rod('Pinion spindle',(x+.049,y-.09,1.79),(x+.049,y+.13,1.79),.027,bright)
    for s in (-1,1):
        box('Spindle bearing lug',(x+.046,y+s*.076,1.79),(.12,.029,.14),edge)
        girder('Bearing stand to faceplate',(-1.405,y+s*.076,1.72),(x+.046,y+s*.076,1.77),.048,.043,edge)
    a=(x+.05,y+.13,1.79); b=(x+.356,y+.13,2.10)
    girder('Long hand lever',a,b,.034,.048,oxide)
    rod('Hand lever grip',b,(b[0]+.095,b[1],b[2]+.082),.031,yellow)
    channel('Short draw-off spout',(-1.415,cy,1.48),(-1.095,cy,1.42),.276,.12,steel)

def make_skip(name,x,y,z,hung=False):
    # The lowest part is the hinged bottom door. Narrow enough for the cart trunk.
    wx=.32; wy=.29
    for s in (-1,1):
        slab(name+' cheek',[(x+s*.21,y-.19,z+.04),(x+s*.21,y+.19,z+.04),(x+s*wx,y+wy,z+.43),(x+s*wx,y-wy,z+.43)],(-s*.014,0,0),umber)
        slab(name+' end',[(x-.21,y+s*.19,z+.04),(x+.21,y+s*.19,z+.04),(x+wx,y+s*wy,z+.43),(x-wx,y+s*wy,z+.43)],(0,-s*.014,0),umber)
        box('Skip rim',(x+s*wx,y,z+.43),(.034,.60,.039),edge,.003)
        box('Skip rim',(x,y+s*wy,z+.43),(.65,.034,.039),edge,.003)
    box('Hinged skip floor',(x,y,z+.035),(.44,.40,.05),steel,.003)
    rod('Door hinge pin',(x-.20,y-.225,z+.06),(x-.20,y+.225,z+.06),.025,bright)
    if hung:
        for s in (-1,1):
            girder('Skip lifting bail',(x,y+s*.273,z+.40),(x,y,z+.72),.025,.032,bright)
        return z+.72
    for dx in (-.186,.186):
        for dy in (-.155,.155):
            rod('Skip wheel',(x+dx-.025,y+dy,z-.012),(x+dx+.025,y+dy,z-.012),.049,edge)

def stockpile(cy,mat,level):
    vs=[];fs=[]
    nx,ny=32,23
    for j in range(ny):
        for i in range(nx):
            u=i/(nx-1);v=j/(ny-1)
            x=bin_back+.04+(bin_span-.08)*u;y=cy-1.78+3.56*v
            h=level+.31*(1-abs(2*u-1))+.29*(1-abs(2*v-1))+rng.uniform(-.063,.063)
            vs.append((x,y,h))
            if i and j:
                k=j*nx+i;fs.extend(((k-nx-1,k-nx,k),(k-nx-1,k,k-1)))
    mesh('Stored aggregate slope',vs,fs,mat)
    for j in range(178):
        x,y,h=rng.choice(vs[nx+1:-nx-1]);r=rng.uniform(.032,.085)
        if bin_back+.11<x<bin_front-.11 and abs(y-cy)<1.67: rock('Broken mineral',x,y,h+.016,r,r*.83,r*.63,mat)

# Each independent intake receives at the sorter datum, lifts to its own lip and discharges by gravity.
feed_y=(-3.,1.,5.)
for i,(cy,fy) in enumerate(zip((-3.78,0,3.78),feed_y)):
    section('Cell '+str(i+1)+' | feed, storage and draw-off')
    lo,hi=cy-1.855,cy+1.855
    for sy in (lo+.15,hi-.15):
        box('Transverse concrete spread footing',(bin_center-.05,sy,.115),(2.23+bin_gain,.44,.23),concrete)
        masonry('Brick cross-bearing','X',sy,bin_back-.04,bin_front-.01,.22,.94,.31,bricks,.30,.09)
        box('Bearing cap under steel hopper',(bin_center-.025,sy,1.00),(1.98+bin_gain,.39,.14),concrete)
    # Sloping internal hopper, visible in the third empty cubby.
    slab('Inclined hopper floor',[(bin_back,lo,1.78),(bin_front,lo,1.48),(bin_front,hi,1.48),(bin_back,hi,1.78)],(0,0,-.075),steel)
    for sy in (lo,hi):
        box('Riveted bulkhead',(bin_center,sy,1.78),(bin_span+.06,.075,1.44),steel)
        box('Rolled bulkhead crown',(bin_center,sy,2.505),(bin_span+.11,.10,.075),edge)
        for j in range(3):
            left=bin_back+.06+j*(bin_span-.12)/3
            right=left+(bin_span-.12)/3
            girder('Riveted bulkhead diagonal',(left,sy,1.18 if j%2==0 else 2.39),
                   (right,sy,2.39 if j%2==0 else 1.18),.065,.10,edge)
            if j: box('Panel seam angle',(left,sy,1.78),(.074,.113,1.41),edge,.004)
    plate_wall('West bin plate',bin_back,lo,hi,1.09,2.28,steel)
    for a,b in ((lo,cy-.29),(cy+.29,hi)):
        plate_wall('Front plate either side of gate',bin_front,a,b,1.08,2.50,steel)
    plate_wall('Gate headplate',bin_front,cy-.29,cy+.29,1.97,2.50,steel)
    plate_wall('Gate sill',bin_front,cy-.29,cy+.29,1.08,1.47,steel)
    for x,z in ((bin_front,2.51),(bin_back,2.29)):
        box('Continuous coping angle',(x,cy,z),(.113,hi-lo,.073),edge)
        for off in (-1.63,-.78,.78,1.63):
            box('Bolted vertical angle',(x,cy+off,1.78),(.118,.077,1.38),edge,.003)
            for rz in (1.17,1.48,1.82,2.12):
                pin('Plate rivet',(x+(.062 if x==bin_front else -.062),cy+off,rz),(1 if x==bin_front else -1,0,0),.022)
    # Folded lower end sheets guide the charge to the central draw-off.
    for sy in (lo+.04,hi-.04):
        ny=cy+math.copysign(.32,sy-cy)
        slab('Sloping end liner',[(bin_back+.04,sy,2.22),(bin_front-.04,sy,2.27),(bin_front-.04,ny,1.481),(bin_back+.04,ny,1.782)],(0,0,-.028),steel)
    cell=group
    section('Draw-off station '+str(i+1),cell).location.x=dock_shift
    box('Number plate',(-1.383,cy-.51,2.205),(.023,.298,.197),edge,.009)
    text=bpy.data.curves.new('Cell identifier','FONT')
    text.body=f'{i+1:02d}';text.align_x='CENTER';text.align_y='CENTER';text.size=.143
    sign=bpy.data.objects.new('Stencilled cell number',text)
    setup(sign,sign.name,yellow);sign.location=(-1.369,cy-.51,2.207);sign.rotation_euler=(math.pi/2,0,math.pi/2)
    gate(cy)
    group=cell
    if i<2: stockpile(cy,(ore,stone)[i],(1.90,1.86)[i])
    # Boot and head drums share two continuous chains, with buckets bolted between them.
    foot=Vector((-3.64,fy,.65)); head=Vector((bin_back-.21,fy,2.49))
    axis=(head-foot).normalized(); normal=Vector((-axis.z,0,axis.x))
    for end in (foot,head):
        wheel_y('Bucket elevator drum',*end,.132,edge,.486)
        rod('Elevator shaft',end-Vector((0,.32,0)),end+Vector((0,.33,0)),.038,bright)
    for side in (-1,1):
        off=Vector((0,side*.248,0))
        girder('Elevator cheek frame',foot+off,head+off,.092,.065,oxide)
        pts=[]
        for center,sign in ((head,1),(foot,-1)):
            for j in range(13):
                ang=math.pi*j/12
                pts.append(center+off+sign*.132*(normal*math.cos(ang)+axis*math.sin(ang)))
        line('Continuous lift chain',pts,.013,edge,True)
        girder('Elevator leg',(head.x,fy+side*.248,.10),head+off,.06,.055,edge)
    for side in (-1,1):
        for j in range(10):
            p=foot.lerp(head,(j+.45)/10)+side*normal*.133
            # Scoop bolted to the working or return chain.
            slab('Pressed elevator scoop',[(p.x,p.y-.224,p.z),(p.x,p.y+.224,p.z),(p.x+side*normal.x*.094,p.y+.224,p.z+.071*side),(p.x+side*normal.x*.094,p.y-.224,p.z+.071*side)],(0,0,-.017),bright)
    # Start with a level mating lip and ease down to the elevating chain.
    channel('Sorter mating lip',(-4,fy,feed_height),(-3.90,fy,feed_height),.32,.15,steel)
    channel('Shallow boot approach',(-3.90,fy,feed_height),(-3.72,fy,.774),.32,.15,steel)
    for side in (-1,1):
        yy=fy+side*.252
        box('Anchored boot shoe',(foot.x,yy,.052),(.30,.138,.103),concrete)
        girder('Boot axle stand',(foot.x,yy,.10),foot+Vector((0,side*.252,0)),.067,.063,edge)
        box('Upper frame shoe',(head.x,yy,.050),(.26,.135,.10),concrete)
    channel('Head discharge into cell',(head.x+.02,fy,2.46),(bin_back+.20,fy,2.30),.29,.15,steel)
    for s in (-1,1):
        box('Bulk socket class stripe',(-3.973,fy+s*.296,.882),(.049,.033,.135),port_paint,.002)
    rod('Manual elevator drive shaft',(foot.x,fy+.28,foot.z),(foot.x,fy+.46,foot.z),.036,bright)
    girder('Elevator crank',(foot.x,fy+.46,foot.z),(foot.x+.15,fy+.46,foot.z+.185),.034,.035,oxide)
    rod('Crank grip',(foot.x+.15,fy+.46,foot.z+.185),(foot.x+.15,fy+.60,foot.z+.185),.028,yellow)
    marker=empty('Port_bulk_in_'+str(i+1))
    marker.parent=root;marker.location=(-4,fy,feed_height)
    marker['transport_class']='bulk';marker['kind']='in';marker['direction']='west'
    marker['offset_tiles']=[0,int((6-fy)//2)]

section('Crane running way | twin rails').location.x=dock_shift
rail_x=(-.25,.49)
for x in rail_x:
    for j in range(15):
        y=-4.83+j*.735
        box('Cast tie plate',(x,y,.863),(.227,.166,.025),edge,.003)
        for s in (-1,1):
            pin('Holding-down bolt',(x+s*.083,y,.878),(0,0,1),.017)
    for z,w,h in ((.894,.152,.029),(.935,.044,.066),(.985,.081,.04)):
        box('Continuous crane rail',(x,.32,z),(w,10.59,h),bright if w==.081 else edge,.004)
    for y in (-4.91,5.54):
        box('End stop shoe',(x,y,1.052),(.19,.20,.10),oxide,.006)
        girder('Rail stop buffer',(x,y-.065,1.012),(x,y+.06,1.17),.14,.08,yellow)
for cy in (0.,3.78):
    make_skip('Wheeled discharge skip',-.97,cy,.911)

def crane(tag,cy,angle,drop):
    global group
    trolley=section(tag+' | travelling carriage')
    trolley.location=(.12+dock_shift,cy,0)
    trolley['travel_axis']='Y'
    for x in (-.37,.37):
        box('Carriage side frame',(x,0,1.225),(.14,1.45,.145),oxide,.015)
        for y in (-.53,.53):
            rod('Load wheel',(x-.063,y,1.133),(x+.063,y,1.133),.128,bright,32,.004)
            rod('Inner rail-wheel flange',(x-math.copysign(.064,x),y,1.133),(x-math.copysign(.081,x),y,1.133),.147,edge,32,.003)
            rod('Wheel axle',(x-.106,y,1.133),(x+.106,y,1.133),.04,edge)
            box('Axle box',(x+math.copysign(.095,x),y,1.137),(.067,.14,.097),oxide,.009)
            for s in (-1,1):
                box('Rail keeper jaw',(x+s*.064,y+.14,.996),(.024,.12,.09),edge,.003)
                box('Under head keeper toe',(x+s*.047,y+.14,.959),(.040,.12,.012),edge,.002)
    box('Carriage deck',(0,0,1.318),(.91,1.42,.074),steel)
    rod('Bolted slewing ring',(0,0,1.355),(0,0,1.459),.355,bright,48)
    for j in range(12):
        a=math.tau*j/12
        pin('Slewing ring bolt',(.31*math.cos(a),.31*math.sin(a),1.457),(0,0,1),.021)
    slew=section(tag+' | swivelling jib',trolley)
    slew.rotation_euler.z=angle
    box('Swivel frame',(0,0,1.52),(.62,.56,.14),oxide)
    for s in (-1,1):
        y=s*.181
        girder('Tapered mast cheek',(-.14,y,1.53),(0,y,3.62),.156,.083,oxide)
        girder('Mast backstay',(-.46,y,1.55),(-.008,y,3.52),.071,.06,edge)
        box('Mast foot angle',(-.16,y,1.595),(.64,.10,.09),edge,.006)
        girder('Riveted jib upper chord',(-.03,y,3.59),(2.20,y,4.09),.098,.070,oxide)
        girder('Lower compression strut',(.012,y,2.40),(1.58,y,3.93),.108,.065,oxide)
        girder('Jib heel web',(.10,y,3.60),(.81,y,3.18),.062,.045,edge)
        slab('Heel gusset',[(-.093,y,3.64),(.31,y,3.68),(.31,y,3.58),(.02,y,3.45),(-.093,y,3.39)],(0,s*.023,0),oxide)
        for x,z in ((-.016,3.57),(.19,3.62),(.014,2.50),(1.55,3.94),(2.11,4.077)):
            pin('Hot rivet',(x,y+s*.043,z),(0,s,0),.032)
    for x in (.23,.83,1.50,2.15):
        z=3.59+(x+.03)*.224
        girder('Jib spreader',(x,-.18,z),(x,.18,z),.043,.047,edge)
    # Built winch, visible wrap on drum, geared ratchet, crank and pulleys.
    wheel_y('Winch drum',-.22,0,2.08,.155,edge,.39)
    for s in (-1,1):
        wheel_y('Winch flange',-.22,s*.189,2.08,.19,oxide,.028)
        slab('Winch bearing bracket',[(-.39,s*.22,1.78),(-.04,s*.22,1.76),(-.03,s*.22,2.10),(-.22,s*.22,2.19),(-.37,s*.22,2.15)],(0,s*.023,0),oxide)
    pts=[]
    for j in range(181):
        a=math.pi+math.tau*j/18
        pts.append((-.22+.159*math.cos(a),-.156+.312*j/180,2.08+.159*math.sin(a)))
    line('Layer of hoist rope',pts,.014,wire)
    for cx,cz,r in ((-.22,2.08,.209),(-.022,1.86,.077)):
        wheel_y('Geared hand winch',cx,.258,cz,r,bright,.05)
        teeth=22 if r>.1 else 9
        for j in range(teeth):
            a=math.tau*j/teeth
            box('Spur tooth',(cx+r*math.sin(a),.258,cz+r*math.cos(a)),(.032,.052,.033),edge,.002,(0,a,0))
    rod('Crank spindle',(-.022,.25,1.86),(-.022,.36,1.86),.031,bright)
    girder('Winch hand crank',(-.022,.36,1.86),(-.22,.36,1.70),.038,.040,oxide)
    rod('Winch handle',(-.22,.35,1.70),(-.22,.53,1.70),.034,yellow)
    for xx,zz,rr in ((-.006,3.74,.115),(2.16,4.175,.115)):
        wheel_y('Grooved hoist sheave',xx,0,zz,rr,edge,.076)
        for s in (-1,1):
            wheel_y('Pulley cheek',xx,s*.049,zz,rr+.016,oxide,.018)
        rod('Sheave spindle',(xx,-.207,zz),(xx,.207,zz),.039,bright)
    lead=[(-.378,.156,2.09),(-.115,0,3.766)]
    lead.extend([(-.006+.12*math.cos(a),0,3.74+.12*math.sin(a)) for a in (2.85,2.58,2.25,1.94,1.78)])
    lead.extend([(2.16+.12*math.cos(a),0,4.175+.12*math.sin(a)) for a in (1.78,1.47,1.14,.85,.53,.24,0)])
    tip=2.28
    lead.append((tip,0,drop+.88))
    line('Working hoist cable',lead,.015,wire)
    wheel_y('Swivel block',tip,0,drop+.865,.066,edge,.073)
    line('Lifting hook',[(tip,0,drop+.85),(tip-.037,0,drop+.80),(tip-.039,0,drop+.735),(tip,0,drop+.703),(tip+.041,0,drop+.728),(tip+.046,0,drop+.759)],.019,bright)
    make_skip('Bottom-dump lifting skip',tip,0,drop,True)
    for j in range(35):
        sx=rng.uniform(-.22,.22);sy=rng.uniform(-.18,.18)
        rock('Load in lifting skip',tip+sx,sy,drop+.31+.045*(1-abs(sx)/.22),.058,.050,.047,ore)
    return Vector((.12+dock_shift+tip*math.cos(angle),cy+tip*math.sin(angle),drop))

crane('01 | receiving crane',-3.32,math.radians(157),2.65)
drop_point=crane('02 | dispatch crane',2.66,0,2.17)
# Review stock and vehicles stay independent of the placeable collection.
def bounds(ob):
    return [ob.matrix_world@Vector(p) for p in ob.bound_box]

def review_vehicle(kind, source, name, bed_prefix, rim_prefix):
    with bpy.data.libraries.load(str(repo/source), link=False) as (src,dst):
        dst.collections=[name]
    col=dst.collections[0]
    # Evaluate the source collection in isolation at its original scale.
    hero.collection.children.link(col)
    bpy.context.window.scene=hero
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    obs=[ob.evaluated_get(graph) for ob in col.all_objects if ob.type in ('MESH','CURVE') and not ob.hide_render]
    all_pts=[]
    for ob in obs:
        geometry=ob.to_mesh()
        all_pts.extend(ob.matrix_world@v.co for v in geometry.vertices)
        ob.to_mesh_clear()
    bed_pts=[ob.matrix_world@v.co for ob in obs if ob.name.startswith(bed_prefix) for v in ob.data.vertices]
    rim_pts=[ob.matrix_world@v.co for ob in obs if ob.name.startswith(rim_prefix) for v in ob.data.vertices]
    limits=lambda pts: [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
    vehicle=limits(all_pts);bed=limits(bed_pts);rim=limits(rim_pts)
    dx=drop_point.x-(bed[0][0]+bed[0][1])/2
    dy=drop_point.y-(bed[1][0]+bed[1][1])/2
    dz=-vehicle[2][0]
    hero.collection.children.unlink(col)
    loc=(dx,dy,dz)
    for sc in ((hero,overhead) if kind=='pickup' else (cart_view,)):
        review=collection('Vehicle scale | '+kind+' | '+sc.name,sc)
        ob=bpy.data.objects.new(kind+' | independent review instance',None)
        review.objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=col;ob.location=loc
    side=[vehicle[0][0]+dx-dock_edge,dock_edge+3.25-(vehicle[0][1]+dx)]
    along=[vehicle[1][0]+dy+6,6-vehicle[1][1]-dy]
    bed_clear=min((bed[0][1]-bed[0][0]-.65)/2,(bed[1][1]-bed[1][0]-.60)/2)
    floor_z=max(p.z for p in bed_pts if abs(p.x+dx-drop_point.x)<.33 )+dz
    pass_clear=drop_point.z-(vehicle[2][1]+dz)
    assert min(side)>0.20 and min(along)>0 and bed_clear>.10 and pass_clear>.12,(kind,side,along,bed_clear,pass_clear)
    return {'external_clear_strip_m':3.25,'side_clearances_m':side,'cargo_floor_top_m':floor_z,'cargo_rim_top_m':rim[2][1]+dz,'bed_margin_to_centered_skip_each_side_min_m':bed_clear,'whole_vehicle_top_to_raised_skip_m':pass_clear,'vehicle_to_dock_z_m':.85-floor_z}
report={'footprint_m':[8,12],'storage_span_m':round(bin_span,3),'storage_gain_m':bin_gain,
        'inlet_approach_gain_m':inlet_gain,'elevator_angle_deg':math.degrees(math.atan2(head.z-foot.z,head.x-foot.x)),
        'previous_elevator_angle_deg':math.degrees(math.atan2(2.49-.605,-3.42+3.78)),
        'entry_ramp_angle_deg':math.degrees(math.atan2(feed_height-.774,.18))}
assert abs(bin_span-4.03)<.0001 and abs(dock_edge-4)<.0001
report['pickup']=review_vehicle('pickup','art_source/pickups/pickup_regular.blend','Pickup | regular','Pressed bed floor with load runners','Bed rail folded top edge')
report['cart']=review_vehicle('cart','art_source/motorised_cart/motorised_cart_g1.blend','Motorised cart | vehicle','Exposed cargo floorboard','Seat-side headboard cap')
report['feed_ports']=[]
sys.path.insert(0,str(repo/'tools'))
import asset_contract
for ob in works.objects:
    if ob.name.startswith('Port_bulk_in_'):
        gx,h,gz=asset_contract.position(dict(direction='west',offset=list(ob['offset_tiles']),height=feed_height),[4,6])
        assert (ob.location-Vector((gx,-gz,h))).length<.001
        report['feed_ports'].append({'name':ob.name, 'tile':list(ob['offset_tiles']), 'height_m':h})
# Tile allocation of three installed sorters docking their primary-ore outlets.
assert discharge['direction']=='east' and discharge['transport_class']=='bulk'
# Compare the authored marker of the installed sorter at each snapped placement.
with bpy.data.libraries.load(str(repo/'art_source/ore_sorter/ore_sorter_g1.blend'),link=False) as (src,dst):
    dst.collections=['Ore Sorter G1 | complete asset']
sorter_collection=dst.collections[0]
review=collection('Docked sorter | fit reference',docked)
sorter_marker=next(o for o in sorter_collection.all_objects if o.name=='Port_primary_ore_out')
sx,sz,sy=asset_contract.position(discharge,sorter['footprint'])
assert (sorter_marker.location-Vector((sx,-sy,sz))).length<.001
footprints=[]
for p in report['feed_ports']:
    anchor=(p['tile'][0]-1-discharge['offset'][0],p['tile'][1]-discharge['offset'][1])
    translation=Vector((anchor[0]*2+sorter['footprint'][0]-4,6-anchor[1]*2-sorter['footprint'][1],0))
    placed_outlet=translation+sorter_marker.location
    inlet=works.objects[p['name']]
    gap=(placed_outlet-inlet.location).length
    p['gap_to_installed_sorter_m']=gap
    assert gap<.001
    if p['tile'][1]==4:
        ref=bpy.data.objects.new('Installed sorter | true snapped position',None)
        review.objects.link(ref);ref.instance_type='COLLECTION';ref.instance_collection=sorter_collection;ref.location=translation
    cells={(anchor[0]+x,anchor[1]+y) for x in range(sorter['footprint'][0]) for y in range(sorter['footprint'][1])}
    assert all(x<0 and 0<=y<6 for x,y in cells) and all(not cells.intersection(other) for other in footprints)
    footprints.append(cells)
assert len(footprints)==3
report['three_sorter_footprints_clear']=True
bpy.context.window.scene=hero
bpy.context.view_layer.update()
for ob in works.objects:
    if ob.type not in ('MESH','CURVE'):continue
    pts=bounds(ob)
    # The active loading jib reaches out over a vehicle on the neighbouring road.
    dispatch=ob.parent and ob.parent.name.startswith('02 | dispatch crane | swivelling jib')
    assert all(-4.002<=p.x<=(6.2 if dispatch else 4.002) and abs(p.y)<=6.002 for p in pts),ob.name

stage=material('Review studio stone',(.32,.301,.27),.94)
views=[(hero,'pickup',(13,-11,10),18.4),(cart_view,'cart',(13,6,7.2),17.4),
       (reverse,'inlets',(-12,-9,7.8),15.8),(overhead,'plan',(0,0,20),19.0),
       (docked,'sorter-junction',(-2.0,-8,4.1),5.25)]
for sc,key,offset,scale in views:
    coll=collection('Review studio | '+key,sc);group=None
    # Ground around the foundation is review scenery; tyre contact is at grade.
    box('Review ground',(0,0,-.052),(180,180,.10),stage,0)
    world=bpy.data.worlds.new('Diffuse daylight | '+key);world.use_nodes=True
    bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.77,.82,.89,1);bg.inputs[1].default_value=.56;sc.world=world
    for title,loc,watts,size,col in [('Daylight',(-3,-7,12),2450,7,(1,.92,.82)),('Dock fill',(6,-3,8),1650,7,(.85,.92,1)),('Rim light',(0,8,8),1900,6,(1,.90,.77))]:
        light(title,loc,watts,size,col,(0,0,1.2))
    target=(-3.87,-3,1.33) if sc==docked else (1.55 if sc in (hero,cart_view,overhead) else 0,0,1.35)
    sc.camera=camera(key,target,offset,scale)
    if key=='plan': sc.camera.rotation_euler=(0,0,math.pi/2);sc.camera.location=(1.55,0,26)
    sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
    sc.render.resolution_x=1440;sc.render.resolution_y=1000;sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//renders/haulage-loadout-g1-v2-'+key+'.png'

bpy.context.window.scene=hero
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'haulage-loadout-g1-v2.blend'),compress=True)
(base/'fit-check-v2.json').write_text(json.dumps(report,indent=2)+'\n')
print('Yard checked:',report,flush=True)
for sc,_,_,_ in views:
    bpy.ops.render.render(write_still=True,scene=sc.name)
