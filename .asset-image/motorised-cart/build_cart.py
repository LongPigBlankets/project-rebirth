"""Editable G1 motorised cart review model. Dimensions in metres, nose along -Y."""
import ast
import math
from math import sin, cos, pi, tau
from pathlib import Path
import random
import bpy
from mathutils import Vector
base=Path(__file__).resolve().parent
for folder in ('builds','renders'):
    (base/folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
coll=bpy.data.collections.new('Motorised cart | vehicle')
scene.collection.children.link(coll)
V=Vector
def helpers(path,names):
    tree=ast.parse(path.read_text())
    funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=funcs,type_ignores=[]),str(path),'exec'),globals())
helpers(base.parent/'pickups/build_pickup.py',{'empty','setup','finish','mesh','box','rod','line','slab','loft','mat'})
root=group=empty('Motorised_Cart_G1')
root['forward_blender']='-Y'
rng=random.Random(2917)
def weather(name,col,metal,rough,scale,chips=.48):
    return mat(name,col,metal,rough,[(.19,(.045,.022,.014)),(chips-.055,(.155,.062,.029)),(chips-.012,(.29,.125,.048)),(chips,(.115,.074,.052)),(chips+.014,tuple(c*.75 for c in col)),(.70,col),(.82,tuple(c*1.14 for c in col))],scale,.27)
green=weather('Locker enamel | faded eucalyptus',(.19,.295,.215),.30,.62,16,.416)
green2=weather('Gate | pale surplus green',(.25,.32,.245),.32,.63,19,.431)
primer=weather('Sill repairs | oxblood primer',(.265,.061,.034),.45,.59,19,.427)
rust=weather('Angle iron | slow brown oxidation',(.152,.093,.063),.6,.66,21,.48)
steel=weather('Steel | rubbed edges',(.29,.25,.187),.70,.50,36,.384)
gunmetal=weather('Engine castings | oil-dark iron',(.115,.117,.103),.62,.52,19,.40)
bronze=weather('Old radiator brass',(.278,.204,.097),.66,.49,27,.40)
boltmetal=mat('Zinc nuts and hinge pins',(.305,.295,.25),.78,.42)
bright=boltmetal
helpers(base.parent/'trailer-trucks/build_regular.py',{'rect','beam','disk','bolt','rounded_ring'})
dark=mat('Recess',(.022,.020,.017),.30,.75)
rubber=mat('Tyre sidewall',(.056,.054,.047),.02,.85,[(.20,(.026,.025,.023)),(.78,(.079,.074,.063))],45,.26)
tread=mat('Dust in tyre tread',(.072,.065,.052),.03,.78,[(.24,(.048,.043,.038)),(.82,(.110,.092,.070))],32,.24)
seatmat=mat('Sun-cracked brown vinyl',(.072,.054,.042),.02,.56,[(.24,(.039,.031,.025)),(.81,(.107,.077,.054))],15,.18)
seam=mat('Weathered piping',(.144,.098,.066),.02,.66)
foam=mat('Exposed seat backing',(.318,.21,.103),.02,.90)
grain=[]
for k,t in enumerate((.83,1.05,.94,1.18)):
    m=mat('Old timber boards '+str(k),(.22,.13,.065),.025,.83,[(.26,(.068*t,.038*t,.021*t)),(.54,(.222*t,.136*t,.075*t)),(.76,(.32*t,.219*t,.130*t))],5,.32)
    nt=m.node_tree
    for node in list(nt.nodes):
        if node.type=='TEX_NOISE':
            source=node.inputs[0].links[0].from_socket
            sc=nt.nodes.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(18,.75,19)
            nt.links.new(source,sc.inputs[0]);nt.links.new(sc.outputs[0],node.inputs[0])
    grain.append(m)
lens=mat('Ambered optical glass',(.72,.61,.387),.17,.24)
hose=mat('Aged rubber hoses',(.034,.030,.025),.02,.73)
def marker(name,loc):
    ob=empty(name);ob.parent=root;ob.location=loc;return ob
