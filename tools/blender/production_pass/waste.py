"""Materials recovery plant. South tipping apron, east collection, west utilities."""
from works import *
from envelope import open_wall
from water import sheet, wet_finish, sleeve, flat
from service_halls import fan, roof_materials

def cladding(m):
    B=m.box
    old=m.g==1
    f=-.975
    h=5.79
    k='brick' if old else 'cream'
    m.group('Sorting hall')
    cut=1.254 if old else 0
    wall(m,.96,6.02-cut,.105,10.11,h-.105,k)
    for a in (-1,1):
        x=.96+a*5.06
        bays=[(.433,3.255,1.892,1.639,4,3),(2.592,3.255,1.789,1.639,4,3),(4.73,3.255,1.821,1.639,4,3)]
        if a==-1 and not old:bays=[]
        if old:bays=bays[:2]
        open_wall(m,a,x,f,6.02-cut,.105,h,k,bays)
        B(x,2.526-cut/2,.102,.264,7-cut,.477,'concrete')
        X=.96+a*4.685
        wall(m,X,f,.104,.781,h-.104,k)
        B(X,f,.102,.857,.352,.572,'concrete')
        B(.96+a*4.268,f,.107,.171,.291,h-.12,'iron')
        for y in (-.866,1.514,3.671,5.908-cut):
            B(x,y,.121,.288,.195,h-.133,'brick' if old else 'steel')
            B(x,y,.107,.387,.318,.503,'concrete')
        if not old:
            B(x,2.521,5.142,.241,7.007,.384,'green')
            B(X,f,5.142,.818,.251,.384,'green')
    B(.96,f,5.28,8.62,.264,.396,'iron')
    B(.96,f-.143,5.598,8.61,.058,.093,'steel')
    B(.96,f-.142,5.267,8.63,.057,.086,'gun')
    for n in range(24):
        x=-3.14+n*.355
        for z in (5.39,5.521):m.rod((x,-1.113,z),(x,-1.163,z),.023,'steel',6)
    for y in (f,2.56,5.917-cut):
        B(.96,y,5.669,10.168,.163,.129,'gun')
        for a in (-1,1):
            m.beam((.96+a*4.84,y,4.573),(.96+a*3.53,y,5.731),.162,.126,'gun')
            B(.96+a*4.839,y,.104,.156,.134,5.617,'gun')
    if not old:
        B(.96,f,5.658,8.65,.222,.168,'green')
        for j in range(4):B(.96,f,5.093+.047*j,8.407,.203,.035,'galv')
    panel(m,5.643,-1.172,1.934,.557,.869)
    m.roundpipe([(5.635,-1.143,2.641),(5.635,-1.143,4.972),(-3.51,-1.143,4.972),
                 (-3.51,-1.143,.304)],.035,'rubber')
    for x in (-2.62,2.472,4.748):
        m.rod((x,-.629,4.975),(x,-.629,5.73),.029,'gun')
        m.lamp(x,-.629,4.776,118,'lamp' if old else 'cool')
    for x in (-4.16,6.08):
        m.roundpipe([(x,5.918-cut,5.882),(x,6.289-cut,5.623),(x,6.289-cut,.394),(x,6.568-cut,.201)],.084,'steel')
        for z in (.532,2.965,5.118):
            m.cyl(x,6.289-cut,z,.103,.069,'gun')
            B(x,6.185-cut,z,.08,.257,.061,'steel')
        B(x,2.547-cut/2,5.715,.174,7.584-cut,.116,'gun')
        B(x+(.087 if x>0 else -.087),2.547-cut/2,5.773,.043,7.586-cut,.147,'galv')

