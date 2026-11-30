"""Build the 15 m rehabilitation yard, using the project's hand-built mine kit."""
import ast
import math
import random
from pathlib import Path
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
rng=random.Random(1948)
V=Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.name='01 | Working yard'
def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())
reuse(repo/'.asset-image/pickups/build_pickup.py','setup finish mesh box rod line loft slab empty')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light masonry')
reuse(mine/'shaft-depth-works-g1/build.py','shaft_y ring wheel corrugated label')
reuse(mine/'block-handling-g1/build.py','pin')
reuse(mine/'mine-support-g1/build.py','rubble')
reuse(mine/'shaft-development-g1/build.py','rail')
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
group=None
asset=collection('Rehabilitation Yard G1 | recovery works',scene)
asset.asset_mark();asset.asset_data.description='Clearance winch and access shaft with independent ladder and stocked repair shed.'
asset['plot_width_m']=15.;asset['plot_depth_m']=15.
def section(name):
    global coll
    coll=collection(name);asset.children.link(coll)
wood={}
for axis in range(3):
    stretch=[9,9,9];stretch[axis]=.48
    for shade,k in enumerate((.73,.96,1.18)):
        wood[axis,shade]=textured('Hewn larch %s / %d'%('XYZ'[axis],shade),[(p,tuple(k*v for v in c)) for p,c in
            [(.22,(.062,.041,.022)),(.38,(.125,.078,.039)),(.50,(.23,.15,.078)),(.60,(.141,.099,.062)),(.75,(.335,.26,.165))]],stretch,3.3,dist=.021,distort=.75)
def timber(name,p,d):
    return box(name,p,d,wood[max(range(3),key=lambda i:d[i]),rng.randrange(3)],.009)
def brace(name,a,b,w,d):
    return girder(name,a,b,w,d,wood[2,1])
steel=surface('Blackened iron',[(.026,.031,.030),(.061,.069,.063),(.17,.119,.077)],5,.66,.46)
reuse(mine/'mine-control-g2/build.py','girder')
iron=steel
bright=surface('Worn iron at bearings',[(.117,.114,.090),(.27,.268,.223),(.38,.344,.258)],8,.72,.39)
rope=textured('Tarred manila hauling line',[(.18,(.081,.050,.020)),(.39,(.17,.104,.041)),(.57,(.32,.206,.097)),(.75,(.137,.083,.031))],(7,9,7),12,dist=.006)
oxide=surface('Iron oxide on drum flanges',[(.07,.043,.030),(.18,.088,.045),(.27,.149,.076)],5,.48)
stone=[surface('Quarry slagstone '+str(i),[(.12*k,.125*k,.113*k),(.25*k,.24*k,.201*k),(.39*k,.363*k,.29*k)],7) for i,k in enumerate((.65,.83,1,1.2))]
brick=[surface('Fired red backing brick '+str(i),[(.132*k,.045*k,.024*k),(.32*k,.122*k,.062*k),(.455*k,.208*k,.113*k)],7) for i,k in enumerate((.8,1,1.21))]
cement=surface('Rough concrete',[(.14,.135,.11),(.30,.283,.236),(.408,.392,.33)],10)
mortar=surface('Mortar bed',[(.11,.10,.083),(.20,.18,.147)])
earth=surface('Compacted earth',[(.066,.052,.035),(.133,.105,.069),(.209,.170,.119)],8)
bedrock=surface('Dark exposed rock',[(.059,.061,.053),(.126,.124,.106),(.245,.231,.186)],5,axes=(1,1,2.5))
zinc=[textured('Oxidised roof sheet '+str(i),[(.19,(.066,.063,.052)),(.34,(.21,.115,.057)),(.45+i*.025,(.29,.135,.065)),(.49+i*.025,(.145,.167,.164)),(.71,(.341,.354,.32))],(1.4,3,.9),4.1,.64,.38,dist=.006) for i in range(3)]
enamel=material('Old ochre enamel',(.47,.283,.076))
letters=material('Warm chalk',(.82,.744,.513))
def pad(name,xa,xb,ya,yb,bot,top,mat,bevel=.005):
    return box(name,((xa+xb)/2,(ya+yb)/2,(bot+top)/2),(xb-xa,yb-ya,top-bot),mat,bevel)
