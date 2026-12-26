"""Three parallel tankhouse sheds. The shared valleys drain at the south piers."""
from math import atan2, cos, sin, sqrt
from equipment import SIDES, cage, deck, material, open_wall, palette, rail, rgb
from envelope import glazing

FRONT = -10.89
RUN = 37.4
REAR = FRONT + RUN
MID = FRONT + RUN/2
CENTRES = (-12.72, -7.01, -1.30)
HALF = 2.855
PIERS = [x-HALF for x in CENTRES] + [CENTRES[-1]+HALF]
EAVE = 16.43
# Offset crowns give one short, steep face and one longer glazed face.
OFFSET = -1.66
CAP = .245
RISE = 3.29
RIDGE = EAVE + RISE
GALLERY = 9.017
SPAN = 4.38
SPRING = 14.78
BRICK = 'tankhouseBrick'


def finishes():
    # Keep the verified clear glass slot on the wall lights. The roof has a
    # heavier wire-glass tint with some variation between replacement lights.
    for key, shade, density in [('clear','41634D',.115), ('clear:1.01','456C57',.245),
                                 ('clear:1.02','627B5B',.29), ('clear:1.03','375749',.22)]:
        mat = material(key)
        mat.diffuse_color = (*rgb(shade), .42)
        for n in mat.node_tree.nodes:
            if n.type == 'MIX_SHADER':
                n.inputs[0].default_value = density
            if n.type == 'BSDF_TRANSPARENT':
                n.inputs[0].default_value = (.78,.94,.82,1)
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value = (*rgb(shade),1)
                n.inputs['Roughness'].default_value = .21

    # Running bond in metres. Keep the kit's edge shading and surface wear.
    palette[BRICK] = '914C36'
    tree = material(BRICK).node_tree
    link = tree.links.new
    def node(kind,x,y):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = (x,y)
        return n
    rotate = node('VectorRotate',-1180,790)
    rotate.inputs['Axis'].default_value = (1,0,0)
    rotate.inputs['Angle'].default_value = -1.57079633
    link(tree.nodes.get('Texture Coordinate').outputs['Object'],rotate.inputs[0])
    brick = node('TexBrick',-925,830)
    link(rotate.outputs[0],brick.inputs[0])
    for key, color in [('Color1','AD5E43'),('Color2','703D2F'),('Mortar','B09882')]:
        brick.inputs[key].default_value = (*rgb(color),1)
    for key, value in [('Scale',1),('Mortar Size',.008),('Mortar Smooth',.003),
                       ('Brick Width',.33),('Row Height',.145)]:
        brick.inputs[key].default_value = value
    ao = next(n for n in tree.nodes if n.type=='AMBIENT_OCCLUSION')
    mix = node('MixRGB',-597,777)
    mix.inputs[0].default_value = .78
    link(ao.inputs['Color'].links[0].from_socket,mix.inputs[1])
    link(brick.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],ao.inputs['Color'])
    normal = node('Bump',-186,-385)
    normal.invert = True
    normal.inputs['Distance'].default_value = .012
    bs = tree.nodes.get('Principled BSDF')
    link(bs.inputs['Normal'].links[0].from_socket,normal.inputs['Normal'])
    link(brick.outputs['Fac'],normal.inputs['Height'])
    link(normal.outputs[0],bs.inputs['Normal'])


def section(m, x, y, depth, outline, k):
    """Extrude a counter-clockwise XZ profile towards the front."""
    m.m.solid([[(x+u,v,z) for u,z in outline] for v in (y+depth/2,y-depth/2)],k)


