"""Permanent breakage and detail for chemical sites, plus individual cargo meshes."""
from math import sin,cos,tau,pi
from random import Random
from ruined_warehouses import F,IRON,RUST,STONE,PLANK,beam,turn
from chemical_ruins import TEAL,GOLD,BLACK,STEEL,ZINC,RED,CREAM


def bag(m,x,y,z,k,side):
    c=('D7BE94','C5B491','E5D2A8')[(k+side)%3]
    if not m.near:
        m.box(x,y,z,.64,1.11,.29,c)
        return
    n=12
    def ring(r,h):
        def point(t):
            def flat(v): return (1 if v>0 else -1)*abs(v)**.53
            return (x+.328*r*flat(cos(t)),y+.57*r*flat(sin(t)),z+h+.013*sin(t*4+k+side))
        return [point(i*tau/n) for i in range(n)]
    rows=[ring(.68,.012),ring(1,.12),ring(.93,.216),ring(.61,.293)]
    for a,b in zip(rows,rows[1:]):
        for i in range(n): m.poly([a[i-1],a[i],b[i],b[i-1]],c)
    m.poly(rows[-1],c)
    m.box(x,y-.568,z+.127,.461,.046,.039,'cloth_B3976D')
    m.box(x,y-.581,z+.168,.203,.026,.048,'cloth_8A6444')


def footings(m,key,site):
    # Mortar lines and broken fixings survive after all portable goods are gone.
    rng=Random(902)
    for a,b,h,mound in site['walls']:
        x,y=a
        u,v=b
        length=abs(u-x)+abs(v-y)
        m.box((x+u)/2,(y+v)/2,F,abs(x-u) or .62,abs(y-v) or .62,.148,STONE)
        if m.far: continue
        for i in range(round(length*.86)):
            t=(i+.4)/(length*.86)
            if t>1: continue
            p=x+(u-x)*t
            q=y+(v-y)*t
            beam(m,(p,q,.331),(p+.093,q+.114,rng.uniform(.53,1.17)),.029,RUST)
    if m.far: return
    for x,y,r,style in site['scars']:
        for i in range(27 if m.near else 6):
            a=rng.random()*tau
            reach=r*(.76+.17*rng.random())
            p=x+reach*cos(a)
            q=y+.68*reach*sin(a)
            start=len(m.vertices)
            m.box(p,q,F,.134,.093+rng.random()*.152,.042+rng.random()*.103,
                  rng.choice([STONE,'7B7061','8B4A37','A6957F']))
            turn(m,start,p,q,a)
    if key=='chemical_store':
        for x in [-1.96,1.82]:
            for y in [-3.53,-1.82]:
                m.box(x,y,F,.37,.37,.082,IRON)
                beam(m,(x,y,.312),(x+.14,y+.048,.67),.076,RUST)
        beam(m,(-6.88,4.73,.45),(-3.12,3.48,.263),.112,PLANK)


