"""TL4 Synthesis & Finishing, review B. Metres, intake on +X, south is the front."""
from oil_services import *
from oil_distillation import jacket, skirt, crown, walk, pump_set
from oil_finishing import cover
from oil_purification import saddle, platform
from polymer_finish import union, wheel
from refinery import fan
from metals_glazed import window
from works import stairs

palette.update(synRed='903F32',synGreen='31513C',synRoof='BFBFB4')
metals.update(('synRed','synGreen','synRoof'))
REACTORS=(-11.8,-3.7)
COLS=(6.75,15.)
TANKS=(-14.2,-3.)
EX=(-4.,2.)
FILTERS=(5.1,7.73,10.36,12.99)

def hall(m):
    # Two bands of recessed panes. Services pass through the unglazed spandrel.
    m.window_bays=[]
    for base,top in ((1.54,9.87),(11.13,16.94)):
        window(m,3,0,-15.97,1.71,base,top,10,4 if base<2 else 3)
        window(m,2,1,3.31,25.69,base,top,12,4 if base<2 else 3)
    m.group('Synthesis hall / corrugated cladding')
    for z,h,k in ((.11,1.43,'concrete'),(9.87,1.26,'steel'),(16.94,1.16,'ivory')):
        m.box(-8.25,3,z,20.5,.24,h,k)
        m.box(2,14.5,z,.24,23,h,k)
    for x,y,w,d,z,h in [(-17.235,3,2.53,.24,3.19,13.75),(-18.5,14.5,.24,23,.11,17.99),
                         (-8.25,26,20.5,.24,.11,17.99)]:
        m.box(x,y,z,w,d,h,'ivory')
        vertical=d>w
        for i in range(round(max(w,d)/.22)):
            a=.22*i+.1
            if vertical:m.box(x-.13,y-d/2+a,z,.12,.07,h,'galv')
            else:m.box(x-w/2+a,y+(-.13 if y==3 else .13),z,.07,.12,h,'galv')
    for i in range(93):m.box(-18.37+i*.22,2.87,16.95,.05,.065,1.12,'galv')
    m.box(-17.23,3,.11,2.53,.3,3.08,'concrete')
    m.box(-17.23,2.82,.12,1.56,.14,2.75,'graphite')
    m.box(-17.23,2.73,.13,1.38,.075,2.61,'viridian')
    m.box(-16.78,2.665,1.31,.25,.14,.05,'brass')
    m.box(-17.23,2.69,3.,1.95,.81,.097,'gun')
    m.group('Hall / oxide structural steel')
    for x in (-18.5,-16,1.84):
        m.box(x,2.83,.11,.29,.34,18.,'synRed')
    for z in (1.39,9.76,11.08,16.89):
        m.box(-7.06,2.82,z,18.05,.29,.14,'synRed')
        m.box(2.13,14.5,z,.25,23,.14,'synRed')
    for x in (-18.49,1.98):
        for i in range(5):
            y=3+i*5.75
            m.box(x,y,.11,.37,.28,18.,'synRed')
            m.box(x,y,.11,.56,.56,.61,'concrete')
    for i in range(4):
        x=-18.4+i*6.77
        m.box(x,14.5,17.34,.19,23.2,.28,'graphite')
        for j in range(12):
            y=3+23*j/12
            m.beam((x,y,17.58),(x,y+1.91,18.1+.11*min(j,11-j)*1.91),.115,.115,'steel')
    for x in (-11.8,-3.7):
        for v in (4.95,14.72,21.4):
            m.box(x,v,17.16,3.16,.43,.18,'graphite')
            m.box(x,v,17.1,2.94,.34,.06,'lamp')
            m.lamp(x,v,16.8,780)
    m.group('Seamed pitched roof and rainwater goods')
    slope=.108
    for s in SIDES:
        angle=-s*atan2(slope,1)
        length=12.02/cos(angle)
        m.rot(-8.25,14.5+s*6.01,18.76,21.34,length,.24,'synRoof',(angle,0,0))
        for j in range(99):
            m.rot(-18.76+j*.214,14.5+s*6.01,18.911,.047,length,.065,'galv',(angle,0,0))
        for x in (-18.57,2.04):
            m.m.solid([[(a,14.5,18.),(a,14.5+11.5*s,18.),(a,14.5,19.39)]
                       for a in (x-.07*s,x+.07*s)],'ivory')
            m.rot(x,14.5+s*6.01,18.7,.32,length,.31,'steel',(angle,0,0))
        y=14.5+12.11*s
        m.box(-8.25,y,17.91,21.34,.34,.09,'steel')
        for v in (y-.168,y+.168):m.box(-8.25,v,17.98,21.34,.039,.229,'galv')
        for x in (-18.36,1.87):
            run(m,[(x,y,17.951),(x,y,17.32),(x,y-.21*s,17.03),(x,y-.21*s,.12)],.106,'galv')
            for h in (3,8,14):m.box(x,y-.32*s,h,.24,.39,.081,'gun')
    m.box(-8.25,14.5,19.48,21.45,.47,.12,'steel')
    # The cooling deck sits on a level frame over the ridge.
    m.group('Condenser fan / supports')
    for x in (-14,-10.16,-6.32,-2.48):
        for y in (10.6,18.4):m.box(x,y,18.96,.19,.21,1.48,'graphite')
        m.box(x,14.5,20.2,.24,8.45,.23,'steel')
    for y in (10.62,14.5,18.38):
        m.box(-8.24,y,20.33,11.86,.23,.22,'gun')
    for x in (-12.08,-8.24,-4.4):
        for v in (12.58,16.42):fan(m,x,v,21.09)
    deck(m,-14.5,-1.16,9.45,10.58,20.41,'flr')
    deck(m,-2.43,-1.16,10.58,19.,20.41,'r')
    for i in range(3):
        x=-2.84-i*3.84
        run(m,[(x,18.,20.76),(x,19.32,20.76),(x,19.32,12.3),(x,21.3,12.3),(x,21.3,.17)],.181)
        collar(m,x,19.32,19.04,.354,'steel',.38,8)
    # A rear ladder reaches the fan deck without crossing the eave gutter.
    cage(m,-1.78,27.36,.11,20.41,side=1)
    deck(m,-2.43,-1.16,18.94,27.3,20.41,'lr')
    for v in (20.2,23.6,26.14):
        for x in (-2.28,-1.33):
            m.box(x,v,18.04,.135,.135,2.23,'graphite')
    for h in (1.2,5.2,9.2,13.2,16.8):
        for x in (-2.06,-1.5):m.beam((x,26.,h),(x,27.36,h),.08,.08,'gun')

