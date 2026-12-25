"""Open-cycle paired turbine trains. The compressor and generator have separate shafts."""
from yard import *
palette.update(casing='297687', hotcase='889BA4', indigo='30588A',insulation='B6BABA',zinc='8197A7',hazard='F7AB16')
palette.update(ocean='165569',band='B37045')
metals.update(['ocean','band','casing','hotcase','indigo','insulation','zinc','hazard'])
H=4.42
ROWS=(-34.2,1.3)
AXES=(-8.4,2.25)

def flange(m,x,y,h,r,k):
    m.rod((x,y-.091,h),(x,y+.091,h),r+.153,k,48)
    m.rod((x,y-.024,h),(x,y+.024,h),r+.164,'iron',48)
    for j in range(20):
        a=j*pi/10
        u=x+(r+.077)*cos(a); z=h+(r+.077)*sin(a)
        m.rod((u,y-.156,z),(u,y+.156,z),.046,'silver',6)

def casing(m,x,y,start,end,r,R,k):
    # Fabricated axial casings, split horizontally so the top can be lifted for service.
    m.rod((x,y+start,H),(x,y+end,H),r,k,56,R)
    flange(m,x,y+start,H,r,k);flange(m,x,y+end,H,R,k)
    for i in range(1,5):
        v=y+start+(end-start)*i/5
        radius=r+(R-r)*i/5
        m.rod((x,v-.048,H),(x,v+.048,H),radius+.083,k,48)
    for s in SIDES:
        m.beam((x+s*r,y+start,H),(x+s*R,y+end,H),.36,.203,k)
        for j in range(13):
            m.cyl(x+s*(r+(R-r)*j/12+.083),y+start+(end-start)*j/12,H-.164,.053,.33,'inox',6)
        m.ring(x+s*.52,y+(start+end)*.5,H+(r+R)*.5,.142,.048,'steel','Y',12)

def inlet(m,x,y):
    # Air passes through the weather louvres and a tapered transition into the compressor.
    m.group('Air filter house %g %g'%(x,y))
    v=y-21.62
    for s in SIDES:
        for t in SIDES:
            m.box(x+2.92*s,v+1.21*t,.11,.72,.73,.4,'concrete')
            m.box(x+2.92*s,v+1.21*t,.51,.268,.268,2.024,'graphite')
        m.beam((x+2.92*s,v-1.21,.53),(x+2.92*s,v+1.21,2.46),.12,.12,'steel')
    m.box(x,v,2.49,6.57,3.12,4.67,'zinc',.112)
    for i in [-1,0,1]:
        u=x+i*2.11
        m.box(u,v-1.564,2.7,2.01,.104,4.22,'graphite')
        for j in range(11):
            m.rot(u,v-1.665,2.9+j*.367,2.01,.424,.094,'galv',(-.46,0,0))
    for j in range(17):m.box(x-3.14+.393*j,v,7.157,.053,3.136,.052,'steel')
    for s in SIDES:
        for j in range(7):m.box(x+s*3.279,v-1.33+j*.44,2.51,.081,.055,4.61,'steel')
    m.rod((x,v+1.47,H),(x,y-18.4,H),2.36,'silver',48,1.97)
    m.rod((x,y-19.18,H),(x,y-18.88,H),2.194,'gun',48)
    for s in SIDES:
        m.beam((x+2.92*s,v-1.21,.54),(x+1.02*s,v-1.21,2.51),.133,.115,'steel')
        m.box(x+2.92*s,v-1.21,.518,.428,.423,.116,'steel')

def alternator(m,x,y):
    m.group('Alternator %g %g'%(x,y))
    for s in SIDES:
        m.box(x+s*1.36,y+5.37,.48,1.1,5.77,2.64,'concrete',.13)
        m.box(x+s*1.36,y+5.37,3.1,1.19,5.95,.28,'indigo')
    m.rod((x,y+2.71,H),(x,y+8,H),2.548,'ocean',48)
    for i in range(32):
        a=i*pi/16
        m.rot(x+2.596*cos(a),y+5.32,H+2.596*sin(a),.209,4.42,.073,'indigo',(0,-a,0))
    for v in [2.79,3.09,7.59,7.887]:
        m.rod((x,y+v-.084,H),(x,y+v+.084,H),2.671,'band',48)
    for v in [2.33,8.02]:
        m.rod((x,y+v,H),(x,y+v+.46,H),1.36,'indigo',40)
    m.box(x,y+5.35,6.85,2.14,4.12,.69,'blue',.105)
    for i in range(13):m.box(x,y+3.63+i*.28,7.515,1.87,.16,.076,'navy')
    m.box(x+2.15,y+6,3.41,1.21,2.21,1.71,'steel',.08)
    for i in range(3):
        u=x+2.54-i*.31
        m.roundpipe([(u,y+6,3.44),(u,y+6,.31),(u,y+8.3,.31),(u,y+8.3,.11)],.104,'black')
    m.group('Power shaft %g %g'%(x,y),(x,y+1.78,H))
    m.rod((x,y+.82,H),(x,y+2.51,H),.447,'inox',32)
    flange(m,x,y+1.9,H,.56,'indigo')

