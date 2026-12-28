"""Twin solvent trains and glazed resin hall, TL6. The +X face mates to the host."""
from oil_services import *
from polymer_recovery import recovery_palette, receivers, transfer, rotor, window, yard_stock
from oil_distillation import jacket, crown, skirt, switchback, walk
from oil_finishing import cover
from oil_purification import saddle
from polymer_finish import union
from oil_surface import grain_finish
from distillation_g2 import casing
from works import stairs

Y=-21.64
TRAINS=((-10.94,5.96,32.51,38.02),(6.42,5.06,27.11,32.58))
BAYS=(-7.82,1.46,10.74,20.02)
FEED=(-15.71,-11.74)
DECK=16.38


def finishes():
    spec={'navy':(7,.26,.34,(2.,2.,.32),.19),'china':(7,.34,.35,(1.7,1.7,.44),.17),
          'bright316':(6,.76,.257,(1.,1.,5.),.14),'brushed':(6,.67,.29,(1.15,1.15,4.),.14),
          'tank':(5,.34,.41,(.4,2.,2.),.124),'jacket':(5,.38,.376,(1.8,1.8,.41),.119),
          'motorBlue':(7,.27,.32,(1.,1.,.46),.16)}
    grain_finish({k:spec[k.split(':')[0]] for k in matcache if k.split(':')[0] in spec})
    for n in material('clear').node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.027
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.965,.989,1,1)


def towers(m):
    levels=[.11+5.4*j for j in range(1,7)]
    for i,(x,r,h,peak) in enumerate(TRAINS):
        m.group('Recovery column '+str(i))
        skirt(m,x,Y,r,1.65)
        jacket(m,x,Y,r,1.65,h,'navy',[h-3.38,h-1.73],'jacket')
        crown(m,x,Y,r,h,2.09)
        for j in range(64):
            a=tau*j/64
            for lo,hi in [(1.65,h-3.84),(h-2.92,h-2.19),(h-1.27,h)]:
                m.cyl(x+r*cos(a),Y+r*sin(a),lo,.029,hi-lo,'china',6)
            if not j%2:
                m.tube([(x+r*cos(a)*cos(t*.104),Y+r*sin(a)*cos(t*.104),h+2.09*sin(t*.104)) for t in range(15)],.032,'steel',6)
        for z in [.11]+levels[:5-i]:
            cover(m,x,Y-r,z+1.31,.489)
            for a in (-.66,2.47):
                def p(q,t):return (x+(r+q)*cos(a),Y+(r+q)*sin(a),z+t)
                run(m,[p(-.08,.66),p(.41,.66),p(.41,3.87),p(-.08,3.87)],.093,'bright316')
                for t in (1,3.51):collar(m,*p(.41,t),.16,'steel',.103,8)
    # Common open stair with a through landing at each of the five shared levels.
    x,r,*_=TRAINS[0]
    switchback(m,(x,Y),r,6,'Shared stairs',landings=levels,through_levels=5)
    left=x+r+3.2+1.29
    x,r,*_=TRAINS[1]
    for z in levels[:5]:
        walk(m,x,Y,r,z,bridge_side=-1)
        deck(m,left,x-r-1.05,Y-.6,Y+.6,z,'fb')
        for v in (Y-.56,Y+.56):
            m.beam((left,v,z-1.31),(left+.86,v,z-.13),.129,.134,'gun')
            m.beam((x-r,v,z-1.31),(x-r-1.58,v,z-.13),.129,.134,'gun')
    # Crown runs drop clear of the deck, each to a separate header.
    for i,(x,r,h,peak) in enumerate(TRAINS):
        m.group('Vapour line '+str(i))
        a=x
        v=-13.71
        path=[(x,Y,h+2.48),(x,Y,peak),(x,v,peak)]
        z=12.62 if i==0 else 11.06
        path.extend([(a,v,z),(FEED[i],v,z),(FEED[i],-10.21,z)])
        run(m,path,.681,'bright316')
        for t in (-18.99,-16.1):union(m,(x,t,peak),(0,1,0),.668,20)
        for z in (16.29,22.58,28.88):collar(m,a,v,z,.797,'steel',.188,20)
        m.group('Riser supports')
        for d in SIDES:
            u=a+1.04*d
            m.box(u,v,13.75,.55,.55,.32,'steel')
            m.box(u,v,13.75,.247,.24,peak-14.4,'gun')
            m.box(u,v+.91,.11,.237,.215,peak-.91,'graphite')
            for j in range(6):
                lo=13.86+j*(peak-14.7)/6
                hi=lo+(peak-14.7)/6
                m.beam((u,v,lo),(u,v+.91,hi),.124,.15,'steel')
                m.box(u,v+.45,hi-.11,.186,1.16,.161,'steel')
            m.beam((u,v+.91,12.96),(u,v,13.94),.151,.13,'steel')
            m.box(u,v+.91,.11,.45,.44,.44,'concrete')
        for z in (16.29,22.58,28.88,peak-.78):
            m.box(a,v+.8,z-.18,2.37,.184,.23,'steel')
            for d in SIDES:m.box(a+d*1.042,v+.38,z-.18,.204,.86,.21,'steel')


