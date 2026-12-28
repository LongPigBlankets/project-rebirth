"""Fuel Finishing & Recovery. TL6. South forecourt is -Y, host manifold at +X."""
from oil_finishing import *
import oil_finishing as g1
from distillation_g2 import casing, manway, finishes as finish_panels
from oil_distillation import exchanger

REACTORS=(1.92,11.74)
ROW=19.42
FILTER_X=(6.94,10.22,13.50,16.78)
FILTER_Y=(-25.37,-20.52)
PUMP_Y=(-24.77,-21.56)
SILVER='bright316'
TEAL='petrol'
BLUE='blueDrive'

def finishes():
    finish_panels()
    for key,mat in matcache.items():
        if key.split(':')[0]==RED:
            bs=mat.node_tree.nodes['Principled BSDF']
            bs.inputs['Metallic'].default_value=.31
            bs.inputs['Roughness'].default_value=.35
            bs.inputs['Coat Weight'].default_value=.19

def valve(m,x,y,z,r=.17):
    # A small electric actuator on top of a flanged valve body.
    m.oval(x,y,z,r*1.53,r*1.53,r*1.38,'brushed',16)
    m.cyl(x,y,z+.12,.098,.315,'gun')
    casing(m,x,y,z+.41,.62,.42,.36,.092,BLUE,.027)
    m.box(x,y-.219,z+.52,.226,.022,.099,'mist')
    m.cyl(x,y,z+.77,.088,.052,'yellow',16)

