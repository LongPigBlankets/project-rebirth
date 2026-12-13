"""Build the standalone 3 x 2 x 2 metre Survey and Assay G1 review asset."""
import ast
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
rng=random.Random(818)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'

def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','setup finish mesh box loft line rod')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
timbers=[]
for axis in range(3):
    stretch=[9,9,9];stretch[axis]=.48
    timbers.append(textured('Hewn oak | grain '+str(axis),[(.20,(.040,.029,.018)),(.37,(.11,.068,.034)),(.48,(.234,.158,.085)),(.58,(.14,.092,.051)),(.75,(.35,.267,.161))],stretch,3.4,dist=.008,distort=.7))
steel=surface('Worn black iron',[(.037,.040,.037),(.103,.101,.084),(.185,.123,.070)],7,.67,.48)
bright=surface('Drawn galvanised steel',[(.134,.141,.133),(.335,.337,.299),(.44,.406,.315)],9,.73,.48)
brass=surface('Patinated brass',[(.169,.113,.035),(.386,.263,.072),(.53,.405,.176)],6,.74,.39)
mortar=surface('Dark lime pointing',[(.105,.091,.073),(.204,.183,.150)])
concrete=surface('Worn concrete and grit',[(.168,.159,.131),(.334,.315,.26),(.423,.402,.353)],12)
brick=[surface('Handmade brick '+str(i),[(.138*k,.055*k,.030*k),(.324*k,.128*k,.065*k),(.384*k,.202*k,.113*k)],8) for i,k in enumerate((.76,.90,1,1.14,1.24))]
sheets=[textured('Patched galvanised sheet '+str(i),[(.19,(.091,.047,.028)),(.355,(.25,.11,.055)),(cut,(.263,.155,.095)),(cut+.05,(.160,.194,.188)),(.70,(.36,.389,.353)),(.85,(.48,.491,.438))],(1,2.3,1),4.0,.62,.58,dist=.005) for i,cut in enumerate((.44,.48,.40,.52,.46,.39))]
linen=surface('Flax sacking',[(.21,.151,.083),(.43,.331,.204),(.59,.489,.316)],9,axes=(3,3,1))
paper=material('Rag paper',(.73,.65,.48)); ink=material('Graphite',(.059,.056,.047))
earth=surface('Quarry yard fines',[(.156,.141,.110),(.30,.276,.215),(.384,.363,.298)],8)
group=None
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(mine/'mine-control-g2/build.py','masonry girder')
asset=collection('Survey and Assay G1 | sampling shelter',scene)
asset.asset_mark()
asset.asset_data.description='Standalone field bench for surveying nearby deposits. No gameplay sockets.'
asset['survey_radius_m']=50.0
asset.id_properties_ui('survey_radius_m').update(min=0.1,soft_max=60,description='Horizontal survey radius from placement centre, in metres')
asset['requires_mine_control']=False
def section(name):
    global coll
    coll=collection(name);asset.children.link(coll)
    return coll
def timber(n,p,d):
    return box(n,p,d,timbers[max(range(3),key=lambda i:d[i])],.007)
def pin(p,n,r=.011):
    p=Vector(p);n=Vector(n)
    rod('Iron carriage bolt',p,p+n*.006,r,bright,8,.001)
def text(n,s,p,size,m,front=False):
    data=bpy.data.curves.new(n,'FONT');data.body=s;data.size=size;data.align_x='CENTER';data.align_y='CENTER'
    ob=setup(bpy.data.objects.new(n,data),n,m);ob.location=p
    if front:ob.rotation_euler.x=math.pi/2
    return ob
def ring(n,center,r,wire,m):
    x,y,z=center
    return line(n,[(x+r*math.cos(i*math.tau/64),y+r*math.sin(i*math.tau/64),z) for i in range(64)],wire,m,True)
