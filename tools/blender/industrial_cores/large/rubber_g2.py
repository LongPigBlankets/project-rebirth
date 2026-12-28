"""Polymer Works TL6. Large drives and translating moulds on the original service grid."""
from rubber_line import (LINES, arc, web, roller, drive, deck, THICK, SIDES, BELT_Z, LIFT_X, window, platen, console,
                         run, rail, plinth, palette, metals, matcache, cos, sin, tau, pi)
from oil_surface import grain_finish


def colours():
    palette.update(pinePress='194838',edgePine='356953',tealmotor='185185',
                   linenPanel='EBE7DD',ivoryTrim='B8C2C2',polished='CFD2CF',
                   navyGuard='253943',signal='F9BA25',screenGlass='40B4BE')
    metals.update(('polished','navyGuard','signal'))


def finishes():
    spec={'pinePress':(7,.32,.30),'edgePine':(7,.34,.32),'tealmotor':(7,.31,.29),
          'polished':(6,.79,.24),'chromeRoll':(6,.84,.18),'ivoryTrim':(6,.66,.28),
          'linenPanel':(5,.23,.39),'signal':(7,.24,.33),'navyGuard':(7,.38,.34)}
    grain_finish({k:(*spec[k.split(':')[0]],(1.4,1.4,5.4),.12)
                  for k in matcache if k.split(':')[0] in spec})
    for n in matcache['clear'].node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.027
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.98,.996,1.,1.)


def roof_fan(m,x,y,z,i):
    m.group('Roof / isolated fan packs')
    for s in SIDES:
        m.box(x,y+s*1.39,z,3.64,.24,.28,'navyGuard')
    m.box(x,y,z+.27,3.72,3.62,.77,'ivoryTrim',.14)
    m.box(x,y,z+1.04,3.81,3.72,.12,'polished',.10)
    m.cyl(x,y,z+1.16,1.61,.045,'navyGuard',56)
    m.ring(x,y,z+1.36,1.65,.079,'polished',n=56)
    for s in SIDES:
        for j in range(5):
            m.box(x+s*1.865,y,z+.34+j*.126,.05,3.16,.08,'gun')
    for j in range(8):
        a=tau*j/8
        m.rod((x,y,z+1.54),(x+1.67*cos(a),y+1.67*sin(a),z+1.4),.024,'steel',8)
    for j in range(1,8):m.ring(x,y,z+1.54-j*.017,.208*j,.014,'steel',n=40)
    m.group('Air cooler rotor '+str(i),(x,y,z+1.32))
    for j in range(7):
        a=j*tau/7
        m.rot(x+.875*cos(a),y+.875*sin(a),z+1.32,1.29,.39,.073,'steel',(.31,0,a-.14))
    m.cyl(x,y,z+1.21,.29,.222,'pinePress',28)


