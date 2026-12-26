"""The grade 1 Liquid Storage on its 10 x 6 m plot: one bolted tank of square pressed-steel panels with cut corners.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/liquid_store_builder.py -- --output assets/buildings/tanks

After the mockup .asset-image/concepts/steelworks-g1/liquid_storage_g1-v1.png. Every panel is 1.22 m square, on the cut corners too, so
the tank measures 9.05 x 5.39 m. Water comes in on the west side at 0.65 m and climbs the end wall. The Coolant Tank next door fills over its
rim, 5.7 m up, so water cannot run there by itself: a small pump under the east end sends it out at the east side.
`Pool` (the water under the glass roof) and `Gauge` (the column in the level window, 1 m high) are nodes of their own;
scripts/liquid_store_view.gd moves them with what the store holds. Its numbers FLOOR and FULL are repeated there.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from coolant_tank_builder import COAT, GALV, BOARDS, MOSS, LIME, ring, mouth, run, valve

GLASS = 'Store_Glass'                            # made in scripts/liquid_store_view.gd
T, P = .15, 1.22; C = P/math.sqrt(2)             # the slab, a panel, how much each corner cuts off
HX, HY = 3*P+C, 1.5*P+C
FLOOR, TOP_Z, FULL = 1.76, 1.76+3*P, 5.15        # the tank's floor, the top of its wall, the water when full
ROOF = TOP_Z+.12
CORNERS = [V((x, y, 0)) for x, y in ((-3*P, -HY), (3*P, -HY), (HX, -1.5*P), (HX, 1.5*P), (3*P, HY), (-3*P, HY), (-HX, 1.5*P), (-HX, -1.5*P))]
SIDES = [6, 1, 3, 1, 6, 1, 3, 1]                 # panels on each straight side
DARK, OXIDE, SKY, CREAM, SEAM = '5a5c5b', '7a4c3e', '58727f', 'b9b19c', '4b3f38'
ODD = {(1, 0): OXIDE, (0, 1): OXIDE, (2, 2): CREAM, (1, 4): SKY, (0, 5): CREAM, (2, 6): OXIDE, (2, 7): 'rust', (1, 8): CREAM, (0, 9): SKY, (2, 11): 'rust', (0, 12): OXIDE, (1, 14): SKY, (2, 15): 'rust', (0, 16): 'rust', (1, 17): CREAM, (1, 19): 'rust', (2, 20): OXIDE, (0, 21): SKY}
BASE0, BASE1, BASEY, BASEZ = -4.30, 1.45, 2.45, 1.42
LADDER, GAUGE = 1.68, -.61
PUMP, AXLE = V((3.18, -1.88, 0)), .80            # the pump's casing; its shaft's height
OUT, IN = 4.60, -4.80                            # where the outlet drops and the inlet climbs


def sides():
    """Every panel's place round the tank: its number, foot, way along the wall, way out."""
    k = 0
    for i, n in enumerate(SIDES):
        a, b = CORNERS[i], CORNERS[(i+1) % 8]; d = (b-a).normalized()
        for j in range(n): yield k, a+d*P*j, d, V((d.y, -d.x, 0)); k += 1
def octagon(m, z0, z1, out=0., inward=False):
    """The wall's outline as one plain band."""
    q = []
    for i, c in enumerate(CORNERS): d0, d1 = (c-CORNERS[i-1]).normalized(), (CORNERS[(i+1) % 8]-c).normalized(); n0, n1 = V((d0.y, -d0.x, 0)), V((d1.y, -d1.x, 0)); q.append(c+(n0+n1)*out/(1+n0.dot(n1)))
    pts = [p+UP*z for z in (z0, z1) for p in q]; f = [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]; faces(m, pts, [x[::-1] for x in f] if inward else f); return q