def boundary_ring(name,outer,inner,bot,top,mat):
    a,b,c,d=outer;e,f,g,h=inner
    for xa,xb,ya,yb in [(a,b,c,g),(a,b,h,d),(a,e,g,h),(f,b,g,h)]:
        pad(name,xa,xb,ya,yb,bot,top,mat)
hole=(1.55,5.30,-3.40,.85)
section('01 | Earth bench and reinforced shaft collar')
boundary_ring('Excavated 15 m square bench',(-7.5,7.5,-7.5,7.5),hole,-.36,0,earth)
boundary_ring('Cast shaft ring',(1.18,5.67,-3.77,1.22),hole,-.30,.20,cement)
# The opening and its lined recess continue below the yard; the back bay remains free for the ladder.
for fixed,a,b,axis in [(1.43,-3.4,.85,'Y'),(5.42,-3.4,.85,'Y'),(-3.52,1.42,5.43,'X'),(.97,1.42,5.43,'X')]:
    if axis=='X' and fixed>0:
        for left,right in ((a,3.27),(4.98,b)):
            masonry('Crosscut jamb wall',axis,fixed,left,right,-3.85,-.26,.25,stone,.54,.285)
        masonry('Crosscut overhead wall',axis,fixed,3.27,4.98,-1.56,-.26,.25,stone,.54,.285)
    else:
        masonry('Stone shaft lining',axis,fixed,a,b,-3.85,-.26,.25,stone,.54,.285)
for x in (3.17,5.08):
    pad('Crosscut flank',x-.105,x+.105,1.07,3.18,-3.88,-1.52,bedrock)
pad('Crosscut sole',3.06,5.19,.84,3.24,-3.97,-3.86,bedrock)
pad('Crosscut crown',3.06,5.19,.86,3.24,-1.57,-1.38,bedrock)
pad('Receding face',3.06,5.19,3.2,3.32,-3.86,-1.54,bedrock)
for y in (.94,2.63):
    for x in (3.33,4.91):timber('Crosscut jamb',(x,y,-2.78),(.14,.16,2.16))
    timber('Crosscut header',(4.12,y,-1.64),(1.72,.19,.13))
for j in range(6):
    timber('Crosscut walkboard',(3.47+j*.252,1.72,-3.832),(.24,2.63,.056))
pad('Lower working floor',1.45,5.40,-3.5,.95,-3.98,-3.86,bedrock)
for k in range(53):
    x=rng.uniform(1.63,5.2);y=rng.uniform(-3.31,.74)
    if x>3.26 and y>-.48:continue
    r=rng.uniform(.086,.32);rubble('Fallen rock',(x,y,-3.84+.07*r),(r*1.5,r,r*.87),rng.choice(stone))
# Setts along the crew approach; the shaft ring remains the walking surface at the collar.
for row in range(4):
    for j in range(14):
        x=-6.4+j*.97+(row%2)*.23;y=-5.95+row*.42
        pad('Worn paving sett',x-.466,x+.466,y-.197,y+.197,-.03,rng.uniform(.012,.036),rng.choice(stone),.014)

section('02 | Winch bed, masonry anchor and crank landing')
pad('Winch bed',-6.15,-2.20,-3.72,-.13,0,.32,cement,.045)
for y in (-3.30,-.57):
    timber('Machine bed sleeper',(-4.17,y,.40),(3.60,.26,.16))
    for x in (-5.76,-2.58):
        box('Bolted anchor shoe',(x,y,.493),(.24,.30,.028),steel)
        pin('Bed anchor',(x,y,.509),(0,0,1),.036)
masonry('Anchor buttress','Y',-6.17,-3.57,-.22,.03,2.25,.44,brick,.32,.144)
pad('Buttress weathering cap',-6.46,-5.88,-3.64,-.15,2.25,2.37,cement,.027)
for y in (-3.12,-.72):
    for j in range(7):
        length=.88-j*.103
        pad('Stepped brick pilaster',-6.39-length,-6.38,y-.21,y+.21,.04+j*.243,.28+j*.243,brick[j%3],.012)
    rod('Winch bed anchor stay',(-6.05,y,1.79),(-5.05,y,.54),.051,steel)
    box('Anchor wall plate',(-5.942,y,1.79),(.027,.36,.42),steel)
    for dz in (-.14,.14):pin('Stay anchor',(-5.92,y,1.79+dz),(1,0,0),.031)
