"""Chemical salvage sites. Metres, +Z up, -Y loading front."""
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from ruined_warehouses import F, BRICK, IRON, RUST, PLANK, STONE, beam, pallet, turn, rubble
from factory_ruins import paving, glazed, broken, blast_group, heap, brick_pile, remnants

TEAL, PAINT, BLACK, GOLD = '50978D','6FAFA3','292D2C','DEA03E'
CREAM, STEEL, ZINC, SOOT = 'D3C5A7','metal_A69D8C','metal_DDD4BE','423A34'
RED, RUSTS = 'B45640', ('81402B','9D5030','C77845','633E30')
RUBBLE = ('B75E42','8B4A37','7B7061','A6957F','CA8B65',IRON)
SITES = {}
MIXERS=((-6.48,-1.91,1.15),(-.46,-1.41,1.08),(4.41,-4.12,.78))


def mixer_pose(index,heavy):
    return (*MIXERS[index],((-.48,.83,.92) if heavy else (0,0,.38))[index])



def drum(m,x,y,z,c):
    n=16 if m.near else 9 if not m.far else 6
    def part(alt,r,h,col):
        m.post((x,y,z+alt),(x,y,z+alt+h),r,col,sides=n)
    part(0,.38,1.19,c)
    for h in ([.03,.39,.81,1.17] if m.near else [.42,1.17]):
        part(h,.396,.05,IRON)
    if not m.far:
        part(1.22,.343,.01,c)
        m.rod((x+.16,y,z+1.22),(x+.16,y,z+1.28),.068,IRON)
        m.box(x,y-.384,z+.55,.24,.022,.17,'paint_E0D7B9')
        if m.near:
            m.post((x+.16,y,z+1.277),(x+.16,y,z+1.286),.042,BLACK)
            for j in range(3):
                m.box(x,y-.4,z+.585+j*.037,.157,.008,.012,IRON)


def tote(m,x,y,z):
    pallet(m,x,y,z)
    m.box(x,y,z+.16,1.31,1.09,1.35,'E9DDC2',.12)
    m.rod((x,y,z+1.49),(x,y,z+1.58),.16,BLACK)
    if m.far: return
    m.rod((x,y,z+1.566),(x,y,z+1.602),.137,RED)
    m.post((x,y-.49,z+.31),(x,y-.656,z+.31),.086,IRON)
    m.box(x,y-.657,z+.356,.21,.043,.049,RED)
    for k in range(5):
        m.box(x,y,z+.23+.31*k,1.37,1.16,.043,IRON)
        for s in (-1,1):
            m.box(x+.32*(k-2),y+.57*s,z+.16,.049,.05,1.34,IRON)
            m.box(x+.68*s,y+.26*(k-2),z+.16,.05,.05,1.34,IRON)


def sacks(m,x,y,z):
    from chemical_detail import bag
    pallet(m,x,y,z)
    for k in range(3):
        for side in [-1,1]:
            bag(m,x+.33*side+.036*sin(k*7+side),y,z+.16+.29*k,k,side)


def cargo(m,kind,x,y,z):
    if kind=='sacks': sacks(m,x,y,z)
    elif kind=='tote': tote(m,x,y,z)
    else:
        for dx in [-.41,.41]:
            drum(m,x+dx,y,z,kind)


def sheet(m,a,b,y0,y1,za,zb,c):
    def height(u,v): return za+(zb-za)*(v-y0)/(y1-y0)
    m.slab(a,b,y0,y1,height,.098,c)
    if not m.far:
        n=6 if m.near else 2
        for j in range(n):
            x=a+(b-a)*(j+.5)/n
            beam(m,(x,y0,za),(x,y1,zb),.032,'sheet_80837A' if c!=TEAL else TEAL)
        for j in range(1 if m.near else 0):
            x=m.rng.uniform(a+.06,b-.06)
            y=y0+(y1-y0)*m.rng.uniform(.13,.92)
            m.poly([(x-.052,y0,za+.016),(x+.047,y0,za+.016),(x,y,height(x,y)+.016)],m.rng.choice(RUSTS))


def slider(m,x,y,w,h,lean=0):
    start=len(m.vertices)
    m.box(x,y,F,w,.14,h,TEAL)
    for z in [.14,h*.37,h-.12]:
        m.box(x,y-.092,F+z,w,.09,.092,IRON)
    if not m.far:
        for i in range(11):
            u=x+w*((i+.5)/11-.5)
            m.box(u,y-.077,F,.046,.056,h,PAINT)
            for s in [-1,1]:
                z=F+.03 if s>0 else F+h-.03
                m.poly([(u-.069,y-.121,z),(u+.071,y-.121,z),
                        (u+.024,y-.121,z+s*m.rng.choice([.06,.1,.27,.57,1.25]))],m.rng.choice(RUSTS))
    for j in range(start,len(m.vertices)):
        u,v,z=m.vertices[j]
        m.vertices[j]=(u+(z-F)*lean,v,z)


def personnel_door(m,x,y):
    m.box(x,y,F,1.44,.22,2.62,IRON)
    m.box(x,y-.12,F+.06,1.19,.11,2.38,TEAL)
    m.box(x,y-.19,1.69,.94,.04,.82,BLACK)
    m.box(x+.45,y-.24,1.3,.17,.06,.09,GOLD)
    if m.near:
        for i in range(3):
            m.box(x-.32+i*.32,y-.23,1.721,.274,.029,.749,'78817A')
        m.box(x,y-.246,2.078,.97,.032,.049,IRON)
        m.box(x,y-.247,1.675,1.07,.061,.052,IRON)
        m.box(x,y-.159,F-.005,1.746,.618,.096,STONE)
    beam(m,(x,y,3.52),(x,y-.5,3.68),.065,IRON)
    m.post((x,y-.5,3.38),(x,y-.5,3.69),.28,IRON,tip=.065)
    m.rod((x,y-.5,3.32),(x,y-.5,3.39),.2,CREAM)


