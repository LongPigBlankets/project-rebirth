"""Small-scale temperate vegetation for ruins, in metres. Use with civic_mesh.export."""
from functools import partial
from math import sin, cos, tau, ceil
from random import Random
from mathutils import Vector

# Tints multiply the map's deciduous leaf atlas. Keep both sun- and shade-grown sprays.
IVY = ('F2FFCE','C1DAB8','ACC5A7','E6EEB0','D9E6AF')
MEADOW = ('62692C','97963D','A4A04D','B6AA5A','8F863B','C3A65D')
BARK = '675438'


def spray(m,root,axis,side,slot,tint):
    """A leaf spray runs from its petiole towards the tip of the branch."""
    p=Vector(root)
    tip=p+Vector(axis)
    w=Vector(side)*.5
    m.poly([tuple(a) for a in (p-w,p+w,tip+w,tip-w)],f'leaf_{slot}_{tint}')


def creeper(m,path,spread,seed,extent):
    """Tapered woody stem with overlapping, outward-turned leaves on either side."""
    rng=Random(seed)
    pts=list(map(Vector,path))
    length=sum((b-a).length for a,b in zip(pts,pts[1:]))
    count=max(2,ceil(length/(.22 if m.near else .58 if not m.far else .89)))
    d=0
    interval=length/count
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        v=b-a
        n=v.length
        t=v/n
        if not m.far:
            r=min(.058,spread*.049)*(1-.62*j/len(path))
            m.post(a,b,r,BARK,tip=.88*r,sides=5 if m.near else 3)
        # Most of the colonies spread across the masonry, even where the
        # parent stem is horizontal. Rotate some tips out from the wall.
        if abs(a.y)>3.4 and abs(t.y)<.72:
            normal=Vector((0,1 if a.y>0 else -1,0))
        elif abs(a.x)>9.7 and abs(t.x)<.85:
            normal=Vector((1 if a.x>0 else -1,0,0))
        elif abs(t.z)>.57:
            normal=Vector((0,-1,0))
        else:
            normal=Vector((0,0,1))
        tangent=t.cross(normal).normalized()
        while d<n:
            pos=a+t*d
            phase=(j+d/n)/(len(path)-1)
            cycle=phase*length
            lobe=1+.22*sin(cycle*3+seed)+.18*sin(cycle*5.1)
            width=spread*(1-.48*phase**2)*rng.uniform(.84,1.29)*lobe
            for sign in (-1,1,0) if not m.far else (-1,1):
                span=width*rng.uniform(.49,1.08)
                lean=sign*rng.uniform(.47,1.12) if sign else rng.uniform(-.4,.4)
                axis=(lean*tangent+t*rng.uniform(-.45,.94))*span
                axis+=normal*rng.uniform(.04,.39)
                if not sign: axis=t*(width*.82)+normal*.14
                axis.z-=.17*span
                # Keep the stem perpendicular to its leaves and vary the spray
                # width without skewing individual leaf shapes.
                side=axis.cross(normal).normalized()*min(span*1.4,axis.length*1.24)
                # Flatten outward-facing sprays against the lot edge and keep
                # emerging leaves above soil. Preserve their length along the wall.
                for k,(lo,hi) in enumerate(((-extent[0],extent[0]),(-extent[1],extent[1]),(.015,1e3))):
                    half=abs(side[k])*.5
                    neg=half-min(0,axis[k])
                    pos_span=half+max(0,axis[k])
                    scale=min(1,(pos[k]-lo)/max(.001,neg),(hi-pos[k])/max(.001,pos_span))
                    axis[k]*=scale
                    side[k]*=scale
                spray(m,pos,axis,side,rng.choice([0,2,3,4,5,6,7]),rng.choice(IVY))
            d+=interval
        d-=n


def thicket(m,x,y,z,r,h,seed):
    rng=Random(seed)
    for j in range(38 if m.near else 18 if not m.far else 9):
        angle=j*2.4
        u,v=cos(angle),sin(angle)
        reach=r*rng.uniform(.22,.78)
        axis=(u*reach,v*reach,h*rng.uniform(.28,1.12))
        spray(m,(x+.19*u*r,y+.19*v*r,z+.15*h*(j%2)),axis,(-v*r,u*r,.08),rng.choice([0,1,4,5,6,7,8]),rng.choice(IVY))


