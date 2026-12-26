"""TL3 multi-fuel conditioning. Metres. Local west faces the core."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from turbine_block import *
from power_services import tank_stairs
from check_turbine_block import bounds,ring
from envelope import flat_seams

OUT=CORE.parent/'conditioning'
BLOCK=OUT/'fuel_conditioner.blend'
ASSEMBLY=OUT/'attached.blend'
KEY='fuel_conditioner'
PLAN.append(dict(id=KEY,grades=[[3]],plot=[40,60,40],motion='Compressor rotation'))
palette.update(fuelteal='216E7D',electric='214981',gaspaint='7D273C',liquidpaint='EDB211')
metals.update(['fuelteal','electric','gaspaint','liquidpaint'])
PORTS={'gas_in':(-11,-30,.8),'liquid_in':(1,-30,.8)}
PORTS.update({'service_'+str(i):(-20,(i-2)*1.057,1.52) for i in range(5)})

def pad(m):
    m.group('Pavingandfalls')
    m.box(0,0,0,40,60,.09,'mortar')
    for i in range(10):
        for j in range(15):
            m.box(4*i-18,4*j-28,.09,3.971,3.971,.02,m.vary('paving'),.012)
    for x in [-18.94,-15.16,-5.9,5.56,18.88]:
        for a,b in [(-26,-13),(-11,-3.3),(3.3,27)]:
            m.box(x,(a+b)/2,.11,.084,b-a,.009,'hazard')
    for y in [-26.84,-12.53]:
        m.box(-3.5,y,.111,22,.38,.02,'graphite')
        for j in range(178):m.box(-14.43+.123*j,y,.13,.065,.36,.027,'steel')

def gate(m,x,y,z,r=.25):
    m.rod((x,y-.26,z),(x,y+.26,z),r+.091,'gun',24)
    for side in SIDES:
        m.rod((x,y+.24*side,z),(x,y+.34*side,z),r+.129,'brass',24)
    m.cyl(x,y,z,r*.37,r+.49,'brass',16)
    valve(m,x,y,z+r+.49,r+.103,'hazard','Z')

def manifold(m):
    m.group('Service manifold')
    m.box(-18,0,.11,4,6,.32,'concrete',.093)
    m.box(-17.41,0,.429,1.99,5.25,2.68,'zinc',.074)
    m.box(-17.41,0,3.107,2.08,5.32,.09,'gun')
    for i in range(5):
        y=(i-2)*1.057
        # Flush butt faces at the exact edge, bolt heads kept inboard.
        m.rod((-20,y,1.52),(-19.815,y,1.52),.296,'gun',24)
        m.rod((-19.816,y,1.52),(-19.741,y,1.52),.304,'hazard',24)
        m.rod((-19.91,y,1.52),(-18.21,y,1.52),.204,'inox',24)
        m.rod((-18.59,y,1.52),(-18.33,y,1.52),.29,'steel',24)
        m.box(-19.34,y,.43,.149,.192,.928,'gun')
        for j in range(8):
            a=j*pi/4
            m.rod((-19.79,y+.249*cos(a),1.52+.249*sin(a)),(-19.69,y+.249*cos(a),1.52+.249*sin(a)),.033,'silver',6)
        m.box(-17.4,y,3.19,1.92,1.019,.042,'galv')
        m.box(-16.41,y,2.26,.05,.82,.52,'graphite')
        for j in range(5):m.box(-16.37,y,2.32+.085*j,.086,.791,.032,'steel')
    for x in [-17.85,-17.14]:
        m.rod((x,-2.49,2.2),(x,-2.78,2.2),.064,'brass')
        dial(m,x,-2.78,2.2,.215)
    for s in SIDES:
        rail(m,(-19.84,s*2.85,.43),(-16.19,s*2.85,.43))
    # Five independent lines: condensate, purified gas, hot liquid, supply and return.
    for j,(h,u,end) in enumerate([(7.8,2.37,-6.5),(8.54,.46,24.4),(9.28,1.32,24.4)]):
        y=j*1.057
        k=['hazard','blue','silver'][j]
        r=[.236,.194,.194][j]
        route=[(-16.56,y,1.52),(-15.37,y,1.52),(-15.37,y,h),(u,y,h)]
        if j==0:
            route.extend([(u,-4.26,h),(u,-4.26,2.14),(6.35,-4.26,2.14),(6.35,-1.12,2.14),(8.48,-1.12,2.14)])
        else:
            v,z,drop=(.38,1.28,4.02) if j==1 else (1.88,3.88,4.89)
            route.extend([(u,end,h),(u,end,drop),(u,v,drop),(7.39,v,drop),(7.39,v,z),(7.39,-.38,z),(8.7,-.38,z)])
        m.roundpipe(route,r,k,.56)
        for x in [-13.27,-8.18,-3.9]:
            m.rod((x-.101,y,h),(x+.101,y,h),r+.065,'gun',24)
        collar(m,-15.37,y,4.06,r+.086,'steel')
    for x in [-11.59,-5.66]:
        for y in [-4.38,3.41]:
            m.box(x,y,.11,.59,.6,.35,'concrete')
            m.box(x,y,.46,.194,.196,6.89,'graphite')
            m.beam((x,y,6.17),(x,y+(-1 if y>0 else 1),7.31),.141,.136,'gun')
        m.box(x,-.484,7.28,.23,8.04,.28,'graphite')
        for i in range(1,3):
            m.box(x,i*1.057,7.552,.192,.223,7.8+i*.74-.19-7.552,'gun')
    # Drum drains share a low header.
    m.roundpipe([(-16.56,-2.114,1.52),(-15.56,-2.114,1.52),(-15.56,-2.114,.64),(-10,-2.114,.64),(-10,-8.4,.64),(-10,-8.4,1.84)],.15,'steel')
    m.roundpipe([(-10,-2.114,.64),(-10,-1.24,.64),(-10,-1.24,1.81)],.145,'steel')
    m.roundpipe([(-16.56,-1.057,1.52),(-15.86,-1.057,1.52),(-15.86,-1.057,5.82),(-18.11,-1.057,5.82),(-18.11,24,5.82)],.318,'silver',.71)
    for y in [3.8,9.7,16.7,23.3]:
        m.box(-18.11,y,.11,.78,.78,.46,'concrete')
        m.box(-18.11,y,.55,.274,.242,4.76,'graphite')
        m.box(-18.11,y,5.26,1.09,.32,.248,'steel')
        m.ring(-18.11,y,5.82,.329,.056,'gun','Y')
    collar(m,-15.86,-1.057,3.77,.421,'gun')

def compressor(m,x):
    z=3.23
    m.group('Compressor base %g'%x)
    plinth(m,x,-20.43,6.11,11.19)
    for s in SIDES:
        u=x+s*1.56
        m.box(u,-20.46,.49,.48,10.24,.54,'graphite')
        m.box(u,-20.46,1.027,.62,10.32,.11,'steel')
        for y in [-24.33,-21.53,-18.23,-16.32]:
            m.box(u,y,1.13,.565,.61,1.33,'electric' if y<-20 else 'ocean')
            m.box(u,y,1.13,.812,.86,.16,'steel')
            for dx in [-.33,.33]:m.cyl(u+dx,y,1.287,.044,.069,'silver',6)
    m.group('Motor %g'%x)
    def axial(a,b,r,k,end=None):m.rod((x,a,z),(x,b,z),r,k,64,end)
    axial(-25.14,-20.65,1.875,'electric')
    for i in range(46):
        a=i*tau/46
        m.rot(x+1.945*cos(a),-22.95,z+1.945*sin(a),.231,3.98,.084,'electric',(0,-a,0))
    for y in [-25.18,-20.75]:
        axial(y,y+.22,2.045,'navy')
    axial(-25.74,-25.17,1.63,'electric',2.01)
    axial(-25.81,-25.73,1.49,'graphite')
    m.ring(x,-25.801,z,1.488,.078,'steel','Y',56)
    for j in range(-9,10):
        m.box(x,-25.84,z+j*.149,2*sqrt(1.464**2-(j*.149)**2),.12,.068,'blue')
    axial(-20.65,-20.1,1.84,'electric',1.21)
    axial(-20.16,-18.49,.925,'gun')
    for i in range(23):
        a=i*tau/23
        m.rod((x+.936*cos(a),-20.11,z+.936*sin(a)),(x+.936*cos(a),-18.53,z+.936*sin(a)),.053,'galv',8)
    for y in [-20.06,-18.63]:flange(m,x,y,z,.89,'silver')
    m.group('Centrifugal casing %g'%x)
    axial(-18.63,-18.24,1.73,'ocean',2.258)
    axial(-18.24,-16.03,2.254,'fuelteal')
    axial(-16.04,-15.55,2.254,'fuelteal',1.36)
    axial(-15.56,-15.24,.972,'ocean',.5)
    for y in [-18.23,-16.08]:flange(m,x,y,z,2.255,'enamel')
    m.box(x,-17.18,z-.138,5.03,2.186,.28,'ocean',.08)
    for s in SIDES:
        for j in range(7):m.cyl(x+2.39*s,-18.12+j*.307,z+.14,.068,.087,'silver',6)
    # Suction enters the impeller axis. Discharge rises into the overhead header.
    u=x-3.57
    m.roundpipe([(u,-27.67,.8),(u,-14.14,.8),(u,-14.14,z),(x,-14.14,z),(x,-15.46,z)],.31,'blue',.78)
    for y in [-25.2,-20.8,-16.4]:
        m.box(u,y,.11,.51,.31,.39,'graphite')
        m.ring(u,y,.8,.332,.064,'steel','Y')
    gate(m,u,-23.33,.8,.31)
    m.cyl(x,-17.17,5.3,.619,.51,'enamel',36,.478)
    collar(m,x,-17.17,5.82,.576,'steel')
    m.cyl(x,-17.17,5.82,.399,1.49,'silver')
    for y in [-18.01,-16.33]:
        m.roundpipe([(x+2.1,y,z+.67),(x+2.76,y,z+.67),(x+2.76,y,.47)],.091,'brass')
        dial(m,x+2.76,y,2.5,.162)
    m.box(x+2.15,-22.75,2.16,.82,2.05,1.58,'blue',.085)
    for j in range(6): m.box(x+2.565,-22.75,2.48+.16*j,.05,1.7,.055,'navy')
    m.roundpipe([(x+2.21,-22.91,2.22),(x+2.21,-22.91,.47)],.115,'graphite')

def intake(m):
    m.group('Front couplings')
    for x,k in [(-11,'hazard'),(1,'blue')]:
        m.rod((x,-29.989,.8),(x,-29.78,.8),.487,'gun',32)
        m.rod((x,-30,.8),(x,-29.98,.8),.326,'black',28)
        m.ring(x,-29.964,.8,.35,.033,'silver','Y',32)
        m.rod((x,-29.79,.8),(x,-29.68,.8),.502,k,32)
        m.rod((x,-29.83,.8),(x,-29.31,.8),.347,k,32)
        for j in range(12):
            a=j*tau/12
            u=x+.429*cos(a)
            h=.8+.429*sin(a)
            m.rod((u,-29.997,h),(u,-29.634,h),.044,'inox',6)
        gate(m,x,-28.88,.8,.314)
        m.box(x,-29.47,.11,.48,.32,.365,'graphite')
    m.roundpipe([(-11,-29.4,.8),(-11,-27.67,.8),(-14.37,-27.67,.8)],.31,'hazard')
    m.rod((-11,-27.67,.8),(-3.57,-27.67,.8),.31,'hazard',24)
    m.roundpipe([(1,-29.4,.8),(1,-27.67,.8),(4.86,-27.67,.8),(4.86,-14.42,.8),(15.55,-14.42,.8)],.266,'blue')
    for y in [-25,-20,-16]:
        m.box(4.86,y,.11,.514,.32,.43,'gun')
    for x in (-10.8,0):compressor(m,x)
    m.group('High pressure discharge')
    m.roundpipe([(0,-17.17,7.31),(-16.42,-17.17,7.31),(-16.42,-8.4,7.31),(-16.42,-8.4,3.12),(-13.44,-8.4,3.12)],.413,'silver',1.12)
    for x in [-14.99,-8.45,-2.44]:
        m.rod((x-.118,-17.17,7.31),(x+.118,-17.17,7.31),.504,'steel',32)
    for y in [-15.54,-10.31]:
        m.box(-16.42,y,.11,.79,.83,.367,'concrete')
        m.box(-16.42,y,.47,.34,.31,6.26,'graphite')
        m.box(-16.42,y,6.69,1.29,.42,.22,'gun')
    for y in [-8.4,-1.24]:
        m.group('Separator %g'%y)
        drum(m,-9.47,y,3.12,1.932,7.18,'silver')
        for x in [-11.34,-7.6]:
            m.cyl(x,y,4.95,.312,.48,'zinc')
            collar(m,x,y,5.435,.409,'gun')
        m.rod((-9.47,y-1.85,3.12),(-9.47,y-2.19,3.12),.564,'gun',36)
        flange(m,-9.47,y-2.19,3.12,.568,'galv')
        m.rod((-9.47,y-2.25,3.12),(-9.47,y-2.33,3.12),.431,'steel',36)
        for u in [-12.4,-6.54]:
            m.box(u,y,.11,.68,4.04,.431,'concrete')
            m.box(u,y,.53,.32,3.25,1.59,'graphite')
            dial(m,u,y-1.836,3.94,.213)
        deck(m,-11.92,-7.02,y-.638,y+.638,5.69,'fb')
        for x in [-11.34,-7.6]:m.cyl(x,y,5.45,.162,.21,'steel')
        cage(m,-6.96,y-1.84,.13,5.69)
        deck(m,-7.2,-6.1,y-1.8,y+.64,5.69,'rb')
    m.roundpipe([(-5.04,-8.4,3.12),(-3.66,-8.4,3.12),(-3.66,-1.24,3.12),(-5.04,-1.24,3.12)],.371,'silver',.97)
    gate(m,-3.66,-4.82,3.12,.372)
    m.roundpipe([(-13.44,-1.24,3.12),(-14.73,-1.24,3.12),(-14.73,4.2,3.12),(-16.63,4.2,3.12),(-16.63,24,3.12)],.333,'silver',.65)

def filter_train(m):
    m.group('Filter walkway')
    deck(m,-8.4,-6.23,5.79,27.74,5.64,'rb')
    for u in [-8.18,-6.42]:
        m.box(u,16.765,5.22,.178,21.95,.291,'graphite')
        for y in [6.1,12.33,20.12,27.46]:
            m.box(u,y,.11,.684,.67,.38,'concrete')
            m.box(u,y,.49,.206,.224,4.78,'ocean')
            m.beam((u,y,4.04),(u,y+(1 if y<15 else -1),5.28),.118,.131,'gun')
    # Stair rises along the front of the gallery.
    for s in SIDES:
        y=4.964+s*.786
        m.beam((-15.32,y,.12),(-8.4,y,5.55),.18,.19,'gun')
        rail(m,(-15.32,y,.24),(-8.4,y,5.64),1.026,'hazard')
    for i in range(29):
        x=-15.32+6.92*(i+.5)/29
        z=.11+5.53*(i+1)/29
        m.box(x,4.964,z-.092,.264,1.64,.093,'steel')
        m.box(x-.113,4.964,z,.049,1.64,.019,'hazard')
    deck(m,-8.4,-6.23,4.13,5.79,5.64,'fr')
    for i,y in enumerate([8.6,16.3,24]):
        x=-11.62
        m.group('Pressure filter '+str(i+1))
        m.cyl(x,y,.11,3.349,.47,'concrete',64)
        m.cyl(x,y,.58,2.839,1.88,'ocean',64)
        for a in range(20):
            t=tau*a/20
            m.rot(x+2.913*cos(t),y+2.913*sin(t),1.036,.401,.134,.92,'gun',(0,0,t))
        collar(m,x,y,2.452,3.01,'graphite',.224,30)
        m.cyl(x,y,2.49,2.94,12.72,'fuelteal',64)
        for h in [2.62,6.88,11.04,15.21]:
            m.cyl(x,y,h,2.982,.058,'ocean',64)
        m.oval(x,y,15.18,2.94,2.94,1.55,'enamel',64)
        collar(m,x,y,15.2,3.051,'steel',.191,32)
        for t in [0,-pi/2]:
            pt=lambda r:(x+r*cos(t),y+r*sin(t),6.85)
            m.rod(pt(2.78),pt(3.23),.621,'ocean',40)
            m.rod(pt(3.17),pt(3.37),.766,'steel',40)
            m.rod(pt(3.35),pt(3.42),.578,'enamel',40)
            for j in range(12):
                a=j*tau/12
                off=Vector((-sin(t)*.669*cos(a),cos(t)*.669*cos(a),.669*sin(a)))
                m.rod(Vector(pt(3.335))+off,Vector(pt(3.442))+off,.051,'silver',6)
        # Top service ring, clear of the caged ladder on the east side.
        for j in range(48):
            a=tau*j/48
            u,v=cos(a),sin(a)
            m.rot(x+2.96*u,y+2.96*v,15.477,1.148,.472,.121,'gun',(0,0,a))
            if j%4==0:m.beam((x+2.85*u,y+2.85*v,14.55),(x+3.44*u,y+3.44*v,15.415),.14,.12,'steel')
            if j in [2,3,4]:continue
            if j%2==0:m.cyl(x+3.483*u,y+3.483*v,15.484,.042,1.147,'hazard',8)
            for h in [16.02,16.59]:
                m.rod((x+3.483*cos(a-pi/48),y+3.483*sin(a-pi/48),h),(x+3.483*cos(a+pi/48),y+3.483*sin(a+pi/48),h),.043,'hazard',8)
        cage(m,-8.29,y+1.37,5.63,15.53,1)
        for h in [6.4,9.1,12.4,15.35]:
            m.box(-8.744,y+1.37,h,1.122,.178,.093,'steel')
        m.rod((-16.63,y,3.12),(-14.42,y,3.12),.308,'zinc',24)
        m.rod((-15.37,y,3.12),(-15.16,y,3.12),.416,'gun',24)
        m.box(-16.63,y,.11,.326,.326,2.75,'steel')
        m.roundpipe([(x,y,16.41),(x,y,18.25),(-16.26,y,18.25),(-16.26,y,5.82),(-18.11,y,5.82)],.339,'silver',1.01)
        for z in [9.85,13.74]:
            m.box(-15.39,y,z,1.93,.233,.162,'graphite')
            collar(m,-16.26,y,z+.092,.38,'gun')
        collar(m,x,y,16.87,.51,'steel')

def tank(m,index,y):
    x=11.54
    h=14.17
    m.group('Buffer roof '+str(index))
    m.cyl(x,y,.11,5.18,.56,'concrete',72)
    d=(h-.67)/10
    for j in range(10):
        if j<5:
            m.group('FuelShell'+str(index))
            m.cyl(x,y,.67+j*d,4.934,d,'gaspaint' if index==1 else 'liquidpaint',80)
        else:
            m.group('Upper courses '+str(index))
            m.cyl(x,y,.67+j*d,4.934,d,m.vary('zinc'),80)
        m.group('Buffer roof '+str(index))
        m.cyl(x,y,.67+j*d,4.975,.066,'steel',80)
    m.cyl(x,y,h-.1,5.041,.14,'gun',80)
    m.cyl(x,y,h,4.99,.897,'galv',80,.434)
    m.cyl(x,y,h+.85,.56,.443,'zinc',32)
    collar(m,x,y,h+1.29,.643,'gun',.107,10)
    for i in range(24):
        a=i*pi/12
        m.rod((x+.44*cos(a),y+.44*sin(a),h+.889),(x+4.96*cos(a),y+4.96*sin(a),h+.037),.032,'inox',8)
    end=tank_stairs(m,x,y,h)
    for i in range(1,47):
        a=end+i*pi/24
        b=a+pi/24
        if i%2:m.cyl(x+4.924*cos(a),y+4.924*sin(a),h,.037,1.064,'hazard',8)
        for dz in [.51,1.05]:
            m.rod((x+4.924*cos(a),y+4.924*sin(a),h+dz),(x+4.924*cos(b),y+4.924*sin(b),h+dz),.039,'hazard',8)
    for a,b in [(6.78,4.36),(16.31,18.36)]:
        m.rod((a,y,1.63),(b,y,1.63),.202,'silver',24)
        m.rod((a+.45*(b-a),y,1.63),(a+.55*(b-a),y,1.63),.294,'gun',24)

def thermal(m):
    for i,y in enumerate([8.88,22.15],1):tank(m,i,y)
    m.group('Feed pumps')
    for x in [9.08,15.55]:
        plinth(m,x+1.02,-11.93,5.02,2.37)
        drive(m,x+1.8,-11.93,1.534,'electric',2.83,.841)
        m.rod((x-.903,-11.93,1.534),(x+.422,-11.93,1.534),.874,'enamel',32)
        for d in [-.68,.23,1.05,2.76]:
            m.box(x+d,-11.93,.49,.27,1.46,.63,'navy')
        m.roundpipe([(x,-14.42,.8),(x,-11.93,.8),(x,-11.93,1.321)],.239,'blue')
        m.roundpipe([(x,-11.93,2.2),(x,-11.93,3.01),(x,-9.87,3.01),(x,-9.87,1.63)],.206,'hazard')
        gate(m,x,-10.94,3.01,.206)
    m.roundpipe([(9.08,-9.87,1.63),(18.36,-9.87,1.63),(18.36,22.15,1.63)],.21,'hazard')
    m.roundpipe([(4.36,22.15,1.63),(4.36,-6.5,1.63),(6.9,-6.5,1.63),(6.9,-6.5,2.28),(8.21,-6.5,2.28)],.21,'hazard')
    for u in [4.36,18.36]:
        for v in [-5,1.2,7.3,13,19.4]:
            m.box(u,v,.11,.36,.36,1.32,'gun')
            m.ring(u,v,1.63,.226,.059,'steel','Y',20)
        for v in [5.2,18.41]:gate(m,u,v,1.63,.212)
    m.group('Shell tube exchanger')
    drum(m,12,-6.5,2.28,1.213,6.71,'silver')
    for x in [9.04,14.96]:
        m.rod((x-.122,-6.5,2.28),(x+.122,-6.5,2.28),1.365,'gun',48)
        for j in range(24):
            a=tau*j/24
            m.rod((x-.19,-6.5+1.279*cos(a),2.28+1.279*sin(a)),(x+.19,-6.5+1.279*cos(a),2.28+1.279*sin(a)),.048,'galv',6)
    m.roundpipe([(15.96,-6.5,2.28),(17,-6.5,2.28),(17,-1.05,2.28),(14.54,-1.05,2.28)],.286,'hazard')
    m.group('Vaporisation skid')
    plinth(m,11.61,-.5,8.77,5.23)
    for x in [8.52,12.94]:
        m.box(x,-.52,.49,.293,3.24,4.512,'navy')
        for z in [1.1,4.28]:m.rod((x,-1.74,z),(x+1,-1.74,z),.097,'steel')
    for i in range(17):
        m.box(8.77+.246*i,-.52,1.02,.152,2.67,3.57,'galv' if i%2 else 'steel',.052)
    for z in [1.2,4.34]:
        for v in [-1.68,.65]:m.rod((8.43,v,z),(13.173,v,z),.117,'graphite',20)
    vessel(m,14.66,-.45,.49,.875,4.16,'inox','gun')
    m.rod((13,-.45,2.51),(14.09,-.45,2.51),.305,'silver',24)
    for v in [-2.97,2.0]:
        rail(m,(7.34,v,.49),(15.89,v,.49),1.09,'hazard')
    # Longitudinal spine. Walkway has a clear outside lane with a ladder at its foot.
    m.group('Central rack')
    deck(m,-2.65,-1.04,-11.23,26.54,5.98,'lrb')
    for y in [-10.96,-5.67,3.52,9.3,15.28,21.04,26.36]:
        for x in [-2.51,2.962]:
            m.box(x,y,.11,.723,.735,.416,'concrete')
            m.box(x,y,.52,.255,.233,5.247,'graphite')
            m.beam((x,y,4.47),(x+(-1 if x>0 else 1),y,5.53),.15,.13,'steel')
        m.box(.226,y,5.536,5.83,.251,.312,'ocean')
        if 0<y<24:
            m.box(1.02,y,3.64,2.06,.151,.194,'steel')
            m.box(.002,y,3.66,.115,.139,1.89,'graphite')
            m.box(2.04,y,3.66,.115,.139,1.89,'graphite')
            m.box(1.32,y,3.81,.151,.166,.893,'steel')
            for x,h in [(.46,8.54),(1.32,9.28)]:
                m.box(x,y,5.83,.153,.178,h-6.025,'graphite')
                m.ring(x,y,h,.201,.038,'gun','Y',20)
    for x in [-2.47,-1.18]:
        m.box(x,7.655,5.615,.182,37.76,.271,'steel')
    # Access is by a caged end ladder to keep the compressor aisle clear.
    cage(m,-1.843,-11.41,.12,5.98)
    for x,h in [(.46,8.54),(1.32,9.28)]:
        for y in [6.89,12.7,18.92,23.15]:
            m.rod((x,y-.108,h),(x,y+.108,h),.269,'gun',24)

    # Guarded cable tray over the access aisle.
    for j in range(55):
        m.box(.859,-10.91+.687*j,5.827,1.87,.661,.126,'zinc')
    m.box(.859,-10.91,5.42,1.73,.214,.419,'steel')

def control_house(m):
    m.group('Control house')
    plinth(m,12.67,-22.05,9.73,9.03)
    for s in SIDES:
        open_wall(m,s,12.67+s*4.63,-26.34,-17.76,.49,5.44,'brick',
            [(v,1.82,3.32,2.25,5,3) for v in [-24.08,-20.02]])
    wall(m,12.67,-17.76,.49,9.24,4.95,'brick')
    wall(m,8.43,-26.34,.49,.772,4.95,'brick')
    wall(m,9.747,-26.34,3.58,1.89,1.86,'brick')
    open_wall(m,0,-26.34,10.69,17.28,.49,5.44,'brick',[(13.96,1.82,5.14,2.25,7,3)])
    m.box(9.747,-26.34,.49,1.89,.11,3.12,'gun')
    m.box(9.747,-26.414,.53,1.733,.054,2.959,'zinc')
    m.box(10.33,-26.49,1.91,.36,.12,.062,'brass')
    m.box(9.747,-26.54,3.644,2.11,.82,.161,'steel')
    for i in range(3):m.box(9.747,-26.69-.364*i,.11,2.18,.37,.389-.127*i,'concrete')
    rail(m,(8.681,-26.55,.51),(8.681,-27.66,.13))
    m.box(12.67,-22.05,5.39,9.79,9.11,.227,'concrete')
    flat_seams(m,12.67,-22.05,5.622,9.46,8.91)
    for s in SIDES:
        m.box(12.67,-22.05+4.43*s,5.61,9.63,.167,.267,'steel')
        m.box(12.67+4.71*s,-22.05,5.61,.22,8.89,.267,'steel')
        u=12.67+4.844*s
        m.roundpipe([(u-s*.34,-18.15,5.74),(u,-18.15,5.74),(u,-18.15,.47),(u+s*.267,-18.15,.16)],.09,'steel')
    for v in [-24.55,-22.05,-19.55]:
        m.box(12.61,v,5.635,3.48,2.174,.238,'gun')
        m.box(12.61,v,5.85,3.3,2.087,.979,'galv',.089)
        for j in range(6):m.box(12.61,v-1.045,6.01+j*.113,2.841,.071,.057,'gun')
        m.cyl(12.61,v,6.824,.803,.127,'steel',36)
        m.cyl(12.61,v,6.95,.721,.039,'graphite',36)
        for j in range(-6,7):m.box(12.61+j*.103,v,6.987,.04,2*sqrt(.714**2-(j*.103)**2),.02,'silver')
        m.roundpipe([(14.07,v,6.26),(15.21,v,6.26),(15.21,v,5.59)],.281,'zinc',.44)

views={
 'standalone':((0,0,5.4),(.37,-1,.94),69,(1800,1980)),
 'attached':((16,0,8.2),(.63,-1,1.5),157,(2496,2190)),
 'connections':((20.2,-30.12,1.99),(.25,-1,1.81),12,(1810,1392)),
 'detail':((37,-31,6.3),(.51,-1,1.25),75,(1920,1730))}

def camera(sc,name):view(sc,name,*views[name])

def build():
    OUT.mkdir(parents=True,exist_ok=True)
    m=Studio(KEY,1)
    for fn in [pad,manifold,intake,filter_train,thermal,control_house]:fn(m)
    tris=m.finish()
    sc=studio(False)
    sc['model']=KEY
    sc['triangles']=tris
    sc['footprint_m']=[40,60]
    for name,xyz in PORTS.items():
        ob=bpy.data.objects.new('Port_'+name,None)
        ob.location=xyz
        ob.empty_display_size=.25
        sc.collection.objects.link(ob)
    camera(sc,'standalone')
    save(BLOCK)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=studio(True)
    root=bpy.data.objects.new('Front right conditioner',None)
    sc.collection.objects.link(root)
    root.location=LOCATION
    bank=bpy.data.collections.new('Fuel conditioning')
    for item in library(BLOCK,lambda n:n not in ('standalone','Day','Front strip','Silver rim','Skylight','Ground')):
        if item.type in ('MESH','EMPTY'):bank.objects.link(item)
    root.instance_type='COLLECTION'
    root.instance_collection=bank
    for name in ['connections','detail','attached']:camera(sc,name)
    save(ASSEMBLY)

def check():
    bpy.ops.wm.open_mainfile(filepath=str(BLOCK))
    sc=bpy.context.scene
    size=bounds([o for o in sc.objects if o.type=='MESH' and o.name!='Ground'])
    assert size[:2]==[[-20,20],[-30,30]] and size[2][0]==0 and size[2][1]<40,size
    report=dict(bounds_m=size,triangles=sc['triangles'],bays={})
    for key,(x,y,z) in PORTS.items():
        assert (sc.objects['Port_'+key].location-Vector((x,y,z))).length<.0001
        if key.endswith('_in'):
            assert any((p.center-Vector((x,y,z))).length<.0001 and p.normal.y<-.99 for p in sc.objects['Front couplings'].data.polygons)
    bpy.ops.wm.open_mainfile(filepath=str(ASSEMBLY))
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert all(not lib.is_missing and lib.filepath.startswith('//') for lib in bpy.data.libraries)
    host=bpy.data.collections['Installed gas power plant'].objects
    root=sc.objects['Front right conditioner']
    assert (root.location-LOCATION).length<.0001
    parts=root.instance_collection.objects
    for sign in SIDES:
        for y in [-30,30]:
            name=('east' if sign==1 else 'west')+('_south' if y<0 else '_north')
            transform=Matrix.Translation((40*sign,y,0))@Matrix.Rotation(pi if sign<0 else 0,4,'Z')
            errors=[]
            for i in range(5):
                point=Vector((20*sign,y+sign*(i-2)*1.057,1.52))
                assert (transform@parts['Port_service_'+str(i)].location-point).length<.0001
                a=ring(host['Transfer station / '+name],Matrix.Identity(4),point,.296,24,sign)
                b=ring(parts['Service manifold'],transform,point,.296,24,-1)
                err=max(min((u-v).length for v in b) for u in a)
                assert err<.0001,(name,i,err)
                errors.append(round(err*1000,5))
            report['bays'][name]={'rim_error_mm':errors}
    print(report)
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'render' not in args:
        build()
        check()
    for name in args:
        if name=='export':
            import runpy
            bpy.ops.wm.open_mainfile(filepath=str(BLOCK))
            runpy.run_path(str(Path(__file__).with_name('export_core.py')))
        if name not in views:continue
        path=BLOCK if name=='standalone' else ASSEMBLY
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=views[name][-1]
        sc.cycles.samples=2 if 'draft' in args else 7
        sc.render.resolution_percentage=44 if 'draft' in args else 100
        sc.render.filepath=str(OUT/(name+'.png'))
        bpy.ops.render.render(write_still=True)
