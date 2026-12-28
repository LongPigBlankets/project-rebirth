"""Draft of Drawing & Extrusion, grades 1 to 3, on 16 x 10 m. Its marks are the row of wire drums along the front and, from grade 2, the harp: a tall frame in which the wire
runs up and down over large wheels. Behind the drums stands the pipe line: a draw bench at grade 1, an extrusion press at grades 2 and 3.

    blender -b --factory-startup --python docs/plans/drawing_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/drawing_draft.py sheet OUT_FOLDER
"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/drawing"; FD, BD = (-.46, -1., .66), (.46, 1., .66); AIMS = ((8, 5, 2.6), (8, 5, 3.4), (8, 5, 5.2)); WIDE = 22.5


def seen(p, g, d=FD):
    """Where a place of the plot lies in the square picture, from 0 to 1."""
    k = math.sqrt(sum(q*q for q in d)); n = [q/k for q in d]; h = math.hypot(n[0], n[1]); r = (-n[1]/h, n[0]/h, 0); u = (n[1]*r[2]-n[2]*r[1], n[2]*r[0]-n[0]*r[2], n[0]*r[1]-n[1]*r[0]); v = [a-b for a, b in zip(p, AIMS[g])]
    return .5+sum(a*b for a, b in zip(v, r))/WIDE, .5+sum(a*b for a, b in zip(v, u))/WIDE


TEXT = (("G1, Tech Level 2", "Old draw bench for pipe, four drums for iron wire.", "Melts salvaged plastic in a home-made extruder", dict(drums=("iron wire drums", 560, 1010, (8.7, 1.6, 1.8)), bench=("draw bench", 760, 90, (8.6, 5.6, 1.5)), plastic=("melts salvaged plastic", 20, 300, (1.3, 5., 1.7)), hoist=("yellow hoists", 330, 30, (3.95, 3.2, 5.3)), window=("window joinery", 800, 940, (15., 1.6, 1.4)))),
        ("G2, Tech Level 4", "Adds a hydraulic press that pushes hot metal", "into pipe, and the harp that keeps copper wire tight", dict(drums=("copper wire drums", 520, 1010, (8.1, 1.6, 1.8)), press=("+ extrusion press", 60, 60, (6.9, 5.6, 3.3)), billet=("glowing billet", 440, 60, (8.1, 5.6, 2.55)), harp=("+ wire harp", 850, 60, (14.3, 1.5, 8.)), plastic=("plastic extruder", 20, 330, (1.3, 5., 1.9)))),
        ("G3, Tech Level 5", "Adds a curing pipe that puts rubber on cable.", "Taller harp, press behind glass, no people", dict(drums=("wire drums under glass", 520, 1010, (8.2, 1., 1.8)), press=("press behind glass", 60, 300, (7.4, 4.3, 4.2)), harp=("taller harp", 880, 30, (14.1, .9, 12.)), cure=("+ rubber curing pipe", 120, 60, (7.5, 5.7, 7.2)), plastic=("plastic extruder", 20, 980, (1.4, 3., 1.6)))))


def sheet(D):
    import shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W = 1100; H = W; o = Image.new("RGB", (W*3, H*2+350), PAPER); d = ImageDraw.Draw(o); d.text((40, 24), "Drawing & Extrusion, grades 1 to 3", font=F(56, 1), fill=INK); d.text((40, 96), "Free drafts at one scale on 16 x 10 m. The wire drums stand at the front at every grade; the pipe line runs behind them.", font=F(32), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; X = W*i; o.paste(Image.open(D/f"front_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, 155)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+345)); (D/f"plain_{g}.png").exists() and shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for t, x, y, q in tags.values():
            u, v = seen(q, i); p = (X+u*W, 155+(1-v)*H); w = d.textlength(t, F(27, 1))+24; x = min(x, W-w-12)+X; y += 155; d.line((*p, min(max(p[0], x+10), x+w-10), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+5), t, font=F(27, 1), fill="white")
        d.text((X+40, H+172), head, font=F(42, 1), fill=INK); [d.text((X+40, H+228+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H+365), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 155, X, H*2+350), fill=PAPER, width=10)
    o.resize((o.size[0]*7//10, o.size[1]*7//10), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


if "sheet" in sys.argv: sheet(Path(sys.argv[-1])); sys.exit()
C_ = (HERE/"compressor_draft.py").read_text(); R_ = (HERE/"contactor_rain_draft.py").read_text(); K_ = (HERE/"condenser_draft.py").read_text(); exec(R_[R_.index("\nOLD = "):R_.index("\ndef g1():")]); exec(C_[C_.index("\nE = V((1, 0, 0))"):C_.index("\n\nZC = 3.0\n")]); exec(K_[K_.index("\ndef rloft("):K_.index("\ndef slab_y(")])      # shapes and paints of the drafts before
CU = mat("copper wire", "c8743f", .3, .35); IRONW = mat("iron wire", "aab0b2", .34, .45); ROD = mat("rusty rod", "7a5a48", .7, .1, .3); HOT = paint("hot metal", "f07a2c", .6, 0, (1., .30, .04), 1.15); WARM = paint("cooling metal", "c9693c", .4, .2, (.85, .28, .06), .45); ORANGE = mat("robot orange", "d8702a", .5); CAST = mat("old green castings", "7d8b7a", .72, .05, .38); CAST2 = mat("old grey castings", "868c8b", .7, .1, .36); BEDW = mat("pale machine paint", "d9d9d3", .4, .05); GUN = mat("dark plate", "474d51", .5, .3); MTEAL = mat("motor teal", "3f7f80", .5, .1); WGLASS = paint("clear glass", "9fb9be", .03, 0, (.5, .7, .8), .0, .07); PVC = [mat(f"scrap plastic {i}", h, .5) for i, h in enumerate(("b9483f", "4f7f9f", "cfc7ae", "5f8f62", "c79a3c", "e3e1d8", "3f4447"))]


def slab_x(Q, x0, x1, m):
    """A flat shape in y and z, thick from x0 to x1."""
    import bmesh
    k = len(Q); o = mesh([(x, a, b) for x in (x0, x1) for a, b in Q], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def wound(c, ax, r, a0, a1, m, pitch=.075):
    """Wire wound turn beside turn on a core."""
    P = [(a0, r-.08)]
    for i in range(max(2, int((a1-a0)/pitch))): z = a0+pitch*i; P += [(z+.008, r), (z+pitch*.5, r+.036), (z+pitch-.008, r)]
    lathe(c, ax, [*P, (P[-1][0]+.005, r-.08)], m, 64)
def bull(x, y, z, r, h, m, wire, trim):
    """One drum of the wire line: skirt, wound wire, cap and hub."""
    revolve((x, y), [(z, r*.7), (z, r+.17), (z+.1, r+.17), (z+.16, r+.02), (z+h, r-.03), (z+h+.03, r+.09), (z+h+.13, r+.09), (z+h+.19, r*.82), (z+h+.19, 0)], m, 72); wound((x, y, z), U, r+.02, .17, h*.74, wire); revolve((x, y), [(z+h+.19, r*.36), (z+h+.4, r*.36), (z+h+.47, r*.22), (z+h+.47, 0)], trim, 32); [tube([at((x, y), r*.62, a, z+h+.18), at((x, y), r*.62, a, z+h+.24)], .05, trim) for a in [math.tau*i/6 for i in range(6)]]
def coil(c, R, m, n=3, k=3, t=.055):
    """A loose coil of wire lying flat."""
    [ring(c[:2], R-.13*j, R-.13*j+t*1.7, c[2]+t*1.9*i, m, t*1.6) for i in range(n) for j in range(k)]; [box(c[0]+math.cos(a)*(R-.12)-.05, c[0]+math.cos(a)*(R-.12)+.05, c[1]+math.sin(a)*(R-.12)-.05, c[1]+math.sin(a)*(R-.12)+.05, c[2]-.01, c[2]+t*1.9*n+.02, DARK) for a in (.6, 2.7, 4.8)]
def gear(c, R, w, m, n=40):
    wheel(c, R, w, m, m, 6, .3); [bar(V(c)+V((math.cos(a), 0, math.sin(a)))*(R-.04), V(c)+V((math.cos(a), 0, math.sin(a)))*(R+.11), w*.9, .11, m) for a in [math.tau*i/n for i in range(n)]]
def sash(p, u, w, h, m, t=.07, pane=False):
    """A window frame standing on p, its width along u."""
    p, u = V(p), V(u).normalized(); [bar(p+u*(w*q), p+u*(w*q)+U*h, t, t, m) for q in (0, .5, 1)]; [bar(p+U*(h*q)-u*(t/2), p+U*(h*q)+u*(w+t/2), t, t, m) for q in (0, .55, 1)]
def rollers(x0, x1, y, m, z=.8, w=.9):
    """A roller table along the back edge, where stock comes in and goods go out."""
    [box(x0, x1, y+s*w/2-.05, y+s*w/2+.05, z-.2, z, m) for s in (-1, 1)]; n = max(2, int((x1-x0)/.32)); [tube([(x0+(x1-x0)*(i+.5)/n, y-w/2, z-.06), (x0+(x1-x0)*(i+.5)/n, y+w/2, z-.06)], .06, STEEL) for i in range(n)]; [box(x-.05, x+.05, y+s*w/2-.05, y+s*w/2+.05, .25, z-.2, m) for x in [x0+.25+(x1-x0-.5)*i/max(1, round((x1-x0)/2.)) for i in range(max(1, round((x1-x0)/2.))+1)] for s in (-1, 1)]
def chunks(x0, x1, y0, y1, z, n, seed=3, s=.13):
    e = random.Random(seed)
    for i in range(n): a, b = e.uniform(x0, x1), e.uniform(y0, y1); t = e.uniform(.5, 1.2)*s; o = box(-t, t, -t*.7, t*.7, -t*.5, t*.5, PVC[i % len(PVC)]); o.location = (a, b, z+e.uniform(-.05, .1)); o.rotation_euler = (e.uniform(-.6, .6), e.uniform(-.6, .6), e.uniform(0, 3))
def arc(x, y, z, R, a0, a1, n=24): return [(x+R*math.cos(math.radians(a0+(a1-a0)*i/n)), y, z+R*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def harp(x, ys, zb, zt, Rb, Rt, m, trim, wire, w=.013, mast=(.3, .46)):
    """The wire's store: a fixed wheel on top, a sliding one below, and between them the strands. The lower wheel moves up and down and keeps the wire tight."""
    ym, h = (ys[0]+ys[-1])/2, (ys[-1]-ys[0])/2; W = 2*h+.2; wheel((x, ym, zt), Rt, W, trim, STEEL, 8, .2); wheel((x, ym, zb), Rb, W, trim, STEEL, 6, .2)
    for y in ys: tube(arc(x, y, zt, Rt+.02, 0, 180), w, wire, .05); tube(arc(x, y, zb, Rb+.02, 180, 360), w, wire, .05); [tube([(x+s*(Rb+.02), y, zb), (x+s*(Rt+.02), y, zt)], w, wire) for s in (-1, 1)]
    for s in (-1, 1): y = ym+s*(h+.42); lathe((x, y-s*.24, zt), Nn*s, [(-.05, .15), (.2, .15), (.2, .3), (.62, .3), (.62, 0)], trim, 32); box(x-.24, x+.24, y-.2, y+.2, zb-.24, zb+.24, trim)
    return ym-h-.42, ym+h+.42