def spun(n,x,y,levels,m,count=48):
    rows=[[(x+r*math.cos(j*math.tau/count),y+r*math.sin(j*math.tau/count),z) for j in range(count)] for r,z in levels]
    ob=mesh(n,[v for row in rows for v in row],[(i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j) for i in range(len(rows)-1) for j in range(count)],m)
    for f in ob.data.polygons:f.use_smooth=True
    return ob

roof_pitch=math.atan(.096)+math.radians(6)
def roof_z(y):
    return 1.9875-math.tan(roof_pitch)*(y+1)

section('01 | Foundations and masonry')
box('Trowelled slab',(0,0,.025),(2.80,1.80,.05),concrete,.009)
box('Rear upstand',(0,.773,.18),(2.72,.175,.36),concrete,.013)
back_wall_top=roof_z(.771)-.255
masonry('Bonded brick back wall','X',.771,-1.33,1.33,.35,back_wall_top,.145,brick,.22,.081)
for s in (-1,1):
    box('Side sill',(s*1.293,.106,.147),(.142,1.38,.29),concrete,.010)
    masonry('Short brick return','Y',s*1.29,.30,.70,.29,min(1.47,back_wall_top),.118,brick,.20,.08)
    for y in (-.72,.70):
        box('Cast foot for timber standard',(s*1.30,y,.219),(.204,.215,.435),concrete,.016)
        post_top=roof_z(y)-.185
        timber('Square roof standard',(s*1.30,y,(post_top+.38)/2),(.124,.127,post_top-.38))
        for z in (.46,post_top-.065):
            box('Post strap',(s*1.3,y-.065,z),(.116,.010,.091),steel,.004)
            for dx in (-.033,.033):pin((s*1.30+dx,y-.071,z),(0,-1,0))
    for y in (-.72,.70):
        girder('Front and back knee brace',(s*1.30,y,roof_z(y)-.49),(s*.99,y,roof_z(y)-.17),.071,.087,timbers[2])
    girder('Side wind brace',(s*1.30,-.70,roof_z(-.70)-.49),(s*1.30,-.41,roof_z(-.41)-.08),.069,.072,timbers[2])
rear_post_top=roof_z(.865)-.042
for x in (-1.24,.03,1.24):
    timber('Rear framing post',(x,.865,(rear_post_top+.325)/2),(.086,.064,rear_post_top-.325))
for s in (-1,1):
    girder('Back diagonal timber',(s*1.22,.868,.43),(s*.11,.868,1.47),.077,.061,timbers[2])

roof=section('02 | Lift-off roof and miners lamp')
for y in (-.72,.70):
    timber('Wall plate',(0,y,roof_z(y)-.116),(2.722,.13,.138))
for x in (-1.30,-.42,.42,1.30):
    girder('Roof rafter',(x,-.94,roof_z(-.94)-.053),(x,.94,roof_z(.94)-.053),.074,.073,timbers[2])
for y in (-.90,-.03,.90):
    timber('Roof purlin',(0,y,roof_z(y)-.023),(2.93,.058,.041))
# The first and last crests set the exact finished envelope. Corrugations drain to the rear.
for j in range(6):
    verts=[];quads=[];x0=-1.5+j*.5
    for k in range(81):
        u=k/80;h=.0125*math.cos(math.tau*8*u)
        for y in (-1,1):
            verts.append((x0+u*.5,y,roof_z(y)+h))
        if k:quads.append((2*k-2,2*k,2*k+1,2*k-1))
    # Shear the eaves and outer edges vertically at the envelope line.
    n=len(verts)
    skin=quads+[tuple(v+n for v in reversed(q)) for q in quads]
    perimeter=list(range(0,n,2))+list(range(n-1,0,-2))
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        skin.append((b,a,a+n,b+n))
    sh=mesh('Corrugated roofing sheet',verts+[(x,y,z-.002) for x,y,z in verts],skin,sheets[j])
    for face in list(sh.data.polygons)[:len(quads)*2]:face.use_smooth=True
    for y in (-.90,.90):
        for k in (1,5):pin((x0+k*.0625,y,roof_z(y)+.0125),(0,0,1),.009)
