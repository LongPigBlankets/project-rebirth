"""Bottling plant equipment, wash-house fittings and surviving footings."""
from math import cos, sin, tau
from random import Random
from ruined_warehouses import F, STONE, IRON, BLACK, RUST, beam, turn
from refinery_detail import tubing, METAL, LIGHT, DEEP
from bottling_finish import BottlingFinish, weather_plant

WHITE, BLUE, TEAL='wall_F5ECDC','53819A','478B83'


def tank(m,x,y,z,r,h,tilt):
    # Spun shoulders, rolled shell, access cover and bolted inspection hatch.
    n=32 if m.near else 16 if not m.far else 10
    def post(a,b,s,t,c):
        m.post((x,y,z+a),(x,y,z+b),r*s,c,tip=r*t,sides=n)
    post(0,.29,.75,1,IRON)
    post(.29,h,1,1,'steel_F8F6EE')
    post(h,h+.27,1,.92,'steel_FBF9F6')
    post(h+.27,h+.61,.92,.25,'steel_EBE9E1')
    post(h+.61,h+.83,.24,.24,DEEP)
    post(h+.83,h+.91,.26,.26,METAL)
    for l in (.34,h*.42,h*.74,h-.05):
        post(l,l+.083,1.022,1.022,IRON)
    if not m.far:
        for i in range(9):
            a=tau*i/9
            u,v=x+r*cos(a),y+r*sin(a)
            m.rod((u,v,z+.3),(u,v,z+h),.034,RUST if i%4==2 else DEEP)
            if m.near:
                m.rod((u,v,z+h),(x+.92*r*cos(a),y+.92*r*sin(a),z+h+.29),.039,IRON)
                m.rod((x+.92*r*cos(a),y+.92*r*sin(a),z+h+.29),
                      (x+.24*r*cos(a),y+.24*r*sin(a),z+h+.63),.031,IRON)
        for a,b,s,c in [(-.09,.19,.51,DEEP),(.19,.28,.57,RUST),(.28,.32,.44,METAL),(.32,.35,.28,BLACK)]:
            m.post((x,y-r-a,z+1.2),(x,y-r-b,z+1.2),s,c,sides=n)
        if m.near:
            for i in range(10):
                a=tau*i/10
                u=x+.49*cos(a)
                w=z+1.2+.49*sin(a)
                m.rod((u,y-r-.27,w),(u,y-r-.35,w),.046,LIGHT)
                m.box(x+r*.21*cos(a),y+r*.21*sin(a),z+h+.91,.082,.082,.078,IRON)
            # Gauge glass and its guard, down the right shoulder.
            u,v=x+r*.62,y-r*.82
            for dx,c in [(0,LIGHT),(-.112,IRON),(.112,IRON)]:
                m.rod((u+dx,v,z+.71),(u+dx,v,z+h-.57),.043,c)
            for w in (.71,h-.57):
                m.box(u,v+.09,z+w,.34,.4,.16,RUST)
    if tilt:
        for i,(u,v,t) in enumerate(m.vertices):
            m.vertices[i]=(x+cos(tilt)*(u-x)+sin(tilt)*(t-z),v,z-sin(tilt)*(u-x)+cos(tilt)*(t-z))


def headers(m,heavy):
    if heavy:
        tubing(m,[(-5.36,7.56,10.18),(-5.36,7.56,11.02),(-8.83,7.56,11.02),
                  (-8.83,7.56,7.03),(-8.83,4.38,6.41),(-8.4,2.1,4.38)],.18)
        tubing(m,[(2.69,7.63,11.38),(3.09,7.63,12.36),(5.01,7.63,11.88),(5.4,7.63,9.11)],.17)
        tubing(m,[(.02,-3,2.62),(.66,-3,2.65),(.66,-4.17,2.41)],.17)
        for j in range(2):
            tubing(m,[(3.28,-9+j,5.89),(3.28,-9+j,6.6),(.61,-8+j,5.61),(-1.48,-7+j,3.21)],.12)
    else:
        for x,y,z,w in [(-5.36,7.56,12.9,-8.84),(1.59,7.52,14.22,5.42),(-4.97,-6.39,12,-9.39)]:
            tubing(m,[(x,y,z-.15),(x,y,z+1.02),(w,y,z+1.02),(w,y,6.46),(w,y-2.9,6.46),(w,y-2.9,5.8)],.19)
        # A second, narrower return and a crossover behind the leaning tank.
        tubing(m,[(-5.36,4.97,8.61),(-5.36,3.61,8.61),(-5.36,3.61,10.81),
                  (-1.12,3.61,10.81),(-1.12,3.61,7.51),(1.59,3.61,7.51),(1.59,4.71,7.51)],.16)
        tubing(m,[(-7.03,-4.78,7.97),(-7.03,-2.86,7.97),(-9.32,-2.86,7.97),
                  (-9.32,5.1,7.97),(-9.32,5.1,5.83)],.14)
        if not m.far:
            tubing(m,[(-8.31,7.56,6.01),(-8.31,7.56,13.38),(-5.86,7.56,13.38),
                      (-5.86,7.56,12.64)],.092)
            tubing(m,[(4.98,7.52,6.01),(4.98,7.52,14.68),(2.24,7.52,14.68),(2.24,7.52,14.01)],.095)
        beam(m,(-8.64,-6.39,5.95),(-5.77,-6.39,6.94),.33,IRON)
    if not m.far:
        for i in range(3):
            x=-9.15+i*.36
            tubing(m,[(x,-8,.46),(x,9,.46),(x,9,5.5)],.13)


