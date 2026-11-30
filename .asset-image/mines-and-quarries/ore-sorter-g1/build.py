"""Build the TL2 Ore Sorter, rendered in four review scenes at metre scale."""
import ast
import math
import random
import sys
import tempfile
from pathlib import Path
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
repo=base.parents[2]
renders=base/'renders'
rng=random.Random(23471)
bpy.ops.wm.read_factory_settings(use_empty=True)
whole=bpy.context.scene
whole.name='01 | Working sorter'
opened=bpy.data.scenes.new('02 | Roof lifted')
plan=bpy.data.scenes.new('03 | Roof-off plan')
side=bpy.data.scenes.new('04 | Screen elevation')
scenes=(whole,opened,plan,side)
for scene in scenes:scene.unit_settings.system='METRIC'

def reuse(file,names):
    defs=[node for node in ast.parse(file.read_text()).body if isinstance(node,ast.FunctionDef) and node.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(file),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box slab rod line loft')
mine=base.parent
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface light camera')
works=coll=collection('Machine and foundation',*scenes)
group=root=empty('Ore Sorter G1')
root['footprint_m']=[12,4]
asset=collection('Ore Sorter G1 | complete asset')
asset.asset_mark()
asset.asset_data.description='12 × 4 m TL2 sorting works with two canvas screens and separate ore and waste outlets'
asset.children.link(works)
steel=surface('Dark rolled iron',[(.032,.030,.025),(.078,.081,.073),(.144,.104,.072)],4,.62,.59)
cast=surface('Oiled cast iron',[(.046,.043,.033),(.119,.111,.085),(.169,.161,.137)],6,.57,.59)
bright=material('Machined steel',(.31,.30,.26),.43,.69)
brass=material('TL2 brass oil cups',(.43,.257,.069),.39,.71)
wood=surface('Seasoned timber',[(.075,.044,.020),(.206,.132,.068),(.37,.252,.14)],3,axes=(.47,8,7))
concrete=surface('Concrete footing',[(.16,.15,.125),(.30,.278,.22),(.41,.391,.335)],8)
mortar=surface('Lime mortar',[(.124,.116,.095),(.269,.246,.201)],15)
bricks=[surface('Reclaimed brick '+str(i),[(.135*k,.048*k,.025*k),(.324*k,.126*k,.062*k),(.413*k,.204*k,.116*k)],8) for i,k in enumerate((.78,.92,1.1,1.22))]
roofmetal=textured('Weathered galvanised sheets',[(.20,(.10,.068,.042)),(.38,(.221,.146,.088)),(.46,(.145,.150,.143)),(.62,(.223,.233,.219)),(.81,(.329,.322,.293))],(7,.55,1),3,.66,.51)
ore=surface('Primary ore | red ironstone',[(.104,.033,.018),(.31,.094,.043),(.44,.179,.083)],7)
waste=surface('Reject | grey host rock',[(.098,.102,.089),(.236,.238,.208),(.32,.32,.289)],10)
band=material('Bulk port band',(.352,.418,.287),.60,.18)
ground=surface('Compacted gravel bench',[(.12,.11,.087),(.235,.217,.172),(.32,.30,.25)],18)
reuse(mine/'mine-control-g2/build.py','section girder')
reuse(mine/'pit-development-g1/build.py','folded rock')
sys.path.insert(0,str(repo/'tools/blender'))
from pipe_shapes import linear
reuse(repo/'tools/blender/flat_conveyor_builder.py','simple belt_material')
with tempfile.TemporaryDirectory() as temp_dir:
    OUT=Path(temp_dir)
    canvas=belt_material('Conveyor_Canvas','9b8260',True)
    weave_image=bpy.data.images['Conveyor_Canvas_Weave']
    weave_image.filepath='//Conveyor_Canvas_Weave.png'

def woven_uv(obj):
    uv=obj.data.uv_layers.new(name='Conveyor weave')
    for loop in obj.data.loops:
        p=obj.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(p.x*1.8,p.y*3)
    return obj

def bolt(x,y,z,r=.023):
    rod('Hex nut',(x,y,z),(x,y,z+.023),r,bright,6,.002)

def pin(x,y,z,r=.024):
    rod('Pivot head',(x,y+.012,z),(x,y-.018,z),r,bright,12,.002)

def hoop(name,x,y,z,r,gauge,mat):
    line(name,[(x+r*math.cos(j*math.tau/64),y,z+r*math.sin(j*math.tau/64)) for j in range(64)],gauge,mat,True)

section('Floor and brick piers')
box('Level working bench',(0,0,-.104),(12,4,.208),ground,.04)
posts=(-5.47,-2.45,1.30,5.23)
rows=(-1.44,1.762)
for x in posts:
    for y in rows:
        box('Concrete pier shoe',(x,y,.057),(.53,.458,.114),concrete)
        box('Mortar core',(x,y,.285),(.407,.407,.343),mortar,.003)
        for j in range(5):
            for k in (-1,1):
                turn=j%2==0;dims=(.201,.426) if turn else (.426,.201)
                box('Bonded pier brick',(x+k*.108 if turn else x,y if turn else y+k*.108,.149+j*.069),(*dims,.0615),rng.choice(bricks),.005)
        box('Pier cap',(x,y,.489),(.468,.456,.061),concrete,.007)
        box('Post sole plate',(x,y,.544),(.344,.337,.048),steel,.006)
        for dx in (-.132,.132):
            for dy in (-.122,.122):bolt(x+dx,y+dy,.568)
roof=coll=collection('Lift-off shelter | trusses and corrugated roof',whole)
asset.children.link(roof)
group=empty('Shelter')
def rz(y):return 3.18-abs(y-.10)*.385
for x in posts:
    for y in rows:
        box('Iron column web',(x,y,1.49),(.055,.133,1.85),steel,.004)
        for dx in (-.057,.057):
            box('Column flange',(x+dx,y,1.49),(.030,.160,1.85),steel,.003)
        box('Capital plate',(x,y,2.425),(.231,.208,.059),cast,.006)
        for dx in (-1,1):
            if -5.72<x+dx*.51<5.70:girder('Eave knee brace',(x,y,1.99),(x+dx*.50,y,2.455),.064,.080,steel)
        for z in (2.01,2.30):pin(x,y-.085,z)
    girder('Gable tie',(x,-1.84,2.48),(x,1.93,2.48),.085,.10,steel)
    for y in (-1.84,1.93):
        girder('Iron rafter',(x,y,rz(y)-.080),(x,.10,3.10),.083,.102,steel)
        mid=(y+.10)/2
        girder('Truss diagonal',(x,.10,2.48),(x,mid,rz(mid)-.09),.059,.068,steel)
    girder('King post',(x,.10,2.48),(x,.10,3.10),.074,.07,steel)
for y in rows:box('Continuous eave beam',(-.09,y,2.478),(11.41,.141,.085),steel,.005)
for y in (-1.76,-.93,.10,.99,1.80):box('Purlin',(-.08,y,rz(y)-.045),(11.41,.078,.09),steel,.004)
for i in range(15):
    x0=-5.83+i*.767;x1=x0+.767
    for y in (-1.89,1.96):
        folded('Corrugated roof sheet',lambda x,u,h:(x,u,rz(u)+h),x0,x1,lambda x:max(y,.10),lambda x:min(y,.10),roofmetal)
        for t in (.12,.52,.93):
            yy=.10+(y-.10)*t
            for xx in (x0+.09,x1-.09):rod('Roofing screw',(xx,yy,rz(yy)+.002),(xx,yy,rz(yy)+.025),.018,bright,8)
for x in (-5.83,5.675):
    for y in (-1.89,1.96):girder('Folded verge',(x,y,rz(y)),(x,.10,3.18),.046,.050,bright)
slab('Ridge flashing',[(-5.83,-.018,3.158),(-5.83,.10,3.211),(-5.83,.219,3.158)],(11.505,0,0),roofmetal)
coll=works
section('Riveted machine bed')
Y=1.
for y in (.30,1.68):
    box('Chassis web',(-.10,y,.60),(10.63,.061,.16),steel,.006)
    for z in (.515,.685):box('Frame flange',(-.10,y,z),(10.63,.106,.022),cast,.003)
for x in (-5.26,-3.65,-2.93,-.75,.92,2.28,4.72,5.19):
    for y in (.30,1.68):
        box('Machine foot',(x,y,.045),(.23,.22,.085),concrete,.009)
        box('Trestle sole',(x,y,.103),(.185,.164,.033),cast,.004)
        box('Trestle leg',(x,y,.373),(.083,.093,.530),steel,.004)
        for dx in (-.071,.071):bolt(x+dx,y,.121,.016)
        pin(x,y-.053,.60)
    box('Cross member',(x,Y,.571),(.079,1.46,.095),steel,.004)
for x in (-5.26,-2.93,-.75,2.28):
    for y in (.30,1.68):girder('Bed stay',(x,y,.16),(x+.52,y,.57),.041,.051,steel)

def trough(name,a,b,wa,wb,lip=.125):
    a,b=Vector(a),Vector(b);d=b-a;n=Vector((-d.y,d.x,0)).normalized()
    slab(name+' liner',[a-n*wa/2,b-n*wb/2,b+n*wb/2,a+n*wa/2],(0,0,-.021),cast)
    for sign in (-1,1):
        p=a+sign*n*wa/2;q=b+sign*n*wb/2;up=Vector((0,0,lip))
        slab(name+' cheek',[p,q,q+up,p+up],sign*n*.022,steel)
        trim=d.normalized()*.020
        line(name+' rolled rim',[p+up+trim,q+up-trim],.014,cast)

section('Mixed feed hopper and slatted elevator')
trough('Intake',(-6,Y,.80),(-5.74,Y,.74),.60,.78,.13)
upper=[(-5.76,.57,.74),(-4.87,.48,1.16),(-4.87,1.52,1.16),(-5.76,1.43,.74)]
lower=[(-5.45,.75,.49),(-5.12,.75,.48),(-5.12,1.25,.48),(-5.45,1.25,.49)]
for i in (0,2,3):
    j=(i+1)%4;slab('Hopper plate',[upper[i],upper[j],lower[j],lower[i]],(0,0,-.021),cast)
line('Rolled hopper rim',upper,.028,steel,True)
for y in (.53,1.47):girder('Hopper leg',(-5.21,y,.65),(-5.59,y,.795),.063,.058,cast)

def conveyor(name,x0,z0,x1,z1,width,r,cleated):
    length=math.hypot(x1-x0,z1-z0);dx=(x1-x0)/length;dz=(z1-z0)/length;nx,nz=-dz,dx
    profile=[]
    for x,z,sign in ((x1,z1,1),(x0,z0,-1)):
        for j in range(25):
            t=math.pi*j/24
            profile.append((x+sign*r*(nx*math.cos(t)+dx*math.sin(t)),z+sign*r*(nz*math.cos(t)+dz*math.sin(t))))
    vs=[(x,Y+k*width/2,z) for x,z in profile for k in (-1,1)]
    fs=[(i*2,i*2+1,2*((i+1)%len(profile))+1,2*((i+1)%len(profile))) for i in range(len(profile))]
    ob=woven_uv(mesh(name+' endless canvas',vs,fs,canvas));ob.modifiers.new('Belt carcass','SOLIDIFY').thickness=.012
    for x,z in ((x0,z0),(x1,z1)):
        rod('End drum',(x,Y-width/2-.01,z),(x,Y+width/2+.01,z),r-.014,cast,36)
        rod('Drum shaft',(x,.17,z),(x,1.74,z),.040,bright,18)
        for y in (.30,1.68):
            box('Shaft pedestal',(x,y,(.67+z)*.5),(.094,.095,max(.05,abs(z-.67))),steel)
            box('Pillow block',(x,y,z),(.16,.131,.124),cast)
            for v in (-.055,.055):bolt(x+v,y,z+.065,.021)
    if cleated:
        for j in range(18):
            for k in (-1,1):
                t=(j+.5)*length/18
                box('Elevator cleat',(x0+dx*t+nx*k*(r+.025),Y,z0+dz*t+nz*k*(r+.025)),(.044,width-.045,.058),wood,.005,(0,-math.atan2(dz,dx),0))
        for y in (Y-width/2-.03,Y+width/2+.03):girder('Elevator cheek',(x0,y,z0+.08),(x1,y,z1+.08),.05,.176,steel)
conveyor('Feed elevator',-5.35,.381,-3.53,1.577,.65,.132,True)
trough('Elevator head spoon',(-3.46,Y,1.594),(-3.18,Y,1.54),.76,1.02,.095)

pitch=math.tan(math.radians(3))
screens=[(-3.24,-.72,1.541),(-.62,1.91,1.37)]
def height(s,x):return s[2]-(x-s[0])*pitch

def screen_weave(s):
    # Physical warp and weft. Alternate crimps keep the two sets of ribbons apart.
    a,b,_=s;x0,x1=a+.056,b-.056;y0,y1=Y-.476,Y+.476
    nx=round((x1-x0)/.032);ny=30
    dx=(x1-x0)/nx;dy=(y1-y0)/ny;vv=[];ff=[]
    def yarn(x,y,warp,i,count):
        k=len(vv)
        for j in range(count+1):
            xx=x+j*dx if warp else x;yy=y if warp else y+j*dy
            z=height(s,xx)+.0045*math.cos(math.pi*(j+i))*(1 if warp else -1)
            ex=0 if warp else .009;ey=.009 if warp else 0
            vv.extend([(xx-ex,yy-ey,z-.002),(xx,yy,z+.002),(xx+ex,yy+ey,z-.002)])
            if j:
                t=k+3*j;ff.extend([(t-3,t-2,t+1,t),(t-2,t-1,t+2,t+1)])
    for i in range(ny+1):yarn(x0,y0+i*dy,True,i,nx)
    for i in range(nx+1):yarn(x0+i*dx,y0,False,i,ny)
    ob=woven_uv(mesh('Open woven canvas | warp and weft',vv,ff,canvas))
    ob['longitudinal_pitch_deg']=3
    ob['transverse_pitch_deg']=0
for idx,s in enumerate(screens):
    section('Screen cassette '+str(idx+1))
    a,b,top=s
    for y in (Y-.566,Y+.566):girder('Boxed screen rail',(a,y,top-.028),(b,y,height(s,b)-.028),.079,.094,cast)
    for x in (a,b):box('Screen end rail',(x,Y,height(s,x)-.028),(.074,1.20,.091),cast,.011)
    screen_weave(s)
    for y in (Y-.478,Y+.478):
        girder('Folded canvas hem',(a+.045,y,height(s,a+.045)),(b-.045,y,height(s,b-.045)),.045,.020,canvas)
        for j in range(14):
            x=a+.12+j*(b-a-.24)/13;z=height(s,x)
            k=1 if y>Y else -1
            line('Laced selvedge',[(x-.018,y-k*.014,z+.010),(x,y+k*.072,z+.028),(x+.017,y+k*.091,z+.023),(x+.024,y+k*.096,z-.018)],.009,canvas)
    for x in (a+.18,(a+b)/2,b-.18):
        z=height(s,x)
        box('Under-cloth bearer',(x,Y,z-.024),(.032,.984,.03),wood,.003)
        for y in (.393,1.607):
            box('Tension clevis',(x,y,z-.020),(.089,.077,.078),steel,.004)
            rod('Drawbolt',(x,y-.067,z),(x,y+.073,z),.013,bright)
            rod('Tension nut',(x,y-.070,z),(x,y-.045,z),.027,bright,6)
    for x in (a+.24,b-.24):
        z=height(s,x)
        for y in (.37,1.63):
            girder('Shaker suspension link',(x-.085,y,.70),(x,y,z-.063),.061,.028,steel)
            rod('Suspension pivot',(x,y-.095,z-.067),(x,y+.095,z-.067),.037,bright)
            box('Suspension lug',(x-.085,y,.712),(.106,.087,.155),cast,.006)
    trough('Internal fines tray',(a,Y,top-.124),(b,Y,height(s,b)-.124),1.04,1.04,.044)
trough('Interstage apron',(-.76,Y,height(screens[0],-.76)-.016),(-.57,Y,1.365),1.01,1.01,.04)
trough('Fines tray bridge',(-.76,Y,height(screens[0],-.76)-.134),(-.57,Y,1.244),1.03,1.03,.024)

section('Picking table and discharge')
conveyor('Picking table',2.06,.964,4.99,.964,.98,.129,False)
for k in (-1,1):
    y=Y+k*.522
    for a,b in ([(2.00,5.07)] if k==-1 else [(2.00,2.61),(3.39,5.07)]):
        box('Picking board',((a+b)/2,y,1.137),(b-a,.046,.133),wood,.005)
        for x in (a+.078,b-.078):pin(x,y-.025,1.13,.016)
trough('Coarse feed spoon',(1.88,Y,1.221),(2.12,Y,1.124),1.02,.94,.062)
trough('Fines return spoon',(1.87,Y,1.117),(2.10,Y,1.098),1.02,.92,.018)
trough('Primary ore delivery',(5.00,Y,1.068),(6,Y,.80),.95,.60)
trough('Reject delivery',(3,1.487,1.084),(3,2,.80),.74,.60)
for x,y,z in ((5.60,.68,.882),(5.60,1.32,.882),(2.75,1.83,.873),(3.25,1.83,.873)):
    box('Outlet shoe',(x,y,.043),(.15,.14,.086),concrete)
    girder('Chute support',(x,y,.08),(x,y,z),.061,.058,steel)
section('Reject gate and manual selector')
px,py=3.33,1.485
rod('Flap pintle',(px,py,1.056),(px,py,1.39),.034,bright)
slab('Hinged reject deflector',[(px,py,1.115),(px-.55,py-.53,1.115),(px-.55,py-.53,1.237),(px,py,1.237)],(.013,-.014,0),cast)
rod('Gate handle',(px,py,1.37),(px-.21,.456,1.46),.021,steel)
rod('Timber hand grip',(px-.21,.456,1.46),(px-.24,.32,1.471),.032,wood)

section('Flywheel, crankshaft and shaker linkage')
fx,fz=-3.91,.82
for y in (.25,1.57):
    box('Crankshaft bearing seat',(fx,y,.722),(.23,.18,.081),steel)
    box('Split bearing cap',(fx,y,.807),(.181,.176,.119),cast)
    for dx in (-.071,.071):bolt(fx+dx,y,.87,.022)
    rod('Brass oiler stem',(fx,y,.866),(fx,y,.916),.017,brass)
    rod('Reservoir',(fx,y,.912),(fx,y,.977),.037,brass,20)
    rod('Oiler lid',(fx,y,.974),(fx,y,.986),.043,brass,20)
rod('Main shaft',(fx,-.225,fz),(fx,1.70,fz),.053,bright,24)
for y in (-.184,-.141):
    hoop('Cast flywheel rim',fx,y,fz,.447,.030,cast)
for j in range(7):
    t=j*math.tau/7
    rod('Flywheel spoke',(fx+.075*math.cos(t),-.164,fz+.075*math.sin(t)),(fx+.435*math.cos(t),-.164,fz+.435*math.sin(t)),.026,cast)
rod('Flywheel boss',(fx,-.215,fz),(fx,-.115,fz),.09,cast,28)
rod('Crank arm',(fx,-.223,fz),(fx-.30,-.223,fz-.121),.025,bright)
rod('Revolving crank grip',(fx-.30,-.386,fz-.121),(fx-.30,-.221,fz-.121),.031,wood,20)
rod('Eccentric disc',(fx,.014,fz),(fx,.108,fz),.14,cast,32)
rod('Offset crank pin',(fx+.079,-.042,fz+.044),(fx+.079,.053,fz+.044),.038,bright)
for s in screens:
    x=s[0]+.25
    z=height(s,x)-.075
    rod('Shaker cross pin',(x,-.049,z),(x,.45,z),.038,bright)
    box('Rocker cheek',(x,.242,z-.056),(.106,.236,.19),cast,.009)
x1=screens[0][0]+.25;x2=screens[1][0]+.25
z1=height(screens[0],x1)-.075;z2=height(screens[1],x2)-.075
for a,b,y in [((fx+.079,fz+.044),(x1,z1),-.020),((x1,z1),(x2,z2),.066)]:
    girder('Shaker connecting rod',(a[0],y,a[1]),(b[0],y,b[1]),.070,.049,steel)
    for x,z in (a,b):
        rod('Connecting rod big end',(x,y-.028,z),(x,y+.028,z),.063,cast,24)
        pin(x,y-.036,z,.029)
# Transmission loops on the far side, with external tangents between drive wheels.
def drive(name,a,b,r1,r2,y):
    x,z=a;xx,zz=b;L=math.hypot(xx-x,zz-z)
    angle=math.atan2(zz-z,xx-x);gap=math.acos((r1-r2)/L)
    t1=angle+gap;t2=angle-gap
    points=[]
    for cx,cz,r,ta,tb in ((xx,zz,r2,t1,t2),(x,z,r1,t2,t1-2*math.pi)):
        for j in range(25):
            t=ta+(tb-ta)*j/24;points.append((cx+r*math.cos(t),cz+r*math.sin(t)))
        rod(name+' pulley',(cx,y-.023,cz),(cx,y+.023,cz),r-.006,cast,32)
        rod('Keyed drive hub',(cx,.196,cz),(cx,y-.026,cz),.038,bright,18)
    vs=[(u,y+v,h) for u,h in points for v in (-.022,.022)]
    fs=[(2*i,2*i+1,2*((i+1)%len(points))+1,2*((i+1)%len(points))) for i in range(len(points))]
    mesh(name+' drive belt',vs,fs,wood).modifiers.new('Flat belting gauge','SOLIDIFY').thickness=.008
drive('Lift takeoff',(fx,fz),(-3.53,1.577),.155,.116,.144)
drive('Picking takeoff',(fx,fz),(2.06,.964),.099,.115,-.074)

# Service-side iron cheek plates and timber wear liners below the screens.
section('Service face and workshop tools')
for a,b in ((-3.29,-1.98),(-1.96,-.67),(-.61,.60),(.62,1.91)):
    box('Bolt-on screen bed cheek',((a+b)/2,.31,.777),(b-a,.065,.166),cast,.009)
    for x in (a+.079,(a+b)/2,b-.079):
        for z in (.727,.829):pin(x,.266,z,.021)
for x in (-2.72,-1.41,.24,1.51):
    tray_z=height(screens[0] if x<-.72 else screens[1],x)-.145
    box('Tray saddle',(x,Y,tray_z-.017),(.055,1.43,.034),cast,.004)
    for y in (.31,1.68):
        box('Tray riser',(x,y,(tray_z-.034+.69)/2),(.047,.039,tray_z-.034-.69),steel,.004)
for x in (-2.82,-1.91,-.95,.20,1.47):
    z=height(screens[0] if x<-.72 else screens[1],x)-.07
    for y in (.452,1.55):pin(x,y-.06,z,.018)
# A small sheet-iron bucket and two long-handled tools stand by the front pier.
def bucket(cx,cy):
    n=24
    rings=[[(cx+r*math.cos(j*math.tau/n),cy+r*math.sin(j*math.tau/n),z) for j in range(n)] for r,z in ((.12,.016),(.167,.317),(.157,.317),(.114,.035))]
    vs=[v for ring in rings for v in ring]
    fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)]
    mesh('Galvanised tool pail',vs,fs+[tuple(range(3*n,4*n))],roofmetal,.002)
    line('Rolled pail rim',rings[1],.010,bright,True)
    line('Wire bail',[(cx+.157*math.cos(j*math.pi/16),cy,.26+.217*math.sin(j*math.pi/16)) for j in range(17)],.009,bright)
