"""A3. Three independently fed compounding skids and six-sided finishing hall."""
from extrusion_cooling import *
from oil_surface import grain_finish
from distillation_g2 import casing
from works import stairs
from extrusion_line import stair
from polymer_recovery import rotor

LANES=(.05,6.55,13.05)
Z=4.03
BINS=(-21.35,-16.4,-11.45,-6.5)
THROAT=-16.4
DRY=(6.1,13.3,20.5)
PORT=(3.29,5.32,7.35)
TOWER=-10.7
FRONT=-2.05
# Counter-clockwise plan, X facing the core.
HULL=((FRONT,2.1),(FRONT,24.9),(-10.6,29.1),(-18.62,24.9),(-18.62,2.1),(-10.6,.05))


def compounder(m,i,x):
    def group(tag,pivot=None):m.group('Line %d / '%(i+1)+tag,pivot)
    def shell(a,b,r,k,n=64):
        m.rod((x,a,Z),(x,b,Z),r,k,n)
    def ring(y,r,k='steel',n=24):
        shell(y-.09,y+.09,r,k)
        for j in range(n):
            a=j*tau/n
            u=x+(r-.104)*cos(a)
            z=Z+(r-.104)*sin(a)
            m.rod((u,y-.14,z),(u,y+.14,z),.057,'gun',6)
    group('grouted bed')
    m.box(x,-13.07,.11,5.12,30.06,.42,'concrete',.13)
    for s in SIDES:
        u=x+s*1.85
        for h in (.53,1.03):m.box(u,-13.03,h,.59,29.75,.129,'gun')
        m.box(u,-13.03,.636,.178,29.7,.416,'graphite')
        for j in range(11):
            y=-27.05+j*2.8
            m.box(u,y,.529,1.,.52,.14,'brushed',.06)
            for t in SIDES:m.cyl(u+t*.391,y,.66,.07,.12,'gun',6)
            m.box(u,y,.62,.529,.096,.48,'steel')
    for y in (-26.1,-23.15,-20.13,-16.51,-13.69,-10.71,-7.88,-4.93,-2.15,.42):
        m.box(x,y,1.15,4.28,.73,.28,'gun')
        m.box(x,y,1.42,2.64,.63,.86 if y>-18 else .61,'steel',.062)
    group('blue induction motor')
    casing(m,x,-24.44,1.17,4.24,5.64,.74,.142,'motorblue')
    shell(-27.32,-21.61,2.272,'motorblue',80)
    for j in range(60):
        a=j*tau/60
        m.rot(x+2.32*cos(a),-24.52,Z+2.32*sin(a),.226,4.42,.075,'motorblue',(0,-a,0))
    for y in (-27.04,-21.97):ring(y,2.402,'motorblue')
    shell(-27.62,-27.23,1.97,'navy')
    for j in range(1,11):m.ring(x,-27.644,Z,j*.193,.034,'brushed','Y',48)
    for j in range(12):
        a=j*tau/12
        m.rod((x,-27.68,Z),(x+1.92*cos(a),-27.68,Z+1.92*sin(a)),.036,'steel')
    for a in (0,pi/2):
        m.rot(x+2.39*cos(a),-24.27,Z+2.39*sin(a),.59,1.94,1.39,'motorblue',(0,-a,0))
        m.rot(x+2.71*cos(a),-24.27,Z+2.71*sin(a),.084,1.79,1.26,'cobalt',(0,-a,0))
    for y in (-26.31,-22.58):
        m.ring(x,y,Z+2.47,.178,.052,'brushed','Y',16)
    shell(-21.64,-20.73,.77,'gun')
    group('shaft coupling',(x,-21.18,Z))
    for j in range(10):
        a=j*tau/10
        u=x+.806*cos(a)
        h=Z+.806*sin(a)
        m.rod((u,-21.68,h),(u,-20.72,h),.136,'brass' if j%3==0 else 'stainless',8)
    group('gearbox and inlet')
    casing(m,x,-19.44,1.28,4.37,2.65,4.95,.36,'panelWhite',.16)
    for s in SIDES:
        m.box(x+s*2.18,-19.44,2.42,.126,2.03,2.71,'brushed',.035)
        for j in range(14):m.box(x+s*2.26,-19.44,2.55+j*.173,.069,1.78,.088,'graphite')
    for d in SIDES:m.ring(x,-19.44+d*.871,6.39,.16,.052,'steel','Y',18)
    shell(-18.22,-14.55,1.46,'brushed')
    ring(-17.86,1.68)
    m.cyl(x,THROAT,5.22,.56,.88,'gun',36)
    m.cyl(x,THROAT,5.97,.57,1.87,'stainless',56,1.57)
    collar(m,x,THROAT,7.84,1.62,'brushed',.12,20)
    m.cyl(x,THROAT,7.96,1.56,.25,'stainless',56,.49)
    collar(m,x,THROAT,8.21,.516,'steel',.21,10)
    group('heated twin screw barrel')
    shell(-14.94,-.98,1.85,'iron')
    for j in range(6):
        y=-14.91+2.3*j
        shell(y,y+2.298,1.968,'resin',80)
        ring(y+.08,2.059,'stainless')
        casing(m,x+1.998,y+1.19,Z-.386,.369,.876,.772,.104,'brushed')
        for d in SIDES:
            v=y+1.19+d*.244
            m.rod((x+2.17,v,Z+.19),(x+2.219,v,Z+.19),.052,'graphite',6)
            m.roundpipe([(x+2.09,v,Z-.24),(x+2.09,v,1.71),(x+1.89,v,1.71),(x+1.89,v,1.13)],.047,'brass')
        m.box(x+2.085,y+1.19,1.67,.15,.693,.21,'yellow')
        m.cyl(x,y+1.19,Z+1.918,.123,.24,'steel')
    ring(-1.16,2.06,'stainless')
    m.rod((x+2.07,-14.83,1.747),(x+2.07,-.98,1.747),.078,'brass')
    group('underwater cutting head')
    shell(-1.17,1.47,1.883,'stainless')
    for v in (-.864,1.28):ring(v,2.016,'steel')
    for s in SIDES:
        m.box(x+1.87*s,.21,3.27,.267,1.64,1.57,'steel',.09)
        for k in range(11):m.box(x+2.01*s,-.453+.131*k,3.39,.055,.061,1.31,'graphite')
    shell(1.4,1.92,1.18,'brushed')
    ring(1.74,1.253,'brushed',16)
    m.box(x,.159,1.41,3.27,1.65,1.36,'gun',.15)
    group('slurry to dryer')
    v=PORT[i]
    # Separate turns into three dedicated wall penetrations, no common slurry header.
    m.roundpipe([(x,1.79,Z),(x,v,Z),(-4.72,v,Z)],.79,'stainless',1.65)
    for j in range(i+1):
        u=x-1.64-j*5.93
        if u<-.9:continue
        union(m,(u,v,Z),(1,0,0),.63,16)
        pillar(m,u,v,2.977,.255)
        m.box(u,v,2.831,.395,1.58,.243,'steel')
    m.rod((-2.32,v,Z),(-1.86,v,Z),.956,'gun',48)
    group('cutter cooling')
    m.roundpipe([(x,.67,2.42),(x,.67,.89),(x,2.87,.89),(x,6.89,.89)],.19,'stainless')
    for y in (3.8,6.43):m.box(x,y,.11,.42,.32,.61,'steel')
    union(m,(x,5.27,.89),(0,1,0),.196,10)


