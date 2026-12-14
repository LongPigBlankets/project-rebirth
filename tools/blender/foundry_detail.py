"""The chimney, melting floor and steelwork of the L-shaped foundry."""
from math import sin, cos, pi, tau
from random import Random
from ruined_warehouses import F, BRICK, IRON, BLACK, RUST, STONE, PLANK, beam, turn
from foundry_finish import weather_foundry, FoundryFinish

SOOT='wall_593F35'
RIM='scale_E8E0D8'
BOLT='metal_A49C8A'
BRICKS=('brick_B07150','brick_A56242','brick_884C32','brick_BD805B','brick_7F503B')


def shell(m,x,y,profile,n):
    """Open revolved sections. Traverse the exterior upwards, the bore downwards."""
    def ring(r,z): return [(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)]
    prev=None
    for r,z,c in profile:
        nxt=ring(r,z)
        if prev:
            for i in range(n):
                m.poly([prev[i-1],prev[i],nxt[i],nxt[i-1]],c)
        prev=nxt


def chimney(m,h):
    x,y=-18.46,11.51
    r=1.37 if h>10 else 2.22
    n=32 if m.near else 16 if not m.far else 12
    def radius(z): return 2.64+(r-2.64)*(z-F)/(h-F)
    shell(m,x,y,[(2.64,F,None)]+[(radius(z),z,BRICK) for z in range(2,int(h),3)]
          +[(r,h,BRICK),(r-.46,h,SOOT),(r-.56,F,BLACK)],n)
    m.post((x,y,F),(x,y,F+.04),1.68,BLACK,sides=n)
    # Missing crown bricks expose the inner lining. The damaged stack has
    # a longer diagonal break than the original or the chimney footing.
    count=round(tau*r/(.32 if m.near else .62 if not m.far else .84))
    for i in range(count):
        a=tau*i/count
        lift=.31+.21*sin(3*a)+.13*cos(7*a)+.13*sin(11*a)
        if 2<h<10: lift+=.48+.45*cos(a)
        for j in range(max(0,round(lift/.17)) if m.near else int(lift>.12)):
            b=a+(.5 if j%2 else 0)*tau/count
            u,v=x+(r-.215)*cos(b),y+(r-.215)*sin(b)
            start=len(m.vertices)
            m.box(u,v,h+j*.17,.43,tau*(r-.21)/count*.98,.164 if m.near else lift,
                  BRICKS[(i*3+j)%5])
            turn(m,start,u,v,b)
    if h<2: return
    for z in range(2,int(h),3):
        a=radius(z)
        shell(m,x,y,[(a,z,None),(a+.086,z,IRON),(a+.086,z+.18,RIM),(a-.03,z+.18,IRON)],n)
        if m.near:
            for i in range(6):
                t=tau*i/6
                u,v=x+(a+.084)*cos(t),y+(a+.084)*sin(t)
                start=len(m.vertices)
                m.box(u,v,z-.046,.1,.28,.27,RUST)
                turn(m,start,u,v,t)
    if h>10:
        for z in (21.23,23.56,24.22):
            a=radius(z)
            shell(m,x,y,[(a,z,None),(a+.131,z,SOOT),(a+.13,z+.16,BRICK),(a-.02,z+.16,SOOT)],n)


def arch(m,x,y,z,r):
    n=19 if m.near else 9
    for i in range(n):
        a,b=pi*i/n,pi*(i+1)/n
        def face(v):
            return [(x+t*cos(s),y+v,z+t*sin(s)) for t,s in
                    [(r,a),(r+.39,a),(r+.39,b),(r,b)]]
        m.solid([face(.42),face(-.42)],BRICKS[i%5])
        if i==n//2:
            m.box(x,y,z+r-.09,.41,.91,.56,'brick_C38B65',.037)


