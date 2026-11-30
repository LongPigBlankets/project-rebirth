"""Build the open-sided G1 winding and pumping shed and its Blender review views."""
from pathlib import Path
import ast
import math
import random
import sys
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=base.parents[2]
install_source='--install-source' in sys.argv
rng=random.Random(307)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='01 | Winding house and shaft'
scene.unit_settings.system='METRIC'

def reuse(path,names):
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line loft slab')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
steel=surface('Graphite iron with mill scale',[(.035,.041,.040),(.098,.109,.104),(.19,.145,.096)],5,.62,.58)
bright=surface('Bare machined steel',[(.22,.225,.205),(.48,.48,.42)],8,.76,.36)
rust=surface('Oxide primer on cast iron',[(.072,.038,.022),(.24,.080,.045),(.375,.164,.079)],5,.43,.57)
sage=surface('Reconditioned motor | faded green',[(.088,.124,.105),(.18,.23,.18),(.12,.087,.053)],6,.48)
roof=[surface('Weathered rolled sheet '+str(k),[(.16,.086,.045),tuple(v*.77 for v in c),c],2.4,.52,.61) for k,c in enumerate(((.38,.40,.38),(.29,.315,.29),(.39,.218,.128),(.44,.44,.39)))]
concrete=surface('Coarse cast concrete',[(.16,.15,.134),(.34,.325,.285),(.47,.44,.37)],9)
mortar=material("Grey lime mortar",(.165,.156,.136))
bricks=[surface('Reclaimed foundation brick '+str(k),[(.13*k,.050*k,.029*k),(.32*k,.148*k,.077*k)],7) for k in (.75,.9,1,1.18)]
earth=surface('Working bench gravel',[(.12,.112,.089),(.27,.253,.195),(.36,.335,.274)],9)
rope=surface('Oiled wire rope',[(.095,.086,.063),(.29,.248,.171),(.40,.352,.244)],6,.66,.46)
black=material('Reclaimed black cable jacket',(.027,.034,.033),.67)
ochre=material('Weathered amber sleeve',(.38,.208,.077),.6)
badge=material('Maker plate enamel',(.72,.645,.45))
water=material('Sump water',(.042,.136,.118),.21,.42)
lampmat=material('Warm worklight',(.98,.69,.25),.28)
bs=lampmat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.55,.15,1);bs.inputs['Emission Strength'].default_value=3.5
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(mine/'mine-control-g2/build.py','girder masonry')
group=None
def part(name):
    global coll
    coll=collection(name,scene)
    return coll
def shaft_y(name,x,y,z,r,w,m,facets=40):
    return rod(name,(x,y-w/2,z),(x,y+w/2,z),r,m,facets,.003)
def ring(name,x,y,z,r,inner,width,m,teeth=0):
    steps=teeth*4 if teeth else 72
    vs=[];fs=[]
    for i in range(steps):
        a=i*math.tau/steps
        rr=r+(.057 if teeth and i%4 in (1,2) else 0)
        for rad,dy in ((rr,-width/2),(rr,width/2),(inner,width/2),(inner,-width/2)):
            vs.append((x+rad*math.cos(a),y+dy,z+rad*math.sin(a)))
    for i in range(steps):
        for j in range(4):
            fs.append((4*i+j,4*((i+1)%steps)+j,4*((i+1)%steps)+(j+1)%4,4*i+(j+1)%4))
    return mesh(name,vs,fs,m,.004)
def wheel(name,x,y,z,r,w,m,teeth=0):
    ring(name+' rim',x,y,z,r,r-.11,w,m,teeth)
    shaft_y(name+' bored hub',x,y,z,.17,w+.075,m)
    for j in range(6):
        a=math.tau*j/6+.18
        girder(name+' cast spoke',(x+.1*math.cos(a),y,z+.1*math.sin(a)),(x+(r-.057)*math.cos(a),y,z+(r-.057)*math.sin(a)),.082,w*.83,m)
def bolt(p,n,r=.024):
    p=Vector(p);n=Vector(n)
    rod('Galvanised hex bolt',p,p+n*.025,r,bright,6,.001)
