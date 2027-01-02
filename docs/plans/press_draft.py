"""Draft of the Press, grades 1 to 4, on 16 x 10 m. Its mark at every grade is a giant screw press: four columns, a crown, and on top of it a lying flywheel that drives one
thick screw and the ram down on a glowing piece. Owner, 28 December 2026: the main press takes half of the plot or more and may enclose part of the conveyor, so it is 10 x 8.8 m
(55%) and the conveyor runs through the feet of its rear columns. Grade 1 turns the wheel with two upright friction discs and a lorry's engine, grade 2 with two motors on a
gear ring, in the riveted blue plate of Assembly G2; grade 3 has a grey frame with white covers and the ring behind bars; grade 4 closes it in a glazed drum and adds a hot isostatic press: a vessel inside an oval frame wound with steel band.

    blender -b --factory-startup --python docs/plans/press_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/press_draft.py sheet OUT_FOLDER
"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/press"; FD, BD = (.5, -1., .62), (-.5, 1., .62); AIMS = ((8, 5, 6.9),)*4; WIDE = 23.7; PW, PH = 1040, 1200


def seen(p, g, d=FD):
    """Where a place of the plot lies in the picture, from 0 to 1."""
    k = math.sqrt(sum(q*q for q in d)); n = [q/k for q in d]; h = math.hypot(n[0], n[1]); r = (-n[1]/h, n[0]/h, 0); u = (n[1]*r[2]-n[2]*r[1], n[2]*r[0]-n[0]*r[2], n[0]*r[1]-n[1]*r[0]); v = [a-b for a, b in zip(p, AIMS[g])]
    return .5+sum(a*b for a, b in zip(v, r))/WIDE*PH/PW, .5+sum(a*b for a, b in zip(v, u))/WIDE


TEXT = (("G1, Tech Level 2", "Two friction discs on a lorry engine's belt turn the", "wheel. Tyre mould, bolt maker and furnace beside it", dict(a0=("friction discs", 40, 110, (2.2, 5.5, 12.9)), a1=("lying flywheel", 740, 210, (7.6, 3.8, 9.75)), a2=("ram", 8, 500, (4.0, 3.6, 4.9)), a3=("furnace", 850, 480, (12.3, 3.9, 3.0)), a4=("tyre mould", 830, 570, (14.6, 5.3, 2.9)), a5=("lorry engine", 330, 1110, (12.2, 1.5, 1.4)))),
        ("G2, Tech Level 3", "Assembly G2's blue plate and hoist. Two motors turn a", "gear ring. Adds a rubber press and a core punch", dict(a0=("two motors", 40, 60, (1.45, 3.2, 12.6)), a1=("gear ring", 480, 60, (6.4, 2.75, 11.4)), a2=("driver's cabin", 200, 1090, (8.6, .3, 4.0)), a6=("yellow hoist", 810, 430, (13.35, .8, 7.5)), a3=("rubber press", 830, 520, (15.0, 5.45, 5.6)), a4=("punch", 480, 1120, (11.7, .95, 3.4)), a5=("steel coil", 850, 1110, (15.3, 1.3, 1.0)))),
        ("G3, Tech Level 4", "Grey frame, white covers. The wheel turns behind bars, an", "arm loads the bed. Adds six rams on one cube, for diamond", dict(a0=("barred flywheel", 760, 90, (8.0, 3.15, 13.0)), a1=("loading arm", 30, 1080, (4.2, 1.4, 2.7)), a6=("driver's cabin", 250, 1130, (8.6, .3, 4.2)), a2=("air bottles", 820, 480, (11.67, 6.7, 5.9)), a3=("vacuum chamber", 760, 550, (15.75, 6.2, 3.6)), a4=("six-ram press", 640, 1110, (13.2, .6, 2.6)))),
        ("G4, Tech Level 5", "Adds a vessel in a wound steel oval: hot gas presses", "powder from all sides. Diamonds grow under domes", dict(a0=("wound steel oval", 740, 230, (13.6, 5.3, 12.6)), a1=("argon bottles", 830, 450, (15.4, 8.0, 5.3)), a2=("pressure vessel", 810, 560, (13.4, 5.3, 6.9)), a3=("two robots", 40, 1080, (3.5, 2.0, 3.4)), a4=("diamond domes", 440, 1130, (11.6, .8, 1.9)), a5=("six-ram press", 800, 1070, (14.6, 3.0, 1.7)))))


def sheet(D):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"; N = len(TEXT)
    W, H = PW, PH; o = Image.new("RGB", (W*N, H*2+350), PAPER); d = ImageDraw.Draw(o); d.text((40, 24), "Press, grades 1 to 4", font=F(56, 1), fill=INK); d.text((40, 96), "Free drafts at one scale on 16 x 10 m. The screw press fills 55% of the plot, 10 x 8.8 m, and stands astride the conveyor at every grade.", font=F(34), fill=GREY)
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
BLUE = mat("blue-grey machine paint", "8ba3ae", .55, .1, .16); BLUE2 = mat("blue-grey covers", "7c949f", .55, .1, .2); NAVY = mat("navy motors", "3f5b70", .5, .1, .1); RIB = mat("dark ribs", "3c454c", .55, .15, .1); SILV = mat("silver plate", "a3a9a9", .45, .4, .15); PALE = mat("pale cabinets", "c3c6bf", .6, 0, .12)
GREYP = mat("grey machine paint", "868d90", .55, .1, .14); WHITEP = mat("white covers", "d3d3cc", .55, 0, .12)
PX, PY = 5.3, 5.5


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


def prism(Q, z0, z1, m):
    """A flat shape in plan, from z0 up to z1."""
    k = len(Q); return mesh([(x, y, z) for z in (z0, z1) for x, y in Q], [tuple(range(k-1, -1, -1)), tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m)
def louvre_x(x, y0, y1, z0, z1, m=None, s=1): box(min(x, x+s*.05), max(x, x+s*.05), y0, y1, z0, z1, DARK); [box(min(x, x+s*.1), max(x, x+s*.1), y0+.04, y1-.04, z, z+.05, m or STEEL) for z in [z0+.08+.16*i for i in range(int((z1-z0-.1)/.16))]]
def patches(m, y, P, s=-1): [(box(a, b, min(y, y+s*.05), max(y, y+s*.05), c, d, m[i % len(m)]), [lathe((q, y+s*.05, r), Nn*s, [(0, .035), (.03, .035), (.03, 0)], RUST, 8) for q in (a+.09, b-.09) for r in (c+.09, d-.09)]) for i, (a, b, c, d) in enumerate(P)]


def g1():
    """Salvage in many old paints. The friction screw press fills more than half of the plot: two frames of plate as thick as a lorry is wide carry the crown, and their rear legs stand astride the conveyor."""
    rollers(0, 16, 8.95, RUST); pile(12.4, 13.6, 8.57, 9.33, .82, 2, .2, [CREAM[2], CAST2], .02, 3); [box(q, q+.62, 8.65, 9.25, .82, 1.25, PLANK) for q in (10.9, 14.6)]; box(4.5, 6.1, 8.6, 9.3, .82, 1.02, HOT)
    box(.3, 10.3, 1.2, 8.25, .25, .55, CONC); loft(2.0, 8.6, 1.6, 8.1, .15, [(.5, 0), (1.75, 0), (1.95, .12)], CAST2); patches([FADE[4], FADE[1], RUST, FADE[0], FADE[5]], 1.6, [(2.75, 3.9, .7, 1.6), (3.95, 4.6, .8, 1.65), (4.75, 6.1, .65, 1.35), (6.2, 6.9, .7, 1.6), (6.95, 7.85, .75, 1.5)])
    for s, m, m2 in ((-1, CAST, FADE[1]), (1, FADE[1], CAST)):
        q = lambda a: PX+s*a; X = sorted((q(3.05), q(4.85))); Z = sorted((q(4.85), q(4.95)))
        slab_x([(1.15, .5), (3.55, .5), (3.2, 7.2), (1.9, 7.2)], *X, m); slab_x([(6.5, .5), (8.2, .5), (8.2, 7.2), (6.8, 7.2)], *X, m); slab_x([(9.5, .25), (9.92, .25), (8.95, 7.2), (8.1, 7.2)], *X, m2)
        slab_x([(3.3, .5), (6.6, .5), (6.6, 2.3), (3.3, 2.3)], *X, FADE[3] if s < 0 else FADE[0]); slab_x([(3.1, 5.5), (6.9, 5.5), (6.9, 7.2), (3.1, 7.2)], *X, m); slab_x([(8.1, 3.0), (9.65, 3.0), (9.55, 3.6), (8.1, 3.6)], *X, RUST)
        for y0, y1, zs in ((1.75, 3.05, (1.3, 2.7, 4.1, 5.6, 6.7)), (6.95, 8.1, (1.3, 2.7, 4.1, 5.6, 6.7))): [box(min(q(4.85), q(5.0)), max(q(4.85), q(5.0)), y0, y1, z, z+.13, m) for z in zs]
        slab_x([(1.1, .5), (1.32, .5), (2.05, 7.2), (1.85, 7.2)], *sorted((q(3.0), q(5.0))), m2); slab_x([(3.35, .5), (3.55, .5), (3.2, 7.2), (3.0, 7.2)], *sorted((q(4.8), q(5.0))), m2); [box(Z[0], Z[1]+.02, a, b, c, d, w) for a, b, c, d, w in ((3.7, 5.2, .7, 2.1, FADE[2]), (5.3, 6.4, .8, 2.0, CORR), (4.0, 6.2, 5.8, 6.9, FADE[6] if s > 0 else FADE[5]))]
        patches([FADE[2], RUST, FADE[5], CORR], 1.62, [(*sorted((q(3.25), q(4.6))), 3.2, 4.3)] if 0 else [])
        [tube([(q(a), y, .9), (q(a), y, 9.0)], .19, STEEL) for a in (3.45, 4.45) for y in (2.6, 7.55)]; [lathe((q(a), y, 8.55), U, [(0, .4), (.34, .4), (.34, 0)], RUST, 6) for a in (3.45, 4.45) for y in (2.6, 7.55)]
        slab_x([(4.0, 8.4), (7.0, 8.4), (5.95, 11.25), (5.05, 11.25)], *sorted((q(3.62), q(3.86))), FADE[5]); slab_x([(4.6, 8.75), (6.4, 8.75), (5.75, 10.5), (5.25, 10.5)], *sorted((q(3.6), q(3.88))), DARK); lathe((q(3.74)-.32, PY, 10.85), E, [(0, 0), (0, .5), (.64, .5), (.64, 0)], RUST, 32)
        disc(q(3.12), 10.85, 2.45, .24, FADE[3] if s < 0 else FADE[2], LEATHER, 8)
    loft(.4, 10.2, 1.85, 8.75, .25, [(7.1, 0), (8.2, 0), (8.45, .2)], CAST); patches([FADE[0], RUST, FADE[2], CORR, FADE[4]], 1.85, [(.9, 2.6, 7.35, 8.05), (2.7, 3.5, 7.3, 8.0), (3.9, 6.7, 7.3, 8.05), (7.1, 8.3, 7.35, 8.0), (8.4, 9.8, 7.3, 8.05)]); patches([CORR, FADE[1], FADE[4], RUST], 8.75, [(.9, 3.0, 7.3, 8.05), (3.2, 4.6, 7.35, 8.0), (5.2, 7.4, 7.3, 8.05), (7.6, 9.7, 7.35, 8.05)], 1)
    revolve((PX, PY), [(6.3, 1.1), (7.1, 1.25), (8.45, 1.25), (8.8, .95), (8.8, 0)], RUST, 48); spindle(4.9, 10.6, .5, STEEL, .3); lying(9.3, 2.93, .62, FADE[6], LEATHER, 8)
    tube([(.95, PY, 10.85), (11.0, PY, 10.85)], .19, STEEL); drive(10.75, (PY, 10.85), (2.0, 1.75), 1.15, .5, .4, BELT)
    # The ram: a block with old die plates bolted under it, on guides at the four corners.
    loft(3.4, 7.2, 3.6, 7.4, .12, [(3.75, 0), (5.3, 0), (5.55, .3)], FADE[2]); box(3.9, 6.7, 3.54, 3.6, 4.1, 5.0, FADE[3]); [box(x-.16, x+.16, y-.35, y+.35, 1.9, 7.1, STEEL) for x in (3.2, 7.4) for y in (4.3, 6.7)]; loft(3.7, 6.9, 3.9, 7.1, .08, [(3.3, .12), (3.75, 0)], GUN); loft(3.5, 7.1, 3.7, 7.3, .08, [(1.9, 0), (2.35, .1)], GUN); box(4.0, 6.6, 4.2, 6.8, 2.35, 2.6, HOT)
    [tube([(3.7+.45*i, 7.4, 1.75), (3.7+.45*i, 8.45, 1.2)], .07, STEEL) for i in range(8)]; [bar((x, 7.4, 1.62), (x, 8.5, 1.05), .1, .2, RUST) for x in (3.5, 7.05)]
    deck = lambda y0, y1: [box(.5+1.2*i, .5+1.2*i+1.16, y0, y1, 8.45, 8.5, (PLANK, STAVE, WOOD)[i % 3]) for i in range(8)]; deck(1.95, 2.35); fence([(.5, 8.65), (.5, 1.95), (10.1, 1.95), (10.1, 8.65)], 8.47, RUST); steps(1.2, 1.0, .25, 9.5, (0, -1), RUST)
    # Heating furnace of old brick, docked to the side opening: its door faces the bed, a bar slides over on rollers.
    loft(10.75, 12.85, 3.75, 5.95, .04, [(.25, 0), (2.7, 0)], OLDB); [box(10.72, 12.88, a, a+.1, .25, 2.75, RUST) for a in (3.72, 4.8, 5.88)]; loft(10.7, 12.9, 3.7, 6.0, .06, [(2.7, 0), (2.84, 0), (3.3, .6)], CORR); box(10.68, 10.77, 4.2, 5.5, 1.6, 2.55, HOT); [box(9.9, 10.8, y, y+.1, 2.2, 2.32, RUST) for y in (4.3, 5.3)]; [tube([(10.35+.0+.17*i, 4.3, 2.36), (10.35+.17*i, 5.4, 2.36)], .06, STEEL) for i in range(3)]; tube([(11.9, 5.0, 3.2), (11.9, 5.0, 5.9)], .17, RUST); revolve((11.9, 5.0), [(5.98, .36), (6.22, .03)], RUST, 20)
    # The lorry's engine on skids, still with its radiator.
    D = 2.35; [box(8.0+D, 12.0+D, y, y+.16, .25, .5, WOOD) for y in (1.45, 2.4)]; loft(8.95+D, 11.1+D, 1.5, 2.5, .08, [(.75, .1), (1.2, 0), (2.0, 0)], FADE[1]); loft(9.05+D, 11.0+D, 1.62, 2.38, .1, [(2.0, 0), (2.3, 0), (2.4, .1)], FADE[0]); [lathe((9.35+D+.44*i, 1.5, 1.75), -Nn, [(0, .09), (.2, .09), (.2, 0)], RUST, 16) for i in range(4)]; tube([(9.2+D, 1.28, 1.75), (10.9+D, 1.28, 1.75)], .09, RUST); tube([(10.9+D, 1.28, 1.75), (10.9+D, 1.28, 3.5)], .08, RUST, .1)
    lathe((8.62+D, 2.0, 1.75), E, [(0, .12), (.2, .12), (.2, .5), (.36, .5), (.36, 0)], CAST2, 40); box(11.45+D, 11.65+D, 1.35, 2.65, .6, 2.45, FADE[5]); box(11.64+D, 11.68+D, 1.45, 2.55, .75, 2.3, DARK); [box(11.67+D, 11.7+D, 1.45+.12*i, 1.49+.12*i, .75, 2.3, STEEL) for i in range(10)]; box(11.1+D, 11.45+D, 1.7, 2.3, 1.1, 2.0, DARK)
    # Tyre mould under a small roof of sheets in many colours.
    x0, x1, y0, y1 = 13.0, 15.75, 4.7, 8.2; zf, zb = 5.0, 4.2; hz = lambda y: zf+(zb-zf)*(y-y0)/(y1-y0); [box(x-.11, x+.11, y-.11, y+.11, .25, hz(y)-.05, WOOD) for x in (x0+.12, x1-.12) for y in (y0+.2, y1-.2)]; [box(x0, x1, y-.09, y+.09, hz(y)-.24, hz(y)-.02, WOOD) for y in (y0+.2, 6.4, y1-.2)]
    F_ = [FADE[i] for i in (0, 1, 5, 2, 4, 6, 3, 7)]+[CORR, RUST]; n = 4; w = (x1-x0+.3)/n
    for j, (a, b) in enumerate(((y0-.35, 6.5), (6.35, y1+.15))):
        for i in range(n): x = x0-.15+w*i; u = .05*(1-j); mesh([(x+o, y, hz(y)+u+t) for t in (0, .05) for y in (a, b) for o in (0, w-.02)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], F_[(i*3+j*4) % 10]); [bar((x+w*k, a, hz(a)+u+.06), (x+w*k, b, hz(b)+u+.06), .07, .04, F_[(i*3+j*4) % 10]) for k in (.2, .5, .8)]
    c = (14.35, 6.3); revolve(c, [(.25, .8), (.7, .8), (.7, 1.02), (1.5, 1.02), (1.5, .9), (1.36, .85), (1.36, 0)], FADE[3], 56); tyre(*c, 1.38, .8, .3); revolve(c, [(2.35, .85), (2.35, 1.02), (2.95, 1.02), (3.15, .65), (3.15, 0)], FADE[6], 56); [box(c[0]+s*1.15-.1, c[0]+s*1.15+.1, 6.15, 6.45, .25, 3.75, RUST) for s in (-1, 1)]; box(c[0]-1.25, c[0]+1.25, 6.1, 6.5, 3.5, 3.85, RUST); tube([(*c, 3.1), (*c, 3.6)], .14, STEEL)
    # Bolt maker: a small crank machine that heads bolts from rod, and two barrels of them.
    loft(10.75, 12.6, 6.75, 7.95, .1, [(.25, 0), (1.3, 0), (1.4, .1)], CAST); loft(11.1, 12.2, 6.85, 7.85, .08, [(1.35, 0), (2.5, 0), (2.7, .15)], FADE[4]); wheel((11.65, 6.55, 2.3), .72, .16, FADE[5], RUST, 5, .16)
    for x, y, m in ((14.75, 1.7, FADE[1]), (15.45, 1.95, RUST)): revolve((x, y), [(.25, .31), (1.1, .31), (1.1, .26), (1.0, .26), (1.0, 0)], m, 28); [band((x, y), .3, z, .05, m) for z in (.5, .8)]
    [tyre(13.3+.02*(i % 2), 3.55, .26+.32*i) for i in range(4)]; [tyre(14.7, 3.45+.02*(i % 2), .26+.32*i) for i in range(3)]; tyre(15.35, 4.1, .26, .5)


X0, X1, Y0, Y1 = .3, 10.3, 1.1, 9.9          # the press itself: 10 x 8.8 m of the 16 x 10


def giant(zc, zt, m, trim, k, wx=2.4, df=2.5, yr=6.3, q_=0.):
    """Four columns, bed and crown. The conveyor runs through the feet of the rear columns, behind the bed."""
    j = X0-.2, X1+.2; box(*j, Y0-.2, 8.2, .25, .5, CONC); loft(X0, X1, Y0, 8.15, k, [(.5, 0), (1.75, 0), (1.85, .08)], m); loft(X0-.03, X1+.03, Y0-.03, 8.18, k, [(.5, 0), (.95, 0)], trim)
    for a, b in ((X0, X0+wx), (X1-wx, X1)):
        loft(a, b, Y0, Y0+df, k, [(1.75, 0), (zc+.1, 0)], m); loft(a, b, yr, 8.17, min(k, .5), [(1.75, 0), (2.9, 0)], m); loft(a, b, yr, Y1, k, [(2.85, 0), (zc+.1, 0)], m)
        t = Y1-9.6; q = max(0, k-t); prism([(a+q, 9.6), (b-q, 9.6), *([(b, Y1-k)] if k < t else []), (b-k, Y1), (a+k, Y1), *([(a, Y1-k)] if k < t else [])], .25, 2.9, trim); box(a+.02, b-.02, 8.2, 9.6, 2.84, 2.9, DARK)
        loft(a-.03, b+.03, yr-.03, Y1+.03, k, [(2.85, 0), (3.15, 0)], trim); [loft(a-.03, b+.03, y0-.03, y1+.03, k, [(zc-.75, 0), (zc-.45, 0)], trim) for y0, y1 in ((Y0, Y0+df), (yr, Y1))]
    loft(X0-.1+q_, X1+.1-q_, Y0-.12+q_, Y1+.08-q_, k, [(zc, 0), (zt-.18, 0), (zt, .18)], m)
    [(box(3.15+1.5*i, 4.45+1.5*i, Y0-.05, Y0+.02, 1.02, 1.68, trim), box(3.22+1.5*i, 4.38+1.5*i, Y0-.08, Y0, 1.09, 1.61, STEEL)) for i in range(3)]; [tube([(X0+2.4+.12, y, 1.85), (X0+2.4+.12, y, zc)], .07, STEEL) for y in (Y0+.6, Y0+.85, Y0+1.1)]
    # Ram, guides, bolster and the hot piece; a chute from the bed to the conveyor.
    a, b, c, d = PX-2.05, PX+2.05, PY-2.05, PY+2.05; h = 3.75; K = min(.5, k); loft(a, b, c, d, K, [(h+.6, 0), (h+3.0, 0), (h+3.4, .4)], INOX if G > 3 else trim); loft(a-.03, b+.03, c-.03, d+.03, K, [(h+1.75, 0), (h+2.05, 0)], trim if G > 3 else INOX); loft(a+.25, b-.25, c+.25, d-.25, K*.6, [(h, .15), (h+.6, 0)], trim if G > 3 else INOX); spindle(h+3.3, zc+.3, .85, STEEL, .34)
    [box(x-.14, x+.14, y-.4, y+.4, 1.85, zc, INOX if G < 3 else STEEL) for x in (a-.17, b+.17) for y in (PY-1.1, PY+1.1)]; loft(a+.05, b-.05, c+.05, d-.05, K*.6, [(1.85, 0), (2.45, .1)], trim); box(PX-1.35, PX+1.35, PY-1.4, PY+1.35, 2.45, 2.8, HOT)
    [tube([(PX-1.6+.4*i, d+.0, 1.98-.08), (PX-1.6+.4*i, 8.5, 1.15)], .06, STEEL) for i in range(9)]; [bar((x, d, 1.8), (x, 8.5, 1.02), .1, .22, trim) for x in (PX-1.8, PX+1.8)]; box(PX-.8, PX+.8, 8.65, 9.35, .82, 1.02, HOT)


def studs(P, n, m, r=.045, h=.04):
    """Rivet or bolt heads at the places P, all in one mesh; n is the way they face."""
    n = V(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); vs, fs = [], []
    for q in P: k = len(vs); q = V(q); vs += [tuple(q+a*(r*c*math.cos(t))+b*(r*c*math.sin(t))+n*z) for z, c in ((0, 1), (h, .7)) for t in [math.tau*i/6 for i in range(6)]]; fs += [(k+i, k+(i+1) % 6, k+6+(i+1) % 6, k+6+i) for i in range(6)]+[tuple(range(k+6, k+12))]
    return mesh(vs, fs, m)
def plate(ax, at, a, b, c, d, m, rv=None, t=.05, gap=.5):
    """A cover plate bolted to a wall; ax names the wall's outward side, a to b runs along it, c to d is its height."""
    s = 1 if ax[1] == "+" else -1; lo, hi = sorted((at, at+s*t)); X = ax[0] == "x"; box(*((lo, hi, a, b) if X else (a, b, lo, hi)), c, d, m); L = lambda u, v: [u+(v-u)*i/max(1, round((v-u)/gap)) for i in range(max(1, round((v-u)/gap))+1)]
    P = [(u, w) for u in L(a+.1, b-.1) for w in (c+.1, d-.1)]+[(u, w) for w in L(c+.1, d-.1)[1:-1] for u in (a+.1, b-.1)]; studs([(at+s*t, u, w) if X else (u, at+s*t, w) for u, w in P], (s, 0, 0) if X else (0, s, 0), rv or m)
