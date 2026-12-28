"""Free drafts at true scale: the Contactor in four grades on 12 x 18 m (gauntlet, 27 December 2026). Gas goes up a tower, liquid rains down through it, and one takes
something out of the other. The tower stands in the same place at every grade, with a thick head on top and a tall glass strip in which the rain is seen falling.
blender -b --factory-startup --python docs/plans/contactor_draft.py -- g1|g2|g3|g4 FOLDER      renders FOLDER/plain_gN.png, front_gN.png and back_gN.png
python3 docs/plans/contactor_draft.py sheet FOLDER                                            joins them into gauntlet/contactor/draft.jpg and copies the plain ones"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/contactor"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1040, 1300; o = Image.new("RGB", (W*4, H*2+400), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Contactor, grades 1 to 4 on the same 12 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. Gas goes up the tower, liquid rains down through it behind the tall glass. The rain moves; the tower stands in the same place at every grade.", font=F(32), fill=GREY)
    T = (("G1, Tech Level 2: 13.5 m tall", "A tower of old silo and boiler rings under a wine vat,", "a lorry's fan, lorry radiators, a brick retort", dict(rain=("falling rain", 30, 560), vat=("vat on top", 90, 380), blower=("lorry fan", 30, 1130), cooler=("lorry radiators", 780, 1180), tank=("liquor tank", 420, 1210), drip=("drip drum", 800, 560), retort=("coal store", 820, 700))),
         ("G2, Tech Level 3: 16.5 m tall", "Adds a second column that cleans the liquid with steam,", "a plate exchanger, two filters, closed pumps", dict(rain=("falling rain", 30, 600), strip=("+ stripping column", 700, 330), filters=("+ filters", 850, 1010), blower=("blower", 30, 1130), cooler=("cooler over the pumps", 660, 1210), tank=("liquor tank", 330, 1230), boil=("+ reboiler", 860, 560))),
         ("G3, Tech Level 4: 20.4 m tall", "Both columns grow. Adds a guard bed for the last", "traces and a larger air cooler with four fans", dict(rain=("falling rain", 30, 560), strip=("stripping column", 770, 210), guard=("+ guard bed", 840, 420), filters=("filters", 890, 1010), blower=("blower", 30, 1130), cooler=("larger air cooler", 760, 1180), tank=("liquor tank", 330, 1230))),
         ("G4, Tech Level 5: 23.5 m tall", "Adds a second washing stage on top of the first and", "twin polishing columns. Cased, runs without people", dict(rain=("falling rain", 30, 600), stage=("+ second washing stage", 30, 330), polish=("+ polishing columns", 700, 130), strip=("stripping column", 770, 420), blower=("blower", 30, 1130), cooler=("pump house", 800, 1180), tank=("liquor tank", 330, 1230))))
    for i, (head, a, b, tags) in enumerate(T):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m = json.load(open(D/f"front_{g}.png.json")); k = W/im.width; X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for q, (t, x, y) in tags.items():
            if q not in m: continue
            p = (X+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(26, 1))+24; x += X; y += 60; d.line((*p, x if x > p[0] else min(p[0], x+w), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+6), t, font=F(26, 1), fill="white")
        d.text((X+40, H+190), head, font=F(42, 1), fill=INK); [d.text((X+40, H+248+42*j), t, font=F(32), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    o.resize((W*4*3//5, (H*2+400)*3//5), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
exec((HERE/"liquid_reactor_draft.py").read_text().split("\ndef g1():")[0].split("sys.dont_write_bytecode = True\n", 1)[1])      # shapes and paints of the two reactors' drafts
G = int(WHAT[1]); A = (4.3, 9.4); S = (10., 13.2); D = (10.2, 9.4); TANK = (7., 3.); AW = -math.pi/4; K8 = math.cos(math.pi/8); FR = (RUST, mat("frame steel", "5b6367", .5, .35), DARK, BRUSH)[G-1]
GAS, LIQ, HEAT = .70, .90, 1.30                         # openings: 0.45, 0.65 and 1.05 m above the slab, whose top is at 0.25
FADE = [mat(f"fade{i}", h, .72, .05, q) for i, (h, q) in enumerate((("c4b897", .42), ("71889a", .36), ("7f9480", .4), ("a9aaa3", .38), ("a49878", .4), ("8d9ba0", .42), ("5f7f80", .36), ("cfcabb", .42)))]
WOOD = mat("grey timber", "6a6153", .92, 0, .12); PLANK = mat("grey planks", "7d7362", .92, 0, .18); STAVE = mat("grey staves", "75695a", .9, 0, .2)
OLDB = mat("grey old brick", "7b7166", .95, 0, .12)
WATER = mat("lit wet glass", "8fb5b3", .12); CLEAR = mat("clear pane", "cfe0e2", .04); CLEAR.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .2; DROP = mat("falling water", "f2fbfa", .2)
for m_, c_, e_ in ((WATER, (.36, .62, .62, 1), .35), (DROP, (1, 1, 1, 1), 1.3)): i_ = m_.node_tree.nodes["Principled BSDF"].inputs; i_["Emission Color"].default_value = c_; i_["Emission Strength"].default_value = e_

def mesh(vs, fs, m): me = bpy.data.meshes.new("m"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(o); return add(o, m)
def plate(c, a, x, w, d0, d1, z0, z1, m):
    """An upright board that looks out at angle a: x aside, w wide, from d0 to d1 out of the middle c."""
    u = V((math.cos(a), math.sin(a), 0)); s = V((-u.y, u.x, 0)); return mesh([V((*c, 0))+u*d_+s*(x+q*w/2)+U*z for z in (z0, z1) for d_, q in ((d0, -1), (d0, 1), (d1, 1), (d1, -1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def octo(c, prof, m): return mesh([(c[0]+r/K8*math.cos(math.tau*(i+.5)/8), c[1]+r/K8*math.sin(math.tau*(i+.5)/8), z) for z, r in prof for i in range(8)], [(j*8+i, j*8+(i+1) % 8, j*8+8+(i+1) % 8, j*8+8+i) for j in range(len(prof)-1) for i in range(8)], m)      # eight sides that look along the pipes; r to the flat
def dome(z, r, k=.45, n=.3): return [(z+r*k*math.sin(t*math.pi/16), max(n, r*math.cos(t*math.pi/16))) for t in range(9)]+[(z+r*k, 0)]
def pipe(P, r, m, bend=None, ends=(1, 1)):
    """A pipe with a flange at each end and pairs of flanges on its long straights."""
    tube(P, r, m, bend or max(.3, r*1.7)); P = [V(p) for p in P]; jm = RUST if G == 1 else STEEL
    for on, p, q in ((ends[0], P[0], P[1]), (ends[1], P[-1], P[-2])): on and tube([p, p+(q-p).normalized()*.1], r*1.5, jm)
    for p, q in zip(P, P[1:]):
        L = (q-p).length; u = (q-p).normalized(); [tube([p+u*(t-.09), p+u*(t+.09)], r*1.42, jm) for t in ([L/2] if 1.8 < L < 6 else [L/3, 2*L/3] if L >= 6 else [])]
def prop(x, y, z, m=None): box(x-.07, x+.07, y-.07, y+.07, .25, z, m or FR); box(x-.18, x+.18, y-.18, y+.18, .25, .3, m or FR)
def pmp(x, y, m, w=1.): box(x-1., x+1., y-.38, y+.38, .25, .5, CONC if G > 1 else WOOD); tube([(x+.05, y, LIQ), (x+.95, y, LIQ)], .3*w, m); tube([(x-.8, y, LIQ), (x-.35, y, LIQ)], .4*w, FR if G < 3 else STEEL); tube([(x-.35, y, LIQ), (x+.05, y, LIQ)], .12, STEEL)
def rail(c, r, z, a0=0., a1=math.tau, m=YEL):
    n = max(1, math.ceil((a1-a0)*r/1.6)); Q = [(c[0]+r*math.cos(a0+(a1-a0)*i/n), c[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]; [tube([(*q, z+h) for q in Q], .035, m, .1 if n > 1 else None) for h in (.55, 1.1)]; [tube([(*q, z), (*q, z+1.1)], .035, m) for q in Q]
def walk(c, r0, r1, z, m, rl, a0=0., a1=math.tau, P=(), foot=.25, gate=None):
    """A round walkway, whole or in part, on slim round pillars at its edge."""
    n = max(8, int(64*(a1-a0)/math.tau)); full = a1-a0 > 6.2; vs = [(c[0]+r*math.cos(a0+(a1-a0)*i/n), c[1]+r*math.sin(a0+(a1-a0)*i/n), h) for i in range(n+1) for r, h in ((r0, z), (r1, z), (r1, z-.28), (r0, z-.1))]
    mesh(vs, [(4*i+k, 4*i+(k+1) % 4, 4*i+4+(k+1) % 4, 4*i+4+k) for i in range(n) for k in range(4)]+([] if full else [(0, 1, 2, 3), (4*n+3, 4*n+2, 4*n+1, 4*n)]), m); g = gate and math.radians(gate)+(math.tau if math.radians(gate) < a0 else 0); [rail(c, r1-.05, z, a, b, rl) for a, b in (((a0, a1),) if not gate else ((g+.3/r1, g-.3/r1+math.tau),) if full else ((a0, g-.3/r1), (g+.3/r1, a1)))]; [tube([at(c, r1+.09, math.radians(a), foot), at(c, r1+.09, math.radians(a), z)], .1, WOOD if G == 1 else m) for a in P]
def rain(r, z0, z1, w, fr, n, bar, c=A):
    """The telling part: a tall framed strip of thick glass; behind it wet packing, and drops that fall."""
    plate(c, AW, 0, w+.34, r-.4, r+.16, z0-.18, z1+.18, fr); plate(c, AW, 0, w, r, r+.18, z0, z1, WATER); e = random.Random(4); k = int((z1-z0)/.42)
    for i in range(1, k): z = z0+(z1-z0)*i/k; plate(c, AW, 0, w, r+.1, r+.2, z-.035, z+.035, bar)
    for i in range(int((z1-z0)*w*9)): x = e.uniform(-.46, .46)*w; z = e.uniform(z0+.05, z1-.5); plate(c, AW, x, .035, r+.2, r+.225, z, z+e.uniform(.22, .5), DROP)
    [plate(c, AW, 0, w+.34, r, r+.27, z0+(z1-z0)*i/n-.07, z0+(z1-z0)*i/n+.07, fr) for i in range(n+1)]; [plate(c, AW, q*(w/2+.09), .16, r, r+.27, z0-.16, z1+.16, fr) for q in (-1, 1)]
def upright(c, r, z0, z1, m, legs_=4, foot=.25, k=.45, n=48):
    """An upright vessel on legs: dished foot, domed head."""
    revolve(c, [(z0-r*.4, .15), (z0-r*.25, r*.62), (z0, r)]+dome(z1, r, k, .15), m, n); [box(*(lambda p: (p.x-.09, p.x+.09, p.y-.09, p.y+.09))(at(c, r*.93, math.tau*(i+.5)/legs_, 0)), foot, z0+.3, FR) for i in range(legs_)]; return z1+r*k
def skirt(c, r, z1, m, k=.5, foot=.25, n=64): revolve(c, [(foot, r+.28), (foot+.35, r+.28), (foot+.6, r), (z1, r)]+dome(z1, r, k)[1:], m, n); return z1+r*k
def band(c, r, z, h, m): revolve(c, [(z, r), (z, r+.05), (z+h, r+.05), (z+h, r)], m, 72)
def valve(x, y, z): tube([(x, y, z), (x, y, z+.45)], .06, STEEL); ring((x, y), .1, .22, z+.42, STEEL if G > 1 else RUST, .06)
def relief(x, y, z): tube([(x, y, z-.1), (x, y, z+.3)], .07, STEEL); tube([(x, y, z+.3), (x, y, z+.55)], .12, STEEL); tube([(x, y, z+.42), (x+.3, y, z+.42)], .06, STEEL)
LADDERS = []
def steps(x, y, z0, z1, out, m=YEL):
    """A ladder whose middle is at x, y; the climber stands on the side `out`. The check at the end looks for things in his way."""
    u = V((*out, 0)).normalized(); q = V((-u.y, u.x, 0))*.225; p = V((x, y, 0)); [tube([p+q*k+U*z0, p+q*k+U*z1], .05, m) for k in (-1, 1)]; [tube([p-q+U*z, p+q+U*z], .03, m) for z in [z0+.4*k for k in range(1, int((z1-z0)/.4))]]; LADDERS.append((p, u, z0, z1))
def climb(c, r, a, z0, z1, t=0.): a = math.radians(a); u = V((math.cos(a), math.sin(a))); q = V((*c,))+u*r+V((-u.y, u.x))*t; steps(q.x, q.y, z0, z1, u)
def arm(p, q, m=None): tube([p, q], .055, m or FR); tube([V(q)-U*.07, V(q)+U*.07], .24, m or FR)
def inline(x, y, m):
    """A pump in the line with its motor upright on top: the pipe is free on both sides."""
    box(x-.3, x+.3, y-.3, y+.3, .25, .55, CONC); tube([(x, y, LIQ-.32), (x, y, LIQ+.3)], .36, FR); tube([(x, y, LIQ+.3), (x, y, LIQ+.55)], .17, STEEL); tube([(x, y, LIQ+.55), (x, y, LIQ+1.45)], .27, m); [tube([(x, y, LIQ+.66+.11*k), (x, y, LIQ+.7+.11*k)], .31, m) for k in range(7)]; tube([(x, y, LIQ+1.45), (x, y, LIQ+1.55)], .2, FR)
def hatch(c, R, a, z): u = V((math.cos(a), math.sin(a), 0)); q = V((*c, z)); tube([q+u*(R-.1), q+u*(R+.3)], .45, FR); tube([q+u*(R+.3), q+u*(R+.42)], .56, STEEL)
def beam_table(x0, x1, y0, y1, z, m, Y, w=.12):
    [box(x-w, x+w, y-w, y+w, .25, z-.25, m) for x in (x0+w, x1-w) for y in Y]; [box(x-w+.012, x+w-.012, y0+.012, y1-.012, z-.29, z-.012, m) for x in (x0+w, x1-w)]; [box(x0, x1, y-w, y+w, z-.3, z, m) for y in Y]


def circuit(zc, zh, rh, m, r=.17, ry=None):
    """The streams that are the same at every grade. Gas: west edge, blower, tower. Liquid: front edge, tank, pump, cooler, the tower's head."""
    y = ry or A[1]; pipe([(TANK[0], 0, LIQ), (TANK[0], TANK[1]-1.5, LIQ)], r, m); [pipe(q, r, m, None, e) for q, e in ((([(TANK[0]+1.5, 3., LIQ), (12., 3., LIQ)], (1, 1)),) if G == 1 else (([(TANK[0]+1.5, 3., LIQ), (10.05, 3., LIQ)], (1, 1)), ([(10.75, 3., LIQ), (12., 3., LIQ)], (1, 1))))]; valve(9.05, 3., LIQ+.1); pipe([(9.05, 3., LIQ), (9.05, 1.5, LIQ), (9.4, 1.5, LIQ)], r, m, .25, (0, 0)); pipe([(9.575, 1.5, LIQ+.33), (9.575, 1.5, zc-.2)], r, m)
    pipe([(9.3, 4.1, zc), (9.3, 5.7, zc), (8.2, 5.7, zc), (8.2, y, zc), (8.2, y, zh), (A[0]+rh, y, zh)] if not ry else [(9.3, 4.1, zc), (9.3, 5.7, zc), (8.2, 5.7, zc), (8.2, y, zc), (8.2, y, zh+.9), (A[0]+.3, y, zh+.9), (A[0]+.3, y, zh)], r, m, .35); prop(8.2, 7.4, zc-.1); prop(9.3, 5.7, zc-.1)