def recovery(m):
    g1.recovery(m,True)
    for i,x in enumerate(TANKS):
        y=PUMP_Y[i]
        m.group('Closure and instruments '+str(i))
        # Segmented stainless bolting ring follows the elliptical tank head.
        for j in range(32):
            t=tau*j/32
            u=x+2.63*cos(t)
            z=5.28+2.63*sin(t)
            m.rod((u,-15.61,z),(u,-15.87,z),.081,'gun',6)
            m.rod((u,-15.87,z),(u,-15.92,z),.053,SILVER,6)
        m.ring(x,-15.69,5.28,2.63,.126,'brushed','Y',96)
        for v in ((-10.87,) if not i else (-11.85,-9.93)):
            for s in SIDES:
                m.rod((x,v+s*.75,5.28),(x,v+s*.69,5.28),3.581,SILVER,80)
        for v in (-8.78,3.2):
            m.cyl(x,v,9.4,.116,.25,'gun')
            casing(m,x,v,9.64,.65,.61,.386,.11,BLUE)
            m.cyl(x,v,10.02,.097,.06,'yellow')
        for v in (-15.11,6.37):
            for d in SIDES:
                m.box(x+3.14*d,v,.118,.56,.91,.052,'iron')
                for j in range(6):m.box(x+3.14*d,v-.36+j*.144,.17,.51,.041,.022,'steel')
        m.group('Recovery pump '+str(i))
        plinth(m,x-.71,y,6.83,2.54)
        casing(m,x-.71,y,.49,6.62,2.37,.24,.27,SILVER)
        casing(m,x-.71,y,.73,6.41,2.21,.173,.27,'graphite')
        z=1.89
        drive(m,x-2.35,y,z,BLUE,2.3,.837)
        casing(m,x-2.35,y,2.69,.81,.79,.34,.13,'panel')
        for u in (-3.1,-1.64,.29,1.36):
            m.box(x+u,y,.902,.41,1.69,.49,'gun',.062)
        for u,w,r,k in [(.04,.31,.51,'brushed'),(.29,1.46,.96,'panel'),
                        (.46,.58,1.01,'gun'),(1.39,1.61,1.02,SILVER),(1.61,1.86,.62,TEAL)]:
            m.rod((x+u,y,z),(x+w,y,z),r,k,48)
        m.rod((x+.81,y-.91,z),(x+.81,y-1.13,z),.312,'gun',28)
        dial(m,x+.81,y-1.13,z,.238)
        for u in (-1.02,-.1):
            for s in SIDES:m.cyl(x+u,y+s*.56,.9,.034,1.01,'gun',10)
            for j in range(16):
                a=j*pi/16
                b=a+pi/16
                m.rod((x+u,y+.56*cos(a),z+.56*sin(a)),(x+u,y+.56*cos(b),z+.56*sin(b)),.035,'yellow',8)
        for j in range(11):
            a=j*pi/10
            m.rod((x-1.02,y+.56*cos(a),z+.56*sin(a)),(x-.1,y+.56*cos(a),z+.56*sin(a)),.018,'gun',8)
        m.group('Pump coupling '+str(i),(x-.56,y,z))
        m.rod((x-1.26,y,z),(x+.22,y,z),.204,'steel',28)
        for u in (-.98,-.18):m.rod((x+u-.08,y,z),(x+u+.08,y,z),.412,TEAL,40)
        for j in range(7):
            a=j*tau/7
            m.rod((x-.99,y+.31*cos(a),z+.31*sin(a)),(x-.17,y+.31*cos(a),z+.31*sin(a)),.083,'yellow' if j==0 else SILVER,10)
        m.group('Drum outlet '+str(i))
        run(m,[(x,-16.49,4.29),(x,-19.35,4.29),(x+.89,-19.35,4.29),(x+.89,y,4.29),(x+.89,y,2.748)],.235,'brushed')
        collar(m,x+.89,y,3.12,.34,'steel',.12,12)
        valve(m,x,-17.6,4.29,.232)
        trestle(m,x,-18.89,4.055,1.44)
        m.group('Dirty fuel '+str(i))
        v=FILTER_Y[i]+1.47
        h=3.63 if i==0 else 3.14
        u=x+2.16
        run(m,[(x+1.73,y,z),(u,y,z),(u,y,h),(u,v,h),(FILTER_X[0],v,h)],.202,'inox')
        for a in ([-9.94,-1.14,4.82] if not i else [1.54,4.85]):
            trestle(m,a,v,h-.2,1.06)
        valve(m,3.58,v,h)
    # Local telemetry cabinets at the end of each skid.
    m.group('Drive cabinets')
    for x in (-9.53,-5.34):
        casing(m,x,-26.86,.11,3.42,1.46,.41,.25,'gun')
        casing(m,x,-26.86,.52,3.34,1.37,1.69,.24,'mist')
        casing(m,x,-26.86,2.21,3.21,1.33,.22,.23,TEAL)
        for d in SIDES:
            m.box(x+d*.72,-27.56,.69,1.29,.068,1.33,'panel',.04)
            m.box(x+d*.72,-27.61,1.44,.7,.052,.367,'graphite')
            m.box(x+d*.72,-27.65,1.51,.56,.025,.228,'enamel')
            for j in range(4):m.box(x+d*.72,-27.61,.84+j*.098,.84,.072,.041,'gun')
            run(m,[(x+d*.49,-26.26,.92),(x+d*.49,-26.02,.92),(x+d*.49,-26.02,.103)],.083,'gun')