def flange(name,p,normal,r):
    p=Vector(p);n=Vector(normal).normalized()
    rod(name,p-n*.036,p+n*.036,r,steel,32,.004)
    u=n.orthogonal().normalized();v=n.cross(u)
    for j in range(6):
        a=math.tau*j/6
        bolt(p+n*.038+(u*math.cos(a)+v*math.sin(a))*r*.77,n,.019)
def elbow_run(name,pts,r,mat,bend=.12):
    v=[Vector(p) for p in pts];out=[v[0]]
    for a,b,c in zip(v,v[1:],v[2:]):
        amount=min(bend,(b-a).length*.42,(c-b).length*.42)
        s=b+(a-b).normalized()*amount;e=b+(c-b).normalized()*amount
        for j in range(11):
            t=j/10;out.append(s*(1-t)**2+2*b*t*(1-t)+e*t*t)
    return line(name,[*out,v[-1]],r,mat)
def label(value,x,y,z,size,mat):
    d=bpy.data.curves.new('Workshop lettering','FONT');d.body=value;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.0009
    o=setup(bpy.data.objects.new(value,d),value,mat);o.location=(x,y,z);o.rotation_euler.x=math.pi/2
def plaque(txt,x,y,z,w):
    box('Stamped identification plate',(x,y,z),(w,.022,.165),steel,.004)
    label(txt,x,y-.013,z,.087,badge)

part('01 | Masonry bed and operating floor')
# A service well below the right front bay opens into the lower drainage sump.
for xa,xb,ya,yb in [(-4.08,.91,-1.62,1.6),(.91,2.8,-.48,1.6),(2.36,2.8,-1.62,-.48)]:
    box('Machine plinth',((xa+xb)/2,(ya+yb)/2,.12),(xb-xa,yb-ya,.48),concrete,.015)
    box('Iron floor panel',((xa+xb)/2,(ya+yb)/2,.375),(xb-xa-.016,yb-ya-.016,.033),steel,.008)
for a,b in [(-4.08,.90),(2.36,2.8)]:
    masonry('Brick sill','X',-1.63,a,b,-.12,.345,.16,bricks,.30,.101)
for x in (-3.91,-.47,2.65):
    for y in (-1.46,1.43):
        box('Cast column foot',(x,y,.274),(.39,.40,.55),concrete)
        box('Bolted shoe',(x,y,.57),(.32,.32,.042),rust)
        for dx in (-.11,.11):
            for dy in (-.11,.11):bolt((x+dx,y+dy,.596),(0,0,1))
# Embossed tread on access strip, batched diamonds.
vs=[];fs=[]
for j in range(4):
    for i in range(68):
        x=-3.95+.072*i;y=-1.51+.105*j
        p=len(vs);s=1 if (i+j)%2 else -1
        vs.extend([(x-.021,y-.025*s,.397),(x+.008,y-.017*s,.397),(x+.022,y+.025*s,.397),(x-.008,y+.017*s,.397),(x,y,.404)])
        fs.extend(tuple(p+k for k in tri) for tri in ((0,1,4),(1,2,4),(2,3,4),(3,0,4)))
mesh('Raised anti-slip tread',vs,fs,bright)
part('02 | Riveted steel and corrugated envelope')
for x in (-3.91,-.47,2.65):
    for y in (-1.46,1.43):
        box('Column web',(x,y,1.91),(.078,.13,2.64),steel)
        for dy in (-.08,.08):
            box('Column flange',(x,y+dy,1.91),(.175,.034,2.64),steel,.003)
        for s in (-1,1):
            if -4<x+s*.45<2.8:
                girder('Riveted knee',(x,y,2.68),(x+s*.46,y,3.185),.078,.086,steel)
        for z in (.78,1.22,2.61,2.89,3.13): bolt((x,y-.10,z),(0,-1,0))
    for y in (-1.53,1.53):
        girder('Roof rafter',(x,y,3.22),(x,0,3.81),.112,.094,steel)
for y in (-1.46,1.43): box('Eave girder',(-.63,y,3.22),(6.75,.15,.145),steel)
# Back and west elevations are fully clad. The long front remains open between posts.
def corrugated(name,make,m,steps=52):
    vs=[];fs=[]
    for i in range(steps+1):
        f=i/steps;h=.022*math.cos(f*math.tau*8)
        for g in (0,1):vs.append(make(f,g,h))
        if i:fs.append((2*i-2,2*i,2*i+1,2*i-1))
    obj=mesh(name,vs,fs,m)
    mod=obj.modifiers.new('Galvanised folded edge','SOLIDIFY');mod.thickness=.009
