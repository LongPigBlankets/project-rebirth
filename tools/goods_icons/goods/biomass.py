"""Fuel and residue icons. The wood bundle also supplies the in-world mesh."""
from math import cos, sin, pi, tau
import random
from mathutils import Vector, Matrix


def biomass(good, yaw, elevation):
    e = Machine(good,yaw,elevation)
    for key,tones in {
        'rind': ('3b211b','754130','a55931'),
        'fissure': ('321e1b','4f291d','733519'),
        'cork': ('57301c','914827','c87945'),
        'heart': ('b26a36','eca554','ffca75'),
        'ring': ('814121','ae5d2d','d5853f'),
        'sap': ('dc9854','ffc979','ffeca8'),
        'straw': ('a75317','ec982d','ffce69'),
        'stalk': ('81421d','c57525','edac45'),
        'chaff': ('b27730','efb44e','ffe49a'),
        'olive': ('42401d','7f8026','b1ad40'),
        'vein': ('976b2b','dcb354','f8db7c'),
        'bast': ('422215','8d5129','c08646'),
        'peat': ('371c16','68311f','934629'),
        'rust': ('5a2318','a24221','d56937'),
    }.items():
        supply_paint(e,key,*tones)
    return e


def finish_biomass(e, description, labels):
    info = e.finish(description)
    dots = info['stipple']
    dots['groups'][0]['labels'] = labels
    dots.update(spacing_fraction=.015, dot_radius_fraction=.0026, strength=.29)
    return info


def log_round(e,centre,r,length,label,cargo):
    """Irregular cross sections, fluted bark and end grain about an offset pith."""
    rng = random.Random(884+label)
    n = 14 if cargo else 56
    x,y,z = centre
    b = length/2
    def polar(a, t, radius=1.):
        v = a+.052*sin(5*t+label)+.022*sin(11*t+3*a)
        w = r*radius*(1+.024*sin(4*a+label)+.018*sin(9*a)+.025*cos(17*a+2*t))
        return (x+w*cos(v),y+t*b,z+w*sin(v))
    shape = [[polar(i*tau/n,t) for i in range(n)]
             for t in ([-1,0,1] if cargo else [-1,-.84,-.47,-.13,.17,.52,.77,1])]
    log = e.loft('bark',shape,'rind',label)
    e.hosts.append(log.name)
    for tone in ('cork','fissure'):
        log.data.materials.append(e.mat(tone))
    for face in log.data.polygons:
        if face.index>=2:
            face.material_index = (0,1,0,2,0,1,1)[(face.index-2)%n%7]
    if cargo:
        # Keep bark highlights readable on the much smaller world mesh.
        for j in range(13):
            a = rng.uniform(-.47,2.55)
            t0 = rng.uniform(-1,.39)
            rows = []
            for u,w in [(0,.009),(.47,.172),(1,.015)]:
                t = t0+min(1-t0,.97)*u
                rows.append([polar(a+w*i,t,scale) for i,scale in [(-1,.946),(0,1.082),(1,.956)]])
            e.loft("bark_scale",rows,"fissure" if j%2 else "cork",label)
    else:
        # Staggered scales split into thinner fissures along the grain.
        for j in range(84):
            a = rng.uniform(-.47,2.55)
            t0 = rng.uniform(-1,.84)
            t1 = min(1,t0+rng.uniform(.14,.89))
            w = rng.uniform(.016,.12)
            rows = []
            for k in range(9):
                u = k/8
                t = t0+(t1-t0)*u
                centre_a = a+.042*sin(u*7+j)
                half = w*(.045+sin(u*pi)**.67)
                rows.append([polar(centre_a+i*half,t,scale)
                             for i,scale in [(-1,.972),(-.42,1.05),(.56,1.031),(1,.976)]])
            e.loft('scale',rows,rng.choice(['cork','rind','fissure']),label)
    for sign in (-1,1):
        end = y+sign*b
        def disc(tone,radius,d):
            e.pin('cut',(x,end+sign*d,z),r*radius,.002,tone,label,'Y',n)
        disc('sap',.897,.001)
        disc('heart',.805,.003)
        dx,dz = r*.072*sin(label*3),r*.044*cos(label)
        for j in range(2 if cargo else 5):
            rad = (.33+.31*j) if cargo else (.14+.144*j)
            count = 12 if cargo else 44
            rows = []
            for k in range(count+1):
                a = tau*(k/count)*(.978 if j%2 else .93)+j*2
                w = rad*(1+.039*sin(4*a+j)+.033*sin(a*2))
                rows.append([(x+dx+r*(w+dr)*cos(a),end+sign*d,z+dz+r*(w+dr)*sin(a))
                             for dr,d in [(-.018,.0045),(.018,.0045),(.018,.005),(-.018,.005)]])
            e.loft('growth',rows,'ring',label)
        if cargo:
            continue
        e.pin('pith',(x+dx,end+sign*.006,z+dz),.012,.001,'ring',label,'Y',14)
        for a in (label*1.8,label*1.8+2.25):
            path = [(.89,.055),(.53,0),(.46,.072),(.25,-.012),(.47,.024),(.53,-.053),(.89,-.019)]
            e.loft('check',[[(x+r*(u*cos(a)-v*sin(a)),end+sign*h,z+r*(u*sin(a)+v*cos(a)))
                             for u,v in path] for h in (.0053,.006)],'fissure',label)


