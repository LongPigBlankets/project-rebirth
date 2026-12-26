"""The pressure line and continuous drawing train for the B2 forming court."""
from manufacturing_machines import *

palette.update(enamel='879975',enamelDark='53674C',drawblue='305773',
               winding='D97940',glint='FFA761',punch='A4B495')
metals.update(('enamel','enamelDark','drawblue','winding','glint','punch'))

def screen(m,x,y,z,w,h,side=False):
    def bar(u,v,a,b,k):
        if side:m.box(x,y+u,z+v,.072,a,b,k)
        else:m.box(x+u,y,z+v,a,.072,b,k)
    for s in SIDES:bar(s*w/2,0,.103,h,'gantry')
    for t in (0,h-.097):bar(0,t,w,.097,'gantry')
    n=ceil(w/.132)
    for j in range(1,n):bar((j/n-.5)*w,.08,.021,h-.16,'gantryweb')
    for j in range(1,int(h/.132)):bar(0,.132*j,w,.021,'gantryweb')

def pads(m,x,y,w,d):
    m.box(x,y,.11,w,d,.19,'ironcast',.102)
    for s in SIDES:
        for t in SIDES:
            a=x+s*(w*.5-.22); b=y+t*(d*.5-.22)
            m.cyl(a,b,.3,.135,.042,'steel',16)
            m.cyl(a,b,.342,.087,.089,'inox',6)

def panelbox(m,x,y,z):
    m.box(x,y,z,1.22,.68,.13,'ironcast',.054)
    m.box(x,y,z+.13,.38,.33,.86,'steel')
    m.box(x,y,z+.99,1.24,.48,.62,'tank',.047)
    m.box(x-.19,y-.25,z+1.13,.68,.045,.36,'graphite')
    m.box(x-.19,y-.28,z+1.16,.57,.019,.276,'glass')
    for j,k in enumerate(['viridian','yellow','railred']):
        m.rod((x+.28,y-.24,z+1.18+j*.14),(x+.28,y-.3,z+1.18+j*.14),.049,k)
    m.rod((x+.46,y-.24,z+1.39),(x+.46,y-.34,z+1.39),.108,'gantry',16)
    m.rod((x+.46,y-.34,z+1.39),(x+.46,y-.41,z+1.39),.076,'railred',16)

def facebolts(m,x,y,z,w,h):
    for s in SIDES:
        for t in SIDES:
            u=x+s*w/2;v=z+t*h/2
            m.rod((u,y,v),(u,y-.086,v),.069,'steel',6)

