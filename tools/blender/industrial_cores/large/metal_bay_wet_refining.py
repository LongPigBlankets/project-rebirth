from metal_bay_kit import *
from polymer_finish import union
ANGLE=(.308,-1,.688)
DETAIL=[('separation',(3,10,9),(.69,-1,.388),39)]
MOTION='Thickener rakes, leach drives and press carriage'

def motor(m,x,y,z):
    for h,r,d,k in [(0,1.04,.19,'gun'),(.19,.78,.66,'china'),(.85,.91,.18,'steel'),(1.03,.706,1.74,'blue'),(2.77,.79,.477,'navy')]:
        m.cyl(x,y,z+h,r,d,k,36)
    for i in range(24):
        a=tau*i/24
        m.rot(x+.732*cos(a),y+.732*sin(a),z+1.88,.135,.052,1.69,'china',(0,0,a))
    for j in range(5):m.ring(x,y,z+3.25,.119*(j+1),.022,'galv')
    m.box(x+.795,y,z+1.64,.44,.81,.62,'navy',.048)

def thickener(m,x,y):
    m.group('Clarifier / annular tank')
    m.cyl(x,y,.11,13.31,.43,'concrete',96)
    m.cyl(x,y,.54,12.92,4.28,'steel',96)
    m.cyl(x,y,4.82,12.79,.04,'settledMinerals',96)
    for i in range(64):
        a=i*tau/64;u,v=cos(a),sin(a)
        m.rot(x+12.935*u,y+12.935*v,3.11,.051,1.263,5.34,m.vary('galv'),(0,0,a))
        if i%2==0:
            m.rot(x+13.018*u,y+13.018*v,3.09,.21,.12,5.11,'gun',(0,0,a))
            m.rot(x+13.11*u,y+13.11*v,.81,.387,.46,.54,'steel',(0,0,a))
    for z,r in [(.55,13.07),(3.31,12.995),(5.713,12.924)]:m.ring(x,y,z,r,.089,'gun',n=96)
    for i in range(96):
        a=i*tau/96
        m.rot(x+12.84*cos(a),y+12.84*sin(a),5.57,.225,.853,.446,'gun',(0,0,a))
    m.ring(x,y,5.81,12.836,.117,'galv',n=96)
    liquid(m,x,y)
    m.group('Rake bridge / centre')
    m.cyl(x,y,4.84,1.34,2.21,'mill',52)
    m.cyl(x,y,7.05,2.35,.281,'gun',48)
    for i in range(30):
        a=i*tau/30;b=a+tau/30
        if abs(cos(a))<.455 and sin(a)<0:continue
        rail(m,(x+2.316*cos(a),y+2.316*sin(a),7.331),(x+2.316*cos(b),y+2.316*sin(b),7.331))
    motor(m,x,y,7.332)
    for s in SIDES:
        m.box(x+s*.916,y-7.73,6.677,.234,11.51,.54,'mill')
        for i in range(9):
            m.beam((x+s*.916,y-2.1-1.22*i,6.655),(x+s*.916,y-3.32-1.22*i,7.226),.12,.125,'gun')
    deck(m,x-1.09,x+1.09,y-14.68,y-1.964,7.33,'lr')
    for s in SIDES:stand(m,x+s*.946,y-13.89,.419,7.192)
    cage(m,x,y-14.78,.11,7.33)
    m.group('Slurry sweep',(x,y,5.68))
    for i in range(3):
        a=i*tau/3+.25
        u,v=cos(a),sin(a)
        m.beam((x+1.24*u,y+1.24*v,5.85),(x+12.19*u,y+12.19*v,5.63),.213,.255,'gun')
        for j in range(1,9):
            l=1.47+j*1.17
            m.rot(x+l*u,y+l*v,5.571,.102,1.127,.192,'steel',(0,0,a+.52))
    froth(m,x,y)
    m.group('Overflow and sludge services')
    for s in SIDES:
        u=x+s*10.81
        pump(m,u,-23.1,'china',1.46)
        m.roundpipe([(u,-23.1,2.03),(u,-20.5,2.03),(u,-20.5,4.31),(u,-17.42,4.31)],.32,'inox',.74)
        union(m,(u,-20.5,3.21),(0,0,1),.32)

