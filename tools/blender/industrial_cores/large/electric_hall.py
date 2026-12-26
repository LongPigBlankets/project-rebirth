"""Winding works. Clear-span barrel roof and glazed insulation room."""
from fabrication import cladding, pitch
from forming_hall import striplight,channel,drain as downspout
from assembly_court import panes,vent
from manufacturing_machines import *
from electric_transfer import bushing

def shell(m):
    cladding(m,False,29.35,-19.36,19.36,16.6,'endBrick')
    for s in SIDES:
        cladding(m,True,s*19.36,10.34,29.35,16.6,'workBrick')
    cladding(m,False,10.34,-19.36,-13.29,16.6,'endBrick')
    m.group('Barrel vault')
    m.box(0,10.35,16.17,39.15,.42,.46,'gun')
    # Circle segments. Purlins carry the standing seams and translucent lights.
    def pt(x,i):
        a=(i/32-.5)*1.872
        return Vector((x,19.82+12.12*sin(a),9.41+12.12*cos(a)))
    for i in range(32):
        a,b=pt(0,i),pt(0,i+1)
        d=b-a
        angle=atan2(d.z,d.y)
        def arch(x,w,k,off=0,h=.125):
            m.rot(x,(a.y+b.y)/2,(a.z+b.z)/2+off,w,d.length+.014,h,k,(angle,0,0))
        if 5<=i<27:
            for x in (-11.4,0,11.4):arch(x,1.98,'northlight' if i%4 else 'lightglass')
            for x in SIDES:
                arch(x*5.7,9.42,'roofblue')
                arch(x*16.03,7.28,'roofblue')
        else:arch(0,39.34,'roofblue')
        for j in range(-39,40):
            x=j*.5
            if 5<=i<27 and min(abs(x-u) for u in (-11.4,0,11.4))<.94:continue
            arch(x,.049,'galv' if j%5==0 else 'roofblue',.085,.065)
        for x in (-19.61,-12.39,-10.41,-.99,.99,10.41,12.39,19.61):
            arch(x,.117,'steel',.05,.195)
        for s in SIDES:
            arch(s*19.37,.3,'gun',-.12,.32)
            # Close the curved gable with vertical standing seams.
            h=max(.09,(a.z+b.z)*.5-16.5)
            m.box(s*19.35,(a.y+b.y)/2,16.5,.214,d.y+.004,h,'ivory')
            m.box(s*19.35,(a.y+b.y)/2,16.5,.278,.068,h,'ivory')
        if i%4==0:m.box(0,a.y,a.z-.33,38.92,.21,.26,'steel')
    for x in (-19.12,-13.31,-6.71,0,6.71,13.31,19.12):
        for i in range(16):
            a,b=pt(x,i*2),pt(x,i*2+2)
            m.beam(a-Vector((0,0,.44)),b-Vector((0,0,.44)),.236,.312,'gun')
    for x in (-11.4,0,11.4):
        for j in range(6,27,4):
            a=pt(x,j)
            m.box(x,a.y,a.z+.05,2.04,.102,.102,'galv')
    for x in (-8.42,3.45,14.55):
        m.cyl(x,19.82,21.43,1.008,.27,'graphite',32)
        m.cyl(x,19.82,21.7,.685,.48,'inox',32)
        m.oval(x,19.82,22.558,.96,.96,.657,'steel',32)
        for j in range(24):
            a=tau*j/24
            def blade(t):
                v=a+t*.24
                r=.964*cos(t)
                return (x+r*cos(v),19.82+r*sin(v),22.558+.66*sin(t))
            m.tube([blade((i-3)*.371) for i in range(7)],.045,'inox',8)
    for v in (10.03,29.61):
        downspout(m,*channel(m,v,-19.62,19.68,16.49,.31,.192,True))
    m.group('Wing')
    cladding(m,True,-19.34,-29.38,10.32,7.25,'workBrick')
    m.box(-16.49,-29.29,.11,5.94,.3,7.12,'endBrick')
    m.box(-13.52,-9.45,.11,.27,39.7,1.22,'workBrick')
    m.box(-13.52,-9.45,6.61,.26,39.7,.64,'gun')
    for i in range(6):
        y=-29.3+i*6.59
        panes(m,-13.52,y+3.295,1.33,6.53,5.28,4,True)
        m.group('Wing')
        m.box(-13.52,y,.11,.41,.209,7.09,'gun')
        m.box(-16.49,y,6.92,6.02,.194,.224,'iron')
        striplight(m,-16.53,y+3.295,6.58,3.78)
        for s in SIDES:
            m.box(-16.64,y+3.29+s*2.29,.11,2.69,.91,1.23,'sage',.091)
        for j in range(3):
            m.box(-16.97,y+3.31,1.13+j*1.299,1.63,3.02,.115,'steel')
            for s in SIDES:
                m.cyl(-16.97,y+3.31+s*.69,1.245+j*1.299,.609,.982,'linen' if j==1 else 'copper')
                m.box(-16.97+s*.77,y+3.32+s*1.43,.11,.1,.102,4.91,'gun')
    pitch(m,-16.54,-9.39,3.179,39.96,7.194,.91)
    for x in (-19.761,-13.31):
        downspout(m,*channel(m,x,-29.42,9.68,7.181,.31,.24))
    for i in range(5):vent(m,-16.54,-26+i*7.61,8.01)
    m.group('Intake louvre and access')
    for i in range(-29,30):
        m.box(-16.54+i*.101,-29.29,7.22,.101,.287,.84-abs(i)*.028,'endBrick')
    m.box(-15.15,-29.462,.11,1.96,.154,3.12,'steel')
    m.box(-15.15,-29.55,.11,1.69,.074,2.98,'gun')
    m.box(-15.15,-29.6,1.59,.82,.03,.892,'glass')
    m.box(-14.51,-29.66,1.26,.08,.143,.43,'brass')
    m.box(-18.07,-29.474,2.01,1.91,.15,2.39,'black')
    for j in range(11):m.box(-18.07,-29.6,2.1+j*.2,1.91,.172,.091,'galv')
    striplight(m,-15.15,-29.631,3.71,1.72)

