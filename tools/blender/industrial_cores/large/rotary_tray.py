"""TL5 Advanced Fractionating Tray. C, rotary stack. Units in metres."""
from oil_services import *
from reaction_line import flights

NAVY='trayNavy'
SHELL='traySilver'
CASE='trayIvory'
STEEL='trayFrame'
palette.update(trayNavy='1D3455',traySilver='B8B5AC',trayIvory='EFE3CC',trayFrame='313B43',
               trayBlue='355783',trayFin='222E3D',traySeal='232830',trayLag='ABAFAE',trayWarm='B68C58',trayDark='23313A',trayHeavy='703B32',trayMid='B46A36',trayLight='E2BD68')
metals.update((NAVY,SHELL,CASE,STEEL,'trayBlue','trayFin','trayLag','trayWarm','trayDark'))
CUTS=('trayHeavy','trayMid','trayLight')
CX=-1.
LEVELS=(6.,12.4,18.8)
PUMPS=(-5.,-1.,3.)
HEADERS=(1.16,2.62)
TOP=21.8

def hoop(m,x,y,z,r,t,k='steel',axis='Z',n=32):
    # Sweep a continuous strip. Individual capped rods at every bend cost
    # more than twice as many triangles and show joints across polished rims.
    rings=[]
    for i in range(n):
        a=i*tau/n
        row=[]
        for j in range(6):
            b=j*tau/6
            u,v=(r+t*cos(b))*cos(a),(r+t*cos(b))*sin(a)
            h=t*sin(b)
            if axis=='Z':row.append((x+u,y+v,z-h))
            elif axis=='Y':row.append((x+u,y+h,z+v))
            else:row.append((x-h,y+u,z+v))
        rings.append(row)
    start=len(m.m.vertices)
    for row in rings:m.m.vertices.extend(row)
    for i in range(n):
        a=start+i*6
        b=start+((i+1)%n)*6
        for j in range(6):
            l=(j+1)%6
            m.m.face((a+j,a+l,b+l,b+j),k)

def joint(m,p,axis,r,bolts=10):
    p=Vector(p)
    a=Vector(axis).normalized()
    u=a.orthogonal().normalized()
    v=a.cross(u)
    for d,k,w in ((0,'traySeal',1.36),(-.085,'brushed',1.42),(.085,'brushed',1.42)):
        m.rod(p+a*(d-.056),p+a*(d+.056),r*w,k,32)
    for j in range(bolts):
        t=tau*j/bolts
        o=p+(u*cos(t)+v*sin(t))*r*1.22
        m.rod(o-a*.19,o+a*.19,min(.059,.102*r),'steel',6)

def base(m,x,y,z,w=.43):
    m.box(x,y,.11,w*2.12,w*2.12,.42,'concrete',.04)
    m.box(x,y,.53,w*1.87,w*1.87,.115,'gun')
    m.box(x,y,.645,w,w,z-.645,STEEL)
    for s in SIDES:
        m.box(x,y+s*w*.5,.645,w*1.24,.061,z-.645,'steel')
        for t in SIDES:m.cyl(x+s*w*.74,y+t*w*.73,.64,w*.09,.108,'galv',6)

def boltcircle(m,x,y,r,z,n,rad=.064):
    for j in range(n):
        a=(j+.5)*tau/n
        u=x+r*cos(a); v=y+r*sin(a)
        m.cyl(u,v,z,rad*1.45,.036,'steel',12)
        m.cyl(u,v,z+.035,rad,.091,'silver',6)

