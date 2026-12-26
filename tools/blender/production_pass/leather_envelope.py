from envelope import *

def side_wall(m,side):
    """Build the piers, spandrels and lintels around empty openings."""
    old=m.g==1
    x=side*5.395
    mat='stone' if old else 'brick'
    def fill(left,right,lo=.11,hi=3.955):
        wall(m,x,(left+right)/2,lo,right-left,hi-lo,mat,True)
    if not old and side>0:
        windows=[(-1.756,.87,2.928,2.586,4,2),(1.054,1.52,1.354,1.751,3,3)]
    else:
        windows=[(.129,1.576,1.864,1.378,4,3)]
    end=-2.29 if old else -3.695
    for u,z,w,h,nx,nz in windows:
        l,r=u-w/2,u+w/2
        fill(end,l)
        fill(l,r,.11,z-.081)
        fill(l,r,z+h+.136)
        glazing(m,side,u,z,w,h,nx,nz,old)
        end=r
    fill(end,2.40)


# Thin slate noses throw a real shadow, as on the ruined bungalow. Cross-gable
# valleys cut the courses diagonally. Coordinates u along eave, v uphill.
def slate_roof(m):
    m.group('Lapped slate')
    rng=random.Random(2512)
    w=5.786
    ridge=.344
    h=2.273
    drip=4.113
    run=3.775
    def course(length,start,end,depth,world,clip):
        def face(points,thickness,edge,top):
            if len(points)<3:return
            area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(points,points[1:]+points[:1]))
            if abs(area)<.0002:return
            if area<0:points.reverse()
            m.m.solid([[(x,y,z-thickness) for x,y,z in points],points],edge,top)
        def cut(corners):
            if not clip:return corners
            pts=[]
            for p,q in zip(corners,corners[1:]+corners[:1]):
                a,b=clip(*p),clip(*q)
                if a>=0:pts.append(p)
                if a*b<0:
                    pts.append(tuple(v+(z-v)*a/(a-b) for v,z in zip(p,q)))
            return pts
        base=cut([(start,0),(end,0),(end,depth),(start,depth)])
        face([world(u,v,-.016) for u,v in base],.122,'old','292827')
        count=round(hypot(depth,h)/.283)
        step=depth/count
        for row in range(count):
            a=row*step
            b=min(depth,(row+1)*step+.026)
            for i in range(ceil(length/.283)+1):
                u=start+.283*(i-.5*(row%2))
                left=max(start,u+.007);right=min(end,u+.276)
                if right-left<.041:continue
                eave=a+rng.uniform(-.012,.006)
                # Small clipped lower corners and irregular exposed edges.
                shape=cut([(left,eave+.016),(left+.014,eave),(right-.016,eave),
                           (right,eave+.014),(right,b),(left,b)])
                rise=rng.uniform(.041,.068)
                top=[world(u,v,.006+rise*(b-v)/(b-eave)) for u,v in shape]
                face(top,.044,'303035',rng.choice(SLATES))
    for side in (-1,1):
        # Central gable faces the vats. The rear ridge crosses both wings.
        course(4.38,-4.024,ridge,w,lambda u,v,z:(side*(w-v),u,drip+v*h/w+z),
               lambda u,v:ridge-u-(w-v)*run/w)
        course(w,0,w,run,lambda u,v,z:(side*u,ridge-run+v,drip+v*h/run+z),
               lambda u,v:u-w*(1-v/run))
        course(w,0,w,2.405,lambda u,v,z:(side*u,ridge+2.405-v,drip+v*h/2.405+z),None)
    m.group('Valleys and ridge caps')
    for side in (-1,1):
        m.beam((side*w,ridge-run,drip+.036),(0,ridge,drip+h+.036),.093,.053,'gun')
        for start,end in [((side*w,ridge-run,drip),(side*w,ridge,drip+h)),
                          ((side*w,ridge,drip+h),(side*w,ridge+2.405,drip))]:
            m.beam(start,end,.128,.138,'oak')
        m.box(5.456*side,-.34,3.871,.155,6.272,.159,'oak')
        for j in range(30):
            y=ridge-run+(j+.5)*(run+2.405)/30
            H=h*(1-abs(y-ridge)/(run if y<ridge else 2.405))
            m.box(5.395*side,y,3.928,.159,.197,H+.075,m.vary('wood'))
            if j%3==1:m.box(5.487*side,y,3.962,.062,.038,H+.039,'oak')
        # The front valleys discharge beside the end posts.
        x=5.699*side
        m.cyl(x,-3.45,3.81,.083,.222,'gun',16,.146)
        m.roundpipe([(x,-3.45,3.859),(x,-3.45,.417),(x,-3.802,.217)],.064,'gun')
        for z in [.91,2.749,3.549]:
            m.cyl(x,-3.45,z,.077,.05,'steel')
            m.rod((x,-3.45,z),(5.393*side,-3.634,z),.021,'iron')
    def cap(start,end,n):
        d=(Vector(end)-Vector(start))/n
        for i in range(n):
            p=Vector(start)+i*d
            m.rod(p,p+d*1.007,.137,rng.choice(SLATES),12,.123)
            m.rod(p,p+d*.061,.142,'373536',12)
    cap((-w,ridge,6.395),(w,ridge,6.395),29)
    cap((0,-4.025,6.395),(0,ridge,6.395),11)
    # The rear gutter falls towards the existing side downpipes.
    for a in [-1,1]:
        m.rod((0,2.757,4.089),(a*5.735,2.757,4.053),.088,'gun')
    for x in (-5.699,5.699):
        m.rod((x,2.757,4.053),(x,2.66,3.966),.075,'gun')
    m.rot(-3.718,.658,6.194,.84,.868,.062,'gun',(-atan2(h,2.405),0,0))
    m.box(-3.718,.601,6.309,.69,.69,.115,'gun')
    m.box(0,-4.042,6.248,.24,.13,.213,'oak',.033)

