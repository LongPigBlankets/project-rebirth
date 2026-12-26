"""Twin AC furnaces, their hot-metal route and furnace gas cleaning train."""
from equipment import *
from metals_launder import courses, support
from polymer_finish import union

X = 10.1
ROWS = (-3.4,12.6)
TROUGH = 15.54
HEADER = 6.94
HEIGHT = 26.3
FILTERS = (24.7,32.1,39.5)
palette.update(electrode='222528',anode='D5753E',smelt='998F87', hotface='60382A')
metals.update(('anode','smelt'))


def shell(m,y):
    m.group('EAF / cradle %g'%y)
    x=X
    m.cyl(x,y,.11,4.22,.34,'concrete',56)
    m.cyl(x,y,.45,3.56,.13,'iron',56)
    # Fore and aft trunnions on concrete and steel rockers, leaving the east lip clear.
    for s in SIDES:
        v=y+s*4.49
        plinth(m,x,v,6.4,1.85)
        m.box(x,v,.49,5.86,1.49,.51,'iron',.08)
        m.box(x,v,1,5.22,1.22,4.28,'gun',.13,.49)
        for j in SIDES:
            m.beam((x+j*2.43,v,1),(x+j*.88,v,5.51),.49,1.38,'steel')
            m.box(x+j*2.58,v,.99,.29,1.01,.18,'steel')
        for r,t,k in [(1.16,5.2,'graphite'),(.944,5.36,'galv'),(.73,5.47,'gun'),(.41,5.59,'stainless')]:
            m.rod((x,y+s*3.48,5.55),(x,y+s*t,5.55),r,k,40)
        for i in range(12):
            a=i*tau/12
            u,h=x+.843*cos(a),5.55+.843*sin(a)
            m.rod((u,y+s*5.34,h),(u,y+s*5.439,h),.068,'iron',6)
        # Hydraulic tilt ram with clevis at the underside of the drive ring.
        p=Vector((x-3.17,y+s*3.15,.66))
        q=Vector((x-2.25,y+s*2.68,6.92))
        m.box(p.x,p.y,.11,1.12,1.04,.77,'steel',.04)
        m.rod(p,q,.19,'stainless',20)
        m.rod(p,p.lerp(q,.62),.316,'ochre',20)
        m.rod(p.lerp(q,.61),p.lerp(q,.683),.356,'gun',20)
    m.group('EAF / water cooled shell %g'%y)
    for z,r,h,t,k in [(2.48,2.14,1,3.44,'iron'),(3.48,3.44,3.54,3.89,'smelt'),
                      (7.02,3.98,3.54,4,'shell'),(10.56,3.99,.43,3.93,'iron'),
                      (10.99,3.93,.65,3.34,'galv'),(11.64,3.34,.32,2,'stainless')]:
        m.cyl(x,y,z,r,h,k,72,t)
    for z,r in [(3.51,3.55),(6.77,3.99),(7.08,4.13),(9.63,4.08),(10.61,4.12),(11.03,4.05),(11.65,3.43)]:
        collar(m,x,y,z,r,'steel' if z>7 else 'gun',.174,24)
    for j in range(24):
        a=(j+.5)*tau/24
        def point(r,z):return (x+r*cos(a),y+r*sin(a),z)
        m.beam(point(4.023,7.19),point(4.023,10.67),.169,.165,'steel')
        m.beam(point(4.011,11.04),point(3.28,11.72),.114,.133,'steel')
        m.cyl(*point(3.995,10.72),.079,.149,'iron',6)
        if abs(sin(a))<.26 or abs(sin(a))>.93:continue
        m.beam(point(3.52,3.61),point(3.952,6.81),.189,.18,'iron')
        m.rot(*point(3.78,5.34),.22,.54,.48,'gun',(0,-.12,a))
        m.rod(point(3.78,5.34),point(4.05,5.34),.12,'brass',12)
    # Cooling water headers run around the shell and back to the service wall.
    for i in range(3):
        r=4.16
        z=7.43+i*.26
        m.ring(x,y,z,r,.093,'anode','Z',64)
        v=y-2.4-i*.49
        u=x-sqrt(r*r-(v-y)**2)
        m.roundpipe([(u,v,z),(5.14,v,z),(5.14,v,2.56),(4.33,v,2.56)],.104,'copper',.32)
        union(m,(5.14,v,4.46),(0,0,1),.104)
    for j in (2,5,9,14,17,21):
        a=tau*j/24
        u,v=cos(a),sin(a)
        m.roundpipe([(x+4.16*u,y+4.16*v,7.69),(x+4.36*u,y+4.36*v,7.69),
                     (x+4.36*u,y+4.36*v,10.02),(x+3.96*u,y+3.96*v,10.02)],.089,'gun',.25)
    m.cyl(x,y,11.97,2.14,.118,'iron',48)
    # A 9.28 m upper shell. Enlarge the saddles and jacket together about the pivot.
    for label in ['cradle','water cooled shell']:
        part=m.parts['EAF / '+label+' %g'%y]
        part.vertices=[(x+(u-x)*1.16,y+(v-y)*1.16,h) for u,v,h in part.vertices]