def press(m,x,y,i):
    m.group('Press frame %d'%i)
    pads(m,x,y,8.37,5.14)
    m.box(x,y,.3,7.92,4.62,.84,'enamelDark',.146,.955)
    m.box(x,y,1.14,7.56,4.42,.64,'enamel',.084)
    for s in SIDES:
        u=x+s*3.14
        m.box(u,y,1.78,1.36,4.27,7.84,'enamel',.11)
        m.box(x+s*2.435,y,2.2,.18,3.22,7.33,'machined')
        for q in SIDES:
            m.box(u+q*.465,y-2.145,2.32,.081,.117,6.43,'enamelDark')
            for z in (2,3.61,6.65,8.94):
                a=u+q*.398
                m.rod((a,y-2.12,z),(a,y-2.235,z),.079,'steel',6)
        for j in range(6):m.box(u,y-2.14,7.2+.132*j,.68,.059,.064,'ironcast')
        m.box(u,y,9.49,1.55,4.5,.31,'enamelDark')
        m.box(u,y-2.13,4.43,.47,.13,.187,'gantry')
    m.box(x,y,9.67,8.21,4.73,2.43,'enamel',.14)
    m.box(x,y,12.1,8.39,4.88,.177,'enamelDark')
    m.box(x,y,12.277,8.56,5.01,.13,'steel')
    facebolts(m,x,y-2.365,10.84,7.55,1.81)
    for j in range(-3,4):
        m.box(x+j*1.13,y-2.37,9.92,.059,.038,1.73,'punch')
    for s in SIDES:
        rail(m,(x-4.18,y+s*2.41,12.4),(x+4.18,y+s*2.41,12.4),k='gantry')
        rail(m,(x+4.18*s,y-2.41,12.4),(x+4.18*s,y+2.41,12.4),k='gantry')
    for j in (-1,0,1):
        u=x+j*1.584;r=.443 if j else .612
        for z,h,rad,k in [(9.12,.56,r+.22,'ironcast'),(9.02,.17,r+.13,'steel'),
                          (12.4,1.42,r+.12,'inox'),(13.78,.23,r+.19,'gun'),(14,.12,r+.09,'steel')]:
            m.cyl(u,y,z,rad,h,k,36)
        for k in range(8):
            a=tau*k/8
            m.cyl(u+(r+.113)*cos(a),y+(r+.113)*sin(a),14,.057,.11,'iron',6)
    # Two opposed tooling plates, slide and polished rams share a vertical pivot.
    top=6.39 if i==1 else 5.65
    m.group('Moving platen %d'%i,(x,y,top))
    for j in (-1,0,1):m.cyl(x+j*1.584,y,top,.443 if j else .612,9.6-top,'machined',48)
    m.box(x,y,top-1.41,4.68,3.866,1.41,'gantry',.113)
    facebolts(m,x,y-1.94,top-.71,4.2,.97)
    for depth,w,k in [(.17,4.43,'ironcast'),(.49,4.16,'steel'),(.73,3.5,'machined')]:
        m.box(x,y,top-1.41-depth,w,3.34,.32 if depth>.18 else .17,k,.059)
    m.group('Press bed %d'%i)
    for z,w,h,k in [(1.78,4.71,.27,'iron'),(2.05,4.62,.3,'machined'),(2.35,3.61,.32,'steel')]:
        m.box(x,y,z,w,3.75,h,k,.055)
    for s in SIDES:
        m.box(x+s*1.66,y,2.67,.259,3.54,.172,'inox')
        screen(m,x+s*3.32,y-2.52,.31,1.07,1.61)
        m.roundpipe([(x+s*1.57,y+.45,13.1),(x+s*1.57,y+1.65,13.1),
                     (x,y+1.65,13.1),(x,y+.42,13.1)],.133,'graphite',.38)
    # Hydraulic power pack, two risers, pressure gauges and controls.
    u=x+4.96
    pads(m,u,y,1.974,3.38)
    m.box(u,y,.3,1.77,3.19,2.79,'enamelDark',.096)
    for t in SIDES:
        m.roundpipe([(u+.29*t,y,3.06),(u+.29*t,y,7.01+.71*t),
                     (x+3.63,y,7.01+.71*t)],.142,'rubber',.586)
        for z in (3.09,3.32,5.17):m.cyl(u+.29*t,y,z,.194,.133,'steel')
        dial(m,u+.365*t,y-1.603,2.44,.2)
    for j in range(8):m.box(u,y-1.6,.69+j*.123,1.23,.078,.062,'graphite')
    panelbox(m,x+3.88,y-3.343,.11)

def strip_feed(m):
    # Broad strip unwinds through three pairs of pinch rolls into the cut-to-length station.
    x=-8.774;y=12.47;z=2.49
    m.group('Uncoiler')
    pads(m,x,y,4.5,4.91)
    for s in SIDES:
        a=x+s*1.61
        m.box(a,y,.3,.735,3.8,2.18,'drawblue',.121,.42)
        m.rod((a-.32,y,z),(a+.32,y,z),.461,'gantry',24)
        screen(m,a,y,.32,3.4,1.19,True)
    m.rod((x-2.1,y,z),(x+2.1,y,z),.234,'ironcast',32)
    m.rod((x-1.08,y,z),(x+1.08,y,z),1.806,'machined',64)
    for s in SIDES:
        m.rod((x+1.078*s,y,z),(x+1.149*s,y,z),.611,'ironcast',40)
        m.rod((x+1.148*s,y,z),(x+1.217*s,y,z),.442,'gantry',32)
    for s in SIDES:
        for j in range(8):
            m.ring(x+1.09*s,y,z,.65+j*.161,.022,'galv','X',48)
    # Exit tangent off the bottom, rising through a guide bed.
    path=[(y, .679),(y+1.19,.679),(y+2.11,1.012),(y+3.63,2.49),(y+4.33,2.78),(y+6.1,2.78)]
    for (v,h),(b,t) in zip(path,path[1:]):
        m.rot(x,(v+b)/2,(h+t)/2,2.16,hypot(b-v,t-h)+.012,.063,'machined',(atan2(t-h,b-v),0,0))
    for s in SIDES:
        m.box(x+s*1.38,y+4.79,.11,.46,2.46,3.33,'drawblue',.066)
    for j in range(3):
        for h in (2.468,3.095):
            m.rod((x-1.69,y+4.35+.62*j,h),(x+1.69,y+4.35+.62*j,h),.273,'steel',24)


    m.box(x,y+6.34,.11,3.31,1.32,2.57,'enamelDark',.052)
    for s in SIDES:m.box(x+s*1.44,y+6.34,2.68,.36,1.21,1.182,'enamel')
    m.box(x,y+6.34,3.649,3.31,1.38,.59,'enamel',.04)
    m.box(x,y+6.26,3.038,2.4,.41,.611,'steel')
    m.box(x,y+6.26,2.954,2.4,.29,.084,'gantry')

