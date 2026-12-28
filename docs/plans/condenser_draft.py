"""Draft of the Condenser, grades 2 and 3, on 12 x 18 m. Its mark is the tent: two sloping finned walls under one thick vapour pipe along the ridge, a large round
fan in the front gable, and below it a lying drum with a long pane behind which two liquids part. Grade 3 has two tents and a cold tower.

    blender -b --factory-startup --python docs/plans/condenser_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/condenser_draft.py sheet OUT_FOLDER
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/condenser"
C_ = (HERE/"compressor_draft.py").read_text(); exec(C_[C_.index("def seen("):C_.index("\n\nPOINTS = ")])


def sheet(D):
    import shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1040, 1300; o = Image.new("RGB", (W*4, H+340), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Condenser, grades 2 and 3", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale on 12 x 18 m. Vapour turns to liquid in the sloping walls and runs down into a drum with a long window.", font=F(34), fill=GREY)
    for i, (head, a, b, tags, P) in enumerate(TEXT):
        g = f"g{i+2}"; X = 2*W*i; [o.paste(Image.open(D/f"{q}_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X+W*k, 160)) for k, q in enumerate(("front", "back"))]; (D/f"plain_{g}.png").exists() and shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for q, (t, x, y) in tags.items():
            u, v = seen(P[q]); p = (X+u*W, 160+(1-v)*H); w = d.textlength(t, F(26, 1))+24; x += X; y += 160; d.line((*p, x if x > p[0] else min(p[0], x+w), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+6), t, font=F(26, 1), fill="white")
        d.text((X+40, H+180), head, font=F(42, 1), fill=INK); d.text((X+40, H+236), a, font=F(32), fill=GREY); d.text((X+40, H+278), b, font=F(32), fill=GREY); d.text((X+W+40, H+95), f"G{i+2} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H+340), fill=PAPER, width=10)
    o.resize((o.size[0]*3//5, o.size[1]*3//5), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G2, Tech Level 4", "One finned tent with a 3.6 m fan in its front. A water cooler and a column", "take the last vapour out of the gas; the drum parts tar from liquor", dict(ridge=("vapour pipe", 300, 60), tent=("finned cooling tent", 20, 200), fan=("large fan", 20, 420), glass=("two liquids part behind glass", 560, 1200), after=("water cooler", 850, 760), column=("separator column", 760, 60)),
         dict(ridge=(4.35, 6., 11.8), tent=(6.4, 4., 8.2), fan=(3.6, 1.1, 7.4), glass=(11.3, 5.5, 2.3), after=(10.5, 7., 5.1), column=(10.6, 12.4, 10.))),
        ("G3, Tech Level 5", "Two tents grown into one, a finned plate between them. Adds a cold tower that parts", "olefins and a pair of solvent vessels. Runs without people", dict(ridge=("two vapour pipes", 300, 60), tent=("deep fins", 20, 200), plate=("shared finned plate", 330, 1000), fan=("two fans", 20, 480), glass=("two liquids part behind glass", 560, 1200), cold=("+ cold tower", 800, 60)),
         dict(ridge=(3.3, 6., 11.5), tent=(4.2, 3., 9.4), plate=(6., .4, 8.4), fan=(2.6, .4, 7.4), glass=(11.3, 5.5, 2.4), cold=(10.8, 14., 14.))))
if "sheet" in sys.argv: sheet(Path(sys.argv[-1])); sys.exit()
R_ = (HERE/"contactor_rain_draft.py").read_text(); exec(R_[R_.index("\nOLD = "):R_.index("\ndef g1():")]); exec(C_[C_.index("\nE = V((1, 0, 0))"):C_.index("\n\nZC = 3.0\n")])      # shapes and paints of the two drafts before
FIN = mat("fins", "9ba3a5", .45, .55); AMBER = paint("liquor", "c9963a", .1, 0, (.95, .6, .15), .45); TAR = paint("tar", "1d1712", .15, 0, (.1, .06, .03), .1); FROST = paint("cold plates", "cfe6ee", .5, 0, (.55, .85, 1.), .55); FOGGY = paint("drum glass", "d8e2df", .05, 0, (.8, .85, .8), .05, .16)


def vfan(c, s, R, m, blade):
    """A large fan in an upright wall, facing south (s = -1) or north."""
    ax = Nn*s; lathe(c, ax, [(-.1, R+.18), (.42, R+.18), (.5, R+.1), (.42, R), (.0, R)], m, 72); lathe(c, ax, [(.02, 0), (.02, R)], DARK, 64); lathe(c, ax, [(.04, .4), (.4, .36), (.5, 0)], INOX, 40)
    for i in range(8):
        a = math.tau*i/8; u = V((math.cos(a), 0, math.sin(a))); w = V((-u.z, 0, u.x)); o = V(c); mesh([o+u*r_+w*t+ax*d for r_, t, d in ((.3, -.14, .1), (R-.05, -.4, .08), (R-.05, .4, .34), (.3, .16, .32))], [(0, 1, 2, 3)], blade)
    [lathe(V(c)+ax*.46, ax, [(0, r_), (0, r_+.03), (.03, r_+.03), (.03, r_), (0, r_)], m, 48) for r_ in (R*.4, R*.7)]; [tube([V(c)+ax*.48, V(c)+ax*.48+V((math.cos(a), 0, math.sin(a)))*(R+.05)], .025, m) for a in [math.tau*i/8+.2 for i in range(8)]]
def tent(xc, w, y0, y1, zd, h, R, m, trim, n, rp, m_pipe):
    """Two sloping walls of finned tubes: vapour comes down in them from the ridge pipe, water gathers in the pipe along each eave; a fan in the front gable blows air through both."""
    zr = zd+h; hw = w/2; L = math.hypot(hw, h); by = (y1-y0)/n
    for s in (-1, 1):
        up = V((-s*hw/L, 0, h/L)); out = V((s*h/L, 0, hw/L)); e = V((xc+s*hw, 0, zd)); P = lambda a, y, d: e+up*a+out*d+V((0, y, 0)); a0, a1 = .35, L-.55
        mesh([P(a, y, d) for d in (-.12, .06) for a, y in ((a0, y0+.1), (a1, y0+.1), (a1, y1-.1), (a0, y1-.1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], DARK)
        for j in range(n):
            ya = y0+by*j+.16; k = int((by-.32)/.17); [bar(P(a0+.12, ya+(by-.32)*(i+.5)/k, .1), P(a1-.12, ya+(by-.32)*(i+.5)/k, .1), .075, .12, FIN) for i in range(k)]; [bar(P(a, ya, .19), P(a, ya+by-.32, .19), .07, .05, trim) for a in (a0+(a1-a0)*.36, a0+(a1-a0)*.7)]
            yc = y0+by*(j+.5); tube([(xc, yc, zr+.42), P(L-.1, yc, .5), P(a1-.05, yc, .12)], .2, m_pipe, .25); tube([P(a1-.02, yc-.5*by+.2, .06), P(a1-.02, yc+.5*by-.2, .06)], .13, m_pipe); tube([P(a0-.02, yc-.5*by+.2, .06), P(a0-.02, yc+.5*by-.2, .06)], .13, m_pipe)
        [bar(P(0, y0+by*j, .1), P(L, y0+by*j, .1), .2, .3, trim) for j in range(n+1)]; bar(P(.1, y0-.1, .05), P(.1, y1+.1, .05), .26, .34, trim); tube([(xc+s*(hw+.28), y0+.3, zd+.12), (xc+s*(hw+.28), y1-.3, zd+.12)], .16, m_pipe); [tube([P(a0, y0+by*(j+.5), .06), (xc+s*(hw+.28), y0+by*(j+.5), zd+.12)], .07, m_pipe) for j in range(n)]
    for y, s in ((y0+.12, -1), (y1-.12, 1)): mesh([(xc-hw+.15, y+s*t, zd) for t in (0, .12)]+[(xc+hw-.15, y+s*t, zd) for t in (0, .12)]+[(xc, y+s*t, zr-.1) for t in (0, .12)], [(0, 2, 4), (1, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 1, 0)], m); bar((xc-hw+.1, y+s*.12, zd+.1), (xc+hw-.1, y+s*.12, zd+.1), .2, .24, trim)
    lathe((xc, y0+.17, zr+.5), -Nn, [(-.04, rp+.12), (.1, rp+.12), (.1, rp*.8), (.2, rp*.55), (.24, 0)], trim, 48); r_in = hw*h/(hw+L); vfan((xc, y0-.0, zd+r_in-.02), -1, R, trim, STEEL); tube([(xc, y0+.15, zr+.5), (xc, y1+.4, zr+.5)], rp, m_pipe); [tube([(xc, y, zr+.5), (xc, y+.12, zr+.5)], rp+.12, trim) for y in [y0+.15]+[y0+by*j-.06 for j in range(1, n+1)]]; [box(xc-.12, xc+.12, y0+by*j-.08, y0+by*j+.08, zr-.2, zr+.1, trim) for j in range(n+1)]
def deck_(x0, x1, y0, y1, z, X, Y, m, rl, w=.15, gate=()):
    """A steel floor on legs, with cross braces on its two long sides."""
    box(x0, x1, y0, y1, z-.06, z, GRATE if G < 3 else BRUSH); [box(x0, x1, y-.1, y+.1, z-.42, z-.06, m) for y in Y]; [box(x-.1, x+.1, y0, y1, z-.4, z-.08, m) for x in (x0+.1, *X, x1-.1)]; [(box(x-w, x+w, y-w, y+w, .25, z-.3, m), box(x-w-.13, x+w+.13, y-w-.13, y+w+.13, .25, .45, CONC)) for x in X for y in Y]
def parter(x, y0, y1, z, r, m, trim, a, b):
    """A lying drum with a long pane in its east side: light liquor swims on dark tar."""
    drum((x, y0, z), (x, y1, z), r, m, trim, .4); xo = x+r*.86; box(xo-.5, xo+.2, a-.14, b+.14, z-.62, z+.62, trim); box(xo+.13, xo+.215, a, b, z-.5, z-.12, TAR); box(xo+.13, xo+.215, a, b, z-.12, z+.26, AMBER); box(xo+.13, xo+.205, a, b, z+.26, z+.5, DARK); box(xo+.23, xo+.25, a-.02, b+.02, z-.52, z+.52, FOGGY); k = max(2, round((b-a)/1.2)); [box(xo+.2, xo+.28, a+(b-a)*j/k-.05, a+(b-a)*j/k+.05, z-.6, z+.6, trim) for j in range(k+1)]; [box(xo+.2, xo+.28, a-.1, b+.1, z+q-.05, z+q+.05, trim) for q in (-.57, .57)]
    lathe((x, y0-.02, z), -Nn, [(-.05, .62), (.1, .62), (.1, .48)], trim, 48); lathe((x, y0-.04, z), -Nn, [(0, 0), (0, .5)], AMBER, 48); [box(x-.8, x+.8, y-.2, y+.2, .25, z-r*.6, CONC if G < 3 else trim) for y in (y0+1.3, y1-1.3)]


def g2():
    """Stainless and white: one tent on a steel floor, the drum with the pane at the front right, a separator column behind it."""
    xc = 4.35; zd = 5.4; deck_(.35, 9.05, .95, 13.45, zd-.05, (.85, 4.35, 7.85), (1.5, 5.3, 9.1, 12.9), FR, YEL); tent(xc, 7.3, 1.25, 13.15, zd, 5.35, 1.82, OX, FR, 5, .55, INOX); fence([(8.98, 1.05), (8.98, 13.35), (7.85, 13.35)], zd-.05, YEL); fence([(7.2, 13.35), (.45, 13.35)], zd-.05, YEL); steps(7.52, 13.5, .25, zd+1.05, (0, 1)); revolve((7.6, 15.2), [(.25, .62), (3.0, .62)]+dome(3.0, .62, .45)[1:], INOX, 48); band((7.6, 15.2), .62, 2.2, .2, FR)
    [bar((x, a, p), (x, b, q), .1, .14, FR) for x in (.85, 7.85) for a, b in ((5.3, 9.1),) for p, q in ((.5, zd-.5), (zd-.5, .5))]
    P0 = (2.0, 15.); skirt(P0, .85, 3.1, INOX); band(P0, .85, 2.2, .3, FR); pipe([(0, 15., GAS), (1.2, 15., GAS)], .42, INOX, None, (1, 1)); pipe([(P0[0], 15., 3.4), (P0[0], 15., 4.3), (xc, 15., 4.3), (xc, 15., zd+5.85), (xc, 13.5, zd+5.85)], .5, INOX, .75, (0, 1)); [arm((xc, 13.4, z), (xc, 15.0, z), FR) for z in (zd-.2,)]
    x = 10.05; parter(x, 1.7, 9.6, 2.15, 1.15, INOX, FR, 3.0, 8.4); drum((x, 2.2, 4.85), (x, 9.7, 4.85), .62, OX, FR, .3); [box(x-.5, x+.5, y-.1, y+.1, 3.1, 4.4, FR) for y in (3.4, 8.2)]; pipe([(x, 9., 3.2), (x, 9., 4.3)], .26, INOX); D_ = (10.05, 13.2); pipe([(x, 9.7, 4.85), (x, 12.3, 4.85)], .28, INOX)
    skirt(D_, 1.0, 11.6, INOX); revolve(D_, [(5.8, 1.05), (10.2, 1.05)], OX, 64); band(D_, 1.0, 5.4, .12, FR); walk(D_, 1.02, 1.6, 9.0, DARK, YEL, gate=0) if False else walk(D_, 1.02, 1.55, 9.6, DARK, YEL, gate=-38); climb(D_, 1.62, -38, .25, 10.7); pipe([(D_[0], D_[1], 12.0), (D_[0], D_[1], 12.75), (D_[0], 15., 12.75), (D_[0], 15., GAS), (12., 15., GAS)], .28, INOX, .5, (1, 1)); arm((D_[0], 14.2, 7.), (D_[0], 15., 7.), FR); relief(D_[0]+.5, D_[1], 12.0)
    pipe([(8.28, 5., zd+.12), (8.28, 5., 3.75), (x, 5., 3.75), (x, 5., 3.2)], .2, INOX, .3, (0, 1)); pipe([(.42, 7., zd+.12), (.42, 7., 4.0), (2.4, 7., 4.0), (2.4, 7., 2.5)], .2, INOX, .3, (0, 1)); drum((2.4, 2.4, 1.6), (2.4, 11.4, 1.6), .95, OX, FR); [box(1.8, 3., y-.18, y+.18, .25, 1.1, CONC) for y in (3.8, 10.)]
    pipe([(10.1, 3., .95), (10.1, 3., LIQ), (12., 3., LIQ)], .2, INOX, .1, (0, 1)); pipe([(7., 0, LIQ), (7., .7, LIQ), (8.75, .7, LIQ), (8.75, .7, 4.85), (8.75, 3., 4.85), (9.45, 3., 4.85)], .18, INOX, .35)
    for y in (3.1, 4.9): pmp(5.7, y, TEAL if y < 4 else STEEL)
    pipe([(3.3, 4., LIQ), (4.8, 4., LIQ)], .16, INOX); [revolve((5.75, y), [(.6, .3), (.95, .62), (3.4, .62)]+dome(3.4, .62, .5)[1:], INOX, 48) for y in (7.4, 9.4)]; [[tube([at((5.75, y), .55, a, .25), at((5.75, y), .55, a, 1.1)], .06, FR) for a in (.8, 2.36, 3.93, 5.5)] for y in (7.4, 9.4)]; pipe([(5.75, 7.95, 1.6), (5.75, 8.85, 1.6)], .13, INOX, None, (0, 0)); pipe([(6.1, 5.6, LIQ), (6.1, 6.9, LIQ)], .13, INOX, None, (0, 0))
    drum((4.9, 16.7, 1.35), (8.1, 16.7, 1.35), .8, OX, FR, .3); [box(q-.15, q+.15, 16.1, 17.3, .25, .9, CONC) for q in (5.7, 7.3)]; pipe([(4.95, 16.7, LIQ), (3., 16.7, LIQ), (3., 18., LIQ)], .2, INOX, .35, (0, 1)); pipe([(5.75, 10., 1.6), (5.75, 13.9, 1.6), (6.5, 13.9, 1.6), (6.5, 15.95, 1.6)], .13, INOX, .25, (0, 1)); loft(8.75, 10.3, 16.9, 17.98, .06, [(.25, 0), (2.3, 0)], OX); box(8.8, 9.2, 17.9, 18., 1.1, 1.5, YEL)


def rloft(x0, x1, y0, y1, r, prof, m, n=24):
    """A closed body with round corners; the last step of its roof is rolled over instead of cut."""
    if len(prof) > 2 and prof[-1][1] > prof[-2][1]: (za, ia), (zb, ib) = prof[-2:]; prof = [*prof[:-1], *[(za+(zb-za)*math.sin(t*math.pi/14), ia+(ib-ia)*(1-math.cos(t*math.pi/14))) for t in range(1, 8)]]
    ring_ = []
    for z, i in prof:
        q = max(.04, r-i); C = ((x1-i-q, y0+i+q, -90), (x1-i-q, y1-i-q, 0), (x0+i+q, y1-i-q, 90), (x0+i+q, y0+i+q, 180)); ring_ += [(cx+q*math.cos(math.radians(a+90*k/n)), cy+q*math.sin(math.radians(a+90*k/n)), z) for cx, cy, a in C for k in range(n+1)]
    k = 4*(n+1); j = len(prof); return mesh(ring_, [(b*k+a, b*k+(a+1) % k, b*k+k+(a+1) % k, b*k+k+a) for b in range(j-1) for a in range(k)]+[tuple(range((j-1)*k, j*k)), tuple(range(k-1, -1, -1))], m)
def fillet(P, R, closed=True, n=12):
    """A line in x and z with its corners rounded."""
    P = [V((a, 0, b)) for a, b in P]; out = []; k = len(P)
    for i, p in enumerate(P):
        if not closed and i in (0, k-1): out.append((p.x, p.z)); continue
        u, w = (P[i-1]-p).normalized(), (P[(i+1) % k]-p).normalized(); half = u.angle(w)/2; t = R[i]/math.tan(half); c = p+(u+w).normalized()*(R[i]/math.sin(half)); a, b = p+u*t-c, p+w*t-c; f = a.angle(b); out += [((c+(a*math.sin(f*(1-q/n))+b*math.sin(f*q/n))/math.sin(f)).x, (c+(a*math.sin(f*(1-q/n))+b*math.sin(f*q/n))/math.sin(f)).z) for q in range(n+1)]
    return out
def slab_y(Q, y0, y1, m):
    """A flat shape in x and z, thick from y0 to y1."""
    import bmesh
    k = len(Q); o = mesh([(a, y, b) for y in (y0, y1) for a, b in Q], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def off(Q, d):
    """The open line Q moved out by d (to the left of its way)."""
    o = []
    for i, (a, b) in enumerate(Q): p, q = Q[max(0, i-1)], Q[min(len(Q)-1, i+1)]; l = math.hypot(q[0]-p[0], q[1]-p[1]); o.append((a-(q[1]-p[1])/l*d, b+(q[0]-p[0])/l*d))
    return o
def wfan(x, y, z, R, m, blade, guard):
    """The Compressor's large fan, standing upright and looking south: deep collar, dark well, seven broad twisted blades, a light wire guard."""
    o = V((x, y, z)); ax = -Nn; lathe(o, ax, [(.0, R), (.56, R), (.62, R+.05), (.62, R+.12), (.56, R+.17), (0, R+.17)], m, 80); lathe(o, ax, [(.015, R), (.015, 0)], DARK, 48); lathe(o, ax, [(0, .36), (.4, .36), (.5, .22), (.5, 0)], guard, 40)
    for i in range(7):
        a = math.tau*i/7+.2; u = V((math.cos(a), 0, math.sin(a))); w = V((-u.z, 0, u.x)); mesh([o+u*r_+w*t+ax*d for r_, t, d in ((.3, -.15, .14), (R-.05, -.38, .12), (R-.05, .38, .44), (.3, .17, .36))], [(0, 1, 2, 3)], blade)
    [lathe(o+ax*.59, ax, [(0, r_), (0, r_+.03), (.03, r_+.03), (.03, r_), (0, r_)], guard, 48) for r_ in (R*.45, R*.75)]; [tube([o+ax*.6, o+ax*.6+V((math.cos(a), 0, math.sin(a)))*(R+.05)], .022, guard) for a in [math.tau*i/6+.3 for i in range(6)]]
