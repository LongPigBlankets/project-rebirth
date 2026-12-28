"""Draft of the Rolling Mill, grades 1 to 3, on 20 x 24 m: the place of Cooling and its two tanks behind the casting wheel (owner, 28 December 2026).
Hot ingots come in at the back and ride a snaking roller table through five stands in a row (the serpentine the owner chose on 24 December, now with single pieces). Machines stand inside, between and above the turns.

    blender -b --factory-startup --python docs/plans/rolling_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/rolling_draft.py sheet OUT_FOLDER
"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/rolling_mill"; FD, BD = (.62, -1., .66), (-.62, 1., .66); AIM = (10, 12, 3.7); WIDE = 33.6; PW, PH = 1200, 920


def seen(p, d=FD):
    """Where a place of the plot lies in the picture, from 0 to 1."""
    k = math.sqrt(sum(q*q for q in d)); n = [q/k for q in d]; h = math.hypot(n[0], n[1]); r = (-n[1]/h, n[0]/h, 0); u = (n[1]*r[2]-n[2]*r[1], n[2]*r[0]-n[0]*r[2], n[0]*r[1]-n[1]*r[0]); v = [a-b for a, b in zip(p, AIM)]
    return .5+sum(a*b for a, b in zip(v, r))/WIDE, .5+sum(a*b for a, b in zip(v, u))/WIDE*PW/PH


TEXT = (("G1, Tech Level 1", "Dark iron and brick, all salvaged and rusty: five old stands on one", "shaft. Hot iron, steel and copper; lead goes in cold", dict(a0=("flywheel", 40, 90, (.75, 13.5, 8.6)), a1=("water tank over the turn", 860, 130, (16.5, 17.7, 7.8)), a2=("cabin between the turns", 20, 330, (9.15, 8.5, 4.7)), a3=("beam joints", 60, 860, (4.1, 3.6, 1.2)), a4=("iron beams cool here", 380, 860, (12.2, 2.4, 1.3)), a5=("metal waste", 960, 800, (19.1, 5.7, 1.4)), b0=("hot ingots come in", 340, 850, (9., 23.8, 1.5)), b1=("smoke rises from the hood", 20, 60, (9.2, 17.3, 6.8)), b2=("belt from outside", 880, 800, (.72, 21.4, 2.4)), b3=("brick tunnel keeps them hot", 760, 60, (6.3, 22.2, 3.2)))),
        ("G2, Tech Level 3", "Adds a motor for every stand, a furnace that heats cold metal and old", "sheet again, and a zinc bath", dict(a0=("+ a motor for each stand", 60, 70, (5.85, 13.5, 5.)), a1=("tanks and coolers over the turns", 700, 40, (14.5, 17.8, 7.)), a2=("+ zinc bath", 40, 860, (3.2, 1.2, 1.1)), a3=("cold metal goes in here", 860, 800, (19.7, 22.2, 1.8)), b0=("+ tunnel furnace", 40, 800, (15.5, 23.6, 2.6)), b1=("hot ingots", 380, 850, (9., 23.6, 1.5)), b2=("+ outlet for the smoke", 860, 820, (.1, 19.5, 1.9)))),
        ("G3, Tech Level 4", "Adds a finishing stand for thin sheet, also from alloys. Stands under", "covers, front turns under glass, smoke through a filter to the outlet", dict(a0=("turns under glass", 40, 120, (5.6, 8.2, 3.)), a1=("filter over the turn", 860, 40, (15.8, 17.8, 10.5)), a2=("+ finishing stand", 930, 800, (17.9, 9.4, 4.4)), a3=("thin sheets", 420, 860, (12.6, 2.2, 1.9)), b0=("furnace", 40, 800, (15.5, 23.6, 2.6)), b1=("oil and fans over the turn", 460, 90, (9.6, 18., 7.4)), b2=("outlet for the smoke", 880, 820, (.1, 19.6, 1.9)))))


def sheet(D):
    import shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = PW, PH; o = Image.new("RGB", (W*3, H*2+350), PAPER); d = ImageDraw.Draw(o); d.text((40, 24), "Rolling Mill, grades 1 to 3", font=F(56, 1), fill=INK); d.text((40, 96), "Free drafts at one scale on 20 x 24 m, the place of Cooling and its tanks. Single hot ingots snake through five stands; machines stand inside, between and above the turns.", font=F(32), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; X = W*i; o.paste(Image.open(D/f"front_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, 155)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+345)); (D/f"plain_{g}.png").exists() and shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        L = []
        for key, (t, x, y, q) in tags.items(): back = key[0] == "b"; u, v = seen(q, BD if back else FD); y0 = H+345 if back else 155; p = (X+u*W, y0+(1-v)*H); w = d.textlength(t, F(27, 1))+24; x = min(x, W-w-12)+X; y += y0; L.append((t, x, y, w)); d.line((*p, min(max(p[0], x+10), x+w-10), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white")
        for t, x, y, w in L: d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+5), t, font=F(27, 1), fill="white")
        d.text((X+40, H+172), head, font=F(42, 1), fill=INK); [d.text((X+40, H+228+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+W-40, H+365), f"G{i+1} from behind", font=F(34, 1), fill="white", anchor="ra")
        if i: d.line((X, 155, X, H*2+350), fill=PAPER, width=10)
    o.resize((o.size[0]*13//20, o.size[1]*13//20), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


if "sheet" in sys.argv: sheet(Path(sys.argv[-1])); sys.exit()
C_ = (HERE/"compressor_draft.py").read_text(); R_ = (HERE/"contactor_rain_draft.py").read_text(); K_ = (HERE/"condenser_draft.py").read_text(); W_ = (HERE/"drawing_draft.py").read_text()
exec(R_[R_.index("\nOLD = "):R_.index("\ndef g1():")]); exec(C_[C_.index("\nE = V((1, 0, 0))"):C_.index("\n\nZC = 3.0\n")]); exec(K_[K_.index("\ndef rloft("):K_.index("\ndef off(")]); exec(W_[W_.index("\nCU = "):W_.index("\ndef g1():")])
exec(W_[W_.index("\ndef slab_y_("):W_.index("\n\ndef g2():")])
import random
B = [paint(f"piece {i}", c, .6, 0, e, k) for i, (c, e, k) in enumerate((("ffc56a", (1., .55, .12), 1.), ("fba246", (1., .42, .07), .95), ("f07a2c", (1., .28, .04), .9)))]
W2 = paint("hot metal 2", "b4582c", .6, 0, (.9, .2, .03), .4); W3 = mat("hot metal 3", "6d5049", .7, .2, .2); COLD = mat("new steel", "a3aaad", .32, .7); ALU = mat("bright coil", "cdd1d1", .22, .8); CUP = mat("copper plate", "c0754a", .3, .75); LEAD = mat("lead sheet", "6f767c", .55, .4); ZN = mat("liquid zinc", "dfe4e5", .08, .9); SHEETM = mat("shiny duct", "bcc2c4", .2, .85)


from mathutils import Matrix
def grooves(a, b, r, n, deep=.17):
    """The grooves that give a beam its shape, along a roll from a to b."""
    s = (b-a)/max(1, n); return [(a+s*i+s*u, r-v) for i in range(n) for u, v in ((.16, 0), (.27, deep), (.73, deep), (.84, 0))]
def skip(x0, x1, y0, y1, h, m, n=26, seed=4):
    """The bin for cut-off ends, plainly full."""
    box(x0, x1, y0, y1, .25, .45, m); [box(a, b, c, d, .25, h, m) for a, b, c, d in ((x0, x0+.1, y0, y1), (x1-.1, x1, y0, y1), (x0, x1, y0, y0+.1), (x0, x1, y1-.1, y1))]; box(x0-.05, x1+.05, y0-.05, y0+.13, h-.12, h+.02, STEEL); box(x0-.05, x1+.05, y1-.13, y1+.05, h-.12, h+.02, STEEL); box(x0+.1, x1-.1, y0+.1, y1-.1, .45, h-.35, W3); e = random.Random(seed)
    for i in range(n): a, b = e.uniform(x0+.45, x1-.45), e.uniform(y0+.4, y1-.4); o = box(-.36, .36, -.13, .13, -.06, .06, (W3, COLD, W2, ROD, STEEL, W3)[i % 6]); o.location = (a, b, h-.28+e.uniform(0, .4)); o.rotation_euler = (e.uniform(-.5, .5), e.uniform(-.5, .5), e.uniform(0, 3))
def beam(x0, x1, y, z, m, h=.34, w=.30):
    """A rolled steel beam lying on its lower flange, z its underside."""
    [box(x0, x1, y-w/2, y+w/2, a, a+.055, m) for a in (z, z+h-.055)]; box(x0, x1, y-.028, y+.028, z+.05, z+h-.05, m)
def beamstack(x0, x1, y, m, n=3, k=2, h=.34):
    """Finished beams in a pile, timber between the layers."""
    for j in range(k): z = .40+j*(h+.09); [box(x0+q, x0+q+.14, y-.24, y+.36*(n-1)+.24, z-.13, z, WOOD) for q in (.6, (x1-x0)*.5, x1-x0-.8)]; [beam(x0+.12*((i+j) % 2), x1-.1*((i*2+j) % 3), y+.36*i, z, m, h) for i in range(n)]
def joint(x, y, z, kind, m, g, L=.98, h=.36):
    """A beam joint lying flat: short beam ends that meet in a plated corner, tee or cross, with a bolted plate at each open end."""
    for u, v in {"knee": ((1, 0), (0, 1)), "tee": ((1, 0), (-1, 0), (0, 1)), "cross": ((1, 0), (-1, 0), (0, 1), (0, -1))}[kind]:
        flat = lambda a, b, w, z0, z1, m: box(*sorted((x+u*a-v*w, x+u*b+v*w)), *sorted((y+v*a-u*w, y+v*b+u*w)), z0, z1, m); [flat(.1, L, .17, a, a+.055, m) for a in (z, z+h-.05)]; flat(.1, L, .028, z+.05, z+h-.05, m); flat(L, L+.06, .27, z-.06, z+h+.06, g); [flat(L+.05, L+.085, .03, z+q, z+q+.05, DARK) for q in (.06, h-.11)]
    [box(x-.3, x+.3, y-.3, y+.3, a, a+.04, g) for a in (z-.04, z+h)]
    for u, v in {"knee": ((1, 1),), "tee": ((1, 1), (-1, 1)), "cross": ((1, 1), (-1, 1), (1, -1), (-1, -1))}[kind]: mesh([(x+u*a, y+v*b, zz) for zz in (z+h, z+h+.04) for a, b in ((.1, .1), (.72, .1), (.1, .72))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], g)
def joints(m, g, y0=2.5):
    """The yard when the mill rolls for frames: beam joints of three kinds in two layers on timbers."""
    for q in (y0-.45, y0+.45): box(.7, 7.6, q-.08, q+.08, .25, .42, WOOD)
    for k, x in (("cross", 1.8), ("tee", 4.05), ("knee", 5.5), ("knee", 6.45)):
        for j in range(3 if k == "knee" else 2): joint(x, y0-(0 if k == "cross" else .55), .48+.5*j, k, m, g, .98 if k != "knee" else .82)
def bundles(x, y, L, m, n=3):
    """Finished goods: bars tied in bundles."""
    for i in range(n): c = (y+.55*i, .62); [tube([(x, c[0]+a, c[1]+b), (x+L, c[0]+a, c[1]+b)], .065, m) for a in (-.14, 0, .14) for b in (-.14, 0, .14)]; [box(x+q, x+q+.07, c[0]-.23, c[0]+.23, c[1]-.23, c[1]+.23, DARK) for q in (.5, L-.6)]
    [box(x+q-.08, x+q+.08, y-.35, y+.55*(n-1)+.35, .25, .4, WOOD) for q in (.6, L/2, L-.6)]
def plates(x0, x1, y0, y1, n, m): [box(x0+.03*(i % 3), x1-.03*((i+1) % 3), y0, y1, .42+.075*i, .475+.075*i, m if i % 4 else STEEL) for i in range(n)]; [box(x0+.1, x1-.1, y0+q, y0+q+.16, .25, .42, WOOD) for q in (.25, (y1-y0)-.4)]
def spare(x, y0, y1, r, m, n=2, cut=9):
    """Spare rolls on a stand: plain ones for sheet and plates; `cut` is one with grooves."""
    for i in range(n): c = (x+(2*r+.12)*i, y0, .95); lathe(c, Nn, [(0, 0), (0, r*.5), (.5, r*.5), (.5, r), *(grooves(.5, y1-y0-.5, r, 3) if i == cut else ()), (y1-y0-.5, r), (y1-y0-.5, r*.5), (y1-y0, r*.5), (y1-y0, 0)], INOX if i % 2 else STEEL, 48)
    [box(x-r-.1, x+(2*r+.12)*(n-1)+r+.1, y-.1, y+.1, .25, .95-r*.45, m) for y in (y0+.25, y1-.25)]
def crane(z, x0, x1, y0, y1, yb, m, hang=6.4, w=.42):
    """A yellow travelling crane over the stand, on rails between four columns."""
    [(box(x-w/2, x+w/2, y-w/2, y+w/2, .25, z-.7, m), box(x-w, x+w, y-w, y+w, .25, .4, m)) for x in (x0, x1) for y in (y0, y1)]; [(box(x-.2, x+.2, y0-.5, y1+.5, z-.7, z, m), box(x-.05, x+.05, y0-.5, y1+.5, z, z+.1, STEEL)) for x in (x0, x1)]; [bar((x, y+s*.1, z-2.1), (x, y+s*1.5, z-.7), .16, .16, m) for x in (x0, x1) for y, s in ((y0, 1), (y1, -1))]
    [box(x0-.35, x1+.35, yb+q-.17, yb+q+.17, z+.15, z+.85, YEL) for q in (-.75, .75)]; [box(x-.3, x+.3, yb-1.15, yb+1.15, z+.1, z+.5, YEL) for x in (x0, x1)]; xm = (x0+x1)/2-1.; box(xm-.7, xm+.7, yb-.95, yb+.95, z+.85, z+1.25, YEL); lathe((xm-.45, yb, z+1.5), E, [(0, 0), (0, .3), (.9, .3), (.9, 0)], MTEAL, 32); [tube([(xm+q, yb, z+.9), (xm+q, yb, hang+.5)], .03, DARK) for q in (-.16, .16)]; box(xm-.26, xm+.26, yb-.16, yb+.16, hang, hang+.6, YEL); lathe((xm, yb-.07, hang-.25), Nn, [(0, .12), (0, .22), (.14, .22), (.14, .12), (0, .12)], STEEL, 24)
BRICK = mat("old brick", "8a5a48", .9, 0, .2)
LX = (4.2, 7.5, 10.8, 14.1, 17.4); YS = 13.5; YA, YB, YR, RC = 7.9, 19.0, 22.2, 1.2          # five lanes, the row of stands, the front and rear turns, the run along the back
LO, HI = {1: (1.05, 1.95), 2: (1.2, 1.2), 3: (1.75, 1.75)}[G]; RACK = LO+.02
HEAT = [paint(f"heat {i}", c, .6, 0, e, k) for i, (c, e, k) in enumerate((("ffbe3c", (1., .46, .05), .55), ("ffa830", (1., .37, .035), .55), ("fb9028", (1., .29, .025), .55), ("f27722", (1., .22, .02), .55), ("e86222", (1., .17, .02), .55), ("d44e22", (1., .13, .015), .5)))]


def route():
    """The middle of the snaking roller table, every 10 cm: from the casting wheel at the back edge, west along the back, then five lanes with squarish turns. Three rolls one above the other let G1 roll north on the upper level, so there its turns climb and fall."""
    S = []
    def line(a, b, z0, z1): S.append([(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, z0+(z1-z0)*t) for t in (i/24 for i in range(25))])
    def turn(a, b, z0, z1, y, s): r = RC; P = [(a+r-r*math.cos(q), y+s*r-s*r*math.sin(q)) for q in (math.pi/2*i/10 for i in range(11))]+[(b-r+r*math.sin(q), y+s*r-s*r*math.cos(q)) for q in (math.pi/2*i/10 for i in range(11))]; k = len(P)-1; S.append([(*p, z0+(z1-z0)*i/k) for i, p in enumerate(P)])
    arc = lambda c, a0, a1, z0, z1: S.append([(c[0]+RC*math.cos(math.radians(a0+(a1-a0)*i/10)), c[1]+RC*math.sin(math.radians(a0+(a1-a0)*i/10)), z0+(z1-z0)*i/10) for i in range(11)])
    line((9., 23.95), (9., YR+RC), 1.05, 1.05); arc((9.-RC, YR+RC), 0, -90, 1.05, 1.05); line((9.-RC, YR), (LX[0]+RC, YR), 1.05, LO); arc((LX[0]+RC, YR-RC), 90, 180, LO, LO); y = YR-RC
    for i, x in enumerate(LX):
        z = HI if i % 2 else LO; e = 1.0 if i == 4 else (YA+RC if i % 2 == 0 else YB-RC); line((x, y), (x, e), z, z); y = e
        if i < 4: turn(x, LX[i+1], z, LO if i % 2 else HI, YB if i % 2 else YA, -1 if i % 2 else 1)
    P = [p for q in S for p in q]; P = [P[0]]+[b for a, b in zip(P, P[1:]) if (V(a)-V(b)).length > 1e-4]; D = [0.]
    for a, b in zip(P, P[1:]): D.append(D[-1]+(V(a)-V(b)).length)
    return P, D
WAY, DIST = route(); LONG = DIST[-1]
import bisect
def at(s):
    """Place, direction and left hand at the distance s along the table."""
    i = max(1, min(len(DIST)-1, bisect.bisect_left(DIST, s))); a, b = V(WAY[i-1]), V(WAY[i]); t = (b-a).normalized(); return a+t*(s-DIST[i-1]), t, V((-t.y, t.x, 0)).normalized()
def instand(p, d=.95): return abs(p.y-YS) < d and p.x > 3
def snake(m, leg, roll=STEEL, w=1.4):
    """Rollers, side beams and legs of the whole table, open where the stands are."""
    F, W = [], []; n = 10; s = .2
    while s < LONG-.1:
        p, t, l = at(s); s += .40
        if instand(p, .55): continue
        k = len(W); u = l.cross(t); c = p-V((0, 0, .13)); W += [tuple(c+l*q*(w/2-.06)+(t*math.cos(a)+u*math.sin(a))*.125) for q in (-1, 1) for a in (math.tau*i/n for i in range(n))]; F += [(k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)]
    o = mesh(W, F, roll); [setattr(q, "use_smooth", True) for q in o.data.polygons]
    for side in (-1, 1):
        run = []; runs = [run]; s = 0.
        while s <= LONG:
            p, t, l = at(s)
            if instand(p, .98): (run and (run := [], runs.append(run)))
            else: run.append((p, l))
            s += .2
        for r in runs:
            if len(r) < 2: continue
            Q = [tuple(p+l*side*o+V((0, 0, z))) for p, l in r for o, z in ((w/2-.05, -.36), (w/2+.07, -.36), (w/2+.07, .13), (w/2-.05, .13))]; k = len(r); mesh(Q, [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(k-1) for j in range(4)]+[(0, 1, 2, 3), (4*k-1, 4*k-2, 4*k-3, 4*k-4)], m)
    s = .5
    while s < LONG:
        p, t, l = at(s); s += 1.75
        if not instand(p, 1.2): [box(q.x-.08, q.x+.08, q.y-.08, q.y+.08, .25, p.z-.3, leg) for q in (p+l*.7, p-l*.7)]
def lump(s, L, w, h, m):
    """One piece lying on the table at s, turned with it."""
    p, t, l = at(s); u = t.cross(l).normalized(); u = u if u.z > 0 else -u; p = p+u*.012; mesh([tuple(p+t*a*L/2+l*b*w/2+u*c*h) for c in (0, 1) for b in (-1, 1) for a in (-1, 1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
def load(kind):
    """Single pieces on their way, longer and thinner after each stand, and one finished length behind the last."""
    size = ((.95, .46, .36), (1.1, .56, .25), (1.25, .64, .18), (1.4, .7, .13), (1.5, .76, .10)); s = .55
    GATE = [DIST[k] for k in range(1, len(WAY)) if WAY[k][0] > 3 and WAY[k-1][1] != YS and (WAY[k-1][1]-YS)*(WAY[k][1]-YS) <= 0]
    while s < GATE[4]-1.: n = sum(s > q for q in GATE); L, w, h = size[n]; lump(s, L, w, h, HEAT[n]); s += L+.62
    if kind == "beams": beamy(LX[4], 8.1, 12.6, LO+.01, HEAT[4])
    else: box(LX[4]-.56, LX[4]+.56, 7.9, 12.2, LO+.01, LO+.05, HEAT[4])
def beamy(x, y0, y1, z, m, h=.34, w=.30): [box(x-w/2, x+w/2, y0, y1, a, a+.055, m) for a in (z, z+h-.055)]; box(x-.028, x+.028, y0, y1, z+.05, z+h-.05, m)
def rack(x0, x1, y0, y1, z, m, kind, n=11):
    """The cooling rack beside the last lane: finished lengths move west over it and turn from red to grey."""
    [box(x0, x1, y-.07, y+.07, z-.28, z, m) for y in [y0+.4+(y1-y0-.8)*i/5 for i in range(6)]]; [box(x-.09, x+.09, y0, y1, z-.5, z-.28, m) for x in (x0+.3, (x0+x1)/2, x1-.3)]; [box(x-.11, x+.11, y-.11, y+.11, .25, z-.5, m) for x in (x0+.3, (x0+x1)/2, x1-.3) for y in (y0+.3, y1-.3)]
    H_ = (HEAT[4], HEAT[5], HEAT[5], W2, W2, W3, W3, COLD, COLD, COLD, COLD); p = (x1-x0-.9)/(n-1)
    for i in range(n):
        x = x1-.45-p*i; q = H_[min(10, i*11//n)]
        if kind == "beams": beamy(x, y0+.12+.1*(i % 2), y1-.12-.08*(i % 3), z, q)
        else: box(x-p*.44, x+p*.44, y0+.15, y1-.15, z, z+.045, q if i < 7 else ALU)
def turned(cx, cy, fn):
    """Draw something made along the north axis, then turn it a quarter round the upright line through (cx, cy)."""
    old = set(bpy.data.objects); fn(); M = Matrix.Translation((cx, cy, 0))@Matrix.Rotation(-math.pi/2, 4, "Z")@Matrix.Translation((-cx, -cy, 0))
    for o in set(bpy.data.objects)-old: o.matrix_world = M@o.matrix_world
def stand(x, H, m, trim, Z, r, cm, cut, hw=.92, half=.98):
    """One roll stand: two closed frames left and right of the lane, the rolls lying across it between their bearings."""
    for s in (-1, 1):
        a, b = sorted((x+s*(half-.22), x+s*(half+.16))); [box(a, b, YS+q*(hw-.25)-.25, YS+q*(hw-.25)+.25, .25, H-.5, m) for q in (-1, 1)]; loft(a-.02, b+.02, YS-hw-.02, YS+hw+.02, .05, [(H-.85, 0), (H-.25, 0), (H, .16)], m); box(a-.03, b+.03, YS-hw-.12, YS+hw+.12, .25, .55, trim); [box(a-.02, b+.02, YS+q*hw-.04, YS+q*hw+.04, .9, H-1.1, trim) for q in (-1, 1)]
        for i, z in enumerate(Z): h = min(r[i]*.92, .40); box(a+.03, b-.03, YS-hw+.52, YS+hw-.52, z-h, z+h, cm[i % len(cm)])
    for i, z in enumerate(Z): q = half-.24; lathe((x, YS, z), E, [(-q-.02, 0), (-q, r[i]), *(grooves(-q, q, r[i], cut, .13) if cut else ()), (q, r[i]), (q+.02, 0)], INOX, 48)
    [box(x-half, x+half, YS+q*(hw-.2)-.14, YS+q*(hw-.2)+.14, H-.7, H-.4, trim) for q in (-1, 1)]
def deck(x0, x1, y0, y1, z, m, feet, rail=YEL, floor=None):
    """A platform over the turns; its feet stand only between the lanes."""
    box(x0, x1, y0, y1, z-.08, z, floor or GRATE); [box(x0, x1, y-.12, y+.12, z-.42, z-.08, m) for y in (y0+.14, y1-.14)]; [box(x-.1, x+.1, y0, y1, z-.36, z-.08, m) for x in [x0+.12+(x1-x0-.24)*i/4 for i in range(5)]]; [(box(x-.13, x+.13, y-.13, y+.13, .25, z-.4, m), box(x-.26, x+.26, y-.26, y+.26, .25, .36, m)) for x, y in feet]
    rail and fence([(x0+.1, y0+.1), (x1-.1, y0+.1), (x1-.1, y1-.1), (x0+.1, y1-.1), (x0+.1, y0+.1)], z, rail)
def cabin(x0, x1, y0, y1, z0, z1, m, trim, feet):
    """The rollers' cabin between the front turns, looking down on both."""
    loft(x0, x1, y0, y1, .15, [(z0, 0), (z0+.95, 0)], m); loft(x0+.06, x1-.06, y0+.06, y1-.06, .12, [(z0+.95, 0), (z1-.3, 0)], GLASS); loft(x0-.15, x1+.15, y0-.2, y1+.12, .15, [(z1-.3, 0), (z1-.08, 0), (z1, .2)], trim); [bar((a, b, z0+.9), (a, b, z1-.25), .1, .1, m) for a in (x0+.07, (x0+x1)/2, x1-.07) for b in (y0+.07, y1-.07)]; [tube([(a, b, .25), (a, b, z0)], .11, trim) for a, b in feet]