def blower(m, wheel, r=1.35, z=1.65):
    x = 2.3; tube([(x, 2.3, z), (x, 3.75, z)], r, m); [tube([(x, y-.06, z), (x, y+.06, z)], r+.1, FR) for y in (2.3, 3.75)]; box(x-1.2, x+1.2, 2.2, 3.85, .25, .6, CONC if G > 1 else OLDB); tube([(x, 2.3, z), (x, 2.0, z)], .7, wheel); tube([(x, 2.2, z), (x, 1.4, z)], .12, STEEL)
    pipe([(0, 5., GAS), (x, 5., GAS), (x, 5., z), (x, 3.85, z)], .33, PATCH[1] if G == 1 else LAG if G == 2 else INOX, .45); pipe([(x+.35, 3.02, z+.72), (A[0], 3.02, z+.72), (A[0], A[1]-1.8, z+.72)], .42, m if G > 1 else FADE[3], .75); prop(A[0], 5.4, z+.3)
def west(m1, m2, zr=2.55, posts=(6.4, 9.0, 11.6)):
    """Along the west edge, under the walkway: gas from the retort to the blower's inlet above (from G2 a thin pipe takes oxygen the other way), spent liquor to the north edge below."""
    pipe([(1., 14.3, zr), (1., 5., zr), (1., 5., GAS+.3)], .22, m1, .5, (0, 1)); pipe([(A[0]-1.7, A[1], LIQ), (1., A[1], LIQ), (1., 18., LIQ)], .17, m2, .35); G > 1 and pipe([(.6, 5., GAS), (.6, 5., zr), (.6, 14.3, zr), (.6, 14.3, 1.75), (1.95, 14.3, 1.75)], .07, STEEL, .3, (0, 1)); [(box(x-.06, x+.06, y-.06, y+.06, .25, zr-.2, FR if G > 1 else WOOD), box(.55, 1.45, y-.07, y+.07, zr-.34, zr-.2, FR if G > 1 else WOOD)) for x in (.6, 1.4) for y in posts]


