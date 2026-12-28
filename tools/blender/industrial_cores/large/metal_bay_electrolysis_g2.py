"""Automated tankhouse. Two independent crane travel zones above the open cells."""
from metal_bay_kit import *
import metal_bay_electrolysis as cells
from metal_bay_electrolysis import finish

ANGLE=(.248,-1,.8)
DETAIL=[('electro_cells',(0,1,7),(.38,-1,.75),43),
        ('electro_supply',(3,24,8),(.33,-1,.48),35),
        ('electro_handling',(13,-8,4),(-.57,-1,.43),16)]
MOTION='Travelling cathode bridges, cell handlers and plating bath agitation'

def rectifier_bank(m,x):
    y=24.84
    m.group('Pulse rectifier %g'%x)
    m.box(x,y,.11,6.19,6.41,.37,'concrete',.12)
    for s in SIDES:
        stand(m,x+s*2.12,y,.48,1.85)
        m.box(x+s*2.12,y,1.41,.52,5.29,.49,'gun')
    m.box(x,y,1.83,5.41,5.26,7.36,'ironScale',.14)
    for z in (1.82,9.17):
        m.box(x,y,z,5.82,5.69,.22,'steel',.069)
    for s in SIDES:
        # Finned coolers on both faces, side service panels and DC isolators.
        for i in range(21):
            m.box(x+(i-10)*.257,y+2.738*s,2.02,.083,.441,7.04,'gun')
        for i in range(4):
            m.box(x+2.72*s,y+(i-1.5)*1.27,2.09,.13,1.22,6.92,'bright')
        m.box(x+2.76*s,y-1.26,4.62,.61,1.52,2.16,'mill',.059)
        panel(m,x+2.76*s,y-2.04,4.85,.59,1.73)
        m.box(x+s*1.543,21.91,5.064,.67,.55,.56,'ivory')
        m.rod((x+s*1.543,21.59,5.334),(x+s*1.543,21.97,5.334),.209,'copper',16)
        if x*s>8:
            m.box(x+s*2.43,22.04,5.98,.47,.57,.83,'ivory')
        m.box(x+s*1.31,y,9.39,2.49,3.94,.127,'bright',.09)
        for z in (2.63,6.98,8.59):
            m.box(x,y+2.79*s,z,5.59,.15,.092,'steel')
    cage(m,x,21.78,.48,9.43)
    # Split copper links across two independent three-phase bushings.
    for i in range(3):
        a=x-2.08+.785*i
        b=x+.51+.785*i
        z=13.17+i*.63
        for u,v in [(a,y-1.97),(b,y+1.97)]:
            m.cyl(u,v,9.37,.386,.26,'gun')
            m.cyl(u,v,9.63,.216,1.7,'ivory')
            for j in range(7):m.cyl(u,v,9.72+j*.222,.33,.109,'ceramicWhite',24,.26)
            m.cyl(u,v,11.33,.268,.31,'oxidebar')
        m.roundpipe([(a,y-1.97,11.56),(a,y-1.97,z),(a,y+.41-i*.6,z),
                     (b,y+.41-i*.6,z),(b,y+1.97,z),(b,y+1.97,11.56)],.182,'copper',.49)