# Top rear strip closes the gap beneath the low eave.
for j in range(20):
    x=-1.33+j*.133
    low=back_wall_top-.012;high=roof_z(.806)-.018
    box('Zinc back apron',(x+.0665,.806,(low+high)/2),(.133,.015,high-low),sheets[j%6],.002)
girder('Lamp mounting batten',(-.42,-.19,roof_z(-.19)-.066),(.42,-.19,roof_z(-.19)-.066),.042,.046,timbers[2])
box('Ceiling rose',(-.03,-.19,roof_z(-.19)-.092),(.070,.054,.012),steel,.003)
lamp_parts=set(roof.objects)
rod('Lamp hanger',(-.03,-.19,1.652),(-.03,-.19,roof_z(-.19)-.093),.009,steel)
spun('Enamel pendant shade',-.03,-.19,[(.031,1.748),(.042,1.731),(.052,1.684),(.124,1.635),(.148,1.621),(.148,1.614),(.039,1.649)],steel)
amber=material('Warm lamp diffuser',(.89,.56,.19),.32)
bs=amber.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(1,.51,.13,1);bs.inputs['Emission Strength'].default_value=2.8
spun('Amber globe',-.03,-.19,[(.012,1.504),(.041,1.523),(.049,1.571),(.036,1.627)],amber)
for j in range(6):
    a=j*math.tau/6
    line('Bulb guard',[(-.03+r*math.cos(a),-.19+r*math.sin(a),z) for r,z in ((.048,1.628),(.059,1.57),(.049,1.518),(.020,1.496))],.0035,brass)
ring('Guard hoop',(-.03,-.19,1.526),.052,.004,brass)
for ob in set(roof.objects)-lamp_parts:
    if ob.name!='Lamp hanger':ob.location.z-=.075
section('03 | Workbench and undercounter storage')
for x in (-1.18,-.385,.419,1.18):
    for y in (-.518,.52):
        timber('Bench leg',(x,y,.443),(.072,.069,.79))
for y in (-.515,.52):
    for z in (.18,.786):timber('Bench apron',(0,y,z),(2.46,.063,.085))
for j in range(6):
    timber('Worktop plank',(0,-.52+j*.197,.836),(2.50,.192,.057))
    timber('Storage shelf plank',(0,-.499+j*.193,.199),(2.46,.184,.043))
for x in (-1.17,-.39,.42,1.17):
    for y in (-.56,.40):pin((x,y,.865),(0,0,1),.008)
box('Iron-bound specimen chest',(-.80,-.05,.411),(.57,.60,.382),steel,.021)
box('Chest lid',(-.80,-.05,.614),(.592,.61,.056),steel,.014)
for x in (-1.025,-.575):
    box('Chest corner strap',(x,-.355,.424),(.035,.013,.382),bright,.002)
box('Chest hasp',(-.80,-.369,.552),(.066,.016,.107),brass,.004)
for side in (-1,1):
    for j in range(3):
        timber('Slatted archive crate',(0,side*.222-.03,.26+j*.10),(.54,.028,.089))
        timber('Crate side rail',(side*.266,-.035,.26+j*.10),(.025,.39,.089))
for x in (-.234,.234):
    timber('Crate corner', (x,-.269,.375),(.044,.035,.317))
spun('Galvanised pail',.55,-.21,[(.108,.223),(.139,.496),(.146,.507),(.136,.509),(.102,.236),(.001,.236)],bright)
line('Pail bail',[(.55+.141*math.cos(i*math.pi/25),-.21,.481+.114*math.sin(i*math.pi/25)) for i in range(26)],.004,steel)

