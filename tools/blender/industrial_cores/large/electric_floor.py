"""Electrical fabrication fixtures, insulation equipment and service trenches."""
from manufacturing_machines import *
from electric_transfer import bushing
palette.update(enamel='729884',enamelDark='436456',winding='E87F45',glint='FFAD69',porcelain='F0DDBA')
metals.update(('enamel','enamelDark','winding','glint'))

def plinths(m):
    m.group('Expansion joints')
    m.box(0,0,0,40,60,.086,'mortar')
    for i in range(10):
        for j in range(15):m.box(i*4-18,j*4-28,.083,3.982,3.982,.027,m.vary('paving'),.007)
    m.group('Work zones')
    for a,b,c,d in [(-12.52,-5.84,-28.65,-12.85),(-4.43,18.77,-28.65,-21.84),
                    (7.35,18.77,-19.57,-9.43),(-12.28,5.93,-19.58,-3.92),
                    (-12.06,17.88,6.51,22.92)]:
        for u in (a,b):m.box(u,(d+c)/2,.11,.138,d-c,.01,'gantry')
        for v in (c,d):m.box((a+b)/2,v,.11,b-a,.138,.01,'gantry')
    for x,y in ((-5.14,-28.4),(13,-29.11),(5.65,5.05)):
        m.box(x,y,.11,3.01,.738,.024,'graphite')
        for j in range(23):m.box(x-1.421+j*.129,y,.134,.051,.654,.017,'galv')
    m.group('Cable routes')
    # Multiway level trays with crossover plates.
    for i,k in enumerate(('graphite','china','black','railred','gun')):
        d=(i-2)*.137
        for path in [[(-11.26,10),(-11.26,4.39),(-8.54,4.39),(-8.54,-7.52)],
                     [(-7.8,-6.14),(-3.99,-6.14),(-3.99,-14.72),(1,-14.72)],
                     [(-8.1,-8.23),(-8.1,-10.39),(-10.51,-10.39),(-10.51,-13.85)],
                     [(1,-13.67),(1,-9.17),(5.74,-9.17),(5.74,-6.46),(16.69,-6.46),(16.69,-13.43)],
                     [(9.2,-13.51),(9.2,-8.22),(16.69,-8.22)],
                     [(2.1,-16.35),(2.1,-18.661),(6.51,-18.661),(6.51,-23.2)]]:
            m.roundpipe([(x+d,y+d,.166) for x,y in path],.061,k,.734)
    for x,y in ((-8.54,1),(-8.54,-3.68),(-3.99,-9.02),(6.51,-20.71),(-10.51,-11.9),(5.74,-7.9)):
        m.box(x,y,.116,1.093,1.62,.14,'gun',.046)
        for t in range(8):m.box(x,y-.71+t*.2,.256,1.06,.039,.018,'galv')
    for x in (9.16,11.83,14.51,17.13):
        for i,k in enumerate(('black','railred','china','winding')):
            u=x+(i-1.5)*.144
            m.roundpipe([(u,-14.9,.747),(u,-15.52,.183),(u,-16.15-(x-9.16)*.302+.134*i,.183),(5.13,-16.15-(x-9.16)*.302+.134*i,.183)],.063,k,.487)
        m.box(x,-15.41,.11,1.05,.44,.256,'steel')
    m.box(5.11,-17.126,.11,.633,4.16,.23,'gun')
    for x in (7.69,10.48,13.12,15.746):
        m.box(x,-17.17,.112,.18,4.11,.177,'galv')
    for i in range(6):
        x=-11.53+i*.183
        m.roundpipe([(x,9.5,.15),(x,10.19,.15),(x,10.19,8.81),(x,29.25,8.81)],.077,('gun','china','railred')[i%3],.5)
    for h in range(1,9,2):m.box(-11.08,10.19,h,1.28,.266,.1,'steel')
    for y in (11,18.4,23.9):
        m.box(-11.05,y,8.61,1.26,.186,.121,'steel')
        m.box(-11.65,y,.11,.14,.179,8.57,'gun')
        m.beam((-11.65,y,7.76),(-10.66,y,8.61),.082,.094,'steel')

def reel(m,x,y,r,length,k,base=.11,flanges=True):
    z=base+r+.392
    w=length*.5
    m.rod((x-w,y,z),(x+w,y,z),r,k,36)
    m.rod((x-w-.38,y,z),(x+w+.38,y,z),.122,'inox',16)
    if k!='paper':
        for i in range(24):
            u=x-w+i*length/24
            m.rod((u,y,z),(u+.028,y,z),r+.014,'glint' if k=='winding' else 'iron',32)
    for q in SIDES:
        u=x+q*(w+.241)
        m.box(u,y,base,.213,r*2+.53,.178,'enamelDark')
        m.box(u,y,base+.176,.136,.183,z-base-.139,'steel')
        for s in SIDES:m.beam((u,y+s*(r+.13),base+.11),(u,y,z),.103,.11,'gun')
        if flanges:
            m.rod((x+q*w,y,z),(x+q*(w+.127),y,z),r+.197,'board' if r>1 else 'steel',32)
        m.rod((u-.106,y,z),(u+.106,y,z),.224,'gun',16)
    return z

