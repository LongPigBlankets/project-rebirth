"""TL4 Fuel Finishing & Recovery, layout B. Front at -Y, host at +X."""
from oil_services import *
from polymer_finish import union
from oil_distillation import jacket, skirt, crown, walk, switchback, manifold, pump_set, RACK

TANKS=(-13.14,-4.69)
RED='reactorRed'
REACTOR=(10.3,14.)
PRODUCT_RADIUS=.192
DRAIN_RADIUS=.108
FILTERS=(4.,6.95,9.9,12.85,15.8)

def cover(m,x,y,z,r):
    """Bolted access plate, facing the front aisle."""
    for d,t,k in ((.0,1,'gun'),(.12,.93,'brushed'),(.22,.68,'inox')):
        m.rod((x,y-d+.09,z),(x,y-d-.059,z),r*t,k,48)
    for i in range(12):
        a=tau*i/12
        u,h=x+r*.806*cos(a),z+r*.806*sin(a)
        m.rod((u,y-.157,h),(u,y-.239,h),r*.076,'graphite',6)

def recovery(m,advanced=False):
    m.group('Recovery containment and sumps')
    for v in (-18.15,10.65):
        m.box(-8.98,v,.11,17.5,.32,.93,'concrete',.04)
    for u in (-17.57,-.39):
        m.box(u,-3.75,.11,.32,28.52,.93,'concrete',.04)
        m.box(u+(.49 if u<-10 else -.49),-3.75,.11,.31,27.94,.04,'iron')
        for i in range(136):
            m.box(u+(.49 if u<-10 else -.49),-17.44+i*.202,.149,.32,.075,.028,'steel')
    r=3.54
    z=5.28
    for i,x in enumerate(TANKS):
        m.group(('Diesel','Naphtha')[i]+' settling vessel')
        # Rolled shells, welded longitudinal seams and shallow elliptical heads.
        m.rod((x,-14.43,z),(x,7.15,z),r,'jacket',96)
        for v,sign in ((-14.43,-1),(7.15,1)):
            profile=[(v+sign*1.88*sin(j*pi/36),r*cos(j*pi/36)) for j in range(18)]
            m.m.solid([[(x+rr*cos(a*tau/96),b,z+rr*sin(a*tau/96)) for a in range(96)] for b,rr in profile],'jacket')
            m.ring(x,v,z,r,.049,'steel','Y',72)
            m.rod((x,v+sign*1.76,z),(x,v+sign*2.04,z),.86,'brushed',48)
        cover(m,x,-16.49,z,.84)
        m.rod((x,-16.,4.29),(x,-16.57,4.29),.33,'steel',28)
        m.rod((x,-16.51,4.29),(x,-16.62,4.29),.39,'gun',32)
        for u in (-.84,.84):
            m.box(x+u,-16.14,z+1.02,.42,.35,.239,'graphite')
            m.box(x+u,-16.31,z+1.04,.335,.054,.131,'galv')
        for v in (-13.68,):
            m.cyl(x,v,8.74,.146,.57,'steel')
            collar(m,x,v,9.24,.225,'enamel',.083,8)
            dial(m,x,v,9.47,.224)
        for j in range(1,10):
            v=-14.43+2.158*j
            m.ring(x,v,z,r,.027,'brushed','Y',72)
        for j in range(8):
            a=j*tau/8
            m.rod((x+r*cos(a),-14.43,z+r*sin(a)),(x+r*cos(a),7.15,z+r*sin(a)),.027,'brushed',8)
        bands=((-10.87,) if i==0 else (-11.85,-9.93)) if advanced else (-11.67,4.44)
        for v in bands:
            m.rod((x,v-.67,z),(x,v+.67,z),r+.041,'peacock',96)
        for v in (-10.08,2.9):
            m.box(x,v,.11,6.13,1.34,.52,'concrete',.05)
            m.box(x,v,.63,5.82,1.03,.17,'steel')
            # Two nested arcs form a bearing saddle around the lower shell.
            m.m.solid([[(x+(r+off)*sin(a),v+s*.39,z-(r+off)*cos(a)) for off,s in
                         ((0,-1),(.25,-1),(.25,1),(0,1))] for a in [(j-16)*.064 for j in range(33)]],'gun')
            for dx in (-2.43,-1.23,0,1.23,2.43):
                m.box(x+dx,v,.8,.19,.68,z-.82-((r+.2)**2-dx**2)**.5,'steel')
                for s in SIDES:m.cyl(x+dx,v+s*.44,.79,.061,.108,'iron',6)
        for v in (-8.78,-2.45,3.2):
            m.cyl(x,v,8.74,.415,.57,'steel',36)
            collar(m,x,v,9.28,.589,'brushed',.16)
            m.cyl(x,v,9.36,.437,.05,'inox',36)
        if not advanced:
            # Each outlet crosses above the bund wall, then turns to its own filter pair.
            v=-20.42+i*1.18
            h=5.28-i*.81
            run(m,[(x,-16.43,4.29),(x,-17.25,4.29),(x,-17.25,h),(x,v,h),
                   (FILTERS[i*3],v,h),(FILTERS[i*3],v,3.44),(FILTERS[i*3],-24.68,3.44)],.224,'brushed')
            tee(m,x,-16.84,4.29,.292)
        run(m,[(x,7.95,4.11),(x,11.66,4.11),(x,11.66,.15)],.235,'steel')
        collar(m,x,11.66,.45,.319,'graphite',.147,8)
        run(m,[(x,-2.45,9.41),(x,-2.45,10.36),(x,7.46,10.36),(x,7.46,8.59)],.155,'inox')
        for v in (-1.3,1.49,5.6):
            m.box(x,v,8.75,.1,.102,1.5,'gun')
            m.ring(x,v,10.36,.177,.033,'steel','Y',20)
    m.group('Recovery galleries')
    # Raised walkway across the heads, with a gap to the centre spine.
    deck(m,-19.57,-4.04,-7.68,-6.39,9.36,'r')
    rail(m,(-18.22,-7.68,9.36),(-4.04,-7.68,9.36))
    deck(m,-9.53,-8.3,-6.39,6.68,9.36,'lrb')
    for a,b in ((-19.57,-9.53),(-8.3,-4.04)):
        rail(m,(a,-6.39,9.36),(b,-6.39,9.36))
    for x in (-18.41,-13.14,-4.69):
        for v in (-7.56,-6.51):
            m.box(x,v,8.76 if x>-17 else .11,.145,.15,.48 if x>-17 else 9.11,'gun')
    for v in (-6.61,-.26,6.39):
        m.box(-8.91,v,.11,.41,.43,.33,'concrete')
        m.box(-8.91,v,.44,.156,.141,8.78,'graphite')
        m.box(-8.91,v,9.07,1.24,.17,.161,'gun')
    # Half landing at the outside wall.
    for j in range(2):
        y=-22.67+j*8.04
        base=.11+4.625*j
        for x in (-19.5,-18.26):
            m.beam((x,y,base),(x,y+6.96,base+4.52),.16,.17,'steel')
            rail(m,(x,y,base+.1),(x,y+6.96,base+4.625))
        for t in range(25):
            m.box(-18.88,y+(t+.5)*.2784,base+(t+1)*.185-.066,1.25,.285,.066,'galv')
        if not j:
            deck(m,-19.55,-18.21,y+6.96,y+8.04,base+4.625,'lr')
            for x in (-19.48,-18.28):
                for v in (y+7.02,y+7.98):m.box(x,v,.11,.165,.162,4.49,'gun')
    if advanced:return
    # First landing opens on to the transverse bridge.
    for x in (-12.26,-8.57,-1.45):
        trestle(m,x,-20.42,5.06,1.17)
    for x in (-2.52,6.66):trestle(m,x,-19.24,4.25,1.12)


