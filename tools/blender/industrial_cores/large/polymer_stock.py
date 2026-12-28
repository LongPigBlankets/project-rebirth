"""Open-air store props only. Dimensions in metres, no inventory or game goods."""
from yard import *


def skid(m,x,y,w,d):
    m.group('Store / weathered timber skids')
    for s in (-1,0,1):
        m.box(x,y+s*(d/2-.08),.11,w,.15,.033,'old')
        for t in (-1,0,1):
            m.box(x+t*(w/2-.09),y+s*(d/2-.08),.143,.151,.15,.109,'wood')
        m.box(x+s*(w/2-.09),y,.252,.165,d,.032,'oak')
    n=round(d/.18)
    for j in range(n):
        v=y+d*((j+.5)/n-.5)
        m.box(x,v,.284,w,d/n-.014,.036,m.vary('board'))
        for s in SIDES:
            m.cyl(x+s*(w/2-.09),v,.32,.011,.003,'gun',6)


def turned(m,x,y,z,profile,finish,n=12):
    mesh=m.m
    start=len(mesh.vertices)
    for radius,h in profile:
        mesh.vertices.extend((x+radius*cos(i*tau/n),y+radius*sin(i*tau/n),z+h) for i in range(n))
    for j in range(len(profile)-1):
        for i in range(n):
            a=start+j*n
            u,v=a+i,a+(i+1)%n
            mesh.face((u,v,v+n,u+n),finish[j] if isinstance(finish,list) else finish)
    mesh.face(tuple(start+i for i in reversed(range(n))),finish[0] if isinstance(finish,list) else finish)
    mesh.face(tuple(start+len(profile)*n-n+i for i in range(n)),finish[-1] if isinstance(finish,list) else finish)


def helmets(m):
    m.group(LOADS['H'])
    for i in range(6):
        for j in range(5):
            x,y=(i-2.5)*.364,(j-2)*.336
            k=m.vary('hatAmber' if i<4 else 'hatIvory')
            # Nested shells, a projecting sun peak, and the pressed crown rib.
            levels=m.rand.choice((3,4,4,4,5))
            for t in range(levels):
                z=.32+.099*t
                turned(m,x,y,z,[(.139,0),(.143,.014),(.134,.022),(.126,.093),(.108,.139),
                                (.073,.166),(.033,.174)] if t==levels-1 else
                                [(.139,0),(.143,.014),(.134,.022),(.126,.099)],k)
                turned(m,x+(.069 if i>2 else -.069),y,z,[(.103,0),(.103,.014)],k)
            m.beam((x-.097,y,z+.14),(x,y,z+.18),.027,.018,k)
            m.beam((x,y,z+.18),(x+.097,y,z+.14),.027,.018,k)


def bottles(m):
    m.group(LOADS['B'])
    for i in range(8):
        for j in range(6):
            x,y=(i-3.5)*.271,(j-2.5)*.269
            k=m.vary('bottleAqua')
            turned(m,x,y,.32,[(.105,0),(.125,.023),(.125,.109),(.119,.122),(.124,.132),
                               (.124,.259),(.119,.27),(.124,.28),(.124,.322),(.11,.37),
                               (.053,.43),(.047,.468),(.055,.468),(.055,.509)],
                   [k,k,k,k,'hatIvory',k,k,k,k,k,k,'capBlue','capBlue'])
    # A shallow returnable tray retains the bottles on the skid.
    for side in SIDES:
        m.box(1.098*side,0,.32,.033,1.69,.092,'capBlue')
        m.box(0,.828*side,.32,2.17,.034,.092,'capBlue')


def baskets(m):
    m.group(LOADS['N'])
    for x in (-.56,.56):
        for y in (-.42,.42):
            # Solid liner behind an open steel grid, so the small pellets stay inside.
            k='resinMilk' if x*y>0 else 'resinHoney'
            m.box(x,y,.32,1.02,.747,.456,'liner')
            m.box(x,y,.776,1.017,.744,.032,k)
            for side in SIDES:
                for z in (.32,.555,.787):
                    m.box(x+.513*side,y,z,.029,.774,.036,'galv')
                    m.box(x,y+.377*side,z,1.05,.029,.036,'galv')
                for i in range(9):
                    m.box(x+.516*side,y+(i-4)*.093,.32,.016,.016,.49,'steel')
                for i in range(11):
                    m.box(x+(i-5)*.10,y+.379*side,.32,.016,.016,.49,'steel')
            # Low-relief granular surface. Each facet represents a cluster of pellets.
            for i in range(23):
                for j in range(17):
                    u=(i-11)*.042+m.rand.uniform(-.007,.007)
                    v=(j-8)*.041+m.rand.uniform(-.007,.007)
                    turned(m,x+u,y+v,.802,[(.025,0),(.014,m.rand.uniform(.009,.026))],m.vary(k),5)


# The slab top is the zero datum for the 6 m uprights.
SLAB=.11
HEIGHT=6.
BANKS=(-3.25,3.05)
LEVELS=tuple(SLAB+.32+i*1.19 for i in range(5))
FIRST=11.5
PITCH=2.1
BAYS=8
SKID='Store / weathered timber skids'
LOADS={'H':'Store / hard hats','B':'Store / plastic bottles','N':'Store / lined nurdle baskets'}