def winder(m,x,y,i):
    m.group('Winder %d / column'%i)
    m.cyl(x,y,.11,3.23,.191,'concrete',56)
    m.box(x,y,.301,5.06,2.65,.48,'enamelDark',.13)
    for s in SIDES:
        m.box(x-1.64,y+s*.78,.781,1.79,.525,.491,'enamel',.052)
        m.beam((x-1.52,y+s*1.03,1.08),(x-1.52,y+s*.537,2.66),.391,.292,'enamel')
    m.box(x-1.52,y,.781,1.34,1.422,5.74,'enamel',.133)
    for j in range(4):m.box(x-1.96+j*.31,y-.731,1.44,.076,.097,4.604,'enamelDark')
    for z in (1.48,5.98):m.box(x-1.55,y,z,1.61,1.622,.285,'enamelDark',.082)
    m.box(x-.136,y,5.774,4.45,1.12,.861,'enamel',.138)
    m.box(x,y-.579,6.098,2.84,.097,.122,'steel')
    for j in (-1,1):
        m.cyl(x+1.166+j*.456,y,5.54,.062,1.31,'inox',12)
        m.cyl(x+1.166+j*.456,y,6.6,.102,.203,'gun',8)
    m.cyl(x+1.166,y,5.4,.377,1.695,'enamelDark')
    m.cyl(x+1.166,y,6.94,.293,.29,'gun')
    m.cyl(x+1.166,y,.781,1.24,.501,'enamel',40)
    m.cyl(x+1.166,y,1.282,.153,4.346,'machined')
    drive(m,x+.07,y-1.27,1.192,'navy',1.246,.4)
    console(m,x-1.672,y-1.73,.3)
    wheel(m,x-2.063,y-1.043,3.11,.379)
    m.roundpipe([(x-2.18,y-.613,2.51),(x-2.55,y-.613,2.51),(x-2.55,y-.613,5.92),(x-1.91,y-.613,5.92)],.067,'rubber',.331)
    u=x+1.166
    m.group('Copper mandrel %d'%i,(u,y,1.29))
    for z in (1.282,4.746):
        m.cyl(u,y,z,1.18,.178,'ironcast',48)
        m.cyl(u,y,z+.114,1.187,.04,'inox',48)
        m.cyl(u,y,z+.178,.364,.157,'gun')
    m.cyl(u,y,1.46,1.072,3.286,'winding',56)
    for j in range(45):
        m.cyl(u,y,1.472+j*.072,1.086,.028,'glint' if j%5 else 'copper',48)
    m.group('Winder %d / payout'%i)
    a=x-4.44
    z=reel(m,a,y,.8,1.436,'winding')
    m.cyl(x-3.01,y-1.421,.11,.089,2.15,'steel')
    m.cyl(x-3.01,y-1.421,1.43,.211,.283,'gun')
    m.roundpipe([(a,y-.778,z),(x-3.01,y-1.581,1.612),(x-.331,y-1.552,2.66),(u,y-1.06,2.828)],.046,'winding',.309)

def switchgear(m):
    for i in range(4):
        m.group('Switchgear / cubicle %d'%(i+1))
        x=9.019+i*2.674
        y=-14.04
        m.box(x,y,.11,2.474,2.139,.319,'steel')
        m.box(x,y+.883,.41,2.33,.212,4.934,'graphite')
        for s in SIDES:
            m.box(x+s*1.142,y,.41,.138,1.941,4.934,'galv')
            m.box(x+s*1.153,y-.943,.41,.106,.16,4.934,'silver')
        for z in (.42,1.121,3.878,5.287):m.box(x,y,z,2.329,1.976,.119,'steel')
        for k in range(3):
            a=x+(k-1)*.609
            m.box(a,y+.472,.554,.168,.113,4.622,'winding')
            m.roundpipe([(a,y+.27,.467),(a,y+.24,1.825),(a,y-.331,1.825),(a,y-.331,2.71)],.081,('red','navy','black')[k],.19)
            m.box(a,y-.23,2.25,.457,.606,1.412,'gun',.032)
            if i%2:
                m.box(a,y-.549,2.413,.335,.112,.831,'black')
                m.box(a,y-.622,2.768,.219,.157,.341,'railred')
            else:
                m.cyl(a,y-.589,2.577,.136,.726,'porcelain',16)
                for h in (2.493,3.273):m.cyl(a,y-.589,h,.161,.113,'brass',16)
            m.box(a,y-.074,3.537,.145,.999,.111,'winding')
            for z in (1.36,4.238):
                m.box(a,y+.081,z,.379,.721,.307,'copper')
                m.rod((a,y-.279,z+.15),(a,y-.327,z+.15),.065,'silver',6)
        m.box(x,y-.912,4.684,2.13,.093,.563,'iron')
        m.box(x-.426,y-.973,4.779,.843,.05,.361,'glass')
        for j in range(3):m.rod((x+.36+j*.21,y-.938,4.95),(x+.36+j*.21,y-1.01,4.95),.075,('teal','yellow','red')[j])
    for x,y in ((1.11,-6.15),(-4.46,-16.71),(4.67,23.26),(-10.6,21.43)):
        m.group('Starter panels')
        m.box(x,y,.11,2.331,1.33,2.86,'enamel',.09)
        for q in SIDES:
            m.box(x+q*.542,y-.669,.29,1.04,.064,2.558,'enamelDark')
            console(m,x+q*.542,y-.733,1.536)
            for i in range(6):m.box(x+q*.542,y-.704,.513+i*.096,.721,.041,.04,'graphite')

