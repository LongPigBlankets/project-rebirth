"""TL6 olefins yard. Right edge mates to the petrochemical plant."""
import gzip
from finishing_g2 import *
from oil_distillation import walk,skirt,jacket,crown
from coker_g2 import flight,firebox_finishes as heater_finishes
from equipment import fan

HOT=1.25
FRONT=1.50
BOXES=(-9.,9.)
COLUMNS=[(-14.7,2.4,2.67,26.4),(-8.2,-2.6,2.32,20.7),(-2.,-7.05,1.94,14.9)]
CY=-24.51
CZ=3.44
YARD_BLUE='stageBlue'
STACK='turquoise'

def finishes():
    heater_finishes()
    finish_panels()

def radiant_shell(m,raw,name,transform,burners='Burner ports',glow='hearth'):
    for material,(pts,faces) in raw['groups'].items():
        if material.startswith('Salvage_') and material!='Salvage_Black':continue
        m.group(burners if material=='Advanced_Melt' else name)
        cache={}
        seen=set()
        for a,b,c,col in faces:
            idx=(a,b,c)
            if max(pts[n][1] for n in idx)>20.65:continue
            sig=tuple(sorted(idx))
            if len(set(idx))<3 or sig in seen:continue
            seen.add(sig)
            for n in idx:
                if n not in cache:
                    u,v,h=pts[n]
                    cache[n]=len(m.m.vertices)
                    m.m.vertices.append(transform(u,v,h))
            k=('RFS' if material=='Advanced_Stainless' else 'RFE')+col
            if material=='Advanced_Melt':k=glow
            elif material=='Salvage_Black':k='black'
            elif k not in palette:
                palette[k]=col
                metals.add(k)
            m.m.face(tuple(cache[n] for n in idx),k)

def fireboxes(m,boxes=BOXES,stack_builder=None):
    # Keep the G3 casing, refractory, doors, seams, louvres and lit inspection slots.
    # The rear standalone exhaust tower is replaced by two roof breechings per cell.
    raw=json.loads(gzip.decompress((ROOT/'art_source/industrial_cores/large/oil_bays/coker-g2/reformer_firebox.json.gz').read_bytes()))
    for i,x in enumerate(boxes):
        name='G3 firebox '+str(i)
        m.group(name)
        casing(m,x,21.7,.11,15.55,13.56,.38,.41,'concrete')
        radiant_shell(m,raw,name,lambda u,v,h:(x+(u-6.2)*1.46,15.23+(v-4.6)*.8,.26+h*HOT))
        m.group(name)
        # Insulated outlet plenum, closed at the removed rear duct.
        casing(m,x,27.92,.44,11.92,.57,14.96,.26,'cutRed')
        for z in (4.82,14.72):m.box(x,28.23,z,12.11,.141,.22,'steel')
        for a in range(-3,4):m.box(x+a*1.77,28.22,4.9,.071,.1,9.9,'brushed')
        casing(m,x,27.99,.47,11.85,.87,4.02,.19,'concrete')
        for d in SIDES:
            casing(m,x+d*3.74,28.32,7.01,2.25,.22,2.49,.1,'gun')
            for a in range(11):m.box(x+d*3.74,28.47,7.17+.206*a,2.17,.17,.063,'brushed')
        # Two access runs with a landing at the change of roof pitch.
        deck(m,x+5.18,x+7.96,20.28,21.63,15.57,'fb')
        cage(m,x+8.03,20.91,.11,15.57)
        cage(m,x+5.36,20.91,15.57,19.72)
        for z in (2.08,5.74,9.21,12.26,15.41):
            m.box(x+7.59,20.91,z,1.14,.227,.17,'steel')
        for y in (20.46,21.48):m.beam((x+7.91,y,15.41),(x+7.19,y,13.16),.17,.19,'steel')
        casing(m,x,21.53,22.58,10.05,9.25,.49,.44,'brushed')
        # Carry both breechings over the original louvred cap on a curb.
        for d in SIDES:
            m.box(x,21.53+d*3.34,22.38,9.41,.21,.28,'gun')
            m.rot(x,21.53+d*4.61,21.19,8.43,.11,2.71,'gun',(d*.22,0,0))
            for j in range(27):
                a=x+(j-13)*.306
                m.beam((a,21.53+d*4.59,22.52),(a,21.53+d*5.19,19.89),.183,.18,'steel')
            m.box(x,21.53+d*5.03,19.8,8.69,.175,.18,'bright316')
            m.box(x+4.42*d,21.53,22.35,.21,6.84,.39,'steel')
            for b in (18.5,21.53,24.56):
                m.beam((x+4.57*d,b,22.61),(x+3.59*d,b,20.09),.18,.249,'gun')
        deck(m,x-5.57,x+5.57,16.54,17.58,19.66,'flr')
        for a in (-5.24,-2.5,0,2.5,5.24):
            m.beam((x+a,16.57,19.58),(x+a,17.88,17.59),.151,.156,'steel')
        (stack_builder or cracker_stacks)(m,x)
        # Operator access to doors and actuator cabinets.
        deck(m,x-7.19,x+7.19,13.73,15.21,5.48,'lr')
        rail(m,(x-7.19,13.73,5.48),(x+6.11,13.73,5.48))
        for u in (-6,-3,0,3,6):
            m.beam((x+u,13.78,5.29),(x+u,15.44,3.58),.137,.156,'gun')
        cage(m,x+6.64,13.59,.11,5.48)
        for h in (5.09,10.06,14.54):
            m.box(x+7.34,16.37,h,.17,1.95,.16,'steel')
        # Existing lateral maintenance nozzle ends at a bolted blind.
        u=x+7.18
        m.rod((u,17.15,9.51),(u+.49,17.15,9.51),1.04,'steel',36)
        union(m,(u+.48,17.15,9.51),(1,0,0),.79,16)

