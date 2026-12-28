"""TL6 crude and vacuum bay. Metres. The rack centre lines are the process datums."""
from oil_distillation import *
from equipment import fan
import oil_distillation as g1

X,Y=-10.96,-4.6
BUNDLES=(-15.96,-12.12,-8.28,-4.44)
SKIDS=(9.25,15.)
def finishes():
    g1.finishes()
    for key,mat in matcache.items():
        name=key.split(':')[0]
        if name in ('bright316','mist','petrol','blueDrive','panel',GREEN,'jacket','lagging','brushed'):
            metallic,rough={'bright316':(.79,.245),'brushed':(.68,.3),'jacket':(.5,.32),
                             'lagging':(.32,.43),GREEN:(.31,.32)}.get(name,(.33,.34))
            bs=mat.node_tree.nodes['Principled BSDF']
            bs.inputs['Metallic'].default_value=metallic
            bs.inputs['Roughness'].default_value=rough
            bs.inputs['Coat Weight'].default_value=.19
            # Keep rolled sheet grain, reduce mottling on the coated TL6 panels.
            for node in mat.node_tree.nodes:
                if node.type=='VALTORGB':
                    for e,f in zip(node.color_ramp.elements,(.79,1.12)):
                        e.color=(*[v*f for v in mat.diffuse_color[:3]],1.)

def casing(m,x,y,z,w,d,h,cut,k,edge=.07):
    """Bevel the folds as well as the plan corners, following the G4 reactor casing."""
    e=min(edge,cut*.36,h*.4)
    def loop(u,q):
        a,b=w/2-q,d/2-q
        t=cut-q*.55
        pts=[Vector((x+i,y+j,u)) for i,j in ((-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),
                                             (a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t))]
        return [p+(n-p).normalized()*min(edge,(n-p).length*.24)
                for i,p in enumerate(pts) for n in (pts[i-1],pts[(i+1)%8])]
    m.m.solid([loop(z,e),loop(z+e,0),loop(z+h-e,0),loop(z+h,e)],k)

def manway(m,x,y,z,r,rad=.43):
    for start,length,q,k in [(-.09,.32,1,'steel'),(.22,.14,1.26,'bright316'),(.355,.035,1.04,'gun'),(.39,.087,.93,'inox')]:
        m.rod((x,y-r-start,z),(x,y-r-start-length,z),q*rad,k,40)
    for i in range(14):
        a=tau*i/14
        x1,h=x+rad*1.1*cos(a),z+rad*1.1*sin(a)
        m.rod((x1,y-r-.345,h),(x1,y-r-.416,h),.036,'gun',6)
    m.box(x,y-r-.56,z-.04,.34,.084,.08,'steel')
    for s in SIDES:m.box(x+s*.15,y-r-.505,z-.04,.048,.12,.08,'gun')

def vessel(m):
    m.group('Vacuum column')
    skirt(m,X,Y,7,2.65)
    for r,lo,hi in [(7,2.65,11.42),(5,13.11,22.59),(3,24.28,28.2)]:
        jacket(m,X,Y,r,lo,hi,GREEN,[],GOLD)
        z=lo+1.1
        for off,w,k in [(0,.31,GOLD),(.42,.058,'bright316')]:
            m.cyl(X,Y,z+off,r+.043,w,k,96)
        for h in (lo+.06,hi-.29):
            m.cyl(X,Y,h,r+.05,.15,'bright316',96)
        manway(m,X,Y,lo+2.39,r)
        # Insulation seams and external gauge with its two impulse taps.
        a=-.83
        for h in (lo+.43,hi-.71):
            m.rod((X+(r-.1)*cos(a),Y+(r-.1)*sin(a),h),(X+(r+.37)*cos(a),Y+(r+.37)*sin(a),h),.072,'steel')
        x,y=X+(r+.31)*cos(a),Y+(r+.31)*sin(a)
        m.cyl(x,y,lo+.38,.077,hi-lo-1.,'bright316')
        for j in range(9):m.cyl(x,y,lo+.51+j*(hi-lo-1.4)/8,.092,.068,'railred')
        if r==3:continue
        profile=[(0,0),(.06,.25),(.25,.48),(1.74,1.21),(1.94,1.44),(2,1.69)]
        m.m.solid([[(X+(r-q)*cos(i*tau/96),Y+(r-q)*sin(i*tau/96),hi+h) for i in range(96)] for q,h in profile],'bright316')
        for i in range(32):
            a=i*tau/32
            m.tube([(X+(r-q+.015)*cos(a),Y+(r-q+.015)*sin(a),hi+h) for q,h in profile],.018,'steel',6)
    crown(m,X,Y,3,28.2,1.98)
    title='Vacuum access stair'
    switchback(m,(0,0),7,5,title,[7,7,5,5,3])
    mesh=m.parts[title]
    mesh.vertices[:]=[(X-y,Y+x,z) for x,y,z in mesh.vertices]

