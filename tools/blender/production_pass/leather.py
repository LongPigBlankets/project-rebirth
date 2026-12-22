from industry import *
from leather_envelope import glazing,side_wall,slate_roof,felt_roof,roof_materials

def hide(m,x,y,k):
    B=m.box;R=m.rod
    for a in [-1,1]:
        B(x+.859*a,y,.109,.104,.116,2.621,'oak')
        B(x+.859*a,y,.106,.144,.742,.105,'old')
    for h in [.253,2.624]:
        B(x,y,h,1.817,.119,.094,'wood')
        for a in (-1,1):
            R((x+.86*a,y-.08,h+.044),(x+.86*a,y,h+.044),.034,'iron',8)
    # Shoulder, haunch and the four stretched legs. Lace each edge to its
    # nearest rail, leaving a shallow sag between the ties.
    m.group('Laced hides')
    cream=k=='D7B38B'
    contour=[(.04,.723),(.132,.688),(.224,.581),(.335,.523),(.432,.433),
        (.575,.488),(.66,.53),(.79,.554),(.92,.511),(1.11,.604),(1.31,.581),
        (1.523,.446),(1.634,.424),(1.729,.453),(1.825,.539),(1.935,.612),(2.043,.674),(2.18,.728)]
    sides=[]
    for a in (-1,1):
        side=[]
        for i,(z,r) in enumerate(contour):
            u=x+a*r*(.992 if cream else .939)+m.rand.uniform(-.047,.047)+(.058 if cream else -.036)*sin(z*4.1)
            h=.365+z+m.rand.uniform(-.031,.031)+a*.052*cos(4*z)
            v=y+m.rand.uniform(-.026,.026)
            side.append((u,v,h))
        sides.append(side)
    for i in range(len(contour)-1):
        def row(n,q):
            l,r=map(lambda s:Vector(s[n]),sides)
            p=l.lerp(r,q)
            across=abs(2*q-1)
            # Concave cut between the forelegs and an irregular neck tab.
            span=.31 if cream else .37
            p.z+=(span*(1-across**3)-.194*max(0,1-2.9*across))*max(0,1-n/6)
            p.z-=(.337*(1-across**3)-.313*max(0,1-2.7*across))*max(0,1-(17-n)/6)
            p.y-=sin(pi*q)*(.06+.027*cos(n*.67)+.015*cos(q*21+n*.19))
            return p
        for j in range(12):
            def section(n):
                p=row(n,j/12);q=row(n,(j+1)/12);d=Vector((0,.029,0))
                return [p,q,q+d,p+d]
            m.m.solid([section(i),section(i+1)],k)
    for a,side in zip((-1,1),sides):
        for i in [0,2,4,6,8,9,11,13,15,17]:
            u,v,h=side[i]
            end=(x+a*.859,y-.07,h+.119*sin(i*1.52+a)) if 2<=i<=15 else (u,y-.07,.286 if i<=3 else 2.679)
            R((u,v-.015,h),end,.009,'cloth',7)
            R((end[0],y+.044,end[2]),(u,v+.035,h),.012,'cloth',7)
            R((u,v-.025,h),(u,v+.035,h),.022,'old',8)
            m.ring(u,v-.024,h,.024,.006,'cloth','Y',10)
        for i in [0,17]:
            pt=row(i,.5+.175*a)
            R(pt,(pt.x+a*.106,y,.274 if i==0 else 2.671),.011,'cloth',6)
        m.tube(side,.013,'B2855A' if cream else '7E4931',6)

