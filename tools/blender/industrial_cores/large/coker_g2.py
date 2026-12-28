"""TL6 refinery conversion attachment. Metres. Core at +X, front at -Y."""
import gzip
from coker_train import derrick, DECK, joint, hoop
from oil_services import *
from oil_surface import grain_finish

DRUMS=(-10.35,.25)
FIRES=(-15.83,-9.55)
Y=-10.7
TICKS=384
palette.update(cutRed='A5392B',cutTrim='813424',cutSilver='C5C6C4',cutBrown='A56449',cutBelt='252B2E',cutDust='413C38')
metals.update(('cutRed','cutTrim','cutSilver','cutBrown'))

def finishes():
    grain_finish({
        'cutSilver':(5,.63,.34,(1.8,1.8,.29),.17),
        'cutBrown':(6,.51,.47,(.41,3.,3.),.33),
        'cutRed':(7,.21,.37,(1.4,1.4,.41),.2),
        'cutTrim':(7,.24,.43,(2.,1.,.21),.21),
        'cutDust':(0,.02,.87,(1.,1.,1.),.35),
        'ckFrame':(7,.32,.47,(1.95,1.95,.3),.23),
        'ckZinc':(5,.59,.39,(.5,.5,4.),.22),
        'ckRoll':(6,.71,.29,(5.,.6,.6),.12),
        'brushed':(6,.61,.32,(.45,.45,3.9),.18),
        'inox':(6,.51,.35,(1.,1.,.35),.15),
        'traySeal':(0,.02,.81,(1.,1.,1.),.15)})
    firebox_finishes()

def firebox_finishes():
    for k,mat in matcache.items():
        if k.startswith('RF'):
            bs=mat.node_tree.nodes['Principled BSDF']
            mat['industrial_family']=6 if k.startswith('RFS') else 7
            bs.inputs['Metallic'].default_value=.63 if k.startswith('RFS') else .19
            bs.inputs['Roughness'].default_value=.35 if k.startswith('RFS') else .43

def fireboxes(m):
    # Standalone module-footprints Reformer G3, near LOD. One scaled assembly
    # per heater, including the heat recovery plenum, galleries and flue.
    raw=json.loads(gzip.decompress((Path(__file__).resolve().parents[4]/'art_source/industrial_cores/large/oil_bays/coker-g2/reformer_firebox.json.gz').read_bytes()))
    for j,x in enumerate(FIRES):
        m.group('G3 reformer firebox %d'%j)
        m.box(x,-23.03,.11,5.58,11.77,.18,'concrete',.12)
        for mat,(pts,faces) in raw['groups'].items():
            if mat.startswith('Salvage_') and mat!='Salvage_Black':continue
            if mat=='Advanced_Melt':m.group('Burner ports')
            off=len(m.m.vertices)
            m.m.vertices.extend([(x+(a-6.2)*.54,-28.68+(b-4.6)*.54,.21+c*.54) for a,b,c in pts])
            used=set()
            for a,b,c,col in faces:
                face=tuple(sorted((a,b,c)))
                if len(set(face))<3 or face in used:continue
                used.add(face)
                k=('RFS' if mat=='Advanced_Stainless' else 'RFE')+col
                if mat=='Advanced_Melt':k='hearth'
                elif mat=='Salvage_Black':k='black'
                elif k not in palette:
                    palette[k]=col
                    metals.add(k)
                m.m.face((a+off,b+off,c+off),k)
            m.group('G3 reformer firebox %d'%j)
        for z in (2.05,5.64):
            run(m,[(x+2.34,-21,z),(x+2.98,-21,z),(x+2.98,-16.66,z)],.169)
            joint(m,(x+2.98,-20,z),(0,1,0),.17,6)
        # Close the exchanger branch left by the separate Reformer cooler.
        m.rod((x+2.63,-27.384,4.206),(x+2.81,-27.384,4.206),.598,'ckZinc',36)
        m.rod((x+2.81,-27.384,4.206),(x+2.86,-27.384,4.206),.484,'gun',36)
        for a in range(12):
            y=-27.384+.53*cos(tau*a/12)
            z=4.206+.53*sin(tau*a/12)
            m.rod((x+2.81,y,z),(x+2.867,y,z),.032,'gun',6)
        # Scaled firebox access is supplemented with full-size steps and railings.
        deck(m,x-2.45,x+2.45,-29.86,-28.68,2.45,'flr')
        for u in (-2,0,2):
            m.beam((x+u,-29.76,2.31),(x+u,-28.17,1.22),.14,.145,'gun')
        cage(m,x-2.01,-29.2,.11,2.45,side=1)
    m.group('Heater header')
    for z in (2.05,5.64):
        run(m,[(-12.85,-16.66,z),(-4.72,-16.66,z)],.239,'ckZinc')
        for x in FIRES:tee(m,x+2.98,-16.66,z,.276)
    for x in [-11,-7.7]:
        trestle(m,x,-16.66,5.39,1.1)
        m.box(x,-16.66,1.65,1.2,.16,.17,'ckFrame')

