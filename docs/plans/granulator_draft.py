"""Free drafts at true scale: the Granulator in two grades on 18 x 18 m (gauntlet, 28 December 2026). A slurry is sprayed into a long, slightly sloping drum that turns
on rollers and rolls it into round white granules. A bucket lift takes them up to a screen; the right size is cooled and goes to the silo, the rest goes back into the drum.
blender -b --factory-startup --python docs/plans/granulator_draft.py -- g1|g2 FOLDER [plain front back near:NAME:(aim):width:(direction)] [clash] [walk] [box:NAME:x0,x1,y0,y1,z0,z1]
python3 docs/plans/granulator_draft.py sheet FOLDER        joins the pictures into gauntlet/granulator/draft.jpg and copies the plain ones"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/granulator"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1700, 1300; o = Image.new("RGB", (W*2, H*2+400), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Granulator, grades 1 and 2 on the same 18 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The long sloping drum turns on its rollers and rolls a sprayed slurry into round white granules; one sees them fall behind the glass at its right end.", font=F(34), fill=GREY)
    for i, (head, a, b, tags, rear) in enumerate(TEXT):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m, n = (json.load(open(D/f"{v}_{g}.png.json")) for v in ("front", "back")); X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for Y, k, q, (t, x, y) in [(160, m, q, v) for q, v in tags.items()]+[(H+400, n, q, v) for q, v in rear.items()]:
            p = (X+k[q][0]*W, Y+(1-k[q][1])*H); w = d.textlength(t, F(30, 1))+24; x += X; y += Y; d.line((*p, x if x > p[0] else min(p[0], x+w), y+23), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+46), 7, fill=INK); d.text((x+12, y+6), t, font=F(30, 1), fill="white")
        d.text((X+40, H+186), head, font=F(44, 1), fill=INK); [d.text((X+40, H+246+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    o.resize((W*2*3//4, (H*2+400)*3//4), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G1, Tech Level 4: 16.6 m tall", "The drum sprays, rolls and dries. Two bucket lifts, an open screen floor, a cooling bed,", "a silo; cyclones, bag filter and washer clean the air before the stack.",
         dict(drum=("turning drum, 3.2 m across", 430, 1160), mouth=("granules fall behind glass", 1210, 1130), drive=("gear ring and motor", 830, 1235), lift=("bucket lift", 1290, 210), screen=("screen", 800, 150), silo=("silo, product out on the right", 1190, 330), cyc=("cyclones", 190, 330), stack=("washer and stack", 330, 170), back=("way back into the drum", 20, 640), cut=("plastics: cutter under water", 1190, 1220), melt=("melt pump", 60, 1000), cooler=("water cooler", 1480, 880), hot=("hot air", 100, 480), spray=("spray end", 60, 790)),
         dict(bed=("cooling bed", 760, 1190), air=("cold-air fan", 330, 1220), filt=("bag filter", 1390, 500), lift2=("second lift, to the silo", 40, 330), wash=("washer and stack", 1160, 1220), pick=("product chute", 960, 400), tank=("tank for anti-caking oil", 40, 1140), screen=("screen floor", 900, 190), slur=("slurry tank", 1420, 1130))),
        ("G2, Tech Level 6: 20.5 m tall", "Twice the output, driverless: drum 3.6 m across over a cased cradle, glass bands, larger silo.", "Adds a fluid bed dryer, a cased coating drum, a dry-air unit and tanks for sulfur and wax.",
         dict(drum=("turning drum, 3.6 m across", 430, 1160), mouth=("granules fall behind glass", 1210, 1130), drive=("drive under its cover", 830, 1235), lift=("lift, buckets behind glass", 1200, 130), screen=("screen house", 760, 90), silo=("larger silo", 1440, 330), cyc=("cyclones", 190, 330), stack=("washer and stack", 330, 130), back=("way back into the drum", 20, 640), cut=("cutter in its case", 1290, 1220), melt=("melt pump", 60, 1000), cooler=("water cooler", 1480, 880), hot=("hot air", 100, 480), spray=("spray end", 60, 790)),
         dict(bed=("+ fluid bed: dries, then cools", 700, 1225), air=("+ dry-air unit", 420, 1235), filt=("bag filter", 1390, 500), lift2=("second lift, to the silo", 40, 330), wash=("washer and stack", 1190, 1235), coat=("+ coating drum behind its window", 1150, 1160), tank=("+ sulfur and wax", 30, 1140), screen=("screen house", 1000, 150))))
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
CON = (HERE/"contactor_draft.py").read_text(); exec(CON.split("\nexec((HERE", 1)[1].join(["exec((HERE", ""]).split("\ndef circuit(")[0])      # shapes and paints of the Contactor's drafts
GR = G; G = 3; TWO = GR == 2; P2 = lambda a, b: b if TWO else a      # GR is the grade; the shapes are told 3, so that nothing comes out rusty
FR = P2(mat("frame steel", "565e62", .5, .35), mat("pale frame", "aeb1ae", .4, .3)); STEEL = mat("clean steel", "8a9094", .4, .8); CREAMY = mat("light cream", "ddd3b8", .5, .03); BODY = P2(CREAMY, SMOOTH); RL = P2(YEL, BRUSH); DR = P2(mat("drum enamel", "ebe9e2", .28, .05), mat("pure white", "fbfbf9", .25, .03)); HOOD = P2(INOX, mat("brushed stainless", "a4abae", .42, .75)); CASE = mat("light grey casing", "a2a8a9", .42, .1); TYRE = P2(STEEL, mat("dark steel", "4d5458", .4, .6)); BORE = mat("drum inside", "343c40", .7); BED = mat("granules in the shade", "c9c8c2", .8); GREYM = mat("grey enamel", "a3a8a8", .4, .15); LAGG = mat("lagged pipe", "aeb3b4", .35, .6); FL = P2(GRATE, mat("pale grating", "8b9092", .5, .5))
GRAN = mat("white granules", "f6f4ec", .7); GRAN.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .98, .92, 1); GRAN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22
GLASS_ = mat("clear glass", "cfe0e2", .05); GLASS_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .13; INSIDE = mat("lit inside", "59666b", .6); INSIDE.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.35, .45, .5, 1); INSIDE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12; BULK = 1.05; MM = P2(TEAL, BRUSH)
E = random.Random(5); PARTS = {}
class part:
    """Everything drawn inside belongs to one named piece; `clash` tests the pieces against each other."""
    def __init__(s, n): s.n = n
    def __enter__(s): s.was = set(o.name for o in bpy.data.objects)
    def __exit__(s, *a): PARTS.setdefault(s.n, []).extend(o.name for o in bpy.data.objects if o.name not in s.was)
def box(x0, x1, y0, y1, z0, z1, m): return mesh([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def post(x, y, z1, m=None, w=.13, z0=.25): box(x-w, x+w, y-w, y+w, z0, z1-.015, m or FR); z0 == .25 and box(x-w-.1, x+w+.1, y-w-.1, y+w+.1, .25, .31, m or FR)
def funnel(t, z1, b, z0, m): """A hopper between two rectangles (x0, x1, y0, y1)."""; q = lambda r, z: [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)]; return mesh(q(b, z0)+q(t, z1), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def along(a, b, prof, m, n=64, sm=True): a, b = V(a), V(b); o = revolve((0, 0), prof, m, n, sm); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(b-a); o.location = a; return o
def corners(x0, x1, y0, y1, k): a, b, c, d = k if isinstance(k, tuple) else (k,)*4; return [(x0+a, y0), (x1-b, y0), (x1, y0+b), (x1, y1-c), (x1-c, y1), (x0+d, y1), (x0, y1-d), (x0, y0+a)]
def strip(x0, x1, y0, y1, c, z0, z1, m, out=.03): return loft(x0-out, x1+out, y0-out, y1+out, c, [(z0, 0), (z1, 0)], m)
def rim(x0, x1, y0, y1, k, lv, m, lid=False, out=()):
    """An open rim with cut corners: like loft, but without floor and lid, and each corner may be cut in its own way."""
    vs = [(x, y, z) for z, i in lv for x, y in corners(x0+i, x1-i, y0+i, y1-i, k)]; return mesh(vs, [(8*j+i, 8*j+(i+1) % 8, 8*j+8+(i+1) % 8, 8*j+8+i) for j in range(len(lv)-1) for i in range(8) if (j, i) not in out]+([tuple(range(7, -1, -1)), tuple(range(8*len(lv)-8, 8*len(lv)))] if lid else []), m)
def holed(x, ya, yb, za, zb, rh, m):
    """An upright wall across the plot's length with a round hole for the drum."""
    n = 64; cz = AX((x-3.85)/9.75).z; hole = []; edge = []
    for i in range(n): a = math.tau*(i+.5)/n; c, e = math.cos(a), math.sin(a); f = min(((yb if c > 0 else ya)-3.5)/c, ((zb if e > 0 else za)-cz)/e); hole.append((x, 3.5+rh*c, cz+rh*e)); edge.append((x, 3.5+f*c, cz+f*e))
    return mesh(hole+edge, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], m)
def lie(x, y, z, r, L, m, d=(1, 0)):
    """A lying electric motor with cooling ribs; its shaft end is at x, y."""
    u = V((*d, 0)); p = V((x, y, z)); tube([p, p+u*L], r, m); tube([p+u*L, p+u*(L+.1)], r*.85, DARK); [tube([p+u*(L*(k+.5)/6-.02), p+u*(L*(k+.5)/6+.02)], r*1.1, m) for k in range(6)]; tube([p-u*.15, p], r*.4, STEEL); q = p+u*L/2; box(q.x-(L*.4 if d[0] else r*.8), q.x+(L*.4 if d[0] else r*.8), q.y-(L*.4 if d[1] else r*.8), q.y+(L*.4 if d[1] else r*.8), z-r-.08, z-r*.7, DARK)
def pump_(x, y, m=None, z=LIQ): inline(x, y, m or MM)
T_G = (1+5**.5)/2; ICO = [V(q).normalized() for q in ((-1, T_G, 0), (1, T_G, 0), (-1, -T_G, 0), (1, -T_G, 0), (0, -1, T_G), (0, 1, T_G), (0, -1, -T_G), (0, 1, -T_G), (T_G, 0, -1), (T_G, 0, 1), (-T_G, 0, -1), (-T_G, 0, 1))]; ICF = ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))
def grains(n, f, r=(.03, .05)):
    vs, fs = [], []
    for i in range(n): p = V(f(i)); q = E.uniform(*r); k = len(vs); vs += [p+d*q for d in ICO]; fs += [tuple(k+j for j in t) for t in ICF]
    o = mesh(vs, fs, GRAN); [setattr(f_, "use_smooth", True) for f_ in o.data.polygons]; return o

