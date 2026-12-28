"""Free drafts at true scale: the Contactor redrawn as a square glass rain tower, four grades on 12 x 18 m (owner, 28 December 2026). The first version looked too much
like the Gas Reactor. Now: an open square frame, four walls of glass with water raining inside from top to bottom, a flat slatted head with open water troughs. No dome,
no pipe bent over the top, no purple. The slim round column behind, the pumps, coolers and openings stay where they were (contactor_draft.py).
blender -b --factory-startup --python docs/plans/contactor_rain_draft.py -- g1|g2|g3|g4 FOLDER [plain] [front] [back] [near:name:aim:scale:dir]
blender -b --factory-startup --python docs/plans/contactor_rain_draft.py -- g1|g2|g3 FOLDER gas          the Gas Reactor's draft at the same scale
python3 docs/plans/contactor_rain_draft.py sheet FOLDER"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/contactor_rain"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1040, 1300; HG = 1440; o = Image.new("RGB", (W*4, H*2+400+HG+130), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Contactor, redrawn as a glass rain tower", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale on the same 12 x 18 m. Gas goes up the tower, water rains down through it. At the bottom the three Gas Reactors, for comparison.", font=F(34), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m = json.load(open(D/f"front_{g}.png.json")); X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); (D/f"plain_{g}.png").exists() and shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for q, (t, x, y) in tags.items():
            p = (X+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(26, 1))+24; x += X; y += 60; d.line((*p, x if x > p[0] else min(p[0], x+w), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+6), t, font=F(26, 1), fill="white")
        d.text((X+40, H+190), head, font=F(42, 1), fill=INK); [d.text((X+40, H+248+42*j), t, font=F(32), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    Y = H*2+430
    for i in range(3): im = Image.open(D/f"gas_g{i+1}.png").convert("RGB"); x = (W*4-3*1300)//2*i+1300*i; o.paste(im.crop((0, 1500-HG, 1300, 1500)), (x, Y)); d.text((x+40, Y+HG+20), f"Gas Reactor G{i+1}, from its draft", font=F(42, 1), fill=INK)
    o.resize((o.size[0]*3//5, o.size[1]*3//5), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G1, Tech Level 2", "A timber tower patched with old house and bus windows,", "wooden water troughs on top, a brick retort", dict(rain=("rain behind old windows", 30, 480), deck=("water troughs", 60, 330), blower=("lorry fan", 30, 1130), cooler=("lorry radiators", 700, 1180), drip=("drip drum", 800, 560))),
        ("G2, Tech Level 3", "Painted steel frame and glass. Adds a second column", "that cleans the water with steam, and two filters", dict(rain=("falling rain", 30, 420), deck=("water troughs", 60, 180), strip=("+ stripping column", 700, 330), filters=("+ filters", 850, 1010), blower=("fan house", 30, 1130), cooler=("cooler over the pumps", 660, 1180))),
        ("G3, Tech Level 4", "Taller, in stainless steel. Adds a guard bed for the last", "traces and a larger air cooler with four fans", dict(rain=("falling rain", 30, 420), deck=("water troughs", 60, 130), strip=("stripping column", 770, 210), guard=("+ guard bed", 840, 420), blower=("fan house", 30, 1130), cooler=("larger air cooler", 700, 1180))),
        ("G4, Tech Level 5", "Adds a second rain tower on top and twin polishing", "columns; its corners are cut. Runs without people", dict(rain=("falling rain", 30, 560), stage=("+ second rain tower", 30, 210), polish=("+ polishing columns", 740, 150), strip=("stripping column", 770, 330), blower=("fan house", 30, 1130), cooler=("pump house", 740, 1180))))
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
if "gas" in sys.argv:
    OUT_ = sys.argv[sys.argv.index("--")+2]; g_ = sys.argv[sys.argv.index("--")+1]; T_ = (HERE/"gas_reactor_draft.py").read_text(); sys.argv = sys.argv[:sys.argv.index("--")]+["--", g_, f"{OUT_}/gas_{g_}.png", "plain"]
    a_, b_ = T_.split("; Q = 1600 if"); exec(a_.replace('"plain" in sys.argv or pickup(4, -4.4)', "None")); shoot(f"{OUT_}/gas_{g_}.png", (8.4, 9., 11.2), 37.2, 1300, 1560, MARKS, samples=16, d=(.62, -1., .60)); sys.exit()
OLD = (HERE/"contactor_draft.py").read_text(); exec(OLD.split("sys.exit()\n", 1)[1].split("\ndef g1():")[0]); exec(OLD[OLD.index("\ndef exchanger_plates"):OLD.index("\ndef g2():")])      # shapes, paints and the pieces that stay
def paint(name, h, rough, metal, glow, e, alpha=1.):
    m = mat(name, h, rough, metal); i = m.node_tree.nodes["Principled BSDF"].inputs; i["Emission Color"].default_value = (*glow, 1); i["Emission Strength"].default_value = e; i["Alpha"].default_value = alpha; return m
PANES = paint("glass wall", "a9d6d9", .04, 0, (.4, .78, .8), .05, .2); MIST = paint("rain far off", "74b9bf", .3, 0, (.25, .62, .68), .25, .5); DROPS = paint("rain", "e2f7f8", .2, 0, (.72, .97, 1.), .8); SURF = paint("water", "7fbcc0", .06, 0, (.3, .62, .68), .22); FOAM = paint("foam", "eaf6f5", .6, 0, (.9, 1, 1), .35)
WHITEP = mat("white frame", "e4e4df", .38, .05); PALEF = mat("pale composite", "d3d4cf", .35, .05); HF = 2.75


def bar(a, b, w, h, m):
    """A square beam from a to b: w across, h high."""
    a, b = V(a), V(b); u = (b-a).normalized(); s = u.cross(U); s = V((1, 0, 0)) if s.length < .01 else s.normalized(); t = s.cross(u); return mesh([p+s*(i*w/2)+t*(j*h/2) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def duct(P, s, m, fl=None, ends=(1, 1)):
    """A square duct along straight runs, with a flange at each end and every 1.7 m."""
    P = [V(p) for p in P]; n = len(P)-1; fl = fl or FR
    for i, (p, q) in enumerate(zip(P, P[1:])):
        u = (q-p).normalized(); a, b = p+u*(s/2 if i else 0), q+u*(s/2 if i < n-1 else 0); bar(a, b, s, s, m); L = (b-a).length; k = max(1, int(L/1.7)); [bar(a+u*(L*j/k-.05), a+u*(L*j/k+.05), s+.16, s+.16, fl) for j in range(0 if i == 0 and ends[0] else 1, k+1 if i == n-1 and ends[1] else k)]
def square(h, z0, z1, m, t=.12, c=A):
    """Four thin walls."""
    x, y = c; [box(*q, z0, z1, m) for q in ((x-h, x+h, y-h, y-h+t), (x-h, x+h, y+h-t, y+h), (x-h, x-h+t, y-h+t, y+h-t), (x+h-t, x+h, y-h+t, y+h-t))]
def rainfall(h, z0, z1, n, c=A, hz=None):
    """Streaks of falling water in a square shaft; most of them near the glass, where one sees them."""
    e = random.Random(11); vs, fs = [], []
    for i in range(n):
        z = e.uniform(z0, z1); k = hz(z) if hz else h; a, b = e.uniform(-k, k), e.uniform(-k, k)
        if i % 5 < 3: a, b = ((a, -k+e.uniform(0, .25)) if i % 2 else (k-e.uniform(0, .25), b))
        L = e.uniform(.35, 1.15); w = e.uniform(.011, .024); x, y = c[0]+a, c[1]+b; t = min(z1, z+L); j = len(vs); vs += [(x-w, y, z), (x+w, y, z), (x+w*.5, y, t), (x-w*.5, y, t), (x, y-w, z), (x, y+w, z), (x, y+w*.5, t), (x, y-w*.5, t)]; fs += [(j, j+1, j+2, j+3), (j+4, j+5, j+6, j+7)]
    mesh(vs, fs, DROPS)
def grid(h, z, m, step=.42, c=A): [box(c[0]-h+step*(k+.5)-.025, c[0]-h+step*(k+.5)+.025, c[1]-h, c[1]+h, z-.09, z+.09, m) for k in range(int(2*h/step))]; [box(c[0]-h, c[0]+h, c[1]-h+step*(k+.5)-.025, c[1]-h+step*(k+.5)+.025, z-.05, z+.05, m) for k in range(int(2*h/step))]
def basin(m, rim, h=None):
    """The open basin at the foot: the glass shaft dips into the water, which closes it against the gas."""
    h = h or HF+.22; square(h, .25, 1.5, m, .16); square(h+.05, 1.42, 1.54, rim, .26); box(A[0]-h+.1, A[0]+h-.1, A[1]-h+.1, A[1]+h-.1, .3, 1.32, SURF)
def deck(h, z, m, n=5, c=A, wet=SURF, big=.62):
    """The open water deck on the head: a main channel fed by the riser and side troughs with notched rims, through whose floors the water goes down into the shaft."""
    x, y = c; square(h, z, z+.5, m, .1, c); box(x-h+.05, x+h-.05, y-h+.05, y+h-.05, z, z+.14, DARK); w = 2*(h-.1)/n
    for k in range(n): a = y-h+.1+w*k; [box(x-h+.1, x+h-.1, q-.03, q+.03, z+.1, z+.4, m) for q in (a+.12, a+w-.12)]; box(x-h+.1, x+h-.1, a+.12, a+w-.12, z+.12, z+.32, wet)
    [box(x+q-.05, x+q+.05, y-h+.1, y+h-.1, z+.1, z+.6, m) for q in (big-big*1.7, big+big*.1)]; box(x-big*.7, x+big*1.1, y-h+.1, y+h-.1, z+.12, z+.5, wet)
def slats(h, z0, z1, m, n, c=A, back=DARK, out=.12):
    """The slatted band of the head: sloping blades that catch the last drops."""
    x, y = c; box(x-h+.14, x+h-.14, y-h+.14, y+h-.14, z0, z1, back); s = (z1-z0)/n
    for k in range(n): a = z0+s*(k+.12); b = a+s*.62; rim_ = [(x+i*(h+o), y+j*(h+o), z) for z, o in ((a, out), (b, 0), (b-.05, -.02), (a-.05, out-.02)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mesh(rim_, [(4*r+i, 4*r+(i+1) % 4, 4*((r+1) % 4)+(i+1) % 4, 4*((r+1) % 4)+i) for r in range(4) for i in range(4)], m)
    [box(x+i*h-.09, x+i*h+.09, y+j*h-.09, y+j*h+.09, z0, z1, m) for i in (-1, 1) for j in (-1, 1)]
def gallery(h0, h1, z, m, rl, gap=None, c=A):
    """A walkway round the square head; gap: where a ladder comes up on the north side."""
    x, y = c; [box(*q, z-.16, z, m) for q in ((x-h1, x+h1, y-h1, y-h0), (x-h1, x-h0, y-h0, y+h1), (x+h0, x+h1, y-h0, y+h1))]; g = gap or x; [box(*q, y+h0, y+h1, z-.16, z, m) for q in ((x-h0, g-.42), (g+.42, x+h0))]; q = h1-.05; fence([(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q), (x-q, y-q)], z, rl)
def shaft(L, hg, fr, m, skin, mull, cross=None, w=.13, c=A, hf=HF, water=2600, gr=None, post_=None):
    """The rain shaft: glass on all four sides between the levels L, a frame of posts and beams outside it, trays of slats inside."""
    x, y = c; z0, z1 = L[0], L[-1]
    for j, (u, v) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        P_ = lambda a, d, z: V((x+(a if u == 0 else u*d), y+(a if v == 0 else v*d), z)); mesh([P_(-hg, hg, z0), P_(hg, hg, z0), P_(hg, hg, z1), P_(-hg, hg, z1)], [(0, 1, 2, 3)], PANES)
        for k in range(mull+1): a = -hg+2*hg*k/mull; bar(P_(a, hg+.03, z0), P_(a, hg+.03, z1), .09, .09, m)
        for k, z in enumerate(L): bar(P_(-hg, hg+.03, z), P_(hg, hg+.03, z), .1, .14, m); bar(P_(-hf, hf, z), P_(hf, hf, z), w*1.5, w*2, fr); [bar(P_(a, hg, z), P_(a, hf, z), .07, .07, fr) for a in (-hg, hg)]
        for a, b in zip(L, L[1:]): bar(P_(-hg, hg+.03, (a+b)/2), P_(hg, hg+.03, (a+b)/2), .06, .07, m)
        if cross == "back" and j in (2, 3): [(tube([P_(-hf, hf, a), P_(hf, hf, b)], .045, fr), tube([P_(hf, hf, a), P_(-hf, hf, b)], .045, fr)) for a, b in zip(L, L[1:])]
        if cross == "all": [(bar(P_(-hf, hf, a), P_(0, hf, (a+b)/2), .16, .2, fr), bar(P_(0, hf, (a+b)/2), P_(hf, hf, b), .16, .2, fr), bar(P_(hf, hf, a), P_(0, hf, (a+b)/2), .16, .2, fr), bar(P_(0, hf, (a+b)/2), P_(-hf, hf, b), .16, .2, fr)) for a, b in zip(L[::2], L[2::2])]
    zf = post_ if post_ is not None else .25; [box(x+i*hf-w, x+i*hf+w, y+j*hf-w, y+j*hf+w, zf, z1, fr) for i in (-1, 1) for j in (-1, 1)]; [grid(hg-.04, z, gr or m) for z in L[1:-1]] if c == A and hg > 2 else [grid(hg-.04, z, gr or m, .42, c) for z in L[1:-1]]
    [mesh([(x-hg*.9, y+q, z0), (x+hg*.9, y+q, z0), (x+hg*.9, y+q, z1), (x-hg*.9, y+q, z1)], [(0, 1, 2, 3)], MIST) for q in (-.9, .9)]; rainfall(hg-.05, z0-.1, z1-.05, water, c); square(hg+.02, skin[0], z0, skin[1], .1, c); [box(x-hg-.05, x+hg+.05, y-hg-.05, y+hg+.05, z, z+.08, fr) for z in skin[2:]]
def pressed(x0, x1, y0, y1, z0, z1, m, fl, n=3):
    """A square tank bolted together from pressed plates, as old water tanks are."""
    box(x0+.06, x1-.06, y0+.06, y1-.06, z0, z1, m)
    for u, a0, a1, b in ((0, x0, x1, y0), (0, x0, x1, y1), (1, y0, y1, x0), (1, y0, y1, x1)):
        o = -1 if b in (x0, y0) else 1; P_ = lambda a, d, z: (b+o*d-o*.06, a, z) if u else (a, b+o*d-o*.06, z); s, t = (a1-a0)/n, (z1-z0)/n
        for i in range(n):
            for j in range(n): p, q, r, v = a0+s*i+.06, a0+s*(i+1)-.06, z0+t*j+.06, z0+t*(j+1)-.06; e = .16; f = mesh([P_(p, 0, r), P_(q, 0, r), P_(q, 0, v), P_(p, 0, v), P_(p+e, .05, r+e), P_(q-e, .05, r+e), P_(q-e, .05, v-e), P_(p+e, .05, v-e), P_((p+q)/2, .1, (r+v)/2)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], m)
        for i in range(n+1): bar(P_(a0+s*i, .04, z0), P_(a0+s*i, .04, z1), .06, .1, fl); bar(P_(a0, .04, z0+t*i), P_(a1, .04, z0+t*i), .1, .06, fl)
    box(x0, x1, y0, y1, z1, z1+.08, fl)
def water(zc, zt, xe, m, r=.17, ry=7.7):
    """Front edge, tank, pump, cooler, and up the riser into the main channel of the deck."""
    pipe([(TANK[0], 0, LIQ), (TANK[0], TANK[1]-1.45, LIQ)], r, m); [pipe(q, r, m) for q in (([(TANK[0]+1.45, 3., LIQ), (12., 3., LIQ)],) if G == 1 else ([(TANK[0]+1.45, 3., LIQ), (10.05, 3., LIQ)], [(10.75, 3., LIQ), (12., 3., LIQ)]))]; valve(9.05, 3., LIQ+.1); pipe([(9.05, 3., LIQ), (9.05, 1.5, LIQ), (9.4, 1.5, LIQ)], r, m, .25, (0, 0)); pipe([(9.575, 1.5, LIQ+.33), (9.575, 1.5, zc-.2)], r, m)
    pipe([(9.3, 4.1, zc), (9.3, 5.7, zc), (8.2, 5.7, zc), (8.2, ry, zc), (8.2, ry, zt), (xe, ry, zt), (xe, ry, zt-.55)], r, m, .35); prop(8.2, 6.7, zc-.1); prop(9.3, 5.7, zc-.1)
def fanhouse(m, trim, mm, zt=2.9):
    """The fan stands in a square house with louvres; a square duct goes straight into the foot of the tower."""
    x0, x1, y0, y1 = 1.0, 3.9, .9, 3.85; k = .42 if G == 4 else .12; loft(x0, x1, y0, y1, k, [(.25, 0), (zt, 0), (zt+.12, .1)] if G < 4 else [(.25, 0), (zt-.1, 0), (zt+.12, .22)], m); loft(x0-.03, x1+.03, y0-.03, y1+.03, k, [(.25, 0), (.5, 0)], trim); box(1.35, 3.55, y0-.02, y0+.1, .75, zt-.35, DARK); [mesh([(1.35, y0-.12, z), (3.55, y0-.12, z), (3.55, y0+.02, z+.16), (1.35, y0+.02, z+.16)], [(0, 1, 2, 3), (3, 2, 1, 0)], trim) for z in [.8+.24*k for k in range(int((zt-1.2)/.24)+1)]]; [box(x1-.02, x1+.04, 1.3+.9*k, 2.05+.9*k, .7, zt-.4, trim) for k in range(2)]
    if G == 4: loft(1.45, 3.45, 1.65, 3.15, .2, [(zt+.1, 0), (zt+.55, 0), (zt+.75, .2)], trim)
    else:
        lie_ = [(1.5, 2.4, zt+.5), (2.7, 2.4, zt+.5)]; tube(lie_, .33, mm); [tube([(1.6+.16*k, 2.4, zt+.5), (1.64+.16*k, 2.4, zt+.5)], .37, mm) for k in range(7)]; box(1.4, 2.8, 2.1, 2.7, zt+.1, zt+.22, FR); box(2.85, 3.05, 1.9, 2.9, zt+.05, zt+.95, YEL if G < 4 else trim)
    pipe([(0, 5., GAS), (1.6, 5., GAS), (1.6, y1, GAS)], .33, LAG if G == 2 else INOX, .45); duct([(3.0, y1, 2.12), (3.0, A[1]-2.2, 2.12)], 1.1, m if G == 2 else INOX, trim)
def exchange(m, ye=None):
    """The plate exchanger between the columns, with the pipes led round the tower's square foot."""
    x0, x1, y0, y1 = 6.65, 8.45, 12.35, 14.3; [box(x0, x1, a, b, .4, 3.0, FR) for a, b in ((y0, y0+.16), (y1-.16, y1))]; [box(x0+.12, x1-.12, y0+.2+.085*k, y0+.25+.085*k, .55, 2.85, (INOX, m)[k % 2]) for k in range(18)]; [tube([(x, y0-.1, z), (x, y1+.1, z)], .05, STEEL) for x in (x0+.07, x1-.07) for z in (.6, 1.4, 2.2, 2.85)]; box(x0, x1, y0, y1, .25, .4, CONC)
    pipe([(A[0]+HF+.2, 9.4, LIQ), (8.1, 9.4, LIQ), (8.1, 10.65, LIQ)], .19, INOX, .4); inline(8.1, 11., TEAL if G == 2 else BRUSH); pipe([(8.1, 11.35, LIQ), (8.1, y0, LIQ)], .19, INOX); pipe([(7.5, y0, 2.2), (7.5, ye or TANK[1]+1.45, 2.2)], .15, LAG if G == 2 else INOX); prop(7.5, 6.2, 2.05); valve(7.5, 5.6, 2.3)
