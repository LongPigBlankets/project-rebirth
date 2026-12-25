"""Twin dispatch sheds and the open steel roof of the machining hall."""
from manufacturing_machines import *
from metals_hall import section
palette.update(workBrick='A95B40',endBrick='A65A40')
W=19.76
BAY=W/2
EAVE=16.71
RISE=4.98
REAR_SLOPE=2.718/7.9
MONITOR_HALF=1.51

def finish():
    for key,mat in matcache.items():
        base=key.split(':')[0]
        ns=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        if base in ('workBrick','endBrick'):
            vec=ns.new('ShaderNodeVectorRotate')
            vec.inputs['Axis'].default_value=(1,1,1) if base=='workBrick' else (1,0,0)
            vec.inputs['Angle'].default_value=-tau/3 if base=='workBrick' else -pi/2
            link(ns.get('Texture Coordinate').outputs['Object'],vec.inputs[0])
            brick=ns.new('ShaderNodeTexBrick')
            link(vec.outputs[0],brick.inputs[0])
            for slot,val in [('Scale',1),('Brick Width',.311),('Row Height',.136),
                             ('Mortar Size',.009),('Mortar Smooth',.003)]:
                brick.inputs[slot].default_value=val
            for slot,val in [('Color1','A05D49'),('Color2','5B352C'),('Mortar','AC9683')]:
                brick.inputs[slot].default_value=(*rgb(val),1)
            ao=next(n for n in ns if n.type=='AMBIENT_OCCLUSION')
            mix=ns.new('ShaderNodeMixRGB')
            mix.inputs[0].default_value=.84
            link(ao.inputs['Color'].links[0].from_socket,mix.inputs[1])
            link(brick.outputs['Color'],mix.inputs[2])
            link(mix.outputs[0],ao.inputs['Color'])
            bump=ns.new('ShaderNodeBump')
            bump.invert=True
            bump.inputs['Distance'].default_value=.013
            link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
            link(brick.outputs['Fac'],bump.inputs['Height'])
            link(bump.outputs[0],bs.inputs['Normal'])
        if base in ('tool','machined','gantry','housing','paving','roofblue','ironcast'):
            bright=base=='machined'
            if bright:
                bs.inputs['Metallic'].default_value=.84
                bs.inputs['Roughness'].default_value=.244
                bs.inputs['Anisotropic'].default_value=.33
            for n in list(ns):
                if n.type=='VALTORGB':
                    for stop,f in zip(n.color_ramp.elements,(.73,1.14)):
                        stop.color=(*(v*f for v in mat.diffuse_color[:3]),1)
                if n.type=='BUMP':n.inputs['Strength'].default_value=.048 if bright else .112
                if n.type=='TEX_NOISE' and bright:
                    v=ns.new('ShaderNodeVectorMath')
                    v.operation='MULTIPLY'
                    v.inputs[1].default_value=(12,.34,.34)
                    link(ns.get('Texture Coordinate').outputs['Object'],v.inputs[0])
                    link(v.outputs[0],n.inputs[0])
        if base=='clear':
            for n in ns:
                if n.type=='MIX_SHADER':n.inputs[0].default_value=.092
                if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.74,.86,.9,1)

