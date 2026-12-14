"""Salvage equipment and permanent remains of the U-shaped assembly works."""
from math import sin, cos, pi, tau
from random import Random
from ruined_warehouses import F, IRON, RUST, BLACK, STONE, GOLD, beam, turn
from works_finish import WorksFinish, weather_works

GREEN, DARK, ZINC = '506957','3A5045','B9BBB4'
CEMENT, PLATE, EDGE = 'C5B8A2','sheet_A4988A','metal_D7D6C6'


def press(m,x,y,broken):
    """Open-front press with a sloped crown, paired guides and a slotted bed."""
    m.box(x,y,F,5.37,5.42,.84,GREEN,.29)
    if m.far:
        for v in (y-2.24,y+2.24): m.box(x,v,1.08,3.86,.96,4.81,GREEN)
        m.box(x,y,5.53,4.82,5.54,2.14,GREEN)
        m.box(x+.49,y,2.14 if broken else 3.41,3.66,3.53,1.21,GOLD)
        m.box(x,y,1.08,4.61,4.61,.59,IRON)
        return
    m.box(x+.21,y,1.08,4.74,4.56,.42,IRON)
    m.box(x+.39,y,1.51,4.16,3.67,.18,ZINC)
    for s in (-1,1):
        v=y+2.24*s
        m.box(x-.31,v,1.04,3.86,.91,4.81,GREEN,.15)
        m.box(x+1.73,v,1.25,.34,.64,4.54,DARK)
        m.post((x+1.92,v,1.49),(x+1.92,v,5.72),.15,EDGE)
        m.box(x+1.86,v,1.16,.56,.82,.53,IRON)
    m.box(x,y,5.53,4.82,5.54,1.76,GREEN,.26)
    m.slab(x-2.19,x+2.29,y-2.59,y+2.59,lambda u,v:7.94-.128*(u-x+2.19),.67,GREEN)
    m.box(x+2.39,y,5.94,.25,2.13,1.19,DARK,.08)
    m.box(x+2.53,y,6.29,.061,1.54,.41,GOLD)
    head=2.14 if broken else 3.43+.26*sin(y)
    for s in [-1,1]:
        m.post((x+.38,y+s,head+1.21),(x+.38,y+s,5.62),.4,ZINC)
    m.box(x+.49,y,head,3.66,3.53,1.21,GOLD,.12)
    m.box(x+.49,y,head-.19,3.63,3.51,.21,IRON)
    for s in [-1,1]:
        v=y+2.19*s
        m.rod((x+2.32,v,6.51),(x+2.71,v,6.51),.41,IRON)
        m.rod((x+2.72,v,6.51),(x+2.88,v,6.51),.239,RUST)
        m.box(x+1.91,v,head+.24,.63,.71,.54,GREEN)
        m.rod((x+2.12,v,head+.49),(x+2.29,v,head+.49),.163,IRON)
        if not m.near: continue
        for w in [1.87,5.18]:
            m.rod((x+1.92,v,w),(x+1.92,v,w+.21),.24,IRON)
        # Oil line and clamped return along each outer cheek.
        for u in (x-.7,x+.12):
            m.rod((u,v+s*.54,1.27),(u,v+s*.54,6.24),.078,IRON)
            for w in (1.72,4.8): m.box(u,v+s*.52,w,.27,.22,.13,RUST)
    if not m.near: return
    for i in range(7):
        u=x-1.19+i*.51
        m.box(u,y,1.68,.18,3.72,.064,BLACK)
    for j in range(4):
        v=y-1.49+.73*j
        m.poly([(x+2.327,v,head+.1),(x+2.327,v+.23,head+.1),
                (x+2.327,v+.58,head+1.11),(x+2.327,v+.35,head+1.11)],BLACK)
    m.box(x+1.86,y-2.54,2.31,.71,.81,.97,DARK,.06)
    for j in range(3):
        v=y-2.78+j*.24
        m.rod((x+2.21,v,2.91),(x+2.31,v,2.91),.075,(RUST,GOLD,BLACK)[j])
    for i in range(5):
        m.box(x+2.54,y,5.98+.064*i,.046,1.32,.032,IRON)