def stripping(r, z1, m, plat, zf):
    """As stripper(), but the vapour leaves at the column's side, not over its top, and no purple band."""
    T_ = OLD[OLD.index("def stripper"):OLD.index("\ndef filters")]; i = T_.index("pipe([(*S, h-.05)"); j = T_.index("; pipe([(S[0], y-.68, 5.)"); ns = dict(globals()); exec(T_[:i]+"pipe([(S[0], S[1]+r, z1-.7), (S[0], y, z1-.7), (S[0], y, zd+3.0)], .24 if G == 2 else .3, LAG if G == 2 else INOX, .7)"+T_[j:], ns); return ns["stripper"](r, z1, m, None, plat, zf, 0)
def tank(zt):
    c = TANK; pressed(5.55, 8.45, 1.55, 4.45, .45, zt, OX if G == 2 else INOX, FR if G == 2 else SMOOTH); [box(5.6, 8.4, y-.12, y+.12, .25, .45, CONC) for y in (1.8, 3., 4.2)]; fence([(5.62, 1.62), (8.38, 1.62), (8.38, 4.38), (5.62, 4.38), (5.62, 1.62)], zt+.08, YEL); steps(5.45, 2.5, .25, zt+1.1, (-1, 0)); box(6.6, 7.4, 2.6, 3.4, zt+.08, zt+.2, FR); relief(6.2, 3.8, zt+.1)
