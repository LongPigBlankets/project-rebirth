"""Refinery foreground. All pump and vessel locations match the first 40 x 120 m study."""
from firing import *
from polymer_finish import union, wheel

def gas_holder(m,x,y,r=2.966,header=None,*,access=None):
    m.group('LPG sphere %.1f %.1f'%(x,y))
    scale=r/2.966
    z=r+2.31
    # A smoother sphere than the small vessel kit. Weld meridians follow the same profile.
    def skin(a,t,d=r):
        return x+d*cos(a)*cos(t),y+d*sin(a)*cos(t),z+d*sin(t)
    first_side=len(m.m.faces)+1  # Skip the lower cap of the loft.
    m.m.solid([[skin(tau*i/64,t*pi/40) for i in range(64)] for t in range(-19,20)],'tank')
    if header:
        # Colour the four equatorial courses directly so distant LODs have only one skin.
        start=first_side+(19-2)*64
        m.m.finishes[start:start+4*64]=['enamel']*(4*64)
    for j in range(12):
        a=(j+.5)*tau/12
        m.tube([skin(a,t*pi/40,r+.003) for t in range(-18,19)],.012,'galv',6)
    for j in [-13,-6,0,6,13]:
        t=j*pi/40
        m.ring(x,y,z+r*sin(t),r*cos(t),.017,'steel','Z',64)
    # Leave the approach side open beneath the ladder. Anchor the braced legs in concrete.
    def leg(i,h):
        a=(i+.5)*pi/4
        return (x+2.86*scale*cos(a),y+2.86*scale*sin(a),h)
    for i in range(8):
        u,v,_=leg(i,0)
        m.cyl(u,v,.11,.438,.55,'concrete',16)
        m.cyl(u,v,.66,.319,.095,'gun',16)
        for j in range(6):
            t=j*pi/3
            m.cyl(u+.264*cos(t),v+.264*sin(t),.749,.033,.051,'brass',6)
        m.cyl(u,v,.75,.156,z-.944,'ivory',20)
        m.cyl(u,v,z-.881,.184,.642,'tank',20)
        for h in [1.006,3.84*scale]:m.cyl(u,v,h,.18,.099,'steel',20)
        if i==5:continue
        for s in SIDES:
            m.rod(leg(i,1.06 if s<0 else 3.89*scale),leg(i+1,3.89*scale if s<0 else 1.06),.043,'galv',8)
    # A real circular service deck and an open guard at the approach.
    level=z+r+.201
    m.cyl(x,y,z+r-.087,.559,.692,'steel',32)
    m.cyl(x,y,level-.142,1.48,.142,'gun',48)
    for i in range(48):
        a=i*tau/48
        m.rot(x+cos(a),y+sin(a),level+.004,.916,.036,.016,'galv',(0,0,a))
        if i%6==0:
            m.beam(skin(a,1.224), (x+1.39*cos(a),y+1.39*sin(a),level-.092),.097,.097,'steel')
    for h in [.072,.542,1.053]:
        m.tube([(x+1.44*cos(tau*i/48),y+1.44*sin(tau*i/48),level+h) for i in range(-9,34)],
               .037 if h>.1 else .059,'yellow',8)
    for i in range(-9,34,3):
        a=tau*i/48
        m.cyl(x+1.44*cos(a),y+1.44*sin(a),level,.039,1.067,'yellow',8)
    if access:access(m,x,y,r,level)
    else:
        ly=y-r-.476
        deck(m,x-.55,x+.55,ly+.053,y-1.311,level,'lr')
        cage(m,x,ly,.113,level)
        for s in SIDES:
            m.box(x+s*.281,ly,.11,.166,.174,.107,'steel')
            m.beam((x+s*.469,y-2.58*scale,z+.995*scale),(x+s*.469,ly+.145,level-.089),.121,.124,'gun')
            for h in [1.254,3.46*scale,5.286*scale]:
                m.beam((x+s*.278,ly,h),(x+s*1.092*scale,y-2.643*scale,h),.073,.067,'gun')
    # Rearward offset leaves the hatch and arrival side clear. Mirror the mockup's red riser.
    u=x+r+.468
    v=y+.273
    path=[(x,v,level+.273),(x,v,level+1.65),(u,v,level+1.65)]
    if header:
        # Terminate in the live compressor header instead of a buried riser.
        hx,hz=header
        path.extend([(u,v,hz),(hx,v,hz)])
        union(m,((u+hx)/2,v,hz),(1,0,0),.119)
    else:
        path.append((u,v,.162))
    m.roundpipe(path,.119,'inox',.439)
    union(m,(x,v,level+.643),(0,0,1),.156)
    union(m,(x+2.33,v,level+1.65),(1,0,0),.119)
    m.cyl(x,y-.15,level+.34,.275,.084,'iron')
    for i in range(8):
        t=tau*i/8
        m.cyl(x+.228*cos(t),y-.15+.228*sin(t),level+.423,.026,.056,'brass',6)
    if header:
        for h in (hz+.81,z+3.3,level+.38):union(m,(u,v,h),(0,0,1),.119)
    else:
        m.box(u,v,.109,.428,.397,.155,'gun')
        for h in [1.038,1.818,5.231]:union(m,(u,v,h),(0,0,1),.119)
        wheel(m,u,v,1.413,.188)
    m.beam((x+2.76*scale,y,z),(u,v,z),.142,.135,'gun')
    m.beam((x+2.662*scale,y,z+1.04*scale),(u,v,z+2.026),.106,.107,'gun')
    if not header:
        m.roundpipe([(u,v,1.12),(u,y-1.176,1.12),(u,y-1.176,.115)],.084,'railred')
        m.box(u,y-1.176,.11,.318,.315,.14,'steel')
    m.roundpipe([(x,y,2.47),(x,y,1.099),(x+.686,y,1.099),(x+.686,y-3.246*scale,1.099),(x+.686,y-3.246*scale,.122)],.117,'railred',.245)
    m.box(x+.686,y-3.246*scale,.11,.395,.428,.144,'steel')
    union(m,(x+.686,y-2.839*scale,1.099),(0,1,0),.117)
    m.cyl(x+.686,y-3.246*scale,.672,.157,.198,'gun')
    wheel(m,x+.686,y-3.246*scale,.783,.154)
    m.roundpipe([(x-.78,y-2.73*scale,z+.251),(x-.78,y-3.078*scale,z+.251),(x-.78,y-3.078*scale,z+.56)],.036,'brass')
    dial(m,x-.78,y-3.078*scale,z+.626,.13)

