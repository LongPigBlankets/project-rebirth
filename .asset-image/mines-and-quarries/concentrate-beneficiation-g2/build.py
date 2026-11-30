"""TL3–4 beneficiation works. Coordinates in metres, west feed and south service side."""
import ast
import math
import random
from pathlib import Path
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
rng=random.Random(282)
V=Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())
reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line loft slab')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
reuse(mine/'shaft-depth-works-g1/build.py','label flange bolt elbow_run')
reuse(mine/'mine-support-g1/build.py','rubble')
reuse(mine/'concentrate-beneficiation-g1/build.py','section block binwall ripple trough')
group=None
asset=collection('Concentrate Beneficiation G2 | physical and chemical plant',scene)
asset.asset_mark();asset['footprint_m']=[16.,10.];asset['technology']='TL3–4'
steel=surface('Graphite hot rolled steel',[(.034,.044,.046),(.094,.110,.107),(.15,.139,.111)],5,.62,.52)
reuse(mine/'mine-control-g2/build.py','girder')
cast=surface('Black rubber and wet wear plate',[(.027,.035,.033),(.065,.081,.075),(.11,.101,.083)],7,.36,.42)
green=surface('Sea green machine enamel',[(.073,.18,.152),(.142,.273,.224),(.197,.314,.262)],6,.45,.41)
darkgreen=surface('Teal polypropylene plates',[(.035,.087,.087),(.063,.165,.158),(.101,.208,.192)],9,.16,.49)
silver=surface('Buff grey tank enamel',[(.34,.352,.32),(.55,.559,.498),(.63,.625,.56)],4,.45,.44)
bright=material('Bright steel',(.49,.53,.51),.29,.78)
zinc=surface('Galvanised deck',[(.19,.23,.23),(.35,.377,.362),(.48,.49,.46)],11,.70,.5)
chrome=material('Chrome piston rod',(.66,.72,.73),.17,.88)
yellow=material('Ochre safety enamel',(.81,.469,.049),.49,.33)
red=material('Oxide red paint',(.38,.091,.052),.46,.4)
blue=material('Process water blue',(.09,.26,.32),.47,.35)
cream=material('Ivory markings',(.83,.83,.68))
cloth=surface('Woven press cloth',[(.27,.258,.209),(.535,.515,.433),(.68,.671,.546)],15,axes=(3,3,8))
concrete=surface('Broom finished concrete',[(.228,.224,.201),(.344,.335,.291),(.46,.438,.376)],12)
earth=surface('Quarry bench',[(.101,.093,.072),(.215,.196,.151),(.305,.278,.224)],11)
ore=surface('Dense ore fraction',[(.033,.024,.022),(.101,.067,.047),(.175,.139,.094)],11,.38,.37)
rock=surface('Lighter mineral grains',[(.095,.096,.074),(.29,.263,.187),(.35,.325,.255)],14)
mud=surface('Dewatered filter cake',[(.177,.168,.134),(.326,.305,.246),(.429,.398,.327)],13)
water=material('Dark wash water',(.113,.184,.172),.2,.23)
tail=surface('Fine suspended tailings',[(.18,.167,.115),(.311,.279,.2)],7,.12,.28)
gold=material('Instrument brass',(.50,.348,.135),.39,.65)

def rect(name,x,y,z,l,w,h,mat,bev=.012):
    return box(name,(x,y,z),(l,w,h),mat,bev)

def profile(name,x,y,stations,mat,sides=64):
    vs=[(x+r*math.cos(i*math.tau/sides),y+r*math.sin(i*math.tau/sides),z) for z,r in stations for i in range(sides)]
    fs=[tuple(reversed(range(sides)))]
    fs.extend(tuple((j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)) for j in range(len(stations)-1) for i in range(sides))
    fs.append(tuple(range(len(vs)-sides,len(vs))))
    ob=mesh(name,vs,fs,mat)
    for f in ob.data.polygons:f.use_smooth=len(f.vertices)==4
    return ob

def tab(text,x,y,z,width):
    rect('Engraved ID panel',x,y,z,width,.025,.145,steel,.005)
    label(text,x,y-.014,z,.087,cream)

def cyl(name,x,y,bot,top,r,mat,n=40):
    return rod(name,(x,y,bot),(x,y,top),r,mat,n)

def motor(name,origin,axis,length,r):
    a=V(origin);v=V(axis).normalized()
    rod(name+' | ribbed motor barrel',a,a+v*length,r,green,36)
    for i in range(11):
        p=a+v*(.12+i*.07)*length
        rod(name+' | cooling rib',p,p+v*(length*.022),r*1.13,darkgreen,28)
    for i in (0,1):
        p=a+v*length*i;rod(name+' | end bell',p-v*.04,p+v*.04,r*1.05,green,32)
    p=a+v*(length*.5)
    rect(name+' | junction box',p.x,p.y-r*.90,p.z,.26,.15,.22,green)
    return a+v*length

