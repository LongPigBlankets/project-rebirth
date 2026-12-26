from metal_bay_kit import *
from metals_launder import courses, FALL, HALF
ANGLE=(.34,-1,.77)
DETAIL=[('receiving',(9.86,0,.67),(-.53,-1,.65),16.8),('ladle_furnace',(-6,-10,6),(.36,-1,.38),20)]
MOTION='Burden conveyor, guided ladle and converter tapping'
END=8.
HEAD=1.52-(20-END)*FALL
RIM=.28
LEVEL=-.19

def track(m,x,y,z,length):
    m.group('Rail car / %g'%x)
    for i in range(length):
        m.box(x,y+i+.5-length*.5,z,6.29,.27,.114,'gun')
    for s in SIDES:
        u=x+2.56*s
        for h,w,d,k in [(.111,.41,.09,'gun'),(.20,.14,.19,'steel'),(.39,.203,.065,'inox')]:
            m.box(u,y,z+h,w,length,d,k)
        for v in [y-length/2+.3,y+length/2-.3]:m.box(u,v,z+.45,.51,.61,.62,'yellow')
        for q in SIDES:
            for a in [1.66,2.84]:
                v=y+q*a
                m.rod((u-.22,v,z+.94),(u+.221,v,z+.94),.49,'iron',32)
                m.rod((u-.28,v,z+.94),(u+.28,v,z+.94),.29,'steel',32)
                m.rod((u-.33,v,z+.94),(u+.33,v,z+.94),.128,'gun',8)
            m.box(u,y+q*2.25,z+1.15,.83,2.42,.363,'gun',.076)
    m.box(x,y,z+1.51,7.47,7.58,.483,'gun',.38)
    m.box(x,y,z+1.99,7.63,7.66,.125,'steel',.423)
    for s in SIDES:
        for i in range(-6,7):m.rot(x+i*.51,y+s*3.796,z+1.739,.221,.023,.47,'gantry',(0,.38,0))

