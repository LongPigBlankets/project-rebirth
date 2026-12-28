"""Draft of the Rolling Mill, grades 1 to 3, on 20 x 24 m: the place of Cooling and its two tanks behind the casting wheel (owner, 28 December 2026).
Hot ingots come in at the back, run under a hood to the line along the middle, go through the stand one by one and cool on the rack at the front. The drive stands behind the stand.

    blender -b --factory-startup --python docs/plans/rolling_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/rolling_draft.py sheet OUT_FOLDER
"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/rolling_mill"; FD, BD = (.62, -1., .66), (-.62, 1., .66); AIM = (10, 12, 5.9); WIDE = 33.6; PW, PH = 1200, 1080


def seen(p, d=FD):
    """Where a place of the plot lies in the picture, from 0 to 1."""
    k = math.sqrt(sum(q*q for q in d)); n = [q/k for q in d]; h = math.hypot(n[0], n[1]); r = (-n[1]/h, n[0]/h, 0); u = (n[1]*r[2]-n[2]*r[1], n[2]*r[0]-n[0]*r[2], n[0]*r[1]-n[1]*r[0]); v = [a-b for a, b in zip(p, AIM)]
    return .5+sum(a*b for a, b in zip(v, r))/WIDE, .5+sum(a*b for a, b in zip(v, u))/WIDE*PW/PH


TEXT = (("G1, Tech Level 2", "One old stand with three rolls, turned by a flywheel 8 m high.", "Hot ingots only", dict(a1=("flywheel", 960, 150, (14.6, 17.4, 8.5)), a2=("three rolls", 420, 1010, (12.6, 7.2, 2.0)), a3=("rack where steel cools", 20, 900, (3.2, 3.6, 1.2)), a4=("metal waste", 900, 980, (18., 6.2, 1.6)), b0=("hot ingots come in", 60, 960, (9., 23.6, 1.6)), b1=("hood keeps them hot", 60, 180, (9., 18., 3.0)))),
        ("G2, Tech Level 3", "Adds a furnace that heats cold steel and old sheet again, and a", "zinc bath. Electric motor instead of the flywheel", dict(a0=("+ reheating furnace", 20, 230, (2.6, 14., 5.5)), a1=("motor", 1010, 260, (13., 18.5, 6.4)), a2=("+ zinc bath", 20, 960, (2.4, 1.4, 1.2)), a3=("crane changes the rolls", 760, 130, (15.2, 6.3, 12.1)), a4=("metal waste", 940, 1000, (18.3, 6., 1.6)), b0=("cold steel goes in here", 800, 1010, (.2, 19.7, 1.7)), b1=("hot ingots", 60, 1010, (9., 23.6, 1.6)))),
        ("G3, Tech Level 4", "Adds a small finishing stand that rolls each sheet once more,", "very thin. The main stand runs behind glass", dict(a0=("smoke filter", 960, 130, (17.8, 18.6, 10.9)), a1=("main stand behind glass", 20, 120, (12.2, 6.6, 7.6)), a2=("+ finishing stand", 860, 1010, (15.5, 2., 3.9)), a3=("thin sheets", 330, 1010, (12.0, 2.7, 2.4)), b0=("furnace", 900, 170, (3.8, 18., 5.7)))))


def sheet(D):
    import shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = PW, PH; o = Image.new("RGB", (W*3, H*2+350), PAPER); d = ImageDraw.Draw(o); d.text((40, 24), "Rolling Mill, grades 1 to 3", font=F(56, 1), fill=INK); d.text((40, 96), "Free drafts at one scale on 20 x 24 m, the place of Cooling and its tanks. Single ingots: in at the back, through the rolls, onto the rack at the front.", font=F(32), fill=GREY)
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
W2 = paint("hot metal 2", "b4582c", .6, 0, (.9, .2, .03), .4); W3 = mat("hot metal 3", "6d5049", .7, .2, .2); COLD = mat("new steel", "a3aaad", .32, .7); ALU = mat("bright coil", "cdd1d1", .22, .8); ZN = mat("liquid zinc", "dfe4e5", .08, .9); SHEETM = mat("shiny duct", "bcc2c4", .2, .85); PL = 1.15 if G == 1 else 1.6; XS, YL = 13., 9.5


def table(x0, x1, z, m, w=2., y=YL):
    """Heavy roller table along the line, z its upper face."""
    [box(x0, x1, y+s*w/2-.12, y+s*w/2+.12, z-.42, z+.1, m) for s in (-1, 1)]; n = int((x1-x0)/.52); [tube([(x0+(x1-x0)*(i+.5)/n, y-w/2, z-.15), (x0+(x1-x0)*(i+.5)/n, y+w/2, z-.15)], .15, STEEL) for i in range(n)]
    k = max(1, round((x1-x0)/2.2)); [box(x-.13, x+.13, y+s*w/2-.13, y+s*w/2+.13, .25, z-.4, m) for x in [x0+.3+(x1-x0-.6)*i/k for i in range(k+1)] for s in (-1, 1)]
def lane(z0, z1, m, n=5):
    """The castings' way: a chain table from the back edge to the line, the castings lying across it."""
    y0, y1 = YL+1.2, 23.9; k = 26; Q = lambda y: z0+(z1-z0)*(y1-y)/(y1-y0); [mesh([(x, y, z) for x in (8.+s*.0+(1.85 if s else 0), 8.15+(1.85 if s else 0)) for y, z in ((y0, z1-.4), (y1, z0-.4), (y1, z0-.02), (y0, z1-.02))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m) for s in (0, 1)]
    [tube([(8.05, y, Q(y)-.13), (9.95, y, Q(y)-.13)], .11, STEEL) for y in [y0+(y1-y0)*(i+.5)/k for i in range(k)]]; [box(x-.1, x+.1, y-.1, y+.1, .25, Q(y)-.35, m) for x in (8.1, 9.9) for y in (y0+.3, 14.5, 18.5, y1-.3)]
    for i in range(n): y = y0+.7+(y1-y0-1.5)*i/(n-1); z = Q(y); box(8.2, 9.8, y-.28, y+.28, z, z+.5, B[0])
def hood(y0, y1, zt, ms, rib):
    """The hood that keeps them hot: arched sheets on ribs, open at the foot."""
    P = [(7.72, 1.75), (7.72, zt-.75)]+[(9+1.28*math.cos(math.radians(a)), zt-.75+.75*math.sin(math.radians(a))) for a in range(170, 0, -10)]+[(10.28, zt-.75), (10.28, 1.75)]; n = max(1, round((y1-y0)/1.5)); k = len(P)
    for i in range(n): a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n-.02; d = .03*(i % 2); mesh([(9+(x-9)*(1+d), y, z+d) for y in (a, b) for x, z in P], [(j, j+1, k+j+1, k+j) for j in range(k-1)], ms[i % len(ms)])
    for i in range(n+1): y = y0+(y1-y0)*i/n; tube([(9+(x-9)*1.05, y, z+.05) for x, z in P], .07, rib); [tube([(9+s*1.34, y, .25), (9+s*1.34, y, 1.8)], .07, rib) for s in (-1, 1)]
def frame_(y0, y1, hw, H, m, trim, post=.95, z0=.25):
    """One of the stand's two frames: a closed ring of steel with the roll bearings in its window."""
    slab_y([(XS-hw-.35, z0), (XS+hw+.35, z0), (XS+hw+.35, z0+.35), (XS+hw, z0+.7), (XS-hw, z0+.7), (XS-hw-.35, z0+.35)], y0-.04, y1+.04, m); [box(XS+s*(hw-post/2)-post/2, XS+s*(hw-post/2)+post/2, y0, y1, z0+.5, H-1.2, m) for s in (-1, 1)]
    slab_y([(XS-hw, H-1.6), (XS-hw+post+.25, H-1.6), (XS-hw+post+.5, H-1.35), (XS+hw-post-.5, H-1.35), (XS+hw-post-.25, H-1.6), (XS+hw, H-1.6), (XS+hw, H-.55), (XS+hw-.6, H), (XS-hw+.6, H), (XS-hw, H-.55)], y0, y1, m); [box(XS+s*(hw+.02)-.05, XS+s*(hw+.02)+.05, y0+.15, y1-.15, z0+1., H-1.9, trim) for s in (-1, 1)]
def rolls(Z, r, hd, m, cm, yd, groove=0, post=.95, hw=1.9):
    """Rolls at the heights Z, their bearings in the windows, and the shafts to the drive at yd."""
    for i, z in enumerate(Z):
        q = hd-.62; P = [(-q, r)]+([(a, b) for k in range(groove) for a, b in ((-q+.35+.42*k, r), (-q+.42+.42*k, r-.1), (-q+.56+.42*k, r-.1), (-q+.63+.42*k, r))])+[(q, r)]; lathe((XS, YL, z), Nn, [(-q-.02, 0), *P, (q+.02, 0)], INOX, 64); lathe((XS, YL, z), Nn, [(-hd-.75, 0), (-hd-.75, r*.42), (-hd-.6, r*.5), (hd+.7, r*.5), (hd+.7, 0)], STEEL, 40)
        for s in (-1, 1): h = min(r*.93, (abs(Z[1]-Z[0])/2-.02) if len(Z) > 1 else 9); box(XS-hw+post+.04, XS+hw-post-.04, YL+s*hd-.55, YL+s*hd+.55, z-h, z+h, cm[i % len(cm)]); lathe((XS, YL+s*(hd+.55), z), Nn*s, [(0, r*.72), (.1, r*.72), (.1, r*.55), (.16, r*.5)], STEEL, 32)
        tube([(XS, YL+hd+.7, z), (XS, yd, z)], r*.36, m); [lathe((XS, y, z), Nn, [(0, 0), (0, r*.62), (.45, r*.62), (.45, 0)], STEEL, 24) for y in (YL+hd+.72, yd-.5)]
def rack(x0, x1, y0, y1, z, m, kind, n=9):
    """The cooling rack: rails from the line to the front edge; bright bars near the line, grey ones at the front."""
    [box(x-.07, x+.07, y0, y1, z-.3, z, m) for x in [x0+.35+(x1-x0-.7)*i/7 for i in range(8)]]; [box(x0, x1, y-.09, y+.09, z-.5, z-.3, m) for y in (y0+.25, (y0+y1)/2, y1-.25)]; [box(x-.11, x+.11, y-.11, y+.11, .25, z-.5, m) for x in (x0+.2, (x0+x1)/2, x1-.2) for y in (y0+.25, (y0+y1)/2, y1-.25)]
    H_ = (HOT, HOT, W2, W2, W3, W3, COLD, COLD, COLD, COLD, COLD)
    for i in range(n):
        y = y1-.45-(y1-y0-.9)*i/(n-1); q = H_[min(10, i*11//n)]
        if kind == "bars": [tube([(x0+.25+.1*((i+j) % 3), y+.13*j, z+.055), (x1-.3-.12*((i*2+j) % 3), y+.13*j, z+.055)], .055, q) for j in range(-1, 2)]
        else: box(x0+.4, x0+.4+(x1-x0-.8)*.47, y-.27, y+.27, z, z+.05, q); box(x1-.4-(x1-x0-.8)*.47, x1-.4, y-.27, y+.27, z, z+.05, q)
def skip(x0, x1, y0, y1, h, m, n=26, seed=4):
    """The bin for cut-off ends, plainly full."""
    box(x0, x1, y0, y1, .25, .45, m); [box(a, b, c, d, .25, h, m) for a, b, c, d in ((x0, x0+.1, y0, y1), (x1-.1, x1, y0, y1), (x0, x1, y0, y0+.1), (x0, x1, y1-.1, y1))]; box(x0-.05, x1+.05, y0-.05, y0+.13, h-.12, h+.02, STEEL); box(x0-.05, x1+.05, y1-.13, y1+.05, h-.12, h+.02, STEEL); box(x0+.1, x1-.1, y0+.1, y1-.1, .45, h-.35, W3); e = random.Random(seed)
    for i in range(n): a, b = e.uniform(x0+.45, x1-.45), e.uniform(y0+.4, y1-.4); o = box(-.36, .36, -.13, .13, -.06, .06, (W3, COLD, W2, ROD, STEEL, W3)[i % 6]); o.location = (a, b, h-.28+e.uniform(0, .4)); o.rotation_euler = (e.uniform(-.5, .5), e.uniform(-.5, .5), e.uniform(0, 3))
def shear(x, z, m, top, H=4.3):
    """The shear that crops the ends: a gate across the line; the pieces slide to the bin in front."""
    [box(x-.42, x+.42, YL+s*1.55-.28, YL+s*1.55+.28, .25, H, m) for s in (-1, 1)]; box(x-.5, x+.5, YL-1.9, YL+1.9, H-.75, H, m); box(x-.14, x+.14, YL-1.2, YL+1.2, z+.45, H-.7, STEEL); [tube([(x, YL+s*.8, H-.8), (x, YL+s*.8, z+1.2)], .1, INOX) for s in (-1, 1)]
    mesh([(x-.45, YL-1., z-.45), (x+.45, YL-1., z-.45), (x+.45, YL-2.2, 1.0 if G > 1 else .95), (x-.45, YL-2.2, 1.0 if G > 1 else .95)], [(0, 1, 2, 3), (3, 2, 1, 0)], STEEL); top(x, H)
def cab(x0, x1, y0, y1, z0, z1, m, trim, seat_=None):
    """The rollers' cabin on a trestle over the hood, looking down on the line."""
    loft(x0, x1, y0, y1, .18, [(z0, 0), (z0+1.05, 0)], m); loft(x0+.06, x1-.06, y0+.06, y1-.06, .15, [(z0+1.05, 0), (z1-.35, 0)], GLASS); loft(x0-.12, x1+.12, y0-.2, y1+.1, .18, [(z1-.35, 0), (z1-.1, 0), (z1, .2)], trim); [bar((a, b, z0+1.), (a, b, z1-.3), .1, .1, m) for a in (x0+.08, (x0+x1)/2, x1-.08) for b in (y0+.08, y1-.08)]
    [tube([(a, b, .25), (a, b, z0)], .11, trim) for a in (x0-.22, x1+.22) for b in (y0+.3, y1-.3)]; [box(x0-.35, x1+.35, b-.1, b+.1, z0-.2, z0, trim) for b in (y0+.3, y1-.3)]
def bundles(x, y, L, m, n=3):
    """Finished goods: bars tied in bundles."""
    for i in range(n): c = (y+.55*i, .62); [tube([(x, c[0]+a, c[1]+b), (x+L, c[0]+a, c[1]+b)], .065, m) for a in (-.14, 0, .14) for b in (-.14, 0, .14)]; [box(x+q, x+q+.07, c[0]-.23, c[0]+.23, c[1]-.23, c[1]+.23, DARK) for q in (.5, L-.6)]
    [box(x+q-.08, x+q+.08, y-.35, y+.55*(n-1)+.35, .25, .4, WOOD) for q in (.6, L/2, L-.6)]
def plates(x0, x1, y0, y1, n, m): [box(x0+.03*(i % 3), x1-.03*((i+1) % 3), y0, y1, .42+.075*i, .475+.075*i, m if i % 4 else STEEL) for i in range(n)]; [box(x0+.1, x1-.1, y0+q, y0+q+.16, .25, .42, WOOD) for q in (.25, (y1-y0)-.4)]
def spare(x, y0, y1, r, m, n=2):
    """Spare rolls on a stand."""
    for i in range(n): c = (x+(2*r+.12)*i, y0, .95); lathe(c, Nn, [(0, 0), (0, r*.5), (.5, r*.5), (.5, r), (y1-y0-.5, r), (y1-y0-.5, r*.5), (y1-y0, r*.5), (y1-y0, 0)], INOX if i % 2 else STEEL, 48)
    [box(x-r-.1, x+(2*r+.12)*(n-1)+r+.1, y-.1, y+.1, .25, .95-r*.45, m) for y in (y0+.25, y1-.25)]
def crane(z, x0, x1, y0, y1, yb, m, hang=6.4, w=.42):
    """A yellow travelling crane over the stand, on rails between four columns."""
    [(box(x-w/2, x+w/2, y-w/2, y+w/2, .25, z-.7, m), box(x-w, x+w, y-w, y+w, .25, .4, m)) for x in (x0, x1) for y in (y0, y1)]; [(box(x-.2, x+.2, y0-.5, y1+.5, z-.7, z, m), box(x-.05, x+.05, y0-.5, y1+.5, z, z+.1, STEEL)) for x in (x0, x1)]; [bar((x, y+s*.1, z-2.1), (x, y+s*1.5, z-.7), .16, .16, m) for x in (x0, x1) for y, s in ((y0, 1), (y1, -1))]
    [box(x0-.35, x1+.35, yb+q-.17, yb+q+.17, z+.15, z+.85, YEL) for q in (-.75, .75)]; [box(x-.3, x+.3, yb-1.15, yb+1.15, z+.1, z+.5, YEL) for x in (x0, x1)]; xm = (x0+x1)/2-1.; box(xm-.7, xm+.7, yb-.95, yb+.95, z+.85, z+1.25, YEL); lathe((xm-.45, yb, z+1.5), E, [(0, 0), (0, .3), (.9, .3), (.9, 0)], MTEAL, 32); [tube([(xm+q, yb, z+.9), (xm+q, yb, hang+.5)], .03, DARK) for q in (-.16, .16)]; box(xm-.26, xm+.26, yb-.16, yb+.16, hang, hang+.6, YEL); lathe((xm, yb-.07, hang-.25), Nn, [(0, .12), (0, .22), (.14, .22), (.14, .12), (0, .12)], STEEL, 24)
def pieces(west=1.2, east=15.7, thin=.09, w=1.15):
    """Never an endless band: one ingot waits, one piece is in the rolls, one finished plate lies ready to go onto the rack."""
    z = PL+.01; box(8.15, 9.85, YL-.36, YL+.36, z, z+.5, B[0]); box(11.35, east, YL-w*.46, YL+w*.46, z, z+.22, B[1]); box(west, west+5.6, YL-w/2, YL+w/2, z, z+thin, B[2])


def g1():
    """Salvage: castings in many old paints, timber, odd sheets. The flywheel is turned by a shaft from outside and carries the stand over the hard moment when the steel goes in."""
    lane(1.05, PL, CAST2); hood(11.6, 23.4, 2.95, [FADE[i] for i in (0, 5, 3, 1, 7, 2, 4)]+[CORR], RUST); table(.5, 10.95, PL, CAST); table(15.05, 19.6, PL, CAST2); pieces(1.4, 16.2)
    # The stand: two old castings, three grooved rolls, two hand wheels on top.
    [frame_(YL+s*1.75-.5, YL+s*1.75+.5, 1.95, 6.9, CAST if s < 0 else CAST2, RUST) for s in (-1, 1)]; rolls((PL-.44, PL+.58, PL+1.6), .45, 1.75, RUST, (FADE[1], FADE[0], FADE[6]), 13.4, 4)
    [box(XS+s*1.55-.3, XS+s*1.55+.3, YL-1.3, YL+1.3, 5.75, 6.5, FADE[3]) for s in (-1, 1)]
    for s in (-1, 1): y = YL+s*1.75; revolve((XS, y), [(6.9, .55), (7.3, .5), (7.3, .2), (8.0, .2), (8.0, 0)], STEEL, 32); ring((XS, y), .95, 1.09, 7.75, FADE[4], .14); [tube([(XS, y, 7.82), (XS+1.0*math.cos(a), y+1.0*math.sin(a), 7.82)], .05, FADE[4]) for a in [math.tau*i/6 for i in range(6)]]
    [box(XS-1.9, XS+1.9, YL+q, YL+q+.28, 6.9, 7.0, PLANK) for q in [-1.05+.3*i for i in range(7)]]; steps(XS+2.0, YL+.6, .25, 7.9, (1, 0), RUST)
    # Drive: a case that splits the turning between the rolls, a gear case, the flywheel and the gears of the shaft from outside.
    loft(11.9, 14.1, 13.4, 15.0, .15, [(.25, 0), (3.5, 0), (3.85, .25)], FADE[2]); [box(11.84, 14.16, 13.36, 15.04, z, z+.14, RUST) for z in (1.2, 2.35)]; loft(11.9, 16.1, 15.05, 16.2, .18, [(.25, 0), (5.6, 0), (6.1, .35)], CAST2); box(12.3, 15.7, 14.98, 15.06, 3.9, 5.2, FADE[7]); [tube([(x, 14.96, z), (x, 15.1, z)], .07, STEEL) for x in (12.2, 13.4, 14.6, 15.8) for z in (4.1, 5.4)]
    c = (14.6, 17.55, 4.65); wheel(c, 4.1, .95, FADE[5], STEEL, 8, .75); tube([(14.6, 16.1, 4.65), (14.6, 22.1, 4.65)], .24, STEEL)
    for y in (18.75, 21.95): slab_y_((13.5, 15.7), y-.35, y+.35, CONC); loft(14.0, 15.2, y-.32, y+.32, .06, [(1.8, 0), (4.3, 0)], CAST); lathe((14.6, y-.38, 4.65), Nn, [(0, 0), (0, .52), (.76, .52), (.76, 0)], FADE[1], 32)
    gear((14.6, 20.4, 4.65), 2.45, .4, GUN, 48); gear((14.6, 20.4, 1.55), .56, .46, STEEL, 12); tube([(14.6, 19.9, 1.55), (14.6, 22.4, 1.55)], .14, STEEL); loft(14.0, 15.2, 22.2, 23.5, .1, [(.25, 0), (2.1, 0), (2.3, .15)], FADE[4]); tube([(15.1, 22.85, 1.55), (19.98, 22.85, 1.55)], .14, STEEL); [(box(q-.18, q+.18, 22.5, 23.2, .25, 1.35, CAST2), lathe((q-.22, 22.85, 1.55), E, [(0, 0), (0, .3), (.44, .3), (.44, 0)], RUST, 24)) for q in (17.2, 19.2)];      # the shaft from outside comes in at the east: the casting wheel stands against the back edge
    [(box(14.2, 15., y-.2, y+.2, .25, 1.35, CAST2), lathe((14.6, y-.24, 1.55), Nn, [(0, 0), (0, .32), (.48, .32), (.48, 0)], RUST, 24)) for y in (21.6,)]
    [mesh([(14.6+R_*math.cos(math.radians(a+q)), y, 4.65+R_*math.sin(math.radians(a+q))) for y in (19.9, 20.9) for q, R_ in ((0, 2.75), (28, 2.75))], [(0, 1, 3, 2), (2, 3, 1, 0)], FADE[k % 8]) for k, a in enumerate(range(10, 150, 28))]
    # Water for the rolls: a patched tank on legs, its pump, a pipe over the hood to the stand.
    x, y = 3.6, 20.4; [tube([(x+a*1.7, y+b*1.7, .25), (x+a*1.5, y+b*1.5, 4.9)], .15, RUST) for a in (-1, 1) for b in (-1, 1)]; [bar((x+a*1.65, y+b*1.65, .7), (x-b*1.55, y+a*1.55, 4.4), .1, .1, RUST) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [box(x-1.9, x+1.9, y+q-.12, y+q+.12, 4.7, 4.95, WOOD) for q in (-1.6, -.8, 0, .8, 1.6)]
    for j in range(3):
        for i in range(8): a0, a1 = math.tau*i/8+.2*j, math.tau*(i+1)/8+.2*j; k = [a0+(a1-a0)*t/6 for t in range(7)]; mesh([(x+2.45*math.cos(a), y+2.45*math.sin(a), z) for z in (4.95+1.4*j, 6.35+1.4*j) for a in k], [(t, t+1, 8+t, 7+t) for t in range(6)], (*FADE, CORR, RUST)[(i*3+j*5) % 10])
    [ring((x, y), 2.44, 2.54, z, RUST, .1) for z in (4.95, 6.3, 7.7, 9.05)]; revolve((x, y), [(9.12, 2.6), (10.0, .5), (10.15, .5), (10.2, 0)], CORR, 48); steps(x+2.5, y-.4, .25, 9.2, (1, 0), RUST)
    pipe([(x, y-1.2, 4.85), (x, y-1.2, 3.25), (x, 11.75, 3.25), (10.75, 11.75, 3.25), (10.75, 11.75, 4.4)], .13, FADE[1], .3); body(1.9, 5.3, 17.0, 18.3, .25, .5, CONC, .05); tube([(2.2, 17.65, 1.05), (3.6, 17.65, 1.05)], .42, FADE[6]); tube([(3.6, 17.65, 1.05), (4.6, 17.65, 1.05)], .55, CAST)
    # An old lathe turns worn rolls again.
    loft(.8, 7.0, 12.6, 14.0, .1, [(.25, 0), (.95, 0), (1.05, .08)], CAST); loft(.8, 2.2, 12.5, 14.1, .12, [(.95, 0), (2.3, 0), (2.5, .2)], FADE[6]); loft(6.1, 6.9, 12.7, 13.9, .1, [(.95, 0), (2.0, 0), (2.2, .15)], CAST2); lathe((2.2, 13.3, 1.62), E, [(0, .5), (.16, .5), (.16, .2), (.6, .2), (.6, .42), (3.2, .42), (3.2, .2), (3.9, .2)], STEEL, 40); box(3.6, 4.4, 12.35, 13., .95, 1.5, RUST); steps(.55, 13.6, .25, .3, (-1, 0), RUST)
    cab(7.75, 10.25, 12.6, 14.9, 3.6, 5.9, FADE[4], RUST); steps(7.35, 13.8, .25, 3.7, (-1, 0), RUST)
    shear(17.9, PL, FADE[1], lambda x, H: (gear((x, YL+1.0, H+.75), .95, .22, GUN, 24), tube([(x, YL-1.3, H+.75), (x, YL+1.3, H+.75)], .12, STEEL), [box(x-.25, x+.25, YL+q-.15, YL+q+.15, H, H+.95, CAST) for q in (-1.2, 1.45)])); skip(16.6, 19.6, 4.9, 7.2, 1.55, FADE[2], 34)
    rack(.7, 10.2, 1.9, 8.1, 1.05, RUST, "bars", 11); bundles(1.0, .55, 7.4, COLD, 2); plates(11.2, 14.4, .7, 2.8, 14, COLD); plates(15.6, 18.8, .9, 3.0, 9, COLD); spare(12.05, 4.3, 7.0, .42, WOOD, 3)
    # A hoist for the rolls: a yellow beam on two timber trestles.
    for y in (3.6, 12.35): [bar((XS+t*2.75, y, .25), (XS+t*2.75, y, 9.05), .3, .3, WOOD) for t in (-1, 1)]; box(XS-3.2, XS+3.2, y-.17, y+.17, 9.0, 9.32, WOOD); [bar((XS+t*2.75, y, 7.5), (XS+t*1.3, y, 9.0), .18, .18, WOOD) for t in (-1, 1)]; [box(XS+t*2.75-.24, XS+t*2.75+.24, y-.24, y+.24, .25, .6, RUST) for t in (-1, 1)]
    box(XS-.14, XS+.14, 2.9, 13.0, 9.3, 9.72, YEL); box(XS-.3, XS+.3, 5.3, 6.1, 8.85, 9.3, YEL); tube([(XS, 5.7, 8.9), (XS, 5.7, 7.9)], .035, DARK); box(XS-.18, XS+.18, 5.55, 5.85, 7.5, 7.95, YEL)


def motor(y0, y1, z, r, m, trim, x=XS):
    """The main motor, its axis north: ribs, end shields, feet, and a cooling house on its back."""
    L = y1-y0; lathe((x, y0, z), Nn, [(0, 0), (0, .5), (.25, .5), (.4, r*.8), (.55, r), (L-.55, r), (L-.4, r*.8), (L-.2, .6), (L, .6), (L, 0)], m, 80); [lathe((x, y0+.75+q, z), Nn, [(0, r), (0, r+.09), (.09, r+.09), (.09, r)], trim, 80) for q in [(L-1.6)*i/5 for i in range(6)]]; box(x-r-.25, x+r+.25, y0+.5, y1-.5, .25, .75, CONC); [box(x+s*r*.72-.3, x+s*r*.72+.3, y0+.7, y1-.7, .7, z-r*.45, m) for s in (-1, 1)]
def furnace(m, trim, glow, zt=5.4, soft=0):
    """The reheating furnace: cold stock goes in at the back and comes out glowing onto the line."""
    f = (lambda *a: rloft(a[0], a[1], a[2], a[3], .7, a[4], a[5])) if soft else (lambda *a: loft(a[0], a[1], a[2], a[3], .3, a[4], a[5])); f(.6, 7.0, 11.5, 22.4, [(.25, 0), (zt-.5, 0), (zt, .5)], m); f(.55, 7.05, 11.45, 22.45, [(.25, 0), (.7, 0)], trim)
    [(box(x, x+.16, y-.12, y+.12, .7, zt-.6, trim)) for y in [12.3+1.85*i for i in range(6)] for x in ((.47, 6.97) if not soft else ())]; [box(.7, 6.9, y-.12, y+.12, zt-.03, zt+.12, trim) for y in [12.3+1.85*i for i in range(6)] if not soft]
    box(1.6, 6.0, 11.3, 11.6, 1.2, 3.1, trim); box(1.85, 5.75, 11.24, 11.4, 1.45, 2.75, HOT); box(1.7, 5.9, 11.1, 11.3, 2.6, 3.5, STEEL); [box(6.96, 7.09, y-.45, y+.45, 1.7, 2.7, GUN if not soft else trim) for y in (14.2, 17.0, 19.8)]; [box(7.07, 7.13, y-.3, y+.3, 1.85, 2.5, HOT) for y in (14.2, 17.0, 19.8)]
    box(.42, .75, 17.6, 21.8, 1.2, 2.7, trim); box(.36, .5, 17.85, 21.55, 1.35, 2.45, DARK); [box(.02, .5, q-.1, q+.1, .85, 1.35, trim) for q in (17.8, 21.6)]; [tube([(q, 17.8, 1.25), (q, 21.6, 1.25)], .1, STEEL) for q in (.12, .36)]; box(.02, .45, 18.1, 21.3, 1.35, 1.62, COLD)
def g2():
    """New machinery in pale paint and dark steel. The furnace at the left lets the mill roll cold steel and old sheet again."""
    lane(1.05, PL, GUN); hood(11.6, 23.4, 3.3, [BEDW, OX], GUN); table(.5, 10.8, PL, GUN); table(15.2, 19.6, PL, GUN); pieces(1.2, 16.4)
    [frame_(YL+s*1.95-.55, YL+s*1.95+.55, 2.05, 8.9, BEDW, GUN, 1.0) for s in (-1, 1)]; rolls((PL-.62, PL+.72), .6, 1.95, GUN, (GUN, CAST2), 14.0, 0, 1.0, 2.05); [box(XS-.75, XS+.75, YL+s*1.95-.5, YL+s*1.95+.5, 3.1, 5.4, GUN) for s in (-1, 1)]; [tube([(XS, YL+s*1.95, 5.3), (XS, YL+s*1.95, 7.6)], .34, INOX) for s in (-1, 1)]
    box(XS-1.5, XS+1.5, YL-2.6, YL+2.6, 8.9, 9.35, GUN); [(loft(XS-.75, XS+.75, YL+s*1.95-.6, YL+s*1.95+.6, .12, [(9.35, 0), (10.0, 0), (10.2, .15)], BEDW), lathe((XS+.7, YL+s*1.95, 9.8), E, [(0, .3), (.1, .42), (1.35, .42), (1.45, .3), (1.45, 0)], MTEAL, 40)) for s in (-1, 1)]; fence([(XS-1.4, YL-2.5), (XS+2.2, YL-2.5), (XS+2.2, YL+2.5), (XS-1.4, YL+2.5), (XS-1.4, YL-2.5)], 9.35, YEL); box(XS+1.4, XS+2.25, YL-2.6, YL+2.6, 9.22, 9.35, GRATE); steps(XS+2.3, YL-1.2, .25+PL+.2, 10.4, (1, 0)); [box(XS+s*1.6-.3, XS+s*1.6+.3, YL-1.4, YL+1.4, 7.1, 8.3, OX) for s in (-1, 1)]
    loft(11.4, 14.6, 14.0, 15.9, .2, [(.25, 0), (3.9, 0), (4.3, .35)], BEDW); [loft(11.36, 14.64, 13.96, 15.94, .2, [(z, 0), (z+.14, 0)], GUN) for z in (.25, 1.5, 2.9)]; lathe((XS, 15.9, 2.55), Nn, [(0, 0), (0, .95), (.3, .95), (.3, .7), (.7, .7), (.7, 0)], GUN, 48)
    motor(16.5, 21.4, 2.55, 2.0, MTEAL, GUN); loft(11.3, 14.7, 17.3, 20.7, .2, [(4.3, 0), (5.9, 0), (6.2, .25)], BEDW); [box(11.24, 11.32, 17.6+.52*i, 17.98+.52*i, 4.6, 5.6, GUN) for i in range(6)]; [box(14.68, 14.76, 17.6+.52*i, 17.98+.52*i, 4.6, 5.6, GUN) for i in range(6)]; [bigfan(XS, y, 6.42, .72, GUN, BRUSH, STEEL) for y in (18.2, 19.9)]
    loft(16.0, 19.5, 13.6, 23.4, .2, [(.25, 0), (4.3, 0), (4.6, .2)], OX); loft(15.97, 19.53, 13.57, 23.43, .2, [(.25, 0), (.65, 0)], GUN); [(box(19.48, 19.56, y, y+1.45, .8, 3.6, BRUSH), box(19.54, 19.6, y+.15, y+1.3, 2.9, 3.4, GUN)) for y in [14.0+1.8*i for i in range(5)]]; [box(16.4, 19.1, y, y+.9, 4.55, 5.1, GUN) for y in (14.6, 16.6, 18.6, 20.6)]; [box(14.7, 16.1, y-.16, y+.16, 3.7, 3.85, GUN) for y in (18.2, 19.6)]; [tube([(14.6, y+q, 3.9), (16.1, y+q, 3.9)], .055, DARK) for y in (18.2, 19.6) for q in (-.09, .09)]
    furnace(BEDW, GUN, HOT); revolve((2.3, 20.8), [(5.3, .95), (6.0, .95), (6.3, .7), (14.6, .62), (14.6, .72), (14.9, .72), (14.9, .5)], INOX, 48); [ring((2.3, 20.8), .62, .76, z, GUN, .12) for z in (8.6, 11.6)]; loft(3.4, 6.6, 18.6, 21.9, .2, [(5.3, 0), (7.0, 0), (7.3, .25)], OX); pipe([(3.5, 20.8, 6.5), (2.7, 20.8, 6.5)], .5, INOX); lathe((5.0, 18.6, 6.2), -Nn, [(0, .5), (.7, .5), (.7, .62), (1.0, .62), (1.0, .3)], MTEAL, 40)
    pipe([(7.35, 23.6, 3.9), (7.35, 13.2, 3.9)], .16, mat("gas blue", "4f7fa3", .45), .3); [pipe([(7.35, y, 3.9), (7.35, y, 2.95), (7.0, y, 2.95)], .09, mat("gas blue2", "4f7fa3", .45), .15) for y in (14.2, 17.0, 19.8)]; [box(7.0, 7.5, y-.08, y+.08, 3.6, 3.72, GUN) for y in (15.6, 18.4, 21.2)]
    cab(7.75, 10.25, 12.8, 15.1, 3.95, 6.4, BEDW, GUN); steps(10.75, 14.4, .25, 4.0, (1, 0))
    shear(17.9, PL, OX, lambda x, H: (loft(x-.6, x+.6, YL-1.5, YL+1.5, .12, [(H, 0), (H+.7, 0), (H+.85, .12)], GUN), lathe((x, YL+1.5, H+.45), Nn, [(0, .3), (.1, .38), (1.0, .38), (1.1, .28), (1.1, 0)], MTEAL, 36)), 4.8); skip(16.6, 19.6, 4.7, 7.1, 1.6, MTEAL, 34, 6)
    rack(.7, 10.2, 2.7, 8.1, 1.25, GUN, "bars", 11); loft(.8, 8.2, .6, 2.1, .12, [(.25, 0), (1.05, 0), (1.05, .16), (.95, .16)], BRUSH); box(1.0, 8.0, .8, 1.9, .85, .98, ZN); [box(x-.12, x+.12, .5, 2.2, .25, 1.15, GUN) for x in (1.6, 4.5, 7.4)]; [box(x-.06, x+.06, 1.95, 2.9, 1.05, 1.25, GUN) for x in (2.2, 6.6)]
    plates(11.5, 15.2, .8, 3.0, 18, COLD); spare(12.0, 4.0, 6.7, .5, GUN, 2); bundles(8.6, .75, 2.3, COLD, 2)
    plates(15.9, 18.9, .8, 2.9, 11, COLD); crane(11.3, 10.75, 19.6, 3.4, 12.9, 5.6, GUN, 8.9)


def g3():
    """Composite shells, stainless and glass. The main stand works in a closed room that catches its smoke; a small second stand rolls thin sheet and foil from coil to coil."""
    lane(1.05, PL, GUN); hood(11.6, 23.4, 3.4, [SMOOTH], BRUSH); table(.5, 10.6, PL, GUN); table(15.6, 19.6, PL, GUN); pieces(1.2, 16.9, .07, 1.25)
    [frame_(YL+s*1.95-.55, YL+s*1.95+.55, 2.05, 8.6, BRUSH, GUN, 1.0) for s in (-1, 1)]; rolls((PL-.62, PL+.70), .6, 1.95, GUN, (GUN, STEEL), 14.0, 0, 1.0, 2.05); [box(XS-.75, XS+.75, YL+s*1.95-.5, YL+s*1.95+.5, 3.1, 5.0, GUN) for s in (-1, 1)]; [(tube([(XS, YL+s*1.95, 4.9), (XS, YL+s*1.95, 7.4)], .4, INOX), revolve((XS, YL+s*1.95), [(8.4, .95), (10.3, .95), (10.5, .8), (10.5, 0)], INOX, 48), revolve((XS, YL+s*1.95), [(9.1, .95), (9.1, 1.02), (9.25, 1.02), (9.25, .95)], GUN, 48)) for s in (-1, 1)]
    # The room round the stand: chamfered corner posts, a clear front, a roof that draws the smoke off.
    x0, x1, y0, y1, k, zt = 10.5, 15.7, 6.6, 12.5, .7, 8.9; C = corners(x0, x1, y0, y1, k); loft(x0, x1, y0, y1, k, [(zt-.9, 0), (zt, 0), (zt+.55, .7)], SMOOTH); loft(x0-.03, x1+.03, y0-.03, y1+.03, k, [(zt-.9, 0), (zt-.6, 0)], GUN); [bar((*q, .25), (*q, zt-.7), .22, .22, SMOOTH) for q in C]
    P_ = lambda a, b, z0, z1: mesh([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)], WGLASS); P_(C[0], C[1], 1.2, zt-.9); [P_(C[i], C[i+1], .9, zt-.9) for i in (1, 3, 5)]; P_(C[7], C[0], .9, zt-.9); P_((x0, y0+k), (x0, y1-k), 3.4, zt-.9); P_((x1, y0+k), (x1, y1-k), 3.4, zt-.9); [bar((*C[i], 4.6), (*C[(i+1) % 8], 4.6), .12, .12, BRUSH) for i in range(8)]; [bar((x, y0, 1.), (x, y0, zt-.8), .1, .1, BRUSH) for x in (12.3, 13.9)]; box(x0+k, x1-k, y0-.06, y0+.08, .25, 1.25, SMOOTH); [bar((x, y0+k, 3.4), (x, y1-k, 3.4), .16, .16, GUN) for x in (x0, x1)]
    [tube([(XS+.8, YL+s*1.4, 9.9), (XS+1.6, YL+s*1.2, 10.6), (XS+2.3, YL+s*1.1, 10.0), (XS+2.4, YL+s*1.1, 9.2)], .09, DARK, .5) for s in (-1, 1)]
    # Smoke: a polished duct to the filter house and its stack.
    duct([(14.6, 12.0, 9.9), (14.6, 15.6, 9.9), (17.8, 15.6, 9.9), (17.8, 17.2, 9.9)], .62, SHEETM); box(13.9, 15.3, 10.9, 12.4, 9.1, 9.9, SMOOTH); loft(16.0, 19.6, 16.6, 20.8, .45, [(3.4, 0), (10.9, 0), (11.4, .5)], SMOOTH); [box(19.57, 19.66, 17.1+1.15*i, 18.0+1.15*i, 4.6, 10.3, BRUSH) for i in range(3)]; [loft(15.97, 19.63, 16.57, 20.83, .45, [(z, 0), (z+.2, 0)], GUN) for z in (3.4, 7.4)]
    for y in (17.7, 19.7): lathe((17.8, y, 3.4), -U, [(0, 1.0), (1.5, .3), (1.8, .3)], BRUSH, 40)
    [box(x-.16, x+.16, y-.16, y+.16, .25, 3.5, GUN) for x in (16.3, 19.3) for y in (16.9, 20.5)]; revolve((17.8, 22.3), [(.25, 1.05), (.6, 1.05), (.8, .8), (14.6, .7), (14.6, .82), (15.0, .82), (15.0, .55)], INOX, 48); [ring((17.8, 22.3), .7, .84, z, GUN, .12) for z in (6., 10., 13.)]; pipe([(17.8, 20.6, 9.2), (17.8, 21.8, 9.2)], .5, INOX)
    rloft(11.3, 14.7, 14.0, 21.6, .5, [(.25, 0), (5.0, 0), (5.7, .6)], SMOOTH); rloft(11.27, 14.73, 13.97, 21.63, .5, [(.25, 0), (.7, 0)], GUN); [box(14.68, 14.77, 16.4+.42*i, 16.7+.42*i, 1.5, 4.3, GUN) for i in range(10)]; [bigfan(XS, y, 5.95, .8, GUN, BRUSH, STEEL) for y in (17.2, 19.4)]; box(12.0, 14.0, 13.9, 14.05, .8, 3.4, GUN)
    furnace(SMOOTH, BRUSH, HOT, 5.6, 1); [revolve((x, 21.), [(5.4, .75), (6.2, .75), (6.4, .5), (12.6, .45), (12.6, .55), (12.9, .55), (12.9, .35)], INOX, 48) for x in (2.6, 5.0)]; [revolve((x, y), [(5.5, .42), (6.6, .42), (6.7, .3), (6.7, 0)], BRUSH, 40) for x in (2.0, 3.8, 5.6) for y in (13.6, 15.7, 17.8)]; [pipe([(2.0, y, 6.35), (5.6, y, 6.35)], .11, INOX) for y in (13.6, 15.7, 17.8)]
    cab(7.75, 10.25, 12.9, 15.2, 4.05, 6.6, SMOOTH, BRUSH); steps(10.75, 14.4, .25, 4.1, (1, 0))
    shear(18.0, PL, SMOOTH, lambda x, H: (loft(x-.62, x+.62, YL-1.6, YL+1.6, .2, [(H, 0), (H+.35, 0), (H+.6, .25)], GUN), [revolve((x, YL+s*.8), [(H+.5, .32), (H+1.5, .32), (H+1.6, .2), (H+1.6, 0)], INOX, 32) for s in (-1, 1)]), 4.6)
    # Scrap leaves as pressed blocks.
    e = random.Random(3); [box(17.0+.86*i+e.uniform(-.04, .04), 17.76+.86*i, 5.9+.86*j, 6.66+.86*j, .25+.72*z, .93+.72*z, (W3, STEEL, COLD, ROD)[(i+j*2+z) % 4]) for i in range(3) for j in range(2) for z in range(2 if i else 3)]
    # The finishing stand: two thin rolls between two thick ones, a coil on either side.
    xf, yf, z = 15.5, 3.2, 2.35; loft(11.0, 19.7, 1.6, 4.9, .3, [(.25, 0), (.55, 0), (.65, .1)], GUN)
    for s in (-1, 1): y = yf+s*1.05; slab_y([(xf-1.15, .6), (xf+1.15, .6), (xf+1.15, 4.2), (xf+.8, 4.6), (xf-.8, 4.6), (xf-1.15, 4.2)], y-.28, y+.28, SMOOTH); box(xf-.55, xf+.55, y-.32, y+.32, .9, 3.95, GUN); [lathe((xf, y-.36, q), Nn, [(0, 0), (0, r_), (.72, r_), (.72, 0)], INOX, 40) for q, r_ in ((1.47, .4), (z-.17, .13), (z+.17, .13), (3.23, .4))]; revolve((xf, y), [(4.6, .36), (5.1, .36), (5.2, .25), (5.2, 0)], INOX, 32)
    [lathe((xf, yf-.75, q), Nn, [(0, 0), (0, r_), (1.5, r_), (1.5, 0)], INOX, 56) for q, r_ in ((1.47, .7), (z-.17, .17), (z+.17, .17), (3.23, .7))]
    for a, b in ((11.2, 14.1), (16.9, 19.5)):
        [box(a, b, yf+t*.72-.07, yf+t*.72+.07, z-.4, z-.12, BRUSH) for t in (-1, 1)]; [lathe((a+.2+(b-a-.4)*i/6, yf-.7, z-.12), Nn, [(0, 0), (0, .1), (1.4, .1), (1.4, 0)], INOX, 20) for i in range(7)]; [box(q-.08, q+.08, yf+t*.72-.08, yf+t*.72+.08, .6, z-.4, GUN) for q in (a+.2, b-.2) for t in (-1, 1)]
    box(13.2, 17.6, yf-.58, yf+.58, z-.015, z+.015, ALU); box(11.3, 12.9, yf-.58, yf+.58, z-.015, z+.03, COLD); [box(17.9+.02*(i % 2), 19.4, yf-.6, yf+.6, z+.0+.04*i, z+.03+.04*i, ALU) for i in range(5)]
    for x in (12.1, 18.6): [bar((x, yf+t*1.15, .6), (x, yf+t*1.15, 4.0), .16, .16, SMOOTH) for t in (-1, 1)]; box(x-.16, x+.16, yf-1.3, yf+1.3, 3.85, 4.15, SMOOTH); tube([(x, yf, 3.9), (x, yf, 3.0)], .07, INOX); box(x-.5, x+.5, yf-.4, yf+.4, 2.88, 3.0, GUN)
    lathe((14.85, 5.2, 1.5), -Nn*-1, [(0, .45), (.1, .55), (1.0, .55), (1.1, .4), (1.1, 0)], MTEAL, 40); lathe((16.15, 5.2, 1.5), Nn, [(0, .45), (.1, .55), (1.0, .55), (1.1, .4), (1.1, 0)], MTEAL, 40); [box(x-.4, x+.4, 5.2, 6.2, .25, 1.0, GUN) for x in (14.85, 16.15)]; box(14.3, 16.7, 4.5, 5.2, .6, 2.2, SMOOTH)
    # The rack, its hot half under a glass cover with water sprays.
    rack(.7, 9.9, 1.0, 8.1, 1.25, BRUSH, "sheets", 11); [bar((x, 5.1, .25), (x, 5.1, 3.2), .14, .14, BRUSH) for x in (.7, 3.8, 6.8, 9.9)]; [bar((x, 8.0, .25), (x, 8.0, 3.6), .14, .14, BRUSH) for x in (.7, 3.8, 6.8, 9.9)]; mesh([(.6, 4.95, 3.2), (10.0, 4.95, 3.2), (10.0, 8.1, 3.65), (.6, 8.1, 3.65)], [(0, 1, 2, 3)], WGLASS); [bar((x, 4.95, 3.24), (x, 8.1, 3.69), .12, .1, BRUSH) for x in (.7, 3.8, 6.8, 9.9)]; [tube([(.7, y, zz), (9.9, y, zz)], .08, INOX) for y, zz in ((5.8, 3.1), (7.2, 3.3))]
    crane(11.9, 10.1, 19.65, 1.0, 13.3, 3.2, SMOOTH, 8.6, .4)


AIM = (10, 12, 5.9); FD, BD = (.62, -1., .66), (-.62, 1., .66); WIDE = 33.6; PW, PH = 1200, 1080         # the older drafts have used these names
exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("pad(0, 12, 0, 18)", "pad(0, 20, 0, 24)").replace("people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))", "people(*(((10.8, 3.4), (16., 5.7)) if G < 3 else ((10.5, 5.6),)))").replace("12-b.x, 18-b.y", "20-b.x, 24-b.y")
     .replace("(.62, -1., .60)", "FD").replace("(-.62, 1., .60)", "BD").replace("(6, 9, 9.7)", "AIM").replace("scale=31., w=1040, h=1300", "scale=WIDE, w=PW, h=PH").replace("scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13", "scale = max((max(a)-min(a))*max(1, h/w), (max(b)-min(b))*max(1, w/h))*1.13").replace("w=1536, h=1024, fit=True", "w=1536, h=1024, fit=True"))
