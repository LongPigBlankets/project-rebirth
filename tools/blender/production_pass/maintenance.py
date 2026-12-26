from service_halls import *

def office(m,x,y,modern):
    B=m.box;C=m.cyl
    m.group('Dispatch office')
    k='cream' if modern else 'galv'
    for a in (-1,1):
        X=x+a*1.514
        if a==1:
            open_wall(m,a,X,y-3.21,y+3.21,.11,3.64,k,[(y+1.479*b,1.01,2.611,2.294,4,2) for b in (-1,1)])
        else:
            wall(m,X,y+2.175,.11,1.936,3.521,k,True)
            B(X,y-.948,3.34,.147,4.473,.292,'steel')
        for Y in (y-3.177,y,y+3.177):B(X,Y,.115,.181,.174,3.556,'gun')
    wall(m,x,y+3.21,.11,3.04,3.52,k)
    open_wall(m,0,y-3.21,x-1.51,x+1.51,.11,3.64,k,[(x,1.01,2.611,2.294,3,2)])
    if modern:
        flat(m,x,y,3.68,3.211,6.697,drain_at=0)
        for X,Y,w,d in [(x,y-3.332,3.218,.092),(x+1.634,y,.091,6.672)]:
            B(X,Y,3.448,w,d,.196,'blue')
    else:
        sheet(m,x-1.601,y,3.36,6.879,4.147,.141,1)
        gutters(m,x+1.743,y,3.663,6.87)
        B(x-1.58,y,4.114,.16,6.901,.202,'steel')
    bench(m,x,y-2.319,.114,2.543,1.051,.976,'silver')
    for a in [-1,1]:
        B(x+.574*a,y-2.072,1.103,.133,.15,.77,'gun')
        if modern:
            panel(m,x+.574*a,y-2.115,1.442,.931,.684)
            B(x+.574*a,y-2.276,1.799,.608,.027,.075,'teal')
            rack(m,x+.6*a,y+.394,.123,3.277)
        else:
            B(x+.618*a,y-2.099,1.179,.816,.667,.168,'paper')
            cabinet(m,x+.6*a,y+.779,.114,.911,'blue')
    C(x,y-2.316,3.303,.028,.333,'gun')
    m.lamp(x,y-2.317,3.098,128,'cool')

