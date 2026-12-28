"""Hydrogen purification at the back, catalytic reforming at the front."""
from oil_services import *

def tube_bank(m):
    furnace(m,-9,21.44,37,reforming=True)
    m.group('Reformer radiant headers')
    # Suspended catalyst tubes, common upper delivery and bottom collector.
    frame(m,-15.12,-2.88,9.95,11.96,[3.14,14.44,19.66])
    for z in [3.34,19.95]:
        run(m,[(-14.77,10.9,z),(-3.23,10.9,z)],.44,'ironScale')
    for i in range(12):
        x=-14.39+.98*i
        m.cyl(x,10.9,3.5,.325,16.29,'brushed',24)
        for z in [4.38,13.34,18.33]:
            m.cyl(x,10.9,z,.387,.37,'oxide' if z==13.34 else 'gun')
        h=22.8+(i%2)*1.67
        run(m,[(x,10.9,19.94),(x,10.9,h-1.24),(x,12.97,h),(x,15.73,h),(x,17.2,h-2.44),(x,17.2,17.86)],.228,'brushed')
        collar(m,x,10.9,20.83,.285,'fuelblue',.223,8)
        run(m,[(x,10.9,3.39),(x,10.9,2.17),(x,17.8,2.17),(x,17.8,4.7)],.144,'steel')
    for z in [4.96,15.13]:
        deck(m,-15.49,-2.48,8.46,9.74,z,'flr')
        for i in range(6):
            x=-14.66+i*2.26
            m.beam((x,8.63,z-.14),(x,9.96,z-1.03),.15,.14,'gun')
            m.box(x,9.84,z-.22,.17,1.55,.14,'steel')
    cage(m,-15.78,9.19,.11,15.13)
    run(m,[(-10.86,10.9,3.34),(-10.86,6.92,3.34),(-10.86,6.92,19.62),(-10.86,3.22,19.62)],.379,'lagging')
    for h in range(6,19,4):m.box(-10.86,5.14,h,.26,3.85,.15,'steel')

def purification(m):
    for j in range(2):
        y=15.96+j*8
        m.group('Hydrogen purification %d'%j)
        for i in range(3):
            x=2.6+5.3*i
            vessel(m,x,y,.11,1.975,16.9,'stainless','china',legs=1.73)
            for z in [3,11.8]:collar(m,x,y,z,2.02,'china',.46,16)
            m.rod((x,y,16.93),(x,y,19.2),.187,'steel')
            run(m,[(x,y,2.67),(x,y-2.67,2.67),(x,y-2.67,1.15)],.163,'inox')
            for u in (x-.53,x+.53):
                tee(m,u,y-2.67,1.15,.226)
                m.box(u,y-2.67,.11,.23,.28,.84,'steel')
                run(m,[(u,y-2.67,1.15),(u,y-3.37,1.15),(u,y-3.37,2.24)],.098,'steel')
                m.cyl(u,y-3.37,1.63,.17,.42,'china')
            dial(m,x,y-2.71,2.41,.162)
        run(m,[(2.6,y,19.2),(15.99,y,19.2),(15.99,y,8.42)],.29,'inox')
        for off,h in [(2.67,1.15),(3.37,2.24)]:
            run(m,[(-.24,y-off,h),(14.02,y-off,h)],.162,'enamel' if h<2 else 'steel')
        trestle(m,15.99,y,8.13,1.05)
    m.group('Hydrogen delivery')
    run(m,[(15.99,23.96,8.42),(15.99,9.68,8.42),(11.68,9.68,8.42),(11.68,9.68,9.8),(11.68,8.1,9.8)],.266,'china')
    for y in [13.29,21.29]:
        run(m,[(-.24,y,1.15),(-.24,y-.7,2.24)],.153,'inox')
    run(m,[(-.24,21.29,1.15),(-.24,7.3,1.15),(9,7.3,1.15),(9,7.3,2.84),(9,4.68,2.84)],.223,'china')