def glass_hall(m):
    mid,c=-12.6,3.5
    lo,hi=-13.54,20.54
    m.group('Hall / plinth')
    m.box(mid,c,.11,12,34.64,.48,'concrete',.12)
    for s in SIDES:
        x=mid+5.81*s
        m.group('Hall / perimeter beams')
        m.box(x,c,.59,.34,34.31,.68,'linenPanel')
        for h in (1.12,8.4,15.12):
            m.box(x,c,h,.39,34.39,.33,'pinePress')
        for j in range(6):
            y=lo+.23+j*6.724
            m.box(x-.39*s,y,.59,.33,.241,14.58,'pinePress')
            m.box(x-.68*s,y,10.98,.87,.32,.36,'steel')
            if j<5:m.box(x-.39*s,y+3.36,14.58,.38,5.94,.12,'lamp')
        window(m,x,s,lo+.23,hi-.23,1.27,15.16,20,4)
        m.group('Hall / crane rails')
        m.box(mid+s*5.01,c,11.3,.37,33.89,.52,'gun')
        m.box(mid+s*5.01,c,11.82,.21,33.89,.122,'polished')
        y=c+17.04*s
        m.group('Hall / service shutters')
        for j in range(12):
            u=mid+(j-5.5)*.978
            for k in range(7):
                h=.59+k*2.14
                if abs(u-mid)<2 and k<2:continue
                m.box(u,y,h,.966,.29,2.12,'linenPanel',.028)
        for j in range(22):m.box(mid,y,.59+j*.194,3.91,.16,.183,'steel')
        for t in SIDES:
            m.box(mid+1.96*t,y,.59,.144,.43,4.37,'pinePress')
            m.box(mid+5.81*t,y,.59,.46,.46,15.02,'pinePress')
        m.box(mid,y+.19*s,4.86,4.14,.73,.34,'pinePress')
        for j in range(3):m.box(mid,y+(.3+j*.28)*s,.11,3.91,.29,.48-j*.16,'concrete')
    # Service gallery behind the hydraulic cylinders, above the oil return.
    m.group('Hall / rear gallery')
    m.box(-17.18,c,11.02,1.76,32.5,.224,'steel')
    rail(m,(-16.34,-12.73,11.244),(-16.34,19.73,11.244))
    for j in range(6):
        v=lo+.23+j*6.724
        m.box(mid,v,14.83,11.4,.26,.46,'navyGuard')
        m.box(-17.18,v,10.88,1.85,.17,.19,'steel')
    m.group('Hall / overhead bridge')
    for s in SIDES:
        m.box(mid+5*s,8.34,11.95,.64,15.1,.6,'signal',.06)
        m.box(mid+5*s,8.34,12.55,.78,15.21,.101,'yellow')
        y=8.34+6.98*s
        m.box(mid,y,11.951,10.02,.53,.53,'yellow')
    m.box(mid,6.02,12.55,10.52,.86,.62,'signal',.07)
    m.box(-10.87,6.02,12.15,1.33,1.31,1.36,'gun',.12)
    for s in SIDES:m.rod((-10.87,6.02+.39*s,12.16),(-10.87,6.02+.25*s,10.39),.046,'steel')
    m.box(-10.87,6.02,10.12,.48,.86,.36,'signal',.1)
    m.ring(-10.87,6.02,9.98,.22,.061,'iron','X',24)
    for i in range(5):platen(m,c+(i-2)*6.68,i)
    m.group('Hall / hydraulic return')
    run(m,[(-16.36,-9.86,10.64),(-16.36,18.63,10.64),(-16.36,18.63,1.4)],.183)
    m.box(-16.36,18.63,.59,2.84,2.8,1.39,'edgePine',.14)
    # Standing seams run across the fall to the two long gutters.
    m.group('Roof / insulated deck')
    m.box(mid,c,15.27,12.19,34.7,.38,'pinePress')
    for i in range(62):
        v=c+(i-30.5)*.56
        m.box(mid,v,15.65,11.97,.56,.09,'ivoryTrim')
        m.box(mid,v+.27,15.74,11.97,.039,.066,'polished')
    for s in SIDES:
        a=mid+6.12*s
        m.box(a,c,15.52,.326,34.89,.112,'gun')
        m.box(a+.157*s,c,15.53,.063,34.89,.29,'ivoryTrim')
        m.box(mid,c+s*17.391,15.59,12.61,.183,.27,'polished')
        for side in SIDES:
            v=c+17.08*side
            run(m,[(a,v,15.57),(a,v,.44),(a,v+.42*side,.44)],.104,'steel')
            m.box(a,v+side*.41,.11,.43,.49,.24,'iron')
            for h in (1,5,9,13):m.box(a-s*.095,v,h,.336,.29,.084,'gun')
    for j in range(6):
        y=c+(j-2.5)*5.38
        roof_fan(m,-13.49,y,15.81,j)
    m.group('Roof / chilled supply and return')
    for j in range(2):
        a=-9.34+.72*j
        v=-12.44+.77*j
        run(m,[(a,v,14.95),(a,v,16.46),(a,19.38,16.46),(a,19.38,14.94)],.169,'polished')
        for i in range(6):
            y=c+(i-2.5)*5.38
            u=y-.77+1.54*j
            if j:
                run(m,[(a,u,16.46),(a,u,17.09),(-12.08,u,17.09),(-12.08,u,16.76)],.091,'steel')
            else:
                m.rod((a,u,16.46),(-11.93,u,16.46),.097,'steel')
            m.rod((a,y-.08,16.46),(a,y+.08,16.46),.237,'steel',24)
            m.box(a,y,15.77,.42,.26,.48,'gun')


def smooth(a,b,x):
    u=min(1,max(0,(x-a)/(b-a)))
    return u*u*(3-2*u)