def stripper(m):
    x,y=1.1,14.4
    m.group('Side stripper')
    frame(m,-.47,2.67,13.05,15.75,[6.56],ends=(),back=False)
    m.cyl(x,y,6.54,1.55,1.22,'gun',64,1.43)
    jacket(m,x,y,1.43,7.75,26.9,'jacket',[10.4,20.3],'enamel')
    crown(m,x,y,1.43,26.9,1.04)
    for h in (11.27,16.85,22.43,26.65):
        walk(m,x,y,1.43,h,bridge_side=1 if h==22.43 else 0,ladder=True)
        manway(m,x,y,h-1.9,1.43,.276)
    cage(m,x,11.76,11.27,26.65)
    # Two independent side draw and vapour return nozzles.
    for i,(a,b) in enumerate(((23.8,20.9),(25.43,29.15))):
        v=14.46+i*1.12
        if i==0:
            run(m,[(2.39,v,b),(4.44,v,b),(4.44,v,a),(7.89,v,a),(7.89,16.08,a)],.217,'inox')
        else:
            run(m,[(x,y,28.32),(x,y,b),(4.01,y,b),(4.01,16.66,b),(4.01,16.66,a),(4.01,19,a),(5.78,19,a)],.355,'lagging')
    # Bridge into the west opening in the main distillation gallery.
    deck(m,3.28,4.33,13.87,14.93,22.43,'f')
    deck(m,3.28,4.33,14.93,18.46,22.43,'lr')
    deck(m,3.28,5.73,18.46,19.54,22.43,'bl')
    rail(m,(4.33,13.87,22.43),(4.33,14.93,22.43))
    for a in (3.33,4.29):
        m.beam((a,14.4,22.27),(2.37,14.4,20.49),.135,.18,'steel')
        m.beam((a,18.97,22.27),(5.84,18.97,20.49),.135,.18,'steel')
    run(m,[(1.1,14.4,6.62),(1.1,14.4,4.34),(2.97,14.4,4.34),(2.97,10.35,4.34),(2.97,10.35,5.46)],.152,'inox')


