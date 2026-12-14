"""The five industrial ruins. Metres, +Z up, south (-Y) loading fronts.
Run tools/asset-build ruined_bottling_plant, ruined_foundry, ruined_assembly_works,
ruined_machine_shop_damaged or ruined_textile_mill_damaged.
"""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
from random import Random

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
import factory_growth
from ruined_warehouses import (F, BRICK, IRON, BLACK, EDGE, RUST, GOLD, STONE, PLANK,
                               beam, window, turn, rubble, ivy, crate, pallet)

from factory_weathering import paving, yard, yard_wear

WHITE, SOOT, CEMENT = 'wall_F5ECDC', 'wall_593F35', 'C5B8A2'
BLUE, TEAL, ZINC, GREEN = '53819A', '478B83', 'B9BBB4', '506957'
DARK, COPPER, GLASS = '35332F', 'B96032', '63988C'
# Stock coordinates follow the order of survey sections in the game.
SITES = {
    'machine_shop': ((5,5,7.5), [(-3,2),(-1,-1),(2,2),(2,-2)]),
    'textile_mill': ((15,9,9.4), [(-11,-4),(-4,-3),(4,4),(11,-4)]),
    'bottling_plant': ((12,12,16), [(-6,-9),(-6,0),(1,-8),(7,-7)]),
    'foundry': ((22,18,26), [(-15,-14),(-15,-6),(-6,8),(6,9),(16,9)]),
    'assembly_works': ((30,30,17), [(-18,-15),(18,-15),(-10,19),(10,19),(-18,6),(18,6)])
}



def stains(m,x,y,r,z):
    """A ragged grey-to-black fan of soot and splintered stone around an impact."""
    for j in range(28 if m.near else 11):
        angle=m.rng.uniform(0,tau)
        a,b=r*cos(angle),r*sin(angle)
        l=m.rng.uniform(.68,1.35)
        w=m.rng.uniform(.024,.16)
        def p(t,q): return (x+t*a-q*b,y+t*b+q*a,z+.004)
        m.poly([p(.46,-w),p(l,0),p(.6,w)],m.rng.choice(['514A43','665F57','423A35','826C54']))
        if m.near:
            k=len(m.vertices)
            u,v,_=p(l,0)
            m.box(u,v,z,.17,.136,m.rng.uniform(.1,.26),m.rng.choice([STONE,IRON,'776558']))
            turn(m,k,u,v,angle)


def collapse(m,x,y,w,d,h):
    # One bent strip of roof drapes across the neighbouring collapsed rafters.
    for j in range(2):
        v=y+(j-.5)*d*.91
        beam(m,(x-w*.5,v,h),(x+w*.5,v,.42),.18,RUST)
        beam(m,(x-w*.5,v,h-.37),(x+w*.45,v+.22,.47),.12,IRON)
    if m.far: return
    for i in range(11):
        a=x-w*.5+i*w/11
        b=a+w/11
        if i in (2,6,7): continue
        m.slab(a,b,y-d*.5,y+d*(.36+.16*sin(i*3.73)),
               lambda u,v:.64+(x+w*.5-u)/w*(h-.4),.12,[STONE,IRON,'645046'][i%3])
    for j in range(6):
        beam(m,(x-.44*w+j*.48,y-d*.5,.52),(x+j*.48,y+d*.5,.74),.13,IRON)


def industrial_decay(m,site,level):
    # Snapped trusses, fallen machinery bases and charred beams.
    if site=='assembly_works':
        for s in [-1,1]:
            for j in range(4):
                x,y=s*26,-23+j*10
                rubble(m,x,y,2.22,2.65,F,55,(STONE,IRON,RUST,EDGE))
                if level: stains(m,x,y,2.11,F)
        if level==1:
            collapse(m,-22,4,12,6.7,6.4)
            collapse(m,22,-5,11,7,6.4)
            collapse(m,3,23,12,9,6.1)
            for s in [-1,1]:
                for j in range(5):
                    x,y=14.48*s,-28.61+7.2*j
                    m.box(x,y,F,.39,.51,9.07,IRON)
                    beam(m,(x,y,7.1),(x,y+2,9),.15,RUST)
        if level==0:
            for s in [-1,1]:
                x=s*22
                # Fractured wall around each loading portal.
                for t in [-1,1]:
                    m.box(x+5.74*t,-29.54,F,3.52,.54,6.51,CEMENT)
                    m.box(x+4.11*t,-29.58,F,.48,.66,6.51,STONE)
                m.box(x,-29.55,6.64,15.64,.54,1.83,'BE9043')
                m.box(x,-29.55,11.23,15.64,.52,1,STONE)
                if not m.far:
                    for j in range(34):
                        m.box(x-7.54+j*.45,-29.84,6.72,.103,.134,1.67,'E5B351')
    if site=='foundry':
        for j in range(4):
            x=-6+j*8
            rubble(m,x,5.86,2.47,1.34,F,45,(BRICK,SOOT,IRON,STONE))
            stains(m,x,5.86,1.26,F)
        if level==1:
            collapse(m,-15,-12,11,6.9,4)
            collapse(m,10.6,11.37,12.6,7.3,5.61)
        elif level==0:
            for x in (-5.8,8.8,16.1):
                m.box(x,4.88,F,.81,.78,9,SOOT)
                m.box(x,4.88,F,1.25,1.3,1.21,BRICK)
            m.box(4.18,4.83,8.12,26.88,.52,1.11,SOOT)
            m.box(21.32,11.22,F,.74,12.92,3.11,BRICK)
            from foundry_detail import end_window
            end_window(m)
            m.box(21.32,11.22,7.93,.74,12.92,1.44,SOOT)
    if site=='bottling_plant':
        for i in range(3):
            y=-8+6*i
            rubble(m,9.23,y,1.02,2.51,F,31,(WHITE,STONE,IRON,BLUE))
            stains(m,-7.11,y,1.49,F)
        if level==1:
            collapse(m,-2,1,8,3.4,3.58)
            # The tower lost its upper floor, leaving tiles and a broken rim.
            for a,b in [((3.26,-10.92),(9.74,-10.92)),((9.74,-10.92),(9.74,9.7))]:
                k=len(m.vertices)
                broken(m,a,b,2.46,WHITE)
                for i in range(k,len(m.vertices)):
                    u,v,z=m.vertices[i]
                    m.vertices[i]=(u,v,z+5.65)
            stains(m,6.54,-4,2.17,5.89)
        elif level==0:
            for i in range(8):
                u=-9.72+.74*i
                m.box(u,-10.97,5.88,.71,.42,.15+.58*abs(sin(i*3.753)),WHITE)
            for j in range(3):
                rubble(m,-5.5,-9.65,2.3,.76,5.9,12,(WHITE,STONE,IRON,BLUE))
            m.box(6.58,-10.96,4.45,6.33,.38,.41,BLUE)
    if site=='machine_shop':
        for x,y,r,h,seed in ((3.92,-.41,.8,.68,74),(-3.88,-.06,.75,.61,46),
                             (3.74,3.79,.87,.85,26),(-1.87,3.78,.74,.67,98)):
            heap(m,x,y,r,h,seed,'brick_995134')
        rubble(m,3.2,1,1.33,2.71,F,57,('brick_BB6741','brick_89523A',IRON,STONE))
        stains(m,-2.44,-1.56,1.35,F)
    if site=='textile_mill':
        if level==1:
            for x,y,r,h,seed in [(-13.03,-1.64,1.32,1.14,54),(5.22,-5.64,1.42,1.07,27),
                                 (12.61,4.83,1.69,1.34,64),(-6.17,5.15,1.52,1.16,49)]:
                heap(m,x,y,r,h,seed,'brick_AD6A47')
        for x in [-11,0,10]:
            rubble(m,x,6.23,3.07,1.68,F,47,(WHITE,IRON,RUST,EDGE))
            stains(m,x,6.23,1.55,F)


