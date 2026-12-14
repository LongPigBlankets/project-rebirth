"""Ruined machine shop. Fixed masonry plus independently recoverable stock."""
from pathlib import Path
from functools import partial
from random import Random
from math import sin, cos, pi
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
import factory_growth
from ruined_houses import turn
from ruined_warehouses import (rubble, beam, window,
                               F, BRICK, OAK, PLANK, EDGE, STONE, IRON, BLACK, RUST)

from factory_weathering import paving, ridge, CLAY
from foundry_detail import glazing
from shop_finish import ShopFinish

GREEN, LIGHT, STEEL, BLUE = '47725C','73947A','96968B','497687'


def tiled_slope(m,left,right,edge,profile,collapsed=False):
    """Continuous barrel rolls, overlapping aprons and a receding torn edge."""
    rng=Random(round(313*edge))
    cols=round((right-left)/.37)
    rows=round(abs(edge)/.52)
    dx=(right-left)/cols
    sign=1 if edge>0 else -1
    # Pick the profile before adding near-only variation so LODs share the break.
    losses=[rng.choice((0,0,1,1,2)) for _ in range(rows)]
    for j,loss in enumerate(losses):
        a=edge*(1-j/rows)
        b=edge*(1-(j+1)/rows)
        n=cols-loss-(round((1-j/rows)*2) if cols>12 else 0)
        m.slab(left,left+n*dx,min(a,b),max(a,b),profile,.12,CLAY[j%5] if m.far else PLANK)
        if m.far: continue
        if not m.near:
            m.slab(left,left+n*dx,min(a,b),max(a,b),lambda x,y:profile(x,y)+.046,.05,CLAY[j%5])
            continue
        for i in range(n):
            x=left+i*dx
            hue=rng.choice(CLAY+('clay_C08057','clay_6B3B2A','clay_985336'))
            if collapsed and 4<=i<=6 and 5<=j<=7: continue
            if cols>20 and (i,j) in ((17,5),(18,5),(18,4),(8,7),(7,7),(12,1)):
                continue
            lip=a+sign*rng.uniform(.021,.047)
            if i==n-1: lip+=(b-a)*rng.uniform(0,.63)
            # Rounded caps alternate with shallow pans. The roll is longest
            # along the fall of the roof, with a much thinner cross-joint.
            arc=((0,.019),(.09,.114),(.23,.162),(.39,.144),(.51,.055),(.65,.013),(1,.019))
            def course(y,rise):
                return [(x+t*dx,y,profile(x+t*dx,y)+h+rise) for t,h in arc]
            foot=course(lip,.026)
            head=course(b-sign*.011,0)
            for k in range(len(arc)-1):
                p,q=foot[k:k+2]
                top=[p,q,head[k+1],head[k]]
                face=[(p[0],p[1],p[2]-.033),(q[0],q[1],q[2]-.033),q,p]
                c=('clay_633626',hue,('clay_B57952' if i%4 else hue),hue,'clay_643C2A',hue)[k]
                m.poly(top if sign<0 else top[::-1],c)
                m.poly(face if sign<0 else face[::-1],'clay_643529')
    if not m.near and not m.far:
        for i in range(cols-max(losses)-(2 if cols>12 else 0)):
            x=left+(i+.24)*dx
            beam(m,(x,0,profile(x,0)+.1),(x,edge,profile(x,edge)+.1),.082,'clay_B46C46')


def back_wall(m,damaged=False):
    # A recessed steel casement above the motor bench, daylight through missing lights.
    m.box(-2.715,4.55,F,3.97,.34,4.16,BRICK)
    m.box(1.63,4.55,F,4.72,.34,1.79,BRICK)
    m.box(1.63,4.55,1.98,4.94,.56,.13,STONE)
    if not damaged:
        m.box(4.35,4.55,F,.72,.34,4.16,BRICK)
        m.box(1.63,4.55,4.2,4.72,.34,.2,BRICK)
    if m.far:
        if not damaged:
            for x in (0,1,2,3): m.box(x,4.54,2.1,.09,.11,2.1,IRON)
        return
    if damaged:
        for j,h in enumerate((2.2,1.86,1.12,.66,.38)):
            m.box(-.69+j*.56,4.54,2.1,.08,.11,h,IRON)
        for h,w in ((2.82,1.58),(3.58,1.13),(4.19,.52)):
            beam(m,(-.78,4.54,h),(-.78+w,4.49,h-.11),.052,IRON)
    else:
        glazing(m,1.63,4.55,2.1,4.72,2.1,9)
        m.box(1.63,4.49,4.18,5.12,.45,.16,IRON)


