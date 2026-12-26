"""Roller ways, assembly fixtures, two service jibs and stock handling."""
from manufacturing_machines import *

def rollers(m,x,y,w,l,top=1.03,cross=False):
    def pos(u,v,z):return (x+v,y+u,z) if cross else (x+u,y+v,z)
    def box(u,v,z,a,b,h,k):
        m.box(*pos(u,v,z),b if cross else a,a if cross else b,h,k)
    count=ceil(l/2.5)
    for s in SIDES:
        box(s*w/2,0,top-.35,.146,l,.29,'ironcast')
        box(s*w/2,0,top-.08,.138,l,.051,'steel')
        for i in range(count+1):
            v=(l-.38)*(i/count-.5)
            box(s*w/2,v,.11,.336,.332,.091,'gun')
            box(s*w/2,v,.193,.166,.18,top-.5,'steel')
            if s==1:box(0,v,top-.412,w,.133,.114,'gun')
    n=int(l/.38)
    for j in range(n):
        v=l*((j+.5)/n-.5)
        m.rod(pos(-w/2,v,top-.134),pos(w/2,v,top-.134),.134,'inox',16)
        m.rod(pos(-w/2-.088,v,top-.134),pos(w/2+.088,v,top-.134),.045,'gun',8)

def transfer_stations(m):
    """Recessed cross-transfer cassettes. Centre of sill matches the side port."""
    m.ends={}
    for s in SIDES:
        for v in (-30,30):
            key=('west' if s<0 else 'east')+('_north' if v>0 else '_south')
            m.group('Transfer station / '+key)
            m.box(s*18,v,.109,4,6,.068,'concrete',.033)
            rollers(m,s*18,v,2.57,3.8,1.52,True)
            m.box(19.902*s,v,1.423,.196,2.573,.097,'inox')
            for q in SIDES:
                y=v+q*1.542
                m.box(18.23*s,y,.14,3.54,.212,1.421,'ironcast')
                m.box(18.22*s,y,1.55,3.52,.222,.087,'yellow')
                m.box(19.842*s,y,1.553,.301,.268,2.504,'gun')
                # Guide channels for the attachment tongues.
                for t in SIDES:
                    m.box(19.949*s,y+t*.109,1.599,.102,.042,2.418,'gantry')
                for j in range(6):
                    m.rod((19.883*s,y,1.792+j*.392),(19.931*s,y,1.792+j*.392),.055,'inox',6)
                m.box(19.63*s,v+2.162*q,.32,.669,.677,.998,'graphite')
                m.box(19.941*s,v+2.162*q,.39,.028,.604,.914,'steel')
                for z,k in ((.641,'china'),(1.053,'railred')):
                    m.rod((19.953*s,v+2.162*q,z),(19.998*s,v+2.162*q,z),.148,k,16)
            m.box(s*19.791,v,4.039,.401,3.502,.238,'gun')
            m.box(s*19.809,v,3.848,.204,2.907,.181,'yellow')
            m.box(s*19.817,v,3.728,.208,2.837,.116,'rubber')
            m.box(s*19.772,v,1.02,.4,2.883,.385,'graphite')
            for q in SIDES:
                m.box(19.983*s,v+1.081*q,1.09,.03,.38,.12,'yellow')
            m.ends[key]=[s*20,v,1.52]

def jib(m,s,y):
    x=s*6.42
    m.group('Pedestal crane / %g'%y)
    m.box(x,y,.11,2.28,2.28,.324,'concrete',.082)
    m.cyl(x,y,.434,1.02,.174,'gun',32)
    for j in range(12):
        a=j*pi/6
        m.cyl(x+.861*cos(a),y+.861*sin(a),.608,.069,.143,'inox',6)
    m.cyl(x,y,.608,.591,6.19,'gantry',32)
    for z in (.62,5.36,6.64):m.cyl(x,y,z,.662,.189,'gantryweb',32)
    m.cyl(x,y,6.829,.49,.094,'steel')
    m.box(x-3.738*s,y,5.756,7.71,.44,.74,'gantry')
    for z in (5.691,6.496):m.box(x-3.738*s,y,z,7.8,.73,.104,'gantrylip')
    m.beam((x,y,4.99),(x-1.853*s,y,5.756),.354,.349,'gantry')
    for u in (1.61,4.934,7.28):
        m.box(x-u*s,y,5.76,.079,.61,.735,'gantryweb')
    m.box(x-7.488*s,y,5.533,.17,.812,.41,'iron')
    a=x-4.713*s
    m.box(a,y,5.371,.884,.92,.271,'gun')
    m.rod((a,y-.346,5.231),(a,y+.346,5.231),.31,'tool',20)
    for t in SIDES:
        m.box(a,y+t*.421,5.55,.5,.082,.431,'iron')
        m.rod((a+t*.187,y,5.23),(a+t*.034,y,4.608),.028,'black')
        m.rod((a,y,4.469),(a+t*.52,y,3.995),.031,'iron')
    m.rod((a,y-.075,4.673),(a,y+.075,4.673),.154,'tool',20)
    for t in SIDES:m.ring(a+t*.52,y,3.978,.092,.029,'gun','Y',14)
    m.ring(a,y,4.514,.127,.048,'steel','Y',16)
    m.cyl(a,y,3.578,.631,.465,'gun',32)
    for i in range(18):
        t=tau*i/18
        m.rot(a+.629*cos(t),y+.629*sin(t),3.81,.122,.092,.431,'steel',(0,0,t))
    m.cyl(a,y,4.038,.343,.012,'iron')