# ------------------------------------------------------------------ panels
def panel(p, d, up, m, hue, v, r, bulge=.115, wall=True):
    """A square of plate pressed outwards into a low pyramid. Its four sides are also painted a little lighter and darker,
    so that the creases show in the shade too."""
    n = 6 if near() else 2; o = d.cross(up).normalized(); base = lin(hue, v) if hue else [v]*3; SHIFT[:] = [r.random(), r.random()]
    edge = .5 if m == RUST else .48
    def at(i, j): a, b = 2*i/n-1, 2*j/n-1; return p+d*P*(.5+a*.478)+up*P*(.5+b*.478)+o*(.012+bulge*(1-max(abs(a), abs(b))))
    pts, fs, cols, uvs = [], [], [], []
    for i in range(n):
        for j in range(n):
            c = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; rising = (2*i+1-n)*(2*j+1-n) > 0
            for t in ((0, 1, 2), (0, 2, 3)) if rising else ((0, 1, 3), (1, 2, 3)):
                q = [c[x] for x in t]; a, b = sum(x for x, _ in q)/3*2/n-1, sum(y for _, y in q)/3*2/n-1; side = (1.22 if b > 0 else .62) if abs(b) > abs(a) else (.80 if a > 0 else 1.0); f = len(pts)
                for x, y in q:
                    a, b = 2*x/n-1, 2*y/n-1; rimy = max(abs(a), abs(b)); w = [k*side for k in base]; w = blend(w, STAIN, edge*max(0, (rimy-.62)/.38)*r.uniform(.4, 1.) if near() else .16)
                    h = at(x, y).z; low = max(0, 1-(h-FLOOR)/(.30+.22*math.sin(at(x, y).x*2.3+at(x, y).y*1.7))) if wall else 0; w = blend(w, [q*.7 for q in MOSS], min(.5, low*.6))
                    pts.append(at(x, y)); cols.append(w); uvs.append((a*.25+SHIFT[0], b*.25+SHIFT[1]))
                fs.append((f, f+1, f+2))
    faces(m, pts, fs, False, cols, uvs); SHIFT[:] = [0., 0.]
    if not (near() and wall): return
    skin = lambda a, b: p+d*P*(.5+a*.478)+up*P*(.5+b*.478)+o*(.0165+bulge*(1-max(abs(a), abs(b))))
    for _ in range(r.choice((0, 1, 3, 5, 6))): # Lime and rust where a joint has wept: thin runs that end in a point.
        a, long, wide = r.uniform(-.88, .88), r.uniform(.25, 1.25), r.uniform(.010, .026); hue_ = LIME if r.random() < .7 else STAIN; much = r.uniform(.18, .42); q = [t for t in (.97, abs(a), -abs(a), .97-long) if .97-long <= t <= .97]; q = sorted(set(q), reverse=True)
        pts, cols = [], []
        for t in q: thin = wide*(1-(.97-t)/long*.85); pts += [skin(a-thin, t), skin(a+thin, t)]; cols += [blend(base, hue_, much*(1-.8*(.97-t)/long))]*2
        faces(m, pts, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(q)-1)], False, cols)
