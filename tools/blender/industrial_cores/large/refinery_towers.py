"""Refinery's pair of 12 m columns. Stationary assemblies in plant coordinates."""
from firing import *
from polymer_finish import union

Y=-11.85
LEVELS=(5.6,12.9,20.2,27.5,34.8,42.1,48.3)
BRIDGES=(12.9,34.8)
HEAD=49.114
STEP=tau/64


def polar(x,a,r,z,b=0,*,cy=Y):
    return (x+r*cos(a)-b*sin(a),cy+r*sin(a)+b*cos(a),z)


def shell_body(m,x,cy,head,courses):
    def pt(a,r,z,b=0):return polar(x,a,r,z,b,cy=cy)
    m.cyl(x,cy,.11,6.454,.74,'concrete',72)
    m.cyl(x,cy,.85,6,3.93,'graphite',72)
    collar(m,x,cy,1.11,6.165,'steel',.338,32)
    for i in range(32):
        a=tau*i/32
        m.rot(*pt(a,6.134,.954),.468,.429,.202,'gun',(0,0,a))
        for b in [-.132,.132]:m.cyl(*pt(a,6.257,1.046,b),.064,.127,'brass',6)
        m.rot(*pt(a,6.057,2.794),.173,.1,3.421,'gun',(0,0,a))
    for i in range(courses):
        z=4.78+i*(head-4.78)/courses
        h=(head-4.78)/courses
        m.cyl(x,cy,z,6,h,('shell:0.78','shell:0.83','shell:0.81')[i%3],96)
        m.cyl(x,cy,z-.026,6.018,.052,'steel',96)
        for j in range(24):
            a=tau*(j+.5*(i%2))/24
            m.rot(*pt(a,6,z+h/2),.028,.036,h-.065,'steel',(0,0,a))
    # A dished head with individual gores and a through nozzle on centre.
    m.m.solid([[(x+6*cos(i*pi/32)*cos(j*tau/96),cy+6*cos(i*pi/32)*sin(j*tau/96),
                 head+2.886*sin(i*pi/32)) for j in range(96)] for i in range(16)],'shell:0.87')
    for j in range(24):
        a=j*tau/24
        m.tube([pt(a,6.012*cos(i*pi/32),head+2.886*sin(i*pi/32)) for i in range(15)],.026,'steel',8)


def shell(m,x):
    m.group('Distillation column %g %g'%(x,Y))
    shell_body(m,x,Y,HEAD,22)
    m.cyl(x,Y,51.75,1.198,1.081,'steel',48)
    collar(m,x,Y,52.902,1.32,'gun',.223,28)
    for i in range(24):
        m.cyl(*polar(x,tau*i/24,1.17,53.008),.054,.106,'brass',6)


def gallery(m,x,z,r,w,openings,crown=False,*,cy=Y,group=None):
    """Radial decking remains continuous at access gates. Openings use sectors."""
    m.group(group or 'Tower walkways %g'%x)
    def pt(a,r,z,b=0):return polar(x,a,r,z,b,cy=cy)
    for j in range(64):
        a=STEP*j
        b=STEP*(j+1)
        m.m.solid([[pt(t,d,h) for t,d in [(a,r),(a,w),(b,w),(b,r)]]
                   for h in (z-.133,z)],'gun')
        m.beam(pt(a,r,z),pt(a,w,z),.044,.026,'galv')
        if j%4==0:
            if crown:
                m.rod(pt(a,2.84,51.554),pt(a,2.84,z-.113),.099,'gun')
                m.beam(pt(a,2.84,51.63),pt(a,3.49,z-.131),.089,.116,'steel')
            else:
                m.beam(pt(a,5.965,z-.996),pt(a,7.112,z-.147),.108,.155,'gun')
                m.beam(pt(a,5.993,z-.166),pt(a,7.217,z-.166),.138,.152,'steel')
        if j in openings:continue
        if j%2==0 or (j-1)%64 in openings:
            m.cyl(*pt(a,w,z-.083),.039,1.176,'yellow',10)
        if (j+1)%64 in openings:m.cyl(*pt(b,w,z-.083),.039,1.176,'yellow',10)
        for h in [.547,1.055]:
            m.rod(pt(a,w,z+h),pt(b,w,z+h),.034,'yellow',8)
        m.beam(pt(a,w,z+.071),pt(b,w,z+.071),.045,.146,'railred')
    if not crown:
        m.cyl(x,cy,z-.861,6.048,.609,'railred:0.76',96)
        for h in [-.867,-.257]:m.cyl(x,cy,z+h,6.064,.029,'gun',96)


