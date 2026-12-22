from envelope import open_wall,roof_materials,mill_skin,flat_seams
from industry import *

def build(m):
    old=m.g==1;B=m.box;C=m.cyl;R=m.rod
    m.views=[('workshop',(.127,-1,.163),()),('windows',(1,-.62,.205),()),('roof',(.52,-.89,1.386),())]
    pad(m)
    roof_materials(old,cool=not old)
    # Catch light along the inner glass without masking the room beyond it.
    for n in material('clear').node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.068
    if old:
        timber_shed(m)
        m.group('Dry fibres')
        for i in range(3):
            B(-4.406,.088,.134+1.193*i,1.787,5.084,.145,'oak')
            for j in range(3):
                bale(m,-4.417,-1.596+j*1.59,.29+1.191*i,1.519,1.456,.963,'straw')
                for offset in (-.41,.41):
                    B(-3.592,-1.596+j*1.59+offset,.296+1.191*i,.066,.073,.957,'old')
        feet(m,-4.413,.065,.113,1.66,4.894,3.891,'wood')
        m.group('Press stand')
        for a in [-1,1]:
            B(.043+2.065*a,-1.294,.109,.314,1.151,3.776,'gun')
            B(.043+2.065*a,-1.294,.116,.536,1.543,.261,'iron')
            B(.043+2.065*a,-1.294,2.919,.355,1.296,.336,'brass')
        B(.043,-1.294,3.127,4.632,1.345,.413,'brass')
        B(.043,-1.294,.214,4.371,1.458,.164,'wood')
        for x in [-.951,1.037]:bale(m,x,-1.342,.382,1.786,1.667,.466,'straw')
        m.group('Screw platen',(.043,-1.294,3.33))
        C(.043,-1.294,3.535,.166,1.516,'gun')
        for i in range(18):C(.043,-1.294,3.536+.079*i,.213,.041,'brass')
        B(.042,-1.294,4.908,2.413,.41,.264,'gun')
        for i in range(2):
            z=1.434+i*1.086
            m.group('Felt roller '+str(i+1),(.043,-1.294,z))
            R((-2.438,-1.294,z),(2.528,-1.294,z),.197,'gun')
            for j in range(32):
                a=tau*j/32
                m.rot(.044,-1.295+.497*sin(a),z+.497*cos(a),3.856,.102,.056,m.vary('wood'),(-a,0,0))
            # Thin straw web wrapped over the central wooden barrel.
            for j in range(49):
                X=-1.552+j*.066
                R((X-.03,-1.294,z),(X+.03,-1.294,z),.549,m.rand.choice(('B48145','C29865','B48851','AB7843')),36)
            for a in [-1,1]:
                for dx in [1.676,1.933]:R((.043+a*(dx-.051),-1.294,z),(.043+a*(dx+.052),-1.294,z),.543,'gun',32)
        m.group('Mat carts')
        for x in [-4.31,1.194]:
            for i in range(6):B(x,-4.426+i*.182,.488,2.22,.177,.087,'board')
            for a in [-1,1]:
                B(x+a*1.031,-3.954,.474,.075,1.078,.448,'old')
                for b in [-1,1]:wheel(m,x+a*.885,-3.954+b*.549,.318,.199,'iron')
    else:
        panel_hall(m)
        m.group('Insulated chamber')
        for a in [-1,1]:wall(m,-2.823+1.666*a,.179,.113,3.817,3.86,'cream',True,trim=False)
        wall(m,-2.823,-1.571,2.96,3.52,.991,'galv',trim=False)
        B(-2.823,-.58,1.08,2.956,.115,1.911,'ember')
        B(-2.823,-1.715,2.883,3.177,.154,.132,'yellow')
        for x in [-2.841,1.055]:
            for a in [-1,1]:
                B(x+a*1.31,-1.039,.802,.104,6.476,.284,'silver')
                for y in [-3.973,-1.16,1.931]:B(x+a*1.31,y,.104,.136,.147,.751,'gun')
                rail(m,(x+a*1.345,-4.08,.118),(x+a*1.345,-1.862,.118))
            for j in range(18):
                y=-4.262+j*.337
                R((x-1.329,y,.975),(x+1.329,y,.975),.136,'silver' if j%2==0 else 'steel',24)
                for sign in (-1,1):
                    X=x+1.183*sign
                    R((X-.047,y,.975),(X+.047,y,.975),.146,'gun',16)
        for i in range(3):
            m.group('Wool roll '+str(i),(-2.825,-3.038+i*1.317,1.736))
            cloth_roll(m,-2.825,-3.038+i*1.317,1.736,.624,2.264,'mineralwool','X')
        m.group('Insulated chamber')
        for i in range(8):B(1.056,-1.808,1.119+i*.124,2.218,3.288,.119,'silicamat',.022)
        panel(m,-.953,-3.885,1.118,.712,.829)
        B(-.944,-3.782,.108,.192,.161,1.373,'gun')
        m.group('Panel cutter',(1.086,.262,1.858))
        B(1.082,.264,2.374,2.896,.319,.254,'yellow')
        B(1.084,.267,2.147,2.538,.043,.227,'silver')
        m.group('Cutter supports')
        for a in [-1,1]:B(1.082+a*1.39,.254,.115,.131,.301,2.37,'gun')
    m.group('Cyclone and duct')
    feet(m,5.331,.123,.104,1.934,1.929,3.249)
    C(5.332,.126,.138,.306,1.107,'iron')
    C(5.332,.126,1.196,.285,2.156,'steel',32,.998)
    tank(m,5.332,.126,3.341,.996,1.201,'galv',.263)
    if old:
        m.roundpipe([(3.215,.126,3.654),(4.285,.126,3.654),(4.285,.126,5.435),(5.332,.126,5.435),(5.332,.126,4.782)],.228)
    else:
        m.roundpipe([(3.41,-1.722,4.125),(4.62,-1.722,4.125),(4.62,.126,5.405),(5.332,.126,5.405),(5.332,.126,4.772)],.326,'silver',.68)
        flange(m,4.013,-1.722,4.125,.34,'X')
        B(3.91,-1.722,3.564,.14,1.14,1.12,'gun')
        flange(m,5.074,.126,5.405,.326,'X')
    if old:
        for x in [4.655,4.986]:flange(m,x,.126,5.435,.228,'X')
    for a in [-1,1]:m.beam((5.331+a*.96,-.828,.155),(5.331-a*.96,-.828,3.348),.079,.114,'gun')
    if old:
        for x in [-2.884,1.568]:
            C(x,-2.317,3.601,.038,1.533,'gun')
            m.lamp(x,-2.317,3.391,171)
    m.group('Collector frame')
    for a in [-1,1]:
        B(5.331+a*.97,.126,3.259,.172,2.121,.173,'gun')
        B(5.331,.126+a*.97,3.259,2.121,.172,.173,'gun')
        for b in [-1,1]:B(5.331+a*.97,.126+.97*b,.11,.418,.427,.258,'concrete')
    if old:
        m.group('Loose fibres')
        for j in range(712):
            X=m.rand.uniform(-5.161,-3.682);Y=m.rand.uniform(-2.414,-2.271);Z=.316+m.rand.random()*3.26
            R((X,Y,Z),(X+m.rand.uniform(-.212,.21),Y-.083,Z+m.rand.uniform(.046,.259)),.013,m.vary('grain' if j%3 else 'cloth'),4)
        for i in range(180):
            X=m.rand.uniform(-1.813,1.873);Y=m.rand.uniform(-2.267,-2.163);Z=.397+m.rand.random()*.423
            R((X,Y,Z),(X+.112,Y-.073,Z+.046),.016,m.vary('paper'),5)
    else:
        m.group('Machine guards')
        for x in [-4.229,-1.417,2.38]:
            for i in range(16):C(x,-4.048+.146*i,.191,.014,1.328,'yellow',5)
            for i in range(9):R((x,-4.086,.377+i*.149),(x,-1.887,.377+i*.149),.02,'yellow',6)
        for x in [-4.258,-1.467,2.382]:
            B(x,-2.968,.171,.082,.078,1.577,'yellow')
            B(x,-2.968,1.623,.082,2.294,.079,'yellow')
            B(x,-2.068,3.953,.095,2.08,.082,'cool')
            C(x,-2.068,4.033,.028,1.551,'gun')
        B(-2.834,-1.741,2.755,3.084,.119,.112,'ember')
        for a in [-1,1]:B(-2.82+a*1.51,-1.728,1.11,.113,.12,1.706,'ember')
    collector(m)
    if old:press_finish(m)
    else:line_finish(m)
    # Move the complete collection frame toward the rear jamb to expose the
    # inspection windows. Keep a flanged duct aligned with the service bay.
    offset=.372 if old else 2.706
    for title in ('Cyclone and duct','Collector frame','Cyclone access and collection bin'):
        part=m.parts[title]
        part.vertices=[Vector(v)+Vector((0,offset,0)) for v in part.vertices]

