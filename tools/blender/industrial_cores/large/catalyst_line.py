"""Catalyst Preparation A2. Kiln on the west, liquid trains on the north deck."""
from oil_services import *
from catalyst_stock import can
from envelope import open_wall
palette.update(petrol='174851',ceramic='EEE0C8',firedoor='89372A',bone='F0E6D6')
metals.update(['petrol','ceramic','firedoor','bone'])
X=-13.86
H=5.08
R=2.26

def kiln(m):
    x=X
    def axle(a,b,r,k):
        m.rod((x,a,H),(x,b,H),r,k,80)
    m.group('Calciner / insulated casing')
    plinth(m,x,3,7.24,27.5)
    for s in SIDES:
        m.box(x+s*2.75,3,.494,.51,26.85,1.62,'graphite')
    def jacket(a,b,r,k):
        # Continuous shoulder bevels on all eight bolted heater sections
        profile=[(-r+.39,-2.99),(r-.39,-2.99),(r,-2.61),(r,1.68)]
        for side in (1,-1):
            for i in range(1,9):
                t=(i if side==1 else 8+i)*pi/16
                profile.append((side*(r-1.59)+1.59*cos(t),1.68+1.59*sin(t)))
        profile.extend([(-r,1.68),(-r,-2.61)])
        m.m.solid([[(x+u,y,H+h) for u,h in profile] for y in (b,a)],k)
    for i in range(8):
        y=-8.375+i*3.25
        jacket(y-1.6,y+1.6,3.21,'ceramic')
        jacket(y-1.673,y-1.57,3.283,'lagging')
        m.box(x,y-1.62,8.35,3.51,.135,.086,'lagging')
        for t in SIDES:
            for j in range(1,9):
                a=j*pi/16
                m.rot(x+t*(1.64+1.67*cos(a)),y-1.62,H+1.68+1.67*sin(a),.078,.135,.346,'lagging',(0,-t*a,0))
            for j in range(7):
                m.rod((x+t*3.27,y-1.62,2.52+j*.609),(x+t*3.346,y-1.62,2.52+j*.609),.046,'steel',6)
        for s in SIDES:
            m.box(x+s*3.21,y,2.18,.105,3.23,.13,'steel')
            m.box(x+s*3.27,y,4.24,.15,2.02,2.13,'gun',.08)
            m.box(x+s*3.39,y,4.35,.14,1.89,1.92,'firedoor',.084)
            for j in SIDES:
                m.box(x+s*3.484,y-.87,5.24+j*.66,.08,.32,.18,'iron')
                m.box(x+s*3.465,y+.74,5.26+j*.56,.084,.37,.081,'brass')
                for t in SIDES:
                    m.rod((x+s*3.438,y+t*.8,5.3+j*.86),(x+s*3.506,y+t*.8,5.3+j*.86),.054,'brushed',6)
            for t in (-1,0,1):m.box(x+s*3.47,y,4.73+t*.106,.046,.66,.05,'brake')
        m.box(x,y,8.35,3.14,.041,.047,'brushed')
    jacket(-10.2,-9.95,3.19,'lagging')
    axle(-10.34,-10.18,2.81,'brushed')
    axle(-10.47,-10.24,2.58,'iron')
    for i in range(36):
        t=i*tau/36
        m.rod((x+2.691*cos(t),-10.216,H+2.691*sin(t)),(x+2.691*cos(t),-10.41,H+2.691*sin(t)),.066,'gun',6)
    m.group('Calciner rotor',(x,0,H))
    axle(-19.66,16.2,R,'brushed')
    for y in (-18.71,-12.02):
        axle(y-.32,y+.32,R+.17,'steel')
        for s in SIDES:axle(y+s*.325,y+s*.385,R+.214,'iron')
    for y in (-17.5,-16,-14.5,-13):axle(y-.031,y+.031,R+.019,'galv')
    axle(-17.11,-16.38,2.47,'gun')
    for j in range(88):
        t=tau*j/88
        m.rot(x+2.509*cos(t),-16.745,H+2.509*sin(t),.13,.677,.088,'brushed',(0,-t,0))
    for j in range(6):
        t=j*tau/6
        m.rot(x+R*cos(t),-14.56,H+R*sin(t),.035,7.8,.044,'steel',(0,-t,0))
    m.group('Calciner / trunnions')
    for y in (-18.71,-12.02):
        plinth(m,x,y,6.75,2.01)
        for s in SIDES:
            u=x+s*1.92
            m.box(u,y,.494,2.25,1.86,1.23,'concrete',.1)
            m.box(u,y,1.724,2.1,1.76,.17,'iron')
            z=H-sqrt((R+.17+.79)**2-1.92**2)
            m.rod((u,y-.32,z),(u,y+.32,z),.79,'steel',48)
            for t in SIDES:
                m.box(u,y+t*.591,1.894,1.27,.39,z-1.894,'petrol')
                m.rod((u,y+t*.36,z),(u,y+t*.782,z),.511,'petrol',36)
                m.rod((u,y+t*.78,z),(u,y+t*.824,z),.281,'galv',24)
    m.group('Calciner / drive')
    u=x-3.01
    plinth(m,u,-16.7,2.27,4.88)
    m.box(u,-16.7,.494,1.9,4.51,2.84,'concrete',.14)
    m.box(u,-16.7,3.334,1.89,4.46,.19,'iron')
    m.box(u,-15.49,3.524,1.49,1.06,1.88,'petrol',.12)
    z=H-.52
    m.rod((u,-18.68,z),(u,-15.51,z),.216,'iron',32)
    m.rod((u,-16.99,z),(u,-16.5,z),.545,'gun',32)
    m.rod((u,-18.95,z),(u,-17.48,z),.722,'firedoor',36)
    m.box(u,-18.2,3.524,1.09,1.45,.48,'firedoor')
    for j in range(20):
        t=j*tau/20
        m.rod((u+.716*cos(t),-18.85,z+.716*sin(t)),(u+.716*cos(t),-17.56,z+.716*sin(t)),.046,'oxide',8)
    m.group('Calciner / outlet hood')
    # Stationary end hood sends product sideways into the first sizing deck.
    plinth(m,x,-21.32,5.37,3.03)
    for s in SIDES:m.box(x+s*1.6,-21.35,.494,.58,2.32,3.24,'graphite')
    axle(-22.54,-19.58,2.54,'lagging')
    axle(-22.75,-22.52,2.49,'brushed')
    axle(-22.8,-22.75,2.12,'iron')
    axle(-22.83,-22.8,1.84,'gun')
    axle(-22.86,-22.83,1.37,'graphite')
    for j in range(22):
        t=tau*j/22
        u=x+2.272*cos(t);z=H+2.272*sin(t)
        m.rod((u,-22.75,z),(u,-22.84,z),.073,'gun',6)
    for j in range(-6,7):
        w=sqrt(1.3**2-(j*.19)**2)
        m.box(x,-22.88,H+j*.19,2*w,.045,.048,'steel')
    for u in (-.6,0,.6):m.box(x+u,-22.91,H-1.19,.046,.067,2.38,'iron')
    m.beam((x+1.9,-21,4.64),(-8.28,-20.12,3.82),1.58,1.15,'brushed')
    for s in SIDES:
        m.beam((x+1.9,-21+s*.77,5.14),(-8.28,-20.12+s*.77,4.32),.117,.117,'steel')
    m.group('Calciner / inspection deck')
    for y in (-9, -3,3,9,15):
        frame(m,-19.26,-17.8,y-.4,y+.4,[4.02],ends=(),back=False)
    deck(m,-19.56,-17.63,-10.14,16.5,4.02,'lb')
    for i in range(21):
        a=-15.6+i*.26
        m.box(-18.59,a,.11+(i+1)*3.91/21-.09,1.89,.265,.09,'steel')
    for u in (-19.5,-17.68):
        m.beam((u,-15.73,.11),(u,-10.14,3.92),.13,.19,'iron')
        rail(m,(u,-15.73,.11),(u,-10.14,4.02))

