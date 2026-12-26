"""Five-storey walk-up, 22 x 12 metres, entrance south. tools/asset-build ruined_apartment.
The same structure without its breach, vines or broken glass is restored_apartment."""
from math import cos, sin, pi
from pathlib import Path
from random import Random
from shutil import copy
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from apartment_finish import ApartmentFinish, weather_walkup
from ruin_growth import creeper, meadow, sapling, thicket, trail
from ruined_houses import beam, rubble, turn, ivy
from factory_ruins import F, blast_group, brick_pile, broken, paving

WALL, BRICK = 'wall_E4DECF', 'wall_A9705A'
SLAB, TRIM, FRAME = '988C7C', 'BFB199', 'DDD4BE'
IRON, RUST, DARK, GREEN = '48453E', '894A2D', '292522', '607655'
TEAL, WOOD, FELT = '61928D', 'wood_976B47', '554F47'
BASE, FRONT, BACK, EDGE = .88, -3.83, 5.43, 10.27
REPAIRED = False
DUST = ('BDAB93','A15B3E','817767','6D5A48','B7805D',SLAB)


def steps(m):
    for i in range(4):
        m.box(0,-5.69+.35*i,F,2.68,.355,.16*(i+1),SLAB,.021)
        if m.near:
            z=F+.16*(i+1)
            m.box(0,-5.84+.35*i,z-.032,2.68,.063,.033,'726352')
            for j in range(3):
                u=.89*j-1.16+.14*cos(i*5+j)
                m.poly([(u,-5.82+.35*i,z+.004),(u+.031,-5.82+.35*i,z+.004),
                        (u+.18,-5.55+.35*i,z+.004)],DARK)
    m.box(0,-4.18,F,2.68,.58,.64,TRIM)


def entry(m,heavy):
    steps(m)
    m.box(0,FRONT,BASE,3.32,.36,2.88,WALL)
    m.box(0,-4.033,BASE,2.12,.11,2.29,DARK)
    for side in [-1,1]:
        m.box(side*.48,-4.104,BASE,.928,.087,2.17,GREEN)
        if m.far: continue
        m.box(side*.96,-4.15,BASE,.065,.06,2.23,IRON)
        m.box(side*.11,-4.19,BASE+.95,.068,.095,.245,IRON)
        for j in range(9):
            x=side*(.07+m.rng.random()*.81)
            z=BASE+m.rng.random()**2*2
            m.poly([(x,-4.156,z),(x+.068,-4.156,z+.03),(x,-4.156,z+.17)],RUST)
    m.box(0,-4.37,BASE+2.36,2.87,1.28,.16,SLAB)
    if not m.far:
        for s in [-1,1]:
            beam(m,(s*1.28,-4,BASE+1.81),(s*1.28,-4.89,BASE+2.38),.059,IRON)
    if m.near:
        for side in (-1,1):
            m.box(side*.48,-4.156,BASE+1.35,.38,.041,.56,IRON)
            m.box(side*.48,-4.18,BASE+1.4,.32,.024,.46,DARK)
            for j in range(3):
                m.box(side*.48,-4.2,BASE+1.48+j*.12,.32,.023,.02,RUST)
            m.box(side*1.13,-4.072,BASE,.19,.24,2.36,BRICK,.022)
        m.box(0,-4.39,BASE+2.52,2.96,1.32,.051,FELT,.02)
        m.box(0,-5.035,BASE+2.39,2.89,.05,.111,RUST)
    if heavy:
        rubble(m,-1.49,-4.59,.56,.36,F,20,DUST)


def opening(m,x,y,z,w,h,seed,door=False):
    """Recessed casements with stained sills and shards still held by putty."""
    rng=Random(seed)
    m.box(x,y,z,w+.23,.11,h+.16,'706050')
    m.box(x,y-.064,z+.062,w,.046,h,rng.choice(('191916','181819','242621','292621')))
    if m.far:
        # Three single-sided strips retain the casement pattern at map scale.
        for left,right,low,high in [(-.053,.053,.05,h+.06),(-w/2,w/2,h*.69,h*.69+.105),
                                    (-w/2-.1,w/2+.1,-.03,.087)]:
            m.poly([(x+u,y-.12,z+v) for u,v in
                    [(left,low),(right,low),(right,high),(left,high)]],FRAME)
        return
    m.box(x,y-.118,z-.045,w+.33,.34,.10,TRIM,.017)
    if m.near:
        # Weathered returns, a drip edge and a dark chase under the lintel.
        for side in (-1,1):
            m.box(x+side*(w*.5+.084),y-.077,z,.105,.195,h+.14,TRIM,.012)
            a=x+side*(w*.5+.11)
            if z>1.5:
                m.poly([(a-.044,y+.012,z),(a+.062,y+.012,z),
                        (a+.032,y+.012,z-.16-.47*rng.random())],'6E5539')
        m.box(x,y-.067,z+h+.095,w+.33,.24,.10,TRIM,.012)
        m.box(x,y-.168,z+h+.066,w+.09,.032,.039,DARK)
        m.box(x,y-.258,z+.046,w+.31,.083,.025,'786950')
    for dx in (-.5,0,.5):
        m.box(x+w*dx,y-.106,z+.04,.068,.076,h+.04,FRAME)
    for dh in (.056,h*.71,h+.053):
        m.box(x,y-.11,z+dh,w,.08,.057,FRAME)
    if door: m.box(x-w*.25,y-.09,z+.07,w*.443,.06,.56,SLAB)
    if REPAIRED:
        for sign in (-1,1):
            a,b=sorted((x+sign*.046,x+sign*(w/2-.036)))
            for lo,hi in ((.63 if door and sign<0 else .098,h*.69),(h*.734,h*1.01)):
                m.poly([(a,y-.1,z+lo),(b,y-.1,z+lo),(b,y-.1,z+hi),(a,y-.1,z+hi)],
                       ('56605F','6D898B')[(seed+sign)%2])
        return
    # Tilt some broken frames out over the street. The back elevation
    # has less clearance against the edge of the lot.
    if m.near and seed%9==2 and not door and y<0:
        a,b=x-w*.5,y-.162
        end=(x-.21,y-.54)
        for dh in (.088,h*.71):
            beam(m,(a,b,z+dh),(*end,z+dh),.064,FRAME)
        m.box(*end,z+.088,.06,.06,h*.71,FRAME)
    rng=Random(317+seed)
    for sign in [-1,1]:
        a=x+sign*.046
        b=x+sign*(w/2-.036)
        if rng.random()>.34:
            m.poly([(a,y-.1,z+h*.734),(b,y-.1,z+h*.734),(b,y-.1,z+h*1.01),
                    (a,y-.1,z+h*1.01)][::sign],rng.choice(('64635E','777973','56605F')))
        if door and sign==-1: continue
        lo=z+.098
        state=rng.random()
        if state<.21:
            m.poly([(a,y-.1,lo),(b,y-.1,lo),(b,y-.1,z+h*.69),
                    (a,y-.1,z+h*.69)][::sign],rng.choice(('56605F','6D898B')))
        elif state<.78 and m.near:
            # Ragged shards at one edge, with random missing panes.
            pts=[(a,y-.111,lo),(b,y-.111,lo)]
            for t in (1,.81,.69,.33,.26,0):
                rise=rng.uniform(.02,.14)+t**5*rng.uniform(.02,.46)
                pts.append((a+t*(b-a),y-.111,lo+h*rise))
            m.poly(pts[::sign],'888A7D')
            if state<.43:
                m.poly([(a,y-.11,z+h*.69),(a,y-.11,z+h*.43),
                        (a+.46*(b-a),y-.11,z+h*.69)][::sign],'777973')


