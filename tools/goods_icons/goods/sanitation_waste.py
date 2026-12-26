"""Waste streams. Open samples for the icons, sealed drums for handling."""
from math import cos, sin, pi, tau, sqrt
from mathutils import Matrix, Vector


def waste_kit(key, elevation):
    e = MarketGoods(key, elevation)
    for name, tones in {
        'enamel':'254053 52758d 91b0c4', 'edge':'6f8598 bbd0da fff3d9',
        'rubber':'0c1825 192e40 375471', 'ink':'111e2e',
        'safety':'ae5209 f4a70c ffc939', 'acid':'112e18 346516 7fab22',
        'pool':'285111', 'glint':'fff1ce', 'claywater':'4e453d 827b69 b6aa8b',
        'silt':'301e19 603621 985328', 'light silt':'80411a c57e34 f7bb67',
        'foam':'b7a687 ebd6ad fff1cd', 'shadow':'101c2b 1c2a3a 283c50',
    }.items():
        supply_paint(e, name, *tones.split())
    return e


def waste_warning(e, center, scale):
    # Wrap the printed skull and bones onto the curved face between the hoops.
    def emblem(points, tone='ink', r=.959):
        def xyz(x,z,d):
            a=x*scale - (0 if e.small else .12)
            return (d*sin(a),-d*cos(a),center+scale*z)
        e.loft('hazard stencil', [[xyz(x,z,d) for x,z in points] for d in (r-.014,r)], tone, 5)
    def spot(x,z,u,v,t='ink',r=.962):
        n=10 if e.small else 28
        emblem([(x+u*cos(tau*i/n),z+v*sin(tau*i/n)) for i in range(n)],t,r)
    # Short strips keep the large convex mark flush with the drum.
    for i in range(20):
        strip=[]
        for j in (i,i+1):
            a=pi*(.003+.994*j/20)
            x=.359*cos(a)
            strip.extend([(x,.189-.262*sin(a)),(x,.189+.293*sin(a))])
        emblem(strip[:2]+strip[2:][::-1])
    for s in (-1,1):
        spot(.144*s,.166,.088,.091,'safety',.978)
        for i in range(6):
            x=-.386+i*.129
            emblem([(a,z+s*.48*a-.303) for a,z in
                    [(x,-.031),(x,.031),(x+.13,.031),(x+.13,-.031)]])
        for side in (-1,1):
            for dz in (-.04,.04):
                spot(side*.393-s*dz*.48,-.303+s*side*.19+dz,.051,.051)
    for x in (-.129,-.043,.043,.129):
        emblem([(x+dx,z) for dx,z in [(-.033,-.122),(.033,-.122),(.033,.018),(-.033,.018)]])
    emblem([(-.044,-.009),(0,.081),(.044,-.009)],'safety',.981)


def waste_scale(e, width):
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((width,1,1,1)))


def waste_shine(e, prefix, elevation, streaks, tone, arch=0):
    # Fit tapered highlights to the actual curved stream, away from the metal.
    from mathutils.bvhtree import BVHTree
    parts=[ob for ob in e.k.col.objects if ob.name.startswith(prefix)]
    meshes=[BVHTree.FromPolygons([v.co for v in ob.data.vertices],
            [list(f.vertices) for f in ob.data.polygons]) for ob in parts]
    a=elevation*pi/180
    front=Vector((0,-cos(a),sin(a)))
    up=Vector((0,sin(a),cos(a)))
    for x,z,u,v,w in streaks:
        strips=[]
        for j in range(25):
            t=j/24
            band=[]
            # Subdivide across a broad highlight too. A single quad between its
            # edges can disappear inside the convex section of a rounded roll.
            span=8 if arch else 1
            for i in range(span+1):
                sign=2*i/span-1
                arc=(.008 if arch else .01)+sin(pi*t)
                px=x*(1-t)+u*t
                height=z*(1-t)+v*t
                if arch:
                    height+=arc*(arch+sign*w*(1.21-.84*t))
                else:
                    px+=(.024+sign*w)*arc
                start=Vector((px,0,0))+up*height+front*4
                hits=[tree.ray_cast(start,-front) for tree in meshes]
                points=[p for p,_,_,d in hits if d is not None]
                if points:
                    band.append(max(points,key=lambda p:p.dot(front)))
            if len(band)==span+1:
                strips.append([p+front*.012 for p in band]+[p-front*.01 for p in reversed(band)])
        if len(strips)>2:
            e.loft('wet highlight',strips,tone,3)


