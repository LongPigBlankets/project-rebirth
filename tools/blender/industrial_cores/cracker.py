from works import *

def stack(m,x,y):
    m.group('Convection bank • %+.1f'%x)
    m.box(x,y,9.48,4.22,4.6,3.45,'gun')
    for s in [-1,1]:
        for i in range(19):
            m.box(x-1.96+i*.218,y+2.33*s,9.51,.089,.107,3.41,'steel')
            m.box(x+2.13*s,y-2.1+i*.233,9.51,.083,.084,3.41,'steel')
        for u in [x-2.1,x+2.1]:m.box(u,y+s*2.27,9.52,.169,.175,3.52,'graphite')
    for z in [9.5,11.91,12.97]:m.box(x,y,z,4.41,4.86,.139,'steel')
    m.box(x,y,13.1,4.25,4.65,1.81,'steel',.08,.45)
    m.cyl(x,y,14.9,.945,1.14,'gun',48,.689)
    collar(m,x,y,14.96,.973,'steel')
    for j in range(9):
        z=16.04+j*.836
        m.cyl(x,y,z,.68,.836,'oxide' if j in (6,8) else 'ivory',56)
        m.cyl(x,y,z,.696,.036,'steel',56)
    m.cyl(x,y,23.564,.662,.032,'black',48)
    for i in range(56):
        a=i*tau/56
        m.rot(x+.644*cos(a),y+.644*sin(a),23.98,.074,.078,.842,'ivory',(0,0,a))
        m.rot(x+.657*cos(a),y+.657*sin(a),24.39,.164,.087,.124,'gun',(0,0,a))
        m.rot(x+.606*cos(a),y+.606*sin(a),23.96,.021,.071,.73,'iron',(0,0,a))
    balcony(m,x,y,16.08,.73,.794,.35,rear=True)
    # Access at the rear of the bank, clear of shoulder pipe runs.
    deck(m,x-.57,x+.57,y+1.34,y+3.31,16.08,'lr')
    for s in [-1,1]:
        m.beam((x+.46*s,y+.65,14.98),(x+.46*s,y+3.21,15.97),.111,.133,'gun')
    ladder(m,x,y+3.37,10.61,17.06)
    for h in [11.24,12.73,14.94]:
        m.box(x,y+(2.026 if h>14 else 2.861),h,.087,2.79 if h>14 else 1.12,.117,'gun')
    for h in [12.41,13.17,13.93,14.69,15.45]:
        m.ring(x,y+3.72,h,.399,.024,'yellow')
    for s in [-1,1]:m.cyl(x+.38*s,y+3.72,12.41,.021,3.23,'yellow')