def wall():
    r = random.Random(12)
    for k, p, d, o in sides():
        for row in range(3):
            hue = ODD.get((row, k), DARK); old = hue == 'rust'; v = r.uniform(1.5, 1.9) if old else r.uniform(.98, 1.30) if hue == DARK else r.uniform(1.05, 1.30) if hue != CREAM else r.uniform(.80, .92)
            panel(p+UP*(FLOOR+row*P), d, UP, RUST if old else COAT, None if old else hue, v, r)
        # The flanges the panels are bolted together by: one upright at the panel's start, one lying under each row.
        turned_ = abs(p.x) in (abs(CORNERS[0].x), HX) and any((p-c).length < .01 for c in CORNERS); v = r.uniform(.8, 1.2); tint(v, SEAM); bar(COAT, p+o*.03+UP*FLOOR, p+o*.03+UP*TOP_Z, .072 if turned_ else .044, .10)
        for row in range(4):
            z = FLOOR+row*P; tint(r.uniform(.8, 1.2), SEAM); bar(COAT, p+o*.03+UP*z, p+d*P+o*.03+UP*z, .10, .044)
            if near():
                tint(.62); a = math.atan2(d.y, d.x)
                for q in (.14, .38, .62, .86): box(IRON, p+d*P*q+o*.088+UP*z, (.042, .03, .042), a)
                if row < 3:
                    for q in (.16, .39, .61, .84): box(IRON, p+o*.088+UP*(z+P*q), (.042, .03, .042), a)
    if far(): return
    # Inside, down to the floor, for when the water is low.
    tint(.16, '6a7470'); octagon(COAT, FLOOR+.02, TOP_Z, -.06, True); tint(.13, '6a7470'); faces(COAT, [c*.985+UP*(FLOOR+.02) for c in CORNERS], [tuple(range(8))])
    tint(.10, '6a7470'); [bar(COAT, (x, y, FLOOR), (x, y, TOP_Z), .06) for x in (-2*P, -P, 0) for y in (-P/2, P/2)]


# ------------------------------------------------------------------ roof
GX0, GX1, GY = -2*P, 0., 1.5*P
def roof():
    r = random.Random(21); hue = '595957'
    for k in (-1, 1): # The flat edge, laid from plates as long as a panel; it ends where the square panels begin.
        for i in range(6 if not far() else 1): w = P if not far() else 6*P; tint(r.uniform(.50, .74), hue); box(COAT, (-3*P+w*(i+.5), k*(1.5*P+C/2), ROOF-.05), (w-.012, C, .10))
        for i in range(3 if not far() else 1): w = P if not far() else 3*P; tint(r.uniform(.50, .74), hue); box(COAT, (k*(3*P+C/2), -1.5*P+w*(i+.5), ROOF-.05), (C, w-.012, .10))
        for j in (-1, 1): tint(r.uniform(.50, .74), hue); q = [(k*3*P, j*1.5*P), (k*3*P, j*HY), (k*HX, j*1.5*P)]; q = q if k*j < 0 else q[::-1]; faces(COAT, [(x, y, ROOF) for x, y in q], [(0, 1, 2)])
    for i, c in enumerate(CORNERS): # An angle iron all round holds the edge down.
        b = CORNERS[(i+1) % 8]; d = (b-c).normalized(); o = V((d.y, -d.x, 0)); tint(r.uniform(.44, .56), hue); bar(COAT, c+o*.045-d*.03+UP*(ROOF-.045), b+o*.045+d*.03+UP*(ROOF-.045), .11, .15)
        if near(): n = SIDES[i]*3; tint(.5); [box(IRON, c+(b-c)*((q+.5)/n)-o*.10+UP*(ROOF+.01), (.045, .045, .022)) for q in range(n)]
    for i in (0, 3, 4, 5):
        for j in range(3):
            if (i, j) == (4, 0): continue
            old = (i, j) in ((0, 1), (3, 2), (5, 0)); panel(V(((i-3)*P, (j-1.5)*P, ROOF-.03)), V((1, 0, 0)), V((0, 1, 0)), COAT if old else GALV, '74503f' if old else None, r.uniform(.66, .84) if old else r.uniform(.30, .46), r, .085, False)
    lines = [((x, -1.5*P), (x, 1.5*P)) for x in (-3*P, P, 2*P, 3*P)]+[((a, y), (b, y)) for y in (-1.5*P, -.5*P, .5*P, 1.5*P) for a, b in ((-3*P, GX0), (GX1, 3*P))]
    for a, b in lines:
        a, b = V((*a, ROOF)), V((*b, ROOF)); tint(r.uniform(.6, .9), SEAM); bar(COAT, a, b, .060, .05)
        if near(): n = max(2, round((b-a).length/.3)); tint(.58); [box(IRON, a.lerp(b, (q+.5)/n)+UP*.034, (.042, .042, .025)) for q in range(n)]
    # Old factory windows laid flat over the water.
    z = ROOF+.09; v = .80
    for x in (GX0+.045, GX1-.045): tint(v, CREAM); box(COAT, (x, 0, z-.03), (.09, 2*GY, .22))
    for y in (-GY+.045, GY-.045): tint(v*.95, CREAM); box(COAT, ((GX0+GX1)/2, y, z-.03), (GX1-GX0-.18, .09, .22))
    if far(): tint(v, CREAM); box(COAT, ((GX0+GX1)/2, 0, z+.03), (GX1-GX0, .10, .08)); box(COAT, ((GX0+GX1)/2, 0, z+.03), (.10, 2*GY, .08)); return
    for i in (1, 2): tint(r.uniform(.7, .85), CREAM); box(COAT, (GX0+(GX1-GX0)*i/3, 0, z+.035), (.055, 2*GY-.1, .075))
    for j in (1, 2, 3): tint(r.uniform(.7, .85), CREAM); box(COAT, ((GX0+GX1)/2, -GY+2*GY*j/4, z+.030), (GX1-GX0-.1, .055, .065))
    if near():
        tint(.40, '7a4b32'); [box(COAT, (GX0+(GX1-GX0)*i/3+dx, -GY+2*GY*j/4+dy, z+.074), (.10, .10, .008)) for i in range(1, 3) for j in range(1, 4) for dx, dy in ((r.uniform(-.02, .02), r.uniform(-.02, .02)),)]