pad('Crank operator landing',-5.99,-3.50,-4.65,-3.66,0,.30,cement,.021)
pad('Landing step',-5.80,-3.70,-4.95,-4.65,0,.15,cement,.018)

section('03 | Geared hand winch and line drum')
wx,wy,wz=-4.13,-1.90,1.70
radius=.76
for y in (wy-1.02,wy+1.02):
    box('Cast bed rail',(wx-.22,y,.558),(2.9,.24,.15),steel)
    for s in (-1,1):
        girder('Cast A standard',(wx+s*.88,y,.60),(wx+s*.08,y,wz+.010),.16,.175,steel)
        pin('Standard anchor',(wx+s*.91,y,.64),(0,0,1),.032)
    box('Split drum bearing',(wx,y,wz),(.43,.25,.28),oxide,.048)
    box('Bearing cap',(wx,y,wz+.143),(.43,.27,.045),bright)
    for x in (wx-.145,wx+.145):pin('Cap nut',(x,y,wz+.169),(0,0,1),.026)
shaft_y('Winding drum',wx,wy,wz,radius-.067,1.68,steel,72)
shaft_y('Through shaft',wx,wy,wz,.115,2.96,bright)
for y in (wy-.866,wy+.866):
    shaft_y('Raised drum cheek',wx,y,wz,.887,.071,oxide,64)
    ring('Bright flange lip',wx,y,wz,.90,.864,.081,bright)
    for j in range(10):
        a=j*math.tau/10;pin('Cheek bolt',(wx+.77*math.cos(a),y+(.042 if y>wy else -.042),wz+.77*math.sin(a)),(0,1 if y>wy else -1,0),.025)
# The loaded outer wrap, ending at bottom dead centre in the guide plane.
guide_y=wy-.20
turns=23
start_y=guide_y+turns*.044
lower=[]
for i in range(36*48+1):
    f=i/(36*48);a=math.tau*36*f;r=radius-.044
    lower.append((wx+r*math.sin(a),start_y-(1-f)*1.584,wz-r*math.cos(a)))
line('Lower layer of hauling line',lower,.0205,rope)
cross=[]
for i in range(49):
    f=i/48;a=math.tau*f;r=radius-.044*(1-f)
    cross.append((wx+r*math.sin(a),start_y+.022*math.sin(math.pi*f),wz-r*math.cos(a)))
line('Flange crossover wrap',cross,.023,rope)
wrap=[]
for i in range(turns*48+1):
    f=i/(turns*48); a=math.tau*turns*f
    wrap.append((wx+radius*math.sin(a),start_y+(guide_y-start_y)*f,wz-radius*math.cos(a)))
line('Working wraps on barrel',wrap,.0205,rope)
wheel('Bull gear',wx,wy-1.235,wz,.924,.11,steel,48)
px=wx-1.22;pz=wz-.207
wheel('Pinion',px,wy-1.235,pz,.257,.125,bright,13)
shaft_y('Crank spindle',px,wy-1.245,pz,.083,1.26,bright)
for y in (wy-.81,wy-1.50):
    for side in (-1,1):
        girder('Pinion pedestal',(px+side*.36,y,.43),(px+side*.04,y,pz),.129,.13,steel)
    box('Pinion bearing',(px,y,pz),(.25,.18,.18),oxide)
wheel('Operator flywheel',px,wy-1.73,pz,.53,.073,oxide)
grip=(px+.37,wy-1.76,pz-.26)
girder('Crank throw',(px,wy-1.79,pz),grip,.088,.085,bright)
shaft_y('Ash crank handle',grip[0],wy-1.925,grip[2],.052,.29,wood[1,2])
# Separate brake face at the opposite cheek with lever at the operator side via cross-shaft.
shaft_y('Brake drum',wx,wy+1.31,wz,.48,.21,steel)
arc=[(wx+.506*math.cos(a),wy+1.31,wz+.506*math.sin(a)) for a in [math.radians(20+i*3) for i in range(97)]]
line('Band brake',arc,.034,oxide)
sx=wx+.72
shaft_y('Brake linkage cross shaft',sx,wy,.78,.048,3.02,bright)
for y in (wy-1.35,wy+1.30):
    box('Brake pivot support',(sx,y,.625),(.18,.14,.34),steel)