# ---- numbers: the same places at both grades
R = P2(1.6, 1.8); A = V((3.85, 3.5, P2(4.8, 5.05))); B = V((13.6, 3.5, P2(4.2, 4.45))); U_ = (B-A).normalized(); L = (B-A).length; AX = lambda s: A.lerp(B, s); RG = R+.32; S1, S2 = P2((8.5, 11.6), (10.4, 14.9)); C0, C1 = P2((7.2, 7.8), (7.9, 8.6)); T1 = P2(16.4, 20.5); T2 = P2(13.4, 16.4); SI = (15.4, 13.); RS = P2(1.9, 2.05)
def ring_at(s, a, r): p = AX(s); n = V((0, 1, 0)); w = U_.cross(n); w = w if w.z > 0 else -w; return p+n*(r*math.cos(a))+w*(r*math.sin(a))      # a = 0 looks north, a quarter turn looks up


def drum_():
    along(A, B, [(0, R), (L, R), (L, R-.07), (0, R-.07), (0, R)], DR, 96); [along(A, B, [(L*s-w, R), (L*s-w, R+.05), (L*s+w, R+.05), (L*s+w, R)], m, 96) for s, w, m in ((.015, .1, STEEL), (.985, .1, STEEL), (.35, .05, STEEL), (.65, .05, STEEL))]
    for s in (.2, .8): along(A, B, [(L*s-.45, R), (L*s-.45, R+.05), (L*s-.25, R+.05), (L*s-.25, R+.22), (L*s+.25, R+.22), (L*s+.25, R+.05), (L*s+.45, R+.05), (L*s+.45, R)], TYRE, 96); [tube([ring_at(s-.045, math.tau*k/16, R+.08), ring_at(s+.045, math.tau*k/16, R+.08)], .05, STEEL) for k in range(16)]
    along(A, B, [(L*.5, R-.075), (L, R-.075)], BORE, 96); along(A, B, [(L*.5, 0), (L*.5, R-.08)], DARK, 48)
    along(A, B, [(L*.5-.17, R), (L*.5-.17, RG), (L*.5+.17, RG), (L*.5+.17, R)], DARK, 96); [tube([ring_at(.5-.018, math.tau*k/48, RG), ring_at(.5+.018, math.tau*k/48, RG)], .055, DARK) for k in range(48)]
    for j, (a, b) in enumerate(((.025, .15), (.25, .345), (.355, .47), (.53, .645), (.655, .75), (.85, .975))): [tube([ring_at(a, math.tau*(k+.5*(j % 2))/6, R+.01), ring_at(b, math.tau*(k+.5*(j % 2))/6, R+.01)], .035, STEEL) for k in range(6)]      # bolted seams: they show that it turns
    [(tube([ring_at(s, math.tau*(k+.25)/8, R), ring_at(s, math.tau*(k+.25)/8, R+.2)], .1, FR), tube([ring_at(s, math.tau*(k+.25)/8, R+.14), ring_at(s, math.tau*(k+.25)/8, R+.2)], .17, DARK)) for s in (.30, .42, .628, .70) for k in range(8)]      # knockers keep the wall clean
    a0, a1 = math.radians(-99), math.radians(-11); n = 14; arc = [(a0+(a1-a0)*i/n) for i in range(n+1)]; vs = [ring_at(s-(s > .9)*.07*(a-a0)/(a1-a0), a, R-.08) for s in (.45, 1.) for a in arc]; mesh(vs, [tuple(range(n, -1, -1)), tuple(range(n+1, 2*n+2))]+[(i, i+1, n+2+i, n+1+i) for i in range(n)]+[(0, n+1, 2*n+1, n)], BED)
def cradle():
    for s in (.2, .8):
        p = AX(s); d = R+.22+.38; y, z = d*math.sin(math.radians(33)), p.z-d*math.cos(math.radians(33)); TWO or box(p.x-.62, p.x+.62, 1.75, 5.25, .25, z-.62, CONC); box(p.x-.55, p.x+.55, 1.85, 5.15, z-.62, z-.5, FR)
        for t in (-1, 1): q = V((p.x, 3.5+t*y, z)); tube([q-U_*.32, q+U_*.32], .37, P2(DARK, STEEL)); tube([q-U_*.5, q+U_*.5], .1, STEEL); [box(q.x+k-.07, q.x+k+.07, q.y-.24, q.y+.24, z-.5, z+.16, FR) for k in (-.44, .44)]
    p = AX(.8); q = ring_at(.8, -math.pi/2, R+.22); z = p.z-(R+.6)*math.cos(math.radians(33))-.5; [(tube([(q.x+k, 3.5, q.z-.16), (q.x+k, 3.5, q.z+.07)], .2, P2(DARK, STEEL)), tube([(q.x+k, 3.5, z), (q.x+k, 3.5, q.z-.1)], .07, STEEL), box(q.x+k-.14, q.x+k+.14, 3.3, 3.7, z, q.z-.2, FR)) for k in (-.47, .47)]      # they keep the drum from sliding down
    p = AX(.5); d = RG+.34; a = math.radians(35); y, z = 3.5-d*math.cos(a), p.z-d*math.sin(a); q = V((p.x, y, z)); tube([q-U_*.2, q+U_*.2], .3, DARK); [tube([q-U_*.2+V((0, .32*math.cos(k*math.tau/10), .32*math.sin(k*math.tau/10))), q+U_*.2+V((0, .32*math.cos(k*math.tau/10), .32*math.sin(k*math.tau/10)))], .05, DARK) for k in range(10)]; tube([q-U_*.42, q+U_*.5], .08, STEEL)
    box(p.x-.5, p.x-.32, y-.22, y+.22, z-.45, z+.16, FR); box(p.x+.42, p.x+.95, y-P2(.36, .3), y+P2(.36, .24), z-.5, z+P2(.34, .2), FR); lie(p.x+1.08, y-.06, z-.1, .34, .85, MM); TWO or box(p.x-.65, p.x+2.15, y-.45, y+.45, .25, z-.5, CONC)
    if TWO:              # a cased cradle with a band of glass: rollers and pinion are seen in it, lit from inside
        x0, x1, y0, y1 = 4.35, 12.95, 1.0, 5.6; zt = 3.35; zg = 2.7; [loft(x0, x1, q0, q1, .12, [(.25, 0), (1.25, 0)], CASE) for q0, q1 in ((y0, y0+.35), (y1-.35, y1))]; box(x0+.1, x1-.1, y0+.3, y1-.3, .25, .9, INSIDE); [box(p.x-.62, p.x+.62, 1.85, 5.15, .9, p.z-(R+.6)*math.cos(math.radians(33))-.62, FR) for p in (AX(.2), AX(.8))]
        funnel((x0, x1, y0+.18, y0+.55), zt, (x0, x1, y0, y0+.4), zg, CASE); box(x0, x1, y1-.4, y1, 1.25, zt-.06, CASE); [box(x0+(x1-x0)*i/6-.06, x0+(x1-x0)*i/6+.06, y0, y0+.2, 1.25, zg+.02, BRUSH) for i in range(1, 6)]; [box(q0, q1, y0+.13, y1-.13, .25, zg-.15, CASE) for q0, q1 in ((x0+.012, x0+.2), (x1-.2, x1-.012))]; box(x0+.2, x1-.2, y0+.06, y0+.09, 1.25, zg, GLASS_); strip(x0, x1, y0, y1, .12, .25, .5, DARK)
        [loft(a, b, .98, 1.7, k, [(zg, 0), (z+.25, 0), (z+.25+h, i)], BRUSH) for a, b, k, h, i in ((7.95, 8.4, .06, .05, .05), (9.05, 11.0, .2, .2, .22))]; box(8.4, 9.05, .99, 1.09, zg, z+.2, BRUSH); box(8.45, 9.0, .965, .99, zg+.08, z+.12, PANE); [box(9.75+.2*k, 9.87+.2*k, .95, .985, zg+.12, z+.17, DARK) for k in range(5)]      # the gear ring runs in the slot between the two halves