def roof_skin(m):
    # Frames surround open holes. The raised glass strips have no opaque backing.
    old=m.g==1
    B=m.box
    cut=1.254 if old else 0
    def slope(x1,z1,x2,z2,glazed=False,lights=False):
        run=x2-x1
        pitch=atan2(z1-z2,run)
        def strip(lo,hi,front,back,z,t,k):
            centre=(lo+hi)*.5
            m.rot(x1+run*centre,(front+back)*.5,z1+(z2-z1)*centre+z,
                  (hi-lo)*run/cos(pitch),back-front,t,k,(0,pitch,0))
        m.group('Roof cladding')
        for j in range(10 if old else 12):
            f=-1.214+j*.627
            end=f+.627
            has_light=lights and 1<=j<11
            if not glazed:
                for lo,hi in ([(0,.39),(.63,1)] if has_light else [(0,1)]):
                    for i in range(2):
                        a=lo+(hi-lo)*i/2;b=a+(hi-lo)/2
                        k=m.rand.choice(('777575','787C7D','858786','807C79','797676','877567') if old
                                        else ('909798','818B92','969FA1','91989C'))
                        strip(a,b,f,end,0,.064,k)
                        strip(b-.009,b,f,end,.034,.018,'steel')
                        for n in range(4):
                            t=f+n*.157
                            strip(a,b,t,t+.026,.039,.03,'steel' if old else 'galv')
                        if old and m.rand.random()<.7:
                            strip(a+.021,a+.175,f+.158,f+.191,.045,.009,'915739')
                    strip(lo,hi,f,f+.052,.049,.038,'gun' if old else 'steel')
            if glazed or has_light:
                lo,hi=(0,1) if glazed else (.39,.63)
                m.group('Northlights')
                strip(lo,hi,f,end,.046,.016,'clear')
                m.group('Roof cladding')
                for t in (lo,hi):strip(t-.012,t+.012,f,end,.041,.145,'gun')
                for t in (f,end):strip(lo,hi,t,t+.032,.053,.087,'galv' if not old else 'gun')
                if glazed:strip(.478,.51,f,end,.061,.062,'steel')
        for y in (-1.23,6.301-cut):
            strip(0,1,y,y+.098,-.025,.194,'steel')
            strip(0,1,y,y+.101,.067,.038,'galv')
    def gable(x1,z1,x2,z2,x3,z3):
        for y in (-.976,6.024-cut):
            if old:
                if y>0:
                    for j in range(8):
                        a=(j+.5)/8
                        left=x1+(x2-x1)*a;right=x3-(x3-x2)*a
                        wall(m,(left+right)/2,y,5.736+j*.155,right-left,.155,'brick')
                for u in (x1,x2,x3):
                    m.beam((u,y,5.719),(u,y,5.789+(z2-5.789 if u==x2 else 0)),.098,.107,'gun')
                m.beam((x1,y,5.725),(x2,y,z2-.063),.128,.145,'power')
                m.beam((x2,y,z2-.061),(x3,y,5.725),.128,.145,'power')
                m.beam((x1+.28,y,5.72),(x2,y,6.421),.085,.08,'gun')
            else:
                for j in range(48):
                    x=x1+(x3-x1)*(j+.5)/48
                    z=z1+(z2-z1)*(1-abs(x-x2)/(x2-x1))
                    B(x,y,5.706,(x3-x1)/48-.004,.155,z-5.706,'cream')
                    B(x,y,5.717,.031,.17,z-5.723,'galv')
    if old:
        for i in range(3):
            x=-4.189+i*3.433
            ridge=x+2.596
            slope(x,5.842,ridge,7.033)
            slope(ridge,7.033,x+3.433,5.842,glazed=True)
            gable(x,5.842,ridge,7.033,x+3.433,5.842)
            B(ridge,2.544-cut/2,7.055,.17,7.626-cut,.091,'galv')
            if i:
                B(x,2.539-cut/2,5.751,.191,7.66-cut,.116,'gun')
                m.roundpipe([(x,6.155-cut,5.796),(x,6.355-cut,5.782),(x,6.355-cut,.128)],.062,'steel')
        for x,y in ((-2.77,2.61),(.736,3.525)):
            B(x,y,6.469,.538,.572,.21,'gun')
            flue(m,x,y,6.629,.162,.978)
    else:
        slope(-4.188,5.843,.96,7.185,lights=True)
        slope(.96,7.185,6.108,5.843,lights=True)
        gable(-4.188,5.843,.96,7.185,6.108,5.843)
        B(.96,2.547,7.166,.253,7.633,.105,'galv')
        for x,y in ((-3.178,3.958),(1.941,.545),(1.941,4.755)):
            z=7.185-abs(x-.96)*.261
            B(x,y,z-.202,1.093,1.073,.42,'gun')
            louvre(m,x,y,z+.198,.956,.914,.52)


