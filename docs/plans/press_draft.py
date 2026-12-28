"""Draft of the Press, grades 1 to 4, on 16 x 10 m. Its mark at every grade is the screw press: two heavy columns, a crown, and on top of it a lying flywheel that drives
one thick screw and the ram down on a glowing piece. Grade 1 turns the wheel with two upright friction discs and a lorry's engine, grade 2 with four motors on a gear
ring, grade 3 closes it in a drum, grade 4 adds a hot isostatic press: a vessel inside a tall oval frame wound with steel band.

    blender -b --factory-startup --python docs/plans/press_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/press_draft.py sheet OUT_FOLDER
"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/press"; FD, BD = (.5, -1., .62), (-.5, 1., .62); AIMS = ((8, 5, 8.2),)*4; WIDE = 27.6; PW, PH = 1040, 1400


def seen(p, g, d=FD):
    """Where a place of the plot lies in the picture, from 0 to 1."""
    k = math.sqrt(sum(q*q for q in d)); n = [q/k for q in d]; h = math.hypot(n[0], n[1]); r = (-n[1]/h, n[0]/h, 0); u = (n[1]*r[2]-n[2]*r[1], n[2]*r[0]-n[0]*r[2], n[0]*r[1]-n[1]*r[0]); v = [a-b for a, b in zip(p, AIMS[g])]
    return .5+sum(a*b for a, b in zip(v, r))/WIDE*PH/PW, .5+sum(a*b for a, b in zip(v, u))/WIDE


TEXT = (("G1, Tech Level 2", "Two friction discs, driven by a lorry engine,", "turn the wheel. Tyre mould and bolt maker", dict(a0=("friction discs", 40, 330, (3.4, 4.0, 10.2)), a1=("lying flywheel", 560, 300, (6.0, 3.75, 8.72)), a2=("ram", 60, 700, (4.5, 4.4, 3.8)), a3=("tyre mould", 760, 640, (13.6, 5.2, 2.6)), a4=("bolt maker", 700, 560, (10.9, 5.0, 2.9)), a5=("lorry engine", 330, 1180, (9.9, 1.4, 1.2)))),
        ("G2, Tech Level 3", "Four motors turn a gear ring. Adds a heated press", "for rubber and a punch for magnetic cores", dict(a0=("four motors", 60, 250, (2.8, 3.9, 11.4)), a1=("gear ring", 620, 330, (6.4, 3.85, 10.5)), a2=("rubber press", 700, 500, (10.6, 4.5, 4.6)), a3=("steel coil", 780, 1180, (14.3, 1.2, 1.6)), a4=("punch", 440, 1180, (11.3, 1.1, 2.4)), a5=("heating coil", 40, 760, (1.3, 3.0, 2.2)))),
        ("G3, Tech Level 4", "The wheel turns in a drum with windows. Adds", "six rams on one cube, for diamond", dict(a0=("flywheel drum", 620, 230, (6.6, 3.6, 12.6)), a1=("six-ram press", 640, 1190, (11.6, .6, 2.6)), a2=("oil bottles", 700, 470, (11.4, 6.6, 6.4)), a3=("vacuum chamber", 720, 560, (14.6, 4.9, 4.4)), a4=("robot", 60, 1060, (3.6, 2.4, 2.6)))),
        ("G4, Tech Level 5", "Adds a vessel in a wound steel oval: hot gas presses", "powder from all sides. Diamonds grow under domes", dict(a0=("wound steel oval", 620, 150, (12.2, 4.3, 18.8)), a1=("pressure vessel", 730, 560, (12.9, 4.7, 9.5)), a2=("argon bottles", 760, 780, (15.4, 7.7, 5.6)), a3=("diamond domes", 640, 1190, (11.6, 1.2, 1.9)), a4=("six-ram press", 30, 1090, (1.6, .8, 2.2)))))


def sheet(D):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"; N = len(TEXT)
    W, H = PW, PH; o = Image.new("RGB", (W*N, H*2+350), PAPER); d = ImageDraw.Draw(o); d.text((40, 24), "Press, grades 1 to 4", font=F(56, 1), fill=INK); d.text((40, 96), "Free drafts at one scale on 16 x 10 m. The same screw press stands in the same place at every grade; each grade adds a machine beside it.", font=F(34), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; X = W*i; o.paste(Image.open(D/f"front_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, 155)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+345)); L = []
        for t, x, y, q in tags.values(): u, v = seen(q, i); p = (X+u*W, 155+(1-v)*H); w = d.textlength(t, F(27, 1))+24; x = min(x, W-w-12)+X; y += 155; L.append((t, x, y, w)); d.line((*p, min(max(p[0], x+10), x+w-10), y+21), fill=INK, width=3); d.ellipse((p[0]-7, p[1]-7, p[0]+7, p[1]+7), fill=INK)
        for t, x, y, w in L: d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+5), t, font=F(27, 1), fill="white")
        d.text((X+40, H+172), head, font=F(42, 1), fill=INK); [d.text((X+40, H+228+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+W-40, H+365), f"G{i+1} from behind", font=F(34, 1), fill="white", anchor="ra", stroke_width=3, stroke_fill=INK)
        if i: d.line((X, 155, X, H*2+350), fill=PAPER, width=10)
    o.resize((o.size[0]*11//20, o.size[1]*11//20), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


if "sheet" in sys.argv: sheet(Path(sys.argv[-1])); sys.exit()
D_ = (HERE/"drawing_draft.py").read_text(); exec(D_[D_.index('C_ = (HERE/'):D_.index("\ndef bull(")]); exec(D_[D_.index("\ndef gear("):D_.index("\ndef chunks(")]); exec(D_[D_.index("\ndef helix("):D_.index("\ndef harp(")])      # shapes and paints of the drafts before
TYRE = mat("tyre rubber", "2f3031", .85, 0, .1); LEATHER = mat("leather rim", "6b4a33", .85, 0, .2); PLASMA = paint("plasma", "c9a4ee", .3, 0, (.62, .35, 1.), 2.2); GREEN = mat("oil green", "3f5a4a", .5, .1); BAND = mat("wound steel band", "b4babd", .28, .8, .1)
PX, PY = 5.2, 5.3


def slab_y(Q, y0, y1, m):
    """A flat shape in x and z, thick from y0 to y1."""
    import bmesh
    k = len(Q); o = mesh([(a, y, b) for y in (y0, y1) for a, b in Q], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def spindle(z0, z1, r, m, pitch=.19):
    """The thick screw with its square thread."""
    P = [(z0, 0)]
    for i in range(int((z1-z0)/pitch)): z = z0+pitch*i; P += [(z, r), (z+pitch*.5, r), (z+pitch*.52, r*.8), (z+pitch*.98, r*.8)]
    revolve((PX, PY), [*P, (P[-1][0], 0)], m, 40)
def lying(z, R, h, m, rim, spokes=6, teeth=0):
    """The flywheel on top of the screw."""
    revolve((PX, PY), [(z, R-.42), (z, R-.05), (z+.05, R), (z+h-.05, R), (z+h, R-.05), (z+h, R-.42), (z, R-.42)], m, 96); revolve((PX, PY), [(z-.12, 0), (z-.12, .55), (z+h+.18, .55), (z+h+.3, .42), (z+h+.3, 0)], m, 48)
    if rim: revolve((PX, PY), [(z+.07, R), (z+.07, R+.05), (z+h-.07, R+.05), (z+h-.07, R)], rim, 96)
    for i in range(spokes): a = math.tau*(i+.5)/spokes; u = V((math.cos(a), math.sin(a), 0)); bar(V((PX, PY, z+h/2))+u*.45, V((PX, PY, z+h/2))+u*(R-.36), .34, h*.6, m)
    for i in range(teeth): a = math.tau*i/teeth; u = V((math.cos(a), math.sin(a), 0)); bar(V((PX, PY, z+h/2))+u*(R-.03), V((PX, PY, z+h/2))+u*(R+.1), .075, h*.8, m)
def disc(x, z, R, w, m, face, spokes=6):
    """An upright friction disc on a shaft that runs east."""
    lathe((x, PY, z), E, [(-w/2, R-.5), (-w/2, R), (w/2, R), (w/2, R-.5), (-w/2, R-.5)], m, 96); [lathe((x, PY, z), E, [(s*(w/2+.012), R-.95 if 0 else R-.46), (s*(w/2+.012), R-.05)], face, 96) for s in (-1, 1)]; lathe((x, PY, z), E, [(-w, 0), (-w, .34), (w, .34), (w, 0)], m, 40)
    for i in range(spokes): a = math.tau*(i+.5)/spokes; u = V((0, math.cos(a), math.sin(a))); bar(V((x, PY, z))+u*.28, V((x, PY, z))+u*(R-.44), w*.75, .3, m)
def drive(x, a, b, ra, rb, w, m):
    """A flat belt between two pulleys at x whose shafts run east; a and b are places in y and z."""
    a, b = V((x, *a)), V((x, *b)); v = b-a; L = v.length; u = v/L; n = V((0, -u.z, u.y)); k = (ra-rb)/L; h = math.sqrt(1-k*k); [bar(a+(u*k+n*(s*h))*(ra+.02), b+(u*k+n*(s*h))*(rb+.02), w, .04, m) for s in (-1, 1)]; [lathe((x-w/2, *c), E, [(0, 0), (0, r), (w, r), (w, 0)], RUST if G == 1 else GUN, 56) for c, r in ((a[1:], ra), (b[1:], rb))]
def tyre(x, y, z, R=.62, w=.3): revolve((x, y), [(z, R*.58), (z, R*.9), (z+w*.2, R), (z+w*.8, R), (z+w, R*.9), (z+w, R*.58), (z, R*.58)], TYRE, 48); [ring((x, y), R*q, R*q+.02, z+w, DARK, .02) for q in (.7, .8)]
def pile(x0, x1, y0, y1, z0, n, h, m, gap=.02, k=1): [box(x0+(x1-x0)*j/k+.03, x0+(x1-x0)*(j+1)/k-.03, y0, y1, z0+(h+gap)*i, z0+(h+gap)*i+h, m[(i+j) % len(m)]) for i in range(n) for j in range(k)]
def pallet(x0, x1, y0, y1, m): [box(x0, x1, a, a+.12, .25, .42, m) for a in (y0, (y0+y1)/2-.06, y1-.12)]; box(x0, x1, y0, y1, .42, .5, m)
def louvre(x0, x1, y, z0, z1, m=None, s=-1): box(x0, x1, min(y, y+s*.05), max(y, y+s*.05), z0, z1, DARK); [box(x0+.04, x1-.04, min(y, y+s*.1), max(y, y+s*.1), z, z+.05, m or STEEL) for z in [z0+.08+.16*i for i in range(int((z1-z0-.1)/.16))]]
def bottle(x, y, r, z1, m, z0=.25): revolve((x, y), [(z0, r*1.15), (z0+.18, r*1.15), (z0+.2, r)]+dome(z1-r*.6, r, .6, .08), m, 32); tube([(x, y, z1), (x, y, z1+.16)], .07, STEEL)
def sixram(c, R, r, m, cap, core):
    """Six rams that close on one cube from all sides. Hinge eyes and pins tie each to its neighbours."""
    c = V(c); W = [E, -E, Nn, -Nn, U, -U]
    for u in W: lathe(c+u*(R*.28), u, [(0, 0), (0, r*.42), (R*.12, r*.62), (R*.12, r), (R*.56, r), (R*.56, r*1.08), (R*.68, r*1.08), (R*.72, r*.9), (R*.72, 0)], m, 48); lathe(c+u*(R*.45), u, [(0, r), (0, r*1.07), (R*.09, r*1.07), (R*.09, r)], cap, 48); [tube([c+u*(R*.98)+t, c+u*(R*1.03)+t], .055, STEEL) for t in [(u.orthogonal().normalized()*math.cos(a)+u.cross(u.orthogonal().normalized())*math.sin(a))*(r*.75) for a in [math.tau*i/8 for i in range(8)]]]
    for i, u in enumerate(W):
        for v in W[i+1:]:
            if abs(u.dot(v)) < .1: q = u.cross(v); p = c+(u+v)*(R*.6); tube([p-q*(r*.8), p+q*(r*.8)], r*.24, cap); [bar(c+u*(R*.62)+v*(r*.85)+q*k, p+q*k, .13, r*.5, m) for k in (-r*.45, r*.45)]; [bar(c+v*(R*.62)+u*(r*.85)+q*k, p+q*k, .13, r*.5, m) for k in (0,)]
    o = box(-R*.13, R*.13, -R*.13, R*.13, -R*.13, R*.13, core); o.location = c


def g1():
    """Salvage in many old paints: a friction screw press as tile and forging works used them, a lorry's engine, a clam-shell tyre mould and a bolt maker under a patched tin roof."""
    rollers(0, 16, 9., RUST); pile(1.0, 2.2, 8.6, 9.4, .82, 3, .06, [STEEL]); pile(12.4, 13.6, 8.62, 9.38, .82, 2, .2, [CREAM[2], CAST2], .02, 3); [box(q, q+.62, 8.7, 9.3, .82, 1.25, PLANK) for q in (6.2, 9.4)]
    box(2.5, 7.9, 3.4, 7.2, .25, .5, CONC); loft(2.9, 7.5, 3.75, 6.85, .15, [(.5, 0), (1.5, 0), (1.62, .1)], CAST2); [box(q, q+.7, 3.7, 3.77, .7, 1.3, FADE[4]) for q in (3.3, 4.85, 6.4)]
    for s, m in ((-1, CAST), (1, FADE[1])):
        q = lambda a: PX+s*a
        slab_y([(q(2.45), 1.5), (q(1.3), 1.5), (q(1.3), 6.05), (q(2.2), 6.05)], 4.55, 6.05, m); [slab_y([(q(a0), 1.5), (q(a0-.16), 1.5), (q(a1-.16), 6.05), (q(a1), 6.05)], 4.2, 6.4, m) for a0, a1 in ((2.5, 2.25), (1.42, 1.42))]; [box(min(q(1.3), q(2.3)), max(q(1.3), q(2.3)), 4.3, 6.3, z, z+.12, m) for z in (2.8, 4.2, 5.4)]
        [tube([(q(1.9), y, 1.2), (q(1.9), y, 7.45)], .13, STEEL) for y in (4.02, 6.58)]; [lathe((q(1.9), y, 7.12), U, [(0, .27), (.24, .27), (.24, 0)], RUST, 6) for y in (4.02, 6.58)]
        # Arms that carry the shaft of the discs.
        x = q(2.42); slab_x([(4.1, 7.0), (6.5, 7.0), (5.62, 9.5), (4.98, 9.5)], x-.1, x+.1, FADE[5]); slab_x([(4.5, 7.35), (6.1, 7.35), (5.5, 9.0), (5.1, 9.0)], x-.11, x+.11, DARK); lathe((x-.2, PY, 9.15), E, [(0, 0), (0, .36), (.4, .36), (.4, 0)], RUST, 32)
        disc(q(2.0), 9.15, 1.95, .16, FADE[3] if s < 0 else FADE[2], LEATHER)
    loft(2.75, 7.65, 3.85, 6.75, .2, [(5.95, 0), (6.9, 0), (7.1, .15)], CAST); box(3.6, 6.8, 3.78, 3.86, 6.2, 6.75, FADE[0]); revolve((PX, PY), [(5.5, .62), (5.95, .7), (7.1, .7), (7.5, .55), (7.5, 0)], RUST, 40); spindle(4.4, 9.0, .3, STEEL); lying(8.25, 1.78, .44, FADE[6], LEATHER)
    tube([(2.3, PY, 9.15), (8.75, PY, 9.15)], .13, STEEL); drive(8.4, (PY, 9.15), (2.0, 1.75), .85, .42, .3, BELT)
    loft(4.2, 6.2, 4.45, 6.15, .08, [(3.15, 0), (4.35, 0), (4.5, .2)], FADE[2]); [box(PX+s*1.12-.13, PX+s*1.12+.13, 4.9, 5.7, 1.62, 5.9, STEEL) for s in (-1, 1)]; loft(4.5, 5.9, 4.6, 6., .06, [(2.75, .1), (3.15, 0)], GUN); loft(4.35, 6.05, 4.5, 6.1, .06, [(1.62, 0), (2.0, .08)], GUN); box(4.65, 5.75, 4.75, 5.85, 2.0, 2.16, HOT)
    # Heating furnace of old brick with an iron front; a yellow jib swings the hot piece over.
    loft(.45, 2.35, .7, 2.9, .04, [(.25, 0), (2.0, 0)], OLDB); [box(.42, 2.38, a, a+.1, .25, 2.05, RUST) for a in (.67, 1.75, 2.83)]; loft(.4, 2.4, .65, 2.95, .06, [(2.0, 0), (2.14, 0), (2.5, .55)], CORR); box(2.33, 2.42, 1.2, 2.4, .7, 1.7, RUST); box(2.41, 2.45, 1.38, 2.22, .85, 1.5, HOT); tube([(1.4, 1.8, 2.4), (1.4, 1.8, 4.9)], .15, RUST); revolve((1.4, 1.8), [(4.98, .32), (5.2, .03)], RUST, 20)
    tube([(2.75, 2.95, .25), (2.75, 2.95, 4.9)], .13, WOOD); box(2.6, 2.9, 2.8, 3.1, 4.55, 4.95, RUST); bar((2.75, 2.95, 4.8), (4.7, 1.2, 4.8), .12, .2, YEL); tube([(2.75, 2.95, 3.6), (4.0, 1.83, 4.72)], .05, YEL); tube([(4.35, 1.5, 4.7), (4.35, 1.5, 2.3)], .025, DARK); box(4.2, 4.5, 1.35, 1.65, 4.35, 4.68, YEL); [tube([(4.35, 1.5, 2.3), (4.35+s*.3, 1.5, 1.9)], .03, RUST) for s in (-1, 1)]; pallet(3.7, 5.0, .85, 2.1, WOOD); pile(3.8, 4.9, .95, 2.0, .5, 4, .22, [ROD, RUST], .02, 2)
    # The lorry's engine on skids, still with its radiator.
    [box(8.0, 12.0, y, y+.16, .25, .5, WOOD) for y in (1.45, 2.4)]; loft(8.95, 11.1, 1.5, 2.5, .08, [(.75, .1), (1.2, 0), (2.0, 0)], FADE[1]); loft(9.05, 11.0, 1.62, 2.38, .1, [(2.0, 0), (2.3, 0), (2.4, .1)], FADE[0]); [lathe((9.35+.44*i, 1.5, 1.75), -Nn, [(0, .09), (.2, .09), (.2, 0)], RUST, 16) for i in range(4)]; tube([(9.2, 1.28, 1.75), (10.9, 1.28, 1.75)], .09, RUST); tube([(10.9, 1.28, 1.75), (10.9, 1.28, 3.5)], .08, RUST, .1)
    lathe((8.55, 2.0, 1.75), E, [(0, .12), (.2, .12), (.2, .5), (.42, .5), (.42, 0)], CAST2, 40); box(11.45, 11.65, 1.35, 2.65, .6, 2.45, FADE[5]); box(11.64, 11.68, 1.45, 2.55, .75, 2.3, DARK); [box(11.67, 11.7, 1.45+.12*i, 1.49+.12*i, .75, 2.3, STEEL) for i in range(10)]; box(11.1, 11.45, 1.7, 2.3, 1.1, 2.0, DARK); box(8.0, 8.8, 1.45, 2.55, .5, .62, RUST)
    # The shed: posts, a roof of sheets in many colours.
    x0, x1, y0, y1 = 9.3, 15.8, 4.1, 8.3; zf, zb = 5.3, 4.2; hz = lambda y: zf+(zb-zf)*(y-y0)/(y1-y0); [box(x-.11, x+.11, y-.11, y+.11, .25, hz(y)-.05, WOOD) for x in (x0+.15, 12.55, x1-.15) for y in (y0+.2, y1-.2)]; [box(x0, x1, y-.09, y+.09, hz(y)-.24, hz(y)-.02, WOOD) for y in (y0+.2, 6.2, y1-.2)]; [bar((x, y0+.2, 3.9), (x+s*.8, y0+.2, 4.9), .1, .1, WOOD) for x, s in ((x0+.15, 1), (12.55, -1), (12.55, 1), (x1-.15, -1))]
    F_ = [FADE[i] for i in (0, 1, 5, 2, 4, 6, 3, 7)]+[CORR, RUST]; n = 9; w = (x1-x0+.3)/n
    for j, (a, b) in enumerate(((y0-.35, 6.3), (6.15, y1+.25))):
        for i in range(n): x = x0-.15+w*i; u = .05*(1-j); mesh([(x+o, y, hz(y)+u+t) for t in (0, .05) for y in (a, b) for o in (0, w-.02)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], F_[(i*3+j*4) % 10]); [bar((x+w*k, a, hz(a)+u+.06), (x+w*k, b, hz(b)+u+.06), .07, .04, F_[(i*3+j*4) % 10]) for k in (.2, .5, .8)]
    # Bolt maker: a small crank machine that heads bolts from rod, with barrels full of them.
    loft(9.9, 11.9, 5.3, 6.5, .1, [(.25, 0), (1.3, 0), (1.4, .1)], CAST); loft(10.3, 11.4, 5.4, 6.4, .08, [(1.35, 0), (2.5, 0), (2.7, .15)], FADE[4]); wheel((10.9, 5.1, 2.3), .82, .16, FADE[5], RUST, 5, .16); lathe((9.95, 5.9, 1.75), -E, [(0, .12), (.35, .12), (.35, 0)], STEEL, 20); tube([(9.45, 5.9, 1.75), (10.3, 5.9, 1.75)], .035, ROD)
    for x, y, m in ((10.2, 4.55, FADE[1]), (11.0, 4.45, RUST), (11.8, 4.6, FADE[2])): revolve((x, y), [(.25, .31), (1.1, .31), (1.1, .26), (1.0, .26), (1.0, 0)], m, 28); [band((x, y), .3, z, .05, m) for z in (.5, .8)]; [lathe((x+.2*math.cos(a)*q, y+.2*math.sin(a)*q, 1.0+.03*(i % 3)), U, [(0, .05), (.09, .05), (.09, 0)], STEEL, 6) for i, (a, q) in enumerate([(math.tau*i/9, .5+.5*(i % 2)) for i in range(9)])]
    # Tyre mould: two dishes in a clam-shell, the upper one lifted by a screw; steam from a small boiler hose.
    c = (14.0, 6.1); revolve(c, [(.25, .8), (.7, .8), (.7, 1.12), (1.5, 1.12), (1.5, .98), (1.36, .9), (1.36, 0)], FADE[3], 56); tyre(*c, 1.38, .86, .3); revolve(c, [(2.35, .9), (2.35, 1.12), (2.95, 1.12), (3.15, .7), (3.15, 0)], FADE[6], 56); [box(c[0]+s*1.3-.12, c[0]+s*1.3+.12, 5.95, 6.25, .25, 3.85, RUST) for s in (-1, 1)]; box(c[0]-1.45, c[0]+1.45, 5.9, 6.3, 3.6, 3.95, RUST); tube([(c[0], c[1], 3.1), (c[0], c[1], 3.7)], .14, STEEL); tube([(c[0]+.6, 7.15, 1.1), (c[0]+.6, 7.9, 1.1), (c[0]+.6, 7.9, 3.6)], .08, RUST, .2)
    [tyre(13.0+.02*(i % 2), 3.2, .26+.32*i) for i in range(4)]; [tyre(14.4, 3.1+.02*(i % 2), .26+.32*i) for i in range(3)]; o = [tyre(15.3, 3.4, .26, .62)]
    # Goods in the front yard: roof tiles, blocks, sheet.
    pallet(12.4, 13.9, .5, 1.75, WOOD); pile(12.5, 13.8, .6, 1.65, .5, 5, .19, [CONC, CAST2], .01, 3); pallet(14.2, 15.7, .5, 1.75, WOOD); pile(14.3, 15.6, .6, 1.65, .5, 12, .05, [PLANK, STAVE], .015, 4); pallet(5.9, 7.4, .7, 1.9, WOOD); pile(6.0, 7.3, .8, 1.8, .5, 9, .035, [STEEL, BRUSH], .012)