def store_trim(m,heavy):
    rng=Random(310)
    for x in [-7.32,-2.73]+([] if heavy else [4.56,7.29]):
        m.box(x,-4.709,F,.36,.186,.457,STONE)
    if m.far: return
    for x in [-7.56,7.58] if not heavy else [-7.56]:
        m.rod((x,-4.78,F),(x,-4.78,5.73),.086,IRON)
        for z in [.84,3.07,5.29]:
            m.box(x,-4.751,z,.213,.233,.063,RUST)
    beam(m,(-7.76,-4.876,5.68),(-4.79 if heavy else 2.61,-4.876,5.68),.101,IRON)
    for x in [-3.5]+([] if heavy else [5.64]):
        lean=.19 if heavy else 0
        for side in [-1,1]:
            u=x+side*1.34
            beam(m,(u,-5.117,.28),(u+lean*4.47,-5.117,4.71),.056,RUST)
            u+=lean*4.47-side*.25
            m.box(u,-5.01,4.53,.121,.139,.511,IRON)
            m.post((u,-4.84,4.973),(u,-5.134,4.973),.137,RUST)
            m.post((u,-5.134,4.973),(u,-5.156,4.973),.054,IRON)
        u=x+(1.067 if x<0 else -1.067)
        beam(m,(u+lean*1.23,-5.164,1.23),(u+lean*1.76,-5.164,1.76),.048,IRON)
    for x in [-1.96,1.82]:
        for z in [.45,2.17]:
            beam(m,(x,-3.49,z),(x,-1.86,z+1.69),.046,RUST)
        m.box(x,-3.53,F,.24,.26,.097,IRON)
    if heavy:
        beam(m,(2.54,-4.79,4.97),(5.74,-4.82,3.31),.106,RUST)
        for i in range(9):
            x=4.19+i*.27
            beam(m,(x,-4.85,.57),(x,-1.92,2.88),.049,TEAL)
        for x in [3.9,4.94,6.02]:
            beam(m,(x,4.72,5.69),(x-.36,.76,.48),.102,PLANK)
    else:
        for y in [-1.75,2.84]:
            m.box(7.584,y,1.79,.337,4.03,.16,STONE)
            m.box(7.583,y,4.951,.163,4.12,.212,'wall_BF694C')
            for z in [2.79,3.86]:
                m.box(7.511,y,z,.12,3.81,.07,IRON)
        for j in range(7):
            x=2.72+j*.69
            m.box(x,-4.51,5.735,.641,.367,rng.uniform(.096,.292),'brick_A45338')
    if not m.near: return
    for z in [.43,2.13,3.98]:
        m.box(-.07,-3.613,z,3.97,.071,.099,RUST)
    for j in range(27 if heavy else 15):
        x=rng.uniform(4.15,6.87)
        y=rng.uniform(-4.01,4.43)
        a=len(m.vertices)
        m.box(x,y,F,.143,rng.uniform(.21,.49),rng.uniform(.064,.207),'brick_985236')
        turn(m,a,x,y,j*1.91)
    if heavy:
        for j in range(11):
            x=3.91+j*.22
            beam(m,(x,1.14,.38),(x+.37,3.52,.69+.19*sin(j)),.047,RUST)
    else:
        for i in range(4):
            for y in [-1.75,2.84]:
                a=y-1.78+i*.89
                m.poly([(7.493,a,4.91),(7.493,a+.04,4.22),(7.493,a+.354,4.66),
                        (7.493,a+.554,4.45),(7.493,a+.86,4.91)],'78817A')


def handwheel(m,x,y,z,r):
    m.rod((x,y+.27,z),(x,y-.044,z),r*.19,IRON)
    if m.far: return
    def p(t): return (x+r*cos(t),y,z+r*sin(t))
    for j in range(12):
        beam(m,p(j*tau/12),p((j+1)*tau/12),r*.119,RED)
        if j%3==0: beam(m,(x,y,z),p(j*tau/12),r*.084,IRON)


def mixer_detail(m):
    # Local coordinates so that gauges, ribs, clamps and drives fall together.
    for a in [-2.17,-1.03]:
        x,y=1.84*cos(a),1.84*sin(a)
        m.rod((x,y,5.31),(x,y,6.43),.081,STEEL)
        m.post((x,y+.081,6.42),(x,y-.075,6.42),.219,IRON)
        m.post((x,y-.075,6.42),(x,y-.097,6.42),.166,CREAM)
        if m.near: beam(m,(x,y-.107,6.42),(x-.087,y-.107,6.51),.023,BLACK)
    if m.far: return
    for z in [1.25,3.71]:
        m.post((-2.38,0,z),(-2.38,0,z+.143),.247,IRON)
    handwheel(m,-2.38,-.31,1.41,.282)
    for j in range(6):
        a=j*tau/6
        x,y=1.925*cos(a),1.925*sin(a)
        beam(m,(x,y,2.13),(x,y,5.36),.038,STEEL)
        beam(m,(x,y,5.36),(x*.608,y*.608,5.971),.037,RUST)
    if not m.near: return
    for j in range(24):
        a=j*tau/24
        for z in [2.038,5.359]:
            x,y=1.98*cos(a),1.98*sin(a)
            m.post((x,y,z),(x*1.041,y*1.041,z),.051,RUST,sides=6)
    for j in range(6):
        m.box(.14,-.947,6.829+.054*j,.418,.084,.029,TEAL)
    m.rod((0,-1.746,5.12),(0,-2.023,5.12),.129,STEEL)
    m.rod((0,-2.023,5.12),(0,-2.023,2.41),.041,IRON)
    for j in range(10):
        m.box(.11,-2.029,2.51+j*.28,.178 if j%3==0 else .095,.034,.027,GOLD)
    for s in [-1,1]:
        beam(m,(s*1.24,-1,.23),(s*1.24,1,1.93),.063,IRON)


