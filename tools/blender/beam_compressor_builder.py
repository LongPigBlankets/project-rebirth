"""The grade 1 Compressor on its 12 x 18 m plot: a crane girder rocking on a trestle, squeezing two leather bellows in turn.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/beam_compressor_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/compressor_g1_beam-v1.png (approved by the owner, 26 December 2026).

How it works. An electric motor, or a line shaft coupled to the same axle at the west edge (1.05 m), turns the red belt wheel. Its shaft
carries two crank discs, whose rods rock the girder. Each end of the girder lifts one bellows while it squeezes the other, so the air
flows all the time. Air comes in through the louvred hut and the low grey main; the main's north end is blanked off until a Gas Pipe
brings it gas. The bellows push it through the blue main into the booster, the block of a ship's diesel driven as a pump by the same
shaft. Squeezed air is hot: it cools in the lorry radiators under the fan and rests in the tank, which has a safety valve on top, before
it leaves by the east edge (1.05 m). Blender's axes: X east, Y north, Z up, metres. Lengths below count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T = .15; HALF = (6., 9.); PLOT_AT = Matrix.Translation(V((-HALF[0], -HALF[1], 0))); RUSTY = '7e4a3e'; GREY = '8f979a'; MIST = '74818a'; SEA = '4f6156'
BX, PY, PZ = 4.2, 8.6, 7.6                         # the girder's pivot
REACH, LINK, FLOOR = 5.6, 3.42, 1.15               # pivot to rod, the rod's length, and the foot of the leather
FRONT, BACK = PY-REACH, PY+REACH; REST = 3.775     # the two bellows, and the height of their plates when the girder is level
CY, CZ, THROW = 11., 1.75, .31; ARM, DROP = 2., .62  # crank shaft, crank pin, and where the crank rods hold the girder
PITMAN = PZ-DROP-CZ                                # the crank rods' length
WX, MY, MZ = 1.3, 7., 1.05; BIG, SMALL = 1.05, .42 # belt wheel and motor
MAIN, LOW = .62, .65; BLUE_X, BLUE_Z = 6.75, .95
TX, TY, TR = 9.15, 4.3, 2.05                       # the tank
FX, FY, FZ = 9.55, 15.55, 3.72                     # the fan
AIR, GAS = 3., 15.


def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def pipe(pts, r, hue, m=PAINT, v=.95, n=18, bend=None): tint(v, hue); tube(m, pts, r, n, bend or r*2.)
def bands(a, b, r, ts, w=.07):
    """Bolted flange pairs along a straight pipe from a to b, at the shares `ts`."""
    a, b = V(a), V(b); d = b-a
    for t in ts:
        with spot(a+d*t, d): tint(.72); rev(RUST, [(-w, r), (-w, r*1.42), (w, r*1.42), (w, r)], 18); near() and bolts(w+.012, r*1.22, 8, .035)
def wheel_face(r, w, hue, k):
    """A belt wheel round the local Z axis: a broad rim, a cut-out disc and a hub."""
    h = w/2; c = lin(hue, .95); tint(.62); rev(BLACK, [(-h, r-.09), (-h, r), (h, r), (h, r-.09)], 36)
    for s in (-1, 1):
        q = [(s*h*.86, r-.05), (s*h*.55, r*.80), (s*h*.30, r*.62), (s*h*.30, r*.30), (s*h*.9, r*.22), (s*h*.9, 0)]; col = [blend(c, STAIN, t) for t in (.5, .2, .12, .1, .3, .35)]; rev(PAINT, q if s > 0 else q[::-1], 32, col if s > 0 else col[::-1])
        for i in range(0 if far() else k):
            t = math.tau*(i+.5)/k; x, y, z, e = r*.47*math.cos(t), r*.47*math.sin(t), s*(h*.30+.006), r*.115; tint(.14); m = 12 if near() else 7; faces(BLACK, [(x+e*math.cos(math.tau*j/m), y+e*math.sin(math.tau*j/m), z) for j in range(m)], [tuple(range(m))[::s]])
            t = math.tau*i/k; tint(.8, hue); bar(PAINT, (r*.24*math.cos(t), r*.24*math.sin(t), s*h*.42), (r*.86*math.cos(t), r*.86*math.sin(t), s*h*.60), .08, .06)


# ------------------------------------------------------------------ what moves
def beam():
    """The girder of a workshop crane, drawn level round its pivot."""
    c, L = 5.95, 1.0; tint(.98, CRANE); ibeam(PAINT, (0, -c, 0), (0, c, 0), L, .58, .075)
    if far(): return
    for y in (-5.85, -4.4, -3.0, -1.5, 1.5, 3.0, 4.4, 5.85):
        for s in (-1, 1): tint(.80, CRANE); box(PAINT, (s*.16, y, 0), (.25, .035, L-.15))
    for s in (-1, 1): # Plates riveted over the web where the pins go through, and where it was once cut and joined.
        tint(.72); box(RUST, (s*.055, 0, -.05), (.05, 1.3, .72)); [box(RUST, (s*.055, y*REACH, -.05), (.05, .56, .7)) for y in (-1, 1)]; tint(.85, CRANE); box(PAINT, (s*.055, 3.7, 0), (.05, .9, .8))
        if near(): tint(.45); [box(IRON, (s*.09, y, z), (.03, .05, .05)) for y in (-.52, -.26, .26, .52, 3.35, 3.7, 4.05) for z in (-.3, .25)]
    tint(.7); [box(RUST, (0, y, .525), (.62, 1.3, .03)) for y in (-2.2, .4)]; tint(.5); near() and [box(IRON, (x, y, .55), (.05, .05, .03)) for y in (-2.75, -2.2, -1.65, -.15, .4, .95) for x in (-.24, .24)]
    with placed(AXIS['X']): tint(.65); rev(IRON, [(-.78, 0), (-.78, .17), (.78, .17), (.78, 0)], 18)
    for y in (-REACH, REACH):
        with spot((0, y, -.12), 'X'): tint(.6); rev(IRON, [(-.44, 0), (-.44, .17), (-.30, .21), (.30, .21), (.44, .17), (.44, 0)], 18)
    for s in (-1, 1): tint(.7); box(RUST, (s*.55, ARM, -DROP+.24), (.12, .30, .62)); bar(IRON, (s*.55, ARM, -DROP), (s*.98, ARM, -DROP), .13); bar(RUST, (s*.29, ARM, -.44), (s*.58, ARM, -.44), .30, .08)
def rod():
    """From the middle of a bellows plate up to the girder's end, drawn upright."""
    tint(.9, GREY); tube(ZINC, [(0, 0, .16), (0, 0, LINK-.05)], .095, 14); tint(.6); box(IRON, (0, 0, .10), (.30, .26, .30)); far() or box(IRON, (0, 0, .55), (.26, .26, .12))
    [box(IRON, (s*.37, 0, LINK-.02), (.09, .30, .46)) for s in (-1, 1)]; box(IRON, (0, 0, LINK-.27), (.80, .26, .09)) # A fork round the girder's web.