def pit(m,x,y,r,style):
    """Local clusters of crushed aggregate, offset bowls and split concrete lips."""
    rng=Random(int(3001+931*x+317*y))
    angle=rng.uniform(0,tau)
    squash=(.86,.54,.95,.71)[style]
    depth=(.36,.25,.13,.48)[style]*min(1.1,r/2.25)
    shift=(.1,.38,.18,-.2)[style]
    rim=('705944','52463A','93836A','7F6954')[style]
    core=('211E1B','2B221D','4B3D32','302821')[style]
    def p(a,b,z):
        return (x+r*(a*cos(angle)-squash*b*sin(angle)),
                y+r*(a*sin(angle)+squash*b*cos(angle)),F+z)
    # Directional scorch trails and flakes of pavement. Keep axes and profile
    # stable as detail levels switch.
    n=25 if m.near else 16 if not m.far else 10
    profile=[]
    for i in range(n):
        t=i*tau/n
        scale=.79+.115*sin(t*3+angle)+.07*cos(t*5-angle)+rng.uniform(-.105,.1)
        profile.append((cos(t)*scale,sin(t)*scale,depth*(.56+.29*sin(3*t)+rng.uniform(-.17,.22))))
    bands=[(1.13,.009,None),(.87,.036,('514038','544A40','887A68','58493C')[style]),
           (.66,.08,rim),(.43,.039,'574838' if style!=2 else '746452'),(.24,.019,core)]
    prev=None
    for j,(s,z,c) in enumerate(bands):
        ring=[p(u*s+shift*(1-s),v*s,z+(h if j==2 else 0)) for u,v,h in profile]
        if prev:
            for k in range(n):
                col=c
                if j==2 and k%4==0: col='95856E' if style!=1 else '716051'
                if j==3 and k%5==0: col=core
                m.poly([prev[k-1],prev[k],ring[k],ring[k-1]],col)
        prev=ring
    m.poly(prev,core)
    if m.far: return
    for i in range(18 if m.near else 8):
        t=rng.random()*tau
        a,b=cos(t),sin(t)
        reach=rng.uniform(.9,1.37)
        w=rng.uniform(.03,.125)
        def ray(l,k,z=.012):
            return p(l*a-k*b,l*b+k*a,z)
        m.poly([ray(.5,-w),ray(reach,0),ray(.78,w*.7),ray(.51,w)],rng.choice([rim,'544638','403932']))
        if i%3==0:
            m.poly([ray(.78,.02),ray(1.07,-.105),ray(1.45,.07),
                    ray(1.08,-.061),ray(.83,.055)],'38322B')
        if m.near:
            # Pry up broken edges of the old concrete, with darker torn faces.
            pts=[ray(.57,-w,.09),ray(.89,-w,.035),ray(1.04,w,.022),ray(.64,w,.085)]
            m.solid([pts,[(u,v,z+.058+(depth*.76 if j in (0,3) else 0))
                          for j,(u,v,z) in enumerate(pts)]],IRON,rng.choice([STONE,EDGE,rim]))
            for j in range(2):
                u,v,z=ray(rng.uniform(.85,1.36),rng.uniform(-.09,.09))
                start=len(m.vertices)
                m.box(u,v,F,.12+rng.random()*.19,.17,rng.uniform(.07,.23),rng.choice([IRON,STONE,rim]))
                turn(m,start,u,v,t)


def yard_scars(m,site):
    # Shallow, traffic-worn depressions in the open court stay flush enough
    # for vehicles. Keep the larger banks of broken masonry inside the halls.
    holes=[(-7,1.42,3.42,1),(7,-16,3.74,2),(-9,-21,1.62,0)] if site=='assembly_works' else [(10,-3,2.61,2),(3,-9,1.9,1)]
    blast_group(m,holes)
    m.vertices[:]=[(x,y,.161+(z-F)*.21) for x,y,z in m.vertices]


def blast_group(m,holes):
    for x,y,r,style in holes:
        pit(m,x,y,r,style)


def heap(m,x,y,r,h,seed,brick):
    """An asymmetric mound with larger fallen slabs, ripped sheet and tangled bars."""
    rng=Random(seed)
    tones=[STONE,'A59987','736959','5B554D','807668',brick]
    rot=rng.uniform(0,tau)
    def local(a,b,z):
        return (x+r*(a*cos(rot)-b*sin(rot)),y+r*(a*sin(rot)+b*cos(rot)),F+z)
    # Use the same low mass and silhouette at every distance.
    n=14
    base=[]
    shoulder=[]
    top=[]
    for i in range(n):
        t=tau*i/n
        u,v=cos(t)*rng.uniform(.8,1.16),sin(t)*rng.uniform(.6,.95)
        base.append(local(u,v,0))
        shoulder.append(local(.61*u+.13,.58*v,h*rng.uniform(.31,.68)))
        top.append(local(.27*u+.19,.28*v+.06,h*rng.uniform(.73,1)))
    for lo,hi in [(base,shoulder),(shoulder,top)]:
        for i in range(n):
            m.poly([lo[i-1],lo[i],hi[i]],rng.choice(tones[2:5]))
            m.poly([lo[i-1],hi[i],hi[i-1]],rng.choice(tones))
    m.poly(top,tones[3])
    # Tilted chunks have exposed aggregate sides and a flatter cast face.
    for j in range(53 if m.near else 16 if not m.far else 5):
        t=rng.uniform(0,tau)
        d=rng.uniform(.15,.98)
        length=(.29 if j<6 else .12)*rng.uniform(.65,1.22)
        u,v=.13+d*cos(t)*.87,d*sin(t)*.73
        z=max(.015,h*(.92-d))
        angle=rng.random()*pi
        outline=[]
        for i in range(5):
            a=cos(tau*i/5)*length
            b=sin(tau*i/5)*length*.63
            outline.append(local(u+a*cos(angle)-b*sin(angle),v+a*sin(angle)+b*cos(angle),max(.0,z+a*h*.64)))
        m.solid([outline,[(a,b,c+length*r*.42) for a,b,c in outline]],
                rng.choice(tones[2:]),rng.choice(tones))
    for j in range(3 if m.far else 6):
        a=rng.uniform(-.72,-.49)
        b=rng.uniform(.46,.88)
        v=rng.uniform(-.34,.23)
        beam(m,local(a,v,.21),local(.13,v+.11,h+.17),.103 if j<3 else .065,RUST if j%2 else IRON)
        beam(m,local(.13,v+.11,h+.17),local(b,v+.25,.32+j*.16),.108 if j<3 else .064,IRON)
    if m.far: return
    if seed%2:
        for j in range(7):
            u=-.41+j*.092
            a=local(u,-.51,h*.21)
            b=local(u+.12,.03,h+.21)
            c=local(u+.21,.47,h*.6)
            for start,end in [(a,b),(b,c)]:
                beam(m,start,end,.075 if j%2 else .046,RUST)
                m.poly([start,local(u+.09,-.51,h*.21),local(u+.21,.03,h+.21),end]
                       if start==a else [start,local(u+.21,.03,h+.21),local(u+.3,.47,h*.6),end],
                       '776558' if j%2 else '8B7662')
    if m.near:
        for j in range(16):
            v=rng.uniform(-.34,.32)
            apex=local(.16,v,h+rng.uniform(.23,.78))
            m.rod(local(-.22,v*.8,.16),apex,.029,RUST)
            m.rod(apex,local(.4,v+.07,h+.18),.027,RUST)