def arch(m, x):
    f = FRONT
    a = SPAN/2
    radius = 3.4
    def crown(u):
        return SPRING + .14 + sqrt(radius**2-u*u)-sqrt(radius**2-a*a)

    # Eight vertical lights terminate against the same segmental arc as the
    # masonry soffit. A short straight jamb gives the end lights usable depth.
    base = GALLERY+.18
    m.group('Tankhouse / segmental arches')
    m.box(x,f-.05,base-.18,SPAN,.44,.18,'stone')
    m.group('Window glass')
    m.box(x,f+.06,base,SPAN,.009,SPRING-base,'clear')
    m.window_bays.append((f,0,x,base,SPAN,SPRING-base,8,8))
    for i in range(8):
        u = a*(i-3.5)/4
        m.window_bays.append((f,0,x+u,SPRING,SPAN/8,crown(u)-SPRING,1,1))
    for i in range(24):
        l,r = a*(i-12)/12,a*(i-11)/12
        p,q = (l,crown(l)),(r,crown(r))
        m.group('Window glass')
        section(m,x,f+.06,.009,[(l,SPRING),(r,SPRING),q,p],'clear')
        m.group('Tankhouse / segmental arches')
        section(m,x,f,.32,[p,q,(r,EAVE),(l,EAVE)],BRICK)
        # Deep wedges with a pale outer drip course. Mortar is visible in
        # the recessed joints, including the two abutments.
        def edge(u,h):
            return u*(1+h/radius),crown(u)+h*sqrt(1-(u/radius)**2)
        for b,t,mat,d in [(-.045,.018,'viridian',.11),(.018,.082,'stone',.37),
                          (.082,.35,'clay' if i%4 else 'brick',.406),(.35,.40,'concrete',.44)]:
            section(m,x,f,d,[edge(l+.005,b),edge(r-.005,b),edge(r-.005,t),edge(l+.005,t)],mat)

    m.group('Tankhouse / cast sashes')
    for i in range(9):
        u = (i-4)*SPAN/8
        m.box(x+u,f+.009,base,.091 if i%4==0 else .047,.128,crown(u)-base,'viridian')
        z = base+(SPRING-base)*i/8
        m.box(x,f+.006,z-.029,SPAN,.108,.058 if i%4 else .093,'viridian')
        if i%4==0:
            m.box(x+u,f-.057,base,.034,.019,crown(u)-base,'bronze')
    for s in SIDES:
        m.box(x+s*(a+.108),f-.105,SPRING-.105,.395,.357,.208,'stone')
        m.box(x+s*(a+.106),f-.161,base,.14,.059,SPRING-base-.105,'brick')


def masonry(m):
    f = FRONT
    m.group('Tankhouse / masonry and service doors')
    for x in CENTRES:
        m.group('Tankhouse / masonry and service doors')
        for s in SIDES:
            m.box(x+s*(HALF+SPAN/2)/2,f,.11,HALF-SPAN/2,.32,EAVE-.11,BRICK)
        if x == CENTRES[1]:
            for s in SIDES:
                m.box(x+s*SPAN/4,f,.113,SPAN/2-.015,.12,4.11,'viridian')
                for j in range(10):
                    m.box(x+s*(j+.5)*SPAN/20,f-.072,.14,.042,.061,4.08,'duck')
                for b in [.15,2.08,4.11]:
                    m.box(x+s*SPAN/4,f-.101,b,SPAN/2,.084,.113,'gun')
                m.box(x+.147*s,f-.18,1.32,.05,.095,.385,'brass')
            # One soldier course between the door head and upper light.
            head = .113 + 4.11
            course = .34
            sill = head + course + .081
            m.box(x,f,head,SPAN,.31,course,'mortar')
            step = SPAN/32
            for i in range(32):
                shade = (.91,1,1.1,1,.91,1.1,.77,1,1)[i%9]
                m.box(x+(i-15.5)*step,f-.141,head+.007,step-.012,.083,
                      course-.014,'brick:'+str(shade),.005)
        else:
            sill = 1.57
            m.box(x,f,.11,SPAN,.32,sill-.191,BRICK)
        glazing(m,0,x,sill,SPAN,8.47-sill,8,6 if sill>4 else 9,axis=f)
        m.box(x,f,8.606,SPAN,.32,GALLERY-8.606,BRICK)
        arch(m,x)
        m.group('Tankhouse / gable coping')
        for y,q in [(f,-1),(REAR,1)]:
            section(m,x,y,.32,[(-HALF,EAVE),(HALF,EAVE),(OFFSET+CAP,RIDGE),(OFFSET-CAP,RIDGE)],BRICK)
            m.box(x,y+.16*q,EAVE-.084,2*HALF,.126,.121,'stone')
            for s in SIDES:
                m.beam((x+OFFSET+s*CAP,y+.181*q,RIDGE),(x+s*HALF,y+.181*q,EAVE),.165,.19,'gun')
                m.beam((x+OFFSET+s*CAP,y+.163*q,RIDGE-.295),(x+s*(HALF-.31),y+.163*q,EAVE),.083,.085,'clay')
    m.group('Tankhouse / folded side sheets')
    for s in SIDES:
        u = -7.01+s*3*HALF
        open_wall(m,s,u,f+.16,REAR-.16,2.04 if s>0 else .11,EAVE,'ivory',
                  [(f+(j+.5)*RUN/7,b,4.18,4.82,6,6) for j in range(7) for b in (2.23,9.43)])
        for b,h,k in [(.11,1.28,'concrete'),(1.39,.139,'gun'),(8.64,.29,'viridian'),(16.08,.32,'gun')]:
            if s<0 or b>=2.04:
                m.box(u,MID,b,.289,RUN-.32,h,k)
                continue
            for a,c in [(f+.16,22.38),(25.02,REAR-.16)]:
                m.box(u,(a+c)/2,b,.289,c-a,h,k)
        if s>0:
            for a,c in [(f+.16,22.38),(25.02,REAR-.16)]:
                m.box(u,(a+c)/2,1.529,.21,c-a,.511,'ivory')
            m.group('Caster blank / east')
            m.box(u,23.70,.11,.289,2.64,1.28,'concrete')
            m.box(u,23.70,1.39,.289,2.64,.65,'ivory')
            m.group('Tankhouse / folded side sheets')
        for j in range(1,7):
            m.box(u+s*.084,f+j*RUN/7,.11,.19,.224,EAVE-.11,'stone')
    for x in CENTRES:
        if x==-7.01:
            m.box(x,REAR,3.13,2*HALF,.32,EAVE-3.13,BRICK)
            for a,c in [(x-HALF,-9.25),(-6.71,x+HALF)]:
                m.box((a+c)/2,REAR,.11,c-a,.32,3.02,BRICK)
            m.group('Caster blank / north')
            m.box(-7.98,REAR,.11,2.54,.32,3.02,BRICK)
            m.group('Tankhouse / folded side sheets')
        else:
            m.box(x,REAR,.11,2*HALF,.32,EAVE-.11,BRICK)
        for b in (.11,8.64,16.08):
            m.box(x,REAR+.18,b,2*HALF,.17,.26,'stone')