def furnace(m,heavy):
    """Recessed firebrick throat and ash shelf, turned into the yard in the original."""
    x=-16.24
    y=-3.19
    height=5.32 if heavy else 7.44
    m.box(x,.86,F,7.11,3.42,height-F,SOOT)
    m.box(x,-.9,.62,4.22,.12,3.81,BLACK)
    for sign in [-1,1]:
        u=x+sign*2.8
        m.box(u,-1.94,F,1.52,2.73,height-F,BRICK)
        m.box(x+sign*2.27,y,F,.58,.83,2.66,BRICK)
        m.box(x+sign*3.32,y,F,.16,.39,height,IRON)
        if not m.far:
            for z in (1.26,2.56,4.93):
                m.box(u,y-.23,z,1.63,.14,.154,IRON)
                m.box(u,y-.32,z-.03,.21,.12,.21,BOLT)
    # The arch has a curved soffit, with real depth through to the firebox.
    n=18 if m.near else 9
    for i in range(n):
        a,b=pi*i/n,pi*(i+1)/n
        def cross(v):
            p=x+2.04*cos(a)
            q=x+2.04*cos(b)
            return [(p,v,2.68+2.04*sin(a)),(p,v,height),(q,v,height),(q,v,2.68+2.04*sin(b))]
        m.solid([cross(-.75),cross(-3.31)],SOOT)
    arch(m,x,y,2.68,2.02)
    m.box(x,-2.32,F,4.15,3.05,.49,IRON)
    m.box(x,-3.87,.58,4.39,.42,.24,RIM)
    if not m.far:
        for i in range(11):
            m.box(x+(i-5)*.347,-2.37,.75,.23,2.72,.13,RUST if i%4==1 else IRON)
        rng=Random(57)
        for i in range(36):
            m.box(x+rng.uniform(-1.76,1.76),rng.uniform(-3.26,-1.42),.86,.24,.24,
                  rng.uniform(.13,.46),rng.choice((BLACK,IRON,'53493E')),.071)
    if heavy:
        # A ring of refractory brick and twisted iron where the hood broke off.
        shell(m,x,-.17,[(2.49,height,None),(2.47,height+.21,IRON),
                        (2.14,height+.21,RIM),(2.14,height,BLACK)],16)
        m.post((x,-.17,height),(x,-.17,height+.014),2.16,BLACK,sides=16)
        for i in range(15 if m.near else 7):
            a=i*.27+.33
            u,v=x+2.27*cos(a),-.17+2.27*sin(a)
            k=len(m.vertices)
            m.box(u,v,height+.21,.39,.59,.22+.38*(1+cos(5*a)),BRICKS[i%5])
            turn(m,k,u,v,a)
        for j in range(5):
            m.box(x-2.86+j*.71,-2.74,height,.68,.91,.43+.31*cos(j),SOOT)
        return
    m.post((x,-.23,height),(x,-.23,10.52),2.66,SOOT,tip=1.12,sides=14)
    m.box(x,-3.27,6.67,7.28,.38,.33,IRON)
    m.box(x,-.22,7.19,7.34,5.97,.22,IRON)
    for z in (7.77,8.98,10.04):
        r=2.66-(z-7.44)*.5
        m.post((x,-.23,z),(x,-.23,z+.14),r+.08,RUST,sides=14)
    turn(m,0,x,-.23,pi/2)
    m.vertices[:]=[(u+2.8,v-3.45,z) for u,v,z in m.vertices]
    # Scuffed sill, feed ledge and surviving skewbacks in front of the hearth.
    for y in (-5.73,-1.63):
        m.box(-9.82,y,F,.74,.53,.96,SOOT)
        m.box(-9.82,y,1.18,.84,.61,.16,RIM)
    m.box(-9.67,-3.68,1.17,.61,4.47,.17,RIM)
    # Seamed flue between the hood and the chimney.
    def p(t): return (-13.44-5.02*t,-3.68+15.19*t,10.52)
    m.post(p(0),p(1),.91,IRON,sides=16 if m.near else 8)
    for i in range(6):
        t=.05+i*.146
        m.post(p(t),p(t+.012),1.0,RUST,sides=14 if m.near else 7)


def ladle(m,heavy):
    x,y=(-.62,10.92) if heavy else (.69,6.62)
    n=28 if m.near else 16 if not m.far else 10
    # Cast bucket and pale refractory lining, with a dark, recessed bottom.
    shell(m,x,y,[(1.43,1.04,None),(2.02,3.81,'scale_D5A485'),(2.08,3.81,IRON),
                 (2.08,3.99,RIM),(1.77,3.99,'brick_C79D70'),(1.71,3.54,'brick_B28661'),
                 (1.24,1.37,SOOT)],n)
    m.post((x,y,1.05),(x,y,1.38),1.43,BLACK,tip=1.25,sides=n)
    m.box(x,y,.53,5.13,4.21,.42,IRON,.14)
    for s in (-1,1):
        u=x+s*2.27
        m.box(u,y,.94,.42,1.43,1.84,IRON)
        m.post((x+s*1.65,y,2.68),(x+s*2.69,y,2.68),.32,RIM)
        m.post((x+s*2.5,y,2.68),(x+s*2.76,y,2.68),.47,RUST,sides=12)
        m.box(x+s*1.83,y,F,.21,4.84,.17,IRON)
        for dy in (-1.44,1.44):
            m.post((u-.29,y+dy,.61),(u+.29,y+dy,.61),.37,RIM,sides=12)
            if not m.far: beam(m,(u,y+dy,.94),(u,y,2.49),.116,RUST)
    if m.far: return
    for z in (1.29,2.33,3.51):
        r=1.43+.214*(z-1.04)
        shell(m,x,y,[(r,z,None),(r+.08,z,IRON),(r+.11,z+.14,IRON),(r+.026,z+.14,RIM)],n)
        if m.near:
            for i in range(16):
                a=i*tau/16
                m.rod((x+r*cos(a),y+r*sin(a),z+.07),(x+(r+.14)*cos(a),y+(r+.14)*sin(a),z+.07),.049,BOLT)
    for i in range(10):
        a=i*tau/10
        m.rod((x+1.49*cos(a),y+1.49*sin(a),1.24),(x+2*cos(a),y+2*sin(a),3.83),.039,IRON)
    m.box(x,y-2.16,.95,.91,.4,.11,RUST)
    m.box(x,y-2.16,.49,.58,.47,.49,IRON)