def silo_bank(m):
    x=TOWER
    levels=levels_for_support()
    stair(m,levels)
    m.m.vertices[:]=[(u,v-1.48,z) for u,v,z in m.m.vertices]
    m.group('Feed tower / legs and walkways')
    for y in (-24.1,-18.875,-13.925,-8.975,-3.75):
        for u in (-13.35,-8.05):
            pillar(m,u,y,34.05,.286)
            for h in levels[1::2]:
                m.box(u,y,h-.391,.668,.56,.18,'steel')
                m.beam((u,y,h-1.88),(u+(-1.45 if u<x else 1.45),y,h-.15),.167,.165,'gun')
        for h in levels[1::2]:m.box(x,y,h-.34,8.94,.32,.209,'gun')
    # Rear cross bracing leaves the hopper face clear.
    for y0,y1 in ((-24.1,-18.875),(-8.975,-3.75)):
        for a,b in ((.62,6.15),(6.15,11.85)):
            for j,k in ((y0,y1),(y1,y0)):
                m.beam((-13.36,j,a),(-13.36,k,b),.183,.16,'gun')
    for y in (-24.1,-3.75):
        for u in (-13.35,-8.05):
            m.beam((u,y,8.7),(TOWER,y,11.86),.21,.156,'steel')
    for i,h in enumerate(levels):
        if i in (0,2,4):
            deck(m,-15.04,-6.36,-24.64,-23.93,h,'lrb')
            continue
        for a,b in ((-15.04,-13.02),(-8.38,-6.36)):
            deck(m,a,b,-24.28,-3.68,h,'l' if a<x else 'r')
            m.box((a+b)/2,-13.96,h-.37,.224,20.6,.269,'gun')
            rail(m,(a,-3.71,h),(b,-3.71,h))
        deck(m,-15.04,-6.36,-24.64,-24.28,h,'lr')
        rail(m,(-13.64,-24.59,h),(-6.36,-24.59,h))
        if i==1:
            # Clear each cone, supporting the shell on the four adjacent beams.
            for y in (-24.08,-18.875,-13.925,-8.975,-3.895):
                deck(m,-13.02,-8.38,y-.19,y+.19,h,'')
        elif i==5:deck(m,-13.02,-8.38,-24.28,-3.68,h,'b')
        else:
            for y in (-18.875,-13.925,-8.975):deck(m,-13.02,-8.38,y-.23,y+.23,h,'')
    for i,y in enumerate(BINS):
        m.group('Feed silo '+str(i))
        m.cyl(x,y,9.23,.442,3.94,'stainless',72,2.216)
        m.cyl(x,y,13.15,2.216,20.98,'jacket',80)
        for a in range(36):
            t=tau*a/36
            m.cyl(x+2.215*cos(t),y+2.215*sin(t),13.26,.012,16.47,'brushed',6)
        for h in (13.26,16.2,19.14,22.08,25.02,27.96,30.9,33.85):
            m.cyl(x,y,h,2.226,.043,'brushed',80)
        m.cyl(x,y,29.76,2.242,1.61,'deepTeal',80)
        for h in (29.73,31.35):m.cyl(x,y,h,2.253,.056,'stainless',80)
        for h in (13.16,33.98):collar(m,x,y,h,2.295,'brushed',.152,24)
        m.cyl(x,y,34.13,2.17,.387,'stainless',72,1.09)
        m.cyl(x,y,34.51,1.094,.184,'steel',48)
        m.cyl(x,y,34.69,.49,.51,'stainless',36)
        collar(m,x,y,35.12,.617,'gun',.15,12)
        m.cyl(x,y,8.36,.419,.99,'steel',36)
        collar(m,x,y,9.16,.583,'brushed',.09)
        casing(m,x,y,8.71,1.35,1.14,.72,.14,'gun')
        drive(m,x+1.023,y,9.06,'motorblue',.96,.39)
        for t in SIDES:
            m.box(x+t*2.033,y,11.92,.52,1.03,1.49,'graphite')
            m.box(x+t*2.33,y,11.87,.74,4.96,.23,'gun')
            u=x+t*2.395
            m.rod((u,y,13.2),(u,y,32.93),.053,'steel')
            for h in (13.28,19.2,25.11,32.92):m.box(u-.14*t,y,h,.55,.156,.132,'gun')
        if i<3:
            u=LANES[i]
            m.group('Feeder '+str(i))
            path=[(x,y,8.56),(x,y,7.42),(-5.12,y,7.42),(-5.12,y,9.78)]
            if i==1:
                path.extend([(-5.12,y+1.39,9.78),(u,y+1.39,9.78)])
            else:path.append((u,y,9.78))
            path.append((u,THROAT,9.78))
            trunk(m,path+[(u,THROAT,8.31)],.327)
            m.box(-6.26,y,7.,.28,.84,.135,'steel')
            pillar(m,-6.26,y,7.,.174)
            for j in range(i+1):
                support=y+1.39 if i==1 else y
                for d in SIDES:pillar(m,LANES[j]+2.82*d,support,9.32,.14)
                m.box(LANES[j],support,9.27,5.87,.187,.186,'steel')
        else:
            m.group('Additive distribution')
            trunk(m,[(x,y,8.56),(x,y,7.4),(-4.49,y,7.4),(-4.49,y,11.44),
                     (-4.49,THROAT,11.44),(13.05,THROAT,11.44)],.188)
            for u in LANES:
                trunk(m,[(u,THROAT,11.44),(u,THROAT,9.78)],.168)
                collar(m,u,THROAT,10.55,.295,'brushed',.123,10)
                for d in SIDES:
                    v=u+d*2.81
                    if u>10:pillar(m,v,THROAT,11.18,.151)
                    else:
                        m.box(v,THROAT+.695,9.27,.159,1.61,.159,'gun')
                        m.box(v,THROAT,9.3,.142,.166,2.01,'steel')
                m.box(u,THROAT,11.14,5.85,.164,.117,'gun')
    m.group('Feed tower / additive supports')
    for y in (BINS[3],-13.22):
        pillar(m,-4.04,y,11.12,.172)
        m.box(-4.39,y,11.079,.99,.194,.186,'gun')
    m.group('Feed tower / pipe bridge')
    # Air return and dust collection cross to the hall overhead.
    for x in (-12.02,-9.38):
        for h in (18.34,20.94):m.box(x,-2.41,h,.224,8.2,.211,'gun')
        for j in range(4):
            v=-6.51+j*2.05
            m.box(x,v,18.34,.165,.173,2.63,'steel')
            m.beam((x,v,18.46),(x,v+2.05,20.91),.165,.149,'graphite')
    for j in range(5):
        v=-6.51+j*2.05
        m.box(TOWER,v,18.34,2.72,.17,.189,'steel')
        m.box(TOWER,v,20.94,2.72,.17,.189,'steel')
        m.box(TOWER-.55,v,18.53,.23,.15,.17,'gun')
        m.box(TOWER+.55,v,18.53,.23,.15,1.09,'gun')
    for i in range(2):
        x=TOWER-.55+1.1*i
        h=19.02+i*.93
        trunk(m,[(x,-6.5,h),(x,2.51,h),(-12.9,2.51,h),(-12.9,5.22,h)],.34)


