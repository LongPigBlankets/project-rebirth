"""South-facing ten-storey ruins. Build ruined_tower or ruined_garden_tower."""
from math import sin, cos, pi
from random import Random
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from factory_ruins import F, blast_group, broken, paving
from ruined_houses import beam, rubble, turn
from ruined_apartment import BASE, DARK, WOOD, debris, household
from tower_finish import (TowerFinish, weather_tower, SLAB, TRIM, IRON, RUST, FELT,
                          PANEL, BLOCK, SCREEN, PANES, GLASS, DUST)
from tower_detail import block_pile, fracture, jagged, spall, foot_frame, cage
from ruin_growth import creeper, trail, meadow, thicket, sapling

WEST, EAST, FRONT, REAR = -10.05, 10.05, -4.02, 6.04
COPING='DACDB6'


def pane(m,x,y,z,w,h,n,seed):
    """Broken, smoked glazing, looking south. The far mesh keeps the dark reveals."""
    rng=Random(seed)
    m.box(x,y,z,w,.12,h,DARK)
    if m.far:
        for j in range(1,n):
            a=x-w*.5+j*w/n
            m.poly([(a+dx,y-.073,z+t) for dx,t in [(-.05,0),(.05,0),(.05,h),(-.05,h)]],SLAB)
        m.poly([(x+dx,y-.078,z+t) for dx,t in [(-w/2,0),(w/2,0),(w/2,.088),(-w/2,.088)]],TRIM)
        return
    if m.near:
        # Deep returns and a weathered steel head flashing.
        for side in (-1,1):
            a=x+side*(w/2+.042)
            m.box(a,y-.067,z-.04,.092,.238,h+.115,SLAB,.014)
            if z>1.4:
                m.poly([(a-.055,y+.01,z),(a+.048,y+.01,z),(a+.023,y+.01,z-.37)],'655546')
        m.box(x,y-.086,z+h,w+.22,.25,.079,TRIM,.016)
        m.box(x,y-.187,z+h-.032,w+.11,.048,.036,IRON)
    for j in range(n):
        a=x-w/2+w*j/n
        b=a+w/n
        if rng.random()>.34:
            m.box((a+b)/2,y-.066,z+.03,b-a-.048,.031,h-.06,rng.choice(PANES))
        elif m.near:
            if rng.random()>.23:
                pts=[(a,y-.077,z),(b,y-.077,z)]
                for t in (1,.75,.61,.39,.19,0):
                    dz=h*(rng.uniform(.02,.17)+t**4*rng.uniform(.07,.4))
                    pts.append((a+t*(b-a),y-.077,z+dz))
                m.poly(pts,'85948E')
                if j%2:
                    m.poly([(a,y-.078,z+h),(a,y-.078,z+.63*h),(a+.57*(b-a),y-.078,z+h)],GLASS)
        m.box(a,y-.1,z,.052,.07,h,IRON)
    m.box(x+w/2,y-.1,z,.052,.07,h,IRON)
    if m.near:
        for dz in (0,h*.76,h): m.box(x,y-.107,z+dz,w,.077,.055,IRON)
        m.box(x,y-.09,z-.06,w+.17,.29,.075,TRIM)


def rail(m,x,y,z,w,seed,glass=False,broken_end=False):
    n=round(w/1.23)
    for i in range(n):
        u=x-w/2+w*(i+.5)/n
        if broken_end and i in (n-1,n-2): continue
        if glass:
            c=('7E958A','697F77','819489','66847D')[(i+seed)%4]
            state=(i*11+seed*3+seed*i)%13
            if state in (2,7,9):
                # Remnants of laminated glass still held in the base shoe.
                a,b=u-w/n*.47,u+w/n*.47
                m.poly([(a,y,z+.09),(b,y,z+.09),(b,y,z+.71),(u+.17,y,z+.33),
                        (u+.02,y,z+.48),(a+.13,y,z+.18),(a,y,z+.32)],c)
            elif state!=4:
                m.box(u,y,z+.09,w/n-.045,.066,.81,c)
                if m.near and state in (3,6):
                    for s in (-1,1):
                        beam(m,(u,y-.042,z+.52),(u+.32*s,y-.042,z+.78),.012,TRIM)
                    beam(m,(u,y-.042,z+.52),(u-.11,y-.042,z+.11),.012,TRIM)
        if not m.far:
            m.box(u-w/n*.5,y,z,.051,.083,1.06,RUST if (seed+i)%4 else IRON)
            if not glass and m.near:
                for j in range(1,6): m.box(u+w/n*(j/6-.5),y,z,.023,.025,1,IRON)
    if broken_end:
        beam(m,(x+w*.5-2*w/n,y,z+1),(x+w*.5,y-.23,z+.42),.054,RUST)
        x-=w/n
        w*=1-2/n
    for h in (.065,1.01): m.box(x,y,z+h,w,.084,.053,IRON)
    m.box(x+w/2,y,z,.069,.076,1.07,RUST)


