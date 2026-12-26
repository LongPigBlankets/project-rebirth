"""Paired steam cracker trains. Elevations are measured from the site slab."""
from firing import *
from polymer_finish import union

BASE, SERVICE, ROOF = 4.69, 14.40, 18.16
R = 6.33
palette.update(heatercoat='983B32', heatertrim='70342F')
metals.update(('heatercoat','heatertrim'))


def undercroft(m,x,y):
    # Separate end bents with knee braces leave a clear aisle under the burners.
    for s in SIDES:
        v=y+s*6.02
        m.box(x,v,4.04,12.57,.37,.41,'gun')
        for i in range(4):
            u=x+(i-1.5)*4
            m.box(u,v,.109,.887,.861,.448,'concrete',.048)
            m.box(u,v,.557,.701,.69,.09,'steel')
            m.box(u,v,.647,.188,.421,3.441,'iron')
            for t in SIDES:
                m.box(u,v+t*.211,.647,.404,.075,3.436,'gun')
                for a in SIDES:m.cyl(u+a*.271,v+t*.271,.644,.046,.092,'brass',6)
                if abs(u+t*1.32-x)<6.3:
                    m.beam((u,v,2.69),(u+t*1.32,v,4.177),.198,.21,'gun')
        u=x+s*6
        m.box(u,y,4.043,.35,12.059,.409,'gun')
        for t in SIDES:
            v=y+t*2.01
            m.box(u,v,.109,.724,.72,.495,'concrete')
            m.box(u,v,.602,.309,.304,3.481,'gun')
            for q in SIDES:
                m.beam((u+.067*q,v,.64 if q<0 else 4.07),
                       (u+.067*q,y+t*6.02,4.07 if q<0 else .64),.133,.132,'steel')
    m.box(x,y,4.409,12.904,12.907,.281,'iron')
    m.roundpipe([(x-5.66,y,.109),(x-5.66,y,2.707),(x+5.44,y,2.707)],.177,'yellow')
    for i in range(6):
        u=x+(i-2.5)*2.06
        for s in SIDES:
            v=y+s*3.57
            m.cyl(u,v,3.604,.371,.807,'steel')
            m.cyl(u,v,3.481,.438,.15,'iron')
            m.roundpipe([(u,v,3.51),(u,v,2.707),(u,y,2.707)],.119,'galv')
            union(m,(u,y+s*1.852,2.707),(0,1,0),.119)


def radiant_box(m,x,y,*,single_manway=True):
    # Terminate walls under the deck. Coplanar caps give black patches in Cycles.
    cap=ROOF-.194
    m.box(x,y,BASE,12.556,12.556,cap-BASE,'heatertrim')
    # Individual coated panels with deep edge channels and staggered finish.
    levels=(BASE,7.86,11.13,SERVICE,cap)
    for s in SIDES:
        for side in (False,True):
            def plate(offset,depth,z,w,d,h,k):
                if side:m.box(x+s*depth,y+offset,z,d,w,h,k)
                else:m.box(x+offset,y+s*depth,z,w,d,h,k)
            for row,(lo,hi) in enumerate(zip(levels,levels[1:])):
                plate(0,R+.089,lo,12.927,.181,.139,'heatertrim')
                for j in range(6):
                    k=('heatercoat','heatercoat:0.92','heatercoat:1.045')[(j+row*2)%3]
                    plate((j-2.5)*2.11,6.291,lo+.053,2.074,.078,hi-lo-.063,k)
            for i in range(7):
                q=(i-3)*2.11
                plate(q,R+.031,BASE,.12,.161,cap-BASE,'heatertrim')
                plate(q,R+.119,BASE,.184,.041,cap-BASE,'heatercoat:0.81')
                for z in levels[1:-1]:
                    plate(q,R+.184,z-.144,.254,.034,.417,'heatertrim')
                    for h in [z-.061,z+.19]:
                        plate(q,R+.212,h,.062,.044,.054,'steel')
    m.box(x,y,cap,12.942,12.944,.147,'gun')
    # Replaceable galvanized walking plates with narrow drainage joints.
    for i in range(8):
        for j in range(8):
            if 2<=i<=5 and 2<=j<=5:continue
            m.box(x+(i-3.5)*1.616,y+(j-3.5)*1.616,ROOF-.048,1.592,1.592,.048,
                  ('galv:0.79','galv:0.84','galv:0.75')[(i+j*2)%3])
    if not single_manway:return
    # Hinged, studded manway and two shuttered sight ports on the service face.
    u=x+3.167; f=y-R; h=6.341
    for d,r,k in [(.119,.941,'iron'),(.228,.886,'steel'),(.277,.733,'galv')]:
        m.rod((u,f,h),(u,f-d,h),r,k,48)
    for i in range(16):
        a=i*pi/8
        v=u+.803*cos(a); z=h+.803*sin(a)
        m.rod((v,f-.216,z),(v,f-.311,z),.061,'gun',6)
    for a in SIDES:
        m.box(u-.897,f-.147,h+a*.445-.101,.309,.248,.202,'gun')
        m.cyl(u-.882,f-.312,h+a*.445-.149,.073,.298,'steel')
        m.box(u+.454,f-.36,h+a*.17,.084,.193,.069,'gun')
        for z in [6.09,15.74]:
            v=x+5.276*a
            m.box(v,f-.095,z-.296,.641,.207,.614,'heatertrim')
            m.rod((v,f-.181,z),(v,f-.302,z),.231,'steel',20)
            m.rod((v,f-.292,z),(v,f-.318,z),.149,'iron',20)
            m.box(v,f-.333,z-.037,.176,.039,.069,'smoked')
            m.box(v,f-.303,z+.224,.496,.362,.051,'gun')
    m.cyl(u+.454,f-.428,h-.168,.039,.39,'steel')
    # Wall bosses share the four feed line centres on the outer face.
    s=1 if x>0 else -1
    for i in range(4):
        v=y-4.61+i*.78; z=7.06+i*.579
        m.rod((x+s*6.264,v,z),(x+s*6.519,v,z),.249,'heatertrim',24)


