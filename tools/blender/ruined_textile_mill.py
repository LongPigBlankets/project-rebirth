"""30 x 18 m textile mill. Three northlight bays, independently removable stock."""
from pathlib import Path
from functools import partial
from math import sin, cos, pi, tau
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
import factory_growth
from factory_weathering import paving
from foundry_detail import glazing
from mill_finish import MillFinish, weather_mill, ROLL_Y, ROLL_Z, SHAFT_Y
from ruined_warehouses import crate, beam, rubble, F, OAK, PLANK, EDGE, STONE, IRON, BLACK, RUST
from ruined_houses import turn
from ruined_machine_shop import compressor, engine

LIME, BARE, SILL = 'wall_F2E7CC','wall_CCA57A','B4A38B'
TILE = ['zinc_'+c for c in ('638F8E','739D96','699597','63918D','749A9A','567D80')]
GLASS = ['46565A','739497','7C9A99','657D7F']
CLOTH = ['yarn_'+c for c in ('C2BBA6','E7D9BD','CFC5AE','E2D2AE')]
JADE, PAINT, STEEL, COPPER = '3A514D','587062','847F6F','B06B39'
X = [-9.68,0,9.68]


def lights(m,point,seed):
    """A frame-local pane with jagged glass remaining along the putty."""
    rng=Random(seed)
    tint=rng.choice(GLASS)
    r=rng.random()
    if r<.16: return
    if r>.56 or m.far:
        m.poly([point(0,0),point(1,0),point(1,1),point(0,1)],tint)
    elif m.near:
        m.poly([point(0,0),point(1,0),point(1,rng.uniform(.24,.9)),point(.8,.31),
                point(.53,.09),point(.41,.25),point(.22,.16),point(0,rng.uniform(.21,.77))],tint)
        if r>.33: m.poly([point(.63,1),point(.93,.82),point(1,.54),point(1,1)],tint)


