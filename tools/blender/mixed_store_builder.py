"""The Mixed Storage, grades 1 and 2, each on a 10 x 6 m plot: six bays for goods of any kind under a stepped roof.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/mixed_store_builder.py -- --output assets/buildings/storage [--grade 1]

After the mockups .asset-image/concepts/steelworks-g1/mixed_storage_g1-v2.png and mixed_storage_g2-v1.png. The owner's sign for this
kind of store, 25 Dec 2026: the middle third is taller and pitched, its ridge from front to back; the outer thirds slant away from it.
Grade 1  a yard of timber posts and boards under three canvases. All by hand.
Grade 2  a steel hall with a belt and a water pipe along the back.
`Steel` is the building with empty bays. The game puts the rest in, bay by bay (scripts/mixed_store.gd), as the goods need it:
`Fit_*` is what a bay is fitted with, `Heap` loose goods, `Load_*` single things. All of these are drawn for a bay in the middle of the plot and
moved only sideways, except the loads, which stand on their own origin. Pallets come from the Palletised Storage's model.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from coolant_tank_builder import COAT, GALV, BOARDS
import loose_store_builder as loose
from loose_store_builder import board, goods, barrow
from pallet_store_builder import container, truck, OXIDE, SKY, ORANGE
import process_chamber_drum_builder as drum

CANVAS = 'Loose_Canvas'                          # made in scripts/loose_store.gd
T, BAY, THIRD = .15, 10/6, 5/3
OCHRE, OLIVE, LOG, PLANK = '7a5a36', '5c614a', '8a7256', '66584a'
loose.TIMBER = COAT                              # Grey, weathered boards, lighter than the Loose Stores' tarred sleepers.
lines = [-5+BAY*i for i in range(7)]             # between the bays, from west to east
inside = lambda x: max(-4.89, min(4.89, x))


# ------------------------------------------------------------------ grade 1: posts, boards and canvas
Y0, Y1 = -2.12, 2.20                             # the front and the back of the bays
CF, CB = -.70, 2.62                              # the canvases' front and back poles
OUT1, IN1, EAVE1, TOP1 = 2.30, 3.00, 3.62, 4.48
def roof1(x): a = abs(x); return TOP1-(TOP1-EAVE1)*a/THIRD if a < THIRD else IN1-(IN1-OUT1)*(a-THIRD)/(5-THIRD)
def log(a, b, r, v=1.):
    tint(v, LOG); pole(a, b, r, COAT)
def lash(p, r=.10):
    if near(): tint(.95, 'a58d64'); [box(COAT, V(p)+UP*q, (2*r, 2*r, .022)) for q in (-.035, 0, .035)]
def sail(x0, z0, x1, z1, hue, seed):
    """One canvas from (x0, z0) to (x1, z1), sagging between its poles; darker along the seams, with patches."""
    r = random.Random(seed); n, m = (20, 24) if near() else (5, 6) if not far() else (1, 2); y0, y1 = CF-.14, CB+.14
    marks = [(r.uniform(.1, .8), r.uniform(.1, .8), r.uniform(.12, .22), r.uniform(.10, .18), r.uniform(.72, 1.25)) for _ in range(4)]
    for s in (1, -1):
        pts, cols = [], []
        for j in range(m+1):
            for i in range(n+1):
                u, w = i/n, j/m; dip = 0 if far() else .10*math.sin(math.pi*u)*math.sin(math.pi*w)+.018*math.sin(9*u+5*w+seed)*math.sin(math.pi*u); pts.append((x0+(x1-x0)*u, y0+(y1-y0)*w, z0+(z1-z0)*u-dip+s*.006))
                v = (.90+.13*math.sin(u*7+seed)*math.sin(w*9+seed*2)+folds(u, w)+r.uniform(-.07, .07))*(1 if s > 0 else .62); seam = min(abs(w-q) for q in (.25, .5, .75)); v *= .66 if seam < .022 and near() else 1; edge = min(u, 1-u, w, 1-w)
                for a, b, c, d, k in marks: v *= k if abs(u-a) < c/2 and abs(w-b) < d/2 and near() else 1
                cols.append(blend(lin(hue, v), STAIN, .42 if edge < .03 else .12+.22*max(0, math.sin(u*5+w*3+seed)*math.sin(w*8-u*2+seed*3))))
        f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]; faces(CANVAS, pts, f if s > 0 else [q[::-1] for q in f], True, cols)
def folds(u, w):
    """Creases fanning out from the four corners, where the canvas is tied."""
    if far(): return 0
    out = 0
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): d = math.hypot(u-a, w-b); out += .20*math.sin(math.atan2(abs(w-b), abs(u-a)+1e-6)*15+a*2+b)*max(0, 1-d/.75)*min(1, d*6)
    return out
def canvases():
    r = random.Random(4)
    for y in (CF, CB):
        for s in (-1, 1):
            log((s*4.88, y, T), (s*4.88, y, OUT1-.02), .065, r.uniform(.8, 1.1)); log((s*THIRD, y, T), (s*THIRD, y, EAVE1), .075, r.uniform(.8, 1.1))
            a, b = V((s*5., y, OUT1-.07)), V((s*THIRD, y, IN1-.07)); log(a.lerp(b, .012), b, .05, .9); log((s*(THIRD+.06), y, EAVE1-.05), (0, y, TOP1-.09), .05, .95)
            lash((s*4.88, y, OUT1-.08), .085); lash((s*THIRD, y, IN1-.07), .095); lash((s*THIRD, y, EAVE1-.06), .095)
        log((-THIRD, y, EAVE1-.12), (THIRD, y, EAVE1-.12), .05, .85); log((0, y, EAVE1-.12), (0, y, TOP1-.05), .055, 1.); lash((0, y, TOP1-.10), .08)
        if not far(): [log((s*.72, y, EAVE1-.10), (s*.10, y, TOP1-.38), .032, .8) for s in (-1, 1)]
    log((0, CF-.20, TOP1-.03), (0, CB+.20, TOP1-.03), .055, 1.)
    for s in (-1, 1): log((s*THIRD, CF-.12, EAVE1-.03), (s*THIRD, CB+.12, EAVE1-.03), .045, .9); log((s*(THIRD+.10), CF-.12, IN1-.05), (s*(THIRD+.10), CB+.12, IN1-.05), .045, .9); log((s*4.9, CF-.12, OUT1-.03), (s*4.9, CB+.12, OUT1-.03), .045, .9)
    sail(-4.985, OUT1+.03, -THIRD-.05, IN1+.03, OLIVE, 1); sail(THIRD+.05, IN1+.03, 4.985, OUT1+.03, OLIVE, 2)
    sail(-THIRD-.12, EAVE1+.0, 0, TOP1+.05, OCHRE, 3); sail(0, TOP1+.05, THIRD+.12, EAVE1+.0, OCHRE, 5)
def yard():
    r = random.Random(9)
    for i, x in enumerate(lines):
        x = inside(x)
        for y in (Y0, .04, Y1): h = r.uniform(1.30, 1.46); log((x, y, T), (x, y, T+h), .078, r.uniform(.75, 1.1)); near() and hoops(x, y, T+h-.10)
        for k in range(3): # Boards dropped in beside the posts, on the side of the inner bay at the ends.
            e = .105 if x < 0 else -.105
            for a, b in ((Y0-.02, .02), (.06, Y1+.02)) if not far() else ((Y0, Y1),): tint(r.uniform(.8, 1.25), PLANK); board((x+e, a, T+.15+.285*k), (x+e, b, T+.15+.285*k), .268, .045, r, V((1, 0, 0)))
    for i in range(6): # The back wall, one board higher.
        a, b = inside(lines[i]), inside(lines[i+1])
        for k in range(4): tint(r.uniform(.8, 1.25), PLANK); board((a+.03, Y1+.105, T+.15+.285*k), (b-.03, Y1+.105, T+.15+.285*k), .268, .045, r, V((0, 1, 0)))
def hoops(x, y, z): tint(.6); box(RUST, (x, y, z), (.17, .17, .035))
def tools():
    barrow((-1.55, -2.56, T), 0., False, '93473a', .72)
    if far(): return
    for a, b in (((1.15, -2.30, T+.03), (1.30, -2.20, 1.42)), ((4.35, -2.35, T+.03), (4.55, -2.22, 1.35))): tint(.95, LOG); bar(COAT, a, b, .035); tint(.6); box(RUST, V(a)+V((0, 0, .11)), (.22, .035, .26))
    with spot((3.05, -2.62, T)): tint(.95, 'a58d64'); [g.torus(COAT, (0, 0), .035+.05*k, .17-.02*k, .028, 18, 6) for k in range(3)] # A coil of rope.
def dirt1(x, y): return .30+.28*math.sin(x*1.9+y)*math.sin(y*2.4-x*.7)+(.30 if y > -2.1 else 0)+.35*near_to((-2.4, -2.3), 1.1)(x, y)
def yard_fixed(): slab(T, dirt1, 7); yard(); canvases(); tools()
def pen1():
    r = random.Random(21); tint(1., PLANK); [board((-.66, Y0-.04, T+.12+.235*k), (.66, Y0-.04, T+.12+.235*k), .22, .045, r, V((0, 1, 0))) for k in range(2)]
def heap1(): goods(-.67, .67, Y0+.02, Y1-.02, lambda x, y: min(1.36-.42*x*x-.05*max(0, y-1), .52+(y-Y0)*.62), 150, .13, 8)
def drum200():
    """One oil drum, painted pale: the game gives each its colour."""
    barrel(0, 0, 'cfcfcf', 0)
def cage():
    """A water container in a wire cage on a pallet, half full."""
    tint(1., '97754d'); [box(COAT, (x, 0, .06), (.12, 1., .10)) for x in (-.42, 0, .42)]; box(COAT, (0, 0, .125), (1., 1., .03)); hue = '768d94'
    tint(1., hue); box(COAT, (0, 0, .44), (.93, .93, .60)); tint(.85, 'b4bcb8'); box(COAT, (0, 0, .93), (.93, .93, .38)); tint(.6, '5b6468')
    if not far(): box(COAT, (0, 0, 1.14), (.26, .26, .05))
    if far(): return
    tint(.95); w = .026 if near() else .04; q = (.16, .42, .68, .94, 1.16) if near() else (.16, .68, 1.16)
    for z in q: [(bar(ZINC, (-.49, s*.49, z), (.49, s*.49, z), w), bar(ZINC, (s*.49, -.49, z), (s*.49, .49, z), w)) for s in (-1, 1)]
    for t in (-.49, -.245, 0, .245, .49) if near() else (-.49, .49): [(bar(ZINC, (t, s*.49, .14), (t, s*.49, 1.16), w), bar(ZINC, (s*.49, t, .14), (s*.49, t, 1.16), w)) for s in (-1, 1)]
def bottles():
    """Gas cylinders standing on a pallet behind two rails."""
    tint(1., '97754d'); [box(COAT, (x, 0, .05), (.10, .84, .10)) for x in (-.36, 0, .36)]; box(COAT, (0, 0, .11), (.82, .84, .025)); r = random.Random(6)
    for i in range(3):
        for j in range(3): cylinder(-.26+.26*i, -.27+.27*j, r.choice(('6f7f88', '8a5a48', 'c9c2ae', '6d7a5c')), .124, .55, .115)
    tint(.7); [bar(RUST, (-.40, s*.41, z), (.40, s*.41, z), .03) for s in (-1, 1) for z in (.32, .54)]; [bar(RUST, (a*.40, s*.41, .11), (a*.40, s*.41, .57), .035) for a, s in SQUARE]


# ------------------------------------------------------------------ grade 2: the steel hall
F2, B2 = -2.18, 2.76                             # front and back columns
OUT2, IN2, EAVE2, TOP2 = 3.45, 4.45, 5.65, 6.85
R0, R1 = -2.36, 2.94                             # the roofs' front and back edges
P0, P1 = -2.0, 1.55                              # the front and back of the bays
LANE, PIPE = 2.22, 3.02                          # the belt's middle, the water pipe's height
RACK, HALF = 1.27, .70                           # height of a rack level, half a rack's width
def slope2(x): a = abs(x); return TOP2-(TOP2-EAVE2)*a/THIRD if a < THIRD else IN2-(IN2-OUT2)*(a-THIRD)/(5-THIRD)
def sheets(x0, z0, x1, z1, n, seed, old=()):
    r = random.Random(seed); way = V((x1-x0, 0, z1-z0)); w = (R1-R0)/n
    up = V((-way.z, 0, way.x)).normalized(); up = up if up.z > 0 else -up
    for i in range(n):
        old_ = i in old; tint(r.uniform(.66, .78) if old_ else r.uniform(.74, .96), 'a59a90' if old_ else 'aeb0ac'); p = V((x0, R0+w*i, z0+.012*(i % 2))); W = w+(.05 if i < n-1 else 0); corrugated(p, way, (0, W, 0), GALV, .16, .026)
        if far(): continue
        rib = W/round(W/.16)
        for _ in range(3 if old_ else 1): # Rust, a few ribs wide.
            k, m = r.randint(0, 3), r.randint(1, 2); t, L = r.uniform(.04, .62), r.uniform(.10, .30); tint(r.uniform(.85, 1.1), '8a7262'); corrugated(p+up*.004+V((0, rib*k, 0))+way*t, way*L, (0, rib*m, 0), COAT, .16, .026)
def hall():
    r = random.Random(3)
    for x, h in ((-4.88, OUT2), (-THIRD, EAVE2), (THIRD, EAVE2), (4.88, OUT2)):
        for y in (F2, B2):
            tint(r.uniform(.9, 1.1), '80523c'); ibeam(COAT, (x, y, T+.03), (x, y, h-.22), .22, .20, .026); tint(.5); box(RUST, (x, y, T+.02), (.34, .30, .04) if abs(x) < 4 else (.23, .30, .04))
            if near(): tint(.45); [box(IRON, (x+a*(.13 if abs(x) < 4 else .09), y+b*.11, T+.055), (.04, .04, .035)) for a, b in SQUARE]
    for y in (F2, B2):
        for s in (-1, 1): tint(r.uniform(.6, .72)); bar(RUST, (s*4.92, y, OUT2-.17), (s*THIRD, y, IN2-.17), .13, .18); bar(RUST, (s*THIRD, y, EAVE2-.17), (0, y, TOP2-.17), .13, .18)
        tint(.62); bar(RUST, (-THIRD, y, EAVE2-.20), (THIRD, y, EAVE2-.20), .11, .16)
    if not far(): # Purlins from front to back.
        for x in (-4.9, -3.3, -1.80, -1.3, -.12, .12, 1.3, 1.80, 3.3, 4.9): tint(.55); bar(RUST, (x, R0+.12, slope2(x)-.065), (x, R1-.06, slope2(x)-.065), .07, .07)
def roof():
    sheets(-4.985, OUT2+.02, -THIRD-.03, IN2+.02, 6, 1, (4,)); sheets(THIRD+.03, IN2+.02, 4.985, OUT2+.02, 6, 2, (1, 2)); sheets(-THIRD-.16, EAVE2-.09, 0, TOP2+.03, 6, 3, (5,)); sheets(0, TOP2+.03, THIRD+.16, EAVE2-.09, 6, 4, (0,))
    for s in (-1, 1): tint(1., '6f4436'); bar(COAT, (s*.10, R0-.03, TOP2+.035), (s*.10, R1+.02, TOP2+.035), .24, .035)
    tint(.9, '6f4436'); bar(COAT, (0, R0-.03, TOP2+.075), (0, R1+.02, TOP2+.075), .10, .05)
    for s in (-1, 1): container((s*(THIRD+.02), R0+.06, 0), (0, R1-R0-.12, 0), IN2-.04, EAVE2-.10, (s, 0, 0), OXIDE, 5+s)
    for y, d in ((F2-.13, -1), (B2+.12, 1)): container((-THIRD+.04, y, 0), (2*THIRD-.08, 0, 0), EAVE2-.28, lambda q: slope2(q.x)-.07, (0, d, 0), OXIDE, 8+d)
    # The yellow edge along the whole roofline, in one line.
    y = R0-.045; cut = 5 if near() else 2 if not far() else 1; r = random.Random(6)
    for a, b in (((-4.985, OUT2), (-THIRD-.05, IN2)), ((-THIRD-.13, EAVE2-.08), (0, TOP2)), ((0, TOP2), (THIRD+.13, EAVE2-.08)), ((THIRD+.05, IN2), (4.985, OUT2))):
        for i in range(cut):
            p, q = ((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for t in (i/cut, (i+1)/cut)); c = lin(YELLOW, r.uniform(1.15, 1.5)); pts = [(x, y+e, z+h) for e in (0, .05) for x, z in (p, q) for h in (-.30, .05)]
            faces(COAT, pts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3)], False, [c]*8)
    for s in (-1, 1): tint(1.3, YELLOW); box(COAT, (s*(THIRD+.04), y+.026, (IN2-.30+EAVE2-.02)/2), (.20, .058, EAVE2-IN2+.28))
    if near():
        for _ in range(38): # Chips in it.
            x = r.uniform(-4.8, 4.8); z = slope2(x)+r.choice((-.28, .03, r.uniform(-.27, .02))); tint(r.uniform(.5, .8), '6b4630'); abs(abs(x)-THIRD) > .2 and box(COAT, (x, y-.0015, z), (r.uniform(.03, .10), .003, r.uniform(.012, .030)))
def lane():
    """The belt along the back, from edge to edge, with a short tray to the back edge for loose goods in and out; and the pipe above it."""
    for y in (LANE-.31, LANE+.31):
        tint(.62); box(RUST, (0, y, .72), (9.98, .05, .15)); [box(RUST, (x, y, (T+.65)/2), (.06, .05, .65-T)) for x in (-4.85, -3.2, -1.2, .8, 2.9, 4.85)]
    tint(.9); box(BLACK, (0, LANE, .775), (9.90, .56, .05)); tint(.8)
    if not far(): [tube(ZINC, [(x, LANE-.28, .74), (x, LANE+.28, .74)], .062, 12) for x in (-4.92, 4.92)]; tint(.5); [bar(RUST, (x, LANE-.31, .40), (x, LANE+.31, .40), .045) for x in (-4.85, -3.2, -1.2, .8, 2.9, 4.85)]
    for x in (-2, 2): tint(.72); box(RUST, (x, 2.765, .785), (.62, .46, .03)); tint(.60); [box(RUST, (x+s*.32, 2.765, .86), (.03, .46, .18)) for s in (-1, 1)]; [box(RUST, (x+s*.28, 2.93, (T+.77)/2), (.05, .05, .77-T)) for s in (-1, 1)]
    hue = SKY; n = 18; c = lin(hue, 1.35)
    with spot((-4.985, LANE, PIPE), 'X'): rev(COAT, [(0, .095), (9.97, .095)], n, [c, c]); tint(.7); [far() or rev(RUST, [(z-.03, .09), (z-.03, .15), (z+.03, .15), (z+.03, .09)], n) for z in (.03, 2.4, 4.6, 7.4, 9.94)]
    for x, z in ((-4.88, OUT2), (-THIRD, EAVE2), (THIRD, EAVE2), (4.88, OUT2)): tint(.55); far() or bar(RUST, (x, B2-.10, PIPE-.13), (x, LANE-.10, PIPE-.13), .05, .06)
    # Down to the edge, where a Pump's pipe meets it.
    with spot((0, 2.985, .65), '-Y'): rev(COAT, [(0, .075), (.16, .075)], n, [c, c]); tint(.75); rev(RUST, [(-.012, 0), (-.012, .14), (.04, .14), (.04, .07)], n)
    tint(1.3, hue); tube(COAT, [(0, 2.84, .65), (0, 2.79, .72), (0, 2.77, .85), (0, 2.77, PIPE-.22), (0, 2.74, PIPE-.08), (0, 2.62, PIPE), (0, LANE, PIPE)], .075, 12 if near() else 8)
    if not far(): tint(.6); [box(RUST, (0, 2.77, z), (.20, .20, .05)) for z in (1.0, 2.2)]
def damp2(x, y): return .22+.26*math.sin(x*1.7+y)*math.sin(y*2.7-x*.8)+(.22 if -2. < y < 1.6 else 0)+.35*max(0, 1-abs(y-LANE)/.5)
def hall_fixed():
    slab(T, damp2, 5); hall(); roof(); lane()
    with placed(Matrix.Translation(V((-2.465, -5.20, 0))) @ Matrix.Rotation(math.pi, 4, 'Z')): truck('b98a35')
def rack(levels):
    def draw():
        r = random.Random(29); tall = T+RACK*levels-.12; m = (P0+P1)/2; ys = (P0+.12, m, P1-.10)
        for s in (-1, 1):
            for y in ys if not far() else (ys[0], ys[2]): tint(r.uniform(1.4, 1.9), SKY); box(COAT, (s*HALF, y, (T+tall)/2), (.075, .08, tall-T)); tint(.5); far() or box(RUST, (s*HALF, y, T+.012), (.11, .13, .024))
            if not far(): tint(1.4, SKY); [bar(COAT, (s*HALF, a, z), (s*HALF, b, z+.75), .03, .03) for k in range(levels) for z in (T+.25+RACK*k,) for a, b in ((ys[0], ys[1]), (ys[2], ys[1]))]
        if near(): tint(.10, SKY); [box(COAT, (s*HALF, ys[0]-.0415, T+.18+.17*i), (.024, .003, .06)) for s in (-1, 1) for i in range(int((tall-T-.2)/.17))]
        for k in range(1, levels):
            z = T+RACK*k
            for y in ys: tint(r.uniform(1.45, 1.9), ORANGE); box(COAT, (0, y, z-.075), (2*HALF-.08, .055, .12))
            for s in (-1, 1): tint(1.4, ORANGE); box(COAT, (s*(HALF-.05), m, z-.04), (.05, P1-P0-.2, .08))
            if not far(): tint(1.05, 'a58a66'); [box(COAT, (0, P0+.18+(P1-P0-.32)*i/8, z-.008), (2*HALF-.14, .10, .016)) for i in range(9)]
    return draw
def pen2():
    r = random.Random(31)
    for s in (-1, 1): # Tall at the sides; low in front and behind, so that the crew can shovel from the belt and to the barrows.
        for k in range(6): tint(r.uniform(1.1, 1.6), PLANK); y1 = P1 if k < 5 else .9; board((s*.755, P0+.03, T+.14+.27*k), (s*.755, y1, T+.14+.27*k), .255, .05, r, V((1, 0, 0)))
        for y in (P0+.06, -.2, P1-.06): tint(.7); box(RUST, (s*.80, y, T+.82), (.045, .10, 1.64))
    for k in range(3): tint(r.uniform(1.1, 1.6), PLANK); board((-.73, P0+.002, T+.13+.24*k), (.73, P0+.002, T+.13+.24*k), .225, .05, r, V((0, 1, 0)))
    for k in range(2): tint(r.uniform(1.1, 1.5), PLANK); board((-.73, P1+.02, T+.13+.24*k), (.73, P1+.02, T+.13+.24*k), .225, .05, r, V((0, 1, 0)))
def heap2(): goods(-.72, .72, P0+.03, P1-.02, lambda x, y: min(2.0-.35*x*x, .80+(y-P0)*.95, .62+(P1-y)*1.05), 170, .14, 12)
def tank(top):
    """Two upright tanks of old farm sheet, filled from the pipe over the belt, with a tap and a level board in front."""
    def draw():
        c0, r0 = (-1.22, .48), .69; r = random.Random(17); lift = T+.36
        for q, y in enumerate((-1.24, .82)):
            for x in (-.40, .40): tint(r.uniform(.9, 1.2), '97754d'); box(BOARDS, (x, y, T+.17), (.20, 1.36, .34))
            n = round((top-lift)/.19); per = 4 if near() else 2; steps = n*per if not far() else 2; wave = (0, 1, 0, -1) if near() else (-1, 1); rings, cols = [], []
            for i in range(steps+1):
                z = lift+(top-lift)*i/steps; w = 0 if far() else wave[i % per]; rings.append((z, r0-.02+w*.018)); t = (z-lift)/(top-lift); v = (1.05 if w >= 0 else .62)*(1 if not far() else .9); cols.append(blend(blend(lin('a9aeac', v), STAIN, .22*max(0, 1-t*5)), lin('6e4a34', v), .30*max(0, 1-abs(t-.62)*9)))
            with spot((0, y, 0)):
                rev(GALV, rings, 28 if near() else 20, cols); tint(.70); [hoop(lift+(top-lift)*t, r0, .06, .028) for t in ((.02, .34, .67, .985) if not far() else (.985,))]
                k = lin('8d9290', .95); rev(GALV, [(top-.01, r0-.01), (top+.14, .20), (top+.14, 0)], 24, [k, blend(k, STAIN, .15), k]); tint(.6); near() and [bar(RUST, (.20*math.cos(a), .20*math.sin(a), top+.15), ((r0-.04)*math.cos(a), (r0-.04)*math.sin(a), top+.012), .03) for a in (math.tau*i/8 for i in range(8))]
        tint(.8); tube(COAT, [(0, -.62, lift+.18), (0, .20, lift+.18)], .055, 10) # The two stand joined, so that they fill and empty together.
        over = top+.42; hue = SKY; tint(1.4, hue); path = [(0, LANE, PIPE), (0, LANE, over-.12), (0, LANE-.04, over-.03), (0, LANE-.14, over), (0, -1.24, over)]
        tube(COAT, path, .058, 12 if near() else 8); [tube(COAT, [(0, y, over), (0, y, top+.12)], .058, 12 if near() else 8) for y in (-1.24, .82)]
        if not far(): tint(.85, RED); box(COAT, (0, LANE, PIPE+.17 if top > 3 else PIPE+.02), (.18, .18, .16)); w = PIPE+.17 if top > 3 else PIPE+.02; tint(1.1, RED); placed_wheel((.21, LANE, w))
        y = -1.24-r0; tint(.8); tube(ZINC, [(-.30, y+.10, lift+.24), (-.30, y-.10, lift+.24), (-.30, y-.14, lift+.10)], .042, 10); far() or [box(COAT, (-.30, y-.08, lift+.30), (.04, .04, .10)), tap((-.30, y-.08, lift+.36))]
        tint(.80, 'c4bda8'); box(COAT, (.12, y-.045, (lift+top)/2+.06), (.13, .03, top-lift-.35)); tint(.30)
        if near(): [box(BLACK, (.085 if i % 2 else .10, y-.0615, lift+.30+(top-lift-.50)*i/8), (.05 if i % 2 else .08, .003, .018)) for i in range(9)]
        tint(.6); far() or [box(RUST, (.12, y-.01, z), (.22, .07, .05)) for z in (lift+.30, top-.22)]
    return draw
def tap(p):
    tint(1.2, 'a03a2c')
    with spot(p): handwheel(.085, 4, COAT, .016)
def placed_wheel(p):
    with spot(p, 'X'): handwheel(.12, 4, COAT, .017)
def pointer(): tint(1.3, 'b03a2a'); box(COAT, (.12, -1.24-.69-.075, .035), (.22, .03, .07))


I = Matrix.Identity(4)
GRADES = {
    1: ([('Steel', None, I, yard_fixed), ('Fit_pen', None, I, pen1), ('Heap', None, I, heap1), ('Load_drum', None, I, drum200), ('Load_cage', None, I, cage), ('Load_gas', None, I, bottles)], {}, 4.75),
    2: ([('Steel', None, I, hall_fixed), ('Fit_rack2', None, I, rack(2)), ('Fit_rack3', None, I, rack(3)), ('Fit_pen', None, I, pen2), ('Fit_tank2', None, I, tank(2.62)), ('Fit_tank3', None, I, tank(4.60)), ('Heap', None, I, heap2), ('Pointer', None, I, pointer), ('Load_gas', None, I, bottles)],
        {'Port_goods_in': (-5, 2, .8), 'Port_goods_out': (5, 2, .8), 'Port_loose_in': (-2, 3, .8), 'Port_loose_out': (2, 3, .8), 'Port_liquid_in': (0, 3, .65)}, 7.05)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); [drum.material(n, (1., 1., 1.)) for n in (COAT, GALV, BOARDS, CANVAS, 'Loose_Goods')]
    for k in [q.grade] if q.grade else GRADES: parts, marks, top = GRADES[k]; export(parts, marks, (Path(q.output)/f'mixed_store_g{k}.glb').resolve(), pictures, (5., 3.), top)