def rolling_mill(m,x,y):
    m.group('Mill bed')
    pads(m,x,y,16.64,7.41)
    m.box(x,y,.3,16.28,7.03,1.187,'enamelDark',.166,.97)
    m.box(x,y,1.487,16.01,6.88,.214,'enamel',.09)
    for j in range(8):
        a=x+(j-3.5)*1.92
        m.box(a,y-3.5,.51,1.81,.16,.746,'enamel',.046)
        facebolts(m,a,y-3.58,.883,1.49,.49)
    for s in SIDES:
        u=x-1.3+3.321*s
        m.box(u,y,1.701,1.56,6.18,5.43,'enamel',.113)
        m.box(u,y,7.131,1.72,6.3,.195,'enamelDark',.09)
        m.cyl(u,y,7.326,.55,.321,'ironcast')
        m.cyl(u,y,7.647,.414,.133,'machined')
        for h in (3.038,5.161):
            m.box(u,y-2.95,h-.78,1.23,.467,1.56,'enamelDark',.062)
            facebolts(m,u,y-3.186,h,.921,1.23)
            dial(m,u,y-3.209,h,.214)
        panelbox(m,u,y-4.372,.11)
        m.roundpipe([(u,y-3.29,.74),(u,y-4.302,.74),(u,y-4.302,1.18)],.081,'graphite',.151)
    for j,h in enumerate((3.038,5.161)):
        m.group('Mill roller %d'%j,(x-1.3,y-1.37,h))
        a=x-1.3
        for length,r,k in [(5.27,.51,'ironcast'),(2.63,.844,'gun'),(2.31,1.013,'machined')]:
            m.rod((a-length,y-1.37,h),(a+length,y-1.37,h),r,k,64)
        for s in SIDES:
            for t in (2.14,2.29,2.42):
                m.rod((a+t*s,y-1.37,h),(a+(t+.059)*s,y-1.37,h),1.022,'steel',48)
    m.group('Mill lubrication and gearbox')
    for v in (-1.,1.):
        z=7.99+v*.236
        m.roundpipe([(x-7,y+v,3.32),(x-7,y+v,z),(x+3.24,y+v,z),(x+3.24,y+v,4.21)],.142,'gun',.52)
        for u in (-6.1,-4.621,2.021):
            m.rod((x+u-.09,y+v,z),(x+u+.09,y+v,z),.192,'steel')
        m.box(x-6.75,y+v,1.701,1.64,1.83,2.99,'enamel',.117)
    m.box(x+3.38,y,1.701,2.17,4.08,4.08,'enamel',.212)
    m.box(x+3.38,y,5.78,2.42,4.32,.207,'enamelDark',.098)
    screen(m,x-6.64,y-3.34,1.72,2.31,2.51)
    screen(m,x+3.78,y-3.34,1.72,1.91,3.98)
    screen(m,x+6.276,y-3.34,1.72,2.98,2.93)
    m.group('Mill flywheel',(x+5.39,y,4.28))
    a=x+5.39
    m.rod((a-1.24,y,4.28),(a+.91,y,4.28),.411,'machined',32)
    m.rod((a-.38,y,4.28),(a+.38,y,4.28),2.369,'ironcast',64)
    for s in SIDES:
        m.ring(a+s*.37,y,4.28,2.208,.166,'steel','X',56)
        for i in range(10):
            t=tau*i/10
            m.beam((a+s*.362,y,4.28),(a+s*.362,y+2.18*sin(t),4.28+2.18*cos(t)),.246,.173,'steel')
    m.group('Mill drive')
    # The drive motor sits on levelling rails above the gear case.
    for t in SIDES:
        m.box(x+6.994,y+.667*t,3.141,1.79,.223,.458,'enamelDark')
        m.box(x+6.994,y+.667*t,3.599,1.927,.32,.091,'gun')
    for j in range(3):
        m.box(x-1.3,y+1.95,4.372+j*.456,5.16,.835,.171,'gun')
    # The signal tower stands above the drive housing.
    m.cyl(x+3.84,y-1.44,5.882,.112,.82,'graphite')
    m.cyl(x+3.84,y-1.44,5.929,.21,.078,'gun')
    for s in SIDES:
        u=x-1.3+s*3.321
        m.cyl(u,y,7.78,.187,.4,'steel',20)
        m.ring(u,y,8.18,.581,.059,'railred','Z',32)
        for j in range(4):
            t=tau*j/4
            m.rod((u,y,8.18),(u+.56*cos(t),y+.56*sin(t),8.18),.046,'railred')
    for t in SIDES:
        m.box(x-1.3,y+2.08*t,6.683,5.27,.392,.467,'ironcast')
        for j in range(5):
            m.rod((x-3.34+1.02*j,y+2.26*t,6.94),(x-3.34+1.02*j,y+2.36*t,6.94),.079,'inox',6)
    drive(m,x-.97,y+1.62,7.54,'enamelDark',2.89,.68)
    for u in (x-2,x+.06):
        m.box(u,y+1.78,7.14,.322,.75,.226,'steel')
    for i in range(3):
        u=x-4.384+.228*i
        m.roundpipe([(u,y+1.86,7.22),(u,y+1.86,8.57),(x-3.39+i*.18,y+1.86,8.57),
                     (x-3.39+i*.18,y+1.86,6.93)],.067,'steel',.211)
    m.box(x+6.994,y,1.701,1.62,2.61,1.73,'drawblue',.149)
    drive(m,x+6.947,y,4.28,'enamel',1.76,.958)
    for j,k in enumerate(('gun','viridian','gantry','railred','graphite')):
        m.cyl(x+3.84,y-1.44,6.702+.255*j,.155,.255,k)
    m.box(x-1.3,y-2.53,1.709,4.97,1.86,.244,'steel')
    for j in range(7):
        m.box(x-1.3,y-3.21+j*.241,1.955,4.94,.098,.077,'ironcast')