def tipping(m):
    B=m.box;R=m.rod
    m.group('Tipping floor')
    # Chamber narrows into a live-bottom transverse feeder beside the incline.
    x=-2.651;y=-3.598
    if m.g==1:
        for X in (x,2.671):
            for j in range(8):B(X-1.376+.394*j,-5.152,.106,.274,.089,.009,'yellow')
    for X in (() if m.g==1 else (x,2.671)):
        for a in (-1,1):
            for j in range(7):B(X+a*1.531,-6.551+j*.335,.105,.087,.241,.009,'yellow')
        for j in range(8):B(X-1.376+.394*j,-6.754,.105,.274,.089,.009,'yellow')
        for i in range(12):
            u=X+m.rand.uniform(-1.27,1.27)
            B(u,-5.932,.104,m.rand.uniform(.028,.114),m.rand.uniform(.57,1.503),.004,'9C9588')
    for a in (-1,1):
        for b in (-1,1):
            X=x+a*1.298;Y=y+b*1.024
            B(X,Y,.104,.427,.412,.365,'concrete',.028)
            B(X,Y,.455,.317,.309,.086,'gun')
            B(X,Y,.532,.173,.172,1.919,'steel')
            m.beam((X,Y,1.55),(X-a*.805,Y,1.007),.115,.099,'gun')
        B(x,y+a*1.045,.979,2.815,.176,.161,'gun')
    m.group('Hopper')
    def edge(i,j,z,s):return (x+i*s,y+j*s*.796,z)
    for i,j in ((1,0),(-1,0),(0,-1),(0,1)):
        for u in range(9):
            a=-1+2*u/9;b=a+2/9
            def p(t,z,s):return edge(i or t,j or t,z,s)
            k=m.rand.choice(('7D7166','786F67','7C7066','726861','82736A'))
            m.m.solid([[p(a,1.045,.564),p(b,1.045,.564),p(b,2.811,1.436),p(a,2.811,1.436)],
                       [p(a,1.045,.599),p(b,1.045,.599),p(b,2.811,1.488),p(a,2.811,1.488)]],k)
            if not u%3:
                m.beam(p(a,1.03,.609),p(a,2.81,1.49),.067,.072,'power')
            m.beam(p(a,2.811,1.47),p(b,2.811,1.47),.103,.103,'steel')
    B(x,y,1.012,1.171,.933,.169,'earth')
    for i in range(47):
        m.rot(x+m.rand.uniform(-.414,.414),y+m.rand.uniform(-.356,.356),1.213,.241,.142,.174,
              m.rand.choice(('silver','brick','steel','board','earth','green')),(.19,.19*i,i))
    B(x,y-1.137,1.026,2.725,.061,.419,'iron')
    for i in range(13):m.rot(x-1.228+i*.203,y-1.181,1.238,.114,.03,.421,'yellow',(0,-.366,0))
    B(-1.949,y,.594,2.454,.773,.129,'rubber')
    for s in (-1,1):
        B(-1.941,y+s*.402,.451,2.434,.069,.392,'gun')
    for X in (-3.145,-.749):
        R((X,y-.512,.538),(X,y+.514,.538),.115,'steel')
    # Expose the live bottom between the hopper apron and the belt nose.
    for a in (-1,1):
        B(-2.655,y+a*.463,.691,1.165,.058,.365,'steel')
        B(-1.936,y+a*.449,.703,2.388,.059,.083,'yellow')
    for j in range(9):
        X=-2.964+.218*j
        B(X,y,.721,.048,.756,.064,'galv')
        R((X,y-.453,.586),(X,y-.492,.586),.046,'brass',8)
        if j>3:
            m.rot(X,y-.075+.159*sin(j),.808,.174,.154,.184,('green','board','brick','steel')[j%4],(.21,.285*j,.34*j))
    B(-1.457,y-.474,.429,.633,.076,.162,'yellow')
    for x0 in (-1.721,-1.213):m.cyl(x0,y-.487,.109,.045,.376,'steel')
    m.group('Feed roller',(-.637,-3.612,.525))
    R((-1.144,y,.525),(-.13,y,.525),.151,'iron',20)
    for a in (-1,1):R((-.637+a*.474,y,.525),(-.637+a*.552,y,.525),.159,'yellow')
    incline(m,-.637,y,.537,1.032,4.386,3.765)
    m.group('Picking access')
    # Stair and landing stay to the west of the belt, clear of the hopper.
    for j in range(12):
        v=-2.156+.241*j
        z=1.184+.198*j
        B(-1.724,v,z-.061,.941,.246,.061,'gun')
        B(-1.724,v-.113,z-.04,.941,.037,.047,'yellow')
    B(-1.724,.981,3.242,1.028,1.015,.122,'steel')
    for a in (-1,1):
        X=-1.724+.441*a
        m.beam((X,-2.269,.998),(X,.625,3.259),.119,.154,'gun')
        rail(m,(X,-1.374,1.83) if a<0 else (X,-2.268,1.143),(X,.625,3.367),.939)
        if a<0:rail(m,(X,.625,3.367),(X,1.421,3.367),.939)
        B(X,.937,.105,.114,.142,3.155,'gun')
        B(X,-2.139,.105,.121,.127,1.014,'gun')
    rail(m,(-2.154,1.423,3.363),(-1.229,1.423,3.363),.941)
    # Side approach from the floor beside the hopper.
    B(-2.721,-1.871,1.058,1.042,.799,.125,'steel')
    B(-3.15,-2.112,.113,.122,.119,.996,'gun')
    ladder(m,-2.732,-1.321,.113,1.174,'yellow')
    rail(m,(-3.185,-2.214,1.176),(-2.198,-2.214,1.176),.922)
    rail(m,(-3.185,-2.207,1.176),(-3.185,-1.511,1.176),.922)
    m.group('Feed guards')
    for i in range(49):
        t=m.rand.uniform(.023,.973)
        m.rot(-.637+m.rand.uniform(-.316,.316),y+4.386*t-.114,.716+3.765*t,
              .201,.133,m.rand.uniform(.104,.234),m.rand.choice(('board','earth','gun','galv','green','brick')),
              (.64,t*.28,i*.74))
    for a in (-1,1):
        X=-.637+a*.54
        for i in range(9):
            t=i/8
            R((X,y+4.386*t,.627+3.765*t),(X+a*.088,y+4.386*t,.627+3.765*t),.061,'brass',8)
        m.rod((X,y,.808),(X,.788,4.573),.049,'yellow')
    # Fixed weather hood over the head pulley, leaving the turning mouth free.
    B(-.331,.786,4.572,1.236,1.093,.089,'steel')
    B(-.337,.233,4.529,1.214,.067,.082,'yellow')
    for k in range(3):
        X=-.699+k*.301
        m.beam((X,.211,4.261),(X+.119,.211,4.345),.037,.041,'yellow')
        m.beam((X,.211,4.43),(X+.119,.211,4.345),.037,.041,'yellow')
    for a in (-1,1):
        B(-.344,.789+.516*a,4.17,1.239,.069,.442,'gun')
    B(-.341,.245,4.457,1.228,.063,.084,'yellow')
    R((-1.342,.788,4.296),(.017,.788,4.296),.173,'gun')
    # Transfer hood drops through the open end of the drum.
    for a in (-1,1):
        m.beam((-.782,.758+a*.386,4.398),(.898,.758+a*.386,3.955),.092,.424,'gun')
    m.rot(.067,.758,4.046,1.746,.792,.076,'steel',(0,.267,0))
    m.roundpipe([(-3.524,-1.132,.367),(-3.651,-2.013,.165),(-3.451,-2.529,.164),
                 (-1.621,-3.053,.165),(-1.246,-3.59,.542)],.041,'rubber')
    for X in (-1.18,-.13):
        B(X,.83,.111,.148,.155,4.091,'gun')