def g1():
    """Recovered metal in many faded colours, timber and old brick."""
    r = 1.8; revolve(A, [(.25, 2.15), (1.15, 2.15), (1.25, 2.0), (1.25, 0)], OLDB, 40, False); [ring(A, 2.12, 2.2, .5+.3*k, CONC, .03) for k in range(2)]; Z = (1.25, 3.0, 4.7, 6.3, 7.8, 9.5)
    for i, (a, b) in enumerate(zip(Z, Z[1:])): q = r+.05*(i % 2); revolve(A, [(a, q), (b, q), (b, 0)], FADE[(0, 1, 2, 7, 4)[i]], 72); ring(A, q-.05, r+.2, b-.09, RUST, .18); ring(A, q, q+.05, (a+b)/2, RUST, .1)
    e = random.Random(8); [plate(A, a, 0, e.uniform(.6, .9), r-.3, r+.09, z, z+e.uniform(.7, 1.1), FADE[k]) for a, z, k in ((-1.65, 1.6, 5), (-.12, 3.4, 4), (.35, 5.1, 1), (-1.75, 5.0, 0), (-1.7, 8.1, 5), (.1, 8.2, 2), (2.4, 3.3, 5), (1.9, 6.6, 1), (2.9, 5.0, 4), (2.2, 8.1, 5))]
    rain(r+.03, 4.25, 8.35, 1.35, RUST, 3, WOOD)                                                                                  # three windows of an old bus, one above the other
    PO = (-80, -12, 45, 90, 135, 208, 240)
    for z, P in ((3.5, PO), (9.35, PO)): walk(A, r+.12, 3.1, z, PLANK, WOOD, P=P, gate=20.6); [tube([at(A, 1.9, math.radians(a), z-.25), at(A, 3.2, math.radians(a), z-.25)], .09, WOOD) for a in PO]
    steps(7.42, 10.575, .25, 10.4, (1, 0), WOOD)
    [box(A[0]+s-.13, A[0]+s+.13, A[1]-1.95, A[1]+1.95, 9.55, 9.85, RUST) for s in (-.9, 0, .9)]; boards(A[0]-1.6, A[0]+1.6, A[1]-1.6, A[1]+1.6, 9.95, WOOD); vat(A, 2.02, 9.95, 12.3, STAVE, hoops=5)               # a wine vat feeds the tower by its own weight
    circuit(3.65, 12.42, 0, RUST, .13, 11.2); [arm((6.75, 11.2, z), (8.2, 11.2, z), RUST) for z in (4.35, 9.25)]; tube([(6.8, 11.2, 4.35), (6.8, 11.2, 3.45)], .055, RUST); pmp(10.15, 1.5, FADE[3]); revolve((10.4, 3.), [(.25, .36), (.35, .36), (.35, .2), (1.55, .2), (1.55, 0)], DARK, 24); tube([(10.4, 3., 1.45), (11.1, 3.5, 2.0)], .045, STEEL)
    # Blower: a lorry's fan in a casing of old sheet, turned by the lorry's engine with a belt.
    blower(FADE[5], FADE[4]); z = 1.65; tube([(2.3, 1.62, z), (2.3, 1.8, z)], .72, RUST); tube([(2.3, 1.58, z), (2.3, 1.62, z)], .2, STEEL); tube([(4.35, 1.62, 1.35), (4.35, 1.8, 1.35)], .3, RUST); [tube([(2.3, 1.71, z+s*.73), (4.35, 1.71, 1.35+s*.31)], .05, DARK) for s in (-1, 1)]
    box(3.75, 4.95, .45, 1.6, .25, .6, WOOD); body(3.95, 4.75, .5, 1.55, .75, 1.75, DARK, .08); box(4.1, 4.6, .6, 1.45, 1.75, 1.98, TEAL); tube([(4.85, .8, 1.5), (5.15, .8, 1.5), (5.15, .8, 2.7)], .07, RUST, .2)
    # Liquor tank of patched boiler plate; the tower's foot drains into it.
    c = TANK; revolve(c, [(.25, 1.62), (1.7, 1.62), (1.7, 1.58), (3.0, 1.58), (3.0, 0)], FADE[2], 56); revolve(c, [(1.72, 1.59), (2.98, 1.6)], FADE[7], 56); [ring(c, 1.55, 1.7, z, RUST, .11) for z in (.3, 1.66, 2.9)]; [plate(c, a, 0, .7, 1.4, 1.67, z, z+.75, FADE[k]) for a, z, k in ((-1.0, .7, 4), (-.35, 2.0, 1), (-2.2, 1.95, 5))]; revolve(c, [(3.0, 1.68), (3.08, 1.68), (3.45, .25), (3.45, 0)], PLANK, 14, False)
    pipe([(A[0]+1.75, 9.4, LIQ+.1), (7., 9.4, LIQ+.1), (7., 4.55, LIQ+.1)], .14, RUST, .35); valve(7., 6.6, LIQ+.2); west(FADE[1], RUST)
    # Cooler: three lorry radiators lie on a timber stand over the pump, each with its fan.
    beam_table(8.9, 11.7, .55, 4.25, 3.3, WOOD, (.7, 4.1), .13); [tube([(x, .7, 1.6), (x, 2.2, 3.1)], .07, WOOD) for x in (9.03, 11.57)]
    for k in range(3): y = .62+1.22*k; box(9.0, 11.6, y, y+1.1, 3.32, 3.72, (FADE[4], DARK, FADE[6])[k]); box(9.2, 11.4, y+.06, y+1.04, 3.72, 3.75, DARK); [(ring((x, y+.55), .42, .5, 3.72, RUST, .24), [tube([(x, y+.55, 3.88), (x+.42*math.cos(a), y+.55+.42*math.sin(a), 3.88)], .05, (DARK, FADE[0], FADE[1])[k]) for a in [math.tau*i/5 for i in range(5)]], tube([(x, y+.55, 3.75), (x, y+.55, 3.95)], .1, RUST)) for x in (9.75, 10.85)]
    # Gas leaves under the vat and drops its last water in an old boiler drum.
    pipe([(A[0]+1.7, 9.4, 8.45), (D[0], 9.4, 8.45), (D[0], 9.4, 5.22)], .36, FADE[3], .7); revolve(D, [(.25, 1.2), (.7, 1.2), (.7, 1.05), (2.9, 1.05), (2.9, 1.1), (4.7, 1.1)]+dome(4.7, 1.1, .5), FADE[1], 56); revolve(D, [(2.9, 1.11), (4.7, 1.115)], FADE[0], 56); [ring(D, 1.05, 1.2, z, RUST, .12) for z in (2.85, 4.65, .72)]; revolve(D, [(.25, 1.23), (.72, 1.23)], OLDB, 40); relief(D[0]-.55, D[1], 5.15)
    pipe([(D[0], 8.35, 1.3), (D[0], 7.85, 1.3)], .27, FADE[3], None, (1, 1)); pipe([(D[0], 6.0, GAS), (D[0], 5., GAS), (12., 5., GAS)], .25, FADE[3], .45)
    x0, x1, y0, y1 = 8.75, 11.75, 6.05, 7.85; [box(x-.25, x+.25, y0+.1, y1-.1, .25, .62, OLDB) for x in (9.3, 11.2)]; box(x0, x1, y0, y1, .6, 2.35, FADE[4]); box(x0+.75, x0+1.7, y0-.03, y1+.03, .62, 2.33, FADE[2]); [box(x-.05, x+.05, y0-.06, y1+.06, .6, 2.35, RUST) for x in (x0+.2, x0+.75, x0+1.7, x1-.25)]; box(x0-.1, x1+.1, y0-.1, y1+.1, 2.35, 2.47, RUST); box(x0+.05, x1-.05, y0+.05, y1-.05, 2.47, 2.62, FADE[1]); [tube([(x, (y0+y1)/2-.35, 2.7), (x, (y0+y1)/2+.35, 2.7)], .06, RUST) for x in (9.5, 11.0)]
    # The retort: coal is baked in two iron barrels set in old brick. Behind it a flue of riveted pipe; beside it the coal under a roof of old sheets.
    x0, x1, y0, y1 = 2.0, 5.9, 13.3, 17.3; box(x0, x1, y0, y1, .25, 2.9, OLDB); box(x0-.12, x1+.12, y0-.12, y1+.12, 2.9, 3.1, OLDB); [box(x0-.05, x1+.05, y0-.05, y1+.05, z, z+.12, RUST) for z in (.9, 2.2)]
    for y in (14.3, 16.3): tube([(x1-.3, y, 1.75), (x1+.45, y, 1.75)], .52, FADE[3]); tube([(x1+.45, y, 1.75), (x1+.58, y, 1.75)], .64, RUST); tube([(x1+.58, y-.5, 1.75), (x1+.62, y+.5, 1.75)], .06, STEEL); box(x1, x1+.06, y-.35, y+.35, .4, .85, DARK); box(x1+.05, x1+.08, y-.2, y+.2, .5, .62, GLOW)
    pipe([(4.6, 14.3, 3.05), (4.6, 14.3, 4.3), (1., 14.3, 4.3), (1., 14.3, 2.55)], .22, FADE[1], .5, (1, 0)); box(1.9, 3.5, 15.6, 17.2, 3.1, 3.6, OLDB); revolve((2.7, 16.4), [(3.6, .5), (6.4, .5), (6.4, .46), (9.6, .46), (9.6, .4), (9.2, .4)], FADE[5], 32); [ring((2.7, 16.4), .45, .58, z, RUST, .1) for z in (3.62, 5.0, 6.36, 8.0, 9.4)]
    x0, x1, y0, y1 = 7.3, 11.75, 12.0, 17.6; [box(x-.11, x+.11, y-.11, y+.11, .25, h, WOOD) for x in (x0, (x0+x1)/2, x1) for y, h in ((y0, 3.3), (y1, 4.3))]
    for k in range(5): z = .3+.36*k; box(x0, x1, y1-.06, y1+.06, z, z+.32, PLANK); box(x1-.06, x1+.06, y0, y1, z, z+.32, PLANK); k < 3 and box(x0+1.9, x1, y0-.06, y0+.06, z, z+.32, PLANK)
    heap(9.8, 14.8, 2.0, 2.0, 4); heap(9.0, 15.8, 1.5, 1.5, 6); heap(10.4, 13.4, 1.3, 1.2, 9)
    for k in range(16): xx = 7.05+.3*k; h = .05*(k % 2); y = 14.6; mesh([(xx, y, 3.82+h), (xx+.3, y, 3.87-h), (xx+.3, 17.85, 4.42-h), (xx, 17.85, 4.37+h)], [(0, 1, 2, 3)], CORR if k % 5 else FADE[1])
    [tube([(x, 12., 3.25), (x, 17.7, 4.3)], .08, WOOD) for x in (x0, (x0+x1)/2, x1)]; box(x0, x1, 14.55, 14.75, 3.6, 3.8, WOOD); box(x0, x1, 11.95, 12.1, 3.1, 3.3, WOOD)
    [revolve((9.6+.72*k, 11.25+.1*(k % 2)), [(.25, .28), (1.1, .28), (1.05, 0)], (FADE[0], FADE[4], TEAL)[k], 20) for k in range(3)]; [box(.35+.0*j, 1.7, .5+.26*j, .7+.26*j, .25+.2*k, .42+.2*k, PLANK) for j in range(4) for k in range(3)]
    return dict(rain=at(A, 2.1, AW, 6.8), vat=(5., 7.6, 11.6), blower=(1.6, 2.3, 2.6), cooler=(10.9, .7, 3.7), tank=(6.6, 1.4, 2.2), drip=(11.1, 9., 4.2), retort=(10.2, 14.6, 4.0))