def balcony(m,x,z,index,torn=False):
    y=FRONT-1.59
    m.box(x,y+.72,z-.17,3.22,1.5,.189,SLAB,.027)
    if m.near:
        for side in (-1,1):
            u=x+side*1.35
            beam(m,(u,FRONT-.2,z-.72),(u,y+.25,z-.16),.079,IRON)
            m.box(u,y+.72,z-.215,.091,1.46,.076,RUST)
            for j in range(5):
                m.box(x+side*1.55,y+.06+.32*j,z,.037,.039,.98,IRON)
            m.box(x+side*1.54,y+.69,z+.97,.092,1.45,.046,RUST)
    m.box(x,y-.025,z-.148,3.25,.086,.112,TRIM)
    for s in [-1,1]:
        m.box(x+s*1.51,y+.72,z,.067,1.45,.94,TEAL)
        m.box(x+s*1.51,y+.72,z+.92,.078,1.49,.068,IRON)
    if m.far:
        m.box(x,y,z,3.05,.09,.92,TEAL)
        return
    n=14 if m.near else 6
    for j in range(n):
        if torn and n*.32<j<n*.81: continue
        u=x-1.5+(j+.5)*3/n
        c=(TEAL,'75A09A','58847E','73968A')[(j*7+index)%4]
        m.box(u,y,z+.06,2.89/n,.067,.81,c)
        if m.near:
            m.box(u-1.47/n,y-.045,z,.034,.053,.972,IRON)
            m.poly([(u-.08,y-.037,z+.865),(u,y-.037,z+.43+.38*m.rng.random()),(u+.02,y-.037,z+.865)],RUST)
    for h in [.045,.938]:
        if torn:
            beam(m,(x-1.5,y,z+h),(x+.27,y-.36,z+h-.54),.063,RUST)
            beam(m,(x+1.5,y,z+h),(x+.61,y-.21,z+h-.3),.053,IRON)
        else: m.box(x,y,z+h,3.12,.092,.064,IRON)


def spall(m,x,y,z,w,h,seed):
    """Local losses of plaster and branching cracks, facing the street."""
    if m.far or REPAIRED: return
    rng=Random(seed)
    for i in range(9 if m.near else 4):
        dx=rng.uniform(-.4,.4)*w
        dz=rng.uniform(-.3,.3)*h
        m.box(x+dx,y-.0009*i,z+dz,w*rng.uniform(.13,.33),.032,h*rng.uniform(.11,.38),BRICK)
    if m.near:
        a=x
        for i in range(6):
            b=a+rng.uniform(-.22,.18)
            u=z+i*.167
            m.poly([(a,y-.018,u),(a+.03,y-.018,u),(b+.019,y-.018,u+.18),(b,y-.018,u+.18)],'5B4942')
            a=b


def frontage(m,k,heavy):
    z=BASE+3*k
    # The stairwell is open above the entrance after the collapse.
    if not heavy and k:
        m.box(0,FRONT,z,3.28,.32,2.81,WALL)
        opening(m,0,FRONT-.188,z+.19,1.55,2.36,k)
    for side in [-1,1]:
        if side>0 and heavy: continue
        edge=4.54 if side>0 and k>=3 and not REPAIRED else EDGE
        m.box(side*(1.64+edge)/2,FRONT,z,edge-1.64,.32,2.81,WALL)
        spall(m,side*(edge-.48),-4.005,z+.62,.81,1.21,47*k+side)
        if (side+k)%3 and edge>5:
            spall(m,side*4.54,-4.007,z+1.24,.8,1.69,93*k+side)
        for i,u in enumerate([2.99,5.81,8.78]):
            if u>edge: continue
            door=i==1 and k>0
            opening(m,u*side,FRONT-.187,z+(.04 if door else .78),
                    1.94 if i==1 else 1.54,2.31 if door else 1.54,57*k+14*side+i,door)
            if door: balcony(m,u*side,z,k,not REPAIRED and ((side==1 and k==2) or (heavy and k==4)))
        if not m.far:
            # Streaks under fractured concrete and failed lintels.
            rng=Random(177*k+side)
            for j in range(6):
                u=side*(edge-.21-rng.random()*.94)
                top=z+2.81
                m.poly([(u,-3.997,top),(u+.066,-3.997,top-rng.uniform(.18,1.1)),
                        (u+.11,-3.997,top)],rng.choice(['9E846D','A4917B','AC9380']))
            m.box(side*(edge-.09),FRONT-.168,z,.072,.048,2.81,'867968')
            if not k:
                for x in (3.45,8.35):
                    m.box(x*side,FRONT-.206,.34,1.08,.12,.31,IRON)
                    for dx in [-.34,0,.34]:
                        m.box(x*side+dx,FRONT-.28,.34,.06,.05,.32,SLAB)