def frame(zc, zt, m, cov, rib, crown):
    """Ribs, corner plates and bolted covers that make the four columns and the crown read as built from heavy plate."""
    for a, b in ((X0, X0+2.4), (X1-2.4, X1)):
        for u, v in ((a+.16, a+.38), (b-.38, b-.16)): box(u, v, Y0-.09, Y0+.02, .95, zc, rib); studs([((u+v)/2, Y0-.09, 1.2+.42*i) for i in range(int((zc-1.5)/.42))], (0, -1, 0), rib); box(u, v, Y1-.02, Y1+.09, 2.9, zc, rib); studs([((u+v)/2, Y1+.09, 3.2+.42*i) for i in range(int((zc-3.5)/.42))], (0, 1, 0), rib)
    for x, s, n in ((X1, 1, "x+"), (X0, -1, "x-")):
        for u, v, z in ((Y0+.14, Y0+.36, .95), (Y0+2.14, Y0+2.36, .95), (6.44, 6.66, 2.9), (Y1-.36, Y1-.14, 2.9)): box(min(x-s*.02, x+s*.09), max(x-s*.02, x+s*.09), u, v, z, zc, rib); studs([(x+s*.09, (u+v)/2, z+.3+.42*i) for i in range(int((zc-z-.5)/.42))], (s, 0, 0), rib)
        plate(n, x, Y0+.45, Y0+2.05, 1.95, 3.6, cov); plate(n, x, Y0+.45, Y0+2.05, 5.9, zc-.9, cov); plate(n, x, 6.8, 9.4, 3.35, 4.5, cov); [box(min(x, x+s*.05), max(x, x+s*.05), Y0+2.5, 6.3, z, z+.14, rib) for z in (1.0,)]
        w = x+s*.1-(s*crown); slab_x([(Y0+2.5, zc), (Y0+2.5, zc-1.1), (Y0+3.5, zc)], x-s*.3, x-s*.12, rib); slab_x([(6.3, zc), (6.3, zc-1.1), (5.3, zc)], x-s*.3, x-s*.12, rib)
    for y in (Y0+.12, Y1-.3): [slab_y([(x, zc), (x, zc-1.25), (x+s*1.15, zc)], y, y+.18, rib) for x, s in ((X0+2.4, 1), (X1-2.4, -1))]
    [plate("y-", Y0, a, a+1.5, 1.95, 3.7, cov) for a in (X0+.45,)]; [plate("y+", Y1, a, a+1.5, 5.4, zc-.9, cov) for a in (X0+.45, X1-1.95)]


