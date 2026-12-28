"""Free drafts at true scale: the Electrolyser in three grades on 12 x 18 m (gauntlet, 28 December 2026). Current goes through rows of cells full of liquid. In the east
row plates hang in open cells and copper grows on them; a travelling hoist lifts one rack of plates out, dripping, and carries it along the row. In the west row gas rises
from closed cells into two headers. The thick bare copper bars that feed both rows run between them.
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
    d.text((40, 26), "Electrolyser, grades 1 to 3 on the same 12 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The travelling hoist lifts a dripping rack of copper plates out of one cell and carries it along the row to the next. It is the same at every grade.", font=F(34), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m = json.load(open(D/f"front_{g}.png.json")); X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for q, (t, x, y) in tags.items():
            p = (X+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(28, 1))+24; x += X; y += 160; d.line((*p, x if x > p[0] else min(p[0], x+w), y+22), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+44), 7, fill=INK); d.text((x+12, y+6), t, font=F(28, 1), fill="white")
        d.text((X+40, H+186), head, font=F(44, 1), fill=INK); [d.text((X+40, H+246+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    o.resize((W*3*2//3, (H*2+400)*2//3), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G1, Tech Level 2: 7.5 m tall", "Vats, bathtubs and tiled troughs under an electric hoist on timber and rail.", "A locomotive's generator makes the current; old boilers wash the gas.",
         dict(load=("dripping copper plates", 40, 400), crane=("travelling chain hoist", 640, 250), bars=("copper bars", 60, 1000), power=("locomotive's generator", 20, 740), gas=("closed gas cells", 40, 490), pots=("wash pots for the gas", 290, 310), wash=("rinsing stand", 900, 1040), yard=("copper yard", 1060, 440))),
        ("G2, Tech Level 3: 10.4 m tall", "Six plate cells and five gas cells. Adds transformer and rectifier,", "brine filters, two gas washers with blowers, an air cooler.",
         dict(load=("dripping copper plates", 30, 330), crane=("electric gantry crane", 860, 230), bars=("copper bars", 60, 1040), power=("+ rectifier", 20, 850), trafo=("+ transformer", 20, 650), gas=("closed gas cells", 30, 490), pots=("+ gas washers", 180, 150), cooler=("+ air cooler", 960, 350), wash=("washing machine", 900, 1040))),
        ("G3, Tech Level 5: 13.2 m tall", "Stacks and cased cells under a glazed hall, a crane without a driver.", "Adds the hot cell for molten metals and two gas drying columns.",
         dict(load=("dripping copper plates", 30, 420), crane=("driverless crane", 40, 290), bars=("copper bars", 60, 1040), power=("rectifier house", 20, 830), hot=("+ hot cell", 1080, 420), pots=("+ drying columns", 880, 100), wash=("plate magazine", 900, 1040), molten=("molten metal out", 1010, 860))))
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
CON = (HERE/"contactor_draft.py").read_text(); exec(CON.split("\nexec((HERE", 1)[1].join(["exec((HERE", ""]).split("\ndef circuit(")[0])      # shapes and paints of the Contactor's drafts
WOOD = mat("weathered timber", "746f68", .92, 0, .08); PLANK = mat("weathered planks", "88837b", .92, 0, .12); STAVE = mat("weathered staves", "7d776e", .9, 0, .12)
FR = (WOOD, mat("frame steel", "5b6367", .5, .35), mat("pale frame", "c9c8c0", .4, .2))[G-1]; IRON = (RUST, FR, DARK)[G-1]
CU = mat("bare copper", "9c8072", .38, .7); RAW = mat("raw copper", "574740", .65, .5); BLUE = mat("copper liquor", "3d6470", .14); TAR = mat("tarred timber", "3b3733", .8, 0, .06); PORC = mat("porcelain", "dcdcd4", .2); TILE = mat("old tiles", "a9b3a4", .45, 0, .2); ROD = mat("hanger rods", "7d6459", .5, .7); ZINC = mat("old zinc", "8f979a", .5, .4, .25)
PANE_ = mat("hall glass", "cfe0e2", .05); PANE_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .08; SKY_ = mat("sky in the glass", "eaf1f5", .05); SKY_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .42; WET = mat("wet drops", "9fd0de", .1); STAIN = mat("raised plates", "dbb7a0", .3, .35); INSU = mat("insulating blocks", "8e8d86", .7); EYE = mat("dark porthole", "22262a", .15)
RIM = (1.75, 1.95, 2.1)[G-1]; H = (1.15, 1.3, 1.45)[G-1]; N = (7, 12, 18)[G-1]; RAIL = (5.7, 6.5, 6.8)[G-1]; DZ = (.8, .9, 1.)[G-1]; HANG = RIM+(1.15, 1.2, 1.2)[G-1]; XW, XE = 4.45, 11.6; X0, X1 = 7.9, 10.6; POSTS = (.7, 4., 7.3, 10.6, 13.45, 17.6); BZ = 2.3
Y0, Y1 = 2.95, 11.75 if G < 3 else 11.3; K = (4, 6, 6)[G-1]; PITCH = (Y1-Y0)/K; CY = [Y0+PITCH*(k+.5) for k in range(K)]; W = (1.5, 1.05, 1.05)[G-1]; UP = (1, 2, 2)[G-1]; FY = 11.88
PIP = (RUST, LAG, INOX)[G-1]; RE = .17 if G < 3 else .1; FADE[0] = mat("faded cream", "bcb7a8", .72, .05, .4); FADE[4] = mat("faded ochre", "989182", .72, .05, .4)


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
def contacts(y0, y1):
    """The two contact bars on the long rims of a cell, on porcelain, each with its strap up to one of the main bars."""
    for y, x in ((y0, 7.6), (y1, 7.2)): box(7.74 if x > 7.5 else x-.06, X1-.1, y-.05, y+.05, RIM, RIM+.1, CU); box(x-.07 if x < 7.5 else 7.62, x+.07 if x < 7.5 else 7.76, y-.05, y+.05, RIM, BZ+.12, CU)
def mainbars():
    """From the machine that makes the current, over the aisle, past the south end of the rows and north between them. The outer bar is plus, the inner one minus."""
    xs = (3.0, 3.4, 3.4)[G-1]; e = G == 3
    if e:
        bar([(xs, 2.25, BZ), (7.6, 2.25, BZ), (7.6, 14.4, BZ), (7.9, 14.4, BZ)]); bar([(7.9, 14.4, BZ), (7.9, 14.4, 4.65)]); bar([(7.9, 14.4, 4.65), (9.95, 14.4, 4.65), (9.95, 16.25, 4.65)]); bar([(xs, 2.6, BZ), (7.2, 2.6, BZ), (7.2, 14.8, BZ), (8.1, 14.8, BZ)])
        box(8.0, 8.09, 14.55, 15.05, BZ-.12, BZ+.4, PORC); tube([(7.98, 14.4, 3.35), (8.1, 14.4, 3.35)], .1, PORC); [ins(*q, 4.2, 4.65) for q in ((8.75, 14.4), (9.95, 14.9), (9.95, 15.9))]
    else: bar([(xs, 2.25, BZ), (7.6, 2.25, BZ), (7.6, Y1, BZ)]); bar([(xs, 2.6, BZ), (7.2, 2.6, BZ), (7.2, Y1, BZ)])
    for y in ((3.45, 5.85, 9.3, 11.4), (3.75, 6.7, 9.6, 11.45), (3.35, 6.25, 9.6, 11.4, 13.28))[G-1]: [box(x-.04, x+.04, y-.05, y+.05, .25, BZ-.17, IRON) for x in (6.97, 7.8)]; box(6.93, 7.84, y-.05, y+.05, BZ-.27, BZ-.17, IRON); [ins(x, y, BZ-.17, BZ) for x in (7.2, 7.6)]
    for x in (4.75, 6.3): [box(x-.05, x+.05, y-.05, y+.05, .25, BZ-.2, IRON) for y in (2.0, 2.85)]; box(x-.05, x+.05, 1.95, 2.9, BZ-.3, BZ-.2, IRON); [ins(x, y, BZ-.2, BZ) for y in (2.25, 2.6)]
def feedline(za, m, r=.11):
    """One pipe under the bars feeds both rows; the one below it takes the used liquor by its own fall to the liquor tank in the north."""
    pipe([(3.2 if G == 1 else 1.9 if G == 2 else 2.9, FY, za)]*0+[(4.9, FY, za), (4.9, FY, 1.2), (7.25, FY+.08, 1.2)][:0]+[(7.25, FY+.1, 1.2), (7.25, Y0+.6, 1.2)], r, m, None, (0, 1)); pipe([(7.5, Y0+.5, .5), (7.5, 13.6, .5), (6.35, 13.6, .5), (6.35, 14.18 if G < 3 else 14.06, .5)], r+.01, m, .25, (1, 0))
    [(tube([(7.25, y, 1.2), (X0+.05, y, 1.2)], .06, m), tube([(7.5, y+.25, .5), (X0+.05, y+.25, .5)], .06, m), tube([(7.6, y, 1.2), (7.7, y, 1.2)], .11, STEEL)) for y in CY]
def out():
    """Liquor tank, two pumps in the line: one to the east edge, one back round to the feed tank."""
    m = (RUST, LAG, INOX)[G-1]; mm = (FADE[2], BRUSH, BRUSH)[G-1]; pipe([(5.9, 14.15, LIQ), (5.9, 13., LIQ)], .15, m, None, (1, 0)); pipe([(5.9, 13., LIQ), (6.2, 13., LIQ)], .15, m, None, (0, 1)); pipe([(6.9, 13., LIQ), (12., 13., LIQ)], .16, m); pipe([(5.9, 13., LIQ), (5.55, 13., LIQ)], .15, m, None, (0, 1)); inline(6.55, 13., mm); inline(5.2, 13., mm); valve(9.0, 13., LIQ+.1); prop(10.2, 13., LIQ-.15, IRON); prop(8.0, 13., LIQ-.15, IRON)
    if G == 1: pipe([(4.85, 13., LIQ), (4.0, 13., LIQ), (4.0, 9., LIQ), (3.32, 9., LIQ)], .14, m, .3)
    else: pipe([(4.86, 13., LIQ), (4.7, 13., LIQ), (4.7, 13., 3.45), (5.05, 13., 3.45), (5.05, 14.36, 3.45)], .13, m, .16, (0, 1)); pipe([(4.75, 15.95, 3.75), (4.0, 15.95, 3.75), (4.0, 15.95, LIQ), (4.0, 9., LIQ), (3.32, 9., LIQ)], .14, m, .3)
    [prop(4.0, y, LIQ-.12, IRON) for y in (10., 12.)]
def headers(z, r, m, cells, t):
    """Two gas headers over the closed cells: hydrogen on the west side, the other gas on the east side, half a metre higher."""
    for x, q in ((5.3, z), (6.4, z+.5)): [pipe([(x, y, t), (x, y, q)], r*.62, m, None, (1, 0)) for y in cells]
    pipe([(5.3, cells[0]-.55, z), (5.3, 13.9, z), (3.68 if G > 1 else 3., 13.9, z)]+([(3., 13.9, 3.25)] if G == 1 else []), r, m, .4); pipe([(6.4, cells[0]-.55, z+.5), (6.4, 13.03 if G > 1 else 12.95, z+.5)]+([(2., 13.03, z+.5), (2., 13.9, z+.5), (1.68, 13.9, z+.5)] if G > 1 else [(1., 12.95, z+.5), (1., 13.9, z+.5), (1., 13.9, 3.25)]), r*.9, m, .3)
    [tube([(x, cells[0]-.62, q), (x, cells[0]-.52, q)], r*1.55, STEEL if G > 1 else RUST) for x, q in ((5.3, z), (6.4, z+.5)) if G < 3]; [relief(x, cells[0]+.75, q+(r if G < 3 else .3)) for x, q in ((5.3, z), (6.4, z+.5))]; prop(6.4, 12.45, z+.5-r, IRON); prop(*((3.6, 12.95) if G == 1 else (4.4, 13.03)), z+.5-r, IRON)
def walkway(z=.95):
    """Raised walk along the east side of the plate cells, with steps at its south end."""
    m = PLANK if G == 1 else GRATE; r_ = WOOD if G == 1 else YEL if G == 2 else STEEL; box(10.66, 11.36, 2.6, 12.1, z-.07, z, m); [box(x-.04, x+.04, y-.04, y+.04, .25, z-.07, IRON) for x in (10.7, 11.32) for y in (2.7, 5.1, 7.5, 9.9, 12.)]
    [box(10.68, 11.34, 2.32-.28*k, 2.6-.28*k, z-.23*(k+1)-.05, z-.23*(k+1), m) for k in range(2)]; [box(x-.03, x+.03, 1.98, 2.62, .25, .28, IRON) for x in (10.7, 11.32)]; [mesh([(x-.02, 1.95, .25), (x+.02, 1.95, .25), (x+.02, 2.62, z-.05), (x-.02, 2.62, z-.05), (x-.02, 2.2, .25), (x+.02, 2.2, .25), (x+.02, 2.62, z-.3), (x-.02, 2.62, z-.3)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2)], IRON) for x in (10.7, 11.32)]; fence([(11.34, 2.6), (11.34, 12.08)]+([(10.68, 12.08)] if G < 3 else [(11.34, 12.58)]), z, r_)
    if G == 3: box(10.66, 11.36, 12.1, 12.6, z-.07, z, m); box(10.68, 11.36, 12.6, 13.76, 1.25, 1.32, m); [box(x-.04, x+.04, y-.04, y+.04, .25, 1.25, IRON) for x in (10.73, 11.32) for y in (12.7, 13.71)]; fence([(11.34, 12.6), (11.34, 13.74), (10.7, 13.74)], 1.32, r_); fence([(10.7, 12.62), (10.7, 13.18)], 1.32, r_); [box(10.5-.2*k, 10.7-.2*k, 13.22, 13.74, 1.02-.26*k, 1.06-.26*k, m) for k in range(3)]; [mesh([(10.7, y, 1.25), (10.7, y, 1.05), (10.1, y, .25), (9.95, y, .25)]+[(10.7, y+.04, 1.25), (10.7, y+.04, 1.05), (10.1, y+.04, .25), (9.95, y+.04, .25)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2)], IRON) for y in (13.2, 13.72)]
GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12; GLOW.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.25, .1, .03, 1)
def drips(y, z, e=random.Random(3)):
    for i in range(70): x = e.uniform(X0+.3, X1-.3); q = e.uniform(-W/2, W/2); a = e.uniform(RIM-.1, z-.03); tube([(x, y+q, a), (x, y+q, max(a-e.uniform(.1, .45), RIM-.2))], .014, WET)


def motor_h(p, r, L, m):
    """An old electric motor lying along x, with cooling ribs and a dark end."""
    x, y, z = p; tube([(x, y, z), (x+L, y, z)], r, m); tube([(x+L, y, z), (x+L+.08, y, z)], r*.8, DARK); [tube([(x+.06+(L-.12)*k/5, y, z), (x+.09+(L-.12)*k/5, y, z)], r*1.1, m) for k in range(6)]; box(x+.1, x+L-.1, y-r, y+r, z-r-.03, z-r*.6, DARK)
def cable(y, R_):
    """The hoist's cable: it hangs in loops from a wire along the east runway and goes up to the two motors."""
    x = XE-.25; z = R_-.12; tube([(x, .6, z), (x, 17.7, z)], .015, STEEL); [box(x, XE-.1, q-.03, q+.03, z-.03, z+.03, RUST) for q in (.62, 4., 7.3, 10.6, 13.45, 17.68)]; n = 5; L = (y-1.05-.8)/n
    for k in range(n): a = .8+L*k; tube([(x, a+L*i/10, z-.05-.55*(1-(2*i/10-1)**2)) for i in range(11)], .025, DARK, .05); tube([(x, a, z-.08), (x, a, z+.03)], .05, DARK)
    tube([(x, y-1.05, z-.05), (x, y-.62, z-.2), (x-.1, y-.62, R_+.95), (10.1, y-.3, R_+1.2), (9.95, y, R_+1.4)], .025, DARK, .15)