def rotary(m):
    x=CX
    m.group('Tower / bearing column')
    m.cyl(x,0,.11,3.21,.67,'concrete',64)
    m.cyl(x,0,.78,1.6,TOP-.78,'steel',64)
    for z in (.92,3.45,9.2,15.6,21.3):
        collar(m,x,0,z,1.9,NAVY,.25,24)
    # Continuous annular sill picks up the feet between the eight main beams.
    m.group('Tower / octagonal frame')
    for j in range(64):
        a=tau*j/64;b=tau*(j+1)/64
        for r in (6.52,6.78):
            m.beam((x+r*cos(a),r*sin(a),2.77),(x+r*cos(b),r*sin(b),2.77),.16,.32,STEEL)
    for i,z in enumerate(LEVELS):
        m.group('Separator '+str(i))
        m.cyl(x,0,z-1.85,8.25,3.7,SHELL,128)
        for s in SIDES:
            m.cyl(x,0,z+1.85 if s==1 else z-2.42,8.25 if s==1 else 6.95,.57,
                  'brushed',128,6.95 if s==1 else 8.25)
            m.cyl(x,0,z+1.78*s-.089,8.37,.178,'brushed',128)
            m.cyl(x,0,z+1.64*s-.023,8.29,.046,'steel',128)
            m.cyl(x,0,z+.48*s-.059,8.39,.118,'brushed',128)
            m.cyl(x,0,z+.58*s-.018,8.35,.036,'steel',128)
            boltcircle(m,x,0,8.295,z+.48*s+.052,56,.086)
        m.cyl(x,0,z-.44,8.31,.88,NAVY,128)
        # Local instrumentation faces the apron below the overhead drive.
        for j in range(3):
            u=x-.44+j*.44
            m.box(u,-8.349,z-.17,.351,.106,.34,CUTS[i] if j==1 else 'brushed',.024)
        m.box(x-2.55,-8.04,z-.214,1.05,.178,.428,'trayDark',.039)
        for j in range(5):
            m.box(x-2.89+.171*j,-8.143,z-.113,.081,.03,.223,'brushed')
        # Lap seams and paired tension bands on the insulation jackets.
        for sign in SIDES:
            for h in (1.34,1.43):
                hoop(m,x,0,z+sign*h,8.265,.027,'steel','Z',128)
        for j in range(40):
            a=j*tau/40; c=cos(a); d=sin(a)
            for s in SIDES:
                m.rod((x+8.25*c,8.25*d,z+.66*s),(x+8.25*c,8.25*d,z+1.64*s),.026,'trayLag',6)
                if j%2==0:
                    m.rot(x+8.266*c,8.266*d,z+1.37*s,.06,.18,.221,'brushed',(0,0,a))
                m.beam((x+8.22*c,8.22*d,z+1.88*s),(x+6.96*c,6.96*d,z+2.42*s),.038,.034,'silver')
        for j in range(20):
            a=(j+.5)*tau/20
            u=x+6.65*cos(a);v=6.65*sin(a)
            m.cyl(u,v,z-3.16,.136,.79,'steel')
            m.cyl(u,v,z-2.66,.24,.25,'galv')
        for angle in (-1.058,1.16):
            u=cos(angle);v=sin(angle)
            m.rod((x+8.19*u,8.19*v,z),(x+8.73*u,8.73*v,z),.33,'steel',32)
            joint(m,(x+8.6*u,8.6*v,z),(u,v,0),.41,12)
            m.rod((x+8.69*u,8.69*v,z),(x+8.84*u,8.84*v,z),.366,'gun',32)
            m.rod((x+8.84*u,8.84*v,z),(x+8.88*u,8.88*v,z),.265,'steel',32)
    m.group('Tower / octagonal frame')
    legs=[(x+u,v) for u,v in [(5.45,7.96),(-5.45,7.96),(-8.64,4.53),(-8.64,-4.53),
                                  (-5.45,-7.96),(5.45,-7.96),(8.64,-4.53),(8.64,4.53)]]
    for u,v in legs:
        base(m,u,v,TOP,.575)
        for z in (2.94,9.34,15.74,TOP):
            m.box(u,v,z-.57,.87,.87,.58,STEEL,.049)
            for dx in (-.27,.27):m.rod((u+dx,v-.415,z-.24),(u+dx,v-.47,z-.24),.065,'silver',6)
    for z in (2.94,9.34,15.74,TOP):
        for (u,v),(a,b) in zip(legs,legs[1:]+legs[:1]):
            m.beam((u,v,z-.24),(a,b,z-.24),.44,.48,STEEL)
            m.beam((u,v,z-.018),(a,b,z-.018),.58,.065,'steel')
            for sign in (-1,1):
                p,q=((u,v),(a,b)) if sign==1 else ((a,b),(u,v))
                m.beam((*p,z-(.88 if z==2.94 else 1.5)),(p[0]*.83+q[0]*.17,p[1]*.83+q[1]*.17,z-.39),.17,.19,'gun')
            m.beam((u,v,z-.22),(x,0,z-.22),.34,.39,STEEL)
        # Open spokes on the bottom deck leave clearance for the three feeds.
        m.cyl(x,0,z-.27,3.78 if z==2.94 else 7.06,.26,'gun',96)
    # Radial tread plates over the upper bearing.
    m.cyl(x,0,TOP-.17,7.68,.18,'brushed',96)
    for j in range(48):
        a=j*tau/48;b=(j+1)*tau/48
        def pt(t,r):return (x+r*cos(t),r*sin(t),TOP)
        m.beam(pt(a,2.83),pt(a,7.65),.05,.064,'silver')
        if j not in (0,47):
            for dz in (.12,.57,1.13):
                m.rod((*pt(a,7.57)[:2],TOP+dz),(*pt(b,7.57)[:2],TOP+dz),.044,'yellow')
            if j%2:m.cyl(*pt(a,7.57),.049,1.15,'yellow',8)
    deck(m,6.5,8.44,-.74,.77,TOP,'fb')
    flights(m,9.62,-1.8,TOP,12,(4,8,12))
    for h in (1,2):
        z=.11+h*(TOP-.11)/3
        deck(m,7.26,8.44,-.74,.77,z,'fb')
        # The higher landing reaches the pressure gauge on the sloping head.
        if h==2:
            m.group('Tower / instrumentation')
            run(m,[(6.03,0,14.36),(6.61,0,14.36),(6.61,0,15.61),(7.32,0,15.61)],.072,'brushed')
            m.rod((7.25,0,15.61),(7.49,0,15.61),.291,STEEL,32)
            m.rod((7.49,0,15.61),(7.507,0,15.61),.255,CASE,32)
            m.rod((7.52,0,15.61),(7.52,-.1,15.75),.021,'graphite')
            m.group('Tower / octagonal frame')
            continue
        # Service cover at the first landing.
        m.group('Tower / inspections')
        m.rod((6.94,0,z+.42),(7.63,0,z+.42),.454,'trayDark',40)
        joint(m,(7.55,0,z+.42),(1,0,0),.377,16)
        m.rod((7.66,0,z+.42),(7.73,0,z+.42),.381,'brushed',40)
        m.rod((7.73,0,z+.42),(7.81,0,z+.42),.231,'trayDark',32)
        m.group('Tower / octagonal frame')
    # Keep the windings and drive housing still. The guard exposes the turning coupling.
    m.group('Tower / vertical drive')
    for z,r,h,k in ((0,3.08,.23,'brushed'),(.23,2.79,1.25,NAVY),(1.48,2.65,.19,'steel'),
                    (1.66,1.45,.92,'gun'),(2.56,2.41,.29,NAVY),(2.85,2.17,3.6,'trayFin'),
                    (6.45,2.38,.23,NAVY),(6.68,2.24,.53,'trayBlue'),(7.21,1.67,.27,'gun')):
        m.cyl(x,0,TOP+z,r,h,k,80)
    boltcircle(m,x,0,2.92,TOP+.23,24,.092)
    for j in range(56):
        a=tau*j/56;c=cos(a);d=sin(a)
        m.rot(x+2.29*c,2.29*d,TOP+4.65,.32,.099,3.57,NAVY,(0,0,a))
        if j%4==0:
            m.rot(x+2.7*c,2.7*d,TOP+.83,.48,.156,1.2,'trayBlue',(0,0,a))
            m.cyl(x+2.23*c,2.23*d,TOP+1.63,.084,.98,'steel')
    for j in range(1,9):hoop(m,x,0,TOP+7.49,.18*j,.031,'steel','Z',48)
    for s in SIDES:
        hoop(m,x+2.3*s,0,TOP+6.78,.21,.076,'steel','Y')
        m.box(x+2.42*s,0,TOP+2.87,.92,1.23,1.46,NAVY,.055)
    m.box(x+4.1,0,TOP,.85,1.57,1.94,'brushed',.07)
    for y in (-.31,.31):
        run(m,[(x+2.73,y,TOP+3.82),(x+4.1,y,TOP+3.82),(x+4.1,y,TOP+1.79)],.092,'galv')
    # Slatted guard clears the rotating coupling; feet fasten into upper deck.
    for z in (1.72,2.48):
        hoop(m,x,0,TOP+z,2.057,.045,'yellow','Z',72)
    for j in range(60):
        t=tau*j/60
        m.cyl(x+2.057*cos(t),2.057*sin(t),TOP+1.69,.026,.84,STEEL,6)
    m.group('Main spindle',(x,0,TOP+2.11))
    m.cyl(x,0,TOP+1.84,1.82,.54,'steel',64)
    for j in range(12):
        a=tau*j/12
        m.rot(x+1.81*cos(a),1.81*sin(a),TOP+2.11,.14,.25,.45,'ochre',(0,0,a))