def roof(m,x):
    step = RUN/35
    for s in SIDES:
        run = HALF-s*OFFSET-CAP
        origin = x+OFFSET+s*CAP
        pitch = atan2(RISE,run)
        angle = (0,s*pitch,0)
        def slope(u,y,offset,w,d,h,k):
            m.rot(origin+s*u,y,RIDGE-u*RISE/run+offset,w/cos(pitch),d,h,k,angle)
        for i in range(35):
            y = FRONT+(i+.5)*step
            for j in range(4):
                u = run*(j+.5)/4
                # The short face is too steep for vertical vents. Flash them
                # into the long slope, centred between successive trusses.
                if s==1 and i%5==2 and j==1:
                    m.group('Tankhouse / ventilators')
                    slope(u,y,0,run/4,step,.087,'steel')
                    z = RIDGE-RISE*u/run
                    v = origin+s*u
                    m.cyl(v,y,z-.52,.221,1.28,'galv')
                    for h,r,d,k in [(.34,.266,.085,'gun'),(.752,.292,.24,'iron'),(.98,.368,.064,'silver')]:
                        m.cyl(v,y,z+h,r,d,k)
                    for t in range(3):
                        m.cyl(v,y,z+.761+.078*t,.332,.034,'steel',20)
                    m.cyl(v,y,z+1.044,.375,.111,'gun',24,.147)
                else:
                    m.group('Window glass')
                    tint = (i*3+j*5+int(x*10))%13
                    slope(u,y,0,run/4,step,.012,'clear:1.02' if tint<2 else 'clear:1.03' if tint==7 else 'clear:1.01')
        m.group('Tankhouse / glazing bars')
        for i in range(36):
            y = FRONT+i*step
            slope(run/2,y,.045,run,.102 if i%5==0 else .057,.086,'gun')
            if i%5==0:
                slope(run/2,y,.104,run,.064,.021,'galv')
        for j in range(1,4):
            slope(j*run/4,MID,0,.049,RUN,.092,'viridian')
        for y in (FRONT-.151,REAR+.151):
            slope(run/2,y,.053,run,.31,.12,'steel')
    m.group('Tankhouse / chamfered ridge caps')
    m.box(x+OFFSET,MID,RIDGE-.093,2*CAP+.104,RUN+.63,.184,'gun')
    m.box(x+OFFSET,MID,RIDGE+.091,2*CAP+.118,RUN+.65,.051,'galv')
    for i in range(8):
        m.box(x+OFFSET,FRONT+i*RUN/7,RIDGE+.142,2*CAP+.132,.065,.031,'steel')


