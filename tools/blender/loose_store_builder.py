"""The Loose Stores, grades 1 to 4, each on a 10 x 6 m plot: heaps of coal, slag, ore and other loose goods.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/loose_store_builder.py -- --output assets/buildings/storage/loose [--grade 1]

After the mockups .asset-image/concepts/steelworks-g1/loose_store_g1-v1.png to _g4-v1.png. The owner, 25 Dec 2026: "those look good but
need to be larger and taller in general". The plot stays 10 x 6 m, so each store now reaches its edges and stands about half as high again.

Grade 1  a crib of railway sleepers; barrows go up a ramp round two sides and tip over the back wall.
Grade 2  a brick bunker with three gates; a tub is wound up an incline and tips over the back wall.
Grade 3  a concrete bunker on legs over a loading lane, filled by a bucket elevator.
Grade 4  two closed bins on legs with windows, filled by an elevator and a covered conveyor.

At every grade goods come in at the back of the west edge, and a trough brings them out at the middle of the south edge, 0.8 m up.
The node Goods is what the store holds: scripts/loose_store.gd lowers it as the store empties, and Spill shows only while there is any.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from casting_ingot_wheel_builder import at
import process_chamber_drum_builder as drum

T = .15
COAT, GALV, GOODS, TIMBER = 'Loose_Paint', 'Loose_Galvanised', 'Loose_Goods', 'Loose_Timber'   # made in scripts/loose_store.gd
STEEL, SLATE, PALE, TEAL, SIGN = '3c4347', '5f727e', 'd6d1c3', '2f6f78', 'd0a02c'


# ------------------------------------------------------------------ shared pieces
def board(a, b, w, h, r, up=None):
    """A length of old timber from a to b, its grain running along it, no two starting at the same place in the picture. `up` is the way its thickness lies."""
    a, b = V(a), V(b); x, y, z = g.frame(a, b)
    if up is not None: z = up; x = y.cross(z)
    L = (b-a).length*.5/now(); o, q = r.random(), r.random(); c = [0, w, w+h, 2*w+h]; k = .5/now()
    pts = [e+x*u*w/2+z*v*h/2 for e in (a, b) for u, v in SQUARE]; faces(TIMBER, pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], False, None, [(q+d*k, o+t) for t in (0, L) for d in c])
def goods(x0, x1, y0, y1, top, lumps, size=.15, seed=5):
    """A heap up to top(x, y). Its colours are light: the game tints them by what is stored."""
    r = random.Random(seed); step = .26 if near() else .5 if not far() else 1.1; n, m = max(3, round((x1-x0)/step)), max(3, round((y1-y0)/step)); pts, cols = [], []
    for j in range(m+1):
        for i in range(n+1): x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*j/m; pts.append((x, y, top(x, y)+(0 if far() else r.uniform(-.07, .07)))); c = r.uniform(.22, .40); cols.append([c]*3)
    faces(GOODS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
    for i in range(lumps if near() else lumps//4 if not far() else 0):
        s = size*r.uniform(.55, 1.35)*(1 if near() else 1.5); x, y = r.uniform(x0+s, x1-s), r.uniform(y0+s, y1-s); stone(V((x, y, top(x, y)+.02)), s, r, GOODS, 2.2)
def cones(*c):
    """Overlapping cones, each (x, y, height, slope), with rounded tops."""
    return lambda x, y: max(h-s*(math.sqrt((x-a)**2+(y-b)**2+.16)-.4) for a, b, h, s in c)
def ridge(x0, top, along, down):
    """One long heap against a wall: highest at x0, falling gently along the wall and steeply away from it, a little uneven."""
    return lambda x, d: top-along*(math.sqrt((x-x0)**2+.5)-.7)-down*(math.sqrt(d*d+.3)-.55)+.10*math.sin(x*1.9+d)+.06*math.sin(x*4.1-d*2.3)
def trough(y1, m=RUST, hue=None):
    """The way out: an open trough to the middle of the south edge, 0.8 m up."""
    tint(.75, hue); box(m, (0, (y1-3)/2, .78), (.64, y1+3, .04)); [box(m, (s*.335, (y1-3)/2, .88), (.035, y1+3, .24)) for s in (-1, 1)]
    tint(.6, hue); [bar(m, (s*.28, y, T), (s*.28, y, .77), .07) for s in (-1, 1) for y in (-2.78, y1-.18)]; far() or [bar(m, (-.28, y, .45), (.28, y, .45), .05) for y in (-2.78, y1-.18)]
def trough_load(y1): goods(-.30, .30, -2.98, y1, lambda x, y: .90-.5*x*x, 26, .07, 9)
def plates(m, hue, x, y, z0, z1, w, d, corner=0., high=1.6, wide=1.1, v=1., seed=3):
    """An upright case of panels round (x, y), its corners cut off by `corner`, with fine dark joints between the sheets."""
    r = random.Random(seed); a, b, c = w/2, d/2, corner; q = [(a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b), (a-c, -b)] if c else [(a, -b), (a, b), (-a, b), (-a, -b)]
    rows = 1 if far() else max(1, round((z1-z0)/high)); gap = 0 if far() else .011; tint(.30, hue)
    if gap: g.faces(m, [(x+p*.997, y+k*.997, z) for z in (z0, z1) for p, k in q], [(i, (i+1) % len(q), len(q)+(i+1) % len(q), len(q)+i) for i in range(len(q))])
    for i in range(len(q)):
        p0, p1 = V((*q[i], 0)), V((*q[(i+1) % len(q)], 0)); L = (p1-p0).length; n = 1 if far() else max(1, round(L/wide)); u = (p1-p0)/L; o = V((x, y, 0))
        for j in range(n):
            for k in range(rows):
                lo, hi = z0+(z1-z0)*k/rows, z0+(z1-z0)*(k+1)/rows; s = v*(1 if far() else r.uniform(.94, 1.03)); e0, e1 = o+p0+u*(L*j/n+gap), o+p0+u*(L*(j+1)/n-gap); bottom, top = lin(hue, s*(.88 if k == 0 else 1)), lin(hue, s)
                faces(m, [e0+UP*(lo+gap), e1+UP*(lo+gap), e1+UP*(hi-gap), e0+UP*(hi-gap)], [(0, 1, 2, 3)], False, [bottom, bottom, top, top])
def ladder(x, y, z0, z1, along='x'):
    tint(.95, SIGN); e = V((.23, 0, 0)) if along == 'x' else V((0, .23, 0)); p = V((x, y, 0)); [bar(COAT, p+e*s+UP*z0, p+e*s+UP*z1, .05) for s in (-1, 1)]
    for i in range(0 if far() else int((z1-z0)/(.30 if near() else .6))): z = z0+(.30 if near() else .6)*(i+.6); bar(COAT, p-e+UP*z, p+e+UP*z, .032)
def handrail(pts, h=1.05):
    pts = [V(p) for p in pts]; tint(.95, SIGN)
    for a, b in zip(pts, pts[1:]):
        bar(COAT, a+UP*h, b+UP*h, .05); far() or bar(COAT, a+UP*h*.5, b+UP*h*.5, .036); k = max(1, round((b-a).length/1.5)); [bar(COAT, a.lerp(b, i/k), a.lerp(b, i/k)+UP*h, .045) for i in range(k+1)]
def nuts(p, w, h, axis):
    """Four bolts on a plate facing `axis` ('x' or 'y')."""
    if not near(): return
    tint(.42); [box(IRON, V(p)+(V((a*w/2, 0, b*h/2)) if axis == 'y' else V((0, a*w/2, b*h/2))), (.05, .05, .05)) for a, b in SQUARE]


# ------------------------------------------------------------------ grade 1: sleepers
LOW, HIGH = 2.15, 4.55; LEFT, RIGHT, BACK, FRONT = -3.62, 4.60, 1.66, -2.12
def sleepers(a, b, z0, z1, seed):
    """A wall of old sleepers laid flat, from a to b, with dark joints between them."""
    r = random.Random(seed); a, b = V((*a, 0)), V((*b, 0)); k = round((z1-z0)/.27); h = (z1-z0)/k; u = (b-a).normalized()
    if far(): tint(.62); return bar(TIMBER, a+UP*(z0+z1)/2, b+UP*(z0+z1)/2, .22, z1-z0)
    tint(.12); bar(BLACK, a+UP*(z0+z1)/2, b+UP*(z0+z1)/2, .13, z1-z0-.14)
    for i in range(k):
        z = z0+h*(i+.5); mid = r.uniform(.35, .65)
        for p, q in ((0, mid), (mid, 1)): c = r.uniform(.42, .95); tint(c); TINT[2] = c*r.uniform(.88, 1.); board(a.lerp(b, p)+UP*z-u*(r.uniform(0, .08) if p == 0 else -.010), a.lerp(b, q)+UP*z+u*(r.uniform(0, .08) if q == 1 else -.010), .21+r.uniform(-.025, .02), h-r.uniform(.026, .042), r)
def post(x, y, z1, w=.20, foot=True):
    tint(rnd.uniform(.72, .95)); ibeam(RUST, (x, y, T), (x, y, z1), w, w*.92, .022)
    if foot: tint(.6); box(RUST, (x, y, T+.02), (w+.2, w+.2, .04)); nuts((x, y, T+.05), w+.1, 0, 'y')
def deck(a, b, half, seed):
    """Planks across a sloping or level way from a to b, with cleats on a slope, on two long bearers."""
    a, b = V(a), V(b); d = b-a; L = d.length; u = d/L; s = u.cross(UP).normalized(); n = s.cross(u); r = random.Random(seed); k = 1 if far() else round(L/.24)
    for i in range(k): tint(r.uniform(.60, .95)); p, q = a+u*(L*i/k+.006), a+u*(L*(i+1)/k-.006); e = r.uniform(-.03, .03) if not far() else 0; m = (p+q)/2+s*e-n*.025; board(m-s*half, m+s*half, (q-p).length, .05, r, n) if not far() else g.hexa(TIMBER, [c+s*(j*half)+n*z for z in (-.05, 0) for c, j in ((p, -1), (q, -1), (q, 1), (p, 1))])
    tint(.6); [bar(WOOD, a+s*j*half*.78-n*.13, b+s*j*half*.78-n*.13, .10, .16) for j in (-1, 1)]
    if near() and abs(u.z) > .05: tint(.45); [bar(WOOD, a+u*x-s*half*.9+n*.018, a+u*x+s*half*.9+n*.018, .05, .036) for x in [.5*i+.3 for i in range(int(L/.5))]]
def barrow(p, turn, load=True, hue='5d6468', v=.62):
    with placed(Matrix.Translation(V(p)) @ Matrix.Rotation(turn, 4, 'Z')):
        tint(v, hue); g.hexa(PAINT, [(x*a+.02, y*b, z) for z, x, y in ((.34, .24, .17), (.64, .42, .31)) for a, b in SQUARE]); tint(.55)
        if load and not far(): goods(-.32, .36, -.25, .25, lambda x, y: .70-.5*(x*x+y*y), 10, .06, 3)
        for s in (-1, 1): tint(.75); bar(WOOD, (-1.0, s*.27, .60), (.62, s*.07, .22), .045); tint(.5); far() or bar(RUST, (-.30, s*.20, .36), (-.38, s*.24, .0), .035)
        with spot((.60, 0, .19), 'Y'): tint(.55); rev(BLACK, [(-.05, .10), (-.05, .19), (.05, .19), (.05, .10)], 18); tint(.7); rev(RUST, [(-.03, 0), (-.03, .11), (.03, .11), (.03, 0)], 12)
def crib():
    global T
    T = .15; slab(T, lambda x, y: max(.62*max(0, 1-abs(x)/2.4)*(y < -1.8), .55*(y > 1.6)*max(0, (x+5)/12), .22+.14*math.sin(x*1.7)*math.sin(y*2.3)))
    sleepers((LEFT-.02, BACK), (RIGHT, BACK), T, HIGH-.10, 1); sleepers((LEFT, FRONT+.12), (LEFT, BACK-.12), T, 4.05, 2)
    for a, b in ((LEFT, -.72), (.72, RIGHT)): sleepers((a+.12, FRONT), (b-.10, FRONT), T, 1.40, 3+a)
    # The east wall: lorry tailboards, three wide and two high.
    for i, (lo, hues) in enumerate(((T+.02, (BLUE, RED, IVORY)), (2.16, (IVORY, BLUE, RED)))):
        for j, hue in enumerate(hues):
            y0, y1 = FRONT+.10+j*1.24, FRONT+.10+(j+1)*1.24-.05; z1 = lo+1.96; SHIFT[:] = [rnd.random(), rnd.random()]; tint(rnd.uniform(.82, .98), hue); box(PAINT, (RIGHT, (y0+y1)/2, (lo+z1)/2), (.07, y1-y0, z1-lo)); SHIFT[:] = [0., 0.]
            if not far(): tint(.72, hue); [box(PAINT, (RIGHT+.055, (y0+y1)/2, lo+1.96*t), (.05, y1-y0, .09)) for t in (.05, .35, .65, .95)]; tint(.55); near() and [box(RUST, (RIGHT+.07, y, lo+.98), (.05, .06, 1.75)) for y in (y0+.18, y1-.18)]
    [post(x, BACK+.20, HIGH+(0 if x > 2.4 else .15)) for x in (-3.4, -1.4, .6, 2.6, 4.72)]; [post(x, BACK-.18, HIGH+.10, .17) for x in (-2.4, -.4, 1.6, 3.6)]
    [post(RIGHT+.17, y, 4.40, .18) for y in (FRONT, -.86, .42)]
    [post(x, FRONT-.17, 1.72, .17) for x in (LEFT+.05, -2.2, -.80, .80, 2.7, RIGHT-.10)]; [post(LEFT+.17, y, 4.25, .17) for y in (-1.92, -.1)]
    # The barrow way: up the west side, round the corner, up the back to the staging.
    x, y = -4.40, 2.38; w = .50; deck((x, -2.88, T+.06), (x, 1.80, LOW), w, 11); deck((x-.02, 1.82, LOW), (x-.02, 2.92, LOW), w+.02, 12); deck((x+.54, y, LOW), (2.55, y, HIGH), w, 13); deck((2.55, y, HIGH), (4.92, y, HIGH), w, 14)
    def trestle(p, q, z):
        for e in (p, q): pole((*e, T), (*e, z-.18), .042, ZINC, True); tint(.55); near() and box(CON, (*e, T+.03), (.26, .26, .06)); tint(.8)
        pole((*p, z-.24), (*q, z-.24), .034, ZINC, True); z > 1.2 and not far() and pole((*p, T+.2), (*q, z-.35), .028)
    tint(.8); climb = lambda t, a, b, z0, z1: z0+(z1-z0)*(t-a)/(b-a)
    for v in (-1.35, .1, 1.72): trestle((x-.42, v), (x+.42, v), climb(v, -2.88, 1.80, T+.06, LOW)+.02)
    trestle((x-.42, 2.86), (x+.42, 2.86), LOW)
    for u in (-2.5, -.9, .8, 2.45, 3.7, 4.86): trestle((u, y-.40), (u, y+.44), climb(min(u, 2.55), x+.54, 2.55, LOW, HIGH))
    if not far(): tint(.75); pole((-2.5, 2.82, .3), (-.9, 2.82, 2.6), .028); pole((.8, 2.82, .3), (2.45, 2.82, 4.1), .028); pole((2.45, 2.82, 4.1), (3.7, 2.82, .3), .028); pole((3.7, 2.82, .3), (4.86, 2.82, 4.1), .028)
    handrail([(x-.47, -2.75, T+.06), (x-.47, 1.80, LOW), (x-.47, 2.90, LOW), (x+.52, 2.90, LOW), (2.55, 2.90, HIGH), (4.90, 2.90, HIGH), (4.90, 1.95, HIGH)])
    tint(.55); bar(WOOD, (2.5, 1.92, HIGH+.06), (4.80, 1.92, HIGH+.06), .09, .12) # A stop for the barrows' wheels.
    trough(-2.36); barrow((3.35, 2.30, HIGH), -.35); barrow((3.66, -2.67, T), 0)
    if not far(): # Shovels in reach.
        for a, b in (((1.45, -2.55, T+.05), (1.55, -2.30, 1.45)), ((-1.5, -2.62, T+.05), (-1.42, -2.31, 1.40))): tint(.8); bar(WOOD, a, b, .035); tint(.6); box(RUST, V(a)+V((0, 0, .10)), (.22, .04, .30))
    barrel(-2.9, -2.62, '7a5040', T)
def crib_goods():
    f = ridge(3.2, 4.22, .20, .55); goods(LEFT+.11, RIGHT-.05, FRONT+.10, BACK-.11, lambda x, y: min(f(x, BACK-y), 1.24+(y-FRONT-.1)*.95), 1000, .14)
def crib_spill():
    goods(-.68, .68, -2.52, FRONT+.12, lambda x, y: max(T-.02, .98-(FRONT+.10-y)*1.9-.35*x*x), 60, .11, 8); trough_load(-2.40)


# ------------------------------------------------------------------ grade 2: brick and iron
W2, TOP2, LIP = 4.78, 5.60, 3.75; GATES = (-3.05, 0, 3.05); TRACK, UPPER = 2.42, 6.35; FOOT, KNEE = V((-4.86, TRACK, .42)), V((1.45, TRACK, UPPER))
def wall(c, s, seed):
    tint(random.Random(seed).uniform(.80, .92)); TINT[1] *= .95; TINT[2] *= .92; box(BRICKS, c, s)
def rib(x, y, z1, w=.20): tint(.82); ibeam(IRON, (x, y, T), (x, y, z1), w, w*.95, .022); tint(.7); far() or box(IRON, (x, y, T+.02), (w+.16, w+.16, .04))
def bunker():
    global T
    T = .15; slab(T, lambda x, y: max([.75*near_to((x0, -2.7), 1.5)(x, y) for x0 in GATES]+[.45*(y > 1.9), .20+.12*math.sin(x*1.9)*math.sin(y*2.1)]))
    wall((0, 1.70, (T+TOP2)/2), (2*W2, .40, TOP2-T), 1); [wall((s*(W2-.20), -.30, (T+TOP2)/2), (.40, 3.60, TOP2-T), 2+s) for s in (-1, 1)]
    zone = (-W2, GATES[0]-.6, GATES[0]+.6, GATES[1]-.6, GATES[1]+.6, GATES[2]-.6, GATES[2]+.6, W2) # The front wall, open below at the gates.
    [wall(((a+b)/2, -2.27, (T+1.38)/2), (b-a, .36, 1.38-T), 7+i) for i, (a, b) in enumerate(zip(zone[::2], zone[1::2]))]; wall((0, -2.27, (1.38+LIP)/2), (2*W2, .36, LIP-1.38), 12)
    # Iron capping, ribs and tie rods.
    tint(.80, STEEL); box(COAT, (0, 1.70, TOP2+.06), (2*W2+.10, .52, .12)); [box(COAT, (s*(W2-.20), -.36, TOP2+.06), (.52, 3.72, .12)) for s in (-1, 1)]; box(COAT, (0, -2.27, LIP+.06), (2*W2+.10, .48, .12))
    if near(): tint(.5); [box(IRON, (x, y, z), (.05, .05, .04)) for x in [-4.5+.75*i for i in range(13)] for y, z in ((1.50, TOP2+.13), (1.90, TOP2+.13), (-2.10, LIP+.13), (-2.44, LIP+.13))]; [box(IRON, (s*(W2-.20)+d, y, TOP2+.13), (.05, .05, .04)) for s in (-1, 1) for d in (-.19, .19) for y in (-1.9, -1.1, -.3, .5, 1.2)]
    for x in (-4.62, -1.52, 1.52, 4.62): rib(x, -2.54, LIP+.22)
    for y in (-2.05, -.85, .40, 1.62): [rib(s*(W2+.05), y, TOP2, .16) for s in (-1, 1)]
    for x in (-1.52, 1.52):
        with spot((x, 0, 3.10), 'Y'): tint(.7); rev(IRON, [(-2.50, 0), (-2.50, .035), (1.95, .035), (1.95, 0)], 8)
        tint(.6); far() or [box(IRON, (x, y, 3.10), (.24, .05, .24)) for y in (-2.47, 1.925)]
    # Gates: a frame, a plate that slides up, and a long lever.
    for x in GATES:
        tint(.62); [box(IRON, (x+s*.66, -2.50, 1.375), (.14, .12, 2.45)) for s in (-1, 1)]; box(IRON, (x, -2.50, 2.60), (1.46, .14, .14)); tint(.95, '4a5257'); box(PAINT, (x, -2.49, 1.60), (1.18, .05, 1.10)); tint(.6); far() or [box(IRON, (x, -2.53, z), (1.18, .04, .07)) for z in (1.12, 1.60, 2.08)]
        tint(.95, SIGN); bar(COAT, (x-.10, -2.62, 2.00), (x+1.02, -2.70, 2.95), .06, .05); tint(.5); box(IRON, (x+.02, -2.60, 2.08), (.14, .14, .14)); far() or bar(IRON, (x, -2.58, 2.06), (x, -2.55, 1.60), .035)
    trough(-2.30, PAINT, '4a5257'); incline()
def tub(p, pitch=0., tilt=0.):
    """A steel tub on four small wheels; `tilt` tips its body south, over the wall."""
    with placed(Matrix.Translation(V(p)) @ Matrix.Rotation(-pitch, 4, 'Y')):
        tint(.55); box(IRON, (0, 0, .22), (.98, .44, .09))
        for x in (-.32, .32):
            for s in (-1, 1):
                with spot((x, s*.34, .13), 'Y'): tint(.5); rev(IRON, [(-.035, 0), (-.035, .13), (.035, .13), (.035, 0)], 14)
            tint(.5); far() or bar(IRON, (x, -.34, .13), (x, .34, .13), .05)
        with placed(Matrix.Translation(V((0, -.28, .30))) @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Translation(V((0, .28, 0)))):
            tint(.88, GREEN); n = [(x*.44, y*.26, 0) for x, y in SQUARE]; o = [(x*.60, y*.40, .56) for x, y in SQUARE]; g.hexa(PAINT, n+o); tint(.7, GREEN); far() or [bar(PAINT, a, b, .07) for a, b in zip(o, o[1:]+o[:1])]; goods(-.54, .54, -.34, .34, lambda x, y: .62-.4*(x*x+y*y), 24, .08, 6)
def incline():
    end = V((4.88, TRACK, UPPER)); up = math.atan2(KNEE.z-FOOT.z, KNEE.x-FOOT.x); normal = V((-math.sin(up), 0, math.cos(up)))
    for s in (-1, 1):
        o = V((0, s*.34, 0)); tint(.95); [bar(ZINC, a+o, b+o, .06, .08) for a, b in ((FOOT, KNEE), (KNEE, end))]; tint(.72); [ibeam(IRON, a+o-UP*.22, b+o-UP*.22, .20, .10, .02) for a, b in ((FOOT+V((.2, 0, .1)), KNEE), (KNEE, end))]
    r = random.Random(4); tint(.7); n = 15 if not far() else 0
    for i in range(n): p = FOOT.lerp(KNEE, (i+.5)/n)-normal*.07; tint(r.uniform(.55, .85)); bar(WOOD, p+V((0, -.46, 0)), p+V((0, .46, 0)), .16, .07)
    planks(KNEE.x+.05, 4.90, TRACK-.46, TRACK+.50, UPPER-.06, 'y', .22, .05, WOOD, 6)
    for x in (-3.3, -1.7, -.1, 1.6, 3.15, 4.7):
        z = min(UPPER, FOOT.z+(x-FOOT.x)*math.tan(up))-.33
        for s in (-1, 1): tint(.78); ibeam(IRON, (x, TRACK+s*.36, T), (x, TRACK+s*.36, z), .15, .14, .02); tint(.6); near() and box(CON, (x, TRACK+s*.36, T+.03), (.30, .28, .06))
        tint(.65); [bar(IRON, (x, TRACK-.36, k), (x, TRACK+.36, k), .06) for k in ([z-.12] if z < 1.6 else [z-.12, z*.5])]; z > 2 and not far() and bar(IRON, (x, TRACK-.36, z*.5), (x, TRACK+.36, z-.12), .045)
    if not far(): tint(.65); [bar(IRON, (a, TRACK+.36, T+.3), (b, TRACK+.36, z), .05) for a, b, z in ((-.1, 1.6, 5.6), (3.15, 1.6, 5.6), (3.15, 4.7, 5.6))]
    tub(FOOT.lerp(KNEE, .33)+normal*.04, up); tub((2.75, TRACK, UPPER+.04), 0, .85)
    # The winch at the end, a drum on two frames with a crank wheel, and its rope to the tub on the slope.
    c = V((4.45, TRACK, UPPER+.72)); [(tint(.7), bar(IRON, (c.x+d, TRACK+s*.40, UPPER), (c.x, TRACK+s*.40, c.z+.06), .09)) for s in (-1, 1) for d in (-.30, .30)]
    with spot(c, 'Y'): tint(.8); rev(WOOD, [(-.36, 0), (-.36, .27), (-.30, .27), (-.30, .18), (.30, .18), (.30, .27), (.36, .27), (.36, 0)], 18); tint(.95, '9a8258'); rev(COAT, [(-.29, .18), (-.27, .215), (.27, .215), (.29, .18)], 18)
    with spot((c.x, TRACK-.52, c.z), 'Y'): tint(.65); handwheel(.40, 4, IRON, .028) if not far() else rev(IRON, [(-.03, .3), (-.03, .4), (.03, .4), (.03, .3)], 12)
    tint(.5); bar(IRON, (c.x, TRACK-.54, c.z), (c.x, TRACK+.44, c.z), .06); tint(.9, '9a8258'); a = KNEE+V((-.05, .08, .30)); far() or [bar(COAT, p, q, .03) for p, q in ((c+V((-.05, .08, .20)), a), (a, FOOT.lerp(KNEE, .33)+normal*.36+V((.4, .08, .35))))]
    with spot(KNEE+V((-.05, 0, .20)), 'Y'): tint(.6); rev(IRON, [(-.16, 0), (-.16, .10), (.16, .10), (.16, 0)], 12)
    handrail([(KNEE.x+.1, 2.93, UPPER-.04), (4.92, 2.93, UPPER-.04), (4.92, 2.00, UPPER-.04)])
def bunker_goods():
    f = ridge(2.8, 5.55, .22, .50); goods(-W2+.41, W2-.41, -2.08, 1.49, lambda x, y: min(f(x, 1.5-y), 3.45+(y+2.08)*.85), 1000, .14)
def bunker_spill():
    for x in (GATES[0], GATES[2]): goods(x-.58, x+.58, -2.97, -2.15, lambda a, b, x=x: max(T-.02, 1.02-(-2.15-b)*1.35-.55*(a-x)**2), 60, .11, 8)
    trough_load(-2.20)


# ------------------------------------------------------------------ grade 3: concrete on legs
# A lorry's cab is 3.4 m wide and 4.1 m high (assets/vehicles). The lane below the store runs east to west through the middle of the
# plot, 3.6 m wide and 4.3 m high at grades 3 and 4; nothing but the loading sleeves may come into it.
LANE, CLEAR, THIN = 1.80, 4.30, .04   # half the lane's width, its height, and a slab low enough to drive on to
X0, X1, Y0, Y1, UNDER, FLOOR, RIM = -3.02, 4.66, -2.60, 2.60, 5.30, 5.65, 10.35; LEGS_X, LEGS_Y = (-2.66, .82, 4.30), (-2.27, 2.27); MOUTHS = (-1.75, .82, 3.39); GATE = 4.40
def low_slab(dirt):
    global T
    T = THIN; slab(T, dirt)
def groups(lo, hi, step): n = max(1, round((hi-lo)/step)); return [(lo+(hi-lo)*i/n, lo+(hi-lo)*(i+1)/n) for i in range(n)]
def buttress(p, out, z0, z1, wide, deep):
    """A concrete rib with slanted cheeks. The cheeks and the root are darker than the face, so it stands out in the shade too."""
    p, out = V(p), V(out); u = UP.cross(out)
    def strip(a, b, c0, c1): # Between two lines up the rib, each (across, out), with their own shades.
        n = 1 if far() else 6; pts, cols = [], []
        for i in range(n+1):
            z = z0+(z1-z0)*i/n; k = 1-.28*max(0, (i/n-.7)/.3)
            for (x, d), c in ((a, c0), (b, c1)): pts.append(p+u*x+out*d+UP*z); c *= k*rnd.uniform(.95, 1); cols.append([c, c*.98, c*.94])
        quads = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; nrm = (pts[1]-pts[0]).cross(pts[3]-pts[0]); side = out if abs(a[1]-b[1]) < .01 else u*(1 if a[0]+b[0] > 0 else -1)
        faces(CON, pts, quads if nrm.dot(side) > 0 else [q[::-1] for q in quads], False, cols)
    h, f, e = wide/2, wide*.31, .035
    for s in (-1, 1): strip((s*h, -.02), (s*(f+e), deep-e), .34, .66); far() or strip((s*(f+e), deep-e), (s*f, deep), 1, 1)
    strip((-f, deep), (f, deep), .93, .93)
def shuttered(p, along, out, z0, z1, seed):
    """A sunk panel of concrete cast against rough boards: every course stands out by a different amount and throws a line of shadow. Soot runs down it."""
    r = random.Random(seed); p, along, out = V(p), V(along), V(out); L = along.length; u = along/L; n = 1 if far() else round(L/(.24 if near() else .5)); rows = groups(z0, z1, .30 if near() else .62 if not far() else 9)
    run = [max(0, r.gauss(.06, .20)) for _ in range(n+1)]; reach = [r.uniform(.3, 1.2) for _ in range(n+1)]
    for k, (a, b) in enumerate(rows):
        d = 0 if far() else r.choice((.0, .025, .05, .075)); e = .0 if far() else .016; tone = r.choice((.60, .68, .76))+r.uniform(-.03, .03); pts, cols = [], []
        for z, o in ((a+e, -.02), (a+e, d), (b-e, d), (b-e, -.02)):
            for i in range(n+1): pts.append(p+u*(L*i/n)+out*o+UP*z); t = (z1-z)/(z1-z0); x = min(i, n-i)*L/n; c = tone*(1-min(.55, run[i]*max(0, 1-t/reach[i])*1.6))*(1-.62*max(0, 1-(z1-z)/.75)**1.3)*(1-.45*max(0, 1-x/.32))*(1-.2*max(0, 1-(z-z0)/.3))*(.5 if o < 0 else 1); cols.append([c, c*.98, c*.94])
        w = n+1; quads = [(q*w+i, q*w+i+1, (q+1)*w+i+1, (q+1)*w+i) for q in range(3) for i in range(n)]; f = quads[0]; nrm = (pts[quads[n][1]]-pts[quads[n][0]]).cross(pts[quads[n][2]]-pts[quads[n][0]]).dot(out)
        faces(CON, pts, quads if nrm > 0 else [q[::-1] for q in quads], False, cols)
    tint(.16); box(CON, p+along/2+UP*(z0+z1)/2-out*.03, (abs(along.x)+.02, abs(along.y)+.02, z1-z0) if abs(along.x) > abs(along.y) else (.02, abs(along.y), z1-z0))
    if near(): # The holes the shutters were bolted through.
        tint(.16)
        for x in (.22, .78):
            for z in (.18, .5, .82): c = p+along*x+UP*(z0+(z1-z0)*z)+out*.062; g.hexa(CON, [c+u*a*.035+UP*b*.035+out*o for o in (-.01, 0) for a, b in SQUARE])
def leg(x, y, sx, sy):
    """A leg with cut corners that widens under the floor it carries, in three pours on a stepped foot."""
    def ring(z, h, cut): return [(x+a, y+b, z) for a, b in ((h, -h+cut), (h, h-cut), (h-cut, h), (-h+cut, h), (-h, h-cut), (-h, -h+cut), (-h+cut, -h), (h-cut, -h))]
    def rise(z0, h0, z1, h1, v): tint(v); TINT[2] = v*.95; faces(CON, ring(z0, h0, .075)+ring(z1, h1, .075), [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]+[tuple(range(8, 16))])
    top = UNDER-.62; tint(.72); box(CON, (x, y, T+.11), (.78, .78, .22)); tint(.90); far() or box(CON, (x, y, T+.27), (.66, .66, .10)); z = T+.32
    for k in range(3 if not far() else 1): n = 3 if not far() else 1; a, b = z+(top-z)*k/n, z+(top-z)*(k+1)/n; rise(a, .255, b-.045, .255, (.80, .96, .86)[k % 3]); far() or rise(b-.045, .225, b, .225, .26)
    rise(top, .255, UNDER-.22, .375, .66); rise(UNDER-.22, .375, UNDER, .375, .95)
def raised():
    low_slab(lambda x, y: max([.62*near_to((m, .1), 1.4)(x, y) for m in MOUTHS]+[.6*near_to((0, -2.6), 1.0)(x, y), .34*max(max(0, 1-abs(y-k*1.0)/.35) for k in (-1, 1)), .10+.10*math.sin(x*1.4)*math.sin(y*1.7)]))
    [leg(x, y, 0, 0) for x in LEGS_X for y in LEGS_Y]
    mx, my, lx, ly = (X0+X1)/2, (Y0+Y1)/2, X1-X0, Y1-Y0; tint(.60); box(CON, (mx, my, (UNDER+FLOOR)/2), (lx-.1, ly-.1, FLOOR-UNDER)); tint(.62); [box(CON, (mx, k, (FLOOR+RIM)/2), (lx-.1, .20, RIM-FLOOR)) for k in (Y0+.15, Y1-.15)]; [box(CON, (k, my, (FLOOR+RIM)/2), (.20, ly-.4, RIM-FLOOR)) for k in (X0+.15, X1-.15)]
    # Beams round the foot and the rim, ribs between them, sunk panels between the ribs.
    lo, hi = UNDER+.46, RIM-.42
    for y, s in ((Y0, -1), (Y1, 1)):
        out = V((0, s, 0)); tint(.90); box(CON, (mx, y+s*.08, (UNDER+lo)/2), (lx+.50, .40, lo-UNDER)); tint(.97); box(CON, (mx, y+s*.08, (hi+RIM)/2), (lx+.50, .40, RIM-hi)); bays = groups(X0, X1, 1.92)
        for i, (a, b) in enumerate(bays): shuttered((a, y, 0), (b-a, 0, 0), out, lo, hi, 70+i+9*s)
        [buttress((x, y, 0), out, lo-.02, hi+.02, .56, .34) for x in [a for a, _ in bays[1:]]]
    for x, s in ((X0, -1), (X1, 1)):
        out = V((s, 0, 0)); tint(.88); box(CON, (x+s*.06, my, (UNDER+lo)/2), (.32, ly+.2, lo-UNDER)); tint(.95); box(CON, (x+s*.06, my, (hi+RIM)/2), (.32, ly+.2, RIM-hi)); bays = groups(Y0, Y1, 1.75)
        for i, (a, b) in enumerate(bays): shuttered((x, a, 0), (0, b-a, 0), out, lo, hi, 90+i+9*s)
        [buttress((x, y, 0), out, lo-.02, hi+.02, .50, .28) for y in [a for a, _ in bays[1:]]]
    for x, s in ((X0, -1), (X1, 1)): # Corner piers.
        for y, t in ((Y0, -1), (Y1, 1)): tint(.93); box(CON, (x-s*.09, y-t*.06, (lo+hi)/2), (.62, .66, hi-lo+.04))
    tint(.92, STEEL); [box(COAT, (mx, y, RIM+.06), (lx+.56, .50, .14)) for y in (Y0-.06, Y1+.06)]; [box(COAT, (x, my, RIM+.06), (.48, ly+.4, .14)) for x in (X0-.02, X1+.02)]
    for x in LEGS_X: # Steel straps over the foot beam above every leg.
        for y, s in ((Y0-.27, -1), (Y1+.27, 1)): c = max(X0+.22, min(X1-.22, x)); tint(.80, STEEL); box(COAT, (c, y-s*.01, UNDER+.23), (.50, .05, .36)); nuts((c, y+s*.02, UNDER+.23), .36, .22, 'y')
    tint(.20); box(CON, (mx, my, FLOOR+.03), (lx-.5, ly-.5, .04))
    for x in MOUTHS: # Steel hoppers, each with a slide gate and its hand wheel, all above the lane.
        tint(.80, SLATE); g.hexa(COAT, [(x+a*s, b*s*1.35, z) for z, s in ((GATE+.18, .30), (UNDER+.02, 1.02)) for a, b in SQUARE]); tint(.9, STEEL); box(COAT, (x, 0, GATE+.10), (.86, .90, .17)); tint(.6); bar(ZINC, (x, -.44, GATE+.16), (x, -1.12, GATE+.16), .06)
        with spot((x, -1.14, GATE+.16), 'Y'): tint(.95, SIGN); g.torus(COAT, (0, 0), 0, .15, .022, 20, 6) if not far() else None
    downpipe(UNDER+.05); elevator3()
    # Up to a railed look-out at the front corner.
    x, y = X0-.62, Y0+.42; ladder(x, y-.12, T, RIM+.95); tint(.85, STEEL); box(COAT, (x, y+.52, RIM-.12), (.86, .98, .07)); [bar(COAT, (X0-.05, y+.52+s*.36, RIM-.95), (x-.36, y+.52+s*.36, RIM-.18), .07) for s in (-1, 1)]
    handrail([(x+.26, y+.06, RIM-.08), (x+.40, y+.06, RIM-.08)]); handrail([(x-.26, y+.06, RIM-.08), (x-.42, y+.06, RIM-.08), (x-.42, y+.98, RIM-.08), (x+.38, y+.98, RIM-.08)]); tint(.8, STEEL); [bar(COAT, (x+.1, y-.12, z), (X0+.05, y-.12, z), .05) for z in (6.0, 8.2)]
def downpipe(z1, m=COAT, hue=SLATE):
    """From its own small mouth at the front of the store, straight down to the trough: it stays out of the lane."""
    y = -2.12; tint(.86, hue); tube(m, [(0, y, 1.10), (0, y, z1)], .17, 14); tint(.7, STEEL); far() or [box(COAT, (0, y, z), (.42, .42, .07)) for z in (1.16, (1.1+z1)/2, z1-.30)]; g.hexa(m, [(a*s, y+b*s*.62, z) for z, s in ((z1-.26, .18), (z1, .40)) for a, b in SQUARE]); trough(-LANE-.08, m, hue)
def boot(x, y, w, d, hue):
    """An elevator's foot, clear of the lane, with the short trough that brings goods in from the west edge."""
    tint(.92, hue); box(COAT, (x, 2.385, T+.66), (w+.24, 1.09, 1.32)); tint(.7, hue); far() or [box(COAT, (x, 2.385, z), (w+.30, 1.13, .06)) for z in (T+.04, T+1.32)]
    tint(.8, hue); e = x-w/2-.12; box(COAT, ((-5+e)/2, 2.16, .96), (e+5, .62, .04)); [box(COAT, ((-5+e)/2, 2.16+s*.31, 1.06), (e+5, .035, .22)) for s in (-1, 1)]
