"""Exposed concrete frame, sheared infill and removable precast blocks."""
from math import sin, cos, pi
from random import Random
from ruined_houses import beam, turn
from factory_ruins import F
from tower_finish import SLAB, TRIM, IRON, RUST, BLOCK, DUST


def cage(m,x,y,z,h,seed):
    """Spalled column head with a visible gap between steel and concrete."""
    rng=Random(seed)
    width=.51
    ring=[(-.5,-.41),(-.32,-.5),(.5,-.5),(.5,.34),(.26,.5),(-.5,.5)]
    m.solid([[(x+a*width,y+b*width,z+t) for a,b in ring] for t in (0,h*.66)]+
            [[(x+a*width*.94,y+b*width*.94,z+h*rng.uniform(.73,1.07)) for a,b in ring]],SLAB,DUST[1])
    if m.far: return
    for dx in (-.155,.155):
        for dy in (-.155,.155):
            a=(x+dx,y+dy,z+h*.65)
            b=(x+dx,y+dy,z+h+.39)
            beam(m,a,b,.033,RUST)
            if m.near:
                beam(m,b,(b[0]+rng.uniform(-.28,.33),b[1]+rng.uniform(-.18,.18),b[2]+rng.uniform(.15,.62)),.03,IRON)
    if m.near:
        for dz in (.075,.31):
            p=[(x+u*.18,y+v*.18,z+h+dz+.14*u*dz) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            for a,b in zip(p,p[1:]+p[:1]): beam(m,a,b,.022,RUST)


def block(m,x,y,z,w=.39,d=.19,c=SLAB):
    m.box(x,y,z,w,d,.19,c,.014)
    if m.near:
        for sign in (-1,1):
            m.box(x+sign*w*.22,y,z+.187,w*.29,d*.53,.006,'363631',.012)


def block_pile(m,point,i,j):
    x,y=point
    x+=(j-1)*.87
    start=len(m.vertices)
    # Pale sorted stock on dark timber runners reads separately from rubble.
    m.box(x,y,F,.817,.51,.119,'wood_785737')
    if m.near:
        for layer in range(2):
            for u in (-.2,.2):
                for v in (-.106,.106):
                    block(m,x+u,y+v,F+.119+.196*layer,c=TRIM)
        for side in (-1,1):
            m.box(x+side*.29,y,F+.002,.099,.559,.112,'wood_B79868')
            m.box(x+side*.198,y,F+.12,.036,.449,.406,IRON)
    else:
        m.box(x,y,F+.119,.79,.41,.39,TRIM)
    turn(m,start,x,y,.11*sin(i*7+j*5))


def fracture(m,x,y,z,w,height,seed,side=False):
    """Stepped block infill meets a torn cast pier at the high end."""
    start=len(m.vertices)
    n=max(2,round(w/(.4 if m.near else .8 if not m.far else 1.35)))
    for i in range(n):
        u=x+(i+.5)*w/n
        h=max(1,round(5*height*(.49+.32*cos((i+.5)*pi/n)+.12*sin(i*4+seed)+.07*cos(i*3))))*.2
        m.box(u,y,z,w/n,.26,h,BLOCK)
        if m.near and (i+seed)%3:
            first=len(m.vertices)
            block(m,u,y,z+h,w/n*.96,.245)
            turn(m,first,u,y,.19*sin(i*3+seed))
    if w>1.1: cage(m,x+.21,y,z,height*.65,seed)
    if side: turn(m,start,x,y,-pi*.5)


def spall(m,x,y,z,w,h,seed):
    """Irregular chip exposing coarse aggregate, ties and a branching split."""
    if m.far: return
    rng=Random(seed)
    outline=[]
    for i in range(14):
        t=2*pi*i/14
        r=rng.uniform(.23,.52)
        outline.append((r*cos(t)*w,r*sin(t)*h))
    for s,dy,c in [(1,0,SLAB),(.74,-.009,'514F47')]:
        m.poly([(x+a*s,y+dy,z+b*s) for a,b in outline],c)
    if m.near:
        for i in (-1,1):
            a=x+i*.076
            beam(m,(a,y-.019,z-h*.23),(a,y-.019,z+h*.24),.022,RUST)
        for i in (-1,0,1):
            beam(m,(x-.127,y-.023,z+h*.14*i),(x+.126,y-.023,z+h*.14*i+.021),.016,IRON)


def jagged(m,a,b,y,z,seed):
    """Continuous ripped edge with hanging bars instead of rectangular teeth."""
    rng=Random(seed)
    n=25 if m.near else 13 if not m.far else 6
    lip=[]
    for i in range(n+1):
        u=a+(b-a)*i/n
        v=y-.57+.22*sin(u*2+seed)+rng.uniform(-.3,.31)
        lip.append((u,v))
    outline=lip+[(b,y+.015),(a,y+.015)]
    m.solid([[(u,v,z+dz) for u,v in outline] for dz in (-.216,-.004)],SLAB,TRIM)
    if m.far: return
    for i,(u,v) in enumerate(lip[1:-1]):
        if i%3==1: continue
        end=(u+.09,v-.26,z-rng.uniform(.17,.59))
        beam(m,(u,v+.08,z-.11),end,.029,RUST)
        if m.near:
            beam(m,end,(u+.24,v-.36,end[2]-.29),.021,IRON)
            m.box(u,v,z-.22,.19,.14,.137,rng.choice(DUST),.043)


def foot_frame(m,garden):
    for i,(x,y) in enumerate([(-9.91,-3.87),(-2.03,5.83),(2.02,2.18),(9.91,5.84),(9.96,-3.86)]):
        cage(m,x,y,F,.74+.43*cos(i*2.67+garden)**2,i+22)
    # A fallen beam with the steel mat sticking out beyond the shear face.
    for i,(x,y,ang) in enumerate([(-5.36,4.44,.39),(7.42,3.82,-.56),(8.12,-2.99,.39)]):
        start=len(m.vertices)
        m.slab(x-1.36,x+1.16,y-.43,y+.42,lambda u,v:F+.88+(u-x)*.39,.32,SLAB)
        if not m.far:
            for j in range(4):
                v=y-.33+j*.21
                beam(m,(x+1,v,F+1.16),(x+1.76,v+.08,F+1.34+.11*sin(j)),.037,RUST)
        turn(m,start,x,y,ang)
