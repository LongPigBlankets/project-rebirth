"""Removable silencer bases, twin exhaust paths and 66 m flues."""
from power_g2_trains import *


def chimney(m,y):
    x=10.7
    m.group('Exhaust chimney %g'%y)
    m.box(x,y,.109,6.171,7.291,.586,'concrete',.148)
    m.box(x,y,.677,6.079,6.692,5.543,'basalt',.162)
    for s in SIDES:
        for j in range(33):
            v=y+(j-16)*.191
            m.box(x+s*3.059,v,.847,.132,.17,5.25,'caststeel')
        for j in range(30):
            u=x+(j-14.5)*.192
            m.box(u,y+s*3.359,.847,.173,.122,5.25,'caststeel')
        for h in (.766,5.973):
            m.box(x+s*3.05,y,h,.219,6.758,.167,'gun')
            m.box(x,y+s*3.373,h,6.164,.169,.167,'gun')
        for t in SIDES:m.box(x+s*2.993,y+t*3.261,.667,.287,.291,5.631,'steel')
    m.box(x,y,6.206,6.287,6.879,.212,'galv')
    m.box(x,y-3.477,.677,1.648,.176,2.735,'graphite')
    m.box(x,y-3.585,.725,1.431,.081,2.544,'oxidegrey')
    m.box(x+.524,y-3.681,1.661,.132,.104,.366,'silver')
    for i in range(4):m.box(x,y-3.745-.286*i,.109,1.92,.349,.572-.143*i,'concrete')
    for i in range(9):m.box(x,y-3.478,4.023+.163*i,2.118,.174,.103,'gun')
    # Side entry elbows and flanged inspection covers on the silencer plenums.
    m.roundpipe([(x+.814,y-1.275,8.589),(x+1.575,y-2.448,8.589),
                 (x+1.575,y-2.448,6.31)],.564,'machined',.571)
    collar(m,x+1.575,y-2.448,7.788,.686,'gun',.133,12)
    for j in range(3):
        m.box(x+3.135,y-2.19+j*1.994,1.626,.105,1.59,2.907,'gun')
        for k in range(14):
            m.box(x+3.212,y-2.19+j*1.994,1.872+.183*k,.161,1.465,.093,'steel')
    m.box(x,y,6.41,5.62,5.861,1.239,'steel',.189,.806)
    m.cyl(x,y,7.424,2.218,.681,'insulation',64)
    collar(m,x,y,7.794,2.236,'graphite',.217,28)
    start,end=7.985,64.982
    for j in range(17):
        h=(end-start)/17
        z=start+j*h
        k='railred' if j>=10 and j%2==0 else 'tank'
        m.cyl(x,y,z,2.067,h,k,64)
        m.cyl(x,y,z,2.098,.063,'steel' if j<10 else k,64)
        for i in range(12):
            t=(i+(j%2)*.5)*tau/12
            m.rot(x+2.067*cos(t),y+2.067*sin(t),z+.5*h,.025,.036,h-.042,k+':0.81',(0,0,t))
    m.cyl(x,y,end-.067,1.988,.089,'black',72)
    for i in range(72):
        t=tau*i/72
        m.rot(x+2.009*cos(t),y+2.009*sin(t),65.117,.128,.185,.314,'graphite',(0,0,t))
    m.ring(x,y,65.264,2.061,.065,'gun','Z',72)
    for h in (14.7,35.33,63.25):
        ring_walk(m,x,y,h,2.065,1.087,0)
        for j in range(8):
            a=j*pi/4
            m.beam((x+2.04*cos(a),y+2.04*sin(a),h-1.156),(x+3.12*cos(a),y+3.12*sin(a),h-.113),.114,.132,'steel')
    for a in (0,pi*.5,pi,pi*1.5):
        u=x+3.12*cos(a); v=y+3.12*sin(a)
        m.cyl(u,v,63.25,.057,1.61,'gun',8)
        m.cyl(u,v,64.857,.129,.208,'red',16)
        m.cyl(u,v,65.06,.033,.94,'inox',8)
    # A roof landing leads round the tapered plenum to the inspection ladder.
    deck(m,x-2.926,x-.912,y-3.913,y-2.967,6.486,'lr')
    for h in (1.24,3.67,5.83):
        for d in SIDES:m.box(x-1.819+d*.274,y-3.625,h,.086,.609,.088,'gun')
    for s in SIDES:
        for h in (6.457,6.932,7.471):
            m.rod((x+s*2.951,y-3.23,h),(x+s*2.951,y+3.23,h),.041,'hazard',8)
        for i in range(6):m.cyl(x+s*2.951,y-3.23+i*1.292,6.385,.046,1.111,'hazard',8)
    cage(m,x-1.819,y-3.892,.11,6.456)
    cage(m,x-1.819,y-3.267,6.386,63.25)
    for h in (14.7,35.33,63.25):
        deck(m,x-2.369,x-1.241,y-3.242,y-2.124,h,'lr')
    for j in range(9,64,3):
        for u in (x-2.103,x-1.535):
            m.beam((u,y-3.267,j),(u,y-.512,j),.079,.077,'steel')