def waste_drum(e):
    toxic=e.good=='toxic_sludge'
    n=24 if e.small else 96
    h=2.64 if e.small else 2.24
    wall='safety' if toxic else 'enamel'
    trim='rubber' if toxic else 'edge'
    fill={'sludge':'silt','wastewater':'claywater','toxic_sludge':'acid'}[e.good]
    for i,(lo,hi) in enumerate(((.026,.24),(.24,.775),(.775,.98))):
        tone=fill if e.small and not toxic and i==1 else wall
        e.pin('steel panel',(0,0,h*(lo+hi)/2),.953,(hi-lo)*h,tone,1,n=n)
    for z in (.049,h*.24,h*.775,h-.05):
        e.pin('reinforcing band',(0,0,z),.999,.091,trim,2,n=n)
    if toxic:
        waste_warning(e,h*.506,.99 if e.small else .915)
    if e.small:
        e.pin('lid',(0,0,h-.002),.928,.036,wall,1,n=n)
        e.pin('bung',(0,-.59,h+.037),.131,.054,trim,2,n=12)
        e.pin('plug',(0,-.59,h+.073),.077,.025,'edge',2,n=6)
        return e.done('Closed waste drum with stream identification',[1,2,5] if toxic else [1,2])
    e.ring('rolled lip',(0,0,h+.008),(0,0,1),.901,.987,.029,'edge',2)
    e.pin('surface',(0,0,h+.008),.909,.016,'pool',3,n=n)
    for x,y,r in [(-.24,.17,.275),(.347,.27,.173),(.12,-.31,.135),(-.524,-.235,.091)]:
        e.oval((x,y,h-.018),(r,r,r),fill,3)
        e.oval((x-.4*r,y-.56*r,h-.018+.722*r),(.193*r,.138*r,.119*r),'glint',3,-.43)
    # A vertical break in the reflection at each hoop shows the curved enamel.
    for bottom,top in ((.097,.486),(.603,1.677),(1.788,2.135)):
        e.loft('enamel reflection', [[(r*sin(a),-r*cos(a),z) for r,z in
               ((.947,bottom),(.96,bottom),(.96,top),(.947,top))]
               for a in [-.921+i*.02 for i in range(10)]], 'glint', 1)
    # A large bead folds over the top hoop, with a thin trailing stream.
    before=set(e.k.col.objects)
    rings=[]
    for z,r,w in [(0,1.048,.15),(.12,1.032,.128),(.21,.993,.057),(.67,1,.043),(.945,.989,.046),
                  (1.076,1,.057),(1.162,1,.146),(1.29,1,.128),(1.66,1,.078),
                  (2.05,.984,.121),(2.21,.988,.215),(2.29,.944,.298),(2.282,.809,.184),(2.215,.713,.105)]:
        rings.append([(w*cos(a),-r+min(w,.085)*sin(a),z) for a in [tau*j/24 for j in range(24)]])
    e.soft_loft('overflow',rings,fill,3)
    e.oval((-.071,-1.065,1.242),(.019,.014,.056),'glint',3,-.06)
    e.oval((.054,-1.07,.041),(.356,.417,.065),fill,3,-.04)
    e.oval((-.074,-1.106,.159),(.028,.021,.053),'glint',3,.11)
    e.layout(before,(0,0,0),.716)
    # Retain a round cross-section. The centred square canvas needs side margins.
    info=e.done('Yellow hazard drum with toxic residue',[1,2,3,5])
    info['revision']='toxic_sludge_v3'
    return info


def build_toxic_sludge():
    return waste_drum(waste_kit('toxic_sludge',14))


def waste_axis(e, previous, mouth, heading, incline=0):
    # Author fittings along Z, leaving the rim at zero, then orient the assembly.
    m = Matrix.Translation(mouth) @ Matrix.Rotation(heading,4,'Z') @ Matrix.Rotation(pi/2+incline,4,'X')
    for ob in set(e.k.col.objects)-previous:
        ob.data.transform(m)