FINL = mat("bright fins", "c6cccb", .4, .35)
def twin(X, hw, y0, y1, zd, h, n, R, zp, rp):
    """Two tents grown into one: a rounded front of one piece, deep fins, and in the valley a shared upright plate from which every fin runs over into both tents."""
    xm = sum(X)/2; L = math.hypot(hw, h); P = [(X[0]-hw, zd), (X[0], zd+h), (xm, zd), (X[1], zd+h), (X[1]+hw, zd)]; ra, rv = .7, 1.2; M = fillet(P, (.4, ra, rv, ra, .4)); O = fillet(P, (0, ra, rv, ra, 0), False); by = (y1-y0)/n; slab_y([(a, b-.02) for a, b in M], y0+.1, y1-.1, DARK)
    for a, b, s in ((y0-.15, y0+.12, -1), (y1-.12, y1+.1, 1)):
        slab_y(M, a, b, SMOOTH); f = a if s < 0 else b; tube([(q, f+.1*-s, w) for q, w in [*M, M[0]]], .17, BRUSH)
        arch = lambda w, z0, z1: [(xm-w, z0), (xm+w, z0)]+[(xm+w*math.cos(math.pi*t/14), z1+w*math.sin(math.pi*t/14)) for t in range(15)]; slab_y(arch(.68, zd-.3, zd+3.45), min(f, f+s*.2), max(f, f+s*.2), BRUSH); slab_y(arch(.6, zd-.22, zd+3.45), min(f+s*.12, f+s*.24), max(f+s*.12, f+s*.24), DARK)
        for i in range(5): e = (i-2)*.235; z1 = zd+3.4+math.sqrt(max(0, .58**2-e*e)); slab_y([(xm+e-.045, zd-.15), (xm+e+.045, zd-.15), (xm+e+.045, z1), (xm+e-.045, z1)], min(f+s*.1, f+s*.56), max(f+s*.1, f+s*.56), FINL)
    i0 = min(range(len(O)), key=lambda i: math.hypot(O[i][0]-X[0], O[i][1]-zd-h)); lo, hi = zd+.42, zd+h-1.5; cut = lambda Q, za: [q for q in Q if q[1] <= za]
    def way(a, b, k=24): return [(a[0]+(b[0]-a[0])*t/k, a[1]+(b[1]-a[1])*t/k) for t in range(k+1)]
    at_ = lambda side, z: (X[side]+(1 if side else -1)*hw*(1-(z-zd)/h), z)
    left = way(at_(0, lo), at_(0, hi)); right = way(at_(1, hi), at_(1, lo)); V_ = fillet([(X[0]+hw*(hi-zd)/h*0+hw*(1-(hi-zd)/h), hi), (xm, zd), (X[1]-hw*(1-(hi-zd)/h), hi)], (0, rv, 0), False, 20); D = .4
    def fin(y):
        t = .055
        for Q in (left, right): T = off(Q, D); k = len(Q); T[0] = off(Q, D*.35)[0]; T[1] = off(Q, D*.85)[1]; T[-1] = off(Q, D*.35)[-1]; T[-2] = off(Q, D*.85)[-2]; slab_y(Q+T[::-1], y-t, y+t, FINL)
        T = off(V_, D); T[0] = off(V_, D*.35)[0]; T[-1] = off(V_, D*.35)[-1]; w = .5; a = [q for q in T if q[0] < xm-w]; b = [q for q in T if q[0] > xm+w]; zt = zd+3.45; slab_y(V_+b[::-1]+[(xm+w*math.cos(math.pi*k/12), zt+w*math.sin(math.pi*k/12)) for k in range(13)]+a[::-1], y-t, y+t, FINL)
    for j in range(n):
        ya = y0+by*j; m_ = 7; [fin(ya+.2+(by-.4)*(i+.5)/m_) for i in range(m_)]; yc = ya+by/2
        for side in (0, 1):
            for s in (-1, 1):
                q = (X[side]+s*hw*(1-(hi+.2-zd)/h), hi+.2); u = V((s*h/L, 0, hw/L)); e = V((q[0], yc, q[1])); tube([e+u*.16-Nn*(by/2-.25), e+u*.16+Nn*(by/2-.25)], .15, INOX); tube([(X[side], yc, zp), (X[side]+s*(rp+.42), yc, zp+.05), e+u*.16], .19, INOX, .3)
        [tube([(x, ya+.2, zd+.12), (x, ya+by-.2, zd+.12)], .17, INOX) for x in (X[0]-hw-.26, X[1]+hw+.26)]; [tube([(x, yc, zd+.12), (x-s*.45, yc, zd+.3)], .09, INOX) for x, s in ((X[0]-hw-.26, -1), (X[1]+hw+.26, 1))]
    slab_y([(xm-.09, zd+.9), (xm+.09, zd+.9), (xm+.09, zd+3.85), (xm-.09, zd+3.85)], y0, y1, BRUSH)
    for j in range(1, n): tube([(a, y0+by*j, b) for a, b in off(O, .3)], .17, BRUSH)
    for x in X:
        wfan(x, y0-.15, zd+hw*h/(hw+L)+.02, R, INOX, INOX, STEEL); tube([(x, y0-.05, zp), (x, y1+.35, zp)], rp, INOX); lathe((x, y0-.03, zp), -Nn, [(-.04, rp+.12), (.1, rp+.12), (.16, rp*.95), (.3, rp*.6), (.34, 0)], BRUSH, 48)
        [tube([(x, y, zp), (x, y+.12, zp)], rp+.11, BRUSH) for y in [y0+.02]+[y0+by*j-.06 for j in range(1, n+1)]]; [box(x-.2, x+.2, y-.09, y+.09, zd+h-1.2, zp-.2, BRUSH) for y in [y0+by*j for j in range(n+1)]]