def west(m,k,torn):
    z=BASE+3*k
    m.box(-6.03,1,z-.21,8.1,10.35,.21,SLAB)
    m.box(-6.03,FRONT,z,8.06,.31,2.79,PANEL)
    for i,x in enumerate((-8.04,-4.02)):
        pane(m,x,-4.21,z+.09,3.61,2.44,4,55*k+i)
    if k:
        m.box(-6.03,-5.01,z-.21,8.1,1.83,.23,TRIM)
        rail(m,-6.03,-5.86,z,7.95,k,True,torn)
        if m.near:
            m.box(-6.03,-5.933,z-.186,8.06,.064,.061,IRON)
            for u in (-9.73,-6.04,-2.34):
                beam(m,(u,-4.26,z-.62),(u,-5.56,z-.21),.069,IRON)
            spall(m,-6.01+2.89*sin(3.8*k),-5.943,z-.084,.89,.21,k)
        for x in (-9.98,-2.08):
            m.box(x,-5,z,.081,1.76,.91,'637E77')
            m.box(x,-5,z+.95,.074,1.82,.067,IRON)
        if not m.far:
            for i in range(8):
                x=-9.62+i*1.05
                m.poly([(x,-5.933,z),(x+.017,-5.933,z-.09-.1*cos(i+k)**2),(x+.07,-5.933,z)],RUST)
    m.box(WEST,1,z,.28,10.13,2.79,PANEL)
    m.box(-6,REAR,z,8,.28,2.79,PANEL)
    for i in range(3):
        for x,y,w,angle in [(WEST-.16,-2.31+3.24*i,2.2,-pi/2),(-8.71+i*2.63,REAR+.159,1.82,pi)]:
            start=len(m.vertices)
            pane(m,x,y,z+.66,w,1.67,2,i+17*k)
            turn(m,start,x,y,angle)
    if torn:
        spall(m,-2.35,-4.187,z+1.51,.65,1.84,1)
        rubble(m,-3.87,-5.19,1.45,.51,z+.02,13,DUST)


def core(m,k,heavy,garden):
    z=BASE+k*3
    # Orange rain screen surrounds the glazed lift lobby. Two opposing flights
    # behind it become visible through the missing east wall.
    if heavy and k:
        m.box(0,-4.68,z-.21,4.1,.81,.21,SLAB)
        m.box(-1.57,-2.21,z-.21,.92,4.22,.21,SLAB)
        m.box(0,3.04,z-.21,4.1,6.31,.21,SLAB)
    else:
        m.box(0,.59,z-.21,4.1,11.3,.21,SLAB)
    m.box(0,REAR,z,4.11,.28,2.79,SCREEN)
    m.box(-1.94,.55,z,.22,11,2.79,SCREEN if garden and k>=6 else PANEL)
    if k:
        m.box(0,-4.94,z,4.12,.27,2.79,DARK)
        if not m.far:
            m.box(0,-5.246,z-.194,4.18,.055,.046,IRON)
            if heavy and k in (3,6): spall(m,-1.53,-5.261,z+1.66,.87,1.65,43+k)
        pane(m,.4,-5.12,z-.16,2.6,2.98,3,137+k)
        for x,w in [(-1.5,1.21),(1.9,.38)]:
            m.box(x,-5.14,z-.2,w,.18,2.99,SCREEN)
            if m.near:
                m.box(x,-5.241,z+1.32,w,.022,.032,'783F2B')
                for i in range(3):
                    a=x+w*(.26*i-.26)
                    m.poly([(a,-5.242,z+2.75),(a+.026,-5.242,z+1.7+.83*sin(k+i)),(a+.08,-5.242,z+2.75)],RUST)
    if not heavy:
        m.box(1.95,.55,z,.23,11,2.79,SLAB)
        return
    # Torn wall return, a surviving stairwell window and exposed bars.
    m.box(1.86,3.1,z,.29,5.9,2.79,PANEL)
    m.box(2.04,3.88,z+.63,.09,2.13,1.73,GLASS)
    m.box(2.06,3.88,z+.63,.14,.076,1.73,IRON)
    m.box(2.05,.2,z,.24,.41,2.79,SLAB)
    if m.near:
        for u in range(4):
            a=-4.24+.29*u
            dz=.12*sin(k+u)
            beam(m,(1.78,a,z-.07),(2.41,a+.12,z-.39+dz),.03,RUST)
        beam(m,(2.41,-4.11,z-.39),(2.41,-3.22,z-.37),.022,IRON)
    if not m.far:
        m.box(2.08,3.88,z+.52,.31,2.44,.12,TRIM)
        for j in range(4):
            y=.32+.42*j
            m.poly([(2.016,y,z+2.79),(2.016,y+.07,z+1.24+.81*sin(j+k)),(2.016,y+.17,z+2.79)],'956947')
    m.box(.6,-.54,z+1.3,2.88,1.13,.2,SLAB)
    if not m.far:
        for a in (-.99,-.56,-.11):
            m.box(2.01,a,z+1.5,.054,.054,1,IRON)
        beam(m,(2.01,-1.1,z+2.48),(2.01,-.045,z+2.48),.049,IRON)
        m.box(2.01,2.68,z,.113,.116,3,RUST)
        if m.near:
            for dz in (.41,2.42):
                m.box(2.045,2.68,z+dz,.171,.163,.073,IRON)
            beam(m,(2.04,3.05,z+2.35),(2.04,4.82,z+2.35),.047,IRON)
    for i,sign in enumerate((1,-1)):
        x=1.35-i*1.49
        y=-2.7-sign*1.6
        low=z+i*1.5
        m.slab(x-.65,x+.65,-4.3,-1.1,lambda u,v:low+(v-y)*sign*1.5/3.2,.18,SLAB)
        if m.near:
            for j in range(9):
                m.box(x,y+sign*(j+.5)*3.2/9,low+j/6-.09,1.3,.36,.25,TRIM)
        if not m.far:
            for j in range(0,9,2):
                m.box(x+.63,y+sign*j*3.2/9,low+j/6,.052,.05,1,IRON)
        beam(m,(x+.63,y,low+.97),(x+.63,y+sign*3.2,low+2.47),.044,RUST)