def cracker_stacks(m,x):
    for u in (x-2.68,x+2.68):
        m.cyl(u,21.53,23.02,2.18,.47,'steel',64)
        m.cyl(u,21.53,23.46,1.98,1.32,'bright316',64,1.6)
        m.cyl(u,21.53,24.77,1.6,12.77,'bright316',80)
        m.cyl(u,21.53,32.94,1.615,2.46,STACK,80)
        for z in (24.76,27.52,30.28,32.89,35.39,37.37):
            m.cyl(u,21.53,z,1.65,.122,'steel',80)
            m.cyl(u,21.53,z+.12,1.672,.045,'inox',80)
        m.cyl(u,21.53,37.528,1.52,.03,'graphite',64)
        for a in range(-7,8):
            w=sqrt(1.49**2-(a*.2)**2)
            m.rod((u+.2*a,21.53-w,37.57),(u+.2*a,21.53+w,37.57),.029,'steel',8)
        collar(m,u,21.53,23.22,2.22,'brushed',.13,24)

def tles(m):
    for i,x in enumerate(BOXES):
        u=x-3.56
        v=10.08
        m.group('Coils '+str(i))
        # Six separate swept takeoffs per firebox share only their collection header.
        for j in range(6):
            a=x-5.36+j*1.83
            run(m,[(a,15.63,14.38),(a,12.49,14.38),(a,12.49,11.17)],.456,'bright316')
            collar(m,a,12.49,12.28,.56,'steel',.18,14)
            union(m,(a,14.94,14.38),(0,1,0),.42,12)
        run(m,[(x-5.82,12.49,11.2),(x+4.24,12.49,11.2)],.63,'inox')
        run(m,[(u+.91,12.49,11.2),(u+.91,12.49,16.53),(u+.91,v,16.53),(u,v,16.53),(u,v,14.8)],.44,'brushed')
        for a in (x-5.81,x+4.19):
            m.box(a,13.77,10.31,.26,3.42,.31,'gun')
            m.beam((a,12.43,10.27),(a,15.47,7.32),.173,.176,'steel')
        m.group('Quench '+str(i))
        m.cyl(u,v,7.47,.5,1.45,'brushed',40,1.42)
        m.cyl(u,v,8.91,1.42,4.81,'steel',64)
        m.cyl(u,v,13.72,1.42,1.27,'bright316',48,.56)
        for j in range(36):
            t=tau*j/36
            m.cyl(u+1.41*cos(t),v+1.41*sin(t),8.96,.069,4.69,'bright316',10)
        for h in (8.92,9.45,13.1,13.54):collar(m,u,v,h,1.56,'brushed',.17,18)
        for h in (8.13,14.54):collar(m,u,v,h,1.04,'gun',.119,14)
        m.group('Steam drum '+str(i))
        drum(m,x+2.26,v,10.5,1.59,6.14,'bright316',feet=False)
        for a in (x+.22,x+4.3):
            m.box(a,v,8.37,.43,2.64,1.24,'steel')
            m.box(a,v,8.23,.62,3.23,.32,'gun')
            m.cyl(a,v,12.03,.203,.49,'gun')
            dial(m,a,v-.136,12.59,.216)
        m.group('Steam loop '+str(i))
        run(m,[(u,8.9,12.83),(u,7.69,12.83),(x+.97,7.69,12.83),(x+.97,v,12.83),(x+.97,v,11.87)],.24,'brushed')
        run(m,[(u+.99,v,9.82),(x-.42,v,9.82)],.237,'steel')
        valve(m,u+2.03,v,9.82)
        m.group('Quench staging '+str(i))
        frame(m,x-5.52,x+5.69,7.56,12.21,[4.09,8.26],ends=(0,),back=False)
        deck(m,x-5.76,x+5.98,6.58,7.93,8.29,'lr')
        rail(m,(x-5.76,6.58,8.29),(x+4.39,6.58,8.29))
        rail(m,(x+5.46,6.58,8.29),(x+5.98,6.58,8.29))
        for a in (-5.36,.1,5.41):
            m.beam((x+a,6.65,8.14),(x+a,7.61,6.96),.129,.163,'steel')
        deck(m,x-.38,x+5.97,7.93,12.21,8.29,'br')
        for a in (x-5.33,x-2.,x+.19,x+4.46):
            m.box(a,9.51,7.97,.24,5.99,.261,'gun')
        for a in (u-1.26,u+1.26):m.box(a,v,8.27,.29,.51,1.16,'gun')
        cage(m,x+4.92,6.46,.11,8.29)
        m.group('Quench leg '+str(i))
        run(m,[(u,v,7.68),(u,v,5.78),(u,5.56,5.78)],.39,'inox')


