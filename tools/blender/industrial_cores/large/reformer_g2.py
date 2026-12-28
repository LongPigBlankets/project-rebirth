"""G2 reforming train. North furnace and swing beds, south H2 compression."""
from steam_g2 import *
from oil_distillation import walk,jacket,crown,skirt

# The two compressor stages share one double-ended motor.
Y=-16.85
Z=3.13
BEDS=(3.6,8.,12.4,16.8)
ROWS=(11.6,22.6)
SHIFT=[(-13.2,1.,4.,12.55),(-5.,-6.,3.16,9.57)]

def stacks(m,x):
    for u in (x-3.36,x,x+3.36):
        m.cyl(u,21.53,22.99,1.54,.49,'gun',56)
        collar(m,u,21.53,23.34,1.57,'bright316',.16,16)
        m.cyl(u,21.53,23.5,1.28,.92,'brushed',64,1.03)
        m.cyl(u,21.53,24.41,1.03,11.65,'stageBlue',64)
        for z in (24.43,27.28,30.13,32.98,35.82):
            m.cyl(u,21.53,z,1.082,.14,'inox',64)
            m.cyl(u,21.53,z+.14,1.10,.065,'bright316',64)
        m.cyl(u,21.53,36.04,1.04,.49,'gun',64)
        m.cyl(u,21.53,36.51,1.08,.08,'bright316',64)
        m.cyl(u,21.53,36.583,.959,.014,'black',64)
    for d in SIDES:
        u=x+7.42*d
        for v in (16.5,21.9,27.1):
            m.box(u,v,.35,.28,.32,15.29,'stageBlue')
        for h in (1,8.18):
            for v in (16.5,21.9):
                m.beam((u,v,h),(u,v+5.2,h+6.85),.21,.22,'fuelblue')
                m.beam((u,v+5.2,h),(u,v,h+6.85),.21,.22,'stageBlue')

def heater(m):
    fireboxes(m,(-10.,),stacks)
    m.group('Radiant tubes')
    for h in (6.9,15.56):
        run(m,[(-15.6,12.25,h),(-4.4,12.25,h)],.46,'brushed')
        for x in (-15.5,-4.5):union(m,(x,12.25,h),(1,0,0),.42,16)
    for i in range(8):
        u=-14.9+i*1.4
        run(m,[(u,15.58,16.96),(u,12.25,16.96),(u,12.25,15.56)],.298,'bright316')
        union(m,(u,14.81,16.96),(0,1,0),.31,12)
        for d in SIDES:
            x=u+.33*d
            m.cyl(x,12.25,6.92,.196,8.66,'bright316',28)
            for h in (7.39,14.9):collar(m,x,12.25,h,.233,'steel',.15,6)
    for x in (-15.,-10.,-5.):
        m.beam((x,12.25,6.31),(x,15.6,6.31),.18,.33,'steel')
        m.beam((x,12.25,6.27),(x,14.05,5.53),.15,.21,'gun')
    deck(m,-15.96,-4.04,10.86,11.96,10.78,'flr')
    for x in (-15.8,-4.2):
        m.beam((x,11,10.64),(x,15.46,10.64),.16,.21,'steel')
        m.beam((x,11,10.64),(x,15.08,7.56),.186,.21,'gun')
    cage(m,-4.48,11.14,.11,10.78)

def shifts(m):
    for i,(x,y,r,z) in enumerate(SHIFT):
        m.group('Shift '+str(i))
        skirt(m,x,y,r,3.22)
        jacket(m,x,y,r,3.22,z,'jacket',[4.24,z-1.17],'mist')
        crown(m,x,y,r,z,1.89)
        for h in (3.21,4.63,z-1.65,z-.22):
            collar(m,x,y,h,r+.15,'copper',.17,36)
        for j in range(8):
            a=tau*(j+.5)/8
            u,v=x+r*cos(a),y+r*sin(a)
            m.box(u,v,.18,.26,.29,5.2,'cokeShell')
            m.box(u,v,.11,.72,.72,.55,'concrete')
            m.beam((u,v,2.87),(u+.71*cos(a),v+.71*sin(a),4.62),.17,.15,'copper')
        walk(m,x,y,r,z,ladder=True)
        cage(m,x,y-r-1.31,.11,z)
        for h in (2,5,8,11):
            if h<z:m.box(x,y-r-.64,h,.12,1.46,.12,'gun')
        for a in (-.6,-2.46):
            u,v=x+(r+.34)*cos(a),y+(r+.34)*sin(a)
            run(m,[(x+.87*r*cos(a),y+.87*r*sin(a),z-2.3),(u,v,z-2.3),(u,v,4.2),(x+.87*r*cos(a),y+.87*r*sin(a),4.2)],.122,'brushed')
            dial(m,u,v-.12,5.76,.21)
    m.group('Convection outlet')
    run(m,[(-13.2,12.25,6.9),(-13.2,8.,6.9),(-13.2,8.,16.46),(-13.2,1.,16.46),(-13.2,1.,14.74)],.4,'bright316')
    trestle(m,-13.2,6.9,16.06,2.2)
    m.group('Shift crossover')
    run(m,[(-9.55,1,6.16),(-5.,1,6.16),(-5.,1,13.46),(-5.,-6.,13.46),(-5.,-6.,11.8)],.342,'brushed')
    trestle(m,-5.,-.78,13.12,1.67)