def cyclones(m):
    m.group('Kiln / separator service platform')
    frame(m,-18.81,-8.64,17.4,23.26,[8.08,13.24])
    deck(m,-19.16,-8.4,17.08,18.89,13.24,'flr')
    cage(m,-15.31,17.02,4.02,13.24,side=-1)
    deck(m,-19.22,-14.7,16.5,17.08,4.02,'lr')
    for x in (-16,-11.22):
        m.group('Cyclone '+str(x))
        m.cyl(x,20.82,7.21,.32,6.32,'petrol',48,1.79)
        m.cyl(x,20.82,13.53,1.79,3.21,'petrol',48)
        for z in (13.61,16.66):collar(m,x,20.82,z,1.804,'gun',.156)
        m.cyl(x,20.82,16.74,1.79,.49,'enamel',48,.81)
        m.box(x,20.82,6.32,1.02,1,1.12,'gun',.08)
        for s in SIDES:m.box(x+s*1.69,20.82,13.01,.32,4.92,.38,'iron')
        run(m,[(x,20.82,6.76),(x,20.82,5.4),(x,16.38,5.4),(X,16.38,5.4)],.34,'gun')
        run(m,[(x,20.82,16.96),(x,20.82,19.04),(x,26.14,19.04)],.63,'inox')
        run(m,[(x-1.03,19.64,15.59),(x-1.03,16.28,15.59),(x-1.03,16.28,11.16),(x-1.03,14,11.16)],.58,'brushed')
    m.group('Kiln / extraction manifold')
    run(m,[(-17.03,14,11.16),(-12.25,14,11.16)],.58,'brushed')
    run(m,[(X,14,8.16),(X,14,11.16)],.816,'brushed')
    m.cyl(X,16.38,4.53,.91,1.55,'steel',32)
    run(m,[(-16,26.14,19.04),(-11.22,26.14,19.04)],.64)
    plinth(m,X,26.14,3.93,3.75)
    m.cyl(X,26.14,.494,1.61,4.36,'petrol',48,1.02)
    m.cyl(X,26.14,4.854,1.02,17.25,'brushed',56)
    for j in range(7):collar(m,X,26.14,5.88+j*2.68,1.043,'steel',.09)
    m.cyl(X,26.14,22.103,1.06,.07,'iron',48)
    m.ring(X,26.14,22.17,1.08,.065,'silver',n=48)
    m.box(X,24.72,1.13,1.38,.2,2.13,'gun',.097)
    for j in range(14):m.box(X,24.59,1.24+j*.134,1.18,.093,.062,'steel')