bucket(.80,-1.46)
rod('Shovel ash handle',(1.55,-1.42,.26),(1.33,-1.42,1.04),.023,wood,16)
slab('Worn shovel blade',[(1.446,-1.45,.29),(1.657,-1.45,.29),(1.669,-1.49,.086),(1.57,-1.53,.021),(1.458,-1.49,.086)],(0,.015,0),cast)
rod('Rake handle',(1.69,-1.47,.13),(1.39,-1.46,1.27),.020,wood,16)
rod('Rake crossbar',(1.58,-1.47,.124),(1.82,-1.47,.124),.016,steel)
for j in range(6):rod('Forged rake tooth',(1.59+j*.043,-1.47,.124),(1.59+j*.043,-1.53,.018),.008,steel)
# Show mixed feed through the two screens; samples are children of their station.
section('Feed samples | ore and host rock')
def sample(x,y,surface,r,mat):
    rock('Red primary' if mat==ore else 'Grey host rock',x,y,surface+r*.38,r*1.24,r,r*.70,mat)
for j in range(48):
    x=rng.uniform(-5.58,-5.02);y=rng.uniform(.67,1.32);r=rng.uniform(.052,.099)
    sample(x,y,.63+.10*(x+5.58)+(.11 if j>34 else 0),r,ore if j%3==0 else waste)