def hoods():
    w = P2(0, .2); x0, x1, y0, y1 = 1.95, 4.15, 1.55-w, 5.45+w; zt = P2(7.3, 7.7); m = HOOD; K = (.5, .2, .2, .2)
    with part("west hood"):
        rim(x0, x1, y0, y1, K, [(2.45, .45), (3.0, 0), (zt-.45, 0), (zt, .35)], m, True, ((1, 2),)); holed(x1, y0+.2, y1-.2, 3.0, zt-.45, R+.11, m); [rim(x0-.04, x1+.04, y0-.04, y1+.04, K, [(z, 0), (z+.1, 0)], P2(FR, INOX), True) for z in (2.96, zt-.6)]; [post(x, y, 2.75, FR, .11) for x in (2.45, 3.7) for y in (y0+.5, y1-.5)]; along(A, B, [(.02, R+.1), (.02, R+.32), (.36, R+.32), (.36, R+.1), (.02, R+.1)], FR, 64)
        ring((3.05, 3.5), 0, P2(.66, .73), zt-.17, STEEL, .2); box(2.6, 3.6, y0-.05, y0+.02, 4.15, 5.75, P2(FR, BRUSH)); box(2.7, 3.5, y0-.07, y0-.04, 4.25, 5.65, PANE); [box(2.67, 2.77, y0-.12, y0-.02, z, z+.12, STEEL) for z in (4.35, 5.4)]
    x0, x1 = 13.35, 15.6; zt = P2(6.6, 7.05); zg = 2.5; K = (.2, .5, .5, .04)
    with part("east hood"):
        K_ = corners(x0, x1, y0, y1, K); rim(x0, x1, y0, y1, K, [(2.15, .1), (2.3, 0), (zg, 0), (zg, .06), (2.2, .15)], m); rim(x0, x1, y0, y1, K, [(zg-.02, .07), (2.18, .16)], INSIDE); rim(x0, x1, y0, y1, K, [(zt-.7, 0), (zt-.45, 0), (zt, .45)], m, True); [box(x-.07, x+.07, y-.07, y+(.07 if i != 7 else .04), zg-.05, zt-.65, P2(FR, INOX)) for i, (x, y) in enumerate(K_) if i != 6]
        for i in range(8):
            (xa, ya), (xb, yb) = K_[i], K_[(i+1) % 8]; g = i in (0, 1, 2); i != 6 and mesh([(xa, ya, zg), (xb, yb, zg), (xb, yb, zt-.65), (xa, ya, zt-.65)], [(0, 1, 2, 3)], GLASS_ if g else m); q = V(((xa+xb)/2, (ya+yb)/2, 0)); i in (0, 2) and box(q.x-.04, q.x+.04, q.y-.04, q.y+.04, zg, zt-.65, P2(FR, INOX))
        [holed(x, K_[7][1], K_[6][1], zg, zt-.65, R+.11, q) for x, q in ((x0, m), (x0+.03, INSIDE))]; along(A, B, [(L-.45, R+.1), (L-.45, R+.32), (L-.22, R+.32), (L-.22, R+.1), (L-.45, R+.1)], FR, 64)
        box(x0+.1, x1-.55, y1-.09, y1-.07, zg+.05, zt-.7, INSIDE); box(13.27, 14.33, y1, y1+.45, 3.33, 4.47, HOOD); [box(13.25, 14.35, q, q+.06, 3.31, 4.49, P2(FR, INOX)) for q in (y1+.0, y1+.39)]; mx = P2(2.55, 2.45); funnel((x0+.12, x1-.12, y0+.15, y1-.15), 2.2, (14.35, 14.95, mx, 7-mx), 1.18, FR if not TWO else BRUSH); [post(x, y, 2.32, FR, .11) for x in (13.6, 15.35) for y in (y0+.35, y1-.35)]
        hx, hy, hr, hh = 14.5, 3.8, .92, .44; revolve((hx, hy), [(2.14, hr), (2.14+hh*.5, hr*.52), (2.14+hh*.92, hr*.16), (2.14+hh, 0)], GRAN, 40); box(x0+.22, x1-.22, y0+.3, y1-.3, 2.08, 2.14, GRAN)      # the heap stays below the drum's lip
        lo_, hi_ = ring_at(1., math.radians(-99), R-.09), ring_at(.93, math.radians(-11), R-.09)
        def on(i): a = E.uniform(0, math.tau); d = hr*.98*E.random()**.5; return (hx+d*math.cos(a), hy+d*math.sin(a), 2.15+hh*max(0, 1-d/hr))
        def floor(i): return (E.uniform(x0+.28, x1-.28), E.uniform(y0+.36, y1-.36), 2.15)
        def fall(i): t = E.random(); q = ring_at(1., math.radians(E.uniform(-98, -48)), R-.1-E.random()*.12); return (13.64+.8*t**.6+E.uniform(-.05, .05), q.y+E.uniform(-.05, .05), max(2.25, q.z+.03-(q.z-2.3)*t*t))
        def face(i): f = E.random(); q = ring_at(1.002-.07*f, a0_+f*(a1_-a0_), R-.1); return q.lerp(lo_.lerp(hi_, f), E.random()**.8)
        def top(i): f = E.random(); return lo_.lerp(hi_, f)-U_*(E.random()**1.4*3.6)+V((0, 0, E.uniform(-.01, .03)))
        a0_, a1_ = math.radians(-99), math.radians(-11); grains(900, on, (.04, .065)); grains(500, floor, (.04, .06)); grains(520, fall, (.03, .055)); grains(900, face, (.035, .055)); grains(2600, top, (.035, .06))
    with part("feed trough"): box(14.35, 14.95, 2.38, 6.75, .8, .86, STEEL); [box(x-.03, x+.03, 2.38, 6.75, .8, 1.16, STEEL) for x in (14.35, 14.95)]; box(14.4, 14.9, 2.42, 6.75, .86, 1.04, GRAN); box(14.33, 14.97, 4.6, 6.75, 1.16, 1.2, m); [tube([(x, y, .25), (x, y, .8)], .07, DARK) for x in (14.42, 14.88) for y in (3.3, 6.3)]; lie(15.05, 5.9, .72, .13, .3, BRUSH); box(14.95, 15.1, 5.75, 6.05, .5, .95, FR)
def slurry():
    """West edge, three-way valve, stirred tank, pump, spray lances in the west hood; what is thick and hot goes south to the melt pump instead."""
    c = (2.95, 9.5); m = INOX
    with part("slurry line"): pipe([(0, 3., LIQ), (.7, 3., LIQ), (.7, 9.5, LIQ), (1.7, 9.5, LIQ)], .14, m); tube([(.7, 2.86, LIQ), (.7, 3.14, LIQ)], .25, STEEL); valve(.7, 3., LIQ+.1); [prop(.7, y, LIQ-.12) for y in (5., 7.4)]; pipe([(2.95, 8.27, LIQ), (2.95, 7.75, LIQ), (2.4, 7.75, LIQ)], .12, m, .22, (1, 0)); pump_(2.05, 7.75); pipe([(1.7, 7.75, LIQ), (1.35, 7.75, LIQ), (1.35, 3.5, LIQ), (1.35, 3.5, AX(0).z+.5), (1.95, 3.5, AX(0).z+.5)], .12, m, .28, (0, 1)); prop(1.35, 5.6, LIQ-.12); arm((1.95, 3.5, 3.4), (1.35, 3.5, 3.4)); tube([(1.65, 3.0, AX(0).z+.5), (1.65, 4.0, AX(0).z+.5)], .1, STEEL); [tube([(1.65, 3.5+t, AX(0).z+.5), (2.0, 3.5+t, AX(0).z+.5)], .06, STEEL) for t in (-.42, .42)]
    with part("slurry tank"): revolve(c, [(.25, 1.25), (2.2, 1.25), (2.35, 1.1), (2.35, 0)], P2(INOX, SMOOTH), 64); [ring(c, 1.25, 1.3, z, STEEL, .06) for z in (.9, 1.7)]; tube([(4.15, 9.5, .85), (4.3, 9.5, .85)], .3, STEEL); lie(4.35, 9.5, .85, .2, .45, MM if not TWO else BRUSH); tube([(2.2, 10.0, 2.3), (2.2, 10.0, 2.75), (2.0, 10.0, 2.75)], .05, STEEL)
    with part("melt line"):
        pipe([(.7, 2.84, LIQ), (.7, 1.75, LIQ)], .13, LAGG, None, (0, 1)); box(.42, .98, 1.1, 1.7, .55, 1.2, P2(FR, BRUSH)); box(.4, 1.95, 1.05, 1.75, .25, .55, CONC); lie(1.13, 1.4, .92, .24, .7, MM if not TWO else BRUSH); y = .62; pipe([(.7, 1.1, LIQ), (.7, y, LIQ), (.7, y, .56), (12.8, y, .56), (12.8, y, .95), (13.15, y, .95)], .15, LAGG, .24); [box(x-.1, x+.1, y-.2, y+.2, .25, .42, CONC) for x in (3.4, 6.2, 9., 11.8)]
    with part("ammonia"): pipe([(3., 0, GAS), (3., .27, GAS), (3., .27, 3.5), (3., 1.55-P2(0, .2), 3.5)], .09, INOX, .16); valve(3., .27, 3.52)
def cutter():
    """Plastics: the melt is pressed through a plate of holes into water, a cutter chops it, the water carries the grains to the spin dryer and comes back cooled."""
    y = .62
    with part("cutter"):
        box(13.15, 13.5, y-.27, y+.27, .55, 1.32, FR); tube([(13.5, y, .95), (13.95, y, .95)], .36, STEEL); [tube([(x, y, .95), (x+.06, y, .95)], .42, FR) for x in (13.5, 13.9)]; tube([(13.72, y-.34, .95), (13.72, y-.4, .95)], .16, PANE); lie(14.12, y, .95, .27, .85, MM if not TWO else BRUSH); box(13.1, 15.15, y-.32, y+.32, .25, .55, DARK)
        if TWO: loft(13.05, 15.3, y-.42, y+.62, .22, [(.25, 0), (1.5, 0), (1.75, .16)], SMOOTH); strip(13.05, 15.3, y-.42, y+.62, .22, .85, 1.25, PANE); strip(13.05, 15.3, y-.42, y+.62, .22, .25, .45, DARK)
    c = (16.6, 4.2); r = P2(.5, .58)
    with part("grain pipe"): pipe([(13.72, y, P2(1.3, 1.75)), (13.72, y, 2.05), (16.6, y, 2.05), (16.6, 4.2-r, 2.05)], .11, INOX, .3); prop(16.6, 1.6, 1.94); prop(15.75, y, 1.94)
    with part("spin dryer"): revolve(c, [(1.35, r), (3.7, r), (3.8, r-.06), (3.8, 0)], INOX, 48); revolve(c, [(1.35, .1), (1.35, r)], INOX, 48); [ring(c, r, r+.06, z, P2(FR, SMOOTH), .1) for z in (1.4, 2.6, 3.55)]; [post(c[0]+a*.36, c[1]+b*.36, 1.4, FR, .05) for a in (-1, 1) for b in (-1, 1)]; motor_((*c, 3.85), .22, .6, MM if not TWO else BRUSH); tube([(16.17, 4.2, 2.88), (15.32, 4.2, 2.0)], .15, INOX)
    y0, y1 = 5.0, 7.45; f = P2(DARK, SMOOTH)
    with part("water tank and cooler"):
        if TWO: loft(15.98, 17.78, y0-.05, y1+.05, .3, [(.25, 0), (3.4, 0), (3.7, .18)], SMOOTH); strip(15.98, 17.78, y0-.05, y1+.05, .3, .25, .6, DARK); [strip(15.98, 17.78, y0-.05, y1+.05, .3, 2.0+.22*k, 2.1+.22*k, BRUSH) for k in range(6)]; [fan(16.88, 5.65+1.15*k, 3.7, .46, INOX, .35) for k in (0, 1)]
        else: box(16.1, 17.7, y0, y1, .25, 1.15, INOX); box(16.05, 17.75, y0-.05, y1+.05, 1.15, 1.22, STEEL); [post(x, q, 2.65, FR, .07, 1.2) for x in (16.2, 17.6) for q in (y0+.1, y1-.1)]; box(16.05, 17.75, y0, y1, 2.65, 3.3, OX); [box(16.03, 17.77, y0-.02, y1+.02, z, z+.05, STEEL) for z in (2.75, 2.92, 3.09)]; [fan(16.9, 5.62+1.2*k, 3.3, .54, DARK, .35) for k in (0, 1)]
    with part("tank filling and drain"): xe = P2(17.7, 17.78); pipe([(17.4, 9., 1.2), (17.4, 9., .62), (17.4, y1, .62)], .05, INOX, .14); tube([(17.4, 8.5, .62), (17.4, 8.25, .62)], .11, STEEL); tube([(xe, 6.2, .5), (xe+.18, 6.2, .5)], .05, INOX); tube([(xe+.09, 6.2, .5), (xe+.09, 6.2, .75)], .03, STEEL); ring((xe+.09, 6.2), .04, .11, .74, STEEL, .04)      # condensate from the foot of the steam pipe, through a trap
    with part("water pipes"): tube([(16.6, 4.6, 1.5), (16.6, 4.95, 1.5), (16.6, 5.25, 1.35), (16.6, 5.25, 1.15)], .1, INOX, .15) if not TWO else tube([(16.6, 4.6, 1.5), (16.6, 5.0, 1.5)], .1, INOX); pipe([(16.5, y1, LIQ), (16.5, 7.62, LIQ)], .1, INOX, None, (0, 0)); pump_(16.5, 7.98); pipe([(16.5, 8.34, LIQ), (16.5, 8.62, LIQ), (16.5, 8.62, 2.95), (16.5, y1, 2.95)], .1, INOX, .2, (0, 1)); pipe([(17.45, y0, 2.95), (17.45, 4.6, 2.95), (17.45, 4.6, .5), (17.45, .16, .5), (13.72, .16, .5), (13.72, .16, .95), (13.72, .3, .95)], .1, INOX, .2); [box(17.35, 17.55, q-.08, q+.08, .25, .4, CONC) for q in (1.2, 3.)]
