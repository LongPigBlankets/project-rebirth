"""G1 hot bays. Dimensions in metres, 45 m to the crown frame."""
from metal_bay_kit import *

# Radii follow the hearth, shoulder, shaft and throat of furnace_g2.blend.
# Keep the hearth slender under the full-size burden elevator.
SMELT_RADIUS=6.2
ALLOY_RADIUS=3.88

def furnace(m,x,y,r):
    m.group('Blast furnace / brick hearth')
    m.cyl(x,y,.11,r+.54,.88,'concrete',64)
    m.cyl(x,y,.99,r*.946,1.39,'iron',64,r)
    # Refractory courses, with staggered vertical joints.
    for i in range(14):
        z=2.38+i*.52
        m.cyl(x,y,z,r-.018,.52,'ironScale',64)
        m.cyl(x,y,z,r,.495,m.vary('kiln'),64)
        for j in range(32):
            a=(j+(i%2)*.5)*tau/32
            m.rot(x+(r-.004)*cos(a),y+(r-.004)*sin(a),z+.248,.02,.032,.493,'ironScale',(0,0,a))
    for z in (2.38,6,9.66):collar(m,x,y,z,r+.085,'iron',.34,32)
    m.cyl(x,y,9.66,r,3.24,'kiln',64,r*.85)
    m.cyl(x,y,12.9,r*.85,1.57,'blast',64,r*.925)
    m.cyl(x,y,14.47,r*.925,1.7,'ironScale',64,r*.966)
    for z,a in [(12.9,.85),(14.47,.925),(16.17,.966)]:
        collar(m,x,y,z,r*a+.09,'iron',.28,32)
    m.group('Blast furnace / tapered stack')
    # Two slopes to the neck. Steel binding courses sit proud of the seams.
    radii=[r*f for f in (.966,.943,.909,.871,.837,.781,.736,.69,.641,.593,.544)]
    for j,(a,b) in enumerate(zip(radii,radii[1:])):
        z=16.17+2.17*j
        m.cyl(x,y,z,a,2.17,m.vary('ironScale'),64,b)
        if j:collar(m,x,y,z,a+.062,'iron',.32 if j in (4,9) else .108,24)
        for i in range(24):
            u,v=cos(tau*i/24),sin(tau*i/24)
            m.beam((x+a*u,y+a*v,z),(x+b*u,y+b*v,z+2.17),.083,.099,'blast')
    for j in (0,4,9):
        balcony(m,x,y,16.17+j*2.17,radii[j],.86,.16,True)
    for j,k in [(0,4),(4,9)]:
        z=16.17+j*2.17
        h=16.17+k*2.17
        cage(m,x,y+radii[j]+.65,z,h,1)
        deck(m,x-.6,x+.6,y+radii[k]+.1,y+radii[j]+.78,h,'lr')
    m.group('Blast furnace / sealed charging bell')
    # Flared hopper and shallow sealed crown, fed sideways from the elevator.
    for z,h,a,b,key in [(37.87,1.24,.544,.578,'blast'),(39.11,2.36,.46,.714,'gun'),
                        (41.47,1.08,.735,.735,'ironScale'),(42.55,.88,.735,.578,'gun'),
                        (43.43,.48,.578,.17,'ironScale')]:
        m.cyl(x,y,z,r*a,h,key,64,r*b)
    for z,a in [(39.11,.578),(41.47,.735),(42.55,.735)]:
        collar(m,x,y,z,r*a+.075,'iron',.215,24)
    m.cyl(x,y,43.91,.46,.84,'steel')
    w=.735*r+.39
    for s in SIDES:
        m.box(x,y+s*w,37.71,.39,.34,7.03,'mill')
        m.beam((x,y+s*w,40),(x,y+s*r*.55,38.19),.28,.33,'gun')
    m.box(x,y,44.73,.71,2*w+.36,.27,'ochre')
    m.cyl(x,y,37.66,w+.25,.21,'gun',64)
    for i in range(8):
        u,v=cos(tau*i/8),sin(tau*i/8)
        m.beam((x+.57*r*u,y+.57*r*v,36.26),(x+w*u,y+w*v,37.68),.17,.17,'steel')

def dedicated(m):
    # Smaller hearth leaves the converter and its tilting supports accessible.
    x,y=-9.3,15.7
    furnace(m,x,y,ALLOY_RADIUS)
    m.group('Blast furnace / wind belt')
    m.ring(x,y,7.61,4.26,.349,'burner',n=64)
    for j in range(12):
        a=tau*(j+.5)/12
        u,v=cos(a),sin(a)
        m.roundpipe([(x+r*u,y+r*v,z) for r,z in [(4.26,7.6),(4.26,5.44),(3.43,5.06)]],.168,'gun',.27)
        collar(m,x+4.26*u,y+4.26*v,6.31,.21,'brassTap',.109,6)
    # Two hot blast stoves share the wind main at the back.
    for u in (-8.43,-3.81):
        m.cyl(u,24.84,.11,2.19,.52,'concrete',36)
        m.cyl(u,24.84,.63,1.91,16,'burner',40)
        m.oval(u,24.84,16.63,1.91,1.91,1.43,'blast',40)
        for j in range(8):collar(m,u,24.84,1.51+j*2.12,1.945,'iron',.124,12)
        m.roundpipe([(u,24.84,17.86),(u,24.84,19.4),(u,22,19.4),(u,22,7.61)],.416,'steel',.68)
    m.roundpipe([(-3.81,22,7.61),(x,22,7.61),(x,19.96,7.61)],.396,'burner',.48)
    m.roundpipe([(x,17.6,36.23),(x,21.34,36.23),(-2.78,21.34,36.23),
                 (-2.78,21.34,14.76),(-2.78,17.83,14.76)],.63,'galv',1.21)
    m.group('Blast furnace / burden elevator')
    frame(m,-15.39,-12.22,21.23,25,[6,12,18,24,30,36,42.72])
    m.box(-13.8,23.11,.11,1.91,2.24,42.49,'mill')
    for i in range(26):m.box(-13.8,23.11,1.4+1.61*i,2.06,2.38,.126,'iron')
    deck(m,-15.74,-11.89,20.8,25.41,42.74,'lrb')
    drive(m,-13.8,23.2,43.65,'green',2.41,.74)
    m.beam((-13.8,23.11,42.15),(x,y,42.15),1.35,1.26,'steel')
    m.group("Blast tap / taphole")
    m.rod((x,12.1,4.48),(x,11.49,4.48),.64,'iron',32)