def reactors(m):
    for i,x in enumerate(REACTORS):
        m.group('Synthesis / pressure vessel %d'%i)
        y=9.
        skirt(m,x,y,2.64,2.81)
        jacket(m,x,y,2.64,2.81,11.48,'brushed',[3.6],'steel')
        crown(m,x,y,2.64,11.48,1.04)
        collar(m,x,y,11.53,2.93,'synRed',.51,36)
        for j in range(28):
            a=tau*j/28
            m.cyl(x+2.78*cos(a),y+2.78*sin(a),11.15,.087,.768,'graphite',6)
        for z in (4.41,7.2):cover(m,x,y-2.62,z,.52)
        run(m,[(x,y,13.05),(x,y,15.4),(x,14.55,15.4),(x,14.55,4.3),(x,11.51,4.3)],.326)
        run(m,[(x,14.55,9.5),(x,18.,9.5),(x,18.,6.52),(x,20.,6.52)],.181)
        drum(m,x,20.,5.22,1.47,5.65)
        m.group('Reactor circulation and jacket returns')
        run(m,[(x,20.,3.89),(x,20.,.19)],.188,'steel')
        for h in (5.84,13.95):collar(m,x,14.55,h,.5,'gun')
    platform(m,-15.5,.2,6.12,8.66)
    stairs(m,-16.9,8.05,8.66,4,-1)
    deck(m,-17.92,-15.38,4.49,5.37,8.66,'f')
    for x in REACTORS:
        for u in (x-.98,x+.98):
            m.box(u,5.67,9.27,.86,.18,.058,'gun')
            dial(m,u,5.56,9.56,.223)
            m.rod((u,5.64,9.4),(u,6.82,9.4),.103,'steel')
        union(m,(x,3.,10.5),(0,1,0),.286,12)
        wheel(m,x,5.45,10.5,.22)