def electrodes(m,y):
    # Independent hydraulic columns feed three phase arms. The centre arm is
    # longer to give the triangular arrangement at the roof penetrations.
    for j,(dx,dy) in enumerate([(-.38,-1.65),(.44,0),(-.38,1.65)]):
        u,v=X+dx,y+dy
        z=18.23+(j==1)*.69
        m.group('EAF / regulator %g %d'%(y,j))
        a=4.54
        m.box(a,v,.11,1.52,1.12,.81,'concrete',.055)
        m.box(a,v,.92,1.19,1,14.91,'iron',.07)
        m.box(a,v,15.65,1.28,1.084,.54,'steel',.041)
        m.cyl(a,v,16,.387,z-15.37,'stainless',28)
        m.cyl(a,v,z+.56,.452,.19,'gun',28)
        for s in SIDES:
            m.box(a+.57,v+.395*s,1.12,.126,.117,14.72,'steel')
        for h in [3.72,9.21,13.05,15.08]:
            m.box(a,v,h,1.34,1.093,.163,'galv')
        m.box(a+.21,v,z-.38,1.72,.964,.986,'gun',.072)
        m.box((u+a)/2,v,z-.36,u-a,.74,.76,'anode',.089)
        for s in SIDES:
            m.box((u+a)/2,v+s*.36,z-.17,u-a,.058,.35,'copper')
        for b in (a+.87,u-.79):
            m.box(b,v,z-.43,.183,.863,.89,'hotface')
            m.box(b,v,z+.464,.212,.765,.059,'bright')
        # A slack high-current lead from each arm to its own wall bushing.
        for i in (-1,1):
            b=v+.197*i
            m.roundpipe([(a+1.53,b,z+.21),(a+1.53,b,z+3.47),(a-.49,b,z+3.47),
                         (a-.49,b,z+1.27)],.131,'rubber',1.1)
            m.cyl(a+1.53,b,z+.27,.176,.366,'anode',16)
            m.rod((3.3,b,z+1.27),(4.21,b,z+1.27),.17,'iron',16)
            for t in range(4):
                m.rod((3.54+.114*t,b,z+1.27),(3.61+.114*t,b,z+1.27),.197,'ceramicwhite',16)
        m.group('EAF / graphite %g %d'%(y,j))
        m.cyl(u,v,11.94,.438,z-11.02,'electrode',40)
        for h in (12.11,12.38,12.65):
            m.cyl(u,v,h,.745-(h-12.11)*.346,.236,'smelt' if h==12.38 else 'silver',36)
        for h in (z-.39,z+.22):
            m.cyl(u,v,h,.626,.197,'anode',36)
        m.cyl(u,v,z-.2,.589,.425,'copper',36)
        m.box(u+.545,v,z-.26,.239,.658,.548,'anode',.034)
        for s in SIDES:
            m.rod((u+.645,v+s*.201,z),(u+.773,v+s*.201,z),.086,'iron',6)
    m.group('EAF / lift service %g'%y)
    for s in SIDES:
        v=y+s*2.46
        m.box(4.43,v,10.72,1.29,.84,.61,'iron')
        m.box(4.43,v,16.52,1.29,.84,.46,'gun')
        m.cyl(4.84,v,11.25,.286,3.23,'gantry',24)
        m.cyl(4.84,v,14.47,.149,2.12,'stainless',20)
        for z in (11.42,14.35,16.53):
            m.cyl(4.84,v,z,.322,.13,'steel',24)
        m.box(3.92,v,1,.4,.38,16,'graphite')
    deck(m,3.54,6.07,y-5.34,y-3.75,9.76,'r')
    rail(m,(4.53,y-5.34,9.76),(6.07,y-5.34,9.76))
    rail(m,(3.54,y-3.75,9.76),(6.07,y-3.75,9.76))
    cage(m,4.02,y-5.47,.11,9.76)
    for v in (y-5.19,y-3.89):
        m.beam((3.42,v,7.17),(5.94,v,9.68),.174,.174,'gun')
    m.group('EAF / fume elbow %g'%y)
    v=y+3.55
    m.cyl(X,v,11.34,1.012,.728,'gun',36)
    w=y+5.47
    m.roundpipe([(X,v,11.83),(X,v,14.29),(HEADER,w,14.29),(HEADER,w,HEIGHT)],.82,'stainless',1.55)
    for z in (12.21,16.6,20,23.28,24.1):
        collar(m,X if z<13 else HEADER,v if z<13 else w,z,.919,'steel',.192,14)
    m.rod((8.428,v+1.016,14.29),(8.61,v+.905,14.29),.94,'gun',32)
    for z in (17.1,23):
        m.box(5.17,w,z,3.54,.31,.32,'graphite')
        m.ring(HEADER,w,z+.16,.871,.061,'gun')


