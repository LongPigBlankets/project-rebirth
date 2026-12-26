"""Open-sided stock shed and double press high bay, west-north template."""
from fabrication import cladding
from assembly_court import panes
from manufacturing_hall import pitch,section,truss
from manufacturing_rain import channel
from manufacturing_machines import *
from factory_stock import place

def drain(m,x,y,z):
    m.cyl(x,y,.11,.091,z-.11,'galv',16)
    for t in range(1,int(z),3):
        m.cyl(x,y,t,.117,.089,'gun')
    m.cyl(x,y,.11,.156,.446,'gun')
    m.box(x,y,.11,.42,.44,.09,'iron')

def striplight(m,x,y,z,w):
    m.box(x,y,z,w,.345,.166,'graphite')
    for s in SIDES:
        m.box(x,y+s*.074,z-.05,w-.12,.107,.054,'lamp')
    lamp=bpy.data.lights.new('Shop strip','AREA')
    lamp.energy=380 if w>3 else 1050;lamp.color=(1,.833,.63);lamp.shape='RECTANGLE'
    lamp.size=w;lamp.size_y=.64
    ob=bpy.data.objects.new('Shop strip',lamp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location=(x,y,z-.091)

def store(m):
    cladding(m,True,-19.346,-29.33,11.95,7.2,'workBrick')
    # Single metal pitch, high on the open side so the apron and stock stay dry.
    low,high=-19.718,-11.803
    start,end=-29.546,11.93
    slope=1.72/(high-low)
    def z(u):return 7.382+(u-low)*slope
    x=(low+high)/2
    mid=(start+end)/2
    length=hypot(high-low,1.72)
    rot=(0,-atan2(1.72,high-low),0)
    step=6.86
    m.group('Stock wing')
    for u in (-19.32,-12.163):
        m.box(u,mid,z(u)-.636,.302,end-start,.422,'gun')
    for i in range(7):
        y=-29.15+step*i
        for u in (-19.209,-12.163):
            m.box(u,y,.11,.614,.613,.389,'ironcast')
            m.box(u,y,.491,.268,.27,z(u)-.754,'gun')
            for q in SIDES:
                m.box(u+.135*q,y,.5,.043,.352,z(u)-.777,'steel')
            v=x+.581*(u-x)
            m.beam((u,y,z(u)-1.986),(v,y,z(v)-.391),.181,.194,'steel')
        m.rot(x,y,z(x)-.359,length,.287,.344,'gun',rot)
        if i<6:
            m.box(x,y,z(x)-.851,.068,.083,.418,'steel')
            striplight(m,x,y,z(x)-.97,3.61)
    for j in range(6):
        u=low+.26+j*(high-low-.52)/5
        m.rot(u,mid,z(u)-.131,.117,end-start,.138,'steel',rot)
    m.group('Stock shed roof')
    count=49
    width=(end-start)/count
    for j in range(count):
        y=start+(j+.5)*width
        m.rot(x,y,z(x),length,width,.145,'roofblue' if j%9 else 'roofblue:.91',rot)
        for q in (-.47,0):
            m.rot(x,y+width*q,z(x)+.098,length,.054,.064,'roofblue',rot)
    for y in (start,end):
        m.rot(x,y,z(x)-.084,length,.137,.43,'steel',rot)
    m.box(high,mid,z(high)-.078,.113,end-start,.367,'steel')
    m.box(high-.053,mid,z(high)+.117,.236,end-start,.057,'galv')
    # The lower drip edge laps the gutter. Both outlets are on the outside.
    for a,b in ((start,mid),(mid,end-.43)):
        drain(m,*channel(m,-19.761,a,b,7.299,.312,.246))
    m.group('Covered stock racks')
    x=-14.064
    # Load identical stock to the original receiving benches, running along the wing.
    for i in range(6):
        y=-29.15+step*(i+.5)
        good='wire' if i<3 else 'flexible_alloy'
        for s in SIDES:
            for t in SIDES:
                u=x+s*1.619;v=y+2.931*t
                m.box(u,v,.11,.221,.22,.138,'gun')
                m.box(u,v,.248,.137,.137,3.027,'steel')
                m.box(u,v,3.117,.152,.147,.213,'gantry')
        for h in (.382,2.073):
            m.box(x,y,h,3.297,5.911,.205,'gantry')
            m.box(x,y,h+.205,3.215,5.871,.042,'gantrylip')
            for j in (-1,0,1):
                place(m,good,x+.19,y+j*1.891,h+.247,2.632,1.743,1.28,1)

def crane(m):
    # Reuse the metal refinery bridge, wheel gauge 28 m, lifted onto the high bay rails.
    for u in (-10.35,17.65):
        m.group('Bridge runway')
        s=1 if u>0 else -1
        m.box(u,20.49,14.182,.558,16.928,.904,'gun')
        m.box(u,20.49,15.086,.77,16.928,.122,'steel')
        m.box(u,20.49,15.208,.12,16.928,.092,'inox')
        for y in (12.76,19.93,27.97):
            m.box(u+s*.97,y,13.74,2.67,.553,.45,'steel')
            m.beam((u+1.531*s,y,11.43),(u,y,13.756),.294,.255,'gun')
            m.box(u+1.531*s,y,.11,.453,.481,20.41,'gun')
        for y in (12.22,28.61):m.box(u,y,15.3,.47,.29,.53,'railred')
    y=16.17
    old=set(m.parts)
    girders(m,y,0)
    hoist(m,0,y,5.56)
    m.group('Crane hook')
    m.cyl(0,y,6.93,.088,.768,'gun')
    pts=[(.364*cos(t),y,6.646+.411*sin(t)) for t in [pi/2+j*.204 for j in range(21)]]
    m.tube([(0,y,7.15)]+pts,.096,'gantry',12)
    for key in set(m.parts)-old:
        mesh=m.parts[key]
        mesh.vertices=[(a+3.65,b,c+4) for a,b,c in mesh.vertices]

def gallery(m):
    m.group('Inspection gallery')
    m.box(3.6,26.64,6.55,30.542,2.21,.226,'steel')
    for u in (-11.28,-5.1,1.4,7.59,13.335,18.48):
        m.box(u,26.54,.11,.294,.29,6.44,'gun')
        for s in SIDES:m.beam((u,26.54,4.88),(u+1.16*s,26.54,6.55),.133,.163,'gun')
    for v in (25.56,27.7):
        w=13.85 if v<26 else 15.2
        rail(m,(3.6-w,v,6.776),(3.6+w,v,6.776),k='gantry')
    for x in (-11.174,18.144):
        for j in (11,23):
            m.box(x,15.11+.293*j,.11,.219,.211,(j+1)*.18516-.06,'gun')
            m.box(x,15.11+.293*j,.11,.456,.419,.163,'steel')
        for j in range(36):
            m.box(x,15.11+.293*j,.11+(j+1)*.18516-.069,1.243,.31,.069,'steel')
            m.box(x,14.958+.293*j,.11+(j+1)*.18516-.069,1.244,.028,.071,'gantry')
        for s in SIDES:
            u=x+s*.588
            m.beam((u,14.96,.123),(u,25.579,6.639),.12,.234,'gun')
            rail(m,(u,14.96,.214),(u,25.579,6.776),k='gantry')

def hall(m):
    for s in SIDES:
        cladding(m,True,19.13*s,12,29.31,20.73,'workBrick')
    cladding(m,False,29.31,-19.13,19.13,13.06,'endBrick')
    cladding(m,False,12,-19.13,-11.951,20.72,'endBrick')
    panes(m,0,29.31,13.19,37.92,7.23,27)
    m.group('Press shed')
    for y in (12,29.31):
        section(m,0,y,.203,[(-19.19,20.388),(19.19,20.388),(0,25.107)],'ivory')
        for j in range(-76,77):
            u=j*.247
            m.box(u,y,20.396,.048,.255,4.684*(1-abs(u)/19.24),'ivory')
        m.box(0,y,20.119,38.366,.43,.297,'gun')
        for s in SIDES:
            m.beam((0,y,25.087),(s*19.3,y,20.431),.334,.423,'gun')
    for u in (-11.927,19.117):
        s=-1 if u>0 else 1
        m.box(u,12,.11,.61,.74,20.17,'gun')
        m.beam((u,12,17.381),(u+s*3.21,12,20.126),.295,.336,'gun')
    for y in (16,21,26):
        truss(m,y,19.13,20.41,4.65)
    for u in (-8.72,-2.64,3.6,9.84,15.86):
        striplight(m,u,11.969,19.94,2.413)
    m.group('Metal roof')
    pitch(m,0,20.63,19.42,17.93,20.65,4.711)
    for s in SIDES:
        drain(m,*channel(m,19.582*s,11.7,29.58,20.652,.361,.246))
    for u in (-12.43,0,12.43):
        z=25.36-abs(u)*4.711/19.42
        m.cyl(u,20.63,z-.52,1.013,.827,'steel',32,.783)
        m.cyl(u,20.63,z+.3,.704,.56,'ironcast',36)
        for j in range(24):
            t=tau*j/24
            m.rod((u+.671*cos(t),20.63+.671*sin(t),z+.78),
                  (u+.743*cos(t+.33),20.63+.743*sin(t+.33),z+1.83),.121,'galv',8)
        m.cyl(u,20.63,z+1.824,.914,.242,'inox',36,.608)
    gallery(m)
    crane(m)