def handler(m,s,y,index):
    x=s*17.36
    m.group('Robot station %d'%index)
    m.box(x,y,.11,4.37,5.83,.31,'concrete',.12)
    for t in SIDES:
        for d in SIDES:
            u=x+t*1.93;v=y+d*2.72
            stand(m,u,v,.28,2.05)
            m.box(u,v,2.16,.119,.119,5.26,'gantry')
        m.box(x+t*1.93,y,7.4,.134,5.54,.149,'gantry')
        m.box(x,y+t*2.72,7.4,3.94,.149,.149,'gantry')
        for j in range(14):
            m.box(x,y+t*2.72,2.63+j*.305,3.91,.036,.027,'steel')
        for j in range(14):
            m.box(x-1.81+j*.277,y+t*2.72,2.19,.026,.036,5.22,'steel')
    m.box(x,y,2.01,4.24,5.75,.25,'gun')
    m.box(x+s*1.72,y,2.26,.36,5.16,4.95,'bright',.078)
    m.box(x+s*.91,y-2.87,.42,1.52,.81,2.37,'mill',.068)
    panel(m,x+s*.91,y-3.28,1.11,1.38,1.47)
    m.cyl(x,y,2.26,1.14,.24,'navy')
    m.cyl(x,y,2.5,.84,.73,'china')
    for i in range(12):m.cyl(x+.978*cos(i*pi/6),y+.978*sin(i*pi/6),2.5,.082,.094,'inox',6)
    m.group('Robot handler %d'%index,(x,y,3.23))
    m.cyl(x,y,3.23,.93,.33,'steel')
    m.box(x,y,3.53,1.16,1.29,.89,'ceramicWhite',.11)
    joints=[(x,y,4.21),(x-s*1.05,y,6.25),(s*13.35,y,5.27),(s*10.15,y,4.56)]
    for i,(a,b) in enumerate(zip(joints,joints[1:])):
        w=.81-i*.133
        m.beam(a,b,w,w,'ceramicWhite')
        m.beam((a[0],y-w*.5,a[2]),(b[0],y-w*.5,b[2]),w*.38,.053,'bright')
    for i,(u,v,z) in enumerate(joints):
        r=.618-.101*i
        for f,k,off in [(1,'navy',1.29),(.77,'ivory',1.35),(.48,'steel',1.39),(.28,'china',1.44)]:
            m.rod((u,y-r*off,z),(u,y+r*off,z),r*f,k,24)
    m.roundpipe([(x+s*.48,y,3.92),(x+s*.94,y,5.05),(x-s*.78,y,7.1),
                 (s*13.32,y,5.89),(s*10.15,y,4.87)],.092,'rubber',.48)
    u=s*10.15
    m.cyl(u,y,4.11,.252,.43,'gun')
    m.box(u,y,3.95,2.42,.35,.22,'gantry',.043)
    for t in SIDES:
        m.box(u+t*1.11,y,3.5,.176,.34,.47,'navy')
        m.box(u+t*1.04,y,3.43,.32,.34,.11,'inox')

def crane(m,y,x,h,loaded,zone):
    before=set(m.parts)
    bridge.girders(m,y,x)
    # An automatic alignment scanner replaces the driver's cab.
    m.box(x,y-3.36,13.22,2.09,.51,1.14,'gantry',.063)
    m.box(x,y-3.63,13.44,1.81,.11,.61,'gun')
    for s in SIDES:
        u=x+s*.66
        m.rod((u,y-3.68,13.73),(u,y-3.83,13.73),.181,'steel',20)
        m.rod((u,y-3.83,13.73),(u,y-3.86,13.73),.128,'lamp',20)
    v=y-2.9
    m.box((x+13.91)/2,v,12.63,13.91-x,.156,.17,'gun')
    span=(13.91-x)/10
    for i in range(10):
        u=x+span*i
        m.box(u,v,12.52,.19,.25,.33,'steel')
        m.tube([(u+span*j/12,v,12.58-1.14*sin(pi*j/12)) for j in range(13)],.065,'rubber',8)
    bridge.hoist(m,x,y,h)
    bridge.comb(m,x,y,h,loaded)
    for key in list(m.parts):
        if key not in before:m.parts['Cathode '+zone+' / '+key]=m.parts.pop(key)

def build(m):
    cells.build(m,advanced=True)
    for x in cells.COLUMNS:rectifier_bank(m,x)
    for i,s in enumerate(SIDES):
        handler(m,s,-9,2*i)
        handler(m,s,cells.ROWS[3],2*i+1)
    crane(m,cells.ROWS[1],cells.COLUMNS[1],7.48,True,'South')
    crane(m,cells.ROWS[3],cells.COLUMNS[2],9.1,False,'North')

def check(sc):
    data=cells.check(sc)
    for prefix,count in [('Robot handler ',4),('Pulse rectifier ',4),('Cathode North / ',3),('Cathode South / ',3)]:
        assert sum(ob.name.startswith(prefix) for ob in sc.objects)==count,prefix
    return dict(data,travelling_cranes=2,robot_cells=4,rectifiers=4)
