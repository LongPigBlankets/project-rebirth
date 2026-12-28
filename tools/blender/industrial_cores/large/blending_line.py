"""A2. Metres, south entry. Drum and stationary heads use a common diagonal datum."""
from oil_services import *
from refinery_utilities import rear_lights
from math import sqrt,atan2,tau,sin,cos,pi

palette.update(pineMix='255542',faded='446955',drumSkin='E1DCCE',mixRoof='386D76',
               labelBlue='315D88',milkJug='F3F0DE',sacking='DCC9A7',sackTie='968664')
metals.update(['pineMix','faded','drumSkin','mixRoof'])
ORIGIN=Vector((-2,-3,0))
ANGLE=atan2(6,5)
TURN=Matrix.Rotation(ANGLE,3,'Z')
H=4.45

def coated_surfaces():
    """Local panel grain in the study and matching shared map families in Godot."""
    for key in ('mixRoof','duck','drumSkin','faded','pineMix'):
        mat=matcache[key]
        sheet=key in ('mixRoof','duck')
        mat['industrial_family']=4 if sheet else 7
        ns=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=.27 if sheet else .15
        bs.inputs['Roughness'].default_value=.51 if sheet else .46
        bs.inputs['Coat Weight'].default_value=.11 if sheet else .19
        bs.inputs['Coat Roughness'].default_value=.37
        grain=next(n for n in ns if n.type=='TEX_NOISE')
        grain.inputs['Scale'].default_value=2.9
        scale=ns.new('ShaderNodeVectorMath')
        scale.location=(-910,235)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.51,3.1,1.2) if sheet else (1.72,1.72,.55)
        link(ns.get('Texture Coordinate').outputs['Object'],scale.inputs[0])
        link(scale.outputs[0],grain.inputs['Vector'])
        remap=ns.new('ShaderNodeMapRange')
        remap.location=(-190,-305)
        for i,v in enumerate((.28,.72,bs.inputs['Roughness'].default_value-.13,
                                bs.inputs['Roughness'].default_value+.13),1):
            remap.inputs[i].default_value=v
        link(grain.outputs[0],remap.inputs[0])
        link(remap.outputs[0],bs.inputs['Roughness'])
        stops=next(n for n in ns if n.type=='VALTORGB').color_ramp.elements
        for e,k in zip(stops,(.68,1.16)):
            e.color=(*[min(1,v*k) for v in mat.diffuse_color[:3]],1)

def local(x,y=0,z=H):
    return ORIGIN+TURN@Vector((x,y,z))

