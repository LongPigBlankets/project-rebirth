"""Mechanical Assembly B. West rear bay, loading face at x=20 m."""
from manufacturing_line import *
from factory_stock import place
from manufacturing_hall import pitch
from manufacturing_rain import channel
from fabrication import cladding,transfer

palette.update(ocean='21547D',cast='71757B',slab='A6A499',signal='FFBE18')
metals.update(('ocean','cast','signal'))
CENTRES=(-8.0,-.2,7.6,15.4)

def panes(m,x,y,z,w,h,n,side=False):
    def panel(u,v,b,a,d,c,k):
        if side:m.box(x+v,y+u,b,d,a,c,k)
        else:m.box(x+u,y+v,b,a,d,c,k)
    m.group('Recessed glazing')
    for j in range(n+1):
        panel((j/n-.5)*w,0,z,.131,.21,h,'graphite')
    for t in (0,.33,.73,1):
        panel(0,0,z+t*h-.055,w,.193,.11,'gun')
    panel(0,-.05,z-.19,w+.19,.53,.152,'galv')
    m.group('Window glass')
    panel(0,.036,z,w,.016,h,'clear')

def vent(m,x,y,z):
    m.box(x,y,z,1.85,1.45,.15,'steel')
    m.box(x,y,z+.15,1.6,1.22,.51,'gun')
    for i in range(5):m.box(x,y,z+.21+.11*i,1.69,1.31,.055,'galv')
    m.box(x,y,z+.74,1.82,1.44,.19,'inox',.04,.81)

def store(m):
    # Parts wing, continuous outer weather wall, inner glazing and cross passage.
    for x in (-19.45,-12.34):
        for lo,hi in [(-29.4,-2.1),(2.1,16.4)]:
            cladding(m,True,x,lo,hi,2.61,'workBrick')
            n=round((hi-lo)/3.)
            panes(m,x, (hi+lo)/2,2.59,hi-lo,2.41,n,True)
            m.group('Parts store')
            for j in range(n+1):
                u=lo+j*(hi-lo)/n
                m.box(x,u,2.5,.255,.155,4.3,'gun')
            m.box(x,(hi+lo)*.5,5.05,.29,hi-lo,1.75,'ivory')
        m.box(x,0,4.44,.29,4.25,2.36,'ivory')
        m.box(x,0,4.34,.394,4.5,.215,'gun')
        for j in range(177):
            y=-29.29+.259*j
            m.box(x,y,5.09,.342,.042,1.68,'ivory')
    m.group('Store racks')
    for y in (-25,-18,-11,-5,6,13):
        bench(m,-15.8,y)
        for s in SIDES:m.box(-15.8+s*1.77,y+.71,.11,.12,.16,4.41,'steel')
        for z in (2.62,4.12):
            m.box(-15.8,y+.71,z,3.62,.88,.14,'gantry')
            for i in range(5):
                m.box(-17.18+i*.69,y+.71,z+.14,.62,.75,.394,'ocean' if i%2 else 'sage',.05)
    m.group('Store roof')
    pitch(m,-15.9,-6.58,3.72,46.24,6.79,.92)
    for s in SIDES:
        u,v,z=channel(m,-15.9+s*3.854,-29.72,16.33,6.71,.246,.193,False)
        m.cyl(u,v,.11,.092,z-.11,'steel',18)
        for i in range(4):m.cyl(u,v,.2+1.66*i,.134,.12,'galv',16)
        for j in range(15):
            m.box(-15.9+s*(j+.5)*.24,-29.41,6.64,.242,.22,1.07-j*.061,'ivory')
        m.box(-15.9+s*3.19,-29.41,.11,.72,.24,6.54,'endBrick')
    for y in [-25,-14,-3,8]:
        m.box(-15.9,y,7.42,1.84,1.43,.35,'gun')
        vent(m,-15.9,y,7.77)
    m.box(-15.9,-29.43,4.72,5.71,.28,1.99,'ivory')
    for j in range(9):m.box(-15.9,-29.61,4.79+j*.21,5.8,.14,.154,'steel')