def bent(m,x,y,z,across=False):
    def p(u,h):return (x,y+u,h) if across else (x+u,y,h)
    for s in SIDES:
        m.box(*p(1.659*s,.11),.452,.452,.41,'concrete')
        m.box(*p(1.659*s,.517),.221,.22,z-.62,'graphite')
        m.beam(p(s*1.659,z-1.576),p(s*.624,z-.214),.128,.142,'steel')
    m.box(x,y,z-.241,.398 if across else 3.764,3.764 if across else .398,.262,'steel')


def exhaust(m):
    for y in ROWS:
        chimney(m,y)
        # Original west attachment return sits on this transverse bent.
        m.group('Return bearing %g'%y)
        if y<0:
            bent(m,-3,y,9.46,True)
        else:
            # Saddle above the longitudinal duct, clear of the turn into the stack.
            for t in SIDES:
                u=-3+2.221*t
                m.box(u,y-1.659,.113,.484,.493,.413,'concrete')
                m.box(u,y-1.659,.519,.228,.246,8.724,'gun')
                m.beam((u,y-1.659,7.838),(-3+t*1.211,y-1.659,9.217),.143,.143,'steel')
            m.box(-3,y-1.659,9.134,4.764,.284,.217,'steel')
            m.box(-3,y+1.415,.117,.553,.582,.44,'concrete')
            m.box(-3,y+1.415,.546,.239,.246,8.689,'gun')
            for t in SIDES:m.box(-3,y+t*1.659,9.213,.427,.617,.247,'gun')
    # Each turbine exhausts radially from its diffuser, leaving the shaft end free.
    m.group('South turbine discharge')
    m.roundpipe([(3.783,-28.189,Z),(10.7,-28.189,Z),(10.7,-34.2,Z),
                 (10.7,-34.2,7.707)],1.227,'insulation',1.734)
    for v in (4.839,6.184,7.665,8.773):m.ring(v,-28.189,Z,1.249,.082,'steel','X',40)
    for v in (-29.973,-30.485):m.ring(10.7,v,Z,1.26,.073,'gun','Y',40)
    bent(m,8.672,-28.189,Z-1.221,True)
    m.group('North turbine discharge')
    m.roundpipe([(-6.69,-28.189,Z),(-3.39,-28.189,Z),(-3.39,1.3,Z),
                 (-3.39,1.3,11.307),(6.16,1.3,11.307)],1.228,'insulation',1.523)
    for i in range(12):
        y=-26.39+i*2.266
        m.ring(-3.39,y,Z,1.27,.064,'steel','Y',48)
    for y in (-25.21,-19.183,-13.314,-7.488,-2.169):bent(m,-3.5,y,Z-1.224)
    for x in (-1.281,.59,2.59,4.58):m.ring(x,1.3,11.307,1.259,.074,'steel','X',44)
    bent(m,3.638,1.3,9.712,True)
    m.group('Rear stack inlet')
    duct(m,5.724,10.7,1.3,11.307,2.69)