def head(L, zh, m, trim, hg_, rl, c=A, hf=HF, n=6, gal=.8, lad=None, dk=5):
    h = hf+.28; x, y = c; box(x-h, x+h, y-h, y+h, L[-1], L[-1]+.22, trim); slats(h, L[-1]+.22, zh, m, n, c); box(x-h-.12, x+h+.12, y-h-.12, y+h+.12, zh, zh+.14, trim); deck(h, zh+.14, m, dk, c); gal and gallery(h-.02, h+gal, L[-1]+.1, GRATE if G < 4 else BRUSH, rl, lad, c)

# ---- the top grade's tower has its four corners cut off (owner, 28 December): through basin, glass, frame, belt and head
def oct_(h, k, c=A): x, y = c; return [(x-h+k, y-h), (x+h-k, y-h), (x+h, y-h+k), (x+h, y+h-k), (x+h-k, y+h), (x-h+k, y+h), (x-h, y+h-k), (x-h, y-h+k)]
def cwall(h, k, z0, z1, m, t=.12, c=A):
    q = k-.586*t; vs = [(*p_, z) for h_, k_ in ((h, k), (h-t, q)) for z in (z0, z1) for p_ in oct_(h_, k_, c)]; return mesh(vs, [f for i in range(8) for j in ((i+1) % 8,) for f in ((i, j, 8+j, 8+i), (16+j, 16+i, 24+i, 24+j), (8+i, 8+j, 24+j, 24+i), (j, i, 16+i, 16+j))], m)