def east(m,k):
    z=BASE+3*k
    # The corner is missing on floors 8–10. Keep deep rooms behind the torn edge.
    exposed=k>=7
    front=-4.17 if k<8 else (-2.98 if k==8 else -2.27)
    m.box(6.08,(front+6.18)/2,z-.21,8.11,6.18-front,.21,SLAB)
    m.box(6.08,REAR,z,8.09,.28,2.79,PANEL)
    for i in range(3):
        start=len(m.vertices)
        pane(m,3.28+2.75*i,6.204,z+.66,1.72,1.61,2,102+k*7+i)
        turn(m,start,3.28+2.75*i,6.204,pi)
    start=(1.47 if k==7 else 2.41) if exposed else -4.15
    m.box(EAST,(start+6.12)/2,z,.3,6.12-start,2.79,PANEL)
    for i,y in enumerate((-2.51,.86,4.35)):
        if y<start: continue
        a=len(m.vertices)
        pane(m,10.23,y,z+.68,2.12,1.68,2,k*5+i)
        turn(m,a,10.23,y,pi/2)
    if not exposed:
        m.box(6.09,FRONT,z,8.09,.31,2.79,PANEL)
        for i,x in enumerate((4.05,8.06)):
            pane(m,x,-4.21,z+.49,2.87,1.99,3,717+2*k+i)
        if not m.far:
            for x in (2.27,6.07,9.89): m.box(x,-4.23,z,.29,.19,2.81,COPING)
            for j in range(14):
                x=2.39+j*.55
                t=z+.39
                m.poly([(x,-4.183,t),(x+.071,-4.184,t-.18-.34*sin(j+k)**2),
                        (x+.21,-4.183,t)],'927D63')
            m.box(6.08,-4.18,z-.21,8.11,.19,.18,'AC9F8A')
            if m.near:
                m.box(6.08,-4.28,z-.216,8.12,.061,.049,'564E46')
                m.box(10.27,2.43,z,.089,.103,3,IRON)
                m.box(10.27,2.43,z+.31,.138,.159,.094,RUST)
            spall(m,6.21 if k%3 else 9.87,-4.327,z+1.38,.48,1.32,k*11)
        return
    m.box(6.01,2.38,z,8.04,.21,2.79,('A59573','A7AA96','C9B9A4')[k-7])
    m.box(3.21,2.23,z,1.13,.12,2.26,DARK)
    if m.near:
        # Interior joinery, a partly detached radiator and torn service runs.
        for u in (2.62,3.8): m.box(u,2.13,z,.082,.13,2.32,WOOD)
        m.box(3.21,2.13,z+2.27,1.28,.13,.093,WOOD)
        m.box(4.65,2.09,z,.091,.103,2.83,IRON)
        for dz in (.16,.56):
            beam(m,(4.65,2.09,z+dz),(6.2,2.09,z+dz-.08),.038,RUST)
        for j in range(9):
            m.box(5.07+j*.126,2.03,z+.16-.009*j,.102,.16,.64,TRIM,.023)
        for j in range(6):
            u=4.92+j*.8
            beam(m,(u,2.1,z+.01),(u+.24,.41,z+.022),.018,'5B534B')
    m.box(4.31,.81,z,.21,3.03,2.79,BLOCK)
    fracture(m,2.05,front+.13,z,2.61 if k==7 else 1.36,2.66,k)
    fracture(m,9.99,2.41,z,2.41 if k==9 else 3.81,2.7,k,True)
    if not m.far:
        m.box(6.04,2.24,z,7.87,.09,.127,SLAB)
        m.box(4.35,-.72,z,.43,.49,2.79,SLAB,.04)
        if k>7: cage(m,9.74,front+.25,z,.82+.34*(k-8),25+k)
    if k>7:
        jagged(m,2.03,10.1,front,z,k)
    rubble(m,6.04,front+.44,3.79,.43,z,36,DUST)
    if k==9:
        m.box(7.72,.66,z,1.81,2.46,.32,WOOD)
        m.box(7.72,.66,z+.32,1.74,2.36,.18,'9A8976',.077)
        m.box(7.74,1.49,z+.51,1.26,.43,.12,COPING,.04)


