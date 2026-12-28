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
        ("G3, Tech Level 5", "Two tents and two fans double the output. Adds a cold tower that parts", "olefins and a pair of solvent vessels. Runs without people", dict(ridge=("two vapour pipes", 300, 60), tent=("two finned tents", 20, 200), fan=("two fans", 20, 480), glass=("two liquids part behind glass", 560, 1200), cold=("+ cold tower", 800, 60)),
         dict(ridge=(3.15, 6., 11.9), tent=(4.7, 3., 8.6), fan=(2.6, .8, 8.), glass=(11.3, 5.5, 2.4), cold=(10.8, 14., 14.))))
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


def g3():
    """Driverless: two tents side by side on pale beams, closed bodies below, a cold tower behind."""
    zd = 6.2; X = (3.16, 8.84); deck_(.15, 11.85, .75, 12.15, zd-.05, (.55, 6., 11.45), (1.3, 6.45, 11.6), PALEF, BRUSH, .2); [tent(x, 5.2, 1.05, 11.85, zd, 4.8, 1.38, SMOOTH, BRUSH, 4, .48, INOX) for x in X]
    [bar((x, a, p), (x, b, q), .13, .18, PALEF) for x in (.55, 11.45) for a, b in ((6.45, 11.6),) for p, q in ((.5, zd-.5), (zd-.5, .5))]; zp = zd+5.3
    loft(.9, 3.0, 13.9, 16.1, .5, [(.25, 0), (3.6, 0), (4.0, .3)], SMOOTH); loft(.86, 3.04, 13.86, 16.14, .5, [(1.6, 0), (2.4, 0)], DARK); pipe([(0, 15., GAS), (.95, 15., GAS)], .42, INOX, None, (1, 1)); pipe([(1.95, 15., 4.0), (1.95, 15., 5.0), (1.95, 13.2, 5.0), (X[0], 13.2, 5.0), (X[0], 13.2, zp), (X[0], 12.2, zp)], .46, INOX, .6, (1, 1)); pipe([(X[0]+.4, 13.2, zp-1.6), (X[1], 13.2, zp-1.6), (X[1], 13.2, zp), (X[1], 12.2, zp)], .42, INOX, .6, (1, 1)); [arm((x, 12.1, zd-.2), (x, 13.2, zd-.2), BRUSH) for x in (X[0],)]
    parter(9.75, 2.2, 10.2, 2.35, 1.25, INOX, BRUSH, 3.2, 9.2); drum((9.75, 2.6, 5.0), (9.75, 10.4, 5.0), .55, SMOOTH, BRUSH, .3); [box(9.3, 10.2, y-.1, y+.1, 3.4, 4.6, BRUSH) for y in (3.8, 9.)]; pipe([(9.75, 9.7, 3.5), (9.75, 9.7, 4.5)], .24, INOX); pipe([(9.75, 10.4, 5.0), (9.75, 13.75, 5.0)], .28, INOX)
    loft(7.3, 11.7, 13.75, 17.35, .8, [(.25, 0), (16.0, 0), (16.6, .4)], SMOOTH); loft(7.25, 11.75, 13.7, 17.4, .8, [(.25, 0), (1., 0)], BRUSH); [loft(7.26, 11.74, 13.71, 17.39, .8, [(z, 0), (z+.12, 0)], BRUSH) for z in (6.0, 9.4, 15.2)]
    for q in (0, 1):
        if q == 0: box(8.3, 10.7, 13.66, 13.78, 9.9, 14.8, BRUSH); box(8.45, 10.55, 13.62, 13.7, 10.05, 14.65, FROST); [box(8.45, 10.55, 13.56, 13.68, z, z+.05, STEEL) for z in [10.2+.22*i for i in range(20)]]; box(8.45, 10.55, 13.54, 13.56, 10.05, 14.65, GLASS); [box(x-.05, x+.05, 13.5, 13.62, 9.95, 14.75, BRUSH) for x in (8.4, 9.5, 10.6)]
        else: box(11.68, 11.8, 14.6, 16.5, 9.9, 14.8, BRUSH); box(11.76, 11.84, 14.72, 16.38, 10.05, 14.65, FROST); [box(11.78, 11.9, 14.72, 16.38, z, z+.05, STEEL) for z in [10.2+.22*i for i in range(20)]]; [box(11.82, 11.94, y-.05, y+.05, 9.95, 14.75, BRUSH) for y in (14.66, 15.55, 16.44)]
    box(8.3, 10.7, 17.32, 17.44, 9.9, 14.8, BRUSH); box(8.45, 10.55, 17.4, 17.48, 10.05, 14.65, FROST); [box(8.45, 10.55, 17.42, 17.54, z, z+.05, STEEL) for z in [10.2+.22*i for i in range(20)]]; [box(x-.05, x+.05, 17.46, 17.58, 9.95, 14.75, BRUSH) for x in (8.4, 9.5, 10.6)]
    loft(8.2, 10.9, 17.0, 17.86, .12, [(.25, 0), (2.0, 0)], SMOOTH); loft(8.16, 10.94, 16.96, 17.9, .12, [(1.1, 0), (1.45, 0)], DARK)
    for x, z in ((8.6, 5.2), (9.5, 7.2), (10.4, 9.0)): pipe([(x, 17.66, 1.95), (x, 17.66, z), (x, 17.2, z)], .16, INOX, .3); [box(x-.22, x+.22, 17.3, 17.84, q-.05, q+.05, BRUSH) for q in (3.2, 4.6, 6.4, 8.2) if q < z-.4]
    pipe([(11.7, 15., GAS), (12., 15., GAS)], .3, INOX, None, (0, 1)); fence([*corners(7.75, 11.25, 14.2, 16.9, .6), corners(7.75, 11.25, 14.2, 16.9, .6)[0]], 16.6, BRUSH); steps(7.17, 15.5, .25, 17.7, (-1, 0))
    for c in ((3.95, 16.1), (5.6, 16.1)): skirt(c, .72, 6.6, INOX); revolve(c, [(2.2, .76), (5.4, .76)], SMOOTH, 56); tube([(*c, 6.9), (*c, 7.35)], .12, INOX)
    tube([(3.95, 16.1, 7.35), (5.6, 16.1, 7.35)], .12, INOX); pipe([(2.6, 16.9, LIQ), (2.6, 18., LIQ)], .2, INOX, None, (0, 1)); loft(2.15, 3.1, 16.35, 17.2, .15, [(.25, 0), (1.5, 0)], SMOOTH); tube([(3.0, 16.8, .8), (3.95, 16.8, .8), (3.95, 16.6, .8)], .12, INOX)
    drum((2.5, 3.6, 1.75), (2.5, 11.2, 1.75), 1.0, SMOOTH, BRUSH); [box(1.9, 3.1, y-.18, y+.18, .25, 1.1, BRUSH) for y in (4.9, 9.9)]; loft(4.6, 7.2, 3.4, 10.4, .5, [(.25, 0), (3.1, 0), (3.5, .3)], SMOOTH); loft(4.56, 7.24, 3.36, 10.44, .5, [(1.3, 0), (2.0, 0)], DARK); loft(1.2, 4.9, .95, 2.6, .4, [(.25, 0), (1.9, 0), (2.2, .25)], SMOOTH); loft(1.16, 4.94, .91, 2.64, .4, [(.8, 0), (1.3, 0)], DARK)
    pipe([(11.72, 5., zd+.12), (11.72, 5., 4.1), (9.75, 5., 4.1), (9.75, 5., 3.55)], .18, INOX, .3, (0, 1)); pipe([(.28, 7., zd+.12), (.28, 7., 4.1), (2.5, 7., 4.1), (2.5, 7., 2.7)], .18, INOX, .3, (0, 1)); pipe([(3.5, 5.5, 1.75), (4.62, 5.5, 1.75)], .16, INOX); pipe([(7.2, 6.5, 1.2), (8.6, 6.5, 1.2)], .16, INOX)
    pipe([(9.8, 3., 1.1), (9.8, 3., LIQ), (12., 3., LIQ)], .2, INOX, .1, (0, 1)); pipe([(7., 0, LIQ), (7., 2.2, LIQ), (7.8, 2.2, LIQ), (7.8, 2.2, 5.0), (7.8, 3.4, 5.0), (9.2, 3.4, 5.0)], .18, INOX, .35); box(8.8, 9.2, 17.7, 18., 1.1, 1.5, YEL)


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("(5.9, .75), (11.3, 5.75 if G < 4 else 5.45)", "(5.6, .6), (11.5, 1.1)").replace("scale=31.", "scale=27.").replace("(6, 9, 9.7)", "(6, 9, 8.)"))
