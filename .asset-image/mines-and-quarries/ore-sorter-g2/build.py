"""Build the review source and three views of the TL3 powered sorting line."""
import ast
import math
import random
from pathlib import Path
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
rng=random.Random(2994)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='01 | Sorting shed'
scene.unit_settings.system='METRIC'
group=None

def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(repo/'.asset-image/pickups/build_pickup.py','setup finish mesh box rod line loft slab empty')
reuse(mine/'mine-control-g2/build.py','surface camera light')
steel=surface('Rolled steel',[(.040,.045,.043),(.086,.095,.092),(.16,.12,.080)],6,.56,.60)
reuse(mine/'mine-control-g2/build.py','girder')
reuse(mine/'pit-development-g1/build.py','folded rock')
reuse(mine/'ore-sorter-g1/build.py','trough bolt')
bright=material('Cold rolled edge',(.31,.32,.30),.37,.67)
cast=surface('Wear liner',[(.091,.058,.039),(.19,.136,.103),(.28,.23,.18)],7,.59)
zinc=surface('Mottled zinc',[(.13,.14,.13),(.30,.33,.32),(.42,.41,.36)],5,.55,.57)
iron=surface('Green industrial enamel',[(.062,.081,.072),(.105,.19,.16),(.20,.30,.23)],4,.34)
yellow=surface('Ochre safety enamel',[(.32,.16,.024),(.72,.41,.043),(.86,.55,.081)],7,.32)
concrete=surface('Cast concrete',[(.18,.18,.16),(.33,.32,.28),(.48,.46,.40)],10)
belt=surface('Rubberised fabric',[(.025,.026,.024),(.067,.069,.062)],14,axes=(1,4,5))
ore=surface('Ironstone',[(.16,.058,.021),(.37,.12,.039),(.52,.21,.072)],9)
waste=surface('Gangue',[(.12,.13,.136),(.31,.32,.30),(.43,.42,.37)],8)
ivory=material('Instrument enamel',(.82,.77,.62))
ink=material('Graphite and cable',(.027,.030,.027))
red=material('Safety red',(.56,.061,.028))
ground=surface('Quarry gravel',[(.12,.115,.096),(.22,.204,.17),(.31,.29,.24)],14)
asset=collection('Ore Sorter G2 | sorting line',scene);asset.asset_mark()
asset['footprint_m']=[12,4]
asset['technology_level']=3
def section(name):
    global coll
    coll=collection(name);asset.children.link(coll)
    return coll

def sign(name,body,at,size,material,towards_north=True):
    data=bpy.data.curves.new(name,'FONT');data.body=body;data.size=size;data.align_x='CENTER';data.align_y='CENTER'
    ob=setup(bpy.data.objects.new(name,data),name,material);ob.location=at
    ob.rotation_euler=(math.pi/2,0,math.pi if towards_north else 0)
    return ob

def plate(name,x,y,z,w,h,body,north=True):
    box(name+' enamel plate',(x,y,z),(w,.025,h),yellow,.007)
    sign(name,body,(x,y+(.016 if north else -.016),z),h*.58,ink,north)

def post(name,x,y,z):
    box('Pier cap',(x,y,.145),(.33,.33,.13),concrete,.008)
    box('Anchor plate',(x,y,.226),(.29,.265,.032),steel,.003)
    box(name+' web',(x,y,(z+.24)/2),(.026,.115,z-.24),steel,.002)
    for dy in (-.064,.064):
        box(name+' flange',(x,y+dy,(z+.24)/2),(.149,.022,z-.24),steel,.002)
    for dx in (-.107,.107):
        for dy in (-.093,.093):bolt(x+dx,y+dy,.242,.014)