def animate(sc,m):
    # Same 36 s sequence as the working-state controller. The press, elevator
    # and pack circulation repeat every 4, 6 and 36 seconds respectively.
    sc.frame_end=864
    def key(ob,prop,index,value,f):
        getattr(ob,prop)[index]=value
        ob.keyframe_insert(prop,index=index,frame=f)
    for f in range(1,866):
        t=(f-1)/24
        phase=t*tau/4
        if (f-1)%4==0:
            for name in m.pivots:
                ob=sc.objects[name]
                index=int(name[-1]) if name[-1].isdigit() else 0
                if name.startswith('Hall press'):
                    key(ob,'location',2,5.08-.694*(1-cos(phase+index*.66)),f)
                elif name.startswith('Ring ram'):
                    c=(t+index*2+1)%6
                    key(ob,'location',2,-STROKE*(smooth(.5,1.85,c)-smooth(2.7,4.05,c)),f)
                elif name.startswith('Die shuttle'):
                    c=(t+index*2+1)%6
                    key(ob,'location',0,TRAVEL*(smooth(4.25,5.05,c)-smooth(5.16,5.99,c)),f)
                elif name.startswith('Air cooler'):
                    key(ob,'rotation_euler',2,t*tau,f)
                elif name.startswith('Folder'):
                    key(ob,'rotation_euler',1,.26*sin(phase*2),f)
                else:
                    key(ob,'rotation_euler',1,phase*(-3 if 'guide' in name else 2)*(-1)**index,f)
        c=(t+2.3)%6
        h=.414+(BELT_Z-.414)*(1-smooth(.18,1.44,c)+smooth(2.23,3.65,c))
        key(sc.objects['Sheet carriage'],'location',2,h-BELT_Z,f)
        key(sc.objects['Belt cleats'],'location',0,(t*5.2/6)%.52,f)
        for j in range(6):
            ob=sc.objects['Transit bundle '+str(j)]
            age=(t+2.3+j*6)%36
            frac=max(.01,smooth(0,.19,age)*(1-smooth(35.52,36,age)))
            z=.414 if age<2.23 else h if age<3.65 else BELT_Z
            ob.location=(LIFT_X+max(0,age-3.65)*5.2/6,-5.74*max(0,1-age/2.23),z-.32*frac)
            ob.keyframe_insert('location',frame=f)
            key(ob,'scale',2,frac,f)


def validate(sc):
    from mathutils import Vector
    # Sample the closed tools, lift stops, roll centres and all moving packs.
    for i in range(3):
        sc.frame_set(1+24*((1-2*i)%6))
        ram=sc.objects['Ring ram '+str(i)]
        slide=sc.objects['Die shuttle '+str(i)]
        for x,v in die_centres(PRESS_Y[i]):
            point=ram.matrix_world@Vector((x,v,MEET+STROKE))
            assert (point-slide.matrix_world@Vector((x,v,MEET))).length<.0001
    for f in range(1,145):
        sc.frame_set(f)
        for i in range(3):
            drop=-sc.objects['Ring ram '+str(i)].location.z
            travel=sc.objects['Die shuttle '+str(i)].location.x
            assert 0<=drop<=STROKE+.001 and 0<=travel<=TRAVEL+.001
            assert drop<.001 or travel<.001
    for f in (1,24,54,90,122,142,205,423,864):
        sc.frame_set(f)
        for i in range(6):
            ob=sc.objects['Transit bundle '+str(i)]
            x,y,z=ob.location
            h=z+.32*ob.scale.z
            if x>LIFT_X+.001:assert abs(h-BELT_Z)<.001
            elif y<-.001:assert abs(h-.414)<.001
            else:assert abs(h-BELT_Z-sc.objects['Sheet carriage'].location.z)<.001
    sc.frame_set(1)
    print('Verified 18 die centres and lift/belt travel',flush=True)


