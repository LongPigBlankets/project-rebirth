"""Free drafts at true scale: the Electrolyser in three grades on 12 x 18 m (second version, 28 December 2026). In the west row plates hang in open cells and copper grows
on them; a travelling hoist lifts one rack out, dripping, and carries it along. On the east side lie the hydrogen cells: long round packs of ribbed plates, pressed together
by rods between two heavy end plates. G1 has a small improvised one, G2 one of 12 m, G3 two with gold ribs. Thick bare copper bars feed both.
blender -b --factory-startup --python docs/plans/electrolyser_draft.py -- g1|g2|g3 FOLDER      renders FOLDER/plain_gN.png, front_gN.png and back_gN.png
python3 docs/plans/electrolyser_draft.py sheet FOLDER                                         joins them into gauntlet/electrolyser/draft.jpg and copies the plain ones"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/electrolyser"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1300, 1120; o = Image.new("RGB", (W*3, H*2+400), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Electrolyser, grades 1 to 3 on the same 12 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The long ribbed cylinders on the right make hydrogen; in the open cells on the left copper grows on hanging plates, which a travelling hoist lifts out.", font=F(34), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m = json.load(open(D/f"front_{g}.png.json")); X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for q, (t, x, y) in tags.items():
            p = (X+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(28, 1))+24; x += X; y += 160; d.line((*p, x if x > p[0] else min(p[0], x+w), y+22), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+44), 7, fill=INK); d.text((x+12, y+6), t, font=F(28, 1), fill="white")
        d.text((X+40, H+186), head, font=F(44, 1), fill=INK); [d.text((X+40, H+246+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    o.resize((W*3*2//3, (H*2+400)*2//3), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G1, Tech Level 2: 7.5 m tall", "Seven vats for copper under one hoist, with a locomotive's generator.", "In front a small hydrogen cell, made of boiler lids clamped between two plates.",
         dict(load=("dripping copper plates", 30, 330), cell=("improvised hydrogen cell", 840, 1050), churn=("gas churns", 1080, 640), row=("second row of copper vats", 860, 330), power=("locomotive's generator", 20, 800), pots=("wash pots for the gas", 120, 230))),
        ("G2, Tech Level 3: 10.4 m tall", "Adds one hydrogen cell, 12 m long and 2 m across, with two gas drums,", "a water purifier, a rectifier and two gas washers.",
         dict(load=("dripping copper plates", 30, 330), cell=("+ hydrogen cell, 12 x 2 m", 820, 1050), drums=("+ gas drums", 960, 330), power=("+ rectifier", 20, 850), pots=("+ gas washers", 180, 150), pure=("+ water purifier", 20, 980), cooler=("+ air cooler", 960, 230))),
        ("G3, Tech Level 5: 13.2 m tall", "Adds a second cell; both are polished, with gold ribs. A glass hall over the", "copper row, a crane without a driver, the hot cell, two drying columns.",
         dict(load=("dripping copper plates", 30, 420), cell=("+ second hydrogen cell, gold ribs", 760, 1050), drums=("gas drums", 1040, 420), crane=("driverless crane", 40, 290), power=("rectifier house", 20, 830), hot=("+ hot cell", 1080, 330), pots=("+ drying columns", 880, 100))))
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
CON = (HERE/"contactor_draft.py").read_text(); exec(CON.split("\nexec((HERE", 1)[1].join(["exec((HERE", ""]).split("\ndef circuit(")[0])      # shapes and paints of the Contactor's drafts
WOOD = mat("weathered timber", "746f68", .92, 0, .08); PLANK = mat("weathered planks", "88837b", .92, 0, .12); STAVE = mat("weathered staves", "7d776e", .9, 0, .12)
FR = (WOOD, mat("frame steel", "5b6367", .5, .35), mat("pale frame", "c9c8c0", .4, .2))[G-1]; IRON = (RUST, FR, DARK)[G-1]
CU = mat("bare copper", "9c8072", .38, .7); RAW = mat("raw copper", "574740", .65, .5); BLUE = mat("copper liquor", "3d6470", .14); TAR = mat("tarred timber", "3b3733", .8, 0, .06); PORC = mat("porcelain", "dcdcd4", .2); TILE = mat("old tiles", "a9b3a4", .45, 0, .2); ROD = mat("hanger rods", "7d6459", .5, .7); ZINC = mat("old zinc", "8f979a", .5, .4, .25)
PANE_ = mat("hall glass", "cfe0e2", .05); PANE_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .08; SKY_ = mat("sky in the glass", "eaf1f5", .05); SKY_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .42; WET = mat("wet drops", "9fd0de", .1); STAIN = mat("raised plates", "dbb7a0", .3, .35); INSU = mat("insulating blocks", "8e8d86", .7); EYE = mat("dark porthole", "22262a", .15)
RIM = (1.75, 1.95, 2.1)[G-1]; H = (1.15, 1.3, 1.45)[G-1]; N = (6, 11, 16)[G-1]; RAIL = (5.7, 6.5, 6.8)[G-1]; DZ = (.8, .9, 1.)[G-1]; HANG = RIM+(1.15, 1.2, 1.2)[G-1]; XW, XE = 3.62, (11.55, 7.42, 7.42)[G-1]; X0, X1 = 4.3, 6.7; XM = 5.5
POSTS = (1.3, 5.4, 8.6, 11.8, 14.7, 17.6) if G == 1 else (1.3, 4.6, 7.9, 11.2, 14.4, 17.6) if G == 2 else (1.3, 4.3, 7.3, 10.3, 13.3); BZ = 2.3; YP, YM = .75, 1.05; XN, XP = 6.9, 7.15                     # bars: plus on the outside, minus inside
Y0, Y1 = 3.2, 11.75 if G < 3 else 11.4; K = (4, 6, 6)[G-1]; PITCH = (Y1-Y0)/K; CY = [Y0+PITCH*(k+.5) for k in range(K)]; W = (1.5, 1.05, 1.0)[G-1]; UP = (1, 2, 2)[G-1]; FY = 11.88
PIP = (RUST, LAG, INOX)[G-1]; RE = .17 if G < 3 else .1; FADE[0] = mat("faded cream", "bcb7a8", .72, .05, .4); FADE[4] = mat("faded ochre", "989182", .72, .05, .4)
GOLD = mat("gold rib", "b59a63", .22, 1.); RIB = mat("rib steel", "a9b0b3", .3, .85); CORE = mat("dark gasket", "2c3134", .6); CX = (9.8, 10.75, 10.84)[G-1]; CX1 = 8.62; ZC = 2.3; YA, YB = 1.45, 13.45


def bar(P, h=.28, n=3, m=None):
    """A bundle of bare copper bars on edge; it runs along the plot or upright."""
    for a, b in zip(P, P[1:]):
        L, S_ = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]
        for k in range(n):
            q = (k-(n-1)/2)*.075
            if a[0] != b[0]: box(L[0]-.09, S_[0]+.09, a[1]+q-.02, a[1]+q+.02, a[2], a[2]+h, m or CU)
            elif a[1] != b[1]: box(a[0]+q-.02, a[0]+q+.02, L[1]-.09, S_[1]+.09, a[2], a[2]+h, m or CU)
            else: box(a[0]+q-.02, a[0]+q+.02, a[1]-h/2, a[1]+h/2, L[2], S_[2]+h*.5, m or CU)
def ins(x, y, z0, z1, r=.09): tube([(x, y, z0), (x, y, z1)], r*.7, PORC); [tube([(x, y, z0+(z1-z0)*q-.025), (x, y, z0+(z1-z0)*q+.025)], r*1.35, PORC) for q in ((.3, .7) if z1-z0 < .5 else (.15, .32, .49, .66, .83))]
def rack(y, z, m, w=None, x0=X0, x1=X1, n=None, h=None, cell=False):
    """One rack: plates that hang side by side, each from a copper rod across the cell."""
    w, n, h = w or W, n or N, h or H
    for i in range(n): x = x0+.28+(x1-x0-.56)*i/(n-1); box(x-.022, x+.022, y-w/2, y+w/2, z, z+h, m); box(x-.035, x+.035, y-w/2-RE, y+w/2+RE, z+h-.03, z+h+.05, CU if m is STAIN else ROD); cell and (lambda q: box(x-.045, x+.045, q-.05, q+.05, z+h-.035, z+h+.06, INSU))(y+(w/2+RE-.045)*(-1)**i)
def tub(x0, x1, y0, y1, z0, z1, m, t=.12, liquid=BLUE, low=.22): [box(*q, z0, z1, m) for q in ((x0, x0+t, y0, y1), (x1-t, x1, y0, y1), (x0+t, x1-t, y0, y0+t), (x0+t, x1-t, y1-t, y1))]; box(x0+.02, x1-.02, y0+.02, y1-.02, z0, z0+.1, m); box(x0+t-.01, x1-t+.01, y0+t-.01, y1-t+.01, z0+.1, z1-low, liquid)

def contacts(y0, y1, x0=None, x1=None, east=False):
    """The two contact bars on the long rims of a cell, on porcelain, each with its strap up to one of the main bars."""
    a, b = x0 or X0, x1 or X1
    for y, x in ((y0, XN), (y1, XP)): box(*((a+.1, x+.06) if not east else (x-.06, b-.1)), y-.05, y+.05, RIM, RIM+.1, CU); box(x-.06, x+.06, y-.05, y+.05, RIM, BZ+.12, CU)
def post(x, y, ends_, along="y"):
    """One post with a short beam that carries the bars on porcelain."""
    box(x-.05, x+.05, y-.05, y+.05, .25, BZ-.27, IRON); q = [e_ for e_ in ends_]; lo, hi = min(q)-.1, max(q)+.1
    box(*((x-.05, x+.05, lo, hi) if along == "y" else (lo, hi, y-.05, y+.05)), BZ-.27, BZ-.17, IRON); [ins(*((x, e_) if along == "y" else (e_, y)), BZ-.17, BZ) for e_ in q]
def mainbars():
    """Out of the machine that makes the current along the south edge. Plus is the outer bar: it goes on to the south ends of the hydrogen cells and north along the vats. Minus turns north and goes round to the cells' north ends."""
    xs = 3.44; ye = CY[-1]+PITCH/2-.05
    if G == 1: bar([(2.9, 2.1, 1.6), (2.9, 2.1, BZ)]); bar([(2.9, 2.1, BZ), (2.9, YP, BZ), (XP, YP, BZ)]); bar([(3.15, 2.1, 1.6), (3.15, 2.1, BZ)]); bar([(3.15, 2.1, BZ), (3.15, YM, BZ), (XN, YM, BZ), (XN, 12.2, BZ)]); bar([(XP, YP, BZ), (XP, 12.2, BZ)])
    else: bar([(xs, YP, BZ), (CX, YP, BZ)]); bar([(xs, YM, BZ), (XN, YM, BZ), (XN, 13.62, BZ), (CX, 13.62, BZ)]); bar([(XP, YP, BZ), (XP, ye if G == 2 else 12.6, BZ)])
    [post(x, .9, (YP, YM)) for x in (4.0, 5.5)]; post(6.6, .9, (YP, YM)); [post(x, YP, (YP,)) for x in (() if G == 1 else (7.9, 9.7))]
    [post(7.03, y, (XN, XP), "x") for y in (2.6, 5.3, 8.1, 10.9)]
    for c in ((), (CX,), (CX1, CX))[G-1]:
        s_ = YA; [box(c-.24+.12*k, c-.16+.12*k, YP+.05, s_, BZ+.02, BZ+.26, CU) for k in range(5)]; box(c-.32, c+.4, s_-.05, s_, BZ-.05, BZ+.34, CU)
        if G > 1: [box(c-.24+.12*k, c-.16+.12*k, YB, 13.6, BZ+.02, BZ+.26, CU) for k in range(5)]; box(c-.32, c+.4, YB, YB+.05, BZ-.05, BZ+.34, CU); post(c+.62, 13.62, (13.62,))