def roof(m):
    m.group('Test hall roof')
    m.box(0,23,12.44,39.12,13.42,.37,'gun')
    for i in range(26):
        u=(i-12.5)*1.49
        m.box(u,23,12.81,1.484,12.92,.046,m.vary('cast'))
        m.box(u+.739,23,12.85,.026,12.91,.037,'graphite')
    for s in SIDES:
        for z,h,k in [(12.79,.59,'ivory'),(13.38,.083,'steel')]:
            m.box(19.43*s,23,z,.284,13.41,h,k)
            m.box(0,23+s*6.54,z,38.9,.283,h,k)
        for y in (19.5,26.6):
            m.cyl(19.73*s,y,.11,.114,13.05,'galv')
            m.roundpipe([(19.73*s,y,12.39),(19.73*s,y,13.05),(19.19*s,y,13.05)],.115,'steel',.16)
            for j in range(7):m.cyl(19.73*s,y,.25+1.88*j,.146,.083,'gun')
        vent(m,s*2.22,19.23,12.86)
        x=s*9
        for u in (-2.6,2.6):m.box(x+u,23,12.857,.3,5.46,.373,'steel')
        m.box(x,23,13.23,6.92,4.98,1.93,'tank',.084)
        for i in range(3):
            a=x+(i-1)*2.24
            m.box(a,20.48,13.43,1.96,.081,1.48,'gun')
            for j in range(12):m.box(a,20.4,13.46+j*.121,1.98,.133,.037,'steel')
            for d in SIDES:
                y=23+1.18*d
                m.cyl(a,y,15.16,.957,.105,'graphite',32)
                m.ring(a,y,15.27,.919,.067,'inox','Z',36)
                for j in range(6):
                    t=tau*j/6
                    m.rot(a+.44*cos(t),y+.44*sin(t),15.294,.764,.251,.04,'steel',(.2,0,t))
                m.cyl(a,y,15.285,.212,.154,'silver',20)
                for j in range(5):m.ring(a,y,15.43,.23+.16*j,.016,'graphite','Z',30)
        x=16.52*s
        m.box(x,23,12.86,3.18,3.18,.21,'steel')
        for y in (21.5,24.54):
            rail(m,(x-1.51,y,13.065),(x+1.51,y,13.065))
        rail(m,(x+1.51*s,21.5,13.06),(x+1.51*s,24.55,13.06))
        for z,r,h,k in [(13.07,.87,.42,'gun'),(13.49,.44,1.19,'galv'),(14.68,.68,3.14,'inox'),(17.82,.407,1.37,'steel')]:
            m.cyl(x,23,z,r,h,k,36)
            m.cyl(x,23,z,r+.064,.12,'graphite',36)
        m.cyl(x,23,19.19,.69,.36,'inox',32,.087)
        for q in SIDES:
            m.roundpipe([(s*12.04,23+q*.69,14.11),(s*13.82,23+q*.69,14.11),(s*13.82,23+q*.69,12.64)],.138,'steel',.36)

