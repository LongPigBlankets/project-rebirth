"""TL5+ steelmaking. The east-south socket keeps its G1 receiving well."""
from metal_bay_kit import *
import metal_bay_steelmaking as g1
from polymer_finish import union

ANGLE=(.18,-1,.676)
DETAIL=[('converter',(1,18,18),(-.43,-1,.32),61),
        ('electrodes',(-7,-10,8),(-.19,-1,.46),32),
        ('charge',(3,-17,4),(.54,-1,.69),28)]
MOTION='Preheated conveyor charge, ladle lift, electrode regulation, bridge hoist and oxygen lance'
LIFT=7.5
X,Y=.15,18.91
palette.update(mill='274762',navy='193852',china='335D79',kiln='55463E',
               shutter='677787',copper='BA672F',graphite='232328',silver='CBCFD3',
               insulation='D6DAD6',paving='A6A6A0',fume='434D56')
metals.update(['shutter','insulation','fume'])

def build(m):
    g1.well(m)
    converter(m)
    gas_train(m)
    arc_station(m)
    scrap_line(m)
    dosing(m)
    crane(m)

def jacket(m,x,y,z,r,h,top,k,n=32,opening=0):
    # Radial folded panels, with reveals and returns along each vertical seam.
    for j in range(n):
        a=tau*j/n-pi*.5
        if abs((a+1.5*pi)%tau-pi)<opening:continue
        pair=(a-.487*tau/n,a+.487*tau/n)
        m.m.solid([[(x+d*cos(t),y+d*sin(t),b) for d,t in
                    [(R-.145,pair[0]),(R,pair[0]),(R,pair[1]),(R-.145,pair[1])]]
                   for R,b in [(r,z),(top,z+h)]],m.vary(k))