def g1():
    """Vats, bathtubs and tiled troughs, timber and old rail."""
    e = random.Random(2); mainbars(); feedline(2.6, RUST); walkway()
    # Plate cells: a tarred vat, a pair of old bathtubs' iron, a tiled brick trough, a tarred vat.
    for k, y in enumerate(CY):
        a, b = y-1.0, y+1.0; box(X0+.1, X1-.1, a+.15, b-.15, .25, .5, OLDB if k != 1 else WOOD)
        if k in (0, 3): tub(X0, X1, a, b, .5, RIM, TAR, .13); [box(X0-.03, X1+.03, q0, q1, z, z+.07, RUST) for z in (.75, 1.4) for q0, q1 in ((a-.03, a), (b, b+.03))]; [box(q0, q1, a-.03, b+.03, z, z+.07, RUST) for z in (.75, 1.4) for q0, q1 in ((X0-.03, X0), (X1, X1+.03))]; [box(X1, X1+.02, a+.25*q-.012, a+.25*q+.012, .5, RIM, DARK) for q in range(1, 8)]
        elif k == 1: tub(X0, X1, a, b, .5, RIM, FADE[7], .1); [box(X0-.05, X1+.05, *q, RIM-.08, RIM, FADE[7]) for q in ((a-.05, a+.1), (b-.1, b+.05))]; [box(*q, a-.05, b+.05, RIM-.08, RIM, FADE[7]) for q in ((X0-.05, X0+.1), (X1-.1, X1+.05))]; box(X1, X1+.03, y-.5, y+.3, .75, 1.3, FADE[1])
        else: tub(X0, X1, a, b, .3, RIM, TILE, .2); [box(X0-.02, X1+.02, a-.02, b+.02, z, z+.025, CONC) for z in (.55, .85, 1.15, 1.45)]; [box(X1, X1+.015, a+.25*q-.012, a+.25*q+.012, .3, RIM, CONC) for q in range(1, 8)]
        contacts(a+.12, b-.12); k != UP and rack(y, RIM+.13-H, RAW if k == 3 else CU, cell=True)
    # Gas cells: closed, each of other origin, with bolted lids.
    C_ = (4.45, 7.35, 10.25)
    for k, y in enumerate(C_):
        a, b = y-1.4, y+1.4; m = (FADE[1], TAR, FADE[2])[k]; box(4.85, 6.8, a+.15, b-.15, .25, .5, OLDB); box(4.78, 6.85, a, b, .5, 2.0, m); [box(4.75, 6.88, q-.05, q+.05, .5, 2.0, RUST) for q in (a+.05, y, b-.05)]; box(4.72, 6.9, a-.04, b+.04, 2.0, 2.12, (FADE[0], FADE[3], FADE[7])[k]); box(4.95, 6.7, a+.2, b-.2, 2.12, 2.2, (FADE[4], FADE[0], FADE[5])[k])
        [box(4.7, 6.92, a+q, a+q+.09, 2.12, 2.24, RUST) for q in (.25, .95, 1.76, 2.46)]; [box(4.95+u, 5.55+u, y+v-.28, y+v+.28, 2.2, 2.225, FADE[(k*2+i+1) % 8]) for i, (u, v) in enumerate(((1.1, -.15), (0., .25)))]; [box(4.9+.32*i, 4.96+.32*i, a-.045, a-.01, .6, 1.95, RUST) for i in range(6)]; box(5.2, 6.2, a-.03, a, .8, 1.5, FADE[(4, 1, 6)[k]])
        k != 1 and box(6.85, 6.89, a+.3, y-.2, .8, 1.6, FADE[(4, 0, 7)[k]]); [(box(6.55, 7.27 if x < 7.5 else 7.66, q-.05, q+.05, BZ-.1, BZ, CU), box(6.55, 6.65, q-.05, q+.05, 2.18, BZ, CU)) for x, q in ((7.2, y-.75), (7.6, y+.75))]
        tube([(7.25, y-.3, 1.2), (6.83, y-.3, 1.2)], .06, RUST); tube([(7.5, y+.1, .6), (7.5, y+.1, .5)], .05, RUST); tube([(7.5, y+.3, .62), (6.83, y+.3, .62)], .06, RUST)
    headers(3.7, .17, FADE[5], C_, 2.18)
    # Two old boilers wash each gas, one after the other: washing pot and drip pot.
    for x, m1, m2 in ((3., FADE[0], FADE[2]), (1., FADE[4], FADE[1])):
        for y, m in ((13.9, m1), (15.95, m2)): upright((x, y), .72, .95, 2.75, m, 4, .25, .4); [ring((x, y), .7, .78, z, RUST, .08) for z in (1.15, 2.6)]; tube([(x, y, 3.0), (x, y, 3.12)], .3, RUST)
        pipe([(x, 14.6, 2.3), (x, 15.25, 2.3)], .15, RUST); pipe([(x, 16.65, 2.3), (x, 17.3, 2.3), (x, 17.3, GAS), (x, 18., GAS)], .17, FADE[5], .3); relief(x-.35, 15.95, 3.0); prop(x, 17.6, GAS-.15, RUST)
    # The current: a locomotive's generator, driven by an old motor; three old transformers on a timber stand; a mast for the cables.
    z = 1.45; box(.9, 3.05, .45, 4.45, .25, .5, OLDB); [box(x-.12, x+.12, .4, 4.5, .5, .72, WOOD) for x in (1.25, 2.65)]; tube([(1.95, 1.35, z), (1.95, 2.95, z)], .92, FADE[1]); [tube([(1.95, y-.05, z), (1.95, y+.05, z)], .97, RUST) for y in (1.35, 2.15, 2.95)]; [box(1.95+s*.55-.15, 1.95+s*.55+.15, 1.5, 2.8, .5, 1.0, RUST) for s in (-1, 1)]
    tube([(1.95, .95, z), (1.95, 1.35, z)], .52, CU); [tube([(1.95+.62*math.cos(a), .98, z+.62*math.sin(a)), (1.95+.62*math.cos(a), 1.35, z+.62*math.sin(a))], .09, DARK) for a in [math.tau*k/6 for k in range(6)]]; ring((1.95, 1.0), .01, .02, z, DARK, .01); tube([(1.95, .45, z), (1.95, 4.4, z)], .11, STEEL); box(1.7, 2.2, .5, .75, .72, z+.18, RUST); tube([(1.95, 3.0, z), (1.95, 3.3, z)], .34, RUST); tube([(1.95, 3.3, z), (1.95, 4.35, z)], .7, FADE[2]); [tube([(1.95, y-.04, z), (1.95, y+.04, z)], .74, RUST) for y in (3.35, 4.3)]; box(1.55, 2.35, 3.4, 4.25, .7, .95, RUST)
    box(2.75, 3.2, 2.05, 2.8, 1.3, 1.75, DARK); [bar([(3.0, y, 1.6), (3.0, y, BZ)]) for y in (2.25, 2.6)]
    [box(x-.12, x+.12, y-.12, y+.12, .25, 1.55, WOOD) for x in (.6, 3.2) for y in (5.2, 6.8)]; [box(.45, 3.35, y-.1, y+.1, 1.4, 1.6, WOOD) for y in (5.2, 6.8)]; boards(.4, 3.4, 5.0, 7.0, 1.7); [tube([(x+s*.12, 5.2, .5), (3.8-x-s*.12, 5.2, 1.4)], .05, WOOD) for x, s in ((.6, 1), (3.2, -1))]
    for x, m in ((.95, FADE[3]), (1.9, FADE[5]), (2.85, FADE[0])): revolve((x, 6.05), [(1.7, 0), (1.7, .42), (3.0, .42), (3.0, .46), (3.08, .46), (3.16, .1), (3.16, 0)], m, 32); [ins(x+s*.2, 6.05, 3.1, 3.45, .06) for s in (-1, 1)]; [box(x+.42*s-.03, x+.42*s+.03, 5.85, 6.25, 1.9, 2.8, RUST) for s in (-1, 1)]
    pipe([(1.95, 5.55, 1.75), (1.95, 4.85, 1.75), (1.95, 4.35, 1.75)][:2]+[(1.95, 4.85, 1.45), (1.95, 4.35, 1.45)], .06, DARK, .1); tube([(.35, 7.25, .25), (.35, 7.25, 7.45)], .13, WOOD); box(.1, 2.7, 7.18, 7.32, 6.75, 6.9, WOOD); tube([(.35, 7.25, 6.1), (1.5, 7.25, 6.75)], .05, WOOD)
    [(ins(x, 7.25, 6.9, 7.2, .07), tube([(x, 7.25, 7.12), (x+.2*(i-1), 6.45, 5.), (.95+.95*i-.2, 6.05, 3.45)], .02, DARK, .8)) for i, x in enumerate((.75, 1.6, 2.45))]
    # The switchboard: slate on a timber frame, with two big knife switches of copper.
    [box(x-.07, x+.07, 1.35, 1.49, .25, 2.05, WOOD) for x in (4.75, 6.75)]; box(4.7, 6.8, 1.38, 1.46, .75, 2.05, DARK); [(box(x-.05, x+.05, 1.2, 1.38, 1.0, 1.1, CU), box(x-.05, x+.05, 1.2, 1.38, 1.7, 1.8, CU), box(x-.03, x+.03, 1.2, 1.26, 1.0, 1.9, CU)) for x in (5.1, 5.35, 6.15, 6.4)]; [tube([(x, 1.38, 1.4), (x, 1.32, 1.4)], .14, OX) for x in (5.75,)]; [bar([(x, 1.55, 1.75), (x, 1.55, BZ), (x, y, BZ)], .2, 2) for x, y in ((5.25, 2.15), (6.3, 2.5))]; [tube([(x, y, .25), (x, y, 1.1)], .28, m) for x, y, m in ((3.85, 1.55, FADE[1]), (7.25, .65, FADE[4]), (7.3, 1.3, FADE[6]))]
    # Feed vat of staves on a brick foot, a pump, the pipe over the aisle.
    revolve((1.9, 9.), [(.25, 1.5), (.7, 1.5), (.7, 0)], OLDB, 32, False); vat((1.9, 9.), 1.42, .7, 3.0, STAVE, 5); pipe([(0, 9., LIQ), (.55, 9., LIQ)], .16, RUST); (lambda q: steps(q.x, q.y, .25, 3.1, (math.cos(-.663), math.sin(-.663)), WOOD))(at((1.9, 9.), 1.55, -.663, 0)); pipe([(1.9, 10.4, LIQ), (1.9, 10.75, LIQ)], .13, RUST); inline(1.9, 11.05, FADE[3]); pipe([(1.9, 11.35, LIQ), (1.9, FY, LIQ), (3.1, FY, LIQ), (3.1, FY, 2.6), (4.9, FY, 2.6), (4.9, FY, 1.2), (7.25, FY, 1.2)], .11, RUST, .3); [tube([(x, y, .25), (x, y, 1.1)], .28, m) for x, y, m in ((.75, 11.0, FADE[2]), (.75, 11.75, FADE[7]))]
    # Liquor tank: old riveted plate.
    c = (5.9, 15.3); revolve(c, [(.25, 1.25), (1.3, 1.25), (1.3, 1.21), (2.35, 1.21), (2.35, 0)], FADE[3], 56); revolve(c, [(1.32, 1.22), (2.33, 1.225)], FADE[0], 56); [ring(c, 1.2, 1.31, z, RUST, .1) for z in (.3, 1.27, 2.27)]; revolve(c, [(2.35, 1.3), (2.42, 1.3), (2.75, .2), (2.75, 0)], PLANK, 14, False); out()
    # Copper yard under the hoist: raw plates in a timber stand, finished sheets in stacks.
    boards(7.85, 11.35, 13.45, 17.5, .42); [box(x-.08, x+.08, y-.08, y+.08, .25, RIM, WOOD) for x in (8.0, 10.5) for y in (13.6, 15.4)]; [box(7.9, 10.6, y-.07, y+.07, RIM-.05, RIM+.1, WOOD) for y in (13.6, 15.4)]; rack(14.5, RIM+.13-H, RAW)
    [box(8.0+.02*(i % 2), 9.35+.02*(i % 3), 15.75, 17.1, .5+.075*i, .55+.075*i, RAW) for i in range(9)]; [box(9.65+.02*(i % 2), 11.0+.02*(i % 3), 15.75, 17.1, .5+.05*i, .53+.05*i, CU) for i in range(17)]; [box(x, x+.12, 15.7, 17.15, .42, .5, WOOD) for x in (8.2, 9.0, 9.85, 10.7)]; [tube([(11.0, y, .42), (11.0, y, 1.25)], .28, m) for y, m in ((13.95, FADE[2]), (14.95, FADE[5]))]
    # Rinsing stand at the south end: finished plates drip off over a zinc trough.
    tub(X0, X1, .8, 2.7, .45, .85, ZINC, .05, BLUE, .1); [box(x, x+.2, .9, 2.6, .25, .45, WOOD) for x in (8.2, 10.1)]; [box(x-.07, x+.07, y-.07, y+.07, .25, RIM, WOOD) for x in (X0-.08, X1+.0) for y in (.9, 2.58)]; [box(X0-.15, X1+.07, y-.07, y+.07, RIM-.05, RIM+.1, WOOD) for y in (.9, 2.58)]; rack(1.74, RIM+.13-H, STAIN)
    # The runway: two rows of old timbers, railway rail on top; the bridge of two more rails on wagon wheels.
    R_ = RAIL
    for x in (XW, XE):
        [box(x-.13, x+.13, y-.13, y+.13, .25, R_-.4, WOOD) for y in POSTS]; box(x-.13, x+.13, .5, 17.8, R_-.4, R_-.14, WOOD); box(x-.035, x+.035, .5, 17.8, R_-.14, R_, RUST); [tube([(x, y, R_-1.35), (x, y+s*.88, R_-.4)], .08, WOOD) for y in POSTS for s in (-1, 1) if .5 < y+s*.88 < 17.8]; [box(x-.17, x+.17, y-.17, y+.17, .25, .5, RUST) for y in POSTS]
        [box(x-.1, x+.1, q0, q1, R_, R_+.25, RUST) for q0, q1 in ((.5, .62), (17.68, 17.8))]
    y = CY[UP]; z = HANG; x = (X0+X1)/2; [(box(q-.16, q+.16, y-1.0, y+1.0, R_+.2, R_+.46, WOOD), [tube([(q-.07, y+s*.72, R_+.24), (q+.07, y+s*.72, R_+.24)], .24, DARK) for s in (-1, 1)]) for q in (XW, XE)]
    for s in (-1, 1): q = y+s*.45; box(XW-.25, XE+.25, q-.09, q+.09, R_+.46, R_+.74, WOOD); box(XW-.2, XE+.2, q-.035, q+.035, R_+.74, R_+.84, RUST); [box(a-.05, a+.05, q-.05, q+.05, R_-.12, R_+.46, RUST) for a in (6.6, 8.)]; tube([(XW, q, R_+.5), (6.6, q, R_-.1), (8., q, R_-.1), (XE, q, R_+.5)], .025, RUST, .05)
    t = R_+.84; box(x-.5, x+.5, y-.66, y+.66, t+.06, t+.18, WOOD); [tube([(x+a, y+s*.45-.05, t+.08), (x+a, y+s*.45+.05, t+.08)], .12, DARK) for a in (-.36, .36) for s in (-1, 1)]; [box(x+a-.04, x+a+.04, y-.22, y+.22, t+.18, t+.5, RUST) for a in (-.34, .34)]; tube([(x-.38, y, t+.5), (x+.38, y, t+.5)], .25, FADE[4]); motor_h((x+.42, y, t+.5), .23, .5, FADE[6]); box(x+.4, x+.46, y-.3, y+.3, t+.18, t+.82, RUST); box(XE-.3, XE+.06, y+.6, y+.98, R_+.46, R_+.52, RUST); motor_h((XE-.3, y+.79, R_+.68), .15, .4, FADE[2]); box(XE+.02, XE+.14, y+.64, y+.94, R_+.3, R_+.84, RUST); cable(y, R_); [tube([(x+a, y, t+.4), (x+a, y, HANG+H+1.0)], .025, DARK) for a in (-.08, .08)]; box(x-.15, x+.15, y-.1, y+.1, HANG+H+.8, HANG+H+1.08, DARK)
    hoisted(y, z, x, HANG+H+.85, WOOD, RUST); steps(4.28, 7.95, .25, RAIL, (-1, 0), WOOD)
    return dict(load=(10.4, y-.6, HANG+.6), crane=(6., y-.5, RAIL+.6), bars=(5.6, 2.25, 2.55), power=(1.6, .9, 1.9), gas=(5.4, 5.6, 2.2), pots=(3., 13.6, 3.1), wash=(9.4, 1.2, 1.5), yard=(10.4, 15.8, 1.3))


