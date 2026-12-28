"""Weighing, pan granulation and metering equipment for the two sides of the A2 drum."""
from oil_services import *
from math import radians, tau, sin, cos
from random import Random

def minerals(m,trunk):
    # Branch from the bottom silo collector towards the weigh bins. Keep
    # the gridded intakes free, with the elevator just to their east.
    m.group('Weighing / elevator')
    x,y=-5.39,5.53
    m.box(x,y,.11,1.63,1.7,.38,'concrete',.05)
    for s in SIDES:
        m.box(x,y+s*.37,.49,.81,.687,15.55,'faded',.051)
    for i in range(7):m.box(x,y,.64+2.47*i,.9,1.55,.11,'steel')
    m.box(x,y,15.7,1.17,1.79,1.32,'jacket',.19)
    drive(m,x+.99,y,16.32,'pineMix',.79,.347)
    trunk(m,(-3.6,14,4.92),(x,14,4.92),.68,.61)
    trunk(m,(x,14,4.92),(x,y,1.13),.68,.61)
    for v in (10.3,13.71):
        z=1.13+(v-y)*3.79/(14-y)
        m.box(x,v,.11,.15,.15,z-.33,'graphite')
        m.box(x,v,.11,.53,.58,.23,'concrete')
    m.group('Weighing / access')
    # Six flights, with the intermediate and upper landings open onto the decks.
    xs=(-14.24,-9.19)
    v=3.84
    levels=[.11+2.54*i for i in range(1,7)]
    for xb in (-16.71,-11.71):
        frame(m,xb,xb+4.97,1.55,6.13,[levels[3],levels[5]],ends=())
    for z in (levels[3],levels[5]):
        deck(m,-16.77,-6.58,.46,1.55,z,'f')
        deck(m,-16.77,-6.58,6.13,7.21,z,'b')
        if z>12:deck(m,-16.77,-6.58,1.55,6.13,z,'lr')
        else:
            for u in (-16.19,-11.7,-7.26):
                deck(m,u-.52,u+.52,1.55,6.13,z,'l' if u<-15 else 'r' if u>-8 else '')
        rail(m,(-6.58,.46,z),(-6.58,1.55,z))
        rail(m,(-6.58,6.13,z),(-6.58,7.21,z))
        rail(m,(-16.77,.46,z),(-16.77,1.55,z))
    for q in SIDES:
        for u in (-19.08,-16.85):
            m.box(u,v+q*3.17,.11,.16,.16,15.24,'graphite')
            m.box(u,v+q*3.17,.11,.43,.43,.33,'concrete')
    for j,hi in enumerate(levels):
        s=(-1)**(j+1)
        a,b=v-s*2.29,v+s*2.29
        x=-17.97-s*.55
        for side in SIDES:
            u=x+side*.51
            m.beam((u,a,hi-2.54),(u,b,hi-.08),.135,.114,'iron')
            rail(m,(u,a,hi-2.54),(u,b,hi))
        for step in range(14):
            m.box(x,a+s*(step+.5)*4.58/14,hi-2.54+(step+1)*2.54/14-.07,1.04,.339,.07,'galv')
        deck(m,-19.14,-16.77,min(b,b+s*1.07),max(b,b+s*1.07),hi,('fl' if s<0 else 'bl')+('' if j in (3,5) else 'r'))
    m.group('Weighing / paired bins')
    for i,x in enumerate(xs):
        m.cyl(x,v,9.72,.37,1.69,'jacket',40,2.025)
        m.cyl(x,v,11.41,2.025,3.17,'drumSkin',40)
        m.cyl(x,v,14.58,2.025,.63,'jacket',40,.58)
        for z in (11.45,13.05,14.56):collar(m,x,v,z,2.054,'brushed',.084)
        for s in SIDES:
            m.box(x,v+s*2.03,10.16,.46,.6,1.65,'steel')
        m.cyl(x,v,15.08,.49,1.03,'gun')
        m.box(x,v,15.48,1.9,1.71,1.22,'jacket',.177)
        for j in range(5):m.box(x,v-.86,15.81+j*.117,1.27,.067,.052,'galv')
        m.box(x,v,8.96,1.09,1.1,.87,'gun',.091)
        collar(m,x,v,9.76,.472,'pineMix')
        drive(m,x+.99,v,9.39,'pineMix',.69,.29)
    m.group('Weighing / distributor')
    trunk(m,(-5.39,5.53,16.12),(-14.24,5.53,16.12),.73,.71)
    for x in xs:
        trunk(m,(x,5.53,16.12),(x,3.89,16.12),.65,.68)
        m.box(x,5.53,15.32,.49,.56,.57,'steel')
    m.group('Weighing / twin chutes')
    for i,x in enumerate(xs):
        trunk(m,(x,v,9.04),(x,2.42,9.04),.84,.71)
        u=-14.47+i*2.7
        trunk(m,(x,2.42,9.04),(u,-1.12,8.67),.84,.71)
        m.box(u,-1.11,7.99,.76,.74,.89,'jacket',.055)
        for z in (8.03,8.24,8.45):m.box(u,-1.11,z,.82,.8,.058,'iron')

    # The pan is a dished, inclined shell with a raised rim, a bed of
    # prills, fixed overhead scraper bridge and separate reduction drive.
    m.group('Pan / cradle')
    cx=-13.12
    m.box(cx,-2.45,.11,6.31,4.59,.42,'concrete',.091)
    m.box(cx,-2.45,.53,6.02,4.41,.21,'pineMix')
    for s in SIDES:
        for q in SIDES:
            u=cx+1.92*s
            m.beam((u,-2.45+q*1.94,.65),(cx+.64*s,-1.7+q*.66,3.63),.37,.34,'steel')
        m.box(cx+s*3.66,-2.23,.11,.55,.78,.35,'concrete')
        m.box(cx+s*3.66,-2.23,.46,.23,.27,7.86,'graphite')
        m.beam((cx+s*3.66,-2.23,7.36),(cx+s*2.81,-2.23,8.24),.154,.14,'steel')
    mid=Vector((cx,-2.44,5.36))
    turn=Matrix.Rotation(radians(34),3,'X')
    def p(x,y,z):return mid+turn@Vector((x,y,z))
    m.rod(p(0,0,-2.2),p(0,0,.1),.824,'iron',32)
    drive(m,cx+1.46,-1.28,3.7,'pineMix',1.18,.423)
    m.group('Pan / shell',mid)
    m.rod(p(0,0,-.26),p(0,0,.58),3.29,'faded',64)
    m.rod(p(0,0,.58),p(0,0,.64),3.21,'sacking',64)
    for j in range(64):
        a,b=tau*j/64,tau*(j+1)/64
        for z,r,t,k in [(.6,3.248,.091,'faded'),(.954,3.247,.162,'galv'),(-.135,3.28,.128,'gun')]:
            height=.75 if z==.6 else .083
            m.m.solid([[p(rad*cos(u),rad*sin(u),z+h) for rad,u in ((r-t/2,a),(r+t/2,a),(r+t/2,b),(r-t/2,b))]
                       for h in (-height/2,height/2)],k)
        if j%4==0:m.rod(p(3.29*cos(a),3.29*sin(a),-.16),p(3.29*cos(a),3.29*sin(a),.93),.052,'steel',6)
    rng=Random(507)
    for j in range(1450):
        t=rng.random()*tau
        r=3.125*rng.random()**.5
        u,v=r*cos(t),r*sin(t)
        m.rod(p(u,v,.631),p(u,v,.652+rng.random()*.036),rng.uniform(.022,.057),rng.choice(('cream','white','sacking','drumSkin')),5,.016)
    # Store the dish about its local normal, not the site origin.
    m.m.vertices=[mid+turn.transposed()@(Vector(v)-mid) for v in m.m.vertices]
    m.group('Pan / scraper bridge')
    m.box(cx,-2.23,8.23,7.68,.44,.321,'iron')
    m.cyl(cx,-2.23,8.55,.44,.44,'galv')
    m.cyl(cx,-2.23,8.99,.395,.961,'pineMix')
    for j in range(16):m.cyl(cx+.394*cos(tau*j/16),-2.23+.394*sin(tau*j/16),9.08,.041,.761,'faded',6)
    m.cyl(cx,-2.23,9.94,.45,.094,'gun')
    m.rod((cx,-2.23,8.32),p(0,0,1.47),.134,'iron')
    for s in SIDES:
        m.rod(p(0,0,1.47),p(1.42*s,-1.23,1.02),.085,'steel')
        m.beam(p(1.42*s-.77,-1.23,1.02),p(1.42*s+.77,-1.23,1.02),.126,.091,'iron')
        for j in range(-3,4):
            m.rod(p(1.42*s+j*.22,-1.23,1.02),p(1.42*s+j*.22,-1.23,.729),.034,'gun',6)
    m.group('Pan / screens')
    # Stationary catch lip sits just outside the turning rim.
    m.rot(cx-.93,-6.06,4.025,3.2,.52,.123,'galv',(.38,0,0))
    for i,x in enumerate((-16.16,-13.71)):
        trunk(m,p(-1.6+i*1.15,-3.82,.82),(x,-6.89,3.46),.783,.49)
        m.box(x,-8.03,.11,2.21,3.27,.3,'concrete')
        for s in SIDES:
            for q in SIDES:
                v=-8.03+1.22*q
                m.box(x+s*.89,v,.41,.199,.199,1.8+.23*q,'gun')
                for j in range(6):m.cyl(x+s*.89,v,2.15+.23*q+j*.08,.141,.049,'galv',10)
        m.rot(x,-8.03,2.91,2.06,3.34,.69,'jacket',(.19,0,0))
        for j in range(28):
            m.rot(x,-9.41+j*.102,2.996+j*.0196,1.82,.053,.06,'gun',(.19,0,0))
        for j in range(11):m.rot(x+.16*(j-5),-8.04,3.312,.045,2.85,.054,'galv',(.19,0,0))
        trunk(m,(x,-9.48,2.81),(x,-10.21,2.04),.86,.48)
    m.group('Pan / bagging conveyor')
    trunk(m,(-13.64,-10.21,2.04),(-17.69,-10.21,2.04),.72,.63)
    trunk(m,(-17.69,-10.21,2.04),(-17.69,-19.16,2.45),.73,.67)
    trunk(m,(-17.69,-19.16,2.45),(-14.31,-23.16,2.14),.73,.67)
    for v in (-10.21,-14.67,-19.16):
        m.box(-17.69,v,.11,.15,.18,1.67-(v+10.21)*.0458,'steel')
        m.box(-17.69,v,.11,.43,.51,.25,'concrete')

