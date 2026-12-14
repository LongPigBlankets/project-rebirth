"""Weathered paving and fired clay for the industrial ruins, in metres."""
from math import sin, cos, tau, pi, hypot
from random import Random

from ruined_warehouses import F, STONE, IRON, EDGE, PLANK, RUST, beam, turn

CLAY = ('914730','9F5034','98482F','A55436','89452F','AD583C','924930')
SLABS = ('8D8476','908679','91897B','8A8277','998E7F','877E71')
DUST = ('5E574A','6C604F','766857','796955','837362')


def pantiles(m,x0,x1,end,profile,broken=False):
    """Courses run from the eaves to the ridge. A rolled side laps a shallow pan."""
    rng=Random(int((x0+9)*70+end*23))
    rows=max(2,round(abs(end)/.36))
    cols=round((x1-x0)/.33)
    dx=(x1-x0)/cols
    for j in range(rows):
        outer=end*(1-j/rows)
        inner=end*(1-(j+1)/rows)
        loss=rng.choice((0,0,1,1,2)) if broken else 0
        if broken and cols>11: loss+=round((1-j/rows)*2)
        count=cols-loss
        if m.far:
            m.slab(x0,x0+count*dx,min(inner,outer),max(inner,outer),profile,.086,CLAY[j%5])
            continue
        m.slab(x0,x0+count*dx,min(inner,outer),max(inner,outer),
               lambda x,y:profile(x,y)-.035,.095,PLANK)
        if not m.near:
            # Preserve the fluting at mid range without drawing individual lips.
            m.slab(x0,x0+count*dx,min(inner,outer),max(inner,outer),profile,.06,CLAY[j%5])
            continue
        for i in range(count):
            a=x0+i*dx
            hue=rng.choice(CLAY)
            if broken and i==count-1 and j%4==1: continue
            lip=outer+(.042 if end>0 else -.042)+rng.uniform(-.012,.012)
            if broken and i==count-1: lip+=(inner-outer)*rng.uniform(.03,.55)
            top=inner+(.008 if end<0 else -.008)
            # Distinct rounded roll, then a wider valley, with a dark, thin clay edge.
            arc=((0,.024),(.13,.107),(.32,.112),(.51,.026),(.74,-.006),(1,.024))
            def edge(y,dz):
                return [(a+t*dx,y,profile(a+t*dx,y)+dz+h) for t,h in arc]
            bottom=edge(lip,.055)
            head=edge(top,0)
            for k in range(5):
                p,q=bottom[k:k+2]
                panel=[p,q,head[k+1],head[k]]
                # Dark oxidised channels and lighter, abraded crests keep the
                # pantile profile legible when sunlight is along the slope.
                tint=('76402B','C87B52',hue,hue,'693529')[k]
                m.poly(panel if end<0 else panel[::-1],tint)
                skirt=[(p[0],p[1],p[2]-.044),(q[0],q[1],q[2]-.044),q,p]
                m.poly(skirt if end<0 else skirt[::-1],'673728')
    if not m.near and not m.far:
        for i in range(cols-(2 if broken else 0)):
            x=x0+(i+.25)*dx
            beam(m,(x,0,profile(x,0)+.036),(x,end,profile(x,end)+.036),.062,'B76343')


def ridge(m,x0,x1,z):
    n=round((x1-x0)/.46) if m.near else 5
    for i in range(n):
        a=x0+i*(x1-x0)/n
        b=a+(x1-x0)/n+.03
        m.post((a,0,z),(b,0,z),.175,CLAY[(i*2)%7],tip=.15,sides=10 if m.near else 5)


def fracture(m,x,y,z,r,angle,rng):
    """A tapering dogleg crack with one branch."""
    u,v=cos(angle)*r,sin(angle)*r
    def p(t,k): return (x+t*u-k*v,y+t*v+k*u,z)
    prev=None
    for t,off in [(-.88,.04),(-.43,-.07),(-.17,.09),(.26,rng.uniform(-.2,0)),(.66,.08),(.89,-.03)]:
        w=.031*(1-abs(t))
        left,right=p(t,off+w),p(t,off-w)
        if prev: m.poly([prev[0],prev[1],right,left],'423C34')
        prev=(left,right)
    m.poly([p(-.17,.09),p(-.14,.075),p(-.33,.56)],'51493E')