for j in range(9):
    x=-4.03+j*.75
    corrugated('Back wall lap',lambda f,g,h:(x+.76*f,1.52+h,.425+2.78*g),roof[[1,0,1,3,1,0,2,1,0][j]])
for j in range(4):
    y=-1.54+j*.77
    corrugated('West gable sheet',lambda f,g,h:(-3.99-h,y+.78*f,.42+g*(3.33-.36*abs(y+.78*f))),roof[(j+1)%4])
# East gable below the rope exit is screened, with an opening for the service pipes.
for j in range(3):
    y=.33+j*.40
    corrugated('East return wall',lambda f,g,h:(2.72+h,y+.40*f,.42+g*2.77),roof[j%2])
roof_parts=part("Lift-off roof | formed sheets, flashing and purlins")
def roof_z(y): return 3.85-.377*abs(y)
# Cut a continuous clearance slot from the rope approach to the gable edge.
for j in range(10):
    x=-4.18+j*.703
    for side in (-1,1):
        start=.39 if j>=8 and side==1 else 0
        if j>=8 and side<0:start=.14
        for k in range(2):
            a=start+(1.77-start)*k/2;b=start+(1.77-start)*(k+1)/2+.016
            corrugated('Lapped fluted roof panel',lambda f,g,h:(x+.71*f,side*(a+(b-a)*g),roof_z(a+(b-a)*g)+h+.012*(1-k)),roof[[0,1,0,2,3,1,3,0,2,1][(j+k+(side==1))%10]])
for side in (-1,1):
    y0=0;y1=.115*side
    slab('Folded ridge cap',[(-4.19,y0,3.908),(1.44,y0,3.908),(1.44,y1,3.861),(-4.19,y1,3.861)],(0,0,-.012),bright)
for y in (-1.12,-.60,.73,1.25):
    box('Galvanised purlin',(-.65,y,roof_z(y)-.068),(6.81,.053,.074),steel,.003)
for y in (-.14,.39):
    box('Rope slot upstand',(2.17,y,roof_z(y)+.037),(1.43,.031,.109),bright,.004)
part("Headframe | projecting steelwork")
# Dual cantilever cheeks keep all structural steel beside the rope plane.
sx,sy,sz=5.0,.14,4.78
if install_source:
    # Extend the grid-mounted jib along the approved common tangent. The drum,
    # sheave radii and roof fairlead keep the original winding geometry.
    v=Vector((sx+1.78,sz-1.39))
    tangent_angle=math.atan2(v.y,v.x)-math.asin((.548-.495)/v.length)
    sx+=1.0
    sz+=math.tan(tangent_angle)
for y in (sy-.34,sy+.34):
    for z in (sz-.10,sz+.09):
        girder('Headframe cantilever chord',(2.57,y,3.21 if z<sz else 3.40),(sx,y,z),.105,.105,steel)
    girder('Triangular compression brace',(2.64,y,2.30),(sx-.10,y,sz-.05),.139,.133,steel)
    girder('Tower upright',(2.64,y,.40),(2.64,y,3.49),.127,.127,steel)
    for x,z in ((2.64,2.43),(2.64,3.22),(sx-.13,sz-.09)):
        box('Steel gusset plate',(x,y,z),(.273,.036,.24),steel)
        for dx in (-.09,.09):bolt((x+dx,y-.03,z),(0,-1,0))
    box('Head sheave pillow block',(sx,y,sz-.04),(.265,.13,.235),rust)
part('03 | Drum, motor, gearing and brake')
dx,dy,dz=-1.78,sy,1.39
dr=.548;sr=.495
for y in (-.84,1.08):
    box('Winch concrete bed',(dx,y,.49),(1.24,.47,.19),concrete)
    slab('Cast winder pedestal',[(dx-.46,y-.11,.59),(dx+.46,y-.11,.59),(dx+.22,y-.11,1.39),(dx-.22,y-.11,1.39)],(0,.24,0),rust)
    box('Split journal cap',(dx,y,1.47),(.41,.32,.14),rust,.024)
    for xx in (dx-.16,dx+.16):bolt((xx,y,1.545),(0,0,1),.030)