def build_sludge():
    e=waste_kit('sludge',22)
    if e.small:
        return waste_drum(e)
    # Hollow shell, rolled rims and a shaded interior.
    e.spin((0,0),[(0,-1.72),(.91,-1.72),(.91,-.02),(.849,-.02),(.849,-1.68),(0,-1.68)],'enamel',1)
    e.spin((0,0),[(0,-1.65),(.845,-1.65),(.845,-.023),(.835,-.023),(.835,-1.64),(0,-1.64)],'shadow',1)
    for z in (-1.69,-1.21,-.51,-.044):
        e.spin((0,0),[(.846,z-.054),(.94,z-.054),(.961,z-.035),(.961,z+.031),
                       (.941,z+.057),(.846,z+.057),(.846,z-.054)],'edge',2)
    waste_axis(e,set(),(-.161,-.19,.949),-.59,.032)
    # Slow discharge buckles as it meets the floor. Vary the crest, width
    # and bend of each overlapping fold independently along the spill.
    supply_paint(e,'wet clay','2d1e19','623620','874622')
    supply_paint(e,'wet shine','f5af51')
    supply_paint(e,'warm sheen','d58a39')
    def fold(profile):
        sections=[]
        for x,y,high,w in profile:
            low=max(.014,.64*y+.183)
            z=(high+low)*.5
            depth=(high-low)*.5
            sections.append([(x+w*cos(a),y,z+depth*sin(a)) for a in
                             (tau*j/20 for j in range(20))])
        e.soft_loft('rolling clay',sections,'wet clay',3)
    # The darker mass under the rolls is visible between their crests.
    fold([(.25,.78,.94,.39),(.03,.39,.91,.64),(-.15,-.04,.765,.75),
          (-.28,-.43,.6,.69),(-.37,-.69,.424,.683),(-.56,-.97,.33,.87),
          (-.55,-1.25,.244,.81),(-.52,-1.419,.166,.42)])
    fold([(.144,.54,1.014,.218),(.027,.329,1.156,.291),(-.18,.123,1.073,.275),
          (-.245,-.135,.946,.201),(-.563,-.24,1.059,.318),(-.588,-.424,.919,.294),
          (-.616,-.595,.576,.184),(-.871,-.768,.566,.268),(-.961,-1.06,.376,.124)])
    fold([(.463,.418,.865,.179),(.32,.15,1.024,.276),(.068,-.03,.985,.296),
          (-.075,-.21,.768,.201),(-.316,-.382,.777,.228),
          (-.524,-.62,.499,.286),(-.46,-.928,.278,.206)])
    fold([(.361,.145,.691,.163),(.349,-.107,.785,.25),(.159,-.303,.681,.197),
          (-.037,-.448,.918,.37),(-.264,-.722,.884,.354),(-.343,-.84,.561,.239),
          (-.474,-1.07,.499,.313),(-.604,-1.31,.37,.37),(-.704,-1.548,.174,.192)])
    fold([(.306,-.209,.534,.115),(.191,-.48,.621,.255),(.154,-.628,.481,.225),
          (.1,-.823,.516,.228),(.193,-.951,.464,.24),(.163,-1.07,.312,.28),(.391,-1.29,.221,.111)])
    # Short rounded toes and a low scalloped skirt where the thick sludge settles.
    for x,y,z,rx,ry,rz,tilt in [
        (-.564,-1.123,.111,.884,.493,.169,0),
        (-1.107,-1.136,.141,.397,.355,.234,-.192),
        (-.974,-.93,.174,.354,.302,.257,-.07),
        (-.677,-1.396,.15,.479,.278,.172,-.06),
        (-.191,-1.272,.23,.428,.351,.215,.157),
        (.287,-1.231,.14,.417,.287,.186,.172),
        (-.106,-1.497,.123,.418,.269,.176,-.179)]:
        e.oval((x,y,z),(rx,ry,rz),'wet clay',3,tilt,name='rolling clay')
    waste_shine(e,'rolling clay',22,[
        (-.498,.126,.034,.513,.071),(-.326,.802,-.083,.98,.045),
        (-.805,.329,-.541,.559,.051),(.001,.709,.297,.864,.047),
        (-1.288,-.198,-.985,-.122,.054),(-.067,-.468,.252,-.37,.045)
    ],'wet shine',arch=.078)
    waste_shine(e,'rolling clay',22,[
        (-.833,-.333,-.468,-.274,.049),(.052,-.05,.201,-.083,.03)
    ],'warm sheen',arch=.043)
    waste_scale(e,.951)
    info=e.done('Heavy sludge folding into a lobed pool below a tipped steel drum',[1,2])
    info['revision']='sludge_v3'
    return info


