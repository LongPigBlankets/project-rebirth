"""Salts & Alkalis A2. Metres, south is the front of the bay."""
from oil_services import *
from envelope import open_wall

palette.update(spruce='144738',marine='20474A',porcelain='F2E6CE',slurry='A0ADA4',
               wake='F1EFE4',salt='FFFDF8',pressRed='8A3629',fines='AA5637',canvas='EBE4DA')
metals.update(('spruce','marine','porcelain','pressRed'))

# Bridge is north of the powder lip. Keep the free surface below the overflow rim.
Y=-1
LEVEL=11.34
LIP=(-2.9,-2.82,13.33)
START=(-8.5,-2.82,16.15)
BATCHES=32

def circle(m,x,y,z,r,t,k,n=80):
    m.ring(x,y,z,r,t,k,'Z',n)

def annulus(m,x,y,z,a,b,h,k,n=96):
    for i in range(n):
        m.m.solid([[(x+r*cos(q),y+r*sin(q),p) for r,q in
            ((a,u),(b,u),(b,v),(a,v))] for p in (z,z+h)
            for u,v in [(tau*i/n,tau*(i+1)/n)]],k)

def mixer(m):
    m.group('Mixer / shell')
    m.cyl(0,Y,.11,5.63,.42,'concrete',96)
    m.cyl(0,Y,.53,5,9.96,'brushed',96)
    annulus(m,0,Y,10.49,4.9,5,1.62,'brushed')
    m.cyl(0,Y,9.28,5.02,1.18,'spruce',96)
    for z in (.61,2.64,4.82,7.06,9.28,10.46,11.95):
        circle(m,0,Y,z,5,.036,'silver',96)
    for j in range(8):
        q=(j+.5)*tau/8
        def radial(r,z):return (r*cos(q),Y+r*sin(q),z)
        m.rot(*radial(5.1,.65),.76,.66,.22,'marine',(0,0,q))
        m.rot(*radial(5,3.76),.19,.53,.53,'marine',(0,0,q))
        m.beam(radial(5.37,.7),radial(5.02,3.82),.26,.28,'marine')
        m.beam(radial(5,10.61),radial(5.51,11.9),.12,.13,'steel')
    annulus(m,0,Y,11.96,4.89,5.58,.15,'steel')
    for i in range(30):
        a=-pi/2+tau*i/30
        m.cyl(5.52*cos(a),Y+5.52*sin(a),12.1,.042,1.03,'yellow',8)
        if i==0:continue
        for z in (12.24,12.62,13.13):
            m.rod((5.52*cos(a),Y+5.52*sin(a),z),(5.52*cos(a+tau/30),Y+5.52*sin(a+tau/30),z),.04,'yellow',8)
    cage(m,.56,-6.69,.11,12.11)
    for z in (1,5,9,11.9):
        for x in (.26,.86):m.rod((x,-6.73,z),(x,-5.87,z),.052,'steel')
    m.group('Mixer / bridge and gearbox')
    for x in (-4.96,4.96):
        m.box(x,Y,12.1,.59,1.12,.45,'marine')
    for dy in (-.39,.39):
        m.box(0,Y+dy,12.48,10.45,.19,.46,'marine')
        for z in (12.47,12.88):m.box(0,Y+dy,z,10.45,.25,.07,'steel')
    m.box(0,Y,12.93,1.57,1.26,.18,'gun',.06)
    for z,r,h,k in [(13.09,.62,.51,'marine'),(13.58,.68,.14,'steel'),(13.7,.44,.42,'marine'),
                    (14.08,.58,1.46,'marine'),(15.51,.62,.19,'steel'),(15.7,.57,.15,'marine')]:
        m.cyl(0,Y,z,r,h,k,48)
    for i in range(26):
        q=i*tau/26
        m.rot(.58*cos(q),Y+.58*sin(q),14.81,.13,.055,1.2,'duck',(0,0,q))
    m.group('Agitator',(0,Y,0))
    m.cyl(0,Y,10.5,.24,2.66,'silver',40)
    collar(m,0,Y,11.62,.44,'marine',.32)
    for i in range(3):
        q=i*tau/3
        m.rot(1.72*cos(q),Y+1.72*sin(q),11.61,2.8,.16,.16,'marine',(0,0,q))
        m.rot(2.86*cos(q),Y+2.86*sin(q),11.33,.85,.2,.94,'brushed',(.42,0,q))
        m.rot(2.86*cos(q),Y+2.86*sin(q),11.75,.89,.22,.1,'marine',(.42,0,q))
    m.group('Slurry vortex',(0,Y,0))
    m.m.solid([[(r*cos(q),Y+r*sin(q),z) for q in [i*tau/96 for i in range(96)]]
               for r,z in [(4.94,10.48),(4.94,LEVEL+.04),(3,LEVEL),(1.2,LEVEL-.034),(.18,LEVEL-.31)]],'slurry')
    for j in range(43):
        r=m.rand.uniform(.65,4.66)
        a=m.rand.uniform(0,tau)
        z=LEVEL+(r-3)*.02 if r>1.2 else LEVEL-.035-(1.2-r)*.26
        m.tube([((r+i*.01)*cos(a+i*.047),Y+(r+i*.01)*sin(a+i*.047),z+.01)
                for i in range(m.rand.randint(4,16))],m.rand.uniform(.015,.036),'wake')