def crane(m):
    m.group('Runways and maintenance')
    for s in SIDES:
        x=15.52*s
        for y in (10.68,19.71,28.95):
            m.box(x,y,.11,.991,1.05,.514,'concrete',.061)
            m.box(x,y,.624,.361,.64,12.1,'graphite')
            for q in SIDES:
                m.box(x+.22*q,y,.624,.099,.721,12.1,'gun')
                if 10<y+2*q<29:m.beam((x,y,10.36),(x,y+2*q,12.346),.21,.19,'gun')
        for h in (12.18,12.98):m.box(x,19.817,h,.85,19.12,.121,'steel')
        m.box(x,19.817,12.3,.25,19.12,.68,'gun')
        m.box(x,19.817,13.1,.195,19.12,.144,'inox')
    m.group('Mezzanine')
    m.box(0,26.99,5.567,30.97,4.674,.305,'gun')
    rail(m,(-12.75,24.66,5.88),(7.9,24.66,5.88),1.25,'gantry')
    stairs(m,-13.846,19.94,5.87,2)
    deck(m,-14.926,-12.766,23.02,24.67,5.87,'lr')
    rail(m,(-15.45,24.66,5.87),(-14.95,24.66,5.87))
    for x in (-14.866,-12.826):m.beam((x,24.82,4.72),(x,23.02,5.741),.119,.139,'steel')
    for x in (-7.65,0,7.65):
        m.box(x,24.92,.11,.34,.35,5.46,'gun')
        for q in SIDES:m.beam((x,24.92,4.18),(x+1.53*q,24.92,5.6),.16,.165,'steel')
        for h in (1.97,7.66):
            m.box(x-2.77,29.059,h-1.842,1.862,.297,3.01,'gun')
            m.box(x-2.77,28.894,h-.51,1.16,.06,1.05,'glass')
            striplight(m,x-2.77,28.46,h+1.46,2.3)
    m.box(11.73,24.72,5.872,7.49,.234,.85,'ivory')
    panes(m,11.73,24.72,6.73,7.49,2.484,5)
    m.group('Control room')
    m.box(11.73,27,9.222,7.67,4.88,.249,'steel')
    for i in range(3):
        m.box(9.44+2.16*i,26.888,5.874,1.057,.868,1.028,'enamelDark',.136)
    m.box(8.011,28.01,5.87,.136,2.49,3.36,'ivory')
    m.box(8.011,25.68,8.35,.136,2.17,.88,'ivory')
    for i in range(3):console(m,9.32+i*2.33,25.71,5.872)
    striplight(m,11.73,26.35,9.16,4.7)
    for x in (-10,0,10):
        striplight(m,x,20.11,15.94,5.44)
        for s in SIDES:m.cyl(x+s*2.53,20.11,16.05,.044,5.33,'steel')
    m.group('Bridge crane and slings')
    y=14.5
    for s in SIDES:
        x=15.52*s
        m.box(x,y,13.54,1.19,5.21,.85,'gantry',.083)
        for q in SIDES:
            v=y+q*1.83
            m.rod((x-.72,v,13.612),(x+.72,v,13.612),.368,'gun',24)
            m.rod((x-.743,v,13.612),(x+.743,v,13.612),.14,'inox',16)
        v=y+s*1.29
        m.box(0,v,13.41,30.65,.56,1.223,'gantry')
        for z in (13.298,14.633):m.box(0,v,z,30.61,.824,.125,'gantrylip')
        for i in range(-8,9):m.box(i*1.72,v,13.422,.076,.681,1.19,'gantryweb')
        for q in SIDES:rail(m,(q*1.832,v+.33*s,14.76),(q*14.8,v+.33*s,14.76),1.05,'gantry')
        m.rod((s*.58,y,14.836),(s*.17,y,11.952),.051,'iron')
    m.box(0,y,14.77,3.39,3.21,.54,'gantry',.1)
    drive(m,0,y,15.702,'gantryweb',2.19,.447)
    m.box(0,y,11.44,.942,.81,.965,'gantry',.123)
    m.ring(0,y,11.252,.341,.093,'gun','Y',24)
    for s in SIDES:
        for q in SIDES:m.rod((0,y,11.02),(2.74*s,y+q*1.08,7.95),.059,'black')
    m.box(0,y-1.818,13.076,3.32,.53,1.83,'gantryweb',.093)
    m.box(0,y-2.057,13.32,2.93,.179,1.36,'gantry',.071)
    for s in SIDES:
        m.rod((s*1.45,y-2.139,13.88),(s*1.45,y-2.29,13.88),.344,'ironcast',24)
        m.rod((s*1.45,y-2.289,13.88),(s*1.45,y-2.31,13.88),.199,'gantrylip',24)
    # Set the carriage below the eaves, with the sling feet on the top yoke.
    for key in ('Runways and maintenance','Bridge crane and slings'):
        mesh=m.parts[key]
        # Leave the column footings and lower ends of the slings in place.
        anchor=7.99 if key.startswith('Bridge') else 1.
        mesh.vertices=[(x,v,z-1.07 if z>anchor else z) for x,v,z in mesh.vertices]
    m.group('Laminations and active part')
    for x,z in ((0,3.29),(-8.99,.55)):
        for h in (z,z+3.943):
            m.box(x,y,h,6.12,2.62,.728,'graphite',.06)
            for j in range(6):m.box(x,y,h+j*.12,6.18,2.676,.047,'steel')
            for i in range(-5,6):m.rod((x+i*.532,y-1.36,h+.35),(x+i*.532,y-1.422,h+.35),.066,'inox',6)
        for i in (-1,0,1):
            u=x+i*1.991
            m.box(u,y,z+.68,1.18,1.87,3.38,'gun')
            if x:continue
            m.cyl(u,y,4.054,.937,3.144,'winding',44)
            for j in range(27):m.cyl(u,y,4.114+j*.111,.949,.025,'glint' if j%5==0 else 'copper',44)
            for h in (4.056,7.013):m.cyl(u,y,h,.976,.18,'linen',40)
    m.box(-8.99,y,.11,6.59,3.074,.44,'gantry',.071)
    m.group('Open tank')
    m.box(0,y,.11,7.08,3.963,.318,'ivory',.071)
    for s in SIDES:
        for z,w in ((.42,.154),(2.769,.318)):
            h=2.35 if z<1 else .175
            m.box(0,y+s*1.861,z,7.04,w,h,'ivory')
            m.box(3.406*s,y,z,w,3.65,h,'ivory')
        for j in range(-5,6):
            m.box(j*.61,y+s*1.97,.43,.091,.171,2.33,'cream')
            m.cyl(j*.61,y+s*1.885,2.944,.041,.06,'steel',6)
    for i in range(3):
        m.box(9.71,16+i*1.1,.11,5.38,1.03,.26,'steel')
        for j in range(5):bushing(m,7.73+j*.999,16+i*1.1,.37,1.87,'oxide' if i else 'linen')