def test_hall(m):
    for x in (-19.42,19.42):cladding(m,True,x,16.5,29.38,12.5,'workBrick')
    cladding(m,False,29.38,-19.42,19.42,12.5,'endBrick')
    m.group('Dynamometer bays')
    m.box(0,16.53,5.32,38.91,.35,1.47,'endBrick')
    m.box(0,16.53,6.79,38.91,.52,.38,'gun')
    m.box(0,16.53,7.17,38.91,.4,.65,'ivory')
    m.box(0,16.53,11.61,38.91,.4,.84,'ivory')
    for s in SIDES:m.box(18.95*s,16.53,7.8,1.09,.43,3.86,'ivory')
    m.box(-15.89,16.53,.11,7.04,.38,5.24,'endBrick')
    for j in range(5):
        x=-11.9+7.8*j
        m.box(x,16.53,.11,.99,.38,5.24,'endBrick')
        m.box(x,16.31,.11,.35,.22,6.68,'graphite')
        m.box(x,22.91,.11,.284,12.31,6.54,'steel')
        for s in SIDES:
            u=x+s*.305
            m.box(u,16.19,.11,.37,.38,3.26,'gantry',.046)
            for i in range(5):m.rot(u,15.992,.42+.623*i,.363,.03,.278,'black',(0,-.28,0))
    panes(m,0,16.56,7.88,36.8,3.69,24)
    m.group('Four test cells')
    for x in CENTRES:
        for s in SIDES:m.box(x+3.434*s,16.53,.11,.14,.59,5.22,'gun')
        m.box(x,16.5,5.19,7.07,.65,.29,'graphite')
        for j in range(4):m.box(x,16.53,4.69+.131*j,6.79,.134,.119,'galv')
        m.box(x,16.22,5.73,1.75,.34,.41,'gun')
        m.box(x,15.97,5.79,1.53,.23,.26,'lamp')
        m.box(x,20.81,.11,6.42,4.18,.31,'steel',.082)
        # Align the drive shaft with the brake coupling at x+.845 and z=1.71.
        m.box(x-.709,20.71,.42,3.42,2.38,.253,'gun',.053)
        place(m,'motor',x-.709,20.71,.673,3.108,2.28,2.4,1)
        drive(m,x+2,20.71,1.71,'gun',1.67,.868)
        m.box(x+2,20.71,.42,1.45,1.54,.66,'gun')
        for j in range(8):m.box(x+.93,19.69,.42+j*.223,.74,.12,.075,'signal')
        for d in SIDES:m.box(x+.93+d*.41,19.69,.42,.087,.154,1.84,'signal')
        bench(m,x,24.12)
        m.box(x,19.41,5.75,5.47,.29,.154,'lamp')
        for s in SIDES:m.cyl(x+s*2.21,19.41,5.88,.04,.82,'steel')
        m.roundpipe([(x+2.,21.01,2.26),(x+2.,23,3.54),(x+2.,23,5.36)],.19,'steel')
        m.cyl(x+2.,23,4.53,.249,.124,'inox')
    # Each pair of cells feeds a shared silencer via an overhead duct.
    for a,b in [(-15.8,1.8),(9.6,17.4)]:
        m.rod((a,23,5.36),(b,23,5.36),.293,'steel',32)
        for j in range(7):
            u=a+(b-a)*(j+.5)/7
            m.ring(u,23,5.36,.31,.04,'inox','X',24)
            m.cyl(u,23,5.65,.042,.91,'gun')
    for x in (-15.8,16.52):
        m.roundpipe([(x,23,5.36),(x,23,11.43),(16.52 if x>0 else -16.52,23.01,12.56),(16.52 if x>0 else -16.52,23,13.38)],.32,'galv',.42)
    for s in SIDES:
        m.box(3+s*1.42,10.08,.11,.12,11.24,.012,'signal')
        m.box(3+s*1.42,-16.11,.11,.12,17.9,.012,'signal')
        m.box(3+s*11,-2.77,.11,9.14,.11,.012,'signal')
    m.group('Glazed control gallery')
    # Central deck with a stairwell along the west return.
    m.box(1.29,22.97,6.55,36.27,12.85,.338,'concrete')
    for lo,hi in [(16.6,18.76),(27.24,29.36)]:m.box(-18.13,(lo+hi)*.5,6.55,2.58,hi-lo,.338,'concrete')
    stairs(m,-18.08,23,6.888,2)
    for i in range(8):
        x=-14.98+4.16*i
        m.box(x,19.98,6.888,3.68,1.25,1.11,'china',.061)
        m.box(x,19.98,7.998,3.81,1.36,.128,'oak')
        for u in (x-.77,x+.77):
            m.box(u,19.98,8.126,.18,.31,.512,'steel')
            m.box(u,19.84,8.46,1.396,.145,.872,'graphite',.053)
            m.box(u,19.76,8.55,1.25,.026,.706,'china')
            for j in range(4):m.box(u-.21,19.74,8.61+.132*j,.622,.018,.036,'silver')
            m.box(u,19.49,8.127,1.053,.33,.085,'gun')
        m.cyl(x,21.42,6.888,.136,.67,'iron')
        m.box(x,21.42,7.558,.85,.71,.14,'gun',.14)
        m.box(x,21.79,7.57,.85,.16,.95,'ocean',.053)
        m.box(x,25.5,6.888,2.98,.973,3.78,'sage',.032)
        for j in range(4):m.box(x-1.09+.73*j,25.,7.25,.636,.068,3.23,'steel')
        m.box(x,19.8,12.22,3.34,.43,.19,'lamp')
    roof(m)