def build(m):
    g=m.g;B=m.box;C=m.cyl;R=m.rod
    old=g==1
    # Place the original service shop before constructing the vehicle wing.
    x=0 if old else -1.616
    w=12.599 if old else 9.506
    f,H=shed(m,w,8.312,x,.27,5.285 if old else 5.212,.04 if g!=2 else .681,False,.716 if old else .837,not old,False)
    service_roof(m)
    details(m,((-1,-2.06,2.22),10.281),((5.451,-.66,2.591),8.69))
    if old:
        wall(m,6.071,.27,.113,7.819,.674,'stone',True)
        wall(m,5.094,f-.103,.105,1.747,.721,'stone')
        m.group('Bay pendants')
        for X in (-2.836,1.718):
            C(X,-3.155,3.566,.034,1.732,'gun')
            C(X,-3.155,3.495,.359,.249,'iron',24,.107)
            C(X,-3.155,3.473,.293,.04,'lamp')
            m.oval(X,-3.155,3.441,.103,.103,.099,'lamp')
        for n in range(3):
            X=.133+.235*n
            R((X,-3.988,1.226),(X+.097,-3.59,1.226),.033,'iron')
            R((X+.097,-3.59,1.226),(X+.159,-3.304,1.226),.06,'red')
        m.group('Dispatch board')
        B(5.18,f-.183,2.59,1.681,.176,1.537,'oak')
        B(5.18,f-.28,2.683,1.489,.035,1.372,'paper')
        for i in range(8):
            B(4.522+i*.183,f-.304,2.743,.008,.009,1.274,'steel')
            B(5.182,f-.305,2.789+i*.167,1.369,.011,.009,'steel')
        for j in range(7):
            v=4.589+j*.165;h=3.199+.341*sin(j*.89);q=3.199+.341*sin((j+1)*.89)
            R((v,f-.332,h),(v+.165,f-.332,q),.024,'blue');R((v,f-.329,6.618-h),(v+.165,f-.329,6.618-q),.02,'power')
        B(5.191,f-.385,4.263,1.323,.316,.095,'lamp')
    else:
        office(m,4.477,-.164,g==3)
        if g==2:
            for name in ['Back and gables','Portal and fascia']:
                part=m.parts[name];part.finishes[:]=['blue' if k=='cream' else k for k in part.finishes]
            B(-1.567,f-.227,4.558,1.164,.206,.121,'lamp')
    m.group('Spares and tools')
    for i in range(4 if g<3 else 0):
        B(-1.076,1.929,.393+i*.812,5.938,1.149,.107,'gun')
        for j in range(6):
            if g==2 and (j+i)%3:
                X=-3.455+j*.968
                z=.502+i*.812
                if j%2:
                    B(X,1.798,z,.822,.77,.608,'blue' if i%2 else 'red',.046)
                    B(X,1.402,z+.096,.702,.033,.418,'iron')
                    for n in range(5):B(X-.246+.071*n,1.369,z+.143,.026,.038,.309,'steel')
                    R((X+.196,1.398,z+.318),(X+.196,1.309,z+.318),.103,'silver')
                else:motor(m,X,1.792,z,.567,'green')
            elif (j+i)%3==0 or (old and j==3):
                R((-3.455+j*.968,1.972,.832+i*.812),(-3.455+j*.968,1.363,.832+i*.812),.311,'gun',20)
                valve(m,-3.455+j*.968,1.318,.832+i*.812,.269,'steel')
            else:crate(m,-3.465+j*.968,1.873,.502+i*.812,.883,.91,.573)
    feet(m,-1.07,1.907,.114,5.877,1.012,3.924)
    cabinet(m,-4.688,-2.273,.108,1.231,'blue')
    B(-5.517,-.466,1.872,.121,3.733,1.423,'wood' if old else 'blue')
    for i in range(12):
        y=-2.061+i*.266
        C(-5.427,y,2.244-.26*sin(i),.037,.689+.24*sin(i),'steel')
        m.ring(-5.427,y,2.992,.084,.022,'galv','X',16)
    for X in [-3.71,.176]:
        C(X,.059,3.809,.032,1.463,'black')
        m.lamp(X,.059,3.595,268,'lamp' if old else 'cool')
    if g<3:
        x=4.967 if old else 2.556
        barrel(m,x-.771,-3.473,.106,.446,1.202,'power')
        B(x,f-.187,.112,.139,.147,1.837,'gun')
        m.group('Hose reel',(x,f-.493,1.813))
        for y in [f-.296,f-.677]:R((x,y,1.813),(x,y-.075,1.813),.546,'red',36)
        for i in range(6):m.ring(x,f-.385-i*.055,1.813,.396,.037,'black','Y')
        R((x,f-.661,1.813),(x,f-.859,1.813),.093,'gun')
        for r in (.215,.485):m.ring(x,f-.757,1.813,r,.032,'power','Y')
        for j in range(6):
            a=tau*j/6
            R((x+.122*cos(a),f-.752,1.813+.122*sin(a)),(x+.472*cos(a),f-.752,1.813+.472*sin(a)),.021,'power')
            u=x+.145*cos(a);v=1.813+.145*sin(a)
            R((u,f-.751,v),(u,f-.809,v),.029,'silver',6)
        m.group('Hose and lamps')
        m.tube([(x+.322,f-.611,1.671),(x+.371,f-.588,.716),(x+.12,f-.604,.455),(x-.303,f-.611,.632),(x-.36,f-.578,1.31)],.036,'rubber')
    if old:
        bench(m,-.351,-3.387,.118,3.221,1.407,1.078,'blue')
        for x in [-1.336,.711]:crate(m,x,-3.353,.351,.842,.863,.531)
        B(-1.363,-3.78,1.199,.806,.466,.183,'iron')
        B(-1.363,-3.78,1.364,.468,.31,.205,'blue')
        for a in [-1,1]:B(-1.363+a*.297,-3.78,1.551,.182,.353,.161,'steel')
        R((-1.143,-3.796,1.471),(-.674,-3.796,1.471),.047,'gun')
        C(-.734,-3.796,1.226,.024,.45,'steel')
        for i in range(4):B(-.248+.256*i,-3.481,1.198,.104,.721,.091,'silver')
        for x in [-2.836,1.718]:
            C(x,-3.155,3.633,.031,1.663,'gun')
            m.lamp(x,-3.155,3.283,144)
    elif g==2:
        gantry_rails(m,-1.593,-.122,2.907,7.834,6.764)
        hoist(m,-1.593,-2.413,3.646,8.214,-1.082,drop=.778)
        m.group('Slings')
        for a in [-1,1]:
            for b in [-1,1]:
                R((-1.082,-3.335,2.194),(-1.082+a*.794,-3.335+b*.391,1.718),.033,'steel')
                for j in range(11):
                    t=j/10
                    m.ring(-1.082+a*.794*t,-3.335+b*.391*t,2.194-.476*t,.065,.023,'brass','Y' if j%2 else 'X',12)
        m.group('Gearbox',(-1.082,-3.335,1.599))
        B(-1.082,-3.335,.824,1.86,1.061,1.029,'gun',.148)
        for a in [-1,1]:
            X=-1.082+a*.486
            R((X,-3.184,1.365),(X,-3.991,1.365),.373,'steel',20)
            R((X,-3.978,1.365),(X,-4.096,1.365),.161,'gun')
            for b in [-1,1]:R((X+a*.182,-3.337+b*.456,1.818),(-1.082,-3.334,2.217),.033,'power')
        for i in range(11):B(-1.878+i*.157,-3.348,1.758,.044,.946,.178,'silver')
        m.group('Welding trolley')
        for a in [-1,1]:
            x=-4.531+a*.24
            C(x,-3.473,.384,.213,1.557,'green' if a==1 else 'power')
            m.oval(x,-3.471,1.902,.214,.214,.201,'gun')
            C(x,-3.471,2.036,.075,.201,'brass')
            valve(m,x,-3.471,2.183,.123,'red','Z')
            wheel(m,-4.521+a*.488,-3.827,.337,.217,'iron','X')
        B(-4.521,-3.761,.317,1.04,1.176,.149,'gun')
        B(-4.521,-4.036,.461,.868,.454,.641,'red')
        m.roundpipe([(-4.486,-4.09,1.04),(-4.147,-4.09,1.81),(-4.28,-3.473,2.074)],.027,'black')
        for a in [-1,1]:
            for j in range(6):m.rot(-1.617+a*3.879,f-.17,.596+j*.328,.173,.061,.327,'yellow' if j%2 else 'black',(0,.417,0))
        markings(m,-1.376,-2.872,4.982,3.62)
    else:
        B(-1.616,f-.263,4.656,9.093,.091,.319,'blue')
        B(-1.616,f-.279,4.998,1.347,.15,.187,'lamp')
        m.group('Cooling skid')
        for X in [-4.619,-2.631]:B(X,1.44,5.372,.165,2.611,.141,'steel')
        for X in [-4.091,-3.19]:
            B(X,-.913,5.459,.661,1.341,.41,'steel',.063)
            for j in range(4):B(X,-1.451+j*.283,5.86,.684,.044,.045,'silver')
        louvre(m,-3.645,1.44,5.461,2.719,2.376,.834)
        for i in [-1,1]:
            fan(m,-3.645+i*.61,1.44,6.302,.521)
            m.ring(-3.645+i*.61,1.44,6.429,.494,.032,'silver')
            m.roundpipe([(-3.645+i*.45,.579,5.903),(-3.645+i*.45,-.198,5.903),(-3.645+i*.45,-.198,5.467)],.117)
        for a in [-1,1]:
            for b in [-1,1]:
                m.beam((1.183+a*.437,1.506+b*.44,5.47),(1.183+a*.113,1.506+b*.11,6.639),.053,.053,'gun')
                m.beam((1.183+a*.459,1.506+b*.437,5.59),(1.183-a*.166,1.506+b*.183,5.878),.031,.037,'gun')
            B(1.183+a*.536,1.511,5.854,.191,.293,.926,'white')
        B(1.183,1.511,6.231,1.184,.076,.114,'gun')
        C(1.183,1.506,5.644,.054,1.269,'gun')
        for j in range(5):
            h=5.472+j*.223
            u=.43-.062*j
            for a in [-1,1]:
                m.rod((1.183-a*u,1.505-u,h),(1.183+a*(u-.062),1.505-u+.062,h+.223),.017,'silver')
                m.rod((1.183+u,1.505-a*u,h),(1.183+u-.062,1.505+a*(u-.062),h+.223),.017,'steel')
        m.oval(1.533,1.297,5.968,.43,.156,.432,'galv')
        m.group('Aerial')
        for a in (-1,1):
            X=1.183+.271*a
            C(X,1.506,6.494,.036,1.567,'gun')
            C(X,1.506,8.06,.014,.562,'steel')
            B(X+.15*a,1.506,7.031,.153,.283,.932,'white')
            for j in range(4):
                z=6.533+j*.37
                R((X,1.506,z),(1.183-.271*a,1.506,z+.37),.024,'gun')
                R((X,1.506,z),(X+.146*a,1.506,z),.025,'steel')
        C(1.183,1.506,6.43,.039,2.422,'gun')
        m.roundpipe([(1.183,1.506,7.719),(1.019,1.276,6.722),(.912,1.129,5.469),(-.281,1.129,5.469)],.033,'rubber')
        for name in ('Cooling skid','Aerial'):
            part=m.parts[name]
            part.vertices=[(x-1.014,y+4.399,z+4.481) for x,y,z in part.vertices]
        m.group('Server indicators')
        for j in range(12):
            B(5.538,.329,.244+j*.25,.037,.833,.097,'iron')
            B(5.566,.075,.256+j*.25,.016,.102,.039,'teal')
        m.group('Diagnostic turntable',(-1.655,-1.994,.12))
        C(-1.655,-1.994,.116,1.636,.537,'steel',48,1.407)
        C(-1.655,-1.994,.652,1.434,.107,'gun',48)
        for i in range(21):
            a=i*tau/21;m.rot(-1.655+1.496*cos(a),-1.994+1.496*sin(a),.471,.136,.212,.286,'yellow' if i%2 else 'iron',(0,-.394,a))
        arm(m,-1.017,-2.148,.764,-1,.977,'yellow','Test robot')
        for key,part in m.parts.items():
            if key.startswith('Test robot'):
                part.vertices=[(x,y,z-.618*min(1,max(0,(z-.764)/1.198))) for x,y,z in part.vertices]
                if key in m.pivots:
                    x,y,z=m.pivots[key]
                    m.pivots[key]=(x,y,z-.618)
        m.group('Dispatch desk')
        B(-1.235,1.549,.117,5.823,.202,3.851,'gun')
        bench(m,-1.23,.698,.12,5.679,1.351,1.015,'steel')
        for i in range(3):
            x=-3.051+i*1.839
            panel(m,x,1.295,1.372,1.797,2.121)
            B(x,1.125,2.351,1.505,.029,.839,'navy')
            for j in range(11):
                X=x-.704+j*.126
                R((X,1.076,2.756+.284*sin(j+i)),(X+.126,1.076,2.756+.284*sin(j+i+1)),.016,'teal')
            B(x,.469,1.146,.787,.328,.058,'gun')
        C(-2.723,-.031,3.776,.041,1.548,'gun')
        m.lamp(-2.723,-.031,3.54,205,'cool')
        stairs(m,.099,-3.816,1.193,6,.81,.249)
        B(1.556,-3.819,.117,.147,.804,1.027,'gun')
    dx,dy=(5.18,-2.24) if g==3 else (3.18,-.412)
    m.place(dx,dy)
    m.window_bays=[(axis+(dx if side else dy),side,u+(dy if side else dx),*rest)
                   for axis,side,u,*rest in m.window_bays]
    pad(m)
    vehicle_wing(m,dy-3.616)
    if g==3:upper_floor(m)
    details(m,((dx-1,dy-2.06,2.22),10.281),((dx+5.451,dy-.66,2.591),8.69))
    if g==3:
        m.views.extend([('terrace',(.248,-1,.674),()),('access',(-.319,1,.45),())])
        m.detail_views['terrace']=((-4.146,-2.411,11.486),15.357)
    m.views.append(('occupied',(.435,-1,.427 if g<3 else .504),()))
    m.views.append(('garage',(.184,-1,.222),()))
    m.detail_views['garage']=((sum(m.bays)/len(m.bays),m.bay_front,2.326),12.066 if g==3 else 8.744)