def porch(m,shell=False):
    for i in range(4):
        m.box(0,-6.67+i*.38,F,3.75,.38,.16*(i+1),SLAB)
    if not shell: m.box(0,-5.02,F,3.8,.67,.64,SLAB)
    for s in (-1,1):
        m.box(s*1.97,-5.52,BASE,.32,1.53,2.65,SCREEN)
    m.box(0,-5.55,BASE+2.65,4.49,1.95,.27,TRIM)
    if not m.far:
        m.box(0,-5.55,BASE+2.92,4.52,1.96,.052,FELT)
        m.box(0,-6.54,BASE+2.77,4.51,.064,.09,IRON)
        for s in (-1,1):
            m.box(s*2.13,-6.28,BASE,.126,.11,2.7,IRON)
            m.box(s*2.13,-6.28,BASE+.18,.167,.147,.119,RUST)
        for i in range(4):
            m.box(0,-6.848+i*.38,F+.16*(i+1)-.042,3.67,.046,.046,'615C52')
    if shell:
        for i in range(9): m.box(0,-4.86+i*.39,F,2.47,.39,.64+i*.17,SLAB)
        for s in (-1,1): broken(m,(s*1.41,-4.83),(s*1.41,-1.25),2.24,SLAB,s)
    else:
        pane(m,0,-5.1,BASE,3.65,2.61,4,51)
        for s in (-1,1): m.box(s*.11,-5.27,BASE+.89,.063,.061,.45,COPING)


def terrace(m,z,ruined):
    # Permanent planters and the original tree belong to the garden. The wild
    # understory and vines are separate from this layer.
    rail(m,-6.07,-5.76,z,7.89,4,broken_end=ruined)
    a=len(m.vertices)
    rail(m,-9.91,.1,z,11.67,8,broken_end=ruined)
    turn(m,a,-9.91,.1,pi/2)
    rail(m,-6,5.98,z,8,6,broken_end=ruined)
    for x,y,w,d in [(-8.16,2.71,3.2,4.48),(-8.23,-2.92,2.9,3.21),(-3.61,3.52,2.72,3.91)]:
        m.box(x,y,z,w,d,.39,TRIM)
        m.box(x,y,z+.39,w-.19,d-.19,.049,'514634')
        if m.near:
            for s in (-1,1):
                m.box(x+s*(w-.1)*.5,y,z+.39,.156,d,.103,SLAB,.026)
                m.box(x,y+s*(d-.1)*.5,z+.39,w-.2,.156,.103,SLAB,.026)
    for j in range(11):
        x=-5.46+.65*sin(j*.72)
        m.box(x,-4.78+j*.92,z,1.29,.84,.064,('AC9B86','918372','C2B7A4')[j%3])
    i=len(m.vertices)
    for dx in (-.79,.79): m.box(-8+dx,-.26,z,.12,.52,.51,IRON)
    for j in range(4):
        m.box(-8,-.51+j*.17,z+.51,2.04,.14,.069,WOOD)
        m.box(-8,.09,z+.58+j*.16,2.04,.063,.135,WOOD)
    turn(m,i,-8,-.26,-.86 if ruined else .21)
    i=len(m.vertices)
    sapling(m,-7.87,2.86,z+.43,4.92 if ruined else 5.81,72)
    for j in range(9):
        a=j*2.4
        u,v=-7.75+1.41*cos(a),2.8+1.28*sin(a)
        h=z+(3.57 if ruined else 4.63)+.57*sin(j*4)
        if not m.far:
            beam(m,(-7.51,2.94,z+2.61),(u,v,h+.34),.059,'554633')
        thicket(m,u,v,h,1.52,1.31,42+j)
    if ruined:
        # Sheared roots leave the tree leaning across the terrace.
        for j in range(i,len(m.vertices)):
            x,y,h=m.vertices[j]
            t=h-z-.43
            m.vertices[j]=(x+.58*t,y-.37*t,h-.32*t)
        rubble(m,-4.72,-2.38,2.03,1.42,z+.08,43,DUST)


def crown(m,garden,heavy,left,top):
    z=BASE+3*left
    m.box(-6.02,.19,z-.21,8.11,12,.21,FELT)
    if garden:
        terrace(m,z,heavy)
        # A raised threshold and a glazed door from the lift lobby.
        m.box(-2.073,-2.21,z,.16,1.53,2.35,IRON)
        m.box(-2.17,-2.21,z+.18,.059,1.3,2.04,GLASS)
        m.box(-2.27,-2.21,z,.53,1.76,.106,SLAB)
        if m.near:
            m.box(-2.21,-2.61,z+.89,.053,.078,.45,TRIM)
            for v in (-3.67,1.36,4.71):
                m.box(-2.12,v,z,.091,.14,5.98,IRON)
    elif heavy:
        fracture(m,-10,-4,z,6.19,2.36,3)
        fracture(m,-9.95,5.71,z,8.46,2.23,3,True)
        rubble(m,-5.38,1.31,3.17,3.68,z,51,DUST)
    else:
        m.box(-6.04,-5.78,z,8.1,.22,.42,TRIM)
        m.box(-9.98,.11,z,.21,11.9,.45,TRIM)
        m.box(-6,6,z,8,.21,.45,TRIM)
        for x in (-7.75,-5.39):
            m.box(x,1.8,z,1.89,1.84,.65,SLAB)
            m.post((x,1.8,z+.65),(x,1.8,z+1.18),.78,IRON,end=DARK,sides=16)
            if not m.far:
                for j in range(7):
                    a=j*pi/7
                    beam(m,(x-.76*cos(a),1.8-.76*sin(a),z+1.2),(x+.76*cos(a),1.8+.76*sin(a),z+1.2),.024,TRIM)
    z=BASE+3*top
    m.box(0,.52,z-.21,4.09,11.36,.21,FELT)
    m.box(0,-5.12,z-.29,4.19,.27,.74,SCREEN)
    if heavy:
        fracture(m,-1.89,.14,z,3.81,2.37,5)
        fracture(m,-1.86,6,z,5.77,2.86,6,True)
        rubble(m,0,1,1.71,4.35,z,63,DUST)
        return
    m.box(.18,2.09,z,3.35,4.23,1.96,PANEL)
    m.box(.18,2.09,z+1.96,3.65,4.46,.21,SLAB)
    m.box(.19,-.07,z,1.28,.14,1.83,IRON)
    if not m.far:
        m.box(.18,2.09,z+2.17,3.74,4.52,.055,FELT)
        m.box(.18,-.13,z+1.93,3.69,.12,.1,IRON)
        m.box(-1.52,-.03,z,.135,.149,2.07,RUST)
        for j in range(3):
            m.box(.17,-.153,z+.25+.107*j,.93,.064,.042,SLAB)
        for u in (-.8,.8):
            m.box(u,2.13,z+2.22,.59,.64,.42,IRON)
            m.box(u,2.13,z+2.64,.74,.78,.086,TRIM)
        if m.near:
            for v in (1.04,2.33,3.62):
                m.box(.18,v,z+2.218,3.69,.041,.033,IRON)
            m.box(-1.52,-.24,z+.026,.137,.58,.102,IRON)
    for j in range(7): m.box(1.89,2.26,z+.41+j*.16,.11,2.82,.086,DARK)
    m.box(6.09,2.98,z-.21,8.11,6.4,.21,FELT)
    m.box(6.06,6.1,z,8.13,.23,.41,TRIM)
    m.box(10.04,3.04,z,.25,6.18,.42,TRIM)
    jagged(m,2,10.1,-.22,z,67)
    rubble(m,6.31,.33,3.55,.38,z,36,DUST)