def hoisted(y, z, x, zt, beam, clamp):
    """The raised rack under its spreader, and the drops that fall back into the cell."""
    rack(y, z, STAIN); t = z+H; [box(X0+.12, X1-.12, y+s*(W/2+.12)-.035, y+s*(W/2+.12)+.035, t-.12, t-.03, clamp) for s in (-1, 1)]; box(X0+.05, X1-.05, y-.09, y+.09, t+.25, t+.42, beam); [box(q-.05, q+.05, y-W/2-.17, y+W/2+.17, t+.27, t+.37, clamp) for q in (X0+.3, x, X1-.3)]; [box(q-.03, q+.03, y+s*(W/2+.14)-.025, y+s*(W/2+.14)+.025, t-.12, t+.3, clamp) for q in (X0+.3, x, X1-.3) for s in (-1, 1)]
    G < 3 and [tube([(x+a, y, t+.4), (x, y, zt)], .02, DARK) for a in (-.85, .85)]; drips(y, z)
def washers(top, m, trim, dry):
    """Two upright washers, one for each gas; at G3 a drying column stands behind each."""
    for x in (1., 3.): revolve((x, 13.9), [(.25, .74), (.4, .74), (.5, .68), (top, .68)]+dome(top, .68, .5, .2)[1:], m, 48); [ring((x, 13.9), .66, .74, z, DARK if G == 2 else BRUSH, .09) for z in (2.4, top-1.2)]; [tube([(x-.68*s, 13.9, z_) for s in (1, 1.1)], .2, STEEL) for z_ in ()]