def trommel(m):
    B=m.box;R=m.rod
    y=.741;z=3.897
    m.group('Screen chassis')
    # Open chassis with two free discharge throats, rear service gallery and steps.
    for Y in (-.193,1.661):
        B(2.557,Y,2.533,4.579,.175,.184,'gun')
        for x in (.395,2.583,4.73):
            B(x,Y,.106,.137,.152,2.451,'gun')
            B(x,Y,.102,.326,.312,.174,'concrete')
    for x in (.825,4.175):
        B(x,y,2.595,.303,2.139,.167,'steel')
        for a in (-1,1):
            Y=y+.719*a
            B(x,Y,2.717,.512,.415,.231,'gun')
            R((x-.201,Y,2.966),(x+.202,Y,2.966),.173,'iron',24)
            R((x-.246,Y,2.966),(x+.246,Y,2.966),.063,'brass',12)
    B(2.428,2.238,2.548,6.673,1.013,.159,'steel')
    for j in range(68):B(-.861+j*.098,2.238,2.704,.04,.994,.032,'gun')
    for x in (-.824,2.545,5.671):B(x,2.681,.108,.158,.141,2.483,'gun')
    rail(m,(-.868,2.697,2.728),(3.441,2.697,2.728))
    B(4.046,3.381,2.566,1.211,1.429,.156,'steel')
    stairs(m,-.462,3.586,2.722,15,run=.26)
    rail(m,(4.614,2.711,2.707),(4.614,4.048,2.707))
    B(4.999,.223,2.468,1.167,1.241,.186,'gun')
    B(5.262,.684,.112,.138,.262,2.413,'gun')
    motor(m,5.096,.022,2.656,.646,'yellow')
    R((4.381,.022,2.966),(4.784,.022,2.966),.099,'iron')
    # Bright inspection rail across the exposed maintenance side.
    rail(m,(-.862,1.856,2.726),(5.159,1.856,2.726))
    for X in (.367,2.586,4.739):
        m.beam((X,-.184,1.637),(X,1.432,2.565),.079,.084,'steel')
    # Standoff guard on the exposed face. The chute throats remain clear.
    for X in (.396,2.583,4.727):
        B(X,-.459,2.562,.076,.075,1.204,'yellow')
        B(X,-.322,2.536,.143,.394,.123,'gun')
    for h in (3.215,3.733):
        R((.391,-.463,h),(4.757,-.463,h),.036,'yellow')
    m.group('Rotary screen',(2.466,y,z))
    # Open steel mesh with drive tyres and internal lifting flights.
    for j in range(42):
        a=tau*j/42
        def point(x,d):return (x,y+d*cos(a),z+d*sin(a))
        m.beam(point(.518,.899),point(4.445,.899),.042,.043,'steel')
        if j%7==0:m.rot(2.484,y+.836*cos(a),z+.836*sin(a),3.863,.134,.071,'iron',(a,0,0))
    for j in range(29):
        x=.518+j*.14
        m.ring(x,y,z,.906,.024,'galv','X',42)
    for x in (.541,.826,2.514,4.176,4.419):
        for dx in (-.053,0,.053):m.ring(x+dx,y,z,.933,.067,'gun','X',42)
        for i in range(12):
            a=i*tau/12
            R((x,y+.98*cos(a),z+.98*sin(a)),(x,y+.994*cos(a),z+.994*sin(a)),.026,'silver',6)
    m.group('Split discharge')
    for x in (1.621,3.592):
        # Taper the catch pans into the two sloping discharge slides.
        for a in (-1,1):
            m.rot(x+.646*a,.68,2.713,.089,1.529,.207,'steel',(0,.26*a,0))
        B(x,1.354,2.717,1.394,.089,.198,'gun')
        B(x,-.207,2.392,1.431,.122,.101,'yellow')
        m.rot(x,-.684,2.049,1.306,2.906,.102,'steel',(.467,0,0))
        for a in (-1,1):
            m.rot(x+.617*a,-.713,2.101,.089,2.848,.213,'gun',(.467,0,0))
            m.beam((x+.605*a,-1.788,1.524),(x+.605*a,-.183,2.677),.083,.076,'gun')
        for i in range(12):
            t=m.rand.random()
            m.rot(x+m.rand.uniform(-.467,.467),-1.872+2.397*t,1.578+1.198*t,
                  .175,.131,.087,m.rand.choice(('galv','iron','brass') if x<2 else ('green','leaf','glass')),(.48,0,t*8))


def skip(m,x,y,w,d,k,bottles=False):
    B=m.box;C=m.cyl
    m.group('Sorted skips')
    B(x,y,.229,w,d,1.061,k,.058,1.064)
    B(x,y,1.284,w*1.027,d*1.028,.031,'iron')
    for a in (-1,1):
        B(x,y+a*d*.539,1.244,1.132*w,.085,.082,'steel')
        B(x+a*w*.532,y,1.241,.085,1.1*d,.088,'steel')
        B(x+w*.321*a,y,.112,.159,.965*d,.146,'gun')
        for u in range(4):
            B(x+w*(u/3-.471),y+a*d*.517,.264,.059,.081,1.013,'gun' if u in (0,3) else k)
    for i in range(int(26*w*d)):
        u=x+m.rand.uniform(-.429,.429)*w;v=y+m.rand.uniform(-.427,.427)*d
        z=1.322+m.rand.uniform(.02,.146)
        if bottles:
            tint=m.rand.choice(('leaf','green','glass','lightglass','7F8B55','616D36'))
            a=tau*m.rand.random()
            p=Vector((u,v,z));q=Vector((cos(a),sin(a),m.rand.uniform(-.32,.32)))
            m.rod(p-q*.125,p+q*.101,.06,tint,8)
            m.rod(p+q*.101,p+q*.158,.061,tint,8,.027)
            m.rod(p+q*.157,p+q*.217,.027,tint,8)
        elif i%6:
            m.rot(u,v,z,.298,.128,.074,m.rand.choice(('steel','iron','galv','power','copper','board')),(.414,i*.19,i))
        else:m.ring(u,v,z,.09,.028,'gun','Z',10)
    for a in (-1,1):
        m.rod((x+a*w*.504,y-.241,.872),(x+a*w*.598,y-.241,.872),.063,'iron')

