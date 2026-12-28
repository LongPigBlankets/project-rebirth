"""Single open recirculation basin and five Polymer Works services, variant B2."""
from extrusion_line import *

JET=(2.04,26.33)
WATER=2.12
WIDTH=17.84
MID=WIDTH/2+.03
DRAW_Y=22.62
STRANDS=14
PITCH=.354
ROLLS=((1.1,3.09),(4.9,2.31),(13.0,2.31),(16.8,3.09))
RADIUS=.39
FIBRE=.06

def wave(x,y):
    r=hypot(x-JET[0],y-JET[1])
    return WATER+.039*sin(3.41*x+2.34*y+sin(y*2))+ .029*cos(y*6.33+x*1.73)+.022*cos(7*x-3*y)+.077*math.exp(-r*.57)*sin(9*r)

def basin(m):
    m.group('Basin / concrete retaining wall')
    m.box(MID,22.8,.11,WIDTH,11.44,.39,'concrete',.07)
    m.box(MID,22.8,.498,WIDTH-.5,10.96,.016,'basin')
    for s in SIDES:
        for x,y,w,d in ((MID+s*(WIDTH/2-.26),22.8,.51,11.43),(MID,22.8+s*5.45,WIDTH-.99,.56)):
            m.box(x,y,.49,w,d,1.89,'concrete',.032)
            m.box(x,y,2.38,w+.05,d+.051,.125,'steel')
            m.box(x,y,2.505,w+.081,d+.081,.046,'brushed')
    for x in (.54,WIDTH-.48):
        m.box(x,22.8,.56,.043,10.34,1.846,'waterline')
        for j in range(40):m.box(x,17.72+.26*j,2.21,.047,.013,.185,'bright')
    for y in (17.64,27.96):m.box(MID,y,.55,WIDTH-1.02,.033,1.852,'waterline')
    for j in range(10):
        v=17.76+j*1.11
        m.box(WIDTH+.04,v,.34,.042,.022,2.02,'mortar')
        m.box(WIDTH+.04,v,2.46,.046,.022,.101,'iron')
    for j in range(132):m.box(WIDTH-.26,17.51+.08*j,2.552,.44,.034,.045,'gun')
    rail(m,(.22,17.35,2.55),(.22,19.38,2.55))
    rail(m,(.22,25.88,2.55),(.22,28.31,2.55))
    rail(m,(.27,28.31,2.55),(WIDTH-.33,28.31,2.55))
    # Shallow bands near the return carry reflected light and a broken foam arc.
    m.group('Basin / water surface')
    n,q=252,158
    mesh=m.m
    for i in range(n+1):
        for j in range(q+1):
            x,y=.531+(WIDTH-.995)*i/n,17.631+10.34*j/q
            mesh.vertices.append((x,y,wave(x,y)))
            if i and j:
                a=len(mesh.vertices)-1
                mesh.face((a-q-2,a-1,a,a-q-1),'basinWater')
    m.group('Basin / return jet')
    x,y=JET
    levels=[]
    for j in range(22):
        v=j/21
        r=.255-.065*v+.078*v**8
        levels.append([(x+cos(a)*r*(1+.049*cos(5*a+13*v)),y+sin(a)*r,3.173-1.16*v)
                       for a in (tau*i/28 for i in range(28))])
    m.m.solid(levels[::-1],'splash')
    for j in range(940):
        t=m.rand.random()*tau
        d=.089+min(1.23,m.rand.expovariate(2.35))
        u,v=x+d*cos(t),y+d*sin(t)
        r=m.rand.uniform(.016,.088)/(1+d)
        z=wave(u,v)+m.rand.uniform(.001,.058)
        if j<110:z+=m.rand.random()*.3
        m.oval(u,v,z,r*1.22,r,.71*r,'foam' if j%4 else 'splash',6)
    for j in range(63):
        a=m.rand.random()*tau
        d=m.rand.uniform(.4,1.37)
        pts=[]
        for i in range(8):
            t=a+.062*i
            u,v=x+cos(t)*d,y+sin(t)*d
            pts.append((u,v,wave(u,v)+.015))
        m.tube(pts,.013,'splash',5)