def extruders(m):
    """Twin horizontal jacketed extruders on a braced frame with gravity feed."""
    m.group('Extruders / cross braced process tower')
    for x in (-18.76,-12.6,-6.46):
        for v in (-27.95,-15.7):
            m.box(x,v,.11,.94,.87,.48,'concrete',.09)
            m.box(x,v,.59,.65,.46,15.41,'pinePress',.06)
            for z in (6.2,15.7):
                m.box(x,v,z-.64,.78,.76,.69,'steel')
                for s in SIDES:
                    if -19<x+s*2<-6:
                        m.beam((x,v,z-2.62),(x+2*s,v,z-.39),.23,.26,'gun')
        for z in (6.2,15.7):
            m.box(x,-21.83,z-.56,.41,12.45,.55,'navyGuard')
    for z in (6.2,15.7):
        for v in (-27.95,-15.7):
            m.box(-12.61,v,z-.59,12.62,.41,.6,'gun')
        deck(m,-19.05,-6.18,-28.21,-15.37,z,'blr' if z==15.7 else 'bl')
        rail(m,(-17.7,-28.21,z),(-6.18,-28.21,z))
    for z in (.59,6.2):
        for s in SIDES:
            m.beam((-18.77,-21.83+6*s,z),(-18.77,-21.83-6*s,6.1 if z<1 else 15.36),.27,.3,'gun')
    # Six stair flights over three double-height landings.
    for i in range(6):
        h0,h1=(.11,3.16,6.2,8.57,10.95,13.32,15.7)[i:i+2]
        a,b=(-17.68,-7.54) if i%2==0 else (-7.54,-17.68)
        v=-29.31 if i%2==0 else -28.57
        for s in SIDES:
            u=v+s*.35
            m.beam((a,u,h0),(b,u,h1-.09),.13,.15,'gun')
            rail(m,(a,u,h0),(b,u,h1))
        for j in range(25):
            m.box(a+(b-a)*(j+.5)/25,v,h0+(h1-h0)*(j+1)/25-.084,.416,.74,.084,'galv')
        x=b+(.64 if i%2==0 else -.64)
        deck(m,x-.64,x+.64,-29.78,-28.16,h1,'fr' if i%2==0 else 'fl')
        for s in SIDES:m.beam((x,-29.52,h1-.12),(x,-27.95,h1-1.68),.14,.15,'steel')
    for i,y in enumerate((-24.83,-18.83)):
        m.group('Extruder %d / pressure jacket'%i)
        z=10.35
        def drum(a,b,r,k):
            m.rod((a,y,z),(b,y,z),r,k,64)
        # Twice the G1 barrel and hopper diameters, separately fed and driven.
        drum(-15.55,-7.46,2.776,'pinePress')
        for j in range(5):
            x=-15.4+1.58*j
            drum(x,x+1.43,2.795,'polished' if j%2==0 else 'ivoryTrim')
            drum(x,x+.113,2.872,'gun')
        for x in (-14.56,-8.81):
            m.box(x,y,6.2,1.19,4.72,2.74,'navyGuard',.16)
            for s in SIDES:
                m.beam((x,y+2.24*s,6.47),(x,y+2.53*s,9.31),.45,.58,'steel')
        for x,r,k in [(-7.65,2.91,'gun'),(-7.33,2.68,'polished'),(-7.06,2.33,'pinePress'),(-6.76,1.86,'steel'),(-6.46,1.46,'gun')]:
            drum(x,x+.35,r,k)
        for j in range(24):
            a=j*tau/24
            v,h=y+2.49*cos(a),z+2.49*sin(a)
            m.rod((-7.06,v,h),(-6.89,v,h),.108,'navyGuard',6)
        for j in range(12):
            a=tau*j/12
            v,h=y+1.701*cos(a),z+1.701*sin(a)
            m.rod((-6.55,v,h),(-6.36,v,h),.081,'navyGuard',6)
        for j in range(7):
            m.box(-6.092,y,9.52+j*.273,.106,2.12,.12,'edgePine')
        m.box(-17.09,y,6.2,3.46,3.96,2.74,'pinePress',.24)
        drive(m,-17.16,y,z,'tealmotor',3.07,1.77)
        drum(-15.87,-15.23,.88,'steel')
        # Downcomer to a short batch-off table under each barrel.
        m.box(-7.2,y,4.22,1.48,3.17,3.9,'steel',.19)
        m.box(-7.2,y,3.58,1.82,4.33,.87,'pinePress',.12)
        for s in SIDES:
            m.box(-10.1,y+2.14*s,2.18,7.78,.26,.46,'gun')
            for u in (-13.6,-9.35,-6.48):m.box(u,y+2.14*s,.11,.24,.24,2.2,'steel')
        for j in range(19):
            u=-13.73+j*.396
            m.rod((u,y-2.16,2.57),(u,y+2.16,2.57),.181,'polished',20)
        m.box(-9.87,y,2.75,6.79,3.54,.156,'sheet',.058)
        m.group('Extruder %d / metering and feed'%i)
        x=-12.62
        m.cyl(x,y,12.69,1.03,5.77,'steel',48)
        m.box(x,y,16.01,2.53,2.74,1.45,'pinePress',.23)
        drive(m,x+2.18,y,16.74,'tealmotor',1.78,.54)
        m.cyl(x,y,17.93,1.02,3.34,'polished',64,2.62)
        m.cyl(x,y,21.27,2.62,4.7,'polished',64)
        m.cyl(x,y,25.97,2.62,.76,'ivoryTrim',64,1.14)
        for h in (21.27,25.72):m.cyl(x,y,h,2.697,.22,'pinePress',64)
        for j in range(24):
            a=tau*j/24
            u,v=x+2.608*cos(a),y+2.608*sin(a)
            m.cyl(u,v,21.46,.049,4.27,'steel',8)
            for h in (21.48,25.59):m.cyl(u,v,h,.086,.167,'steel',6)
        for h in (21.51,23.64,25.61):m.cyl(x,y,h,2.657,.084,'steel',64)
        for s in SIDES:
            for t in SIDES:
                m.box(x+s*1.79,y+t*1.79,15.7,.24,.24,5.67,'gun')
                m.box(x+s*1.79,y+t*1.79,15.7,.56,.56,.28,'steel')
        for h in (21.69,25.27):m.cyl(x,y,h,2.64,.177,'edgePine',64)
        m.cyl(x,y,26.73,.82,.32,'navyGuard',48)
        run(m,[(x,y,26.89),(x,y,28.71),(-17.29,y,28.71),(-17.29,y,18.28)],.38,'polished')
        m.box(-17.29,y,15.7,2.12,3.27,2.86,'linenPanel',.19)
        for j in range(6):m.box(-16.19,y,16.21+j*.33,.094,2.82,.18,'gun')
        for h in (19,22,25):
            m.cyl(-17.29,y,h,.51,.19,'steel')
            m.beam((-17.29,y,h),(-14.47,y,h),.147,.15,'gun')
        for s in SIDES:
            v=y+2.59*s
            run(m,[(-14.77,v,10.9),(-14.77,v,13.82),(-8.24,v,13.82),(-8.24,v,10.9)],.133,'polished')
            for u in (-14.77,-8.24):m.cyl(u,v,13.25,.21,.17,'pinePress')
        console(m,-5.87,y+1.96,.11)


