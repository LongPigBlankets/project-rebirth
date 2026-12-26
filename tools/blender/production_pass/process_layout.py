"""Physical process yards. The shoulder around an odd metre pad is for coupling two tiles."""
from copy import copy
from works import *
from unit_ops import band, controls, pipe, stair

def station(m,x,y,modern):
    B=m.box
    m.group('Switchgear')
    B(x,y,.11,2.46,1.05,.18,'concrete',.062)
    for i in (-1,0,1):
        X=x+i*.718
        B(X,y,.28,.712,.778,1.988,'iron',.032)
        B(X,y-.026,.413,.674,.8,1.736,'E5E9E5' if modern else 'galv',.021)
        B(X,y-.437,1.395,.526,.054,.477,'navy')
        B(X,y-.47,1.48,.447,.034,.322,'glass')
        B(X+.106,y-.504,1.512,.185,.012,.041,'teal' if modern else 'yellow')
        B(X-.147,y-.502,1.52,.042,.015,.248,'cool')
        for j in range(5):
            B(X,y-.436,.56+j*.054,.453,.038,.023,'gun')
            B(X-.087+j*.056,y-.505,1.604,.038,.012,.036+.022*j,'lightglass')
        B(X+.263,y-.447,.936,.044,.063,.301,'steel')
        B(X,y,2.266,.712,.854,.057,'silver')
    if modern:
        for a in (-1,1):B(x+a*1.14,y+.311,.274,.101,.124,2.355,'navy')
        B(x,y,2.618,2.578,1.317,.115,'white',.087)
        B(x,y-.646,2.612,2.273,.057,.047,'teal')

def vessel(m,x,y,r,h,k):
    C=m.cyl
    m.group('Buffer vessels')
    C(x,y,.111,r+.21,.269,'concrete',48)
    C(x,y,.356,r+.072,.205,'iron',48)
    C(x,y,.531,r,h,k,56)
    C(x,y,h+.531,r,.357,k,56,.26)
    C(x,y,h+.882,.288,.094,'steel',32)
    for z in (.609,h*.5+.56,h+.49):C(x,y,z,r+.04,.064,'gun',56)
    C(x,y,h+.194,r+.013,.156,'197876' if m.g==2 else 'straw',56)
    for i in range(12):
        a=tau*i/12
        m.rod((x+r*cos(a),y+r*sin(a),.727),(x+r*cos(a),y+r*sin(a),h+.162),.013,'steel',8)
    ladder(m,x,y-r-.113,.349,h+.75)
    for z in [.51,h+.233]:
        for side in [-1,1]:
            m.rod((x+side*.28,y-r-.119,z),(x+side*.28,y-r+.191,z),.027,'gun')
    m.roundpipe([(x,y,h+.922),(x,y,h+1.21),(x+.55,y,h+1.21),(x+.55,y,h+.993)],.086,'steel')

def yard(m):
    w,d=m.w/2,m.d/2
    pad(m,m.w,m.d)
    m.group('Drainage and markings')
    for a in (-1,1):
        m.box(a*(w-.32),0,.105,.099,m.d-.59,.009,'yellow')
        m.box(a*(w*.5+1.025),-d+.35,.105,w-2.63,.108,.009,'yellow')
        m.box(a*(w-.196),d-2.408,.108,.247,4.267,.25,'concrete')
        m.box(a*(w-.196),-d+2.408,.108,.247,4.267,.25,'concrete')
        for j in (-1,1):
            X=a*(w-1.061);Y=j*(d-1.01)
            m.box(X,Y,.104,.637,.812,.014,'black')
            for k in range(10):m.box(X,Y-.361+k*.079,.118,.609,.039,.018,'steel')
        for j in range(3):
            X=a*(w-.627-j*.427)
            m.rot(X,-d+.57,.121,.207,.417,.014,'yellow',(0,0,a*.471))
    m.box(0,d-.16,.11,m.w-.44,.228,.263,'concrete')
    m.box(0,d-.451,.105,m.w-.656,.091,.008,'yellow')