def packed(r, rh, z1, z2, m, mh, zt, sk=.25):
    """The tower itself from G2: a straight shell, a thicker head in which the liquid is spread and the drops are caught, a round top and the gas pipe out of it."""
    revolve(A, [(sk, r+.4), (.75, r+.4), (1.1, r), (z1, r)], m, 96); revolve(A, [(z1, r), (z1+.55, rh), (z2, rh)]+dome(z2, rh, .42)[1:], mh, 96); ring(A, .3, .62, z2+rh*.42-.06, STEEL, .2)
def exchanger_plates(m, fr=None):
    """A plate exchanger between the two columns: the hot clean liquid warms the loaded one on its way."""
    x0, x1, y0, y1 = 6.65, 8.45, 12.2, 14.2; fr = fr or FR; [box(x0, x1, a, b, .4, 3.0, fr) for a, b in ((y0, y0+.16), (y1-.16, y1))]; [box(x0+.12, x1-.12, y0+.2+.085*k, y0+.25+.085*k, .55, 2.85, (INOX, m)[k % 2]) for k in range(19)]; [tube([(x, y0-.12, z), (x, y1+.12, z)], .05, STEEL) for x in (x0+.07, x1-.07) for z in (.6, 1.4, 2.2, 2.85)]; box(x0, x1, y0, y1, .25, .4, CONC)
    pipe([(A[0]+1.7, 9.4, LIQ), (8.1, 9.4, LIQ), (8.1, 10.65, LIQ)], .19, INOX, .4); inline(8.1, 11., TEAL if G == 2 else BRUSH); pipe([(8.1, 11.35, LIQ), (8.1, y0, LIQ)], .19, INOX); pipe([(7., y0, 2.2), (7., TANK[1]+1.5, 2.2)], .17, LAG if G == 2 else INOX); prop(7., 10.9, 2.05); prop(7., 6.2, 2.05); valve(7., 7.6, 2.35)