def press(m,x,i):
    y=10.8
    m.group('Filter press '+str(i))
    for s in SIDES:
        for t in SIDES:
            u=x+s*4.53
            m.box(u,y+t*1.43,7.72,.68,.71,.21,'steel')
            m.box(u,y+t*1.43,7.93,.42,.45,3.82,'petrol',.03)
            m.box(u,y+t*1.43,8.3,.46,.5,.19,'gun')
        m.box(u,y,8.42,.63,3.14,3.04,'petrol',.13)
        m.box(x,y+s*1.56,9.06,9.59,.22,.34,'iron')
        m.rod((x-4.72,y+s*1.58,9.47),(x+4.72,y+s*1.58,9.47),.085,'silver')
        for j in (-1,1):m.box(x+s*4.53,y,9.98+1.38*j,.67,3.58,.16,'enamel')
    for j in range(26):
        u=x-4.05+j*.278
        m.box(u,y,8.76,.247,2.75,2.88,'bone',.04)
        m.box(u,y,8.925,.264,2.52,2.55,'lagging')
        for s in SIDES:
            m.box(u,y+s*1.46,9.57,.149,.41,.159,'galv')
            m.cyl(u,y+s*1.25,11.63,.044,.068,'brass',8)
    m.box(x+3.18,y,8.66,.29,2.86,2.92,'petrol',.09)
    m.rod((x+3.29,y,10.08),(x+5.23,y,10.08),.36,'silver',36)
    m.rod((x+4.71,y,10.08),(x+5.96,y,10.08),.58,'railred',40)
    for t in (4.94,5.83):
        m.rod((x+t,y,10.08),(x+t+.106,y,10.08),.624,'steel',36)
    for s in SIDES:
        m.box(x-.44,y+s*1.14,8.16,8.08,.179,.55,'brushed')
    m.box(x-.44,y,8.09,8.08,2.35,.134,'gun')
    # Enclosed transverse discharge into the conditioning room below.
    m.box(x,y-3.38,7.96,1.52,4.92,.79,'brushed',.085)
    m.box(x,5.57,4.43,1.56,1.24,4.18,'galv',.074)
    m.box(x,4.18,4.37,1.54,2.59,.97,'steel')
    for z in (5.09,6.25,7.21):m.box(x,5.57,z,1.64,1.32,.088,'gun')
    run(m,[(x-4.46,10.83,10.05),(x-5.11,10.83,10.05),(x-5.11,14.1,10.05),
           (x-5.11,14.1,8.62),(x-3.13,14.1,8.62),(x-3.13,19.66,8.62)],.199)