def mixer_bases(m):
    from chemical_ruins import MIXERS
    for x,y,s in MIXERS:
        for a in [-1,1]:
            for b in [-1,1]:
                u,v=x+a*1.24*s,y+b*s
                m.box(u,v,F,.61,.61,.159,STONE,.077)
                m.box(u,v,F+.16,.39,.38,.039,IRON)
                if m.far: continue
                beam(m,(u,v,F+.19),(u-.14*a,v+.12,F+.51+.16*b),.091,RUST)
                for k in [-1,1]:
                    m.rod((u+k*.134,v,F+.18),(u+k*.134,v,F+.28),.028,STEEL)
    beam(m,(-11.34,-6.74,.34),(-6.46,3.65,.72),.144,RUST)
    beam(m,(-9.29,-3.41,.31),(-3.78,4.31,.44),.132,IRON)


def plant_detail(m,heavy):
    from refinery_detail import tubing
    rng=Random(481)
    # Dark returns and broken wall tiles on the lips of the breach.
    if not heavy:
        for side,x in [(-1,-9.48),(1,7.43)]:
            for i in range(4):
                u=x-side*(i+.51)*.46
                z=F+max(.12,4.95-i*.61+.43*cos(i*4.14))
                m.box(u,-8.938,z-.059,.46,.119,.201,'brick_B04734')
                if not m.far:
                    for j in range(4):
                        m.box(u+rng.uniform(-.17,.17),-8.95,z-.27-j*.144,.215,.082,.137,
                              'brick_AB6444' if j==0 or rng.random()<.39 else 'tile_D3C5A7')
        for y in [-5.58,-.17,5.56]:
            m.box(9.84,y,5.882,.317,4.36,.129,STONE)
            m.box(9.699,y,7.14,.092,4.278,.092,IRON)
        # The process balcony now has its own door and an outside service stair.
        m.box(9.851,.72,4.72,.102,1.68,2.94,IRON)
        m.box(9.925,.72,4.731,.067,1.487,2.764,TEAL)
        m.box(9.981,.72,6.08,.07,1.235,.968,'78817A')
        for x in [-6.54,-.58]:
            tubing(m,[(x,-1.73,6.06),(x,-1.73,9.16),(x,-1.33,9.47),
                      (x+1.83,-1.33,9.47),(x+1.83,1.36 if x<-2 else 2.5,9.47),(x+1.83,1.36 if x<-2 else 2.5,10.14 if x<-2 else 10.55)],.121)
    else:
        for x,y in [(-7.65,1.58),(-5.9,1.39),(1.84,4.16),(8.64,2.69)]:
            beam(m,(x,y,.31),(x+1.53,y+3.47,1.99),.117,IRON)
            beam(m,(x+.35,y,.41),(x-.82,y+3.88,1.11),.092,RUST)
        beam(m,(10.91,-3.64,1.93),(10.96,-5.67,.31),.164,IRON)
    if m.far: return
    for j in range(3):
        x=10.11+j*.32
        y=1.36+j*1.14
        for z in [1.12,3.22]:
            m.rod((x,y,z),(x,y,z+.172),.28,RUST)
        handwheel(m,x,y-.39,1.63,.286)
    for i in range(4):
        z=1.06+i*.471
        beam(m,(-11.4,-6.57,z),(-11.4,6.94,z),.098,RUST)
    if not m.near: return
    for side in [-1,1]:
        for i in range(32):
            x=(-10.48 if side<0 else 8.32)+rng.uniform(-1.36,1.17)
            y=rng.uniform(-9.42,-7.19)
            start=len(m.vertices)
            m.box(x,y,F,.25,.304,rng.uniform(.03,.148),rng.choice(['tile_D3C5A7','brick_9F5537',STONE]))
            turn(m,start,x,y,rng.uniform(0,pi))
    if not heavy:
        for j in range(34):
            m.box(10.89,-3.52+.224*j,4.729,2.129,.069,.023,STEEL)
        for i in range(14):
            if i in (3,9,12): continue
            x=-12.11+i*.91
            y=-5.81+sin(i*2.22)*1.72 if i<3 else 4.32+1.89*sin(4.34*i)
            for j in range(6):
                u=x+j*.148
                z=12.39-abs(u+1.16)*.262
                v=y-rng.uniform(.133,.59)
                m.poly([(u,v,z-.45),(u+.148,v+.094,z-.37),(u+.148,y+.026,z),(u,y+.026,z)],
                       RUST if j%4==0 else 'sheet_A3948A')
        for y in [-8.32,-3.06,2.87,8.49]:
            m.rod((9.854,y,F),(9.854,y,9.28),.086,RUST)
        for j in range(16):
            y=-8.33+j*.96
            m.box(9.856,y,4.681,.053,.892,.058,STONE)