def well(m):
    m.group('Rail well / open concrete sides')
    base=RIM-5.15-2.115
    m.box(8,0,base-.31,12,20,.31,'concrete')
    for s in SIDES:
        m.box(8+s*5.84,0,base,.32,20,.144-base,'concrete')
        m.box(8,s*9.84,base,11.36,.32,.144-base,'concrete')
        rail(m,(2,s*9.8,.14),(14,s*9.8,.14))
        for q in SIDES:
            u=8+5.84*s
            rail(m,(u,q*9.82,.145),(u,q*(.914 if s>0 else 0),.145))
            for j in range(7):
                m.box(u-s*.213,q*(.41+j*1.4),base,.125,.29,-base,'gun')
            m.box(8+s*6.23,q*5,.111,.111,9.22,.012,'yellow')
    cage(m,4.21,9.55,base,.12)
    track(m,8,0,base,17)
    m.group('Receiving ladle')
    pot(m,8,0,RIM-5.15,3.63,5.15,LEVEL)
    m.group('Gravity feed / refractory continuation')
    courses(m,[(20,0),(END,0)],[1.52,HEAD])
    for u in [19.29,16.39,14.84]:
        low=.35 if u>16 else .11
        top=1.52-(20-u)*FALL-.445
        m.box(u,0,low,.36,1.22,top-low-.118,'gun')
        m.box(u,0,top-.118,.58,1.32,.118,'steel')
    for s in SIDES:
        m.beam((14.87,s*.568,.606),(9.29,s*.568,HEAD-.287),.138,.125,'gun')
        m.beam((15.9,s*.568,1.21),(8.28,s*.568,HEAD-.147),.18,.16,'iron')
        for j in range(6):
            u=9.55+j*.92
            m.box(u,s*.555,HEAD-.234+(u-8)*.039,.119,.17,.286,'steel')
    m.group('Molten stream / receiving')
    palette['pour']='FF8124'
    bs=material('pour').node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(1,.085,.003,1)
    bs.inputs['Emission Strength'].default_value=6
    # Flush at the lip, contract gradually into a free stream over the well.
    m.m.solid([[(x+dx*q,(HALF-.031)*f*r,z) for q,r in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for x,z,dx,f in [(8.003,HEAD,.003,1),(7.938,HEAD-.036,.064,1),(7.774,HEAD-.14,.149,.986),
                        (7.585,HEAD-.388,.09,.91),(7.396,HEAD-.803,.078,.82),(7.225,LEVEL-.044,.064,.76)]],'pour')
    for j in range(3):
        m.ring(7.225,0,LEVEL+.025,.335+j*.237,.023,'ember',n=36)

def build(m):
    well(m)
    track(m,-6,-10,.11,33)
    m.group('Ladle furnace')
    pot(m,-6,-10,2.225,3.63,4.45,6.31)
    for j in range(3):
        x=-6+(j-1)*1.57
        y=-10.38 if j!=1 else -8.96
        m.group('Regulator %d'%j)
        stand(m,x,-5,.83,8.71)
        m.cyl(x,-5,8.71,.298,1.11,'silver')
        m.box(x,(y-5)*.5,9.44,.783,-5-y,.7,'iron',.059)
        m.box(x,(y-5)*.5,9.78,.86,-5-y,.205,'copper')
        m.cyl(x,y,6.42,.464,4.29,'graphite',36)
        for z in [6.46,6.71,7.21,9.47,10.04]:
            m.cyl(x,y,z,.519,.12,'oxide' if z<9 else 'copper',36)
        m.cyl(x,y,6.29,.376,.22,'molten',32)
        m.roundpipe([(x,-5,9.9),(x,-4.11,10.64),(x,-3.35,10.23),(x,-3.35,.11)],.186,'rubber')
        m.box(x,-3.35,.11,.88,.87,.62,'steel')
    m.group('Feed cabinet')
    for i in range(2):
        m.box(-11.57,-5+i*1.76,.11,1.61,1.69,2.46,'mill',.09)
        panel(m,-11.57,-5.84+i*1.76,1,.97,1.19)
    gantry(m,2.16,-1.1,6.65)
    from metal_blast import dedicated
    dedicated(m)
    for x in [6,12]:bin_set(m,x,23.91,5.84,6.8)
    m.group('Flux charging belt')
    m.box(9,23.91,.68,12,2,.741,'gun')
    for x in [-10.67,-1.24]:
        m.box(x,-10,.11,.17,34,.01,'yellow')
    for v in [-16,-10,-3]:
        pump(m,-11.86,v,'mill',1.1)
    rack(m,-17.11,-15,23,n=3)
    converter(m)
    relining(m)

def check(sc):
    # Check real surface vertices, not just nominal pipe-centre markers.
    verts=[v.co for v in sc.objects['Gravity feed / refractory continuation'].data.vertices]
    for x,z in [(20,1.52),(8,HEAD)]:
        for s in SIDES:assert min((p-Vector((x,s*(HALF-.031),z))).length for p in verts)<.00001
    potverts=[v.co for v in sc.objects['Receiving ladle'].data.vertices]
    lip=max(p.z for p in potverts)
    # Bound the entire rim crossing, including long edges with both endpoints outside.
    low=min(p.z for p in verts if 10.6<p.x<12.4)
    for edge in sc.objects['Gravity feed / refractory continuation'].data.edges:
        a,b=[verts[j] for j in edge.vertices]
        for limit in [10.6,12.4]:
            if min(a.x,b.x)<limit<max(a.x,b.x):
                low=min(low,a.lerp(b,(limit-a.x)/(b.x-a.x)).z)
    assert low-lip>.26
    flow=[v.co for v in sc.objects['Molten stream / receiving'].data.vertices]
    assert min(v.z for v in flow)<LEVEL and max(v.z for v in flow)>=HEAD-.00001
    assert max(hypot(v.x-8,v.y) for v in flow)<2.5
    return dict(spout_m=HEAD,rim_m=lip,clearance_m=low-lip,pool_m=LEVEL,drop_m=1.52-HEAD)

DETAIL.append(('converter',(5.5,15.7,13.2),(.71,-1,.36),45))

def converter(m):
    # The lance carriage lives beyond the bridge travel limit.
    x,y=5.65,15.7
    m.group('Blow stand / tilting vessel')
    m.box(x,y,.11,11.72,9.14,.29,'concrete')
    for s in SIDES:
        u=x+4.99*s
        m.box(s*14,9.21,11.29,.61,.61,.82,'gantry')
        m.box(s*14,8.82,11.46,.51,.22,.46,'rubber')
        for v in (y-1.36,y+1.36):
            stand(m,u,v,.86,6.4)
            m.beam((u,v,1.21),(u,2*y-v,6),.26,.26,'steel')
        m.box(u,y,6.35,1.28,4.25,.5,'iron')
        m.box(u,y,6.85,1.14,2.32,1.2,'mill',.09)
        m.rod((x+s*3.36,y,7.86),(x+s*5.93,y,7.86),.78,'steel',40)
        m.rod((u-.53,y,7.86),(u+.53,y,7.86),1.08,'gun',40)
        m.rod((u+s*.92,y,7.86),(u+s*1.2,y,7.86),.86,'ochre',32)
        m.box(u,y+2.25,6.41,1.32,2.5,.45,'steel')
        drive(m,u,y+2.25,7.42,'mill',1.66,.64)
    for z,r,t,h,k in [(1.3,2.51,3.69,2.67,'ironScale'),(3.97,3.69,3.69,5.68,'kiln'),(9.65,3.69,2.23,2.45,'burner')]:
        m.cyl(x,y,z,r,h,k,64,t)
    for z in (4,6.87,8.8,9.66):collar(m,x,y,z,3.8,'iron',.22,32)
    for i in range(24):
        a=tau*i/24
        m.rot(x+3.73*cos(a),y+3.73*sin(a),7.86,.33,.21,1.77,'gun',(0,0,a))
        m.rot(x+2.09*cos(a),y+2.09*sin(a),12.18,.37,.52,.17,m.vary('fireclay'),(0,0,a))
    m.cyl(x,y,12.11,1.92,.09,'pool',48)
    m.group('Water jacket / lance guide')
    for s in SIDES:
        u=x+s*4.15
        for v in [y-3.88,y+3.88]:
            stand(m,u,v,.54,18.84)
        m.box(u,y,18.41,.52,8.46,.43,'mill')
        m.box(x,y+s*3.88,18.43,8.81,.46,.43,'mill')
        m.beam((u,y+3.88,11),(u,y-3.88,18.5),.24,.24,'mill')
        m.box(x+s*1.05,y,18.45,.38,8.12,.41,'gun')
    m.cyl(x,y,13.25,3.11,3.73,'gun',48,1.76)
    for i in range(14):
        m.ring(x,y,13.32+i*.266,3.08-.096*i,.136,'steel',n=48)
    m.cyl(x,y,16.98,1.79,1.03,'iron')
    m.cyl(x,y,12.06,.215,13.49,'inox',32)
    for u in [x-1.04,x+1.04]:
        m.box(u,y,18.83,.28,.31,8.05,'mill')
        m.beam((u,y+2.71,18.75),(u,y,23.78),.17,.19,'steel')
    for z in (19.18,24.41,26.67):m.box(x,y,z,2.55,.63,.36,'gantry')
    deck(m,x-4.49,x+4.49,y-4.19,y-2.86,18.82,'fblr')
    cage(m,x+3.91,y-4.26,.11,18.82)
    for j,k in enumerate(('galv','copper','steel')):
        v=y+(j-1)*.36
        m.roundpipe([(x,v,25.41),(x,v,26.04),(x+2.84+j*.41,v,26.04),(x+2.84+j*.41,v,18.21),
                     (12.94+j*.41,v,18.21),(12.94+j*.41,v,.11)],.135,k,.55)
    m.group('Converter gas hood and dust drop')
    u=-2.78
    frame(m,u-2.18,u+2.18,y-2.19,y+2.19,[6,10.08])
    m.cyl(u,y,.11,.68,4,'iron')
    m.cyl(u,y,4.11,.67,4.91,'gun',48,2.25)
    m.cyl(u,y,9.02,2.25,7.71,'mill',48)
    for z in (9.05,13.1,16.66):collar(m,u,y,z,2.35,'iron',.18,24)
    m.roundpipe([(x,y,17.28),(u,y,17.28),(u,y,16.51)],.85,'galv',1.34)
    m.roundpipe([(u,y,14.76),(u,21.34,14.76),(u,21.34,.11)],.55,'blast',1.38)
    m.group('Metered flux elevator')
    m.box(9,20.81,.68,1.39,5.61,1.25,'mill')
    m.box(9,19.16,.67,1.43,1.63,15.06,'mill')
    for z in range(2,16):m.box(9,19.16,z,1.56,1.77,.097,'steel')
    m.beam((9,19.16,15.29),(6.56,16.84,12.13),.93,.78,'gun')

def relining(m):
    m.group('Ladle drying and burner stand')
    x,y=6,-18
    m.cyl(x,y,.11,4.1,.32,'concrete',48)
    m.cyl(x,y,.43,2.45,3.86,'kiln',48,3.29)
    for z in (.68,2.36,2.92,4.24):collar(m,x,y,z,2.48+z*.22,'iron',.16,24)
    for i in range(36):
        a=i*tau/36
        m.rot(x+3*cos(a),y+3*sin(a),4.35,.57,.5,.29,m.vary('fireclay'),(0,0,a))
    m.cyl(x,y,4.31,2.76,.02,'slag',48)
    for i in SIDES:
        m.rod((x+2.76*i,y,2.68),(x+3.78*i,y,2.68),.49,'steel')
    m.cyl(x,y,4.79,3.49,.83,'blast',48,2.62)
    for z,r in [(4.78,3.5),(5.56,2.77)]:collar(m,x,y,z,r,'gun')
    m.cyl(x,y,5.61,.82,.82,'gun')
    m.cyl(x+5.24,y,.11,.63,7.08,'mill')
    for z in (1.2,4.39,5.9,6.81):collar(m,x+5.24,y,z,.77,'steel')
    m.box(x+2.92,y,5.72,5.46,.72,.67,'gantry')
    m.beam((x+1,y,6.32),(x+5.24,y,7),.21,.26,'ochre')
    for i,k in enumerate(('galv','burner')):
        v=y-.75-.71*i
        m.roundpipe([(x+5.24,v,.11),(x+5.24,v,7.54),(x+i*.47,v,7.54),(x+i*.47,y,7.54),(x+i*.47,y,6.23)],.214-.09*i,k,.56)
    for j in range(2):
        u=4.04+j*5.44
        m.group('Scrap skips %d'%j)
        m.box(u,-25.63,.11,4.84,3.77,1.89,'mill',.15)
        for s in SIDES:
            m.box(u,-25.63+s*1.89,1.91,5,.15,.19,'iron')
            for a in range(-2,3):m.box(u+a*1.07,-25.63+s*1.88,.24,.129,.181,1.71,'steel')
        for i in range(75):
            a,b=m.rand.uniform(-1.95,1.95),m.rand.uniform(-1.49,1.49)
            m.rot(u+a,-25.63+b,2.07+.53*(1-max(abs(a)*.51,abs(b)*.67)),.81,.26,.38,m.vary(['iron','steel','burner','gun'][i%4]),(i,2*i,3*i))