def supply(m):
    station(m,False,exposed=True)
    for i in range(5):
        v=(i-2)*1.057
        m.group('Service flange %d'%i)
        m.rod((16.08,v,3.55),(16.41,v,3.55),.204,'steel',24)
    # Pair the four receivers. The inside and outside feeds peel out at
    # different heights on the inboard face of the stair.
    for i in range(2):
        m.group('Conveying '+str(i))
        v=(i-2)*1.057
        u=16.035-i*.536
        outer=17.94-i*.96
        turn=-3.94-i*.91
        y=-29.13+i*.83
        x=-5.82+.73*i
        h=37.91-i*1.15
        b=BINS[i*2+1]
        lane=TOWER+1.47*i
        trunk(m,[(16.27,v,3.55),(u,v,3.55),(u,turn,3.55),(outer,turn,3.55),(outer,turn,1.03),(outer,y,1.03),(x,y,1.03),(x,y,h),(lane,y,h),
                 (lane,b,h)]+([(TOWER,b,h)] if i else [])+[(TOWER,b,35.02)],.181)
        a=BINS[i*2]
        trunk(m,[(lane,a,h)]+([(TOWER,a,h)] if i else [])+[(TOWER,a,35.02)],.181)
        for z in levels_for_support():
            collar(m,x,y,z,.256,'steel',.123,8)
            m.box(x,(y-24.05)/2,z-.103,.135,-24.05-y,.141,'gun')
            m.beam((x,y,z-.1),(x,-24.05,z-2.43),.13,.126,'steel')
    m.group('Conveying supports')
    for u in (-5.82,-5.09):pillar(m,u,-24.05,35.13,.184)
    for v in (-25.82,-20.38,-14.76,-9.11,-4.2):
        m.box(17.45,v,.11,.22,.19,.64,'gun')
        m.box(17.45,v,.713,1.62,.175,.132,'steel')
    for x in (-3.34,1.74,6.82,11.9):
        m.box(x,-28.76,.11,.22,.19,.64,'gun')
        m.box(x,-28.76,.721,.223,1.48,.119,'steel')
    for y in (-22.94,-17.97,-13.03,-8.1):
        h=37.91 if y<-16 else 36.76
        for d in SIDES:m.box(TOWER+(1.47 if y>-16 else 0)+d*.66,y,33.99,.12,.126,h-34.19,'gun')
        m.box(TOWER+(1.47 if y>-16 else 0),y,h-.308,1.58,.143,.126,'steel')