def gallery(m):
    m.group('Cooling frame')
    mid=-12.52
    for j in range(5):
        y=-12.46+j*9.28
        for x in (-18.48,-6.56):
            m.box(x,y,.11,.82,.81,.49,'concrete',.07)
            m.box(x,y,.6,.315,.33,14.11,'graphite')
            for d in SIDES:
                m.box(x,y+d*.178,.6,.45,.061,14.1,'gun')
                if 0<=j+d<=4:m.beam((x,y,12.25),(x,y+2.24*d,14.57),.178,.216,'steel')
        m.box(mid,y,14.39,12.31,.41,.451,'steel')
    for x in (-18.48,-6.56):
        m.box(x,6.1,14.42,.48,37.54,.47,'gun')
    for y in (-12.46,15.38):
        for d in SIDES:
            m.beam((-18.48,y,7.43+6.61*d),(-18.48,y+9.28,7.43-6.61*d),.185,.154,'steel')
    casing(m,mid,6.1,14.83,12.41,37.34,1.47,.225,'navy')
    for j in range(124):
        y=-12.33+j*.3
        for d in SIDES:m.box(mid+d*6.213,y,14.99,.051,.063,1.16,'china')
    for z in (14.84,16.21):m.box(mid,6.1,z,12.51,37.41,.12,'brushed',.086)
    for j in range(25):
        y=-11.9+1.5*j
        m.box(mid,y,16.33,12.41,1.495,.05,'galv')
        m.box(mid,y-.731,DECK,12.41,.032,.024,'brushed')
    for j in range(5):
        for d in SIDES:rotor(m,mid+3.01*d,-8.31+7.2*j,DECK)
    m.group('Gallery walks')
    for x in (-18.67,-6.37):rail(m,(x,-12.49,DECK),(x,24.73,DECK))
    rail(m,(-18.67,-12.49,DECK),(-6.37,-12.49,DECK))
    rail(m,(-18.67,24.73,DECK),(-8.46,24.73,DECK))
    rail(m,(-7.28,24.73,DECK),(-6.37,24.73,DECK))
    for h in (6.24,14.83):
        deck(m,-6.33,-5.06,-12.4,25.14,h,'fr')
        for j in range(13):
            y=-12.15+3.05*j
            m.beam((-6.56,y,h-1.37),(-5.13,y,h-.142),.143,.161,'gun')
        deck(m,-10.38,-5.06,25.14,26.54,h,'r')
        for u,w in [(-10.38,-10.05),(-9.03,-6.89),(-5.87,-5.06)]:
            rail(m,(u,26.54,h),(w,26.54,h))
        for x in (-10.25,-7.,-5.28):m.box(x,26.36,.11 if h<7 else 6.24,.157,.157,h-.24 if h<7 else h-6.38,'graphite')
    # Straight caged ladders on the clear north end, beyond the tube banks.
    cage(m,-9.54,26.66,.11,6.24,1)
    cage(m,-6.38,26.66,6.24,14.83,1)
    ladder(m,-7.89,25.02,14.83,17.3)
    deck(m,-8.46,-7.28,24.65,25.14,14.83,'lr')