def timber_shed(m):
    B=m.box;R=m.rod
    def slates(*args):mill_skin(*args,lights=False)
    longroof(m,-1.027,.639,9.847,7.327,4.415,2.491,'slate',True,False,skin=slates)
    m.group('Stone plinth and boarded gables')
    for a in (-1,1):
        x=-1.027+a*4.677
        wall(m,x,.638,.11,6.79,1.068,'stone',True)
        open_wall(m,a,x,-2.757,4.033,1.174,4.352,'wood',
                  [(-1.29,2.037,1.713,1.602,4,3),(2.351,2.037,1.974,1.602,4,3)],True)
        for y in (-2.719,.639,3.993):
            B(x,y,1.156,.252,.196,3.223,'oak')
            B(x,y,.107,.351,.375,1.157,'rock',.025)
        for h in (1.091,1.785,3.844):
            B(x,.638,h,.261,6.932,.108,'wood' if h>1.5 else 'stone')
        for y in (-2.75,.639,3.968):
            R((x+a*.064,y,1.537),(x+a*.182,y,1.537),.034,'iron',8)
    wall(m,-1.024,4.083,.11,9.308,4.211,'wood')
    # A timber ridge ventilator with side louvers, lead apron and cap.
    m.group('Ridge lantern')
    B(-1.027,1.891,6.524,1.613,1.674,1.026,'oak')
    for a in (-1,1):
        B(-1.027+a*.807,1.891,6.913,.038,1.441,.546,'black')
        for i in range(5):
            m.rot(-1.027+a*.834,1.891,6.981+.102*i,.111,1.451,.047,'wood',(0,.41*a,0))
        m.rot(-1.027+a*.45,1.891,7.677,.994,1.945,.106,'slate',(0,a*.311,0))
        m.rot(-1.027+a*.833,1.891,6.623,.317,1.842,.064,'steel',(0,a*.468,0))
        for i in range(5):
            B(-1.027+a*(i+.5)*.162,1.891,7.528,.16,1.68,.271-i*.051,'wood')
    R((-1.027,.92,7.839),(-1.027,2.864,7.839),.069,'gun')
    m.group('Truss straps and king post')
    for x,z in [(-5.607,4.232),(-3.55,4.232),(-1.027,4.232),(1.51,4.232),(3.576,4.232),(-1.027,6.585)]:
        B(x,-2.657,z-.173,.389,.063,.361,'gun')
        for sign in (-1,1):
            for h in (-.104,.104):R((x+sign*.11,-2.678,z+h),(x+sign*.11,-2.719,z+h),.033,'galv',8)
    for a in (-1,1):
        x=-1.027+a*4.626
        B(x,-2.76,1.029,.216,.33,3.224,'wood')
        B(x,-2.76,.106,.431,.463,.935,'rock',.025)
        for z in (.173,.91,1.124,3.433,4.043):B(x,-2.76,z,.45 if z<1 else .269,.471 if z<1 else .363,.071,'gun')
        m.beam((x,-2.771,3.035),(x-1.509*a,-2.771,4.284),.167,.178,'wood')
        m.roundpipe([(x+a*.279,-2.963,4.343),(x+a*.279,-2.963,4.013),(x+a*.171,-2.963,3.839),(x+a*.171,-2.963,.481),(x+a*.171,-3.267,.244)],.059,'galv')
        for z in (.621,2.544,3.695):m.cyl(x+a*.171,-2.963,z,.077,.059,'iron')
    louvre(m,-5.957,-2.847,1.673,.61,.644,1.212)
    for i in range(2):B(-5.773,-2.917,1.704+.973*i,.564,.128,.091,'steel')

