"""TL5 twin open turbine trains. Dimensions in metres, +Y towards switchyard."""
from power_turbines import flange,duct
from power_services import *
from polymer_finish import union

palette.update(cobalt='164E9F',deepblue='174479',skytrim='2B66B1',porcelain='E9E4D3',
               caststeel='96A1AD',machined='D3D8DF',oxidegrey='39495D',basalt='35424F')
metals.update(('cobalt','deepblue','skytrim','porcelain','caststeel','machined','oxidegrey'))
TRAINS=(-9.,2.)
Z=6.28


def housing(m,x,a,b,r,k,cut=.59):
    def outline(y):
        return [(x+u,y,Z+v) for u,v in ((-r+cut,r),(r-cut,r),(r,r-cut),(r,cut-r),
                                       (r-cut,-r),(cut-r,-r),(-r,cut-r),(-r,r-cut))]
    m.m.solid([outline(a),outline(b)],k)


def intake(m,x):
    m.group('Air filter house %g'%x)
    for a,b,r,k in [(-58.17,-53.92,4.19,'cobalt'),(-58.36,-58.07,4.27,'machined'),
                    (-57.921,-57.78,4.242,'deepblue'),(-54.95,-54.891,4.216,'gun'),
                    (-54.89,-54.11,4.229,'porcelain'),(-54.13,-53.77,4.254,'machined'),
                    (-58.43,-58.36,3.969,'oxidegrey'),(-58.491,-58.43,3.813,'black')]:
        housing(m,x,a,b,r,k)
    for j in range(22):
        d=(j-10.5)*.333
        span=3.75-max(0,abs(d)-3.12)
        m.rot(x,-58.56,Z+d,span*2,.366,.081,'steel',(.44,0,0))
        m.box(x,-58.71,Z+d-.092,span*2,.042,.063,'caststeel')
    for s in SIDES:
        m.box(x+1.815*s,-58.52,Z-3.71,.081,.119,7.42,'graphite')
        for y in (-57.65,-54.46):
            u=x+s*3.23
            m.box(u,y,.11,.994,.884,.467,'concrete',.06)
            m.box(u,y,.536,.666,.668,.139,'steel')
            m.box(u,y,.671,.439,.493,1.324,'basalt')
            m.beam((u,y,.896),(u-1.04*s,y,1.916),.152,.156,'gun')
        for j in range(3):
            u=x+s*4.212
            m.box(u,-57.209+j*.849,Z-2.916,.093,.789,5.817,'cobalt',.025)
            for h in (-2.45,2.45):m.box(u+s*.057,-57.216+j*.849,Z+h,.047,.236,.084,'silver')
    m.box(x,-55.984,1.838,7.64,4.52,.259,'graphite')
    m.rod((x,-53.91,Z),(x,-52.17,Z),3.715,'machined',64,2.399)
    for j in range(3):m.ring(x,-53.74+.604*j,Z,3.655-.452*j,.079,'gun','Y',56)


def compressor(m,x):
    m.group('HP turbine %g'%x)
    for j in range(5):
        a=-52.32+2.238*j
        r=2.38+.196*j
        m.rod((x,a,Z),(x,a+2.238,Z),r,'cobalt',64,r+.155)
        flange(m,x,a,Z,r,'caststeel' if j in (0,4) else 'deepblue')
        m.rod((x,a+.135,Z),(x,a+.33,Z),r+.066,'machined' if j in (0,4) else 'skytrim',64)
        for s in SIDES:
            m.beam((x+s*r,a+.08,Z),(x+s*(r+.16),a+2.212,Z),.35,.202,'deepblue')
            for i in range(5):m.cyl(x+s*(r+.079+i*.031),a+.447+i*.342,Z-.139,.052,.29,'machined',6)
            u=x+s*(r+.08)*.706
            h=Z+.706*(r+.08)
            m.rod((u-s*.118,a+.989,h-.118),(u+s*.108,a+.989,h+.108),.149,'steel',16)
            m.rod((u+s*.094,a+.989,h+.094),(u+s*.142,a+.989,h+.142),.113,'navy',16)
    flange(m,x,-41.13,Z,3.32,'stainless')
    for s in SIDES:
        for j in range(2):
            u=x+s*(3.24+j*.256)
            h=Z-.74-j*.29
            m.roundpipe([(x+2.395*s,-49.8,h),(u,-49.8,h),(u,-42.08,h),(x+2.81*s,-42.08,h)],.091,'inox',.281)
            for v in (-48.42,-43.47):
                union(m,(u,v,h),(0,1,0),.091)
                m.box(u-.379*s,v,h-.151,1.012,.137,.118,'gun')