def motor(m,x,y,z,i):
    m.box(x,y,z,3.57,2.81,.264,'gun',.063)
    for s in SIDES:
        m.box(x+.62,y+s*.56,z+.264,1.765,.297,.348,'housing')
        for t in SIDES:m.cyl(x+.62+t*.727,y+s*.603,z+.612,.08,.095,'inox',6)
    h=z+1.284
    for s in SIDES:
        for t in SIDES:
            m.box(x+1.56*s,y+t*1.19,z+.264,.279,.225,.161,'yellow')
        if i<2:
            m.box(x+.596+s*1.05,y,z+.264,.18,1.45,.362,'gun')
    if i<2:
        m.rod((x-.59,y,h),(x+1.69,y,h),.627,'iron',32)
        for j in range(12):
            u=x-.39+j*.159
            m.rod((u,y,h),(u+.063,y,h),.698,'copper',32)
        for u in (x-.51,x+1.573):m.rod((u,y,h),(u+.122,y,h),.77,'steel',32)
    else:
        drive(m,x+.596,y,h,'housing',2.17,.88)
        m.box(x+.669,y-.1,h+.86,.762,.771,.332,'azure',.047)
    m.rod((x-1.45,y,h),(x-.39,y,h),.227,'steel')
    if i>=3:
        m.box(x-1.073,y,z+.264,1.126,1.852,1.844,'azure',.134)
        m.box(x-1.073,y-.92,z+.318,1.019,.116,1.574,'housing',.081)
        for r,d,k in ((.44,1.032,'gun'),(.365,1.108,'steel'),(.156,1.351,'machined')):
            m.rod((x-1.073,y-.91,h),(x-1.073,y-d,h),r,k,24)
        for t in SIDES:
            for k in range(4):
                a=x-1.073+t*.39
                b=z+.47+.381*k
                m.rod((a,y-.956,b),(a,y-1.05,b),.044,'inox',6)
        for j in range(6):
            a=tau*j/6
            u=x-1.073+.39*cos(a)
            zz=h+.39*sin(a)
            m.rod((u,y-1.031,zz),(u,y-1.085,zz),.037,'inox',6)

def bench(m,x,y,*,empty=False):
    m.box(x,y,.11,3.05,1.38,1.07,'gun',.066)
    m.box(x,y,1.18,3.27,1.571,.128,'wood')
    pattern=int(abs(x)+y)%3
    for i in range(3):
        u=x-1+i
        for j in range(3):
            m.box(u,y-.698,.26+.293*j,.933,.066,.26,'china')
            m.box(u,y-.738,.41+.293*j,.431,.057,.046,'silver')
        if empty:continue
        if pattern==0:
            m.cyl(u,y,1.31,.362,.177+i*.108,'steel')
            m.cyl(u,y,1.487+i*.108,.176,.074,'black')
        elif pattern==1:
            m.box(u,y,1.31,.84,.721,.33,'tool' if i==0 else 'sage',.052)
            m.box(u,y,1.641,.717,.58,.019,'iron')
            for t in SIDES:m.cyl(u+t*.18,y,1.66,.13,.134,'steel',8)
        else:
            m.cyl(u,y,1.31,.31,.096,'gun')
            m.cyl(u,y,1.406,.143,.432+i*.147,'machined')
    m.box(x,y+.636,1.301,3.112,.117,1.076,'iron')
    for j in range(11):
        m.box(x-1.237+j*.244,y+.538,1.633,.079,.12,.48+.25*sin(j),'galv')

