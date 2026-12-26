"""G2 finishing towers. X east, Y north, floor levels in metres."""
from manufacturing_line import *
from electronics_hall import glass, shelves
from electronics_lines import cabinet, controls
from robotics_hall import light
from manufacturing_imports import LANES

P=8.19
DECK=.11
SY=21.62
LIFTS=(4.71,10.89)
TOP=DECK+5*P
CUBE=DECK+3*P
palette.update(cobalt='174790',porcelain='E2E7EF',housing='2663A1',azure='245491',
               workBrick='49545F',ivory='E1E5EC',roofblue='144DA1',paving='B9B8B6',
               servo='FF7414',display='6CBEFF',rib='B3C2D6',fibre='6E879C')
metals.update(('cobalt','porcelain','rib','fibre','workBrick'))

def guard(m,a,b,z):
    a,b=Vector((*a,z)),Vector((*b,z))
    n=ceil((a-b).length/1.65)
    for i in range(n+1):
        p=a.lerp(b,i/n)
        m.box(*p,.067,.067,1.18,'gantry')
    for h in (.08,.61,1.16):
        d=Vector((0,0,h))
        m.beam(a+d,b+d,.07,.08,'gantry')

def curtain(m,side,axis,a,b,z,h,n,rows=2,*,tower=False):
    # Exterior datum stays on the mullion centreline. Glass sits 90 mm inside.
    facing=side if abs(side)==1 else (-1 if not side else 1)
    def piece(u,v,l,w,d,t,k):
        args=(axis+v*facing,u,l,d,w,t) if abs(side)==1 else (u,axis+v*facing,l,w,d,t)
        if k=='clear':glass(m,*args)
        else:m.box(*args,k)
    u=(a+b)/2
    m.window_bays.append([axis,side,u,z,b-a,h,n,rows])
    # Floors 3–5 use flush structural glass. Narrow silicone joints and
    # point fixings on clear fins leave the shaft and rear galleries visible.
    flush=tower and z>=DECK+2*P
    face,depth=(.056,.162) if tower else (.115,.29)
    gap=.014 if flush else face*.73
    vertical_gap=gap if tower else .048
    for j in range(n+1):
        x=a+(b-a)*j/n
        if flush:
            if 0<j<n:
                piece(x,-.097,z,.014,.019,h,'fibre')
                piece(x,-.232,z,.031,.24,h,'clear')
                for level in range(rows+1):
                    for sign in SIDES:
                        if not 0<level+sign*.1<rows:continue
                        height=z+h*level/rows+sign*.164
                        piece(x,-.165,height-.025,.315,.109,.05,'steel')
                        for dx in (-.134,.134):
                            def pin(v):
                                p=axis+v*facing
                                return (p,x+dx,height) if abs(side)==1 else (x+dx,p,height)
                            m.rod(pin(-.12),pin(-.071),.037,'inox',12)
        else:
            piece(x,-.026 if tower else 0,z,face,depth,h,'frameblue')
            piece(x,.063 if tower else .151,z,face*.63,.025,h,'fibre')
        if j<n:
            w=(b-a)/n
            for i in range(rows):
                piece(x+w/2,-.098,z+h*i/rows+vertical_gap/2,w-gap,.023,h/rows-vertical_gap,'clear')
    for i in range(rows+1):
        if flush and 0<i<rows:
            piece(u,-.097,z+h*i/rows-.007,b-a,.019,.014,'fibre')
        else:
            rail=.048 if tower else .104
            piece(u,-.046 if tower else 0,z+h*i/rows-rail/2,b-a,.149 if tower else .202,rail,'frameblue')

def north_slot(m,s):
    x=19.76*s
    split=getattr(m,'split_receivers',False)
    if split:m.begin_receiver(s,30)
    wide=(s,30) in getattr(m,'wide_stations',())
    half=3.02 if wide else 1.66
    top=6.24 if wide else 4.26
    for q in SIDES:
        m.box(x,30+q*(2+half/2),.11,.323,4-half,top-.09,'workBrick')
        m.box(x,30+q*(half+.10),.11,.408,.18,top-.09,'gantry')
    m.box(x,30,.11,.31,2*half+.1,.903,'steel')
    m.box(x,30,top,.39,8,.39,'cobalt')
    curtain(m,s,x,26,34,top+.39,DECK+P-top-.69,4,1,tower=s>0)
    if split:m.end_receiver(s)
    rollers(m,s*13.34,30,2.57,5.32,1.52,True)