def clarifier(m):
    B=m.box;C=m.cyl;R=m.rod
    modern=m.g==2
    r=8.23 if modern else 5.24
    z=2.41 if modern else 1.825
    m.group('Settling basin')
    C(0,0,.11,r+.17,.24,'concrete',112)
    band(m,0,0,.275,r,z-.275,.24,'concrete',116)
    band(m,0,0,z-.09,r,.147,.323,'galv' if modern else 'stone',116)
    for j in range(52 if modern else 36):
        a=tau*j/(52 if modern else 36)
        m.rot((r+.135)*cos(a),(r+.135)*sin(a),z/2+.113,.047,.033,z-.426,'mortar',(0,0,a))
        if j%2==0:
            m.rot((r+.247)*cos(a),(r+.247)*sin(a),z/2+.109,.332,.205,z-.373,'concrete',(0,0,a))
    m.group('Settled water')
    C(0,0,.36,r-.144,z-.821,'344D46',112)
    C(0,0,z-.48,r-.565,.266,'effluent',112)
    for i in range(round(11*r*r)):
        a=tau*m.rand.random();u=m.rand.uniform(1.16,r-.762)
        m.rot(u*cos(a),u*sin(a),z-.215,.022,m.rand.uniform(.064,.293),.009,m.vary('8F9D8C'),(0,0,a+.25))
    m.group('Overflow')
    band(m,0,0,z-.58,r-.558,.362,.069,'steel',116)
    n=round(r*29)
    for i in range(n):
        a=tau*i/n
        m.rot((r-.56)*cos(a),(r-.56)*sin(a),z-.176,.063,.142,.124,'silver',(0,0,a))
    C(0,0,z-.327,1.05,.446,'concrete',48)
    C(0,0,z+.118,1.098,.099,'steel',48)
    m.group('Rake bridge',(0,0,z+.253))
    C(0,0,z+.204,.51,.486,'gun',32)
    for i in range(4 if modern else 3):
        a=tau*i/(4 if modern else 3)
        u=r-.841
        m.rot((u+1)/2*cos(a),(u+1)/2*sin(a),z-.055,u-1,.115,.132,'gun',(0,0,a))
        R((.431*cos(a),.431*sin(a),z+.407),(1.135*cos(a),1.135*sin(a),z-.062),.068,'steel')
        for j in range(int((u-1)/.37)):
            f=1.1+j*.37
            m.rot(f*cos(a),f*sin(a),z-.169,.162,.085,.264,'iron',(0,0,a+.476))
    for a in ((-1,1) if modern else (1,)):
        B(a*r/2,0,z+.58,r,.961,.121,'gun')
        for j in range(int(r/.106)):B(a*(j+.5)*.106,0,z+.703,.061,.925,.023,'steel')
        for side in (-1,1):
            y=side*.453
            rail(m,(a*.021,y,z+.702),(a*r,y,z+.702))
            R((a*.43,y,z+.233),(a*(r-.11),y,z+.233),.062,'iron')
            n=round((r-.54)/.498)
            for j in range(n):
                x=.43+(r-.54)*j/n
                m.beam((a*x,y,z+(.246 if j%2 else .61)),(a*(x+(r-.54)/n),y,z+(.61 if j%2 else .246)),.079,.077,'steel')
        R((a*(r-.126),0,z+.204),(a*(r+.13),0,z+.204),.146,'black',16)
        B(a*r,0,z+.339,.513,.634,.886,'navy' if modern else 'gun')
        B(a*r,0,z+1.207,.554,.672,.112,'steel')
        for j in range(6):B(a*r,-.321,z+.688+j*.067,.342,.04,.029,'silver')
    if modern:
        # Central reduction gear with a finned motor and lifting eye.
        C(0,0,z+.711,.762,.316,'gun',40)
        C(0,0,z+1.012,.686,.353,'blue',40)
        C(0,0,z+1.355,.729,.098,'silver',40)
        C(0,0,z+1.451,.451,.838,'navy',32)
        for i in range(24):
            a=tau*i/24
            C(.691*cos(a),.691*sin(a),z+.996,.035,.091,'steel',6)
            m.rot(.463*cos(a),.463*sin(a),z+1.866,.102,.048,.768,'blue',(0,0,a))
        C(0,0,z+2.231,.535,.187,'yellow',40)
        C(0,0,z+2.413,.429,.081,'steel',40)
        m.ring(0,0,z+2.573,.113,.032,'iron','Y',16)
    pipe(m,'feed_in',[(-m.grid[0],1,.65),(-r+.04,1,.65)])
    pipe(m,'clear_out',[(m.grid[0],1,.65),(r+.71,1,.65),(r+.71,1,z-.571),(r-.056,1,z-.571)])
    x=0 if modern else 1
    pipe(m,'sludge_out',[(x,-m.grid[1],.65),(x,-r+.141,.65)])
    m.group('Sludge draw')
    B(x,-r-.618,.129,.894,.624,.832,'blue' if modern else '747850',.071)
    C(x,-r-.618,.924,.071,.331,'steel')
    valve(m,x,-r-.618,1.238,.204,'blue','Z')
    gauge(m,x,-r-.947,.721,.184)
    if modern:
        # Peripheral drive rails and a polymer dosing skid.
        m.group('Peripheral drive')
        m.ring(0,0,z+.067,r,.036,'steel','Z',128)
        for i in (-1,1):
            vessel(m,i*9.032,5.58,1.488,3.54,'silver')
            m.roundpipe([(i*9.032,5.58,1.192),(i*9.032,3.68,1.192),(i*6.954,3.68,1.192)],.141,'steel')
            stair(m,i*9.183,.511,z+.706,15)
            B(i*9.183,1.139,z+.555,1.306,1.268,.151,'gun')
            feet(m,i*9.183,1.139,.111,1,1,z+.449)
            rail(m,(i*9.762,.539,z+.708),(i*9.762,1.718,z+.708))
            rail(m,(i*8.561,1.718,z+.708),(i*9.762,1.718,z+.708))
        station(m,8.87,-6.289,False)
    else:controls(m,4.211,-4.352)

