"""Two-storey TL4 depot. Coordinates in metres, public frontage at -Y."""
from math import cos, sin, tau

FRAME, RECESS, METAL = "393F46", "202A31", "90999F"
PANEL, BASE, CONCRETE = "E5E5DE", "CDCBC1", "A4A69F"
PETROL, ORANGE, GOLD = "225367", "E48332", "FFBD16"
GLASS, LAMP = "glass", "lamp"
DECK = 3.80
EAVE = 3.74


def ribbon(m, start, end, panes, wall, side, bottom, height, return_wall=False):
    """Inset strip window on an X or Y wall. Side is the outward normal sign."""
    def trim(a, b, z, h, depth, finish):
        c = (a+b)/2
        v = wall + side*depth/2
        if return_wall:
            m.box(v,c,z,depth,b-a,h,finish)
        else:
            m.box(c,v,z,b-a,depth,h,finish)

    if m.far:
        trim(start,end,bottom,height,.068,GLASS)
        return
    trim(start,end,bottom,height,.055,RECESS)
    trim(start+.065,end-.065,bottom+.075,height-.15,.068,GLASS)
    pitch = (end-start)/panes
    for i in range(1,panes):
        u = start+pitch*i
        trim(u-.032,u+.032,bottom,height,.095,FRAME)
    trim(start-.03,end+.03,bottom-.045,.055,.125,METAL)
    if m.near:
        for i in range(panes):
            u = start+pitch*(i+.5)
            if i % 3 != 0:
                trim(u-pitch*.26,u+pitch*.26,bottom+height-.32,.032,.073,"F8DBA3")
            trim(u-pitch*.43,u+pitch*.43,bottom+.115,.04,.072,"526772")
            # Quiet shapes of shelving behind the tinted upper glazing.
            if bottom > 4 and not return_wall and i % 2 == 0:
                for j in range(3):
                    a = u + pitch*(j*.24-.37)
                    trim(a,a+pitch*.22,bottom+.16,.31-.05*(j%2),.071,"485C67")
                trim(u-pitch*.39,u+pitch*.37,bottom+.48,.034,.072,"6F8085")


def shell(m):
    if m.near:
        # Cut out the two drain pits, leaving a narrow kerb around each grate.
        m.box(0,0,0,11.88,7.23,.105,CONCRETE)
        for side in (-1,1):
            for a,b in ((-5.94,5.305),(5.795,5.94)):
                m.box(side*(a+b)/2,side*3.7975,0,b-a,.365,.105,CONCRETE)
            m.box(side*5.55,side*3.9725,0,.49,.015,.105,CONCRETE)
    else:
        m.box(0,0,0,11.88,7.96,.105,CONCRETE)
    # The right rear return encloses the landing door, leaving the flight open.
    m.box(-.76,.03,.105,9.84,6.50,3.49,BASE)
    m.box(4.93,2.82,.105,1.54,.92,6.78,BASE)
    m.box(-.76,.005,3.59,10.04,6.73,3.25,PANEL)
    m.box(-.76,.005,3.52,10.23,6.86,.28,FRAME)
    m.box(4.95,2.86,3.52,1.70,1.14,.28,FRAME)
    m.box(0,0,6.82,11.68,7.18,.30,FRAME)
    m.box(0,0,6.935,11.73,7.23,.145,ORANGE)
    for x in (-5.53,-2.10,.00,4.03):
        m.box(x,-3.255,.105,.27,.27,3.42,FRAME)
        if m.near:
            m.box(x,-3.255,.105,.365,.34,.13,METAL)
            m.box(x,-3.255,3.36,.36,.34,.155,FRAME)
    for x in (-5.54,5.53):
        m.box(x,3.25,.105,.265,.265,6.72,FRAME)
    # High-contrast shield on the continuous petrol-coloured bay.
    m.box(-4.74,-3.406,3.8,1.38,.095,3.02,PETROL)
    outline = [(0,.50),(-.20,.395),(-.42,.37),(-.395,.06),(-.31,-.21),
               (-.17,-.385),(0,-.53),(.17,-.385),(.31,-.21),(.395,.06),(.42,.37),(.20,.395)]
    m.poly([(-4.74+u,-3.456,5.31+v) for u,v in outline],"FFF1CC")
    ribbon(m,-4.04,4.19,5,-3.36,-1,4.37,1.72)
    ribbon(m,-5.14,4.0,6,3.37,1,4.37,1.72)
    ribbon(m,-2.91,2.85,4,-5.78,-1,4.37,1.72,True)
    ribbon(m,-2.78,2.79,4,-5.68,-1,1.20,1.45,True)
    if m.far:
        return
    ribbon(m,-2.88,1.30,3,4.16,1,1.20,1.45,True)
    ribbon(m,-2.94,.35,2,4.26,1,4.62,1.46,True)
    ribbon(m,-4.74,4.66,6,3.28,1,1.20,1.45)
    for x in (-5.67,4.14):
        m.box(x,-3.396,3.80,.125,.10,3.02,FRAME)
    if m.near:
        for i in range(1,6):
            x = -4.04+i*8.23/6
            for z,h in ((3.8,.53),(6.09,.73)):
                m.box(x,-3.363,z,.018,.013,h,METAL)
        for i in range(1,7):
            x = -5.68+i*11.36/7
            m.box(x,3.281,.105,.018,.01,3.41,CONCRETE)
            m.box(x,3.373,3.80,.018,.012,3.02,METAL)
        for i in range(1,5):
            y = -3.22+i*1.30
            m.box(-5.681,y,.105,.01,.018,3.41,CONCRETE)
            m.box(-5.781,y,3.8,.01,.018,3.02,METAL)
        m.box(-.76,-3.239,.106,9.84,.07,.19,CONCRETE)