def cplate(h, k, z0, z1, m, c=A): vs = [(*p_, z) for z in (z0, z1) for p_ in oct_(h, k, c)]; return mesh(vs, [tuple(range(7, -1, -1)), tuple(range(8, 16))]+[(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)], m)
def cslats(h, k, z0, z1, m, n, c=A, out=.12):
    cplate(h-.14, k-.08, z0, z1, DARK, c); s_ = (z1-z0)/n
    for j in range(n): a = z0+s_*(j+.12); b = a+s_*.62; vs = [(*p_, z) for z, o in ((a, out), (b, 0), (b-.05, -.02), (a-.05, out-.02)) for p_ in oct_(h+o, k+.586*o, c)]; mesh(vs, [(8*q+i, 8*q+(i+1) % 8, 8*((q+1) % 4)+(i+1) % 8, 8*((q+1) % 4)+i) for q in range(4) for i in range(8)], m)
    [bar((*p_, z0), (*p_, z1), .14, .14, m) for p_ in oct_(h, k, c)]
def cdeck(h, k, z, m, n=5, c=A, big=.62):
    x, y = c; cwall(h, k, z, z+.5, m, .1, c); cplate(h-.05, k-.03, z, z+.14, DARK, c); w = 2*(h-.1)/n; far = lambda q: h-.12-max(0, abs(q)-(h-k))
    for j in range(n): a = -h+.1+w*j; e_ = min(far(a+.12), far(a+w-.12)); [box(x-far(q), x+far(q), y+q-.03, y+q+.03, z+.1, z+.4, m) for q in (a+.12, a+w-.12)]; box(x-e_, x+e_, y+a+.12, y+a+w-.12, z+.12, z+.32, SURF)
    [box(x+q-.05, x+q+.05, y-h+.1, y+h-.1, z+.1, z+.6, m) for q in (-big*.7, big*1.1)]; box(x-big*.7, x+big*1.1, y-h+.1, y+h-.1, z+.12, z+.5, SURF)