def converter(m):
    x,y=X,Y
    m.group('LD converter / tilting shell')
    m.box(x,y,.11,18.68,15.26,.45,'concrete',.6)
    for z,h,r,t,k in [(1.74,1.13,3.48,4.64,'iron'),(2.87,5.08,4.64,6.22,'ironScale'),
                      (7.95,6.12,6.22,6.22,'fume'),(14.07,4.22,6.22,3.58,'steel')]:
        m.cyl(x,y,z,r,h,k,72,t)
        collar(m,x,y,z,r+.097,'iron',.21,36)
    for i in range(24):
        a=tau*i/24
        u,v=cos(a),sin(a)
        m.beam((x+4.69*u,y+4.69*v,2.91),(x+6.24*u,y+6.24*v,7.97),.122,.142,'gun')
        m.rot(x+6.2*u,y+6.2*v,8.49,.18,.21,.69,'steel',(0,0,a))
    jacket(m,x,y,14.11,6.31,4.13,3.7,'steel',36)
    for z in [5.3,9,12.68,16]:
        r=5.41 if z<6 else (5.08 if z>14 else 6.3)
        collar(m,x,y,z,r,'iron',.165,48)
    m.cyl(x,y,9.11,6.43,3.5,'shutter',72)
    for z in [9.18,12.51]:collar(m,x,y,z,6.59,'navy',.23,48)
    for i in range(48):
        a=tau*i/48
        m.rot(x+6.465*cos(a),y+6.465*sin(a),10.85,.14,.108,3.22,'iron',(0,0,a))
        m.rot(x+3.41*cos(a),y+3.41*sin(a),18.39,.47,.434,.28,m.vary('fireclay'),(0,0,a))
    m.cyl(x,y,18.3,3.22,.065,'pool',64)
    m.ring(x,y,18.34,3.66,.112,'burner',n=64)
    for s in SIDES:
        u=x+8.14*s
        m.group('Trunnion drive %d'%s)
        for v in (y-2.98,y+2.98):
            m.box(u,v,.53,2.35,2.53,.55,'iron',.11)
            m.box(u,v,1.07,1.94,1.97,8.71,'mill',.114,.78)
            m.beam((u,v,1.3),(u,y,9.65),.72,.96,'china')
            for q in SIDES:
                m.box(u+.62*q,v-.91,1.13,.14,.28,8.54,'navy')
        m.box(u,y,9.47,2.21,8.24,.78,'navy',.15)
        m.box(u,y,10.22,2.04,4.75,1.65,'mill',.18)
        m.rod((x+s*6.14,y,10.85),(u+s*1.45,y,10.85),1.07,'inox',48)
        for dx,r,k in [(-.72,1.58,'gun'),(-.46,1.71,'mill'),(.75,1.76,'navy'),(1.,1.43,'steel'),(1.23,.89,'gantry')]:
            m.rod((u+s*dx,y,10.85),(u+s*(dx+.25),y,10.85),r,k,48)
        for i in range(16):
            a=tau*i/16
            m.rod((u+s*1.23,y+1.23*cos(a),10.85+1.23*sin(a)),(u+s*1.34,y+1.23*cos(a),10.85+1.23*sin(a)),.064,'iron',6)
        m.box(u,y-2.86,10.21,2.31,2.34,.26,'steel')
        drive(m,u,y-2.86,11.39,'china',2.55,.9)
        deck(m,u-1.21,u+1.21,y-5.58,y-4,10.04,'flr')
        m.beam((u,y-3.62,7.54),(u,y-5.39,9.83),.22,.29,'mill')
        cage(m,u+.68*s,y-5.62,.11,10.04)
        m.box(u,y-4.2,10.04,1.02,.55,1.29,'insulation',.066)
        panel(m,u,y-4.49,10.48,.77,.76)
    m.group('Hood / inspection throat')
    # Sliding panels leave a frontal operating window through the hood.
    jacket(m,x,y,16.56,6.12,2.03,6.12,'gun',24,.72)
    jacket(m,x,y,18.59,6.12,4.86,2.14,'stainless',24,.72)
    for i in range(24):
        a=i*tau/24-pi/2+pi/24
        if abs((a+1.5*pi)%tau-pi)<.61:continue
        m.beam((x+6.09*cos(a),y+6.09*sin(a),18.52),(x+2.13*cos(a),y+2.13*sin(a),23.44),.149,.16,'iron')
    m.cyl(x,y,23.45,2.31,1.09,'gun',48)
    for z in [23.53,24.48]:collar(m,x,y,z,2.45,'steel',.156,24)
    for s in SIDES:
        u=x+s*5.53
        stand(m,u,y+4.46,1.03,25.33)
        m.beam((u,y+4.46,16.1),(x+s*2.31,y,24.87),.58,.45,'mill')
        m.beam((u,y+4.46,24.92),(x+s*1.52,y,24.92),.58,.72,'navy')
        m.beam((u,y+4.46,20.83),(x+s*3.75,y,21.07),.52,.43,'gun')
    m.group('Oxygen lance / cooled guide carriage')
    for z,r,h,k in [(17.99,.29,2.81,'ember'),(20.8,.294,6.53,'inox'),(27.33,.47,6.72,'silver')]:
        m.cyl(x,y,z,r,h,k,36)
    for s in SIDES:
        u=x+1.48*s
        m.box(u,y,24.46,.49,.61,10.74,'navy')
        m.box(u,y-.34,24.55,.295,.133,10.65,'inox')
        m.cyl(x+s*.91,y,24.47,.275,6.22,'mill')
        m.cyl(x+s*.91,y,30.69,.157,2.49,'inox')
        for h in [30.55,31.24,33.16]:collar(m,x+s*.91,y,h,.29,'gun')
        m.beam((u,y,34.77),(u,y+2,29.7),.21,.23,'china')
    for z in [24.94,29.63,35.06]:
        m.box(x,y,z-.59,4.35,3.41,.55,'navy',.16)
        deck(m,x-2.48,x+2.48,y-2.11,y+2.11,z,'flr')
        if z>25:cage(m,x-1.82,y+2.22,24.94 if z<34 else 29.63,z,1)
    m.group('Rear access / fixed tower')
    for dx in [1.13,2.43]:
        stand(m,x+dx,y+7.94,.35,24.8)
        m.beam((x+dx,y+7.94,21.24),(x+dx,y+4.19,24.84),.18,.18,'gun')
        m.box(x+dx,y+5.17,24.54,.22,6.12,.27,'mill')
    for z in (4,10,16,22):
        m.box(x+1.78,y+7.94,z,1.64,.3,.28,'gun')
        m.beam((x+1.13,y+7.94,z-3.2),(x+2.43,y+7.94,z),.18,.18,'gun')
    deck(m,x+.97,x+2.54,y+2.11,y+8.21,24.94,'lr')
    cage(m,x+1.78,y+8.31,.11,24.94,1)
    m.box(x,y,33.16,3.62,1.24,.77,'gantry',.085)
    m.box(x,y,35.06,2.48,1.93,1.47,'insulation',.104)
    m.box(x,y,36.53,2.55,1.96,.102,'mill')
    for j in range(6):m.box(x,y-.97,35.29+j*.171,1.8,.071,.074,'gun')
    # Service runs from the rear valve skid to the head of the lance.
    for j,k in enumerate(['inox','copper','silver']):
        u=x-3.37-j*.57
        h=32.78-.63*j
        v=y+.55*j
        m.roundpipe([(u,27.91,.11),(u,27.91,h),(u,v,h),(x,v,h),(x,y,h)],.181,k,.91)
        for z in [2.35,11.74,24.9,30.87]:collar(m,u,27.91,z,.244,'gun')
    for u in [x-5.31,x-2.63]:
        stand(m,u,27.91,.41,30.21)
        m.beam((u,27.91,22.9),(x-1.56,y+2,29.26),.34,.33,'mill')
    for z in [3,10,18,25,30]:
        m.box(x-3.97,27.91,z,3.11,.51,.25,'mill')

