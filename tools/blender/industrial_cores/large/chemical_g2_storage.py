"""Twin 14 m stainless tanks. Raised services turn outside the shell courses."""
from equipment import *
from polymer_finish import union
from chemical_halls import BACK, STEP
from plant_chemical import ground_manifold

TX,TY,R=9.,18.41,7.
BASE=.6
TOP=BASE+14.6
HALL=BACK-2*STEP


def edge_rack(m,x,start,end,n):
    # Carry the five lines on a vertical comb past the widest point of each tank.
    sign=1 if x>0 else -1
    outer=19.43*sign
    for j in range(n):
        u=x+(j-2)*.382
        r=(.158,.108,.137,.16,.158)[j]
        h=3.988+r
        level=h+(2-j)*sign*.531
        m.roundpipe([(u,start-.62,.115),(u,start-.62,h),(u,8.51,h),
                     (u,10.05,level),(outer,13.32,level),(outer,23.4,level),
                     (u,26.51,level),(u,27.66,h),(u,end+.62,h),(u,end+.62,.115)],
                    r,('inox','steel','viridian','silver','brass')[j],.53)
        for y in (14.1,18.41,22.72):
            m.rod((outer,y-.062,level),(outer,y+.062,level),r+.041,'gun',16)
        for y in (-50,-44,-38,-23,-17,-11,-5,1,7,36,42,48,54):
            m.rod((u,y-.071,h),(u,y+.071,h),r+.046,'gun',16)
    for v in (-56,-50,-44,-38,-33.57,-26.49,-20,-14,-8,-2,4,8.22,33.51,39,45,51,56):
        for s in SIDES:
            u=x+s*1.095
            m.box(u,v,.109,.368,.426,.341,'concrete')
            m.box(u,v,.45,.144,.165,3.354,'ink')
            m.beam((u,v,3.07),(u-s*.66,v,3.86),.119,.119,'steel')
        m.box(x,v,3.78,2.354,.188,.21,'ink')
    for v in (13.95,18.26,22.57):
        x=19.84*sign
        m.box(x,v,.11,.306,.468,.318,'concrete')
        m.box(x,v,.423,.146,.204,5.074,'ink')
        for i in range(-2,3):
            m.box(sign*19.49,v,3.889+i*.531,.798,.168,.099,'steel')