def cshaft(L, hg, kg, hf, kf, fr, m, skin, water, zf=.25, w=.13, c=A):
    """The rain shaft with cut corners: eight panes of glass between the levels, eight posts, and large crosses on the four broad sides."""
    x, y = c; z0, z1 = L[0], L[-1]; g = oct_(hg, kg, c); f = oct_(hf, kf, c); g3_ = [(px+(px-x)*.012, py+(py-y)*.012) for px, py in g]
    for i in range(8):
        a, b, u, v = g[i], g[(i+1) % 8], f[i], f[(i+1) % 8]; ga, gb = g3_[i], g3_[(i+1) % 8]; mesh([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)], PANES); bar((*ga, z0), (*ga, z1), .08, .08, m); bar((*u, zf), (*u, z1), w*2, w*2, fr); broad = i % 2 == 0
        for z in L: bar((*ga, z), (*gb, z), .08, .12, m); bar((*u, z), (*v, z), w*1.4, w*2, fr); bar((*a, z), (*u, z), .07, .07, m)
        if broad: q = ((ga[0]+gb[0])/2, (ga[1]+gb[1])/2); bar((*q, z0), (*q, z1), .06, .07, m); [(bar((*u, p_), (*v, q_), .15, .19, fr), bar((*v, p_), (*u, q_), .15, .19, fr)) for p_, q_ in zip(L[::2], L[2::2])]
        for p_, q_ in zip(L, L[1:]): bar((*ga, (p_+q_)/2), (*gb, (p_+q_)/2), .05, .06, m)
    st = .42; far = lambda q: hg-.05-max(0, abs(q)-(hg-kg))
    for z in L[1:-1]: [(box(x+q-.025, x+q+.025, y-far(q), y+far(q), z-.09, z+.09, m), box(x-far(q), x+far(q), y+q-.025, y+q+.025, z-.05, z+.05, m)) for q in [-hg+st*(j+.5) for j in range(int(2*hg/st))]]
    [mesh([(x-far(q), y+q, z0), (x+far(q), y+q, z0), (x+far(q), y+q, z1), (x-far(q), y+q, z1)], [(0, 1, 2, 3)], MIST) for q in (-hg*.4, hg*.4)]; e = random.Random(11); vs, fs = [], []; h = hg-.06; n = 0
    while n < water:
        a, b = e.uniform(-h, h), e.uniform(-h, h); j = n % 6
        if j in (0, 1): b = -h+e.uniform(0, .25)
        elif j in (2, 3): a = h-e.uniform(0, .25)
        elif j == 4: q = e.uniform(0, kg); i_, o_ = ((1, -1), (-1, -1), (1, 1))[n//6 % 3]; a, b = i_*(h-kg+q), o_*(h-q)
        if abs(a)+abs(b) > 2*h-kg+.03: n += j == 4; continue
        z = e.uniform(z0-.1, z1-.05); t = min(z1, z+e.uniform(.35, 1.15)); w_ = e.uniform(.011, .024); px, py = x+a, y+b; j = len(vs); vs += [(px-w_, py, z), (px+w_, py, z), (px+w_*.5, py, t), (px-w_*.5, py, t), (px, py-w_, z), (px, py+w_, z), (px, py+w_*.5, t), (px, py-w_*.5, t)]; fs += [(j, j+1, j+2, j+3), (j+4, j+5, j+6, j+7)]; n += 1
    mesh(vs, fs, DROPS); cwall(hg+.02, kg, skin[0], z0, skin[1], .1, c); [cplate(hg+.05, kg+.02, z, z+.08, fr, c) for z in skin[2:]]


def g1():
    """A timber tower with leaning walls, boarded behind, patched in front with every window that could be found."""
    x, y = A; zb, zt = 1.5, 11.2; hz = lambda z: 2.72-(z-zb)*.042; Q_ = lambda i, j, z, o=0.: V((x+i*(hz(z)+o), y+j*(hz(z)+o), z)); basin(OLDB, CONC, 2.95); [bar(Q_(i, j, .3), Q_(i, j, zt), .26, .26, WOOD) for i in (-1, 1) for j in (-1, 1)]
    F_ = ((0, -1), (1, 0), (0, 1), (-1, 0)); e = random.Random(5); fc = (FADE[0], FADE[2], FADE[6], FADE[1], FADE[7], RUST)
    def on(j, a, z, o=0.): u, v = F_[j]; h = hz(z)+o; return V((x+(a*hz(z) if u == 0 else u*h), y+(a*hz(z) if v == 0 else v*h), z))
    Z = (3.0, 5.05, 7.1, 9.15, 11.2)
    for j in range(4):
        for z in (1.6,)+Z: bar(on(j, -1, z, .05), on(j, 1, z, .05), .2, .24, WOOD)
        if j > 1:            # north and west: boards with battens
            mesh([on(j, -1, 1.2), on(j, 1, 1.2), on(j, 1, zt), on(j, -1, zt)], [(0, 1, 2, 3), (3, 2, 1, 0)], WOOD); n = 30; [bar(on(j, -1, 1.3+(zt-1.4)*k/n, .04), on(j, 1, 1.3+(zt-1.4)*k/n, .04), .07, .26, (PLANK, PLANK, STAVE, WOOD)[(k*3+j) % 4]) for k in range(n+1)]; [bar(on(j, a, 1.6, .1), on(j, b, zt, .1), .1, .16, WOOD) for a, b in ((-.95, .95),)]; continue
        mesh([on(j, -1, 1.2), on(j, 1, 1.2), on(j, 1, 3.), on(j, -1, 3.)], [(0, 1, 2, 3), (3, 2, 1, 0)], WOOD); [bar(on(j, -1, 1.35+.27*k, .04), on(j, 1, 1.35+.27*k, .04), .07, .23, (PLANK, STAVE)[k % 2]) for k in range(6)]
        for r_, (a, b) in enumerate(zip(Z, Z[1:])):
            cuts = ((-1, -.38, .22, 1), (-1, -.1, .45, 1), (-1, -.5, .3, 1), (-1, -.2, .4, 1))[(r_+j) % 4]
            for q, (p, s) in enumerate(zip(cuts, cuts[1:])):
                p, s = p+.03, s-.03; k = (r_*3+q+j*2) % 9; f = fc[(r_*2+q+j) % 6]; a_, b_ = a+.14, b-.14
                if k == 4 or (r_, q, j) in ((3, 2, 0), (0, 0, 1)): w_ = [on(j, p, a_, .02), on(j, s, a_, .02), on(j, s, b_, .02), on(j, p, b_, .02)]; mesh(w_, [(0, 1, 2, 3), (3, 2, 1, 0)], (CORR, FADE[1], FADE[4])[(r_+q) % 3]); [bar(on(j, p+(s-p)*i/9, a_, .04), on(j, p+(s-p)*i/9, b_, .04), .05, .05, (CORR, FADE[1], FADE[4])[(r_+q) % 3]) for i in range(10)]; continue
                mesh([on(j, p, a_), on(j, s, a_), on(j, s, b_), on(j, p, b_)], [(0, 1, 2, 3)], PANES); [bar(on(j, i, a_, .03), on(j, i, b_, .03), .1, .1, f) for i in (p, s)]; [bar(on(j, p, z, .03), on(j, s, z, .03), .1, .1, f) for z in (a_, b_)]; nx, nz = ((2, 3), (1, 2), (3, 2), (2, 2))[(r_+q+j) % 4]; [bar(on(j, p+(s-p)*i/nx, a_, .03), on(j, p+(s-p)*i/nx, b_, .03), .05, .06, f) for i in range(1, nx)]; [bar(on(j, p, a_+(b_-a_)*i/nz, .03), on(j, s, a_+(b_-a_)*i/nz, .03), .06, .05, f) for i in range(1, nz)]
    [grid(hz(z)-.12, z, WOOD, .5) for z in Z[1:-1]]; [mesh([(x-2.1, y+q, 2.), (x+2.1, y+q, 2.), (x+2., y+q, zt), (x-2., y+q, zt)], [(0, 1, 2, 3)], MIST) for q in (-.8, .9)]; rainfall(2.4, 1.4, 11.1, 2600, hz=lambda z: hz(z)-.1)
    h = 2.85; [bar((x-h-.35, y+q, zt+.1), (x+h+.35, y+q, zt+.1), .2, .26, WOOD) for q in (-2.4, -1.2, 0, 1.2, 2.4)]; box(x-h, x+h, y-h, y+h, zt+.2, zt+.32, PLANK); slats(h-.05, zt+.32, zt+1.15, PLANK, 3, back=WOOD, out=.1); deck(h, zt+1.15, PLANK, 5, big=.5); [bar((x+i*h, y-h, zt+1.72), (x+i*h, y+h, zt+1.72), .16, .12, WOOD) for i in (-1, 1)]
    zg = zt+.32; [box(*q, zg-.12, zg, PLANK) for q in ((x-h-.75, x+h+.75, y-h-.75, y-h), (x+h, x+h+.75, y-h, y+h), (x-h-.75, x-h, y-h, y+h), (x-h-.75, 4.6, y+h, y+h+.75), (5.45, x+h+.75, y+h, y+h+.75))]; q = h+.7; fence([(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q), (x-q, y-q)], zg, WOOD, t=.045); [bar((x+i*(h+.65), y+j*(h+.65), zg-.1), Q_(i, j, zg-1.6, .1), .12, .12, WOOD) for i in (-1, 1) for j in (-1, 1)]; steps(5.02, y+h+.32, .25, zg+1.05, (0, 1), WOOD)
    water(3.65, 13.35, 4.4, RUST, .13); [arm((x+hz(z), 7.7, z), (8.2, 7.7, z), RUST) for z in (4.35, 9.15)]; pmp(10.15, 1.5, FADE[3])
    blower(FADE[5], FADE[4]); z = 1.65; tube([(2.3, 1.62, z), (2.3, 1.8, z)], .72, RUST); tube([(2.3, 1.58, z), (2.3, 1.62, z)], .2, STEEL); tube([(4.35, 1.62, 1.35), (4.35, 1.8, 1.35)], .3, RUST); [tube([(2.3, 1.71, z+s*.73), (4.35, 1.71, 1.35+s*.31)], .05, DARK) for s in (-1, 1)]
    T_ = OLD[OLD.index("    box(3.75, 4.95, .45, 1.6"):OLD.index("    # Liquor tank of patched")]; exec("\n".join(l[4:] for l in T_.splitlines()), globals())
    pressed(5.55, 8.45, 1.55, 4.45, .45, 2.95, FADE[2], RUST); [plate(TANK, a, b, .85, 1.4, 1.52, z, z+.75, FADE[k]) for a, b, z, k in ((-math.pi/2, .95, .55, 7), (-math.pi/2, -.95, 1.35, 4), (0, .0, 1.35, 1))]; [box(5.6, 8.4, q-.12, q+.12, .25, .45, WOOD) for q in (1.8, 3., 4.2)]; boards(5.45, 8.55, 1.45, 4.55, 3.12)
    pipe([(A[0]+2.9, 8.9, LIQ), (7.55, 8.9, LIQ), (7.55, 4.45, LIQ)], .14, RUST, .35); valve(7.55, 6.6, LIQ+.1); west(FADE[1], RUST)
    T_ = OLD[OLD.index("    # Cooler: three lorry"):OLD.index("    # Gas leaves under the vat")]; exec("\n".join(l[4:] for l in T_.splitlines()), globals())
    # Gas leaves through a square tin duct at the side of the head and drops its last water in an old boiler drum.
    duct([(A[0]+h, 9.4, zt+.75), (D[0], 9.4, zt+.75), (D[0], 9.4, 5.3)], .72, CORR, RUST); T_ = OLD[OLD.index("revolve(D, [(.25, 1.2), (.7, 1.2)"):OLD.index("    # The retort: coal is baked")]; exec("\n".join(l[4:] if l.startswith("    ") else l for l in T_.splitlines()), globals())
    T_ = OLD[OLD.index("    # The retort: coal is baked"):OLD.index("    return dict(rain=at(A, 2.1, AW, 6.8), vat")]; exec("\n".join(l[4:] for l in T_.splitlines()), globals())
    return dict(rain=(4.3, 6.6, 7.4), deck=(3.4, 7.2, 12.7), blower=(1.6, 2.3, 2.6), cooler=(10.9, .7, 3.7), drip=(11.1, 9., 4.2))


def g2():
    """Painted steel and glass; a second column gives the liquid back, so nothing is thrown away."""
    L = (3.1, 6.1, 9.1, 12.1); hg = 2.32; basin(CONC, FR); shaft(L, hg, WHITEP, FR, (1.1, OX, 1.6, 2.6), 3, "back", water=3000, gr=FR); head(L, 13.75, WHITEP, FR, hg, YEL, lad=5.0); steps(5.0, A[1]+HF+.44, .25, 13.2, (0, 1)); box(3.4, 5.9, A[1]+HF+.1, A[1]+HF+.2, 7.5, 7.6, FR)
    duct([(A[0]+HF+.2, 9.4, 13.05), (D[0], 9.4, 13.05), (D[0], 9.4, 5.9)], .8, OX, FR); water(3.75, 14.85, 4.4, INOX); [arm((A[0]+HF, 7.7, z), (8.2, 7.7, z)) for z in (6.1, 9.1, 12.1)]
    fanhouse(OX, FR, TEAL); west(LAG, INOX); tank(3.2); revolve((4.75, 1.35), [(.25, .55), (2.5, .55)]+dome(2.5, .55, .4)[1:], INOX, 40); tube([(5.3, 1.75, .7), (5.6, 1.75, .7)], .09, INOX)
    beam_table(8.9, 11.7, .55, 4.25, 3.3, FR, (.7, 4.1)); tube([(11.58, .7, .4), (11.58, 2.3, 3.1)], .05, FR); body(8.95, 11.65, .6, 4.2, 3.35, 4.3, OX, .1); [box(8.93, 11.67, .75, 4.05, z, z+.07, FR) for z in (3.55, 3.75, 3.95)]; [fan(10.3, y, 4.3, .8, FR, .45) for y in (1.5, 3.3)]; pmp(10.15, 1.5, TEAL); inline(10.4, 3., TEAL)
    skirt(D, 1.0, 5.4, INOX); filters(.72, 5.2, OX, D[1]-1.0); exchange(BRUSH); stripping(1.0, 11.2, INOX, ((5.6, 1), (9.6, 0)), 9.0); climb(S, 1.93, -45, .25, 10.7); coal(CREAMY, LAG, 6.4)
    return dict(rain=(4.6, 7., 7.6), deck=(3.2, 7.2, 14.1), strip=(10.7, 12.6, 8.2), filters=(11.5, 6.3, 5.), blower=(1.6, 1., 2.0), cooler=(11.2, .8, 4.))


def g3():
    """A full modern plant: stainless frame, larger panes, both columns taller, a guard bed, a big air cooler."""
    L = (3.2, 6.45, 9.7, 12.95, 16.2); hg = 2.4; basin(INOX, SMOOTH); shaft(L, hg, INOX, BRUSH, (1.1, INOX, 1.6, 2.7), 2, "back", .16, water=4000, gr=BRUSH); head(L, 18.2, OX, INOX, hg, YEL, lad=5.0, n=7); steps(5.0, A[1]+HF+.44, .25, 17.3, (0, 1)); [box(3.4, 5.9, A[1]+HF+.1, A[1]+HF+.2, z, z+.1, INOX) for z in (6.45, 11.)]
    duct([(A[0]+HF+.2, 9.4, 17.3), (D[0], 9.4, 17.3), (D[0], 9.4, 9.85)], .95, INOX, BRUSH); water(3.9, 19.35, 4.4, INOX, .2); [arm((A[0]+HF, 7.7, z), (8.2, 7.7, z)) for z in L[1:]]
    fanhouse(INOX, BRUSH, BRUSH, 3.1); west(INOX, INOX); tank(3.75); revolve((4.75, 1.3), [(.25, .55), (3.2, .55)]+dome(3.2, .55, .4)[1:], INOX, 40); tube([(5.3, 1.75, .7), (5.6, 1.75, .7)], .09, INOX)
    beam_table(8.8, 11.8, .4, 4.3, 3.4, FR, (.6, 4.1), .14); tube([(11.65, .6, .4), (11.65, 2.4, 3.2)], .06, FR); loft(8.8, 11.8, .4, 4.3, .35, [(3.45, .25), (3.75, 0), (4.6, 0)], OX); loft(8.8, 11.8, .4, 4.3, .35, [(3.95, -.03), (4.35, -.03)], DARK); [fan(9.55+1.5*i, 1.4+1.9*k, 4.6, .68, FR, .5) for i in range(2) for k in range(2)]; pmp(10.15, 1.5, BRUSH, 1.1); inline(10.4, 3., BRUSH)
    h = skirt(D, 1.3, 9.2, OX); [ring(D, 1.3, 1.37, z, FR, .1) for z in (3.4, 6.4)]; walk(D, 1.34, 1.72, 7.4, GRATE, YEL, math.radians(-170), math.radians(155), gate=130); climb(D, 1.8, 130, .25, 8.5); filters(.75, 6.4, INOX, D[1]-1.3)
    exchange(LAG); stripping(1.3, 14.6, INOX, ((6.4, 1), (12.0, 0)), 11.4); climb(S, 1.96, -45, .25, 13.1); coal(PALE, INOX, 7.4)
    return dict(rain=(4.6, 7., 9.), deck=(3.2, 7.2, 18.6), strip=(10.9, 12.4, 14.), guard=(11.2, 8.7, 8.7), blower=(1.6, 1., 2.0), cooler=(11.3, .5, 4.2))


def g4():
    """Driverless: an outer lattice of pale beams carries two glass towers, one on the other; everything else stands in closed bodies."""
    L = (3.2, 5.7, 8.2, 10.7, 13.2); K = .8; h = HF+.3; hh, k2 = 1.9, .58; hb = HF+.22; kb = K+.13; cwall(hb, kb, .25, 1.5, SMOOTH, .16); cwall(hb+.05, kb+.03, 1.42, 1.54, INOX, .26); cplate(hb-.1, kb-.06, .3, 1.32, SURF)
    cshaft(L, 2.4, .62, HF, K, PALEF, INOX, (1.1, SMOOTH, 1.7, 2.8), 3600, w=.14); cplate(h, K+.18, 13.2, 13.4, INOX); cslats(h, K+.18, 13.4, 14.6, SMOOTH, 4); cplate(h+.1, K+.24, 14.6, 14.75, INOX); fence([*oct_(h, K+.18), oct_(h, K+.18)[0]], 14.75, BRUSH)
    L2 = (15.4, 17.5, 19.6); cshaft(L2, 1.62, .45, hh, k2, PALEF, INOX, (14.75, SMOOTH, 15.1), 1700, 14.75, .11); h2 = hh+.28; q2 = k2+.16; cplate(h2, q2, 19.6, 19.82, INOX); cslats(h2, q2, 19.82, 20.95, SMOOTH, 5); cplate(h2+.12, q2+.07, 20.95, 21.09, INOX); cdeck(h2, q2, 21.09, SMOOTH, 4)
    steps(5.0, A[1]+HF+.47, .25, 15.85, (0, 1)); steps(4.9, A[1]+hh+.42, 14.75, 21.8, (0, 1))
    duct([(A[0]+hh+.2, 9.4, 20.4), (D[0], 9.4, 20.4), (D[0], 9.4, 10.05)], .9, INOX, BRUSH); water(2.9, 22.15, 4.25, INOX, .19); [arm((A[0]+HF, 7.7, z), (8.2, 7.7, z)) for z in (5.7, 10.7, 13.9)]; arm((A[0]+1.5, 7.7, 19.5), (8.2, 7.7, 19.5)); pipe([(8.2, 7.7, 14.0), (A[0]+h, 7.7, 14.0)], .15, INOX, None, (0, 1))
    fanhouse(SMOOTH, BRUSH, BRUSH, 3.2); tank(3.9); octo_ = (4.75, 1.35); loft(4.25, 5.25, .85, 1.85, .2, [(.25, 0), (3.0, 0), (3.2, .2)], INOX); tube([(5.25, 1.75, .7), (5.6, 1.75, .7)], .09, INOX)
    x0, x1, y0, y1 = 8.75, 11.75, .3, 4.4; loft(x0, x1, y0, y1, .5, [(.25, 0), (3.8, 0), (4.3, .2)], SMOOTH); loft(x0-.04, x1+.04, y0-.04, y1+.04, .5, [(1.9, 0), (2.8, 0)], PANE); loft(x0-.05, x1+.05, y0-.05, y1+.05, .5, [(.25, 0), (.8, 0)], BRUSH); [fan(9.63+1.24*i, 1.08+1.14*k, 4.3, .56, INOX, .4) for i in range(2) for k in range(3)]; steps(10.05, 4.47, .25, 5.4, (0, 1))
    F_ = ((9.55, 6.9), (11.05, 6.9)); loft(8.75, 11.8, 6.0, 7.8, .4, [(.25, 0), (2.4, 0), (2.9, .3)], INOX); loft(8.72, 11.83, 5.97, 7.83, .4, [(1.3, 0), (1.9, 0)], DARK)
    for f in F_: revolve(f, [(2.6, .66), (15.6, .66), (15.75, .5), (15.75, 0)], INOX, 48); revolve(f, [(4.2, .7), (12.6, .7)], SMOOTH, 48); [ring(f, .64, .74, z, BRUSH, .12) for z in (13.4, 14.6, 15.5)]
    tube([(10.2, 6.9, 14.1), (10.4, 6.9, 14.1)], .2, INOX)
    for z in (7.6, 12.9): loft(8.75, 11.85, 5.95, 7.85, .45, [(z-.25, .1), (z-.05, 0), (z, 0)], BRUSH); fence([(9.2, 6.0), (11.4, 6.0), (11.8, 6.4), (11.8, 7.4), (11.4, 7.8), (9.2, 7.8), (8.8, 7.4), (8.8, 6.4), (9.2, 6.0)], z, BRUSH)
    steps(9.9, 5.85, .25, 14.0, (0, -1)); skirt(D, 1.3, 9.4, INOX); revolve(D, [(2.2, 1.35), (7.6, 1.35)], SMOOTH, 64); pipe([(D[0], 8.1, 1.2), (D[0], 7.8, 1.2)], .28, INOX, None, (0, 0)); pipe([(10.6, 6., GAS), (10.6, 5., GAS), (12., 5., GAS)], .26, INOX, .35)
    skirt(S, 1.32, 15.4, INOX); revolve(S, [(4.6, 1.37), (13.4, 1.37)], SMOOTH, 72); walk(S, 1.36, 1.92, 12.6, BRUSH, BRUSH, gate=-45); climb(S, 1.99, -45, .25, 13.7)
    loft(6.5, 8.35, 12.85, 14.75, .25, [(.25, 0), (2.8, 0), (3.4, .3)], SMOOTH); loft(6.46, 8.39, 12.81, 14.79, .25, [(1.4, 0), (2.1, 0)], DARK); pipe([(A[0]+HF+.2, 9.4, LIQ), (7.85, 9.4, LIQ), (7.85, 12.85, LIQ)], .2, INOX, .4); pipe([(7.5, 12.85, 2.45), (7.5, 4.45, 2.45)], .16, INOX); motor_((7.2, 14.05, 3.42), .27, .85, BRUSH)
    pipe([(7.75, S[1], 3.35), (7.75, S[1], 11.), (S[0]-1.32, S[1], 11.)], .16, INOX, .3); [arm((S[0]-1.32, S[1], z), (7.75, S[1], z)) for z in (5.6, 8.4)]; tube([(8.3, S[1]+.15, 1.2), (8.9, S[1]+.15, 1.2)], .15, INOX)
    steps(11.2, 15.03, .25, 5.8, (0, -1)); loft(6.4, 11.75, 15.1, 17.55, .3, [(.25, 0), (3.9, 0), (4.7, .45)], INOX); loft(6.36, 11.79, 15.06, 17.59, .3, [(2.3, 0), (3.2, 0)], PANE); loft(6.35, 11.8, 15.05, 17.6, .3, [(.25, 0), (.8, 0)], DARK); [fan(7.6+1.15*k, 16.32, 4.7, .52, INOX, .4) for k in range(2)]; pipe([(7., 18., HEAT), (7., 17.55, HEAT)], .19, INOX, None, (1, 0)); pipe([(10., S[1]+1.32, 3.2), (10., 15.1, 3.2)], .3, INOX, None, (0, 0)); pipe([(10., S[1]+1.3, 14.7), (10., 16.3, 14.7), (10., 16.3, 4.7)], .28, INOX, .7)
    T_ = OLD[OLD.index("    loft(1.9, 5.8, 13.4, 17.5, .55"):OLD.index("    return dict(rain=at(A, 2.7, AW, 9.), stage")].replace("A[0]-q-.2", "A[0]-HF-.1"); exec("\n".join(l[4:] for l in T_.splitlines()), globals())
    return dict(rain=(4.6, 7., 7.), stage=(4.8, 7.6, 18.4), polish=(10.8, 6.3, 14.8), strip=(11.2, 12.8, 11.4), blower=(1.6, 1., 2.0), cooler=(11.3, .5, 3.4))


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):])