def flight(m,x,az,b,z,r=7.54,*,cy=Y):
    """Outward cage and tangential rungs. Each flight finishes outside the deck."""
    a=az*STEP
    def pt(d,h,t=0):return polar(x,a,d,h,t,cy=cy)
    for s in SIDES:
        m.rod(pt(r,b,.318*s),pt(r,z+1.056,.318*s),.047,'gun',10)
        for h in [b+.129,b+2.65,b+4.854,z-.127]:
            if h>z:continue
            m.beam(pt(r,h,.318*s),pt(5.978,h,.318*s),.082,.075,'steel')
        for height in ([b,z] if b>.2 else [z]):
            m.cyl(*pt(7.183,height-.073,.703*s),.035,1.136,'yellow',8)
            for h in [.547,1.055]:
                m.rod(pt(r,height+h,.318*s),pt(7.183,height+h,.703*s),.032,'yellow',8)
    for j in range(ceil((z-b)/.292)):
        h=z-(z-b)*j/ceil((z-b)/.292)
        if h>b+.105:m.rod(pt(r,h,-.32),pt(r,h,.32),.028,'galv',8)
    for j in range(ceil((z-b-2)/.76)):
        h=b+2+.76*j
        m.tube([pt(r+.447*sin(t*pi/12),h,.401*cos(t*pi/12)) for t in range(13)],.024,'railred',8)
    for t in [.25,.5,.75]:
        m.rod(pt(r+.447*sin(t*pi),b+2,.401*cos(t*pi)),
              pt(r+.447*sin(t*pi),z+.019,.401*cos(t*pi)),.021,'steel',8)
    for h in [b,z]:
        if h>.2:m.rot(*pt(7.289,h-.072),.49,.872,.123,'steel',(0,0,a))
        else:m.rot(*pt(r,.16),.434,.919,.1,'concrete',(0,0,a))


def crown(m,x,s):
    """Ladder from the shoulder gallery to a guarded crossing over the dome."""
    az=56 if s>0 else 40
    a=az*STEP
    top=52.483
    gallery(m,x,top,1.194,3.534,{az-2,az-1,az,az+1},True)
    m.rot(*polar(x,a,4.926,top-.069),3.011,1.384,.138,'gun',(0,0,a))
    for j in range(22):
        m.rot(*polar(x,a,3.502+j*.137,top),.054,1.381,.024,'galv',(0,0,a))
    for q in SIDES:
        t=q*.684
        m.beam(polar(x,a,3.379,top-.152,t),polar(x,a,6.407,top-.152,t),.112,.194,'gun')
        m.beam(polar(x,a,5.957,48.747,t),polar(x,a,6.107,top-.184,t),.141,.133,'gun')
        rail(m,polar(x,a,3.459,top,t),polar(x,a,6.408,top,t))
        m.rod(polar(x,a,6.474,48.3,.311*q),polar(x,a,6.474,top+1.042,.311*q),.049,'steel')
        m.rod(polar(x,a,6.474,top+1.042,.311*q),polar(x,a,6.408,top+1.042,t),.032,'yellow')
    for j in range(15):
        h=48.534+.276*j
        m.rod(polar(x,a,6.474,h,-.315),polar(x,a,6.474,h,.315),.026,'silver')
    for j in range(4):
        m.tube([polar(x,a,6.474+.369*sin(t*pi/12),50.18+j*.672,.391*cos(t*pi/12))
                for t in range(13)],.027,'railred',8)
    for i in [-1,1]:
        u=x+i*1.94;v=Y-.544
        m.cyl(u,v,51.609,.182,1.668,'gun',24)
        union(m,(u,v,53.135),(0,0,1),.183,8)
        m.cyl(u,v,53.308,.227,.176,'railred',24)
        m.cyl(u,v,53.48,.152,.274,'stainless',20)
        m.cyl(u,v,53.75,.217,.098,'gun',20)


def services(m,x,s):
    m.group('Column draws %g'%x)
    for i,z in enumerate(LEVELS):
        # Bolted, side-hinged covers sit clear of the main risers.
        a=STEP*(54 if s>0 else 42)
        pt=lambda d,h,t=0:polar(x,a,d,h,t)
        axis=(cos(a),sin(a),0)
        m.rod(pt(5.907,z+.767),pt(6.263,z+.767),.311,'gun',32)
        union(m,pt(6.153,z+.767),axis,.268,12)
        m.rod(pt(6.254,z+.767),pt(6.351,z+.767),.327,'stainless',32)
        m.cyl(*pt(6.228,z+.539,.392),.059,.477,'railred',10)
        if i==len(LEVELS)-1:break
        u=x+s*(i-2.5)*.717
        v=Y-7.729
        h=z+2.755
        m.roundpipe([(u,Y-5.531,h),(u,v,h),(u,v,.139)],.17,'stainless',.565)
        union(m,(u,Y-6.323,h),(0,1,0),.17,10)
        m.box(u,v,.108,.542,.52,.138,'steel')
        union(m,(u,v,1.149),(0,0,1),.17,8)
        m.cyl(u,v,1.296,.197,.41,'railred')
        union(m,(u,v,1.849),(0,0,1),.17,8)
        for t in LEVELS[:i+1]:
            m.box(u,v+.527,t-.202,.147,1.485,.146,'gun')
            m.ring(u,v,t+.154,.192,.026,'gun','Z',16)
            for q in SIDES:m.box(u+q*.181,v,t-.139,.069,.101,.302,'steel')