def cooling_bank(m):
    # Four 3.84 m lanes. The second row steps back 5 m to clear the first.
    for i,x in enumerate(BUNDLES):
        g1.exchanger(m,x,-23.2,False)
        m.group('Preheat jackets')
        for y in (-25.47,-20.93):
            m.rod((x,y-.17,3.01),(x,y+.17,3.01),1.264,'petrol',64)
        for a in range(18):
            h=pi*a/18
            u,v=x+1.203*cos(h),3.01+1.203*sin(h)
            m.rod((u,-24.87,v),(u,-21.53,v),.049,'bright316')
    for row,(y,z) in enumerate(((-24.9,7.67),(-19.9,10.9))):
        m.group('Stepped air bank '+str(row))
        a,b=-17.88,-2.52
        for x in (a,-10.2,b):
            for v in (y-1.87,y+1.87):
                m.box(x,v,.11,.53,.54,.37,'concrete',.08)
                m.box(x,v,.48,.23,.23,z-1.22,'graphite')
                for d in (-1,1):
                    if a<x+d<b:m.beam((x,v,z-2.28),(x+d*1.59,v,z-.97),.157,.19,'gun')
            m.box(x,y,z-1.12,.24,4.01,.41,'steel')
        for v in (y-1.87,y+1.87):
            m.box(-10.2,v,z-1.1,15.62,.2,.38,'gun')
        deck(m,a-.25,b+.25,y-2.26,y+2.22,z-.71,'fb')
        for u in BUNDLES:
            for side in SIDES:m.box(u,y+side*1.64,z-.64,3.38,.24,.15,'steel')
        rail(m,(b+.25,y-2.26,z-.71),(b+.25,y+2.22,z-.71))
        for side in SIDES:rail(m,(a-.25,y+side*2.22,z-.71),(a-.25,y+side*.49,z-.71))
        for x in BUNDLES:
            casing(m,x,y,z-1.55,3.72,3.65,.92,.28,'mist',.09)
            casing(m,x,y,z-1.38,3.75,3.68,.29,.29,'petrol')
            for j in range(12):
                u=x+(j-5.5)*.226
                m.box(u,y-1.841,z-1.35,.143,.028,.225,'gun')
            m.cyl(x,y,z+.19,.185,.118,'steel',24)
            fan(m,x,y,z)
            m.group('Stepped air bank '+str(row))
        # The fixed supply and return rails sit under each plenum.
        for d in (-1,1):
            run(m,[(a+.5,y+d*1.05,z-2.05),(b+.38,y+d*1.05,z-2.05)],.196,'inox')
            for x in BUNDLES:
                m.cyl(x,y+d*1.05,z-2.05,.148,.62,'steel')
                collar(m,x,y+d*1.05,z-1.74,.197,'gun',.095,6)
        m.group('Coolant circuit')
        for d in (-1,1):
            run(m,[(b+.38,y+d*1.05,z-2.05),(-1.51+.59*d,y+d*1.05,z-2.05),
                   (-1.51+.59*d,y+d*1.05,3.52)],.196,'inox')
    for d in (-1,1):
        u=-1.51+.59*d
        run(m,[(u,-24.9+1.05*d,3.52),(u,-14.11+.67*d,3.52),(u,-14.11+.67*d,.14)],.196,'steel')
        collar(m,u,-14.11+.67*d,.33,.29,'gun')
    m.group('Cooler access')
    cage(m,-18.35,-24.91,.11,6.96)
    cage(m,-18.35,-19.9,.11,10.19)
    for z,y in ((6.96,-24.91),(10.19,-19.9)):
        for h in range(1,int(z),2):
            m.beam((-18.35,y,h),(-17.88,y-1.87,h),.075,.07,'gun')
            m.beam((-18.35,y,h),(-17.88,y+1.87,h),.075,.07,'gun')
    m.group('Exchanger circuits')
    for j,x in enumerate(BUNDLES[:-1]):
        y=-23.2+(1 if j%2==0 else -1)*1.98
        run(m,[(x,y,4.42),(x,y,5.16),(x+3.84,y,5.16),(x+3.84,y,4.42)],.184,'bright316')
    run(m,[(-15.96,-25.18,4.46),(-15.96,-25.18,4.94),(-17.67,-25.18,4.94),(-17.67,-28.1,4.94),(-17.67,-28.1,1.12),(1.85,-28.1,1.12),(1.85,-26.09,1.12)],.199,'viridian')
    for x in (-17.67,-12,-2.6,1.85):trestle(m,x,-28.1,.92,.93)
    run(m,[(-4.44,-25.18,4.44),(-4.44,-25.18,5.15),(-3.32,-25.18,5.15),(-3.32,-25.18,2.67),
           (-3.32,-16.31,2.67),(2.41,-16.31,2.67),(2.41,-16.31,5.46)],.174,'inox')

