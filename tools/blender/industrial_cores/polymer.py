from works import *

def loop(m,x,y,z,w,r):
    m.group('Circulation loop %.1f m'%z)
    for s in [-1,1]:
        u=x+s*w/2
        m.cyl(u,y,1.42,r,z-1.42,'ivory',56)
        for h in (2.22,z*.45,z-.24):collar(m,u,y,h,r+.044,'viridian' if h<z-.4 else 'steel',.185)
        for j in range(3,int(z)-1,2):m.cyl(u,y,j,r+.004,.017,'galv',56)
        # Smaller diameter liquid return enters a common pump casing.
        m.roundpipe([(u,y,1.58),(u,y,.88),(x,y,.88)],r*.73,'steel',.51)
        m.box(u,y,.1,.82,1.32,.34,'concrete')
        for t in [-1,1]:m.box(u+t*r*.85,y,.4,.114,.75,1.21,'gun')
        collar(m,u,y,1.54,r+.048)
        # Utility feeds follow the jackets into the deck trench
        v=u+s*(r+.23)
        m.roundpipe([(v,y-.11,.1),(v,y-.11,z-.7),(u,y-.11,z-.7)],.066,'viridian')
        for j in range(2,int(z)-1,2):
            m.cyl(v,y-.11,j,.108,.076,'galv')
            m.box((u+v)/2,y-.11,j,.76,.06,.052,'gun')
    rings=[]
    for i in range(41):
        t=i*pi/40
        rings.append([(x+(w/2+r*cos(a))*cos(t),y+r*sin(a),z+(w/2+r*cos(a))*sin(t)) for a in [j*tau/56 for j in range(56)]])
    m.m.solid(rings,'inox')
    for i in range(0,41,5):
        t=i*pi/40
        p=Vector((x+w*.5*cos(t),y,z+w*.5*sin(t)))
        v=Vector((-sin(t),0,cos(t)))*.014
        m.rod(p-v,p+v,r+.011,'steel',48)
    m.cyl(x,y,.43,.43,.9,'gun')
    m.box(x,y,.105,1.1,2.55,.35,'concrete')
    m.rod((x,y,.91),(x,y+1.16,.91),.27,'azure')
    m.rod((x,y,.43),(x,y-.37,.43),.133,'viridian')