def glass():
    tint(1.); z = ROOF+.105; faces(GLASS, [(GX0+.05, -GY+.05, z), (GX1-.05, -GY+.05, z), (GX1-.05, GY-.05, z), (GX0+.05, GY-.05, z)], [(0, 1, 2, 3)])
    y = -HY-.215; faces(GLASS, [(GAUGE-.16, y, FLOOR+.1), (GAUGE+.16, y, FLOOR+.1), (GAUGE+.16, y, TOP_Z-.1), (GAUGE-.16, y, TOP_Z-.1)], [(0, 1, 2, 3)])
def on_roof():
    cx, cy, w, d = 1.5*P, -P, 1.10, 1.08; z = ROOF; n = 5 if near() else 1; r = random.Random(4)
    tint(.45, GREEN); box(COAT, (cx, cy, z+.05), (w-.06, d-.06, .12))
    for i in range(n): tint(r.uniform(.62, .80), GREEN); box(PAINT, (cx, cy-d/2+d*(i+.5)/n, z+.14), (w, d/n-(.016 if n > 1 else 0), .08))
    if not far(): tint(.55, GREEN); [box(PAINT, (cx+k*(w/2-.05), cy, z+.19), (.08, d, .025)) for k in (-1, 1)]
    if near(): tint(.5); [box(RUST, (cx+k*.34, cy+d/2+.02, z+.14), (.14, .10, .05)) for k in (-1, 1)]; tube(ZINC, [(cx-.13, cy-d/2+.13, z+.17), (cx-.13, cy-d/2+.13, z+.25), (cx+.13, cy-d/2+.13, z+.25), (cx+.13, cy-d/2+.13, z+.17)], .013, 6)
    with spot((2.5*P, P, z)): # Lets air in and out as the water moves.
        tint(.78); rev(RUST, [(0, .27), (.06, .27), (.06, .15), (.62, .15)], 18); rev(RUST, [(.56, .15), (.56, .33), (.72, .33), (.80, .06), (.80, 0)], 20, [[.35]*3, [.45]*3, [.80]*3, [.9]*3, [.9]*3]); bolts(.07, .22, 8, .035)
    y, back = -HY+.13, -.72; h0 = ROOF
    for pts in ([(LADDER-.44, back), (LADDER-.44, y)], [(LADDER+.40, y), (2.52*P, y), (2.52*P, back)]): # Yellow scaffolding tube, clamped together.
        for a, b in zip(pts, pts[1:]):
            a, b = V((*a, h0)), V((*b, h0)); n = max(1, round((b-a).length/1.3))
            for i in range(n+1):
                p = a.lerp(b, i/n); tint(rnd.uniform(.80, .95), YELLOW); pole(p, p+UP*.98, .030, PAINT)
                if near(): tint(.60, YELLOW); [box(PAINT, p+UP*h, (.095, .095, .085)) for h in (.50, .95)]; tint(.5); box(RUST, p+UP*.012, (.15, .15, .024))
            for h in (.50, .95): tint(.90, YELLOW); pole(a+UP*h, b+UP*h, .030, PAINT)