def rectifiers(m):
    for i,x in enumerate(COLS):
        y,r=17.,2.42
        top=30.5+3.72*i
        m.group('Rectification column %d'%i)
        skirt(m,x,y,r,3.1)
        levels=[5.6+j*5.49 for j in range(5)]
        jacket(m,x,y,r,3.1,top,'jacket',[z-1.14 for z in levels],'enamel')
        crown(m,x,y,r,top,1.36)
        for z in levels:
            walk(m,x,y,r,z,ladder=True,bridge_side=1-2*i)
            cover(m,x-.83,y-2.29,z+1.1,.351)
        cage(m,x,y-3.62,.11,levels[-1])
        # Overheads down to a horizontal condenser, with a separate reflux nozzle.
        run(m,[(x,y,top+1.87),(x,y,top+3.07),(x,22.,top+3.07),
               (x,22.,9.25),(x+2.97,22.,9.25),(x+2.97,9.85,9.25),
               (x+1.54,9.85,9.25),(x+1.54,9.85,5.11)],.242)
        for h in levels:
            m.beam((x,19.24,h-.5),(x,22.,h),.158,.148,'steel')
            m.beam((x,19.24,h-1.87),(x,21.98,h),.106,.122,'steel')
        for v in (10.66,19.08):saddle(m,x+2.97,v,9.008)
        drum(m,x,9.85,3.93,1.38,5.19,'brushed')
        for u in (x-1.54,x+1.54):
            m.cyl(u,9.85,5.1,.284,.44,'steel')
            collar(m,u,9.85,5.48,.37,'gun')
        run(m,[(x-1.54,9.85,5.4),(x-1.54,9.85,8.25),
               (x-1.54,15.34,8.25)],.192)
        run(m,[(x,9.85,2.68),(x,9.85,.16)],.179,'steel')
        platform(m,x-2.76,x+2.76,8.31,3.12)
        cover(m,x,8.52,4.12,.411)
        # Bottoms and feed pumps at the back.
        pump_set(m,x,25.6,'azure',i+6)
        m.group('Column bottoms %d'%i)
        run(m,[(x-.96,25.6,1.67),(x-.96,25.6,4.11),(x-.96,19.,4.11)],.156)
    m.group('Rectifier interstage galleries')
    for z in levels:
        deck(m,10.12,11.64,16.43,17.57,z,'fb')
        for v in (16.55,17.45):
            for x,s in [(10.15,1),(11.56,-1)]:
                m.beam((x,v,z-.96),(x+s*.53,v,z-.14),.105,.105,'steel')
    run(m,[(8.95,17.,6.96),(12.81,17.,6.96)],.204)
    run(m,[(11.68,9.85,3.94),(11.,9.85,3.94),(11.,4.91,3.94),
           (8.6,4.91,3.94),(8.6,3.81,3.94),(8.6,3.81,6.01),(8.6,-9.4,6.01),(8.6,-9.4,3.94),(4.36,-9.4,3.94),(4.36,-9.4,2.81),(3.61,-9.4,2.81)],.166)

def products(m):
    """Two domed storage tanks served by a common straight-flight access stair."""
    y=-21.6
    m.group('Liquid finishing / product tank yard')
    for x in TANKS:
        m.cyl(x,y,.11,4.31,.61,'concrete',96)
        jacket(m,x,y,3.98,.72,8.27,'synGreen',[],'steel')
        crown(m,x,y,3.98,8.27,.83)
        for j in range(20):
            a=j*tau/20
            m.tube([(x+3.98*cos(t)*cos(a),y+3.98*cos(t)*sin(a),8.28+.83*sin(t))
                    for t in (i*.09 for i in range(16))],.026,'galv',8)
            m.rot(x+4.02*cos(a),y+4.02*sin(a),.89,.224,.125,.34,'steel',(0,0,a))
        for i in range(64):
            if i in (14,15,16,17):continue
            a,b=i*tau/64,(i+1)*tau/64
            if i%2==0:m.cyl(x+3.95*cos(a),y+3.95*sin(a),8.24,.039,1.15,'yellow',8)
            for h in (8.36,8.88,9.38):
                m.rod((x+3.95*cos(a),y+3.95*sin(a),h),(x+3.95*cos(b),y+3.95*sin(b),h),.042,'yellow',8)
        cover(m,x+1.47,y-3.71,2.18,.54)
        run(m,[(x,y-3.78,1.55),(x,y-5.09,1.55),(x+1.62,y-5.09,1.55),(x+1.62,y-5.09,.13)],.175,'inox')
        tee(m,x+.81,y-5.09,1.55,.24)
    m.group('Tank access / three straight flights')
    h=8.31
    mid=sum(TANKS)*.5
    landing=stairs(m,mid,-19.55,h,3)
    deck(m,-14.85,-9.64,landing-.5,landing+.5,h,'l')
    rail(m,(-13.55,landing-.5,h),(-9.64,landing-.5,h))
    deck(m,-10.74,-2.35,landing+.5,landing+1.53,h,'br')
    rail(m,(-10.74,landing+.5,h),(-10.74,landing+1.53,h))
    rail(m,(-14.85,landing+.5,h),(-10.74,landing+.5,h))
    rail(m,(-7.54,landing+.5,h),(-3.65,landing+.5,h))
    for u in (-10.52,-6.5):
        saddle(m,u,landing+1.,h-.14)
    for x,v in [(-14.2,landing),(-3.,landing+1.03)]:
        deck(m,x-.65,x+.65,-17.82,v-.44,h,'lr')
        for dx in (-.5,.5):
            m.box(x+dx,v,.11,.161,.161,h-.25,'graphite')
            m.beam((x+dx,v,h-1.39),(x+dx,v-1.05,h-.14),.11,.119,'steel')