def pendant(m,x,y,z):
    m.rod((x,y,z),(x,y,6.24),.028,BLACK)
    m.post((x,y,z-.13),(x,y,z+.09),.128,IRON,sides=8)
    m.post((x,y,z-.35),(x,y,z-.12),.46,'metal_D1BFA8',tip=.115,sides=16)
    m.post((x,y,z-.394),(x,y,z-.347),.469,IRON,sides=16)
    m.post((x,y,z-.48),(x,y,z-.38),.097,EDGE,tip=.14,sides=8)


def wheel(m,x,y,z,r):
    # Open cast rim with three spokes and a projecting grip.
    def pt(a): return (x+r*cos(a),y,z+r*sin(a))
    for i in range(15):
        a=2*pi*i/15
        m.post(pt(a),pt(a+2*pi/15),.023,STEEL,sides=5)
        if i%5==0: m.rod((x,y,z),pt(a),.023,IRON)
    m.post((x,y-.055,z),(x,y+.074,z),.066,STEEL)
    m.rod((x+r,y,z),(x+r,y-.141,z),.032,BLACK)


def machine_bed(m):
    for x in (-.65,1.01):
        m.box(x,-2.39,F,.81,1.18,.12,STONE)
        if m.near:
            for dx in [-.33,.33]:
                for y in [-2.92,-1.86]:
                    m.post((x+dx,y,.35),(x+dx,y,.413),.04,RUST,sides=6)


def sliding_door(m):
    # Weathered tongue-and-groove boards, a pair of roller hangers and cross bracing.
    m.box(-3.21,-4.79,3.75,3.34,.135,.13,IRON)
    if m.far:
        m.box(-3.16,-4.78,F,2.36,.12,3.45,GREEN)
        return
    m.box(-3.16,-4.74,F,2.36,.062,3.45,BLACK)
    for i in range(11):
        x=-4.23+i*.214
        z=F+.038*(1+sin(3.8*i))
        m.box(x,-4.795,z,.206,.104,3.69-z,'wood_'+('75B27D','7CA975','699C76','638D57')[i%4])
        if m.near:
            for j in range(4):
                u=x+m.rng.uniform(-.084,.084)
                v=m.rng.uniform(.41,3.01)
                m.poly([(u,-4.85,v),(u+.021,-4.85,v+.016),(u+.009,-4.85,v+m.rng.uniform(.1,.62))],OAK)
    for x in (-4.28,-2.04):
        m.box(x,-4.864,F,.103,.071,3.45,PLANK)
    for z in (.4,2.99,3.57): m.box(-3.16,-4.872,z,2.29,.071,.105,OAK)
    for a,b in [(-4.22,-2.14),(-2.14,-4.22)]:
        beam(m,(a,-4.898,.47),(b,-4.898,3),.062,OAK)
    if m.near:
        for x in (-4.02,-2.29):
            m.box(x,-4.918,3.38,.121,.045,.48,IRON)
            m.post((x,-4.945,3.84),(x,-4.832,3.84),.107,RUST)
            for z in (.45,3.06,3.52,3.83): m.rod((x,-4.97,z),(x,-4.89,z),.034,STEEL)
        m.box(-2.24,-4.87,1.34,.17,.03,.48,IRON)
        m.box(-2.24,-4.95,1.41,.055,.06,.27,RUST)
        for z in (1.41,1.65): m.rod((-2.24,-4.95,z),(-2.24,-4.85,z),.035,IRON)


