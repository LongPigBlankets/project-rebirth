"""Chemical plant, 40 × 120 m. Process lines enter only the lowest storey."""
from equipment import *
from chemical_front import front
from chemical_trains import train, finish as enamel_finish
from chemical_halls import halls, FRONT, BACK
from polymer_finish import finish as metal_finish, union, station_finish

CENTERS=(-10.446,0,10.446)


def finish():
    enamel_finish()
    metal_finish()


def interrupted_rail(m,left,right,y,z,gates):
    for a,b in sorted(gates):
        if a>left+.05:rail(m,(left,y,z),(a,y,z))
        left=b
    if right>left+.05:rail(m,(left,y,z),(right,y,z))


def switchback(m,x):
    # The 1 m intermediate landing turns the lower flight back toward the bridge.
    for i in range(2):
        d=2*i-1
        u=x+.534*d
        a,b=(-34.01,-37.13) if i==0 else (-37.13,-34.01)
        z=.11+2.2*i
        for j in range(12):
            m.box(u,a+d*(j+.52)*.26,z+2.2*(j+1)/12-.071,.98,.278,.071,'galv')
            m.box(u,a+d*(j+.019)*.26,z+2.2*(j+1)/12-.018,.98,.037,.024,'yellow')
        for s in SIDES:
            m.beam((u+.47*s,a,z-.004),(u+.47*s,b,z+2.131),.097,.158,'gun')
            rail(m,(u+.47*s,a,z+.107),(u+.47*s,b,z+2.2))
    deck(m,x-1.062,x+1.062,-38.18,-37.13,2.31,'flr')
    for s in SIDES:
        u=x+s*.947
        m.box(u,-37.98,.109,.42,.403,.203,'concrete')
        m.box(u,-37.98,.31,.128,.161,1.866,'graphite')
        m.beam((u,-37.98,1.231),(u,-37.13,2.17),.118,.129,'gun')
    m.box(x+.534,-33.87,4.375,1.048,.29,.135,'galv')
    for u in (x,x+1.068):rail(m,(u,-34.01,4.51),(u,-33.73,4.51))


def walkways(m,lab=False):
    m.group('Reactor floor access')
    deck(m,-15.19,15.691,-33.73,-32.14,4.51,'l' if lab else 'lr')
    starts=(-7.61,13.15)
    interrupted_rail(m,-15.19,15.691,-33.73,4.51,[(x,x+1.068) for x in starts])
    interrupted_rail(m,-15.19,15.691,-32.14,4.51,[(x+4.185,x+5.245) for x in CENTERS])
    for x in starts:switchback(m,x)
    m.group('Dosing floor access')
    deck(m,-15.18,13.38,-.57,.78,12.48,'lr')
    interrupted_rail(m,-15.18,13.38,.78,12.48,[(12.24,13.19)]+([(-.86,.86)] if lab else []))
    interrupted_rail(m,-15.18,13.38,-.57,12.48,[(x-4.44,x-.98) for x in CENTERS] if not lab else [(x-.86,x+.86) for x in CENTERS])
    cage(m,12.72,.86,.11,12.48,side=1)
    for z in (1.83,4.52,7.14,9.84,12.26):
        m.box(12.72,.549,z,.81,.677,.123,'gun')
    for y,z,posts in [(-32.94,4.51,(-14.7,-9.1,-4.2,1.34,6.89,11.31,15.15)),
                      (.12,12.48,(-14.33,-9.19,-4.1,1.33,6.85,12.72))]:
        m.group('Bridge supports %g'%z)
        for u in posts:
            m.box(u,y,.11,.628,.65,.36,'concrete')
            m.box(u,y,.461,.42,.423,.099,'gun')
            m.box(u,y,.56,.213,.228,z-.922,'graphite')
            m.box(u,y,z-.383,.238,1.411,.247,'steel')
            for q in SIDES:
                m.beam((u,y,z-1.057),(u,y+q*.612,z-.371),.124,.138,'steel')
        for v in (y-.54,y+.54):
            m.box((posts[0]+posts[-1])/2,v,z-.34,posts[-1]-posts[0]+.47,.131,.201,'gun')


