"""The grade 1 Cutter on its 16 x 10 m plot: a log rides a carriage past a large round saw. First draft, 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/round_saw_builder.py -- --output assets/buildings/cutter

How it works. Logs come in at the west edge (0.8 m) and roll down three skids on to the carriage. The carriage runs east on rails, pulled by a rope from
a hand winch, and the saw takes one board off the log's north side. The board travels with the log past the saw, over the saw's shaft, then falls flat on the
roller table, which slopes to the east edge (0.8 m). The carriage goes back for the next cut. An old tractor engine turns the saw by a flat belt; it
burns wood gas made from offcuts in the two drums beside it. A fan on the end of the saw's shaft sucks the sawdust from under the blade into a cyclone,
which drops it into a trough at the east edge (0.8 m).
Blender's axes: X east, Y north, Z up, metres. Lengths below count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T = .15; HALF = (8., 5.); PLOT_AT = Matrix.Translation(V((-8., -5., 0)))
SAW, FACE, SHAFT, BLADE = 8., 4.337, .77, .76      # where the saw stands, its plane, the height of its shaft and its radius
LOG, LONG, START = .36, 3.8, 2.9                    # the log's radius and length, and where the carriage starts
MID, AXIS_Y = 1.24, FACE-.257                       # the middle of the log
TABLE = .88
BARK, SAPWOOD = '6b4a33', 'c99a62'


def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def here(x, y, z=0.): return placed(Matrix.Translation(V((x, y, z))))
def log(a, b, r, seed=1, cut=None):
    """A log from a to b (both along X), rough bark outside and rings on its ends; `cut` leaves off all that lies north of that offset."""
    e = random.Random(seed); n = 18 if near() else 12 if not far() else 7; (x0, y, z), (x1, _, _) = a, b; bark, wood = lin(BARK, .95), lin(SAPWOOD, 1.); ring_ = []
    for i in range(n): t = math.tau*i/n; k = 1+(0 if far() else e.uniform(-.04, .04)); ring_.append((r*k*math.cos(t), r*k*math.sin(t)))
    if cut is not None: ring_ = [(min(u, cut), v) for u, v in ring_]
    pts = [(x, y+u, z+v) for x in (x0, x1) for u, v in ring_]; faces(CON, pts, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], cut is None, [[c*e.uniform(.72, 1.1) for c in bark] for _ in pts])
    if cut is not None: h = math.sqrt(r*r-cut*cut); tint(.95, SAPWOOD); g.hexa(CON, [(x, y+q, z+s*h) for q in (cut-.004, cut+.003) for x, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))])
    for x, s in ((x0, -1), (x1, 1)):
        for k, v in ((1., .8), (.80, 1.), (.45, .84)) if not far() else ((1., 1.),):
            q = [(x+s*.004*(2-k), y+u*k, z+w*k) for u, w in ring_]; tint(v, SAPWOOD); faces(CON, q, [tuple(range(n)) if s > 0 else tuple(reversed(range(n)))])
def board(L, w, t, x=0., y=0., z=0., v=1., m=CON): tint(v, SAPWOOD); box(m, (x, y, z), (L, w, t))
def bed(x0, x1, y, w, z0, z1, step=.42, legs=(), hue=RED):
    """A table of steel rollers between two rails."""
    z = lambda x: z0+(z1-z0)*(x-x0)/(x1-x0); tint(.72, hue); [bar(PAINT, (x0, y+s*(w/2+.05), z0-.08), (x1, y+s*(w/2+.05), z1-.08), .07, .16) for s in (-1, 1)]
    k = max(2, round((x1-x0)/(step if not far() else 1.3))); tint(.72)
    for i in range(k): x = x0+(x1-x0)*(i+.5)/k; tube(ZINC, [(x, y-w/2, z(x)-.055), (x, y+w/2, z(x)-.055)], .055, 10 if near() else 6)
    for x in legs: tint(.66, hue); [bar(PAINT, (x, y+s*(w/2+.05), T), (x, y+s*(w/2+.05), z(x)-.15), .09) for s in (-1, 1)]; far() or bar(PAINT, (x, y-w/2-.05, T+.18), (x, y+w/2+.05, T+.18), .06)
def pile(x0, x1, y0, y1, layers, seed=2, z0=T):
    """Boards stacked to dry, with laths between the layers."""
    e = random.Random(seed); tint(.6); [box(WOOD, (x, (y0+y1)/2, z0+.07), (.14, y1-y0, .14)) for x in (x0+.4, (x0+x1)/2, x1-.4)]; k = max(2, round((y1-y0)/.26))
    for j in range(layers):
        z = z0+.17+j*.075
        for i in range(k if not far() else 1): w = (y1-y0)/(k if not far() else 1); board(x1-x0-e.uniform(0, .12), w-.025, .05, (x0+x1)/2, y0+w*(i+.5), z, e.uniform(.78, 1.04))
        if near(): tint(.7); [box(WOOD, (x, (y0+y1)/2, z+.037), (.05, y1-y0, .025)) for x in (x0+.4, (x0+x1)/2, x1-.4)]


# ------------------------------------------------------------------ what moves
def blade(r=BLADE, teeth=30):
    """The saw, drawn round its shaft along Y; the plate is bright where it rubs in the wood."""
    with placed(AXIS['Y']):
        c, d = lin('c4c8c9', .95), lin('8d8a86', .8); rev(ZINC, [(-.006, 0), (-.006, r*.55), (-.006, r*.93), (.006, r*.93), (.006, r*.55), (.006, 0)], 48, [d, blend(d, STAIN, .3), c, c, blend(d, STAIN, .3), d]); tint(.62); rev(IRON, [(-.028, 0), (-.028, .13), (.028, .13), (.028, 0)], 20)
        n = teeth if near() else teeth//2 if not far() else 0; tint(.95, 'd0d3d4')
        for i in range(n):
            t, u = math.tau*i/n, math.tau*(i+.62)/n; p = [(r*.92*math.cos(t), r*.92*math.sin(t)), (r*.92*math.cos(u), r*.92*math.sin(u)), (r*math.cos(t), r*math.sin(t))]; q = [(a, b, z) for z in (-.009, .009) for a, b in p]
            faces(ZINC, q, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
        bolts(.03, .09, 6, .03)
def turning():
    """The saw with its shaft, belt pulley and the fan's wheel, seen from the saw's middle."""
    blade()
    with placed(AXIS['Y']): tint(.75); rev(IRON, [(.03, .045), (8.02-FACE, .045), (8.02-FACE, 0)], 12); pulley(6.30-FACE, .24)
def pulley(z, r, w=.20):
    tint(.72, RED); rev(PAINT, [(z-w/2, .05), (z-w/2, r-.03), (z-w/2+.01, r), (z+w/2-.01, r), (z+w/2, r-.03), (z+w/2, .05)], 28); tint(.35)
    for i in range(4 if not far() else 0): a = math.tau*i/4+.4; [box(BLACK, (r*.6*math.cos(a), r*.6*math.sin(a), z+s*(w/2+.002)), (r*.32, r*.32, .01), a) for s in (-1, 1)]
def engine_wheel():
    with placed(AXIS['Y']): pulley(0., .34); tint(.6); rev(IRON, [(.12, .06), (.40, .06), (.40, 0)], 12)
def carriage():
    """Drawn round the middle of its load: x along the track, y and z as in the plot."""
    L = 4.1; tint(.72, GREEN); [bar(PAINT, (-L/2, y, .53), (L/2, y, .53), .10, .16) for y in (3.60, 4.20)]
    for x in (-1.5, 0, 1.5):
        tint(.70); bar(RUST, (x, 3.50, .74), (x, 4.29, .74), .16, .26); tint(.82, GREEN); g.hexa(PAINT, [(x+u*.07, y, z) for z, q in ((.86, .20), (1.52, .10)) for u, y in ((-1, 3.50), (1, 3.50), (1, 3.50+q), (-1, 3.50+q))])
        tint(.6); far() or [bar(IRON, (x, 3.62, z), (x, AXIS_Y-.20, z), .05, .035) for z in (1.42,)]
    planks(-1.95, 1.95, 3.28, 3.50, .62, 'x', .11, .04, WOOD, 6)
    for x in (-1.6, 1.6):
        for y in (3.62, 4.20):
            with here(x, y, .355):
                with placed(AXIS['Y']): tint(.55); rev(IRON, [(-.05, 0), (-.05, .10), (.025, .10), (.025, .14), (.05, .14), (.05, 0)], 16)
    log((-LONG/2, AXIS_Y, MID), (LONG/2, AXIS_Y, MID), LOG, 3, .249)
def slice_(): board(LONG, .05, .50)
def belts():
    """The flat belt from the engine to the saw's shaft."""
    a, b = V((5.60, 6.30, .98)), V((SAW, 6.30, SHAFT)); r0, r1 = .345, .245; d = (b-a).normalized(); n = V((-d.z, 0, d.x)); tint(.55)
    for s in (-1, 1): bar(HIDE, a+n*s*r0, b+n*s*r1, .15, .016)
    k = 10 if near() else 5
    for c, r, s in ((a, r0, -1), (b, r1, 1)):
        q = [c+(n*math.cos(t)+d*s*math.sin(t))*r for t in (math.pi*i/k for i in range(k+1))]; [bar(HIDE, u, w, .15, .016) for u, w in zip(q, q[1:])]