def burners(m,x):
    m.group('Annular combustor %g'%x)
    def radial(a,r,y):
        return Vector((x+r*cos(a),y,Z+r*sin(a)))
    m.rod((x,-41.15,Z),(x,-36.26,Z),3.311,'caststeel',72,3.582)
    for v,r in [(-40.883,3.433),(-38.11,3.602),(-36.48,3.657)]:
        flange(m,x,v,Z,r,'machined')
    # Each injector has a removable head, piloted centre and individual supply bend.
    m.ring(x,-40.37,Z,3.994,.131,'stainless','Y',64)
    for i in range(18):
        a=tau*(i+.5)/18
        p=radial(a,3.066,-37.78)
        q=radial(a,4.159,-39.794)
        d=(q-p).normalized()
        m.rod(p,q,.514,'stainless',32,.372)
        for t,r,k in [(.36,.573,'gun'),(.49,.554,'silver'),(.93,.47,'steel'),(1,.447,'machined')]:
            u=p.lerp(q,t)
            m.rod(u,u+d*.112,r,k,32)
        m.rod(q,q+d*.289,.233,'gun',24)
        m.roundpipe([q+d*.223,q+d*.424,radial(a,3.994,-40.37)],.075,'stainless',.103)
        for s in SIDES:
            b=q+Vector((-sin(a),0,cos(a)))*.337*s
            m.rod(b,b+d*.154,.052,'brass',6)
    for j in range(3):
        t=pi*.5+(j-1)*.197
        y=-43.135-j*.258
        m.roundpipe([radial(t,3.071,y),radial(t,4.593,y),
                     radial(t,4.593,-40.201),radial(t,4.102,-40.201)],.139,'machined',.348)
        union(m,radial(t,4.593,-42.026),(0,1,0),.139,8)
    for a in (.45,pi-.45,pi*.5):
        u=radial(a,4.58,-40.37)
        m.roundpipe([radial(a,3.916,-40.37),u,radial(a,4.58,-37.05),radial(a,3.44,-37.05)],.114,'inox',.241)
        union(m,radial(a,4.58,-38.228),(0,1,0),.114,8)
    u=x+3.914
    m.roundpipe([(u,-40.37,.11),(u,-40.37,Z-.043),(x+3.924,-40.37,Z)],.148,'hazard',.293)
    for h in (1.104,4.627):collar(m,u,-40.37,h,.237,'gun')


def expander(m,x):
    m.group('LP turbine %g'%x)
    a,b=-36.34,-30.147
    m.rod((x,a,Z),(x,b,Z),3.194,'cobalt',72,3.76)
    for v,r,k in [(a+.234,3.315,'deepblue'),(a+.778,3.379,'machined'),(b-.36,3.806,'caststeel')]:
        flange(m,x,v,Z,r,k)
    # Cast webs widen towards the diffuser with radiused shoulders at the split.
    for i in range(16):
        t=tau*i/16
        def section(v,r,h):
            def pt(q,w):return (x+q*cos(t)-w*sin(t),v,Z+q*sin(t)+w*cos(t))
            return [pt(r-.09,-.182),pt(r-.09,.182),pt(r+h,.079),pt(r+h,-.079)]
        m.m.solid([section(a+.82,3.25,.092),section(a+1.5,3.329,.418),
                   section(b-1.08,3.665,.318),section(b-.431,3.72,.063)],'skytrim')
    for s in SIDES:
        for i in range(12):
            m.cyl(x+s*(3.615+.029*i),-34.663+.297*i,Z-.196,.057,.394,'silver',6)
    m.rod((x,b-.112,Z),(x,-26.221,Z),3.882,'machined',64,2.881)
    for i in range(6):
        m.ring(x,b+.615*i,Z,3.87-.157*i,.067,'steel','Y',56)
    m.rod((x,-26.41,Z),(x,-25.824,Z),1.492,'deepblue',48)


