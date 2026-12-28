"""Polymer Works TL6. Keep the G1 web path, machine beds and pipe centrelines."""
from rubber_line import (LINES, X, SIDES, BELT_Z, LIFT_X, window, platen, console,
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


def servo_controls(m):
    m.group('Calenders / load cells and strip inspection')
    for y in LINES:
        for s in SIDES:
            v=y+s*3.54
            for t in SIDES:
                u=X+t*1.07
                m.cyl(u,v,10.84,.29,.6,'polished',24)
                m.cyl(u,v,11.43,.33,.13,'navyGuard')
            m.box(10.683,v,4.89,.19,.74,3.96,'navyGuard',.065)
            for i in range(8):m.box(10.788,v,5.11+i*.44,.043,.49,.153,'ivoryTrim')
            m.box(14.88,y+2.13*s,1.28,.28,.21,1.55,'signal')
            m.box(14.88,y+2.13*s,2.81,.412,.337,.17,'navyGuard')
            for w in (10.76,11.32):
                m.box(w,y+2.46*s,1.15,.12,.135,2.96,'yellow')
            for i in range(8):
                m.box(11.04,y+2.46*s,1.45+i*.34,.55,.076,.059,'gun')
        m.box(14.88,y,2.831,.326,4.26,.26,'polished',.04)
        m.box(14.88,y,2.758,.19,3.92,.084,'navyGuard')
        for j in range(5):
            m.cyl(14.88,y+(j-2)*.71,2.71,.086,.06,'screenGlass')
        for s in SIDES:
            m.box(-.85,y+s*2.35,6.4,5.82,.23,.15,'steel')
            m.box(-.85,y+s*2.35,6.53,5.16,.19,.045,'pinePress')


def ring_presses(m):
    # Tool faces meet horizontally. The lid turns about a common live shaft at
    # the back of each bed. The 6 cavity centres land on the die centres.
    hx,hz=1.43,2.19
    for i,y in enumerate((9.44,15.37,21.3)):
        m.group('Cure / die base '+str(i))
        plinth(m,4.38,y,6.48,4.67)
        m.box(4.38,y,.49,5.94,4.17,1.2,'pinePress',.18)
        m.box(4.38,y,1.64,6.13,4.27,.27,'steel',.095)
        for j in (-1,0,1):
            for s in SIDES:
                x=4.38+j*1.86
                v=y+.95*s
                m.cyl(x,v,1.91,.814,.089,'polished',40)
                for r in (.642,.335):m.ring(x,v,2,r,.103,'gun','Z',40)
                m.ring(x,v,2.065,.49,.087,'rimrubber','Z',40)
        for s in SIDES:
            v=y+s*2.37
            m.box(hx,v,.113,1.16,.58,2.35,'pinePress',.084)
            m.rod((hx,v-.31,hz),(hx,v+.31,hz),.483,'gun',32)
            m.rod((hx,v+.29*s,hz),(hx,v+.389*s,hz),.34,'polished',28)
            m.box(4.78,v,.11,5.16,.29,3.31,'navyGuard',.07)
            for j in range(18):
                m.box(4.78,v,.58+.148*j,4.92,.33,.057,'steel')
            for x in (2.24,7.32):m.box(x,v,.11,.14,.376,3.58,'signal')
            m.cyl(2.24,v,3.67,.072,.6,'gun')
            for j,k in enumerate(('green','yellow','red')):m.cyl(2.24,v,4.22+.159*j,.09,.14,k)
        console(m,7.86,y-1.78,.11)
        m.group('Ring lid '+str(i),(hx,y,hz))
        m.rod((hx,y-2.18,hz),(hx,y+2.18,hz),.18,'polished',32)
        m.box(hx-.261,y,hz,.322,4.11,5.98,'navyGuard',.104)
        for j in range(9):
            m.box(hx-.468,y+(j-4)*.462,hz+.27,.14,.096,5.44,'steel')
        for j in (-1,0,1):
            for s in SIDES:
                v=y+.95*s
                h=hz+4.38+j*1.86-hx
                m.rod((hx-.116,v,h),(hx-.052,v,h),.812,'polished',44)
                m.ring(hx-.058,v,h,.627,.052,'steel','X',40)
                m.rod((hx-.06,v,h),(hx-.04,v,h),.39,'gun',36)
        for s in SIDES:
            m.box(hx-.253,y+s*1.82,hz+5.94,.35,.416,.27,'polished',.052)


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
                elif name.startswith('Ring lid'):
                    c=(t+index*2)%6
                    key(ob,'rotation_euler',1,pi/2*(smooth(.5,1.85,c)-smooth(2.7,4.05,c)),f)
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
        sc.frame_set(1+24*((2-2*i)%6))
        lid=sc.objects['Ring lid '+str(i)]
        for j in (-1,0,1):
            for s in SIDES:
                point=lid.matrix_world@Vector((0,s*.95,2.95+j*1.86))
                assert (point-Vector((4.38+j*1.86,(9.44,15.37,21.3)[i]+s*.95,2.19))).length<.0001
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