def structure(m):
    m.group('Tankhouse / king post trusses')
    for j in range(8):
        y = FRONT + .32 + j*(RUN-.64)/7
        for p in PIERS:
            u = max(PIERS[0]+.25,min(PIERS[-1]-.25,p))
            m.box(u,y,.11,.226,.203,16.26,'gun')
            m.box(u,y,.11,.425,.412,.624,'concrete')
        for x in CENTRES:
            m.box(x,y,16.03,2*HALF,.145,.22,'iron')
            m.box(x+OFFSET,y,16.22,.116,.168,RISE,'gun')
            m.box(x+OFFSET,y,RIDGE-.292,2*CAP+.132,.175,.174,'gun')
            for s in SIDES:
                crown=x+OFFSET+s*CAP
                m.beam((crown,y,RIDGE-.205),(x+s*HALF,y,16.225),.159,.148,'gun')
                m.beam((x+OFFSET,y,16.186),((x+s*HALF+crown)/2,y,16.225+RISE/2),.112,.119,'steel')
                m.beam((x+s*1.74,y,16.059),(x+s*2.645,y,14.91),.132,.145,'gun')
            if j not in (0,7):
                m.cyl(x,y,14.689,.025,1.414,'iron',8)
                m.cyl(x,y,14.526,.285,.19,'gun',16,.081)
                m.cyl(x,y,14.491,.218,.04,'lamp',16)
    m.group('Tankhouse / operating floor')
    m.box(-7.01,MID,8.712,6*HALF-.4,RUN-.32,.275,'concrete')
    for x in CENTRES:
        for s in SIDES:
            m.box(x+1.59*s,MID,8.19,.18,RUN-.37,.53,'iron')
        for j in range(6):
            y = FRONT+3.1+j*RUN/6
            for u in [x-.95,x+.95]:
                m.box(u,y,9.0,1.352,4.89,1.09,'duck')
                m.box(u,y,10.086,1.43,4.98,.086,'steel')
                m.box(u,y,10.17,1.216,4.834,.082,'graphite')
                for i in range(13):
                    m.box(u,y+(i-6)*.36,10.24,1.446,.07,.106,'copper')


def gallery(m):
    f = FRONT
    m.group('Tankhouse / gallery')
    deck(m,-15.67,1.53,f-1.488,f-.137,GALLERY,'lr')
    rail(m,(-15.67,f-1.488,GALLERY),(.35,f-1.488,GALLERY))
    m.box(-7.66,f-1.48,GALLERY,16.02,.052,.117,'yellow')
    cage(m,.92,f-1.62,.127,GALLERY)
    for s in SIDES:
        m.box(.92+s*.282,f-1.518,GALLERY-.153,.089,.29,.149,'steel')
    for p in PIERS:
        u = p+.21 if p==PIERS[0] else p-.21
        m.box(u,f-.143,.11,.361,.295,16.31,BRICK)
        m.box(u,f-.173,.11,.519,.349,.964,'stone')
        m.box(u,f-.179,16.04,.592,.389,.396,'concrete')
        m.beam((u,f-.21,7.34),(u,f-1.38,GALLERY-.143),.155,.171,'gun')
        m.box(u,f-.861,GALLERY-.342,.176,1.25,.204,'steel')
        m.box(u,f-.33,11.81,.151,.103,.452,'gun')
        m.roundpipe([(u,f-.32,12.091),(u,f-.691,12.091),(u,f-.691,11.794)],.044,'iron')
        m.lamp(u,f-.691,11.571,145)

    m.group('Tankhouse / valley gutters and drain boots')
    for p in PIERS:
        m.box(p,MID,EAVE-.278,.41,RUN+.66,.076,'iron')
        for s in SIDES:
            m.box(p+s*.195,MID,EAVE-.211,.036,RUN+.66,.37,'steel')
        v = f-.439
        m.box(p,f-.284,EAVE-.365,.396,.522,.253,'galv')
        m.cyl(p,v,EAVE-.69,.098,.351,'steel',12,.182)
        # The pipe follows the masonry, behind the usable deck width.
        m.cyl(p,v,.11,.085,EAVE-.763,'gun',16)
        m.cyl(p,v,.11,.122,1.57,'iron',16)
        for j in range(6):
            h = 1.63+j*2.716
            m.box(p,f-.262,h,.123,.346,.066,'gun')
            m.cyl(p,v,h-.034,.117,.133,'galv',16)


def hall_bays(m):
    finishes()
    masonry(m)
    structure(m)
    for x in CENTRES:
        roof(m,x)
    gallery(m)