shaft_y('Drum shaft',dx,.12,dz,.102,2.15,bright)
shaft_y('Winding barrel',dx,.12,dz,dr-.048,1.17,steel)
for y in (-.50,.76):
    shaft_y('Barrel cheek',dx,y,dz,.638,.063,rust)
    ring('Cheek rim',dx,y,dz,.64,.602,.077,bright)
# Exact external tangent and an actual helix ending on the active wrap.
D=Vector((dx,dz));S=Vector((sx,sz));v=S-D;u=v.normalized()
c=(dr-sr)/v.length
n=u*c+Vector((-u.y,u.x))*math.sqrt(1-c*c)
theta=math.atan2(n.y,n.x)
def wound(turns,ya,yb,angle):
    pts=[]
    for j in range(turns*45+1):
        f=j/(turns*45);a=angle+(turns*math.tau)*(1-f)
        pts.append((dx+dr*math.cos(a),ya+(yb-ya)*f,dz+dr*math.sin(a)))
    return pts
line('Active rope winding',wound(15,-.445,sy,theta),.019,rope)
# Earlier wraps on the lower layer remain visible across the barrel.
for j in range(30):
    ring('Lower winding layer',dx,-.452+j*.039,dz,dr-.017,dr-.05,.034,rope)
gear_y=.91
wheel('Bull gear',dx,gear_y,dz,.677,.117,steel,46)
mx=dx-1.00;mz=1.35
shaft_y('Pinion',mx,gear_y,mz,.27,.13,rust)
ring('Meshing pinion teeth',mx,gear_y,mz,.267,.202,.13,bright,18)
box('Motor base on slotted slides',(mx,.12,.58),(.89,1.02,.19),steel)
for x in (mx-.25,mx+.25):
    box('Motor feet',(x,.12,.78),(.14,.82,.28),sage)
shaft_y('Recovered drive motor',mx,.10,mz,.392,1.05,sage)
for j in range(26):
    a=math.tau*j/26
    box('Motor cooling rib',(mx+.388*math.cos(a),.11,mz+.388*math.sin(a)),(.025,.83,.055),sage,.004,rot=(0,math.pi/2-a,0))
shaft_y('Motor drive coupling',mx,.70,mz,.123,.39,bright)
shaft_y('Motor fan shroud',mx,-.515,mz,.395,.17,sage)
for j in range(4): ring('Fan cover louver',mx,-.606,mz,.12+j*.076,.105+j*.076,.016,steel)
box('Terminal cap',(mx+.23,.31,mz+.34),(.29,.32,.17),sage)
shaft_y('Brake wheel',dx,-.581,dz,.43,.115,steel)
girder('Foot brake lever',(dx+.22,-.58,1.06),(dx+.70,-.58,.66),.048,.05,rust)
box('Brake treadle',(dx+.70,-.66,.66),(.19,.33,.037),rust)
# Drilled cheek bolts, brake shoes and an outboard journal grease cup.
for j in range(10):
    a=math.tau*j/10
    bolt((dx+.49*math.cos(a),-.536,dz+.49*math.sin(a)),(0,-1,0),.032)
for x in (dx-.38,dx+.38):
    box('Brake jaw',(x,-.58,dz-.14),(.098,.151,.28),rust,.022)
    girder('Brake linkage',(x,-.58,dz-.23),(dx+.22,-.58,1.06),.037,.045,steel)
shaft_y('Journal gland face',dx,-1.002,dz,.142,.092,bright)
rod('Grease cup',(dx,-.86,1.53),(dx,-.86,1.637),.033,bright)
for i in range(16):
    a=math.tau*i/16
    shaft_y('Fan screen spoke',mx+.28*math.cos(a),-.614,mz+.28*math.sin(a),.014,.022,bright,8)
# Rope goes from the top working wrap to the same-side tangent of the head sheave.
T=D+n*dr;H=S+n*sr
assert abs((H-T).normalized().dot(n)) < 1e-5
track=[(T.x,sy,T.y),(H.x,sy,H.y)]
for j in range(1,43):
    a=theta*(1-j/42);track.append((sx+sr*math.cos(a),sy,sz+sr*math.sin(a)))