def pump(m,i,x):
    y=-21.1
    z=2.32
    m.group('Vacuum skid '+str(i))
    plinth(m,x,y,4.32,12.46)
    casing(m,x,y,.49,4.15,12.24,.41,.51,'bright316')
    casing(m,x,y,.9,3.94,11.93,.24,.47,'gun')
    for u in (x-1.62,x+1.62):
        for j in range(15):m.cyl(u,y-5.2+j*.74,1.14,.069,.059,'silver',6)
    # Motor bell, longitudinal fins, inspection cover and terminal panel.
    def shaft(a,b,r,k='bright316',end=None):
        m.rod((x,a,z),(x,b,z),r,k,60,end)
    for a,b,r,t,k in [(-26.63,-26.39,.88,1.12,'mist'),(-26.39,-25.98,1.12,1.12,'bright316'),
                    (-25.98,-23.05,1.06,1.06,'blueDrive'),(-23.05,-22.81,1.12,1.12,'mist'),
                    (-22.81,-22.42,1.12,.63,'bright316'),(-22.42,-20.27,.21,.21,'steel'),
                    (-20.53,-20.08,.72,1.32,'bright316'),(-20.08,-16.81,1.32,1.32,'panel'),
                    (-16.81,-16.51,1.32,.95,'bright316')]:
        shaft(a,b,r,k,t)
    for j in range(26):
        a=j*tau/26
        m.rot(x+1.11*cos(a),-24.48,z+1.11*sin(a),.146,2.62,.079,'blueDrive',(0,-a,0))
    shaft(-26.67,-26.61,.786,'graphite')
    for j in range(7):m.ring(x,-26.69,z,.112*(j+1),.019,'galv','Y',40)
    for j in range(6):
        a=j*pi/6
        m.rod((x-.78*cos(a),-26.72,z-.78*sin(a)),(x+.78*cos(a),-26.72,z+.78*sin(a)),.022,'steel')
    for v in (-25.52,-23.44,-19.65,-17.24):
        casing(m,x,v,1.13,2.8,.56,.76,.166,'steel')
        if v>-20:m.ring(x,v,z,1.34,.092,'gun','Y',48)
    casing(m,x,-24.12,3.33,1.04,1.06,.48,.17,'panel')
    casing(m,x,-24.12,3.74,1.1,1.1,.13,.17,'bright316')
    dial(m,x+.77,-20.22,3.26,.224)
    m.rod((x+.77,-20.22,3.18),(x+.77,-19.81,2.9),.062,'steel')
    for dy in (-19.4,-17.79):
        m.cyl(x,dy,3.54,.331,.68,'brushed')
        collar(m,x,dy,4.,.48,'gun',.15)
    for u in (x-1.95,x+1.95):
        rail(m,(u,-26.2,1.14),(u,-16,1.14))
    m.group('Pump coupling axial '+str(i),(x,-21.47,z))
    for v in (-22.09,-20.89):
        shaft(v-.1,v+.1,.55,'steel')
        shaft(v-.084,v+.084,.581,'bright316')
    shaft(-21.98,-20.98,.41,'petrol')
    for j in range(7):
        a=j*tau/7
        u,h=x+.44*cos(a),z+.44*sin(a)
        m.rod((u,-22.23,h),(u,-20.76,h),.088,'ochre' if j==0 else 'silver',10)
    m.group('Coupling guard '+str(i))
    for v in (-22.23,-21.42,-20.74):
        m.ring(x,v,z,.728,.034,'yellow','Y',36)
        for s in SIDES:m.cyl(x+s*.728,v,1.12,.044,1.2,'gun')
    for j in range(7):
        a=j*pi/6
        m.rod((x+.73*cos(a),-22.23,z+.73*sin(a)),(x+.73*cos(a),-20.74,z+.73*sin(a)),.019,'steel')