def northlight(m,bay):
    left=X[bay]-4.84
    ridge=left+7.74
    end=left+9.68
    def roof(x,y): return 5.37+.483*(x-left)
    def pane(x,y): return 9.108-1.927*(x-ridge)
    # Preserve the missing sheets when the camera changes detail level.
    losses=({2:(1.14,5.46),3:(1.83,4.28),4:(2.8,3.57)},
            {10:(4.14,6.39),11:(5.43,6.14)},
            {5:(2.06,4.81),6:(1.26,5.29),7:(2.04,3.08)})[bay]
    for i in range(12):
        a=-8.18+i*1.395
        b=a+1.395
        spans=[(left,ridge)]
        if i in losses:
            l,r=losses[i]
            spans=[(left,left+l),(left+r,ridge)]
        for u,v in spans:
            m.slab(u,v,a,b,roof,.098,TILE[(i+bay*2)%6])
            if m.far: continue
            beam(m,(u,a,roof(u,a)),(v,a,roof(v,a)),.054,IRON if i%3 else RUST)
            if not m.near: continue
            for k in (1,2,3):
                y=a+k*.34875
                beam(m,(u,y,roof(u,y)),(v,y,roof(v,y)),.031,'zinc_87A6A3')
            for x in (left+.28,left+3.63,ridge-.24):
                if u<x<v:
                    beam(m,(x,a,roof(x,a)+.018),(x,b,roof(x,b)+.018),.036,RUST)
                    for k in (.14,.69,1.19):
                        m.post((x,a+k,roof(x,a)),(x,a+k,roof(x,a)+.076),.046,IRON,sides=5)
            if i in losses:
                x,sign=(v,1) if u==left else (u,-1)
                for k in range(6):
                    y=a+.23*k
                    t=x+sign*(.15+.13*cos(i+4*k))
                    h=roof(t,y)+.23*sin(i+2*k)
                    m.poly([(x,y,roof(x,y)),(t,y,h),(t+.065,y+.224,h-.083),
                            (x,y+.23,roof(x,y))][::sign],TILE[(i+k)%6])
    if not m.far:
        for x in (left+1.8,left+3.7,left+5.84):
            m.box(x,.18,roof(x,0)-.24,.14,16.68,.16,PLANK)
    # The outermost bank ends in a shallow metal skirt above the east windows.
    toe=end-1.25 if bay==2 else end
    sill=6.38 if bay==2 else 5.37
    if bay==2:
        def skirt(x,y): return sill-(x-toe)*(sill-5.37)/1.25
        for i in range(12):
            y=-8.18+1.395*i
            m.slab(toe,end,y,y+1.395,skirt,.091,TILE[(i+1)%6])
            if not m.far:
                beam(m,(toe,y,sill),(end,y,5.37),.06,RUST)
        m.box(toe,.19,sill-.06,.15,16.89,.14,IRON)
    # Steep face of the sawtooth. Three ranks of small lights, some open to sky.
    cols=22 if m.near else 12 if not m.far else 6
    rows=3 if not m.far else 1
    for j in range(cols):
        y=-8.15+j*16.68/cols
        beam(m,(ridge,y,9.1),(toe,y,sill),.072,IRON if j%4 else RUST)
        for k in range(rows):
            def point(t,f):
                q=(k+1-f)/rows
                return ridge+(toe-ridge)*q,y+t*16.68/cols,9.108+q*(sill-9.108)
            lights(m,point,617*bay+71*j+k+5)
    for x,c in [(left,IRON),(ridge,'99A5A0'),(end,IRON)]:
        if x==left and bay: continue
        m.box(x,.19,pane(x,0)-.09 if x>=ridge else 5.25,.19,16.89,.19,c)
    if not m.far:
        for q in (1/3,2/3):
            m.box(ridge+(toe-ridge)*q,.19,9.108+q*(sill-9.108),.096,16.79,.099,RUST)
    for y in (-8.03,8.38):
        beam(m,(left,y,5.37),(ridge,y,9.108),.13,IRON)
        beam(m,(ridge,y,9.108),(toe,y,sill),.129,EDGE)
        if bay==2: beam(m,(toe,y,sill),(end,y,5.37),.114,IRON)
        # The front fanlights have a horizontal transom and individually broken panes.
        count=10 if m.near else 6
        for i in range(count):
            u=left+i*7.74/count
            v=u+7.74/count
            if not m.far: m.box(u,y,5.28,.081,.16,roof(u,y)-5.28,RUST if i%3 else IRON)
            transom=6.69
            def lower(t,f):
                x=u+(v-u)*(t if y<0 else 1-t)
                return x,y,5.3+f*(min(roof(x,y),transom)-5.3)
            lights(m,lower,617*bay+73*i+13)
            if roof(v,y)>transom:
                def upper(t,f):
                    l=max(u,left+(transom-5.37)/.483)
                    x=l+(v-l)*(t if y<0 else 1-t)
                    return x,y,transom+f*max(.012,roof(x,y)-transom)
                lights(m,upper,769*bay+31*i+15)
        m.box(ridge-2.5,y,6.65,5,.14,.084,IRON)
        tri=[(ridge,y,5.29),(end,y,5.29),(toe,y,sill),(ridge,y,9.09)]
        m.poly(tri if y<0 else tri[::-1],LIME)
        if not m.far:
            m.box(ridge,y,5.27,.19,.24,3.81,IRON)
            m.box(left+4.84,y,5.23,9.68,.32,.11,RUST)
    if m.far: return
    for y in (-7.78,-2.27,3.02,8.19):
        beam(m,(left,y,5.05),(ridge,y,8.82),.134,PLANK)
        beam(m,(ridge,y,8.82),(toe,y,sill-.25),.14,IRON)
        if bay==2: beam(m,(toe,y,sill-.25),(end,y,5.05),.14,IRON)
        beam(m,(left,y,5.08),(end,y,5.08),.131,IRON)
        if m.near:
            for j in range(3):
                x=left+2.58*j
                beam(m,(x,y,5.08),(x+2.58,y,roof(x+2.58,y)-.32),.076,RUST)
                beam(m,(x+2.58,y,5.08),(x+2.58,y,roof(x+2.58,y)-.32),.081,IRON)