def wash_house(m,heavy):
    # Scarred deck lip, drain, remnants of tile and conduit on the broken floor.
    z=5.89
    m.box(6.45,-11.18,5.42,7.12,.18,.22,STONE)
    m.box(2.97,-3.6,5.34,.23,15.14,.26,STONE)
    if heavy:
        rng=Random(411)
        for x,y in [(4.32,-10.11),(8.61,-3.45),(7.54,6.98),(-2.41,4.84)]:
            for j in range(18 if m.near else 6 if not m.far else 2):
                u,v=x+rng.uniform(-1.,1.),y+rng.uniform(-.71,.71)
                k=len(m.vertices)
                m.box(u,v,z,rng.uniform(.28,.78),.34,rng.uniform(.11,.39),[WHITE,STONE,BLUE][j%3])
                turn(m,k,u,v,rng.random()*tau)
        for j in range(3):
            beam(m,(4.2+j*.39,-8.4,z+.13),(5.71+j*.35,-4.91,z+.36),.085,RUST)
        m.box(6.33,-8.81,z,4.21,.14,.19,IRON)
        for i in range(6):
            beam(m,(4.31+i*.75,-8.81,z+.09),(4.57+i*.75,-6.47,z+.18),.055,IRON)
        return
    # Folded drip edges run round mineral felt. The old roof vent has open louvres.
    m.box(6.45,-3.56,11.287,7.23,15.24,.021,'554F47')
    for x in [2.87,10.04]:
        m.box(x,-3.56,11.27,.16,15.29,.21,DEEP)
    for y in [-11.16,4.03]:
        m.box(6.46,y,11.27,7.26,.16,.19,IRON)
    for y in [-3.87,3.47]:
        tubing(m,[(10.,y,11.36),(10.29,y,11.36),(10.29,y,.62),(10.77,y,.62)],.111)
    for y in [-7.4,0,7.4]:
        m.box(10.08,y,6.87,.39,7.05,.18,STONE)
        m.box(10.048,y,1.32,.063,7.36,.62,BLUE)
        if not m.far:
            m.box(10.09,y,8.13,.083,6.72,.089,IRON)
            for j in range(3):
                m.box(10.09,y-3.32+j*3.32,6.91,.12,.1,3.14,IRON)
    m.box(6.45,-11.25,6.87,6.04,.45,.19,STONE)
    m.box(6.45,-11.07,8.12,5.72,.11,.091,IRON)
    if not m.near: return
    for j in range(6):
        m.box(7.98,-4.727,11.36+j*.095,1.69,.11,.053,METAL)
        m.box(8.88,-3.4,11.36+j*.095,.11,2.52,.053,METAL)
    for y in [-3.87,3.47]:
        for i in range(6):
            m.box(10.24,y,.97+i*1.83,.41,.27,.074,IRON)
    for j in range(2):
        x=-9.6+j*.52
        for k in range(8):
            m.box(x,4.81+k*.81,5.89,.3,.09,.12,RUST)
    for i in range(5):
        m.box(9.65,-10.95+i*3.73,10.93,.69,.53,.25,WHITE)