def elevator3():
    x, y, w, d, top = -4.16, 2.36, .86, .92, 12.05; boot(x, y, w, d, STEEL); plates(COAT, SLATE, x, y, T+1.32, top, w, d, 0, 1.7, 9, .95, 5); tint(.85, STEEL); far() or [box(COAT, (x, y, T+1.32+(top-T-1.32)*i/7), (w+.10, d+.10, .07)) for i in range(1, 7)]
    tint(.92, STEEL); g.hexa(COAT, [(x+a*(w/2+s), y+b*(d/2+s), z) for z, s in ((top, .02), (top+.28, .14)) for a, b in SQUARE]); box(COAT, (x, y, top+.66), (w+.28, d+.28, .76)); tint(.72, STEEL); box(COAT, (x, y, top+1.07), (w+.34, d+.34, .07)); tint(.95, SIGN); box(COAT, (x, y-.80, top+.60), (.46, .40, .42)); tint(.55); far() or box(ZINC, (x, y-1.04, top+.60), (.34, .10, .34))
    a, b, c = V((x+.50, y, top+.42)), V((X0+1.15, y-.75, RIM+1.02)), V((X0+1.28, y-.82, RIM+.62)); tint(.90, SLATE); tube(COAT, [a, b, c], .24, 14); tint(.75, STEEL); far() or bar(COAT, a, a+(b-a).normalized()*.10, .60)
    tint(.8, STEEL); [bar(COAT, (x+w/2, y+s*.3, z), (X0+.02, y+s*.3 if y+s*.3 < Y1 else Y1-.06, z), .07) for s in (-1, 1) for z in (6.4, 9.6)]