def shell(m):
    paving(m,0,0,9.58,9.6,compact=True)
    back_wall(m)
    if m.near:
        # Bright chips from the damaged gable and fragments of the roof.
        rubble(m,3.41,-4.26,1.22,.47,n=42,colours=('97412A','AD6443',EDGE,STONE))
        rubble(m,-1.39,-4.45,.95,.32,n=22,colours=(STONE,'9A573C','7B422D'))
    m.box(-4.57,0,F,.34,9.1,4.16,BRICK)
    m.box(-4.06,-4.55,F,1.36,.34,4.16,BRICK)
    # Deep window reveals and a broken knee wall on the east side.
    m.box(4.57,2.38,F,.34,4.39,1.02,BRICK)
    m.box(4.57,2.38,3.7,.34,4.39,.7,BRICK)
    for y in [.4,4.24]:
        m.box(4.57,y,F,.4,.46,4.16,BRICK)
    if not m.far:
        k=len(m.vertices)
        window(m,4.57,2.31,1.34,3.44,2.28,IRON,5)
        turn(m,k,4.57,2.31,pi/2)
    # Rear gable below the ridge, with a partial front return above the door.
    for y in [4.38,4.72]:
        tri=[(-4.59,y,4.4),(4.59,y,4.4),(0,y,6.43)]
        m.poly(tri if y<4.5 else tri[::-1],BRICK)
    m.box(-3.11,-4.54,3.8,2.82,.31,.66,BRICK)
    for j in range(8 if not m.far else 0):
        x=-4.43+j*.36
        m.box(x,-4.54,4.44,.36,.31,.15+j*.141,BRICK)
    for j,h in enumerate([.38,.94,2.95,3.45,2.58,1.86,1.27,1.06,1.41,2.66]):
        m.box(4.57,-4.36+j*.47,F,.35,.48,h,BRICK)
        if m.near: m.box(4.58,-4.38+j*.47,F+h,.39,.33,.13,'9F543C')
    if not m.far:
        # Broken outer reveal of the front opening, with a torn lintel.
        m.box(4.34,-2.97,F,.42,.58,3.07,BRICK)
        m.box(4.31,-2.97,3.31,.54,.61,.16,STONE)
        beam(m,(4.54,-3.24,3.52),(4.53,.26,4.22),.146,PLANK)
        for i in range(4):
            m.box(4.52,-3.12+i*.21,3.67,.38,.19,.13*(1+i%2),'brick_A86042')
    # Timber roof, collapsed above the machine beds, masonry chimney behind the ridge.
    def roof(x,y): return 6.56-.452*abs(y)
    # In the roof's local frame, the ridge runs front to back after rotation.
    start=len(m.vertices)
    tiled_slope(m,-4.86,4.86,-4.84,roof)
    tiled_slope(m,-4.86,-2.02,4.83,roof)
    tiled_slope(m,-2.02,2.19,1.52,roof)
    ridge(m,-4.84,4.13,6.617)
    beam(m,(-4.72,0,6.23),(4.38,0,6.23),.148,PLANK)
    for j,end in enumerate([4.63,4.63,4.63,3.13,1.93,2.14,1.38,1.64,1.53,.96,.41]):
        if m.far and j%2: continue
        x=-4.55+j*.907
        beam(m,(x,0,6.34),(x,end,roof(x,end)-.22),.115,OAK)
        beam(m,(x,0,6.34),(x,-4.6,4.27),.115,PLANK)
        if j in (0,4,8,10):
            if j>=8:
                beam(m,(x,-4.51,4.23),(x,-1.33 if j==8 else -1.81,4.23),.135,PLANK)
                beam(m,(x,-1.96,4.23),(x,-.62,5.88),.115,OAK)
                continue
            beam(m,(x,-4.51,4.23),(x,end,4.23),.135,PLANK)
            beam(m,(x,-1.65,4.21),(x,0,6.18),.111,OAK)
            beam(m,(x,0,4.19),(x,0,6.27),.098,PLANK)
    if not m.far:
        for j in range(5):
            y=1+j*.71
            beam(m,(-3.82,y,roof(-3.82,y)-.14),((.56,-.76,-1.41,-.71,1.32)[j],y,roof(0,y)-.15-j*.035),.071,OAK)
    turn(m,start,0,0,-pi/2)
    beam(m,(-4.65,-4.55,4.25),(-1.6,-4.55,4.25),.173,PLANK)
    m.box(-1.82,-4.52,F,.2,.25,4.05,PLANK)
    beam(m,(-1.82,-4.52,3.32),(-2.72,-4.52,4.25),.114,OAK)
    m.box(-1.28,2.76,F,.83,.87,6.93,BRICK)
    m.box(-1.28,2.76,7.08,.96,.98,.16,EDGE)
    m.box(-1.28,2.76,7.241,.63,.66,.02,BLACK)
    sliding_door(m)
    if not m.far:
        pendant(m,0,-3.01,4.01)
        for z,w in [(5.91,1.02),(6.04,.94),(6.92,.93)]:
            m.box(-1.28,2.76,z,w,w,.103,IRON if z<6.5 else BRICK)
        for i in range(11):
            x=-4.38+i*.235
            m.box(x,-4.738,3.92+.29*sin(pi*i/10),.22,.085,.27,'brick_B86C45')
    rubble(m,4.14,-3.42,.56,1.13,n=28)
    rubble(m,3.91,-.42,.57,1.08,n=18)
    rubble(m,-1.98,-4.14,.5,.41,n=8)
    for x,y,w,d in [(-3.71,-1.07,1.16,5.06),(.91,3.65,5.87,1.2)]:
        for dx in [-1,1]:
            for dy in [-1,1]:
                m.box(x+dx*(w/2-.09),y+dy*(d/2-.09),F,.12,.12,.92,IRON)
        m.box(x,y,F+.92,w,d,.11,OAK)
    # Fixed mounting plinths and empty bench remain after clearance.
    machine_bed(m)
    if m.near:
        m.box(.95,3.61,.384,5.84,1.01,.091,IRON)
        for x in [-1.38,-.21,.96,2.13,3.3]:
            m.box(x,3.6,F+.22,1.09,.95,.66,PLANK)
            for h in (.49,.79):
                m.box(x,3.09,h,1.04,.09,.262,OAK)
                m.box(x,3.024,h+.11,.27,.056,.051,IRON)
    for y in [-3.41,1.27]:
        m.box(-4.13,y,F,.122,.1,2.93,IRON)
    m.box(-3.71,-1.05,1.89,1.,4.85,.1,OAK)
    if not m.far:
        for h in [2.55,3.13]: m.box(-3.71,-1.05,h,1.,4.85,.092,OAK)


