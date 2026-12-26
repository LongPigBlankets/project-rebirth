"""The grade 1 Mixer on its 12 x 10 m plot: two tractor wheels roll round a brick pan and knead concrete.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/wheel_pan_builder.py -- --output assets/buildings/mixer

After the mockup .asset-image/concepts/steelworks-g1/mixer_g1_wheel_pan-v1.png (approved by the owner, 26 December 2026).

How it works. Two people walk round the pan and push the upright poles of a long beam. The beam turns a collar on the fixed mast; the
collar carries an axle with a tractor wheel at each end, and two ploughs that turn the mix back under the wheels. Sand comes in at the
west edge (0.8 m) and is shovelled over the kerb with cement from the shed. Water comes in at the north edge (0.65 m), rises into the tank and runs
to the pan under the paving, because nothing may stand in the way of the poles. The mix leaves by a gate in the kerb, down a chute under the
plank bridge that the walkers cross, into a trough that ends at the east edge (0.8 m).
Blender's axes: X east, Y north, Z up, metres. Lengths below count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T = .15; HALF = (6., 5.); PLOT_AT = Matrix.Translation(V((-6., -5., 0)))
X, Y = 7.5, 5.45                     # the pan
IN, OUT, FLOOR, KERB = 2.35, 2.62, .90, 1.24
ROLL, WHEEL, AXLE = 1.55, .84, FLOOR+.06+.84   # where a wheel runs, its radius and the height of its axle
WALK, BEAM = 3.4, 3.02               # the walkers' ring and the beam's height
TROUGH = 1.                          # the trough's line, from the south edge
SAND, CEMENT, MIX, WET = 'c2a26c', 'b3ada0', '8d8f90', '6c6f70'


def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def here(x, y, z=0.): return placed(Matrix.Translation(V((x, y, z))))
def mound(cx, cy, rx, ry, h, z0, hue, seed=4, power=1.35):
    """A loose heap, steepest halfway up, a little uneven."""
    r = random.Random(seed); n, m = (30, 9) if near() else (18, 6) if not far() else (10, 3); pts, cols = [], []; c = lin(hue, 1.)
    for j in range(m+1):
        t = j/m
        for i in range(n): a = math.tau*i/n; k = 1+.07*math.sin(3*a+1)+.05*math.sin(5*a); q = (1-t)*k; pts.append((cx+rx*q*math.cos(a), cy+ry*q*math.sin(a), z0+h*(1-(1-t)**power)+(r.uniform(-.025, .025) if 0 < j < m else 0))); v = r.uniform(.84, 1.06); cols.append([x*v for x in c])
    faces(CON, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], True, cols)
def sack(x, y, z, turn, seed, hue=CEMENT):
    """A paper sack of cement lying flat, plump in the middle."""
    r = random.Random(seed); L, W, H = .40, .26, .17; n, m = (6, 4) if near() else (3, 2) if not far() else (1, 1); c = lin(hue, r.uniform(.80, 1.0)); c2, s2 = math.cos(turn), math.sin(turn)
    def p(u, v, k): b = (1-abs(u)**3)*(1-abs(v)**3); a, q = u*L*(1-.05*v*v), v*W*(1-.05*u*u); return (x+a*c2-q*s2, y+a*s2+q*c2, z+H/2+k*(H*.18+H*.32*b))
    top = [p(-1+2*i/n, -1+2*j/m, 1) for j in range(m+1) for i in range(n+1)]; low = [p(-1+2*i/n, -1+2*j/m, -1) for j in range(m+1) for i in range(n+1)]; f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    faces(CON, top, f, True, [c]*len(top)); faces(CON, low, [tuple(reversed(q)) for q in f], True, [[k*.6 for k in c]]*len(low))
    edge = [i for i in range(n+1)]+[(j+1)*(n+1)-1 for j in range(1, m+1)]+[m*(n+1)+i for i in range(n-1, -1, -1)]+[j*(n+1) for j in range(m-1, 0, -1)]; k = len(edge); q = [low[i] for i in edge]+[top[i] for i in edge]; faces(CON, q, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], True, [[v*.72 for v in c]]*k+[c]*k)
    if near(): tint(.7, '8a5a3c'); a = V((x, y, z+H*1.0)); d = V((c2, s2, 0)); bar(CON, a-d*.13, a+d*.13, .16, .012)


# ------------------------------------------------------------------ what moves
def rotor():
    """Collar, axle, ploughs and beam, drawn with the axle along X round the mast's foot."""
    tint(.70); rev(IRON, [(1.62, .20), (1.62, .27), (2.40, .27), (2.40, .20)], 22); rev(RUST, [(BEAM-.34, .20), (BEAM-.34, .30), (BEAM+.32, .30), (BEAM+.32, .20)], 22); tint(.80, '7e4a3e'); rev(PAINT, [(2.40, .215), (BEAM-.34, .215)], 20)
    bolts(1.70, .27, 8, .05); bolts(2.32, .27, 8, .05)
    with placed(Matrix.Translation(V((0, 0, AXLE))) @ AXIS['X']):
        for s in (-1, 1):
            a, b = sorted((s*.22, s*(ROLL-.31))); tint(.66); rev(RUST, [(a, .13), (b, .13)], 16); a, b = sorted((s*(ROLL-.31), s*(ROLL+.52))); tint(.75); rev(IRON, [(a, 0), (a, .085), (b, .085), (b, 0)], 14); a, b = sorted((s*(ROLL-.36), s*(ROLL-.28))); tint(.7); rev(RUST, [(a, .13), (a, .22), (b, .22), (b, .13)], 16); a, b = sorted((s*(ROLL+.40), s*(ROLL+.48))); rev(RUST, [(a, 0), (a, .15), (b, .15), (b, 0)], 12)
    # The ploughs: one scrapes the kerb, the other the hub.
    for s, r, turn in ((1, 1.98, .62), (-1, 1.16, -.62)):
        tint(.68); bar(RUST, (0, s*.24, 2.28), (0, s*(r+.05), 2.28), .11, .09); bar(RUST, (0, s*.25, 1.75), (0, s*r*.80, 2.24), .07, .06); bar(RUST, (0, s*r, 2.32), (0, s*r, FLOOR+.30), .08, .08); c, k = math.cos(turn), math.sin(turn)
        q = [V((c*u*.36-k*(v+w), s*r+k*u*.36+c*(v+w), z)) for z, w in ((FLOOR+.035, .10*s), (FLOOR+.50, -.02*s)) for u, v in ((-1, -.018), (1, -.018), (1, .018), (-1, .018))]; tint(.60, '8a6a55'); g.hexa(ZINC, q)
        tint(.55); far() or [box(IRON, (0, s*r, z), (.14, .14, .06)) for z in (2.28, FLOOR+.42)]
    # The beam: two lengths of old timber bolted to the collar, stayed from the mast's head, with a pole at each end to push.
    for s in (-1, 1):
        tint(.92 if s > 0 else .82); bar(WOOD, (s*.20, 0, BEAM), (s*3.72, 0, BEAM), .17, .22); tint(.7); box(RUST, (s*.52, 0, BEAM), (.70, .21, .14)); near() and [box(IRON, (s*x, k*.115, BEAM), (.05, .04, .05)) for x in (.30, .52, .74) for k in (-1, 1)]
        tint(.62); far() or bar(RUST, (s*.26, 0, BEAM+.86), (s*2.55, 0, BEAM+.12), .035); box(RUST, (s*2.55, 0, BEAM), (.10, .20, .26)); tint(.9); tube(WOOD, [(s*WALK, 0, 1.30), (s*WALK, 0, BEAM+.02)], .042, 8); tint(.65); box(RUST, (s*WALK, 0, BEAM), (.16, .20, .27)); tint(.45); far() or [tube(BLACK, [(s*WALK, 0, z), (s*WALK, 0, z+.26)], .050, 8) for z in (1.55, 2.02)]
    tint(.7); rev(RUST, [(BEAM+.78, .10), (BEAM+.78, .30), (BEAM+.90, .30), (BEAM+.90, .10)], 18)