# ------------------------------------------------------------------ what stands still
def track():
    for y in (3.62, 4.20): tint(.62); ibeam(RUST, (.7, y, .20), (14.0, y, .20), .10, .09)
    tint(.55); [bar(WOOD, (x, 3.36, T+.01), (x, 4.32, T+.01), .20, .05) for x in [.9+.82*i for i in range(16)] if abs(x-SAW) > .9]
    tint(.12); box(BLACK, (SAW, FACE, T+.004), (1.75, .16, .012)); tint(.6); [box(RUST, (SAW, FACE+s*.11, T+.02), (1.9, .06, .04)) for s in (-1, 1)]
    # A winch hauls the carriage by a rope that runs round a wheel at the far end.
    tint(.5); [bar(IRON, (.55, 3.90+q, .30), (14.35, 3.90+q, .30), .018) for q in (-.07, .07)]
    with here(.52, 3.9, .30): tint(.7); rev(IRON, [(-.03, 0), (-.03, .11), (.03, .11), (.03, 0)], 16)
    for y in (3.45, 4.35): tint(.7, BLUE); bar(PAINT, (14.35, y, T), (14.35, y, .95), .09, .30)
    with placed(Matrix.Translation(V((14.35, 3.9, .42))) @ AXIS['Y']): tint(.75); rev(WOOD, [(-.36, 0), (-.36, .13), (.36, .13), (.36, 0)], 18); tint(.6); [rev(RUST, [(z-.02, .10), (z-.02, .24), (z+.02, .24), (z+.02, .10)], 20) for z in (-.36, .36)]
    with placed(Matrix.Translation(V((14.35, 3.32, .85))) @ AXIS['-Y']): tint(.8); handwheel(.34, 5, RUST, .025)
