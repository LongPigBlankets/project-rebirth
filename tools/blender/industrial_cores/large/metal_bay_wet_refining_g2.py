"""G2 pressure leach, twin filtration lines and a common thickener."""
from metal_bay_kit import *
from metal_bay_wet_refining import motor, thickener, solvent, finish
from polymer_finish import union

ANGLE=(.30,-1,.77)
DETAIL=[('thickener',(-1,-11.66,5.6),(.31,-1,.71),29),
        ('wet_press',(0,7,5),(.19,-1,.38),34),
        ('wet_reactors',(0,20,14),(.46,-1,.71),44)]
MOTION='Trussed rake and alternating hydraulic press heads'
BANK=(-12,-4,4,12)

def leach(m):
    # Independent banks share a rear reagent gallery and a front collector.
    m.group('Leach / containment')
    for s in SIDES:
        m.box(0,21.55+s*7.86,.11,32.48,.24,.64,'concrete')
        m.box(s*16.15,21.55,.11,.24,15.72,.64,'concrete')
    for i,y in enumerate((17.52,25.49)):
        h=15.77+i*3.15
        for x in BANK:
            m.group('Agitated leach %d %d'%(i,x))
            vessel(m,x,y,.11,3.24,h,'stainless','gun',legs=1.91)
            for z in [4.79,9.39,h-2.84]:
                collar(m,x,y,z,3.292,'ironScale',.149,16)
            motor(m,x,y,h-.055)
            for s in SIDES:
                for t in SIDES:
                    u,v=x+s*2.27,y+t*2.27
                    stand(m,u,v,.395,3.97)
                    m.beam((u,v,3.54),(u-s*.6,v,5.34),.182,.18,'navy')
                u=x+s*1.68
                # Roof connections terminate inside the dished heads.
                v=21.13-s*.39
                elbow=min(h+1.4,20.83+s*.82-.65)
                m.roundpipe([(u,y,h-.42),(u,y,elbow),(u,v,elbow),
                             (u,v,20.83+s*.82)],.179,'inox',.52)
                union(m,(u,y,h+.56),(0,0,1),.179)
                m.roundpipe([(u,y-2.63,h-2.76),(u,y-3.54,h-2.76),
                             (u,y-3.54,10.07),(u,y-2.63,10.07)],.135,'galv',.364)
                union(m,(u,y-3.54,11.12),(0,0,1),.135)
            m.rod((x,y-3,12.33),(x,y-3.52,12.33),.49,'gun',32)
            m.rod((x,y-3.52,12.33),(x,y-3.59,12.33),.39,'steel',32)
            m.roundpipe([(x,y,2.41),(x,y,1.18),(x+2.84,y,1.18),(x+2.84,13.41,1.18),
                         (x+2.84,13.41,4.03)],.21,'steel',.38)
        m.group('Reagent / crossfeed %d'%i)
        u=16.92+i*.58
        v=21.52-i*.78
        z=20.01+1.64*i
        m.roundpipe([(-13.68,v,z),(u,v,z),(u,v,.21)],.238,'inox',.67)
        for x in BANK:union(m,(x,v,z),(1,0,0),.238)
    m.group('Reagent / line supports')
    for x in (-12,-8,0,8,15.62):
        stand(m,x,21.15,.36,19.777)
        m.box(x,20.76,19.76,.18,.19,1.67,'steel')
        m.box(x,21.13,19.63,.31,1.48,.153,'gun')
        m.box(x,21.52,19.78,.41,.38,.086,'steel')
    m.rod((-13.7,13.41,4.03),(15.1,13.41,4.03),.309,'steel',28)
    deck(m,-16.42,16.42,11.66,13.92,12.05,'fb')
    for x in range(-16,17,4):
        for y in (11.88,13.71):
            stand(m,x,y,.27,11.92)
            for s in SIDES:m.beam((x,y,10.21),(x+s*.87,y,11.92),.135,.135,'steel')
    for s in SIDES:
        y=stairs(m,s*17.34,10.49,12.05,5)
        deck(m,s*16.39-1.05,s*16.39+1.05,y-.47,y+.5,12.05,'')