def train(m,x,y):
    inlet(m,x,y)
    # The station has shorter continuous foundations than the long bay skids.
    # Enlarge its filter house around the inlet axis, keeping all feet on grade.
    m.m.vertices=[(x+(u-x)*1.206,v,.11+(z-.11)*1.156) for u,v,z in m.m.vertices]
    for i in (-1,1):
        m.box(x+i*3.85,y-21.62,2.882,.207,3.32,5.43,'ocean')
    m.box(x,y-21.62,8.316,8.1,3.38,.208,'ocean')
    m.box(x,y-23.3,8.053,7.6,.15,.213,'band')
    m.group('Bearing pedestals %g %g'%(x,y))
    plinth(m,x,y-5.43,5.72,28.4)
    for d in [-17.88,-14.32,-10.23,-7.01,-2.29,.25]:
        for s in SIDES:
            m.box(x+1.31*s,y+d,.49,.995,.88,2.88,'concrete',.086,.84)
            m.box(x+1.31*s,y+d,3.28,.89,.97,.354,'gun')
        m.box(x,y+d,3.54,3.353,.94,.42,'steel',.036)
    m.group('Axial compressor %g %g'%(x,y))
    casing(m,x,y,-18.48,-14.18,2.417,1.86,'ocean')
    m.group('Combustors %g %g'%(x,y))
    m.rod((x,y-14.18,H),(x,y-10,H),1.198,'iron',48)
    for j in range(10):
        a=j*tau/10
        def at(d,r):return (x+r*cos(a),y+d,H+r*sin(a))
        m.rod(at(-13.67,2.29),at(-10.16,1.83),.548,'hotcase',24,.39)
        for v in (-13.59,-13.25,-11.36):
            m.rod(at(v,2.29-(v+13.67)*.131),at(v+.108,2.276-(v+13.67)*.131),.573-(v+13.67)*.045,'inox',20)
        m.tube([at(-13.68,2.29),at(-13.96,2.29),at(-13.96,2.94)],.064,'silver',8)
    m.ring(x,y-13.96,H,2.94,.118,'hazard','Y',40)
    m.group('HP turbine %g %g'%(x,y))
    casing(m,x,y,-10.05,-7.32,1.94,2.42,'ocean')
    m.rod((x,y-7.32,H),(x,y-6.75,H),1.65,'gun',40)
    m.group('LP turbine %g %g'%(x,y))
    casing(m,x,y,-6.83,-2.25,2.42,3.186,'ocean')
    for v,r in [(-9.83,2.004),(-7.62,2.401),(-6.51,2.483),(-2.68,3.124)]:
        m.rod((x,y+v-.093,H),(x,y+v+.093,H),r+.086,'band',56)
    # Deep forged stiffeners along the crown of the low-pressure barrel.
    for j in range(1,10):
        a=pi*j/10
        m.beam((x+2.531*cos(a),y-6.43,H+2.531*sin(a)),
               (x+3.139*cos(a),y-2.83,H+3.139*sin(a)),.125,.119,'zinc')
    for v in (-6.47,-3.47):
        m.roundpipe([(x+1.54,y+v,5.21),(x+3.223,y+v,5.21),(x+3.223,y+v,1.55),(x+2.265,y+v,1.55)],.084,'inox')
        m.cyl(x+3.223,y+v,3.76,.151,.526,'brass')
    m.rod((x+2.265,y-6.49,1.55),(x+2.265,y-3.46,1.55),.149,'steel',16)
    for v in (-6.18,-3.82):
        m.box(x+2.265,y+v,.49,.149,.25,1.007,'gun')
    m.roundpipe([(x+2.265,y-5,1.55),(x+2.265,y-5,.856),(x+2.265,y-9,.856)],.158,'steel')
    m.box(x+2.212,y-9.39,.491,1.13,1.432,1.282,'casing',.066)
    drive(m,x+2.19,y-9.31,2.082,'navy',.952,.297)
    # Lube oil return and instrument lines on the fixed frame.
    for j in range(3):
        u=x+1.86+j*.288
        m.roundpipe([(u,y-9.58,1.1),(u,y-10.02,1.1),(u,y-10.02,1.42+j*.197),
                     (u,y-16.43,1.42+j*.197),(u,y-16.43,2.134),(x+1.26,y-16.43,2.134)],.071,'inox')
        for v in [-11.8,-15.23]:m.rod((u,y+v,1.42+j*.197),(u,y+v+.128,1.42+j*.197),.122,'gun')
    for v in [-11.8,-15.23]:
        m.box(x+2.224,y+v,.482,.145,.133,.82,'gun')
        m.box(x+2.224,y+v,1.244,1.007,.153,.103,'steel')
    m.roundpipe([(x+1.136,y-16.43,2.134),(x+1.136,y-16.43,3.62)],.239,'gun')
    m.rod((x+1.136,y-16.43,2.134),(x+1.39,y-16.43,2.134),.232,'gun')
    transition(m,x,y)
    alternator(m,x,y)
    m.group('Maintenance walk %g %g'%(x,y))
    u=x-4.055
    deck(m,u-.64,u+.64,y-18.38,y-2.62,3.87,'lf')
    for v in [-17.72,-13.2,-8.1,-3.12]:
        m.box(u,y+v,.11,.19,.27,3.62,'graphite')
        m.beam((u,y+v,2.41),(u+.59,y+v,3.76),.13,.124,'steel')
    ladder(m,u,y-2.48,.11,4.76)
    rail(m,(u+.64,y-18.38,3.87),(u+.64,y-2.62,3.87),.98,'steel')
    # Opposite access landing and valve station, leaving the centreline clear.
    u=x+4.191
    deck(m,u-.596,u+.596,y-12.29,y-2.83,2.96,'rf')
    ladder(m,u,y-2.72,.11,3.93)
    for v in [-11.95,-7.4,-3.23]:
        m.box(u,y+v,.11,.56,.45,.27,'concrete')
        m.box(u,y+v,.38,.179,.184,2.5,'graphite')
        for s in SIDES:m.beam((u,y+v,1.96),(u+.563*s,y+v,2.82),.094,.096,'gun')
    m.box(u,y-11.84,2.963,1.023,.387,1.239,'steel',.041)
    panel(m,u,y-12.06,3.6,.782,.562)
    u=x-4.055
    for d in (-15,-10,-5):
        m.box(u+.576,y+d,3.87,.091,.091,1.057,'steel')
        panel(m,u+.552,y+d,4.64,.47,.57)