def saw_frame():
    for y in (4.62, 5.95, 6.75, 7.55): # Bearings under the table and beyond it.
        top = .70; tint(.68, RED); g.hexa(PAINT, [(SAW+u*q, y+v*.06, z) for z, q in ((T, .26), (top, .13)) for u, v in SQUARE]); tint(.55); box(IRON, (SAW, y, SHAFT), (.24, .14, .17))
    bed(8.95, 16., 5.0, 1.0, TABLE, .80, .42, (9.1, 11.3, 13.5, 15.8)); tint(.70, RED); [bar(PAINT, (SAW-.05, y, .73), (9., y, .80), .07, .13) for y in (4.62, 5.55)]
    planks(SAW+.22, 8.93, 4.44, 5.52, .845, 'x', .20, .05, WOOD, 9)
    # The sawyer stands south of the track with a lever for the belt.
    planks(6.2, 7.7, 2.35, 3.15, T+.09, 'x', .2, .05, WOOD, 5); tint(.6); [box(WOOD, (x, 2.75, T+.04), (.10, .8, .06)) for x in (6.4, 7.5)]; tint(.66); bar(RUST, (7.45, 3.05, T), (7.45, 3.05, .75), .10); tint(.8, RED); tube(PAINT, [(7.45, 3.05, .7), (7.62, 3.0, 1.45)], .022, 8)
def deck():
    for x in (.75, 2.25, 3.75):
        tint(.62); ibeam(RUST, (x, 4.55, TABLE-.08), (x, 7.05, TABLE+.10), .16, .12); [bar(RUST, (x, y, T), (x, y, TABLE-.10), .10) for y in (4.7, 6.9)]; far() or bar(RUST, (x, 4.75, T+.1), (x, 6.85, TABLE-.15), .06)
        tint(.7); bar(RUST, (x, 7.05, TABLE), (x, 7.05, 1.55), .10)
    for i, y in enumerate((5.05, 5.78, 6.50)): log((.35+.06*i, y, TABLE+.02+.07*(y-4.6)/2.5+.34), (.35+.06*i+LONG-.1*i, y, TABLE+.02+.07*(y-4.6)/2.5+.34), .335-.01*i, 20+i)