def wreckage(m,level):
    # The flue, broken sash, lathe footings and torn-off door stay in the
    # same bays as in the standing shop. Nothing here is recoverable stock.
    top=5.78 if level==1 else 1.45
    m.box(-1.28,2.76,F,.83,.87,top-F-.17,'wall_593F35')
    for i in range(3):
        for j in range(3):
            if i==j==1 or (i==2 and j==0): continue
            m.box(-1.55+i*.27,2.49+j*.27,top-.17,.26,.262,.11+.083*((2*i+j)%3),'brick_8E5136')
    m.box(-1.28,2.76,top-.167,.36,.34,.02,BLACK)
    machine_bed(m)
    if level==1:
        # Exposed band at the broken flue.
        beam(m,(-1.57,2.73,top-.38),(-1.55,2.76,top+.26),.114,IRON)
        m.box(-4.08,-3.2,F,.12,2.14,1.69,GREEN)
        if not m.far:
            for i in range(9):
                m.box(-3.99,-4.14+i*.233,F,.08,.212,1.72+.36*sin(i*4),'wood_67905D')
            beam(m,(-3.91,-4.23,.44),(-3.91,-2.21,1.83),.084,OAK)
            m.box(-3.91,-3.2,.37,.08,2.12,.102,IRON)
    else:
        for y in (-3.76,-3.02,-2.33):
            beam(m,(-4.51,y,.53),(-3.16,y+.56,.29),.099,PLANK)
        beam(m,(-4.34,-3.98,.59),(-4.16,-1.52,.41),.077,RUST)
        beam(m,(-3.19,4.38,1.08),(.81,3.51,.33),.119,IRON)
        if not m.far:
            for j in range(4):
                x=-2.65+j*.58
                beam(m,(x,4.25-.128*j,.98-.117*j),(x+.13,3.03-.1*j,.31),.054,RUST)
    # Splintered roof timbers follow the collapse of the open east bay.
    beam(m,(4.32,-2.9,.72),(3.55,-.91,.31),.104,PLANK)
    beam(m,(3.54,-.89,.34),(4.12,1.86,.8),.118,OAK)
    beam(m,(-3.41,-.24,.42),(-1.96,1.71,.74),.101,PLANK)
    if m.far: return
    # Heaps of pan fragments at the eaves. Each end shows its curved section.
    rng=Random(446)
    for x,y in ((-3.31,.06),(3.93,-2.96),(-1.44,3.46),(-2.88,-4.01)):
        for i in range(26 if m.near else 6):
            t=i*2.4
            r=rng.random()
            u,v=x+.71*r*cos(t),y+.63*r*sin(t)
            h=F+.34*(1-r)**2
            k=len(m.vertices)
            for a,b,p,q in [(-.14,-.07,0,.088),(-.07,.036,.088,.095),(.036,.12,.095,.011)]:
                m.poly([(u+a,v-.18,h+p),(u+b,v-.18,h+q),(u+b,v+.141,h+q+.047),
                        (u+a,v+.1,h+p+.047)],CLAY[i%len(CLAY)])
            turn(m,k,u,v,rng.random()*pi)
        rubble(m,x,y,.63,.54,F,15,('brick_B8653F','brick_995538',STONE))