def cooling(m):
    # Each tower feeds its own pair of condensing banks. The liquid outlet
    # is shared only after both cooling stages, before the three receivers.
    for i,(x,z,last) in enumerate(zip(FEED,(12.62,11.06),(1,3))):
        m.group('Distribution '+str(i))
        run(m,[(x,-11.24,z),(x,BAYS[last]+1.81,z)],.392,'bright316')
        for j in range(i*2,last+1):
            v=BAYS[j]+1.76
            run(m,[(x,v,z),(x,v,13.87),(-9.47,v,13.87)],.229,'brushed')
            collar(m,x,v,13.39,.322,'navy',.144,12)
        for v in (-10.7,-2.68,4.89,13.15,20.97):
            if v>BAYS[last]+1.8:break
            for d in SIDES:m.box(x+d*.468,v,z-.47,.081,.146,14.9-z,'steel')
            m.box(x,v,z-.51,1.06,.189,.13,'gun')
    for i,y in enumerate(BAYS):
        m.group('Fin pack '+str(i))
        casing(m,-9.27,y,10.67,1.85,8.43,3.59,.14,'graphite')
        for j in range(58):
            m.box(-8.286,y-4.04+j*.142,10.82,.146,.052,3.251,'steel')
        for z in (10.71,14.14):m.box(-8.26,y,z,.19,8.31,.091,'brushed')
        for v in (y-3.86,y+3.86):
            m.box(-9.27,v,14.21,1.54,.32,.61,'gun')
        run(m,[(-9.14,y,10.82),(-9.14,y,9.86)],.276,'bright316')
        for j,z in enumerate((8.66,3.15)):
            m.group('Condenser %d %d'%(i,j))
            x=-9.14
            drum(m,x,y,z,1.33,6.82,'bright316','Y',False)
            for d in SIDES:
                v=y+3.28*d
                m.rod((x,v-.106,z),(x,v+.106,z),1.433,'steel',56)
                for k in range(24):
                    a=tau*k/24
                    u,h=x+1.365*cos(a),z+1.365*sin(a)
                    m.rod((u,v-.162,h),(u,v+.162,h),.046,'gun',6)
                v=y+d*2.26
                m.box(x,v,z-1.57,3.26,.37,.26,'gun')
                m.box(x,v,z-1.34,1.99,.36,.51,'steel')
                for u in (x-1.54,x+1.54):
                    m.box(u,v,.11 if j else 1.84,.18,.19,1.49 if j else 5.27,'graphite')
                    if j:m.box(u,v,.11,.53,.52,.39,'concrete')
                m.beam((x+1.54,v,4.64),(x+2.96,v,6.15),.14,.133,'gun')
            for v in (y-1.91,y+1.91):
                m.ring(x,v,z,1.337,.047,'brushed','Y',48)
            m.rod((-7.91,y,z),(-7.56,y,z),.237,'navy',24)
            m.rod((-7.62,y,z),(-7.47,y,z),.196,'ivory',24)
            m.beam((-7.44,y,z),(-7.44,y+.086,z+.114),.024,.027,'gun')
            # Small cooling-water bypass on the aisle side of each exchanger.
            run(m,[(-8.17,y-1.42,z+.54),(-7.31,y-1.42,z+.54),(-7.31,y+1.42,z+.54),
                   (-8.17,y+1.42,z+.54)],.113,'brushed')
            for v in (y-.5,y+.5):union(m,(-7.31,v,z+.54),(0,1,0),.131,10)
            tee(m,-7.31,y,z+.54,.158)
        m.group('Drop '+str(i))
        run(m,[(-9.14,y+.93,7.47),(-9.14,y+.93,4.29)],.279,'brushed')
        m.group('Liquid return')
        run(m,[(-10.29,y,3.15),(-12.92,y,3.15)],.256,'brushed')
        saddle(m,-12.92,y+.13,2.779)
    run(m,[(-12.92,-8.02,3.1),(-12.92,20.18,3.1)],.352,'inox')