def walls(m,*,front_only=False):
    for s in SIDES:
        m.group('Perimeter / %d'%s)
        x=W*s
        intervals=list(range(-58,15,8))+[22,26,34,38,46]
        for j,(a,b) in enumerate(zip(intervals,intervals[1:])):
            if front_only and a>=14:break
            y=(a+b)/2
            span=b-a
            # Only the mating slot interrupts the wall plane.
            high=11.094 if j>=9 else EAVE
            slot=y in (-30,30)
            if slot and getattr(m,'split_receivers',False):
                m.begin_receiver(s,y)
            base=4.38 if slot else 2.774
            wide=(s,y) in getattr(m,'wide_stations',())
            if wide:
                # The existing lintel at 6.24 m carries the roof above the opening.
                base=6.24
                for q in SIDES:
                    m.box(x,y+q*3.51,.11,.224,.98,2.664,'workBrick')
                    m.box(x,y+q*3.51,2.774,.207,.98,base-2.774,'ivory')
                    m.box(x,y+q*3.02,.11,.3,.11,base-.11,'steel')
                m.box(x,y,.11,.222,6.04,.90,'workBrick')
            elif slot:
                for q in SIDES:
                    m.box(x,y+q*2.842,.11,.224,2.316,2.664,'workBrick')
                    m.box(x,y+q*2.878,2.774,.207,2.244,1.606,'ivory')
                    m.box(x,y+q*1.706,2.774,.298,.092,1.606,'steel')
                m.box(x,y,.11,.222,3.369,.901,'workBrick')
                m.box(x,y,4.277,.29,3.529,.103,'steel')
            else:
                m.box(x,y,.11,.234,span,2.664,'workBrick')
                m.box(x,y,.11,.333,span,.269,'concrete')
            lights=[(y,4.63 if slot else 3.13,span-1.173,1.28 if slot else 2.47,9 if span==8 else 4,2 if slot else 3)]
            if wide:lights=[(y,6.92,span-1.173,1.89,9,2)]
            if j<9:lights.append((y,11.86,6.827,2.36,7,2))
            open_wall(m,s,x,a,b,base,high,'ivory',lights)
            if slot and getattr(m,'split_receivers',False):
                m.end_receiver(s)
            m.box(x,y,high,.398,span,.167,'gun')
            m.box(x,a+.06,.11,.415,.247,high,'steel')
            if j<9:
                for h in (11.64,14.45):
                    m.box(x+s*.124,y,h,.12,8,.146,'roofblue')
                # Flanges and base plates on the portal posts leave the crane walk clear.
                v=y-3.94
                m.box(x-.069*s,v,.111,.616,.613,.238,'iron')
                for d in SIDES:
                    m.box(x,v+d*.123,.35,.48,.061,high-.35,'gun')
                m.box(x-.04*s,v,EAVE-.474,.541,.578,.47,'graphite')
            if j>=9:
                m.box(s*(W-.4),a+.06,.11,.52,.44,11.38,'iron')
        if front_only:continue
        # The truss at Y=30 bears on a header above the attachment opening.
        m.box(s*(W-.4),30,6.24,.489,8.472,.491,'iron')
        m.box(s*(W-.4),30,6.73,.418,.425,4.76,'gun')
        for y in (14,22,30,38,46):
            m.beam(((W-.4)*s,y,9.33),((W-2.41)*s,y,11.54),.23,.239,'gun')
        m.box(x,46,.11,.464,.367,11.147,'steel')

def truss(m,y,half,z,rise,x=0):
    m.box(x,y,z-.23,half*2,.234,.23,'gun')
    for s in SIDES:
        m.beam((x,y,z+rise),(x+half*s,y,z),.214,.245,'steel')
        if half==W and s>0 and y>-58:
            # Two unbraced transfer windows within the web. A rigid header
            # and three doubled posts carry loads around the conveyor paths.
            for a in (2.54,6.895,11.25):
                height=rise*(1-a/W)
                m.box(a,y,z-.1,.197,.255,height+.156,'gun')
                for h in (z,18.84):
                    m.box(a,y,h-.081,.367,.318,.193,'steel')
            m.box(6.895,y,18.798,8.896,.22,.179,'gun')
            for a,b in ((0,2.54),(11.25,15.808),(15.808,W)):
                m.beam((a,y,z+rise*(1-a/W)),(b,y,z-.117),.131,.144,'steel')
            m.box(0,y,z,.11,.135,rise,'steel')
            m.box(15.808,y,z,.11,.135,rise*.2,'steel')
            continue
        for j in range(5):
            a=x+half*j*s/5
            b=x+half*(j+1)*s/5
            h=z+rise*(1-j/5)
            m.beam((a,y,h),(b,y,z-.14),.113,.125,'gun')
            if j or s==1:m.box(a,y,z,.094,.143,h-z,'steel')