def plate():
    """The bellows' lid: a manhole cover sort of plate under two joists, with lugs that slide along the guide posts."""
    c = lin('4a4d4f', .92); rev(PAINT, [(-.02, 0), (-.02, 1.72), (.16, 1.74), (.22, 1.66), (.22, 0)], 44, [c, c, blend(c, STAIN, .35), blend(c, STAIN, .15), blend(c, STAIN, .3)]); bolts(.24, 1.52, 20, .07)
    tint(.7); [ibeam(RUST, (-1.35, y, .33), (1.35, y, .33), .20, .16, .03) for y in (-.42, .42)]; box(RUST, (0, 0, .27), (.62, .70, .10))
    for x, y in SQUARE: tint(.65); far() or bar(IRON, (x*1.12, y*1.12, .12), (x*1.42, y*1.42, .12), .16, .09)
def leather():
    """Nine folds of stitched hide with a hoop in each crease, drawn at rest height from the foot up."""
    k, n = (8, 44) if near() else (8, 26) if not far() else (4, 14); h = (REST-FLOOR)/k; r = random.Random(4); m = 6 if near() else 4 if not far() else 2
    for i in range(k):
        rings, cols = [], []; base = [x*r.uniform(.86, 1.08) for x in (.66, .60, .58)]
        for j in range(m+1): t = j/m; b = math.sin(math.pi*t)**.7 if 0 < t < 1 else 0.; rings.append((h*(i+t), 1.46+.33*b)); cols.append([x*(.26+.74*b) for x in base])
        SHIFT[:] = [r.random(), r.random()]; rev(HIDE, rings, n, cols)
    SHIFT[:] = [0., 0.]; tint(.62); far() or [hoop(h*i, 1.47, .07, .05, IRON, n) for i in range(1, k)]
    if near(): # The hides' upright seams.
        for i in range(k):
            for q in range(7): t = math.tau*(q+.5*(i % 2))/7; tint(.30); bar(HIDE, (1.795*math.cos(t), 1.795*math.sin(t), h*(i+.33)), (1.795*math.cos(t), 1.795*math.sin(t), h*(i+.67)), .035, .02)
def crank():
    """The slow shaft: belt wheel at the west, two crank discs under the girder, and on to the booster."""
    with placed(AXIS['X']):
        tint(.72); rev(IRON, [(WX-BX-.32, 0), (WX-BX-.32, .10), (3.55, .10), (3.55, 0)], 16)
        with placed(Matrix.Translation(V((0, 0, WX-BX)))): wheel_face(BIG, .30, RED, 6)
        for s in (-1, 1):
            w = s*.80; a, b = min(w, w+s*.20), max(w, w+s*.20); d = lin('55595a', .9); rev(PAINT, [(a, 0), (a, .90), (a+.03, .94), (b-.03, .94), (b, .90), (b, 0)], 36, [d, blend(d, STAIN, .4), d, d, blend(d, STAIN, .4), d]); tint(.55); rev(IRON, [(a-.04, 0), (a-.04, .24), (b+.04, .24), (b+.04, 0)], 16)
    for s in (-1, 1): # Local axes from here: X along the shaft, Z up. The pin is up, a counterweight opposite it.
        tint(.6); bar(IRON, (s*1.0, 0, THROW), (s*1.24, 0, THROW), .13)
        if not far(): tint(.62, 'b5863a'); g.hexa(PAINT, [(s*1.02+dx, y, z) for z, yy in ((-.80, .34), (-.22, .20)) for dx, y in ((-.03, -yy), (.03, -yy), (.03, yy), (-.03, yy))])