# Outside wall remnants and linked piles follow the original heavily loaded
# parts of the structure. Keep salvage positions and the two open yards clear.
RELICS={
    'textile_mill': [
        ((-14.53,1),(-14.53,8.4),3.6,(-11.64,5.54,2.54,1.55)),
        ((5,8.47),(13.8,8.47),3.15,(10.1,5.61,2.47,1.62)),
        ((14.48,-6),(14.48,.5),1.94,(12.31,-1.5,1.77,1.24))],
    'bottling_plant': [
        ((-9.71,3),(-9.71,11),4.7,(-8.52,7.95,2.66,2.07)),
        ((3.4,11.35),(9.82,11.35),3.35,(8.71,8.29,2.54,1.57)),
        ((9.77,-7),(9.77,2),3.2,(8.53,-1.12,2.64,1.45))],
    'foundry': [
        ((-21.51,-16.5),(-21.51,-6),4.71,(-18.86,-9.37,2.62,1.86)),
        ((-21.51,6.1),(-21.51,17.3),5.2,(-16.34,14.14,3.25,2.57)),
        ((-14.7,17.53),(-4.4,17.53),3.38,(-10.43,13.51,3.26,1.72)),
        ((9,17.53),(20.7,17.53),5.32,(15.51,13.6,3.09,2.12)),
        ((21.46,5.1),(21.46,16.4),3.92,(19.2,8.2,2.18,1.51))],
    'assembly_works': [
        ((-29.47,-27),(-29.47,-16),5.82,(-25.55,-23.4,3.43,2.31)),
        ((-29.47,-9),(-29.47,5.4),4.7,(-26.25,-2.8,3.06,2.11)),
        ((-29.47,16),(-29.47,28.6),5.4,(-24.57,20.1,4.3,2.66)),
        ((-22.8,29.48),(-7.1,29.48),4.69,(-13.4,25.6,3.74,1.92)),
        ((2,29.48),(10,29.48),3.55,(6.72,26.2,2.86,1.94)),
        ((16.2,29.48),(29,29.48),6.03,(23.4,24.32,4.84,2.87)),
        ((29.45,-13),(29.45,1),5.72,(25.66,-7.06,3.66,2.38)),
        ((29.45,-28),(29.45,-18),4.31,(25.65,-25.17,3.51,2.06)),
        ((14.49,3),(14.49,12),4.36,(18.45,9.45,3.47,2.31))]}


def remnants(m,items,colour,seed):
    for j,(a,b,h,mound) in enumerate(items):
        index=seed+j
        broken(m,a,b,h,colour,index)
        x,y=a if index%2 else b
        m.box(x,y,F,.68,.69,h*.8,colour)
        if not m.far:
            for step in [-.16,0,.19]:
                m.rod((x+step,y,F+h*.8),(x+step+.11,y+.07,F+h*.8+.66),.043,RUST)
        heap(m,*mound,seed=index,brick=colour)


def debris(m,rect,damage,brick,fixed_ivy=True):
    x,y,w,d=rect
    tones=(brick,STONE,EDGE,'6F5A48','53493E')
    for i in range(int((w+d)*(.36 if damage else .16))):
        u=x+m.rng.uniform(-1,1)*(w/2-1.35)
        v=y+m.rng.uniform(-1,1)*(d/2-1.35)
        rubble(m,u,v,1.1,1.1,F,18,tones)
        if damage and not m.far:
            k=len(m.vertices)
            m.box(u,v,F,.93,.53,m.rng.uniform(.22,.55),m.rng.choice(tones))
            turn(m,k,u,v,m.rng.random()*pi)
            if m.near:
                beam(m,(u-1,v-.53,F+.16),(u+1,v+.5,F+.69),.091,RUST)
    if fixed_ivy and not m.far:
        for i in range(int(w/4)):
            ivy(m,x-w*.42+i*3.5,y+d*.5-.58,.81)


def broken(m,a,b,h,c,seed=0):
    """Jagged masonry, exposed ties and brick courses."""
    x,y=a
    u,v=b
    n=max(3,int((abs(u-x)+abs(v-y))/(2.15 if m.far else 1.04 if not m.near else .43)))
    for i in range(n):
        t=(i+.5)/n
        s=seed+t*13.7
        z=round((.18+h*(.44+.26*sin(s)+.16*cos(s*2.2)+.13*sin(i*3.9)))*6)/6
        z=max(.18,z)
        X,Y=x+(u-x)*t,y+(v-y)*t
        w,d=abs(u-x)/n or .44,abs(v-y)/n or .44
        m.box(X,Y,F,w,d,z,c)
        if m.near and i%2==0:
            m.box(X,Y,F+z,w*.88,d*.86,.108,STONE if c!=BRICK else 'AF6444')
            if i%6==0: m.rod((X,Y,F+z),(X+.13,Y-.17,F+z+.61),.029,RUST)


def foundations(m,rect,colour):
    x,y,w,d=rect
    a,b=x-w/2+.34,x+w/2-.34
    l,r=y-d/2+.34,y+d/2-.34
    for i,(p,q) in enumerate([((a,l),(a,r)),((a,r),(b,r)),((b,r),(b,l)),
                              ((a,l),(x-w*.18,l)),((b,l),(x+w*.19,l))]):
        broken(m,p,q,1.14 if i<2 else .74,colour,i*3)
    if not m.far:
        for side in [-1,1]:
            for k in range(1,int(d/4)):
                cy=l+k*4
                m.box(x+side*(w/2-1),cy,F,1,1,.56,STONE)
                m.box(x+side*(w/2-1),cy,F+.56,.53,.54,.37,RUST)


def glazed(m,x,y,z,w,h,side=False):
    k=len(m.vertices)
    window(m,x,y,z,w,h,IRON,max(3,int(w/.74)))
    if side: turn(m,k,x,y,pi/2)


def rail(m,a,b,z):
    if m.far: return
    x,y=a
    u,v=b
    for h in [.48,1.05]:
        beam(m,(x,y,z+h),(u,v,z+h),.063,RUST)
    n=max(1,round((abs(x-u)+abs(y-v))/1.7))
    for j in range(n+1):
        m.box(x+(u-x)*j/n,y+(v-y)*j/n,z,.072,.072,1.07,IRON)