def g1():
    """Salvage: castings in many old paints, timber posts, iron wire, and an extruder made of oven parts."""
    rollers(0, 16, 9., RUST); [tube([(1.2, y, .87), (4.4, y, .87)], .07, ROD) for y in (8.75, 8.92, 9.09, 9.26)]; coil((6.4, 9.0, .82), .42, ROD, 4); coil((10.2, 9., .82), .42, IRONW, 4); coil((11.3, 9., .82), .42, IRONW, 4); [tube([(12.4, y, z), (15.4, y, z)], .075, STEEL) for y, z in ((8.8, .88), (8.97, .88), (9.14, .88), (8.88, 1.03), (9.05, 1.03))]
    loft(4., 11.5, 1.4, 3.2, .1, [(.25, 0), (.4, 0), (.4, .06), (.95, .06), (1.05, .12)], CAST); [box(x-.42, x+.42, 1.42, 1.48, .5, .88, q) for x, q in zip((4.95, 6.8, 8.65, 10.5), (FADE[1], RUST, FADE[0], FADE[3]))]
    X = (4.95, 6.8, 8.65, 10.5); yw = 2.3-.74; [bull(x, 2.3, 1.05, .7, .95, q, IRONW, RUST) for x, q in zip(X, (FADE[3], FADE[1], FADE[6], FADE[4]))]; tube([(3.2, yw, 1.55), (10.5, yw, 1.55)], .02, IRONW); [(box(x-.2, x+.2, yw-.13, yw+.2, 1.02, 1.8, FADE[0] if i % 2 else FADE[5]), lathe((x-.21, yw, 1.55), E, [(0, .11), (.42, .11)], DARK, 24)) for i, x in enumerate((4.05, 5.87, 7.72, 9.57))]
    revolve((3.2, 2.3), [(.25, .5), (.45, .5), (.45, .2), (.6, .2), (.6, 0)], RUST, 24); wound((3.2, 2.3, .5), U, .46, .1, 1.0, ROD, .1); tube([(3.2, 2.3, .5), (3.2, 2.3, 1.75)], .06, RUST)
    # The wire goes over an old mine wheel, which keeps it tight, into a cut-down oil drum.
    [box(12.6, 12.8, y-.1, y+.1, .25, 4.9, WOOD) for y in (1.05, 2.05)]; box(12.55, 12.85, .85, 2.25, 4.9, 5.05, WOOD); [bar((12.7+s*.95, y, .35), (12.7+s*.06, y, 1.9), .13, .13, WOOD) for s in (-1, 1) for y in (1.05, 2.05)]; [box(11.65, 13.75, y-.09, y+.09, .25, .4, WOOD) for y in (1.05, 2.05)]
    wheel((12.7, yw, 4.0), .85, .18, FADE[5], RUST, 6, .16); tube([(12.7, .95, 4.), (12.7, 2.15, 4.)], .06, STEEL); tube([(10.5, yw, 1.55), (11.83, yw, 1.55), *arc(12.7, yw, 4., .87, 180, 0), (13.57, yw, 1.1)], .02, IRONW, .25); revolve((13.57, yw), [(.25, .36), (1.1, .36), (1.1, .32), (.5, .32)], FADE[1], 40); lathe((11.95, yw-.1, 1.67), Nn, [(0, 0), (0, .13), (.2, .13), (.2, 0)], RUST, 24)
    # Draw bench: the carriage hangs on a chain and pulls the pipe through the die.
    for y in (5.05, 6.05): box(3.3, 13., y-.1, y+.1, .82, 1.06, RUST); [box(x-.1, x+.1, y-.13, y+.13, .25, .82, CAST2) for x in (6.6, 8.6, 10.6, 12.4)]
    [box(x-.06, x+.06, 5.0, 6.1, .5, .64, RUST) for x in (6.6, 8.6, 10.6, 12.4)]; loft(4.45, 5.4, 4.4, 6.7, .1, [(.25, -.1), (.5, -.1), (.55, 0), (2.25, 0), (2.5, .2)], CAST); [box(x, y, 4.36, 4.42, a, b, q) for x, y, a, b, q in ((4.62, 5.22, .8, 1.9, FADE[1]),)]; [lathe((x, 5.55, 1.45), E*s, [(0, .5), (.12, .5), (.2, .3), (.2, .1)], RUST, 40) for x, s in ((5.4, 1), (4.45, -1))]; [tube([(x+.02*s, 5.55+.4*math.cos(a), 1.45+.4*math.sin(a)), (x+.17*s, 5.55+.4*math.cos(a), 1.45+.4*math.sin(a))], .04, STEEL) for x, s in ((5.4, 1), (4.45, -1)) for a in [math.tau*i/8 for i in range(8)]]
    tube([(2.75, 5.55, 1.45), (4.4, 5.55, 1.45)], .13, ROD); tube([(5.4, 5.55, 1.45), (9.3, 5.55, 1.45)], .09, STEEL); loft(9.2, 10.3, 5.05, 6.05, .08, [(1.06, 0), (1.5, 0), (1.7, .16)], GUN); box(9.05, 9.3, 5.35, 5.75, 1.25, 1.65, RUST); [lathe((x, y, 1.12), Nn, [(-.09, 0), (-.09, .16), (.09, .16), (.09, 0)], STEEL, 24) for x in (9.4, 10.1) for y in (5.02, 6.08)]
    for i in range(36): x = 5.6+.21*i; box(x, x+.17, 5.5 if i % 2 else 5.47, 5.6 if i % 2 else 5.63, .9, .98, DARK) if not 9.1 < x < 10.2 else None
    bar((10.3, 5.55, 1.3), (10.9, 5.55, .96), .08, .08, STEEL); gear((13.3, 7.45, 1.95), 1.45, .3, GUN); tube([(13.3, 4.6, 1.95), (13.3, 7.8, 1.95)], .12, STEEL); lathe((13.3, 5.4, 1.95), Nn, [(0, 0), (0, .95), (.3, .95), (.3, 0)], RUST, 14); [(slab_y_((12.6, 14.0), y-.12, y+.12, CAST), lathe((13.3, y-.2, 1.95), Nn, [(0, 0), (0, .26), (.4, .26), (.4, 0)], RUST, 32)) for y in (4.75, 6.75)]
    lathe((15.05, 4.35, 1.35), Nn, [(0, .3), (0, .62), (.1, .72), (2.1, .72), (2.2, .62), (2.2, 0)], FADE[1], 48); [lathe((15.05, 4.35, 1.35), Nn, [(a, .72), (a, .77), (a+.05, .77), (a+.05, .72)], FADE[1], 48) for a in [.35+.14*i for i in range(11)]]; lathe((15.05, 4.3, 1.35), Nn, [(0, 0), (0, .32), (.06, .32)], DARK, 32); box(14.45, 15.65, 4.6, 6.3, .25, .72, CAST2); tube([(15.05, 6.5, 1.35), (15.05, 7.7, 1.35)], .09, STEEL); gear((15.05, 7.45, 1.35), .42, .3, GUN, 13); box(14.75, 15.35, 6.85, 7.1, .25, 1.35, CAST2); box(14.7, 15.4, 5., 5.6, 2.02, 2.25, RUST)
    # Rack of finished pipe between the bench and the back edge.
    [(box(x-.07, x+.07, 7.1, 7.18, .25, 1.9, WOOD), box(x-.07, x+.07, 7.95, 8.03, .25, 1.9, WOOD), box(x-.06, x+.06, 7.1, 8.03, .7, .82, WOOD), box(x-.06, x+.06, 7.1, 8.03, 1.3, 1.42, WOOD)) for x in (5.4, 7.7, 10.)]; [tube([(5.0, 7.27+.15*i, z+.07), (10.4, 7.27+.15*i, z+.07)], .065, q) for z, q, k in ((.82, STEEL, 5), (1.42, ROD, 3), (1.56, ROD, 2)) for i in range(k)]
    # The home-made extruder: scrap goes into an old silo cone, a screw pushes it through a pipe with oven elements round it, two bars cool in a bath tub.
    x = 1.3; loft(.7, 1.9, 7.0, 7.95, .08, [(.25, 0), (1.95, 0), (2.05, .1)], CAST2); motor_((x, 7.5, 2.1), .28, .7, FADE[6]); lathe((x, 7.0, 1.5), -Nn, [(0, .42), (.16, .42), (.16, .22), (3.2, .22), (3.2, .34), (3.5, .34), (3.6, .16), (3.6, 0)], RUST, 40); [(lathe((x, y, 1.5), -Nn, [(0, .22), (0, .36), (.34, .36), (.34, .22)], q, 40), box(x-.09, x+.09, y-.28, y-.06, 1.84, 1.98, BRASS)) for y, q in ((6.0, FADE[0]), (5.45, FADE[5]), (4.9, FADE[2]), (4.35, FADE[3]))]
    tube([(x+.12, 7.05, 2.0), (x+.3, 6.0, 2.02), (x+.3, 4.4, 2.02)], .03, DARK); revolve((x, 6.55), [(1.66, .17), (1.8, .17), (2.4, .62), (3.15, .64), (3.15, .58), (2.4, .56)], FADE[4], 40); chunks(x-.38, x+.38, 6.2, 6.9, 3.02, 34); [box(x+s*.42-.05, x+s*.42+.05, y-.05, y+.05, .25, 1.35, RUST) for s in (-1, 1) for y in (6.3, 4.1)]; [box(x-.5, x+.5, y-.06, y+.06, 1.18, 1.3, RUST) for y in (6.3, 4.1)]
    loft(.75, 1.85, 3.05, 4.0, .02, [(2.25, 0), (2.4, 0), (3.0, .4)], CORR); tube([(x, 3.52, 2.95), (x, 3.52, 6.6)], .13, RUST); revolve((x, 3.52), [(6.62, .3), (6.85, .02)], RUST, 20); [tube([(x+a, 3.52+b, 6.5), (x+a, 3.52+b, 6.68)], .02, RUST) for a, b in ((.12, 0), (-.12, 0))]; [bar((a, b, .25), (a, b, 2.3), .07, .07, RUST) for a in (.8, 1.8) for b in (3.1, 3.95)]
    loft(.72, 1.88, .7, 2.9, .4, [(.5, .3), (.62, .16), (1.12, .02), (1.18, -.05), (1.18, .06), (1.0, .07)], CREAM[2]); loft(.72, 1.88, .7, 2.9, .4, [(1.0, .1), (1.04, .1)], WATER); [tube([(a, b, .25), (a, b, .6)], .06, RUST) for a in (1.05, 1.55) for b in (1.15, 2.45)]; [tube([(x+q, 3.4, 1.5), (x+q, 2.75, 1.12), (x+q, .8, 1.09)], .05, m, .3) for q, m in ((-.16, PVC[5]), (.16, PVC[6]))]; [tube([(2.15+.14*i, .7, z), (2.15+.14*i, 2.9, z)], .05, PVC[5 if (i+j) % 2 else 6]) for j, z in enumerate((.42, .52)) for i in range(3)]; [box(2.05, 2.6, y-.05, y+.05, .25, .37, WOOD) for y in (1.1, 2.5)]
    [box(2.45, 3.75, a, b, .25, .95, PLANK) for a, b in ((6.95, 7.02), (7.95, 8.02))]; [box(a, b, 6.95, 8.02, .25, .95, PLANK) for a, b in ((2.45, 2.52), (3.68, 3.75))]; box(2.5, 3.7, 7.0, 7.97, .3, .78, DARK); chunks(2.62, 3.58, 7.1, 7.88, .86, 60, 5, .15)
    # Two hoists: timber posts, yellow beams.
    for x, h in ((3.95, 3.4), (11.75, 5.6)): [box(x-.12, x+.12, y-.12, y+.12, .25, 5.2, WOOD) for y in (.55, 8.25)]; box(x-.09, x+.09, .3, 8.45, 5.32, 5.38, YEL); box(x-.09, x+.09, .3, 8.45, 5.56, 5.62, YEL); box(x-.03, x+.03, .3, 8.45, 5.38, 5.56, YEL); [box(x-.16, x+.16, y-.2, y+.2, 5.18, 5.32, RUST) for y in (.55, 8.25)]; [bar((x, a, 4.3), (x, b, 5.25), .1, .1, WOOD) for a, b in ((.6, 1.5), (8.2, 7.3))]; box(x-.2, x+.2, h-.25, h+.25, 4.86, 5.28, YEL); [tube([(x, h+q, 4.9), (x, h+q, 3.4)], .015, DARK) for q in (-.06, .06)]; box(x-.08, x+.08, h-.1, h+.1, 3.15, 3.42, RUST)
    # Joinery: a bench with wooden window frames.
    box(14.25, 15.7, .55, 2.7, 1.0, 1.1, PLANK); [box(a-.06, a+.06, b-.06, b+.06, .25, 1.0, WOOD) for a in (14.4, 15.55) for b in (.7, 2.55)]; o = V((14.4, .75, 1.14)); [bar(o+V((a, 0, 0)), o+V((a, 1.6, 0)), .08, .07, STAVE) for a in (0, .55, 1.1)]; [bar(o+V((0, b, 0)), o+V((1.1, b, 0)), .08, .07, STAVE) for b in (0, .8, 1.6)]; [sash((14.35, 3.0+.17*i, .25), E, 1.2, 1.7, (PLANK, STAVE, WOOD)[i % 3]) for i in range(4)]
