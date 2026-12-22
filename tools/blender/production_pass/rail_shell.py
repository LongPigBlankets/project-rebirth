"""Locomotive hall. Local -Y is rail east before east_facing rotates the scene."""
from works import *
from envelope import glazing,open_wall,flat_seams,roof_materials,SLATES

def arch(m,a,x,y):
    """Segmental glazed fanlight. Spring line at the top of the inset lower frame."""
    B=m.box;R=m.rod
    glazing(m,a,y,4.767,2.802,2.867,6,4,axis=x)
    z=7.752
    n=19
    for i in range(n):
        u=(i+.5)*2/n-1
        h=.911*sqrt(1-u*u)
        t=y+u*1.401
        m.group('Window glass')
        B(x-a*.06,t,z,.009,2.804/n,h,'clear')
        m.group('Arched spandrels')
        if i%3==0:B(x-a*.033,t,z,.056,.04,h,'iron')
        B(x,t,z+h-.061,.198,2.804/n,8.948-z-h,'mortar')
    for j in range(22):
        t=pi*(j+.5)/22
        # Taper each voussoir to the elliptical opening. Keep narrow mortar joints.
        angles=(t-pi/44+.003,t+pi/44-.003)
        outline=[(y+ru*cos(v),z+rv*sin(v)) for ru,rv,v in
                 [(1.386,.888,angles[0]),(1.639,1.146,angles[0]),(1.639,1.146,angles[1]),(1.386,.888,angles[1])]]
        m.m.solid([[(X,u,h) for u,h in outline] for X in (x-.136,x+.136)],m.vary('brick'))
        R((x,y+1.402*cos(pi*j/22),z+.91*sin(pi*j/22)),(x,y+1.402*cos(pi*(j+1)/22),z+.91*sin(pi*(j+1)/22)),.052,'gun')
    for side in (-1,1):
        for j in range(19):
            B(x+a*.08,y+side*1.49,4.777+.154*j,.184,.163,.145,m.vary('brick'))
    B(x+a*.048,y,4.567,.378,3.08,.127,'stone')

def shell(m):
    B=m.box;R=m.rod;old=m.g==1
    extra=(m.d-16)/2
    f=-8.836;b=13.26
    k='brick' if old else 'B4B8B7'
    bays=[-6.996+3.675*j for j in range(6)]
    m.group('Rear masonry and entry')
    wall(m,0,b,.114,14.203+2*extra,9.75,k,trim=False)
    for a in (-1,1):
        x=a*(7.054+extra)
        wall(m,a*(6.637+extra),f,.111,.945,9.744,k,trim=False)
        B((6.132+extra)*a,f,.119,.247,.363,9.712,'iron')
        B(a*(6.123+extra),f,.104,.383,.416,.634,'concrete')
        m.group('Rail bay walls')
        if old:
            wall(m,x,2.212,.111,22.096,1.081,'stone',True,trim=False)
            wall(m,x,2.212,8.886,22.096,.98,'brick',True,trim=False)
            last=f
            for y in bays:
                wall(m,x,(last+y-1.401)/2,1.191,y-1.401-last,7.697,'brick',True,trim=False)
                wall(m,x,y,1.191,2.802,3.489,'brick',True,trim=False)
                arch(m,a,x,y)
                last=y+1.401
            wall(m,x,(b+last)/2,1.191,b-last,7.697,'brick',True,trim=False)
        else:
            open_wall(m,a,x,f,b,.11,9.86,k,[(y,5.86,3.01,2.113,6,3) for y in bays])
            B(a*(7.144+extra),2.211,.119,.21,22.101,.382,'concrete')
        m.group('Buttresses and gutters')
        for i in range(7):
            Y=-8.812+i*3.675
            B(x+a*.098,Y,.128,.248,.25,9.714,'mortar' if old else 'steel')
            if old:
                for j in range(60):B(x+a*.214,Y,.244+.16*j,.13,.34,.152,m.vary('brick'))
            else:
                B(x+a*.245,Y,.144,.121,.167,9.642,'gun')
            B(x+a*.193,Y,.116,.357,.491,.736,'concrete')
        for Y in (-5.12,5.88,12.884):
            m.roundpipe([(x+a*.302,Y,9.717),(x+a*.41,Y,9.34),(x+a*.41,Y,.731),(x+a*.702,Y,.341)],.088,'steel',.154)
            for j in range(5):B(x+a*.337,Y,1.197+1.84*j,.258,.239,.066,'iron')
        R((a*(7.358+extra),-9,9.804),(a*(7.358+extra),13.459,9.804),.122,'gun')
        for y in bays:B(a*(6.77+extra),y,8.956,.096,2.426,.107,'cool')
        service(m,a)
    m.group('Portal truss')
    B(0,f,9.517 if old else 9.041,12.324+2*extra,.267,.361 if old else .818,'iron')
    for j in range(14):
        step=(12.04+2*extra)/14
        x=-6.02-extra+j*step
        m.beam((x,f,8.794+.701*(j%2)),(x+step,f,9.495-.701*(j%2)),.123,.107,'steel')
    B(0,f,8.69,12.302+2*extra,.227,.114,'steel')
    if not old:
        wall(m,0,f,9.087,12.322+2*extra,.779,'zincpanel',trim=False)
        B(0,f-.151,9.128,14.342+2*extra,.149,.354,'blue')
        for a in (-1,1):B(a*(7.15+extra),2.21,9.157,.197,22.173,.357,'blue')
    return f