girder('Brake lever',(sx,wy-1.49,.78),(sx+.32,wy-1.49,1.61),.072,.061,steel)
shaft_y('Brake grip',sx+.32,wy-1.49,1.61,.048,.20,wood[1,1])
for pt in (arc[0],arc[-1]):
    girder('Band linkage',pt,(sx,wy+1.31,.78),.044,.052,steel)

section('04 | Anchored lead sheave and recovery headframe')
gx,gz=-.89,wz-radius+.32
hx,hz=3.22,4.75
gr,hr=.32,.57
pad('Lead block footing',gx-.73,gx+.73,guide_y-.53,guide_y+.53,0,.28,cement,.023)
def grooved(name,x,z,r,flange,width):
    shaft_y(name+' running groove',x,guide_y,z,r-.023,width,bright,64)
    for side in (-1,1):
        ring(name+' rim',x,guide_y+side*(width/2+.022),z,r+flange,r-.068,.044,oxide)
    shaft_y(name+' bearing pin',x,guide_y,z,.084,width+.70,bright)
grooved('Lead sheave',gx,gz,gr,.072,.099)
for side in (-1,1):
    y=guide_y+side*.27
    profile=[(gx-.54,.30),(gx+.54,.30),(gx+.19,gz+.10),(gx+.10,gz+.17),(gx-.12,gz+.17)]
    slab('Bolted guide cheek',[(x,y-.035,z) for x,z in profile],(0,.07,0),steel)
    box('Guide sole',(gx,y,.325),(1.18,.26,.065),steel)
    for sign in (-1,1):pin('Guide holding bolt',(gx+sign*.47,y,.36),(0,0,1),.032)
for y in (guide_y-.72,guide_y+.72):
    for sign in (-1,1):
        bottom=(hx+sign*2.35,y,.49); top=(hx+sign*.21,y,hz-.16)
        pad('Trestle foundation',bottom[0]-.265,bottom[0]+.265,y-.29,y+.29,0,.48,cement,.018)
        brace('Battered headframe leg',bottom,top,.264,.27)
        box('Post shoe',(bottom[0],y,.54),(.325,.32,.13),oxide,.009)
        for z in (.61,4.12):
            f=(z-bottom[2])/(top[2]-bottom[2])
            pin('Leg tie bolt',(bottom[0]+f*(top[0]-bottom[0]),y-.142,z),(0,-1,0),.035)
    timber('Headstock',(hx,y,hz-.16),(1.20,.36,.32))
    box('Head bearing',(hx,y,hz+.011),(.39,.40,.25),steel,.038)
for sign in (-1,1):
    x=hx+sign*.39
    timber('Longitudinal head tie',(x,guide_y,hz-.16),(.135,1.75,.19))
    brace('Side sway brace',(hx+sign*2.08,guide_y-.72,.98),(hx+sign*.73,guide_y+.72,3.59),.102,.118)
    brace('Side sway brace',(hx+sign*2.08,guide_y+.72,1.01),(hx+sign*.72,guide_y-.72,3.62),.09,.093)
