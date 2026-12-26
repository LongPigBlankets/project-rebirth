"""Kitchen forecourts, seating markers and cutaway dining floors."""
from shells import *

def seating(m,x,y,z,group,communal=False,indoor=False):
    m.group(group+' • tables')
    B=m.box;C=m.cyl
    w=3.08 if communal else 1.56
    trim='oak' if communal else 'gun'
    timber='pine' if not indoor else 'board'
    for i in range(5):
        B(x,y+.16*(i-2),z+.718,w,.153,.073,m.vary(timber),.018)
    for a in [-1,1]:
        X=x+a*(w*.5-.19)
        for b in [-1,1]:
            B(X,y+b*.252,z,.089,.096,.73,trim)
        B(X,y,z+.58,.094,.761,.136,trim)
    B(x,y,z+.235,w-.353,.071,.097,trim)
    for side in ([-1] if communal else [-1,1]):
        Y=y+side*.706
        for i in range(3):
            B(x,Y+.132*(i-1),z+.385,w-.02,.126,.073,m.vary(timber),.012)
        for a in ([-1,0,1] if communal else [-1,1]):
            X=x+a*(w*.5-.176)
            B(X,Y,z,.101,.339,.401,trim)
            B(X,Y,z,.154,.39,.065,'steel' if indoor else 'oak')
            if indoor:
                B(X,Y+side*.165,z+.376,.041,.06,.461,trim)
        if indoor:B(x,Y+side*.165,z+.715,w,.084,.157,'green')
        for i in range(5 if communal else 2):
            X=x+((i-2)*.573 if communal else (i-.5)*.751)
            m.seats.append((X,Y,z+.458,-side))
            # Bowl and mug at each place, with visible enamel rims.
            Y0=y+.19*side
            C(X,Y0,z+.792,.086,.066,'cream',16,.131)
            C(X,Y0,z+.858,.109,.005,m.rand.choice(['food','crop','grain','cloth']),16)
            m.ring(X,Y0,z+.861,.127,.009,'navy',n=16)
            C(X+.199,Y0-.083*side,z+.791,.052,.124,'white',14)
            C(X+.199,Y0-.083*side,z+.914,.045,.004,'old',14)
            m.ring(X+.257,Y0-.083*side,z+.852,.037,.009,'cream','Y',12)

def parasol(m,x,y,k):
    m.group('Canvas parasols')
    m.cyl(x,y,.107,.047,2.686,'oak')
    m.cyl(x,y,.108,.21,.119,'iron')
    m.cyl(x,y,2.76,.077,.143,'brass')
    n=12
    for j in range(n):
        def p(t,r,h):
            a=tau*(j+t)/n
            return (x+r*cos(a),y+r*sin(a),h)
        for t in [0,.5]:
            section=[p(t,.038,2.789),p(t,1.27,2.325-.048*sin(t*pi)),p(t+.5,1.27,2.325-.048*sin((t+.5)*pi)),p(t+.5,.038,2.789)]
            m.m.solid([[(X,Y,Z-.026) for X,Y,Z in section],section],k if j%2 else 'paper')
            m.beam(section[1],section[2],.028,.046,'cloth')
        m.rod(p(0,.02,2.756),p(0,1.27,2.307),.021,'cream')
        m.rod(p(0,0,2.023),p(0,.781,2.478),.016,'steel')

def slab(m,outline,z,h,k):
    m.m.solid([[(x,y,t) for x,y in outline] for t in [z,z+h]],k)

def facade(m,A,D,z,entry=False):
    a,b=Vector(A),Vector(D)
    span=(b-a).length;n=round(span/1.46);pitch=span/n
    u=(b-a).normalized();r=(0,0,atan2(u.y,u.x))
    def panel(s,h,w,d,t,k):
        x,y=a+s*u
        m.rot(x,y,z+h+t/2,w,d,t,k,r)
    for j in range(n):
        t=(j+.5)*pitch
        door=entry and j==round(.32*n-.5)
        panel(j*pitch,0,.117,.215,3.13,'cream')
        if door:
            for s in [-1,1]:
                panel(t+s*.69,0,.092,.21,2.426,'gun')
            panel(t,2.39,pitch,.215,.166,'yellow')
        else:
            panel(t,0,pitch,.183,.719,'cream')
            panel(t,.689,pitch,.214,.089,'straw')
            panel(t,.782,pitch,.034,1.649,'clear')
            panel(t,.761,.052,.103,1.65,'gun')
        panel(t,2.407,pitch,.132,.078,'steel')
        panel(t,2.492,pitch,.11,.382,'lightglass')
        panel(t,2.87,pitch,.256,.204,'straw')
        panel(t,3.051,pitch,.281,.146,'silver')