def exchangers(m):
    # Three return circuits, one isolated side draw per drum.
    u=-15.25
    m.group('Reflux / exchanger rack')
    frame(m,-17.81,-12.65,-5.82,5.82,[4.11,10.51,16.91,21.85],ends=(0,),back=False)
    for i,z in enumerate(LEVELS):
        a=z-1.89
        deck(m,-18.22,-12.44,-6.32,6.32,a,'lb')
        rail(m,(-17.4,-6.32,a),(-12.44,-6.32,a))
        m.group('Condenser '+str(i))
        for v in (-3.55,3.55):
            m.box(u,v,a,3.33,.37,1.12,STEEL,.05)
            m.box(u,v,a,3.72,.58,.115,'galv')
        m.rod((u,-5,z),(u,5,z),1.39,'brushed',56)
        for k in range(30):
            t=k*tau/30
            m.rod((u+1.398*cos(t),-4.91,z+1.398*sin(t)),(u+1.398*cos(t),4.91,z+1.398*sin(t)),.043,SHELL,8)
        for y in (-4.84,-3.56,0,3.56,4.84):
            m.rod((u,y-.086,z),(u,y+.086,z),1.473,'steel',56)
        for s in SIDES:
            m.group('Condenser '+str(i))
            m.oval(u,5*s,z,1.36,.74,1.36,SHELL,32)
            joint(m,(u,4.97*s,z),(0,1,0),1.068,24)
            # Parallel scarfed bends outside the two near posts.
            m.group(('Side draw ' if s==-1 else 'Reflux ')+str(i))
            t=z+.59 if s==-1 else z-.44
            path=[(u,5.52*s,z),(u,7.99*s,z),(-11.64,7.99*s,z),
                  (-9.53,5.88*s,t),(-8.84,5.88*s,t),(-6.56,5.3*s,t)]
            run(m,path,.52 if s==-1 else .37,'brushed')
            joint(m,(u,6.14*s,z),(0,1,0),.52 if s==-1 else .37,12)
            joint(m,(-7.85,5.63*s,t),(1,-.25*s,0),.63 if s==-1 else .46,16)
        m.group('Reflux / exchanger rack')
    deck(m,-18.18,-12.42,-6.31,6.31,21.85,'lrb')
    rail(m,(-17.4,-6.31,21.85),(-12.42,-6.31,21.85))
    cage(m,-17.96,-6.43,.11,21.87,side=-1)
    for s in SIDES:
        for h in LEVELS:
            for y in (s*5.84,s*7.09):
                m.rod((u,y-.046,h),(u,y+.046,h),.553 if s<0 else .406,STEEL,32)
    # Separate supply and return. Only the air coolers and exchanger jackets
    # transfer heat across these circuits. No product joins a coolant header.
    for i,sign in enumerate((-1,1)):
        y=sign*2.63
        m.group('Jacket riser '+str(i))
        run(m,[(-16.7,y,HEADERS[i]),(-18.98,y,HEADERS[i]),(-18.98,y,23.64),
               (u,y,23.64),(u,y,22.61)],.205,'trayLag')
        m.box(u,y,21.85,2.54,2.28,.14,'steel')
        m.cyl(u,y,21.99,.81,.64,'brushed',40)
        collar(m,u,y,22.59,.92,NAVY,.15,16)
        for h in LEVELS:
            z=h+.69*sign
            run(m,[(-18.98,y,z),(-16.23,y,z)],.151,'inox')
            joint(m,(-17.2,y,z),(1,0,0),.16)
            joint(m,(-18.98,y,h+1.53),(0,0,1),.219)
            m.rod((-18.98,y,h+.98),(-18.98,y,h+1.29),.224,NAVY,24)
        m.group('Reflux / exchanger rack')
        for h in (4.11,10.51,16.91,21.85):
            m.box(-18.42,y,h-.32,1.56,.14,.141,STEEL)
            hoop(m,-18.98,y,h-.085,.225,.036,'steel')
    # Condensate pipes need intermediate support beyond the exchanger skid.
    for s in SIDES:
        for z in LEVELS:
            m.box(-13.52,s*7.18,z-.74,.199,1.99,.19,STEEL)
            m.beam((-13.52,s*6.16,z-1.97),(-13.52,s*7.94,z-.74),.14,.16,'gun')
            m.box(-13.52,s*7.99,z-.55,.31,1.08,.19 if s==1 else .058,'steel')