def organics(m):
    B=m.box;R=m.rod
    skip(m,1.553,-2.493,1.572,1.751,'blue')
    skip(m,3.629,-2.493,1.58,1.761,'green',True)
    old=m.g==1
    for i,k in enumerate(('blue','green') if old else ('yellow','blue','green')):
        v=1.165+i*1.922
        skip(m,7.373,v,1.283,1.521,k,k=='green')
        m.group('Collection canopy')
        # Triangular collection markings face the pickup aisle.
        for j in range(3):
            a=tau*j/3
            def p(t):return (8.059,v+.253*sin(t),.78+.253*cos(t))
            R(p(a+.19),p(a+1.86),.033,'white')
            R(p(a+1.86),(8.059,v+.119*sin(a+1.86),.78+.119*cos(a+1.86)),.031,'white')
    m.group('Collection canopy')
    shorten=1.943 if old else 0
    feet(m,7.337,3.066-shorten/2,.106,2.121,5.844-shorten,2.401)
    sheet(m,6.101,3.073-shorten/2,2.488,6.233-shorten,2.922,.132,1)
    for j in range(3 if old else 4):
        v=.151+j*1.943
        m.beam((6.16,v,2.83),(8.468,v,2.514),.105,.144,'gun')
        m.beam((6.16,v,2.121),(7.369,v,2.683),.087,.073,'steel')
    m.group('Composting bays')
    length=5.048 if old else 6.411
    for a in (-1,1):
        for j in range(6):
            B(6.874+a*1.406,(.104-length*(5.5-j)/6),.103,.252,length/6-.007,1.197,m.rand.choice(('989588','868574','958E82')))
        B(6.874+a*1.406,.104-length/2,1.291,.281,length,.071,'paving')
    for v in (.21-length,.104-length/2,-.05):
        B(6.874,v,.104,2.772,.22,1.193,'989588')
        B(6.874,v,1.281,2.843,.243,.076,'paving')
    for j,v in enumerate((.124-length*.75,.041-length*.25)):
        # Two fenced-off fractions with a low, uneven crown of shredded material.
        for i in range(264):
            u=m.rand.uniform(-1.11,1.11);t=m.rand.uniform(-.19*length,.19*length)
            z=1.286-.177*(u*u+t*t)+m.rand.uniform(-.073,.074)
            h=m.rand.uniform(.139,.253)
            m.cyl(6.874+u,v+t,z-.208,h,.234,m.vary(m.rand.choice(('soil','earth','earth','644834'))),7,h*.672)
            for l in range(2):
                c=m.rand.choice(('earth','soil','leaf','oak','755C3D') if j else ('soil','earth','earth','624736'))
                m.rot(6.874+u,v+t,z+.039,.132,.051,.043,c,(i,.139,i*l*.721))
        B(6.874,v,.122,2.484,length/2-.41,.741,'earth')
        R((5.548,v,.553),(8.455,v,.553),.091,'gun')
        m.group('Compost shaft '+str(j),(6.874,v,.555))
        for i in range(7):
            m.rot(5.921+i*.318,v,.555,.105,.658,.061,'steel',(i,0,0))
        m.group('Composting bays')
        B(8.509,v,.104,.494,.66,.184,'concrete')
        B(8.55,v,.274,.421,.55,.584,'green',.076)
        for i in range(5):B(8.55,v,.334+i*.078,.448,.573,.024,'gun')
    m.roundpipe([(8.586,.124-length*.75,.485),(8.586,.124-length*.75,.162),(8.586,.031,.162),(6.002,.031,.162)],.045,'rubber')

def engine_room(m):
    B=m.box;R=m.rod
    m.group('Brick engine house')
    for x in (-7.066,-4.429):
        wall(m,x,1.506,.104,4.906,3.04,'brick',True)
    wall(m,-5.751,3.949,.104,2.776,3.071,'brick')
    open_wall(m,0,-.918,-7.144,-4.372,.104,3.19,'brick',[(-5.763,1.284,1.786,1.152,3,2)])
    for side in (-1,1):sheet(m,-5.76,1.504,1.552,5.242,3.778,.338,side)
    for j in range(4):
        wall(m,-5.76,-.919,3.189+j*.127,2.59-j*.66,.132,'brick')
        wall(m,-5.76,3.95,3.189+j*.127,2.59-j*.66,.132,'brick')
    flue(m,-6.589,2.983,3.392,.165,1.904)
    motor(m,-5.761,1.343,.108,1.454,'green')
    m.lamp(-6.389,.154,2.636,56)
    B(-5.763,-1.969,.102,2.829,1.842,.217,'concrete')
    for a in (-1,1):B(-5.763+a*1.358,-1.939,.284,.113,1.818,.331,'gun')
    for j in range(2):
        x=-6.298+j*1.289
        B(x,-2.283,.311,.931,.818,.186,'steel')
        motor(m,x,-2.249,.478,.62,'blue' if j==1 else 'gun')
        m.roundpipe([(x-.341,-2.251,.761),(x-.573,-2.251,.761),(x-.573,-1.563,.761),
                     (x-.573,-1.563,1.522),(x-.573,-.883,1.522)],.088,'steel')
        flange(m,x-.573,-1.563,1.032,.089,'Z')
        R((x-.573,-1.563,1.294),(x-.573,-1.766,1.294),.04,'brass')
        valve(m,x-.573,-1.766,1.294,.152)
    m.roundpipe([(-5.049,-2.253,.788),(-4.622,-2.991,.179),(-4.523,-3.635,.169),
                 (-4.141,-3.934,.168),(-3.553,-3.591,.64),(-2.971,-3.591,.64)],.062,'rubber')