def tank(m,s):
    x=s*TX
    m.group('Tank foundation %d'%s)
    m.cyl(x,TY,.104,R+.234,.418,'concrete',144)
    m.cyl(x,TY,.521,R+.081,.079,'graphite',144)
    for i in range(36):
        a=i*tau/36
        m.rot(x+R*cos(a),TY+R*sin(a),.759,.248,.28,.309,'steel',(0,0,a))
        m.cyl(x+(R+.09)*cos(a),TY+(R+.09)*sin(a),.526,.045,.296,'gun',8)
    m.group('Rolled shell %d'%s)
    # Single continuous shell, with staggered vertical welds and horizontal seams.
    m.cyl(x,TY,BASE,R,TOP-BASE,'duplex',144)
    m.group('Tank courses %d'%s)
    pitch=(TOP-BASE)/9
    for j in range(9):
        z=BASE+pitch*j
        m.cyl(x,TY,z,R+.026,.054,'titanium',144)
        for i in range(12):
            a=(i+.5*(j%2))*tau/12
            m.rot(x+R*cos(a),TY+R*sin(a),z+pitch/2,.026,.042,pitch-.02,'duplex:0.83',(0,0,a))
    for z,h,k in [(.63,.36,'ink'),(1.02,.098,'aqua'),(TOP-.48,.323,'ink'),(TOP-.16,.078,'aqua'),(TOP-.08,.08,'silver')]:
        m.cyl(x,TY,z,R+.046,h,k,144)
    m.group('Tank roof %d'%s)
    m.cyl(x,TY,TOP-.054,R+.053,.069,'brushedCap',144)
    for i in range(32):
        a=tau*i/32
        m.rot(x+(R/2+.233)*cos(a),TY+(R/2+.233)*sin(a),TOP+.018,R-.54,.038,.034,'silver',(0,0,a))
    m.cyl(x,TY,TOP,.534,.066,'titanium',40)
    for u,v,r,vent in [(x-2.54*s,TY+2.77,.47,True),(x+2.1*s,TY-4.39,.69,False)]:
        m.cyl(u,v,TOP,r+.153,.097,'gun',40)
        m.cyl(u,v,TOP+.09,r,.921 if vent else .238,'titanium',40)
        if vent:
            m.cyl(u,v,TOP+.941,r+.023,.29,'graphite',40)
            for j in range(3):m.cyl(u,v,TOP+.992+j*.115,r+.098,.037,'bright',40)
            m.cyl(u,v,TOP+1.224,r+.144,.126,'silver',40,.29)
        else:
            collar(m,u,v,TOP+.3,r+.043,'silver',.14,18)
            m.cyl(u,v,TOP+.38,r-.02,.06,'duplex',40)
            for q in SIDES:
                m.tube([(u-.22,v+q*.44,TOP+.4),(u-.22,v+q*.44,TOP+.57),
                        (u+.22,v+q*.44,TOP+.57),(u+.22,v+q*.44,TOP+.4)],.034,'gun')
    # Leave openings at the ladder and the centre crossover.
    def pt(a,z):return (x+(R-.125)*cos(a),TY+(R-.125)*sin(a),TOP+z)
    for i in range(80):
        a=i*tau/80
        if i in (59,60) or (i in (39,40) if s>0 else i in (79,0)):continue
        b=a+tau/80
        if i%2==0 or i in (1,41,61):m.rod(pt(a,0),pt(a,1.087),.044,'steel',8)
        if i in (58,38,78):m.rod(pt(b,0),pt(b,1.087),.044,'steel',8)
        for h in (.51,1.075):m.rod(pt(a,h),pt(b,h),.038,'titanium',8)
    m.group('Tank ladder %d'%s)
    cage(m,x,TY-R-.393,.11,TOP)
    for u in (x-.28,x+.28):
        for j in range(7):m.box(u,TY-R-.18,1.51+j*2.085,.082,.479,.099,'steel')
        m.tube([(u,TY-R-.393,TOP+.772),(u,TY-R-.393,TOP+1.115),
                (u,TY-R+.11,TOP+1.115),(u,TY-R+.11,TOP+.02)],.045,'silver')
    m.box(x,TY-R-.171,TOP-.073,.861,.565,.081,'steel')
    # Three independently flanged front and rear connections on each shell.
    m.group('Tank feed %d'%s)
    for j in range(3):
        u=s*(11+(j-1)*.81)
        h=(3.81,5.32,6.72)[j]
        rim=TY-sqrt(R**2-(u-x)**2)
        v=3.24+.955-j*.382
        m.roundpipe([(u,v,8.047),(u,v,h),(u,rim+.205,h)],.137,'stainless',.31)
        union(m,(u,rim-.61,h),(0,1,0),.151,8)
        m.rod((u,rim-.121,h),(u,rim+.167,h),.288,'steel',32)
        u=s*11+(j-1)*.81
        z=TY+sqrt(R**2-(u-x)**2)
        m.roundpipe([(u,z-.192,4.62),(u,HALL-1.38,4.62),(u,HALL-1.38,3.276)],.137,'stainless',.29)
        union(m,(u,z+.734,4.62),(0,1,0),.137,8)
        m.rod((u,z-.157,4.62),(u,z+.13,4.62),.295,'steel',32)
    for rear in (False,True):ground_manifold(m,11*s,rear,HALL)


def storage(m):
    for s in SIDES:tank(m,s)
    m.group('Tank crossover')
    gap=TX-R
    deck(m,-gap-.166,gap+.166,TY-.604,TY+.604,TOP,'fb')
    for s in SIDES:
        y=TY+s*.486
        m.box(0,y,TOP-.308,2*gap+.176,.135,.192,'ink')
        for side in SIDES:
            m.beam(((gap+.05)*side,y,TOP-1.191),((gap-.89)*side,y,TOP-.213),.137,.158,'steel')