def panel_hall(m):
    B=m.box;R=m.rod
    m.group('Standing seam wall panels')
    x=-1.1;f=-3.184;back=4.036
    wall(m,x,back,.108,10.119,5.488,'zincpanel',trim=False)
    for a in (-1,1):
        X=x+a*5.021
        # Narrow inspection lights leave the forward duct penetration clear.
        bays=[(-1.422 if a>0 else 1.472,3.159,2.588,1.421,5,2)]
        if a<0:bays.append((-1.422,3.159,2.588,1.421,5,2))
        open_wall(m,a,X,f,back,.108,5.604,'zincpanel',bays)
        for j in range(31):
            y=f+.24*j
            B(X+a*.086,y,.232,.059,.028,2.806,'zincseam')
            B(X+a*.086,y,4.733,.059,.028,.857,'zincseam')
        for j in range(31):
            y=f+.24*j
            if (a<0 and .088<y<2.87) or -2.77<y<-.077:continue
            B(X+a*.086,y,3.031,.059,.028,1.742,'zincseam')
        for h in (.117,3.012,4.723):
            B(X,.415,h,.269,7.281,.149,'steel' if h>.5 else 'rock')
        for y in (f,back):
            B(X,y,.11,.288,.314,5.559,'steel')
            B(X,y,.106,.388,.436,.433,'concrete')
        B(x+a*4.633,f,.108,.951,.235,4.551,'zincpanel')
        B(x+a*4.157,f,.11,.207,.391,4.755,'steel')
        B(x+a*4.157,f,.108,.298,.449,.382,'concrete')
        m.roundpipe([(X,back+.199,5.733),(X+a*.19,back+.199,5.512),(X+a*.19,back+.199,.429),(X+a*.19,back+.45,.269)],.085,'galv')
    B(x,f,4.607,10.179,.224,1.068,'zincpanel')
    for i in range(45):B(x-4.998+i*.227,f-.112,4.662,.027,.055,.913,'zincfold')
    B(x,f-.089,4.528,8.459,.218,.149,'steel')
    for a in (-1,1):
        for j in range(5):
            B(x+a*(4.252+j*.201),f-.135,.358,.028,.041,4.183,'zincseam')
    for X in (.647,1.263,1.879):
        R((X,f-.105,5.048),(X,f-.255,5.048),.158,'iron',24)
        R((X,f-.251,5.048),(X,f-.285,5.048),.098,'teal',24)
    for z,y in ((.686,-1.997),(4.838,3.377)):
        B(4.043,y,z,.081,1.156,.694,'gun')
        for j in range(7):m.rot(4.113,y,z+.074+j*.089,.117,1.06,.038,'steel',(0,.289,0))
    louvre(m,-6.117,-3.462,2.616,.865,.646,1.124)
    m.group('Sealed roof membrane')
    B(x,.431,5.553,10.556,7.747,.172,'gun')
    flat_seams(m,x,.431,5.725,10.212,7.369)
    for a in (-1,1):
        for z,t,k in ((5.673,.375,'zincseam'),(6.048,.071,'steel')):
            B(x+5.169*a,.431,z,.198,7.74,t,k)
            B(x,.431+3.766*a,z,10.442,.203,t,k)
    louvre(m,1.825,2.41,5.748,1.719,1.38,.911)
    B(-3.268,2.244,5.74,2.871,1.892,.917,'galv')
    for X in (-3.936,-2.585):
        flue(m,X,2.244,6.416,.121,1.007)
        B(X,1.291,5.829,1.167,.073,.714,'steel')
        for i in (-1,1):
            R((X+i*.488,1.241,6.43),(X+i*.488,1.226,6.43),.028,'gun')
        m.cyl(X,2.244,6.656,.212,.127,'silver')
        m.roundpipe([(X,1.233,6.216),(X,.28,6.216),(X,.28,5.722)],.107)
        m.cyl(X,.28,5.742,.214,.136,'gun')
        flange(m,X,.92,6.216,.107)
    for dx in (-.19,.19):
        m.roundpipe([(-1.888,2.28+dx,6.134),(.471,2.28+dx,6.134),(.471,.105+dx,6.134),(.471,.105+dx,5.729)],.069,'silver')
        m.cyl(.471,.105+dx,5.747,.12,.086,'gun')
    for y in (-3.247,4.079):
        for i in range(10):
            B(-5.611+i*1.003,y,6.109,.028,.204,.021,'gun')
    for x0 in (-6.26,4.071):
        for i in range(7):B(x0,-2.613+i*.997,6.11,.21,.033,.021,'gun')
    for X in (-4.895,-1.415):
        for y in (1.65,2.837):B(X,y,5.734,.413,.311,.087,'steel')