def slab_y_(X, y0, y1, m): x0, x1 = X; xm = (x0+x1)/2; Q = [(x0, .25), (x1, .25), (xm+.22, 1.85), (xm-.22, 1.85)]; return mesh([(a, y, b) for y in (y0, y1) for a, b in Q], [(0, 1, 2, 3), (7, 6, 5, 4)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], m)


def g2():
    """New machinery, plated in white and dark grey. The press pushes a hot billet through a die; the harp stands at the front corner."""
    rollers(0, 1.5, 9., GUN); rollers(14.5, 16, 9., GUN); loft(1.3, 14.7, 8.15, 9.8, .3, [(.25, 0), (2.1, 0), (2.7, .5)], BEDW); loft(1.27, 14.73, 8.12, 9.83, .3, [(.25, 0), (.6, 0)], GUN); [box(a, b, 8.55, 9.45, .62, 1.5, DARK) for a, b in ((1.22, 1.34), (14.66, 14.78))]; [box(8.0+.62*i, 8.4+.62*i, 9.82, 9.87, 2.0, 2.9, GUN if i else HOT) for i in range(1)]; [(box(a, b, 9.83, 9.88, .75, 2.05, BRUSH), box(a+.1, a+.16, 9.87, 9.92, 1.2, 1.5, DARK)) for a, b in ((4.3, 5.1), (11.0, 11.8))]; box(9.2, 9.5, 9.83, 9.88, 1.4, 1.7, YEL); [(box(x-.5, x+.5, y-.02, y+.02, .95, 1.7, GUN), [box(x-.46, x+.46, y-.04, y+.04, z, z+.03, STEEL) for z in (1.05, 1.2, 1.35, 1.5)]) for x in (3.4, 5.6, 12.6) for y in (8.12, 9.83)]
    loft(6.9, 10.3, 7.7, 9.84, .35, [(.25, 0), (3.5, 0), (4.1, .5)], GUN); [box(7.1+.62*i, 7.5+.62*i, 7.66, 7.72, 2.0, 3.1, HOT) for i in range(5)]; [bar((7.0+.62*i, 7.64, 1.95), (7.0+.62*i, 7.64, 3.15), .09, .06, STEEL) for i in range(6)]; [tube([(x, 9.0, 4.0), (x, 9.0, 5.2)], .2, INOX) for x in (7.8, 9.4)]; [revolve((x, 9.), [(5.2, .27), (5.3, .27), (5.45, .1), (5.45, 0)], GUN, 32) for x in (7.8, 9.4)]
    yc, z = 5.75, 2.4; loft(4.5, 5.5, 4.2, 7.3, .28, [(.25, 0), (3.8, 0), (4.1, .25)], GUN); loft(9.9, 10.9, 4.1, 7.4, .28, [(.25, 0), (4.0, 0), (4.35, .28)], GUN); box(5.4, 14.6, 4.7, 6.8, .25, .85, BEDW); box(5.4, 10., 4.66, 6.84, .7, .8, GUN)
    for a in (-1, 1):
        for b in (-1, 1): p = (yc+a*1.16, z+b*1.2); tube([(4.2, *p), (11.2, *p)], .16, INOX); [lathe((x, *p), E*s, [(0, .3), (.22, .3), (.22, 0)], STEEL, 6) for x, s in ((4.5, -1), (10.9, 1))]
    lathe((6.05, yc, z), E, [(0, .3), (0, .98), (.1, 1.05), (1.35, 1.05), (1.45, .98), (1.45, .3)], INOX, 72); [lathe((6.05, yc, z), E, [(a, 1.05), (a, 1.12), (a+.14, 1.12), (a+.14, 1.05)], GUN, 72) for a in (.2, 1.08)]; box(6.1, 7.4, yc-.75, yc+.75, .85, 1.5, GUN); lathe((5.5, yc, z), E, [(0, .62), (.3, .62), (.3, .3), (.55, .3)], STEEL, 48)
    lathe((7.68, yc, z), E, [(0, 0), (0, .3), (.85, .3), (.85, 0)], HOT, 40); [box(7.8+.5*i, 7.92+.5*i, yc-.36, yc+.36, z-.42, z-.3, STEEL) for i in (0, 1)]; bar((8.1, 7.7, 1.5), (8.1, yc+.2, z-.42), .3, .22, YEL); lathe((8.68, yc, z), E, [(0, 0), (0, .24), (.5, .24), (.5, .85), (.82, .85), (.82, .5), (1.25, .5)], INOX, 48); box(9.15, 9.5, yc-1.4, yc+1.4, z-.3, z+.3, GUN)
    lathe((10.9, yc, z), E, [(0, 1.2), (.15, 1.2), (.15, 1.12), (2.5, 1.12), (2.5, 1.24), (2.85, 1.24), (2.95, 1.1), (3.2, .5), (3.2, 0)], BEDW, 72); [lathe((10.9, yc, z), E, [(a, 1.12), (a, 1.17), (a+.12, 1.17), (a+.12, 1.12)], GUN, 72) for a in (.7, 1.6)]; [tube([(13.75, yc+1.05*math.cos(a), z+1.05*math.sin(a)), (13.84, yc+1.05*math.cos(a), z+1.05*math.sin(a))], .05, STEEL) for a in [math.tau*i/14 for i in range(14)]]
    # The oil tank and its pumps on a deck over the press cylinder.
    zd = 4.35; box(10.95, 15.6, 4.15, 7.45, zd-.14, zd, GRATE); [box(10.95, 15.6, y-.09, y+.09, zd-.36, zd-.14, GUN) for y in (4.24, 7.36)]; [box(15.36, 15.56, y-.1, y+.1, .25, zd-.36, GUN) for y in (4.25, 7.35)]; fence([(11., 4.2), (14.6, 4.2)], zd, YEL); fence([(15.2, 4.2), (15.55, 4.2), (15.55, 7.4), (11., 7.4)], zd, YEL); steps(14.9, 4.02, .25, zd+1.1, (0, -1))
    drum((11.2, 6.45, zd+1.0), (14.9, 6.45, zd+1.0), .72, BEDW, GUN, .3); [box(x-.12, x+.12, 6.0, 6.9, zd, zd+.5, GUN) for x in (12., 14.1)]; [(box(x-.28, x+.28, 4.65, 5.25, zd, zd+.2, GUN), motor_((x, 4.95, zd+.32), .22, .62, MTEAL), tube([(x, 5.2, zd+.25), (x, 5.75, zd+.25), (x, 5.75, zd+.95)], .07, INOX, .15)) for x in (11.6, 12.5, 13.4)]; pipe([(14.55, 6.45, zd+.35), (14.55, 6.45, z), (14.55, yc, z), (14.08, yc, z)], .15, INOX, .3); pipe([(10.4, 5.2, 4.3), (10.4, 5.2, 5.0), (11.6, 5.2, 5.0)], .1, INOX, .25)
    # Finished pipe runs out to the west over rollers.
    box(2.75, 4.45, 5.25, 6.25, .9, 1.1, GUN); [tube([(2.85+.3*i, 5.2, 1.18), (2.85+.3*i, 6.3, 1.18)], .07, STEEL) for i in range(6)]; [box(x-.07, x+.07, y-.07, y+.07, .25, .9, GUN) for x in (2.9, 4.2) for y in (5.3, 6.2)]; tube([(4.5, yc, z), (3.6, yc, z), (2.7, yc, z)], .12, WARM); box(2.6, 2.95, yc-.3, yc+.3, 1.3, 2.75, BEDW); [tube([(2.75, 5.35+.2*i, 1.33), (4.4, 5.35+.2*i, 1.33)], .08, CU if i < 3 else STEEL) for i in range(5)]
    # Wire line under clear guards.
    loft(3.9, 12.5, 1.15, 3.35, .15, [(.25, 0), (1.0, 0), (1.1, .08)], BEDW); loft(3.87, 12.53, 1.12, 3.38, .15, [(.25, 0), (.5, 0)], GUN); [box(4.2+1.6*i, 5.3+1.6*i, 1.1, 1.16, .56, .9, GUN) for i in range(5)]
    X = [4.75+1.6*i for i in range(5)]; yw = 2.3-.62; [bull(x, 2.3, 1.1, .58, .95, INOX, CU, GUN) for x in X]; tube([(3.4, yw, 1.55), (13.3, yw, 1.55)], .02, CU); [(box(x-.17, x+.17, yw-.14, yw+.18, 1.08, 1.8, BEDW), lathe((x-.18, yw, 1.55), E, [(0, .1), (.36, .1)], GUN, 24)) for x in [3.98, *[x+.8 for x in X]]]
    [box(x-.04, x+.04, 1.16, 1.24, 1.05, 2.75, GUN) for x in [3.95+2.12*i for i in range(5)]]; box(3.9, 12.5, 1.15, 1.25, 2.7, 2.8, GUN); box(3.95, 12.45, 1.19, 1.21, 1.1, 2.7, WGLASS); [box(x-.04, x+.04, 3.24, 3.32, 1.05, 2.75, GUN) for x in (3.95, 8.2, 12.4)]; box(3.9, 12.5, 3.23, 3.33, 2.7, 2.8, GUN); [box(x-.04, x+.04, 1.2, 3.3, 2.7, 2.78, GUN) for x in (3.95, 8.2, 12.42)]
    revolve((3.2, 2.3), [(.25, .55), (.5, .55), (.5, 0)], GUN, 40); wound((3.2, 2.3, .5), U, .5, .05, 1.1, CU, .1)
    # The harp.
    ys = [1.66+.17*i for i in range(8)]; a, b = harp(14.3, ys, 2.5, 8.2, .8, 1.0, BEDW, GUN, CU, .016)
    for y in (a, b): loft(14.05, 14.55, y-.16, y+.16, .06, [(.25, 0), (8.9, 0)], BEDW); box(14.53, 14.6, y-.07, y+.07, 1.2, 6.4, GUN); box(13.2, 15.4, y-.14, y+.14, .25, .5, GUN); [bar((14.3+s*1.0, y, .45), (14.3+s*.22, y, 1.9), .14, .14, BEDW) for s in (-1, 1)]
    loft(13.95, 14.65, a-.22, b+.22, .1, [(8.9, 0), (9.2, 0), (9.35, .1)], GUN); box(13.1, 13.36, 1.5, 2.9, 1.2, 1.9, GUN); [box(14.0, 14.6, b, 4.2, z_, z_+.2, GUN) for z_ in (4.05,)]
    # Plastic extruder on the west side, with a steel hopper and a covered water trough.
    x = 1.3; loft(.6, 2., 6.9, 7.95, .15, [(.25, 0), (2.1, 0), (2.35, .2)], BEDW); loft(.57, 2.03, 6.87, 7.98, .15, [(.25, 0), (.55, 0)], GUN); motor_((x, 7.45, 2.35), .3, .75, MTEAL); lathe((x, 6.9, 1.55), -Nn, [(0, .46), (.18, .46), (.18, .33), (3.1, .33), (3.1, .42), (3.4, .42), (3.5, .2), (3.5, 0)], INOX, 48); [lathe((x, y, 1.55), -Nn, [(0, .33), (0, .4), (.3, .4), (.3, .33)], GUN, 48) for y in (5.9, 5.35, 4.8, 4.25)]
    revolve((x, 6.35), [(1.85, .17), (2.05, .17), (2.6, .6), (4.2, .6), (4.4, .45), (4.4, 0)], INOX, 48); band((x, 6.35), .6, 3.6, .1, GUN); band((x, 6.35), .6, 2.7, .1, GUN); [box(x+s*.62-.06, x+s*.62+.06, y-.06, y+.06, .25, 2.8, GUN) for s in (-1, 1) for y in (6.0, 6.7)]; [box(x+s*.4-.07, x+s*.4+.07, 4.3, 4.44, .25, 1.4, GUN) for s in (-1, 1)]; box(x-.5, x+.5, 4.28, 4.46, 1.1, 1.24, GUN)
    loft(.8, 1.8, .6, 3.2, .06, [(.7, 0), (1.35, 0), (1.35, .07), (1.2, .07)], INOX); loft(.88, 1.72, .68, 3.12, .02, [(1.18, 0), (1.2, 0)], WATER); [box(a-.05, a+.05, b-.05, b+.05, .25, .7, GUN) for a in (.9, 1.7) for b in (.8, 3.0)]; [tube([(x+q, 3.45, 1.55), (x+q, 3.0, 1.26), (x+q, .7, 1.24)], .045, m, .2) for q, m in ((-.2, PVC[5]), (0, PVC[6]), (.2, PVC[5]))]
    loft(.85, 1.75, 2.95, 3.75, .06, [(2.3, 0), (2.45, 0), (2.9, .28)], INOX); tube([(x, 3.35, 2.85), (x, 3.35, 5.0)], .13, INOX); revolve((x, 3.35), [(5.0, .19), (5.08, .19), (5.2, .05), (5.2, 0)], GUN, 24); [bar((a, 3.7, .25), (a, 3.7, 2.35), .07, .07, GUN) for a in (.88, 1.72)]
    pipe([(x, 8.75, 2.6), (x, 8.75, 5.0), (x, 6.35, 5.0), (x, 6.35, 4.4)], .12, INOX, .4)
    # Aluminium window frames with a thermal break, in a rack beside the trough.
    [sash((2.35, .55+.2*i, .32), E, 1.1, 1.75, (STEEL, BEDW)[i % 2], .06) for i in range(5)]; [box(2.25, 3.55, y-.05, y+.05, .25, .33, GUN) for y in (.55, 1.35)]
    loft(12.7, 14.4, 7.55, 8.1, .05, [(.25, 0), (2.5, 0)], BEDW); [box(12.78+.54*i, 13.24+.54*i, 7.52, 7.56, .5, 2.35, BEDW) for i in range(3)]; [box(13.12+.54*i, 13.16+.54*i, 7.49, 7.53, 1.2, 1.6, DARK) for i in range(3)]; box(4.9, 5.2, 4.14, 4.2, 2.6, 2.9, YEL)


