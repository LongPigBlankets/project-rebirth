"""Construction supplies. Use the same kit and poster lighting as the joinery."""
import random
from math import cos, sin, pi, tau


def finish_supply(e, description):
    info = e.finish(description)
    info['stipple']['groups'][0]['labels'] = []
    return info


def batt(e, x, y, z, width, length, height, cargo):
    """Compressed wool with split, rippled fibres on the top and cut ends."""
    a, b = width/2, length/2
    rng = random.Random(322)
    e.block('batt', (x,y,z+height/2), (width,length,height), 'enamel_gold', 1,
            .005 if cargo else .032, True)
    # Each lock has a tapered highlight and a darker underside.
    for face in (0,-1,1,2):
        if not cargo and face==1:
            continue
        along = a if abs(face)==1 else b
        across = a if face==0 else height/2
        n = (6 if cargo else 17) if face==0 else (3 if cargo else 9)
        for i in range(n):
            sections = []
            wave = rng.uniform(0, tau)
            steps = 5 if cargo else 22
            for j in range(steps+1):
                t = j/steps
                u = (2*t-1)*along
                v = across*((2*i+1)/n-1)
                v += across/n*(.88*sin(11*t+wave)+.54*sin(20*t+wave)+.86*sin(12*t))
                r = across/n*(.24+.92*sin(pi*t)+.19*cos(22*t+wave))
                depth = (.003 if cargo else .026)*(.77+.51*sin(21*t+wave))*(.18+.82*sin(pi*t)**.3)
                def point(d, h):
                    p = max(-across,min(across,v+d*r))
                    if face==0:
                        return (x+p,y+u,z+height+h*depth)
                    if face==2:
                        return (x+a+h*depth,y+u,z+height/2+p)
                    return (x+u,y+face*(b+h*depth),z+height/2+p)
                sections.append([point(-1,-.4),point(-.28,1),point(.35,.7),point(1,-.4)])
            e.loft('lock',sections,rng.choice(['canvas_ochre','wheat_light','canvas_gold','enamel_gold']),1)


def build_insulation():
    e = Machine('insulation',33,23)
    cargo = globals().get('RB_CARGO')
    if cargo:
        # Two facings protect the wool from the compression bands.
        batt(e,0,0,.035,.377,.793,.146,True)
        for z in (.018,.198):
            e.block('facing',(0,0,z),(.384,.80,.032),'enamel_white',2,.002)
        for y in (-.255,.255):
            for z in (.001,.215):
                e.block('band',(0,y,z),(.388,.046,.002),'rack_teal',3)
            for x in (-.193,.193):
                e.block('band',(x,y,.108),(.002,.046,.212),'rack_teal',3)
            e.block('seal',(.04,y,.2165),(.053,.049,.001),'steel',4)
    else:
        batt(e,-.43,.08,0,.77,1.76,.40,False)
        e.block('foam',(.4,-.28,.074),(.93,1.37,.148),'enamel_white',2,.009,True)
        rng = random.Random(11)
        for i in range(70):
            x = rng.uniform(-.04,.84)
            e.pin('cell',(x,-.966,rng.uniform(.018,.129)),rng.uniform(.005,.014),.003,
                  'glass' if i%3 else 'enamel_white',2,'Y',8)
    return finish_supply(e,'Golden mineral wool with a white expanded foam board')


def build_window_glazing():
    e = Machine('window_glazing',22,36)
    cargo = globals().get('RB_CARGO')
    # The poster separates three panes. In transit, edge seals and cork pads
    # protect the glass. Opaque tints keep the reflections stable at every LOD.
    for key, rgb in [('float',(159,196,209)),('edge_shadow',(111,157,177)),('glint',(237,244,234))]:
        e.materials[key] = pw_toon_rgb(key,tuple((t,rb_lin(rgb)) for t in (.65,.93,9)))
    for i in range(1 if cargo else 3):
        z = .015 if cargo else .027+i*.223
        label = i+1
        def point(x, y, h):
            if cargo:
                return (x,-h,y+.485)
            return (x,y,z+h)
        def slab(name, outline, depth, thick, tone):
            return e.loft(name, [[point(x,y,h) for x,y in outline]
                                 for h in (depth,depth+thick)],tone,label)
        def rect(a,b):
            return [(-a,-b),(a,-b),(a,b),(-a,b)]
        pane = slab('edge',rect(.52,.47),-.015,.030,'rack_teal')
        e.hosts.append(pane.name)
        for sign in ([1,-1] if cargo else [1]):
            h = .015*sign
            slab('glazed',rect(.511,.461),h,.001*sign,'cap_soda_teal')
            slab('rim',rect(.506,.456),h+.001*sign,.001*sign,'float')
            if not cargo and i:
                # Project the back and left rims of the next sheet through this one.
                for k in range(1,i+1):
                    x,y = -.506+.115*k,.456-.285*k
                    slab('shadow',[(x,-.456),(x+.018,-.456),(x+.018,y-.022),(.506,y-.022),
                                   (.506,y),(x,y)],.017+.00015*k,.0001,'edge_shadow')
            for x,w in [(-.465,.061),(-.366,.021)]:
                slab('reflection',[(x,-.45),(x+w,-.45),(x+.29+w,.45),(x+.29,.45)],
                     .018*sign,.001*sign,'glint')
            if cargo:
                for x in (-.45,.45):
                    for y in (.1,.87):
                        e.block('pad',(x,.021*sign,y),(.077,.009,.07),'pine_end',4)
        if cargo:
            for x in (-.483,.483):
                for y in (.022,.948):
                    e.block('corner',(x,0,y),(.074,.052,.044),'canvas_ochre',5)
    return finish_supply(e,'Three blue-green glass panes with paired diagonal glints')