def large_calender(m,i,y):
    """Four 3 m rolls with a full-width drive frame. Match the old tunnel inlet."""
    line='Calender %d / '%i
    x,r=10.74,1.5
    pitch=r+THICK/2
    z0=1.494+pitch
    top=z0+7*pitch
    m.group(line+'cast cheeks and bearings')
    for s in SIDES:
        v=y+3.54*s
        m.box(x,v,.11,5.82,1.87,.57,'concrete',.11)
        m.box(x,v,.68,5.54,1.73,.68,'gun',.14)
        m.box(x,v,1.36,4.98,1.49,12.64,'pinePress',.238)
        for t in SIDES:
            a=x+2.46*t
            m.box(a,v,1.48,.37,1.38,12.41,'ivoryTrim',.108)
            m.box(a+.21*t,v,4.88,.085,.59,7.71,'navyGuard')
            for j in range(9):m.box(a+.26*t,v,5.21+j*.77,.078,.43,.26,'polished')
        m.box(x,v,13.81,5.47,1.74,.93,'pinePress',.18)
        for t in SIDES:
            u=x+1.67*t
            m.cyl(u,v,14.74,.48,1.09,'polished',36)
            m.cyl(u,v,15.78,.541,.26,'navyGuard',36)
            m.cyl(u,v,16.04,.26,.23,'steel',28)
        for j in range(4):
            z=z0+2*j*pitch
            for d,radius,k in ((.9,1.26,'navyGuard'),(1.034,1.09,'polished'),(1.16,.83,'pinePress'),(1.25,.59,'steel')):
                m.rod((x,v+s*.73,z),(x,v+d*s,z),radius,k,40)
            for q in range(10):
                a=tau*q/10
                u,h=x+.958*cos(a),z+.958*sin(a)
                m.rod((u,v+s*1.02,h),(u,v+s*1.137,h),.077,'gun',6)
        run(m,[(6.69,v,.13),(6.69,v,14.99),(x,v,14.99),(x,v,14.48)],.15,'polished')
        for h in (2.3,6.35,10.7,13.66):m.rod((6.69,v,h),(8.54,v,h),.119,'steel')
        m.box(15.35,v,.11,4.08,2.61,1.32,'concrete',.15)
        m.box(15.35,v,1.43,3.72,2.35,.58,'navyGuard',.13)
        drive(m,15.59,v,z0,'tealmotor',3.63,1.237)
        m.rod((12.78,v,z0),(14.16,v,z0),.56,'steel',36)
        for u in (13.45,13.67):m.rod((u,v,z0),(u+.106,v,z0),.693,'signal',28)
        for j in range(19):
            a=pi*j/19
            m.rod((17.47,v-1.106*cos(a),z0-1.106*sin(a)),(17.47,v+1.106*cos(a),z0+1.106*sin(a)),.017,'steel',6)
        m.ring(17.47,v,z0,1.128,.062,'gun','X',44)
    m.group(line+'infeed scanner')
    for s in SIDES:
        v=y+2.192*s
        m.box(14.06,v,1.04,8.33,.171,.32,'pinePress')
        for u in (10.01,14.08,18.07):m.box(u,v,.11,.213,.214,1.01,'gun')
        m.box(17.92,v,1.36,.285,.18,1.88,'signal')
        m.box(17.92,v,3.12,.37,.27,.24,'gun')
    for j in range(17):
        a=11.46+j*.414
        m.rod((a,y-2.22,1.25),(a,y+2.22,1.25),.193,'steel',24)
    m.box(17.92,y,3.21,.3,4.54,.28,'ivoryTrim',.04)
    m.box(17.92,y,3.121,.21,4.16,.092,'navyGuard')
    console(m,18.32,y-3.71,.11)
    for j in range(4):
        z=z0+2*j*pitch
        m.group(line+'drum '+str(j),(x,y,z))
        roller(m,x,y,z,5.56,r,'chromeRoll')
    path=[(18.12,1.494)]
    for j in range(4):arc(path,x,z0+2*j*pitch,pitch,-pi/2,-1.5*pi if j%2==0 else pi/2,42)
    g=r*2/3+THICK/2
    arc(path,5.69,top-g,g,pi/2,pi,28)
    arc(path,5.69-2*g,4.39+g,g,0,-pi/2,28)
    path.append((-4.09,4.39))
    m.group(line+'continuous web')
    web(m,path,y,3.96,THICK,'sheet')
    for j,(u,h) in enumerate(((5.69,top-g),(5.69-2*g,4.39+g))):
        m.group(line+'guide '+str(j),(u,y,h))
        roller(m,u,y,h,4.58,r*2/3,'darkRoll')
        m.group(line+'guide brackets')
        for s in SIDES:
            v=y+2.86*s
            m.box(u,v,.11,.243,.24,h,'pinePress')
            m.box(u,v,h-.54,.69,.62,1.08,'steel',.13)
            m.beam((u,v,h-2.6),(u+1.57,v,h-.08),.14,.16,'gun')
            m.box(u+.83,v,h-.18,1.72,.192,.18,'steel')