def filters(m):
    for i,y in enumerate(FILTER_Y):
        m.group('Polishing bank '+str(i))
        h=3.63 if not i else 3.14
        casing(m,11.86,y,.11,12.89,3.84,.31,.29,'concrete')
        casing(m,11.86,y,.42,12.73,3.71,.14,.27,'gun')
        for x in FILTER_X:
            for d in SIDES:
                m.box(x+.72*d,y,.56,.18,1.21,1.01,'steel')
                m.box(x+.72*d,y,.55,.54,1.57,.14,'brushed')
            m.oval(x,y,1.74,1.06,1.06,.61,'inox',32)
            m.cyl(x,y,1.71,1.062,3.16,SILVER,56)
            for z in (1.79,4.51):
                m.cyl(x,y,z,1.079,.127,TEAL,48)
            collar(m,x,y,4.85,1.174,'gun',.18,16)
            m.cyl(x,y,4.94,1.144,.149,'bright316',48,1.027)
            for j in range(16):
                a=tau*j/16
                m.cyl(x+1.066*cos(a),y+1.066*sin(a),4.93,.054,.143,'steel',6)
            m.ring(x,y,5.16,.193,.054,'gun','Y',22)
            run(m,[(x,y+.94,h),(x,y+1.47,h)],.166,'steel')
            run(m,[(x,y-.89,2.19),(x,y-1.52,2.19),(x,y-1.52,1.51)],.152,SILVER)
            valve(m,x,y-1.52,2.19,.156)
            m.rod((x-.39,y-.92,3.55),(x-.39,y-1.2,3.55),.17,'steel',16)
            dial(m,x-.39,y-1.21,3.55,.163)
            run(m,[(x,y,1.22),(x,y,.86),(x,y+.94,.86)],.108,'gun')
        for v,z,r,k in ((y+1.47,h,.202,'inox'),(y-1.52,1.51,.167,'brushed'),(y+.94,.86,.108,'steel')):
            run(m,[(6.94,v,z),(16.78,v,z)],r,k)
            for x in FILTER_X:
                m.box(x+.44,v,.56,.15,.14,z-r-.56,'gun')
        m.group('Oil waste '+str(i))
        run(m,[(16.78,y+.94,.86),(18.83,y+.94,.86),(18.83,y+.94,.11)],.108,'steel')
        collar(m,18.83,y+.94,.27,.214,'gun',.118,8)
        m.group('Filtered outlet '+str(i))
        u=4.65-i*.56
        v=y-1.52
        # The two returns climb onto different rack lines in the service aisle.
        run(m,[(6.94,v,1.51),(u,v,1.51),(u,v,5.46),(u,-14.72+i*.89,5.46)],.167,'brushed')
    m.group('Filter gantry')
    for x in (5.49,18.27):
        for y in (-27.65,-18.19):
            m.box(x,y,.11,.59,.59,.36,'concrete',.06)
            m.box(x,y,.47,.192,.224,8.75,'graphite')
            m.box(x,y,1.1,.214,.251,.55,'yellow')
        m.box(x,-22.92,9.11,.265,9.49,.36,'gun')
        m.box(x,-22.92,9.47,.163,9.49,.077,'bright316')
    for y in (-23.19,-22.65):
        m.box(11.86,y,9.54,13.19,.24,.48,'ochre')
        m.box(11.86,y,9.99,13.24,.37,.094,'yellow')
    casing(m,13.5,-22.92,10.08,1.39,1.19,.56,.19,'gun')
    m.rod((12.93,-22.92,10.68),(14.07,-22.92,10.68),.289,BLUE,36)
    for u in (13.42,13.58):m.cyl(u,-22.92,7.84,.028,2.27,'steel')
    m.box(13.5,-22.92,7.53,.46,.25,.42,'yellow',.062)
    m.ring(13.5,-22.92,7.35,.162,.049,'gun','Y',24)