def lift1():
    x0, x1, y0, y1 = 14.3, 15.7, 6.75, 7.6; m = P2(OX, SMOOTH)
    with part("lift 1"):
        box(x0-.05, x1+.05, y0-.05, y1+.05, .25, 1.75, P2(FR, BRUSH)); (loft if TWO else (lambda a, b, c, d, k, lv, mm: box(a, b, c, d, lv[0][0], lv[-1][0], mm)))(x0, x1, y0, y1, .16, [(1.75, 0), (T1-1.6, 0)], m); [box(x0-.03, x1+.03, y0-.03, y1+.03, z, z+.09, P2(FR, INOX)) for z in [1.75+(T1-3.4)*k/P2(6, 7) for k in range(1, P2(6, 7))]]
        loft(x0-.2, x1+.2, y0-.12, y1+.12, .2, [(T1-1.6, .12), (T1-1.35, 0), (T1-.45, 0), (T1-.1, .3)], P2(INOX, INOX)); lie(15.0, y1+.55, T1-.75, .22, .55, BRUSH, (0, 1)); box(14.72, 15.28, y1+.1, y1+.5, T1-1.1, T1-.45, FR); box(14.6, 15.3, y1+.1, y1+1.2, T1-1.14, T1-1.06, FR)
        g0, g1 = P2((4.2, 10.6), (3.6, T1-2.6)); box(14.72, 15.28, y0-.05, y0-.02, g0, g1, P2(FR, BRUSH)); box(14.8, 15.2, y0-.06, y0-.04, g0+.1, g1-.1, INSIDE); [box(14.84, 15.16, y0-.13, y0-.05, z, z+.16, STEEL) for z in [g0+.25+.5*k for k in range(int((g1-g0-.3)/.5))]]; [box(14.86, 15.14, y0-.12, y0-.06, z+.13, z+.2, GRAN) for z in [g0+.25+.5*k for k in range(int((g1-g0-.3)/.5))]]; box(14.76, 15.24, y0-.17, y0-.15, g0+.05, g1-.05, GLASS_); [box(q-.04, q+.04, y0-.18, y0, g0, g1, P2(FR, BRUSH)) for q in (14.74, 15.26)]
    with part("ties of lift 1"): [tube([(x0+.05, y, z), (13.1, y, z)], .06, FR) for z in (5.5, S1-.16) for y in (6.95, 7.4)]; TWO and [tube([(x0+.05, y, S2+2.52), (13.1, y, S2+2.52)], .06, FR) for y in (6.95, 7.4)]
    with part("chute to screen"): tube([(14.25, 7.18, T1-1.15), (12.95, 7.4, T1-2.5)], .3, INOX); tube([(14.25, 7.18, T1-1.15), (14.15, 7.2, T1-1.25)], .38, STEEL)
def tower():
    X, Y = (10.3, 13.1), (5.95, 9.95); fx0, fx1, fy0, fy1 = 10.05, 13.22, 5.75, 10.1
    with part("tower"):
        [post(x, y, S2-.02, FR, .14) for x in X for y in Y]
        for z in (3.45, S1, S2): [box(x-.12, x+.12, *Y, z-.3, z-.02, FR) for x in X]; z > 4 and [box(*X, y-.12, y+.12, z-.3, z-.02, FR) for y in Y]
        box(13.0, 13.2, *Y, 5.4, 5.6, FR)
        for z in (S1, S2): box(fx0, fx1, fy0, fy1, z-.03, z+.03, FL)
        [tube([(X[0], Y[0], a), (X[1], Y[0], b)], .07, FR) for a, b in ((.4, C0-.4), (S1+.1, S2-.35))]; [tube([(X[0], Y[0], b), (X[0], Y[1], a)], .07, FR) for a, b in ((S1+.1, S2-.35), (3.6, C0-.35))]; tube([(X[0], Y[1], .4), (X[1], Y[1], S1-.4)], .07, FR)
        z = S1+.03; fence([(fx1-.05, 9.2), (fx1-.05, fy0+.05), (fx0+.05, fy0+.05), (fx0+.05, fy1-.05), (fx1-.05, fy1-.05), (fx1-.05, 9.88)], z, RL)
        steps(13.3, 9.54, .25, S2+1.1, (1, 0)); [tube([(13.22, 9.54+t, z), (13.3, 9.54+t, z)], .04, FR) for z in (3.3, 6.) for t in (-.22, .22)]
        # A platform beside the lift's head, reached from the screen floor.
        z = S2; box(13.23, 16.08, 7.68, 9.12, z-.06, z+.025, FL); [tube([(15.6, y, z-.06), (15.6, 7.62, z-1.3)], .06, FR) for y in (8.9,)]; [tube([(13.2, 9.0, z-.12), (15.85, 9.0, z-.12)], .07, FR)]; tube([(14.45, 8.9, z-.06), (14.45, 7.62, z-1.3)], .06, FR); fence([(14.12, 9.05), (16.02, 9.05), (16.02, 7.75)], z, RL); steps(15.62, 7.8, z, T1-.5, (0, 1)); [tube([(15.62+t, 7.6, h), (15.62+t, 7.8, h)], .04, FR) for h in (z+1.6, T1-1.9) for t in (0,)]
    with part("screen"):
        k_ = P2(0, -.35); t = lambda x: S2+1.35+k_+(x-10.4)*.36; q = lambda y, h: [(x, y, t(x)+h) for x in (10.4, 13.0)]; h0 = P2(-.65, -.45); vs = q(6.75, h0)+q(8.55, h0)+q(8.55, .1)+q(6.75, .1); mesh(vs, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 6, 7, 1), (2, 3, 5, 4), (0, 2, 4, 6), (1, 7, 5, 3)], P2(OX, WHITE))
        for k in range(3): xa, xb = 10.55+.82*k, 11.27+.82*k; mesh([(x, y, t(x)+h) for h in (.09, .17) for x, y in ((xa, 6.85), (xb, 6.85), (xb, 8.45), (xa, 8.45))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P2(INOX, GRAN))
        [(tube([(x, y, S2+.02), (x, y, t(x)-.3)], .1, DARK), box(x-.16, x+.16, y-.12, y+.12, t(x)-.36, t(x)-.2, FR)) for x, y in ((10.75, 6.6), (12.7, 6.6), (11.42, 8.7), (12.7, 8.7))]; [lie(11.9, y, t(11.9)-.25, .17, .5, BRUSH, d) for y, d in ((8.72, (0, 1)), (6.58, (0, -1)))]
    with part("screen spout"):
        a, b, za, zb = 10.5, 11.18, S2+.45, t(10.84)+.05; mesh([(x, y, z) for x in (a, b) for y, z in ((8.53, za+.05), (9.12, za+.05), (9.12, zb-.25), (8.53, zb))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], INOX); tube([(10.84, 8.8, S2+.28), (10.84, 8.8, za+.06)], .3, DARK)      # closed, from the low end into the product chute
        zf = S2+P2(.7, .48); q = [(10.95, 6.8), (12.95, 6.8), (12.95, 8.3), (10.95, 8.3)]; vs = [(x, y, zf+.1) for x, y in q]+[(x, y, t(x)+h0+.03) for x, y in q]; mesh(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], INOX); box(10.93, 12.97, 6.78, 8.32, zf-.01, zf+.1, DARK)      # pan and sleeve over the hopper
    if TWO:
        with part("screen house"): x0, x1, y0, y1 = 9.95, 13.16, 5.65, 10.2; rim(x0, x1, y0, y1, .5, [(S2+.03, 0), (S2+1.0, 0), (S2+1.0, .1), (S2+.03, .1)], SMOOTH); loft(x0, x1, y0, y1, .5, [(S2+2.3, 0), (S2+2.75, 0), (S2+3.5, .75)], SMOOTH); loft(x0+.06, x1-.06, y0+.06, y1-.06, .5, [(S2+1.0, 0), (S2+2.3, 0)], GLASS_); [box(x-.05, x+.05, y-.05, y+.05, S2+1.0, S2+2.3, BRUSH) for x, y in corners(x0+.05, x1-.05, y0+.05, y1-.05, .5)+[((x0+x1)/2, y0+.05), ((x0+x1)/2, y1-.05), (x0+.05, (y0+y1)/2)]]; strip(x0, x1, y0, y1, .5, S2+.03, S2+.25, DARK, .02); box(x1, x1+.03, 8.15, 8.95, S2+.3, S2+2.3, BRUSH); body(10.9, 12.2, 8.2, 9.4, S2+3.35, S2+3.8, INOX, .12); tube([(12.75, 7.4, T1-2.6), (12.75, 7.4, t(12.75)+.2)], .3, STEEL); box(12.42, 13.3, 6.92, 7.84, S2+2.76, S2+3.38, INOX)
    else: fence([(13.17, 7.65), (13.17, 5.8), (10.1, 5.8), (10.1, 10.05), (13.17, 10.05), (13.17, 9.88)], S2, RL); fence([(13.17, 9.2), (13.17, 9.05)], S2, RL)
    with part("fines hopper"): zf = S2+P2(.7, .48); funnel((10.95, 12.95, 6.8, 8.3), zf, (12.0, 12.4, 6.55, 6.95), zf-1.95, INOX); tube([(12.2, 6.75, zf-1.9), (12.2, 6.68, C1)], .19, INOX); tube([(12.2, 6.7, C1), (12.2, 6.7, C1+.1)], .28, STEEL)
    with part("crusher"): z = S1+.03; box(10.45, 11.45, 6.2, 7.2, z, z+.2, FR); (body(10.45, 11.45, 6.2, 7.2, z+.2, z+1.2, INOX, .18)); lie(10.95, 7.35, z+.5, .22, .6, BRUSH, (0, 1)); tube([(10.64, 7.0, S2+P2(.7, 0)), (10.64, 7.0, S2-.55), (10.95, 6.75, S2-1.25 if not TWO else z+2.2), (10.95, 6.75, z+1.15)], .17, INOX, .2); tube([(10.95, 6.65, z), (10.95, 6.65, C1)], .2, INOX)
    with part("product chute"): zr = P2(6.4, 7.7); pipe([(10.84, 8.8, S2+.3), (10.84, 8.8, S2-P2(.1, .7)), (10.84, 12.65, zr+P2(.9, 1.4)), (10.84, 12.65, zr)], .27, INOX, .4, (0, 0))
    with part("switch cabinets"): (box if not TWO else lambda a, b, c, d, e, f, m: loft(a, b, c, d, .12, [(e, 0), (f-.12, 0), (f, .1)], m))(10.65, 12.85, 8.35, 9.35, .25, 2.35, P2(GREYM, SMOOTH)); [box(10.7+.44*k, 11.08+.44*k, 8.33, 8.36, .4, 2.2, P2(OX, BRUSH)) for k in range(5)]; [box(10.8+.44*k, 11.0+.44*k, 8.31, 8.34, 1.6, 1.85, PANE) for k in range(5)]
