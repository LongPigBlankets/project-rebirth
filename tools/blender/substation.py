"""Southwest landmark. Metres, centred on grade, gate side facing -Y.
The two builds share anchors so crews can restore each section independently.
"""
from math import ceil, cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import LAMP
from civic_mesh import export
from factory_weathering import fracture
from supermarkets import RetailFinish, Growth, paving
from ruined_warehouses import F, IRON, BLACK, RUST, STONE, EDGE, BRICK, PINE, beam, turn

GALV, SILVER = 'alloy_96978B', 'alloy_C3C1AF'
OLIVE, ENAMEL, DARK = 'paint_646E4D', 'paint_858B64', 'paint_383D32'
CREAM, BLUE, YELLOW = 'paint_CBC8AF', 'paint_31557A', 'paint_E2B74E'
GLASS, FELT, CHINA = 'glass_456577', 'felt_63594E', 'paint_573932'
REAR = 10.8
BANKS = ((-5.9,1.04),(9,0))


def cable(m, start, end, drop, radius=.049):
    n = 10 if m.near else 6 if not m.far else 3
    a = start
    for i in range(1,n+1):
        t = i/n
        x,y,z = [u+(v-u)*t for u,v in zip(start,end)]
        b = (x,y,z-4*t*(1-t)*drop)
        beam(m,a,b,radius,'paint_161917')
        a = b


def porcelain(m,x,y,z,h,r,light=False):
    col = CREAM if light else CHINA
    m.rod((x,y,z),(x,y,z+h),r*.56,col)
    if m.far: return
    n = (7 if m.near else 4) if h>1.5 else (4 if m.near else 2)
    for j in range(n):
        u=z+h*(j+1)/(n+1)
        m.rod((x,y,u-.063),(x,y,u+.03),r,col if j%3 else (SILVER if light else 'paint_754937'))
    for u in (z,z+h):
        m.rod((x,y,u-.054),(x,y,u+.054),r*.81,GALV)


def tower(m,x,broken):
    m.box(x,REAR,F,2.32,2.32,.69,STONE,.09)
    def corner(i,j,k):
        t=k/8
        r=.92-.43*t
        bend=max(0,t-.5)*2 if broken else 0
        return (x+i*r+2.35*bend, REAR+j*r-.98*bend, .84+t*13.6-3.64*bend)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        a=corner(i,j,0)
        m.box(a[0],a[1],.91,.38,.38,.24,IRON)
        for k in (0,4):
            beam(m,corner(i,j,k),corner(i,j,k+4),.137,GALV)
        for k in range(0,9,2):
            beam(m,corner(i,j,k),corner(-j,i,k),.084,SILVER)
        for k in range(8):
            u,v=(i,j) if k%2 else (-j,i)
            beam(m,corner(u,v,k),corner(-v,u,k+1),.082,GALV)
            if m.near or (j<0 and not m.far):
                beam(m,corner(-v,u,k),corner(u,v,k+1),.065,IRON if broken else GALV)
            if m.near:
                a,b,c=corner(i,j,k)
                m.box(a,b,c,.225,.225,.26,IRON)
    a,b,c=corner(0,0,8)
    m.rod((a,b,c),(a,b,c+.77),.046,SILVER)


def portal(m,a,b):
    def point(t,i,j):
        x,y,z=[u+t*(v-u) for u,v in zip(a,b)]
        return x,y+i*.47,z+j*.58
    n=ceil((b[0]-a[0])/1.26)
    for i in (-1,1):
        for j in (-1,1):
            beam(m,point(0,i,j),point(1,i,j),.105,GALV)
        for k in range(n):
            s,t=k/n,(k+1)/n
            j=1 if k%2 else -1
            beam(m,point(s,i,j),point(t,i,-j),.078,GALV)
            if not m.far:
                beam(m,point(s,i,-1),point(s,i,1),.068,IRON)
                beam(m,point(s,i,1),point(t,-i,1),.066,GALV)
            if m.near:
                beam(m,point(s,i,-j),point(t,i,j),.06,SILVER)
    for t in (.23,.5,.77):
        x,y,z=point(t,0,-1)
        porcelain(m,x,y,z-1.94,1.94,.255,True)
        beam(m,(x,y-.47,z),(x,y+.47,z),.08,IRON)