def conveyor(name,x0,z0,x1,z1,width,r,cleats=False):
    """Pulley coordinates are shaft centres; deposit heights below use top belt tangent."""
    slope=math.atan2(z1-z0,x1-x0)
    dx,dz=math.cos(slope),math.sin(slope)
    path=[]
    for x,z,s in ((x1,z1,1),(x0,z0,-1)):
        for j in range(21):
            a=math.pi*j/20
            path.append((x+s*r*(-dz*math.cos(a)+dx*math.sin(a)),z+s*r*(dx*math.cos(a)+dz*math.sin(a))))
    vs=[(x,1+side*width/2,z) for x,z in path for side in (-1,1)]
    ob=mesh(name+' belt',vs,[(2*i,2*i+1,2*((i+1)%len(path))+1,2*((i+1)%len(path))) for i in range(len(path))],belt)
    ob.modifiers.new('Fabric carcass','SOLIDIFY').thickness=.008
    for x,z in ((x0,z0),(x1,z1)):
        rod(name+' crowned drum',(x,1-width/2-.005,z),(x,1+width/2+.005,z),r-.011,steel,28)
        rod('Axle',(x,1-width/2-.13,z),(x,1+width/2+.13,z),.037,bright)
        for s in (-1,1):
            yy=1+s*(width/2+.08)
            box('Pillow block',(x,yy,z),(.148,.093,.106),iron,.01)
    for s in (-1,1):
        yy=1+s*(width/2+.086)
        girder('Conveyor stringer',(x0,yy,z0-.064),(x1,yy,z1-.064),.075,.111,steel)
    n=math.ceil((x1-x0)/.43)
    for i in range(1,n):
        u=i/n;x=x0+(x1-x0)*u;z=z0+(z1-z0)*u
        if name=='Short calibrated weigh feeder' and abs(x+1.10)<.45:continue
        rod('Carrying idler',(x,1-width/2,z+r-.044),(x,1+width/2,z+r-.044),.037,bright,16)
        if cleats:box('Moulded lift flight',(x-dz*(r+.026),1,z+dx*(r+.026)),(.037,width-.055,.058),belt,.003,(0,-slope,0))

def motor(name,x,y,z):
    box(name+' bed',(x,y,z-.16),(.59,.38,.061),steel,.007)
    rod(name+' barrel',(x-.23,y,z),(x+.20,y,z),.132,iron,28)
    for i in range(11):
        xx=x-.19+i*.031
        rod('Cast cooling fin',(xx,y,z),(xx+.011,y,z),.146,iron,20)
    rod('Fan cowl',(x+.17,y,z),(x+.24,y,z),.145,steel,28)
    box('Terminal cover',(x,y,z+.15),(.14,.12,.057),iron,.007)

def feeder_drive(name, x, z, outer_y, shaft_end_y, mount_y):
    # Fixed to the head-pulley frame, clear of the central live weigh bridge.
    mx=x-.33
    for xx in (mx-.18,mx+.16):
        girder(name+' bed cantilever',(xx,mount_y,z-.19),(xx,outer_y,z-.19),.055,.066,steel)
    motor(name,mx,outer_y,z)
    box(name+' bevel reducer',(x,outer_y,z),(.20,.20,.215),iron,.016)
    rod(name+' output coupling',(x,outer_y,z),(x,shaft_end_y,z),.063,bright,20)
    for dx in (-.082,.082):
        rod(name+' reducer bolt',(x+dx,outer_y-.106,z+.077),(x+dx,outer_y+.106,z+.077),.013,bright,6)

def add_material(x,y,z,r,mat):
    rock('Iron-bearing rock' if mat==ore else 'Grey reject',x,y,z+r*.52,r*1.22,r,r*.67,mat)

section('01 | Slab, floor and support steel')
box('Bench foundation',(0,0,.033),(12,4,.066),concrete,.014)
for x in (-5.48,-2.56,1.73,5.31):
    for y in (-1.78,1.78):
        post('Canopy column',x,y,3.12)
        for d in [-1,1]:
            if abs(x+d*.4)<5.55:girder('Gusseted portal knee',(x,y,2.71),(x+d*.4,y,3.12),.068,.067,steel)
# Service platform and open stair on the south; access does not cross either discharge.
for x in (-4.33,-2.56,.25,2.86,5.08):
    for y in (-1.6,-.07):
        box('Walkway leg',(x,y,.31),(.075,.075,.48),steel)
for y in (-1.66,-.03):
    box('Walkway channel',(.38,y,.568),(9.62,.079,.14),steel,.004)
for i in range(28):
    x=-4.40+(i+.5)*.344
    box('Chequer plate panel',(x,-.84,.638),(.34,1.64,.052),steel,.004)
for x in (-4.40,-3.1,-1.76,-.38,.98,2.32,3.70,5.17):
    rod('Platform stanchion',(x,-1.63,.659),(x,-1.63,1.64),.026,yellow)
for z in (1.14,1.64):rod('Outer walkway rail',(-4.40,-1.63,z),(5.17,-1.63,z),.024,yellow)
for z in (1.14,1.64):rod('East return rail',(5.17,-1.63,z),(5.17,-.04,z),.023,yellow)
for j in range(4):
    x=-5.50+j*.293
    box('Stair tread',(x,-.86,.19+j*.149),(.284,.89,.045),steel,.005)
    box('Contrasting nosing',(x-.132,-.86,.212+j*.149),(.025,.89,.008),yellow,.001)