def separation(m):
    for i,(x,y,r,h) in enumerate(COLUMNS):
        m.group('Fractionator '+str(i))
        skirt(m,x,y,r,2.98)
        jacket(m,x,y,r,2.98,h,'jacket',[h-.72],STACK)
        crown(m,x,y,r,h,1.44)
        for j in range(4-i):
            z=h-1.32-5.86*j
            walk(m,x,y,r,z,ladder=True)
            manway(m,x+r*.32,y+.14,z+1.34,r,.29)
            m.box(x,y-r-.643,z-.87,.153,1.43,.136,'gun')
        cage(m,x,y-r-1.26,.11,h-1.32)
        for j in range(4-i):
            z=h-1.32-5.86*j
            u=x-r-.46
            run(m,[(x-r+.14,y,z-1.37),(u,y,z-1.37),(u,y,z-3.74),(x-r+.14,y,z-3.74)],.119,'brushed')
    m.group('Hot header')
    run(m,[(-14.7,4.81,5.78),(-14.7,5.56,5.78),(5.75,5.56,5.78)],.424,'steel')
    for a in (-10.36,-3.19,2.07):trestle(m,a,5.56,5.36,1.17)
    for i,(x,y,r,h) in enumerate(COLUMNS[:2]):
        m.group('Side draw '+str(i))
        u,v,q,_=COLUMNS[i+1]
        run(m,[(x,y,h+1.91),(x,y,h+4.36),(u,y,h+4.36),(u,y,h-8.07),(u,v+q-.21,h-8.07)],.382,'bright316')
        union(m,((x+u)*.5,y,h+4.36),(1,0,0),.39,14)
        for z in (h-4.21,h-.18,h+3.7):
            collar(m,u,y,z,.46,'steel')
        frame(m,u-.81,u+.81,y-.71,y+.71,[5.4,10.7,h-7.89,h-.27,h+3.62],ends=(0,1),back=False)
        for z in (h-.24,h+3.63):m.box(u,y,z,1.79,.161,.175,'gun')
    m.group('Suction drop')
    run(m,[(-2.,-7.05,16.81),(-2.,-7.05,19.34),(-5.12,-7.05,19.34),(-5.12,-7.05,6.97),
           (-5.12,-12.09,6.97),(-15.29,-12.09,6.97),(-15.29,-15.51,6.97),(-15.29,-15.51,4.14)],.345,'inox')
    for z in (8.43,13.12,17.47):
        m.box(-3.98,-7.05,z,2.61,.184,.194,'steel')
        collar(m,-5.12,-7.05,z,.45,'gun')
    for a in (-6.32,-13.56):trestle(m,a,-12.09,6.63,1.25)
    for i,x in enumerate((-12.74,-2.14)):
        m.group('Intercooler '+str(i))
        drum(m,x,-15.51,3.47,1.49,8.12,'bright316')
        for a in (x-3.98,x+3.98):
            union(m,(a,-15.51,3.47),(1,0,0),1.025,24)
        for a in (x-2,x+2):
            m.cyl(a,-15.51,4.88,.184,.4,'steel')
            dial(m,a,-15.71,5.4,.204)
            m.box(a,-16.94,3.18,.64,.105,.47,'steel')
    m.group('Compressor inlet')
    run(m,[(-10.03,-15.51,4.73),(-10.03,-15.51,7.55),(-10.03,-20.04,7.55),
           (-15.66,-20.04,7.55),(-15.66,CY,7.55),(-15.66,CY,5.1)],.43,'bright316')
    for a in (-11.48,-14.21):trestle(m,a,-20.04,7.14,1.31)
    m.group('Compressor discharge')
    run(m,[(-5.47,CY,4.93),(-5.47,CY,7.02),(-5.47,-15.51,7.02),(-5.47,-15.51,4.73)],.368,'inox')
    trestle(m,-5.47,-19.61,6.66,1.24)
    for a,h in ((-15.66,6.01),(-5.47,5.83)):
        m.group('Compressor inlet' if a<-10 else 'Compressor discharge')
        union(m,(a,CY,h),(0,0,1),.443,14)

