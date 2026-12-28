"""Olefins yard. Two furnace outlets quench before compression and separation."""
from oil_services import *

def hot_section(m):
    for s in SIDES:
        x=s*8.7
        furnace(m,x,21.3,38,True)
        m.group('Radiant coil returns %d'%s)
        # Insulated crossovers and individual header clamps.
        for j in range(8):
            u=x+(j-3.5)*1.34
            h=21.15+(.83 if 2<=j<=5 else 0)
            # Broad inverted-U radiant loops in two groups, leaving space
            # between the cells for the transfer drum.
            path=[(u,16.94,17.84),(u,16.94,h)]
            path.extend((u,15.235+1.705*cos(i*pi/14),h+1.705*sin(i*pi/14)) for i in range(1,15))
            path.append((u,13.53,17.55))
            m.roundpipe(path,.278,'jacket',.24)
            for y,z in [(13.53,18.33),(16.94,18.79),(13.53,20.03)]:
                collar(m,u,y,z,.328,'enamel',.18,8)
        run(m,[(x-4.91,13.53,17.55),(x+4.91,13.53,17.55)],.39,'ironScale')
        for u in [x-4,x+4]:
            m.box(u,14.5,16.98,.22,2.52,.22,'gun')
            m.beam((u,13.49,16.98),(u,15.21,15.2),.15,.15,'steel')
        q=5.36*s
        m.group('Transfer line exchanger %d'%s)
        frame(m,q-1.31,q+1.31,8.84,11.46,[4.3,10.89])
        m.cyl(q,10.15,8.71,.52,2.45,'graphite',36,1.41)
        m.cyl(q,10.15,11.16,1.41,11.54,'jacket',48)
        m.cyl(q,10.15,22.7,1.41,1.32,'ironScale',48,.66)
        for z in [11.24,15.15,19.31,22.58]:
            collar(m,q,10.15,z,1.49,'enamel',.28,18)
        for j in range(8):
            a=tau*j/8
            m.cyl(q+1.4*cos(a),10.15+1.4*sin(a),11.33,.055,11.21,'steel')
        run(m,[(x,13.53,17.55),(x,10.15,17.55),(x,10.15,25.81),(q,10.15,25.81),(q,10.15,23.91)],.54,'lagging')
        run(m,[(q,10.15,8.82),(q,10.15,7.55),(0,10.15,7.55)],.365,'brushed')
        run(m,[(q,10.15,20.87),(q,8,20.87),(s*2.92,8,20.87)],.231,'steel')
    m.group('Steam recovery drum')
    drum(m,0,8,20.87,1.11,5.46,'inox',feet=False)
    for x in [-1.82,1.82]:
        m.box(x,8,.11,.61,.63,.44,'concrete')
        m.box(x,8,.54,.27,.33,19.41,'gun')
    for z in [5,10,15]:
        m.box(0,8,z,3.64,.24,.25,'gun')
        for s in SIDES:m.beam((1.82*s,8,z),(-1.82*s,8,z+4.95),.125,.16,'steel')
    run(m,[(0,8,19.9),(0,8,6.65),(0,9.31,6.65),(1.8,9.31,6.65),(1.8,12.31,6.65)],.193,'steel')
    run(m,[(0,10.15,7.55),(0,10.15,5.76),(3.27,10.15,5.76),(3.27,-14,5.76),(2.2,-14,5.76)],.31,'jacket')
    for y in (4.98,-6.36):trestle(m,3.27,y,5.45,1.21)