def conveyor(m,x,y,length,width,broken,seed):
    """Chain rails, rollers and struts, with missing rollers in collapsed spans."""
    a,b=y-length/2,y+length/2
    rng=Random(seed)
    def height(v):
        return 2.04+(.13*sin(seed)-1.28*max(0,(b-v)/length)**2 if broken else .07*sin(seed))
    for s in (-1,1):
        u=x+s*width/2
        m.slab(u-.13,u+.13,a,b,lambda u,v:height(v)+.18,.47,GREEN)
        if m.near:
            beam(m,(u,a,height(a)+.22),(u,b,height(b)+.22),.061,IRON)
        for v in (a+.39,b-.39):
            m.box(u,v,F,.24,.23,height(v)-F,IRON)
            if m.near: m.box(u,v,F,.48,.51,.18,DARK)
            if m.near: beam(m,(u,v,F+.39),(u,v+(1 if v<y else -1),height(v)-.19),.091,IRON)
    if m.far:
        m.slab(x-width/2,x+width/2,a,b,lambda u,v:height(v)+.18,.21,IRON)
        return
    count=round(length/(.46 if m.near else 1.02))
    for i in range(count):
        v=a+(i+.5)*length/count
        t=(v-a)/length
        z=(1-t)*height(a)+t*height(b)
        if broken and rng.random()<.29: continue
        m.post((x-width/2,v,z),(x+width/2,v,z),.172 if m.near else .26,
               RUST if rng.random()<.15 else ZINC,sides=8 if m.near else 5)
    if m.near:
        m.box(x-width*.5-.14,y,1.34,.46,1.08,.62,DARK,.06)
        m.post((x-width*.5-.32,y,1.64),(x-width*.5-.51,y,1.64),.241,IRON)


def machines(m,heavy):
    # Keep both runs and all of the press fittings on the removable Presses node.
    for j,y in enumerate(([-24.41,-9.26] if heavy else [-25.56,-18.7,-11.43,-4.3])):
        k=len(m.vertices)
        press(m,-22.7 if heavy else -17.39,y,heavy and j==0)
        if heavy:
            turn(m,k,-22.7,y,-1.18 if j==0 else -.23)
    for i in range(2 if heavy else 4):
        conveyor(m,22.85 if heavy else 16.51,-24.32+9.38*i,9.13,3.41,heavy,53+i)
    if not heavy:
        conveyor(m,21.57,-25.24,9.32,3.12,False,97)
        conveyor(m,21.57,-15.81,9.28,3.12,False,98)


def trolley(m,heavy):
    """Box girder flanges, riveted plates and service rails follow the crane sag."""
    spans=[(-14.55,2,9.85,5.39),(2,14.55,5.39,9.85)] if heavy else [(-14.55,14.55,9.85,9.85)]
    for a,b,h,k in spans:
        def top(u,v): return h+(k-h)*(u-a)/(b-a)
        for y in [4.34,7.22]:
            for dh in [-.64,.79]:
                m.slab(a,b,y-.78,y+.78,lambda u,v:top(u,v)+dh,.129,IRON)
            m.slab(a,b,y-.641,y+.641,lambda u,v:top(u,v)+.68,1.35,GOLD)
            if m.far: continue
            for j in range(10 if heavy else 18):
                x=a+(j+.5)*(b-a)/(10 if heavy else 18)
                z=top(x,y)
                m.box(x,y-.68,z-.64,.127,.16,1.31,'B17D27')
                if m.near:
                    for dz in (-.46,.42):
                        m.rod((x,y-.71,z+dz),(x,y-.81,z+dz),.063,IRON)
        if heavy:
            for j in range(3):
                x=(a if a==2 else b)+(.44*j if a==2 else -.44*j)
                beam(m,(x,4.11,top(x,4)+.54),(x+.17,4.93,top(x,4)-1.82+j*.38),.062,IRON)
    if heavy:
        m.box(2,5.73,5.67,3.24,3.89,.53,'A9712A')
        m.rod((.76,5.7,6.51),(3.18,5.7,6.17),.59,IRON)
        return
    # Four falls support the sheave, striped cheek plate and forged open hook.
    m.box(2,5.76,10.52,4.2,4.21,1.32,'CE9124')
    m.box(2,5.76,11.84,3.58,3.39,.54,IRON)
    for x in [1.32,1.72,2.28,2.68]:
        m.rod((x,5.62,5.99),(x+.21*(x-2),5.62,10.61),.059,BLACK)
    m.box(2,5.63,5.31,1.61,.94,1.27,GOLD,.16)
    for x in (1.49,2.51):
        m.rod((x,5.08,6.06),(x,6.17,6.06),.29,IRON)
    if not m.far:
        for j in range(3):
            x=1.38+.39*j
            m.poly([(x,5.147,5.46),(x+.19,5.147,5.46),(x+.48,5.147,6.46),(x+.29,5.147,6.46)],BLACK)
        for i in range(5):
            m.box(2,3.627,10.79+.17*i,2.11,.11,.065,IRON)
    for s in [-1,1]:
        m.box(2+s*1.89,5.73,11.63,.16,3.43,.97,GOLD)
        m.rod((2+s*1.94,3.81,11.91),(2+s*1.94,7.67,11.91),.046,IRON)
    m.rod((2,5.63,4.98),(2,5.63,5.36),.22,IRON)
    path=[(2,5.03),(2.04,4.75),(1.63,4.47),(1.54,4.06),(1.74,3.68),
          (2.16,3.56),(2.57,3.72),(2.85,4.09),(2.89,4.29)]
    for i,((u,v),(p,q)) in enumerate(zip(path,path[1:])):
        m.post((u,5.63,v),(p,5.63,q),.17 if i<6 else .13,IRON,tip=.032 if i==7 else .17)