def wires(m,broken,spans):
    # Use the same sloping rails as the ceramic hangers. Keep dropped
    # ends attached to the broken span when the yard is derelict.
    for i,(a,b) in enumerate(spans):
        for j,t in enumerate((.23,.5,.77)):
            x,y,z=[u+t*(v-u) for u,v in zip(a,b)]
            top=(x,y,z-2.52)
            if i==1:
                cable(m,top,(1.57+(j-1)*1.08,3.25,5.4),.94 if broken else 1.91,.072)
                continue
            u,v=BANKS[i//2]
            end=(u+(j-1)*2.14,3+v,8.38)
            if broken:
                # Loose ends stay clear of both replacement units until
                # the gantry and its lines are reinstated together.
                cable(m,top,(x-.71,8.78,1.17+1.16*j),1.22,.082)
                continue
            cable(m,top,end,1.84,.078)
            if not m.far: cable(m,(x,y,z+.58),end,2.25,.056)
    for side in (-1,1):
        rack_x=side*19
        rack_y=.5 if side>0 else 3.37
        cable(m,(rack_x,REAR,14.2),(rack_x,rack_y,5.4),2.63,.08)
        if not broken:
            cable(m,(rack_x,rack_y,5.4),(-8.04,4.04,8.38) if side<0 else (11.14,3,8.38),2.11,.075)


def leads(m):
    for i,x in enumerate((-3,1,5,10.5)):
        other=(1,5,10.5,16)[i]
        for j in (-1,0,1):
            if m.far and j!=0: continue
            cable(m,(x+j*1.08,-3.93,5.4),(other+j*1.08,-3.93,5.4),.52+j*.13,.047)


def stain(m,x,y,z,w,d):
    # Irregular scorched patches around the mounting rails.
    for k in range(3):
        points=[]
        for j in range(19):
            a=j*tau/19
            r=m.rng.uniform(.69,1.04)*(1-.21*k)
            points.append((x+w*r*cos(a),y+d*r*sin(a),z+.005*k))
        m.poly(points,('paint_51453C','paint_302926','paint_171717')[k])


def empty_bay(m,x):
    stain(m,x,4,.967,4.09,3.03)
    for i in (-1,1):
        u=x+i*2.56
        m.box(u,4,.97,.28,4.62,.14,RUST)
        m.box(u,4,1.11,.36,4.62,.053,IRON)
        for j in (-1,1):
            v=4+1.96*j
            m.box(u,v,1.16,.47,.5,.07,GALV)
            for s in (-1,1):
                m.rod((u+s*.14,v,1.21),(u+s*.14,v,1.44),.052,IRON)
    for j in range(3):
        u=x+1.28*j
        beam(m,(u,6.84,.98),(u,6.84,1.45+j*.23),.105,IRON)
        cable(m,(u,6.84,1.45+j*.23),(u-.85,5.37,1.05),.12,.084)
    if not m.far:
        for i in range(19):
            u=x+m.rng.uniform(-3.9,3.9)
            v=m.rng.choice((1.36,6.48))+m.rng.uniform(-.47,.47)
            m.box(u,v,.96,.28,.17,m.rng.uniform(.06,.2),m.rng.choice((IRON,STONE,RUST)))


def burnt_bank(m,x):
    # The back corner and part of the fin pack remain around exposed coils.
    stain(m,x,4,.967,4.24,3.12)
    m.box(x,4,.99,7.13,4.95,.32,BLACK,.08)
    m.box(x,5.94,1.26,6.86,.47,3.94,'paint_302C25')
    m.box(x+2.69,3.78,1.25,1.58,4.56,4.04,DARK)
    m.box(x+2.68,3.93,5.24,1.89,4.89,.29,OLIVE)
    for i in range(9 if not m.far else 5):
        dx=i*(.21 if not m.far else .4)
        m.box(x+1.84+dx,1.49,1.29,.123,.81,3.88,OLIVE if i%3 else RUST)
    for i in range(6):
        m.box(x+3.54,2.12+i*.76,1.37,.5,.15,3.8,OLIVE)
    for i,(dx,h,lean) in enumerate(((-2.52,2.35,-.61),(-.88,3.61,.29),(.84,2.89,.5))):
        u=x+dx
        m.rod((u,3.53,1.3),(u+lean,3.53,1.3+h),.61,'paint_181717')
        n=13 if m.near else 7 if not m.far else 3
        for k in range(n):
            t=(k+.5)/n
            z=1.31+t*h
            p=u+lean*t
            m.rod((p,3.53,z),(p,3.53,z+h*.6/n),.73,'paint_A45434' if (k+i)%3 else IRON)
    # Half the split jacket has peeled forward onto the plinth.
    for i in range(17 if not m.far else 7):
        t=i/(16 if not m.far else 6)
        u=x-3.35+4.97*t
        b=(u+.13,1.37,1.57+m.rng.random()*.85)
        beam(m,(u,1.78,1.24),b,.123,BLACK)
        beam(m,b,(u-.32,.36+m.rng.random()*.64,1.09+1.78*t),.116,RUST if i%3 else OLIVE)
    beam(m,(x-3.41,1.5,1.21),(x+1.91,1.31,4.84),.154,'paint_402A24')
    beam(m,(x-3.52,5.88,4.89),(x+2.14,4.86,5.36),.19,IRON)
    # One cracked terminal, two torn stubs and a dropped header tank.
    porcelain(m,x+2.14,3,5.49,1.26,.39)
    for i in (-1,0):
        m.rod((x+i*1.81,5.89,5.19),(x+i*1.81,5.89,5.52),.39,IRON)
    def axis(t):
        return (x-3.61+5.88*t,5.12+.47*t,3.05+3.14*t)
    m.rod(axis(0),axis(1),.81,'paint_575138')
    for i in range(5):
        t=.035+i*.229
        m.rod(axis(t),axis(t+.023),.86,RUST if i%2 else IRON)
    if not m.far:
        for i in range(4):
            a=(x-2.64+i*.89,5.85,5.19)
            cable(m,a,(x-3.38+i*.82,2.19,1.55),.76,.071)
        for i in range(17):
            u=x-3.51+4.87*m.rng.random()
            v=.68+m.rng.random()*.62
            m.box(u,v,.97,.22,.18,.16,m.rng.choice((CHINA,IRON,BLACK,STONE)))


def transformer(m,x,offset,broken):
    m.box(x,4,F,9.22,7,.54,STONE,.12)
    m.box(x,4,.78,8.72,6.53,.18,EDGE)
    if broken:
        if x<0: empty_bay(m,x)
        else: burnt_bank(m,x)
    else:
        intact_bank(m,x)
    if offset:
        m.vertices[:]=[(a,b+offset,z) for a,b,z in m.vertices]


def intact_bank(m,x):
    m.box(x,4,.96,6.7,4.47,4.47,DARK,.21)
    for z in (1.08,5.19,5.48):
        m.box(x,4,z,7.27,4.9,.186,OLIVE,.091)
    for side in (-1,1):
        for i in range(6):
            m.box(x+side*3.47,2.12+i*.76,1.37,.51,.15,3.8,OLIVE)
        for y in (1.84,6.15):
            m.rod((x+3.56*side,y,1.11),(x+3.56*side,y,5.31),.119,GALV)
        m.box(x+3.86*side,2.3,1.54,.88,1.01,1.66,ENAMEL,.062)
        m.box(x+3.86*side,1.78,2.42,.42,.055,.32,CREAM)
        for y in (1.57,6.44):
            m.box(x+side*3.22,y,1.19,.31,.81,3.98,ENAMEL)
    n=34 if m.near else 24 if not m.far else 12
    for i in range(n):
        dx=5.99*((i+.5)/n-.5)
        m.box(x+dx,1.49,1.32,2.9/n,.69,3.79,OLIVE if i%4 else ENAMEL)
        if m.near:
            m.box(x+dx,1.14,1.49,.047,.032,3.43,ENAMEL if i%3 else GALV)
    for j in (-1,0,1):
        u=x+j*2.14
        m.rod((u,3,5.62),(u,3,6.02),.54,IRON)
        porcelain(m,u,3,6,2.38,.384)
        porcelain(m,u+.67,4.55,5.61,1.37,.236)
        if not m.far: cable(m,(u,3,8.38),(u+.67,4.55,6.98),.48)
    for u in (-2,2):
        m.box(x+u,5.69,5.58,.24,.62,1.94,GALV)
    m.rod((x-2.77,5.69,7.56),(x+2.77,5.69,7.56),.84,ENAMEL)
    for i in range(-2,3):
        u=x+i*1.31
        m.rod((u-.065,5.69,7.56),(u+.065,5.69,7.56),.888,IRON if i%2 else OLIVE)
    for u in (-3,3):
        m.rod((x+u,5.69,5.65),(x+u,5.69,7.56),.119,GALV)
        m.rod((x+u,5.69,7.56),(x+u*.89,5.69,7.56),.119,GALV)
    if m.near:
        for i in range(21):
            m.box(x-3.3+i*.33,1.76,5.65,.086,.09,.084,SILVER)

def rack(m,x,y,broken):
    m.box(x,y,F,3.5,1.75,.23,STONE)
    m.box(x,y-.41,.47,2.19,.91,1.56,'paint_A09F89',.054)
    for i in (-1,1):
        u=x+i*1.39
        m.box(u,y,.47,.17,.24,3.03,GALV)
        m.box(u,y,.47,.42,.41,.4,IRON)
        if not m.far:
            beam(m,(u,y-.57,.47),(u,y,2.62),.084,GALV)
            m.box(x+i*.51,y-.884,.64,.93,.054,1.26,'paint_B8B399')
            m.box(x+i*.27,y-.94,1.23,.055,.065,.25,IRON)
    m.box(x,y,3.04,3.28,.68,.28,GALV)
    m.box(x,y,1.98,2.84,.26,.14,IRON)
    for j in (-1,0,1):
        u=x+1.08*j
        porcelain(m,u,y,3.32,2.08,.273)
        if not m.far:
            porcelain(m,u,y-.11,2.12,.88,.18)
            m.rod((u,y,5.4),(u,y-.57,5.71),.064,SILVER)
    m.rod((x-1.65,y-.57,5.71),(x+1.65,y-.57,5.71),.071,SILVER)
    m.box(x-.77,y-.94,1.6,.18,.09,.15,BLACK if broken else 'paint_43FA76')
    m.box(x+.65,y-.94,1.53,.21,.07,.19,YELLOW)


def torn_mesh(m,post,side):
    """A strip of chain link hangs from the last standing post."""
    def point(t,h):
        x,y,z=post(.19+2.19*h)
        return (x+side*t*(1.71-.46*h),y+.92*t*t,z-(z-F-.19)*.79*t)
    beam(m,point(0,1),point(.6,1),.068,IRON)
    beam(m,point(.6,1),point(1,1),.068,RUST)
    beam(m,point(0,0),point(.87,0),.069,IRON)
    if m.far: return
    n=8 if m.near else 4
    for j in range(n):
        for i in range(5-j%3):
            for a,b in ((0,1),(1,0)):
                beam(m,point(i/5,(j+a)/n),point((i+1)/5,(j+b)/n),.022,GALV if i%2 else IRON)


def fence(m,x,y,u,v,breach=0):
    n=ceil((abs(u-x)+abs(v-y))/3.9)
    dx,dy=(u-x)/n,(v-y)/n
    # Omit entire bays on either side of the destroyed pedestrian gate.
    # Keep the surviving posts at their original spacing in every LOD.
    first=1 if breach<0 else 0
    last=n-2 if breach>0 else n
    def point(t,h):
        bend=max(0,1-abs(t-1)) if breach<0 else 0
        return (x+t*dx,y+t*dy+.48*bend*h/2,F+h*(1-.59*bend))
    if breach:
        torn_mesh(m,lambda h: point(last if breach>0 else first,h),breach)
    for k in range(first,last+1):
        a,b,c=point(k,0)
        m.box(a,b,c,.33,.33,min(.51,point(k,2.67)[2]-F),STONE)
        beam(m,point(k,.1),point(k,2.67),.133,EDGE if k%3==0 else GALV)
        if k==last: break
        for h in (.19,2.38):
            beam(m,point(k,h),point(k+1,h),.066,IRON)
        if m.far: continue
        # Open diamond mesh. Wider spacing at neighbourhood zoom.
        count=11 if m.near else 5
        for i in range(1-count,count):
            start=max(i/count,0)
            end=min(1+i/count,1)
            for a,b in ((.19,2.38),(2.38,.19)):
                p=point(k+start,a+(start-i/count)*(b-a))
                q=point(k+end,a+(end-i/count)*(b-a))
                beam(m,p,q,.016 if m.near else .024,IRON if i%4 else GALV)


def gates(m,broken):
    if broken:
        # The lorry sheared the pedestrian gate off its hinges. The frame
        # and the snapped concrete post lie to either side of its tracks.
        beam(m,(-11.45,-13.14,.51),(-8.88,-12.46,.44),.24,STONE)
        beam(m,(-9.08,-12.49,.47),(-8.56,-12.33,.52),.044,RUST)
        a,b,c,d=(.14,-12.36,.39),(2.22,-12.58,.39),(2.66,-13.26,.73),(.65,-13.08,.47)
        for p,q in ((a,b),(b,c),(c,d),(d,a),(a,c)):
            beam(m,p,q,.078,RUST)
        if not m.far:
            for i in range(1,7):
                t=i/7
                beam(m,tuple(u+t*(v-u) for u,v in zip(a,b)),
                     tuple(u+t*(v-u) for u,v in zip(d,c)),.043,IRON)
            for x in (-9.06,-.21):
                for i in range(13):
                    m.box(x+m.rng.uniform(-.53,.53),m.rng.uniform(-13.68,-12.51),F,
                          m.rng.uniform(.09,.3),.18,m.rng.uniform(.09,.23),STONE if i%3 else EDGE,.04)
    for left,right in ((-4,-2),(10,16)):
        if broken and left==-4: continue
        for x in (left,right):
            m.box(x,-13.53,F,.47,.47,2.89,STONE,.054)
            m.box(x,-13.53,3.11,.56,.56,.12,EDGE)
            # Gates are folded inside the fence to leave the route open.
            lng=(right-left)*.49
            for h in (.46,2.65):
                m.box(x,-13.51+lng/2,h,.13,lng,.12,RUST)
            for j in range(1,7):
                m.box(x,-13.51+lng*j/6,.48,.09,.072,2.18,IRON)
            beam(m,(x,-13.51,.53),(x,-13.51+lng,2.62),.068,GALV)


# The cab is lodged in the west wall. The unscaled flatbed extends
# back towards the road along the same diagonal as the breach.
NOSE=(-18.52,-2.91,F)
HITCH=(NOSE[0]+.8*3.64,NOSE[1]-.6*3.64,F)


def breached_room(m):
    m.box(-13.26,-5.2,F,10.62,9.13,.047,STONE)
    # Two surviving returns brace the remaining stairwell and rear parapet.
    for x,y,w,d in ((-16.48,-8.75,4.19,2.04),(-13.31,-1.07,10.55,.69),
                    (-8.23,-3.15,.49,4.34),(-18.4,-7.85,.42,3.52)):
        m.box(x,y,F,w,d,6.81,BRICK)
        for z,h in ((F,.48),(3.52,.57),(6.96,.49)):
            m.box(x,y,z,w+.1,d+.1,h,STONE)
        m.box(x,y,7.45,w+.13,d+.13,.14,FELT)
    # Staggered slab ends over the lorry opening.
    for i in range(10):
        x=-18.03+i*1.035
        depth=(.16+.28*i)+m.rng.uniform(.19,.66)
        if i<4: depth=.22+.072*i
        for z in (3.58,6.99):
            m.box(x,-1.4-depth/2,z,1.033,depth,.39,STONE)
            if z>6: m.box(x,-1.4-depth/2,z+.39,1.03,depth,.19,FELT)
            if not m.far:
                for j in range(3):
                    u=x-.37+j*.36
                    beam(m,(u,-1.34-depth,z+.14),(u+.16,-1.75-depth,z-m.rng.uniform(.19,1.03)),.036,RUST)
        m.box(x,-.75,7.52,1.035,.21,.23,EDGE)
    # Deep window reveals, shattered panes and a surviving upper entrance.
    for i in range(4):
        y=-1.54-i*.96
        m.box(-7.95,y,4.95,.12,.79,1.36,BLACK)
        if i%2==0: m.box(-7.88,y,5.02,.054,.67,1.22,GLASS)
        m.box(-7.91,y,4.82,.26,.96,.11,EDGE)
    for x in (-17.18,-15.32):
        m.box(x,-9.81,1.24,1.42,.16,1.56,BLACK)
        m.box(x,-9.89,1.18,1.62,.29,.15,EDGE)
        m.box(x,-9.92,1.32,.064,.06,1.43,IRON)
    m.box(-17.18,-9.83,4.11,1.91,.22,2.85,IRON)
    for side in (-1,1):
        m.box(-17.18+side*.43,-9.98,4.17,.81,.14,2.67,BLUE)
    m.box(-17.18,-10.29,6.95,2.32,1.28,.14,GALV)
    m.box(-15.19,-9.83,4.88,1.31,.18,1.43,BLACK)
    beam(m,(-15.73,-9.95,4.93),(-14.66,-9.95,6.26),.06,GALV)
    m.rod((-18.35,-9.95,.41),(-18.35,-9.95,7.56),.12,GALV)
    m.box(-16.47,-9.74,7.56,4.38,.22,.23,EDGE)
    m.box(-17.14,-8.13,7.56,1.25,1.19,.19,IRON)
    m.rod((-17.14,-8.13,7.74),(-17.14,-8.13,8.35),.43,GALV)
    m.rod((-17.14,-8.13,8.35),(-17.14,-8.13,8.5),.61,SILVER)


def impact(m):
    # Jagged brick courses lead down from the surviving storey at each edge.
    for x,y,dx,dy,h in ((-14.4,-9.54,1,0,6.95),(-8.26,-5.25,0,-1,6.9),
                        (-18.41,-6.14,0,1,5.8)):
        n=30 if m.near else 13 if not m.far else 6
        for i in range(n):
            t=(i+.5)/n
            w=.15+m.rng.uniform(.19,.85)*(1-t*.86)
            m.box(x+dx*w*.5,y+dy*w*.5,F+i*h/n,w if dx else .41,.41 if dx else w,
                  h/n,BRICK if i%3 else 'brick_B76847')
    # The crumpled nose has punched out the lower courses of the west wall.
    for i in range(9):
        m.box(-18.52,-1.64-.51*i,F,.44,.51,.71+.31*cos(i*1.8),BRICK)
    # Twisted reinforcement and the sheared edge of the upstairs floor.
    beam(m,(-14.48,-9.65,7.13),(-12.59,-9.14,5.57),.24,STONE)
    beam(m,(-8.26,-5.21,6.98),(-10.12,-7.22,2.15),.24,STONE)
    beam(m,(-14.54,-8.11,3.83),(-14.25,-6.68,1.74),.21,GALV)
    for i in range(5):
        u=-8.34-i*.48
        beam(m,(u,-4.61,7.12),(u+.16,-5.59-i*.23,5.46-i*.44),.056,RUST)
    # Broken slab, a torn fascia resting on the sideboard and remnants
    # of the upper control desks against the surviving rear wall.
    for u in (-13.76,-12.21,-10.6):
        m.box(u,-1.87,3.97,1.41,.86,.94,OLIVE)
        m.box(u,-1.87,4.91,1.47,.89,.09,EDGE)
        m.box(u,-1.67,5,.98,.21,.59,BLACK)
        if not m.far:
            m.box(u,-1.79,5.07,.8,.053,.42,GLASS)
            for i in range(4):
                m.box(u-.47+i*.25,-2.13,5,.16,.12,.04,IRON)
    m.slab(-12.53,-10.69,-6.98,-3.91,lambda x,y: .75+(y+6.98)*.79+.18*(x+12.53),.3,STONE)
    beam(m,(-14.56,-9.44,5.23),(-13.27,-7.47,2.14),.21,STONE)
    beam(m,(-8.15,-5.44,4.43),(-9.81,-6.86,.43),.14,RUST)
    # Low remains of the front right corner and masonry across the deck.
    for i in range(7):
        m.box(-8.27,-6.46-i*.42,F,.49,.41,2.73-i*.36,BRICK)
    for i in range(4):
        fracture(m,-9.62+i*.83,-12.71,F+.021,1.16,.63+i*.41,m.rng)


def rubble(m,on_lorry):
    if on_lorry and not m.far:
        # The bumper is pushed askew and loose brick chips sit on the cab.
        beam(m,(-17.72,-1.81,1.12),(-18.70,-2.75,.71),.15,IRON)
        beam(m,(-18.70,-2.75,.71),(-19.56,-3.73,.99),.14,GALV)
        for i in range(9):
            u,v=m.rng.uniform(-.48,.48),m.rng.uniform(-.42,.42)
            m.box(-17.44+u,-3.72+v,4.27,.27,.16,.13,STONE if i%2 else 'brick_A15837',.029)
    for x,y,z,w,d,h in ((-11.48,-8.19,1.72,1.63,.71,.28),(-9.71,-9.54,1.72,1.36,.73,.39),
                         (-9.22,-6.27,F,1.14,.78,.34),(-12.42,-11.19,F,.83,.62,.31)):
        if (z>F)!=on_lorry: continue
        start=len(m.vertices)
        m.box(x,y,z,w,d,h,STONE,.08)
        turn(m,start,x,y,-.43)
    if m.far: return
    for x,y,r,z in ((-13.58,-9.87,.85,F),(-11.53,-11.98,1.12,F),(-7.44,-8.11,1.11,F),
                    (-9.56,-6.68,1.25,F),(-19.33,-3.61,.83,F),(-11.48,-8.19,.5,1.99)):
        if (z>F)!=on_lorry: continue
        for j in range(42 if m.near else 12):
            a=m.rng.random()*tau
            t=m.rng.random()**.62
            u,v=x+r*t*cos(a),y+r*t*sin(a)
            start=len(m.vertices)
            m.box(u,v,z,.21+m.rng.random()*.31,.23,.14+m.rng.random()*.13+.41*(1-t)**2,
                  m.rng.choice(('brick_B45537','brick_95472E',STONE,'brick_C96F4C',EDGE,IRON)),.032)
            turn(m,start,u,v,a)


def control(m):
    # Brick skin around an exposed upper floor, front at -9.7.
    m.box(-12,-5.2,F,13,9,3.49,BRICK)
    for z,h in ((F,.51),(3.49,.62)):
        m.box(-12,-5.2,z,13.18,9.18,h,STONE)
    for x in (-18.28,-5.72):
        m.box(x,-5.2,4.11,.44,9,3.12,BRICK)
        for i in range(4):
            m.box(x+(.23 if x>-10 else -.23),-8.27+2.04*i,4.88,.06,1.67,1.37,GLASS)
    m.box(-12,-.92,4.11,12.18,.44,3.12,BRICK)
    m.box(-12,-9.49,4.11,12.18,.42,2.99,BRICK)
    for x in (-18.21,-5.79):
        m.rod((x,-9.91,.55),(x,-9.91,7.47),.098,GALV)
        m.rod((x,-9.91,.55),(x,-10.27,.36),.108,IRON)
        if not m.far:
            for i in range(5):
                m.box(x,-9.88,1.1+1.37*i,.26,.33,.062,IRON)
    for u,z,n in ((-14.6,4.86,7),(-14.18,1.37,2),(-8.03,1.37,2)):
        w=1.29
        m.box(u+(n-1)*w/2,-9.76,z-.14,w*n+.16,.31,.14,EDGE)
        for j in range(n):
            x=u+j*w
            m.box(x,-9.735,z,w,.12,1.44,BLACK)
            m.box(x,-9.82,z+.084,1.16,.054,1.26,LAMP if n==7 and j in (1,5) else GLASS)
            if not m.far:
                m.box(x,-9.87,z+1.04,1.19,.067,.06,IRON)
                m.box(x,-9.87,z+.04,.06,.067,1.31,IRON)
    for x,z in ((-10.26,F),(-16.78,4.12)):
        m.box(x,-9.82,z,2.39,.26,2.94,IRON)
        for i in (-1,1):
            m.box(x+i*.535,-9.99,z+.05,1.04,.12,2.72,BLUE)
            m.box(x+i*.18,-10.09,z+1.19,.076,.09,.28,EDGE)
        m.box(x,-10.32,z+2.95,2.84,1.26,.14,GALV)
        m.box(x,-10.07,z+2.68,.37,.24,.16,LAMP)
    for x in (-16.44,-13.62,-9.48,-7.44):
        m.box(x,-5.24,4.11,1.77,.91,1.29,OLIVE)
        m.box(x,-5.24,5.4,1.82,.98,.11,EDGE)
        m.box(x,-4.97,5.51,1.24,.16,.67,BLACK)
    # Felt and fascia survive around a torn opening.
    for x,y,w,d in ((-15.51,-5.2,6.24,9.28),(-8.87,-1.63,7.04,2.14),(-8.87,-9.26,7.04,1.16),(-5.91,-5.71,1.12,6.12)):
        m.box(x,y,6.95,w,d,.54,STONE)
        m.box(x,y,7.49,w,d,.1,FELT)
    for y in (-9.73,-.67):
        m.box(-12,y,7.55,13.28,.21,.23,EDGE)
    for x in (-18.55,-5.47):
        m.box(x,-5.2,7.55,.21,9,.23,EDGE)
    for i in range(4):
        x=-11.76+1.67*i
        m.box(x,-5.68,7.58,1.665,6.63,.13,'sheet_A8A18F')
        for j in range(6 if m.near else 2):
            m.box(x-.76+1.66*j/(6 if m.near else 2),-5.68,7.71,.057,6.63,.04,GALV)
    for x,y in ((-16.59,-3.29),(-15.44,-7.5)):
        m.box(x,y,7.57,1.22,1.21,.18,IRON)
        m.rod((x,y,7.73),(x,y,8.34),.43,GALV)
        m.rod((x,y,8.34),(x,y,8.48),.61,SILVER)


def stairs(m):
    m.box(-16.84,-10.93,3.94,2.42,2.16,.18,GALV)
    for x in (-17.93,-15.82):
        for y in (-11.93,-10.29):
            m.box(x,y,F,.144,.144,3.71,IRON)
    for i in range(18):
        m.box(-15.54+i*.236,-11.21,F+(17-i)*.212,.31,1.38,.094,GALV)
    for y in (-11.91,-10.51):
        for h in (0,.68,1.17):
            beam(m,(-15.72,y,4.02+h),(-11.48,y,F+h),.099 if not h else .057,IRON)
            if y<-11:
                beam(m,(-17.98,y,4.02+h),(-15.72,y,4.02+h),.065,IRON)
        for i in range(7):
            m.box(-15.72+i*.704,y,3.99-i*.622,.066,.062,1.23,GALV)

def delivery(m,i):
    x,y=6.74,-7.36-1.49*i
    if i<3:
        for u in (-.57,.57):
            m.rod((x+u-.062,y,1.01),(x+u+.062,y,1.01),.76,PINE)
        m.rod((x-.55,y,1.01),(x+.55,y,1.01),.61,RUST)
        for j in range(7):
            u=x-.44+.143*j
            m.rod((u-.049,y,1.01),(u+.049,y,1.01),.642,IRON)
    else:
        x,y=(8.57,-7.34) if i==3 else (8.57,-8.99)
        m.box(x,y,F,1.43,1.38,1.22,PINE if i==3 else GALV)
        for u in (-.49,.49):
            m.box(x+u,y,F,.104,1.42,1.25,IRON)


def court(m,broken):
    paving(m,0,0,43.96,27.94,1 if broken else 0,compact=True)
    # Dark aggregate behind the concrete crew aisle, with worn strips
    # of older paving in the apron and a run of inset service covers.
    m.box(0,6.46,F,42.71,13.28,.014,'asphalt_56534C')
    for i in range(7):
        x=-3.92+i*3.64
        for j in range(3):
            if (i+2*j)%3: continue
            m.box(x,-7.55-2.27*j,F,3.59,2.22,.012,'concrete_746A59' if j else EDGE)
    if broken and not m.far:
        for x,y,a,r in ((.5,-9.7,.42,3.31),(2.83,-10.7,1.22,2.37),(12,-9,2.23,3.1),
                        (8.6,-11.7,.08,2.44),(16,-7.2,.92,1.78),(-9,-11.5,.29,2.3)):
            fracture(m,x,y,F+.022,r,a,m.rng)
    for y in (-5.97,8.91):
        m.box(7.86,y,F,25,.64,.018,IRON)
        if not m.far:
            for j in range(28):
                m.box(-4.12+j*.89,y,F+.017,.84,.54,.032,STONE)
    for x in (10.35,15.65):
        for j in range(5):
            m.box(x,-12.71+j*1.46,F+.014,.124,1.04,.017,YELLOW)
    if not m.far:
        for i in range(3):
            m.box(-3+4*i,-6.54,F+.01,1.66,.3,.034,IRON)
            for j in range(9):
                m.box(-3.72+4*i+.18*j,-6.54,F+.045,.079,.29,.021,GALV)


def build(root,out,broken):
    parts=[]
    def add(name,fn,*args):
        parts.append((name,(0,0,0),lambda m: fn(m,*args)))
    def shell(m):
        court(m,broken)
    # Compress only the front block so the left cooling bank is legible
    # from the standard southeast camera.
    def room(m,fn,*args):
        fn(m,*args)
        m.vertices[:]=[(-19+(x+19)*.82,y,z) for x,y,z in m.vertices]
    markers=[]
    if broken:
        add('Control',breached_room)
        add('Impact',impact)
        add('FloorRubble',rubble,False)
        add('LorryDebris',rubble,True)
        markers=[('CrashHitch',HITCH),('CrashNose',NOSE)]
    else:
        add('Control',room,control)
    add('Stairs',room,stairs)
    add('Gates',gates,broken)
    for i,span in enumerate(((-21.6,-13.53,-4,-13.53),(-2,-13.53,10,-13.53),(16,-13.53,21.6,-13.53),
                             (-21.6,-13.53,-21.6,13.53),(21.6,-13.53,21.6,13.53),(-21.6,13.53,21.6,13.53))):
        add('Fence%d'%i,fence,*span,{0:1,1:-1}.get(i,0) if broken else 0)
    for i,(x,offset) in enumerate(BANKS):
        add('Transformer%d'%i,transformer,x,offset,broken)
    for i,(x,y) in enumerate(((-3,-3.93),(1,-3.93),(5,-3.93),(10.5,-3.93),(16,-3.93),
                              (-19,3.37),(19,.5),(-14.64,3.37),(1.57,3.25))):
        add('Gear%d'%i,rack,x,y,broken)
    points=[]
    for i,x in enumerate((-19,-5.5,5.5,19)):
        bend=broken and i==2
        add('Tower%d'%i,tower,x,bend)
        points.append((x+2.35,REAR-.98,9.55) if bend else (x,REAR,13))
    spans=list(zip(points,points[1:]))
    if broken: spans[1]=(points[1],(5.58,9.22,6.81))
    for i,(a,b) in enumerate(spans):
        add('Span%d'%i,portal,a,b)
    add('Lines',wires,broken,spans)
    add('Leads',leads)
    layers=[]
    if broken:
        for i in range(5): add('Bay%d'%i,delivery,i)
        g=Growth(22,14)
        g.shrubs((-19.87,-7.5,F,1.03),(-7.26,-5.16,F,.69),(18.71,7,F,1.26))
        for x in (-18.02,-15.83):
            g.vine(.71,(x,-9.99,F),(x-.51,-9.97,3.52),(x+.33,-9.98,5.8),(x,-9.92,7.76))
            g.hanging(x+.23,-9.99,7.71,2.92,.54)
            g.ledge(.69,(x,-9.7,7.77),(x+.51,-9.27,7.67),(x+1.76,-9.42,7.64))
        g.beds((-16.88,-8.87,7.6,1.26,.59,.64),(-11.26,-1.88,7.6,.49,.62,.49),group='RoofBeds')
        for j,y in enumerate((-12.24,-5.56,1.17,8.21)):
            g.beds(*[(x,y+.23*((k+j)%3-1),F+.014,1.17+.18*(k%4),.63,.34+.11*((k*2+j)%6))
                      for k,x in enumerate((-19,-14,-8,-.64,3.71,8,18.72)) if not (j<2 and x in (-14,-8))],group='Grass%d'%j)
        layers=g.layers()
    maps=dict(concrete='walkup_concrete',brick='bungalow_brick',bond='walkup_bond',
              felt='walkup_felt',paint='refinery_paint',alloy='refinery_alloy',sheet='works_sheet',asphalt='refinery_asphalt')
    name='substation_'+('damaged' if broken else 'restored')
    export(root,out,name,'Substation','Shell',shell,(22,14,16),wood=True,lamps=not broken,
           lamp_color=(1,.41,.085,1),tint_all=True,parts=parts,markers=markers,growth=layers,
           surfaces=RetailFinish(shell,parts,layers,maps))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    for broken in (True,False): build(root,out,broken)