def sack(name,x,y,z,h,r):
    count=24;rows=[]
    for a,k in ((0,.72),(.045,.91),(.22,1),(.53,.86),(.74,.60),(.82,.24),(.90,.28),(1,.46)):
        row=[]
        for j in range(count):
            t=math.tau*j/count
            rr=r*k*(1+.081*math.cos(7*t+.6*a)+.058*math.sin(5*t+2*a))
            row.append((x+rr*math.cos(t)+a*.012,y+rr*math.sin(t)*.80,z+h*a+r*.026*math.cos(5*t)))
        rows.append(row)
    bag=loft(name,rows,linen)
    for f in list(bag.data.polygons)[2:]:f.use_smooth=True
    for dz in (0,.006):
        line('Bag neck twine',[(x+.010+r*.25*math.cos(j*math.tau/28),y+r*.20*math.sin(j*math.tau/28),z+h*.826+dz) for j in range(28)],.003,stitch,True)
stitch=material('Waxed linen cord',(.25,.18,.087))
sack('Stored canvas sack',.992,-.11,.228,.45,.154)

section('04 | Numbered specimen trays and incoming chips')
minerals=[surface(n,c,9,m,.68) for n,c,m in [
    ('Graphite',[(.035,.040,.042),(.128,.138,.135)],.45),
    ('Ironstone',[(.127,.049,.022),(.332,.148,.048)],.11),
    ('Quartz',[(.44,.436,.387),(.78,.76,.666)],.12),
    ('Limestone',[(.343,.298,.218),(.666,.602,.475)],0),
    ('Galena',[(.100,.107,.125),(.269,.286,.319)],.65),
    ('Copper-stained gangue',[(.081,.125,.091),(.251,.288,.173)],.13),
    ('Manganese ore',[(.059,.048,.042),(.164,.140,.133)],.21)]]
chips={m:([],[]) for m in minerals}
def chip(x,y,z,r,m):
    vs,fs=chips[m];idx=len(vs);count=rng.choice((5,6,7))
    a=rng.random()*math.tau; aspect=rng.uniform(.54,1.02);ht=r*rng.uniform(.55,1.18)
    for k in range(count):
        t=a+(k+rng.uniform(-.13,.13))*math.tau/count;rr=r*rng.uniform(.66,1.14)
        vx=rr*math.cos(t);vy=rr*aspect*math.sin(t)
        vs.extend([(x+vx*.65,y+vy*.65,z-r*.36),(x+vx,y+vy,z+ht*rng.uniform(.02,.39)),
                   (x+vx*rng.uniform(.35,.80),y+vy*.62,z+ht*rng.uniform(.48,1.0))])
    for k in range(count):
        i=idx+3*k;j=idx+3*((k+1)%count)
        fs.extend(((i,j,j+1,i+1),(i+1,j+1,j+2),(i+1,j+2,i+2)))
    fs.append(tuple(idx+3*k+2 for k in range(count)))
    fs.append(tuple(idx+3*k for k in reversed(range(count))))
def woodtray(x,y,z,w,d,h):
    timber('Tray floor',(x,y,z+.012),(w,d,.024))
    for s in (-1,1):
        timber('Tray lip',(x,y+s*(d/2-.010),z+h/2),(w,.020,h))
        timber('Tray rail',(x+s*(w/2-.010),y,z+h*.56),(.019,d,h*1.12))
rackx=-.677
for x in (-1.155,-.200):
    timber('Tiered rack standard',(x,.538,1.153),(.050,.082,.572))
    girder('Stepped rack cheek',(x,-.026,.888),(x,.532,1.429),.043,.052,timbers[2])
for row in range(3):
    y=.095+row*.157; z=.891+row*.175
    timber('Shelf ledger',(rackx,y,z-.015),(1.016,.259,.026))
    for col in range(4):
        num=row*4+col+1;x=rackx+(col-1.5)*.248
        woodtray(x,y,z,.243,.254,.060)
        for j in range(4):
            for i in range(4):
                chip(x+(i-1.5)*.047+rng.uniform(-.010,.010),y+(j-1.5)*.053+rng.uniform(-.012,.012),z+.046,.023+rng.random()*.011,minerals[(num-1 if rng.random()>.19 else num+1)%7])
        box('Specimen number plate',(x,y-.129,z+.037),(.115,.005,.048),paper,.002)
        text('Tray number',f'{num:02}',(x,y-.132,z+.036),.036,ink,True)