def walls(m,k,heavy):
    z=BASE+3*k
    end=[9.4,7.32,5.23,1.74,-1.61][k] if heavy else EDGE
    m.box((end-EDGE)/2,BACK,z,end+EDGE,.32,2.81,WALL)
    for j in range(7):
        x=-8.82+j*2.94
        if x+.8>end: break
        start=len(m.vertices)
        opening(m,x,BACK-.19,z+.73,1.65,1.53,13*k+j)
        turn(m,start,x,BACK,pi)
    for s in [-1,1]:
        if heavy and s==1: continue
        front=1.43 if s==1 and k>=3 and not REPAIRED else FRONT+.16
        length=BACK-.16-front
        x=s*(EDGE-.16)
        m.box(x,front+length/2,z,.32,length,2.81,WALL)
        if not m.far:
            m.box(x+s*.167,2.02,z,.044,.052,2.81,SLAB)
            if front<0:
                start=len(m.vertices)
                opening(m,x,-1.47-.19,z+.75,1.27,1.48,87*k+s)
                turn(m,start,x,-1.47,s*pi/2)
            m.box(x+s*.226,4.92,z,.107,.119,3.0,IRON)
            m.box(x+s*.226,4.92,z+.52,.16,.175,.09,RUST)
    if (heavy or k>=3) and not REPAIRED:
        # Domestic partitions close the back of the exposed rooms.
        start=-1.64 if heavy else 4.42
        if heavy and k==4:
            m.box(start,.76,z,.28,8.96,2.81,WALL)
            return
        m.box((start+end)*.5,1.52,z,end-start,.25,2.81,('A2917B','A19576','81968E','82938C','B69C81')[k])
        m.box(start,-1.16,z,.27,5.34,2.81,WALL)
        if not m.far:
            spall(m,end-.68,1.38,z+1.43,1.02,1.84,k+19)
            m.box((start+end)/2,1.369,z,end-start,.072,.16,WOOD)
            for j in range(8):
                x=end-.13-m.rng.random()*.27
                m.box(x,1.33,z+j*.338,.36,.17,.32,BRICK)


def floorplate(m,k,heavy):
    """Continuous slab with a scabbed, irregular fracture at the unsupported edge."""
    z=BASE+k*3
    roof=k==5
    a,b=-EDGE-.026,BACK+.18
    y=FRONT-.18
    if heavy:
        end=[EDGE,8.85,6.95,4.96,1.62,-1.63][k]
        corner=[EDGE,1.64,1.38,-1.5,-1.69,-2.29][k]
    else:
        end=EDGE+.026
        corner=end if REPAIRED else [end,end,end,9.84,6.44,4.29][k]
    plan=[(a,y)]
    if corner==end:
        plan.append((end,y))
    else:
        # Trace a broken edge from the front corner down the exposed room,
        # then along the opening to the surviving return wall.
        rng=Random(701+k)
        plan.append((corner,y))
        if heavy and k in (1,2):
            # Leave a real void over the two stair flights.
            plan.extend([(corner,-2.54),(-1.26,-2.54),(-1.26,-.08),(corner,-.08)])
        else:
            for j in range(1,17):
                plan.append((corner+rng.uniform(-.23,.28),y+j*.255))
        for j in range(1,23):
            t=j/22
            # Leave a sill of concrete under the cupboard and fridge.
            plan.append((corner+(end-corner)*t,-.31+.49*t+rng.uniform(-.18,.17)))
        if not m.far:
            for i in range(2,len(plan)-1,4):
                x,v=plan[i]
                beam(m,(x-.16,v+.19,z-.125),(x+.21,v-.29,z-.23-rng.random()*.36),.029,RUST)
    plan.extend([(end,b),(a,b)])
    m.solid([[(x,v,z+dz) for x,v in plan] for dz in [-.19,0]],SLAB,FELT if roof else 'A7947D')
    if not roof:
        if m.near and corner!=end:
            rng=Random(2337+k)
            # Broken aggregate, crumbling lips and rust trails on torn slabs.
            for x,v in plan[2:-2:2]:
                m.box(x,v,z-.197,rng.uniform(.103,.25),.125,rng.uniform(.117,.218),SLAB,.041)
                if rng.random()<.37:
                    beam(m,(x-.06,v+.09,z-.15),(x+.12,v-.18,z-.31),.026,RUST)
        return
    for x0,x1,v in [(a,corner,y+.1),(a,end,b-.1)]:
        m.box((x0+x1)/2,v,z,x1-x0,.24,.32,SLAB)
        m.box((x0+x1)/2,v,z+.32,x1-x0,.32,.066,TRIM)
    m.box(a+.11,.79,z,.23,9.2,.34,SLAB)
    if not heavy: m.box(end-.12,3.26,z,.23,4.58,.34,SLAB)
    if not m.far:
        for i in range(1,16):
            x=a+i*1.32
            if x>end-.09: break
            start=y+.23 if x<corner-.32 else 1.51
            m.box(x,(b+start)*.5,z,.029,b-start,.018,'342F2C')
            # Stagger short cross-joints instead of a regular tile grid.
            v=start+1.26+((i*17)%7)*.65
            if v<b-.18: m.box(x-.65,v,z,1.29,.033,.019,'463D33')
        if m.near:
            for j in range(12):
                u=a+.65+j*1.33
                if u>corner-.69: break
                m.box(u,y-.083,z+.247,1.31,.051,.074,'5B5248')
                m.box(u,y-.063,z+.386,1.312,.281,.054,IRON,.01)
    for x,v in [(-7.29,3.24),(-3.88,-1.45),(2.2,3.4)]:
        if x>corner: continue
        m.box(x,v,z,1.37,1.04,.18,IRON)
        m.box(x,v,z+.18,1.11,.82,.86,BRICK)
        m.box(x,v,z+1.04,1.4,1.08,.107,TRIM)
        m.box(x,v,z+1.15,1.08,.76,.018,DARK)
        m.box(x,v-.424,z+.61,.81,.055,.28,DARK)
        if m.near:
            for j in range(3): m.box(x,v-.48,z+.62+j*.096,.82,.06,.033,SLAB)


def flight(m,x,y,z,direction,n):
    # One of two opposing half flights in each storey.
    for i in range(n):
        u=x+direction*(i+.5)*.26
        m.box(u,y,z+i/6-.13,.26,1.02,.296,SLAB)
        if not m.far: m.box(u,y,z+(i+1)/6-.04,.276,1.03,.04,TRIM)
    for dy in [-.39,.39]:
        beam(m,(x,y+dy,z-.15),(x+direction*n*.26,y+dy,z+n/6-.15),.115,SLAB)
    if m.far: return
    if m.near:
        beam(m,(x,y-.49,z+.51),(x+direction*n*.26,y-.49,z+n/6+.51),.032,RUST)
    for i in range(0,n,2):
        m.box(x+direction*(i+.5)*.26,y-.49,z+i/6,.048,.046,1.04,IRON)
    beam(m,(x,y-.49,z+.96),(x+direction*n*.26,y-.49,z+n/6+.96),.052,GREEN)