def deck_(x0, x1, y0, y1, z, holes, gate):
    box(x0, x1, y0, y1, z-.1, z, GRATE); [ring(h, .7, .78, z, DARK, .12) for h in holes]; g = gate; fence([(g-.32, y0+.05), (x0+.05, y0+.05), (x0+.05, y1-.05), (x1-.05, y1-.05), (x1-.05, y0+.05), (g+.32, y0+.05)], z, YEL if G == 2 else STEEL)
def cooler(m, z=3.3):
    [box(x-.07, x+.07, y-.07, y+.07, .25, z, FR if G == 2 else DARK) for x in (4.82, 6.98) for y in (14.42, 16.4)]; [box(4.75, 7.05, y-.08, y+.08, z-.15, z, FR if G == 2 else DARK) for y in (14.42, 16.4)]; loft(*((4.72, 7.08, 14.35, 16.5, .12) if G == 2 else (4.6, 7.1, 14.2, 16.64, .3)), [(z, 0), (z+.85, 0)]+([(z+1.05, .15)] if G == 3 else []), m); [box(*((4.7, 7.1, 14.33, 16.52) if G == 2 else (4.58, 7.12, 14.45, 16.4)), z+.18+.16*k, z+.22+.16*k, DARK) for k in range(3)]; t = z+(.85 if G == 2 else 1.05); [fan(x, y, t, .43 if G == 2 else .48, m if G == 2 else INOX, .28) for x in (5.36, 6.4) for y in (14.91, 15.94)]; steps(*((7.21, 15.95) if G == 2 else (7.17, 16.2)), .25, t+.2, (1, 0), YEL)