def pitman():
    """Both crank rods, drawn upright from the crank pins."""
    for s in (-1, 1):
        x = s*1.13; tint(.88, GREY); bar(ZINC, (x, 0, .15), (x, 0, PITMAN-.12), .11, .11); tint(.6); box(IRON, (x, 0, 0), (.12, .32, .34)); box(IRON, (x*.80, 0, PITMAN), (.12, .28, .30)); box(IRON, (x*.90, 0, PITMAN-.16), (.36, .14, .10))
def motor_wheel():
    with placed(AXIS['X']): tint(.7); rev(IRON, [(-WX+.02, 0), (-WX+.02, .075), (.75, .075), (.75, 0)], 14); wheel_face(SMALL, .30, CRANE, 4)
def fan():
    tint(.75); rev(IRON, [(-.18, .2), (.12, .2), (.16, 0)], 16)
    for i in range(7):
        t = math.tau*i/7; c, s = math.cos(t), math.sin(t); e = V((-s, c, 0)); q = [V((c*r, s*r, 0))+e*u*w+UP*(u*h) for r, w, h in ((.18, .13, .10), (1.02, .24, .07)) for u in (-1, 1)]; tint(.80, '5b5f62'); faces(PAINT, q, [(0, 1, 3, 2)]); faces(PAINT, [v-UP*.012 for v in q], [(2, 3, 1, 0)])


# ------------------------------------------------------------------ what stands still
def bellows_frames():
    for y in (FRONT, BACK):
        with placed(Matrix.Translation(V((BX, y, 0)))):
            tint(.80); rev(CON, [(T-.02, 2.02), (.62, 1.98), (.62, 0)], 40); c = lin('3f4344', .95); rev(PAINT, [(.62, 1.80), (1.05, 1.80), (FLOOR, 1.66), (FLOOR, 0)], 40, [blend(c, STAIN, .4), c, blend(c, STAIN, .25), c]); bolts(1.10, 1.71, 18, .06)
            for x, q in SQUARE: tint(1.25); tube(ZINC, [(x*1.50, q*1.50, T), (x*1.50, q*1.50, 5.92)], .085, 12); tint(.6); box(IRON, (x*1.50, q*1.50, T+.05), (.36, .36, .06)); box(IRON, (x*1.5, q*1.5, 5.86), (.24, .24, .12)); tint(.8); far() or box(CON, (x*1.50, q*1.50, T-.0), (.52, .52, .10))
            tint(1.0, CRANE); g.torus(PAINT, (0, 0), 5.92, 2.12, .075, 44, 8)
def trestle():
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = V((BX+sx*1.7, PY+sy*1.0, T+.30)), V((BX+sx*.72, PY+sy*.16, PZ-.50)); tint(.88, RUSTY); ibeam(PAINT, a, b, .30, .24, .035); tint(.82); box(CON, (a.x, a.y, T+.15), (.66, .60, .30)); tint(.55); box(IRON, (a.x, a.y, T+.33), (.50, .46, .06)); near() and [box(IRON, (a.x+u*.19, a.y+v*.17, T+.39), (.06, .06, .08)) for u, v in SQUARE]
        p = lambda t, s: V((BX+sx*1.7, PY+s*1.0, T+.30)).lerp(V((BX+sx*.72, PY+s*.16, PZ-.50)), t)
        tint(.80, RUSTY); [ibeam(PAINT, p(t, -1), p(t, 1), .20, .16, .028) for t in (.25, .62)]; far() or [bar(PAINT, p(.27, s), p(.60, -s), .09, .05) for s in (-1, 1)]
        tint(.62); box(IRON, (BX+sx*.72, PY, PZ-.12), (.30, .52, .62)); box(RUST, (BX+sx*.72, PY, PZ-.46), (.44, .80, .10)); tint(.8, RED); far() or box(PAINT, (BX+sx*.72, PY, PZ+.24), (.12, .12, .12))
        with spot((BX+sx*.72, PY, PZ), 'X'): tint(.5); rev(IRON, [(-.20, 0), (-.20, .23), (.20, .23), (.20, 0)], 18)
    q = lambda t, s, sx: V((BX+sx*1.7, PY+s*1.0, T+.30)).lerp(V((BX+sx*.72, PY+s*.16, PZ-.50)), t)
    tint(.78, RUSTY); ibeam(PAINT, q(.30, -1, -1), q(.30, -1, 1), .18, .14, .028); far() or [bar(PAINT, q(.32, -1, s), q(.74, -1, -s), .09, .05) for s in (-1, 1)]
