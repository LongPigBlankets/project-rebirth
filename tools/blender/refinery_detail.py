"""Close detail for the process equipment, loading area and surviving plinths."""
from math import cos, sin, tau, pi
from random import Random
from mathutils import Vector
from factory_ruins import F, beam

BLUE, INK, GOLD = '1762AC', '173D66', 'FFBC23'
METAL, LIGHT, DEEP, SOOT = 'metal_C7D4E3', 'metal_F0F5FA', 'metal_637788', '27313A'
WHITE, SLAB, GLASS = 'F2F2ED', 'B4AFA8', '325565'
RUST, OXIDE = '7D462A','AA6436'


def tubing(m,points,r):
    """Round off the square elbows and follow each bend with one welded tube."""
    if not m.near:
        for a,b in zip(points,points[1:]):
            m.post(a,b,r,METAL,sides=6)
        return
    path=list(map(Vector,points))
    centers=[path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        reach=min((a-b).length*.42,(c-b).length*.42,r*1.74)
        p=b+(a-b).normalized()*reach
        q=b+(c-b).normalized()*reach
        for t in (0,.25,.5,.75,1):
            centers.append(p*(1-t)**2+2*t*(1-t)*b+q*t*t)
    centers.append(path[-1])
    rings=[]
    axis=(centers[1]-centers[0]).orthogonal().normalized()
    for i,center in enumerate(centers):
        tangent=(centers[min(len(centers)-1,i+1)]-centers[max(i-1,0)]).normalized()
        axis=(axis-tangent*axis.dot(tangent)).normalized()
        other=tangent.cross(axis)
        rings.append([tuple(center+r*(axis*cos(tau*j/10)+other*sin(tau*j/10))) for j in range(10)])
    m.solid(rings,METAL,DEEP)
    for a,b in zip(path,path[1:]):
        distance=(b-a).length
        if distance<r*5: continue
        for t in (.19,.81):
            p=a.lerp(b,t)
            m.post(p,p+(b-a).normalized()*.087,r*1.13,DEEP,sides=10)


def rim(m,x,y,z,r,thickness,color,n=28):
    for i in range(n):
        a=tau*i/n
        b=tau*(i+1)/n
        m.poly([(x+w*cos(t),y+w*sin(t),z) for w,t in
                [(r,a),(r,b),(r-thickness,b),(r-thickness,a)]],color)


def tank_trim(m,x,ruptured,heavy):
    """A plate-built roof, seams, hatch, access ladder and scalded tear."""
    y=-15.6
    r=4.32
    h=4.3 if heavy else 8.7
    center=-1.74 if x<-20 else -.94
    width=(.72 if x<-20 else 1.04) if heavy else .69
    def p(t,d,z): return (x+d*cos(t),y+d*sin(t),z)
    if m.far:
        for j in range(8):
            a=j*tau/8
            if not ruptured or cos(a-center)<cos(width+.08):
                beam(m,p(a,.43,h+1.09),p(a,r-.12,h+.83),.046,DEEP)
        return
    for i in range(16):
        t=i*tau/16
        lost=ruptured and cos(t-center)>cos(width+.11)
        # Lapped upright seams stop below the missing steel.
        beam(m,p(t,r+.004,.78),p(t,r+.004,h*.56),.022,'A69987')
        if lost: continue
        beam(m,p(t,r+.01,h*.56+.45),p(t,r+.01,h+.8),.023,'A69987')
        beam(m,p(t,.51,h+1.095),p(t,r-.05,h+.826),.036,DEEP)
    if not heavy:
        rim(m,x,y,h+1.406,.5,.092,LIGHT,20)
        for a in (0,pi):
            m.box(x+.3*cos(a),y,h+1.4,.092,.089,.19,DEEP)
        m.box(x,y,h+1.56,.69,.092,.07,INK)
    a=-2.77 if x<-20 else .43
    for side in (-1,1):
        beam(m,p(a+side*.071,r+.29,.67),p(a+side*.071,r+.29,h+.85),.061,GOLD)
    if not m.near: return
    for i in range(int((h+.24)/.36)):
        z=.85+.36*i
        beam(m,p(a-.071,r+.29,z),p(a+.071,r+.29,z),.044,DEEP)
        if i%5==0: beam(m,p(a,r-.1,z),p(a,r+.34,z),.059,RUST)
    for i in range(24):
        t=tau*i/24
        m.post(p(t,r+.154,.75),p(t,r+.154,.93),.068,DEEP,sides=6)


def folded_sheet(m,section,span,x,y,belt,heavy):
    """Anchor torn flaps to actual points on the curled roof and wall."""
    rng=Random(710+int(-x)*9+int(heavy))
    # Stagger the missing gores and vary how deeply each one hangs into
    # the tank. The bends stay on the same silhouette at all distances.
    ranges=((.17,.34),(.35,.47),(.62,.78)) if x<-20 else (
        ((.12,.29),(.43,.49),(.51,.63),(.66,.8)) if heavy else
        ((.13,.26),(.27,.34),(.38,.51),(.69,.76)))
    for j,(start,end) in enumerate(ranges):
        a=Vector(section(round(start*span))[1][-1])
        b=Vector(section(round(end*span))[1][-1])
        lean=Vector((rng.uniform(-.48,.39),rng.uniform(-.51,.32),0))
        def fold(p,t):
            d=Vector((p.x-x,p.y-y,0)).normalized()
            return Vector((p.x,p.y,belt+.21+(p.z-belt-.21)*t))+lean*(1-t)+d*.47
        c=fold(a,rng.uniform(.31,.7))
        d=fold(b,rng.uniform(.39,.65))
        e=fold(a.lerp(b,.16),rng.uniform(.02,.4))
        f=fold(b.lerp(a,.27),rng.uniform(.04,.35))
        m.poly([a,b,d,c],['6F6257','73645A',DEEP,'A69987'][j])
        m.poly([c,d,f,e],['443F3D',RUST,'A69987',DEEP][j])
        if not m.far:
            beam(m,a,c,.043,RUST)
            beam(m,c,e,.039,DEEP)
            beam(m,e,f,.027,OXIDE)
    # One folded roof support remains snagged at the lower lip.
    i=round(span*(.77 if x<-20 else .29))
    a=Vector(section(i)[1][-1])
    b=Vector(section(i+round(.16*span))[0][-1])
    joint=a.lerp(b,.59)+Vector((.13,-.06,-.56))
    beam(m,a,joint,.084,DEEP)
    beam(m,joint,b,.077,RUST)
    if not m.near: return
    for i in range(3,span-2,2):
        a=Vector(section(i)[0][-1])
        b=Vector(section(i+1)[0][-1])
        d=Vector((a.x-x,a.y-y,0)).normalized()
        c=a+d*.41-Vector((0,0,rng.uniform(.21,.73)))
        tip=b+d*.69-Vector((.09,0,rng.uniform(.51,.96)))
        m.poly([a,c,b],RUST if i%3 else SOOT)
        m.poly([c,tip,b],OXIDE if i%5==0 else '73645A')


def plant_trim(m,heavy):
    """Gussets, pipe shoes, flanges and a pair of insulated vessels."""
    if m.far:
        for x in (14.24,16.59):
            m.post((x,.26,.55),(x,.26,2.2 if heavy else 3.94),.83,METAL,sides=8)
        return
    for x in (-11,11):
        for y in (2.8,8.8):
            m.box(x,y,1.64,1.08,1.08,.14,DEEP)
            for side in (-1,1):
                m.box(x+side*.36,y,1.79,.12,.85,4.65,INK)
                beam(m,(x,y,5.17),(x+side*1.26,y,6.56),.12,BLUE)
    for j in range(3 if heavy else 5):
        y=3.63+j*1.06
        z=9.34+.32*(j%2)
        for x in (-9.09,-4.57,4.57,9.09):
            if heavy and j==2 and x>0: continue
            m.post((x-.13,y,z),(x+.13,y,z),.522,DEEP,sides=12)
            if m.near:
                m.post((x-.027,y,z),(x+.027,y,z),.533,RUST,sides=12)
                for k in range(6):
                    a=tau*k/6
                    u,v=y+.468*cos(a),z+.468*sin(a)
                    m.post((x-.163,u,v),(x+.163,u,v),.036,LIGHT,sides=5)
    for x in (-27.9,-19,-10.9):
        for y in (-5.7,4.5,14.7):
            m.box(x,y,1.38,1.03,1,.13,DEEP)
            for side in (-1,1):
                beam(m,(x,y,2.32),(x,y+side*1.13,3.53),.119,INK)
    for i,x in enumerate((14.24,16.59)):
        y=.26
        h=1.93 if heavy and i else 3.55
        m.post((x,y,.55),(x,y,h),.82,METAL,sides=16)
        m.post((x,y,h),(x,y,h+.47),.82,LIGHT,tip=.41,sides=16)
        m.post((x,y,h+.47),(x,y,h+.59),.42,DEEP,sides=14)
        for z in (.54,1.19,h-.27):
            m.post((x,y,z),(x,y,z+.11),.876,DEEP,sides=16)
        tubing(m,[(x,y,h+.55),(x,y,h+.96),(x,2.82,h+.96)],.139)


def weathered_bases(m):
    """Torn tank skirts, bolted downplates and separate fallen pipe runs."""
    for i,(x,y,r) in enumerate([(-24.6,-15.6,4.32),(-15.04,-15.6,4.32),(-18,2,2),(-24,11,1.5)]):
        z=F+.52
        rim(m,x,y,z+.025,r,.28,RUST,36 if m.near else 18)
        n=44 if m.near else 24 if not m.far else 14
        def pt(k):
            t=k*tau/n
            h=.14+max(0,sin(4*t+i)+.43*cos(13*t))*(.92 if i!=1 else 1.42)
            return (x+r*cos(t),y+r*sin(t),z),(x+(r-.32*h)*cos(t),y+(r-.32*h)*sin(t),z+h)
        for j in range(n):
            a=j*tau/n
            if sin(4*a+i)<-.18: continue
            p,q=pt(j)
            u,v=pt(j+1)
            m.poly([p,u,v,q],'73645A' if j%5 else WHITE)
            if not m.far: beam(m,q,v,.053,RUST)
            if m.near:
                xx,yy=x+(r+.16)*cos(a),y+(r+.16)*sin(a)
                m.post((xx,yy,F+.32),(xx,yy,z+.17),.094,DEEP,sides=6)
        if i<2:
            for j in range(4):
                t=tau*j/4+i
                beam(m,(x+.47*cos(t),y+.47*sin(t),z+.026),
                     (x+(r-.26)*cos(t),y+(r-.26)*sin(t),z+.05),.043,DEEP)
            m.post((x,y,z),(x,y,z+.33),.55,DEEP,end=SOOT,sides=12)
    for i,x in enumerate((-24.6,-15.04)):
        for j in range(5 if m.near else 3):
            t=.57+j*1.64+i
            a,b=t-.32,t+.39
            def at(r,angle,z): return (x+r*cos(angle),-15.6+r*sin(angle),z)
            m.poly([at(1.14,a,.83),at(3.82,a,.91),at(3.54,b,1.03+.55*sin(j)**2),
                    at(1.4,b,.86)],'73645A' if j%2 else DEEP)
            beam(m,at(.91,a,.89),at(3.74,a,.96),.076,RUST)
    for x in (11,17,23,29):
        for y in (2,10,19):
            m.box(x,y,F+.83,1.05,1.02,.115,DEEP)
            if not m.far:
                for s in (-1,1):
                    m.box(x+s*.24,y,F+.89,.14,.72,.79+.54*sin(x+y),RUST)
                    for d in (-.36,.36):
                        m.box(x+s*.42,y+d,F+.92,.094,.094,.184,METAL)
    for j in range(3):
        x=-13.1-1.38*j
        tubing(m,[(x,12,.36),(x-.42,9,.5),(x+.64,5,.9),(x+.66,4.22,.62)],.22)
        beam(m,(15+j*2,-16.65,.78),(22+j,-11.55,1.15+.45*j),.127,DEEP)


def yard(m,level):
    """Flush road repairs, rain in cracks and interrupted faded markings."""
    rng=Random(47)
    if level==2:
        # Only fragments of asphalt remain in the clear vehicle corridor.
        for j in range(10):
            y=-21.32+j*4.71
            w=4.86+.44*sin(12*j)
            ring=[(-w,y-1.62),(-2,y-2.23),(w-.38,y-1.82),(w,y+.82),
                  (w-1.29,y+2.13),(1.2,y+1.65),(-2.77,y+2.18),(-w,y+.97)]
            m.poly([(a,b,F+.008) for a,b in ring],'77746E')
            if j%3: m.box((1 if j%2 else -1)*4.31,y,F+.009,.16,1.78,.01,'AD9766')
    if m.far:
        for x,y in ((-2.21,-17.36),(2.16,3.42),(-1.32,11.52)):
            m.poly([(x+1.19*cos(tau*i/9),y+.51*sin(tau*i/9),F+.05) for i in range(9)],'554A3D')
        return
    for j in range(7):
        y=-20+j*6.62
        for s in (-1,1):
            x=s*5.49
            m.box(x,y,F+.047,.57,1.19,.021,SOOT)
            if m.near:
                for i in range(8): m.box(x,y-.51+i*.145,F+.069,.57,.043,.014,DEEP)
                if level!=2:
                    for i in range(10):
                        v=y+rng.uniform(-2.88,2.88)
                        m.box(s*4.37,v,F+.044,.23,rng.uniform(.05,.32),.006,'585858')
    for j,(x,y,r) in enumerate([(-2.21,-17.36,1.44),(2.16,3.42,1.21),(-1.32,11.52,1.73),
                                (9.7,-20.45,1.26),(22.11,-18.43,1.61)]):
        n=22 if m.near else 12
        edge=[]
        for i in range(n):
            a=i*tau/n
            k=r*(.78+.13*cos(3*a+j)+rng.uniform(-.14,.13))
            edge.append((k*cos(a),k*sin(a)*.55))
        for k,h,c in [(1.19,.05,'554A3D'),(1,.054,'465153')]:
            m.poly([(x+u*k,y+v*k,F+h) for u,v in edge],c)