def elevator(m):
    x,y,z=START
    m.group('Elevator / hoist')
    frame(m,x-1.04,x+1.04,y-.97,y+.97,[4.1,8.08,12,15.73])
    m.box(x,y,.11,1.63,1.42,15.82,'porcelain',.09)
    for h in range(2,16,4):
        m.box(x,y-.73,h,.79,.14,.94,'brushed',.05)
        m.box(x,y-.82,h+.07,.68,.08,.8,'porcelain',.05)
    m.box(x,y,15.68,2.55,2,1.95,'porcelain',.26)
    for yy in (y-.97,y+.97):
        m.box(x,yy,15.84,2.14,.1,1.56,'steel',.14)
        m.box(x,yy,15.94,1.94,.14,1.36,'jacket',.13)
        for dx in (-.8,.8):
            for h in (16.14,17.12):m.rod((x+dx,yy-.1,h),(x+dx,yy+.1,h),.046,'iron',6)
    m.box(x+1.28,y,15.36,.08,1.23,1.25,'graphite')
    # Continuous formed trough with high flanged sides.
    pitch=atan2(z-LIP[2],LIP[0]-x)
    span=hypot(z-LIP[2],LIP[0]-x)
    for transverse,normal,w,t,k in [(0,-.06,1.14,.12,'brushed')]+[
        (s*u,h,b,c,k) for s in SIDES for u,h,b,c,k in
        [(.54,.16,.078,.38,'brushed'),(.56,.35,.14,.055,'silver'),(.42,-.15,.09,.17,'steel')]]:
        m.rot((x+LIP[0])/2+normal*sin(pitch),y+transverse,(z+LIP[2])/2+normal*cos(pitch),
              span,w,t,k,(0,pitch,0))
    for s in SIDES:
        m.beam((x+.94,y+s*.46,12.1),(-4.85,y+s*.46,14.19),.115,.14,'marine')
    # The discharge shoe turns the moving bed downwards at the end of the chute.
    for s in SIDES:
        m.box(LIP[0]-.05,y+s*.53,LIP[2]-.17,.25,.08,.52,'steel')
    m.box(LIP[0]-.15,y,LIP[2]-.21,.07,1.11,.21,'brushed')
    m.group('Powder impact')
    for j in range(3):
        circle(m,-2.76,y,LEVEL+.022,.44+.138*j,.023,'wake',36)
    for i in range(BATCHES):
        m.group('PowderGrain%02d'%i,(0,0,0))
        # Many small facets in each packet. Stagger across the width of the feed.
        for j in range(85):
            u=m.rand.uniform(-.211,.211)
            v=m.rand.triangular(-.39,.39)
            r=m.rand.uniform(.021,.073)
            h=m.rand.uniform(.004,.266)*(1-abs(v))
            m.cyl(u,v,h-u*.5,r*.43,r,'salt',5,r)
            m.cyl(u,v,h-u*.5+r,r,r*.68,'salt',5,.007)

