"""Build the five independent process modules. Run in background Blender with -- render or -- export."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from works import *
from shells import motor

def controls(m,x,y):
    m.group('Local controls')
    m.box(x,y,.11,.54,.39,.138,'concrete')
    for a in [-1,1]:m.cyl(x+.187*a,y,.215,.034,.84,'steel')
    panel(m,x,y,.996,.686,.796)
    m.box(x,y,1.785,.733,.332,.047,'galv')
    for j in range(2):
        X=x-.146+j*.292
        m.box(X,y-.172,1.438,.243,.042,.209,'iron')
        m.box(X,y-.197,1.46,.202,.018,.154,'glass')
        for i in range(4):m.box(X-.07+i*.045,y-.21,1.483,.018,.012,.039+.014*i,'lightglass')
    m.roundpipe([(x,y,1.1),(x,y,.395),(x+.346,y,.395),(x+.346,y,.11)],.031,'rubber')

def pipe(m,name,pts,k='steel',r=.115):
    # The terminal ring, not the centre of the decorative flange, defines the port.
    m.group('Line '+name)
    m.roundpipe(pts,r,k)
    p=Vector(pts[0]);u=(Vector(pts[1])-p).normalized()
    flange(m,*(p+u*.094),r,'X' if u.x else 'Y','iron')
    m.ends[name]=(m.m,p)
    if hasattr(m,'branches'):m.branches[name]=(p,k,r)
    m.group('Pipe stools')
    q=p+u*.43
    m.box(q.x,q.y,.108,.322,.354,.081,'concrete')
    m.box(q.x,q.y,.188,.102,.103,q.z-.188,'gun')
    m.box(q.x,q.y,q.z-r-.034,.25,.29,.053,'steel')

def stair(m,x,y,h,n,run=.247):
    # Guarded access from south. Top tread ends at y.
    B=m.box
    for j in range(n):
        Y=y-(n-j-.5)*run
        z=.114+(h-.114)*(j+1)/n
        B(x,Y,z-.078,.913,run+.017,.078,'gun')
        B(x,Y-run*.5,z-.036,.915,.035,.041,'yellow')
        for i in range(3):B(x,Y-.067+i*.075,z,.837,.029,.01,'steel')
    for a in (-1,1):
        X=x+a*.438
        m.beam((X,y-n*run,.114),(X,y,h-.065),.091,.124,'iron')
        rail(m,(X,y-n*run,.215),(X,y,h),.949)

def band(m,x,y,z,r,h,t,k,n=72):
    for j in range(n):
        a=tau*(j+.5)/n
        m.rot(x+r*cos(a),y+r*sin(a),z+h/2,t,2*r*math.tan(pi/n)+.003,h,k,(0,0,a))

def mixer(m):
    B=m.box;C=m.cyl;R=m.rod
    x,y=-.316,.16
    m.group('Riveted tank')
    C(x,y,.104,2.782,.218,'iron',72)
    band(m,x,y,.269,2.705,2.065,.096,'747850')
    for z in (.314,1.29,2.316):
        band(m,x,y,z,2.72,.084,.167,'646A4C')
        for i in range(54):
            a=i*tau/54
            R((x+2.777*cos(a),y+2.777*sin(a),z+.046),(x+2.844*cos(a),y+2.844*sin(a),z+.046),.032,'brass',8)
    for i in range(14):
        a=tau*i/14
        m.rot(x+2.76*cos(a),y+2.76*sin(a),1.336,.044,.074,2.04,'54583C',(0,0,a))
        for j in range(8):C(x+2.782*cos(a),y+2.782*sin(a),.46+j*.245,.031,.049,'brass',8)
        m.beam((x+2.953*cos(a),y+2.953*sin(a),.139),(x+2.733*cos(a),y+2.733*sin(a),.674),.136,.095,'gun')
    m.group('Slurry')
    C(x,y,.337,2.643,1.491,'705A47',80)
    for i in range(164):
        r=m.rand.uniform(.34,2.48)
        a=tau*m.rand.random()
        m.rot(x+r*cos(a),y+r*sin(a),1.829,.026,m.rand.uniform(.044,.19),.008,m.vary('AD9677'),(0,0,a))
    for i in range(5):m.ring(x,y,1.831,.876+.335*i,.009,'998167','Z',48)
    m.group('Agitator',(x,y,1.871))
    C(x,y,.44,.097,2.481,'silver')
    for a in range(4):
        u=a*pi*.5+.175
        m.rot(x+.942*cos(u),y+.942*sin(u),1.88,1.612,.094,.328,'steel',(.15,0,u))
    C(x,y,1.803,.191,.262,'gun')
    m.group('Drive bridge')
    for X in [-3.47,2.891]:
        feet(m,X,.924,.118,.703,.994,2.65)
        for a in (-1,1):B(X,.924+a*.467,2.47,1.117,.136,.309,'gun')
    B(-.22,.897,2.665,7.286,1.568,.138,'iron')
    for j in range(39):B(-.151,.243+j*.037,2.804,7.031,.016,.009,'steel')
    for z in (2.452,2.749):B(-.244,-.011,z,7.292,.278,.055,'737853')
    B(-.244,-.011,2.488,7.292,.09,.273,'50573B')
    for i in range(10):B(-3.706+i*.771,-.081,2.493,.042,.186,.259,'767954')
    rail(m,(-3.765,1.646,2.805),(3.325,1.646,2.805))
    rail(m,(3.325,.152,2.805),(3.325,1.646,2.805))
    rail(m,(-2.53,.123,2.805),(-1.061,.123,2.805))
    rail(m,(.488,.123,2.805),(2.417,.123,2.805))
    rail(m,(-3.779,1.006,2.805),(-3.779,1.646,2.805))
    stair(m,2.86,.107,2.805,14)
    m.group('Reduction drive')
    B(x,y,2.787,1.493,1.441,.132,'gun',.138)
    for z,r,h,k in [(2.91,.663,.129,'iron'),(3.018,.52,.508,'335453'),(3.512,.612,.117,'gun'),(3.612,.463,1.071,'254646'),(4.666,.572,.251,'376263'),(4.91,.392,.038,'iron')]:
        C(x,y,z,r,h,k,40)
    for i in range(32):
        a=tau*i/32
        m.rot(x+.497*cos(a),y+.497*sin(a),4.164,.122,.032,.971,'315252',(0,0,a))
    B(x+.562,y,3.891,.324,.426,.477,'steel',.062)
    m.roundpipe([(x+.656,y,4.092),(x+.781,y,4.092),(x+.781,.631,4.092),(x+.781,.631,2.803)],.051,'rubber')
    def lip(w,d,z):
        return [(-3.438+i*w/2,.096+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    m.m.solid([lip(.49,.51,3.553),lip(1.688,1.771,4.647),lip(1.588,1.671,4.647),lip(.42,.44,3.652)],'757A53','black')
    for a in (-1,1):
        B(-3.438,.096+a*.876,4.593,1.762,.072,.082,'646A4C')
        B(-3.438+a*.838,.096,4.593,.072,1.766,.082,'646A4C')
    feet(m,-3.438,.096,.113,.995,.961,3.891)
    m.roundpipe([(-3.438,.096,3.614),(-3.438,-.654,3.224),(-2.389,-.654,3.224),(-2.389,-.654,2.554)],.165,'galv')
    m.group('Inspection cover')
    R((.226,-2.417,1.075),(.226,-2.676,1.075),.389,'747850',32)
    flange(m,.226,-2.657,1.075,.329)
    R((1.175,-2.034,.784),(1.175,-2.478,.784),.133,'steel')
    C(1.175,-2.478,.75,.062,1.011,'steel')
    gauge(m,1.175,-2.471,1.886,.205)
    pipe(m,'feed_in',[(-5,1,.65),(-4.423,1,.65),(-4.423,2.216,.65),(-1.87,2.216,.65)])
    pipe(m,'mix_out',[(5,1,.65),(3.931,1,.65),(3.931,2.18,.65),(1.352,2.18,.65)])
    controls(m,1.926,-2.43)

def exchanger(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Saddles')
    y=.41;z=2.493
    for x in (-1.908,1.908):
        B(x,y,.107,1.179,2.198,.849,'concrete',.046)
        B(x,y,.946,1.212,2.224,.094,'galv')
        B(x,y,1.04,.504,1.734,.655,'concrete')
        for a in (-1,1):
            for b in (-1,1):C(x+.468*a,y+.958*b,1.034,.048,.086,'iron',6)
            m.beam((x,y+a*.633,1.11),(x,y+a*1.057,2.081),.37,.16,'gun')
    m.group('Tube bundle')
    R((-3.121,y,z),(3.121,y,z),1.134,'silver',64)
    for X in (-2.269,-1.092,.018,1.092,2.269):m.ring(X,y,z,1.14,.021,'galv','X',48)
    for a in (-1,1):
        m.group('Tube bundle')
        x=a*3.034
        m.oval(a*3.128,y,z,.491,1.133,1.133,'steel',44)
        for d in (-.115,.115):R((x+d-.097,y,z),(x+d+.097,y,z),1.283,'343C42',56)
        for j in range(26):
            t=tau*j/26;Y=y+1.209*cos(t);Z=z+1.209*sin(t)
            R((x-.281,Y,Z),(x+.281,Y,Z),.049,'galv',8)
            for d in (-.241,.241):R((x+d-.038,Y,Z),(x+d+.038,Y,Z),.078,'gun',6)
        m.ring(a*1.206,y,3.711,.144,.039,'iron','Y',20)
        k='C66C32' if a==-1 else '29898F'
        pipe(m,'gas_in' if a==-1 else 'gas_out',[(a*5,1,.45),(a*4.24,1,.45),(a*4.24,.41,.45),(a*4.24,.41,z),(a*3.325,.41,z)],k,.153)
        pipe(m,'water_in' if a==1 else 'water_out',[(a*5,-1,.65),(a*3.67,-1,.65),(a*3.67,-1,4.355),(a*2.202,-1,4.355),(a*2.202,.41,4.355),(a*2.202,.41,3.487)],'C66C32' if a<0 else '29898F',.144)
        m.group('Instrument manifold')
        flange(m,a*2.202,.41,3.814,.16,'Z')
        for h in (1.114,3.724):flange(m,a*3.67,-1,h,.145,'Z')
        C(a*1.689,.405,3.578,.063,.516,'steel')
        gauge(m,a*1.689,.411,4.172,.25,needle=False)
        R((a*3.673,-1,1.805),(a*3.673,-1.295,1.805),.081,'gun')
        valve(m,a*3.673,-1.323,1.805,.226,'blue')
        B(a*3.67,-1,.112,.318,.349,.421,'gun')
        m.group('Needle '+('hot' if a<0 else 'cold'),(a*1.689,.214,4.172))
        R((a*1.689,.214,4.172),(a*1.689+.132,.214,4.246),.022,'red')
    controls(m,.03,-1.229)

def build_units(units):
    from craft_export import export_model
    from process_layout import assemble
    args=sys.argv[sys.argv.index('--')+1:]
    orders=json.loads((ROOT/'data/catalog/production.json').read_text())['recipes']
    sites={row['id']:row for row in json.loads((ROOT/'data/catalog/buildings.json').read_text())}
    for key,(builder,tl,motion) in units.items():
        recipes=[r['id'] for r in orders if key+'_g1' in r['hosts'] or any(key+'_g1' in e['kinds'] for e in r['production'].get('line', []))]
        pair=[sites[key+'_g'+str(g)] for g in (1,2)]
        PLAN.append(dict(id=key,plots=[(*b['footprint_m'],12) for b in pair],grades=[(b['tech_level'],key,motion) for b in pair],ports='',motion=motion,orders=recipes,first_grade=dict.fromkeys(recipes,1)))
        for grade,b in enumerate(pair,1):
            if len(args)>1 and key not in args[1:] and b['id'] not in args[1:]: continue
            for action in (['export','render'] if args[0]=='both' else [args[0]]):
                m=Studio(key,grade)
                m.grid=b['footprint']
                assemble(m,builder)
                m.f['ports']=json.dumps({name:list(p) for name,(_,p) in m.ends.items()})
                n=m.finish()
                if action=='export':export_model(m,grade)
                else:
                    m.views=[('rear',(-.4,1,.64),())]
                    shoot(m,n,ART/key,900)

def heater(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Refractory lining')
    B(-.55,.61,.117,6.79,3.59,.339,'concrete',.08)
    for y in (-1.11,2.33):wall(m,-.55,y,.404,6.55,3.931,'white' if m.g==2 else 'brick',trim=False)
    for x in (-3.77,2.67):wall(m,x,.61,.404,3.427,3.931,'white' if m.g==2 else 'brick',side=True,trim=False)
    m.group('Expansion frame')
    for y in (-1.29,2.517):
        for x in (-3.836,-1.278,.178,2.737):
            B(x,y,.132,.196,.23,4.322,'iron')
            B(x,y,.116,.412,.465,.114,'gun')
            B(x,y,4.11,.324,.348,.271,'gun')
            for k in range(11):C(x+.112,y-.116,.425+.338*k,.042,.073,'galv',6)
        for z in (.35,4.01,4.334):B(-.55,y,z,6.829,.177,.167,'gun')
    for x in (-3.84,2.74):
        for z in (.37,2.37,4.315):B(x,.61,z,.21,3.971,.171,'gun')
    B(-.55,.61,4.265,6.734,3.931,.166,'iron')
    for i in range(10):B(-3.547+i*.666,.61,4.427,.654,3.64,.064,m.vary('power'))
    for a,b in [((-3.83,-1.228),(2.704,-1.228)),((-3.83,2.49),(3.772,2.49)),((-3.83,-1.228),(-3.83,2.49)),((2.704,-1.228),(2.704,1.04))]:
        rail(m,(*a,4.49),(*b,4.49))
    B(3.287,1.764,4.314,1.14,1.463,.177,'gun')
    rail(m,(3.784,1.054,4.49),(3.784,2.49,4.49))
    stair(m,3.321,1.058,4.49,21,.23)
    for x in (-2.64,1.541):
        C(x,.439,4.478,.471,.218,'gun')
        C(x,.439,4.681,.419,.053,'steel')
        for i in range(12):
            a=tau*i/12
            C(x+.381*cos(a),.439+.381*sin(a),4.718,.034,.057,'iron',6)
        gauge(m,x,.437,5.003,.171)
    m.group('Exhaust')
    C(-.55,1.229,4.469,.829,.427,'brick',32)
    C(-.55,1.229,4.856,.569,2.425,'343438',44,.391)
    for z,r in [(4.967,.606),(5.92,.528)]:C(-.55,1.229,z,r,.104,'iron',48)
    band(m,-.55,1.229,7.244,.399,.157,.083,'iron',48)
    C(-.55,1.229,7.282,.363,.009,'111212',48)
    m.group('Fire door')
    B(-.55,-1.324,.943,1.235,.312,1.375,'iron',.038)
    B(-.55,-1.519,1.153,1.041,.121,.916,'885240',.051)
    B(-.55,-1.604,1.269,.829,.071,.695,'black')
    for a in (-1,1):
        for j in range(5):R((-.55+a*.547,-1.443,1.066+.278*j),(-.55+a*.547,-1.612,1.066+.278*j),.041,'steel',6)
        C(-1.091,-1.611,1.265+.54*(a+1)*.5,.072,.157,'steel')
    m.group('Glow',(-.55,-1.645,1.531))
    B(-.55,-1.647,1.306,.757,.025,.618,'BC360A')
    for i in range(12):B(-.898+i*.063,-1.668,1.32,.064,.029,m.rand.uniform(.132,.453),'FF9C15',0,.21)
    m.group('Coil supports')
    for a in (-1,1):
        x=-.55+a*2.015
        for X in (x-.61,x+.61):
            B(X,-1.804,.114,.219,.299,.52,'gun')
            for i in range(5):B(X,-1.5,.631+.692*i,.087,.635,.083,'iron')
    pts=[(-5,1,.65),(-4.46,1,.65),(-4.46,-1.801,.65)]
    for i in range(5):pts.extend([(-2.565+j*.874,-1.801,.65+i*.692) for j in ((-1,1) if i%2==0 else (1,-1))])
    pts.extend([(-1.691,-.612,3.418),(1.465,-.612,3.418)])
    pipe(m,'feed_in',pts,'galv',.166)
    # Alternative vapour feed tees into the inlet header ahead of the first bend.
    pipe(m,'gas_in',[(-5,-1,.45),(-4.46,-1,.45),(-4.46,-1,.65)],'gun',.092)
    C(-4.46,-1,.638,.053,.454,'steel')
    valve(m,-4.46,-1,1.088,.183,'blue','Z')
    pts=[(5,1,.45),(4.283,1,.45),(4.283,-1.801,.45),(4.283,-1.801,.65)]
    for i in range(5):pts.extend([(1.465+j*.874,-1.801,.65+i*.692) for j in ((1,-1) if i%2==0 else (-1,1))])
    pts.append((.591,-.612,3.418))
    # Complete the return behind the refractory face.
    pts.append((1.465,-.612,3.418))
    pipe(m,'hot_out',pts,'silver',.166)
    m.group('Coil unions')
    for x in (-2.565,1.465):
        for i in range(5):flange(m,x+(.49 if i%2 else -.49),-1.801,.65+i*.692,.155,'X')
    controls(m,-3.677,-2.631)

def granulator(m):
    C=m.cyl;B=m.box;R=m.rod
    x,y=-.741,.32
    m.group('Fluid bed')
    C(x,y,1.657,.288,1.538,'galv',52,1.416)
    C(x,y,3.182,1.416,2.853,'silver',60)
    C(x,y,6.034,1.416,.566,'galv',60,.523)
    for z,r in [(1.649,.391),(3.207,1.466),(3.71,1.466),(5.402,1.467),(6.016,1.449),(6.571,.557)]:
        C(x,y,z,r,.091,'steel',56)
        for j in range(24):C(x+(r-.023)*cos(j*tau/24),y+(r-.023)*sin(j*tau/24),z+.084,.032,.043,'iron',6)
    for z in (4.12,5.046):
        for r,d,k in ((.258,1.518,'iron'),(.219,1.572,'bright'),(.176,1.577,'glass')):
            R((x,y-1.395,z),(x,y-d,z),r,k,32)
    m.group('Service deck')
    for a in (-1,1):
        for b in (-1,1):
            X=x+a*1.217;Y=y+b*1.225
            B(X,Y,.109,.48,.48,.153,'concrete')
            B(X,Y,.254,.316,.316,.084,'gun')
            B(X,Y,.325,.158,.158,3.121,'iron')
            m.beam((X,Y,1.958),(X-.63*a,Y,3.144),.122,.123,'gun')
    band(m,x,y,3.094,1.783,.188,.751,'gun',48)
    band(m,x,y,3.28,1.783,.031,.738,'steel',48)
    for i in range(24):
        a=tau*i/24
        X=x+2.105*cos(a);Y=y+2.105*sin(a)
        if i==12:continue
        C(X,Y,3.31,.032,1.006,'yellow',10)
        if i==11:continue
        for z in (3.777,4.297):
            R((X,Y,z),(x+2.105*cos(a+tau/24),y+2.105*sin(a+tau/24),z),.034,'yellow')
    B(-3.278,.54,3.128,1.381,1.213,.182,'gun')
    rail(m,(-3.929,1.091,3.31),(-2.612,1.091,3.31))
    stair(m,-3.487,-.053,3.31,16,.238)
    m.group('Rotary airlock')
    C(x,y,1.16,.281,.494,'gun')
    R((x,y-.367,1.452),(x,y+.339,1.452),.292,'steel',32)
    m.group('Meter',(x,y-.383,1.452))
    for i in range(4):m.rot(x,y-.383,1.452,.491,.049,.04,'yellow',(0,i*pi/4,0))
    m.group('Tote')
    B(x,y,.212,1.372,1.209,.883,'galv',.089)
    for z in (.153,.59,1.058):B(x,y,z,1.411,1.256,.076,'gun')
    for j in range(6):
        for a in (-1,1):B(x-.614+.247*j,y+a*.601,.217,.039,.055,.897,'steel')
    m.group('Dust cyclone')
    X,Y=2.471,1.282
    C(X,Y,2.188,.167,2.071,'steel',40,.792)
    C(X,Y,4.258,.792,1.377,'silver',40)
    C(X,Y,5.623,.795,.313,'steel',40,.362)
    for z,r in [(2.162,.248),(4.192,.823),(5.592,.821),(5.881,.45)]:C(X,Y,z,r,.112,'gun',40)
    m.roundpipe([(x,y,6.543),(x,y,7.041),(X,Y,7.041),(X,Y,5.843)],.272,'galv',.558)
    for i in (.215,.49,.784):
        u=Vector((x,y,7.041)).lerp(Vector((X,Y,7.041)),i)
        v=Vector((X-x,Y-y,0)).normalized()
        R(u-.038*v,u+.038*v,.298,'steel',32)
    for a in (-1,1):
        for b in (-1,1):
            U=X+a*.776;V=Y+b*.788
            B(U,V,.129,.333,.319,.136,'concrete')
            B(U,V,.233,.123,.123,4.266,'gun')
            B(U,Y,4.168,.165,1.694,.155,'iron')
            m.beam((U,V,3.173),(U,Y,4.177),.08,.086,'steel')
    m.roundpipe([(X,Y,2.23),(X,Y,.88),(X,.32,.88),(x,.32,.88)],.108,'steel')
    pipe(m,'powder_out',[(5,1,.8),(3.87,1,.8),(3.87,.32,.8),(.021,.32,.8)],'gun',.144)
    pipe(m,'slurry_in',[(-5,1,.65),(-4.208,1,.65),(-4.208,2.823,.65),(-2.213,2.823,.65),(-2.213,2.823,5.067),(x,2.823,5.067),(x,1.67,5.067)])
    m.group('Blower')
    m.roundpipe([(X+.341,Y,5.21),(X+.341,-1.46,5.21),(X+.341,-1.46,1.241)],.213,'steel')
    m.roundpipe([(X,-1.49,.963),(1.133,-1.49,.963),(1.133,.32,.963),(1.133,.32,2.637),(-.182,.32,2.637)],.19,'galv')
    B(X,-1.444,.132,1.574,1.39,.175,'gun')
    B(X,-1.461,.295,.919,.739,.521,'235859')
    R((X,-1.069,1.124),(X,-1.931,1.124),.741,'296564',40)
    motor(m,X+.993,-1.621,.32,.849,'296564')
    for r,d,k in ((.583,1.988,'gun'),(.461,2.027,'iron'),(.431,2.055,'black')):R((X,-1.93,1.124),(X,-d,1.124),r,k,40)
    m.group('Impeller',(X,-2.065,1.124))
    for i in range(5):m.rot(X,-2.065,1.124,.791,.064,.051,'steel',(0,i*pi/5,0))
    m.group('Safety cage')
    for r in (.171,.275,.387):m.ring(X,-2.121,1.124,r,.021,'gun','Y')
    controls(m,-1.834,-1.762)

if __name__=='__main__':
    from process_layout import clarifier
    build_units({'mixer':(mixer,3,'Turn paddle shaft'),'heat_exchanger':(exchanger,4,'Swing needles'),
                 'settling_tank':(clarifier,2,'Sweep rake'),'flow_heater':(heater,4,'Fire door glow'),
                 'granulator':(granulator,4,'Fan and rotary valve')})