def receiver(m,x,y):
    m.group('Naphtha and reflux drums %.2f %.2f'%(x,y))
    z=2.47
    r=1.716
    drum(m,x,y,z,r,9.47,'tank','X',False)
    for s in SIDES:
        u=x+s*3.16
        m.box(u,y,.109,.806,3.203,.367,'concrete',.044)
        m.box(u,y,.475,.662,2.94,.092,'steel')
        for side in SIDES:
            m.box(u+side*.206,y,.562,.093,.95,.343,'graphite')
            for j in SIDES:
                m.cyl(u+side*.214,y+j*1.34,.559,.056,.083,'brass',6)
                m.beam((u+side*.206,y+j*1.24,.554),(u+side*.206,y+j*1.16,1.231),.117,.137,'gun')
        # Curved load-spreading saddle under each end.
        for j in range(-10,11):
            t=j*.08
            m.rot(u,y+1.738*sin(t),z-1.738*cos(t),.536,.153,.073,'gun',(t,0,0))
        # Bolted, blanked inspection heads.
        union(m,(x+s*5.678,y,z),(1,0,0),.371,12)
        m.rod((x+s*5.751,y,z),(x+s*5.84,y,z),.422,'steel',32)
    for i in [-1,0,1]:m.ring(x+2*i,y,z,r+.004,.015,'steel','X',48)
    # Keep the three reflux penetrations clear on each aft receiver.
    side=1 if x<0 else -1
    u=x+side*2.191
    m.cyl(u,y,4.133,.249,.548,'steel',24)
    union(m,(u,y,4.613),(0,0,1),.239,8)
    m.cyl(u,y,4.751,.241,.058,'gun')
    if y>-36:
        for j in range(3):
            u=-side*(8.38+4.17-j*.71)
            m.cyl(u,y,4.134,.267,.129,'gun')
            union(m,(u,y,4.502),(0,0,1),.199,8)
    # Pressure tap, gauge and lower sight line seen from the access gallery.
    u=x+1.286
    m.roundpipe([(u,y-1.133,3.617),(u,y-1.791,3.617),(u,y-1.791,4.32)],.042,'steel')
    dial(m,u,y-1.791,4.369,.168)
    u=x-1.79
    m.roundpipe([(u,y-1.189,3.623),(u,y-1.873,3.623),(u,y-1.873,2.62),(u,y-1.54,2.62)],.052,'steel')
    for h in [2.682,3.517]:wheel(m,u,y-1.873,h,.122)
    # Front service bridge. Leave the ladder aperture unguarded.
    a=y-2.984
    b=y-1.836
    level=2.097
    deck(m,x-4.416,x+4.416,a,b,level,'lr')
    for s in SIDES:
        rail(m,(x+s*.471,a,level),(x+s*4.419,a,level))
        for i in [1.888,4.171]:
            u=x+s*i
            m.box(u,a+.154,.109,.377,.421,.263,'concrete')
            m.box(u,a+.154,.37,.143,.164,1.613,'graphite')
            m.beam((u,a+.154,1.011),(u,b,1.993),.116,.103,'gun')
    ladder(m,x,a-.094,.112,level+.927)
    for s in SIDES:m.box(x+s*.28,a-.083,level-.187,.075,.25,.119,'steel')