def filter_line(m,x,tag):
    y=7.74
    m.group('Press frame '+tag)
    frame(m,x-5.55,x+5.55,5.48,10.02,[4.43])
    for s in SIDES:
        v=y+s*1.67
        m.box(x,v,4.27,11.58,.36,.55,'navy')
        m.box(x,v,5.69,11.33,.28,.27,'steel')
        m.box(x,v,5.96,11.33,.19,.094,'inox')
        deck(m,x-5.64,x+5.64,v+.61*s-.49,v+.61*s+.49,4.45,'f' if s<0 else 'b')
        for u in (x-5.17,x+4.99):
            m.box(u,v,4.43,.43,.49,2.04,'navy')
    cage(m,x+4.91,y-2.86,.11,4.45)
    for u in [x-5.14,x+5.09]:
        m.box(u,y,4.56,.69,3.26,3.66,'china',.105)
        m.box(u,y,8.21,.75,3.42,.132,'navy')
    for i in range(25):
        u=x-4.64+i*.277
        m.box(u,y,4.83,.224,2.89,3.08,m.vary('ceramicWhite'),.062)
        m.box(u,y,5.89,.156,3.49,.174,'steel')
        m.box(u,y,7.6,.132,3.05,.39,'bright')
        m.cyl(u,y-1.39,4.54,.061,.46,'inox',10)
    # The polished ram slides into a fixed cylinder, leaving the cloth pack stationary.
    m.rod((x+3.92,y,6.45),(x+5.81,y,6.45),.71,'navy',32)
    for u in (x+3.89,x+5.76):m.rod((u,y,6.45),(u+.13,y,6.45),.77,'steel',32)
    m.group('Press head '+tag)
    m.box(x+2.52,y,4.67,.63,3.13,3.54,'china',.12)
    for i in range(5):m.box(x+2.51,y-1.57,5+i*.58,.61,.15,.126,'navy')
    m.rod((x+2.76,y,6.45),(x+4.68,y,6.45),.409,'silver',32)
    m.group('Press lines '+tag)
    u=x-6.16
    m.roundpipe([(x-5.16,y,6.45),(u,y,6.45),(u,y,4.03),(u,13.41,4.03)],.233,'inox',.44)
    union(m,(u,9.23,4.03),(0,1,0),.233)
    m.roundpipe([(x+4.98,y,5.14),(x+4.98,5.92,5.14),(x+4.98,5.92,3.11),
                 (x,5.92,3.11),(x,-1.93,3.11)],.17,'galv',.39)
    # Covered filter hopper above a removable open skip.
    u=x-1.27
    m.group('Residue skip '+tag)
    m.box(u,y,3.21,4.69,1.51,1.17,'iron',.1,1.47)
    m.box(u,y-.97,.11,7.83,6.17,.29,'gun')
    m.box(u,y-.97,.4,7.62,6.02,1.61,'oxide')
    for s in SIDES:
        m.box(u,y-.97+s*2.99,2.01,7.81,.18,.22,'iron')
        m.box(u+s*3.78,y-.97,2.01,.18,6,.22,'iron')
        for i in range(-3,4):
            m.box(u+i*1.12,y-.97+s*3,.4,.126,.157,1.58,'burner')
    for j in range(96):
        a,b=m.rand.uniform(-3.27,3.27),m.rand.uniform(-2.48,2.48)
        m.oval(u+a,y-.97+b,2.06+.34*(1-abs(a)/3.4),.46,.4,.24,m.vary('mud'),8)

def build(m):
    thickener(m,-1,-11.66)
    # Carry the blades on a three-arm open truss below the fixed bridge.
    m.group('Slurry sweep')
    for j in range(3):
        a=.25+j*tau/3
        def point(t,high):
            return (-1+t*cos(a),-11.66+t*sin(a),5.87-.019*(t-1.24)+.51*high)
        m.beam(point(1.24,1),point(12.19,1),.135,.14,'ironScale')
        for k in range(18):
            m.beam(point(1.24+k*.608,k%2),point(1.24+(k+1)*.608,1-k%2),.086,.091,'iron')
    leach(m)
    for x,tag in [(-7.16,'West'),(7.16,'East')]:filter_line(m,x,tag)
    outlets=(-13.7,-2.27)
    solvent(m,outlets)
    m.group('Extraction / transfer lines')
    for x in outlets:
        m.roundpipe([(x,8,1.54),(x,11.14,1.54),(x,11.14,4.03),(x,13.41,4.03)],.14,'steel',.51)
    for x in [-16,-10]:
        m.box(x,2.56,3.98,.18,.19,.24,'steel')
    columns(m)

def columns(m):
    x=15.14
    m.group('Precipitation / containment')
    m.box(x,-12,.11,6.11,17.24,.24,'concrete')
    for s in SIDES:
        m.box(x+s*3,-12,.35,.154,17.26,.57,'gun')
        m.box(x,-12+s*8.54,.35,6,.154,.57,'gun')
    for i,y in enumerate((-17.72,-12.12,-6.52)):
        h=(10.5,14.7,12.9)[i]
        m.group('Precipitation / column %d'%i)
        vessel(m,x,y,.35,1.43,h,'stainless','navy',.91)
        for z in (2.62,6.15,h-1.78):collar(m,x,y,z,1.479,'gun',.14,14)
        balcony(m,x,y,h-1.81,1.47,.71,.23,True)
        cage(m,x,y+2.18,.35,h-1.8,1)
        rx=-1+(12.56**2-(y+11.66)**2)**.5
        m.roundpipe([(x,y,h+.24),(x,y,h+1.34),(rx,y,h+1.34),(rx,y,4.7)],.211,'inox',.69)
        union(m,(rx,y,7),(0,0,1),.211)
        m.roundpipe([(x+1.25,y,2.32),(17.6,y,2.32),(17.6,y,1.41)],.153,'steel')
    m.roundpipe([(17.6,-6.52,1.41),(17.6,-23.1,1.41),(12.1,-23.1,1.41)],.21,'steel',.54)

def check(sc):
    assert sum(o.name.startswith('Agitated leach ') for o in sc.objects)==8
    assert all('Press head '+label in sc.objects for label in ['East','West'])
    return dict(leach_vessels=8,presses=2,precipitation_columns=3,rake_arms=3)