def ground_manifold(m,x,rear,front=FRONT):
    # The rack is free-standing. Only the short horizontal sleeve crosses
    # the building envelope. All heights are in metres from the pad.
    y=BACK if rear else front
    sign=1 if rear else -1
    v=y+1.38*sign
    if rear:
        m.group('Return sump %g'%x)
        m.box(x,v,.109,2.778,1.073,.13,'graphite')
        for i in range(24):m.box(x+(i-11.5)*.112,v,.235,.072,1.014,.034,'steel')
    elif front==FRONT:
        m.group('Rack drops %g'%x)
        for i in range(3):
            u=x+(i-1)*.81
            source=3.24+.955-i*.382
            bottom=8.02+(-.004,.046,.048)[i]
            if i==0:
                # Offset the lowest branch toward the building below the rack.
                m.roundpipe([(u,source,bottom),(u,source,7.42),(u,v,7.42),(u,v,3.29)],.137,'stainless',.29)
            else:
                top=8.89+.602*i
                m.roundpipe([(u,source,bottom),(u,source,top),(u,v,top),(u,v,3.29)],.137,'stainless',.351)
            union(m,(u,v,5.83),(0,0,1),.137)
        for s in SIDES:
            u=x+s*1.176
            m.box(u,v,.11,.401,.447,.251,'concrete')
            m.box(u,v,.361,.133,.142,6.53,'graphite')
            m.beam((u,v,5.976),(u-s*.712,v,6.888),.095,.095,'gun')
        for z in (3.81,6.91):
            m.box(x,v+.207,z,2.436,.144,.137,'gun')
            for q in (-1,0,1):m.ring(x+q*.81,v,z+.069,.161,.031,'steel','Z',20)
    m.group('Ground entries %s %g'%('rear' if rear else 'front',x))
    m.box(x,y+sign*.05,.704,2.52,.115,2.679,'graphite')
    m.box(x,y+sign*.121,.814,2.35,.04,2.46,'galv')
    for i in range(3):
        u=x+(i-1)*.81
        h=(1.23,1.981,2.712)[i]
        end=.216 if rear else 3.29
        m.roundpipe([(u,v,end),(u,v,h),(u,y-sign*.447,h)],.137,'stainless',.329)
        union(m,(u,y+sign*.403,h),(0,1,0),.148,8)
        m.rod((u,y+sign*.101,h),(u,y+sign*.212,h),.27,'gun',32)
        m.rod((u,y+sign*.206,h),(u,y+sign*.252,h),.231,('viridian','yellow','railred')[i],24)
        # Leave the service side of the valve outside the cladding.
        w=y+sign*.821
        m.rod((u,w-.122,h),(u,w+.122,h),.184,'steel',20)
        m.rod((u,w,h),(u,w,h+.329),.047,'brass',12)
        m.ring(u,w,h+.318,.162,.027,'red','Z',22)
        for j in range(3):
            a=j*pi/3
            m.rod((u-.167*cos(a),w-.167*sin(a),h+.318),(u+.167*cos(a),w+.167*sin(a),h+.318),.017,'red',8)


def build(m):
    front(m)
    m.group('Press and batch header')
    rack(m,-39.81,-14.41,14.841,5.81,5,True)
    for x in CENTERS:train(m,x,'peacock' if x==0 else 'china')
    walkways(m)
    m.group('Scrubber and recovery header')
    rack(m,3.24,-14.94,14.56,8.02,6,True)
    halls(m)
    for x in (-11,11):
        for rear in (False,True):ground_manifold(m,x,rear)
    station_finish(m)
    m.front=(.387,-1,.596)
    m.detail=((.398,-1,.413),(0,-26,8),39.22)