def sapling(m,x,y,z,h,seed):
    """A young birch with an irregular, open crown and pale forked trunk."""
    rng=Random(seed)
    def pt(t): return Vector((x+.095*h*sin(2.91*t)*t,y+.08*h*t*t,z+h*t))
    for j in range(5):
        a,b=pt(j/5),pt((j+1)/5)
        m.post(a,b,h*(.021-.0036*j),'BCB7A2' if j<3 else BARK,tip=h*(.0174-.0036*j),sides=6 if m.near else 3)
        if m.near and j<3:
            m.post(a.lerp(b,.46),a.lerp(b,.52),h*(.021-.0036*j),'655C48',sides=5)
    for j in range(11):
        t=.3+.055*j
        a=pt(t)
        theta=j*2.41+seed
        u,v=cos(theta),sin(theta)
        branch=Vector((u,v,0))*h*.33*(1-t*t)
        b=a+branch+Vector((0,0,h*.16))
        c=b+branch*.24+Vector((0,0,h*.11))
        m.post(a,b,h*.0085,BARK,tip=h*.004,sides=4)
        m.post(b,c,h*.004,BARK,tip=.005,sides=3)
        for i in range(8 if m.near else 5 if not m.far else 3):
            angle=theta+2.4*i
            r=rng.uniform(.124,.205)*h
            s,q=cos(angle),sin(angle)
            spray(m,a.lerp(c,rng.uniform(.49,1)),(s*r*.69,q*r*.69,r*(1+.41*sin(i))),
                  (-q*r*1.41,s*r*1.41,.12*r),rng.choice((4,5,6,7)),'FFFFC0')


def meadow(m,x,y,z,rx,ry,h,seed):
    """Irregular moss islands, arching tufts, straw seedheads and tiny wildflowers."""
    rng=Random(seed)
    # Creeping roots follow cracks in different directions. Break up patch
    # outlines at all distances, including the bare side of a roof vent.
    n=26 if m.near else 14
    def radius(t):
        return .68+.23*sin(t*3+seed)+.11*sin(t*7+2*seed)+.06*cos(t*12)
    dirt=Random(seed+351)
    for j in range(3):
        curve=[]
        for i in range(n):
            t=(i+.2*j)*tau/n
            r=radius(t)*dirt.uniform(.81,1.08)*(1-j*.21)
            curve.append((x+rx*r*cos(t),y+ry*r*sin(t),z+.015+j*.011+seed*.0003))
        m.poly(curve,'grass_'+dirt.choice(('CDD9AD','F9F0C1','D4DEBB','B9C398')))
    if not m.far:
        for j in range(48 if m.near else 17):
            t=j*2.41
            r=radius(t)*dirt.uniform(.84,1.21)
            w=min(.75,rx*.64)
            spray(m,(x+rx*r*cos(t),y+ry*r*sin(t),z+.029),
                  (w*.46*cos(t),w*.43*sin(t),h*(.59+.34*sin(5*t))),
                  (w*sin(t),-w*cos(t),.038),4+j%4,'FEFB99')
    if m.far:
        for j in range(4):
            t=j*2.41
            spray(m,(x+rx*.48*cos(t),y+ry*.44*sin(t),z+.02),(.05,.13,h),
                  (.65*rx,.05,.02),4,'FFFF9F')
        return
    # Place the main tufts identically at both detail levels.
    for i in range(26 if m.near else 10):
        t=i*2.4
        r=.96*rng.random()**.5
        a,b=x+rx*r*cos(t),y+ry*r*sin(t)
        height=h*rng.uniform(.74,1.64)
        blade=Random(seed*173+i)
        for j in range(10 if m.near else 5):
            theta=j*2.4
            dx,dy=cos(theta),sin(theta)
            w=blade.uniform(.016,.044) if m.near else .055
            rise=height*blade.uniform(.54,1)
            lean=rise*blade.uniform(.19,.76)
            tip=(a+dx*lean+.065,b+dy*lean,z+rise)
            p=(a-dy*w,b+dx*w,z)
            q=(a+dy*w,b-dx*w,z)
            mid=(a+dx*lean*.34+.025-dy*w*.5,b+dy*lean*.34+dx*w*.5,z+rise*.7)
            m.poly([p,q,mid],blade.choice(MEADOW[:4]))
            m.poly([q,tip,mid],blade.choice(MEADOW))
        if m.near and i%2==0:
            v=z+height*1.12
            m.poly([(a-.016,b,z),(a+.016,b,z),(a+.147,b,v)],'DDC177')
            m.poly([(a+.12,b,v-.08),(a+.21,b,v+.077),(a+.15,b,v+.019)],'E3C27B')
            for k in range(3):
                u=a+.17+.06*cos(k*2.1)
                m.poly([(u-.049,b,v),(u+.054,b-.02,v),(u,b+.01,v+.08)],'F2E9BC' if seed%3 else 'D98B8B')