def roller(s):
    with placed(AXIS['X']): wheel(WHEEL, .50, RED, True)
    if near(): # Dried mix in the tread and on the rim.
        r = random.Random(3+s); tint(.8, MIX)
        for i in range(26): a = r.uniform(0, 6.28); w = r.uniform(-.2, .2); box(CON, (w, (WHEEL+.004)*math.cos(a), (WHEEL+.004)*math.sin(a)), (r.uniform(.05, .12), .05, .03) if abs(math.sin(a)) > .7 else (r.uniform(.05, .12), .03, .05))
def fresh():
    """The wet mix, which is there only while the Mixer works: in the pan, on the chute and in the trough."""
    n, m = (60, 9) if near() else (32, 5) if not far() else (16, 2); pts, cols = [], []; r = random.Random(8); c = lin(WET, 1.)
    for j in range(m+1):
        q = .76+(IN-.78)*j/m
        for i in range(n): a = math.tau*i/n; w = 0 if far() else .035*math.sin(9*q+2*a)+.025*math.sin(3*a+4*q)+r.uniform(-.012, .012); pts.append((X+q*math.cos(a), Y+q*math.sin(a), FLOOR+.15+w)); v = .9+4*w; cols.append([x*v for x in c])
    faces(CON, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)], True, cols)
    tint(1., WET); y = Y-OUT; g.hexa(CON, [(X+u*.36, yy, zz+dz) for dz in (0, .05) for u, yy, zz in ((-1, TROUGH+.10, .69), (1, TROUGH+.10, .69), (1, y+.30, FLOOR+.02), (-1, y+.30, FLOOR+.02))])
    k = 16 if near() else 6 if not far() else 1; x0, x1 = X-.52, 12.; q = [(x0+(x1-x0)*i/k, TROUGH+s*.29, .66-.05*i/k+(0 if far() else r.uniform(-.015, .02))) for i in range(k+1) for s in (-1, 1)]; faces(CON, q, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(k)], True, [[x*r.uniform(.85, 1.08) for x in c] for _ in q])