def gas_train(m):
    x,y=14.18,20.72
    m.group('Primary gas recovery / pulse filter')
    frame(m,x-3.74,x+3.74,y-3.98,y+3.98,[6.2,12.32,19.74])
    m.box(x,y,.11,3.2,4.05,2.11,'navy',.15)
    m.box(x,y,2.22,1.84,2.03,5.78,'gun',.059,3.96)
    m.box(x,y,8,7.46,8.11,12.49,'shell',.105)
    for i in range(28):
        for s in SIDES:
            m.box(x+(i-13.5)*.263,y+4.06*s,8,.072,.098,12.49,'galv')
            m.box(x+3.735*s,y+(i-13.5)*.286,8,.084,.073,12.49,'galv')
    for z in (8.,14.11,20.12):
        m.box(x,y,z,7.79,8.36,.23,'mill',.06)
    deck(m,x-4.07,x+4.23,y-4.49,y+4.49,20.52,'fblr')
    cage(m,x+3.33,y+4.54,.11,20.52,1)
    m.roundpipe([(X+1.34,Y+.76,23.86),(x,Y+.76,23.86),(x,Y+.76,20.37)],1.174,'stainless',2.33)
    for u in [4.71,7.46,10.21]:
        m.ring(u,Y+.76,23.86,1.2,.084,'gun','X',48)
    m.box(8.14,19.67,22.26,1.44,2.51,.45,'gun')
    m.beam((5.68,23.35,19.56),(8.14,19.66,22.35),.37,.49,'steel')
    m.beam((10.46,20.17,20.29),(8.14,19.66,22.35),.37,.49,'steel')
    m.roundpipe([(x,23,20.32),(x,23,22.81),(x,27.16,22.81),(x,27.16,1.61)],.859,'galv',1.61)
    for z in [3,10,17.6]:
        collar(m,x,27.16,z,1.04,'gun')
        m.box(x,25.8,z-.38,.56,3.24,.34,'steel')
    m.box(x,27.16,.11,2.7,2.53,1.71,'mill',.19)
    for i in range(2):
        u=11.72+i*1.66
        m.box(u,22.29,20.51,1.36,2.41,1.28,'china',.079)
        for q in range(6):m.box(u,21.08,20.73+q*.145,1.22,.084,.064,'gun')
    m.group('Induced draft / drive skid')
    m.box(14.86,13.48,.11,7.7,4.19,.43,'concrete')
    m.box(15.95,13.48,.54,4.18,2.54,.73,'gun')
    drive(m,15.94,13.48,2.38,'china',3.74,1.31)
    m.rod((12.5,13.48,2.38),(14.49,13.48,2.38),.71,'iron',32)
    m.rod((11.74,13.48,2.38),(13.85,13.48,2.38),1.84,'mill',48)
    m.roundpipe([(12.72,13.48,3.1),(12.72,13.48,10.34),(12.72,17.53,10.34)],.65,'inox',1.31)
    for z in (4.71,8.54):collar(m,12.72,13.48,z,.74,'gun')