def footings(m):
    """Shorn shell flanges on concrete pads, with torn strips and exposed studs."""
    for j,(x,y) in enumerate([(-5.36,7.56),(1.59,7.52),(-6.76,-6.39)]):
        n=40 if m.near else 24 if not m.far else 14
        m.post((x,y,F),(x,y,.5),2.57,STONE,sides=n)
        m.post((x,y,.5),(x,y,.541),2.41,IRON,sides=n)
        m.post((x,y,.541),(x,y,.56),2.12,'665E53',sides=n)
        def point(i,r,z):
            t=tau*i/n+j*1.84
            return (x+cos(t)*r,y+sin(t)*r,z)
        def lip(i):
            t=tau*i/n
            return point(i,2.24+.21*sin(t*5),.62+(.33+.17*sin(5*t)+.08*cos(13*t))*(1+sin(t+j)))
        for i in range(n):
            if sin(i*tau/n+j)>.18 or i%13==1:
                p=[point(i,2.26,.53),point(i+1,2.26,.53),lip(i+1),lip(i)]
                m.poly(p,RUST if i%5==1 else METAL)
                m.poly(p[::-1],RUST if i%4==0 else DEEP)
                if m.near: beam(m,lip(i),lip(i+1),.032,RUST)
            if not m.far and i%2==0:
                m.post(point(i,2.33,.53),point(i,2.33,.69),.063,RUST,sides=6)
        if m.far: continue
        for k in range(4):
            a=tau*k/4
            m.box(x+cos(a)*1.11,y+sin(a)*1.11,.56,.34,.34,.057,IRON)
        tubing(m,[(x+.12,y,.55),(x+.12,y,.97),(x+.71,y,.97),(x+.93,y,.83)],.126)


def filling(m,heavy):
    """Side chains, guide bars and rotary filler. Loose bottles have separate visibility."""
    y=-6.11 if heavy else -10.43
    for x in [-7.5,-4,-.5,2.5]:
        for dy in [-.6,.6]:
            m.box(x,y+dy,F,.16,.16,1.74,IRON)
            m.box(x,y+dy,F,.37,.36,.12,RUST)
        m.box(x,y,.65,.17,1.41,.11,IRON)
    m.box(-2.5,y,1.94,10.5,1.46,.32,TEAL)
    for dy in [-.74,.74]:
        m.box(-2.5,y+dy,1.91,10.51,.08,.12,IRON)
        m.box(-2.5,y+dy,2.19,10.51,.08,.083,METAL)
        if m.far: continue
        m.rod((-7.66,y+dy*.62,2.56),(.09,y+dy*.62,2.56),.035,LIGHT)
        for k in range(6):
            x=-7.54+k*1.44
            beam(m,(x,y+dy,2.17),(x,y+dy*.62,2.57),.042,DEEP)
            if k<5: beam(m,(x,y+dy,1.92),(x+1.44,y+dy,.65),.046,IRON)
    if not m.far:
        for j in range(38):
            if heavy and j in (3,7,8,19,22,24,25): continue
            x=-7.61+j*.27
            m.rod((x,y-.69,2.26),(x,y+.69,2.26),.105,METAL if j%7 else RUST)
    # Torn return chain left hanging from the damaged run.
    if heavy and not m.far:
        for k in range(20):
            x=-6.64+.29*k
            m.box(x,y-.52,1.78-1.23*sin(k/19*3.14),.31,.18,.11,IRON)
    for a,b,r,c in [(2.28,2.54,1.24,IRON),(2.54,2.65,1.18,LIGHT),(2.65,4.18,.29,METAL),
                    (4.16,4.51,1.13,TEAL),(4.48,4.58,1.16,LIGHT),(4.58,4.79,.7,DEEP)]:
        m.post((1,y,a),(1,y,b),r,c,sides=24 if m.near else 12)
    for j in range(12):
        u,v=1+.95*cos(j*tau/12),y+.95*sin(j*tau/12)
        m.rod((u,v,3.48),(u,v,4.25),.066,LIGHT)
        if m.near:
            m.post((u,v,3.31),(u,v,3.62),.071,DEEP,tip=.143)
            m.post((u,v,3.61),(u,v,3.72),.15,METAL)
            m.post((u,v,2.65),(u,v,2.71),.18,BLACK)
    if m.near:
        tubing(m,[(1,y,4.78),(1,y,5.09),(1,y+1.89,5.09),(1,y+1.89,3.41)],.12)
        for x in [-7.51,-4.05,-.54]:
            m.box(x,y-.67,1.12,.78,.45,.59,TEAL,.06)
            m.box(x,y-.9,1.19,.65,.041,.44,DEEP)
            for i in range(5):
                m.box(x,y-.94,1.24+.075*i,.53,.057,.027,METAL)