def levels_for_support():
    return (6.15,12.15,17.61,23.07,28.53,33.99)


def facade(m):
    m.window_bays=[]
    m.cells=[]
    def slab(h,t,k):
        m.m.solid([[(x,y,z) for x,y in HULL] for z in (h-t,h)],k)
    m.group('Hall / foundation')
    slab(.5,.39,'concrete')
    slab(24.58,.58,'graphite')
    slab(24.64,.06,'steel')
    for i,(a,b) in enumerate(zip(HULL,HULL[1:]+HULL[:1])):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        length=hypot(dx,dy)
        nx,ny=dy/length,-dx/length
        angle=math.atan2(ny,nx)
        def p(t,z,q=0):return (x+nx*q-ny*t,y+ny*q+nx*t,z)
        def panel(t,w,z,h,d,k,q=0):
            m.rot(*p(t,z+h*.5,q),d,w,h,k,(0,0,angle))
        m.group('Hall / columns and roof edging')
        panel(0,.58,.36,24.22,.58,'graphite')
        panel(length*.5,length,24.58,.262,.32,'deepTeal')
        rail(m,p(.09,24.79),p(length-.09,24.79))
        for level in range(3):
            h=.5+7.86*level
            m.group('Hall / columns and roof edging')
            for z,d,k in [(0,.58,'gun'),(7.16,.62,'deepTeal'),(7.76,.086,'brushed')]:
                panel(length/2,length,h+z,d,.437,k)
            # Pipe penetrations and the door occupy solid panels rather than glazing.
            left,right=.182,length-.182
            if i==0 and level==0:
                left=6.49
                panel(3.245,6.49,h+.58,6.58,.25,'steel')
                for t in (1.19,3.22,5.25):
                    m.rod(p(t,Z,.11),p(t,Z,.24),1.008,'brushed',48)
                for t in (14.81,20.52):panel(t,1.,h+.58,6.58,.27,'steel')
            if i==1 and not level:
                panel(3.91,3.58,h+.58,6.58,.259,'steel')
            if i in (4,5) and level==2:
                if i==4:left,right=.182,length-2.48
                else:left=2.48
                panel(length-1.24 if i==4 else 1.24,2.48,h+.58,6.58,.24,'steel')
            if i==3 and not level:
                left=3.4
                panel(1.7,3.4,h+.58,6.58,.28,'steel')
                panel(1.7,2.41,.49,3.95,.31,'graphite',.05)
                for u in (1.13,2.27):
                    panel(u,1.07,.5,3.78,.09,'deepTeal',.229)
                    panel(u,.74,2.21,1.47,.11,'lightglass',.239)
                    panel(u,.66,1.73,.083,.166,'silver',.27)
                for j in range(3):panel(1.7,2.55,.11,.13*(3-j),.304,'steel',.39+j*.304)
            spans=[(left,right)]
            if i==1 and not level:spans=[(left,2.12),(5.7,right)]
            if i==0 and not level:spans=[(left,14.31),(15.31,20.02),(21.02,right)]
            for lo,hi in spans:
                w=hi-lo
                n=max(1,round(w/1.67))
                center=(lo+hi)*.5
                m.group('Window glass')
                panel(center,w,h+.58,6.58,.015,'clear',-.091)
                if i in (0,3):m.window_bays.append((x,1 if i==0 else -1,p(center,0)[1],h+.58,w,6.58,n,2))
                for j in range(n):
                    for z in (h+2.22,h+5.5):
                        m.cells.append((p(lo+(j+.5)*w/n,z), (nx,ny,0)))
                m.group('Hall / recessed curtain wall')
                for j in range(n+1):
                    panel(lo+j*w/n,.132,h+.58,6.58,.248,'graphite')
                for z in (.58,3.87,7.16):panel(center,w,h+z-.063,.126,.286,'graphite')
                panel(center,w,h+.5,.074,.381,'galv')
        # Internal perimeter walk behind the glass.
        for z in (8.36,16.22):
            m.group('Hall / gallery')
            panel(length*.5,length,z-.28,.28,1.5,'steel',-1.04)
            rail(m,p(.47,z,-.53),p(length-.47,z,-.53))
    m.group('Hall / stairs')
    stairs(m,-11.43,24.71,16.22,8,-1,base=.5,through=True)
    for z in (8.36,16.22):
        deck(m,-12.55,-10.32,19.91,22.28,z,'lr')
        deck(m,-17.45,-10.32,19.34,20.1,z,'')
        deck(m,-17.45,-14.62,2.32,22.12,z,'r')
    m.group('Hall / roof membrane and drains')
    for j in range(16):
        x=-18.04+j*1.014
        length=28.39-.725*abs(x+10.6)
        m.box(x,14.55,24.64,.055,length,.034,'galv')
    for y in (2.61,24.36):
        trunk(m,[(-18.57,y,24.67),(-18.57,y,23.67),(-19.24,y,23.67),
                 (-19.24,y,.63),(-19.12,y,.63),(-19.12,y,.11)],.104,'steel')
        for h in (1.,8.41,16.31,23.14):m.box(-18.91,y,h,.68,.156,.13,'brushed')
    for j in range(2):
        y=7.92+j*5.58
        casing(m,-10.82,y,24.65,10.86,5.48,1.72,.22,'jacket')
        for x in (-13.51,-8.13):
            rotor(m,x,y,26.37)
            m.group("Hall / fixed air handlers")
            for d in SIDES:
                for k in range(8):
                    m.box(x,y+d*2.738,24.91+.157*k,4.82,.08,.085,'gun')
    y=20.35
    casing(m,-10.94,y,24.65,8.9,4.11,3.44,.226,'brushed')
    for side in SIDES:
        for j in range(32):m.box(-15.11+j*.27,y+2.062*side,25.02,.136,.09,2.76,'steel')
    for j in range(14):m.box(-14.96+j*.59,y,28.091,.067,3.81,.066,'steel')
    for j in range(17):m.box(-6.46,y,24.96+.17*j,.126,3.64,.087,'graphite')
    for j in range(2):
        x=-9.56-j*2.12
        trunk(m,[(x,18.56,26.15),(x,16.35+j*.841,26.15),(-5.32+j*.81,16.35+j*.841,26.15),
                 (-5.32+j*.81,10.9-j*3,26.15),(-5.32+j*.81,10.9-j*3,24.51)],.31)