def roofing(m,x,y,width,length,heavy,side):
    """Fractured longitudinal runs and folded, fluted sheets over the rafters."""
    def pt(s,d,v,lift=0):
        return (x+s*width*.5*(1-d),y-length*.5+length*v,9.25+2.97*d+lift)
    count=round(length/5.5)
    for s in [-1,1]:
        for i in range(count):
            if heavy and i%3!=1: continue
            a=i/count
            b=(i+1)/count
            for j in range(1,4):
                d=j*.25
                if heavy:
                    # Only a few snapped ends remain cantilevered from the truss.
                    beam(m,pt(s,d,a),pt(s,d,a+(.11+.45*abs(sin(j+i)))/count,-.16*j),.113,PLANK)
                elif (j+i*3+s)%7!=0:
                    beam(m,pt(s,d,a,.14),pt(s,d,b,.14),.11,PLANK if j%2 else RUST)
            if not m.far:
                beam(m,pt(s,.08,a,-.27),pt(s,.61,a,-1.81),.094,RUST)
                beam(m,pt(s,.49,a),pt(s,.49,a,-1.49),.089,IRON)
                if not heavy:
                    beam(m,pt(s,.04,a),pt(s,.64,b),.074,IRON)
            if m.near:
                for d in (.04,.5,.96):
                    u,v,z=pt(s,d,a)
                    m.box(u,v,z-.21,.43,.51,.43,IRON,.043)
                    for dv in (-.29,.29):
                        m.rod((u,v,z),(u,v+dv,z),.081,BOLT)
    if heavy: return
    # Cluster the remaining sheets. The torn edge varies across each flute,
    # leaving the bay over the firebox clear to see into from the yard.
    rng=Random(87+int(side))
    strips=round(length/1.15)
    for s in (-1,1):
        for i in range(strips):
            v=(i+.5)/strips
            if side and s==1 and .18<v<.8: continue
            if not side and s==1 and .3<v<.88: continue
            if sin(17*v+s*1.2)+rng.uniform(-.73,.71)<-.29: continue
            d0=.02 if i%5 else .53
            d1=min(1,d0+rng.uniform(.32,.99))
            n=12 if m.near else 4 if not m.far else 1
            prev=None
            for k in range(n+1):
                t=(i+k/n)/strips
                end=d1+.034*cos(27*t)+.025*sin(51*k)
                low=d0-.041-.033*sin(14*t+i)
                lift=.27+.068*(k%2)
                points=[pt(s,d,t,lift) for d in (low,end)]
                if prev:
                    face=[prev[0],points[0],points[1],prev[1]]
                    m.poly(face[::s],(RIM,IRON,RUST,RIM)[i%4])
                    m.poly(face[::-s],IRON)
                    if m.near:
                        m.poly([prev[0],points[0],pt(s,low,t,lift-.086),
                                (prev[0][0],prev[0][1],prev[0][2]-.086)],RUST)
                prev=points