def bottling(m,heavy):
    from bottling_detail import windows
    # Two reinforced decks under the surviving tiled service tower.
    m.box(0,11.53,F,20,.48,10.7 if not heavy else 5.6,WHITE)
    m.box(-9.79,5,F,.48,12.9,5.6,WHITE)
    if heavy:
        broken(m,(-9.8,-11.5),(-9.8,-1.4),3.5,WHITE)
        broken(m,(-9.6,11.53),(9.6,11.53),8.4,WHITE)
        broken(m,(9.7,-11.4),(9.7,11),4.4,WHITE,2)
    else:
        for j in range(3):
            y=-7.4+7.4*j
            m.box(9.8,y,F,.46,7.42,6.72,WHITE)
            m.box(9.8,y,10,.46,7.42,1,WHITE)
            m.box(9.8,y+3.42,6.94,.46,.65,3.1,WHITE)
            windows(m,9.8,y,7.01,6.72,2.95,True)
    for x in [-9.7,-3.2,3.2,9.7]:
        for y in [-10.95,-2,5,10.96]:
            if heavy and y<0 and x<9: continue
            m.box(x,y,F,.62,.62,5.29,WHITE)
            m.box(x,y,1.3,.65,.65,.76,BLUE)
    m.box(0,7.8,5.46,20,7.46,.43,CEMENT)
    m.box(6.46,-3.53,5.46,7.11,15.22,.43,CEMENT)
    if heavy:
        broken(m,(3.2,-10.9),(9.8,-10.9),2.9,WHITE)
        for x,y in [(3.2,-10.8),(3.2,-1.79),(-9.6,4.22)]: m.box(x,y,F,.52,.52,5.26,WHITE)
        beam(m,(-9.6,4,5.51),(-4,-6,.42),.29,IRON)
    else:
        m.box(-3.54,.34,5.46,12.92,7.5,.43,CEMENT)
        m.box(-6.6,-7.26,5.46,6.8,7.22,.43,CEMENT)
        m.box(-.02,-10.96,4.84,20,.46,.86,WHITE)
        m.box(6.45,-10.96,5.47,7.11,.46,1.6,WHITE)
        m.box(6.45,-10.98,5.69,7.16,.5,.68,BLUE)
        for x in [3.31,9.66]:
            m.box(x,-10.96,7,.68,.46,4,WHITE)
        windows(m,6.47,-10.96,7.06,5.62,2.93)
        m.box(6.45,-10.96,10,7.11,.46,1.11,WHITE)
        m.box(6.45,-3.56,10.93,7.24,15.25,.36,STONE)
        rail(m,(-9.75,-10.64),(-3.48,-10.64),5.89)
        rail(m,(-3.38,-10.64),(-3.38,-3.44),5.89)
        rail(m,(-3.38,-3.44),(2.86,-3.44),5.89)
        rail(m,(3,-10.88),(3,3.98),11.29)
        rail(m,(3,-10.88),(9.9,-10.88),11.29)
    if not heavy:
        m.box(9.827,.05,5.69,.491,22.36,.68,BLUE)
        if not m.far:
            for x in [-9.78,-3.31,3.29,9.68]:
                for j in range(9):
                    m.box(x+.11*sin(j*5),-11.296,.52+.42*j,.29,.031,.198,
                          'A39180' if j%3 else 'BFB49D')
            for j in range(10):
                m.box(3.26+j*.68,-10.91,11.29,.65,.47,.23+.21*sin(j*2.46),WHITE)
            for j in range(8):
                y=2.93-j*1.73
                m.box(6.44,y,11.3,6.29,.085,.065,IRON)
            m.box(7.98,-3.4,11.31,1.76,2.62,.62,IRON)
            m.box(7.98,-3.4,11.93,1.92,2.74,.15,ZINC)
            for x in [-8.85,-8.21]:
                m.rod((x,-9.4,6.03),(x,-9.4,8.46),.12,RUST)
                m.rod((x,-9.4,8.46),(x,-7.17,8.46),.12,IRON)
    # Service stair with a surviving landing against the long wall.
    for x in [10.23,11.68]:
        beam(m,(x,-10.8,.45),(x,-2.2,5.73),.13,IRON)
        beam(m,(x,-10.8,1.44),(x,-2.2,6.72),.06,RUST)
        m.box(x,-1,F,.16,.16,5.5,IRON)
    if not m.far:
        for i in range(29):
            m.box(10.95,-10.8+i*.3,.42+i*.184,1.53,.32,.096,STONE)
            if i%4==0: m.box(11.68,-10.8+i*.3,.42+i*.184,.06,.06,1.06,RUST)
    m.box(10.95,-1.16,5.61,1.53,2.05,.28,IRON)
    rail(m,(11.68,-2.2),(11.68,-.22),5.89)


def brick_pile(m,point,i,j):
    """Small piles of reusable masonry in the former survey bays."""
    x,y=point
    x+=(j-1)*.79
    start=len(m.vertices)
    colours=['864A35','A1543B','94412F','B26648','AF7256']
    rows=2+(i+j)%3
    if m.near:
        for k in range(rows):
            for t in range(3):
                for b in range(2):
                    if k==rows-1 and b==1 and (i+t+j)%2: continue
                    m.box(x+(b-.5)*.315+(k%2)*.052,y+(t-1)*.167,F+k*.115,
                          .298,.152,.112,colours[(k*7+t+b+j)%5])
    else:
        m.box(x,y,F,.62,.5,rows*.115,colours[j])
    turn(m,start,x,y,sin(7*i+5*j)*.19)


def cargo(m,site,level,i,j):
    # Three diminishing groups of materials and two groups of powered equipment.
    x,y=SITES[site][1][i]
    if level==0:
        # Leave the process machinery visible through the collapsed front bays.
        if site=='bottling_plant':
            x,y=[(5.85,-9.98),(-6,0),(-5.33,-5.81),(6.13,-2.51)][i]
        if site=='assembly_works':
            x,y=[(-26,-17),(26,-17),(-10,19),(10,19),(-26,6),(26,6)][i]
        if site=='foundry' and i==1: x,y=-18.4,-10.4
    scale=.62 if site=='machine_shop' else 1 if site=='textile_mill' else 1.38
    if level==1: scale*=.83
    equipment=j>=3
    if equipment:
        y+=scale*1.54
        x+=scale*(j-3.5)*1.83
    else:
        x+=scale*(j-1)*1.58
    z=.16
    pallet(m,0,0,0)
    if equipment and i in {'machine_shop':[1],'textile_mill':[1,2,3],'bottling_plant':[0,2,3],
                           'foundry':[2,3],'assembly_works':[0,1,2,3,4]}[site]:
        m.box(0,0,z,1.25,.96,.17,IRON)
        m.box(-.46,0,.31,.33,.92,.81,GREEN,.06)
        m.post((-.34,0,.78),(.53,0,.78),.42,GREEN,sides=12)
        m.post((.53,0,.78),(.72,0,.78),.18,IRON)
        if m.near:
            for k in range(8):
                a=k*pi/4
                m.box(.09,.41*sin(a),.75+.41*cos(a),.83,.086,.076,'839481')
            m.box(-.4,0,1.12,.46,.48,.24,ZINC)
    elif i==(3 if site in ('bottling_plant','foundry') else 2):
        for a,b,r,c in [(-.48,-.39,.59,PLANK),(-.39,.39,.48,COPPER),(.39,.48,.59,PLANK)]:
            m.post((a,0,.75),(b,0,.75),r,c,sides=12)
        if m.near:
            for k in range(9):
                u=-.37+.088*k
                m.post((u,0,.75),(u+.024,0,.75),.49,'8D482D',sides=12)
    elif site=='bottling_plant' and i==0:
        for k in range(2+j%2):
            m.box(0,0,z+k*.46,1.37,1.02,.42,TEAL)
            if m.near:
                for l in range(5): m.box(-.52+.26*l,-.51,z+k*.46+.12,.16,.02,.17,DARK)
        if not m.far:
            t=z+(2+j%2)*.46
            for a in range(5):
                for b in range(3):
                    u,v=-.51+.25*a,-.32+.32*b
                    m.post((u,v,t-.06),(u,v,t+.23),.106,GLASS)
                    m.post((u,v,t+.23),(u,v,t+.35),.05,'85AC93')
    elif site=='textile_mill' and i==0:
        for a,b in [(-.29,.48),(.29,.48),(0,.98)]:
            m.post((a,-.55,b),(a,.55,b),.29,'DACBB4',sides=12)
            m.post((a,-.58,b),(a,-.55,b),.072,PLANK)
    elif site=='foundry' and i<2 or site=='assembly_works' and i==5 or site=='machine_shop' and i==3:
        for k in range(4+j):
            for l in range(3 if m.near else 1):
                m.box((l-1)*.44 if m.near else 0,0,z+k*.19,.418 if m.near else 1.31,1,.17,'767875',.023)
        for s in [-1,1]: m.box(0,s*.31,z,1.33,.06,.19*(4+j),BLACK)
    else:
        crate(m,0,0,z)
        if level==0 and j==1: crate(m,0,0,z+.92)
    m.vertices[:]=[(x+u*scale,y+v*scale,F+w*scale) for u,v,w in m.vertices]


def floor(m,rect,level):
    x,y,w,d=rect
    paving(m,x,y,w-.18,d-.18,level)