fallx=sx+sr
if install_source:
    line('Hoist line to head sheave',track,.020,rope)
    rod('Powered fall to bridle',(fallx,sy,sz),(fallx,sy,2.155),.020,rope,16)
else:
    track.append((fallx,sy,-.875))
    line('Continuous load rope from barrel to cage eye',track,.020,rope)
for y in (sy-.045,sy+.045):ring('Sheave flange',sx,y,sz,.548,.415,.036,rust)
wheel('Grooved head sheave',sx,sy,sz,sr-.022,.061,steel)
shaft_y('Sheave axle',sx,sy,sz,.087,.88,bright)
# The rope climbs through the cut roof, never through a panel or bearing.
for j in range(101):
    q=T.lerp(H,j/100)
    if 1.4 < q.x <= 2.86 and abs(q.y-roof_z(sy)) < .12:
        assert -.14+.03<sy<.39-.03
# Guide posts flank the tangent where it crosses the open roof slot.
slope=(H.y-T.y)/(H.x-T.x)
fx=T.x+(roof_z(sy)-T.y)/slope;fz=T.y+slope*(fx-T.x)
assert 1.45<fx<2.85
for y in (sy-.14,sy+.14):
    rod('Fairlead roll',(fx,y,fz-.105),(fx,y,fz+.11),.045,bright,24)
    girder('Fairlead foot',(fx,y,fz-.14),(fx,y+.12*math.copysign(1,y-sy),fz-.12),.055,.043,steel)
part('04 | Reciprocating mine pump and screened suction')
# Crank drives a horizontal water cylinder with valve chests above each end.
px,py,pz=-.08,-.48,1.19
box('Pump grouted bed',(.86,-.41,.51),(2.53,.79,.26),concrete)
for x in (px,.95,1.73):
    box('Cast pump sole',(x,py,.685),(.42,.55,.09),rust)
    box('Pump pedestal',(x,py,.88),(.22,.31,.35),rust)
shaft_y('Crank shaft',px,py,pz,.085,.86,bright)
wheel('Pump flywheel',px,py-.35,pz,.602,.098,rust)
shaft_y('Crankpin',px+.123,py-.47,pz+.225,.077,.14,bright)
crank_y=py-.54
girder('Crank connecting rod',(px+.123,crank_y,pz+.225),(.73,crank_y,pz),.069,.088,bright)
for x,z in [(px+.123,pz+.225),(.73,pz)]:
    shaft_y('Split big end',x,crank_y,z,.084,.11,rust)
rod('Polished piston rod',(.73,crank_y,pz),(1.29,crank_y,pz),.045,bright,24)
box('Crosshead slide',(.75,crank_y,1.045),(.60,.22,.075),steel)
box('Crosshead shoe',(.73,crank_y,1.102),(.17,.18,.084),bright)
for x in (1.30,1.85):
    box('Cylinder bracket',(x,crank_y,.89),(.17,.24,.44),rust)
rod('Double acting water cylinder',(1.18,crank_y,pz),(1.97,crank_y,pz),.212,rust,40,.012)
for x in (1.19,1.94):flange('Pump cylinder gland',(x,crank_y,pz),(1,0,0),.239)
for x in (1.39,1.77):
    rod('Valve chamber',(x,crank_y,pz+.10),(x,crank_y,pz+.64),.126,rust,32)
    flange('Valve chest cover',(x,crank_y,pz+.56),(0,0,1),.155)
    rod('Service plug',(x,crank_y,pz+.68),(x,crank_y,pz+.73),.06,bright,6)