def coolers(m):
    m.group('Recovery / vee bank')
    y=22.28
    # Four independent V-bank cooler cassettes share two headers.
    for x in (-11.8,-5.9,0.,5.9,11.8):
        for v in (y-3.16,y+3.16):
            base(m,x,v,16.05,.305)
            m.beam((x,v,14.37),(x,v+(-1.53 if v>y else 1.53),15.7),.19,.19,'steel')
        m.box(x,y,15.69,.28,6.51,.36,STEEL)
    for v in (y-3.16,y+3.16):
        for x in (-11.8,5.9):
            for sign in SIDES:
                m.beam((x,v,1.03 if sign==1 else 9.67),(x+5.9,v,9.67 if sign==1 else 1.03),.155,.145,STEEL)
        for z in (9.55,15.59):m.box(0,v,z,23.9,.27,.46,STEEL)
    for i in range(4):
        x=(i-1.5)*5.9
        m.group('Recovery / vee bank')
        for s in SIDES:
            u=x+2.78*s
            m.rot(x+1.39*s,y,12.855,.26,5.77,6.423,'trayFin',(0,s*atan2(2.78,5.79),0))
            for j in range(35):
                v=y-2.74+.161*j
                m.beam((x+.16*s,v,9.96),(u+.142*s,v,15.75),.058,.047,STEEL)
            for v in (y-2.87,y+2.87):
                m.beam((x,v,9.96),(u,v,15.75),.21,.24,SHELL)
            m.rod((x,y-3.96*s,4.01),(x,y-3.96*s,10.23),.22,'steel',20)
            run(m,[(x,y-3.96*s,10.12),(x,y-3.96*s,10.5),(x,y-2.41*s,10.5)],.224)
        m.box(x,y,15.89,5.85,6.02,.38,'brushed',.062)
        m.cyl(x,y,16.27,2.44,.15,'graphite',64)
        for a in (16.33,16.87):hoop(m,x,y,a,2.419,.07,SHELL,'Z',64)
        for j in range(64):
            a=tau*j/64
            m.rot(x+2.426*cos(a),y+2.426*sin(a),16.61,.082,.203,.56,'brushed',(0,0,a))
        for j in range(1,12):hoop(m,x,y,16.92,j*.209,.022,'steel','Z',64)
        for j in range(12):
            t=tau*j/12
            m.rod((x,y,16.92),(x+2.4*cos(t),y+2.4*sin(t),16.92),.025,'gun')
        m.group('Air cooler rotor '+str(i),(x,y,16.62))
        m.cyl(x,y,16.481,.46,.369,'galv')
        for j in range(8):
            t=j*pi/4
            m.rot(x+1.31*cos(t),y+1.31*sin(t),16.62,1.88,.51,.062,'galv',(.304,0,t-.108))
    m.group('Recovery / rear gallery')
    deck(m,-12.45,12.47,25.4,26.76,16.08,'bl')
    cage(m,12.47,26.94,.11,16.1,side=1)
    for x in (-11.8,-5.9,0.,5.9,11.8):
        m.beam((x,25.44,14.84),(x,26.58,15.92),.17,.16,STEEL)
    # Inlet and outlet headers, each attached to all four cooler feet.
    for i in range(2):
        v=y+(-3.96 if i==1 else 3.96)
        m.group('Cooler header '+str(i))
        run(m,[(-16.7,16.48,HEADERS[i]),(-16.7,v,HEADERS[i]),(-16.7,v,4.04),
               (12.62,v,4.04),(12.62,v,HEADERS[i]),(12.62,16.48,HEADERS[i])],.359,'brushed')
        for x in (-15.44,-11.24,-5.28,.62,6.52,11.15):
            base(m,x,v,3.69,.194)
            m.box(x,v,3.56,.36,.86,.126,'steel')