def collapse(m,k,garden):
    # Ragged floor plates still keyed into the lift shaft. Tilted tips rest on
    # a broken column line. The plan retreats at each higher floor.
    z=BASE+3*k
    end=[10,9.04,7.61,6.19,4.18][k]-(.46 if garden else 0)
    y=[-3.75,-2.68,-1.1,1.23,2.41][k]
    m.box((end+2)/2,(6.02+y)/2,z-.19,end-2,6.02-y,.19,SLAB)
    fracture(m,2.04,5.94,z,end-2,2.91,17+k)
    m.box(2.35,4.26,z,.45,.45,2.85,SLAB)
    if k==4: cage(m,end-.61,y+.32,z,1.26,49)
    if k<4:
        m.box(end-.68,y+.32,z,.33,.41,2.81,TRIM)
        m.box((end+2)/2,y+.32,z+2.58,end-2,.37,.32,SLAB)
    if not k:
        fracture(m,9.92,5.83,z,5.6,2.31,61,True)
        fracture(m,2.18,-3.85,z,2.31,1.91,11)
        return
    # Split the cantilever at the front and continue the broken frame below it.
    d=2.47 if k<3 else 2.08
    x=2.08
    b=min(end+.86,10.18)
    tilt=(2.13 if k%2 else 1.71)/(b-x)
    def height(u,v): return z+.03-tilt*(u-x)+.23*(v-y)
    rng=Random(90+k+garden*30)
    for j in range(7):
        lo=x+(b-x)*j/7
        hi=lo+(b-x)/7
        cut=d+rng.uniform(-.46,.21)
        m.slab(lo,hi,y-cut,y,height,.27,TRIM if j%3 else SLAB)
        if not m.far:
            if j%2: beam(m,(lo,y-cut,height(lo,y-cut)),(lo-.23,y-cut-.3,height(lo,y-cut)-.6),.043,RUST)
            for i in range(3):
                u=rng.uniform(lo,hi)
                v=y-rng.uniform(.32,cut-.13)
                start=len(m.vertices)
                m.box(u,v,height(u,v)-.13,.41,.35,rng.uniform(.21,.63),rng.choice(DUST))
                turn(m,start,u,v,rng.uniform(0,pi))
    beam(m,(b-.22,y-d+.64,height(b-.22,y-d+.64)),(b-.97,y-d+.83,max(F,z-4.9)),.21,SLAB)
    beam(m,(b-.42,y+.42,z-.21),(b+.55,y-.31,z-2.92),.17,TRIM)
    beam(m,(x,y-d,z-.54),(b,y-d,height(b,y-d)-.14),.14,SLAB)
    for j in range(6 if not m.far else 2):
        u=x+(b-x)*(j+.5)/6
        v=y-d+.24+.26*sin(j)
        m.box(u,v,height(u,v),.54,.47,.41+.21*cos(j),DUST[(j+k)%5])
        if m.near: beam(m,(u,y-d,height(u,y-d)-.19),(u+.25,y-d-.51,height(u,y-d)-.56),.035,RUST)