def adsorption(m):
    m.group('Swing bed staging')
    for y in ROWS:
        frame(m,1.58,18.79,y-2.71,y+2.71,[4.24],ends=(),back=False)
        deck(m,1.53,18.83,y-3.12,y+3.12,4.25,'flrb')
        for x in BEDS:
            for d in SIDES:
                m.box(x+d*1.43,y,.12,.24,.22,4.,'graphite')
                m.box(x+d*1.43,y,.12,.56,.56,.41,'concrete')
                m.box(x+d*1.43,y,3.82,.2,6.17,.36,'steel')
        for x in (1.58,18.79):
            for d in SIDES:
                m.beam((x,y+2.71*d,2.98),(x,y+1.4*d,4.06),.16,.16,'steel')
    deck(m,9.41,10.66,14.7,19.5,4.25,'lr')
    cage(m,1.38,10.49,.11,4.25)
    # Separate common feed, tail gas and product collectors.
    for i,y in enumerate(ROWS):
        for j,x in enumerate(BEDS):
            m.group('Bed %d %d'%(i,j))
            m.cyl(x,y,4.12,1.19,1.13,'gun',48)
            collar(m,x,y,4.32,1.34,'brushed',.152,16)
            jacket(m,x,y,1.3,5.19,19.62,'bright316',[12.08,18.66],'stageBlue')
            crown(m,x,y,1.3,19.62,1.03)
            m.rod((x,y-1.17,6.72),(x,y-1.56,6.72),.55,'brushed',32)
            union(m,(x,y-1.56,6.72),(0,1,0),.56,12)
            m.cyl(x,y,21.16,.24,.97,'brushed')
            for d in SIDES:
                h=2.57 if d==-1 else 1.31
                run(m,[(x+d*.47,y,4.41),(x+d*.47,y,h),(x+d*.47,y+d*2.05,h)],.186,'brushed')
                valve(m,x+d*.47,y+d*1.33,h,.164)
        for name,d,h in [('Feed rail',-1,2.57),('Tail rail',1,1.31),('Clean rail',0,22.12)]:
            m.group(name)
            run(m,[(.28 if d else 3.6,y+d*2.05,h),(17.4,y+d*2.05,h)],.257,'brushed')
            if not d:
                for x in (5.8,14.6):
                    for z in (4.25,10,16):
                        m.box(x,y,z,.161,.187,5.628 if z==16 else 6.,'gun')
                    m.box(x,y,21.62,.75,.53,.25,'steel')
    m.group('Clean rail')
    run(m,[(17.4,11.6,22.12),(18.42,11.6,22.12),(18.42,22.6,22.12),(17.4,22.6,22.12)],.257,'brushed')
    trestle(m,18.42,17,21.86,1.38)
    m.group('Feed rail')
    run(m,[(.28,20.55,2.57),(.28,-6,2.57),(.28,-6,6.31),(-2.02,-6,6.31)],.26,'brushed')
    m.group('Tail rail')
    run(m,[(.28,24.65,1.31),(.28,0,1.31)],.25,'brushed')
    for y in (6.4,16.28,23.6):
        trestle(m,.28,y,1.06,1.45)
        if y<21:m.box(.28,y,2.13,1.69,.19,.18,'steel')
    m.group('Suction main')
    run(m,[(5.8,11.6,22.12),(5.8,6.46,22.12),(5.8,6.46,9.56),(5.8,-12.35,9.56),(-13.06,-12.35,9.56),(-13.06,Y,9.56),(-13.06,Y,4.28)],.319,'bright316')
    for y,h in ((8.1,21.8),(4.,9.24),(-5.2,9.24),(-11.,9.24)):
        trestle(m,5.8,y,h)
    for x in (-12.01,-6.,1.52):
        m.box(x,-12.35,.11,.24,.27,8.88,'gun')
        m.box(x,-12.35,8.98,.49,1.35,.26,'steel')

