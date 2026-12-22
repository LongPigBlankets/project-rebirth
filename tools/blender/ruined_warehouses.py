"""Salvage landmarks. ./tools/asset-build ruined_warehouse_1 through _5.
Dimensions in metres. Front is -Y. Runtime axes are +X east and +Z south.
"""
from math import cos, sin, pi
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from ruined_houses import beam, ivy, rubble, turn, window

BRICK = 'wall_BF694C'
BUFF = 'wall_DDB778'
OAK, PINE, PLANK = 'wood_AC8052', 'wood_D2AC74', 'wood_886245'
IRON, BLACK, RUST = '4B4946','282A29','8F4D31'
STONE, EDGE, SLAB = '8A8071','B6AA95','968C7F'
BLUE, GREEN, GOLD = '436982','57765F','E3AC3C'
F = .24
BUILDERS = {}


def pad(m,x,y,w,d,h=F):
    m.box(x,y,0,w,d,h-.021,STONE)
    nx,ny=(round(w/2.4),round(d/2.4)) if m.near else (1,1)
    for i in range(nx):
        for j in range(ny):
            m.box(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),h-.022,
                  w/nx-.014,d/ny-.014,.022,m.rng.choice([SLAB,'928980','A29A8A','9A8D80']))


def pallet(m,x,y,z,w=1.44,d=1.18):
    if not m.near:
        m.box(x,y,z,w,d,.16,PLANK)
        return
    for s in [-1,0,1]:
        m.box(x+s*w*.42,y,z,.115,d,.116,PLANK)
    for i in range(6):
        m.box(x,y+d*((i+.5)/6-.5),z+.116,w,d*.138,.044,OAK)


def crate(m,x,y,z,w=1.28,d=1.05):
    m.box(x,y,z,w,d,.84,PLANK if m.near else OAK)
    if not m.near: return
    for j in range(4):
        c=[OAK,PINE,OAK,'wood_B28F61'][j]
        m.box(x,y,z+.04+j*.20,w+.022,d+.02,.145,c)
    for s in [-1,1]:
        for t in [-1,1]:
            m.box(x+s*(w/2-.05),y+t*d/2,z,.106,.096,.86,PLANK)
    m.box(x,y,z+.845,w+.08,d+.09,.055,OAK)


def depot(m):
    pad(m,0,0,11.54,11.52)
    m.box(0,5.56,F,11.39,.34,4.51,BRICK)
    m.box(-5.52,0,F,.32,10.86,4.51,BRICK)
    m.box(-4.02,-5.46,F,3.31,.32,4.51,BRICK)
    m.box(2.84,-5.46,F,1.01,.32,4.51,BRICK)
    m.box(0,-5.46,4.01,4.84,.33,.74,BRICK)
    m.box(0,-5.51,3.716,5.32,.46,.355,EDGE)
    for x in [-5.39,-2.55,2.57]:
        m.box(x,-5.48,F,.42,.54,3.54,BRICK)
        m.box(x,-5.49,.16,.49,.57,.38,STONE)
    # Facade gable and the broken return. The missing corner exposes the stores.
    for y,span in [(-5.46,3.35),(5.56,5.68)]:
        outline=[(-5.67,4.74),(span,4.74),(span,7.75-.528*span),(0,7.75)]
        for s in [-1,1]:
            m.poly([(x,y+.152*s,z) for x,z in (outline if s<0 else outline[::-1])],BRICK)
        beam(m,(0,y,7.68),(span,y,7.68-.528*span),.13,PLANK)
    m.box(5.52,3.66,F,.34,3.56,4.51,BRICK)
    for j,h in enumerate([.42,.59,.34,.57,1.13,1.41,1.22,2.36,2.91,3.72]):
        y=-5.12+j*.738
        m.box(5.52,y,F,.34,.741,h,BRICK)
        if m.near:
            for dy in [-.19,.19]:
                m.box(5.52,y+dy,F+h,.36,.354,m.rng.uniform(.085,.22),'9F563C')
    for j in range(5):
        m.box(3.55+j*.426,-5.46,F,.426,.34,[2.31,1.47,.96,.53,.28][j],BRICK)
    # Rusted sliding door with one roller off its rail.
    m.box(-.73,-5.758,3.722,6.36,.103,.115,IRON)
    i=len(m.vertices)
    m.box(-1.58,-5.797,.26,3.44,.10,3.32,GREEN)
    if not m.far:
        for j in range(13):
            m.box(-3.16+j*.263,-5.859,.3,.052,.056,3.21,'76917A')
        for z in [.35,3.36]:
            m.box(-1.58,-5.89,z,3.5,.064,.134,IRON)
        m.box(-.13,-5.929,1.56,.074,.064,.43,BLACK)
    for j in range(i,len(m.vertices)):
        x,y,z=m.vertices[j]
        m.vertices[j]=(x+(z-1.8)*.11,y,z+.067*(x+3.35))
    for r,c,y in [(.79,STONE,-5.63),(.67,BLACK,-5.69)]:
        m.post((0,-5.42,5.94),(0,y,5.94),r,c,sides=18 if m.near else 9)
    if not m.far:
        for j in range(-3,4):
            m.box(0,-5.707,5.92+j*.16,1.24-abs(j)*.12,.086,.066,'scale_B58A62')
    from warehouse_detail import tiled_roof
    def height(x,y): return 7.89-.53*abs(x)
    tiled_roof(m,height)
    for y in [-5.43,-3.78,-2.18,-.49,1.12,2.48,4.15,5.49]:
        end=5.64 if y>2 else 3.17 if y<-5 else m.rng.uniform(1.67,2.78)
        beam(m,(0,y,7.667),(end,y,height(end,y)-.22),.165,OAK)
        if not m.far:
            beam(m,(0,y,7.667),(-5.65,y,4.61),.16,PLANK)
    from warehouse_detail import depot_detail
    depot_detail(m)
    rubble(m,4.38,-4.16,1.06,1.07,n=48)
    rubble(m,4.98,.2,.31,1.62,n=21)
    # The shelf frames are part of the fixed shell.
    for x in [-4.9,-2.53,-.16,2.21,4.58]:
        for y in [3.44,5.12]:
            m.box(x,y,F,.13,.12,3.76,PLANK)
    for z in [.39,1.64,2.89]:
        m.box(-.16,4.28,z,9.68,1.83,.135,OAK)
    beam(m,(4.05,2.43,5.45),(3.65,-2.27,.35),.16,PLANK)