def tapping(m):
    # An unbroken gravity run. End tangent, width and height match the G1 outlet.
    path=[(TROUGH,14),(TROUGH,-29.18),(16.36,-30),(20,-30)]
    levels=[m.ends['east_south'][2]]
    for p,q in reversed(list(zip(path,path[1:]))):
        levels.insert(0,levels[0]+.039*math.dist(p,q))
    m.group('Molten channel / run')
    courses(m,path,levels,outlet='Molten channel / station')
    for j in (0,2):
        m.group('Molten channel / '+('station' if j==2 else 'run'))
        x,y=path[j]
        a,b=path[j+1]
        n=ceil(math.dist((x,y),(a,b))/2.36)
        for i in range(n):
            t=(i+.5)/n
            support(m,x+(a-x)*t,y+(b-y)*t,levels[j]*(1-t)+levels[j+1]*t,int(j==2),-int(j==0))
    m.group('Molten channel / head')
    m.box(TROUGH,14.07,levels[0]-.44,1.09,.14,.59,'brick')
    for y in ROWS:
        z=levels[0]-(14-y)*.039
        m.group('EAF / tap %g'%y)
        m.box(14.36,y,z+.18,.897,1.76,1.49,'hotface',.127)
        m.box(14.77,y,z+.28,.19,1.59,1.29,'iron',.075)
        m.box(14.89,y,z+.47,.102,1.09,.85,'ember',.042)
        courses(m,[(14.81,y),(TROUGH,y)],[z+.83,z+.63],.337)
        m.box(TROUGH,y,z-.036,.146,.581,.69,'molten')
        for s in SIDES:
            m.rod((14.82,y+s*.689,z+1.23),(14.98,y+s*.689,z+1.23),.087,'steel',6)


def melt_shop(m):
    palette['ceramicwhite']='E6DACA'
    for y in ROWS:
        shell(m,y)
        electrodes(m,y)
    tapping(m)