def trail(m,path,width,seed):
    # A second layer of shoots spilling over a ledge, with prominent folded
    # heart-shaped leaves and lighter new growth along the edge.
    rng=Random(seed)
    points=list(map(Vector,path))
    for a,b in zip(points,points[1:]):
        n=max(1,round((b-a).length/(.18 if m.near else .41 if not m.far else .7)))
        for j in range(n):
            p=a.lerp(b,j/n)
            r=min(width*rng.uniform(.65,1.22),p.z*.5)
            side=Vector((r,0,r*.16*sin(j)))
            axis=Vector((r*rng.uniform(-.6,.6),-.16,-r*rng.uniform(.5,1.24)))
            spray(m,p,axis,side,4+j%4,rng.choice(IVY))
            if not m.near: continue
            for t in range(3):
                angle=rng.uniform(-1.22,1.22)
                scale=rng.uniform(.049,.123)
                mid=p+axis*rng.uniform(.16,.78)+side*rng.uniform(-.36,.36)
                mid.y-=.085
                u=Vector((cos(angle),0,sin(angle)))*scale
                v=Vector((-sin(angle),.13,cos(angle)))*scale
                m.poly([tuple(pt) for pt in (mid-v*1.36,mid+u,mid+u*.58+v*.72,
                        mid+v*.45,mid-u*.58+v*.72,mid-u)],rng.choice(('46632A','57742E','768933','374F20','92A93A')))


def draw(m,items):
    for fn,args in items: fn(m,*args)


class Growth:
    """Batch by material use and location so each LOD stays within its mesh budget."""
    def __init__(self,w,d):
        self.extent=(w-.012,d-.012)
        self.groups={}
        self.seed=28

    def add(self,group,fn,*args):
        self.groups.setdefault(group,[]).append((fn,args))
        self.seed+=1

    def vine(self,width,*path,group='Vines'):
        self.add(group,creeper,path,width,self.seed,self.extent)

    def ledge(self,width,*path,group='Ledges'):
        self.vine(width,*path,group=group)

    def hanging(self,x,y,z,length,width,group='Ledges'):
        # The long shoots overlap at their crowns, then split into broken tips.
        for j,f in enumerate((.49,1,.66)):
            u=x+(j-1)*width*.76
            a=.23*width*sin(self.seed)
            path=[(u,y,z),(u+a,y-.11,z-.28*length*f),
                  (u-a,y-.15,z-.69*length*f),(u+2*a,y-.14,z-length*f)]
            self.vine(width*(1 if j==1 else .77),*path,group=group)
            if j==1 and abs(x)+width*1.6<self.extent[0] and y>-.99*self.extent[1]+.39:
                self.add(group,trail,path,width*.68,self.seed)

    def beds(self,*spots,group='Meadow',fn=meadow):
        for spot in spots: self.add(group,fn,*spot,self.seed%89)

    def shrubs(self,*spots):
        for x,y,z,r in spots: self.add('Understory',thicket,x,y,z,r,r*(1+.26*sin(self.seed)),self.seed)

    def trees(self,*spots,group='Birches'):
        for spot in spots: self.add(group,sapling,*spot,self.seed)

    def layers(self):
        return [(name,partial(draw,items=items)) for name,items in self.groups.items()]
