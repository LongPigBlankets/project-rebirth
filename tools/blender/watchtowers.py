"""Standalone lookouts. Build one grade via ./tools/asset-build watchtower_g1 etc.
All grades face -Y and use a ground-centred 4 m square plot.
"""
from pathlib import Path
import math
import sys
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import LAMP
from civic_mesh import export
from sanitation import TIMBER

DARK, IRON, SILVER, GLASS = "343D42", "606A70", "B7BABC", "455F73"
STONE, CREAM, GOLD = "C2BBAD", "EEE9DE", "E6AD36"
OAK, BOARD = "wood_B2A18D", TIMBER[0]


def beam(m, start, end, w, d, color):
    """Rectangular timber or steel member along a segment."""
    a,b = Vector(start),Vector(end)
    axis = (b-a).normalized()
    u = axis.cross(Vector((0,0,1)) if abs(axis.z)<.999 else Vector((1,0,0))).normalized()
    v = axis.cross(u)
    m.solid([[tuple(c+i*w*.5*u+j*d*.5*v) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for c in (a,b)],color)


def turn(i,x,y,z):
    return ((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[i]


def shingles(m):
    # Four slopes with clipped edge shingles and overlapping butts.
    colors = ("91846B","A89B7C","877E65","978D74","A29780","8E876F")
    for side in range(4):
        def point(u,r,dz=0):
            return turn(side,u,-r,8.18-.39*r+dz)
        m.poly([point(-1.91,1.91),point(0,0),point(1.91,1.91)],OAK)
        m.poly([point(-1.91,1.91),point(1.91,1.91),point(1.91,1.91,.1),point(-1.91,1.91,.1)],BOARD)
        rows = 8 if not m.far else 1
        for row in range(rows):
            r = 1.93-row*1.93/rows
            top = max(.012,r-1.93/rows-.02)
            n = round(2*r/.26) if m.near else 1
            for i in range(n):
                def edges(q,h):
                    return [point(q*(2*j/n-1),q,h) for j in (i,i+1)]
                a,b = edges(r,.13)
                c,d = edges(top,.093)
                color = m.rng.choice(colors) if not m.far else colors[3]
                m.poly([a,b,d,c],color)
                m.poly([*edges(r,.078),b,a],color)
                if m.near:
                    m.poly([edges(r,.08)[0],a,c,edges(top,.075)[0]],colors[2])
        if not m.far:
            beam(m,point(-1.94,1.94,.125),point(0,0,.125),.12,.079,"85795F")
    m.box(0,0,8.248,.18,.18,.09,"827961",.04)


def timber(m):
    for x in (-1.25,1.25):
        for y in (-1.25,1.25):
            m.block(x,y,0,.49,.48,.23,"A89E8C",.094 if m.near else 0,.78)
            m.box(x,y,.22,.24,.24,7.37,OAK,.017)
            if m.near:
                for z in (2.51,4.93):
                    m.box(x,y,z,.273,.273,.143,"534E44",.02)
                    for dx,dy in ((x*.107,0),(0,y*.107)):
                        m.rod((x+dx,y+dy,z+.07),(x+1.16*dx,y+1.16*dy,z+.07),.029,"B2A081")
    for side in range(4):
        def p(u,z,r=1.25):
            return turn(side,u,-r,z)
        for height in (2.58,5.0,7.52):
            beam(m,p(-1.14,height),p(1.14,height),.20,.18,OAK)
        for lo,hi in ((.38,2.52),(2.65,4.96)):
            for s in (-1,1):
                beam(m,p(-1.16*s,lo,1.25+s*.056),p(1.16*s,hi,1.25+s*.056),.11,.158,TIMBER[1])
        for a,b in ([(-1.16,-.41),(.41,1.16)] if side==0 else [(-1.16,1.16)]):
            for h in (5.66,6.15):
                beam(m,p(a,h),p(b,h),.092,.092,BOARD)
            if not m.far:
                x = b if b<0 else a if a>0 else 0
                m.box(*p(x,5.2),.09,.09,.95,BOARD)
        if not m.far:
            for s in (-1,1):
                for z in (4.98,7.52):
                    beam(m,p(s*1.15,z-.42),p(s*.72,z-.07),.12,.135,OAK)
    n = 16 if not m.far else 1
    for i in range(n):
        m.box(-1.48+(i+.5)*2.96/n,0,5.09,2.96/n-.005,2.96,.11,m.rng.choice(TIMBER))
    for x in (-.385,.385):
        beam(m,(x,-1.94,.025),(x,-1.45,6.18),.094,.10,BOARD)
    for i in range(16):
        h = .26+i*.32
        beam(m,(-.35,-1.94+.08*h,h),(.35,-1.94+.08*h,h),.075,.06,TIMBER[2])
    shingles(m)


def outpost(m):
    zinc,frame = "B3B2A9","808687"
    # Landing clearances sit inside the splayed frame. Keep the front bay open below the first tie.
    def leg(h):
        return 1.54-.041*h
    for x in (-1,1):
        for y in (-1,1):
            m.box(1.54*x,1.54*y,0,.78,.78,.33,STONE,.046)
            m.box(1.54*x,1.54*y,.33,.446,.446,.078,"715A45")
            beam(m,(1.54*x,1.54*y,.38),(leg(9.4)*x,leg(9.4)*y,9.4),.17,.17,frame)
            if m.near:
                for a in (-.152,.152):
                    for b in (-.152,.152):
                        m.box(x*1.54+a,1.54*y+b,.405,.037,.037,.062,DARK)
    for side in range(4):
        def p(sign,z):
            return turn(side,sign*leg(z),-leg(z),z)
        for low,high in zip((.42,3.1,6.2),(3.1,6.2,9.3)):
            beam(m,p(-1,high),p(1,high),.105,.128,frame)
            for sign in (-1,1):
                if low<1 and side==0: continue
                beam(m,p(sign,low),p(-sign,high),.061,.068,IRON)
            if m.near:
                x,y,z=p(1,high)
                m.box(x,y,z-.14,.255,.255,.29,"908E82",.032)
                for dx in (-.07,.07):
                    m.box(x+dx,y,z-.042,.03,.27,.04,"6D4934")
        for s in (-1,1):
            beam(m,p(s,8.71),turn(side,1.64*s,-1.64,9.31),.085,.11,IRON)
        for z in (9.98,10.49):
            beam(m,turn(side,-1.78,-1.78,z),turn(side,1.78,-1.78,z),.048,.05,IRON)
        for j in range(1 if m.far else 4):
            x,y,z=turn(side,-1.78+j*.89,-1.78,9.46)
            m.box(x,y,z,.05,.05,1.05,frame)
    # Six alternating flights. Step through a hatch in the cabin floor.
    rise = 9.46/6
    for i in range(6):
        sign = (-1)**i
        z = i*rise
        y = -.40*sign
        x = .88*sign
        if m.near:
            for j in range(10):
                m.box(x*(.9-j*.2),y,z+(j+1)*rise/10-.05,.185,.72,.05,zinc)
        else:
            beam(m,(x,y,z+.04),(-x,y,z+rise-.04),.72,.096,frame)
        if i<5:
            landing = z+rise
            m.box(-1.215*sign,0,landing-.1,.68,1.56,.1,frame)
            # Span between both side columns under every turn.
            d = leg(landing-.16)
            m.box(-d*sign,0,landing-.23,.17,2*d,.13,IRON)
            if not m.far:
                for edge in (-.75,.75):
                    m.box(-1.52*sign,edge,landing,.047,.047,.93,frame)
                    m.box(-1.2*sign,edge,landing+.91,.68,.047,.046,frame)
                for h in (.45,.91):
                    m.box(-1.52*sign,0,landing+h,.045,1.54,.046,frame)
        for off in (-.35,.35):
            if not m.far:
                beam(m,(x,y+off,z+.056),(-x,y+off,z+rise-.04),.056,.13,IRON)
            if m.near or (not m.far and off*sign<0):
                beam(m,(x,y+off,z+.93),(-x,y+off,z+rise+.93),.043,.046,IRON)
                for a in (0,.5,1):
                    m.box(x*(1-2*a),y+off,z+rise*a,.04,.04,.945,IRON)
    # Leave an actual opening above the last flight and landing.
    m.box(0,-.9275,9.3,3.67,1.815,.16,frame)
    m.box(0,1.3375,9.3,3.67,.995,.16,frame)
    for x in (-1.45,1.45):
        m.box(x,.41,9.3,.77,.86,.16,frame)
    for s in (-1,1):
        m.box(0,s*1.158,9.46,2.39,.074,1.01,zinc)
        m.box(1.158*s,0,9.46,.074,2.24,1.01,zinc)
        m.box(0,s*1.125,10.47,2.29,.04,.84,GLASS)
        m.box(s*1.125,0,10.47,.04,2.21,.84,GLASS)
    m.box(0,0,11.31,2.39,2.39,.19,zinc)
    for side in range(4):
        def wall(u,z,w,d,h,c,offset=1.18):
            x,y,_ = turn(side,u,-offset,z)
            m.box(x,y,z,d if side%2 else w,w if side%2 else d,h,c)
        for s in (-1,1):
            wall(s*1.082,10.46,.226,.095,.86,zinc)
        wall(0,10.422,2,.14,.065,IRON)
        if not m.far:
            for u in (-.94,-.32,.32,.94): wall(u,10.47,.049,.06,.84,DARK,1.15)
        if side==2:
            wall(0,9.46,.86,.065,1.94,IRON,1.23)
            wall(0,9.51,.77,.03,1.84,zinc,1.269)
            wall(.29,10.41,.15,.053,.052,DARK,1.30)
            continue
        pts = [turn(side,t,-1.21-u,11.32-u*.38) for t,u in ((-.98,.49),(.98,.49),(.98,0),(-.98,0))]
        m.solid([[(x,y,h+dz) for x,y,h in pts] for dz in (-.042,0)],zinc)
        if m.near:
            for j in range(20):
                wall(-1.14+.12*j,9.47,.038,.04,.937,"979993",1.202)
            for j in range(15):
                u=-.91+.13*j
                beam(m,turn(side,u,-1.21,11.33),turn(side,u,-1.7,11.145),.031,.026,frame)
            for s in (-1,1):
                beam(m,turn(side,.89*s,-1.19,10.76),turn(side,.89*s,-1.66,11.12),.031,.035,IRON)
    m.slab(-1.19,1.19,-1.19,1.19,lambda x,y:11.76-y*.15,.32,zinc)
    m.sheet_roof(-1.35,1.35,-1.35,1.35,lambda x,y:11.85-y*.15,[frame,"999D9B"])
    for x in (-1.09,1.09):
        m.box(x,-1.36,11.47,.06,.45,.068,DARK)
        m.box(x,-1.56,11.27,.136,.136,.21,LAMP,.03)
        m.box(x,-1.56,11.47,.202,.202,.045,IRON)
    m.box(.89,.91,11.65,.058,.058,.94,DARK)
    if m.near:
        m.box(.89,.91,11.69,.11,.11,.28,IRON)


def door(m,x,y,z,side):
    def panel(u,v,d,w,th,h,c):
        m.box(x-v if side else x+u,y+u if side else y+v,z+d,
              th if side else w,w if side else th,h,c)
    panel(0,0,0,1.03,.11,2.08,DARK)
    panel(0,-.061,0,.918,.033,2.01,IRON)
    if m.near:
        panel(.305,-.11,.95,.18,.071,.037,SILVER)
        for h in (.23,1.69):
            panel(-.455,-.08,h,.044,.05,.16,SILVER)
    panel(0,-.075,2.095,.42,.195,.141,IRON)
    panel(0,-.105,2.09,.328,.154,.09,LAMP)


def reinforced(m):
    m.box(0,0,0,3.3,3.3,.16,STONE,.12)
    m.box(0,0,.16,2.59,2.59,.16,"A49D8C",.06)
    m.box(0,-1.455,.16,1.41,.34,.08,"B4B0A9")
    # Formwork joints and tie pockets. A narrow strip of stair glazing breaks up each lift.
    for i in range(5):
        z=.32+i*2.15
        m.box(0,0,z,2.29,2.29,.028,"928B80")
        m.box(0,0,z+.028,2.32,2.32,2.122,("C3BCAE","C9C1B3")[i%2],.04)
        if i>0:
            for sign in (-1,1):
                m.box(.39*sign,-1.168*sign,z+.36,.49,.034,1.28,IRON)
                m.box(.39*sign,-1.19*sign,z+.403,.409,.021,1.19,GLASS)
                if not m.far:
                    m.box(.39*sign,-1.21*sign,z+.331,.57,.105,.061,SILVER)
                    for k in (0,1):
                        beam(m,(sign*.19,-1.205*sign,z+.49+k*.64),
                             (sign*.59,-1.205*sign,z+.80+k*.64),.014,.028,"B59558")
        if m.near:
            for side in range(4):
                for u in (-.91,.91):
                    for h in (.18,1.977):
                        m.box(*turn(side,u,-1.16,z+h),.04,.04,.034,"827C72")
    door(m,0,-1.17,.32,False)
    if not m.far:
        for y in (-.94,-.795):
            m.rod((1.22,y,.35),(1.22,y,10.93),.039,IRON)
            for i in range(6):
                m.box(1.19,y,.6+1.91*i,.162,.109,.053,"79766C")
        m.box(1.22,-.866,.33,.18,.36,.57,IRON,.02)
        m.box(-1.21,0,.3,.12,.65,2.3,IRON)
        for k in range(9): m.box(-1.29,0,1.47+k*.105,.06,.55,.047,DARK)
    # Side landing at the top of the shaft, immediately below the flared room.
    m.box(1.55,.12,8.72,.86,1.73,.146,STONE)
    door(m,1.17,.12,8.866,True)
    for y in (-.71,.95):
        beam(m,(1.11,y,8.04),(1.86,y,8.75),.104,.14,IRON)
        for h in (9.37,9.875):
            m.box(1.57,y,h,.78,.047,.047,GOLD)
        for x in (1.21,1.935): m.box(x,y,8.85,.05,.05,1.061,GOLD)
    for h in (9.37,9.875):
        m.box(1.935,.12,h,.055,1.689,.05,GOLD)
    m.box(1.935,.12,8.85,.05,.05,1.064,GOLD)
    m.block(0,0,11.07,2.32,2.32,.78,"B9B1A2",.04,3.22/2.32)
    m.box(0,0,11.85,3.23,3.23,.81,CREAM,.054)
    m.box(0,0,12.66,3.26,3.26,.104,DARK)
    m.block(0,0,12.764,3.145,3.145,1.516,GLASS,0,3.804/3.145)
    for side in range(4):
        for j in range(4):
            a = j*.5-1
            beam(m,turn(side,a*1.575,-1.575,12.734),
                 turn(side,a*1.91,-1.91,14.31),.069,.085,DARK)
        if not m.far:
            # Vary pane tint by face and leave a dark reveal under the eaves.
            for j in range(4):
                a,b = j*.5-.98,j*.5-.52
                m.poly([turn(side,u*r,-r,h) for u,r,h in
                        [(a,1.59,12.82),(b,1.59,12.82),(b,1.90,14.24),(a,1.90,14.24)]],
                       ("486779","536F7C","466476","4D697C")[(side+j)%4])
    m.box(0,0,14.28,3.95,3.95,.095,DARK,.068)
    m.box(0,0,14.375,3.98,3.98,.188,"9B978E",.065)
    m.box(0,0,14.563,3.74,3.74,.042,IRON)
    m.box(.88,.86,14.59,.28,.28,.28,DARK)
    m.box(.88,.86,14.87,.069,.069,1.62,IRON)
    m.box(-.84,-.93,14.59,.21,.21,.175,DARK)
    m.box(-.84,-.93,14.76,.155,.155,.175,"E63624",.038)
    if not m.far:
        for h in (15.25,15.77,16.13): m.box(.88,.86,h,.28,.048,.045,DARK)
        m.box(-1.14,1.03,14.60,1.06,1.12,.09,SILVER,.05)
        m.box(-1.14,1.03,14.69,.9,.96,.045,IRON)
    roof_slot(m)


# Model coordinates shared with the empty pad and the settler's standing marker.
PAD = (.32,-.39,14.605)


def roof_slot(m):
    x,y,z = PAD
    n = 16 if not m.far else 8
    for a,b,r,c in [(0,.084,1.03,DARK),(.084,.112,.946,GOLD),(.112,.126,.815,IRON)]:
        m.post((x,y,z+a),(x,y,z+b),r,c,sides=n)
    m.box(x,y,z+.126,.67,.122,.01,CREAM)
    m.box(x,y,z+.127,.122,.67,.011,CREAM)


def manned_pod(m):
    """Open-topped civic pod. Its entire mesh group is optional in Godot."""
    x,y,z = PAD
    n = 12 if not m.far else 8
    shell = "899189"
    m.post((x,y,z+.122),(x,y,z+.19),.822,DARK,sides=n)
    m.post((x,y,z+.19),(x,y,z+.238),.771,IRON,sides=n)
    # Hollow surround with a dark lining, keeping the operator visible above its rim.
    def edge(i,r,h):
        a = (i-.5)*math.tau/n
        return x+math.sin(a)*r,y-math.cos(a)*r,z+h
    layers = [(.24,.74),(.43,.86),(.97,.86),(1.03,.84),(1.18,.82),(1.23,.77)]
    for i in range(n):
        for (a,r),(b,t),c in zip(layers,layers[1:],[IRON,shell,GOLD,DARK,IRON]):
            m.poly([edge(i,r,a),edge(i+1,r,a),edge(i+1,t,b),edge(i,t,b)],c)
        m.poly([edge(i,.77,1.23),edge(i+1,.77,1.23),edge(i+1,.655,1.23),edge(i,.655,1.23)],"BBC1AC")
        m.poly([edge(i,.655,1.23),edge(i+1,.655,1.23),edge(i+1,.655,.23),edge(i,.655,.23)],DARK)
    # Recessed blue front and gold accents tie the turret to the balcony and cabin.
    m.box(x,y-.845,z+.55,1.05,.45,.671,IRON,.108)
    m.box(x,y-1.083,z+.66,.93,.116,.445,"243843",.048)
    m.box(x,y-1.15,z+.746,.64,.049,.26,GLASS,.022)
    m.box(x,y-.94,z+1.182,1.117,.56,.083,shell,.089)
    m.box(x,y-.56,z+1.06,.785,.27,.123,DARK,.036)
    for s in (-1,1):
        m.box(x+s*.83,y,z+.573,.204,.696,.58,shell,.086)
        if m.far: continue
        m.box(x+s*.937,y,z+.66,.059,.488,.38,IRON,.017)
        m.box(x+s*.45,y-1.15,z+.73,.058,.055,.265,GOLD)
        if m.near:
            for d in (-.126,0,.126):
                m.box(x+s*.97,y+d,z+.738,.027,.049,.246,DARK)
            m.box(x+s*.268,y-.56,z+1.188,.126,.101,.028,GOLD)
    if not m.far:
        m.box(x,y-1.187,z+.852,.37,.039,.072,LAMP)


def compound(m):
    m.box(0,0,0,3.97,3.97,.165,STONE,.052)
    for side in range(4):
        def fence(u,h,w,d,th,c):
            x,y,_=turn(side,u,-1.88,h)
            m.box(x,y,h,d if side%2 else w,w if side%2 else d,th,c)
        for u in (-1.88,-.55,.55):
            fence(u,.165,.064,.064,1.94,IRON)
        for left,right in ((-1.88,-.55),(-.55,.55),(.55,1.88)):
            gate = side==0 and left==-.55
            w = right-left
            mid = (left+right)/2
            for h in (.24,2.03):
                fence(mid,h,w,.052,.048,IRON if not gate else SILVER)
            if m.far: continue
            n = 9 if m.near else 3
            for i in range(1,n):
                fence(left+w*i/n,.285,.014,.014,1.748,"768089")
            for i in range(1,13 if m.near else 4):
                fence(mid,.28+i*(.133 if m.near else .42),w,.012,.014,"80898A")
            if gate:
                fence(.43,1.04,.155,.12,.20,DARK)
                fence(.4,1.12,.19,.16,.042,SILVER)
    m.box(1.255,-.35,.165,.74,.69,.22,IRON)
    m.box(1.255,-.35,.38,.75,.70,1.61,CREAM,.042)
    m.box(1.255,-.71,.46,.66,.045,1.456,"D5D4CC")
    m.box(1.255,-.35,1.99,.80,.748,.057,SILVER)
    if not m.far:
        for j in range(7):
            m.box(1.255,-.75,1.48+.052*j,.37,.046,.028,IRON)
        m.box(1.47,-.764,1.11,.046,.05,.183,DARK)
        m.box(1.095,-.756,1.22,.074,.05,.034,LAMP)


def automated(m):
    compound(m)
    teal = "227382"
    m.block(0,0,.165,1.70,1.70,.181,IRON,.17)
    m.block(0,0,.346,1.48,1.48,.093,DARK,.14)
    if not m.far:
        for side in range(4):
            for s in (-1,1):
                beam(m,turn(side,s*.34,-.755,.39),turn(side,s*.34,-.52,1.33),.077,.144,IRON)
                m.box(*turn(side,s*.48,-.718,.346),.072,.072,.107,SILVER)
    # Tapered folded-metal column. Keep panel breaks readable in silhouette.
    def radius(z):
        return .68-.0195*z
    def segment(a,b,c,extra=0):
        r,t = radius(a)+extra,radius(b)+extra
        m.block(0,0,a,2*r,2*r,b-a,c,.31*r,t/r)
    heights = (.439,3.85,7.32,10.78,14.24,15.35,15.72,16.81)
    for i,(a,b) in enumerate(zip(heights,heights[1:])):
        segment(a,b,("ABB6BF","BDC6C9","CED4D7","DDE0DF",CREAM,teal,CREAM)[i])
        if not m.far:
            segment(b-.034,b,IRON,.006)
        if m.near:
            for side in range(4):
                for s in (-1,1):
                    for z in (a+.074,b-.074):
                        m.box(*turn(side,s*radius(z)*.53,-radius(z),z),.029,.029,.031,DARK)
    m.block(0,0,16.8,1.02,1.02,1.68,CREAM,.13)
    m.block(0,0,18.48,1.03,1.03,.107,SILVER,.135,.85)
    m.box(0,-.521,16.97,.708,.044,1.33,"D5D9D9",.035)
    if not m.far:
        for i in range(7):
            m.box(0,-.551,17.87+i*.048,.39,.043,.023,IRON)
        for x in (-.28,.28):
            m.box(x,-.556,17.12,.037,.06,.112,DARK)
    # Rounded drum and a separate blue canopy, carried on the same collar.
    n = 24 if m.near else 12 if not m.far else 8
    m.post((-.5,0,17.52),(-1.70,0,17.52),.577,CREAM,sides=n)
    m.post((-1.69,0,17.52),(-1.86,0,17.52),.576,CREAM,tip=.464,sides=n)
    m.post((-1.18,0,17.52),(-1.245,0,17.52),.587,IRON,sides=n)
    m.box(1.004,0,16.972,1.282,.412,.158,CREAM,.056)
    beam(m,(.353,0,16.54),(1.257,0,17.05),.287,.162,SILVER)
    m.post((1.37,0,17.12),(1.37,0,17.23),.344,DARK,sides=n)
    def ring(z,r):
        return [(1.37+r*math.cos(j*math.tau/n),r*math.sin(j*math.tau/n),z) for j in range(n)]
    m.solid([ring(h,r) for h,r in ((17.21,.33),(17.34,.49),(17.55,.568))],DARK)
    m.solid([ring(17.55,.599),ring(17.637,.599)],CREAM)
    m.solid([ring(17.637+.53*math.sin(a),.562*math.cos(a))
             for a in ([0,.24,.49,.75,1.01,1.27,1.48] if m.near else [0,.54,1.09,1.43])],"355472")
    if not m.far:
        for dx in (-.17,.17):
            m.rod((1.37+dx,-.415,17.404),(1.37+dx,-.527,17.404),.119,"182938")
            m.rod((1.37+dx,-.525,17.404),(1.37+dx,-.548,17.404),.078,GLASS)
        m.rod((-.88,0,16.98),(-.67,0,16.54),.046,DARK)
        m.rod((-.67,0,16.54),(-.296,0,16.59),.046,DARK)
    # Offset the aerial onto the left drum, leaving the crest for the fixed pod.
    m.box(-1.18,0,18.015,.34,.32,.24,IRON)
    m.box(-1.18,0,18.25,.114,.114,1.48,IRON)
    m.box(-1.18,0,19.72,.17,.17,.084,DARK)
    m.box(-1.18,0,19.804,.145,.145,.184,"F5442D",.047)
    m.box(-1.32,0,18.92,.39,.095,.106,IRON)
    m.post((-1.47,0,18.95),(-1.65,-.14,19.02),.105,CREAM,tip=.35,sides=n)
    m.post((-1.65,-.14,19.02),(-1.68,-.164,19.03),.35,SILVER,sides=n)
    automatic_pod(m,teal)


def automatic_pod(m,teal):
    """Permanent TL5+ version of the bunker's stylised wraparound visor."""
    n = 16 if m.near else 12 if not m.far else 8
    def band(z,top,r,t,c):
        m.post((0,0,z),(0,0,top),r,c,tip=t,sides=n)
    band(18.571,18.74,.6,.52,DARK)
    band(18.74,18.88,.52,.52,teal)
    band(18.88,19.14,.53,.91,CREAM)
    band(19.14,19.62,.89,.89,"182D38")
    band(19.62,19.86,.94,.69,CREAM)
    band(19.86,19.956,.686,.61,teal)
    band(19.956,19.992,.55,.55,IRON)
    for side in (-1,1):
        m.box(.876*side,0,19.07,.257,.71,.65,CREAM,.088)
        m.box(0,side*.89,19.29,.43,.094,.155,GOLD,.025)
        if m.far: continue
        m.box(side*1.008,0,19.18,.043,.494,.395,teal,.015)
        m.box(0,side*.946,19.323,.333,.031,.083,LAMP)
        if m.near:
            for y in (-.126,0,.126):
                m.box(side*1.035,y,19.245,.025,.045,.24,DARK)
    if not m.far:
        band(19.089,19.148,.887,.935,teal)
        band(19.58,19.631,.905,.942,IRON)


if __name__ == "__main__":
    project = Path(sys.argv[sys.argv.index("--project")+1])
    output = Path(sys.argv[sys.argv.index("--output")+1])
    kind = sys.argv[sys.argv.index("--kind")+1]
    grade = int(kind[-1])
    builders = {1:(timber,8.4), 2:(outpost,12.6), 3:(reinforced,16.5), 4:(automated,20)}
    builder, height = builders[grade]
    parts = [("MannedTurret",PAD,manned_pod)] if grade==3 else []
    markers = [("OperatorStand",(PAD[0],PAD[1]+.086,PAD[2]+.238))] if grade==3 else []
    export(project, output, kind, "Watchtower", f"WatchtowerG{grade}", builder,
           (2,2,height), wood=grade==1, lamps=grade!=1, modern=grade>=3,
           parts=parts, markers=markers)