def water_circuits(m):
    # Keep the recirculating water on the shell side. The two crossovers run
    # above the common condensate pipe, on either side of the service posts.
    for i,y in enumerate(BAYS):
        m.group('Water cooler '+str(i))
        x=-16.04
        casing(m,x,y,6.57,2.48,7.78,3.81,.15,'graphite')
        for j in range(20):
            m.rot(x-1.26,y,6.73+j*.178,.241,7.44,.083,'china',(.0,.39,0))
        for v in (y-3.8,y,y+3.8):
            m.box(x-1.28,v,6.62,.116,.143,3.67,'brushed')
        for h in (6.35,10.37):
            m.box(x,y,h,2.87,8.23,.242,'steel')
            for v in (y-3.53,y+3.53):
                m.box(x,v,h,4.67,.27,.232,'gun')
                if h<7:
                    for u in (x-1.24,x+1.24):
                        m.box(u,v,.11,.23,.25,h-.11,'graphite')
                        m.box(u,v,.11,.51,.52,.34,'concrete')
                        m.beam((u,v,4.6),(u,v+.99*(1 if v<y else -1),h),.178,.143,'steel')
        # Water goes to the lower shell, then the upper shell and returns to the air bank.
        run(m,[(x,y,6.75),(x,y,2.15),(x,y-1,2.15),(x,y-1,4.91),
               (-11.46,y-1,4.91),(-11.46,y-1,3.15),(-10.27,y-1,3.15)],.211,'brushed')
        for z in (3.17,3.64):collar(m,x,y,z,.435,'brushed',.114,10)
        m.cyl(x,y,3.14,.376,.55,'motorBlue',32)
        m.rod((x,y,3.39),(x-1.23,y,3.39),.364,'navy',32)
        drive(m,x-1.11,y,3.39,'motorBlue',1.07,.48)
        for u in (x,x-1.18):m.box(u,y,.11,.43,.56,2.84,'gun')
        run(m,[(-10.26,y-.37,3.73),(-11.67,y-.37,3.73),(-11.67,y-.37,8.66),(-10.26,y-.37,8.66)],.189,'brushed')
        run(m,[(-10.25,y+1.14,8.66),(-14.98,y+1.14,8.66)],.241,'bright316')
        for u in (-12.22,-13.8):union(m,(u,y+1.14,8.66),(1,0,0),.246,12)
        tee(m,-13.1,y+1.14,8.66,.28)


def resin_hall(m):
    m.window_bays=[]
    # The west gallery faces the stock aisle. Entry is from the east.
    for j in range(3):
        h=j*5.17
        for axis,side,lo,hi,n in [(6.4,-1,12.52,27.44,8),(17.72,1,12.52,24.85 if j==0 else 27.44,7 if not j else 8),
                                 (12.16,0,6.77,17.35,6),(27.8,2,6.77,17.35,6)]:
            window(m,axis,side,lo,hi,h+.97,h+4.96,n,2)
        m.group('Hall / insulated spandrels')
        for x in (6.4,17.72):
            m.box(x,19.98,h+.11,.35,15.72,.86,'navy')
            m.box(x,19.98,h+4.96,.36,15.77,.32,'navy')
            for y in (12.34,16.25,19.98,23.72,27.62):
                m.box(x,y,h+.11,.436,.318,5.17,'navy')
            for z in (.29,.84):m.box(x,19.98,h+z,.394,15.7,.056,'china')
        for y in (12.16,27.8):
            m.box(12.06,y,h+.11,11.63,.33,.86,'navy')
            m.box(12.06,y,h+4.96,11.63,.34,.32,'navy')
            m.box(12.06,y,h+.11,.261,.41,5.17,'navy')
        z=h+.53
        # Leave the full stairwell open through both upper slabs.
        if j:
            m.box(13.46,19.98,z-.31,8.52,15.57,.31,'gun')
            m.box(7.8,13.22,z-.31,2.81,2.1,.31,'gun')
            m.box(7.8,24.85,z-.31,2.81,5.9,.31,'gun')
            rail(m,(9.2,14.26,z),(9.2,21.91,z))
        else:m.box(12.06,19.98,.11,11.32,15.64,.42,'concrete')
        m.group('Hall / resin kettles '+str(j))
        for y in (15.42,20.02,24.61):
            x=12.63
            vessel(m,x,y,z,1.361,2.96,'bright316','steel',.42)
            run(m,[(x,y,z+3.21),(x,y,z+4.13),(10.32,y,z+4.13)],.151,'brushed')
            run(m,[(x,y+1.23,z+1.29),(x,y+1.82,z+1.29),(14.95,y+1.82,z+1.29),
                   (14.95,y+1.82,z+.79),(14.95,y,z+.79)],.147,'brushed')
            casing(m,15.49,y,z,2.16,1.05,.266,.093,'steel')
            drive(m,15.8,y,z+.79,'motorBlue',1.164,.48)
            m.rod((14.68,y,z+.79),(15.08,y,z+.79),.528,'brushed',32)
            run(m,[(14.87,y,z+1.26),(14.87,y,z+3.78)],.114,'brushed')
            m.lamp(15.41,y-.94,z+3.83,356,'cool')
            m.box(15.42,y-.92,z+4.51,1.56,.24,.091,'lamp')
            if j:rail(m,(16.96,y-2.26,z),(16.96,y+2.26,z))
        for u,top in ((10.32,4.13),(14.87,3.78)):
            run(m,[(u,13.08,z+.037),(u,13.08,z+top),(u,24.74,z+top)],.188,'bright316')
            collar(m,u,13.08,z+.32,.26,'navy',.12,10)
    m.group('Hall / access')
    stairs(m,7.86,18.11,10.87,4,base=.53,through=True)
    for h in (5.7,10.87):
        deck(m,6.79,8.94,20.93,21.98,h,'lr')
    m.box(17.72,26.22,.53,.177,2.73,4.45,'navy')
    m.box(17.86,26.22,.53,.164,1.87,3.43,'graphite')
    m.box(17.96,26.22,.53,.058,1.65,3.28,'china')
    m.box(18.,26.22,2.42,.07,1.29,1.08,'lightglass')
    m.box(18.07,25.62,1.75,.14,.077,.325,'silver')
    for i in range(3):m.box(18.13+i*.28,26.22,.11,.28,1.86,.14*(3-i),'steel')
    m.group('Hall / risers')
    for x in (10.32,14.87):
        run(m,[(x,12.06,.641),(x,13.08,.641),(x,13.08,10.95)],.184,'inox')
        union(m,(x,11.96,.641),(0,1,0),.212,10)