def spray(z):
    """Fresh washing liquid for both washers, lifted by the feed pump; two drains, each with its own bend full of water and its own entry into the liquor tank."""
    pipe([(2.36, FY, 3.0), (2.36, FY, z), (2., FY, z), (2., 13.9, z)], .06, INOX, .15, (0, 0)); tube([(1.65, 13.9, z), (2.35, 13.9, z)], .06, INOX); G == 3 and [box(1.97, 2.03, y-.04, y+.04, z, 11.12, BRUSH) for y in (13.0, 13.7)]
    pipe([(3.64, 13.9, 1.3), (4.28, 13.9, 1.3), (4.28, 13.9, .42), (4.28, 14.3, .42), (4.28, 14.3, .95), (4.28, 15.1, .95), (4.72, 15.1, .95)], .07, INOX, .14, (0, 1)); pipe([(1.64, 13.9, 1.3), (2., 13.9, 1.3), (2., 13.9, .42), (2., 14.76, .42), (4.46, 14.76, .42), (4.46, 14.76, .95), (4.84, 14.76, .95)], .07, INOX, .12, (0, 1))


def g2():
    """Clean concrete and enamel, painted steel."""
    mainbars(); feedline(2.9, LAG); walkway(1.05); CELL = mat("cell concrete", "b3b2aa", .8); LID = mat("white lid", "dcdcd6", .32, .05)
    for k, y in enumerate(CY): a, b = y-PITCH/2+.03, y+PITCH/2-.03; box(X0+.15, X1-.15, a+.12, b-.12, .25, .5, CONC); tub(X0, X1, a, b, .5, RIM, CELL, .1); [box(*q, RIM-.12, RIM, OX) for q in ((X0-.03, X0+.12, a, b), (X1-.12, X1+.03, a, b), (X0, X1, a, a+.12), (X0, X1, b-.12, b))]; contacts(a+.1, b-.1); k != UP and rack(y, RIM+.13-H, CU if k < 4 else RAW, cell=True)
    C_ = [Y0+(k+.5)*1.76 for k in range(5)]
    for y in C_:
        a, b = y-.83, y+.83; box(4.9, 6.75, a+.1, b-.1, .25, .5, CONC); box(4.78, 6.85, a, b, .5, 1.85, CELL); box(4.74, 6.89, a-.03, b+.03, 1.85, 2.0, FR); loft(4.82, 6.81, a+.04, b-.04, .2, [(2.0, 0), (2.4, 0), (2.62, .28)], LID); [tube([(x, y+s*.72, 2.0), (x, y+s*.72, 2.1)], .05, STEEL) for x in (4.95, 5.4, 5.85, 6.3, 6.7) for s in (-1, 1)][:0]
        [(box(6.7, 7.27 if x < 7.5 else 7.66, q-.05, q+.05, BZ-.1, BZ, CU)) for x, q in ((7.2, y-.45), (7.6, y+.45))]; tube([(7.25, y-.2, 1.2), (6.83, y-.2, 1.2)], .06, LAG); tube([(7.5, y+.2, .62), (6.83, y+.2, .62)], .06, LAG)
    headers(3.95, .2, LAG, C_, 2.55)
    # Transformer with cooling fins, rectifier cabinets, a closed duct between them, a steel mast for the cables.
    box(.35, 3.45, .45, 3.3, .25, .42, CONC); box(.45, 3.4, .55, 3.2, .42, 3.05, OX); [box(x-.012, x+.012, .53, .56, .6, 2.9, DARK) for x in (1.18, 1.92, 2.66)]; [box(x, x+.4, .53, .56, 2.35, 2.75, DARK) for x in (.6, 1.34, 2.08, 2.82)]; [tube([(x, .5, 1.7), (x, .5, 1.95)], .025, STEEL) for x in (1.08, 1.82, 2.56, 3.28)]; box(.4, 3.45, .5, 3.25, 3.05, 3.15, FR); loft(.75, 3.1, .95, 2.75, .12, [(3.15, 0), (3.5, 0), (3.6, .1)], OX); box(.73, 3.12, .93, 2.77, 3.24, 3.4, DARK); [fan(x_, 1.85, 3.6, .42, OX, .22) for x_ in (1.4, 2.45)]; box(3.36, 3.46, 2.0, 2.85, BZ-.1, BZ+.4, DARK)
    box(3.38, 3.43, 1.4, 1.85, .8, 1.7, DARK); steps(3.53, .95, .25, 3.2, (1, 0)); box(1.4, 2.45, 3.15, 4.25, 1.5, 2.35, LAG); box(.4, 3.4, 4.0, 7.05, .25, .45, CONC); box(1.15, 2.65, 4.2, 6.85, .45, 2.75, FR); box(1.05, 2.75, 4.1, 6.95, 2.75, 2.85, FR); [box(x0, x0+.62, 4.35+.2*k, 4.4+.2*k, .75, 2.55, LAG) for x0 in (.48, 2.7) for k in range(12)]; [box(x0+.05, x0+.57, 4.3, 6.65, z, z+.12, FR) for x0 in (.48, 2.7) for z in (.72, 2.45)]
    drum((.95, 4.35, 3.35), (.95, 6.7, 3.35), .3, LAG, ()); [box(.85, 1.05, y-.05, y+.05, 2.8, 3.2, FR) for y in (4.9, 6.2)]; [box(1.0, 1.4, y-.05, y+.05, 2.8, 2.9, FR) for y in (4.9, 6.2)]; [ins(2.1, y, 2.85, 3.85, .13) for y in (4.75, 5.5, 6.25)]; box(.28, .48, 6.98, 7.18, .25, 7.2, FR); box(.24, 2.9, 7.0, 7.16, 6.35, 6.5, FR); tube([(.4, 7.08, 5.6), (1.3, 7.08, 6.4)], .05, FR); [(ins(x, 7.08, 6.5, 6.85, .08), tube([(x, 7.08, 6.8), (2.1, 4.75+.75*i, 3.85)], .022, DARK)) for i, x in enumerate((1.0, 1.8, 2.6))]
    # Switch cabinets in front of the gas cells.
    box(4.65, 6.75, .75, 1.6, .25, .4, CONC); box(4.7, 6.7, .8, 1.55, .4, 2.0, OX); [box(x-.01, x+.01, .78, .81, .5, 1.95, DARK) for x in (5.37, 6.03)]; [box(x, x+.35, .775, .81, 1.45, 1.8, DARK) for x in (4.85, 5.52, 6.18)]; box(4.66, 6.74, .76, 1.59, 2.0, 2.08, FR); [bar([(x, 1.4, 2.05), (x, 1.4, BZ), (x, y, BZ)], .2, 2) for x, y in ((5.1, 2.15), (6.0, 2.5))]
    # Brine tank, pump, two filters; liquor tank under the air cooler.
    t = (1.9, 9.); revolve(t, [(.25, 1.47), (.5, 1.47), (.55, 1.42), (3.9, 1.42)]+dome(3.9, 1.42, .32)[1:], SMOOTH, 64); [ring(t, 1.4, 1.49, z, DARK, .1) for z in (1.4, 3.4)]; rail(t, 1.3, 4.0, 0, math.tau); climb(t, 1.55, -38, .25, 4.9); relief(1.5, 9.4, 4.3); pipe([(0, 9., LIQ), (.55, 9., LIQ)], .16, LAG); pipe([(1.9, 10.35, LIQ), (1.9, 10.7, LIQ)], .13, LAG); inline(1.9, 11.0, BRUSH); pipe([(1.9, 11.35, LIQ), (1.9, FY-.4, LIQ)], .1, LAG); pipe([(1.9, 11.39, LIQ), (.85, 11.39, LIQ), (.85, FY-.4, LIQ)], .1, LAG, .15, (0, 1))
    for x in (.85, 1.9): upright((x, FY), .42, .75, 2.35, OX, 4); band((x, FY), .42, 1.5, .1, DARK); tube([(x, FY, 2.5), (x, FY, 3.0)], .1, LAG); relief(x-.2, FY-.18, 2.45)
    pipe([(.85, FY, 3.0), (4.9, FY, 3.0), (4.9, FY, 1.2), (7.25, FY, 1.2)], .11, LAG, .3); c = (5.9, 15.3); revolve(c, [(.25, 1.25), (2.3, 1.25)]+dome(2.3, 1.25, .28)[1:], OX, 64); [ring(c, 1.24, 1.32, z, DARK, .1) for z in (.6, 1.9)]; relief(6.4, 15.0, 2.55); cooler(OX); out()
    # Gas washers, drip pots and blowers.
    washers(9.3, INOX, None, False); [ring((x, 13.9), .67, .73, 8.0, OX, .5) for x in (1., 3.)]; deck_(.22, 3.8, 12.84, 14.8, 6.6, ((1., 13.9), (3., 13.9)), 2.95); steps(2.95, 12.76, .25, 6.6, (0, -1)); spray(8.75); [arm((2.36, 12.84, 6.5), (2.36, FY, 6.5), FR)]; [box(x-.06, x+.06, 14.42, 14.54, .25, 6.5, FR) for x in (.3, 3.72)]; [box(x-.06, x+.06, 13.34, 13.46, .25, 6.5, FR) for x in (.3, 3.72)]
    for x in (1., 3.):
        pipe([(x, 13.9, 9.55), (x, 13.9, 10.2), (x, 15.4, 10.2), (x, 15.4, 2.75)], .2, INOX, .4); [arm((x, 14.55, z), (x, 15.4, z), FR) for z in (4.4, 8.6)]; arm((x, 14.8, 6.5), (x, 15.4, 6.5), FR); upright((x, 15.4), .5, .85, 2.35, OX, 4); relief(x-.3, 15.15, 2.5); pipe([(x+.44, 15.4, 1.75), (x+.62, 15.4, 1.75), (x+.62, 16.65, 1.75), (x+.62, 16.65, .97), (x+.3, 16.65, .97)], .14, INOX, .17, (0, 1)); tube([(x+.3, 16.65, .97), (x+.36, 16.65, .97)], .3, STEEL); tube([(x-.28, 16.65, .97), (x+.28, 16.65, .97)], .55, OX); tube([(x-.32, 16.65, .97), (x-.28, 16.65, .97)], .6, FR); tube([(x+.28, 16.65, .97), (x+.32, 16.65, .97)], .6, FR); box(x-.75, x+.4, 16.3, 17.0, .25, .45, CONC); tube([(x-.75, 16.65, .97), (x-.32, 16.65, .97)], .26, TEAL); box(x-.7, x-.4, 16.5, 16.8, .45, .75, FR); pipe([(x, 17.15, GAS), (x, 18., GAS)], .19, INOX)
    # Plate store: two steel stands with hanging plates under the crane, a roller table with strapped sheets.
    for y, m in ((14.3, RAW), (15.75, RAW)): [box(x-.06, x+.06, y+s*.62-.06, y+s*.62+.06, .25, RIM, FR) for x in (7.98, 10.52) for s in (-1, 1)]; [box(7.92, 10.58, y+s*.62-.05, y+s*.62+.05, RIM-.02, RIM+.1, FR) for s in (-1, 1)]; [box(q-.05, q+.05, y-.6, y+.6, .45, .55, FR) for q in (7.98, 10.52)]; rack(y, RIM+.13-H, m)
    [box(7.95, 11.3, y-.05, y+.05, .55, .7, FR) for y in (16.7, 17.6)]; [box(x-.05, x+.05, y-.05, y+.05, .25, .55, FR) for x in (8.05, 9.6, 11.2) for y in (16.7, 17.6)]; [tube([(8.05+.21*k, 16.72, .7), (8.05+.21*k, 17.58, .7)], .06, STEEL) for k in range(16)]; [(box(x, x+1.0, 16.75, 17.55, .77, 1.5, CU), [box(x+q, x+q+.05, 16.73, 17.57, .76, 1.51, DARK) for q in (.2, .72)]) for x in (8.15, 9.3)]; [tube([(11.05, y, .25), (11.05, y, 1.15)], .28, m) for y, m in ((14.1, OX), (14.8, OX), (15.5, OX))]
    # Washing machine at the south end: a steel box, open on top, where sprays rinse a rack.
    tub(X0, X1, .96, 2.51, .45, RIM-.05, INOX, .06, BLUE, 1.0); box(X0+.1, X1-.1, 1.06, 2.41, .25, .45, FR); [box(X0-.02, X1+.02, .47, 2.08, z, z+.08, FR) for z in ()]; [tube([(X0+.1, y, RIM), (X1-.1, y, RIM)], .05, INOX) for y in (1.02, 2.45)]; box(8.4, 10.1, .93, .96, .9, 1.6, PANE); [box(X0-.03, X1+.03, y, y+.06, RIM-.12, RIM+.0, FR) for y in (.93, 2.49)]; rack(1.74, RIM+.13-H, STAIN); [tube([(X1+.02, y, .8), (X1+.02, y, 1.3)], .05, INOX) for y in ()]
    # The crane: steel columns and runway beams, a double box girder, an electric hoist.
    for x in (XW, XE): [(box(x-.1, x+.1, y-.12, y+.12, .25, 5.12+DZ, FR), box(x-.18, x+.18, y-.2, y+.2, .25, .32, FR)) for y in POSTS]; box(x-.1, x+.1, .5, 17.8, 5.12+DZ, 5.5+DZ, FR); box(x-.035, x+.035, .5, 17.8, 5.5+DZ, RAIL, STEEL); [tube([(x, y+s*.1, 4.3+DZ), (x, y+s*.75, 5.12+DZ)], .05, FR) for y in POSTS for s in (-1, 1) if .5 < y+s*.75 < 17.8]; [box(x-.12, x+.12, q0, q1, 5.6+DZ, 5.9+DZ, DARK) for q0, q1 in ((.5, .62), (17.68, 17.8))]
    y = CY[UP]; x = 9.25; z = HANG; [box(q-.16, q+.16, y-1.05, y+1.05, 5.68+DZ, 5.98+DZ, DARK) for q in (XW, XE)]; [tube([(q-.07, y+s*.75, 5.76+DZ), (q+.07, y+s*.75, 5.76+DZ)], .16, STEEL) for q in (XW, XE) for s in (-1, 1)]; [loft(XW-.2, XE+.2, y+s*.52-.17, y+s*.52+.17, .03, [(5.98+DZ, 0), (6.55+DZ, 0)], OX) for s in (-1, 1)]; box(x-.55, x+.55, y-.75, y+.75, 6.6+DZ, 6.78+DZ, DARK); tube([(x-.35, y, 7.0+DZ), (x+.2, y, 7.0+DZ)], .27, STEEL); tube([(x+.2, y, 7.0+DZ), (x+.62, y, 7.0+DZ)], .22, TEAL); box(x-.5, x-.35, y-.25, y+.25, 6.7+DZ, 7.2+DZ, DARK); [tube([(x+a, y+b, 6.9+DZ), (x+a, y+b, z+H+1.05)], .015, DARK) for a in (-.1, .1) for b in (-.07, .07)]; box(x-.16, x+.16, y-.12, y+.12, z+H+.75, z+H+1.1, YEL); fence([(XW-.1, y+.72), (XE+.1, y+.72)], 6.55+DZ, YEL, (.5, 1.), .03); box(XW-.1, XE+.1, y+.66, y+.95, 6.47+DZ, 6.54+DZ, GRATE)
    hoisted(y, z, x, z+H+.77, FR, STEEL); steps(4.33, 7.95, .25, 5.6+DZ, (-1, 0))
    return dict(load=(10.4, y-.4, HANG+.7), crane=(7., y-.7, RAIL+.7), bars=(5.6, 2.25, 2.55), power=(1.6, .55, 2.4), trafo=(2.1, 5.5, 3.5), gas=(5.4, 6., 2.5), pots=(3.2, 13.4, 8.2), cooler=(6.9, 14.9, 4.4), wash=(9.4, 1., 1.5))