def treatment(m):
    r=3.43
    y=ROW
    # Preserve the five original access heights and add three 5 m beds.
    galleries=[5.69+j*5.58 for j in range(5)]+[33.01,38.01,43.01]
    shoulder=galleries[-1]+2.18
    header=shoulder+5.65
    for i,x in enumerate(REACTORS):
        m.group('Hydrotreater '+str(i))
        skirt(m,x,y,r,3.44)
        jacket(m,x,y,r,3.44,shoulder,RED,[],'brushed')
        crown(m,x,y,r,shoulder,1.86)
        for h in (3.44,9.47,20.63,31.63,41.63,shoulder-.33):
            m.cyl(x,y,h,r+.042,.241,SILVER,96)
            m.cyl(x,y,h+.25,r+.038,.066,'gun',96)
        for deck_z in galleries:
            h=deck_z+1.53
            manway(m,x,y,h,r,.424)
            dial(m,x-.77,y-r-.16,h+.14,.162)
            m.rod((x-.77,y-r-.16,h+.14),(x-.77,y-r+.19,h+.14),.079,'gun')
        # External instrument loops on each bed, with an independently valved tap.
        for deck_z in galleries[:-1]:
            h=deck_z+2.22
            u=x+(1 if i else -1)*2.13
            v=y-3.49
            run(m,[(u,y-2.41,h),(u,v,h),(u,v,h+1.77),(u,y-2.41,h+1.77)],.139,SILVER)
            collar(m,u,v,h+.57,.202,'steel',.143,8)
            casing(m,u,v,h+1.04,.41,.386,.48,.067,'mist')
        if not i:
            m.group('West access')
            for h in galleries:walk(m,x,y,r,h,bridge_side=1,ladder=h==galleries[-1])
    switchback(m,(REACTORS[1],y),r,len(galleries),'East access',bridge_level='all',landings=galleries)
    m.group('Reactor bridges')
    for h in galleries:
        # Raised crossing gallery at the top connects the outside edges of the two galleries.
        deck(m,6.34,7.31,y-.565,y+.565,h,'fb')
        if h==galleries[-1]:
            deck(m,1.34,12.32,y-5.79,y-4.5,h,'flr')
            rail(m,(3.14,y-4.53,h),(10.52,y-4.53,h))
            for u in (2.5,5.21,8.45,11.16):
                m.beam((u,y-5.65,h-.15),(u,y-2.19,h-2.23),.178,.21,'gun')
    # A single feed riser supplies the valve manifold. No reactor-to-reactor bypass.
    m.group('Overhead supply')
    for i,x in enumerate(REACTORS):
        run(m,[(x,y,shoulder+2.19),(x,y,header),(6.83,y,header)],.432,SILVER)
        collar(m,x,y,shoulder+2.79,.64,'gun',.142,16)
        u=x+(1 if i==0 else -1)*2.34
        union(m,(u,y,header),(1,0,0),.459,14)
        valve(m,u,y,header,.423)
        for v in (y-.63,y+.63):
            m.box(u,v,shoulder+.84,.12,.13,4.36,'steel')
            m.beam((u,v,shoulder+2.63),(x,v,shoulder+1.16),.124,.145,'steel')
        m.box(u,y,header-.64,.274,1.48,.218,'gun')
    m.oval(6.83,y,header,.551,.551,.551,'brushed',32)
    run(m,[(6.83,ROW,header),(6.83,25.58,header),(6.83,25.58,8.13),
           (6.83,-5.15,8.13),(10.33,-5.15,8.13),(10.33,-8.9,8.13),(10.33,-8.9,3.79)],.307,'jacket')
    union(m,(10.33,-8.9,5.88),(0,0,1),.334,10)
    for v in (-4.26,3.66,10.6,16.38,22.9):trestle(m,6.83,v,7.83,1.29)
    braces=[12.42,18.4,24.38,30.36,35.28,40.28,45.28,header-.56]
    frame(m,5.95,7.71,24.76,26.4,[6.4,*braces],ends=(0,1))
    for h in braces:
        collar(m,6.83,25.58,h,.426,'gun',.152,8)
        m.box(6.83,25.58,h-.1,1.94,.147,.151,'steel')
    # High pressure separator, product outlet and independent sour-water drain.
    x,y=12.27,7.69
    m.group('Gas separator')
    skirt(m,x,y,2.01,2.52)
    jacket(m,x,y,2.01,2.52,13.4,'brushed',[4.18,11.87],TEAL)
    crown(m,x,y,2.01,13.4,1.28)
    manway(m,x,y,8.58,2.01,.352)
    for h in (7.02,13.13):walk(m,x,y,2.01,h,ladder=True)
    cage(m,x,y-3.25,.11,13.13)
    for h in (2.36,5.46,9.99):m.box(x,y-2.63,h,.21,1.36,.124,'steel')
    for i,u in enumerate(REACTORS):
        m.group('Effluent '+str(i))
        v=9.2+i*.93
        h=9.65-i*.55
        if not i:run(m,[(u,16.19,h),(u,v,h),(9.42,v,h),(9.42,y,h),(10.45,y,h)],.259,'brushed')
        else:run(m,[(u,16.19,h),(u,9.44,h)],.259,'brushed')
        union(m,(u,14.1,h),(0,1,0),.274,12)
        valve(m,u,12.82,h,.251)
    m.group("Effluent 0")
    trestle(m,3.39,9.2,9.4,1.47)
    m.group('Sour water')
    run(m,[(12.27,5.77,3.24),(12.27,5.14,3.24),(14.83,5.14,3.24),(14.83,5.14,.15)],.154,'steel')
    collar(m,14.83,5.14,.27,.231,'gun',.12,8)
    valve(m,13.33,5.14,3.24)