def reactor(m,x):
    y=18.29
    m.group('Agitated leach %g'%x)
    vessel(m,x,y,.11,3.344,15.93,'stainless','gun',legs=1.84)
    for a in range(4):
        u=x+2.36*(-1 if a<2 else 1);v=y+2.36*(-1 if a%2 else 1)
        stand(m,u,v,.467,4.17)
        m.beam((u,v,3.69),(x,v,6.45),.284,.24,'steel')
    motor(m,x,y,15.86)
    for s in SIDES:
        u=x+s*1.429
        m.roundpipe([(u,y,15.29),(u,y,17.62),(u,24+s*.87,17.62),(u,24+s*.87,.39)],.196,'inox',.51)
        union(m,(u,y,16.445),(0,0,1),.196)
    m.roundpipe([(x,y,2.018),(x,y,1.56),(x,y-5.16,1.56),(x,y-5.16,4.93)],.285,'steel')
    union(m,(x,y-5.16,3.42),(0,0,1),.285)
    m.rod((x,15.314,8.142),(x,14.74,8.142),.608,'gun',32)
    m.rod((x,14.74,8.142),(x,14.674,8.142),.45,'glass',32)
    for j in range(10):
        a=tau*j/10
        m.rod((x+.536*cos(a),14.74,8.142+.536*sin(a)),(x+.536*cos(a),14.66,8.142+.536*sin(a)),.052,'galv',6)

def press(m):
    m.group('Plate press / filtrate trough')
    frame(m,1.4,13.81,5.98,10.17,[4.21])
    deck(m,.86,14.62,5.47,10.72,4.24,'fbl')
    for s in SIDES:
        m.box(7.83,8+s*1.24,5.42,12.23,.237,.43,'gun')
        for u in [2.21,13.33]:
            m.box(u,8+s*1.16,4.24,.45,.47,2.91,'navy')
    for x in [2.21,10.32,13.39]:
        m.box(x,8,4.67,.375,2.72,3.33,'china',.14)
        m.box(x,8,7.82,.442,2.91,.259,'gantry')
    m.rod((10.37,8,6.52),(12,8,6.52),.419,'silver',32)
    m.rod((12,8,6.52),(14.09,8,6.52),.759,'navy',32)
    for j in range(29):
        u=2.54+j*.268
        m.box(u,8,4.88,.222,2.315,2.98,m.vary('bright'),.062)
        m.box(u,8,5.89,.129,2.88,.13,'steel')
        m.cyl(u,6.711,4.61,.04,.82,'acidproof',10)
    m.roundpipe([(2.25,8,6.39),(.46,8,6.39),(.46,8,1.28),(.46,11.53,1.28),(.46,11.53,4.91)],.226,'steel')
    cage(m,14.15,5.39,.11,4.24)

