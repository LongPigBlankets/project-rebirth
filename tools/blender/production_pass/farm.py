from fields import *
from service_halls import details, open_wall, pitched_skin, valve, gauge

def cow(m,x,y,rot=0):
    c,s=cos(rot),sin(rot)
    def p(a,b,h):return x+a*c-b*s,y+a*s+b*c,.17+h
    def o(a,b,h,w,d,r,k):
        m.oval(*p(a,b,h),w if not rot else d,d if not rot else w,r,k,12)
    for i in range(5):
        o(0,.26*i-.52,1.08,.43-.04*(i%2),.451,.438 if i!=4 else .395,'black' if i in (0,3) else 'cream')
    for a in [-1,1]:
        for b in [-1,1]:
            xx=a*.254;yy=b*.588
            o(xx,yy,1.01,.168,.24,.381,'cream' if a==b else 'black')
            q=m.rand.uniform(-.134,.052)
            m.rod(p(xx,yy,1.08),p(xx,yy+q,.44),.144,'cream',10,.068)
            m.rod(p(xx,yy+q,.44),p(xx,yy,.07),.073,'cream',10,.056)
            o(xx,yy-.026,.063,.087,.115,.069,'iron')
        o(a*.167,-1.14,1.31,.048,.063,.044,'black')
        o(a*.235,-1.04,1.45,.16,.081,.069,'black')
        m.rod(p(a*.119,-1.03,1.47),p(a*.207,-.98,1.63),.052,'end',9,.012)
    m.rod(p(0,-.55,1.24),p(0,-1.05,1.38),.317,'black',16,.201)
    o(0,-1.09,1.29,.19,.228,.254,'cream')
    o(0,-1.286,1.114,.175,.144,.116,'B58275')
    o(0,.549,.73,.239,.26,.168,'DF9C8A')
    m.tube([p(0,.78,1.33),p(.09,1.04,.93),p(.16,1.05,.42)],.036,'black')
    o(.161,1.04,.42,.055,.055,.141,'old')

def can(m,x,y,z):
    m.cyl(x,y,z,.262,.66,'silver')
    m.cyl(x,y,z+.65,.259,.13,'silver',20,.163)
    for h,r in [(0,.273),(.57,.27),(.78,.178),(.84,.213)]:m.cyl(x,y,z+h,r,.053,'steel')
    for a in [-1,1]:m.ring(x+a*.284,y,z+.603,.069,.022,'gun','Y')