def stack(cx, y0, y1, zc, r, pitch, ribs, core, endm, gold=0, rods=12):
    """The hydrogen cell: a long round pack of ribbed plates between two heavy end plates, drawn together by rods; it lies on saddles with porcelain feet."""
    tube([(cx, y0+.1, zc), (cx, y1-.1, zc)], r*.85, core); n = round((y1-y0-.5)/pitch); a = y0+.25; p = (y1-y0-.5)/n
    for k in range(n+1): g = gold and k % gold == gold//2; m = GOLD if g else ribs[k % len(ribs)]; t = p*(.36 if g else .3); q = a+p*k; tube([(cx, q-t, zc), (cx, q+t, zc)], r+(.03 if g else 0), m)
    for y, s_ in ((y0, 1), (y1, -1)):
        tube([(cx, y, zc), (cx, y+s_*.2, zc)], r+.08, endm); tube([(cx, y, zc), (cx, y-s_*.05, zc)], r*.72, endm); tube([(cx, y, zc), (cx, y-s_*.1, zc)], r*.36, STEEL if G > 1 else RUST)
    for i in range(rods): w = math.tau*(i+.5)/rods; x, z = cx+(r+.035)*math.cos(w), zc+(r+.035)*math.sin(w); tube([(x, y0-.16, z), (x, y1+.16, z)], .03, STEEL if G > 1 else RUST); [tube([(x, y, z), (x, y+s_*.09, z)], .065, STEEL if G > 1 else RUST) for y, s_ in ((y0, -1), (y1, 1))]
def saddles(cx, ys, r, m):
    for y in ys: box(cx-.62, cx+.62, y-.16, y+.16, .25, .5, CONC); [ins(cx+s_*.42, y, .5, .72, .1) for s_ in (-1, 1)]; box(cx-.66, cx+.66, y-.13, y+.13, .72, ZC-r*.8, m); [mesh([(cx+s_*a_, y+t, z_) for t in (-.13, .13) for a_, z_ in ((.5, .9), (.66, .9), (r*.93, ZC-.35), (r*.78, ZC-.62))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m) for s_ in (-1, 1)]
def gasdrum(x, y0, y1, z, r, m, trim): drum((x, y0, z), (x, y1, z), r, m, ()); [tube([(x, y-.05, z), (x, y+.05, z)], r+.04, trim) for y in (y0+(y1-y0)*.22, y0+(y1-y0)*.78)]; relief(x, y0+.55, z+r)
def portal(xs, ys, z, m):
    for y in ys: [(box(x-.06, x+.06, y-.07, y+.07, .25, z, m), box(x-.13, x+.13, y-.16, y+.16, .25, .3, m)) for x in xs]; box(min(xs)-.06, max(xs)+.06, y-.07, y+.07, z, z+.14, m)
def lines(m, h=(0, 0, 0), o_=(0, 0, 0)):
    """Both gases go under the raised rack to the washers in the west: hydrogen to the one at x 3, the other gas to the one at x 1."""
    z = 2.55 if G == 1 else 2.88; pipe([h, (h[0], 13.9, h[2]), (h[0], 13.9, z), (3.7, 13.9, z)] if G > 1 else [h, (h[0], 13.9, z), (3.7, 13.9, z)], .16, m, .3); pipe([o_, (o_[0], o_[1], 5.72), (o_[0], 13.03, 5.72), (7.72, 13.03, 5.72), (7.72, 13.03, z), (2., 13.03, z), (2., 13.9, z), (1.7, 13.9, z)] if G > 1 else [o_, (o_[0], 13.03, z), (2., 13.03, z), (2., 13.9, z), (1.7, 13.9, z)], .15, m, .28)
def feedline(m, x=1.9, r=.1):
    """Feed runs low under the raised walk to the west side of every vat; the used liquor falls into the drain on their east side."""
    pipe([(x, FY, .7), (4.08, FY, .7), (4.08, CY[0], .7)], r, m, .2, (0, 1)); [tube([(4.08, y, .7), (4.34, y, .7)], .07, m) for y in CY]; [valve(4.08, y+.4, .72) for y in CY[::2]]
    tx, ty = (8.9, 15.85) if G < 3 else (6.62, 15.9); pipe([(6.86, CY[0], .5), (6.86, ty, .5), (tx, ty, .5)], r, m, .1 if G == 3 else .3, (1, 1)); [tube([(6.6, y+.2, .56), (6.86, y+.2, .5)], .07, m) for y in CY]
def out(m):
    """Used liquor leaves by a pump and passes under the hydrogen cell to the east edge."""
    if G < 3: pipe([(10.2, 14.62, LIQ), (10.2, 14.4, LIQ)], .14, m); inline(10.2, 14.1, FADE[6] if G == 1 else BRUSH); pipe([(10.2, 13.8, LIQ), (10.2, 13., LIQ), (12., 13., LIQ)], .15, m, .25, (0, 1))
    else: pipe([(6.6, 15.2, LIQ), (7.2, 15.2, LIQ), (7.2, 14.9, LIQ)], .13, m, .15, (1, 0)); inline(7.2, 14.6, BRUSH); pipe([(7.2, 14.3, LIQ), (7.2, 13., LIQ), (12., 13., LIQ)], .13, m, .25, (0, 1))
def walkway(z=.95):
    """Raised walk along the west side of the vats, with steps at its south end."""
    m = PLANK if G == 1 else GRATE; r_ = WOOD if G == 1 else YEL if G == 2 else STEEL; a, b = 3.76, 4.24; box(a, b, 3.0, 12.1, z-.07, z, m); [box(x-.03, x+.03, y-.03, y+.03, .25, z-.07, IRON) for x in (a+.04, b-.04) for y in (3.1, 6.3, 9.4, 11.6)]
    [box(a, b, 2.72-.28*k, 3.0-.28*k, z-.23*(k+1)-.05, z-.23*(k+1), m) for k in range(2)]; [box(x-.02, x+.02, 2.2, 3.0, .25, .3, IRON) for x in (a+.02, b-.02)]; fence([(a+.02, 3.0), (a+.02, 12.08), (b-.02, 12.08)], z, r_)
GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12; GLOW.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.25, .1, .03, 1)
def drips(y, z, e=random.Random(3)):
    for i in range(70): x = e.uniform(X0+.3, X1-.3); q = e.uniform(-W/2, W/2); a = e.uniform(RIM-.1, z-.03); tube([(x, y+q, a), (x, y+q, max(a-e.uniform(.1, .45), RIM-.2))], .014, WET)


def motor_h(p, r, L, m):
    """An old electric motor lying along x, with cooling ribs and a dark end."""
    x, y, z = p; tube([(x, y, z), (x+L, y, z)], r, m); tube([(x+L, y, z), (x+L+.08, y, z)], r*.8, DARK); [tube([(x+.06+(L-.12)*k/5, y, z), (x+.09+(L-.12)*k/5, y, z)], r*1.1, m) for k in range(6)]; box(x+.1, x+L-.1, y-r, y+r, z-r-.03, z-r*.6, DARK)
def cable(y, R_):
    """The hoist's cable: it hangs in loops from a wire along the east runway and goes up to the two motors."""
    x = XE-.25; z = R_-.12; tube([(x, 1.25, z), (x, 17.7, z)], .015, STEEL); [box(x, XE-.1, q-.03, q+.03, z-.03, z+.03, RUST) for q in (1.3, 5.4, 8.6, 11.8, 14.7, 17.68)]; n = 5; L = (y-1.05-1.4)/n
    for k in range(n): a = 1.4+L*k; tube([(x, a+L*i/10, z-.05-.55*(1-(2*i/10-1)**2)) for i in range(11)], .025, DARK, .05); tube([(x, a, z-.08), (x, a, z+.03)], .05, DARK)
    tube([(x, y-1.05, z-.05), (x, y-.62, z-.2), (x-.1, y-.62, R_+.95), (XM+.85, y-.3, R_+1.2), (XM+.7, y, R_+1.4)], .025, DARK, .15)