def build(site,level):
    bounds,stock=SITES[site]
    w,d,_=bounds
    rects=[(0,0,w*2,d*2)]
    colour=WHITE
    holes=[[(1,-2,3.7,3),(-4.7,2.4,1.65,2),(5.7,5.31,2.4,1),(4.7,2.12,.96,0)]]
    if site=='machine_shop':
        colour=BRICK
        holes=[[(.3,.5,2.32,0),(-2.6,-2.45,1.24,1)]]
    if site=='textile_mill':
        holes=[[(-8,2.4,1.87,2),(.3,-2.8,3.8,0),(7.33,-.2,2.41,1)]]
    if site=='foundry':
        colour='wall_9D5741'
        rects=[(0,11,44,14),(-15,-7,14,22)]
        holes=[[(-3.1,12,3.5,3),(10.2,10,2.75,1),(4.24,13.62,1.1,2)],[(-13.55,-9,3.19,0),(-11.3,-4.78,1.45,1)]]
    if site=='assembly_works':
        colour=CEMENT
        rects=[(0,22,60,16),(-22,-8,16,44),(22,-8,16,44)]
        holes=[[(-17.4,19,3.16,1),(-2.88,22,5.02,3),(14.85,22.1,2.61,0),(13.35,25.44,1.32,2)],
               [(-21,-18.79,3.17,2),(-21.6,-10,1.91,1),(-23.31,4.26,3.74,0)],
               [(21,-12.08,4.17,3),(23.87,6.14,3.55,1),(19.18,-22,2.31,2),(21.68,-20.31,1.42,0)]]
    parts=[]
    def add(name,fn,*args):
        parts.append((name,(0,0,0),lambda m:fn(m,*args)))
    for i,rect in enumerate(rects):
        add('Apron'+str(i),floor,rect,level)
        if site not in ('machine_shop','textile_mill'):
            add('Rubble'+str(i),debris,rect,level,colour,site not in ('bottling_plant','foundry','assembly_works'))
        if level==2:
            add('Scars'+str(i),foundations,rect,colour)
            add('Impacts'+str(i),blast_group,holes[i])
    if site in ('assembly_works','foundry'):
        add('Yard',yard,site=='foundry',level)
        add('Tracks',yard_wear,site=='foundry',level)
    add('Debris',industrial_decay,site,level)
    if site=='textile_mill':
        import ruined_textile_mill as textile
        if level==1:
            textile.weather_mill(out)
            add('BentRoof',textile.damaged_roof)
            add('Frames',textile.seized_looms)
        add('Wreckage',textile.wreckage,level)
    if site=='machine_shop':
        import ruined_machine_shop as workshop
        add('Wreckage',workshop.wreckage,level)
        if level==1: add('Workshop',workshop.collapsed,broken)
    if site=='assembly_works':
        import works_detail as works
        if level==0: works.weather_works(out)
        add('Pools',works.yard_water,level)
        if level:
            add('Wreckage',works.fallout,level)
            add('Twisted',works.scars,level)
        if level==1: add('Fracture',works.fracture)
    if site=='foundry':
        import foundry_detail as ironworks
        if level==0: ironworks.weather_foundry(out)
        add('Wreckage',ironworks.fallen,level)
    if site=='bottling_plant':
        import bottling_detail as plant
        tanks=factory_growth.BOTTLING_TANKS[level]
        if level==0: plant.weather_plant(out)
    if level==2:
        if site=='bottling_plant': add('Remains',plant.footings)
        else: add('Remains',fragments,site)
        if site in ('assembly_works','foundry'): add('YardScars',yard_scars,site)
        walls=RELICS.get(site,[])
        for k in range(0,len(walls),3):
            add('Collapse'+str(k),remnants,walls[k:k+3],colour,41+k)
    elif site=='bottling_plant':
        add('TankHouse',bottling,level)
        add('WashHouse',plant.wash_house,level)
        add('Services',plant.services,level)
        for i,axis in enumerate(tanks): add('Vessel'+str(i),plant.tank,*axis)
        add('Vessels',plant.headers,level)
        add('Line',plant.filling,level)
        if level==0:
            for j in range(3): add('BayBottles'+str(j+1),plant.bottles,j)
    else:
        other_buildings(add,site,level)
    for i in range(len(stock)):
        if level==2:
            for j in range(3): add('Bricks%dPile%d'%(i,j+1),brick_pile,stock[i],i,j)
        else:
            for j in range(5): add('Bay%d%s%d'%(i,'B' if j>=3 else 'A',j%3+1),cargo,site,level,i,j)
    name='ruined_'+site+('','_damaged','_foundation')[level]
    _,_,shell=parts.pop(0)
    growth=factory_growth.BUILDERS[site](level)
    surfaces=None
    if site=='textile_mill': surfaces=textile.MillFinish(shell,parts,growth)
    if site=='machine_shop': surfaces=workshop.ShopFinish(shell,parts,growth)
    if site=='bottling_plant': surfaces=plant.BottlingFinish(shell,parts,growth,tanks)
    if site=='assembly_works': surfaces=works.WorksFinish(shell,parts,growth)
    if site=='foundry': surfaces=ironworks.FoundryFinish(shell,parts,growth)
    export(root,out,name,site.title().replace('_',''),'Shell',shell,bounds,wood=True,lamps=False,
           wall_map=None if surfaces else root/'assets/buildings/ruins/warehouse_brick.png',
           tint_all=True,parts=parts,surfaces=surfaces,
           growth=growth)


def foundry_wall(m,side,heavy):
    from foundry_detail import arch, glazing
    k=len(m.vertices)
    bays=4 if side else 6
    y,w=(-21.51,8.62) if side else (17.51,7.16)
    for i in range(bays):
        x=-w*bays*.5+w*(i+.5)
        if heavy and i not in ([1,3] if side else [0,1,4]):
            broken(m,(x-w*.5,y),(x+w*.5,y),4.58,BRICK,i)
            continue
        m.box(x,y,F,w,.58,3.21,BRICK)
        m.box(x,y,7.37,w,.58,1.6,SOOT)
        for sign in [-1,1]:
            m.box(x+sign*(w*.25+1.15),y,3.45,w*.5-2.3,.62,3.92,BRICK)
            m.box(x+sign*(w*.5-.3),y,F,.61,.95,9.06,SOOT)
        if not m.far:
            glazing(m,x,y,3.5,4.56,3.87,6)
            arch(m,x,y,5.6,2.24)
            m.box(x,y,3.28,5.02,.86,.22,STONE)
            m.box(x,y,8.64,w,.81,.16,BRICK)
    if side: turn(m,k,0,0,-pi/2)


def roof_bay(m,x,y,width,length,heavy,side=False):
    from foundry_detail import roofing
    k=len(m.vertices)
    e=9.25
    def z(u,v): return e+2.97*(1-abs(u-x)/(width*.5))
    count=round(length/5.5)
    for i in range(count+1):
        v=y+(i/count-.5)*length
        if heavy and i%3!=1: continue
        beam(m,(x-width/2,v,e),(x+width/2,v,e),.235,IRON)
        for sign in [-1,1]:
            a=x+sign*width/2
            beam(m,(a,v,e),(x,v,e+2.97),.24,PLANK)
            m.box(a,v,F,.43,.46,e,SOOT)
            if m.far: continue
            beam(m,(x,v,e),(a*.5+x*.5,v,e+1.48),.15,IRON)
            beam(m,(x,v,e),(x,v,e+2.97),.12,IRON)
            m.box(a,v,F,.88,.89,1.32,BRICK)
        if m.near:
            for a in [x-width/2,x+width/2]:
                for s in [-.23,.23]: m.box(a+s,v,F,.105,.56,e,IRON)
    if not heavy:
        for u in [x-width/2,x,x+width/2]:
            beam(m,(u,y-length/2,z(u,0)),(u,y+length/2,z(u,0)),.24,IRON)
    roofing(m,x,y,width,length,heavy,side)
    if side: turn(m,k,0,0,-pi/2)