for y in (-1.33,-.39):
    girder('Stair stringer',(-5.65,y,.115),(-4.38,y,.612),.079,.087,steel)
    for x,z in ((-5.55,.20),(-4.46,.64)):rod('Stair newel',(x,y,z),(x,y,z+.96),.025,yellow)
    rod('Sloped handrail',(-5.57,y,1.15),(-4.45,y,1.60),.026,yellow)

section('02 | Infeed and powered elevator')
trough('Low feed shoe',(-6,1,.80),(-5.66,1,.69),.60,.85)
upper=[(-5.74,.57,.71),(-4.88,.42,1.30),(-4.88,1.58,1.30),(-5.74,1.43,.71)]
low=[(-5.55,.68,.53),(-5.19,.68,.54),(-5.19,1.32,.54),(-5.55,1.32,.53)]
for i in (0,2,3):
    j=(i+1)%4;slab('Flared hopper wear plate',[upper[i],upper[j],low[j],low[i]],(0,0,-.021),cast)
line('Hopper rim',upper,.021,bright,True)
conveyor('Cleated elevator',-5.41,.435,-2.34,2.47,.67,.111,True)
for x,z in ((-5.30,.46),(-3.80,1.47),(-2.38,2.45)):
    for y in (.56,1.44):post('Elevator trestle',x,y,z-.072)
feeder_drive('Elevator head drive',-2.34,2.47,.36,.56,.58)
trough('Elevator head spoon',(-2.31,1,2.51),(-2.04,1,2.36),.63,.72,.12)

section('03 | Weigh feeder and scale')
for x in (-2.03,-.40):
    for y in (.36,1.64):post('Weigh frame',x,y,1.80)
for y in (.36,1.64):
    box('Weigh feeder foundation beam',(-1.18,y,1.815),(2.07,.13,.16),iron,.008)
    for x in (-2.06,-.35):
        box('Head and tail mounting bracket',(x,y,2.03),(.16,.13,.35),iron)
    box('Sheet metal feeder skirt',(-1.25,y,2.39),(1.65,.043,.25),iron,.012)
    for x in (-1.9,-1.53,-1.17,-.8,-.48):
        rod('Skirt fastener',(x,y-.033,2.38),(x,y+.033,2.38),.025,bright,6)
conveyor('Short calibrated weigh feeder',-2.09,2.17,-.32,2.17,.99,.133)
feeder_drive('Metering head drive',-.32,2.17,1.76,1.55,1.60)
# Centre roller bears only on the weigh bridge and its two load cells.
for y in (.425,1.575):
    box('Load cell base',(-1.19,y,1.919),(.38,.15,.055),steel,.006)
    box('Shear beam load cell',(-1.19,y,1.988),(.29,.107,.078),bright,.009)
    rod('Load button',(-1.10,y,2.025),(-1.10,y,2.065),.037,bright)
    box('Weigh idler pedestal',(-1.10,y,2.145),(.106,.111,.161),iron,.006)
box('Weigh bridge',(-1.10,1,2.084),(.09,1.26,.051),iron)
rod('Live weighing idler',(-1.10,.48,2.241),(-1.10,1.52,2.241),.062,bright,24)
for y,sgn in ((1.675,1),(.32,-1)):
    box('Scale mounting bracket',(-1.26,y,2.055),(.39,.08,.31),iron)
    rod('Protected weigh dial',(-1.26,y,2.13),(-1.26,y+sgn*.106,2.13),.246,steel,40)
    yy=y+sgn*.11
    rod('Enamel scale face',(-1.26,yy,2.13),(-1.26,yy+sgn*.009,2.13),.218,ivory,48)
    for j in range(21):
        a=math.radians(-126+j*12.6)
        line('Calibration division',[(-1.26+k*math.sin(a),yy+sgn*.012,2.13+k*math.cos(a)) for k in (.157 if j%5==0 else .172,.193)],.003,ink)
    line('Red scale pointer',[(-1.26,yy+sgn*.018,2.13),(-1.19,yy+sgn*.018,2.286)],.008,red)
    sign('Feeder scale legend','t/h',(-1.26,yy+sgn*.020,2.055),.049,ink,sgn>0)