def tread_blocks():
    verts=[];faces=[]
    for j in range(31):
        for row in (-1,0,1):
            a=tau*(j+.30*(row==0)+.12*row)/31
            k=len(verts)
            for r in (.237,.249):
                for da,dx in ((-.068,-.029),(.061,-.029),(.074,.029),(-.051,.029)):
                    x=row*.058+dx
                    angle=a+da+dx*(1 if row<0 else -1)*.66
                    radial=r-.005*(abs(row)==1)
                    verts.append((x,radial*cos(angle),radial*sin(angle)))
            faces.extend(tuple(k+v for v in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    mesh('Three staggered rows of work tread',verts,faces,tread,.001)
for y,axle in ((-.902,'F'),(.858,'R')):
    for side in (-1,1):
        group=marker('Wheel_'+axle+('L' if side>0 else 'R'),(side*.594,y,.249))
        disk('Rounded pneumatic casing',0,0,0,[(-.070,.143),(-.091,.16),(-.1,.188),(-.094,.215),(-.075,.237),(-.043,.243),(.043,.243),(.075,.237),(.094,.215),(.1,.188),(.091,.16),(.07,.143),(-.07,.143)],rubber)
        tread_blocks()
        for rad in (.166,.191):rounded_ring('Moulded tyre sidewall',side*.097,0,0,rad,.0018,tread)
        disk('Pressed rim dish',0,0,0,[(side*x,r) for x,r in ((-.06,.142),(.095,.144),(.102,.151),(.105,.15),(.097,.134),(.076,.127),(.055,.11),(.055,.096),(.08,.063),(.077,.025))],steel)
        for j in range(9):
            a=j*tau/9
            rod('Dark pressed rim recess',(side*.055,.104*cos(a),.104*sin(a)),(side*.058,.104*cos(a),.104*sin(a)),.012,dark,16)
        disk('Bearing dust cap',0,0,0,[(side*.076,.044),(side*.094,.037),(side*.099,.028)],gunmetal)
        for j in range(4):
            a=j*tau/4+.3
            bolt('Wheel nut',(side*.078,.055*cos(a),.055*sin(a)),(side,0,0),.012,boltmetal)
group=root
# Chassis ladder, sprung axles, steering rods and the shaft under the driver's platform.
for x in (-.355,.355):
    beam('Salvaged chassis longitudinal',(x,-1.145,.275),(x,1.14,.315),.072,.088,rust)
for y in (-1.105,-.75,-.34,.16,.64,1.12):
    box('Chassis crossmember',(0,y,.294),(.807,.052,.067),rust,.005)
for y in (-.902,.858):
    rod('Axle beam',(-.594,y,.249),(.594,y,.249),.036,gunmetal)
    for x in (-.346,.346):
        for j in range(3):
            ln=.46-.073*j
            path=[(x,y+ln*(k/10-.5),.245-.007*j+.088*(k/10-.5)**2*4) for k in range(11)]
            for a,b in zip(path,path[1:]):beam('Layered leaf spring',a,b,.046,.008,gunmetal)
        for dy in (-.223,.223):
            box('Spring shackle',(x,y+dy,.314),(.061,.037,.084),rust,.006)
beam('Drive shaft',(0,-.62,.307),(0,.85,.249),.064,.064,gunmetal)
box('Rear differential',(0,.85,.252),(.205,.161,.137),gunmetal,.045)
rod('Steering tie rod',(-.50,-.83,.242),(.50,-.83,.242),.011,steel)
box('Scrap channel bumper',(0,-1.146,.287),(1.02,.069,.11),primer,.006)
for x in (-.43,-.35,.35,.43):bolt('Bumper bolt',(x,-1.182,.301),(0,-1,0),.014,steel)
# Sills and access. The sill narrows around the footwell, like the reference.
box('Treadplate footwell',(0,-.33,.354),(.93,.70,.036),gunmetal,.009)
for side in (-1,1):
    outline=[(-1.135,.265),(-1.125,.43),(-.954,.552),(-.79,.545),(-.685,.382),(-.38,.365),(-.26,.437),(-.04,.448),(.090,.605),(.22,.605),(.21,.313),(-.10,.266)]
    slab('Spliced side sill',[(side*.468,y,z) for y,z in outline],(side*.024,0,0),primer,.006)
    for y in (-1.08,-.89,-.67,-.40,-.15,.07):
        bolt('Side sill structural bolt',(side*.492,y,.322 if y>-.72 else .392),(side,0,0),.009,steel)
    for y in (-.55,-.11):
        box('Outside sill fishplate',(side*.498,y,.336),(.013,.155,.061),steel,.008)
        for dy in (-.052,.052):bolt('Fishplate hex',(side*.505,y+dy,.337),(side,0,0),.009,boltmetal)
for x in range(-7,8):
    for j in range(6):
        xx=x*.050; yy=-.618+j*.049
        line('Raised floor diamond',[(xx-.010,yy-.008,.374),(xx+.010,yy+.008,.374)],.0018,steel)
# The two cropped donor mudguards were folded over a tyre and fastened to the inside sill.
for side in (-1,1):
    profile=[(-1.112,.407),(-1.01,.528),(-.948,.557),(-.824,.55),(-.751,.518),(-.699,.453)]
    for (y,z),(yy,zz) in zip(profile,profile[1:]):
        pts=[(side*.459,y,z),(side*.687,y,z-.016),(side*.687,yy,zz-.016),(side*.459,yy,zz)]
        slab('Folded front wheelguard skin',pts,(0,0,-.009),primer,.0025)
        slab('Wheelguard folded outer flange',[pts[1],pts[2],(side*.686,yy,zz-.04),(side*.686,y,z-.04)],(-side*.004,0,0),rust,.001)
    for y in (-.95,-.845):
        bolt('Wheelguard crown fixing',(side*.50,y,.551),(0,0,1),.008,steel)
# Recovered motor and cooling pack. The mesh screen sits above the motor like a bent bonnet.
for x in (-.18,.18):
    box('Engine mount rubber',(x,-.885,.37),(.083,.173,.102),hose)
box('Engine sump',(0,-.869,.431),(.285,.281,.126),gunmetal,.023)
box('Cast engine block',(0,-.865,.535),(.303,.28,.155),gunmetal,.029)
for z in (.545,.564,.584,.605,.624):
    box('Cylinder cooling fin',(0,-.858,z),(.319,.295,.007),gunmetal,.003)
box('Valve cover',(0,-.856,.654),(.301,.273,.078),steel,.028)
for x in (-.134,.134):
    for y in (-.966,-.752):bolt('Head stud',(x,y,.686),(0,0,1),.009,boltmetal)
for j in range(23):
    a=tau*j/23
    rod('Pleated filter rib',(.008+.077*cos(a),-.855+.077*sin(a),.714),(.008+.077*cos(a),-.855+.077*sin(a),.766),.005,bronze,8)
rod('Air cleaner base',(0,-.856,.684),(0,-.856,.717),.086,gunmetal,40)
rod('Air filter lid',(0,-.856,.764),(0,-.856,.775),.085,steel,48)
for x in (-.168,-.087,.003,.09):
    line('Exhaust branch',[(x,-.765,.584),(x,-.724,.574),(x+.023,-.71,.513),(.147,-.724,.468)],.013,rust)
line('Exhaust downpipe',[(.147,-.724,.468),(.22,-.712,.425),(.238,-.64,.31),(.254,.018,.24)],.02,rust)
rod('Short muffler',(.254,.013,.24),(.254,.33,.24),.046,gunmetal)
line('Exhaust tail',[(.254,.33,.24),(.257,.43,.24),(.41,.48,.215)],.019,rust)
for x in (-.175,.175):
    rod('Radiator box stay',(x,-1.08,.356),(x,-1.08,.67),.010,steel)
box('Radiator core',(0,-1.079,.517),(.35,.052,.257),dark,.005)
for i in range(38):
    x=(i-18.5)*.0085
    line('Radiator upright fin',[(x,-1.11,.402),(x,-1.11,.639)],.0013,bronze)
for i in range(24):
    z=.404+i*.010
    line('Radiator cross fin',[(-.163,-1.11,z),(.163,-1.11,z)],.0013,gunmetal)
for z in (.383,.655):box('Radiator header',(0,-1.08,z),(.371,.07,.037),steel,.008)
rod('Radiator filler cap',(.108,-1.08,.670),(.108,-1.08,.685),.027,bronze)
line('Coolant return',[(.14,-1.052,.647),(.19,-1.02,.664),(.19,-.97,.655),(.15,-.94,.626)],.014,hose)
for side in (-1,1):
    beam('Bent mesh guard rail',(side*.29,-1.04,.385),(side*.29,-.78,.839),.024,.032,rust)
    beam('Guard rear stay',(side*.29,-.585,.77),(side*.29,-.635,.372),.023,.028,rust)
    line('Bent bonnet frame',[(side*.29,-.81,.838),(side*.29,-.74,.847),(side*.29,-.585,.77)],.013,rust)
for y,z in ((-.81,.838),(-.585,.77)):
    rod('Guard cross rail',(-.29,y,z),(.29,y,z),.014,rust)
def screen_z(y):
    return .838+.009*(y+.81)/.07 if y<-.74 else .847-.077*(y+.74)/.155
for direction in (-1,1):
    for j in range(-26,27):
        x0=j*.032
        start=max(0,-.29-x0 if direction==1 else x0-.29)
        end=min(.225,.29-x0 if direction==1 else x0+.29)
        if end<=start:continue
        pts=[(x0+direction*t,-.81+t,screen_z(-.81+t)) for t in sorted({start,max(start,min(.07,end)),end})]
        line('Diamond guard mesh',pts,.0025,rust)
# Cast accessory shapes and connected ignition leads on the visible side of the recovered engine.
rod('Oil filter canister',(.157,-.791,.509),(.209,-.791,.516),.036,steel,32)
rod('Alternator cylindrical housing',(.143,-.918,.516),(.216,-.918,.516),.049,gunmetal,32)
for j in range(10):
    a=j*tau/10
    rod('Alternator fin',(.149,-.918+.047*cos(a),.516+.047*sin(a)),(.212,-.918+.047*cos(a),.516+.047*sin(a)),.004,steel)
for y,z,r in ((-.918,.516,.029),(-.862,.443,.041)):
    rod('Accessory pulley',(.211,y,z),(.224,y,z),r,gunmetal,32)
line('Accessory belt',[(.221,-.943,.534),(.221,-.930,.547),(.221,-.906,.543),(.221,-.828,.465),(.221,-.824,.429),(.221,-.850,.405),(.221,-.877,.405),(.221,-.893,.419),(.221,-.944,.496)],.006,hose,True)
for j in range(3):
    yy=-.949+j*.071
    rod('Plug terminal',(.145,yy,.61),(.178,yy,.633),.009,bronze)
    line('Ignition lead',[(.174,yy,.631),(.194,yy,.645),(.212,yy+.019,.635),(.216,-.726+.008*j,.548),(.188,-.703,.53)],.0048,hose)
# The single lamp has a lipped shell, moulded lens and a fork attached to the chassis.
x=-.42
beam('Lamp stanchion',(x,-1.05,.36),(x,-1.02,.721),.028,.028,rust)
rod('Lamp reflector bowl',(x,-.998,.742),(x,-1.079,.742),.074,rust,48)
rod('Headlamp rolled bezel',(x,-1.067,.742),(x,-1.085,.742),.081,steel,48)
rod('Ribbed amber glass',(x,-1.085,.742),(x,-1.092,.742),.07,lens,48)
for i in range(-3,4):
    u=i*.016;h=(.065**2-u**2)**.5
    line('Lens flute',[(x+u,-1.093,.742-h),(x+u,-1.093,.742+h)],.0013,lens)
line('Lamp cable',[(x,-1.00,.732),(x+.025,-.994,.48),(-.28,-.91,.406),(-.22,-.66,.41)],.005,hose)
# A pair of donor slide rails carry the upholstered seat.
for x in (-.154,.154):
    box('Seat riser',(x,-.18,.411),(.043,.35,.088),rust,.006)
    box('Seat slider',(x,-.18,.465),(.055,.386,.021),steel,.004)
def rounded_rect(hw,hd,rad):
    pts=[]
    for x,y,angle in ((hw-rad,hd-rad,0),(-hw+rad,hd-rad,pi/2),(-hw+rad,-hd+rad,pi),(hw-rad,-hd+rad,3*pi/2)):
        for i in range(8):
            a=angle+pi*i/14
            pts.append((x+rad*cos(a),y+rad*sin(a)))
    return pts
def upholstery(name,transform,rings):
    rings3=[[transform(x,y,h) for x,y in rounded_rect(w,d,.054)] for h,w,d in rings]
    ob=loft(name,rings3,seatmat)
    for poly in list(ob.data.polygons)[2:]:poly.use_smooth=True
    line('Stitched perimeter welt',rings3[-2],.0032,seam,True)
def cushion(x,y,h):return (x,y-.204,.47+h-.055*y)
def backrest(x,v,h):return (x,.006+v*.25-h,.795+v)
upholstery('Compressed driver cushion',cushion,[(0,.219,.184),(.014,.245,.203),(.06,.252,.215),(.09,.239,.206),(.107,.198,.173)])
upholstery('Inclined donor seat back',backrest,[(-.056,.204,.221),(-.030,.235,.251),(.037,.240,.252),(.065,.228,.244),(.080,.195,.220)])
for x in (-.149,.149):
    line('Seat stitched bolster',[cushion(x,-.162+.324*i/10,.108) for i in range(11)],.002,seam)
    line('Backrest stitched bolster',[backrest(x,-.211+.422*i/10,.081) for i in range(11)],.0025,seam)
for transform in (backrest,cushion):
    h=.081 if transform==backrest else .108
    for i in range(43):
        x=rng.uniform(-.18,.18);y=rng.uniform(-.147,.147)
        ln=rng.uniform(.008,.039)
        line('Fine cracked vinyl',[transform(x,y,h+.001),transform(x+ln*.41,y+.003,h+.001),transform(x+ln,y-.002,h+.001)],.0008,seam)
slab('Split exposing seat backing',[backrest(x,z,.078) for x,z in ((.179,-.171),(.194,-.150),(.191,-.107),(.181,-.076),(.178,-.093),(.185,-.128))],(0,-.004,0),foam,.001)
for x in (-.25,.25):
    rod('Backrest recliner pivot',(x-.012,-.035,.545),(x+.012,-.035,.545),.029,steel)
# Wheel plane normal points up and aft, toward the driver's hands.
bottom=V((0,-.759,.510));hub=V((0,-.483,.865));axis=(hub-bottom).normalized()
rod('Steering shaft',bottom,hub,.017,steel)
rod('Steering column jacket',bottom+axis*.036,hub-axis*.071,.030,gunmetal)
beam('Column support',(.17,-.61,.362),(.02,-.568,.715),.029,.029,rust)
right=V((1,0,0));across=axis.cross(right)
circle=[hub+right*(.154*cos(i*tau/72))+across*(.154*sin(i*tau/72)) for i in range(72)]
line('Three-spoke steering wheel',circle,.0115,hose,True)
for j in range(3):
    a=j*tau/3+.22
    spoke=right*cos(a)+across*sin(a)
    beam('Pressed steering spoke',hub-axis*.026+spoke*.018,hub+spoke*.148,.012,.008,steel)
rod('Steering boss',hub-axis*.042,hub+axis*.006,.028,gunmetal,28)
for x in (.060,.151):
    beam('Pedal arm',(x,-.617,.388),(x,-.535,.414),.013,.019,gunmetal)
    box('Fluted pedal pad',(x,-.524,.422),(.057,.061,.014),hose,.006,(.28,0,0))
    for j in (-1,0,1):
        box('Pedal grip rib',(x+j*.014,-.524,.431),(.005,.050,.006),gunmetal,.001,(.28,0,0))
line('Gear selector',[(.262,-.28,.378),(.274,-.281,.492),(.265,-.313,.542)],.009,steel)
rod('Bakelite lever knob',(.265,-.313,.538),(.265,-.317,.564),.018,hose)
# The heavy chest sits on its own bearers, with clearance above both rear tyres.
for y in (.186,.615,1.11):
    box('Trunk cross bearer',(0,y,.57),(1.16,.051,.054),rust,.004)
for side in (-1,1):
    x=side*.515
    beam('Trunk sill beam',(x,.106,.605),(x,1.173,.605),.046,.054,rust)
    for y in (.23,.98):
        beam('Splayed trunk support',(side*.356,y-.093,.313),(x,y,.56),.049,.049,rust)
    beam('Diagonal rear-body stay',(side*.357,.55,.314),(x,1.105,.558),.049,.041,rust)
    beam('Diagonal front-body stay',(side*.357,.55,.314),(x,.17,.558),.049,.041,rust)
for j in range(10):
    x=(j-4.5)*.115
    box('Exposed cargo floorboard',(x,.648,.628),(.112,1.068,.032),grain[j%4],.003)
    for y in (.196,1.103):rod('Floorboard carriage head',(x,y,.643),(x,y,.646),.006,gunmetal,10)
for i in range(140):
    x=rng.uniform(-.56,.56);y=rng.uniform(.17,1.105);ln=min(rng.uniform(.023,.135),1.15-y)
    mesh('Plank abrasion',[(x,y,.645),(x+.0018,y+ln*.43,.6453),(x+.0007,y+ln,.645)],[(0,1,2)],grain[i%4])
# Reclaimed planks line the headboard and the gate. Angle iron binds the exposed ends.
crossgrain=[]
for plank in grain:
    cross=plank.copy()
    cross.name=plank.name+' crosswise'
    for n in cross.node_tree.nodes:
        if n.type=='VECT_MATH':
            n.inputs[1].default_value=(.80,16,19)
    crossgrain.append(cross)
for y in (.106,1.169):
    for j in range(3):
        box('Reclaimed end board',(0,y,.708+j*.143),(1.145,.029,.139),crossgrain[(j+int(y))%4],.0035)
    for x in (-.554,.554):
        box('Rear body corner strap',(x,y,.845),(.041,.045,.468),rust,.004)
        for z in (.67,.848,1.045):
            bolt('Square washer bolt',(x,y+(.025 if y>1 else -.025),z),(0,1 if y>1 else -1,0),.009,steel)
# The headboard cap closes the exposed ends of both upper rails.
box('Seat-side headboard cap',(0,.104,1.089),(1.210,.027,.028),rust,.003)
box('Headboard cap folded face',(0,.094,1.070),(1.146,.006,.046),rust,.002)
for side in (-1,1):
    x=side*.587
    outline=[(.123,.625),(1.189,.625),(1.189,1.078),(.123,1.083)]
    slab('Salvaged green trunk side',[(x,y,z) for y,z in outline],(-side*.018,0,0),green2,.004)
    for y,z in ((.113,.632),(.115,1.089)):
        beam('Perimeter angle on chest',(x,y,z),(x,1.19,z-.01),.039,.028,rust)
    for y in (.118,.682,1.17):
        beam('Spliced upright angle',(x,y,.642),(x,y,1.078),.034,.031,rust)
    # A discarded locker door faces out. Its pressed border, hinges, vents and label cup survive.
    face=side*.611
    outline=[(.148,.65),(.659,.65),(.659,1.055),(.148,1.055)]
    slab('Salvaged vented locker door',[(face,y,z) for y,z in outline],(-side*.019,0,0),green,.007)
    for y in (.158,.632):
        for z in (.681,1.029):bolt('Locker frame screw',(face,y,z),(side,0,0),.0065,steel)
    for z in (.715,.921):
        rod('Locker hinge knuckle',(side*.613,.148,z),(side*.613,.148,z+.072),.009,steel,16)
    for j in range(3):
        z=.742+j*.029
        box('Louvre opening',(face+side*.003,.437,z),(.005,.170,.014),dark,.004)
        slab('Pressed louvre hood',[(face,.346,z+.012),(face,.531,z+.012),(face+side*.012,.520,z-.001),(face+side*.012,.353,z-.001)],(0,0,.0035),green,.002)
    for y in (.384,.497):box('Label cup upright',(face+side*.004,y,.975),(.010,.007,.045),steel,.002)
    for z in (.953,.998):box('Label cup lip',(face+side*.004,.44,z),(.010,.12,.007),steel,.002)
    for y in (.765,1.082):
        box('Over-centre latch plate',(side*.605,y,.874),(.018,.043,.114),rust,.004)
        rod('Latch pivot',(side*.605,y-.029,.897),(side*.605,y+.029,.897),.009,steel)
        line('Bent latch handle',[(side*.620,y-.016,.902),(side*.630,y-.013,.84),(side*.630,y+.014,.84),(side*.62,y+.016,.902)],.0048,steel)
    # Fused raised beads at high-load joints, in short overlapping passes.
    for y in (.119,.684,1.17):
        path=[(side*.607,y+.003*sin(i*2.2),.651+i*.009) for i in range(46)]
        line('Hand weld ripple',path,.0034,steel)
    # A rolled edge catches the light along the repurposed locker panel.
    line('Worn door return',[(side*.612,.153,1.054),(side*.612,.648,1.054),(side*.613,.656,1.046)],.002,steel)
    for j in range(42):
        yy=rng.uniform(.17,1.14);zz=rng.choice((.666,.714,.925,1.028))+rng.uniform(-.015,.012)
        xx=side*(.612 if yy<.632 else .589)
        ln=rng.uniform(.008,.053)
        mesh('Scraped enamel keyline',[(xx,yy,zz),(xx,yy+ln*.37,zz+.002),(xx,yy+ln,zz+.003)],[(0,1,2)],steel)
    # Feathered flakes follow free edges and hinges, with worn steel at the centre.
    vs=[];fs=[]
    for j in range(390):
        yy=rng.uniform(.14,1.145)
        zz=(1.055-rng.random()**2*.10 if j%3==0 else .661+rng.random()**2*.095 if j%3==1 else rng.uniform(.67,1.044))
        xx=side*(.6117 if .155<yy<.648 else .5885)
        sz=rng.uniform(.0015,.009)
        k=len(vs)
        for a,b in ((-1,-.3),(-.4,-.65),(.6,-.25),(1,.25),(-.15,.44)):
            vs.append((xx,yy+a*sz,zz+b*sz))
        fs.append(tuple(range(k,k+5)))
    mesh('Flaked edges and abraded enamel',vs,fs,rust)
# Outside of hinged rear gate carries a recycled tin skin. Bolts and latch receivers attach to the corner frame.
box('Rear gate green tin skin',(0,1.191,.849),(1.105,.013,.396),green2,.006)
for x in (-.42,.42):
    box('Tailgate hinge leaf',(x,1.192,.66),(.128,.014,.085),rust,.005)
    rod('Rear gate hinge knuckle',(x-.078,1.199,.631),(x+.078,1.199,.631),.012,steel)
    for dx in (-.043,.043):bolt('Hinge leaf bolt',(x+dx,1.201,.675),(0,1,0),.008,boltmetal)
for x in (-.535,.535):
    box('Tailgate latch keeper',(x,1.202,.979),(.049,.02,.112),steel,.005)
    line('Tailgate hooked toggle',[(x,1.212,.996),(x,1.221,.946),(x+.014,1.221,.94)],.006,gunmetal)
marker('Cargo_Trunk',(0,.654,.646))
marker('Driver_Seat',(0,-.200,.583))
bpy.context.view_layer.update()
wheels=[o for o in root.children if o.name.startswith('Wheel_')]
assert len(wheels)==4
verts=[o.matrix_world@Vector(corner) for o in coll.objects if o.type in ('MESH','CURVE') for corner in o.bound_box]
lo=[min(p[k] for p in verts) for k in range(3)]
hi=[max(p[k] for p in verts) for k in range(3)]
print('Ground and XYZ dimensions:',lo[2],[round(b-a,3) for a,b in zip(lo,hi)],flush=True)
assert abs(lo[2])<.002 and hi[0]-lo[0]<1.405 and hi[1]-lo[1]<2.435
# Neutral studio separated from exportable geometry.
stage=bpy.data.collections.new('Review studio')
scene.collection.children.link(stage)
coll=stage;group=None
ground=mat('Warm grey studio floor',(.221,.199,.18),0,.88)
box('Studio floor',(0,0,-.033),(200,200,.063),ground,.001)
def area(name,pos,power,size,tint):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=tint
    ob=bpy.data.objects.new(name,d);stage.objects.link(ob);ob.location=pos
    ob.rotation_euler=(Vector((0,0,.52))-ob.location).to_track_quat('-Z','Y').to_euler()
area('Soft window',(2.1,-3.0,4.3),270,4,(1,.93,.84))
area('Sky fill',(-3.4,-.6,2.7),160,3.6,(.84,.90,1))
area('High rim',(.5,2.7,3.6),205,3.0,(1,.92,.82))
world=bpy.data.worlds.new('Workshop daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.62,.67,.71,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.43
camdata=bpy.data.cameras.new('Review lens');cam=bpy.data.objects.new('Cart review camera',camdata);stage.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=True
scene.render.resolution_x=1632;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
def view(offset):
    centre=V((0,0,.55));cam.location=centre+V(offset);cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
    camdata.type='ORTHO';bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted();points=[inv@p for p in verts]
    left,right=min(p.x for p in points),max(p.x for p in points)
    low,high=min(p.y for p in points),max(p.y for p in points)
    camdata.ortho_scale=max((right-left)/.935,(high-low)*scene.render.resolution_x/scene.render.resolution_y/.91)
    cam.location+=cam.rotation_euler.to_matrix()@V(((left+right)/2,(low+high)/2,0))
    bpy.context.view_layer.update()
view((4.25,-2.04,1.90))
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//../renders/motorised-cart-g1-v2.png'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/motorised-cart-g1-v2.blend'),compress=True)
bpy.ops.render.render(write_still=True)
view((3.4,3.22,2.70))
scene.render.filepath=str(base/'renders/motorised-cart-g1-v2-rear.png')
bpy.ops.render.render(write_still=True)

target=V((.49,.15,.833))
cam.location=target+V((2.7,-2.35,1.65))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
camdata.ortho_scale=1.04
scene.render.resolution_x=1080
scene.render.resolution_y=880
scene.render.filepath=str(base/'renders/motorised-cart-g1-v2-seat-corner.png')
bpy.ops.render.render(write_still=True)