def compressor_train(m,advanced=False):
    m.group('Hydrogen recycle drive')
    y,z=-25.0,2.35
    plinth(m,-9.64,y,13.83,4.33)
    drive(m,-5.94,y,z,'fuelblue',4.77,1.54)
    m.box(-5.94,y,.49,4.52,2.21,.72,'graphite')
    m.box(-5.7,y,3.79,1.61,1.4,.64,'china',.068)
    m.box(-5.7,y,4.42,1.69,1.49,.107,'steel')
    for v in (-1.47,1.47):
        for j in range(18):
            m.box(-7.75+.213*j,y+v,1.81,.079,.18,1.06,'fuelblue')
    m.group('Barrel compressor')
    m.rod((-15.34,y,z),(-9.98,y,z),1.62,'china',64)
    for u in (-15.22,-14.89,-13.72,-12.21,-10.86,-10.11):
        m.rod((u-.099,y,z),(u+.099,y,z),1.706,'fuelblue',56)
        for j in range(16):
            a=j*tau/16
            m.rod((u-.15,y+1.648*cos(a),z+1.648*sin(a)),
                  (u+.157,y+1.648*cos(a),z+1.648*sin(a)),.063,'gun',6)
    for u in (-14.52,-10.8):
        m.box(u,y,.49,.72,2.85,1.07,'gun')
        for s in SIDES:
            m.box(u,y+s*1.48,.495,.83,.42,.17,'steel')
            m.cyl(u,y+s*1.52,.66,.09,.107,'iron',6)
    for u in (-14.62,-13.04,-11.62):
        m.rod((u,y-1.51,z),(u,y-1.76,z),.275,'gun',24)
        dial(m,u,y-1.78,z,.247)
        m.box(u,y-1.53,z-.62,.41,.254,.244,'steel')
    run(m,[(-13.91,y,3.82),(-13.91,y,5.32),(-13.91,y-1.65,5.32),
           (-11.66,y-1.65,5.32),(-11.66,y-1.65,4.08),(-11.66,y-1.17,3.37)],.119,'inox')
    for u in (-14.6,-12.84,-11.13):
        m.cyl(u,y,3.82,.162,.72,'brushed')
        collar(m,u,y,4.48,.241,'gun',.104,8)
        dial(m,u,y,4.66,.2)
    if not advanced:m.rod((-10.05,y,z),(-8.65,y,z),.348,'steel',32)
    for u in (-10.04,-8.31):m.ring(u,y,z,.67,.161,'gun','X',32)
    # Perforated yellow shell stays fixed over the turning coupling.
    for u in (-9.68,-8.59):
        for d in SIDES:
            m.box(u,y+d*.835,.49,.13,.132,1.86,'ochre')
    for j in range(21):
        a=j*pi/20
        m.rod((-9.7,y+.834*cos(a),z+.834*sin(a)),(-8.51,y+.834*cos(a),z+.834*sin(a)),.046,'yellow',8)
    for u in (-9.68,-9.32,-8.94,-8.59):
        for j in range(20):
            a=j*pi/20
            m.rod((u,y+.83*cos(a),z+.83*sin(a)),(u,y+.83*cos(a+pi/20),z+.83*sin(a+pi/20)),.048,'yellow',8)
    m.group('Compressor coupling',(-9.12,y,z))
    if advanced:
        m.rod((-10.05,y,z),(-8.53,y,z),.348,'brushed',40)
        m.rod((-9.51,y+.33,z),(-8.72,y+.33,z),.098,'yellow',10)
    for u in (-9.62,-8.72):
        m.rod((u-.054,y,z),(u+.054,y,z),.586,'steel',36)
    for j in range(8):
        a=j*tau/8
        m.rod((-9.62,y+.52*cos(a),z+.52*sin(a)),(-8.72,y+.52*cos(a),z+.52*sin(a)),.095,'brass')