def hoisted(y, z, x, zt, beam, clamp):
    """The raised rack under its spreader, and the drops that fall back into the cell."""
    rack(y, z, STAIN); t = z+H; [box(X0+.12, X1-.12, y+s*(W/2+.12)-.035, y+s*(W/2+.12)+.035, t-.12, t-.03, clamp) for s in (-1, 1)]; box(X0+.05, X1-.05, y-.09, y+.09, t+.25, t+.42, beam); [box(q-.05, q+.05, y-W/2-.17, y+W/2+.17, t+.27, t+.37, clamp) for q in (X0+.3, x, X1-.3)]; [box(q-.03, q+.03, y+s*(W/2+.14)-.025, y+s*(W/2+.14)+.025, t-.12, t+.3, clamp) for q in (X0+.3, x, X1-.3) for s in (-1, 1)]
    G < 3 and [tube([(x+a, y, t+.4), (x, y, zt)], .02, DARK) for a in (-.85, .85)]; drips(y, z)
def washers(top, m, trim, dry):
    """Two upright washers, one for each gas; at G3 a drying column stands behind each."""
    for x in (1., 3.): revolve((x, 13.9), [(.25, .74), (.4, .74), (.5, .68), (top, .68)]+dome(top, .68, .5, .2)[1:], m, 48); [ring((x, 13.9), .66, .74, z, DARK if G == 2 else BRUSH, .09) for z in (2.4, top-1.2)]; [tube([(x-.68*s, 13.9, z_) for s in (1, 1.1)], .2, STEEL) for z_ in ()]
def deck_(x0, x1, y0, y1, z, holes, gate):
    box(x0, x1, y0, y1, z-.1, z, GRATE); [ring(h, .7, .78, z, DARK, .12) for h in holes]; g = gate; fence([(g-.32, y0+.05), (x0+.05, y0+.05), (x0+.05, y1-.05), (x1-.05, y1-.05), (x1-.05, y0+.05), (g+.32, y0+.05)], z, YEL if G == 2 else STEEL)
def drains():
    """Each washer has a drain of its own with a bend full of water; both fall into the drain of the vats."""
    pipe([(3.64, 13.9, 1.3), (4.02, 13.9, 1.3), (4.02, 13.9, .42), (6.86, 13.9, .42), (6.86, 13.9, .5)][:4], .07, INOX, .14, (0, 1)); pipe([(1.64, 13.9, 1.3), (2., 13.9, 1.3), (2., 13.9, .42), (2., 14.76, .42), (4.02, 14.76, .42), (4.02, 14.2, .42), (6.86, 14.2, .42)], .07, INOX, .12, (0, 1))
def cooler(m, z, cx, cy):
    [box(x-.07, x+.07, y-.07, y+.07, .25, z, FR if G == 2 else DARK) for x in (cx-1.1, cx+1.1) for y in (cy-1.0, cy+1.0)]; [box(cx-1.17, cx+1.17, y-.08, y+.08, z-.15, z, FR if G == 2 else DARK) for y in (cy-1.0, cy+1.0)]; loft(cx-1.2, cx+1.2, cy-1.12, cy+1.12, .12 if G == 2 else .3, [(z, 0), (z+.85, 0)]+([(z+1.05, .15)] if G == 3 else []), m); [box(cx-1.22, cx+1.22, cy-(1.14 if G == 2 else .85), cy+(1.14 if G == 2 else .85), z+.18+.16*k, z+.22+.16*k, DARK) for k in range(3)]; t = z+(.85 if G == 2 else 1.05); [fan(x, y, t, .45, m if G == 2 else INOX, .28) for x in (cx-.54, cx+.54) for y in (cy-.52, cy+.52)]; steps(cx+(1.32 if G == 3 else -1.32), cy-(0 if G == 3 else .5), .25, t+.2, (1 if G == 3 else -1, 0), YEL)


