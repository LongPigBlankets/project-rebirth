"""Construction supplies. Use the same kit and poster lighting as the joinery."""
import random
from math import cos, sin, pi, tau


def finish_supply(e, description):
    info = e.finish(description)
    info['stipple']['groups'][0]['labels'] = []
    return info


def supply_paint(e, name, *tones):
    """Local print colours from the construction references, dark to light."""
    steps = tuple((t, rb_lin(bytes.fromhex(col))) for t,col in
                  zip((.65,.92,9), tones if len(tones)>1 else tones*3))
    e.materials[name] = pw_toon_rgb('supply_'+name,steps)


def supply_detail(e, description, labels):
    info = finish_supply(e,description)
    info['revision'] = e.good+'_v2'
    dots = info['stipple']
    dots['groups'][0]['labels'] = labels
    dots.update(spacing_fraction=.013, dot_radius_fraction=.0024, strength=.24)
    return info


def wool_sample(e):
    """Face-specific colours keep the cut end and the shaded side distinct."""
    rng = random.Random(322)
    a,b,h = .385,.88,.4
    supply_paint(e,'wool_base','604016','98601c','c18620')
    e.block('batt',(-.43,.08,h/2),(.77,1.76,h),'wool_base',1,.031,True)
    # Overlapping tufts share the lay of the fibres, with shorter wisps splitting
    # away from each ridge. Build the locks in the tangent plane of each face.
    for face, colours in enumerate([('b97715','e6a22a','ffc34b','ffe490'),
                                    ('855112','ba7915','dfa22c','ffcd58'),
                                    ('573814','78511b','996623','bd862c')]):
        for k,col in enumerate(colours):
            supply_paint(e,'fibre%d_%d'%(face,k),col)
        half = a if face==1 else b
        cross = a if face==0 else h/2
        lanes = 14 if face==0 else 10
        for lane in range(lanes):
            pitch = 2*cross/lanes
            centre = -cross+(lane+.5)*pitch
            wave = rng.uniform(0,tau)
            def point(t,v,d):
                u = (2*t-1)*half
                v = max(-cross+.001,min(cross-.001,v))
                if face==0:
                    return (-.43+v,.08+u,h+d)
                if face==1:
                    return (-.43+u,.08-b-d,h/2+v)
                return (-.43+a+d,.08+u,h/2+v)
            for j in range(5 if face!=1 else 3):
                start = max(0,(j-rng.uniform(.2,.7))/(3 if face==1 else 5))
                stop = min(1,(j+rng.uniform(1.15,1.76))/(3 if face==1 else 5))
                rise = rng.uniform(.018,.047)
                bend = rng.uniform(-.83,.83)
                phase = rng.uniform(0,tau)
                shade = rng.choice((1,1,2))
                loops = []
                for k in range(19):
                    f = k/18
                    t = start+(stop-start)*f
                    arc = sin(pi*f)
                    line = centre+pitch*(.52*sin(15*t+wave)+.23*sin(28*t+phase)+bend*(2*f-1))
                    width = pitch*(.04+.85*arc**.73)
                    depth = (.002+rise*arc**.8)*(.83+.17*sin(11*f+wave))
                    loops.append([point(t,line+v*width,depth*d) for v,d in
                                  [(-1,-.2),(-.6,.52),(-.41,.93),(-.26,1),(.36,.57),(1,-.2)]])
                key = 'fibre%d_'%face
                tuft = e.loft('tuft',loops,key+str(shade),1)
                for tone in [0,2,3]:
                    tuft.data.materials.append(e.mat(key+str(tone)))
                for p in tuft.data.polygons:
                    if p.index>=2:
                        p.material_index = (1,2,3,0,1,1)[(p.index-2)%6]