def finishing(m):
    for i,y in enumerate(DRY):
        x=-7.46
        m.group('Dryer '+str(i))
        # Offset risers in the independent service zone along the left end.
        a=-5.02-i*1.86
        v=PORT[i]
        z=22.64-i*.64
        trunk(m,[(-4.27,v,Z),(a,v,Z),(a,v,6.39),(a,2.55+i*.74,6.39),
                 (a,2.55+i*.74,z),(-13.85,2.55+i*.74,z),(-13.85,y,z),(x,y,z)],.294)
        m.cyl(x,y,16.46,.48,3.64,'stainless',64,1.57)
        m.cyl(x,y,20.07,1.572,2.85,'stainless',64)
        m.cyl(x,y,22.91,1.57,.42,'brushed',64,.674)
        for h in (20.11,22.88):collar(m,x,y,h,1.624,'brushed',.136,18)
        m.cyl(x,y,14.28,.47,2.42,'steel',40)
        m.cyl(x,y,12.73,.86,1.95,'motorblue',48)
        vessel(m,x,y,8.36,2.16,4.59,'stainless','steel',.64)
        trunk(m,[(x,y,9.2),(x,y,7.34),(-9.09,y,7.34),(-9.09,13.57,7.34),(-6.1,13.57,7.34)],.229)
        trunk(m,[(x,y,10.3),(-10.01,y,10.3),(-10.01,y,5.96)],.188)
        for z in (8.36,16.22):
            deck(m,-10.03,-4.12,y-2.55,y+2.55,z,'fb')
            for d in SIDES:
                m.box(-10.63,y+d*2.22,z-.51,9.73,.237,.39,'gun')
        for a in (-9.83,-4.72):
            for b in (y-2.29,y+2.29):pillar(m,a,b,20.16,.188,.5)
        for h in (6.52,14.89,22.25):
            m.box(-4.19,y,h,.47,3.13,.129,'lamp')
            m.lamp(-4.19,y,h-.31,441,'cool')
    m.group('Hall / elevated access')
    # Link each dryer platform to the longitudinal walk.
    for h in (8.36,16.22):
        for y in DRY:
            deck(m,-4.12,-3.76,y-1.62,y+1.62,h,'fb')
        for a,b in ((3.06,3.55),(8.65,10.75),(15.85,17.95),(23.05,23.91)):
            rail(m,(-3.86,a,h),(-3.86,b,h))
    m.group('Dryers / air header')
    for y in DRY:
        trunk(m,[(-7.46,y,23.11),(-7.46,y,23.66),(-12.9,y,23.66),(-12.9,y,19.02)],.212)
    for z in (19.02,19.95):run(m,[(-12.9,4.71,z),(-12.9,20.5,z)],.354,'brushed')
    m.group('Bagging / classifier and weigh chute')
    m.cyl(-6.1,13.57,4.27,.38,1.62,'stainless',48,1.61)
    m.cyl(-6.1,13.57,5.89,1.61,1.83,'brushed',56)
    for z in (5.98,7.65):collar(m,-6.1,13.57,z,1.72,'gun',.156,18)
    casing(m,-6.1,13.57,3.96,1.25,1.04,.699,.106,'motorblue')
    for d in SIDES:
        for t in SIDES:pillar(m,-6.1+1.47*d,13.57+1.44*t,6.41,.162,.5)
    m.box(-6.1,16.2,1.32,2.36,10.18,.434,'gun')
    for j in range(42):
        v=11.43+j*.234
        m.rod((-7.17,v,1.79),(-5.03,v,1.79),.115,'galv',16)
        if not j%10:
            for u in (-7,-5.2):m.box(u,v,.5,.26,.32,.85,'gun')
    for j in range(4):
        v=13.57+j*2.24
        m.box(-6.1,v,1.905,1.56,1.61,1.61,'linen',.22,.93)
        m.cyl(-6.1,v,3.51,.621,.258,'linen',24,.211)
        m.cyl(-6.1,v,3.76,.194,.148,'linen',24)
        for t in SIDES:
            for s in SIDES:
                u=-6.1+t*.57
                m.roundpipe([(u-.11,v+s*.6,3.42),(u-.11,v+s*.6,3.89),(u+.11,v+s*.6,3.89),(u+.11,v+s*.6,3.42)],.046,'linen')