def liquids(m):
    m.group('Structure / press gallery')
    for x in (-7.76,3.65):
        frame(m,x,x+10.91,7.46,14.71,[7.72],ends=())
    deck(m,-8.2,15.38,6.94,15.18,7.72,'l')
    for a,b in ((-8.2,-3.43),(-1.77,7.63),(9.29,15.38)):
        rail(m,(a,6.94,7.72),(b,6.94,7.72))
    rail(m,(-8.2,15.18,7.72),(15.38,15.18,7.72))
    for y in (7.2,10.84,14.8):
        m.box(3.54,y,7.26,23.46,.29,.34,'iron')
    press(m,-2.6,1)
    press(m,8.46,2)
    m.group('Structure / access')
    land=stairs(m,16.73,10.38,7.72,2)
    deck(m,15.37,15.696,land-.49,land+.49,7.72,'fb')
    rail(m,(15.38,6.94,7.72),(15.38,land-.49,7.72))
    rail(m,(15.38,land+.49,7.72),(15.38,15.18,7.72))
    # Upper catwalk extends along the front and rear of the tank bank.
    frame(m,-7.76,14.69,16.36,25.27,[7.56,14.57],ends=(),back=True)
    for x in (-2.66,3.38,9.38):
        for y in (16.36,25.27):
            m.box(x,y,.11,.59,.59,.46,'concrete')
            m.box(x,y,.57,.21,.22,14,'graphite')
    deck(m,-8.12,15.19,15.52,18.02,14.57,'fl')
    deck(m,-8.12,15.19,23.71,25.62,14.57,'blr')
    for x in (-2.66,3.38,9.38):
        deck(m,x-.47,x+.47,18.02,23.71,14.57,'')
    land=stairs(m,16.73,19.12,14.57,4,-1)
    deck(m,15.19,15.66,land-.49,land+.49,14.57,'fb')
    rail(m,(15.19,land+.49,14.57),(15.19,18.02,14.57))
    for y in (18.02,23.71):
        for a,b in [(-8.12,-3.13),(-2.19,2.91),(3.85,8.91),(9.85,15.19)]:
            rail(m,(a,y,14.57),(b,y,14.57))
    for i,x in enumerate((-5.64,.36,6.36,12.36)):
        y=20.8
        m.group('Wet tank '+str(i))
        plinth(m,x,y,5.48,5.68)
        vessel(m,x,y,.494,2.671,15.49,'brushed','steel',1.49)
        m.cyl(x,y,15.69,.52,.55,'gun',32)
        m.cyl(x,y,16.24,.514,1.35,'petrol',36)
        for j in range(18):
            t=tau*j/18
            m.cyl(x+.519*cos(t),y+.519*sin(t),16.39,.046,1.03,'enamel',8)
        collar(m,x,y,16.28,.592,'brushed')
        m.cyl(x,y,17.59,.542,.15,'petrol',32)
        m.cyl(x-.95,y-1.08,15.45,.494,.33,'gun',32)
        collar(m,x-.95,y-1.08,15.79,.52,'brushed')
        m.cyl(x-.95,y-1.08,15.82,.47,.05,'steel',32)
        for j in range(6):
            h=3.73+j*1.83
            m.cyl(x,y,h,2.688,.055,'steel',56)
        for j in range(2):
            run(m,[(x+.98,y+.26+j*.67,15.4),(x+.98,y+.26+j*.67,16.78+j*.75),
                   (x+.98,24.24+j*.51,16.78+j*.75)],.134,'brushed')
        run(m,[(x,23,3.97),(x,26.9,3.97)],.21)
        # Individual vapour return and isolation from each lid.
        run(m,[(x-.89,y+.76,15.48),(x-.89,y+.76,16.39),(x-.89,23.41,16.39),
               (x-.89,23.41,17.53),(x-.89,24.75,17.53)],.126,'steel')
        tee(m,x-.89,23.41,16.43,.159)
        m.box(x,25.4,14.57,.17,.16,3.14,'gun')
        m.box(x,24.8,16.5,.22,1.58,.15,'steel')
        m.box(x,25.02,17.243,.22,.92,.15,'steel')
    m.group('Wet tank / headers')
    for j in range(2):
        u=-6.85-.52*j
        run(m,[(u,24.24+j*.51,4.07),(u,24.24+j*.51,16.78+j*.75),
               (13.34,24.24+j*.51,16.78+j*.75)],.134,'brushed')
        run(m,[(u,24.24+j*.51,4.07),(u,22.46,4.07)],.135)
    run(m,[(-5.64,26.9,3.97),(12.36,26.9,3.97)],.21)
    for x in (-5.64,.36,6.36,12.36):
        trestle(m,x,26.9,3.76)
        tee(m,x,26.9,3.97,.235)
    m.group('Press / power pack')
    plinth(m,11,10.7,4.14,2.77)
    m.box(11,10.7,.494,3.76,2.34,3.51,'petrol',.082)
    drive(m,11,10.7,4.46,'firedoor',2.19,.481)
    for v in (-.625,.625):m.box(11,9.5,1.24+v*.4,3.22,.063,.16,'gun')
    for i,u in enumerate((10.2,11.78)):
        x=-2.6+i*11.06+5.64
        v=9.9+i*.42
        run(m,[(u,v,3.79),(u,v,5.67),(x,v,5.67),(x,v,10.08),(x,10.6,10.08)],.081,'gun')
    # Two lower pumps feed separate press risers from the inner tanks.
    for i,x in enumerate((-4,2)):
        m.group('Recirculation skid '+str(i))
        plinth(m,x,10,4.26,1.89)
        drive(m,x+.51,10,1.29,'enamel',2.3,.716)
        m.box(x+.51,10,.494,2.15,1.25,.31,'enamel')
        m.rod((x-1.79,10,1.29),(x-.8,10,1.29),.76,'gun',36)
        m.box(x-1.28,10,.494,.94,.82,.32,'gun')
        run(m,[(x-1.31,10,1.69),(x-1.31,10,2.63),(x-1.31,12.1,2.63),(x-1.31,12.1,5.04),
               (x-1.31,14.1,5.04),(x-1.31,14.1,8.62),(x-1.73,14.1,8.62)],.153)
        v=8.74
        run(m,[(x-1.73,14.1,8.62),(x-1.73,13.48,8.62),(x-1.73,13.48,9.17),
               (-7.71 if not i else 3.35,13.48,9.17),
               (-7.71 if not i else 3.35,14.1,9.17)],.153)
        run(m,[(x-1.68,10,1.29),(x-2.12,10,1.29),(x-2.12,v,1.29),
               (x+2,v,1.29),(x+2,v,3.12),(x+2,15.35,3.12),
               (x+4.38,15.35,3.12),(x+4.38,19,3.12)],.18)