def dining_hall(m):
    B=m.box
    # West wall runs north to south. Third bay opens to the serving colonnade.
    outline=[(2,-6.94),(7.46,-6.94),(9.65,-4.75),(9.65,5.52),(7.52,7.65),(2,7.65)]
    m.group('Upper • floor around staircase')
    slab(m,[(2,-6.94),(7.46,-6.94),(8.04,-6.36),(8.04,7.13),(7.52,7.65),(2,7.65)],3.171,.231,'paving')
    slab(m,[(8.04,-6.36),(9.65,-4.75),(9.65,-2.73),(8.04,-2.73)],3.171,.231,'paving')
    slab(m,[(8.04,2.49),(9.65,2.49),(9.65,5.52),(8.04,7.13)],3.171,.231,'paving')
    m.group('Ground • stair')
    for i in range(18):
        z=.103+(i+1)*3.299/18
        Y=-2.73+(i+.5)*.29
        B(8.84,Y,z-.185,1.452,.293,.185,'paving')
        B(8.84,Y-.126,z-.024,1.464,.041,.028,'straw')
        if i%3==0 or i==17:
            for X in (8.158,9.482):m.cyl(X,Y,z,.026,.946,'gun')
    for X in (8.158,9.482):
        m.rod((X,-2.585,1.223),(X,2.345,4.338),.044,'wood')
        m.beam((X,-2.65,.135),(X,2.587,3.216),.104,.192,'steel')
    m.group('Upper • guard rails')
    rail(m,(7.971,-2.801,3.402),(7.971,2.5,3.402),k='gun')
    rail(m,(7.971,-2.801,3.402),(9.53,-2.801,3.402),k='gun')
    for level,z in [('Ground',.103),('Upper',3.402)]:
        m.group(level+' • glazed walls')
        for j,a in enumerate(outline):facade(m,a,outline[(j+1)%6],z,j==5 and level=='Ground')
        for X in (3.642,6.487):
            for Y in (-4.733,-.52,4.612):
                seating(m,X,Y,z,level,indoor=True)
                m.group(('Upper' if level=='Ground' else 'Roof')+' • pendants')
                m.rod((X,Y,z+3.08),(X,Y,z+2.513),.018,'gun')
                m.lamp(X,Y,z+2.267,132)
    m.group('Roof • dining wing')
    slab(m,outline,6.47,.245,'steel')
    for j,p in enumerate(outline):
        q=outline[(j+1)%6]
        m.beam((*p,6.786),(*q,6.786),.194,.22,'cream')
        m.beam((*p,6.905),(*q,6.905),.222,.042,'silver')
    for i in range(15):
        X=2.31+i*.5
        lo=-6.87+max(0,X-7.46)
        hi=7.56-max(0,X-7.52)
        B(X,(lo+hi)/2,6.715,.034,hi-lo,.04,'galv')
    for Y in [2.81,4.99]:
        B(6.93,Y,6.714,2.61,1.633,.65,'cream',.039)
        for i in range(8):B(6.93,Y-.82,6.78+i*.067,2.34,.057,.034,'gun')
        for X in (6.32,7.54):
            m.cyl(X,Y,7.363,.545,.049,'iron',32)
            for j in range(6):m.ring(X,Y,7.414,.095+j*.083,.018,'steel')
            for j in range(4):
                a=tau*j/4
                m.rod((X,Y,7.42),(X+.535*cos(a),Y+.535*sin(a),7.42),.017,'galv')
    m.roundpipe([(6.83,2.3,6.919),(6.83,1.18,6.919),(3,1.18,6.919),(3,1.18,6.57)],.109,'galv')
    m.group('Ground • covered walk')
    B(.019,2.92,2.862,4.148,2.634,.166,'straw')
    for X in [-1.92,1.885]:
        for Y in (1.72,4.126):B(X,Y,.104,.151,.151,2.76,'cream')
    for j in range(10):B(-1.91+.431*j,2.92,3.028,.041,2.634,.04,'silver')
    B(.021,2.92,2.79,2.82,.14,.09,'cool')

def dining(m):
    m.seats=[]
    if m.g<3:pad(m,k='stone' if m.g==1 else 'paving')
    if m.g==1:
        seating(m,0,-1.769,.103,'Common bench',True)
    elif m.g==2:
        for a in (-1,1):
            for j,Y in enumerate([-.707,-3.472]):
                X=a*(2.84 if j==0 else 2.252)
                seating(m,X,Y,.103,'Terrace')
                parasol(m,X,Y,'B67A3E' if j==(a==1) else '63816D')
    else:
        m.group('Forecourt')
        slab(m,[(-9.925,-7.92),(7.46,-7.92),(9.92,-5.46),(9.92,5.666),(7.69,7.914),(-9.925,7.914)],0,.103,'paving')
        for i in range(7):m.box(-9.92+1.934*i,0,.102,.019,15.799,.003,'mortar')
        for i in range(8):m.box(-3.99,-7.76+i*2.13,.102,11.821,.019,.003,'mortar')
        dining_hall(m)
        for X in (-7.64,-3.28):
            for Y in (-5.37,-.986):
                seating(m,X,Y,.103,'Courtyard')
                parasol(m,X,Y,'straw' if X<-5 else 'green')
        m.views=[('upper',(-.26,-1,1.91),('Roof • dining','Roof • pendants')),('ground',(-.26,-1,1.91),('Upper •','Roof • dining','Roof • pendants'))]
    assert len(m.seats)==m.f['seats'][m.g-1]