def fallen_beds(m):
    # Twisted pipe rack and ragged concrete beds below the tilted mixers.
    for x,y,z in [(-6.53,1.39,4.87),(-.75,2.53,5.47),(5.03,3.64,6.02)]:
        m.box(x,y+.14,F,.149,.16,z-F,IRON)
        beam(m,(x,y+.14,z-1.21),(x+.91,y,z-.22),.093,RUST)
        m.box(x,y,.25,.63,.57,.21,STONE)
    rng=Random(176)
    for x,y,r,h in [(-8.11,-1.76,1.33,1.39),(1.43,-1.39,1.28,1.24),(5.76,-3.94,1.14,.81)]:
        m.box(x,y,F,1.59*r,1.74*r,h*.44,STONE,.16)
        beam(m,(x-r,y-.74,.39),(x+r,y-.83,h+.21),.134,IRON)
        for j in range(34 if m.near else 11 if not m.far else 2):
            a,d=tau*rng.random(),rng.random()
            u,v=x+1.24*r*d*cos(a),y+r*d*sin(a)
            start=len(m.vertices)
            m.box(u,v,F,.34+rng.random()*.38,.351,.15+h*(1-d)*.89,
                  rng.choice([STONE,'A6957F','7B7061','brick_9E6146']),.069)
            turn(m,start,u,v,a)


def reservoir_trim(m,x,h,breach,heavy):
    from refinery_detail import rim
    y=6.24
    axis=-1.5 if x<-8 else -.62
    width=1.27 if heavy else .78
    def p(t,r,z): return (x+r*cos(t),y+r*sin(t),z)
    # Anchor bolts, horizontal plate laps and the roof inspection hatch.
    n=48 if m.near else 24
    rim(m,x,y,.735,5.21,.25,RUST,n)
    rim(m,x,y,h+.563,1.21,.267,IRON,n)
    for j in range(n):
        a,b=j*tau/n,(j+1)*tau/n
        torn=breach and cos(a-axis)>cos(width+.139)
        if not m.far:
            for z in [.89,h*.42,h*.42+.97,h*.79]:
                if torn and z>h*.4: continue
                m.poly([p(a,5.138,z),p(b,5.138,z),p(b,5.138,z+.043),p(a,5.138,z+.043)],RUST)
            if j%2==0:
                u,v,_=p(a,5.269,.72)
                m.box(u,v,.711,.134,.147,.157,IRON)
        if not m.near or torn: continue
        for r in [2.29,3.83,4.96]:
            z=h+.54*(1-r/5.12)+.053
            m.poly([p(a,r,z),p(a,r+.052,z),p(b,r+.052,z),p(b,r,z)],IRON)
        if j%4==0:
            beam(m,p(a,5.11,h+.07),p(a,4.66,h+.27),.057,RUST)
            beam(m,p(a,4.66,h+.27),p(a,4.46,h+.34),.056,IRON)
    if m.far: return
    if breach:
        # Sections of handrail fold in towards the peeled roof.
        for sign in [-1,1]:
            a=axis+sign*width
            beam(m,p(a,5.12,h+.97),p(a-.24*sign,4.95,h-.35),.063,RUST)
            beam(m,p(a-.24*sign,4.95,h-.35),p(a-.38*sign,4.45,h-.61),.057,IRON)
    if m.near:
        for j in range(11):
            a=j*tau/11
            m.rod(p(a,.61,h+.79),p(a,.61,h+.917),.062,RUST)
        for z in [1.32,1.62]:
            m.post((x,y,h+z-.076),(x,y,h+z),.388,STEEL)
        if x<-8:
            for j in range(2):
                u=x+(-.36 if not j else .36)
                m.rod((u,y+5.201,.81),(u,y+5.201,h+1.09),.062,IRON)
            for i in range(int((h-.13)/.35)):
                m.rod((x-.36,y+5.201,.91+i*.35),(x+.36,y+5.201,.91+i*.35),.044,RUST)