def shoulder(m,x,y):
    m.box(x,y,ROOF,6.774,7.128,3.373,'zincpanel')
    for s in SIDES:
        for j in range(7):
            q=(j-3)*1.117
            m.box(x+q,y+s*3.572,ROOF,.083,.103,3.385,'steel')
        for z in (ROOF+.132,19.67,21.374):
            m.box(x,y+s*3.583,z,6.894,.142,.096,'gun')
            m.box(x+s*3.377,y,z,.125,7.218,.094,'gun')
        # The tube bank enters the convection box below the hood joint.
        for j in range(3):
            v=y+(j-1)*1.594; u=x+s*4.867
            m.roundpipe([(x+s*3.24,v,20.624),(u,v,20.624),(u,v,ROOF-.093)],.461,'inox',.817)
            m.rod((x+s*3.37,v,20.624),(x+s*3.603,v,20.624),.559,'gun',32)
            union(m,(u,v,18.617),(0,0,1),.424,10)
            m.cyl(u,v,ROOF,.58,.162,'steel',32)
            for z in (19.137,19.684):m.cyl(u,v,z,.478,.053,'steel',32)
    # Hipped, standing-seam smoke hood with a circular throat transition.
    m.box(x,y,21.533,6.936,7.298,4.868,'zincpanel',.102,.386)
    for s in SIDES:
        for i in range(-3,4):
            q=i/3
            for u,v in [(q*3.43,s*3.651),(s*3.47,q*3.61)]:
                m.beam((x+u,y+v,21.534),(x+.386*u,y+.386*v,26.401),.066,.073,'steel')
        for a in (.33,.66):
            k=1-.614*a
            m.box(x,y+s*3.651*k,21.532+4.868*a,6.939*k,.097,.074,'steel')
            m.box(x+s*3.471*k,y,21.532+4.868*a,.097,7.294*k,.074,'steel')
    m.cyl(x,y,26.381,1.321,.213,'gun',48)


def flue(m,x,y):
    mouth=45.256
    band=(mouth-26.526)/6
    for j in range(6):
        z=26.526+j*band
        m.cyl(x,y,z,1.169,band-(.79 if j==5 else 0),'railred:0.81' if j%2 else 'ivory',56)
        m.cyl(x,y,z-.028,1.196,.056,'steel',56)
        m.cyl(x,y,z+band*.5,1.182,.027,'galv',56)
    # A recessed liner leaves the rim readable even in the aerial view.
    m.cyl(x,y,mouth-.793,1.135,.009,'black',56)
    for j in range(56):
        a=j*tau/56; b=(j+1)*tau/56
        for inner,outer,k in [(1.043,1.114,'iron'),(1.114,1.169,'railred:0.81')]:
            m.m.solid([[(x+d*cos(t),y+d*sin(t),z)
                        for t,d in ((a,inner),(a,outer),(b,outer),(b,inner))]
                       for z in (mouth-.79,mouth)],k)
    m.ring(x,y,mouth+.027,1.127,.086,'steel','Z',56)
    # Offset climbs so each ladder finishes outside the projection of its deck.
    upper=40.31
    balcony(m,x,y,upper,1.169,.986,.23,True)
    cage(m,x,y+2.242,27.37,upper,1)
    for i in range(6):
        m.box(x,y+1.644,27.691+i*2.438,.628,1.23,.107,'gun')
    deck(m,x-.715,x+.715,y+1.25,y+3.857,27.37,'lr')
    cage(m,x,y+3.974,ROOF,27.37,1)
    for s in SIDES:
        u=x+s*.559
        m.box(u,y+3.717,ROOF,.144,.159,9.105,'gun')
        m.beam((u,y+3.717,25.778),(u,y+1.339,27.219),.141,.172,'steel')
        for z in (18.462,21.239,23.851,26.844):
            m.box(x+s*.416,y+3.863,z,.361,.291,.092,'steel')