def room(m):
    m.group('Pellet lines / deck')
    for x in (-7.7,2.1):frame(m,x,x+9,-3.44,3.15,[2.65],ends=(),back=False)
    deck(m,-8.04,11.49,-5.46,3.57,2.65,'l')
    for a,b in [(-5.46,-1.57),(-.56,3.57)]:
        rail(m,(11.49,a,2.65),(11.49,b,2.65))
    rail(m,(-8.04,-5.46,2.65),(8.89,-5.46,2.65))
    for j in range(14):
        m.box(10.18,-9.1+j*.26,.11+(j+1)*2.54/14-.069,1.79,.27,.069,'galv')
    for u in (9.29,11.07):
        m.beam((u,-9.19,.11),(u,-5.44,2.58),.125,.16,'iron')
        rail(m,(u,-9.19,.11),(u,-5.44,2.65))
    m.group('Pellet lines / insulated enclosure')
    front=-3.61
    open_wall(m,0,front,-7.93,11.38,2.65,7.47,'ceramic',[(x,3.62,3.25,2.15,3,1) for x in (-5.5,-1.54,2.42,6.38)])
    for s,x in [(-1,-7.88),(1,11.34)]:
        open_wall(m,s,x,-3.56,3.29,2.65,7.47,'ceramic',[(1,4.05,3.16,1.81,3,1)])
    m.group('Pellet lines / back')
    m.box(1.73,3.34,2.65,19.31,.18,4.82,'ceramic')
    for x in (-7.81,-3.52,.44,4.4,8.36,11.29):
        m.box(x,front-.082,2.66,.079,.04,4.79,'lagging')
    for s in SIDES:
        x=9.86+s*.548
        m.box(x,front-.13,2.65,1.08,.101,2.91,'firedoor')
        m.box(x,front-.195,4.04,.68,.043,1.13,'lightglass')
        m.box(x-.41*s,front-.234,3.78,.045,.069,.36,'silver')
    m.group('Pellet lines / folded roof and drainage')
    for i in range(24):
        x=-7.75+i*.825
        m.rot(x,-.14,7.59,.828,7.59,.16,'bone',(-.025,0,0))
        m.rot(x+.41,-.14,7.71,.042,7.59,.11,'lagging',(-.025,0,0))
    m.box(1.74,3.66,7.34,19.95,.243,.16,'steel')
    for x in (-7.86,11.29):
        m.roundpipe([(x,3.64,7.39),(x,3.64,.71),(x,4.12,.71),(x,4.12,.13)],.086,'brushed')
    for i,x in enumerate((-5.5,-1.54,2.42,6.38)):
        m.group('Pellet mill '+str(i))
        m.box(x,-1.83,2.65,3.56,1.74,.91,'petrol')
        drive(m,x-.5,-1.81,4.18,'brushed',1.54,.685)
        m.rod((x+.22,-1.81,4.18),(x+1.34,-1.81,4.18),.636,'steel',32)
        m.cyl(x+.66,-1.81,4.53,.19,.84,'gun',32,.66)
        m.lamp(x,-2.2,6.93,253)
        for u in (-1.4,-.39,.21,.77,1.29):
            m.rod((x+u,-1.81,4.18),(x+u+.075,-1.81,4.18),.742,'gun',32)
        for s in SIDES:
            m.box(x+s*1.1,-2.48,3.49,.226,.19,.69,'steel')
            m.box(x+s*1.1,-2.58,3.5,.37,.073,.15,'ochre')
        dial(m,x-.38,-2.55,4.78,.155)
        m.box(x,.18,7.603,1.46,1.73,.68,'steel')
        for j in range(6):m.box(x,-.716,7.76+.075*j,1.32,.083,.051,'iron')
        m.box(x,.18,8.28,1.53,1.8,.059,'brushed')
        for s in SIDES:
            m.box(x+s*.63,.18,7.61,.13,1.94,.083,'gun')
    m.group('Pellet lines / transfer')
    m.box(9.91,-1.05,2.65,1.68,1.71,1.72,'iron')
    run(m,[(9.93,-1.05,3.53),(9.93,-1.05,5.82),(-6.5,-1.05,5.82),(-6.5,-1.05,4.28)],.198)
    for x in (-5.5,-1.54,2.42,6.38):
        run(m,[(x+.66,-1.05,5.82),(x+.66,-1.81,5.82),(x+.66,-1.81,5.17)],.146)
    run(m,[(-6.5,-1.05,4.31),(-6.5,-1.05,9.73),(-9.35,-1.05,9.73),(-9.35,12,9.73),(-12.14,12,9.73),(-12.14,12,8.04)],.362,'brushed')
    for v in (-.51,5.18,11.66):
        m.box(-9.35,v,.11,.441,.459,.27,'concrete')
        m.box(-9.35,v,.38,.154,.173,8.88,'gun')
        m.box(-9.35,v,9.26,1.24,.29,.112,'iron')

