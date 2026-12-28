"""Twin delayed coker adapted from the module-footprints coker_builder designs.
The bay height limit requires telescoping cutting stems. Coordinates in metres.
"""
from oil_services import *
from rotary_tray import joint, hoop

palette.update(ckIvory='E1DCC9',ckPlum='544071',ckFrame='364959',ckCoal='252329',
               ckZinc='8E9FAA',ckHoist='E4A82A',ckGlass='224152',ckRoll='B8C0C4')
metals.update(('ckIvory','ckPlum','ckFrame','ckZinc','ckHoist','ckRoll'))
DRUMS=(-11.3,-.7)
DECK=25.84

def coker_finish():
    from oil_surface import grain_finish
    grain_finish({
        'ckIvory':(7,.16,.44,(2.3,2.3,.28),.22),
        'ckPlum':(7,.18,.345,(2.3,2.3,.28),.14),
        'ckFrame':(7,.33,.5,(2.,2.,.31),.27),
        'ckCoal':(0,.015,.89,(1.,1.,1.),.39),
        'ckZinc':(5,.52,.44,(.7,.7,3.),.22),
        'ckHoist':(7,.2,.42,(1.,1.,.4),.21),
        'ckGlass':(6,.27,.24,(1.,1.,1.),.09),
        'ckRoll':(6,.67,.29,(5.,.6,.6),.16),
        'brushed':(6,.64,.31,(.52,.52,5.),.175),
        'jacket':(5,.41,.41,(2.24,2.24,.38),.24),
        'inox':(6,.57,.32,(1.,1.,.35),.18),
        'traySeal':(0,.02,.79,(1.,1.,1.),.1)})

def reclaim(m):
    m.group('Wet coke pit')
    m.box(-6,13.03,.11,20.1,4.15,.24,'concrete')
    m.box(-6,13.03,.35,19.8,3.92,.08,'ckCoal')
    for s in SIDES:
        m.box(-6,13.03+1.98*s,.35,20.1,.22,1.35,'concrete')
        m.box(-6+9.92*s,13.03,.35,.26,4,1.35,'concrete')
    for x in DRUMS:
        for j in range(125):
            a=m.rand.uniform(-4,4)
            y=m.rand.uniform(-1.18,1.18)
            z=max(.48,1.99-.38*abs(a)-.68*abs(y))
            m.oval(x+a,13.03+y,z,.56,.5,.46,m.rand.choice(['ckCoal','ckCoal','debris']),7)
        m.beam((x,20,3.63),(x,14,1.47),1.78,1.16,'ckFrame')
        for s in SIDES:
            m.beam((x+s*.84,20,4.12),(x+s*.84,14,1.99),.11,.27,'ckZinc')
    # Rail-mounted travelling bridge over the quench pit. The western
    # overrun places the bucket above the conveyor's receiving hopper.
    m.group('Reclaim bridge')
    for v in (10.61,15.38):
        for x in (-17.75,-6,3.02):
            m.box(x,v,.11,.52,.5,.39,'concrete')
            m.box(x,v,.5,.24,.25,6.87,'ckFrame')
            for s in SIDES:
                if -18.3<x+1.25*s<4.61:m.beam((x,v,6),(x+1.25*s,v,7.15),.15,.13,'ckFrame')
        m.box(-7.21,v,7.11,21.77,.37,.35,'ckFrame')
        m.box(-7.21,v,7.46,21.77,.15,.09,'ckRoll')
    for u in (-17.75,3.02):
        m.box(u,12.9,6.93,.24,4.85,.19,'ckFrame')
    # Pivots are in bay coordinates. The bridge and grab travel to the
    # covered belt on the west rail. Only the ropes change length.
    x,y,z=-11.3,12.84,6.98
    m.group('Coker bridge',(x,y,7.55))
    for v in (10.61,15.38):
        m.box(x,v,7.55,1.3,.45,.24,'gun')
    for u in (x-.41,x+.41):m.box(u,12.99,7.78,.23,5.02,.46,'ckHoist')
    m.box(x,y,7.49,1.39,1.47,.54,'ckHoist',.06)
    m.rod((x-.53,y,8.32),(x+.53,y,8.32),.3,'gun',20)
    m.group('Coker ropes',(x,y,7.55))
    for s in SIDES:m.cyl(x+s*.37,y,z,.04,7.55-z,'iron',8)
    m.group('Coker yoke',(x,y,z))
    m.box(x,y,z-.06,1.1,.55,.31,'gun')
    for i,s in enumerate((-1,1)):
        u=x+s*.245
        m.rod((u,y-.37,z),(u,y+.37,z),.106,'ckRoll',16)
        m.group('Coker jaw %d'%i,(u,y,z))
        for v in (y-.3,y+.3):
            m.beam((x+s*.77,v,z-.71),(u,v,z),.13,.12,'ckHoist')
        m.rot(x+s*.45,y,z-.86,.94,1.12,.19,'ckHoist',(0,-s*.34,0))
        for v in (y-.534,y+.534):
            m.rot(x+s*.46,v,z-.73,.89,.065,.31,'ckHoist',(0,-s*.34,0))
        m.box(x+s*.12,y,z-1.123,.234,1.11,.082,'ckFrame')
    # Start the load in the pile so an idle model has empty jaws.
    m.group('Coker payload',(x,y,2.21))
    for i in range(11):
        a=tau*i/11
        m.oval(x+.4*cos(a),y+.28*sin(a),2.21+.065*(i%3),.248,.21,.21,'ckCoal' if i%3 else 'debris',7)
    m.oval(x,y,2.38,.34,.29,.24,'ckCoal',8)