def build_window_hardware():
    e = Machine('window_hardware',-28,35)
    # Satin metal casement handle, with an open butt hinge alongside it.
    e.block('backplate',(-.39,0,.063),(.41,1.22,.126),'steel',1,.056,True)
    e.block('trim',(-.39,0,.135),(.36,1.17,.044),'pan_steel',1,.020)
    for y in (-.46,.46):
        e.pin('screw',(-.39,y,.163),.056,.023,'steel',2,n=24)
        e.block('slot',(-.39,y,.175),(.07,.016,.004),'steel_dark',2)
    e.pin('boss',(-.39,.19,.184),.165,.082,'brass',3,n=40)
    e.pin('neck',(-.39,.19,.305),.111,.185,'pan_steel',4,n=40)
    lever = e.soft_loft('handle',[[(-.39+r*cos(t),y,z+.093*sin(t)) for t in
                      (i*tau/24 for i in range(24))] for y,r,z in
                      [(-.83,.048,.53),(-.805,.115,.535),(-.75,.132,.533),(-.53,.115,.512),
                       (-.07,.097,.434),(.14,.136,.422),(.269,.14,.418),(.312,.078,.418)]],
                       'brass',3)
    e.hosts.append(lever.name)
    for side in (-1,1):
        x = .56+side*.203
        e.block('leaf',(x,.066,.041),(.287,1.02,.082),'steel',5,.02,True)
        for y in (-.274,.07,.41):
            e.pin('bevel',(x,y,.085),.072,.008,'pan_steel',6,n=24)
            e.pin('bore',(x,y,.091),.045,.008,'denim_dark',6,n=24)
    for j in range(5):
        e.pin('knuckle',(.56,.066+(j-2)*.205,.103),.10,.193,
              'brass' if j%2 else 'pan_steel',7,'Y',32)
    e.pin('pin',(.56,.066,.103),.063,1.079,'brass',8,'Y',32)
    return finish_supply(e,'Brass casement lever and steel butt hinge')


def build_copper_plates():
    e = Machine('copper_plates',30,25)
    cargo = globals().get('RB_CARGO')
    w,d,h = (.39,.257,.015) if cargo else (1.60,1.05,.116)
    for i in range(5 if cargo else 4):
        x = 0 if cargo else (i%2-.5)*.095
        y = 0 if cargo else (i-1.5)*.109
        z = (i+.5)*h
        e.block('plate',(x,y,z),(w,d,h),'metal_copper' if i%2==0 else 'wire_copper',
                i+1,.002 if cargo else .014,True)
        if cargo:
            continue
        e.block('edge',(x,y-d/2,z+.026),(w-.05,.003,.02),'alloy_joint',i+1)
        if i==3:
            for start,width,tone in [(-.714,.18,'pine_end'),(-.476,.042,'cream'),(.016,.204,'alloy_copper')]:
                e.loft('polish',[[(x+start+u,y+v,z+h/2+a) for u,v in
                       [(0,-.505),(width,-.505),(.534+width,.505),(.534,.505)]]
                       for a in (.0001,.001)],tone,i+1)
    if cargo:
        for x in (-.116,.116):
            for z in (-.001,.076):
                e.block('strap',(x,0,z),(.023,.263,.002),'steel_dark',6)
            for y in (-.130,.130):
                e.block('strap',(x,y,.0375),(.023,.003,.075),'steel_dark',6)
            e.block('buckle',(x,0,.078),(.031,.036,.002),'steel',7)
    return finish_supply(e,'Rolled copper plates with bright sheared edges')


