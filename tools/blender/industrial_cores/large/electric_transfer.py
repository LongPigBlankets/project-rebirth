"""Power Electrics. Both halves are drawn from a common threshold, Z in metres."""
from manufacturing_line import *
from mathutils import Vector

LEVEL=1.52
WIDTH=5.14
HEAD=5.94
END=3.96
LOAD='Transformer on shipping skid'
START=7.3
RECEIVED=21.98

def transfer(m,host=False,side=-1,station=30):
    # The plant receives on the west. Local coordinate d runs *away* from the joint.
    sign=-side if host else -1
    x0,y=(20*side,station) if host else (20,0)
    def x(d):return x0+sign*d
    length=END if host else 27.4
    if host:
        key=('west' if side<0 else 'east')+('_north' if station>0 else '_south')
        m.group('Transfer station / '+key)
    else:m.group('Side transfer')
    m.box(x(length/2),y,.11,length,5.73,.06,'concrete')
    # Two beds share the centre rail. Each roller spans exactly half the width.
    for s in (-1,0,1):
        v=y+s*WIDTH/2
        m.box(x(length/2),v,1.148,length,.138,.312,'ironcast')
        m.box(x(length/2),v,1.46,length,.14,.031,'steel')
        for i in range(1+ceil(length/2)):
            u=x(.23+i*(length-.46)/ceil(length/2))
            m.box(u,v,.17,.43,.39,.11,'gun')
            m.box(u,v,.28,.18,.21,.88,'steel')
            if not s:m.box(u,y,.99,.18,WIDTH,.16,'gun')
    n=round((length-.16)/.36)
    for i in range(n):
        u=x(.16+(i+.5)*(length-.16)/n)
        for q in SIDES:
            m.rod((u,y+q*.064,1.386),(u,y+q*2.506,1.386),.134,'inox',16)
            m.rod((u,y+q*2.5,1.386),(u,y+q*2.67,1.386),.052,'gun',10)
    m.box(x(.08),y,1.43,.16,WIDTH,.09,'inox')
    for q in SIDES:
        v=y+q*2.826
        m.box(x(.29),v,.11,.54,.48,.38,'concrete',.035)
        m.box(x(.195),v,.49,.39,.276,HEAD-.49,'graphite')
        for t in SIDES:
            m.box(x(.195),v+t*.142,.49,.39,.05,HEAD-.49,'steel')
        m.box(x(.31),v,1.52,.17,.364,.68,'gun')
        m.box(x(.31),v,1.68,.19,.37,.123,'gantry')
        # Services run under the upper deck, outside its guides.
        v=y+q*3.412
        m.box(x(.76),v,.11,.821,.614,1.28,'graphite',.045)
        for z,k in ((.641,'china'),(1.053,'railred')):
            m.rod((x(.5),v,z),(x(0),v,z),.148,k,24)
            m.rod((x(.224),v,z),(x(.285),v,z),.183,'inox',24)
            u=x(1.58 if k=='china' else 1.95)
            m.roundpipe([(x(1),v,z),(u,v,z),(u,v,.11)],.082,k,.2)
    m.box(x(.247),y,HEAD,.494,5.99,.285,'gun')
    m.box(x(.496),y,HEAD+.046,.043,5.71,.158,'gantry')
    if not host:
        for d in (4.26,12.64,21.92):
            drive(m,x(d),-2.19,.661,'china',1.38,.349)
            m.box(x(d),-2.19,.17,1.63,.69,.153,'graphite')
            m.box(x(d+.882),-2.22,.21,.476,.676,1.06,'gantry',.051)
        for q in SIDES:m.box(x(length/2),q*2.996,.11,length-.12,.125,.014,'gantry')

def bushing(m,x,y,z,h,k='oxide'):
    m.cyl(x,y,z,.221*h,h*.107,'gun',20)
    m.cyl(x,y,z+.1*h,.136*h,.778*h,k,20,.082*h)
    for i in range(5):
        m.cyl(x,y,z+(.154+.142*i)*h,(.23-.015*i)*h,.091*h,k,24,.111*h)
    m.cyl(x,y,z+.86*h,.062*h,.14*h,'inox',12)
    m.cyl(x,y,z+.918*h,.088*h,.061*h,'brass',8)

def cargo(m):
    # Width across the rollers includes both skid runners. No container around the load.
    m.group(LOAD,(0,0,LEVEL))
    for q in SIDES:
        m.box(0,q*1.59,LEVEL,3.74,.43,.154,'graphite')
        m.box(q*1.37,0,1.674,.34,4.54,.128,'steel')
        for p in SIDES:
            m.box(q*1.37,p*2.02,1.802,.34,.26,.093,'gantry')
            m.cyl(q*1.37,p*2.02,1.895,.065,.045,'gun',6)
    m.box(0,0,1.802,3.392,3.542,.15,'cream',.07)
    m.box(0,0,1.952,3.256,3.414,2.167,'ivory',.08)
    for q in SIDES:
        for i in range(16):
            a=(i-7.5)*.178
            m.box(a,q*1.943,2.058,.082,.502,1.94,'oxide',.026)
            m.box(a,q*2.189,2.09,.056,.028,1.872,'winding')
        for h in (2.194,3.89):
            m.rod((-1.52,1.842*q,h),(1.52,1.842*q,h),.112,'copper',16)
        for j in range(7):m.box(q*1.68,(j-3)*.497,1.955,.127,.088,2.155,'cream')
        for p in SIDES:
            m.ring(q*1.479,p*1.54,4.29,.119,.047,'gun','Y',16)
    m.box(0,0,4.119,3.456,3.62,.059,'rubber')
    m.box(0,0,4.178,3.514,3.68,.12,'ivory',.055)
    for q in SIDES:
        for i in range(13):
            m.cyl((i-6)*.258,q*1.77,4.298,.042,.051,'steel',6)
    for i in (-1,0,1):
        bushing(m,i*1.034,.66,4.298,1.242)
        bushing(m,i*1.034,-.866,4.298,.682,'linen')

def animate(sc,*,mounted):
    ob=sc.objects[LOAD]
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=145
    # Stop before the edge when previewing the workshop on its own.
    end=RECEIVED if mounted else 18.02
    for f,x in ((1,START),(24,START),(121,end),(145,end)):
        ob.location.x=x
        ob.keyframe_insert(data_path='location',frame=f)
    sc.frame_set(1)