for s in screens:
    for j in range(23):
        x=rng.uniform(s[0]+.13,s[1]-.13);y=rng.uniform(.64,1.36)
        sample(x,y,height(s,x)+.004,rng.uniform(.033,.064),rng.choice((waste,waste,ore)))
for j in range(29):
    x=rng.uniform(2.19,4.96);y=rng.uniform(.60,1.39)
    if 2.68<x<3.40 and y>1.:continue
    sample(x,y,1.093,rng.uniform(.03,.064),ore if x>3.33 or j%3 else waste)
for j in range(13):
    x=rng.uniform(5.32,5.91);y=rng.uniform(.83,1.18)
    sample(x,y,1.068-(x-5)*.268,rng.uniform(.034,.062),ore)
for j in range(10):
    y=rng.uniform(1.62,1.94);x=rng.uniform(2.82,3.17)
    sample(x,y,1.084-(y-1.487)*.284/.513,rng.uniform(.030,.057),waste)

sys.path.insert(0,str(repo/'tools'))
import asset_contract
ports=[('mixed_in','west',[0,0],'in'),('primary_ore_out','east',[5,0],'out'),('reject_out','north',[4,0],'out')]
for key,direction,offset,kind in ports:
    x,z,gz=asset_contract.position(dict(direction=direction,offset=offset,height=.8),[6,2])
    y=-gz
    section('PortFitting_'+key+'_'+kind)
    port=empty('Port_'+key);port.parent=root;port.location=(x,y,z)
    port['kind']=kind;port['transport_class']='bulk';port['direction']=direction
    for k in (-1,1):
        if direction=='north':
            box('Bulk class stripe',(x+k*.312,y-.032,.871),(.029,.063,.14),band,.002)
        else:
            box('Bulk class stripe',(x+(.032 if direction=='west' else -.032),y+k*.312,.869),(.063,.029,.138),band,.002)