def stairwell(m):
    for k in range(3):
        z=BASE+3*k
        flight(m,-1.25,-1.81,z,1,9)
        m.box(1.65,-1.29,z+1.3,.8,2.13,.2,SLAB)
        flight(m,1.25,-.77,z+1.5,-1,9)
        m.box(-1.47,-1.29,z+2.81,.54,2.17,.19,SLAB)
        m.box(1.87,-.24,z,.31,.31,3.0,SLAB)
    flight(m,-1.25,-1.81,BASE+9,1,6)
    m.box(-.44,-1.78,BASE+8.81,2.12,1.15,.19,SLAB)


def fracture(m,x,y,z,w,height,seed,side=False):
    """Brick teeth and concrete ties around a vertical breach."""
    start=len(m.vertices)
    n=max(2,round(w/(.31 if m.near else .55 if not m.far else 1.1)))
    for i in range(n):
        t=(i+.5)/n
        h=max(.1,height*(.45+.34*cos(t*pi)+.11*sin(i*2+seed)+.09*sin(i*7)))
        u=x+t*w
        m.box(u,y,z,w/n,.3,h,BRICK)
        if m.near:
            m.box(u,y,z+h,w/n*.84,.34,.112,'AD6241')
            if i%4==1: beam(m,(u,y,z+h),(u+.23,y-.06,z+h+.41),.023,RUST)
    if side: turn(m,start,x,y,-pi*.5)


def collapse(m,heavy):
    if heavy:
        for k,(x,y,w,h) in enumerate([(8.97,5.28,4.3,2.61),(6.94,5.27,4,2.46),(5.02,5.19,3.9,2.35),(1.62,4.98,3.24,1.8)]):
            fracture(m,x,y,BASE+3*k,w,h,k,True)
        fracture(m,1.67,FRONT,BASE,3.3,1.9,1)
        fracture(m,9.99,4.85,BASE,7.54,2.53,2,True)
        # Fractured floor slabs bear on the pile below and lean against the core.
        for x,y,z,w,d,drop,ang in [(4.65,-2.84,3.93,5.32,2.37,2.27,-.15),
                                    (6.48,-.75,5.24,5.5,2.36,2.89,.27),
                                    (7.31,1.65,3.86,4.36,1.85,1.75,-.32),
                                    (3.37,-.45,7.11,3.71,1.68,2.91,-.22),
                                    (8.2,-3.16,2.3,3.58,1.96,1.68,.37)]:
            start=len(m.vertices)
            plan=[(-.5,-.5),(.25,-.51),(.39,-.38),(.5,-.4),(.5,.44),(.28,.52),(-.5,.47)]
            m.solid([[(x+u*w,y+v*d,z-drop*(u+.5)+dz) for u,v in plan] for dz in [-.26,0]],'756956','AA9F8F')
            if not m.far:
                for i in range(4):
                    u=.32+i*.04
                    beam(m,(x+u*w,y-.25*d,z-drop*(u+.5)-.11),(x+u*w+.26,y-.66*d,z-drop*(u+.5)-.46),.044,RUST)
            turn(m,start,x,y,ang)
        for i in range(3):
            beam(m,(4.65+i*1.5,-2.4,F),(3.09+i*1.28,-1.72,3.15-i*.07),.31,SLAB)
    else:
        for k in [3,4]:
            z=BASE+3*k
            fracture(m,4.53,FRONT,z,4.82 if k==3 else 1.63,2.52,k)
            fracture(m,10.09,1.41,z,4.96 if k==3 else .56,2.73,k,True)
            rubble(m,6.85 if k==3 else 5.31,-.74,.83,.49,z,17,DUST)
        for i in range(4):
            x=4.66+i*.27
            beam(m,(x,-3.83,BASE+9),(x+.62,-4.23,BASE+9.94-i*.12),.043,RUST)
        rubble(m,5.81,-4.78,1.37,.52,BASE+6+.02,30,DUST)


def foundation(m):
    steps(m)
    for i in range(8):
        m.box(0,-3.67+i*.31,F,1.87,.31,.64+.155*i,SLAB)
        if not m.far: m.box(0,-3.67+i*.31,BASE+.155*i,1.88,.326,.044,TRIM,.012)
        if m.near:
            for side in [-1,1]:
                m.box(side*.852,-3.67+i*.31,BASE+.155*i+.04,.164,.286,.016,'595533')
    for x in [-1.16,1.16]:
        m.box(x,-2.44,F,.4,2.8,1.53,SLAB)
        broken(m,(x,-3.87),(x,-.97),2.52,BRICK,int(6*x))
    for i,(a,b,h) in enumerate([
        ((-10.1,-3.8),(-1.4,-3.8),.95),((1.4,-3.8),(4.43,-3.8),.73),
        ((8.14,-3.8),(10.11,-3.8),.62),((-10.1,-3.8),(-10.1,5.28),1.82),
        ((10.1,-3.8),(10.1,5.28),1.12),((-10.1,5.28),(1.61,5.28),1.58),
        ((3.7,5.28),(10.1,5.28),1.25),((-5.1,-3.8),(-5.1,.31),.58),
        ((-4.34,1.38),(2.82,1.38),1.26),((2.73,1.5),(2.73,4.67),1.51)]):
        broken(m,a,b,h,BRICK if i%3 else WALL,i+42)


