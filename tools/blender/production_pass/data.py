"""TL5 compute centre with a removable roof over ten racks of ten servers."""
from service_halls import *
from envelope import flat_seams

def cooler(m,x,y,index):
    B=m.box;R=m.rod;C=m.cyl
    base=5.763
    m.group('Cooler chassis '+str(index))
    feet(m,x,y,base,4.064,4.087,.698,'gun')
    B(x,y,base+.552,4.337,4.342,.191,'gun')
    B(x,y,base+.727,4.309,4.298,1.572,'262C30')
    B(x,y,base+2.284,4.424,4.427,.131,'galv')
    for a in [-1,1]:
        for i in range(23):
            Z=base+.791+.062*i
            B(x,y+a*2.178,Z,4.263,.049,.03,'steel')
            B(x+a*2.178,y,Z,.049,4.259,.03,'steel')
        for i in range(4):
            X=x-2.109+i*1.406
            B(X,y+a*2.191,base+.646,.076,.127,1.737,'silver')
            B(x+a*2.191,y-2.109+i*1.406,base+.646,.127,.076,1.737,'silver')
        B(x,y+a*2.214,base+1.484,4.409,.086,.087,'galv')
        m.beam((x+a*2.098,y-2.058,5.806),(x+a*1.487,y-2.058,6.395),.071,.082,'gun')
    for a in (-1,1):
        for j in (-1,1):
            m.beam((x+a*2.121,y+j*2.215,base+.744),(x+a*.715,y+j*2.215,base+2.271),.06,.066,'silver')
    for i in range(3):
        for j in range(3):
            X=x+(i-1)*1.418;Y=y+(j-1)*1.425;Z=base+2.416
            m.group('Fan shrouds')
            C(X,Y,Z,.662,.059,'13191C',36)
            # Steel supports join the guards to the chassis outside the swept blade tips.
            for q in range(6):
                a=q*pi/3
                C(X+.63*cos(a),Y+.63*sin(a),Z+.039,.024,.163,'gun',8)
            C(X,Y,Z+.039,.096,.022,'gun',16)
            m.ring(X,Y,Z+.126,.639,.045,'252B2E')
            for r in [.208,.364,.529]:m.ring(X,Y,Z+.183,r,.009,'34393B','Z',32)
            for q in range(6):
                a=q*pi/6
                R((X-.619*cos(a),Y-.619*sin(a),Z+.199),(X+.619*cos(a),Y+.619*sin(a),Z+.199),.011,'303436',6)
            m.group('Fan %d.%d.%d'%(index,i+1,j+1),(X,Y,Z+.109))
            C(X,Y,Z+.065,.142,.112,'gun')
            C(X,Y,Z+.164,.077,.016,'galv',12)
            offset=m.rand.random()
            for n in range(7):
                a=tau*n/7+offset
                m.rot(X+.339*cos(a),Y+.339*sin(a),Z+.109,.475,.164,.026,'383D40' if n%3 else '2C3033',(.229,0,a+.257))

def server(m,x,y,n,front):
    """Rows face each other across the ventilated supply tiles."""
    B=m.box
    m.group('Rack %02d • 10 servers'%n)
    B(x,y,.203,1.113,1.341,3.23,'191F22',.035)
    B(x,y,3.438,1.129,1.365,.071,'gun')
    for a in [-1,1]:
        B(x+a*.523,y+front*.68,.205,.054,.108,3.235,'gun')
        B(x+a*.533,y-front*.662,.206,.036,.056,3.2,'gun')
        B(x+a*.554,y,1.482,.035,.166,.393,'steel')
        B(x+a*.476,y,3.51,.071,.067,.018,'iron')
        for j in range(8):
            B(x+a*.564,y-.478+.134*j,3.083,.014,.076,.243,'black')
    for j in range(10):
        z=.292+j*.304
        B(x,y+front*.691,z,.984,.062,.288,'black')
        B(x,y-front*.68,z,.971,.028,.271,'iron')
        B(x-.286,y+front*.731,z+.213,.316,.023,.034,'teal')
        for q in range(7):
            B(x-.404+q*.095,y+front*.728,z+.034,.061,.018,.137,'gun')
        for q in range(3):
            B(x+.223+q*.087,y+front*.731,z+.106,.033,.026,.038,'teal' if m.rand.random()<.51 else 'steel')
        # Vertical indicator strips on the side of each enclosure.
        for a in [-1,1]:
            B(x+a*.563,y+.456*front,z,.023,.25,.266,'black')
            B(x+a*.577,y+.453*front,z+.119,.01,.128,.033,'teal' if j%4 else 'blue')
    for j in range(11):
        B(x,y-front*.404,3.512,.799,.021,.008,'iron')
    for j in range(2):
        B(x+(j-.5)*.492,y+front*.193,3.513,.444,.706,.011,'303739')