PRESS_Y=(9.44,15.37,21.3)
MEET,STROKE,TRAVEL=3.21,4.37,3.41


def die_centres(y):
    return [(4.91+j*1.86,y+.95*s) for j in (-1,0,1) for s in SIDES]


def ring_presses(m):
    """Three six-cavity hydraulic compression cells with powered die shuttles."""
    x=4.91
    for i,y in enumerate(PRESS_Y):
        m.group('Cure / die base '+str(i))
        plinth(m,x,y,7.82,5.51)
        m.box(x,y,.49,7.44,5.16,1.74,'pinePress',.24)
        m.box(x,y,2.17,7.64,5.36,.31,'gun',.091)
        for s in SIDES:
            v=y+s*2.335
            for t in SIDES:
                u=x+3.14*t
                m.cyl(u,v,2.46,.457,9.14,'polished',36)
                for h in (2.47,10.92,13.16):
                    m.cyl(u,v,h,.61,.45,'navyGuard',32)
                    m.cyl(u,v,h+.45,.41,.239,'steel',8)
                m.box(u,v+s*.358,3.01,.48,.12,7.74,'pinePress')
                for h in (3.08,10.63):m.box(u,v+s*.36,h,.59,.23,.19,'signal')
            m.box(10.84,y+s*1.65,.11,.43,.43,2.37,'pinePress')
            m.box(10.84,y+s*1.65,.11,.82,.82,.29,'concrete')
            m.box(6.62,y+s*1.65,2.18,9.46,.318,.29,'navyGuard')
            m.box(6.62,y+s*1.65,2.47,9.46,.24,.13,'polished')
            m.box(6.62,y+s*1.65,2.25,9.46,.336,.094,'signal')
            m.box(x,v,11.52,6.6,.72,.63,'pinePress')
            for j in range(14):m.box(x+(j-6.5)*.314,v+s*.376,11.57,.148,.084,.5,'steel')
        m.box(x,y,11.29,7.52,5.38,1.71,'pinePress',.28)
        m.box(x,y,11.25,7.61,5.48,.29,'ivoryTrim',.16)
        m.box(x,y,12.89,7.66,5.54,.31,'polished',.12)
        # Long-stroke twin rams, accumulator bottles and pressure bridge.
        for t in SIDES:
            u=x+t*1.58
            m.cyl(u,y,10.72,1.15,5.64,'pinePress',48)
            for z in (10.7,13.19,16.17):
                m.cyl(u,y,z,1.238,.3,'steel',48)
                for q in range(12):
                    a=q*tau/12
                    m.cyl(u+1.101*cos(a),y+1.101*sin(a),z+.29,.065,.077,'gun',6)
            m.cyl(u,y,16.455,.88,.19,'polished',32)
            for s in SIDES:
                v=y+s*1.76
                m.cyl(u,v,13.2,.389,2.69,'tealmotor',28)
                m.cyl(u,v,15.89,.389,.26,'tealmotor',28,.185)
                for h in (13.44,15.41):m.cyl(u,v,h,.417,.119,'steel',28)
                run(m,[(u,v,16.08),(u,v,16.98),(u,y,16.98),(u,y,16.51)],.099,'polished')
        run(m,[(x-1.58,y,16.92),(x-1.58,y,17.54),(x+1.58,y,17.54),(x+1.58,y,16.92)],.173,'steel')
        m.box(8.702,y,11.73,.178,4.32,.68,'navyGuard',.056)
        for j in range(10):m.box(8.803,y-1.869+j*.416,11.98,.042,.341,.168,'screenGlass')
        m.cyl(8.,y-2.22,13.42,.069,1.13,'gun')
        for j,k in enumerate(('green','yellow','red')):m.cyl(8.,y-2.22,14.55+j*.184,.109,.17,k)
        console(m,9.49,y-2.33,.11)
        m.group('Die shuttle '+str(i),(0,0,0))
        m.box(x,y,2.6,6.03,3.62,.317,'steel',.09)
        m.box(x+2.97,y,2.62,.179,3.48,.261,'signal')
        for u,v in die_centres(y):
            m.cyl(u,v,2.917,.81,.089,'polished',36)
            for r in (.642,.335):m.ring(u,v,3.006,r,.103,'gun','Z',40)
            m.ring(u,v,3.065,.49,.087,'rimrubber','Z',40)
        m.group('Ring ram '+str(i),(0,0,0))
        h=MEET+STROKE
        for u,v in die_centres(y):
            m.cyl(u,v,h,.808,.247,'polished',40)
        m.box(x,y,h+.238,5.93,3.67,.25,'steel',.125)
        m.box(x,y,h+.48,6.84,3.65,1.16,'signal',.188)
        for t in SIDES:
            u=x+1.58*t
            m.cyl(u,y,h+1.58,.874,6.14,'polished',48)
            m.cyl(u,y,h+1.64,1.11,.32,'gun',40)
            for s in SIDES:
                m.box(x+3.14*t,y+s*1.84,h+.61,.84,.61,.89,'signal',.12)
                m.cyl(x+3.14*t,y+2.335*s,h+.5,.566,1.143,'steel',36)