def returns(m):
    m.group('Wash water')
    trunk(m,[(-10.01,6.1,5.96),(-10.01,26.33,5.96),(-6.12,26.33,5.96),
             (-6.12,26.33,3.72),(2.04,26.33,3.72),(2.04,26.33,3.07)],.305)
    pillar(m,-.55,26.33,3.42,.158)
    m.group('Cutter supply')
    trunk(m,[(LANES[0],6.89,.89),(LANES[-1],6.89,.89)],.198)
    for u in (7.44,9.86):m.cyl(u,6.89,.84,.237,.53,'stainless')
    m.group('Drawing / feed')
    trunk(m,[(-7.46,20.5,9.36),(-7.46,22.62,9.36),(-7.46,22.62,3.58),(-1.44,22.62,3.58)],.241)
    m.box(-1.44,22.62,.11,.5,5.36,2.84,'gun')
    m.group('Drawing / pellet return')
    trunk(m,[(17.78,25.09,3.23),(17.78,27.09,3.23),(17.78,27.09,4.43),(-8.89,27.09,4.43),
             (-8.89,27.09,6.72),(-8.89,13.57,6.72),(-7.23,13.57,6.72)],.157)
    for x in (1.91,6.27,10.42,14.65,17.48):
        m.box(x,28.38,2.54,.119,.12,1.68,'steel')
        m.box(x,27.69,4.14,.162,1.52,.139,'steel')
        m.beam((x,28.38,3.24),(x,27.13,4.16),.087,.087,'gun')
        m.ring(x,27.09,4.43,.17,.029,'brushed','X',20)
    m.group('Clean water')
    trunk(m,[(16.26,0,3.55),(15.86,0,3.55),(15.86,0,2.06),(15.86,9.92,2.06),
             (14.17,9.92,2.06),(14.17,9.92,3.55),(8.89,9.92,3.55)],.167)
    m.group('Filter service')
    trunk(m,[(16.26,1.057,3.55),(15.46,1.057,3.55),(15.46,14.18,3.55),(11.28,14.18,3.55)],.167)
    m.group('Finished product')
    trunk(m,[(16.26,2.114,3.55),(15.93,2.114,3.55),(15.93,2.114,5.11),(15.93,16.91,5.11),
             (-3.64,16.91,5.11),(-3.64,16.91,6.91),(-3.64,13.57,6.91),(-4.92,13.57,6.91)],.167)
    m.group('Service supports')
    for v in (5.32,8.82,13.48):
        pillar(m,15.24,v,4.92,.163)
        m.box(15.59,v,4.814,1.22,.2,.14,'gun')
        m.box(15.47,v,3.27,.77,.2,.124,'gun')
        if v<10:m.box(15.62,v,1.77,1.03,.2,.124,'steel')
    for x in (.87,5.31,10.47,14.81):
        pillar(m,x,16.68,4.91,.167)
        m.box(x,16.78,4.793,.32,.71,.163,'steel')
    m.group('Perimeter')
    for s in SIDES:
        rail(m,(19.37,3.27*s,.11),(19.37,28.98*s,.11))
        rail(m,(-18.82,29.53*s,.11),(-2.71,29.53*s,.11))
        rail(m,(1.3,29.53*s,.11),(19.37,29.53*s,.11))