def press_body(x0, x1, y0, y1, w, zt, zc, m, trim, k):
    """Bed, two columns and crown of the welded presses."""
    loft(x0-.25, x1+.25, y0-.2, y1+.2, k, [(.25, 0), (.5, 0)], CONC); loft(x0, x1, y0, y1, k, [(.5, 0), (1.75, 0), (1.85, .08)], m); loft(x0-.03, x1+.03, y0-.03, y1+.03, k, [(.5, 0), (.95, 0)], trim)
    for a, b in ((x0, x0+w), (x1-w, x1)): loft(a, b, y0, y1, k, [(1.75, 0), (zc+.1, 0)], m); loft(a-.03, b+.03, y0-.03, y1+.03, k, [(zc-.55, 0), (zc-.3, 0)], trim)
    loft(x0-.18, x1+.18, y0-.18, y1+.18, k, [(zc, 0), (zt-.15, 0), (zt, .15)], m)


def g2():
    """New plate machinery in cream and dark grey: the screw press with four motors on its gear ring, a heated press for rubber, a punch line for magnetic cores."""
    rollers(0, 16, 9., GUN); pile(1.0, 2.4, 8.6, 9.4, .82, 5, .05, [STEEL]); [box(q, q+.7, 8.65, 9.35, .82, 1.4, PALEF) for q in (11.2, 12.6)]
    x0, x1, y0, y1 = 2.7, 7.7, 3.5, 7.1; zc, zt = 7.7, 9.5; press_body(x0, x1, y0, y1, 1.25, zt, zc, BEDW, GUN, .22); [(tube([(x, y, zt), (x, y, zt+.42)], .17, STEEL), lathe((x, y, zt), U, [(0, .33), (.26, .33), (.26, 0)], GUN, 6)) for x in (x0+.35, x1-.35) for y in (y0+.32, y1-.32)]
    box(4.2, 6.2, y0-.22, y0-.17, 8.1, 8.9, GUN); [louvre(a, a+.75, y0, 3.0, 6.4, GUN) for a in (x0+.25, x1-1.0)]
    revolve((PX, PY), [(6.9, .85), (7.7, .95)], GUN, 48); spindle(5.4, 7.3, .42, STEEL); revolve((PX, PY), [(zt, .95), (zt+.35, .95), (zt+.35, 0)], GUN, 48); lying(zt+.42, 1.9, .62, BRUSH, None, 6, 72); revolve((PX, PY), [(zt+1.0, .62), (zt+2.6, .62), (zt+3.0, .42), (zt+3.0, 0)], INOX, 48); band((PX, PY), .62, zt+2.1, .16, GUN)
    for i in (-1, 1):
        for j in (-1, 1): c = (PX+i*2.05, PY+j*1.32); box(c[0]-.5, c[0]+.5, c[1]-.45, c[1]+.45, zt-.02, zt+.2, GUN); revolve(c, [(zt+.2, .42), (zt+1.0, .42), (zt+1.15, .5), (zt+1.15, 0)], GUN, 32); motor_((*c, zt+1.15), .44, 1.35, MTEAL)
    fence([(x0-.1, y0-.1), (x1+.1, y0-.1), (x1+.1, y1+.1), (x0-.1, y1+.1), (x0-.1, y0-.1)], zt+.02, YEL); steps(6.4, y1+.27, .5, zt+1.1, (0, 1))
    loft(4.15, 6.25, 4.2, 6.4, .12, [(3.6, 0), (5.3, 0), (5.45, .2)], GUN); [box(x-.1, x+.1, 4.7, 5.9, 1.85, 7.7, INOX) for x in (4.05, 6.35)]; loft(4.4, 6.0, 4.35, 6.25, .08, [(3.15, .1), (3.6, 0)], INOX); loft(4.3, 6.1, 4.25, 6.35, .08, [(1.85, 0), (2.3, .08)], INOX); box(4.55, 5.85, 4.5, 6.1, 2.3, 2.5, HOT); box(4.5, 5.9, 2.7, 3.5, 1.2, 1.6, GUN); [tube([(4.55+.0, 2.75+.2*i, 1.66), (5.85, 2.75+.2*i, 1.66)], .06, STEEL) for i in range(4)]
    # Induction heater west of the press: a bar inside a thick copper coil.
    loft(.45, 2.2, 2.4, 6.0, .12, [(.25, 0), (1.25, 0), (1.32, .05)], BEDW); loft(.42, 2.23, 2.37, 6.03, .12, [(.25, 0), (.6, 0)], GUN); tube([(1.32, 2.5, 1.95), (1.32, 5.9, 1.95)], .2, HOT); helix((1.32, 2.95, 1.95), Nn, .43, 2.4, 11, .075, CU); [box(.7, 1.95, y-.09, y+.09, 1.3, 2.6, GUN) for y in (2.75, 5.55)]; loft(.45, 2.2, 6.15, 7.5, .1, [(.25, 0), (2.5, 0), (2.6, .08)], GUN); louvre(.65, 2.0, 6.15, 1.5, 2.3); [tube([(q, 5.35, 1.95), (q, 5.9, 2.75), (q, 6.4, 2.75), (q, 6.4, 2.5)], .06, CU, .15) for q in (.95, 1.7)]
    [louvre(a, a+.75, y1, 2.6, 6.2, GUN, 1) for a in (x0+.25, x1-1.0)]; pallet(3.0, 4.5, .7, 1.95, WOOD); pile(3.1, 4.4, .8, 1.85, .5, 4, .24, [PALEF, CONC], .01, 3); pallet(4.8, 6.1, .7, 1.95, WOOD); pile(4.9, 6.0, .8, 1.85, .5, 9, .06, [TYRE], .02); pallet(6.4, 7.9, .7, 1.95, WOOD); pile(6.5, 7.8, .8, 1.85, .5, 12, .04, [STEEL, BRUSH], .012)
    # Rubber press: six heated plates between four columns.
    x0, x1, y0, y1 = 9.2, 12.0, 4.5, 6.9; loft(x0-.1, x1+.1, y0-.1, y1+.1, .15, [(.25, 0), (1.35, 0), (1.45, .08)], BEDW); loft(x0-.13, x1+.13, y0-.13, y1+.13, .15, [(.25, 0), (.65, 0)], GUN); loft(x0-.1, x1+.1, y0-.1, y1+.1, .15, [(5.1, 0), (6.1, 0), (6.25, .15)], BEDW); loft(x0-.13, x1+.13, y0-.13, y1+.13, .15, [(5.1, 0), (5.3, 0)], GUN); [(tube([(x, y, 1.3), (x, y, 6.5)], .15, INOX), lathe((x, y, 6.22), U, [(0, .26), (.2, .26), (.2, 0)], GUN, 6)) for x in (x0+.25, x1-.25) for y in (y0+.25, y1-.25)]
    revolve(((x0+x1)/2, (y0+y1)/2), [(1.4, .55), (1.75, .55), (1.75, 0)], INOX, 40)
    for i in range(6): z = 1.75+.58*i; box(x0+.5, x1-.5, y0+.05, y1-.05, z, z+.2, STEEL); box(x0+.62, x1-.62, y0+.15, y1-.15, z+.2, z+.3, TYRE) if i < 5 else None; tube([(x1-.5, y1-.4, z+.1), (x1+.2, y1-.4, z+.1), (x1+.42, y1-.4, 2.6+.2*i)], .045, TYRE, .15)
    tube([(x1+.42, y1-.4, .6), (x1+.42, y1-.4, 5.0)], .12, INOX); pipe([(x1+.42, y1-.4, 1.0), (x1+.42, 8.2, 1.0)], .12, INOX, .3); pallet(7.95+.35, 9.0, 5.0, 6.4, WOOD) if 0 else None
    # Punch line for magnetic cores: coil, straightening rolls, punch, stacks.
    c = (14.45, 1.9, 1.65); lathe((c[0], 1.35, c[2]), Nn, [(0, .45), (0, 1.12), (1.1, 1.12), (1.1, .45), (0, .45)], BRUSH, 72); [lathe((c[0], y, c[2]), Nn*s, [(0, r), (.012, r), (.012, r+.03), (0, r+.03)], GUN, 72) for y, s in ((1.35, -1), (2.45, 1)) for r in (.6, .75, .9, 1.03)]; tube([(c[0], .95, c[2]), (c[0], 2.95, c[2])], .3, GUN); [slab_y([(c[0]-.75, .25), (c[0]+.75, .25), (c[0]+.2, 1.85), (c[0]-.2, 1.85)], y, y+.18, BEDW) for y in (.95, 2.7)]
    box(12.75, 13.3, 1.4, 2.4, .25, 1.5, GUN); [tube([(12.85+.2*i, 1.35, 1.6+.12*(i % 2)), (12.85+.2*i, 2.45, 1.6+.12*(i % 2))], .07, INOX) for i in range(3)]; bar((c[0]-.3, 1.9, c[2]-1.09), (13.25, 1.9, 1.67), 1.0, .015, BRUSH); box(10.3, 13.2, 1.45, 2.35, 1.66, 1.675, BRUSH)
    loft(10.4, 12.2, 1.0, 2.8, .1, [(.25, 0), (1.6, 0)], BEDW); loft(10.37, 12.23, .97, 2.83, .1, [(.25, 0), (.6, 0)], GUN); [box(a, a+.42, 1.0, 2.8, 1.6, 3.0, BEDW) for a in (10.4, 11.78)]; loft(10.4, 12.2, 1.0, 2.8, .1, [(2.9, 0), (3.9, 0), (4.05, .12)], BEDW); box(10.85, 11.75, 1.35, 2.45, 2.0, 2.9, INOX); motor_((11.3, 1.9, 4.05), .3, .7, MTEAL); [(box(8.8+.62*i, 9.3+.62*i, 1.3, 1.95, .5, .95+.12*(i % 2), DARK), box(8.93+.62*i, 9.17+.62*i, 1.28, 1.97, .62, .85, PALEF)) for i in range(2)]; pallet(8.7, 10.1, 1.1, 2.2, WOOD)
    # Pump house with the air vessel that balances the ram.
    x0, x1, y0, y1 = 12.9, 15.7, 4.2, 8.2; loft(x0, x1, y0, y1, .2, [(.25, 0), (3.1, 0), (3.25, .12)], BEDW); loft(x0-.03, x1+.03, y0-.03, y1+.03, .2, [(.25, 0), (.65, 0)], GUN); louvre(13.2, 15.4, y0, 1.0, 2.6); box(x1, x1+.06, 4.7, 5.9, .9, 2.8, GUN); [box(13.1, 15.5, y-.1, y+.1, 3.25, 3.75, GUN) for y in (5.1, 7.3)]; drum((14.3, 4.45, 4.55), (14.3, 7.95, 4.55), .88, INOX, GUN); pipe([(14.3, 5.6, 5.4), (14.3, 5.6, 7.0), (7.88, 5.6, 7.0)], .16, INOX, .45); relief(14.3, 6.9, 5.5)
    # Yellow crane beam for changing dies, from the press to a post.
    box(7.85, 15.5, 3.02, 3.24, 6.35, 6.7, YEL); box(7.8, 8.0, 2.9, 3.6, 6.2, 6.85, GUN); box(15.3, 15.52, 3.02, 3.24, .25, 6.35, GUN); box(15.1, 15.7, 2.85, 3.4, .25, .4, CONC); box(9.6, 10.2, 2.9, 3.36, 5.95, 6.33, YEL); tube([(9.9, 3.13, 5.95), (9.9, 3.13, 4.6)], .03, DARK); box(9.78, 10.02, 3.05, 3.21, 4.35, 4.6, GUN)