def loop(m):
    # Exposed bends in satin steel; straight spools in blue enamel.
    for i,z in enumerate(HEADERS):
        r=.54 if i else .39
        m.group('Recycle header '+str(i))
        for x,s in ((-16.7,1),(12.62,-1)):
            m.roundpipe([(x,-15.51,z),(x,-18,z),(x+2.52*s,-18,z)],r,'brushed',1.85)
            m.rod((x,-15.54,z),(x,16.58,z),r,NAVY,48)
            for v in (-15.46,-9,-4.04,4.41,9,16.25):
                joint(m,(x,v,z),(0,1,0),r)
        m.rod((-14.21,-18,z),(10.12,-18,z),r,NAVY,48)
        for x in (-14.11,-8.08,-3.22,1.31,6.46,9.98):joint(m,(x,-18,z),(1,0,0),r)
    m.group('Recycle / pipe shoes')
    for u,v in [(x,y) for x in (-16.7,12.62) for y in (-15,-9.72,-3.41,3.8,9.51,15.6)]+[(x,-18) for x in (-13.41,-7,-.17,5.94,9.27)]:
        m.box(u,v,.11,.87,.87,.264,'concrete',.023)
        front=v==-18
        for s in SIDES:
            m.box(u if front else u+s*.658,v+s*.658 if front else v,.11,.104,.104,2.11,STEEL)
        for h in (.78,2.09):
            m.box(u,v,h-.156,.29 if front else 1.49,1.49 if front else .29,.18,'steel')

def pumps(m):
    z=1.64
    for i,x in enumerate(PUMPS):
        m.group('Feed pump '+str(i))
        plinth(m,x,-12,3.23,6.79)
        for y in (-9.98,-11.52,-13.53):
            m.box(x,y,.49,1.7,.4,.72,STEEL)
            for s in SIDES:
                m.box(x+.86*s,y,.49,.53,.44,.124,'brushed')
                m.cyl(x+.976*s,y,.61,.072,.129,'steel',6)
        m.rod((x,-12.09,z),(x,-9.95,z),.865,NAVY,48)
        for j in range(34):
            a=tau*j/34
            m.rot(x+.89*cos(a),-10.99,z+.89*sin(a),.174,1.69,.068,'trayBlue',(0,-a,0))
        for y in (-11.96,-10.03):
            m.rod((x,y-.115,z),(x,y+.115,z),.966,NAVY,40)
        m.box(x+.88,-10.98,z-.32,.46,.89,.69,NAVY,.035)
        m.rod((x,-12.92,z),(x,-12.06,z),.235,'steel',32)
        for sign in SIDES:
            m.box(x+sign*.87,-13.40,1.49,.135,.534,.32,STEEL,.04)
        m.rod((x,-14.23,z),(x,-12.89,z),.93,'brushed',40)
        joint(m,(x,-13.84,z),(0,1,0),.703,16)
        run(m,[(x,-16.01,z),(x,-14.1,z)],.31,'brushed')
        joint(m,(x,-14.54,z),(0,1,0),.4)
        run(m,[(x,-13.4,2.35),(x,-13.4,3.74),(x,-9.7,3.74),(x,-8.65,1.49),
               (x,-4.16,1.49),(x,-4.16,3.89)],.293,'brushed')
        joint(m,(x,-13.4,2.9),(0,0,1),.309)
        joint(m,(x,-4.16,3.25),(0,0,1),.351)
        tee(m,x,-11.82,3.74,.332)
        m.cyl(x,-10.97,3.96,.061,.59,'steel')
        m.rod((x,-11.06,4.62),(x,-10.89,4.62),.254,'trayDark',32)
        m.rod((x,-11.073,4.62),(x,-11.061,4.62),.219,CASE,32)
        m.rod((x,-11.082,4.62),(x+.102,-11.082,4.74),.021,STEEL)
        for j in range(9):
            a=pi*(j-1)/6
            m.rod((x+.173*cos(a),-11.085,4.62+.173*sin(a)),
                  (x+.207*cos(a),-11.085,4.62+.207*sin(a)),.009,'gun',6)
        for yy in (-12.82,-12.1):
            hoop(m,x,yy,z,.599,.041,'yellow','Y',32)
        for j in range(16):
            a=tau*j/16
            m.rod((x+.599*cos(a),-12.82,z+.599*sin(a)),(x+.599*cos(a),-12.1,z+.599*sin(a)),.026,STEEL,6)
        m.group('Feed spindle '+str(i),(x,-12.46,z))
        m.rod((x,-12.75,z),(x,-12.17,z),.46,NAVY,40)
        for j in range(10):
            a=tau*j/10
            m.rot(x+.46*cos(a),-12.46,z+.46*sin(a),.097,.44,.09,'ochre',(0,-a,0))
    m.group('Feed / regulating platform')
    for x in (6.17,10.99):
        for y in (-13.99,-11.21):base(m,x,y,2.24,.21)
    deck(m,5.99,11.16,-14.17,-11.04,2.31,'r')
    rail(m,(5.99,-12.78,2.31),(5.99,-11.04,2.31))
    rail(m,(5.99,-14.17,2.31),(11.14,-14.17,2.31))
    # Approach the deck from the rear, away from the feed and cooling mains.
    rail(m,(5.99,-14.17,2.31),(5.99,-11.04,2.31))
    rail(m,(7.43,-11.04,2.31),(11.14,-11.04,2.31))
    rail(m,(5.99,-14.17,2.31),(11.14,-14.17,2.31))
    for x in (6.13,7.3):
        rail(m,(x,-8.04,.11),(x,-11.04,2.31))
        m.beam((x,-8.04,.11),(x,-11.04,2.23),.108,.14,'steel')
    for j in range(12):
        m.box(6.715,-8.165-j*.25,.21+j*2.2/12,1.18,.265,.085,'galv')
    for i,x in enumerate((7.93,9.18,10.43)):
        # The three takeoffs stay separate through the valve station,
        # the labelled receiver and the final service pipe.
        m.group('Product draw '+str(i))
        target=RECEIVERS[2-i]
        z=LEVELS[i]-.78
        v=-20.45-i*.86
        run(m,[(3,-6.95,z),(x,-6.95,z),(x,-10.45,z),(x,-10.45,3.85),
               (x,-14.89,3.85),(x,-14.89,5.6),(x,v,5.6),(target+.74,v,5.6),
               (target+.74,-24.19,5.6),(target+.74,-24.19,2.77)],.178,'brushed')
        joint(m,(5.03,-6.95,z),(1,0,0),.235)
        for h in (4.4,z-.52):
            m.cyl(x,-10.45,h,.198,.26,CUTS[i],24)
        m.rod((target+1.84,v,5.6),(target+2.58,v,5.6),.195,CUTS[i],24)
        m.rod((5.61,-6.95,z),(6.39,-6.95,z),.197,CUTS[i],24)
        joint(m,(target+.74,-24.19,3.81),(0,0,1),.21)
        for h in range(5,int(z),4):
            joint(m,(x,-10.45,h),(0,0,1),.194)
        joint(m,(x,-14.46,3.85),(0,1,0),.226)
        joint(m,(x,-11.8,3.85),(0,1,0),.226)
        m.cyl(x,-13.21,2.31,.107,1.46,STEEL)
        m.oval(x,-13.21,3.85,.368,.47,.368,'steel',24)
        m.cyl(x,-13.21,4.13,.142,.53,'brass')
        m.cyl(x,-13.21,4.53,.414,.436,NAVY,40)
        collar(m,x,-13.21,4.92,.446,'trayBlue',.086,10)