RETURN_RADIUS=.408
RETURN_HEIGHT=7.65
DISCHARGE_HEIGHT=6.06

def nozzle(m,face,axis):
    """Bolted neck and tapered transition from vessel to insulated suction line."""
    p=Vector(face)
    n=Vector(axis).normalized()
    m.rod(p-n*.14,p+n*.24,.334,'brushed',40)
    union(m,p+n*.25,n,.326,12)
    m.rod(p+n*.39,p+n*.88,.326,'steel',40,RETURN_RADIUS)
    return p+n*.88

def hydrogen_loop(m):
    # One sweep between the two transitions. The old rack-end splice put
    # two different diameter end caps at right angles in the same position.
    m.group('Recycle suction flanges')
    start=nozzle(m,(-15.34,-25,2.35),(-1,0,0))
    normal=Vector((.5,-1,0)).normalized()
    stop=nozzle(m,Vector((1.59,14,RETURN_HEIGHT))+normal*2.16,normal)
    m.group('Hydrogen return')
    h=RETURN_HEIGHT
    run(m,[start,(-17.33,-25,2.35),(-17.33,-25,h),(-17.33,-21.87,h),
           (1.52,-21.87,h),(1.52,9.54,h),(3.82,9.54,h),stop],RETURN_RADIUS,'jacket')
    m.group('Hydrogen discharge')
    d=DISCHARGE_HEIGHT
    run(m,[(-10.52,-25,3.65),(-10.52,-25,d),(-10.52,-22.9,d),
           (2.41,-22.9,d),(2.41,8.249,d),(2.41,8.249,8.28),
           (9.22,8.249,8.28),(9.22,10.63,8.28)],.257,'inox')
    union(m,(-10.52,-25,4.34),(0,0,1),.257,10)
    union(m,(9.22,9.14,8.28),(0,1,0),.257,10)
    m.group('Hydrogen pipe shoes')
    for v in (-17.78,-12.39,-7.,-1.61,3.78):
        # Keep the high line above the gallery rail and off the adjacent riser.
        for x,height,r in ((1.52,h,RETURN_RADIUS),(2.41,d,.257)):
            m.box(x,v,5.25,.136,.207,height-r-5.36,'graphite')
            m.box(x,v,height-r-.11,r*1.52,.28,.12,'steel')

    m.box(1.52,8.03,5.23,.135,.19,h-RETURN_RADIUS-5.34,'graphite')
    m.box(1.52,8.03,h-RETURN_RADIUS-.11,.59,.28,.12,'steel')
    m.box(1.52,8.03,5.07,.87,.19,.16,'gun')
    for u in (-15.6,-9.09,-2.22):
        trestle(m,u,-21.87,h-RETURN_RADIUS,1.6)
        if u>-10:
            m.box(u,-22.39,5.65,.178,1.41,.157,'gun')
            m.box(u,-21.87,5.56,1.72,.16,.156,'steel')