def g2():
    """The same age as Assembly G2: riveted plate in blue-grey paint, dark ribs, machinery in the open. Two finned motors turn the gear ring; a hoist on a yellow beam serves the heated press for rubber and the punch."""
    rollers(0, 16, 9., GUN); [box(q, q+.7, 8.65, 9.35, .82, 1.4, PLANK) for q in (11.6, 13.4)]; zc, zt = 8.0, 10.3; giant(zc, zt, BLUE, RIB, .12); frame(zc, zt, BLUE, BLUE2, RIB, .0); yc = Y0-.12
    for y, s, n in ((Y0-.12, -1, "y-"), (Y1+.08, 1, "y+")):
        lo, hi = lambda t: min(y, y+s*t), lambda t: max(y, y+s*t); [box(X0-.13, X1+.13, lo(.08), hi(.08), z, z+.24, RIB) for z in (zc, zt-.3)]; [box(x-.13, x+.13, lo(.08), hi(.08), zc, zt-.05, RIB) for x in (X0+.04, 2.85, 7.75, X1-.04)]; [studs([(X0+.2+.42*i, y+s*.08, z+.12) for i in range(24)], (0, s, 0), RIB) for z in (zc, zt-.3)]
        [plate(n, y, a, b, zc+.36, zt-.42, BLUE2) for a, b in ((3.1, 5.2), (5.4, 7.5))]; [louvre(a, a+1.5, y, zc+.45, zt-.5, RIB, s) for a in (.95, 8.15)]
    for x, s, n in ((X0-.1, -1, "x-"), (X1+.1, 1, "x+")):
        lo, hi = lambda t: min(x, x+s*t), lambda t: max(x, x+s*t); [box(lo(.085), hi(.085), Y0-.19, Y1+.15, z+.01, z+.23, RIB) for z in (zc, zt-.3)]; [box(lo(.08), hi(.08), q-.13, q+.13, zc+.02, zt-.07, RIB) for q in (Y0+.03, 3.9, 7.0, Y1-.07)]; [studs([(x+s*.08, Y0+.1+.42*i, z+.12) for i in range(21)], (s, 0, 0), RIB) for z in (zc, zt-.3)]; plate(n, x, 4.2, 6.7, zc+.36, zt-.42, BLUE2); louvre_x(x, 1.6, 3.5, zc+.45, zt-.5, RIB, s); louvre_x(x, 7.4, 9.4, zc+.45, zt-.5, RIB, s)
    for x in (X0+.55, X1-.55): [(tube([(x, y, zt), (x, y, zt+.42)], .2, STEEL), lathe((x, y, zt), U, [(0, .4), (.3, .4), (.3, 0)], RIB, 6)) for y in (Y0+.55, Y1-.55)]
    R = 3.05; revolve((PX, PY), [(zt, 1.4), (zt+.4, 1.4), (zt+.4, 0)], RIB, 56); lying(zt+.48, R, .8, CAST2, None, 8, 84); revolve((PX, PY), [(zt+1.2, .8), (zt+1.75, .8), (zt+1.75, 0)], RIB, 40); lathe((PX, PY, zt+1.75), U, [(0, .62), (.55, .62), (.55, 0)], STEEL, 6)
    # Two motors lie on the crown; each turns a small gear in an open gearbox that reaches over the edge of the ring.
    for s in (-1, 1):
        f = lambda a: PX+s*a; X = lambda a, b: sorted((f(a), f(b))); Yy = lambda a, b: sorted((PY+s*a, PY+s*b)); box(*X(2.55, 4.75), *Yy(-.75, .75), zt, zt+.34, RIB); box(*X(4.2, 4.75), *Yy(-.75, .75), zt+.3, zt+1.5, RIB); loft(*X(2.6, 4.8), *Yy(-.8, .8), .25, [(zt+1.45, 0), (zt+2.3, 0), (zt+2.6, .3)], RIB); revolve((f(3.62), PY), [(zt+.45, .48), (zt+1.33, .48)], STEEL, 28); [bar((f(3.62)+.46*math.cos(t), PY+.46*math.sin(t), zt+.48), (f(3.62)+.46*math.cos(t), PY+.46*math.sin(t), zt+1.3), .08, .08, STEEL) for t in [math.tau*i/14 for i in range(14)]]
        c = V((f(3.85), PY+s*.8, zt+1.55)); d = V((0, s, 0)); box(*X(3.2, 4.5), *Yy(1.15, 3.6), zt, zt+.75, RIB); lathe(c, d, [(0, .3), (.4, .3), (.4, .72), (.5, .8), (2.7, .8), (2.8, .72), (2.8, 0)], NAVY, 40); [bar(c+d*.55+V((math.cos(t), 0, math.sin(t)))*.84, c+d*2.65+V((math.cos(t), 0, math.sin(t)))*.84, .05, .16, NAVY) for t in [math.tau*i/20 for i in range(20)]]; lathe(c+d*2.75, d, [(0, .84), (.3, .84), (.38, .7), (.38, 0)], RIB, 40); box(*X(3.6, 4.1), *Yy(1.7, 2.5), zt+2.3, zt+2.6, RIB)
    # On the crown's free corner: a cooler for the oil and the white duct that takes the heat out of the gearbox room.
    box(8.0, 9.7, 1.5, 2.9, zt, zt+.1, RIB); loft(8.1, 9.6, 1.55, 2.85, .06, [(zt+.1, 0), (zt+1.0, 0)], PALE); revolve((8.85, 2.2), [(zt+1.0, .55), (zt+1.08, .55), (zt+1.08, .48), (zt+1.02, .48), (zt+1.02, 0)], RIB, 32); [bar((8.85-.5*math.cos(t), 2.2-.5*math.sin(t), zt+1.07), (8.85+.5*math.cos(t), 2.2+.5*math.sin(t), zt+1.07), .04, .03, STEEL) for t in [math.pi*i/4 for i in range(4)]]
    pipe([(1.35, 8.9, zt), (1.35, 8.9, zt+1.05), (3.0, 8.9, zt+1.05), (3.0, 8.9, zt)], .28, PALEF, .4)
    fence([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)], zt+.02, YEL); steps(1.5, .8, .25, zt+1.1, (0, -1))
    [box(3.1+.62*i, 3.1+.62*i+.58, .38, .85, .3, 1.5, PALE) for i in range(4)]; box(3.05, 5.63, .34, .89, .25, .36, RIB); [box(3.2+.62*i, 3.2+.62*i+.38, .35, .38, 1.1, 1.35, RIB) for i in range(4)]
    # The driver's cabin hangs on the right-hand column and looks into the mouth.
    box(7.95, 10.2, .25, Y0, 3.35, 3.55, RIB); box(8.0, 10.15, .3, Y0, 3.55, 4.4, BLUE); box(8.1, 10.05, .4, Y0, 4.4, 5.45, DARK); box(8.05, 10.1, .35, Y0, 4.4, 5.45, WGLASS); [box(x-.05, x+.05, .29, .4, 4.4, 5.45, RIB) for x in (8.05, 8.75, 9.42, 10.1)]; box(8.0, 10.15, .28, .36, 4.38, 4.48, RIB); slab_x([(.1, 5.42), (Y0, 5.62), (Y0, 5.78), (.1, 5.58)], 7.85, 10.3, RIB); studs([(8.15+.37*i, .3, z) for i in range(6) for z in (3.68, 4.25)], (0, -1, 0), BLUE); steps(7.4, .95, .25, 2.9, (0, -1)); [bar((x, Y0, 2.5), (x, .4, 3.35), .1, .12, RIB) for x in (8.2, 9.95)]
    # Bar heater docked to the side opening: a bar inside a thick copper coil goes straight onto the bed.
    box(10.55, 13.2, 3.7, 5.0, .25, 1.75, BLUE); [box(a, a+.14, 3.65, 5.05, .25, 1.82, RIB) for a in (10.5, 11.8, 13.1)]; box(10.5, 13.24, 3.65, 5.05, 1.75, 1.85, RIB); plate("y-", 3.7, 10.75, 11.7, .5, 1.6, BLUE2); plate("y-", 3.7, 12.05, 13.0, .5, 1.6, BLUE2); tube([(9.6, 4.35, 2.6), (13.3, 4.35, 2.6)], .22, HOT); helix((10.95, 4.35, 2.6), E, .48, 1.9, 9, .085, CU); [box(x-.09, x+.09, 3.8, 4.9, 1.85, 3.25, RIB) for x in (10.75, 13.0)]
    # Rubber press: six heated plates between two riveted yokes on four rods, with old air bottles beside it.
    x0, x1, y0, y1 = 12.45, 15.1, 5.6, 7.9; xm, ym = (x0+x1)/2, (y0+y1)/2
    for c, d in ((.25, 1.4), (5.1, 6.1)): box(x0-.1, x1+.1, y0-.1, y1+.1, c, d, BLUE); [box(x0-.15, x1+.15, y0-.15, y1+.15, z, z+.14, RIB) for z in (c, d-.1)]; plate("y-", y0-.1, x0+.2, x1-.2, c+.24, d-.2, BLUE2); plate("x+", x1+.1, y0+.2, y1-.2, c+.24, d-.2, BLUE2)
    [(tube([(x, y, 1.3), (x, y, 6.45)], .15, STEEL), lathe((x, y, 6.12), U, [(0, .26), (.22, .26), (.22, 0)], RIB, 6)) for x in (x0+.25, x1-.25) for y in (y0+.25, y1-.25)]; revolve((xm, ym), [(1.4, .55), (1.75, .55), (1.75, 0)], STEEL, 40); revolve((xm, ym), [(6.1, .8), (6.75, .8), (6.85, .7), (6.85, 0)], SILV, 40); studs([(xm+.66*math.cos(t), ym+.66*math.sin(t), 6.84) for t in [math.tau*i/10 for i in range(10)]], (0, 0, 1), RIB, .06, .06)
    for i in range(6): z = 1.75+.58*i; box(x0+.5, x1-.5, y0+.05, y1-.05, z, z+.2, STEEL); box(x0+.62, x1-.62, y0+.15, y1-.15, z+.2, z+.3, TYRE) if i < 5 else None; tube([(x1-.5, y1-.4, z+.1), (x1+.15, y1-.4, z+.1), (x1+.36, y1-.4, 2.6+.2*i)], .045, TYRE, .15)
    tube([(x1+.36, y1-.4, .3), (x1+.36, y1-.4, 5.0)], .12, STEEL); [(bottle(11.3, y, .4, 4.9, PALE), [band((11.3, y), .4, z, .12, RIB) for z in (1.6, 3.4)]) for y in (5.75, 6.75, 7.75)]; box(10.75, 11.85, 5.2, 8.25, .25, .55, RIB); tube([(11.3, 5.75, 5.05), (11.3, 7.75, 5.05)], .08, STEEL); pipe([(11.3, 6.95, 5.1), (11.3, 6.95, 5.75), (10.3, 6.95, 5.75)], .12, STEEL, .25); lathe((10.3, 6.95, 5.75), E, [(0, .26), (.12, .26), (.12, 0)], RIB, 20)
    # Punch line for magnetic cores: coil, straightening rolls, punch, stacks.
    c = (14.75, 1.9, 1.65); lathe((c[0], 1.35, c[2]), Nn, [(0, .45), (0, 1.12), (1.1, 1.12), (1.1, .45), (0, .45)], BRUSH, 72); [lathe((c[0], y, c[2]), Nn*s, [(0, r), (.012, r), (.012, r+.03), (0, r+.03)], RIB, 72) for y, s in ((1.35, -1), (2.45, 1)) for r in (.6, .75, .9, 1.03)]; tube([(c[0], .95, c[2]), (c[0], 2.95, c[2])], .3, RIB); [slab_y([(c[0]-.75, .25), (c[0]+.75, .25), (c[0]+.2, 1.85), (c[0]-.2, 1.85)], y, y+.18, BLUE) for y in (.95, 2.7)]
    box(13.0, 13.5, 1.4, 2.4, .25, 1.5, RIB); [tube([(13.1+.17*i, 1.35, 1.6+.12*(i % 2)), (13.1+.17*i, 2.45, 1.6+.12*(i % 2))], .07, STEEL) for i in range(3)]; bar((c[0]-.3, 1.9, c[2]-1.09), (13.5, 1.9, 1.67), 1.0, .015, BRUSH); box(10.7, 13.4, 1.45, 2.35, 1.66, 1.675, BRUSH)
    box(10.8, 12.6, 1.0, 2.8, .25, 1.6, BLUE); box(10.75, 12.65, .95, 2.85, .25, .55, RIB); [box(a, a+.42, 1.0, 2.8, 1.6, 3.0, BLUE) for a in (10.8, 12.18)]; box(10.8, 12.6, 1.0, 2.8, 2.9, 3.9, BLUE); [box(10.75, 12.65, .95, 2.85, z, z+.12, RIB) for z in (2.88, 3.84)]; plate("y-", 1.0, 11.0, 12.4, 3.08, 3.76, BLUE2, gap=.7); plate("y-", 1.0, 11.0, 12.4, .65, 1.5, BLUE2, gap=.7); box(11.25, 12.15, 1.35, 2.45, 2.0, 2.9, STEEL); wheel((12.85, 1.9, 3.3), .62, .16, CAST2, RIB, 5, .16) if 0 else None; lathe((11.2, 2.35, 4.32), E, [(0, .3), (.06, .36), (.95, .36), (1.0, .3), (1.0, 0)], NAVY, 28); box(11.3, 12.1, 2.1, 2.6, 3.95, 4.05, RIB)
    pallet(13.75, 15.6, 3.6, 4.7, WOOD); [(box(13.85+.6*i, 14.35+.6*i, 3.75, 4.5, .5, .95+.12*(i % 2), DARK), box(13.98+.6*i, 14.22+.6*i, 3.73, 4.52, .62, .85, PALEF)) for i in range(3)]
    # The hoist: a yellow beam on two dark brackets bolted to the press's columns.
    xb, zb = 13.35, 7.45
    for y in (2.35, 7.25): box(X1, xb+.35, y-.14, y+.14, zb+.32, zb+.62, RIB); bar((X1+.05, y, zb-1.35), (X1+2.0, y, zb+.34), .2, .2, RIB); box(X1, X1+.16, y-.32, y+.32, zb-1.7, zb+.8, RIB); studs([(X1+.16, y+q, z) for q in (-.22, .22) for z in (zb-1.5, zb-.9, zb-.2, zb+.65)], (1, 0, 0), STEEL, .06, .06)
    box(xb-.2, xb+.2, .7, 8.1, zb+.22, zb+.32, YEL); box(xb-.06, xb+.06, .7, 8.1, zb-.16, zb+.24, YEL); box(xb-.2, xb+.2, .7, 8.1, zb-.24, zb-.14, YEL); h = 3.6; box(xb-.28, xb+.28, h-.45, h+.45, zb-.5, zb-.28, RIB); lathe((xb, h-.55, zb-.75), Nn, [(0, .26), (1.1, .26), (1.1, 0)], ORANGE, 28); [tube([(xb+k, h, zb-.9), (xb+k, h, 3.6)], .025, DARK, 0) for k in (-.1, .1)]; box(xb-.18, xb+.18, h-.14, h+.14, 3.3, 3.62, YEL)
    lathe((xb, h-.45, 2.45), Nn, [(0, .2), (0, .48), (.9, .48), (.9, .2), (0, .2)], BRUSH, 48); tube([(xb, h-.62, 2.45), (xb, h+.62, 2.45)], .08, STEEL); [tube([(xb, h+k, 2.45), (xb, h, 3.35)], .03, DARK, 0) for k in (-.56, .56)]