def service(m,a):
    extra=(m.d-16)/2
    B=m.box;R=m.rod
    m.group('Compressor service and steam returns')
    for y in (-3.322,7.688):
        if m.g==1:
            for j in range(2):
                x=a*(7.413+extra+.238*j)
                m.roundpipe([(a*(7.065+extra),y,3.472+j*.422),(x,y,3.472+j*.422),(x,y,.379),(x,y+.42,.331)],.119,'steel' if j else 'iron')
                for h in (.814,2.434):flange(m,x,y,h,.107,'Z')
            B(a*(7.382+extra),y+1.064,1.58,.443,.832,.887,'green',.034)
        else:
            B(a*(7.27+extra),y,1.287,.414,1.913,1.542,'blue')
            for j in (-1,1):
                B(a*(7.482+extra),y+j*.463,1.346,.042,.873,1.421,'steel')
                for i in range(7):B(a*(7.517+extra),y+j*.463,1.42+i*.083,.043,.719,.037,'iron')
                C=m.cyl
                C(a*(7.706+extra),y+j*1.109,.118,.085,.976,'yellow')
                C(a*(7.706+extra),y+j*1.109,.866,.086,.123,'gun')
        R((a*(7.118+extra),y,4.073),(a*(7.678+extra),y,4.354),.048,'iron')
        B(a*(7.673+extra),y,4.221,.318,.564,.112,'gun')
        B(a*(7.673+extra),y,4.163,.276,.486,.061,'lamp')
    # Caged roof access at the rear pier.
    for j in [-1,1]:B(a*(7.586+extra),9.437+.289*j,.297,.061,.053,10.612,'yellow' if m.g==1 else 'steel')
    for j in range(36):R((a*(7.586+extra),9.146,.512+.286*j),(a*(7.586+extra),9.728,.512+.286*j),.024,'steel')
    for j in range(8):
        z=3.288+j*.94
        m.tube([(a*(7.577+extra+.367*sin(i*pi/14)),9.437+.431*cos(i*pi/14),z) for i in range(15)],.022,'yellow')
    for u in [-.37,0,.37]:
        xx=a*(7.577+extra+.367*sqrt(1-(u/.431)**2))
        R((xx,9.437+u,3.288),(xx,9.437+u,9.868),.021,'yellow')