def hoist_jib(m,x,y,s):
    m.group('Pedestal and jib %d'%s)
    m.box(x,y,.11,2.67,2.67,.335,'concrete',.14)
    m.cyl(x,y,.445,1.17,.19,'iron',32)
    for j in range(14):
        a=tau*j/14
        m.cyl(x+.99*cos(a),y+.99*sin(a),.635,.084,.191,'inox',6)
    m.cyl(x,y,.635,.673,8.64,'gantry',40)
    for z in (1.,7.52,9.18):m.cyl(x,y,z,.806,.21,'gantryweb',36)
    m.cyl(x,y,9.39,.729,.098,'inox',32)
    console(m,x,y-.66,1.1)
    m.box(x+3.78*s,y,7.98,7.88,.43,.926,'gantry')
    for z in (7.87,8.9):m.box(x+3.78*s,y,z,7.93,.87,.116,'gantrylip')
    m.beam((x,y,6.36),(x+2.64*s,y,7.9),.29,.331,'gantryweb')
    m.box(x+7.56*s,y,7.72,.179,.91,1.07,'iron')
    for j in range(4):
        m.box(x+s*(1.52+j*1.84),y,7.989,.084,.79,.9,'gantryweb')
    a=x+6.25*s
    m.box(a,y,7.401,1.2,1.1,.461,'gun',.062)
    m.rod((a,y-.674,7.223),(a,y+.674,7.223),.388,'tool',28)
    for q in SIDES:
        m.rod((a+.24*q,y,7.02),(a+.08*q,y,6.29),.044,'iron')
        m.rod((a+.06*q,y,6.24),(a+q*1.64,y,5.46),.053,'iron')
        for d in SIDES:
            m.rod((a+q*1.413,y,5.23),(a+q*1.38,y+d*(.823 if s==-1 else .411),4.63),.049,'gun')
    m.box(a,y,5.19,3.56,.47,.314,'signal')
    m.ring(a,y,6.26,.138,.046,'gun','Y',16)
    if s==1:
        m.rod((a-2.195,y,4.33),(a+2.195,y,4.33),.248,'machined',32)
        m.rod((a-1.43,y,4.33),(a+1.43,y,4.33),.663,'iron',32)
        for j in range(22):
            t=tau*j/22
            m.rod((a-1.31,y+.664*cos(t),4.33+.664*sin(t)),(a+1.31,y+.664*cos(t),4.33+.664*sin(t)),.044,'copper')
    else:
        m.box(a,y,4.268,3.64,1.93,.426,'steel',.076)
        for j in range(6):
            u=a+(j-2.5)*.565
            for d in SIDES:m.cyl(u,y+d*.425,4.694,.217,.034,'gun',16)
            m.rod((u,y-.963,4.489),(u,y-1.049,4.489),.175,'iron',20)

def station(m,x,y,i):
    m.group('Assembly stand %d'%i)
    m.box(x,y,.11,6.7,4.88,.24,'graphite',.1)
    m.box(x,y,.35,6.45,4.66,.13,'cast')
    for s in SIDES:
        for j in range(2):
            v=y+j*1.95-1.
            m.box(x+3.43*s,v,.11,.112,2.01,.123,'tool')
            m.box(x+3.43*s,v,1.93,.112,2.01,.104,'tool')
            for k in range(11):m.box(x+3.43*s,v-.92+.184*k,.23,.026,.029,1.71,'iron')
            for k in range(8):m.box(x+3.43*s,v,.36+.198*k,.028,1.86,.024,'iron')
        for j in range(3):m.box(x+3.43*s,y+j*1.95-1.97,.11,.117,.102,1.923,'tool')
    # Keep the travel envelope under the two suspended crane loads clear.
    good,w,h,turn=[('motor',4.44,2.88,1),('transformer',4.91,4.19,0),
                   ('vessel',4.67,3.1,1),('engine',3.89,3.39,0)][i]
    place(m,good,x,y,.48,w,4.18,h,turn)

