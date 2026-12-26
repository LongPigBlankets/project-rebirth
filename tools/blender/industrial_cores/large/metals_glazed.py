"""North hall. A single level glazed deck with one 45-degree west bevel."""
from equipment import *
from metals_hall import section
from metals_wet import process_bay, utility_deck

LEFT, KNEE, RIGHT = -15.6, -10.2, 3.4
FRONT, END = -10.89, 46.71
EAVE, TOP = 28.6, 34
BAY = 6.4
SPLIT = FRONT + 5*BAY


def window(m,axis,side,lo,hi,base,top,nx,nz):
    """Curtain wall set into the opening, with no sheet behind the glass."""
    m.window_bays.append((axis,side,(lo+hi)/2,base,hi-lo,top-base,nx,nz))
    def piece(u,z,w,d,h,k,offset=0):
        if side in (-1,1): m.box(axis+side*offset,u,z,d,w,h,k)
        else: m.box(u,axis+(1 if side else -1)*offset,z,w,d,h,k)
    m.group('Window glass')
    piece((lo+hi)/2,base,hi-lo,.012,top-base,'clear',-.078)
    m.group('Hall / anodised frames')
    for i in range(nx+1):
        piece(lo+(hi-lo)*i/nx,base,.126,.225,top-base,'graphite')
    for j in range(nz+1):
        piece((lo+hi)/2,base+(top-base)*j/nz-.055,hi-lo,.21,.11,'graphite')
    for z in (base-.11,top):
        piece((lo+hi)/2,z,hi-lo+.115,.325,.07,'galv')


def roof(m):
    # Trusses and purlins are visible through real openings, including from the cab.
    for i in range(10):
        y=FRONT+BAY*i
        m.group('Roof / trusses')
        m.box(-6.1,y,27.93,19,.31,.42,'graphite')
        for j in range(8):
            x=KNEE+1.7*j
            m.beam((x,y,28.32),(x+.85,y,33.67),.16,.18,'gun')
            m.beam((x+1.7,y,28.32),(x+.85,y,33.67),.16,.18,'gun')
        m.beam((LEFT,y,28.2),(KNEE,y,28.32),.18,.21,'steel')
        m.beam((KNEE,y,28.32),(KNEE,y,33.66),.27,.28,'graphite')
        if i in (0,9):
            m.group('Window glass')
            section(m,0,y+(.066 if i==0 else -.066),.012,[(LEFT,EAVE),(KNEE,EAVE),(KNEE,TOP)],'clear')
            window(m,y,2 if i else 0,KNEE,RIGHT,EAVE,TOP,8,2)
            m.group('Hall / gable bars')
            m.box(KNEE-1.35,y,31.25,2.7,.178,.1,'graphite')
            for j in (1,2,3):
                m.box(LEFT+1.35*j,y,EAVE,.116,.18,j*1.35,'graphite')
        else:
            for x in (-7.9,-3,1.6):
                m.box(x,y,27.84,2.59,.46,.12,'gun')
                m.box(x,y,27.82,2.39,.38,.049,'lamp')
                m.lamp(x,y,27.61,172)
    for start,z,end,h,n,label in [(LEFT,EAVE,KNEE,TOP,4,'bevel'),(KNEE,TOP,RIGHT,TOP,8,'flat')]:
        a=atan2(h-z,end-start)
        run=hypot(h-z,end-start)
        def put(t,y,offset,width,depth,thick,mat):
            m.rot(start+t*cos(a)-offset*sin(a),y,z+t*sin(a)+offset*cos(a),
                  width,depth,thick,mat,(0,-a,0))
        m.group('Roof / '+label+' steel')
        for j in range(n+1):
            put(run*j/n,(FRONT+SPLIT)/2,-.128,.145,SPLIT-FRONT+.24,.36,'graphite')
            put(run*j/n,(FRONT+SPLIT)/2,.07,.069,SPLIT-FRONT+.28,.042,'steel')
        for i in range(21):
            y=FRONT+1.6*i
            main=i%4==0
            put(run/2,y,-.185 if main else -.04,run,.29 if main else .092,.5 if main else .15,'graphite')
            if main: put(run/2,y,.083,run,.17,.04,'galv')
        m.group('WindowPane / '+label)
        for j in range(n):
            for i in range(20):
                tint=m.rand.choice(('clear:1.01','clear:1.01','clear:1.02','clear:1.03'))
                put(run*(j+.5)/n,FRONT+1.6*(i+.5),-.047,run/n-.08,1.56,.016,tint)
        m.group('Utility roof / '+label)
        put(run/2,(SPLIT+END)/2,-.11,run,END-SPLIT,.32,'zincpanel')
        for i in range(4):
            for j in range(n*3):
                put(run*(j+.5)/(n*3),SPLIT+3.2+BAY*i,.062,run/(n*3)-.01,6.38,.031,
                    m.vary('zincpanel') if label=='bevel' else 'zincpanel')
                put(run*j/(n*3),SPLIT+3.2+BAY*i,.101,.053,6.4,.083,'galv')
        for i in range(5):
            put(run/2,SPLIT+BAY*i,.12,run,.15,.106,'steel')
    utility_deck(m,SPLIT,END)
    # Open perimeter gutters with two trapped outlets per side.
    for x,z,s in [(LEFT,EAVE,-1),(RIGHT,TOP,1)]:
        m.group('Roof / rainwater')
        u=x+s*.28
        m.box(u,17.91,z-.265,.4,57.88,.06,'steel')
        for offset in (-.174,.174):m.box(u+offset,17.91,z-.26,.05,57.88,.31,'galv')
        for y in (FRONT+.31,END-.31):
            m.cyl(u,y,z-.7,.119,.46,'steel',16,.19)
            m.cyl(u,y,.16,.116,z-.79,'galv',16)
            for i in range(1,10):
                m.box(x+s*.17,y,z*i/10,.36,.091,.103,'graphite')
                m.cyl(u,y,z*i/10,.141,.137,'gun',16)
            m.box(u,y,.11,.48,.54,.11,'iron')