def filters(m):
    m.group('Recovery filter train')
    plinth(m,9.9,-25.32,14.65,3.51)
    for j,x in enumerate(FILTERS):
        y=-25.38
        for s in SIDES:
            m.box(x+s*.66,y,.49,.14,1.27,.98,'graphite')
            m.box(x+s*.66,y,.5,.34,1.51,.12,'steel')
        m.oval(x,y,1.59,1.02,1.02,.59,'brushed',32)
        m.cyl(x,y,1.57,1.028,3.82,'brushed',56)
        for h in (1.68,4.87):
            m.cyl(x,y,h,1.044,.06,'steel',48)
        collar(m,x,y,5.43,1.16,'gun',.17,16)
        m.cyl(x,y,5.5,1.14,.123,'inox',48)
        for i in range(16):
            a=i*tau/16
            m.cyl(x+1.044*cos(a),y+1.044*sin(a),5.612,.066,.115,'graphite',6)
        m.ring(x,y,5.69,.21,.062,'gun','Y',18)
        for d in (-.46,.46):
            m.cyl(x+d,y,5.61,.065,.25,'steel',16)
            m.cyl(x+d,y,5.85,.11,.088,'iron',8)
        m.box(x+.44,y-1.077,3.9,.16,.343,.15,'brass')
        m.rod((x+.44,y-.98,3.9),(x+.44,y-1.24,3.9),.112,'steel')
        dial(m,x+.44,y-1.241,3.9,.159)
        m.box(x-.48,y-.945,4.65,.36,.237,.197,'iron')
        run(m,[(x,y-.81,2.07),(x,-27.15,2.07),(x,-27.15,1.37)],PRODUCT_RADIUS)
        m.rod((x,-27.09,2.07),(x,-27.58,2.07),.108,'brass')
        m.ring(x,-27.59,2.07,.37,.065,'railred','Y',20)
        for i in range(3):
            a=i*tau/3
            m.rod((x,-27.59,2.07),(x+.37*cos(a),-27.59,2.07+.37*sin(a)),.028,'gun')
        # Distinct sump drain below the outlet headers.
        run(m,[(x,y,1.16),(x,y,.81),(x,-23.9,.81)],DRAIN_RADIUS,'steel')
        if j not in (0,3):run(m,[(x,y+.89,3.44),(x,-22.63,3.44)],.162)
    for a,b in ((4.,9.9),(12.85,15.8)):
        run(m,[(a,-22.63,3.44),(b,-22.63,3.44)],.194)
        run(m,[(a,-27.15,1.37),(b,-27.15,1.37),(b+1.45,-27.15,1.37)],PRODUCT_RADIUS)
        for x in (a,b):
            m.box(x,-22.63,.11,.147,.156,3.14,'gun')
            m.box(x,-27.15,.11,.147,.156,1.09,'gun')
    run(m,[(4.,-23.9,.81),(17.31,-23.9,.81),(17.31,-21.67,.81),(17.31,-21.67,.16)],DRAIN_RADIUS,'iron')
    # Clean product take-offs join the process rack above the service aisle.
    for j,x in enumerate((11.35,17.25)):
        h=6.36+.76*j
        u=RACK[5-j]
        run(m,[(x,-27.15,1.37),(x,-27.15,h),(x,-21.41,h),(u,-21.41,h),(u,-16+j, h),(u,-16+j,5.46)],PRODUCT_RADIUS)
        trestle(m,x-.7,-21.41,h-PRODUCT_RADIUS,1.87)