for y in (-.449,-.179):
    box('Lip of receiving tray',(-.79,y,.898),(.54,.016,.050),bright,.003)
for x in (-1.053,-.527):
    box('Side of receiving tray',(x,-.314,.898),(.016,.268,.052),bright,.003)
box('Galvanised sample pan',(-.79,-.314,.876),(.535,.275,.018),bright,.004)
for i in range(7):
    for j in range(4):
        chip(-.79+(i-3)*.068+rng.uniform(-.018,.018),-.317+(j-1.5)*.058+rng.uniform(-.009,.009),.899,.025+rng.random()*.013,rng.choice(minerals))
for mat,(vs,fs) in chips.items():
    mesh('Hand specimens | '+mat.name,vs,fs,mat)

section('05 | Assay tools and sample register')
# A two-pan bench balance with a knife edge, indicator, linked pan carriers and travel stops.
box('Balance base',(.235,.240,.891),(.505,.245,.053),steel,.009)
for x in (.03,.44):
    for y in (.15,.33):
        rod('Levelling foot',(x,y,.866),(x,y,.884),.021,brass,16)
rod('Knife-edge standard',(.235,.246,.91),(.235,.246,1.050),.038,steel,12)
box('Iron balance beam',(.235,.245,1.052),(.441,.043,.034),steel,.004)
box('Lower parallel linkage',(.235,.245,.975),(.426,.026,.020),brass,.003)
rod('Fulcrum pin',(.235,.212,1.052),(.235,.28,1.052),.020,brass,20)
for x in (.039,.431):
    rod('Pan carrier',(x,.245,.965),(x,.245,1.082),.013,bright)
    spun('Brass scale pan',x,.245,[(.010,1.079),(.050,1.084),(.096,1.105),(.112,1.130),(.112,1.136),(.103,1.133),(.085,1.108),(.042,1.091),(.001,1.091)],brass)
    for z in (.976,1.053):pin((x,.222,z),(0,-1,0),.010)
box('Graduated balance pointer card',(.235,.272,1.118),(.09,.012,.077),paper,.002)
line('Balance pointer',[(.235,.217,1.053),(.235,.237,1.145)],.004,steel)
for k in range(-3,4):box('Scale graduation',(.235+.011*k,.265,1.133),(.0015,.001,.013 if k%2==0 else .009),ink,0)
# Survey ledger open to a hand-plotted cross section; contour lines and notes also read from above.
px=.042;py=-.36
box('Field board',(px,py,.877),(.40,.285,.020),timbers[0],.004)
box('Assay log sheet',(px,py,.889),(.357,.254,.004),paper,.001)
text('Log heading','FIELD  /  SECTION  B',(px,py+.085,.892),.021,ink)
for j in range(3):
    line('Pencilled strata',[(px-.147+k*.037,py-.032+.006*k+math.sin(k*.78+j*.33)*.014-j*.016,.892) for k in range(9)],.0013,ink)
for i in range(10):
    x=px-.125+i*.026; y=py-.046+.032*i/9+math.sin(i*.68)*.012
    line('Hatched rock bed',[(x,y,.8922),(x+.01,y+.012,.8922)],.0009,ink)
box('Spring clip',(px,py+.122,.901),(.103,.018,.012),bright,.003)
rod('Survey pencil',(.283,-.489,.873),(.299,-.265,.873),.006,brass,6)
ring('Brass lens body',(-.321,-.236,.881),.066,.009,brass)
lens=material('Hand lens glass',(.60,.70,.58),.13,.12)
lensbs=lens.node_tree.nodes['Principled BSDF'];lensbs.inputs['Transmission Weight'].default_value=.80
rod('Convex hand lens',(-.321,-.236,.877),(-.321,-.236,.883),.060,lens,48,0)
rod('Hand lens handle',(-.365,-.286,.88),(-.444,-.385,.88),.012,steel,16)
# Bench vice opens across the bench. The moving jaw is guided on the screw axis.
vx=.893;vy=-.309
box('Bolted vice foot',(vx,vy,.885),(.286,.192,.04),steel,.008)
for dx in (-.109,.109):
    for dy in (-.069,.069):pin((vx+dx,vy+dy,.907),(0,0,1))
