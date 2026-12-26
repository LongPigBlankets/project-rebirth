"""Board placement, reflow and optical inspection. Both lines share an output."""
from manufacturing_line import *
from fabrication import transfer
from electronics_hall import glass
from factory_stock import place

LINES=(-18.6,4.9)
X=14.16
Z=1.52
WIDTH=2.52
HALF=WIDTH/2
ROWS=('Front','Rear')

def ground(m):
    m.group('Jointed apron')
    m.box(0,0,0,40,60,.084,'mortar')
    for i in range(10):
        for j in range(15):
            m.box(i*4-18,j*4-28,.084,3.981,3.982,.026,m.vary('paving'),.007)
    m.group('Walkways')
    for y in LINES:
        for s in SIDES:
            m.box(-.438,y+s*6.684,.11,23.128,.14,.016,'gantry')
            v=y+s*4.167
            m.box(14.163,v,.11,4.33,.14,.013,'gantry')
        m.box(-11.931,y,.11,.14,13.462,.014,'gantry')
    for x in (11.028,16.848):
        for a,b in ((-26.97,-20.376),(-16.733,-3.461),(-3.461,2.873),(6.639,11.66)):
            if x>16 and a<0<b:continue
            m.box(x,(a+b)/2,.11,.124,b-a,.013,'gantry')
    for x,y in ((-8.341,-27.3),(7.23,-27.3),(-6.29,-6.883),(7.229,-6.883)):
        m.box(x,y,.11,2.851,.824,.022,'iron')
        for j in range(23):m.box(x-1.333+.121*j,y,.133,.053,.811,.022,'steel')

def enclosure(m,y):
    m.group('Glazed cells')
    # Leave open transit slots at the outfeed and a pair of sliding access doors.
    for s in SIDES:
        v=y+5.66*s
        for i in range(7):
            u=-11.161+3.577*i
            m.box(u,v,.11,.134,.152,6.71,'galv')
            m.box(u,v,.11,.236,.23,.288,'gun')
            if i<6:
                glass(m,u+1.789,v,.315,3.462,.011,6.39)
                if i in (1,2) and s==-1:
                    m.box(u+(.16 if i==2 else 3.417),v-.111,1.029,.047,.124,.923,'steel')
                if s==1 and i in (3,4):
                    # Cut the safety roof around each flanged exhaust penetration.
                    x=(.574,3.868)[i-3]
                    left,right=u+.054,u+3.524
                    for a,b in ((left,x-.316),(x+.316,right)):
                        glass(m,(a+b)/2,y+2.827,6.783,b-a,5.54,.014)
                    for a,b in ((.057,.548),(1.18,5.597)):
                        glass(m,x,y+(a+b)/2,6.783,.632,b-a,.014)
                    m.box(x,y+.864,6.766,.845,.845,.069,'steel')
                else:glass(m,u+1.789,y+2.827*s,6.783,3.47,5.54,.014)
        for h in (.161,6.683):
            m.box(-.429,v,h,21.697,.171,.138,'steel')
        u=-11.16 if s<0 else 10.302
        for d in (-5.65,-1.583,1.583,5.65):
            m.box(u,y+d,.11,.127,.129,6.629,'steel')
        for q in SIDES:
            glass(m,u,y+3.612*q,.31,.012,3.96,6.392)
        bottom=2.855 if s>0 else .311
        glass(m,u,y,bottom,.012,3.1,6.672-bottom)
        m.box(u,y,bottom-.092,.169,3.243,.127,'steel')
        m.box(u,y,6.672,.171,11.483,.164,'steel')
    for i in range(1,6):m.box(-11.161+3.577*i,y,6.697,.118,11.28,.124,'steel')
    m.box(-.43,y,6.685,21.51,.118,.135,'steel')

def signal(m,x,y,h):
    m.cyl(x,y,h,.094,.677,'steel',12)
    for i,k in enumerate(('gun','teal','yellow','railred','gun')):
        m.cyl(x,y,h+.55+.166*i,.141,.166,k,16)