def rack_bank(m,x,label):
    """Double-sided upright frames with diagonals across the rack depth only."""
    m.group('Store / '+label+' rack')
    outer=math.copysign(1,x)
    for j in range(BAYS+1):
        y=FIRST+j*PITCH
        for side in SIDES:
            u=x+side*1.18
            m.box(u,y,SLAB,.342,.264,.052,'gun')
            for t in SIDES:m.cyl(u+.124*t,y,SLAB+.052,.026,.036,'galv',6)
            m.box(u,y,SLAB+.052,.152,.128,HEIGHT-.087,'navy')
            for z in LEVELS:
                m.box(u,y,z-.187,.186,.146,.216,'china')
                for h in (-.139,-.028):
                    m.rod((u+side*.089,y,z+h),(u+side*.115,y,z+h),.023,'galv',6)
            m.box(u,y,SLAB+HEIGHT-.035,.17,.15,.035,'galv')
            if j in (0,BAYS):
                m.box(u,y,SLAB+.05,.215,.177,.61,'yellow')
                m.box(u,y,SLAB+.42,.219,.181,.103,'gun')
        for i,z in enumerate(LEVELS):
            m.box(x,y,z-.126,2.34,.076,.084,'steel')
            d=(-1)**(j+i)
            upper=LEVELS[i+1]-.082 if i+1<len(LEVELS) else SLAB+HEIGHT-.092
            m.beam((x-1.18*d,y,z-.092),(x+1.18*d,y,upper),.054,.055,'galv')
        m.box(x,y,SLAB+HEIGHT-.092,2.36,.095,.083,'navy')
        if j==BAYS:continue
        v=y+PITCH*.5
        for z in LEVELS:
            # Two beams and cross-bearers support each pallet. Low rear stops
            # leave the aisle side open for loading.
            for side in SIDES:
                u=x+side*1.113
                m.box(u,v,z-.157,.125,PITCH,.157,'navy')
                m.box(u,v,z-.028,.139,PITCH,.028,'steel')
                for t in SIDES:
                    m.box(u,v+t*.918,z-.153,.143,.108,.144,'ochre')
            for t in (-.82,0,.82):
                m.box(x,v+t,z-.086,2.15,.127,.086,'galv')
            m.box(x+outer*1.255,v,z+.092,.061,PITCH,.091,'steel')
        if j in (0,3,7):
            # Stability bracing on the outside face, clear of the pallets.
            u=x+outer*1.285
            for t in SIDES:
                m.beam((u,v-t*1.023,LEVELS[0]),(u,v+t*1.023,LEVELS[-1]+.09),.081,.068,'steel')


def yard_stock(m):
    for x,label in zip(BANKS,('west','east')):
        rack_bank(m,x,label)
        m.group('Store / paint and protection')
        for s in SIDES:
            m.box(x+s*1.425,19.9,.112,.065,16.8,.006,'ochre')
        for i in range(9):
            m.box(x,FIRST+i*PITCH,.112,2.9,.065,.006,'ochre')
        for y in (11.19,28.61):
            for s in SIDES:
                u=x+s*1.18
                m.cyl(u,y,.11,.144,.125,'iron')
                m.cyl(u,y,.235,.107,1.01,'yellow')
                for z in (.73,1.05):m.cyl(u,y,z,.109,.092,'gun')

    # Author only one copy of each load. Linked meshes keep the source small.
    skid(m,0,0,2.35,1.8)
    helmets(m)
    bottles(m)
    baskets(m)


def fill_racks(sc):
    # Keep mixed loads visible from the ends and from above.
    rows=(('NB.HNBBH','HHNB.BNH','BNHHN.BH','B.HBNHHN','HBNHB.NB'),
          ('BHN.HBNB','HNBHNB.H','NB.HBNHN','BNHB.NBH','NHBHNBH.'))
    templates={k:sc.objects[name] for k,name in LOADS.items()}
    templates['P']=sc.objects[SKID]
    used=set()
    for x,bank in zip(BANKS,rows):
        assert len(bank)==len(LEVELS)
        for z,row in zip(LEVELS,bank):
            assert len(row)==BAYS
            for j,k in enumerate(row):
                if k=='.':continue
                for key in ('P',k):
                    ob=templates[key]
                    if key in used:
                        ob=ob.copy()
                        sc.collection.objects.link(ob)
                    used.add(key)
                    ob.location=(x,FIRST+(j+.5)*PITCH,z-SLAB)
    assert used==templates.keys()
    bpy.context.view_layer.update()


def verify_stock(objects):
    banks=[objects['Store / '+side+' rack'] for side in ('west','east')]
    for bank in banks:
        low,high=min(v[2] for v in bank.bound_box),max(v[2] for v in bank.bound_box)
        assert abs(low-SLAB)<.0001 and abs(high-low-HEIGHT)<.0001
    clear=min(p[0] for p in banks[1].bound_box)-max(p[0] for p in banks[0].bound_box)
    assert clear>=3.45
    skids={tuple(o.location) for o in objects if o.name.startswith(SKID)}
    loads=[o for o in objects if o.name.startswith(tuple(LOADS.values()))]
    assert len(skids)==len(loads) and {tuple(o.location) for o in loads}==skids
    for ob in loads:
        x,y,z=ob.location
        assert min(abs(y-FIRST-(j+.5)*PITCH) for j in range(BAYS))<.0001
        assert min(abs(x-u) for u in BANKS)<.0001
        assert min(abs(z+SLAB-h) for h in LEVELS)<.0001
        assert max(abs(v[1]) for v in ob.bound_box)<.94
        assert max(abs(v[0]) for v in ob.bound_box)<1.21
        assert max(v[2] for v in ob.bound_box)+z<min(SLAB+HEIGHT,z+SLAB+1.19-.16)
        assert abs(min(v[2] for v in ob.bound_box)-.32)<.0001
    counts={name.split(' / ')[1]:sum(o.name.startswith(name) for o in loads) for name in LOADS.values()}
    assert min(counts.values())>0 and len(loads)==70
    return dict(banks=len(banks),height_m=HEIGHT,levels=len(LEVELS),aisle_m=round(clear,3),pallets=counts)
