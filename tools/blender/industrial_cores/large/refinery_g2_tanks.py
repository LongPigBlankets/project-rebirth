"""Petroleum G2 inlet train. Retain the front sphere field and control house."""
from firing import *
from polymer_finish import union
from refinery_storage import bank, gas_holder
from refinery_towers import shell_body, gallery, flight, polar
from core_limits import G2_PETROLEUM_TANK_HEIGHT

CY=-36.18
LEVELS=(13.1,21.,28.9,36.8,44.7,52.6,60.5,68.4)
CROSSINGS=(21.,52.6)
HEAD=G2_PETROLEUM_TANK_HEIGHT-3


def tank(m,s):
    x=8.38*s
    name='Front process tank %g'%x
    m.group(name)
    shell_body(m,x,CY,HEAD,32)
    # Closed inspection hatch finishes flush with the 72 m datum.
    m.cyl(x,CY,HEAD+2.74,1.08,.195,'gun',48)
    m.cyl(x,CY,HEAD+2.935,1.15,.065,'stainless',48)
    for j in range(16):
        a=tau*j/16
        m.cyl(x+.981*cos(a),CY+.981*sin(a),HEAD+2.984,.053,.016,'brass',6)
    flights=[(4 if s>0 else 28)+s*2*(i%2) for i in range(len(LEVELS))]
    for i,z in enumerate(LEVELS):
        openings=set()
        for az in flights[i:i+2]:openings.update([az-1,az])
        if z in CROSSINGS:openings.update([31,32] if s>0 else [0,63])
        gallery(m,x,z,6.008,7.209,openings,cy=CY,group=name)
        flight(m,x,flights[i],LEVELS[i-1] if i else .11,z,cy=CY)
        # Inspection hatch, actuator and sample line above each landing.
        a=-pi/2+s*.19
        def pt(r,h,t=0):return polar(x,a,r,h,t,cy=CY)
        m.rod(pt(5.93,z+.82),pt(6.29,z+.82),.365,'gun',32)
        union(m,pt(6.13,z+.82),(cos(a),sin(a),0),.313,12)
        m.rod(pt(6.28,z+.82),pt(6.334,z+.82),.38,'silver',32)
        m.cyl(*pt(6.224,z+.56,.422),.063,.55,'bluecoat',12)
        m.rot(*pt(6.106,z+1.26,-.934),.25,.562,.45,'relay',(0,0,a))
        m.rot(*pt(6.239,z+1.26,-.934),.04,.36,.212,'teal',(0,0,a))
    # Bundle the inlet risers clear of the ladder flights, stair gates and spheres.
    for j in range(4):
        a=-pi/2+s*(.698+j*.105)
        def pt(r,h):return polar(x,a,r,h,cy=CY)
        u,v,_=pt(7.685,0)
        h=10.7+j*15.8
        r=.221 if j<3 else .283
        m.roundpipe([(16.18*s,v,7.76+.644*j),(u,v,7.76+.644*j),(u,v,h),pt(5.78,h)],r,'stainless',.627)
        union(m,pt(6.52,h),(cos(a),sin(a),0),r,12)
        collar(m,u,v,h-.943,r+.071,'gun',.149,10)
        for z in LEVELS:
            if z>h:break
            m.beam(pt(6.39,z-.246),pt(7.992,z-.246),.131,.143,'graphite')
            m.ring(u,v,z+.069,r+.023,.031,'gun','Z',24)
            m.beam(pt(6.012,z-1.428),pt(7.782,z-.283),.109,.11,'steel')
    # A high return runs down the opposite shoulder into the receiver rack.
    a=-pi/2-s*.55
    u,v,_=polar(x,a,7.86,0,cy=CY)
    m.roundpipe([polar(x,a,5.65,66.02,cy=CY),(u,v,66.02),(u,v,10.23),
                 (u,-40.31,10.23),(.998*s,-40.31,10.23),(.998*s,-39.41,9.42)],.335,'inox',.803)
    for z in LEVELS[:-1]:
        m.beam(polar(x,a,6.83,z-.238,cy=CY),(u,v,z-.238),.15,.176,'gun')
        collar(m,u,v,z+.22,.424,'steel',.17,12)
    for z in [6.25,33.62,64.83]:
        m.cyl(x,CY,z,6.023,.473,'bluecoat',96)
        for d in (-.052,.468):m.cyl(x,CY,z+d,6.039,.057,'gun',96)


def receivers(m):
    # Two floors bridge the north-south utility rack, leaving its six lines intact.
    m.group('Receiver support rack')
    for v in (CY-2.19,CY+2.19):
        for s in SIDES:
            u=1.964*s
            m.box(u,v,.11,.463,.534,.411,'concrete')
            m.box(u,v,.52,.212,.221,7.913,'relay')
        for h in (5.42,8.28):
            m.box(0,v,h-.241,4.218,.307,.241,'bluecoat')
            for s in SIDES:
                m.beam((1.964*s,v,h-1.03),(1.31*s,v,h-.184),.127,.151,'gun')
    for h in (5.42,8.28):
        for s in SIDES:
            m.box(1.964*s,CY,h-.204,.157,5.34,.204,'graphite')
            x=.998*s
            z=h+1.14
            m.group('Naphtha and reflux drums %.2f %.2f'%(x,z))
            drum(m,x,CY,z,.797,6.54,'tank','Y',False)
            for t in SIDES:
                m.box(x,CY+t*2.19,h,1.246,.314,.57,'gun')
                m.ring(x,CY+t*1.19,z,.805,.031,'steel','Y',40)
                u=CY+t*1.35
                m.rod((x+s*.709,u,z),(x+s*1.63,u,z),.169,'steel',24)
                union(m,(x+s*1.135,u,z),(1,0,0),.169,8)
            m.roundpipe([(x,CY+3.644,z),(x,CY+4.41,z),(x,CY+4.41,h-.32)],.137,'galv',.269)
            collar(m,x,CY+4.41,h+.442,.231,'bluecoat')
        m.group('Receiver support rack')
    for s in SIDES:
        m.cyl(.998*s,CY+4.41,6.56,.137,1.407,'galv')
        m.roundpipe([(.998*s,CY+4.41,5.1),(.998*s,CY+4.41,4.778),(.955*s,CY+4.41,4.473)],.137,'galv')
    for z in CROSSINGS:
        deck(m,-1.233,1.233,CY-.702,CY+.702,z,'fb')
        for s in SIDES:
            m.box(0,CY+.63*s,z-.294,3.77,.153,.171,'gun')
            for t in SIDES:
                m.beam((2.528*t,CY+.63*s,z-1.566),(.509*t,CY+.63*s,z-.233),.119,.135,'steel')


def storage(m):
    for x in (-12.66,-5.71,1.24):
        for y in (-54.98,-46.51):gas_holder(m,x,y)
    for s in SIDES:
        tank(m,s)
        bank(m,[s*8.38-5.07+5.13*i for i in range(3)],-24.63,-26.325,-22.38,s,7.91*s,CY,tank=True)
    bank(m,[7.82,13.11],-45.74,-44.033,-47.11,1,10.234,CY,tank=True)
    receivers(m)