def services(m):
    # Fixed line shaft and bearings run behind the header. The belts leave with the looms.
    m.post((-14.35,SHAFT_Y,4.39),(14.35,SHAFT_Y,4.39),.084,IRON)
    for x in X:
        for dx in (-3.45,3.45):
            u=x+dx
            if not m.far:
                beam(m,(u,-7.84,5.03),(u,-2.27,5.03),.106,PLANK)
            m.box(u,SHAFT_Y,4.21,.24,.29,.89,IRON)
            m.box(u,SHAFT_Y,4.93,.54,.49,.14,RUST)
            beam(m,(u,SHAFT_Y,4.64),(u,-7.88,5.02),.069,IRON)
            if not m.far:
                m.post((u-.22,SHAFT_Y,4.39),(u+.22,SHAFT_Y,4.39),.208,JADE,sides=12)
                for d in (-.16,.16):
                    m.post((u+d-.03,SHAFT_Y,4.39),(u+d+.03,SHAFT_Y,4.39),.226,RUST,sides=12)
        for sign in (-1,1):
            u=x+sign*2.86
            m.post((u-.15,SHAFT_Y,4.39),(u+.15,SHAFT_Y,4.39),.318,IRON,sides=16 if m.near else 8)
            if not m.far:
                for d in (-.158,.158):
                    m.post((u+d-.031,SHAFT_Y,4.39),(u+d+.031,SHAFT_Y,4.39),.35,STEEL,sides=12)
        if m.far: continue
        for side in (-1,1):
            u=x+4.46*side
            beam(m,(u,-7.93,4.14),(u-side*.84,-7.93,4.88),.108,RUST)
            m.box(u,-7.93,4.12,.19,.34,.76,IRON)
            if m.near:
                for h in (4.24,4.68):
                    m.rod((u,-8.11,h),(u,-8.17,h),.066,STEEL)
    # Broken gutters and scuppers follow the roof valleys.
    for x in (-14.48,-4.84,4.84,14.48):
        m.box(x,0,5.14,.39,16.68,.124,IRON)
        if m.far: continue
        for side in (-1,1):
            m.box(x+side*.18,0,5.26,.047,16.71,.18,RUST)
        m.box(x,-8.28,4.98,.52,.44,.37,IRON)
        if m.near:
            u=x+(.39 if x<0 else -.43)
            m.rod((x,-8.33,5.05),(u,-8.36,4.72),.087,IRON)
            m.rod((u,-8.36,4.72),(u,-8.36,.53),.091,RUST)
            m.rod((u,-8.36,.53),(u,-8.69,.39),.099,IRON)
            for z in (.64,2.79,4.42):
                m.post((u,-8.36,z),(u,-8.36,z+.089),.124,IRON)


def shell(m):
    paving(m,0,0,29.39,17.54,compact=True)
    m.box(0,8.33,F,29.24,.41,1.91,BARE)
    m.box(0,8.33,4.42,29.24,.41,.84,LIME)
    for x in X:
        for sign in (-1,1):
            m.box(x+sign*3.76,8.33,2.15,2.16,.41,2.27,LIME)
        m.box(x,8.33,2.08,5.63,.61,.14,SILL)
        if not m.far: glazing(m,x,8.33,2.22,5.36,2.2,8)
        else: m.box(x,8.33,2.22,5.36,.13,2.2,GLASS[0])
    m.box(0,-7.91,4.96,29.27,.48,.34,LIME)
    m.box(0,-7.94,4.84,29.31,.55,.13,SILL)
    for x in [-14.48,-4.84,4.84,14.48]:
        for y in [-7.9,-2.27,3.02,8.22]:
            outer=abs(x)>10 or abs(y)>7
            w=.65 if outer else .28
            m.box(x,y,F,w,w,5.01,LIME if outer else IRON)
            if not m.far:
                m.box(x,y,F,w+.094,w+.092,.59,BARE if outer else STONE)
                m.box(x,y,4.13,w+.086,w+.088,.2,EDGE)
        if not m.far:
            rubble(m,x,-7.57,.29,.78,n=8,colours=(STONE,'CB9266',EDGE))
            if m.near:
                for j in range(11):
                    m.box(x+m.rng.uniform(-.21,.21),-8.237,F+m.rng.uniform(.49,4),
                          .215,.048,.106,m.rng.choice(['985F47','AA7253','B8916F']))
    for side in [-1,1]:
        x=side*14.48
        m.box(x,.19,F,.38,16.13,1.01,BARE)
        m.box(x,.19,4.39,.38,16.13,.84,LIME)
        for y,d in [(-5.07,4.86),(.37,4.62),(5.65,4.47)]:
            if not m.far:
                k=len(m.vertices)
                glazing(m,x,y,1.32,d,3.02,6)
                turn(m,k,x,y,side*pi/2)
            else: m.box(x,y,1.25,.16,d,3.19,GLASS[0])
    if not m.far:
        # Torn-up east jamb and a fallen section of corrugated fascia.
        for j in range(4):
            m.box(13.86-.45*j,-7.86,F,.45,.47,2.78-.762*j,BARE)
        rubble(m,13.02,-7.69,1.01,.68,n=23,colours=(EDGE,STONE,'9E653F'))
        rubble(m,-13.48,-6.62,.61,1.61,n=19,colours=(EDGE,STONE,'A46136'))
        beam(m,(13.04,-7.21,.32),(14.16,-5.43,3.96),.136,PLANK)
        beam(m,(-14.03,-7.69,.28),(-13.42,-4.61,3.02),.14,RUST)
    # Fragments of the glazed frontage are concentrated below the mullions.
    if not m.far:
        for x in (-13.65,-6.07,-3.47,3.14,6.47,12.94):
            rubble(m,x,-7.87,.86,.52,F,13,(STONE,'brick_995537','brick_AD6745',EDGE))
        for x in X:
            for i in range(14 if m.near else 4):
                a=x+m.rng.uniform(-3.3,3.3)
                b=m.rng.uniform(-8.46,-7.06)
                m.poly([(a,b,F+.011),(a+.19,b+.09,F+.016),(a-.11,b+.26,F+.038)],GLASS[i%4])
    # Long benches remain after the drive assemblies are removed.
    for x in X:
        m.box(x,3.92,1.25,7.36,1.41,.17,OAK)
        for off in [-3.51,0,3.51]:
            m.box(x+off,3.92,F,.19,1.31,1.01,IRON)
    for x in [-4.84,4.84]:
        m.box(x,.16,4.83,.24,16.31,.23,IRON)