def bottles(m,j):
    for i in range(j,21,3):
        if i in (3,11,12,17): continue
        x,y=-7.42+i*.31,-10.47+.038*sin(i*4)
        c=('63988C','467868','8FCFC3','85AC93')[i%4]
        if m.far:
            m.box(x,y,2.36,.19,.19,.52,c)
            continue
        m.rod((x,y,2.36),(x,y,2.79),.12,c)
        if m.near:
            m.post((x,y,2.79),(x,y,2.88),.12,c,tip=.052)
            m.rod((x,y,2.87),(x,y,3.01),.052,c)
            m.rod((x,y,2.98),(x,y,3.03),.067,'8FCFC3')
        else:
            m.rod((x,y,2.79),(x,y,3.03),.057,c)


def windows(m,x,y,z,w,h,side=False):
    """Surviving glazing, with irregular shards held in the steel frames."""
    start=len(m.vertices)
    rng=Random(153+round(y*10))
    n=int(w/.74)
    for dz in [0,.64*h,h]:
        m.box(x,y,z+dz-.046,w+.13,.19,.092,IRON)
    for i in range(n+1):
        if m.far and i%3 and i!=n: continue
        m.box(x-w*.5+i*w/n,y,z,.068,.12,h,IRON)
    if not m.far:
        for i in range(n):
            a=x-w*.5+i*w/n
            b=a+w/n
            for low,high in [(z,z+1.09),(z+1.09,z+.64*h),(z+.64*h,z+h)]:
                p=rng.random()
                if p<.28: continue
                points=[(a,y,low),(b,y,low)]
                if p<.61 and m.near:
                    for f in (1,.72,.41,.15,0):
                        points.append((a+(b-a)*f,y,low+(high-low)*rng.uniform(.06,.91)))
                elif p>.52:
                    points.extend([(b,y,high),(a,y,high)])
                else: continue
                m.poly(points,rng.choice(['78817A','8B9389','467868']))
    if side: turn(m,start,x,y,tau/4)


def services(m,heavy):
    """Back wall pipe chases, vents and door onto the stair landing."""
    h=5.84 if heavy else 10.94
    for x in [-9.68,-3.3,3.24,9.61]:
        m.box(x,11.8,F,.48,.29,h-.24,STONE)
    m.box(0,11.78,1.33,19.97,.076,.62,BLUE)
    m.box(0,11.78,5.43,19.97,.27,.32,STONE)
    if not heavy: m.box(0,11.55,h,20.1,.71,.17,STONE)
    for i,x in enumerate([-7.6,-4.86,-.06,5.22]):
        z=3.97 if heavy or i==2 else 8.31
        m.box(x,11.81,z,1.84,.19,1.12,IRON)
        if not m.far:
            for j in range(6):
                m.box(x,11.91,z+.1+.17*j,1.71,.12,.061,TEAL)
    if not heavy:
        m.box(10.09,-1.16,5.89,.15,1.66,2.51,IRON)
        m.box(10.18,-1.16,5.89,.073,1.45,2.39,TEAL)
        m.box(10.22,-1.16,7.09,.055,1.02,.94,BLACK)
        m.box(10.26,-1.16,7.18,.055,.92,.76,'78817A')
        m.box(10.32,-1.64,6.79,.15,.28,.076,LIGHT)
        m.box(10.31,-1.16,8.38,.73,2.05,.14,DEEP)
    # Light steel rack over the bare service deck.
    if not heavy:
        for x in (-8.63,-2.11):
            m.box(x,.32,5.89,.14,.18,1.08,IRON)
            m.box(x,.32,6.96,.18,1.24,.13,RUST)
        for j in range(3):
            y=-.12+.42*j
            p=[(-9.09,y,5.89),(-9.09,y,7.22),(-.91,y,7.22),(-.91,y,5.81)]
            tubing(m,p,.128)
            if m.near:
                for x in [-8.63,-5.29,-2.11]:
                    m.post((x,y,7.22),(x+.087,y,7.22),.17,RUST)
    else:
        for i in range(2):
            tubing(m,[(8.76-i*.57,9.92,5.78),(8.76-i*.57,9.92,6.84),
                      (5.36,8.37-i*.57,6.31),(4.48,6.59-i*.57,6.11)],.154)
