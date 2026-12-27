"""Tyre stock and the three process icons from the recipe review."""
import math


def build_tyre():
    e = MarketGoods('tyre', 7, 36)
    for key, colours in {
        'rubber':'202e3d 435669 6a8094', 'cut':'0d1927 132132 29394b',
        'tread':'27384a 617285 a5b2bb', 'bead':'526379 99aab7 e6e0cb',
        'liner':'0d1720 182535 253346',
    }.items():
        supply_paint(e,key,*colours.split())

    if e.small:
        supply_paint(e,'rubber','323943')
        supply_paint(e,'tread','48525e')
        supply_paint(e,'bead','626e7b')

    # The cross section is revolved around the axle. Export lying flat for
    # stacking, but stand the icon on its tread to expose the empty bore.
    def point(a,r,y):
        u,v = r*math.cos(a),r*math.sin(a)
        return (u,-v,.33+y) if e.small else (u,1.52*y,1.01+v)

    def revolve(name,profile,tones,label,host=False):
        n = 36 if e.small else 120
        vertices = [point(math.tau*i/n,r,y) for r,y in profile for i in range(n)]
        faces = []
        for j in range(len(profile)):
            a,b = j*n,((j+1)%len(profile))*n
            for i in range(n):
                q = (i+1)%n
                faces.append((a+i,b+i,b+q,a+q))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        ob = e.part(e.k.obj(name,mesh,e.mat(tones[0])),label,host)
        for tone in tones[1:]:
            mesh.materials.append(e.mat(tone))
        for f in mesh.polygons:
            f.material_index = (f.index//n)%len(tones)
            f.use_smooth = True
        return ob

    profile = [(.58,-.227),(.592,-.251),(.627,-.273),(.73,-.316),(.845,-.323),
               (.912,-.294),(.949,-.24),(.949,.24),(.912,.294),(.845,.323),
               (.73,.316),(.627,.273),(.592,.251),(.58,.227)]
    revolve('carcass',profile,['bead','rubber','rubber','rubber','rubber','rubber','cut',
                              'rubber','rubber','rubber','rubber','rubber','bead','liner'],1,True)
    if e.small:
        # Subtle moulded rings on the upper sidewall of the ground and deck prop.
        supply_paint(e,'raised','45505b')
        for r in (.79,.844):
            revolve('sidewall rib',[(r-.013,.312),(r+.013,.312),(r+.008,.329),
                                    (r-.008,.329)],['raised'],1)
    else:
        for r,y in [(.61,-.265),(.819,-.325),(.856,-.323)]:
            revolve('sidewall rib',[(r-.009,y+.009),(r-.01,y-.003),(r,y-.009),
                                    (r+.01,y-.003),(r+.009,y+.009)],['bead'],1)

    # Each staggered shoulder lug has an angled notch and a bevel at the edge.
    count = 24 if e.small else 25
    for i in range(count):
        for side in [-1,1]:
            angle = math.tau*(i+side*.105)/count
            path = [(.017,-.05),(.156,-.133),(.267,-.132),(.267,.048),
                    (.16,.047),(.017,.12)]
            loops = [[point(angle+t*scale,r-max(y-.196,0)*.52,side*y*scale)
                      for y,t in path] for r,scale in [(.921,1),(.999,.97)]]
            block = e.loft('chevron',loops,'cut',2)
            block.data.materials.append(e.mat('tread'))
            for face in block.data.polygons:
                if face.index==1 or abs(face.normal.z if e.small else face.normal.y)>.94:
                    face.material_index=1
    return supply_detail(e,'Hollow automobile tyre with reinforced bead and paired chevron tread',[1,2])


def _print_curve(points,steps=10):
    """Sample a smooth closed outline through the supplied design points."""
    result=[]
    for i in range(len(points)):
        a,b,c,d=[Vector(points[j%len(points)]) for j in range(i-1,i+3)]
        for j in range(steps):
            t=j/steps
            result.append(tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))))
    return result


def _inlay(e,name,points,depth,tone,label):
    # Coordinates on the upright 120-unit design grid, with a shallow backing.
    return fleet_panel(e,name,[((x-60)/60,depth,(121-y)/60) for x,y in points],
                       (0,.012,0),tone,label)