def pitch(m,c,y,w,l,h,rise,skin='roofblue'):
    angle=atan2(rise,w)
    for s in SIDES:
        mid=c+s*w*.5
        m.rot(mid,y,h+rise*.5,hypot(w,rise),l,.144,skin,(0,s*angle,0))
        for i in range(ceil(l/.524)):
            v=y-l*.5+i*.524
            m.rot(mid,v,h+.094+rise*.5,hypot(w,rise),.068,.055,'galv' if i%11==0 else skin,(0,s*angle,0))
        for v in (y-l/2,y+l/2):
            m.rot(mid,v,h+rise*.5,hypot(w,rise)+.052,.18,.35,'steel',(0,s*angle,0))
        m.box(c+w*s,y,h-.053,.075,l,.103,'steel')
    m.box(c,y,h+rise+.077,.528,l,.158,'galv',.071)

def open_frame(m):
    # Trusses bear directly over the facade posts. No roof panels or hidden skin.
    m.group('Machining hall / open roof frame')
    for y in (*range(-58,14,8),13.285):
        truss(m,y,W,EAVE,RISE)
        if y>13:
            for s in SIDES:
                m.box(s*W,13.653,16.367,.39,1.113,.29,'graphite')
                m.beam((s*W,14,15.59),(s*W,13.25,16.42),.135,.153,'steel')
        for s in SIDES:
            m.box(s*(W-.06),y,EAVE-.05,.57,.624,.166,'steel')
            for i in ([4] if s>0 and y>-58 else range(1,5)):
                x=s*W*i/5
                h=EAVE+RISE*(1-i/5)
                for q in SIDES:
                    m.box(x,y+q*.127,h-.194,.301,.041,.262,'gun')
                    m.box(x,y+q*.127,EAVE-.227,.312,.041,.282,'steel')
                    for z in (EAVE-.092,h-.071):
                        m.rod((x,y+q*.145,z),(x,y+q*.181,z),.039,'galv',6)
    # Ridge and longitudinal ties span the 8 m bays. Sparse bracing leaves
    # the assembly line visible between the open trusses.
    for i in (-4,-2,0,2,4):
        x=W*i/5
        z=EAVE+RISE*(1-abs(i)/5)+.098
        m.box(x,-22.3575,z,.122,71.575,.193,'gun')
        m.box(x,-22.3575,z+.192,.226,71.575,.046,'steel')
    for s in SIDES:
        for start in (-50 if s>0 else -58,6):
            for q in SIDES:
                half=4 if start<0 else 3.6425
                m.rod((s*W,start+half+q*half,EAVE+.099),
                      (s*W*.4,start+half-q*half,EAVE+RISE*.6+.099),.053,'graphite')

def roof(m):
    open_frame(m)
    for s in SIDES:
        x=s*BAY
        m.group('High bay roof / %d'%s)
        # The east receiving room replaces the leading roof bay.
        start=22 if s>0 else 14
        z=11.59+BAY*REAR_SLOPE
        dz=z-14.308
        for v in range(start,47,8):
            truss(m,v,BAY,11.491,BAY*REAR_SLOPE,x)
            if s<0:m.box(0,v,.11,.439,.433,11.45,'gun')
        run=BAY-.163
        pitch(m,x,(start+46)/2,run,46.62-start,z-run*REAR_SLOPE,run*REAR_SLOPE)
        for v in (start,46):
            section(m,x,v,.173,[(-BAY,11.49),(BAY,11.49),(0,z)],'ivory')
            for j in range(-24,25):
                m.box(x+.39*j,v,11.5,.063,.214,z-11.54-.39*REAR_SLOPE*abs(j),'ivory')
        mid=(start+46)/2
        for t in SIDES:
            u=x+t*1.318
            m.box(u,mid,13.654+dz,.221,44-start-2,.516,'steel')
            count=3 if s>0 else 4
            length=(42-start)/count
            for j in range(count):
                a=start+2+length*j
                open_wall(m,t,u,a,a+length,14.17+dz,15.79+dz,'tank',
                          [(a+length/2,14.348+dz,length-.453,1.21,9,1)])
        rise=MONITOR_HALF*REAR_SLOPE
        for v in (start+2,44):
            section(m,x,v,.159,[(-1.32,13.79+dz),(0,14.304+dz),(1.32,13.79+dz),
                                  (1.32,15.82+dz),(0,15.814+rise+dz),(-1.32,15.82+dz)],'ivory')
            for j in range(-6,7):
                dx=j*.193
                m.box(x+dx,v,14.29+dz-abs(dx)*REAR_SLOPE,.038,.203,1.941,'ivory')
        pitch(m,x,mid,MONITOR_HALF,42.61-start,15.814+dz,rise)
        for v in ((25,33,41) if s>0 else (19,29,39)):
            u=x+s*(4.398+BAY-7.9)
            m.rot(u,v,12.93,1.91,1.855,.166,'gun',(0,s*.331,0))
            m.cyl(u,v,12.641,.684,.553,'steel',32)
            m.cyl(u,v,13.194,.496,.693,'galv',32)
            for j in range(4):m.cyl(u,v,13.369+.125*j,.571,.074,'gun',32)
            m.cyl(u,v,13.892,.607,.159,'silver',32,.365)
    from manufacturing_rain import gutters
    gutters(m,W,BAY,REAR_SLOPE)