def produce(m):
    for j in range(3):
        for i in range(4):
            if (i,j) in [(1,0),(3,2)]: continue
            crate(m,-3.7+2.36*i,4.21,.525+j*1.25,1.88,1.34)
    if m.near:
        for j in range(3):
            for i in range(4):
                if (i,j) in [(1,0),(3,2)]: continue
                x,z=-3.7+2.36*i,.525+j*1.25
                for q in range(4):
                    m.box(x,3.514,z+.14+q*.2,1.72,.026,.042,BLACK)
                for q in [-1,1]:
                    m.box(x+q*.76,3.491,z,.086,.056,.84,OAK)
    for x,y in [(1.12,-2.43),(2.13,.25),(-1.27,.31)]:
        pallet(m,x,y,F)
        crate(m,x,y,F+.16)
    crate(m,2.13,.25,F+1.06)
    if m.near:
        for j in range(3):
            for i in range(4):
                m.post((.71+i*.281,-2.75+j*.31,1.3),(.71+i*.281,-2.75+j*.31,1.54),
                       .117,['9A3932','C6913C','7C843D'][i%3],sides=8)
                a,b=.71+i*.281,-2.75+j*.31
                m.post((a,b,1.537),(a,b,1.56),.118,IRON)
        for x,z in [(-3.7,1.775),(1.02,.525),(3.38,1.775)]:
            m.box(x,3.506,z+.32,.38,.032,.23,'EBDCBC')
            beam(m,(x-.74,3.49,z+.08),(x+.74,3.49,z+.76),.054,PINE)


BUILDERS[1]=((6,6,8.1),depot,produce)