def roll(m,x,y,z,w,r,c):
    sides=16 if m.near else 8
    m.post((x-w/2,y,z),(x+w/2,y,z),r,c,sides=sides)
    if not m.far:
        m.post((x-w/2-.091,y,z),(x+w/2+.091,y,z),r*.239,PLANK)
        m.post((x+w/2+.087,y,z),(x+w/2+.11,y,z),r*.12,BLACK)
    if m.near:
        for j in [-1,1]:
            t=x+j*(w*.5-.11)
            m.post((t,y,z),(t+.037,y,z),r+.006,EDGE,sides=sides)


def pulley(m,x,y,z,r,spokes=8):
    # Cast spokes, bright outer lip and a recessed axle.
    count=spokes*2
    def ring(i):
        a=tau*i/count
        return (x,y+r*cos(a),z+r*sin(a))
    for i in range(count):
        m.post(ring(i),ring(i+1),.047,IRON,sides=5)
        if not i%2: beam(m,(x,y,z),ring(i),.043,PAINT)
    m.post((x-.107,y,z),(x+.107,y,z),.133,STEEL,sides=10)


def transmission(m,x,y,side):
    a=x+side*2.86
    # Flat leather belts around the overhead shaft and the outboard flywheels.
    for sign in (-1,1):
        top=SHAFT_Y+sign*.31
        bottom=y-.69+sign*.682
        m.poly([(a-.118,bottom,1.49),(a+.118,bottom,1.49),
                (a+.118,top,4.39),(a-.118,top,4.39)][::sign],PLANK)
    if not m.near: return
    pulley(m,a,y-.69,1.49,.667)
    for d in (-.086,.086): m.rod((a+d,y-1.39,1.49),(a+d,SHAFT_Y-.316,4.39),.016,PLANK)
    # Adjustment handwheel faces the operator at the front.
    u=x+side*2.49
    def rim(t): return (u+.219*cos(t),y-1.69,1.21+.219*sin(t))
    for i in range(12):
        m.post(rim(i*pi/6),rim((i+1)*pi/6),.029,STEEL,sides=5)
        if i%3==0: m.rod((u,y-1.69,1.21),rim(i*pi/6),.022,IRON)
    m.rod((u,y-1.79,1.21),(u,y-1.31,1.21),.058,IRON)
    m.rod(rim(0),(u+.219,y-1.86,1.21),.038,PLANK)
    for z in (.35,.89,1.67,2.02):
        m.box(u,y-1.085,z,.32,.49,.083,PAINT,.04)
    for h in (1.55,2.37,3.53):
        m.post((u-.23,y+.25,h),(u+.23,y+.25,h),.149,IRON)
    m.box(u,y-.61,.42,.17,1.83,.18,IRON)
    beam(m,(u,y+.19,.43),(u,y-1.19,1.96),.065,PAINT)