def stripper(r, z1, m, trim, plat, zf, top):
    """The second, slimmer column: steam from the reboiler drives the gas out of the liquid. Its vapour is cooled and dripped back from a drum on a frame, with an air cooler above it."""
    h = skirt(S, r, z1, m); trim and band(S, r, z1-1.7, 1.2, trim); pipe([(8.0, S[1], 3.0), (8.0, S[1], zf), (S[0]-r, S[1], zf)], .15, INOX, .3); pipe([(S[0]-r-.2, S[1], LIQ), (8.45, S[1], LIQ)], .16, INOX)
    for z, a in plat: walk(S, r+.04, min(r+.85, 1.88), z, GRATE, YEL, math.radians(-150 if a else 0), math.radians(150 if a else 360), gate=-45)
    x, y, z, q = 7.6, 16.45, 1.6, (.72, .8)[G > 2]; exchanger((x, y, z), (11.6, y, z), q, LAG if G == 2 else INOX); [box(v-.15, v+.15, y-.5, y+.5, .25, z-q+.12, CONC) for v in (8.7, 10.9)]
    pipe([(7., 18., HEAT), (7., y, HEAT), (7., y, 3.2), (8.15, y, 3.2), (8.15, y, z+q)], .18, LAG, .3); pipe([(7., y, 3.2), (6.2, y, 3.2), (6.2, 14.3, 3.2), (5., 14.3, 3.2), (5., 14.3, 2.68)], .13, LAG, .25, (0, 1)); tube([(8.15, y, z-q), (8.15, y, .5), (7.35, y, .5), (7.35, y, .25)], .07, STEEL, .12); box(7.2, 7.5, y-.15, y+.15, .25, .3, FR); pipe([(10., y, z+q), (10., y, 3.3), (10., S[1]+r, 3.3)], .26, LAG, .4); pipe([(10., S[1]+r+.2, .5), (10., y, .5), (10., y, z-q+.02)], .12, INOX, .2)
    [arm((S[0]-r, S[1], z_), (8.0, S[1], z_)) for z_ in ((6.6,) if G == 2 else (4.8, 8.4))]; arm((D[0], S[1]-1.84, plat[1][0]-.12), (D[0], D[1]+.1, plat[1][0]-.12))
    # The frame over the reboiler: a reflux drum, and above it the condenser: a finned air cooler with two fans, one on each side of the column's vapour pipe.
    X = (7.75, 11.65); Y = (15.45, 17.45); zd = 4.3; [box(a-.13, a+.13, b-.13, b+.13, .25, zd+2.41, FR) for a in X for b in Y]; box(X[0]-.12, X[1]+.12, Y[0]-.12, Y[1]+.12, zd-.2, zd, GRATE); [box(X[0], X[1], b-.09, b+.09, zd-.45, zd-.2, FR) for b in Y]; [tube([(X[1], Y[0], .4), (X[1], Y[1], zd-.4)], .06, FR), tube([(X[1], Y[1], .4), (X[1], Y[0], zd-.4)], .06, FR)]
    shell((8.0, y, zd+.95), (11.4, y, zd+.95), .72, CREAMY if G == 2 else SMOOTH, zd); [box(X[0]-.12, X[1]+.12, b-.1, b+.1, zd+2.2, zd+2.4, FR) for b in Y]; [box(a-.1, a+.1, Y[0], Y[1], zd+2.2, zd+2.4, FR) for a in X]; relief(8.45, y, zd+1.6); relief(11.1, y, z+q)
    k = zd+2.4; body(8.0, 11.6, 15.5, 17.4, k, k+.62, OX, .06); [box(7.98, 11.62, 15.6, 17.3, k+h, k+h+.05, FR) for h in (.12, .24, .36, .48)]; [fan(x_, y, k+.62, .56, FR, .34) for x_ in (8.78, 10.98)] if G == 2 else [fan(x_, y, k+.62, .6, FR, .4) for x_ in (8.7, 10.96)]; pipe([(9.4, y, k), (9.4, y, zd+1.6)], .13, INOX)
    fence([(X[0], Y[0]), (X[1], Y[0]), (X[1], Y[1]), (X[0], Y[1]), (X[0], Y[0])], zd, YEL); steps(7.45, 15.83, .25, zd+1.1, (-1, 0))
    pipe([(*S, h-.05), (*S, top), (S[0], y, top), (S[0], y, zd+3.0)], .24 if G == 2 else .3, LAG if G == 2 else INOX, .7); pipe([(S[0], y-.68, 5.), (S[0], S[1]+r, 5.)], .09, INOX); relief(S[0]+.5, S[1], h-.25)
    return h
def filters(r, z, m, y0):
    """Two filters side by side: gas comes from the drum behind through a header, leaves at their feet, and goes to the east edge."""
    y, X = 6.75, (9.3, 11.13); pipe([(D[0], y0, 1.75), (D[0], 7.75, 1.75)], .22, INOX, None, (1, 0)); tube([(X[0]-.2, 7.75, 1.75), (X[1]+.2, 7.75, 1.75)], .2, INOX)
    for x in X: upright((x, y), r, 1.55, z, m); ring((x, y), r, r+.08, z-.6, FR, .16); relief(x, y, z+r*.45); tube([(x, 7.75, 1.75), (x, y+r-.05, 1.75)], .18, INOX); tube([(x, y, 1.25), (x, y, GAS), (D[0], y, GAS)], .2, INOX, .3)
    pipe([(D[0], y, GAS), (D[0], 5., GAS), (12., 5., GAS)], .24, INOX, .35, (0, 1))
def coal(hop, body_, zt, ox=False):
    """Coal goes from a closed hopper by a screw through a lined, heated tube and gives its gas; from G3 on it is burnt with oxygen under pressure."""
    x0, x1, y = 1.9, 5.9, 14.3; [box(a-.12, a+.12, b-.12, b+.12, .25, zt-1.6, FR) for a in (2.1, 4.3) for b in (15.6, 17.3)]; loft(1.95, 4.45, 15.05, 17.45, .3, [(zt-3.3, .95), (zt-1.6, 0), (zt, 0)], hop); loft(1.95, 4.45, 15.05, 17.45, .3, [(zt-.7, -.04), (zt-.2, -.04)], DARK); loft(1.95, 4.45, 15.05, 17.45, .3, [(zt, .0), (zt+.35, .5)], FR); tube([(3.2, 16.25, zt+.3), (3.2, 16.25, zt+.6)], .4, STEEL)
    tube([(3.2, 16.25, zt-3.2), (3.2, 16.25, 2.0)], .32, FR); tube([(3.2, 17.0, 1.7), (3.2, 14.6, 1.7)], .36, BRUSH); tube([(3.2, 17.0, 1.7), (3.2, 17.75, 1.7)], .27, FR); tube([(3.2, 16.9, 1.7), (3.2, 17.05, 1.7)], .46, FR);
    exchanger((x0, y, 1.75), (x1, y, 1.75), .95, body_); [box(a-.16, a+.16, y-.7, y+.7, .25, 1.05, CONC) for a in (2.9, 4.9)]; pipe([(4.4, y, 2.6), (4.4, y, 3.9), (1., y, 3.9), (1., y, 2.55)], .24, INOX if G > 2 else LAG, .5, (1, 0)); tube([(x1, y, 1.75), (x1+.12, y, 1.75)], .7, FR); tube([(x1+.1, y, 1.75), (x1+.2, y, 1.75)], .6, STEEL); [tube([(x1+.1, y+.65*math.cos(a), 1.75+.65*math.sin(a)), (x1+.2, y+.65*math.cos(a), 1.75+.65*math.sin(a))], .05, STEEL) for a in [math.tau*k/10 for k in range(10)]]; body(5.2, 5.85, y-.4, y+.4, .25, .7, FR, .04); tube([(5.5, y, .68), (5.5, y, .9)], .22, FR)      # a bolted door, and a closed bin for coke and ash
    body(4.5, 5.6, 15.55, 17.3, .25, 3.3, PALE, .12); [box(5.58, 5.63, 15.75+.52*k, 16.17+.52*k, .5, 2.6, FR) for k in range(3)]                      # the sulfur box: sour gas from the reflux drum leaves its sulfur here, the carbon dioxide goes on
    pipe([(8.0, 16.45, 5.1), (5.05, 16.45, 5.1), (5.05, 16.45, 3.3)], .12, INOX, .3); pipe([(5., 17.3, GAS), (5., 18., GAS)], .2, INOX)


def g2():
    """Clean, painted and stainless steel: a second column gives the liquid back, so nothing is thrown away."""
    r, rh = 1.8, 2.25; PO = (-80, -12, 45, 90, 135, 208, 240); packed(r, rh, 11.2, 13.4, OX, INOX, 15.9); [ring(A, r, r+.07, z, FR, .1) for z in (2.6, 10.6)]; band(A, rh, 11.95, .9, PURPLE); rain(r, 4.2, 10.2, 1.15, FR, 3, STEEL)
    walk(A, r+.04, 3.1, 3.5, GRATE, YEL, P=PO, gate=60); walk(A, r+.04, 3.1, 10.9, GRATE, YEL, P=PO, foot=3.5, gate=60); climb(A, 3.17, 60, .25, 12.0); pipe([(*A, 14.3), (*A, 15.95), (D[0], A[1], 15.95), (D[0], A[1], 5.88)], .36, LAG, .9); relief(A[0]-1.2, A[1], 14.1); hatch(A, r, 2.7, 2.3)
    circuit(3.75, 13.13, rh, INOX); arm((A[0]+r, 9.4, 7.3), (8.2, 9.4, 7.3)); arm((7.38, 9.4, 10.78), (8.2, 9.4, 10.78)); blower(OX, FR, 1.5, 1.72); tube([(2.3, .5, 1.72), (2.3, 1.5, 1.72)], .45, TEAL); [tube([(2.3, .6+.13*k, 1.72), (2.3, .64+.13*k, 1.72)], .49, TEAL) for k in range(7)]; box(1.8, 2.8, .5, 1.6, .25, 1.2, CONC); west(LAG, INOX)
    c = TANK; revolve(c, [(.25, 1.7), (.45, 1.7), (.45, 1.55), (3.0, 1.55)]+dome(3.0, 1.55, .3)[1:], CREAMY, 64); [ring(c, 1.55, 1.62, z, FR, .09) for z in (1.3, 2.5)]; rail(c, 1.45, 3.05, -math.pi+.62, math.pi+.17); steps(5.26, 2.3, .25, 4.15, (-1, 0)); [tube([(5.26, y, 2.95), (5.85, y, 2.95)], .04, YEL) for y in (2.08, 2.52)]; relief(7., 3., 3.4)
    revolve((4.85, 1.35), [(.25, .62), (2.5, .62)]+dome(2.5, .62, .4)[1:], INOX, 40); tube([(5.47, 1.35, .7), (5.75, 1.35, .7), (5.75, 2.1, .7)], .09, INOX, .2)
    beam_table(8.9, 11.7, .55, 4.25, 3.3, FR, (.7, 4.1)); [tube([(11.58, a, .4), (11.58, b, 3.1)], .05, FR) for a, b in ((.7, 2.3),)]; body(8.95, 11.65, .6, 4.2, 3.35, 4.3, OX, .1); [box(8.93, 11.67, .75, 4.05, z, z+.07, FR) for z in (3.55, 3.75, 3.95)]; [fan(10.3, y, 4.3, .8, FR, .45) for y in (1.5, 3.3)]; pmp(10.15, 1.5, TEAL); inline(10.4, 3., TEAL)
    # The drum that catches drops, and two filters in front of it.
    skirt(D, 1.0, 5.4, INOX); filters(.72, 5.2, OX, D[1]-1.0)
    exchanger_plates(BRUSH); stripper(1.0, 11.2, INOX, None, ((5.6, 1), (9.6, 0)), 9.0, 13.0); climb(S, 1.93, -45, .25, 10.7); coal(CREAMY, LAG, 6.4)
    return dict(rain=at(A, 2.1, AW, 7.4), strip=(10.7, 12.6, 8.2), filters=(11.5, 6.3, 5.), blower=(1.6, 2.3, 2.6), cooler=(11.2, .8, 4.), tank=(6.6, 1.6, 2.2), boil=(11.6, 16.2, 2.0))