def household(m,section,j,heavy):
    # Three piles and two smaller groups per section, matching the live salvage view.
    if section==0:
        if j<3:
            x,y,z=-5.86,-4.92,BASE+3*(j+1)+.022
            for i,c in enumerate(['A38769','779493','BEA062']):
                m.box(x-.71+i*.64,y,z,.61,.55,.77+.13*i,c,.055)
                if m.near: m.box(x-.71+i*.64,y-.35,z+.67,.31,.06,.047,WOOD)
            m.box(x-.69,y-.59,z+.26,.84,.06,.73,('A7714C','888E67','CAAF85')[j])
        else:
            x,y=-7.08+(j-3)*1.81,-4.72
            for i in range(2):
                m.box(x+.085*i,y,F+i*.42,1.22,.83,.415,WOOD if not i else '857657',.041)
                if not m.far:
                    for u in [-.44,.41]: m.box(x+u+i*.085,y-.422,F+i*.42,.057,.041,.398,IRON)
                    m.box(x,y-.459,F+i*.42+.23,.26,.088,.058,TRIM)
    elif section==1:
        x=-2.69 if j<3 else 2.14
        if j<3:
            y,z=-4.59,F+.294*j
            for i in range(3):
                v=y-i*.31
                m.post((x-.92,v,z+.15),(x+.92,v,z+.15),.148,IRON if i%2 else RUST,end=DARK,sides=10 if m.near else 5)
        elif j==3:
            m.box(x,-4.27,F,.87,.49,1.49,'687877',.04)
            for i in range(3):
                m.box(x,-4.53,F+.13+i*.44,.76,.056,.37,TRIM)
                m.box(x,-4.58,F+.28+i*.44,.47,.06,.12,IRON)
        else:
            for x in [1.92,2.87]:
                v=-5.38
                m.post((x,v,F),(x,v,F+.78),.39,'9F5936',sides=12)
                for z in [F,F+.74]: m.post((x,v,z),(x,v,z+.068),.442,WOOD,sides=12)
    else:
        if j==0:  # The fridge remains visible in the rooms above the collapse.
            x,y,z=(3.15,.68,BASE+6) if heavy else (7.82,.56,BASE+9)
            m.box(x,y,z,1.04,.92,1.98,'D8D0BA',.085)
            m.box(x,y-.462,z+1.31,.97,.04,.055,IRON)
            for dz in [.87,1.47]: m.box(x-.32,y-.497,z+dz,.054,.082,.32,RUST)
        elif j==1:
            x,y,z=(3.77,.7,BASE+3) if heavy else (7.92,.74,BASE+12)
            m.box(x,y,z,1.94,.88,2.18,WOOD,.04)
            for s in [-1,1]:
                m.box(x+.46*s,y-.46,z+.09,.887,.051,1.99,'wood_A4784F')
                m.box(x+.144*s,y-.53,z+1,.066,.096,.23,IRON)
        else:
            x,y=[(4.23,-4.68),(5.32,-5.33),(6.5,-4.62)][j-2]
            m.box(x,y,F,1.09,.66,.49,WOOD)
            if not m.far:
                for i in range(4):
                    u=x-.39+i*.25
                    m.post((u,y,F+.49),(u,y,F+.8),.114,'637459' if j==3 else 'B79058',sides=7)
                    m.post((u,y,F+.8),(u,y,F+.91),.061,IRON,sides=7)
                m.box(x,y-.35,F+.39,1.13,.069,.088,'wood_BD956C')


def debris(m,x,y,r,h,seed,palette=DUST):
    """Masonry falls in a broad fan below the break, with larger pieces at its core."""
    rng=Random(seed)
    for i in range(160 if m.near else 60 if not m.far else 23):
        t=rng.random()*2*pi
        d=rng.random()**.64
        a=x+r*d*cos(t)*.91
        b=y+r*d*sin(t)*.81
        height=h*(1-d)**1.3
        w=min(.83,r*.32)*rng.uniform(.6,1.56)
        depth=w*rng.uniform(.41,.88)
        top=F+height+rng.uniform(.12,.42)*w
        angle=t+rng.uniform(-.8,.8)
        start=len(m.vertices)
        outline=[(-.5,-.49),(.43,-.5),(.5,.22),(.11,.52),(-.48,.31)]
        foot=[(a+u*w,b+v*depth,F-.09) for u,v in outline]
        cap=[(a+u*w,b+v*depth,max(F+.04,top-u*w*.45)) for u,v in outline]
        m.solid([foot,cap],rng.choice(palette[1:]),rng.choice(palette))
        turn(m,start,a,b,angle)
    for i in range(3 if m.far else 6):
        u=x+r*rng.uniform(-.42,.37)
        v=y+r*rng.uniform(-.24,.27)
        a=(u,v,F+.07)
        b=(u+r*.27,v+r*.16,F+h*rng.uniform(.66,1.12))
        beam(m,a,b,.073 if i else .17,IRON if i else TRIM)
        if not m.far: beam(m,b,(b[0]+.4,b[1]-.26,b[2]+.28),.043,RUST)


def torn_rooms(m,heavy):
    if heavy:
        # Vary the height, depth and direction of the rear partition remnants.
        for i,(x,y,w,h) in enumerate([(-1.61,4.8,3.08,2.61),(1.57,2.15,3.16,2.22),
                                      (4.93,5.11,1.81,1.86),(7.11,3.64,1.64,1.41)]):
            z=BASE+3*(4-i)
            fracture(m,x,y,z,w,h,41+i)
            rubble(m,x+.73,y-.48,.66,.54,z,24,DUST)
            if i<3:
                fracture(m,x+.2,4.84,z,2.34,1.57,29+i,True)
        # Masonry at the broken end of the stair tower bears on the remaining pier.
        m.box(-1.29,FRONT,BASE+8.81,.89,.37,3.03,BRICK)
        fracture(m,-1.61,FRONT,BASE+12,.73,1.97,11)
        fracture(m,-.86,FRONT,BASE+9,.67,1.58,4)
        # The lower broken facade still frames the entry to the stairwell.
        for j in range(2):
            z=BASE+3*(j+1)
            m.box(-1.14,FRONT,z,.96,.34,2.86,WALL)
            m.box(-.51,FRONT,z,.31,.16,2.67,FRAME)
            for dz in [.13,.89,1.71,2.59]:
                m.box(.05,FRONT,z+dz,1.19,.11,.066,FRAME)
            m.box(.58,FRONT,z,.08,.1,2.62,FRAME)
            m.box(.99,FRONT,z,.73,.33,2.81,BRICK)
    else:
        z=BASE+9
        # Bent casement hanging from a lintel above the torn balcony.
        for dx in [-.68,0,.68]:
            beam(m,(5.42+dx,-4.41,z+.47),(5.14+dx,-4,z+2.9),.053,FRAME)
        for dz in [.48,2.09,2.88]:
            x=5.42-.28*(dz-.47)/2.43
            y=-4.41+.41*(dz-.47)/2.43
            beam(m,(x-.68,y,z+dz),(x+.68,y,z+dz),.062,FRAME)
        for j in [3,4]:
            spall(m,4.19,-4.017,BASE+j*3+1.42,.74,2.23,j+59)
    # A cast-iron radiator and valve are visible behind the failed facade.
    x,y,z=(4.76,1.12,BASE+3) if heavy else (6.11,1.11,BASE+9)
    if m.far:
        m.box(x,y,z+.1,1.33,.25,.86,TRIM)
    else:
        for j in range(9):
            m.box(x-.61+j*.15,y,z+.1,.116,.25,.86,TRIM)
    for dz in [.18,.91]: m.box(x,y,z+dz,1.64,.127,.089,IRON)