def beamhouse(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Gable framing and ironwork')
    B(0,-3.789,4,.205,.138,2.161,'wood')
    B(0,-3.805,4.544,.92,.151,1.036,'oak')
    B(0,-3.887,4.62,.76,.02,.872,'earth')
    for i in range(9):m.rot(0,-3.932,4.675+i*.093,.731,.119,.043,'wood',(-.5,0,0))
    for a in [-1,1]:
        m.beam((0,-4.03,6.35),(5.772*a,-4.03,4.031),.126,.141,'pine')
        B(5.396*a,-3.65,.109,.507,.497,.7,'mortar')
        for j in range(4):B(5.396*a,-3.65,.109+j*.169,.521,.522,.158,m.vary('stone'),.025)
        for j in range(11):
            u=.504*j+.211
            B(u*a,-3.785,4.035,.031,.06,2.122-.396*u,'pine')
    B(0,-3.814,3.842,10.922,.169,.181,'pine')
    for x in [-5.39,-.761,5.39]:
        for z in [.76,3.561]:
            B(x,-3.65,z,.294,.32,.141,'gun')
            for dx in [-.085,.085]:R((x+dx,-3.834,z+.062),(x+dx,-3.792,z+.062),.023,'steel',7)
    # Flashed roof vent and cap.
    B(-3.718,.601,5.802,.57,.521,.632,'stone')
    B(-3.718,.601,6.434,.669,.642,.091,'old')
    for x in [-3.94,-3.5]:
        for y in [.416,.786]:B(x,y,6.521,.041,.041,.245,'gun')
    B(-3.718,.601,6.766,.792,.709,.195,'gun',0,.18)
    m.group('Steeping vats')
    for y in [-1.895,.916]:
        C(.928,y,.129,1.233,1.116,'old',48)
        C(.928,y,1.239,1.219,.03,'62452D',48)
        for j in range(42):
            a=j*tau/42
            m.rot(.928+cos(a)*1.253,y+sin(a)*1.253,.775,.095,.184,1.296+m.rand.uniform(-.014,.014),m.vary('wood'),(0,0,a))
        for z in [.266,.599,1.206,1.365]:
            m.ring(.928,y,z,1.304,.042,'gun',n=48)
            for j in range(22):
                a=j*tau/22
                R((.928+cos(a)*1.31,y+sin(a)*1.31,z),(.928+cos(a)*1.357,y+sin(a)*1.357,z),.019,'galv',7)
        for j in range(38):
            a=j*2.399;r=m.rand.uniform(.94,1.167)
            m.oval(.928+r*cos(a),y+r*sin(a),1.27,.061,.034,.012,'C6A579',7)
    for j in range(2):
        B(2.531+j*.274,-1.737,.11,.302,1.023,.559-.276*j,'oak')
        B(2.531+j*.274,-1.737,.67-.276*j,.323,1.069,.055,'pine')
    m.group('Hand stitching')
    for x in (3.006,4.512):
        for y in [-2.978,-1.349]:
            B(x,y,.113,.097,.097,.938,'oak')
    for i in range(5):
        B(3.167+.356*i,-2.436,1.138,.334,.506,.029,m.vary('leather'),.046)
        for j in range(7):
            B(3.037+i*.356+j*.042,-2.654,1.17,.024,.013,.006,'cloth')
    for i in range(3):
        x=3.18+.177*i
        C(x,-2.811,1.134,.068,.215,'linen' if i!=1 else 'leather')
        for h in (1.13,1.349):C(x,-2.811,h,.084,.018,'pine')
    for x in [3.91,4.21,4.54]:
        R((x,-2.869,1.163),(x+.076,-2.711,1.163),.045,'oak')
        R((x+.076,-2.711,1.163),(x+.152,-2.54,1.163),.016,'silver')
    for a in (-1,1):
        for b in (-1,1):
            m.beam((4.081+a*.263,-3.525+b*.221,.118),(4.081+a*.182,-3.525+b*.156,.716),.067,.072,'old')
    C(4.081,-3.525,.713,.338,.095,'wood')
    for j in range(3):
        bench(m,3.91,1.302,.11+.946*j,2.4,1.31,.944,'oak')
        for i in range(5):
            cloth_roll(m,3.025+.441*i,1.246,1.261+.946*j,.197,1.17,m.rand.choice(['leather','B16A42','7B4229','D29861']))
    for x in (0,1.272):
        for i in range(6):B(x-.468+i*.186,-4.133,.927,.172,.85,.032,m.vary('wood'))
        for a in (-1,1):
            B(x+.478*a,-4.133,.109,.064,.949,.862,'gun')
            for z in [.17,.881]:R((x+.478*a,-4.635,z),(x+.478*a,-4.582,z),.023,'steel',7)

def machine(m,x,y):
    B=m.box
    B(x,y,1.078,.93,.378,.052,'gun')
    B(x+.328,y,1.119,.226,.312,.455,'green',.051)
    B(x,y,1.521,.897,.251,.148,'green',.049)
    B(x-.338,y,1.362,.184,.212,.205,'green')
    m.cyl(x-.336,y,1.136,.016,.251,'silver')
    wheel(m,x+.484,y,1.498,.162,'iron','X')
    m.cyl(x+.258,y,1.657,.058,.177,'paper')

def sewing_room(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Dry room glazing')
    # Separate wet bay, glazed south entry and east sewing room windows.
    B(1.701,-.677,.115,.079,5.995,3.643,'clear')
    for y in [-3.652,-1.637,.334,2.239]:B(1.701,y,.115,.116,.088,3.662,'gun')
    for z in [.104,.929,2.6,3.716]:B(1.701,-.672,z,.099,6.07,.081,'steel')
    wall(m,4.037,-3.69,.108,2.683,.742,'brick')
    glazing(m,0,4.009,.931,2.582,2.695,3,2)
    m.group('Sewing room entry')
    B(2.189,-3.645,1.104,.914,.012,2.552,'clear')
    B(2.189,-3.668,.117,.942,.119,.947,'steel')
    for x in [1.73,2.651]:B(x,-3.671,.11,.086,.118,3.658,'gun')
    for z in [1.034,2.511,3.655]:B(2.189,-3.673,z,.936,.137,.096,'gun')
    B(2.56,-3.76,1.083,.059,.082,.243,'silver')
    B(2.488,-3.811,1.218,.176,.06,.042,'gun')
    for z in [.256,.901,2.235]:C(1.72,-3.77,z,.035,.146,'silver')
    m.group('Sewing machines and leather cutting')
    bench(m,4.043,-2.614,.113,2.527,1.409)
    for x in [3.444,4.661]:
        machine(m,x,-2.671)
        B(x-.218,-2.955,1.137,.502,.51,.021,'leather',.054)
        for j in range(10):B(x-.423+j*.044,-3.146,1.159,.025,.012,.006,'paper')
        C(x+.279,-2.316,1.072,.018,.933,'gun')
        R((x+.279,-2.316,1.996),(x-.338,-2.671,1.997),.018,'gun')
        R((x-.338,-2.671,1.997),(x-.338,-2.671,1.599),.007,'paper')
        for j in range(2):
            C(x+.168+j*.148,-3.076,1.074,.062,.227,'linen' if j else 'leather')
            C(x+.168+j*.148,-3.076,1.288,.067,.027,'wood')
        C(x,-1.417,.109,.289,.066,'gun')
        C(x,-1.417,.174,.074,.557,'steel')
        C(x,-1.417,.721,.289,.099,'leather')
        m.lamp(x,-2.693,2.444,233,'lamp')
        R((x,-2.693,2.686),(x,-2.693,3.945),.015,'black')
    for j in range(3):
        bench(m,3.674,1.446,.11+j*.832,3.171,1.461,.829,'gun')
        for i in range(6):cloth_roll(m,2.364+i*.521,1.437,1.189+j*.832,.227,1.383,m.rand.choice(['leather','964326','B86B39','793D23','B37952']))
    m.group('Process controls')
    B(1.397,-2.07,.112,.13,.152,1.236,'gun')
    panel(m,1.397,-2.051,1.227,.436,.666)
    m.roundpipe([(1.374,-1.921,1.451),(1.362,-1.678,1.453),(1.362,-1.678,.405),(.674,-1.678,.405)],.032,'black')
    m.roundpipe([(1.561,-3.408,3.726),(1.561,-1.291,3.726),(1.561,-1.291,1.57),(1.365,-1.921,1.57)],.038,'iron')

def modern_roof(m):
    B=m.box;R=m.rod
    m.group('Sealed roof and flashing')
    slope=atan2(.21,6.62)
    m.rot(0,-.671,4.101,11.661,6.632,.139,'gun',(slope,0,0))
    felt_roof(m)
    for a in [-1,1]:
        m.rot(a*5.726,-.677,4.234,.168,6.731,.306,'gun',(slope,0,0))
        m.rot(a*5.726,-.677,4.386,.226,6.745,.051,'galv',(slope,0,0))
    B(0,-4.024,3.912,11.636,.117,.297,'steel')
    B(0,2.629,4.198,11.609,.144,.233,'galv')
    drain(m,0,-4.096,3.92,11.635)
    for a in [-1,1]:
        for j in range(32):
            B(a*5.406,-3.643+j*.189,3.877,.234,.198,.16+.00647*j,'gun')
    louvre(m,3.527,-1.27,4.286,1.14,1.198,.566)
    vent(m,-2.333,-.714,4.309,.361)
    m.roundpipe([(3.527,-.663,4.416),(3.527,1.784,4.416),(4.212,1.784,4.416),(4.212,2.703,4.416),(4.212,2.703,2.413)],.036,'gun')
    for y in [.091,.96,1.68]:B(3.527,y,4.222,.216,.086,.234,'galv')

def drum_details(m):
    B=m.box;R=m.rod
    m.group('Tanning drum')
    for x in [-4.367,-4.11,-3.68,-1.729,-1.21,-1.0]:
        m.ring(x,-1.201,1.883,1.621,.014,'galv','X',48)
        for j in range(16):
            a=tau*j/16
            R((x,-1.201+1.599*cos(a),1.883+1.599*sin(a)),(x,-1.201+1.658*cos(a),1.883+1.658*sin(a)),.031,'silver',6)
    for j in range(7):
        B(-3.231+.166*j,-2.986,1.754,.158,.041,.541,m.vary('wood'))
    for x in [-3.196,-2.219]:
        B(x,-3.025,1.683,.08,.07,.713,'gun')
        for z in [1.718,2.335]:
            R((x-.106,-3.022,z),(x+.105,-3.022,z),.055,'steel')
        B(x,-3.071,1.893,.061,.042,.31,'iron')
    m.roundpipe([(-2.91,-3.002,1.975),(-2.91,-3.115,1.975),(-2.523,-3.115,1.975),(-2.523,-3.002,1.975)],.033,'iron')
    for a in [-1,1]:
        m.ring(-.924,-1.201,1.883,1.396 if a>0 else 1.56,.044,'gun','X',48)
    m.group('Water collection')
    for j in range(6):
        x=-4.336+j*.645
        B(x,-4.228,.167,.077,.099,.671,'gun')
        for z in [.223,.708]:R((x,-4.251,z),(x,-4.307,z),.028,'silver',7)
        if j<5:
            B(x+.323,-3.677,.853,.574,1,.036,'gun')
            for n in range(7):
                B(x+.323,-4.123+.132*n,.889,.568,.096,.019,m.vary('steel'))
    B(-2.708,-4.261,.818,3.718,.073,.075,'galv')
    B(-2.708,-4.261,.152,3.718,.073,.055,'gun')
    for j in range(2):
        B(-2.655,-4.516-.168*j,.106,4.896,.162,.018,'gun')
        for i in range(71):B(-5.032+i*.068,-4.516-.168*j,.126,.024,.155,.013,'steel')
    for y in [-3.004,-1.624]:
        rail(m,(1.483,y,.111),(1.483,y+.971,.111))
    m.group('Tanning rack')
    for y in [-3.542,.045]:
        B(-5.28,y,.107,.072,.074,3.358,'gun')
        B(-4.648,y,.105,.072,.074,3.358,'gun')
    for z in [.342,.831,3.323]:B(-4.962,-1.763,z,.739,3.751,.088,'wood')
    R((-4.954,-3.476,3.135),(-4.954,.002,3.135),.041,'gun')
    for y in [-3.444,-1.624,-.038]:
        R((-4.954,y,3.135),(-4.954,y,3.363),.046,'gun')
    for j in range(9):
        y=-3.411+.387*j
        m.ring(-4.954,y,3.135,.084,.016,'steel','X')
        shade=['AC6941','6C3821','B37E55','875236'][j%4]
        bottom=1.185+.132*sin(j*7)
        folds=[]
        for i in range(11):
            z=bottom+(3.07-bottom)*i/10
            x=-4.942+.042*sin(j*5+i*.433)
            q=.291-.093*sin(i*pi*.21)**2
            folds.append([(x+u,y+.126*u+.021*sin(i*.73),z) for u in (-q,q)]+[(x+u,y+.126*u+.021*sin(i*.73)+.043,z) for u in (q,-q)])
        m.m.solid(folds,shade)
        B(-4.938,y,3.035,.361,.081,.048,'gun')
        cloth_roll(m,-4.94,y,.593,.146,.573,shade,'X')

def build(m):
    m.views=[("bench",(.089,-1,.164),()),("windows",(1,-.42,.17),()),("roof",(.53,-.79,1.37),())]
    roof_materials(m.g==1)
    pad(m)
    B=m.box;C=m.cyl;R=m.rod;old=m.g==1
    m.group('Beam house')
    wall(m,0,2.337,.11,10.89,3.877,'stone' if old else 'brick')
    for a in [-1,1]:
        X=a*5.395
        side_wall(m,a)
        B(X,-3.66,.108,.237,.239,3.928,'oak' if old else 'gun')
        B(X,-3.66,.107,.424,.439,.672,'stone')
        B(X,-.58,3.874,.243,6.64,.198,'old' if old else 'gun')
    k='oak' if old else 'gun'
    B(0,-3.66,3.782,10.928,.239,.254,k)
    if old:
        slate_roof(m)
        m.group('Gable trusses')
        for a in (-1,1):
            for y in [-3.721,-.443]:
                m.beam((5.58*a,y,3.97),(0,y,6.244),.199,.184,'wood')
                B(0,y,3.843,10.84,.183,.186,'oak')
                B(0,y,4,.155,.15,2.137,'wood')
                m.beam((0,y,4.001),(a*2.616,y,5.038),.128,.161,'pine')
            for j in range(27):
                u=(j+.5)*.199
                B(a*u,-3.684,4.006,.196,.151,2.212-.404*u,m.vary('wood'))
            R((a*5.699,-3.914,3.964),(a*5.699,-3.425,3.964),.091,'gun')
            m.roundpipe([(a*5.699,2.66,3.966),(a*5.699,2.66,.426),(a*5.699,3.016,.248)],.071,'gun')

        for x in [-5.395,-.761,5.395]:
            B(x,-3.647,.106,.251,.257,3.811,'wood')
            for a in [-1,1]:
                if abs(x+a)<5.38:m.beam((x,-3.675,2.806),(x+a,-3.675,3.818),.156,.17,'wood')
        m.group("Drying frames")
        for i,x in enumerate([-4.183,-2.211]):hide(m,x,-3.346,'B37852' if not i else 'D7B38B')
        beamhouse(m)
        for x in [0,1.272]:crate(m,x,-4.133,.109,1.145,.902,.816)
        bench(m,3.865,-2.128,.113,2.348,1.769)
        B(3.78,-2.12,1.074,1.853,1.286,.048,'leather')
        for i in range(4):cloth_roll(m,3.086+i*.514,-1.65,1.303,.191,.657,'leather')
        m.group('Vat paddle',(.914,-1.88,1.446))
        m.beam((.74,-1.907,1.23),(.23,-2.36,2.416),.073,.107,'pine')
    else:
        modern_roof(m)
        sewing_room(m)
        m.group('Drum cradles')
        for x in [-4.808,-.551]:
            B(x,-1.201,.104,.444,1.213,1.731,'concrete',.08,.756)
            R((x-.244,-1.2,1.86),(x+.244,-1.2,1.86),.322,'gun')
        # Parallel axes. The motor shaft runs straight into the pinion on the
        # outside of the bearing, leaving the rim visible from the service bay.
        motor(m,.813,-2.247,.153,.99)
        R((-.891,-1.201,1.883),(.113,-1.201,1.883),.156,'gun',24)
        R((-.182,-2.247,.628),(.317,-2.247,.628),.095,'iron',18)
        m.group('Drive pinion',(-.103,-2.247,.628))
        R((-.187,-2.247,.628),(-.015,-2.247,.628),.399,'iron',32)
        for j in range(14):
            a=tau*j/14
            m.rot(-.103,-2.247+.413*sin(a),.628+.413*cos(a),.157,.092,.112,'steel',(-a,0,0))
        m.group('Safety rail')
        rail(m,(-.759,-3.052,.111),(1.508,-3.052,.111))
        rail(m,(-.759,-3.052,.111),(-.759,-1.952,.111))
        m.group('Tanning drum',(-2.668,-1.201,1.883))
        R((-4.413,-1.201,1.883),(-.926,-1.201,1.883),1.523,'old',48)
        for i in range(40):
            a=i*tau/40
            m.rot(-2.67,-1.201+1.543*sin(a),1.883+1.543*cos(a),3.521,.235,.078,m.vary('wood'),(-a,0,0))
        for x in [-4.37,-4.11,-3.68,-1.73,-1.212,-1]:
            R((x-.041,-1.201,1.883),(x+.041,-1.201,1.883),1.622,'gun',48)
        wheel(m,-.103,-1.201,1.883,1.087,'steel','X')
        m.ring(-.098,-1.201,1.883,.954,.041,'gun','X',48)
        for i in range(8):
            a=tau*i/8
            R((-.103,-1.201,1.883),(-.103,-1.201+1.066*sin(a),1.883+1.066*cos(a)),.071,'gun',10)
        B(-2.726,-2.821,1.623,1.39,.165,.842,'gun',.081)
        B(-2.726,-2.92,1.696,1.238,.111,.679,'wood',.076)
        for a in [-1,1]:
            for b in [-1,1]:R((-2.72+a*.583,-3.046,2.046+b*.262),(-2.72+a*.583,-2.951,2.046+b*.262),.048,'silver',7)
        for i in range(38):
            a=i*tau/38
            m.rot(-.103,-1.201+1.189*sin(a),1.883+1.189*cos(a),.137,.097,.142,'galv',(-a,0,0))
        m.group('Drip trough')
        B(-2.706,-3.69,.106,3.735,1.07,.68,'steel',.127)
        B(-2.706,-3.69,.786,3.562,.911,.014,'earth')
        for j in range(13):B(-4.461+.29*j,-3.69,.805,.049,1.04,.048,'silver')
        drum_details(m)
    m.group('Return basin')
    Z=4.99 if old else 4.18
    feet(m,-.338,3.645,.116,7.157,2.146,Z-.117,'gun')
    for x in [-3.913,3.233]:
        m.beam((x,2.56,.21),(x,4.711,Z),.147,.146,'steel')
    B(-.338,3.64,Z,7.469,2.361,.714,'concrete')
    for a in [-1,1]:
        B(-.338,3.64+1.107*a,Z+.684,7.484,.138,.198,'stone')
        B(-.338+3.668*a,3.64,Z+.684,.138,2.264,.198,'stone')
    m.roundpipe([(3.269,3.64,Z+.447),(4.621,3.64,Z+.447),(4.621,3.64,.471)],.146)
    flange(m,4.621,3.64,2.706,.146,'Z')
    for x in [4.638,5.478]:
        B(x,3.647,.11,.286,.442,.221,'concrete',.041)
        m.ring(x,3.647,.468,.15,.023,'gun','X')
    B(4.067,3.64,Z+.209,1.23,.156,.115,'gun')
    m.beam((3.385,3.64,Z-.344),(4.584,3.64,Z+.234),.098,.097,'steel')
    for z in [1.033,2.521,Z+.429]:
        R((3.266,3.64,z),(4.645,3.64,z),.052,'gun')
        m.ring(4.621,3.64,z,.149,.031,'iron')
    B(3.293,3.644,.119,.133,.151,Z+.413,'gun')
    B(-.338,3.64,Z+.714,7.167,2.087,.027,'264442')
    for x in [-2.941,1.839]:
        m.roundpipe([(x,2.231,3.249),(x,2.231,Z+1.173),(x,3.61,Z+1.173),(x,3.61,Z+.973)],.1)
        C(x,3.61,Z+.741,.082,.241,'7CA99B',18,.066)
        for r in [.173,.303,.53,.752]:m.ring(x,3.61,Z+.745,r,.012,'76968A')
    m.roundpipe([(4.621,3.65,.468),(5.695,3.65,.468)],.14,'steel')
    for x in [-3.1,.51,3.59]:
        R((x,-3.227,3.863),(x,-3.227,3.339),.038,'iron')
        m.lamp(x,-3.227,3.096,156,'lamp' if old else 'cool')
    m.group('Basin valves and overflow')
    for x in [-2.941,1.839]:
        for y in [2.712,3.246]:R((x,y-.035,Z+1.173),(x,y+.035,Z+1.173),.154,'gun',16)
        C(x,2.99,Z+1.217,.048,.206,'steel')
        m.ring(x,2.99,Z+1.419,.178,.023,'red' if not old else 'iron')
        for i in range(4):R((x,2.99,Z+1.419),(x+.173*cos(i*pi/2),2.99+.173*sin(i*pi/2),Z+1.419),.014,'gun')
        for j in range(22):
            a=j*2.399;r=m.rand.uniform(.1,.49)
            m.oval(x+r*cos(a),3.61+r*sin(a),Z+.744,.043,.04,.009,'linen',6)
    for j in range(16):
        B(-3.74+j*.453,2.531,Z-.018,.445,.187,.858,m.vary('stone' if old else 'concrete'))
    m.group('Header supports')
    for x in [-3.91,-1.54,.884,3.225]:
        for y in [2.59,4.68]:
            B(x,y,.104,.251,.249,Z-.079,'oak' if old else 'gun')
            B(x,y,.1,.524,.454,.612,'stone')
            m.beam((x,y,Z-.862),(x+(.664 if x<2 else -.664),y,Z-.078),.126,.127,'oak' if old else 'gun')
    for y in [2.59,4.68]:B(-.338,y,Z-.208,7.389,.196,.226,'oak' if old else 'gun')
