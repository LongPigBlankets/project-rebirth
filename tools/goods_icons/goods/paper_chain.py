"""Sawmill and paper goods. HUD silhouettes share the standard Rebirth print rig."""
import random
from math import cos, sin, pi, tau
from mathutils import Matrix, Vector


def build_woodchips():
    e = MarketGoods('woodchips', 34)
    rng = random.Random(8340)
    supply_paint(e,'sapwood','bb541b','ffae38','ffdf8b')
    supply_paint(e,'heartwood','743317','df7722','ffb13e')
    supply_paint(e,'pine','d18b38','ffcf69','fff3bd')
    supply_paint(e,'bark','46251c','8a391b','c56c28')
    # A shallow heap with its crest behind centre and a longer spill in front.
    def mound(x,y,z):
        return Vector((x,1.12*y+.20*(z-.55),.876*z*(1.17-.14*z)))
    e.loft('chip bed',[[mound(r*cos(i*tau/48),r*sin(i*tau/48),z) for i in range(48)]
                       for r,z in ((.97,0),(.64,.418),(.22,.927),(.04,1.107))],'bark',1)
    # Lay the split flakes across the sloping face, changing the fibre direction
    # at each chip. Two saw-toothed ends and a lighter strand break up the grain.
    for j in range(13):
        r = 1 - .076*j
        count = max(5,round(60*r))
        for i in range(count):
            a = tau*(i+rng.random()*.66)/count
            c = mound(r*cos(a),r*sin(a),j*.095 + rng.uniform(.05,.129))
            u = Vector((-sin(a),cos(a),0))
            v = Vector((-.721*cos(a),-.721*sin(a),.693))
            axis = u.cross(v)
            t = rng.uniform(-1.47,1.47)
            length = rng.uniform(.168,.311)
            width = rng.uniform(.049,.098)
            along = (u*cos(t)+v*sin(t))*length
            across = (v*cos(t)-u*sin(t))*width
            def point(x,y,z):
                return c + along*x + across*y + axis*z
            tone = rng.choice(['heartwood','bark','heartwood'] if cos(a)>.52 else
                              ['sapwood','pine','sapwood','heartwood','heartwood','bark'])
            ends = [[rng.uniform(.33,.57) for n in range(5)] for edge in range(2)]
            profile = [(-ends[0][n],n/4-.5) for n in range(5)]
            profile += [(ends[1][n],n/4-.5) for n in reversed(range(5))]
            e.loft('split flake',[[point(x,y,z) for x,y in profile] for z in (-.036,.008)],tone,1)
            if rng.random()<.59:
                stripe = 'sapwood' if tone=='heartwood' else 'pine' if tone=='sapwood' else 'heartwood'
                y = rng.uniform(-.34,.32)
                e.loft('fibre',[[point(x,y+dy,z) for x,dy in [(-.394,0),(.33,.08),(-.12,.122)]]
                                for z in (.007,.011)],stripe,1)
    # A light scatter of fragments spilled towards the viewer.
    for j in range(32):
        x = rng.uniform(-.82,.84)
        y = -(1.54-.95*x*x) + rng.uniform(-.055,.31)
        if j>=24:
            y -= .325
        a = rng.uniform(-1.27,1.27)
        l,w = rng.uniform(.076,.154),rng.uniform(.024,.052)
        profile = [(-1,-.68),(.62,-1),(.98,-.33),(.69,.16),(.87,.72),(-.87,1)]
        e.loft('spill',[[(x+l*u*cos(a)-w*v*sin(a),y+l*u*sin(a)+w*v*cos(a),z)
                         for u,v in profile] for z in (0,.031)],rng.choice(['sapwood','pine','heartwood']),1)
    info = e.done('A low mound of fine, freshly split woodchips')
    info['revision'] = 'woodchips_v3'
    return info