def collapsed(m,broken):
    m.box(-4.55,1.75,F,.44,5.52,4.31,BRICK)
    back_wall(m,True)
    broken(m,(3.99,4.51),(4.52,4.51),2.8,BRICK)
    broken(m,(4.53,4.36),(4.53,-4.5),1.37,BRICK)
    broken(m,(-4.55,-4.55),(-4.55,-1.01),2.7,BRICK)
    # Part of the west slope has slumped toward the yard.
    def warped(x,y): return 6.47+.452*y-.136*(x+4.56)*(1+y/4.8)
    start=len(m.vertices)
    tiled_slope(m,-4.76,-.07,-4.78,warped,collapsed=True)
    for i in range(6):
        x=-4.54+i*.9
        beam(m,(x,-4.59,4.31),(x,0,warped(x,0)-.16),.14,PLANK)
    for j in range(5):
        y=-4.51+j*.94
        beam(m,(-4.6,y,warped(-4.6,y)-.1),(-.08,y,warped(-.08,y)-.1),.083,PLANK)
    beam(m,(-4.55,0,6.32),(.08,0,5.69),.176,PLANK)
    turn(m,start,0,0,-pi/2)
    beam(m,(0,4.55,6.31),(-.51,4.54,2.13),.158,PLANK)
    beam(m,(0,.02,5.71),(3.31,-1.33,.36),.15,PLANK)
    beam(m,(0,.02,5.71),(-4.52,.04,4.36),.12,OAK)
    beam(m,(3.31,-1.33,.36),(4.55,.82,1.07),.117,OAK)
    if not m.far:
        for j in range(5):
            y=.21+j*.94
            beam(m,(0,y,5.64+j*.13),(.66+.39*sin(4*j),y,5.12+j*.12),.113,PLANK)
        beam(m,(.02,.11,5.65),(.31,-1.16,3.23),.023,BLACK)
        m.post((.31,-1.16,3.21),(.36,-1.09,3.32),.092,IRON)
        m.post((.16,-1.21,3.05),(.31,-1.16,3.23),.36,IRON,tip=.088,sides=12)
    # Seized castings on their two pads. Loose components are separate bay nodes.
    for x in (-.65,1.01): m.box(x,-2.39,.36,.62,.93,.78,GREEN,.054)
    m.box(.2,-2.39,1.14,2.67,.94,.21,LIGHT)
    m.box(-.77,-2.39,1.35,.76,.88,.66,GREEN,.073)
    m.post((-.4,-2.39,1.69),(-.13,-2.39,1.69),.293,IRON,sides=12)
    m.post((-.13,-2.39,1.69),(.65,-2.47,1.48),.088,STEEL)
    if not m.far:
        for y in (-2.81,-2.11): m.box(.61,y,1.35,1.78,.081,.069,STEEL)
        m.rod((-.79,-2.76,1.69),(-.79,-3.03,1.69),.065,IRON)
        if m.near: wheel(m,-.79,-3.03,1.69,.176)


