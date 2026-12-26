"""Single-metal electric melting. Both taps serve one lift."""
from metal_bay_kit import *
from metal_bay_steelmaking_g2 import arc_station, scrap_line, crane, check_twin, scrap

ANGLE=(.41,-1,.83)
DETAIL=[('twins',(-6,-5,6),(.7,-1,1.18),40),('tapping',(2,3,4),(.24,-1,.7),30)]
MOTION='Shared electrode mast, preheater and guided ladle lift'

def build(m):
    arc_station(m)
    scrap_line(m)
    crane(m)
    m.group('Charge line / return skips')
    for i in range(3):
        scrap(m,4.94+5.23*i,-24.59,.11,4.65,5.28,2.32)
    # A maintenance aisle underneath the return. Leave charging to the conveyor.
    m.group('Control bank / power and cooling')
    for x in [5,9,12]:
        pump(m,x,-13.2,'china',1.12)
        pump(m,x,-8.1,'china',1.12)
    rack(m,5.8,-14,-5,3.75,3)
    for u in (3.66,10.21):
        rectifier(m,u,15.26)
    m.group('Arc supplies / screened bus')
    for i in range(3):
        x=2.2+1.46*i
        m.roundpipe([(x,15.26,9.1),(x,15.26,11.06),(-10.95,15.26+i*.84,11.06+i*.36),(-10.95,15.26+i*.84,6.52)],.194,'copper',.79)
    frame(m,-8.1,-3.48,14.11,17.89,[5.45,10.82])
    m.group('Arc supplies / cable trench')
    for v in (-16.65,-1.3,9.74):
        m.box(-6.72,v,.11,13.77,.62,.047,'gun')
    for v in [-16,-11,-6,-1,5.9,11,17,23]:
        pump(m,17.02,v,'china',1.03)
    rack(m,18.58,-18,26,5.02,4)
    m.group('Fume handling / dry filters')
    for u in (-8.1,.15,8.4):
        v=24.21
        frame(m,u-3.03,u+3.03,21.32,27.1,[6.06,12.99])
        m.cyl(u,v,.11,.78,2.39,'gun',24)
        m.box(u,v,2.5,1.22,1.05,3.59,'steel',.09,4.67)
        m.box(u,v,6.08,6.11,5.9,7.46,'shell')
        for i in range(22):
            for s in SIDES:
                m.box(u-2.94+i*.28,v+s*2.96,6.13,.076,.127,7.39,'galv')
                m.box(u+s*3.08,v-2.84+i*.27,6.13,.127,.076,7.39,'galv')
        deck(m,u-3.51,u+3.51,20.88,27.59,13.75,'fb')
        m.cyl(u,v,13.71,.72,3.57,'inox',36)
        for z in (14,16.7):collar(m,u,v,z,.827,'navy',.21,16)
        drive(m,u,22.02,14.38,'china',3.04,.673)
    m.rod((-15.9,24.16,17.28),(8.4,24.16,17.28),.816,'galv',36)
    for i in range(9):m.ring(i*2.8-14.7,24.16,17.28,.831,.087,'gun','X',36)
    cage(m,10.31,27.67,.11,13.75,1)

def check(sc):
    assert not any('converter' in ob.name.lower() for ob in sc.objects)
    return check_twin(sc)
