"""Editable TL2 hand jig and a separate, instanced Ore Sorter G1 for fit review."""
import ast
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
repo = mine.parents[1]
rng = random.Random(821)
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = '01 | Working hand jig'
scene.unit_settings.system = 'METRIC'


def reuse(path, names):
    nodes = [n for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())


reuse(repo / '.asset-image/pickups/build_pickup.py', 'empty setup finish mesh box slab rod line loft')
reuse(mine / 'mine-control-g1/build.py', 'collection material textured')
reuse(mine / 'mine-control-g2/build.py', 'surface camera light masonry')
reuse(mine / 'mine-support-g1/build.py', 'rubble')
reuse(mine / 'shaft-depth-works-g1/build.py', 'label')
reuse(mine / 'block-handling-g1/build.py', 'pin')
group = None
asset = collection('Concentrate Beneficiation G1 | physical hand jig', scene)
asset.asset_mark()
asset['footprint_m'] = [12., 8.]
asset['grade'] = 1
asset['method'] = 'Water-pulsed gravity jig'
faces = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
steel = surface('Oxidised rolled iron',[(.045,.045,.04),(.104,.095,.078),(.22,.137,.080)],5,.63,.54)
reuse(mine / 'mine-control-g2/build.py','girder')
cast = surface('Wet black mill iron',[(.026,.033,.032),(.077,.083,.077),(.115,.091,.063)],6,.66,.40)
bright = surface('Polished fastener ends',[(.13,.14,.14),(.37,.37,.31)],8,.77,.36)
rust = surface('Red oxide primer',[(.097,.041,.018),(.243,.095,.04),(.333,.156,.067)],7,.44,.60)
zinc = surface('Galvanised water service',[(.13,.15,.15),(.33,.36,.35),(.48,.49,.46)],9,.72,.43)
brass = material('Gunmetal and brass',(.42,.254,.072),.42,.69)
paint = material('Faded cream enamel',(.85,.72,.46))
bricks = [surface('Kiln brick '+str(i),[(.17*k,.065*k,.034*k),(.35*k,.135*k,.066*k),(.47*k,.244*k,.125*k)],8) for i,k in enumerate((.78,.90,1.06,1.19))]
mortar = surface('Lime mortar',[(.15,.14,.116),(.26,.25,.218)])
concrete = surface('Sand cast slab',[(.18,.172,.149),(.348,.33,.285),(.43,.416,.368)],11)
gravel = surface('Graded mine gravel',[(.09,.083,.063),(.21,.185,.14),(.34,.314,.256)],24)
wood = surface('Oiled ash grip',[(.13,.073,.031),(.31,.176,.073),(.48,.295,.139)],5,axes=(6,6,.4))
sand = surface('Fine sandy gangue',[(.19,.152,.094),(.387,.329,.212),(.45,.396,.27)],18)
ores = [surface('Wet hematite '+str(i),[(.029*k,.025*k,.021*k),(.107*k,.064*k,.044*k),(.162*k,.113*k,.073*k)],13,.49,.32) for i,k in enumerate((.72,1,1.40))]
pebbles = [surface('Host mineral '+str(i),[(.107*k,.105*k,.089*k),(.265*k,.249*k,.192*k)],9) for i,k in enumerate((.8,1,1.21))]
water = material('Pulsed water over jig bed',(.212,.237,.203),.27,.025)
bs = water.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=.86
bs.inputs['IOR'].default_value=1.333
# This is a shallow open sheet. Transmit the mesh and grains below it and retain grazing-angle reflections.
nt=water.node_tree
clear=nt.nodes.new('ShaderNodeBsdfTransparent')
clear.inputs[0].default_value=(.76,.86,.81,1)
fresnel=nt.nodes.new('ShaderNodeFresnel');fresnel.inputs['IOR'].default_value=1.333
mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(fresnel.outputs[0],mix.inputs[0])
nt.links.new(clear.outputs[0],mix.inputs[1])
bs.inputs['Transmission Weight'].default_value=0
bs.inputs['Roughness'].default_value=.21
nt.links.new(bs.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
slurry=surface('Light fines suspended in water',[(.155,.126,.077),(.252,.215,.153),(.345,.289,.196)],4,.035,.33,axes=(.52,6,2))
slurry.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.21
foam=material('Entrained air',(.57,.56,.41),.29)

def section(name):
    global coll
    coll=collection(name)
    asset.children.link(coll)

def block(name, xa, xb, ya, yb, bot, top, mat, bevel=.007):
    return box(name,((xa+xb)/2,(ya+yb)/2,(bot+top)/2),(xb-xa,yb-ya,top-bot),mat,bevel)

def plate(txt,x,y,z,w):
    box('Riveted enamel tablet',(x,y,z),(w,.023,.14),cast,.009)
    label(txt,x,y-.014,z,.080,paint)
    for end in (-1,1):rod('Plate screw',(x+end*(w/2-.034),y-.016,z),(x+end*(w/2-.034),y-.024,z),.011,bright)

def ripple(name, x0,x1,y0,y1, height, mat, nx, ny):
    vs=[];fs=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx;y=y0+(y1-y0)*j/ny
            vs.append((x,y,height(x,y)))
            k=len(vs)-1
            if j and i:fs.append((k-nx-2,k-nx-1,k,k-1))
    o=mesh(name,vs,fs,mat)
    for f in o.data.polygons:f.use_smooth=True
    return o

def trough(name, a, b, w0, w1, lip):
    a,b=V(a),V(b); normal=V((a.y-b.y,b.x-a.x,0)).normalized()
    p,q=a-normal*w0/2,a+normal*w0/2;r,s=b+normal*w1/2,b-normal*w1/2
    pieces=[slab(name+' | worn liner',[p,s,r,q],(0,0,-.024),cast)]
    up=V((0,0,lip))
    for start,end,sign in ((p,s,-1),(q,r,1)):
        pieces.append(slab(name+' | turned cheek',[start,end,end+up,start+up],normal*.024*sign,steel))
        inset=(end-start).normalized()*.018
        pieces.append(rod(name+' | rim',start+up+inset,end+up-inset,.017,bright,12))
    return pieces

section('01 | Site bench, lowered receiving apron and masonry stools')
# The lower slab makes room for gravity draw-off and the first settling cell.
block('Earth plinth',-6,6,-4,4,-.78,-.59,gravel,.016)
block('Rolled gravel apron',-5.92,5.92,-3.91,3.91,-.59,-.55,gravel,.02)
# The transfer bench is the local grade datum. The jig and its two product bays sit in a shallow recess.
block('Upper transfer bench at datum',-6,-3.82,-4,4,-.56,-.026,gravel,.014)
block('Upper bench cap',-6,-3.82,-4,4,-.05,0,concrete,.012)
for k in range(3):
    top=-.138*(k+1)
    block('Down to concentrate loading apron',-3.82+k*.33,-3.49+k*.33,-3.85,-2.31,-.55,top,concrete,.014)
    box('Chiselled step nosing',(-3.505+k*.33,-3.08,top-.003),(.03,1.52,.018),bright,.003)
for x in (-3.25,-1.25,.78):
    for y in (-1.24,1.57):
        box('Padstone',(x,y,-.49),(.89,.78,.12),concrete,.021)
        masonry('Load bearing bonded pier','X',y,x-.37,x+.37,-.43,.17,.59,bricks,.25,.086)
        box('Iron bearing shoe',(x,y,.197),(.81,.68,.054),cast,.011)
for y in (-1.24,1.57):
    box('Hutch longitudinal sill',(-1.24,y,.241),(4.96,.23,.09),steel,.01)

section('02 | Riveted hutch, tapered underflow and working screen')
xa,xb,ya,yb=-3.66,1.10,-1.46,1.80
# Rectangular top necks down into the concentrate draw-off at the near face.
rings=[[(x,y,z) for x,y in [(a,c),(b,c),(b,d),(a,d)]] for a,b,c,d,z in
       [(-1.74,-.94,-1.40,-.88,-.009),(xa,xb,ya,yb,.30)]]
for k in range(4):
    n=(k+1)%4
    slab('Hutch hopper cheek',[rings[0][k],rings[0][n],rings[1][n],rings[1][k]],(0,0,-.018),cast)
# Front wall has a framed opening through which the underflow exits.
for l,r in ((xa,-1.72),(-.96,xb)):
    block('Front skirt',l,r,ya-.038,ya+.01,.12,.36,steel)
block('Front riveted water jacket',xa,xb,ya-.044,ya+.006,.34,.82,steel)
block('Back water jacket',xa,xb,yb-.024,yb+.034,.29,.82,steel)
for x,y0,y1,top in [(xa,ya,.47,.82),(xa,.47,1.54,.63),(xa,1.54,yb,.82),(xb,ya,-.97,.82),(xb,-.97,.07,.637),(xb,.07,yb,.82)]:
    block('Hutch end plate',x-.019,x+.019,y0,y1,.29,top,steel)
    block('Folded rim across end',x-.045,x+.045,y0,y1,top-.012,top+.015,bright)
for y in (ya,yb):
    box('Top flange',((xa+xb)/2,y,.815),(xb-xa+.076,.106,.04),cast,.006)
    for x in [xa+.08+i*.24 for i in range(20)]:
        rod('Hot rivet in top angle',(x,y,.832),(x,y,.851),.026,bright,12)
    sign=-1 if y==ya else 1
    for i in range(21):
        x=xa+.069+i*.229
        for z in (.385,.742):
            rod('Hot rivet in lap seam',(x,y+sign*.041,z),(x,y+sign*.057,z),.021,cast,12)
    for x in (xa+.075,-2.04,-.43,xb-.075):
        box('Vertical angle cleat',(x,y+sign*.047,.571),(.094,.028,.45),rust,.004)
        for z in (.391,.555,.735):pin('Cleat bolt',(x,y+sign*.061,z),(0,sign,0),.017)
plate('GRAVITY JIG   /   No. 1',-2.72,ya-.064,.58,1.48)
# Individual perforations are part of the screen mesh; the forward strip emerges above water.
def screen_panel(x0,x1,y0,y1):
    vs=[];fs=[];nx=12;ny=22
    for j in range(ny):
        for i in range(nx):
            dx=(x1-x0)/nx;dy=(y1-y0)/ny
            x=x0+(i+.5)*dx;y=y0+(j+.5)*dy
            def zp(yy):return .574+max(0,-yy-.56)*.156
            end=len(vs);r=min(dx,dy)*.347
            for t in range(8):
                a=t*math.pi/4
                xx,yy=math.cos(a),math.sin(a)
                scale=.5/max(abs(xx),abs(yy))
                vx=x+dx*xx*scale;vy=y+dy*yy*scale
                vs.append((vx,vy,zp(vy)))
            for t in range(8):
                a=t*math.pi/4;vy=y+math.sin(a)*r
                vs.append((x+math.cos(a)*r,vy,zp(vy)-.002))
            for t in range(8):fs.append((end+t,end+(t+1)%8,end+8+(t+1)%8,end+8+t))
    mesh('Removable punched screen panel',vs,fs,bright)
for i in range(4):
    start=xa+.06+i*1.15
    screen_panel(start,start+1.128,ya+.048,.54 if i>=3 else yb-.07)
    box('Screen bearer',(start+.56,-.32,.546),(1.13,.055,.055),cast)
ripple('Dark water pulsing over screen',xa+.025,xb-.026,ya+.026,yb-.027,
       lambda x,y:.646+.003*math.sin(x*18+y*8+math.cos(y*4))+.0038*math.sin(math.hypot(x+.16,y-1.02)*20),water,80,58)
for j in range(720):
    x=rng.uniform(xa+.13,xb-.15);y=rng.uniform(ya+.13,yb-.13)
    if x>-.48 and y>.50:continue
    r=rng.uniform(.034,.098)
    z=.617+max(0,-y-.56)*.15+.043*math.exp(-((x+2.9)**2+(y-.83)**2)*1.2)+.019*math.sin(x*1.9+y*3.1)
    rubble('Sized mineral on jig screen',(x,y,z),(r*1.40,r,r*.77),rng.choice(ores+pebbles))

section('03 | Adjustable receiving tray and west bulk interface')
# The receiving end moves vertically in two pinned guides; the tongue rests in a slip saddle.
feed_front=-6.;feed_end=-3.41
inlet=empty('Port_sorted_ore_in')
inlet.location=(-6,1,1)
inlet['height_m']=1.;inlet['direction']='west';inlet['transport_class']='bulk'
inlet['lowering_m']=0.
inlet.id_properties_ui('lowering_m').update(min=0,max=.2,description='Lower to 0.20 m for a level-bench connection to Ore Sorter G1')
def follow_inlet(fcurve,expression):
    d=fcurve.driver
    var=d.variables.new();var.name='drop';var.targets[0].id=inlet;var.targets[0].data_path='["lowering_m"]'
    d.expression=expression
follow_inlet(inlet.driver_add('location',2),'1-drop')
def adjustable(obj):
    bpy.context.view_layer.update()
    obj.shape_key_add(name='1.00 m receiving lip')
    key=obj.shape_key_add(name='0.80 m receiving lip')
    dz=obj.matrix_world.to_3x3().inverted()@V((0,0,-.2))
    for v in key.data:
        fraction=max(0,min(1,(feed_end-(obj.matrix_world@v.co).x)/(feed_end-feed_front)))
        v.co+=dz*fraction
    follow_inlet(key.driver_add('value'),'drop/0.2')
def feed_height(x):return .701+(.999-.701)*(feed_end-x)/(feed_end-feed_front)
for piece in trough('Sliding feed tray',(feed_front,1,.999),(feed_end,1,.701),.70,.86,.139):adjustable(piece)
for x in (-5.81,-4.11):
    z=feed_height(x)
    for y in (.54,1.46):
        box('Feed jack foot',(x,y,.040),(.26,.28,.08),cast)
        box('Feed jack outer box',(x,y,(.08+z-.30)/2),(.10,.10,z-.38),cast)
        sleeve=box('Telescoping square screw housing',(x,y,z-.25),(.073,.073,.45),bright)
        adjustable(sleeve)
    cross=rod('Feed tray saddle pin',(x,.51,z-.046),(x,1.49,z-.046),.045,bright,18)
    adjustable(cross)
    for y in (.54,1.46):
        saddle=box('Travelling clevis',(x,y,z-.094),(.076,.08,.19),rust)
        adjustable(saddle)
for j in range(24):
    x=rng.uniform(-5.91,-3.59);y=rng.uniform(.82,1.19);r=rng.uniform(.033,.073)
    ob=rubble('Ore at transfer',(x,y,feed_height(x)+r*.38),(r*1.4,r,r*.75),rng.choice(ores))
    adjustable(ob)

section('04 | Plunger, bell crank and dry operator platform')
deck=.14
block('Standing platform',1.24,3.23,.41,2.61,deck-.125,deck,concrete,.024)
for x in (1.48,2.98):
    for y in (.68,2.30):
        masonry('Platform pier','X',y,x-.22,x+.22,-.55,deck-.125,.34,bricks,.23,.09)
for j in range(3):
    top=deck-(j+1)*.172
    block('Rear access step',1.55,2.94,2.61+j*.30,2.91+j*.30,-.55,top,concrete)
for j in range(9):
    box('Grooved nonslip tile',(2.18,.58+j*.224,deck+.008),(1.75,.208,.016),cast,.003)
# Bulkhead divides the side piston compartment from the separating bed. The low opening lets water pulse under the screen.
block('Plunger bay partition',-.49,1.08,.53,.571,.47,.85,steel)
block('Plunger bay return',-.49,-.45,.53,1.76,.47,.85,steel)
for y in (.76,1.43):
    box('Stand crossbeam',(.21,y,.848),(1.70,.12,.12),cast)
    girder('Pivot trestle',(.12,y,.89),(.50,y,1.34),.112,.105,steel)
    girder('Pivot trestle',(.92,y,.89),(.50,y,1.34),.112,.105,steel)
    box('Split pivot pillow block',(.50,y,1.323),(.23,.165,.16),rust,.02)
    pin('Pillow block oil cup',(.50,y,1.404),(0,0,1),.028)
pivot=V((.50,1.095,1.328));piston_x=-.08; short=.58;long=1.43;linklen=.335
rod('Through axle',(.50,.637,pivot.z),(.50,1.55,pivot.z),.056,bright,32)
for y in (.681,1.51):rod('Shaft collar',(.50,y-.02,pivot.z),(.50,y+.02,pivot.z),.078,cast,24)
def mount(obj,parent):obj.parent=parent;return obj
arm=empty('Animated walking lever');arm.location=pivot
group=arm
girder('Forged rectangular lever',(-short,0,0),(long-.15,0,0),.080,.089,steel)
rod('Turned ash handgrip',(long-.22,0,0),(long+.10,0,0),.041,wood,32,.007)
for x in (long-.216,long+.087):
    rod('Handle ferrule',(x,0,0),(x+.014,0,0),.044,brass,24)
rod('Lever pivot boss',(0,-.093,0),(0,.093,0),.111,steel,32)
rod('Short arm pin',(-short,-.101,0),(-short,.104,0),.054,bright,24)
group=None
linkage=empty('Animated pinned connecting link')
group=linkage
for y in (-.072,.072):
    girder('Forked link cheek',(0,y,0),(0,y,linklen),.044,.048,steel)
    for z in (0,linklen):
        rod('Link eye',(0,y-.023,z),(0,y+.023,z),.067,steel,24)
group=None
crosshead=empty('Animated translating crosshead')
group=crosshead
rod('Plunger piston rod',(0,0,-.49),(0,0,.02),.043,bright,32)
rod('Crosshead pin',(0,-.118,0),(0,.118,0),.049,bright,24)
rod('Submerged plunger disc',(0,0,-.50),(0,0,-.44),.239,cast,40)
group=None
# An open gland guides the translating rod concentrically.
def annulus(name,x,y,z,r_inner,r_outer,h,mat):
    vs=[];fs=[];n=40
    for rr,zz in [(r_inner,z),(r_outer,z),(r_outer,z+h),(r_inner,z+h)]:
        vs += [(x+rr*math.cos(i*math.tau/n),y+rr*math.sin(i*math.tau/n),zz) for i in range(n)]
    for j in range(4):
        for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i))
    mesh(name,vs,fs,mat,.002)