def pump_skid(m,x,y,suction,delivery):
    m.group('Transfer pump %.2f %.2f'%(x,y))
    plinth(m,x,y,3.976,1.735)
    z=1.273
    u=x-1.018
    drive(m,x+.689,y,z,'railred',2.13,.602)
    for s in SIDES:
        m.box(x+.689,y+s*.342,.483,1.73,.246,.411,'red')
        for j in SIDES:m.cyl(x+.689+j*.913,y+.343*s,.483,.064,.14,'brass',6)
    m.box(u,y,.483,.804,.737,.329,'gun')
    m.rod((u-.344,y,z),(u+.367,y,z),.65,'oxide',32)
    m.rod((u+.351,y,z),(x-.381,y,z),.308,'ochre',24)
    m.ring(u-.313,y,z,.656,.043,'gun','X',32)
    for i in range(10):
        t=tau*i/10
        m.rod((u-.398,y+.533*cos(t),z+.533*sin(t)),(u-.323,y+.533*cos(t),z+.533*sin(t)),.034,'silver',6)
    sign=1 if suction>y else -1
    a=x-1.959
    if 3.30<x<3.32:a=x-1.627  # Pass inside the free side of the central pipe-rack support.
    m.roundpipe([(u-.26,y,z),(a,y,z),(a,suction,z)],.137,'stainless',.272)
    for d in [.563,1.202]:union(m,(a,y+sign*d,z),(0,1,0),.137)
    m.cyl(a,y+sign*.889,z+.103,.089,.237,'steel')
    valve(m,a,y+sign*.889,z+.346,.194,'red','Z')
    m.roundpipe([(u,y,1.737),(u,y,4.146),(u,delivery,4.146)],.131,'inox',.44)
    for h in [2.133,2.724,3.47]:union(m,(u,y,h),(0,0,1),.131)
    m.cyl(u,y,2.236,.175,.391,'gun',20,.138)
    m.cyl(u,y,2.977,.172,.251,'steel')
    wheel(m,u,y,3.1,.185)
    m.roundpipe([(u+.12,y,1.704),(u+.472,y,1.704),(u+.472,y,2.165)],.042,'brass')
    dial(m,u+.472,y,2.262,.148)