def g1():
    """Tarred vats, bathtubs and tiled troughs; one small hydrogen cell that somebody made."""
    e = random.Random(2); mainbars(); feedline(RUST); walkway()
    # Copper vats: four in the west row, three in the east row, each of other origin, all under one hoist.
    ROWS = [(X0, X1, y, k, False) for k, y in enumerate(CY)]+[(8.0, 10.4, y, k+4, True) for k, y in enumerate((7.05, 9.15, 11.25))]
    for x0, x1, y, k, east in ROWS:
        a, b = y-1.0, y+1.0; box(x0+.1, x1-.1, a+.15, b-.15, .25, .5, OLDB if k % 3 != 1 else WOOD)
        if k in (0, 3, 5): tub(x0, x1, a, b, .5, RIM, TAR, .13); [box(x0-.03, x1+.03, q0, q1, z, z+.07, RUST) for z in (.75, 1.4) for q0, q1 in ((a-.03, a), (b, b+.03))]; [box(q0, q1, a-.03, b+.03, z, z+.07, RUST) for z in (.75, 1.4) for q0, q1 in ((x0-.03, x0), (x1, x1+.03))]; [box(x1, x1+.02, a+.25*q-.012, a+.25*q+.012, .5, RIM, DARK) for q in range(1, 8)]
        elif k in (1, 6): c_ = FADE[7] if k == 1 else FADE[1]; tub(x0, x1, a, b, .5, RIM, c_, .1); [box(x0-.05, x1+.05, *q, RIM-.08, RIM, c_) for q in ((a-.05, a+.1), (b-.1, b+.05))]; [box(*q, a-.05, b+.05, RIM-.08, RIM, c_) for q in ((x0-.05, x0+.1), (x1-.1, x1+.05))]; box(x1, x1+.03, y-.5, y+.3, .75, 1.3, FADE[4])
        else: tub(x0, x1, a, b, .3, RIM, TILE, .2); [box(x0-.02, x1+.02, a-.02, b+.02, z, z+.025, CONC) for z in (.55, .85, 1.15, 1.45)]; [box(x1, x1+.015, a+.25*q-.012, a+.25*q+.012, .3, RIM, CONC) for q in range(1, 8)]
        contacts(a+.12, b-.12, x0, x1, east); (east or k != UP) and rack(y, RIM+.13-H, RAW if k in (3, 5) else CU, x0=x0, x1=x1, cell=True)
    [(tube([(x, y, .56), (6.86, y, .5)], .07, RUST), tube([(7.62, y+.5, .75), (8.02, y+.5, .75)], .07, RUST)) for x, y in ((8.02, 7.05), (8.02, 9.15), (8.02, 11.25))]; pipe([(4.08, 11.88, .7), (4.08, 12.35, .7), (7.62, 12.35, .75), (7.62, 7.5, .75)], .09, RUST, .2, (0, 1))
    # The improvised hydrogen cell: boiler lids and wagon-wheel rims of every colour, clamped between two old plates by threaded rods, on timber. It lies across the front, long side to the south.
    z = 1.75; a, b, y = 7.75, 10.95, 2.; tube([(a+.1, y, z), (b-.1, y, z)], .62, CORE)
    for k in range(14): q = a+.34+(b-a-.68)*k/13; R_ = (.8, .72, .84, .75)[k % 4]; tube([(q-.065, y, z), (q+.065, y, z)], R_, (RUST, FADE[1], ZINC, FADE[2], FADE[0], RUST, FADE[4])[k*3 % 7])
    for x0, x1 in ((a, a+.16), (b-.16, b)): box(x0, x1, y-.95, y+.95, z-.9, z+.9, FADE[3] if x0 == a else FADE[5]); [box(x0-.06, x1+.06, y+u-.06, y+u+.06, z-1.0, z+1.0, RUST) for u in (-.55, .55)]
    for u in (-.86, 0, .86):
        for v in (-.82, .82): tube([(a-.25, y+u, z+v), (b+.25, y+u, z+v)], .035, STEEL); [tube([(x, y+u, z+v), (x+s_*.08, y+u, z+v)], .08, RUST) for x, s_ in ((a, -1), (b, 1))]
    [box(x-.12, x+.12, y-1.0, y+1.0, .25, z-.85, WOOD) for x in (8.2, 9.35, 10.5)]
    bar([(XP, y, BZ), (a-.02, y, BZ)], .24); box(a-.05, a, y-.25, y+.25, BZ-.2, BZ+.3, CU); bar([(XN, 3.25, BZ), (XN, 3.25, 2.95)], .24); bar([(XN, 3.25, 2.95), (b+.3, 3.25, 2.95)], .24); bar([(b+.3, 3.25, 2.95), (b+.3, 3.25, BZ)], .24); bar([(b+.3, 3.25, BZ), (b+.3, y, BZ)], .24); box(b, b+.4, y-.12, y+.12, BZ, BZ+.24, CU); [(box(x-.06, x+.06, 3.19, 3.31, .25, 2.68, WOOD), ins(x, 3.25, 2.68, 2.95)) for x in (7.5, 11.25)]
    # The two gases bubble through old milk churns on a timber shelf, then run beside the bars to the wash pots.
    [box(x-.07, x+.07, q-.07, q+.07, .25, 2.5, WOOD) for x in (8.95, 10.75) for q in (3.75, 4.45)]; boards(8.85, 10.85, 3.65, 4.55, 2.6)
    for cx_, m, q in ((9.3, ZINC, 9.0), (10.35, FADE[0], 10.35)): revolve((cx_, 4.1), [(2.6, 0), (2.6, .32), (3.35, .32), (3.6, .17), (3.75, .17), (3.75, .22), (3.82, .22), (3.82, 0)], m, 32); [ring((cx_, 4.1), .3, .35, z_, RUST, .06) for z_ in (2.75, 3.25)]; pipe([(q, y, z+.72), (q, y, 3.45), (q, 3.5, 3.45), (cx_, 3.5, 3.45), (cx_, 3.85, 3.05)][:3]+[(q, 3.86, 3.45)], .07, RUST, .15, (1, 1))
    [tube([(x, q, .25), (x, q, 1.1)], .28, m) for x, q, m in ((8.1, 5.3, FADE[4]), (8.8, 5.4, FADE[1]), (9.6, 5.2, FADE[6]), (10.3, 5.4, FADE[2]))]
    lines(FADE[5], (7.55, 5.1, 2.55), (7.85, 4.8, 2.55)); [pipe([(cx_, 4.1, 3.82), (cx_, 4.1, 4.15), (cx_, q, 4.15), (x, q, 4.15), (x, q, 2.55), (x, q+.3, 2.55)], .1, FADE[5], .2, (1, 0)) for cx_, q, x in ((9.3, 4.8, 7.55), (10.35, 4.5, 7.85))]; [box(7.42, 7.98, y-.05, y+.05, 2.3, 2.39, WOOD) for y in (6.0, 10.2)]; [box(7.4, 7.48, y-.05, y+.05, .25, 2.39, WOOD) for y in (6.0, 10.2)]; prop(3.98, 13.9, 2.39, RUST); prop(3.98, 13.03, 2.4, RUST)
    # Two old boilers wash each gas, one after the other: washing pot and drip pot.
    for x, m1, m2 in ((3., FADE[0], FADE[2]), (1., FADE[4], FADE[1])):
        for y, m in ((13.9, m1), (15.95, m2)): upright((x, y), .72, .95, 2.75, m, 4, .25, .4); [ring((x, y), .7, .78, z, RUST, .08) for z in (1.15, 2.6)]; tube([(x, y, 3.0), (x, y, 3.12)], .3, RUST)
        pipe([(x, 14.6, 2.3), (x, 15.25, 2.3)], .15, RUST); pipe([(x, 16.65, 2.3), (x, 17.3, 2.3), (x, 17.3, GAS), (x, 18., GAS)], .17, FADE[5], .3); relief(x-.35, 15.95, 3.0); prop(x, 17.6, GAS-.15, RUST)
    # The current: a locomotive's generator, driven by an old motor; three old transformers on a timber stand; a mast for the cables.
    z = 1.45; box(.9, 3.05, .45, 4.45, .25, .5, OLDB); [box(x-.12, x+.12, .4, 4.5, .5, .72, WOOD) for x in (1.25, 2.65)]; tube([(1.95, 1.35, z), (1.95, 2.95, z)], .92, FADE[1]); [tube([(1.95, y-.05, z), (1.95, y+.05, z)], .97, RUST) for y in (1.35, 2.15, 2.95)]; [box(1.95+s*.55-.15, 1.95+s*.55+.15, 1.5, 2.8, .5, 1.0, RUST) for s in (-1, 1)]
    tube([(1.95, .95, z), (1.95, 1.35, z)], .52, CU); [tube([(1.95+.62*math.cos(a), .98, z+.62*math.sin(a)), (1.95+.62*math.cos(a), 1.35, z+.62*math.sin(a))], .09, DARK) for a in [math.tau*k/6 for k in range(6)]]; ring((1.95, 1.0), .01, .02, z, DARK, .01); tube([(1.95, .45, z), (1.95, 4.4, z)], .11, STEEL); box(1.7, 2.2, .5, .75, .72, z+.18, RUST); tube([(1.95, 3.0, z), (1.95, 3.3, z)], .34, RUST); tube([(1.95, 3.3, z), (1.95, 4.35, z)], .7, FADE[2]); [tube([(1.95, y-.04, z), (1.95, y+.04, z)], .74, RUST) for y in (3.35, 4.3)]; box(1.55, 2.35, 3.4, 4.25, .7, .95, RUST)
    box(2.7, 3.3, 1.75, 2.45, 1.3, 1.75, DARK)
    [box(x-.12, x+.12, y-.12, y+.12, .25, 1.55, WOOD) for x in (.6, 3.2) for y in (5.2, 6.8)]; [box(.45, 3.35, y-.1, y+.1, 1.4, 1.6, WOOD) for y in (5.2, 6.8)]; boards(.4, 3.4, 5.0, 7.0, 1.7); [tube([(x+s*.12, 5.2, .5), (3.8-x-s*.12, 5.2, 1.4)], .05, WOOD) for x, s in ((.6, 1), (3.2, -1))]
    for x, m in ((.95, FADE[3]), (1.9, FADE[5]), (2.85, FADE[0])): revolve((x, 6.05), [(1.7, 0), (1.7, .42), (3.0, .42), (3.0, .46), (3.08, .46), (3.16, .1), (3.16, 0)], m, 32); [ins(x+s*.2, 6.05, 3.1, 3.45, .06) for s in (-1, 1)]; [box(x+.42*s-.03, x+.42*s+.03, 5.85, 6.25, 1.9, 2.8, RUST) for s in (-1, 1)]
    pipe([(1.95, 5.55, 1.75), (1.95, 4.85, 1.75), (1.95, 4.35, 1.75)][:2]+[(1.95, 4.85, 1.45), (1.95, 4.35, 1.45)], .06, DARK, .1); tube([(.35, 7.25, .25), (.35, 7.25, 7.45)], .13, WOOD); box(.1, 2.7, 7.18, 7.32, 6.75, 6.9, WOOD); tube([(.35, 7.25, 6.1), (1.5, 7.25, 6.75)], .05, WOOD)
    [(ins(x, 7.25, 6.9, 7.2, .07), tube([(x, 7.25, 7.12), (x+.2*(i-1), 6.45, 5.), (.95+.95*i-.2, 6.05, 3.45)], .02, DARK, .8)) for i, x in enumerate((.75, 1.6, 2.45))]
    # The switchboard: slate on a timber frame, with two big knife switches of copper.
    [box(x-.06, x+.06, 3.92, 4.04, .25, 2.1, WOOD) for x in (7.5, 8.65)]; box(7.45, 8.7, 3.94, 4.02, .75, 2.1, DARK); [(box(x-.05, x+.05, 3.78, 3.94, 1.0, 1.1, CU), box(x-.05, x+.05, 3.78, 3.94, 1.7, 1.8, CU), box(x-.03, x+.03, 3.76, 3.82, 1.0, 1.9, CU)) for x in (7.7, 7.92, 8.3, 8.52)]; tube([(8.1, 3.94, 1.45), (8.1, 3.88, 1.45)], .13, OX); bar([(XP, 3.72, BZ), (7.8, 3.72, BZ), (7.8, 3.72, 1.75)], .2, 2)
    # Feed vat of staves on a brick foot, and its pump.
    revolve((1.9, 9.), [(.25, 1.5), (.7, 1.5), (.7, 0)], OLDB, 32, False); vat((1.9, 9.), 1.42, .7, 3.0, STAVE, 5); pipe([(0, 9., LIQ), (.55, 9., LIQ)], .16, RUST); (lambda q: steps(q.x, q.y, .25, 3.1, (math.cos(-.663), math.sin(-.663)), WOOD))(at((1.9, 9.), 1.55, -.663, 0)); pipe([(1.9, 10.4, LIQ), (1.9, 10.75, LIQ)], .13, RUST); inline(1.9, 11.05, FADE[3]); pipe([(1.9, 11.35, LIQ), (1.9, FY, LIQ), (1.9, FY, .7)], .11, RUST, .15); [tube([(x, y, .25), (x, y, 1.1)], .28, m) for x, y, m in ((.75, 11.0, FADE[2]), (.75, 11.75, FADE[7]))]
    # Liquor tank: old riveted plate.
    c = (10.2, 15.85); revolve(c, [(.25, 1.25), (1.3, 1.25), (1.3, 1.21), (2.35, 1.21), (2.35, 0)], FADE[3], 56); revolve(c, [(1.32, 1.22), (2.33, 1.225)], FADE[0], 56); [ring(c, 1.2, 1.31, z, RUST, .1) for z in (.3, 1.27, 2.27)]; revolve(c, [(2.35, 1.3), (2.42, 1.3), (2.75, .2), (2.75, 0)], PLANK, 14, False); out(RUST)
    # Copper yard under the hoist: raw plates in a timber stand, finished sheets in stacks.
    boards(4.2, 8.55, 14.3, 17.6, .42); [box(x-.08, x+.08, y-.08, y+.08, .25, RIM, WOOD) for x in (4.4, 6.6) for y in (14.5, 16.1)]; [box(4.3, 6.7, y-.07, y+.07, RIM-.05, RIM+.1, WOOD) for y in (14.5, 16.1)]; rack(15.3, RIM+.13-H, RAW)
    [box(x+.02*(i % 2), x+1.25+.02*(i % 3), y, y+1.3, .5+.06*i, .54+.06*i, m) for x, y, n_, m in ((7.1, 14.5, 13, RAW), (7.1, 16.15, 18, CU), (4.4, 16.25, 8, CU), (5.75, 16.25, 5, RAW)) for i in range(n_)]; [box(x, x+.12, y-.05, y+1.35, .42, .5, WOOD) for x0, y in ((7.1, 14.5), (7.1, 16.15), (4.4, 16.25), (5.75, 16.25)) for x in (x0+.15, x0+.95)]
    # Rinsing stand at the south end: finished plates drip off over a zinc trough.
    tub(X0, X1, 1.4, 2.9, .45, .85, ZINC, .05, BLUE, .1); [box(x, x+.2, 1.45, 2.85, .25, .45, WOOD) for x in (4.6, 6.2)]; [box(x-.07, x+.07, y-.07, y+.07, .25, RIM, WOOD) for x in (X0, X1) for y in (1.45, 2.85)]; [box(X0-.05, X1+.05, y-.07, y+.07, RIM-.05, RIM+.1, WOOD) for y in (1.45, 2.85)]; rack(2.15, RIM+.13-H, STAIN)
    # The runway: old timbers and railway rail; the bridge on wagon wheels spans both rows.
    R_ = RAIL
    for x in (XW, XE):
        [box(x-.13, x+.13, y-.13, y+.13, .25, R_-.4, WOOD) for y in POSTS]; box(x-.13, x+.13, 1.1, 17.8, R_-.4, R_-.14, WOOD); box(x-.035, x+.035, 1.1, 17.8, R_-.14, R_, RUST); [tube([(x, y, R_-1.35), (x, y+s*.88, R_-.4)], .08, WOOD) for y in POSTS for s in (-1, 1) if 1.1 < y+s*.88 < 17.8]; [box(x-.17, x+.17, y-.17, y+.17, .25, .5, RUST) for y in POSTS]
        [box(x-.1, x+.1, q0, q1, R_, R_+.25, RUST) for q0, q1 in ((1.1, 1.22), (17.68, 17.8))]
    y = CY[UP]; z = HANG; x = (X0+X1)/2; [(box(q-.16, q+.16, y-1.0, y+1.0, R_+.2, R_+.46, WOOD), [tube([(q-.07, y+s*.72, R_+.24), (q+.07, y+s*.72, R_+.24)], .24, DARK) for s in (-1, 1)]) for q in (XW, XE)]
    for s in (-1, 1): q = y+s*.45; box(XW-.25, XE+.25, q-.09, q+.09, R_+.46, R_+.74, WOOD); box(XW-.2, XE+.2, q-.035, q+.035, R_+.74, R_+.84, RUST); [box(a-.05, a+.05, q-.05, q+.05, R_-.12, R_+.46, RUST) for a in (6.8, 8.4)]; tube([(XW, q, R_+.5), (6.8, q, R_-.1), (8.4, q, R_-.1), (XE, q, R_+.5)], .025, RUST, .05)
    t = R_+.84; box(x-.5, x+.5, y-.66, y+.66, t+.06, t+.18, WOOD); [tube([(x+a, y+s*.45-.05, t+.08), (x+a, y+s*.45+.05, t+.08)], .12, DARK) for a in (-.36, .36) for s in (-1, 1)]; [box(x+a-.04, x+a+.04, y-.22, y+.22, t+.18, t+.5, RUST) for a in (-.34, .34)]; tube([(x-.38, y, t+.5), (x+.38, y, t+.5)], .25, FADE[4]); motor_h((x+.42, y, t+.5), .23, .5, FADE[6]); box(x+.4, x+.46, y-.3, y+.3, t+.18, t+.82, RUST); box(XE-.3, XE+.06, y+.6, y+.98, R_+.46, R_+.52, RUST); motor_h((XE-.3, y+.79, R_+.68), .15, .4, FADE[2]); box(XE+.02, XE+.14, y+.64, y+.94, R_+.3, R_+.84, RUST); cable(y, R_); [tube([(x+a, y, t+.4), (x+a, y, HANG+H+1.0)], .025, DARK) for a in (-.08, .08)]; box(x-.15, x+.15, y-.1, y+.1, HANG+H+.8, HANG+H+1.08, DARK)
    hoisted(y, z, x, HANG+H+.85, WOOD, RUST); steps(11.55, 5.6, .25, RAIL, (0, 1), WOOD)
    return dict(load=(4.6, y-.6, HANG+.6), cell=(9.6, 1.2, 1.9), churn=(10.5, 4.0, 3.5), row=(9.4, 9., 1.9), power=(1.6, .9, 1.9), pots=(3., 13.6, 3.1))