def dispatch(m):
    m.group('High bay portals')
    for t in SIDES:
        y=30+t*16
        for s in SIDES:
            x=7.89*s
            for q in SIDES:
                u=x+6.46*q
                if q==s:
                    outer=x+q*7.881
                    w=W-abs(outer)
                    m.box(outer+s*w/2,y,.11,w,.229,2.648,'endBrick')
                    wall(m,outer+s*w/2,y,2.75,w,8.76,'ivory',False,False)
                m.box(u,y,.11,2.842,.229,2.648,'endBrick')
                wall(m,u,y,2.75,2.835,8.76,'ivory',False,False)
                m.box(x+5*q,y,.11,.264,.453,8.09,'iron')
                for j in range(5):
                    m.box(x+5*q,y,.11+j*.369,.323,.492,.187,'yellow')
            wall(m,x,y,8.09,10.13,3.403,'ivory',False,False)
            m.box(x,y+t*.19,7.879,10.39,.58,.663,'gun',.054)
            for j in range(4):m.box(x,y+t*.103,7.177+j*.177,9.82,.088,.155,'steel')
            if t==1:
                m.box(x,y,.11,9.77,.125,7.07,'zincpanel')
                for j in range(39):m.box(x,y+.092,.131+j*.18,9.744,.092,.042,'steel')
    for s in SIDES:
        x=7.89*s
        m.group('Dispatch / '+('lorry' if s>0 else 'pickup'))
        h=1.601 if s>0 else .944
        m.box(x,48.52,.11,10.21,5.04,h-.11,'concrete',.08)
        m.box(x,48.51,h-.104,10.226,5.054,.117,'gun')
        for q in SIDES:
            rail(m,(x+4.93*q,46.4,h),(x+4.93*q,50.95,h))
            for j in range(2):
                m.box(x+q*(.56+j*3.13),51.094,.27,.349,.226,h-.286,'rubber')
            for j in range(3):
                m.box(x+q*(.46+4.144*j/2),55.65,.11,.124,8.52,.014,'yellow')
            m.beam((x+q*5.01,46,4.267),(x+q*5.01,49.25,6.16),.174,.188,'steel')
            m.box(x+q*5.01,47.92,6.078,.174,3.84,.172,'gun')
        m.rot(x,47.91,6.3,10.329,3.742,.159,'roofblue',(-.055,0,0))
        for j in range(31):
            m.rot(x-5.028+j*.334,47.91,6.391,.059,3.75,.049,'steel',(-.055,0,0))
        for u in (-2.13,2.13):
            m.box(x+u,50.416,h,.063,1.206,.039,'yellow')
            for v in (52,58):
                m.cyl(x+u,v,.11,.116,.87,'yellow')
                m.cyl(x+u,v,.659,.119,.176,'iron')
        # Dock signals, bump strips, side boxes and working lights.
        for q in SIDES:
            a=x+q*5.631
            m.box(a,46.206,h+.207,.56,.211,1.17,'gun',.048)
            for j in range(2):
                m.rod((a,46.3,h+.63+j*.387),(a,46.386,h+.63+j*.387),
                      .144,'red' if j else 'viridian',24)
            m.box(x+q*3.278,46.383,5.699,.93,.43,.242,'iron')
            m.box(x+q*3.278,46.421,5.665,.778,.345,.05,'lamp')
            m.box(x+q*3.678,50.938,h-.009,2.31,.188,.034,'yellow')
        # Levellers run from the end of each test track up to the dock.
        m.rot(x,43.5,(1.03+h)/2-.053,3.46,hypot(5,h-1.03),.116,'steel',(atan2(h-1.03,5),0,0))
        for q in SIDES:
            m.beam((x+q*1.72,41,.924),(x+q*1.72,46,h-.11),.13,.173,'gun')
            for j in range(4):
                m.box(x+q*1.72,41.5+j,.11,.135,.125,.81+(h-1.03)*(j+.5)/5,'steel')
        m.box(x,16,7.28,6.74,.283,.169,'steel')
        for q in SIDES:
            m.cyl(x+q*3.1,16,7.4,.043,5.127,'gun')
            m.lamp(x+q*2.17,16,7.044,690)
        m.box(x,16,7.25,6.54,.249,.061,'lamp')