def task_light(x,y,z,energy,cool=True):
    # The fittings are modelled separately. Keep point sources inside their throw.
    data=bpy.data.lights.new('Shielded task light','POINT')
    data.energy=energy
    data.shadow_soft_size=.39
    data.color=(.86,.96,1.) if cool else (1.,.77,.47)
    lamp=bpy.data.objects.new('Task light',data)
    bpy.context.collection.objects.link(lamp)
    lamp.location=(x,y,z)

def hall(m):
    B=m.box;R=m.rod
    m.group('Server hall')
    for i in range(15):
        for j in range(10):
            x=-2.06+i*.6;y=-5.588+j*.6
            cold=i in (3,4,12,13)
            B(x,y,.11,.593,.591,.087,'steel' if cold else 'galv')
            if cold:
                for k in range(9):B(x-.244+k*.061,y,.196,.027,.47,.009,'iron')
    # Three banks, ten enclosures. Rows one and two share a cold aisle.
    # The second cold aisle runs along the east side of the third bank.
    n=0
    for x,front,count in [(-1.32,1,3),(1.567,-1,4),(4.367,1,3)]:
        for i in range(count):
            n+=1
            y=-.714-i*1.047
            server(m,0.,0.,n,front)
            # Rotate each cabinet with its indicators facing the supply tiles.
            m.m.vertices=[(x+v,y-u*.85,.201+(z-.201)*1.108) for u,v,z in m.m.vertices]
        m.group('Dual busways and data trunks')
        back=x-front*.681
        mid=-2.226
        B(back,mid,4.359,.255,5.462,.122,'gun')
        for a in (-1,1):
            B(back+a*.119,mid,4.384,.034,5.448,.057,'yellow' if a==1 else 'steel')
            R((back+.079*a,-4.936,4.521),(back+.079*a,.461,4.521),.032,'blue' if a==1 else 'black')
        for i in range(count):
            Y=-.714-i*1.047
            B(back,Y,4.243,.274,.353,.134,'steel')
            for a in [-1,1]:
                m.roundpipe([(back,Y+.098*a,4.245),(back,Y+.098*a,4.003),
                             (back+.222*front,Y+.098*a,4.003),(back+.222*front,Y+.098*a,3.841)],.044,'gun')
        for Y in (.467,-4.934):
            R((back,Y,4.444),(back,Y,5.433),.024,'galv')
    B(1.222,.41,4.322,10.186,.359,.272,'gun')
    for x in (-1.995,2.984):
        B(x,.484,.116,1.192,1.028,5.226,'iron')
        for i in range(29):B(x,-.047,.39+.131*i,1.079,.07,.045,'steel')
    # The ceiling beams and light rails lift out with the solid lid in cutaway view.
    m.group('Roof lid • enable for exterior')
    for y in (-.297,-2.529,-3.274,-5.506):
        B(2.126,y,5.421,9.191,.115,.147,'iron')
    for x in (.101,5.835):
        for y in (-1.413,-4.39):
            B(x,y,5.051,.149,2.329,.146,'gun')
            B(x,y,5.002,.126,2.211,.05,'cool')
            for a in [-1,1]:R((x,y+a*1.116,5.188),(x,y+a*1.116,5.483),.026,'gun')
            task_light(x,y,4.643,94)
    m.group('Aisle lighting')
    for x in (.101,5.835):
        B(x,.152,4.642,1.311,.416,.694,'iron')
        B(x,-.07,4.693,.977,.039,.135,'cool')
    B(2.116,-4.934,5.281,9.103,.09,.135,'gun')
    m.group('Airlock partition')
    # Paired internal doors opposite the outer shutter.
    wall(m,-3.751,-5.968,.127,.538,5.194,'gun',trim=False)
    wall(m,-1.51,-5.968,3.59,3.946,1.731,'gun',trim=False)
    for x in (-2.493,-.526):
        B(x,-5.965,.129,1.956,.137,3.459,'steel')
        B(x,-5.877,1.627,1.013,.037,.543,'glass')
    # Proper internal doorway to the commissioning room.
    open_wall(m,0,-5.968,.466,5.803,.127,5.321,'gun',[(i,1.326,2.035,2.812,3,3) for i in (2.081,4.491)])
    wall(m,6.691,-5.968,2.904,1.776,2.417,'gun',trim=False)
    wall(m,8.24,-5.968,.123,1.322,5.198,'gun',trim=False)
    B(6.69,-5.978,.126,1.766,.112,2.798,'steel')
    panel(m,7.882,-6.104,1.226,.358,.64)