def felt_roof(m):
    """Mineral felt with sealed laps draining to the gutter on the south face."""
    rng=random.Random(381)
    m.group('Mineral felt')
    slope=.21/6.62
    def plane(x,y,w,d,offset,t,k):
        m.rot(x,y,4.193+(y+.671)*slope+offset,w,d,t,k,(math.atan(slope),0,0))
    for i in range(12):
        x=(i-5.5)*.95
        plane(x,-.665,.953,6.635,0,.061,rng.choice(FELT))
        if i:
            plane(x-.475,-.665,.041,6.632,.032,.009,'383637')
            plane(x-.454,-.665,.015,6.632,.038,.01,'615C57')
    # Felt upstands along the sides, a high-side starter strip and a drip skirt.
    for y,depth in ((1.994,1.307),(-3.76,.443)):
        plane(0,y,11.49,depth,.035,.015,'454548')
        plane(0,y-depth/2,11.49,.052,.043,.012,'332E2E')
        plane(0,y-depth/2+.04,11.49,.03,.043,.012,'736B64')
    for side in [-1,1]:
        plane(side*5.557,-.667,.198,6.641,.049,.029,'383637')
        for y in [-3.48,-1.45,.58,2.09]:
            plane(side*5.716,y,.248,.074,.206,.018,'steel')
    m.group('Patched felt and vent curbs')
    for x,y,w,d in [(-2.333,-.714,.97,.97),(3.527,-1.27,1.302,1.355)]:
        plane(x,y,w+.32,d+.32,.046,.028,'2D2B29')
        plane(x,y,w+.245,d+.245,.061,.024,'414042')
        plane(x,y,w,d,.092,.089,'gun')
        for i in [-1,1]:
            plane(x+i*(w/2-.013),y,.058,d,.14,.035,'galv')
            for j in [-1,1]:
                m.cyl(x+i*(w/2-.013),y+j*(d/2-.084),4.32+(y+j*(d/2-.084)+.671)*slope,.023,.048,'steel',8)
    for x,y,w,d in [(-3.989,-2.672,.62,.92),(1.128,.684,.81,.529)]:
        plane(x,y,w+.052,d+.052,.032,.008,'33302F')
        plane(x,y,w,d,.037,.006,'414042')
    for j in range(9):
        x=(j-4)*1.302
        m.box(x,-4.049,3.921,.044,.098,.276,'gun')
        for z in [3.97,4.129]:m.rod((x,-4.126,z),(x,-4.081,z),.019,'steel',7)