box('Cast fixed jaw',(vx-.068,vy,.955),(.100,.124,.148),steel,.010)
box('Moving jaw',(vx+.072,vy,.981),(.051,.122,.087),steel,.006)
for x in (vx-.020,vx+.042):
    box('Replaceable jaw face',(x,vy,1.024),(.010,.139,.032),bright,.002)
rod('Vice screw',(vx-.106,vy,.951),(vx+.183,vy,.951),.016,bright,20)
for j in range(7):
    rod('Thread crest',(vx-.004+j*.008,vy,.951),(vx+j*.008,vy,.951),.020,steel,16,0)
rod('Sliding tommy bar',(vx+.164,vy-.092,.917),(vx+.164,vy+.091,.986),.006,bright,12)
# Raised shelf for tied bags and a drying rack for labelled specimens.
for x in (-.113,.554):
    timber('Bag shelf upright',(x,.518,1.10),(.032,.052,.465))
    girder('Bag shelf bracket',(x,.505,1.167),(x,.31,1.307),.029,.030,timbers[2])
timber('Bag shelf',(.220,.424,1.314),(.749,.253,.032))
for i in range(3):
    x=.020+i*.186; h=.183+i*.009
    sack('Tied seam sample',x,.440,1.337,h,.079)
    line('Label tie',[(x+.010,.424,1.337+h*.825),(x+.024,.387,1.337+h*.57)],.002,stitch)
    box('Calico bag label',(x+.024,.379,1.337+h*.51),(.044,.004,.039),paper,.001)
    text('Bag reference',f'B{i+1}',(x+.024,.376,1.337+h*.51),.019,ink,True)
for x in (.696,1.181):timber('Drying case jamb',(x,.324,1.098),(.034,.350,.467))
box('Drying case back',(.939,.494,1.106),(.485,.022,.48),timbers[0])
for j in range(5):
    box('Pull-out sieve',(.939,.318,.914+.074*j),(.444,.30,.019),bright,.003)
    timber('Shallow drawer front',(.939,.160,.930+.074*j),(.449,.024,.035))
    box('Drawer pull',(.939,.141,.929+.074*j),(.066,.014,.009),steel,.002)
for j in range(2):
    xs=.649+.30*j
    v=[]; f=[]
    for i in range(37):
        t=i/36; h=.009*math.cos(math.tau*5*t)
        for y in (.119,.537):v.append((xs+.30*t,y,1.328+.12*(y-.119)+h))
        if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
    ob=mesh('Corrugated sieve hood',v,f,sheets[j]);ob.modifiers.new('Gauge','SOLIDIFY').thickness=.003