def transition(m,x,y,end=10.7):
    m.group('Exhaust transition %g %g'%(x,y))
    m.rod((x,y-2.25,H),(x,y+1.26,H),3.193,'insulation',48,2.36)
    for v in [-1.99,-1.01,0,.94]:m.ring(x,y+v,H,3.193-.237*(v+2.25),.057,'steel','Y',48)
    if x<0:
        m.box(x,y,5.16,3.38,2.57,4.87,'insulation',.14)
        for h in [7.26,8.85]:
            m.box(x,y,h,3.49,2.66,.128,'gun')
        # Overpass clears the companion turbine, with its own support bent.
        for v in [y-1.74,y+1.74]:
            m.box(-3,v,.11,.72,.72,.47,'concrete')
            m.box(-3,v,.58,.319,.319,8.71,'graphite')
        m.box(-3,y,9.18,.518,4.02,.296,'steel')
        duct(m,x-1.68,end,y,10.93,2.92)
    else:
        duct(m,x+1.22,end,y,5.19,3.12)

def duct(m,left,right,y,z,h):
    n=ceil((right-left)/1.78)
    m.box((left+right)/2,y,z-h/2,right-left,2.57,h,'insulation',.127)
    for j in range(1,n):
        u=left+(right-left)*j/n
        m.box(u,y,z-h/2-.041,.084,2.659,h+.082,'steel')
    for j in range(5):
        m.box(right-min(2.79,(right-left)*.39)+j*.126,y,z-h/2-.084,.082,2.78,h+.168,'gun')