fy=guide_y-.72
box('Headstock identity plate',(hx,fy-.19,hz-.16),(.91,.021,.201),steel,.012)
label('RECOVERY  01',hx,fy-.203,hz-.16,.105,letters)
for off in (-.39,.39):pin('Identity plate rivet',(hx+off,fy-.204,hz-.16),(0,-1,0),.014)
# The rope runs between the trestles. Its fall passes east of the axle.
wheel('Spoked head wheel',hx,guide_y,hz,hr-.04,.11,steel)
for side in (-1,1):ring('Raised head sheave flange',hx,guide_y+side*.067,hz,hr+.070,hr-.104,.039,oxide)
shaft_y('Head sheave axle',hx,guide_y,hz,.108,1.94,bright)
# Closed groove surface at the contact radius minus the rope radius.
ring('Head running groove',hx,guide_y,hz,hr-.023,hr-.052,.090,bright)
dx,dz=hx-gx,hz-gz
angle=math.atan2(dz,dx)+math.asin((hr+gr)/math.hypot(dx,dz))
def point(x,z,r,a):return (x+r*math.cos(a),guide_y,z+r*math.sin(a))
contact=point(gx,gz,gr,-math.pi/2)
ropepts=[wrap[-1],contact]
ropepts.extend(point(gx,gz,gr,-math.pi/2+angle*i/24) for i in range(1,25))
ropepts.extend(point(hx,hz,hr,(math.pi/2+angle)*(1-i/48)) for i in range(49))
hook_x=hx+hr
ropepts.append((hook_x,guide_y,-.45))
line('Live haul line | drum to guide to shaft',ropepts,.023,rope)
# Forge a closed suspension eye and a four-point chain bridle on the rubble basket.
ring('Basket swivel eye',hook_x,guide_y,-.55,.107,.071,.046,bright)
for sx in (-1,1):
    for sy in (-1,1):
        a=Vector((hook_x,guide_y,-.632));b=Vector((hook_x+sx*.49,guide_y+sy*.37,-1.21))
        rod('Basket bridle',a,b,.024,steel,12)
        pin('Bridle lug',b,(0,sy,0),.032)
for sign in (-1,1):
    for j in range(4):
        timber('Recovery basket plank',(hook_x,guide_y+sign*.39,-1.66+j*.127),(1.07,.061,.121))
        timber('Recovery basket end',(hook_x+sign*.51,guide_y,-1.66+j*.127),(.061,.74,.121))
    for sy in (-1,1):box('Basket iron strap',(hook_x+sign*.43,guide_y+sy*.424,-1.45),(.054,.025,.58),steel,.004)
pad('Basket bottom',hook_x-.54,hook_x+.54,guide_y-.43,guide_y+.43,-1.76,-1.68,wood[0,1])
for i in range(17):
    rubble('Debris for recovery',(hook_x+rng.uniform(-.38,.38),guide_y+rng.uniform(-.26,.26),-1.39+rng.uniform(-.02,.10)),(.28,.25,.24),rng.choice(stone))

section('05 | Guarded collar and separate ladder landing')
# The step-through ladder faces toward the north gate; the basket travels in the south bay.
for xa,xb,ya,yb in [(1.02,5.84,1.22,2.29),(1.02,5.84,-4.52,-3.77)]:
    for j in range(24):
        w=(xb-xa)/24
        timber('Staging board',(xa+(j+.5)*w,(ya+yb)/2,.107),(w-.008,yb-ya,.20))
    for x in (xa+.08,xb-.08):
        timber('Deck sill',(x,(ya+yb)/2,.053),(.13,yb-ya+.06,.10))
for a,b in [((1.48,-3.55),(5.46,-3.55)),((1.48,.99),(4.00,.99)),((5.16,.99),(5.46,.99))]:
    rail(a,b,.20)
# Attach each side rail to the outside of its two sloping trestle legs.
# Its bearing position follows the leg at each rail height.
for sign,xrim in ((-1,1.48),(1,5.46)):
    for z in (.70,1.14):
        f=(z-.49)/(hz-.16-.49)
        xleg=hx+sign*(2.35*(1-f)+.21*f)
        for y0,y1 in ((-3.55,guide_y-.72-.141),(guide_y-.72+.141,guide_y+.72-.141),(guide_y+.72+.141,.99)):
            x0=xrim if y0==-3.55 else xleg
            x1=xrim if y1==.99 else xleg
            rod('Side rail between posts',(x0,y0,z),(x1,y1,z),.025,steel,16)
        for y in (guide_y-.72,guide_y+.72):
            for face in (-1,1):
                rod('Rail end shoe',(xleg,y+face*.125,z),(xleg,y+face*.151,z),.062,oxide,16)

lx=4.58;ly=.50
for s in (-1,1):
    x=lx+s*.305
    rod('Continuous ladder stile',(x,ly,-3.84),(x,ly,1.20),.033,bright,18)
    line('Handhold return',[(x,ly,1.18),(x,ly+.04,1.27),(x,ly+.13,1.29),(x,ly+.24,1.24),(x,ly+.26,1.14),(x,ly+.26,.20)],.032,bright)
    for z in (-3.48,-2.25,-1.0,-.18):
        rod('Stand-off to wall',(x,ly,z),(x,.87,z),.023,steel)