def g3():
    """A full modern plant: both columns taller, a guard bed for the last traces, a big air cooler, a second level of machinery at the back."""
    r, rh = 2.05, 2.55; PO = (-80, -12, 45, 90, 135, 208, 240); packed(r, rh, 14.1, 16.9, INOX, OX, 19.8); [ring(A, r, r+.08, z, FR, .1) for z in (2.6, 13.6)]; band(A, rh, 15.0, 1.2, PURPLE); rain(r, 4.25, 13.0, 1.4, FR, 4, STEEL)
    walk(A, r+.04, 3.15, 3.5, GRATE, YEL, P=PO, gate=60); walk(A, r+.04, 3.15, 8.7, GRATE, YEL, AW+.55, AW+math.tau-.55, P=PO, foot=3.5, gate=60); walk(A, r+.04, 3.15, 13.8, GRATE, YEL, P=PO, foot=8.7, gate=60); climb(A, 3.22, 60, .25, 14.9)
    pipe([(*A, 17.9), (*A, 19.85), (D[0], A[1], 19.85), (D[0], A[1], 9.83)], .4, INOX, 1.0); relief(A[0]-1.3, A[1], 17.8); hatch(A, r, 2.7, 2.3)
    circuit(3.9, 16.54, rh, INOX, .2); [arm((7.42, 9.4, z), (8.2, 9.4, z)) for z in (8.58, 13.68)]; blower(INOX, FR, 1.62, 1.86); tube([(2.3, .4, 1.86), (2.3, 1.5, 1.86)], .55, BRUSH); [tube([(2.3, .5+.13*k, 1.86), (2.3, .54+.13*k, 1.86)], .6, BRUSH) for k in range(8)]; box(1.7, 2.9, .4, 1.6, .25, 1.35, CONC); west(INOX, INOX)
    c = TANK; revolve(c, [(.25, 1.78), (.5, 1.78), (.5, 1.62), (3.7, 1.62)]+dome(3.7, 1.62, .35)[1:], OX, 64); [ring(c, 1.62, 1.69, z, FR, .09) for z in (1.5, 3.1)]; rail(c, 1.5, 3.8, -math.pi+.62, math.pi+.17); steps(5.18, 2.3, .25, 4.9, (-1, 0)); [tube([(5.18, y, 3.7), (5.85, y, 3.7)], .04, YEL) for y in (2.08, 2.52)]; relief(7., 3., 4.2)
    revolve((4.85, 1.3), [(.25, .66), (3.2, .66)]+dome(3.2, .66, .4)[1:], INOX, 40); tube([(5.5, 1.3, .7), (5.75, 1.3, .7), (5.75, 2.1, .7)], .09, INOX, .2)
    beam_table(8.8, 11.8, .4, 4.3, 3.4, FR, (.6, 4.1), .14); [tube([(11.65, a, .4), (11.65, b, 3.2)], .06, FR) for a, b in ((.6, 2.4),)]; loft(8.8, 11.8, .4, 4.3, .35, [(3.45, .25), (3.75, 0), (4.6, 0)], OX); loft(8.8, 11.8, .4, 4.3, .35, [(3.95, -.03), (4.35, -.03)], DARK); [fan(9.55+1.5*i, 1.4+1.9*k, 4.6, .68, FR, .5) for i in range(2) for k in range(2)]; pmp(10.15, 1.5, BRUSH, 1.1); inline(10.4, 3., BRUSH)
    # Guard bed on the drum's place, the two filters in front of it.
    h = skirt(D, 1.3, 9.2, CREAMY); [ring(D, 1.3, 1.37, z, FR, .1) for z in (3.4, 6.4)]; walk(D, 1.34, 1.72, 7.4, GRATE, YEL, math.radians(-170), math.radians(155), gate=130); relief(D[0]+.6, D[1], h-.2);
    climb(D, 1.8, 130, .25, 8.5); filters(.75, 6.4, INOX, D[1]-1.3)
    exchanger_plates(LAG); stripper(1.3, 14.6, INOX, PURPLE, ((6.4, 1), (12.0, 0)), 11.4, 16.5); climb(S, 1.96, -45, .25, 13.1); coal(PALE, INOX, 7.4)
    return dict(rain=at(A, 2.3, AW, 9.), strip=(10.9, 12.4, 14.), guard=(11.2, 8.7, 8.7), filters=(11.6, 6.2, 5.6), blower=(1.6, 2.3, 2.8), cooler=(11.3, .5, 4.2), tank=(6.6, 1.5, 2.6))