def recycle(m):
    # Reuse the barrel and its guard with the shaft pivot on the translated axis.
    shift=Vector((20.85,16.1,0))
    g1.compressor_train(m,True)
    for key in ('Hydrogen recycle drive','Barrel compressor','Compressor coupling'):
        mesh=m.parts[key]
        mesh.vertices[:]=[Vector(p)+shift for p in mesh.vertices]
        if key in m.pivots:m.pivots[key]=Vector(m.pivots[key])+shift
    m.group('Hydrogen recycle drive')
    casing(m,14.91,-8.9,3.86,1.96,1.78,.67,.26,BLUE)
    casing(m,14.91,-8.9,4.53,1.88,1.69,.13,.21,SILVER)
    for j in range(5):
        m.box(14.91,-9.81,3.94+j*.084,1.22,.059,.046,'gun')
    m.group('Suction receiver')
    drum(m,12.,-14.13,2.61,1.534,8.57,SILVER)
    for x in (9.04,14.96):
        m.rod((x-.16,-14.13,2.61),(x+.16,-14.13,2.61),1.582,'steel',52)
        m.cyl(x,-14.13,4.07,.179,.35,'steel')
        dial(m,x,-14.28,4.51,.194)
    m.group('Suction elbow')
    run(m,[(7.,-14.13,2.61),(6.01,-14.13,2.61),(6.01,-11.03,2.61),
           (4.87,-11.03,2.61),(4.87,-8.9,2.35),(5.69,-8.9,2.35)],.326,'brushed')
    union(m,(5.22,-8.9,2.35),(1,0,0),.329,10)
    m.group('Hydrogen return')
    run(m,[(12.27,7.69,15.02),(12.27,7.69,16.89),(18.16,7.69,16.89),
           (18.16,7.69,7.4),(18.16,-14.13,7.4),(15.87,-14.13,7.4),(15.87,-14.13,3.99)],.364,'lagging')
    for v in (7.69,3.69,-3.63,-11.37,-13.84):
        trestle(m,18.16,v,7.04,1.21)
    for h in (9.31,12.64,15.38):
        collar(m,18.16,7.69,h,.456,'gun',.146,12)
    frame(m,17.4,18.92,6.91,8.47,[6.73,11.14,16.52])
    for z in (11.14,16.52):m.box(18.16,7.69,z-.16,1.69,.181,.16,'steel')
    union(m,(18.16,-11.76,7.4),(0,1,0),.369,12)