def vacuum(m):
    m.group('Overhead vapour')
    run(m,[(X,Y,30.51),(X,Y,33.24),(-1.04,Y,33.24),(-1.04,Y,16.41)],.774,'lagging')
    for h,r in ((31.07,1.04),(32,1.02)):
        collar(m,X if h<32 else -1.04,Y,h,r,'bright316',.17,18)
    for h in (17.72,21.79,26.52,30.75):
        collar(m,-1.04,Y,h,.874,'gun',.17,16)
        m.box(-1.04,Y,h-.1,3.16,.33,.19,'steel')
        m.beam((-2.56,Y,h-1.46),(-1.89,Y,h-.11),.127,.168,'steel')
    m.group('Condenser frame')
    frame(m,-2.56,.51,-10.91,-.49,[5.14,9.19,13.64],ends=(),back=False)
    for side in SIDES:
        u=-1.04+side*1.52
        m.box(u,Y,.11,.21,.21,31.22,'gun')
        for h in (17.72,21.79,26.52,30.75):
            m.box(u-side*.42,Y,h-.11,.93,.27,.23,'steel')
            for d in SIDES:
                m.beam((u,Y,h-3.67),(u,Y+1.07*d,h),.125,.109,'gun')
                m.box(u,Y+d*.54,h-.11,.159,1.23,.21,'gun')
    # Two ejectors in series. Liquid from each shell drains down to the common receiver.
    for j,(z,r,y) in enumerate(((15.31,1.29,-5.4),(10.7,1.12,-5.4),(6.42,.91,-5.4))):
        m.group('Vacuum condenser '+str(j))
        drum(m,-1.04,y,z,r,6.77,'brushed','Y',False)
        for v in (-8.,-3.):
            m.ring(-1.04,v,z,r+.06,.09,'bright316','Y',48)
            m.box(-1.04,v,[13.64,9.19,5.14][j],1.85,.34,.84,'graphite')
            m.box(-1.04,v,[13.42,8.97,4.92][j],3.18,.32,.22,'steel')
        for v in (-8.77,-2.03):
            m.rod((-1.04,v-.105,z),(-1.04,v+.105,z),r+.124,'gun',48)
        if j==0:run(m,[(-1.04+r*.87,-6.37,z),(.28,-6.37,z),(.28,-6.37,2.04)],.116,'inox')
        if j>0:run(m,[(-1.04+r*.85,-6.37,z),(.28,-6.37,z)],.116,'inox')
        if j==2:break
        m.group('Ejector '+str(j))
        v=-.99 if j==0 else -9.97
        run(m,[(-1.04,(-2.33 if j==0 else -8.52),z),(-1.04,v,z),(-1.04,v,z-.62)],.293,'bright316')
        for off,a,b,h in [(.59,.44,.21,.85),(1.44,.21,.21,.52),(1.96,.21,.46,1.34)]:
            m.cyl(-1.04,v,z-off-h,b,h,'bright316',36,a)
        collar(m,-1.04,v,z-.64,.52,'gun',.15,12)
        collar(m,-1.04,v,z-3.29,.52,'petrol',.15,12)
        end=(10.7 if j==0 else 6.42)
        run(m,[(-1.04,v,z-3.28),(-1.04,v,end),(-1.04,(-2.34 if j==0 else -8.52),end)],.365,'inox')
        run(m,[(-1.04,v,z-.72),(-2.17,v,z-.72),(-2.17,v,.11)],.108,'steel')
        tee(m,-2.17,v,3.12,.168)
    m.group('Condensate receiver')
    drum(m,-1.04,-6.37,2.04,1.13,4.5,'mist','Y')
    run(m,[(.28,-6.37,2.04),(-.06,-6.37,2.04)],.116,'inox')
    run(m,[(-1.04,-8.32,2.04),(-1.04,-10.95,2.04),(4.09,-10.95,2.04),(4.09,-10.95,5.46)],.142,'steel')
    m.group('Vacuum suction')
    run(m,[(-1.04,-2.38,6.42),(-1.04,-.85,6.42),(-1.04,-.85,7.78),
           (6.61,-.85,7.78),(6.61,-12.79,7.78),(15.,-12.79,7.78)],.24,'lagging')
    for u in (6.61,12.67):trestle(m,u,-12.79,7.54,1.54)
    trestle(m,6.61,-5.01,7.54,1.28)
    for i,x in enumerate(SKIDS):
        pump(m,i,x)
        m.group('Vacuum suction')
        run(m,[(x,-12.79,7.78),(x,-17.79,7.78),(x,-17.79,4.14)],.251,'bright316')
        trestle(m,x,-14.45,7.53,1.33)
        m.group('Gas return')
        run(m,[(x,-19.4,4.12),(x,-19.4,5.19),(x+1.73,-19.4,5.19),(x+1.73,-10,5.19),
               (x+1.73,-10,3.62)],.213,'inox')
        tee(m,x+1.73,-16.8,5.19,.284)
    run(m,[(16.73,-10,3.62),(4.65,-10,3.62),(4.65,-10,5.46)],.22,'steel')
    for x in (8.14,13.42):trestle(m,x,-10,3.4,1.66)
    m.group('Vacuum controls')
    for x in SKIDS:
        casing(m,x,-7.78,.11,4.01,2.69,.49,.41,'graphite')
        casing(m,x,-7.78,.6,3.84,2.53,2.44,.38,'mist',.115)
        casing(m,x,-7.78,3.04,3.74,2.43,.57,.36,'petrol')
        casing(m,x,-7.78,3.61,3.59,2.33,.21,.34,'bright316')
        for s in SIDES:
            m.box(x+s*.79,-9.07,.83,1.31,.114,1.92,'panel',.048)
            for j in range(8):m.box(x+s*.79,-9.16,1.04+j*.084,.98,.065,.044,'steel')
            m.box(x+s*.79,-9.16,2.05,.75,.081,.39,'graphite')
            m.box(x+s*.79,-9.21,2.13,.61,.04,.23,'enamel')
        for s in SIDES:
            run(m,[(x+s*.45,-6.6,1.17),(x+s*.45,-5.83,1.17),(x+s*.45,-5.83,.11)],.114,'gun')