def table(m,x,y,w,d,h):
    for s in SIDES:
        for q in SIDES:
            m.box(x+s*(w/2-.142),y+q*(d/2-.141),.11,.137,.137,h-.11,'enamelDark')
        m.box(x,y+s*(d/2-.116),h-.172,w,.1,.176,'gun')
    m.box(x,y,h-.12,w,d,.12,'board')
    m.box(x,y,.317,w,d,.117,'steel')

def insulation(m):
    m.group('Pressboard and slitting')
    x=-8.87
    z=reel(m,x,-26.57,1.03,2.93,'paper',flanges=False)
    table(m,x,-22.47,3.72,3.728,1.18)
    # Kraft passes over the idler, through the slitting discs and onto a rewind.
    m.box(x,-25.012,z+1.001,2.93,3.116,.026,'paper')
    for j in range(4):
        v=-23.71+j*.879
        m.rod((x-1.8,v,2.316),(x+1.8,v,2.316),.213,'inox',24)
        for s in SIDES:
            m.box(x+s*1.669,v,1.18,.19,.263,1.34,'gun')
            m.box(x+s*1.669,v,2.381,.191,.288,.176,'enamel')
    for j in range(6):
        m.box(x+(j-2.5)*.482,-22.238,2.53,.446,2.954,.026,'linen')
        m.cyl(x+(j-2.5)*.482,-22.883,1.18,.146,.536,'paper')
    for i in range(5):
        a=x+(i-2)*.482
        m.rod((a-.031,-22.831,2.792),(a+.031,-22.831,2.792),.289,'steel',24)
    m.rod((x-1.85,-22.831,2.792),(x+1.85,-22.831,2.792),.072,'iron')
    for s in SIDES:m.box(x+s*1.66,-22.831,2.532,.144,.23,.374,'gun')
    reel(m,x,-19.12,.848,2.55,'winding')
    m.rod((x-1.27,-19.12,1.35),(x+.53,-19.12,1.35),.88,'paper',36)
    m.rod((x-1.25,-19.12,1.35),(x-1.17,-19.12,1.35),.899,'old',36)
    for j in range(12):m.box(-11.56,-18.96,.11+j*.097,1.48,2.37,.091,'liner' if j%2 else 'linen')
    table(m,x,-15.47,4.02,1.79,1.849)
    for j in range(4):
        u=x+(j-1.5)*.89
        bushing(m,u,-15.47,1.85,1.566,'porcelain')
        m.cyl(u,-15.47,.434,.326,1.093,'oxide')
        m.cyl(u,-15.47,1.527,.219,.009,'black')
    m.group('Assembly benches')
    for i,x in enumerate((-1.91,4.15,9.39)):
        table(m,x,-25.34,4.52 if i<2 else 3.23,2.04,1.26)
        for j in range(3):
            u=x+(j-1)*(1.29 if i<2 else .91)
            bushing(m,u,-25.18,1.26,(1.821,1.042,1.497)[i],('oxide','oxide','porcelain')[i])
            m.box(u,-25.34,.434,.873,1.56,.48,'gantry' if i==2 else 'enamel',.036)
            m.box(u,-26.124,.621,.319,.047,.09,'graphite')
            if i<2:
                for t in range(3):m.box(u+(t-1)*.277,-26.031,1.26,.151,.432,.072,'steel' if t else 'china')
    for j,k in enumerate(('winding','rubber')):reel(m,13.31+j*3.44,-25.34,1.522,2.173,k)
    # Supply two cut-and-wrap mandrels to the tank line.
    table(m,-7.22,8.89,6.89,2.62,1.19)
    for x in (-8.94,-5.6):
        reel(m,x,8.89,.836,1.941,'winding',1.19)
        m.rod((x-.961,8.89,2.418),(x+.133,8.89,2.418),.894,'linen',36)
        for d in (-.83,-.16):m.rod((x+d,8.89,2.418),(x+d+.069,8.89,2.418),.909,'liner',36)
    for i in range(2):reel(m,9.62+i*3.64,8.979,1.35,2.22,'winding' if i else 'rubber')

def populate(m):
    winder(m,-5.84,-7.47,1)
    winder(m,2.33,-14.89,2)
    switchgear(m)
    insulation(m)