elbow_run('Pump discharge manifold',[(1.39,crank_y,1.67),(1.39,py,1.67),(2.11,py,1.67),(2.11,.77,1.67),(3.00,.77,1.67),(3.00,.77,.38)],.092,steel)
elbow_run('Second delivery valve branch',[(1.77,crank_y,1.70),(1.77,py,1.70)],.081,steel)
for x in (2.28,2.79):flange('Delivery pipe union',(x,.77,1.67),(1,0,0),.139)
box('Drain spillway invert',(3.00,1.44,.124),(.42,1.65,.085),concrete)
for x in (2.75,3.25):box('Spillway cheek',(x,1.44,.22),(.08,1.65,.25),concrete)
# Suction drops through the open service well to a flooded pocket at working level.
elbow_run('Pump suction to working sump',[(1.95,crank_y,1.16),(2.15,crank_y,1.16),(2.15,-1.21,1.16),(2.15,-1.21,-3.49)],.093,steel)
for z in (.84,-.37,-1.65,-3.18):flange('Suction riser joint',(2.15,-1.21,z),(0,0,1),.135)
for z in (-.95,-2.43):
    box('Pipe wall bracket',(2.33,-1.21,z),(.28,.085,.086),steel)
rod('Strainer foot plate',(2.15,-1.21,-3.78),(2.15,-1.21,-3.74),.165,steel,32)
for j in range(16):
    a=j*math.tau/16;x=2.15+.15*math.cos(a);y=-1.21+.15*math.sin(a)
    rod('Intake cage bar',(x,y,-3.76),(x,y,-3.42),.012,bright,8)
for z in (-3.45,-3.57,-3.69):
    line('Strainer hoop',[(2.15+.154*math.cos(j*math.tau/32),-1.21+.154*math.sin(j*math.tau/32),z) for j in range(32)],.013,steel,True)
# Pump gets its own small geared drive behind its flywheel.
shaft_y('Pump reduction case',px,py+.28,pz,.28,.31,sage)
shaft_y('Pump motor',px,py+.66,pz,.235,.49,sage)
for j in range(7):shaft_y('Motor fin',px,py+.49+j*.049,pz,.255,.016,sage)
box('Pump drive support',(px,py+.53,.81),(.47,.78,.37),steel)
for y in (-1.59,-.51):
    for x in (.92,2.34):
        rod('Well edge post',(x,y,.39),(x,y,1.11),.029,steel)
    for z in (.74,1.09):rod('Well edge rail',(.92,y,z),(2.34,y,z),.026,bright)
# Gravity drain carries seepage from the first working to the pump well.
drain_end=fallx-1.14
rod('Mine water drain sleeve',(2.38,-.84,-3.65),(drain_end,-.84,-3.53),.116,steel,28)
flange('Sump wall drain collar',(2.42,-.84,-3.65),(1,0,0),.16)
for j in range(3):
    rod('Gauge cock stem',(1.64,-1.045,1.43+j*.064),(1.64,-1.13,1.43+j*.064),.013,bright)
shaft_y('Pressure gauge case',1.64,-1.122,1.73,.088,.057,steel)
shaft_y('Pressure gauge enamel face',1.64,-1.157,1.73,.074,.013,badge)
girder('Pressure gauge needle',(1.64,-1.169,1.73),(1.672,-1.169,1.774),.007,.006,black)
rod('Pressure gauge impulse line',(1.64,-1.10,1.38),(1.64,-1.10,1.66),.016,bright)
part('05 | Salvaged electrics and work lights')
for x in (-3.52,-1.11,.35):
    box('Recovered switch box',(x,1.33,2.06),(.46,.19,.55),sage)
    box('Switch box lid',(x,1.215,2.06),(.435,.045,.515),steel)
    plaque('ISOLATOR' if x<-3 else 'PUMP' if x>0 else 'HOIST',x,1.183,2.19,.34)
    shaft_y('Switch handle boss',x,1.166,1.99,.064,.057,black)
    girder('Bakelite handle',(x,1.13,1.98),(x+.078,1.13,2.07),.033,.035,rust)
for x in (-3.54,-2.56,-1.56,-.51,.56,1.75):
    box('Cable tray wall lug',(x,1.34,2.72),(.075,.29,.057),steel)
for y in (1.17,1.32):box('Galvanised cable ladder side',(-.87,y,2.73),(5.59,.034,.073),bright)
for j in range(31):box('Cable ladder rung',(-3.58+j*.179,1.25,2.72),(.018,.16,.025),bright)
for j,(x,stop) in enumerate([(-3.52,-1.11),(-3.52,.35),(-1.11,.35)]):
    z=2.773+.035*j;y=1.22+.035*j
    elbow_run('Recovered insulated electrical lead',[(x-.10+j*.043,1.30,2.34),(x-.10+j*.043,y,z),(stop+j*.044,y,z),(stop+j*.044,1.32,2.34)],.017,black if j%2==0 else ochre)