# ------------------------------------------------------------------ what stands still
def pan():
    """A ring of brick under a concrete kerb; the floor is a steel plate worn bright where the wheels run."""
    n = 64; gate = .47
    with here(X, Y):
        a = math.asin(gate/OUT); start, span = -math.pi/2+a, math.tau-2*a; c = lin(CEMENT, .62)
        tint(.80); rev(BRICKS, [(T-.02, OUT), (KERB-.16, OUT)], n, None, start, span); tint(.72); rev(CON, [(KERB-.16, OUT), (KERB-.16, OUT+.06), (KERB, OUT+.05), (KERB, IN-.03), (KERB-.16, IN)], n, None, start, span); tint(.50); rev(CON, [(KERB-.16, IN), (FLOOR-.02, IN)], n, None, start, span)
        d = lin('74787a', .8); rev(ZINC, [(FLOOR, IN+.02), (FLOOR, 2.05), (FLOOR, 1.15), (FLOOR, .70)], n, [blend(d, STAIN, .45), d, d, blend(d, STAIN, .5)])
        # Hub, mast and its foot.
        tint(.80); rev(BRICKS, [(FLOOR-.02, .72), (1.44, .72)], 30); tint(.72); rev(CON, [(1.44, .78), (1.54, .76), (1.54, 0)], 30); tint(.65); rev(IRON, [(1.54, .46), (1.60, .46), (1.60, .19)], 24); bolts(1.61, .37, 8, .06); tint(.95, 'a5aaab'); rev(ZINC, [(1.60, .185), (BEAM+1.06, .185)], 20); tint(.6); rev(RUST, [(BEAM+1.06, .22), (BEAM+1.13, .22), (BEAM+1.13, 0)], 18)
        if near(): # Mix that slopped over the kerb and ran down it.
            r = random.Random(5); tint(.62, MIX)
            for _ in range(26): t = r.uniform(start+.15, start+span-.15); L = r.uniform(.05, .15); p = V((math.cos(t), math.sin(t), 0))*(OUT+.052); bar(CON, p+UP*(KERB-.005), p+UP*(KERB-L), r.uniform(.03, .16), .012)
    # Gate: a steel plate lifted by hand in two channels.
    y = Y-OUT; tint(.70); [box(RUST, (X+s*(gate+.05), y+.10, (T+1.72)/2), (.12, .46, 1.72-T)) for s in (-1, 1)]; box(RUST, (X, y+.10, 1.74), (1.16, .16, .10)); tint(.55); box(CON, (X, y+.10, (T+FLOOR)/2-.01), (2*gate, .50, FLOOR-T-.02)); tint(.62, '7e4a3e'); box(PAINT, (X, y+.10, 1.36), (2*gate, .05, .44)); tint(.6); far() or [bar(IRON, (X+s*.22, y+.10, 1.56), (X+s*.22, y+.10, 1.98), .035) for s in (-1, 1)]; bar(IRON, (X-.27, y+.10, 1.98), (X+.27, y+.10, 1.98), .045)
    # Chute and trough.
    lo, hi = TROUGH+.16, y-.08; tint(.72); g.hexa(ZINC, [(X+u*.45, yy, zz+dz) for dz in (-.03, 0) for u, yy, zz in ((-1, lo, .70), (1, lo, .70), (1, hi, FLOOR), (-1, hi, FLOOR))])
    for s in (-1, 1): tint(.68); g.hexa(ZINC, [(X+s*.45-.015, lo, .68), (X+s*.45+.015, lo, .68), (X+s*.45+.015, hi, FLOOR-.02), (X+s*.45-.015, hi, FLOOR-.02), (X+s*.45-.015, lo, .82), (X+s*.45+.015, lo, .82), (X+s*.45+.015, hi, FLOOR+.10), (X+s*.45-.015, hi, FLOOR+.10)])
    x0, x1 = X-.62, 12.; tint(.74); box(ZINC, ((x0+x1)/2, TROUGH, .52), (x1-x0, .70, .04)); [box(ZINC, ((x0+x1)/2, TROUGH+s*.345, .66), (x1-x0, .03, .28)) for s in (-1, 1)]; box(ZINC, (x0+.015, TROUGH, .66), (.03, .70, .28)); tint(.66); [bar(RUST, (x0, TROUGH+s*.36, .80), (x1, TROUGH+s*.36, .80), .06, .035) for s in (-1, 1)]
    for x in (7.3, 9.0, 10.5, 11.75): tint(.62); box(RUST, (x, TROUGH, .46), (.10, .86, .08)); [bar(RUST, (x, TROUGH+s*.36, T), (x, TROUGH+s*.36, .46), .08) for s in (-1, 1)]