def drum(m,x,y,i):
    z=3.557
    m.group('Reel carriage %d'%i)
    pads(m,x,y,6.33,6.84)
    for s in SIDES:
        u=x+2.495*s
        m.box(u,y,.3,1.09,6.29,.39,'drawblue',.103)
        m.box(u,y,.69,.782,5.31,2.92,'drawblue',.059,.34)
        for t in SIDES:
            m.beam((u,y+t*2.4,.69),(u,y+t*.643,3.25),.298,.217,'steel')
        m.rod((u-.456,y,z),(u+.456,y,z),.85,'drawblue',40)
        m.rod((u-.51,y,z),(u+.51,y,z),.559,'gun',40)
        screen(m,u,y-2.89,.69,1.037,1.485)
    m.group('Wire reel %d'%i,(x,y,z))
    m.rod((x-3.135,y,z),(x+3.135,y,z),.311,'machined',32)
    for s in SIDES:
        u=x+s*1.94
        m.rod((u-.128,y,z),(u+.128,y,z),3.036,'gun',64)
        m.ring(u+s*.124,y,z,2.896,.079,'steel','X',56)
        for j in range(10):
            a=tau*j/10
            m.beam((u+s*.135,y,z),(u+s*.135,y+2.83*cos(a),z+2.83*sin(a)),.146,.098,'ironcast')
    m.rod((x-1.83,y,z),(x+1.83,y,z),2.55,'winding',48)
    for j in range(34):
        u=x+(j-16.5)*.106
        # The inner half of each winding is buried in the drum. Skin only the visible arc.
        radii=[(-.053,2.558),(-.036,2.596),(0,2.61),(.036,2.596),(.053,2.558)]
        m.m.solid([[(u+t,y+r*cos(tau*n/48),z+r*sin(tau*n/48)) for n in range(48)]
                   for t,r in radii],'winding' if j%5 else 'copper')