def animate(sc):
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=97
    for name,revs in [('Agitator',1),('Slurry vortex',1)]:
        ob=sc.objects[name]
        for f in (1,97):
            ob.rotation_euler.z=tau*revs*(f-1)/96
            ob.keyframe_insert('rotation_euler',index=2,frame=f)
    for i in range(BATCHES):
        ob=sc.objects['PowderGrain%02d'%i]
        for frame in range(97):
            t=((frame+48*i/BATCHES)%48)/24
            # Hidden reset in the elevator boot. Free fall starts at the turned-down lip.
            if t<1.39:
                u=t/1.39
                pos=Vector(START).lerp(Vector(LIP),.76*u+.24*u*u)
            else:
                dt=t-1.39
                pos=Vector(LIP)+Vector((.36*dt,(i%7-3)*.135*dt,-2.76*dt-4.905*dt*dt))
            # Turn and stretch the packet as it leaves the lip to keep the
            # stream continuous even where the grains are travelling fastest.
            fall=max(0.,t-1.39)
            ob.rotation_euler.y=min(1.,fall*15)
            ob.keyframe_insert('rotation_euler',index=1,frame=frame+1)
            ob.location=pos
            # Leave two hidden keys either side of the jump for players
            # that resample the 24 fps action at 30 Hz before interpolation.
            ob.scale=(1+fall*.74,1,1) if .10<t<1.90 else (.0001,)*3
            for prop in ('location','scale'):ob.keyframe_insert(prop,frame=frame+1)
    for ob in sc.objects:
        if ob.animation_data and ob.animation_data.action:
            for track in ob.animation_data.action.layers[0].strips[0].channelbags:
                for fc in track.fcurves:
                    for point in fc.keyframe_points:point.interpolation='LINEAR'
    sc.frame_set(1)


