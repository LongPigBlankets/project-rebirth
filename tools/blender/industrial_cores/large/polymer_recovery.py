"""Solvent Recovery and Purification. TL4, variant B. East edge mates to Polymer Works."""
from oil_services import *
from oil_distillation import jacket, crown, skirt, switchback
from polymer_finish import union
from metals_glazed import window
from polymer_stock import yard_stock


def stripper(m):
    x,y,r=-8.8,-19.7,6.35
    m.group('Stripper / jacketed shell')
    skirt(m,x,y,r,1.8)
    jacket(m,x,y,r,1.8,22.43,'navy',[13.1,14.68,16.26],'jacket')
    crown(m,x,y,r,22.43,2.35)
    # Raised standing seams and radial cap joints.
    for i in range(72):
        a=i*tau/72
        for bottom,top in [(1.8,12.64),(13.56,14.22),(15.14,15.8),(16.72,22.43)]:
            m.cyl(x+r*cos(a),y+r*sin(a),bottom,.025,top-bottom,'navy',6)
        if i%3==0:
            m.tube([(x+r*cos(a)*cos(t/10),y+r*sin(a)*cos(t/10),22.43+2.35*sin(t/10)) for t in range(16)],.038,'steel',8)
    switchback(m,(x,y),r,4,'Stripper / access flights')
    m.group('Stripper / inspection ports and level gauges')
    for j in range(4):
        h=1.18+5.58*j
        for off,rr in [(.22,.6),(.35,.67),(.5,.56)]:
            m.rod((x,y-r+.2,h),(x,y-r-off,h),rr,'steel' if rr==.67 else 'gun',36)
        for i in range(12):
            t=tau*i/12
            m.rod((x+.605*cos(t),y-r-.38,h+.605*sin(t)),(x+.605*cos(t),y-r-.28,h+.605*sin(t)),.038,'brass',6)
        for a in (-.72,2.4):
            def p(d,z):return (x+(r+d)*cos(a),y+(r+d)*sin(a),z)
            run(m,[p(-.04,h),p(.48,h),p(.48,h+3.16),p(-.04,h+3.16)],.093,'silver')
            for z in (h+.42,h+2.74):collar(m,*p(.48,z),.163,'steel',.12,6)
    m.group('Stripper / insulated overhead vapour line')
    run(m,[(x,y,24.96),(x,y,27.6),(x,-7.4,27.6),(x,-7.4,14.2)],.77,'jacket')
    for v in (-16.45,-10.8):union(m,(x,v,27.6),(0,1,0),.62,16)
    for v in (17.68,23.2):collar(m,x,-7.4,v,.97,'steel',.19,24)
    for u in (x-1.31,x+1.31):
        m.box(u,-7.4,14.33,.21,.21,12.34,'graphite')
        m.beam((u,-7.4,25),(x,-7.4,26.6),.134,.145,'steel')
    m.box(x,-7.4,26.56,3.1,.49,.27,'steel')
    for sign in SIDES:
        for i in range(3):
            u=x+1.31*sign
            m.beam((u,-7.4,14.4+4*i),(u,-9.1,18.4+4*i),.11,.11,'gun')
            m.box(u,-9.1,14.38,.14,.14,12.3,'gun')
            m.box(u,-8.25,18.29+4*i,.15,1.84,.12,'steel')