line('Load cell signal cable',[(-1.19,1.575,1.98),(-1.45,1.575,1.92),(-1.45,1.63,1.91),(-1.33,1.67,2.06)],.009,ink)
trough('Scale discharge',(-.32,1,2.245),(-.065,1,2.13),.91,1.07,.11)

section('04 | Spring mounted sizing screen')
for x in (.01,1.17):
    for y in (.34,1.66):
        post('Screen spring tower',x,y,1.48)
        box('Spring seat',(x,y,1.50),(.19,.17,.054),iron,.006)
        line('Helical isolator',[(x+.058*math.cos(j*math.tau/12),y+.058*math.sin(j*math.tau/12),1.526+j*.0033) for j in range(73)],.012,steel)
        box('Top spring plate',(x,y,1.78),(.19,.17,.049),bright,.004)
def screen_z(x):return 2.071-.09*x
for y in (.37,1.63):
    slab('Vibrating screen side',[(x,y,z) for x,z in ((-.13,1.80),(1.34,1.80),(1.34,2.10),(-.13,2.26))],(0,.03,0),iron)
    for x in (-.07,.22,.62,1.00,1.26):
        rod('Screen side bolt',(x,y-.012,1.905),(x,y+.042,1.905),.028,bright,6)
for i in range(31):
    x=-.13+i*.048
    rod('Replaceable screen cross wire',(x,.399,screen_z(x)),(x,1.625,screen_z(x)),.0065,bright,6,0)
for i in range(19):
    y=.43+i*.065
    rod('Screen warp wire',(-.13,y,screen_z(-.13)+.01),(1.31,y,screen_z(1.31)+.01),.006,steel,6,0)
trough('Fines collection pan',(-.13,1,1.935),(1.49,1,1.735),1.06,.35,.045)
trough('Coarse fraction lip',(1.30,1.20,screen_z(1.30)),(1.55,1.20,1.769),.69,.46,.065)
# Self-contained rotating unbalance motor: no fixed driveshaft bridges the spring isolation.
box('Vibrator mount',(.65,1.676,1.94),(.54,.13,.24),iron)
rod('Vibration exciter',(.39,1.762,1.96),(.92,1.762,1.96),.113,yellow,28)
for x in (.39,.89):rod('Eccentric weight cover',(x,1.762,1.96),(x+.055,1.762,1.96),.136,yellow,28)
line('Flexible exciter feed',[(.67,1.76,1.99),(.67,1.81,2.12),(.87,1.83,2.16),(.98,1.82,1.91),(1.1,1.75,1.54)],.012,ink)

section('05 | Powered picking belt and operator station')
conveyor('Slow picking conveyor',1.44,1.50,5.12,1.50,.89,.145)
for x in (1.54,2.61,3.51,4.96):
    for y in (.47,1.53):post('Belt stand',x,y,1.38)
for x in (1.55,3.66,4.94):
    box('Cross bearer',(x,1,1.365),(.083,1.24,.08),steel,.004)
box('Picking stance plate',(3.42,.224,.638),(2.65,.51,.052),steel,.004)
for x in (2.20,4.62):box('Apron bracket',(x,.18,.598),(.13,.57,.054),iron,.004)
# The covered cross chute drops below the return belt before passing across it.
trough('Pick pocket', (3,.196,1.55),(3,.46,1.14),.42,.51,.105)
trough('Underbelt reject crossing',(3,.46,1.14),(3,2,.8),.51,.60,.08)
for x in (2.71,3.29):
    box('Reject hanger',(x,1.80,.57),(.046,.068,.93),steel,.004)
trough('Primary ore lined discharge',(5.105,1,1.445),(6,1,.8),.81,.60,.143)
for y in (.59,1.41):girder('Chute bracket',(4.99,y,.57),(5.58,y,1.10),.055,.061,steel)
for x in (2.717,3.283):
    box('Reject nameplate upright',(x,1.905,.949),(.025,.027,.24),steel,.003)
plate('Reject outlet plate',3,1.91,1.045,.56,.135,'REJECT')
# Stencil across a bridge above the flowing ore, facing the discharge-end view.
for x in (5.36,5.76):
    floor_z=1.445-(x-5.105)*.645/.895
    edge=1+.405-(x-5.105)*.105/.895
    girder('Liner nameplate bracket',(x,edge,floor_z+.097),(x,1.396,1.276),.028,.027,steel)