def way_back():
    with part("return conveyor"):
        x0, x1, y0, y1 = 2.3, 12.75, 6.25, 6.95; body(x0, x1, y0, y1, C0, C1, P2(GREYM, SMOOTH), P2(.04, .16)); n = 9; [box(x0+(x1-x0)*k/n-.04, x0+(x1-x0)*k/n+.04, y0-.04, y1+.04, C0-.04, C1+.04, FR) for k in range(1, n)]; lie(2.65, 7.2, C0+.3, .2, .5, BRUSH, (0, 1)); box(2.4, 2.9, 6.95, 7.12, C0, C1, FR)
        [post(9.4, y, C0, FR, .1) for y in (6.05, 7.15)]; box(9.28, 9.52, 5.92, 7.28, C0-.16, C0-.005, FR); tube([(9.4, 6.05, .5), (9.4, 7.15, 3.4)], .05, FR); tube([(9.4, 7.15, 3.6), (9.4, 6.05, C0-.4)], .05, FR)
        [([tube([(x, y, C0-.1), (x, y, S1-.02)], .04, FR) for y in (6.17, 7.03)], box(x-.05, x+.05, 6.1, 7.1, C0-.14, C0-.03, FR)) for x in (11.62, 12.62)]
        zt = P2(5.65, 6.0); pipe([(2.6, 6.6, C0), (2.6, 6.6, C0-.05-P2(0, .2)), (2.6, 5.4+P2(0, .2), zt)], .26, INOX, .1)
def dust():
    """Damp dusty air leaves the drum at its high end: two cyclones, bag filter, fan, washer, stack. The cyclones' dust falls on the way back, the filter's into the slurry tank."""
    CX = (4.0, 5.9); y = 6.6; r = P2(.75, .85); zb, zc, zt = P2((8.35, 10.1, 12.), (9.2, 11.3, 13.8)); zi = P2(11.2, 12.8); H0 = P2(7.3, 7.7); zo = zt+.95
    with part("cyclones"):
        for x in CX: revolve((x, y), [(zb, .17), (zc, r), (zt, r), (zt+.1, r-.1), (zt+.1, 0)], INOX, 48); ring((x, y), r, r+.07, zt-.1, STEEL, .1); ring((x, y), r, r+.1, zc-.02, FR, .12); tube([(x, y, C1), (x, y, zb+.05)], .2, STEEL); tube([(x, y-.35, (C1+zb)/2), (x, y+.35, (C1+zb)/2)], .17, DARK)
        [post(x, q, zc, FR, .1) for x in (3.1, 4.95, 6.8) for q in (5.85, 7.4)]; [box(2.97, 6.93, q-.12, q+.12, zc-.2, zc, FR) for q in (5.85, 7.4)]; [box(x-.085, x+.085, 5.85, 7.4, z-.18, z, FR) for x in (3.1, 4.95, 6.8) for z in (zc-.03, C0-.03)]; [tube([(a, 7.4, .5), (b, 7.4, C0-.4)], .055, FR) for a, b in ((3.1, 4.95), (6.8, 4.95))]
    with part("air from the drum"): pipe([(3.05, 3.5, H0), (3.05, 3.5, zi), (3.05, 4.95, zi), (CX[1]-.38, 4.95, zi), (CX[1]-.38, y-.25, zi)], P2(.42, .48), LAGG, .75, (0, 0)); pipe([(CX[0]-.38, 4.95, zi), (CX[0]-.38, y-.25, zi)], P2(.36, .42), LAGG, None, (0, 0)); [arm((x, 5.85, zc), (x, 5.1, zi-P2(.45, .5))) for x in (4.95,)]; tube([(3.1, 5.85, zc-.1), (3.05, 4.95, zi-.45)], .06, FR)
    zd = P2(8.95, 10.3); f = P2((1.0, 4.9, 8.0, 11.0, 4.8, 9.6), (.95, 5.0, 7.9, 11.1, 4.9, 12.1)); x0, x1, y0, y1, z0, z1 = f; m = P2(CREAMY, SMOOTH)
    with part("air to the filter"): xc = P2(1.75, 1.9); pipe([(CX[1], y, zt+.1), (CX[1], y, zo), (xc, y, zo), (xc, y, zd), (xc, y0-.45, zd)], P2(.38, .44), LAGG, .7, (1, 0)); tube([(xc, y0-.56, zd), (xc, y0-.44, zd)], P2(.54, .5), STEEL); tube([(CX[0], y, zt+.1), (CX[0], y, zo)], P2(.36, .4), LAGG); tube([(2.0, 6.6, zc+.3), (3.3, 6.6, zc+.3)], .06, FR); xa, xb, ya = P2(1.08, 1.4), 2.4, y0-.45; box(xa, xb, ya, y0+.02, 6.5, zd+.66, P2(INOX, CASE)); funnel((xa, xb, ya, y0+.02), 6.5, (xa, xb, y0-.02, y0+.02), 5.95, P2(INOX, CASE)); [box(xa-.03, xb+.03, ya-.03, y0, z, z+.07, P2(FR, INOX)) for z in (6.5, 7.9, zd+.6)]
    with part("bag filter"):
        if TWO: loft(x0, x1, y0, y1, .45, [(z0, .3), (z0+.6, 0), (z1-.8, 0), (z1, .55)], m); strip(x0, x1, y0, y1, .45, z1-2.1, z1-1.3, DARK); [strip(x0, x1, y0, y1, .45, z, z+.08, INOX, .04) for z in (z0+.65, 9.92, z1-.95)]
        else: box(x0, x1, y0, y1, z0, z1, m); [box(x0-.05, x1+.05, y0-.05, y1+.05, z, z+.1, FR) for z in (z0+.01, z0+1.8, 8.36, z1-.13)]; [box(x-.05, x+.05, y0-.04, y1+.04, z0+.03, z1-.05, FR) for x in (x0+1.3, x1-1.3)]; [box(x0-.04, x1+.04, q-.05, q+.05, z0+.03, z1-.06, FR) for q in (y0+1.0, y1-1.0)]
        funnel((x0+.05, x1-.05, y0+.05, y1-.05), z0+P2(0, .15), (2.7, 3.2, 9.25, 9.75), 2.85, INOX); tube([(2.95, 9.5, 2.3), (2.95, 9.5, 2.9)], .2, STEEL); lie(3.2, 9.5, 2.6, .12, .3, BRUSH); [post(x, q, z0+.1+P2(0, .3), FR, .12) for x in (x0+.17, x1-.17) for q in (y0+.17, y1-.17)]
        steps(x1+.08, 8.7, .25, z1+1.1, (1, 0)); k = P2(.08, .62); fence([(x1-k, 9.05), (x1-k, y1-k), (x0+k, y1-k), (x0+k, y0+k), (x1-k, y0+k), (x1-k, 8.35)], z1, RL); [box(x0+.8+.95*i, x0+1.5+.95*i, 9., 10.2, z1, z1+.12, INOX) for i in range(P2(3, 3))]
    c = (2.2, 13.1); rf = P2(1.1, 1.25); w = (1.35, 16.); rw, rk = P2((.95, .42), (1.05, .5)); ze = P2(8.98, 10.6)
    with part("main fan"):
        pipe([(2.2, y1, ze), (2.2, y1+.62, ze), (2.2, y1+.62, 2.), (2.2, 12.6, 2.)], P2(.4, .46), LAGG, .5); arm((2.2, y1, 5.4), (2.2, y1+.2, 5.4), FR); tube([(2.2, 12.6, 2.), (2.2, 13.6, 2.)], rf, INOX); [tube([(2.2, q-.05, 2.), (2.2, q+.05, 2.)], rf+.08, FR) for q in (12.6, 13.6)]; box(1.4, 3.0, 12.5, 13.7, .25, .95, CONC); box(1.75, 2.65, 13.75, 14.75, .25, 1.6, CONC); lie(2.2, 13.85, 2., .32, .75, MM, (0, 1))
        pipe([(1.35, 13.1, 2.2), (1.35, 13.1, 4.4), (1.35, w[1]-rw, 4.4)], P2(.38, .44), LAGG, .6, (0, 1))
    with part("washer and stack"):
        revolve(w, [(.25, rw+.15), (.45, rw+.15), (.45, rw), (P2(7.6, 9.0), rw), (P2(8.4, 9.9), rk), (P2(16.6, 20.5), rk), (P2(16.6, 20.5), rk-.05), (P2(16., 20.), rk-.05), (P2(16., 20.), 0)], INOX, 48); [ring(w, rw, rw+.06, z, STEEL, .08) for z in (2.1, 5.6, P2(7.4, 8.8))]; [ring(w, rk, rk+.05, z, STEEL, .1) for z in P2((11., 14.), (13., 16.5))]; ring(w, rk, rk+.05, P2(15.3, 18.9), DARK, .7)
        yn = w[1]+rw; pipe([(1.35, yn, 2.4), (1.35, 17.45, 2.4), (1.35, 17.45, LIQ), (1.65, 17.45, LIQ)], .07, INOX, .18, (1, 0)); pump_(2.0, 17.45, BRUSH); zs = P2(6.6, 7.9); pipe([(2.36, 17.45, LIQ), (2.75, 17.45, LIQ), (2.75, 17.45, zs), (2.75, 16., zs), (1.35+rw, 16., zs)], .07, INOX, .18, (0, 1)); tube([(1.9, 16.7, 4.2), (2.75, 17.45, 4.2)], .05, FR)
        pipe([(1.35, w[1]-rw, 1.6), (1.35, 14.75, 1.6), (.7, 14.75, 1.6), (.7, 14.75, LIQ), (.7, 9.5, LIQ)], .07, INOX, .18, (1, 0)); [prop(.7, q, LIQ-.08) for q in (11.4, 13.)]
    with part("compressed air"): (box if not TWO else lambda a, b, c_, d, e, f_, mm: loft(a, b, c_, d, .15, [(e, 0), (f_-.15, 0), (f_, .1)], mm))(3.2, 4.6, 15.1, 16.2, .25, 1.75, P2(OX, SMOOTH)); box(3.35, 4.1, 15.07, 15.1, .7, 1.4, DARK); upright((3.95, 17.1), .42, .8, 2.7, INOX, 3); relief(3.95, 17.1, 2.95); tube([(3.95, 16.2, 1.2), (3.95, 16.7, 1.2)], .04, STEEL); yh = P2(10.6, 10.3); zh = z1+.2; tube([(3.8, 16.75, 2.3), (3.8, 11.9, 2.3), (3.2, 11.9, 2.3), (3.2, y1+.2, 2.3), (3.2, y1+.2, zh), (3.2, yh, zh)], .04, STEEL, .12); tube([(1.7, yh, zh), (4.2, yh, zh)], .08, STEEL); [tube([(3.2, y1-.02, z), (3.2, y1+.2, z)], .03, FR) for z in (5.6, 8.4)]; [box(x-.04, x+.04, yh-.04, yh+.04, z1-.02, zh, FR) for x in (1.8, 4.1)]; prop(3.8, 14.4, 2.26)