def bridge():
    """Planks laid across the walkers' ring, over the chute: up a ramp, level, and down."""
    r0, r1, top = 2.86, 3.94, 1.06; r = random.Random(6); A, B = math.radians(14), math.radians(45); pitch = .235/WALK; k = int(B/pitch); z = lambda a: top if abs(a) <= A else T+.05+(top-T-.05)*(B-abs(a))/(B-A)
    p = lambda a, q, h: V((X+q*math.sin(a), Y-q*math.cos(a), h))
    for i in range(-k, k) if not far() else range(-4, 4):
        a, b = (i*pitch, (i+1)*pitch) if not far() else (B*i/4, B*(i+1)/4); b2 = b-(.012/WALK); lo, hi = r0-r.uniform(0, .05), r1+r.uniform(-.06, .04); tint(r.uniform(.62, .95)); g.hexa(WOOD, [p(w, q, z(w)+dz) for dz in (-.045, 0) for w, q in ((a, lo), (b2, lo), (b2, hi), (a, hi))])
    for q in (3.0, 3.8):
        tint(.72); w = [-B+.06, -A, A, B-.06]; [bar(WOOD, p(a, q, z(a)-.12), p(b, q, z(b)-.12), .10, .15) for a, b in zip(w, w[1:])]
        for a in (-A-.02, A+.02): bar(WOOD, p(a, q, T), p(a, q, top-.16), .12)
    if not far(): tint(.70); [bar(WOOD, p(a, 3.0, .35), p(a, 3.8, .85), .08, .05) for a in (-A-.02, A+.02)]