def grating(name,x0,x1,y0,y1,z):
    vs=[];fs=[]
    def bar(a,b,c,d,lo,hi):
        k=len(vs)
        vs.extend((x,y,h) for h in (lo,hi) for x,y in ((a,c),(b,c),(b,d),(a,d)))
        fs.extend(tuple(k+j for j in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    n=math.ceil((x1-x0)/.055)
    for i in range(n):bar(x0+(x1-x0)*i/n,x0+(x1-x0)*i/n+.013,y0,y1,z-.047,z)
    n=math.ceil((y1-y0)/.20)
    for i in range(n):bar(x0,x1,y0+(y1-y0)*i/n,y0+(y1-y0)*i/n+.016,z-.026,z-.005)
    mesh(name,vs,fs,zinc)
    for y in (y0,y1):rect(name+' edge',(x0+x1)/2,y,z-.054,x1-x0,.048,.11,steel,.003)
    for x in (x0,x1):rect(name+' end',x,(y0+y1)/2,z-.04,.036,y1-y0,.08,steel,.002)

def rail(name,a,b):
    a,b=V(a),V(b)
    for dz in (.49,.99):rod(name+' rail',a+V((0,0,dz)),b+V((0,0,dz)),.029,yellow,12)
    count=math.ceil((a-b).length/1.53)
    for i in range(count+1):
        p=a.lerp(b,i/count)
        rod(name+' stanchion',p,p+V((0,0,.99)),.025,yellow,12)

def steps(name,foot,direction,n,width,rise,going):
    p=V(foot);u=V(direction).normalized();v=V((-u.y,u.x,0))
    for i in range(n):
        c=p+u*((i+.5)*going)+V((0,0,(i+1)*rise))
        dims=(going,width,.063) if u.x else (width,going,.063)
        box(name+' serrated tread',c-V((0,0,.032)),dims,zinc,.004)
        rod(name+' contrasting nosing',c-u*going*.46-v*width/2,c-u*going*.46+v*width/2,.015,yellow,10)
    top=p+n*going*u+V((0,0,n*rise))
    for sign in (-1,1):
        a=p+v*width*.5*sign;b=top+v*width*.5*sign
        girder(name+' channel stringer',a,b,.08,.15,steel)
        rail(name,a+V((0,0,rise*.5)),b)
    return top

def pumph(name,x,y,z,scale=1):
    r=.22*scale
    block(name+' grouted plinth',x-.19*scale,x+.87*scale,y-.29*scale,y+.29*scale,.08,z-r-.14,concrete)
    rect(name+' anchor skid',x+.32*scale,y,z-r-.085,.99*scale,.50*scale,.11,steel)
    rod(name+' volute',(x-.12*scale,y,z),(x+.12*scale,y,z),r,green,36)
    rod(name+' coupling',(x+.12*scale,y,z),(x+.26*scale,y,z),r*.39,yellow)
    motor(name,(x+.26*scale,y,z),(1,0,0),.50*scale,.146*scale)
    for dx in (-.08,.52):
        rect(name+' foot',x+dx*scale,y,z-r*.81,.15*scale,.27*scale,.16*scale,green)
    return (x-.12*scale,y,z),(x,y,z+r)

section('01 | Concrete base, structural skid and containment')
block('Cast process slab',-8,8,-5,5,-.24,.08,concrete,.025)
for x in (-5.4,0,5.4):
    rect('Expansion joint',x,0,.081,.018,9.83,.003,cast,0)
for y in (-4.84,4.86):
    rect('Perimeter steel channel',0,y,.127,15.73,.08,.095,steel)
for x in (-7.90,7.90):rect('Skid edge',x,0,.124,.07,9.74,.088,steel)
for x in (-7.38,-3.21,.21,6.90):
    rect('Embedded assembly rail',x,0,.094,.17,8.10,.038,steel)
for x in (-4.84,-1.49,.02,1.67):
    for y in (.04,4.18):
        rect('Mezzanine anchor plate',x,y,.117,.35,.34,.074,zinc)
        rect('Rolled H column web',x,y,1.12,.033,.19,1.98,steel)
        for dy in (-.113,.113):rect('Column flange',x,y+dy,1.12,.166,.028,1.98,steel)
        for sx in (-.126,.126):
            for sy in (-.117,.117):bolt((x+sx,y+sy,.158),(0,0,1),.023)
for y in (.04,4.18):
    rect('Longitudinal mezzanine beam',-1.585,y,2.01,6.7,.16,.21,steel)
    for x in (-4.84,-1.49,1.67):
        for sign in (-1,1):
            if x+sign*.56 < -4.9 or x+sign*.56>1.75:continue
            girder('Knee brace',(x,y,1.39),(x+sign*.56,y,1.94),.09,.095,steel)

section('02 | Twin-cell powered gravity jig and concentrate diverter')
xa,xb,ya,yb=-6.87,-3.36,-2.85,-.31
for x in (xa+.32,xb-.30):
    for y in (ya+.29,yb-.29):
        rect('Jig foot block',x,y,.20,.58,.53,.24,steel)
        pts=[(x+.115*math.cos(i*math.tau/18),y+.115*math.sin(i*math.tau/18),.31+.031*i/18) for i in range(136)]
        line('Spring isolation mount',pts,.024,bright)
        rect('Spring head plate',x,y,.568,.34,.34,.052,green)
def corners(a,b,c,d,z):
    return [(a,c,z),(b,c,z),(b,d,z),(a,d,z)]
bot=corners(xa+.36,xb-.34,ya+.34,yb-.29,.59);top=corners(xa,xb,ya,yb,1.57)
for i in range(4):
    j=(i+1)%4
    if i == 3:
        # Drop the west lip below operating water level across the tailings mouth.
        for upper_y,lower_y,lip in ((yb,-2.38,1.57),(-2.38,-2.82,1.43),(-2.82,ya,1.57)):
            edge=[]
            bottom=[]
            for y in (upper_y,lower_y):
                t=(yb-y)/(yb-ya)
                b=V(bot[i]).lerp(V(bot[j]),t)
                h=V(top[i]).lerp(V(top[j]),t)
                edge.append(b.lerp(h,(lip-b.z)/(h.z-b.z)))
                bottom.append(b)
            slab('Stepped overflow wall',[bottom[0],bottom[1],edge[1],edge[0]],(0,0,-.024),green)
            if lip>1.5:
                girder('Upper hutch flange',edge[0],edge[1],.066,.09,green)
        continue
    slab('Sloped welded hutch sheet',[bot[i],bot[j],top[j],top[i]],(0,0,-.027),green)
    girder('Upper hutch flange',top[i],top[j],.066,.09,green)
for x in (xa+.14,-5.10,xb-.14):
    girder('Face stiffener',(x,ya+.33,.62),(x,ya,1.53),.083,.061,green)
    for j in range(4):bolt((x,ya+.23-j*.066,.81+j*.19),(0,-1,0),.019)
for i in range(2):
    l=xa+.08+i*1.73;r=l+1.60
    grating('Open jig screen',l,r,ya+.10,yb-.09,1.445)
    ripple('Pulsed wash water',l,r,ya+.10,yb-.09,lambda x,y:1.452+.005*math.sin(x*22+y*12),water,32,36)
    for j in range(180):
        x=rng.uniform(l+.05,r-.05);y=rng.uniform(ya+.16,yb-.16)
        sz=rng.uniform(.034,.104)
        rubble('Graded feed on bed',(x,y,1.461+sz*.13),(sz*1.24,sz,sz*.70),rng.choice((rock,ore,ore)))
rect('Bed divider',-5.13,-1.58,1.53,.083,2.57,.16,green)
# Covered lift bridges the 0.80 m west receiving mouth to the elevated jig.
trough('West feed',( -8,-2,.8),(-7.84,-2,.76),.66,.74,.14)
trough('Elevator casing',(-7.84,-2,.72),(-6.84,-2,1.59),.75,.75,.215)
for i in range(12):
    t=(i+.5)/12
    rect('Feed lift flight',-7.84+t,-2,.77+.87*t,.047,.71,.092,cast)
motor('Lift gearmotor',(-7.12,-1.54,1.4),(0,1,0),.34,.16)
for x in (-7.68,-7.06):
    rect('Lift leg',x,-2,.48,.12,.60,.80,steel)
# The enclosed drive sits behind the hutch, with a fixed grille and inspection covers.
for x in (-6.58,-4.11):
    for y in (-.36,.21):rect('Drive stand',x,y,1.12,.115,.12,1.99,steel)
rect('Jig drive housing',-5.3,-.09,1.91,2.71,.84,.77,green,.078)
motor('Jig eccentric motor',(-7.42,-.05,1.90),(1,0,0),.75,.28)
for x in (-6.09,-5.28,-4.47):
    rect('Guard inspection insert',x,-.523,1.91,.68,.026,.48,cast)
    for k in range(11):
        rect('Louvred inspection grille',x-.30+k*.060,-.543,1.92,.026,.026,.40,green,.002)
    for sx in (-.319,.319):
        for z in (1.72,2.10):bolt((x+sx,-.546,z),(0,-1,0),.015)
for x in (-6.29,-4.53):
    cyl('Sealed pulsator pushrod',x,-.47,1.40,1.77,.062,bright)
tab('J-201   DENSITY JIG',-5.85,ya-.065,1.44,1.38)
# Low draw-off and physical-only skip. Alternate branch exits the inner side of the hutch.
cx=-5.08
rect('Underflow gate',cx,ya+.15,.95,.85,.43,.51,cast)
trough('Dense concentrate chute',(cx,ya+.09,.94),(cx,-3.75,.59),.65,.58,.12)
rod('Gate actuator',(cx-.47,ya-.057,1.12),(cx+.45,ya-.057,1.12),.075,bright,24)
for x in (cx-.43,cx+.39):rect('Actuator clevis',x,ya-.02,1.13,.084,.15,.21,yellow)
binwall('Direct concentrate skip',cx,-3.99,1.49,1.31,.12,.60,green)
ripple('Dense mineral heap',cx-.60,cx+.60,-4.48,-3.53,lambda x,y:.41+.15*max(0,1-abs(x-cx)/.62-abs(y+4)/.65),ore,17,14)
for j in range(100):
    x=cx+rng.uniform(-.59,.59);y=rng.uniform(-4.47,-3.53);r=rng.uniform(.035,.085)
    rubble('Dense product grains',(x,y,.42+.15*max(0,1-abs(x-cx)/.62-abs(y+4)/.65)),(r,r,r*.74),ore)
# Side reject overflow has its own falling launder and an independent path to the edge.
trough('Side weir',(-6.81,-2.60,1.426),(-7.26,-2.97,1.17),.47,.48,.085)
slab('Slurry spilling over the jig weir',[(-6.77,-2.79,1.449),(-6.77,-2.42,1.449),(-7.42,-2.87,1.184),(-7.14,-3.08,1.184)],(0,0,-.012),tail)
trough('Tailings launder',(-7.26,-2.97,1.17),(-7.26,-4.98,.64),.52,.52,.15)
ripple('Sandy overflow',-7.50,-7.02,-4.98,-2.99,lambda x,y:.663+(y+4.98)*.26+.007*math.sin(y*25+x*9),tail,9,48)
for y in (-3.19,-4.67):
    h=.64+(y+4.98)*.263
    rect('Launder trestle',-7.26,y,(h+.08)/2,.15,.16,h-.08,steel)

section('03 | Contained leach vessel, gearbox and inspection ports')
tx,ty=-.65,2.12
for x in (tx-.76,tx+.76):
    for y in (ty-.76,ty+.76):
        rect('Vessel anchor shoe',x,y,.13,.42,.38,.10,zinc)
        rect('Vessel saddle leg',x,y,.57,.17,.19,.82,steel)
        for sx in (-.14,.14):bolt((x+sx,y,.185),(0,0,1))
for y in (.22,4.36):rect('Containment curb',tx,y,.168,3.89,.13,.17,concrete)
for x in (-2.59,1.29):rect('Containment curb',x,2.29,.168,.13,4.13,.17,concrete)
profile('Lined leach tank',tx,ty,[(.75,.37),(.85,.89),(1.00,1.19),(1.15,1.32),(3.98,1.32),(4.065,1.31),(4.18,1.20),(4.30,.93),(4.39,.56),(4.43,.23)],silver)
for z,r in ((1.14,1.322),(2.54,1.322),(3.97,1.35)):
    cyl('Shell weld / lid band',tx,ty,z,z+(.065 if z>3 else .024),r+.005,zinc)
for j in range(28):
    a=math.tau*j/28
    bolt((tx+1.327*math.cos(a),ty+1.327*math.sin(a),4.043),(0,0,1),.026)
cyl('Agitator mounting flange',tx,ty,4.395,4.50,.39,green)
rect('Agitator reduction box',tx,ty,4.68,.67,.63,.40,green,.045)
motor('Vertical agitator',(tx,ty,4.86),(0,0,1),.70,.225)
for dx in (-.39,.39):
    line('Gearbox lifting eye',[(tx+dx,ty-.04,4.73),(tx+dx,ty-.04,4.85),(tx+dx,ty+.055,4.91),(tx+dx,ty+.10,4.80),(tx+dx,ty+.10,4.73)],.022,bright)
rod('Manway neck',(tx,ty-1.20,3.04),(tx,ty-1.39,3.04),.34,silver,48)
flange('Hinged manway cover',(tx,ty-1.41,3.04),(0,-1,0),.392)
for j in range(12):
    a=j*math.tau/12;bolt((tx+.344*math.sin(a),ty-1.453,3.04+.344*math.cos(a)),(0,-1,0),.022)
line('Manway pull handle',[(tx-.09,ty-1.453,3.02),(tx-.09,ty-1.52,3.02),(tx+.09,ty-1.52,3.02),(tx+.09,ty-1.453,3.02)],.018,bright)
tab('V-202   LEACH',tx,ty-1.34,3.65,1.03)
# Service height gauge connects into the wall at each end.
for z in (1.45,3.53):
    rod('Level sight branch',(tx+.87,ty-.97,z),(tx+.87,ty-1.25,z),.05,bright,18)
cyl('Sight tube casing',tx+.87,ty-1.25,1.45,3.53,.035,zinc)
for i in range(15):
    rect('Level graduation',tx+.90,ty-1.28,1.52+i*.134,.052,.017,.012,cast,.001)

section('04 | Galvanised access galleries, stairs and rails')
deck=2.19
for name,a,b,c,d in [('Front gallery',-5.36,1.90,-.12,.75),('Rear gallery',-5.36,1.90,3.50,4.39),
                     ('Dosing platform',-5.36,-2.06,.75,3.50),('Valve gallery',.75,1.90,.75,3.50)]:
    grating(name,a,b,c,d,deck)
for x in (-5.17,1.70):
    rect('Mezzanine edge beam',x,2.11,2.04,.13,4.47,.17,steel)
for a,b in [((-5.33,-.09),(1.88,-.09)),((-5.33,-.09),(-5.33,4.37)),((-5.33,4.37),(1.88,4.37)),
            ((1.88,-.09),(1.88,1.01)),((1.88,2.19),(1.88,4.37))]:
    rail('Main deck',(a[0],a[1],deck),(b[0],b[1],deck))
foot=V((5.80,1.60,.08))
upper=steps('Main access stair',foot,(-1,0,0),13,1.12,(deck-.08)/13,.30)
assert abs(upper.x-1.9)<1e-5 and abs(upper.z-deck)<1e-5
# Raised platform beside the dished head, reached via a separate stair from the front gallery.
roofdeck=3.84
top=steps('Agitator service stair',(-2.66,.76,deck),(0,1,0),10,.88,(roofdeck-deck)/10,.245)
grating('Agitator service landing',-3.13,-1.23,3.21,4.33,roofdeck)
for a,b in [((-3.12,3.21),(-3.12,4.32)),((-3.12,4.32),(-1.24,4.32)),((-1.24,4.32),(-1.24,3.29)),
            ((-2.21,3.23),(-1.30,3.23))]:
    rail('Service deck',(a[0],a[1],roofdeck),(b[0],b[1],roofdeck))
for x in (-3.08,-1.29):
    for y in (3.24,4.27):rect('Service platform leg',x,y,(deck+roofdeck)/2,.087,.087,roofdeck-deck,steel)

section('05 | Metered reagent station and supported process pipework')
# Dosing skid on left of gallery; leave the aisle to its right clear.
rect('Dosing tray',-4.27,2.28,2.245,1.79,2.44,.109,steel)
for x in (-5.13,-3.41):rect('Dosing spill lip',x,2.28,2.38,.070,2.40,.21,silver)
for y in (1.08,3.48):rect('Dosing spill lip',-4.27,y,2.38,1.79,.066,.21,silver)
dx,dy=-4.47,2.74
profile('Reagent day tank',dx,dy,[(2.30,.34),(2.35,.48),(3.48,.48),(3.57,.43),(3.61,.12)],silver,48)
cyl('Day tank fill cap',dx,dy,3.60,3.70,.14,zinc)
for i in range(2):
    x=-4.77+i*.73;y=1.54
    rect('Metering pump gearbox',x,y,2.54,.30,.29,.33,green)
    motor('Dosing motor',(x,y,2.68),(0,0,1),.29,.114)
    rod('Diaphragm head',(x,y-.2,2.52),(x,y-.12,2.52),.142,zinc,20)
    elbow_run('Reagent suction branch',[(dx,dy-.40,2.46),(dx,2.09,2.46),(x,2.09,2.46),(x,y+.13,2.46)],.038,zinc)
    elbow_run('Reagent discharge',[(x,y-.16,2.58),(x,y-.16,2.91),(x,1.12,2.91)],.031,bright)
elbow_run('Twin dosing header',[(-4.79,1.12,2.91),(-3.68,1.12,2.91),(-3.68,1.12,3.76),(-3.68,4.55,3.76),(-.10,4.55,3.76),(-.10,4.55,4.50),(-.10,2.64,4.50),(-.10,2.64,4.29)],.047,zinc)
flange('Dosing nozzle',(-.1,2.64,4.35),(0,0,1),.102)
tab('R-202   DOSING',-4.23,1.04,2.43,1.05)
# Elevated service header behind the access decks. Colour bands terminate at actual branches.
for x in (-6.08,.62,5.96):
    rect('Pipe rack post',x,4.64,1.83,.12,.13,3.50,steel)
    rect('Header cross-arm',x,4.64,3.56,.16,.57,.082,zinc)
elbow_run('Wash water to jig',[(7.98,4.75,.68),(6.04,4.75,.68),(6.04,4.75,3.68),(-6.10,4.75,3.68),(-6.10,.52,3.68),(-6.10,.52,2.65),(-6.10,-.84,2.65),(-6.10,-.84,1.77)],.069,blue,.17)
rod('Jig wash spray manifold',(-6.64,-.84,1.77),(-3.53,-.84,1.77),.05,zinc)
for x in (-6.63,-3.54):
    girder('Spray manifold mounting arm',(x,-.32,1.57),(x,-.84,1.72),.060,.073,steel)
for i in range(8):
    x=-6.53+i*.399
    rod('Wash nozzle',(x,-.86,1.76),(x,-.92,1.71),.026,gold)
for x in (-5.55,.57,5.81):
    flange('Water header union',(x,4.75,3.68),(1,0,0),.107)
for y in (.99,2.68):
    rect('Return header post',-6.1,y,1.80,.09,.09,3.43,steel)
    rect('Pipe saddle cap',-6.1,y,3.57,.28,.20,.12,zinc)
# Underflow has a bypass gate directly to the skip and a distinct transfer boot inboard.
binwall('Wet concentrate sump',-2.78,-2.29,.79,.87,.12,.89,green)
ripple('Wet concentrate in sump',-3.11,-2.45,-2.65,-1.93,lambda x,y:.78+.008*math.sin(22*x),water,12,12)
elbow_run('Valved heavy-fraction branch',[(-3.62,-2.36,.95),(-3.29,-2.36,.95),(-2.81,-2.36,.95),(-2.81,-2.36,.83)],.098,steel)
flange('Diversion valve body',(-3.24,-2.36,.95),(1,0,0),.161)
cyl('Diversion valve stem',-3.24,-2.36,1.06,1.23,.025,bright)
rod('Diversion selector',(-3.24,-2.36,1.24),(-3.04,-2.36,1.24),.025,yellow)
su,dis=pumph('P-201 concentrate transfer',-2.14,-2.28,.52)
elbow_run('Flooded suction',[(-2.46,-2.28,.52),su],.088,steel)
corner=V((-1.80,.98,3.29));radial=V((tx-corner.x,ty-corner.y,0)).normalized()
mouth=V((tx,ty,3.29))-radial*1.31
elbow_run('Concentrate lift line',[dis,(-2.14,-2.28,.98),(-1.80,-2.28,.98),(-1.80,.98,.98),corner,mouth],.086,zinc,.15)
flange('Leach feed flange',mouth-radial*.07,radial,.15)
for y in (-1.37,.30):
    rect('Transfer line support',-1.80,y,.49,.073,.076,.81,steel)
    rect('Transfer pipe saddle',-1.80,y,.866,.253,.12,.06,zinc)

section('06 | Hydraulic plate press, moving follower and cake discharge')
py=-1.74; axis_z=1.80; fixed=.52
for x in (fixed,6.45):
    for y in (py-.73,py+.73):
        rect('Press footplate',x,y,.13,.47,.44,.095,green)
        rect('Press leg',x,y,.78,.24,.22,1.27,green)
        girder('Press knee',(x,y,.54),(x,py+(.15 if y>py else -.15),1.28),.13,.12,green)
        for sx in (-.17,.17):
            for sy in (-.14,.14):bolt((x+sx,y+sy,.182),(0,0,1),.024)
    rect('Press end crosshead',x,py,1.70,.32,1.81,1.31,green,.075)
for sign in (-1,1):
    y=py+sign*.82
    rect('Machined side bar',3.47,y,1.76,6.20,.125,.19,green,.017)
    rect('Plate sliding rail',3.47,y,1.866,6.20,.132,.025,bright,.003)
    for x in (.49,.85,6.15,6.47):
        bolt((x,y+sign*.071,1.77),(0,sign,0),.043)
def shift(ob,dist):
    ob.keyframe_insert(data_path='location',frame=1)
    ob.location.x+=dist;ob.keyframe_insert(data_path='location',frame=41)
    ob.keyframe_insert(data_path='location',frame=55)
    ob.location.x-=dist;ob.keyframe_insert(data_path='location',frame=95)
def plate_shape(name,x,sx,w,h,mid,mat,bevel):
    # Chamfered square profile extruded along the closing axis.
    c=.11
    yz=[(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),
        (w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]
    return loft(name,[[(x+d,py+y,mid+z) for y,z in yz] for d in (-sx/2,sx/2)],mat,bevel)
nplates=22; pitch=.138;start=.685
for i in range(nplates):
    x=start+pitch*(i+.5)
    travel=max(0,i-13)*.085
    components=[plate_shape('Recessed chamber plate %02d'%(i+1),x,.112,1.39,1.39,axis_z,darkgreen,.018),
                plate_shape('Replaceable cloth face',x+.058,.016,1.34,1.32,axis_z,cloth,.009)]
    for sign in (-1,1):
        components.append(rect('Plate carrier lug',x,py+.768*sign,1.902,.087,.25,.060,bright,.008))
        components.append(rect('Cloth retaining tab',x,py+.699*sign,1.54,.085,.024,.47,cloth,.005))
    components.append(rod('Drip tap',(x,py-.57,1.13),(x,py-.64,1.02),.021,bright))
    if travel:
        for ob in components:shift(ob,travel)
face=start+pitch*nplates+.132
head=plate_shape('Travelling pressure head',face,.264,1.55,1.53,axis_z,green,.028)
shift(head,.85)
for sign in (-1,1):
    shift(rect('Follower slide bracket',face,py+sign*.80,1.935,.25,.23,.135,green),.85)
shoe=face+.128
barrel=5.37
piston=empty('Hydraulic piston stroke')
piston.location=(barrel,py,axis_z);group=piston
rod('Polished ram from gland to follower',(shoe-barrel,0,0),(0,0,0),.168,chrome,48)
group=None
piston.keyframe_insert(data_path='scale',frame=1)
piston.scale.x=(barrel-shoe-.85)/(barrel-shoe)
piston.keyframe_insert(data_path='scale',frame=41);piston.keyframe_insert(data_path='scale',frame=55)
piston.scale.x=1;piston.keyframe_insert(data_path='scale',frame=95)
rod('Hydraulic closing cylinder',(barrel,py,axis_z),(6.69,py,axis_z),.296,green,48)
flange('Rod gland',(barrel+.025,py,axis_z),(1,0,0),.318)
flange('Cylinder rear cap',(6.69,py,axis_z),(1,0,0),.327)
for a in range(4):
    dy=.248*math.cos(a*math.pi/2+.785);dz=.248*math.sin(a*math.pi/2+.785)
    rod('Ram barrel tie rod',(barrel,py+dy,axis_z+dz),(6.75,py+dy,axis_z+dz),.026,bright)
tab('FP-203    FILTER PRESS',2.11,py-.90,1.76,1.47)
# The skip can be rolled out into the clear front aisle below the filtrate piping.
binwall('Filter cake roll-out skip',2.25,py,2.83,1.46,.245,.825,green)
for x in (1.23,3.27):
    for y in (py-.54,py+.54):
        rod('Flanged skip wheel',(x-.055,y,.235),(x+.055,y,.235),.147,cast,26)
for x in (1.23,3.27):
    rect('Roll-out track',x,py-.81,.096,.111,4.45,.031,bright,.005)
def cakeheight(x,y):
    return .58+.20*(1-min(1,abs(y-py)/.67))+.06*math.sin(x*4.5)
ripple('Heap of damp filter cake',1.10,3.40,py-.59,py+.59,cakeheight,mud,21,15)
for i in range(130):
    x=rng.uniform(1.10,3.40);y=py+rng.uniform(-.58,.58);r=rng.uniform(.065,.20)
    rubble('Broken filter cake',(x,y,cakeheight(x,y)),(r*1.45,r,r*.77),mud)
# Fixed feed head receives pumped slurry from the vessel bottom outlet.
su,dis=pumph('P-203 press feed',-.75,-.52,.57)
elbow_run('Leach bottom to pump',[(-.65,1.10,1.0),(-.65,.48,1.),(-1.25,.48,1.),(-1.25,-.52,1.),(-1.25,-.52,.57),su],.093,steel)
flange('Tank bottom nozzle',(-.65,.87,1.),(0,-1,0),.16)
elbow_run('Pressure feed to fixed head',[dis,(-.75,-.52,1.80),(-.75,py,1.80),(fixed-.13,py,1.80)],.094,zinc,.155)
flange('Feed head joint',(fixed-.19,py,1.80),(1,0,0),.174)
for y in (-.86,py):
    rect('Slurry pipe stool',-.75,y,.90,.077,.1,1.57,steel)
    rect('Clamped pipe shoe',-.75,y,1.685,.27,.14,.042,zinc)
# Fixed-head filtrate outlet: closed header at the front, clear of the cake skip.
rx,ry=4.97,-3.59
profile('Closed filtrate receiver',rx,ry,[(.26,.18),(.31,.37),(.43,.46),(1.19,.46),(1.30,.41),(1.37,.19)],silver,44)
for x in (rx-.28,rx+.28):
    for y in (ry-.23,ry+.23):rect('Receiver leg',x,y,.24,.080,.08,.31,steel)
elbow_run('Filtrate header',[(fixed,py-.66,1.42),(fixed,-2.72,1.42),(4.54,-2.72,1.42),(4.54,-2.72,1.61),(rx,-2.72,1.61),(rx,ry,1.61),(rx,ry,1.345)],.060,zinc,.12)
for x in (1.24,3.21,4.48):
    flange('Filtrate header union',(x,-2.72,1.42),(1,0,0),.105)
for x in (1.28,3.19):
    elbow_run('Header bracket',[(x,py-.83,1.74),(x,-2.72,1.74),(x,-2.72,1.499)],.022,steel)
elbow_run('Filtrate delivery',[(rx+.38,ry,.53),(5.64,ry,.53),(5.64,-4.34,.53),(7.98,-4.34,.53)],.071,zinc)
# Separate return and pressure hoses are clamped to ports on each end of the ram.
rect('Hydraulic reservoir',6.72,-.21,.55,1.15,.80,.82,green,.036)
rect('Reservoir lid',6.72,-.21,.979,1.18,.83,.058,steel)
motor('Hydraulic power pack',(6.70,-.19,1.01),(0,0,1),.46,.164)
for j,(x,off) in enumerate(((barrel+.12,-.13),(6.54,.10))):
    cyl('Hydraulic gland connection',x,py,2.06,2.16,.058,gold)
    elbow_run('High pressure hose' if not j else 'Return hose',[(x,py,2.13),(x,py,2.58+off),(x,-1.15,2.88+off),(6.24+off,-.61,2.76+off),(6.37+off,-.42,1.60),(6.38+off,-.43,1.16),(6.38+off,-.43,.99)],.050,cast,.27)
    cyl('Crimp ferrule',x,py,2.14,2.27,.060,bright)
rect('Hydraulic pressure manifold',6.41,-.42,1.06,.33,.23,.14,zinc)

section('07 | Dry control station and instrumentation')
def dial(x,y,z,r,needle=35):
    rod('Gauge bezel',(x,y+.038,z),(x,y,z),r,bright,32)
    rod('Enamel instrument face',(x,y-.004,z),(x,y-.010,z),r*.89,cream,32)
    a=math.radians(needle)
    rod('Gauge needle',(x,y-.015,z),(x+r*.68*math.sin(a),y-.015,z+r*.68*math.cos(a)),.006,cast,8)
    for j in range(8):
        a=math.radians(-108+j*31)
        rod('Gauge graduation',(x+r*.65*math.sin(a),y-.014,z+r*.65*math.cos(a)),(x+r*.8*math.sin(a),y-.014,z+r*.8*math.cos(a)),.004,cast,6)
x,y=6.80,-3.31
for xx in (x-.40,x+.40):rect('Cabinet feet',xx,y,.26,.111,.40,.35,steel)
rect('Sealed steel controls cabinet',x,y,1.00,1.23,.55,1.33,silver,.043)
rect('Hinged panel door',x,y-.298,1.005,1.15,.046,1.24,zinc,.024)
for j in range(3):
    xx=x-.348+j*.344
    rect('Meter frame',xx,y-.33,1.35,.258,.024,.227,cast)
    dial(xx,y-.35,1.35,.089,25+j*11)
    for i,m in enumerate((green,yellow,red)):
        rod('Enamel pilot lamp',(xx,y-.337,1.094-i*.143),(xx,y-.362,1.094-i*.143),.038,m,20)
tab('BENEFICIATION   /   LOCAL',x,y-.335,.57,.94)
rod('Emergency stop collar',(x+.43,y-.33,.72),(x+.43,y-.38,.72),.066,yellow,24)
rod('Mushroom stop',(x+.43,y-.37,.72),(x+.43,y-.434,.72),.048,red,24)
dial(6.37,-.579,1.208,.10)
for xx in (6.51,6.69,6.87):
    elbow_run('Sealed cable conduit',[(xx,y,.37),(xx,y,.22),(xx,-3.15,.17),(xx,-.48,.17),(xx,-.48,.32)],.030,cast)
# Machine interface datums are separate from all review scenery.
for name,point in [('SortedFeed',(-8,-2,.80)),('DenseConcentrateSkip',(cx,-4.64,.60)),('Tailings',(-7.26,-4.98,.64)),('Filtrate',(7.98,-4.34,.53)),('CakeSkip',(2.25,py-.73,.825))]:
    e=empty(name);e.location=point

coll=collection('Review only | lights, quarry bench and cameras',scene)
block('Quarry ground',-75,75,-75,75,-.38,-.245,earth,0)
world=bpy.data.worlds.new('Overcast daylight');world.use_nodes=True;scene.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.74,.79,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.48
light('Warm sun through cloud',(-6,-8,13),6800,7.4,(1,.918,.80),(0,0,1.1))
light('Sky fill',(9,-4,9),3450,7,(.84,.93,1),(1,0,1.4))
light('Back light',(-2,8,9),3350,7,(1,.94,.83),(0,0,1.8))
whole=camera('Entire G2 process line',(-.1,.05,1.83),(5,-24,10.3),19.4)
sep=camera('Jig and separate concentrate routes',(-3.44,-.70,1.46),(2.15,-9.5,5.5),10.3)
presscam=camera('Leach to filter press',(2.55,-.37,1.98),(5.7,-13.2,5.6),12.85)
reverse=camera('Back and access stair',(-.10,.9,1.85),(6.5,16,8.05),18.)
plan=camera('Process layout',(0,0,0),(0,0,20),17.1);plan.rotation_euler=(0,0,0)
scene.frame_start=1;scene.frame_end=95
scene.timeline_markers.new('Press closed / filtration',frame=1)
scene.timeline_markers.new('Open for cake discharge and cloth service',frame=41)
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.render.resolution_x=1536;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.53
views=[]
for i,(title,slug,cam,frame) in enumerate([('Operating plant','whole',whole,1),('Direct concentrate and transfer pump','separator',sep,1),('Hydraulic press in service position','press-open',presscam,41),('Service access','rear',reverse,1),('Process layout','plan',plan,1)]):
    sc=scene if i==0 else scene.copy();sc.name='%02d | %s'%(i+1,title);sc.use_fake_user=True;sc.camera=cam;sc.frame_set(frame)
    sc.render.filepath='//renders/concentrate-beneficiation-g2-'+slug+'.png';views.append((sc,frame))
bpy.context.window.scene=scene;scene.frame_set(1);bpy.context.view_layer.update()
bounds=[o.matrix_world@V(b) for o in asset.all_objects if o.type in {'MESH','CURVE','FONT'} for b in o.bound_box]
spans=[(min(v[i] for v in bounds),max(v[i] for v in bounds)) for i in range(3)]
print('Source bounds:',spans,flush=True)
assert all(abs(q-t)<.001 for pair,desired in zip(spans[:2],[(-8,8),(-5,5)]) for q,t in zip(pair,desired)),spans
for frame in range(1,96):
    scene.frame_set(frame)
    shaft_tip=(piston.matrix_world@V((shoe-barrel,0,0))).x
    assert abs(shaft_tip-(shoe+head.location.x))<.001
    assert barrel-shaft_tip>.50
scene.frame_set(1);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'concentrate-beneficiation-g2.blend'),compress=True)
for sc,frame in views:
    bpy.context.window.scene=sc;sc.frame_set(frame);bpy.ops.render.render(write_still=True,scene=sc.name)
