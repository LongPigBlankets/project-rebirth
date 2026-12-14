"""Modern refinery, 60 x 48 metres. South is -Y. Rebuild with tools/asset-build ruined_refinery."""
from math import cos, sin, tau, pi
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from refinery_growth import vegetation
from factory_ruins import F, beam, pallet, paving, remnants, blast_group, brick_pile, heap

from refinery_finish import RefineryFinish, weather_refinery
from refinery_detail import (BLUE, INK, GOLD, METAL, LIGHT, DEEP, SOOT, WHITE, SLAB, GLASS,
                             RUST, tank_trim, folded_sheet, plant_trim, weathered_bases, yard,
                             tubing as pipe, rim)

BAYS = [(-8,-16), (-8,5), (8,15), (-8,17), (8,-4), (10,-14)]


def cylinder(m,x,y,z,r,h,c,top=None,tip=None):
    m.post((x,y,z),(x,y,z+h),r,c,tip=tip,end=top,
           sides=(32 if m.near else 18 if not m.far else 12) if r>1 else (12 if m.near else 8))


def rail(m,a,b,z):
    x,y=a
    u,v=b
    length=((u-x)**2+(v-y)**2)**.5
    n=max(1,round(length/(1.65 if m.near else 3.5)))
    for i in range(n+1):
        m.box(x+(u-x)*i/n,y+(v-y)*i/n,z,.085,.085,1.1,GOLD)
    for h in ([.53,1.09] if m.near else [1.09]):
        beam(m,(x,y,z+h),(u,v,z+h),.078,GOLD)


def circular_rail(m,x,y,z,r):
    n=20 if m.near else 12 if not m.far else 8
    for i in range(n):
        def pt(j,h):
            return (x+r*cos(tau*j/n),y+r*sin(tau*j/n),z+h)
        if m.near or i%2==0:
            beam(m,pt(i,0),pt(i,1.1),.069,GOLD)
        for h in ([.55,1.1] if m.near else [1.1]):
            beam(m,pt(i,h),pt(i+1,h),.072,GOLD)


def tower(m,x,y,h,r,broken):
    cylinder(m,x,y,F,r+.82,.67,SLAB)
    cylinder(m,x,y,.88,r,h-.88,METAL,SOOT)
    for i in range(1,int(h/2)):
        if not m.far: cylinder(m,x,y,i*2,r+.034,.074,DEEP)
    if not broken:
        cylinder(m,x,y,h,r,.78,LIGHT,tip=r*.66)
        cylinder(m,x,y,h+.78,r*.66,.21,METAL)
        pipe(m,[(x,y,h+.99),(x,y,h+1.8),(x-.6,y,h+2.4),(x-r-1.5,y,h+2.4),
                (x-r-2,y,h+1.85),(x-r-2,y,2),(x-r-1,y,1.6),(x,y,1.6)],.32)
    else:
        for i in range(12):
            a,b=i*tau/12,(i+1)*tau/12
            def p(t,z): return (x+r*cos(t),y+r*sin(t),z)
            def lip(t):
                k=.66+.31*sin(5*t)+.12*cos(3*t)
                return (x+(r-.23*k)*cos(t),y+(r-.23*k)*sin(t),h+k)
            if i in (8,9): continue
            m.poly([p(a,h-.1),p(b,h-.1),lip(b),lip(a)],DEEP if i%4 else RUST)
            if not m.far: beam(m,lip(a),lip(b),.057,RUST)
    for z in range(int(h)-2,3,-6):
        cylinder(m,x,y,z,r+.87,.21,INK)
        cylinder(m,x,y,z+.18,r+.89,.12,GOLD)
        circular_rail(m,x,y,z+.3,r+.82)
    if m.far: return
    # Vertical lap joints and triangular brackets beneath the maintenance decks.
    for i in range(8):
        a=tau*i/8
        u,v=cos(a),sin(a)
        if m.near:
            beam(m,(x+r*u,y+r*v,.92),(x+r*u,y+r*v,h),.031,DEEP)
        for z in range(int(h)-2,3,-6):
            beam(m,(x+r*u,y+r*v,z-.76),(x+(r+.77)*u,y+(r+.77)*v,z),.084,INK)
    for side in (-1,1):
        m.box(x+.26*side,y-r-.21,1,.078,.09,h-1,GOLD)
    if m.near:
        for j in range(int((h-1)/.34)):
            m.box(x,y-r-.21,1+j*.34,.53,.068,.052,GOLD)
        for j in range(4):
            if h-4-j*1.6 < 1.4: break
            u=x+r+.4+j*.34
            pipe(m,[(u,y+.8,1),(u,y+.8,h-4-j*1.6),(x,y+.8,h-4-j*1.6)],.115)