def generator(m,x):
    m.group('Power shaft %g'%x,(x,-24.916,Z))
    m.rod((x,-25.997,Z),(x,-23.726,Z),.659,'machined',40)
    flange(m,x,-24.91,Z,.936,'cobalt')
    for j in range(6):
        a=tau*j/6
        m.rod((x+.77*cos(a),-25.344,Z+.77*sin(a)),(x+.77*cos(a),-24.487,Z+.77*sin(a)),.173,'gun',16)
    m.group('Alternator %g'%x)
    m.rod((x,-23.969,Z),(x,-13.11,Z),3.418,'cobalt',64)
    for y,k in [(-23.85,'silver'),(-23.16,'deepblue'),(-14.15,'deepblue'),(-13.57,'machined')]:
        m.rod((x,y-.163,Z),(x,y+.163,Z),3.513,k,64)
    for j in range(24):
        a=tau*j/24
        m.rot(x+3.464*cos(a),-18.668,Z+3.464*sin(a),.128,8.74,.147,'skytrim',(0,-a,0))
    m.rod((x,-13.24,Z),(x,-11.934,Z),2.21,'caststeel',48,1.64)
    m.rod((x,-12,Z),(x,-11.64,Z),1.664,'deepblue',48)
    for s in SIDES:
        u=x+3.499*s
        m.box(u,-18.53,5.319,.514,6.647,2.622,'deepblue',.081)
        for j in range(4):
            y=-20.99+1.627*j
            m.box(u+.293*s,y,5.421,.178,1.556,2.412,'porcelain',.05)
            m.box(u+.389*s,y+.594,6.22,.062,.087,.353,'gun')
            for k in range(4):m.box(u+.386*s,y-.14,7.37+.087*k,.044,.913,.04,'steel')
    m.box(x,-18.57,9.466,2.716,6.324,.446,'cobalt',.079)
    for j in range(24):m.box(x,-21.481+j*.251,9.891,2.356,.139,.121,'caststeel')
    for j in range(3):
        u=x+.52*(j-1)
        m.roundpipe([(u,-13.31,4.54),(u,-11.32,4.54),(u,-11.32,.113)],.138,'oxidegrey',.48)
        collar(m,u,-11.32,.51,.22,'steel')


def supports(m,x):
    m.group('Machine bed %g'%x)
    plinth(m,x,-32.451,7.06,41.75)
    for v,h in [(-51.77,4.306),(-45.321,3.811),(-38.362,2.573),(-32.454,3.447),
                (-27.33,3.891),(-22.72,3.619),(-15.114,3.619)]:
        m.box(x,v,.478,5.287,1.535,h-.66,'concrete',.106)
        m.box(x,v,h-.2,5.569,1.762,.23,'deepblue',.052)
        for s in SIDES:
            m.cyl(x+s*2.508,v,h,.092,.166,'silver',6)
            m.beam((x+s*2.339,v,h),(x+s*1.44,v,h+.62),.413,.346,'caststeel')
    # Service walk on the outside of each train. A clear stair descends towards the tanks.
    s=-1 if x<0 else 1
    u=x+4.721*s
    deck(m,u-.662,u+.662,-52.934,-12.52,3.473,'lf' if s<0 else 'rf')
    for i in range(9):
        v=-52.738+i*4.989
        m.box(u,v,.11,.535,.533,.286,'concrete')
        m.box(u,v,.381,.208,.217,2.877,'graphite')
        m.beam((u,v,2.32),(u-.636*s,v,3.29),.131,.148,'steel')
        m.box(u,v,3.164,1.361,.206,.17,'gun')
    for i in range(19):
        v=-12.52+(i+.5)*.275
        z=3.473-(i+1)*3.363/19
        m.box(u,v,z-.056,1.324,.293,.077,'galv')
        m.box(u,v-.133,z+.018,1.307,.032,.022,'hazard')
    for t in SIDES:
        a=u+t*.614
        m.beam((a,-12.52,3.36),(a,-7.295,.11),.115,.144,'gun')
        rail(m,(a,-12.52,3.473),(a,-7.295,.11),1.01,'hazard')
    for v in (-50.233,-43.51,-31.87,-18.81):
        a=u+s*.587
        m.box(a,v,3.414,.093,.095,3.163,'steel')
        m.box(a-s*.298,v,6.512,.693,.094,.098,'steel')
        m.box(a-s*.501,v,6.314,.457,.381,.212,'gun')
        m.box(a-s*.501,v,6.254,.39,.323,.065,'lamp')
    for v in (-48.114,-44.62,-21.76,-16.537):
        a=x+s*4.173
        m.box(a,v,3.429,.534,1.597,1.916,'caststeel',.043)
        for j in SIDES:
            m.box(a+s*.288,v+j*.378,3.624,.094,.718,1.61,'porcelain')
            m.box(a+s*.353,v+j*.378,4.701,.052,.443,.264,'navy')
            m.box(a+s*.386,v+j*.378,4.734,.018,.356,.174,'teal')
            for k in range(3):m.box(a+s*.366,v+j*.378,3.746+k*.081,.024,.462,.038,'gun')


def train_g2(m,x):
    intake(m,x)
    compressor(m,x)
    burners(m,x)
    expander(m,x)
    generator(m,x)
    supports(m,x)