def lathe(m):
    z=F+.12
    for x in [-.65,1.01]:
        m.box(x,-2.39,z,.62,.93,.94,GREEN,.065 if m.near else 0)
        m.box(x,-2.39,z,.72,1,.1,IRON)
    m.box(.2,-2.39,z+.94,2.67,.94,.21,LIGHT)
    m.box(-.77,-2.39,z+1.14,.76,.88,.8,GREEN,.11 if m.near else 0)
    m.box(1.21,-2.39,z+1.14,.48,.62,.65,GREEN)
    m.post((-.39,-2.39,z+1.55),(-.08,-2.39,z+1.55),.321,IRON,sides=14)
    m.post((-.12,-2.39,z+1.55),(1.55,-2.39,z+1.55),.091,STEEL)
    if m.far: return
    m.box(.46,-2.42,z+1.15,.54,.86,.18,BLACK)
    m.box(.46,-2.55,z+1.32,.31,.28,.37,STEEL)
    m.post((-.36,-2.91,z+1.04),(1.53,-2.91,z+1.04),.065,STEEL)
    for x,h in [(-.82,1.55),(.46,1),(1.21,1.48)]:
        m.post((x,-2.61,z+h),(x,-3.03,z+h),.064,IRON)
        if m.near:
            wheel(m,x,-3.057,z+h,.179)
            continue
        m.post((x,-2.97,z+h),(x,-3.06,z+h),.184,BLACK,sides=12)
        m.post((x,-3.06,z+h),(x,-3.13,z+h),.084,STEEL)
    if m.near:
        m.box(.21,-2.39,z+.88,2.71,1.04,.063,IRON)
        for y in [-2.73,-2.12]: m.box(.31,y,z+1.15,2.11,.085,.061,STEEL)
        m.box(.45,-2.92,z+.76,.63,.142,.52,GREEN,.04)
        for i in range(27):
            x=-.37+.046*i
            m.post((x,-2.91,z+1.04),(x+.018,-2.91,z+1.04),.077,IRON)
        for x,r in ((-.389,.354),(-.31,.332),(-.139,.317),(1.49,.172)):
            m.post((x,-2.39,z+1.55),(x+.044,-2.39,z+1.55),r,STEEL,sides=20)
        for x in (-.65,1.01):
            m.box(x,-2.864,z+.22,.48,.046,.55,IRON,.025)
            m.box(x,-2.891,z+.26,.41,.024,.46,GREEN,.02)
            m.box(x,-2.912,z+.6,.16,.029,.042,STEEL)
        for j in range(3):
            a=j*2*pi/3
            m.box(-.047,-2.39+.203*sin(a),z+1.486+.203*cos(a),.132,.124,.128,STEEL)
        for j in range(5):
            m.box(-1+j*.106,-2.848,z+1.228,.042,.023,.132,BLACK)


def drill(m):
    m.box(-2.09,.26,F,.95,1.22,.16,IRON)
    m.post((-2.09,.54,F+.16),(-2.09,.54,F+2.56),.15,STEEL)
    m.box(-2.09,.08,F+1.07,.85,.78,.127,GREEN)
    m.box(-2.09,.17,F+2.02,.72,1.31,.61,GREEN,.1 if m.near else 0)
    m.post((-2.09,-.19,F+1.54),(-2.09,-.19,F+2.03),.095,IRON)
    m.post((-2.09,.54,F+2.58),(-2.09,.54,F+2.88),.31,BLACK)
    if m.near:
        m.post((-2.09,-.19,F+1.45),(-2.09,-.19,F+1.68),.128,STEEL,tip=.18)
        m.rod((-2.09,-.19,F+1.25),(-2.09,-.19,F+1.45),.028,IRON)
        m.box(-2.09,.17,F+2.54,.76,1.36,.086,IRON,.12)
        for i in range(3):
            a=2*pi*i/3
            p=(-1.64,.05+.4*cos(a),F+2.19+.4*sin(a))
            m.rod((-1.72,.05,F+2.19),p,.033,STEEL)
            m.post(p,(p[0]+.09,p[1],p[2]),.074,BLACK)


def motor(m,j):
    x=-1.42+j*.94
    z=F+1.04
    m.box(x,3.52,z,.72,.82,.133,IRON)
    m.post((x,3.17,z+.42),(x,3.93,z+.42),.314,BLUE if j%2 else GREEN)
    m.post((x,3.01,z+.42),(x,3.18,z+.42),.106,STEEL)
    if m.near:
        for a in range(5):
            m.post((x,3.24+a*.115,z+.42),(x,3.28+a*.115,z+.42),.33,IRON)