def towers(m):
    for s in SIDES:
        m.group('Glazed perimeter / '+str(s))
        h=TOP if s>0 else CUBE
        cx=9.9*s
        north_slot(m,s)
        for u in (14,20,26,34,38):
            if s>0 and u in (20,26,34):
                # Retain the main structural posts inboard of the glazing.
                m.box(19.76,u,.11,.375,.21,2*P,'cobalt')
                m.box(19.39,u,DECK+2*P,.277,.156,3*P,'frameblue')
            else:
                m.box(s*19.76,u,.11,.426,.218 if s>0 else .301,h-.11,'cobalt')
        for j in range(5 if s>0 else 3):
            z=DECK+P*j
            for a,b in zip((14,20,26,34),(20,26,34,38)):
                if (a,j)!=(26,0):curtain(m,s,s*19.76,a,b,z+.11,P-.43,3 if a!=34 else 2,tower=s>0)
            m.box(s*19.76,26,z+P-.35,.42,24,.445,'cobalt')
            m.box(cx,38,z+P-.35,19.8,.28,.44,'frameblue')
            if s<0:
                curtain(m,0,14,-19.76,0,z+.11,P-.43,8)
                m.box(cx,14,z+P-.35,19.88,.45,.46,'cobalt')
                if j<2:m.box(-9.83,26,z+P-.34,19.66,23.82,.34,'fibre')
            else:
                for a,b in ((0,2.02),(13.58,19.76)):
                    curtain(m,0,14,a,b,z+.11,P-.43,1 if not a else 3,tower=True)
                    m.box((a+b)/2,14,z+P-.35,b-a,.42,.445,'cobalt')
                if j>=3:curtain(m,-1,.1,14,38,z+.11,P-.43,10,tower=True)
            if j>=2:curtain(m,2,38,cx-9.78,cx+9.78,z+.11,P-.43,8,tower=s>0)
        m.box(cx,38,.11,19.8,.24,2*P,'porcelain')
    m.group('Shaft / inlet and viewing gallery')
    for u in (0,2.02,13.58,19.76):
        m.box(u,14,.11,.19,.316,TOP-.11,'cobalt')
    # The high belts pass through real slots, below uninterrupted viewing panes.
    curtain(m,0,14,2.02,13.58,.23,16.27,2,3,tower=True)
    curtain(m,0,14,2.02,13.58,19.24,TOP-19.59,4,3,tower=True)
    for a,b in ((2.02,3.06),(6.36,7.43),(10.73,13.58)):
        m.box((a+b)/2,14,16.5,b-a,.46,2.74,'frameblue')
    for x in LANES:
        for d in SIDES:
            m.box(x+d*1.699,13.91,16.58,.136,.51,2.66,'gantry')
            m.box(x+d*1.35,18.28,.11,.21,.23,14.50,'steel')
        for z in (16.51,19.08):m.box(x,13.91,z,3.42,.51,.154,'gantry')
    m.group('Tower / braced service spine')
    for x in (.15,1.98,13.62,19.27):
        for y in (24.15,37.52):
            m.box(x,y,.11,.43,.45,TOP-.11,'frameblue')
    for j in range(5):
        z=DECK+j*P
        if j:
            # Open shaft, with no slab across either lift sweep.
            for a,b in ((.1,2.02),(13.58,19.58)):
                m.box((a+b)/2,19.29,z-.33,b-a,10.39,.33,'fibre')
                m.box((a+b)/2,19.29,z-.48,b-a,.304,.172,'ink')
            m.box(9.8,31.17,z-.373,19.55,13.35,.373,'fibre')
        for a,b in ((.27,1.88),(13.81,19.24)):
            guard(m,(a,14.62),(b,14.62),z)
            for y in (15.5,22.7):m.box((a+b)/2,y,z+P-.52,b-a,.15,.092,'cool')
        for x in (1.92,13.66):
            for a,b in ((14.68,20.26),(22.96,24.36)):guard(m,(x,a),(x,b),z)
        for x in (2.21,7.8,13.29):
            m.box(x,24.61,z,.253,.25,P,'steel')
        guard(m,(6.05,24.65),(13.35,24.65),z)
        for x in (3.54,8.26,12.46):
            shelves(m,x,32.4,z,j)
            cabinet(m,x,35.8,z,2.83,1.16,3.2,'fibre')
        for x in (15.3,18.12):
            cabinet(m,x,16.69,z,1.64,1.18,2.42,'fibre')
            controls(m,x,16.013,z+.36)
        for v in (26,34.65):
            if j:shelves(m,16.74,v,z,j)
        light(16,19,z+P-.69,5,5)
        for x in (4.71,10.89):
            if j==1:continue
            light(x,15,z+P-.72,3,1.21)
            m.box(x,15,z+P-.59,3.38,.32,.104,'cool')
            for s in SIDES:m.box(x+s*1.44,14.5,z+P-.59,.048,1,.104,'steel')
        light(7.82,24,z+P-.7,8,4)
        for s in SIDES:
            m.beam((7.9,37.46,z+.2),(7.9+s*6.83,37.46,z+P-.24),.196,.2,'steel')
    m.box(7.8,14,TOP-.36,11.55,.488,.49,'cobalt')