for j in range(14):
    z=-3.64+j*.285
    rod('Ladder rung',(lx-.305,ly,z),(lx+.305,ly,z),.02,bright,12)
pad('Step-through threshold',lx-.33,lx+.33,ly+.035,.99,.14,.20,steel)
for z in (.40,1.09):
    box('Access gate rail',(lx,.989,z),(1.05,.049,.065),oxide)
for j in range(8):
    x=lx-.493+j*.14;rod('Gate infill',(x,.989,.40),(x,.989,1.09),.016,steel)
for z in (.43,1.06):
    shaft_y('Gate hinge plate',4.026,.989,z,.055,.085,iron)
box('Gate latch',(5.115,.962,.97),(.14,.04,.09),bright)
box('Access enamel plate',(lx,.948,.786),(.63,.026,.18),enamel)
label('LADDER',lx,.931,.786,.109,steel)
# Visual separation down the shaft leaves the north ladder bay open.
for x in (1.70,5.15):
    timber('Ladder bay upright',(x,-.49,-1.82),(.135,.15,3.89))
for z in (-3.43,-2.20,-.97,.09):
    timber('Ladder bay divider',(3.425,-.49,z),(3.57,.12,.105))

section('06 | Timber and salvage stores')
# An open lean-to, low enough to leave the headframe prominent from the yard.
for x in (-5.97,-3.44,-.88,1.63):
    for y,h in ((3.4,2.76),(5.87,2.29)):
        pad('Stone post foot',x-.19,x+.19,y-.19,y+.19,0,.22,cement,.014)
        timber('Rack post',(x,y,(h+.22)/2),(.18,.18,h-.22))
        box('Rack foot tie',(x,y,.38),(.202,.198,.071),oxide)
    brace('Roof rafter',(x,3.24,2.81),(x,6.09,2.27),.12,.15)
    for h in (.40,1.11,1.80):
        timber('Shelf bearer',(x,4.69,h),(.13,2.44,.14))
        brace('Shelf bracket',(x,3.5,h-.25),(x,3.81,h-.05),.079,.09)
for y in (3.32,4.62,5.98):
    z=2.80-(y-3.24)*.19
    timber('Purlin',(-2.17,y,z),(8.08,.098,.11))
for j in range(12):
    x=-6.22+j*.685
    corrugated('Rusty lapped sheet',lambda f,g,h:(x+.706*f,3.06+3.12*g,2.915-.594*g+h),zinc[j%3])
    for y in (3.35,5.94):
        for dx in (.12,.47):pin('Sheet screw',(x+dx,y,2.92-.19*(y-3.06)),(0,0,1),.011)
for j in range(16):
    x=-5.92+j*.49
    timber('Rough rear boarding',(x,5.97,1.13),(.468,.08,2.16))
for h in (.49,1.20,1.89):
    for k in range(8):
        timber('Shelf slat',(-2.17,3.55+k*.307,h),(7.79,.292,.078))
# Stacked propping stock points toward the aisle, so the squared and round ends are visible.
for bay in (0,1):
    for level,z in enumerate((.56,1.27,1.96)):
        for k in range(8):
            x=-5.75+bay*2.56+k*.282
            length=rng.uniform(1.55,2.12); y=rng.uniform(3.47,3.64)
            if level==2:
                r=rng.uniform(.098,.130)
                rod('Barked pit prop',(x,y,z+r),(x,y+length,z+r),r,wood[2,k%3],12)
                if k%2==0:rod('Second row of pit props',(x+.11,y+.10,z+3*r),(x+.11,y+length,z+3*r),r,wood[2,1],12)
            else:
                timber('Salvaged sleeper',(x,y+length/2,z+.11),(.253,length,.213))
                if k%3!=0:timber('Prepared timber blocking',(x,y+length/2+.08,z+.317),(.237,length-.21,.193))