def raised_goods():
    f = cones((-1.5, .4, RIM+.62, .46), (1.5, .2, RIM+.75, .46), (3.1, -.2, RIM+.40, .5)); goods(X0+.27, X1-.27, Y0+.27, Y1-.27, lambda x, y: max(RIM-.85, min(f(x, y), RIM-.30+1.1*min(x-X0-.25, X1-.25-x, y-Y0-.25, Y1-.25-y))), 620, .16)
def raised_spill(): trough_load(-LANE-.12)
def sleeve():
    """A loading sleeve one metre long, hanging from its origin; the game stretches it down to the vehicle."""
    tint(.62); n = 12 if near() else 4; rev(BLACK, [(-i/n, .25 if i % 2 else .20) for i in range(n, -1, -1)] if not far() else [(-1, .22), (0, .22)], 18)
def stream():
    """What falls out of it, one metre long."""
    tint(.62); n = 8; k = 10; r = random.Random(4); rr = [[r.uniform(.10, .15) for _ in range(k)] for _ in range(n+1)]
    pts = [(rr[j][i % k]*math.cos(math.tau*i/k), rr[j][i % k]*math.sin(math.tau*i/k), -j/n) for j in range(n+1) for i in range(k+1)]; cols = [[c]*3 for c in [r.uniform(.25, .8) for _ in pts]]
    faces(GOODS, pts, [(j*(k+1)+i, (j+1)*(k+1)+i, (j+1)*(k+1)+i+1, j*(k+1)+i+1) for j in range(n) for i in range(k)], False, cols, [(i/k, j/n) for j in range(n+1) for i in range(k+1)])


