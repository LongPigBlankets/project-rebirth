# The shaft owns the cage and guides. A removable starter windlass can serve the
# first landing; deeper installations take the rope at the same head sheave.
lift=collection('Shaft | starter cage and ore tram',*scenes);asset.children.link(lift)
coll=lift;group=None
red=surface('Oxide primer over salvage steel',[(.107,.041,.024),(.259,.077,.038),(.36,.155,.067)],6,.49,.57)
railmat=material('Polished rail treads',(.31,.30,.27),.41,.72)
band=material('Ore stream sage band',(.32,.39,.26),.57,.25)
wire=material('Greased load rope',(.061,.061,.054),.52,.60)
oremat=surface('Mixed run-of-mine charge',[(.12,.053,.027),(.31,.146,.066),(.43,.23,.12)],7)
cx=.57
def rails(name,a,b,z):
    for y in (-.24,.24):
        box(name+' foot',((a+b)/2,y,z-.052),(b-a,.080,.020),steel,.002)
        box(name+' web',((a+b)/2,y,z-.030),(b-a,.023,.040),steel,.002)
        box(name+' head',((a+b)/2,y,z-.008),(b-a,.048,.016),railmat,.002)
for z in (.8,floor_z):
    rails('Station rail',1.075,2.50,z)
    box('Cargo landing steel bed',(1.79,0,z-.09),(1.43,.86,.066),steel)
    for x in (1.40,2.18,2.43):
        for y in (-.33,.33):
            if z>0: girder('Deck-mounted siding stool',(x,y,.415 if x<2.29 else .094),(x,y,z-.12),.070,.067,steel)
            else: girder('Lower landing knee',(x,y,z-.37),(x-.20,y,z-.12),.068,.064,steel)
for y in (-.605,.605):
    box('Cage guide rail',(cx,y,-1.15),(.064,.042,6.1),railmat,.003)
    for z in (-4.0,-2.4,-.8,.5):
        girder('Guide to shaft set',(cx,y,z),(cx,math.copysign(1.07,y),z),.047,.057,steel)
    box('Portal door jamb',(1.40,y,floor_z+.70),(.12,.12,1.62),steel)
box('Underground cart drift lintel',(1.40,0,floor_z+1.54),(.14,1.35,.13),steel)
# Long rail and underdeck floor stay out of the cage sweep.
for y in (-.83,.83):
    box('Starter headframe sole',(cx,y,.82),(.66,.17,.085),red)
    for x in (cx-.25,cx+.25):
        girder('Headframe splayed leg',(x,y,.86),(cx,y*.49,2.90),.113,.098,red)
        girder('Sole bearing to collar',(x,y,.80),(x,math.copysign(1.075,y),.62),.103,.09,steel)
for x in (cx-.07,cx+.07):
    girder('Crown crosshead',(x,-.46,2.91),(x,.46,2.91),.084,.085,steel)
def drum_y(name,x,y,z,r,width,mat):
    return rod(name,(x,y-width/2,z),(x,y+width/2,z),r,mat,32,.003)
# Sheave rotates about X: rope runs north-south in its groove.
def drum_x(name,x,y,z,r,w,mat):
    return rod(name,(x-w/2,y,z),(x+w/2,y,z),r,mat,36,.003)
drum_x('Head sheave',cx,.14,3.035,.14,.072,railmat)
for x in (cx-.048,cx+.048):
    drum_x('Head sheave flange',x,.14,3.035,.152,.018,red)
rod('Head pin',(cx-.122,.14,3.035),(cx+.122,.14,3.035),.040,iron)
for x in (cx-.10,cx+.10): box('Sheave bearing',(x,.14,2.977),(.060,.124,.18),steel)
for x in (cx-.20,cx+.20):
    box('Hand-drum stand',(x,1.53,.85),(.087,.41,.86),red)
drum_x('First landing winding drum',cx,1.53,1.27,.149,.38,steel)
for x in (cx-.176,cx+.176):
    drum_x('Drum cheek',x,1.53,1.27,.184,.027,red)