def product_deck(m):
    previous=set(m.parts)
    m.group('Naphtha stabiliser')
    x,y=-14.43,20.68
    skirt(m,x,y,2.47,3.14)
    jacket(m,x,y,2.47,3.14,28.29,'brushed',[6.97,17.99,26.37],TEAL)
    crown(m,x,y,2.47,28.29,1.43)
    for j in range(5):
        z=5.21+j*5.58
        walk(m,x,y,2.47,z,ladder=True)
        cover(m,x+1.15,y-2.18,z-1.32,.287)
    cage(m,x,y-3.71,.11,27.53)
    for z in range(2,27,3):m.box(x,y-3.04,z,.357,1.42,.135,'steel')
    m.group('Stabiliser overhead')
    run(m,[(x,y,30.1),(x,y,32.23),(-10.92,y,32.23),(-10.92,y,10.23),
           (-7.81,y,10.23),(-7.81,y,8.74)],.354,SILVER)
    for z in (11.22,15.47,21.39,26.01):
        collar(m,-10.92,y,z,.437,'gun',.104,10)
        m.box(-11.23,y,z-.11,1.85,.188,.182,'steel')
    m.group('Stabiliser reflux')
    for z in (3.13,7.53):
        drum(m,-6.39,20.68,z,1.374,5.76,SILVER,feet=False)
        for u in (-8.3,-4.48):
            m.rod((u-.2,y,z),(u+.2,y,z),1.405,TEAL,52)
            m.box(u,y,z-1.89,.41,2.3,1.29,'steel')
            m.box(u,y,z-2.09,.41,4.49,.2,'graphite')
            if z<4:
                for v in (18.52,22.84):m.box(u,v,.11,.39,.51,.96,'gun')
            else:
                for v in (18.52,22.84):m.box(u,v,1.04,.27,.253,4.41,'gun')
    run(m,[(-5.64,y,6.31),(-5.64,y,4.38)],.236,'inox')
    run(m,[(-9.88,y,3.13),(-10.81,y,3.13),(-10.81,y,4.18),(-12.21,y,4.18)],.183,'inox')
    run(m,[(-4.63,y,8.74),(-4.63,y,11.04),(-4.63,21.39,11.04),(-4.63,21.39,12.46)],.211,'brushed')
    m.group('Cooler deck')
    for i,v in enumerate((16.62,20.68,24.74)):
        h=11.92+1.57*i
        frame(m,-10.25,-2.46,v-1.94,v+1.94,[h-.81],ends=(),back=False)
        deck(m,-10.38,-2.34,v-1.99,v+2,h-.77,'flr')
        for u in (-8.3,-4.46):
            casing(m,u,v,h-1.57,3.72,3.67,.987,.29,'panel')
            casing(m,u,v,h-1.34,3.75,3.69,.27,.34,TEAL)
            m.cyl(u,v,h+.19,.19,.09,'steel')
            fan(m,u,v,h)
            m.group('Cooler deck')
        m.rod((-10.16,v,h-1.44),(-2.12,v,h-1.44),.184,'inox',20)
        run(m,[(-2.12,v,h-1.44),(-1.7,v,h-1.44),(-1.7,v,9.91)],.184,'inox')
    run(m,[(-1.7,16.62,9.91),(-1.7,26.63,9.91),(-1.7,26.63,.14)],.217,'steel')
    cage(m,-6.32,26.88,.11,14.29,side=1)
    m.group('Kerosene bundle')
    drum(m,-6.39,16.62,4.31,1.21,5.8,'gun')
    for j in range(32):
        t=j*tau/32
        v,h=16.62+1.19*cos(t),4.31+1.19*sin(t)
        m.rod((-9.19,v,h),(-3.59,v,h),.095,SILVER,10)
    for u in (-9.19,-3.59):
        m.rod((u-.105,16.62,4.31),(u+.105,16.62,4.31),1.35,'brushed',48)
    run(m,[(-8.25,16.62,5.46),(-8.25,16.62,10.59)],.216,'steel')
    m.group('Lubricant plate cooler')
    plinth(m,-6.39,24.74,6.28,2.58)
    for j in range(42):
        u=-8.84+j*.119
        casing(m,u,24.74,.51,.105,2.29,3.88,.044,SILVER if j%2 else 'steel',.015)
    for u in (-9.16,-3.68):
        casing(m,u,24.74,.49,.61,2.46,4.32,.152,TEAL)
    for v in (23.49,25.99):
        for h in (1.,2.66,4.22):
            m.rod((-9.65,v,h),(-3.22,v,h),.089,'brushed')
            m.rod((-3.41,v,h),(-3.2,v,h),.15,'gun',6)
    run(m,[(-9.42,24.74,3.46),(-9.84,24.74,3.46),(-9.84,24.74,13.67),(-8.86,24.74,13.67)],.161,'inox')

    # Offset the complete cooling train to leave access around the reactor skirts.
    shift=Vector((-1.44,0,0))
    for key in set(m.parts)-previous:
        mesh=m.parts[key]
        mesh.vertices[:]=[Vector(p)+shift for p in mesh.vertices]
        if key in m.pivots:m.pivots[key]=Vector(m.pivots[key])+shift