def engine_block():
    """An old tractor engine on two beams, with its radiator; the pulley at its south end is a part of its own."""
    x, y0, y1 = 5.6, 6.72, 8.05; tint(.68); [bar(RUST, (x+s*.30, 6.15, T+.10), (x+s*.30, 8.60, T+.10), .14, .20) for s in (-1, 1)]; [bar(RUST, (x-.42, y, T+.03), (x+.42, y, T+.03), .16, .06) for y in (6.3, 7.4, 8.5)]
    tint(.82, GREEN); box(PAINT, (x, (y0+y1)/2, .78), (.46, y1-y0, .52)); tint(.70, GREEN); box(PAINT, (x, (y0+y1)/2+.05, 1.14), (.34, y1-y0-.14, .22)); tint(.6); box(IRON, (x, (y0+y1)/2, .46), (.36, y1-y0-.1, .16)); tint(.9, GREEN); box(PAINT, (x, (y0+y1)/2+.05, 1.29), (.24, y1-y0-.24, .09))
    if not far():
        for i in range(4): yy = y0+.24+.29*i; tint(.55); tube(RUST, [(x-.17, yy, 1.12), (x-.36, yy, 1.12)], .035, 8); box(IRON, (x+.20, yy, 1.18), (.07, .07, .16))
    tint(.6); tube(RUST, [(x-.36, y0+.2, 1.12), (x-.36, y1-.15, 1.12)], .055, 10); tube(RUST, [(x-.36, y0+.25, 1.12), (x-.36, y0+.25, 1.9)], .05, 10)   # the exhaust ends under the open front of the roof
    tint(.62); box(BLACK, (x, 8.36, .88), (.62, .10, .80)); tint(.75, GREEN); [box(PAINT, (x+s*.34, 8.36, .88), (.07, .16, .90)) for s in (-1, 1)]; box(PAINT, (x, 8.36, 1.36), (.75, .18, .12)); tint(.5); tube(BLACK, [(x, y1-.02, 1.2), (x, 8.32, 1.2)], .05, 8)
    with placed(Matrix.Translation(V((x, 8.17, .88))) @ AXIS['Y']): tint(.7, RED); [bar(PAINT, (0, 0, 0), (.30*math.cos(t), .30*math.sin(t), .02), .09, .015) for t in (.4+math.tau*i/6 for i in range(6))]
def engine():
    engine_block()
    # Wood gas: offcuts smoulder in the first drum, the second cools and cleans the gas.
    for px, h, r, hue in ((2.95, 1.75, .40, '4d4a47'), (4.05, 1.35, .32, BLUE)):
        with here(px, 8.75, T): tint(.7); rev(BRICKS, [(0, r+.12), (.16, r+.12), (.16, 0)], 24); shell([(.16, r), (.16+h*.5, r)], hue, 26, .9, stain=.5); shell([(.16+h*.5, r), (.16+h, r)], hue, 26, .95, stain=.4); tint(.62); [hoop(.16+h*q, r, .05, .025, RUST, 26) for q in (.02, .5, .98)]; rev(RUST, [(.16+h, r+.02), (.20+h, r+.02), (.27+h, r*.35), (.27+h, 0)], 26)
    tint(.6); box(IRON, (2.95, 8.335, .55), (.30, .05, .24)); tint(.66); tube(ZINC, [(3.33, 8.75, 1.38), (3.75, 8.75, 1.38)], .06, 10); tube(ZINC, [(4.36, 8.75, 1.1), (4.85, 8.75, 1.1), (4.85, 7.35, 1.1), (5.40, 7.35, 1.1)], .05, 10, .12)
    if not far(): e = random.Random(4); [tint(e.uniform(.7, 1.), SAPWOOD) or box(CON, (2.0+e.uniform(-.25, .25), 8.8+e.uniform(-.45, .45), T+.05+.07*(i % 5)), (e.uniform(.25, .45), .07, .05), e.uniform(0, 3)) for i in range(22 if near() else 8)]
    # Its roof.
    a, b, c, d = 1.55, 6.75, 7.30, 9.72
    for px in (a, (a+b)/2, b):
        for y, h in ((c, 3.15), (d, 2.60)): tint(.8); bar(WOOD, (px, y, T), (px, y, h), .15); tint(.7); box(CON, (px, y, T+.04), (.32, .32, .09))
    tint(.75); [bar(WOOD, (a-.15, y, h+.05), (b+.15, y, h+.05), .11, .15) for y, h in ((c, 3.15), (d, 2.60))]; cladding((a-.2, d+.13, 2.70), (0, c-d-.35, .62), (b-a+.4, 0, 0), .72, .6, 1., 5)