def build_molten_glass():
    e=MarketGoods('molten_glass',0)
    for key,colour in dict(gold='ffbd07',hot='ff7605',molten='dc410b',burnt='a22c13',
                           glare='fff1c6',steelpipe='807563',shine='d9c3a1').items():
        supply_paint(e,key,colour)

    # Round pipe and wrapped collar. The lower tip of the gather stretches
    # into a thin, continuous thread and suspended bead.
    def turning(name,profile,tone,label):
        loops=[]
        for t,r in profile:
            loop=[]
            for j in range(56):
                a=math.tau*j/56
                x=92+.82*t+.572*r*math.cos(a)
                y=21-.572*t+.82*r*math.cos(a)
                loop.append(((x-60)/60,r*math.sin(a)/60,(121-y)/60))
            loops.append(loop)
        return e.loft(name,loops,tone,label)
    pipe=turning('blowpipe',[(0,6),(29,6),(30,5),(30.5,3.5),(30.7,.25)],'steelpipe',2)
    e.hosts.append(pipe.name)
    _inlay(e,'metal highlight',[(95,14),(113,1.7),(116,3),(96,17)],-.112,'shine',2)
    for t in [3,-2,-7]:
        turning('collar',[(t+2,9),(t+1,10),(t-1,10.4),(t-3,10)],'hot',3)
    profile=_print_curve([(.6,55),(9,34),(25,19),(46,11),(65,12),(80,14),
                          (89,11),(96,15),(100,24),(94,36),(92,59),(85,74),
                          (70,86),(45,92),(36,98),(34,105),(38,114),(36,118),
                          (32.5,119),(29,117),(29,112),(32,105),(30,96),(16,86),(4,71)])
    loops=[]
    for scale,y in [(.72,.34),(.955,.18),(1,0),(.946,-.15),(.82,-.29),(.7,-.36)]:
        ring=[]
        for x,z in profile:
            # The narrow thread and the drop have a local axis of their own.
            tail=max(0,min(1,(z-89)/10))
            centre=50-17*tail
            u=centre+(x-centre)*scale
            v=z-(1-scale)*((z-51)*(1-tail)+(z-112)*tail)
            ring.append(((u-60)/60,y*(1-.87*tail),(121-v)/60))
        loops.append(ring)
    body=e.loft('honey gather',loops,'hot',1)
    e.hosts.append(body.name)
    body.data.materials.append(e.mat('gold'))
    for f in body.data.polygons:
        if (f.index-2)//len(profile)==2:f.material_index=1
    def gleam(points,tone='glare',y=-.41):
        _inlay(e,'glass reflection',_print_curve(points),y,tone,1)
    gleam([(10,61),(26,48),(59,41),(83,29),(90,25),(86,42),(83,64),
           (66,79),(41,86),(21,80)],'molten',-.38)
    gleam([(83,15),(87,14),(95,19),(95,27),(93,21)],'burnt')
    gleam([(88,12.7),(92,12.8),(97,19),(97,22),(94,17)])
    gleam([(14,51),(18,39),(26,31),(30,38),(23,45),(18,55)])
    gleam([(29,29),(42,22),(52,21),(56,26),(44,30),(33,37)])
    gleam([(18,32),(26,22),(40,16),(48,17),(38,19),(26,26)])
    gleam([(84,31),(86,34),(83,45),(82,52),(78,54),(79,41)])
    gleam([(81,58),(80,65),(74,72),(65,78),(73,70)])
    gleam([(31,115),(32,111),(33.3,109),(33.5,113)],'glare',-.16)
    for x,y,r in [(28,56,2.5),(34,63,1.3),(52,45,1.7)]:
        for dx,dy,m,t,z in [(0,0,1,'gold',-.43),(0,0,.72,'molten',-.45),(-.3,-.36,.4,'glare',-.47)]:
            e.oval(((x+dx*r-60)/60,z,(121-y-dy*r)/60),(r*m/60,.005,r*m/60),t,1)
    return supply_detail(e,'Amber glass on a blowpipe with air bubbles and a suspended droplet',[1,2])