for j in range(15): drum_x('Rope turn on drum',cx-.151+j*.021,1.53,1.27,.155,.015,wire)
drum_x('Winch gearing',cx+.243,1.53,1.27,.178,.06,iron)
drum_x('Pinion',cx+.243,1.38,1.09,.071,.06,steel)
girder('Hand crank',(cx+.29,1.38,1.09),(cx+.29,1.23,.96),.046,.03,red)
rod('Crank grip',(cx+.29,1.23,.96),(cx+.42,1.23,.96),.03,iron)
pts=[(cx,1.65,1.36),(cx,.253,3.12)]
for j in range(15):
    a=.66+(math.pi-.66)*j/14
    pts.append((cx,.14+.14*math.cos(a),3.035+.14*math.sin(a)))
line('Drum rope over sheave',pts,.012,wire)
cage=empty('Guided cage carrier');group=cage
box('Cage floor',(cx,0,-.09),(.984,.98,.068),steel)
rails('Cage wheel rail',.076,1.064,0)
for y in (-.48,.48):
    for x in (.118,1.015):
        box('Cage upright',(x,y,.51),(.041,.049,1.19),red,.004)
    box('Cage slinging beam',(cx,y,1.107),(.99,.063,.071),red)
    box('Cage side guard',(cx,y,.45),(.96,.028,.041),iron,.004)
    for z in (-.06,.96):
        box('Guide shoe',(cx,y*1.17,z),(.106,.079,.085),iron,.004)
    girder('Cage bridle',(cx,y,1.14),(cx,0,1.355),.034,.036,steel)
for frame,z in ((1,.8),(31,floor_z),(45,.8),(60,.8)):
    cage.location.z=z;cage.keyframe_insert(data_path='location',frame=frame)
group=None
# The drop line follows the carrier directly, including between keyed poses.
rope=rod('Variable hoist fall',(cx,0,3.035),(cx,0,2.035),.012,wire)
d=rope.driver_add('scale',2).driver;v=d.variables.new();v.name='level';v.targets[0].id=cage;v.targets[0].data_path='location.z'
d.expression='3.035-level-1.355'
cart=empty('Side-tipping mine tub');cart.parent=cage;group=cart
box('Cart chassis',(cx,0,.184),(.79,.50,.07),steel)
for x in (.295,.83):
    rod('Cart axle',(x,-.295,.098),(x,.295,.098),.026,iron)
    for y in (-.24,.24):
        drum_y('Mine wheel',x,y,.098,.098,.063,railmat)
        drum_y('Wheel flange',x,y-math.copysign(.036,y),.098,.108,.013,steel)
for x in (.22,.90):
    box('Tub rocking bearing',(x,-.13,.282),(.065,.35,.143),red)
binroot=empty('Tipper axle | pit hopper side');binroot.parent=cart
binroot.location=(cx,-.24,.32);group=binroot
for y in (-.265,.265):
    slab('Tram tub plate',[(-.32,y*.68,.00),(.32,y*.68,.00),(.405,y*1.32,.51),(-.405,y*1.32,.51)],(0,.014,0),red)
for x in (-1,1):
    slab('Tram tub end',[(x*.32,-.18,0),(x*.32,.18,0),(x*.405,.35,.51),(x*.405,-.35,.51)],(-x*.016,0,0),red)
box('Tub bottom',(0,0,0),(.66,.39,.033),steel)
for yy in (-.35,.35):box('Tub rolled rim',(0,yy,.513),(.83,.032,.037),iron,.003)
# Body is centred on the chassis; hinge is on the side nearest the pit hopper.
for ob in list(binroot.children): ob.location.y+=.24
for j in range(62):
    x=rng.uniform(-.30,.30);y=rng.uniform(-.21,.21);r=rng.uniform(.041,.083)
    ob=mesh('Mixed stone in tub',[(x+r,y+.24,.42),(x-r,y+.24,.432),(x,y+.24+r,.435),(x,y+.24-r,.43),(x,y+.24,.445+r)],[(0,2,4),(2,1,4),(1,3,4),(3,0,4)],oremat if j%4 else stone)
for frame,x in ((1,0),(31,0),(45,0),(56,2.93),(60,2.93)):
    cart.location.x=x;cart.keyframe_insert(data_path='location',frame=frame)
for frame,a in ((1,0),(56,0),(60,48)):
    binroot.rotation_euler.x=math.radians(a);binroot.keyframe_insert(data_path='rotation_euler',frame=frame)
group=None
out=empty('Port_goods_cart_out');out.location=(2.50,0,.80);out['kind']='out';out['carrier']='wheeled mine tub'
coll=core