def dust():
    """Sucked from under the saw, blown into the cyclone, dropped into the trough."""
    tint(.70); box(ZINC, (SAW+.62, 4.62, .36), (.42, .34, .40)); tube(ZINC, [(SAW+.62, 4.7, .36), (SAW+.62, 8.75, .36), (SAW, 8.75, .36), (SAW, 8.75, .77), (SAW, 8.28, .77)], .12, 14, .16)
    with placed(Matrix.Translation(V((SAW, 8.10, .77))) @ AXIS['Y']): shell([(-.17, .52), (.17, .52)], BLUE, 32, .95, stain=.35); tint(.80, BLUE); [rev(PAINT, [(z, .52), (z, .10)] if z > 0 else [(z, .10), (z, .52)], 32) for z in (-.17, .17)]
    tint(.68, BLUE); [bar(PAINT, (SAW+s*.30, 8.1, T), (SAW+s*.30, 8.1, .45), .12, .30) for s in (-1, 1)]; box(PAINT, (SAW+.30, 8.10, 1.18), (.60, .32, .24))
    CX, CY, R = 13.3, 9.0, .72; tint(.72); tube(ZINC, [(SAW+.55, 8.1, 1.18), (10.9, 8.1, 1.18), (10.9, 8.1, 3.75), (10.9, CY+R-.17, 3.75), (CX, CY+R-.17, 3.75)], .13, 14, .22)
    with here(CX, CY):
        shell([(3.30, R), (4.10, R)], '8f9490', 36, .95, ZINC, .35); tint(.7); rev(RUST, [(4.10, R+.03), (4.14, R+.03), (4.32, .26), (4.32, .22)], 36); rev(ZINC, [(4.30, .22), (4.72, .22)], 18); rev(RUST, [(4.86, .40), (4.90, .40), (5.05, 0)], 22); [bar(RUST, (.2*math.cos(t), .2*math.sin(t), 4.7), (.2*math.cos(t), .2*math.sin(t), 4.92), .03) for t in (.5, 2.6, 4.7)]
        c = lin('8f9490', .9); rev(ZINC, [(1.45, .17), (3.30, R)], 36, [blend(c, STAIN, .5), c]); tint(.66); [hoop(z, r, .06, .03, RUST, 36) for z, r in ((3.30, R), (4.10, R), (2.35, .44))]; rev(ZINC, [(.98, .17), (1.45, .17)], 18)
        for s, u in SQUARE: tint(.70); bar(RUST, (s*.82, u*.62, T), (s*.62, u*.50, 3.45), .09); far() or bar(RUST, (s*.80, u*.60, .9), (-s*.70, u*.60, 2.6), .045)
        for u in (-1, 1): bar(RUST, (-.64, u*.55, 3.0), (.64, u*.55, 3.0), .07)
        for s in (-1, 1): bar(RUST, (s*.64, -.55, 3.0), (s*.64, .55, 3.0), .07)
    x0, x1 = 12.75, 16.; tint(.74); box(ZINC, ((x0+x1)/2, 9., .60), (x1-x0, .70, .04)); [box(ZINC, ((x0+x1)/2, 9.+s*.345, .73), (x1-x0, .03, .26)) for s in (-1, 1)]; box(ZINC, (x0+.015, 9., .73), (.03, .70, .26))
    for x in (12.95, 14.4, 15.85): tint(.62); box(RUST, (x, 9., .54), (.09, .84, .08)); [bar(RUST, (x, 9.+s*.37, T), (x, 9.+s*.37, .54), .07) for s in (-1, 1)]
    if not far():
        e = random.Random(7); n = 14; q = [(x0+.1+(x1-x0-.1)*i/n, 9.+s*.31, .66+(.16*math.exp(-((i/n-.17)/.12)**2) if s == 0 else 0)+e.uniform(0, .02)) for i in range(n+1) for s in (-1, 0, 1)]; tint(1., 'd2a970'); faces(CON, q, [(3*i+j, 3*i+3+j, 3*i+4+j, 3*i+1+j) for i in range(n) for j in range(2)], True)