for h in (.58,1.29,2.00):
    for j in range(4):
        x=-.58+j*.61;y=3.83
        box('Salvage bin base',(x,y,h),(.54,.63,.04),oxide,.004)
        for s in (-1,1):
            girder('Sloped bin cheek',(x+s*.263,y-.30,h+.05),(x+s*.263,y+.28,h+.23),.038,.13,steel)
        box('Bin front lip',(x,y-.296,h+.073),(.55,.032,.13),steel,.004)
        for q in range(5):
            rod('Recovered drift bolt',(x-.16+q*.074,y-.20,h+.105),(x-.15+q*.075,y+.18,h+.14),.018,bright,8)
for x in (-4.70,-2.18,.36):
    box('Rack tally plate',(x,3.296,2.62),(.63,.025,.194),steel)
for x,name in ((-4.70,'PROPS'),(-2.18,'SLEEPERS'),(.36,'FITTINGS')):
    label(name,x,3.277,2.62,.096,letters)

section('07 | Tool bench, repair apron and barrow')
for x in (2.57,5.96):
    timber('Tool board standard',(x,4.98,1.24),(.14,.14,2.45))
for j in range(9):
    timber('Tool wall board',(4.25,5.00,.54+j*.203),(3.67,.084,.192))
for x in (2.78,5.73):
    for y in (4.06,4.74):timber('Bench leg',(x,y,.50),(.13,.13,.96))
for j in range(5):
    timber('Oiled bench plank',(4.25,4.04+.166*j,1.00),(3.38,.157,.095))
timber('Bench apron',(4.25,4.012,.87),(3.34,.09,.18))
for j in range(6):
    x=2.85+j*.54
    rod('Forged tool hook',(x,4.962,2.04),(x,4.81,2.04),.013,iron)
    rod('Ash tool haft',(x,4.817,1.32+(j%3)*.09),(x,4.817,2.085),.028,wood[2,j%3],12)
    if j%2:
        rod('Sledge head',(x-.10,4.817,2.075),(x+.11,4.817,2.075),.055,bright,8)
    else:
        line('Pick head',[(x-.18,4.817,2.02),(x-.10,4.817,2.075),(x,4.817,2.095),(x+.13,4.817,2.065),(x+.20,4.817,2.015)],.026,steel)
box('Bench vice foot',(5.22,4.04,1.086),(.27,.24,.072),steel)
for x in (5.12,5.32):box('Vice jaw',(x,4.04,1.20),(.074,.22,.19),steel)
rod('Vice screw',(5.07,4.04,1.145),(5.46,4.04,1.145),.03,bright)
rod('Tommy bar',(5.45,4.04,1.025),(5.45,4.04,1.27),.013,bright)
for k in range(3):
    for j in range(4):
        pad('Spare bonding brick',2.45+k*.30,2.73+k*.30,4.17+j*.16,4.31+j*.16,1.055,1.15,brick[(j+k)%3],.008)
# The project's regular wheelbarrow is appended into the asset so the source remains self-contained.
with bpy.data.libraries.load(str(repo/'.asset-image/wheelbarrow/builds/wheelbarrow-v1.blend'),link=False) as (src,dst):
    dst.collections=['Wheelbarrow | regular']
barrow=dst.collections[0];coll.children.link(barrow)
barrow_root=barrow.objects['Wheelbarrow_Regular'];barrow_root.location=(5.90,3.13,.002);barrow_root.rotation_euler.z=math.radians(-75)
# A crib for recovered steel and two loose packing timbers mark the set-down side.
for x in (-6.33,-4.04):
    timber('Salvage crib sill',(x,.97,.094),(.18,1.38,.18))
for j in range(4):
    timber('Recovered prop on crib',(-5.16,.44+j*.31,.31),(2.8,.245,.255))
for j in range(3):
    x=-5.88+j*.60
    girder('Recovered iron strap',(x,.55,.479),(x+.14,1.3,.479),.065,.035,oxide)
for x,y in [(-5.8,2.23),(-5.22,2.25)]:
    shaft_y('Salvaged cable reel',x,y,.34,.30,.38,wood[1,1],36)
    for dy in (-.21,.21):shaft_y('Reel cheek',x,y+dy,.34,.34,.039,oxide,36)
for j in range(160):
    x,y=rng.uniform(-7.29,7.29),rng.uniform(-7.29,7.29)
    if min(7.5-abs(x),7.5-abs(y))>1.18:continue
    r=rng.uniform(.023,.112);rubble('Quarry spall',(x,y,.018),(r*1.65,r,r*.8),rng.choice(stone))