def recovery(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Oil containment')
    B(-6.49,.711,.107,4.388,9.864,.101,'868574')
    for a in (-1,1):
        B(-6.479+a*2.101,.717,.119,.206,9.894,.816,'989588')
        B(-6.479,.717+4.834*a,.122,4.244,.214,.827,'989588')
        B(-6.479,.717+4.834*a,.323,4.249,.221,.263,'green')
    for x in (-8.58,-4.38):rail(m,(x,-4.028,.909),(x,5.486,.909),.921)
    m.group('Vessel saddles')
    for x in (-7.395,-5.515):
        # Two vented receivers, supported at the straps rather than hanging from the pipes.
        for v in (.889,2.844):
            B(x,v,.195,1.385,.49,.368,'concrete')
            for a in (-1,1):
                B(x+a*.456,v,.559,.166,.21,1.97,'gun')
                m.beam((x+a*.46,v,.731),(x-a*.46,v,2.334),.092,.106,'steel')
            B(x,v,2.424,1.566,.353,.215,'gun')
            for a in (-1,1):
                m.beam((x+a*.627,v,2.517),(x+a*.727,v,2.954),.208,.212,'gun')
        y=1.87;z=3.458
        R((x,.253,z),(x,3.487,z),.832,'cream',48)
        for a in (-1,1):
            Y=y+a*1.617
            m.oval(x,Y,z,.832,.322,.832,'cream',32)
            for v in (Y,y+a*.982):m.ring(x,v,z,.837,.042,'steel','Y',42)
        m.rot(x,-.084,z,.705,.054,.705,'gun',(0,pi/4,0))
        m.rot(x,-.123,z,.624,.037,.624,'yellow',(0,pi/4,0))
        C(x,-.156,z-.188,.103,.332,'iron',10,.016)
        C(x,2.945,4.232,.115,.53,'steel')
        C(x,2.945,4.743,.174,.098,'gun',18,.081)
        C(x,1.833,4.202,.257,.199,'gun')
        C(x,1.833,4.391,.294,.057,'galv')
        for j in range(8):
            a=tau*j/8
            C(x+.224*cos(a),1.833+.224*sin(a),4.443,.019,.034,'iron',6)
    m.group('Inspection landing')
    feet(m,-6.451,4.524,.186,3.33,.894,3.684)
    B(-6.451,4.486,3.835,3.609,1.088,.133,'gun')
    for j in range(37):B(-8.186+j*.096,4.481,3.959,.044,1.027,.042,'galv')
    rail(m,(-8.212,5.004,3.992),(-4.723,5.004,3.992))
    rail(m,(-4.723,5.004,3.992),(-4.723,3.981,3.992))
    ladder(m,-8.274,4.442,.217,4.786)
    # Narrow centre tread between the domed ends at the ladder landing.
    B(-6.457,3.856,3.963,.339,1.023,.106,'steel')
    rail(m,(-8.217,3.975,3.986),(-6.866,3.975,3.986))
    rail(m,(-6.066,3.975,3.986),(-4.733,3.975,3.986))
    for a in (-1,1):
        B(-6.451+a*1.714,4.024,3.879,.128,1.475,.126,'yellow')
    # The ladder is secured to the end frame and exits through the open side.
    for v in (4.162,4.722):
        for h in (.786,2.482,3.882):
            R((-8.28,v,h),(-8.112,v,h),.036,'gun')
    # Paired jacket supply and condensate return from the side wall.
    for j in range(2):
        h=3.743+j*.268
        v=-.466-.224*j
        m.roundpipe([(-4.041,v,h),(-6.697,v,h),(-6.697,v,2.311-j*.352),
                     (-6.916,-1.008,2.311-j*.352)],.081,'steel' if not j else 'gun')
        flange(m,-4.411,v,h,.081,'X')
        flange(m,-6.697,v,2.918,.081,'Z')
        R((-6.698,v,2.624),(-6.698,-.976,2.624),.032,'brass')
    valve(m,-6.698,-.982,2.624,.147)
    for X in (-4.672,-6.467):
        B(X,-.607,.205,.12,.123,3.438,'gun')
        B(X,-.592,3.586,.184,.714,.114,'steel')
        B(X,-.616,.182,.273,.302,.179,'concrete')
    m.group('Oil filtration')
    tank(m,-7.228,-1.24,.656,.568,1.906,'steel',.163,.464)
    for z in (.821,2.381):C(-7.228,-1.24,z,.599,.069,'galv')
    gauge(m,-7.224,-1.799,2.033,.128)
    B(-5.576,-1.463,.211,1.35,.951,.221,'concrete')
    motor(m,-5.48,-1.432,.432,.751,'blue')
    C(-6.077,-1.433,.462,.189,.648,'gun')
    m.group('Oil pump coupling',(-5.989,-1.432,.793))
    R((-6.041,-1.432,.793),(-5.798,-1.432,.793),.12,'brass')
    B(-5.89,-1.464,.803,.134,.046,.13,'black')
    m.group('Heated transfer')
    # West feed lifts over the containment wall to the strainer. Delivery to
    # the first receiver is separate from the second vessel's clean draw-off.
    m.roundpipe([(-9,-1.756,.45),(-8.829,-1.756,.45),(-8.829,-1.756,1.254),
                 (-7.972,-1.756,1.254),(-7.972,-1.241,1.254),(-7.593,-1.241,1.254)],.092,'gun')
    flange(m,-8.935,-1.756,.45,.095,'X')
    m.roundpipe([(-6.828,-1.433,.79),(-6.13,-1.433,.79)],.103,'silver')
    flange(m,-6.447,-1.433,.79,.103,'X')
    m.roundpipe([(-6.077,-1.433,1.066),(-6.077,-1.433,1.813),(-7.395,.942,1.813),(-7.395,.942,2.748)],.097,'steel')
    flange(m,-6.077,-1.433,1.411,.094,'Z')
    m.roundpipe([(-7.395,.714,4.194),(-7.395,.714,4.741),(-5.515,.714,4.741),(-5.515,.714,4.192)],.103,'steel')
    flange(m,-6.455,.714,4.741,.102,'X')
    m.roundpipe([(-5.515,2.123,2.743),(-5.515,2.123,1.168),(-8.839,2.123,1.168),
                 (-8.839,2.123,.45),(-9,2.123,.45)],.098,'steel')
    flange(m,-8.92,2.123,.45,.098,'X')
    # Sludge hose terminates on the IBC lid. A rear pipe leaves the low drain.
    m.group('Residue tote')
    B(-7.048,-3.113,.202,1.778,1.349,.157,'gun')
    B(-7.048,-3.113,.371,1.608,1.223,1.131,'cream',.149)
    for i in range(8):
        for a in (-1,1):B(-7.836+i*.225,-3.113+a*.619,.312,.029,.038,1.211,'steel')
    for j in range(5):
        for a in (-1,1):
            B(-7.048,-3.113+a*.619,.417+j*.265,1.657,.032,.034,'gun')
            B(-7.048+a*.819,-3.113,.417+j*.265,.04,1.263,.034,'gun')
    C(-7.048,-3.113,1.494,.169,.073,'red')
    m.roundpipe([(-7.048,-1.728,1.579),(-7.048,-1.965,1.982),(-7.048,-3.113,1.982),
                 (-7.048,-3.113,1.549)],.059,'rubber')
    m.group('Sludge outlet')
    m.roundpipe([(-6.289,-3.136,.528),(-5.125,-3.136,.528),(-5.125,-3.136,1.132),
                 (-5.125,5.889,1.132),(-5.125,5.889,.45),(-5.125,7.5,.45)],.076,'gun')
    for y in (-2.689,.312,3.226,5.286):
        B(-5.125,y,.196,.121,.119,.876,'steel')
        flange(m,-5.125,y,1.132,.076)
    flange(m,-5.125,7.261,.45,.076)


def supervision(m):
    # A clean separation between the eastern dry line and western recovery bund.
    B=m.box;R=m.rod;C=m.cyl
    m.group('Process control room')
    x=-4.537;f=-.188;b=6.031;h=4.939
    wall(m,x,b,.106,8.851,h-.106,'white')
    for a in (-1,1):
        X=x+4.421*a
        open_wall(m,a,X,f,b,.107,h,'white',[(1.226,1.257,2.118,2.346,3,2),(4.36,1.257,2.616,2.346,4,2)])
        B(X+.125*a,(f+b)/2,4.146,.119,b-f,.37,'green')
        B(X,(f+b)/2,.111,.25,b-f,.593,'concrete')
    open_wall(m,0,f,-8.934,-2.012,.106,h,'white',[(-5.463,1.256,6.18,2.347,9,2)])
    B(-1.127,f,3.098,1.823,.204,1.823,'white')
    for X in (-1.966,-.294):B(X,f,.11,.238,.224,3.125,'steel')
    B(-1.129,f,.115,1.487,.083,2.994,'gun')
    for X in (-1.513,-.758):
        B(X,f-.081,.211,.674,.107,2.779,'steel')
        B(X,f-.142,1.568,.493,.016,1.076,'glass')
        B(X,f-.146,.988,.079,.076,.312,'silver')
    B(-1.139,f-.278,3.186,1.923,.931,.117,'gun')
    B(-1.137,f-.614,3.133,1.537,.093,.057,'teal')
    B(x,f-.131,4.146,8.923,.12,.367,'green')
    B(x,f-.109,4.568,8.921,.167,.034,'steel')
    B(-5.461,f-.032,.112,6.913,.246,.604,'concrete')
    bench(m,-5.442,.842,.117,6.263,1.185,1.357,'steel')
    for i in range(4):
        X=-7.659+i*1.481
        C(X,.875,1.437,.057,.84,'gun')
        B(X,.735,1.784,1.374,.192,1.105,'gun',.044)
        B(X,.626,1.86,1.196,.042,.945,'navy')
        for j in range(8):
            B(X-.51+.139*j,.583,2.011,.082,.022,.339+.219*sin(j*.679+i),'teal' if j%3 else 'lightglass')
        B(X,.462,1.475,.876,.329,.038,'gun')
        C(X,1.864,.124,.301,.139,'gun')
        C(X,1.864,.214,.071,.621,'steel')
        B(X,1.864,.831,.669,.724,.144,'iron',.041)
        B(X,2.192,.951,.634,.112,.892,'iron',.052)
        C(X,1.045,3.633,.029,1.296,'gun')
        m.lamp(X,1.045,3.412,153,'cool')
        rack(m,X,4.871,.119,3.427)
    roof_materials(False,True)
    flat(m,x,2.909,4.992,9.179,6.577,drain_at=.011)
    m.group('Air handling')
    for X in (-7.397,-5.352):
        B(X,3.763,5.044,1.944,2.898,.218,'iron')
        louvre(m,X,3.762,5.261,1.863,2.821,1.111)
        for Y in (3.173,4.501):fan(m,X,Y,6.45,.581)
        m.roundpipe([(X,2.439,5.712),(X,1.287,5.712),(X,1.287,5.011)],.146,'silver')
        flange(m,X,1.871,5.711,.146)
    for i in range(3):
        X=-3.312+i*.819
        B(X,3.125,5.084,.764,3.845,.138,'gun')
        for j in range(4):
            Y=1.764+j*.911
            m.rot(X,Y,5.364,.735,.911,.048,'navy',(.261,0,0))
            for a in (-1,1):
                m.rot(X+a*.354,Y,5.387,.041,.911,.059,'galv',(.261,0,0))
            for n in range(5):
                B(X,Y+(n-2)*.171,5.388+(n-2)*.046,.707,.015,.014,'steel')
    m.group('Overhead service raceway')
    for a in (-1,1):
        Y=3.726+a*.26
        m.roundpipe([(-5.47,Y,5.861),(-4.074,Y,5.861),(-4.074,Y,5.974),(1.143,Y,5.974),(1.143,Y,4.125),(1.824,Y,4.125)],.147,'galv')
        for X in (-3.882,-.826,.612):flange(m,X,Y,5.974,.147,'X')
        # Contained oil circuit stays west. The monitoring conduit crosses overhead.
        m.roundpipe([(-11.793,Y,1.439),(-10.143,Y,1.439),(-10.143,Y,4.717),(-8.609,Y,4.717)],.052,'gun')
    for X in (-3.856,-.821):
        B(X,3.713,5.05,.144,.846,.775,'steel')
    for X in (-9.388,.621):
        B(X,3.786,.12,.143,.149,4.421,'gun')
        B(X,3.773,4.511,1.448,.911,.117,'steel')
    m.group('Inbound weighbridge')
    # Back-in scale faces the open south side. Keep its approach clear of
    # the hopper and the oil bund, with two free walking routes to the office.
    X=-5.296
    B(X,-3.984,.104,3.917,5.976,.072,'concrete')
    for j in range(14):
        Y=-6.643+.412*j
        B(X,Y,.178,3.629,.402,.077,m.vary('steel'))
        for a in (-1,1):
            B(X+1.716*a,Y,.256,.139,.404,.018,'yellow' if j%2 else 'gun')
            C(X+1.526*a,Y,.253,.033,.023,'iron',6)
    m.rot(X,-7.097,.163,3.637,.633,.063,'steel',(.225,0,0))
    for a in (-1,1):
        u=X+a*1.931
        B(u,-3.986,.113,.137,5.847,.226,'gun')
        for Y in (-6.884,-1.235):
            B(u,Y,.113,.129,.148,.814,'yellow')
            B(u,Y,.783,.156,.196,.083,'lamp')
        B(u,-2.289,.117,.224,.235,1.998,'gun')
        panel(m,u,-2.403,1.389,.676,.826)
        B(u,-2.359,2.312,.782,.492,.075,'green')
        for j in range(12):B(u+a*.23,-7.221+j*.527,.11,.101,.368,.011,'paper')
        B(X+a*.811,-1.494,.257,.612,.154,.161,'yellow')
        for j in range(6):
            B(u+a*1.322,-6.809+j*.46,.11,1.112,.187,.011,'paper')
    for a in (-1,1):
        m.beam((X,-5.298,.273),(X+a*.418,-5.867,.273),.101,.026,'paper')
    B(X,-5.964,.259,.104,1.236,.016,'paper')
    for i in range(4):
        B(-10.103-i*.938,-5.492,.112,.87,1.06,.104,'gun')
        for j in range(6):B(-10.431-i*.938+j*.13,-5.492,.219,.052,1.05,.026,'steel')

def build(m):
    wet_finish(m)
    cladding(m)
    roof_skin(m)
    tipping(m)
    trommel(m)
    organics(m)
    if m.g==1:
        engine_room(m)
        # Shorter roof, reduced motor bank, shallower compost cells and smaller
        # machine size. Scale all three axes equally to preserve drum geometry.
        s=.92
        for part in m.parts.values():
            part.vertices=[(x*s,y*s,.1+(z-.1)*s) for x,y,z in part.vertices]
        for name,(x,y,z) in m.pivots.items():
            m.pivots[name]=(x*s,y*s,.1+(z-.1)*s)
        for light in bpy.context.scene.objects:
            light.location=light.location*s+Vector((0,0,.1*(1-s)))
        m.window_bays=[(a*s,side,u*s,.1+(z-.1)*s,w*s,h*s,n,r) for a,side,u,z,w,h,n,r in m.window_bays]
        dx,dy=-.645,-.104
    else:
        dx,dy=5.61,0
    m.place(dx,dy)
    m.window_bays=[(a+(dx if side else dy),side,u+(dy if side else dx),*r) for a,side,u,*r in m.window_bays]
    if m.g==2:
        # Move the whole liquid circuit as a unit, including its rotary coupling.
        first=set(m.parts)
        recovery(m)
        for key in set(m.parts)-first:
            part=m.parts[key]
            part.vertices=[(x-6,y,z) for x,y,z in part.vertices]
            if key in m.pivots:
                x,y,z=m.pivots[key];m.pivots[key]=(x-6,y,z)
        supervision(m)
    pad(m,k='paving')
    m.views=[('roof',(.386,-1,1.66),()),('windows',(1,-.46,.429),()),
             ('workshop',(.097,-1,.294),()),('utilities',(-.529,-1,.63),())]
    m.detail_views={'windows':((dx+5.32,2.141,3.143),9.24),
                    'workshop':((dx+.579,-1.84,2.776),11.81 if m.g==1 else 12.4),
                    'utilities':((-6.103 if m.g==1 else -12.418,.21,2.419),8.714 if m.g==1 else 10.711)}
    if m.g==2:
        m.views.append(('control',(.352,-1,.597),()))
        m.detail_views['control']=((-4.472,.117,2.871),15.168)