def services(m):
    manifold(m)
    for i in range(5):
        y=(i-2)*1.057
        valve(m,10.77,y,3.55+(i-2)*.38)
        m.rod((16.11,y,3.55),(16.39,y,3.55),.224,'brushed',32)
        m.rod((16.19,y,3.55),(16.31,y,3.55),.248,'gun',32)
    m.group('Pipe bridge')
    for v in (-16.6,-11.83,-6.11,-2.85,3.13,7.34):
        trestle(m,3.11,v,5.26,4.72)
    for u in (.76,5.46):
        m.box(u,-4.79,5.04,.204,25.24,.217,'gun')
    for x in RACK:
        m.box(x,-4.79,5.194,.077,25.24,.086,'steel')
    deck(m,.15,1.44,-17.04,7.57,5.26,'lrb')
    cage(m,.82,-17.23,.11,5.26)
    # Each service follows one continuous run to a machine. Upper pipes cross
    # the recovery yard while the lower rack clears the service-station risers.
    for i,u in enumerate(RACK):
        m.group('Rack '+str(i))
        if i>=4:
            path=[(u,-14.72+(5-i)*.89,5.46),(u,6.96,5.46)]
            if i==4:path.extend([(u,6.96,7.89),(1.92,6.96,7.89),(1.92,16.18,7.89)])
            else:path.extend([(u,6.96,3.56),(8.75,6.96,3.56),(8.75,7.72,3.56),(10.38,7.72,3.56)])
            m.cyl(u,path[0][1],5.23,.108,.23,'gun')
            m.rod((u,path[0][1]-.16,5.46),(u,path[0][1]+.16,5.46),.224,'steel',28)
        elif i==3:
            path=[(u,-15.61,.13),(u,-15.61,5.46),(u,4.19,5.46),(u,4.19,7.53),
                  (8.38,4.19,7.53),(8.38,12.24,7.53),(11.74,12.24,7.53),(11.74,16.18,7.53)]
        else:
            v,h=(5.85,6.31,11.11)[i],11.64+i*.89
            path=[(u,-15.61,.13),(u,-15.61,5.46),(u,v,5.46),(u,v,h)]
            if i==2:path.extend([(-14.7,v,h),(-14.7,18.82,h)])
            else:
                a,b,z=(-2.01,24.74,3.46) if i==1 else (-1.24,16.62,4.31)
                path.extend([(a,v,h),(a,11.9,h),(a,11.9,z),(a,b,z),(-5.14,b,z)])
        run(m,path,.185,('brushed','steel','inox',SILVER,'brushed','inox')[i])
        if i<4:collar(m,u,-15.61,.26,.235,'gun',.107,8)
    m.group('Overpass')
    # Cable tray beside the elevated pipe rack, with a separate support for both product lines.
    for x in (.24,.49):
        m.box(x,-4.72,5.72,.036,24.39,.14,'steel')
    for j in range(62):
        m.box(.365,-16.83+j*.396,5.73,.28,.066,.047,'gun')
    for j in range(3):
        m.rod((.282+j*.08,-16.92,5.81),(.282+j*.08,7.47,5.81),.033,'graphite',10)
    for y in (-16.76,-12.53,-8.3,-3.44,.81,4.7,7.32):
        m.box(.366,y,5.23,.078,.127,.515,'gun')
    for u,h in ((-1.24,11.64),(-2.01,12.53)):
        m.box(u,8.43,.11,.162,.18,h-.42,'graphite')
        m.box(u,8.43,h-.323,.447,.24,.157,'steel')
    for u in (-13.81,-8.91,-.14):
        m.box(u,11.11,.11,.176,.183,13.14,'graphite')
        m.box(u,11.11,13.12,.44,.36,.125,'steel')
    run(m,[(1.85,-9.68,5.46),(1.85,-9.68,6.73),(3.53,-9.68,6.73),(3.53,-9.68,5.46)],.139,'steel')
    valve(m,2.69,-9.68,6.73)
    m.group('Control cabinets')
    for y in (-12.97,-8.96):
        casing(m,2.86,y,.11,2.84,2.24,.41,.28,'gun')
        casing(m,2.86,y,.52,2.78,2.17,2.47,.36,'mist')
        casing(m,2.86,y,2.99,2.73,2.09,.28,.33,TEAL)
        for j in range(9):m.box(4.28,y,1.13+j*.12,.073,1.28,.044,'steel')

def build_equipment(m):
    palette.update(reactorRed='A43B2C',bright316='CFD6DA',mist='E0E7E3',petrol='116365',
                   blueDrive='226399',panel='9FAEB4',jacket='E6E0D0',lagging='D1D7D6',fuelblue='2A638A')
    metals.update((RED,SILVER,'mist',TEAL,BLUE,'panel','lagging'))
    recovery(m)
    filters(m)
    treatment(m)
    recycle(m)
    product_deck(m)
    services(m)