def door(m,x,y,z):
    if not m.far:
        m.box(x,y-.04,z,1.14,.12,2.38,RECESS)
    m.box(x,y-.10,z+.035,1.01,.055,2.275,FRAME)
    if not m.far:
        m.box(x,y-.135,z+1.31,.395,.038,.69,RECESS)
        m.box(x,y-.151,z+1.36,.31,.022,.59,GLASS)
        m.box(x+.34,y-.168,z+1.01,.21,.11,.043,METAL)
        m.box(x,y-.105,z+2.60,1.04,.21,.18,FRAME)
        m.box(x,y-.214,z+2.632,.91,.04,.103,LAMP)
    if m.near:
        for h in (.29,1.95):
            m.box(x-.50,y-.14,z+h,.042,.052,.21,METAL)
        m.box(x+.41,y-.14,z+.92,.07,.05,.24,METAL)


def frontage(m):
    door(m,-1,-3.22,.105)
    door(m,4.98,2.36,DECK)
    if not m.far:
        m.box(2.01,-3.262,.105,3.68,.12,3.04,RECESS)
    m.box(2.01,-3.335,.115,3.51,.05,2.93,"BDBFC0")
    ribbon(m,.36,3.66,4,-3.36,-1,1.77,.46)
    if m.near:
        for i in range(1,16):
            z = .115+2.93*i/16
            if not 1.75 < z < 2.24:
                m.box(2.01,-3.364,z,3.49,.016,.017,"7E8184")
        m.box(-.28,-3.29,1.43,.18,.17,.37,METAL,.024)
        m.box(-.28,-3.38,1.56,.103,.024,.15,RECESS)
        m.box(-.28,-3.39,1.49,.05,.024,.04,GOLD)
    for x in (.29,3.75):
        m.rod((x,-3.74,.105),(x,-3.74,1.16),.113,GOLD)
        if not m.far:
            m.box(x,-3.74,.106,.35,.32,.08,FRAME)
            m.rod((x,-3.74,1.16),(x,-3.74,1.205),.09,GOLD)
    m.box(-3.69,-3.28,1.01,2.50,.16,1.56,RECESS)
    m.box(-3.69,-3.61,.93,2.72,.69,.11,METAL)
    m.slab(-5.13,-2.25,-3.96,-3.21,lambda x,y:2.57+.24*(y+3.21),.085,"CDD1CD")
    if m.far:
        return
    for x in (-4.92,-2.46):
        m.box(x,-3.53,1.04,.083,.53,1.39,FRAME)
        m.rod((x,-3.28,.46),(x,-3.84,.94),.044,FRAME)
        m.rod((x,-3.34,1.86),(x,-3.86,2.35),.044,FRAME)
    m.box(-3.69,-3.67,2.34,2.34,.11,.065,LAMP)
    if m.near:
        m.supplies(-4.08,-3.60,1.04)
        m.cases(-2.94,-3.59,1.04,.71,3)
        m.box(-3.34,-3.59,1.04,.055,.46,1.34,METAL)
        for i in range(17):
            x = -5.05+i*.17
            m.rod((x,-3.95,2.40),(x,-3.22,2.575),.014,METAL)
    else:
        m.box(-3.69,-3.56,1.04,2.10,.36,.71,"888265")