def build_polluted_exhaust(good='polluted_exhaust',danger=False):
    e=MarketGoods(good,0)
    for key,tones in dict(red='942e22 db4325 f15d31',limewash='c9aa7f f8dfb2 fff1cf',
                          ironband='303340 776f66 cab48f',bolt='343444 9f8c73 f0d3a0',
                          ash='252735 615c5b e2b86c',soot='191f30 504d50 736861',
                          yellowash='e2b86c',haze='615c5b',coalblack='1a2333').items():
        supply_paint(e,key,*tones.split())
    if danger: # The worse fume is a far darker cloud (owner, 2026-12-27).
        for key,tones in dict(ash='10141f 2d2e37 6d5f55',soot='0c101a 24252e 3d3c44',yellowash='6d5f55',haze='34353e').items():
            supply_paint(e,key,*tones.split())

    # Curved courses of a tapered masonry chimney viewed from below.
    def course(name,levels,tone,label):
        rings=[]
        for radius,height in levels:
            ring=[]
            for i in range(72):
                a=math.tau*i/72
                ring.append(((-37+radius*math.cos(a))/60,radius*math.sin(a)/60,
                             (height-.21*radius*math.sin(a)*min(1,height/11))/60))
            rings.append(ring)
        return e.loft(name,rings,tone,label)
    for i in range(4):
        ob=course('band',[(20-i*2,2+i*8),(18-i*2,10+i*8)],'red' if i%2 else 'limewash',1)
        e.hosts.append(ob.name)
    course('flue lip',[(14,33),(15,34),(15,39),(14,40)],'ironband',2)
    for x in [-10,0,10]:
        d=math.sqrt(15**2-x*x)
        e.oval(((x-37)/60,-d/60,(36.5+.21*d)/60),(.024,.023,.024),'bolt',3)

    # Wind rolls the plume sideways. A second, closer bank partially hides
    # the older soot. All lobes share an ink mask so they merge at small size.
    for x,y,w,h,d,t in [
        (23,72,13,16,1,'soot'),(24,59,17,14,0,'ash'),(30,44,15,16,0,'ash'),
        (48,32,17,18,1,'ash'),(69,24,20,21,0,'ash'),(96,21,19,18,0,'soot'),
        (99,41,20,17,-1,'soot'),(80,57,18,21,0,'soot'),(61,62,17,17,0,'soot'),
        (66,42,21,19,-5,'soot'),(88,33,17,13,-9,'soot'),(50,45,20,17,-8,'soot'),
        (22,69,11,11,-6,'ash'),(34,61,13,11,-8,'ash'),(41,56,14,11,-13,'ash'),
        (55,51,14,12,-17,'ash'),(66,52,11,11,-16,'ash')]:
        e.oval(((x-60)/60,d/60,(121-y)/60),(w/60,min(w,h)*.8/60,h/60),t,4)
    # Bridge the highlights over the rolling fronts to keep the plume continuous.
    for colour,path in [
        ('yellowash',[(31,35),(41,28),(46,21),(54,16),(62,10),(74,10),(82,16),
                      (91,15),(96,20),(84,22),(75,19),(67,25),(58,25),(49,30),(41,29)]),
        ('haze',[(26,43),(32,34),(41,32),(50,28),(61,28),(68,23),(80,23),
                 (69,31),(61,36),(50,38),(44,40),(36,43)]),
        ('yellowash',[(16,64),(24,54),(30,51),(37,47),(44,48),(51,41),(61,42),
                      (69,43),(72,49),(63,48),(53,51),(39,54),(28,57)]),
        ('haze',[(26,64),(33,57),(44,55),(51,51),(64,50),(72,54),(65,59),
                 (55,63),(49,64),(39,61)])]:
        _inlay(e,'rolling front',_print_curve(path),-.455,colour,4)
    for path in [] if danger else [
        [(58,42),(67,38),(74,40),(83,45),(92,39),(89,46),(80,49),(74,46),(75,51),(69,43)],
        [(32,65),(40,60),(47,63),(52,65),(60,61),(57,66),(49,69),(40,65)],
        [(80,29),(93,23),(103,25),(105,32),(100,35),(100,30),(94,27)],
        [(25,74),(26,68),(32,65),(30,67),(27,69)]]:
        _inlay(e,'curl',_print_curve(path),-.49,'coalblack',4)
    if danger: _skull_and_bones(e,(69,37),52)
    return supply_detail(e,'Striped stack with riveted cap and windblown industrial soot'+(' under a skull and bones' if danger else ''),[1,2,4])