def sand():
    """The sand bay: railway sleepers on three sides, open to the west edge where the sand is tipped."""
    x1, y0, y1, h = 3.15, 1.05, 4.95, 1.30; r = random.Random(2); k = 5; s = (h-T)/k
    for i in range(k):
        z = T+s*(i+.5)
        for y in (y0+.11, y1-.11): e = r.uniform(0, .10); tint(r.uniform(.42, .62)); box(WOOD, ((.06+x1-.24)/2+e/2, y, z), (x1-.30-e, .22, s-.012))
        if True: # A gap in the east wall lets the shovels in.
            for a, b in ((y0+.02, 2.25), (3.75, y1-.02)): tint(r.uniform(.42, .62)); box(WOOD, (x1-.12, (a+b)/2, z), (.22, b-a, s-.012))
    for x, y in ((.55, y0-.04), (2.3, y0-.04), (.55, y1+.04), (2.3, y1+.04), (x1+.03, 2.18), (x1+.03, 3.82), (x1+.03, y0+.2), (x1+.03, y1-.2)): tint(.66); bar(RUST, (x, y, T), (x, y, h+.10), .10, .08)
    mound(1.52, 3., 1.42, 1.66, 1.12, T, SAND); r = random.Random(9)
    if near(): [stone(V((r.uniform(.3, 3.9), r.uniform(1.5, 4.5), T+.01)), r.uniform(.03, .06), r, CON, 1.5) for _ in range(24)]
    # A lip at the west edge, so that sand from a belt or trough falls inside.
    tint(.66); box(ZINC, (.04, 3., .47), (.06, 2.0, .62)); [bar(RUST, (.05, 3.+q, T), (.05, 3.+q, .80), .08) for q in (-1.0, 1.0)]
    tint(.8); bar(WOOD, (3.35, 3.35, T+.02), (3.22, 3.95, 1.45), .035); tint(.6); far() or box(IRON, (3.37, 3.27, T+.12), (.24, .05, .30))
    # Barrow.
    with here(4.05, 1.0):
        tint(.90, GREEN); g.hexa(PAINT, [(-.42, -.24, .42), (.28, -.20, .42), (.28, .20, .42), (-.42, .24, .42), (-.55, -.34, .78), (.50, -.32, .74), (.50, .32, .74), (-.55, .34, .78)]); tint(.7); [bar(RUST, (.55, s*.12, .26), (-1.05, s*.27, .58), .045) for s in (-1, 1)]; [bar(RUST, (-.35, s*.20, .46), (-.42, s*.24, T), .04) for s in (-1, 1)]; tint(1., SAND); mound(-.02, 0, .40, .24, .16, .72, SAND)
        with placed(Matrix.Translation(V((.62, 0, .34))) @ AXIS['Y']): wheel(.19, .09, IVORY)
def shed():
    """Cement keeps dry on pallets under a corrugated roof."""
    x0, x1, y0, y1 = .28, 3.22, 6.45, 9.72; lo, hi = 2.55, 3.15
    for x in (x0, x1):
        for y, h in ((y0, lo), (y1, hi)): tint(.80); bar(WOOD, (x, y, T), (x, y, h), .16); tint(.7); box(CON, (x, y, T+.05), (.34, .34, .12))
    for y, h, s in ((y0, lo, 1), (y1, hi, -1)):
        tint(.78); bar(WOOD, (x0-.12, y, h+.06), (x1+.12, y, h+.06), .12, .17); far() or [bar(WOOD, (x+k*.62, y, h-.02), (x, y, h-.62), .08) for x, k in ((x0, 1), (x1, -1))]
    tint(.72); [bar(WOOD, (x, y0-.35, lo+.10), (x, y1+.18, hi+.18), .09, .12) for x in (x0, x0+.98, x0+1.96, x1)]; cladding((x0-.20, y0-.42, lo+.18), (0, y1-y0+.66, hi-lo+.12), (x1-x0+.40, 0, 0), .72, .62, 1., 7)
    tint(.75); [bar(WOOD, (x0+.05, y1, z), (x1-.05, y1, z), .05, .20) for z in ((.6, 1.0, 1.4) if not far() else (1.0,))]
    for a, b in ((.42, 1.72), (1.86, 3.10)):
        planks(a, b, 6.85, 9.35, .30, 'x', .16, .035, WOOD, 4); tint(.6); [box(WOOD, (x, 8.1, .21), (.10, 2.4, .12)) for x in (a+.08, (a+b)/2, b-.08)]
        for i in range(2):
            for j in range(4):
                for k in range(5-(j == 0)*2-(i == 1 and a > 1 and j < 2)): e = random.Random(i*50+j*7+k+int(a*9)); sack(a+.33+i*.62+e.uniform(-.02, .02), 7.17+j*.62+e.uniform(-.02, .02), .325+k*.175, math.pi/2+e.uniform(-.07, .07), i*50+j*7+k)