def lifts(m):
    for i,x in enumerate(LIFTS):
        m.group('Tower / guides %d'%i)
        for s in SIDES:
            for v in (SY-1.85,SY+1.85):
                u=x+s*2.24
                m.box(u,v,.11,.277,.297,TOP-.336,'ink')
                m.box(u-s*.16,v,.11,.084,.218,TOP-.43,'machined')
                for k in range(21):
                    m.box(u,v,.37+k*1.94,.32,.344,.123,'steel')
            # Roller guides at corners leave the centre open to the grippers.
            m.box(x+s*2.24,SY,TOP-1.64,.422,4.4,.49,'gantry')
        for y in (SY-1.85,SY+1.85):
            m.box(x,y,TOP-1.672,4.87,.356,.523,'gantry')
            m.rod((x-1.66,y,TOP-.913),(x+1.66,y,TOP-.913),.443,'machined',36)
            for q in range(-9,10):
                u=x+q*.158
                m.rod((u,y,TOP-.913),(u+.053,y,TOP-.913),.463,'gun',28)
            for s in SIDES:
                m.box(x+s*1.726,y,TOP-1.243,.306,1.22,.77,'gantry',.078)
                m.rod((x+s*1.64,y,TOP-.913),(x+s*1.91,y,TOP-.913),.528,'gantry',32)
        m.group('Tower / suspension %d'%i,(x,SY,TOP-1.6))
        for s in SIDES:
            for q in SIDES:
                for t in SIDES:m.cyl(x+s*1.43+q*.075,SY+t*1.85,TOP-2.6,.043,1,'steel',10)
        m.group('Tower / carriage %d'%i,(x,SY,1.03))
        m.box(x,SY,.535,4.01,4.02,.41,'gantry',.08)
        m.box(x,SY,.935,3.937,3.92,.095,'ironcast')
        for s in SIDES:
            for q in SIDES:
                m.box(x+s*1.429,SY+q*1.85,.84,.51,.28,.67,'steel')
                m.box(x+s*1.893,SY+q*1.85,.498,.292,.445,1.09,'gantry')
                for z in (.68,1.37):
                    m.rod((x+1.918*s,SY+q*1.85-.28,z),(x+1.918*s,SY+q*1.85+.28,z),.11,'iron',20)
            for j in range(7):
                m.rot(x-1.36+j*.441,SY+s*2.013,.72,.18,.024,.316,'ink',(0,-.56,0))
        motor(m,x,SY,1.03,4 if not i else 2)
        # Splined locking fixture atop each assembly.
        u=x+(.12 if not i else .668)
        for z,r,h,k in ((3.095,.372,.117,'machined'),(3.21,.24,.28,'ink'),(3.49,.106,.405,'silver')):
            m.cyl(u,SY,z,r,h,k,24)
        for j in range(8):
            a=j*pi/4
            m.cyl(u+.31*cos(a),SY+.31*sin(a),3.208,.043,.074,'gun',6)