def drive():
    """The motor, its belt, the cage round the belt wheel, and the crank shaft's bearings."""
    x0, x1, r = 1.62, 2.86, .43; tint(.8); box(CON, (2.18, MY-.12, T+.13), (1.45, .80, .26)); tint(.7); [bar(RUST, (1.55, MY+s*.28, T+.31), (2.86, MY+s*.28, T+.31), .14, .10) for s in (-1, 1)]
    with spot((0, MY, MZ), 'X'):
        shell([(x0+.16, r), (x1-.22, r)], BLUE, 30, .95, stain=.3); c, d = lin(BLUE, .85), lin('4c4f52', .9); rev(PAINT, [(x0, 0), (x0, .17), (x0+.10, r-.05), (x0+.16, r+.03), (x0+.21, r+.03)], 28, [d, d, c, c, c]); rev(PAINT, [(x1-.27, r+.03), (x1-.22, r+.03), (x1-.14, r-.04), (x1, .30), (x1, 0)], 28, [c, c, c, d, d])
        for i in range(24 if near() else 0):
            t = math.tau*i/24
            if math.cos(t) > -.8: tint(.8, BLUE); bar(PAINT, (r*math.cos(t), r*math.sin(t), x0+.24), (r*math.cos(t), r*math.sin(t), x1-.30), .022, .07)
    tint(.8, BLUE); [box(PAINT, (x, MY+s*.28, .62), (.24, .16, .38)) for x in (1.95, 2.5) for s in (-1, 1)]; tint(.9, BLUE); box(PAINT, (2.2, MY-.05, MZ+r+.10), (.42, .40, .24))
    # Its switch, on the wall of a grey steel cabinet, and the cable between them.
    tint(.92, '7d8688'); box(PAINT, (2.10, 5.55, .92), (.62, .34, 1.40)); tint(.8); box(CON, (2.10, 5.55, T+.06), (.80, .50, .14)); tint(.8, '7d8688'); box(PAINT, (2.10, 5.37, .95), (.52, .03, 1.22)); tint(.9, RED); far() or bar(PAINT, (2.45, 5.55, 1.0), (2.52, 5.42, 1.32), .05); gauge((2.0, 5.34, 1.38), '-Y', .08)
    if near(): tint(.6); tube(BLACK, [(2.10, 5.72, .5), (2.10, 5.95, .5), (2.10, 5.95, T+.04), (2.10, 6.38, T+.04)], .035, 8, .08); tube(BLACK, [(2.2, MY-.24, MZ+r+.12), (2.2, 6.42, MZ+r+.12), (2.2, 6.42, T+.26)], .035, 8, .1)
    # The line shaft's coupling at the west edge, on its own bearing.
    with spot((0, MY, MZ), 'X'): tint(.7); rev(RUST, [(.01, 0), (.01, .22), (.09, .22), (.09, .10), (.12, .10)], 18); bolts(.035, .17, 6, .03)
    tint(.62); box(IRON, (.21, MY, MZ), (.20, .30, .34)); tint(.8); box(CON, (.21, MY, (T+MZ-.17)/2), (.26, .44, MZ-.17-T))
    a, b = V((WX, CY, CZ)), V((WX, MY, MZ)); d = (b-a).normalized(); n = V((0, -d.z, d.y)); s = (BIG-SMALL)/(b-a).length
    for k in (-1, 1): u = n*k*math.sqrt(1-s*s)+d*s; tint(.60); bar(BLACK, a+u*(BIG+.02), b+u*(SMALL+.02), .25, .035)
    # Cage: hoops and slats round the back and top of the wheel, open where the belt runs out.
    if not far():
        k = 22 if near() else 11; A = [math.radians(-62+190*i/k) for i in range(k+1)]; R1 = BIG+.17
        for x in (WX-.24, WX+.24):
            pts = [(x, CY+R1*math.cos(t), CZ+R1*math.sin(t)) for t in A]; tint(.72); [bar(RUST, p, q, .05, .035) for p, q in zip(pts, pts[1:])]
            for q in (.72, .46) if near() else (): line = [(x, CY+R1*q*math.cos(t), CZ+R1*q*math.sin(t)) for t in A[::2]]; tint(.62); [bar(RUST, p, w, .02, .014) for p, w in zip(line, line[1:])]
            if near(): tint(.62); [bar(RUST, (x, CY+R1*.40*math.cos(t), CZ+R1*.40*math.sin(t)), (x, CY+R1*math.cos(t), CZ+R1*math.sin(t)), .02, .014) for t in A]
        tint(.66); [bar(RUST, (WX-.24, CY+R1*math.cos(t), CZ+R1*math.sin(t)), (WX+.24, CY+R1*math.cos(t), CZ+R1*math.sin(t)), .03, .02) for t in A]
        for x in (WX-.24, WX+.24): tint(.7); bar(RUST, (x, CY+.55, T), (x, CY+.55, CZ-R1*.89), .06); bar(RUST, (x, CY-1.02, T), (x, CY+R1*math.cos(A[-1]), CZ+R1*math.sin(A[-1])), .06)
    # Gearbox between the discs, and bearings on steel stools.
    tint(.8); box(CON, (BX, CY, T+.12), (1.5, 1.5, .24)); tint(.85, SEA); box(PAINT, (BX, CY, .98), (1.04, .92, 1.18)); box(PAINT, (BX, CY, CZ+.02), (1.10, .66, .52)); tint(.6); far() or [box(IRON, (BX+u*.50, CY+v*.40, 1.60), (.08, .08, .10)) for u, v in SQUARE]; tint(.8, SEA); far() or [box(PAINT, (BX+s*.53, CY, .95), (.05, .12, .9)) for s in (-1, 1)]
    for x in (1.86, 6.25): tint(.80, RUSTY); [bar(PAINT, (x, CY+s*.34, T), (x, CY+s*.12, CZ-.14), .12, .16) for s in (-1, 1)]; tint(.6); box(IRON, (x, CY, CZ), (.24, .40, .34)); box(IRON, (x, CY, T+.03), (.34, .95, .06))