def compression(m):
    m.group('Foundation')
    plinth(m,0,Y,33.82,6.18)
    casing(m,0,Y,.49,33.45,5.72,.38,.28,'graphite')
    deck(m,-16.5,3.15,-14.12,-12.91,1.05,'br')
    deck(m,4.44,16.5,-14.12,-12.91,1.05,'bl')
    for u in range(-16,17,4):
        if u==4:u=5
        m.box(u,-13.48,.11,.26,.85,.81,'gun')
    for d in SIDES:
        for j in range(5):
            m.box(d*(16.63+j*.29),-13.5,.11,.304,1.14,.94-j*.184,'steel')
            m.box(d*(16.73+j*.29),-13.5,1.046-j*.184,.098,1.14,.031,'yellow')
    m.group('Motor')
    drive(m,0,Y,Z,'blueDrive',5.34,1.83)
    for x in (-2.22,2.22):
        casing(m,x,Y,.86,.83,3.86,.74,.12,'fuelblue')
        m.box(x,Y,1.48,.69,2.87,.88,'blueDrive')
    casing(m,0,Y,4.77,2.51,1.9,.64,.21,'stageBlue')
    casing(m,0,Y,5.39,2.64,2.01,.15,.21,'brushed')
    for sign,name in [(-1,'LP'),(1,'HP')]:
        m.group(name)
        def bar(a,b,r,k):m.rod((sign*a,Y,Z),(sign*b,Y,Z),r,k,56)
        for i,(a,b,r) in enumerate([(4.79,5.87,.89),(5.87,7.52,1.38),(7.52,9.48,1.48),(9.48,12.,1.66),(12.,14.,1.51),(14.,15.52,1.37),(15.52,16.3,.861)]):
            if sign==1:r*=.91
            bar(a,b,r,'stageBlue')
            for x in (a+.09,b-.09):
                bar(x-.09,x+.09,r+.113,'fuelblue')
                m.ring(sign*x,Y,Z,r+.115,.053,'brushed','X',48)
                for j in range(20):
                    t=tau*j/20
                    v,h=Y+(r+.04)*cos(t),Z+(r+.04)*sin(t)
                    m.rod((sign*x-.127,v,h),(sign*x+.127,v,h),.063,'bright316',6)
            x=(a+b)/2*sign
            if i in (1,3,5):
                casing(m,x,Y,.87,.74,3.07,.45,.11,'brushed')
                m.box(x,Y,1.31,.61,1.98,1.22,'stageBlue')
                dial(m,x,Y-r-.05,Z,.238)
        for x in (7.,13.06):
            m.cyl(x*sign,Y,Z+.91,.49,1.26,'blueDrive',40)
            collar(m,x*sign,Y,Z+1.97,.612,'brushed',.16,12)
        m.group('Guard '+name)
        for j in range(23):
            a=j*pi/22
            v,h=Y+1.29*cos(a),Z+1.29*sin(a)
            m.rod((sign*2.78,v,h),(sign*4.76,v,h),.044,'yellow',8)
        for x in (2.81,3.45,4.09,4.73):
            for j in range(16):
                a,b=j*pi/16,(j+1)*pi/16
                m.rod((sign*x,Y+1.29*cos(a),Z+1.29*sin(a)),(sign*x,Y+1.29*cos(b),Z+1.29*sin(b)),.058,'ochre',8)
            for d in SIDES:m.box(sign*x,Y+d*1.29,.85,.093,.105,Z-.85,'yellow')
        m.group('Compressor coupling '+name,(sign*3.77,Y,Z))
        bar(2.51,4.93,.518,'brushed')
        for x in (3.,4.54):bar(x-.14,x+.14,.967,'steel')
        for j in range(9):
            a=tau*j/9
            v,h=Y+.741*cos(a),Z+.741*sin(a)
            m.rod((sign*2.93,v,h),(sign*4.66,v,h),.168,'yellow' if j==0 else 'brass',12)
        m.group('Cooler '+name)
        x=sign*11.04
        plinth(m,x,-24.25,8.52,3.72)
        m.rod((x-4,-24.25,2.37),(x+4,-24.25,2.37),1.165,'bright316',56)
        for d in SIDES:
            u=x+3.79*d
            union(m,(u,-24.25,2.37),(1,0,0),1.11,20)
            m.box(x+2.73*d,-24.25,.49,.46,2.16,1.63,'fuelblue')
            m.ring(x+2.73*d,-24.25,2.37,1.168,.085,'steel','X',56)
        m.group('Discharge '+name)
        run(m,[(7*sign,Y,5.12),(7*sign,Y,6.55),(7*sign,-21.3,6.55),(9*sign,-21.3,6.55),(9*sign,-24.25,6.55),(9*sign,-24.25,3.33)],.31,'brushed')
        trestle(m,9*sign,-22.07,6.24,1.3)
    m.group('Interstage')
    run(m,[(-15.,-24.25,2.37),(-17.9,-24.25,2.37),(-17.9,-13,2.37),(-17.9,-13,7.8),(13.06,-13,7.8),(13.06,Y,7.8),(13.06,Y,5.12)],.29,'brushed')
    for x in (-16,-8,-2,3.33,10):
        m.box(x,-12.53,.11,.28,.24,7.2,'gun')
        m.box(x,-12.8,7.31,.4,1.11,.2,'steel')