def yard():
    # Logs that wait, sawn boards that dry, and a bench for frames and shingles.
    for i, (y, z) in enumerate(((.62, 0), (1.30, 0), (1.98, 0), (.96, 1), (1.64, 1), (1.30, 2))): log((.35+.05*i, y, T+.34+z*.58), (4.05+.05*i, y, T+.34+z*.58), .335, 40+i)
    tint(.6); [bar(WOOD, (x, .22+q, T), (x, .30+q*.9, .95), .10) for x in (.9, 3.4) for q in (0, 2.2)]
    pile(8.5, 12.1, .45, 1.55, 12, 2); pile(12.5, 15.7, .45, 1.55, 7, 3); pile(9.2, 12.9, 1.85, 2.75, 5, 4)
    planks(4.75, 7.35, .55, 1.45, 1.0, 'x', .22, .07, WOOD, 8); tint(.68); [bar(WOOD, (x, y, T), (x, y, .97), .11) for x in (4.9, 7.2) for y in (.65, 1.35)]; bar(WOOD, (4.9, 1., .42), (7.2, 1., .42), .09)
    for fx, lean in ((5.35, 0.), (6.55, 0.)): # Two window frames on the bench.
        for a, b in (((-.42, -.32), (.42, -.32)), ((.42, -.32), (.42, .32)), ((.42, .32), (-.42, .32)), ((-.42, .32), (-.42, -.32)), ((0, -.32), (0, .32))): tint(.98, SAPWOOD); bar(CON, (fx+a[0], 1.+a[1], 1.07), (fx+b[0], 1.+b[1], 1.07), .07, .06)
    e = random.Random(9)
    for i in range(26 if near() else 10 if not far() else 0): tint(e.uniform(.65, 1.), BARK if i % 3 else SAPWOOD); a = e.uniform(-.12, .12); box(CON, (14.1+e.uniform(-.3, .3), 2.4+e.uniform(-.35, .35), T+.04+.045*(i//4)), (e.uniform(1.6, 2.6), .14, .05), a)
    for x, y, hue in ((1.0, 9.35, RED), (.42, 8.95, GREEN)): barrel(x, y, hue, T)
# ------------------------------------------------------------------ grade 2: a lathe and a drill on one line shaft
SHOP_Y, OVER, HIGH = 1.30, 2.15, 3.05       # the lathe's middle, and where the line shaft runs
LATHE_X, DRILL_X, DRIVE_X = 5.72, 10.6, 12.85   # the pulleys on the shaft
def across(x, w, r, hue=RED):
    """A plain pulley that turns about X."""
    with placed(AXIS['X']): tint(.72, hue); rev(PAINT, [(x-w/2, 0), (x-w/2, r-.03), (x-w/2+.01, r), (x+w/2-.01, r), (x+w/2, r-.03), (x+w/2, 0)], 28)
def loop(x, a, b, r0, r1, w=.12):
    """A flat belt round two shafts along X; a and b are (y, z)."""
    a, b = V((x, *a)), V((x, *b)); d = (b-a).normalized(); n = V((0, -d.z, d.y)); tint(.55); [bar(HIDE, a+n*q*(r0+.01), b+n*q*(r1+.01), w, .014) for q in (-1, 1)]; k = 10 if near() else 5
    for c, r, q in ((a, r0+.01, -1), (b, r1+.01, 1)): p = [c+(n*math.cos(t)+d*q*math.sin(t))*r for t in (math.pi*i/k for i in range(k+1))]; [bar(HIDE, u, v, w, .014) for u, v in zip(p, p[1:])]
def line_shaft():
    """Drawn round its own middle line, x as in the plot."""
    with placed(AXIS['X']): tint(.65); rev(IRON, [(4.55, 0), (4.55, .045), (13.10, .045), (13.10, 0)], 12)
    for x, r in ((LATHE_X, .26), (DRILL_X, .22), (DRIVE_X, .44)):
        with placed(AXIS['X']): pulley(x, r, .18)
def chuck():
    """The spindle with its stepped pulley, the chuck and the shaft that is being turned."""
    with placed(AXIS['X']):
        tint(.72, RED); rev(PAINT, [(5.42, .05), (5.42, .17), (5.58, .17), (5.58, .21), (5.86, .21), (5.86, .14), (6.00, .14), (6.00, .05)], 28); tint(.6); rev(IRON, [(6.20, 0), (6.20, .20), (6.36, .20), (6.36, .06)], 28)
        tint(.95, 'c9cdce'); rev(ZINC, [(6.36, .085), (6.95, .085), (6.95, .115), (7.35, .115), (7.35, .075), (8.42, .075), (8.42, 0)], 20)
    for i in range(3 if not far() else 0): t = math.tau*i/3; tint(.5); box(IRON, (6.38, .12*math.cos(t), .12*math.sin(t)), (.10, .06, .06), 0)
def saddle():
    tint(.72, GREEN); box(PAINT, (0, SHOP_Y, .965), (.52, .74, .09)); box(PAINT, (0, SHOP_Y-.40, .80), (.46, .08, .34)); tint(.6); box(IRON, (0, SHOP_Y-.22, 1.07), (.22, .26, .12)); tint(.8); box(ZINC, (0, SHOP_Y-.17, 1.19), (.05, .15, .05)); far() or tube(IRON, [(.0, SHOP_Y-.44, .80), (.0, SHOP_Y-.52, .80)], .10, 14)
def drill_bit():
    """Drawn from the middle of the chuck."""
    tint(.6); rev(IRON, [(.0, .03), (.0, .07), (.16, .07), (.16, .045), (.62, .045), (.62, 0)], 16); tint(.95, 'c9cdce'); rev(ZINC, [(-.26, 0), (-.23, .022), (0., .022)], 10)
def drive():
    """The second engine's pulley."""
    across(0., .20, .30); tint(.6)
    with placed(AXIS['X']): rev(IRON, [(.10, .06), (.44, .06), (.44, 0)], 12)
def metal_shop():
    # The line shaft hangs from three posts.
    for x in (4.85, 8.55, 12.25): tint(.8); bar(WOOD, (x, OVER, T), (x, OVER, HIGH+.30), .17); tint(.7); box(CON, (x, OVER, T+.04), (.36, .36, .09)); tint(.55); box(IRON, (x+.13, OVER, HIGH), (.10, .24, .20)); far() or [bar(WOOD, (x, OVER+.0, 2.2), (x+q*.55, OVER, HIGH+.24), .09) for q in ((1,) if x < 5 else (-1,) if x > 12 else ())]
    tint(.78); bar(WOOD, (4.55, OVER, HIGH+.36), (12.55, OVER, HIGH+.36), .14, .13)
    # The lathe.
    y = SHOP_Y; tint(.72, GREEN); [box(PAINT, (x, y, .44), (.55, .52, .62)) for x in (5.65, 8.75)]; box(PAINT, (7.2, y, .83), (4.1, .46, .18)); tint(.9); [box(ZINC, (7.2, y+q*.15, .925), (4.0, .07, .03)) for q in (-1, 1)]; tint(.6); box(RUST, (7.2, y, .50), (2.4, .66, .03)); tint(1., 'b9bcbd'); far() or box(CON, (7.0, y-.02, .53), (1.1, .34, .05))
    for x in (5.32, 6.10): tint(.72, GREEN); box(PAINT, (x, y, 1.12), (.16, .44, .40)); tint(.6); box(IRON, (x, y, 1.33), (.18, .22, .06))
    tint(.72, GREEN); box(PAINT, (8.72, y, 1.08), (.40, .34, .30)); tint(.7); tube(ZINC, [(8.40, y, 1.21), (8.95, y, 1.21)], .05, 12); far() or tube(IRON, [(9.0, y, 1.21), (9.05, y, 1.21)], .13, 16)
    tint(.8); far() or tube(ZINC, [(5.9, y-.30, .80), (9.05, y-.30, .80)], .022, 8); loop(LATHE_X, (OVER, HIGH), (y, 1.21), .26, .21)
    # The drill: its pulley sits on the column, bevel wheels in the head turn the spindle.
    x, y = DRILL_X, 1.60; tint(.7, BLUE); box(PAINT, (x, 1.36, T+.08), (.70, 1.0, .16)); tube(PAINT, [(x, y, T+.1), (x, y, 2.40)], .10, 16); box(PAINT, (x, 1.42, 2.02), (.26, .56, .34)); box(PAINT, (x, 1.42, 1.62), (.22, .52, .12)); tint(.66); tube(IRON, [(x, y, 1.0), (x, 1.2, 1.0)], .07, 10)
    with here(x, 1.2): tint(.75); rev(IRON, [(.98, 0), (.98, .28), (1.05, .28), (1.05, 0)], 24); tint(.9, 'c9cdce'); box(ZINC, (0, 0, 1.10), (.30, .22, .10))
    with placed(Matrix.Translation(V((0, y, 2.52)))): across(x, .14, .17); tint(.6); tube(IRON, [(x-.2, 0, 0), (x+.2, 0, 0)], .035, 8)
    tint(.6); [box(IRON, (x+q*.17, y, 2.46), (.05, .16, .22)) for q in (-1, 1)]; loop(x, (OVER, HIGH), (y, 2.52), .22, .17, .10); far() or [bar(RUST, (x+.13, 1.36, 1.75), (x+.13+.34*math.cos(t), 1.36, 1.75+.34*math.sin(t)), .025) for t in (.4, 2.5, 4.6)]
    # The engine that drives the shaft, and the drum that makes its gas.
    with placed(Matrix.Translation(V((DRIVE_X, SHOP_Y, 0))) @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Translation(V((-5.6, -6.30, 0)))): engine_block()
    loop(DRIVE_X, (OVER, HIGH), (SHOP_Y, .98), .44, .30, .14); h, r = 1.55, .36
    with here(15.35, 2.62, T): tint(.7); rev(BRICKS, [(0, r+.12), (.16, r+.12), (.16, 0)], 24); shell([(.16, r), (.16+h, r)], '4d4a47', 26, .9, stain=.5); tint(.62); [hoop(.16+h*q, r, .05, .025, RUST, 26) for q in (.02, .5, .98)]; rev(RUST, [(.16+h, r+.02), (.20+h, r+.02), (.27+h, r*.35), (.27+h, 0)], 26)
    tint(.66); tube(ZINC, [(15.0, 2.62, 1.40), (13.90, 2.62, 1.40), (13.90, 1.50, 1.40), (13.90, 1.50, 1.18)], .05, 10, .12)
    # Bars that wait, and a bench with what is done.
    tint(.6); [box(WOOD, (q, .42, T+.05), (.12, .56, .10)) for q in (5.5, 8.1)]; [tint(.75+.04*(i % 3), '9aa0a2') or tube(ZINC, [(5.1, .22+.10*(i % 5), T+.15+.09*(i//5)), (8.5, .22+.10*(i % 5), T+.15+.09*(i//5))], .045, 8) for i in range(9 if not far() else 3)]
    planks(9.2, 10.1, .35, 1.75, .86, 'y', .22, .06, WOOD, 6); tint(.68); [bar(WOOD, (q, u, T), (q, u, .84), .09) for q in (9.28, 10.02) for u in (.45, 1.65)]
    for i, (u, r) in enumerate(((.60, .16), (.98, .13), (1.35, .18))):
        with here(9.62, u, .89): tint(.85, 'a9aeb0'); rev(ZINC, [(0, 0), (0, r), (.07, r), (.07, .05), (.11, .05), (.11, 0)], 20); near() and [box(ZINC, ((r+.012)*math.cos(t), (r+.012)*math.sin(t), .035), (.035, .035, .07), t) for t in (math.tau*k/16 for k in range(16))]
def yard2():
    for i, (y, z) in enumerate(((.62, 0), (1.30, 0), (1.98, 0), (.96, 1), (1.64, 1), (1.30, 2))): log((.35+.05*i, y, T+.34+z*.58), (4.05+.05*i, y, T+.34+z*.58), .335, 40+i)
    tint(.6); [bar(WOOD, (x, .22+q, T), (x, .30+q*.9, .95), .10) for x in (.9, 3.4) for q in (0, 2.2)]
    pile(9.2, 12.1, 6.25, 7.35, 9, 2); pile(12.7, 15.7, 6.25, 7.35, 6, 3)
    for x, y, hue in ((1.0, 9.35, RED), (.42, 8.95, GREEN)): barrel(x, y, hue, T)
def fixed2():
    spots = [near_to((SAW-8, FACE-5), 2.6), near_to((5.6-8, 7.4-5), 1.9), near_to((13.3-8, 4.), 2.), near_to((7.2-8, 1.2-5), 2.4), near_to((13.9-8, 1.3-5), 1.9)]
    slab(T, lambda x, y: .55*max(f(x, y) for f in spots), 6)
    with placed(PLOT_AT): track(); saw_frame(); deck(); engine(); dust(); belts(); yard2(); metal_shop()
def fixed():
    spots = [near_to((SAW-8, FACE-5), 2.6), near_to((5.6-8, 7.4-5), 1.9), near_to((13.3-8, 4.), 2.), near_to((2.9-8, 3.7), 1.5)]
    slab(T, lambda x, y: .55*max(f(x, y) for f in spots), 6)
    with placed(PLOT_AT): track(); saw_frame(); deck(); engine(); dust(); belts(); yard()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutBlade', None, at(SAW, FACE, SHAFT), turning), ('CutEngine', None, at(5.6, 6.30, .98), engine_wheel), ('CutCarriage', None, at(START, 0.), carriage), ('CutBoard', None, at(START, FACE+.035, MID), slice_)]
PARTS2 = [('Steel', None, Matrix.Identity(4), fixed2)]+PARTS[1:]+[('CutShaft', None, at(0., OVER, HIGH), line_shaft), ('CutChuck', None, at(0., SHOP_Y, 1.21), chuck), ('CutSaddle', None, at(6.75, 0.), saddle), ('CutDrill', None, at(DRILL_X, 1.2, 1.50), drill_bit), ('CutDrive', None, at(DRIVE_X, SHOP_Y, .98), drive)]
MARKS = {'Port_stock_in': (-8, 0, .8), 'Port_product_out': (8, 0, .8), 'Port_waste_out': (8, 4, .8)}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int, default=1); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export({1: PARTS, 2: PARTS2}[q.grade], MARKS, (Path(q.output)/f'machine_tool_g{q.grade}.glb').resolve(), pictures, HALF, 5.9)
