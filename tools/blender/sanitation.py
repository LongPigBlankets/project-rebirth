"""Civic sanitation. Build with ./tools/asset-build sanitation. Front is -Y."""
from pathlib import Path
import sys
from math import sin, cos, pi


HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import Shell, LAMP
from civic_mesh import export

INK, WHITE, TRIM = "104862", "FFFDF1", "A9AFAC"
IRON, DARK, SLATE, STONE = "525554", "282D2F", "464F5C", "BFB8A9"
BRICK, CREAM, TILE = "AA6445", "E7DECD", "126567"
TIMBER = ("wood_DFD2C0","wood_CABCA8","wood_F0E1CC","wood_D0C0AB")
BOUNDS = {1:(1,1,2.7), 2:(4,3,8.4), 3:(8,5,5.5)}


def plaque(m, x, y, z, size, icon=""):
    # Draw the sign as flat enamel inlays. All strokes belong to the same mesh.
    h = size*(1.34 if icon else .69)
    m.box(x,y,z-h/2,size,.05,h,INK,.015)
    if m.far:
        return
    def line(a,b,width=.045):
        dx,dz = b[0]-a[0],b[1]-a[1]
        t = width*.5/(dx*dx+dz*dz)**.5
        m.poly([(x+(p[0]+s*dz*t)*size,y-.027,z+(p[1]-s*dx*t)*size)
                for p,s in [(a,1),(b,1),(b,-1),(a,-1)]],WHITE)
    def stroke(points,width=.045):
        for a,b in zip(points,points[1:]):
            line(a,b,width)
    v = .32 if icon else 0
    stroke([(-.40,v+.17),(-.32,v-.16),(-.21,v+.04),(-.12,v-.16),(-.04,v+.17)],.065)
    stroke([(.40,v+.12),(.33,v+.17),(.17,v+.17),(.09,v+.09),(.09,v-.09),(.17,v-.17),(.33,v-.17),(.4,v-.12)],.065)
    if not icon:
        return
    m.poly([(x+size*.07*cos(i*pi/6),y-.028,z+size*(-.06+.07*sin(i*pi/6))) for i in range(12)],WHITE)
    if icon=="access":
        stroke([(-.02,-.14),(.02,-.32),(.18,-.32),(.25,-.48),(.31,-.46)],.058)
        stroke([(-.10+.17*cos(i*pi/10),-.36+.17*sin(i*pi/10)) for i in range(5,20)])
    else:
        line((0,-.15),(0,-.37),.15)
        for s in (-1,1):
            stroke([(0,-.17),(.12*s,-.19),(.16*s,-.36)],.053)
            line((.047*s,-.32),(.047*s,-.57),.057)
            if icon=="female":
                line((.05*s,-.25),(.107*s,-.44),.08)


def latrine(m):
    pick = lambda: m.rng.choice(TIMBER)
    for x in (-.84,0,.84):
        m.box(x,.12,0,.14,1.50,.16,pick())
    m.box(0,.12,.15,1.84,1.52,.09,pick())
    m.box(0,.12,.24,1.76,1.38,2.10,"382D20")
    for x in (-.88,0,.88):
        m.box(x,-.61,.18,.085,.135,2.20,"735137")
    for s in (-1,1):
        x = .44*s
        m.box(x,-.81,.065,.69,.35,.066,pick())
        for dx in (-.25,.25):
            m.box(x+dx,-.8,0,.08,.32,.066,pick())
        n = 6 if m.near else 1
        for j in range(n):
            m.box(x-.384+(j+.5)*.768/n,-.59,.25,.768/n-.005,.062,1.81,pick())
        for z in (.32,1.93,2.25):
            m.box(x,-.645,z,.76,.05,.086,"A07B55")
        m.solid([[(x+d+u,y,z) for u,y in [(-.041,-.672),(.041,-.672),(.041,-.624),(-.041,-.624)]]
                 for d,z in [(.315*s,.406),(-.315*s,1.93)]],"AD865C")
        if not m.far:
            for z in (.33,1.94):
                m.box(x+.308*s,-.68,z,.24,.03,.048,IRON)
            m.box(x-.272*s,-.675,1.075,.187,.05,.038,IRON)
            m.box(x-.197*s,-.69,1.011,.031,.056,.155,IRON)
            m.box(x,-.602,2.126,.77,.048,.033,pick())
        n = 10 if m.near else 2
        for j in range(n):
            y = -.55+(j+.5)*1.42/n
            m.box(s*.893,y,.23,.055,1.42/n-.005,2.12+.11*y,pick())
        for z in (.31,1.84):
            m.box(s*.938,.16,z,.045,1.44,.105,"967651")
        m.box(s*.887,.846,.19,.105,.073,2.268,pick())
    m.box(0,.846,.24,1.76,.07,2.205,pick())
    n = 12 if m.near else 4
    for i in range(n):
        a = -.987+i*1.974/n
        m.slab(a,a+1.974/n-.002,-.747,.98,lambda x,y:2.47+.11*y,.09,pick())
    m.box(0,-.72,2.265,1.96,.062,.087,"775538")
    plaque(m,.803,-.706,1.77,.265)