def build_wastewater():
    e=waste_kit('wastewater',18)
    if e.small:
        return waste_drum(e)
    # Quarter bend with a bolted flange. The barrel of the fitting is hollow.
    mouth=Vector((.068,-.235,1.16))
    heading=.635
    e.spin((0,0),[(0,-.96),(.704,-.96),(.704,-.073),(.62,-.073),(.62,-.935),(0,-.935)],'enamel',1)
    e.spin((0,0),[(0,-.91),(.611,-.91),(.611,.03),(.604,.03),(.604,-.9),(0,-.9)],'shadow',1)
    e.spin((0,0),[(.612,-.21),(.796,-.21),(.826,-.173),(.826,-.023),(.799,.006),
                   (.612,.006),(.612,-.21)],'enamel',2)
    e.spin((0,0),[(.609,0),(.796,0),(.787,.024),(.609,.024),(.609,0)],'edge',2)
    for i in range(10):
        a=i*tau/10
        e.pin('hex head',(.709*cos(a),.709*sin(a),.053),.065,.081,'edge',4,n=6)
    # Curvature in local YZ takes the supply upwards behind the outlet.
    bend=[]
    for j in range(25):
        a=j*pi/48
        bend.append([(.704*cos(b),.837-(.837-.704*sin(b))*cos(a),-.776-(.837-.704*sin(b))*sin(a))
                    for b in [tau*k/64 for k in range(64)]])
    ob=e.loft('cast elbow',bend,'enamel',1)
    for f in ob.data.polygons:f.use_smooth=True
    waste_axis(e,set(),mouth,heading)
    before=set(e.k.col.objects)
    path=[(-.54,.916,.436,.272),(-.26,.884,.541,.303),(.056,.877,.526,.291),
          (.289,.801,.511,.248),(.493,.653,.469,.229),(.698,.379,.456,.196),
          (.804,.142,.475,.18),(.831,.038,.57,.19)]
    sections=[]
    for j,(t,z,w,r) in enumerate(path):
        v=Vector(path[min(j+1,len(path)-1)][:2])-Vector(path[max(j-1,0)][:2])
        dy,dz=v.normalized()
        sections.append([(w*cos(a),-t+r*dz*sin(a),z+r*dy*sin(a)) for a in [tau*i/32 for i in range(32)]])
    e.soft_loft('outfall',sections,'claywater',3)
    e.layout(before,(mouth.x,mouth.y,0),heading)
    for i,(x,y,u,v) in enumerate([(.395,-.919,.987,.652),(.45,-.923,.776,.47),(.46,-.931,.673,.371)]):
        e.oval((x,y,.015+.018*i),(u,v,.029),'foam' if i==1 else 'claywater',3)
    for x,y,r in [(.07,-1.159,.137),(.23,-1.27,.182),(.41,-1.32,.092),(.867,-1.161,.106),
                  (1.039,-.905,.143),(1.189,-.708,.073),(-.208,-.765,.084)]:
        e.oval((x,y,.068),(r,r,r),'foam',4)
        e.oval((x-.357*r,y-.487*r,.068+.788*r),(.24*r,.157*r,.152*r),'glint',4)
    waste_shine(e, 'outfall', 18, [
        (-.097,1.04,.33,.63,.037), (.227,1.03,.618,.57,.034),
        (.32,.551,.449,.234,.029)], 'foam')
    waste_scale(e,.979)
    return e.done('Cloudy effluent from a flanged drainpipe',[1,2,3,4])