def vehicle_wing(m,f):
    g=m.g;B=m.box;R=m.rod;C=m.cyl
    left,right=(-11.431,-1.397) if g==3 else (-9.43,-3.242)
    w=right-left
    x=(left+right)/2
    b=5.369 if g==3 else 4.113
    y=(f+b)/2
    top=5.34 if g==3 else 4.401
    mat=['brick','blue','cream'][g-1]
    m.bays=[x] if g<3 else [x-w/4,x+w/4]
    m.bay_front=f
    bpy.context.scene['garage_centres_m']=m.bays
    bpy.context.scene['garage_front_m']=f
    m.group('Vehicle workshop')
    wall(m,x,b,.103,w,top-.103,mat)
    open_wall(m,-1,left,f,b,.104,top,mat,[(y+i*(b-f)*.233,2.414,(b-f)*.293,1.193,4,2) for i in (-1,1)])
    wall(m,right,y,.104,b-f,top-.104,mat,True,False)
    cursor=left
    for j,u in enumerate(m.bays):
        gap=u-1.9-cursor
        wall(m,cursor+gap/2,f,.103,gap,top-.103,mat)
        cursor=u+1.9
        wall(m,u,f,3.758,3.8,top-3.758,mat)
        for a in (-1,1):
            X=u+a*1.983
            B(X,f,.108,.165,.329,3.682,'iron')
            B(X,f+.179,3.657,.121,1.029,.15,'gun')
            B(X,f-.153,.11,.16,.205,.281,'concrete')
            for i in range(6):
                B(X,f-.252,.382+i*.152,.159,.035,.143,'yellow' if i%2 else 'gun')
            R((X,f-.378,.103),(X,f-.378,1.084),.064,'yellow')
            C(X,f-.378,.111,.122,.113,'gun')
            if g==1:
                # An open pair of timber leaves folded against each jamb.
                B(X,f-.921,.177,.099,1.811,3.397,'oak')
                for i in range(9):
                    B(X,f-.154-i*.191,.208,.131,.185,3.302,m.vary('wood'))
                for h in (.279,1.847,3.372):B(X,f-.927,h,.165,1.796,.102,'old')
                m.beam((X-a*.089,f-.099,.391),(X-a*.089,f-1.764,3.386),.097,.078,'old')
            B(u+a*1.498,f+2.911,.107,.071,7.452,.012,'paper' if g==1 else 'yellow')
            B(u+a*1.687,f+2.948,.116,.193,.397,2.491,'blue' if g!=2 else 'yellow')
            B(u+a*1.687,f+2.948,.114,.313,.581,.135,'gun')
            B(u+a*1.687,f+2.712,1.212,.137,.096,.281,'steel')
            for h in (.402,2.211):B(u+a*1.687,f+2.946,h,.212,.429,.101,'iron')
            B(u+a*1.119,f+1.607,3.94,.097,3.638,.112,'steel')
            B(u+a*1.119,f+1.607,3.903,.066,3.454,.043,'cool' if g>1 else 'lamp')
        B(u,f-.06,3.694,4.147,.291,.171,'gun')
        if g>1:
            B(u,f-.168,3.892,4.117,.335,.314,'steel')
            for n in range(6):B(u,f-.347,3.693+n*.066,3.844,.081,.052,'galv')
        B(u,f-.218,4.151,1.273,.19,.092,'lamp')
        for a in (-1,1):
            B(u+a*.844,f+5.42,.111,.494,.164,.129,'gun',.037)
            B(u+a*.844,f+5.42,.242,.418,.108,.013,'yellow')
        B(u,f-.476,.107,3.483,.196,.013,'iron')
        for n in range(35):B(u+(n-17)*.097,f-.476,.122,.032,.194,.017,'steel')
        m.lamp(u,f+1.341,3.719,251,'lamp' if g==1 else 'cool')
        C(u,f+1.341,3.949,.028,top-3.949,'gun')
        cabinet(m,u-.78,b-.68,.111,1.163,'red')
        for n in range(4):
            R((u+.608,b-.724,.539+n*.688),(u+.608,b-.487,.539+n*.688),.371,'rubber',24)
            R((u+.608,b-.763,.539+n*.688),(u+.608,b-.711,.539+n*.688),.215,'steel')
            R((u+.608,b-.769,.539+n*.688),(u+.608,b-.747,.539+n*.688),.084,'gun')
        B(u,b-.183,1.699,3.667,.121,1.492,'navy')
        if g==3:
            for k in range(5):
                B(u-1.372+.686*k,f-.162,4.541,.612,.054,.17,'teal' if k==j else 'gun')
    wall(m,(right+cursor)/2,f,.103,right-cursor,top-.103,mat)
    if g<3:
        m.group('Garage roof')
        pitch=.285 if g==1 else .191
        for a in (-1,1):
            sheet(m,x,y,w/2+.113,b-f+.319,top+pitch*w/2,pitch,a)
            gutters(m,x+a*(w/2+.131),y,top-.02,b-f+.316)
            for Y in (f,b):
                for n in range(18):
                    B(x+a*w*(n+.5)/36,Y,top-.031,w/36,.176,.052+pitch*w/2*(1-(n+.5)/18),mat)
        vent(m,x,y+1.792,top+pitch*w/2-.059,.318)