def headers(m):
    m.group('Central pipe bridge')
    for y in (-24,-18.6,-13.2,-7.8,-2.4,3,8.4,12.4):
        for x in (1.22,5.28):
            m.box(x,y,.11,.65,.71,.38,'concrete',.084)
            m.box(x,y,.49,.44,.42,.08,'silver')
            m.box(x,y,.57,.21,.25,4.41,'graphite')
            m.beam((x,y,3.55),(x+(.98 if x<2 else -.98),y,5.03),.14,.14,'steel')
        m.box(3.25,y,4.92,4.63,.29,.27,'gun')
        for x in RACK:m.box(x,y,5.19,.36,.25,.077,'bright316')
    for x in (.97,5.53):
        m.box(x,-6.35,4.86,.17,38.23,.33,'gun')
        rail(m,(x,-25.47,5.19),(x,12.77,5.19))
    for i,x in enumerate(RACK):
        m.group('Rack line '+str(i))
        # Front bends drop to sealed slab sleeves, except for the incoming preheat line.
        pts=[(x,-25.08,.13),(x,-25.08,5.46)] if i else [(x,-26.09,1.12),(x,-25.08,1.12),(x,-25.08,5.46)]
        if i>0:collar(m,x,-25.08,.31,.249,'gun',.154,10)
        if i>=3:
            u=8.25+(i-3)*1.03
            v=14.22-(i-3)*.77
            h=14.86+(i-3)*5.58
            pts.extend([(x,v,5.46),(u,v,5.46),(u,v,h),(u,16.17,h)])
            for z in (7.12,12.7,18.28,23.86):
                if z>h:break
                m.box(u,(v+16.04)/2,z,.146,16.37-v,.173,'steel')
                collar(m,u,v,z,.259,'gun',.114,8)
        elif i==0:pts.extend([(x,8.95,5.46),(x,8.95,1.88),(-9.88,8.95,1.88),(-9.88,8.95,7.36),(-9.88,10.1,7.36)])
        elif i==1:pts.extend([(x,7.39,5.46),(x,7.39,3.12),(-3.45,7.39,3.12),(-3.45,9.5,3.12),(-3.45,9.5,4.7)])
        else:pts.extend([(x,11.4,5.46),(x,11.4,2.28),(7.12,11.4,2.28),(7.12,17.2,2.28)])
        run(m,pts,.192,['inox','brushed','steel','bright316','inox','silver'][i])
    # Feed the heater from the preheat string, before the overhead product returns.
    m.group("Preheat branch")
    run(m,[(1.85,-15.63,5.46),(1.85,-15.63,3.12),(2.41,-15.63,3.12),(2.41,-15.63,5.46)],.131,'inox')
    g1.manifold(m)
    for i in range(5):
        y=(i-2)*1.057
        m.rod((16.09,y,3.55),(16.41,y,3.55),.205,'gun',32)
        m.rod((16.19,y,3.55),(16.31,y,3.55),.232,'bright316',32)
    m.group('Heater charge')
    # The front access passage remains clear below the suspended hot feed pipe.
    run(m,[(1.85,7.92,5.46),(1.85,7.92,4.34),(-12.63,7.92,4.34),(-12.63,7.92,6.18),(-12.63,10.23,6.18)],.18,'inox')
    trestle(m,-7.55,7.92,4.16,1.12)

