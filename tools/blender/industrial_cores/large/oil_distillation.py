"""TL4 Crude & Vacuum Distillation, approved staggered B layout. Dimensions in metres."""
from oil_services import *

# Keep the colour and wear settings scoped to this bay.
GREEN='vacuumGreen'
GOLD='processGold'
V=(-9.2,-5.)
A=(9.,19.)
RACK=(1.85,2.41,2.97,3.53,4.09,4.65)

def finishes():
    for key,mat in matcache.items():
        if key.split(':')[0] not in (GREEN,GOLD): continue
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=.24
        bs.inputs['Roughness'].default_value=.405
        bs.inputs['Coat Weight'].default_value=.09
        bs.inputs['Coat Roughness'].default_value=.32

def jacket(m,x,y,r,z1,z2,base,bands,accent):
    """Rolled courses, lapped seams and flush painted bands."""
    n=round((z2-z1)/1.17)
    h=(z2-z1)/n
    m.cyl(x,y,z1,r,z2-z1,base,96)
    for i in range(n):
        z=z1+h*i
        m.cyl(x,y,z,r+.016,.034,base,96)
        for j in range(12):
            a=(j+.5*(i%2))*tau/12
            m.cyl(x+r*cos(a),y+r*sin(a),z,.012,h,base,6)
    for z in bands:
        m.cyl(x,y,z-.46,r+.032,.92,accent,96)
    for z in (z1,z2-.075):m.cyl(x,y,z,r+.039,.075,'gun',96)

def crown(m,x,y,r,z,h):
    # Spun dished head with a raised nozzle and bolted overhead coupling.
    m.m.solid([[(x+r*cos(t)*cos(i*tau/96),y+r*cos(t)*sin(i*tau/96),z+h*sin(t))
                for i in range(96)] for t in (j*1.45/16 for j in range(17))],'brushed')
    m.cyl(x,y,z+h-.18,.85,.62,'steel',40)
    collar(m,x,y,z+h+.35,1.,'gun',.18,20)
    m.cyl(x,y,z+h+.43,.75,.21,'brushed',40)

def skirt(m,x,y,r,h):
    m.cyl(x,y,.11,r+.41,.51,'concrete',80)
    m.cyl(x,y,.62,r+.18,.14,'gun',80)
    m.cyl(x,y,.76,r-.1,h-.76,'graphite',80,r-.26)
    for i in range(32):
        t=i*tau/32
        m.rot(x+(r-.18)*cos(t),y+(r-.18)*sin(t),(h+.76)*.5,.26,.094,h-.76,'steel',(0,0,t))
        m.cyl(x+(r+.092)*cos(t),y+(r+.092)*sin(t),.75,.069,.134,'galv',6)
    m.cyl(x,y,h-.22,r+.05,.22,'gun',80)

def walk(m,x,y,r,z,leave_east=False,ladder=False,bridge_side=0):
    # Radial floor plates sit on triangulated stanchions. Leave actual
    # gates in the handrails for the stair landings and ladders.
    outer=r+1.13
    n=64
    def p(a,q,h):return (x+q*cos(a),y+q*sin(a),z+h)
    for i in range(n):
        a,b=i*tau/n,(i+1)*tau/n
        t=(a+b)*.5
        m.m.solid([[p(t1,q,h) for t1,q in [(a,r),(a,outer),(b,outer),(b,r)]]
                   for h in (-.125,0)],'gun')
        if i%4==0:
            m.beam(p(a,r-.045,-.92),p(a,outer-.1,-.11),.108,.085,'steel')
            m.rod(p(a,outer,0),p(a,outer,1.03),.038,'yellow',8)
        if bridge_side and bridge_side*cos(t)>0 and abs(outer*sin(t))<(.67 if bridge_side<0 else .55):continue
        if (leave_east and (i in [0,1,62,63])) or (ladder and i in (47,48)):continue
        for h in (.055,.53,1.03):
            m.rod(p(a,outer,h),p(b,outer,h),.041,'yellow',8)