def stairs(m):
    start, end, floor = -3.78, 1.11, .105
    run, rise = end-start, DECK-floor
    def height(x,y):
        return floor+(y-start)*rise/run
    m.box(5.00,1.74,DECK-.21,1.50,1.26,.21,FRAME)
    m.box(5.63,1.23,floor,.17,.17,DECK-.21-floor,FRAME)
    if m.far:
        m.slab(4.34,5.66,start+.22,end,height,.16,FRAME)
    else:
        for i in range(20):
            y = start+run*i/20
            z = floor+rise*(i+1)/20
            m.box(5,y+run/40,z-.073,1.25,run/20+.012,.073,METAL)
            if m.near:
                m.box(5,y+.02,z-rise/20,1.20,.043,rise/20-.07,FRAME)
    for x in (4.36,5.64):
        if not m.far:
            m.slab(x-.06,x+.06,start,end,lambda x,y:height(x,y)+.19,.19,FRAME)
        for h in ((1.07,) if m.far else (.57,1.07)):
            m.rod((x,start,floor+h),(x,end,DECK+h),.044,GOLD)
            m.rod((x,end,DECK+h),(x,2.36,DECK+h),.044,GOLD)
        intervals = 1 if m.far else 4
        for i in range(intervals+1):
            y = start+i*run/intervals
            z = height(x,y)
            m.box(x,y,z,.069,.069,1.07,GOLD)
        if not m.far:
            m.box(x,2.27,DECK,.069,.069,1.07,GOLD)
    if m.near:
        m.rod((5.63,1.23,DECK-1.02),(5.63,2.01,DECK-.21),.07,FRAME)
        m.box(5.63,1.23,.105,.30,.30,.09,METAL)


def roof_z(x,y):
    return 7.42-.068*abs(y)


def roof(m):
    m.box(0,0,7.12,11.64,7.0,.05,FRAME)
    for side in (-1,1):
        a,b = sorted((0,side*EAVE))
        m.slab(-5.86,5.86,a,b,roof_z,.12,"959DA3")
        for x in (-5.82,5.82):
            # Close the shallow gable above the fascia.
            edge = [(x,y,7.16) for y in (a,b)] + [(x,0,7.39)]
            m.poly(edge if x > 0 else edge[::-1],FRAME)
        if not m.far:
            for x in (-5.84,5.84):
                m.slab(x-.052,x+.052,a,b,lambda x,y:roof_z(x,y)+.085,.24,FRAME)
        if m.near:
            for i in range(-12,13):
                x = i*.455
                m.slab(x-.014,x+.014,a,b,lambda x,y:roof_z(x,y)+.038,.04,"BBC0BE")
        for x in (-3.64,-1.365,.91):
            lo,hi = sorted((side*.18,side*2.73))
            if m.far:
                m.slab(x-.49,x+.49,lo,hi,lambda x,y:roof_z(x,y)+.11,.115,"B6D1D9")
                continue
            m.slab(x-.53,x+.53,lo,hi,lambda x,y:roof_z(x,y)+.098,.104,FRAME)
            m.slab(x-.463,x+.463,lo+.065,hi-.065,lambda x,y:roof_z(x,y)+.11,.028,"B6D1D9")
            if m.near:
                for j in range(1,4):
                    y = lo+(hi-lo)*j/4
                    m.slab(x-.472,x+.472,y-.023,y+.023,lambda x,y:roof_z(x,y)+.122,.018,METAL)
                m.slab(x-.028,x+.028,lo,hi,lambda x,y:roof_z(x,y)+.123,.015,METAL)
    m.box(0,0,7.409,11.70,.22,.069,FRAME)
    m.box(3.63,-1.17,7.285,1.26,1.14,.15,FRAME)
    m.box(3.63,-1.17,7.435,1.12,.97,.493,"CBCEC9")
    if not m.far:
        m.box(3.63,-1.66,7.47,.99,.04,.40,RECESS)
        m.box(3.63,-1.17,7.928,1.21,1.04,.048,METAL)
    if m.near:
        for j in range(5):
            m.box(3.63,-1.701,7.51+j*.076,1.01,.082,.026,METAL)