# A review-only range ring reads the radius from the asset. It is hidden in all beauty renders.
overlay=collection('Review | editable survey radius',scene);coll=overlay
def cartographic(name,color):
    mat=material(name,color)
    tree=mat.node_tree
    emission=tree.nodes.new('ShaderNodeEmission');emission.inputs['Color'].default_value=(*color,1)
    tree.links.new(emission.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    return mat
map_base=cartographic('Plan | charcoal ground',(.064,.082,.071))
map_grid=cartographic('Plan | tile lines',(.109,.138,.118))
map_amber=cartographic('Plan | survey reach',(.94,.64,.22))
map_ink=cartographic('Plan | lettering',(.85,.84,.69))
box('Coverage map ground',(0,0,-.012),(180,180,.018),map_base,0)
for k in range(-84,85,2):
    line('Two-metre grid',[(k,-60,.004),(k,60,.004)],.026,map_grid)
    line('Two-metre grid',[(-84,k,.004),(84,k,.004)],.026,map_grid)
coords=[(math.cos(i*math.tau/160),math.sin(i*math.tau/160),0) for i in range(160)]
ring_ob=line('Horizontal survey boundary',coords,.004,map_amber,True)
ring_ob.location.z=.028
for axis in (0,1):
    drv=ring_ob.driver_add('scale',axis).driver;drv.type='AVERAGE'
    var=drv.variables.new();var.name='radius';var.type='SINGLE_PROP'
    target=var.targets[0];target.id_type='COLLECTION';target.id=asset;target.data_path='["survey_radius_m"]'
ring_ob.show_in_front=True
ray=line('Radius centreline',[(0,0,0),(1,0,0)],.003,map_amber)
ray.parent=ring_ob
text('Coverage label','50 m  SURVEY  RADIUS',(25,1.5,.039),1.7,map_ink)
line('Twenty metre scale bar',[(-72,-43,.04),(-72,-44,.04),(-52,-44,.04),(-52,-43,.04)],.12,map_ink)
text('Map scale','20 m  /  10 tiles',(-62,-47,.04),1.9,map_ink)
studio=collection('Review | gravel and studio lights',scene);coll=studio
box('Survey site gravel',(0,0,-.055),(65,65,.10),earth,.002)
world=bpy.data.worlds.new('Quarry daylight');world.use_nodes=True
bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.40,.372,.313,1);bg.inputs[1].default_value=.51;scene.world=world
for name,loc,power,size,color in [('Soft daylight',(-3,-3,4.8),410,4.1,(1,.93,.82)),('Sky fill',(3,-2,3.2),200,3.5,(.84,.91,1)),('Rear sunlight',(1.5,3.2,4.1),340,3.2,(1,.89,.74))]:
    light(name,loc,power,size,color,(0,0,.95))
ld=bpy.data.lights.new('Working lamp','POINT');ld.energy=5;ld.color=(1,.61,.28);ld.shadow_soft_size=.085
lamp=bpy.data.objects.new('Working lamp',ld);roof.objects.link(lamp);lamp.location=(-.03,-.22,1.405)
hero=camera('Open sampling bay',(0,.01,.97),(1.21,-5.4,1.01),3.98)
detail=camera('Bench tools and numbered samples',(0,.016,1.11),(.12,-4.4,2.38),2.94)
back=camera('Brick rear elevation',(0,0,1.00),(3.1,5.15,2.25),4.52)
side_cam=camera('Rearward roof fall',(0,0,1.02),(6,-.95,.52),3.61)
coverage=camera('Plan of survey reach',(0,0,0),(0,0,65),160);coverage.rotation_euler=(0,0,0)
scene.camera=hero
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
views=[(scene,'01 | Sampling shelter','front',hero),(scene.copy(),'02 | Worktop detail','bench',detail),(scene.copy(),'03 | Back and structure','rear',back),(scene.copy(),'04 | Survey radius','coverage',coverage),(scene.copy(),'05 | Roof profile','side',side_cam)]
for sc,name,slug,cam in views:
    sc.name=name;sc.use_fake_user=True;sc.camera=cam
    layer=sc.view_layers[0].layer_collection.children
    layer[overlay.name].exclude=slug!='coverage'
    if slug=='bench':layer[asset.name].children[roof.name].exclude=True
    sc.render.filepath='//renders/survey-and-assay-g1-'+slug+'.png'
bpy.context.window.scene=scene;bpy.context.view_layer.update()
from mathutils import Vector
verts=[ob.matrix_world@Vector(v.co) for ob in asset.all_objects if ob.type=='MESH' for v in ob.data.vertices]
mins=[min(v[k] for v in verts) for k in range(3)]
maxs=[max(v[k] for v in verts) for k in range(3)]
print('Asset bounds',mins,maxs,flush=True)
assert all(abs(a-b)<.0005 for a,b in zip(mins,[-1.5,-1,0]))
assert all(abs(a-b)<.0005 for a,b in zip(maxs,[1.5,1,2]))
assert not any(o.name.lower().startswith('port_') for o in asset.all_objects)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'survey-and-assay-g1.blend'),compress=True)
for sc,name,slug,cam in views:
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True,scene=sc.name)