def loading(m):
    B=m.box
    m.group('Airlock')
    # An actual opening in the front panels. Recess both doors inside a steel portal.
    wall(m,-.793,-9.327,4.175,6.808,1.181,'white',trim=False)
    wall(m,-3.934,-9.327,.114,.526,4.061,'white',trim=False)
    wall(m,2.234,-9.327,.114,.754,4.061,'white',trim=False)
    open_wall(m,0,-9.327,2.601,8.91,.114,5.356,'white',[(5.712,.914,5.848,2.605,4,2)])
    m.group('Concrete kick plinth')
    B(5.365,-9.33,.109,7.027,.231,.511,'concrete')
    B(5.365,-9.356,.616,7.027,.217,.033,'galv')
    for x in (2.383,3.847,5.311,6.775,8.239):
        B(x,-9.45,.133,.014,.012,.448,'rock')
    m.group('Airlock')
    for x in (-3.648,1.857):
        B(x,-8.687,.112,.211,1.59,4.123,'gun')
        B(x,-9.525,.112,.314,.403,3.805,'393C3F')
        for j in range(7):
            m.rot(x,-9.735,.241+.219*j,.268,.026,.159,'yellow' if j%2 else 'black',(0,.397,0))
        B(x,-9.079,.238,.243,.196,.965,'gun')
    B(-.898,-8.635,4.12,5.602,1.474,.112,'gun')
    B(-.898,-9.523,4.061,5.254,.422,.337,'393C3F')
    for a in [-1,1]:
        m.beam((-.898+a*2.74,-9.523,3.816),(-.898+a*2.461,-9.523,4.23),.312,.413,'393C3F')
    for x,w in [(-3.311,.507),(.561,.481),(1.693,.134)]:
        B(x,-7.956,.113,w,.212,4.046,'gun')
    B(-.947,-7.95,3.461,5.465,.214,.699,'gun')
    B(1.219,-7.955,2.651,1.142,.223,.818,'gun')
    m.group('Sectional shutter')
    B(-1.366,-7.884,.131,3.47,.04,3.355,'rubber')
    for j in range(21):
        z=.151+.156*j
        B(-1.366,-7.938,z,3.455,.093,.148,'96938E' if j%3 else '999893')
    for i in range(3):
        X=-2.449+i*1.083
        B(X,-8.004,1.754,.942,.063,.337,'black',.042)
        B(X,-8.046,1.789,.846,.035,.271,'glass',.032)
    m.group('Loading controls')
    for X in (-3.145,.408):
        B(X,-8.021,.114,.138,.209,3.464,'iron')
        for j in range(6):
            m.rot(X,-8.147,.286+.221*j,.13,.066,.158,'yellow' if j%2 else 'black',(0,.317,0))
    B(-1.362,-8.013,.111,3.488,.095,.082,'rubber')
    B(1.194,-7.962,.108,.976,.137,2.589,'steel')
    B(1.188,-8.055,1.287,.282,.051,.91,'black')
    B(1.188,-8.086,1.322,.227,.016,.841,'glass')
    B(.84,-8.066,1.031,.065,.116,.292,'silver')
    B(.611,-8.125,1.273,.139,.094,.251,'black')
    B(.611,-8.18,1.463,.09,.02,.031,'teal')
    for x,z,w in [(-2.31,3.693,.85),(-.439,3.693,.85),(1.217,2.954,.578)]:
        B(x,-8.666,z,w+.147,1.344,.214,'iron')
        B(x,-9.351,z+.029,w,.068,.129,'lamp')
        task_light(x,-8.386,z-.132,24,False)
    markings(m,-1.351,-9.021,3.467,1.571)
    for j in range(7):
        m.rot(-2.771+j*.477,-9.019,.112,.081,1.504,.01,'yellow',(0,0,-.339))
    B(-1.351,-8.147,.106,3.459,.103,.012,'iron')
    for j in range(32):B(-3.02+j*.108,-8.147,.12,.034,.101,.01,'galv')