# ------------------------------------------------------------------ front: ladder and level window
def ladder():
    y = -2.915; hw = .23; top = ROOF+1.0; tint(.40)
    for k in (-1, 1): bar(RUST, (LADDER+k*hw, y, T), (LADDER+k*hw, y, top), .035, .07)
    for i in range(int((ROOF-T)/.30) if not far() else 0): tint(.50); bar(RUST, (LADDER-hw, y, T+.30*(i+1)), (LADDER+hw, y, T+.30*(i+1)), .032)
    if not far():
        tint(.42)
        for k in (-1, 1): [bar(RUST, (LADDER+k*hw, y, z), (LADDER+k*hw, -HY-.06, z), .03, .045) for z in (FLOOR, FLOOR+P, FLOOR+2*P)]; bar(RUST, (LADDER+k*hw, y, top-.02), (LADDER+k*hw, -2.30, top-.02), .035); bar(RUST, (LADDER+k*hw, -2.30, top-.02), (LADDER+k*hw, -2.30, ROOF), .035)
def window():
    """A strip of thick glass in a steel frame, as high as the tank: the water inside stands as high as in the tank."""
    y0, y1 = -HY+.02, -2.935; z0, z1 = FLOOR-.02, TOP_Z-.02; ym, d = (y0+y1)/2, y0-y1; tint(.80, CREAM)
    for k in (-1, 1): box(COAT, (GAUGE+k*.205, ym, (z0+z1)/2), (.09, d, z1-z0))
    for z in (z0+.06, z1-.06): tint(.74, CREAM); box(COAT, (GAUGE, ym, z), (.32, d, .12))
    tint(.05); box(COAT, (GAUGE, -HY-.12, (z0+z1)/2), (.32, .02, z1-z0-.2))
    if near(): tint(.5); [box(IRON, (GAUGE+k*.205, y1-.008, z0+.15+(z1-z0-.3)*i/9), (.034, .02, .034)) for k in (-1, 1) for i in range(10)]
    if not far(): tint(.16); [box(BLACK, (GAUGE+.185, y1-.004, FLOOR+.12+(FULL-FLOOR-.12)*i/8), (.04 if i % 4 else .07, .01, .03)) for i in range(9)]
def column(): # One metre high, standing on its node.
    c = [lin('27625c', k) for k in (1.0, 1.7)]; w, y, d = .158, -HY-.135, -HY-.20; pts = [(x, yy, z) for z in (0, 1) for x, yy in ((-w, y), (-w, d), (w, d), (w, y))]
    faces(COAT, pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)], False, [c[0]]*4+[c[1]]*4)