def water():
    """An old header tank on a timber stand. Its pipe to the pan runs under the paving."""
    cx, cy, h, r = 4.15, 9.2, 2.62, .64
    for x, y in SQUARE: tint(.78); bar(WOOD, (cx+x*.52, cy+y*.52, T), (cx+x*.46, cy+y*.46, h), .13); tint(.7); box(CON, (cx+x*.52, cy+y*.52, T+.05), (.26, .26, .12))
    for a, b in zip([(-1, -1), (1, -1), (1, 1), (-1, 1)], [(1, -1), (1, 1), (-1, 1), (-1, -1)]): far() or [tint(.72) or bar(WOOD, (cx+a[0]*.51, cy+a[1]*.51, z0), (cx+b[0]*.48, cy+b[1]*.48, z1), .07, .05) for z0, z1 in ((.4, 1.35), (1.4, 2.4))]
    planks(cx-.70, cx+.70, cy-.70, cy+.70, h+.03, 'x', .2, .06, WOOD, 8)
    with here(cx, cy, h+.06):
        [shell([(a, r), (b, r)], BLUE, 30, 1., stain=.45, turn=i*.5) for i, (a, b) in enumerate(((0, .46), (.46, .92), (.92, 1.36)))]; tint(.75); far() or [hoop(z, r, .05, .025, RUST, 30) for z in (.02, .46, .92, 1.36)]; c = lin(BLUE, .95); rev(PAINT, [(1.36, r+.03), (1.40, r+.03), (1.52, .20), (1.52, 0)], 30, [blend(c, STAIN, .4), c, c, blend(c, STAIN, .2)]); tint(.6); rev(RUST, [(1.50, .14), (1.58, .14), (1.58, 0)], 14)
    tint(.74); x = 5.; tube(ZINC, [(x, 9.6, .65), (x, 9.28, .65), (x, 9.28, h+1.18), (cx+.40, 9.28, h+1.18)], .055, 10, .12)
    with spot((x, 9.55, .65), 'Y'): tint(.85); pipe_end(.075, .45, ZINC, .15)
    tint(.8); box(CON, (x, 9.7, .32), (.26, .20, .34)); tint(.9, RED)
    # Down from the tank, through the paving, up at the pan's kerb with a hand valve.
    t = math.radians(128); p = V((math.cos(t), math.sin(t), 0)); q = V((X, Y, 0))+p*(OUT+.10); tint(.70); tube(ZINC, [(cx+.45, cy-.30, h+.04), (cx+.72, cy-.72, h-.2), (cx+.72, cy-.72, T)], .05, 10, .14); tube(ZINC, [q+UP*T, q+UP*1.62, q-p*.52+UP*1.62, q-p*.52+UP*1.44], .05, 10, .12); tint(.66); [box(CON, (a.x, a.y, T+.02), (.30, .30, .06)) for a in (q, V((cx+.72, cy-.72, 0)))]
    with spot(q+p*.10+UP*1.30, tuple(p)): tint(.95, RED); handwheel(.10, 4, PAINT, .016)
    a, b = V((cx+.72, cy-.72, T+.005)), q+UP*(T+.005); tint(.44); far() or bar(CON, a, b, .34, .012)   # the trench, filled again
def yard():
    for x, y, hue, lid in ((11.45, 9.5, RED, True), (10.75, 9.58, GREEN, True), (11.52, 8.82, BLUE, False)): barrel(x, y, hue, T, lid)
    tint(.8); [bar(WOOD, (8.3+i*.02, 9.55-i*.10, T+.06+.0*i), (10.1+i*.03, 9.62-i*.10, T+.06), .09, .07) for i in range(4)]
    if not far(): # Two buckets by the shed, one with a skin of mix.
        for x, y in ((3.72, 7.0), (3.62, 6.55)):
            with here(x, y, T): tint(.75); rev(ZINC, [(0, 0), (0, .12), (.28, .16), (.28, .14), (.06, .11), (.06, 0)], 16)


def fixed():
    ring_ = lambda x, y: max(0, 1-abs(math.hypot(x-(X-6), y-(Y-5))-WALK)/.75)*.55
    spots = [near_to((X-6, Y-2.7-5), 1.6), near_to((3.4-6, 3.-5), 1.8), near_to((1.7-6, 8.-5), 2.0)]
    slab(T, lambda x, y: max(ring_(x, y), .5*max(f(x, y) for f in spots)), 5)
    with placed(PLOT_AT): pan(); bridge(); sand(); shed(); water(); yard()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('MixerRotor', None, at(X, Y) , rotor), ('MixerWheelA', 'MixerRotor', Matrix.Translation(V((ROLL, 0, AXLE))), lambda: roller(1)), ('MixerWheelB', 'MixerRotor', Matrix.Translation(V((-ROLL, 0, AXLE))), lambda: roller(-1)), ('MixerFresh', None, PLOT_AT, fresh)]
MARKS = {'Port_loose_in': (-6, -2, .8), 'Port_water_in': (-1, 5, .65), 'Port_batch_out': (6, TROUGH-5, .8)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'mixer_wheel_pan.glb').resolve(), pictures, HALF, 4.4)