def crystallisers(m):
    xs=(-10,0,10)
    m.group('Recovery / condenser')
    drum(m,0,25,21.8,1.36,29,'brushed','X',False)
    for x in range(-14,15):
        m.ring(x,25,21.8,1.374,.04,'steel','X',48)
    for i,x in enumerate(xs):
        m.group('Recovery / frame')
        frame(m,x-4.67,x+4.67,11.94,21.1,[11.55],ends=(i==0,i==2))
        frame(m,x-4.67,x+4.67,23,27,[9.6,19.6],ends=(i==0,i==2))
        deck(m,x-5,x+5,23,27.4,19.6,'fb'+('r' if i==2 else ''))
        for u in (x-3,x+3):
            m.box(u,25,19.6,.63,2.26,1.28,'marine')
        for y in (12.8,20.2):
            m.box(x,y,11.2,9.4,.24,.34,'marine')
        m.group('Crystalliser '+str(i))
        y=16.5
        m.cyl(x,y,5,.52,5.75,'brushed',64,4.12)
        m.cyl(x,y,10.75,4.12,8.96,'porcelain',72)
        m.cyl(x,y,15.34,4.136,1.58,'spruce',72)
        m.oval(x,y,19.71,4.12,4.12,1.61,'brushed',68)
        for z in (10.82,11.7,15.34,16.92,19.71):
            circle(m,x,y,z,4.13,.046,'silver')
        for j in range(16):
            q=j*tau/16
            m.tube([(x+4.12*cos(t)*cos(q),y+4.12*cos(t)*sin(q),19.71+1.61*sin(t))
                    for t in [k*pi/18 for k in range(9)]],.024,'steel')
        for s in SIDES:
            m.box(x+s*4.37,y,11.13,.78,1.12,.44,'marine')
            run(m,[(x+s*1.91,y,20.98),(x+s*1.91,11.98,20.98),
                   (x+s*1.91,11.98,12.59),(x+s*1.91,13.3,12.59)],.079)
        m.rod((x,12.56,13.9),(x,12.15,13.9),.52,'steel',36)
        m.rod((x,12.16,13.9),(x,12.07,13.9),.44,'inox',36)
        for j in range(8):
            q=tau*j/8
            m.rod((x+.47*cos(q),12.17,13.9+.47*sin(q)),(x+.47*cos(q),12.09,13.9+.47*sin(q)),.039,'brass',6)
        m.group('Vapour '+str(i))
        run(m,[(x,y,21.14),(x,y,24.25),(x,25,24.25),(x,25,22.8)],.67,'brushed')
        collar(m,x,y,21.54,.92,'silver',.21)
        m.group('Separator '+str(i))
        plinth(m,x,y,5.65,4.52)
        for s in SIDES:
            m.box(x+1.1*s,y,.494,.53,2.62,1.16,'marine')
        drum(m,x,y,2.08,1.06,3.57,'marine','X',False)
        m.cyl(x,y,2.97,.44,.52,'steel')
        m.cyl(x,y,3.49,.44,.98,'inox',32,1.15)
        m.cyl(x,y,4.47,1.15,.32,'steel',32,.39)
        m.cyl(x,y,4.79,.39,.36,'silver')
        collar(m,x,y,5,.58,'gun')
        drive(m,x+3.07,y,2.08,'spruce',1.45,.56)
        m.box(x+3.07,y,.11,1.3,1.3,1.48,'steel')
    m.group('Recovery / access')
    deck(m,-16,15,10.06,11.94,11.55,'fr')
    for x in (-15,15):
        deck(m,x-.56,x+.56,11.94,23,11.55,'lr')
    rail(m,(-15,11.94,11.55),(15,11.94,11.55))
    # Alternate landings at tank and condenser elevations.
    stairs(m,-17.24,12.2,11.55,6,-1)
    deck(m,-16.19,-16,10.06,11.94,11.55,'f')
    deck(m,-16.16,-15.42,11.94,22.76,11.55,'l')
    frame(m,-18.28,-16.24,21.7,27.24,[6.06,11.55],ends=(0,))
    deck(m,-18.35,-16.14,21.67,27.24,11.55,'lb')
    deck(m,-16.14,-15.56,21.67,22.76,11.55,'b')
    stairs(m,-17.24,24.48,19.6,4,1)
    deck(m,-16.18,-15,25.9,27.4,19.6,'fb')
    for x in (-14,-5,5,14):
        m.cyl(x,10.08,11.55,.05,2.54,'steel')
        m.lamp(x,10.08,14.04)
    m.group('Crystalliser manifold')
    run(m,[(-10,8.17,5.49),(10,8.17,5.49)],.24)
    run(m,[(0,3.87,5.49),(0,8.17,5.49)],.22)
    for x in xs:
        run(m,[(x,8.17,5.49),(x,8.17,12.78),(x,12.58,12.78)],.22)
        trestle(m,x,8.17,5.25)
    m.group('Recovery / receiver')
    vessel(m,16.95,16,.11,1.77,8.08,'spruce','steel')
    run(m,[(14.94,25,21.8),(17,25,21.8),(17,25,9.6),(17,16,9.6),(17,16,8.1)],.24)
    trestle(m,17,22,9.36)