annulus('Open plunger cylinder',piston_x,pivot.y,.27,.25,.285,.47,steel)
annulus('Cylinder gland casting',piston_x,pivot.y,.74,.049,.295,.048,rust)
annulus('Polished rod guide',piston_x,pivot.y,.788,.046,.082,.029,brass)
for j in range(8):
    a=j*math.tau/8;pin('Head stud',(piston_x+.258*math.cos(a),pivot.y+.258*math.sin(a),.79),(0,0,1),.018)
shoulder=V((1.94,1.50,deck+1.36))
ranges=[];distances=[]
scene.frame_start=1;scene.frame_end=49
for frame in range(1,50):
    a=math.radians(11)*math.sin((frame-1)*math.tau/48)
    wrist=pivot+V((long*math.cos(a),0,long*math.sin(a)))
    upper=pivot-V((short*math.cos(a),0,short*math.sin(a)))
    lower=V((piston_x,pivot.y,upper.z-math.sqrt(linklen**2-(upper.x-piston_x)**2)))
    arm.rotation_euler.y=-a;arm.keyframe_insert(data_path='rotation_euler',frame=frame)
    linkage.location=lower;linkage.rotation_euler.y=math.atan2(upper.x-lower.x,upper.z-lower.z)
    linkage.keyframe_insert(data_path='location',frame=frame);linkage.keyframe_insert(data_path='rotation_euler',frame=frame)
    crosshead.location=lower;crosshead.keyframe_insert(data_path='location',frame=frame)
    ranges.append(wrist.z-deck-.016);distances.append((shoulder-wrist).length)
    assert lower.z>.817+.049 and abs((upper-lower).length-linklen)<1e-6