def reboiler(m):
    # Liquid from the lower shell enters a horizontal reboiler, with the vapour
    # returning above the draw-off. Both lines pass below the first gallery.
    m.group('Stripper / reboiler')
    x,y,z=8.85,-23.2,2.32
    drum(m,x,y,z,1.48,8.2,'brushed')
    for t in (-4,4):
        m.rod((x+t-.15,y,z),(x+t+.15,y,z),1.59,'navy',48)
        for i in range(20):
            a=tau*i/20
            m.rod((x+t-.21,y+1.522*cos(a),z+1.522*sin(a)),
                  (x+t+.21,y+1.522*cos(a),z+1.522*sin(a)),.047,'galv',6)
    run(m,[(-6.34,-25.3,z),(-6.34,-27.2,z),(2.55,-27.2,z),(2.55,y,z),(4.17,y,z)],.30,'inox')
    union(m,(-1,-27.2,z),(1,0,0),.307,12)
    run(m,[(x+1.5,y,3.43),(x+1.5,y,4.75),(x+1.5,-18.04,4.75),(-2.83,-18.04,4.75)],.337,'jacket')
    for u in (4.32,8.8):
        m.box(u,-18.51,.11,.226,.25,4.12,'gun')
        m.box(u,-18.23,4.23,.32,1.22,.19,'steel')
    for u in (5.6,8.8,12.1):m.ring(u,y,z,1.49,.032,'steel','X',44)
    m.box(-.15,-27.2,.11,.26,.24,1.93,'gun')
    for i,u in enumerate((7.,11.65)):
        run(m,[(u,y,z),(u,y-2.38,z),(u,y-2.38,.12)],.15)
        collar(m,u,y-2.38,.37,.284,'navy',.16,10)
        dial(m,u,y-2.38,1.53,.16)
    for u in (4.,13.5):
        rail(m,(u-1.1,-26.72,.11),(u+1.1,-26.72,.11))
    rail(m,(14.6,-26.72,.11),(14.6,-20.5,.11))


def rotor(m,x,y,z):
    m.group('Cooler gallery / fan rings')
    m.cyl(x,y,z,2.48,.18,'iron',64)
    for h in (.15,.58):m.ring(x,y,z+h,2.517,.067,'galv',n=56)
    m.cyl(x,y,z+.18,2.52,.18,'graphite',64)
    for i in range(64):
        a=tau*i/64
        m.rot(x+2.48*cos(a),y+2.48*sin(a),z+.39,.09,.252,.45,'brushed',(0,0,a))
    for i in range(1,12):m.ring(x,y,z+.69,.216*i,.013,'steel',n=40)
    for i in range(8):
        a=tau*i/8
        m.rod((x,y,z+.69),(x+2.52*cos(a),y+2.52*sin(a),z+.63),.028,'steel',8)
    m.group('Air cooler rotor %.2f %.2f'%(x,y),(x,y,z+.48))
    for j in range(8):
        t=tau*j/8
        m.rot(x+1.31*cos(t),y+1.31*sin(t),z+.49,2.01,.5,.064,'gun',(.32,0,t-.105))
    m.cyl(x,y,z+.37,.399,.21,'brushed',32)
    m.cyl(x,y,z+.58,.153,.072,'navy',24)