elbow_run('Winch motor power lead',[(-1.11,1.32,1.8),(-1.11,1.32,.74),(mx+.23,1.32,.74),(mx+.23,.31,.74),(mx+.23,.31,mz+.37)],.026,black,.085)
elbow_run('Pump motor lead',[(.35,1.31,1.79),(.35,1.31,.80),(px,1.31,.80),(px,.44,.80),(px,.44,1.16)],.019,black)
for x in (-3.35,.81):
    y=.97;z=2.70
    girder('Light arm',(x,1.48,z+.13),(x,y,z+.13),.032,.035,steel)
    rod('Light socket',(x,y,z-.02),(x,y,z+.14),.074,steel)
    rod('Amber work lamp',(x,y,z-.164),(x,y,z-.018),.062,lampmat,24)
    for j in range(6):
        a=j*math.tau/6
        rod('Lamp cage wire',(x+.075*math.cos(a),y+.075*math.sin(a),z-.175),(x+.075*math.cos(a),y+.075*math.sin(a),z-.010),.007,steel)
    shaft_y('Lamp reflector rivet',x,y,z-.17,.028,.07,steel)
# Lower armoured return and junction blocks are visible beneath the top cable tray.
for x in (-3.45,-2.25,-1.04,.27):
    box('Porcelain cable saddle',(x,1.35,1.52),(.10,.18,.087),badge)
for j in range(3):
    yy=1.20-.034*j;zz=1.51+j*.029
    elbow_run('Insulated salvaged return loom',[(-3.51+j*.032,1.29,1.81),(-3.51+j*.032,yy,zz),(.27+j*.038,yy,zz),(.27+j*.038,1.30,1.79)],.014,black if j!=1 else ochre,.092)
for x in (-3.76,-.32):
    for z in (2.81,2.98):bolt((x,-1.565,z),(0,-1,0))
plaque('WINDING   /   01',-2.72,-1.721,.215,.95)
# Installed collar is paired scenery. Only the starter winding set is removed.
coll=part('Review | approved shaft collar and suspended cage')
src=repo/'art_source/shaft_development/shaft_development_g1.blend'
with bpy.data.libraries.load(str(src)) as (available,loaded):
    loaded.collections=['Shaft | permanent works','Shaft | foreground lining removed for section','Shaft | starter cage and ore tram']
from mathutils import Matrix
turn=Matrix.Rotation(math.pi/2,4,'Z')
offset=Vector((fallx,sy-.57,0))
ctx=Matrix.Translation(offset) @ turn
section_skin=collection('Review | cutaway shaft lining',scene)
for source in loaded.collections:scene.collection.children.link(source)
scene.frame_set(1);bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
for i,source in enumerate(loaded.collections):
    for obj in source.objects:
        if obj.type not in ('MESH','CURVE','FONT'):continue
        is_moving=False;p=obj.parent
        while p:
            if p.name.startswith('Guided cage carrier'):is_moving=True
            p=p.parent
        if i==2 and not is_moving and not obj.name.startswith(('Cage guide rail','Guide to shaft set','Station rail','Cargo landing','Deck-mounted siding','Lower landing knee','Underground cart drift','Portal door jamb')):continue
        # Drop the approved cage so its bridle sits on the end of this hoist line.
        tf=ctx @ obj.matrix_world
        if is_moving and not install_source:tf.translation.z+=-.875-(.8+1.355)
        # The cut is seen from the south, looking into the rotated west lining.
        corners=[tf @ Vector(c) for c in obj.bound_box]
        skinpiece=not is_moving and max(v.z for v in corners)<.72 and min(v.y for v in corners)<sy-.30
        ob=obj.copy();ob.animation_data_clear();ob.parent=None
        (section_skin if skinpiece else coll).objects.link(ob);ob.matrix_world=tf