def machine(m):
    # Dimensions in the unscaled assembly frame. Scale the barrel, coupling
    # guard and motor from the same shaft centre, preserving bearing alignment.
    m.group('Machine foundation')
    plinth(m,-7.83,CY,22.57,6.33)
    casing(m,-7.83,CY,.49,22.22,6.04,.44,.35,'graphite')
    for j in range(18):
        for s in SIDES:
            m.cyl(-18.44+j*1.25,CY+s*2.83,.921,.098,.111,'galv',6)
    def x(a):return -2.59+FRONT*a
    m.group('Blue compressor')
    for i,(a,b,r) in enumerate([(-10.23,-9.44,.73),(-9.44,-8.23,1.27),(-8.23,-6.22,1.4),(-6.22,-5.12,1.18),(-5.12,-3.44,1.28),(-3.44,-1.32,1.17),(-1.32,-.61,.89)]):
        r*=FRONT
        a,b=x(a),x(b)
        m.rod((a,CY,CZ),(b,CY,CZ),r,YARD_BLUE,64)
        for u in (a+.085,b-.085):
            m.rod((u-.084,CY,CZ),(u+.084,CY,CZ),r+.11,'fuelblue',64)
            m.ring(u,CY,CZ,r+.11,.043,'brushed','X',64)
            for j in range(20):
                t=tau*j/20
                v,h=CY+(r+.06)*cos(t),CZ+(r+.06)*sin(t)
                m.rod((u-.153,v,h),(u+.153,v,h),.079,'bright316',6)
        u=(a+b)*.5
        if i in (1,2,4,5,6):
            m.box(u,CY,.92,.73,2.66,1.84,'fuelblue',.061)
            for s in SIDES:
                m.box(u,CY+s*1.29,.95,.91,.5,.19,'brushed')
                m.beam((u,CY+s*1.43,1.09),(u,CY+s*(r*.75),CZ-.36),.219,.22,YARD_BLUE)
        if i in (2,4):
            m.rod((u,CY-r+.12,CZ),(u,CY-r-.32,CZ),.275,'brushed',32)
            dial(m,u,CY-r-.34,CZ,.27)
    m.rod((x(-10.57),CY,CZ),(x(-10.1),CY,CZ),.87,'steel',48)
    m.rod((x(-10.64),CY,CZ),(x(-10.56),CY,CZ),.74,'bright316',48)
    for u in (-15.66,-5.47):
        m.cyl(u,CY,CZ+.88,.66,1.37,YARD_BLUE,40)
        collar(m,u,CY,CZ+2.13,.83,'steel',.162,12)
    for u in (-12.68,-9.04):
        run(m,[(u,CY,CZ+1.42),(u,CY,6.35),(u,CY-2.68,6.35),(u,CY-2.68,2.12)],.154,'bright316')
        valve(m,u,CY,5.73)
    run(m,[(-12.68,CY-2.68,2.12),(-9.04,CY-2.68,2.12)],.177,'steel')
    # Remote pressure station outside the rotating envelope.
    m.box(-7.71,CY-2.73,.93,.17,.18,1.44,'steel')
    casing(m,-7.71,CY-2.73,2.37,1.24,.39,1.18,.113,'mist')
    m.box(-7.71,CY-2.938,2.89,.88,.063,.4,'gun')
    for j in range(4):m.rod((-8.09+j*.25,CY-2.9,2.62),(-8.09+j*.25,CY-3.02,2.62),.061,'railred' if j==0 else STACK)
    m.group('Blue motor')
    mx=x(2.43)
    r=1.23*FRONT
    drive(m,mx,CY,CZ,'blueDrive',3.79*FRONT,r)
    for j in range(40):
        t=tau*j/40
        m.rot(mx,CY+r*cos(t),CZ+r*sin(t),4.16,.144,.058,YARD_BLUE,(t,0,0))
    for u in (mx-1.84,mx+1.84):
        casing(m,u,CY,.92,.87,3.71,.68,.148,'fuelblue')
        m.box(u,CY,1.52,.67,2.66,.92,'blueDrive')
    casing(m,mx,CY,5.22,2.21,1.55,.66,.21,YARD_BLUE)
    casing(m,mx,CY,5.85,2.27,1.63,.126,.19,'bright316')
    for a in (-1.33,1.33):
        m.ring(mx+a,CY,CZ,r+.106,.055,'fuelblue','X',64)
    for s in SIDES:
        for j in range(3):
            v=CY+s*(1.37+j*.154)
            run(m,[(mx,v,2.77),(mx,v+s*.38,2.77),(mx+1.07,v+s*.38,2.77),(mx+1.07,v+s*.38,.87)],.049,'graphite')
    m.group('Shaft guard')
    for j in range(18):
        t=pi*j/17
        v,h=CY+1.33*cos(t),CZ+1.33*sin(t)
        m.rod((-3.57,v,h),(-1.82,v,h),.045,'yellow',8)
    for u in (-3.52,-2.69,-1.87):
        for j in range(20):
            a,b=pi*j/20,pi*(j+1)/20
            m.rod((u,CY+1.33*cos(a),CZ+1.33*sin(a)),(u,CY+1.33*cos(b),CZ+1.33*sin(b)),.051,'ochre',8)
        for s in SIDES:m.box(u,CY+s*1.33,.92,.109,.115,CZ-.92,'yellow')
    m.group('Compressor coupling',(-2.69,CY,CZ))
    m.rod((-3.82,CY,CZ),(-1.96,CY,CZ),.465,'brushed',48)
    for a in (-3.38,-2.08):m.rod((a-.11,CY,CZ),(a+.11,CY,CZ),.937,'steel',48)
    for j in range(9):
        t=tau*j/9
        v,h=CY+.739*cos(t),CZ+.739*sin(t)
        m.rod((-3.49,v,h),(-1.97,v,h),.15,'yellow' if j==0 else 'brass',12)