def store_walls(m,heavy):
    m.box(0,5.56,F,15.2,.39,5.49,BRICK)
    m.box(-7.42,.58,F,.38,10.23,5.49,BRICK)
    m.box(-5.12,-4.48,F,4.99,.41,5.49,BRICK)
    personnel_door(m,-6.04,-4.72)
    if heavy:
        broken(m,(7.42,-4.43),(7.42,5.5),3.5,BRICK,9)
        broken(m,(4.4,-4.48),(7.6,-4.48),1.66,BRICK)
    else:
        m.box(7.42,.56,F,.38,10.16,1.7,BRICK)
        for y in [-4.05,.53,5.16]:
            m.box(7.42,y,1.94,.38,.94,3.79,BRICK)
        for y in [-1.75,2.84]:
            glazed(m,7.42,y,1.94,3.74,2.99,True)
        m.box(7.42,.55,4.94,.38,10.13,.79,BRICK)
        m.box(6.04,-4.48,F,3.06,.41,5.49,BRICK)
        m.box(.96,-4.48,4.87,7.25,.43,.86,BRICK)
        for x in (-7.42,7.42):
            m.poly([(x,-4.49,5.7),(x,5.52,5.7),(x,.51,7.53)][::1 if x>0 else -1],BRICK)
        for j in range(11):
            y=-4.21+j*.43
            m.box(7.41,y,5.71,.379,.429,.14+.159*j,BRICK)
            if m.near:
                m.box(7.4,y,5.84+.159*j,.406,.387,.135,'brick_924F34')
    m.box(.58,-4.78,4.86,12.15,.17,.16,IRON)
    slider(m,-3.5,-4.99,2.85,4.47,.19 if heavy else 0)
    if not heavy: slider(m,5.64,-4.99,2.91,4.47)
    else:
        beam(m,(6.3,-4.74,.49),(5.62,-4.75,4.93),.18,IRON)
        sheet(m,4.16,6.71,-4.85,-1.92,.53,2.86,TEAL)
    for x in [-1.96,1.82]:
        for y in [-3.53,-1.82]:
            m.box(x,y,F,.094,.094,3.77,RUST)
    for z in [.36,2.11,3.95]: m.box(-.07,-2.7,z,3.94,1.78,.12,IRON)


# Four panels per repeat of works_sheet, five corrugations per panel.
ROOF_LEFT=-7.76
PANEL_WIDTH=1.107


def store_panel(m,index,y0,y1,z0,z1,broken_end=False):
    """Roll a single sheet from the eave to the ridge, including its exposed lip."""
    x0=ROOF_LEFT+index*PANEL_WIDTH
    c=('798B7F','90998A','72887F','989A81','7F8779')[index%5]
    slope=(z1-z0)/(y1-y0)
    if m.far:
        m.poly([(x0,y0,z0),(x0+PANEL_WIDTH,y0,z0),
                (x0+PANEL_WIDTH,y1,z1),(x0,y1,z1)],c)
        return
    # Shared vertices smooth the crests. Extend the high edge over the next sheet.
    steps=50 if m.near else 20
    rear=z1<z0
    end=y1 if rear else y0
    direction=1 if rear else -1
    rows=[y0,y1]
    if m.near:
        rows.insert(1,end-direction*(.43 if broken_end else .13))
    start=len(m.vertices)
    for y in rows:
        for j in range(steps+2):
            t=j/steps
            x=x0+t*PANEL_WIDTH
            rise=.036*cos(5*tau*t)+.017*max(0,1+(j-steps)*.5)
            offset=0
            if y==end:
                offset=direction*(.028*sin(7*index)+.011*sin(19*x))
                if broken_end:
                    offset+=.19*sin(11*x)+.042*sin(36*x)
                    rise+=.19*cos(6*x)+.084*sin(17*x)-.093
                elif m.near:
                    rise-=.022+.016*cos(12*x)
            m.vertices.append((x,y+offset,z0+slope*(y+offset-y0)+rise))
    stride=steps+2
    for row in range(len(rows)-1):
        lip=m.near and row==int(rear)
        for j in range(steps+1):
            a=start+row*stride+j
            rust=lip and sin(6*index+17*j/steps)>.48
            m.face((a,a+1,a+stride+1,a+stride),RUST if rust else c)