# ------------------------------------------------------------------ grade 4: closed bins
BINS, BW, BD, EDGE = (-1.52, 2.74), 4.14, 5.30, .48; B0, B1 = 5.70, 11.75; GLAZE = (.52, 6.45, 11.0)   # the window: width, foot, top
def hatch(x, y, z):
    with spot((x, y, z)): tint(.8, TEAL); rev(COAT, [(0, .46), (.10, .46), (.10, .40)], 26); tint(.92, PALE); rev(COAT, [(.09, .47), (.14, .45), (.20, .28), (.22, 0)], 26); tint(.6, STEEL); box(COAT, (0, .48, .11), (.34, .10, .10))
def bins():
    low_slab(lambda x, y: max([.45*near_to((b, .1), 1.5)(x, y) for b in BINS]+[.5*near_to((0, -2.6), 1.0)(x, y), .30*max(max(0, 1-abs(y-k*1.0)/.35) for k in (-1, 1)), .05+.07*math.sin(x*1.4)*math.sin(y*1.7)]))
    for i, x in enumerate(BINS):
        plates(COAT, PALE, x, 0, B0, B1, BW, BD, EDGE, 1.55, 1.12, .84, 20+i); a, b, c = BW/2, BD/2, EDGE; q = lambda s: [(x+p*s, k*s) for p, k in ((a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b), (a-c, -b))]
        tint(.84, PALE); lo, hi = [(p, k, B1) for p, k in q(1.)], [(x+(p-x)*.80, k*.84, B1+.42) for p, k in q(1.)]; faces(COAT, lo+hi, [(j, (j+1) % 8, 8+(j+1) % 8, 8+j) for j in range(8)]); tint(.80, PALE); faces(COAT, hi, [tuple(range(8))]); top_ = B1+.42; r_ = random.Random(40+i)
        if not far(): # The lid: fitted panels, a round hatch, a breather and a rough strip to walk on along the rail.
            for u in range(2):
                for v_ in range(4): tint(r_.uniform(.70, .84), PALE); box(COAT, (x+(u-.5)*1.42, -1.62+1.0*v_, top_+.008), (1.39, .97, .024))
            tint(.42, STEEL); box(COAT, (x, -1.86, top_+.024), (2.86, .44, .02)); hatch(x-.62, -.42, top_+.02)
            tint(.85, STEEL); rod_at = V((x+.85, .55, top_)); tube(COAT, [rod_at, rod_at+UP*.42, rod_at+V((.0, -.12, .52)), rod_at+V((0, -.24, .40))], .075, 12, .05)
        for z, h, o, hue in ((B0-.05, .34, .05, TEAL), (B1-.06, .10, .025, PALE)): tint(.84, hue); r = [(x+(p-x)*(1+o/a), k*(1+o/b)) for p, k in q(1.)]; faces(COAT, [(*p, e) for e in (z, z+h) for p in r]+[(*p, e) for e in (z, z+h) for p in q(.98)], [(j, (j+1) % 8, 8+(j+1) % 8, 8+j) for j in range(8)]+[(8+j, 8+(j+1) % 8, 24+(j+1) % 8, 24+j) for j in range(8)]+[(16+j, 16+(j+1) % 8, (j+1) % 8, j) for j in range(8)])
        w, z0, z1 = GLAZE; f = -b; tint(.9, STEEL); [box(COAT, (x+s*(w/2+.05), f-.05, (z0+z1)/2), (.10, .16, z1-z0+.2)) for s in (-1, 1)]; [box(COAT, (x, f-.05, z), (w+.2, .16, .10)) for z in (z0-.05, z1+.05)]; tint(.06); box(BLACK, (x, f+.0, (z0+z1)/2), (w, .06, z1-z0)); tint(.8, STEEL); far() or [box(COAT, (x, f-.10, z0+(z1-z0)*j/4), (w, .04, .05)) for j in (1, 2, 3)]
        tint(.70); g.hexa(GALV, [(x+u*s, v*k, z) for z, s, k in ((GATE+.18, .34, .34), (B0-.04, 1.72, 1.9)) for u, v in SQUARE]); tint(.85, STEEL); box(COAT, (x, 0, GATE+.10), (.90, .90, .17))
        tint(.88, STEEL); leg = lambda s: -.68 if i == 0 and s > 0 else x+s*(a-.32); [(box(COAT, (leg(s), k*(b-.32), (T+B0)/2), (.26, .26, B0-T)), box(COAT, (leg(s), k*(b-.32), T+.04), (.50, .50, .08))) for s, k in SQUARE] # One leg stands back from the trough.
        [bar(COAT, (leg(-s), b-.32, T+.4), (leg(s), b-.32, B0-.3), .08) for s in (-1, 1)]; box(COAT, (x, b-.32, B0-.18), (BW-.5, .20, .22)); box(COAT, (x, -b+.32, B0-.18), (BW-.5, .20, .22))
    downpipe(B0-.02, GALV, 'a9b0af'); filling()