def engine(m,j):
    x=-.71+j*1.46
    m.box(x,1.98,F,1.19,1,.12,PLANK)
    m.box(x,1.98,F+.12,1.05,.72,.67,IRON)
    m.box(x,1.98,F+.79,1.12,.77,.15,STEEL)
    m.post((x,1.43,F+.46),(x,1.65,F+.46),.31,BLACK)
    if not m.far:
        if m.near:
            for r,d,c in ((.253,.055,STEEL),(.204,.07,BLACK),(.093,.084,IRON)):
                m.post((x,1.43-d,F+.46),(x,1.433,F+.46),r,c,sides=12)
            for h in (.29,.61):
                m.box(x+.37,1.597,F+h,.226,.054,.091,STEEL)
        for k in range(4):
            m.post((x-.39+.255*k,1.98,F+.92),(x-.39+.255*k,1.98,F+1.13),.095,RUST)


def compressor(m,j):
    x=2.2+j*1.32
    for dx in [-.37,.37]: m.box(x+dx,1.97,F,.162,.69,.245,IRON)
    m.post((x-.581,1.97,F+.492),(x+.581,1.97,F+.492),.36,'8F4836',sides=12)
    m.box(x,1.97,F+.85,.75,.48,.35,IRON)
    m.post((x,1.97,F+1.19),(x,1.97,F+1.4),.18,BLACK)


def reel(m,j):
    x=2.35+j*1.19
    y=.35
    for off in [-.41,.41]:
        m.post((x,y+off-.047,F+.53),(x,y+off+.047,F+.53),.53,OAK,sides=14)
        m.post((x,y+off-.061,F+.53),(x,y+off+.059,F+.53),.13,IRON)
    m.post((x,y-.37,F+.53),(x,y+.37,F+.53),.428,'AD623C',sides=12)
    if m.near:
        for i in range(6):
            a=i*pi/3
            u,v=x+.343*cos(a),F+.53+.343*sin(a)
            m.post((u,y-.49,v),(u,y-.44,v),.038,IRON,sides=6)
        m.post((x,y-.49,F+.53),(x,y-.436,F+.53),.158,IRON,sides=12)
        m.post((x,y-.495,F+.53),(x,y-.489,F+.53),.077,BLACK,sides=12)
        for k in range(8):
            t=y-.346+k*.091
            m.post((x,t,F+.53),(x,t+.039,F+.53),.44,'D5894C',sides=12)


def tool_box(m,j):
    y=-2.92+j*1.202
    m.box(-3.71,y,F+1.03,.883,.97,.46,BLUE if j%2 else 'A15337')
    m.box(-3.71,y,F+1.49,.934,1.012,.095,IRON)
    if not m.far: m.box(-3.24,y,F+1.24,.071,.297,.089,EDGE)


def steel(m,j):
    z=F+j*.274
    for k in range(3):
        m.box(3.049,-3.28+k*.326,z,1.67,.312,.254,['615E55','898781','706355'][j])


def alloy(m,j):
    x=-.74+j*.77
    for k in range(4): m.box(x,.38,F+k*.117,.717,1.09,.105,STEEL if k%2 else IRON)


def board(m,j):
    x=-3.71
    m.box(x,-2.61+j*1.49,1.99,.72,1.42,.532,BLUE)
    m.box(x+.365,-2.61+j*1.49,2.14,.036,.46,.21,EDGE)


def parts():
    # A counter in the inventory hides each motor, reel or layer individually.
    for label,count,draw in [('Motor',6,motor),('Engine',2,engine),('Compressor',2,compressor),
                             ('Wire',2,reel),('Steel',3,steel),('Tools',4,tool_box),
                             ('Alloy',3,alloy),('Board',3,board)]:
        for j in range(count):
            yield (label+str(j+1),(0,0,0),partial(draw,j=j))
    yield ('Lathe',(0,0,0),lathe)
    yield ('Drill',(0,0,0),drill)


if __name__ == '__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    growth=factory_growth.machine_shop(0)
    # All parts here are removable. Bake permanent contact only against the shop.
    export(root,out,'ruined_machine_shop','MachineShop','Shell',shell,(5,5,7.5),
           wood=True,lamps=False,tint_all=True,parts=list(parts()),growth=growth,
           surfaces=ShopFinish(shell,[],growth))