def filtration(m):
    m.group('Fume trunk')
    m.roundpipe([(HEADER,-1.9,HEIGHT),(HEADER,19.47,HEIGHT),(10.06,21.33,HEIGHT),
                 (10.06,42.18,HEIGHT)],1.18,'stainless',1.6)
    for j in range(5):
        v=-1.65+4.19*j
        m.rod((HEADER,v-.095,HEIGHT),(HEADER,v+.095,HEIGHT),1.273,'steel',40)
        if j%2:continue
        m.box(5.77,v,HEIGHT-1.45,5.02,.41,.32,'graphite')
        m.beam((3.4,v,HEIGHT-3.2),(7.97,v,HEIGHT-1.42),.22,.24,'gun')
        m.ring(HEADER,v,HEIGHT,1.211,.085,'gun','Y',40)
    for y in FILTERS:
        m.group('Baghouse %g'%y)
        if y==FILTERS[0]:
            # The ingot transfer runs underneath this face. Raise the X-braces
            # onto a lintel so the slab and both chain runs have headroom.
            frame(m,8.93,14.3,y-3.02,y+3.02,[5.8,12.25],ends=(1,))
            m.box(8.93,y,2.62,.26,6.21,.29,'graphite')
            for a,b in [(2.91,5.71),(5.81,12.21)]:
                for s in SIDES:
                    u=8.93+s*.061
                    m.beam((u,y+s*3.02,a),(u,y-s*3.02,b),.11,.102,'gun')
        else:
            frame(m,8.93,14.3,y-3.02,y+3.02,[5.8,12.25])
        for s in SIDES:
            v=y+s*(.56 if y==FILTERS[0] and s<0 else 1.64)
            m.box(11.54,v,5.88,1.12,.81,6.55,'steel',.091,3.82)
            m.box(11.54,v,5.37,1.48,1.21,.66,'gun',.062)
            m.cyl(11.54,v,.13,.409,5.26,'steel')
            m.rod((11.54,v,5.68),(12.87,v,5.68),.263,'china',20)
            for z in (1.3,4.77):collar(m,11.54,v,z,.482,'iron',.126,8)
        m.box(11.57,y,12.34,6.24,6.56,10.41,'shell',.063)
        for z in (12.22,22.56):m.box(11.57,y,z,6.69,6.88,.32,'gun')
        for s in SIDES:
            for j in range(19):
                m.box(11.57+s*3.143,y-3.17+j*.351,12.4,.147,.107,10.31,'galv')
                m.box(8.56+j*.334,y+s*3.3,12.4,.089,.14,10.31,'galv')
            m.box(11.8,y+s*1.54,22.88,3.92,2.07,.19,'galv',.097)
            for k in range(4):m.box(10.44+k*.91,y+s*1.54,23.07,.093,2.01,.074,'gun')
        m.roundpipe([(10.06,y,HEIGHT),(12.65,y,HEIGHT),(12.65,y,22.62)],.794,'inox',1.34)
        for d in (-2.33,2.33):
            m.rod((10.06,y+d-.081,HEIGHT),(10.06,y+d+.081,HEIGHT),1.267,'steel',36)
            m.box(10.06,y+d,22.87,.38,.38,2.31,'graphite')
            m.box(10.06,y+d,24.93,1.9,.49,.26,'gun')
        collar(m,12.65,y,23.53,.904,'gun',.179)
        # Stack runs behind the filter. Separate clean gas outlet at the lower plenum.
        u,v=6.92,y+1.49
        m.cyl(u,v,.11,1.56,.71,'concrete',40)
        m.cyl(u,v,.82,1.33,10.98,'gun',48,1.22)
        m.cyl(u,v,11.8,1.21,12.65,'inox',48)
        m.rod((u,v,16.52),(9,v,16.52),.91,'galv',32)
        for z in (1,6.4,11.9,18.23,23.6):collar(m,u,v,z,1.358,'steel',.185)
        m.group('Clean stack %g'%y)
        m.cyl(u,v,24.45,1.21,14.34,'stainless',48)
        for z in (24.5,28.4,32.31,35.7,38.7):
            collar(m,u,v,z,1.275,'galv',.166,14)
        m.cyl(u,v,38.79,1.144,.018,'electrode',48)
        m.ring(u,v,38.84,1.18,.091,'galv',n=48)
        ring_walk(m,u,v,30.87,1.21,1.84,0)
        cage(m,u,v+1.39,23.19,31.01,1)
        deck(m,5.36,8.7,v+1.23,v+2.34,23.19,'bl')
        for z in (25.32,28.62,30.82):m.box(u,v+1.317,z,.86,.321,.115,'steel')
        for d in (-1,1):
            m.beam((u,v+1.16,21.08),(u+1.5*d,v+2.07,23.1),.17,.17,'gun')
    m.group('Baghouse / service access')
    deck(m,14.94,16.18,21.3,43.53,22.94,'fr')
    rail(m,(14.94,43.53,22.94),(15.12,43.53,22.94))
    cage(m,15.61,43.67,.11,22.94,1)
    for i in range(7):
        y=21.4+i*3.67
        m.beam((14.45,y,20.84),(16.17,y,22.83),.181,.171,'gun')
        m.box(15.04,y,22.65,2.31,.202,.184,'steel')
    for x in (-12.04,12.05):
        bin_house(m,x)