plate('Ore discharge plate',5.56,1.403,1.274,.51,.14,'ORE')
plate('Weigh feeder identifier',-1.28,1.673,1.76,1.16,.14,'WEIGH FEEDER')
plate('Screen identifier',.59,1.657,1.809,.76,.10,'SIZING SCREEN')
# Compact gearmotor on the far side of the head pulley, off the operator walkway.
box('Drive bracket',(5.00,.24,1.297),(.99,.54,.071),steel,.006)
motor('Picking belt motor',4.83,.22,1.482)
box('Reduction gearbox',(5.13,.22,1.495),(.23,.30,.252),yellow,.019)
rod('Enclosed gearbox output',(5.12,.22,1.50),(5.12,.51,1.50),.061,steel)
for j in range(9):
    box('Drive guard slot',(5.09+j*.015,.059,1.49),(.006,.004,.113),ink,.001)
line('Pull stop cable',[(1.80,.22,1.14),(4.62,.22,1.14)],.009,red)
for x in (1.80,4.62):
    rod('Stop cable upright',(x,.22,.66),(x,.22,1.17),.020,steel)
    box('Pull switch',(x,.22,1.14),(.13,.072,.10),yellow,.006)
# Sealed belt controls reachable from the south aisle.
box('Local controls pedestal',(-1.24,.05,1.22),(.063,.067,1.12),steel)
box('Run controls enclosure',(-1.24,.05,1.74),(.34,.21,.28),iron,.015)
plate('Operator plate',-1.24,-.062,1.805,.25,.058,'FEED RATE',False)
for j,m in enumerate((red,yellow,ink)):
    rod('Operator switch',(-1.335+j*.094,-.057,1.68),(-1.335+j*.094,-.081,1.68),.022,m,12)

section('06 | Bulk coupling markers')
for key,position,direction in [('mixed_in',(-6,1,.8),'west'),('primary_ore_out',(6,1,.8),'east'),('reject_out',(3,2,.8),'north')]:
    marker=empty('Port_'+key);marker.location=position;marker['direction']=direction
    marker['kind']='in' if key=='mixed_in' else 'out';marker['transport_class']='bulk'
    for side in (-1,1):
        x,y,z=position
        if direction=='north':box('Coupling cheek',(x+side*.31,y-.034,.868),(.021,.068,.135),bright,.003)
        else:box('Coupling cheek',(x+(.036 if x<0 else -.036),y+side*.31,.868),(.07,.02,.135),bright,.003)

section('07 | Representative feed and discharge')
for i in range(34):
    x=rng.uniform(-5.48,-5.02)
    add_material(x,1+rng.uniform(-.23,.23),.58+(x+5.41)*.66,rng.uniform(.04,.076),ore if i%3==0 else waste)
for i in range(34):
    x=rng.uniform(-2.01,-.42)
    add_material(x,1+rng.uniform(-.39,.39),2.304,rng.uniform(.030,.066),waste if i%3 else ore)
for i in range(32):
    x=rng.uniform(-.05,1.24)
    add_material(x,1+rng.uniform(-.48,.48),screen_z(x)+.012,rng.uniform(.030,.079),ore if i%3==0 else waste)
for i in range(45):
    x=rng.uniform(1.60,5.08)
    add_material(x,1+rng.uniform(-.35,.35),1.648,rng.uniform(.036,.077),ore if x>3.1 or i%3==0 else waste)
for i in range(14):
    x=rng.uniform(5.26,5.94)
    add_material(x,1+rng.uniform(-.20,.20),1.445-(x-5.105)*.645/.895,rng.uniform(.032,.067),ore)
for i in range(12):
    y=rng.uniform(1.58,1.93)
    add_material(3+rng.uniform(-.18,.18),y,1.14-(y-.46)*.34/1.54,rng.uniform(.031,.062),waste)

roof=section('08 | Open steel shelter, roof and lighting')
ridge=3.76
def roof_z(y):return ridge-.29*abs(y)
for x in (-5.48,-2.56,1.73,5.31):
    girder('Truss tie',(x,-1.83,3.11),(x,1.83,3.11),.067,.08,steel)
    for y in (-1.89,1.89):
        girder('Roof rafter',(x,y,roof_z(y)-.065),(x,0,ridge-.065),.078,.087,steel)
        girder('Web diagonal',(x,0,3.12),(x,y*.5,roof_z(y*.5)-.071),.047,.054,steel)
    girder('King strut',(x,0,3.11),(x,0,ridge-.069),.051,.054,steel)
for y in (-1.81,-.94,0,.94,1.81):
    box('Eaves beam or purlin',(-.11,y,roof_z(y)-.082),(11.59,.09,.107),steel,.004)