def build(m):
    hall(m,-.38,10.51,11.37,8.74,8.17,1.03,'ivory','zincpanel','graphite',False)
    m.group('Upper service floor')
    for x in [-3.46,.1,3.49]:
        m.box(x,10.5,8.48,1.03,1.54,1.0,'steel')
        vent(m,x,10.5,9.47,.402)
    m.group('Firebox support and buckstays')
    frame(m,-5.31,4.05,-8.11,4.13,[3.48])
    for x in [-5.31,-2.24,.95,4.05]:
        for y in [-8.11,-2.15,4.13]:
            m.box(x,y,.108,.79,.8,.47,'concrete',.055)
            m.box(x,y,.58,.371,.36,2.94,'graphite')
            for s in [-1,1]:
                if -5.4<x+1.26*s<4.18:m.beam((x,y,2.15),(x+1.26*s,y,3.39),.137,.194,'gun')
    m.box(-.63,-1.99,3.33,9.67,12.58,.34,'gun')
    m.box(-.63,-1.99,3.65,9.52,12.3,5.28,'oxide')
    m.box(-.63,-1.99,8.91,9.53,12.33,.65,'oxide',.025,.938)
    for s in [-1,1]:
        x=-.63+s*4.817;y=-1.99+s*6.211
        for j in range(7):
            u=-5.36+j*1.576
            m.box(u,y,3.66,.116,.17,5.33,'oxide:1.24')
            m.beam((u,y,8.93),(-.63+(u+.63)*.94,-1.99+(y+1.99)*.94,9.61),.091,.124,'power')
        for j in range(9):
            m.box(x,-8.11+j*1.53,3.66,.16,.134,5.31,'oxide:1.21')
        for z in [3.69,5.39,6.97,8.88]:
            m.box(-.63,y,z,9.78,.147,.119,'power')
            m.box(x,-1.99,z,.15,12.49,.119,'power')
    for i in range(6):
        x=-4.59+i*1.58
        z=4.51
        for v,r,k in [(-8.29,.466,'gun'),(-8.35,.391,'galv'),(-8.38,.295,'iron')]:
            m.rod((x,-8.12,z),(x,v,z),r,k,32)
        for j in range(8):
            t=j*pi/4
            m.rod((x+.359*cos(t),-8.325,z+.359*sin(t)),(x+.359*cos(t),-8.39,z+.359*sin(t)),.035,'brass',6)
        for v in [-6.24,-3.72,.33,2.88]:
            m.cyl(x,v,2.78,.21,.55,'steel')
            m.cyl(x,v,2.77,.26,.104,'gun')
        m.roundpipe([(x,-6.24,3.1),(x,-6.24,2.43),(x,2.88,2.43),(x,2.88,3.12)],.091)
        for v in [-3.72,.33]:m.cyl(x,v,2.43,.085,.43,'silver')
    m.group('Firing supply header')
    m.roundpipe([(-5.64,-5.32,.11),(-5.64,-5.32,2.43),(3.31,-5.32,2.43)],.133,'ochre')
    for x in [-2.91,1.67]:stack(m,x,1.4)
    m.group('Convection service deck')
    frame(m,-5.41,4.21,-1.98,-.83,[10.61],ends=(),back=False)
    deck(m,-5.69,4.57,-2.36,-.97,10.61,'fl')
    for x in [-5.51,4.27]:
        deck(m,x-.33,x+.33,-.97,4.05,10.61,('l' if x<0 else 'r'))
    deck(m,-5.85,4.61,4.05,5.52,10.61,'blr')
    frame(m,-5.48,4.22,4.39,5.31,[5.38,10.61],back=False)
    m.group('Furnace stairs')
    landing=stairs(m,5.55,-3.64,10.61,5)
    deck(m,4.58,6.65,landing+.495,-.9,10.61,'br')
    # Large front transfer header to two short quench drums, isolated from the flue system.
    m.group('Transfer lines')
    m.roundpipe([(-4.51,-10.31,1.84),(-4.51,-10.31,8.61),(3.21,-10.31,8.61),(3.21,-10.31,1.83)],.244,'inox',.66)
    for x in [-4.51,-2.56,-1.37,1.27,3.21]:
        y=-5.55 if x in (-4.51,-1.37,3.21) else -6.87
        m.roundpipe([(x,-.74,12.99),(x,y,12.99),(x,y,9.36)],.214,'inox',.61)
        collar(m,x,y,9.91,.296,'galv')
        m.roundpipe([(x,-8.01,8.14),(x,-8.79,8.14),(x,-8.79,8.61),(x,-10.31,8.61)],.163,'silver')
        m.ring(x,-9.35,8.61,.189,.04,'steel','Y')
        m.rod((x-.092,-10.31,8.61),(x+.092,-10.31,8.61),.316,'gun',28)
        m.beam((x,-8.22,6.68),(x,-10.31,8.35),.112,.125,'graphite')
        m.box(x,-9.27,8.263,.154,2.21,.13,'gun')
    m.group('Quench exchangers')
    for x in [-4.51,-1.46]:
        drum(m,x,-12.24,1.27,.852,4.82,axis='Y')
    m.roundpipe([(3.21,-10.31,1.83),(1.06,-10.31,1.83),(1.06,-11.64,1.83),(-1.46,-11.64,1.83),(-1.46,-11.64,1.72)],.21)
    for x in [-4.51,-1.46]:
        m.roundpipe([(x,-12.85,1.87),(x,-12.85,2.58),(x+.96,-12.85,2.58),(x+.96,-12.85,.11)],.091,'steel')
    m.group('Recovery compressor')
    m.box(3.42,-13.26,.106,5.31,3.07,.34,'concrete',.054)
    m.box(3.42,-13.26,.44,5.16,2.9,.185,'navy')
    drive(m,4.28,-13.26,1.4,'azure',2.28,.734)
    m.rod((1.3,-13.26,1.4),(2.84,-13.26,1.4),.818,'navy',40)
    m.roundpipe([(1.91,-13.26,1.74),(1.91,-13.26,2.59),(1.91,-11.63,2.59),(1.91,-11.63,.102)],.125)
    for x in [1.21,5.62]:rail(m,(x,-14.52,.64),(x,-12.01,.64))
    sockets(m,[(-1,9,.45,'heater'),(-1,-7,.45,'column'),(1,9,.45,'exchanger'),(1,-7,.45,'condenser')])
    m.front=(.344,-1,.352)
    m.detail=((.34,-1,.404),(-.41,-6.86,6.56),17.78)


    m.group('Inspection platform and exchanger bypass')
    deck(m,-5.81,5.37,-9.28,-8.29,3.52,"l")
    rail(m,(-5.81,-9.28,3.52),(4.47,-9.28,3.52))
    deck(m,4.26,5.37,-8.28,-6.81,3.52,'r')
    for x in [-5.21,-2.19,.94,4.06]:
        m.beam((x,-8.11,2.03),(x,-9.21,3.44),.18,.143,'gun')
    cage(m,4.96,-9.38,.12,3.52)
    for x in [-4.51,3.21]:
        for z in [2.75,7.63]:
            collar(m,x,-10.31,z,.289,'gun',.147,10)
    for u in [-4.51,-1.46]:
        for v in [-14.15,-11.74]:m.ring(u,v,1.27,.854,.025,'graphite','Y')

    for v in [-13.72,-12.8]:m.box(4.28,v,.62,1.77,.18,.284,'navy')
    for u in [-4.51,-1.46]:
        for j in range(14):
            a=j*tau/14
            x=u+.768*cos(a);z=1.27+.768*sin(a)
            m.rod((x,-14.65,z),(x,-14.89,z),.047,'gun',6)
    m.box(3.21,-10.31,.105,.51,.53,.281,'concrete')
    m.box(3.21,-10.31,.38,.171,.191,1.31,'graphite')