def build_sand():
    e = Staple('sand',7,22)
    rng = random.Random(306)
    # Offset ridges break up the slope, with fine grains on both the heap and sack.
    def mound(x,y,z,radius,height,wobble):
        def point(t,f):
            r = radius*((1-f**1.05)**.73)*(1+wobble*(.068*sin(5*t+5*f)+.117*cos(3*t+f)+.024*sin(13*t)))
            return (x+r*cos(t)+radius*(f*.11-.084*sin(8*f)),y+r*sin(t)*.89,z+height*f)
        loops = [[point(j*tau/48,f) for j in range(48)] for f in
                 [0,.04,.11,.19,.32,.51,.63,.77,.89,.95,.984,.999]]
        heap = e.loft('sand',loops,'wheat_light',1)
        e.hosts.append(heap.name)
        for face in heap.data.polygons:
            face.use_smooth = True
        for j in range(int(182*radius)):
            t = rng.uniform(-pi,0)
            f = rng.uniform(.01,.94)
            r = rng.uniform(.004,.012)
            e.pin('grain',point(t,f),r,r*1.5,rng.choice(['canvas_ochre','rice_white']),1,n=6)
    mound(-.32,.19,0,1.0,1.00,1.)
    x,y=.63,-.53
    loops = []
    for z,r in [(0,.40),(.07,.479),(.18,.467),(.231,.417),(.268,.435),(.32,.412),(.47,.351),(.53,.365),(.62,.391)]:
        ring = []
        for j in range(40):
            a = tau*j/40
            radius = r*(1+.042*sin(5*a+12*z)+.042*cos(4*a+3*z))
            ring.append((x+radius*cos(a),y+radius*sin(a)*.85,z+.040*cos(3*a)*z+.042*cos(2*a)*sin(z*5)))
        loops.append(ring)
    sack = e.loft('sack',loops,'flour_white',2)
    e.hosts.append(sack.name)
    rim = [[(x+r*cos(a),y+.85*r*sin(a),z+.019*sin(5*a)+.013*cos(3*a))
            for a in (tau*j/40 for j in range(40))]
            for z,r in [(.51,.407),(.531,.442),(.635,.418),(.655,.384),(.63,.34),(.615,.33)]]
    e.loft('folded_lip',rim,'cream',3)
    mound(x,y,.621,.346,.153,.19)
    for i in range(45):
        a = rng.uniform(-2.92,-.21)
        r = rng.uniform(.86,1.09)
        e.pin('spill',(-.32+r*cos(a),.19+.89*r*sin(a),.005),rng.uniform(.008,.028),.011,
              'wheat_light',1,n=7)
    return finish_supply(e,'Fine sand and an open sack with a rolled cuff')


def build_gypsum():
    e = Machine('gypsum',-32,19)
    # Split gypsum follows cleavage planes along the long axis of the stone.
    outline = [(-.31,-.13),(-.225,-.253),(.139,-.249),(.31,-.18),(.339,.115),
               (.212,.23),(-.128,.261),(-.285,.192),(-.341,.063)]
    rng = random.Random(29)
    stations = []
    for x,s in [(-1.10,.39),(-.974,.67),(-.787,.98),(-.44,1.),(.32,.977),(.815,1.),(1.07,.82)]:
        stations.append([(x+rng.uniform(-.055,.055),y*s,z*s+.025*x) for y,z in outline])
    rock = e.loft('selenite',stations,'flour_white',1)
    e.hosts.append(rock.name)
    # Cleavage bands follow each fracture, tapering to a point.
    for a,b in [(0,8),(8,7),(7,6),(6,5),(5,4)]:
        for j in range(3):
            strips = []
            first = rng.randrange(2)
            last = rng.randrange(5,7)
            for k in range(first,last+1):
                p,q = Vector(stations[k][a]),Vector(stations[k][b])
                t = (k-first)/(last-first)
                v = (j+.5+.23*sin(k*1.88+j))/3
                width = .014+.129*sin(t*pi)
                strips.append([p.lerp(q,v+i*width)+Vector((0,p.y,p.z))*h
                               for i,h in [(-1,-.025),(-1,.043),(1,.035),(1,-.025)]])
            e.loft('lamina',strips,['rice_white','cream','enamel_white'][j],1)
    for obj in e.k.col.objects:
        obj.data.transform(Matrix.Translation((0,0,.268)))
    return finish_supply(e,'Pale gypsum with chipped ends and long cleavage planes')