def store_roof(m,heavy):
    for i in range(7):
        x=-7.42+2.47*i
        ridge=7.47 if not heavy or i<2 else max(.85,7.32-1.76*(i-1))
        eave=5.7 if not heavy or i<2 else max(.59,ridge-1.6)
        beam(m,(x,5.55,5.69),(x,.53,ridge),.135,PLANK)
        if i<3 or not heavy: beam(m,(x,.53,ridge),(x,-4.61,eave),.135,PLANK)
        if not heavy: beam(m,(x,5.55,5.56),(x,-4.6,5.56),.105,IRON)
    front_ends=([-4.87]*3+[-1.1] if heavy else [-4.87]*9+[-3.21,-4.03,-1.27])
    for i in range(6 if heavy else 14):
        store_panel(m,i,.52,5.81,7.62,5.81)
    for i,y in enumerate(front_ends):
        store_panel(m,i,y,.52,7.62-(.52-y)*.345,7.62,y>-4.87)
    # Bent ridge flashing covers the crests on both pitches.
    for i in range(4 if heavy else 14):
        a=ROOF_LEFT+i*PANEL_WIDTH
        b=a+PANEL_WIDTH
        for side in [-1,1]:
            edge=.52+side*.19
            m.poly([(a,.52,7.73),(b,.52,7.73),(b,edge,7.613),(a,edge,7.613)][::side],RUST)
    if heavy:
        beam(m,(-2.48,.54,5.56),(2.41,.54,.66),.154,PLANK)
        beam(m,(2.41,.54,.66),(7.31,4.89,3.8),.098,RUST)
    for y in [-3.45,-1.6,.52]:
        beam(m,(-7.56,y,7.47-(.52-y)*.345),(6.9 if not heavy else -3.1,y,7.47-(.52-y)*.345),.096,PLANK)
    if heavy:
        for i in range(4,8):
            store_panel(m,i,.52,5.54,.87+.12*sin(i),5.6,True)


def store(add,heavy):
    add('Brickwork',store_walls,heavy)
    add('Roof',store_roof,heavy)
    from chemical_detail import store_trim
    add('Joinery',store_trim,heavy)
    add('Masonry',rubble,6.12,-4.51,1.32,1.03,F,84,RUBBLE)
    add('Fragments',rubble,-6.43,-5.28,1.23,.43,F,38,RUBBLE)
    if heavy: add('Slump',heap,5.26,2.4,1.98,1.71,57,BRICK)


SITES['chemical_store']=dict(
    bounds=(8,6,7.95),builder=store,colour=BRICK,
    stock=[ [("sacks",x,-2.68,z) for z in (.48,2.23) for x in (-.98,.81)]+[("sacks",-.67,-4.34,F)],
            [('tote',3.22,-4.03,F),('35628C',1.69,-4.57,F),('305983',3.21,-2.43,F),
             ('tote',3.4,-.88,F),('34618B',3.5,.47,F)] ],
    bricks=[(-2.42,-3.48),(3.62,-3.51)],
    scars=[(-3.7,1.41,2.07,1),(2.2,-.75,2.33,3),(.76,3.16,1.21,2)],
    walls=[((-7.41,-4.47),(-7.41,5.51),1.93,(-5.87,-1.31,1.35,.85)),
           ((-7.41,5.51),(6.93,5.51),1.66,(4.14,3.91,1.38,1.08))])


def header(m,points,r,c=STEEL):
    if c==STEEL:
        from refinery_detail import tubing
        tubing(m,points,r)
        return
    for a,b in zip(points,points[1:]):
        m.post(a,b,r,c,sides=10 if m.near else 6)
        if not m.far:
            def pt(t): return tuple(u+(v-u)*t for u,v in zip(a,b))
            m.rod(pt(.12),pt(.16),r+.06,RUST)


def steps(m,x,y,z,h,run,heavy=False):
    # Stair flights run north. In the damaged state the bottom flight folds.
    n=round(h/.22)
    for i in range(n):
        if heavy and i in (3,6,7,10): continue
        m.box(x,y+run*(i+.5)/n,z+h*i/n,1.36,run/n+.036,.107,IRON)
    for side in [-1,1]:
        u=x+.66*side
        for k in [0,1.06]:
            beam(m,(u,y,z+k),(u,y+run,z+h+k),.094 if k else .14,GOLD if k else RUST)
        for j in range(7):
            m.box(u,y+run*j/6,z+h*j/6,.074,.074,1.06,GOLD)


def guard(m,x,y,end_x,end_y,z,c=GOLD):
    n=round((abs(end_x-x)+abs(end_y-y))/1.6)
    for j in range(n+1):
        m.box(x+(end_x-x)*j/n,y+(end_y-y)*j/n,z,.082,.082,1.08,c)
    for h in [.5,1.06]:
        beam(m,(x,y,z+h),(end_x,end_y,z+h),.078,c)


def mixer(m,x,y,size,lean):
    start=len(m.vertices)
    n=24 if m.near else 16 if not m.far else 9
    for a,b,r,t,c in [(1,2.06,.34,1.93,STEEL),(2.06,5.36,1.93,1.93,ZINC),
                      (5.36,5.94,1.93,1.21,STEEL),(5.94,6.06,1.21,.55,STEEL),
                      (6.06,6.4,.62,.62,IRON),(6.4,7.66,.76,.76,TEAL),
                      (7.66,7.89,.84,.63,IRON)]:
        m.post((0,0,a),(0,0,b),r,c,tip=t,sides=n)
    for dz,r in [(1.99,1.97),(3.56,1.98),(5.31,2),(5.92,1.26),(6.34,.89)]:
        m.post((0,0,dz),(0,0,dz+.103),r,IRON,sides=n)
    for u in [-1.24,1.24]:
        for v in [-1,1]:
            m.box(u,v,0,.17,.18,2.18,IRON)
            m.box(u,v,0,.46,.43,.21,RUST)
    m.box(.14,-.74,6.64,.69,.27,.7,TEAL)
    m.box(.14,-.88,6.78,.49,.08,.39,IRON)
    header(m,[(0,0,1.24),(0,0,.58),(-2.38,0,.58),(-2.38,0,4.02),(-1.85,0,4.02)],.16)
    if not m.far:
        for j in range(12):
            a=tau*j/12
            m.box(.76*cos(a),.76*sin(a),6.45,.09,.09,1.1,PAINT)
            m.rod((1.19*cos(a),1.19*sin(a),5.98),(1.19*cos(a),1.19*sin(a),6.13),.081,RUST)
        for i in range(0,n,3):
            a=i*tau/n
            for z in [2.15,3.7,5.43]:
                # Rust runs just off the shell, following the facets.
                def p(t,h): return (1.953*((1-t)*cos(a)+t*cos(a+tau/n)),1.953*((1-t)*sin(a)+t*sin(a+tau/n)),h)
                m.poly([p(.03,z),p(.21,z),p(.12,z-m.rng.uniform(.18,1.31))],m.rng.choice(RUSTS))
    from chemical_detail import mixer_detail
    mixer_detail(m)
    for j in range(start,len(m.vertices)):
        u,v,z=m.vertices[j]
        m.vertices[j]=(x+size*(u*cos(lean)+z*sin(lean)),y+size*v,
                       F+size*(z*cos(lean)-u*sin(lean)+1.39*abs(sin(lean))))