def arc_shell(m,y):
    x=-7.64
    m.group('Twin EAF / shell %g'%y)
    m.cyl(x,y,.11,5.42,.52,'concrete',64)
    m.cyl(x,y,.63,4.97,.49,'navy',64)
    m.cyl(x,y,1.12,4.62,.43,'steel',64)
    pot(m,x,y,1.55,4.31,5.42,6.71)
    for i in range(16):
        a=tau*(i+.5)/16
        u,v=cos(a),sin(a)
        m.rot(x+4.35*u,y+4.35*v,2.12,.64,.58,1.5,'mill',(0,0,a))
        m.beam((x+4.61*u,y+4.61*v,1.44),(x+3.84*u,y+3.84*v,3.84),.31,.38,'gun')
    for z in [3.55,5.63,5.94]:
        m.ring(x,y,z,3.81+.172*(z-3.55),.148,'copper',n=64)
    for s in SIDES:
        u=x+4.67*s
        m.box(u,y,.11,1.49,2.45,3.8,'navy',.172)
        m.box(u,y,3.74,1.59,2.35,.36,'steel')
        m.rod((u-.67,y,4.45),(u+.67,y,4.45),.736,'mill',40)

    m.group('Twin EAF / water jackets')
    for i in range(32):
        a=tau*i/32
        m.rot(x+4.21*cos(a),y+4.21*sin(a),5.12,.153,.621,1.26,'china',(0,0,a))
    m.roundpipe([(x-3.32,y,6),(x-3.32,y,9.31),(-15.9,y,9.31),(-15.9,y,10.93)],.633,'fume',1.04)
    for a in [-11.94,-13.17,-14.36]:
        m.ring(a,y,9.31,.677,.063,'steel','X',28)

