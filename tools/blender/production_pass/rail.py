from works import *
from rail_shell import shell,covers,fittings,portal_doors

def bogie(m,x,y,z,r,steam):
    R=m.rod
    R((x-1.092,y,z),(x+1.092,y,z),.136,'iron')
    for a in [-1,1]:
        X=x+a*.758
        if steam:wheel(m,X,y,z,r-.084,'gun','X')
        else:R((X-.104,y,z),(X+.104,y,z),r-.054,'gun',28)
        m.ring(X,y,z,r-.041,.069,'steel','X')
        m.ring(x+a*.682,y,z,r,.042,'iron','X')
        R((X,y,z),(X+.263*a,y,z),.147,'steel',18)
        if steam:R((X+a*.21,y,z),(X+a*.244,y+.292,z-.197),.074,'red')

def engine(m):
    B=m.box;R=m.rod;C=m.cyl;g=m.g
    x=-2.24;y=-10.945 if g==1 else -10.113
    m.group('Rail vehicle')
    B(x,y+6.483,1.408,2.872,12.629,.362,'iron')
    B(x,y,1.224,2.906,.369,.438,'power' if g==1 else 'gun')
    B(x,y-.292,.815,.347,.868,.278,'gun')
    for a in [-1,1]:
        X=x+a*1.041
        R((X,y,1.442),(X,y-.529,1.442),.143,'gun')
        R((X,y-.563,1.442),(X,y-.617,1.442),.268,'iron')
        B(X,y+.116,1.729,.408,.467,.447,'gun')
        R((X,y-.152,1.934),(X,y-.218,1.934),.147,'lamp')
    if g==1:
        for Y in [.88,2.118,9.213,10.491]:bogie(m,x,y+Y,.878,.487,False)
        for Y in [3.452,5.045,6.638,8.231]:bogie(m,x,y+Y,1.111,.72,True)
        for a in [-1,1]:
            X=x+1.082*a
            B(X,y+5.873,.844,.098,5.057,.131,'silver')
            R((X,y+1.952,1.227),(X,y+5.23,.941),.074,'power')
            B(X,y+4.712,1.816,.559,8.16,.117,'gun')
        R((x,y+.577,3.124),(x,y+9.413,3.124),1.277,'iron',48)
        for i in range(7):m.ring(x,y+.612+i*1.338,3.124,1.28,.038,'steel','Y')
        m.oval(x,y+.563,3.124,1.255,.277,1.255,'gun',32)
        for j in range(26):
            a=tau*j/26;u=x+1.173*cos(a);v=3.124+1.173*sin(a)
            R((u,y+.586,v),(u,y+.343,v),.043,'silver',8)
        valve(m,x,y+.215,3.124,.428,'steel')
        B(x,y+.276,3.076,1.934,.081,.082,'iron')
        for X in [x-.956,x+.956]:C(X,y+.308,2.774,.067,.716,'steel')
        C(x,y+1.68,4.278,.368,1.216,'iron',24,.477)
        C(x,y+1.68,5.456,.534,.18,'gun')
        C(x,y+1.68,5.633,.418,.008,'black')
        for Y in [3.812,6.459]:
            C(x,y+Y,4.172,.476,.813,'gun')
            m.oval(x,y+Y,4.981,.476,.476,.284,'gun')
        for a in [-1,1]:
            X=x+1.293*a
            R((X,y+.819,3.34),(X,y+9.641,3.34),.042,'brass')
            for j in range(12):R((X,y+1.191+j*.679,3.34),(X-.23*a,y+1.191+j*.679,3.34),.026,'brass')
        B(x,y+10.81,1.756,3.045,3.432,3.512,'green')
        B(x,y+10.811,5.24,3.357,3.853,.142,'gun')
        for a in [-1,1]:window(m,x+a*1.561,y+10.751,3.536,2.421,1.352,True,'gun',3,1)
    else:
        for Y in [1.215,2.672,4.124,8.727,10.17,11.619]:bogie(m,x,y+Y,.949,.562,False)
        B(x,y+6.555,1.556,3.084,12.782,1.398,'blue',.218)
        B(x,y+6.559,2.87,3.109,12.769,2.067,'galv',.216,.948)
        B(x,y+6.56,4.846,2.922,12.171,.294,'steel',.167,.842)
        for a in [-1,1]:
            m.rot(x+a*.674,y+.287,3.885,1.201,.119,1.442,'glass',(-.155,0,0))
            R((x+a*1.286,y+.095,3.16),(x+a*.396,y+.179,3.845),.029,'iron')
            window(m,x+a*1.55,y+1.316,3.392,1.359,1.079,True,'gun',2,1)
            for j in range(4):
                u=y+3.307+j*2.151
                B(x+a*1.536,u,3.09,.095,1.753,1.342,'gun')
                for k in range(10):B(x+a*1.598,u,3.17+k*.121,.087,1.682,.039,'steel')
            B(x+1.16*a,y+.115,2.113,.366,.144,.316,'silver')
        B(x,y+.099,2.667,2.833,.118,.149,'cream')
        for a in [-1,1]:
            X=x+.637*a
            for dy in [0,1.5]:C(X,y+2.336+dy,5.081,.132,.311,'power')
            for dy,z,dy2,z2 in [(2.33,5.318,4.04,5.838),(4.04,5.838,2.737,6.361)]:
                m.beam((X,y+dy,z),(X,y+dy2,z2),.087,.094,'red')
        B(x,y+2.737,6.337,2.442,.156,.103,'black')