def commissioning(m):
    B=m.box;C=m.cyl
    m.group('Commissioning room')
    bench(m,5.543,-7.458,.126,4.329,1.048,.919,'galv')
    for x in (4.219,5.543,6.867):
        B(x,-7.32,1.052,.493,.28,.051,'gun')
        C(x,-7.318,1.067,.042,.571,'steel')
        B(x,-7.384,1.31,1.197,.106,.758,'black',.036)
        B(x,-7.446,1.37,1.106,.023,.632,'navy')
        for i in range(3):
            for j in range(6):
                B(x-.49+.089*j,-7.464,1.414+.181*i,.067,.007,.127,'lightglass' if (i+j)%3 else 'glass')
            B(x+.271,-7.466,1.456+.182*i,.364,.012,.029,'lightglass')
        B(x+.163,-7.473,1.922,.167,.012,.031,'teal')
        B(x,-7.831,1.052,.627,.221,.041,'black')
        for k in range(3):B(x,-7.905+k*.072,1.097,.53,.048,.008,'gun')
        C(x+.421,-7.826,1.055,.064,.048,'iron')
        C(x,-8.502,.151,.051,.452,'steel')
        for j in range(5):
            a=tau*j/5
            m.rod((x,-8.502,.251),(x+.305*cos(a),-8.502+.305*sin(a),.187),.03,'steel')
            C(x+.305*cos(a),-8.502+.305*sin(a),.104,.056,.085,'black')
        B(x,-8.502,.589,.542,.477,.121,'gun',.062)
        B(x,-8.706,.685,.539,.09,.576,'iron',.04)
        for a in [-1,1]:
            C(x+.284*a,-8.586,.619,.022,.227,'gun')
            B(x+.284*a,-8.512,.836,.058,.291,.051,'iron')
        C(x,-7.846,3.797,.023,1.671,'gun')
        B(x,-7.846,3.706,1.06,.173,.094,'steel')
        B(x,-7.846,3.673,1.019,.147,.035,'cool')
        task_light(x,-7.846,3.547,139)
    # A single burn-in cabinet at the end of the desk.
    B(3.013,-7.551,.11,.548,.868,2.158,'iron')
    for i in range(8):
        B(3.013,-8.002,.26+.229*i,.49,.053,.207,'black')
        B(3.173,-8.035,.374+.229*i,.091,.019,.027,'teal')
    B(2.551,-7.692,.113,.155,3.226,5.187,'white')
    for x in (3.571,7.55):
        B(x,-7.437,.111,.353,.887,.873,'steel')
        for j in range(3):B(x,-7.89,.205+j*.262,.296,.027,.226,'galv')