def footings(m,garden):
    for i,(a,b,h) in enumerate([
        ((-10,-4),(-5.7,-4),1.37),((-4.17,-4),(-2,-4),.79),((2,-4),(4.23,-4),1.27),
        ((7.8,-4),(10,-4),.68),((-10,-4),(-10,5.98),1.79),((10,-4),(10,5.98),1.46),
        ((-10,6),(-3,6),1.48),((-1.7,6),(10,6),1.26),((-2,-1.6),(-2,5.89),2.32),
        ((2,.69),(2,5.88),1.68),((-2,2.19),(2,2.19),1.74),
        ((-9.9,3.58),(-5.8,3.58),.85),((4.72,4.18),(10,4.18),1.02)]):
        broken(m,a,b,h,SLAB if i in (8,9) else BLOCK,i+31*garden)
    if garden:
        for j in range(3):
            m.box(-8.34+j*1.45,4.84,F,1.31,1.22,.59,SLAB)
            m.box(-8.34+j*1.45,4.84,F+.59,1.13,1.06,.07,'554132')
    else:
        broken(m,(-7.01,1.59),(-2,1.59),1.28,BLOCK,22)
        broken(m,(5.62,-3.99),(5.62,-1.97),.95,PANEL,2)


def supplies(m,section,j,heavy):
    # West balcony crates, service bundles and the east kitchens stay removable.
    start=len(m.vertices)
    household(m,section,j,heavy)
    dx=dy=dz=0
    if section==0 and j<3: dy=-.19
    elif section==1: dx=-.65 if j<3 else .89
    elif section==2 and j<2:
        if heavy: dx,dy=.85,1.97
        else: dz=12
    for i in range(start,len(m.vertices)):
        x,y,z=m.vertices[i]
        m.vertices[i]=(x+dx,y+dy,z+dz)