def build_bay(m):
    palette.update(deepTeal='116668',cobalt='1973A8',resin='B42E25',motorblue='135B96',navy='244760',
                   linen='F1EDDD',basinWater='46B6BF',stainless='C5CBD0',jacket='E1E0D9')
    floor(m,False)
    for i,x in enumerate(LANES):compounder(m,i,x)
    silo_bank(m)
    facade(m)
    finishing(m)
    basin(m)
    draw_bench(m)
    coolant(m,8.72)
    supply(m)
    returns(m)


def finishes():
    spec={'resin':(7,.32,.26,(4.,.67,4.),.15),'deepTeal':(7,.32,.31,(1.34,1.34,.42),.14),
          'motorblue':(7,.28,.31,(1.63,.64,1.63),.14),'stainless':(6,.78,.247,(1.42,1.42,6.),.12),
          'brushed':(6,.68,.29,(1.,1.,4.91),.14),'jacket':(5,.431,.369,(1.38,1.38,.367),.128)}
    grain_finish({k:spec[k.split(':')[0]] for k in matcache if k.split(':')[0] in spec})
    for n in material('clear').node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.022
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.978,.995,1.,1.)


def check(sc,m):
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache
    @lru_cache(None)
    def mesh(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00002)
    # Local pivot bounds catch static housings or ductwork accidentally following a shaft.
    limits={'Air cooler':2.53,'Line ':1.07,'Pump coupling':.42,'Draw roll':3.08}
    assert len(m.pivots)==13
    for name in m.pivots:
        limit=next(r for prefix,r in limits.items() if name.startswith(prefix))
        radius=max(v.co.length for v in sc.objects[name].data.vertices)
        assert radius<=limit,(name,radius)
    pairs=[]
    errors=[]
    def contact(a,b,expected=True):
        hits=mesh(a).overlap(mesh(b))
        if bool(hits)!=expected:
            for name,q in ((a,0),(b,1)):
                pts=[sc.objects[name].data.polygons[hit[q]].center for hit in hits]
                if pts:print('HIT',name,[[round(f(p[k] for p in pts),2) for f in (min,max)] for k in range(3)],flush=True)
            errors.append((a,b,expected))
        if expected:pairs.append((a,b))
    def apart(names):
        for i,a in enumerate(names):
            for b in names[:i]:contact(a,b,False)
    def path(*names):
        for a,b in zip(names,names[1:]):contact(a,b)
    glass='Window glass'
    for p,n in m.cells:
        n=Vector(n)
        start=Vector(p)+n*.21
        hit,loc,_,_=sc.objects[glass].ray_cast(start,-n,distance=.38)
        assert hit and (loc-start).length>.25,(p,n)
    print('Glazing, all faces',len(m.cells),flush=True)
    cooler='Water skid / base and exchanger'
    outlet='Water skid / outlet connections'
    weigh='Bagging / classifier and weigh chute'
    water='Basin / water surface'
    air='Dryers / air header'
    service=['Conveying 0','Conveying 1','Clean water','Filter service','Finished product']
    apart(service)
    for line in service:
        for i in (1,2,3):
            for tag in ('blue induction motor','shaft coupling','gearbox and inlet','heated twin screw barrel','underwater cutting head'):
                contact(line,'Line %d / '%i+tag,False)
    for i in range(3):
        contact('Dryer '+str(i),'Feed tower / pipe bridge',False)
        contact('Line %d / slurry to dryer'%(i+1),'Line %d / cutter cooling'%(i+1),False)
    for a in ('Wash water','Drawing / pellet return','Drawing / feed'):
        for b in service:contact(a,b,False)
    apart(['Wash water','Drawing / pellet return','Drawing / feed'])
    for j,pipe in enumerate(service):contact('Service flange '+str(j),pipe)
    for j in range(4):contact('Conveying '+str(j//2),'Feed silo '+str(j))
    for j in range(2):path(cooler,'Water skid / pump '+str(j+1),outlet)
    contact('Clean water',cooler)
    contact('Filter service',cooler)
    path('Finished product',weigh,'Drawing / pellet return','Drawing / strand cutter')
    path('Wash water','Basin / return jet',water,outlet,'Cutter supply')
    path('Drawing / spinneret','Drawing / feed','Dryer 2')
    path('Feed silo 3','Feed tower / pipe bridge',air)
    contact('Additive distribution','Feed silo 3')
    feeds=[]
    discharges=[]
    for j in range(3):
        line='Line %d / '%(j+1)
        feed='Feeder '+str(j)
        dryer='Dryer '+str(j)
        cut=line+'underwater cutting head'
        slurry=line+'slurry to dryer'
        path('Feed silo '+str(j),feed,line+'gearbox and inlet',line+'heated twin screw barrel',cut,slurry,dryer,air)
        contact(feed,'Additive distribution')
        contact(dryer,weigh)
        contact(dryer,'Wash water')
        path(cut,line+'cutter cooling','Cutter supply')
        for k in (cooler,outlet,glass,*service):contact(slurry,k,False)
        feeds.append(feed)
        discharges.append(slurry)
    apart(discharges)
    apart(feeds)
    for feed in feeds:
        for svc in service[:2]:contact(feed,svc,False)
    for obj in sc.objects:
        if obj.get('assembly') and not obj.name.startswith(('Window','Hall /')):
            contact(obj.name,glass,False)
    for target in ('Drawing / spinneret','Drawing / strand cutter',water):
        ob=sc.objects['Drawing / taut white fibres']
        hits=mesh(ob.name).overlap(mesh(target))
        reached={round((ob.data.polygons[i].center.y-DRAW_Y)/PITCH+(STRANDS-1)/2) for i,_ in hits}
        assert reached==set(range(STRANDS)),(target,reached)
    print('Contacts',len(pairs),'issues',errors,flush=True)
    assert not errors,errors
    sc['pipe_contacts']=json.dumps(pairs)