def loom(m,j):
    x=X[j]
    y=SHAFT_Y+.08
    for side in [-1,1]:
        a=x+side*2.49
        m.box(a,y,F,.293,3.16,.23,JADE)
        m.box(a,y,F+.21,.23,2.94,1.1,'768C75')
        m.box(a,y+.25,F+1.29,.23,.28,2.36,JADE)
        m.box(a,y-.92,F+1.29,.23,.26,1.08,JADE)
        m.post((a-.46,y-.69,1.49),(a+.46,y-.69,1.49),.137,STEEL)
        m.box(a,y-1.47,.48,.28,.27,1.13,JADE,.04)
        if not m.near:
            b=a+side*.32
            m.post((a,y-.69,1.49),(b,y-.69,1.49),.669,IRON,sides=12)
        if not m.far:
            transmission(m,x,y,side)
            beam(m,(a,y-1.4,1.51),(a,y+.25,3.87),.083,JADE)
            beam(m,(a,y+.25,3.87),(a,y+1.21,.59),.092,PAINT)
            m.box(a,y+.71,2.03,.34,1.26,.153,IRON)
    # Cloth beam, heddle frames, beater, reed, warp threads.
    m.box(x,y+.25,3.81,5.38,.38,.21,JADE)
    m.box(x,y+.65,1.51,4.92,.33,.18,PLANK)
    m.box(x,y-.25,1.89,4.91,.33,.18,OAK)
    m.box(x,y-.27,2.82,4.91,.19,.17,OAK)
    if not m.near: m.box(x,y-.23,2.01,4.83,.065,.86,'ACA28D')
    m.post((x-2.49,y+.98,1.92),(x+2.49,y+.98,1.92),.21,PLANK)
    m.post((x-2.49,y-.89,1.81),(x+2.49,y-.89,1.81),.095,STEEL)
    m.post((x-2.57,y-1.25,1.29),(x+2.57,y-1.25,1.29),.19,STEEL)
    if not m.far:
        for d in [-1.94,-.99,0,.99,1.94]:
            m.box(x+d,y+.25,1.61,.066,.07,2.28,STEEL)
        for k in range(2):
            m.box(x,y+.19,2.16+k*1.08,4.76,.16,.09,PLANK)
        if m.near:
            # Reed, heddles and path from the warp beam to the breast beam.
            m.box(x,y-.49,1.88,4.89,.33,.063,IRON)
            m.box(x-1.14+j*.94,y-.51,1.96,.71,.19,.12,PLANK,.08)
            for dx in [-2.18,-1.47,-.29,.31,1.47,2.18]:
                m.box(x+dx,y+.25,3.73,.094,.421,.39,IRON)
                m.rod((x+dx,y+.21,3.76),(x+dx,y-.23,2.89),.022,STEEL)
            for i in range(53):
                a=x+(i-26)*.089
                m.poly([(a,y+.95,2.12),(a+.042,y+.95,2.12),
                        (a+.042,y-.87,1.898),(a,y-.87,1.898)],CLOTH[j])
                m.poly([(a,y-.302,2.05),(a+.029,y-.302,2.05),
                        (a+.029,y-.302,2.82),(a,y-.302,2.82)],STEEL if i%3 else '504539')
                m.poly([(a,y-.304,2.8),(a+.015,y-.304,2.8),
                        (a+.015,y+.16,3.26),(a,y+.16,3.26)],'C2B59E')


def fabric(m,j):
    if j==3:
        roll(m,4.74,-6.96,F+.487,2.51,.483,CLOTH[2])
        return
    x=X[j]
    roll(m,x,ROLL_Y,ROLL_Z,4.14,.543,CLOTH[j])
    for sign in (-1,1):
        # The winding stand belongs to the bolt, even when the loom is taken.
        u=x+sign*2.157
        m.box(u,ROLL_Y,F,.171,1.19,.128,JADE)
        m.box(u,ROLL_Y,F+.117,.146,.213,ROLL_Z-F-.035,PAINT)
        m.post((u-.13,ROLL_Y,ROLL_Z),(u+.13,ROLL_Y,ROLL_Z),.175,IRON)
        if not m.far:
            beam(m,(u,ROLL_Y-.49,F+.11),(u,ROLL_Y,ROLL_Z-.14),.053,JADE)
            for d in (0,.073):
                a=x+sign*(1.79+d)
                m.post((a,ROLL_Y,ROLL_Z),(a+.029,ROLL_Y,ROLL_Z),.555,
                       ('5B625C','965234','415C62')[j],sides=16)
            if m.near:
                m.post((u,ROLL_Y,ROLL_Z),(u+.178*sign,ROLL_Y,ROLL_Z),.084,STEEL)
    if not m.far:
        # A loose end curls around the face of the cloth beam.
        for k in range(13):
            a=x-1.88+k*.287
            def hem(u,t):
                return (u,ROLL_Y-.528-.078*t,ROLL_Z-.051-t*(.26+.087*sin(7*u+j)+.054*j))
            m.poly([hem(a,1),hem(a+.287,1),hem(a+.287,0),hem(a,0)],CLOTH[j])
            if m.near:
                for r in range(3):
                    b=a+.091*r
                    m.poly([hem(b,1),hem(b+.061,1),hem(b+.019,1.15+.16*sin(11*b))],CLOTH[j])