def g3():
    """Driverless, about 2030: a ribbed white hall with one glass bay over the press, drums in a glass gallery, a tall harp, and the curing pipe that sweeps down over the roof."""
    HALL = [(3.75, .25), (3.75, 3.3), (4.95, 5.4), (7.7, 5.4), (8.3, 4.3), (9.8, 3.2), (9.8, .25)]; big = lambda d: [(a+(d if a > 6 else -d), b+(d if b > 1 else 0)) for a, b in HALL]
    rollers(0, 3.1, 9., GUN); rollers(14.4, 16, 9., GUN); [slab_x(HALL, a, b, SMOOTH) for a, b in ((3.0, 5.2), (9.9, 12.3))]; [slab_x(big(.09), a, b, GUN) for a, b in ((2.9, 3.14), (5.16, 5.5), (9.6, 9.94), (12.2, 12.42))]; [box(a, b, 3.68, 3.8, .25, .8, GUN) for a, b in ((3.1, 5.2), (9.9, 12.2))]; box(2.86, 2.92, 8.5, 9.5, .62, 1.6, DARK); [box(a, b, 3.71, 3.77, 1.2, 2.6, BRUSH) for a, b in ((3.5, 4.0), (4.1, 4.6))]
    # Glass bay with the press.
    slab_x([(3.8, .25), (3.8, .9), (9.75, .9), (9.75, .25)], 5.4, 9.7, GUN); slab_x([(7.6, .9), (7.6, 5.36), (7.7, 5.4), (8.3, 4.3), (9.8, 3.2), (9.8, .9)], 5.4, 9.7, SMOOTH); slab_x([(6.6, 5.28), (6.6, 5.4), (7.7, 5.4), (7.7, 5.28)], 5.4, 9.7, SMOOTH); Q = [(3.78, .9), (3.78, 3.3), (4.95, 5.36), (6.6, 5.36)]
    for (a, b), (c, d) in zip(Q, Q[1:]):
        mesh([(x, *p) for x in (5.5, 9.6) for p in ((a, b), (c, d))], [(0, 1, 3, 2)], WGLASS); [bar((x, a, b), (x, c, d), .08, .1, GUN) for x in (6.52, 7.55, 8.58)]
    [box(5.5, 9.6, a-.05, a+.05, b-.05, b+.05, GUN) for a, b in Q]; bar((5.5, 4.36, 4.33), (9.6, 4.36, 4.33), .07, .09, GUN)
    yc, z = 5.7, 2.95; loft(5.6, 6.2, 4.5, 6.9, .2, [(.9, 0), (4.4, 0), (4.6, .2)], GUN); lathe((6.4, yc, z), E, [(0, .3), (0, .85), (.1, .92), (1.0, .92), (1.1, .85), (1.1, .3)], INOX, 64); lathe((6.4, yc, z), E, [(.45, .92), (.45, .99), (.65, .99), (.65, .92)], GUN, 64); [tube([(6., yc+a, z+b), (9.6, yc+a, z+b)], .14, INOX) for a in (-.98, .98) for b in (-1.0, 1.0)]; lathe((7.65, yc, z), E, [(0, 0), (0, .29), (.8, .29), (.8, 0)], HOT, 40); lathe((8.6, yc, z), E, [(0, 0), (0, .24), (.3, .24), (.3, .8), (.55, .8), (.55, .5), (1.1, .5)], INOX, 48)
    bot = lambda x, y, z0, P, s=1.: (revolve((x, y), [(z0, .3*s), (z0+.35*s, .3*s), (z0+.45*s, .2*s), (z0+.45*s, 0)], GUN, 32), [tube([p, q], .13*s, ORANGE) for p, q in zip(P, P[1:])], [lathe(V(p)-Nn*(.17*s), Nn, [(0, 0), (0, .19*s), (.34*s, .19*s), (.34*s, 0)], ORANGE if i else GUN, 24) for i, p in enumerate(P)]); bot(8.05, 4.35, .9, [(8.05, 4.35, 1.4), (7.75, 4.4, 2.5), (8.05, 4.9, 3.5), (8.05, 5.4, 3.35)]); box(5.5, 9.6, 7.5, 7.6, .9, 5.2, BRUSH); [box(5.8+.9*i, 6.4+.9*i, 7.46, 7.5, 1.6, 2.5, HOT) for i in range(4)]
    # Drums in a glass gallery along the front.
    loft(3.0, 12.1, .85, 3.25, .3, [(.25, 0), (.95, 0), (1.02, .05)], SMOOTH); loft(2.97, 12.13, .82, 3.28, .3, [(.25, 0), (.55, 0)], GUN); X = [4.0+1.42*i for i in range(6)]; yw = 2.0-.58; [bull(x, 2.0, 1.02, .54, .95, INOX, CU, GUN) for x in X]; tube([(3.3, yw, 1.5), (13.0, yw, 1.5)], .02, CU); [(box(x-.14, x+.14, yw-.13, yw+.16, 1.0, 1.7, SMOOTH), lathe((x-.15, yw, 1.5), E, [(0, .09), (.3, .09)], GUN, 24)) for x in [x+.71 for x in X]]
    C = corners(3.05, 12.05, .9, 3.2, .3); [bar((*p, 1.0), (*p, 2.75), .08, .08, GUN) for p in C]; [bar((*C[i], 2.75), (*C[(i+1) % 8], 2.75), .12, .12, SMOOTH) for i in range(8)]; [(bar((x, .9, 1.), (x, .9, 2.75), .06, .06, GUN), bar((x, .9, 2.75), (x, 3.2, 2.75), .06, .08, GUN)) for x in (4.85, 6.65, 8.45, 10.25)]; mesh([(*p, z_) for z_ in (1.0, 2.73) for p in C], [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]+[tuple(range(8, 16))], WGLASS)
    # East block: carries the rubber extruder at the height where the curing pipe begins.
    loft(12.42, 15.7, 4.2, 8.2, .5, [(.25, 0), (6.9, 0), (7.5, .5)], SMOOTH); loft(12.4, 15.73, 4.17, 8.23, .5, [(.25, 0), (.8, 0)], GUN); loft(12.4, 15.73, 4.17, 8.23, .5, [(4.6, 0), (5.3, 0)], GUN); loft(12.42, 14.5, 8.2, 9.8, .3, [(.25, 0), (2.7, 0), (3.2, .45)], SMOOTH); box(14.46, 14.54, 8.5, 9.5, .62, 1.6, DARK); [(box(x-.45, x+.45, 4.14, 4.2, 1.2, 3.4, BRUSH), [box(x-.38, x+.38, 4.1, 4.16, z_, z_+.04, GUN) for z_ in (2.5, 2.65, 2.8, 2.95, 3.1)]) for x in (13.5, 14.7)]
    fence([(12.6, 7.5), (12.6, 4.95), (12.95, 4.55), (14.9, 4.55)], 7.5, BRUSH); fence([(15.45, 4.8), (15.45, 7.6), (15.2, 7.85), (12.95, 7.85), (12.6, 7.5)], 7.5, BRUSH); steps(15.2, 4.17, .25, 8.6, (0, -1)); yp = 5.7; zs, xs = 9.55, 12.35; x1, ze = 2.5, 6.35; k = (zs-ze)/(xs-x1)**2; S_ = [(xs-(xs-x1)*i/30, yp, ze+k*((xs-(xs-x1)*i/30)-x1)**2) for i in range(31)]
    # The bare wire comes over from the harp, runs through the head and down the pipe; the rubber is pushed in from the side by a small extruder that stands level on the platform.
    T0 = V(S_[0]); u = (V(S_[0])-V(S_[1])).normalized(); lathe(T0-u*.15, u, [(0, .27), (0, .46), (.3, .46), (.3, .36), (.45, .36)], BRUSH, 48); H_ = T0+u*.75; lathe(T0+u*.25, u, [(0, 0), (0, .42), (1.0, .42), (1.1, .3), (1.35, .12), (1.35, 0)], GUN, 48); [box(H_.x+q-.1, H_.x+q+.1, yp-.3, yp+.3, 7.5, H_.z-.2+q*.6, GUN) for q in (-.12, .25)]
    lathe((H_.x, yp+.35, H_.z), Nn, [(0, .2), (0, .3), (1.15, .3), (1.15, .38), (1.3, .38), (1.3, 0)], INOX, 48); [lathe((H_.x, yp+q, H_.z), Nn, [(0, .3), (0, .36), (.2, .36), (.2, .3)], GUN, 48) for q in (.5, .85)]; loft(H_.x-.35, H_.x+2.05, 7.0, 7.8, .15, [(7.5, 0), (H_.z+.35, 0), (H_.z+.55, .15)], SMOOTH); loft(H_.x+.75, H_.x+2.05, 5.0, 6.6, .15, [(7.5, 0), (9.3, 0), (9.5, .15)], SMOOTH); [box(H_.x+.72, H_.x+.76, 5.2+.65*i, 5.75+.65*i, 7.8, 9.0, GUN) for i in range(2)]
    revolve((H_.x, 6.75), [(H_.z+.25, .16), (H_.z+.5, .16), (H_.z+.9, .4), (H_.z+1.6, .4), (H_.z+1.75, .3), (H_.z+1.75, 0)], INOX, 48); band((H_.x, 6.75), .4, H_.z+1.2, .08, GUN); G_ = H_+u*2.0; lathe((G_.x+.14, yp-.08, G_.z+.28), Nn, [(0, 0), (0, .34), (.16, .34), (.16, 0)], BRUSH, 40); bar((G_.x+.14, yp+.2, 7.5), (G_.x+.14, yp+.2, G_.z+.45), .14, .14, GUN)
    tube([tuple(H_+u*.4), tuple(G_)], .02, CU); tube([(G_.x+.14, yp, G_.z+.63), (G_.x+.14, 3.3, G_.z+.63)], .02, CU); lathe((G_.x+.06, 3.3, G_.z+.33), E, [(0, 0), (0, .28), (.16, .28), (.16, 0)], BRUSH, 32); box(13.8, G_.x+.1, 3.2, 3.36, G_.z+.23, G_.z+.43, GUN) if G_.x > 13.9 else box(G_.x, 13.9, 3.2, 3.36, G_.z+.23, G_.z+.43, GUN)
    tube(S_, .27, INOX, .1); [lathe(V(S_[i])-(V(S_[i+1])-V(S_[i-1])).normalized()*.09, V(S_[i+1])-V(S_[i-1]), [(0, .27), (0, .4), (.18, .4), (.18, .27)], BRUSH, 40) for i in range(2, 30, 4)]
    for x_ in (9.77, 5.33, 3.02): p = V((x_, yp, ze+k*(x_-x1)**2)); zb = 5.42; [bar((p.x, yp+s*.55, zb), (p.x, yp+s*.2, p.z-.2), .12, .12, GUN) for s in (-1, 1)]; box(p.x-.16, p.x+.16, yp-.32, yp+.32, p.z-.42, p.z-.24, GUN); box(p.x-.2, p.x+.2, yp-.75, yp+.75, zb, zb+.1, GUN)
    # The back: louvres, a wide service door, cable cabinets.
    [(box(a_, b_, 9.8, 9.86, .95, 2.75, GUN), [box(a_+.06, b_-.06, 9.84, 9.9, z_, z_+.05, STEEL) for z_ in [1.05+.16*i for i in range(10)]]) for a_, b_ in ((3.5, 4.8), (10.3, 11.8))]; box(6.3, 8.8, 9.8, 9.86, .85, 2.9, BRUSH); [box(6.3, 8.8, 9.84, 9.88, z_, z_+.04, GUN) for z_ in (1.3, 1.75, 2.2, 2.65)]; box(6.2, 8.9, 9.8, 9.9, 2.9, 3.02, GUN); box(9.0, 9.3, 9.8, 9.86, 1.4, 1.8, YEL); [mesh([(a_, 8.62, 4.13), (b_, 8.62, 4.13), (b_, 9.45, 3.52), (a_, 9.45, 3.52)], [(0, 1, 2, 3)], GLASS) for a_, b_ in ((6.0, 7.1), (7.3, 8.4))]
    [(box(x_-.4, x_+.4, 8.2, 8.26, .95, 2.9, GUN), box(x_-.32, x_+.32, 8.24, 8.29, 1.05, 2.8, BRUSH)) for x_ in (15.0,)]; box(13.3, 14.8, 8.18, 8.24, 5.6, 6.6, GUN); [box(13.36, 14.74, 8.22, 8.28, z_, z_+.05, STEEL) for z_ in [5.7+.16*i for i in range(6)]]
    # West end: the finished cable turns down over a wheel in the tall casing and is wound on a large reel behind glass.
    loft(1.3, 2.62, 4.6, 8.0, .35, [(.25, 0), (6.6, 0), (7.15, .4)], SMOOTH); loft(1.27, 2.65, 4.57, 8.03, .35, [(.25, 0), (.8, 0)], GUN); loft(1.27, 2.65, 4.57, 8.03, .35, [(5.0, 0), (5.5, 0)], GUN); lathe((2.55, yp, ze), E, [(0, .5), (.15, .5), (.15, .27)], BRUSH, 40)
    loft(.25, 1.5, 4.75, 7.85, .3, [(.25, 0), (.95, 0), (1.05, .06)], SMOOTH); loft(.22, 1.5, 4.72, 7.88, .3, [(.25, 0), (.55, 0)], GUN); loft(.25, 1.5, 4.75, 7.85, .3, [(4.1, 0), (4.35, 0), (4.75, .35)], SMOOTH); box(1.24, 1.3, 5.0, 7.6, 1., 4.2, DARK); [bar((a_, b_, 1.), (a_, b_, 4.15), .08, .08, GUN) for a_, b_ in ((.3, 5.05), (.3, 6.3), (.3, 7.55), (.55, 4.8), (.55, 7.8))]; mesh([(*q, z_) for z_ in (1.05, 4.12) for q in ((1.24, 4.8), (.55, 4.8), (.3, 5.05), (.3, 7.55), (.55, 7.8), (1.24, 7.8))], [(i, i+1, 7+i, 6+i) for i in range(5)], WGLASS)
    wound((1.28, 5.35, 2.55), Nn, .78, .12, 1.78, mat("cable jacket", "2c2f31", .45), .14); [lathe((1.28, y_, 2.55), Nn, [(0, .0), (0, 1.08), (.1, 1.08), (.1, 0)], BEDW, 64) for y_ in (5.27, 7.15)]; [lathe((1.28, y_-.02, 2.55), Nn, [(0, 1.0), (0, 1.1), (.14, 1.1), (.14, 1.0)], YEL if False else BRUSH, 64) for y_ in (5.27, 7.15)]
    fan(11.1, 6.6, 5.4, .48, INOX, .3); box(3.4, 4.8, 6.4, 7.4, 5.4, 5.5, GUN); [box(3.45+.45*i, 3.85+.45*i, 6.45, 7.35, 5.5, 5.53, GLASS) for i in range(3)]
    # Harp: two pale masts, wheels 2.6 m across.
    ys = [1.35+.15*i for i in range(10)]; a, b = harp(14.1, ys, 3.0, 12.1, 1.05, 1.3, SMOOTH, BRUSH, CU, .016)
    for y in (a, b): loft(13.72, 14.48, y-.2, y+.2, .1, [(.25, -.25), (1.2, -.05), (1.8, 0), (13.0, .08)], SMOOTH); [box(14.1-.09, 14.1+.09, y+s*.2-.03, y+s*.2+.03, 1.9, 9.6, GUN) for s in (-1, 1)]; box(12.75, 15.45, y-.16, y+.16, .25, .55, GUN)
    loft(13.6, 14.6, a-.3, b+.3, .15, [(12.95, 0), (13.4, 0), (13.65, .2)], GUN); box(13.9, 14.3, b, 4.25, 6.2, 6.45, SMOOTH); loft(12.55, 12.95, .95, 2.9, .08, [(.25, 0), (2.0, 0)], SMOOTH)
    # Plastic extruder: closed, with a steel silo and three bars in a covered trough.
    loft(.5, 2.4, .6, 4.3, .3, [(.25, 0), (1.15, 0), (1.25, .06)], SMOOTH); loft(.47, 2.43, .57, 4.33, .3, [(.25, 0), (.55, 0)], GUN); loft(.75, 2.15, .85, 2.75, .1, [(1.24, 0), (1.27, 0)], WATER); [tube([(1.1+.23*i, .95, 1.31), (1.1+.23*i, 2.9, 1.31)], .05, PVC[(5, 6, 1, 5)[i]]) for i in range(4)]; loft(.7, 2.2, .8, 2.8, .1, [(1.25, 0), (1.62, 0), (1.72, .1)], WGLASS); loft(.75, 2.15, 2.75, 3.4, .12, [(1.2, 0), (1.95, 0), (2.1, .12)], GUN); revolve((1.45, 3.75), [(1.2, .3), (1.7, .3), (2.2, .55), (4.6, .55), (4.8, .4), (4.8, 0)], INOX, 48); [band((1.45, 3.75), .55, q, .1, GUN) for q in (2.6, 4.1)]
    pipe([(1.45, 4.7, 5.9), (1.45, 3.75, 5.9), (1.45, 3.75, 4.8)], .12, INOX, .4)
    [sash((14.75, 8.65+.17*i, .82), E, 1.1, 1.3, (SMOOTH, STEEL)[i % 2], .06) for i in range(5)]


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]() or {}").replace("pad(0, 12, 0, 18)", "pad(0, 16, 0, 10)").replace("people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))", "people(*(((8.2, .6), (12.4, 3.9)) if G == 1 else ((8., .6), (3.4, 3.9)) if G == 2 else ((7.6, .45),)))").replace("12-b.x, 18-b.y", "16-b.x, 10-b.y")
     .replace("(.62, -1., .60)", "FD").replace("(-.62, 1., .60)", "BD").replace("(6, 9, 9.7)", "AIMS[G-1]").replace("scale=31., w=1040, h=1300", "scale=WIDE, w=1200, h=1200"))