assert min(ranges)>.88 and max(ranges)<1.46 and max(distances)<.66
scene.frame_set(7)

section('05 | Underflow gate and concentrate skip')
cx=-1.34
block('Draw-off throat',cx-.38,cx+.38,-1.62,-1.36,.014,.246,cast)
trough('Concentrate slide',(cx,-1.58,.147),(cx,-2.97,-.14),.62,.49,.113)
for x in (cx-.365,cx+.365):
    box('Gate slide guide',(x,-1.61,.38),(.071,.058,.48),bright,.005)
box('Raised sluice blade',(cx,-1.61,.42),(.675,.04,.34),rust)
box('Gate lintel',(cx,-1.61,.65),(.84,.10,.077),cast)
rod('Rising gate spindle',(cx,-1.61,.48),(cx,-1.61,.92),.026,bright,20)
for j in range(13):
    rod('Spindle thread crest',(cx,-1.61,.63+j*.012),(cx,-1.61,.634+j*.012),.034,cast,16)
rod('Sliding T handle',(cx-.19,-1.61,.908),(cx+.19,-1.61,.908),.022,bright)
for y in (-2.13,-2.82):
    h=.147+(y+1.58)*.287/1.39
    box('Slide support',(cx,y,(-.55+h-.025)/2),(.16,.15,h+.525),steel)
