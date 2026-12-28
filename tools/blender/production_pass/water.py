"""Two generations of compact water works. All connections below the slab are implied."""
from works import *
from envelope import open_wall, flat_seams, roof_materials

def wet_finish(m):
    # Low-contrast ripples on the pool, long runoff marks on cast concrete.
    for key in ('effluent','545E53','989588','868574','958E82'):
        mat=material(key)
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        shader=nodes['Principled BSDF']
        noise,grit=[n for n in nodes if n.type=='TEX_NOISE']
        scale=nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.location=(-915,230)
        link(nodes.get('Texture Coordinate').outputs['Object'],scale.inputs[0])
        link(scale.outputs[0],noise.inputs['Vector'])
        pool=key in ('effluent','545E53')
        scale.inputs[1].default_value=(1.4,4,.2) if pool else (2.75,2.75,.23)
        if pool:
            shader.inputs['Roughness'].default_value=.351
            shader.inputs['Specular IOR Level'].default_value=.155
            shader.inputs['Metallic'].default_value=.048
            link(scale.outputs[0],grit.inputs['Vector'])
            grit.inputs['Scale'].default_value=5
            nodes.get('Bump').inputs['Strength'].default_value=.58
            for e,f in zip(nodes.get('Color Ramp').color_ramp.elements,(.43,.912)):
                e.color=(*[v*f for v in mat.diffuse_color[:3]],1)

def sleeve(m,x,y,r):
    m.cyl(x,y,.101,r*1.52,.068,'iron')
    flange(m,x,y,.177,r,'Z')

def gate(m,x,y,z,r=.22):
    m.cyl(x,y,z-.14,.19,.26,'gun',16)
    m.rod((x,y,z),(x,y-.33,z),.056,'brass')
    valve(m,x,y-.33,z,r)

def access(m,x,y,z):
    ladder(m,x,y,.104,z,'galv')
    for a in (-1,1):
        m.roundpipe([(x+a*.28,y,z-.06),(x+a*.28,y,z+.84),(x+a*.38,y-.29,z+.84),
                     (x+a*.38,y-.29,z)],.035,'yellow')
        for h in (.51,1.37,2.09):
            m.rod((x+a*.28,y,h),(x+a*.28,y-.29,h),.032,'gun')