def rotary(m):
    # Model in the shaft's rest frame. Only a rotor's local X angle changes.
    speeds={}
    def rotator(label,pivot,factor):
        speeds[label]=factor
        m.group(label,pivot)
    def roll(x,r,d,k,v=0,z=H,n=96):
        m.rod((x-d/2,v,z),(x+d/2,v,z),r,k,n)
    def teeth(v,z,r,n,width,offset=0):
        for j in range(n):
            a=j*tau/n+offset
            m.rot(.6,v+r*cos(a),z+r*sin(a),width,.122,.088,'steel',(a,0,0))
    old=set(m.parts)
    rotator('Mixing drum',(0,0,H),1)
    roll(0,3,26,'drumSkin')
    for j in range(-6,7):
        roll(j*2,3.012,.032,'brushed')
    for j in range(12):
        a=j*tau/12
        m.rot(0,3*cos(a),H+3*sin(a),25.96,.024,.034,'galv',(a,0,0))
        for x in (-11.72,-5.62,5.62,11.72):
            m.rod((x,2.995*cos(a),H+2.995*sin(a)),(x,3.04*cos(a),H+3.04*sin(a)),.042,'steel',6)
    # Asymmetric inspection cover and balance plates make rotation legible.
    for j in range(3):
        a=j*tau/3+2.65
        x=(-4.4,3.94,9.73)[j]
        def plate(r,d,w,h,k):
            m.rot(x,r*cos(a),H+r*sin(a),w,d,h,k,(a,0,0))
        plate(3.02,.105,1.37,.81,'iron')
        plate(3.083,.046,1.25,.69,'faded')
        for t in SIDES:
            for u in (-.51,0,.51):
                p=Vector((x+u,3.10*cos(a)-t*.275*sin(a),H+3.10*sin(a)+t*.275*cos(a)))
                m.rod(p,p+Vector((0,.046*cos(a),.046*sin(a))),.038,'silver',6)
    for s in SIDES:
        roll(s*12.77,3.06,.172,'brushed')
        roll(s*8,3.09,1.7,'pineMix')
        roll(s*8,3.15,.67,'brushed')
        for q in SIDES:roll(s*8+q*.825,3.119,.068,'faded')
    roll(.6,3.19,.68,'gun')
    roll(.6,3.30,.52,'iron')
    teeth(0,H,3.357,96,.47)
    for j in range(48):
        a=tau*j/48
        roll(.6,.054,.744,'galv',3.12*cos(a),H+3.12*sin(a),8)
    # The pinion has one sixth as many teeth. Phase the teeth halfway into the gaps.
    dz=-1.50
    v=-sqrt(3.92**2-dz**2)
    z=H+dz
    a=atan2(dz,v)
    rotator('Drum pinion',(.6,v,z),-6)
    roll(.6,.50,.59,'gun',v,z,48)
    teeth(v,z,.56,16,.52,a+(pi+96*a)/16)
    roll(1.55,.183,3.42,'steel',v,z,32)
    m.group('Drive / reducer and motor')
    m.box(1.93,v,.11,5.93,2.1,.47,'concrete',.09)
    m.box(1.93,v,.58,5.53,1.84,.21,'gun')
    for u in (-.09,1.3,3.48,4.3):
        m.box(u,v,.79,.45,1.01,z-1.03,'steel',.045)
    for u in (-.09,1.3):roll(u,.41,.47,'faded',v,z,32)
    m.box(2,v,.8,1.02,1.16,z-.21,'pineMix',.14)
    drive(m,3.7,v,z,'pineMix',2.12,.642)
    m.box(.6,v-.801,z-.86,1.48,.059,1.36,'ochre')
    for j in range(13):m.box(.6,v-.836,z-.72+j*.086,1.21,.026,.048,'iron')
    for q in SIDES:m.box(.6+q*.65,v-.8,.79,.099,.108,z-1.61,'gun')
    # Each tyre is tangent to two bearing rollers. Ratio 3.15 / .63 = 5.
    for x in (-8,8):
        m.group('Drive / trunnion bases')
        m.box(x,0,.11,2.8,6.53,.49,'concrete',.06)
        m.box(x,0,.6,2.54,6.2,.11,'gun')
        for s in SIDES:
            y=s*2.12
            z=H-sqrt(3.78**2-y*y)
            rotator('Trunnion %s %s'%(x,s),(x,y,z),-5)
            roll(x,.63,1.06,'brushed',y,z,48)
            roll(x,.211,2.22,'steel',y,z,32)
            m.group('Drive / bearing caps')
            for q in SIDES:
                u=x+q*.84
                m.box(u,y,.71,.5,1.09,z-.71,'iron',.068)
                roll(u,.37,.48,'faded',y,z,32)
                roll(u+q*.254,.24,.06,'gun',y,z,24)
    for s in SIDES:
        m.group('Hood / inlet' if s>0 else 'Hood / discharge')
        x=s*13.98
        roll(x,3.12,1.91,'jacket',n=16)
        for q in SIDES:roll(x+.898*q,3.172,.092,'steel',n=16)
        for j in range(16):
            a=j*tau/16
            m.rod((x-.9,3.10*cos(a),H+3.10*sin(a)),(x+.9,3.10*cos(a),H+3.10*sin(a)),.048,'galv')
        for q in SIDES:
            m.box(x,q*2.12,.11,2.37,1.03,.48,'concrete',.028)
            m.box(x,q*2.12,.59,1.74,.39,1.92,'graphite')
        if s<0:
            m.box(-15.96,0,2.26,2.31,3.33,2.84,'drumSkin',.074)
            deck(m,-17.59,-15,-2.7,2.7,2.21,'fb')
            for q in SIDES:
                rail(m,(-17.59,q*2.7,2.21),(-17.59,q*.844,2.21))
                for u in (-17.38,-15.29):m.box(u,2.48*q,.11,.185,.185,2.04,'steel')
            for j in range(11):
                for q in SIDES:m.box(-17.126,q*1.14,2.64+j*.139,.041,.746,.062,'iron')
    for name in set(m.parts)-old:
        # Store all vertices on their own pivots before posing them together.
        m.pivots.setdefault(name,(0,0,0))
    return {n:(ORIGIN+TURN@Vector(m.pivots[n]),speeds.get(n,0)) for n in set(m.parts)-old}