def owalk(c, r0, r1, z, gap=True, m=None, gates={}):
    """gates: side number: (place along the side, depth of a small balcony) where a ladder meets the walkway."""
    m = m or BRUSH; q = [(c[0]+r/K8*math.cos(math.tau*(i+.5)/8), c[1]+r/K8*math.sin(math.tau*(i+.5)/8), h) for i in range(7, 16) for h, r in ((z-.1, r0), (z-.28, r1), (z, r1), (z, r0))]; n = 7 if gap else 8; mesh(q, [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for i in range(n) for k in range(4)]+([(0, 1, 2, 3), (31, 30, 29, 28)] if gap else []), m); P = [(c[0]+(r1-.06)/K8*math.cos(math.tau*(i+.5)/8), c[1]+(r1-.06)/K8*math.sin(math.tau*(i+.5)/8)) for i in range(7, 15)]; runs = [[P[0]]]
    for i in range(n):
        a, b = V(P[i]), V(P[(i+1) % 8])
        if i in gates:
            t, out = gates[i]; u = (b-a).normalized(); w = V((u.y, -u.x)); h = .55 if out else .33; k, l = (a+b)/2+u*(t-h), (a+b)/2+u*(t+h); runs[-1].append(tuple(k))
            if out: runs[-1] += [tuple(k+w*out), tuple(l+w*out), tuple(l)]; f = [(*q, y_) for y_ in (z-.28, z) for q in (k-w*.05, k+w*(out+.05), l+w*(out+.05), l-w*.05)]; mesh(f, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
            else: runs.append([tuple(l)])
        runs[-1].append(tuple(b))
    [fence(q, z, BRUSH) for q in runs]
def g4():
    """Driverless: the tower in a bevelled casing with a second washing stage on it, twin polishing columns, everything else in pale bodies with cut edges."""
    q = 2.4; octo(A, [(.25, q+.35), (.9, q+.35), (1.6, q), (13.1, q), (13.9, q+.45), (15.2, q+.45), (16.1, 1.75), (16.1, 0)], INOX); octo(A, [(2.0, q+.06), (12.7, q+.06)], SMOOTH); [tube([V((A[0]+(q+.05)/K8*math.cos(math.tau*(i+.5)/8), A[1]+(q+.05)/K8*math.sin(math.tau*(i+.5)/8), z)) for z in (1.7, 13.0)], .1, INOX) for i in range(8)]; octo(A, [(14.05, q+.5), (15.05, q+.5)], LILA)
    q2 = 1.75; octo(A, [(16.1, q2), (20.2, q2), (20.8, q2-.5)], INOX); octo(A, [(16.6, q2+.05), (19.8, q2+.05)], SMOOTH); revolve(A, [(20.6, 1.35)]+dome(20.8, 1.35, .5), INOX, 72); rain(q+.05, 4.4, 12.4, 1.45, DARK, 3, STEEL); rain(q2+.04, 16.9, 19.5, .95, DARK, 1, STEEL)
    owalk(A, q, 3.25, 3.6, False, gates={1: (.6, 0)}); owalk(A, q, 3.25, 8.6, gates={1: (.6, 0), 2: (-.7, .6)}); owalk(A, q2, 2.8, 16.2, False, gates={2: (-.7, 0)})
    PO = [(A[0]+3.32/K8*math.cos(math.tau*(i+.5)/8), A[1]+3.32/K8*math.sin(math.tau*(i+.5)/8)) for i in range(8)]; [tube([(*p, 2.75 if i in (3, 4) else .25), (*p, 8.6)], .09, BRUSH) for i, p in enumerate(PO)]; climb(A, 3.33, 45, .25, 9.7, .6); steps(A[0]+.7, A[1]+2.96, 8.6, 17.3, (0, 1))
    pipe([(*A, 21.4), (*A, 22.95), (D[0], A[1], 22.95), (D[0], A[1], 9.98)], .38, INOX, 1.0); relief(A[0]-.8, A[1], 21.2)
    # Front: the blower in its body with its wheel behind a round grille, the liquor tank, the pump house with the coolers on its flat roof.
    loft(.5, 4.05, .55, 4.35, .55, [(.25, 0), (2.95, 0), (3.7, .4)], SMOOTH); loft(.46, 4.09, .51, 4.39, .55, [(.25, 0), (.75, 0)], BRUSH); tube([(2.3, .72, 1.8), (2.3, .42, 1.8)], 1.05, INOX); tube([(2.3, .5, 1.8), (2.3, .4, 1.8)], .88, DARK); [tube([(2.3+.14*math.cos(a), .4, 1.8+.14*math.sin(a)), (2.3+.84*math.cos(a+.5), .4, 1.8+.84*math.sin(a+.5))], .07, BRUSH, .1) for a in [math.tau*k/9 for k in range(9)]]; tube([(2.3, .46, 1.8), (2.3, .37, 1.8)], .2, INOX); tube([(2.3, .33, 1.8), (2.3, .31, 1.8)], .95, CLEAR); bpy.ops.mesh.primitive_torus_add(major_radius=.98, minor_radius=.1, major_segments=64, rotation=(math.pi/2, 0, 0), location=(2.3, .33, 1.8)); add(bpy.context.object, INOX, True); [tube([(2.3+.98*math.cos(a), .34, 1.8+.98*math.sin(a)), (2.3+.98*math.cos(a), .19, 1.8+.98*math.sin(a))], .045, DARK) for a in [math.tau*k/14 for k in range(14)]]; steps(4.13, 3.57, .25, 4.8, (1, 0)); body(1.45, 3.15, 1.55, 3.35, 3.68, 4.25, BRUSH, .15); [box(1.7+.32*k, 1.86+.32*k, 1.7, 3.2, 4.24, 4.27, DARK) for k in range(4)]; box(4.03, 4.09, 1.2, 3.2, 1.1, 2.5, DARK); [box(4.05, 4.13, 1.2, 3.2, z, z+.08, BRUSH) for z in (1.3, 1.55, 1.8, 2.05, 2.3)]
    octo((4.85, 1.45), [(.25, .62), (.6, .62), (.75, .52), (3.0, .52), (3.4, .2), (3.4, 0)], INOX); octo((4.85, 1.45), [(1.0, .55), (2.7, .55)], SMOOTH); tube([(5.3, 1.45, .75), (5.8, 1.45, .75), (5.8, 2.2, .75)], .09, INOX, .2)
    pipe([(0, 5., GAS), (2.3, 5., GAS), (2.3, 4.35, GAS)], .33, INOX, .4); pipe([(3.6, 4.35, 2.0), (3.6, 5.0, 2.0), (A[0], 5.0, 2.0), (A[0], A[1]-q-.0, 2.0)], .45, INOX, .5)
    c = TANK; octo(c, [(.25, 1.7), (.7, 1.7), (1.0, 1.55), (3.7, 1.55), (4.3, 1.0), (4.3, 0)], INOX); octo(c, [(1.2, 1.6), (3.4, 1.6)], SMOOTH); revolve(c, [(4.3, .7), (4.55, .7), (4.55, 0)], STEEL, 40); relief(7.3, 3., 4.6)
    x0, x1, y0, y1 = 8.75, 11.75, .3, 4.4; loft(x0, x1, y0, y1, .5, [(.25, 0), (3.8, 0), (4.3, .2)], SMOOTH); loft(x0-.04, x1+.04, y0-.04, y1+.04, .5, [(1.9, 0), (2.8, 0)], PANE); loft(x0-.05, x1+.05, y0-.05, y1+.05, .5, [(.25, 0), (.8, 0)], BRUSH); [fan(9.63+1.24*i, 1.08+1.14*k, 4.3, .56, INOX, .4) for i in range(2) for k in range(3)]; steps(10.05, 4.47, .25, 5.4, (0, 1))
    pipe([(7., 0, LIQ), (7., 1.4, LIQ)], .19, INOX); pipe([(8.55, 3., LIQ+.1), (8.75, 3., LIQ+.1)], .3, INOX, None, (0, 0)); pipe([(11.75, 3., LIQ), (12., 3., LIQ)], .19, INOX, None, (0, 1)); [arm((a, 9.4, z), (8.45, 9.4, z)) for a, z in ((7.55, 8.5), (7.1, 16.08), (A[0]+q, 11.6))]; arm((D[0], 7.8, 12.78), (D[0], 9.4, 12.78)); pipe([(9.3, 4.4, 2.9), (9.3, 5.15, 2.9), (8.45, 5.15, 2.9), (8.45, 9.4, 2.9), (8.45, 9.4, 18.2), (A[0]+q2, 9.4, 18.2)], .19, INOX, .35); pipe([(8.45, 9.4, 14.6), (A[0]+q+.5, 9.4, 14.6)], .17, INOX, None, (0, 1))
    # The twin polishing columns, with the guard bed behind them; the filters are inside their common foot.
    F_ = ((9.55, 6.9), (11.05, 6.9)); loft(8.75, 11.8, 6.0, 7.8, .4, [(.25, 0), (2.4, 0), (2.9, .3)], INOX); loft(8.72, 11.83, 5.97, 7.83, .4, [(1.3, 0), (1.9, 0)], DARK)
    for i, f in enumerate(F_): revolve(f, [(2.6, .66), (15.6, .66)]+dome(15.6, .66, .6)[1:], INOX, 48); revolve(f, [(4.2, .7), (12.6, .7)], SMOOTH, 48); ring(f, .64, .72, 13.4, DARK, .12); ring(f, .64, .72, 14.6, DARK, .12); ring(f, .2, .4, 15.95, STEEL, .3)
    pipe([(9.55, 6.9, 16.1), (9.55, 6.9, 17.0), (11.05, 6.9, 17.0), (11.05, 6.9, 16.1)], .17, INOX, .4)
    for z in (7.6, 12.9): loft(8.75, 11.85, 5.95, 7.85, .45, [(z-.25, .1), (z-.05, 0), (z, 0)], BRUSH); fence([(9.2, 6.0), (11.4, 6.0), (11.8, 6.4), (11.8, 7.4), (11.4, 7.8), (9.2, 7.8), (8.8, 7.4), (8.8, 6.4), (9.2, 6.0)], z, BRUSH)
    steps(9.9, 5.85, .25, 14.0, (0, -1)); h = skirt(D, 1.3, 9.4, INOX); revolve(D, [(2.2, 1.35), (7.6, 1.35)], SMOOTH, 64); pipe([(D[0], 8.1, 1.2), (D[0], 7.8, 1.2)], .28, INOX, None, (0, 0)); pipe([(10.6, 6., GAS), (10.6, 5., GAS), (12., 5., GAS)], .26, INOX, .35); relief(D[0]+.6, D[1], h-.2)
    # Second column in its own casing, exchanger and boiler bodies behind it.
    q3 = 1.32; octo(S, [(.25, q3+.22), (.8, q3+.22), (1.3, q3), (15.4, q3), (16.2, q3-.4), (16.2, 0)], INOX); octo(S, [(4.6, q3+.05), (13.4, q3+.05)], SMOOTH); octo(S, [(13.8, q3+.06), (14.9, q3+.06)], LILA); revolve(S, [(16.2, .75)]+dome(16.3, .75, .5), INOX, 48); owalk(S, q3, 1.92, 12.6, False, gates={7: (0, 0)}); climb(S, 1.99, -45, .25, 13.7)
    loft(6.5, 8.35, 12.75, 14.75, .25, [(.25, 0), (2.8, 0), (3.4, .3)], SMOOTH); loft(6.46, 8.39, 12.71, 14.79, .25, [(1.4, 0), (2.1, 0)], DARK); pipe([(A[0]+q+.2, 9.4, LIQ), (7.85, 9.4, LIQ), (7.85, 12.75, LIQ)], .2, INOX, .4); pipe([(7., 12.75, 2.45), (7., 4.55, 2.45)], .18, INOX); motor_((7.2, 14.05, 3.42), .27, .85, BRUSH)      # the pump for the loaded liquid stands in the exchanger's casing, its motor on the roof
    pipe([(7.75, S[1], 3.35), (7.75, S[1], 11.), (S[0]-q3, S[1], 11.)], .16, INOX, .3); [arm((S[0]-q3, S[1], z), (7.75, S[1], z)) for z in (5.6, 8.4)]; tube([(8.3, S[1]+.15, 1.2), (8.9, S[1]+.15, 1.2)], .15, INOX)
    steps(11.2, 15.03, .25, 5.8, (0, -1)); loft(6.4, 11.75, 15.1, 17.55, .3, [(.25, 0), (3.9, 0), (4.7, .45)], INOX); loft(6.36, 11.79, 15.06, 17.59, .3, [(2.3, 0), (3.2, 0)], PANE); loft(6.35, 11.8, 15.05, 17.6, .3, [(.25, 0), (.8, 0)], DARK); [fan(7.6+1.15*k, 16.32, 4.7, .52, INOX, .4) for k in range(2)]; pipe([(7., 18., HEAT), (7., 17.55, HEAT)], .19, INOX, None, (1, 0)); pipe([(10., S[1]+q3, 3.2), (10., 15.1, 3.2)], .3, INOX, None, (0, 0)); pipe([(*S, 16.6), (*S, 17.7), (10., 16.3, 17.7), (10., 16.3, 4.7)], .28, INOX, .7)
    # Closed coal gasifier in the north-west corner, a low pipe house along the west edge.
    loft(1.9, 5.8, 13.4, 17.5, .55, [(.25, 0), (3.4, 0), (4.3, .6)], SMOOTH); loft(1.86, 5.84, 13.36, 17.54, .55, [(1.7, 0), (2.5, 0)], DARK); octo((3.1, 15.9), [(4.2, 1.0), (7.0, 1.0), (7.6, .55), (7.6, 0)], INOX); octo((3.1, 15.9), [(5.0, 1.04), (6.2, 1.04)], SMOOTH); box(5.78, 5.88, 14.0, 14.85, .55, 1.4, BRUSH); [tube([(5.86, a, b), (5.92, a, b)], .04, DARK) for a in (14.08, 14.77) for b in (.63, .97, 1.32)]; tube([(5.75, 16.3, 2.1), (6.45, 16.3, 2.1)], .3, INOX); pipe([(5., 17.5, GAS), (5., 18., GAS)], .2, INOX)
    loft(.3, 1.35, 6.2, 12.9, .3, [(.25, 0), (2.4, 0), (2.8, .25)], INOX); loft(.27, 1.38, 6.17, 12.93, .3, [(1.3, 0), (1.8, 0)], DARK); pipe([(.85, 12.9, 2.0), (.85, 14.6, 2.0), (1.9, 14.6, 2.0)], .22, INOX, .4); pipe([(.85, 6.2, GAS+.0), (.85, 5.3, GAS)], .22, INOX, None, (0, 0)); pipe([(1.35, 9.4, LIQ), (A[0]-q-.2, 9.4, LIQ)], .19, INOX, None, (0, 0)); pipe([(1., 12.9, LIQ), (1., 18., LIQ)], .19, INOX, None, (0, 1))
    return dict(rain=at(A, 2.7, AW, 9.), stage=at(A, 1.9, AW-.4, 18.6), polish=(10.8, 6.3, 14.8), strip=(11.2, 12.8, 11.4), blower=(1.6, .5, 2.4), cooler=(11.3, .5, 3.4), tank=(6.6, 1.5, 2.6))


box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 12, 0, 18); BIG = set(bpy.data.objects); MARKS = (g1, g2, g3, g4)[G-1](); people(*((5.9, .75), (11.3, 5.75 if G < 4 else 5.45)))
for c_ in bpy.data.curves: c_.bevel_resolution = 14 if c_.bevel_depth > .4 else 5
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
print("ON THE PLOT", WHAT, [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)])
from mathutils.bvhtree import BVHTree
SOLID = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100: e_ = o.evaluated_get(dg); m_ = e_.to_mesh(); w_ = [o.matrix_world @ v.co for v in m_.vertices]; f_ = [tuple(q.vertices) for q in m_.polygons]; f_ and SOLID.append((o, BVHTree.FromPolygons(w_, f_), w_))
for p_, u_, z0_, z1_ in LADDERS:                      # a climber: 0.5 m wide, 0.5 m deep, from 0.1 m above the foot to the top
    q_ = V((-u_.y, u_.x, 0)); b_ = [p_+u_*d+q_*k+U*z for z in (z0_+.1, z1_) for d, k in ((.08, -.25), (.08, .25), (.58, .25), (.58, -.25))]; t_ = BVHTree.FromPolygons(b_, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    off = min(min(b.x, b.y, 12-b.x, 18-b.y) for b in b_); hit = [(o.name, o.data.materials[0].name, tuple(round(min(w[i] for w in w_), 2) for i in range(3)), tuple(round(max(w[i] for w in w_), 2) for i in range(3))) for o, t, w_ in SOLID if t_.overlap(t)]; print("PLOT LADDER", WHAT, tuple(round(v, 2) for v in p_[:2]), "off the plot" if off < 0 else "", hit)
for q in sys.argv:                                     # box:name:x0,x1,y0,y1,z0,z1 lists what stands in that box
    if q.startswith("box:"): n_, c_ = q.split(":")[1:]; x_, X_, y_, Y_, z_, Z_ = eval(c_); t_ = BVHTree.FromPolygons([(a, b, c) for c in (z_, Z_) for a, b in ((x_, y_), (X_, y_), (X_, Y_), (x_, Y_))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); print("PLOT BOX", WHAT, n_, [(o.data.materials[0].name, *(f"{min(w[i] for w in w_):.2f}..{max(w[i] for w in w_):.2f}" for i in range(3))) for o, t, w_ in SOLID if t_.overlap(t)])
def view(name, d, aim=None, scale=31., w=1040, h=1300, fit=False):
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
    if fit:
        n = V(d).normalized(); R_ = V((-n.y, n.x, 0)).normalized(); T_ = n.cross(R_); a, b = [p.dot(R_) for p in P], [p.dot(T_) for p in P]; ca, cb = (min(a)+max(a))/2, (min(b)+max(b))/2; aim = R_*ca+T_*cb; scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.13
    shoot(f"{OUT}/{name}_{WHAT}.png", aim, scale, w, h, MARKS, samples=24, d=d)
only = sys.argv[sys.argv.index("--")+3:]; [view(n_, eval(d_), eval(a_), float(k_), 900, 900) for n_, a_, k_, d_ in (q.split(":")[1:] for q in only if q.startswith("near:"))]; FRONT, BACK_ = (.62, -1., .60), (-.62, 1., .60)
("plain" in only or not only) and view("plain", FRONT, w=1536, h=1024, fit=True); ("front" in only or not only) and view("front", FRONT, (6, 9, 9.7)); ("back" in only or not only) and view("back", BACK_, (6, 9, 9.7))