def drawing(m):
    # Four grooved blocks, each taking the strand around a vertical spindle.
    x=3;y=-21.46
    m.group('Drawbench')
    pads(m,x,y,13.76,4.41)
    m.box(x,y,.30,13.43,4.14,.37,'drawblue')
    m.box(x,y,.67,13.24,3.91,1.98,'enamelDark')
    m.box(x,y,2.65,13.42,4.06,.17,'steel')
    for s in SIDES:
        drum(m,x+s*10.06,y,1 if s>0 else 2)
        m.group('Guide towers')
        u=x+s*6.548
        m.box(u,y,.67,.85,3.773,3.16,'drawblue',.094)
        panelbox(m,u,y-3.58,.11)
        for v in (-.952,.952):
            m.cyl(u,y+v,3.83,.184,.75,'iron',24)
            m.cyl(u,y+v,4.526,.227,.103,'steel',24)
        # A vertical guide sheave turns the wire clear of the spool flange.
        b=x+s*10.06
        m.box(b,y-3.626,.11,1.19,.92,.223,'steel')
        m.box(b,y-3.626,.333,.282,.281,3.58,'drawblue')
        m.beam((b,y-3.622,3.817),(b,y-3.23,4.08),.254,.202,'ironcast')
        m.cyl(b,y-3.23,4.065,.426,.429,'steel',32)
        # Keep the return outside the spool lip until the strand has passed the flange.
        m.roundpipe([(b,y-2.274,2.24),(b,y-3.69,4.296),(b-s*2.23,y-3.69,4.296),
                     (u,y-1.201,4.296),(u-s*.58,y-1.201,4.296)],.052,'glint',.336)
    for j in range(4):
        u=x+(j-1.5)*3.05
        m.group('Draw guards')
        m.box(u,y-1.986,.737,2.87,.25,1.848,'ironcast')
        screen(m,u,y-2.147,.762,2.67,1.725)
        m.group('Drawing capstan %02d'%j,(u,y,3))
        for z,h,r,k in [(2.82,.343,1.376,'gun'),(3.163,.215,1.317,'steel'),(3.378,1.18,1.15,'machined'),
                        (4.558,.171,1.266,'gun'),(4.729,.108,1.196,'inox'),(4.837,.139,.621,'ironcast')]:
            m.cyl(u,y,z,r,h,k,48)
        for n in range(8):
            a=tau*n/8
            m.cyl(u+.91*cos(a),y+.91*sin(a),4.837,.067,.079,'steel',6)
        m.group('Live strand')
        m.ring(u,y,4.296,1.201,.052,'glint','Z',48)
        if j<3:
            m.box(u+1.525,y-1.198,2.82,.493,.72,1.764,'drawblue',.058)
            m.box(u+1.525,y-1.198,4.072,.691,.431,.43,'steel',.034)
    m.rod((x-6.1,y-1.201,4.296),(x+6.1,y-1.201,4.296),.052,'glint',16)

def blanks(m):
    m.group('Stacked laminations')
    for x in (-9.84,-6.82):
        y=-7.31
        for i in (-1,0,1):m.box(x+i*.987,y,.11,.29,4.34,.282,'wood')
        for i in range(8):m.box(x,y+(i-3.5)*.55,.392,2.58,.49,.117,'pine')
        for j in range(17):
            z=.509+.11*j;k=m.vary('steel')
            m.box(x-.714,y,z,.866,4.14,.104,k)
            for v in (-1.62,0,1.62):m.box(x+.443,y+v,z,1.45,.9,.104,k)