def vegetation(garden,heavy,left,top):
    roof=BASE+3*left
    high=BASE+3*top
    def grow(m,w,seed,*pts):
        creeper(m,pts,w*.77,seed,(10.99,6.99))

    def vines(m):
        # Follow the outer balcony frame and both edges of the ceramic cladding.
        grow(m,1.03,32,*[(-9.83+.27*sin(i*1.5),-5.96,.36+(roof-.12)*i/left) for i in range(left+1)])
        grow(m,.72,51,*[(-1.66+.23*sin(i),-5.36,3.76+(high-3.53)*i/(top-1)) for i in range(top)])
        grow(m,.85 if garden else .58,45,*[(1.96+.22*cos(i*2),-5.36,3.73+(high-3.55)*i/(top-1)) for i in range(top)])
        grow(m,1,88,*[(-10.23,3.07+sin(i),.41+(roof-.31)*i/left) for i in range(left+1)])
        if not heavy:
            grow(m,1.13,26,*[(10.26,-3.68+.36*sin(i*1.61),.31+3.04*i) for i in range(8)])
            grow(m,.84,7,*[(10.28,3.12+sin(i),high+.23-2.94*i) for i in range(10)])
            grow(m,.81,59,(9.96,-4.35,21.82),(7.1,-4.37,21.61),(6,-4.36,20),(6.24,-4.33,15.41),(5.35,-4.36,12.4))
        else:
            grow(m,.86,18,(2.13,-.31,high),(2.17,-.11,19.37),(2.1,.66,16.9),(2.6,.84,12.82),(4,1.46,10.31))
            grow(m,.81,11,(2.02,-4.29,high),(2.06,-4.26,19.24),(2.13,-4.36,15.37),(2.1,-4.33,8.25))
    def ledges(m):
        for k in range(1,left+1):
            z=BASE+k*3+.19
            x=-6.64+1.7*sin(2.67*k)
            grow(m,.51+.16*cos(1.58*k),80+k,(x-1.34,-5.96,z),(x,-5.99,z+.17),(x+1.96,-5.96,z-.23),(x+2.13,-5.96,z-1.45))
        for j in range(13 if garden else 7):
            x=-9.74+j*(7.42/(12 if garden else 6))
            length=1.61+(5.1 if garden else 2.56)*(.5+.5*cos(j*1.46))
            path=[(x,-5.52,roof+.51),(x,-6,roof+.04),(x+.26*sin(j),-6,roof-length*.5),(x+.2,-6.01,roof-length)]
            grow(m,.57+.18*sin(j),j,*path)
            trail(m,path,.39,j)
        grow(m,.59,4,(-1.97,-6.56,3.65),(-.5,-6.54,3.75),(.76,-6.54,3.65),(1.86,-6.47,3.07))
        if not heavy:
            for k,y in [(7,-4.22),(8,-3.19),(9,-2.54),(10,-.6)]:
                z=BASE+k*3
                grow(m,.84,5+k,(9.7,y,z+.24),(8.96,y,z),(7.31,y-.11,z+.12),(7.13,y-.17,z-1.61))
            grow(m,.91,30,(9.97,2.26,high),(10.23,2.17,26.6),(10.23,1.77,23.2),(10.21,1.81,18.4))
        else:
            for j,y in enumerate([-2.68,-1.1,1.23,2.41]):
                z=BASE+3*(j+1)
                grow(m,.67,j+16,(2.26,y,z),(3.01,y-.07,z-.24),(4.32,y,z-.08),(4.46,y-.3,z-1.63))
        grow(m,.9,41,(.21,6.26,high),(1.29,6.32,high-3),(.62,6.31,high-6),(-.11,6.26,high-11))
    def tendrils(m):
        # Broken pockets of growth follow horizontal joints and penetrate rooms.
        for i in range(1,left,2):
            z=BASE+3*i
            x=-9.63+5.5*(.5+.5*cos(i*2.42))
            grow(m,.66,130+i,(x,-5.54,z+.11),(x+.38,-5.95,z+.08),
                 (x+1.32,-5.94,z+.01),(x+1.46,-5.95,z-.75-.42*sin(i)))
        if not heavy:
            for i in range(3):
                z=high-3*i
                y=[-.92,-2.86,-3.55][i]
                grow(m,.85,140+i,(4.47,y+.99,z+.11),(4.17,y,z),
                     (4.45,y-.14,z-.79),(4.11,y-.21,z-1.57))
        if heavy:
            # Spilling over the broken lips of the collapsed slabs.
            for i,y in enumerate([-2.68,-1.1,1.23,2.41]):
                d=2.47 if i==0 else 2.08
                z=BASE+3*(i+1)
                b=[9.9,8.47,7.05,5.04][i]-.46*garden
                lip=y-d-.14
                grow(m,.99,i+27,(2.17,lip,z-.32),((b+2)/2,lip,z-1.56),(b-.3,lip,z-2.46),(b-.48,lip,z-2.81))
                grow(m,.84,i+30,(b-.71,y+.36,z+.25),(b-.46,y-.01,z-.31),(b+.13,y-.24,z-1.66))
            grow(m,1.11,99,(1.87,3.17,high),(2.16,2.61,high-3),(2.14,1.66,high-5),(2.09,1.89,high-8))
        else:
            grow(m,.83,19,(9.93,-4.38,21.86),(9.76,-4.37,18.42),(9.62,-4.4,12.63),(10.13,-4.34,7.29),(9.61,-4.36,1.1))
            grow(m,.79,31,(5.97,-4.52,16.69),(6.24,-4.41,12.62),(5.91,-4.42,9.39),(6.39,-4.38,5.37))
            grow(m,.84,72,(2.26,-4.36,high),(2.39,-4.24,26.38),(2.34,-4.34,21.64),(3.78,-4.39,20.73))
            grow(m,1.08,25,(10.11,3.56,high),(10.12,2.21,high-.19),(10.21,2.31,high-4.6),(10.28,2.51,high-6.01))
        for i in range(4):
            x=-9.87+2.24*i
            grow(m,.61,91+i,(x,-5.29,roof+.32),(x,-6.02,roof-.13),(x+.38,-6.06,roof-2.37-i*.33))
    def bushes(m):
        if not garden: sapling(m,-7.25,3.99,roof,3.47,26)
        if heavy: sapling(m,4.66,2.57,BASE+9,4.31,32)
        else: sapling(m,6.24,3.71,high,2.59,79)
        spots=[(-8.97,-4.59,F,1.09),(7.47,-4.73,F,.88),(2.78,-5.83,F,.55),
               (-8.51,-3.48,roof+.41,1.17),(-3.37,4.37,roof+.42,.96),(-8.49,1.88,roof+.43,1.18)]
        if heavy:
            spots += [(6.24,-.51,4.3,1.41),(7.87,2.23,3.84,1.34),(-.24,2.1,high,1.09)]
        else:
            spots += [(9.36,2.07,high,.76),(6.06,-3.07,BASE+21,1.18),(8.31,-2.54,BASE+24,.87)]
        for i,(x,y,z,r) in enumerate(spots):
            thicket(m,x,y,z if garden or i not in (3,4,5) else roof,r,r*1.15,19+i)
    def grasses(m):
        for j,(x,y,z,a,b) in enumerate([
                (-8.8,-5.44,F,1,.64),(4.38,-5.77,F,1.14,.62),(-4.44,-5,F,.63,.91),
                (-8.21,-2.77,roof+.44*garden,1.37,1.61),(-3.64,3.56,roof+.44*garden,1.32,1.71),
                (-8.11,3.11,roof+.44*garden,1.38,1.91),(-4.12,-3.74,roof,1.63,1.41),
                (-6.17,-4.42,roof,1.74,1.04),(-4.37,.18,roof,1.46,1.91),
                (.08,-2.36,high,1.62,2.27),(-7.1,-.69,roof,1.51,1.32)]):
            meadow(m,x,y,z,a,b,.62 if garden else .46,21+j)
        if heavy:
            for i in range(3): meadow(m,5.34-i*.5,.23+i*1.33,BASE+3*(i+1),1.47,1.65,.61,15+i)
        else:
            for j,x in enumerate([3.53,5.76,8.12]): meadow(m,x,2.03+j*.59,high,1.41,1.7,.52,4+j)
    return [('Vines',vines),('Ledges',ledges),('Understory',bushes),('Meadow',grasses),('Tendrils',tendrils)]