def bales(m,j):
    x=-12.85+j*1.83
    for k in range(2 if not m.far else 1):
        z=F+k*1.12
        m.box(x,.19,z,1.72,2.12,1.11,CLOTH[(j+k)%4],.15)
        if not m.far:
            for off in [-.45,.45]: m.box(x+off,.19,z,.047,2.14,1.123,PLANK)


def drive(m,j):
    # Each removable tray carries a set of four drive motors.
    x=-2.70+(j%4)*1.80
    y=3.92 if j<4 else .42
    z=1.42 if j<4 else F
    m.box(x,y,z,1.78,1.34,.107,PLANK)
    for t in range(4 if m.near else 2):
        a=x+(t-1.5)*.418 if m.near else x+(t-.5)*.75
        r=.204 if m.near else .344
        m.post((a,y-.48,z+.107+r),(a,y+.48,z+.107+r),r,PAINT if t%2 else IRON)
        if m.near:
            m.post((a,y-.61,z+.31),(a,y-.47,z+.31),.087,STEEL)
            for k in range(5):
                u=y-.32+k*.15
                m.post((a,u,z+.31),(a,u+.048,z+.31),.222,IRON,sides=10)
            m.box(a,y,z+.47,.231,.31,.13,PAINT,.032)


def electrical(m,j):
    x=6.98+j*2.01
    y=.14
    roll(m,x,y,F+.838,1.48,.683,COPPER)
    for d in [-.815,.815]:
        m.post((x+d-.08,y,F+.84),(x+d+.08,y,F+.84),.84,OAK,sides=12)
        if not m.far: m.post((x+d-.09,y,F+.84),(x+d+.09,y,F+.84),.24,IRON)
    if m.near:
        for k in range(9):
            a=x-.67+.163*k
            m.post((a,y,F+.838),(a+.068,y,F+.838),.696,'C9814F',sides=12)


def switchgear(m,j):
    x=7.68+j*3.67
    m.box(x,3.89,1.42,2.19,1.25,1.45,'4B6263')
    if not m.far:
        for n in range(6):
            m.box(x-.81+.32*n,3.215,1.52,.12,.182,1.2,IRON)
        for n in range(3):
            a=x-.661+n*.661
            m.post((a,3.84,2.86),(a,3.84,3.26),.121,EDGE)


def spares(m,j):
    x=[-6.09,-3.77,3.81][j]
    y=-2.49 if j==1 else -4.52
    for i in range(3):
        m.box(x,y,F+i*.22,1.31 if j!=2 else 1.04,1.62,.207,IRON if i%2 else STEEL)


def supplies(m,j):
    if j==0:
        for k in range(3): crate(m,-12.43+2.07*k,3.96,1.42,1.64,1.09)
    else:
        for k in range(3): crate(m,7.53+1.981*k,6.82,F,1.72,1.34)