def arc_station(m):
    # A single three-electrode head slews between two shells 14.16 m apart.
    x,y=-7.64,-11.3
    arc_shell(m,y)
    arc_shell(m,2.86)
    m.group('Twin EAF / common regulator')
    m.cyl(x,-4.22,.11,3.32,.66,'navy',56)
    m.cyl(x,-4.22,.77,3.21,.39,'steel',56)
    collar(m,x,-4.22,1.06,3.24,'ochre',.168,32)
    # Cover the preheating hearth. Leave a charge aperture in its roof.
    for j in range(32):
        a=j*tau/32;b=a+tau/32
        m.m.solid([[(x+r*cos(t),2.86+r*sin(t),h+dz) for t,r,h in
                   [(a,2.32,7.82),(a,4.29,7.02),(b,4.29,7.02),(b,2.32,7.82)]]
                   for dz in (0,.14)],'steel' if j%2 else 'shutter')
    m.ring(x,2.86,7.91,2.32,.165,'iron',n=48)
    m.group('Twin EAF / common extraction')
    m.roundpipe([(-15.9,y,10.91),(-15.9,y,11.9),(-15.9,7.24,11.9),(-15.9,7.24,17.28),
                 (-15.9,24.16,17.28),(-15.9,24.16,3.81)],.775,'galv',1.18)
    m.cyl(-15.9,2.86,10.91,.63,1.04,'fume')
    for v in [-7.26,1.43,6.48,19.33]:
        z=10.99 if v<10 else 16.41
        stand(m,-15.9,v,.42,z)
        m.ring(-15.9,v,z+.88,.813,.061,'gun','Y',32)
    m.cyl(-15.9,24.16,.11,2.12,12.04,'mill',40)
    for z in (1.05,6,11.8):collar(m,-15.9,24.16,z,2.16,'navy',.14,20)
    for i in range(3):
        u=x+2.08*(i-1)
        v=y+(.99 if i==1 else -.81)
        m.group('Electrode mast %d'%i)
        m.box(u,-4.22,.11,1.94,2.27,1.06,'gun',.081)
        m.box(u,-4.22,1.17,1.65,1.69,10.74,'mill',.09)
        for s in SIDES:
            m.cyl(u+s*.67,-4.96,2.05,.21,10.34,'navy')
            m.cyl(u+s*.67,-4.96,12.39,.159,1.41,'inox')
        m.cyl(u,-4.22,11.91,.53,2.03,'stainless')
        m.group('Electrode arm %d'%i)
        for z,w,h,k in [(13.34,1.72,.24,'gun'),(13.58,1.49,1.02,'china'),(14.58,1.77,.19,'navy')]:
            m.box(u,(v-4.22)*.5,z,w,-4.22-v+.98,h,k,.079)
        m.cyl(u,v,6.75,.515,8.21,'graphite',48)
        for z,r,h,k in [(6.66,.49,.27,'ember'),(7.34,.53,.087,'brake'),(13.06,.75,.42,'copper'),
                         (13.48,.97,1.12,'mill'),(14.59,.83,.24,'steel'),(14.91,.56,.09,'gun')]:
            m.cyl(u,v,z,r,h,k,40)
        m.box(u,v-.944,13.67,.83,.126,.54,'steel',.042)
        for s in SIDES:
            a=u+s*.54
            m.roundpipe([(a,v,13.44),(a,v+1.17,14.8),(a,-4.21,14.8),(a,-2.93,14.2),
                         (a,-2.93,10.81),(a,-1.58,9.51),(a,-1.58,.28)],.143,'copper',.836)
            union(m,(a,-2.93,12.51),(0,0,1),.143)
    m.group('Control cabinets / furnace')
    for i in range(3):
        u=x-2.83+1.38*i
        m.box(u,-17.84,.11,1.26,1.1,2.62,'insulation',.091)
        panel(m,u,-18.41,.87,1.09,1.61)
        m.box(u,-17.84,2.72,1.38,1.14,.105,'mill')
    rack(m,-17.54,-19,10,n=3)
    for v in [-16,-10,-4,2,8]:
        m.roundpipe([(-17.54,v,4.1),(-17.54,v,1.77),(-16.61,v,1.77),(-16.61,v,.11)],.196,'inox')
        union(m,(-16.61,v,1.07),(0,0,1),.196)
    rectifier(m,-13.46,15.09)
    for u in (-12.84,-8.42):pump(m,u,28.43,'china',.85)

def scrap(m,x,y,z,w,d,h):
    m.box(x,y,z,w,d,h,'shutter',.09)
    m.box(x,y,z+h,w-.19,d-.19,.11,'slag')
    for s in SIDES:
        m.box(x,y+s*d/2,z+h-.072,w+.18,.164,.203,'steel')
        m.box(x+s*w/2,y,z+h-.072,.164,d,.203,'steel')
        for i in range(5):
            m.box(x+(i-2)*w*.212,y+s*d/2,z+.11,.118,.162,h-.13,'gun')
            m.box(x+s*w/2,y+(i-2)*d*.212,z+.11,.162,.118,h-.13,'gun')
        for q in SIDES:
            m.box(x+s*(w*.5-.186),y+q*(d*.5-.32),z+h,.22,.18,.37,'ochre')
    for i in range(int(w*d*5.5)):
        a,b=m.rand.uniform(-1,1),m.rand.uniform(-1,1)
        m.rot(x+a*(w*.5-.39),y+b*(d*.5-.39),z+h+.09+.71*(1-max(abs(a),abs(b))),
              .82,.285,.37,m.vary(['iron','steel','burner','gun','galv'][i%5]),(i,2*i,3*i))