def upper_floor(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Load bearing frame')
    for x in (-11.41,-6.412,-1.396,2.941,7.967):
        for y in (2.178,5.372):
            if x<-1 and y<3 and x!=-6.412:continue
            B(x,y,.114,.258,.268,5.281,'gun')
            B(x,y,.108,.422,.417,.335,'concrete')
        B(x,-.257,5.091,.278,11.273,.252,'gun')
    wall(m,3.295,5.373,.11,9.494,5.231,'white')
    wall(m,7.965,3.647,.11,3.491,5.23,'cream',True)
    B(-1.71,-.239,5.212,19.792,11.713,.211,'concrete')
    for y in (-6.103,5.599):
        B(-1.71,y,5.211,19.794,.112,.296,'blue')
        B(-1.71,y,5.474,19.807,.133,.059,'silver')
    m.group('Upper dispatch')
    open_wall(m,0,-5.876,-11.401,7.981,5.423,9.721,'white',
              [(-8.904+i*4.79,6.267,4.012,2.549,5,3) for i in range(4)])
    for a,X in [(-1,-11.411),(1,7.983)]:
        open_wall(m,a,X,-5.874,5.393,5.423,9.721,'cream',
                  [(-3.721+i*3.49,6.267,2.932,2.549,4,3) for i in range(3)])
        B(X+.126*a,-.217,9.043,.133,11.508,.261,'blue')
    B(-1.721,-6.009,9.043,19.555,.111,.261,'blue')
    for j in range(4):
        X=-8.91+4.79*j
        bench(m,X,-4.621,5.429,3.86,1.39,1.019,'steel')
        for a in (-1,1):
            u=X+a*.864
            C(u,-4.736,6.443,.049,.595,'gun')
            B(u,-4.818,6.831,1.265,.132,.798,'gun',.026)
            B(u,-4.899,6.896,1.187,.048,.667,'navy')
            for k in range(4):B(u-.14,-4.932,7.006+.131*k,.627+.192*sin(k+j),.033,.031,'teal')
            B(u,-5.038,6.46,.763,.292,.045,'gun')
            C(u,-3.496,5.431,.261,.115,'steel')
            C(u,-3.496,5.517,.063,.452,'gun')
            B(u,-3.496,5.962,.657,.592,.174,'iron',.048)
            B(u,-3.198,6.127,.648,.086,.631,'iron',.044)
        C(X,-3.76,8.319,.031,1.406,'gun')
        m.lamp(X,-3.76,8.069,213,'cool')
        rack(m,X,2.147,5.43,3.171)
    # Stair landings meet actual openings at both levels.
    wall(m,-6.184,5.403,5.423,10.438,4.297,'cream')
    wall(m,4.192,5.403,5.423,7.606,4.297,'cream')
    B(-.29,5.403,7.783,1.363,.194,1.942,'cream')
    m.group('Upper fire door')
    for X in (-.923,.351):B(X,5.414,5.418,.113,.276,2.391,'gun')
    B(-.286,5.417,7.727,1.367,.249,.116,'gun')
    B(-.286,5.397,5.437,1.174,.136,2.299,'blue')
    B(-.286,5.48,6.424,.746,.067,1.067,'gun')
    B(-.286,5.523,6.486,.617,.024,.939,'glass')
    B(-.286,5.523,6.281,1.096,.08,.101,'silver')
    B(-.286,5.519,5.479,1.093,.048,.315,'steel')
    B(-.286,5.522,7.968,.597,.082,.124,'teal')
    B(-.286,5.817,8.221,1.861,1.064,.117,'steel')
    B(-.286,6.197,8.134,1.169,.093,.099,'lamp')
    m.group('External stair')
    for x,n,h,z in ((-8.61,29,.11,5.423),(.487,24,5.423,9.857)):
        stairs(m,x,6.788,z,n,1.32,.263,h)
        end=x+n*.263
        B(end+.727,6.419,z-.162,1.48,2.083,.162,'steel')
        for k in range(14):
            B(end+.727,5.567+k*.134,z-.004,1.428,.039,.013,'gun')
        B(end+.727,5.541,z-.014,1.392,.099,.019,'yellow')
        rail(m,(end,5.507,z),(end,6.114,z))
        if z<6:rail(m,(end+1.477,5.507,z),(end+1.477,6.114,z))
        rail(m,(end,7.439,z),(end+1.473,7.439,z))
        for X in (end+.13,end+1.348):
            for Y in (6.018,7.319):
                B(X,Y,.111,.124,.124,z-.261,'gun')
                B(X,Y,.107,.313,.304,.155,'concrete')
        for i in range(1,n,6):
            B(x+.263*i,6.79,h+(z-h)*i/n-.159,.113,1.344,.135,'iron')
    for X,h in [(-.837,5.192),(6.94,9.613)]:
        for j in range(2 if X<0 else 4):
            z=.312+j*2.234
            for a in (-1,1):
                m.beam((X+.617+a*.613,7.312,z),(X+.617-a*.613,7.312,min(h,z+2.234)),.077,.086,'steel')
    rail(m,(8.271,7.439,9.857),(8.271,5.401,9.857))
    m.group('Roof deck')
    B(-1.71,-.239,9.654,19.792,11.713,.159,'concrete')
    from envelope import flat_seams
    flat_seams(m,-1.71,-.239,9.812,19.715,11.665)
    for x in (-11.512,8.109):
        B(x,-.239,9.811,.157,11.733,.222,'white')
        rail(m,(x,-6.103,9.851),(x,5.593,9.851),1.107,'gun')
    for y,end in [(-6.037,8.078),(5.536,6.818)]:
        B((end-11.502)/2,y,9.821,end+11.502,.171,.214,'white')
        rail(m,(-11.506,y,9.871),(end,y,9.871),1.079,'gun')
    for x in (-11.332,6.344):
        m.roundpipe([(x,5.377,9.882),(x,5.759,9.882),(x,5.759,.433),(x,6.129,.197)],.072,'steel')
    roof_shop(m)

def roof_shop(m):
    B=m.box;R=m.rod
    m.group('Open roof workshop')
    for x in (-10.282,-3.464):
        for y in (-3.729,1.662):
            B(x,y,9.852,.186,.193,3.51,'gun')
            B(x,y,9.844,.379,.402,.184,'steel')
            m.beam((x,y,12.588),(x+(.817 if x<-7 else -.817),y,13.297),.131,.124,'yellow')
    for y in (-3.729,1.662):
        B(-6.873,y,13.226,6.986,.242,.246,'yellow')
    for x in (-10.282,-3.464):B(x,-1.031,13.158,.197,5.414,.333,'yellow')
    hoist(m,-6.874,-.333,12.778,6.719,-6.629,drop=.851,prefix='Roof ')
    cabinet(m,-9.226,-2.229,9.858,1.029,'red')
    for x in (-9.298,-4.88):
        bench(m,x,.913,9.854,2.221,1.12,1.01,'steel')
        motor(m,x,.891,10.876,.698,'green')
    B(-6.632,-1.244,9.854,2.024,1.526,.148,'steel')
    motor(m,-6.629,-1.26,10.007,1.201,'blue')
    for a in (-1,1):
        R((-6.629+a*.565,-1.26,10.982),(-6.629,-1.26,11.246),.035,'brass')
    m.group('Roof tool shelter')
    for x in (-1.171,3.954):
        for y in (-3.936,-.786):
            B(x,y,9.862,.111,.118,2.987,'gun')
        B(x,-2.36,12.689,.166,3.362,.157,'steel')
    for a in (-1,1):sheet(m,1.394,-2.358,2.834,3.707,13.337,.186,a)
    B(1.396,-.72,9.862,5.223,.197,2.957,'blue')
    bench(m,1.397,-1.501,9.857,5.016,1.242,1.051,'oak')
    B(1.392,-.839,12.204,4.704,.071,.102,'gun')
    for j in range(12):
        x=-.614+j*.363
        R((x,-.852,11.471),(x,-.852,12.107-.197*sin(j)),.045,'galv')
        m.ring(x,-.852,12.189-.197*sin(j),.092,.026,'silver','Y',16)
    for X in (-.297,2.793):
        cabinet(m,X,-1.56,9.858,.792,'blue')
        m.lamp(X,-1.639,12.184,149,'cool')
        m.cyl(X,-1.639,12.347,.032,.681,'steel')
    for X in (1.203,1.564,1.925):
        B(X,-1.592,10.917,.289,.482,.113,'red' if X<1.5 else 'steel')
    for X in (-1.151,3.938):
        B(X,-2.35,12.821,.134,3.371,.135,'gun')
        m.beam((X,-3.833,12.156),(X,-3.112,12.82),.083,.086,'steel')
    for x in (-10.718,-2.977):
        B(x,-1.015,9.856,.084,6.978,.011,'yellow')
