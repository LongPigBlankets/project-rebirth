from metal_bay_kit import *
from polymer_finish import union
ANGLE=(.31,-1,.64)
DETAIL=[('tap',(4,-9,6),(-.26,-1,.38),15)]
MOTION='Charge conveyor, guided ladle and tapping stream'

def build(m):
    x,y=2,4
    from metal_blast import furnace, SMELT_RADIUS
    furnace(m,x,y,SMELT_RADIUS)
    m.group('Furnace access')
    balcony(m,x,y,8.55,SMELT_RADIUS,.93,.12,True)
    cage(m,x,11.02,.11,8.55,1)
    cage(m,x,11.02,8.55,16.17,1)
    deck(m,x-.6,x+.6,10.16,11.19,16.17,'lr')
    m.group('Tapping surround')
    for v,r,k in [(-2.31,1.28,'iron'),(-2.59,1.09,'oxide'),(-2.86,.84,'gun'),(-3.14,.708,'clay')]:
        m.rod((2,v+.5,5.66),(2,v,5.66),r,k,48)
    m.group('Charging tower')
    for u in [-11,-8]:
        for v in [-2,6]:
            stand(m,u,v,.7,25.5)
            m.beam((u,v,17),(u+3.45,v,22),.42,.42,'mill')
        for j in range(4):
            for s in SIDES:
                m.beam((u,-2,3.25+6.14*j+s*2.97),(u,6,3.25+6.14*j-s*2.97),.229,.24,'mill')
            m.box(u,2,6.14*(j+1),.31,8.16,.42,'mill')
    for u in [-11,-8]:
        for v in [-2,6]:
            m.box(u,v,25.5,.46,.46,17.22,'mill')
        for j in range(3):
            z=25.5+5.74*j
            m.box(u,2,z,.46,8.45,.37,'gun')
            for t in SIDES:m.beam((u,2+t*4,z),(u,2-t*4,z+5.74),.212,.21,'mill')
    m.box(-9.5,2,19.17,2.31,4.6,23.6,'green')
    for i in range(23):
        m.box(-9.5,2,20+i,2.46,4.72,.104,'iron')
    for z in (25.5,34.11,42.72):
        deck(m,-11.62,-7.54,-2.46,6.5,z,'flr')
    cage(m,-9.5,6.54,.11,42.72,1)
    drive(m,-9.5,2,43.81,'green',3.12,.96)
    m.box(-4.69,3,41.14,10.9,1.92,1.54,'mill')
    for v in (2,4):
        m.box(-4.69,v,41.13,10.9,.28,.27,'gun')
        for i in range(8):
            m.beam((-9+i*1.29,v,41.32),(-7.71+i*1.29,v,42.64),.14,.14,'steel')
    m.beam((-7.96,3,35.64),(-4,3,41.3),.29,.31,'gun')
    m.box(-9.5,2,42.79,3.35,2.42,.326,'iron')
    m.group('Inclined burden feeder')
    def h(v):return 2.31+(v+21)*.943
    for s in SIDES:
        u=-7.48+s*1.64
        m.beam((u,-21,1.82),(u,.2,21.81),.236,.31,'iron')
        for v in [-20,-13,-6]:
            stand(m,u,v,.42,h(v)-.37)
            m.beam((u,v,h(v)-2.2),(u,v+2,h(v)+1.39),.181,.21,'mill')
    m.box(-7.48,.87,21.45,3.36,3.46,3.78,'gun',.18)
    m.box(-7.48,1.37,25.17,3.03,3.96,.29,'steel')
    drive(m,-5.44,.7,23.25,'green',1.24,.69)
    for s in SIDES:
        m.box(-7.48+s*1.61,.66,23.18,.111,2.55,1.9,'mill')
        for j in range(3):
            y=-20+7*j
            m.beam((-7.48-1.67*s,y,.69),(-7.48+1.67*s,y,h(y)-1.71),.109,.123,'mill')
    m.group('Side service stair')
    landing=stairs(m,11.74,2.07,8.55,4)
    deck(m,8.81,12.835,landing-.53,landing+.49,8.55,'b')

    m.group('Bin feeder')
    m.box(-8,-24,.63,15.5,1.64,.68,'iron')
    m.box(-7.48,-22,.64,2.54,4.35,1.61,'mill')
    for u in [-13,-8,-3]:bin_set(m,u,-24,4.86,4.52)
    m.group('Clean gas / cyclones')
    for u in [-3,5]:
        frame(m,u-2.37,u+2.37,16,21,[5,11])
        m.cyl(u,18.5,4,.45,6.96,'mill',40,2.26)
        m.cyl(u,18.5,10.96,2.26,8.5,'green',40)
        m.cyl(u,18.5,19.46,2.26,.76,'mill',40,1.31)
        for z in [11,15,19.44]:collar(m,u,18.5,z,2.3,'gun',.16)
        m.roundpipe([(2+(u-1)*.41,6.42,34.48),(u,14.85,36.91),(u,14.85,17.75),(u,17.3,17.75)],.94,'galv',1.45)
        for z in [20,25,30,34.1]:collar(m,u,14.85,z,.99,'gun',.157,12)
        if u<0:m.roundpipe([(u,18.5,20),(u,18.5,24.7),(9.03,18.5,24.7)],.94,'inox',2.22)
        else:m.cyl(u,18.5,20,.94,4.7,'inox',32)
        m.cyl(u,18.5,.11,.86,3.89,'iron')
    m.roundpipe([(8.8,18.5,24.7),(13.32,18.5,24.7),(13.32,18.5,18.31)],1.16,'galv',2.45)
    m.group('Baghouse / steelwork')
    frame(m,10.1,16.55,15.32,21.68,[7.2,12.71])
    m.box(13.32,18.5,2.24,1.5,1.5,5.04,'gun',.04,4.14)
    m.box(13.32,18.5,7.28,6.72,6.64,11.88,'zincpanel')
    for j in range(34):
        for s in SIDES:
            m.box(10.12+j*.194,18.5+s*3.335,7.29,.067,.102,11.83,'zincfold')
            m.box(13.32+3.39*s,15.3+j*.194,7.29,.102,.069,11.83,'zincfold')
    deck(m,9.34,17.32,14.49,22.51,19.3,'fblr')
    cage(m,14,22.59,.11,19.3,1)
    m.roundpipe([(13.32,21.64,14),(13.32,25,14),(13.32,25,22.3)],.94,'steel',1.67)
    m.cyl(13.32,25,.11,1.34,14,'gun')
    m.group('Hydraulic auxiliaries')
    for v in [-9,-4,1.2,7.3,12]:
        pump(m,-15,v,'green',1.28)
    rack(m,-18.47,-17,23,4.7,4)
    for j in range(3):
        u=14+j*1.35
        m.roundpipe([(u,4,.11),(u,4,7+j*1.1),(u,9,7+j*1.1),(5.16,9,7+j*1.1)],.33,'galv')
        union(m,(u,4,3),(0,0,1),.33)
    blast(m)
    recovery(m)