def roof(m):
    m.group('Hall / standing seams and rainwater')
    a=-math.atan(.142)
    def z(u):return 16.12+(u-6.4)*.142
    for j in range(46):
        y=11.85+j*.362
        m.rot(12.06,y,z(12.06),12.46,.367,.15,m.vary('china'),(0,a,0))
        m.rot(12.06,y-.171,z(12.06)+.103,12.46,.046,.123,'navy',(0,a,0))
    for x in (6.4,17.72):
        m.box(x,19.98,15.62,.32,15.71,z(x)-15.62,'navy')
        m.rot(x,19.98,z(x),.13,16.57,.33,'steel',(0,a,0))
    for v in (12.16,27.8):
        for j in range(57):
            u=6.42+j*.201
            m.box(u,v,15.62,.203,.23,z(u)-15.62,'navy' if j%2 else 'china')
        m.rot(12.06,v+(-.46 if v<20 else .46),z(12.06),12.47,.14,.273,'steel',(0,a,0))
    for j in range(5):
        y=13.61+j*3.18
        m.rot(12.06,y,z(12.06)+.13,2.08,1.72,.126,'brushed',(0,a,0))
        casing(m,12.06,y,16.81,1.83,1.54,1.02,.126,'gun')
        for t in range(5):m.box(12.06,y,17.39+.15*t,1.958,1.65,.071,'galv')
        casing(m,12.06,y,18.02,2.09,1.76,.175,.097,'brushed')
    m.box(5.77,19.98,15.87,.34,16.7,.064,'gun')
    for u in (5.61,5.93):m.box(u,19.98,15.92,.043,16.7,.224,'brushed')
    for v in (12.55,27.44):
        run(m,[(5.76,v,15.936),(5.76,v,.62),(5.42,v,.62),(5.42,v,.12)],.104,'galv')
        for h in (.62,5.71,10.89,15.51):m.box(6.06,v,h,.6,.105,.084,'steel')