def g2():
    """Clean concrete and enamel, painted steel; the first real hydrogen cell."""
    mainbars(); feedline(LAG); walkway(1.05); CELL = mat("cell concrete", "b3b2aa", .8)
    for k, y in enumerate(CY): a, b = y-PITCH/2+.03, y+PITCH/2-.03; box(X0+.15, X1-.15, a+.12, b-.12, .25, .5, CONC); tub(X0, X1, a, b, .5, RIM, CELL, .1); [box(*q, RIM-.12, RIM, OX) for q in ((X0-.03, X0+.12, a, b), (X1-.12, X1+.03, a, b), (X0, X1, a, a+.12), (X0, X1, b-.12, b))]; contacts(a+.1, b-.1); k != UP and rack(y, RIM+.13-H, CU if k < 4 else RAW, cell=True)
    # The hydrogen cell, 12 m long and 2 m across, on five saddles; above its north half the two gas drums, each on a riser out of the thick outlet plate.
    stack(CX, YA, YB, ZC, 1.0, .3, (RIB, INOX), CORE, FR); saddles(CX, (2.6, 5.0, 7.4, 9.8, 12.2), 1.0, FR); tube([(CX, 12.62, ZC), (CX, 12.9, ZC)], 1.06, OX); DR = (CX-.52, CX+.52)
    [gasdrum(x, 7.5, 13.1, 5.0, .4, SMOOTH, FR) for x in DR]; portal((9.5, 11.9), (8.4, 11.7), 4.4, FR); [box(x-.32, x+.32, y-.09, y+.09, 4.54, 4.66, FR) for x in DR for y in (8.4, 11.7)]; [pipe([(x, 12.76, ZC+.82), (x, 12.76, 4.66)], .12, INOX) for x in DR]
    lines(LAG, (DR[0], 13.0, 5.0), (DR[1], 10.4, 5.35))
    # West of it the lye goes round: out of the drums into a cooler, through two filters and a pump, back in at the bottom. In front the water purifier and the switch cabinets.
    pipe([(DR[0], 7.9, 4.64), (DR[0], 7.9, 4.1), (8.95, 7.9, 4.1), (8.95, 7.9, 1.75)], .11, LAG, .25, (0, 1)); drum((8.95, 7.4, 1.4), (8.95, 11.4, 1.4), .36, OX, ()); [tube([(8.95, y-.05, 1.4), (8.95, y+.05, 1.4)], .42, FR) for y in (7.7, 11.1)]; [box(8.7, 9.2, y-.1, y+.1, .25, 1.1, FR) for y in (8.2, 10.6)]; [upright((8.2, y), .32, .8, 2.0, INOX, 4) for y in (8.3, 9.3)]; pipe([(8.95, 11.6, 1.4), (8.95, 11.95, 1.4), (8.2, 11.95, 1.4), (8.2, 9.62, 1.4)], .09, LAG, .18, (0, 1)); pipe([(8.2, 7.98, .95), (8.2, 7.2, .95), (8.2, 7.2, LIQ), (8.2, 6.9, LIQ)], .09, LAG, .12, (0, 1)); inline(8.2, 6.6, TEAL); pipe([(8.2, 6.3, LIQ), (8.2, 6.1, LIQ), (CX, 6.1, LIQ), (CX, 6.1, ZC-.95)], .09, LAG, .18, (1, 1))
    for y in (3.3, 4.5): upright((8.15, y), .4, .85, 3.6, INOX, 4); band((8.15, y), .4, 2.9, .12, DARK); upright((9.1, y), .3, .8, 2.2, OX, 4)
    pipe([(8.15, 3.3, 3.75), (8.15, 3.3, 4.05), (8.15, 4.5, 4.05), (8.15, 4.5, 3.75)], .08, INOX, .15); [pipe([(8.52, y, 1.5), (8.82, y, 1.5)], .07, INOX, None, (0, 0)) for y in (3.3, 4.5)]; pipe([(9.1, 4.78, 1.3), (9.1, 5.5, 1.3), (8.2, 5.5, 1.3), (8.2, 5.5, LIQ), (8.2, 6.1, LIQ)], .07, INOX, .12, (1, 0))
    box(7.6, 9.45, 1.35, 2.1, .25, .4, CONC); box(7.65, 9.4, 1.4, 2.05, .4, 2.0, OX); [box(x-.01, x+.01, 1.38, 1.41, .5, 1.95, DARK) for x in (8.23, 8.82)]; [box(x, x+.32, 1.375, 1.41, 1.45, 1.8, DARK) for x in (7.78, 8.36, 8.95)]; box(7.61, 9.44, 1.36, 2.09, 2.0, 2.08, FR)
    # Transformer with cooling fins, rectifier cabinets, a closed duct between them, a steel mast for the cables.
    box(.35, 3.45, .45, 3.3, .25, .42, CONC); box(.45, 3.4, .55, 3.2, .42, 3.05, OX); [box(x-.012, x+.012, .53, .56, .6, 2.9, DARK) for x in (1.18, 1.92, 2.66)]; [box(x, x+.4, .53, .56, 2.35, 2.75, DARK) for x in (.6, 1.34, 2.08, 2.82)]; [tube([(x, .5, 1.7), (x, .5, 1.95)], .025, STEEL) for x in (1.08, 1.82, 2.56, 3.28)]; box(.4, 3.45, .5, 3.25, 3.05, 3.15, FR); loft(.75, 3.1, .95, 2.75, .12, [(3.15, 0), (3.5, 0), (3.6, .1)], OX); box(.73, 3.12, .93, 2.77, 3.24, 3.4, DARK); [fan(x_, 1.85, 3.6, .42, OX, .22) for x_ in (1.4, 2.45)]; box(3.36, 3.46, .6, 1.2, BZ-.1, BZ+.4, DARK)
    box(3.38, 3.43, 2.4, 2.85, .8, 1.7, DARK); steps(3.53, 1.7, .25, 3.2, (1, 0)); box(1.4, 2.45, 3.15, 4.25, 1.5, 2.35, LAG); box(.4, 3.4, 4.0, 7.05, .25, .45, CONC); box(1.15, 2.65, 4.2, 6.85, .45, 2.75, FR); box(1.05, 2.75, 4.1, 6.95, 2.75, 2.85, FR); [box(x0, x0+.62, 4.35+.2*k, 4.4+.2*k, .75, 2.55, LAG) for x0 in (.48, 2.7) for k in range(12)]; [box(x0+.05, x0+.57, 4.3, 6.65, z, z+.12, FR) for x0 in (.48, 2.7) for z in (.72, 2.45)]
    drum((.95, 4.35, 3.35), (.95, 6.7, 3.35), .3, LAG, ()); [box(.85, 1.05, y-.05, y+.05, 2.8, 3.2, FR) for y in (4.9, 6.2)]; [box(1.0, 1.4, y-.05, y+.05, 2.8, 2.9, FR) for y in (4.9, 6.2)]; [ins(2.1, y, 2.85, 3.85, .13) for y in (4.75, 5.5, 6.25)]; box(.28, .48, 6.98, 7.18, .25, 7.2, FR); box(.24, 2.9, 7.0, 7.16, 6.35, 6.5, FR); tube([(.4, 7.08, 5.6), (1.3, 7.08, 6.4)], .05, FR); [(ins(x, 7.08, 6.5, 6.85, .08), tube([(x, 7.08, 6.8), (2.1, 4.75+.75*i, 3.85)], .022, DARK)) for i, x in enumerate((1.0, 1.8, 2.6))]
    # Brine tank, pump, two filters; liquor tank under the air cooler.
    t = (1.9, 9.); revolve(t, [(.25, 1.47), (.5, 1.47), (.55, 1.42), (3.9, 1.42)]+dome(3.9, 1.42, .32)[1:], SMOOTH, 64); [ring(t, 1.4, 1.49, z, DARK, .1) for z in (1.4, 3.4)]; rail(t, 1.3, 4.0, 0, math.tau); climb(t, 1.55, -38, .25, 4.9); relief(1.5, 9.4, 4.3); pipe([(0, 9., LIQ), (.55, 9., LIQ)], .16, LAG); pipe([(1.9, 10.35, LIQ), (1.9, 10.7, LIQ)], .13, LAG); inline(1.9, 11.0, BRUSH); pipe([(1.9, 11.35, LIQ), (1.9, FY-.4, LIQ)], .1, LAG); pipe([(1.9, 11.39, LIQ), (.85, 11.39, LIQ), (.85, FY-.4, LIQ)], .1, LAG, .15, (0, 1))
    for x in (.85, 1.9): upright((x, FY), .42, .75, 2.35, OX, 4); band((x, FY), .42, 1.5, .1, DARK); tube([(x, FY, 2.5), (x, FY, 3.0)], .1, LAG); relief(x-.2, FY-.18, 2.45)
    pipe([(.85, FY, 3.0), (.42, FY, 3.0), (.42, 12.5, 3.0), (.42, 12.5, .7), (1.9, 12.5, .7), (1.9, 12.5, .7)][:5], .09, LAG, .2, (1, 0)); pipe([(1.9, FY-.4, .7), (1.9, 12.5, .7), (3.2, 12.5, .7), (3.2, FY, .7)], .09, LAG, .2, (0, 0))
    c = (10.2, 15.85); revolve(c, [(.25, 1.25), (2.3, 1.25)]+dome(2.3, 1.25, .28)[1:], OX, 64); [ring(c, 1.24, 1.32, z, DARK, .1) for z in (.6, 1.9)]; relief(10.7, 15.55, 2.55); cooler(OX, 3.3, 10.2, 15.95); out(LAG)
    pipe([(9.02, 16.6, 3.75), (8.7, 16.6, 3.75), (8.7, 16.6, 1.), (8.7, 13.3, 1.), (3.43, 13.3, 1.), (3.43, 9., 1.), (3.3, 9., 1.)], .1, LAG, .2, (1, 1)); [upright((7.75, y), .4, .75, 2.0, OX, 4) for y in (14.5, 15.6)]; pipe([(7.75, 14.9, 1.4), (7.75, 15.2, 1.4)], .07, LAG, None, (0, 0))
    # Gas washers, drip pots and blowers.
    washers(9.3, INOX, None, False); [ring((x, 13.9), .67, .73, 8.0, OX, .5) for x in (1., 3.)]; deck_(.22, 3.8, 12.84, 14.8, 6.6, ((1., 13.9), (3., 13.9)), 2.95); steps(2.95, 12.76, .25, 6.6, (0, -1)); drains(); [box(x-.06, x+.06, 14.42, 14.54, .25, 6.5, FR) for x in (.3, 3.72)]; [box(x-.06, x+.06, 13.34, 13.46, .25, 6.5, FR) for x in (.3, 3.72)]
    for x in (1., 3.):
        pipe([(x, 13.9, 9.55), (x, 13.9, 10.2), (x, 15.4, 10.2), (x, 15.4, 2.75)], .2, INOX, .4); [arm((x, 14.55, z), (x, 15.4, z), FR) for z in (4.4, 8.6)]; arm((x, 14.8, 6.5), (x, 15.4, 6.5), FR); upright((x, 15.4), .5, .85, 2.35, OX, 4); relief(x-.3, 15.15, 2.5); pipe([(x+.44, 15.4, 1.75), (x+.62, 15.4, 1.75), (x+.62, 16.65, 1.75), (x+.62, 16.65, .97), (x+.3, 16.65, .97)], .14, INOX, .17, (0, 1)); tube([(x+.3, 16.65, .97), (x+.36, 16.65, .97)], .3, STEEL); tube([(x-.28, 16.65, .97), (x+.28, 16.65, .97)], .55, OX); tube([(x-.32, 16.65, .97), (x-.28, 16.65, .97)], .6, FR); tube([(x+.28, 16.65, .97), (x+.32, 16.65, .97)], .6, FR); box(x-.75, x+.4, 16.3, 17.0, .25, .45, CONC); tube([(x-.75, 16.65, .97), (x-.32, 16.65, .97)], .26, TEAL); box(x-.7, x-.4, 16.5, 16.8, .45, .75, FR); pipe([(x, 17.15, GAS), (x, 18., GAS)], .19, INOX)
    # Plate store in the crane's lane: two steel stands with hanging plates, a roller table with strapped sheets.
    for y, m in ((14.75, RAW), (16.0, RAW)): [box(x-.06, x+.06, y+s_*.55-.06, y+s_*.55+.06, .25, RIM, FR) for x in (4.36, 6.6) for s_ in (-1, 1)]; [box(4.3, 6.7, y+s_*.55-.05, y+s_*.55+.05, RIM-.02, RIM+.1, FR) for s_ in (-1, 1)]; [box(q-.05, q+.05, y-.55, y+.55, .5, .6, FR) for q in (4.36, 6.6)]; rack(y, RIM+.13-H, m, w=.85)
    [box(4.3, 7.3, y-.05, y+.05, .55, .7, FR) for y in (16.85, 17.65)]; [box(x-.05, x+.05, y-.05, y+.05, .25, .55, FR) for x in (4.4, 5.8, 7.2) for y in (16.85, 17.65)]; [tube([(4.4+.2*k, 16.87, .7), (4.4+.2*k, 17.63, .7)], .06, STEEL) for k in range(15)]; [(box(x, x+1.0, 16.88, 17.6, .77, 1.5, CU), [box(x+q, x+q+.05, 16.86, 17.62, .76, 1.51, DARK) for q in (.2, .72)]) for x in (4.5, 5.75)]
    # Washing machine at the south end: a steel box, open on top, where sprays rinse a rack.
    tub(X0, X1, 1.4, 2.9, .45, RIM-.05, INOX, .06, BLUE, 1.0); box(X0+.1, X1-.1, 1.5, 2.8, .25, .45, FR); [tube([(X0+.1, y, RIM), (X1-.1, y, RIM)], .05, INOX) for y in (1.46, 2.84)]; box(4.8, 6.2, 1.37, 1.4, .9, 1.6, PANE); [box(X0-.03, X1+.03, y, y+.06, RIM-.12, RIM, FR) for y in (1.37, 2.87)]; rack(2.15, RIM+.13-H, STAIN)
    # The crane: steel columns and runway beams, a double box girder, an electric hoist.
    for x in (XW, XE): [(box(x-.1, x+.1, y-.12, y+.12, .25, 5.12+DZ, FR), box(x-.18, x+.18, y-.2, y+.2, .25, .32, FR)) for y in POSTS]; box(x-.1, x+.1, 1.1, 17.8, 5.12+DZ, 5.5+DZ, FR); box(x-.035, x+.035, 1.1, 17.8, 5.5+DZ, RAIL, STEEL); [tube([(x, y+s*.1, 4.3+DZ), (x, y+s*.75, 5.12+DZ)], .05, FR) for y in POSTS for s in (-1, 1) if 1.1 < y+s*.75 < 17.8]; [box(x-.12, x+.12, q0, q1, 5.6+DZ, 5.9+DZ, DARK) for q0, q1 in ((1.1, 1.22), (17.68, 17.8))]
    y = CY[UP]; x = XM; z = HANG; [box(q-.16, q+.16, y-1.05, y+1.05, 5.68+DZ, 5.98+DZ, DARK) for q in (XW, XE)]; [tube([(q-.07, y+s*.75, 5.76+DZ), (q+.07, y+s*.75, 5.76+DZ)], .16, STEEL) for q in (XW, XE) for s in (-1, 1)]; [loft(XW-.2, XE+.2, y+s*.52-.17, y+s*.52+.17, .03, [(5.98+DZ, 0), (6.55+DZ, 0)], OX) for s in (-1, 1)]; box(x-.55, x+.55, y-.75, y+.75, 6.6+DZ, 6.78+DZ, DARK); tube([(x-.35, y, 7.0+DZ), (x+.2, y, 7.0+DZ)], .27, STEEL); tube([(x+.2, y, 7.0+DZ), (x+.62, y, 7.0+DZ)], .22, TEAL); box(x-.5, x-.35, y-.25, y+.25, 6.7+DZ, 7.2+DZ, DARK); [tube([(x+a, y+b, 6.9+DZ), (x+a, y+b, z+H+1.05)], .015, DARK) for a in (-.1, .1) for b in (-.07, .07)]; box(x-.16, x+.16, y-.12, y+.12, z+H+.75, z+H+1.1, YEL); fence([(XW-.1, y+.72), (XE+.1, y+.72)], 6.55+DZ, YEL, (.5, 1.), .03); box(XW-.1, XE+.1, y+.66, y+.95, 6.47+DZ, 6.54+DZ, GRATE)
    hoisted(y, z, x, z+H+.77, FR, STEEL); steps(7.55, 12.4, .25, 5.6+DZ, (1, 0))
    return dict(load=(4.6, y-.4, HANG+.7), cell=(CX+.75, 3.4, ZC+.6), drums=(DR[1]+.2, 8.6, 5.3), power=(1.6, .55, 2.4), pots=(3.2, 13.4, 8.2), pure=(8.15, 3.1, 3.2), cooler=(11.2, 15.4, 4.4))