def sizing(m):
    for i,(x,y,z) in enumerate(((-6.47,-19.96,3.41),(-4.35,-24.64,2.12))):
        m.group('Sizing / frame '+str(i))
        frame(m,x-1.77,x+1.77,y-1.76,y+1.76,[z-.87],ends=())
        for s in SIDES:
            for t in SIDES:
                u=x+s*1.77
                v=y+t*1.76
                m.box(u,v,z-.9,.57,.57,.085,'gun')
                for j in range(6):m.ring(u,v,z-.77+.096*j,.201,.044,'railred',n=12)
        m.group('Sizing / screen '+str(i),(x,y,z))
        m.box(x,y,z-.24,4.23,4.26,.32,'steel',.034)
        for s in SIDES:
            m.box(x+s*2.024,y,z+.08,.188,4.25,.62,'brushed')
            m.box(x+s*2.024,y,z+.686,.239,4.26,.056,'silver')
            m.box(x,y+s*2.042,z+.08,4.19,.167,.49,'brushed')
        for j in range(42):
            u=(j-20.5)*.091
            m.box(x+u,y,z+.082,.043,3.97,.069,'iron')
            m.box(x,y+u,z+.15,3.95,.038,.035,'graphite')
        for k in range(390):
            a=x+m.rand.uniform(-1.87,1.87)
            b=y+m.rand.uniform(-1.87,1.87)
            m.oval(a,b,z+.218,.048,.048,.045,m.rand.choice(['brake','vanadium','bronzed','gun']),6)
    m.group('Sizing / transfer and reject')
    m.beam((-5.48,-21.89,3.48),(-3.55,-22.97,2.67),1.26,.42,'steel')
    m.beam((-4.3,-26.68,2.56),(-3.16,-28,1.81),1.56,.49,'steel')
    crate(m,-3.21,-28.08,.116,2.23,1.75,1.52)
    # Twin circular sizing stations. Water header runs behind both.
    for i,y in enumerate((-11.16,-16.2)):
        x=.36
        m.group('Polisher '+str(i))
        frame(m,-1.18,1.9,y-1.48,y+1.48,[2.12],ends=())
        m.cyl(x,y,2.1,1.68,2.26,'brushed',48)
        m.cyl(x,y,4.36,1.68,.54,'inox',48,.438)
        for z in (2.12,2.88,3.63,4.36):collar(m,x,y,z,1.716,'steel',.092)
        m.cyl(x,y,4.9,.39,.24,'gun',24)
        run(m,[(x,y,5.08),(x,y,5.96),(x,-13.68,5.96)],.193)
        u=-4.78-1.26*i
        run(m,[(x,y,2.21),(x,y,1.09),(u,y,1.09),(u,y,4.69),
               (u,-18.64,4.69),(u,-18.64,4.21)],.162)
        m.cyl(u,-18.64,4.13,.29,.14,'gun',20)
        m.box(u,y,.11,.73,.73,.91,'concrete')
        m.cyl(u,y,1.02,.32,.97,'petrol')
        collar(m,u,y,1.91,.338,'brushed')
    m.group('Polish / manifold')
    run(m,[(.36,-13.68,5.96),(3.16,-13.68,5.96),(3.16,-13.68,3.55),(3.16,-11.16,3.55)],.167)
    tee(m,3.16,-11.16,3.55,.211)
    m.group('Parcel lane / safety and inspection')
    for x,y,w,d in [(-11.23,-28.99,16.8,.092),(-19.59,-22.59,.092,12.81),
                    (-11.32,-24.48,8.33,.087),(-7.19,-25.58,.085,2.26),
                    (-4.51,-6.68,9.84,.096)]:
        m.box(x,y,.112,w,d,.011,'ochre')
    for x in (-16.71,-14.61,-12.51,-10.41,-8.31):
        m.box(x,-24.39,.11,.41,.41,.18,'gun')
        m.cyl(x,-24.39,.29,.117,.97,'yellow',24)
        m.cyl(x,-24.39,.92,.119,.147,'graphite',24)
        m.oval(x,-24.39,1.26,.117,.117,.061,'yellow')
    # Local control stand and the paired interlocks beside the calciner.
    for x in (-9.62,-8.16):
        plinth(m,x,-11.48,1.39,1.26)
        m.box(x,-11.48,.494,1.24,1.14,2.03,'lagging',.042)
        m.box(x,-12.08,.584,1.08,.063,1.86,'brushed',.021)
        m.box(x,-12.14,1.48,.76,.09,.58,'graphite')
        m.box(x,-12.19,1.6,.61,.015,.382,'duck')
        for j in range(4):
            u=x-.31+j*.21
            m.rod((u,-12.13,1.23),(u,-12.24,1.23),.054,['red','yellow','enamel','gun'][j],12)
        m.roundpipe([(x,-11,1.83),(x,-10.51,1.83),(x,-10.51,.19),(x,-9.62,.19),(X+3.14,-9.62,.19)],.054,'gun')
    m.group('Filling / shelter')
    for s in SIDES:
        for t in SIDES:
            x=-.08+s*2.39
            y=-26+t*2.32
            m.box(x,y,.11,.353,.358,.129,'gun')
            m.box(x,y,.239,.14,.14,3.22+.19*t,'petrol')
        m.box(-.08,-26+s*2.32,3.37+.19*s,4.88,.168,.162,'iron')
    for i in range(13):
        x=-2.48+i*.397
        m.rot(x,-26,3.589,.402,5.095,.129,'enamel',(.081,0,0))
        m.rot(x,-26,3.685,.048,5.095,.064,'duck',(.081,0,0))
    for s in SIDES:
        x=-.08+s*1.09
        for v in (-1,0,1):m.box(x+v*.892,-26,.11,.139,4.06,.147,'oak')
        for j in range(18):m.box(x,-27.91+j*.225,.257,2.106,.21,.062,'board')
        for v in SIDES:
            for j in range(4):can(m,x+v*.506,-27.48+j*.99,.319,.447,1.46,'brushed')
    run(m,[(.36,-16.2,1.19),(.36,-21,1.19),(.36,-21,2.91),(.36,-24.52,2.91),(.36,-24.52,1.81)],.159)