def rainwater(m,side):
    # A 1:160 fall into a sump at the low end, mirrored at the opposite eave.
    x = side*5.55
    cy = side*3.80
    pipe_y = side*3.572
    grate_y = side*3.79
    def invert(u,v):
        return 6.964 + abs(x-u)/160
    assert 3.69 < EAVE < 3.91 and invert(x,cy) < invert(-x,cy) < roof_z(x,cy)-.10
    if m.far:
        m.box(0,cy,6.961,11.78,.225,.19,ORANGE)
        m.box(x,pipe_y,.105,.15,.16,6.88,METAL)
        return
    # Leave a real opening in the sole, bounded by the two upstands and stop ends.
    lo,hi = sorted((side*3.69,side*3.91))
    for a,b in ((-5.89,x-.10),(x+.10,5.89)):
        m.slab(a,b,lo,hi,invert,.023,FRAME)
    for y in (lo,hi):
        m.box(0,y,6.943,11.78,.024,.183,FRAME)
    for end in (-5.89,5.89):
        m.box(end,cy,6.943,.028,.244,.183,FRAME)
    m.box(0,side*3.929,6.96,11.78,.018,.146,ORANGE)
    if m.near:
        m.box(0,side*3.921,7.11,11.81,.048,.036,METAL)
        for j in range(-6,7):
            u = j*.84
            m.box(u,side*3.754,6.917,.06,.37,.035,METAL)
            m.box(u,side*3.943,6.919,.045,.028,.205,METAL)
    # Open square-to-round hopper followed by two bends, vertical stack and shoe.
    path = [(3.80,6.807),(3.80,6.68),(3.572,6.438),(3.572,.50),(3.79,.28),(3.79,.20)]
    n = 8 if m.near else 4
    rings = [[(x+dx,cy+dy,6.952) for dx,dy in
              ((.114,0),(.114,.114),(0,.114),(-.114,.114),(-.114,0),
               (-.114,-.114),(0,-.114),(.114,-.114))[::8//n]]]
    for i,(y,z) in enumerate(path):
        y0,z0 = path[max(0,i-1)]
        y1,z1 = path[min(i+1,len(path)-1)]
        # The local ring is perpendicular to the pipe centreline at the bend.
        slope = side*(y1-y0)/(z0-z1)
        r = .079/(1+slope*slope)**.5
        rings.append([(x+.079*cos(tau*k/n),side*y+r*sin(tau*k/n),
                       z+r*slope*sin(tau*k/n)) for k in range(n)])
    for upper,lower in zip(rings,rings[1:]):
        for j in range(n):
            m.poly([lower[j-1],lower[j],upper[j],upper[j-1]],METAL)
    if m.near:
        for z in (.60,2.02,3.65,5.23,6.30):
            m.box(x,side*3.437,z,.095,.285,.073,FRAME)
            m.rod((x,pipe_y,z),(x,pipe_y,z+.073),.094,FRAME)
        m.rod((x,cy,6.715),(x,cy,6.787),.092,FRAME)
        # Return the rim into the bore, with a dark inner wall above the shoe.
        bore = [(u+.16*(x-u),v+.16*(grate_y-v),z) for u,v,z in rings[-1]]
        for j in range(n):
            m.poly([rings[-1][j-1],bore[j-1],bore[j],rings[-1][j]],FRAME)
            a,b = bore[j-1],bore[j]
            m.poly([b,a,(*a[:2],.28),(*b[:2],.28)],RECESS)
    # Flush gully with independent iron bars directly below the open shoe.
    assert side*path[-1][0] == grate_y and path[-1][1] > .135
    if m.near:
        m.box(x,grate_y,0,.49,.35,.042,RECESS)
        for j in range(-4,5):
            m.box(x+j*.051,grate_y,.078,.022,.32,.027,METAL)
        for dy in (-.157,.157):
            m.box(x,grate_y+dy,.078,.49,.036,.027,METAL)
    else:
        m.box(x,grate_y,.105,.49,.35,.008,RECESS)


def modern_depot(m):
    # Keep named selections for editing, without splitting the runtime surfaces.
    m.sections = {}
    for name,build in (("Envelope",shell),("Entrances",frontage),("Stair and landing",stairs),
                       ("Roof",roof),("Front rainwater",lambda m:rainwater(m,-1)),
                       ("Rear rainwater",lambda m:rainwater(m,1))):
        start = len(m.vertices)
        build(m)
        m.sections[name] = list(range(start,len(m.vertices)))