def covers(m):
    extra=(m.d-16)/2
    B=m.box;R=m.rod;C=m.cyl
    m.group('Roof coverings')
    if m.g==1:
        roof_materials(True)
        run=(m.d-1.196)/4
        dx=run*.69
        for j in range(4):
            X=(j-2)*run
            for i in range(10):
                for q in range(35):
                    x=X+(i+.5)*dx/10
                    y=-9.108+(q+.5)*22.64/35
                    m.rot(x,y,9.941+(i+.5)*.174,hypot(dx,1.74)/10+.006,.642,.044,m.rand.choice(SLATES),(0,-atan2(1.74,dx)+.039,0))
            for yy in (-9.116,13.542):
                m.beam((X,yy,9.941),(X+dx,yy,11.707),.118,.112,'steel')
                m.beam((X+dx,yy,11.707),(X+run,yy,9.928),.117,.12,'steel')
                for i in range(4):
                    xx=X+(i+.5)*dx/4
                    B(xx,yy,9.864,.064,.101,(i+.5)*1.74/4,'iron')
            R((X,-9.041,9.927),(X,13.391,9.927),.106,'steel')
    else:
        roof_materials(False,True)
        B(0,2.217,9.842,14.373+2*extra,22.242,.164,'gun')
        flat_seams(m,0,2.21,10.006,14.15+2*extra,22.001)
        for a in [-1,1]:
            B(a*(7.18+extra),2.211,10.007,.199,22.315,.315,'cream')
            B(0,2.211+a*11.057,10.007,14.391+2*extra,.199,.315,'cream')
            B(0,2.211+a*11.057,10.306,14.585+2*extra,.259,.092,'steel')
            B(a*(7.18+extra),2.211,10.306,.251,22.353,.092,'steel')
        for row,x in enumerate((-6.47,0,6.47)):
            for y in (-5.122,1.943,9.547):
                a=-1 if x<0 else 1
                m.group(f'Roof unit {row+1} {y}')
                B(x,y,10.013,3.034,2.621,.122,'iron')
                louvre(m,x,y,10.133,2.483,2.271,1.11)
                C(x,y,11.319,.84,.082,'gun',40)
                for q in range(6):m.ring(x,y,11.416,.158+.119*q,.024,'steel','Z',40)
                for j in (-1,1):
                    R((x-.573,y+j*.573,11.435),(x+.573,y-j*.573,11.435),.025,'steel')
                feed=a*3.797 if x else 3.302
                m.roundpipe([(x-a*1.15 if x else 1.15,y,10.628),(feed,y,10.628),(feed,y,10.419)],.103,'steel')

def fittings(m):
    extra=(m.d-16)/2
    B=m.box;R=m.rod;C=m.cyl
    m.group('Apron and inspection lights')
    # Concrete service area between the engine bay and the assembly stands.
    for i in range(3):
        for j in range(4):B(.846+2.019*i,-10.132-.79*j,.018,2.01,.779,.077,m.vary('concrete'))
    for i in range(33):B(2.822,-12.748+.044*i,.096,.478,.026,.017,'gun')
    for x in (1.106,5.46):
        for j in range(12):B(x,-9.088+j*.534,.113,.11,.289,.016,'yellow')
    for x in (-5.867-extra,5.867+extra):
        for y in (-9.313,-9.908):
            C(x,y,.116,.097,1.196,'yellow')
            for z in (.668,1.059):C(x,y,z,.102,.109,'gun')
        for j in range(5):
            y=-7.039+j*4.078
            m.lamp(x,y,5.711,272,'lamp')
            B(x,y,5.715,.136,2.902,.091,'lamp')
    x=-2.24
    if m.g==1:
        m.group('Iron king post and timber truss')
        for a in [-1,1]:
            end=(a*(7.321+extra),-9.379,9.803);ridge=(0,-9.379,11.738)
            m.beam(end,ridge,.192,.215,'steel')
            m.beam((a*(7.285+extra),-9.394,9.663),(0,-9.394,9.663),.187,.22,'iron')
            for j in range(5):
                u=j*(6.98+extra)/5
                h=11.612-.262*j*1.396
                B(a*u,-9.38,9.682,.119,.172,h-9.682,'iron')
                m.beam((a*u,-9.36,h),(a*(u+(6.98+extra)/5),-9.36,9.691),.085,.118,'steel')
                B(a*u,-9.498,9.597,.244,.042,.291,'iron')
                for dx in [-.071,.071]:
                    R((a*u+dx,-9.516,9.719),(a*u+dx,-9.565,9.719),.028,'silver',8)
            # Return duct and short exhaust stack on rear roof.
            C(a*5.036,11.682,10.073,.312,1.498,'steel')
            C(a*5.036,11.682,11.566,.43,.209,'iron',28,.089)
            C(a*5.036,11.682,11.313,.345,.089,'gun')
        m.group('Rod gear and axle boxes')
        for a in [-1,1]:
            X=x+a*1.144
            for i in range(4):
                y=-7.489+1.593*i
                m.ring(X,y,1.111,.672,.037,'power','X',40)
                R((X-a*.239,y,.953),(X+a*.042,y,.953),.122,'bright')
            B(X,-5.097,.886,.093,5.024,.128,'bright')
            R((X,-9.638,1.33),(X,-5.056,.967),.059,'steel')
            B(X,-9.189,1.224,.328,1.038,.274,'gun')
            m.lamp(X+a*1.097,-8.074,2.114,153)
            m.roundpipe([(X,-10.984,1.322),(X,-11.378,.933),(X-a*.54,-11.229,.611)],.056,'iron')
        for y in (-7.491,-5.902):
            for j in range(3):
                for a in (-1,1):
                    X=3.537+a*.761
                    m.ring(X,y,1.035+j*1.576,.601,.053,'power','X',40)
    else:
        m.group('Lifting stands and yellow bogie dollies')
        for y in (-8.081,-5.411,-2.741,-.071):
            B(3.334,y,.393,2.647,.791,.137,'yellow')
            for a in (-1,1):
                X=3.334+1.187*a
                R((X-.115,y,.36),(X+.115,y,.36),.246,'gun',24)
                B(X,y,.47,.152,.349,1.406,'yellow')
                B(X,y,1.812,.222,.462,.096,'iron')
                m.beam((X,y,.515),(X-a*.575,y,1.295),.118,.121,'yellow')
                B(X-a*.283,y,1.213,.682,.416,.178,'yellow')
        m.group('Electric cab and coupling')
        for a in (-1,1):
            B(x+a*.676,-9.952,2.771,1.275,.12,.139,'cream')
            B(x+a*1.529,-3.817,2.757,.089,11.815,.128,'cream')
            R((x+a*1.292,-10.01,2.891),(x+a*1.292,-9.885,4.682),.051,'steel')
            for j in range(4):
                C(x+a*.786,-4.824+j*.694,5.109,.092,.316,'power')
                C(x+a*.786,-4.824+j*.694,5.377,.127,.056,'steel')
            R((x+a*.786,-5.582,5.439),(x+a*.786,-1.912,5.439),.039,'copper')
            R((x+a*.782,-10.098,2.215),(x+a*.782,-10.222,2.215),.094,'lamp')
        for y in (-3.466,1.103):
            B(x,y,5.139,1.082,1.572,.214,'gun')
            for j in range(12):B(x,y-.711+j*.124,5.345,1.11,.05,.061,'galv')
        for y in (-6.38,-.861,4.715):
            for a in (-1,1):C(a*5.846,y,10.071,.173,.39,'steel')