def brine(m):
    m.group('Brine / bund')
    plinth(m,-14.49,-.4,8.8,17.46)
    for s in SIDES:
        m.box(-14.49+s*4.29,-.4,.49,.22,17.46,1.07,'concrete')
        m.box(-14.49,-.4+s*8.62,.49,8.8,.22,1.07,'concrete')
    for i,y in enumerate((-4.65,3.8)):
        m.group('Brine '+str(i))
        vessel(m,-15.05,y,.494,3.14,7.32,'spruce','steel',.18)
        cage(m,-15.05,y-3.33,.5,6.64)
        run(m,[(-15.05,y,7.72),(-15.05,y,8.67),(-11.54,y,8.67),(-11.54,y,1.94)],.159)
        u=-11.48
        m.box(u,y,.49,1.61,1.07,.97,'marine')
        drive(m,u+.25,y,1.94,'spruce',.98,.42)
        m.cyl(u-.38,y,1.42,.4,1,'steel')
        z=2.75+i*1.43
        m.group('Brine feed '+str(i))
        run(m,[(-11.85,y,2.29),(-11.85,y,z),(-6.68,y,z),(-6.68,Y+(-1 if not i else 1)*1.34,z),
               (-4.62,Y+(-1 if not i else 1)*1.34,z)],.162)
        trestle(m,-6.68,y,z-.16)
        for h in (1.45,3.22,5.28):
            circle(m,-15.05,y,h,3.15,.025,'silver')
        for u in (-15.41,-14.69):
            for h in (2.48,5.94):m.rod((u,y-3.33,h),(u,y-3.07,h),.032,'steel')
    m.group('Brine / equalisation')
    run(m,[(-15.05,-4.65,8.67),(-15.05,3.8,8.67)],.17)

def cells(m):
    for i,x in enumerate((-16.24,-9.98)):
        m.group('Membranes '+str(i))
        plinth(m,x,-21,4.17,14.67)
        for s in SIDES:
            m.box(x+s*1.39,-21,.49,.27,13.52,.57,'marine')
            for y in (-27.41,-14.59):
                m.box(x,y,.96,3.44,.49,3.27,'marine',.09)
                m.box(x,y+s*.245,1.32,2.91,.14,2.52,'porcelain',.11)
            for z in (1.62,3.86):
                run(m,[(x+1.66*s,-28,z),(x+1.66*s,-14,z)],.106,'steel')
            u=x+s*.61
            run(m,[(u,-27.83,.53),(u,-27.83,4.7),(u,-14,4.7),(u,-14,.49)],.154,'copper')
            for j in range(27):
                m.box(u,-26.9+.45*j,4.04,.18,.14,.69,'copper')
        for j in range(27):
            m.box(x,-26.9+.45*j,1.13,3.26,.341,3.15,m.vary('porcelain'),.12)
        run(m,[(x-1.48,-27.61,2.27),(x-1.48,-28.65,2.27),(x-2.16,-28.65,2.27),
               (x-2.16,-28.65,.12)],.156)
        m.group('Membrane return '+str(i))
        u=-16.55+3.07*i
        run(m,[(x,-14.62,2.96),(x,-11.67,2.96),(u,-11.67,2.96),(u,-7.15,2.96)],.172)
        trestle(m,x,-12.14,2.79)

def bagging(m):
    m.group('Bagging / hopper')
    frame(m,-3.39,3.39,-21,-15.55,[3.56,7.06],ends=(0,),back=False)
    for x in (-2.76,2.76):deck(m,x-.72,x+.72,-21,-15.55,3.56,'flr')
    deck(m,-2.04,2.04,-17,-15.55,3.56,'fb')
    cage(m,-2.8,-21.14,.11,3.56)
    m.cyl(0,-18.35,2.17,.26,1.08,'steel')
    m.cyl(0,-18.35,3.25,.26,2.47,'brushed',48,1.95)
    m.cyl(0,-18.35,5.72,1.95,.88,'porcelain',48)
    collar(m,0,-18.35,5.76,1.99,'spruce')
    m.box(0,-18.28,7.04,7.5,6.34,.18,'jacket')
    for i in range(24):m.box(-3.45+i*.3,-18.28,7.22,.044,6.34,.057,'silver')
    for x,y in [(0,-18.35)]+[(x,y) for x in (-3.45,3.44) for y in (-27.46,-24.4)]:
        for j in range(6):m.box(x-1.13+.45*j,y,.22,.407,2.34,.084,'oak')
        for u in (-.94,0,.94):m.box(x+u,y,.11,.21,2.34,.11,'wood')
        if x==0:
            m.box(x,y,.304,1.69,1.66,1.52,'canvas',.19)
            m.cyl(x,y,1.82,.76,.39,'canvas',24,.26)
            for s in SIDES:
                for t in SIDES:m.rod((s*.75,y+t*.75,1.75),(s*.41,y+t*.41,2.3),.038,'white')
        else:
            for j in range(6):
                for u in (-.54,.54):
                    m.box(x+u,y,.304+j*.294,1.045,2.06,.298,m.vary('canvas'),.145)
                    m.oval(x+u,y,.51+j*.294,.5,1,.153,'canvas',10)