def premix(m,mixer,riser_valve):
    """Two dosing tanks, with a shared access bridge and separate feeds."""
    y=-6.6
    m.group('Premix / containment')
    m.box(8.67,y,.11,9.92,5.54,.18,'concrete',.05)
    for s in SIDES:
        m.box(8.67+4.88*s,y,.29,.16,5.5,.32,'stone')
        m.box(8.67,y+2.68*s,.29,9.72,.16,.32,'stone')
        for q in SIDES:
            m.box(8.67+q*.72,y+2.24*s,.29,.159,.164,4.77,'gun')
    deck(m,7.85,9.49,-9.06,-4.13,5.14,'lrb')
    # Reuse the main mixer stair. The two metering circuits pass below
    # this continuous catwalk and the incoming utility runs above head height.
    deck(m,2,4,-11.16,-10.75,5.14,'lr')
    deck(m,2,9.49,-10.75,-9.06,5.14,'lr')
    rail(m,(4,-10.75,5.14),(9.49,-10.75,5.14))
    rail(m,(2,-9.06,5.14),(7.85,-9.06,5.14))
    for u in (2.17,9.31):
        m.box(u,-10.1,.11,.196,.185,4.96,'graphite')
        m.box(u,-10.1,.11,.54,.48,.27,'concrete')
    for v in (-9.19,-10.62):m.box(5.74,v,4.79,7.48,.138,.214,'gun')
    for j,x in enumerate((5.98,11.32)):
        m.group('Premix / agitator '+str(j))
        mixer(m,x,y)
        # Fine feeds and small calibrated charge vessels on the rear of each lid.
        v=y+1.04
        u=x-.63
        m.cyl(u,v,5.29,.137,.94,'steel')
        m.cyl(u,v,6.02,.41,1.23,'brushed')
        m.cyl(u,v,7.25,.41,.16,'inox',24,.17)
        for h in (6.07,7.23):collar(m,u,v,h,.425,'gun',.065,8)
        run(m,[(u,v,7.39),(u,v,7.81),(u+.97,v,7.81),(u+.97,v,5.43)],.068)
        m.group('Premix / metering '+str(j))
        a=5.39 if not j else 7.74
        b=7.82+j*.74
        top=7.83+j*.48
        # Each vessel drains to its own flooded suction dosing pump.
        run(m,[(x,y,1.31),(x,y,.83),(x,-9.78,.83),(x,-9.78,1.19)],.117)
        run(m,[(x,-9.78,1.57),(x,-9.78,4.54),(a,-9.78,4.54),
               (a,-11.71,4.54)],.117)
        tee(m,a,-10.46,4.54,.127)
        m.group('Premix / pump '+str(j))
        m.box(x+.52,-9.78,.11,2.03,.74,.32,'concrete',.05)
        m.box(x+.52,-9.78,.43,1.91,.71,.129,'gun')
        m.box(x+.66,-9.78,.557,1.41,.48,.58,'steel',.05)
        m.rod((x-.23,-9.78,1.39),(x+.21,-9.78,1.39),.297,'iron',28)
        m.rod((x-.26,-9.78,1.39),(x-.20,-9.78,1.39),.323,'galv',28)
        for h in (1.055,1.73):
            collar(m,x,-9.78,h,.18,'inox',.054,8)
        drive(m,x+.917,-9.78,1.39,'pineMix',.91,.265)
        m.box(x+.302,-9.78,1.112,.48,.49,.535,'faded',.04)
        m.cyl(x+.36,-9.78,1.37,.043,.493,'brass')
        m.rod((x+.36,-9.92,1.86),(x+.36,-9.75,1.86),.137,'iron',24)
        m.rod((x+.36,-9.94,1.86),(x+.36,-9.92,1.86),.12,'white',24)
        m.rod((x+.36,-9.947,1.86),(x+.43,-9.947,1.923),.012,'railred',6)
        m.group('Premix / metering '+str(j))
        # Branch off the existing westbound liquid utility, keeping the two channels separate.
        run(m,[(x+.66,y-.67,5.56),(x+.66,y-.67,top),(x+.66,-10.52,top),
               (b+3.64,-10.52,top),(b+3.64,-14.26,top),(b+3.64,-14.26,3.55)],.096)
        riser_valve(m,b+3.64,-14.26,4.17)

    m.group('Premix / gantry')
    # Dedicated goalpost, outboard of the service bridge.
    for x in (10.87,12.84):
        m.box(x,-10.52,.11,.43,.47,.25,'concrete')
        m.box(x,-10.52,.36,.145,.145,7.35,'gun')
    m.box(11.87,-10.52,7.59,2.11,.173,.147,'steel')
    m.box(12.2,-10.52,7.73,.179,.186,.49,'steel')
    m.box(6.64,-10.74,5.13,.12,.136,2.59,'steel')
    m.box(6.64,-10.52,7.674,.67,.174,.085,'gun')