def hangar(m):
    pad(m,0,0,9.55,25.6)
    for x,y,d in [(-4.58,0,25.5),(4.58,-10.5,4.5),(4.58,10.04,5.4)]:
        m.box(x,y,F,.31,d,1.16,STONE)
        if not m.far: m.box(x,y,1.34,.37,d,.09,EDGE)
    # Each hoop remains whole where the zinc sheets have torn away.
    steps=18 if m.near else 12 if not m.far else 8
    def arc(t,y,r=4.68):
        return (r*cos(t*pi/steps),y,1.38+r*sin(t*pi/steps))
    for y in [-12.74,-8.24,-4.35,0,3.82,7.38,12.74]:
        if m.far and y not in (-12.74,0,12.74): continue
        r=4.76 if abs(y)>7 else 4.59
        for j in range(steps if abs(y)>7 or m.near else steps//2+2):
            beam(m,arc(j,y,r),arc(j+1,y,r),.106,RUST)
        for side in [-1,1]:
            m.box(side*r,y,F,.18,.19,1.21,RUST)
    from warehouse_detail import hangar_detail
    hangar_detail(m,arc,steps)
    zinc=['849097','899BA5','6B7B83','87959B','8F9997','838687']
    for j in range(steps):
        torn=j<steps*.48
        strip=[(-12.74,-8.05+(j%4)*.43),(7.33-(j%3)*.61,12.74)] if torn else [(-12.74,12.74)]
        for a,b in strip:
            m.poly([arc(j,a,4.63),arc(j+1,a,4.63),arc(j+1,b,4.63),arc(j,b,4.63)],'687074')
            count=round((b-a)*7) if m.near else 1
            for k in range(count):
                y=a+(b-a)*k/count
                end=a+(b-a)*(k+1)/count
                r0=4.68+.026*(k%2) if m.near else 4.68
                r1=4.68+.026*((k+1)%2) if m.near else 4.68
                c=zinc[(int((y+13)/2)+j//3)%6]
                if m.near and torn and ((k==0 and a>0) or (k==count-1 and b<0)): c=RUST
                m.poly([arc(j,y,r0),arc(j,end,r1),arc(j+1,end,r1),arc(j+1,y,r0)],c)
    for y in [-12.57,12.57]:
        n=32 if m.near else 8
        for i in range(n):
            x=9.2*((i+.5)/n-.5)
            z=4.06 if y<0 and abs(x)<2.3 else F
            m.box(x,y,z,9.21/n,.18,1.38+(4.62**2-x*x)**.5-z,zinc[i%5])
            if m.near: m.box(x,y-.096,z,.039,.054,1.38+(4.62**2-x*x)**.5-z,IRON)
    for x in [-1.33,1.34]:
        m.box(x,-12.77,F,2.38,.145,3.85,BLUE)
        if m.near:
            for j in range(12):
                m.box(x-1.1+j*.195,-12.85,F,.044,.06,3.84,RUST if j in (0,11) else '638498')
            m.box(x,-12.89,F,2.4,.05,.12,RUST)
    m.box(0,-12.84,4.08,6.8,.22,.14,RUST)
    if not m.far:
        rubble(m,3.92,-8,.64,.91,n=9,colours=(STONE,EDGE,RUST))


def lumber(m):
    for x,y,h in [(-2.89,-5,1.29),(-2.95,1.4,1.88),(-2.95,7.63,1.04),(2.7,3.47,.97),(1.42,-4,1.26)]:
        m.box(x,y,F,1.418,4.404,h,BLACK if m.near else PLANK)
        for i in range(10 if m.near else 1):
            count=10 if m.near else 1
            m.box(x,y,F+h*i/count,1.51,4.51+.026*(i%3),h*.859/count,PINE if i%2 else OAK)
        if not m.far:
            for off in (-1.54,1.54):
                m.box(x,y+off,F,1.55,.088,h+.026,BLACK)
        if m.near:
            for j in range(6):
                m.box(x-.621+j*.248,y,F+h,.23,4.46,.035,OAK if j%3 else PINE)
                for k in [-1,1]:
                    m.box(x-.621+j*.248,y+k*2.26,F,.016,.046,h,BLACK)
            for off in [-1.54,1.54]:
                m.box(x,y+off,F+h+.029,1.55,.093,.029,IRON)
    for x,y,r in [(3.58,-.57,.79),(2.54,.61,.54)]:
        sides=20 if m.near else 8
        for off in [-.54,.54]:
            m.post((x+off-.07,y,F+r),(x+off+.07,y,F+r),r,OAK,sides=sides)
            if m.near: m.post((x+off-.085,y,F+r),(x+off+.085,y,F+r),.16,IRON)
        m.post((x-.49,y,F+r),(x+.49,y,F+r),r*.77,BLACK,sides=sides)
        if m.near:
            for j in range(8):
                a=j*pi/4
                u,v=y+.71*r*cos(a),F+r+.71*r*sin(a)
                m.post((x+.604,u,v),(x+.641,u,v),.043,IRON,sides=6)
            m.post((x+.616,y,F+r),(x+.634,y,F+r),r*.38,IRON,sides=16)
            m.post((x+.631,y,F+r),(x+.645,y,F+r),r*.192,BLACK)
        if m.near:
            for j in range(11):
                t=x-.46+j*.085
                m.post((t,y,F+r),(t+.058,y,F+r),r*.78,'787470',sides=16)


BUILDERS[2]=((5,13,6.5),hangar,lumber)


def truss(m,x,y,w,eave,rise):
    top=(x,y,eave+rise)
    beam(m,(x-w,y,eave),(x+w,y,eave),.118,RUST)
    for s in (-1,1):
        beam(m,(x+s*w,y,eave),top,.145,RUST)
        if not m.far:
            a=(x+s*w*.5,y,eave+rise*.5)
            beam(m,a,(x,y,eave),.082,RUST)
            beam(m,a,(a[0],y,eave),.072,RUST)
    if not m.far: beam(m,top,(x,y,eave),.092,RUST)


def sheets(m,x,y0,y1,w,eave,rise,palette,damage=(),glass=False):
    """Pitched sheet metal. Damage is the lost length of each strip, west to east."""
    n=len(damage) if damage else 8
    def roof(u,v): return eave+rise*(1-abs(u-x)/w)
    for i in range(n):
        a=x-w+2*w*i/n
        b=a+2*w/n
        start=y0+(damage[i] if damage else 0)
        light=glass and i==n//2-1
        count=round((y1-start)/2.5) if m.near or (light and not m.far) else 1
        for k in range(max(1,count)):
            v=start+(y1-start)*k/max(count,1)
            end=start+(y1-start)*(k+1)/max(count,1)
            c=palette[(i*3+k)%len(palette)]
            if light:
                c=BLACK if k in (1,5) else '66808A'
                if m.near:
                    beam(m,(b,v,roof(b,v)+.028),(b,end,roof(b,end)+.028),.054,EDGE)
                    if k in (1,5):
                        # Missing glass exposes the interior under the frame.
                        m.poly([(a,v,roof(a,v)),(a+.34,v+.67,roof(a+.34,v)),
                                (a+.45,v+.33,roof(a+.45,v)),(b,v,roof(b,v))][::-1],'66808A')
                        beam(m,(a,v,roof(a,v)),(b,v,roof(b,v)),.043,IRON)
                        continue
            if not glass and m.near and ((damage and i==1 and k==2) or (not damage and i==2 and k==6)):
                # A missing section between two purlins, with one hanging tongue.
                beam(m,(a,v,roof(a,v)-.21),(a,end,roof(a,end)-.21),.084,IRON)
                m.poly([(a,v,roof(a,v)),(b,v,roof(b,v)),(b,v+.41,roof(b,v)-.16),
                        (a+.23,v+.91,roof(a+.23,v)-.53)],RUST)
                continue
            m.slab(a,b,v,end,roof,.114,c)
            if m.near:
                beam(m,(a,v,roof(a,v)),(b,v,roof(b,v)),.033,IRON if light else RUST if k%4==2 else palette[0])
                if light:
                    beam(m,(a,(v+end)/2,roof(a,v)),(b,(v+end)/2,roof(b,v)),.038,EDGE)
        if not m.far:
            h=roof(a,start)+.012
            beam(m,(a,start,h),(a,y1,h),.036,EDGE if light else RUST)
    start=y0+(damage[n//2] if damage else 0)
    m.box(x,(start+y1)/2,eave+rise,.276,y1-start,.104,palette[0])


def shutter(m,x,y,z,w,h,gap,trim):
    for s in [-1,1]:
        m.box(x+s*w/2,y,z,.162,.27,h,trim)
        if not m.far:
            m.box(x+s*(w/2+.21),y-.25,z,.18,.18,1.21,GOLD)
            m.box(x+s*(w/2+.21),y-.25,z+.85,.19,.19,.148,BLACK)
    m.box(x,y,z+h-.13,w+.29,.36,.31,trim)
    m.box(x,y,z+gap,w,.132,h-gap,'817B71')
    if m.near:
        for i in range(int((h-gap)/.16)):
            m.box(x,y-.095,z+h-.176-i*.16,w,.067,.036,'steel_797368')
    if gap and not m.far:
        # The lower shutter slats have buckled towards opposite jambs.
        heights=[.9,.86,.69,.78,.54,.23,.35,.14,.26,.48,.86,.81]
        if x>5: heights=heights[4:]+heights[:4]
        for j,t in enumerate(heights):
            a=x-w/2+j*w/12
            h=z+gap*(1-t)
            off=.062+.102*sin(j*2)
            m.poly([(a,y-off,h),(a+w/12,y-off-.049,h+.1*sin(j)),(a+w/12,y-.06,z+gap),(a,y-.06,z+gap)],'746C62')
            if m.near:
                beam(m,(a,y-off-.013,h),(a+w/12,y-off-.065,h+.1*sin(j)),.033,RUST)


def rack(m,x,y,z,w,d,levels):
    for sx in [-1,1]:
        for sy in [-1,1]:
            m.box(x+sx*w/2,y+sy*d/2,z,.144,.14,levels*1.86,IRON)
    for level in range(levels):
        t=z+level*1.86
        m.box(x,y,t,w,d,.15,'C17A30')
        if not m.far:
            beam(m,(x-w/2,y+d/2,t),(x+w/2,y+d/2,t+1.8),.061,IRON)


def freight(m):
    pad(m,0,7,25.64,7.82)
    pad(m,-9,-3.85,7.74,13.88)
    m.box(0,10.68,F,25.53,.32,5.04,BUFF)
    m.box(-12.67,0,F,.31,21.52,5.04,BUFF)
    m.box(12.63,7,F,.31,7.52,5.04,BUFF)
    for x,w in [(-2.85,4.64),(5.13,2.49),(11.82,1.69)]:
        m.box(x,3.58,F,w,.32,5.04,BUFF)
        m.box(x,3.55,F,w+.015,.38,.69,STONE)
    m.box(4.85,3.58,4.43,12.46,.33,.85,BUFF)
    for x,gap in [(1.69,1.46),(8.68,1.03)]:
        shutter(m,x,3.49,F,4.52,4.25,gap,IRON)
    m.box(-2.86,3.372,F,1.71,.19,2.92,'48625F')
    if not m.far:
        window(m,-2.86,3.237,1.79,1.19,.95,IRON,2)
        m.box(-2.28,3.19,1.41,.13,.15,.18,GOLD)
    for y in [-10.28,-6.7,-2.43,1.91,3.23]:
        m.box(-5.42,y,F,.55,.52,5.04,BUFF)
    m.box(-5.42,-3.43,F,.31,13.82,1.17,STONE)
    m.box(-5.42,-3.45,4.31,.31,13.71,.97,BUFF)
    if not m.far:
        for y in [-8.47,-4.57,-.26]:
            k=len(m.vertices)
            window(m,-5.41,y,1.45,3.32 if y<-7 else 3.87,2.81,IRON,5)
            turn(m,k,-5.41,y,pi/2)
    for y in [-10.44,-6.79,-2.45,2.94]:
        truss(m,-9,y,3.77,5.24,1.91)
    roof=['547587','44667B','496C7D','628090','516A78']
    sheets(m,-9,-10.73,3.27,3.92,5.41,1.93,roof,[0,1.2,4.4,5.5,4.92,3.6,1.81,.5])
    k=len(m.vertices)
    for y in [-12.64,12.64]: truss(m,0,y,3.72,5.24,1.91)
    sheets(m,0,-12.83,12.83,3.86,5.41,1.93,roof)
    turn(m,k,0,0,pi/2)
    for j in range(k,len(m.vertices)):
        x,y,z=m.vertices[j]
        m.vertices[j]=(x,y+7,z)
    from warehouse_detail import freight_detail
    freight_detail(m)
    rack(m,-11.22,-6.91,F,1.83,6.07,2)
    if not m.far:
        for x in [-12.39,-5.59]:
            rubble(m,x,-10.22,.24,.53,n=14,colours=(STONE,EDGE,'B57B44'))

        for x,y in [(-6.66,-8.94),(-6.37,.73),(-1.58,5.21)]:
            for k in range(3): pallet(m,x,y,F+k*.168)


def hardware(m):
    for y in [-8.9,-6.91,-4.92]:
        for z in [F+.15,F+2.01]:
            crate(m,-11.22,y,z,1.48,1.68)
    for x,y in [(-8,-8.82),(-8,-7.05),(2.04,4.77),(8.67,4.74)]:
        pallet(m,x,y,F)
        crate(m,x,y,F+.16)
    for i in range(3 if not m.far else 1):
        for j in range(4-i):
            x=-7.37+.39*j+.195*i
            z=F+.2+.344*i
            m.post((x,-6.04,z),(x,-1.01,z),.193,'808183')
            if m.near: m.post((x,-6.06,z),(x,-6.02,z),.14,BLACK)
    if m.near:
        for i in range(3):
            for j in range(4-i):
                x=-7.37+.39*j+.195*i
                z=F+.2+.344*i
                m.post((x,-6.083,z),(x,-6.061,z),.19,RUST)
                m.post((x,-6.089,z),(x,-6.083,z),.142,BLACK)
        for y in [-8.9,-6.91,-4.92]:
            for z in [F+.15,F+2.01]:
                for x in [-11.61,-10.83]:
                    m.box(x,y,z+.89,.057,1.78,.036,IRON)
                    m.box(x,y-.891,z,.057,.035,.91,IRON)
                m.box(-11.219,y-.907,z+.37,.44,.046,.23,EDGE)
    for y in [-9.12,-7.32]:
        for x in [-8.32,-7.81]:
            m.box(x,y,F+1.08,.41,.55,.31,IRON)


BUILDERS[3]=((13,11,7.8),freight,hardware)


def distribution(m):
    pale=['D4CBB8','BAB5A5','C8BEAD','CFC5AE','C1BAA9']
    pad(m,0,.12,31.57,21.26)
    # Concrete loading dock with three shuttered bays and a railed return ramp.
    pad(m,-7.88,-8.7,15.82,4.22,1.25)
    m.slab(.02,2.58,-10.83,-6.53,lambda x,y:F+(y+10.83)*.235,.19,EDGE)
    if not m.far:
        for x in [-15.67,2.49]:
            start=1.25 if x<0 else F
            for i in range(5):
                m.box(x,-10.77+i, start+(1.25-start)*i/4,.077,.077,1.08,GOLD)
            for h in [.49,1.05]:
                beam(m,(x,-10.77,start+h),(x,-6.77,1.25+h),.073,GOLD)
    for x,y,w,d in [(0,10.55,31.45,.34),(-15.59,1.96,.33,17.05),(-6.48,-6.43,18.39,.32),
                    (15.58,5.06,.32,11.26)]:
        m.box(x,y,F,w,d,7.28,pale[1])
        m.box(x,y,4.53,w+.073,d+.073,.87,'C38B38')
        m.box(x,y,F,w+.084,d+.084,.89,STONE)
        if m.near:
            count=round(max(w,d)/.275)
            for i in range(count):
                t=(i+.5)/count-.5
                u,v=(x+w*t,y) if w>d else (x,y+d*t)
                # Two folded faces per corrugation on the outer skin.
                def rib(shift,offset,z):
                    if w>d: return (u+shift,y+(.17+offset)*(1 if y>0 else -1),z)
                    return (x+(.17+offset)*(1 if x>0 else -1),v+shift,z)
                for a,b in [(-.037,0),(0,.037)]:
                    face=[rib(a,0 if a else .067,1.13),rib(b,0 if b else .067,1.13),
                          rib(b,0 if b else .067,7.52),rib(a,0 if a else .067,7.52)]
                    m.poly(face[::1 if (w>d and y<0 or w<=d and x>0) else -1],
                           '986E4E' if i%17==2 else pale[i%5])
    for x in [-11.82,-7.36,-2.93]:
        m.box(x,-6.736,1.25,3.95,.37,3.85,BLACK)
        shutter(m,x,-6.99,1.25,3.26,3.41,0,IRON)
        if not m.far:
            m.box(x,-7.083,4.73,3.95,.62,.32,IRON)
            for s in (-1,1):
                m.box(x+s*1.39,-10.84,.54,.61,.21,.51,BLACK)
    m.box(-14.79,-6.69,1.25,1.28,.12,2.63,BLUE)
    m.box(-14.79,-6.77,2.52,.94,.08,1.01,'82A1A2')
    # Rear walls swept up into the gables. Torn right corner exposes the pallet racks.
    for x,y in [(-7.84,-6.43),(-7.84,10.54),(7.84,10.54)]:
        for j in range(2 if m.far else 12):
            n=2 if m.far else 12
            dx=15.62*((j+.5)/n-.5)
            m.box(x+dx,y,7.5,15.63/n,.31,2.72*(1-abs(dx)/7.82),pale[j%5])
    for y in [-10.47,-5.05,.27,5.28,10.47]:
        if not m.far or y<0: truss(m,7.84,y,7.66,7.45,2.56)
        for x in [.19,15.49]:
            m.box(x,y,F,.26,.27,7.24,RUST)
            if not m.far:
                m.box(x,y,.18,.45,.46,.72,STONE)
                beam(m,(x,y,5.61),(x+(1.8 if x<1 else -1.8),y,8.03),.124,RUST)
    for x in [.19,15.49]:
        m.box(x,.03,7.28,.24,21.23,.24,RUST)
    sheets(m,-7.84,-6.86,10.86,7.94,7.62,2.73,pale,glass=True)
    damage=[0,1.52,3.46,6.51,9.32,12.16,12.82,14.12,11.88,9.41,7.6,6.72]
    sheets(m,7.84,-10.67,10.86,7.94,7.62,2.73,pale,damage,glass=True)
    if not m.far:
        for j in range(9):
            y=-10.11+j*1.07
            h=[2.97,1.91,1.11,.34,.63,1.16,1.59,2.03,5.62][j]
            m.box(15.51,y,F,.21,1.05,h,pale[j%5])
            if m.near:
                for k in range(5):
                    m.box(15.63,y-.42+k*.21,F,.05,.063,h,'B19F87')
        rubble(m,14.42,-8.01,1.22,2.05,n=26,colours=(IRON,EDGE,STONE,RUST))
        rubble(m,4.33,-9.8,1.01,.68,n=14,colours=(IRON,STONE,EDGE))
        for x,y in [(3.6,-5.95),(5.35,-8.72),(13.83,-3.3)]:
            for k in range(3): pallet(m,x,y,F+.16*k)
    from warehouse_detail import dock_detail
    dock_detail(m,damage)
    for x,y in [(5.1,.63),(9.92,.63),(12.92,6.46)]:
        rack(m,x,y,F,4.57,1.96,3)


def supplies(m):
    for i,(x,y) in enumerate([(5.1,.63),(9.92,.63),(12.92,6.46)]):
        for j in range(3):
            for k in [-1,1]:
                if (i,j,k) in [(0,1,1),(1,2,-1),(2,0,1)]: continue
                wrapped(m,x+k*1.097,y,F+.15+j*1.86,(j+i+k)%3)
    for x,y,t in [(11.37,-5.65,1),(9.14,-5.53,0),(11.33,-7.68,2)]:
        wrapped(m,x,y,F,t)


def wrapped(m,x,y,z,kind):
    c=['BF9563','C2B79F','DED8C1'][kind]
    pallet(m,x,y,z,1.93,1.63)
    m.box(x,y,z+.16,1.81,1.55,1.19,c)
    if not m.far:
        for s in [-1,1]:
            m.box(x+s*.54,y,z+.16,.054,1.581,1.21,IRON)
    if m.near:
        for i in range(3):
            for k in [-1,1]:
                m.box(x+k*.45,y,z+.165+.391*i,.881,1.564,.379,c)
        for offset in [-.53,.53]:
            m.box(x+offset,y,z+1.351,.058,1.58,.018,IRON)
        for level in [.55,.94]:
            m.box(x,y,level+z,1.833,1.572,.026,'paint_BEB8AD')
        m.box(x,y-.795,z+.77,.53,.043,.37,'EEE6CD')
        for t in range(9):
            m.box(x-.186+t*.044,y-.822,z+.706,.013+.009*(t%2),.013,.124,IRON)
        m.box(x,y-.824,z+1.035,.51,.015,.088,[BLUE,GREEN,'BF684E'][kind])


BUILDERS[4]=((16,11,10.6),distribution,supplies)

def collapsed(m):
    """The brick depot after its roof came down. The west wall is open for a conveyor."""
    from factory_ruins import broken, heap, pit
    pad(m,0,0,11.54,11.52)
    for i,(a,b,h) in enumerate([
        ((-5.7,5.56),(-1.6,5.56),3.9),((-1.6,5.56),(2.1,5.56),2.1),((2.1,5.56),(5.7,5.56),1.1),
        ((-5.56,.7),(-5.56,5.4),3.1),((-5.56,-5.4),(-5.56,-2.7),1.4),
        ((-5.7,-5.46),(-3.1,-5.46),1.2),((1.9,-5.46),(5.7,-5.46),.7),
        ((5.56,-5.3),(5.56,-1.2),.8),((5.56,.6),(5.56,5.4),1.7)]):
        broken(m,a,b,h,BRICK,i*5+3)
    # One corner pier and its lintel still stand.
    m.box(-5.39,5.4,F,.52,.52,5.3,BRICK)
    m.box(-5.39,5.4,F+5.3,.6,.6,.18,EDGE)
    m.box(2.84,-5.46,F,.58,.5,2.3,BRICK)
    heap(m,1.35,2.35,2.9,1.45,41,'9F563C')
    heap(m,3.55,-2.75,1.75,.95,12,'B46443')
    heap(m,-2.5,3.95,1.5,.85,27,'9F563C')
    # Rafters, half buried in the brick, still carry a few torn slopes of tile.
    for a,b in [((-4.9,4.9,4.6),(-.4,1.3,.5)),((-1.2,5.2,3.1),(1.4,-.9,.45)),((4.9,4.6,1.7),(-.6,2.9,2.0)),
                ((5.1,-.4,1.1),(1.2,-3.4,.4)),((-4.4,.9,.4),(-1.1,4.7,1.8)),((3.1,5.0,.9),(4.6,-.2,1.5))]:
        beam(m,a,b,.17,OAK)
        if not m.far: beam(m,(a[0]+.5,a[1]-.1,a[2]*.7),(b[0]+.65,b[1]+.4,b[2]),.1,PLANK)
    for x,y,z,w,d,tilt in [(-3.1,3.2,2.55,2.5,1.9,.55),(.9,.9,1.05,2.6,1.7,-.2),(3.7,2.6,1.3,2.1,1.9,.3)]:
        n=6 if m.near else 2
        for i in range(n):
            u=x+w*((i+.5)/n-.5)
            for j in range(4 if m.near else 1):
                k=4 if m.near else 1
                if m.near and (i*5+j*3)%7==2: continue
                v=y+d*((j+.5)/k-.5)
                m.box(u,v,z+tilt*(u-x)*.6+.24*(v-y),w/n*.93,d/k*.98,.07,['994F37','B46443','8C573F'][(i+2*j)%3])
    pit(m,-1.6,-3.6,1.15,1)
    if not m.far:
        rubble(m,-3.6,-3.9,1.2,.8,n=34,colours=('9F563C','B46443','8C573F',STONE))
        rubble(m,4.7,.3,.7,1.3,n=26,colours=('9F563C','B46443',STONE))
        rubble(m,-.2,-5.1,1.6,.4,n=22,colours=('9F563C','8C573F',STONE))


def finished(m,i):
    """Crated machines that survived under the fallen roof."""
    x,y,z=[(-3.75,.95,F),(-2.2,1.55,F),(-3.65,.95,F+1.0),(-4.35,-1.95,F),(-.35,-1.55,F)][i]
    if i<3: crate(m,x,y,z,1.3,1.08)
    else:
        pallet(m,x,y,z)
        m.box(x,y,z+.16,1.12,.86,.72,['57765F','808183'][i-3],.04)
        if not m.far:
            m.post((x-.2,y-.2,z+.88),(x-.2,y-.2,z+1.22),.16,IRON)
            m.box(x+.3,y+.1,z+.88,.34,.4,.2,RUST)


def scrap(m,i):
    """Twisted metal and broken electronics."""
    from random import Random
    rng=Random(90+i)
    x,y=[(-3.4,-4.1),(1.1,-3.2),(-1.0,-.2),(2.5,-.35),(4.2,-4.35)][i]
    for j in range(20 if m.near else 9 if not m.far else 4):
        a,r=rng.uniform(0,2*pi),rng.uniform(0,.75)
        u,v=x+r*cos(a),y+r*.7*sin(a)
        w=rng.uniform(.18,.52)
        if j%3==0: beam(m,(u-w,v,F+.05),(u+w*.6,v+w*.5,F+rng.uniform(.25,.8)),.07,RUST)
        else: m.box(u,v,F+.1*(j%4),w,w*.7,rng.uniform(.06,.3),rng.choice([RUST,IRON,BLACK,'787470','57765F' if i>2 else RUST]))


BUILDERS[5]=((6,6,8.1),collapsed,None)

if __name__ == '__main__':
    name=sys.argv[sys.argv.index('--kind')+1]
    number=int(name.split('_')[-1])
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    bounds,shell,loot=BUILDERS[number]
    from warehouse_finish import WarehouseFinish
    from warehouse_growth import PLANTING
    export(root,out,name,'Warehouse','Shell',shell,bounds,wood=True,lamps=False,
           surfaces=WarehouseFinish(number,shell),growth=PLANTING[number](),
           tint_all=True,parts=[('Salvage',(0,0,0),loot)] if loot else
           [('Bay%d%s%d'%(i,'A' if j<3 else 'B',j%3+1),(0,0,0),lambda m,f=f,j=j:f(m,j))
            for i,f in enumerate((finished,scrap)) for j in range(5)])