def case(y0, y1):
    """A closed body for one rack of plates, open on top under two sliding halves."""
    x0, x1 = 7.86, 10.64; loft(x0, x1, y0, y1, .12, [(.25, 0), (RIM+.06, 0)], SMOOTH); loft(x0-.02, x1+.02, y0-.02, y1+.02, .12, [(.95, 0), (1.55, 0)], PANE); loft(x0-.015, x1+.015, y0-.015, y1+.015, .12, [(.25, 0), (.6, 0)], BRUSH)
    m = max(.05, (y1-y0-1.45)/2); box(x0+.065, x1-.065, y0+m, y1-m, RIM+.02, RIM+.075, DARK); [box(x0, x1, y-.03, y+.03, RIM+.06, RIM+.2, BRUSH) for y in (y0+.04, y1-.04)]; [loft(q, q+1.3, y0+.09, y1-.09, .1, [(RIM+.2, 0), (RIM+.26, 0), (RIM+.34, .1)], n) for q, n in ((x0+.08, SMOOTH), (x0+1.4, INOX))]


def g3():
    """Pale bevelled bodies, stainless edges, glass; no driver."""
    mainbars(); feedline(3.3, INOX); walkway(1.05); NAR = [y for y in CY]
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.03, y+PITCH/2-.03; tub(X0, X1, a, b, .3, RIM, SMOOTH, .1, BLUE, .15); box(X0-.02, X1+.02, a-.01, b+.01, .25, .6, BRUSH); box(X1, X1+.03, a+.2, b-.2, .9, 1.55, PANE); contacts(a+.08, b-.08)
        if k != UP: rack(y, RIM+.13-H, CU, cell=True); [loft(q, q+1.28, a+.2, b-.2, .1, [(RIM+.2, 0), (RIM+.26, 0), (RIM+.34, .1)], INOX if k % 2 else SMOOTH) for q in (X0+.04, X0+1.38)] if k in (0, 4, 5) else None
    # Gas cells: three filter-press stacks, each a pack of thin plates between two heavy end plates, drawn together by long rods; a separator drum over each side.
    C_ = (4.4, 7.35, 10.3)
    for y in C_:
        a, b = y-1.36, y+1.36; box(4.9, 6.75, a+.05, b-.05, .25, .6, DARK); [box(4.78, 6.85, q0, q1, .55, 3.35, BRUSH) for q0, q1 in ((a, a+.2), (b-.2, b))]; [box(4.88, 6.75, a+.24+.102*k, a+.24+.102*k+.07, .65, 3.2, SMOOTH if k % 2 else INOX) for k in range(22)]; [tube([(x, a-.07, z), (x, b+.07, z)], .05, STEEL) for x in (4.84, 6.79) for z in (.9, 1.6, 2.4, 3.1)]
        [(box(6.72, 7.27 if x < 7.5 else 7.66, q-.06, q+.06, BZ-.1, BZ, CU)) for x, q in ((7.2, a+.1), (7.6, b-.1))]; tube([(7.25, y-.2, 1.2), (6.7, y-.2, 1.2)], .06, INOX); tube([(7.5, y+.2, .72), (6.7, y+.2, .72)], .06, INOX)
    [drum((x, 3.3, z), (x, 11.5, z), .3, INOX, ()) for x, z in ((5.3, 4.05), (6.4, 4.55))]; headers(4.05, .2, INOX, C_, 3.2)
    # Rectifier house: one long body with cooling fins, the bars come out of its east side.
    loft(.3, 3.42, .4, 7.05, .35, [(.25, 0), (3.7, 0), (4.35, .5)], SMOOTH); loft(.27, 3.45, .37, 7.08, .35, [(.25, 0), (.75, 0)], DARK); loft(.27, 3.45, .37, 7.08, .35, [(1.5, 0), (2.15, 0)], PANE); box(3.4, 3.5, 2.0, 2.85, BZ-.12, BZ+.42, DARK); [box(.24, .32, 3.4+.17*k, 3.46+.17*k, 2.4, 3.55, BRUSH) for k in range(18)]; [fan(1.86, y, 4.35, .52, INOX, .3) for y in (1.6, 2.95)]; box(.95, 2.8, 4.0, 6.5, 4.33, 4.5, BRUSH); [ins(x, 5.9, 4.5, 5.4, .13) for x in (1.2, 1.87, 2.54)]; loft(1.0, 2.75, 4.15, 5.3, .15, [(4.5, 0), (4.95, 0), (5.1, .15)], DARK); steps(3.56, 5.4, .25, 4.4, (1, 0))
    box(.28, .48, 7.2, 7.4, .25, 7.2, STEEL); box(.24, 2.9, 7.22, 7.38, 6.35, 6.5, STEEL); tube([(.4, 7.3, 5.6), (1.3, 7.3, 6.4)], .05, STEEL); [(ins(x, 7.3, 6.5, 6.85, .08), tube([(x, 7.3, 6.8), (q, 5.9, 5.4)], .022, DARK)) for x, q in ((1.0, 1.2), (1.8, 1.87), (2.6, 2.54))]
    loft(4.62, 6.85, .7, 1.65, .2, [(.25, 0), (1.75, 0), (2.05, .2)], SMOOTH); loft(4.6, 6.87, .68, 1.67, .2, [(.9, 0), (1.35, 0)], PANE); [bar([(x, 1.35, 2.0), (x, 1.35, BZ), (x, y, BZ)], .2, 2) for x, y in ((5.1, 2.15), (6.2, 2.5))]
    # Brine tank, filter house, liquor tank under its cooler.
    t = (1.9, 9.); octo(t, [(.25, 1.45), (4.4, 1.45), (5.0, .95), (5.0, 0)], SMOOTH); octo(t, [(.25, 1.48), (.8, 1.48)], BRUSH); octo(t, [(3.3, 1.48), (3.8, 1.48)], DARK); relief(1.6, 9.3, 5.0); pipe([(0, 9., LIQ), (.45, 9., LIQ)], .16, INOX); climb(t, 1.55, -45, .25, 5.1); pipe([(1.9, 10.45, LIQ), (1.9, 10.75, LIQ)], .13, INOX)
    loft(.35, 2.5, 10.72, 12.4, .25, [(.25, 0), (2.5, 0), (2.85, .25)], SMOOTH); loft(.32, 2.53, 10.69, 12.43, .25, [(1.3, 0), (1.85, 0)], PANE); motor_((1.0, 11.4, 2.83), .22, .6, BRUSH); steps(2.6, 11.2, .25, 2.9, (1, 0)); pipe([(1.9, FY, 2.83), (1.9, FY, 3.3), (4.9, FY, 3.3), (4.9, FY, 1.2), (7.25, FY, 1.2)], .11, INOX, .3)
    c = (5.9, 15.3); octo(c, [(.25, 1.25), (2.5, 1.25), (2.85, .9), (2.85, 0)], SMOOTH); octo(c, [(1.1, 1.27), (1.5, 1.27)], DARK); relief(6.3, 15.1, 2.8); cooler(SMOOTH, 3.35); out()
    # Four columns: a washer and a drying column for each gas.
    washers(12.0, INOX, None, True)
    for x in (1., 3.):
        c = (x, 15.6); revolve(c, [(.25, .74), (.4, .74), (.5, .68), (12.0, .68)]+dome(12.0, .68, .5, .2)[1:], SMOOTH, 48); [ring(c, .66, .74, z, BRUSH, .09) for z in (2.4, 10.8)]; [ring((x, 13.9), .67, .72, z, SMOOTH, .7) for z in (9.4,)]; pipe([(x, 13.9, 12.3), (x, 13.9, 13.0), (x, 15.6, 13.0), (x, 15.6, 12.3)], .2, INOX, .4); pipe([(x, 16.2, GAS), (x, 18., GAS)], .19, INOX, None, (1, 1)); relief(x-.35, 15.6, 12.25); relief(x-.35, 13.9, 12.25)
    for z in (6.6, 11.2): deck_(.22, 3.8, 12.84, 16.45, z, [(x, y) for x in (1., 3.) for y in (13.9, 15.6)], 2.95)
    [box(x-.06, x+.06, y-.06, y+.06, .25, 11.1, BRUSH) for x in (.3, 3.72) for y in (13.4, 16.37)]; steps(2.95, 12.76, .25, 11.2, (0, -1)); spray(10.98); arm((2.36, 12.84, 6.5), (2.36, FY, 6.5), BRUSH)
    # Hot cell: closed, with its own hood, three electrode heads, the feed from the west in a closed screw, a covered channel for the metal.
    steps(7.98, 16.2, .25, 4.3, (-1, 0))
    loft(8.07, 11.3, 13.85, 17.45, .3, [(.25, 0), (3.5, 0), (4.2, .4)], SMOOTH); loft(8.04, 11.33, 13.82, 17.48, .3, [(.25, 0), (1.35, 0)], DARK); loft(8.05, 11.32, 13.83, 17.47, .3, [(2.75, 0), (3.1, 0)], BRUSH); [box(11.28, 11.4, y, y+.06, 1.5, 2.6, BRUSH) for y in [15.75+.16*k for k in range(9)]]
    tube([(11.2, 15., 2.05), (11.42, 15., 2.05)], .34, DARK); tube([(11.4, 15., 2.05), (11.45, 15., 2.05)], .2, EYE); box(11.25, 12., 14.5, 15.5, .6, 1.0, DARK); box(11.25, 12., 14.45, 15.55, 1.0, 1.2, BRUSH); box(11.4, 11.85, 14.6, 15.4, .25, .6, DARK); tube([(11.98, 15., 1.05), (12., 15., 1.05)], .01, DARK)
    for y in (14.82, 15.44, 16.06): tube([(9.25, y, 4.15), (9.25, y, 4.55)], .3, BRUSH); tube([(9.25, y, 4.55), (9.25, y, 5.35)], .15, DARK); box(9.07, 9.43, y-.18, y+.18, 4.85, 5.1, CU); box(9.43, 9.87, y-.05, y+.05, 4.9, 4.98, CU)
    tube([(0, 17., 1.55), (7.3, 17., 1.55)], .24, INOX); tube([(0, 17., 1.55), (.1, 17., 1.55)], .4, STEEL); [tube([(x-.05, 17., 1.55), (x+.05, 17., 1.55)], .33, STEEL) for x in (2.0, 5.2)]; [box(x-.05, x+.05, 16.95, 17.05, .25, 1.33, BRUSH) for x in (2., 5.2)]; loft(7.2, 7.8, 16.7, 17.3, .08, [(.25, 0), (5.25, 0), (5.4, .1)], BRUSH); tube([(7.75, 16.85, 4.8), (8.6, 16.85, 4.8)], .14, INOX); box(8.5, 9.32, 16.42, 17.02, 4.17, 4.3, BRUSH); loft(8.53, 9.29, 16.45, 16.99, .08, [(4.3, .04), (5.0, 0), (5.12, .08)], INOX)
    box(8.55, 9.45, 17.0, 17.58, 2.98, 3.96, BRUSH); pipe([(9., 17.56, 3.45), (9., 18., 3.45)], .3, INOX); pipe([(11., 0, GAS), (11., .3, GAS), (11., .3, .4), (11.86, .3, .4), (11.86, 14.25, .4), (11.86, 14.25, 1.7), (11.28, 14.25, 1.7)], .07, INOX, .12)
    # A cased plate rack at the end of the row, in line with the cells, under the crane.
    case(11.36, 12.8)
    # Plate magazine and washer at the south end.
    case(.88, 2.57)
    # The hall: five pale ribs, glass over the plate cells, a closed strip of roof with coolers over the gas cells; the crane's rails go on in the open over the hot cell.
    ZR = 11.4;
    for y in POSTS[:5]:
        w = .13; prof = [(4.2, .25), (4.45, .25), (4.45, 9.85+DZ), (4.75, 10.12+DZ), (6.6, 10.12+DZ), (11.42, 6.3+DZ), (11.42, .25), (11.72, .25), (11.72, 6.5+DZ), (6.75, ZR+.05), (4.65, ZR+.05), (4.2, ZR-.4)]; n = len(prof); mesh([(a, y+s*w, b) for s in (-1, 1) for a, b in prof], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], FR)
    S = lambda q, o=0.: (11.6+(6.75-11.6)*q, 6.5+DZ+(10.24-6.5)*q+o); bar_ = lambda p, q, t=.035: tube([p, q], t, DARK)
    for y0, y1 in zip(POSTS[:4], POSTS[1:5]):
        a, b = y0+.13, y1-.13; box(4.6, 6.7, a, b, 10.2+DZ, 10.36+DZ, SMOOTH); box(4.25, 4.4, a, b, 6.3+DZ, 9.9+DZ, SMOOTH); box(4.23, 4.42, a+.5, b-.5, 7.4+DZ, 8.6+DZ, DARK); mesh([(4.22, a, 9.9+DZ), (4.22, b, 9.9+DZ), (4.66, b, 10.36+DZ), (4.66, a, 10.36+DZ)], [(0, 1, 2, 3)], SMOOTH); box(6.6, 6.8, a, b, 10.1+DZ, 10.42+DZ, BRUSH)
        for u, v, m in ((0., .66, PANE_), (.66, 1., SKY_)): (x0, z0), (x1, z1) = S(u), S(v); mesh([(x0, a, z0), (x0, b, z0), (x1, b, z1), (x1, a, z1)], [(0, 1, 2, 3)], m)
        mesh([(11.6, a, 5.68+DZ), (11.6, b, 5.68+DZ), (11.6, b, 6.5+DZ), (11.6, a, 6.5+DZ)], [(0, 1, 2, 3)], PANE_)
        for q in (a+.02, a+(b-a)/3, a+(b-a)*2/3, b-.02): (x0, z0), (x1, z1) = S(0, .03), S(1, .03); bar_((x0, q, z0), (x1, q, z1)); bar_((11.62, q, 5.68+DZ), (11.62, q, 6.52+DZ))
        for q in (0., .33, .66, .99): x0, z0 = S(q, .03); bar_((x0, a, z0), (x0, b, z0))
    # Gables: the south one glazed above z 7, the north one only above the crane.
    TOP = lambda x: 9.85+DZ+(x-4.45)*.9 if x < 4.75 else 10.12+DZ if x < 6.6 else 10.12+DZ-(x-6.6)*3.82/4.82
    for y, z0, zm in ((.7, 7., 9.), (13.45, 8.5, 9.6)):
        X = [4.45]+[4.75, 5.68, 6.6]+[6.6+.97*k for k in range(1, 5)]+[11.42]; X = [x for x in X if TOP(x) > z0+.1]; xe = X[-1] if z0 < 7.3 else 6.6+(10.12+DZ-z0)*4.82/3.82
        X = X if X[-1] >= xe-.01 else X+[xe]
        for lo, hi, m in ((z0, zm, PANE_), (zm, 99., SKY_)):
            for u, v in zip(X, X[1:]):
                a_, b_ = max(lo, min(hi, TOP(u))), max(lo, min(hi, TOP(v)))
                if a_ > lo+.01 or b_ > lo+.01: mesh([(u, y, lo), (v, y, lo), (v, y, b_), (u, y, a_)], [(0, 1, 2, 3)], m)
        box(4.45, xe, y-.05, y+.05, z0-.09, z0, DARK); [bar_((x, y, z0), (x, y, TOP(x))) for x in X[1:-1]]; bar_((4.45, y, zm), (6.6+(10.12+DZ-zm)*4.82/3.82, y, zm))
    [loft(4.75, 6.45, y-.98, y+.98, .2, [(10.36+DZ, 0), (10.75+DZ, 0), (10.9+DZ, .15)], INOX) for y in (5.65, 8.95)]; [fan(5.6, y+s*.42, 10.9+DZ, .37, INOX, .2) for y in (5.65, 8.95) for s in (-1, 1)]
    steps(4.12, 7.8, .25, 10.35+DZ, (-1, 0))
    for x, s in ((4.62, 1), (11.24, -1)): box(x-.09, x+.09 if s > 0 else 11.78, .5, 17.8, 5.35+DZ, 5.68+DZ, FR); box(x-.035, x+.035, .5, 17.8, 5.68+DZ, RAIL, STEEL); [box(min(x, x-s*.2), max(x, x-s*.2), y-.1, y+.1, 5.2+DZ, 5.5+DZ, FR) for y in POSTS[:5]]; (lambda q: box(q-.12, q+.12, 17.47, 17.73, .25, 5.35+DZ, FR))(x if s > 0 else 11.5); [box(x-.1, x+.1, *q, 5.8+DZ, 6.05+DZ, DARK) for q in ((.84, .92), (17.7, 17.8))]
    y = CY[UP]; x = 9.25; z = HANG; [box(q-.12, q+.12, y-.78, y+.78, 5.84+DZ, 6.05+DZ, DARK) for q in (4.62, 11.24)]
    pr = [(4.5, 5.95+DZ), (11.35, 5.95+DZ), (11.35, 6.05+DZ), (10.5, 6.68+DZ), (4.8, 6.68+DZ), (4.5, 6.4+DZ)]; n = len(pr); [mesh([(a, y+s*.42+t*.2, b) for t in (-1, 1) for a, b in pr], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], STEEL) for s in (-1, 1)]; [box(4.9, 10.4, y+s*.42-.215, y+s*.42+.215, 6.12+DZ, 6.42+DZ, DARK) for s in (-1, 1)]
    loft(x-.6, x+.6, y-.7, y+.7, .15, [(6.7+DZ, 0), (7.1+DZ, 0), (7.3+DZ, .15)], SMOOTH); box(x-.61, x+.61, y-.71, y+.71, 6.8+DZ, 6.92+DZ, PANE); [box(x+a-.07, x+a+.07, y-.07, y+.07, z+H+.4, 6.7+DZ, BRUSH) for a in (-.32, .32)]; [box(x+a-.1, x+a+.1, y-.1, y+.1, 5.2+DZ, 6.7+DZ, DARK) for a in (-.32, .32)]; box(x-.75, x+.75, y-.28, y+.28, z+H+.38, z+H+.55, DARK)
    hoisted(y, z, x, 5., YEL, DARK)
    return dict(load=(10.4, y-.4, HANG+.8), crane=(7.6, y-.6, RAIL+.6), bars=(5.6, 2.25, 2.55), power=(1.6, .4, 2.8), hot=(11.2, 14.2, 3.4), pots=(3.4, 15.1, 12.2), wash=(9.4, 1., 1.3), molten=(11.9, 14.6, 1.1))