def vent(m,x,y,z,r):
    m.post((x,y,z),(x,y,z+.32),r,IRON,sides=12)
    m.post((x,y,z+.26),(x,y,z+.38),r*1.36,TRIM,tip=r*.79,sides=12)
    if m.near:
        for dz in (.09,.14,.19):
            m.rod((x,y,z+dz),(x,y,z+dz+.02),r*1.09,DARK)


def paving(m,w,d,top):
    m.box(0,0,0,2*w-.03,2*d-.03,top,STONE,.03)
    if m.near:
        for x in range(1-w,w):
            m.box(x,-d+.95,top,.012,1.86,.003,"8B867C")
        m.box(0,-d+.79,top,2*w-.06,.012,.003,"8B867C")


def brick_wall(m,x0,x1,y0,y1,h,bottom=.12):
    m.box((x0+x1)/2,(y0+y1)/2,bottom,x1-x0,y1-y0,h-bottom,BRICK if not m.near else "A2806B")
    if not m.near:
        return
    # Offset courses on all four exposed planes, without solid interior bricks.
    for x,y,dx,dy in [(x0,y0-.004,x1-x0,0),(x1+.004,y0,0,y1-y0),
                      (x1,y1+.004,x0-x1,0),(x0-.004,y1,0,y0-y1)]:
        length=abs(dx+dy)
        for row in range(round((h-bottom)/.109)):
            z=bottom+row*.109
            a=-.15*(row%2)
            while a<length:
                b=min(a+.30,length)
                if b-max(a,0)>.026:
                    m.poly([(x+dx*t/length,y+dy*t/length,z+dz)
                            for t,dz in [(max(a,0)+.006,0),(b-.006,0),(b-.006,.097),(max(a,0)+.006,.097)]],
                           m.rng.choice(("A55E40","BF7756","96553E","B36B4F","AE6846")))
                a+=.30