BOT = lambda x, y, z0, P, s=1.: (revolve((x, y), [(z0, .3*s), (z0+.35*s, .3*s), (z0+.45*s, .2*s), (z0+.45*s, 0)], GUN, 32), [tube([a, b], .13*s, ORANGE) for a, b in zip(P, P[1:])], [lathe(V(a)-Nn*(.17*s), Nn, [(0, 0), (0, .19*s), (.34*s, .19*s), (.34*s, 0)], ORANGE if i else GUN, 24) for i, a in enumerate(P)])
def drumhead(zt, R, zd, m, trim, mm, n=6):
    """The flywheel in its round drum with a band of windows, motors round it, a bright cap on the screw."""
    revolve((PX, PY), [(zt, R), (zt+.55, R)], m, 96); revolve((PX, PY), [(zt, R+.03), (zt+.22, R+.03), (zt+.22, R)], trim, 96); revolve((PX, PY), [(zt+.55, R), (zd-.55, R)], WGLASS, 96); revolve((PX, PY), [(zt+.5, 0), (zt+.5, R-.05)], trim, 64); lying(zt+.75, R-.45, zd-zt-1.55, BRUSH, None, 8, 84)
    [bar((PX+(R+.01)*math.cos(a), PY+(R+.01)*math.sin(a), zt+.5), (PX+(R+.01)*math.cos(a), PY+(R+.01)*math.sin(a), zd-.5), .13, .13, trim) for a in [math.tau*(i+.5)/12 for i in range(12)]]; revolve((PX, PY), [(zd-.55, R), (zd-.1, R), (zd+.2, R-.3), (zd+.35, R*.45), (zd+.35, 0)], m, 96)
    revolve((PX, PY), [(zd+.3, .85), (zd+1.2, .85), (zd+1.45, .6), (zd+1.45, 0)], INOX, 56); band((PX, PY), .85, zd+.75, .14, trim)