def bin_house(m,x):
    y=52.99
    m.group('Charge silo %g'%x)
    frame(m,x-2.43,x+2.43,y-2.43,y+2.43,[4.1,8.43],back=False)
    m.cyl(x,y,.11,.94,.87,'concrete',28)
    m.cyl(x,y,.93,.51,2.75,'steel',24)
    m.cyl(x,y,3.68,.56,4.71,'galv',48,3.35)
    m.rod((x,y,2.43),(x+1.74,y,2.43),.47,'china',24)
    for z in (1.23,2.11,3.62):collar(m,x,y,z,.64,'iron',.133,8)
    for i in range(6):
        z=8.39+2.02*i
        m.cyl(x,y,z,3.35,2.02,m.vary('inox'),64)
        m.cyl(x,y,z,3.401,.093,'steel',64)
    collar(m,x,y,8.46,3.52,'gun',.238,24)
    m.cyl(x,y,20.51,3.35,.31,'silver',64,2.93)
    m.cyl(x,y,20.82,2.93,.14,'steel',64)
    m.cyl(x,y,20.96,.917,.37,'gun',32)
    # Fill line, service hatches, roof guard and access ladder.
    for i in range(32):
        a=tau*i/32
        b=tau*(i+1)/32
        if i in (7,8):continue
        for h in (.51,1.07):
            m.rod((x+3*cos(a),y+3*sin(a),20.98+h),(x+3*cos(b),y+3*sin(b),20.98+h),.047,'gantry',8)
        if i%2==0 or i in (7,9):
            m.cyl(x+3*cos(a),y+3*sin(a),20.72,.047,1.36,'gantry',8)
    for s in SIDES:
        collar(m,x+s*1.62,y+1,21.047,.53,'silver',.21,12)
        m.box(x+s*1.62,y+1,21.161,.52,.09,.096,'gun')
    deck(m,x-.66,x+.66,y+2.84,y+3.67,20.97,'lr')
    cage(m,x,y+3.76,.11,20.97,1)
    for i in range(7):
        m.box(x,y+3.48,1+i*3.11,.75,.58,.137,'steel')
    m.roundpipe([(x,y,21.22),(x,y,24.81),(x,48.12,24.81),(x,48.12,18.27)],.484,'stainless',1.27)
    collar(m,x,y,21.86,.642,'gun',.229)
    m.rod((x,49.68,24.81),(x,49.94,24.81),.581,'steel',32)
    for s in SIDES:
        a=x+s*.74
        m.box(a,48.12,.11,.58,.66,.44,'concrete')
        m.box(a,48.12,.55,.223,.25,21.63,'graphite')
        for j in range(6):
            z=.65+j*3.46
            m.beam((a,48.12,z),(x-s*.74,48.12,z+3.46),.105,.106,'galv')
    m.box(x,48.12,21.81,1.74,.42,.34,'gun')
    receiver=46.34 if x<0 else 42.41
    m.roundpipe([(x,48.12,18.27),(x,48.12,16.9),(x,receiver,16.9)],.484,'galv',.75)
    for z in (18.76,21.32,23.41):collar(m,x,48.12,z,.579,'gun',.174,8)