# ------------------------------------------------------------------ what carries it
def base():
    r = random.Random(6); cx, w = (BASE0+BASE1)/2, BASE1-BASE0; z = (T+BASEZ)/2
    tint(.55); box(CON, (cx, 0, T+.04), (w+.10, 2*BASEY+.10, .08))
    # Brickwork in lengths, each its own shade.
    n = 6 if not far() else 1
    for i in range(n):
        for k in (-1, 1): tint(r.uniform(.86, 1.10)); box(BRICKS, (BASE0+w*(i+.5)/n, k*(BASEY-.12), z+.04), (w/n, .24, BASEZ-T-.08))
    for x in (BASE0+.12, BASE1-.12): tint(r.uniform(.84, .98)); box(BRICKS, (x, 0, z+.04), (.24-.004, 2*BASEY-.48, BASEZ-T-.08))
    for k in (-1, 1):
        for i in range(3): # Openings with louvres, so that the damp gets out.
            x = BASE0+1.12+i*1.72; y = k*(BASEY+.012); tint(.05); box(BLACK, (x, y, .80), (.80, .03, .58)); tint(.60); box(RUST, (x, y+k*.012, 1.135), (1.02, .06, .10))
            if far(): continue
            tint(.42); [box(RUST, (x+q*.40, y+k*.012, .80), (.035, .045, .60)) for q in (-1, 1)]; box(RUST, (x, y+k*.012, .50), (.84, .06, .035))
            for q in range(7 if near() else 4): tint(.22 if near() else .16); box(ZINC, (x, y+k*.012, .57+q*(.075 if near() else .13)), (.76, .035, .035))
    for x in (-4.0, -2.9, -1.8, -.7, .4, 1.25): tint(r.uniform(.5, .66)); ibeam(RUST, (x, -2.58, 1.54), (x, 2.58, 1.54), .24, .16, .024)
    for k in (-1, 1): tint(r.uniform(.5, .62)); ibeam(RUST, (1.0, k*1.95, 1.54), (4.42, k*1.95, 1.54), .235, .16, .024)
    for x in (2.35, 3.45, 4.32): tint(r.uniform(.5, .62)); e = 1.88 if x < 4 else 2.02; ibeam(RUST, (x, -e, 1.54), (x, e, 1.54), .23, .15, .024)
    tint(.42); octagon(RUST, 1.665, FLOOR-.03, .035); faces(RUST, [c+UP*1.665 for c in CORNERS], [tuple(range(8))[::-1]])
    for k in (-1, 1):
        y = k*1.95; GRAIN[0] = 1.7; tint(.90, YELLOW); ibeam(PAINT, (4.22, y, T+.03), (4.22, y, 1.40), .27, .25, .032); GRAIN[0] = 1.; tint(.55); box(RUST, (4.22, y, T+.02), (.46, .44, .04)); box(RUST, (4.22, y, 1.41), (.34, .30, .03))
        if near(): tint(.45); [box(IRON, (4.22+a*.18, y+b*.17, T+.055), (.05, .05, .035)) for a, b in SQUARE]


# ------------------------------------------------------------------ pump and pipes
def pump():
    x, y = PUMP.x, PUMP.y; r = .36
    tint(.60); box(CON, (2.62, y, .25), (2.0, .92, .20)); tint(.42); not far() and box(RUST, (2.62, y, .365), (1.72, .56, .05))
    with spot((1.78, y, AXLE), 'X'): # An electric motor with cooling ribs, from an irrigation pump.
        tint(1.35, BLUE); rev(PAINT, [(0, 0), (0, .20), (.05, .27), (.20, .28), (.20, .25), (.72, .25), (.72, .28), (.80, .27), (.84, .12), (.84, 0)], 22); tint(.12); not far() and rev(BLACK, [(-.004, .17), (-.004, 0)][::-1], 18)
        if near(): tint(1.2, BLUE); [box(PAINT, (.265*math.cos(t), .265*math.sin(t), .46), (.045, .016, .50), t) for t in (math.tau*i/22 for i in range(22))]
    if not far(): tint(.62, BLUE); [box(PAINT, (q, y+k*.17, .47), (.14, .10, .20)) for q in (2.02, 2.44) for k in (-1, 1)]; box(PAINT, (2.22, y-.27, .90), (.28, .16, .20)); tint(.55); bar(IRON, (2.6, y, AXLE), (3.0, y, AXLE), .07); tint(.82, YELLOW); box(PAINT, (2.80, y, AXLE+.02), (.22, .26, .26))
    with spot((x-.15, y, AXLE), 'X'): tint(1.35, RED); rev(PAINT, [(-.06, 0), (-.06, .15), (.02, .18), (.02, .30), (.06, r), (.24, r), (.28, .30), (.28, .17), (.40, .15)], 26); tint(.5); near() and bolts(.29, .25, 10, .035)
    if not far(): tint(.66, RED); box(PAINT, (x, y, .43), (.26, .40, .12))
    # Suction from the tank's floor into the pump's eye; pressure from its top, across the bay and out.
    q = .11; ring((x+.29, y, AXLE), (1, 0, 0), q, 1.6); run([(x+.24, y, AXLE), (x+.58, y, AXLE), (x+.58, -1.58, 1.14), (x+.58, -1.58, 1.70)], q, .14)   # it passes beside the floor beam
    ring((x, y+.16, 1.19), (0, 0, 1), q, 1.5, .035); run([(x, y+.16, 1.0), (x, y+.16, 1.295), (x, 0, 1.295), (OUT, 0, 1.295), (OUT, 0, .65), (4.86, 0, .65)], q, .20, 1.3)
    run([(OUT, 0, .66), (OUT, 0, .35), (5., 0, .35)], .065, .06, .8); mouth((5., 0, .65), (1, 0, 0), .125); ring((OUT, 0, .98), (0, 0, 1), q, 1.55); valve((4.0, 0, 1.29), (0, 0, -1), .13) if not far() else None
    if not far(): tint(.55); [bar(RUST, (z, 0, 1.40), (z, 0, 1.46), .16, .06) for z in (3.45, 4.32)]