def shell_face(zc, zt, trim, k):
    """What the two closed grades share: a raised screen of clear glass, glass in the side openings, dark strips and vents on the columns."""
    box(2.75, 7.85, Y0+.45, Y0+.5, 5.9, zc, WGLASS); [box(a-.06, a+.06, Y0+.4, Y0+.55, 5.8, zc, trim) for a in (2.8, 4.45, 6.15, 7.8)]; box(2.72, 7.88, Y0+.38, Y0+.57, 5.7, 5.9, trim)
    for x, s in ((X0, 1), (X1, -1)): box(x+s*.5, x+s*.55, Y0+2.55, 6.25, 3.9, zc, WGLASS); [box(min(x+s*.45, x+s*.6), max(x+s*.45, x+s*.6), y-.06, y+.06, 3.9, zc, trim) for y in (3.7, 4.95, 6.2)]; box(min(x+s*.45, x+s*.6), max(x+s*.45, x+s*.6), 3.62, 6.28, 3.8, 3.98, trim)
    [slab_x([(Y0-.05, 2.4), (Y0-.05, zc-.95), (Y0+.03, zc-.95), (Y0+.03, 2.4)], a, b, trim) for a, b in ((X0+k+.1, X0+k+.65), (X1-k-.65, X1-k-.1))]; louvre_x(X1, 7.0, 9.2, 3.6, 7.0); louvre_x(X0, 7.0, 9.2, 3.6, 7.0, None, -1); louvre_x(X1, 2.0, 3.0, 2.6, 7.0); [louvre(a, a+1.0, Y1, 3.6, 7.0, None, 1) for a in (X0+k+.1, X1-k-1.1)]