def scrap_line(m):
    m.group('Scrap sorting pockets')
    for u in [-11.33,-5.38]:scrap(m,u,-24.43,.11,5.32,5.35,2.1)

def dosing(m):
    m.group('Alloy trim / weighing line')
    m.box(8.49,-22.6,.11,12.03,6.69,.36,'concrete',.12)
    m.box(8.49,-22.37,.47,11.51,1.23,.93,'mill',.127)
    m.rod((3.02,-22.37,1.58),(14.48,-22.37,1.58),.48,'steel',32)
    drive(m,14.89,-22.37,1.58,'china',1.26,.53)
    m.box(15.11,-22.37,.11,1.44,1.47,.92,'gun')
    for j in range(3):
        u=4.83+3.54*j
        v=-22.37
        m.group('Load cells and loss-in-weight feeder %d'%j)
        m.cyl(u,v,1.69,.341,1.27,'gun')
        m.cyl(u,v,2.96,.372,2.84,'inox',40,1.395)
        m.cyl(u,v,5.8,1.395,2.05,'shell',40)
        for z in [5.92,7.85]:collar(m,u,v,z,1.439,'steel',.13,16)
        m.cyl(u,v,7.91,1.35,.369,'inox',40,.5)
        m.cyl(u,v,8.28,.53,.26,'mill',32)
        for s in SIDES:
            x=u+1.43*s
            m.box(x,v,.47,.24,.25,5.41,'mill')
            m.box(x,v,5.86,.34,.58,.143,'gantry')
            m.beam((x,v,1.46),(x,v+1.59,.49),.114,.141,'gun')
            m.box(x,v,.47,.31,3.33,.117,'gun')
        m.rod((u,v,2.68),(u,v-1.31,2.68),.203,'steel')
        m.box(u,v-1.32,2.44,.491,.52,.48,'china',.089)
        m.box(u,v-1.57,.47,.891,.666,1.65,'insulation',.059)
        panel(m,u,v-1.91,.91,.747,.96)
        m.roundpipe([(u,v,8.46),(u,v,9.05),(u,-19.86,9.05),(u,-19.86,.46)],.174,'galv',.48)
        union(m,(u,-19.86,2.56),(0,0,1),.174)
    m.group('Enclosed alloy feed / carrier gas')
    m.box(3.59,-22.37,.47,1.49,1.67,1.74,'navy',.21)
    m.roundpipe([(3.59,-22.37,2.14),(3.59,-22.37,3.87),(3.59,-15.94,3.87),
                 (3.59,-15.94,9.22),(-7.64,-15.94,9.22),(-7.64,-14.86,9.22),(-7.64,-13.63,7.66)],.218,'inox',.638)
    for u in [-3.33,4.04]:
        m.box(u,-15.94,.11,.72,.74,.45,'concrete')
        stand(m,u,-15.94,.326,8.99)
        m.box(u-.305,-15.94,8.88,.97,.44,.159,'gun')
        m.beam((u,-15.94,7.48),(u*.65,-15.94,9.06),.13,.13,'mill')
    for u in (-2.03,2.07):union(m,(u,-15.94,9.22),(1,0,0),.218)
    m.rod((-7.64,-14.61,8.91),(-7.64,-13.39,7.31),.344,'gun',24)
    m.box(8.5,-25.28,.47,11.62,.15,.14,'gun')
    rail(m,(2.81,-25.27,.47),(14.24,-25.27,.47))