def stripe_wall(m,a,b,h):
    x,y=a
    u,v=b
    w,d=abs(u-x) or .48,abs(v-y) or .48
    for low,high,c in [(F,4.85,CREAM),(4.85,6.04,TEAL),(6.04,h,CREAM)]:
        if h>low: m.box((x+u)/2,(y+v)/2,low,w,d,min(high,h)-low,c)
    # Grout, chipped glaze and run-off use the same ceramic map at all distances.
    if not m.far:
        m.box((x+u)/2,(y+v)/2,F,w+.043,d+.043,.511,STONE)


def plant_walls(m,heavy):
    if heavy:
        broken(m,(-11.98,-8.63),(-11.98,8.85),6.79,BRICK,12)
        broken(m,(-12.14,8.85),(11.25,8.85),7.36,CREAM,37)
        broken(m,(9.56,-8.6),(9.56,2.4),4.42,BRICK,8)
        stripe_wall(m,(9.56,2.42),(9.56,8.85),7.69)
        return
    stripe_wall(m,(-11.97,-8.64),(-11.97,8.85),9.36)
    m.box(-1.23,8.86,F,21.91,.51,3.7,CREAM)
    for x in [-11.96,-5.1,2.25,9.61]:
        m.box(x,8.86,3.94,.58,.5,5.44,CREAM)
    for x in [-8.55,-1.39,5.91]: glazed(m,x,8.82,3.94,6.49,5.41)
    m.box(9.56,.06,F,.51,17.88,3.68,CREAM)
    for y in [-8.24,-3.09,2.79,8.4]:
        m.box(9.56,y,3.92,.51,1.36,5.44,CREAM)
    for y in [-5.58,-.17,5.56]: glazed(m,9.56,y,5.95,4.26,2.9,True)
    m.box(9.56,.06,3.92,.52,17.88,1.07,CREAM)
    m.box(9.56,.06,4.99,.53,17.88,.96,TEAL)
    m.box(9.56,.06,8.86,.51,17.88,.5,CREAM)


def plant_front(m,heavy):
    if heavy:
        broken(m,(-12.2,-8.69),(-7.42,-8.69),3.2,BRICK,34)
        broken(m,(6.7,-8.69),(9.83,-8.69),2.79,CREAM,24)
        return
    # Torn front elevation reveals the tank floor.
    stripe_wall(m,(-12.18,-8.68),(-9.48,-8.68),9.34)
    stripe_wall(m,(7.43,-8.68),(9.81,-8.68),9.34)
    personnel_door(m,-10.76,-8.95)
    for x in (-11.92,9.56):
        beam(m,(x,-8.68,9.28),(x,-8.68,5.59),.13,IRON)
    for side,base in [(-1,-9.48),(1,7.43)]:
        for j in range(10):
            x=base-side*(j+.5)*.46
            h=max(.12,4.95-j*.61+.43*cos(j*4.14))
            if j<6:
                m.box(x,-8.68,F,.46,.49,h,BRICK if j>2 else CREAM)
                m.box(x,-8.7,F+h,.41,.51,.23,BRICK)
            low=5.2+3.93*(j/10)**.54+.57*sin(j*4.4)
            if low<9.21:
                if not m.far:
                    for k in range(4):
                        y=-8.95
                        u=x-.18+k*.11
                        m.poly([(u,y,low),(u+.13,y,low),(u+.08,y,low+m.rng.uniform(.14,1.21))],m.rng.choice(RUSTS))
                m.box(x,-8.68,low,.46,.5,9.36-low,CREAM)
                m.box(x,-8.69,low-.22,.45,.51,.23,BRICK)
                if not m.far: beam(m,(x,-8.63,low),(x+.21,-8.62,low-.85),.041,IRON)
    beam(m,(-12,-8.68,9.31),(-1.18,-8.68,12.19),.16,IRON)
    beam(m,(-1.18,-8.68,12.19),(9.65,-8.68,9.31),.16,RUST)