def build_wood():
    e = biomass('wood',25,38)
    cargo = globals().get('RB_CARGO')
    for i,(x,y,z,r,length) in enumerate([(-.227,-.03,.23,.221,1.),(.229,.015,.235,.22,.99),
                                          (0,.004,.613,.22,.94)]):
        log_round(e,(x,y,z),r,length,i+1,cargo)
    if not cargo:
        # A trimmed branch on the upper log, with the same pale cut as the ends.
        axis = Vector((.679,0,.734)).normalized()
        for rad,start,stop,tone in [(.077,.168,.30,'rind'),(.062,.30,.304,'sap'),(.038,.304,.305,'ring')]:
            knot = e.pin('knot',(0,0,0),rad,stop-start,tone,3,n=22)
            knot.data.transform(Matrix.Translation(Vector((0,.181,.613))+axis*(start+stop)/2)
                                @ axis.to_track_quat('Z','Y').to_matrix().to_4x4())
    return finish_biomass(e,'Three bark-on logs with growth rings and radial checks',[])


def stick(e, name, points, widths, tone, label, *, sides=16, cut=None):
    """Joined cross sections along a bent stalk or branch."""
    pts = list(map(Vector,points))
    loops = []
    ref = Vector((0,1,0)) if abs((pts[-1]-pts[0]).normalized().y)<.88 else Vector((1,0,0))
    for i,(p,w) in enumerate(zip(pts,widths)):
        axis = (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u = axis.cross(ref).normalized()
        v = axis.cross(u)
        loops.append([p+w*(u*cos(j*tau/sides)+v*sin(j*tau/sides)) for j in range(sides)])
    ob = e.loft(name,loops,tone,label)
    if cut:
        ob.data.materials.append(e.mat(cut))
        for f in ob.data.polygons[:2]:
            f.material_index = 1
    return ob


def leaf_blade(e,origin,tip,width,arch,tone,label,ruffle=0):
    start,span = Vector(origin),Vector(tip)-Vector(origin)
    side = Vector((-span.z,0,span.x)).normalized()
    def uv(t,v):
        w = width*(.012+sin(pi*t)**.74)*(1+ruffle*sin(6*pi*t+v))
        return start+span*t+side*(arch*sin(pi*t)+w*v)+Vector((0,w*.39*abs(v),0))
    loops = []
    for i in range(29):
        t = i/28
        loops.append([uv(t,v)+Vector((0,d,0)) for v,d in
                      [(-1,0),(0,0),(1,0),(1,.01),(0,.01),(-1,.01)]])
    e.loft('leaf',loops,tone,label)
    stick(e,'midrib',[uv(i/18,0) for i in range(19)],[.013-.011*i/18 for i in range(19)],'vein',label,sides=7)
    for i in range(5):
        t = .14+.119*i
        sign = 1 if i%2 else -1
        stick(e,'vein',[uv(t,0),uv(t+.1,sign*.42),uv(t+.17,sign*.86)],[.009,.006,.001],'vein',label,sides=6)


def build_solid_biofuel():
    """Compressed biomass with a chipped edge and fibres embedded in each face."""
    e = biomass('solid_biofuel',32,34)
    supply_paint(e,'pressed','6b391d','a9602e','cd8840')
    supply_paint(e,'flake','865224','bf8035','e5a857')
    supply_paint(e,'herb','4a441a','787328','a3a738')
    rng = random.Random(249)
    half_x,half_y,h = .77,.485,.401
    for label,(x,y,yaw) in enumerate([(0,0,-6),(-.036,.02,6),(.061,-.015,-2)],1):
        z=(label-1)*h
        before=set(e.k.col.objects)
        corners=[(-half_x+.08,-half_y),(half_x-.08,-half_y),(half_x,-half_y+.08),
                 (half_x,half_y-.08),(half_x-.08,half_y),(-half_x+.08,half_y),
                 (-half_x,half_y-.08),(-half_x,-half_y+.08)]
        outline=[]
        for i,p in enumerate(corners):
            a,b=Vector(p),Vector(corners[(i+1)%8])
            n=round((b-a).length/.063)
            for j in range(n):
                outline.append(a.lerp(b,j/n))
        loops=[]
        for k,(t,inset) in enumerate([(0,.953),(.043,.993),(.11,1),(.184,.994),(.336,1),(.376,.992),(h,.952)]):
            row=[]
            for p in outline:
                u,v=p*(inset+rng.uniform(-.011,.01))
                row.append((u,v,t+(rng.uniform(-.012,.012) if k not in (0,6) else 0)))
            loops.append(row)
        slab=e.loft('pressing',loops,'pressed',label)
        e.hosts.append(slab.name)
        for tone in ('bast','flake','stalk'):
            slab.data.materials.append(e.mat(tone))
        for f in slab.data.polygons:
            if f.index<2: continue
            level=(f.index-2)//len(outline)
            f.material_index=rng.choice(([1,1,0] if level==0 else [0,0,2,3] if level==5 else [0,0,0,1,2]))

        def flecks(origin,u,v,normal,w,d,top):
            def uv(a,b,t):
                return Vector(origin)+u*a+v*b+normal*t
            for j in range(153 if top else round(65*w)):
                a=rng.uniform(-w*.45,w*.45)
                b=rng.uniform(-d*.4,d*.4)
                angle=rng.uniform(-pi,pi) if top else rng.uniform(-.24,.24)
                length=rng.uniform(.018,.119 if top else .132)
                width=rng.uniform(.006,.035 if top else .017)
                tone=rng.choice(['bast','chaff','stalk','sap','rind','olive','herb','flake'])
                if tone in ('olive','herb'): width*=1.55
                shape=[(-1,-.2),(-.55,-.95),(.41,-.66),(1,.32),(.32,1),(-.72,.65)]
                def point(p,q,t):
                    return uv(a+length*p*cos(angle)-width*q*sin(angle),
                              b+length*p*sin(angle)+width*q*cos(angle),t)
                e.loft('compressed_fibre',[[point(p,q,t) for p,q in shape]
                         for t in (-.012,.005+rng.random()*.005)],tone,label)
        X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
        flecks((0,-half_y,h/2),X,Z,-Y,1.38,.342,False)
        flecks((half_x,0,h/2),Y,Z,X,.80,.342,False)
        if label==3:
            flecks((0,0,h),X,Y,Z,1.48,.916,True)
            # Broken leaf impressions on the top surface of the briquette.
            for a,b,angle,r in [(-.318,-.159,.56,.254),(.36,.098,-.73,.195),(-.282,.258,2.85,.142)]:
                def leaf_point(t,v,d):
                    u=r*(2*t-1)
                    w=r*(.11*sin(t*pi)+v*(.01+.402*sin(t*pi)**.83))
                    return (a+u*cos(angle)-w*sin(angle),b+u*sin(angle)+w*cos(angle),h+d)
                e.loft('leaf_flake',[[leaf_point(k/14,v,t) for v,t in
                       [(-1,.002),(-1,.014),(0,.019),(1,.013),(1,.002)]] for k in range(15)],'herb',label)
                stick(e,'vein',[leaf_point(k/12,0,.02) for k in range(13)],[.008-.005*k/12 for k in range(13)],'chaff',label,sides=6)
                for k in range(5):
                    t=.1+.12*k
                    stick(e,'vein',[leaf_point(t,0,.02),leaf_point(t+.189,.8*(-1)**k,.017)],
                          [.005,.002],'vein',label,sides=5)
        trans=Matrix.Translation((x,y,z)) @ Matrix.Rotation(yaw*pi/180,4,'Z')
        for ob in set(e.k.col.objects)-before:
            ob.data.transform(trans)
    return finish_biomass(e,'Stacked compressed biomass slabs with wood, straw and leaf fragments',[1,2,3])


def broken_stem(e, a, b, radius, label, cob=False):
    """Split lip rolling around a darker hollow centre."""
    a,b = Vector(a),Vector(b)
    axis = (b-a).normalized()
    u = Vector((0,-1,0)).cross(axis).normalized()
    v = axis.cross(u)
    n = 60
    def point(t, angle, scale, jagged=0):
        p = a.lerp(b,t)
        r = radius*scale*(1+.038*sin(angle*10+3*t)+.014*cos(angle*6))
        return p+r*(u*cos(angle)+v*sin(angle))+axis*jagged*radius*(.37*sin(angle*4)+.15*cos(angle*9))
    tear = .078 if cob else .55
    profile = [(0,.82,0),(.32,1,0),(.76,.95,0),(1,.91,tear),(1,.65,tear),(.82,.62,0)]
    stem = e.loft('spent_cob' if cob else 'cane',
                  [[point(t,tau*i/n,w,j) for i in range(n)] for t,w,j in profile],
                  'stalk' if cob else 'straw',label)
    e.hosts.append(stem.name)
    for tone in ['chaff','fissure']:
        stem.data.materials.append(e.mat(tone))
    for f in stem.data.polygons:
        if f.index==1 or f.index>=2+4*n:
            f.material_index=2
        elif f.index>=2+3*n:
            f.material_index=1
    if not cob:
        for t in (.38,.67):
            stick(e,'node',[a.lerp(b,t+s) for s in (-.035,-.01,.01,.035)],
                  [radius*w for w in (.98,1.18,1.18,.97)],'chaff',label)
        return
    # Recessed kernel sockets with a raised, lit edge.
    for row in range(5):
        for i in range(6):
            t = .266+i*.119+(row%2)*.035
            angle = .23+row*.52
            rows = []
            for size,h in [(1,.89),(1,1.016),(.81,1.047),(.68,1.025),(.62,.98)]:
                rows.append([point(t+size*.048*cos(j*tau/16),angle+size*.208*sin(j*tau/16),
                                   h-.09*(t-.3)) for j in range(16)])
            cell=e.soft_loft('kernel_socket',rows,'straw',label,1)
            cell.data.materials.append(e.mat('ring'))
            for f in cell.data.polygons:
                if (f.center-point(t,angle,.99-.09*(t-.3))).length<.046:
                    f.material_index=1


def build_agricultural_waste():
    e = biomass('agricultural_waste',0,12)
    for i,tip in enumerate([(.48,.016,1.99),(.93,-.02,1.41),(1.,-.1,.90)]):
        broken_stem(e,(-.26,.4,.46),tip,.097,1+i)
    stick(e,'drooping_stem',[(.07,.18,.56),(-.025,.12,1.24),(-.21,.07,1.545),(-.42,.06,1.638),
                              (-.67,.046,1.53)],[.046,.039,.033,.028,.014],'rust',4)
    leaf_blade(e,(-.26,.02,1.555),(-.99,-.02,.83),.205,-.213,'olive',5,.15)
    leaf_blade(e,(-.27,.06,1.56),(-.37,.12,.98),.11,-.086,'olive',6,.14)
    broken_stem(e,(-.65,-.08,.77),(.688,-.92,.37),.31,7,True)
    leaf_blade(e,(-.61,-.42,.76),(-.107,-.62,.061),.159,-.14,'straw',8)
    leaf_blade(e,(-.54,-.36,.695),(.197,-.486,.152),.106,-.083,'chaff',9,.10)
    leaf_blade(e,(-1.062,-.672,.304),(.082,-.66,.926),.183,.305,'chaff',10,.068)
    return finish_biomass(e,'Hollow corn cob, dry husks and cut canes',[7])


def build_forestry_waste():
    e = biomass('forestry_waste',0,12)
    rng = random.Random(351)
    # A half cylinder of peeled bark with a torn cambium edge.
    def bark(t,a,r):
        angle = a+.049*sin(8*t+a)+.032*sin(21*t+a)
        w = r*(1+.034*sin(7*a+t)+.027*cos(11*a+6*t))
        return (-.745+.94*t+cos(angle)*w,-.17+.89*t-.14*sin(angle),
                .52+.61*t+sin(angle)*w)
    loops = []
    for j in range(29):
        loops.append([bark(j/28,(i/32-.5)*3.81,r) for r,indices in
                      [(.424,range(33)),(.302,range(32,-1,-1))] for i in indices])
    shell=e.loft('bark_curl',loops,'rust',1)
    e.hosts.append(shell.name)
    shell.data.materials.append(e.mat('heart'))
    shell.data.materials.append(e.mat('peat'))
    for f in shell.data.polygons:
        idx=(f.index-2)%66
        if f.index<2:
            f.material_index=1
        elif idx>=33 or idx in (9,10,16,17,18,25):
            f.material_index=2
    for j in range(26):
        t0 = rng.uniform(.01,.7)
        start = rng.uniform(-.36,1.65)
        length = rng.uniform(.24,.91-t0)
        rows = []
        for k in range(18):
            t=t0+length*k/17
            a=start+.07*sin(t*12+j)
            w=.009+.089*sin(k*pi/17)
            rows.append([bark(t,a+w*u,r) for u,r in [(-1,.4),(0,.453),(1,.417),(0,.395)]])
        e.loft('flake',rows,'peat' if j%3 else 'rust',1)
    main = [(-.56,-.751,.16),(-.35,-.55,.365),(-.04,-.54,.616),(.145,-.49,.918),
            (.19,-.44,1.205),(.141,-.39,1.746),(.15,-.55,2.023)]
    stick(e,'limb',main,[.106,.122,.153,.169,.147,.114,.132],'heart',2,cut='sap')
    stick(e,'fork',[(.091,-.49,.85),(.315,-.49,1.104),(.585,-.434,1.174),(.955,-.55,1.694)],
          [.135,.107,.093,.115],'heart',2,cut='sap')
    stick(e,'twig',[(-.197,-.596,.47),(-.19,-.713,.621),(-.105,-.75,.71)],
          [.076,.052,.041],'heart',2,cut='sap')
    stick(e,'limb_grain',[(-.425,-.68,.306),(-.165,-.679,.531),(.033,-.692,.725),(.125,-.66,.946)],
          [.007,.014,.018,.003],'sap',2)
    for j in range(2):
        stick(e,'fork_grain',[(.423,-.579,1.15-j*.032),(.61,-.539,1.216-j*.037),(.88,-.634,1.59-j*.03)],
              [.003,.01,.001],'sap',2)
    # Saw-cut chunk and smaller shavings around a loose cone of sawdust.
    chip=e.loft('wedge',[[(x,y,z) for x,z in [(.042,.43),(.425,.937),(.622,.843),(.706,.809),
                            (.75,.72),(1.186,.304),(1.127,.233),(.665,.196)]] for y in (-.312,.109)],'sap',3)
    chip.data.materials.append(e.mat('ring'))
    chip.data.polygons[6].material_index=1
    for j in range(3):
        x=.461+j*.041
        z=.8-j*.105
        stick(e,'split',[(x,-.324,z),(x+.122,-.324,z-.054),(x+.191,-.324,z-.126),
                         (x+.297,-.324,z-.158)],[.003,.012,.015,.001],'heart',3)
    dust_heap(e,(.172,-.653,.066),(.641,.327,.497),'straw',4,rng,55)
    return finish_biomass(e,'A curl of red bark, clipped branch, split wood and sawdust',[1,4])


def dust_heap(e,centre,size,tone,label,rng,grains):
    x,y,z = centre
    w,d,h = size
    def grain(t,a):
        r=(1-.954*t)**.87*(1+.056*cos(a*9+t*9)+.053*sin(a*16+t*7)+.018*sin(t*41-a*25))
        return (x+w*(cos(a)*r+.105*t+.036*sin(12*t)),y+d*sin(a)*r,z+h*t*(1+.084*sin(9*a+6*t)*(1-t)))
    body=e.soft_loft('granules',[[grain(i/16,tau*j/72) for j in range(72)] for i in range(17)],tone,label,1)
    e.hosts.append(body.name)
    for j in range(grains):
        t = .018+rng.random()**1.7*.91
        a = rng.uniform(-pi,.16)
        p = grain(t,a)
        r = w*rng.uniform(.008,.029)
        stick(e,'crumb',[p,Vector(p)+Vector((r*.73,0,r))],[r,r*.55],tone,label,sides=6)


def build_lignin():
    e = biomass('lignin',0,26)
    rng = random.Random(704)
    supply_paint(e,'scoop','34495a','7391a7','c4e1e9')
    supply_paint(e,'powder','431e16','793520','ae5031')
    dust_heap(e,(-.055,.281,.041),(.997,.89,1.52),'powder',1,rng,84)
    # Dry fibres sticking out of the left slope.
    for i in range(7):
        x = rng.uniform(-.59,-.245)
        z = 1.28+x*.986
        path = []
        h = .659-.181*i
        for j in range(17):
            u = j/16
            path.append((x+(-.99+rng.uniform(0,.011)-x+.106*cos(i))*u,
                         -.223+.062*sin(i)-u*.11,z+h*u+.119*sin(pi*u)))
        stick(e,'fibre',path,[.026-.008*j/16 for j in range(17)],'chaff' if i%3 else 'straw',1,sides=8)
        for k in [-1,1]:
            stick(e,'fray',[path[-4],path[-2],Vector(path[-1])+Vector((-.022,0,k*.041))],
                  [.009,.005,.001],'sap',1,sides=6)
    # Pressed-steel scoop, dark inside with a bright rolled rim.
    start=Vector((-.113,-1.38,.044))
    axis=Vector((.707,.707,0))
    side=Vector((.707,-.707,0))
    def at(t,w,z):
        return start+axis*t+side*w+Vector((0,0,z))
    tray=[]
    for t,w,h in [(0,.206,.068),(.076,.237,.101),(.33,.255,.221),(.637,.256,.256),(.7,.24,.26),(.735,.149,.26),(.743,.05,.26)]:
        curve = [(w*u,h*v) for u,v in [(-1,1),(-1,.28),(-.95,.09),(-.79,0),(.79,0),(.95,.09),(1,.28),(1,1)]]
        tray.append([at(t,a,b) for a,b in curve]+[at(t,a*.901,b*.89+.027) for a,b in reversed(curve)])
    metal=e.loft('scoop',tray,'scoop',3)
    metal.data.materials.append(e.mat('denim_dark'))
    for f in metal.data.polygons:
        if f.index>=2 and 8<=(f.index-2)%16<15:
            f.material_index=1
    for i in (0,7):
        e.pipe('lip',[row[i] for row in tray],.012,'scoop',3)
    stick(e,'grip',[at(t,0,z) for t,z in [(.675,.145),(.81,.203),(.93,.308),(1.341,.42),(1.398,.434),(1.415,.44)]],
          [.107,.074,.099,.119,.097,.04],'scoop',3,sides=32)
    stick(e,'glint',[at(t,-.009,z) for t,z in [(.934,.406),(1.15,.477),(1.356,.539)]],
          [.007,.018,.006],'enamel_white',3)
    dust_heap(e,at(.366,0,.028),(.285,.284,.295),'powder',4,rng,36)
    return finish_biomass(e,'Brown lignin powder, residual fibres and a steel sample scoop',[1,4])