def roof_detail(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Membrane flashings')
    # Continuous counterflashing, folded cover strips and fixings at every lap.
    def trim(x,y,L,side):
        def put(u,z,w,d,h,k):
            if side:B(x,y+u,z,d,w,h,k)
            else:B(x+u,y,z,w,d,h,k)
        put(0,5.783,L,.36,.065,'gun')
        n=ceil(L/2.12)
        for i in range(n):
            v=L*((i+.5)/n-.5)
            put(v,6.077,L/n-.012,.304,.039,m.rand.choice(('43464A','4D5055','45494E')))
            for a in [-1,1]:C(x+(.093*a if side else v-L/n*.4),y+(v-L/n*.4 if side else .093*a),6.116,.019,.009,'galv',8)
    for x,y,L in [(.17,8.794,17.692),(-6.356,-1.295,4.454),(2.349,-9.321,13.172)]:trim(x,y,L,False)
    for x,y,L in [(-8.563,3.726,10.032),(8.905,-.299,18.127),(-4.176,-5.183,8.277)]:trim(x,y,L,True)
    for x in [-3.398,7.759]:
        for y in (-1.666,-5.222):
            B(x,y,5.797,1.372,1.414,.026,'393D42')
            for a in [-1,1]:
                for b in [-1,1]:C(x+a*.621,y+b*.646,5.823,.034,.013,'galv',8)
            if y<-4:
                B(x,y,5.826,.733,.778,.109,'steel')
                vent(m,x,y,5.929,.266)
            else:
                B(x,y,5.821,1.094,1.104,.145,'gun')
                louvre(m,x,y,5.964,1.026,1.069,.691)
    for x in (-3.528,7.784):
        B(x,-8.459,5.8,.533,.524,.142,'steel')
        C(x,-8.459,5.94,.068,.213,'gun')
        C(x,-8.459,6.112,.059,.283,'silver',12,.009)
        m.roundpipe([(x,-8.46,6.028),(x+.262,-8.46,5.819),(x+.262,-9.241,5.818)],.017,'silver')
    # Caged access from the rear service strip, with a landing over the parapet.
    m.group('Rear roof access')
    for x in (-7.347,7.346):
        ladder(m,x,9.251,.11,6.173)
        for a in (-1,1):
            for z in (.419,2.236,4.173,5.907):B(x+a*.28,9.087,z,.052,.352,.065,'gun')
            R((x+a*.28,9.251,6.07),(x+a*.28,9.251,7.246),.033,'yellow')
            R((x+a*.28,9.251,7.242),(x+a*.28,8.118,7.242),.033,'yellow')
            R((x+a*.28,8.118,7.242),(x+a*.28,8.118,5.919),.033,'yellow')
        B(x,8.696,6.115,.647,1.044,.043,'gun')
        for j in range(12):B(x,8.235+.083*j,6.161,.628,.032,.018,'galv')
        for z in (2.545,3.651,4.77,5.844,6.988):
            m.tube([(x+.432*cos(j*pi/12),9.251+.522*sin(j*pi/12),z) for j in range(13)],.028,'yellow',8)
            for a in [-1,1]:B(x+a*.345,9.251,z-.017,.18,.044,.044,'yellow')
        for j in (1,3,6,9,11):C(x+.432*cos(j*pi/12),9.251+.522*sin(j*pi/12),2.545,.016,4.446,'yellow',8)
    m.group('Cooler service deck')
    for i in range(3):
        x=-5.418+i*5.369
        for a in [-1,1]:
            for b in [-1,1]:
                X=x+a*2.032;Y=5.371+b*2.043
                B(X,Y,6.226,.297,.294,.068,'rubber')
                B(X,Y,6.294,.29,.288,.054,'galv')
                for c in [-1,1]:C(X+.103*c,Y+.113,6.344,.023,.029,'gun',6)
    for x in [-2.733,2.636]:
        for i in range(44):B(x,3.162+.115*i,5.907,.779,.059,.017,'steel')
    # Header insulation bands, feet, independent plant penetrations and motor feeds.
    m.group('Roof penetrations')
    for x in (-6.894,6.762):
        B(x,1.846,5.8,.693,1.296,.146,'gun')
        for a in [-1,1]:
            y=1.846+a*.248
            C(x,y,5.937,.228,.065,'galv')
            C(x,y,5.996,.206,.063,'rubber')
    for j in range(3):
        x=-5.418+j*5.369
        for a in [-1,1]:
            X=x+.286*a
            R((X,3.178,7.073),(X,3.026,7.073),.225,'gun')
            R((X,2.964,7.073),(X,2.894,7.073),.175,'yellow' if a==1 else 'blue')
            R((X,2.819,7.073),(X,2.793,7.073),.178,'galv')
        B(x+1.676,3.062,6.591,.419,.157,.694,'iron')
        B(x+1.676,2.978,6.647,.347,.033,.581,'galv')
        B(x+1.676,2.954,7.022,.184,.025,.067,'gun')
        m.roundpipe([(x+1.676,3.04,6.637),(x+1.676,3.04,6.136),(x+1.676,3.592,6.136),(x+1.676,3.592,5.729)],.048,'black')
    m.group('Switchgear glands and labels')
    for i in range(3):
        x=-7.856+i*1.416
        for j in (-1,0,1):
            X=x+j*.228
            C(X,-5.341,2.737,.129,.063,'iron')
            C(X,-5.341,2.805,.096,.102,'steel')
        for a in (-1,1):
            B(x+a*.574,-7.047,1.988,.042,.058,.196,'steel')
            B(x+a*.534,-7.056,.292,.182,.031,.103,'iron')
        m.beam((x-.052,-7.061,1.711),(x+.058,-7.061,1.554),.037,.036,'gun')
        m.beam((x+.058,-7.061,1.554),(x-.048,-7.061,1.554),.037,.036,'gun')
        m.beam((x-.048,-7.061,1.554),(x+.038,-7.061,1.407),.037,.036,'gun')

def build(m):
    pad(m)
    for mat in set(m.parts['Paving and falls'].finishes):
        if mat.startswith('concrete'):
            for node in material(mat).node_tree.nodes:
                if node.type=='BUMP':node.inputs['Distance'].default_value=.008
                if node.type=='VALTORGB':
                    for e,factor in zip(node.color_ramp.elements,(.69,1.23)):
                        e.color=(*(c*factor for c in material(mat).diffuse_color[:3]),1)
    m.accent='white'
    # Powder coated cladding has much finer tooth than the aggregate foundation.
    for key in ('41454A','45494E','white','46494B','393C3F','96938E','999893','858F93','A8B0B1','959E9F','B4B6B2'):
        finish=material(key)
        for node in finish.node_tree.nodes:
            if node.type=='BUMP':node.inputs['Distance'].default_value=.0011
            if node.type=='VALTORGB':
                for e,scale in zip(node.color_ramp.elements,(.81,1.103)):
                    e.color=(*(c*scale for c in finish.diffuse_color[:3]),1)
        finish.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.48
    details(m,((2.152,-3.12,3.65),10.582),((5.876,-8.518,2.291),9.024))
    m.views.extend([('intake',(-.41,-1,.378),()),('plant',(.454,-1,.749),())])
    m.detail_views.update(intake=((-3.982,-6.032,2.185),12.492),plant=((-1.223,4.869,6.887),11.073))
    m.views[1]=('windows',(.37,-1,.167),())
    m.views[2]=('workshop',(.32,-1,2.4),())
    m.views.append(('rear',(-.327,1,.482),()))
    m.views.append(('exterior',(.32,-1,.616),()))
    roof_materials(False,True)
    B=m.box;R=m.rod;C=m.cyl
    m.group('Building shell')
    # Ring built around the cutaway, allowing a full exterior with a single toggle.
    wall(m,.17,8.703,.108,17.568,5.313,'white',trim=False)
    B(.17,8.711,.104,17.605,.228,.512,'concrete')
    for x in (-4.437,4.437):
        B(x,8.857,1.905,2.419,.204,1.663,'gun')
        for i in range(14):m.rot(x,8.983,2.023+.108*i,2.249,.162,.05,'galv',(.419,0,0))
        B(x,8.919,3.569,2.506,.385,.081,'steel')
    for x,y,d in [(-8.563,3.726,10.032),(8.905,-.299,18.127),(-4.176,-5.183,8.277)]:
        if x>0:
            open_wall(m,1,x,y-d/2,y+d/2,.114,5.438,'white',[(-7.655,.914,2.688,2.605,2,2),(.528,3.37,3.883,.893,6,1)])
        else:wall(m,x,y,.114,d,5.324,'white',True)
        B(x,y,.109,.226,d,.507,'concrete')
        B(x,y,5.311,.264,d+.107,.722,'slate')
        B(x,y,6.029,.279,d+.089,.05,'gun')
    for x,y,w in [(.17,8.794,17.692),(-6.356,-1.295,4.454),(2.349,-9.321,13.172)]:
        B(x,y,5.333,w,.26,.674,'slate')
        for i in range(ceil(w/2.12)):
            dx=w/ceil(w/2.12)
            X=x-w/2+(i+.5)*dx
            B(X,y-.141,5.151,dx-.014,.063,.891,m.rand.choice(('41454A','45494E','46494B')))
            for side in (-1,1):
                for z in (5.231,5.936):
                    R((X+side*(dx/2-.069),y-.165,z),(X+side*(dx/2-.069),y-.189,z),.023,'steel',8)
        B(x,y,6.016,w,.297,.062,'gun')
    wall(m,-6.336,-1.227,.116,4.527,5.318,'white')
    B(.163,4.4,5.352,17.483,8.692,.414,'slate')
    B(-6.41,-.61,5.352,4.376,1.409,.414,'slate')
    B(2.318,-8.398,5.352,13.114,1.716,.414,'slate')
    for x,w in [(-3.247,1.929),(7.735,2.24)]:
        B(x,-3.772,5.351,w,7.682,.419,'slate')
        a=1 if x<0 else -1
        B(x+w*.47*a,-3.739,5.723,.142,7.749,.19,'gun')
    for y in [.028]:B(2.156,y,5.725,8.993,.126,.181,'gun')
    for x,y in [(-8.56,-1.293),(-4.174,-1.293),(-4.174,-9.32),(8.893,-9.32),(-8.56,8.756),(8.891,8.756)]:
        B(x,y,5.144,.333,.356,.957,'46494B')
        B(x,y,6.103,.35,.369,.031,'gun')
    m.group('Bonded membrane')
    for x,y,w,d in [(.17,4.365,17.12,8.48),(-6.323,-.562,4.132,1.321),(2.329,-8.382,12.879,1.571),(-3.195,-3.736,1.698,7.627),(7.693,-3.736,2.101,7.62)]:
        flat_seams(m,x,y,5.77,w,d)
    m.group('Roof lid • enable for exterior')
    B(2.134,-2.964,5.357,8.918,6.001,.407,'slate')
    flat_seams(m,2.134,-2.964,5.77,8.917,5.991)
    m.group('Airlock roof')
    # Continue the fixed membrane over the partition between the two rooms.
    B(2.136,-6.738,5.344,8.872,1.567,.421,'slate')
    flat_seams(m,2.136,-6.738,5.77,8.868,1.562)
    B(2.157,-5.972,5.74,8.938,.136,.175,'gun')
    # Single clear cutaway for reviewing the racks. The alternate view seals this
    # entire panel with the same sheet laps as the fixed roof.
    m.group('Viewing glass')
    B(2.134,-2.963,5.861,8.859,5.879,.014,'clear:1')
    # A section plane only. Keep actual façade glass reflective.
    for node in material('clear:1').node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.001
    hall(m)
    loading(m)
    commissioning(m)
    roof_detail(m)
    m.group('Electrical yard')
    markings(m,-6.476,-5.01,4.31,7.608)
    for i in range(3):
        x=-7.856+i*1.416
        B(x,-5.784,.108,1.351,2.242,2.529,'858F93',.056)
        B(x,-5.794,2.625,1.375,2.266,.117,'A8B0B1')
        B(x,-6.936,.372,1.264,.093,2.046,'959E9F')
        B(x,-6.989,2.022,.68,.033,.039,'teal')
        B(x+.362,-7.017,1.156,.041,.043,.319,'gun')
        m.rot(x,-7.016,1.558,.242,.032,.242,'yellow',(0,pi/4,0))
        for j in range(7):B(x,-7.009,.441+.062*j,.917,.032,.021,'gun')
        for j in range(3):
            X=x+.228*(j-1)
            m.roundpipe([(X,-1.223,3.552),(X,-5.341,3.552),(X,-5.341,2.696)],.077,'gun')
            B(X,-1.38,3.509,.207,.149,.245,'steel')
    for a in [-1,1]:
        X=-6.529+a*1.975
        B(X,-3.755,.128,.166,.197,3.468,'gun')
        B(X,-3.752,.119,.287,.316,.319,'concrete')
    B(-6.527,-3.77,3.427,4.143,.289,.144,'gun')
    m.group('Cooling decks')
    for i in range(3):
        x=-5.418+i*5.369
        cooler(m,x,5.371,i+1)
        m.group('Chilled return')
        for a in [-1,1]:
            X=x+.286*a
            # Bring the far branch over the near header, then turn down.
            y0=1.846+a*.248
            m.roundpipe([(X,3.474,7.073),(X,y0,7.073),(X,y0,6.254)],.148,'silver')
            flange(m,X,y0,6.686,.146,'Z')
    for a in [-1,1]:
        y=1.846+a*.248
        m.roundpipe([(-6.894,y,5.648),(-6.894,y,6.254),(6.762,y,6.254),(6.762,y,5.676)],.158,'silver')
        for x in [-4.181,-1.458,1.876,4.351]:
            flange(m,x,y,6.254,.151,'X')
            B(x,y,5.741,.198,.329,.319,'gun')
        X=.006+a*7.935
        rail(m,(X,2.786,5.824),(X,8.281,5.824))
    m.group('Access and drains')
    for y in [-9.156,7.928]:
        B(9.078,y,5.541,.213,.341,.331,'galv')
        for j in range(5):
            Z=.646+j*1.15
            C(9.143,y,Z,.092,.044,'gun',16)
            B(9.05,y,Z,.132,.065,.04,'iron')
        m.roundpipe([(8.81,y,5.803),(9.143,y,5.803),(9.143,y,.477),(9.483,y,.226)],.072,'steel')
    for y in [-5.13,-.739,4.653]:
        for a in [-1,1]:B(9.088,y+a*.808,.133,.176,.064,2.696,'gun')
        B(9.082,y,2.785,.176,1.731,.094,'gun')
        B(9.045,y,.118,.193,1.694,2.693,'steel')
        B(9.156,y,2.942,.101,.772,.098,'lamp')
        for j in range(15):B(9.164,y,.221+j*.083,.031,1.384,.033,'gun')
        B(9.778,y,.11,.073,4.611,.013,'yellow')
    m.group('Fan deck and railings')
    B(-.064,5.468,5.765,15.798,5.738,.139,'gun')
    for i in range(3):
        x=-5.418+i*5.369
        for a in [-1,1]:
            for b in [-1,1]:
                X=x+a*2.032;Y=5.371+b*2.043
                B(X,Y,5.891,.374,.372,.389,'galv')
                B(X,Y,5.892,.487,.473,.076,'silver')
        for lo,hi in [(x-2.634,x-.603),(x+.617,x+2.624)]:
            rail(m,(lo,2.716,5.887),(hi,2.716,5.887),.964)
    rail(m,(-6.979,8.31,5.885),(6.977,8.31,5.885),.963)
    for x in [-6.409,-2.642,2.531,6.124]:
        B(x,1.85,5.769,.161,1.062,.334,'galv')
        for y in [1.596,2.092]:flange(m,x,y,6.253,.15,'X')
    # Gutter drop at the other low point above the west electrical yard.
    m.group('West downpipe')
    m.roundpipe([(-8.372,-1.132,5.806),(-8.86,-1.132,5.806),(-8.86,-1.132,.513),(-9.221,-1.132,.219)],.084,'steel')
    B(-8.702,-1.132,5.54,.355,.34,.33,'galv')
    for z in (.645,1.81,2.97,4.12,5.27):
        B(-8.721,-1.132,z,.203,.077,.045,'gun')
        C(-8.86,-1.132,z,.097,.049,'steel')
    B(-9.264,-1.132,.115,.652,.585,.026,'gun')
    for j in range(7):B(-9.494+j*.077,-1.132,.145,.036,.53,.02,'steel')
    m.group('Cable transits')
    for i in range(3):
        X=-7.856+i*1.416
        B(X,-1.404,3.343,1.118,.203,.521,'gun')
        for j in [-1,0,1]:
            R((X+.221*j,-1.456,3.551),(X+.221*j,-1.561,3.551),.108,'steel')
        B(X,-2.717,3.448,.948,.132,.207,'steel')
    m.group('Perimeter drains and conduit')
    for y in [-9.135,-3.659,1.692,7.907]:
        B(9.476,y,.103,.482,1.181,.014,'iron')
        for j in range(13):B(9.476,y-.541+j*.09,.119,.449,.039,.017,'steel')
    for x in (-8.532,-7.162,-5.814,-4.422):
        R((x,-3.766,.114),(x,-3.766,3.612),.053,'gun')
        m.beam((x,-3.766,2.336),(x,-2.858,3.471),.052,.059,'steel')
        B(x,-2.524,3.429,.132,2.492,.119,'gun')
    for i in range(4):
        y=-9.121+i*5.729
        B(9.019,y,.151,.041,.056,5.186,'galv')
    for part in [m.parts['Building shell'],m.parts['Roof lid • enable for exterior']]:
        part.finishes[:]=['46494B' if q in ('slate','blue') else q for q in part.finishes]