def intake():
    """The louvred hut, the grey suction main, and its blanked end for gas."""
    x0, x1, y0, y1, z = .15, 1.75, .30, 1.90, 2.75; tint(.8); box(CON, ((x0+x1)/2, (y0+y1)/2, T+.08), (1.66, 1.70, .16)); t0 = T+.16
    for s, (a, b) in enumerate((((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))): SHIFT[:] = [s*.31, s*.17]; c = lin(IVORY, .92); a, b = V((*a, 0)), V((*b, 0)); m = (a+b)/2; tint(.94, IVORY); box(PAINT, (m.x, m.y, (t0+z)/2), (max(.05, abs(b.x-a.x)), max(.05, abs(b.y-a.y)), z-t0))
    SHIFT[:] = [0., 0.]; tint(.7); [bar(RUST, (x, y, t0), (x, y, z), .08) for x in (x0+.02, x1-.02) for y in (y0+.02, y1-.02)]; tint(.25); box(BLACK, ((x0+x1)/2, y0+.18, (t0+z)/2), (x1-x0-.1, .02, z-t0-.1)); [bar(RUST, (x0, y0+.02, h), (x1, y0+.02, h), .07) for h in (t0+.04, z-.04)]
    for i in range(9 if not far() else 0): h = t0+.18+(z-t0-.3)*i/8.4; tint(rnd.uniform(.82, .98), 'c5cacb'); g.hexa(ZINC, [(x, y, h+q+dz) for dz in (0, .025) for x, y, q in ((x0+.06, y0-.02, -.05), (x1-.06, y0-.02, -.05), (x1-.06, y0+.15, .09), (x0+.06, y0+.15, .09))])
    tint(.8); cladding((x0-.13, y0-.14, z+.05), (0, 2.02, .42), (1.86, 0, 0), .62, .85, .95, 6); [bar(WOOD, (x, y0, z+.0), (x, y1+.05, z+.40), .08) for x in (x0+.1, x1-.1)]
    # The main lies low along the west side, with a branch to the foot of each bellows.
    y1 = GAS; pipe([(MAIN, 1.85, LOW), (MAIN, y1, LOW), (.30, y1, LOW)], .24, MIST, PAINT, 1., 20, .30); bands((MAIN, 1.9, LOW), (MAIN, GAS-.4, LOW), .24, (.01, .22, .46, .70, .985))
    with spot((.31, GAS, LOW), '-X'): tint(1., MIST); rev(PAINT, [(0, .24), (.22, .24)], 18); tint(.72); rev(RUST, [(.16, .24), (.16, .36), (.30, .36), (.30, 0)], 20); bolts(.295, .30, 8, .035)
    for y in (FRONT, BACK): pipe([(MAIN, y, LOW), (BX-1.70, y, LOW+.18)], .22, MIST, PAINT, .95); bands((MAIN, y, LOW), (BX-1.70, y, LOW+.18), .22, (.30, .78)); tint(.7); box(IRON, ((MAIN+BX-1.7)/2+.12, y, LOW+.10), (.44, .56, .56)); tint(.85, RED); far() or box(PAINT, ((MAIN+BX-1.7)/2+.12, y, LOW+.42), (.30, .30, .10))
    for y in (4.5, 8.6, 12.6): tint(.8); box(CON, (MAIN, y, T+.12), (.62, .40, .26))
def first_stage():
    """The low blue main that takes the bellows' air to the booster."""
    for y in (FRONT, BACK): pipe([(BX+1.72, y, BLUE_Z-.08), (BLUE_X, y, BLUE_Z)], .22, BLUE); bands((BX+1.72, y, BLUE_Z-.08), (BLUE_X, y, BLUE_Z), .22, (.30,)); tint(.62); box(IRON, (BX+2.16, y, BLUE_Z+.02), (.34, .54, .54)) if not far() else None
    pipe([(BLUE_X, FRONT-.24, BLUE_Z), (BLUE_X, BACK+.24, BLUE_Z)], .24, BLUE); bands((BLUE_X, FRONT, BLUE_Z), (BLUE_X, BACK, BLUE_Z), .24, (.12, .36, .56, .84)); pipe([(BLUE_X, 9.75, BLUE_Z), (7.35, 9.75, BLUE_Z), (7.35, 9.75, 1.45), (11.05, 9.75, 1.45)], .19, BLUE)
    for y in (5.6, 8.2, 12.7): tint(.8); box(CON, (BLUE_X, y, .40), (.56, .36, .56))
def booster():
    """Four cylinders of a ship's diesel, driven as a pump, under a corrugated roof on timber posts."""
    y = CY; tint(.8); box(CON, (9.5, y, T+.15), (3.7, 1.9, .30)); tint(.90, SEA); box(PAINT, (9.5, y, .98), (3.4, 1.26, 1.06)); tint(.82, SEA); box(PAINT, (9.5, y, 1.86), (3.3, 1.02, .72)); tint(.6); box(RUST, (9.5, y, 1.50), (3.5, 1.36, .07))
    with spot((7.55, y, CZ), 'X'): tint(.62); rev(IRON, [(-.10, 0), (-.10, .62), (.12, .62), (.12, .3), (.30, .3)], 30); bolts(-.12, .40, 8, .05)
    for i in range(4):
        x = 8.27+i*.82
        with spot((x, y, 2.22)):
            tint(.55); rev(IRON, [(0, .36), (.08, .36), (.08, .26), (1.02, .26), (1.02, .33), (1.14, .33), (1.18, .20), (1.30, .16), (1.30, 0)], 22); near() and [rev(IRON, [(z, .27), (z, .36), (z+.035, .36), (z+.035, .27)], 22) for z in (.18+.115*k for k in range(7))]
            tint(.6); bolts(1.16, .27, 6, .05)
        pipe([(x, y+.22, 3.28), (x, y+.70, 3.28), (x, y+.98, 3.10)], .085, BLUE, n=12); far() or pipe([(x, 9.75, 1.45), (x, 9.75, 2.62), (x, y-.30, 2.62)], .085, BLUE, n=12)
        if near(): tint(.8, RED); box(PAINT, (x, y-.65, 1.10), (.50, .05, .52)); tint(.5); [box(IRON, (x+u*.20, y-.68, 1.10+v*.20), (.05, .03, .05)) for u, v in SQUARE]
    pipe([(7.95, y+.98, 3.06), (11.10, y+.98, 3.06)], .16, BLUE); tint(.7); near() and [rev_band((x, y+.98, 3.06), .16) for x in (8.6, 10.3)]; [gauge((8.05+.24*i, y-.58, 2.02), '-Y', .09) for i in range(3)]
    for x in (7.42, 11.38):
        for q, h in ((9.30, 4.05), (12.70, 4.70)): tint(.85); bar(WOOD, (x, q, T+.2), (x, q, h), .15); tint(.8); box(CON, (x, q, T+.12), (.34, .40, .26))
    for q, h in ((9.30, 4.05), (12.70, 4.70)): tint(.8); bar(WOOD, (7.15, q, h), (11.65, q, h), .13, .18); far() or [bar(WOOD, (a, q, h-.7), (a+s*.62, q, h-.05), .09) for a, s in ((7.42, 1), (11.38, -1))]
    [bar(WOOD, (x, 9.0, 4.06), (x, 13.0, 4.88), .09, .12) for x in (7.42, 8.74, 10.06, 11.38)]; cladding((7.05, 8.82, 4.15), (0, 4.36, .90), (4.72, 0, 0), .80, .42, 1., 12)
def rev_band(p, r):
    with spot(p, 'X'): rev(RUST, [(-.05, r), (-.05, r*1.4), (.05, r*1.4), (.05, r)], 16)
def cooler():
    """Lorry radiators standing round a frame, with one big fan drawing the air up through them."""
    x0, x1, y0, y1, z0, z1 = 7.65, 11.45, 13.75, 17.35, .45, 3.30; tint(.8); box(CON, (FX, FY, T+.13), (4.2, 3.9, .26)); r = random.Random(9)
    for x in (x0, x1):
        for y in (y0, y1): tint(.8, RUSTY); bar(PAINT, (x, y, T+.26), (x, y, z1), .16)
    sides_ = [((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))]; hues = [GREEN, IVORY, RUSTY, GREEN, SEA, IVORY, GREEN, BLUE]
    for i, (a, b, n) in enumerate(sides_):
        a, b, n = V((*a, 0)), V((*b, 0)), V((*n, 0)); d = (b-a).normalized(); L = (b-a).length
        for j in range(2):
            p = a+d*(.10+(L-.2)*j/2); q = a+d*(.06+(L-.2)*(j+1)/2); hue = hues[i*2+j]; m = (p+q)/2; w = (q-p).length; tint(.34); box(BLACK, tuple(m+UP*(z0+z1)/2), (abs(d.x)*w+.06, abs(d.y)*w+.06, z1-z0-.1)); o = n*.07
            tint(r.uniform(.8, .95), hue); [bar(PAINT, u+o+UP*z0, u+o+UP*z1, .14, .10) for u in (p+d*.05, q-d*.05)]; [bar(PAINT, p+o+UP*z, q+o+UP*z, .13, .20 if z > 2 else .16) for z in (z0+.06, z1-.08)]
            if not far(): tint(.75, 'a9aeae'); k = 13 if near() else 6; [bar(ZINC, p+d*(w*(t+1)/(k+1))+o*.6+UP*(z0+.1), p+d*(w*(t+1)/(k+1))+o*.6+UP*(z1-.12), .022, .03) for t in range(k)]; [bar(ZINC, p+o*.72+UP*(z0+(z1-z0)*t), q+o*.72+UP*(z0+(z1-z0)*t), .03, .025) for t in ((.25, .5, .75) if not near() else (.14, .28, .42, .56, .70, .84))]
    tint(.86, GREEN); box(PAINT, (FX, FY, z1+.05), (x1-x0+.24, y1-y0+.24, .10)); tint(.5); near() and [box(IRON, (x, y, z1+.12), (.06, .06, .04)) for x in (x0+.1, FX-.9, FX+.9, x1-.1) for y in (y0+.1, y1-.1)]
    with spot((FX, FY, z1+.09)):
        tint(.16); rev(BLACK, [(.02, 1.12), (.02, 0)], 32); c = lin(CRANE, 1.); rev(PAINT, [(0, 1.30), (.10, 1.22), (.56, 1.20), (.60, 1.24), (.64, 1.20)], 40, [blend(c, STAIN, t) for t in (.5, .2, .1, .3, .2)]); rev(PAINT, [(.64, 1.14), (.02, 1.14)], 40, [blend(c, STAIN, .4)]*2); rev(PAINT, [(.64, 1.20), (.64, 1.14)], 40, [c, c])
        tint(.7); [bar(RUST, (1.17*math.cos(t), 1.17*math.sin(t), .14), (0, 0, .14), .07, .05) for t in (math.tau*(i+.25)/4 for i in range(4))]
        if near(): tint(.62); [g.torus(RUST, (0, 0), .62, q, .012, 32, 5) for q in (.35, .62, .90)]; [bar(RUST, (1.17*math.cos(t), 1.17*math.sin(t), .62), (.10*math.cos(t), .10*math.sin(t), .62), .02) for t in (math.tau*i/8 for i in range(8))]
    # Hot air in at the top from the booster, cool air out at the foot, along the east edge to the tank.
    e = 11.70; pipe([(11.05, CY+.98, 3.06), (e, CY+.98, 3.06), (e, 14.35, 3.06), (11.40, 14.35, 3.06)], .16, BLUE, bend=.26); pipe([(11.40, 16.0, .80), (e, 16.0, .80), (e, 5.35, .80), (10.55, 5.35, .80), (10.55, 5.35, 2.0)], .16, BLUE, bend=.28); bands((e, 15.6, .80), (e, 5.8, .80), .16, (.05, .25, .5, .75))
    for y in (7.6, 12.0): tint(.8); box(CON, (e, y, .38), (.40, .34, .48))
def dome():
    """The tank's end, whose paint is laid flat from above so that it does not smear toward the middle."""
    n, m = (48, 9) if near() else (26, 5) if not far() else (14, 3); H = 1.08; pts, cols, uv = [], [], []; d = lin(IVORY, 1.02)
    for j in range(m+1):
        a = math.pi/2*j/m; rr, z = TR*math.cos(a)**.8 if j < m else 0., 7.75+H*math.sin(a)
        for i in range(n): t = math.tau*i/n; pts.append((rr*math.cos(t), rr*math.sin(t), z)); cols.append(blend(d, STAIN, .5 if j == 0 else .32 if j >= m-1 else .05)); uv.append((pts[-1][0]*.4+.3, pts[-1][1]*.4+.6))
    faces(PAINT, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], True, cols, uv)