def foam_sample(e):
    for key,colour in [('foam_top','f1efee'),('foam_cut','b9b9be'),('foam_side','858f9f'),
                       ('bead','f5f3f0'),('pore','959aa6'),('silk','fffaf1')]:
        supply_paint(e,key,colour)
    board = e.block('foam',(.4,-.28,.074),(.93,1.37,.148),'foam_top',2,.009,True)
    for key in ('foam_cut','foam_side'):
        board.data.materials.append(e.mat(key))
    for p in board.data.polygons:
        if p.normal.z<.4:
            p.material_index = 2 if p.normal.x>.6 else 1
    rng = random.Random(11)
    # Exposed foam beads along the fractured edge, denser at the corners.
    for side in (False,True):
        for j in range(5):
            for k in range(38 if not side else 54):
                u = .024*(k+.5*(j%2))+rng.uniform(-.003,.003)
                if rng.random() < (.81 if .32<u<.68 else .36):
                    continue
                r = rng.uniform(.004,.011)
                z = .023+.025*j+rng.uniform(-.004,.004)
                pt = (.865,-.942+u,z) if side else (-.041+u,-.965,z)
                e.pin('cell',pt,r,.003,'bead' if rng.random()>.27 else 'pore',2,'X' if side else 'Y',10)
    for points in [[(-.055,-.93),(-.055,.379),(.193,.39),(.042,.248),(.142,.268)],
                   [(.017,-.592),(.178,.257),(.257,.272)]]:
        e.loft('sheen',[[(x,y,z) for x,y in points] for z in (.1481,.149)],'silk',2)


def cargo_batt(e, x, y, z, width, length, height):
    """Compressed wool with split, rippled fibres on the top and cut ends."""
    a, b = width/2, length/2
    rng = random.Random(322)
    e.block('batt', (x,y,z+height/2), (width,length,height), 'enamel_gold', 1,
            .005, True)
    # Each lock has a tapered highlight and a darker underside.
    for face in (0,-1,1,2):
        along = a if abs(face)==1 else b
        across = a if face==0 else height/2
        n = 6 if face==0 else 3
        for i in range(n):
            sections = []
            wave = rng.uniform(0, tau)
            steps = 5
            for j in range(steps+1):
                t = j/steps
                u = (2*t-1)*along
                v = across*((2*i+1)/n-1)
                v += across/n*(.88*sin(11*t+wave)+.54*sin(20*t+wave)+.86*sin(12*t))
                r = across/n*(.24+.92*sin(pi*t)+.19*cos(22*t+wave))
                depth = .003*(.77+.51*sin(21*t+wave))*(.18+.82*sin(pi*t)**.3)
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
        cargo_batt(e,0,0,.035,.377,.793,.146)
        for z in (.018,.198):
            e.block('facing',(0,0,z),(.384,.80,.032),'enamel_white',2,.002)
        for y in (-.255,.255):
            for z in (.001,.215):
                e.block('band',(0,y,z),(.388,.046,.002),'rack_teal',3)
            for x in (-.193,.193):
                e.block('band',(x,y,.108),(.002,.046,.212),'rack_teal',3)
            e.block('seal',(.04,y,.2165),(.053,.049,.001),'steel',4)
    else:
        wool_sample(e)
        foam_sample(e)
        return supply_detail(e,'Mineral wool locks and a cut expanded foam board',[1,2])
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


def polished_metal(e, key, colours, normal_weight, position_weight):
    """A reflected light strip follows the turned metal and runs across milled faces."""
    steps = [(.25,'34303a'),(.54,colours[0]),(.71,colours[1]),(.81,colours[2]),
             (.84,'fff7df'),(.87,colours[2]),(.96,colours[1]),(9,colours[0])]
    mat = pw_toon_rgb('supply_'+key,[(t,rb_lin(bytes.fromhex(c))) for t,c in steps])
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    ramp = next(n for n in nodes if n.type=='VALTORGB')
    ramp.color_ramp.interpolation = 'LINEAR'
    geo = nodes.new('ShaderNodeNewGeometry')
    add = nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    for i,(socket,axis) in enumerate([('Normal',normal_weight),('Position',position_weight)]):
        dot = nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = axis
        links.new(geo.outputs[socket],dot.inputs[0])
        links.new(dot.outputs['Value'],add.inputs[i])
    links.new(add.outputs[0],ramp.inputs['Fac'])
    e.materials[key] = mat