def build(m):
    thickener(m,-1,-11.66)
    for x in [-12,-4,4,12]:reactor(m,x)
    m.group('Leaching deck')
    deck(m,-15.92,15.92,11.44,14.59,12.82,'fblr')
    for u in range(-15,16,5):
        for v in [11.76,14.24]:
            stand(m,u,v,.32,12.695)
            for s in SIDES:m.beam((u,v,10.39),(u+s*.896,v,12.677),.151,.141,'steel')
    for u in [-17.19,17.18]:
        stairs(m,u,10.6,12.82,5)
        deck(m,min(u,.895*u),max(u,.895*u),12.38,13.31,12.82,'')
    m.rod((-13,13.13,4.91),(13,13.13,4.91),.34,'steel',28)
    for i in [-12,-4,4,12]:
        union(m,(i+.61,13.13,4.91),(1,0,0),.34)
        m.roundpipe([(i,15.27,10.22),(i,14.16,10.22),(i,14.16,5),(i,13.16,5)],.159,'inox')
    for v in [23.13,24.87]:m.rod((-14,v,.45),(14,v,.45),.319,'iron',20)
    for s in SIDES:
        m.box(s*16.09,20.73,.11,.287,12.54,.69,'concrete')
        m.box(0,20.72+s*6.13,.11,32.16,.287,.69,'concrete')
    for u in [-12.1,-6.17]:
        pump(m,u,7.94,'china',1.24)
        m.roundpipe([(u,8,1.5),(u,10,1.5),(u,10,4.91),(u,13.11,4.91)],.202,'inox')
    m.group('Process lines / feed and return')
    for j in range(2):
        u=4.5+1.22*j
        m.roundpipe([(u,5.87,4.73),(u,4.63,4.73),(u,4.63,3.92),(u,-1.91,3.92)],.213,'inox',.31)
        union(m,(u,2.77,3.92),(0,1,0),.213)
    for v in [1.58,2.55]:
        m.box(5.11,v,.11,1.91,.36,.21,'concrete')
        m.box(5.11,v,3.526,1.92,.171,.191,'gun')
        for u in [4.34,5.88]:m.box(u,v,.31,.162,.156,3.22,'steel')
    m.rod((-14,21.66,18.32),(14,21.66,18.32),.222,'inox')
    for u in [-14,-6,2,10,14]:
        m.roundpipe([(u,21.66,18.32),(u,20,18.32),(u,20,14.61)],.172,'steel')
        union(m,(u,20,17.14),(0,0,1),.172)
    press(m)
    solvent(m)
    precipitation(m)
    residue(m)

palette.update(settledMinerals='122F32',clarified='27595A',wake='86B8AC',raffinate='80562B',
               extract='267268',electrolyte='09708B')

def froth(m,x,y):
    # Carry thin, broken streaks of suspended solids behind the submerged teeth.
    # Isolated seed keeps the rest of the weathering unchanged.
    import random
    rng=random.Random(23)
    def fleck(a,r,z,w,d,k):
        # Only the cap breaks the surface. Skip the submerged backs and sides.
        start=len(m.m.vertices)
        u,v=cos(a),sin(a)
        for dr,dt in [(w,0),(.38*w,d),(-.55*w,.86*d),(-w,0),(-.36*w,-d),(.47*w,-.75*d)]:
            m.m.vertices.append((x+(r+dr)*u-dt*v,y+(r+dr)*v+dt*u,z))
        m.m.face(tuple(range(start,start+6)),k)
    for arm in range(3):
        for tooth in range(1,9):
            r=1.47+tooth*1.17
            for j in range(35):
                t=rng.random()**2
                a=.25+arm*tau/3-.055-t*.31
                radius=r-.25+.39*t+rng.gauss(0,.074+.12*t)
                fleck(a,radius,5.548+rng.uniform(-.018,.008),
                      rng.uniform(.014,.054),rng.uniform(.021,.125)*(1-.58*t),
                      'froth' if j%4==0 else 'wake')
    m.group('Clarifier / annular tank')
    for i in range(550):
        a=rng.random()*tau
        r=12.61-.24*abs(sin(5*a))*rng.random()
        fleck(a,r,5.549,.064,.085,'wake')

def liquid(m,x,y):
    # Local origin at the shaft so the game can track each rake through the liquid.
    m.group('Thickener liquor',(x,y,5.513))
    count=192
    rings=[1.28+i*.14 for i in range(82)]+[12.68,12.73,12.76]
    for i,r in enumerate(rings):
        for j in range(count):
            a=tau*j/count
            u,v=r*cos(a),r*sin(a)
            z=.016*sin(7*v+1.7*sin(2*u))+.011*cos(5*u+3*v)
            z+=.021*sin(9*r+.54*sin(8*a))*(.56+.44*cos(3*a+1))
            # Liquid climbs the wall and shaft slightly.
            z+=.043*max(0,1-min(12.76-r,r-1.28)/.16)**2
            m.m.vertices.append((x+u,y+v,5.513+z))
            if i:
                k=(i-1)*count+j
                l=(i-1)*count+(j+1)%count
                m.m.face((k,k+count,l+count,l),'clarified')