def derrick(m,x,index):
    m.group('Cutting tower %d'%index)
    # Split deck and under-slung beams transfer the crown load to the
    # four external posts, leaving the central cutting axis clear.
    for s in SIDES:
        y=20+s*2.14
        m.box(x,y,DECK-.62,8.85,.33,.5,'ckFrame')
        m.box(x,y,DECK-.62,8.85,.52,.063,'ckZinc')
        deck(m,x-4.86,x+4.86,20+s*3.01-1.8,20+s*3.01+1.8,DECK,'f' if s<0 else '')
        deck(m,x+s*3.04-1.82,x+s*3.04+1.82,18.79,21.21,DECK,'')
        if index==(s+1)//2:rail(m,(x+s*4.86,15.19,DECK),(x+s*4.86,24.81,DECK))
        m.box(x+s*4.3,20,DECK-.64,.28,9.04,.64,'ckFrame')
        for t in SIDES:
            u=x+t*2.14
            m.box(u,y,DECK,.46,.46,.17,'gun')
            m.box(u,y,DECK+.17,.23,.23,12.5,'ckFrame')
            for i in range(3):
                z=DECK+i*4.22
                m.beam((u,y,z+.25),(2*x-u,y,z+4.08),.109,.103,'ckZinc')
                if s<0:m.beam((u,y,z+.25),(u,40-y,z+4.08),.135,.126,'ckFrame')
                m.box(u,y,z+3.84,.37,.37,.38,'ckZinc')
        for z in (30.06,34.28,38.5):
            m.box(x,y,z-.26,4.39,.22,.26,'ckFrame')
            m.box(x+s*2.14,20,z-.26,.22,4.39,.26,'ckFrame')
        deck(m,x-2.67,x+2.67,20+s*2.12-.55,20+s*2.12+.55,34.28,'f' if s<0 else 'b')
        deck(m,x+s*2.12-.55,x+s*2.12+.55,18.43,21.57,34.28,'l' if s<0 else 'r')
        m.box(x+s*.63,20,38.28,.29,4.64,.27,'ckFrame')
        m.rod((x+s*.51,19.76,38.85),(x+s*.51,20.24,38.85),.49,'ckHoist',24)
        m.box(x+s*.51,20,38.55,.43,.52,.34,'ckFrame')
    deck(m,x-2.68,x+2.68,17.32,22.68,38.52,'flbr')
    cage(m,x-1.13,22.97,DECK,38.52,side=1)
    z=32.57-index*3.83
    m.cyl(x,20,24.83,.82,1.68,'ckFrame')
    collar(m,x,20,26.48,.95,'ckHoist',.16)
    for s in SIDES:m.cyl(x+s*.95,20,DECK,.035,12.66,'iron',8)
    m.roundpipe([(x+1.35,20,27.86),(x+1.35,20,27.27),(x+1.35,21.17,27.27),(x+1.35,21.17,25.84)],.116,'traySeal',.58)
    m.group('Coker head %d'%index,(x,20,z))
    m.box(x,20,z,.91,.77,.79,'ckHoist',.09)
    m.roundpipe([(x,20,z+.43),(x+1.35,20,z+.43),(x+1.35,20,z-.16)],.116,'traySeal',.58)
    m.rod((x+.51,20,z+.43),(x+.69,20,z+.43),.165,'brass')
    m.group('Coker hose %d'%index,(x+1.35,20,27.84))
    m.cyl(x+1.35,20,27.84,.116,z-.14-27.84,'traySeal',12)
    m.group('Coker stem %d'%index,(x,20,26.55))
    m.cyl(x,20,26.55,.198,z-26.55,'ckRoll')
    m.group('Coker cables %d'%index,(x,20,38.52))
    for s in SIDES:m.cyl(x+s*.36,20,z+.71,.041,37.81-z,'gun',8)