def filling():
    x, y, w, d, top = -4.28, 2.36, .80, .92, 13.0; boot(x, y, w, d, STEEL); plates(GALV, 'c9cdcb', x, y, T+1.32, top, w, d, 0, 1.5, 9, .9, 6); tint(.8); far() or [box(GALV, (x, y, T+1.32+(top-T-1.32)*i/7), (w+.08, d+.08, .06)) for i in range(1, 7)]
    tint(.95, TEAL); g.hexa(COAT, [(x+a*(w/2+s), y+b*(d/2+s), z) for z, s in ((top, .02), (top+.22, .14)) for a, b in SQUARE]); box(COAT, (x, y, top+.56), (w+.28, d+.28, .70)); tint(.8, TEAL); box(COAT, (x, y, top+.94), (w+.36, d+.36, .06)); tint(.85, STEEL); box(COAT, (x, y-.72, top+.5), (.42, .34, .38))
    # The covered conveyor over both roofs, and its feet and spouts.
    e = 4.35; z = B1+.98; y = 2.0; tint(.88); box(GALV, ((x+e)/2+.25, y, z), (e-x-.5, .74, .56)); tint(.75); box(GALV, ((x+e)/2+.25, y, z+.31), (e-x-.46, .84, .06)); tint(.95, TEAL); box(COAT, (e+.12, y, z), (.36, .82, .64))
    for i in range(6 if not far() else 0): tint(.7); box(GALV, (x+1.0+1.4*i, y, z), (.07, .82, .62)); tint(.8); near() and box(GALV, (x+1.7+1.4*i, y, z+.36), (.50, .40, .05))
    for b in BINS: tint(.85, STEEL); box(COAT, (b, y-.02, B1+.54), (.62, .60, .36)); [bar(COAT, (b+s*1.2, y, B1+.38), (b+s*1.2, y, z-.26), .12) for s in (-1, 1)]
    h = B1+.40; lo, hi, s, n = BINS[0]-1.62, BINS[1]+1.62, -2.18, 1.28; handrail([(lo, n, h), (lo, s, h), (hi, s, h)]); handrail([(hi, -1.62, h), (hi, n, h)]); [bar(COAT, (k, s, h-.40), (k, s, h+.05), .045) for k in (lo, hi)]; tint(.8, STEEL); box(COAT, (4.44, -1.92, h-.02), (.78, .60, .05)); tint(.8, STEEL); far() or box(COAT, ((BINS[0]+BINS[1])/2, -1.2, h+.02), (1.1, .8, .05))
    ladder(4.93, -2.12, T, B1+1.35, 'y'); tint(.95, SIGN); [bar(COAT, (4.93, -2.12+s*.23, k), (4.80 if s > 0 else 4.60, -2.12+s*.23, k), .04) for s in (-1, 1) for k in (6.4, 8.4, 10.4)]
    tint(.96, PALE); box(COAT, (-4.35, -2.4, T+.88), (.72, .46, 1.70)); tint(.8, STEEL); box(COAT, (-4.35, -2.4, T+.05), (.80, .54, .10)); tint(.2); box(BLACK, (-4.35, -2.64, T+1.30), (.46, .03, .34)); tint(.9, TEAL); far() or box(COAT, (-4.35, -2.64, T+.98), (.46, .03, .06))