def switchback(m,center=A,radius=3.35,levels=6,label='Atmospheric stair tower',radii=None,bridge_level=-1,landings=None,through_levels=0):
    # Twin alternating 1.14 m flights. Each pair has a gated landing.
    x,y=center[0]+radius+3.2,center[1]-2.64
    if landings is None:landings=[.11+(j+1)*5.58 for j in range(levels)]
    assert len(landings)==levels
    floors=[.11,*landings]
    m.group(label)
    for side in SIDES:
        for v in (y-3.17,y+3.17):
            u=x+side*1.33
            m.box(u,v,.11,.52,.52,.39,'concrete')
            m.box(u,v,.5,.165,.18,floors[-1]-.39,'graphite')
        for j in range(levels):
            lo,hi=floors[j:j+2]
            m.beam((x+side*1.33,y-3.17,lo),(x+side*1.33,y+3.17,hi),.11,.12,'steel')
            m.box(x+side*1.33,y,hi-.24,.149,6.42,.235,'gun')
    for j in range(levels*2):
        d=-1 if j%2==0 else 1
        u=x+d*.65
        a,b=y-d*2.04,y+d*2.04
        base=floors[j//2]
        rise=(floors[j//2+1]-base)/2
        z=base+(j%2)*rise
        for s in SIDES:
            v=u+s*.556
            m.beam((v,a,z-.04 if not j else z-.045),(v,b,z+rise-.11),.093,.16,'gun')
            rail(m,(v,a,z+.09),(v,b,z+rise))
        for step in range(15):
            m.box(u,a+d*(step+.5)*.272,z+(step+1)*rise/15-.068,1.14,.286,.068,'galv')
        top=z+rise
        near,far=sorted((b,b+d*1.2))
        deck(m,x-1.29,x+1.29,near,far,top,('b' if j//2<through_levels else 'br') if d==1 else 'flr')
        if d==1:
            r=radius if radii is None else radii[j//2]
            start=center[0]+r+1.04
            walk(m,*center,r,top,leave_east=True,ladder=bridge_level=='all' and j==levels*2-1,bridge_side=-1 if bridge_level in (j//2,"all") else 0)
            deck(m,start,x-1.29,near,far,top,'fb')
            for v in [near,far]:
                m.beam((x-1.33,v,top-.89),(start+.02,v,top-.15),.092,.1,'steel')
        if j==levels*2-1:rail(m,(x-1.29,b,top),(x,b,top))

def towers(m):
    x,y=V
    m.group('Vacuum tower / lined flash zone')
    skirt(m,x,y,6.14,2.72)
    jacket(m,x,y,6.14,2.72,16.5,GREEN,[5.07,9.62],GOLD)
    profile=[(6.14,16.5),(6.12,16.7),(6.02,16.95),(5.77,17.22),(4.12,18.23),(3.83,18.47),(3.65,18.77)]
    m.m.solid([[(x+r*cos(t*tau/96),y+r*sin(t*tau/96),z) for t in range(96)] for r,z in profile],'brushed')
    jacket(m,x,y,3.65,18.77,25.16,GREEN,[20.53],GOLD)
    crown(m,x,y,3.65,25.16,1.84)
    m.group('Vacuum inspection galleries')
    for r,z,bottom in [(6.14,16.31,.12),(3.65,24.86,18.91)]:
        walk(m,x,y,r,z,ladder=True)
        v=y-r-1.23
        cage(m,x,v,bottom,z)
        for i in range(ceil(bottom),int(z),3):
            for s in SIDES:m.box(x+s*.28,v+.66,i,.087,1.37,.084,'steel')
    # Ladder over the shoulder. The slanted stringers follow the reduction.
    for s in SIDES:
        m.beam((x+s*.29,y-6.64,16.31),(x+s*.29,y-4.86,18.92),.06,.07,'yellow')
    for j in range(1,10):
        m.box(x,y-6.64+.178*j,16.31+.261*j,.64,.19,.047,'yellow')
    atmospheric_tower(m)

def atmospheric_tower(m,side_bridge=False):
    x,y=A
    m.group('Atmospheric tower / tray courses')
    skirt(m,x,y,3.35,3.67)
    jacket(m,x,y,3.35,3.67,33.73,'jacket',[8.31,19.36,30.72],'enamel')
    crown(m,x,y,3.35,33.73,1.61)
    for j in range(5):
        z=6.405+j*5.58
        m.rod((x,y-3.29,z),(x,y-3.61,z),.394,'gun',32)
        m.rod((x,y-3.58,z),(x,y-3.68,z),.335,'brushed',32)
        for i in range(10):
            a=i*tau/10
            m.rod((x+.292*cos(a),y-3.69,z+.292*sin(a)),(x+.292*cos(a),y-3.73,z+.292*sin(a)),.031,'iron',6)
    switchback(m,bridge_level=3 if side_bridge else -1)


def atmospheric_overhead(m,advanced=False):
    # Elevated shell-and-tube condenser. Pipe guides on the tower take the
    # vapour line loads. The lower intercondenser sits next to the vacuum leg.
    m.group('Atmospheric condenser / supports')
    frame(m,-5.5,1.5,17.15,20.85,[5.1,10.22])
    drum(m,-2,19,12.11,1.62,9.38,'gun',feet=False)
    for s in SIDES:
        x=-2+s*3.45
        m.box(x,19,10.22,.52,2.57,1.15,'steel')
        m.rod((x-.14,19,12.11),(x+.14,19,12.11),1.76,'brushed',56)
        m.rod((-2+s*3.61,19,12.11),(-2+s*4.73,19,12.11),1.65,'inox',56)
    for j in range(34):
        a=tau*j/34
        y,z=19+1.631*cos(a),12.11+1.631*sin(a)
        m.rod((-5.42,y,z),(1.42,y,z),.109,'brushed',14)
    m.group('Column overheads / insulated mains')
    run(m,[(9,19,35.76),(9,19,38.44),(-2,19,38.44),(-2,19,13.62)],.692,'lagging')
    # Stabilise the overhead elbow with an independent head frame.
    for u in (-3.14,-.86):
        for v in (17.61,20.39):
            m.box(u,v,10.22,.15,.18,1.91,'gun')
            m.box(u,v,13.07,.146,.151,23.2,'gun')
    for z in (14.16,19.7,25.24,30.78,36.32):
        collar(m,-2,19,z,.8,'steel',.15,12)
        for s in SIDES:
            m.box(-2,19+1.39*s,z-.08,2.44,.17,.18,'gun')
            m.box(-2+1.14*s,19,z-.08,.16,2.83,.18,'gun')
            m.box(-2+.9*s,19,z-.08,.54,.18,.18,'steel')
            if z<36:
                m.beam((-3.14,19+1.39*s,z),(-.86,19+1.39*s,z+5.54),.093,.085,'steel')
    # Receiver and condensate return. The green stripe wraps the whole drum.
    m.group('Reflux receiver and return')
    frame(m,-6.63,-.71,7.65,11.35,[4.05],ends=(),back=False)
    drum(m,-3.61,9.5,6.49,1.94,7.51,GOLD,feet=False)
    for x in (-6.14,-1.08):
        m.box(x,9.5,3.96,.53,2.84,1.31,'gun')
    for s in SIDES:
        m.m.solid([[(u,9.5+s*(sqrt(1.97**2-z*z)+d),6.49+z)
                    for u,d in [(-7.31,0),(.09,0),(.09,-.126),(-7.31,-.126)]]
                   for z in (-.39,-.2,0,.2,.39)],GREEN)
    # Restrict the contrasting paint to an equatorial belt across both heads.
    run(m,[(-4.53,17.54,12.11),(-4.53,9.5,12.11),(-4.53,9.5,8.34)],.309,'brushed')
    trestle(m,-4.53,13.57,11.8,2.09)
    v=10.56 if advanced else 11.58
    run(m,[(-2.34,9.5,8.23),(-2.34,9.5,8.8),(-2.34,v,8.8),
           (5.54,v,8.8),(5.54,14.04,8.8),(5.54,14.04,32.54),
           (7.65,14.04,32.54),(7.65,16.09,32.54)],.203,'china')
    for z in (11.1,16.7,21.18 if advanced else 22.28,27.83):
        m.beam((5.54,14.04,z),(6.88,16.35,z),.162,.14,'steel')
        collar(m,5.54,14.04,z,.284,'gun',.133,8)
    # Cantilever the reflux return from the rack rather than planting legs in it.
    for x in (1.22,5.28):
        m.box(x,v+.16,5.19,.177,.177,3.24,'gun')
    m.box(3.25,v+.06,8.43,4.36,.39,.168,'steel')

def overheads(m):
    atmospheric_overhead(m)
    # Vacuum vapour goes to surface condenser, then twin ejector stages.
    m.group('Vacuum condenser and ejector station')
    frame(m,-2.16,.54,-6.63,-3.37,[4.35,9.04])
    drum(m,-.74,-5,10.69,1.32,4.7,'inox','Y',False)
    for v in (-6.59,-3.41):
        m.box(-.74,v,9.04,2.17,.45,1.04,'gun')
        m.ring(-.74,v,10.69,1.35,.08,'steel','Y',40)
    run(m,[(-9.2,-5,27.36),(-9.2,-5,29.91),(-.74,-5,29.91),(-.74,-5,11.91)],.668,'lagging')
    for z in [15.75,21.56,25.07]:
        collar(m,-.74,-5,z,.76,'steel',.169)
        m.box(-2.84,-5,z-.093,2.91 if z<17 else 4.78,.21,.186,'steel')
        m.beam((-3.4 if z<17 else -5.67,-5,z-1.43),(-1.32,-5,z-.096),.19,.17,'gun')
    frame(m,-2.62,.35,-.83,2.69,[4.34,7.53],ends=())
    deck(m,-2.91,.67,-1.12,2.91,7.56,'flr')
    cage(m,-1.06,3.03,.11,7.56,1)
    for i,x in enumerate((-2.01,-.29)):
        m.cyl(x,1.1,7.56,.51,.54,'gun')
        m.cyl(x,1.1,8.1,.44,1.25,'brushed',36,.219)
        m.cyl(x,1.1,9.35,.219,.52,'steel')
        m.cyl(x,1.1,9.87,.219,1.19,'brushed',36,.458)
        collar(m,x,1.1,11.07,.53,'enamel',.19,12)
        m.cyl(x,1.1,11.13,.365,.73,'inox')
        run(m,[(x,1.1,11.83),(x,1.1,12.58),(x,2.12,12.58),(x,2.12,7.25)],.117,'silver')
        run(m,[(x,1.1,7.52),(x,1.1,5.88),(x,-2.75,5.88)],.177,'china')
        dial(m,x,.66,8.55,.162)
    run(m,[(-.74,-2.76,10.69),(-.74,-.32,10.69),(-2.01,-.32,10.69),(-2.01,1.1,10.69)],.236,'brushed')
    run(m,[(-.74,-.32,10.69),(-.29,-.32,10.69),(-.29,1.1,10.69)],.164,'inox')
    run(m,[(-2.01,-2.75,5.88),(-.29,-2.75,5.88)],.216,'steel')

def exchanger(m,x,y,paint):
    # Shell flanges, tie bolts, two saddles and inspection ports.
    k=GOLD if paint else 'brushed'
    z=3.01
    m.group('Preheater %g %g'%(x,y))
    plinth(m,x,y,2.69,5.35)
    m.rod((x,y-2.83,z),(x,y+2.83,z),1.23,k,48)
    for v in (-1.74,1.74):
        m.box(x,y+v,.48,2.17,.48,1.95,'graphite')
        m.ring(x,y+v,z,1.249,.06,'steel','Y',40)
    if paint:m.rod((x,y-.55,z),(x,y+.55,z),1.252,GREEN,48)
    for s in SIDES:
        v=y+s*2.84
        m.rod((x,v-.107,z),(x,v+.107,z),1.31,'steel',48)
        m.rod((x,v,z),(x,v+s*.17,z),1.22,'inox',48)
        for j in range(20):
            a=j*tau/20
            X,Z=x+1.116*cos(a),z+1.116*sin(a)
            m.rod((X,v+s*.111,Z),(X,v+s*.235,Z),.061,'iron',6)
        m.cyl(x,y+s*1.98,4.16,.204,.42,'steel')
        collar(m,x,y+s*1.98,4.51,.286,'gun',.116,8)
    m.cyl(x,y+.82,4.19,.047,.39,'brass')
    dial(m,x,y+.82,4.68,.149)

def pump_set(m,x,y,k,n):
    m.group('Transfer pump %d'%n)
    plinth(m,x,y,3.34,1.41)
    drive(m,x+.73,y,1.18,k,1.52,.55)
    m.box(x+.73,y,.49,1.21,.83,.33,'steel')
    m.rod((x-1.27,y,1.18),(x-.63,y,1.18),.598,'brushed',40)
    m.rod((x-1.18,y,1.18),(x-1.08,y,1.18),.676,'gun',40)
    m.box(x-.96,y,.49,.64,.67,.44,'iron')
    m.rod((x-.72,y,1.18),(x+.14,y,1.18),.142,'steel',20)
    run(m,[(x-1.26,y,1.18),(x-1.59,y,1.18),(x-1.59,y,.18)],.135,'inox')
    m.group('Pump coupling %d'%n,(x-.41,y,1.18))
    for j in range(5):
        a=j*tau/5
        m.rod((x-.59,y+.23*cos(a),1.18+.23*sin(a)),(x-.27,y+.23*cos(a),1.18+.23*sin(a)),.05,'brass',8)
    m.ring(x-.46,y,1.18,.249,.054,'gun','X',22)


def preheat(m):
    for y in (-18.15,-9.25):
        for x in (10.,13.65):
            exchanger(m,x,y,y<-14)
        m.group('Preheat crossover')
        run(m,[(10,y+1.98,4.46),(10,y+1.98,5.5),(13.65,y+1.98,5.5),(13.65,y+1.98,4.46)],.173,'inox')
        for x in (10.,13.65):
            tee(m,x,y+1.98,5.21,.215)
        m.group('Preheater galleries')
        frame(m,15.55,16.38,y-2.48,y+2.48,[2.24],ends=())
        deck(m,15.38,16.53,y-2.68,y+2.68,2.25,'rb')
        cage(m,15.91,y-2.82,.11,2.25)
    for i,x in enumerate((7.95,11.85,15.75)):
        pump_set(m,x,-25.38,['china','viridian','fuelblue'][i],i)
    m.group('Pump discharge lines')
    for i,(x,u) in enumerate(((6.99,10),(10.89,13.65),(14.79,13.65))):
        h=4.97+i*.59
        y=-20.13 if i!=2 else -11.23
        path=[(x,-25.38,1.65),(x,-25.38,h)]
        if i==2:path.extend([(x,-23.34,h),(15.65,-23.34,h),(15.65,y,h)])
        else:path.append((x,y,h))
        run(m,path+[(u,y,h),(u,y,4.44)],.18,'steel' if i!=1 else 'inox')
        collar(m,x,-25.38,2.41,.253,'gun',.12,8)
        tee(m,x,-25.38,3.52,.249)
    # Pipe clamps carried by the edge of the access deck.
    for y in (-20.63,-15.67,-11.73):
        m.box(16.4,y,2.25,.13,.13,3.59,'gun')
        m.box(16.04,y,5.84,.92,.14,.13,'steel')
    run(m,[(10,-11.23,4.46),(10,-11.23,5.49),(7.53,-11.23,5.49),
           (7.53,-16.17,5.49),(10,-16.17,5.49)],.19,'viridian')
    trestle(m,7.53,-14.4,5.3,1.27)
    # Process frame behind the forecourt booster.
    pump_set(m,-3.04,-24.88,'viridian',3)
    m.group('Air cooling lines')
    cooling(m,-11.42,-21.8,2,3,5.85)
    m.group('Air cooling lines')
    run(m,[(-4,-24.88,1.63),(-4,-24.88,4.16),(-7.58,-24.88,4.16)],.175,'china')
    run(m,[(-15.26,-26.21,4.16),(-7.58,-26.21,4.16)],.208,'china')
    run(m,[(-11.42,-26.21,4.16),(-11.42,-27.2,4.16),(-11.42,-27.2,.11)],.142,'steel')
    for u in (-15.26,-11.42,-7.58):
        run(m,[(u,-18.44,5.21),(u,-17.21,5.21),(u,-17.21,3.36)],.166,'inox')
    run(m,[(-15.26,-17.21,3.36),(-6.14,-17.21,3.36),(-6.14,-9.91,3.36)],.231,'inox')
    trestle(m,-6.14,-14.5,3.13,1.08)

def main_rack(m):
    # Six separate pipes above a continuous service passage.
    m.group('Central rack / steelwork')
    for j in range(8):
        y=-24.1+5.12*j
        for x in (1.22,5.28):
            m.box(x,y,.11,.66,.69,.38,'concrete')
            m.box(x,y,.49,.43,.42,.086,'steel')
            m.box(x,y,.56,.203,.266,4.45,'graphite')
            s=1 if x<2 else -1
            m.beam((x,y,3.55),(x+.93*s,y,4.97),.135,.125,'steel')
        m.box(3.25,y,4.9,4.57,.31,.29,'gun')
        for x in RACK:
            m.box(x,y,5.19,.34,.21,.073,'steel')
    for x in (.96,5.54):
        m.box(x,-6.42,4.85,.16,38.04,.31,'gun')
        rail(m,(x,-25.42,5.19),(x,12.58,5.19))
    for y in [-24.1,-13.86,-3.62,6.62]:
        m.box(3.25,y,5.87,4.72,.133,.112,'brushed')
        for u in (.96,5.54):
            m.box(u,y,5.13,.105,.133,.76,'steel')
    for y in (-25.42,12.58):
        m.box(3.25,y,4.95,4.74,.149,.24,'gun')
        rail(m,(.96,y,5.19),(5.54,y,5.19))
    m.group('Central rack / six continuous runs')
    for i,x in enumerate(RACK):
        # Each front bend drops to a flanged under-slab pipe. The far ends
        # split at different stations to preserve elbow and valve clearances.
        y=12.15-.71*i
        path=[(x,-25.04,.16),(x,-25.04,5.46),(x,y,5.46)]
        if i<3:
            path += [(x,y,3.7-.49*i),(6.31+i*.75,y,3.7-.49*i),(6.31+i*.75,16.85,3.7-.49*i)]
        else:
            path += [(x,y,2.9-.56*(i-3)),(x+3.26,y,2.9-.56*(i-3)),(x+3.26,y,.13)]
        run(m,path,.204,['brushed','silver','inox','steel','inox','brushed'][i])
        collar(m,x,-25.04,.32,.266,'gun',.172,8)
        m.cyl(x,-25.04,.11,.26,.137,'graphite')
    # Instrumented product takeoffs. The receiver and vacuum skirt tie into
    # the near side of the rack, with separate feeds on the exchanger side.
    for i,(y,x,z) in enumerate([(-21.8,-4,4.16),(-9.46,-5.4,6.75),(-8.44,-4.48,9.61),(5.08,-2.67,5.1)]):
        u=RACK[i]
        p=[(u,y,5.46),(u,y,z if z>6 else 3.03),(x,y,z if z>6 else 3.03)]
        if i==0:p.extend([(x,y,4.16),(x,-24.88,4.16)])
        if i==3:p.extend([(x,9.5,3.03),(x,9.5,4.72)])
        run(m,p,.144,'inox')
    run(m,[(4.65,-11.23,5.46),(7.53,-11.23,5.46)],.169,'steel')
    for i,(v,z) in enumerate([(13.04,14.86),(13.81,21.23),(14.41,27.23)]):
        x=8.44+1.04*i
        run(m,[(x,16.29,z),(x,v,z),(x,v,4.45),(RACK[5-i],v,4.45),
               (RACK[5-i],7.61-i,4.45),(RACK[5-i],7.61-i,5.46)],.163,'inox')
        for a in range(1,5):
            h=a*5.58
            if h>z:break
            m.box(x,(v+15.96)/2,h,.152,16.14-v,.145,'steel')
            collar(m,x,v,h,.206,'gun',.087,6)

def manifold(m,gas_height=5.46):
    station(m,False,exposed=True)
    m.group('Transfer manifold')
    # Approach the rack from below and above so all five risers remain separate.
    for i,k in enumerate(['china','viridian','inox','enamel','steel']):
        y=(i-2)*1.057
        u=RACK[5-i]
        z=3.55+(i-2)*.38
        path=[(16.25,y,3.55),(14,y,3.55)]
        if i!=2:path.append((14,y,z))
        path.extend([(u,y,z),(u,y,gas_height if i==4 else 5.46)])
        run(m,path,.167,k)
        tee(m,15.55,y,3.55,.205)
    for x in (7.08,12.64):
        for y in (-2.8,2.8):
            m.box(x,y,.109,.55,.55,.34,'concrete')
            m.box(x,y,.45,.177,.177,4.47,'graphite')
        for i in range(5):
            y=(i-2)*1.057
            m.box(x,y,2.46+.38*i,.24,1.074,.16,'steel')
            m.box(x,y+.523,2.46,.15,.109,.14+i*.38,'steel')
        m.box(x,0,2.25,.16,5.65,.21,'gun')
    for x,y in [(-11,28.87),(-7,-28.45),(12,-28.45),(10,28.87)]:
        m.box(x,y,.111,7.1,.41,.024,'iron')
        for j in range(46):m.box(x-3.39+j*.15,y,.132,.049,.39,.021,'galv')

def heater_train(m,advanced=False):
    furnace(m,-12.63,14.14,27.8 if advanced else 23.93,False)
    m.group('Heater / crude and bottoms circuits')
    # Crude charging line, heater transfer and hot bottoms reheat loop.
    if not advanced:run(m,[(1.85,6.09,5.46),(1.85,6.09,3.08),(-9.86,6.09,3.08),(-9.86,6.09,7.32),
           (-9.86,10.01,7.32)],.249,'viridian')
    run(m,[(-10.97,18.34,9.17),(-10.97,26.64,9.17),(9,26.64,9.17),(9,22.17,9.17)],.362,'lagging')
    for x in (-8.77,-2.78,3.19,8.27):
        trestle(m,x,26.64,8.81,1.32)
    run(m,[(6.38,20.76,4.64),(4.06,20.76,4.64),(4.06,25.44,4.64),
           (-12.61,25.44,4.64),(-12.61,18.35,4.64)],.213,'inox')
    for x in (-9.24,-3.19,2.94):
        trestle(m,x,25.44,4.43,1.34)
    west=-19.23 if advanced else -18.29
    run(m,[(-16.84,14.14,8.14),(west,14.14,8.14),(west,-5.,8.14),(-15.26,-5.,8.14)],.34,'lagging')
    supports=(12,6,1.33,-1.01) if advanced else (12,6,.2,-4.2)
    for y in supports:trestle(m,west,y,7.8,.92 if advanced else 1.)
    if not advanced:trestle(m,-9.86,7.99,7.07,1.16)
    trestle(m,-10.97,22.41,8.81,1.29)
    trestle(m,-12.61,22.41,4.43,1.29)
    m.group('Feed surge drum / inlet strainers')
    drum(m,-14.29,22.33,2.22,1.39,5.04,'brushed',axis='Y')
    for v in (20.36,24.3):
        run(m,[(-14.29,v,3.51),(-14.29,v,5.41),(-12.61,v,5.41),(-12.61,v,4.64)],.164,'steel')
        tee(m,-14.29,v,4.57,.218)
    if advanced:return
    for z,y in ((4.51,-7.9),(13.46,-9.19)):
        run(m,[(-5.12,y,z),(-1.19,y,z),(-1.19,y,.13)],.16,'inox')
        tee(m,-2.41,y,z,.217)

def distillation(m):
    palette.update(vacuumGreen='064327',processGold='FFB500')
    metals.update([GREEN,GOLD])
    towers(m)
    overheads(m)
    preheat(m)
    main_rack(m)
    manifold(m)
    heater_train(m)


def working_preview(sc,burners=True,pump_axis=0):
    # Loop the driven parts and optional burner-port glow. Runtime
    # export keeps the parked transforms so it can use the production clock.
    sc.frame_start=1
    sc.frame_end=96
    sc.render.fps=24
    for ob in sc.objects:
        part=ob.get('assembly','')
        if part.startswith('Air cooler rotor'):
            axis,turns=2,4
        elif part.startswith(('Pump coupling','Compressor coupling')):
            axis,turns=pump_axis,8
        else: continue
        for t in (1,97):
            ob.rotation_euler[axis]=(t-1)/96*tau*turns
            ob.keyframe_insert(data_path='rotation_euler',index=axis,frame=t)
        action=ob.animation_data.action
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for k in curve.keyframe_points:k.interpolation='LINEAR'
    if not burners:
        sc.frame_set(1)
        return
    glow=matcache['hearth'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for i in range(33):
        glow.default_value=1.94+.25*sin(i*pi*5/8)+.105*sin(i*pi*7/8)
        glow.keyframe_insert(data_path='default_value',frame=1+3*i)
    sc.frame_set(1)