def coolers(m):
    m.group('Air bank')
    for v in (-23.84,-20.,-16.16):
        frame(m,6.43,17.98,v-1.86,v+1.86,[5.63],ends=(),back=False)
        for u in (8.34,12.18,16.02):
            casing(m,u,v,5.33,3.77,3.77,.83,.27,'steel')
            casing(m,u,v,5.76,3.79,3.79,.22,.23,STACK)
            m.cyl(u,v,6.86,.218,.11,'steel')
            fan(m,u,v,6.67)
            m.group('Air bank')
        run(m,[(6.07,v,5.73),(17.51,v,5.73)],.22,'steel')
    deck(m,6.18,18.19,-27.09,-25.82,5.64,'l')
    rail(m,(6.18,-27.09,5.64),(15.33,-27.09,5.64))
    rail(m,(16.62,-27.09,5.64),(18.19,-27.09,5.64))
    for x in (6.49,11.91,17.98):
        m.box(x,-26.39,5.26,.2,1.57,.24,'steel')
        m.beam((x,-26.96,5.31),(x,-25.7,3.7),.144,.146,'gun')
    cage(m,15.97,-27.28,.11,5.64)
    for x in (6.07,17.51):
        run(m,[(x,-23.84,5.73),(x,-16.16,5.73)],.291,'brushed')
    m.group('Air bank feed')
    run(m,[(1.68,-15.51,3.47),(4.66,-15.51,3.47),(4.66,-18.41,3.47),(4.66,-18.41,5.73),(6.07,-18.41,5.73)],.3,'steel')
    union(m,(3.16,-15.51,3.47),(1,0,0),.32,12)
    # Split flights on the outer edge. The small ladder at front is retained for servicing.
    m.group('Cooler stair')
    deck(m,18.04,19.65,-21.2,-19.75,2.86,'lr')
    deck(m,18.04,19.65,-26.91,-25.51,5.64,'fl')
    m.box(18.93,-15.23,.11,1.42,1.08,.21,'concrete')
    flight(m,(18.93,-15.42,.32),(18.93,-19.77,2.86))
    flight(m,(18.93,-21.19,2.86),(18.93,-25.52,5.64))
    for a,h in ((-26.38,5.64),(-20.42,2.86)):
        m.box(19.36,a,.11,.19,.19,h-.15,'gun')
        m.beam((19.36,a,h-.15),(17.99,a+.66,h-1.71),.165,.188,'steel')
    m.group('Instrument panels')
    for x in (8.23,11.28,14.33):
        casing(m,x,-12.63,.11,2.8,1.5,.44,.187,'concrete')
        casing(m,x,-12.63,.55,2.7,1.43,2.13,.185,'mist')
        casing(m,x,-12.63,2.66,2.79,1.54,.23,.19,STACK)
        for s in SIDES:
            m.box(x+s*.644,-13.36,.76,1.19,.074,1.73,'panel',.04)
            m.box(x+s*.644,-13.41,1.68,.72,.049,.48,'gun')
            for j in range(4):m.box(x+s*.644,-13.43,1.+j*.116,.75,.047,.038,'steel')