def guard(m,a,b):
    rail(m,a,b)
    m.beam((a[0],a[1],a[2]+.077),(b[0],b[1],b[2]+.077),.052,.153,'yellow')


def access(m,x,y,*,offset=0):
    stair=x+offset
    m.group('Front stair %g %g'%(x,y))
    levels=(.109,2.36,BASE,7.11,9.54,11.96,SERVICE,16.28,ROOF)
    for s in SIDES:
        top=ROOF if s<0 else levels[-2]
        u=stair+s*2.647
        for v in (y-10.043,y-7.961):
            m.box(u,v,.109,.386,.392,.236,'concrete')
            m.box(u,v,.345,.149,.157,top-.345,'gun')
        for lo,hi in zip(levels[::2],levels[2::2]):
            if hi<=top:m.beam((u,y-10.04,lo+.19),(u,y-7.96,hi-.147),.098,.105,'steel')
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        q=(-1)**i
        v=y-(8.448 if q<0 else 9.537)
        a=stair-1.69*q; b=stair+1.69*q
        n=ceil((hi-lo)/.19)
        for j in range(n):
            m.box(a+q*(j+.5)*3.38/n,v,lo+(j+1)*(hi-lo)/n-.063,3.38/n+.014,.943,.063,'galv')
        for t in SIDES:
            w=v+t*.463
            m.beam((a,w,lo+.028),(b,w,hi-.091),.096,.148,'gun')
            rail(m,(a,w,lo+.133),(b,w,hi))
        edges='f'+('l' if q<0 else 'r')
        if hi not in (BASE,SERVICE,ROOF):edges+='b'
        deck(m,min(b,b+q*1.049),max(b,b+q*1.049),y-10.11,y-7.86,hi,edges)
        if hi==ROOF:guard(m,(b,y-10.11,hi),(b,y-8.999,hi))
    for z in [BASE,SERVICE,ROOF]:
        left=x-6.57; right=x+6.57
        deck(m,left,right,y-7.86,y-6.489,z,'lr' if z==ROOF else 'l' if x<0 else 'r')
        for a,b in [(left,stair-2.739),(stair-1.69,right)]:
            guard(m,(a,y-7.86,z),(b,y-7.86,z))
        for j in range(5):
            u=x+(j-2)*2.996
            m.beam((u,y-6.269,z-1.34),(u,y-7.73,z-.16),.157,.161,'gun')
            m.box(u,y-7.05,z-.314,.143,1.612,.174,'steel')
        if z==ROOF:
            m.box(x,y-6.453,z-.148,12.94,.094,.148,'steel')
            for s in SIDES:guard(m,(x+6.373*s,y-6.49,z),(x+6.373*s,y+6.373,z))
            guard(m,(x-6.373,y+6.373,z),(x+6.373,y+6.373,z))


def bridges(m):
    # Four open ends on the upper crosswalks meet a common north-south aisle.
    m.group('Bridge / furnace crosswalks')
    for y in [-17,0]:
        f=y-7.86; b=y-6.489
        for z in (BASE,SERVICE):
            deck(m,-1.93,1.93,f,b,z,'fb' if z==BASE else 'f' if y<0 else 'b')
            for v in [f,b]:m.box(0,v,z-.376,4.162,.135,.246,'gun')
            for s in SIDES:
                if z==SERVICE:
                    v=b if y<0 else f
                    guard(m,(s*.713,v,z),(s*1.93,v,z))
                m.beam((s*2.306,b+.433,z-1.468),(s*1.283,f+.124,z-.232),.165,.173,'gun')
    f=-23.489; b=-7.86
    deck(m,-.713,.713,f,b,SERVICE,'lr')
    for s in SIDES:
        u=s*.713
        m.box(u,(f+b)/2,SERVICE-.352,.174,b-f,.219,'gun')
        m.box(u,(f+b)/2,SERVICE-1.614,.176,b-f,.174,'gun')
        for i in range(10):
            z=SERVICE-(.31 if i%2 else 1.53)
            m.beam((u,f+i*(b-f)/10,z),(u,f+(i+1)*(b-f)/10,2*SERVICE-1.84-z),.122,.121,'steel')
        for v in (f,b):
            m.box(u,v,SERVICE-1.57,.187,.187,1.314,'gun')


def heaters(m):
    for y in (-17,0):
        for x in (-8.5,8.5):
            m.group('Furnace %.1f %.1f'%(x,y))
            undercroft(m,x,y)
            radiant_box(m,x,y)
            shoulder(m,x,y)
            flue(m,x,y)
            access(m,x,y)
    bridges(m)