def build(m):
    hall(m,-4.69,-7.78,3.61,12.16,4.45,.89,lights=1.23)
    m.group('Raised operator cabin')
    x=-2.26;y=-10.16;b=3.86
    for u in [x-.61,x+.61]:
        for v in [y-.78,y+.78]:
            m.box(u,v,.12,.137,.127,b,'graphite')
            m.box(u,v,.104,.29,.29,.33,'concrete')
    m.box(x,y,b,1.59,2.3,.17,'viridian')
    open_wall(m,0,y-1.05,x-.7,x+.7,b+.17,b+2.36,'ivory',[(x,b+.82,1.19,1.27,3,2)])
    open_wall(m,1,x+.7,y-1.04,y+1.04,b+.17,b+2.36,'ivory',[(y,b+.82,1.82,1.27,4,2)])
    wall(m,x,y+1.05,b+.17,1.4,2.19,'ivory')
    m.box(x,y,b+2.36,1.64,2.2,.135,'galv')
    for j in range(6):m.box(x,y-1.06+j*.423,b+2.49,1.64,.035,.045,'steel')
    m.box(x,y,b+.23,.87,.71,.63,'gun')
    m.box(x,y,b+.86,.42,.34,.24,'navy')
    m.box(x,y,b+2.31,.51,.15,.047,'cool')
    xs=[-1.38,.67,2.72,4.77]
    for j,h in enumerate([2.56,5.24,8.08]):
        v=-12.07+3.82*j
        for i,u in enumerate(xs):
            m.group('Buffer %d.%d'%(j+1,i+1))
            vessel(m,u,v,.11,.836,h)
            m.roundpipe([(u,v-.76,.99),(u,v-1.15,.99),(u,v-1.15,.71),(u,v-2.08,.71)],.062)
            m.roundpipe([(u,v+.75,.97),(u,v+1.07,.97),(u,v+1.07,.1)],.052,'viridian')
        m.group('Manifold %d'%(j+1))
        for t,k in enumerate(['silver','viridian','ochre']):
            p=v-2.08;a=.71-.186*t
            m.roundpipe([(-2.51+.18*t,p,.107),(-2.51+.18*t,p,a),(6.48,p,a),(6.48,p+.71-.185*t,a),(6.48,p+.71-.185*t,.1)],.078,k)
            for u in [-2,-.39,1.73,3.76,5.69]:
                m.rod((u-.036,p,a),(u+.036,p,a),.111,'gun',20)
                if t==0:
                    m.box(u,p,.11,.38,.39,.12,'concrete')
                    for s in [-1,1]:m.box(u,p+.126*s,.22,.071,.045,.59,'gun')
                    m.box(u,p,.79,.071,.292,.049,'steel')
    for v in [-5.435,-1.64]:
        m.group('Transfer skid %.1f'%v)
        m.box(5.47,v,.11,2.21,.75,.31,'concrete',.032)
        m.box(5.47,v,.42,2.15,.72,.09,'gun')
        drive(m,5.85,v,.91,r=.31)
        m.rod((4.45,v,.91),(5.07,v,.91),.37,'gun',36)
        m.roundpipe([(4.72,v,1.13),(4.72,v,1.65),(4.72,v-2.71,1.65)],.096)
        m.roundpipe([(4.49,v,.91),(4.15,v,.91),(4.15,v,.103)],.097)
    loop(m,-2.31,3.32,15.69,2.64,.548)
    loop(m,2.25,3.32,13.15,2.26,.481)
    m.group('Loop support • cross ties')
    for a,c,b in [(-4.66,.015,12.93),(.015,4.34,11.62)]:
        frame(m,a,c,1.95,4.67,[5.53,9.04,b],ends=(0,) if a<0 else (1,))
        for x in [a,c]:
            for y in [1.95,4.67]:
                m.box(x,y,9,.195,.195,1.33,'graphite')
            m.box(x,3.32,10.25,.205,3.01,.21,'gun')
        m.box((a+c)/2,3.32,10.25,c-a,.19,.21,'graphite')
    frame(m,-4.63,4.33,.49,1.94,[5.53,9.04],ends=(0,),back=False)
    deck(m,-4.82,4.48,.47,2.01,9.04,'fbl')
    m.group('Access • four flights')
    landing=stairs(m,5.56,3.24,9.04,4,-1)
    # Landing meets the main grating through an open corner
    assert .47 < landing < 2.01
    m.group('Cyclone and receiver')
    x=5.37;y=6.15
    frame(m,4.73,6.01,5.68,6.62,[4.51,10.08],back=True)
    m.box(x,y,9.96,1.42,1.1,.13,"gun")
    m.box(4.12,y,.105,.38,.37,.068,"graphite")
    m.cyl(x,y,10.77,.14,.85,'inox',36,.48)
    m.cyl(x,y,11.62,.48,1.54,'inox',36)
    m.oval(x,y,13.16,.48,.48,.26,'silver',28)
    for z in (11.65,13.11):collar(m,x,y,z,.517,'steel')
    m.roundpipe([(3.39,3.32,12.31),(3.39,4.11,12.31),(3.39,4.11,13.83),(3.39,y,13.83),(x,y,13.83),(x,y,13.25)],.097)
    m.roundpipe([(x,y,10.83),(x,y,10.48),(4.12,y,10.48),(4.12,y,.104)],.086)
    for a in [-1,1]:
        m.box(x+a*.37,y,10.01,.09,.13,1.67,'gun')
        m.box(x+a*.37,y,10.0,.16,1.11,.14,"gun")
    m.group('Recovery exchangers')
    for i in range(3):
        u=-3.56+3.55*i
        for v in [8.24,12.84]:
            m.box(u,v,.11,2.63,.71,.58,'concrete',.04)
            m.box(u,v,.69,2.28,.44,.62,'gun')
        m.rod((u,7.34,1.95),(u,13.68,1.95),1.05,'inox',48)
        for v in [7.34,13.68]:
            m.oval(u,v,1.95,1.05,.47,1.05,'silver',32)
            m.rod((u,v-.095,1.95),(u,v+.095,1.95),1.13,'viridian',48)
        for j in range(6):m.ring(u,8.04+j,1.95,1.052,.024,'steel','Y',48)
        m.roundpipe([(u,7.6,2.67),(u,7.6,3.54),(u,5.89,3.54),(u,5.89,.1)],.123,'viridian')
        m.roundpipe([(u,13.9,1.95),(u,14.92,1.95),(u,14.92,.1)],.143,'steel')
    m.group('Utility gutter')
    for u in [-5.33,5.52]:
        for j in range(15):
            m.box(u,6.72+.59*j,.104,.49,.56,.014,'graphite')
            for q in range(6):m.box(u,6.48+.59*j+q*.094,.119,.47,.023,.011,'steel')
    sockets(m,[(-1,9,.65,'mixer'),(-1,-9,.65,'granulator'),(1,7,.65,'column'),(1,-7,.45,'condenser')])

    m.group('Tank instrumentation and alarm lights')
    for j,h in enumerate([2.56,5.24,8.08]):
        v=-12.07+3.82*j
        for i,u in enumerate(xs):
            m.roundpipe([(u,v,h+.1),(u,v,h+.37),(u+.38,v,h+.37),(u+.38,v,h-.19)],.038,'viridian')
            m.cyl(u+.38,v,h+.18,.071,.066,'brass')
            m.roundpipe([(u,v-.95,.99),(u,v-.95,1.32),(u-.37,v-.95,1.32),(u-.37,v-.71,1.32)],.033,'steel')
    for u,v,h in [(-2.98,-4.79,7.75),(-4.7,.52,10.86),(4.25,.52,10.86),(-3.23,-14,3.14)]:
        b=9.04 if v>0 else (1.41 if h<4 else 4.25)
        m.roundpipe([(u,v,b),(u,v,h),(u,v-.47,h),(u,v-.47,h-.13)],.039,'gun')
        m.lamp(u,v-.47,h-.35,16)
    m.group('Loading apron and drain')
    for u in [-2.26,2.53]:
        m.box(u,-15.44,.104,1.04,.49,.013,'black')
        for j in range(13):m.box(u-.48+j*.08,-15.44,.117,.032,.465,.016,'steel')
    m.front=(.235,-1,.304)
    m.detail=((.52,-1,.37),(.62,-10.7,3.51),13.3)