def forge(m,heavy):
    from foundry_detail import arch
    if not heavy:
        m.box(-15,-17.29,7.48,13.51,.62,1.94,SOOT)
        for x in [-21.18,-8.81]:
            m.box(x,-17.29,F,1.16,.88,9.04,BRICK)
        m.box(-19.8,-17.27,F,2.64,.62,7.28,BRICK)
        m.box(-10.2,-17.27,F,2.64,.62,7.28,BRICK)
        arch(m,-15,-17.28,5.32,3.37)
    else:
        broken(m,(-21.4,-17.5),(-8.53,-17.5),2.71,BRICK)
        for x in [-6,6,13]:
            beam(m,(x,4.69,.41),(x+4.42,14,3),.29,PLANK)
    if not heavy:
        for x in [-6.42,1.75,10.18,18]:
            for j in range(3):
                beam(m,(x,5,.4),(x+2.36,7.44,1+.53*j),.14,PLANK)
        for j in range(3):
            m.box(8.6+j*1.14,4.68,F,1.13,.51,1.1+j*.34,SOOT)


def roof_fittings(m,x,y,length,side):
    """Rusted purlins cross the holes. Continuous eaves carry cut-off downpipes."""
    start=len(m.vertices)
    n=round(length/7.2)
    step=length/n
    for s in [-1,1]:
        m.box(s*7.73,0,12.09,.31,length,.33,IRON)
        for i in range(n):
            a=step*(i-n*.5)
            b=a+step
            mid=(a+b)*.5
            gap=(i+int(s>0)+side)%3==0 or (s==-side and side and i in (0,1,2,4))
            if gap:
                for u in [2.05,4.71]:
                    h=13.44-u*.16
                    beam(m,(u*s,a,h),(u*s,b,h),.139,'6C4432')
                if not m.far:
                    beam(m,(s*1.7,a,13.06),(s*5.43,b,12.54),.092,RUST)
                    beam(m,(s*5.43,a,12.54),(s*2.21,mid,11.19),.081,IRON)
                    for j in range(3):
                        t=mid+j*.31
                        beam(m,(s*5.6,t,12.65),(s*3.81,t,11.16-.31*j),.114,'745245')
            elif s==side:
                # Vented roof monitors, raised flashings and clerestory louvres.
                u=s*4
                m.box(u,mid,14.24,2.56,3.98,.17,IRON)
                m.box(u,mid,14.39,2.42,3.79,.11,ZINC)
                for dx in [-1.13,1.13]:
                    m.box(u+dx,mid,13.26,.096,3.14,.77,DARK)
                    if not m.far:
                        for h in [13.38,13.64,13.89]:
                            m.box(u+dx*1.05,mid,h,.102,3.18,.081,STONE)
            if m.far: continue
            if side and s==-side and i in (0,1,2,4):
                beam(m,(s*7.6,a,12.05),(s*7.58,a+step*.58,9.35),.121,RUST)
                continue
            # Horizontal bars divide the tall industrial glazing. Some panes
            # still catch daylight while others have lost the glass.
            m.box(s*7.78,mid,9.53,.09,step,.119,'726554')
            for j in range(5):
                v=a+step*(j+.5)/5
                m.box(s*7.79,v,8.16,.107,.13,2.59,IRON)
                if (i*7+j+s)%3:
                    m.box(s*7.72,v+.32,8.32,.045,.54,1.16,'707E79' if j%2 else '303836')
                if m.near:
                    for f in [-.19,.19]:
                        t=v+f
                        m.poly([(s*7.8,t,8.19),(s*7.81,t+.28,8.19),
                                (s*7.81,t+.13,8.23+((j+i)%3)*.28)][::s],'ABB2A5')
            if i%2==0:
                u=s*7.82
                low=.55 if (i+s)%4 else 4.12
                m.rod((u,a+.45,low),(u,a+.45,12.21),.113,'786451')
                if m.near:
                    for h in (5.61,8.44,11.31):
                        m.rod((u,a+.45,h),(u,a+.45,h+.16),.157,IRON)
            if m.near:
                for j in range(6):
                    v=a+.84+j*.83
                    high=12.23 if j%2 else 8.13
                    low=high-(.33+abs(sin(i*13+j*3.47))*1.17)
                    m.poly([(s*7.81,v,high),(s*7.81,v+.18,high),
                            (s*7.81,v+.065,low)][::-s],'80513A')
    # Segmented ridge, missing patches and crosswise rust on ripped edges.
    for i in range(n):
        v=step*(i-n*.5)
        beam(m,(0,v,13.56),(0,v+step,13.56),.165,'725443')
        if m.far: continue
        for s in [-1,1]:
            if (i+int(s>0)+side)%3==0 or (s==-side and side and i in (0,1,2,4)): continue
            for j in range(3):
                u=1.58+2.11*j
                h=13.57-u*.16
                beam(m,(s*u,v,h),(s*u,v+step,h),.046,'66574D')
            for j in range(5 if m.near else 2):
                t=v+(j+.24)*step/5
                r=1+abs(sin(j*4.81+i)) * 4.34
                u=7.48-r
                m.poly([(s*7.48,t,12.39),(s*7.48,t+.26,12.39),
                        (s*u,t+.115,13.583-u*.16)][::s],'85563B')
    if side==0: turn(m,start,0,0,-pi/2)
    for i in range(start,len(m.vertices)):
        u,v,z=m.vertices[i]
        m.vertices[i]=(u+x,v+y,z)


def loading_bays(m):
    for s in [-1,1]:
        x=s*22
        # Worn roller shutters, guide channels and paired steel corner guards.
        m.box(x,-29.66,6.17,8.44,.54,.55,IRON)
        m.box(x,-29.67,4.98 if s<0 else 5.69,7.96,.16,1.22 if s<0 else .51,'716C5D')
        for sign in [-1,1]:
            a=x+sign*4.04
            m.box(a,-29.86,F,.29,.16,6.41,IRON)
            m.box(a,-29.91,F,.44,.14,2.17,GOLD)
            if not m.far:
                for j in range(4):
                    h=.33+j*.52
                    m.poly([(a-.22,-29.988,h),(a+.22,-29.988,h+.24),
                            (a+.22,-29.988,h+.46),(a-.22,-29.988,h+.22)],BLACK)
            m.box(x+sign*7.41,-29.85,F,.44,.18,11.97,'847767')
        # Broken sheet cladding hangs below the bottom edge of the clerestory.
        for j in range(13):
            u=x-7.22+j*1.18
            m.box(u,-29.91,8.49,.13,.11,2.72,IRON)
            if m.far: continue
            if j%4==0:
                m.box(u,-29.91,6.41,.32,.088,1.68,'875633')
        m.box(x,-29.91,9.78,15.36,.11,.14,IRON)
        m.box(x,-29.88,11.12,15.58,.21,.18,'736050')
        m.box(x,-29.87,8.27,15.58,.22,.18,'6D5A40')
        if m.far: continue
        for j in range(10 if s<0 else 5):
            m.box(x,-29.79,6.17-j*.122,7.91,.11,.059,'9B927E')
        for j in range(8):
            u=x+(4.71+.29*j)*s
            m.box(u,-29.878,2.34,.21,.095,1.67,'604A38' if j%3==0 else '736C5F')
            if m.near:
                for k in range(3):
                    m.box(u,-29.93,2.51+k*.46,.19,.052,.155,IRON)
        # Service door and lintel.
        u=x-s*5.74
        m.box(u,-29.87,F,1.84,.115,3.18,GREEN)
        m.box(u,-29.88,3.44,2.13,.16,.19,IRON)
        m.box(u,-29.94,2.19,1.28,.06,.87,'303D39')
        if m.near:
            for j in range(11):
                t=x-7.3+1.37*j
                m.box(t,-29.935,11.37,.16,.12,.86,'95795C')
                m.rod((t,-29.938,7.99),(t,-29.938,8.06),.053,RUST)
    # Exposed pipe runs connect the rear bays and turn into the west wall.
    for j in range(3):
        z=5.32+j*.36
        m.rod((-14.5,14.59,z),(14.5,14.59,z),.147,'A05E38' if j==1 else IRON)
        m.rod((-14.5,14.59,z),(-14.5,-11,z),.145,IRON)
        if m.near:
            for t in range(-12,14,4):
                m.rod((t,14.59,z),(t+.18,14.59,z),.187,RUST)
    for u in range(-12,14,4):
        m.box(u,14.55,5.1,.16,.59,1.35,IRON)