def trusses(m,heavy):
    for i,y in enumerate([-6.34,-1.45,3.4,8.68]):
        ridge=(-1.16,y,12.23 if not heavy else 5.8 if i==3 else 1.27)
        if heavy and i!=3: continue
        for x in [-11.91,9.49]:
            z=9.31 if not heavy else 4.28
            beam(m,(x,y,z),ridge,.14,IRON)
            beam(m,(x,y,z),(-1.16,y,ridge[2]-.91),.115,RUST)
            if not m.far:
                for j in range(6):
                    u=x+(-1.16-x)*j/6
                    v=z+(ridge[2]-z)*j/6
                    beam(m,(u,y,v),(u+(-1.16-x)/6,y,v+.47-.94*(j%2)),.071,IRON)
    if heavy:
        for x in [-11.91,9.49]:
            m.box(x,8.68,F,.22,.25,4.1,IRON)
        for i in range(7):
            x=-9.91+i
            sheet(m,x,x+.97,.42+i*.18,8.24,1.22+.4*sin(i),4.31,'827565')
        beam(m,(-11,-7,.48),(-8.56,6.3,4.1),.23,IRON)
        return
    for x,z in [(-11.96,9.33),(-1.16,12.19),(9.55,9.33)]:
        beam(m,(x,-8.73,z),(x,9,z),.161,IRON)
    for i in range(14):
        x=-12.11+i*.91
        if i in (3,9,12): continue
        y=-5.81+sin(i*2.22)*1.72 if i<3 else 4.32+1.89*sin(4.34*i)
        m.slab(x,x+.895,y,9.12,lambda u,v:12.39-abs(u+1.16)*.262,.14,
               ['8A857B','916F57','8D8172','7D7267'][i%4])


def pipe_gallery(m,heavy):
    if not heavy:
        for x in [2.47,8.76]:
            m.box(x,-3.21,F,.15,.18,4.34,RUST)
            beam(m,(x,-3.21,3.42),(x-.69,-3.86,4.55),.092,IRON)
        m.box(10.84,.33,4.46,2.38,7.94,.27,IRON)
        guard(m,11.96,-3.59,11.96,4.11,4.73)
        guard(m,9.77,4.12,11.94,4.12,4.73)
        steps(m,11.04,-9.55,.39,4.34,5.93)
        for y in [-3.3,.33,3.93]: beam(m,(9.58,y,2.53),(11.89,y,4.43),.132,RUST)
        m.box(5.54,-3.64,4.48,7.58,1.26,.25,IRON)
        guard(m,1.83,-4.19,9.27,-4.19,4.73)
    else:
        steps(m,11.04,-9.48,.39,1.57,5.89,True)
        m.slab(9.61,12.31,-3.6,4.17,lambda u,v:1.96-(v+3.6)*.18,.24,IRON)
        beam(m,(11.88,-3.58,3.11),(10.46,4.17,.97),.095,GOLD)
    for j in range(3):
        y=1.36+j*1.14
        z=10.14+j*.41 if not heavy else 4.83+.57*j
        x=-6.53+5.78*j
        header(m,[(x,0,3.8),(x,y,z-.43),(x+.46,y,z),(9.62,y,z),
                  (10.11+j*.32,y,z-.46),(10.11+j*.32,y,.61)],.19)


def plant(add,heavy):
    add('Walls',plant_walls,heavy)
    add('Opening',plant_front,heavy)
    add('Rafters',trusses,heavy)
    add('Gallery',pipe_gallery,heavy)
    from chemical_detail import plant_detail, fallen_beds
    add('PlantTrim',plant_detail,heavy)
    if heavy: add('Supports',fallen_beds)
    for i in range(len(MIXERS)):
        add('Mixer%d'%i,mixer,*mixer_pose(i,heavy))
    for j,x in enumerate([-10.01,8.57]):
        add('Spall%d'%j,rubble,x,-8.15,1.86,1.35,F,91,RUBBLE)
    add('Blast',heap,-8.93,-5.69,1.46,.86,71,BRICK)
    if heavy:
        add('Debris',heap,-9.44,-2.03,2.23,2.26,73,BRICK)
        add('Heap',heap,5.4,4.31,3.62,2.52,87,BRICK)
        add('Pit',blast_group,[(-6.4,3,2.9,1),(-9.33,-5.21,1.52,0)])


SITES['solvent_plant']=dict(
    bounds=(13,10,13),builder=plant,colour=CREAM,
    stock=[[('tote',x,y,F) for x,y in [(-1.37,-7.68),(.32,-7.68),(2,-7.68),(-.48,-6.14),(1.31,-6.14)]],
           [('39658E',x,y,F) for x,y in [(-6.56,-7.62),(-4.61,-7.6),(-5.77,-6.55),(-4.03,-6.54),(-7.06,-5.48)]],
           [('797447',4.26,-8.21,F),('tote',4.22,-6.87,F),('476377',6.06,-7.31,F),
            ('807553',5.78,-6.29,F),('73683E',4.22,-5.49,F)]],
    bricks=[(-.3,-7.42),(-6.46,-7.41),(6.73,-6.65)],
    scars=[(.81,2.14,4.11,3),(-7.06,-2.88,2.17,1),(7.63,-.67,2.22,0),(-2.83,5.48,1.24,2)],
    walls=[((-11.96,-8.63),(-11.96,8.82),3.64,(-9.21,4.45,2.92,1.84)),
           ((-10.81,8.91),(8.78,8.91),2.38,(5.68,5.23,3.43,2.11)),
           ((9.56,-7.82),(9.56,-2.83),1.83,(10.12,-4.77,1.71,1.24))])