def indexer(m):
    x=3.
    # Rotation surface flush to the top of the incoming pallet conveyor.
    m.group('Indexing annulus')
    m.cyl(x,0,.11,6.14,.29,'steel',96)
    m.cyl(x,0,.4,5.89,.858,'gun',96)
    m.cyl(x,0,1.258,6.032,.219,'signal',96)
    for j in range(48):
        t=tau*j/48
        m.rot(x+5.771*cos(t),5.771*sin(t),1.481,.561,.343,.013,'graphite',(0,0,t+.23))
    m.group('Indexing table',(x,0,1.52))
    m.cyl(x,0,1.403,5.51,.117,'steel',96)
    m.cyl(x,0,1.52,.96,.066,'machined',48)
    for j in range(16):
        a=j*tau/16
        m.cyl(x+.791*cos(a),.791*sin(a),1.586,.073,.052,'gun',6)
    for j in range(8):
        a=j*tau/8
        for r,w,d,z,h,k in [(3.1,4.26,.197,1.52,.017,'gun'),(4.74,.396,1.29,1.537,.126,'cast'),(4.74,.111,1.18,1.663,.071,'inox')]:
            m.rot(x+r*cos(a),r*sin(a),z+h*.5,w,d,h,k,(0,0,a))
        for q in SIDES:
            m.cyl(x+4.74*cos(a)+q*.47*sin(a),4.74*sin(a)-q*.47*cos(a),1.734,.064,.076,'graphite',6)
    transfer(m,9.17,False)

def build(m):
    m.group('Expansion joints')
    m.box(0,0,0,40,60,.086,'mortar')
    for i in range(10):
        for j in range(15):m.box(i*4-18,j*4-28,.083,3.982,3.982,.027,m.vary('paving'),.007)
    store(m)
    test_hall(m)
    indexer(m)
    for i,(x,y) in enumerate([(-4.15,9.77),(10.16,9.77),(-4.15,-11.95),(10.16,-11.95)]):
        station(m,x,y,i)
        m.group('Line benches')
        bench(m,x,y-3.83,empty=True)
        for dx in (-.69,.69):
            place(m,'moving_parts' if i%2 else 'wire',x+dx,y-3.98,1.308,1.21,1.16,.8,1)
        console(m,x+2.38,y-3.78,.11)
        for s in SIDES:
            m.box(x+s*4.01,y,.11,.116,6.73,.015,'signal')
            m.box(x,y+3.32*s,.11,8.11,.117,.014,'signal')
    hoist_jib(m,-10.4,9.77,1)
    hoist_jib(m,16.41,-11.95,-1)
    m.group('Kitting and inspection')
    for x,y in [(-9.84,4.7),(-9.82,-5.),(16.59,6.45),(16.41,-5.57)]:
        m.box(x,y,.11,2.58,1.22,1.54,'sage',.094)
        for s in SIDES:
            m.box(x+s*.603,y-.61,.2,1.13,.093,1.28,'steel')
            for j in range(5):m.box(x+s*.603,y-.674,1.01+.094*j,.84,.045,.044,'iron')
            m.box(x+s*.14,y-.7,.67,.043,.093,.28,'inox')
        m.box(x,y,1.65,2.68,1.27,.11,'wood')
        for dx in (-.61,.61):
            place(m,'moving_parts' if dx<0 else 'vessel',x+dx,y,1.76,1.06,1.02,.8,1)
    m.group('Stock and receiving')
    for x,good,turn in [(-8,'moving_parts',1),(1.83,'wire',1),(13.12,'flexible_alloy',0)]:
        for h in (.33,1.89):
            m.box(x,-25,h,6.81,2.68,.196,'gantry')
            for dx in (-2.13,0,2.13):
                place(m,good,x+dx,-25.26,h+.196,1.91,1.95,1.27,turn)
        for q in SIDES:
            for s in SIDES:m.box(x+q*3.33,-25+s*1.24,.11,.12,.12,2.43,'gun')
        for dx in (-1.71,1.71):
            bench(m,x+dx,-20.34,empty=True)
            for u in (-.72,.72):
                place(m,good,x+dx+u,-20.49,1.308,1.24,1.16,.79,turn)
        m.box(x,-27.14,.11,3.57,.86,.014,'gun')
        for j in range(28):m.box(x-1.63+j*.121,-27.14,.124,.063,.82,.018,'galv')
    for x in [-11.77,18.14]:
        m.box(x,-15.12,.11,.112,14.12,.012,'gantry')
    for s in SIDES:
        m.beam((3+s*4.56,4.53,.139),(3+s*6.33,6.26,.139),.19,.029,'gantry')
        m.beam((3+s*4.56,-4.53,.139),(3+s*8.26,-8.19,.139),.19,.029,'gantry')
        m.box(3+10.72*s,2.46,.11,8.96,.134,.013,'gantry')
    for mat in m.parts.values():
        mat.finishes=['gantry' if k=='signal' else k for k in mat.finishes]