def services(m):
    station(m,False,True)
    # Separate descending, straight and rising routes. Never daisy-chain
    # process lines through neighbouring ports just to fill the rack.
    paths=[
        [(14.72,-2.114,3.55),(14.72,-11.16,3.55),(1.85,-11.16,3.55)],
        [(10.12,-1.057,3.55)],
        [(12.67,0,3.55),(12.67,4.72,3.55),(-11.01,4.72,3.55)],
        [(14.03,1.057,3.55),(14.03,10.7,3.55),(12.72,10.7,3.55)],
        [(15.33,2.114,3.55),(15.33,20.8,3.55),(14.82,20.8,3.55)]]
    for i,path in enumerate(paths):
        m.group('Service run '+str(i))
        run(m,[(16.27,(i-2)*1.057,3.55)]+path,.167)
    m.group('Services / sleeves')
    # Wall sleeves and shutoffs at each equipment nozzle.
    for x,y in [(2.07,-11.16),(11.49,-1.057),(-10.59,4.72),(12.99,10.7),(15.11,20.8)]:
        m.rod((x-.114,y,3.55),(x+.117,y,3.55),.266,'steel',32)
        m.rod((x-.026,y,3.55),(x+.026,y,3.55),.28,'brass',32)
    m.group('Services / shoes and support steel')
    for x,y in [(14.72,-5.62),(14.72,-9.87),(12.17,-11.16),(7.67,-11.16),(3.6,-11.16),
                (12.67,3.47),(9.5,4.72),(4.25,4.72),(-1.43,4.72),(-6.67,4.72),
                (14.68,4.51),(14.68,9.18),(15.33,13.17),(15.33,18.72)]:
        m.box(x,y,.11,.51,.52,.36,'concrete')
        m.box(x,y,.47,.149,.153,2.78,'gun')
        m.box(x,y,3.25,1.91,.29,.134,'steel')
        if x==14.68:
            for u in (14.03,15.33):
                m.box(u,y,3.384,.37,.245,.017,'rubber')
        for s in SIDES:m.beam((x,y,2.66),(x+s*.69,y,3.26),.071,.092,'iron')

def process(m):
    kiln(m)
    cyclones(m)
    liquids(m)
    room(m)
    sizing(m)
    services(m)