def tank():
    """An upright road-tanker barrel on four legs: ladder in front, manhole, safety valve, drain."""
    with placed(Matrix.Translation(V((TX, TY, 0)))):
        zs = [1.40, 3.55, 5.60, 7.75]; shell([(.80, 1.15), (1.40, TR)], IVORY, 40, .85, stain=.6); c = lin(IVORY, .80); rev(PAINT, [(.72, 0), (.80, 1.15)], 30, [blend(c, STAIN, .5)]*2)
        for i, (a, b) in enumerate(zip(zs, zs[1:])): shell([(a, TR), (b, TR)], IVORY, 48, 1.02, turn=i*.6, stain=.48)
        dome(); tint(.8); [hoop(z, TR, .10, .055, RUST, 48) for z in zs]
        tint(1.02, CRANE); rev(PAINT, [(6.62, TR+.012), (7.12, TR+.012)], 48)
        for x, y in SQUARE: tint(.88, RUSTY); ibeam(PAINT, (x*1.42, y*1.42, T+.34), (x*1.42, y*1.42, 2.45), .26, .24, .035); tint(.8); box(CON, (x*1.42, y*1.42, T+.17), (.62, .62, .34)); tint(.72); far() or box(RUST, (x*1.40, y*1.40, 2.3), (.34, .34, .5))
        for a, b in zip(SQUARE, SQUARE[1:]+SQUARE[:1]): far() or (tint(.78, RUSTY), bar(PAINT, (a[0]*1.42, a[1]*1.42, .72), (b[0]*1.42, b[1]*1.42, .72), .09, .07))
        tint(.7); rev(RUST, [(8.76, .34), (8.92, .34), (8.92, .20), (9.10, .16), (9.10, 0)], 18); bolts(8.94, .28, 8, .05); tint(.95, RED); tube(PAINT, [(0, 0, 9.05), (0, 0, 9.42), (-.42, 0, 9.42)], .12, 12, .16); box(PAINT, (.02, 0, 9.50), (.26, .26, .20)); tube(PAINT, [(-.42, 0, 9.42), (-.52, 0, 9.42), (-.52, 0, 9.12)], .15, 12, .12)
        a = math.radians(-52)
        with spot((TR*math.cos(a)*.985, TR*math.sin(a)*.985, 2.62), (math.cos(a), math.sin(a), 0)): tint(.72); rev(RUST, [(-.05, .46), (.08, .46), (.08, .40), (.14, .40), (.14, 0)], 26); bolts(.09, .43, 14, .045); tint(.6); bar(IRON, (-.20, 0, .18), (.20, 0, .18), .05)
        a = math.radians(-118); p = V((math.cos(a), math.sin(a), 0)); q = V((-p.y, p.x, 0)); c = p*(TR+.24); tint(.75); rungs(c-q*.23, c+q*.23, T, 8.35, RUST); [bar(RUST, c+q*s*.23+UP*z, p*(TR-.05)+q*s*.23+UP*z, .045) for s in (-1, 1) for z in (1.75, 3.6, 5.6, 7.6)]
        rail([(1.3*math.cos(t), 1.3*math.sin(t), 8.45) for t in (a-.55, a-.2)], .75); rail([(1.3*math.cos(t), 1.3*math.sin(t), 8.45) for t in (a+.2, a+.55)], .75)
        pipe([(0, 0, .85), (0, 0, .42), (0, -1.55, .42)], .06, GREY, ZINC, .8, 10, .1); tint(.9, RED)
        with spot((0, -1.55, .42), '-Y'): handwheel(.12, 4, PAINT, .018)
    gauge((TX+TR*math.cos(-1.95)*1.015, TY+TR*math.sin(-1.95)*1.015, 2.0), (math.cos(-1.95), math.sin(-1.95), 0), .13)
    # Out by the east edge.
    x = TX+math.sqrt(TR*TR-(TY-AIR)**2)-.08; pipe([(x, AIR, 2.35), (11.35, AIR, 2.35), (11.35, AIR, 1.05), (11.62, AIR, 1.05)], .22, BLUE, bend=.22)
    with spot((x, AIR, 2.35), 'X'): tint(.72); rev(RUST, [(.10, .22), (.10, .33), (.20, .33), (.20, .22)], 18)
    with spot((11.55, AIR, 1.05), 'X'): tint(.95, BLUE); pipe_end(.23, .45, PAINT, .36)
    tint(.8); box(CON, (11.35, AIR, .48), (.46, .46, .66))