def station_lines(m):
    station(m,False,exposed=True)
    # All five lines start on the corresponding socket. Different elevation
    # changes keep the three long crossings physically independent.
    paths=[
        [(13.,-2.114,3.55),(13.,-2.114,5.73),(13.,-9.98,5.73),(17.51,-9.98,5.73),(17.51,-16.16,5.73)],
        [(11.8,-1.057,3.55),(11.8,-1.057,6.94),(11.8,-7.05,6.94),(-.23,-7.05,6.94)],
        [(6.4,0,3.55),(6.4,0,8.1),(-8.2,0,8.1),(-8.2,-.59,8.1)],
        [(9.41,1.057,3.55),(9.41,1.057,13.36),(9.41,4.35,13.36)],
        [(.02,2.114,3.55),(.02,2.114,4.38),(.02,13.1,4.38)]]
    for i,path in enumerate(paths):
        m.group('Service line '+str(i))
        y=(i-2)*1.057
        run(m,[(16.34,y,3.55)]+path,.221,('brushed','inox','steel',STACK,'bright316')[i])
        valve(m,14.47,y,3.55,.19)
        union(m,(15.52,y,3.55),(1,0,0),.219,10)
    m.group('Service rack')
    for x in (13.86,11.21,7.95,3.61):
        width=5.8
        for side in SIDES:
            m.box(x,side*width/2,.11,.193,.18,3.075,'gun')
            m.box(x,side*width/2,.11,.48,.48,.31,'concrete')
            m.beam((x,side*width/2,2.43),(x,side*2.16,3.18),.145,.17,'steel')
        m.box(x,0,3.166,.224,width+.28,.187,'steel')
    for y in (-2.87,2.87):m.box(8.73,y,2.97,10.79,.179,.21,'gun')
    for y in (-2.52,2.52):
        m.box(8.73,y,3.23,10.79,.124,.139,'steel')
    for j in range(24):m.box(3.7+j*.434,-2.66,3.31,.061,.39,.075,'steel')
    for x in (-4.26,1.83):
        trestle(m,x,0,7.88,1.22)
    for x in (3.,9.36):
        trestle(m,x,-7.05,6.72,1.36)
    trestle(m,13,-6.18,5.52,1.1)
    trestle(m,17.51,-12.11,5.52,1.01)
    # Separate elevated supports for the product risers and the steam takeoff.
    for x,y,h in ((6.4,0,8.1),(9.41,1.057,13.36),(11.8,-1.057,6.94)):
        for d in SIDES:
            m.box(x+.56*d,y,3.02,.124,.113,h-3.2,'gun')
        for z in (4.47,h-.28):
            m.box(x,y,z,1.37,.126,.126,'steel')
            collar(m,x,y,z,.266,'brushed',.15,8)
        m.box(x,y,2.94,1.48,5.69,.174,'gun')
    m.group('Steam header')
    run(m,[(-6.74,4.35,13.36),(11.26,4.35,13.36)],.29,'brushed')
    for x in (-4.49,3.7,10.76):trestle(m,x,4.35,13.07,1.25)
    for x in BOXES:
        run(m,[(x+2.26,4.35,13.36),(x+2.26,10.08,13.36),(x+2.26,10.08,11.92)],.262,'brushed')
    m.group('Firebox feed')
    run(m,[(-1.22,13.1,4.38),(1.22,13.1,4.38)],.32,'brushed')
    for s in SIDES:
        run(m,[(s*1.22,13.1,4.38),(s*1.22,18.73,4.38),(s*2.16,18.73,4.38)],.302,'brushed')
        trestle(m,s*1.22,16.5,4.08,.83)

def build_equipment(m):
    palette.update(bright316='CFD6DA',mist='E0E7E3',stageBlue='165689',blueDrive='286EA0',turquoise='11747A',
                   panel='ABB4BA',lagging='D1D7D6',fuelblue='264F6B',jacket='E4DFD1')
    metals.update(('bright316','mist','blueDrive',YARD_BLUE,STACK,'panel','lagging'))
    fireboxes(m)
    tles(m)
    separation(m)
    machine(m)
    coolers(m)
    station_lines(m)