def water_finish():
    mat=matcache['basinWater']
    ns=mat.node_tree.nodes
    ns.clear()
    link=mat.node_tree.links.new
    def node(what,x,y):
        n=ns.new('ShaderNode'+what)
        n.location=(x,y)
        return n
    tex=node('TexCoord',-960,0)
    scale=node('VectorMath',-748,0)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.78,1.77,1)
    link(tex.outputs['Object'],scale.inputs[0])
    noise=node('TexNoise',-533,40)
    noise.inputs['Scale'].default_value=2.28
    noise.inputs['Detail'].default_value=3.4
    noise.inputs['Roughness'].default_value=.59
    link(scale.outputs[0],noise.inputs[0])
    bump=node('Bump',-248,30)
    bump.inputs['Strength'].default_value=.31
    bump.inputs['Distance'].default_value=.044
    link(noise.outputs[0],bump.inputs['Height'])
    bs=node('BsdfPrincipled',5,70)
    bs.inputs['Base Color'].default_value=(.032,.256,.273,1)
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Roughness'].default_value=.108
    bs.inputs['Transmission Weight'].default_value=.67
    bs.inputs['Coat Weight'].default_value=.45
    bs.inputs['Coat Roughness'].default_value=.105
    link(bump.outputs[0],bs.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Coat Normal'])
    # Retain the white tow under grazing reflections in the plant view.
    mix=node('MixShader',315,80)
    mix.inputs[0].default_value=.22
    link(bs.outputs[0],mix.inputs[1])
    link(node('BsdfTransparent',92,-386).outputs[0],mix.inputs[2])
    link(mix.outputs[0],node('OutputMaterial',550,55).inputs[0])

def coolant(m,drop_y=6.89):
    m.group('Water skid / base and exchanger')
    m.box(9.25,11.87,.11,7.76,7.93,.43,'concrete',.134)
    for y in (8.24,15.48):m.box(9.25,y,.54,7.58,.23,.24,'gun')
    for x in (5.62,12.87):m.box(x,11.87,.54,.25,6.99,.24,'gun')
    for u in (6.48,8.88):
        m.box(u,10.53,.55,.21,2.856,4.46,'motorblue',.087)
        for j in range(5):
            for t in SIDES:
                y=10.53+t*1.24
                m.rod((6.19,y,1.02+j*.909),(9.14,y,1.02+j*.909),.056,'galv')
                m.rod((u+.072,y,1.02+j*.909),(u+.181,y,1.02+j*.909),.093,'gun',6)
    for j in range(29):m.box(6.66+j*.0732,10.53,1.034,.059,2.32,3.66,'brushed' if j%2 else 'gun')
    for i,x in enumerate((7.11,10.32)):
        y=14.18
        vessel(m,x,y,.55,1.1,4.4,'stainless','motorblue',legs=.69)
        trunk(m,[(x,y,4.91),(x,y,5.68),(x,12.35,5.68),(x,12.35,3.66),(7.52,12.35,3.66),(7.52,11.5,3.66)],.145)
        m.roundpipe([(x,y,.99),(x,y,1.52),(x,15.98,1.52),(8.73,15.98,1.52)],.191,'brushed')
    trunk(m,[(8.73,15.98,1.52),(8.73,17.61,1.52)],.252)
    m.rod((8.73,16.98,1.52),(8.73,17.16,1.52),.48,'gun',36)
    for j,y in enumerate((9.28,11.25)):
        m.group('Water skid / pump '+str(j+1))
        m.box(10.94,y,.54,2.86,1.64,.3,'gun')
        drive(m,11.41,y,1.594,'motorblue',1.83,.726)
        m.rod((9.56,y,1.594),(10.13,y,1.594),.74,'brushed',40)
        m.rod((8.87,y,1.594),(9.72,y,1.594),.193,'stainless',24)
        m.box(9.89,y,.84,.43,.66,.39,'gun')
        m.group('Pump coupling %d'%j,(10.2,y,1.594))
        for t in range(8):
            a=t*tau/8
            m.rod((10.09,y+.27*cos(a),1.594+.27*sin(a)),(10.47,y+.27*cos(a),1.594+.27*sin(a)),.048,'brass')
    m.group('Water skid / outlet connections')
    trunk(m,[(9.86,9.28,2.07),(9.86,9.28,3.44),(9.86,drop_y,3.44),(9.86,drop_y,1.25)],.224)
    if drop_y>6.89:trunk(m,[(9.86,drop_y,1.25),(9.86,6.89,1.25)],.224)
    # Split the pump discharge between both die heads on the low cross-header.
    m.rod((7.44,6.89,1.25),(9.86,6.89,1.25),.224,'stainless',32)
    m.rod((7.02,6.89,1.25),(7.86,6.89,1.25),.282,'gun',32)
    m.rod((9.44,6.89,1.25),(10.22,6.89,1.25),.286,'steel',32)
    m.cyl(9.86,6.89,1.24,.268,.42,'steel',32)
    trunk(m,[(9.86,11.25,2.17),(9.86,11.25,2.8),(12.12,11.25,2.8),(12.12,18.58,2.8),(12.12,18.58,2.05)],.188)
    for v in (12.8,16.33):
        pillar(m,12.12,v,2.64,.155,.54 if v<15 else .11)
        m.ring(12.12,v,2.8,.208,.028,'gun','Y',16)

def services(m):
    station(m,False,exposed=True)
    for i in range(5):
        v=(i-2)*1.057
        m.group('Service flange %d'%i)
        m.rod((16.08,v,3.55),(16.41,v,3.55),.204,'steel',24)
        m.rod((16.21,v,3.55),(16.29,v,3.55),.237,'gun',24)
    # Two conveying lines go around the drives and up the outside edge of the tower.
    for i,y in enumerate(BINS):
        m.group('Pneumatic feed / header '+str(i+1))
        v=(i-2)*1.057
        x=14.92-i*1.31
        a=-25.78+i*1.39
        u=-.44+i*.86
        z=29.44+i*.28
        trunk(m,[(16.25,v,3.55),(x,v,3.55),(x,a,3.55),(u,a,3.55),(u,y-1.92,3.55),
                 (u,y-1.92,z),(-6.13,y-1.92,z),(-6.13,y,z),(-13.07,y,z),(-13.07,y,28.21)],.167)
        m.roundpipe([(-6.13,y,z),(-6.13,y,28.21)],.167,'stainless')
        for h in (5.04,10.1,15.2,20.4,25.76):
            m.box((u-2.24)*.5,y-1.92,h,u+2.24,.174,.139,'gun')
            m.box(-2.17,y-1.92,h,1.14,.26,1.41,'graphite')
            collar(m,u,y-1.92,h,.25,'steel',.1,6)
        for a0 in (-25,-20,-15,-10,-5) if i==0 else (-24,-20,-15,-10,-5):
            if a0==-24:continue
            m.box(x,a0,.11,.18,.24,3.28,'gun')
            m.box(x,a0,3.266,.78,.22,.13,'steel')
        for x0 in (1.61,6.38,11.03):
            m.box(x0,a,.11,.22,.21,3.28,'gun')
            m.box(x0,a,3.276,.25,.67,.105,'steel')
    # Cross members above the three unroofed runs.
    for y in BINS:
        for u in (-13.07,-6.13):
            m.box(u,y,28.3,.567,.55,.073,'steel')
        for h in (5.04,10.1,15.2,20.4,25.76):
            m.box(-2.16,y-1.92,h+1.21,.48,1.02,.23,'steel')
    # Clean make-up and service returns terminate on the heat exchanger and filter.
    m.group('Services / make-up and return')
    trunk(m,[(16.25,0,3.55),(13.61,0,3.55),(13.61,9.92,3.55),(8.89,9.92,3.55)],.167)
    trunk(m,[(16.25,1.057,3.55),(14.83,1.057,3.55),(14.83,14.18,3.55),(11.28,14.18,3.55)],.167)
    # Solid product pneumatic return leaves from the bagging line through an opaque spandrel.
    trunk(m,[(16.25,2.114,3.55),(15.93,2.114,3.55),(15.93,2.114,5.11),(15.93,16.91,5.11),
             (-6.1,16.91,5.11),(-6.1,12.08,5.11)],.167)
    for v in (5.32,8.82,13.48):
        pillar(m,15.4,v,4.92,.183)
        m.box(15.42,v,4.813,1.53,.2,.144,'gun')
        m.box(14.52,v,3.27,2.22,.2,.124,'gun')
    for x in (.87,5.31,10.47,14.81):
        pillar(m,x,16.68,4.91,.167)
        m.box(x,16.78,4.793,.32,.71,.163,'steel')
    m.group('Perimeter / access and kerbs')
    for v in (-27,27):rail(m,(-18.97,v,.11),(-18.97,v*.2,.11))
    for t in SIDES:
        rail(m,(19.37,3.27*t,.11),(19.37,28.98*t,.11))
        end=-29.87 if t<0 else 29.53
        rail(m,(-18.92,end,.11),(-2.64,end,.11))
        rail(m,(1.3,29.53*t,.11),(19.37,29.53*t,.11))
    for x in (-.62,18.55):
        for y in (-27.88,26.76):
            m.cyl(x,y,.11,.168,1.28,'yellow')
            m.cyl(x,y,.81,.173,.19,'graphite')

def build_bay(m):
    m.window_bays=[]
    palette['basinWater']='46B6BF'
    floor(m,False)
    tower(m)
    hall(m)
    dryers(m)
    for i,x in enumerate(LANES):extruder(m,i,x)
    basin(m)
    draw_bench(m)
    coolant(m)
    services(m)


def fibre_path(y):
    # Opposite tangents between a dry drive and a wet guide. At each bend
    # the strand centre stays one fibre radius outside the roller.
    r=RADIUS+FIBRE
    dx=ROLLS[1][0]-ROLLS[0][0]
    dz=ROLLS[0][1]-ROLLS[1][1]
    angle=atan2(dz,dx)+math.asin(2*r/hypot(dx,dz))
    path=[(-.53,y,ROLLS[0][1]+r)]
    for (x,z),(start,stop,side) in zip(ROLLS,[(0,angle,1),(angle,0,-1),(0,-angle,-1),(-angle,0,1)]):
        for j in range(7):
            a=start+(stop-start)*j/6
            path.append((x+side*r*sin(a),y,z+side*r*cos(a)))
    path.append((17.59,y,ROLLS[-1][1]+r))
    return path

def draw_bench(m):
    palette['polyFibre']='FFFEF5'
    y=DRAW_Y
    m.group('Drawing / bridge and bearing blocks')
    for s in SIDES:
        v=y+2.73*s
        for x in (.27,WIDTH-.24):
            m.box(x,v,2.54,.46,.61,.15,'gun')
        m.box(MID,v,2.67,WIDTH,.125,.244,'motorblue')
        for h in (2.66,2.91):m.box(MID,v,h,WIDTH,.26,.065,'motorblue')
        for x,z in ROLLS:
            m.box(x,v,min(2.94,z-.27),.63,.22,abs(z-2.94)+.36,'steel',.067)
            m.rod((x,v-.202,z),(x,v+.202,z),.263,'gun',24)
            m.rod((x,v-.229,z),(x,v+.229,z),.165,'brass',24)
            for a in (-.215,.215):
                m.rod((x+a,v-.14,z-.175),(x+a,v+.14,z-.175),.045,'brushed',6)
        for x in (1.1,16.8):
            m.box(x,v,2.93,.17,.33,.68,'gun')
            m.box(x,v,3.58,.78,.33,.103,'yellow')
    # A slot die in the opaque end wall feeds a comb of white strands.
    m.group('Drawing / spinneret')
    m.box(-1.1,y,2.93,1.16,5.43,1.26,'resin',.1)
    m.box(-.545,y,3.11,.174,5.25,.87,'gun',.053)
    m.box(-.437,y,3.27,.134,5.1,.55,'brushed')
    for i in range(STRANDS):
        v=y+(i-(STRANDS-1)/2)*PITCH
        m.rod((-.416,v,3.54),(-.234,v,3.54),.124,'brass',16)
        m.rod((-.247,v,3.54),(-.209,v,3.54),.089,'gun',16)
    m.group('Drawing / strand cutter')
    m.box(17.83,y,2.54,.93,5.27,.81,'gun',.082)
    m.box(17.83,y,3.32,.94,5.26,.61,'motorblue',.085)
    m.box(17.36,y,3.41,.088,5.08,.26,'graphite')
    m.box(17.84,y,3.93,.92,5.22,.071,'brushed')
    for j in range(18):
        v=y+(j-8.5)*.284
        m.box(18.306,v,3.03,.027,.119,.56,'navy')
        m.box(17.825,v,4,.69,.035,.036,'steel')
    for x,z in (ROLLS[0],ROLLS[-1]):
        # Flanged, finned drives at the near ends of the pinch rolls.
        v=y-3.52
        m.box(x,v,2.56,.91,1.21,.25,'motorblue')
        m.rod((x,v-.6,z),(x,v+.59,z),.409,'motorblue',32)
        for j in range(24):
            a=tau*j/24
            u=x+.418*sin(a)
            w=z+.418*cos(a)
            m.rod((u,v-.39,w),(u,v+.41,w),.032,'motorblue',8)
        for k in (-.54,.5):
            m.rod((x,v+k,z),(x,v+k+.064,z),.45,'brushed',32)
        m.rod((x,v-.63,z),(x,v-.596,z),.327,'navy',32)
        for a in (.17,.25,.32):m.ring(x,v-.65,z,a,.016,'galv','Y',24)
        m.box(x,v,3.46,.375,.51,.25,'motorblue',.035)
        # Braced shelves tie the motors back into the concrete rim.
        m.box(x,v,2.48,1.1,1.48,.1,'steel')
        u=.52 if x<MID else WIDTH-.48
        for t in (-.42,.42):m.beam((u,v+t,1.66),(x,v+t,2.53),.124,.124,'steel')
    for s in SIDES:
        v=y+s*2.73
        for x in (1.1,16.8):
            for dx in (-.29,.29):
                m.cyl(x+dx,v,3.68,.054,.051,'gun',6)
        # Rigid hangers support the two submerged guides below the side beams.
        for x in (4.9,13):
            for dx in (-.225,.225):
                m.cyl(x+dx,v,2.46,.038,.63,'brass',12)
                m.cyl(x+dx,v,3,.084,.086,'gun',6)
    for j,(x,z) in enumerate(ROLLS):
        m.group('Draw roll %d'%j,(x,y,z))
        m.rod((x,y-3,z),(x,y+3,z),.138,'stainless',24)
        m.rod((x,y-2.51,z),(x,y+2.51,z),RADIUS,'stainless' if j in (1,2) else 'graphite',48)
        for k in range(STRANDS+1):
            v=y+(k-STRANDS/2)*PITCH
            m.rod((x,v-.022,z),(x,v+.022,z),RADIUS+.038,'brushed',32)
        for s in SIDES:
            v=y+s*2.53
            m.rod((x,v-.044,z),(x,v+.044,z),.47,'yellow',32)
            for k in range(8):
                a=tau*k/8
                u=x+.306*sin(a)
                w=z+.306*cos(a)
                m.rod((u,v-.067,w),(u,v+.067,w),.039,'gun',6)
    m.group('Drawing / taut white fibres')
    for i in range(STRANDS):
        v=y+(i-(STRANDS-1)/2)*PITCH
        path=fibre_path(v)
        rings=[]
        for j,(x,_,z) in enumerate(path):
            a=Vector(path[min(j+1,len(path)-1)])-Vector(path[max(j-1,0)])
            n=a.normalized()
            rings.append([(x-FIBRE*n.z*cos(t),v+FIBRE*sin(t),z+FIBRE*n.x*cos(t))
                          for t in (tau*k/10 for k in range(10))])
        m.m.solid(rings,'polyFibre')