def assemble(m,builder):
    yard(m)
    m.ends={}
    if m.key=='settling_tank':
        clarifier(m)
    else:
        plant(m,builder)

def upgrade(core):
    B=core.box;C=core.cyl
    core.group('Enclosed drives')
    if core.key=='mixer':
        core.group('Cooling jacket')
        band(core,-.316,.16,.52,2.815,1.62,.057,'silver',72)
        for z in (.517,1.932,2.056):band(core,-.316,.16,z,2.852,.081,.05,'1A6167',72)
        for j in range(26):
            a=tau*j/26
            core.rot(-.316+2.849*cos(a),.16+2.849*sin(a),1.278,.035,.045,1.331,'galv',(0,0,a))
        C(-.316,.16,4.737,.581,.094,'teal',44)
        B(-3.438,.096,4.638,1.827,1.843,.122,'white',.073)
        C(-3.438,.096,4.76,.446,.154,'gun')
        C(-3.438,.096,4.913,.404,.071,'silver')
    elif core.key=='heat_exchanger':
        for x in (-2.573,2.573):
            for j in (-1,1):core.ring(x+j*.074,.41,2.493,1.14,.046,'197876','X',52)
        for x in (-1.91,1.91):
            B(x,.41,.29,1.202,2.236,.366,'navy')
            B(x,-.723,.541,.911,.036,.047,'teal')
        for x in (-.876,.876):
            C(x,.41,3.559,.166,.21,'gun')
            B(x,.41,3.736,.43,.363,.32,'white',.052)
            B(x,.218,3.779,.312,.024,.174,'glass')
            B(x,.202,3.811,.186,.014,.038,'teal')
    elif core.key=='flow_heater':
        for x in (-3.883,2.783):
            for i in range(4):
                B(x,-.714+i*.894,.573,.201,.861,3.531,'white',.046)
                B(x,-.714+i*.894,3.481,.22,.87,.152,'197876')
        for z in (4.442,4.553):
            B(-.55,-1.332,z,6.638,.107,.073,'197876' if z<4.5 else 'teal')
        C(-.55,1.229,5.073,.621,1.774,'silver',48,.518)
        for z in (5.146,5.976,6.688):C(-.55,1.229,z,.655-(z-5.146)*.057,.092,'navy',48)
        B(-.55,-1.539,2.716,1.031,.31,.621,'white',.063)
        B(-.55,-1.708,2.791,.836,.046,.393,'glass')
        for i in range(8):B(-.848+i*.083,-1.744,2.858,.052,.024,.049+.02*i,'teal')
    else:
        for z in (3.435,5.67):
            C(-.741,.32,z,1.444,.172,'197876',60)
            C(-.741,.32,z+.166,1.449,.04,'teal',60)
        C(2.471,1.282,5.143,.81,.194,'navy',40)
        B(-.741,.32,.19,1.574,1.432,1.016,'white',.092)
        B(-.741,-.421,.27,1.356,.066,.833,'navy',.051)
        for j in (-1,1):B(-.741+j*.335,-.464,.36,.612,.044,.644,'steel',.037)