def collector(m):
    B=m.box;R=m.rod
    m.group('Cyclone access and collection bin')
    for a in (-1,1):
        for b in (-1,1):
            x=5.331+a*.97;y=.126+b*.97
            B(x,y,.337,.245,.243,.122,'gun')
            for z in (.47,3.131):R((x,y-.04,z),(x,y-.095,z),.034,'silver',8)
        for b in (-1,1):
            m.beam((5.331+a*.97,.126+b*.97,2.38),(5.331+a*.97,.126+b*.18,3.29),.077,.084,'steel')
    for z in (.19,1.03,1.30):m.cyl(5.332,.126,z,.39,.088,'galv')
    m.cyl(5.332,.126,.185,.481,.853,'gun')
    for z in (.232,.972):m.cyl(5.332,.126,z,.496,.057,'iron')
    B(5.332,-.365,.497,.383,.04,.28,'steel')
    for j in range(5):
        h=1.474+j*.395
        m.cyl(5.332,.126,h,.305+(h-1.196)*.331,.036,'galv',32)
    flange(m,5.332,.126,4.782,.231 if m.g==1 else .32,'Z')
    if m.g==1:
        flange(m,4.285,.126,4.591,.226,'Z')
        R((3.767,.126,3.647),(3.767,.126,4.36),.087,'steel')