for j in range(78):
    y=rng.uniform(-2.95,-1.64);x=cx+rng.uniform(-.202,.202)
    z=.147+(y+1.58)*.287/1.39
    r=rng.uniform(.018,.051)
    rubble('Dense draw-off grains',(x,y,z+r*.38),(r,r*.79,r*.69),rng.choice(ores))
def binwall(name,x,y,l,w,z0,z1,mat):
    bottom=[(x+sx*l*.41,y+sy*w*.41,z0) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    top=[(x+sx*l*.5,y+sy*w*.5,z1) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i in range(4):
        j=(i+1)%4
        side=mesh(name,[bottom[i],bottom[j],top[j],top[i]],[(0,1,2,3)],mat)
        side.modifiers.new('Plate gauge','SOLIDIFY').thickness=.022
        rod('Rolled skip rim',top[i],top[j],.018,bright)
    mesh('Skip bottom',bottom,[(0,1,2,3)],mat)
binwall('Removable collecting skip',cx,-3.35,1.52,1.17,-.493,-.196,steel)
for x in (cx-.79,cx+.79):
    line('Welded lifting loop',[(x,-3.52,-.25),(x,-3.49,-.13),(x,-3.43,-.10),(x,-3.34,-.10),(x,-3.29,-.13),(x,-3.27,-.25)],.018,bright)
ripple('Heaped bed of heavy concentrate',cx-.614,cx+.614,-3.79,-2.91,
       lambda x,y:-.399+.18*(1-max(abs(x-cx)/.65,abs(y+3.35)/.48)),ores[0],18,14)
for j in range(415):
    x=rng.uniform(-.61,.61);y=rng.uniform(-.43,.43)
    z=-.385+.186*(1-max(abs(x)/.65,abs(y)/.48))
    r=rng.uniform(.039,.078)
    rubble('Stock of wet concentrate',(cx+x,-3.35+y,z),(r*1.23,r,r*.72),rng.choice(ores))
plate('CONCENTRATE',cx,-1.64,.69,.76)
out=empty('Port_concentrate_out');out.location=(cx,-2.97,-.14)

section('06 | Overflow weir, supported launder and decant outlet')
cy=-.45
def launder_z(x):return .629-(x-1.10)*.115
trough('Tailings launder',(1.1,cy,launder_z(1.1)),(4.68,cy,launder_z(4.68)),1.06,.78,.142)
for x in (1.32,2.67,4.07):
    floor=launder_z(x)-.028
    box('Launder cross tie',(x,cy,floor-.034),(.087,1.17,.068),cast)
    for side in (-1,1):
        y=cy+side*.38
        box('Launder sole',(x,y,-.49),(.34,.34,.12),concrete,.014)
        box('Launder leg',(x,y,(floor-.068-.43)/2),(.077,.077,floor-.068+.43),steel)
        girder('Launder knee',(x,y,-.17),(x+.29,y,launder_z(x+.29)-.025),.048,.051,rust)
    plate('TAILINGS' if x==2.67 else '•',x,cy-.58,floor,.72 if x==2.67 else .12)
def stream_width(x):return .51-(x-1.10)*.14/3.58
vs=[];fs=[];nx=72;ny=18
for i in range(nx+1):
    x=1.077+i*(4.68-1.077)/nx
    for j in range(ny+1):
        y=cy+stream_width(x)*(j*2/ny-1)
        z=launder_z(x)+.023+.005*math.sin(x*17+y*14)+.003*math.sin(x*27-y*22)
        vs.append((x,y,z))
        k=len(vs)-1
        if i and j:fs.append((k-ny-2,k-1,k,k-ny-1))
stream=mesh('Sandy water over weir and down launder',vs,fs,slurry)
for f in stream.data.polygons:f.use_smooth=True
# Sample the lip, the detached sheet of water and the plunge pool at continuous heights.
vs=[];fs=[]
for i in range(22):
    t=i/21
    for j in range(32):
        v=j/31
        x=4.675+.18*t+.009*math.sin(v*68)*t
        y=cy+(v-.5)*(.73-.12*t)
        z=launder_z(4.68)+.023-.541*t*t+.003*math.cos(v*45)
        vs.append((x,y,z))
        k=len(vs)-1
        if i and j:fs.append((k-33,k-1,k,k-32))
cascade=mesh('Free sheet at launder lip',vs,fs,slurry)
for polygon in cascade.data.polygons:polygon.use_smooth=True
for j in range(13):
    y=cy+rng.uniform(-.31,.31); x0=rng.uniform(1.15,3.80)
    length=rng.uniform(.23,.68)
    line('Fine strake in the slurry',[(x0+length*i/8,y+.011*math.sin(i*.78+j),launder_z(x0+length*i/8)+.029) for i in range(9)],.0035,foam)
for y in (cy-.73,cy+.73):
    masonry('Settling forebay coping','X',y,4.28,5.99,-.55,-.057,.19,bricks,.255,.083)
masonry('Forebay inlet end','Y',4.38,cy-.635,cy+.635,-.55,-.057,.20,bricks,.255,.083)
for a,b in ((cy-.635,cy-.29),(cy+.29,cy+.635)):
    masonry('Forebay outlet jamb','Y',5.88,a,b,-.55,-.057,.20,bricks,.255,.083)
block('Forebay invert',4.37,5.98,cy-.68,cy+.68,-.55,-.476,concrete)
ripple('Tailings through outlet jambs',5.775,5.999,cy-.27,cy+.27,lambda x,y:-.284,slurry,5,8)
ripple('Tailings at boundary outlet',4.49,5.78,cy-.628,cy+.628,lambda x,y:-.278+.006*math.sin(30*math.hypot(x-4.85,y-cy)),slurry,32,24)
for j in range(19):
    y=cy+rng.uniform(-.29,.29);x=rng.uniform(4.84,5.10)
    line('Air at plunge pool',[(x,y,-.265),(x+.045,y+.014,-.265),(x+.074,y+.007,-.265)],.006,foam)
out=empty('Port_tailings_out');out.location=(6,cy,-.28)

section('07 | Water supply, pipe clips and isolation valve')
px=-2.34
# Service pipe runs along the rear of the masonry then up and over the tank.
line('Galvanised make-up pipe',[(px,3.99,-.37),(px,2.17,-.37),(px,2.10,-.345),(px,2.065,-.274),(px,2.065,1.05),
      (px,2.057,1.107),(px,2.022,1.152),(px,1.96,1.17),(px,1.45,1.17)],.044,zinc)
for z in (.09,.73):
    box('Riser bracket',(px,1.96,z),(.097,.28,.067),steel)
    rod('Riser clamping band',(px,2.065,z-.025),(px,2.065,z+.025),.057,cast)
for y in (3.51,2.77):
    box('Pipe saddle pad',(px,y,-.48),(.29,.25,.14),concrete)
    rod('Union on water line',(px,y-.043,-.37),(px,y+.043,-.37),.063,zinc)
rod('Gunmetal valve body',(px,1.38,1.17),(px,1.61,1.17),.075,brass,20)
rod('Tap stem',(px,1.49,1.17),(px,1.49,1.34),.025,bright)
rod('Tap handle',(px-.112,1.49,1.345),(px+.112,1.49,1.345),.022,brass)
line('Curved outlet spout',[(px,1.40,1.17),(px,1.30,1.17),(px,1.24,1.148),(px,1.22,1.092)],.039,zinc)
rod('Make-up water falling',(px,1.22,.644),(px,1.22,1.092),.021,water,14)
inwater=empty('Port_wash_water_in');inwater.location=(px,4,-.37)
# Gravel and removable pavements delineate the lower apron.
for j in range(9):
    for i in range(3):
        x=-5.49+i*.48;y=-3.66+j*.77
        block('Inspection path stone',x,x+.465,y,y+.747,-.004,.017+rng.uniform(-.005,.005),concrete,.014)
for j in range(250):
    x=rng.uniform(-5.91,5.91);y=rng.uniform(-3.88,3.88)
    if abs(x)<4.96 and abs(y)<2.9:continue
    r=rng.uniform(.021,.077)
    rubble('Scattered apron gravel',(x,y,-.545),(r*1.4,r,r*.53),rng.choice(pebbles))

# Append the exact approved model as a separate review instance.
with bpy.data.libraries.load(str(repo/'art_source/ore_sorter/ore_sorter_g1.blend'),link=False) as (src,dst):
    dst.collections=['Ore Sorter G1 | complete asset']
source=dst.collections[0]
review=collection('Review | installed Ore Sorter G1 on a 0.20 m plinth',scene)
coll=review
sorter=empty('Adjacent sorter instance');sorter.instance_type='COLLECTION';sorter.instance_collection=source
sorter.location=(-12,0,.20)
block('Adjacent sorter bench',-18,-6,-2,2,-.777,-.008,concrete,.004)
# The installed sorter includes a shallow foundation slab; the plinth supports its underside.
sorter_mouth=source.all_objects['Port_primary_ore_out']
bpy.context.view_layer.update()
def fit(offset):
    inlet['lowering_m']=offset;inlet.update_tag()
    sorter.location.z=.20-offset
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    actual=sorter.matrix_world @ sorter_mouth.matrix_world.translation
    mouth=inlet.evaluated_get(dg).matrix_world.translation
    assert (actual-mouth).length<.0001,(actual,mouth)
    liner=bpy.data.objects['Sliding feed tray | worn liner'].evaluated_get(dg)
    west=[(liner.matrix_world@v.co).z for v in liner.data.vertices if (liner.matrix_world@v.co).x < -5.99]
    assert abs(max(west)-mouth.z)<.002, (offset, min(west), max(west), mouth.z, liner.data.shape_keys)
    return [round(v,3) for v in mouth]
matches=[fit(.2),fit(0)]
section('08 | Interface and scale notes')
asset['receiving_height_range_m']=[.8,1.]
asset['handle_height_above_deck_m']=[round(min(ranges),3),round(max(ranges),3)]
asset['max_shoulder_to_grip_m']=round(max(distances),3)
scene.frame_set(7)
# Neutral site and lighting live outside the exportable asset.
studio=collection('Review | quarry light and cameras',scene);coll=studio
ground=surface('Site beyond plot',[(.105,.101,.084),(.183,.174,.144),(.242,.234,.197)],10)
block('Quarry bench outside installation',-100,100,-100,100,-.84,-.783,ground,0)
world=bpy.data.worlds.new('Open quarry morning');world.use_nodes=True;scene.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.53,.60,.65,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.43
light('Daylight',(-4,-7,12),3600,8,(1,.90,.79),(-1,0,.5))
light('Open sky',(8,0,8),2900,8,(.82,.90,1),(0,0,0))
light('Rim over water',(-2,7,7),1250,9,(1,.94,.81),(-1,0,.5))
hero=camera('Jig and both outlets',(-.17,-.01,.12),(5.4,-14,8.1),13.70)
wide=camera('Ore sorter handoff',(-5.95,.0,.43),(4.7,-22,15.1),26.8)
detail=camera('Hand lever and wet separation',(-1.1,.17,.48),(3.4,-8.2,5.45),8.95)
reverse=camera('Reach at operator landing',(1.05,.99,.61),(3.15,5.8,3.10),5.9)
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.55
scene.render.resolution_x=1500;scene.render.resolution_y=950;scene.render.resolution_percentage=100
views=[]
for i,(title,slug,cam,frame) in enumerate([('Working hand jig','whole',hero,7),('Connected sorter and outlets','connected',wide,7),('Draw-off and tailings weir','separation',detail,7),
                                         ('Operator side at top of stroke','lever-high',reverse,13),('Operator side at bottom of stroke','lever-low',reverse,37)]):
    sc=scene if i==0 else scene.copy()
    sc.name='%02d | %s'%(i+1,title);sc.camera=cam;sc.use_fake_user=True;sc.frame_set(frame)
    sc.render.filepath='//renders/concentrate-beneficiation-g1-'+slug+'.png';views.append((sc,frame))
bpy.context.window.scene=scene;scene.frame_set(7);bpy.context.view_layer.update()
bounds=[o.matrix_world@V(v) for o in asset.all_objects if o.type in ('MESH','CURVE','FONT') for v in o.bound_box]
xy=[(min(v[i] for v in bounds),max(v[i] for v in bounds)) for i in (0,1)]
assert all(abs(actual-expected)<.001 for pair,expect in zip(xy,[(-6,6),(-4,4)]) for actual,expected in zip(pair,expect)),xy
print('Checked plot, two handoff settings, operator deck heights and maximum reach:',xy,matches,asset['handle_height_above_deck_m'][:],max(distances),flush=True)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'concentrate-beneficiation-g1.blend'),compress=True)
for sc,frame in views:
    bpy.context.window.scene=sc;sc.frame_set(frame)
    bpy.ops.render.render(write_still=True,scene=sc.name)