def hinge_leaf(e, x):
    leaf = e.block('leaf',(x,.066,.041),(.287,1.02,.082),'satin',5,.015,True)
    leaf.data.materials.append(e.mat('recess'))
    leaf.data.materials.append(e.mat('bright'))
    for y in (-.274,.07,.41):
        # Cut through the leaf, widening towards a polished countersunk seat.
        bore = e.loft('drill',[[(x+r*cos(t),y+r*sin(t),z) for t in
                                (j*tau/40 for j in range(40))] for z,r in
                               [(-.01,.044),(.049,.044),(.079,.073),(.09,.073)]],'recess',5)
        mod = leaf.modifiers.new('Countersink','BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = bore
        bpy.context.view_layer.objects.active = leaf
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(bore,do_unlink=True)
        leaf.data.update()
        for p in leaf.data.polygons:
            if math.hypot(p.center.x-x,p.center.y-y)<.08 and p.normal.z<.95 and p.center.z>.001:
                p.material_index = 2 if p.normal.z>.4 else 1
        e.pin('shadow',(x,y,.008),.044,.01,'denim_dark',5,n=40)
    for side in (-1,1):
        e.block('milled_edge',(x+side*.123,.066,.0823),(.006,.98,.0006),'enamel_white',5)


def build_window_hardware():
    e = Machine('window_hardware',-28,35)
    polished_metal(e,'bright',('273142','8193a6','d3dbe0'),(-.39,-.39,.79),(0,.035,0))
    polished_metal(e,'gold',('734411','de9428','ffdb74'),(-.56,-.16,.72),(0,-.069,0))
    polished_metal(e,'satin',('333e51','85919a','ced3d5'),(-.25,-.22,.71),(-.058,.31,0))
    supply_paint(e,'recess','1b2432','344056','5b6b7a')
    e.block('backplate',(-.39,0,.063),(.41,1.22,.126),'bright',1,.056,True)
    e.block('gasket',(-.39,0,.126),(.37,1.175,.028),'recess',1,.013)
    e.block('trim',(-.39,0,.145),(.353,1.161,.034),'satin',1,.016)
    for y in (-.46,.46):
        e.pin('seat',(-.39,y,.163),.066,.007,'recess',2,n=40)
        e.pin('screw',(-.39,y,.171),.055,.015,'bright',2,n=40)
        e.pin('socket',(-.39,y,.179),.029,.003,'denim_dark',2,n=6)
    e.pin('boss',(-.39,.19,.184),.165,.082,'gold',3,n=64)
    e.pin('collar',(-.39,.19,.229),.144,.012,'recess',3,n=64)
    e.pin('neck',(-.39,.19,.305),.111,.185,'bright',4,n=64)
    for z in (.247,.337):
        e.pin('lip',(-.39,.19,z),.122,.016,'gold',4,n=64)
    lever = e.soft_loft('handle',[[(-.39+r*cos(t),y,z+.093*sin(t)) for t in
                      (i*tau/32 for i in range(32))] for y,r,z in
                      [(-.83,.048,.53),(-.805,.115,.535),(-.75,.132,.533),(-.53,.115,.512),
                       (-.07,.097,.434),(.14,.136,.422),(.269,.14,.418),(.312,.078,.418)]],
                       'gold',3)
    e.hosts.append(lever.name)
    for side in (-1,1):
        hinge_leaf(e,.56+side*.203)
    for j in range(5):
        y = .066+(j-2)*.205
        e.pin('knuckle',(.56,y,.103),.10,.184,'gold' if j%2 else 'bright',7,'Y',64)
        for end in (-1,1):
            e.pin('washer',(.56,y+end*.096,.103),.097,.008,'recess',7,'Y',48)
    e.pin('pin',(.56,.066,.103),.063,1.079,'gold',8,'Y',48)
    e.pin('pin_tip',(.56,-.475,.103),.043,.006,'bright',8,'Y',48)
    e.pin('pin_socket',(.56,-.479,.103),.024,.004,'denim_dark',8,'Y',6)
    return supply_detail(e,'Polished brass casement lever and countersunk steel hinge',[1,3,4,5,7])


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
    for name,colour in [('ochre','c38432'),('sand_mid','ecac4d'),('sun','ffce70'),
                        ('crest','ffe39a'),('grain_gold','f6bd57'),('grain_deep','cb8732'),
                        ('grain_light','ffe598'),('grain_dark','de9038')]:
        supply_paint(e,name,colour)
    supply_paint(e,'linen','94714e','d2ae7d','f9e2b7')
    supply_paint(e,'hem','c09562','e5c089','fff2ce')
    supply_paint(e,'fold','946839','ac7d48','d9ae75')
    # A series of slipped faces under a higher ridge. Use the same surface
    # for the displaced grains, including the small peak inside the bag.
    def mound(x,y,z,radius,height,wobble):
        def point(t,f):
            ripples = .069*sin(5*t+5*f)+.117*cos(3*t+f)+.024*sin(13*t)
            r = radius*(1-f**1.05)**.765*(1+wobble*ripples*min(1,.23+f*2.6))
            # A broad skirt trails away from the lip of the smaller slide.
            toe = max(0,-cos(t+.39))**3*(1-f)**4
            return (x+r*cos(t)+radius*(f*.061-.049*sin(8*f)-.146*toe),y+r*sin(t)*.89-.22*radius*toe,z+height*f)
        loops = [[point(j*tau/56,f) for j in range(56)] for f in
                 [0,.04,.11,.19,.32,.51,.63,.77,.89,.95,.984,.999]]
        heap = e.loft('sand',loops,'sun',1)
        e.hosts.append(heap.name)
        for key in ('ochre','sand_mid','crest'):
            heap.data.materials.append(e.mat(key))
        for p in heap.data.polygons:
            # Faceted windward slopes, with two lower toes catching the light.
            light = p.normal.dot(Vector((-.72,-.22,.62)))
            p.material_index = 1 if light<.11 else 2 if light<.43 else 0 if light<.84 else 3
        # Keep flecks small and warm so they read as grains rather than gravel.
        for j in range(int(470*radius)):
            t = rng.uniform(-pi,.09)
            f = rng.uniform(.012,.97)
            r = rng.uniform(.003,.009)*min(1,radius*2.1)
            colour = rng.choice(['grain_dark','grain_deep','grain_gold','grain_light'])
            e.pin('grain',point(t,f),r,r*1.55,colour,1,n=6)
    mound(-.32,.19,0,1.,1.12,1.)
    mound(-.46,-.481,.006,.52,.31,.87)
    for i in range(62):
        a = rng.uniform(-2.98,-.21)
        r = rng.uniform(.97,1.12)
        grain = e.pin('spill',(-.32+r*cos(a),.19+.89*r*sin(a),.006),rng.uniform(.006,.018),.012,
                      'sand_mid' if i%3 else 'sun',1,n=7)
        grain['outline_exempt'] = True
    x,y=.63,-.53
    # Lean the folds in alternating directions across the sack.
    rings = []
    for z,r,lean in [(0,.44,0),(.045,.49,.024),(.127,.453,.058),(.181,.393,.083),
                     (.206,.455,.043),(.267,.444,.003),(.313,.362,-.081),
                     (.354,.424,-.056),(.453,.374,.012),(.509,.354,.017),(.59,.383,.03)]:
        ring = []
        for j in range(40):
            a = tau*j/40
            radius = r*(1+.071*sin(5*a+9*z)+.041*cos(4*a+3*z))
            ring.append((x+radius*cos(a),y+radius*sin(a)*.85,z+lean*cos(a)+.023*sin(3*a)*sin(6*z)))
        rings.append(ring)
    sack = e.loft('sack',rings,'linen',2)
    e.hosts.append(sack.name)
    sack.data.materials.append(e.mat('fold'))
    for p in sack.data.polygons:
        if p.normal.z<-.53:
            p.material_index = 1
    def rim_loop(z,r):
        return [(x+r*cos(a),y+.85*r*sin(a),z+.026*sin(5*a)+.014*cos(3*a)+.031*cos(a))
                for a in (tau*j/12 for j in range(12))]
    rim = e.loft('folded_lip',[rim_loop(z,r) for z,r in
                 [(.51,.401),(.54,.451),(.65,.43),(.672,.38),(.652,.354),(.557,.319)]],'hem',3)
    rim.data.materials.append(e.mat('fold'))
    rim.data.materials.append(e.mat('pan_steel'))
    for p in rim.data.polygons:
        if p.index>=50:
            p.material_index = 2
        elif p.normal.z<-.35:
            p.material_index = 1
    mound(x,y,.572,.31,.215,.17)
    return supply_detail(e,'Fine sand with slipped faces and a folded canvas sack',[1,2,3])


def build_gypsum():
    e = Machine('gypsum',-36,20)
    # Stagger the tips of the layers to fracture the end across several planes.
    for key,col in [('chalk','f4e6d8'),('pearl','fff4e8'),('bed','e5d5c9'),
                    ('cleft','bdafa9'),('shadow','a19694'),('split','d1c2bb')]:
        supply_paint(e,key,col)
    outline = [(-.31,-.13),(-.225,-.253),(.139,-.249),(.31,-.18),(.339,.115),
               (.212,.23),(-.128,.261),(-.285,.192),(-.341,.063)]
    rng = random.Random(29)
    stations = []
    tips = [-.05,.033,.127,.14,.09,.146,.05,.005,-.022]
    for i,(x,s) in enumerate([(-1.03,.59),(-.929,.77),(-.812,.972),(-.44,1.),
                             (-.14,.984),(.24,.973),(.54,1.),(.833,.98),(1.07,.82)]):
        stations.append([(x+tips[j]*(1-i/3) if i<3 else x+rng.uniform(-.066,.066),
                          y*s+rng.uniform(-.015,.015),z*s+.047*x+rng.uniform(-.014,.014))
                         for j,(y,z) in enumerate(outline)])
    rock = e.loft('selenite',stations,'chalk',1)
    e.hosts.append(rock.name)
    tones = ['chalk','pearl','bed','cleft','split']
    for key in tones[1:]:
        rock.data.materials.append(e.mat(key))
    for p in rock.data.polygons:
        if p.index<2:
            p.material_index = 1
        else:
            i,j = divmod(p.index-2,len(outline))
            p.material_index = [3,3,4,2,0,0,0,2,4][j]
            if i<2:
                p.material_index = (i+j)%3
    # Each taper starts and ends in the rock. Break the dark seams midway
    # with short glints of freshly split crystal.
    for a,b in [(0,8),(8,7),(7,6),(6,5)]:
        out = Vector((0,outline[a][0]+outline[b][0],outline[a][1]+outline[b][1])).normalized()
        for j in range(3):
            strips = []
            first = rng.randint(2,4)
            last = rng.randint(6,8)
            for k in range(first,last+1):
                p,q = Vector(stations[k][a]),Vector(stations[k][b])
                t = (k-first)/(last-first)
                v = (j+.5+.35*sin(k*1.88+j)+rng.uniform(-.19,.19))/3
                width = .013+.197*sin(t*pi)
                rise = .002+.016*sin(pi*t)
                strips.append([p.lerp(q,v+i*width)+out*h*rise
                               for i,h in [(-1,-.3),(-.54,1),(.8,.65),(1,-.3)]])
            color = rng.choice(['pearl','chalk','bed'])
            band = e.loft('cleavage',strips,color,1)
            band.data.materials.append(e.mat('cleft' if j%2 else 'split'))
            for p in band.data.polygons:
                if p.index>=2 and (p.index-2)%4==0:
                    p.material_index = 1
    # Overlapping, angular spalls at the broken end.
    for j,(x,y,z,size) in enumerate([(-1.019,-.219,-.062,.162),(-.959,-.14,.056,.172),
                                    (-.946,-.048,-.138,.119)]):
        loops = []
        for dx,r in [(-.105,.53),(-.053,.83),(.109,1.)]:
            loops.append([(x+dx+rng.uniform(-.021,.021), y+size*r*cos(t),
                           z+size*r*.76*sin(t)) for t in (tau*i/6+j*.45 for i in range(6))])
        chip = e.loft('chip',loops,'pearl',1)
        for key in ('chalk','split','bed'):
            chip.data.materials.append(e.mat(key))
        for p in chip.data.polygons:
            p.material_index = 2 if p.normal.z<-.12 or p.normal.y<-.57 else (p.index+j)%2
    base = min(v.co.z for obj in e.k.col.objects for v in obj.data.vertices)
    for obj in e.k.col.objects:
        obj.data.transform(Matrix.Translation((0,0,-base)))
    return supply_detail(e,'Pearly gypsum with a split end and flaking cleavage planes',[])