def forecourt(m,heavy):
    from refinery_detail import tubing
    rng=Random(448)
    # Pump islands and stained concrete around the filling station.
    for x in [8.13,12.84]:
        m.box(x,-8.86,F,1.69,1.48,.135,STONE,.141)
        m.box(x,-9.366,1.91,1.31,.083,.086,IRON)
        m.box(x,-8.81,1.117,1.136,.86,.131,RUST)
    for x in [-16.1,-10.6]:
        m.box(x,-5.48,F,1.071,4.41,.239,STONE)
    if m.far: return
    for x in [-15.62,-12.42,-8.39]:
        m.box(x,-1.11,F,.331,.329,1.71,IRON)
        for z in [1.32,2.01]:
            m.post((x-.168,-1.053,z),(x+.173,-1.053,z),.289,RUST)
        handwheel(m,x,-1.349,2.06,.327)
    tubing(m,[(-6.09,1.38,.55),(-6.09,-3.53,.55),(-8.37,-3.53,.55)],.131)
    for x in [-18.83,-15.52,-12.48,-9.38]:
        for j in range(5):
            u=x+.31*j
            m.box(u,-12.096,.42,.28,.081,.143,'brick_AF5F41')
    # Broken back wall and the rolled canopy edges.
    if not heavy:
        m.rod((19.38,-3.93,F),(19.38,-3.93,4.98),.081,IRON)
        m.rod((11.59,-3.93,4.71),(19.48,-3.93,4.71),.088,RUST)
        for x in [11.69,19.43]: m.box(x,1.05,5.031,.139,9.87,.19,STONE)
        for y in [-3.81,5.91]: m.box(15.56,y,5.031,7.82,.136,.19,STONE)
        m.box(16.96,-4.38,F,1.93,1.32,.121,STONE)
        for x in [13.19,13.81]:
            m.box(x,-4.059,1.68,.063,.082,1.92,RUST)
    else:
        for u in [14.11,15.07,16.24,17.43]:
            beam(m,(u,-3.32,.48),(u-.65,5.27,3.34),.106,IRON)
        for y in [-10.61,-8.53]:
            beam(m,(14.13,y,3.46),(15.19,y-.53,.41),.129,RUST)
    if not m.near: return
    for x in [8.13,12.84]:
        for j in range(8):
            m.box(x-.397+j*.112,-9.365,.54,.053,.09,.354,IRON)
        for j in [-1,0,1]:
            m.box(x+.192*j,-9.349,2.235,.116,.027,.106,'paint_EBD9BE')
        for j in range(11):
            a=j*.28
            beam(m,(x-.54-.521*sin(a),-9.16,.43+1.77*(1+cos(a))*.5),
                 (x-.54-.521*sin(a+.28),-9.16,.43+1.77*(1+cos(a+.28))*.5),.064,BLACK)
    for j in range(14):
        if j in [2,3,9] or (heavy and j in [4,6,7,8,10,11]):
            x=6.28+j*.67
            y=-5.83+.82*cos(j)
            z=6.14 if not heavy else 6.12-.32*(x-6.55)
            for k in range(5):
                a=x+.132*k
                m.poly([(a,y-.65,z-rng.uniform(.36,.84)),(a+.137,y-.43,z-.26),
                        (a+.137,y+.025,z),(a,y+.025,z)],RUST if k==0 else 'sheet_837871')
    for x in [6.9,14.13]:
        for y in [-10.41,-4.55]:
            m.box(x,y,.94,.587,.634,.083,IRON)
            for s in [-1,1]: m.rod((x+s*.23,y,.97),(x+s*.23,y,1.15),.058,STEEL)
    for x,y in [(-17.73,-10.17),(-17.71,-4.34),(-6.12,-7.96),(18.95,-3.71),(14.47,-10.95)]:
        for j in range(24):
            u=x+rng.uniform(-.637,.609)
            v=y+rng.uniform(-.736,.71)
            start=len(m.vertices)
            m.box(u,v,F,.291,.151,rng.uniform(.041,.245),rng.choice(['brick_A85940',STONE,'7B7061']))
            turn(m,start,u,v,j*1.94)


def skirts(m):
    from refinery_detail import rim
    for x in [-13.45,-1.7]:
        rim(m,x,6.24,.742,5.298,.306,RUST,40)
        for j in range(18):
            a=tau*j/18
            u=x+5.207*cos(a)
            v=6.24+5.207*sin(a)
            m.box(u,v,.725,.163,.17,.158,IRON)
            if not m.far and j%4==0:
                beam(m,(u,v,.79),(u-.53*cos(a),v-.53*sin(a),1.48),.092,RUST)
    if m.far: return
    for x in [8.13,12.84]:
        m.box(x,-8.86,F,1.69,1.48,.135,STONE,.141)
        for s in [-1,1]:
            m.rod((x+s*.456,-8.81,.33),(x+s*.456,-8.81,.72),.062,IRON)
    for j in range(6):
        x=-14.8+j*1.35
        beam(m,(x,-4.35,.49),(x+.48,-5.87,.31),.071,RUST)