def treatment(m):
    x,y=REACTOR
    r=4.48
    m.group('Hydrotreater and insulation')
    skirt(m,x,y,r,3.01)
    jacket(m,x,y,r,3.01,23.41,RED,[],'brushed')
    crown(m,x,y,r,23.41,1.82)
    for h in (4.61,10.12,15.71,21.27):
        m.cyl(x,y,h,r+.027,.113,'oxide',96)
    for i in range(4):
        h=6.86+5.58*i
        cover(m,x,y-r+.03,h,.526)
        m.rod((x-1.05,y-r+.15,h),(x-1.05,y-r-.32,h),.102,'gun')
        dial(m,x-1.05,y-r-.33,h,.148)
    for s in SIDES:
        m.ring(x+3*s,y,24.66,.354,.133,'steel','Y',24)
    switchback(m,REACTOR,r,4,'Hydrotreater access flights')
    m.group('High pressure separator')
    sx,sy=1.59,14.
    skirt(m,sx,sy,2.16,4.7)
    jacket(m,sx,sy,2.16,4.7,18.65,'brushed',[7.7,16.68],'enamel')
    crown(m,sx,sy,2.16,18.65,1.24)
    walk(m,sx,sy,2.16,9.18,ladder=True)
    cage(m,sx,sy-3.4,.11,9.18)
    for h in (2.2,5.4,8.4):m.box(sx,sy-2.71,h,.54,1.39,.118,'gun')
    cover(m,sx,sy-2.13,10.36,.48)
    # Insulated crown crossover, flange at each end.
    run(m,[(x,y,25.73),(x,y,29.09),(sx,y,29.09),
           (sx,sy,20.37)],.784,'jacket')
    for u,v,h in ((x,y,26.18),(sx,sy,20.86)):
        collar(m,u,v,h,.938,'steel',.18,24)
    m.group('Naphtha stabiliser')
    x,y=-14.15,21.51
    skirt(m,x,y,2.23,2.83)
    jacket(m,x,y,2.23,2.83,26.21,'jacket',[5.79,15.28,24.52],'enamel')
    crown(m,x,y,2.23,26.21,1.24)
    for j in range(4):
        h=5.87+j*6.12
        walk(m,x,y,2.23,h,ladder=True)
        cover(m,x+1.03,y-1.96,h+1.15,.316)
    cage(m,x,y-3.5,.11,24.23)
    for z in range(2,25,3):m.box(x,y-2.84,z,.55,1.45,.105,'gun')
    run(m,[(x,y,27.93),(x,y,30.29),(x+3.69,y,30.29),(x+3.69,y,8.98),
           (-8.18,y,8.98),(-8.18,y,7.07)],.358,'inox')
    for z in (4.98,11.11,17.23,23.35):
        m.box(x+2.89,y,z,1.83,.29,.128,'steel')
        collar(m,x+3.69,y,z,.435,'steel',.11,8)
    # Support the cooler on an open span. Intermediate posts would pierce
    # the dished ends of the two condensers directly under the fan deck.
    m.group('Elevated air cooler')
    frame(m,-9.37,-1.53,17.64,25.38,[4.95,11.12],ends=())
    for u in (-9.37,-1.53):
        for v,d in ((17.64,1),(25.38,-1)):
            for h in (4.95,11.12):
                m.beam((u,v,h-1.84),(u,v+d*1.55,h-.2),.152,.158,'steel')
    deck(m,-9.56,-1.34,17.41,25.61,11.09,'flr')
    for a,b in ((-9.56,-5.93),(-4.97,-1.34)):
        rail(m,(a,25.61,11.09),(b,25.61,11.09))
    cage(m,-5.45,25.77,.11,11.09,side=1)
    for u in (-7.37,-3.53):
        for v in (19.59,23.43):fan(m,u,v,11.98)
    m.group('Stabiliser condenser and reflux drum')
    for z in (2.63,6.83):
        drum(m,-5.45,y,z,1.361,6.28,'brushed',feet=False)
        for u in (-7.58,-3.32):
            m.rod((u-.251,y,z),(u+.251,y,z),1.389,'enamel',48)
            m.box(u,y,z-1.74,.44,2.37,1.03,'steel')
            m.box(u,y,z-1.88,.44,7.74,.165,'graphite')
            if z<4:
                for v in (y-3.8,y+3.8):
                    m.box(u,v,.11,.31,.37,.66,'gun')
    run(m,[(-4.87,y,8.01),(-4.87,y,10.31),(-4.87,19.88,10.31),(-4.87,19.88,11.12)],.222)
    run(m,[(-5.45,y,5.65),(-5.45,y,3.8)],.223)
    run(m,[(-8.65,y,2.63),(-10.01,y,2.63),(-10.01,y,4.12),(-12.01,y,4.12)],.159)
    run(m,[(-2.25,y,2.63),(1.59,y,2.63),(1.59,15.9,2.63)],.226)
    run(m,[(1.59,15.98,12.95),(1.59,20.19,12.95),(7.86,20.19,12.95),
           (7.86,20.19,3.71),(7.86,17.11,3.71)],.239,'steel')
    trestle(m,6.31,20.19,12.72,1.41)