def municipal(m):
    paving(m,4,3,.12)
    brick_wall(m,-3.61,3.61,-1.72,2.34,3.34)
    m.box(0,.31,.12,7.26,4.11,.26,"706761")
    m.box(0,.31,2.44,7.27,4.12,.19,CREAM)
    m.box(0,.31,2.65,7.27,4.12,.53,DARK)
    for s in (-1,1):
        x=s*1.94
        # Two screened entries with external privacy returns.
        m.box(x,-1.751,.12,1.23,.051,2.32,DARK)
        for side in (-1,1):
            a=x+.718*side
            brick_wall(m,a-.10,a+.10,-2.83,-1.724,1.51)
            m.box(a,-2.28,1.51,.235,1.14,.07,STONE)
        plaque(m,x-.925*s,-1.771,1.92,.423,"male" if s<0 else "female")
        if m.far:
            continue
        m.box(x,-1.811,2.308,.34,.104,.07,LAMP)
        m.box(x,-1.786,.138,1.06,.010,1.99,"493D31")
        for i in range(4):
            m.box(0,.31+s*2.076,2.701+i*.123,7.19,.083,.036,IRON)
            m.box(3.646*s,.31,2.701+i*.123,.081,4.09,.036,IRON)
        for i in range(-3,4):
            m.box(i*1.18,.31+s*2.115,2.63,.078,.075,.59,BRICK)
        for i in (-1,0,1):
            m.box(s*3.68,i*1.3+.31,2.63,.081,.085,.59,BRICK)
        # Eaves, downpipes, shoes and gullies.
        for y in (-1.91,2.53):
            m.rod((-3.8,y,3.31),(3.8,y,3.31),.076,IRON)
            a,b = s*3.14,y+(.113 if y<0 else -.113)
            m.rod((a,y,3.31),(a,b,3.04),.057,IRON)
            m.rod((a,b,3.06),(a,b,.26),.057,IRON)
            m.rod((a,b,.30),(a,y,.15),.057,IRON)
            m.box(a,y,.122,.245,.248,.012,DARK)
            for z in (.48,1.89,2.96):
                m.rod((a,b,z),(a,b,z+.056),.069,TRIM)
    m.box(0,-2.41,.121,.82,.74,.02,IRON)
    m.box(0,-2.41,.141,.75,.68,.012,STONE)
    # Hipped tile roof, narrow ridge, seams and capped hips.
    def ring(t):
        return [(sx*(3.81-2.24*t),.31+sy*2.24*(1-t),3.36+1.24*t)
                for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    m.box(0,.31,3.19,7.60,4.46,.17,SLATE)
    for j in range(4):
        k=(j+1)%4
        a,b=ring(0),ring(1)
        m.poly([a[j],a[k],b[k]]+([b[j]] if b[j]!=b[k] else []),SLATE)
        if not m.far:
            m.rod(a[j],b[j],.059,"656B72")
        if m.near:
            for row in range(1,13):
                lo,hi=ring(row/13),ring(row/13+.018)
                m.poly([(x,y,z+.006) for x,y,z in (lo[j],lo[k],hi[k],hi[j])],"303946")
            for i in range(-16,17):
                offset=i*.218
                if j%2 and abs(offset)>=2.22: continue
                t=min(.998,1-abs(offset)/2.24 if j%2 else (3.81-abs(offset))/2.24)
                def seam(v,u):
                    x,y,z=ring(v)[j]
                    return (x,.31+u,z+.004) if j%2 else (u,y,z+.004)
                p=[seam(0,offset),seam(0,offset+.014),seam(t,offset+.014),seam(t,offset)]
                m.poly(p if j<2 else p[::-1],"626977")
    m.rod((-1.59,.31,4.6),(1.59,.31,4.6),.082,SLATE)
    for x in (-1.14,1.14):
        vent(m,x,.58,4.49,.215)
    # Bracketed vent pipe bends around the overhang.
    m.rod((3.733,-.59,.12),(3.733,-.59,2.87),.074,IRON)
    m.rod((3.733,-.59,2.84),(3.907,-.59,3.18),.074,IRON)
    m.rod((3.907,-.59,3.16),(3.907,-.59,8.28),.074,IRON)
    m.rod((3.907,-.59,8.26),(3.907,-.59,8.38),.092,TRIM)
    if not m.far:
        for z in (.6,1.77,2.8,3.4):
            m.rod((3.59,-.59,z),(3.91 if z>3 else 3.75,-.59,z),.046,IRON)
        m.rod((3.907,-.59,7.81),(3.907,-.59,7.98),.083,INK)


def modern(m):
    paving(m,8,5,.075)
    m.box(0,.91,.075,15.24,7.10,3.29,CREAM)
    m.box(0,.91,.075,15.26,7.12,.22,IRON)
    for x in (-5.31,-.88,4.19):
        # Dark inset bays, flanked by tiled piers and projecting privacy fins.
        m.box(x,-2.68,.076,1.81,.1,2.72,DARK)
        m.box(x,-2.74,.08,1.52,.04,2.41,"665C4C")
        m.box(x,-2.768,.08,.027,.013,2.41,DARK)
        a=x-1.58
        m.box(a,-3.3,.075,1.31,1.42,3.285,TILE)
        plaque(m,a,-4.042,1.89,.604, "male" if x<-3 else "access" if x<0 else "female")
        if not m.far:
            for j in range(2):
                m.rod((x,-3.32-j*.89,3.314),(x,-3.32-j*.89,3.37),.149,LAMP)
        if m.near:
            for i in range(1,6):
                m.box(a-.655+i*1.31/6,-4.014,.09,.009,.006,3.21,"599195")
            for j in range(1,15):
                m.box(a,-4.014,.075+j*.219,1.314,.007,.009,"599195")
                for side in (-1,1):
                    m.box(a+.657*side,-3.30,.075+j*.219,.007,1.42,.009,"599195")
    for x,w in [(-7.61,.37),(-3.79,1.19),(6.35,2.46)]:
        m.box(x,-3.32,.075,w,1.51,3.29,CREAM)
        if m.near:
            for i in range(int(w/.083)):
                m.box(x-w/2+.04+.083*i,-4.084,.08,.036,.047,3.255,"F9F1E4")
    for x in (-4.26,1.49,5.24):
        for j in range(4 if not m.far else 1):
            m.box(x+j*.203,-3.623,.075,.083,.99,3.29,IRON)
    # Recessed wash trough and taps.
    m.box(.66,-2.70,.076,1.42,.08,2.41,TILE)
    m.box(.66,-3,.839,1.4,.59,.16,STONE,.03)
    if not m.far:
        for x in (.21,1.10):
            m.box(x,-3,.995,.47,.316,.013,IRON)
            m.rod((x,-2.787,.98),(x,-2.787,1.24),.025,TRIM)
            m.rod((x,-2.787,1.22),(x,-3.008,1.22),.025,TRIM)
            m.box(x,-2.971,.08,.093,.34,.76,TRIM)
        m.box(0,-4.78,.076,15.75,.14,.012,DARK)
        if m.near:
            for j in range(-97,98):
                x=j*.08
                m.poly([(x+dx,-4.78+dy,.089) for dx,dy in ((0,-.07),(.026,-.07),(.026,.07),(0,.07))],TRIM)
    # Canopy, clerestory, rear plant, downpipes and drain recesses.
    m.box(0,0,3.36,15.98,9.48,.316,"353C40",.04)
    m.slab(-7.86,7.86,-4.63,4.62,lambda x,y:3.787-.012*y,.17,"61686B")
    for s in (-1,1):
        m.box(0,s*4.675,3.66,15.98,.116,.214,IRON)
        m.box(s*7.929,0,3.66,.121,9.24,.214,IRON)
        for y in (-1.52,3.63):
            m.rod((s*7.73,y,.10),(s*7.73,y,3.4),.081,IRON)
            m.box(s*7.73,y,.075,.295,.29,.042,DARK)
        for y in (1.91,2.62):
            vent(m,s*4.13,y,3.721,.242)
        if m.near:
            for i in range(1,9):
                m.box(s*7.626,-2.65+i*.79,.3,.016,.019,3.055,"968D83")
    if m.near:
        for i in range(1,13):
            m.box(-7.62+i*1.18,4.463,.3,.018,.012,3.055,"968D83")
    m.box(-.43,-.77,3.75,10.72,1.98,1.02,"354147")
    m.box(-.43,-.77,3.866,10.775,2.04,.761,"91B5BA")
    m.box(-.43,-.77,4.74,10.99,2.2,.124,IRON)
    m.box(5.99,2.72,3.73,2.12,2.25,1.31,DARK)
    m.box(5.99,2.72,5.03,2.19,2.31,.11,IRON)
    if not m.far:
        for s in (-1,1):
            for j in range(9):
                m.box(-5.79+j*1.34,-.77+s*1.044,3.82,.081,.059,.91,"333C3F")
            for i in range(12 if m.near else 5):
                z=3.81+i*(.102 if m.near else .246)
                m.box(5.99,2.72+s*1.127,z,2.113,.076,.042,IRON)
                m.box(5.99+s*1.062,2.72,z,.087,2.245,.042,IRON)
        m.box(0,4.51,.08,1.65,.11,2.32,IRON)
        m.box(0,4.57,.08,.028,.02,2.32,DARK)


def build(project, output, grade):
    export(project, output, f"toilets_g{grade}", "Sanitation", f"SanitationG{grade}",
           (latrine, municipal, modern)[grade-1], BOUNDS[grade],
           wood=grade==1, lamps=grade!=1, modern=grade>=3)


if __name__=='__main__':
    for grade in (1,2,3):
        build(Path(sys.argv[sys.argv.index('--project')+1]),Path(sys.argv[sys.argv.index('--output')+1]),grade)