def bins_goods():
    """What the windows show; its foot is the node's origin, so that the game can lower it."""
    w, z0, z1 = GLAZE; r = random.Random(2); n = 4 if near() else 3 if not far() else 1; m = 32 if near() else 14 if not far() else 1
    for x in BINS:
        pts, cols = [], []
        for j in range(m+1):
            for i in range(n+1): pts.append((x-w/2+w*i/n, -BD/2-.035-(r.uniform(0, .035) if n > 1 else 0), (z1-z0)*j/m)); c = r.uniform(.42, .85); cols.append([c]*3)
        faces(GOODS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
        for _ in range(110 if near() else 0): stone(V((x+r.uniform(-w/2+.05, w/2-.05), -BD/2-.035, r.uniform(.05, z1-z0-.05))), .055*r.uniform(.6, 1.1), r, GOODS, 2.2)

ID = Matrix.Identity(4)
def loading(xs): return [q for i, x in enumerate(xs) for q in ((f'Sleeve{i}', None, at(x, 0, GATE), sleeve), (f'Stream{i}', None, at(x, 0, GATE), stream))]
STORES = {
    1: ([('Steel', None, ID, crib), ('Goods', None, ID, crib_goods), ('Spill', None, ID, crib_spill)], 6.2),
    2: ([('Steel', None, ID, bunker), ('Goods', None, ID, bunker_goods), ('Spill', None, ID, bunker_spill)], 8.2),
    3: ([('Steel', None, ID, raised), ('Goods', None, ID, raised_goods), ('Spill', None, ID, raised_spill)]+loading(MOUTHS), 13.6),
    4: ([('Steel', None, ID, bins), ('Goods', None, at(0, 0, GLAZE[1]), bins_goods), ('Spill', None, ID, raised_spill)]+loading(BINS), 14.6)}


def finishes(pictures):
    materials(pictures)
    for name in (COAT, GALV, GOODS, TIMBER): drum.material(name, (1., 1., 1.))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int, default=0); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    finishes(pictures)
    for grade, (parts, top) in STORES.items():
        if q.grade in (0, grade): export(parts, {}, (Path(q.output)/f'loose_store_g{grade}.glb').resolve(), pictures, (5., 3.), top)