def assembly(m):
    m.group('Motor line / roller conveyor')
    rollers(m,0,-6.5,3.36,29)
    for i in range(6):
        y=-18+i*5
        m.group('Motor / %02d'%i)
        motor(m,0,y,1.03,i)
    for s in SIDES:
        jib(m,s,-10.5 if s<0 else -.5)
        m.group('Fitting shop / %d'%s)
        for y in (-17,-4,6):
            bench(m,s*6.544,y)
            m.box(s*4.34,y,.11,.2,.21,1.22,'gun')
            console(m,s*4.34,y,1.33)
        for j in range(6):
            y=-18+5*j
            for d in SIDES:m.box(s*2.23,y+1.54*d,.11,.103,.121,1.97,'tool')
            for z in (.36,1.99):m.box(s*2.23,y,z,.087,3.09,.087,'tool')
            for i in range(11):m.box(s*2.23,y-1.4+i*.28,.45,.029,.038,1.54,'gun')
            for i in range(4):m.box(s*2.23,y,.75+.315*i,.036,3.05,.033,'gun')
    m.group('Tool stores')
    for x in (-12,12):
        for y in (-36,-24,-18,-10,-3,5):
            if x>0 and y>-16:continue
            if x<0 and y<-17:continue
            bench(m,x,y)
            m.box(x,y+2.43,.11,2.83,.974,2.763,'sage',.074)
            for j in range(3):
                u=x-1.396+j*.94+.463
                m.box(u,y+1.932,.203,.902,.047,2.541,'duck')
                for k in range(4):m.box(u,y+1.899,2.153+k*.112,.653,.036,.046,'graphite')
                m.box(u-.34,y+1.89,1.218,.072,.067,.249,'steel')
    m.group('Cross transfer / shuttle')
    # Motor beds stop before the pier. Rail transfer serves both test lines.
    for v in (8.57,11.25):
        m.box(0,v,.11,20.34,.298,.146,'graphite')
        m.box(0,v,.256,20.38,.184,.097,'inox')
        for s in SIDES:m.box(10.07*s,v,.291,.168,.386,.549,'yellow')
    for u in (-1.37,1.37):
        for v in (8.57,11.25):
            m.rod((u,v-.174,.576),(u,v+.174,.576),.223,'gun',20)
    m.box(0,9.916,.658,3.8,3.7,.206,'yellow')
    for j in range(10):
        m.rod((-1.69,8.189+.378*j,.928),(1.69,8.189+.378*j,.928),.102,'inox',16)
    motor(m,0,9.91,1.03,4)
    # Twin finishing and test tracks in the enclosed works.
    for s in SIDES:
        m.group('Test benches / %d'%s)
        rollers(m,s*8,26.48,3.36,29.04)
        for j in range(5):
            motor(m,s*8,16+5.62*j,1.03,4)
            bench(m,s*12.3,15.24+5.62*j)
        for j in range(3):
            m.box(s*3.4,28+j*6,.11,2.74,3.937,2.76,'board')
            for t in SIDES:m.box(s*3.4+t*.844,28+j*6,.107,.124,3.96,2.797,'graphite')

def machining(m):
    for j,y in enumerate((-49,-40)):lathe(m,y,j)
    for y in (-50.8,-42,-34.97,-24):mill(m,-10.985,y)
    for x in (-4.6,3.8):mill(m,x,-28)
    m.group('Stock racks')
    for x in (-8.08,-1.75):
        for t in SIDES:
            a=x+t*2
            m.box(a,-56,.11,.514,4.68,.35,'gun')
            for q in SIDES:
                m.beam((a,-56+1.29*q,.346),(a,-56+2.24*q,2.54),.28,.31,'steel')
                m.box(a,-56+2.24*q,2.52,.34,.37,.13,'yellow')
        for j in range(3):
            for i in range(3-j):
                y=-56+(i-1+j*.5)*.86
                h=.89+j*.43*sqrt(3)
                m.rod((x-2.98,y,h),(x+2.98,y,h),.43,'machined',32)
                for t in SIDES:
                    m.rod((x+2.978*t,y,h),(x+3.01*t,y,h),.397,'steel',32)
                    m.rod((x+3.01*t,y,h),(x+3.021*t,y,h),.075,'gun',12)
        for t in SIDES:
            a=x+1.493*t
            pts=[(a,-57.332,.461),(a,-57.352,1.006),(a,-56.401,2.604),
                 (a,-56.16,2.841),(a,-55.84,2.841),(a,-55.599,2.604),
                 (a,-54.648,1.006),(a,-54.668,.461)]
            for p,b in zip(pts,pts[1:]):m.beam(p,b,.116,.051,'iron')
            m.box(a,-58.065,.114,.23,.31,1.576,'gantry')
    m.group('Traffic markings')
    for s in SIDES:
        for x in (8.09,9.04):
            m.box(x*s,-7.25,.11,.105,29.85,.008,'yellow')
        m.box(11.935*s,-41.68,.11,.1,36,.01,'yellow')
    for y in (-53.74,-44.7,-35.427,-23.67):
        m.box(0,y,.11,19.41,.093,.006,'yellow')
    # Narrow maintenance trolley and a parts store, clear of the transfer decks.
    for x,y in ((7.9,-34.37),(-8.66,-19.99),(11.92,-46.24)):
        m.group('Service carts')
        for s in SIDES:
            for q in SIDES:
                u=x+.65*s
                v=y+.385*q
                m.rod((u-.08,v,.249),(u+.08,v,.249),.139,'rubber',16)
                m.box(u,v,.249,.139,.09,.213,'gun')
        m.box(x,y,.42,1.773,1.074,.787,'tool',.07)
        m.box(x,y,1.206,1.843,1.085,.079,'iron')
        for q in range(4):m.box(x,y-.551,.527+.168*q,1.523,.031,.049,'steel')
        for q in SIDES:m.cyl(x+q*.429,y,1.285,.28,.152,'inox')
    bridge(m)