def wrap(P, d0, d1, z0, z1, m):
    """A thin skin that follows the line P in the plan, from d0 to d1 outside it."""
    a, b = off(P, -d0), off(P, -d1); k = len(P); return mesh([(*q, z) for z in (z0, z1) for q in a+b], [(i, i+1, k+i+1, k+i) for i in range(k-1)]+[(2*k+i, 3*k+i, 3*k+i+1, 2*k+i+1) for i in range(k-1)]+[(k+i, k+i+1, 3*k+i+1, 3*k+i) for i in range(k-1)]+[(i+1, i, 2*k+i, 2*k+i+1) for i in range(k-1)]+[(0, k, 3*k, 2*k), (2*k-1, k-1, 3*k-1, 4*k-1)], m)


def g3():
    """Driverless: two tents side by side on pale beams, closed bodies below, a cold tower behind."""
    zd = 6.2; X = (3.3, 8.7); zp = 11.1; loft = lambda x0, x1, y0, y1, k, prof, m: rloft(x0, x1, y0, y1, k*1.35, prof, m); rloft(.3, 11.7, .8, 12.15, .5, [(zd-.5, .06), (zd-.44, 0), (zd-.1, 0), (zd-.04, .06)], PALEF); twin(X, 2.7, 1.1, 11.9, zd, 5.4, 4, 1.36, zp, .48)
    for x in (.7, 6., 11.3):
        for y in (1.4, 6.45, 11.5): tube([(x, y, .25), (x, y, zd-.45)], .21, PALEF); revolve((x, y), [(.25, .42), (.36, .42), (.46, .23)], BRUSH, 40); revolve((x, y), [(zd-1., .21), (zd-.5, .42)], PALEF, 40)
    [tube([(x, a, p), (x, b, q)], .08, PALEF) for x in (.7, 11.3) for a, b in ((6.45, 11.5),) for p, q in ((.6, zd-.8), (zd-.8, .6))]
    loft(.9, 3.0, 13.9, 16.1, .5, [(.25, 0), (3.6, 0), (4.0, .3)], SMOOTH); loft(.86, 3.04, 13.86, 16.14, .5, [(1.6, 0), (2.4, 0)], DARK); pipe([(0, 15., GAS), (.95, 15., GAS)], .42, INOX, None, (1, 1)); pipe([(1.95, 15., 4.0), (1.95, 15., 5.0), (1.95, 13.2, 5.0), (X[0], 13.2, 5.0), (X[0], 13.2, zp), (X[0], 12.2, zp)], .46, INOX, .6, (1, 1)); pipe([(X[0]+.4, 13.2, zp-1.6), (X[1], 13.2, zp-1.6), (X[1], 13.2, zp), (X[1], 12.2, zp)], .42, INOX, .6, (1, 1)); arm((X[0], 12.1, zd-.25), (X[0], 13.2, zd-.25), BRUSH)
    parter(9.75, 2.2, 10.2, 2.35, 1.25, INOX, BRUSH, 3.2, 9.2); drum((9.75, 2.6, 5.0), (9.75, 10.4, 5.0), .55, SMOOTH, BRUSH, .3); [box(9.3, 10.2, y-.1, y+.1, 3.4, 4.6, BRUSH) for y in (3.8, 9.)]; pipe([(9.75, 9.7, 3.5), (9.75, 9.7, 4.5)], .24, INOX); pipe([(9.75, 10.4, 5.0), (9.75, 13.75, 5.0)], .28, INOX)
    q = 1.2; rloft(7.3, 11.7, 13.75, 17.35, q, [(.25, 0), (15.9, 0), (16.6, .6)], SMOOTH); rloft(7.25, 11.75, 13.7, 17.4, q+.05, [(.25, 0), (1., 0)], BRUSH); [rloft(7.25, 11.75, 13.7, 17.4, q+.05, [(z, 0), (z+.12, 0)], BRUSH) for z in (6.0, 9.4, 15.3)]
    turn = lambda c, a: [(c[0]+q*math.cos(math.radians(a+90*k/16)), c[1]+q*math.sin(math.radians(a+90*k/16))) for k in range(17)]; line = lambda a, b: [(a[0]+(b[0]-a[0])*k/6, a[1]+(b[1]-a[1])*k/6) for k in range(6)]
    for W_ in ([*line((8.9, 13.75), (10.5, 13.75)), *turn((10.5, 14.95), -90), *line((11.7, 14.95), (11.7, 16.1))[1:], (11.7, 16.1)], [*line((10.3, 17.35), (8.5, 17.35)), *turn((8.5, 16.15), 90)]):
        wrap(W_, .0, .1, 9.85, 14.85, BRUSH); k = len(W_); G_ = off(W_, 0); wrap(W_[1:-1], .08, .14, 10.05, 14.65, FROST); [wrap(W_[1:-1], .12, .22, z, z+.05, STEEL) for z in [10.2+.22*i for i in range(20)]]; wrap(W_[1:-1], .23, .25, 10.05, 14.65, GLASS); [wrap(W_, .05, .29, z, z+.14, BRUSH) for z in (9.88, 14.68)]
        T_ = off(W_, -.17); [tube([(*T_[i], 9.9), (*T_[i], 14.8)], .07, BRUSH) for i in (0, 6, 14, 22 if k > 24 else k-1, k-1)]
    loft(8.2, 10.9, 17.0, 17.86, .12, [(.25, 0), (2.0, 0)], SMOOTH); loft(8.16, 10.94, 16.96, 17.9, .12, [(1.1, 0), (1.45, 0)], DARK)
    for x, z in ((8.6, 5.2), (9.5, 7.2), (10.4, 9.0)): pipe([(x, 17.66, 1.95), (x, 17.66, z), (x, 17.2, z)], .16, INOX, .3); [box(x-.22, x+.22, 17.3, 17.84, q-.05, q+.05, BRUSH) for q in (3.2, 4.6, 6.4, 8.2) if q < z-.4]
    pipe([(11.7, 15., GAS), (12., 15., GAS)], .3, INOX, None, (0, 1)); fence([*corners(8.0, 11.0, 14.45, 16.65, .7), corners(8.0, 11.0, 14.45, 16.65, .7)[0]], 16.6, BRUSH); steps(7.17, 15.45, .25, 17.7, (-1, 0))
    for c in ((3.95, 16.1), (5.6, 16.1)): skirt(c, .72, 6.6, INOX); revolve(c, [(2.2, .76), (5.4, .76)], SMOOTH, 56); tube([(*c, 6.9), (*c, 7.35)], .12, INOX)
    tube([(3.95, 16.1, 7.35), (5.6, 16.1, 7.35)], .12, INOX); pipe([(2.6, 16.9, LIQ), (2.6, 18., LIQ)], .2, INOX, None, (0, 1)); loft(2.15, 3.1, 16.35, 17.2, .15, [(.25, 0), (1.5, 0)], SMOOTH); tube([(3.0, 16.8, .8), (3.95, 16.8, .8), (3.95, 16.6, .8)], .12, INOX)
    drum((2.5, 3.6, 1.75), (2.5, 11.2, 1.75), 1.0, SMOOTH, BRUSH); [box(1.9, 3.1, y-.18, y+.18, .25, 1.1, BRUSH) for y in (4.9, 9.9)]; loft(4.6, 7.2, 3.4, 10.4, .5, [(.25, 0), (3.1, 0), (3.5, .3)], SMOOTH); loft(4.56, 7.24, 3.36, 10.44, .5, [(1.3, 0), (2.0, 0)], DARK); loft(1.2, 4.9, .95, 2.6, .4, [(.25, 0), (1.9, 0), (2.2, .25)], SMOOTH); loft(1.16, 4.94, .91, 2.64, .4, [(.8, 0), (1.3, 0)], DARK)
    pipe([(11.72, 5., zd+.12), (11.72, 5., 4.1), (9.75, 5., 4.1), (9.75, 5., 3.55)], .18, INOX, .3, (0, 1)); pipe([(.28, 7., zd+.12), (.28, 7., 4.1), (2.5, 7., 4.1), (2.5, 7., 2.7)], .18, INOX, .3, (0, 1)); pipe([(3.5, 5.5, 1.75), (4.62, 5.5, 1.75)], .16, INOX); pipe([(7.2, 6.5, 1.2), (8.6, 6.5, 1.2)], .16, INOX)
    pipe([(9.8, 3., 1.1), (9.8, 3., LIQ), (12., 3., LIQ)], .2, INOX, .1, (0, 1)); pipe([(7., 0, LIQ), (7., 2.2, LIQ), (7.8, 2.2, LIQ), (7.8, 2.2, 5.0), (7.8, 3.4, 5.0), (9.2, 3.4, 5.0)], .18, INOX, .35); box(8.8, 9.2, 17.7, 18., 1.1, 1.5, YEL)


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("(5.9, .75), (11.3, 5.75 if G < 4 else 5.45)", "(5.6, .6), (11.5, 1.1)").replace("scale=31.", "scale=27.").replace("(6, 9, 9.7)", "(6, 9, 8.)"))