def heater():
    """Fresh air through a filter and past steam coils, a fan, and the duct to the drum's low end."""
    with part("air heater"):
        if TWO:
            x0, x1, y0, y1 = 5.85, 9.9, 7.65, 10.8; loft(x0, x1, y0, y1, .45, [(.25, 0), (5.0, 0), (5.6, .45)], SMOOTH); strip(x0, x1, y0, y1, .45, .25, .7, DARK); [box(x0-.04, x0+.02, y0+.6, y1-.6, 1.0+.24*k, 1.12+.24*k, DARK) for k in range(12)]; [box(x0+.6, x0+2.4, y0-.04, y0+.02, 1.0+.24*k, 1.12+.24*k, BRUSH) for k in range(12)]; box(8.55, 9.45, y0-.03, y0, .5, 2.5, BRUSH); body(7.6, 8.9, 8.5, 9.9, 5.55, 6.2, INOX, .15); [box(7.75+.25*k, 7.9+.25*k, 8.65, 9.75, 6.19, 6.22, DARK) for k in range(4)]; tube([(8.9, y1, 4.38), (8.9, 11.75, 4.38)], .42, LAGG); [tube([(8.9, q, 4.38), (8.9, q+.08, 4.38)], .55, STEEL) for q in (y1, 11.67)]; steps(6.5, y1+.08, .25, 6.7, (0, 1))
        else:
            box(5.8, 7.6, 7.75, 10.65, .4, 4.0, INOX); box(5.8, 7.6, 7.8, 10.6, .25, .4, CONC); [box(5.76, 5.8, 7.95, 10.45, .7+.26*k, .84+.26*k, DARK) for k in range(12)]; [box(5.75, 7.65, 7.7, 10.7, z, z+.09, FR) for z in (.4, 3.92)]; [box(x-.05, x+.05, 7.7, 7.75, .4, 4., FR) for x in (6.4, 7.0)]
            tube([(7.6, 9.2, 1.95), (7.95, 9.2, 1.95)], .75, INOX); tube([(7.95, 9.2, 1.95), (8.9, 9.2, 1.95)], 1.2, OX); [tube([(x-.05, 9.2, 1.95), (x+.05, 9.2, 1.95)], 1.27, FR) for x in (7.95, 8.9)]; box(7.9, 8.95, 8.4, 10., .25, .85, CONC); lie(9.1, 9.2, 1.95, .3, .72, BRUSH); box(9.0, 9.95, 8.9, 9.5, .25, 1.6, CONC)
    z = 3.9; r = P2(.38, .4)
    with part("hot air"): q = 5.9+P2(0, .2); tube(([(8.42, 8.2, 2.2), (8.42, 8.2, z)] if not TWO else [(9.9, 8.2, z)])+[(13.8, 8.2, z), (13.8, q, z)], r, LAGG, .62); tube([(13.8, q, z), (13.8, q+.09, z)], .52, STEEL); [tube([(x-.08, 8.2, z), (x+.08, 8.2, z)], .56, STEEL) for x in P2((11.3,), (9.98, 11.7))]
    with part("steam"): pipe([(18., 9., HEAT), (17.5, 9., HEAT), (17.5, 9., 3.68), (P2(7.6, 9.9), 9., 3.68)], .12, LAGG, .25); valve(17.75, 9., HEAT+.1); post(16.2, 9., 3.54, FR, .06); relief(16.9, 9., 3.78); pipe([(P2(5.8, 5.85), 10.2, .55), (5.35, 10.2, .55), (5.35, 11.4, .55), (3.45, 11.4, .55), (3.45, 14.9, .55), (2.95, 14.9, .55), (2.95, 16., .55), (1.35+P2(.95, 1.05), 16., .55)], .05, INOX, .14); tube([(5.35, 10.6, .55), (5.35, 10.85, .55)], .12, STEEL)