def fallen(m,level):
    """Broken roof trusses, detached sheeting, and the ruined furnace footing."""
    if level==2:
        for s in (-1,1):
            m.box(-16+s*2.07,-1.73,F,.74,3.21,.83,SOOT)
            m.box(-16+s*2.07,-3.19,F,.81,.81,1.27,BRICK)
        m.box(-16,-.06,F,4.76,.63,1.41,SOOT)
        m.box(-16,-1.52,F,3.64,2.53,.22,BLACK)
        for i in range(7):
            m.box(-17.41+i*.48,-1.61,.46,.23,2.33,.11,IRON)
        m.box(.69,6.62,F,5.31,4.15,.17,STONE)
        for s in [-1,1]:
            m.box(.69+s*1.83,6.62,.41,.17,4.26,.13,RUST)
        for i in range(4):
            m.box(2.61+5.91*i,4.89,F,.91,.91,.69,BRICK)
    for x,y,rot,span in ([(11.1,6.22,.22,8.4)] if level==0 else
                         [(12.3,6.31,.28,9.76),(-10.11,-11.6,1.37,8.56),(-9.62,11.94,-.53,7.77)]):
        start=len(m.vertices)
        def p(i,high): return (x+span*(i/6-.5),y+.56*high,F+.17+.13*i+high*(.37+1.28*sin(i*pi/6)))
        for i in range(6):
            for h in (0,1):
                beam(m,p(i,h),p(i+1,h),.116 if h else .143,IRON if h else RUST)
            beam(m,p(i,i%2),p(i+1,1-i%2),.086,RUST)
            if not m.far:
                beam(m,p(i,0),p(i,1),.072,IRON)
                a,b,c=p(i,0)
                m.box(a,b,c-.18,.35,.29,.34,RIM)
        if level and not m.far:
            for j in range(3):
                a=x-2.5+j*1.03
                for k in range(6 if m.near else 1):
                    b=y+.24+k*(.41 if m.near else 0)
                    m.slab(a,a+.99,b,b+(.42 if m.near else 2.11),
                           lambda u,v:.53+.28*(u-x+2.5)+.13*(v-y)+.041*(k%2),.074,
                           (IRON,RUST,RIM)[j])
        turn(m,start,x,y,rot)


def gate(m):
    # Cap the piers and frame the entrance with worn voussoirs and hinge plates.
    for s in [-1,1]:
        x=-15+s*3.58
        m.box(x,-17.46,F,.58,.85,5.11,SOOT)
        m.box(x,-17.48,5.12,.79,.93,.29,'brick_B99772')
        m.box(x,-17.48,F,.84,.94,.56,STONE)
        if m.far: continue
        for z in (1.29,4.43):
            m.box(x,-17.86,z,.51,.15,.27,IRON)
            m.rod((x-s*.22,-17.88,z-.11),(x-s*.22,-17.88,z+.38),.087,RUST)
        for i in range(8):
            m.box(-15+s*5.22,-17.61,.82+i*.71,1.94,.15,.13,BRICK)
    m.box(-15,-17.29,9.23,13.6,.88,.22,STONE)
    for j in range(12):
        x=-21.18+1.1*j
        m.box(x,-17.63,8.88,.38,.39,.36,BRICK)
    if not m.far:
        for j in range(3):
            m.box(-15,-17.74,9.43+.21*j,5.39-.41*j,.15,.18,PLANK)
        for s in (-1,1):
            beam(m,(-15,-17.49,12.24),(-15+s*6.37,-17.49,9.37),.137,IRON)
            beam(m,(-15+s*3.07,-17.49,9.45),(-15,-17.49,12.14),.098,RUST)


def glazing(m,x,y,z,w,h,cols):
    """Broken factory lights. The corner panes retain more of their glass."""
    rng=Random(401+round(x*93))
    for dz in (0,h*.35,h*.64,h):
        m.box(x,y,z+dz-.04,w+.11,.16,.09,IRON)
    for i in range(cols+1):
        m.box(x-w/2+w*i/cols,y,z,.076,.14,h,IRON)
    for i in range(cols):
        a=x-w*.5+i*w/cols
        b=a+w/cols
        for lo,hi in ((0,.35),(.35,.64),(.64,1)):
            p=rng.random()
            if p<.33: continue
            points=[(a,y,z+h*lo),(b,y,z+h*lo)]
            if p<.76 and m.near:
                for t in (1,.7,.48,.24,0):
                    points.append((a+t*(b-a),y,z+h*(lo+(hi-lo)*rng.uniform(.09,.86))))
            elif p>.71:
                points.extend([(b,y,z+h*hi),(a,y,z+h*hi)])
            else: continue
            m.poly(points,rng.choice(('78817A','56605F','6D898B')))


def end_window(m):
    if not m.far:
        k=len(m.vertices)
        glazing(m,21.32,11.13,3.4,10.82,4.48,15)
        turn(m,k,21.32,11.13,pi/2)
    m.box(21.38,11.14,3.28,.87,11.03,.19,STONE)
    for y in (5.36,9.32,12.93,16.88):
        m.box(21.41,y,3.42,.83,.49,4.53,SOOT)
        m.box(21.41,y,7.66,.97,.66,.32,BRICK)
    for y in (7.34,11.12,14.91):
        k=len(m.vertices)
        arch(m,21.38,y,6.31,1.52)
        turn(m,k,21.38,y,pi/2)