def cabinet(m,x,y,z,w,d,h,k):
    m.box(x,y,z,w,d,h,k,.116)
    m.box(x,y-d/2-.029,z+.147,w-.259,.061,h-.313,'casework',.048)
    m.box(x,y-d/2-.079,z+h-.354,.497,.043,.109,'gun')
    for j in range(5):m.box(x,y-d/2-.075,z+.231+.09*j,w*.548,.032,.032,'steel')

def controls(m,x,y,z):
    m.box(x,y,z,1.102,.166,1.492,'graphite',.076)
    m.box(x,y-.099,z+.481,.944,.049,.854,'glass')
    for i in range(5):m.box(x-.137,y-.129,z+.598+.121*i,.497,.014,.031,'lightglass')
    for i,k in enumerate(('teal','ink','gantry','red')):
        u=x-.362+i*.245
        m.rod((u,y-.073,z+.232),(u,y-.154,z+.232),.077,k,14)

def placement(m,y,label):
    m.group(label+' placement machine')
    m.box(-5.123,y,.11,7.492,5.833,.344,'ink',.09)
    m.box(-5.123,y,.454,7.389,5.748,.928,'pcbline',.09)
    m.box(-5.123,y,1.382,7.09,5.475,.136,'gun')
    for s in SIDES:
        u=-5.114+s*2.919
        m.box(u,y+1.75,1.518,1.433,2.04,3.717,'casework',.155)
        m.box(u,y-1.717,1.518,1.433,2.095,3.717,'casework',.155)
        m.box(u,y,3.179,1.436,3.42,2.054,'casework')
        controls(m,u,y-2.788,2.403)
        signal(m,u,y-1.842,5.229)
        for j in range(3):
            m.box(u,y-2.782,1.729+.102*j,.683,.037,.036,'gun')
        m.box(-5.123,y+s*1.532,4.451,5.434,.219,.331,'steel')
    for s in SIDES:
        x=-5.114+s*2.919
        m.box(x,y-2.897,.493,1.331,.079,.781,'deepteal')
        m.box(x,y-2.946,.873,.633,.056,.106,'galv')
    m.box(-5.123,y+2.567,1.52,4.409,.248,3.638,'deepteal')
    for j in range(8):m.box(-5.123,y+2.36,1.718+j*.397,4.349,.186,.071,'steel')
    for z in (3.647,4.14):
        m.rod((-7.602,y,z),(-2.646,y,z),.142,'machined',24)
    m.box(-5.123,y,4.388,4.976,.589,.197,'ink')
    m.box(-5.123,y-1.207,1.519,4.383,.154,.219,'steel')
    m.box(-5.123,y+1.207,1.519,4.383,.154,.219,'steel')
    place(m,'printed_circuit_board',-5.12,y,1.52,1.985,1.887,.147)
    # Component reels share a payout axle. Tape passes over the feeder comb.
    m.rod((-7.417,y-3.609,1.532),(-2.841,y-3.609,1.532),.108,'silver')
    for i in range(12):
        x=-7.116+i*.359
        m.rod((x-.095,y-3.609,1.532),(x+.095,y-3.609,1.532),.732,'rubber',24)
        for s in SIDES:
            u=x+s*.114
            m.rod((u-.025,y-3.609,1.532),(u+.025,y-3.609,1.532),.788,'casework' if i%3 else 'iron',32)
            m.rod((u-.03,y-3.609,1.532),(u+.03,y-3.609,1.532),.451,'gun',20)
        m.box(x,y-2.544,1.524,.283,1.79,.373,'ironcast')
        m.box(x,y-3.125,1.887,.208,.292,.089,'gantry')
        m.beam((x,y-3.68,2.259),(x,y-1.421,1.836),.097,.024,'liner')
    for s in SIDES:
        x=-5.128+s*2.203
        m.box(x,y-3.55,.418,.119,.213,1.252,'steel')
        m.box(x,y-3.351,.214,.148,1.541,.251,'gun')
    m.group(label+' pick head',(-5.123,y,3.6))
    m.box(-5.123,y,2.85,1.274,1.387,1.561,'graphite',.112)
    m.box(-5.123,y-.705,2.991,1.083,.103,1.169,'galv',.038)
    m.box(-5.123,y-.756,3.319,.996,.086,.571,'ink')
    for j in range(5):
        x=-5.123+(j-2)*.209
        m.cyl(x,y,2.263,.081,.628,'inox',12)
        m.cyl(x,y,2.097,.049,.177,'brass',12)
    m.roundpipe([(-5.31,y,4.4),(-5.31,y,5.68),(-4.073,y,5.68),(-4.073,y,4.513)],.136,'rubber',.411)
    m.roundpipe([(-5.31,y-.137,4.4),(-5.31,y-.137,5.68),(-4.073,y-.137,5.68),(-4.073,y-.137,4.513)],.04,'tool',.411)
    m.group(label+' feed magazine')
    m.box(-9.917,y,.11,1.755,2.711,.247,'gun')
    for i in range(9):
        m.box(-9.917,y,.357+.31*i,1.667,2.44,.093,'iron')
        m.box(-9.917,y,.454+.31*i,1.598,2.39,.125,'mats')
        for j in range(5):m.box(-10.469+.28*j,y-1.199,.45+.31*i,.112,.035,.103,'brass')
    for s in SIDES:
        for q in SIDES:m.box(-9.917+s*.817,y+q*1.234,.346,.094,.101,2.825,'inox')