def flight(m,a,b,width=1.06):
    a,b=Vector(a),Vector(b)
    d=b-a
    n=ceil(d.z/.19)
    along=Vector((d.x,d.y,0)).normalized()
    side=Vector((-along.y,along.x,0))
    for s in SIDES:
        v=side*(s*width/2)
        m.beam(a+v-Vector((0,0,.13)),b+v-Vector((0,0,.13)),.11,.17,'ckFrame')
        rail(m,a+v,b+v)
    for i in range(n):
        p=a.lerp(b,(i+.52)/n)
        m.beam(p-side*width/2,p+side*width/2,hypot(d.x,d.y)/n+.038,.076,'ckZinc')
        q=p-along*(hypot(d.x,d.y)/n*.42)+Vector((0,0,.048))
        m.beam(q-side*width/2,q+side*width/2,.047,.026,'yellow')

def drums(m):
    for i,x in enumerate(DRUMS):
        m.group('Tower columns %d'%i)
        for s in SIDES:
            for t in SIDES:
                u,v=x+s*4.44,20+t*4.46
                m.box(u,v,.11,1.18,1.18,1.43,'concrete',.095)
                m.box(u,v,1.54,.91,.91,.18,'iron')
                m.box(u,v,1.72,.44,.41,DECK-1.74,'ckFrame')
                for z in (10.34,15.47,20.6,DECK):
                    m.box(u,v,z-.91,.59,.64,.89,'gun')
                    m.beam((u,v,z-2.18),(u-2*s,v,z-.3),.27,.26,'ckFrame')
                    m.beam((u,v,z-2.18),(u,v-2*t,z-.3),.26,.25,'ckFrame')
            for z in (10.34,DECK):
                m.box(x,20+s*4.46,z-.47,9.18,.31,.38,'ckFrame')
                m.box(x+s*4.44,20,z-.47,.31,9.19,.38,'ckFrame')
        m.group('Silver coke drum %d'%i)
        m.cyl(x,20,6.18,1.26,.99,'gun',48)
        m.cyl(x,20,7.16,1.22,4.09,'inox',64,4.02)
        m.cyl(x,20,11.24,4.02,11.87,'cutSilver',72)
        m.oval(x,20,23.11,4.02,4.02,1.96,'inox',56)
        for z in (6.49,7.08):collar(m,x,20,z,1.38,'ckZinc',.16,20)
        for n in range(7):m.cyl(x,20,11.37+1.907*n,4.044,.049,'ckZinc',72)
        for j in range(16):
            a=tau*j/16
            m.cyl(x+4.018*cos(a),20+4.018*sin(a),11.3,.023,11.79,'galv',5)
        for z in [11.35,15.47,20.6]:
            ring_walk(m,x,20,z,4.04,.92,0)
            collar(m,x,20,z-.45,4.084,'ckFrame',.31,24)
        # Guided straight cutting towers from the standalone coker family.
        derrick(m,x,i)
        part=m.parts['Cutting tower %d'%i]
        part.finishes[:]=[{'ckFrame':'cutRed','ckZinc':'cutTrim'}.get(k,k) for k in part.finishes]
        m.group('Cutting tower %d'%i)
        for s in SIDES:
            for t in SIDES:
                m.box(x+2.14*s,20+2.14*t,DECK+.13,.34,.34,12.51,'cutRed')
            m.box(x,20+s*2.14,38.08,4.57,.33,.44,'cutRed')
        for t in SIDES:
            m.box(x+t*2.14,20,38.13,.31,4.63,.4,'cutRed')
            m.box(x,20+t*2.14,34.01,4.5,.32,.31,'cutRed')
        for z in (DECK+.21,30.06,34.28):
            for t in SIDES:
                m.box(x,20+t*2.14,z-.18,4.61,.31,.23,'cutRed')
                for u in SIDES:
                    m.box(x+u*2.14,20+t*2.14,z-.16,.45,.46,.5,'cutTrim')
                m.beam((x+t*2.14,17.86,z+.18),(x-t*2.14,17.86,z+3.94),.169,.157,'cutRed')
        for t in SIDES:
            m.box(x,20+t*2.56,38.41,5.47,.22,.21,'cutRed')
            m.box(x+t*2.56,20,38.41,.22,5.47,.21,'cutRed')
        m.rod((x-.85,20,39.02),(x+.85,20,39.02),.435,'gun',32)
        for u in (x-.91,x+.91):m.rod((u-.092,20,39.02),(u+.092,20,39.02),.51,'ckZinc',32)
        rail(m,(x-4.86,24.81,DECK),(x+4.86,24.81,DECK))
        m.group('Drum access %d'%i)
        # Reversing flights leading onto independent cantilevered landings.
        for j,z in enumerate((11.35,15.47,20.6,DECK)):
            sign=(-1 if i==0 else 1)*(-1)**j
            u=x+sign*3.64
            deck(m,u-.64,u+.64,13.55,16.82,z,'fl' if sign<0 else 'fr')
            m.beam((u,13.7,z-.16),(x+sign*4.44,15.54,z-1.52),.18,.21,'gun')
            if j: flight(m,(x-sign*3.02,14.14,(11.35,15.47,20.6)[j-1]),(x+sign*3.02,14.14,z))
        cage(m,x+(-4.39 if not i else 4.39),14.25,.11,11.35)
        m.group('Coker head %d'%i)
        z=32.57-i*3.83
        m.box(x,20,z-.03,1.36,.96,.89,'ckHoist',.047)
        for t in SIDES:
            m.rod((x+.4*t,19.52,z+.44),(x+.4*t,19.44,z+.44),.117,'gun',16)
    m.group('High cutting bridge')
    deck(m,-7.69,-2.41,18.97,21.03,36.31,'fb')
    for y in [19.03,20.97]:
        for z in (34.85,36.13):m.box(-5.05,y,z-.1,6.4,.22,.23,'cutRed')
        for j in range(6):
            u=-8.22+j*1.058
            m.beam((u,y,34.86 if j%2 else 36.13),(u+1.06,y,36.13 if j%2 else 34.86),.156,.154,'cutRed')
    for u in (-8.21,-1.89):
        for z in (34.85,36.13):m.box(u,20,z-.1,.26,4.4,.24,'cutRed')
        m.box(u,20,36.16,1.12,2.11,.15,'ckFrame')
        cage(m,u,20,34.28,36.31)
    deck(m,-5.52,-4.58,15.19,24.81,DECK,'fb')