def build(m):
    old=m.g==1;B=m.box;C=m.cyl;R=m.rod
    extra=(m.d-16)/2
    pad(m,m.d-.23,24.731,0,2.433)
    f=shell(m)
    m.views=[('workshop',(1,.079,.114),()),('windows',(.382,1,.17),()),('roof',(.473,.619,1.253),())]
    if old:
        monitor_roof(m,0,2.212,9.864,m.d-1.196,22.641,4,1.74)
    else:
        for a in [-1,1]:C((6.854+extra)*a,f,10.321,.104,.383,'teal')
    portal_doors(m,f,m.d-4)
    covers(m)
    m.group('Rail entry')
    for j in range(45):
        y=-14.481+j*.62
        B(-2.24,y,.023,2.741,.261,.197,'oak')
        for a in [-1,1]:B(-2.24+.764*a,y,.214,.299,.185,.057,'steel')
    for a in [-1,1]:
        X=-2.24+.765*a
        B(X,-.689,.219,.159,28.519,.162,'gun')
        B(X,-.689,.369,.131,28.519,.034,'silver')
    markings(m,2.847,-.237,3.941,18.461)
    engine(m)
    m.group('Runway')
    gantry_rails(m,0,1.776,6.414,12.174+2*extra,21.061)
    hoist(m,0,-7.456,7.191,12.547+2*extra,1.086,'power' if old else 'yellow',3.231,True)
    m.group('Bogie staging')
    if old:
        for j in range(3):
            h=.228+j*1.576
            B(3.517,-6.512,h,3.051,3.717,.108,'gun')
            for y in [-7.344,-5.677]:bogie(m,3.537,y,h+.807,.664,True)
        feet(m,3.52,-6.517,.115,2.942,3.573,4.687,'gun')
    else:
        for y in [-7.956,-3,.832]:
            B(3.334,y,.113,2.741,.577,1.068,'yellow')
        for a in [-1,1]:
            x=3.334+a*.91
            for z in [1.221,3.119]:B(x,-3.789,z,.145,10.107,.147,'galv')
            for j in range(10):
                y=-8.761+j
                m.beam((x,y,1.313+1.816*(j%2)),(x,y+1,3.129-1.816*(j%2)),.134,.132,'silver')
                B(3.334,y,1.231,1.998,.139,.134,'steel')
    for a in [-1,1]:
        B(a*(5.377+extra),-8.869,.105,.237,.245,1.586,'yellow')
        C(a*3.821,-7.639,6.317,.049,3.495,'gun')
        m.lamp(a*3.821,-7.639,6.06,618,'lamp' if old else 'cool')
    cabinet(m,4.941,-2.818,.135,1.2)

    m.group('End framing')
    if old:
        for a in [-1,1]:
            m.beam((a*(6.315+extra),f-.117,7.869),(a*(3.771+extra),f-.117,9.127),.174,.238,'iron')
            m.beam((a*(6.315+extra),f-.117,7.832),(a*(4.529+extra),f-.117,8.469),.128,.141,'power')
        for i in range(59):
            u=i/29-1
            m.rot((6.228+extra)*u,f-.174,9.584-1.066*u*u,.276,.269,.33,m.vary('brick'),(0,u*.332,0))
        C(.315,-4.167,3.047,.047,3.662,'gun')
        m.lamp(.315,-4.167,2.815,252)
    else:
        for a in [-1,1]:
            for j in range(82):
                y=-8.667+.267*j
                B(a*(7.15+extra),y,.427,.061,.046,2.934,'B3B7B8')
                B(a*(7.15+extra),y,4.413,.061,.046,1.362,'B3B7B8')
            B(a*(7.303+extra),2.217,3.233,.158,22.162,1.279,'32658C')
            for j in range(2):
                X=a*(3.302+.495*j)
                m.roundpipe([(X,-6.816,10.096),(X,-6.816,10.428),(X,11.634,10.428),(X,11.634,10.066)],.139)
    for a in [-1,1]:
        for j in range(5):B(a*5.881,-6.56+j*3.886,5.785,.117,2.622,.126,'cool')
    fittings(m)
    east_facing(m)