def yard_water(m,level):
    """Small dark pools in worn joints. No relief above the wheel tracks."""
    rng=Random(468)
    for j,(x,y,w,d) in enumerate([(-4.11,-26.6,1.48,.72),(-3.74,-14.32,2.11,1.17),
                                  (3.46,-5.91,1.61,1.27),(-6.84,3.15,1.52,.71),
                                  (5.62,11.56,1.64,.66),(7.11,-21.71,.81,.52)]):
        if level==2 and j in (2,3): continue
        n=24 if m.near else 13 if not m.far else 9
        ring=[]
        for i in range(n):
            a=tau*i/n
            r=.88+.18*sin(3*a+j)+.13*cos(5*a)+rng.uniform(-.063,.063)
            ring.append((r*w*cos(a),r*d*sin(a)))
        for r,z,c in ((1.21,.134,'53493E'),(1,.141,'wet_697879')):
            m.poly([(x+u*r,y+v*r,z) for u,v in ring],c)
        if not m.near: continue
        for i in range(17):
            a,b=rng.choice(ring)
            m.box(x+a,y+b,.14,rng.uniform(.056,.21),.074,.027,rng.choice([STONE,'786451','53493E']))


def folded(m,x,y,length,side,heavy):
    """Twisted ends follow the same missing bays as the main roof."""
    n=round(length/7.2)
    step=length/n
    rng=Random(640+side)
    for j in range(n):
        if heavy and j%4: continue
        v=(j-n*.5)*step
        for s in (-1,1):
            if heavy and side==0 and s==-1: continue
            gap=(j+int(s>0)+side)%3==0 or heavy or (s==-side and side and j in (0,1,2,4))
            if not gap:
                if side==s:
                    u=s*4
                    mid=v+step/2
                    # Folded monitor caps with raised seam and deep-set louvres.
                    for a in (-1,1):
                        m.slab(min(u,u+1.42*a),max(u,u+1.42*a),mid-2.08,mid+2.08,
                               lambda p,q:14.94-.29*abs(p-u),.13,'sheet_D9D6BF')
                        if not m.far:
                            for b in [-1,1]:
                                m.box(u+1.09*a,mid+b*1.71,13.21,.16,.17,1.36,IRON)
                            for i in range(4):
                                m.box(u+1.176*a,mid,13.43+i*.21,.17,3.36,.058,'sheet_C5BBAB')
                    m.box(u,mid,14.91,.19,4.23,.11,IRON)
                continue
            for i in range(3):
                u=s*(1.21+i*2.21)
                beam(m,(u,v,13.43-.16*abs(u)),(u,v+step,13.43-.16*abs(u)),.104,IRON)
                if not m.far:
                    beam(m,(u,v,13.31-.16*abs(u)),(u+.48*s,v+1.81,12.17-.53*i),.077,RUST)
            # A single buckled, ribbed sheet still catches at the perimeter.
            a=v+step*rng.uniform(.06,.53)
            reach=rng.uniform(3.01,5.81)
            if heavy: reach*=.72
            fold=(-1 if (j+s)%3 else 1)*rng.uniform(.78,2.36)
            count=18 if m.near else 6 if not m.far else 2
            last=None
            for i in range(count+1):
                t=i/count
                q=a+2.61*t
                end=reach+.29*sin(8*t)+.093*sin(i*11)
                path=[]
                for f in (0,.46,.79,1):
                    u=s*(7.41-end*f)
                    z=13.76-.16*abs(u)+.065*(i%2)+fold*f*f*(.53+.52*t)
                    path.append((u,q+f*.47,z))
                if last:
                    for k in range(3):
                        p=[last[k],path[k],path[k+1],last[k+1]]
                        m.poly(p[::s],PLATE)
                        m.poly(p[::-s],IRON)
                    if m.near: beam(m,last[-1],path[-1],.027,RUST)
                last=path
    if side==0: turn(m,0,0,0,-pi/2)
    m.vertices[:]=[(u+x,v+y,z) for u,v,z in m.vertices]