# A linked review figure gives scale at the crank; its collection is outside the exportable asset.
review=collection('Review | clearance crew',scene)
with bpy.data.libraries.load(str(mine/'block-handling-g1/block-handling-g1.blend'),link=False) as (src,dst):
    dst.collections=['Review | winch operator']
figure=dst.collections[0]
worker=bpy.data.objects.new('Crank operator for scale',None);review.objects.link(worker)
worker.instance_type='COLLECTION';worker.instance_collection=figure
worker.rotation_euler.z=math.pi/2
# Original feet at (-1.07,-1.28,.214); the figure faces +X in the donor asset.
worker.location=(px+.22-1.28,wy-2.24+1.07,.30-.214)

studio=collection('Review | grade, lights and cameras',scene);coll=studio
back=surface('Review ground',[(.093,.10,.089),(.158,.166,.144),(.198,.196,.16)],2)
boundary_ring('Grade outside the excavation',(-90,90,-90,90),(-7.5,7.5,-7.5,7.5),-.46,-.35,back)
world=bpy.data.worlds.new('Quarry morning');world.use_nodes=True;scene.world=world
bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.49,.53,.55,1);bg.inputs[1].default_value=.39
light('Sun across the brickwork',(-9,-10,15),6900,6.8,(1,.857,.691),(0,0,1))
light('Sky bounce',(8,-4,10),3500,8,(.77,.87,1),(1,-1,1.5))
light('Light on shed and crown',(-3,9,11),3850,7,(1,.91,.77),(0,0,2))
light('Light entering shaft',(3.89,-1,2.8),110,2.25,(.91,.88,.75),(3.9,-1.4,-2.8))
hero=camera('Yard overview',(0,0,1.05),(5.5,-22,12.6),20.0)
winch_camera=camera('Winch and clearing line',(-3.87,-2.0,1.40),(4.8,-7.8,3.6),7.75)
shaft_camera=camera('Access and load compartments',(3.30,-1.20,1.31),(3.1,-6.2,8.75),9.0)
plan=camera('Haul route and ladder approach',(0,0,0),(0,0,18),23.7);plan.rotation_euler=(0,0,0)
inside=camera('At the lower landing',(4.13,.87,-2.61),(0,-1.10,.17),2.98)
inside.data.clip_start=.015
light('Reflected light at lower landing',(3.86,-.25,-2.16),28,.82,(1,.80,.58),(4.21,1.6,-3.0))
scene.camera=hero
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.72
views=[]
for i,(name,slug,cam) in enumerate([('Working yard','yard',hero),('Geared recovery winch','winch',winch_camera),('Access shaft and rubble basket','shaft',shaft_camera),('Overhead rope route','plan',plan),('Lower access landing','landing',inside)]):
    sc=scene if i==0 else scene.copy()
    sc.name='%02d | %s'%(i+1,name);sc.use_fake_user=True;sc.camera=cam
    sc.render.filepath='//renders/rehabilitation-yard-g1-'+slug+'.png';views.append(sc)
bpy.context.window.scene=scene;bpy.context.view_layer.update()
# Verify actual asset bounds and tangency at both sheaves.
verts=[o.matrix_world@Vector(corner) for o in asset.all_objects if o.type in {'MESH','CURVE','FONT'} for corner in o.bound_box]
span=[(min(p[k] for p in verts),max(p[k] for p in verts)) for k in range(3)]
assert all(abs(span[k][0]+7.5)<.001 and abs(span[k][1]-7.5)<.001 for k in (0,1)),span
out=Vector(ropepts[26])-Vector(ropepts[25])
for pt,cx,cz in [(ropepts[25],gx,gz),(ropepts[26],hx,hz)]:
    assert abs(out.normalized().dot((Vector(pt)-Vector((cx,guide_y,cz))).normalized()))<.0001
assert (Vector(wrap[-1])-Vector((wx,guide_y,wz-radius))).length<.0001
assert hook_x+.55<hole[1] and guide_y+.43<-.49-.06 and ly>.0
print('Verified footprint and shaft bounds:',span,'Rope angle:',math.degrees(angle),'degrees',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'rehabilitation-yard-g1.blend'),compress=True)
for sc in views:
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True,scene=sc.name)