def _skull_and_bones(e,centre,size):
    # The emblem of the Toxic Sludge drum (sanitation_waste.py), pale on the soot. One label, so one outline runs round it.
    supply_paint(e,'bone','fff1cf')
    supply_paint(e,'socket','1a2333')
    def flat(points,tone='bone',depth=-.56,label=5):
        _inlay(e,'emblem',[(centre[0]+x*size,centre[1]-z*size) for x,z in points],depth,tone,label)
    def spot(x,z,u,v,tone='bone',depth=-.56):
        flat([(x+u*math.cos(math.tau*i/32),z+v*math.sin(math.tau*i/32)) for i in range(32)],tone,depth)
    for s in (-1,1): # The bones cross behind the jaw.
        flat([(x*s,z) for x,z in [(-.386,-.488-.036),(-.386,-.488+.036),(.386,-.118+.036),(.386,-.118-.036)]],depth=-.55)
        for x,z in [(-.393,-.303-.19),(.393,-.303+.19)]:
            for dz in (-.045,.045): spot(s*(x-dz*.48*(1 if x>0 else 1)),z+dz,.058,.058,depth=-.55)
    dome=[(.359*math.cos(math.pi*i/24),.189+.293*math.sin(math.pi*i/24)) for i in range(25)]
    flat(dome+[(-.33,.06),(-.2,-.01),(-.18,-.122),(.18,-.122),(.2,-.01),(.33,.06)])
    for s in (-1,1): spot(.15*s,.166,.095,.098,'socket',-.575)
    flat([(-.044,-.0),(0,.081),(.044,-.0)],'socket',-.575)
    for x in (-.086,0,.086): flat([(x-.009,-.122),(x+.009,-.122),(x+.009,-.05),(x-.009,-.05)],'socket',-.575)


def build_toxic_exhaust(): return build_polluted_exhaust('toxic_exhaust',True)


def build_supercritical_co2():
    e=MarketGoods('supercritical_co2',0)
    for key,tones in dict(line='0c2038',dial='ffefc8',redzone='dd3819',steelrim='8297a0',
                          polished='fff0c7',brass='935217 eaa93b ffde89',shade='556574').items():
        supply_paint(e,key,*tones.split())
    z=1.04

    def disk(name,x,h,y,r,tone,label=1):
        return e.pin(name,(x,y,h),r,.022,tone,label,'Y',128 if r>.4 else 48)

    def scale_mark(name,r1,r2,start,end,tone,y,steps):
        points=[]
        for radius,i0,i1 in [(r1,start,end),(r2,end,start)]:
            for i in range(steps+1):
                a=math.radians(i0+(i1-i0)*i/steps)
                points.append((radius*math.cos(a),y,z+radius*math.sin(a)))
        return fleet_panel(e,name,points,(0,.008,0),tone,1)

    housing=e.pin('gauge',(0,0,z),1,.26,'line',1,'Y',144)
    e.hosts.append(housing.name)
    disk('rim',0,z,-.14,.966,'steelrim')
    scale_mark('rim shade',.818,.962,198,348,'shade',-.16,50)
    scale_mark('shine',.92,.945,98,158,'polished',-.161,28)
    disk('seal',0,z,-.17,.838,'line')
    disk('scale',0,z,-.195,.804,'dial')
    scale_mark('pressure limit',.527,.797,-1,68,'redzone',-.22,36)
    for i in range(-1,14):
        a=15*i
        w=1.48 if i%2 else 2.62
        scale_mark('tick',.659 if i%2 else .577,.766,a-w,a+w,'line',-.232,3)
    fleet_panel(e,'pointer',[(-.055,-.247,z+.042),(.572,-.247,z+.375),
                             (.618,-.247,z+.387),(.069,-.247,z-.045)],
                (0,.011,0),'line',1)
    disk('hub',0,z,-.265,.148,'line')
    disk('boss',0,z,-.29,.109,'steelrim')
    scale_mark('boss highlight',.087,.108,85,166,'polished',-.31,18)
    for x,h in [(-.901,z),(.901,z),(0,z+.901)]:
        disk('screw',x,h,-.18,.065,'line')
        disk('cap',x,h,-.202,.049,'polished')
        slot=e.block('slot',(x,-.218,h),(.105,.009,.017),'line',1)
        slot.data.transform(Matrix.Translation((x,0,h)) @ Matrix.Rotation(-.78,4,'Y') @
                            Matrix.Translation((-x,0,-h)))
    # Keep the brass fitting inside the silhouette of the deep bezel.
    e.pin('union',(0,-.175,.14),.167,.091,'brass',2,'Z',6)
    e.pin('thread root',(0,-.175,.063),.102,.089,'shade',2,'Z')
    for h in (.029,.056,.083):
        e.pin('thread',(0,-.175,h),.117,.017,'brass',2,'Z')
    legend=formula_mesh(e.k.col,'working fluid','CO2',e.mat('line'),1.005,.47)
    legend.data.transform(Matrix.Translation((0,-.229,z-.388)) @ Matrix.Rotation(math.pi/2,4,'X'))
    e.part(legend,1)
    return supply_detail(e,'Steel pressure gauge with a CO₂ legend and needle in the red band',[1,2])