def build_paper():
    e = MarketGoods('paper', 89)
    supply_paint(e, 'stationery', 'a7bfd4', 'faf5e9', 'fffaf0')
    supply_paint(e, 'edge tint', '557593', '86a7c4', 'b7ccdf')
    supply_paint(e, 'printing', '102640')
    w = 105/297
    for i,(x,y,angle) in enumerate([(-.129,.046,.287),(-.022,.028,.158),(.137,-.038,-.175)]):
        before = set(e.k.col.objects)
        label = i+1
        corner = .19 if i==2 else .006
        outline = [(-w,-.5),(w-corner,-.5),(w,-.5+corner),(w,.5),(-w,.5)]
        e.loft('A4', [[(a,b,z) for a,b in outline] for z in (0,.006)], 'edge tint', label)
        e.loft('page', [[(a+.012 if a<0 else a,b+.012 if b<0 else b,z) for a,b in outline]
                        for z in (.006,.007)],'stationery',label)
        if i==2:
            # Turned-up corner, bent around the diagonal.
            strips = []
            for j in range(10):
                t = j/9
                u = .5*corner*(1-t)+.001
                reach = .5*corner+.07*sin(t*pi/2)
                center = Vector((w-reach,-.5+reach,.007+.038*sin(pi*t)))
                strips.append([center+Vector((dx,dx,dz)) for dx,dz in
                               [(-u,0),(u,0),(u,.005),(-u,.005)]])
            e.loft('fold',strips,'edge tint',4)
            bars = [(.0,.36,.275,.054)]
            for top in (.227,-.073):
                for j,length in enumerate((.55,.514,.469)):
                    bars.append((-.275+length/2,top-j*.078,length,.044))
            for xbar,ybar,length,h in bars:
                e.block('printed bar',(xbar,ybar,.0085),(length,h,.003),'printing',label)
        e.layout(before,(x,y,i*.008),angle)
    return e.done('Three fanned A4 pages with printed bars and a folded corner',[1,2,3,4])


def build_cardboard():
    e = MarketGoods('cardboard', 22, 19)
    supply_paint(e,'kraft','7b361a','bf6526','e99d49')
    supply_paint(e,'liner','9b4b1b','e68e37','ffbc65')
    supply_paint(e,'flute','d97b25','f5ad4e','ffcd73')
    supply_paint(e,'underlay','351f1b','692d18','813315')
    supply_paint(e,'strap','172f1b','295931','326431')
    supply_paint(e,'piping','dfbd65','ffdf96','fff4ad')
    # Five double-faced sheets. The fluting goes through the depth of each sheet.
    h = .313
    for j in range(5):
        z = h*j
        i = j+1
        front = -.68+.014*sin(j*1.9)
        e.block('bottom liner',(0,0,z+.024),(1.8,1.36,.048),'kraft',i)
        e.block('cut edge',(0,front,z+.024),(1.80,.027,.045),'liner',i)
        e.block('cut backing',(0,front+.08,z+h/2),(1.78,.018,h-.078),'underlay',i)
        e.block('side liner',(.887,0,z+h/2),(.026,1.35,h-.07),'kraft',i)
        n = 44 if e.small else 134
        loops=[]
        for q in range(n+1):
            x = 1.8*q/n-.9
            mid = z+h/2-.097*cos(tau*q*5.25/n)
            loops.append([(x,y,mid+dz) for y,dz in
                          [(front-.012,-.017),(.677,-.017),(.677,.017),(front-.012,.017)]])
        wave = e.loft('corrugation',loops,'kraft',i)
        wave.data.materials.append(e.mat('flute'))
        for f in wave.data.polygons:
            if f.normal.y<-.98:
                f.material_index = 1
        # Lift just the upper liner at the exposed left edge.
        if j==4:
            e.block('exposed backing',(-.691,-.487,z+h-.026),(.414,.32,.038),'kraft',i)
            e.loft('peeled liner', [[(x,-.68,z+h+t),(x,.68,z+h),
                      (x,.68,z+h-.037),(x,-.68,z+h+t-.037)] for x,t in
                      [(-.90,.006),(-.76,.137),(-.68,.151),(-.604,.122),
                       (-.55,.035),(-.50,0),(.90,0)]],'liner',i)
        else:
            e.block('top liner',(0,0,z+h-.022),(1.8,1.36,.044),'liner',i)
    # The diagonal band continues around the right side and back under the bundle.
    for shift,width,tone in [(0,.276,'strap'),(-.12,.014,'piping')]:
        x = .186+shift
        y = -.312+shift*1.423
        top = h*5+.017+(.006 if shift else 0)
        a = width/2
        if shift==0:
            for side in ('right','back'):
                def point(d,t,z):
                    if side=='right':
                        return (.905+t,y+d*1.423,z)
                    return (x+d,.685+t,z)
                e.loft('band return', [[point(-a,0,z),point(a,0,z),point(a,.016,z),point(-a,.016,z)]
                                       for z in (-.012,top)],tone,6)
        else:
            e.block('stripe',(.923,y,top/2),(.006,.021,top),'piping',6)
        for z in (-.012,top):
            e.loft('binding', [[(u,v,z+dz) for u,v in
                   [(.921,y-1.423*a),(.921,y+1.423*a),(x+a,.703),(x-a,.703)]]
                   for dz in (-.009,.009)],tone,6)
    return e.done('Five corrugated kraft sheets held by a green strap',[1,2,3,4,5,6])