def exchangers(m):
    m.group('Two tier exchanger train')
    for x in EX:
        for v in (-11.19,-5.12):
            for u in (x-1.97,x+1.97):
                m.box(u,v,.11,.61,.55,.56,'concrete')
                m.box(u,v,.67,.244,.24,5.12,'graphite')
                m.beam((u,v,4.6),(x,v,5.61),.142,.157,'steel')
            for h in (.72,5.59):m.box(x,v,h,4.26,.45,.256,'steel')
        for z in (2.68,7.55):
            m.rod((x,-12.21,z),(x,-4.13,z),1.75,'brushed',72)
            for v in (-11.23,-9.57,-7.09,-5.12,-4.3):m.ring(x,v,z,1.76,.057,'gun','Y',64)
            cover(m,x,-12.18,z,1.84)
            for i in range(32):
                t=tau*i/32
                m.rod((x+1.51*cos(t),-12.39,z+1.51*sin(t)),(x+1.51*cos(t),-12.54,z+1.51*sin(t)),.063,'gun',6)
            for v in (-11.19,-5.12):m.box(x,v,z-1.71,2.77,.4,.6,'graphite')
        run(m,[(x,-4.18,2.68),(x,-3.08,2.68),(x,-3.08,7.55),(x,-4.18,7.55)],.226)
    deck(m,-1.97,-.02,-12.26,-4.,5.86,'')
    deck(m,-6.77,-1.97,-11.49,-4.,5.86,'l')
    deck(m,-.02,4.78,-11.49,-4.,5.86,'r')
    deck(m,-6.77,4.78,-4.,-3.57,5.86,'b')
    for x in (-6.47,4.49):
        for v in (-11.2,-5.1):m.box(x,v,.11,.174,.174,5.61,'graphite')
    # Paired fill pipes clear the service walk, then drop to the roof nozzles.
    for i,(x,u) in enumerate(zip(EX,TANKS)):
        v=-13.64-i*.86
        run(m,[(x,-10.63,9.16),(x,-10.63,11.34),(x,v,11.34),
               (u,v,11.34),(u,-21.6,11.34),(u,-21.6,9.66)],.203)
        union(m,(u,-21.6,10.09),(0,0,1),.203,10)
        for a in (x,u):saddle(m,a,v,11.137)
    saddle(m,-9.,-13.64,11.137)
    cage(m,-.99,-12.32,.11,5.86)
    for x in EX:
        for h in (2.68,7.55):
            for j in range(4):
                m.ring(x,-11.81+j*.18,h,1.75,.034,'steel','Y',48)