def gallery(m):
    # Eight air-cooled condenser fans, clear passage for header pipes under the deck.
    a,b,c,d=-18.65,-6.15,-9.55,26.45
    x=(a+b)*.5
    m.group('Cooler gallery / load frame')
    for j in range(5):
        v=c+9*j
        for u in (a+.27,b-.27):
            m.box(u,v,.11,.97,.97,.53,'concrete',.06)
            m.box(u,v,.64,.79,.79,.11,'gun')
            m.box(u,v,.75,.356,.33,11.55,'graphite')
            for s in SIDES:
                m.box(u,v+s*.183,.75,.432,.07,11.6,'gun')
                if 0<=j+s<=4:m.beam((u,v,9.65),(u,v+2.18*s,12),.22,.21,'steel')
            m.beam((u,v,9.43),(u+(x-u)*.51,v,12),.22,.26,'steel')
        m.box(x,v,11.78,b-a,.39,.61,'gun')
    for u in (a+.27,b-.27):
        m.box(u,8.45,11.84,.46,36.4,.61,'graphite')
        for j in (0,3):
            for s in SIDES:
                if u>x:continue
                m.beam((u,c+9*j,1 if s<0 else 11.8),(u,c+9*(j+1),11.8 if s<0 else 1),.17,.21,'steel')
    m.box(x,8.45,12.36,12.5,36,1.92,'navy',.07)
    for s in SIDES:
        for j in range(116):m.box(x+s*6.27,c+.155+j*.31,12.4,.059,.064,1.9,'china')
        for j in range(40):m.box(a+.155+j*.31,8.45+s*18.02,12.4,.065,.062,1.9,'china')
        for h in [12.44,14.22]:m.box(x,8.45,h,12.69,36.17,.13,'brushed')
    for j in range(24):
        v=c+.75+1.5*j
        m.box(x,v,14.284,12.54,1.495,.116,'steel')
        m.box(x,v-.731,14.396,12.54,.028,.023,'steel')
    for j in range(4):
        for i in SIDES:
            rotor(m,x+i*2.91,-3.5+8.52*j,14.4)
    m.group('Cooler gallery / maintenance walks')
    deck(m,b,b+1.16,c,d,12.39,'fr')
    for j in range(13):
        v=c+3*j
        m.beam((b-.22,v,11.9),(b+1.1,v,12.3),.122,.127,'gun')
    for u in (a,b):rail(m,(u,c,14.4),(u,d,14.4))
    rail(m,(a,c,14.4),(b,c,14.4))
    land=stairs(m,-15.2,25.95,12.39,5)
    deck(m,-14.12,b+1.16,d,land+.5,12.39,'br')
    rail(m,(-14.12,d,12.39),(-14.12,land-.5,12.39))
    for u in (-13,-9,-5.25):
        m.box(u,land+.3,.11,.168,.168,12.15,'graphite')
        m.beam((u,land+.3,11.03),(u,d,12.27),.158,.164,'gun')
    rail(m,(a,d,14.4),(b-2.3,d,14.4))
    rail(m,(b-1.21,d,14.4),(b,d,14.4))
    ladder(m,b-1.76,d+.17,12.39,15.21)
    for v in (-3.5,8.45,20.4):
        m.group('Cooler gallery / trim exchangers %g'%v)
        for h in (3.1,6.26):
            drum(m,-9.62,v,h,1.26,8.84,'brushed','Y',False)
            for s in SIDES:
                m.rod((-9.62,v+s*4.26,h),(-9.62,v+s*4.45,h),1.35,'navy',48)
                for j in range(16):
                    t=tau*j/16
                    m.rod((-9.62+1.29*cos(t),v+s*4.21,h+1.29*sin(t)),(-9.62+1.29*cos(t),v+s*4.51,h+1.29*sin(t)),.046,'galv',6)
            run(m,[(-9.62,v-3,h),(-7.61,v-3,h),(-7.61,v-3,h+1.35),(-7.61,v+3,h+1.35),(-9.62,v+3,h+1.35),(-9.62,v+3,h)],.181)
        for s in SIDES:
            for sign in SIDES:
                u=-9.62+1.56*sign
                m.box(u,v+3*s,.11,.6,.52,.4,'concrete')
                m.box(u,v+3*s,.51,.189,.23,5.,'graphite')
            for h in (1.84,5.):m.box(-9.62,v+3*s,h-.23,3.32,.26,.26,'gun')
        run(m,[(-9.62,v+1.3,12.41),(-9.62,v+1.3,6.26)],.32)
        run(m,[(-9.62,v-1.3,6.26),(-9.62,v-1.3,3.1)],.32)
        run(m,[(-9.62,v,3.1),(-12.92,v,3.1)],.32)
    run(m,[(-12.92,-8,3.1),(-12.92,20.4,3.1)],.33)
    for v in (-6,0,6,12,18):
        m.box(-12.92,v,.11,.32,.31,2.66,'gun')
        m.box(-12.92,v,2.59,.57,.28,.2,'steel')