def g3():
    """A grey frame with white covers bolted to it. Four motors turn the ring in a barred drum; the crew works from a cabin with a loading arm on rails. Beside it the press of six rams that makes diamond from carbon."""
    rollers(0, 16, 9., GUN); [box(q, q+.8, 8.62, 9.38, .82, 1.5, PALE) for q in (11.4, 13.2)]; zc, zt = 9.0, 11.6; giant(zc, zt, GREYP, RIB, .35)
    # White covers on the grey columns and crown.
    for a in (X0+.42, X1-1.98): [plate("y-", Y0, a, a+1.56, c, d, WHITEP, RIB, .09) for c, d in ((1.95, 3.2) if a < 5 else (1.95, 3.2), (6.0, 8.0))]; [plate("y+", Y1, a, a+1.56, c, d, WHITEP, RIB, .09) for c, d in ((3.35, 5.2), (5.4, 8.0))]
    plate("y-", Y0, X0+.42, X0+1.98, 3.4, 5.8, WHITEP, RIB, .09)
    for x, s, n in ((X1, 1, "x+"), (X0, -1, "x-")):
        plate(n, x, Y0+.45, Y0+2.05, 1.95, 4.2, WHITEP, RIB, .06); louvre_x(x, Y0+.5, Y0+2.0, 4.5, 5.8, RIB, s); plate(n, x, Y0+.45, Y0+2.05, 6.1, 8.0, WHITEP, RIB, .06); plate(n, x, 6.75, 9.45, 3.35, 5.0, WHITEP, RIB, .09); louvre_x(x, 6.85, 9.35, 5.2, 6.2, RIB, s); plate(n, x, 6.75, 9.45, 6.4, 8.0, WHITEP, RIB, .09); x += s*.1
        [plate(n, x, c, d, zc+.35, zt-.35, WHITEP, RIB, .09) for c, d in ((1.6, 3.6), (7.4, 9.4))]; louvre_x(x, 3.9, 7.1, zc+.45, zt-.45, RIB, s); [box(min(x, x+s*.07), max(x, x+s*.07), q-.1, q+.1, zc, zt-.1, RIB) for q in (3.75, 7.25)]
        slab_x([(Y0+2.5, zc), (Y0+2.5, zc-1.2), (Y0+3.6, zc)], X1-.32 if s > 0 else X0+.12, X1-.12 if s > 0 else X0+.32, RIB); slab_x([(6.3, zc), (6.3, zc-1.2), (5.2, zc)], X1-.32 if s > 0 else X0+.12, X1-.12 if s > 0 else X0+.32, RIB)
    for y, s, n in ((Y0-.12, -1, "y-"), (Y1+.08, 1, "y+")): [plate(n, y, c, d, zc+.35, zt-.35, WHITEP, RIB, .09) for c, d in ((.85, 2.7), (3.1, 5.2), (5.4, 7.5), (7.9, 9.75))]; [box(x-.1, x+.1, min(y, y+s*.07), max(y, y+s*.07), zc, zt-.1, RIB) for x in (2.9, 7.7)]
    for y in (Y0+.12, Y1-.32): [slab_y([(x, zc), (x, zc-1.35), (x+s*1.25, zc)], y, y+.2, RIB) for x, s in ((X0+2.4, 1), (X1-2.4, -1))]
    loft(X0-.14, X1+.14, Y0-.16, Y1+.12, .35, [(zc, 0), (zc+.22, 0)], RIB); loft(X0-.14, X1+.14, Y0-.16, Y1+.12, .35, [(zt-.26, 0), (zt-.06, 0)], RIB)
    # The drum: a grey tub, upright bars round the turning ring, a roof of white plates between grey ribs.
    R, z1, z2, zd = 3.6, zt+.75, zt+1.95, zt+2.75; C = (PX, PY); revolve(C, [(zt, R), (z1, R), (z1, R-.12)], GREYP, 96); revolve(C, [(zt, R+.06), (zt+.2, R+.06), (zt+.2, R)], RIB, 96); revolve(C, [(z1-.14, R+.05), (z1, R+.05), (z1, R-.05)], RIB, 96); revolve(C, [(zt+.5, 0), (zt+.5, R-.1)], DARK, 64); lying(zt+.72, R-.42, 1.05, CAST2, None, 8, 84)
    [bar((PX+(R-.05)*math.cos(t), PY+(R-.05)*math.sin(t), z1-.05), (PX+(R-.05)*math.cos(t), PY+(R-.05)*math.sin(t), z2+.05), .22 if i % 6 == 0 else .07, .16 if i % 6 == 0 else .07, GREYP if i % 6 == 0 else RIB) for i, t in enumerate([math.tau*i/72 for i in range(72)])]
    revolve(C, [(z2, R-.12), (z2, R+.04), (z2+.3, R+.04), (zd, 1.25), (zd, 0)], WHITEP, 12*8); revolve(C, [(z2-.02, R+.08), (z2+.16, R+.08), (z2+.16, R)], RIB, 96)
    for i in range(12): t = math.tau*(i+.5)/12; u = V((math.cos(t), math.sin(t), 0)); o = V((PX, PY, 0)); bar(o+u*(R+.02)+U*(z2+.33), o+u*1.2+U*(zd+.03), .13, .1, GREYP); studs([o+u*q+V((-u.y, u.x, 0))*k+U*(z2+.31+(R+.04-q)/(R-1.21)*(zd-z2-.3)) for q in (3.3, 2.5, 1.7) for k in (-.17, .17)], (0, 0, 1), RIB, .05, .05)
    revolve(C, [(zd-.02, 1.25), (zd+.35, 1.25), (zd+.35, 0)], GREYP, 48); studs([(PX+1.05*math.cos(t), PY+1.05*math.sin(t), zd+.35) for t in [math.tau*i/12 for i in range(12)]], (0, 0, 1), RIB, .08, .08); lathe((PX, PY, zd+.35), U, [(0, .7), (.6, .7), (.6, 0)], STEEL, 6)
    for i in (-1, 1):
        for j in (-1, 1): c = (PX+i*3.85, PY+j*3.35); revolve(c, [(zt, .74), (zt+.3, .74), (zt+.3, .5)], RIB, 32); revolve(c, [(zt+.3, .52), (zt+1.8, .52), (zt+1.8, 0)], NAVY, 32); [bar((c[0]+.55*math.cos(t), c[1]+.55*math.sin(t), zt+.4), (c[0]+.55*math.cos(t), c[1]+.55*math.sin(t), zt+1.72), .05, .14, NAVY) for t in [math.tau*k/16 for k in range(16)]]; revolve(c, [(zt+1.75, .62), (zt+2.0, .62), (zt+2.1, .5), (zt+2.1, 0)], RIB, 32)
    fence([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)], zt+.02, GUN); steps(1.5, .72, .25, zt+1.1, (0, -1))
    # The driver's cabin and the loading arm: a carriage on two rails across the bed, a boom with tongs.
    box(7.95, 10.2, .25, Y0, 3.55, 3.75, RIB); box(8.0, 10.15, .3, Y0, 3.75, 4.55, WHITEP); box(8.1, 10.05, .4, Y0, 4.55, 5.7, DARK); box(8.05, 10.1, .35, Y0, 4.55, 5.7, WGLASS); [box(x-.05, x+.05, .29, .4, 4.55, 5.7, RIB) for x in (8.05, 9.08, 10.1)]; box(7.9, 10.25, .18, Y0, 5.7, 5.9, GREYP); steps(7.4, .95, .25, 3.1, (0, -1)); [bar((x, Y0, 2.7), (x, .4, 3.55), .1, .12, RIB) for x in (8.2, 9.95)]
    [box(2.8, 7.8, y, y+.12, 1.85, 1.97, STEEL) for y in (1.4, 2.35)]; box(3.5, 4.9, 1.3, 2.6, 1.97, 2.2, RIB); box(3.6, 4.8, 1.4, 2.5, 2.2, 3.15, GREYP); plate("y-", 1.4, 3.7, 4.7, 2.3, 3.05, WHITEP, RIB); q = V((4.2, 2.5, 2.75)); w = V((4.75, 3.65, 2.72)); tube([q, w], .16, STEEL); [bar(w+V((k, 0, 0)), w+V((k*.6, .55, 0)), .08, .2, RIB) for k in (-.28, .28)]; box(4.42, 5.08, 3.55, 3.72, 2.6, 2.85, RIB); lathe((3.7, 1.95, 3.3), E, [(0, .15), (.8, .15), (.8, 0)], NAVY, 20)
    # Heater docked to the side opening.
    box(10.6, 12.3, 5.1, 6.35, .25, 3.2, GREYP); [box(10.55, 12.35, 5.05, 6.4, z, z+.16, RIB) for z in (.25, 3.12)]; plate("y-", 5.1, 10.75, 12.15, .6, 2.95, WHITEP, RIB); box(10.25, 10.64, 5.35, 6.1, 1.95, 2.75, RIB); box(9.9, 10.3, 5.5, 5.95, 2.15, 2.5, HOT)
    # Six rams on one cube, open to see: grey castings with steel rams, on a dark base.
    c = (13.2, 2.65, 2.95); box(11.9, 14.5, 1.4, 3.9, .25, .8, RIB); sixram(c, 2.05, .77, GREYP, RIB, HOT); [bar((c[0]+i*1.1, c[1]+j*1.05, .8), (c[0]+i*.95, c[1]+j*.42, 2.3), .2, .2, RIB) for i in (-1, 1) for j in (-1, 1)]; box(10.62, 12.0, 6.4, 6.66, 3.35, 3.75, RIB); [tube([(c[0]+a, c[1]+.5, 4.95), (c[0]+a-.35, c[1]+1.5, 5.05), (11.3+a, 5.9, 4.1), (11.3+a, 6.42, 3.55)], .05, TYRE, .3) for a in (-.45, -.15, .15, .45)]
    [(bottle(10.95+.72*i, y, .31, 6.4, PALE), [band((10.95+.72*i, y), .31, z, .1, RIB) for z in (2.0, 4.4)]) for i in range(2) for y in (6.95, 7.75)]; box(10.55, 12.1, 6.55, 8.15, .25, .55, RIB); pipe([(10.95, 7.35, 6.6), (10.95, 7.35, 7.3), (10.3, 7.35, 7.3)], .11, STEEL, .2)
    # Vacuum chamber for sealed windows and coated bolts: ribbed grey plate with white covers, a round door, one large fan over its pumps.
    x0, x1, y0, y1 = 12.75, 15.75, 5.2, 8.25; loft(x0, x1, y0, y1, .35, [(.25, 0), (4.3, 0), (4.7, .4)], GREYP); loft(x0-.05, x1+.05, y0-.05, y1+.05, .35, [(.25, 0), (.65, 0)], RIB); loft(x0-.05, x1+.05, y0-.05, y1+.05, .35, [(4.1, 0), (4.3, 0)], RIB); q = (14.25, y0, 2.4); lathe(q, -Nn, [(0, 1.1), (.12, 1.1), (.12, .98), (.3, .98), (.42, .6), (.46, 0)], SILV, 48); studs([(q[0]+1.03*math.cos(t), y0-.12, q[2]+1.03*math.sin(t)) for t in [math.tau*i/16 for i in range(16)]], (0, -1, 0), RIB, .05, .06); box(12.98, 13.2, y0-.25, y0, 2.0, 2.8, RIB); lathe((q[0], y0-.46, q[2]), -Nn, [(0, .08), (.12, .08), (.12, .3), (.18, .3), (.18, 0)], RIB, 20)
    [plate("x+", x1, c, d, .85, 3.9, WHITEP, RIB, .07) for c, d in ((5.65, 6.65), (6.8, 7.8))]; plate("y+", y1, 13.2, 14.2, .85, 3.9, WHITEP, RIB, .07); louvre(14.4, 15.3, y1, 1.2, 3.4, RIB, 1); loft(x0+.45, x1-.45, y0+.5, y1-.5, .2, [(4.7, 0), (5.7, 0)], RIB); bigfan(14.25, 6.73, 5.75, .95, RIB, BRUSH, STEEL)