def shift_section(m):
    m.group('Shift converters')
    for x,h in [(-11.38,24.1),(-2.17,18.6)]:
        vessel(m,x,.35,.11,2.95,h,'jacket','china',legs=2.38)
        m.cyl(x,.35,.11,2.65,2.97,'iron',40)
        for z in (5.9,h-3.1):
            collar(m,x,.35,z-.53,3,'enamel',.62,18)
            ring_walk(m,x,.35,z,2.95,1.16,.238)
        cage(m,x-3.56,.35,.11,h-3.1)
        for z in range(7,int(h)-4,3):m.cyl(x,.35,z,2.99,.106,'galv',40)
    run(m,[(-11.38,.35,24),(-11.38,.35,26.38),(-6.93,.35,26.38),(-6.93,.35,12.23),(-4.79,.35,12.23)],.39,'jacket')
    run(m,[(-2.17,.35,18.49),(-2.17,.35,21.42),(4.41,.35,21.42),(4.41,.35,5.1),(4.41,-2.62,5.1),(4.41,-2.62,3.17),(5.22,-2.62,3.17)],.33,'inox')
    for z in [8,13,17]:m.box(2.52,.35,z,4.08,.17,.174,'steel')
    for y in [-2.62,3.36]:
        m.group('Shift cooler %g'%y)
        drum(m,8.96,y,3.17,1.86,6.4,'brushed')
        for x in (6.24,11.68):
            m.rod((x-.16,y,3.17),(x+.16,y,3.17),1.936,'enamel',44)
    m.group('Water return')
    run(m,[(10.79,-2.62,4.91),(10.79,-2.62,6.58),(10.79,3.36,6.58),(10.79,3.36,4.91)],.24,'inox')
    run(m,[(8.96,3.36,4.86),(8.96,3.36,6.65),(8.96,10.55,6.65)],.195,'steel')
    run(m,[(4.41,.35,8.83),(4.41,5.8,8.83),(4.41,5.8,3.12),(6.67,5.8,3.12),(6.67,4.93,3.12)],.19,'fuelblue')

def aromatics(m):
    m.group('Catalytic reforming')
    for j in range(3):
        x=-12.91+6.22*j
        h=14.44+j*1.74
        vessel(m,x,-14.44,.11,2.01,h,'brushed','oxide',legs=2.1)
        m.cyl(x,-14.44,.11,1.72,2.8,'graphite',32)
        collar(m,x,-14.44,h-3.16,2.054,'oxide',.68)
        ring_walk(m,x,-14.44,h-2.62,2.01,.91,.29)
        cage(m,x-2.53,-14.44,.111,h-2.62)
        if j==2:continue
        # A separate interheater for each stage. Product flows to the next
        # reactor via the low header, with no parallel shortcut.
        m.box(x+3.1,-9.3,.11,4.37,3.63,.42,'concrete')
        m.box(x+3.1,-9.3,.53,4.08,3.32,8.31,'oxide',.19)
        for z in [1.5,4,7,8.86]:m.box(x+3.1,-9.3,z,4.27,3.52,.21,'gun')
        for u in range(5):
            a=x+1.68+u*.7
            run(m,[(a,-9.91,8.96),(a,-9.91,10.35),(a,-8.66,10.35),(a,-8.66,8.96)],.152,'inox')
        run(m,[(x,-14.44,h-.09),(x,-14.44,h+2.05),(x,-9.3,h+2.05),(x,-9.3,6.74),(x+1.3,-9.3,6.74)],.317,'lagging')
        run(m,[(x+4.97,-9.3,3.33),(x+6.22,-9.3,3.33),(x+6.22,-12.7,3.33)],.218,'brushed')
    run(m,[(-.47,-14.44,17.75),(-.47,-14.44,19.88),(3.9,-14.44,19.88),(3.9,-14.44,3.42),(3.9,-23.14,3.42),(7.31,-23.14,3.36)],.302,'jacket')
    # Hydrogen recycle from the high end of the train to the compressor.
    run(m,[(3.9,-14.44,9.19),(3.9,-20.17,9.19),(-9.41,-20.17,9.19),(-9.41,-23.74,9.19),(-9.41,-23.74,3.12)],.21,'china')
    for x in [-8.18,-2.21,3.78]:trestle(m,x,-20.17,8.98,1.21)
    for x in [-12.91,-6.69,-.47]:
        collar(m,x,-14.44,4.36,2.067,'oxide',.41)
        dial(m,x-.61,-16.43,4.28,.188)
        m.rod((x-.61,-16.16,4.28),(x-.61,-16.44,4.28),.086,'gun')
    compressor(m,-8.28,-23.74)
    m.group('Aromatics manifold')
    run(m,[(-11.98,-23.74,3.46),(-11.98,-23.74,7.82),(-11.98,-15.94,7.82)],.281,'inox')
    pump(m,1,-25.7,'viridian',1.31)
    run(m,[(-.69,-23.97,3.08),(-.69,-21.29,3.08),(-5.2,-21.29,3.08),(-5.2,-23.74,3.08)],.177,'steel')
    for x in [-14.54,2.63,9.56]:trestle(m,x,-5.77,7.63)
    run(m,[(-16.94,-5.77,7.8),(-16.94,19.7,7.8),(-14.93,19.7,7.8)],.241,'steel')
    for y in [-3,5,17]:trestle(m,-16.94,y,7.56,1.1)

def reformer(m):
    tube_bank(m)
    purification(m)
    shift_section(m)
    aromatics(m)
    utilities(m,[(11.68,8.1,9.8)],[(14.46,-5.77,7.8),(-16.94,-5.77,7.8)],[(10.79,0,3.55),(10.79,0,6.58)])