def reservoir(m,x,h,breach,heavy):
    y,r=6.24,5.12
    n=64 if m.near else 36 if not m.far else 20
    m.post((x,y,F),(x,y,.7),r+.32,STONE,sides=n)
    m.post((x,y,.7),(x,y,.81),r,IRON,end=SOOT,sides=n)
    angle=-1.5 if x<-8 else -.62
    width=1.27 if heavy else .78
    def p(a,radius,z): return x+radius*cos(a),y+radius*sin(a),z
    def section(i):
        a=angle+tau*i/n
        # Round the opening around the cylinder, with local creases in the peeled steel.
        t=max(0,(cos(a-angle)-cos(width))/(1-cos(width)))**.39 if breach else 0
        fold=t*(1+.064*sin(8*a)+.039*sin(23*a))
        edge=h-fold*h*(.34 if not heavy else .51)
        crumple=fold*(.34+.29*cos(13*a))
        stripe=min(h*.42+.97,edge-.69)
        return [p(a,r,.76),p(a,r,min(h*.42,stripe-.46)),p(a,r-.03*fold,stripe),
                p(a,r-crumple*.65,edge-.39),p(a,r-crumple,edge),
                p(a,r-crumple-.29*t,edge-.24*t)]
    for i in range(n):
        a,b=angle+i*tau/n,angle+(i+1)*tau/n
        u,v=section(i),section(i+1)
        torn=min(u[4][2],v[4][2])<h-.01
        for k,c in enumerate(['C9B38A','jacket_B45640','E3CFA4','BD9C76',IRON]):
            if k==4 and not torn: continue
            m.poly([u[k],v[k],v[k+1],u[k+1]],c)
        if not torn:
            m.poly([u[4],v[4],(x,y,h+.54)],['9C6747','98603E','AD7953','8B5B41'][i%4])
            if i%3==0: beam(m,u[4],(x,y,h+.54),.052,IRON)
        else:
            def lip(theta,wall):
                depth=(h-wall[4][2])/h
                inset=depth*(3.1+.66*sin(16*theta))
                drop=depth*(1.45+.61*cos(11*theta))
                return (p(theta,r-inset,h-drop),
                        p(theta,r-inset-.42*depth,h-drop-depth*(.87+.58*sin(22*theta))))
            left,ls=lip(a,u)
            right,rs=lip(b,v)
            m.poly([left,right,rs,ls],IRON)
            m.poly([left,right,(x,y,h+.54)],'scale_89583B')
            # Exposed inner skin and twisted tongues around the tear.
            if not m.far:
                for k in [0,1,2]:
                    def inside(point):
                        return (x+.986*(point[0]-x),y+.986*(point[1]-y),point[2])
                    m.poly([inside(u[k]),inside(u[k+1]),inside(v[k+1]),inside(v[k])],IRON)
                if i%3==1:
                    lip_z=min(u[4][2],v[4][2])
                    m.poly([u[4],v[4],p(b+.091,5.61,lip_z-.39),p(a+.04,5.39,lip_z-.88)],RUST)
        if m.far: continue
        if not torn and i%2==0:
            beam(m,u[4],p(a,r,h+1.12),.055,RUST)
        if not torn:
            for dz in [.48,1.11]: beam(m,p(a,r,h+dz),p(b,r,h+dz),.062,IRON)
        # Paint loss and runs from welded seams follow each curved course.
        for k in (0,1,2,3):
            def surface(t,s):
                low,high=u[k:k+2]
                lo,hi=v[k:k+2]
                q=[(1-t)*((1-s)*low[j]+s*high[j])+t*((1-s)*lo[j]+s*hi[j]) for j in range(3)]
                return (q[0]+.02*cos(a),q[1]+.02*sin(a),q[2])
            z=m.rng.uniform(.08,.86)
            if i%3: m.poly([surface(.09,1),surface(.3,1),surface(.2,z)],m.rng.choice(RUSTS))
            if m.near:
                for j in range(2):
                    t=m.rng.uniform(.02,.85)
                    d=m.rng.uniform(.65,.95)
                    m.poly([surface(t,d),surface(t+.13,d),surface(t+.07,d-.1)],
                           m.rng.choice(RUSTS if k!=1 else ['D2AF89','C98A64']))
        if i%4==0: beam(m,u[0],u[3],.038,'9A755C')
    m.post((x,y,h+.48),(x,y,h+.82),.74,IRON,sides=14)
    m.rod((x,y,h+.82),(x,y,h+1.51),.26,RUST)
    m.rod((x,y,h+1.51),(x,y,h+1.62),.39,IRON)


def stair_wrap(m,heavy):
    x,y=-1.7,6.24
    def pt(t,r,dz=0):
        a=-1.47+t*1.98
        height=.41+10.63*t
        if heavy: height=.41+4.61*t+sin(t*tau)*.49
        return (x+r*cos(a),y+r*sin(a),height+dz)
    n=42 if not m.far else 17
    for j in range(n):
        a,b=j/n,(j+1)/n
        if heavy and .37<a<.65: continue
        # Stepped treads with open risers on the curved stringers.
        dz=pt(b,5.23)[2]-pt(a,5.23)[2]
        m.poly([pt(a,5.23,dz),pt(a,6.47,dz),pt(b,6.47),pt(b,5.23)],IRON)
        if not m.far:
            m.poly([pt(a,5.23,dz),pt(a,5.23,dz-.065),pt(a,6.47,dz-.065),pt(a,6.47,dz)],RUST)
        for r in [5.25,6.44]:
            beam(m,pt(a,r),pt(b,r),.091,RUST)
        if not m.far:
            if j%3==0: beam(m,pt(a,6.45),pt(a,6.45,1.13),.057,IRON)
            for h in [.52,1.12]: beam(m,pt(a,6.45,h),pt(b,6.45,h),.055,IRON)
            if j and j%5==0: beam(m,pt(a,5,-.55),pt(a,6.42),.087,RUST)