BOT = lambda x, y, z0, P, s=1.: (revolve((x, y), [(z0, .3*s), (z0+.35*s, .3*s), (z0+.45*s, .2*s), (z0+.45*s, 0)], GUN, 32), [tube([a, b], .13*s, ORANGE) for a, b in zip(P, P[1:])], [lathe(V(a)-Nn*(.17*s), Nn, [(0, 0), (0, .19*s), (.34*s, .19*s), (.34*s, 0)], ORANGE if i else GUN, 24) for i, a in enumerate(P)])
def drumhead(zt, R, zd, m, trim, mm, n=6):
    """The flywheel in its round drum with a band of windows, motors round it, a bright cap on the screw."""
    revolve((PX, PY), [(zt, R), (zt+.55, R)], m, 96); revolve((PX, PY), [(zt, R+.03), (zt+.22, R+.03), (zt+.22, R)], trim, 96); revolve((PX, PY), [(zt+.55, R), (zd-.55, R)], WGLASS, 96); revolve((PX, PY), [(zt+.5, 0), (zt+.5, R-.05)], trim, 64); lying(zt+.75, R-.45, zd-zt-1.55, BRUSH, None, 8, 84)
    [bar((PX+(R+.01)*math.cos(a), PY+(R+.01)*math.sin(a), zt+.5), (PX+(R+.01)*math.cos(a), PY+(R+.01)*math.sin(a), zd-.5), .13, .13, trim) for a in [math.tau*(i+.5)/12 for i in range(12)]]; revolve((PX, PY), [(zd-.55, R), (zd-.1, R), (zd+.2, R-.3), (zd+.35, R*.45), (zd+.35, 0)], m, 96)
    revolve((PX, PY), [(zd+.3, .85), (zd+1.2, .85), (zd+1.45, .6), (zd+1.45, 0)], INOX, 56); band((PX, PY), .85, zd+.75, .14, trim)