def portals(m):
    """Fractured clerestory panes and steel shutter slats above the loading doors."""
    rng=Random(617)
    for s in (-1,1):
        x=22*s
        for i in range(13):
            u=x-7.08+i*1.18
            for low,high in ((8.51,9.79),(9.83,11.14)):
                f=rng.random()
                if f<.22: continue
                face=[(u-.53,-29.82,low),(u+.53,-29.82,low)]
                if f>.73 or m.far:
                    face.extend([(u+.53,-29.82,high),(u-.53,-29.82,high)])
                else:
                    for j in range(6):
                        face.append((u+.53-.212*j,-29.82,rng.uniform(low+.05,high)))
                m.poly(face,rng.choice(['707E79','394441','303836','56605F']))
        if m.far: continue
        for a in (-1,1):
            u=x+a*3.82
            for j in range(7):
                m.box(u,-29.93,.45+j*.76,.16,.084,.21,IRON)
            m.box(x+a*5.68,-29.88,5.49,1.79,.14,.27,IRON)
            m.box(x+a*5.68,-29.959,5.49,1.43,.064,.152,'ABB2A5')
        u=x-s*5.74
        m.box(u+s*.72,-29.96,1.43,.11,.072,.47,ZINC)
        for j in range(3):
            m.box(u-.62+.62*j,-29.98,2.19,.055,.03,.91,IRON)


def fallout(m,level):
    """Splayed joists, isolated machine footings and collapsed monitor frames."""
    for index,(x,y,a) in enumerate([(-23.7,-8.8,.38),(23.1,4.54,-.87),(-9.41,24.1,.16),(17.55,22.7,.36)]):
        k=len(m.vertices)
        def p(i,t):
            return (x-4.91+i*1.64,y+t*.61,F+.19+.082*i+t*(.44+1.44*sin(pi*i/6)))
        for j in range(6):
            for t in (0,1):
                beam(m,p(j,t),p(j+1,t),.163,IRON if t else RUST)
            beam(m,p(j,j%2),p(j+1,1-j%2),.101,IRON)
            if not m.far:
                beam(m,p(j,0),p(j,1),.073,RUST)
                if j%2==0: continue
                u=x-.52+j*.51
                m.slab(u,u+.94,y-2.11,y+.41,lambda b,c:.51+.39*(c-y+2.11)+.11*j,.11,PLATE)
        turn(m,k,x,y,a)
    if level==2:
        for x in (-22,22):
            for y in (-26,-8,11) if x<0 else (-26,-4,12):
                for s in (-1,1):
                    u=x+s*1.89
                    m.box(u,y,.64,.43,2.61,.18,IRON)
                    if m.far: continue
                    for i in range(4):
                        m.box(u,y-.97+.66*i,.81,.14,.15,.24+.11*sin(i+x),RUST)