for source in loaded.collections:scene.collection.children.unlink(source)
coll=part('Review | sump lining and working-level water')
for x in (.82,2.44):box('Working-level sump sidewall',(x,-1.05,-1.81),(.15,1.21,3.87),concrete)
box('Working-level sump backwall',(1.63,-.49,-1.81),(1.75,.14,3.87),concrete)
box('Sump floor',(1.62,-1.05,-3.91),(1.71,1.20,.16),concrete)
box('Section of sump water',(1.62,-1.05,-3.79),(1.42,1.08,.12),water)
# Show the submerged foot through the review section, with a surface behind it.
box('Waterline behind intake',(1.62,-.81,-3.41),(1.43,.45,.74),water)
coll=part('Review | working bench')
land=coll
# Surround the real open shaft and sump with a bench.
def ground(xa,xb,ya,yb):
    box('Gravel bench',((xa+xb)/2,(ya+yb)/2,-.25),(xb-xa,yb-ya,.43),earth,.025)
ground(-80,80,-80,-2.96);ground(-80,80,2.96,80);ground(-80,-4.08,-2.96,2.96);ground(8.18,80,-2.96,2.96)
ground(-4.08,3.0,-2.96,-1.65);ground(-4.08,3.0,1.63,2.96)
# Dress all ground right up to the collar lining. Only the shaft bore is open.
ax,bx=fallx-1.21,fallx+1.21
ay,by=sy-.57-1.57,sy-.57+1.38
ground(3.0,ax,-2.96,2.96);ground(bx,8.18,-2.96,2.96)
ground(ax,bx,-2.96,ay);ground(ax,bx,by,2.96)
ground(2.80,3.0,-1.65,1.63)
for j in range(108):
    x=rng.uniform(-5.2,8.7);y=rng.uniform(-4.15,3.64)
    if -4.09<x<8.2 and -2.95<y<2.95:continue
    r=rng.uniform(.018,.082)
    mesh('Loose spoil',[(x-r,y,-.031),(x,y-r,-.031),(x+r,y,-.031),(x,y+r,-.031),(x+.006,y,-.031+r*.56)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],concrete)
coll=part('Studio | cameras and lights')
world=bpy.data.worlds.new('Diffuse quarry daylight');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.385,.373,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.67
scene.world=world
for name,loc,power,size,col in [('South window',(-3,-6,8),1340,6,(1,.93,.83)),('Open sky',(5,-1,8),760,7,(.84,.91,1)),('Back rim',(-1,6,7),1800,5,(1,.94,.84)),('Bay fill',(-1,-4,2.9),160,4,(1,.90,.78))]:
    light(name,loc,power,size,col,(.3,0,1.55))
hero=camera('Whole works',(1.32,0,1.67),(6.5,-14.8,6.3),15.2)
machinery=camera('Open machinery bay',(-.58,.15,1.69),(7.8,-12,3.15),8.65)
inspection=camera('Drum tangent and fairlead',(.65,.08,2.40),(3.05,-5.9,6.2),10.0)
section=camera('Hoist and pump section',(1.18,.08,.18),(2.10,-18.8,1.9),16.1)
scene.camera=hero
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
for s,key,cam in [(scene,'whole',hero),(scene.copy(),'open-side',machinery),(scene.copy(),'section',section),(scene.copy(),'rope-route',inspection)]:
    s.name={'whole':'01 | Whole works','open-side':'02 | Open winding and pump bay','section':'03 | Through the working level','rope-route':'04 | Rope route inspection'}[key]
    s.camera=cam;s.render.filepath='//renders/shaft-depth-works-g1-'+key+'.png'
    if key=='rope-route': s.view_layers[0].layer_collection.children[roof_parts.name].exclude=True
    if key=='section':
        s.render.resolution_y=1030
        s.view_layers[0].layer_collection.children[land.name].exclude=True
        s.view_layers[0].layer_collection.children[section_skin.name].exclude=True
bpy.context.window.scene=scene
bpy.context.preferences.filepaths.save_version=0
if install_source:
    bpy.ops.wm.save_as_mainfile(filepath=str(repo/'art_source/shaft_depth_works/shaft_depth_works_g1.blend'),compress=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'shaft-depth-works-g1.blend'),compress=True)
    for s in bpy.data.scenes:
        bpy.context.window.scene=s;bpy.ops.render.render(write_still=True,scene=s.name)