# Centreline of each enclosed run. End drops inside a stationary transfer.
BELTS=[((.55,17.68,4.56),(-17.53,17.68,4.56),14),
       ((-17.53,17.68,3.16),(-17.53,Y,8.44),22),
       ((-17.53,Y,7.02),(-12.94,Y,7.02),4)]

def conveyor(m,i):
    a,b,count=BELTS[i]
    a,b=Vector(a),Vector(b)
    f=(b-a).normalized()
    across=Vector((-f.y,f.x,0)).normalized()
    up=f.cross(across)
    pitch=(b-a).length/count
    def piece(lo,hi,w,d,h,k,off=0.):
        # Extrude rectangular sections in the belt's local basis.
        m.m.solid([[p+across*(off+u*w/2)+up*(h+v*d/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                   for p in (a+f*lo,a+f*hi)],k)
    length=pitch*count
    m.group('Conveyor casing %d'%i)
    piece(0,length,1.57,.34,-.25,'ckFrame')
    piece(0,length,1.43,.1,-.05,'cutBelt')
    for s in SIDES:
        piece(0,length,.106,.54,.1,'brushed',s*.77)
        piece(0,length,.114,.092,.37,'ckZinc',s*.77)
        piece(0,length,.095,.11,.93,'ckZinc',s*.77)
    for j in range(count):
        pos=j*pitch
        for s in SIDES:piece(pos,pos+.086,.088,.61,.65,'steel',s*.77)
        # Inspection grilles over the moving flights.
        if j%5 in (1,2,3):
            for u in (-.54,-.18,.18,.54):piece(pos,pos+pitch,.044,.048,.95,'ckFrame',u)
            for k in range(5):piece(pos+pitch*k/5,pos+pitch*k/5+.033,1.57,.04,.987,'steel')
        else:piece(pos,pos+pitch-.022,1.63,.114,.96,'cutSilver')
        piece(pos,pos+.061,1.65,.076,1.025,'ckFrame')
        if j%4==0 and j>0 and i<2:
            pt=a+f*pos
            for s in SIDES:
                x,y,z=pt+across*(1.01*s)
                m.box(x,y,.11,.43,.44,.36,'concrete')
                m.box(x,y,.47,.156,.16,z-.74,'ckFrame')
                m.beam((x,y,z-1.15),pt+across*(s*.36)-up*.41,.112,.112,'steel')
            m.beam(pt-across*1.16-up*.47,pt+across*1.16-up*.47,.22,.21,'ckFrame')
    if i==1:
        for v in (1.1,1.55):
            m.beam(a+across*v-up*.29,b+across*v-up*.29,.44,.094,'gun')
        rail(m,a+across*1.78-up*.26,b+across*1.78-up*.26)
        for j in range(11):
            p=a+f*(j*length/11)
            m.beam(p+across*.54-up*.4,p+across*1.78-up*.4,.19,.18,'ckFrame')
    # One additional pitch enters from inside the incoming housing. The
    # texture repeats exactly when the covered first and last cells swap.
    m.group('Belt flights %d'%i,tuple(a))
    for j in range(-1,count):
        d=j*pitch
        piece(d,d+.125,1.31,.27,.168,'ckHoist')
        for s in SIDES:
            for k in range(3):
                p=a+f*(d+pitch*(.24+k*.27))+across*s*.257+up*(.196+.075*(k%2))
                m.oval(*p,.258,.245,.209,'cutDust' if k!=1 else 'cutBelt',7)

def recovery(m):
    for i,x in enumerate(DRUMS):
        m.group('Dewatering receiver %d'%i)
        m.box(x,20,.11,6.1,5.84,.46,'concrete',.11)
        m.box(x,20,.56,5.67,5.54,5.7,'brushed',.24)
        for n in range(6):
            m.box(x+(n-2.5)*.848,17.193,1.24,.818,.088,4.64,'cutSilver')
        m.box(x,20,6.25,5.74,5.61,.14,'ckZinc',.12)
        for z in (1.16,5.98):m.box(x,17.15,z,5.36,.11,.14,'ckFrame')
        for s in SIDES:
            m.box(x+s*2.57,17.15,.75,.092,.18,5.44,'gun')
            m.box(x+s*2.93,20,1.59,.46,2.38,3.07,'ckZinc',.09)
        deck(m,x-2.85,x+2.85,16.02,17.18,1.54,'flr')
        for u in (x-1.89,x+1.89):m.box(u,16.6,.11,.14,.16,1.39,'ckFrame')
        m.box(x,17.06,3.52,1.76,.16,1.23,'ckFrame',.052)
        m.box(x,16.97,3.61,1.58,.06,1.06,'ckZinc',.075)
        for u in (-.67,.67):
            for h in (3.74,4.53):m.rod((x+u,16.92,h),(x+u,16.867,h),.057,'gun',6)
        cage(m,x+2.15,15.98,.11,1.54)
    m.group('Sour water knockout')
    drum(m,-5.05,11.22,2.04,1.24,7.6,'inox')
    for x in DRUMS:
        u=x+1.62 if x<0 else x-1.62
        run(m,[(x,17.26,2.93),(x,12.65,2.93),(u,12.65,2.93),(u,11.22,2.93),(u,11.22,2.32)],.211)
        joint(m,(x,15.07,2.93),(0,1,0),.211)
        tee(m,x,13.33,2.93,.27)
    for i in range(3):conveyor(m,i)
    # Return water buffer, dual polishing cartridges and pumps.
    m.group('Quench water return')
    drum(m,-8.22,1.47,2.45,1.63,7.22,'brushed')
    for x in (-10.62,-6.1):
        vessel(m,x,6.2,.11,1.39,5.74,'cutSilver','ckFrame',legs=.58)
        run(m,[(x,6.2,5.67),(x,6.2,6.78),(x,1.47,6.78),(x,1.47,3.86)],.225)
        joint(m,(x,4.15,6.78),(0,1,0),.225)
        run(m,[(x,7.46,2.24),(x,9.02,2.24),(-7.15,9.02,2.24)],.194)
        tee(m,x,8.19,2.24,.235)
    run(m,[(-7.15,9.02,2.24),(-7.15,10.24,2.24)],.25)
    for i in range(2):
        y=-2.07-2.42*i
        pump(m,-7.72,y,'fuelblue')
        pipe=[(-9.5,y,1.33),(-11.71,y,1.33)]
        pipe.extend([(-11.71,-2.07,1.33)] if i else [(-11.71,1.47,1.33),(-11.71,1.47,2.36)])
        run(m,pipe,.162)
    deck(m,-12.9,-3.91,2.84,3.95,2.42,'blr')
    for x in (-12.67,-8.52,-4.12):
        m.box(x,3.42,.11,.19,.19,2.23,'ckFrame')
    cage(m,-12.42,4.04,.11,2.42,side=1)
    for index,y,z in [(0,17.68,5.82),(1,Y,9.69)]:
        m.group('Transfer box %d'%index)
        x=-17.53
        frame(m,x-1.17,x+1.17,y-1.17,y+1.17,[z-3.26])
        m.box(x,y,z-3.29,2.79,2.78,3.29,'ckZinc',.16)
        for h in (z-3.15,z-.2):m.box(x,y,h,2.85,2.84,.13,'gun',.12)
        m.box(x,y,z,2.65,2.64,.14,'cutSilver')
        for u in (-1,1):m.box(x+u*1.02,y-1.39,z-3,.08,.12,2.79,'ckFrame')
        for j in range(6):m.box(x,y-1.412,z-1.21+j*.13,1.64,.11,.063,'gun')
        if index==1:cage(m,x-1.49,y,.11,z,side=1)
    m.group('Coke bypass')
    m.box(-5.05,17.68,3.7,2.63,2.29,2.38,'ckZinc',.18)
    m.box(-5.05,17.68,1.2,1.09,1.19,2.53,'ckFrame',.09,2.01)
    m.box(-5.05,17.68,.11,1.64,1.68,1.12,'iron',.11)

def kiln(m):
    c=Vector((-4.61,Y,4.21))
    axis=Vector((1,0,-.042)).normalized()
    up=Vector((.042,0,1)).normalized()
    def radial(a):return Vector((0,cos(a),0))+up*sin(a)
    def gear(p,r,n,a):
        outline=[radial(a+tau*(j+d)/n)*(r+h) for j in range(n)
                 for d,h in [(-.213,-.105),(-.122,.073),(.122,.073),(.213,-.105)]]
        m.m.solid([[p+v+axis*s*.248 for v in outline] for s in SIDES],'ckFrame')
    center=c+axis*3.03
    angle=pi+.56
    p=center+3.0375*radial(angle)
    m.group('Rotary kiln',tuple(c))
    def ring(t,w,r,mat):
        m.rod(c+axis*(t-w/2),c+axis*(t+w/2),r,mat,72)
    ring(0,15.63,2.11,'cutBrown')
    ring(-.85,7.22,2.148,'cutSilver')
    for j in range(9):ring(-4.38+j*.88,.043,2.174,'ckZinc')
    for t in (-7.29,-6.26,-5.33,4.19,5.15,6.61,7.26):ring(t,.055,2.149,'gun')
    gear(center,2.43,56,angle)
    for t in (2.71,3.35):ring(t,.19,2.255,'brushed')
    for s in SIDES:
        ring(5.85*s,.71,2.322,'ckRoll')
        for j in range(18):
            q=c+axis*(s*5.85)+radial(tau*j/18)*2.204
            m.rod(q-axis*.395,q+axis*.395,.063,'gun',8)
    m.group('Kiln pinion',tuple(p))
    gear(p,.6075,14,angle+pi+pi/14)
    m.rod(p-axis*.65,p+axis*1.37,.175,'ckRoll',24)
    m.group('Roller beds')
    for s in SIDES:
        for t in SIDES:
            q=c+axis*(s*5.85)+radial(1.5*pi+t*.67)*2.812
            m.rod(q-axis*.76,q+axis*.76,.49,'gun',32)
            m.box(q.x,q.y,.11,2.23,1.59,q.z-.51,'concrete',.08)
            for u in SIDES:
                v=q+axis*.86*u
                m.box(v.x,v.y,q.z-.44,.21,.83,.72,'steel',.05)
                m.rod(v-axis*.23,v+axis*.23,.157,'ckRoll',20)
    m.group('Kiln service landing')
    # Outboard walkway and stairs run parallel to the shell. The steps
    # finish on fixed steelwork and stay outside the pinion sweep.
    deck(m,-3.56,3.49,-15.89,-13.31,1.61,'fr')
    for x in (-3.28,.5,3.16):
        for y in (-15.58,-13.36):
            m.box(x,y,.11,.49,.51,.31,'concrete')
            m.box(x,y,.42,.18,.17,1.09,'ckFrame')
    m.box(-5.94,-15.16,.11,.5,1.32,.2,'concrete')
    flight(m,(-5.94,-15.16,.31),(-3.56,-15.16,1.61),1.17)
    m.box(.95,p.y-.25,1.61,3.63,1.63,.19,'gun')
    drive(m,1.24,p.y,p.z-.13,'fuelblue',2.86,.653)
    m.box(1.28,p.y,1.78,2.89,.89,.32,'steel')
    m.box(-.63,p.y,1.78,.86,1.18,1.43,'fuelblue',.12)
    for x in (-1.98,-1.17):m.box(x,p.y-.77,1.63,.069,.07,1.89,'yellow')
    for j in range(10):m.box(-1.575,p.y-.77,1.85+.17*j,.88,.079,.062,'yellow')
    for i,x in enumerate((-13.35,4.16)):
        m.group('Kiln hood %d'%i)
        m.box(x,Y,.11,2.73,4.65,.49,'concrete',.12)
        m.box(x,Y,.6,2.63,4.58,7.82 if i==0 else 5.86,'brushed',.28)
        for s in SIDES:
            m.box(x+s*.91,Y-2.28,.68,.096,.124,7.55 if i==0 else 5.62,'ckFrame')
        for z in (1.23,5.77):m.box(x,Y-2.33,z,1.93,.12,.11,'ckZinc')
        for j in range(8):m.box(x,Y-2.3,1.91+j*.16,1.55,.12,.062,'ckFrame')
        m.rod((x,Y-2.26,4.14),(x,Y-2.49,4.14),.45,'gun',32)
        m.rod((x,Y-2.49,4.14),(x,Y-2.51,4.14),.29,'hearth',28)
    m.group('Discharge cooler')
    drum(m,7.44,Y,3.24,1.54,3.89,'brushed')
    for j in range(15):m.rod((5.75+j*.245,Y,3.24),(5.81+j*.245,Y,3.24),1.626,'ckFrame',40)
    m.box(4.16,Y,6.46,2.84,4.73,1.29,'gun',.11)
    for j in range(7):m.box(4.16,Y-2.36,6.6+j*.15,2.71,.124,.062,'galv')
    run(m,[(4.16,Y,7.73),(4.16,Y,9),(7.44,Y,9),(7.44,Y,4.6)],.29,'steel')


def processing(m):
    column(m,10.5,20.5,2.84,29,[6,14,21,27],'ckZinc')
    m.group('Coker vapours')
    for x in DRUMS:
        run(m,[(x,23.56,23.36),(x,26.41,23.36)],.32)
        joint(m,(x,25.16,23.36),(0,1,0),.32)
    run(m,[(DRUMS[0],26.41,23.36),(10.5,26.41,23.36),(10.5,23,23.36)],.45)
    for u in (-8.8,2.5):
        m.box(u,25.5,22.78,.23,2.4,.15,'ckFrame')
        m.beam((u,26.5,22.83),(u,24.48,25.51),.17,.158,'ckFrame')
    m.group('Fractionator overhead')
    run(m,[(10.5,20.5,31.16),(10.5,20.5,32.5),(15.32,20.5,32.5),(15.32,20.5,5.7),(15.32,12,5.7)],.268)
    for z in (8,17,22,26):m.box(14.29,20.5,z,2.41,.21,.17,'ckFrame')
    # The catalytic loop shares the right rack with the hydrogen train.
    for i,(x,y,r,h) in enumerate(((9.86,1.9,3.16,18.4),(9.86,10.34,2.44,20.7),(2.45,4.78,2.26,15.9),(2.28,-3.09,1.51,10.2))):
        m.group(('Catalyst regenerator','Riser vessel','Hydrocracker','Separator')[i])
        m.cyl(x,y,.11,r+.39,.52,'concrete',48)
        m.cyl(x,y,.63,r*.84,2.66,'ckFrame',48)
        vessel(m,x,y,.1,r,h,'cutSilver','ckZinc',legs=2.22)
        for z in (4.55,h-2.37):
            ring_walk(m,x,y,z,r,.93,.22)
            collar(m,x,y,z-.43,r+.044,'ckZinc',.23)
        cage(m,x-r-.47,y,.11,h-2.37)
    m.group('Catalyst crossover')
    run(m,[(9.86,1.9,18.12),(9.86,1.9,26.47),(9.86,10.34,26.47),(9.86,10.34,20.44)],.87,'brushed')
    for y in (1.9,10.34):joint(m,(9.86,y,22.5),(0,0,1),.87,18)
    run(m,[(9.86,8.11,6.5),(9.86,4.87,9.23)],.52,'steel')
    m.group('Cracked product')
    run(m,[(11.97,10.34,12.11),(13.8,10.34,12.11),(13.8,20.5,12.11),(13.03,20.5,12.11)],.28)
    m.group('Hydrogen separation')
    run(m,[(2.45,4.78,15.61),(2.45,4.78,17.76),(3.04,-3.09,17.76),(2.28,-3.09,17.76),(2.28,-3.09,10.04)],.255)
    run(m,[(.32,4.78,9.32),(-.84,4.78,9.32),(-.84,9.21,9.32),(6.26,9.21,9.32),(6.26,19.61,9.32),(8.16,19.61,9.32)],.22)
    m.group('Visbreaking soaker')
    vessel(m,-4.72,-21,.11,1.49,9.18,'brushed','ckFrame',legs=.66)
    for z in (2.05,5.64):run(m,[(-4.72,-16.66,z),(-4.72,-19.73,z)],.228)
    m.group('Hot charge')
    run(m,[(-12.85,-16.66,5.64),(-15.21,-16.66,5.64),(-15.21,-16.66,10.7),(-15.21,-13.71,10.7),(-14.45,-13.71,10.7),(-14.45,11.88,10.7),(.25,11.88,10.7)],.31)
    for x in DRUMS:
        run(m,[(x,11.88,10.7),(x,11.88,8.62),(x,17.86,8.62)],.24,'brushed')
        joint(m,(x,13.28,8.62),(0,1,0),.24)
    for y in (-5,4.22,10.5):trestle(m,-14.45,y,10.39,1.17)
    m.box(-5,11.88,10.17,10.9,.2,.22,'ckFrame')
    for u in (-10.35,.25):
        m.box(u,11.88,8.24,.26,.26,1.98,'ckFrame')
        m.beam((u,11.88,8.37),(u,15.54,10.19),.13,.13,'ckFrame')
    # The soaker overhead tees back into the hot return after the heaters.
    run(m,[(-4.72,-21,8.91),(-4.72,-21,9.74),(-4.72,-18.44,9.74),(-4.72,-18.44,5.64),(-4.72,-16.66,5.64)],.197)
    compressor(m,1.19,-26.44)
    m.group('Recycle intercooler')
    for y in [-21.62,-18.77]:
        drum(m,1.36,y,1.98,1.11,6.84,'cutSilver')
        for u in (-1.89,4.61):joint(m,(u,y,1.98),(1,0,0),.923,16)
    run(m,[(5.02,-21.62,1.98),(6.38,-21.62,1.98),(6.38,-18.77,1.98),(5.02,-18.77,1.98)],.23)
    run(m,[(-2.51,-26.44,3.43),(-2.51,-26.44,6.44),(-2.51,-21.62,6.44),(-2.51,-21.62,1.98)],.258)
    run(m,[(-2.48,-18.77,1.98),(-2.48,-18.77,7.14),(-2.48,3.09,7.14),(1.26,3.09,7.14)],.24)
    for y in [-17.96,-6.37,1.69]:trestle(m,-2.48,y,6.89,1.07)
    m.group('Recycle gas')
    run(m,[(2.28,-4.4,6.25),(2.28,-6.4,6.25),(2.28,-6.4,10.16),(5.84,-6.4,10.16),(5.84,-26.44,10.16),(.59,-26.44,10.16),(.59,-26.44,3.06)],.207,'ckZinc')
    for y in (-14.31,-24.33):trestle(m,5.84,y,9.94,1.4)
    cooling(m,11.24,-22.28,2,2,6.38)
    m.group('Coolant header')
    run(m,[(9.32,-26.69,3.43),(13.16,-26.69,3.43)],.209,'china')
    run(m,[(9.32,-26.69,3.43),(7.09,-26.69,3.43),(7.09,-14.76,3.43),(7.09,-12.1,3.43)],.187,'steel')
    pump(m,12.6,-28.01,'enamel',1.04)
    run(m,[(11.258,-26.637,2.25),(11.258,-26.637,3.43)],.16)
    station(m,False,exposed=True)
    routes=[
        [(15.69,-2.114,3.55),(15.69,-26.69,3.55),(13.16,-26.69,3.43)],
        [(14.87,-1.057,3.55),(14.87,-15.97,3.55),(14.87,-15.97,8.18),(-5.6,-15.97,8.18),(-5.6,-16.66,8.18),(-5.6,-16.66,2.05)],
        [(14.2,0,3.55),(14.2,-5.95,3.55),(14.2,-5.95,7.42),(5.55,-5.95,7.42),(5.55,3.78,7.42),(4.16,3.78,7.42)],
        [(14.83,1.057,3.55),(14.83,17.53,3.55),(14.83,17.53,9.84),(12.77,17.53,9.84),(12.77,19.15,9.84)],
        [(15.32,2.114,3.55),(15.32,12,3.55),(15.32,12,5.7)]]
    for i,(route,k) in enumerate(zip(routes,['china','viridian','inox','enamel','steel'])):
        m.group('Service run %d'%i)
        y=(i-2)*1.057
        run(m,[(16.25,y,3.55)]+route,.167,k)
        tee(m,16.5,y,3.55,.205)
    m.group('Transfer manifold')
    for y in (-13.02,-7.65,5.1,11.4):trestle(m,15.26,y,3.38,1.58)
    for x in (4.38,10.92):trestle(m,x,-15.97,8,1.03)
    run(m,[(14.87,-4.3,3.55),(14.87,-4.3,6.39),(9.86,-4.3,6.39),(9.86,-1.02,6.39)],.154,'steel')
    m.group('Overhead pipe shoes')
    for x in (-2.48,5.84):
        z=6.9 if x<0 else 9.95
        m.box(x,-7.34,.11,.42,.46,.42,'concrete')
        m.box(x,-7.34,.52,.17,.18,z-.52,'ckFrame')
        m.box(x,-7.34,z-.15,.86,.27,.16,'gun')
    m.box(-2.48,-13.81,6.78,.76,.22,.14,'gun')
    m.box(-2.48,-13.81,1.61,.137,.143,5.2,'ckFrame')
    for x in (-.84,6.26):
        m.box(x,9.21,.11,.42,.44,.42,'concrete')
        m.box(x,9.21,.53,.18,.18,8.36,'ckFrame')
        m.box(x,9.21,8.89,.65,.36,.25,'gun')
    m.group('Transfer manifold')
    # Side drain to buried return and wall sleeves.
    run(m,[(-5.05,10.19,2.04),(-5.05,8.16,2.04),(-5.05,8.16,.16)],.219)
    for x,y in [(-5.05,8.16),(9.777,16.013),(10.5,15.583),(11.223,16.013)]:
        m.cyl(x,y,.11,.359,.22,'gun')

def build_equipment(m):
    fireboxes(m)
    drums(m)
    recovery(m)
    kiln(m)
    processing(m)


def animate(sc):
    """One seamless production clip. Godot samples this only while processing."""
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=TICKS+1
    for i in range(2):
        def get(name):return sc.objects['Coker '+name+' '+str(i)]
        head=get('head')
        z0=head.location.z
        for k in range(0,TICKS+1,4):
            phase=(k/TICKS+.75+i*.5)%1
            def ease(x):
                x=max(0,min(1,x))
                return x*x*(3-2*x)
            stroke=ease(phase/.215)-ease((phase-.285)/.215)
            z=32.57-stroke*3.83
            head.location.z=z
            head.keyframe_insert('location',index=2,frame=k+1)
            for name,anchor in [('cables',37.81),('stem',26.55),('hose',27.98)]:
                ob=get(name)
                ob.scale.z=(z-anchor)/(z0-anchor)
                ob.keyframe_insert('scale',index=2,frame=k+1)
    for i,(a,b,n) in enumerate(BELTS):
        ob=sc.objects['Belt flights %d'%i]
        pitch=(Vector(b)-Vector(a))/n
        # Repeat a single pitch under the fixed housings. There is one
        # extra flight at the tail and a full pitch hidden in both end caps.
        for k in range(TICKS+1):
            ob.location=Vector(a)+pitch*((k%24)/24)
            ob.keyframe_insert('location',frame=k+1)
    for ob in sc.objects:
        if ob.name.startswith('Air cooler rotor'):axis,turns=(0,0,1),14
        elif ob.name=='Compressor coupling':axis,turns=(1,0,0),18
        elif ob.name in ('Rotary kiln','Kiln pinion'):
            axis=Vector((1,0,-.042)).normalized()
            turns=3 if ob.name=='Rotary kiln' else -12
        else:continue
        ob.rotation_mode='AXIS_ANGLE'
        for k in (0,TICKS):
            ob.rotation_axis_angle=(tau*turns*k/TICKS,*axis)
            ob.keyframe_insert('rotation_axis_angle',frame=k+1)
    for ob in sc.objects:
        if not ob.animation_data:continue
        for bag in ob.animation_data.action.layers[0].strips[0].channelbags:
            for fc in bag.fcurves:
                for key in fc.keyframe_points:key.interpolation='CONSTANT' if ob.name.startswith('Belt flights') else 'LINEAR'
    sc.frame_set(1)