def portal_doors(m,f,span):
    """The clear width is measured between the two jambs, not across the facade."""
    B=m.box;R=m.rod
    for side in (-1,1):
        m.group('Door guides')
        x=side*span/2
        B(x+side*.04,f-.179,.118,.096,.139,8.582,'steel')
        if m.g==1:
            # Two equal leaves fold outside each jamb without fouling the track.
            leaf=span/4
            for i in range(2):
                X=x+side*(.147+i*.235)
                Y=f-.341-leaf/2
                m.group(f'Folding leaf {side} {i}')
                B(X,Y,.149,.128,leaf,8.38,'green')
                for k in range(19):
                    B(X,Y-leaf/2+(k+.5)*leaf/19,.222,.149,leaf/19-.012,8.221,m.vary('green'))
                for j in (-1,1):
                    B(X,Y+j*(leaf/2-.063),.147,.213,.126,8.394,'gun')
                    m.beam((X,Y+j*(leaf/2-.13),.275),(X,Y-j*(leaf/2-.13),8.424),.185,.118,'gun')
                for j in range(5):B(X,Y,.166+j*2.053,.197,leaf,.133,'steel')
                for z in (.93,4.213,7.589):
                    m.cyl(X,Y+(-1 if i else 1)*leaf/2,z,.107,.367,'iron')
    if m.g==2:
        m.group('Sectional shutter')
        B(0,f-.229,8.629,span,.327,.506,'steel')
        for i in range(5):B(0,f-.413,8.636+i*.091,span,.036,.084,'galv')
        B(0,f-.253,8.542,span,.208,.091,'gun')
        for a in (-1,1):
            for i in range(3):B(a*(span/2-.28-i*.27),f-.421,8.656,.152,.042,.429,'yellow')
        m.group('Shutter drive')
        for a in (-1,1):
            R((a*span/2,f-.192,8.874),(a*(span/2+.475),f-.192,8.874),.229,'gun',24)