def ground_cover(garden):
    """Wild grass follows the two different sets of impact rims."""
    def vines(m):
        for i,path in enumerate([
            [(-10.21,-3.53,.5),(-10.23,-1,1.17),(-10.21,3.16,.86),(-10.19,5.91,1.47)],
            [(-2.11,5.84,.46),(-2.16,2.28,1.94),(-2.27,-1.46,.92)],
            [(10.18,5.84,.55),(10.16,2.43,1.05),(10.18,.61,.71),(10.23,-3.89,.56)],
            [(-9.92,6.16,1.32),(-8.31,6.21,.62),(-4.63,6.21,.92)]]):
            creeper(m,path,.83,70+i,(10.99,6.99))
    def ledges(m):
        for i,(x,y) in enumerate([(-8.21,-4.31),(8.51,-4.26),(-6.02,6.16),(3.47,6.12)]):
            creeper(m,[(x-.91,y,.24),(x,y,.74),(x+1.16,y,.62),(x+1.59,y,.29)],.64,18+i,(10.99,6.99))
        for i,x in enumerate((-1.88,1.76)):
            path=[(x*.21,-6.58,3.82),(x,-6.61,3.68),(x+.18,-6.44,2.81),(x,-6.35,1.33)]
            creeper(m,path,.63,i+10,(10.99,6.99))
            trail(m,path,.49,i)
    def bushes(m):
        sapling(m,-7.1 if garden else -4.66,4.86,.82 if garden else F,3.95 if garden else 2.86,55)
        sapling(m,8.34,3.61,F,2.31,32)
        for i,(x,y) in enumerate([(-8.86,-2.46),(-3.07,-2.92),(2.92,-3.28),(8.92,-.71),(1.96,4.84),(-2,3.67)]):
            thicket(m,x,y,F,1.06,1.19,i)
    def grasses(m):
        for i,(x,y) in enumerate([(-8.79,-5.51),(-4.55,-4.35),(3.16,-5.09),(8.34,-5.39),(-1.72,4.64)]):
            meadow(m,x,y,F,1.23,.81,.75,21+i)
        beds=[(-8.55,2.07),(-8.46,-2.22),(-3.64,3.38),(-1.41,3.08),(.43,1.17),(1.02,4.47),
              (3.14,2.88),(6.28,3.58),(8.51,3.31),(8.91,-.41),(4.34,-3.53),(-3.48,-1.93),
              (-6.41,2.71),(2.65,-.78),(-8.51,4.61),(8.79,-2.36)]
        for i,(x,y) in enumerate(beds):
            if garden and i in (6,7,12,14): continue
            meadow(m,x,y,F,1.33 if abs(x)>8 else 1.83,1.26,.73+.15*sin(i),i+1)
    return [('Vines',vines),('Ledges',ledges),('Understory',bushes),('Meadow',grasses)]


def build(root,out,name,level):
    garden=name=='ruined_garden_tower'
    heavy=level==1
    left=(4 if garden else 6) if heavy else (6 if garden else 10)
    top=8 if heavy else 10
    parts=[]
    def add(label,fn,*args):
        parts.append((label,(0,0,0),lambda m:fn(m,*args)))
    def shell(m):
        if level==2: paving(m,0,.91,20.73,10.84,2)
        else: m.box(0,.91,0,20.6,10.74,BASE-.2,'605748')
        m.box(0,-5.56,0,4.56,2.76,F,SLAB)
        for side in (-1,1):
            for j in range(5):
                d=2.68-.21*(j==4)-.14*cos(j+side)
                x=side*(3.07+j*1.58)
                m.box(x,-4.16-d/2,0,1.563,d,F,('928671','867866','928570')[j%3])
                if not m.far:
                    rubble(m,x,-6.34,.64,.31,F,9,DUST)
                    m.poly([(x-.74,-5.73,F+.003),(x+.58,-6.36,F+.003),(x-.27,-5.92,F+.003)],'6E5A47')
        porch(m,level==2)
    if level==2:
        add('Footings',footings,garden)
        add('Frame',foot_frame,garden)
        holes=[(-5.91,.76,2.63,2),(5.56,.61,2.03,0)] if garden else [(-7.28,-.31,1.69,1),(5.65,.23,2.81,3)]
        add('Impacts',blast_group,holes)
        for i,point in enumerate([(-6.23,-4.99),(-2.99,-5.83),(6.1,-4.95)]):
            for j in range(3): add('Blocks%dPile%d'%(i,j+1),block_pile,point,i,j)
        heaps=[(-3.33,4.36,1.69,1.76),(7.57,4.3,1.89,1.93),(8.38,-3.01,1.68,1.24)]
        growth=ground_cover(garden)
    else:
        for k in range(left): add('West%d'%k,west,k,heavy and k==left-1)
        for k in range(top): add('Core%d'%k,core,k,heavy,garden)
        if heavy:
            for k in range(5): add('Fall%d'%k,collapse,k,garden)
        else:
            for k in range(10): add('East%d'%k,east,k)
        add('Roof',crown,garden,heavy,left,top)
        for i in range(3):
            for j in range(5): add('Bay%d%s%d'%(i,'A' if j<3 else 'B',j%3+1),supplies,i,j,heavy)
        heaps=[(8.86,-4.18,1.86,1.86)]
        if heavy:
            heaps += [(6.96,-.14,3.32,5.32),(4.66,-2.21,2.12,3.62),(8.63,3.36,2.11,2.47),
                      (8.09,-2.71,2.53,3.42),(6.76,3.31,2.16,5.41)]
        growth=vegetation(garden,heavy,left,top)
    for i,point in enumerate(heaps): add('Heap%d'%i,debris,*point,121+i+garden*22,DUST)
    export(root,out,name+('','_damaged','_foundation')[level],'Tower','Shell',shell,(11,7,36),
           growth=growth,wood=True,lamps=False,tint_all=True,parts=parts,
           surfaces=TowerFinish(shell,parts))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    weather_tower(out)
    for level in range(3): build(root,out,sys.argv[sys.argv.index('--kind')+1],level)