def case(y0, y1):
    """A closed body for one rack of plates, open on top under two sliding halves."""
    x0, x1 = 4.28, 6.72; loft(x0, x1, y0, y1, .12, [(.25, 0), (RIM+.06, 0)], SMOOTH); loft(x0-.02, x1+.02, y0-.02, y1+.02, .12, [(.95, 0), (1.55, 0)], PANE); loft(x0-.015, x1+.015, y0-.015, y1+.015, .12, [(.25, 0), (.6, 0)], BRUSH)
    m = max(.05, (y1-y0-1.45)/2); box(x0+.065, x1-.065, y0+m, y1-m, RIM+.02, RIM+.075, DARK); [box(x0, x1, y-.03, y+.03, RIM+.06, RIM+.2, BRUSH) for y in (y0+.04, y1-.04)]; [loft(q, q+1.14, y0+.09, y1-.09, .1, [(RIM+.2, 0), (RIM+.26, 0), (RIM+.34, .1)], n) for q, n in ((x0+.08, SMOOTH), (x0+1.24, INOX))]


def g3():
    """Pale bevelled bodies, stainless edges, glass; two hydrogen cells with gold ribs; no driver."""
    mainbars(); feedline(INOX, 2.52); walkway(1.05)
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.03, y+PITCH/2-.03; tub(X0, X1, a, b, .3, RIM, SMOOTH, .1, BLUE, .15); box(X0-.02, X1+.02, a-.01, b+.01, .25, .6, BRUSH); box(X0-.03, X0, a+.2, b-.2, .9, 1.55, PANE); contacts(a+.08, b-.08)
        if k != UP: rack(y, RIM+.13-H, CU, cell=True); [loft(q, q+1.12, a+.2, b-.2, .1, [(RIM+.2, 0), (RIM+.26, 0), (RIM+.34, .1)], INOX if k % 2 else SMOOTH) for q in (X0+.04, X0+1.24)] if k in (0, 4, 5) else None
    # Two hydrogen cells side by side, 12 m long and 2 m across: polished ribs, every fourth one broader and gold; the gas drums on a frame over their north half.
    for c in (CX1, CX): stack(c, YA, YB, ZC, 1.0, .3, (INOX, BRUSH), CORE, SMOOTH, 4, 16); saddles(c, (2.6, 5.0, 7.4, 9.8, 12.2), 1.0, SMOOTH); tube([(c, 12.62, ZC), (c, 12.9, ZC)], 1.05, SMOOTH); [tube([(c, y, ZC), (c, y-s_*.07, ZC)], .5, GOLD) for y, s_ in ((YA, 1), (YB, -1))]
    [gasdrum(x, 7.5, 13.1, 5.0, .46, SMOOTH, GOLD) for x in (CX1, CX)]; portal((7.6, 9.73, 11.91), (8.4, 11.9), 4.3, BRUSH); [box(x-.36, x+.36, y-.1, y+.1, 4.44, 4.6, BRUSH) for x in (CX1, CX) for y in (8.4, 11.9)]
    for a, b, x0, x1 in ((CX1-.4, CX-.4, CX1-.2, CX1+.2), (CX+.4, CX1+.4, CX+.2, CX-.2)): pipe([(a, 12.76, ZC+.93), (a, 12.76, 4.7)], .11, INOX)
    [pipe([(CX-.4, 12.76, ZC+.93), (CX-.4, 12.76, 3.95), (CX-.4, 11.2, 3.95), (CX1, 11.2, 3.95), (CX1, 11.2, 4.58)], .11, INOX, .18), pipe([(CX1+.4, 12.76, ZC+.93), (CX1+.4, 12.76, 3.65), (CX1+.4, 10.5, 3.65), (CX, 10.5, 3.65), (CX, 10.5, 4.58)], .11, INOX, .18)]
    [pipe([(c, 7.95, 4.58), (c, 7.95, 4.), (c+q, 7.95, 4.), (c+q, 7.95, .8), (c, 7.95, .8), (c, 7.95, ZC-.95)], .1, INOX, .18) for c, q in ()]; lines(INOX, (CX1, 13.0, 5.0), (CX, 9.6, 5.42))
    # Rectifier house: one long body with cooling fins, the bars come out of its east side.
    loft(.3, 3.42, .4, 7.05, .35, [(.25, 0), (3.7, 0), (4.35, .5)], SMOOTH); loft(.27, 3.45, .37, 7.08, .35, [(.25, 0), (.75, 0)], DARK); loft(.27, 3.45, .37, 7.08, .35, [(1.5, 0), (2.15, 0)], PANE); box(3.36, 3.48, .6, 1.2, BZ-.12, BZ+.42, DARK); [box(.24, .32, 3.4+.17*k, 3.46+.17*k, 2.4, 3.55, BRUSH) for k in range(18)]; [fan(1.86, y, 4.35, .52, INOX, .3) for y in (1.6, 2.95)]; box(.95, 2.8, 4.0, 6.5, 4.33, 4.5, BRUSH); [ins(x, 5.9, 4.5, 5.4, .13) for x in (1.2, 1.87, 2.54)]; loft(1.0, 2.75, 4.15, 5.3, .15, [(4.5, 0), (4.95, 0), (5.1, .15)], DARK); steps(3.56, 5.4, 1.05, 4.4, (1, 0))
    box(.28, .48, 7.2, 7.4, .25, 7.2, STEEL); box(.24, 2.9, 7.22, 7.38, 6.35, 6.5, STEEL); tube([(.4, 7.3, 5.6), (1.3, 7.3, 6.4)], .05, STEEL); [(ins(x, 7.3, 6.5, 6.85, .08), tube([(x, 7.3, 6.8), (q, 5.9, 5.4)], .022, DARK)) for x, q in ((1.0, 1.2), (1.8, 1.87), (2.6, 2.54))]
    # Brine tank, filter house, liquor tank under its cooler.
    t = (1.9, 9.); octo(t, [(.25, 1.45), (4.4, 1.45), (5.0, .95), (5.0, 0)], SMOOTH); octo(t, [(.25, 1.48), (.8, 1.48)], BRUSH); octo(t, [(3.3, 1.48), (3.8, 1.48)], DARK); relief(1.6, 9.3, 5.0); pipe([(0, 9., LIQ), (.45, 9., LIQ)], .16, INOX); climb(t, 1.55, -25, .25, 5.1); pipe([(1.9, 10.45, LIQ), (1.9, 10.75, LIQ)], .13, INOX)
    loft(.35, 2.5, 10.72, 12.4, .25, [(.25, 0), (2.5, 0), (2.85, .25)], SMOOTH); loft(.32, 2.53, 10.69, 12.43, .25, [(1.3, 0), (1.85, 0)], PANE); motor_((1.0, 11.4, 2.83), .22, .6, BRUSH); steps(2.6, 11.2, .25, 2.9, (1, 0))
    c = (5.4, 15.9); octo(c, [(.25, 1.25), (2.5, 1.25), (2.85, .9), (2.85, 0)], SMOOTH); octo(c, [(1.1, 1.27), (1.5, 1.27)], DARK); relief(5.8, 15.7, 2.8); cooler(SMOOTH, 3.35, 5.4, 15.9); out(INOX); pipe([(4.18, 16.3, 3.8), (4.0, 16.3, 3.8), (4.0, 16.3, 1.), (4.0, 12.6, 1.), (3.43, 12.6, 1.), (3.43, 9., 1.), (3.3, 9., 1.)], .1, INOX, .16, (1, 1))
    # Four columns: a washer and a drying column for each gas.
    washers(12.0, INOX, None, True)
    for x in (1., 3.):
        c = (x, 15.6); revolve(c, [(.25, .74), (.4, .74), (.5, .68), (12.0, .68)]+dome(12.0, .68, .5, .2)[1:], SMOOTH, 48); [ring(c, .66, .74, z, BRUSH, .09) for z in (2.4, 10.8)]; [ring((x, 13.9), .67, .72, z, SMOOTH, .7) for z in (9.4,)]; pipe([(x, 13.9, 12.3), (x, 13.9, 13.0), (x, 15.6, 13.0), (x, 15.6, 12.3)], .2, INOX, .4); pipe([(x, 16.2, GAS), (x, 18., GAS)], .19, INOX, None, (1, 1)); relief(x-.35, 15.6, 12.25); relief(x-.35, 13.9, 12.25)
    for z in (6.6, 11.2): deck_(.22, 3.8, 12.84, 16.45, z, [(x, y) for x in (1., 3.) for y in (13.9, 15.6)], 2.95)
    [box(x-.06, x+.06, y-.06, y+.06, .25, 11.1, BRUSH) for x in (.3, 3.72) for y in (13.4, 16.37)]; steps(2.95, 12.76, .25, 11.2, (0, -1)); drains()
    # Hot cell: closed, with its own hood, three electrode heads, the feed from the west in a closed screw, a covered channel for the metal.
    loft(8.07, 11.5, 14.2, 17.6, .3, [(.25, 0), (3.5, 0), (4.2, .4)], SMOOTH); loft(8.04, 11.53, 14.17, 17.63, .3, [(.25, 0), (1.35, 0)], DARK); loft(8.05, 11.52, 14.18, 17.62, .3, [(2.75, 0), (3.1, 0)], BRUSH); [box(11.48, 11.6, y, y+.06, 1.5, 2.6, BRUSH) for y in [16.0+.16*k for k in range(8)]]
    tube([(11.4, 15.1, 2.05), (11.62, 15.1, 2.05)], .34, DARK); tube([(11.6, 15.1, 2.05), (11.65, 15.1, 2.05)], .2, EYE); box(11.45, 12., 14.5, 15.5, .6, 1.0, DARK); box(11.45, 12., 14.45, 15.55, 1.0, 1.2, BRUSH); box(11.55, 11.85, 14.6, 15.4, .25, .6, DARK); tube([(11.98, 15., 1.05), (12., 15., 1.05)], .01, DARK)
    for y in (15.2, 15.82, 16.44): tube([(9.4, y, 4.15), (9.4, y, 4.55)], .3, BRUSH); tube([(9.4, y, 4.55), (9.4, y, 5.35)], .15, DARK); box(9.22, 9.58, y-.18, y+.18, 4.85, 5.1, CU)
    bar([(XP, 12.6, BZ), (XP, 12.6, 4.65)]); bar([(XP, 12.6, 4.65), (XP, 14.75, 4.65), (8.95, 14.75, 4.65), (8.95, 16.6, 4.65)]); [box(9.0, 9.25, y-.05, y+.05, 4.9, 4.98, CU) for y in (15.2, 15.82, 16.44)]; [ins(8.95, y, 4.2, 4.65) for y in (14.85, 16.5)]; box(XP-.04, XP+.04, 13.24, 13.36, 4.45, 4.55, FR); bar([(9.73, 13.62, BZ), (9.73, 14.25, BZ)]); box(9.5, 9.96, 14.12, 14.2, BZ-.12, BZ+.4, PORC)
    tube([(0, 17., 1.55), (7.4, 17., 1.55)], .24, INOX); tube([(0, 17., 1.55), (.1, 17., 1.55)], .4, STEEL); [tube([(x-.05, 17., 1.55), (x+.05, 17., 1.55)], .33, STEEL) for x in (2.0, 7.0)]; [box(x-.05, x+.05, 16.95, 17.05, .25, 1.33, BRUSH) for x in (2., 7.0)]; loft(7.3, 7.9, 16.7, 17.3, .08, [(.25, 0), (5.25, 0), (5.4, .1)], BRUSH); tube([(7.85, 17., 4.8), (8.6, 17., 4.8)], .14, INOX); box(8.5, 9.32, 16.72, 17.32, 4.17, 4.3, BRUSH); loft(8.53, 9.29, 16.75, 17.29, .08, [(4.3, .04), (5.0, 0), (5.12, .08)], INOX)
    pipe([(9., 17.55, 3.45), (9., 18., 3.45)], .3, INOX); pipe([(11., 0, GAS), (11., .3, GAS), (11., .3, .42), (11.76, .3, .42), (11.76, 14.3, .42)], .07, INOX, .12, (1, 1)); steps(7.95, 15.6, .25, 4.3, (-1, 0))
    # A cased plate rack at the end of the row and the plate magazine with the washer at its south end, under the crane.
    case(11.5, 12.75); case(1.4, 2.95)
    # The hall over the copper row: five slim pale ribs, glass on the roof and both sides above the crane, a narrow closed strip with two fans on the roof.
    ZE, ZR = 8.7, 10.0; PR = [(3.5, .25), (3.7, .25), (3.7, 9.2), (4.12, 9.75), (6.18, 9.75), (7.34, 8.6), (7.34, .25), (7.52, .25), (7.52, 8.72), (6.3, ZR), (4.0, ZR), (3.5, 9.3)]; n = len(PR)
    for y in POSTS: mesh([(a, y+s_*.11, b) for s_ in (-1, 1) for a, b in PR], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], FR)
    bar_ = lambda p, q, t=.03: tube([p, q], t, DARK); SK = [((7.5, 7.2), (7.5, 8.72), 2), ((7.5, 8.72), (6.3, 9.98), 2), ((6.3, 9.98), (4.9, 9.98), 1), ((3.52, 7.2), (3.52, 9.3), 2), ((3.52, 9.3), (4.0, 9.98), 1)]
    for y0, y1 in zip(POSTS, POSTS[1:]):
        a, b = y0+.11, y1-.11; box(4.0, 4.9, a, b, 9.86, 10.02, SMOOTH)
        for (u0, w0), (u1, w1), k_ in SK:
            mesh([(u0, a, w0), (u0, b, w0), (u1, b, w1), (u1, a, w1)], [(0, 1, 2, 3)], SKY_ if w1 > 9.9 and u1 > 5 else PANE_); [bar_((u0+(u1-u0)*j/k_, a, w0+(w1-w0)*j/k_), (u0+(u1-u0)*j/k_, b, w0+(w1-w0)*j/k_)) for j in range(k_+1)]; [bar_((u0, a+(b-a)*j/3, w0), (u1, a+(b-a)*j/3, w1)) for j in range(4)]
    for y in (POSTS[0], POSTS[-1]): mesh([(3.7, y, 7.6), (7.34, y, 7.6), (7.34, y, 8.6), (6.18, y, 9.75), (4.12, y, 9.75), (3.7, y, 9.2)], [(0, 1, 2, 3, 4, 5)], PANE_); box(3.7, 7.34, y-.05, y+.05, 7.5, 7.6, DARK); [bar_((x, y, 7.6), (x, y, 9.75)) for x in (4.6, 5.5, 6.2)]; bar_((3.7, y, 8.6), (7.34, y, 8.6))
    [fan(4.45, y, 10.02, .36, INOX, .25) for y in (2.4, 3.3, 11.2, 12.2)]; steps(3.38, 12.2, .25, 9.3, (-1, 0))
    for x, s_ in ((3.82, 1), (7.22, -1)): box(x-.1, x+.1, 1.2, 13.4, 6.3, 6.65, FR); box(x-.035, x+.035, 1.2, 13.4, 6.65, RAIL, STEEL); [box(x-.09, x+.09, *q, RAIL, RAIL+.25, DARK) for q in ((1.2, 1.3), (13.3, 13.4))]
    y = CY[UP]; x = XM; z = HANG; [(box(q-.11, q+.11, y-.78, y+.78, 6.84, 7.06, DARK)) for q in (3.82, 7.22)]; [(box(3.8, 7.24, y+s_*.45-.17, y+s_*.45+.17, 7.02, 7.5, STEEL), box(4.1, 6.94, y+s_*.45-.185, y+s_*.45+.185, 7.12, 7.38, DARK)) for s_ in (-1, 1)]
    loft(x-.6, x+.6, y-.7, y+.7, .15, [(7.5, 0), (7.95, 0), (8.15, .15)], SMOOTH); box(x-.61, x+.61, y-.71, y+.71, 7.6, 7.74, PANE); [box(x+a-.07, x+a+.07, y-.07, y+.07, z+H+.4, 7.6, BRUSH) for a in (-.32, .32)]; [box(x+a-.1, x+a+.1, y-.1, y+.1, 6.2, 7.6, DARK) for a in (-.32, .32)]; box(x-.75, x+.75, y-.28, y+.28, z+H+.38, z+H+.55, DARK)
    hoisted(y, z, x, 5., YEL, DARK)
    return dict(load=(4.6, y-.4, HANG+.8), cell=(CX+.75, 3.4, ZC+.6), drums=(CX+.2, 8.6, 5.4), crane=(6.4, y-.6, 7.4), power=(1.6, .4, 2.8), hot=(11.3, 14.6, 3.6), pots=(3.4, 15.1, 12.2))