def vegetation(level):
    """Attach each colony to the surfaces that remain at this damage level."""
    heavy=level==1
    foundation_only=level==2
    roof=BASE+15

    def vines(m):
        seed=873
        def vine(width,*path):
            nonlocal seed
            seed+=1
            creeper(m,path,width*(.92 if foundation_only else .78),seed,(10.99,5.99))

        if foundation_only:
            vine(.71,(-10.36,-3.55,.32),(-10.28,-1.1,.83),(-10.35,2.73,1.04),(-10.12,4.51,.4))
            vine(.65,(-9.86,-4,.28),(-7.83,-4,.8),(-6.42,-4,.68),(-4.92,-4,.43))
            vine(.91,(-1.04,2.98,.26),(-2.56,1.66,1.1),(-4.43,1.42,.74),(-5.18,.14,.38))
            vine(.69,(1.44,-3.94,.4),(2.44,-3.94,.75),(4.02,-3.94,.44))
            vine(.79,(6.6,3.13,1.16),(9.64,4.79,.79),(10.29,2.47,.74),(10.29,-.65,.31))
            vine(.62,(-8.86,5.27,.66),(-5.38,5.24,1.1),(-2.13,5.24,.93))
            return

        # West corner roots, balcony edges and trailing stems from the parapet.
        vine(.83,(-9.94,-4.15,.18),(-10.03,-4.13,2.67),(-9.74,-4.08,4.85),(-10,-4.17,7.11))
        vine(.72,(-9.88,-4.15,2.61),(-9.61,-4.16,3.74),(-8.14,-4.17,4.01),(-7.41,-4.17,4.46))
        vine(.83,(-7.49,-4.1,.14),(-7.71,-4.16,3.67),(-7.19,-4.07,7.15),
             (-7.94,-4.08,10.56),(-7.67,-4.11,12.71))
        vine(.75,(-7.34,-5.42,7.54),(-6.64,-5.54,7.22),(-5.87,-5.53,6.97),(-5.72,-5.49,5.69))
        vine(.87,(-4.16,-4.21,.23),(-4.44,-4.12,2.82),(-4.05,-4.15,5.89),
             (-4.7,-4.15,8.43),(-3.98,-4.13,11.53),(-3.78,-4.11,15.94))
        vine(.79,(-9.87,-3.9,16.13),(-6.08,-3.98,16.27),(-4.42,-4.14,15.88),
             (-3.81,-4.13,13.89),(-4.18,-4.18,12.04))
        vine(.63,(-6.94,-4,16.12),(-6.67,-4.16,14.88),(-6.88,-4.11,13.69))
        vine(.72,(-2.41,-4,16.11),(-1.33,-4.11,15.43),(-1.6,-4.08,13.24),(-1.09,-4.12,11.56))
        vine(.71,(-1.68,-4.22,.21),(-1.57,-4.14,2.58),(-1.32,-4.23,4.84),(-2.11,-4.09,6.53))
        vine(.47,(-1.43,-4.91,3.38),(-.61,-4.99,3.42),(.63,-4.92,3.39))
        for k in range(1,5):
            z=BASE+3*k+.92
            x=-7.3 if k%2 else -4.34
            sign=1 if k%2 else -1
            vine(.53,(x,-4.1,z-.91),(x,-4.81,z),(x,-5.48,z),(x+sign*(1.39+.29*k),-5.49,z-.12))
            vine(.5,(x+.41*sign,-5.49,z),(x+.25*sign,-5.49,z-.89),(x+.47*sign,-5.51,z-1.37-.22*k))
        # Rear elevation and return wall.
        vine(.79,(-10.38,1.64,.08),(-10.41,2.55,6.1),(-10.4,1.61,9.84),(-10.39,2.63,13.65))
        vine(.74,(-8.22,5.69,.24),(-7.32,5.68,5.62),(-8.1,5.66,9.9),(-7.51,5.71,14.17))
        vine(.62,(-8.56,5.56,16.15),(-6.73,5.61,16.22),(-4.96,5.68,15.76),(-4.02,5.7,13.07))
        if heavy:
            vine(.67,(3.16,-3.93,.92),(2.73,-4,2.54),(1.28,-4.12,3.91),
                 (1.33,-4.07,6.29),(1.26,-4.11,8.97))
            vine(.8,(-1.66,-3.91,16.02),(-1.46,-3.68,13.43),(-1.54,-2.47,11.54),(-1.45,-1.71,10.17))
            vine(.8,(-1.58,-.05,12.88),(.46,-.22,12.73),(1.45,-.32,12.92),(1.54,-.38,11.1))
            vine(.95,(1.66,-.12,9.9),(3.76,.04,9.97),(4.84,.29,9.81),(4.98,.08,7.78))
            vine(.94,(4.9,.09,6.92),(6.36,.09,6.86),(6.91,.06,5.67),(6.59,-.18,4.09))
            vine(.94,(1.69,-1.12,6.9),(3.13,-1.32,5.78),(5.08,-1.62,4.02))
            vine(.87,(2.3,-3.39,3.94),(4.88,-3.86,2.92),(6.29,-4.17,2.33),(7.24,-4.37,.87))
            vine(.9,(9.96,4.27,1.31),(9.93,1.48,1.96),(9.76,-.6,1.25),(9.93,-3.48,.61))
        else:
            # The old trunk follows the still-standing outside corner, then forks
            # along the two exposed rooms instead of crossing the missing wall.
            vine(1.04,(9.61,-4.19,.16),(10.02,-4.1,3.36),(9.56,-4.15,6.43),
                 (10.05,-4.18,8.13),(9.26,-4.12,10.12),(7.03,-4.01,10.69),(5.14,-4.1,11.24))
            vine(1.13,(10.38,-3.31,.11),(10.46,-2.79,2.96),(10.37,-3.56,6.67),
                 (10.37,-3.09,9.24),(10.42,-1.42,10.17),(10.38,.73,11.18),
                 (10.39,1.58,13.34),(10.39,1.76,16.07))
            vine(.95,(10.36,4.78,16.17),(10.41,3.67,13.04),(10.43,4.34,9.08),
                 (10.48,3.72,6.62),(10.38,4.58,3.8))
            vine(.93,(10,.26,15.96),(8.19,.06,15.88),(6.26,-.17,15.92),(5.87,-.41,14.41))
            vine(.99,(4.23,-3.97,16.21),(4.41,-4.2,14.73),(4.31,-4.1,12.41),(3.68,-4.06,10.58))
            vine(.85,(4.24,-3.88,16.09),(2.58,-4.04,16.2),(1.43,-4.17,15.12),(1.08,-4.11,13.46))
            vine(.81,(4.39,-.81,15.94),(4.41,-1.37,14.21),(4.45,-1.11,12.93))
            vine(.94,(6.34,-3.9,12.87),(6.29,-1.71,12.98),(6.56,-.22,12.84),
                 (8.29,-.13,12.86),(9.8,.19,12.72),(10.06,.09,11.39))
            vine(.87,(1.62,-4.07,.24),(1.91,-4.16,3.23),(1.46,-4.11,6.91),
                 (2.28,-4.18,8.82),(4.11,-4.07,10.16))
            vine(.9,(10.41,-2.62,3.2),(10.39,-1.49,4.94),(10.36,.65,6.17),
                 (10.38,1.83,7.34),(10.36,2.18,10.23),(10.36,1.14,11.8))
            vine(.68,(10.32,-2.77,8.22),(10.44,-.31,8.81),(10.36,1.71,8.64))
            vine(.73,(7.52,-4.06,.17),(7.71,-4.19,3.81),(7.24,-4.19,6.49),(7.7,-4.08,9.6))
            for z in (4.78,7.78):
                vine(.53,(7.25,-4.17,z-.89),(7.22,-5.41,z),(5.26,-5.44,z-.07),(4.46,-5.45,z-.86))
            vine(.83,(5.36,5.66,.24),(4.64,5.63,4.76),(5.4,5.64,8.3),(4.86,5.63,13.7))

    def hanging(m):
        def drape(width,*points):
            trail(m,points,width,int(130*points[0][0]))
        if foundation_only:
            drape(.62,(-9.69,-4.09,.91),(-7.58,-4.15,.67),(-6.55,-4.12,.58))
            drape(.53,(-5.14,-4.11,.91),(-3.43,-4.12,.79),(-2.26,-4.12,.61))
            drape(.64,(-4.16,1.06,.96),(-2.81,1.08,1.14),(-.81,1.05,.72))
            drape(.64,(2.67,-3.95,.77),(4.54,-3.95,.65))
            return
        drape(.96,(-8.54,-4.11,16.19),(-6.7,-4.19,16.21),(-4.31,-4.19,16.23),(-3.81,-4.19,14.43))
        drape(.69,(-6.26,-4.12,16.17),(-5.76,-4.24,14.79),(-5.42,-4.18,13.9))
        drape(.7,(-2.39,-4.16,16.17),(-1.46,-4.24,15.47),(-1.21,-4.21,13.72))
        drape(.57,(-1.42,-5.04,3.48),(.24,-5.03,3.51),(1.41,-4.99,3.44),(1.4,-5.06,2.93))
        for k in range(1,5):
            z=BASE+3*k+.97
            x=-7.2 if k%2 else -4.5
            s=1 if k%2 else -1
            drape(.46,(x,-5.52,z),(x+1.1*s,-5.52,z+.04),(x+(2.86-.24*k)*s,-5.54,z-.17))
            drape(.49,(x,-5.52,z),(x-.11*s,-5.54,z-1.11),(x+.19*s,-5.52,z-1.81))
        if heavy:
            drape(.82,(-1.7,-3.84,16.19),(-1.57,-3.79,14.67),(-1.57,-3.47,12.93))
            drape(.85,(-1.47,-.56,12.95),(.88,-.49,12.97),(1.65,-.35,11.46))
            drape(.95,(1.31,-.26,9.95),(3.89,-.16,9.94),(4.89,-.31,9.97),(5.14,-.16,8.46))
            drape(.84,(3.01,-.24,6.91),(5.43,-.18,6.88),(6.78,-.17,6.85))
            drape(.67,(1.61,-1.3,6.88),(3.23,-1.33,5.61),(5.13,-1.56,4.08),(6.38,-1.95,3.31))
            drape(.76,(2.24,-3.61,3.87),(4.47,-4,2.94),(6.44,-4.11,2.11))
        else:
            drape(.74,(1.28,-4.13,16.12),(3.89,-4.16,16.22),(4.39,-4.24,15.32),(4.08,-4.19,13.87))
            drape(.82,(4.43,-.5,15.91),(6.41,-.39,15.98),(9.83,.07,15.93),(9.82,.11,14.6))
            drape(.76,(6.24,-.34,12.96),(7.87,-.22,12.94),(9.89,-.11,12.88))
            drape(.93,(6.72,-4.09,10.86),(8.24,-4.17,10.29),(9.25,-4.06,10.47),(9.54,-4.1,8.48))
            drape(.78,(9.91,-4.23,9.83),(9.51,-4.17,7.04),(9.92,-4.14,4.39),(9.18,-4.33,2.07))
            for z in [4.86,7.91]:
                drape(.55,(5.26,-5.52,z),(7.11,-5.49,z),(7.22,-5.48,z-1.47))

    def bushes(m):
        if foundation_only:
            sapling(m,-3.19,3.66,F,2.63,39)
            sapling(m,7.72,3.06,1.17,2.91,91)
            clumps=[(-9.47,-2.8,F,1.06),(-6.29,3.75,F,1.31),(-4.74,.52,F,1.13),
                    (-2.16,2.04,.52,1.12),(1.79,4.34,F,1.22),(8.67,2.82,.6,1.28),
                    (9.02,-1.67,F,1.01),(1.95,-2.63,F,.75)]
        else:
            clumps=[(-9.52,-4.59,.18,1.19),(-8.21,-4.57,.21,.76),(-1.59,-4.37,F,.75),
                    (8.64,-4.31,.68,1.21),(9.46,-4.02,.42,.82),(9.87,1.24,.08,.94),(-7.13,-3.4,roof,.79),
                    (-4.97,-3.58,roof,.91),(-8.67,-4.61,.16,.83),(-9.95,-3.08,.11,.75)]
            if heavy:
                sapling(m,6.04,1.07,6.88,3.87,89)
                clumps += [(4.1,.83,9.87,.82),(2.72,-3.37,3.39,.91),(6.47,-1.88,2.77,1.37),
                           (4.77,-2.43,3.08,1.1),(-2.68,-2.31,roof,.85)]
            else:
                sapling(m,1.61,1.77,roof,2.39,12)
                clumps += [(3.73,-2.3,roof,.91),(8.92,.61,12.88,.87),(8.97,-2.57,9.88,.89),
                           (-4.72,-3.73,roof,.92),(8.98,1.61,roof,.76)]
        for i,(x,y,z,r) in enumerate(clumps):
            thicket(m,x,y,z,r,r*(.81+.27*sin(i*1.81)),144+i)

    def grasses(m):
        if foundation_only:
            beds=[(-8.6,-1.35,1.72,1.18),(-6.15,-.74,1.65,1.03),(-4.5,2.67,2.29,1.53),
                  (.83,3.33,2.66,1.67),(3.47,3.7,1.96,1.27),(7.18,3.31,2.19,1.44),
                  (8.93,.12,1.42,2.11),(4.71,-2.83,2.11,1.04),(2.26,-.51,1.08,2.29),
                  (-2.63,-.83,1.17,1.53),(-8.68,3.53,1.52,1.17),(-.21,.64,1.17,.9),
                  (-4.42,1.04,1.66,1.03),(-1.82,2.24,1.94,1.55),(8.51,1.39,1.45,1.55),
                  (1.11,2.04,1.68,1.51),(2.35,-2.71,.85,.85)]
            for i,(x,y,w,d) in enumerate(beds):
                meadow(m,x,y,F,w,d,.66+.12*cos(i),i+3)
            return
        beds=[(-8.42,-4.77,F,.86,.62),(-4.48,-4.59,F,.58,.46),(3.41,-4.54,F,.56,.42),
              (7.67,-4.55,F,.72,.79),(-8.13,2.56,roof,1.55,1.64),(-5.1,-2.38,roof,2.11,1.19),
              (-3.61,2.71,roof,1.46,1.86),(-5.95,.49,roof,2.26,1.63),
              (-8.18,-1.68,roof,1.87,1.49),(-3.58,.22,roof,1.62,1.18)]
        if heavy:
            beds += [(3.31,2.47,9.88,1.28,1.87),(5.73,2.02,6.88,1.04,1.74),
                     (.21,1.85,12.88,1.09,1.37),(-3.15,-2.71,roof,1.05,.94)]
        else:
            beds += [(-.74,-2.66,roof,2.74,1.09),(2.51,-1.56,roof,1.5,1.95),
                     (2.83,2.65,roof,2.71,2.1),(6.52,2.74,roof,2.19,2.04),(8.76,1.8,roof,1.12,1.25),
                     (5.64,-1.79,12.88,.71,1.5),(8.82,-1.81,9.88,.84,1.44)]
        for i,(x,y,z,w,d) in enumerate(beds):
            meadow(m,x,y,z,w,d,.38+.15*cos(i*2.4),i+45)

    return [('Vines',vines),('Ledges',hanging),('Understory',bushes),('Meadow',grasses)]