def build_solid_rubbish():
    e=waste_kit('solid_rubbish',13)
    supply_paint(e,'sack','101a29','263a4b','4b6476')
    supply_paint(e,'foil','456071','9cb0b0','ffebbf')
    supply_paint(e,'apple','172f1b','395921','789233')
    supply_paint(e,'redcan','721f12','c3341c','ee552a')
    # The cut edge of the torn film rises away from the base across the front.
    loops=[]
    for z,r in [(0,.982),(.18,1.01),(.47,.968),(.84,.886),(1.06,.794),
                (1.258,.557),(1.438,.197),(1.5,.113)]:
        ring=[]
        for j in range(48):
            a=j*tau/48
            w=r*(1+.074*cos(9*a+.52*z)+.067*sin(16*a-.62*z)+.023*cos(5*a+3*z))
            edge=max(0,cos(a)-.438)
            lip=edge*(1.43+.18*sin(16*a)+.078*cos(23*a))
            h=z+lip*max(0,1-z/1.175)
            ring.append((w*sin(a)+.034*sin(z*8),-.74*w*cos(a),h))
        loops.append(ring)
    sack=e.loft('torn bin liner',loops,'sack',1)
    sack.data.materials.append(e.mat('ink'))
    sack.data.polygons[0].material_index=1
    # No bright underside across the tear.
    for face in sack.data.polygons:
        if len(face.vertices)>10:
            face.material_index=1
    # Recessed shadow between the torn film and discarded items.
    e.oval((0,-.302,.413),(.842,.384,.451),'ink',1)
    for side in (-1,1):
        e.loft('gathered plastic', [[(side*(x+u),y,z+v) for u,y,v in
            [(-w,-.065,-.031),(w,-.119,.046),(w*.95,.045,.062),(-w,.106,-.053)]]
            for x,z,w in [(.033,1.471,.068),(.278,1.54,.187),(.21,1.76,.157),(.167,1.769,.134)]],
            'sack',2)
    e.oval((0,-.027,1.479),(.165,.136,.097),'rubber',2,.03)
    e.oval((-.038,-.137,1.496),(.078,.026,.022),'edge',2,-.16)
    waste_shine(e,'torn bin liner',13,[
        (-.084,1.415,-.385,.97,.073),(.1,1.404,.484,1.09,.039),
        (.12,1.38,.204,.979,.043),(-.475,1.211,-.755,.874,.035)],'rubber')
    waste_shine(e,'torn bin liner',13,[(-.262,1.277,-.683,.961,.037)],'edge')
    before=set(e.k.col.objects)
    # Dented tin with folded side, pressed end and ring pull.
    e.loft('dented tin', [[(.189*cos(a)*w,.19*sin(a)*w,z) for a in [j*tau/32 for j in range(32)]
            for w in [1-depth*(.57+.43*sin(4*a))]]
            for z,depth in [(-.534,0),(-.32,.058),(-.271,.399),(-.162,.08),(0,0)]],'redcan',3)
    for z in (-.532,0):
        e.pin('rim',(0,0,z),.195,.028,'foil',4,n=48)
    e.ring('seam',(0,0,.017),(0,0,1),.162,.191,.019,'edge',4)
    e.pin('opening',(0,-.074,.022),.061,.015,'ink',4,n=28)
    e.ring('pull tab',(0,.043,.035),(0,0,1),.034,.063,.021,'edge',4)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Scale(1.19,4))
    waste_axis(e,before,(-.639,-1.014,.241),-.806,.239)
    before=set(e.k.col.objects)
    e.spin((0,0),[(0,-.802),(.128,-.802),(.151,-.78),(.151,-.373),(.141,-.312),
                   (.083,-.204),(.071,-.144),(.069,-.059),(.087,-.054),(.087,0),
                   (.055,0),(.055,-.105),(0,-.105)],'apple',5)
    e.pin('bottle mouth',(0,0,-.011),.055,.012,'ink',5,n=36)
    e.ring('glass lip',(0,0,-.012),(0,0,1),.066,.091,.024,'leaf',5)
    e.oval((-.06,.13,-.514),(.024,.018,.144),'glint',5)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Scale(1.19,4))
    waste_axis(e,before,(.716,-.965,.252),.917,.344)
    # Bent corrugated packaging with visible flutes on the exposed edge.
    before=set(e.k.col.objects)
    for z in (0,.038):
        e.loft('linerboard', [[(x,y,z+d+h) for y,d in [(-.14,0),(.164,0),(.164,.012),(-.14,.012)]]
                              for x,h in [(-.368,.019),(-.117,.064),(.13,.016),(.329,.024)]],'husk',6)
    for j in range(19):
        x=-.353+j*.037
        h=.06-.184*abs(x+.117) if x<.13 else .016+.04*(x-.13)
        e.rod((x,-.129,h+.024),(x+.033,-.129,h+.024),.013,'umber',6,n=6)
    e.layout(before,(-.221,-1.144,.05),.695)
    for j,path in enumerate([[(.27,.251),(.247,.075),(.119,.026),(.019,.058)],
                             [(.27,.25),(.365,.028),(.573,.016),(.605,.067)],
                             [(.27,.259),(.43,.106),(.657,.081),(.853,.024)]]):
        loops=[]
        for i,(x,z) in enumerate(path):
            y=-1.177+i*(.056 if j==2 else -.054)
            w=[.035,.074,.068,.012][i]
            loops.append([(x+dx,y+dy,z+dz) for dx,dy,dz in
                          [(-.012,-w,-.032),(.012,w,-.032),(.03,w,.027),(-.03,-w,.027)]])
        e.soft_loft('discarded peel',loops,'safety',7)
    e.oval((.27,-1.177,.226),(.056,.055,.061),'safety',7)
    waste_scale(e,.921)
    return e.done('Mixed household refuse spilling from a torn sack',range(1,8))