def yard():
    for x, y, hue, lid in ((1.55, 17.25, GREEN, True), (2.25, 17.4, RED, True), (6.75, 16.9, BLUE, True), (11.45, .65, BLUE, True), (10.75, .55, RED, False)): barrel(x, y, hue, T, lid)
    # Spare hides on a bench, and planks.
    planks(7.75, 9.75, 7.15, 8.45, 1.05, 'x', .22, .06); tint(.7); [bar(WOOD, (x, y, T), (x, y, 1.02), .12) for x in (7.9, 9.6) for y in (7.28, 8.32)]; bar(WOOD, (7.9, 7.8, .45), (9.6, 7.8, .45), .9, .05)
    tint(.85); box(HIDE, (8.25, 7.8, 1.16), (.8, 1.0, .16)); tint(.7); box(HIDE, (8.30, 7.75, 1.29), (.7, .9, .10)); tint(.55); far() or [box(IRON, (9.0+.28*i, 7.65+.2*(i % 2), 1.18), (.2, .16, .2)) for i in range(3)]; tint(.75); [box(WOOD, (8.75, 7.8, .62+.0*i), (1.1, .8, .30)) for i in (0,)]
    planks(3.0, 5.4, 16.9, 17.3, .24, 'x', .2, .08); tint(.6); [bar(WOOD, (x, 16.85, T+.02), (x, 17.35, T+.02), .1, .05) for x in (3.2, 5.2)]