def press_finish(m):
    R=m.rod;B=m.box
    m.group('Roller bearings and ironwork')
    for a in (-1,1):
        X=.043+a*2.065
        for z in (1.434,2.52):
            B(X,-1.94,z-.247,.383,.211,.493,'steel',.019)
            R((X,-2.021,z),(X,-2.107,z),.137,'gun',24)
            R((X,-2.103,z),(X,-2.129,z),.067,'brass',8)
            for i in (-1,1):R((X,-2.012,z+.19*i),(X,-2.081,z+.19*i),.035,'silver',8)
        for z in (.347,1.014,1.894,2.873,3.462):
            B(X,-1.309,z,.433,1.375,.094,'steel')
        for s in (-1,1):
            m.cyl(X+.12*s,-1.83,3.498,.074,.214,'iron',8)
            m.cyl(X+.12*s,-1.83,3.662,.099,.066,'steel',6)
        m.cyl(X,-1.294,3.55,.125,.401,'steel')
        m.cyl(X,-1.294,3.87,.16,.082,'brass')
    B(.043,-2.018,3.198,3.739,.12,.246,'old')
    B(.043,-2.092,3.225,3.549,.049,.188,'brass')
    for i in range(10):R((-1.594+.364*i,-2.109,3.317),(-1.594+.364*i,-2.156,3.317),.042,'iron',8)
    for z in (3.551,3.728):m.cyl(.043,-1.294,z,.329,.111,'brass',16)
    for i in range(2):
        z=1.434+i*1.086
        m.group('Felt roller '+str(i+1))
        for j in range(21):
            X=-1.454+.15*j
            R((X-.006,-1.294,z),(X+.006,-1.294,z),.555,'old',32)
        for a in (-1,1):
            for j in range(12):
                t=tau*j/12
                R((.043+a*1.676,-1.294+.535*cos(t),z+.535*sin(t)),(.043+a*1.676,-1.294+.566*cos(t),z+.566*sin(t)),.025,'silver',8)
    m.group('Tied mat packs and trolley hardware')
    for x in (-.951,1.037):
        for j in range(5):B(x,-2.185,.419+j*.097,1.743,.029,.014,'oak')
        for a in (-1,1):B(x+a*.574,-2.197,.389,.051,.081,.47,'old')
    for x in (-4.31,1.194):
        for a in (-1,1):
            y=-3.954+a*.487
            B(x,y,.378,2.24,.119,.121,'oak')
            R((x-.935,y,.321),(x+.935,y,.321),.046,'iron')
            for b in (-1,1):
                X=x+b*.885
                B(X,y,.303,.115,.112,.186,'gun')
                B(X,-3.983,.572,.049,1.078,.009,'iron')
                B(x+b*1.041,y,.48,.092,.124,.49,'iron')
                for h in (.546,.852):
                    R((x+b*1.041,y-.05,h),(x+b*1.041,y-.087,h),.026,'silver',8)
    for j in range(3):
        for side in (-1,1):
            B(-4.414+side*.476,-2.406,.294+j*1.19,.054,.079,1.02,'old')
        B(-4.41,-2.426,.16+j*1.19,1.754,.149,.12,'wood')
    # Short, variably oriented stems break up the round edges of pressed bales.
    for i in range(380):
        y=m.rand.uniform(-2.27,2.21)
        h=.31+1.19*m.rand.randrange(3)+m.rand.uniform(.01,.906)
        R((-3.684,y,h),(-3.619,y+m.rand.uniform(-.19,.19),h+.082),.012,m.vary('straw'),5)
    for i in range(120):
        x=m.rand.uniform(-5.45,-.59);y=m.rand.uniform(-3.386,-2.473)
        m.rot(x,y,.119,.177,.023,.016,m.vary('straw'),(0,0,i))
    m.group('Masonry quoins')
    for X in (-5.653,3.599):
        for i in range(4):
            B(X,-2.753,.116+i*.251,.439 if i%2 else .473,.482,.238,m.vary('stone'),.021)
    # Bonded infill between the dressed stones of the footing.
    for a in (-1,1):
        x=-1.027+a*4.677
        for y in (-1.026,2.312):
            for row in range(5):
                left=y-1.479
                while left<y+1.47:
                    width=min(y+1.479-left,.231 if row%2 and left==y-1.479 else .457)
                    if width>.028:
                        B(x+a*.117,left+width/2,.325+row*.149,.051,width-.015,.136,m.rand.choice(('856452','957264','896350','977565','876650')),.012)
                    left+=width
        for y in (-2.71,.639,3.991):
            for h in (.302,.644,.976):
                B(x+a*.117,y,h-.141,.139,.435,.278,m.vary('stone'),.026)
    for i in range(26):
        x=-5.4+i*.346
        for h in (4.184,4.308):
            R((x,-2.672,h),(x,-2.711,h),.017,'iron',6)