def build(root,out,level):
    heavy=level==1
    parts=[]
    def add(name,fn,*args):
        parts.append((name,(0,0,0),lambda m:fn(m,*args)))

    def shell(m):
        if level==2:
            paving(m,0,.8,20.72,9.74,2)
            m.box(0,-4.96,0,2.81,2.02,F,SLAB)
        else:
            m.box(0,.795,0,20.59,9.65,BASE-.19,'655F55')
            m.box(0,-4.96,0,2.81,2.02,F,SLAB)
            for x in [-5.31,5.34]:
                m.box(x,-4.898,0,7.81,1.76,F,'756C5A')
            entry(m,heavy)
            if not REPAIRED: ivy(m,-9.81,-4.09,1.82)
            for k in range(6): floorplate(m,k,heavy)
    if level==2:
        add('Footings',foundation)
        add('Impacts',blast_group,[(-7.24,1.07,1.74,1),(5.71,-.31,2.93,3)])
        mounds=[(-8.26,3.86,1.26,1.51),(-2.0,2.93,1.84,1.42),(7.36,3.12,2.19,2.28)]
        for i,point in enumerate([(-7.42,-2.76),(-2.91,-2.71),(8.41,-2.99)]):
            for j in range(3): add('Bricks%dPile%d'%(i,j+1),brick_pile,point,i,j)
    else:
        for k in range(5):
            add('Front%d'%k,frontage,k,heavy)
            add('Walls%d'%k,walls,k,heavy)
        if not REPAIRED:
            add('Breach',collapse,heavy)
            add('Rooms',torn_rooms,heavy)
        if heavy: add('Stairs',stairwell)
        mounds=[(8.69,-4.04,1.81,1.64)]
        if heavy: mounds += [(5.68,-1.38,3.05,4.15),(8.32,.68,2.24,2.44),(3.39,-3.1,1.53,2.71)]
        if REPAIRED: mounds=[]
        for i in range(0 if REPAIRED else 3):
            for j in range(5): add('Bay%d%s%d'%(i,'A' if j<3 else 'B',j%3+1),household,i,j,heavy)
    for i,point in enumerate(mounds): add('Heap%d'%i,debris,*point,73+i)
    name='restored_apartment' if REPAIRED else 'ruined_apartment'+('','_damaged','_foundation')[level]
    export(root,out,name,'Apartment','Shell',shell,(11,6,19.5),growth=() if REPAIRED else vegetation(level),wood=True,lamps=False,
           tint_all=True,parts=parts,surfaces=ApartmentFinish(shell,parts))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    if 'restored' in sys.argv[sys.argv.index('--kind')+1]:
        REPAIRED=True
        for file in (root/'assets/buildings/ruins').glob('walkup_*.png'): copy(file,out/file.name)
        build(root,out,0)
    else:
        weather_walkup(out)
        for level in range(3): build(root,out,level)