def finish():
    # Short ripples break up the reflections of the bridge, rim and overhead pipes.
    for name in ('clarified','raffinate','extract','electrolyte'):
        mat=material(name)
        tree=mat.node_tree
        tree.nodes.clear()
        def node(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        link=tree.links.new
        b=node('BsdfPrincipled',0,0)
        b.inputs['Base Color'].default_value=mat.diffuse_color
        b.inputs['Roughness'].default_value=.075
        b.inputs['IOR'].default_value=1.333
        b.inputs['Transmission Weight'].default_value=.71
        b.inputs['Coat Weight'].default_value=.85
        b.inputs['Coat Roughness'].default_value=.074
        coord=node('TexCoord',-1050,0)
        scale=node('VectorMath',-820,0)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.64,1.7,1.)
        link(coord.outputs['Object'],scale.inputs[0])
        noise=node('TexNoise',-580,0)
        noise.inputs['Scale'].default_value=1.42
        noise.inputs['Detail'].default_value=2.1
        noise.inputs['Distortion'].default_value=.19
        link(scale.outputs[0],noise.inputs['Vector'])
        bump=node('Bump',-295,0)
        bump.inputs['Distance'].default_value=.115
        bump.inputs['Strength'].default_value=.69
        link(noise.outputs['Fac'],bump.inputs['Height'])
        b.inputs['Coat IOR'].default_value=1.72
        link(bump.outputs[0],b.inputs['Normal'])
        link(bump.outputs[0],b.inputs['Coat Normal'])
        link(b.outputs[0],node('OutputMaterial',340,0).inputs['Surface'])

DETAIL.extend([('solvent',(-16,-9,3.3),(-.92,-.53,.86),27),
               ('precipitation',(10,-8,6),(.84,-1,.54),29)])

def solvent(m, outlets=(-12.1,-6.17)):
    # Three baffled stages. The two phase headers run along the outer wall.
    x=-16.91
    m.group('Extraction / acid resistant bund')
    m.box(x,-9.5,.11,4.76,23.11,.19,'concrete')
    for s in SIDES:
        m.box(x+s*2.3,-9.5,.29,.16,23.07,.52,'concrete')
        m.box(x,-9.5+s*11.48,.29,4.71,.15,.52,'concrete')
    for u in [-16,-10]:
        stand(m,u,2.16,.22,3.21)
        m.box(u,2.16,3.19,.157,.157,.84,'gun')
        m.box(u,2.54,3.858,.168,1.17,.079,'steel')
    for j in range(3):
        y=-16.61+7.14*j
        m.group('Mixer settler / stage %d'%(j+1))
        m.box(x,y,.3,3.84,6.87,2.04,'leach',.11)
        m.group('Settler liquor')
        m.box(x,y,2.34,3.69,6.74,.21,['raffinate','extract','electrolyte'][j])
        m.group('Mixer settler / stage %d'%(j+1))
        for s in SIDES:
            m.box(x+s*1.84,y,2.34,.16,6.87,.49,'gun')
            m.box(x,y+s*3.34,2.34,3.69,.16,.49,'gun')
            for i in range(-2,3):m.box(x+s*1.93,y+1.41*i,.3,.153,.14,2.42,'steel')
        for i in range(42):
            u=x+1.61*sin(i*2.3)
            m.oval(u,y-2.01+sin(8*i)*.108,2.551,.083,.058,.017,'froth',6)
        for v in [-2.52,-2.19,.71]:m.box(x,y+v,2.43,3.6,.086,.32,'ceramicWhite')
        for v in [1.26,2.62]:m.box(x,y+v,2.8,4.07,.18,.31,'gun')
        m.box(x,y+1.94,3.08,1.53,1.58,.12,'steel')
        m.cyl(x,y+1.94,2.39,.102,.81,'steel')
        m.cyl(x,y+1.94,3.21,.51,1.09,'china',32)
        collar(m,x,y+1.94,3.39,.59,'navy')
        for i in range(16):
            a=i*tau/16
            m.cyl(x+.51*cos(a),y+1.94+.51*sin(a),3.56,.04,.68,'blue',8)
        for i in range(2):
            h=3.34+.71*i
            v=y-2.89+i*4.61
            m.roundpipe([(-19.1,v,h),(-18.18,v,h),(-18.18,v,2.35)],.125,'inox',.23)
            union(m,(-18.65,v,h),(1,0,0),.125)
        stand(m,-19.11,y,.19,3.19)
        m.box(-19.11,y,3.2,.131,.19,1,'steel')
    for i in range(2):
        z=3.34+.71*i
        m.roundpipe([(-19.1,-19.5+4.61*i,z),(-19.1,2.16+i*.81,z),(outlets[i],2.16+i*.81,z),(outlets[i],2.16+i*.81,1.54),(outlets[i],8,1.54)],.128,'inox',.59)
    m.roundpipe([(x,-19.91,1.64),(x,-23.1,1.64),(-13.4,-23.1,1.64)],.218,'galv')