def product_skids(m):
    for j,v in enumerate((-15.34,-8.24)):
        m.group(['Lubricant cooler','Kerosene exchanger'][j])
        drum(m,10.91,v,3.05,1.42,7.81,'brushed')
        for x in (8.27,13.55):
            m.rod((x-.319,v,3.05),(x+.319,v,3.05),1.45,'enamel',56)
            m.cyl(x,v,4.37,.209,.541,'steel',24)
            collar(m,x,v,4.81,.317,'gun',.12,8)
        run(m,[(7.11,v,3.05),(6.25,v,3.05),(6.25,v,5.46),(RACK[5],v,5.46)],.18,'inox')
        run(m,[(15.05,v,3.05),(16.31,v,3.05),(16.31,v,.114)],.211,'steel')
        tee(m,16.31,v,1.14,.24)
        pump_set(m,11.1,v-2.83,'enamel',j)
        m.group('Exchanger feed and return')
        run(m,[(10.14,v-2.83,1.61),(10.14,v-2.83,4.94),(13.55,v-2.83,4.94),
               (13.55,v,4.94),(13.55,v,4.68)],.159,'brushed')
    run(m,[(8.27,-15.34,4.81),(8.27,-15.34,6.21),(8.27,-8.24,6.21),(8.27,-8.24,4.81)],.213,'inox')
    trestle(m,8.27,-12.37,6.,1.62)