def day_tank(m,heavy):
    # Saddle-mounted horizontal tank, low enough to see both main vessels.
    z=2.35 if heavy else 3.16
    for x in [-16.1,-10.6]:
        m.block(x,-5.48,F,.76,4.07,z-.4,STONE,taper=.76)
    n=24 if m.near else 14
    m.post((-18.22,-5.48,z),(-8.43,-5.48,z),1.92,'A7633E',end=STEEL,sides=n)
    for x in [-18.21,-16.09,-13.25,-10.6,-8.61]:
        m.post((x,-5.48,z),(x+.17,-5.48,z),1.99,IRON,sides=n)
    for j in range(n):
        a=j*tau/n
        u,v=-5.48+1.63*cos(a),z+1.63*sin(a)
        m.rod((-8.48,u,v),(-8.31,u,v),.087,RUST)
        if m.near:
            for k in range(4):
                x=m.rng.uniform(-17.96,-8.9)
                def point(t,s): return (x+s,-5.48+1.957*cos(a+t),z+1.957*sin(a+t))
                m.poly([point(0,0),point(.22,.08),point(.22,-.12)],m.rng.choice(RUSTS))
    header(m,[(-16.1,-5.48,z+1.78),(-16.1,-5.48,z+2.66),(-15.83,-5.48,z+2.93),
              (-12.4,-5.48,z+2.93),(-12.17,-5.48,z+2.72),(-12.17,-5.48,z+1.78)],.19,IRON)
    header(m,[(-8.45,-5.48,z),(-7.26,-5.48,z),(-7.26,-5.48,1.04),(-7.26,2.74,1.04),
              (-12.57,2.74,1.04)],.18,RUST)


def containment(m,heavy):
    broken(m,(-19.52,-11.86),(-6.5,-11.86),2.77 if not heavy else 1.26,STONE,6)
    broken(m,(-19.49,-11.87),(-19.49,11.96),2.13,STONE,4)
    m.box(-6.5,-8.96,F,.42,6,1.12,STONE)
    m.box(-7.41,12.1,F,24.5,.46,1.49,STONE)
    for x in [-17.78,-14.47,-11.13,-7.86]:
        m.box(x,-11.91,F,.37,.59,1.27,STONE)
    for j in range(2 if not m.far else 1):
        u=1.32+j*.68
        header(m,[(-16.36,2.53,u),(-16.36,-.68,u),(-15.94,-1.05,u),
                  (-7.28,-1.05,u),(-6.73,-.5,u),(-6.73,4.15,u)],.17,IRON)
    header(m,[(-13.63,5.43,4),(-13.63,6.26,6.46),(-1.64,6.26,6.46),(-1.64,6.26,3)],.22,RUST)
    rubble(m,-14,-11.08,3.7,1.43,F,64,RUBBLE)


def kiosk(m,heavy):
    if not heavy:
        m.box(15.56,1.05,F,7.72,9.73,4.46,CREAM)
        m.box(15.56,1.05,4.7,8.02,10,.33,STONE)
        m.box(15.56,1.05,5.02,7.46,9.36,.12,'776F5C')
        for y in [-1.69,2.87]:
            m.box(19.46,y,1.63,.1,3.19,2.12,SOOT)
            glazed(m,19.55,y,1.63,3.25,2.12,True)
        m.box(13.54,-3.84,1.62,2.58,.13,2.05,BLACK)
        glazed(m,13.54,-3.93,1.62,2.58,2.05)
        personnel_door(m,16.96,-3.94)
    else:
        broken(m,(19.4,-3.84),(19.4,5.91),3.92,CREAM,19)
        broken(m,(11.74,5.93),(19.46,5.93),3.91,CREAM,3)
        broken(m,(11.75,-3.84),(15.25,-3.84),2.51,CREAM,5)
        beam(m,(11.87,-3.79,.8),(18.91,4.65,3.57),.25,IRON)
        for j in range(5):
            a=12+j*1.14
            m.slab(a,a+1.1,-2.91+j*.24,5.67,lambda u,v:1.56+.27*v,.23,STONE)


def canopy(m,heavy):
    for x in [6.9,14.13]:
        for y in [-10.41,-4.55]:
            z=5.73 if not heavy or x<10 else 3.38
            m.box(x,y,F,.32,.31,z,RUST)
            m.box(x,y,F,.69,.73,.72,STONE)
            for s in [-1,1]: beam(m,(x,y,z-1.06),(x+s*.78,y,z+.08),.104,IRON)
    def roof(x): return 6.12 if not heavy else 6.1-.32*(x-6.88)
    for y in [-11.7,-8.04,-3.18]:
        beam(m,(6.33,y,roof(6.33)-.29),(15.61,y,roof(15.61)-.29),.23,IRON)
    for x in [6.44,14.1,15.56]:
        m.box(x,-7.42,roof(x)-.49,.22,8.84,.46,RUST)
    for i in range(14):
        x=6.28+i*.67
        gap=i in [2,3,9] or (heavy and i in [4,6,7,8,10,11])
        z=roof(x+.33)
        y=-11.92 if not gap else -5.83+.82*cos(i)
        sheet(m,x,x+.66,y,-3.04,z,z+.08,['80837A','867A69','A18A72','736456'][i%4])
        if not gap or not heavy:
            m.box(x+.33,-11.91,z-.77,.68,.14,.69,GOLD)
        if gap and not heavy:
            sheet(m,x,x+.66,-11.92,-9.91+.68*sin(i*2),z,z-.61,'967857')
        if m.near:
            for j in range(4):
                a=x+.14*j
                if not gap:
                    m.poly([(a,-11.99,z-.17),(a+.12,-11.99,z-.17),(a+.04,-11.99,z-.29-.38*m.rng.random())],RUST)
    for x in [8.13,12.84]:
        m.box(x,-8.81,F,1.11,.83,1.76,'A37942',.09)
        m.box(x,-8.81,1.89,1.27,.93,.82,CREAM,.09)
        m.box(x,-9.29,2.02,1.01,.038,.55,BLACK)
        m.box(x,-9.31,2.14,.74,.043,.22,'BAC0A0')
        m.box(x,-8.81,2.69,1.31,1.01,.11,IRON)
        if not m.far:
            pts=[(x+.6,-8.79,2.52),(x+.94,-8.85,2.14),(x+1.22,-8.98,.68),
                 (x+1.01,-9.23,.38),(x+.77,-9.27,.43),(x+.54,-9.2,1.83)]
            for a,b in zip(pts,pts[1:]): m.rod(a,b,.06,BLACK)