def build(m):
    details(m,((-1.11,-3.47,2.11),11.97),((5.182,-5,2.32),10.52),[("yard",(.494,.92,.622),())])
    m.detail_views['yard']=((0,7.4,3.25),25)
    m.views[1]=('windows',(.789,-1,.423),())
    pro=m.g==2;B=m.box;C=m.cyl;R=m.rod
    B(0,0,0,23.72,19.6,.123,'soil' if not pro else 'earth',.38)
    pad(m,20,10,-1,1.21,'concrete' if pro else 'stone',.162)
    f,H=shed(m,17.8,9.6,-1,1.32,4.63,1.12 if pro else 2.67,False,.856)
    m.group('Livestock wing')
    for a in (-1,1):
        for j in range(4):
            B(-1+a*8.643,(-3.185,1.088,1.552,5.829)[j],.152,.328,.279,4.53,'gun' if pro else 'old')
        if not pro:
            wall(m,-1+a*8.603,1.32,.161,9.21,.638,'stone',True)
            for h in [1,3.89]:B(-1+a*8.73,1.32,h,.111,9.17,.14,'oak')
    for x in [-4.74,1.34]:
        B(x,f,.16,.285,.286,4.32,'gun' if pro else 'oak')
        B(x,f,.16,.498,.5,.647,'concrete' if pro else 'stone')
        for a in [-1,1]:m.beam((x,f,2.87),(x+a,f,3.81),.143,.15,'galv' if pro else 'oak')
    if not pro:
        B(-2,1.32,7.07,1.18,1.23,1.2,'wood')
        for j in range(5):B(-2,.71,7.577+.114*j,.93,.122,.049,'old')
        B(-2,1.32,8.22,1.67,1.67,.57,'slate',.022,.083)
        for a in (-1,1):
            for j in range(5):
                B(-2+a*.603,1.321,7.55+.113*j,.117,1.163,.042,'old')
            B(-2,1.32+a*.641,8.183,1.422,.154,.086,'old')
        for j in range(4):
            h=8.227+j*.137
            B(-2,1.32,h,1.774-.366*j,1.774-.366*j,.053,m.vary('slate'))
        C(-2,1.32,8.711,.071,.24,'gun')
        m.group('Pasture gate')
        for x in (-3.221,-1.443):B(x,-9.068,.148,.161,.171,1.413,'old')
        for h in (.348,.709,1.197):B(-2.331,-9.143,h,1.717,.107,.132,'board')
        m.beam((-3.211,-9.213,.359),(-1.456,-9.213,1.29),.106,.081,'oak')
        for x in (-3.173,-1.527):
            for h in (.42,1.24):R((x,-9.233,h),(x,-9.272,h),.043,'gun',6)
        m.roundpipe([(-7.1,7.88,6.973),(-7.1,7.88,7.398),(-9.271,7.88,7.398),(-9.271,7.88,1.22),(-9.271,5.72,1.22)],.092,'steel')
        for j in range(380):
            x=m.rand.uniform(-10.417,-1.58);y=m.rand.uniform(-8.87,-3.795)
            for i in range(3):
                t=m.rand.random()*tau
                R((x,y,.163),(x+.073*cos(t),y+.073*sin(t),m.rand.uniform(.207,.337)),.019,m.rand.choice(['crop','grass','straw']),5,.002)
    m.group('Herd and stanchions')
    for i in range(3):
        x=-3.71+i*1.96
        cow(m,x,f+1.03)
        for a in [-1,1]:
            m.roundpipe([(x+a*.818,f-.19,.19),(x+a*.818,f-.19,1.51),(x+a*.818,f+2.37,1.51),(x+a*.818,f+2.37,.19)],.044,'steel' if pro else 'oak')
            R((x+a*.354,f-.189,.19),(x+a*.471,f-.19,1.51),.04,'gun')
        B(x,f-.19,1.513,1.79,.081,.083,'steel' if pro else 'wood')
        B(x,f-.51,.162,1.79,.65,.398,'concrete' if pro else 'wood',.03)
        B(x,f-.51,.56,1.66,.555,.041,'grass')
        R((x,f-.34,3.32),(x,f-.34,4.6),.026,'iron')
        m.lamp(x,f-.34,3.107,88)
    m.group('Roughage')
    for i in range(3):
        for j in range(4-i//2):
            x=-7.73+1.14*i;z=.167+j*.675
            B(x,f+.84,z,1.111,1.44,.674,m.vary('straw'),.048)
            for u in [-.361,.361]:B(x+u,f+.84,z,.023,1.46,.698,'old')
    m.group('Feed and fixtures')
    for x in [-3.71,-1.75,.21]:
        C(x,f-.34,3.211,.251,.213,'gun',20,.071)
        C(x,f-.34,3.19,.22,.032,'lamp')
        for j in range(95):
            X=x+m.rand.uniform(-.78,.78);Y=f-.51+m.rand.uniform(-.24,.24)
            R((X,Y,.589),(X+.064,Y+.041,m.rand.uniform(.624,.712)),.021,m.rand.choice(('grass','straw','crop')),5,.008)
    for a in (-1,1):
        X=-1+a*8.733
        for j in range(7):B(X,1.32,4.801+.098*j,.181,1.579,.058,'gun' if pro else 'oak')
    m.group('Collection')
    pad(m,7.5,3.39,2.86,-6.43,'paving',.336)
    for i in range(6):can(m,.1+.68*(i%3),-7.43+.646*(i//3),.343)
    before_coop={k:len(v.vertices) for k,v in m.parts.items()}
    m.group('Poultry run')
    for a in (-1,1):fence(m,(9.2+a*2.136,-8.42),(9.2+a*2.136,-.67),pro)
    for y in [-8.42,-.67]:fence(m,(7.064,y),(11.336,y),pro)
    feet(m,9.27,-2.56,.121,3.28,2.621,.779,'old')
    B(9.27,-2.56,.9,3.47,2.87,.118,'wood')
    for a in [-1,1]:
        wall(m,9.27+a*1.646,-2.56,1,2.73,1.55,'wood',True)
        wall(m,9.27+a*1.103,-3.857,1,1.21,1.55,'wood')
    wall(m,9.27,-1.197,1,3.37,1.55,'wood')
    pitched_skin(m,9.27,-2.56,2.54,3.96,3.44,.526,not pro)
    for a in [-1,1]:
        X=9.27+a*1.65
        for j in range(16):
            B(X,-2.56+(j-7.5)*.166,2.51,.172,.166,.555-.05*abs(j-7.5),'oak')
        B(X,-2.56,1.27,.201,1.219,.791,'old')
        for j in range(6):B(X+a*.129,-2.56,1.314+.113*j,.093,1.129,.057,'wood')
    m.rot(9.27,-4.895,.567,.61,2.13,.083,'board',(.436,0,0))
    for j in range(9):B(9.27,-5.735+.21*j,.221+.098*j,.605,.047,.084,'oak')
    m.group('Hens')
    for i in range(11):
        x=m.rand.uniform(7.38,10.92);y=m.rand.uniform(-7.99,-5.97)
        C(x,y,.124,.027,.209,'brass',6)
        m.oval(x,y,.397,.162,.214,.139,m.rand.choice(['clay','cream','wood']),8)
        m.oval(x,y-.166,.55,.087,.087,.095,'cream',8)
        R((x,y-.219,.56),(x,y-.341,.524),.05,'yellow',7,.012)
        C(x,y-.168,.632,.046,.05,'red')
    for k,part in m.parts.items():
        n=before_coop.get(k,0)
        part.vertices[n:]=[(x+.507,y,z) for x,y,z in part.vertices[n:]]
    if not pro:
        m.group('Grazing yard')
        B(-6,-6.27,.13,9.28,5.6,.037,'grass',.109)
        for a in (-1,1):fence(m,(-6+4.64*a,-9.07),(-6+4.64*a,-3.47))
        fence(m,(-10.64,-9.07),(-1.36,-9.07))
        cow(m,-5.98,-6.81,pi/2)
        tank(m,-7.1,7.88,4.43,1.64,2.08,'galv',.47,4.31)
        m.roundpipe([(-7.1,7.88,4.42),(-7.1,7.88,1.21),(-7.1,5.44,1.21)],.112)
        bench(m,3.68,-6.92,.34,2.05,1.51)
        barrel(m,3.68,-6.92,1.291,.432,1.18)
        m.group('Butter churn',(3.68,-6.92,2.44))
        C(3.68,-6.92,2.15,.064,1.04,'board')
        B(3.68,-6.92,3.157,.52,.076,.098,'oak')
    else:
        m.group('Glass milk room')
        pad(m,5.55,3.82,4.35,-4.11,'paving',.218)
        for x in [1.65,4.35,7.05]:
            B(x,-5.838,.21,.142,.123,3.1,'gun')
            B(x,-4.22,3.02,.139,3.45,.18,'steel')
        for a in (-1,1):
            open_wall(m,a,4.35+a*2.7,-5.853,-2.81,.21,3.23,'cream',[(-4.684,.55,2.081,2.388,4,3)])
        open_wall(m,0,-5.837,1.65,7.05,.212,3.22,'cream',[(3.01,.55,2.485,2.391,3,2),(5.69,.55,2.484,2.391,3,2)])
        roof(m,4.35,-4.54,3.21,5.81,3.23,.33,'steel')
        for x in [2.57,4.23,5.87]:
            tank(m,x,-4.25,.51,.69,1.62,'silver',.18,.28)
            m.roundpipe([(x,-4.25,2.3),(x,-4.25,2.77),(1.01,-4.25,2.77),(1.01,-2.72,2.77)],.058)
        R((2.33,-6.937,1.393),(5.89,-6.937,1.393),.753,'silver',36)
        for x in [2.33,5.89]:
            m.oval(x,-6.937,1.393,.315,.751,.75,'galv',24)
            m.ring(x,-6.937,1.393,.751,.043,'steel','X')
            B(x,-6.937,.337,.323,1.04,.544,'gun')
        m.roundpipe([(4.11,-6.93,2),(4.11,-6.93,2.44),(4.11,-4.25,2.44),(4.11,-4.25,2.18)],.072)
        rail(m,(2,-8.04,.34),(6.42,-8.04,.34))
        tank(m,-8.93,-5.53,3.75,1.906,3.66,'galv',1.03,3.61)
        C(-8.93,-5.53,2.18,.369,1.566,'steel',40,1.899)
        ladder(m,-8.93,-7.51,.14,7.51)
        m.roundpipe([(-8.93,-5.53,2.18),(-8.93,-5.53,1.39),(-8.93,-1,1.39)],.175)
        m.group('Fish raceways')
        for i in range(3):
            x=-5.79+6.373*i
            B(x,7.76,.116,6.34,3.63,1.67,'concrete')
            B(x,7.76,1.78,5.91,3.22,.076,'water')
            for a in [-1,1]:
                B(x+a*3.061,7.76,1.78,.18,3.61,.27,'concrete')
                B(x,7.76+1.71*a,1.78,6.28,.14,.28,'concrete')
            m.roundpipe([(x,9.42,1.63),(x,9.42,2.39),(x,8.32,2.39),(x,8.32,2.11)],.084)
            for r in [.25,.42,.696]:m.ring(x,8.28,1.855,r,.018,'bright')
        m.group('Cooler pump drive',(6.566,-6.933,1.212))
        motor(m,6.441,-6.933,.38,.72,'green')
    m.group('Run wire')
    for x in [7.577,11.837]:
        for i in range(7):
            R((x,-8.41,.22+i*.16),(x,-.68,.22+i*.16),.009,'gun',5)
        for j in range(41):C(x,-8.42+j*.19,.17,.008,1.09,'gun',5)
    for i in range(7):R((7.567,-8.41,.22+i*.16),(11.847,-8.41,.22+i*.16),.008,'gun',5)
    m.group('Corral details')
    for j in range(425):
        x=m.rand.uniform(-11.6,11.6);y=m.rand.uniform(-9.65,-3.73)
        if -1<x<6.7:continue
        m.rot(x,y,.17,.162,.078,.027,m.vary('grass' if not pro and x<0 else 'soil'),(0,0,x*y))
    if pro:
        for j in range(24):
            m.rot(-9.55+j*.743,-.12,5.574,.738,.806,.047,'straw',(.23,0,0))
        m.group('Dairy controls')
        for x in (2.57,4.23,5.87):
            gauge(m,x,-4.957,1.763,.143)
            valve(m,x,-4.979,1.176,.161)
            R((x,-4.731,1.176),(x,-4.983,1.176),.064,'steel')
        m.roundpipe([(5.89,-6.934,1.36),(6.43,-6.934,1.36),(6.43,-6.934,.912)],.064,'steel')
        for j in range(3):
            x=3.098+j*.82
            m.ring(x,-6.937,1.393,.752,.015,'galv','X')
        B(4.098,-6.931,2.043,.723,.663,.151,'steel',.045)
        for a in (-1,1):
            x=-8.93+1.427*a
            for b in (-1,1):
                y=-5.53+1.453*b
                B(x,y,.157,.168,.176,3.545,'gun')
                m.beam((x,y,.461),(x-1.037*a,y,1.523),.108,.12,'steel')
                B(x,y,.128,.46,.461,.239,'concrete')
        for h in (2.662,3.439,4.216,4.993,5.77,6.547,7.324):
            m.ring(-8.93,-7.826,h,.443,.028,'yellow')
        for j in range(7):
            t=pi*j/6
            C(-8.93+.442*cos(t),-7.826-.442*sin(t),2.64,.019,4.731,'yellow')
        for i in range(13):
            a=pi*(i/12)
            C(-8.93+1.894*cos(a),-5.53-1.894*sin(a),7.368,.024,.699,'yellow')
            if i:
                b=a-pi/12
                for h in (7.719,8.066):
                    R((-8.93+1.894*cos(a),-5.53-1.894*sin(a),h),(-8.93+1.894*cos(b),-5.53-1.894*sin(b),h),.026,'yellow')
        for x in [2.52,4.27,6.1]:
            R((x,-5.46,3.21),(x,-5.46,2.82),.035,'gun')
            m.lamp(x,-5.46,2.61,137,'cool')

        B(4.35,-5.84,2.38,5.51,.107,.083,'silver')
        B(4.35,-5.84,.46,5.51,.107,.083,'silver')
        for x in [-2.59,3.79,7.31]:B(x,7.747,1.84,.21,3.69,.692,'concrete')
        tank(m,-9.87,7.68,3.25,1.19,2.77,'steel',.35,3.13)
        m.roundpipe([(-9.89,7.68,6.28),(-9.89,7.68,6.89),(-8.14,7.68,6.89),(-8.14,7.68,2.21),(-8.14,6.69,2.21)],.103)
        for x in [-10.14,-7.69]:
            m.beam((x,-6.66,.21),(x,-4.39,3.74),.154,.153,'gun')
    else:
        for key in ['Back and gables','Portal and fascia']:
            part=m.parts[key]
            part.finishes[:]=['814839'+q[4:] if q.startswith('wood') else q for q in part.finishes]
        for x in [-9.64,7.64]:wall(m,x,1.32,.17,9.13,.941,'stone',True)
        for x in [-9.12,-4.74,1.34,7.1]:
            wall(m,x,-3.35,.17,.83,.866,'stone')
        B(-7.1,7.88,4.27,3.71,3.62,.23,'old')
        for a in (-1,1):
            m.beam((-8.31,7.88+a*1.23,.13),(-5.89,7.88+a*1.23,4.4),.18,.18,'wood')
            m.beam((-5.89,7.88+a*1.23,.13),(-8.31,7.88+a*1.23,4.4),.18,.18,'wood')
            for b in (-1,1):B(-7.1+1.21*a,7.88+1.23*b,.13,.253,.24,4.19,'oak')
        bench(m,3.82,-2.4,.16,3.28,1.16)
        for i in range(4):can(m,2.64+i*.676,-2.46,1.118)
        for i in range(3):B(-7.78+1.14*i,-3.15,.22,1.07,.69,.684,m.vary('C69242'),.052)
    m.group('Stall hardware')
    R((-4.61,-2.87,2.418),(1.14,-2.87,2.418),.067,'silver' if pro else 'steel')
    for x in (-3.71,-1.75,.21):
        for a in (-1,1):
            X=x+.683*a
            C(X,-3.417,.765,.033,1.597,'gun')
            R((X,-3.417,2.339),(X,-2.87,2.41),.044,'steel')
            C(X,-3.417,1.447,.073,.144,'brass')
            R((X,-3.417,1.592),(x+.407*a,-3.413,1.108),.033,'silver')
        if pro:
            m.roundpipe([(x+.573,-2.876,2.442),(x+.573,-2.876,1.811),(x+.573,-2.156,.629),(x+.244,-1.891,.633)],.029,'rubber')
            C(x+.572,-2.876,2.055,.096,.195,'silver')
            m.box(x+.653,-3.516,1.921,.219,.087,.293,'gun')
            m.box(x+.653,-3.574,2.074,.156,.042,.065,'teal')
    if not pro:
        m.group('Projecting hay store')
        for X in (-8.693,-4.941):
            B(X,-4.511,.16,.166,.166,3.271,'old')
            B(X,-4.511,.123,.36,.345,.476,'stone')
            m.beam((X,-4.693,3.222),(X,-2.753,3.81),.176,.156,'oak')
            m.beam((X,-4.511,2.589),(X,-3.818,3.437),.11,.123,'wood')
        for j in range(5):
            B(-6.805,-4.641+.377*j,3.253+.113*j,4.176,.116,.118,'oak')
            for i in range(12):
                m.rot(-8.771+i*.357,-4.632+.377*j,3.428+.113*j,.349,.438,.052,m.rand.choice(('555763','696866','494B50')),(.329,0,0))
        for j in range(3):
            for i in range(2):
                X=-7.926+j*1.123
                B(X,-3.85,.178+i*.683,1.082,1.081,.674,m.vary('straw'),.046)
                for a in (-1,1):B(X+a*.326,-3.855,.174+i*.683,.039,1.103,.689,'oak')
        # Keep a churn and pails in the hand-milking bay.
        for i in range(2):can(m,-.796+i*.65,-4.385,.167)
    else:
        pad(m,7.073,2.84,-2.734,-5.158,'paving',.263)
        pad(m,4.924,5.539,-8.761,-5.7,'concrete',.149)
        rail(m,(-6.176,-6.49,.263),(-3.687,-6.49,.263))
        rail(m,(-2.321,-6.49,.263),(-1.062,-6.49,.263))
        rail(m,(-6.176,-6.49,.263),(-6.176,-3.829,.263))
        m.group('Raceway inlet and overflow')
        cells=m.parts['Fish raceways']
        cells.vertices=[(x,y,z+1.033 if z>.12 else z) for x,y,z in cells.vertices]
        for x in (-5.79,.583,6.956):
            for j in range(57):
                a=m.rand.random()*tau;r=m.rand.uniform(.048,.609)
                m.oval(x+r*cos(a),8.28+r*sin(a),2.893+m.rand.random()*.133,.052,.046,.059,'bright',7)
            R((x,8.318,3.16),(x,8.318,2.876),.076,'lightglass')
            for j in range(9):
                B(x-.448+j*.11,6.311,2.891,.065,.329,.052,'steel')
        R((-8.104,9.44,3.267),(7.011,9.44,3.267),.097,'galv')
        m.roundpipe([(-8.104,9.44,3.267),(-8.104,7.679,3.267),(-9.527,7.679,3.267)],.097,'steel')
        for x in (-8.942,-2.59,3.79,10.017):B(x,7.751,2.027,.186,3.615,1.073,'concrete')
        ladder(m,10.176,7.683,.13,3.543)