DETAIL.append(('stoves',(11,-10,8),(.83,-1,.52),32))

def blast(m):
    # Travelling air loop with alternating stoves and branch tuyeres.
    m.group('Hot blast / distribution')
    arc=[(2+7.39*cos(a),4+7.39*sin(a),6.54) for a in [-1.326+.139*j for j in range(9)]]
    m.tube(arc,.62,'burner',24)
    m.rod(arc[-1],(7.92,2.42,6.47),.62,'burner',24)
    for x,y,z in arc[::2]:
        u,v=(x-2)/7.39,(y-4)/7.39
        m.roundpipe([(x,y,z),(x,y,4.41),(2+5.96*u,4+5.96*v,4.08)],.27,'gun',.39)
        collar(m,x,y,5.39,.36,'brassTap',.12,8)
        m.rod((x+.13*u,y+.13*v,4.4),(x+.36*u,y+.36*v,4.4),.196,'copper')
        m.beam((x,y,5.88),(x-1.28*u,y-1.28*v,5.1),.126,.176,'steel')
    for j,y in enumerate([-9.55,-17.79]):
        m.group('Regenerative air heater %d'%j)
        x=14
        m.cyl(x,y,.11,3.46,.72,'concrete',48)
        m.cyl(x,y,.83,3.16,1,'iron',48)
        for i in range(6):
            z=1.83+i*2.17
            m.cyl(x,y,z,3.05,2.17,m.vary('blast'),48)
            collar(m,x,y,z,3.098,'iron',.118,24)
        m.oval(x,y,14.83,3.059,3.059,2.26,'burner',48)
        collar(m,x,y,14.81,3.13,'gun',.17,24)
        balcony(m,x,y,12.2,3.09,.9,.12,True)
        cage(m,x,y+4,.11,12.2,1)
        for z in [2.71,13.53]:
            m.rod((x,y-2.8,z),(x,y-3.29,z),.68,'iron',32)
            m.rod((x,y-3.29,z),(x,y-3.36,z),.56,'blast',32)
            for i in range(12):
                a=tau*i/12
                m.rod((x+.48*cos(a),y-3.34,z+.48*sin(a)),(x+.48*cos(a),y-3.42,z+.48*sin(a)),.043,'steel',6)
        m.roundpipe([(x,y,16.91),(x,y,18.48),(9.04,y,18.48),(9.04,y,6.54),(9.04,y+1.62,6.54)],.62,'blast',1.37)
        m.roundpipe([(x,y,4.72),(18.21,y,4.72),(18.21,y,2.88)],.46,'galv',.76)
        for z in [7.92,10.46,15.47]:
            collar(m,9.04,y,z,.727,'gun')
            m.box(9.97,y,z-.41,2.32,.29,.27,'steel')
        for x1 in [9.04,17.57]:
            m.roundpipe([(14,y,2.3),(x1,y,2.3),(x1,y,.11)],.21,'steel',.46)
    m.rod((9.04,-16.17,6.54),(9.04,-9.55,6.54),.62,'burner',32)
    m.rod((9.04,-7.93,6.54),arc[4],.62,'burner',32)
    m.group('Air blower / hot blast')
    m.box(12,-24.97,.11,11,4.5,.54,'concrete',.08)
    m.box(10,-24.97,.65,5,2.24,.72,'gun')
    drive(m,10,-24.97,2.46,'green',4.54,1.29)
    m.rod((11,-24.97,2.46),(15.27,-24.97,2.46),.53,'steel')
    for x,w,r,k in [(13,.36,1,'yellow'),(13.49,1.84,1.87,'mill'),(15.33,.21,1.99,'iron'),(15.54,.85,1.38,'galv')]:
        m.rod((x,-24.97,2.46),(x+w,-24.97,2.46),r,k,40)
    m.roundpipe([(16.32,-24.97,2.46),(18.21,-24.97,2.46),(18.21,-24,2.88),(18.21,-9.55,2.88)],.46,'galv',.77)
    for v in [-22.5,-14]:
        stand(m,18.21,v,.31,2.42)
        union(m,(18.21,v,2.88),(0,1,0),.46)

def recovery(m):
    m.group('Condensate knockout and tar receivers')
    m.roundpipe([(-13.17,19,11.47),(-6.32,19,11.47),(-6.32,19,1.2),(-3,19,1.2)],.32,'steel',.92)
    for u in [-14,-8.95]:
        vessel(m,u,19,.11,2.09,9.84,'mill','gun')
        m.roundpipe([(u,19,9.78),(u,19,11.47),(u+.83,19,11.47)],.32,'steel',.92)
        m.roundpipe([(u,19,.87),(u,24,.87),(u,24,2.12)],.22,'gun')
    drum(m,-11.53,24,2.25,1.76,9.21,'blast')
    for x in [-14,-9.4]:
        m.ring(x,24,2.25,1.79,.093,'iron','X',48)
    m.roundpipe([(-11.53,24,3.83),(-11.53,24,5),(-18.47,24,5),(-18.47,22,5)],.18,'galv')