def tank(m,x,ruptured,heavy):
    y=-15.6
    r=4.32
    h=4.3 if heavy else 8.7
    cylinder(m,x,y,F,r+.35,.53,SLAB)
    cylinder(m,x,y,.77,r,h*.56-.77,WHITE)
    cylinder(m,x,y,h*.56,r,.45,BLUE)
    belt=h*.56+.45
    cylinder(m,x,y,belt,r,.04,SOOT)
    cylinder(m,x,y,belt+.04,r-.14,.12,SOOT,'51463D')
    # Two continuous rolled edges meet at the shoulder. Sample the opening
    # more densely at its ends, where the sheet curves back into the wall.
    n=72 if m.near else 48 if not m.far else 24
    centre=-1.74 if x<-20 else -.94
    width=(.72 if x<-20 else 1.04) if heavy else .69
    span=n//2
    def section(i):
        if i<=span:
            t=pi*i/span
            a=centre-width*cos(t)
            s=sin(t) if ruptured and 0<i<span else 0
        else:
            a=centre+width+(tau-width*2)*(i-span)/(n-span)
            s=0
        ripple=.044*sin(11*a)+.017*cos(23*a)+.014*sin(31*a)
        z=h+.81
        drop=(z-belt)*s*((.6 if x<-20 else .83 if heavy else .69)+ripple)
        cut=min(r-.51,s*((3.36 if heavy else 2.46)+.34*sin(3*a)+.17*cos(17*a)+.084*sin(29*a)))
        def point(radius,height):
            return x+radius*cos(a),y+radius*sin(a),height
        # Curl the metal back into the opening. Darken the inside faces.
        shell=[point(r,belt)]
        roof=[point(.32,h+1.08)]
        for u,v in ((.34,.08),(.12,.21),(0,.43),(0,.58)):
            shell.append(point(r-v*s,z-drop-u*(z-belt-drop)))
            roof.append(point(r-cut-u*(r-.32-cut),z+.27*(cut+u*(r-.32-cut))/(r-.32)-v*s))
        return shell,roof,s

    for i in range(n):
        left,right=section(i),section(i+1)
        damage=(left[2]+right[2])*.5
        shades=[WHITE]*4
        if damage>.02:
            shades=['BBAE9D','73645A','443F3D',DEEP] if damage<.43 else ['A69987','6F6257',RUST,SOOT]
        for side in (0,1):
            p,q=left[side],right[side]
            for j in range(4):
                face=[p[j],q[j],q[j+1],p[j+1]]
                if j==3 and not damage: continue
                m.poly(face[::-1] if side else face,shades[j])
        if ruptured and not damage:
            # The glTF materials are double-sided. Recess the inner lining
            # instead of putting a second face on the white outer jacket.
            inner=[left[0][-1],right[0][-1],right[0][0],left[0][0]]
            m.poly([(x+(u-x)*.965,y+(v-y)*.965,w-.06) for u,v,w in inner],SOOT)
        m.poly([left[1][0],right[1][0],(x,y,h+1.09)],WHITE)
        if m.near and damage>.11 and i%3!=2:
            # Metal peeled upward on the roof. Both attachment points sit on
            # the actual deformed lip rather than a second circular outline.
            a,b=left[1][2],right[1][2]
            u,v,w=a
            length=.37+.36*cos(3.82*i)
            tip=(u+(x-u)*length*.29,v+(y-v)*length*.23,w+.13+length)
            m.poly([a,b,tip],RUST if i%2 else 'A69987')
    if ruptured:
        folded_sheet(m,section,span,x,y,belt,heavy)
    if not heavy:
        if ruptured:
            for i in range(18):
                a=centre+width+(tau-2*width)*i/18
                b=centre+width+(tau-2*width)*(i+1)/18
                def guard(angle,dz):
                    sag=max(0,cos(angle-centre)-.46)*2.8
                    return x+(r-.09)*cos(angle),y+(r-.09)*sin(angle),h+.81+dz-sag
                beam(m,guard(a,0),guard(a,1.1),.069,GOLD)
                beam(m,guard(a,1.1),guard(b,1.1),.072,GOLD)
                if m.near: beam(m,guard(a,.55),guard(b,.55),.06,GOLD)
        else:
            circular_rail(m,x,y,h+.81,r-.09)
        cylinder(m,x,y,h+1.08,.53,.32,DEEP)
    if not m.far:
        for z in [1.1,h*.55]:
            cylinder(m,x,y,z,r+.025,.043,'ABB7C1')
        u=x-(3.21 if heavy else 1.74) if ruptured else x
        inlet=y-(max(0,(r-.26)**2-(u-x)**2))**.5
        pipe(m,[(u,inlet,h+.92),(u,y-r-.29,h+1.24),(u,y-r-.61,h+.72),
                (u,y-r-.61,1.38),(u+1,y-r-.61,.89),(u+4.6,y-r-.61,.89)],.139)


def west(m,heavy):
    for x in (-29.4,-10.35):
        m.box(x,-15.6,F,.34,13.85,1.35,SLAB)
    for y in (-22.46,-8.78):
        m.box(-19.9,y,F,19.4,.33,1.35,SLAB)
        if m.near:
            for i in range(9): m.box(-28+i*2,y,F,.17,.42,1.39,DEEP)
    for x in (-27.9,-19,-10.9):
        for y in (-5.7,4.5,14.7):
            m.box(x,y,F,.54,.54,6.7,BLUE)
            m.box(x,y,F,.93,.95,1.15,SLAB)
    for j in range(2 if heavy else 3):
        z=3.4+j*3.3
        for x in (-27.9,-19,-10.9):
            m.box(x,4.5,z,.26,21,.34,INK)
        for y in (-5.7,4.5,14.7):
            m.box(-19.4,y,z,17.6,.46,.35,BLUE)
        if j==2:
            for x in (-27.9,-19,-10.9):
                for y in (-5.7,4.5,14.7): m.box(x,y,6.9,.47,.47,3.4,BLUE)
        if m.far: continue
        m.box(-19.4,-5.8,z,17.6,1.3,.18,DEEP)
        rail(m,(-28,-6.42),(-10.8,-6.42),z+.18)
        # Switchback stairs between the maintenance landings.
        a,b=(-17.6,-12.6) if j%2==0 else (-12.6,-17.6)
        for y in (-7.4,-6.35):
            for dz,c in [(0,INK),(1,GOLD)]: beam(m,(a,y,z-3.1+dz),(b,y,z+.2+dz),.109,c)
            for k in range(5): m.box(a+(b-a)*k/4,y,z-3.1+3.3*k/4,.08,.08,1,GOLD)
        for i in range(15): m.box(a+(b-a)*(i+.5)/15,-6.88,z-3.1+.22*i,.36,1.1,.13,DEEP)


def manifolds(m,heavy):
    # Pipe runs and service bracing break up the open frame at the column bases.
    for j in range(4):
        x=-26.9+1.12*j
        z=3.88+.72*j
        pipe(m,[(x,-8.2,1.1),(x,-8.2,z-.52),(x,-7.7,z),(x,18,z),
                (x+.58,18.56,z),(x+5,18.56,z)],.25)
        if m.far: continue
        y=-4.34+.55*j
        pipe(m,[(-27,y,1),(-27,y,6.82+j*.43),(-26.4,y,7.42+j*.43),
                (-11.9,y,7.42+j*.43),(-11.4,y,6.82+j*.43),(-11.4,y,1)],.184)
    if m.far: return
    for x in (-27.9,-10.9):
        for y in (-5.7,4.5):
            beam(m,(x,y,1.3),(x,y+10.2,6.85),.17,INK)
            beam(m,(x,y+10.2,1.3),(x,y,6.85),.17,INK)
    for i in range(3):
        y=-2.18+6.1*i
        m.box(-13.65,y,F,3,2,1,SLAB)
        m.post((-14.9,y,2),(-12.5,y,2),.85,BLUE,end=INK,sides=12)
        pipe(m,[(-12.5,y,2),(-11.61,y,2),(-11.61,y,5.82),(-16,y,5.82)],.32)
    if not heavy:
        for j in [0,1]:
            y=9+j*1.1
            pipe(m,[(-24,y,16),(-19,y,16),(-18.6,y,15.5),(-18.6,y,10),
                    (-18,y,9.62),(-12,y,9.62),(-12,y,2)],.26)