def delayed_coker(m):
    reclaim(m)
    for i,x in enumerate(DRUMS):
        m.group('Drum frame %d'%i)
        frame(m,x-4.3,x+4.3,15.58,24.42,[4.7,10.4,18.3,DECK],back=False)
        for s in SIDES:
            for t in SIDES:
                u,v=x+4.3*s,20+t*4.42
                m.box(u,v,.43,.297,.29,25.25,'ckFrame')
                for z in (4.7,10.4,18.3,DECK):
                    m.box(u,v,z-.68,.41,.4,.66,'ckZinc')
                    m.beam((u,v,z-1.97),(u-s*1.83,v,z-.22),.185,.23,'ckFrame')
            deck(m,x-4.86,x+4.86,20+s*4.13-.59,20+s*4.13+.59,10.4,'b' if s>0 else 'f')
            deck(m,x+s*4.2-.65,x+s*4.2+.65,16.46,23.54,10.4,'r' if s>0 else 'l')
            m.box(x+s*4.24,20,10.12,.27,8.9,.24,'ckFrame')
            for t in SIDES:m.beam((x+s*4.2,20+4.21*t,10.15),(x+s*2.42,20+t*2.42,10.15),.37,.33,'ckFrame')
        m.group('Coke drum %d'%i)
        m.cyl(x,20,3.36,.93,2.8,'cokeShell',48)
        for z in [3.51,5.6,6.06]:collar(m,x,20,z,1.12,'iron',.24)
        m.box(x,20,4.86,3.8,2.35,.66,'burner',.12)
        m.cyl(x,20,6.13,.96,4.98,'ironScale',56,3.6)
        for j in range(1,5):m.cyl(x,20,6.13+j,.96+.532*j+.058,.08,'gun',56)
        m.cyl(x,20,11.1,3.6,12.1,'ckIvory',64)
        m.oval(x,20,23.2,3.6,3.6,1.96,'brushed',48)
        for j in range(11):m.cyl(x,20,11.24+j*1.177,3.633,.062,'ckZinc',64)
        for j in range(16):
            a=tau*j/16
            m.cyl(x+3.6*cos(a),20+3.6*sin(a),11.19,.032,11.97,'ckZinc',6)
        m.cyl(x,20,20.23,3.66,2.02,'ckPlum',64)
        for z in [11.15,19.98,22.31]:collar(m,x,20,z,3.7,'ckFrame',.2,24)
        ring_walk(m,x,20,18.36,3.63,.87,.27)
        cage(m,x,24.07,10.4,DECK,side=1)
        derrick(m,x,i)
    m.group('Coker gallery')
    deck(m,-6.45,-5.55,15.28,16.48,10.4)
    stairs(m,5.53,18.21,10.4,4,-1)
    deck(m,4.15,4.45,15.28,16.48,10.4)
    deck(m,-6.46,-5.54,15.19,24.81,DECK,'f')
    frame(m,-8.96,-2.16,25.08,28.3,[8.9,17.8,DECK])
    for y in (25.08,28.3):m.box(-6,y,25.48,8.36,.27,.27,'ckFrame')
    deck(m,-10.21,-1.79,24.8,28.52,DECK,'blr')
    for x in DRUMS:
        rail(m,(x-4.86,24.81,DECK),(x-1.1,24.81,DECK))
        rail(m,(x+1.1,24.81,DECK),(x+4.86,24.81,DECK))
    for x in [-9.57,-2.43]:
        m.box(x,25.34,DECK,.91,.08,2.34,'ckFrame')
        m.box(x,25.29,DECK+.98,.65,.04,1.08,'ckGlass')
    m.box(-6,26.77,DECK,7.78,2.81,2.86,'ckZinc',.09)
    for j in range(36):m.box(-9.78+j*.216,28.19,DECK,.052,.082,2.83,'ckIvory')
    m.box(-6,28.27,27,7.41,.19,1.12,'ckFrame')
    for j in range(7):m.box(-9.12+1.04*j,28.36,27.1,.946,.028,.89,'ckGlass')
    m.box(-6,26.77,28.69,8.12,3.21,.18,'ckFrame',.055)
    for j in range(17):m.box(-9.88+j*.486,26.77,28.87,.042,3.12,.027,'ckRoll')
    m.group('Drum vapour header')
    # Shoulder takeoffs clear the cutter deck. The Y manifold sits between
    # the rear posts and walkway, below the gallery floor.
    for x in DRUMS:
        run(m,[(x+1.48,22.65,23.1),(x+1.48,26.61,23.1)],.37)
        joint(m,(x+1.48,24.66,23.1),(0,1,0),.37)
    run(m,[(-9.82,26.61,23.1),(10.5,26.61,23.1),(10.5,22.5,23.1)],.49)
    for x in [-7.32,-3.21]:
        m.box(x,26.61,22.43,.28,1.47,.19,'ckFrame')
        for s in SIDES:m.cyl(x,26.61+s*.64,22.55,.05,3.2,'steel')
    # The eastern span bears on a separate saddle beyond the cabin.
    trestle(m,5.32,26.61,22.61,2.03)
    for h in (7,14,20):
        m.box(5.32,26.61,h,2.12,.21,.17,'ckFrame')
        m.beam((4.31,26.61,h-6.5),(6.33,26.61,h),.13,.12,'ckFrame')
    m.group('Hot feed to coker')
    run(m,[(-14.82,-22,8.87),(-16.84,-22,8.87),(-16.84,14.2,8.87),(-.7,14.2,8.87)],.28)
    for x in DRUMS:
        # Pipe brackets cantilever off the posts, clear of the bridge rail.
        m.box(x+2.14,15.54,8.53,4.44,.21,.21,'ckFrame')
        m.box(x+.22,14.94,8.44,.17,1.71,.16,'ckFrame')
        run(m,[(x,16.52,12.32),(x,14.2,12.32),(x,14.2,8.87)],.23,'steel')
        joint(m,(x,14.2,10.7),(0,0,1),.23)
        m.cyl(x,14.2,9.22,.326,.52,'ckFrame')
        m.rod((x,14.2,9.48),(x,13.63,9.48),.069,'brass')
        hoop(m,x,13.63,9.48,.243,.039,'railred','Y')
    for y in [-19,-9,-4,6,10]:trestle(m,-16.84,y,8.59,2.04)
    column(m,10.5,20.5,2.84,29,[6,14,21,27],'enamel')
    m.group('Overhead distillate')
    run(m,[(10.5,20.5,31.16),(10.5,20.5,32.42),(15.24,20.5,32.42),(15.24,20.5,6.65),(15.24,10.55,6.65)],.25,'inox')
    for z in (8,12,17,24,26):m.box(14,20.5,z,2.77,.21,.23,'gun')
    for z in [9,19,29]:joint(m,(15.24,20.5,z),(0,0,1),.25)