def stage(m,builder,side):
    # Keep the existing moving pivots. Extend the vessels across the new floor area.
    core=copy(m)
    core.parts={};core.pivots={};core.ends={};core.branches={}
    core.group('Bed')
    builder(core)
    if m.g==2:upgrade(core)
    scale=1.27 if m.g==1 else 1.063
    offset=Vector((side*5.931,-.27 if m.g==1 else -.063,0))
    def place(p):return Vector((p[0]*scale,p[1]*scale,p[2]))+offset
    enamel={'747850':'177277','737853':'D4DBDB','54583C':'366768','646A4C':'315865','50573B':'navy',
            '757A53':'silver','power':'steel','885240':'iron','254646':'navy','335453':'197876','376263':'white',
            '315252':'197876','296564':'1A5D66','235859':'navy','straw':'galv'}
    for title,part in core.parts.items():
        if not part.vertices:continue
        part.vertices=[place(v) for v in part.vertices]
        if m.g==2:part.finishes=[enamel.get(k,k) for k in part.finishes]
        label=title+(' Twin' if side>0 else '')
        m.parts[label]=part
        if title in core.pivots:m.pivots[label]=place(core.pivots[title])
    return {name:(place(p),k,r*scale) for name,(p,k,r) in core.branches.items()}

def plant(m,builder):
    twin=m.g==2
    left=stage(m,builder,-1 if twin else 0)
    right=stage(m,builder,1) if twin else left
    for name,(p,k,r) in left.items():
        a=-1 if p.x+right[name][0].x<0 else 1
        if a==1:p=right[name][0]
        y=1 if p.y>0 else -1
        X=m.grid[0]*a
        # Preserve one inlet/outlet for both trains. The two rear pipes
        # sit on separate rack levels where they cross the north aisle.
        pts=[(X,y,p.z)]
        if abs(y-p.y)>.01:pts.extend([(X-.871*a,y,p.z),(p.x+.465*a,p.y,p.z)])
        pts.append(p)
        pipe(m,name,pts,k,r)
        if not twin:continue
        other=(right if a<0 else left)[name][0]
        Y=8.116 if a<0 else 8.766
        if y<0:Y+=.21
        z=2.655+(.693 if y<0 else 0)
        x=a*(11.631 if y>0 else 12.079)
        u=a*(-.428 if y>0 else -.095)
        m.group('Parallel headers')
        m.roundpipe([(x,p.y,p.z),(x,p.y,z),(x,Y,z),(u,Y,z),(u,p.y,z),(u,p.y,p.z),other],r,k,.21)
        flange(m,x,p.y,1.571,r,'Z','steel')
        flange(m,u,p.y,1.571,r,'Z','steel')
        for X in (x,u):
            m.box(X,Y,.112,.318,.331,.165,'concrete')
            m.box(X,Y,.253,.118,.121,z-r-.25,'iron')
            m.box(X,Y,z-r-.073,.37,.386,.066,'steel')
        flange(m,5.022*a,Y,z,r,'X','gun')
        m.box(5.022*a,Y,.118,.522,.487,.185,'concrete')
        m.box(5.022*a,Y,.282,.171,.151,z-r-.263,'iron')
        m.box(5.022*a,Y,z-r-.082,.369,.513,.078,'steel')
    # Feed and recovery skid, linked into the outer headers.
    for a in (-1,1):
        X=a*(9.345 if twin else 4.518)
        Y=5.839 if twin else 4.997
        r=1.615 if twin else 1.34
        H=(5.181 if m.key in ('granulator','flow_heater') else 3.81) if twin else 2.776
        k='white' if twin else ('747850' if m.key=='mixer' else 'steel')
        vessel(m,X,Y,r,H,k)
        m.group('Feed pumps')
        y=3.593 if twin else 2.98
        x=a*(11.631 if twin else 6.881)
        level=next(p.z for p,k,r in left.values() if p.y>0 and (p.x+5.931*(1 if twin else 0))*a>0)
        pts=[(X,Y,.986),(X,y,.986),(x,y,.986),(x,1,.986)]
        if not twin:pts.append((x,1,level))
        m.roundpipe(pts,.113,'steel')
        m.box(X,y,.106,1.455,.758,.47,'concrete',.04)
        motor(m,X,y,.571,.873,'197876' if twin else 'blue')
        valve(m,X+.804*a,y-.144,.99,.202,'red')
        if twin:
            station(m,a*7.379,-6.554,True)
    if twin:
        # Control and power cable trays share the main pipe rack.
        B=m.box
        m.group('Instrument trays')
        for x in (-10.929,-5.159,0,5.159,10.929):
            B(x,8.465,.109,.51,1.581,.172,'concrete')
            for y in (7.896,9.123):
                B(x,y,.256,.139,.15,3.553,'navy')
                m.beam((x,y,3.044),(x,8.489,3.785),.086,.093,'steel')
            B(x,8.49,3.789,.173,1.591,.119,'gun')
        B(0,8.493,3.902,22.071,.622,.091,'galv')
        for i in range(5):B(0,8.273+i*.11,3.987,22.012,.054,.064,'navy' if i!=2 else '197876')
        for x in (-10.9,10.9):
            B(x,8.499,4.045,.098,.562,.273,'gun')
            B(x,8.499,4.307,.21,.364,.196,'teal')
        if m.key=='mixer':
            B(0,.875,2.655,4.443,1.539,.153,'gun')
            for y in (.141,1.603):rail(m,(-2.051,y,2.809),(2.038,y,2.809))
        # A common protected service bay at the front of both machines.
        m.group('Service skid')
        # Preserve a full landing between the lowest tread and the canopy.
        def B(x,y,*args):m.box(x,y-(.84 if m.key=='granulator' else 0),*args)
        B(0,-6.49,.107,6.27,2.117,.211,'concrete',.094)
        for x in (-2.742,2.742):
            for y in (-5.631,-7.316):
                B(x,y,.317,.119,.124,2.692,'navy')
                B(x,y,.317,.204,.219,.36,'yellow')
        B(0,-6.479,2.946,6.292,2.386,.178,'silver',.073)
        for x in range(8):
            B(-2.657+.76*x,-6.479,3.12,.736,2.237,.054,'navy',.027)
            for i in range(5):B(-2.657+.76*x,-7.267+.398*i,3.174,.73,.012,.009,'galv')
        B(0,-7.683,2.981,5.862,.04,.067,'teal')
        for x in [-1.73,0,1.73]:
            louvre(m,x,-7.359 if m.key=="granulator" else -6.519,.322,1.559,1.428,1.601)
            for i in (-1,1):B(x+i*.654,-7.251,1.747,.062,.054,.089,'teal')
        for a in (-1,1):
            rail(m,(a*3.365,-6.18 if m.key=='granulator' else -5.34,.118),(a*5.682,-6.18 if m.key=='granulator' else -5.34,.118))
            B(a*4.535,-6.616,.11,1.47,1.881,.04,'gun')
            for i in range(19):B(a*4.535,-7.499+.097*i,.152,1.376,.025,.014,'steel')