def pipe_bridge(m):
    manifold(m,gas_height=DISCHARGE_HEIGHT)
    m.group('Process pipe bridge')
    for v in (-17.78,-12.39,-7.,-1.61,3.78,9.17):
        trestle(m,2.75,v,5.25,5.2)
    deck(m,.07,1.25,-18.13,9.65,5.264,'lrb')
    for u in (.111,1.19,5.21):m.box(u,-4.26,4.89,.16,27.84,.209,'gun')
    cage(m,.66,-18.24,.11,5.26)
    for i in range(2,len(RACK)):
        u=RACK[i]
        k=['inox','brushed','steel','galv','inox','brushed'][i]
        v=8.93-i*.681
        if i in (2,3):
            w=-12.93 if i==2 else -5.56
            h=12.28 if i==2 else 11.46
            path=[(u,-13.45-i, .13),(u,-13.45-i,5.46),(u,v,5.46),(u,v,h),(w,v,h)]
            if i==2:path.extend([(w,14.11,h),(w,14.11,14.64),(w,19.94,14.64)])
            else:path.extend([(w,v,8.61)])
        else:
            path=[(u,-12-i+1,5.46),(u,v,5.46),(u,v,3.04),(9.41+i*.521,v,3.04),(9.41+i*.521,10.31,3.04)]
        run(m,path,PRODUCT_RADIUS,k)
    for x in (-8.96,-.13,1.54):
        m.box(x,7.564,10.77,.155,.168,1.323,'gun')
        if x>-8:
            m.box(x,7.21,11.13,.122,1.07,.141,'steel')
        m.box(x,7.57,12.,.122,.57,.128,'steel')
        m.box(x,7.56,.11,.169,.167,10.71,'graphite')
    m.box(-12.93,13.47,.11,.263,.237,11.99,'graphite')
    m.box(-12.93,13.46,11.87,.343,1.04,.219,'gun')
    # Rear trunnions and the compressor-side support under the recycle run.
    trestle(m,6.91,8.249,8.025,1.18)
    for u in (11.35,17.25):
        m.box(u,-23.55,.11,.193,.173,(6.36 if u==11.35 else 7.12)-PRODUCT_RADIUS-.11,'graphite')
        m.box(u,-23.55,.11,.529,.48,.352,'concrete')

def fuel_finishing_recovery(m):
    palette.update(reactorRed='8F3628')
    metals.add(RED)
    recovery(m)
    compressor_train(m)
    hydrogen_loop(m)
    filters(m)
    treatment(m)
    product_skids(m)
    pipe_bridge(m)