def bed():
    """The right size floats over a plate with holes: at G1 in cold air, at G2 first in warm, then in cold, dry air. Under it a closed screw, at G2 the coating drum."""
    y0, y1 = P2((12., 14.), (11.75, 14.25)); x0, x1 = P2((6.1, 11.6), (5.2, 11.75)); m = P2(INOX, SMOOTH); z0, z1, z2 = P2((3.2, 4.25, 6.), (3.75, 4.97, 7.2))
    with part("bed"):
        loft(x0, x1, y0, y1, P2(.12, .4), [(z0, 0), (z1, 0), (z2, 0), (z2+P2(.4, .55), P2(.3, .5))], m); strip(x0, x1, y0, y1, P2(.12, .4), z1-.05, z1+.05, FR if not TWO else INOX, .06); n = P2(5, 6)
        if TWO: strip(x0, x1, y0, y1, .4, z1+.75, z1+1.55, PANE); [box(x0+.5+(x1-x0-1.)*(k+.12)/6, x0+.5+(x1-x0-1.)*(k+.88)/6, y0-.05, y0-.035, z1+.8, z1+1.1, GRAN) for k in range(6)]; [box(x0+.5+(x1-x0-1.)*(k+.12)/6, x0+.5+(x1-x0-1.)*(k+.88)/6, y1+.035, y1+.05, z1+.8, z1+1.1, GRAN) for k in range(6)]; [strip(x0, x1, y0, y1, .4, z, z+.06, INOX, .05) for z in (z1+.7, z1+1.55)]
        else: [(tube([(x, y0-.04, z1+.8), (x, y0, z1+.8)], .28, FR), tube([(x, y0-.06, z1+.8), (x, y0-.02, z1+.8)], .2, GRAN), tube([(x, y1, z1+.8), (x, y1+.04, z1+.8)], .28, FR), tube([(x, y1+.02, z1+.8), (x, y1+.06, z1+.8)], .2, GRAN)) for x in (7., 8.3, 9.6)]; [post(x, q, 3.35, FR, .12) for x in (6.4, 8.8, 11.2) for q in (y0+.45, y1-.45)]; [tube([(a, q, .5), (b, q, 3.2)], .055, FR) for a, b in ((6.4, 8.8), (11.2, 8.8)) for q in (y1-.45,)]
        TWO and box(8.06, 8.14, y0-.05, y1+.05, z0-.03, z1+.02, INOX); steps(11.2, y1+.08, .25, z2+P2(1.5, 1.65), (0, 1)); k = P2(.4, .6); fence([(10.85, y1-k), (x0+k, y1-k), (x0+k, y0+k), (10.45, y0+k)], z2+P2(.4, .55), RL); fence([(11.35, y0+k), (x1-k, y0+k), (x1-k, y1-k)] , z2+P2(.4, .55), RL)
    with part("bed to screw"):
        if TWO: loft(x0-.62, x0+.02, 12.45, 13.55, .1, [(3.3, 0), (z1+.4, 0), (z1+.9, .2)], INOX)
        else: loft(x0-.62, x0+.02, 12.5, 13.5, .06, [(2.9, .1), (3.4, 0), (z1+.5, 0), (z1+.8, .15)], INOX); tube([(5.79, 13., 1.3), (5.79, 13., 3.0)], .22, INOX)
    if TWO:
        with part("coating drum"):
            a, b = 4.45, 11.85; [loft(a, b, y0, y1, .3, [(z, 0), (w_, 0)], m_) for z, w_, m_ in ((.25, .75, DARK), (.75, 3.35, INOX), (3.35, 3.45, BRUSH))]; [strip(a, b, y0, y1, .3, z, z+.06, BRUSH) for z in (1.35, 2.7)]; [post(x, q, 3.9, BRUSH, .12, 3.4) for x in (5.7, 8.5, 11.2) for q in (y0+.45, y1-.45)]
            for x, q, s, e in ((5.45, y1, 1, .62),): tube([(x, q, 2.03), (x, q+s*.08, 2.03)], e+.12, FR); tube([(x, q+s*.06, 2.03), (x, q+s*.1, 2.03)], e, INSIDE); tube([(x, q+s*.09, 2.03), (x, q+s*.13, 2.03)], e, GLASS_)
            q = y1+.105; e = .6; ar = [(5.45+e*math.cos(math.radians(a)), q, 2.03+e*math.sin(math.radians(a))) for a in range(-150, 1, 10)]; mesh(ar, [tuple(range(len(ar)))], GRAN); box(5.4, 5.5, y1+.1, y1+.115, 1.95, 2.6, INOX); [box(5.45+t-.04, 5.45+t+.04, y1+.1, y1+.112, 2.03, 2.5, STEEL) for t in (-.35, .3)]      # behind the round window the drum turns
            box(11.8, 12.1, 12.7, 13.3, .75, 1.5, INOX); lie(4.4, 13., 1.6, .24, .6, BRUSH, (-1, 0)); box(4.2, 4.5, 12.7, 13.3, 1.2, 2.1, FR); box(3.75, 4.35, 12.75, 13.25, .25, 1.3, CONC)
    else:
        with part("screw"): tube([(5.4, 13., 1.12), (12.1, 13., 1.12)], .24, GREYM); [tube([(x-.04, 13., 1.12), (x+.04, 13., 1.12)], .32, STEEL) for x in (5.45, 7.6, 9.8, 11.9)]; [post(x, 13., .92, FR, .06) for x in (6.6, 10.6)]; lie(5.2, 13., 1.12, .2, .5, BRUSH, (-1, 0)); box(4.6, 5.3, 12.8, 13.2, .25, .9, CONC)
    with part("air from the bed"): zz = P2(7.95, 9.3); xx = P2(6.9, 6.4); pipe([(xx, 13., z2+P2(.3, .5)), (xx, 13., zz), (4.1, 13., zz), (4.1, P2(11., 11.1), zz)], P2(.32, .38), LAGG, .5); tube([(4.1, 12., .25), (4.1, 12., zz-.36)], .07, FR); 
    with part("cold air"):
        if TWO:
            a, b, q0, q1 = 6.3, 11.95, 15.16, 17.8; loft(a, b, q0, q1, .3, [(.25, 0), (5.0, 0), (5.55, .45)], SMOOTH); strip(a, b, q0, q1, .3, .25, .7, DARK); [(box(6.85, 8.85, q1-.02, q1+.04, 1.1+.27*k, 1.24+.27*k, DARK), box(9.4, 11.4, q1-.02, q1+.04, 1.1+.27*k, 1.24+.27*k, BRUSH)) for k in range(11)]; tube([(7.2, 14.25, 4.38), (7.2, 15.16, 4.38)], .45, LAGG); [tube([(7.2, q, 4.38), (7.2, q+.08, 4.38)], .57, STEEL) for q in (14.25, 15.08)]
            revolve((10.2, 16.48), [(5.5, .8), (6.35, .8), (6.5, .65), (6.5, 0)], INOX, 48); motor_((10.2, 16.48, 6.5), .2, .45, BRUSH); [fan(7.42+1.33*k, 16.48, 5.55, .58, INOX, .35) for k in (0, 1)]; steps(9.65, 15.08, .25, 6.65, (0, -1))
        else:
            tube([(7.95, 16.3, 1.7), (8.9, 16.3, 1.7)], 1.0, OX); [tube([(x-.05, 16.3, 1.7), (x+.05, 16.3, 1.7)], 1.07, FR) for x in (7.95, 8.9)]; box(7.9, 8.95, 15.6, 17., .25, .8, CONC); lie(7.75, 16.3, 1.7, .28, .7, BRUSH, (-1, 0)); box(6.9, 7.7, 16., 16.6, .25, 1.4, CONC); tube([(8.9, 16.3, 1.7), (9.4, 16.3, 1.7)], .6, INOX); loft(9.4, 11.3, 15.2, 17.4, .12, [(.25, 0), (2.45, 0), (2.85, .3)], INOX); strip(9.4, 11.3, 15.2, 17.4, .12, .25, .4, FR); strip(9.4, 11.3, 15.2, 17.4, .12, 2.4, 2.48, FR); [(box(11.29, 11.34, 15.5, 17.1, .6+.24*k, .72+.24*k, DARK), box(9.7, 11.0, 17.39, 17.44, .6+.24*k, .72+.24*k, DARK)) for k in range(7)]; pipe([(8.42, 15.55, 1.9), (8.42, 15.55, 3.72), (8.42, 13.75, 3.72)], .34, LAGG, .45, (0, 1))
def store():
    c = SI; zc, zt = P2((3.6, 8.9), (3.75, 11.6)); k = P2(.8, 1.0)
    with part("lift 2"):
        x0, x1, y0, y1 = 12.05, 13.1, 12.58, 13.42; m = P2(OX, SMOOTH); box(x0-.04, x1+.04, y0-.04, y1+.04, .25, 1.6, P2(FR, BRUSH)); (loft if TWO else (lambda a, b, c_, d, q, lv, mm: box(a, b, c_, d, lv[0][0], lv[-1][0], mm)))(x0, x1, y0, y1, .14, [(1.6, 0), (T2-1.4, 0)], m); [box(x0-.03, x1+.03, y0-.03, y1+.03, z, z+.09, P2(FR, INOX)) for z in [1.6+(T2-3.)*q/5 for q in range(1, 5)]]; loft(x0-.12, x1+.12, y0-.1, y1+.1, .16, [(T2-1.4, .1), (T2-1.15, 0), (T2-.4, 0), (T2, .25)], INOX)
        zb = T2-2.3; box(11.9, 13.25, 13.45, 14.4, zb-.06, zb, FL); [tube([(x, 14.3, zb-.06), (x, 13.42, zb-1.2)], .05, FR) for x in (12.1, 13.05)]; fence([(12.85, 14.35), (13.2, 14.35), (13.2, 13.5)], zb, RL); fence([(12.25, 14.35), (11.95, 14.35), (11.95, 13.5)], zb, RL); steps(12.55, 14.48, .25, zb+1.1, (0, 1)); [tube([(12.55+t, 13.42, z), (12.55+t, 14.48, z)], .04, FR) for z in [zb*f for f in (.3, .62)] for t in (-.22, .22)]; lie(12.58, 13.65, T2-.8, .18, .45, BRUSH, (0, 1)); box(12.35, 12.8, 13.45, 14.1, T2-1.1, T2-.98, FR)
    with part("ties of lift 2"): [tube([(13.05, 13+t, z), (13.6, 13+t, z)], .06, FR) for z in P2((4.4, 8.3), (5.2, 10.)) for t in (-.25, .25)]
    with part("chute to silo"): pipe([(13.1, 13., T2-1.2), (13.25, 13., T2-1.35), (14.95, 13., zt+k+.35), (14.95, 13., zt+k*.6)], .23, INOX, .15)
    with part("silo"):
        revolve(c, [(1.72, .28), (zc, RS), (zt, RS), (zt+.08, RS+.05), (zt+.2, RS+.05), (zt+k, .35), (zt+k, 0)], P2(CREAMY, SMOOTH), 96); revolve(c, [(1.7, .3), (zc-.02, RS+.02)], INOX, 72); [ring(c, RS, RS+.06, z, P2(FR, INOX), .12) for z in P2((zc, 6.2), (zc, 6.4, 9.))]; band(c, RS, zt-1.3, .8, DARK); [tube([at(c, RS-.12, math.tau*(q+.5)/8, .25), at(c, RS-.12, math.tau*(q+.5)/8, zc+.2)], .13, FR) for q in range(8)]; ring(c, RS-.25, RS+.01, zc-.3, FR, .25)
        a = math.radians(-90); rail(c, RS-.05, zt+.2, a+.18, a-.18+math.tau, RL); steps(c[0], c[1]-RS-.12, .25, zt+1.3, (0, -1)); [tube([(c[0]+t, c[1]-RS, z), (c[0]+t, c[1]-RS-.12, z)], .04, FR) for z in (4.6, 7.2) for t in (-.22, .22)]; tube([(16.4, 13.4, zt+.3), (16.4, 13.4, zt+.9)], .2, INOX); ring((16.4, 13.4), 0, .3, zt+.9, STEEL, .08)
    with part("product out"): z = BULK; box(15.1, 15.7, 12.7, 13.3, 1.5, 1.75, STEEL); lie(15.4, 13.42, 1.6, .12, .3, BRUSH, (0, 1)); box(14.9, 17.98, 12.55, 13.45, z-.25, z-.17, FR); [box(14.9, 17.98, q-.04, q+.04, z-.25, z+.45, P2(GREYM, SMOOTH)) for q in (12.55, 13.45)]; box(14.95, 17.98, 12.6, 13.4, z-.17, z+.12, GRAN); box(14.9, 17.75, 12.52, 13.48, z+.45, z+.5, P2(GREYM, SMOOTH)); [box(17.88, 18., q-.07, q+.07, z-.3, z+.55, STEEL) for q in (12.52, 13.48)]; box(17.88, 18., 12.45, 13.55, z-.32, z-.2, STEEL); box(17.88, 18., 12.45, 13.55, z+.45, z+.57, STEEL); [post(x, 13., z-.25, FR, .1) for x in (15.2, 17.4)]; lie(14.75, 13., z+.1, .16, .35, BRUSH, (-1, 0))
    with part("coating tanks"):
        T = (((14.4, 16.5), .75, 2.2),) if not TWO else (((14.2, 16.55), .9, 3.4), ((16.6, 16.55), .9, 3.4))
        for (x, y), r, h in T: skirt((x, y), r, h, P2(INOX, INOX), .35); band((x, y), r, h*.55, .35, P2(FR, SMOOTH)) if not TWO else ring((x, y), r, r+.05, h*.5, DARK, .5); tube([(x, y, h+.15), (x, y, h+.5)], .22, STEEL); relief(x+.4, y+.3, h+.2)
        xe = P2(11.98, 11.85); r = T[0][1]; ye = 13.
        x, y = T[0][0]; pipe([(x-r, y, LIQ), (12.95, y, LIQ)], .06, INOX, None, (1, 0)); pump_(12.6, y, BRUSH); ze = P2(1.9, 2.4); pipe([(12.25, y, LIQ), (12.1, y, LIQ), (12.1, y, ze), (12.1, 14.55 if not TWO else 14.55, ze), (11.6, 14.55, ze), (11.6, P2(13., 14.25), ze)]+([(11.6, 13., 1.35)] if not TWO else []), .06, INOX, .14, (0, 1))
        if TWO: pipe([(16.6, 15.65, LIQ), (16.6, 15.3, LIQ), (16.35, 15.3, LIQ)], .06, INOX, .14, (1, 0)); pump_(16., 15.3, BRUSH); pipe([(15.65, 15.3, LIQ), (15.4, 15.3, LIQ), (15.4, 15.3, 2.95), (12.1, 15.3, 2.95), (12.1, 14.55, 2.95), (11.6, 14.55, 2.95), (11.6, 14.25, 2.95)], .06, INOX, .14, (0, 1)); prop(13.6, 15.3, 2.89)