def trunk(m,a,b,w,d):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    left=Vector((-axis.y,axis.x,0)).normalized()
    top=axis.cross(left)
    def sleeve(p,q,width,depth,k):
        m.m.solid([[c+left*i*width/2+top*j*depth/2 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for c in (p,q)],k)
    sleeve(a,b,w,d,'jacket')
    for i in range(ceil((a-b).length/1.6)):
        p=a.lerp(b,i/ceil((a-b).length/1.6))
        sleeve(p,p+axis*.061,w+.068,d+.08,'steel')

def tower(m,feed=True):
    xs=(-15.8,-9.7,-3.6)
    y=20.5
    m.group('Silos / frame')
    for i,x in enumerate(xs):
        frame(m,x-2.96,x+2.96,y-3,y+3,[6.1,11.4,21.3,31.55],ends=(0,) if i==0 else ())
    for h in (6.1,11.4,31.55):
        deck(m,-19,-.45,y-4.33,y-3,h,'flr')
        deck(m,-19,-.45,y+3,y+4.34,h,'bl')
        deck(m,-19,-17.99,y-3,y+3,h,'l')
        deck(m,-1.43,-.45,y-3,y+3,h,'')
        if h<30:
            for x in xs:
                for side in SIDES:deck(m,x+side*2.82-.33,x+side*2.82+.33,y-3,y+3,h,'')
        else:deck(m,-17.99,-1.43,y-3,y+3,h,'')
    m.group('Silos / switchback')
    stairs(m,.63,y+1.47,31.55,12)
    for j in range(1,12):
        z=.11+j*(31.55-.11)/12
        for q in SIDES:
            m.box(.63+q*1.046,y+1.47,z-.14,.116,5.55,.154,'graphite')
    m.group('Silos / collector')
    trunk(m,(-16.32,y,4.92),(-3.3,y,4.92),1.1,1.12)
    for x in xs:
        name='Feed silo '+str(xs.index(x)+1)
        m.group(name)
        # Round outlet, conical hopper, barrel and shallow roof total 25 m.
        m.cyl(x,y,6.25,.34,4.9,'jacket',64,2.5)
        m.cyl(x,y,11.15,2.5,7.93,'drumSkin',64)
        m.cyl(x,y,19.08,2.5,3.78,'pineMix',64)
        m.cyl(x,y,22.86,2.5,7.96,'drumSkin',64)
        m.cyl(x,y,30.82,2.5,.43,'jacket',64,.41)
        m.group('Silos / mounts and stiffeners')
        for z in (11.22,15.17,19.08,22.86,26.82,30.78):
            m.ring(x,y,z,2.504,.042,'galv',n=64)
        for j in range(16):
            a=tau*j/16
            m.cyl(x+2.497*cos(a),y+2.497*sin(a),11.21,.024,19.56,'brushed',8)
        for q in SIDES:
            for s in SIDES:
                m.box(x+q*1.53,y+s*2.63,10.92,.47,.974,.54,'gun',.06)
        m.box(x,y,5.39,.94,.92,.89,'steel',.124)
        m.cyl(x,y,6.17,.421,.14,'pineMix',36)
        drive(m,x+.92,y,5.84,'pineMix',.66,.24)
        m.cyl(x,y,31.14,.36,.86,'inox',24)
        m.box(x,y,31.8,1.82,1.49,1.28,'jacket',.18)
        m.box(x,y,31.6,2.04,1.58,.24,'gun')
        for j in range(6):m.box(x,y-.752,32.04+.105*j,1.06,.03,.054,'steel')
        m.box(x,y+1,31.54,.85,2,.18,'steel')
    m.group('Silos / top distribution')
    trunk(m,(-16.32,y+1.74,32.24),(-3.3,y+1.74,32.24),.75,.8)
    for x in xs:trunk(m,(x,y+1.74,32.24),(x,y,32.24),.64,.68)
    m.box(-3.6,26,0.11,1.51,1.68,32.96,'faded',.17)
    for z in range(1,33,3):
        m.box(-3.6,26,z,1.64,1.79,.109,'steel')
        m.box(-3.6,24.95,z,1.13,1.44,.136,'graphite')
    trunk(m,(-3.6,26,32.24),(-3.6,y+1.74,32.24),.91,.82)
    if not feed:return
    # The feed conveyor ends at the fixed inlet hood, clear of the driving tyre.
    m.group('Silos / feed conveyor')
    trunk(m,(-3.6,y,4.92),(-3.6,14,4.92),1.06,.86)
    a=Vector((-3.6,14,4.92)); b=local(14.11,0,7.97)
    trunk(m,a,b,1.06,.86)
    m.cyl(b.x,b.y,7.36,.46,.63,'steel')
    for f in (0,.38,.75):
        u=a.lerp(b,f)
        m.box(u.x,u.y,.11,.22,.22,u.z-.48,'gun')
        m.box(u.x,u.y,.11,.53,.52,.34,'concrete')

def canopy(m,x,y,w,d,h):
    for s in SIDES:
        u=x+s*(w/2-.28)
        for q in SIDES:
            v=y+q*(d/2-.24)
            m.box(u,v,.11,.37,.37,.25,'concrete')
            m.box(u,v,.36,.14,.14,h-.36,'graphite')
            m.beam((u,v,h-.98),(u-s*.88,v,h-.13),.09,.1,'steel')
        m.box(u,y,h-.22,.155,d,.22,'iron')
        m.box(x,y+s*(d/2-.24),h-.15,w,.145,.148,'gun')
    m.rot(x,y,h+.145,w,d,.113,'mixRoof',(.039,0,0))
    for j in range(ceil(w/.31)):
        m.rot(x-w/2+.12+j*.31,y,h+.218,.05,d,.057,'duck',(.039,0,0))
    m.box(x,y-d/2,h-.079,w,.14,.164,'galv')
    m.cyl(x+.28-w/2,y-d/2,.11,.062,h-.05,'steel')

def packing(m):
    m.group('Packing / grading and gantry')
    trunk(m,local(-17,0,3.84),(-13,-22.9,2.5),1.14,.79)
    m.box(-13,-23.27,.11,3.66,1.77,.26,'gun')
    m.box(-13,-23.27,.37,3.09,1.56,2.43,'drumSkin',.132)
    for x in (-14,-13,-12):
        m.box(x,-24.16,.7,.73,.28,1.68,'gun')
        m.box(x,-24.32,1.9,.46,.07,.27,'cool')
    for s in SIDES:m.box(-13+s*.91,-20,.11,.143,.143,3.18,'iron')
    m.box(-13,-20,2.99,2.03,.178,.185,'steel')
    m.group('Packing / bagged mineral')
    canopy(m,-13.1,-25.61,8.8,6.16,3.82)
    for x in (-16,-13.25,-10.5):
        for y in (-27.15,-25.2):
            for u in (-.97,0,.97):m.box(x+u,y,.11,.13,1.65,.16,'wood')
            for j in range(7):m.box(x,y+(j-3)*.247,.27,2.34,.21,.074,'pine')
            for l in range(7):
                for j in range(3):
                    for q in SIDES:
                        u=x+(j-1)*.735+m.rand.uniform(-.045,.045)
                        v=y+q*.405+m.rand.uniform(-.025,.025)
                        z=.345+l*.254
                        m.m.solid([[(u+rx*cos(tau*k/16),v+ry*sin(tau*k/16),z+dz) for k in range(16)]
                                   for dz,rx,ry in [(0,.31,.34),(.053,.376,.397),(.14,.385,.419),(.23,.374,.388),(.262,.304,.331)]],m.vary('sacking'))
                        m.box(u,v-.39,z+.119,.58,.03,.019,'sackTie')
    filling(m)

def filling(m,trim=0):
    m.group('Filling / paint and detergent')
    canopy(m,13.69,-24.48-trim/2,8.76,7.03-trim,4.51)
    m.box(13.69,-21.51-trim,.11,6.78,.17,4.28,'drumSkin')
    for i in (-1,1):
        x=13.75+i*1.99
        m.box(x,-23.66,.11,2.92,2.03,1.08,'jacket',.086)
        m.box(x,-24.66,1.15,3.85,.85,.27,'steel')
        m.box(x,-24.66,1.42,3.85,.71,.06,'iron')
        for q in SIDES:
            m.box(x+q*.942,-23.8,1.15,.081,.08,1.88,'gun')
            m.box(x+q*1.52,-24.66,.11,.12,.62,1.06,'gun')
        m.box(x,-24.1,2.92,2.13,1.34,.244,'brushed',.061)
        # The feed enters a socket on the fixed filling head.
        m.cyl(x,-23.88,3.14,.144,.18,'steel')
        collar(m,x,-23.88,3.29,.159,'inox',.056,8)
        for j in (-1,0,1):
            m.cyl(x+j*.48,-24.62,2.28,.063,.69,'inox')
        for j in range(7):
            u=x+(j-3)*.49
            if i<0:
                m.cyl(u,-24.66,1.48,.214,.46,'milkJug')
                for z in (1.48,1.91):m.cyl(u,-24.66,z,.225,.038,'steel')
                m.cyl(u,-24.66,1.62,.218,.12,'labelBlue' if j%2 else 'red')
            else:
                m.box(u,-24.66,1.48,.401,.27,.431,'milkJug',.041)
                m.box(u,-24.66,1.911,.398,.27,.11,'milkJug',.042,.64)
                m.cyl(u+.061,-24.66,2.016,.077,.07,'labelBlue')
                m.roundpipe([(u-.159,-24.66,1.91),(u-.159,-24.66,2.076),(u-.046,-24.66,2.076),(u-.046,-24.66,1.94)],.026,'milkJug')

def mixer(m,x,y):
    vessel(m,x,y,.29,1.907,5.65,'brushed','inox',.91)
    collar(m,x,y,5.83,.473,'steel',.208)
    m.cyl(x,y,5.93,.362,.69,'pineMix',36)
    m.cyl(x,y,6.62,.429,1.06,'pineMix',32)
    for q in range(18):
        a=q*tau/18
        m.cyl(x+.428*cos(a),y+.428*sin(a),6.74,.037,.87,'faded',6)
    collar(m,x,y,6.63,.457,'galv',.084)
    m.cyl(x,y,7.66,.46,.14,'pineMix',36)
    m.box(x+.41,y,6.86,.34,.47,.44,'pineMix',.044)
    m.cyl(x-.58,y-.81,5.41,.431,.33,'inox')
    collar(m,x-.58,y-.81,5.76,.48,'gun',.089)
    m.cyl(x-.58,y-.81,5.8,.399,.074,'silver')
    for q in SIDES:
        m.box(x+q*1.26,y-.96,.29,.24,.24,1.94,'gun')

def liquids(m):
    m.group('Liquid yard / containment and access')
    m.box(3,-17.6,.109,12.41,13.52,.18,'concrete')
    for s in SIDES:
        m.box(3+6.14*s,-17.6,.284,.137,13.52,.32,'stone')
        m.box(3,-17.6+6.7*s,.284,12.36,.153,.32,'stone')
        for y in (-23.1,-17.76,-11.38):
            m.box(3+s*.93,y,.28,.158,.158,4.86,'gun')
            m.beam((3+s*.93,y,4.1),(3,y,5.02),.1,.12,'gun')
    deck(m,2,4,-23.42,-11.16,5.14,'lr')
    # A landing with an open approach, flanked by handrails.
    for j in range(26):
        m.box(3,-29.3+(j+.5)*.226,.11+(j+1)*5.03/26-.069,1.67,.239,.069,'galv')
    for s in SIDES:
        x=3+s*.819
        m.beam((x,-29.3,.11),(x,-23.42,5.06),.119,.147,'graphite')
        rail(m,(x,-29.3,.19),(x,-23.42,5.14))
    for i,x in enumerate((0,6)):
        for j,y in enumerate((-21,-14.26)):
            m.group('Liquid mixer %d'%(2*i+j))
            mixer(m,x,y)
            run(m,[(x+.78,y+.42,5.56),(x+.78,y+.42,6.19),(x+.78,y+2.55,6.19),(x+.78,y+2.55,4.54)],.118)
            run(m,[(x,y,1.28),(x,y,.876),(x,y-2.31,.876),(x,y-2.31,1.13+j*.46)],.114)
    for j,y in enumerate((-21,-14.26)):
        z=1.13+j*.46
        m.group('Liquid yard / product lines')
        if j:
            run(m,[(0,y-2.31,z),(8.37,y-2.31,z),(8.37,-23.74,z),(8.37,-23.74,.82),
                   (6.42,-23.74,.82),(6.42,-26.51,.82),(6.42,-26.51,1.05),(7.34,-26.51,1.05)],.112)
        else:
            run(m,[(0,y-2.31,z),(6.92,y-2.31,z),(6.92,-25.08,1.05),(7.34,-25.08,1.05)],.112)
        for x in (0,6):
            tee(m,x,y-2.31,z,.156)
        for x in (1,5):
            m.box(x,y-2.31,.29,.102,.125,z-.36,'steel')
        m.group('Liquid yard / overhead headers')
        run(m,[(.78,y+2.55,4.54),(8.52,y+2.55,4.54),(8.52,y+2.55,2.22),(8.52,y,2.22),(7.82,y,2.22)],.136)
        for x in (.78,6.78):
            tee(m,x,y+2.55,4.54,.171)
            m.box(x,y+2.55,.29,.116,.116,4.15,'gun')

def dry_filter(m,hood=None):
    m.group('Filter / exhaust cyclone')
    x,y=12.58,8.67
    m.cyl(x,y,2.09,.34,3.26,'jacket',48,1.32)
    m.cyl(x,y,5.35,1.32,2.23,'inox',48)
    collar(m,x,y,5.35,1.371,'gun')
    m.cyl(x,y,7.58,1.32,.54,'inox',48,.616)
    for q in SIDES:
        for s in SIDES:m.box(x+q*.89,y+s*.89,.11,.145,.145,5.48,'iron')
    a=local(14,-2.76,5.58) if hood is None else hood
    run(m,[a,(x,a.y,a.z),(x,y,a.z)],.46,'brushed')
    run(m,[(x,y,7.99),(x,y,9.18),(16,y,9.18),(16,y,7.32)],.464)
    # Dust drops into a rotary airlock and a sealed pneumatic receiver.
    m.group('Filter / rotary airlock')
    m.cyl(x,y,1.98,.32,.19,'steel')
    m.rod((x-.41,y,1.91),(x+.41,y,1.91),.315,'iron',32)
    for q in SIDES:
        m.rod((x+.37*q,y,1.91),(x+.445*q,y,1.91),.343,'galv',32)
    drive(m,x+.89,y,1.91,'pineMix',.58,.214)
    m.cyl(x,y,1.54,.24,.24,'steel')
    m.group('Filter / solids receiver')
    m.rod((x,y-.63,1.4),(x,y+.67,1.4),.32,'pineMix',40)
    for q in SIDES:
        m.rod((x,y+.6*q,1.4),(x,y+.69*q,1.4),.357,'gun',32)
        m.box(x,y+.4*q,.11,.79,.22,.99,'steel')
        m.box(x,y+.4*q,.11,.95,.38,.15,'concrete')
    m.rod((x,y-.84,1.4),(x,y-.56,1.4),.192,'inox',28)
    m.rod((x,y-.85,1.4),(x,y-.77,1.4),.251,'steel',28)
    m.group('Filter / cartridge bank')
    frame(m,14,18.08,y-1.67,y+1.67,[3.59,7.55],back=False)
    m.box(16,y,3.56,4,3.1,3.98,'drumSkin',.09)
    for u in (15,17):
        m.box(u,y,1.28,1.89,2.92,2.32,'steel',.04,1.0)
        m.box(u,y,.11,.82,.85,1.24,'gun')
    for j in range(11):m.box(14.21+j*.356,y-1.56,3.71,.051,.122,3.65,'galv')
    deck(m,13.87,18.22,y-1.9,y-1.52,7.61,'flr')
    ladder(m,17.88,y-1.98,.118,7.61)
    m.group('Filter / clean air outlet')
    # Fan and weather cowl over the downstream plenum.
    m.box(17.25,y,7.45,1.36,1.56,.31,'gun',.08)
    m.cyl(17.25,y,7.71,.58,1.26,'inox',48)
    collar(m,17.25,y,7.86,.623,'steel')
    collar(m,17.25,y,8.86,.623,'steel')
    for j in range(12):
        a=j*tau/12
        m.cyl(17.25+.53*cos(a),y+.53*sin(a),8.93,.029,.64,'gun',8)
    m.cyl(17.25,y,9.52,.854,.23,'galv',40,.18)
    m.cyl(17.25,y,9.46,.867,.08,'pineMix',40)
    drive(m,17.25,y+1.01,8.23,'pineMix',.92,.275)
    m.box(17.25,y+.69,7.74,.91,.85,.29,'steel')
    m.box(17.25,y+.63,8.03,.48,.38,.42,'iron')

def socket(m,centre,normal,radius):
    # Collar follows the local radius of the receiving shell.
    n=Vector(normal).normalized()
    face=Vector(centre)+n*radius
    for a,b,r,k in [(-.12,.29,.193,'inox'),(-.06,.055,.284,'steel'),
                    (.2,.26,.27,'gun'),(.272,.33,.27,'galv')]:
        m.rod(face+n*a,face+n*b,r,k,32)
    for j in range(8):
        u=tau*j/8
        p=face+(Vector((-n.y,n.x,0))*cos(u)+Vector((0,0,sin(u))))*.224
        m.rod(p+n*.176,p+n*.351,.023,'steel',6)
    return face+n*.12

def utility_lines(m,liquid_feeds=None):
    station(m,False,exposed=True)
    for i in range(5):
        m.group('Utility %d'%i)
        v=(i-2)*1.057
        path=[(16.32,v,3.55)]
        if i<2 and liquid_feeds:
            path.extend(liquid_feeds[i])
        elif i<2:
            y=(-20.36,-14.26)[i]
            x=(15.21,14.36)[i]
            path.extend([(x,v,3.55),(x,y,3.55)])
            cy=-21 if i==0 else y
            if i==0:path.append((8.94,y,3.55))
            path.append(socket(m,(6,cy,3.55),(2.94,y-cy,0),1.907))
        elif i==2:
            path.extend([(12.58,0,3.55),(12.58,0,1.4),(12.58,8.17,1.4)])
        else:
            x=10.28 if i==3 else 11.07
            # Stay east of the drive route and west of the cyclone.
            path.extend([(x,v,3.55),(x,12.65-(i-3)*.85,3.55),(x+4.44,12.65-(i-3)*.85,3.55),(x+4.44,15.94,3.55)])
        run(m,path,.167)
        tee(m,16.51,v,3.55,.197)
    m.group('Pipe rack / cross supports')
    for y in (() if liquid_feeds else (-6,-11.26,-17.57)):
        trestle(m,14.8,y,3.39,1.86)
    trestle(m,10.675,6.21,3.39,1.47)
    for y in (3.88,11.06):
        trestle(m,10.675,y,3.39,1.85)
    trestle(m,15.115,13.91,3.39,1.91)
    for y in (() if liquid_feeds else (-20.36,-14.26)):
        m.box(10.57,y,.11,.17,.17,3.14,'gun')
        m.box(10.57,y,3.21,.19,.91,.176,'steel')

def riser_valve(m,x,y,z):
    # Access the vertical pipe from the aisle, clear of the upward flow.
    m.oval(x,y,z,.146,.146,.181,'steel',20)
    m.rod((x,y,z),(x-.43,y,z),.047,'brass',16)
    m.ring(x-.43,y,z,.204,.033,'railred','X',24)
    for j in range(3):
        a=tau*j/3
        m.rod((x-.43,y,z),(x-.43,y+.2*cos(a),z+.2*sin(a)),.017,'gun',8)

def details(m):
    # Lidded, below-grade feed reception leading to the bucket elevator.
    m.group('Silos / ground reception')
    for x in (-14.99,-11.14):
        m.box(x,10.65,.11,3.79,4.98,.075,'iron')
        for j in range(26):m.box(x-1.78+j*.142,10.65,.185,.066,4.86,.045,'galv')
        for v in (-1,0,1):m.box(x,10.65+v*1.56,.23,3.81,.084,.033,'gun')
        for v in (-1,1):m.box(x,10.65+v*2.59,.11,3.81,.14,.032,'yellow')
    for x in (-17.26,-8.88):
        for y in (8.34,12.95):
            m.cyl(x,y,.11,.15,1.12,'yellow')
            for j in range(2):m.cyl(x,y,.47+j*.37,.158,.133,'iron')
    drive(m,-5.36,26,1.14,'pineMix',1.74,.53)
    m.box(-5.39,26,.11,2.21,1.34,.53,'concrete')
    m.rod((-4.62,26,1.14),(-3.6,26,1.14),.224,'iron')
    filling_pumps(m)
    hall_buffers(m)

def filling_pumps(m):
    # Outdoor fill pumps at the base of the two independent product lines.
    for j in range(2):
        m.group('Filling / transfer pumps')
        x=8.48
        y=-25.08-j*1.43
        m.box(x,y,.11,2.94,1.14,.35,'concrete',.062)
        m.box(x,y,.46,2.72,1,.114,'gun')
        drive(m,x+.32,y,1.05,'pineMix',1.54,.469)
        m.rod((x-1.19,y,1.05),(x-.66,y,1.05),.51,'steel',32)
        # One continuous bore per outlet. The inner line steps north
        # before the conveyor, leaving the outer bend clear for the tins.
        m.group('Filling / delivery '+str(j))
        path=[(x-.89,y,1.37),(x-.89,y,3.64)]
        if j==0:
            path.extend([(8.62,y,3.64),(8.62,-23.22,3.64),(15.74,-23.22,3.64),
                         (15.74,-23.88,3.64),(15.74,-23.88,3.22)])
        else:
            path.extend([(11.76,y,3.64),(11.76,-23.88,3.64),(11.76,-23.88,3.22)])
        run(m,path,.086)
        riser_valve(m,x-.89,y,1.94)
    m.group('Filling / supported rack')
    for v in (-27.29,-22.74):
        m.box(9.57,v,.11,.41,.41,.23,'concrete')
        m.box(9.57,v,.34,.125,.145,3.18,'graphite')
    m.box(9.57,-25.015,3.406,.154,4.71,.15,'steel')
    m.box(13.74,-23.22,.11,.23,.3,.18,'concrete')
    m.box(13.74,-23.22,.29,.11,.16,3.12,'iron')
    m.box(13.74,-23.22,3.4,.16,.58,.156,'steel')
    m.group('Filling / curb saddle')
    # A saddle supports the high point of the curb crossing.
    m.box(6.42,-24.3,.603,.32,.17,.108,'gun')
    m.group('Yard / drainage')
    for x,y,w in [(1.64,-9.65,7.25),(-13,-29.15,7.24),(10.55,14.39,6.21),(13.54,-28.64,6.62)]:
        m.box(x,y,.109,w,.315,.03,'iron')
        for j in range(int(w/.112)):m.box(x-w/2+.06+j*.112,y,.139,.051,.299,.016,'galv')

def hall_buffers(m,height=7.71):
    for i,x in enumerate((5.6,15.61)):
        m.group('Hall / buffer '+str(i))
        vessel(m,x,20.29,.165,1.87,height)
        m.group('Hall / supply '+str(i))
        u=14.72+.79*i
        tip=socket(m,(x,20.29,3.55),(.78,-1.7,0),1.87)
        path=[(u,15.91,3.55)]
        if i==0:
            # Bridge the loading doorway above the clear opening.
            path.extend([(u,17.27,3.55),(u,17.27,6.24),(6.98,17.27,6.24),
                         (6.98,17.27,3.55)])
        else:
            path.extend([(u,16.62,3.55),(16.71,16.62,3.55),(16.71,17.89,3.55)])
        run(m,path+[tip],.167)
        m.rod((u,15.74,3.55),(u,16.06,3.55),.285,'steel',24)
    m.group('Hall / overhead saddles')
    for x in (7.84,10.72,13.58):
        m.box(x,16.74,5.91,.17,1.51,.17,'steel')
        m.beam((x,16.02,5.05),(x,17.13,5.93),.128,.125,'gun')
        m.box(x,17.27,6.07,.23,.27,.255,'iron')

def rear_panel(m,x,y,w,h,skin):
    rear_lights(m,y,x-w/2,x+w/2,.15,h,skin,
                [(x+i*w/3,z,w/3-.78,2.13,5,3) for i in (-1,0,1) for z in (1.64,6.85)])

def build_bay(m):
    floor(m,False)
    axes=rotary(m)
    tower(m)
    hall(m,10.56,22.34,15.45,12.83,10.15,1.44,'drumSkin','mixRoof','pineMix',False,2.1,rear_panel)
    # Use the process buffers instead of the hall kit's solid stock racks.
    del m.parts['Loading hall • interior']
    m.group('Hall / lighting')
    for i in range(4):
        m.box(10.56,17.325+i*3,9.83,11.12,.14,.086,'cool')
        for q in SIDES:
            m.cyl(10.56+q*4.9,17.325+i*3,9.9,.028,.84,'steel',8)
    m.group('Hall / ventilation')
    for y in (18.24,22.34,26.44):
        m.box(10.56,y,11.18,1.89,1.76,.93,'steel',.076)
        for j in range(6):m.box(10.56,y,11.65+j*.073,1.98,1.85,.039,'gun')
        m.box(10.56,y,12.106,2.08,1.98,.159,'galv',.066)
    dry_filter(m)
    packing(m)
    liquids(m)
    utility_lines(m)
    details(m)
    from blending_infill import minerals, premix
    minerals(m,trunk)
    premix(m,mixer,riser_valve)
    return axes