def kiln(m):
    center=Vector((-5,-12,3.91))
    axis=Vector((1,0,-.06)).normalized()
    up=Vector((.06,0,1)).normalized()
    def radial(a):return Vector((0,cos(a),0))+up*sin(a)
    def gear(p,r,n,offset):
        # Trapezoidal teeth. Both wheels use the same circular pitch.
        rim=[]
        for j in range(n):
            for t,h in ((-.22,-.103),(-.135,.073),(.135,.073),(.22,-.103)):
                rim.append(p+radial(offset+(j+t)*tau/n)*(r+h))
        m.m.solid([[v+axis*d for v in rim] for d in (-.194,.194)],'ckFrame')
    a=pi+.58
    p=center+2.75*radial(a)
    m.group('Rotary kiln',tuple(center))
    def band(x,w,r,k):
        m.rod(center+(x-w/2)*axis,center+(x+w/2)*axis,r,k,64)
    for s in SIDES:
        band(4.64*s,3.23,1.35,'ckIvory')
        m.rod(center+axis*(2.54*s),center+axis*(3.06*s),1.85,'ckZinc',64,1.35)
        band(4*s,.65,1.61,'ckRoll')
        for j in range(16):
            q=center+axis*(4*s)+radial(tau*j/16)*1.475
            m.rod(q-axis*.39,q+axis*.39,.067,'gun',8)
        for x in (3.09,5.76):band(x*s,.107,1.397,'ckFrame')
        band(1.33*s,2.53,1.85,'ckIvory')
        band(2.51*s,.084,1.884,'ckRoll')
        band(.29*s,.18,1.94,'ckZinc')
    band(-5.16,.95,1.37,'ckPlum')
    gear(center,2.2,48,a)
    m.group('Kiln pinion',tuple(p))
    gear(p,.55,12,a+pi+pi/12)
    m.rod(p-axis*.95,p+axis*.67,.159,'ckRoll',24)
    m.group('Kiln bearings')
    for s in SIDES:
        for t in SIDES:
            q=center+axis*(s*4)+radial(1.5*pi+t*.67)*2.04
            m.rod(q-axis*.61,q+axis*.61,.43,'gun',32)
            m.rod(q-axis*.84,q+axis*.84,.134,'ckRoll',16)
            m.box(q.x,q.y,.11,1.88,1.19,q.z-.59,'concrete',.074)
            m.box(q.x,q.y,q.z-.48,1.82,.91,.096,'ckFrame')
            for u in SIDES:
                v=q+axis*(u*.739)
                m.box(v.x,v.y,q.z-.39,.211,.68,v.z-q.z+.61,'ckZinc',.056)
    # Guard the exposed mesh point from the front aisle.
    for u in (-5.47,-4.68):
        m.box(u,-15.02,p.z-.64,.088,.11,1.76,'ckHoist')
    for i in range(9):m.box(-5.075,-15.02,p.z-.35+i*.16,.85,.07,.056,'ckHoist')
    m.box(p.x-.74,p.y-.15,.11,4.83,1.58,p.z-.76,'concrete',.065)
    m.box(p.x-.74,p.y-.15,p.z-.65,4.82,1.55,.092,'ckFrame')
    for s in SIDES:m.box(p.x+.53*s,p.y,p.z-.56,.26,.72,.78,'ckFrame',.04)
    m.box(p.x-1.07,p.y,p.z-.56,.79,.93,1.21,'viridian',.07)
    drive(m,p.x-2.11,p.y,p.z+.09,'ckFrame',1.33,.49)
    m.box(p.x-2.11,p.y,p.z-.56,1.32,.65,.33,'gun')
    for x in (-10.78,.97):
        z=3.91-.06*(x+5)
        m.rod((x-.16,-12,z),(x+.16,-12,z),1.52,'ckFrame',48)
    # Inspection glass, cladding joints and the discharge hood's louvres.
    for x in (-12.36,2.31):
        z=3.91-.06*(x+5)
        y=-14.106 if x<0 else -14.304
        for h in (z-.96,z+.97):m.box(x,y,h+(.58 if x>0 else 0),2.33,.057,.055,'ckZinc')
        for s in SIDES:m.box(x+s*.96,y,z-1.58,.061,.056,3.16,'ckZinc')
        if x>0:z+=.86
        m.rod((x,y+.1,z),(x,y-.11,z),.51,'ckFrame',32)
        m.rod((x,y-.11,z),(x,y-.132,z),.34,'hearth',32)
        hoop(m,x,y-.13,z,.414,.06,'ckRoll','Y')
        for j in range(7):m.box(x,y,.63+j*.153,1.97,.138,.082,'ckFrame')