def g3():
    """Closed and driverless: the wheel in a drum with windows, the mouth behind clear glass, and the press of six rams that makes diamond from carbon."""
    rollers(0, 16, 9., GUN); pile(1.0, 2.4, 8.6, 9.4, .82, 6, .05, [STEEL]); [box(q, q+.8, 8.62, 9.38, .82, 1.5, SMOOTH) for q in (10.6, 12.2, 13.8)]
    x0, x1, y0, y1 = 2.2, 8.2, 3.2, 7.7; zc, zt = 8.9, 11.2; press_body(x0, x1, y0, y1, 1.6, zt, zc, SMOOTH, GUN, .55); drumhead(zt, 2.35, 13.9, SMOOTH, GUN, MTEAL)
    for i in (-1, 1):
        for j in (-1, 1): c = (PX+i*2.42, PY+j*1.62); motor_((*c, zt), .36, 1.35, MTEAL)
    fence([(x0+.1, y0+.35), (x0+.45, y0), (x1-.45, y0), (x1-.1, y0+.35)], zt+.02, BRUSH); steps(x0-.3, 6.6, .25, zt+1., (-1, 0)); [slab_x([(y0-.05, 2.4), (y0-.05, 8.3), (y0+.03, 8.3), (y0+.03, 2.4)], a, b, GUN) for a, b in ((x0+.62, x0+1.1), (x1-1.1, x1-.62))]; box(4.0, 6.4, y0-.24, y0-.17, 9.5, 10.6, GUN)
    loft(3.95, 6.45, 4.0, 6.7, .2, [(4.1, 0), (7.2, 0), (7.5, .3)], INOX); loft(3.92, 6.48, 3.97, 6.73, .2, [(5.6, 0), (5.85, 0)], GUN); loft(4.2, 6.2, 4.2, 6.5, .12, [(3.5, .12), (4.1, 0)], GUN); loft(4.1, 6.3, 4.1, 6.6, .12, [(1.85, 0), (2.5, .1)], GUN); box(4.4, 6.0, 4.4, 6.3, 2.5, 2.76, HOT); spindle(7.4, 9., .55, STEEL)
    box(3.82, 6.58, y0+.2, y0+.25, 3.3, zc, WGLASS); [box(a-.05, a+.05, y0+.15, y0+.3, 3.3, zc, GUN) for a in (3.85, 5.2, 6.55)]; box(3.82, 6.58, y0+.12, y0+.32, 3.2, 3.35, GUN)
    loft(x0-.62, x0+.2, 3.95, 5.85, .12, [(.5, 0), (3.2, 0), (3.35, .1)], GUN); [box(x0-.66, x0-.6, a, a+.8, .85, 2.95, BRUSH) for a in (4.05, 4.95)]; [louvre(a, a+.95, y1, 2.6, 6.6, None, 1) for a in (x0+.45, x1-1.4)]
    [(sash((5.75, .75+.2*i, .32), E, 1.3, 1.6, (SMOOTH, GUN)[i % 2], .07), box(5.8, 7.0, .74+.2*i, .76+.2*i, .4, 1.9, WGLASS)) for i in range(5)]; [box(5.65, 7.15, y-.05, y+.05, .25, .33, GUN) for y in (.7, 1.6)]; pallet(7.5, 9.0, .6, 1.8, GUN); pile(7.6, 8.9, .7, 1.7, .5, 14, .04, [INOX, BRUSH], .012)
    # Heater along the front, a robot carries the piece over.
    loft(.4, 3.4, .55, 2.0, .2, [(.25, 0), (2.1, 0), (2.4, .25)], SMOOTH); loft(.37, 3.43, .52, 2.03, .2, [(.25, 0), (.6, 0)], GUN); box(3.38, 3.46, .85, 1.7, 1.15, 1.95, HOT); louvre(.75, 2.6, .55, .95, 1.75); BOT(4.7, 2.0, .25, [(4.7, 2.0, .8), (4.45, 2.0, 2.1), (4.0, 1.7, 2.9), (3.85, 1.4, 1.9)], 1.15); pipe([(1.4, 2.0, 1.2), (1.4, 3.6, 1.2), (2.2, 3.6, 1.2)], .11, INOX, .25)
    # Six rams on one cube, open to see: they stand on a dark base.
    c = (11.6, 2.75, 3.05); loft(10.3, 12.9, 1.5, 4.0, .4, [(.25, 0), (.75, 0), (.85, .08)], GUN); sixram(c, 2.2, .82, INOX, GUN, HOT); [bar((c[0]+i*1.15, c[1]+j*1.1, .8), (c[0]+i*1.0, c[1]+j*.45, 2.35), .2, .2, GUN) for i in (-1, 1) for j in (-1, 1)]; [tube([(c[0]+a, c[1]+.6, 5.2), (c[0]+a, 5.9, 5.2), (c[0]+a, 6.6, 4.4)], .05, TYRE, .4) for a in (-.4, -.2, .2, .4)]
    # Oil bottles store the pressure for both presses.
    [bottle(9.3+.78*i, y, .33, 6.2, INOX if j else BRUSH) for i in range(4) for j, y in enumerate((6.75, 7.55))]; box(8.95, 12.05, 6.4, 7.95, .25, .55, GUN); [box(8.95, 12.05, y, y+.08, 3.6, 3.75, GUN) for y in (6.36, 7.9)]; pipe([(9.3, 6.35, 1.0), (8.6, 6.35, 1.0), (8.2, 6.35, 1.0)], .1, INOX, .2)
    # Vacuum chamber for sealed windows and coated bolts, with one large fan in a funnel over its pump room.
    x0, x1, y0, y1 = 12.9, 15.75, 4.6, 8.3; rloft(x0, x1, y0, y1, .5, [(.25, 0), (5.0, 0), (5.3, .3)], SMOOTH); rloft(x0-.03, x1+.03, y0-.03, y1+.03, .5, [(.25, 0), (.7, 0)], GUN); q = (14.32, y0, 2.6); lathe(q, -Nn, [(0, .98), (.16, .98), (.16, .74), (0, .74)], INOX, 56); lathe(q, -Nn, [(.05, 0), (.05, .74)], LAMP, 40); lathe(q, -Nn, [(.12, 0), (.12, .74)], WGLASS, 40)
    loft(x0+.35, x1-.35, y0+.75, y1-.75, .3, [(5.3, 0), (5.7, 0), (6.9, -.32)], GUN); bigfan(14.32, 6.45, 6.95, 1.05, GUN, BRUSH, STEEL); louvre(13.4, 15.2, y1, 1.2, 3.8, None, 1); box(x1, x1+.05, 5.4, 6.8, 1.1, 3.6, BRUSH)