def filter_press(m):
    m.group('Filter press')
    plinth(m,12.76,-22.5,11.87,10.97)
    for s in SIDES:
        m.box(12.76+s*5.82,-22.5,.494,.21,10.97,.47,'concrete')
        m.box(12.76,-22.5+s*5.39,.494,11.87,.21,.47,'concrete')
        for y in (-23.66,-19.89):
            m.box(11.6+s*3.61,y,.49,.73,.71,.35,'concrete')
            m.box(11.6+s*3.61,y,.82,.48,.49,4.66,'pressRed',.04)
            for h in (2.48,5.14):
                m.box(11.6,y,h,7.75,.24,.29,'pressRed')
        m.box(11.6+s*3.38,-21.77,2.51,.58,4.05,3.03,'pressRed',.19)
        for z in (2.96,4.95):
            m.rod((7.57,-21.77+1.98*s,z),(15.66,-21.77+1.98*s,z),.122,'silver')
    for j in range(23):
        m.box(8.72+j*.246,-21.77,2.74,.197,3.72,2.52,m.vary('porcelain'),.12)
    m.box(16.78,-21.77,.494,1.41,1.46,3.26,'marine')
    m.rod((15.04,-21.77,4.03),(17.97,-21.77,4.03),.63,'pressRed',40)
    for x in (15.89,17.56):
        m.rod((x,-21.77,4.03),(x+.11,-21.77,4.03),.67,'steel',32)
    run(m,[(8.19,-21.77,3.99),(7.48,-21.77,3.99),(7.48,-21.77,.52)],.168)
    m.box(11.6,-24.09,.49,5.17,5.67,.19,'gun')
    for s in SIDES:
        m.box(11.6+s*2.56,-24.09,.67,.15,5.67,1.16,'pressRed')
        m.box(11.6,-24.09+s*2.79,.67,5.17,.16,1.16,'pressRed')
        for i in range(5):m.box(9.22+i*1.19,-24.09+s*2.9,.67,.12,.14,1.21,'oxide')
    m.box(11.6,-24.09,.66,5,5.42,.94,'fines')
    for i in range(115):
        x,y=m.rand.uniform(-2.1,2.1),m.rand.uniform(-2.29,2.29)
        m.oval(11.6+x,-24.09+y,1.52,.39,.42,.73-.17*hypot(x,y),m.vary('fines'),7)