RECEIVERS=(2.,-5.,-12.)
def receivers(m):
    for i,x in enumerate(RECEIVERS):
        y=-24.55
        z=2.03
        m.group('Receiver '+str(i))
        plinth(m,x,y,3.7,6.84)
        for s in SIDES:
            v=y+s*1.64
            m.box(x,v,.486,2.1,.35,.842,'steel',.052)
            m.box(x,v,.49,2.64,.52,.194,'galv')
            m.rod((x,v-.09,z),(x,v+.09,z),1.321,'brushed',48)
            m.oval(x,y+s*2.5,z,1.27,.61,1.27,CASE,32)
            m.rod((x,y+s*2.5-.06,z),(x,y+s*2.5+.06,z),1.294,'lagging',48)
        m.rod((x,y-2.5,z),(x,y+2.5,z),1.27,CASE,56)
        joint(m,(x,y-3.14,z),(0,1,0),.333)
        m.rod((x,y-3.32,z),(x,y-2.89,z),.351,CASE,32)
        for j in range(8):
            t=tau*j/8
            u=x+.28*cos(t); h=z+.28*sin(t)
            m.rod((u,y-3.37,h),(u,y-3.3,h),.038,'steel',6)
        m.rod((x,y-1.32,z),(x,y-.81,z),1.288,CUTS[2-i],56)
        for v in (y-2.17,y+2.17):
            m.rod((x,v-.026,z),(x,v+.026,z),1.289,'lagging',48)
        m.cyl(x,y-.74,3.15,.43,.52,CASE,36)
        collar(m,x,y-.74,3.66,.56,CASE,.134,16)
        # Parallel, isolated accumulator outlets and a local level gauge.
        m.rod((x+1.65,y-.46,1.46),(x+1.65,y-.46,2.61),.116,'trayDark',20)
        for h in (1.46,2.61):
            m.rod((x+1.01,y-.46,h),(x+1.65,y-.46,h),.089,'steel')
            collar(m,x+1.65,y-.46,h-.038,.164,'brushed',.086,6)
        for h in range(7):
            m.box(x+1.65,y-.578,1.6+h*.14,.116,.036,.045,'yellow')
        run(m,[(x-1.09,y,1.52),(x-1.78,y,1.52),(x-1.78,y,2.67),(x-1,y,2.67)],.088)
        tee(m,x-1.55,y,2.67,.127)
        for s in SIDES:
            m.box(x+2.32*s,y,.114,.076,7.38,.019,'yellow')
    m.group('Apron / drain channels')
    for x,v,d in [(-15.48,-24.55,8),(-8.5,-24.55,8),(-1.5,-24.55,8),(5.48,-24.55,8),
                  (16.31,-24.55,8),(-7.02,-12,5.97),(4.99,-12,5.97)]:
        m.box(x,v,.113,.54,d,.022,'traySeal')
        for j in range(int(d/.105)):m.box(x,v-d*.5+.053+j*.105,.134,.54,.043,.017,'steel')
        for s in SIDES:m.box(x+s*.273,v,.127,.031,d,.023,'galv')
    m.group('Drives / interlocked cabinets')
    plinth(m,10.78,-24.96,8.34,2.81)
    for i in range(6):
        x=7.48+1.32*i
        m.box(x,-24.96,.49,1.297,1.82,3.38,'brushed',.034)
        m.box(x,-24.96,3.87,1.315,1.94,.109,'steel')
        m.box(x,-25.88,.63,1.218,.05,3.11,'jacket')
        m.box(x+.41,-25.97,2.01,.053,.116,.29,STEEL)
        for j in range(8):m.box(x,-25.93,.89+j*.061,.74,.05,.026,'steel')
        run(m,[(x,-24.18,1.13),(x,-23.39,1.13),(x,-23.39,.087)],.082,'steel')