def services(m,heavy):
    """End frames and service risers. Keep every cabinet grounded on a plinth."""
    for s in (-1,1):
        x=29.37*s
        for j in range(3):
            if heavy and j==1: continue
            y=14.56+7.31*j
            m.box(x,y,F,.83,.81,12.26 if not heavy or j==0 else 3.41,CEMENT)
        if heavy: continue
        for j in range(2):
            y=18.21+j*7.31
            m.box(x,y,F,.52,7.28,6.14,STONE)
            m.box(x,y,6.38,.63,7.27,1.81,'BE9043')
            m.box(x,y,10.78,.66,7.27,1.48,PLATE)
            m.box(x,y,8.14,.77,7.29,.17,IRON)
            if m.far: continue
            for i in range(6):
                v=y+(i-2.5)*1.11
                m.box(x,v,8.19,.15,.127,2.6,IRON)
                if i%3: m.box(x,v+.55,9.32,.08,.93,1.36,'394441')
    if heavy: return
    for j,x in enumerate([-11.11,-3.63,3.63,11.11]):
        m.box(x,14.79,F,3.13,1.31,.45,STONE)
        for s in [-1,1]:
            m.box(x+s*1.12,14.42,.61,.23,.23,4.45,IRON)
            m.rod((x+s*.93,14.19,.63),(x+s*.93,14.19,2.67),.097,RUST)
        m.box(x,14.35,2.48,2.96,.59,.19,IRON)
        m.box(x,14.37,4.87,2.93,.64,.16,IRON)
        if m.far: continue
        m.box(x,14.08,4.45,1.33,.13,.22,GOLD)
        for k in range(4):
            u=x-.71+k*.47
            m.rod((u,14.21,.68),(u,14.21,2.49),.073,IRON if k%2 else RUST)
        for k in range(5):
            m.box(x,14.05,3.02+.15*k,1.99,.084,.059,DARK)
        m.box(x,15.68,5.86,2.81,2.74,.21,IRON)
        for k in [-1,1]:
            beam(m,(x+k*1.28,14.38,4.83),(x+k*1.28,15.13,5.94),.079,RUST)
    # Recessed rear wall behind the open workshop, with paired service doors.
    for j in range(4):
        x=(j-1.5)*7.36
        for s in [-1,1]:
            m.box(x+s*2.88,17.2,F,1.58,.36,6.25,STONE)
            m.box(x+s*2.12,16.94,F,.22,.29,5.24,IRON)
        m.box(x,17.21,5.21,4.48,.42,1.28,CEMENT)
        if j in (1,3):
            m.box(x,17.2,F,4.18,.12,5.07,'716C5D')
            if not m.far:
                for k in range(14): m.box(x,17.11,.49+k*.33,4.16,.07,.041,IRON)


def fracture(m):
    """Folded gussets and torn walkway hanging from the two broken girders."""
    for y in (4.34,7.22):
        for s in (-1,1):
            for i in range(4):
                x=2+s*(.42+i*.52)
                z=5.39+(4.46/(14.55-2*s))*abs(x-2)
                beam(m,(x,y-.42,z+.52),(x+.48*s,y-1.2,z-.66-.4*sin(i)),.081,IRON)
                m.box(x,y-.69,z-.61,.27,.31,1.24,RUST)
            beam(m,(2+s*2.96,y-.71,6.54),(2+s*1.07,y-1.41,4.35),.126,IRON)
    for j in range(3):
        beam(m,(-11.36+j*.41,3.66,9.63),(-5.2+j*.23,2.84,6.57),.086,RUST)
    if m.far: return
    for j in range(9):
        u=-11.3+.72*j
        beam(m,(u,3.67-.086*j,9.63-.35*j),(u+.97,3.67-.086*j,9.63-.35*j),.061,IRON)
    for j in range(4):
        u=3.11+j*.46
        beam(m,(u,5.21,6.09),(u-.21,5.32,3.54+.39*j),.042,BLACK)


def scars(m,level):
    """Broken infill, snapped bars and loose slivers of zinc near column bases."""
    rng=Random(551)
    for s in (-1,1):
        for j in range(5):
            x=s*29.29
            y=-27+j*8.53
            if level==1:
                y=-15.14 if j==0 else -8.0 if j==1 else 13.4 if j==2 else 21+j
                if j>=3: continue
                h=(5.46,2.64,2.64)[j]
                for x in [s*14.53,s*29.45]:
                    for i in range(3):
                        v=y+(i-1)*.19
                        beam(m,(x,v,h-.22),(x-.41*s,v+.23,h+rng.uniform(.52,1.46)),.039,IRON)
            else:
                x=s*28.34
                for i in range(3):
                    beam(m,(x-.18*s,y,.48),(x-s*rng.uniform(.62,1.8),y+i*.24,.81+.24*i),.047,RUST)
    for j,(x,y) in enumerate([(-24,-4),(26,-26),(-17,9),(11,26),(21,8),(-13,17)]):
        k=len(m.vertices)
        for i in range(3 if m.far else 6):
            u=x+i*.46
            m.slab(u,u+.45,y-1.31,y+rng.uniform(.67,1.31),
                   lambda a,b:.79+.22*(b-y)+.41*sin(1.23*i),.071,PLATE if i%3 else RUST)
        for i in (-1,1):
            beam(m,(x-.44,y+i*.54,.49),(x+3.1,y+i*.54,1.24),.113,IRON)
        turn(m,k,x,y,sin(j*5.71)*1.18)
