"""Three-storey electronics shop. Local north is the rear, all dimensions in metres."""
from fabrication import cladding, pitch
from manufacturing_machines import *
from manufacturing_rain import channel
from forming_hall import striplight, drain as downpipe
from factory_stock import place
from assembly_court import panes

palette.update(casework='E7E4D8',pcbline='237B80',deepteal='18494D',mats='2D825F',
               casing='AEBBC4',laminate='C1A57D',duct='A0A9B0',ink='1B2736',rooftrim='394E66',
               accent='FFA629',binblue='326799',binred='AC5733',bincream='BDADA2')
metals.update(('casework','pcbline','deepteal','casing','duct','ink','rooftrim','accent'))
FACE=13.85
PITCH=5.65
TOP=.11+3*PITCH

def glass(m,x,y,z,w,d,h):
    prev=m.m
    m.group('Window glass')
    m.box(x,y,z,w,d,h,'clear')
    m.m=prev

def shelves(m,x,y,z,index):
    m.group('Component shelves')
    for q in SIDES:
        for s in SIDES:m.box(x+q*1.416,y+s*.604,z,.087,.08,3.82,'gun')
    for j in range(4):
        h=z+.18+j*1.032
        m.box(x,y,h,2.919,1.25,.099,'galv')
        for k in range(3):
            u=x+(k-1)*.889
            mat=('binblue','binblue','gantry','binred','bincream','gun')[(2*j+index+k//2)%6]
            if j==3 and index%3==0:
                for i in range(4):
                    m.box(u-.27+i*.18,y,h+.1,.102,.91,.702,'mats')
                    m.box(u-.27+i*.18,y-.462,h+.645,.113,.026,.133,'brass')
                continue
            m.box(u,y,h+.1,.824,1.106,.571,mat,.038)
            m.box(u,y,h+.671,.864,1.139,.061,mat)
            m.box(u,y-.559,h+.401,.355,.028,.134,'graphite')
            m.box(u,y-.578,h+.41,.226,.014,.096,'paper')
    m.box(x,y+.624,z+.23,2.81,.051,3.38,'ironcast')

def workstation(m,x,y,z,floor,i):
    m.group('Hand assembly %d'%(floor+1))
    for s in SIDES:
        for q in SIDES:
            m.box(x+1.736*s,y+.82*q,z,.114,.136,1.213,'gun')
            m.box(x+1.736*s,y+.82*q,z,.204,.216,.093,'steel')
        m.box(x,y+s*.824,z+1.054,3.67,.132,.145,'steel')
    m.box(x,y,z+1.169,3.946,2.067,.132,'laminate',.042)
    m.box(x,y-.18,z+1.301,2.97,1.499,.026,'mats')
    for h in (.164,.555):
        m.box(x+1.201,y,h+z,.901,1.594,.367,'casing',.039)
        m.box(x+1.201,y-.836,h+z+.214,.532,.07,.048,'gun')
    # Heavy stool with pneumatic post and footrest
    u=x-.227
    v=y-1.754
    m.cyl(u,v,z,.104,.894,'steel')
    m.cyl(u,v,z+.828,.447,.165,'rubber',24)
    m.cyl(u,v,z+.983,.416,.039,'ink',24)
    for j in range(5):
        a=j*tau/5
        m.beam((u,v,z+.19),(u+.443*cos(a),v+.443*sin(a),z+.054),.074,.088,'gun')
    m.ring(u,v,z+.38,.279,.032,'inox','Z',16)
    # Adjustable task light with lit magnifier
    u=x-1.554
    v=y+.68
    m.cyl(u,v,z+1.301,.155,.223,'gun')
    path=[(u,v,z+1.51),(u-.056,v,z+2.621),(u+.94,y-.193,z+2.33)]
    for s in SIDES:m.tube([(a,b+s*.055,c) for a,b,c in path],.037,'casework')
    for a,b,c in path:m.rod((a,b-.119,c),(a,b+.119,c),.098,'silver')
    m.ring(u+.994,y-.211,z+2.291,.301,.073,'casework','Z',24)
    m.ring(u+.994,y-.211,z+2.249,.253,.033,'cool','Z',20)
    # Solder station, iron, tester and anti-static mat.
    m.box(x+1.551,y+.356,z+1.301,.563,.597,.45,'tool',.052)
    m.box(x+1.551,y+.049,z+1.459,.448,.03,.221,'gun')
    m.rod((x+1.46,y-.011,z+1.551),(x+1.46,y+.069,z+1.551),.073,'inox')
    m.tube([(x+1.67,y+.06,z+1.55),(x+1.807,y-.59,z+1.343),(x+1.42,y-.772,z+1.343),
            (x+1.117,y-.297,z+1.485)],.027,'rubber')
    m.rod((x+1.177,y-.44,z+1.41),(x+1.09,y+.12,z+1.732),.058,'iron')
    m.box(x+.347,y+.753,z+1.303,1.02,.465,.558,'casework',.044)
    m.box(x+.251,y+.511,z+1.42,.621,.028,.35,'glass')
    for j in range(3):m.box(x+.713,y+.49,z+1.411+.123*j,.106,.041,.043,'teal' if j==2 else 'silver')
    if floor==0 and i%2==0:
        for j in range(4):m.ring(x-.208,y-.221,z+1.374+j*.073,.507,.038,'copper' if j%2 else 'rubber','Z',16)
    else:
        good='personal_electronics' if floor==2 else 'integrated_electronics'
        place(m,good,x-.08,y-.253,z+1.328,1.32,1.09,.879 if floor==2 else .348)
    # Wall service and fume capture above the work area.
    if not i%2:
        m.cyl(x+.64,y+.421,z+3.09,.11,2.281,'gun',16)
        m.cyl(x+.64,y+.421,z+2.719,.429,.428,'ironcast',20,.124)
        m.cyl(x+.64,y+.421,z+2.695,.45,.046,'steel')

def air_handling(m,x):
    y=22.449
    z=TOP+.21
    m.group('Air handlers')
    for s in SIDES:
        m.box(x+s*2.86,y,z,.35,5.293,.348,'concrete')
    m.box(x,y,z+.348,7.804,5.119,.19,'gun')
    m.box(x,y,z+.538,7.679,5.023,2.837,'casing',.105)
    m.box(x,y,z+3.375,7.795,5.182,.139,'steel')
    for s in SIDES:
        u=x+s*1.824
        m.box(u,y-2.532,z+.701,3.361,.153,2.484,'graphite')
        for i in range(15):m.box(u,y-2.629,z+.796+i*.153,3.348,.17,.058,'galv')
        m.cyl(u,y,z+3.514,1.568,.241,'graphite',44)
        m.cyl(u,y,z+3.753,1.433,.046,'ink',44)
        for j in range(9):
            a=tau*j/9
            m.rot(u+.784*cos(a),y+.784*sin(a),z+3.819,1.137,.537,.045,'gun',(.17,0,a+.26))
        m.cyl(u,y,z+3.81,.287,.193,'steel')
        for j in range(6):m.ring(u,y,z+3.966,.29+j*.244,.026,'iron','Z',32)
        for j in range(4):
            a=j*pi/4
            m.rod((u-1.503*cos(a),y-1.503*sin(a),z+3.994),(u+1.503*cos(a),y+1.503*sin(a),z+3.994),.034,'galv')
        u=x+s*4.92
        m.box(u,y,z,1.794,2.111,.193,'steel')
        m.box(u,y,z+.193,1.311,1.658,2.403,'duct')
        m.box(x+4.331*s,y,z+1.467,2.317,1.663,1.233,'galv',.13)
        for h in (.327,1.199):m.box(u,y,z+h,1.383,1.732,.079,'steel')
        for j in range(2):m.box(x+s*(4.058+j*.689),y,z+1.396,.073,1.73,1.339,'steel')

def stair(m):
    m.group('External stairs')
    for u in (-19.13,-17.98,-13.63,-12.45):
        for v in (10.656,13.37):
            m.box(u,v,.11,.171,.173,11.32,'gun')
            m.box(u,v,.11,.415,.413,.315,'ironcast')
    for f in range(3):
        z=.11+PITCH*f
        m.box(-12.989,12.007,max(0,z-.191),1.555,3.017,.19 if f else .11,'steel')
        rail(m,(-13.712,10.566,z),(-12.263,10.566,z),1.134,'gantry')
        if f:rail(m,(-12.263,10.566,z),(-12.263,13.659,z),1.134,'gantry')
        m.box(-13.03,13.681,z,1.59,.165,2.892,'ironcast')
        m.box(-13.03,13.583,z,1.378,.071,2.733,'steel')
        m.box(-13.03,13.539,z+1.415,.761,.056,.879,'glass')
        m.box(-12.513,13.495,z+1.152,.087,.092,.371,'brass')
        striplight(m,-13.03,13.34,z+3.247,1.673)
        if f==2:break
        mid=z+PITCH/2
        m.box(-18.565,12.004,mid-.146,1.58,3.02,.146,'steel')
        rail(m,(-19.269,10.566,mid),(-19.269,13.493,mid),1.093,'gantry')
        for flight in range(2):
            y=11.235+flight*1.513
            a,b=(-13.684,-17.884) if flight==0 else (-17.884,-13.684)
            h=z+flight*PITCH/2
            for s in SIDES:
                v=y+.659*s
                m.beam((a,v,h-.032),(b,v,h+PITCH/2-.098),.11,.161,'gun')
                rail(m,(a,v,h+.09),(b,v,h+PITCH/2),1.079,'gantry')
            rail(m,(-19.29,10.56+flight*2.85,mid),(-17.884,10.56+flight*2.85,mid),1.09,'gantry')
            for i in range(15):
                u=a+(b-a)*(i+.5)/15
                m.box(u,y,h+PITCH*(i+1)/30-.072,.303,1.31,.072,'galv')
                m.box(u-(b-a)/31,y,h+PITCH*(i+1)/30-.069,.04,1.319,.074,'gantry')

def wing(m):
    start,end=-29.36,7.24
    cladding(m,True,-19.34,start,end,6.67,'workBrick')
    m.group('Low wing')
    m.box(-16.47,start,.11,6.019,.274,6.556,'endBrick')
    for j in range(-29,30):m.box(-16.47+j*.1,start,6.665,.1,.274,.874-.029*abs(j),'endBrick')
    m.box(-16.47,end,.11,5.923,.266,6.58,'ivory')
    m.box(-13.552,-11.06,.11,.275,36.61,1.58,'workBrick')
    for i in range(6):
        y=start+6.1*(i+.5)
        panes(m,-13.552,y,1.684,6.1,4.593,4,True)
        m.group('Low wing')
        m.box(-13.552,y-3.04,.11,.38,.211,6.586,'gun')
        m.box(-13.552,y,6.249,.276,6.109,.46,'rooftrim')
        shelves(m,-16.663,y,.11,i)
        striplight(m,-16.41,y,6.321,3.652)
    m.group('Low wing')
    m.box(-15.044,-29.566,.11,1.907,.158,3.123,'gun')
    m.box(-15.044,-29.691,.11,1.649,.124,2.927,'steel')
    m.box(-15.044,-29.772,1.482,.791,.035,.837,'glass')
    m.box(-14.506,-29.798,1.16,.08,.115,.492,'brass')
    striplight(m,-15.044,-29.672,3.47,1.81)
    m.box(-18.027,-29.561,2.62,1.967,.176,2.419,'iron')
    for j in range(14):m.box(-18.027,-29.68,2.661+j*.166,1.944,.155,.061,'steel')
    pitch(m,-16.47,-11.06,3.154,37.16,6.68,.911)
    for u in (-19.752,-13.18):downpipe(m,*channel(m,u,-29.61,7.429,6.657,.29,.205))
    for y in (-24.,-11.,2.):
        m.cyl(-16.47,y,7.49,.521,.394,'steel')
        for j in range(5):m.cyl(-16.47,y,7.83+j*.11,.605,.098,'galv',28,.466)
        m.cyl(-16.47,y,8.37,.622,.189,'inox',28,.287)

def hall(m):
    cladding(m,False,29.43,-19.38,19.38,TOP,'endBrick')
    for s in SIDES:cladding(m,True,19.38*s,FACE,29.43,TOP,'workBrick')
    cladding(m,False,FACE,-19.38,-11.858,TOP,'endBrick')
    for floor in range(3):
        z=.11+PITCH*floor
        m.group('Glazed shop')
        if floor:m.box(0,21.657,z-.319,38.71,15.524,.319,'concrete')
        m.box(3.717,FACE,z,31.286,.484,.29,'rooftrim')
        m.box(3.717,FACE,z+5.214,31.286,.651,.436,'rooftrim')
        m.box(3.717,FACE-.318,z+5.499,31.286,.093,.079,'galv')
        for j in range(6):
            m.box(-9.16+j*5.16,FACE+.334,z+4.826,3.471,.151,.116,'lamp')
        for j in range(9):
            u=-11.792+j*3.884
            m.box(u,FACE,z+.288,.131,.283,4.936,'gun')
            if j<8:glass(m,u+1.942,FACE+.076,z+.29,3.803,.012,4.924)
        for x in (-11.783,3.736,19.232):
            m.box(x,FACE,z,.279,.517,PITCH,'rooftrim')
            m.box(x,23.453,z,.393,.418,PITCH,'gun')
        for s in SIDES:
            m.box(3.742,17.627+s*.119,z+5.113,30.94,.179,.187,'duct')
        for x in (-6.16,3.683,13.442):
            for y in (15.087,21.987,27.25):
                m.box(x,y,z+4.961,6.9,.15,.414,'steel')
                striplight(m,x,y,z+4.827,6.21)
        for i,x in enumerate((-6.256,-1.443,3.675,8.789,13.686)):
            workstation(m,x,17.841,z,floor,i)
        for j,x in enumerate((-10.027,-5.611,-1.108,3.549,8.108,12.671,17.021)):
            shelves(m,x,21.891,z,floor+j)
        shelves(m,-10.036,17.023,z,floor+2)
        if floor:shelves(m,17.518,17.023,z,floor)
        for u in (-8.44,1.82,12.31):shelves(m,u,27.37,z,floor+6)
    m.group('Test server')
    m.box(17.555,16.901,.11,1.78,1.69,3.885,'ink',.081)
    for j in range(14):
        h=.312+.243*j
        m.box(17.555,16.036,h,1.56,.141,.204,'gun')
        m.box(17.635,15.956,h+.023,1.061,.034,.145,'ink')
        for k in range(3):m.box(16.898+k*.133,15.922,h+.075,.069,.034,.068,'teal' if (k+j)%4 else 'lamp')
    m.group('Warm deck and parapet')
    m.box(0,21.551,TOP,39.239,16.194,.21,'gun')
    for j in range(20):
        m.box(-18.525+1.95*j,21.55,TOP+.21,1.94,16.01,.032,m.vary('slate'))
    for s in SIDES:
        x=19.464*s
        m.box(x,21.53,TOP+.194,.267,16.122,.358,'rooftrim')
        m.box(0,21.53+s*7.945,TOP+.194,39.085,.22,.36,'rooftrim')
        rail(m,(x,13.677,TOP+.55),(x,29.411,TOP+.55),1.194,'gantry')
        rail(m,(-19.453,21.53+s*7.945,TOP+.55),(19.453,21.53+s*7.945,TOP+.55),1.194,'gantry')
        m.box(s*18.54,29.648,TOP-.09,.527,.486,.436,'galv')
        downpipe(m,s*18.54,29.765,TOP)
    for x in (-7.97,9.359):air_handling(m,x)
    for u in (-7.97,9.359):
        m.box(u,17.389,TOP+.236,1.671,1.673,.187,'steel')
        m.box(u,17.389,TOP+.423,1.491,1.508,1.879,'duct')
        m.box(u,18.649,TOP+1.203,1.484,2.566,1.064,'galv')
        for v in (17.069,18.479,19.541):m.box(u,v,TOP+1.167,1.537,.071,1.156,'steel')
    m.box(3.743,FACE-.241,TOP-.071,31.311,.471,.161,'steel')
    for s in SIDES:
        m.cyl(19.562*s,13.658,.11,.089,TOP,'silver')
        for z in range(1,17,3):m.cyl(19.562*s,13.658,z,.114,.059,'gun')
    stair(m)
    wing(m)