def bank(m,xs,y,suction,delivery,side,feed_x,drum_y,*,tank=False):
    for x in xs:pump_skid(m,x,y,suction,delivery)
    m.group('Receiver headers %d %g'%(side,y))
    left=min(xs)-2.334
    right=max(xs)-1.448
    m.rod((left,suction,1.273),(right,suction,1.273),.179,'gun',24)
    for x in [left+.132,right-.131]:union(m,(x,suction,1.273),(1,0,0),.179)
    # Draw from a separate low nozzle on the receiver, below the access deck.
    dy=1 if suction>drum_y else -1
    start,leg,fittings=(5.51,7.13,(6.23,7.51)) if tank else (.951,3.28,(1.623,3.777))
    m.roundpipe([(feed_x,drum_y+dy*start,1.273),(feed_x,suction,1.273)],.159,'inox')
    for d in fittings:
        union(m,(feed_x,drum_y+dy*d,1.273),(0,1,0),.159)
    m.box(feed_x,drum_y+dy*leg,.109,.253,.227,1.031,'graphite')
    inner=min(xs)-1.428 if side>0 else max(xs)-.575
    m.rod((inner,delivery,4.146),(side*17.226,delivery,4.146),.157,'inox',24)
    union(m,(inner+side*.12,delivery,4.146),(1,0,0),.157)
    union(m,(side*15.873,delivery,4.146),(1,0,0),.157)
    for v,h,r,legs in [(suction,1.273,.179,[x-1.153 for x in xs[:-1]]+[right-.341]),
                       (delivery,4.146,.157,[x-.153 for x in xs]+[side*16.314])]:
        for u in legs:
            m.box(u,v,.109,.398,.397,.216,'concrete')
            m.box(u,v,.32,.143,.151,h-r-.32,'graphite')
            m.box(u,v,h-r-.084,.288,.368,.092,'steel')
            m.ring(u,v,h,r+.024,.026,'gun','X',20)

def storage(m):
    for x in (-12.66,-5.71,1.24):
        for y in (-54.98,-46.51):gas_holder(m,x,y)
    for x in (-9.31,8.93):
        for y in (-39.25,-33.74):receiver(m,x,y)
    bank(m,[7.82,13.11],-45.74,-44.033,-47.11,1,10.234,-39.25)
    for s in SIDES:
        bank(m,[s*8.38-5.07+5.13*i for i in range(3)],-24.63,-26.325,-22.38,s,7.91*s,-33.74)
    m.group('Receiver cross tie')
    for x in [-9.31,8.93]:
        m.rod((x,-39.25,4.041),(x,-39.25,5.761),.16,'inox',24)
        m.roundpipe([(x,-39.25,5.64),(x,-33.74,5.64),(x,-33.74,4.108)],.16,'inox',.59)
        for y in [-39.25,-33.74]:union(m,(x,y,4.689),(0,0,1),.16,8)
        union(m,(x,-36.53,5.64),(0,1,0),.16,8)
    # Shared high utility with two grounded supports over the central service rack.
    m.rod((-9.31,-39.25,5.64),(8.93,-39.25,5.64),.141,'inox',24)
    for u in [-2.84,2.84]:
        m.box(u,-39.25,.11,.434,.458,.321,'concrete')
        m.box(u,-39.25,.429,.179,.191,5.092,'graphite')
        m.ring(u,-39.25,5.64,.162,.039,'steel','X',24)
        union(m,(u+.518,-39.25,5.64),(1,0,0),.141)
