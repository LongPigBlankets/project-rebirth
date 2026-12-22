from envelope import open_wall,roof_materials,flat_seams
from industry import *

def loom(m,x,y,w,k):
    g=m.g;B=m.box;R=m.rod;H=(3.762 if g<3 else 4.21)
    m.group('Loom frame')
    for a in [-1,1]:
        X=x+a*w*.5
        for t in [-1,1]:
            B(X,y+t*.972,.108,.217,.257,H-.113 if t>0 else 1.67,k)
            B(X,y+t*.972,.108,.319,.349,.182,'iron')
        B(X,y,1.33,.212,2.991,.154,k)
        B(X,y+.29,.114,.202,.222,H-.143,k)
        B(X,y+.451,H-.166,.242,2.06,.184,k)
        m.beam((X,y-1.013,1.388),(X,y+.29,3.412),.15,.129,k)
    for h in [1.42,H-.156]:B(x,y+.291,h,w+.43,.235,.228,k)
    for Y,h,r in [(-1.016,1.26,.167),(.611,2.481,.209),(.14,3.326,.129)]:
        R((x-w*.56,y+Y,h),(x+w*.56,y+Y,h),r,'wood' if g==1 else 'steel',24)
        for X in [x-w*.5,x+w*.5]:B(X,y+Y-.024,h-.26,.21,.391,.498,k,.042)
    m.group('Warp and take-up')
    for i in range(53):
        X=x+(i/52-.5)*w*.829
        m.tube([(X,y+.62,2.598),(X,y+.153,3.376),(X,y-.576,1.758),(X,y-1.065,1.48)],.013,'paper',6)
    # Adjacent ends share the same fold profile so there are no gaps in the cloth.
    for j in range(54):
        color=('linen' if g!=3 else ('874641' if (j//6)%2 else 'DDD1B9'))
        def cloth_point(i,t):
            X=x+w*.841*(i/54-.5)
            Y=y-1.243+.021*sin(i*.656)
            return [(X,Y+t,.366+.016*cos(i*.43)),(X,Y+t,1.386),(X,y-1.165+t,1.511),(X,y-.596+t,1.761)]
        m.m.solid([list(pair) for pair in zip(cloth_point(j,0),cloth_point(j+1,0),cloth_point(j+1,.034),cloth_point(j,.034))],color)
        if g==1:
            X=x+w*.841*(j/54-.5)
            m.rod((X,y-1.243,.414),(X,y-1.236,.289+.025*sin(j)),.012,'paper',6)
    for z in [1.758,2.013]:B(x,y-.59,z,w,.125,.091,'board' if g==1 else 'silver')
    m.group('Reed and shuttle',(x,y-.59,1.92))
    B(x-.31,y-.76,1.837,.679,.132,.122,'brass',.063)
    m.group('Feed roll',(x,y-1.076,.357))
    cloth_roll(m,x,y-1.076,.379,.205,w*.916,'paper','X')
    if g==3:
        m.group('Servo and controls')
        B(x,y+.095,3.16,w+.472,.842,.881,'cream',.082)
        B(x,y-.34,3.359,w-.166,.084,.284,'gun')
        for j in range(36):B(x+(j/36-.5)*(w-.26),y-.386,3.415,.027,.018,.164,'steel')
        B(x+w*.48,y-1.307,.104,1,.808,1.92,'galv')
        panel(m,x+w*.48,y-1.627,1.714,.983,.847)
        m.roundpipe([(x-w*.45,y-.26,3.767),(x-w*.596,y-.26,3.767),(x-w*.596,y-.26,1.49)],.073,'black')

def build(m):
    g=m.g;B=m.box;C=m.cyl;R=m.rod
    m.views=[('workshop',(.143,-1,.172),()),('windows',(1,-.42,.16),()),('roof',(.52,-.91,1.42),())]
    if g!=2:roof_materials(g==1)
    pad(m)
    f,H=shed(m,14.812,10.337,0,.36,5.847 if g!=2 else 5.315,2.082 if g==1 else .05 if g==2 else .025,False,.91,False,g!=2)
    if g==2:monitor_roof(m,0,.36,5.316,14.78,10.31,3,1.855)
    if g==1:
        chimney(m,-6.275,.337,7.086,.706,1.728)
        for x in [-4.34,0,4.34]:
            open_wall(m,0,-3.19,x-.591,x+.591,6.419,7.489,'oak',[(x,6.716,.92,.596,3,1)],True)
            for a in (-1,1):B(x+a*.537,-2.189,6.495,.107,1.925,.923,'oak')
            roof(m,x,-2.192,7.409,1.31,2.374,.183,'slate',False,True)
    else:
        m.group("Roof ductwork")
        louvre(m,4.934,3.347,5.86 if g==3 else 6.596,2.489,2.485,1.01)
        if g==3:
            for a in [-1,1]:
                C(a*6.877,f,6.089,.114,.293,'gun')
                C(a*6.877,f,6.372,.113,.29,'teal')
            for j in [-1,1]:
                m.roundpipe([(4.827,2.92+j*.33,6.359),(2.044,2.92+j*.33,6.359),(2.044,2.92+j*.33,5.819)],.131,'gun')
    m.group('Supply bales')
    wool(m,-5.58,-4.814)
    sidewall(m)
    k=['','oak','green','gun'][g]
    if g!=2:loom(m,-.886 if g==1 else -1.994,-2.75,3.868 if g==1 else 4.788,k)
    if g==2:
        for i in range(3):
            powerloom(m,-3.281+i*2.146,-3.95+i*.468,i)
        weaving_shed(m)
    m.group('Stock racks')
    X=-5.195 if g==1 else 4.315
    for i in range(4):
        B(X,-1.155,.31+.903*i,2.323,2.551,.126,'wood' if g==1 else 'gun')
        for j in [-1,1]:
            B(X+j*1.102,-2.357,.112,.111,.124,3.971,k)
            B(X+j*1.102,-.061,.112,.111,.124,3.971,k)
        if g==1:
            for s in range(5):
                x=X+(s-2)*.408
                C(x,-2.174,.434+.903*i,.041,.733,'oak')
                C(x,-2.174,.491+.903*i,.171,.578,m.vary('paper'),18,.134)
                C(x,-2.174,.447+.903*i,.195,.056,'wood')
        else:
            for j in [-1,0,1]:cloth_roll(m,X+j*.69,-1.349,.745+.903*i,.292,2.229,('cloth','blue','navy','paper')[i])
    if g==3:
        rack=m.parts['Stock racks']
        rack.vertices=[(x,y+4.716,z) for x,y,z in rack.vertices]
        spinning_bank(m)
    if g==1:
        for a in [-1,1]:B(4.03+a*1.355,-2.951,.114,.168,.164,3.492,'oak')
        R((2.664,-2.951,3.468),(5.421,-2.951,3.468),.062,'gun')
        for i in range(9):
            x=2.951+i*.251
            m.tube([(x,-2.95,3.48),(x,-2.95,3.306),(x,-3.281,3.179)],.023,'silver')
            garment(m,x,-2.949,3.198,1.207,m.vary("paper"))
        bench(m,4.038,-2.85,.112,2.817,1.061)
        for i in range(4):cloth_roll(m,3.071+i*.645,-2.971,1.347,.284,1.38,'paper')
    else:
        m.group('Tailoring table')
        bench(m,4.218,-4.068,.11,3.728,1.876,1.074,'board' if g==2 else 'silver')
        B(4.202,-4.068,1.191,3.171,1.55,.036,'blue')
        for j in range(5):cloth_roll(m,2.957+j*.633,-4.061,.59,.277,1.976,'navy' if j%2 else 'cream')
        for j in range(2):B(3.121+j*1.269,-4.07,1.239,.723,1.194,.018,'paper')
        if g==3:
            for a in [-1,1]:
                B(4.21,-4.061+.871*a,1.182,3.698,.089,.086,'gun')
                B(4.785,-4.061+.871*a,1.194,.147,.132,.48,'yellow')
            m.group('Cutting carriage',(4.785,-4.061,1.699))
            B(4.785,-4.061,1.609,.173,1.923,.191,'steel')
            B(4.785,-4.291,1.306,.344,.303,.612,'cream',.031)
            B(4.785,-4.291,1.253,.138,.13,.151,'gun')
            for label in ['Tailoring table','Cutting carriage']:
                part=m.parts[label]
                part.vertices=[(x,y+3.136,z) for x,y,z in part.vertices]
            m.pivots['Cutting carriage']=(4.785,-.925,1.699)
            m.group('Clean enclosure')
            for x in (2.43,6.01):B(x,-4.939,.114,.14,.15,3.136,'cream')
            B(4.223,-3.624,3.18,3.939,2.942,.102,'clear')
            for a in [-1,1]:B(4.223+a*1.877,-3.624,3.144,.163,2.942,.182,'cream')
            B(4.223,-4.959,1.183,3.603,.048,1.97,'clear')
            B(6.018,-3.59,1.183,.045,2.552,1.97,'clear')
            B(4.223,-4.964,1.162,3.612,.091,.163,'cream')
            B(4.255,-4.946,1.173,.073,.101,1.98,'steel')
            m.lamp(5.43,-4.285,2.912,86,'cool')
            B(4.223,-4.932,2.983,3.579,.093,.053,'cool')
    if g==3:finishing(m)
    if g<3:
        m.group('Line shaft')
        R((-6,-3.076,3.822),(6,-3.076,3.822),.091,'gun')
        for x in (-4.701,-2.864,1.019,4.986):
            B(x,-3.076,3.715,.144,.174,1.91,k)
            R((x-.142,-3.076,3.822),(x+.142,-3.076,3.822),.219,'brass')
        X=-5.371 if g==2 else -3.12
        m.group('Flywheel',(X,-3.13,1.59))
        wheel(m,X,-3.13,1.59,1.363 if g==2 else 1.034,'gun' if g==2 else 'wood','Y')
        if g==2:
            m.group('Drive motor')
            motor(m,-3.68,-3.433,3.291,1.238,'steel')
            for x in [-4.381,-3.039]:R((x,-3.433,3.882),(x+.069,-3.433,3.882),.566,'silver',28)
            B(-3.68,-3.346,3.198,1.895,1.319,.125,'iron')
            for a in [-1,1]:B(-3.68+a*.832,-3.094,3.192,.079,.087,2.121,'gun')
            m.roundpipe([(-4.214,-3.074,3.912),(-4.214,-3.074,4.928),(-6.859,-3.074,4.928),(-6.859,-3.074,1.282)],.047,'black')
        m.group('Drive belt')
        belt(m,X,-3.197,1.59,X,3.82,.747,.287)
    m.group('Inspection lights')
    for x in [-1.272,3.77]:
        R((x,f,4.958),(x,f,3.92),.034,'gun')
        m.lamp(x,f,3.692,188,'cool' if g>2 else 'lamp')
    if g<3:
        wall(m,7.121,.36,.104,9.834,.53,'stone',True)
        for x in [-6.83,6.83]:wall(m,x,-4.564,.103,.831,.59,'stone')
        for x in [-2.013,1.855]:
            R((x,-4.011,4.917),(x,-4.011,3.141),.035,'gun')
            m.lamp(x,-4.011,2.906,119)
            C(x,-4.011,3.034,.292,.138,"brass" if g==1 else "gun",24,.101)
    if g==1:
        detailing(m)
        louvre(m,2.73,1.954,7.18,3.13,1.49,1.126)
        for x in [1.689,3.651]:flue(m,x,1.932,8.318,.148,.347)
    if g==3:
        m.group('Roof ductwork')
        for i in range(2):
            B(1.893+i*1.164,3.329,5.885,1.132,1.789,1.32,'galv')
            for j in range(9):B(1.898+i*1.164,2.418,6.683+j*.042,.767,.054,.023,'iron')
        m.group('Cable guides')
        for i in range(25):
            a=pi*i/24
            m.rot(-1.964-.954*cos(a),-3.079,4.143+.571*sin(a),.148,.292,.15,'rubber' if i%2 else 'gun',(0,a-pi/2,0))
        B(1.957,-2.308,.189,.139,1.11,2.83,'yellow')
        for z in [.981,1.875,2.614]:B(1.957,-2.308,z,.153,1.072,.38,'gun')

def wool(m,x,y):
    # Compressed fleeces bulge between lashings and sit clear of the floor.
    B=m.box
    for a in [-1,0,1]:B(x+.649*a,y,.103,.131,1.109,.147,'old')
    for j in range(6):B(x,y+(j-2.5)*.184,.248,1.612,.161,.072,'wood')
    for j in range(1 if m.g==2 else 2):
        Z=.811+j*.925
        B(x,y,Z-.474,1.429,1.029,.927,'paper',.116)
        for a in [-1,1]:
            for i in range(5):
                X=x+(i-2)*.284
                m.oval(X,y+a*.465,Z,.189,.15,m.rand.uniform(.466,.518),m.vary('E0CFAB'),10)
            for i in range(3):
                m.oval(x+a*.655,y+(i-1)*.315,Z,.153,.184,.469,m.vary('cloth'),10)
        for a in [-1,0,1]:
            X=x+.539*a
            for b in [-1,1]:
                B(X,y+b*.597,Z-.46,.047,.044,.94,'old')
                B(X,y,Z+b*.459,.047,1.203,.038,'old')
        B(x,y-.611,Z,.362,.023,.172,'paper')

def garment(m,x,y,z,h,k):
    m.tube([(x,y-.244,z-.048),(x,y,z+.076),(x,y+.244,z-.048)],.019,'oak')
    rings=[]
    for t,r in [(0,.348),(.13,.31),(.62,.307),(.91,.39),(1,.145)]:
        rings.append([(x+.089*cos(i*tau/16)+.018*cos(i*1.58),y+r*sin(i*tau/16),z-h+t*h+.022*sin(i*1.32)*(1-t)) for i in range(16)])
    m.m.solid(rings,k)
    for a in [-1,1]:
        m.rod((x,y+.273*a,z-.141),(x,y+.481*a,z-.538),.113,k,10,.069)

def sidewall(m):
    B=m.box;R=m.rod;g=m.g
    m.group('Mill lights and side entrance')
    bays=[]
    for y in [-2.34,.523,3.478]:
        if g==1:
            for bottom in ([3.12] if y<0 else [.671,3.12]):
                bays.append((y,bottom,1.559,2.071,4,3))
                spring=bottom+1.436
                for j in range(13):
                    a=pi*(j+.5)/13
                    m.rot(7.108,y+.838*cos(a),spring+.838*sin(a),.226,.214,.194,m.vary('brick'),(a,0,0))
                    m.rot(6.987,y+.72*cos(a),spring+.72*sin(a),.089,.078,.188,'gun',(a,0,0))
                for j in range(22):
                    dy=.069*(j-10.5)
                    dz=sqrt(max(0,.735**2-dy**2))
                    B(7.028,y+dy,spring+dz,.189,.071,.754-dz,'brick')
        else:
            bays.append((y,2.961 if g==2 else 3.431,2.44,1.57 if g==2 else 1.386,5,3))
    open_wall(m,1,7.021,-4.528,5.248,.1,5.315 if g==2 else 5.847,'cream' if g==3 else 'brick',bays)
    for u in [-3.901,-.913,2.012,4.917]:
        B(7.151,u,.119,.249,.241,5.058 if g==2 else 5.682,'brick' if g<3 else 'silver')
        B(7.151,u,.119,.316,.339,.569,'stone')
    B(7.165,-2.434,.107,.198,1.771,2.497,'iron')
    B(7.277,-2.434,.147,.079,1.62,2.335,'green' if g<3 else 'steel')
    for j in range(6):B(7.328,-2.429,.327+.061*j,.056,1.121,.029,'gun')
    B(7.364,-1.927,1.021,.077,.203,.046,'brass')
    m.rot(7.573,-2.442,2.716,.834,2.074,.097,'steel',(0,.279,0))
    for j in range(8):m.rot(7.563,-3.409+.275*j,2.777,.837,.034,.026,'galv',(0,.279,0))
    for v in [-3.32,-1.598]:
        m.beam((7.209,v,2.109),(7.919,v,2.577),.057,.066,'gun')
    m.lamp(7.478,-3.508,2.017,31)
    B(7.312,-3.508,2.214,.367,.081,.081,'iron')
    for a in [-1,1]:
        X=6.891*a
        for j in range(31 if g==2 else 35):
            if g<3:B(X,-4.691,.675+j*.14,.497,.187,.132,m.vary('brick'))
        B(X,-4.682,.108,.566,.44,.588,'stone' if g<3 else 'concrete',.028)
        B(X,-4.682,5.109 if g==2 else 5.626,.58,.432,.124,'stone' if g<3 else 'silver')

def detailing(m):
    R=m.rod;B=m.box
    m.group('Dobby levers and heddles')
    for a in (-1,1):
        X=-.886+a*1.846
        B(X,-3.573,.154,.14,.191,2.741,'wood')
        m.beam((X,-4.123,.271),(X,-3.604,1.684),.094,.162,'oak')
        for h in [.542,1.278,1.831,2.574]:
            R((X,-3.771,h),(X,-3.636,h),.063,'brass')
        wheel(m,X+a*.252,-3.743,1.292,.423,'oak','X')
        R((X,-3.74,1.292),(X+a*.379,-3.74,1.292),.059,'brass')
    for z in [1.839,2.68,2.851]:B(-.886,-3.458,z,3.883,.113,.091,'pine')
    for j in range(55):
        X=-2.481+j*.059
        R((X,-3.464,1.91),(X,-3.464,2.69),.009,'brass',5)

    for X in [-2.193,-.352,.483]:
        R((X,-3.076,3.841),(X,-3.462,2.883),.022,'old')
        m.ring(X,-3.076,3.822,.213,.042,'brass','X')
    for j in range(5):
        X=-6.014+j*.408
        m.tube([(X,-2.18,3.845),(X,-2.194,4.349),(-2.013+j*.263,-2.534,4.349),(-1.349+j*.23,-2.078,2.543)],.012,'cloth',6)
    R((-6.378,-2.194,4.355),(-3.873,-2.194,4.355),.049,'iron')
    for x in [-6.284,-4.008]:B(x,-2.201,3.975,.083,.088,.412,'wood')
    m.group('Dormer flashing and masonry')
    for X in [-4.34,0,4.34]:
        for y in [-3.185,-2.479,-1.834]:
            B(X,y,7.329,1.129,.099,.103,'oak')
        B(X,-3.225,6.593,1.194,.162,.064,'stone')
        for a in (-1,1):B(X+a*.568,-3.225,6.593,.077,.151,.762,'wood')
    for i in range(2):
        B(-6.275,.337,8.47+i*.175,.92,.92,.089,'brick')
    m.cyl(-6.275,.337,8.947,.312,.041,'iron')
    for X in [-6.415,6.472]:
        for Y in [-4.38,-.26,4.98]:
            B(X,Y,.106,.181,.22,5.706,'oak')

def powerloom(m,x,y,index):
    B=m.box;R=m.rod
    m.group('Power loom '+str(index+1))
    length=5.42
    for a in [-1,1]:
        X=x+.751*a
        B(X,y+length/2,.606,.16,length,.659,'green',.061)
        B(X,y+length/2,1.96,.139,length,.174,'green')
        for j in range(4):
            Y=y+.18+j*1.666
            B(X,Y,.108,.2,.289,2.263,'green',.044)
            B(X,Y,.105,.373,.531,.172,'iron')
            R((X,Y,1.92),(X,Y,2.495),.058,'steel')
            m.cyl(X,Y,2.47,.113,.086,'brass',12)
            m.beam((X,Y,.966),(X,Y+.66,1.981),.084,.076,'green')
        for z in [.464,1.607]:
            R((X,y-.308,z),(X,y+length,z),.074,'silver')
            R((X,y-.33,z),(X,y-.208,z),.151,'gun')
        B(X,y-.019,.318,.264,.367,1.563,'green',.052)
        for j in range(4):
            R((X+.129*a,y+.36+1.417*j,1.291),(X+.186*a,y+.36+1.417*j,1.291),.227,'gun')
    B(x,y+.028,.387,1.51,.254,.504,'green',.037)
    for j in range(9):B(x+(j-4)*.127,y-.105,.501,.067,.039,.286,'36523A')
    B(x,y+length-.24,1.597,1.691,.354,.53,'green')
    for j in range(32):
        X=x-.567+j*.0366
        m.tube([(X,y+5.265,2.009),(X,y+2.853,2.282),(X,y+.481,1.539)],.012,'cloth',5)
    for j in range(4):
        Y=y+.61+j*.621
        R((x-.82,Y,1.427),(x+.82,Y,1.427),.079,'silver')
        B(x,Y,1.793,1.689,.082,.089,'green')
        for n in range(23):
            X=x-.575+.052*n
            R((X,Y,1.473),(X,Y,1.804),.008,'steel',5)
    m.group('Reed '+str(index+1),(x,y+.394,1.81))
    B(x,y+.394,1.751,1.451,.138,.099,'brass')
    m.group('Cloth take-up '+str(index+1),(x,y-.149,1.172))
    cloth_roll(m,x,y-.149,1.172,.336,1.252,'paper','X')
    m.group('Cloth web')
    m.rot(x,y+.149,1.52,1.185,.764,.036,'paper',(.148,0,0))
    m.group('Loom clutches')
    wheel(m,x+.76,y-.29,1.716,.278,'gun')
    for j in range(8):
        a=j*tau/8
        R((x+.76+.252*cos(a),y-.323,1.716+.252*sin(a)),(x+.76+.252*cos(a),y-.369,1.716+.252*sin(a)),.028,'brass',7)
    m.roundpipe([(x-.68,y+.458,2.051),(x-.68,y+.458,2.798),(x-.68,-3.076,2.798),(x-.68,-3.076,3.829)],.041,'black')

def weaving_shed(m):
    B=m.box;R=m.rod
    m.group('Northlight trusses and piers')
    for i in range(3):
        X=-7.39+i*14.78/3
        for x in ([X] if i<2 else [X,X+14.78/3]):
            for j in range(5):B(x,-4.703,5.104+j*.137,.442,.411,.127,m.vary('brick'))
            B(x,-4.703,5.78,.516,.485,.142,'stone')
            B(x,-4.571,4.734,.195,.267,.47,'gun')
        for j in range(1,8):
            off=j*.574
            H=1.855*min(off/3.399,(4.927-off)/1.527)
            B(X+off,-4.787,5.354,.052,.071,H,'gun')
        B(X+2.784,-4.794,6.036,3.147,.077,.056,'gun')
    B(0,-4.65,4.893,13.263,.183,.181,'silver')
    for X in (-4.617,2.178):
        B(X,-.218,.106,.083,10.734,.015,'straw')
    B(0,-5.411,.106,13.441,.075,.015,'straw')
    for Y in (2.695,4.021):
        flue(m,5.628,Y,7.666,.172,.927)
    louvre(m,4.371,3.259,7.665,1.076,1.361,.894)
    m.group('Garment rail')
    R((2.666,-2.787,3.353),(6.397,-2.787,3.353),.067,'steel')
    for x in [2.68,6.38]:B(x,-2.787,.127,.114,.111,3.356,'gun')
    for i in range(12):
        X=2.973+i*.281
        R((X,-2.787,3.366),(X,-2.787,3.208),.021,'steel')
        garment(m,X,-2.787,3.192,1.256,'navy' if i<6 else 'cloth')
    m.group('Cutting patterns')
    for i in range(7):B(5.51,-4.419,1.26+.042*i,.749,.592,.037,'navy' if i%2 else 'blue')
    for i in range(11):B(3.013+.179*i,-4.919,1.23,.046,.082,.021,'paper')
    R((4.022,-4.38,1.281),(4.719,-3.706,1.281),.032,'silver')
    for d in [-1,1]:m.ring(3.96+.048*d,-4.446-.048*d,1.278,.079,.017,'iron')

def finishing(m):
    B=m.box;R=m.rod;C=m.cyl
    m.views.append(('cutaway',(.56,-1,3.49),('Flat roof panels','Roof trusses','Roof •','Roof filtration','Roof ductwork','Rainwater goods','Inspection lights','Portal and fascia')))
    # Flat membrane roof and modular fascia in place of the corrugated shell.
    m.group('Flat roof panels')
    B(0,.36,5.949,14.014,9.55,.046,'gun')
    flat_seams(m,0,.36,5.995,13.98,9.534)
    for a in (-1,1):
        B(a*7.104,.36,6.014,.212,9.898,.074,'silver')
        B(0,.36+a*4.879,6.014,14.287,.206,.074,'silver')
    for i in range(14):
        X=(i-6.5)*1.018
        B(X,-4.739,4.941,1.011,.297,.929,'cream')
        B(X,-4.897,4.948,1.012,.017,.052,'silver')
    for X in [-6.832,6.832]:
        for i in range(6):B(X,-4.763,.646+i*.777,.468,.289,.764,'cream')
        B(X,-4.871,5.862,.491,.51,.173,'silver')
        C(X,-4.763,6.084,.133,.165,'gun')
        C(X,-4.763,6.228,.126,.299,'teal')
        C(X,-4.763,6.525,.145,.037,'steel')
    m.group('Roof filtration and drives')
    for X in (4.229,5.384):
        flue(m,X,3.71,6.947,.216,1.385)
    for i in range(3):
        X=3.702+i*.844
        B(X,1.063,6.016,.83,1.682,1.691,'galv',.046)
        B(X,.218,6.221,.701,.049,1.252,'steel')
        B(X+.226,.169,6.871,.046,.057,.233,'black')
        B(X-.097,.166,7.081,.171,.052,.148,'yellow')
        for j in range(4):B(X,.186,6.296+.057*j,.47,.036,.026,'gun')
        m.roundpipe([(X,1.105,7.607),(X,1.105,7.942),(X,2.764,7.942),(X,2.764,6.722)],.077,'iron')
    louvre(m,-1.398,2.126,6.015,2.619,2.128,1.322)
    for i in [-1,1]:
        m.roundpipe([(-.34,2.124+.409*i,6.454),(.961,2.124+.409*i,6.454),(.961,2.124+.409*i,7.54),(2.091,2.124+.409*i,7.54),(2.091,3.113,7.54),(2.091,3.113,7.115)],.096,'iron')
    m.group('Jacquard servo and frame')
    for X in [-4.561,.572]:
        B(X,-2.969,.128,.261,.574,4.234,'steel',.041)
        B(X,-3.28,.195,.149,.106,4.097,'silver')
        B(X,-2.969,.121,.467,.791,.22,'iron')
        for z in [1.21,2.411,3.556,4.092]:
            R((X,-3.421,z),(X,-3.277,z),.068,'brass',10)
    B(-1.99,-2.988,4.008,5.312,.548,.402,'galv')
    B(-1.99,-3.287,4.096,4.876,.078,.134,'iron')
    for x in [-3.445,-.485]:
        louvre(m,x,-2.975,4.321,1.105,.949,.742)
        m.roundpipe([(x,-2.775,4.622),(x,-1.376,4.622),(x,-1.376,3.461),(x,-2.613,3.461)],.073,'black')
    for j in range(40):
        X=-3.97+.101*j
        R((X,-3.441,2.011),(X,-3.274,3.167),.009,'paper',5)
    B(-1.994,-3.325,3.101,4.61,.112,.064,'lamp')
    B(.291,-4.493,1.754,.863,.062,.541,'navy')
    for j in range(4):B(.189,-4.535,1.847+j*.102,.523-.064*j,.016,.037,'cool')
    for j in range(5):R((.035+j*.119,-4.535,1.622),(.035+j*.119,-4.454,1.622),.034,'teal' if j<3 else 'red')
    m.group('Roll lift frame')
    for X in [.928,2.171]:
        B(X,-3.916,.21,.092,1.901,.109,'yellow')
        B(X,-3.146,.246,.093,.132,1.493,'yellow')
        B(X,-4.734,.246,.086,.109,.894,'yellow')
        for y in [-3.146,-4.729]:
            R((X-.066,y,.211),(X+.066,y,.211),.116,'rubber',12)
        for z in [.528,1.019]:B(X,-3.916,z,.082,1.695,.085,'yellow')
    m.group('Lift cradle',(1.55,-3.91,.81))
    cloth_roll(m,1.55,-3.914,.789,.46,1.106,'wine','X')
    for X in [1.289,1.849]:
        R((X-.082,-3.914,.789),(X+.082,-3.914,.789),.469,'paper',32)
    m.group('Fine finishing room')
    for X in (2.432,6.01):
        B(X,-2.284,.103,.136,.141,3.129,'cream')
        B(X,-3.619,.106,.118,2.671,1.065,'cream')
    B(4.223,-4.96,.105,3.703,.132,1.058,'cream')
    for X in (3.401,5.124):B(X,-4.923,1.125,.061,.091,2.098,'gun')
    B(4.223,-4.952,2.628,3.711,.091,.057,'gun')
    # Automated cutting behind the glazed sewing nook. Offset blades expose the pattern.
    for X in [3.318,5.24]:
        m.rot(X,-.521,1.287,.636,.749,.023,'navy',(0,0,.09))
        for a in [-1,1]:
            m.rot(X+a*.389,-.336,1.284,.246,.481,.021,'navy',(0,0,a*.513))
    B(4.221,-4.967,1.595,3.582,.047,.178,'navy')
    B(4.224,-4.917,3.091,3.689,.169,.091,'lamp')
    bench(m,4.178,-3.786,.111,3.44,1.333,1.17,'board')
    for X in (3.364,4.874):
        B(X,-3.917,1.271,1.132,.753,.125,'white',.067)
        B(X+.334,-3.929,1.368,.292,.519,.552,'cream',.068)
        B(X,-3.929,1.772,.976,.531,.223,'cream',.053)
        C(X-.334,-3.938,1.493,.087,.299,'silver')
        C(X-.334,-3.938,1.396,.018,.151,'iron')
        R((X+.388,-3.908,1.732),(X+.554,-3.908,1.732),.162,'gun',18)
        for i in range(2):
            C(X+.039+i*.219,-3.941,1.976,.071,.26,'wine' if i else 'navy')
    m.lamp(3.389,-4.151,2.628,78)
    B(3.389,-4.151,2.861,.059,.093,.361,'gun')
    R((2.362,1.15,3.11),(6.493,1.15,3.11),.069,'steel')
    for X in [2.392,6.433]:B(X,1.158,.106,.118,.126,3.08,'silver')
    for j in range(13):
        X=2.724+j*.276
        R((X,1.15,3.113),(X,1.15,2.956),.024,'silver')
        garment(m,X,1.15,2.93,1.16,'paper' if j>5 else 'navy')


def spinning_bank(m):
    # Frame at the back feeds the warp and leaves a transverse service aisle.
    m.group('Spinning and winding')
    B=m.box;C=m.cyl;R=m.rod
    B(-2.642,3.284,.128,6.853,2.191,1.173,'steel',.136)
    B(-2.642,3.284,1.302,6.968,2.207,.159,'cream')
    for j in range(4):
        X=-5.216+j*1.711
        B(X,2.181,.293,1.603,.076,.849,'silver')
        for k in range(6):B(X,2.127,.446+k*.091,.981,.062,.041,'gun')
        B(X,2.056,.979,.492,.052,.058,'teal')
    for i in (-1,1):
        X=-2.643+3.339*i
        B(X,3.433,1.431,.138,1.854,2.126,'cream')
        m.roundpipe([(X,3.922,2.813),(X,4.836,2.813),(X,4.836,.308)],.077,'iron')
    for j in range(12):
        X=-5.469+j*.516
        for y in (2.886,3.719):
            C(X,y,1.457,.188,.064,'steel')
            C(X,y,1.521,.176,.659,m.vary('paper'),16,.143)
            C(X,y,2.18,.069,.183,'gun')
            R((X,y,2.274),(X,3.483,3.216),.017,'linen',6)
    R((-5.98,3.483,3.216),(.753,3.483,3.216),.112,'silver')
    for X in [-5.71,-4.338,-.92,.365]:B(X,2.087,.108,.082,1.041,.013,'straw')
    for Y in [.838,1.875]:B(-2.578,Y,.108,7.643,.063,.013,'straw')
    m.group('Finished roll trolley')
    for X in [-5.96,-4.191]:
        for Y in [-1.165,-.047]:R((X-.071,Y,.254),(X+.071,Y,.254),.141,'rubber',16)
    B(-5.075,-.605,.369,2.013,1.421,.086,'steel')
    for j in [-1,0,1]:cloth_roll(m,-5.074,-.607+.42*j,.683,.208,1.858,'navy' if j==0 else 'wine','X')