def fixed():
    spots = [near_to(p, r) for p, r in (((BX-6, CY-9), 2.2), ((2.2-6, MY-9), 1.6), ((9.5-6, CY-9), 2.6), ((BX-6, FRONT-9), 2.6), ((BX-6, BACK-9), 2.6), ((TX-6, TY-10.5), 2.0))]
    slab(T, lambda x, y: .50*max(f(x, y) for f in spots))
    with placed(PLOT_AT): bellows_frames(); trestle(); drive(); intake(); first_stage(); booster(); cooler(); tank(); yard()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CompressorBeam', None, at(BX, PY, PZ), beam), ('CompressorCrank', None, at(BX, CY, CZ), crank), ('CompressorPitman', None, at(BX, CY, CZ+THROW), pitman),
         ('CompressorMotorWheel', None, at(WX, MY, MZ), motor_wheel), ('CompressorFan', None, at(FX, FY, FZ), fan)]
for end, y in (('Front', FRONT), ('Back', BACK)): PARTS += [('CompressorLeather'+end, None, at(BX, y, FLOOR), leather), ('CompressorPlate'+end, None, at(BX, y, REST), plate), ('CompressorRod'+end, None, at(BX, y, REST+.28), rod)]
MARKS = {'Port_mechanical_in': (-6, MY-9, MZ), 'Port_air_out': (6, AIR-9, 1.05)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'compressor_beam.glb').resolve(), pictures, HALF, 9.7)