def precipitation(m):
    m.group('Precipitation / secondary containment')
    m.box(15.62,-11.85,.11,6.66,16.04,.19,'concrete')
    for s in SIDES:
        m.box(15.62+s*3.26,-11.85,.28,.14,16,.63,'concrete')
        m.box(15.62,-11.85+s*7.95,.28,6.5,.14,.63,'concrete')
    x=15.36
    for j,y in enumerate((-15.84,-8.06)):
        m.group('Precipitation / jacket %d'%j)
        vessel(m,x,y,.3,2.21,11.94,'leach','gun',legs=1.51)
        motor(m,x,y,12.07)
        for z in [2.93,7.08,10.23]:
            collar(m,x,y,z,2.272,'steel',.147,16)
        balcony(m,x,y,9.37,2.23,.89,.2,True)
        cage(m,x,y+3.16,.3,9.37,1)
        for i in [0,1]:
            v=y-1.06+.85*i
            m.roundpipe([(x+1.26,v,11.47),(x+1.26,v,13.18),(18.63,v,13.18),(18.63,v,1.62),(x,v,1.62),(x,v,2.87)],.142,'inox' if not i else 'brassTap',.49)
            union(m,(18.63,v,4.6),(0,0,1),.142)
            for z in [4.03,8.33,11.3]:m.box(17.63,v,z,2.25,.119,.094,'gun')
        m.roundpipe([(x-1.79,y,8.51),(11.94,y,8.51),(10.3,y,8.51),(10.3,y,4.43)],.24,'galv',.75)
        union(m,(11.91,y,8.51),(1,0,0),.24)
    m.roundpipe([(x,-8.06,1.74),(x,-8.06,1.21),(x,-23.1,1.21),(12.1,-23.1,1.21)],.21,'steel',.54)

def residue(m):
    m.group('Filter cake / divided discharge')
    for j in range(2):
        x=4.16+j*4.33
        m.box(x,7.91,3.12,1.24,1.26,1.07,'gun',.06,3.56)
        m.box(x,6.23,.11,3.94,6.54,1.24,'leach',.101)
        m.box(x,6.23,1.35,3.72,6.32,.13,'mud')
        for s in SIDES:
            m.box(x+1.91*s,6.23,1.33,.14,6.6,.29,'steel')
            m.box(x,6.23+3.24*s,1.33,3.91,.14,.29,'steel')
        for i in range(59):
            a,b=m.rand.uniform(-1.44,1.44),m.rand.uniform(-2.8,2.8)
            m.oval(x+a,6.23+b,1.47+.37*max(0,1-abs(a)*.55-abs(b-1.59)*.37),.41,.38,.17,m.vary('mud'),10)
    for x in [-12,-4,4,12]:
        m.group('Reagent service / %g'%x)
        for z in [5.77,10.82,13.47]:collar(m,x,18.29,z,3.396,'leach',.099,20)
        m.rod((x,15.46,13.83),(x,14.8,13.83),.53,'gun',32)
        m.rod((x,14.8,13.83),(x,14.69,13.83),.44,'galv',32)
        for s in SIDES:
            u=x+s*1.74
            m.roundpipe([(u,16,14.56),(u,14.39,14.56),(u,14.39,13.3),(u,13.86,13.3)],.097,'inox')
            union(m,(u,14.39,13.87),(0,0,1),.097)
    z=13.3
    m.roundpipe([(-13.74,13.86,z),(14.45,13.86,z),(14.45,13.86,4.91),(12.9,13.86,4.91),(12.9,13.13,4.91)],.145,'leach',.41)