def unit(m,j,kind):
    if kind=='Engine':
        engine(m,j)
        delta=(-4.81,-.24,0)
    else:
        compressor(m,j%2)
        delta=(-1.81+(j//2)*3.15,-.04,0)
    m.vertices[:]=[(x+delta[0],y+delta[1],z) for x,y,z in m.vertices]


def wreckage(m,level):
    """Bent seams, truss fragments and machine pads along the three loom rows."""
    if not m.far:
        # Trails of masonry from the collapsed piers and the shattered east wall.
        for x,y in [(-13.73,-6.51),(-5.31,-6.72),(4.68,-7.03),(13.61,-6.94),
                    (-12.93,6.43),(-2.21,6.65),(13.29,1.96)]:
            for j in range(3):
                rubble(m,x+.18*j,y+.52*j,.78,.79,F,17,(EDGE,STONE,'brick_B26647','brick_7D4932'))
            beam(m,(x-.54,y-.33,.39),(x+1.01,y+1.44,.54),.123,PLANK)
    for i,x in enumerate(X):
        for side in (-1,1):
            u=x+side*2.49
            m.box(u,SHAFT_Y+.08,F,.54,3.14,.11,STONE)
            m.box(u,SHAFT_Y+.08,.35,.29,2.93,.071,IRON)
            if not m.far:
                for y in (SHAFT_Y-1.21,SHAFT_Y+1.29): m.rod((u,y,.415),(u,y,.58),.048,RUST)
        if level==2:
            # Fallen pieces follow the old northlights. An open web rests on
            # crooked steel at each end, leaving the impact bowls unobstructed.
            y=(-.94,5.51,.71)[i]
            def pt(t,z=0):
                return (x-3.86+7.71*t,y+(1.79,-1.84,2.53)[i]*t,.38+.53*t+z)
            for h in (0,.52): beam(m,pt(0,h),pt(1,h),.12,IRON)
            for j in range(8):
                beam(m,pt(j/8,.52*(j%2)),pt((j+1)/8,.52*(1-j%2)),.066,RUST)
            m.box(x+3.76,pt(1)[1],F,.58,.74,.64,BARE)
        if m.far: continue
        # Two torn folds per piece, with a raised standing seam.
        for j in range(3):
            u=x-3.35+j*.86
            y=(5.16 if i==0 else 6.4 if i==1 else -1.81)+.35*sin(i+j)
            h=.31+.37*abs(sin(4*i+j))
            edges=[(u,y,.28),(u+.72,y+.24,h),(u+1.47,y+.19,h+.11),(u+2.27,y+.74,.28)]
            for a,b in zip(edges,edges[1:]):
                m.poly([a,b,(b[0],b[1]+.78,b[2]+.1),(a[0],a[1]+.78,a[2]+.1)],TILE[i+j])
                beam(m,a,b,.042,RUST)
            if m.near:
                for k in range(6):
                    v=u+.26*k
                    m.poly([(v,y,.27),(v+.18,y-.08,.26),(v+.14,y-.31,.29)],GLASS[k%4])


def seized_looms(m):
    for i,x in enumerate(X):
        y=(-1.28,-1.59,-.16)[i]
        start=len(m.vertices)
        # Three cast bases survive the collapse. Their upper frames fail
        # progressively toward the open eastern end of the hall.
        for side in (-1,1):
            u=x+side*2.46
            m.box(u,y,F,.33,2.61,.24,JADE)
            m.box(u,y,.48,.26,2.21,.85,PAINT,.07)
            beam(m,(u,y,1.21),(u+.28*i,y+.1,3.43-i*.84),.131,JADE)
            m.post((u-.26,y-.56,1.21),(u+.26,y-.56,1.21),.144,STEEL)
            if m.near: pulley(m,u+.21*side,y-.56,1.21,.612 if i!=2 else .41)
            else: m.post((u-.14,y-.56,1.21),(u+.14,y-.56,1.21),.55,IRON)
        beam(m,(x-2.46,y,.96),(x+2.46,y,.96),.21,IRON)
        m.post((x-2.47,y-.73,1.32),(x+2.47,y-.73,1.32-i*.16),.307,PAINT,sides=12)
        beam(m,(x-2.46+.28*i,y+.1,3.43-i*.84),(x+2.46+.28*i,y+.1,3.43-i*.84),.148,JADE)
        if not m.far:
            for j in range(24):
                u=x-2.19+j*.191
                if (i+j)%7 in (2,3): continue
                beam(m,(u,y-.29,1.31),(u+.13*i,y+.12,2.94-i*.77+.41*sin(j)),.023,STEEL)
            for side in (-1,1):
                u=x+side*2.46
                beam(m,(u,y-.97,.54),(u+.28*i,y+.1,3.39-i*.84),.077,IRON)
                m.box(u,y-.99,.46,.39,.25,.62,IRON)
                m.box(u,y-.99,.99,.34,.32,.12,STEEL)
            for h in (1.46,2.61-i*.65):
                beam(m,(x-2.42,y,h),(x+2.42,y,h-.18*i),.105,PLANK)
        if i==2:
            # The last frame was crushed flat under the east span.
            for k in range(start,len(m.vertices)):
                u,v,z=m.vertices[k]
                m.vertices[k]=(u,v+.47*(z-F),F+(z-F)*(.53+.081*(x-u)))
        turn(m,start,x,y,(-.11,.14,-.39)[i])


def damaged_roof(m):
    # West pitch and the central pitch that has folded down into the aisle.
    def west(x,y): return 5.48+(x+14.5)*.465
    def fallen(x,y): return 5.34-(x+4.6)*.48
    for i in range(10):
        a=-14.5+.774*i
        y=-.13-(i%4)*.62
        m.slab(a,a+.77,y,8.18,west,.12,TILE[i%6])
        if not m.far:
            beam(m,(a,y,west(a,y)),(a,8.18,west(a,8.18)),.049,RUST)
            beam(m,(a,y,west(a,y)),(a+.77,y,west(a+.77,y)),.077,IRON)
            if i%3!=0:
                tip=west(a,y)-.25-.32*sin(i)
                m.poly([(a,y,west(a,y)),(a,y-.49,tip),(a+.68,y-.81,tip-.17),
                        (a+.77,y,west(a+.77,y))],TILE[i%6])
    for y in (0,7.76):
        beam(m,(-14.5,y,5.36),(-6.76,y,8.94),.19,IRON)
        beam(m,(-6.76,y,8.94),(-4.83,y,5.34),.14,IRON)
        beam(m,(-6.76,y,8.94),(-6.76,y,5.34),.12,RUST)
        if not m.far:
            beam(m,(-12.3,y,5.36),(-10.1,y,7.38),.085,RUST)
            beam(m,(-10.1,y,7.38),(-8.46,y,5.36),.085,IRON)
    for i in range(12):
        y=i*.66
        beam(m,(-6.76,y,9.03),(-4.83,y,5.39),.079,RUST)
        if not m.far:
            for k in range(3):
                def pt(t,h):
                    f=(k+1-h)/3
                    return (-6.76+1.93*f,y+.66*t,9.03-3.64*f)
                lights(m,pt,124+3*i+k)
    for t in (0,.333,.666,1):
        m.box(-6.76+1.93*t,3.92,8.97-3.64*t,.13,8.28,.13,IRON)
    for i in range(7):
        y=1+i*.94
        end=3.54-i*.34+.39*sin(i*4)
        for a,b in ([(-4.6,-3.14),(-.31,end)] if i in (2,3) else [(-4.6,end)]):
            m.slab(a,b,y,y+.93,fallen,.14,TILE[i%6])
            if not m.far:
                for k in (1,2,3):
                    t=y+k*.22
                    beam(m,(a,t,fallen(a,t)),(b,t,fallen(b,t)),.039,TILE[(i+k)%6])
        beam(m,(-4.6,y,5.34),(end,y,fallen(end,y)),.061,IRON)
        if not m.far:
            beam(m,(end,y,fallen(end,y)),(end+.71,y+.28,fallen(end,y)-.81),.11,IRON)
            if i in (0,4,6):
                beam(m,(end,y,fallen(end,y)),(end+1.48,y+.48,.33),.14,PLANK)
    if not m.far:
        for y in (1.3,4.1,7.6):
            beam(m,(-14.55,y,5.42),(-6.79,y,8.94),.103,PLANK)
        for u in (-12.3,-10.2,-8.61):
            m.box(u,3.32,west(u,0)-.24,.13,9.54,.131,PLANK)


def parts():
    for label,count,draw in [('Loom',3,loom),('Fabric',4,fabric),('Bales',4,bales),
                             ('Drive',8,drive),('Reel',4,electrical),('Switch',2,switchgear),
                             ('Spares',3,spares),('Crates',2,supplies),
                             ('Engine',2,partial(unit,kind='Engine')),
                             ('Compressor',4,partial(unit,kind='Compressor'))]:
        for j in range(count):
            yield (label+str(j+1),(0,0,0),partial(draw,j=j))


if __name__ == '__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    weather_mill(out)
    growth=factory_growth.textile_mill(0)
    fixed=[(name,(0,0,0),partial(northlight,bay=i))
           for i,name in enumerate(('WestPitch','CentrePitch','EastPitch'))]
    fixed.append(('Services',(0,0,0),services))
    export(root,out,'ruined_textile_mill','TextileMill','Shell',shell,(15,9,9.4),
           wood=True,lamps=False,tint_all=True,parts=fixed+list(parts()),growth=growth,
           surfaces=MillFinish(shell,fixed,growth))