def shear(m, top, y=7.55, H=3.5):
    """The shear crops both ends of each finished length; the bits slide east into the bin."""
    x = LX[4]; [box(x+s*1.1-.2, x+s*1.1+.2, y-.4, y+.4, .25, H, m) for s in (-1, 1)]; box(x-1.4, x+1.4, y-.45, y+.45, H-.7, H, m); box(x-.8, x+.8, y-.08, y+.08, LO+.5, H-.65, STEEL); [tube([(x+s*.5, y, H-.7), (x+s*.5, y, LO+1.)], .08, INOX) for s in (-1, 1)]; mesh([(x+.75, y-.35, LO-.35), (x+.75, y+.35, LO-.35), (x+1.7, y+.35, .9), (x+1.7, y-.35, .9)], [(0, 1, 2, 3), (3, 2, 1, 0)], STEEL); top(x, y, H)


def brickwork(name, a, b, joint):
    """Old brick with its courses, laid by height, so that it fits walls, vaults and chimneys alike."""
    m = mat(name, a, .93); t = m.node_tree; n = t.nodes.new("ShaderNodeTexBrick"); c = t.nodes.new("ShaderNodeCombineXYZ"); s = t.nodes.new("ShaderNodeSeparateXYZ"); g = t.nodes.new("ShaderNodeNewGeometry"); k = t.nodes.new("ShaderNodeMath"); k.operation = "ADD"; rgb = lambda h: (*[((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)], 1)
    t.links.new(g.outputs["Position"], s.inputs[0]); t.links.new(s.outputs[0], k.inputs[0]); t.links.new(s.outputs[1], k.inputs[1]); t.links.new(k.outputs[0], c.inputs[0]); t.links.new(s.outputs[2], c.inputs[1]); t.links.new(c.outputs[0], n.inputs["Vector"]); n.inputs["Color1"].default_value = rgb(a); n.inputs["Color2"].default_value = rgb(b); n.inputs["Mortar"].default_value = rgb(joint); n.inputs["Scale"].default_value = 1.; n.inputs["Brick Width"].default_value = .46; n.inputs["Row Height"].default_value = .17; n.inputs["Mortar Size"].default_value = .018; t.links.new(n.outputs["Color"], t.nodes["Principled BSDF"].inputs["Base Color"]); return m
if G == 1:
    BRK = brickwork("brick courses", "7d4a3a", "633a30", "4b423b"); DK = mat("dark iron", "544f4a", .6, .4, .4); DK2 = mat("dark iron, rusty", "5f5044", .72, .25, .7); RU2 = mat("rust plate", "70472f", .88, .15, .5); OLDG = mat("old green", "5f6b58", .75, .1, .7); OLDL = mat("old blue", "566874", .75, .1, .65); TIN = mat("rusty tin", "7f7b75", .7, .3, .75)
def arch(x, m):
    """A lattice arch from a scrapped hall, over all the turns, on brick feet."""
    a, b, n = 6.95, 9.1, 18; P = [(YS-.05-a*math.cos(math.pi*i/n), .9+(b-.9)*math.sin(math.pi*i/n)**.8) for i in range(n+1)]; I = [(YS-.05-(a-.55)*math.cos(math.pi*i/n), .9+(b-1.45)*math.sin(math.pi*i/n)**.8) for i in range(n+1)]
    for q in (-.13, .13): [bar((x+q, *u), (x+q, *v), .08, .13, m) for L in (P, I) for u, v in zip(L, L[1:])]
    [bar((x, *(P if i % 2 else I)[i]), (x, *(I if i % 2 else P)[i+1]), .09, .06, m) for i in range(n)]; [bar((x, *u), (x, *v), .24, .06, m) for u, v in zip(P, I)]
    for y in (P[0][0]+.27, P[-1][0]-.27): box(x-.42, x+.42, y-.36, y+.36, .25, .85, BRK); box(x-.47, x+.47, y-.41, y+.41, .85, .95, CONC)
    return P
def g1():
    """Dark iron and brick, all of it salvaged and rusty: five old three-roll stands on one shaft under the arches of a scrapped hall. A belt from outside turns the flywheel."""
    box(3.2, 18.4, 6.9, 20.0, .25, .29, DK); snake(DK2, DK); load("beams"); Z = (LO-.42, LO+.48, HI+.48); C5 = (DK, DK2, DK, OLDG, DK2)
    for i, x in enumerate(LX):
        box(x-1.2, x+1.2, YS-1.15, YS+1.15, .25, .48, BRK); stand(x, 3.6, C5[i], DK, Z, (.42,)*3, (DK2, RU2, DK), 2 if i > 1 else 0)
        for s in (-1, 1): X = x+s*.95; revolve((X, YS), [(3.55, .32), (3.9, .28), (3.9, .12), (4.4, .12), (4.4, 0)], DK2, 24); ring((X, YS), .46, .57, 4.22, RU2 if (i+s) % 3 else DK, .1); [tube([(X, YS, 4.27), (X+.5*math.cos(a), YS+.5*math.sin(a), 4.27)], .035, DK) for a in [math.tau*k/4 for k in range(4)]]
    [tube([(a, YS, z), (b, YS, z)], .15, STEEL) for a, b in ((2.9, 3.1), *((LX[i]+1.1, LX[i+1]-1.1) for i in range(4))) for z in Z]; [lathe((LX[i]+1.42, YS, z), E, [(0, 0), (0, .27), (.46, .27), (.46, 0)], RU2, 24) for i in range(4) for z in Z]
    # The drive in the west strip.
    c = (.72, YS, 4.65); turned(c[0], YS, lambda: wheel(c, 4.1, .7, DK2, DK, 8, .75)); tube([(.1, YS, 4.65), (2.3, YS, 4.65)], .22, STEEL); p = (.72, 21.4, 2.0); turned(p[0], p[1], lambda: wheel(p, .95, .72, DK2, STEEL, 5, .3)); tube([(0., 21.4, 2.0), (1.9, 21.4, 2.0)], .13, STEEL)
    dy, dz = p[1]-c[1], p[2]-c[2]; L = math.hypot(dy, dz); phi = math.atan2(dz, dy); be = math.acos((4.12-.97)/L); Q = lambda c_, R, a: (c_[1]+R*math.cos(a), c_[2]+R*math.sin(a)); belt = [Q(p, .99, phi-be+2*be*i/10) for i in range(11)]+[Q(c, 4.14, phi+be+(math.tau-2*be)*i/40) for i in range(41)]; belt.append(belt[0]); LEATHER = mat("belt", "5a4030", .85, 0, .2); mesh([(x, y, z) for y, z in belt for x in (.42, 1.02)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(belt)-1)]+[(2*i+2, 2*i+3, 2*i+1, 2*i) for i in range(len(belt)-1)], LEATHER)
    turned(1.78, YS, lambda: gear((1.78, YS, 4.65), 2.2, .3, DK, 44)); turned(1.78, YS, lambda: gear((1.78, YS, Z[1]), .78, .34, STEEL, 16)); tube([(1.5, YS, Z[1]), (2.6, YS, Z[1])], .16, STEEL)
    for x in (1.32, 2.2): box(x-.18, x+.18, YS-1.2, YS+1.2, .25, .9, BRK); turned(x, YS, lambda x=x: slab_y_((x-.95, x+.95), YS-.15, YS+.15, DK)); loft(x-.15, x+.15, YS-.32, YS+.32, .04, [(1.8, 0), (4.35, 0)], DK); lathe((x-.2, YS, 4.65), E, [(0, 0), (0, .42), (.4, .42), (.4, 0)], RU2, 28)
    loft(2.42, 2.98, YS-.75, YS+.75, .08, [(.25, 0), (2.95, 0), (3.2, .15)], OLDL); [box(2.38, 3.02, YS-.79, YS+.79, z, z+.12, DK) for z in (1.05, 1.95)]; box(1.37, 1.73, 20.9, 21.9, .25, 1.0, BRK); box(1.4, 1.7, 21.1, 21.7, 1.0, 1.75, DK); lathe((1.35, 21.4, 2.0), E, [(0, 0), (0, .28), (.4, .28), (.4, 0)], RU2, 24)
    # The brick tunnel keeps the ingots hot on their way round the corner: a vault with iron bands.
    x0, x1, y0, y1 = 3.15, 9.95, 20.85, 23.55; ym = (y0+y1)/2; vault = [(y0, 1.95)]+[(ym-1.35*math.cos(math.pi*i/16), 1.95+1.25*math.sin(math.pi*i/16)) for i in range(17)]+[(y1, 1.95)]; k = len(vault)
    mesh([(x, *q) for x in (x0, x1) for q in vault], [(j, j+1, k+j+1, k+j) for j in range(k-1)]+[tuple(range(k-1, -1, -1)), tuple(range(k, 2*k))], BRK); box(x0, x1, y0, y1, .25, 1.96, BRK); box(x0-.12, x1+.12, y0-.12, y1+.12, .25, .55, BRK)
    for x in (3.35, 5.6, 7.75, 9.75): [bar((x, a[0]+(a[0]-ym)*.02, a[1]+.03), (x, b[0]+(b[0]-ym)*.02, b[1]+.03), .16, .08, DK) for a, b in zip(vault, vault[1:])]; [box(x-.09, x+.09, y-.07, y+.07, .25, 2.0, DK) for y in (y0-.03, y1+.03) if not (y < 21 and 3.3 < x < 5.2) and not (y > 23 and 8 < x < 9.9)]; box(9.66, 9.84, y1-.02, y1+.1, .25, 2., DK)
    for a, y, s in ((LX[0], y0, -1), (9.0, y1, 1)): b0, b1 = sorted((y+s*.02, y+s*.16)); [box(q0, q1, b0, b1, .55, 2.15, DK) for q0, q1 in ((a-.95, a-.68), (a+.68, a+.95))]; box(a-.95, a+.95, b0, b1, 1.95, 2.3, DK); box(a-.68, a+.68, *sorted((y+s*.02, y+s*.05)), .95, 1.95, HEAT[0]); box(a-.72, a+.72, *sorted((y+s*.17, y+s*.27)), 1.95, 2.9, RU2)
    # Over the first rear turn a rusty hood that lets the smoke out into the air; over the second a riveted water tank.
    x0, x1, y0, y1 = 6.4, 11.9, 15.05, 19.3; m0, m1 = (x0+x1)/2, (y0+y1)/2; A_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; B_ = [(m0-1.1, m1-.8), (m0+1.1, m1-.8), (m0+1.1, m1+.8), (m0-1.1, m1+.8)]; HM = (RU2, TIN, DK2, RU2, OLDL, TIN, RU2, DK2, OLDG)
    for i in range(4):
        a, b, c1, d1 = A_[i], A_[(i+1) % 4], B_[(i+1) % 4], B_[i]; n = 5; mix = lambda p_, q_, t: tuple(u+(v-u)*t for u, v in zip(p_, q_)); mesh([(*a, 3.5), (*b, 3.5), (*b, 3.95), (*a, 3.95)], [(0, 1, 2, 3)], DK); [mesh([(*mix(a, b, k/n), 3.95), (*mix(a, b, (k+1)/n), 3.95), (*mix(d1, c1, (k+1)/n), 5.7), (*mix(d1, c1, k/n), 5.7)], [(0, 1, 2, 3)], HM[(i*4+k*2) % 9]) for k in range(n)]
    [box(m0-1.1, m0+1.1, m1+q-.05, m1+q+.05, 5.68, 6.0, DK) for q in (-.8, .8)]; [box(m0+q-.05, m0+q+.05, m1-.8, m1+.8, 5.68, 6.0, DK) for q in (-1.1, 1.1)]; [bar((m0+a, m1+b, 6.0), (m0+a, m1+b, 6.6), .08, .08, DK) for a in (-1.05, 1.05) for b in (-.75, .75)]; [mesh([(m0-1.45, m1+s*1.1, 6.55), (m0+1.45, m1+s*1.1, 6.55), (m0+1.45, m1, 7.0), (m0-1.45, m1, 7.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], m) for s, m in ((-1, RU2), (1, TIN))]
    [tube([(a, b, .25), (a, b, 3.6)], .12, DK) for a, b in ((6.5, 15.15), (11.78, 15.15), (6.5, 19.2), (11.78, 19.2))]
    x, y = 16.5, 17.75; Rk = 2.2; TM = (DK2, RU2, DK, DK2, TIN, RU2, DK2, OLDL); deck(13.95, 19.05, 15.4, 20.05, 4.1, DK, ((15.75, 15.6), (18.75, 15.6), (18.75, 19.9), (14.1, 19.95)), None, PLANK); [box(a-.3, a+.3, b-.3, b+.3, .25, .7, BRK) for a, b in ((18.75, 15.6), (18.75, 19.9))]
    for j in range(3):
        for i in range(8): a0, a1 = math.tau*i/8+.2*j, math.tau*(i+1)/8+.2*j; k = [a0+(a1-a0)*t/6 for t in range(7)]; mesh([(x+Rk*math.cos(a), y+Rk*math.sin(a), z) for z in (4.2+1.05*j, 5.25+1.05*j) for a in k], [(t, t+1, 8+t, 7+t) for t in range(6)], TM[(i*3+j*5) % 8])
    [ring((x, y), Rk-.01, Rk+.09, z, DK, .1) for z in (4.2, 5.2, 6.25, 7.27)]; revolve((x, y), [(7.32, Rk+.1), (7.85, .35), (8.0, .35), (8.0, 0)], RU2, 40); steps(16.5, 20.2, .25, 7.3, (0, 1), DK)
    pipe([(14.4, 17.0, 4.5), (12.9, 17.0, 4.5), (12.9, 12.25, 4.5)], .13, DK2, .3); pipe([(3.6, 12.25, 4.5), (18.2, 12.25, 4.5)], .13, DK2); [(pipe([(q, 12.25, 4.5), (q, 12.25, 3.2), (q, 12.7, 2.9)], .07, DK2, .2)) for q in LX]
    # In the front turns: the water pump, a brick hearth for tongs. Between them the cabin. Behind, spare rolls.
    body(5.15, 6.55, 9.3, 11.9, .25, .55, BRK, .02); turned(5.85, 10.2, lambda: (tube([(5.85, 9.5, 1.0), (5.85, 10.7, 1.0)], .42, OLDL), lathe((5.85, 10.9, 1.0), Nn, [(0, 0), (0, .58), (.45, .58), (.45, 0)], DK2, 32))); pipe([(5.85, 11.2, 1.1), (5.85, 12.25, 1.1), (5.85, 12.25, 4.45)], .12, DK2, .25)
    body(11.75, 13.15, 9.4, 11.3, .25, 1.15, BRK, .02); box(11.95, 12.95, 9.6, 11.1, 1.12, 1.18, HEAT[4]); mesh([(11.7, 9.35, 2.3), (13.2, 9.35, 2.3), (13.2, 11.35, 2.3), (11.7, 11.35, 2.3), (12.25, 10.1, 3.0), (12.65, 10.1, 3.0), (12.65, 10.6, 3.0), (12.25, 10.6, 3.0)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], RU2); [tube([(a, b, 1.1), (a, b, 2.35)], .05, DK) for a in (11.8, 13.1) for b in (9.45, 11.25)]; tube([(12.45, 10.35, 2.9), (12.45, 10.35, 5.2)], .2, TIN)
    cabin(8.2, 10.1, 7.5, 9.6, 2.7, 4.8, TIN, RU2, ((8.45, 7.7), (9.85, 7.7), (8.45, 9.4), (9.85, 9.4))); box(8.14, 9.2, 7.44, 7.5, 2.75, 3.5, OLDG); steps(9.15, 9.75, .25, 2.8, (0, 1), DK)
    spare(5.25, 15.6, 18.0, .38, WOOD, 2, 1); [tube([(.6+.32*(i % 4), 7.4+.1*(i % 3), .5+.28*(i//4)), (.6+.32*(i % 4), 9.0, .5+.28*(i//4))], .13, DK2 if i % 3 else INOX) for i in range(7)]
    # An old lathe for worn rolls at the back; arches and the crane girder; shear, rack and goods.
    y = 22.25; loff = lambda a, b, c1, d1, k, P, m: loft(a, b, y+c1, y+d1, k, P, m); loff(10.7, 19.5, -1.0, 1.0, .12, [(.25, 0), (1.05, 0), (1.15, .08)], DK2); loff(17.5, 19.5, -1.15, 1.15, .15, [(1.05, 0), (3.1, 0), (3.4, .25)], OLDG); loff(10.8, 11.9, -.85, .85, .12, [(1.05, 0), (2.5, 0), (2.75, .2)], DK)
    lathe((11.9, y, 2.05), E, [(0, .25), (.7, .25), (.7, .5), (.95, .62), (1.5, .62), (1.75, .5), (2.1, .5), (2.35, .62), (2.9, .62), (3.15, .5), (3.6, .5), (3.6, .25), (5.2, .25), (5.2, .8), (5.6, .8)], STEEL, 48); box(13.9, 15.1, y-1.3, y-.45, 1.1, 1.9, RU2); [tube([(18.5, y-1.15, 2.2), (18.5, y-1.32, 2.2)], .5, DK)]; [tube([(11.5+.5*i, 23.55, .5+.0), (11.5+.5*i, 23.95, .5)], .2, DK2) for i in range(0)]
    P = [arch(q, DK) for q in (2.95, 8.4, 13.7, 19.3)][0]; [tube([(2.7, *P[k]), (19.55, *P[k])], .06, DK) for k in (4, 7, 9)]; [tube([(2.7, *P[k]), (13.9, *P[k])], .06, DK) for k in (11, 14)]
    for q in (-.3, .3): [box(2.5, 19.7, YS+q-.05, YS+q+.05, z, z+.1, YEL) for z in (6.6, 7.2)]; [bar((2.5+.86*i, YS+q, 6.65 if i % 2 else 7.25), (3.36+.86*i, YS+q, 7.25 if i % 2 else 6.65), .07, .07, YEL) for i in range(20)]
    [bar((a, YS, 7.25), (a, YS, 8.45), .09, .09, DK) for a in (2.95, 8.4, 13.7, 19.3)]; box(9.9, 10.9, YS-.42, YS+.42, 6.2, 6.6, YEL); tube([(10.4, YS, 6.2), (10.4, YS, 5.5)], .035, DARK); box(10.23, 10.57, YS-.16, YS+.16, 5.1, 5.55, YEL)
    shear(DK2, lambda x, y, H: (turned(x+.9, y, lambda: gear((x+.9, y, H+.6), .8, .2, DK, 22)), tube([(x-1.1, y, H+.6), (x+1.1, y, H+.6)], .1, STEEL), [box(x+q-.12, x+q+.12, y-.22, y+.22, H, H+.8, DK) for q in (-1., .5)])); skip(18.35, 19.85, 4.6, 6.7, 1.35, RU2, 24)
    rack(8.3, 16.55, .7, 6.0, RACK, DK, "beams"); IRONB = mat("wrought iron", "5f5f60", .55, .5, .2); beamstack(.7, 7.4, .75, IRONB, 3, 2); joints(IRONB, mat("iron plate", "807c76", .5, .5, .25), 3.6); beamstack(.7, 6.6, 5.35, IRONB, 2, 1)


def furn(m, trim, zt, soft=0):
    """The tunnel furnace on the run along the back: cold metal goes in at the east edge and meets the hot ingots at its mouth."""
    x0, x1, y0, y1 = 10.9, 19.6, 20.75, 23.7; f = (lambda *a: rloft(*a[:4], .5, a[4], a[5])) if soft else (lambda *a: loft(*a[:4], .2, a[4], a[5])); f(x0, x1, y0, y1, [(.25, 0), (zt-.45, 0), (zt, .45)], m); f(x0-.04, x1+.04, y0-.04, y1+.04, [(.25, 0), (.65, 0)], trim)
    for a, b, q in ((x0-.09, x0-.02, HEAT[0]), (x1+.02, x1+.09, DARK)): box(a, b, YR-.8, YR+.8, .95, 2.5, trim); box(a-.03, b+.03, YR-.62, YR+.62, 1.05, 2.25, q)
    if not soft: [(box(x-.09, x+.09, y0-.12, y1+.1, .65, zt-.42, trim), box(x-.09, x+.09, y0+.4, y1-.4, zt-.05, zt+.1, trim)) for x in [x0+.7+1.46*i for i in range(6)]]
    [(box(x-.42, x+.42, y0-.08, y0+.02, 1.5, 2.4, GUN), box(x-.26, x+.26, y0-.12, y0-.05, 1.66, 2.24, HEAT[1])) for x in (12.35, 15.25, 18.15)]
    [tube([(x, YR-.6, 1.02), (x, YR+.6, 1.02)], .12, STEEL) for x in (10.7, 10.25, 9.8, 19.8)]; [box(9.4, 10.86, YR+s*.7-.06, YR+s*.7+.06, .8, 1.2, trim) for s in (-1, 1)]; box(9.75, 10.65, YR-.23, YR+.23, 1.16, 1.5, HEAT[0]); box(19.55, 19.95, YR-.4, YR+.4, 1.16, 1.4, COLD)
def outlet(P, m, legs, trim):
    """The smoke's way to the edge: a square duct on legs that ends in a flange, where an Exhaust can dock."""
    duct(P, .95, m); x, y, z = P[-1]; box(0., .16, y-.72, y+.72, z-.72, z+.72, trim); box(-.02, .02, y-.42, y+.42, z-.42, z+.42, DARK); box(.3, 1., y-.5, y+.5, .25, z-.47, CONC); [(box(a-.1, a+.1, b-.1, b+.1, .25, h, trim), box(a-.24, a+.24, b-.24, b+.24, .25, .36, trim)) for a, b, h in legs]
def g2():
    """New machinery in pale paint and dark steel. Every stand has a motor of its own beside it, standing upright, so the table lies level. The tunnel furnace heats cold metal."""
    box(3.2, 18.4, 6.9, 20.0, .25, .28, GUN); snake(GUN, GUN); load("beams"); Z = (LO-.5, LO+.58)
    for i, x in enumerate(LX):
        stand(x, 4.3, BEDW, GUN, Z, (.5, .5), (GUN, CAST2), 2 if i > 1 else 0); [(loft(x+s*.95-.3, x+s*.95+.3, YS-.5, YS+.5, .1, [(4.25, 0), (4.8, 0), (4.95, .12)], GUN), tube([(x+s*.95, YS, 3.0), (x+s*.95, YS, 4.3)], .2, INOX)) for s in (-1, 1)]
        X = x+1.65; loft(X-.47, X+.47, YS-.75, YS+.75, .1, [(.25, 0), (2.35, 0), (2.55, .12)], OX); revolve((X, YS), [(2.5, .6), (2.62, .6), (2.62, .5), (4.7, .5), (4.7, .56), (4.85, .56), (5.05, .3), (5.05, 0)], MTEAL, 40); [box(X+.5*math.cos(a)-.03, X+.5*math.cos(a)+.03, YS+.5*math.sin(a)-.03, YS+.5*math.sin(a)+.03, 2.8, 4.55, GUN) for a in [math.tau*k/10 for k in range(10)]]; [tube([(X-.45, YS, z), (X-.75, YS, z)], .17, STEEL) for z in Z]
    # Platform over both rear turns: water tanks, pumps, coolers.
    deck(6.25, 18.65, 15.7, 19.95, 4.6, GUN, ((9.15, 15.95), (12.45, 15.95), (12.45, 19.75), (15.75, 15.95), (18.48, 15.95), (18.48, 19.75), (6.45, 19.75), (6.45, 15.95)))
    for y, m in ((17.0, BEDW), (18.8, OX)): lathe((7.6, y, 5.75), E, [(0, 0), (.05, .5), (.35, .8), (4.4, .8), (4.7, .5), (4.75, 0)], m, 48); [lathe((q, y, 5.75), E, [(0, .8), (0, .84), (.12, .84), (.12, .8)], GUN, 48) for q in (8.3, 9.9, 11.4)]; [box(q-.15, q+.15, y-.6, y+.6, 4.6, 5.15, GUN) for q in (8.5, 11.2)]
    loft(13.3, 17.9, 16.4, 19.3, .2, [(4.6, 0), (6.5, 0), (6.75, .2)], BEDW); [bigfan(q, 17.85, 6.95, .95, GUN, BRUSH, STEEL) for q in (14.5, 16.7)]; [box(13.24+.0, 13.31, 16.7+.42*i, 17.0+.42*i, 4.9, 6.2, GUN) for i in range(6)]; [box(13.7+.5*i, 14.06+.5*i, 16.33, 16.41, 4.9, 6.2, GUN) for i in range(8)]
    pipe([(12.35, 17.0, 5.75), (12.8, 17.0, 5.75), (12.8, 15.2, 5.75), (12.8, 15.2, 3.6)], .14, INOX, .25); pipe([(3.4, 15.0, 3.6), (18.4, 15.0, 3.6)], .14, INOX); [pipe([(q, 15.0, 3.6), (q, 14.55, 3.6), (q, 14.4, 3.1)], .08, INOX, .15) for q in LX]; steps(18.75, 18.2, .25, 4.7, (1, 0))
    # In the front turns: oil pumps under teal motors. Between them the cabin. In the west strip the switch house.
    for X in (5.85, 12.45): body(X-.72, X+.72, 9.3, 11.9, .25, 1.35, OX, .1); lathe((X, 9.55, 1.75), Nn, [(0, 0), (0, .3), (1.0, .3), (1.05, .2), (1.4, .2), (1.4, 0)], MTEAL, 32); body(X-.55, X+.55, 11.1, 11.75, 1.35, 2.2, BEDW, .08); pipe([(X, 11.0, 1.75), (X, 12.2, 1.75), (X, 12.2, 3.4)], .09, INOX, .2)
    cabin(8.15, 10.15, 7.4, 9.6, 2.9, 5.1, BEDW, GUN, ((8.45, 7.6), (9.85, 7.6), (8.45, 9.4), (9.85, 9.4))); steps(9.15, 9.75, .25, 3.0, (0, 1))
    loft(.4, 2.68, 7.6, 15.6, .2, [(.25, 0), (3.4, 0), (3.7, .2)], OX); loft(.37, 2.71, 7.57, 15.63, .2, [(.25, 0), (.6, 0)], GUN); [(box(2.66, 2.74, y, y+1.2, .75, 3.0, BRUSH), box(2.72, 2.78, y+.12, y+1.08, 2.35, 2.8, GUN)) for y in [7.95+1.5*i for i in range(5)]]; [box(.8, 2.3, y, y+.8, 3.65, 4.15, GUN) for y in (8.4, 10.6, 12.8)]
    revolve((1.6, 17.2), [(.25, 1.35), (.5, 1.35), (.5, 1.25), (5.6, 1.25), (6.05, .7), (6.05, 0)], INOX, 48); [ring((1.6, 17.2), 1.24, 1.33, z, GUN, .1) for z in (1.6, 3.4, 5.2)]; spare(5.3, 15.6, 18.0, .42, GUN, 2, 1)
    furn(BEDW, GUN, 4.7); loft(11.7, 19.2, 21.25, 23.2, .18, [(4.6, 0), (6.2, 0), (6.5, .2)], OX); [box(12.2+.62*i, 12.6+.62*i, 21.19, 21.28, 4.95, 6.0, GUN) for i in range(7)]; [lathe((17.6, y, 5.5), E, [(0, 0), (0, .3), (1.75, .3), (1.75, .42), (2.05, .42), (2.05, .2)], MTEAL, 32) for y in (21.75, 22.7)]
    outlet([(11.8, 22.2, 5.6), (1.35, 22.2, 5.6), (1.35, 19.5, 5.6), (1.35, 19.5, 1.5), (.1, 19.5, 1.5)], SHEETM, ((8.6, 23.3, 5.15), (3.2, 23.3, 5.15)), GUN); [box(q-.08, q+.08, 21.7, 23.4, 4.98, 5.14, GUN) for q in (8.6, 3.2)]
    gas = mat("gas blue", "4f7fa3", .45); pipe([(19.0, 20.45, .5), (19.0, 20.45, 3.0), (11.6, 20.45, 3.0)], .11, gas, .2); [pipe([(q, 20.45, 3.0), (q, 20.45, 2.0), (q, 20.7, 2.0)], .07, gas, .12) for q in (12.35, 15.25, 18.15)]
    shear(OX, lambda x, y, H: (loft(x-1.2, x+1.2, y-.55, y+.55, .1, [(H, 0), (H+.6, 0), (H+.75, .1)], GUN), lathe((x+1.2, y, H+.35), E, [(0, .28), (.1, .34), (.8, .34), (.9, .2), (.9, 0)], MTEAL, 32)), H=3.7); skip(18.35, 19.85, 5.9, 9.2, 1.35, MTEAL, 26, 6)
    rack(8.3, 16.55, .7, 6.0, RACK, GUN, "beams"); loft(.7, 7.9, .5, 1.9, .12, [(.25, 0), (1.05, 0), (1.05, .16), (.95, .16)], BRUSH); box(.9, 7.7, .7, 1.7, .85, .98, ZN); [box(x-.12, x+.12, .4, 2.0, .25, 1.15, GUN) for x in (1.4, 4.3, 7.2)]
    joints(COLD, STEEL, 3.5); beamstack(.7, 6.8, 5.2, COLD, 3, 1); crane(7.7, 3.05, 19.35, 10.95, 16.05, YS, GUN, 6.0, .32)


def g3():
    """Composite shells, stainless and glass. Every stand works under a cover, its smoke goes to a filter over the rear turn; the front turns run under glass; a small finishing stand makes thin sheet."""
    box(3.2, 18.4, 6.9, 20.0, .25, .28, GUN); snake(BRUSH, GUN); load("sheets"); Z = (LO-.24-.5, LO-.2, LO+.24, LO+.24+.7); r = (.5, .2, .2, .5); Z = (LO-.92, LO-.2, LO+.25, LO+.97)
    for i, x in enumerate(LX):
        stand(x, 4.1, BRUSH, GUN, Z, r, (GUN, STEEL), 0); rloft(x-1.2, x+1.2, YS-1.15, YS+1.15, .35, [(3.35, 0), (4.9, 0), (5.35, .4)], SMOOTH); rloft(x-1.22, x+1.22, YS-1.17, YS+1.17, .35, [(3.35, 0), (3.55, 0)], GUN); [revolve((x+s*.6, YS-.35), [(5.2, .3), (5.75, .3), (5.85, .2), (5.85, 0)], INOX, 28) for s in (-1, 1)]
        X = x+1.65; rloft(X-.42, X+.42, YS-.95, YS+.95, .2, [(.25, 0), (3.2, 0), (3.45, .2)], SMOOTH); [box(X-.3, X+.3, YS-1.0, YS-.93, .7+.3*k, .88+.3*k, GUN) for k in range(7)]
    # Smoke: one duct over the row, a filter house over the second rear turn, a duct from there to the outlet.
    duct([(3.6, 14.1, 6.5), (17.9, 14.1, 6.5)], .7, SHEETM); [box(x-.3, x+.3, 13.85, 14.35, 5.2, 6.2, GUN) for x in LX]; duct([(15.75, 14.1, 6.95), (15.75, 14.1, 8.6), (15.75, 17.0, 8.6)], .62, SHEETM)
    loft(12.75, 19.7, 16.35, 20.35, .55, [(5.4, 0), (10.4, 0), (11.0, .6)], SMOOTH); [loft(12.72, 19.73, 16.32, 20.38, .55, [(z, 0), (z+.2, 0)], GUN) for z in (5.4, 8.3)]; [box(19.67, 19.76, 17.0+1.0*i, 17.75+1.0*i, 5.9, 9.9, BRUSH) for i in range(3)]; [box(13.5+1.15*i, 14.35+1.15*i, 16.29, 16.38, 5.9, 8.0, BRUSH) for i in range(5)]; [lathe((x, 18.35, 5.4), -U, [(0, 1.05), (1.2, .3), (1.5, .3)], BRUSH, 40) for x in (14.2, 16.2, 18.2)]
    [box(x-.15, x+.15, y-.15, y+.15, .25, 5.45, GUN) for x, y in ((13.12, 16.6), (19.45, 16.6), (19.45, 20.1), (13.12, 20.1), (15.75, 16.6))]
    outlet([(14.2, 20.2, 6.6), (14.2, 21.4, 6.6), (1.35, 21.4, 6.6), (1.35, 19.6, 6.6), (1.35, 19.6, 1.5), (.1, 19.6, 1.5)], SHEETM, ((10.3, 20.75, 6.15), (5.55, 20.9, 6.15)), GUN)
    # Over the first rear turn: oil and water in one smooth block with fans on its back.
    deck(6.25, 12.0, 15.7, 19.95, 4.5, GUN, ((6.45, 19.75), (9.15, 15.95), (11.8, 15.95), (11.8, 19.75), (6.45, 15.95)), BRUSH); rloft(7.5, 11.2, 16.4, 19.4, .5, [(4.5, 0), (6.6, 0), (7.1, .5)], SMOOTH); rloft(7.47, 11.23, 16.37, 19.43, .5, [(4.5, 0), (4.8, 0)], GUN); [bigfan(q, 17.9, 7.3, .78, GUN, BRUSH, STEEL) for q in (8.45, 10.25)]
    # Glass over the front turns, on slim ribs.
    for a, b in ((LX[0], LX[1]), (LX[2], LX[3])):
        x0, x1, y0, y1 = a-.95, b+.95, 6.95, 11.3; loft(x0, x1, y0, y1, .9, [(LO+.15, 0), (LO+.95, 0), (LO+1.25, .55)], WGLASS); K_ = corners(x0, x1, y0, y1, .9); [bar((*K_[i], z), (*K_[(i+1) % 8], z), .1, .1, SMOOTH) for i in range(8) for z in (LO+.17, LO+.95)]; [bar((*q, LO+.15), (*q, LO+.95), .09, .09, SMOOTH) for q in K_]; [bar((x, y0, LO+.95), (x, y0, LO+.17), .07, .07, SMOOTH) for x in ((x0*2+x1)/3, (x0+x1*2)/3)]
        xm = (a+b)/2; rloft(xm-.7, xm+.7, 9.4, 11.0, .2, [(.25, 0), (1.9, 0), (2.1, .2)], SMOOTH)
    cabin(8.55, 9.75, 7.3, 9.8, 3.4, 5.6, SMOOTH, BRUSH, ((9.15, 7.6), (9.15, 9.5))); steps(9.15, 9.95, .25, 3.5, (0, 1))
    rloft(.4, 2.68, 7.6, 16.6, .45, [(.25, 0), (4.2, 0), (4.7, .5)], SMOOTH); rloft(.37, 2.71, 7.57, 16.63, .45, [(.25, 0), (.65, 0)], GUN); [box(2.65, 2.74, 8.4+.5*i, 8.75+.5*i, 1.2, 3.6, GUN) for i in range(15)]; [bigfan(1.54, y, 4.95, .75, GUN, BRUSH, STEEL) for y in (9.4, 12.1, 14.8)]
    furn(SMOOTH, BRUSH, 4.9, 1); [revolve((x, y), [(4.8, .42), (5.8, .42), (5.95, .28), (5.95, 0)], INOX if y > 22.5 else BRUSH, 36) for x in (15.6, 16.9, 18.2) for y in (22.0, 23.0)]; [pipe([(15.6, y, 5.6), (18.2, y, 5.6)], .12, INOX) for y in (22.0, 23.0)]; rloft(11.4, 14.6, 22.1, 23.4, .3, [(4.8, 0), (5.7, 0), (6., .3)], SMOOTH)
    # The finishing stand in the last lane.
    x, y = LX[4], 9.6
    for s in (-1, 1): box(x+s*1.0-.2, x+s*1.0+.2, y-.75, y+.75, .25, 4.4, SMOOTH); box(x+s*1.0-.23, x+s*1.0+.23, y-.35, y+.35, .7, 3.7, GUN); revolve((x+s*1.0, y), [(4.4, .3), (5.0, .3), (5.1, .2), (5.1, 0)], INOX, 32)
    loft(x-1.25, x+1.25, y-.8, y+.8, .15, [(4.0, 0), (4.35, 0), (4.5, .12)], SMOOTH); [lathe((x-.8, y, z), E, [(0, 0), (0, q), (1.6, q), (1.6, 0)], INOX, 48) for z, q in ((LO-.72, .42), (LO-.15, .13), (LO+.2, .13), (LO+.78, .42))]
    e = random.Random(3); [box(18.45+.7*i, 19.08+.7*i, 5.0+.7*j, 5.63+.7*j, .25+.62*z, .82+.62*z, (W3, STEEL, COLD, ROD)[(i+j*2+z) % 4]) for i in range(2) for j in range(4) for z in range(2 if (i+j) % 3 else 3)]
    rack(8.3, 16.55, .7, 6.0, RACK, BRUSH, "sheets", 8); [bar((x, y, .25), (x, y, 3.3), .12, .12, BRUSH) for x in (12.5, 16.7) for y in (.6, 6.1)]; mesh([(12.4, .5, 3.3), (16.8, .5, 3.3), (16.8, 6.2, 3.3), (12.4, 6.2, 3.3)], [(0, 1, 2, 3)], WGLASS); [bar((x, .5, 3.33), (x, 6.2, 3.33), .1, .1, BRUSH) for x in (12.4, 14.6, 16.8)]; [tube([(x, .6, 3.15), (x, 6.1, 3.15)], .07, INOX) for x in (13.6, 15.7)]
    plates(.7, 2.9, 2.5, 4.5, 20, ALU); plates(3.3, 5.4, 2.5, 4.5, 17, ALU); plates(5.8, 7.7, 2.5, 4.5, 20, ALU); plates(.7, 3.9, .6, 2.0, 9, ALU); plates(4.3, 7.5, .6, 2.0, 13, ALU); loft(.6, 7.8, 5.2, 6.2, .2, [(.25, 0), (1.0, 0), (1.1, .1)], SMOOTH)
    crane(8.6, 3.05, 19.35, 10.95, 16.05, 12.4, SMOOTH, 7.2, .3)


AIM = (10, 12, 3.7); FD, BD = (.62, -1., .66), (-.62, 1., .66); WIDE = 33.6; PW, PH = 1200, 920         # the older drafts have used these names
exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("pad(0, 12, 0, 18)", "pad(0, 20, 0, 24)").replace("people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))", "people(*((7.98, 3.2), (9.15, 11.9)))").replace("12-b.x, 18-b.y", "20-b.x, 24-b.y")
     .replace("(.62, -1., .60)", "FD").replace("(-.62, 1., .60)", "BD").replace("(6, 9, 9.7)", "AIM").replace("scale=31., w=1040, h=1300", "scale=WIDE, w=PW, h=PH").replace("scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13", "scale = max((max(a)-min(a))*max(1, h/w), (max(b)-min(b))*max(1, w/h))*1.13").replace("w=1536, h=1024, fit=True", "w=1536, h=1024, fit=True"))