def farm(add,heavy):
    from chemical_detail import reservoir_trim,forecourt
    for label,x,height,breach in [('West',-13.45,5.48 if heavy else 10.44,True),
                                  ('East',-1.7,7.36 if heavy else 11.04,heavy)]:
        add(label,reservoir,x,height,breach,heavy)
        add(label+'Rim',reservoir_trim,x,height,breach,heavy)
    add('Forecourt',forecourt,heavy)
    add('Stair',stair_wrap,heavy)
    add('Horizontal',day_tank,heavy)
    add('Bund',containment,heavy)
    add('Pumps',canopy,heavy)
    add('Shed',kiosk,heavy)
    if heavy:
        add('Slabs',heap,16.32,2.1,2.25,1.39,94,CREAM)
        add('Impacts',blast_group,[(-7.6,-1.73,1.52,0),(11.1,7.7,3.41,1)])


def farm_bases(m):
    for x in [-13.45,-1.7]:
        m.post((x,6.24,F),(x,6.24,.72),5.44,STONE,end=SOOT,sides=24)
        for j in range(11):
            a=j*.51
            b=a+.39
            def p(t,z): return x+5.1*cos(t),6.24+5.1*sin(t),z
            m.poly([p(a,.71),p(b,.71),p(b,1.24+.46*cos(j)),p(a,1.68+.79*sin(j*2))],RUST)
    for x in [-16,-10.81]: m.box(x,-5.48,F,.78,4.1,1.49,STONE)
    for x in [6.9,14.13]:
        for y in [-10.41,-4.55]: m.box(x,y,F,.68,.78,.68,STONE)
    beam(m,(6.92,-10.33,.97),(13.61,-4.4,.54),.22,IRON)
    beam(m,(-17,-7,.76),(-7.88,-4.43,.94),.21,RUST)


SITES['tank_farm']=dict(
    bounds=(20,13,13.8),builder=farm,colour=STONE,remains=farm_bases,
    stock=[[('A36F38',x,y,F) for x,y in [(-7.96,-9.69),(-9.87,-9.62),(-11.78,-9.57),(-8.57,-8.51),(-10.61,-8.42)]],
           [('36627A',x,y,F) for x,y in [(8.24,-6.58),(10.1,-6.58),(12.02,-6.58),(9.07,-5.52),(10.97,-5.52)]],
           [('6D7139',x,y,F) for x,y in [(16.1,-9.9),(17.91,-9.94),(17.83,-8.87),(16.24,-8.83),(17.06,-7.76)]]],
    bricks=[(-8.36,-9.45),(9.68,-7.21),(16.84,-9.47)],
    scars=[(-13.2,-1.61,2.72,0),(8.86,5.98,3.62,3),(14.7,-5.36,2.06,1),(-15.2,-8.94,1.83,2)],
    walls=[((-19.45,-11.86),(-7.6,-11.86),1.55,(-11.83,-10.14,1.61,.76)),
           ((19.36,-3.79),(19.36,5.72),3.42,(16.15,1.22,2.73,1.84)),
           ((-18.82,12.21),(2.93,12.21),1.34,(-7.55,10.21,1.61,.97))])


def build(root,out,key,level):
    site=SITES[key]
    w,d,h=site['bounds']
    parts=[]
    def add(label,fn,*args):
        parts.append((label,(0,0,0),lambda m:fn(m,*args)))
    if level==2:
        for i,wall in enumerate(site['walls']):
            add('Wall%d'%i,remnants,[wall],site['colour'],33+i)
        add('Impacts',blast_group,site['scars'])
        if 'remains' in site: add('Relics',site['remains'])
        for i,point in enumerate(site['bricks']):
            for j in range(3): add('Bricks%dPile%d'%(i,j+1),brick_pile,point,i,j)
    else:
        site['builder'](add,level==1)
        for i,bay in enumerate(site['stock']):
            assert len(bay)==5
            for j,group in enumerate(bay):
                add('Bay%d%s%d'%(i,'B' if j>=3 else 'A',j%3+1),cargo,*group)
    name='ruined_'+key+('','_damaged','_foundation')[level]
    from chemical_finish import ChemicalFinish
    from chemical_growth import planting
    from chemical_detail import footings
    if level==2:
        add('Footings',footings,key,site)
        if key=='solvent_plant':
            from chemical_detail import mixer_bases
            add('Sockets',mixer_bases)
        elif key=='tank_farm':
            from chemical_detail import skirts
            add('Skirts',skirts)
    def shell(m): paving(m,0,0,w*2-.16,d*2-.16,level)
    growth=planting(key,site,level)
    export(root,out,name,'Chemical','Shell',shell,(w,d,h),wood=True,lamps=False,
           tint_all=True,parts=parts,growth=growth,surfaces=ChemicalFinish(key,level,shell,parts,growth))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    key=sys.argv[sys.argv.index('--kind')+1].removeprefix('ruined_')
    for level in range(3): build(root,out,key,level)