def office(m):
    m.group('Foreman office')
    x=12.356
    for s in SIDES:
        u=x+3.14*s
        m.box(u,3.12,.11,.228,9.39,2.89,'workBrick')
        open_wall(m,s,u,-1.575,7.815,3,7.594,'ivory',[(3.12,4.32,8.293,2.291,9,3)])
    m.box(x,7.815,.11,6.34,.197,7.473,'ivory')
    m.box(x,3.12,3.43,6.31,9.348,.203,'concrete')
    m.box(x-1.415,-1.575,.11,3.43,.22,3.32,'endBrick')
    m.box(x+1.713,-1.575,.11,2.838,.22,1.22,'endBrick')
    open_wall(m,0,-1.575,x+.3,x+3.13,1.33,3.43,'ivory',[(x+1.686,1.537,2.37,1.52,4,2)])
    m.lamp(x-.718,2.256,7.335,260)
    open_wall(m,0,-1.575,x-3.13,x+1.424,3.43,7.596,'ivory',[(x-.77,4.32,3.932,2.29,5,3)])
    for dx,z in ((2.09,3.633),(-1.47,.11)):
        m.box(x+dx,-1.716,z,1.34,.12,2.365,'iron')
        m.box(x+dx,-1.806,z+.076,1.152,.079,2.21,'duck')
        m.box(x+dx+.42,-1.879,z+1.04,.135,.083,.151,'brass')
    m.box(x+2.26,-1.672,5.996,1.73,.18,1.59,'ivory')
    m.box(x+2.937,-1.672,3.43,.331,.18,2.579,'ivory')
    m.box(x,3.12,7.595,6.689,9.815,.195,'roofblue')
    for i in range(24):m.box(x-3.22+i*.28,3.12,7.784,.043,9.819,.066,'galv')
    m.box(x-3.285,3.12,7.524,.225,9.83,.222,'gun')
    m.cyl(x-3.296,-1.432,.117,.091,7.429,'steel')
    m.cyl(x+.64,5,7.787,.57,.65,'gun')
    m.cyl(x+.64,5,8.43,.682,.123,'silver')
    for v in (-.81,1.54,4.47):
        m.box(x-.861,v,3.633,2.81,.81,.763,'wood')
        m.box(x-1.35,v,4.4,.8,.484,.555,'gun',.047)
    deck(m,13.675,15.225,-3.249,-1.652,3.633,'lr')
    for u in (13.775,15.125):
        m.box(u,-3.114,.11,.121,.122,3.414,'gun')
        m.beam((u,-3.17,3.48),(u,-8.87,.16),.131,.211,'graphite')
        rail(m,(u,-3.189,3.655),(u,-8.88,.206))
    for j in range(20):
        v=-3.39-.279*j
        m.box(14.45,v,3.564-j*.176,1.501,.309,.069,'steel')
        m.box(14.45,v-.151,3.564-j*.176,1.502,.037,.077,'yellow')

def halls(m):
    walls(m)
    roof(m)
    office(m)
    dispatch(m)