def pump_hall(m):
    # Two floors of working machinery with recessed glazing on all four sides.
    m.window_bays=[]
    for i in range(2):
        base=i*4.38
        for axis,side,lo,hi,n in [(6.3,-1,12.4,26.6,9),(16.1,1,12.4,23.9,8),
                                 (12.,0,6.7,15.7,6),(27.,2,6.7,15.7,6)]:
            window(m,axis,side,lo,hi,base+1.21,base+4.14,n,2)
        m.group('Pump house / spandrels')
        m.box(11.2,19.5,.11+base,10.05,15.26,.49,'concrete')
        for h,s in ((.6,.61),(4.14,.35)):
            m.box(11.2,19.5,base+h,10.12,15.29,s,'navy')
            for j in range(46):
                for u in (6.11,16.29):m.box(u,12.1+j*.327,base+h,.057,.052,s,'china')
        for u in (6.3,16.1):
            for v in (12.2,26.8):m.box(u,v,base+.11,.48,.52,4.38,'navy')
        m.box(16.1,25.29,base+.6,.29,2.72,3.59,'navy')
        m.box(16.261,25.28,base+.6,.044,1.62,2.95,'gun')
        m.box(16.286,25.28,base+2.2,.027,1.086,.98,'lightglass')
        m.box(16.33,25.87,base+1.61,.12,.085,.24,'silver')
        m.box(16.47,25.28,base+3.77,.65,1.97,.09,'steel')
        m.group('Pump hall / circulating drives')
        h=base+.61
        for u in (9.33,13.63):
            for j in range(4):
                v=14+j*3.45
                m.box(u,v,h,3.38,1.52,.35,'gun')
                drive(m,u+.44,v,h+1,'navy',1.88,.68)
                m.rod((u-1.39,v,h+1),(u-.76,v,h+1),.88,'steel',36)
                run(m,[(u-1.07,v,h+1),(u-1.07,v,h+2.81)],.168)
                run(m,[(u-1.36,v,h+1),(u-2,v,h+1),(u-2,v,h)],.21)
                m.lamp(u+.35,v,h+3.34,123,'cool')
            run(m,[(u-1.07,12, h+2.81),(u-1.07,25.7,h+2.81),(u-1.07,25.7,h)],.238,'steel')
    m.group('Pump hall / eaves and drainage')
    # Continuous elevation falls west, into gutter above the yard.
    slope=.19
    def z(x):return 9.25+(x-6.3)*slope
    angle=-math.atan(slope)
    for j in range(35):
        y=11.85+j*.45
        m.rot(11.2,y,z(11.2),10.97,.465,.135,m.vary('navy'),(0,angle,0))
        m.rot(11.2,y-.211,z(11.2)+.12,10.97,.06,.129,'china',(0,angle,0))
    for u in (6.3,16.1):
        m.box(u,19.5,8.87,.23,15.19,z(u)-8.87,'navy')
    for v in (12.,27.):
        for j in range(49):
            u=6.4+j*.2
            m.box(u,v,8.87,.201,.22,z(u)-8.87,'china' if j%3==0 else 'navy')
        m.rot(11.2,v+(-.39 if v==12 else .39),z(11.2),11,.095,.32,'steel',(0,angle,0))
    for v in (14.,19.5,25.):
        m.rot(11.2,v,z(11.2)+.18,1.81,1.75,.13,'brushed',(0,angle,0))
        m.box(11.2,v,z(11.2),1.45,1.47,1.06,'gun')
        for i in range(4):m.box(11.2,v,z(11.2)+.6+.15*i,1.67,1.7,.056,'galv')
    m.box(5.79,19.5,8.95,.36,15.66,.065,'steel')
    for u in (5.63,5.95):m.box(u,19.5,9,.042,15.68,.16,'galv')
    for v in (12.27,26.72):
        run(m,[(5.78,v,9.03),(5.78,v,.48),(5.36,v,.48),(5.36,v,.12)],.087,'galv')
        for h in (.55,4.51,8.65):m.box(5.96,v,h,.42,.112,.093,'gun')
    m.group('Pump hall / access')
    for i in range(3):
        m.box(16.43+.28*i,25.28,.11,.28,1.66,.49*(3-i)/3,'steel')
    deck(m,16.24,18.07,24.3,26.41,4.98,'br')
    for u in (16.5,17.91):m.box(u,26.22,.11,.12,.12,4.74,'gun')
    for u in (16.52,17.96):
        m.beam((u,17,.12),(u,24.4,4.82),.123,.19,'steel')
        rail(m,(u,17,.27),(u,24.3,4.98))
        m.box(u,24.21,.11,.13,.13,4.69,'gun')
    for i in range(26):
        m.box(17.24,17.14+i*7.3/26,.11+4.87*(i+1)/26-.075,1.53,.296,.075,'galv')