def steam_cracker(m):
    hot_section(m)
    for x,h in [(-11.54,32),(-1.91,26),(8.12,20)]:
        column(m,x,1.4,2.53,h,[5,11,h-3],'enamel')
        m.group('Overhead condenser')
        run(m,[(x,1.4,h+1.74),(x,1.4,h+3.87),(x,6.12,h+3.87),(x,6.12,13.52)],.312,'inox')
        for z in range(14,h+1,6):
            m.box(x,4.97,z,.172,2.52,.16,'steel')
            collar(m,x,6.12,z,.398,'gun')
        tee(m,x,6.12,13.52,.425)
        collar(m,x,1.4,h-4.57,2.59,'enamel',.845)
    # Separate high header. Only the intended three tees meet this line.
    run(m,[(-11.54,6.12,13.52),(11.7,6.12,13.52),(11.7,6.12,9.8),(11.7,8.1,9.8)],.37,'enamel')
    for x in [-7.39,4.75]:trestle(m,x,6.12,13.15,1.55)
    drumfield(m,-11.33,-15.2,2)
    m.group('Feed dryer manifold')
    for x in (-13.605,-9.055):
        run(m,[(x,-14,3.61),(x,-14,6.84),(x,-8.2,6.84),(x,-8.2,7.8)],.237,'viridian')
        run(m,[(x,-15.2,3.46),(x,-15.2,8.9),(x,-6.32,8.9),(-13.605 if x>-13 else -16.87,-6.32,8.9)],.191,'brushed')
        pump(m,x,-24.22,'viridian',1.11)
        run(m,[(x-1.43,-22.75,2.6),(x-1.43,-22.75,4.91),(x,-22.75,4.91),(x,-18.1,4.91),(x,-18.1,4.11)],.16,'steel')
    run(m,[(-16.87,-6.32,8.9),(-16.87,22,8.9),(-14.82,22,8.9)],.33,'steel')
    for y in [-2,6,14,21]:trestle(m,-16.87,y,8.57,1.23)
    run(m,[(-8.7,27.42,8.9),(-8.7,28.62,8.9),(8.7,28.62,8.9),(8.7,27.42,8.9)],.29,'steel')
    trestle(m,0,28.62,8.61)
    compressor(m,-1.02,-24.66)
    m.group('Intercooler and suction')
    drum(m,-1.39,-14,3.13,1.61,6.55,'brushed')
    for z in [2.84,3.4]:
        run(m,[(-4.94,-14.61,z),(-5.78,-14.61,z),(-5.78,-18.3,z),(-3.25,-18.3,z),(-3.25,-24.66,z)],.198,'china')
    run(m,[(2.2,-14,5.76),(2.2,-14,3.13)],.31,'jacket')
    run(m,[(-4.72,-24.66,3.39),(-4.72,-24.66,6.03),(-6.86,-24.66,6.03),(-6.86,-6.04,6.03),(-6.86,1.4,6.03),(-6.86,1.4,8.43),(-9.14,1.4,8.43)],.258,'inox')
    for y in (-21.55,-9.46,-2):trestle(m,-6.86,y,5.77,1.11)
    # Connect the cooling-water return and give the exchanger its own
    # instrument gallery, pressure takeoffs and condensate receiver.
    deck(m,-4.55,1.83,-17.73,-16.48,2.18,'fr')
    for x in [-4.27,1.55]:
        for y in [-17.54,-16.62]:m.cyl(x,y,.11,.09,1.97,'gun')
    cage(m,-4.86,-17.13,.11,2.18)
    for x in [-3.3,-2.4,-1.5,-.6,.3]:
        m.cyl(x,-15.63,3.26,.049,.59,'brass')
        dial(m,x,-15.63,3.94,.14)
        m.ring(x,-15.67,3.28,.19,.024,'railred','Y',18)
    vessel(m,1.31,-19.98,.11,1.33,6.52,'jacket','china',legs=.62)
    run(m,[(1.31,-19.98,6.58),(1.31,-19.98,7.36),(1.31,-14,7.36),(1.31,-14,4.58)],.201,'china')
    run(m,[(2.48,-19.98,2.3),(4.36,-19.98,2.3),(4.36,-23.14,2.3),(4.36,-23.14,3.36),(7.31,-23.14,3.36)],.18,'china')
    for x in [-4.2,1.4,10]:trestle(m,x,-8.2,7.63)
    utilities(m,[(11.7,8.1,9.8)],[(-13.605,-8.2,7.8)],[(10.1,0,3.55)],water_y=12.31)