def press_apron(m):
    # Spilled masonry, damaged cladding and the maintenance side of each bay.
    for s in [-1,1]:
        x=s*22
        for j in range(6):
            y=-26+j*7.13
            # Services on the outer elevation, cable trays below the windows.
            m.box(s*29.79,y,5.41,.16,7.06,.22,'655442')
            if j%2:
                m.box(s*29.82,y,1.64,.21,2.81,1.47,'5D5D52')
                if not m.far:
                    for k in range(5):
                        m.box(s*29.95,y,1.83+k*.23,.08,2.71,.1,'373731')
            if m.far: continue
            for u in [-1,1]:
                m.box(s*29.77,y+u*1.77,F,.19,.23,5.21,'948674')
            rubble(m,s*15.74,y,1.28,1.18,F,19,(STONE,IRON,EDGE,RUST))
            if m.near:
                for k in range(11):
                    v=y-2.62+k*.51
                    h=abs(sin(k*47.84+j*13.37))
                    m.poly([(s*29.87,v,5.52),(s*29.87,v+.16,5.52),
                            (s*29.87,v+.12,5.19-h*3.41)][::-s],'75563D')
        for u in [-5.1,5.1]:
            rubble(m,x+u,-28.92,1.75,.86,F,58,(CEMENT,RUST,IRON,STONE))
        if not m.far:
            # The lower edges of the outer sheeting have torn away from the frame.
            for i in range(18):
                u=x-7.3+i*.86
                if (i+s)%4==0: continue
                h=1.46*abs(cos(i*13.56+s))
                m.poly([(u,-29.982,8.2),(u+.23,-29.982,8.2),(u+.14,-29.982,8.2-h)][::-1],
                       '815234' if i%2 else '986131')
            for j in range(4):
                beam(m,(x+s*6.35,-28.92,.38),(x+s*4.42,-28.36,.62+.53*j),.128,RUST)
    # Broken high windows and cable drops at the rear.
    for x in [-11.11,-3.63,3.63,11.11]:
        m.box(x,14.31,2.64,2.51,.31,2.24,'4C5650')
        if not m.far:
            m.rod((x-1.15,14.08,4.87),(x-1.15,14.08,6.4),.091,RUST)
            for i in range(5):
                m.box(x-.86+i*.43,14.13,2.91,.21,.09,1.16,'786A54')
    if not m.far:
        for s in [-1,1]:
            for j in range(4):
                x=s*14.67
                y=-27.71+7.15*j
                beam(m,(x,y,11.92),(x+s*2,y+1.33,12.55),.12,IRON)
                for i in range(4):
                    u=x+s*(.4+i*.29)
                    beam(m,(u,y,12.15),(u+s*1.05,y+2.71,11.62+i*.21),.155,'855C45')


def hoist(m):
    # The cab is suspended on the yard side of the travelling bridge.
    m.box(-6.5,4.71,7.62,3.22,2.78,.26,IRON)
    m.box(-6.5,4.71,7.88,2.93,2.54,.92,'CB8925')
    m.box(-6.5,4.71,8.8,2.81,2.41,1.31,'304442')
    m.box(-6.5,4.71,10.11,3.18,2.81,.21,GOLD)
    for u in [-7.86,-6.5,-5.16]:
        m.box(u,3.49,8.76,.124,.144,1.41,GOLD)
    # Drum, wire guides and open grating on the service walkway.
    m.rod((.45,5.8,12.68),(3.55,5.8,12.68),.64,IRON)
    for u in [.51,3.49]:
        m.rod((u,5.8,12.68),(u+.15,5.8,12.68),.84,GOLD)
    m.box(-.4,7.96,10.52,27.9,1.12,.14,'855730')
    if m.far: return
    for i in range(24):
        u=-13.62+i*1.15
        m.box(u,8.44,10.66,.081,.09,1.13,GOLD)
        m.box(u,7.97,10.64,.45,1.11,.066,IRON)
        if i<22 and (i<3 or i>18):
            m.poly([(u,3.69,9.4),(u+.35,3.69,9.4),(u+.83,3.69,10.29),(u+.48,3.69,10.29)],'6E4D25')
    m.box(-.4,8.44,11.79,27.92,.082,.079,GOLD)
    if m.near:
        for j in range(17):
            u=.84+j*.144
            m.rod((u,5.8,12.68),(u+.056,5.8,12.68),.665,'8F8672')
        for x in [-14.23,14.23]:
            for y in [4.42,7.14]:
                m.box(x,y,9.03,1.19,1.21,1.22,'A9712A')
                m.rod((x-.66,y,9.52),(x+.66,y,9.52),.44,IRON)


def hall(m,x,y,length,side,heavy):
    # Precast frames and fluted sheet cladding. Local X spans a bay.
    k=len(m.vertices)
    n=round(length/7.2)
    step=length/n
    for j in range(n+1):
        v=(j-n*.5)*step
        for s in [-1,1]:
            u=s*7.46
            h=12.24
            if heavy and j%4 in (2,3): h=2.4+1.41*(j%3)
            m.box(u,v,F,.82,.79,h,CEMENT)
            m.box(u,v,F,1,1,1.65,STONE)
            if not m.far: m.box(u,v,h,.89,.91,.47,IRON)
            if j==n: continue
            cy=v+step*.5
            outer=s==side or side==0 and s==-1
            if heavy and j%4!=0:
                if outer: broken(m,(u,v),(u,v+step),3.66,CEMENT,j)
                continue
            if outer:
                m.box(u,cy,F,.5,step,6.17,STONE)
            if not heavy and side and s==-side and j in (0,1,2,4):
                beam(m,(u,v,11.9),(u,v+step,11.9),.24,RUST)
                continue
            m.box(u,cy,6.32,.62,step,1.85,'C08D46')
            if m.far or (heavy and not m.near): m.box(u,cy,8.17,.37,step,2.61,'414847')
            m.box(u,cy,10.73,.62,step,1.55,'988570')
            if not m.far:
                if m.near: glazed(m,u+s*.24,cy,8.29,step-.8,2.37,True)
                else: m.box(u+s*.23,cy,8.17,.15,.19,2.56,IRON)
                if m.near:
                    for i in range(17):
                        t=v+(i+.5)*step/17
                        m.box(u+s*.33,t,6.31,.08,.11,1.86,'DEAF59')
                        m.box(u+s*.33,t,10.73,.08,.11,1.56,'B19F83')
        if heavy and j%4 not in (0,1): continue
        beam(m,(-7.45,v,12.16),(7.45,v,12.16),.35,IRON)
        if not m.far:
            for s in [-1,1]:
                beam(m,(7.45*s,v,12.16),(0,v,13.38),.24,RUST)
                for i in range(3):
                    a=i*2.35
                    beam(m,(s*a,v,12.18),(s*(a+1.54),v,13.32-a*.18),.12,IRON)
        if j==n or (heavy and j%4!=0): continue
        for s in [-1,1]:
            if heavy and s==-1 and side==0: continue
            if m.far:
                gap=(j+int(s>0)+side)%3==0 or heavy or (s==-side and side and j in (0,1,2,4))
                width=1.65 if gap else 7.54
                m.box(s*(7.54-width/2),v+step/2,12.35,width,step,.25,'918579')
                continue
            sheets=7 if m.near else 3
            for i in range(sheets):
                t=v+i*step/sheets
                gap=(j+int(s>0)+int(side))%3==0 or heavy or (s==-side and side and j in (0,1,2,4))
                span=7.54 if not gap else 1.94+1.75*sin(i*2.38)
                a=s*7.54
                b=s*(7.54-span)
                m.slab(min(a,b),max(a,b),t,t+step/sheets,lambda a,b:13.54-abs(a)*.16,.135,
                       ['918579','A79685','847E77','A09B92'][i%4])
                if m.near:
                    beam(m,(a,t,12.4),(b,t,13.61-abs(b)*.16),.056,RUST)
            if not gap and s==side:
                m.box(s*4,v+step*.5,12.79,2.2,3.52,1.34,STONE)
                m.box(s*4,v+step*.5,14.11,2.45,3.7,.15,CEMENT)
                m.box(s*4,v+step*.5-1.78,13.37,1.81,.09,.5,DARK)
    if side==0: turn(m,k,0,0,-pi/2)
    for i in range(k,len(m.vertices)):
        u,v,z=m.vertices[i]
        m.vertices[i]=u+x,v+y,z