def oven(m,y,label):
    m.group(label+' reflow and extraction')
    m.box(2.146,y,.11,6.087,5.428,.241,'graphite')
    for j in range(4):
        u=-.123+j*1.515
        cabinet(m,u,y,.351,1.493,5.349,1.158,'casework')
        m.box(u,y,1.509,1.506,5.319,2.291,'ivory',.093)
        m.box(u,y-2.667,2.286,1.413,.075,.567,'casework')
        for k in range(9):
            m.box(u-.554+k*.139,y-2.711,2.39,.043,.037,.319,'gun')
        m.box(u,y,3.792,1.484,5.117,.131,'casing')
        m.box(u,y-2.73,1.793,.428,.119,.118,'gun')
    for s in SIDES:
        m.box(2.146+s*3.026,y,1.515,.095,2.13,1.159,'black')
    # Closed ducts lead from both oven zones into a filter enclosure behind each cell.
    for u in (.574,3.868):
        m.cyl(u,y+.864,3.91,.483,.472,'steel')
        m.roundpipe([(u,y+.864,4.27),(u,y+.864,7.698),(u,y+6.981,7.698),(u,y+6.981,3.466)],.303,'inox',.826)
        for z in (4.623,6.8):
            m.cyl(u,y+.864,z,.343,.116,'galv')
            m.cyl(u,y+6.981,z,.343,.116,'galv')
        for v in (2.367,4.791):
            m.rod((u,y+v,7.698),(u,y+v+.117,7.698),.344,'steel',24)
        m.box(u,y+5.65,6.802,.106,.24,.591,'steel')
    m.box(2.146,y+6.981,.11,4.69,1.899,.301,'concrete')
    m.box(2.146,y+6.981,.411,4.449,1.744,3.055,'deepteal',.173)
    for s in SIDES:
        m.box(2.146+s*1.08,y+6.98,3.466,1.981,1.455,.108,'steel')
        for i in range(15):
            m.box(2.146+s*2.234,y+6.98,.836+i*.131,.058,1.246,.071,'galv')
    m.group(label+' optical inspection')
    m.box(7.683,y,.11,3.747,4.864,1.308,'pcbline',.182)
    m.box(7.683,y-2.439,.311,3.269,.087,1.028,'casework',.038)
    m.box(7.683,y,1.418,3.691,2.525,.012,'rubber')
    for j in range(10):
        u=6.044+.364*j
        m.rod((u,y-1.231,1.475),(u,y+1.231,1.475),.045,'steel',12)
    m.box(7.683,y+1.641,1.418,3.747,.693,2.796,'pcbline',.116)
    for s in SIDES:
        u=7.683+s*1.677
        m.box(u,y-1.627,1.418,.389,.676,2.796,'pcbline',.088)
        m.box(u-s*.192,y-1.588,2.357,.051,.201,1.295,'cool')
        m.beam((u,y-1.62,3.661),(u-s*.693,y-1.62,4.239),.308,.344,'pcbline')
        m.box(7.683,y+s*1.247,4.071,3.31,.137,.124,'cool')
    m.box(7.683,y-1.803,3.935,3.493,.403,.381,'pcbline')
    m.box(7.683,y-1.812,1.384,3.439,.403,.133,'steel')
    for j in range(7):m.box(7.683+(j-3)*.243,y-2.498,.607,.118,.062,.079,'gun')
    m.box(7.683,y-2.504,.891,1.226,.072,.276,'glass')
    m.box(7.683,y,4.198,3.747,3.993,.471,'casework',.16)
    m.cyl(7.683,y,3.455,.319,.812,'gun')
    m.cyl(7.683,y,3.355,.236,.113,'glass')
    m.ring(7.683,y,3.365,.261,.023,'lamp','Z',20)
    signal(m,8.779,y-.988,4.664)
    for x in (-1.108,5.482):
        m.box(x,y,1.383,.931,2.243,.132,'gun')
        for q in SIDES:m.box(x,y+q*1.058,1.514,.909,.11,.149,'galv')