box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 12, 0, 18); BIG = set(bpy.data.objects); MARKS = (g1, g2, g3)[G-1]()
exec("for c_ in bpy.data.curves"+CON.split("\nfor c_ in bpy.data.curves")[1].split("\ndef view(")[0].replace("(.58,", "(.78,"))      # what is on the plot, what stands in a climber's way (0.7 m deep), box: queries
exec("def view("+CON.split("\ndef view(")[1].split("\nonly = ")[0])
only = sys.argv[sys.argv.index("--")+3:]; FRONT, BACK_ = (.5, -.866, .727), (-.5, .866, .727)
[view(n_, eval(d_), eval(a_), float(k_), 1100, 900) for n_, a_, k_, d_ in (q.split(":")[1:] for q in only if q.startswith("near:"))]
if "plain" in only or not only: view("plain", FRONT, w=1536, h=1024, fit=True)
WHO = mat("worker", "3a3f45", .8); PERSON = WHO; import draft_shapes as ds_; ds_.PERSON = WHO; people((3.75, .55), (11.45, 1.3)); AIM_ = (6, 9, 6.6)
("front" in only or not only) and view("front", FRONT, AIM_, 27.4, 1300, 1120); ("back" in only or not only) and view("back", BACK_, AIM_, 27.4, 1300, 1120)