def station_runs(m):
    palette.update(peacock='305382',duck='436999')
    station(m,False,True)
    for i,x in enumerate(RECEIVERS):
        u=15.24-i*.69
        y=-21.12+i*.8
        v=(i-2)*1.057
        m.group('Service run '+str(i))
        # Low outlet from each receiver to the return line. The core supplies
        # downstream suction. Keep a separate isolation valve at each vessel.
        run(m,[(16.29,v,3.55),(u,v,3.55),(u,y,3.55),(x-1.59,y,3.55),
               (x-1.59,-22.79,3.55),(x-1.59,-22.79,1.38),(x-.94,-22.79,1.38)],.165)
        joint(m,(x-1.59,-22.79,1.99),(0,0,1),.17)
        m.cyl(x-1.59,-22.79,2.21,.184,.318,CUTS[2-i],20)
        m.rod((u,-6.74,3.55),(u,-6.04,3.55),.188,CUTS[2-i],24)
        m.rod((15.56,v,3.55),(15.97,v,3.55),.19,CUTS[2-i],24)
        m.oval(x-1.59,-22.79,2.83,.24,.25,.31,'steel',20)
        m.rod((x-1.59,-22.79,2.83),(x-2.03,-22.79,2.83),.056,'brass')
        hoop(m,x-2.03,-22.79,2.83,.224,.036,'railred','X',24)
    m.group('Service run 3')
    run(m,[(16.29,1.057,3.55),(13.84,1.057,3.55),(13.84,1.057,4.62),
           (13.84,-16.01,4.62),(5.61,-16.01,4.62),(5.61,-16.01,1.64)],.165)
    m.group('Feed manifold')
    m.rod((-5.55,-16.01,1.64),(5.89,-16.01,1.64),.416,'trayLag',40)
    for x in (-5.39,-3.15,.68,5.73):joint(m,(x,-16.01,1.64),(1,0,0),.424)
    for x in (-4.23,.13,4.43):
        base(m,x,-16.01,1.23,.22)
        m.box(x,-16.01,1.13,.51,1.11,.121,'steel')
    m.group('Service run 4')
    run(m,[(16.29,2.114,3.55),(14.94,2.114,3.55),(14.94,12.79,3.55),
           (7.32,12.79,3.55),(7.32,12.79,1.64),(4.19,12.79,1.64)],.165)
    m.group('Service / stanchions')
    for y in (-16.23,-10.5,-4.83,4.95,10.24):trestle(m,14.55,y,3.39,2.26)
    for x in (-8.02,-.83,4.83,10.64):
        # The first two racks have progressively fewer product lines left.
        n=1 if x<-6.59 else 2 if x<.41 else 3
        v=-19.52-.4*(n-1)
        for s in SIDES:
            y=v+s*.4*n
            base(m,x,y,3.3,.16)
        m.box(x,v,3.23,.18,n*.8+.21,.16,STEEL)

def process(m):
    rotary(m)
    back_end(m)
    line_supports(m)
    exchangers(m)
    coolers(m)
    loop(m)
    pumps(m)
    receivers(m)
    station_runs(m)

def animate(sc):
    # One four-second working cycle. All cast housings are fixed.
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=97
    rotors=[('Main spindle',2,3)]
    rotors.extend(('Feed spindle '+str(i),1,7) for i in range(3))
    rotors.extend(('Air cooler rotor '+str(i),2,5) for i in range(4))
    for name,axis,n in rotors:
        ob=sc.objects[name]
        for f in (1,97):
            ob.rotation_euler[axis]=tau*n*(f-1)/96
            ob.keyframe_insert('rotation_euler',index=axis,frame=f)
        for channel in ob.animation_data.action.layers[0].strips[0].channelbags:
            for fc in channel.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
    sc.frame_set(1)