def service_lines(m):
    for s in SIDES:
        m.group('Service line '+str(2+s))
        run(m,[(16.33,s*1.057,3.55),(13.54,s*1.057,3.55),(13.54,s*8.3,3.55),
               (13.54,s*8.3,2.86),(12.42,s*8.3,2.86)],.167,'inox')
        m.group('Service line '+str(2+s*2))
        tail=([(14.87,10.84,3.55),(14.87,10.84,.641),(14.87,12.14,.641)] if s>0
              else [(16.08,-21.64,3.55),(11.24,-21.64,3.55)])
        run(m,[(16.33,s*2.114,3.55),(16.08,s*2.114,3.55),(16.08,s*10.84,3.55)]+tail,.167,'inox')
    m.group('Service line 2')
    run(m,[(16.33,0,3.55),(12.42,0,3.55),(12.42,0,2.86)],.167)
    m.group('Hall / return')
    run(m,[(10.32,12.14,.641),(10.32,10.38,.641),(10.32,10.38,2.86),
           (10.32,9.25,2.86),(12.42,9.25,2.86)],.166)
    m.group('Manifold supports')
    for y in (-15.,-20.5):trestle(m,16.08,y,3.384,1.12)
    for s in SIDES:
        trestle(m,14.8,6.05*s,3.383,3.05)
        trestle(m,12.42,8.72*s,2.593,.9)
        m.rod((12.42,9.18*s,2.86),(12.42,9.33*s,2.86),.382,'steel',24)


def build_bay(m):
    recovery_palette()
    palette.update(navy='293F57',china='40566C',bright316='D3DCDD',brushed='ABB9C0',motorBlue='245682',tank='E7E3D8')
    floor(m,False)
    towers(m)
    m.group('Intercolumn transfer')
    run(m,[(-5.96,-18.8,3.14),(2.61,-18.8,3.14)],.341,'brushed')
    for x in (-4.25,.39):
        union(m,(x,-18.8,3.14),(1,0,0),.347,12)
        trestle(m,x,-18.8,2.79,1.24)
    gallery(m)
    cooling(m)
    water_circuits(m)
    receivers(m,True)
    m.group('Pressure indicators')
    for y in (-7.,-.5,6.):
        m.rod((9.26,y,4.49),(9.8,y,4.49),.389,'navy',36)
        m.rod((9.8,y,4.49),(9.86,y,4.49),.325,'ivory',36)
        m.beam((9.87,y-.06,4.4),(9.87,y+.128,4.69),.04,.046,'gun')
    resin_hall(m)
    roof(m)
    transfer(m,service_lines)
    m.group('Drive guards')
    for y in (-4.5,-1.5,1.5,4.5):
        for x in (12.886,13.082):
            m.ring(x,y,1.32,.461,.023,'yellow','X',24)
            for d in SIDES:m.box(x,y+d*.44,.48,.045,.054,.83,'steel')
        for j in range(10):
            a=j*tau/18
            v=y+.46*cos(a)
            z=1.32+.46*sin(a)
            m.rod((12.88,v,z),(13.09,v,z),.018,'yellow',6)
    yard_stock(m)


def check(sc):
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache

    @lru_cache(None)
    def surface(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [f.vertices[:] for f in ob.data.polygons],epsilon=.00002)

    errors=[]
    def contact(a,b,wanted=True):
        if bool(surface(a).overlap(surface(b)))!=wanted:
            errors.append((a,b,wanted))

    for i in range(2):
        contact('Intercolumn transfer','Recovery column '+str(i))
        contact('Recovery column '+str(i),'Vapour line '+str(i))
        contact('Vapour line '+str(i),'Distribution '+str(i))
    contact('Vapour line 0','Vapour line 1',False)
    for i in range(4):
        path=['Distribution '+str(i//2),'Fin pack '+str(i),'Condenser %d 0'%i,
              'Drop '+str(i),'Condenser %d 1'%i,'Liquid return','Condensate header']
        for a,b in zip(path,path[1:]):contact(a,b)
        for j in range(2):contact('Water cooler '+str(i),'Condenser %d %d'%(i,j))
        contact('Water cooler '+str(i),'Liquid return',False)
        contact('Pump coupling '+str(i),'Drive guards',False)
    for i in range(1,4):
        contact('Condensate header','Recovered solvent / receiver '+str(i))
    pumps='Delivery pumps / pressure manifold'
    for i,dest in enumerate(['Recovery column 1',pumps,pumps,pumps,'Hall / risers']):
        line='Service line '+str(i)
        contact('Service flange '+str(i),line)
        contact(line,dest)
        for j in range(i):contact(line,'Service line '+str(j),False)
    contact('Hall / return','Hall / risers')
    contact('Hall / return',pumps)
    for j in range(3):
        contact('Hall / resin kettles '+str(j),'Hall / risers')
        contact('Hall / resin kettles '+str(j),'Window glass',False)
    assert not errors,errors