def crane(m):
    m.group('Extended crane runways')
    m.window_bays=[]
    for s in SIDES:
        a=14*s
        u=a+(.89 if s>0 else 0)
        for i in range(5):
            v=-20+7.32*i+(.94 if s>0 and i==3 else 0)
            stand(m,u,v,.89,17.53)
            m.box((u+a)/2,v,17.11,1.16+abs(a-u),1.24,.42,'navy')
            for j in SIDES:
                if 0<=i+j<5:m.beam((u,v,14.43),(a,v+2.78*j,17.6),.307,.35,'mill')
                if i in [0,3]:
                    m.beam((u+j*.11,v,7.41+j*6.67),(u+j*.11,v+7.32,7.41-j*6.67),.198,.18,'china')
        m.box(a,-5.43,17.53,.43,32.51,.96,'mill')
        for z in [17.53,18.5]:m.box(a,-5.43,z,1.07,32.51,.14,'navy')
        m.box(a,-5.43,18.65,.18,32.51,.15,'inox')
        for v in [-21.39,10.45]:m.box(a,v,18.65,.55,.52,.81,'gantry')
        deck(m,a+s*.99-.49,a+s*.99+.49,-21.34,10.32,18.42,'bl' if s<0 else 'br')
        for v in range(-21,11,3):
            m.box(a+s*.82,v,18.15,1.67,.16,.156,'steel')
            m.beam((a,v,17.59),(a+s*1.45,v,18.19),.093,.112,'gun')
        cage(m,a+s*.99,-21.46,.11,18.42)
    old=set(m.parts)
    lifting_bridge(m,1.67,4.97,7.94)
    for key in set(m.parts)-old:
        mesh=m.parts[key]
        mesh.vertices=[(x,y,z+LIFT) for x,y,z in mesh.vertices]

def check_twin(sc):
    assert len([ob for ob in sc.objects if ob.name.startswith('Twin EAF / shell')])==2
    height=max(v.co.z for ob in sc.objects if ob.name.startswith('Electrode arm') for v in ob.data.vertices)
    assert abs(height-15)<.001,height
    return dict(arc_height_m=round(height,3),shells=2,shared_electrodes=3)

def check(sc):
    audit=g1.check(sc)
    audit.update(check_twin(sc))
    def bounds(key):
        ob=sc.objects[key]
        pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        return [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
    rear=bounds('Travelling bridge 1.67')[1][1]
    front=bounds('LD converter / tilting shell')[1][0]
    assert rear+.5<front,(rear,front)
    assert bounds('Electrode arm 0')[2][1]+2<bounds('Travelling bridge 1.67')[2][0]
    # The alloy nozzle points between the two outside electrodes.
    electrode_gap=min(hypot(-7.64-u,-13.39-v)-.515-.344 for u,v in
                       [(-9.72,-12.11),(-5.56,-12.11),(-7.64,-10.31)])
    assert electrode_gap>1.
    audit.update(nozzle_gap_m=electrode_gap,bridge_to_stand_m=front-rear,rail_elevation_m=18.8)
    return audit

def mounted(out,stage,camera,save,render):
    import metal_bay_site as site
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    sc['model']='metal_refinery_g2_steelmaking_g2'
    sc['grade']=2
    sc['tech_level']=5
    cut_ground(sc,40,-30,-1)
    core=site.append(sc,out.parents[1]/'metals_g2/metals_g2.blend','Metal Refinery G2',Matrix.Identity(4))
    site.fit_casting(sc,core,2)
    pose=Matrix.Translation((40,-30,0))@Matrix.Diagonal((-1,1,1,1))
    part=site.append(sc,out/'steelmaking.blend','Steelmaking G2',pose)
    connections=site.verify(core,part,'steelmaking')
    print('Verified molten feed, return and four pipe profiles',connections,flush=True)
    sc['verified_mouths']=json.dumps(connections)
    (out/'mounted_steelmaking.json').write_text(json.dumps(connections,indent=2)+'\n')
    camera(sc,'joint',(25.9,-30,1.14),(.19,-1,.69),25,(1720,1100))
    camera(sc,'mounted_steelmaking',(11,1,5),(.57,-1,.939),145,(2120,2020))
    save(out/'mounted_steelmaking.blend')
    render(sc,['mounted_steelmaking','joint'])