def cooling(m):
    m.group('Air bank')
    frame(m,-5.64,5.64,-28.01,-20.44,[3.57],ends=(),back=False)
    for y in (-26.13,-22.29):
        for x in (-3.82,0,3.82):
            casing(m,x,y,3.31,3.79,3.79,.84,.24,'steel')
            casing(m,x,y,3.83,3.8,3.8,.18,.23,'stageBlue')
            fan(m,x,y,4.58)
            m.group('Air bank')
        run(m,[(-5.69,y,3.49),(5.69,y,3.49)],.211,'inox')
    for d in SIDES:
        x=5.69*d
        run(m,[(x,-26.13,3.49),(x,-22.29,3.49)],.23,'brushed')
        run(m,[(x,-24.25,3.49),(x,-24.25,2.37),(7.13*d,-24.25,2.37)],.224,'brushed')
    deck(m,-5.88,5.88,-29.36,-28.04,3.55,'flr')
    cage(m,5.95,-28.61,.11,3.55)

def services(m):
    station(m,False,exposed=True)
    routes=[
        [(13,-2.114,3.55),(13,-5,3.55),(17.9,-5,3.55),(17.9,-24.25,3.55),(17.9,-24.25,2.37),(14.91,-24.25,2.37)],
        [(9.14,-1.057,3.55),(9.14,-7.4,3.55),(3.77,-7.4,3.55),(3.77,-7.4,1.52),(3.77,-21.77,1.52),(3.77,-21.77,3.59)],
        [(2.,0,3.55),(2.,0,1.31),(.28,0,1.31)],
        [(3.1,1.057,3.55),(3.1,5.1,3.55),(-1.34,5.1,3.55),(-1.34,18.73,3.55),(-3.23,18.73,3.55)],
        [(7.66,2.114,3.55),(7.66,2.114,6.92),(-2.46,2.114,6.92),(-2.46,12.25,6.92),(-2.46,12.25,15.56),(-4.62,12.25,15.56)]]
    for i,path in enumerate(routes):
        m.group('Service line '+str(i))
        y=(i-2)*1.057
        run(m,[(16.34,y,3.55)]+path,.221,'bright316' if i%2 else 'brushed')
        valve(m,14.47,y,3.55,.19)
        union(m,(15.52,y,3.55),(1,0,0),.219,10)
    m.group('Service rack')
    for x in (13.38,10.87,6.67,3.8):trestle(m,x,0,3.33,5.7)
    for x,y,z in [(17.9,-8,3.55),(17.9,-15,3.55),(17.9,-21,3.55),(-1.34,9.,3.55),(-1.34,15.5,3.55),(-2.46,6.61,6.92),(-2.46,11,6.92),(9.14,-6,3.55)]:
        trestle(m,x,y,z-.22,1.24)
    for x in (1.26,5.39,7.66):
        m.box(x,2.7,.11,.18,.18,6.4,'gun')
        m.box(x,2.39,6.51,.25,1.24,.19,'steel')

def build_equipment(m):
    palette.update(bright316='CFD6DA',mist='E0E7E3',stageBlue='175995',blueDrive='2A699C',
                   panel='ABB4BA',lagging='D1D7D6',fuelblue='254762',jacket='E4DFD1')
    metals.update(('bright316','mist','blueDrive','stageBlue','panel','lagging'))
    heater(m)
    shifts(m)
    adsorption(m)
    compression(m)
    cooling(m)
    services(m)

def connections():
    yield 'G3 firebox 0','Radiant tubes'
    for row in range(2):
        for col in range(4):
            for header in ('Clean rail','Feed rail','Tail rail'):
                yield header,'Bed %d %d'%(row,col)
    for index,end in enumerate(('Cooler HP','Air bank','Tail rail','G3 firebox 0','Radiant tubes')):
        yield 'Service flange '+str(index),'Service line '+str(index)
        yield 'Service line '+str(index),end
    for stage in ('LP','HP'):
        yield stage,'Compressor coupling '+stage
        yield 'Motor','Compressor coupling '+stage
        yield 'Cooler '+stage,'Air bank'
    for chain in [('Radiant tubes','Convection outlet','Shift 0','Shift crossover','Shift 1','Feed rail'),
                  ('Clean rail','Suction main','LP','Discharge LP','Cooler LP','Interstage','HP','Discharge HP','Cooler HP')]:
        yield from zip(chain,chain[1:])