def build_equipment(m):
    palette.update(vacuumGreen='07563E',processGold='F5B832',bright316='D1D7D8',mist='D5DED9',
                   petrol='146563',blueDrive='246193',panel='A5B6BB',jacket='D4D8D6',lagging='E0DBCE')
    metals.update((GREEN,GOLD,'bright316','mist','petrol','blueDrive','panel'))
    vessel(m)
    g1.atmospheric_tower(m,True)
    g1.atmospheric_overhead(m,True)
    stripper(m)
    g1.heater_train(m,True)
    cooling_bank(m)
    vacuum(m)
    headers(m)
    polishing(m)


def polishing(m):
    # Twin product filters downstream of the medium and light side draws.
    # Leave the station approach open between the two sets of service equipment.
    for i,x in enumerate((9.41,15.03)):
        m.group('Product filters '+str(i))
        casing(m,x,7.27,.11,4.47,5.24,.41,.49,'graphite')
        casing(m,x,7.27,.52,4.36,5.12,.22,.42,'bright316')
        for s in SIDES:
            u=x+s*.91
            for v in (6.13,8.43):
                m.cyl(u,v,.74,.72,1.17,'gun',36)
                m.cyl(u,v,1.91,.72,.54,'bright316',36,.84)
                m.cyl(u,v,2.45,.84,3.39,'mist',48)
                m.cyl(u,v,4.8,.855,.51,'petrol',48)
                collar(m,u,v,5.78,.924,'steel',.14,12)
                m.oval(u,v,5.85,.82,.82,.47,'bright316',36)
                m.cyl(u,v,6.27,.166,.37,'gun',18)
                m.cyl(u,v,6.63,.203,.078,'yellow')
                run(m,[(u,v,1.44),(x,v,1.44)],.113,'steel')
                run(m,[(u,v,4.32),(x,v,4.32)],.123,'brushed')
        for h in (1.44,4.32):run(m,[(x,6.13,h),(x,8.43,h)],.15,'inox')
        u,v,h=4.09+i*.56,10.85-.9*i,3.52-.79*i
        run(m,[(x,8.43,4.32),(x,v,4.32),(x,v,h),(u,v,h),(u,v,5.46)],.15,'inox')
        v=4.05-.56*i
        run(m,[(x,6.13,1.44),(x,v,1.44),(3.53+.56*i,v,1.44),(3.53+.56*i,v,5.46)],.143,'inox')
        if i:
            trestle(m,12.24,v,1.297,1.16)
            trestle(m,12.24,9.95,2.58,1.22)
        for y in [4.95,9.2]:tee(m,x,y,1.44 if y<5 else 4.32,.177)
        for s in SIDES:
            m.cyl(x+s*1.9,7.25,.74,.068,5.7,'steel')
            m.box(x+s*1.9,7.25,6.41,.12,4.68,.14,'gun')
        m.box(x,7.25,6.5,3.9,.18,.167,'yellow')