def comms(m):
    m.group('Operations / servers and workstations')
    for j in range(3):
        z=DECK+P*j
        for y in (16,22,28,34):
            m.box(-10,y,z+P-.586,17,.227,.105,'cool')
            light(-10,y,z+P-.71,13,2)
        for i in range(5):
            x=-17.6+3.64*i
            for v in (18.4,24.4,33):
                if j==2:
                    m.box(x,v,z+1.104,3.336,1.26,.162,'porcelain')
                    for s in SIDES:
                        m.box(x+s*1.41,v,z,.12,1.153,1.132,'steel')
                        u=x+s*.748
                        m.box(u,v,z+1.26,.085,.16,.733,'ink')
                        m.box(u,v,z+1.55,1.417,.146,.978,'ink',.04)
                        m.box(u,v-.073,z+1.63,1.322,.016,.83,'display')
                        for n in range(3):m.box(u-.181,v-.09,z+1.72+.133*n,.663,.014,.047,'live')
                        m.box(u,v+.342,z+1.266,.839,.354,.051,'ink')
                    m.cyl(x,v+1.192,z,.094,.73,'galv')
                    m.box(x,v+1.19,z+.67,.81,.73,.139,'ink',.069)
                    m.box(x,v+1.541,z+.74,.77,.119,.895,'frameblue',.062)
                else:
                    for s in SIDES:
                        u=x+s*.827
                        m.box(u,v,z,1.59,1.919,4.99,'ink',.042)
                        for t in SIDES:m.box(u+t*.696,v-.969,z+.083,.082,.076,4.81,'steel')
                        for k in range(14):
                            h=z+.165+.337*k
                            m.box(u,v-.974,h,1.254,.138,.29,'frameblue')
                            m.box(u-.142,v-1.056,h+.073,.695,.043,.141,'grille')
                            m.box(u+.443,v-1.056,h+.093,.144,.043,.085,'teal' if (k+i)%4 else 'lamp')
        for y in (24,35):
            m.box(-10,y,z+P-1.25,16,.321,.251,'frameblue')
            for i in range(5):m.box(-17.7+i*3.85,y,z+P-1,.084,.099,.674,'steel')
    m.group('Communications / lattice and microwave links')
    x,y=-10,25
    def corner(i,t):
        r=1.21-.061*t
        return Vector((x+cos(i*tau/3)*r,y+sin(i*tau/3)*r,CUBE+t))
    for i in range(3):
        p=corner(i,0)
        m.box(*p,1.1,1.1,.31,'concrete')
        m.rod(p,corner(i,15),.098,'steel',12,.061)
        for j in range(10):
            for k in (0,1.5):
                m.rod(corner(i,j*1.5+k),corner(i+1,j*1.5+1.5-k),.044,'galv',8)
            m.rod(corner(i,j*1.5),corner(i+1,j*1.5),.047,'steel',8)
        p=corner(i,12.44)
        for d in (-.37,.37):
            a=i*tau/3+d
            q=Vector((x+1.383*cos(a),y+1.383*sin(a),p.z))
            m.rod(p,q,.076,'gun')
            m.cyl(q.x,q.y,q.z-1.65,.205,3.41,'porcelain',12)
            m.rod(q-Vector((0,0,1.53)),corner(i,9.45),.052,'ink')
    for s in SIDES:
        n=Vector((s*.69,-.69,.252)).normalized()
        v=n.cross(Vector((0,0,1))).normalized()
        w=n.cross(v)
        hub=Vector((x+2.12*s,y-1,CUBE+6.8+s*1.08))
        m.rod(corner(0 if s>0 else 2,6.85),hub,.15,'steel')
        m.rod(hub-n*.4,hub,.48,'gun',28,1.32)
        m.rod(hub,hub+n*.14,1.32,'porcelain',48,1.38)
        m.rod(hub+n*.14,hub+n*.56,1.379,'silver',48,1.49)
        m.rod(hub+n*.558,hub+n*.566,1.46,'porcelain',48)
        for j in range(3):
            a=tau*j/3
            m.rod(hub+n*.56+1.435*(cos(a)*v+sin(a)*w),hub+n*1.61,.035,'steel')
        m.rod(hub+n*1.48,hub+n*1.78,.132,'ink')
    m.cyl(x,y,CUBE+14.48,.167,2.51,'steel')
    m.oval(x,y,CUBE+17,.17,.17,.236,'ember')
    for u in (-16,-5):
        for v in (21,32):
            cabinet(m,u,v,CUBE+.1,3,2.1,2.21,'rib')
            for s in SIDES:
                m.tube([(u+s*.3,v,CUBE+.45),(u+s*.3,v-1.57,CUBE+.18),
                        (x+s*.3,v-1.57,CUBE+.18),(x+s*.3,y,CUBE+.18),(x+s*.3,y,CUBE+9)],.082,'ink')