# Render-only scenes use the same machine collection for every shot.
stage=material('Warm neutral studio',(.33,.315,.285),.91)
label_mat=material('Plan ink',(.032,.035,.027),.92)
def label(name,x,y,size=.177):
    data=bpy.data.curves.new(name,'FONT');data.body=name;data.size=size;data.align_x='CENTER'
    obj=bpy.data.objects.new(name,data);coll.objects.link(obj);obj.location=(x,y,.024);data.materials.append(label_mat)
for sc,key in zip(scenes,('whole','roof-off','plan','side')):
    coll=collection('Review only | '+key,sc);group=None
    if sc!=side:box('Studio floor',(0,0,-.248),(220,220,.078),stage,0)
    world=bpy.data.worlds.new('Diffuse daylight '+key);world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.80,.84,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.58;sc.world=world
    for name,loc,power,size,col in [('Workshop daylight',(-3,-6,9),1450,6,(1,.93,.82)),('Sky fill',(6,-3,7),950,6,(.84,.91,1)),('Back light',(2,7,8),1550,6,(1,.93,.84))]:
        light(name,loc,power,size,col,(0,0,.9))
    if sc==whole:light('Front workshop bounce',(0,-6,3.1),530,4.0,(1,.87,.72),(0,.8,1.05))
    if sc==plan:
        cam=camera('Roof-off plan',(0,0,0),(0,0,12),14.5);cam.rotation_euler=(0,0,0)
        for txt,x,y in [('Mixed feed',-5.56,-2.62),('Primary ore',5.45,-2.62),('Rock rejects',3.0,2.61)]:
            label(txt,x,y,.215)
        for pts in [[(-5.57,-2.39,.02),(-6.46,-2.10,.02),(-6.46,1,.02),(-6.05,1,.02)],[(5.48,-2.39,.02),(6.46,-2.10,.02),(6.46,1,.02),(6.05,1,.02)],[(3,2.47,.02),(3,2.06,.02)]]:
            line('Plan leader',pts,.011,label_mat)
    elif sc==side:
        cam=camera('Screen side elevation',(0,0,.91),(0,-16,.02),13.0)
    elif sc==opened:
        cam=camera('Screen cassettes and outlets',(0,.20,.82),(3.1,-10,12.3),14.9)
    else:cam=camera('Complete sorter',(0,0,1.4),(3.15,-16,2.62),13.25)
    sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
    sc.render.resolution_x=1650;sc.render.resolution_y=820 if sc!=side else 530
    sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//renders/ore-sorter-g1-'+key+'.png'

bpy.context.window.scene=whole;bpy.context.view_layer.update()
assert weave_image.packed_file
assert all(works in sc.collection.children[:] for sc in scenes)
assert roof in whole.collection.children[:] and all(roof not in sc.collection.children[:] for sc in (opened,plan,side))
assert len([p for p in works.objects if p.name.startswith('Port_') and p.get('kind')=='out'])==2
for s in screens:
    assert abs(math.degrees(math.atan((height(s,s[0])-height(s,s[1]))/(s[1]-s[0])))-3)<.001
for col in (works,roof):
    for ob in col.objects:
        if ob.type not in ('MESH','CURVE'):continue
        for corner in ob.bound_box:
            p=ob.matrix_world@Vector(corner)
            # Curve bounding boxes include the circular gauge at open ends.
            assert abs(p.x)<6.025 and abs(p.y)<2.025,(ob.name,p[:])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'ore-sorter-g1.blend'),compress=True)
for sc in scenes:bpy.ops.render.render(write_still=True,scene=sc.name)