def receivers(m,advanced=False):
    # Condensate header enters from the west, individual drops to the three receivers.
    m.group('Condensate header')
    bend=-13.69 if advanced else -10.65
    if advanced:trestle(m,-8.82,bend,2.77,1.08)
    run(m,[(-12.92,-8,3.1),(-12.92,bend,3.1),(-3.5,bend,3.1),
           (-3.5,bend,8.23),(-3.5,6,8.23)],.325)
    for y in (-10.2,-4.,2.,5.75):trestle(m,-3.5,y,7.9,1.08)
    for i,y in enumerate((-7.,-.5,6.)):
        m.group('Recovered solvent / receiver %d'%(i+1))
        drum(m,3.54,y,3.46,2.51,10.16,'tank')
        for s in SIDES:
            x=3.54+5.04*s
            m.rod((x-.22,y,3.46),(x+.22,y,3.46),2.585,'navy',64)
            for j in range(32):
                a=tau*j/32
                m.rod((x+.21*s,y+2.53*cos(a),3.46+2.53*sin(a)),
                      (x+.31*s,y+2.53*cos(a),3.46+2.53*sin(a)),.043,'steel',6)
        for j in range(1,8):
            m.ring(-1.54+j*1.27,y,3.46,2.516,.021,'silver','X',48)
        run(m,[(-3.5,y,8.23),(1.26,y,8.23),(1.26,y,5.83)],.28)
        collar(m,1.26,y,6.35,.43,'navy',.21,14)
        m.cyl(4.1,y,5.88,.53,.53,'brushed',36)
        collar(m,4.1,y,6.38,.635,'navy',.112,14)
        m.cyl(4.1,y,6.44,.55,.067,'brushed',40)
        # Grating beside the inspection lid. Access from service gap.
        deck(m,2.61,5.62,y+.71,y+2.61,6.13,'flr')
        rail(m,(2.61,y+2.61,6.13),(3.58,y+2.61,6.13))
        rail(m,(4.62,y+2.61,6.13),(5.62,y+2.61,6.13))
        for u in (2.87,5.37):
            m.beam((u,y+2,4.5),(u,y+2.48,6.06),.129,.128,'gun')
        ladder(m,4.1,y+2.68,.11,6.96)
        run(m,[(9.91,y,3.46),(10.84,y,3.46),(10.84,y,1.68)],.328,'brushed')
        union(m,(10.26,y,3.46),(1,0,0),.301,12)
    run(m,[(10.84,-7,1.68),(10.84,6,1.68)],.354)
    for y in (-6.6,-.5,5.67):m.box(10.84,y,.11,.466,.34,1.23,'graphite')