def back_end(m):
    # External vapour and liquid interstage connections clear the ring girders.
    for i,h in enumerate(LEVELS[:-1]):
        for s in SIDES:
            x=CX+2.69*s
            y=9.37
            r=.419 if s==1 else .227
            m.group(('Vapour ' if s==1 else 'Downcomer ')+str(i))
            run(m,[(x,7.37,h+1.05),(x,y,h+1.05),(x,y,h+5.35),
                   (x,7.37,h+5.35)],r,'trayLag')
            joint(m,(x,y,h+3.3),(0,0,1),r)
            for z in (h+1.05,h+5.35):joint(m,(x,8.145,z),(0,1,0),r)
            m.rod((x,y,h+2.2),(x,y,h+2.55),r*1.055,'trayWarm' if s==1 else NAVY,32)
    # Electric kettle and a separate bottoms branch for the refinery.
    m.group('Reboiler')
    y=12.79
    z=2.74
    plinth(m,-1.48,y,13.57,4.06)
    for x in (-5,2.34):
        m.box(x,y,.49,.55,2.91,1.47,STEEL,.04)
        m.box(x,y,.49,.84,3.61,.172,'steel')
        for s in SIDES:m.cyl(x,y+1.58*s,.65,.105,.14,'brushed',6)
    m.rod((-7,y,z),(4.32,y,z),1.64,'trayLag',64)
    for x in (-6.94,-5,-2.21,.23,2.34,4.23):
        m.rod((x-.081,y,z),(x+.081,y,z),1.698,'steel',48)
    for x in (-7,4.32):
        m.oval(x,y,z,.82,1.64,1.64,SHELL,32)
    joint(m,(-7.05,y,z),(1,0,0),1.248,24)
    m.rod((-8.4,y,z),(-7.38,y,z),1.074,STEEL,40)
    m.box(-8.97,y,1.81,1.38,2.12,1.91,NAVY,.087)
    for j in range(8):m.box(-9.13,y-1.06,2.23+j*.132,.701,.06,.044,'steel')
    for j in (-1,0,1):
        u=y+j*.42
        run(m,[(-9.43,u,2.41),(-10.18,u,2.41),(-10.18,u,.11)],.098,'gun')
    run(m,[(-5.59,6.59,4.9),(-5.59,10.34,4.9),(-5.59,10.34,z),
           (-5.59,11.41,z)],.258,'trayLag')
    run(m,[(3.22,y,4.07),(3.22,y,7.16),(3.22,6.76,7.16)],.476,'trayLag')
    for x,v,h,r in ((3.22,y,5.18,.475),(-5.59,10.34,3.56,.256)):
        joint(m,(x,v,h),(0,0,1),r)
        m.cyl(x,v,h+.38,r*1.07,.25,'trayWarm',32)
    m.cyl(-2.8,y,4.23,.53,.53,'brushed',36)
    collar(m,-2.8,y,4.71,.646,STEEL,.144,16)
    # Pressure and level indicators face the service landing.
    for x in (-4.26,.98):
        m.rod((x,14.21,3.29),(x,14.66,3.29),.097,'brass',16)
        m.rod((x,14.53,3.29),(x,14.73,3.29),.289,'gun',32)
        m.rod((x,14.73,3.29),(x,14.746,3.29),.235,CASE,32)
        m.rod((x,14.75,3.29),(x-.097,14.75,3.44),.022,STEEL)
    run(m,[(-1.06,14.01,3.58),(-1.06,14.66,3.58),(-1.06,14.66,2.57),(-1.06,14.12,2.57)],.089,'steel')
    m.cyl(-1.06,14.66,2.77,.106,.593,'trayWarm',20)
    for h in (2.74,3.39):collar(m,-1.06,14.66,h,.151,'gun',.091,6)
    m.group('Reboiler / service landing')
    deck(m,-7.01,4.45,14.58,16.03,2.3,'bl')
    for x in (-6.76,-1.43,4.14):
        for v in (14.75,15.9):base(m,x,v,2.21,.17)
    for v in (14.72,15.89):
        rail(m,(4.45,v,2.3),(7.6,v,.11))
        m.beam((4.45,v,2.19),(7.6,v,.11),.104,.14,STEEL)
    for j in range(12):m.box(7.47-j*.262,15.31,.21+j*.182, .27,1.24,.083,'galv')
    # A circulation booster on the cold side. The motor sits clear of the pipe.
    m.group('Coolant booster')
    plinth(m,-15,12,5.32,2.46)
    m.rod((-16.7,12,1.16),(-15.12,12,1.16),.646,'steel',40)
    m.rod((-15.24,12,1.16),(-12.97,12,1.16),.569,NAVY,40)
    for j in range(11):
        m.rod((-15.19+.19*j,12,1.16),(-15.14+.19*j,12,1.16),.619,'trayBlue',32)
    m.box(-14.22,12,.49,2.21,1.11,.31,STEEL)
    for v in (11.11,12.89):joint(m,(-16.7,v,1.16),(0,1,0),.394)

def line_supports(m):
    m.group('Pipe bridges')
    # Riser guides, notched at the height of each takeoff.
    for x in (7.54,11.14):
        base(m,x,-9.97,17.93,.197)
    for x in (7.54,11.14):
        for h in (4.68,8.53,11.21,15.01,17.44):
            m.beam((x,-9.97,h-.68),(x,-9.18,h+.06),.116,.122,STEEL)
            m.box(x,-9.58,h,.148,.95,.124,STEEL)
    for i,h in enumerate((4.68,8.53,11.21,15.01,17.61)):
        start=(7.54,8.81,8.81,10.09,10.09)[i]
        m.box(9.34,-9.97,h,3.68,.22,.195,STEEL)
        if i>0:m.beam((7.54,-9.97,h-1.31),(8.77,-9.97,h+.06),.11,.105,'steel')
        for x in (7.93,9.18,10.43):
            if x>start:
                hoop(m,x,-10.45,h+.11,.207,.035,STEEL)
                m.box(x,-10.145,h+.04,.095,.261,.112,'steel')
    for y in (-10.5,-4.83):
        m.box(13.42,y,3.37,.137,.143,1.1,STEEL)
        m.box(13.84,y,4.32,1.01,.17,.139,STEEL)
    m.box(13.42,-16.23,3.37,.137,.143,1.1,STEEL)
    m.box(13.47,-16.16,4.32,.68,.48,.139,STEEL)
    for x in (6.42,11.19):
        base(m,x,-16.5,5.4,.18)
        m.box(x,-16.28,4.337,.196,.928,.127,'steel')
    m.box(8.84,-16.5,5.24,5.04,.241,.19,STEEL)
    for x in (-9.43,-2.14,6.31):
        v=-20.45 if x<-5 else -20.88 if x<0 else -21.31
        d=.87 if x<-5 else 3.72 if x<0 else 4.39
        for s in SIDES:
            base(m,x,v+s*d*.5,5.28,.135)
        m.box(x,v,5.26,.207,d+.26,.165,STEEL)
    for x in (9.29,11.28):
        base(m,x,12.79,3.39,.178)
        m.box(x,12.79,3.27,.263,.66,.124,'steel')