def switchgear(m):
    m.group('Switchgear')
    plinth(m,11.5,-8,7.4,8.21)
    open_wall(m,0,-12,7.96,15.04,.494,5.54,'porcelain',
              [(10.38,3,3.85,1.44,5,2),(13.82,3,1.66,1.44,2,2)])
    for s in SIDES:
        open_wall(m,s,11.5+s*3.54,-12,-4,.494,5.54,'porcelain',
                  [(-9.88,2.56,3,1.73,4,2),(-6.12,2.56,3,1.73,4,2)])
    m.group('Switchgear / roof')
    m.box(11.5,-4,.494,7.08,.2,5.05,'porcelain')
    for y in (-12,-4):
        for j in range(60):
            m.box(7.96+.118*(j+.5),y,5.54,.118,.186,.98*(1-abs((j-29.5)/30)),'porcelain')
    for s in SIDES:
        x=11.5+s*1.91
        m.rot(x,-8,6.03,3.96,8.56,.13,'marine',(0,s*.27,0))
        for i in range(26):
            m.rot(x,-12.2+i*.336,6.12,3.96,.034,.066,'duck',(0,s*.27,0))
        e=11.5+s*3.82
        m.box(e,-8,5.32,.185,8.59,.23,'steel')
        run(m,[(e,-12,5.48),(e,-12.32,5.48),(e,-12.32,.32),(e,-12.61,.32)],.072)
        m.lamp(11.5+2.33*s,-12.17,4.96)
    m.box(11.5,-8,6.52,.22,8.56,.13,'steel')
    m.box(13.85,-12.12,.48,1.17,.12,2.23,'spruce')
    m.box(13.42,-12.21,1.44,.13,.09,.27,'silver')
    m.box(13.85,-12.52,.11,1.6,.92,.39,'concrete')
    for i in range(5):
        x=8.93+i*.81
        m.box(x,-12.59,.11,.8,.75,2.12,'steel')
        m.box(x,-12.98,.32,.754,.078,1.88,'jacket',.036)
        m.box(x+.18,-13.04,1.12,.06,.08,.28,'iron')
        for j in range(6):m.box(x,-13.04,.55+j*.064,.54,.025,.03,'gun')
    for x in (9,11,13):
        m.box(x,-8,.49,1.01,3.2,2.76,'steel')

TARGETS=('Filter press','Bagging / hopper','Mixer / shell','Separator 2','Recovery / receiver')

def services(m):
    station(m,False,True)
    paths=[[(15.85,-2.114,3.55),(15.85,-18,3.55),(14.96,-18,3.55),(14.96,-20.06,3.55)],
           [(6.74,-1.057,3.55),(6.74,-18.35,3.55),(6.74,-18.35,6.1),(1.8,-18.35,6.1)],
           [(4.78,0,3.55)],
           [(8.16,1.057,3.55),(8.16,14.07,3.55),(8.16,14.07,2.08),(8.16,16,2.08)],
           [(14.18,2.114,3.55),(14.18,6,3.55),(16.95,6,3.55),(16.95,14.4,3.55)]]
    for i,path in enumerate(paths):
        y=(i-2)*1.057
        m.group('Service run '+str(i))
        run(m,[(16.27,y,3.55)]+path,.167)
        m.rod((16.12,y,3.55),(16.29,y,3.55),.235,'steel',24)
    m.group('Service / stanchions')
    for u in (9.96,13.14):
        for v in (-1.78,1.78):
            m.box(u,v,.11,.46,.42,.39,'concrete')
            m.box(u,v,.5,.17,.16,2.73,'marine')
        m.box(u,0,3.21,.23,3.72,.18,'steel')
        m.beam((u,-1.78,2.36),(u,-1,3.22),.104,.123,'steel')
        m.beam((u,1.78,2.36),(u,1,3.22),.104,.123,'steel')

    for x,ys in ((15.85,(-5,-10,-15)),(6.74,(-5,-10,-15)),(8.16,(4,10)),(16.95,(8,12))):
        for y in ys:
            m.box(x,y,.11,.47,.47,.38,'concrete')
            m.box(x,y,.49,.14,.19,2.83,'marine')
            m.box(x,y,3.28,.6,.22,.13,'iron')
    for y in (-29.35,29.35):m.box(0,y,.11,38.86,.097,.009,'yellow')
    for x in (-19.39,-6.39,5.61,19.39):m.box(x,-22,.11,.1,14.78,.009,'yellow')

def process(m):
    mixer(m)
    elevator(m)
    brine(m)
    crystallisers(m)
    cells(m)
    bagging(m)
    filter_press(m)
    switchgear(m)
    services(m)