def oval(c, a, b, w, y0, y1, m, n=40):
    """A flat ring like a racetrack in x and z: half width a, straight half height b, band w thick."""
    P = lambda r: [(c[0]+r*math.cos(t), c[1]+(b if s else -b)+r*math.sin(t)) for s, t0 in ((1, 0), (0, math.pi)) for t in [t0+math.pi*i/n for i in range(n+1)]]; O, I = P(a), P(a-w); k = len(O)
    mesh([(x, y, z) for y in (y0, y1) for Q in (O, I) for x, z in Q], [f for i in range(k) for j in ((i+1) % k,) for f in ((i, j, 2*k+j, 2*k+i), (k+j, k+i, 3*k+i, 3*k+j), (j, i, k+i, k+j), (2*k+i, 2*k+j, 3*k+j, 3*k+i))], m); return P


def g4():
    """About 2030: the giant screw press in cut white shells. The hot isostatic press beside it, a vessel in an oval wound with steel band, is lower than its drum."""
    rollers(0, 16, 9., GUN); [box(q, q+.8, 8.62, 9.38, .82, 1.5, SMOOTH) for q in (11.4, 13.2)]; zc, zt = 9.4, 12.7; k = .85; giant(zc, zt, SMOOTH, GUN, k, q_=.45); shell_face(zc, zt, GUN, k)
    loft(X0-.22, X1+.22, Y0-.2, Y1+.03, 1.3, [(zc-.15, .55), (zc+.95, 0), (zt-.75, 0), (zt+.05, .7)], SMOOTH); loft(X0-.25, X1+.25, Y0-.23, Y1+.06, 1.3, [(zc+1.25, 0), (zc+1.6, 0)], GUN); drumhead(zt, 3.6, 16.0, SMOOTH, GUN, GUN); box(3.4, 7.2, Y0-.26, Y0-.18, zc+1.75, zc+2.3, BRUSH)
    steps(1.75, .78, .25, zt+.6, (0, -1)); BOT(3.6, 2.15, 1.85, [(3.6, 2.15, 2.45), (3.35, 2.1, 4.1), (3.9, 3.0, 5.0), (4.35, 3.85, 3.3)], 1.35); BOT(7.0, 2.15, 1.85, [(7.0, 2.15, 2.45), (7.3, 2.1, 4.0), (6.9, 3.0, 4.9), (6.4, 3.85, 3.4)], 1.35)
    # The wound oval and the vessel it holds.
    c, a, b, w, ya, yb = (13.15, 6.75), 2.45, 3.75, .75, 5.25, 7.35; P_ = oval(c, a, b, w, ya, yb, BAND)
    for r in [a-w+.09+.1*i for i in range(7)]: [tube([(x, y, z) for x, z in P_(r)]+[(P_(r)[0][0], y, P_(r)[0][1])], .016, GUN, 0) for y in (ya, yb)]
    [tube([(x, y, z) for x, z in P_(a)]+[(P_(a)[0][0], y, P_(a)[0][1])], .02, GUN, 0) for y in [ya+.18+.19*i for i in range(10)]]
    for s in (-1, 1): r = a-w-.02; slab_y([(c[0]+r*math.cos(t), c[1]+s*b+s*r*math.sin(t)) for t in [math.pi*i/24 for i in range(25)]]+[(c[0]-r, c[1]+s*(b-.5)), (c[0]+r, c[1]+s*(b-.5))], ya+.15, yb-.15, GUN)
    q = (c[0], (ya+yb)/2); z0, z1 = c[1]-b+.5, c[1]+b-.5; revolve(q, [(z0, .95), (z0+.35, .95), (z0+.35, 1.45), (z0+.75, 1.45), (z0+.75, 1.2), (z1-.75, 1.2), (z1-.75, 1.45), (z1-.35, 1.45), (z1-.35, .95), (z1, .95)], SMOOTH, 72); wound((*q, z0+.75), U, 1.25, .05, z1-z0-1.55, BAND, .15); [band(q, 1.3, z0+.75+(z1-z0-1.5)*k_, .2, GUN) for k_ in (.32, .66)]; revolve(q, [(z0+.08, .97), (z0+.28, .97)], HOT, 64)
    [box(x-.3, x+.3, ya-.3, yb+.3, .25, .85, GUN) for x in (c[0]-1.5, c[0]+1.5)]; loft(10.2, 10.85, 5.75, 6.85, .12, [(6.2, .1), (6.5, 0), (7.4, 0), (7.6, .1)], SMOOTH)
    [bottle(10.95+.74*i, 8.0, .3, 5.6, INOX if i % 2 else BRUSH) for i in range(7)]; box(10.6, 15.75, 7.68, 8.32, .25, .55, GUN); tube([(10.95, 8.0, 5.8), (15.39, 8.0, 5.8)], .07, INOX)
    # Heater for both presses, docked to the side opening; the small press of six rams stands beside it.
    loft(10.65, 12.5, 3.3, 4.75, .25, [(.25, 0), (2.9, 0), (3.2, .28)], SMOOTH); loft(10.62, 12.53, 3.27, 4.78, .25, [(.25, 0), (.6, 0)], GUN); box(10.25, 10.7, 3.7, 4.45, 1.95, 2.75, GUN); box(9.9, 10.3, 3.85, 4.3, 2.15, 2.5, HOT)
    e = (14.4, 3.75, 1.95); loft(13.6, 15.2, 2.95, 4.55, .3, [(.25, 0), (.55, 0), (.62, .06)], GUN); sixram(e, 1.22, .46, SMOOTH, GUN, HOT); [bar((e[0]+i*.6, e[1]+j*.6, .6), (e[0]+i*.5, e[1]+j*.25, 1.5), .12, .12, GUN) for i in (-1, 1) for j in (-1, 1)]
    # Diamonds grow from gas under three domes with a violet plasma.
    loft(10.7, 15.75, .45, 2.35, .3, [(.25, 0), (1.15, 0), (1.25, .08)], SMOOTH); loft(10.67, 15.78, .42, 2.38, .3, [(.25, 0), (.55, 0)], GUN)
    for i in range(3): e = (11.6+1.63*i, 1.4); revolve(e, [(1.25, .74), (1.45, .74), (1.5, .64)], GUN, 48); revolve(e, [(1.45, .62), (2.05, .62)], WGLASS, 48); revolve(e, [(2.05, .68), (2.2, .68), (2.2, .64), *[(2.2+.52*math.sin(t*math.pi/16), max(.1, .64*math.cos(t*math.pi/16))) for t in range(1, 8)], (2.72, 0)], INOX, 48); revolve(e, [(1.5, 0)]+[(1.72-.2*math.cos(t*math.pi/10), max(.001, .38*math.sin(t*math.pi/10))) for t in range(1, 10)]+[(1.92, 0)], PLASMA, 32); tube([(*e, 2.7), (*e, 3.0)], .1, GUN); box(e[0]-.2, e[0]+.2, e[1]-.15, e[1]+.15, 2.95, 3.25, GUN)


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("pad(0, 12, 0, 18)", "pad(0, 16, 0, 10)").replace("people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))", "people(*(((5.4, .6), (12.2, .7)) if G == 1 else ((6.5, .6), (13.4, .7)) if G == 2 else ((6.4, .6),) if G == 3 else ((6.4, .5),)))").replace("12-b.x, 18-b.y", "16-b.x, 10-b.y")
     .replace("(.62, -1., .60)", "FD").replace("(-.62, 1., .60)", "BD").replace("(6, 9, 9.7)", "AIMS[G-1]").replace("scale=31., w=1040, h=1300", "scale=WIDE, w=PW, h=PH").replace("scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13", "scale = max((max(a)-min(a))*max(1, h/w), (max(b)-min(b))*max(1, w/h))*1.13").replace("w=1536, h=1024, fit=True", "w=1024, h=1024, fit=True"))