def transfer(m,service_lines=None):
    station(m,False,exposed=True)
    m.group('Delivery pumps / pressure manifold')
    for i,v in enumerate((-4.5,-1.5,1.5,4.5)):
        plinth(m,13.55,v,3.62,1.94)
        drive(m,14.1,v,1.32,'navy',1.91,.671)
        for s in SIDES:m.box(14.1,v+.38*s,.49,1.57,.26,.47,'gun')
        m.rod((12.01,v,1.32),(12.84,v,1.32),.773,'navy',32)
        m.rod((11.99,v,1.32),(12.14,v,1.32),.81,'brushed',32)
        m.box(12.42,v,.49,.8,.82,.39,'gun')
        run(m,[(10.84,v,1.68),(11.58,v,1.68),(11.58,v,1.32),(12.14,v,1.32)],.193)
        run(m,[(12.42,v,1.32),(12.42,v,2.86)],.2)
        tee(m,12.42,v,2.35,.216)
        m.group('Pump coupling %d'%i,(12.97,v,1.32))
        for j in range(8):
            a=tau*j/8
            m.rod((12.8,v+.285*cos(a),1.32+.285*sin(a)),(13.18,v+.285*cos(a),1.32+.285*sin(a)),.05,'steel')
        m.group('Delivery pumps / pressure manifold')
    run(m,[(12.42,-9.25,2.86),(12.42,9.25,2.86)],.265,'steel')
    (service_lines or filter_skids)(m)
    m.group('Safety lanes')
    for u in (-19.36,19.25):
        for v in (-14.46,14.46):m.box(u,v,.115,.085,21.95,.009,'ochre')
    for v in (-28.96,29.2):
        m.box(0,v,.115,34.7,.09,.008,'ochre')
    for u in (16.47,9.79):
        for v in (-7.64,7.64):m.box(u,v,.112,.079,6.77,.011,'ochre')


def filter_skids(m):
    for s in SIDES:
        v=9.25*s
        for u in (11.7,14.65):
            vessel(m,u,v,.11,1.03,4.28,'jacket','navy')
            run(m,[(u,v,4.34),(u,v,5.28),(u,v-1.49*s,5.28),(u,v-1.49*s,2.86),(u,v,2.86)],.166)
            collar(m,u,v,4.76,.24,'navy',.17,8)
        run(m,[(11.7,v,2.86),(14.65,v,2.86)],.18)
        run(m,[(14.65,s*7.76,5.28),(11.7,s*7.76,5.28)],.148)
        for j in (1,2):
            x=13.54 if j==1 else 16.08
            y=s*j*1.057
            stop=s*(7.04 if j==1 else 10.84)
            # Inner pair serves the filter skids. Outer pair serves the stripper and pump hall.
            if j==1:tail=[(x,stop,5.28),(11.7,stop,5.28),(11.7,s*7.76,5.28)]
            elif s==1:tail=[(12.56,stop,3.55),(12.56,12,3.42)]
            else:tail=[(7.7,stop,3.55),(7.7,-17.2,3.55),(7.7,-17.2,8.85),(-3,-17.2,8.85)]
            run(m,[(16.25,y,3.55),(x,y,3.55),(x,stop,3.55)]+tail,.167,'inox')
        trestle(m,14.8,6.05*s,3.383,3.05)
    run(m,[(16.25,0,3.55),(12.42,0,3.55),(12.42,0,2.86)],.167)
    trestle(m,7.7,-13.9,3.383,1.16)
    trestle(m,11.2,-10.84,3.383,1.16)
    for u in (1.73,7.7):
        m.box(u,-16.83,.11,.208,.21,8.49,'gun')
        m.box(u,-17.12,8.58,.383,1.14,.11,'steel')
    # Two independent return risers on the south pump-room wall.
    for u,h in ((8.26,3.42),(8.26,7.8),(12.56,7.8)):
        v=11.37 if h<4 else 10.85
        run(m,[(u,12,h),(u,v,h),(u,v,.11)],.168)
        collar(m,u,v,.44,.28,'gun',.21,8)


def recovery_palette():
    palette.update(navy='2D3F51',china='3B5063',peacock='364D62',duck='526C81',mill='354A5D',
                   hatAmber='FFB120',hatIvory='F7EFDA',capBlue='19549A',bottleAqua='65C9CD',
                   liner='507986',resinMilk='F2EDDC',resinHoney='DC9442',tank='E0DCCD')


def build_bay(m):
    recovery_palette()
    floor(m,False)
    stripper(m)
    gallery(m)
    reboiler(m)
    receivers(m)
    pump_hall(m)
    transfer(m)
    yard_stock(m)