def torn_bay(m,heavy):
    # The cladding peels away diagonally across the east wing, leaving an
    # irregular charred boundary, tilted window mullions and exposed insulation.
    h=10 if heavy else 15
    for i in range(9):
        y=3+i*2
        for j in range(h//2):
            z=2*j+.38
            loss=2.4+1.72*sin(j*2.37)+j*.51+(2.7 if heavy else 0)
            distance=y-loss
            if distance<0: continue
            burnt=distance<3.35
            c=SOOT if distance<1.5 else '746E67' if burnt else GLASS if j in (2,5) else WHITE
            m.box(29.18,y,z,.39,1.97,1.97,c)
            if burnt and not m.far:
                m.poly([(29.39,y-.92,z),(29.4,y+.64,z+1.9),(29.48,y-2.21,z+.9)],DEEP)
                beam(m,(29.34,y,z),(29.52,y-1.8,z-1.44 if z>2 else .39),.14,INK)
        if not m.far: m.box(29.38,y-1,h*.52,.07,.093,h*.37,DEEP)
    for i in range(7):
        x=18.48+i*1.48
        length=[3.44,2.4,1.7,1.12,2,4.1,5.2][i]
        a=(x-.73,8,h)
        b=(x+.73,8,h)
        p=(x-.78,8-length,h-.26*length)
        q=(x+.67,8-length,h-.42*length)
        tip=(x+sin(i*11),7.5-length,h-1.12*length)
        for face,c in [([p,q,b,a],METAL),([p,tip,q],SOOT if i%3 else LIGHT)]:
            m.poly(face,c)
        if m.near:
            for j in range(4):
                f=(j+.34)/4
                def along(u,v): return tuple(s+(t-s)*f for s,t in zip(u,v))
                beam(m,along(a,b),along(p,q),.045,DEEP)
            beam(m,p,tip,.052,RUST)
            beam(m,q,tip,.037,DEEP)
    if not m.far:
        # Intermittent glazing bars and dislodged sill flashings at the tear.
        for j in (2,5):
            if 2*j>=h: continue
            z=2*j+.38
            for i in range(9):
                y=3+i*2
                if y<5.75+1.72*sin(j*2.37)+j*.51+(2.7 if heavy else 0): continue
                m.box(29.39,y,z-.07,.21,2,.12,DEEP)
                m.box(29.41,y,z+.04,.086,.073,1.91,INK)
                m.box(29.42,y,z+1.39,.086,2,.065,METAL)
                if m.near and (i+j)%3==0:
                    m.poly([(29.397,y-.96,z),(29.397,y-.06,z),(29.397,y-.06,z+.63),
                            (29.397,y-.38,z+.36),(29.397,y-.96,z+1.32)],SOOT)
        for y in (12.68,19.38):
            m.box(29.48,y,F,.18,.19,h,DEEP)
            for j in range(h//3): m.box(29.48,y,1+3*j,.24,.23,.108,RUST)
    for i in range(6):
        x=18.1+i*1.91
        beam(m,(x,1.7,.46),(x-1.3,5,4.3+sin(i*3.8)),.31,DEEP if i%2 else INK)
        if not m.far:
            m.box(x,2,.32,1.73,2.24,.64+sin(i*4)*.39,SLAB)
    if not m.far:
        for j in range(6):
            y=7+j*1.83
            beam(m,(17,y,1),(27,y,h-.67),.26,INK)
            m.post((18,y,2),(27,y,2),.72,METAL,sides=10)


def crossing(m,heavy):
    for x in (-11,11):
        for y in (2.8,8.8):
            m.box(x,y,F,.72,.72,8.1,BLUE)
            m.box(x,y,F,1,1,1.4,SLAB)
            if m.near:
                for j in range(4): m.box(x,y,.5+j*.34,1.04,1.04,.14,GOLD)
    for y in (2.8,8.8):
        for z in (6.45,8.4): m.box(0,y,z,23,.44,.44,BLUE)
        for j in range(12):
            x=-11+j*22/12
            beam(m,(x,y,6.66+1.95*(j%2)),(x+22/12,y,8.61-1.95*(j%2)),.19,INK)
        if not m.far: rail(m,(-11,y),(11,y),8.84)
    for j in range(7):
        m.box(-11+j*22/6,5.8,8.5,.29,6.44,.34,DEEP)
    for j in range(3 if heavy else 5):
        y=3.63+j*1.06
        z=9.34+.32*(j%2)
        if heavy and j==2:
            pipe(m,[(-15,y,z),(-3,y,z),(1,y,z+.95)],.41)
            pipe(m,[(15,y,z),(6,y,z),(3,y,z-1.9)],.41)
        else:
            pipe(m,[(-16,y,3),(-16,y,z-.54),(-15.4,y,z),(14.5,y,z),
                    (15.1,y,z-.59),(15.1,y,3)],.41)
        if m.near:
            for x in range(-10,11,3): m.rod((x,y,z),(x+.12,y,z),.45,DEEP)


def fan(m,x,y,z,tilt=0):
    start=len(m.vertices)
    # Recess the impeller into the casing. Each blade has camber and pitch,
    # and the fans stop at different angles even in the surviving row.
    cylinder(m,x,y,z,2.38,.24,DEEP,SOOT)
    n=28 if m.near else 16 if not m.far else 12
    for i in range(n):
        def pt(j,r,h): return (x+r*cos(tau*j/n),y+r*sin(tau*j/n),z+h)
        m.poly([pt(i,2.38,.19),pt(i+1,2.38,.19),pt(i+1,2.38,.81),pt(i,2.38,.81)],DEEP)
        m.poly([pt(i,2.34,.82),pt(i+1,2.34,.82),pt(i+1,2.34,.22),pt(i,2.34,.22)],SOOT)
    rim(m,x,y,z+.822,2.42,.147,LIGHT,n)
    for i in range(8):
        a=i*pi/4+.36*sin(x+3*y)
        def edge(r,d,h): return (x+r*cos(a+d),y+r*sin(a+d),z+h)
        p,q,s,t=edge(.36,-.26,.55),edge(2.19,.03,.4),edge(2.13,.34,.68),edge(.37,.29,.63)
        if m.far: m.poly([p,q,s,t],'8697A4')
        else:
            u,v=edge(.4,.024,.67),edge(2.2,.19,.59)
            m.poly([p,q,v,u],METAL)
            m.poly([u,v,s,t],'8697A4')
    cylinder(m,x,y,z+.28,.48,.61,DEEP,LIGHT)
    if not m.far:
        cylinder(m,x,y,z+.89,.23,.14,METAL)
        for i in range(6):
            a=i*pi/3
            beam(m,(x,y,z+.94),(x+2.36*cos(a),y+2.36*sin(a),z+.84),.042,INK)
        if m.near:
            rim(m,x,y,z+.91,1.18,.043,DEEP,24)
            rim(m,x,y,z+.87,1.89,.039,DEEP,24)
            for j in range(8):
                a=tau*j/8
                cylinder(m,x+.37*cos(a),y+.37*sin(a),z+.89,.051,.065,RUST)
    if tilt:
        for k in range(start,len(m.vertices)):
            u,v,h=m.vertices[k]
            m.vertices[k]=(u,y+(v-y)*cos(tilt)-(h-z)*sin(tilt),z+(v-y)*sin(tilt)+(h-z)*cos(tilt))


def frame(m,heavy):
    # Hollow south-facing bay with a torn floor and buckled trusses.
    h=10 if heavy else 15
    for j in range(3):
        y=2+j*8.4
        for x in (11,17,23,29):
            tall=h if j or x==11 else (4 if x==23 or heavy else h-2)
            m.box(x,y,F,.49,.54,tall,BLUE)
            m.box(x,y,F,.98,1,1.32,SLAB)
            if j and x<29:
                beam(m,(x,y,1),(x+6,y,h),.22,INK)
    for z in range(5,h+1,5):
        for x in (11,17,23,29):
            m.box(x,11 if x==11 else 13,z-.59,.51,18 if x==11 else 14,.55,BLUE)
        for y in [8,14,19]:
            m.box(20,y,z-.48,18.65,.46,.46,BLUE)
        if heavy and z==h:
            m.box(20,17.33,z-.24,18.7,6.22,.26,SOOT)
            m.box(13.82,11.19,z-.24,6.34,6.06,.26,DEEP)
        else:
            m.box(20,14.3,z-.24,18.7,12.28,.26,DEEP)
        if not m.far:
            rail(m,(10.64,2.1),(10.64,19.9),z)
            rail(m,(10.64,20.24),(29.36,20.24),z)
    m.box(10.99,10.8,h-.3,1.04,18,.31,METAL)
    m.box(14,4.95,h-.26,6.44,6.28,.32,METAL)
    rail(m,(10.8,1.84),(17,1.84),h)
    for y in [4,10,16]:
        for z in range(2,h,5):
            if y==4 and z>2 and heavy: continue
            m.post((12,y,z),(16,y,z),1.13,METAL,end=DEEP,sides=16 if m.near else 8)
            if not m.far:
                for x in [12.25,15.75]:
                    m.post((x,y,z),(x+.16,y,z),1.24,DEEP)
                    m.box(x,y,z-1.75,.25,1.89,1,INK)
            if m.near:
                for j in range(10):
                    m.post((12.62+j*.31,y,z),(12.71+j*.31,y,z),1.158,LIGHT,sides=14)
    for i in range(5):
        x=17.4+i*2.53
        k=1.4+sin(i*3.72)*1.21
        beam(m,(x,8,h),(x+.77,3,h-2-k),.24,INK)
        beam(m,(x+.77,3,h-2-k),(x-.85,2,h-5-k),.15,BLUE)
        if i==2: continue
        for j in range(4):
            a=x-1+j*.56
            m.slab(a,a+.54,3.45+.69*sin(j*4+i),8.15,
                   lambda u,v:h+.07-(8.15-v)*(.32+.23*k+.09*sin(j)),.127,[DEEP,METAL,SOOT,LIGHT][j])
    if heavy: wrecked_fan(m,22,3.55,h-4.4,-.24,1.26,.42)
    else: fan(m,22,3.55,h-4.4,1.02)
    # The opening exposes the fan, broken landings and pipework from the drive.
    for x in (18,27):
        beam(m,(x,2.23,2),(x+1.75,3.14,h-3),.31,BLUE)
        beam(m,(x,2.31,h-3),(x-3.4,3,.72),.19,INK)
    beam(m,(17,2,h),(20.7,1.45,h-5.72),.3,BLUE)
    beam(m,(29,2,h-2),(24.5,2.47,h-6.76),.3,BLUE)


def wrecked_fan(m,x,y,z,angle,tilt,loss):
    """Crushed outer casing with gaps, bent spokes and snapped blades."""
    start=len(m.vertices)
    n=32 if m.near else 20 if not m.far else 12
    def ring(a,offset,height):
        dent=max(0,cos(a-.38))**5
        radius=2.37-.76*dent+.15*sin(a*5)+offset
        return radius*cos(a),radius*sin(a),height+.47*dent+.15*cos(3*a)
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        if cos((a+b)*.5+1.7)>loss: continue
        p,q=ring(a,0,.71),ring(b,0,.71)
        strip=[ring(a,0,0),ring(b,0,0),q,p]
        m.poly(strip,DEEP)
        m.poly([p,q,ring(b,-.19,.75),ring(a,-.19,.75)],METAL)
    cylinder(m,0,0,.21,.45,.67,DEEP,METAL)
    for i,length in enumerate([1.46,.63,2.12,2,.85,0,.78,1.88]):
        a=i*pi/4
        if length==0: continue
        def blade(r,d,h): return r*cos(a+d),r*sin(a+d),h
        end=.48+.39*sin(i*7.9)
        face=[blade(.31,-.4,.51),blade(length,-.08,end),blade(length-.12,.28,end+.16),blade(.32,.19,.45)]
        m.poly(face,'8999A4')
        if length>1: beam(m,(0,0,.3),ring(a,0,.17),.09,INK)
    for i in range(start,len(m.vertices)):
        u,v,w=m.vertices[i]
        t=v*cos(tilt)-w*sin(tilt)
        m.vertices[i]=(x+u*cos(angle)-t*sin(angle),y+t*cos(angle)+u*sin(angle),z+v*sin(tilt)+w*cos(tilt))


def collapsed_deck(m):
    # The two middle bays have lost the floor beneath them. Bent trimmers and
    # collapsed fan housings hang from the remaining deck around the opening.
    for x in [17,22.9,28.9]:
        beam(m,(x,8.15,9.89),(x-.76,11.8,7.75),.23,BLUE)
        beam(m,(x-.76,11.8,7.75),(x,14.16,9.89),.18,INK)
    for i in range(12):
        x=17.22+i*.98
        y=14.16-1.33-.91*cos(7.65*i)
        h=8.7+.93*sin(i*4.35)
        m.slab(x,x+.92,y,14.18,lambda u,v:10+(v-14.18)*(10-h)/(14.18-y),
               .16,[DEEP,SOOT,METAL,INK][i%4])
    wrecked_fan(m,19.65,11.44,8.12,.44,1.13,.48)
    wrecked_fan(m,25.73,11.21,9.19,-.56,.8,.82)
    wrecked_fan(m,14.16,5.15,10.68,-.18,.39,.33)
    wrecked_fan(m,20.27,17.26,10.95,1.11,-.48,.68)
    wrecked_fan(m,26.12,17.72,10.48,2.41,.25,.31)
    for x,y in [(17.9,16.5),(27.2,16.2),(14,6.6)]:
        beam(m,(x-1.23,y,10.1),(x+1.38,y+.78,11.13),.19,DEEP)
        beam(m,(x+1.38,y+.78,11.13),(x+.71,y+1.41,10),.13,INK)


def fan_bank(m,heavy):
    h=10 if heavy else 15
    for y in [11.2,17.32]:
        for x in [14,20,26]:
            if heavy:
                if x!=14: continue
                if y<12:
                    wrecked_fan(m,x,y,h+.51,2.36,.21,.85)
                    continue
            fan(m,x,y,h)
    if not heavy: fan(m,14,5,h)
    if not m.far:
        # Exposed access deck and seams beside the fans.
        for x in (11.18,17,23,28.84):
            a=14.31 if heavy and x>16 else 8.21
            m.box(x,(a+20.24)/2,h+.02,.18,20.24-a,.107,INK)
            for j in range(5):
                v=a+(j+.5)*(20.24-a)/5
                m.box(x,v,h+.11,.29,.084,.087,METAL)
        rail(m,(29.26,14.3 if heavy else 8.4),(29.26,20.25),h)
        for x in ([14] if heavy else [14,20,26]):
            for j in range(4):
                v=8.32+j*.21
                m.box(x,v,h+.03,5.93,.085,.067,METAL)


def office(m,heavy):
    h=4.6 if heavy else 8.4
    # The missing southwest corner exposes the control room floor.
    m.box(22,-5.45,F,14,10.8,4.04,WHITE,.42)
    m.box(22,-5.45,4.23,14.38,11.16,.37,BLUE,.47)
    if not heavy:
        m.box(22,-2.56,4.6,14.22,5.26,2.44,GLASS)
        m.box(25.65,-8.08,4.6,6.92,5.78,2.44,GLASS)
        for i in range(11):
            x=15.57+1.26*i
            if i<5:
                beam(m,(x,-10.97,4.56),(x+.32*sin(i*7),-10.75,5.35+.66*cos(5*i)),.075,DEEP)
                continue
            m.box(x,-11,4.6,.089,.104,2.44,METAL)
            if i in (5,6,9):
                m.box(x+.59,-11.026,4.61,1.12,.038,2.4,SOOT)
                for j in range(4):
                    a=x+.07+j*.255
                    m.poly([(a,-11.06,4.62),(a+.28,-11.06,4.62),
                            (a+.17,-11.06,5.23+.49*sin(i*2+j*3))],METAL)
            elif m.near:
                m.poly([(x+.06,-10.99,4.82),(x+1.15,-10.99,5.74),(x+1.15,-10.99,6.35)],'628494')
        for j in range(8):
            y=-10.32+j*1.37
            m.box(29.13,y,4.6,.11,.083,2.44,METAL)
            if j>=4: m.box(14.87,y,4.6,.11,.083,2.44,METAL)
            if j in (1,2,3):
                m.box(29.14,y+.64,4.6,.12,1.24,2.42,SOOT)
                m.poly([(29.22,y,4.6),(29.22,y+1.21,4.6),(29.22,y+.39,5.47+.35*cos(j))],GLASS)
        for z,d,c in [(7.04,1.01,WHITE),(8.05,.35,BLUE)]:
            m.box(22,-2.56,z,14.36,5.38,d,c)
            m.box(25.65,-8.22,z,7.06,5.94,d,c)
        m.box(22,-2.56,h,14.33,5.37,.09,SLAB)
        m.box(25.65,-8.21,h,7.02,5.93,.09,SLAB)
    else:
        m.box(22,-5.45,h,14.12,10.96,.09,SLAB,.48)
    for x,y in [(26,-7),(26,-3),(21,-3.3)]:
        m.box(x,y,h+.09,2.72,1.84,1.17,METAL,.15)
        cylinder(m,x,y,h+1.26,.72,.12,SOOT)
        if not m.far:
            for j in range(6): m.box(x,y-.93,h+.28+j*.15,2.36,.055,.066,DEEP)
    if not m.far:
        # Jagged remnants of the split glazing and a battered service entrance.
        m.box(29.034,-5.33,F,.12,2.05,3.26,INK)
        m.box(29.115,-5.33,F,.095,1.83,2.99,DEEP)
        m.box(29.18,-5.33,1.76,.049,1.42,1.14,GLASS)
        m.box(29.27,-5.33,3.38,.61,2.37,.14,METAL)
        m.box(29.41,-5.33,F,.93,2.37,.19,SLAB)
        for y in (-9.42,-.78):
            m.box(29.16,y,F,.17,.17,h-.11,DEEP)
            for i in range(3): m.box(29.16,y,.7+i*1.75,.23,.24,.092,RUST)
        if not heavy:
            for z in (4.68,6.31,7.02):
                m.box(29.23,-5.49,z,.092,10.77,.096,DEEP)
                m.box(25.68,-11.095,z,6.92,.078,.096,DEEP)
        if m.near:
            for x,y in [(26,-7),(26,-3),(21,-3.3)]:
                rim(m,x,y,h+1.395,.72,.079,DEEP,16)
                for j in range(4):
                    a=j*pi/4
                    beam(m,(x-.64*cos(a),y-.64*sin(a),h+1.41),(x+.64*cos(a),y+.64*sin(a),h+1.41),.032,LIGHT)
            for i in range(6):
                m.box(24,-19.333+i*.33,F+.155*(i+1)-.045,2,.072,.044,DEEP)
    for x in (18,24.5):
        m.box(x,-10.88,F,4.6,.13,3.81,DEEP)
        if m.near:
            for i in range(16): m.box(x,-11,.48+.21*i,4.55,.12,.044,METAL)
    m.box(16.7,-14.15,F,20.4,6.4,.93,SLAB)
    for x in [7,14,21,26]:
        m.box(x,-16.76,1.17,.25,.25,3.41,BLUE)
        m.box(x,-16.76,1.17,.52,.52,1,GOLD)
        if not m.far:
            for j in range(3): m.box(x,-16.76,1.29+.32*j,.54,.54,.13,SOOT)
        beam(m,(x,-16.76,4.38),(max(6.35,x-.6),-11,4.38),.18,INK)
    for j in range(6): m.box(24,-19.18+j*.33,F,2,.35,.155*(j+1),SLAB)
    for x in (23,25): beam(m,(x,-19.32,1.21),(x,-17.28,2.21),.064,GOLD)
    rail(m,(7,-17.15),(10,-17.15),1.17)
    rail(m,(19,-17.15),(23,-17.15),1.17)


def forecourt(m,heavy):
    # Rip the canopy back in courses, with a twisted fascia and exposed
    # purlins. The hanging sheets stay above the diminishing cargo groups.
    rng=Random(321)
    for i in range(32):
        a=6.25+i*.65
        b=a+.646
        damage=max(0,1-abs(a-16.85)/(6.9 if heavy else 5.1))
        gap=damage*(6.3 if heavy else 5.4)+rng.uniform(-.87,.85)*min(1,damage*4)
        if gap>5.34: continue
        y=-17.42+gap
        slope=damage*rng.uniform(.09,.41)
        def height(u,v): return 4.94-(v+10.62)*(-slope)+.06*sin(i*11)*damage
        c=LIGHT if not damage else METAL if damage<.28 else DEEP if damage<.52 else SOOT
        m.slab(a,b,y,-10.62,height,.15,c)
        if m.near: beam(m,(a,y,height(a,y)),(a,-10.62,4.94),.046,METAL)
        if damage:
            end=y-.31-.8*damage
            z=height(a,y)-damage*rng.uniform(.39,1.71)
            m.slab(a,b,end,y,lambda u,v:z+(v-end)*(height(u,y)-z)/(y-end),.09,c)
        else:
            m.box((a+b)*.5,y,4.55,.65,.22,.32,BLUE)
    # A sheared section of the blue fascia hangs off the surviving canopy.
    beam(m,(11.88,-17.38,4.74),(13.26,-17.67,3.51),.16,BLUE)
    beam(m,(13.26,-17.67,3.51),(15.93,-17.3,3.1),.14,DEEP)
    for j in range(3):
        y=-17.13+2.14*j
        beam(m,(6.36,y,4.62),(13.44,y,4.62),.15,BLUE)
        beam(m,(13.44,y,4.62),(16.7,y-.54,3.41+.32*j),.14,INK)
        beam(m,(19.69,y+.21,3.98),(22.1,y,4.63),.17,DEEP)
        beam(m,(22.1,y,4.63),(27.03,y,4.63),.14,BLUE)
    # Broken concrete against the back wall, with the exposed upper storey
    # dropping into the torn canopy. The upper floor is gone in the heavy ruin.
    m.box(18.59,-8.04,4.61,6.91,5.6,.08,SOOT)
    for i in range(11):
        x=15.15+i*.63
        length=rng.uniform(.46,1.93)+(i/10)**3*3.47
        z=8.49 if not heavy else 4.88
        k=rng.uniform(.22,.76) if not heavy else .07
        m.slab(x,x+.61,-5.19-length,-5.15,lambda u,v:z+(v+5.15)*k,.26,
               SLAB if i>8 else '786F67' if i>6 else SOOT)
        if not m.far:
            beam(m,(x,-5.1,z-.21),(x+.24,-6.12-length,z-.66-length*k),.057,INK)
    if not heavy:
        beam(m,(15,-5.21,7.61),(16.56,-10.85,5.3),.32,BLUE)
        beam(m,(16.56,-10.85,5.3),(22.46,-11,7.52),.31,INK)
        beam(m,(22.4,-11,8.27),(20.36,-11.53,6.54),.18,BLUE)
        beam(m,(18.52,-5.16,7.46),(20.67,-10.7,5.18),.23,DEEP)
    for i in range(42 if m.near else 25 if not m.far else 10):
        x,y=rng.uniform(15.4,21.6),rng.uniform(-10.86,-5.42)
        m.slab(x-.45,x+.46,y-.36,y+.36,lambda u,v:5.07+.31*sin(x*7)+.42*(v-y),.28,
               rng.choice([SLAB,SOOT,DEEP,METAL,'867C72']))
    # A fractured fascia and soot around the surviving corner windows.
    if not heavy:
        for i in range(15):
            t=i/15
            x=22.14+2.56*t
            z=7.04+(1-t)*rng.uniform(.57,1.38)
            m.poly([(x,-11.21,7.04),(x+.19,-11.21,7.04),(x+.21,-11.21,z),(x,-11.21,z-.04)],
                   SOOT if i<7 else '655C56')
        for y in [-10.65,-8.2,-6.78]:
            beam(m,(29.21,y,7.18),(29.22,y+.6,7.7),.056,SOOT)
            beam(m,(29.22,y+.6,7.7),(29.21,y+.31,8.32),.048,SOOT)
    # Fragments spilled out from the loading dock onto the parking bays.
    for i in range(53 if m.near else 23 if not m.far else 7):
        x,y=rng.uniform(12,20),rng.uniform(-19.42,-17.5)
        w=rng.uniform(.11,.54)
        m.slab(x-w,x+w,y-.24,y+.24,lambda u,v:F+.24+.46*(v-y)+.15*sin(i),.09,
               rng.choice([SLAB,SOOT,DEEP,METAL,'867C72']))


def pavement(m,level):
    paving(m,0,0,59.91,47.92,level,compact=True)
    if level==2: return
    # Asphalt through the centre, continuing around to the loading apron.
    m.box(0,0,F,12,47.86,.024,'585858')
    m.box(16.54,-20.62,F,21.08,6.6,.024,'696866')
    for s in (-1,1):
        for j in range(12):
            if (s,j) in [(-1,0),(1,3)] or level and (s,j) in [(-1,5),(1,8),(-1,10)]: continue
            m.box(s*4.37,-22+j*4,F+.026,.19,3.82,.017,GOLD)
        for j in range(7):
            m.box(s*5.77,-19+j*6.5,F+.026,.13,5.19,.017,LIGHT)
        if not m.far:
            for j in range(17):
                y=-17+j*2.19
                m.poly([(s*4.5,y,F+.043),(s*5.63,y+1,F+.043),(s*5.63,y+1.26,F+.043),
                        (s*4.5,y+.26,F+.043)][::s],GOLD)
    for i in range(5): m.box(8+i*4,-20.59,F+.026,.13,5.86,.017,LIGHT)


def road_damage(m,level):
    # Flat, broken patches and branching cracks interrupt the paint. Keep
    # raised lips and chunks out of the centre so the route stays driveable.
    patches=[(-4.2,-20.1,2.56,1.96),(4.52,-10.1,2.53,2.19),(-1.3,-6,1.14,.71),
             (-4.66,4.7,1.82,1.1),(2.3,16,1.48,.81),(15.8,-20,3.66,1.87)]
    if level:
        patches.extend([(-3.6,-.5,3.33,2.6),(3.22,9.8,3.06,2.52),
                        (-4,18.3,2.27,2.8),(.6,-14.66,2.72,1.61),(9,-21.06,2.23,1.84)])
    for index,(x,y,w,d) in enumerate(patches):
        rng=Random(381+index)
        n=28 if m.near else 18 if not m.far else 11
        z=F+.052+.003*(index%3)
        def polar(a,t,dz):
            return (x+cos(a)*w*t,y+sin(a)*d*t,z+dz)
        radius=[rng.uniform(.74,1.27)+.17*sin(3*tau*i/n+index) for i in range(n)]
        rim=[polar(i*tau/n,radius[i],0) for i in range(n)]
        for scale,dz,colours in [(.69,.006,['45413E','413F3E','4B4745']),
                                 (.56,.018,['252628','383531','302D2B']),
                                 (.43,.024,['787064','6D6254','5C534A'])]:
            inner=[polar(i*tau/n,scale*(.16+.84*radius[i]),dz) for i in range(n)]
            for i in range(n):
                m.poly([rim[i-1],rim[i],inner[i],inner[i-1]],rng.choice(colours))
            rim=inner
        for i in range(n):
            m.poly([rim[i-1],rim[i],(x,y,z+.02)],'342F2B')
        for i in range(10 if not m.far else 5):
            a=(i+rng.random())*tau/(10 if not m.far else 5)
            u,v,_=polar(a,.66,0)
            if abs(v)>23.18: continue
            width=rng.uniform(.048,.127)
            for j in range(rng.randint(2,6)):
                b=a+rng.uniform(-.86,.86)
                length=rng.uniform(.22,.51)*w
                p,q=u+cos(b)*length,v+sin(b)*length
                if abs(q)>23.18: break
                def offset(k): return u-k*sin(b),v+k*cos(b),z+.014
                m.poly([offset(-width), (p+width*.78*sin(b),q-width*.78*cos(b),z+.014),
                        (p-width*.78*sin(b),q+width*.78*cos(b),z+.014),offset(width)],'211F1D')
                if j==1:
                    m.poly([offset(-width),offset(width),(u+cos(b+1)*.69,v+sin(b+1)*.69,z+.015)],'2B2625')
                u,v=p,q
                width*=.76
        if m.far: continue
        for j in range(22 if m.near else 7):
            u,v,_=polar(rng.random()*tau,rng.uniform(.55,1.31),0)
            width=rng.uniform(.045,.22)
            m.box(u,v,z+.011,width,width*.8,.034 if abs(u)<3.5 else width*.62,
                  rng.choice(['8E887C','514B47','625D59','2B2B2A']))


def goods(m,i,j):
    x,y=BAYS[i]
    if i==5:
        x+=j*2.67
        z=1.17
    else:
        y+=(j-2)*1.65
        z=F
    pallet(m,x,y,z)
    z+=.16
    if i==4 or (i==3 and j==2):
        for u,v,r,c in [(-.57,-.45,.66,DEEP),(-.45,.45,.52,'C37745'),(.45,.57,.66,DEEP)]:
            m.post((x+u,y,z+.66),(x+v,y,z+.66),r,c,sides=14 if m.near else 8)
    elif i==3 and j>=3:
        m.box(x,y,z,1.27,1.03,.28,INK)
        m.post((x-.61,y,z+.69),(x+.51,y,z+.69),.47,BLUE,end=DEEP,sides=12)
        m.box(x,y,z+1.11,.55,.62,.32,METAL)
    elif i==1 and j>2:
        for dz in [0,.36]:
            for u in [-.44,0,.44]:
                m.rod((x+u,y-.72,z+.21+dz),(x+u,y+.72,z+.21+dz),.205,METAL)
    elif i==2 or (i==5 and j>1):
        m.box(x,y,z,1.35,1.13,1.38,WHITE,.1)
        cylinder(m,x,y,z+1.38,.21,.09,INK)
        if not m.far:
            for k in range(5):
                for s in (-1,1):
                    m.box(x+s*.68,y-.54+k*.27,z,.05,.05,1.38,DEEP)
                    m.box(x-.64+k*.32,y+s*.57,z,.05,.05,1.38,DEEP)
                m.box(x,y,z+.1+k*.31,1.4,1.19,.044,DEEP)
    else:
        for u in (-.34,.34):
            for v in (-.3,.3):
                cylinder(m,x+u,y+v,z,.293,1.05,BLUE if i!=1 else GOLD)
                if not m.far:
                    for h in (.22,.82,1.03):
                        cylinder(m,x+u,y+v,z+h,.306,.035,DEEP)


def foundation(m):
    for x,y,r in [(-24.6,-15.6,4.32),(-15.04,-15.6,4.32),(-18,2,2),(-24,11,1.5)]:
        cylinder(m,x,y,F,r+.4,.33,SLAB)
        cylinder(m,x,y,F+.33,r,.19,DEEP,'635B4C')
    for x in (11,17,23,29):
        for y in (2,10,19):
            m.box(x,y,F,1.24,1.26,.83,SLAB)
            m.box(x,y,F+.83,.5,.54,.85+.57*sin(x+y),INK)
    for i in range(4):
        beam(m,(-22+i*1.36,-6,.63),(-15+i*1.46,7,1.36),.28,BLUE)
        beam(m,(12+i*2,14,1.47),(18+i*2,2,.5),.21,DEEP)
    m.box(20,-14,F,13,6,.45,SLAB)
    wrecked_fan(m,21,9,.64,.58,.12,.47)
    for x in [-26,-13,12,23]:
        for y in [-5,5,17]:
            m.box(x,y,F,.65,9,.37,SLAB)
            beam(m,(x,y-4,.62),(x+1.17,y+3.33,1.16),.19,INK)


def build(root,out,level):
    parts=[]
    def add(name,fn,*args):
        parts.append((name,(0,0,0),lambda m:fn(m,*args)))
    holes=[(-4.78,-20.6,2.08,0),(16.4,-20,1.57,1)]
    add('Yard',yard,level)
    if level==2:
        add('Skirts',weathered_bases)
        holes.extend([(-14,12,3.35,3),(9.82,3.2,2.43,2),(25,15,2.78,1)])
        holes.extend([(17,-6,3.52,0),(-23.78,-13,3.14,1),(-25.7,6,2.06,2)])
        add('Bases',foundation)
        for i,(x,y) in enumerate([(-13,-8),(-20,5),(16,4),(24,18),(-25,16)]):
            add('Scree%d'%i,heap,x,y,3.91,1.7+.38*(i%3),17+i,SLAB)
        walls=[((-29,-22),(-29,-11),2,(-24,-5,3.42,1.55)),
               ((-28,21),(-14,21),3.12,(-18,17,4.1,2.7)),
               ((28,-10),(28,1),4.6,(24,-6,3.56,2.35)),
               ((13,20),(28,20),2.3,(18,14,4.26,2.71))]
        for i,wall in enumerate(walls): add('Wall%d'%i,remnants,[wall],SLAB,81+i)
    else:
        add('Road',road_damage,level)
        holes=[(-4.48,-20.1,1.97,0),(4.7,-10.15,2.04,1),(15.8,-20.05,2.32,3)]
        if level:
            holes.extend([(-14,12,3.35,3),(9.82,3.2,2.43,2),(25,15,2.78,1),
                          (-4.58,-.4,2.03,1),(4.56,10.1,1.84,0),(-4.59,18.3,1.63,2)])
        add('Rack',west,level)
        add('Fittings',plant_trim,level)
        add('Plumbing',manifolds,level)
        add('Cladding',torn_bay,level)
        for i,(x,y,h,r) in enumerate([(-18,2,26,2.23),(-24,11,20,1.67),(-24,-2,15,1.35),(-15,16,17,1.48)]):
            add('Column%d'%i,tower,x,y,[11,7,10,8][i] if level else h,r,level)
        for i,x in enumerate([-24.6,-15.04]):
            add('Tank%d'%i,tank,x,i or level,level)
            add('Skins%d'%i,tank_trim,x,i or level,level)
        add('Bridge',crossing,level)
        add('Hall',frame,level)
        add('Fans',fan_bank,level)
        if level: add('Collapse',collapsed_deck)
        add('Control',office,level)
        add('Forecourt',forecourt,level)
        add('Breach',heap,20.8,3.4,4.1,3.55,55,SLAB)
        if level:
            add('Debris',heap,-20,7,4.36,2.7,82,SLAB)
            add('Spill',heap,15,10,3.66,2.9,27,SLAB)
    for i in range(0,len(holes),3): add('Crater%d'%i,blast_group,holes[i:i+3])
    for i,point in enumerate(BAYS):
        if level==2:
            for j in range(3): add('Bricks%dPile%d'%(i,j+1),brick_pile,point,i,j)
        else:
            for j in range(5): add('Bay%d%s%d'%(i,'B' if j>=3 else 'A',j%3+1),goods,i,j)
    name='ruined_refinery'+('','_damaged','_foundation')[level]
    growth=vegetation(level)
    def shell(m): pavement(m,level)
    export(root,out,name,'Refinery','Shell',shell,(30,24,29),
           wood=level!=2,lamps=False,modern=True,tint_all=True,parts=parts,
           growth=growth,surfaces=RefineryFinish(shell,parts,growth))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    weather_refinery(out)
    for state in range(3): build(root,out,state)