def control(m):
    # The bridge travel envelope ends below this projecting cabin.
    m.group('Control / brackets')
    for x in (-10.25,-4,1):
        m.beam((x,FRONT,12.9),(x,FRONT-4.5,17.45),.4,.37,'graphite')
        m.box(x,FRONT-2.31,17.04,.43,4.8,.49,'gun')
        m.box(x,FRONT-.09,12.51,.62,.32,5.03,'graphite')
        for z in (12.79,13.6,16.5):m.rod((x,FRONT-.3,z),(x,FRONT-.18,z),.095,'galv',8)
    for z,t,w,d,k in [(17.49,.32,13.3,5.1,'steel'),(17.81,.14,13,4.94,'graphite'),
                      (21.71,.27,13.4,5.23,'graphite'),(21.98,.12,13.52,5.28,'silver')]:
        m.box(-4,FRONT-2.4,z,w,d,t,k,.069)
    for side,x,lo,hi,n in [(0,FRONT-4.72,-10.25,2.25,8),(-1,-10.25,FRONT-4.72,FRONT,3),(1,2.25,FRONT-4.72,FRONT,3)]:
        window(m,x,side,lo,hi,18.82,21.68,n,1)
        m.group('Control / waist panels')
        if side:m.box(x,(lo+hi)/2,17.95,.19,hi-lo,.87,'shell')
        else:m.box((lo+hi)/2,x,17.95,hi-lo,.22,.87,'shell')
    m.group('Control / readouts')
    for j in range(6):
        u=-9+2*j
        v=FRONT-3.55
        m.box(u,v,17.95,1.8,.73,.91,'gun',.06)
        m.box(u,v,18.86,1.89,.98,.108,'silver')
        m.box(u,v,18.96,.15,.18,.64,'iron')
        m.box(u,v,19.22,1.43,.16,.84,'graphite',.03)
        m.box(u,v-.09,19.29,1.29,.03,.68,'china')
        for i in range(4):
            m.box(u-.51+.21*i,v-.11,19.36,.125,.025,.15+.074*((i+j)%4),'cool' if i%3 else 'teal')
        m.cyl(u,v+1.07,17.95,.128,.54,'iron')
        m.box(u,v+1.07,18.49,.68,.64,.14,'graphite',.084)
        m.box(u,v+1.34,18.58,.64,.121,.806,'graphite',.05)
        m.box(u,v+.8,21.64,1.36,.3,.078,'lamp')
        m.lamp(u,v+.6,21.38,72)
    rail(m,(-10.47,FRONT-4.75,22.1),(2.47,FRONT-4.75,22.1))
    for x in (-10.47,2.47): rail(m,(x,FRONT-4.75,22.1),(x,FRONT,22.1))
    for x in (-8.4,-6.5):
        m.box(x,FRONT-1.56,22.1,1.61,1.9,.68,'galv',.1)
        for j in range(11):m.box(x,FRONT-2.34+j*.154,22.78,1.44,.085,.047,'gun')