def inlet():
    r = .125; z = FLOOR+2.5*P; mouth((-5, 0, .65), (-1, 0, 0), r); run([(-4.86, 0, .65), (IN, 0, .65)], r); run([(IN, 0, .35), (-5, 0, .35)], .065, .05)
    run([(IN, 0, T+.05), (IN, 0, z), (-HX+.05, 0, z)], r, .16) if not far() else run([(IN, 0, T), (IN, 0, z+.1)], r); tint(.5); box(CON, (IN, 0, T+.05), (.34, .50, .10))
    ring((IN, 0, 2.98), (0, 0, 1), r, 1.45); valve((IN, 0, 1.30), (0, -1, 0), .17)
    if not far(): tint(.6); [box(RUST, (-4.63, k*.155, q), (.22, .035, .08)) for k in (-1, 1) for q in (FLOOR+P, FLOOR+2*P)]; [box(RUST, (IN-.135, 0, q), (.025, .34, .08)) for q in (FLOOR+P, FLOOR+2*P)]


def damp(x, y):
    blot = .35+1.1*abs(math.sin(x*2.4+1.3*math.sin(y*2.1))*math.sin(y*2.9+1.7*math.sin(x*1.5)))
    under = max(0, 1-max(abs(x)/5.3, abs(y)/2.95)**4); return blot*(.72*under+.45*near_to((PUMP.x, PUMP.y-.5), 1.4)(x, y)+.35*near_to((OUT, 0), 1.2)(x, y)+.35*near_to((IN, 0), 1.2)(x, y)+.45*(.5+.5*math.sin(x*2.3+y)*math.sin(y*3.1-x*.8)))
def fixed(): slab(T, damp); base(); wall(); roof(); on_roof(); ladder(); window(); pump(); inlet()
def pool(): tint(1.); faces(PAINT, [c*.985 for c in CORNERS], [tuple(range(8))])


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('Gauge', None, Matrix.Translation((GAUGE, 0, FLOOR+.1)), column), ('Pool', None, Matrix.Translation((0, 0, FULL)), pool), ('Glass', None, Matrix.Identity(4), glass)]
MARKS = {'Port_liquid_in': (-5, 0, .65), 'Port_liquid_out': (5, 0, .65)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); [drum.material(n, (1., 1., 1.)) for n in (COAT, GALV, BOARDS, GLASS)]; export(PARTS, MARKS, (Path(q.output)/'liquid_storage_salvage.glb').resolve(), pictures, (5., 3.), 6.7)