def line_finish(m):
    B=m.box;R=m.rod
    m.group('Refractory throat and furnace hood')
    # Staggered firebrick courses visible behind the insulated jacket.
    for a in (-1,1):
        X=-2.823+a*1.413
        for i in range(11):
            for j in range(4):
                B(X,-1.722+(j+.5)*.341,1.048+i*.165,.182,.332,.154,m.vary('clay' if i%3 else 'board'),.012)
        B(X+a*.174,-1.854,1.054,.218,.276,2.266,'galv',.037)
        for h in (1.109,2.462,3.075):B(X+a*.174,-1.857,h,.264,.311,.119,'gun')
    for i in range(9):B(-4.171+.338*i,-1.855,2.761,.326,.28,.246,m.vary('board'),.015)
    B(-2.827,-1.789,3.032,3.532,.375,.792,'silver',.052)
    for i in range(5):
        B(-4.176+i*.672,-1.986,3.084,.651,.048,.672,'galv',.021)
        for j in (-1,1):
            R((-4.176+i*.672+j*.246,-1.998,3.664),(-4.176+i*.672+j*.246,-2.034,3.664),.031,'steel',8)
    B(-2.823,-.371,3.901,3.548,2.547,.154,'steel')
    B(-2.823,-.55,4.017,2.113,1.668,.612,'galv',.079,.756)
    for x in (-3.244,-2.434):
        m.cyl(x,-.541,4.622,.231,1.013,'steel',24)
        flange(m,x,-.541,4.78,.196,'Z')
    for x in (-4.983,2.789):
        for z in (2.072,3.741):
            B(x,-1.575,z,.102,2.966,.108,'steel')
            B(x,-1.575,z-.047,.073,2.781,.051,'cool')
            for y in (-.298,-2.827):m.cyl(x,y,z+.095,.024,5.532-z,'gun')
    m.group('Guard posts and roller tracks')
    for x in (-2.841,1.055):
        for a in (-1,1):
            X=x+a*1.348
            for y in (-4.177,-1.807):
                B(X,y,.115,.087,.09,1.584,'yellow')
                B(X,y,.108,.198,.219,.087,'gun')
            B(X,-2.989,.245,.081,2.443,.085,'yellow')
            for j in range(9):
                y=-4.262+j*.337
                R((X-.102,y,.975),(X+.102,y,.975),.063,'gun',8)
            B(X,-4.687,.107,.083,.419,.009,'yellow')
        B(x,-4.861,.106,2.768,.087,.008,'yellow')
    for x in (2.859,-4.941):
        for j in range(9):B(x,-4.336+.437*j,.107,.111,.302,.009,'yellow')
    for i in range(3):
        m.group('Wool roll '+str(i))
        y=-3.038+i*1.317
        for a in (-1,1):
            x=-2.825+a*1.143
            pts=[]
            for j in range(146):
                t=j*tau/34
                r=.144+.481*j/145
                pts.append((x,y+r*cos(t),1.736+r*sin(t)))
            m.tube(pts,.014,'A37943',6)
            R((x-.027,y,1.736),(x+.027,y,1.736),.137,'old',24)
        if i==0:
            for x0 in (-3.587,-2.06):
                m.ring(x0,y,1.736,.623,.024,'linen','X',56)
        for j in range(630):
            t=m.rand.uniform(0,pi*1.18);x=m.rand.uniform(-3.912,-1.793)
            yy=y-.624*cos(t);z=1.736+.624*sin(t)
            R((x,yy,z),(x+m.rand.uniform(-.071,.071),yy+.049*sin(t),z+.049*cos(t)),.009,m.rand.choice(('D5B676','C8AC69','EBCD90')),4)
    m.group('Board stack and transfer')
    for j in range(8):
        B(1.056,-3.456,1.134+j*.124,2.202,.018,.011,'C5C1B4')
    for j in range(6):
        B(1.036,.753,1.119+j*.124,2.218,1.541,.119,'silicamat',.016)
    for a in (-1,1):
        x=1.086+a*1.391
        m.cyl(x,.254,2.615,.097,.682,'silver')
        B(x,.254,2.534,.227,.386,.19,'steel')
        m.roundpipe([(x,.254,3.218),(x,.729,3.218),(x,.729,1.069)],.051,'gun')
    B(1.083,.254,3.118,3.056,.42,.253,'galv')
    for x in (-.82,-.648,-.476):
        R((x,-4.024,1.319),(x,-4.085,1.319),.041,'gun')
    m.roundpipe([(-.97,-3.839,.365),(-.97,-3.201,.365),(-.678,-3.201,.365),(-.678,-1.78,.365)],.043,'iron')