with part("slab"): pad(0, 18, 0, 18)
box(-400, 500, -400, 500, -.3, -.02, GROUND)
with part("drum"): drum_()
with part("cradle"): cradle()
hoods(); slurry(); cutter(); lift1(); tower(); way_back(); dust(); heater(); bed(); store()
MARKS = dict(hot=(10.7, 7.9, 4.1), spray=(2.3, 1.6, P2(6.2, 6.6)), lift2=(12.6, 13.4, T2-3.6), wash=(1.35, 16.9, 5.2), pick=(10.84, 11.3, P2(9.0, 10.9)), tank=P2((14.4, 17.1, 1.6), (14.2, 17.3, 2.4)), slur=(2.9, 10.7, 1.6), coat=(5.45, 14.4, 2.03), drum=(7.4, 1.95, AX(.35).z), mouth=(14.6, 1.5, 4.2), drive=(9.9, 1.3, 3.2), lift=(15., 6.7, T1-3.5), screen=(11.8, 6.7, S2+1.6), silo=(16.6, 11.4, 7.), cyc=(5.9, 5.8, P2(11.6, 13.2)), filt=(3.4, 11., P2(8.6, 10.6)), stack=(1.7, 15.8, P2(13., 15.5)), back=(8., 6.2, C0+.3), cut=(14.4, .4, 1.1), melt=(1.3, 1.2, 1.), cooler=(17.4, 5.2, 3.5), heater=(7., 7.7, 3.4), bed=(8.6, 14.1, P2(5.6, 6.9)), air=P2((8.4, 17.2, 1.9), (9.1, 17.8, 3.9)))
for c_ in bpy.data.curves: c_.bevel_resolution = 14 if c_.bevel_depth > .4 else 5
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); SOLID = {}
from mathutils.bvhtree import BVHTree
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100: e_ = o.evaluated_get(dg); m_ = e_.to_mesh(); w_ = [o.matrix_world @ v.co for v in m_.vertices]; f_ = [tuple(q.vertices) for q in m_.polygons]; f_ and SOLID.__setitem__(o.name, (BVHTree.FromPolygons(w_, f_), w_, o.data.materials[0].name))
P = [p for t, w_, m in SOLID.values() for p in w_]; span = lambda w_: " ".join(f"{min(w[i] for w in w_):.2f}..{max(w[i] for w in w_):.2f}" for i in range(3)); OF = {n: k for k, v in PARTS.items() for n in v}
print("ON THE PLOT", WHAT, span(P), "parts", len(SOLID)); [print("PLOT EDGE", k, span(SOLID[n][1]), SOLID[n][2]) for k, v in PARTS.items() if k != "slab" for n in v if n in SOLID and any(min(w[i] for w in SOLID[n][1]) < -.001 or max(w[i] for w in SOLID[n][1]) > 18.001 for i in (0, 1))]
def brick(x0, x1, y0, y1, z0, z1): return BVHTree.FromPolygons([(a, b, c) for c in (z0, z1) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
for p_, u_, z0_, z1_ in LADDERS:                      # a climber: 0.5 m wide, 0.7 m deep, from 0.1 m above the foot to the top
    q_ = V((-u_.y, u_.x, 0)); b_ = [p_+u_*d+q_*k+U*z for z in (z0_+.1, z1_) for d, k in ((.08, -.25), (.08, .25), (.7, .25), (.7, -.25))]; t_ = BVHTree.FromPolygons(b_, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); off = min(min(b.x, b.y, 18-b.x, 18-b.y) for b in b_)
    print("PLOT LADDER", WHAT, tuple(round(v, 2) for v in p_[:2]), "off the plot" if off < 0 else "", [(OF.get(n), m, span(w)) for n, (t, w, m) in SOLID.items() if t_.overlap(t)])
if "clash" in sys.argv:                               # which named pieces touch or cut each other, and where
    NAMES = list(PARTS); lo = {n: [min(w[i] for w in SOLID[n][1]) for i in range(3)] for n in SOLID}; hi = {n: [max(w[i] for w in SOLID[n][1]) for i in range(3)] for n in SOLID}
    for i, a in enumerate(NAMES):
        for b in NAMES[i+1:]:
            if "slab" in (a, b): continue
            hit = [(p, q) for p in PARTS[a] for q in PARTS[b] if p in SOLID and q in SOLID and all(lo[p][k] <= hi[q][k] and lo[q][k] <= hi[p][k] for k in range(3)) and SOLID[p][0].overlap(SOLID[q][0])]
            if hit: X_ = [(max(lo[p][k], lo[q][k]), min(hi[p][k], hi[q][k])) for p, q in hit for k in range(3)]; print("CLASH", a, "|", b, len(hit), "; ".join(f"{SOLID[p][2]}/{SOLID[q][2]} @ "+" ".join(f"{max(lo[p][k], lo[q][k]):.2f}..{min(hi[p][k], hi[q][k]):.2f}" for k in range(3)) for p, q in hit[:3]))
if "sweep" in sys.argv:                               # how near what stands still comes to the turning drum: least gap for every piece
    prof = [(0, L, R), (.05, .25, R+.05), (9.5, 9.73, R+.05)]+[(L*k-.05, L*k+.05, R+.05) for k in (.35, .65)]+[(L*k-.45, L*k+.45, R+.05) for k in (.2, .8)]+[(L*k-.25, L*k+.25, R+.22) for k in (.2, .8)]+[(L*k-.17, L*k+.17, R+.2) for k in (.30, .42, .628, .70)]+[(L*.5-.18, L*.5+.18, RG+.055)]; best = {}
    for k, v in PARTS.items():
        if k in ("drum", "slab"): continue
        for n in v:
            if n not in SOLID or SOLID[n][2] == GRAN.name: continue
            w = SOLID[n][1]; ob = bpy.data.objects[n].evaluated_get(dg).to_mesh(); pts = [w[e.vertices[0]].lerp(w[e.vertices[1]], j/12) for e in ob.edges for j in range(13)] if len(ob.edges) < 6000 else w
            for q in pts:
                l = (q-A).dot(U_)
                if -.3 < l < L+.3:
                    d = (q-A-U_*l).length
                    for a_, b_, r_ in prof:
                        ax = max(a_-l, l-b_, 0); g_ = math.hypot(ax, max(0, d-r_)) if d > R-.1 else 9
                        if g_ < best.get((k, SOLID[n][2]), (9,))[0]: best[(k, SOLID[n][2])] = (g_, tuple(round(c, 2) for c in q), round(r_-R, 2))
    [print("SWEEP", WHAT, k, round(v[0], 3), v[1:]) for k, v in sorted(best.items(), key=lambda t: t[1][0]) if v[0] < .12]
if "walk" in sys.argv:                                # the free floor for a person 0.5 m wide; one may step over what is less than 0.55 m above the slab
    S_ = .25; n = 72; free = [[not any(t_.overlap(t) for nme, (t, w, m) in SOLID.items() if OF.get(nme) != "slab" and max(q.z for q in w) > .81) for i in range(n) for t_ in (brick(i*S_-.12, i*S_+.37, j*S_-.12, j*S_+.37, .82, 2.05),)] for j in range(n)]
    seen = {(i, j) for i in range(n) for j in (0, n-1) if free[j][i]} | {(i, j) for j in range(n) for i in (0, n-1) if free[j][i]}; seen = {q for q in seen if q[0] == n-1 or q[1] in (0, n-1)}; go = list(seen)
    while go:
        i, j = go.pop()
        for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= q[0] < n and 0 <= q[1] < n and free[q[1]][q[0]] and q not in seen: seen.add(q); go.append(q)
    feet = {(int((p+u*.4).x/S_), int((p+u*.4).y/S_)) for p, u, z, _ in LADDERS if z < .3}; [print("WALK", "".join("L" if (i, j) in feet and (i, j) in seen else "X" if (i, j) in feet else "." if (i, j) in seen else "o" if free[j][i] else "#" for i in range(n))) for j in range(n-1, -1, -1)]
for q in sys.argv:                                    # box:name:x0,x1,y0,y1,z0,z1 lists what stands in that box
    if q.startswith("box:"): n_, c_ = q.split(":")[1:]; t_ = brick(*eval(c_)); print("PLOT BOX", WHAT, n_, [(OF.get(n), m, span(w)) for n, (t, w, m) in SOLID.items() if t_.overlap(t)])
def view(name, d, aim=None, scale=31., w=1040, h=1300, fit=False):
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
    if fit:
        n = V(d).normalized(); R_ = V((-n.y, n.x, 0)).normalized(); T_ = n.cross(R_); a, b = [p.dot(R_) for p in P], [p.dot(T_) for p in P]; ca, cb = (min(a)+max(a))/2, (min(b)+max(b))/2; aim = R_*ca+T_*cb; scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13
    shoot(f"{OUT}/{name}_{WHAT}.png", aim, scale, w, h, MARKS, samples=24, d=d)
only = sys.argv[sys.argv.index("--")+3:]; [view(n_, eval(d_), eval(a_), float(k_), 1100, 900) for n_, a_, k_, d_ in (q.split(":")[1:] for q in only if q.startswith("near:"))]; FRONT, BACK_ = (.62, -1., .60), (-.62, 1., .60); quiet = any(q.split(":")[0] in ("near", "clash", "walk", "box") for q in only)
("plain" in only or not only) and view("plain", FRONT, w=1536, h=1024, fit=True)
if "front" in only or "back" in only or not only: people((5.2, .28), (17.2, 10.2)); ("front" in only or not only) and view("front", FRONT, (9, 9, 9.7), 40, 1360, 1040); ("back" in only or not only) and view("back", BACK_, (9, 9, 9.7), 40, 1360, 1040)