def overhead(m,x,s):
    m.group('Tower overhead %d'%s)
    v=-.94
    levels=[6,14,22,30,38,46,54,57.11]
    frame(m,x-1.4,x+1.4,v-1.427,v+1.427,levels,back=False)
    m.roundpipe([(x,Y,51.46),(x,Y,58.147),(x,v,58.147),(x,v,3.52),
                 (x,3.29,3.52),(x,3.29,.11)],.971,'stainless',2.12)
    for z in levels[:-1]:
        collar(m,x,v,z,1.034,'gun',.187,20)
        for q in SIDES:
            m.box(x+q*1.199,v,z-.126,.453,2.855,.126,'graphite')
            m.box(x+q*1.045,v,z-.012,.242,.572,.116,'steel')
    for z in range(7,55,3):m.cyl(x,v,z,.983,.064,'steel',48)
    # Saddle clamps and bolted flanges terminate inside the 60 m envelope.
    for y in [-8.51,-4.232]:
        m.rod((x,y-.124,58.147),(x,y+.124,58.147),1.082,'gun',44)
        m.box(x,y,56.951,2.137,.37,.183,'gun')
        for q in SIDES:m.box(x+q*.638,y,57.101,.219,.241,.243,'steel')
    for q in SIDES:
        y=-6.243+q*.097
        m.rod((x,y-.077,58.147),(x,y+.077,58.147),1.082,'steel',48)
    m.rod((x,-6.267,58.147),(x,-6.219,58.147),1.058,'gasket',48)
    for j in range(24):
        a=tau*j/24
        u=x+1.024*cos(a); h=58.147+1.024*sin(a)
        m.rod((u,-6.476,h),(u,-6.01,h),.041,'brass',6)
    union(m,(x,Y,54.383),(0,0,1),.814,24)
    for q in SIDES:
        u=x+q*.949
        m.box(u,-5.78,56.558,.237,6.95,.459,'graphite')
        m.beam((x+q*1.39,-2.357,53.926),(u,-8.742,56.736),.224,.233,'gun')
        m.beam((x+q*1.39,-2.357,57.01),(u,-2.536,56.746),.218,.201,'gun')
        m.box(x+q*1.39,-2.357,53.724,.303,.352,.489,'steel')
        m.box(u,-8.672,56.519,.289,.487,.474,'gun')
    m.box(x,3.29,.109,2.162,2.064,.284,'concrete')
    collar(m,x,3.29,.445,1.031,'gun',.21,24)
    # Stagger all four vertical utilities outside the riser truss.
    for i,h in enumerate([15.8,18.1,23.1,25.4]):
        u=x+s*(1.914+.532*i)
        m.roundpipe([(u,v,.124),(u,v,h),(u,Y+4.371,h)],.151,'steel')
        union(m,(u,-3.799,h),(0,1,0),.151)
        for b in range(3,int(h),5):
            m.ring(u,v,b,.176,.029,'gun','Z',20)
        m.box(u,v,.11,.436,.433,.156,'gun')
    for h in [3,8,13,18,23]:
        reach=3.851
        m.box(x+s*(1.392+reach)*.5,v+.218,h-.168,reach-1.392,.143,.185,'gun')
        m.box(x+s*1.398,v,h-.261,.147,2.941,.209,'gun')
        m.beam((x+s*1.395,v+1.415,h-1.217),(x+s*3.704,v+.215,h-.144),.13,.121,'steel')


def towers(m):
    for s in SIDES:
        x=8.38*s
        shell(m,x)
        flights=[(38 if i%2==0 else 40) if s>0 else (58 if i%2==0 else 56) for i in range(len(LEVELS))]
        for i,z in enumerate(LEVELS):
            gates=set()
            for j in flights[i:i+2]:gates.update([j-1,j])
            if z in BRIDGES:gates.update([31,32] if s>0 else [63,0])
            gallery(m,x,z,6.008,7.209,gates)
            flight(m,x,flights[i],LEVELS[i-1] if i else .11,z)
        crown(m,x,s)
        services(m,x,s)
        overhead(m,x,s)
    m.group('Tower crossover bridges')
    for z in BRIDGES:
        deck(m,-1.236,1.236,Y-.706,Y+.706,z,'fb' if z>13 else 'b')
        if z<13:
            for side in SIDES:rail(m,(side*.622,Y-.706,z),(side*1.236,Y-.706,z))
        for q in SIDES:
            m.box(0,Y+.624*q,z-.288,3.514,.137,.177,'graphite')
            for s in SIDES:m.beam((s*2.474,Y+.624*q,z-1.483),(s*.572,Y+.624*q,z-.223),.128,.135,'steel')