def oval(c, a, b, w, y0, y1, m, n=40):
    """A flat ring like a racetrack in x and z: half width a, straight half height b, band w thick."""
    P = lambda r: [(c[0]+r*math.cos(t), c[1]+(b if s else -b)+r*math.sin(t)) for s, t0 in ((1, 0), (0, math.pi)) for t in [t0+math.pi*i/n for i in range(n+1)]]; O, I = P(a), P(a-w); k = len(O)
    mesh([(x, y, z) for y in (y0, y1) for Q in (O, I) for x, z in Q], [f for i in range(k) for j in ((i+1) % k,) for f in ((i, j, 2*k+j, 2*k+i), (k+j, k+i, 3*k+i, 3*k+j), (j, i, k+i, k+j), (2*k+i, 2*k+j, 3*k+j, 3*k+i))], m); return P


def g4():
    """About 2030: the screw press in cut white shells, and beside it the hot isostatic press. Gas at a thousand times the air's pressure squeezes hot powder in a wound vessel; the wound oval holds its two plugs shut."""
    rollers(0, 16, 9., GUN); [box(q, q+.8, 8.62, 9.38, .82, 1.5, SMOOTH) for q in (1.2, 9.0, 10.8)]
    x0, x1, y0, y1 = 2.1, 8.3, 3.2, 7.9; zc, zt = 9.2, 11.6; press_body(x0, x1, y0, y1, 1.7, zt, zc, SMOOTH, GUN, .8); loft(x0-.55, x1+.35, y0-.35, y1+.35, 1.0, [(zc-.2, .5), (zc+.7, 0), (zt-.6, 0), (zt+.05, .55)], SMOOTH); loft(x0-.58, x1+.38, y0-.38, y1+.38, 1.0, [(zc+1.05, 0), (zc+1.35, 0)], GUN); drumhead(zt, 2.5, 14.5, SMOOTH, GUN, GUN)
    [slab_x([(y0-.06, 2.3), (y0-.06, 8.6), (y0+.03, 8.6), (y0+.03, 2.3)], a, b, GUN) for a, b in ((x0+.85, x0+1.35), (x1-1.35, x1-.85))]; steps(x0-.64, 6.7, .25, zt+.9, (-1, 0))
    loft(3.95, 6.45, 4.0, 6.9, .3, [(4.3, 0), (7.4, 0), (7.7, .3)], INOX); loft(3.92, 6.48, 3.97, 6.93, .3, [(5.7, 0), (6.0, 0)], GUN); loft(4.2, 6.2, 4.2, 6.7, .2, [(3.6, .12), (4.3, 0)], GUN); loft(4.1, 6.3, 4.1, 6.8, .2, [(1.85, 0), (2.55, .1)], GUN); box(4.4, 6.0, 4.4, 6.5, 2.55, 2.85, HOT); box(3.8, 6.6, y0+.2, y0+.25, 3.4, zc, WGLASS); [box(a-.05, a+.05, y0+.15, y0+.3, 3.4, zc, GUN) for a in (3.85, 6.55)]; box(3.8, 6.6, y0+.12, y0+.32, 3.3, 3.45, GUN)
    loft(x0-.62, x0+.2, 3.95, 5.85, .12, [(.5, 0), (3.2, 0), (3.35, .1)], GUN); [box(x0-.66, x0-.6, a, a+.8, .85, 2.95, BRUSH) for a in (4.05, 4.95)]; [louvre(a, a+.95, y1, 2.6, 6.6, None, 1) for a in (x0+.45, x1-1.4)]
    # The wound oval and the vessel it holds.
    c, a, b, w, ya, yb = (12.3, 10.0), 3.1, 6.3, .95, 4.35, 6.95; P_ = oval(c, a, b, w, ya, yb, BAND)
    for r in [a-w+.1+.11*i for i in range(8)]: [tube([(x, y, z) for x, z in P_(r)]+[(P_(r)[0][0], y, P_(r)[0][1])], .018, GUN, 0) for y in (ya, yb)]
    [tube([(x, y, z) for x, z in P_(a)]+[(P_(a)[0][0], y, P_(a)[0][1])], .022, GUN, 0) for y in [ya+.2+.2*i for i in range(12)]]
    for s in (-1, 1): r = a-w-.02; slab_y([(c[0]+r*math.cos(t), c[1]+s*b+s*r*math.sin(t)) for t in [math.pi*i/24 for i in range(25)]]+[(c[0]-r, c[1]+s*(b-.7)), (c[0]+r, c[1]+s*(b-.7))], ya+.15, yb-.15, GUN)
    q = (c[0], (ya+yb)/2); z0, z1 = c[1]-b+.7, c[1]+b-.7; revolve(q, [(z0, 1.15), (z0+.5, 1.15), (z0+.5, 1.78), (z0+1.0, 1.78), (z0+1.0, 1.5), (z1-1.0, 1.5), (z1-1.0, 1.78), (z1-.5, 1.78), (z1-.5, 1.15), (z1, 1.15)], SMOOTH, 72); wound((*q, z0+1.0), U, 1.55, .05, z1-z0-2.05, BAND, .16); [band(q, 1.6, z0+1.0+(z1-z0-2.)*k, .22, GUN) for k in (.32, .66)]
    revolve(q, [(z0+.12, 1.17), (z0+.38, 1.17)], HOT, 64)
    [box(x-.35, x+.35, ya-.35, yb+.35, .25, .85, GUN) for x in (c[0]-1.9, c[0]+1.9)]; box(9.4, 15.6, ya-.25, ya+.0, .25, .5, CONC); box(9.4, 15.6, yb, yb+.25, .25, .5, CONC)
    loft(8.25, 9.35, 5.0, 6.3, .15, [(7.2, .1), (7.5, 0), (8.5, 0), (8.7, .12)], SMOOTH); loft(8.22, 9.38, 4.97, 6.33, .15, [(7.75, 0), (7.95, 0)], GUN)
    [bottle(9.3+.82*i, 7.85, .34, 6.4, INOX if i % 2 else BRUSH) for i in range(8)]; box(8.9, 15.45, 7.45, 8.25, .25, .55, GUN); box(8.9, 15.45, 7.42, 7.5, 3.6, 3.75, GUN); pipe([(12.3, 7.5, 6.0), (12.3, 7.2, 6.0), (12.3, 7.2, 5.2), (12.3, 6.95, 5.2)], .1, INOX, .1) if 0 else None; tube([(9.3, 7.85, 6.6), (15.05, 7.85, 6.6)], .08, INOX); tube([(12.3, 7.85, 6.6), (12.3, 7.85, 7.4), (12.3, 7.2, 7.4)], .08, INOX, .2)
    # Powder in steel cans waits on a cart; it rolls under the vessel, which is loaded from below.
    [box(9.6, 14.9, y-.04, y+.04, .25, .36, STEEL) for y in (3.25, 4.0)]; box(9.9, 12.3, 3.2, 4.05, .42, .6, GUN); [revolve((10.3+.8*i, 3.62), [(.6, .3), (1.55, .3), (1.6, .24), (1.6, 0)], INOX, 32) for i in range(3)]
    # Diamonds grow from gas under four domes with a violet plasma.
    loft(8.5, 15.6, .6, 2.9, .3, [(.25, 0), (1.15, 0), (1.25, .08)], SMOOTH); loft(8.47, 15.63, .57, 2.93, .3, [(.25, 0), (.55, 0)], GUN)
    for i in range(4): e = (9.45+1.72*i, 1.75); revolve(e, [(1.25, .78), (1.45, .78), (1.5, .68)], GUN, 48); revolve(e, [(1.45, .66), (2.05, .66)], WGLASS, 48); revolve(e, [(2.05, .72), (2.2, .72), (2.2, .68), *[(2.2+.55*math.sin(t*math.pi/16), max(.1, .68*math.cos(t*math.pi/16))) for t in range(1, 8)], (2.75, 0)], INOX, 48); revolve(e, [(1.5, 0)]+[(1.72-.2*math.cos(t*math.pi/10), max(.001, .4*math.sin(t*math.pi/10))) for t in range(1, 10)]+[(1.92, 0)], PLASMA, 32); tube([(*e, 2.72), (*e, 3.05)], .1, GUN); box(e[0]-.22, e[0]+.22, e[1]-.16, e[1]+.16, 3.0, 3.35, GUN)
    # The press of six rams, now smaller and in a corner; the heater feeds both presses.
    e = (1.75, 1.75, 2.25); loft(.8, 2.7, .8, 2.7, .3, [(.25, 0), (.6, 0), (.68, .06)], GUN); sixram(e, 1.55, .58, SMOOTH, GUN, HOT); [bar((e[0]+i*.75, e[1]+j*.75, .65), (e[0]+i*.6, e[1]+j*.3, 1.7), .14, .14, GUN) for i in (-1, 1) for j in (-1, 1)]
    BOT(4.6, 1.7, .25, [(4.6, 1.7, .8), (4.75, 1.7, 2.2), (5.1, 2.3, 3.2), (5.2, 3.1, 2.75)], 1.2); loft(6.0, 7.9, .7, 2.3, .25, [(.25, 0), (2.2, 0), (2.5, .28)], SMOOTH); loft(5.97, 7.93, .67, 2.33, .25, [(.25, 0), (.6, 0)], GUN); box(5.94, 6.02, 1.05, 1.95, 1.1, 1.9, HOT); louvre(6.4, 7.5, .7, .95, 1.8)


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("pad(0, 12, 0, 18)", "pad(0, 16, 0, 10)").replace("people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))", "people(*(((8., .7), (12.5, 4.9)) if G == 1 else ((8.35, 3.3), (12.5, 3.6)) if G == 2 else ((9.5, .8),) if G == 3 else ((8.7, 3.4),)))").replace("12-b.x, 18-b.y", "16-b.x, 10-b.y")
     .replace("(.62, -1., .60)", "FD").replace("(-.62, 1., .60)", "BD").replace("(6, 9, 9.7)", "AIMS[G-1]").replace("scale=31., w=1040, h=1300", "scale=WIDE, w=PW, h=PH").replace("scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13", "scale = max((max(a)-min(a))*max(1, h/w), (max(b)-min(b))*max(1, w/h))*1.13").replace("w=1536, h=1024, fit=True", "w=1024, h=(1024, 1024, 1536, 1536)[G-1], fit=True"))