def paving(m,x,y,w,d,damage=0,court=False,compact=False):
    """Old pours, with spalled corners, fine joints and patches of worn-through soil."""
    z=.116 if court else F
    seed=int(341+w*57+d*913+x*17)
    rng=Random(seed)
    if not court:
        m.box(x,y,0,w,d,z-.022,'665E53')
        if compact and not m.near:
            m.box(x,y,z-.022,w,d,.022,SLABS[0])
            return
    # Slightly different joint runs between strips. A continuous sub-base keeps
    # floor-mounted equipment at its original datum.
    cols=max(3,round(w/3.15))
    rows=max(3,round(d/3.6))
    def breaks(n,origin,span):
        return [origin+span*((i+(rng.uniform(-.22,.22) if 0<i<n else 0))/n-.5) for i in range(n+1)]
    ys=breaks(rows,y,d)
    xs=breaks(cols,x,w)
    for j in range(rows):
        if j and j%3==0: xs=breaks(cols,x,w)
        for i in range(cols):
            a,b=xs[i]+.014,xs[i+1]-.014
            c,e=ys[j]+.014,ys[j+1]-.014
            u,v=(a+b)/2,(c+e)/2
            worn=.06+.08*damage
            if court:
                t=(v-y)/d+.5
                worn+=.48*max(0,1-t*4)+.21*abs(sin(.38*u+.18*v))**4
                if abs(u-x)<3: worn*=.42
                if rng.random()<worn*.46: continue
            r=min(b-a,e-c)
            cuts=[r*(.017+.59*worn*rng.random()**2) for k in range(4)]
            if rng.random()<worn+.13: cuts[rng.randrange(4)]=r*rng.uniform(.29,.63)
            l,f,g,h=cuts
            outline=[(a+l,c),(b-f,c),(b,c+f*.72),(b,e-g),(b-g*.77,e),(a+h,e),(a,e-h*.86),(a,c+l*.79)]
            color=rng.choice(SLABS)
            if court and m.far:
                m.poly([(s,t,z) for s,t in outline],color)
            elif court or m.near:
                m.solid([[(s,t,alt) for s,t in outline] for alt in (.04 if court else z-.023,z)],
                        STONE,color)
            else:
                m.poly([(s,t,z) for s,t in outline],color)
            if m.near:
                detail=Random(seed+101*i+307*j)
                if detail.random()<.49+worn:
                    fracture(m,u,v,z+.005,r*.52,detail.random()*tau,detail)
                if detail.random()<worn+.34:
                    m.poly([(a+l,c,z+.003),(a+l+.34,c+.14,z+.003),
                            (a+.17,c+l+.28,z+.003),(a,c+l*.79,z+.003)],detail.choice(DUST))


def yard(m,foundry,level):
    x,y,w,d=(7,-7,30,22) if foundry else (0,-8,28,44)
    paving(m,x,y,w,d,level,True)


def yard_wear(m,foundry,level):
    """Eroded aprons, track marks, patches of grass and gravel. No raised obstacles."""
    rng=Random(71 if foundry else 96)
    x,y,w,d=(7,-7,30,22) if foundry else (0,-8,28,44)
    z=.126
    # Continuous wear along traffic paths and pockets by collapsed walls.
    for i in range(17):
        u=x+(.5 if i%2 else -.5)*(w-4.6) if i<9 else x+rng.uniform(-.38,.38)*w
        v=y+(rng.uniform(-.4,.4) if i<9 else rng.uniform(-.429,.355))*d
        size=rng.uniform(.65,1.54)+level*.19
        for j in range(7 if m.near else 3):
            a,b=u+rng.uniform(-.65,.65),v+rng.uniform(-.65,.65)
            r=size*(1-.069*j)
            col=rng.choice(DUST if j<3 else ('656341','66613E','79734A'))
            m.poly([(a+cos(k*tau/9)*r*rng.uniform(.48,1.14),b+sin(k*tau/9)*r*rng.uniform(.39,1),
                     z+j*.003) for k in range(9)],col)
        if m.far: continue
        for j in range(23 if m.near else 6):
            angle=rng.uniform(0,tau)
            a,b=u+cos(angle)*size*rng.random(),v+sin(angle)*size*rng.random()
            if j%3==0:
                start=len(m.vertices)
                m.box(a,b,z,.14+rng.random()*.22,.14,.067,rng.choice((STONE,EDGE,IRON)))
                turn(m,start,a,b,angle)
            else:
                for dx,dy in ((.14,0),(0,.13)):
                    m.poly([(a-dx,b-dy,z),(a+dx,b+dy,z),(a+.11,b+.07,z+rng.uniform(.21,.51))],
                           rng.choice(('858043','616326','4E562B')))
    if m.far: return
    for sign in [-1,1]:
        for j in range(int(d/.85)-2):
            t=y-d/2+1+j*.85
            u=x+sign*1.55+1.07*sin(t*.138)
            if rng.random()>.23:
                m.poly([(u-.16,t,.124),(u+.18,t,.124),(u+.27,t+.87,.124),(u-.12,t+.87,.124)],'756958')
            if level<2 and rng.random()>.39:
                u=x+sign*5.54
                m.poly([(u,t,.126),(u+.17,t,.126),(u+.15,t+.85,.126),(u+.015,t+.66,.126)],'BA9147')