def gantry(m,heavy):
    for s in [-1,1]:
        x=s*14.42
        m.box(x,-7.8,8.71,.71,43,.53,IRON)
        for i in range(6):
            y=-28.7+i*7.22
            beam(m,(x,y,9.21),(x+s*.85,y,6.3),.19,RUST)
    for y in [4.34,7.22]:
        for a,b,z1,z2 in ([(-14.55,2,9.85,5.39),(2,14.55,5.39,9.85)] if heavy else [(-14.55,14.55,9.85,9.85)]):
            if m.far: continue
            beam(m,(a,y,z1+.91),(b,y,z2+.91),.101,IRON)
            if heavy:
                s=1 if a==2 else -1
                outer=b if s>0 else a
                end=2+3.42*s
                z=5.39+4.46*3.42/abs(outer-2)
                beam(m,(outer,y,11.67),(end,y,z+1.82),.069,GOLD)
                beam(m,(end,y,z+1.82),(2+1.06*s,y-.71,z+.36*s),.069,GOLD)
            else:
                beam(m,(a,y,z1+1.82),(b,y,z2+1.82),.069,GOLD)
            for j in range(18):
                x=a+(b-a)*j/17
                z=z1+(z2-z1)*j/17
                if heavy and abs(x-2)<3.43: continue
                m.box(x,y,z+.89,.09,.09,.96,GOLD)


def mill(m):
    broken(m,(-14.6,8.54),(14.6,8.54),5.67,WHITE)
    broken(m,(14.6,-8.51),(14.6,8.54),2.38,WHITE)
    from foundry_detail import glazing
    m.box(-14.58,.06,F,.51,17.12,1.09,WHITE)
    m.box(-14.58,.06,4.31,.51,17.12,.91,WHITE)
    for y in (-5.07,.37,5.65):
        if not m.far:
            start=len(m.vertices)
            glazing(m,-14.58,y,1.33,4.78,2.98,6)
            turn(m,start,-14.58,y,-pi/2)
    for y in (-2.27,3.02):
        m.box(-14.58,y,1.33,.53,.61,3.01,WHITE)
    for i,x in enumerate([-14.5,-4.83,4.83]):
        for y in [-7.61,0,7.76]:
            if i==2 and y<0: continue
            m.box(x,y,F,.48,.54,5.24,WHITE)
            beam(m,(x,y,5.36),(x+9.67,y,5.36 if i==0 else .84),.17,IRON)
            if i>0:
                # Kinked lower chord and web support the broken lintel.
                beam(m,(x,y,4.79),(x+8.75,y,.57),.118,IRON)
                for j in range(8):
                    u=x+1.06*j
                    a=5.36-.467*1.06*j
                    beam(m,(u,y,a-.57*(j%2)),(u+1.06,y,a-.5-.57*(1-j%2)),.054,RUST)
                beam(m,(x,y,4.75),(x+2.24,y,4.28),.093,RUST)
                beam(m,(x+9.67,y,.84),(x+9.91,y+.46,.29),.146,PLANK)


def other_buildings(add,site,heavy):
    if site=='textile_mill': add('Northlight',mill)
    if site=='foundry':
        import foundry_detail as ironworks
        add('Furnace',ironworks.furnace,heavy)
        add('Ladle',ironworks.ladle,heavy)
        if not heavy: add('Portal',ironworks.gate)
        add('Chimney',ironworks.chimney,8.1 if heavy else 24.5)
        add('West',foundry_wall,True,heavy)
        add('North',foundry_wall,False,heavy)
        add('Forge',forge,heavy)
        add('Trusses',roof_bay,-11,3.63,12.56,34.9,heavy,True)
        add('Rafters',roof_bay,-15,-5.65,12.52,22.74,heavy)
    if site=='assembly_works':
        import works_detail as works
        for s in [-1,1]:
            wing='East' if s>0 else 'West'
            add(wing,hall,s*22,-8,42.8,s,heavy)
            add('Bent'+wing,works.folded,s*22,-8,42.8,s,heavy)
        add('BentRear',works.folded,0,22,58.85,0,heavy)
        add('EndFrames',works.services,heavy)
        add('Rear',hall,0,22,58.85,0,heavy)
        if not heavy:
            for s in [-1,1]: add('RoofEast' if s>0 else 'RoofWest',roof_fittings,s*22,-8,42.8,s)
            add('RoofRear',roof_fittings,0,22,58.85,0)
            add('Docks',loading_bays)
            add('Portals',works.portals)
            add('Service',press_apron)
            add('Cab',hoist)
        add('Gantry',gantry,heavy)
        add('Trolley',works.trolley,heavy)
        add('Presses',works.machines,heavy)


def fragments(m,site):
    if site=='foundry':
        from foundry_detail import chimney, arch
        chimney(m,1.22)
        arch(m,-16,-3.22,.27,1.73)
    elif site=='assembly_works':
        for x in [-22,22]:
            for y in ([-26,-8,11] if x<0 else [-26,-4,12]):
                m.box(x,y,F,4.51,3,.43,IRON)
                for v in [-1,1]: m.box(x,y+v,.67,2.9,.37,.51,GREEN)
            # Two sections of the fallen crane have buckled in different directions.
            start=len(m.vertices)
            for j in range(4):
                y=-5+j*2.2
                beam(m,(x-1,y,.42),(x+1.5,y+2.2,1.13),.154,RUST)
            for u in [-1,1.5]:
                beam(m,(x+u,-5,.42),(x+u,3.8,1.09),.28,'B78836')
                beam(m,(x+u,3.8,1.09),(x+u+1.63,8,.52),.26,RUST)
            turn(m,start,x,1,.48 if x<0 else -.26)
    elif site=='textile_mill':
        for x in (-14.48,-4.84,4.84,14.48):
            m.box(x,-7.9,F,.69,.76,.68,WHITE)
            m.box(x,-7.9,.92,.53,.52,.19,IRON)
            if not m.far:
                for dx in (-.14,.14): m.rod((x+dx,-7.9,1.05),(x+dx+.07,-7.86,1.42),.04,RUST)
    else:
        beam(m,(-3.9,-3.65,.37),(-2.11,2.64,.58),.14,PLANK)
        rubble(m,-2.71,2.35,1.55,1.51,F,51,('A95E3B','BD6847','8E412E'))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    key=sys.argv[sys.argv.index('--kind')+1].removeprefix('ruined_').removesuffix('_damaged')
    for state in range(1 if key in ('machine_shop','textile_mill') else 0,3):
        build(key,state)