def polish(m):
    m.group('Filtration skid')
    plinth(m,10.36,-19.9,14.28,14.02)
    for x in FILTERS:
        y=-19.2
        m.cyl(x,y,.49,.82,.47,'graphite')
        jacket(m,x,y,.77,.96,5.24,'inox',[1.81],'steel')
        m.oval(x,y,5.24,.77,.77,.37,'brushed',40)
        collar(m,x,y,5.26,.884,'steel',.145,16)
        cover(m,x,y-.75,2.94,.231)
        wheel(m,x,y-.81,2.03,.178)
        run(m,[(x,y,5.45),(x,y,6.3),(x,-16.52,6.3)],.143)
        run(m,[(x,y-.66,1.47),(x,-21.76,1.47)],.159)
    for y,h in ((-16.52,6.3),(-21.76,1.47)):
        run(m,[(4.78,y,h),(14.9,y,h)],.224)
        for x in (6.4,11.79):saddle(m,x,y,h-.224)
        for x in (4.78,14.9):m.rod((x-.09,y,h),(x+.09,y,h),.291,'gun',32)
    for i,x in enumerate((6.26,10.36,14.46)):
        pump_set(m,x,-24.64,'azure',i)
        m.group('Product distribution')
        run(m,[(x-.96,-24.64,1.7),(x-.96,-24.64,2.54),
               (x-.96,-22.54,2.54),(x-.96,-22.54,1.47),(x-.96,-21.76,1.47)],.143)
    drum(m,10.55,-14.32,3.01,1.21,8.01,'brushed')
    run(m,[(10.55,-14.32,4.08),(10.55,-14.32,6.3),(10.55,-16.52,6.3)],.215)
    for x in (14.61,15.64,16.67):
        run(m,[(x,-21.76,.39),(x,-21.76,2.92),(x,-17.28,2.92),(x,-17.28,.34)],.122,'steel')
        wheel(m,x,-20.68,2.92,.18)
    for v in (-20.24,-18.14):
        for u in (14.04,17.12):m.box(u,v,.49,.145,.145,2.27,'graphite')
        m.box(15.58,v,2.665,3.27,.15,.132,'gun')
    deck(m,13.98,17.2,-21.33,-20.38,1.43,'lr')
    for u in (14.09,17.09):
        m.box(u,-21.22,.49,.14,.14,.82,'graphite')
    for j in range(5):m.box(16.56,-22.6+j*.255,.49,1.06,.258,.185*(j+1),'steel')
    for u in (4.24,8.19,12.31):
        m.box(u,-23.91,.49,.66,.63,1.55,'synGreen',.038)
        m.box(u,-24.24,1.5,.55,.085,.36,'graphite')
        dial(m,u,-24.31,1.68,.134)
        m.cyl(u,-23.91,1.99,.066,.26,'brass',12)


def transfer(m):
    station(m,False,exposed=True)
    m.group('Transfer manifold')
    # Front to back: exchanger, polish, rectifier, west and east reactors.
    # All risers turn in their own vertical plane, with no shared pipe segments.
    routes=[
        [(2.,-2.114,10.5),(2.,-6.33,10.5),(2.,-6.33,9.18)],
        [(6.38,-1.057,10.5),(6.38,-14.32,10.5),(6.38,-14.32,3.01)],
        [(5.36,0,10.5),(5.36,15.2,10.5)],
        [(-11.8,1.057,10.5),(-11.8,6.5,10.5)],
        [(-3.7,2.114,10.5),(-3.7,6.5,10.5)]]
    for i,route in enumerate(routes):
        v=(i-2)*1.057
        path=[(16.25,v,3.55),(13.8,v,3.55),(13.8,v,10.5)]+route
        run(m,path,.167,'inox')
        tee(m,15.12,v,3.55,.211)
        union(m,(13.8,v,6.63),(0,0,1),.167)
    for x in (14.68,10.74,4.25,-2.,-9.99):
        a,b=(-2.56,2.54) if x>0 else (.57,2.5)
        for v in (a,b):
            m.box(x,v,.11,.51,.51,.37,'concrete')
            m.box(x,v,.48,.227,.19,9.85,'graphite')
            m.beam((x,v,9.03),(x,(a+b)*.5,10.06),.148,.13,'steel')
        m.box(x,(a+b)/2,10.081,.25,b-a+.22,.252,'gun')
    for v in (-2.56,2.54):
        for start,end in ([(4.25,10.74)] if v<0 else [(-9.99,-2.),(-2.,4.25),(4.25,10.74)]):
            m.box((start+end)/2,v,9.08,end-start,.18,.14,'graphite')
            m.box((start+end)/2,v,10.19,end-start,.18,.14,'graphite')
            for i in range(6):
                x=start+(end-start)*i/6
                m.beam((x,v,9.15+1.02*(i%2)),(x+(end-start)/6,v,10.17-1.02*(i%2)),.104,.106,'steel')
    for v in (-5.72,-11.92):saddle(m,6.38,v,10.333)
    for v in (4.01,12.62):saddle(m,5.36,v,10.333)
    # Close the second exchanger circuit back to the west reactor.
    run(m,[(-4.,-6.33,9.18),(-4.,-6.33,10.5),(-12.92,-6.33,10.5),
           (-12.92,6.73,10.5)],.167)
    union(m,(-12.92,3.,10.5),(0,1,0),.286,12)
    for x,v in ((-12.92,-4.63),(-8.,-6.33),(-12.92,2.36)):saddle(m,x,v,10.333)
    for x,v in ((-11,28.64),(11,28.64),(-10,-28.3),(12,-28.3)):
        m.box(x,v,.11,7.26,.44,.031,'iron')
        for j in range(48):m.box(x-3.55+j*.15,v,.14,.046,.435,.029,'galv')

def synthesis_finishing(m):
    hall(m)
    reactors(m)
    rectifiers(m)
    products(m)
    exchangers(m)
    polish(m)
    transfer(m)