def lift_table(m,x,y):
    # Rollers aligned along Y transfer in X. Belts between rollers run in Y.
    m.box(x,y,.11,2.572,2.572,.212,'concrete')
    m.box(x,y,.322,2.376,2.376,.983,'ironcast',.109)
    for i in range(8):
        u=x+(i-3.5)*.318
        m.rod((u,y-1.272,1.411),(u,y+1.272,1.411),.109,'inox',16)
        if i<7:m.box(u+.159,y,1.302,.084,2.527,.218,'rubber')
    for q in SIDES:
        m.box(x+q*1.199,y,.421,.087,1.902,.713,'pcbline')
        m.box(x+q*1.199,y,.821,.171,.715,.101,'yellow')

def collection(m):
    m.group('Duplex collection conveyor')
    for y in LINES:
        lift_table(m,X,y)
        rollers(m,11.203,y,2.36,3.401,Z,True)
        lo,hi=sorted((0.,y))
        length=hi-lo-2*HALF
        v=(lo+hi)*.5
        m.box(X,v,1.224,2.483,length,.212,'ironcast')
        m.box(X,v,1.436,2.334,length,.084,'rubber')
        for s in SIDES:
            u=X+1.221*s
            m.box(u,v,1.335,.107,length,.221,'steel')
            for j in range(1+ceil(length/2.7)):
                r=v+(length-.41)*(j/ceil(length/2.7)-.5)
                m.box(u,r,.11,.359,.349,.108,'gun')
                m.box(u,r,.218,.128,.17,1.13,'steel')
                if s>0:m.box(X,r,.996,2.435,.137,.139,'graphite')
            v1=v+s*(length/2-.178)
            m.rod((X-1.238,v1,1.271),(X+1.238,v1,1.271),.156,'gun',16)
            m.box(X+1.311,v1,1.042,.316,.419,.348,'gantry',.079)
    lift_table(m,X,0)
    transfer(m,X+HALF,False)

def build(m):
    ground(m)
    for y,label in zip(LINES,ROWS):
        enclosure(m,y)
        placement(m,y,label)
        oven(m,y,label)
    collection(m)