box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 12, 0, 18); BIG = set(bpy.data.objects); MARKS = (g1, g2, g3)[G-1]()
exec("for c_ in bpy.data.curves"+CON.split("\nfor c_ in bpy.data.curves")[1].split("\ndef view(")[0].replace("(.58,", "(.78,"))      # what is on the plot, what stands in a climber's way (0.7 m deep), box: queries
exec("def view("+CON.split("\ndef view(")[1].split("\nonly = ")[0])
only = sys.argv[sys.argv.index("--")+3:]; FRONT, BACK_ = (.5, -.866, .727), (-.5, .866, .727)
[view(n_, eval(d_), eval(a_), float(k_), 1100, 900) for n_, a_, k_, d_ in (q.split(":")[1:] for q in only if q.startswith("near:"))]
if "plain" in only or not only: view("plain", FRONT, w=1536, h=1024, fit=True)
WHO = mat("worker", "3a3f45", .8); PERSON = WHO; import draft_shapes as ds_; ds_.PERSON = WHO; people((2.2, .2) if G == 1 else (6.2, .3), (11.6, .9)); AIM_ = (6, 9, 6.6)
("front" in only or not only) and view("front", FRONT, AIM_, 27.4, 1300, 1120); ("back" in only or not only) and view("back", BACK_, AIM_, 27.4, 1300, 1120)