def roof(m,x,y,z,w,d):
    m.group('Membrane roof / '+str(x))
    m.box(x,y,z-.368,w,d,.45,'membrane')
    for i in range(int(w/1.24)):
        m.box(x-w/2+.73+i*1.24,y,z+.083,.033,d,.019,'rib')
    for s in SIDES:
        for u,v,a,b in [(x+s*(w/2-.15),y,.3,d),(x,y+s*(d/2-.15),w,.3)]:
            m.box(u,v,z-.197,a,b,.621,'cobalt')
            m.box(u,v,z+.424,a+.051,b+.051,.051,'steel')
        guard(m,(x+s*(w/2-.591),y-d/2+1.29),(x+s*(w/2-.591),y+d/2-1.29),z+.09)
        m.cyl(x+s*(w/2-1),y+d/2-1.06,z+.082,.309,.061,'gun')
    if x<0:return
    for u in (x-4.65,x+4.64):
        v=y+3
        m.box(u,v,z+.081,5.4,6.42,.37,'ink')
        m.box(u,v,z+.451,5.17,6.12,1.52,'rib',.09)
        for s in SIDES:
            for q in SIDES:
                a,b=u+1.223*s,v+1.419*q
                m.cyl(a,b,z+1.97,.975,.118,'ink',28)
                for n in range(7):
                    theta=n*tau/7
                    m.rot(a+.48*cos(theta),b+.48*sin(theta),z+2.1,.73,.266,.082,'steel',(.23,0,theta))
                for r in (.31,.52,.76,.96):m.ring(a,b,z+2.191,r,.029,'galv','Z',28)
                m.cyl(a,b,z+2.09,.184,.14,'silver')
            for k in range(8):m.box(u+s*2.59,v,z+.612+.157*k,.074,5.19,.083,'gun')
        for i in range(3):
            m.roundpipe([(u-1+i,v-3,z+.883),(u-1+i,v-4,z+.883),(u-1+i,v-4,z+.1)],.139,'steel')

def dispatch(m):
    m.group('Dispatch / north test hall')
    for s in SIDES:
        m.box(s*19.76,46.645,.11,.34,17.29,12.44,'porcelain')
        for j in range(54):m.box(s*19.943,38.1+j*.319,.19,.06,.057,12.32,'rib')
        for j in range(4):m.box(s*19.78,38+5.76*j,.11,.387,.224,12.51,'cobalt')
    import manufacturing_dispatch
    manufacturing_dispatch.build(m)
    curtain(m,2,manufacturing_dispatch.NORTH,-19.76,19.76,6.48,5.81,18)
    roof(m,0,46.71,12.61,39.82,17.92)
    roof(m,9.9,26,TOP,19.89,24.45)
    roof(m,-9.9,26,CUBE,19.89,24.45)