def hall_g2(m):
    for s,x,h in [(-1,LEFT,EAVE),(1,RIGHT,TOP)]:
        for i in range(9):
            v=FRONT+BAY*i
            m.group('Hall / side sheets')
            opening=s>0 and i==5
            if opening:
                m.group('Caster blank / east')
                m.box(x,22.62,.11,.38,2.44,3.09,'lagging')
                m.group('Hall / side sheets')
                for a,c in [(v,21.4),(23.84,v+6.4)]:
                    m.box(x,(a+c)/2,.11,.38,c-a,3.09,'concrete')
            else:m.box(x,v+3.2,.11,.38,6.4,1.39,'concrete')
            bottom=3.2 if opening else 18.6 if s<0 and i>=5 else 1.5
            m.box(x,v+3.2,bottom,.24,6.4,h-4.6-bottom,m.vary('lagging'))
            for j in range(16):
                m.box(x+s*.136,v+.2+.4*j,bottom,.111,.064,h-4.6-bottom,'shell')
            for z in (3.2 if opening else 1.42,h-4.82,h-.25): m.box(x,v+3.2,z,.43,6.4,.28,'graphite')
            window(m,x,s,v,v+BAY,h-4.56,h-.25,4,2)
        m.group('Hall / uprights')
        for i in range(10):
            foot=18.6 if s<0 and i in (6,8) else .11
            m.box(x,FRONT+BAY*i,foot,.53,.44,h-foot,'graphite')
            m.box(x+s*.26,FRONT+BAY*i,foot,.09,.53,h-foot,'gun')
    for y,side in [(FRONT,0),(END,2)]:
        m.group('Hall / end sheets')
        # The rear door is open down to the output conveyor, with clear jambs.
        base=6.4 if side else .11
        m.box(-1.6,y,base,10,.31,EAVE-base,'lagging')
        if side:
            for x,w in [(-4.2,4.8),(2.6,1.6)]:
                m.box(x,y,.11,w,.31,base-.11,'lagging')
        for i in range(25):
            x=-6.4+i*.4
            z=base if abs(x)<1.8 else .12
            m.box(x,y,z,.07,.425,EAVE-z,'shell')
        for z in (base,8.1,16.2,24.3,28.36):m.box(-1.6,y,z,10,.46,.24,'graphite')
        for x in (-6.6,RIGHT):m.box(x,y,.12,.44,.5,EAVE-.12,'graphite')
        m.box(-11.1,y,.11,9,.38,1.39,'concrete')
        window(m,y,side,LEFT,-10.25,1.5,EAVE,4,10)
        window(m,y,side,-10.25,-6.6,1.5,12.36,3,4)
        window(m,y,side,-10.25,-6.6,22.11,EAVE,3,3)
        m.group('Hall / cab backing')
        m.box(-8.425,y,12.36,3.65,.28,9.75,'shell')
        m.box(-10.25,y,.11,.47,.51,EAVE-.11,'graphite')
        if side:continue
        m.group('Hall / roll-up door')
        m.box(-.8,y,.12,6.71,.56,7.12,'iron')
        for i in range(35):m.box(-.8,y,.2+i*.19,6.14,.627,.161,'peacock')
        m.box(-.8,y,7.05,6.84,.86,.52,'steel')
    # Visible interior structure and servicing platforms behind the curtain wall.
    m.group('Hall / interior')
    for z in (8,16,23):
        if z<18.6:
            m.box(-6.1,(FRONT+.325+SPLIT)/2,z,18.4,SPLIT-FRONT-.325,.25,'gun')
            m.box(.1,(SPLIT+END-.325)/2,z,6,END-SPLIT-.325,.25,'gun')
        else:
            m.box(-6.1,17.91,z,18.4,56.95,.25,'gun')
        for i in range(5 if z<18.6 else 8):
            m.box(-8,FRONT+4+i*6.4,z+.25,1.13,2.75,1.83,'steel')
            m.lamp(-11,FRONT+4+i*6.4,z+3.04,148)
    for x in (-11.8,-5.4,.7):
        m.box(x,17.91,26.61,.42,57.35,.48,'gantry')
        for y in (-6,8,21,39):
            m.box(x,y,26.98,.078,.072,1.28,'iron')
    process_bay(m,SPLIT,END)
    roof(m)
    control(m)