for i in range(16):
    x0=-5.90+i*.724
    for yend in (-1.94,1.94):
        folded('Lapped corrugated zinc',lambda x,y,h:(x,y,roof_z(y)+h),x0,x0+.724,lambda x:max(0.,yend),lambda x:min(0.,yend),zinc)
        for x in (x0+.088,x0+.588):
            for y in (yend*.94,yend*.45):
                rod('Roof fastener',(x,y,roof_z(y)+.009),(x,y,roof_z(y)+.029),.012,bright,8,0)
slab('Ridge flashing',[(-5.90,-.1,ridge-.009),(-5.9,0,ridge+.032),(-5.9,.1,ridge-.009)],(11.584,0,0),zinc)
for x in (-3.65,.40,3.65):
    for dx in (-.3,.3):
        rod('Pendant suspension',(x+dx,-.52,2.86),(x+dx,-.52,roof_z(-.52)-.085),.007,ink)
    box('Inspection lamp hood',(x,-.52,2.86),(.74,.17,.074),iron,.013)
    box('Opal work lamp',(x,-.52,2.815),(.65,.117,.048),ivory,.012)

studio=collection('Review lighting and terrain',scene);coll=studio
box('Neutral quarry yard',(0,0,-.065),(65,65,.115),ground,0)
world=bpy.data.worlds.new('Quarry daylight');world.use_nodes=True
bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.47,.49,.52,1);bg.inputs[1].default_value=.48
scene.world=world
for name,loc,power,size,tint in [('High soft sun',(4,5,8),1900,6,(1,.92,.81)),('Sky fill',(-4,3.5,5),1050,5,(.80,.88,1)),('Far rim',(1,-6,6),1250,5,(1,.87,.71))]:
    light(name,loc,power,size,tint,(0,0,1.5))
hero=camera('Whole shed and both outlets',(0,.16,1.62),(6.65,14.8,4.61),14.8)
inside=camera('Roof removed, feed to discharge',(0,.10,1.03),(3.1,9.9,8.1),14.9)
detail=camera('Weigh bridge and screen',(-.41,1,1.95),(1.55,5.1,2.37),4.45)
scene.camera=hero
scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
views=[(scene,'01 | Sorting shed',hero,'whole'),(scene.copy(),'02 | Roof removed',inside,'roof-off'),(scene.copy(),'03 | Weighing and sizing',detail,'weighing-and-sizing')]
slug='ore-sorter-g2'
for sc,name,cam,suffix in views:
    sc.name=name;sc.use_fake_user=True;sc.camera=cam
    if cam!=hero:sc.view_layers[0].layer_collection.children[asset.name].children[roof.name].exclude=True
    sc.render.filepath='//renders/'+slug+'-'+suffix+'.png'
bpy.context.window.scene=scene;bpy.context.view_layer.update()
# Verify the three coupling locations against the existing game's tile/axis conversion.
import sys
sys.path.insert(0,str(repo/'tools'))
import asset_contract
for key,offset in [('mixed_in',[0,0]),('primary_ore_out',[5,0]),('reject_out',[4,0])]:
    marker=bpy.data.objects['Port_'+key]
    x,h,gz=asset_contract.position(dict(direction=marker['direction'],offset=offset,height=.8),[6,2])
    assert (marker.location-Vector((x,-gz,h))).length<.0001
assert len([ob for ob in asset.all_objects if ob.get('kind')=='out'])==2
# At the near edge of the return belt the reject cross-chute has headroom, including the cheeks.
assert 1.14+.08 < 1.50-.145-.008
assert 1.735 > 1.645 and 1.769 > 1.645
assert 3.11-.665>2.1
graph=bpy.context.evaluated_depsgraph_get()
coords=[]
for ob in asset.all_objects:
    if ob.type not in ('MESH','CURVE','FONT'):continue
    ev=ob.evaluated_get(graph);me=ev.to_mesh()
    coords.extend(ev.matrix_world@v.co for v in me.vertices);ev.to_mesh_clear()
for axis,half in enumerate((6,2)):
    lo=min(v[axis] for v in coords);hi=max(v[axis] for v in coords)
    assert abs(lo+half)<.006 and abs(hi-half)<.006,(axis,lo,hi)
print('Validated bounds 12 x 4 m, three bulk interfaces at 0.80 m, screen transfers and cross chute',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/(slug+'.blend')),compress=True)
for sc,_,_,_ in views:
    bpy.context.window.scene=sc;bpy.ops.render.render(write_still=True,scene=sc.name)