def clarifier(m,x,y,r):
    B=m.box;C=m.cyl;R=m.rod
    old=m.g==1
    m.group('Settling basin')
    C(x,y,.101,r,.21,'concrete',96)
    # Hollow cast shell with a lower annular overflow channel and inner weir.
    def sector(i,n,ri,ro,z,h,k):
        m.m.solid([[(x+d*cos(tau*j/n),y+d*sin(tau*j/n),v)
                    for d,j in ((ri,i),(ro,i),(ro,i+1),(ri,i+1))] for v in (z,z+h)],k)
    for i in range(96):
        a=tau*(i+.5)/96
        def trim(d,z,w,l,h,k):
            m.rot(x+d*cos(a),y+d*sin(a),z,w,l,h,k,(0,0,a))
        sector(i,96,r-.192,r,.305,1.995,('989588','958E82','989588','868574')[i//4%4])
        sector(i,96,r-.218,r+.026,2.3,.096,m.vary('paving'))
        sector(i,96,r-.49,r-.18,1.74,.08,'gun')
        sector(i,96,r-.49,r-.445,1.8,.18,'steel')
        sector(i,96,r-.444,r-.184,1.822,.032,'545E53')
        trim(r-.47,2.007,.045,r*.038,.068,'galv')
        if i%4==0:trim(r,1.30,.022,.023,1.965,'mortar')
        if m.rand.random()<.64:
            h=m.rand.uniform(.18,1.6)
            trim(r-.004,2.29-h/2,.016,m.rand.uniform(.018,.083),h,m.vary('777158'))
        for h in (.7,1.61):
            if i%3==1:R((x+(r-.02)*cos(a),y+(r-.02)*sin(a),h),
                         (x+(r+.005)*cos(a),y+(r+.005)*sin(a),h),.024,'rock',8)
    # Damp concrete under weep joints and a tide mark around the base.
    rng=random.Random(721)
    for i in range(96):
        a=(i+.5)*tau/96
        for j in range(rng.randint(1,4)):
            v=rng.uniform(-r*.029,r*.029)
            q=rng.uniform(.062,.437)
            m.rot(x+(r-.001)*cos(a)-v*sin(a),y+(r-.001)*sin(a)+v*cos(a),.109+q*.5,
                  .012,rng.uniform(.034,.109),q,rng.choice(('737257','707159','77715D')),(0,0,a))
    m.group('Settled water')
    C(x,y,1.953,r-.487,.027,'545E53' if old else 'effluent',96)
    for j in range(63):
        a=m.rand.uniform(0,tau);d=m.rand.uniform(.79,r-.57)
        m.tube([(x+d*cos(a+i*.029),y+d*sin(a+i*.029),1.98) for i in range(m.rand.randint(3,10))],
               m.rand.uniform(.005,.015),m.rand.choice(('949783','727F74','B1B4A2')),5)
    m.group('Centre feedwell')
    C(x,y,.28,.26,.133,'steel')
    C(x,y,.939,.345,.049,'steel')
    C(x,y,.97,.67,.94,'gun',48)
    C(x,y,1.91,.62,.09,'galv',48)
    m.group('Clarifier rake',(x,y,1.98))
    C(x,y,.413,.335,.526,'gun',32)
    C(x,y,2.004,.127,.45,'gun')
    C(x,y,2.05,.36,.133,'steel')
    for a in (-1,1):
        B(x+a*(r-.31)/2,y,.53,r-.93,.085,.131,'steel')
        B(x+a*(r-.62)/2,y,2.092,r-.62,.071,.068,'steel')
        for j in range(5):
            width=(r-.98)/5
            u=x+a*(.36+(j+.5)*width)
            m.rot(u,y,.43,width*1.03,.049,.186,'iron',(0,0,.21))
            m.rot(u,y,2.007,width*1.03,.042,.109,'galv',(0,0,.14))
            R((u,y,2.111),(u,y,2.022),.028,'gun')
    m.group('Fixed bridge')
    angle=.515 if old else .847
    def p(t,s,z):return x+t*cos(angle)-s*sin(angle),y+t*sin(angle)+s*cos(angle),z
    # Splayed catwalk gives access past the drive. Only the low sweeps rotate.
    k='gun' if old else 'yellow'
    sections=[(-r,.48),(-1.54,.48),(-.63,1.09),(.63,1.09),(1.54,.48),(r+.28,.48)]
    for (t,w),(u,v) in zip(sections,sections[1:]):
        m.m.solid([[p(t,-w,h),p(u,-v,h),p(u,v,h),p(t,w,h)] for h in (2.605,2.657)],'gun')
        n=ceil((u-t)/.095)
        for j in range(n):
            f=(j+.5)/n;l=t+f*(u-t);s=w+(v-w)*f
            m.beam(p(l,-s,2.67),p(l,s,2.67),.041,.034,'galv')
        for a in (-1,1):
            m.beam(p(t,a*w,2.514),p(u,a*v,2.514),.117,.197,k)
            m.beam(p(t,a*w,2.694),p(u,a*v,2.694),.049,.109,k)
            rail(m,p(t,a*w,2.68),p(u,a*v,2.68),.996,'yellow' if not old or t>=.63 else 'steel')
            for j in range(0,n,3):
                f=(j+.4)/n;s=(w+f*(v-w))*a;l=t+(u-t)*f
                R(p(l,s,2.53),p(l,s+a*.076,2.53),.026,'iron',8)
            if not old:
                for j in range(2):
                    m.beam(p(t+j*(u-t)/2,a*(w+j*(v-w)/2),2.72+.91*j),
                           p(t+(j+1)*(u-t)/2,a*(w+(j+1)*(v-w)/2),3.63-.91*j),.047,.047,k)
    rail(m,p(-r,-.48,2.68),p(-r,.48,2.68),1,k)
    for a in (-1,1):
        for b in (-1,1):
            m.rot(*p(a*(r-.13),b*.44,2.412),.38,.192,.091,'iron',(0,0,angle))
    m.group('Drive and reducer')
    for z,d,h,mat in [(2.403,.45,.19,'steel'),(2.68,.482,.127,'yellow' if not old else 'steel'),
                      (2.8,.358,.31,'gun'),(3.102,.403,.072,'galv'),(3.17,.235,.535,'blue'),
                      (3.69,.261,.095,'steel'),(3.784,.209,.035,'galv')]:
        C(x,y,z,d,h,mat,32)
    for j in range(16):
        a=j*tau/16
        C(x+.411*cos(a),y+.411*sin(a),2.806,.026,.052,'iron',6)
        C(x+.235*cos(a),y+.235*sin(a),3.194,.023,.462,'navy',6)
    m.roundpipe([(x,y,3.33),(x+.324,y,3.33),(x+.525,y,2.88),(x+.525,y,2.6)],.036,'rubber')
    m.group('Bridge access')
    # Keep deck, handrails and the rear ladder on a single radial axis.
    m.rot(*p(r+.84,0,2.595),1.18,1.281,.17,'steel',(0,0,angle))
    for a in (-1,1):
        rail(m,p(r+.28,.48*a,2.68),p(r+1.42,.584*a,2.68),1)
        rail(m,p(r+1.42,.584*a,2.68),p(r+1.42,.36*a,2.68),1)
        for t in (r+.37,r+1.34):
            m.rot(*p(t,a*.543,1.317),.119,.12,2.437,'gun',(0,0,angle))
            m.rot(*p(t,a*.543,.141),.243,.246,.082,'steel',(0,0,angle))
        m.beam(p(r+.37,a*.543,1.519),p(r+1.34,a*.543,2.54),.093,.084,'gun')
        m.roundpipe([p(r+1.67,.298*a,.105),p(r+1.67,.298*a,3.526),
                     p(r+1.42,.36*a,3.526),p(r+1.42,.36*a,2.68)],.036,'yellow')
        for z in (.403,1.61,2.507):
            R(p(r+1.67,.298*a,z),p(r+1.34,.543*a,z),.036,'steel')
    for j in range(9):
        R(p(r+1.67,-.298,.362+j*.269),p(r+1.67,.298,.362+j*.269),.028,'galv')

def sheet(m,x,y,w,d,h,slope,side):
    # Individual galvanized sheets, with a short upper lap over the lower row.
    pitch=atan2(slope,1)*side
    def strip(u,v,z,l,b,t,k):
        m.rot(x+side*u,v,h-u*slope+z,l/cos(pitch),b,t,k,(0,pitch,0))
    strip(w/2,y,-.055,w,d,.071,'gun')
    n=ceil(d/.82);dy=d/n
    for j in range(n):
        y0=y-d/2+j*dy
        for start,end,lap in ([(0,w*.53,.021),(w*.5,w,0)] if w>2 else [(0,w,0)]):
            k=m.rand.choice(('858887','8A8C87','777E81','7D8183','96948F'))
            prev=None
            for i in range(31):
                t=y0+dy*i/30
                dz=.026*cos(i*tau/6)+lap
                pair=[]
                for u in (start,end):
                    pair.append(len(m.m.vertices))
                    m.m.vertices.append((x+side*u,t,h-slope*u+dz))
                if prev:
                    quad=(*prev,*pair[::-1])
                    m.m.face(quad if side>0 else quad[::-1],k)
                prev=pair
            for j2 in (0,2,4):
                m.cyl(x+side*(end-.095),y0+dy*j2/5,h-(end-.095)*slope+lap+.019,.019,.024,'gun',6)
            if m.rand.random()<.64:
                l=m.rand.uniform(.13,.44)
                strip(end-l/2,y0+.6*dy,.027+lap,l,.022,.006,'947159')
        strip(w/2,y0,.044,w,.03,.02,'steel')
    for a in (-1,1):
        strip(w/2,y+a*d/2,-.036,w,.081,.182,'steel')
    strip(.068,y,.057,.143,d+.044,.043,'steel')

def pitched(m):
    m.group('Galvanized gable')
    for side in (-1,1):
        sheet(m,-5,-3.135,3.196,3.77,5.452,.425,side)
        x=-5+side*3.215
        m.box(x,-3.135,3.954,.174,3.83,.068,'gun')
        for a in (-1,1):
            m.box(x+a*.081,-3.135,3.976,.025,3.83,.118,'galv')
        for j in range(6):m.box(x-side*.067,-4.86+j*.691,3.914,.269,.058,.057,'iron')
        m.roundpipe([(x,-4.618,4.035),(x,-4.618,.394),(x,-4.934,.226)],.078,'steel')
        for z in (.67,2.49,3.67):
            m.cyl(x,-4.618,z,.096,.061,'gun')
            m.box(x-side*.1,-4.618,z,.231,.064,.05,'iron')
    for y in (-4.795,-1.475):
        for j in range(9):
            w=5.92-j*.65
            wall(m,-5,y,4.027+j*.139,w,.14,'brick')
    m.box(-5,-4.91,4.162,1.01,.051,.511,'gun')
    for j in range(6):m.rot(-5,-4.956,4.222+j*.076,.943,.105,.039,'steel',(-.36,0,0))

def flat(m,x,y,z,w,d,vent=False,drain_at=.36):
    m.group('Felt and parapets')
    B=m.box
    B(x,y,z-.118,w,d,.135,'concrete')
    flat_seams(m,x,y,z+.015,w-.19,d-.19)
    for a in (-1,1):
        for u,v,l,b in ((x+a*(w/2-.071),y,.142,d),(x,y+a*(d/2-.071),w-.284,.142)):
            B(u,v,z,l,b,.199,'paving')
            B(u,v,z+.194,l+.056,b+.056,.058,'galv')
        X=x+a*(w/2+.062)
        B(X,y-d*drain_at,z-.164,.25,.306,.31,'steel',.02)
        B(X-a*.119,y-d*drain_at,z+.063,.355,.212,.076,'gun')
        m.cyl(X,y-d*drain_at,.108,.077,z-.21,'galv')
        for h in (.28,z*.52,z-.39):m.cyl(X,y-d*drain_at,h,.092,.066,'gun')
    if vent:
        B(x-1.58,y+.25,z+.048,1.33,1.19,.16,'gun')
        louvre(m,x-1.58,y+.25,z+.201,1.19,1.02,.792)
        for a in (0,.45):
            m.cyl(x+1.82+a,y+.91,z+.043,.164,.132,'gun')
            m.cyl(x+1.82+a,y+.91,z+.14,.084,.459,'steel')
            m.cyl(x+1.82+a,y+.91,z+.574,.149,.068,'galv',16,.082)

def pump_house(m):
    old=m.g==1
    B=m.box;C=m.cyl;R=m.rod
    m.group('Pump hall')
    k='brick' if old else 'cream'
    # Model in the original frontage coordinates, with the inlet wing to the west.
    wing=0 if old else m.w-18
    for side in (-1,1):
        x=-5+side*2.97-(wing if side<0 else 0)
        open_wall(m,side,x,-4.795,-1.475,.102,4.03,k,[(-3.117,1.511,1.882,1.342,4,2)])
        B(x,-3.135,.105,.253,3.32,.345,'concrete')
        wall(m,-5+side*2.586,-4.795,.102,.77,3.93,k)
        if not old:
            B(x,-3.135,3.196,.231,3.32,.434,'green')
            B(-5+side*2.586,-4.795,3.196,.77,.247,.434,'green')
            B(-5+side*2.586,-4.795,.107,.77,.245,.771,'concrete')
        B(-5+side*2.197,-4.829,.104,.17,.296,3.051,'steel')
        B(-5+side*2.197,-4.831,.11,.244,.362,.319,'gun')
    if wing:
        mid=-7.97-wing/2
        open_wall(m,0,-4.795,-7.97-wing,-7.97,.102,4.03,k,[(mid,1.282,2.92,1.455,5,2)])
        B(mid,-4.795,.107,wing,.245,.771,'concrete')
        B(mid,-4.795,3.196,wing,.247,.434,'green')
        B(-7.97,-4.795,.106,.16,.266,3.078,'concrete')
        # Enclosed coarse screening and a vented control cabinet upstream of the pumps.
        B(mid,-2.49,.11,1.44,.614,2.23,'green',.032)
        panel(m,mid,-2.811,1.35,.786,.694)
        for j in range(6):B(mid,-2.804,.452+j*.093,.922,.044,.042,'gun')
        B(mid,-3.31,3.28,1.203,.196,.066,'lamp')
    wall(m,-5-wing/2,-1.475,.102,5.95+wing,3.928,k)
    wall(m,-5,-4.795,3.131,4.405,.898,k)
    B(-5,-4.798,2.993,4.688,.306,.203,'concrete')
    B(-5,-4.761,2.804,4.266,.29,.217,'gun')
    if not old:B(-5,-4.795,3.196,4.405,.247,.434,'green')
    for j in range(4):B(-5,-4.918,2.814+j*.044,4.273,.028,.022,'galv')
    for X in (-6.41,-3.59):
        B(X,-4.999,3.023,.609,.18,.134,'gun')
        B(X,-5.013,2.988,.534,.153,.044,'lamp')
    m.lamp(-5,-4.45,2.565,128)
    if old:pitched(m)
    else:
        roof_materials(False)
        flat(m,-5-wing/2,-3.135,4.088,6.265+wing,3.583,True)
    m.group('Pump set')
    R((-7.4-wing,-3.23,.55),(-2.83,-3.23,.55),.206,'gun')
    # All three discharges tee into a larger header with removable end caps.
    R((-6.76,-2.36,2.307),(-3.24,-2.36,2.307),.184,'steel')
    for x in (-6.76,-3.24):
        flange(m,x,-2.36,2.307,.184,'X')
    m.roundpipe([(-5,-2.36,2.31),(-5,-2.36,.111)],.172,'steel')
    sleeve(m,-5,-2.36,.172)
    for x in (-6.417,-5,-3.583):
        B(x,-3.967,.106,1.093,1.444,.188,'concrete',.041)
        B(x,-3.967,.293,.903,1.39,.13,'iron')
        for a in (-1,1):
            B(x+a*.192,-4.305,.418,.115,.539,.217,'blue')
            B(x+a*.192,-4.305,.416,.204,.629,.049,'steel')
            for t in (-4.582,-4.041):C(x+a*.192,t,.464,.032,.04,'gun',6)
        B(x,-3.746,.418,.409,.231,.134,'blue')
        R((x,-3.238,.55),(x,-3.821,.805),.149,'gun')
        R((x,-3.569,.794),(x,-3.954,.794),.369,'blue',32)
        R((x,-3.883,.794),(x,-4.063,.794),.204,'steel')
        R((x,-4.042,.794),(x,-4.594,.794),.295,'blue',24)
        for j in range(16):
            a=tau*j/16;u=x+.288*cos(a);h=.794+.288*sin(a)
            R((u,-4.077,h),(u,-4.57,h),.031,'blue',6)
        for t,r,k in [(-4.617,.309,'navy'),(-4.662,.253,'steel'),(-4.691,.205,'blue')]:
            R((x,t+.067,.794),(x,t,.794),r,k,24)
        for j in range(7):
            B(x,-4.694,.667+.042*j,.336-abs(3-j)*.034,.016,.014,'navy')
        m.roundpipe([(x,-3.776,.906),(x,-3.776,2.307),(x,-2.36,2.307)],.145,'steel')
        for h in (1.282,1.995):flange(m,x,-3.776,h,.145,'Z')
        gate(m,x,-3.776,1.647,.267)
        R((x,-3.776,2),(x+.361,-3.776,2),.032,'brass')
        R((x+.361,-3.74,2),(x+.361,-3.898,2),.134,'gun',20)
        R((x+.361,-3.89,2),(x+.361,-3.906,2),.107,'white',20)
        R((x+.361,-3.911,2),(x+.415,-3.911,2.046),.01,'black',6)
        B(x+.315,-4.209,.774,.16,.278,.223,'navy')
        m.roundpipe([(x+.37,-4.207,.868),(x+.546,-4.207,.501),(x+.546,-3.23,.272),
                     (x+.546,-2.97,2.689),(x+.546,-1.51,2.713)],.034,'rubber')
    m.group('West raw inlet')
    R((-9-wing,-4.13,.45),(-7.412-wing,-4.13,.45),.231,'gun')
    flange(m,-8.569-wing,-4.13,.45,.231,'X')
    B(-7.405-wing,-3.69,.105,.881,1.395,.817,'iron')
    if old:
        m.group('Inclined inlet screen')
        m.roundpipe([(-7.836,-4.13,.45),(-7.836,-5.499,.27)],.109,'gun')
        B(-7.293,-5.519,.105,1.64,1.96,.239,'concrete')
        B(-7.293,-5.519,.338,1.52,1.92,.057,'545E53')
        for a in (-1,1):
            u=-7.293+a*.766
            B(u,-5.578,.333,.106,1.866,.224,'steel')
            m.beam((u,-6.453,.395),(u,-4.798,1.617),.123,.129,'gun')
            rail(m,(u,-6.453,.434),(u,-4.798,1.636),.678)
            B(u,-4.842,.413,.113,.152,1.216,'steel')
        for j in range(18):
            u=-7.966+j*.079
            m.beam((u,-6.411,.415),(u,-4.862,1.583),.039,.077,'galv')
        for t,h in ((-6.389,.435),(-4.855,1.602)):
            R((-8.128,t,h),(-6.477,t,h),.091,'gun')
        B(-7.288,-4.874,1.543,1.529,.303,.258,'steel',.045)
    else:
        B(-7.405-wing,-3.698,.91,.91,1.413,.64,'steel')
        for j in range(11):B(-7.405-wing,-4.284+.116*j,1.55,.814,.041,.037,'gun')


def canopy(m,x,y,w,d,h):
    feet(m,x,y,.103,w-.35,d-.37,h-.252)
    for a in (-1,1):
        B=m.box
        B(x,y+a*(d-.37)/2,h-.2,w-.23,.106,.129,'gun')
        for b in (-1,1):
            X=x+b*(w-.35)/2;Y=y+a*(d-.37)/2
            m.beam((X,Y,h-.625),(X-b*.433,Y,h-.164),.061,.074,'steel')
    for a in (-1,1):sheet(m,x,y,w/2,d,h+w*.055,.11,a)

def sampling(m):
    B=m.box;C=m.cyl
    x=.698;y=-4.285
    m.group('Sampling station')
    if m.g==1:
        canopy(m,x,y,2.794,1.929,2.368)
    else:
        open_wall(m,0,-5.054,-.699,2.095,.102,2.48,'cream',[(x,1.134,2.236,.932,4,2)])
        wall(m,x,-3.419,.103,2.794,2.371,'cream')
        wall(m,2.095,-4.238,.103,1.648,2.37,'cream',True)
        B(-.699,-4.238,2.127,.166,1.648,.352,'green')
        B(2.095,-4.238,2.127,.24,1.648,.352,'green')
        B(x,-5.054,2.209,2.835,.223,.219,'green')
        B(x,-5.054,.104,2.835,.242,.383,'concrete')
        flat(m,x,-4.238,2.52,3.051,1.959)
        m.group('Dosing skid')
        B(.53,-2.844,.103,2.294,.837,.25,'concrete')
        for j in range(2):
            u=.024+j*.873
            C(u,-2.821,.352,.352,1.094,'cream')
            for z in (.436,1.139,1.422):C(u,-2.821,z,.365,.052,'green')
            m.roundpipe([(u,-2.821,1.399),(u,-2.821,1.795),(u,-1.583,1.795)],.035,'silver')
            B(u,-2.755,1.45,.226,.241,.197,'blue')
    m.group('Sample rack')
    bench(m,x,y,.111,2.077,.811,.837,'silver')
    B(x,y+.23,.943,1.957,.091,.688,'gun')
    for j,k in enumerate(('effluent','lightglass','545E53','lightglass','effluent')):
        u=x+(j-2)*.365
        C(u,y-.134,.951,.097,.353,k)
        C(u,y-.134,1.289,.097,.097,'galv',16,.051)
        C(u,y-.134,1.381,.057,.066,'cream')
        C(u,y-.134,1.04,.1,.074,'paper')
        m.roundpipe([(u,y+.224,1.533),(u,y-.137,1.533),(u,y-.137,1.472)],.025,'brass')
    B(-1.413,-4.707,.105,.441,.444,.124,'concrete')
    B(-1.413,-4.707,.217,.143,.177,1.236,'gun')
    panel(m,-1.413,-4.707,.904,.603,.988)

def press(m):
    B=m.box;R=m.rod
    x=4.885;y=-4.131
    m.group('Plate press')
    canopy(m,x,y,4.145,2.33,2.517)
    for a in (-1,1):
        B(x+a*1.342,y,.105,.254,1.504,1.941,'blue',.038)
        B(x+a*1.342,y,.106,.522,1.661,.133,'gun')
        B(x,y+a*.751,1.24,2.873,.124,.162,'navy')
        B(x,y+a*.751,1.399,2.918,.108,.036,'silver')
    for j in range(14):
        u=x-1.112+j*.138
        B(u,y,.764,.118,1.247,1.251,'steel' if j%2 else 'paving',.026)
        B(u,y,.797,.061,1.28,1.183,'galv',.012)
        for a in (-1,1):
            B(u,y+a*.687,1.429,.085,.228,.086,'blue')
        R((u,y-.584,.942),(u,y-.797,.942),.032,'brass',8)
    B(x,y,.162,2.311,1.344,.416,'steel',.032)
    for j in range(7):B(x-1.092+j*.364,y-.684,.174,.048,.042,.389,'galv')
    B(x,y-.799,.762,2.356,.152,.097,'gun')
    m.roundpipe([(x+1.079,y-.789,.812),(x+1.079,y-.789,.109)],.058,'steel')
    m.group('Hydraulic cylinder')
    R((x+1.166,y,1.386),(x+1.935,y,1.386),.261,'navy',24)
    R((x+1.919,y,1.386),(x+1.965,y,1.386),.274,'gun',24)
    B(x+1.692,y,.103,.506,.93,.651,'blue',.065)
    for j in (-1,1):
        m.roundpipe([(x+1.774,y+j*.21,1.391),(x+1.934,y+j*.383,1.315),
                     (x+1.886,y+j*.24,.687)],.033,'rubber')
    m.group('Press follower',(x+.859,y,1.386))
    B(x+.859,y,.722,.153,1.391,1.366,'blue',.039)
    R((x+.89,y,1.386),(x+1.474,y,1.386),.138,'silver',24)
    m.group('Sludge feed')
    m.roundpipe([(2.659,y,.106),(2.659,y,1.386),(3.468,y,1.386)],.123,'gun')
    sleeve(m,2.659,y,.122)
    gate(m,2.659,y,.839,.172)
    flange(m,3.207,y,1.386,.122,'X')

def underflow(m):
    B=m.box;R=m.rod
    m.group('Underflow pump and return')
    # Route the underflow to an accessible transfer skid. A tee drops to
    # the buried press line. G2 recirculates part of the sludge to the lanes.
    old=m.g==1
    u,v=(-5.352,3.354) if old else (-8.07,8.76)
    B(u,v,.105,2.312,1.044,.214,'concrete',.048)
    motor(m,u-.432,v,.319,.842,'blue')
    m.cyl(u+.381,v,.323,.318,.742,'gun',24)
    R((u+.11,v,.715),(u+.29,v,.715),.149,'steel')
    if old:
        m.roundpipe([(-2.215,v,.62),(u+.58,v,.62)],.157,'gun')
        flange(m,-3.269,v,.62,.157,'X')
        B(-3.583,v,.104,.276,.274,.361,'concrete')
    else:
        m.roundpipe([(u+.406,6.61,.62),(u+.406,v,.62)],.157,'gun')
    line_y=6.503 if old else v
    line=[(u+.38,v,.941),(u+.38,v,1.403)]
    if old:line.append((u+.38,line_y,1.403))
    # Keep the route to the ladder clear by taking G2 below the slab.
    end=-.095 if old else -3.25
    m.roundpipe([*line,(end,line_y,1.403),(end,line_y,.45 if old else .101)],.139,'gun')
    if not old:sleeve(m,end,line_y,.139)
    v=line_y
    for j in range(3):
        X=u+1.245+j*(end-u-1.942)*.5
        flange(m,X,v,1.403,.139,'X')
        B(X,v,.105,.174,.211,1.097,'steel')
        B(X,v,1.182,.323,.293,.084,'gun')
        B(X,v,.105,.427,.397,.182,'concrete')
    m.roundpipe([(u+1.637,v,1.404),(u+1.637,v,.102)],.115,'gun')
    sleeve(m,u+1.637,v,.115)
    gate(m,u+1.637,v,.853,.174)
    m.group('North sludge outlet')
    if not old:
        v=m.d/2-.264
        m.roundpipe([(-.095,v,.102),(-.095,v,.45),(-.095,m.d/2,.45)],.139,'gun')
    else:R((-.095,v,.45),(-.095,m.d/2,.45),.139,'gun')
    B(-.095,v,.103,.327,.366,.212,'concrete')
    flange(m,-.095,m.d/2-.107,.45,.139)

def polishing(m):
    B=m.box;C=m.cyl
    m.group('Media filter')
    C(7.582,-3.309,.105,.561,.179,'concrete')
    C(7.582,-3.309,.284,.401,1.647,'steel',40)
    C(7.582,-3.309,1.927,.406,.177,'galv',40,.229)
    for z in (.334,1.043,1.823):C(7.582,-3.309,z,.433,.072,'blue',32)
    if m.g==1:
        m.roundpipe([(5.317,-.289,1.817),(6.369,-.289,1.817),(6.369,-.289,1.36),
                     (7.582,-.289,1.36),(7.582,-3.309,1.36)],.161,'steel')
        flange(m,6.969,-.289,1.36,.161,'X')
        B(7.582,-.518,.103,.292,.295,1.138,'gun')
        flange(m,7.582,-1.675,1.36,.161)
    else:
        # Buried transfer from the circular tank keeps the air header independent.
        m.roundpipe([(8.3,-3.309,.102),(8.3,-3.309,1.41),(7.582,-3.309,1.41)],.148,'steel')
        sleeve(m,8.3,-3.309,.148)
        gate(m,8.3,-3.309,.978,.195)
    m.group('East clean outlet')
    m.roundpipe([(7.582,-3.361,.45),(7.582,-4.13,.45),(9,-4.13,.45)],.194,'blue')
    flange(m,8.474,-4.13,.45,.194,'X')
    B(8.018,-4.13,.101,.244,.396,.171,'concrete')


def aeration(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Biological basins')
    # Extend each lane in 1 m pours and add a pair of diffuser banks every 2 m.
    extra=m.d-14
    ymid=2.243+extra/2
    banks=4+int(extra/2)
    length=7.833+extra
    segments=round(length)
    B(4.36,ymid,.103,7.941,length,.239,'concrete')
    for a in (-1,1):
        for j in range(segments):
            k=m.rand.choice(('989588','868574','958E82'))
            B(4.36+3.834*a,ymid+length*((j+.5)/segments-.5),.327,.262,length/segments-.006,2.029,k)
        for j in range(8):
            B(.894+.99*j,ymid+a*(3.776+extra/2),.327,.986,.271,2.029,k)
        for X,Y,w,d in [(4.36+3.834*a,ymid,.311,length),(4.36,ymid+a*(3.776+extra/2),7.68,.317)]:
            B(X,Y,2.35,w,d,.119,'paving')
        rail(m,(4.36+3.873*a,-1.539,2.466),(4.36+3.873*a,6.051+extra,2.466))
        for Y in (-1.539,6.051+extra):rail(m,(4.36+3.87*a,Y,2.466),(4.36+.44*a,Y,2.466))
        rail(m,(4.36+.436*a,-1.518,2.47),(4.36+.436*a,6.036+extra,2.47))
        for j in range(banks):
            v=-.913+j*(length-1.584)/(banks-1)
            B(4.36+a*3.983,v,.11,.148,.193,2.177,'concrete')
    rail(m,(3.917,-1.53,2.468),(4.803,-1.53,2.468))
    B(4.36,ymid,.315,.274,7.756+extra,2.055,'concrete')
    B(4.36,ymid,2.36,.97,7.81+extra,.072,'gun')
    for j in range(91+round(extra/.085)):B(4.36,-1.577+j*.085,2.43,.95,.038,.041,'galv')
    access(m,4.36,6.429+extra,2.47)
    m.group('Blower and air header')
    B(-1.198,-2.138,.103,1.241,1.223,.294,'concrete')
    motor(m,-1.313,-2.133,.393,.69,'green')
    C(-.72,-2.133,.397,.249,.744,'blue')
    m.roundpipe([(-.72,-2.133,.994),(-.72,-2.133,2.912),(7.739,-2.133,2.912),
                 (7.739,-1.211,2.912),(7.739,-1.211,2.679),(7.739,5.464+extra,2.679)],.141,'blue')
    m.roundpipe([(.978,-2.133,2.912),(.978,-1.211,2.912),(.978,-1.211,2.679),
                 (.978,5.464+extra,2.679)],.141,'blue')
    for x in (.048,2.23,4.36,6.48,7.501):
        flange(m,x,-2.133,2.912,.141,'X')
        B(x,-2.133,.105,.112,.121,2.623,'gun')
        B(x,-2.133,2.663,.457,.214,.083,'steel')
        B(x,-2.133,.103,.286,.284,.15,'concrete')
    for s in (-1,1):
        x=4.36+s*1.978
        B(x,ymid,2.074,3.516,7.368+extra,.046,'effluent')
        u=4.36+s*3.381
        for j in range(banks):
            y=-.721+j*1.979
            m.roundpipe([(u,y,2.678),(u-s*.401,y,2.678),(u-s*.401,y,.612),
                         (x-s*1.231,y,.612)],.075,'blue')
            B(u+s*.201,y,2.404,.516,.088,.149,'gun')
            flange(m,u,y+.222,2.679,.141)
            for k in range(6):
                U=x-.994+.391*k
                C(U,y,.604,.145,.096,'black',12)
            if j%2==0:
                C(u,y,2.768,.048,.116,'brass')
                valve(m,u,y,2.881,.136,'red','Z')
        m.group('Air plumes',(4.36,ymid,2.118))
        for j in range(banks):
            y=-.721+j*1.979
            # Breezy patches of broken foam collect over each submerged diffuser bank.
            foam=random.Random(401+j+10*s)
            for k in range(7):
                u=x+(k-3)*.391
                v=y+foam.uniform(-.252,.252)
                for b in range(7):
                    f=foam.random()
                    X=u+foam.uniform(-.179,.179);Y=v+foam.uniform(-.298,.298)
                    shade=foam.choice(('919D90','81948C','D0D5C7'))
                    a=foam.uniform(-.427,.427)
                    base=len(m.m.vertices)
                    for t in range(12):
                        dx=(.056+.142*f)*cos(t*tau/12)
                        dy=(.021+.038*f)*sin(t*tau/12)*foam.uniform(.55,1.33)
                        m.m.vertices.append((X+dx*cos(a)-dy*sin(a),Y+dy*cos(a)+dx*sin(a),2.122+.008*f))
                    m.m.face(tuple(range(base,base+12)),shade)
            for i in range(30):
                U=x+m.rand.uniform(-1.32,1.32);V=y+m.rand.uniform(-.53,.53)
                size=m.rand.uniform(.132,.33)
                for b in range(11):
                    a=m.rand.random()*tau
                    d=m.rand.random()*size
                    r=m.rand.uniform(.012,.071)
                    X=U+d*cos(a);Y=V+d*sin(a)
                    m.m.solid([[(X+r*w*cos(t*tau/6),Y+r*w*sin(t*tau/6),2.118+r*h)
                                for t in range(6)] for w,h in ((1,0),(.82,.434),(.37,.611))],
                              m.rand.choice(('DBDBD0','BCC6BC','F2F0E2','96A698')))
                if i%3==0:
                    a=m.rand.uniform(0,tau)
                    m.tube([(U+size*1.37*cos(a+i*.36),V+size*sin(a+i*.36),2.123) for i in range(7)],
                           .009,'AAB5A9',5)
        m.group('Blower and air header')
    m.group('Mixed liquor and sludge return')
    # Separate screened feed and return inlets in the end wall, buried at grade.
    flange(m,2.313,6.66+extra,1.27,.124,'Z')
    for x in (2.313,6.408):
        m.roundpipe([(x,6.66+extra,.108),(x,6.66+extra,1.474),(x,5.771+extra,1.474)],.124,'gun')
        sleeve(m,x,6.66+extra,.124)
        flange(m,x,6.66+extra,.809,.124,'Z')

def build(m):
    wet_finish(m)
    old=m.g==1
    radius=m.f['clarifier_diameters_m'][m.g-1]/2
    if old:
        pad(m,k='paving')
        clarifier(m,1.5,1.62,radius)
    pump_house(m)
    sampling(m)
    press(m)
    if old:underflow(m)
    polishing(m)
    if not old:aeration(m)
    m.group('Service aisle')
    west=-6.54 if old else -12.19
    span=8.313-west
    for y in (-5.505,-6.781):
        m.box(.877 if old else west+span/2,y,.104,14.927 if old else span,.067,.006,'yellow')
    m.box(.877 if old else west+span/2,-6.446,.104,14.927 if old else span,.347,.018,'iron')
    for j in range(157 if old else round(span/.095)):m.box(west+.003+j*.095,-6.446,.122,.046,.329,.018,'steel')
    for x in (west,8.313):m.box(x,-6.149,.108,.057,1.294,.018,'yellow')
    if not old:
        # Anchor the treatment train to the southeast corner. Rebase the
        # glazing inspection coordinates with the meshes, lights and pivots.
        dx,dy=(m.w-18)/2,(14-m.d)/2
        m.place(dx,dy)
        m.window_bays=[(axis+(dx if side else dy),side,centre+(dy if side else dx),*rest)
                       for axis,side,centre,*rest in m.window_bays]
        pad(m,k='paving')
        clarifier(m,-4.8,2.1,radius)
        underflow(m)
    m.views=[('roof',(.283,-1,2.18),()),('windows',(.532,-1,.413),()),
             ('clarifier',(.318,-1,1.073),()),('workshop',(.316,-1,.705),())]
