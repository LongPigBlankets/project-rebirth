"""The grade 1 Mixer on its 16 x 20 m plot: two tractor wheels roll round a brick pan and knead concrete.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/wheel_pan_builder.py -- --output assets/buildings/mixer

After the mockup .asset-image/concepts/steelworks-g1/mixer_g1_wheel_pan-v1.png (approved by the owner, 26 December 2026). Later that day the
owner asked for one footprint for all three grades, so the pan grew from 5.2 to 7.9 m and the yard round it with it.

How it works. Two people walk round the pan and push the upright poles of a long beam. The beam turns a collar on the fixed mast; the
collar carries an axle with a tractor wheel at each end, and two ploughs that turn the mix back under the wheels. Sand comes in at the
west edge (0.8 m), rubble lies in the bay beside it, and both are shovelled over the kerb with cement from the shed. Water comes in at the north edge (0.65 m), rises into the tank and runs
to the pan under the paving, because nothing may stand in the way of the poles. The mix leaves by a gate in the kerb, down a chute under the
plank bridge that the walkers cross, into a trough that ends at the east edge (0.8 m).
Blender's axes: X east, Y north, Z up, metres. Lengths below count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T = .15; HALF = (8., 10.); PLOT_AT = Matrix.Translation(V((-8., -10., 0)))
X, Y = 10.35, 6.95                    # the pan
IN, OUT, FLOOR, KERB = 3.65, 3.95, .90, 1.24
ROLL, WHEEL, AXLE = 2.45, 1.05, FLOOR+.06+1.05   # where a wheel runs, its radius and the height of its axle
WALK, BEAM = 4.85, 3.45              # the walkers' ring and the beam's height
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
    tint(.70); rev(IRON, [(1.62, .20), (1.62, .27), (2.62, .27), (2.62, .20)], 22); rev(RUST, [(BEAM-.34, .20), (BEAM-.34, .30), (BEAM+.32, .30), (BEAM+.32, .20)], 22); tint(.80, '7e4a3e'); rev(PAINT, [(2.62, .215), (BEAM-.34, .215)], 20)
    bolts(1.70, .27, 8, .05); bolts(2.54, .27, 8, .05)
    with placed(Matrix.Translation(V((0, 0, AXLE))) @ AXIS['X']):
        for s in (-1, 1):
            a, b = sorted((s*.22, s*(ROLL-.31))); tint(.66); rev(RUST, [(a, .13), (b, .13)], 16); a, b = sorted((s*(ROLL-.31), s*(ROLL+.52))); tint(.75); rev(IRON, [(a, 0), (a, .085), (b, .085), (b, 0)], 14); a, b = sorted((s*(ROLL-.36), s*(ROLL-.28))); tint(.7); rev(RUST, [(a, .13), (a, .22), (b, .22), (b, .13)], 16); a, b = sorted((s*(ROLL+.40), s*(ROLL+.48))); rev(RUST, [(a, 0), (a, .15), (b, .15), (b, 0)], 12)
    # The ploughs: one scrapes the kerb, the other the hub.
    for s, r, turn in ((1, IN-.37, .62), (-1, 1.20, -.62)):
        tint(.68); bar(RUST, (0, s*.24, 2.48), (0, s*(r+.05), 2.48), .11, .09); bar(RUST, (0, s*.25, 1.75), (0, s*r*.80, 2.44), .07, .06); bar(RUST, (0, s*r, 2.52), (0, s*r, FLOOR+.30), .08, .08); c, k = math.cos(turn), math.sin(turn)
        q = [V((c*u*.36-k*(v+w), s*r+k*u*.36+c*(v+w), z)) for z, w in ((FLOOR+.035, .10*s), (FLOOR+.50, -.02*s)) for u, v in ((-1, -.018), (1, -.018), (1, .018), (-1, .018))]; tint(.60, '8a6a55'); g.hexa(ZINC, q)
        tint(.55); far() or [box(IRON, (0, s*r, z), (.14, .14, .06)) for z in (2.48, FLOOR+.42)]
    # The beam: two lengths of old timber bolted to the collar, stayed from the mast's head, with a pole at each end to push.
    for s in (-1, 1):
        tint(.92 if s > 0 else .82); bar(WOOD, (s*.20, 0, BEAM), (s*(WALK+.33), 0, BEAM), .19, .25); tint(.7); box(RUST, (s*.52, 0, BEAM), (.70, .21, .14)); near() and [box(IRON, (s*x, k*.115, BEAM), (.05, .04, .05)) for x in (.30, .52, .74) for k in (-1, 1)]
        tint(.62); far() or bar(RUST, (s*.26, 0, BEAM+.86), (s*WALK*.75, 0, BEAM+.12), .035); box(RUST, (s*WALK*.75, 0, BEAM), (.10, .20, .26)); tint(.9); tube(WOOD, [(s*WALK, 0, 1.30), (s*WALK, 0, BEAM+.02)], .042, 8); tint(.65); box(RUST, (s*WALK, 0, BEAM), (.16, .20, .27)); tint(.45); far() or [tube(BLACK, [(s*WALK, 0, z), (s*WALK, 0, z+.26)], .050, 8) for z in (1.55, 2.02)]
    tint(.7); rev(RUST, [(BEAM+.78, .10), (BEAM+.78, .30), (BEAM+.90, .30), (BEAM+.90, .10)], 18)
def roller(s):
    with placed(AXIS['X']): wheel(WHEEL, .62, RED, True)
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
    k = 16 if near() else 6 if not far() else 1; x0, x1 = X-.52, 16.; q = [(x0+(x1-x0)*i/k, TROUGH+s*.29, .66-.05*i/k+(0 if far() else r.uniform(-.015, .02))) for i in range(k+1) for s in (-1, 1)]; faces(CON, q, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(k)], True, [[x*r.uniform(.85, 1.08) for x in c] for _ in q])


# ------------------------------------------------------------------ what stands still
def pan():
    """A ring of brick under a concrete kerb; the floor is a steel plate worn bright where the wheels run."""
    n = 84; gate = .47
    with here(X, Y):
        a = math.asin(gate/OUT); start, span = -math.pi/2+a, math.tau-2*a; c = lin(CEMENT, .62)
        tint(.80); rev(BRICKS, [(T-.02, OUT), (KERB-.16, OUT)], n, None, start, span); tint(.72); rev(CON, [(KERB-.16, OUT), (KERB-.16, OUT+.06), (KERB, OUT+.05), (KERB, IN-.03), (KERB-.16, IN)], n, None, start, span); tint(.50); rev(CON, [(KERB-.16, IN), (FLOOR-.02, IN)], n, None, start, span)
        d = lin('74787a', .8); rev(ZINC, [(FLOOR, IN+.02), (FLOOR, ROLL+.50), (FLOOR, ROLL-.45), (FLOOR, .70)], n, [blend(d, STAIN, .45), d, d, blend(d, STAIN, .5)])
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
    x0, x1 = X-.62, 16.; tint(.74); box(ZINC, ((x0+x1)/2, TROUGH, .52), (x1-x0, .70, .04)); [box(ZINC, ((x0+x1)/2, TROUGH+s*.345, .66), (x1-x0, .03, .28)) for s in (-1, 1)]; box(ZINC, (x0+.015, TROUGH, .66), (.03, .70, .28)); tint(.66); [bar(RUST, (x0, TROUGH+s*.36, .80), (x1, TROUGH+s*.36, .80), .06, .035) for s in (-1, 1)]
    for x in (10.1, 11.9, 13.9, 15.75): tint(.62); box(RUST, (x, TROUGH, .46), (.10, .86, .08)); [bar(RUST, (x, TROUGH+s*.36, T), (x, TROUGH+s*.36, .46), .08) for s in (-1, 1)]
def bridge():
    """Planks laid across the walkers' ring, over the chute: up a ramp, level, and down."""
    r0, r1, top = WALK-.54, WALK+.54, 1.06; r = random.Random(6); A, B = math.radians(10), math.radians(32); pitch = .235/WALK; k = int(B/pitch); z = lambda a: top if abs(a) <= A else T+.05+(top-T-.05)*(B-abs(a))/(B-A)
    p = lambda a, q, h: V((X+q*math.sin(a), Y-q*math.cos(a), h))
    for i in range(-k, k) if not far() else range(-4, 4):
        a, b = (i*pitch, (i+1)*pitch) if not far() else (B*i/4, B*(i+1)/4); b2 = b-(.012/WALK); lo, hi = r0-r.uniform(0, .05), r1+r.uniform(-.06, .04); tint(r.uniform(.62, .95)); g.hexa(WOOD, [p(w, q, z(w)+dz) for dz in (-.045, 0) for w, q in ((a, lo), (b2, lo), (b2, hi), (a, hi))])
    for q in (WALK-.4, WALK+.4):
        tint(.72); w = [-B+.06, -A, A, B-.06]; [bar(WOOD, p(a, q, z(a)-.12), p(b, q, z(b)-.12), .10, .15) for a, b in zip(w, w[1:])]
        for a in (-A-.02, A+.02): bar(WOOD, p(a, q, T), p(a, q, top-.16), .12)
    if not far(): tint(.70); [bar(WOOD, p(a, WALK-.4, .35), p(a, WALK+.4, .85), .08, .05) for a in (-A-.02, A+.02)]
def bay(y0, y1, hue, seed, port):
    """A bay of railway sleepers on three sides, open to the west edge where the goods are tipped."""
    x1, h = 4.55, 1.45; r = random.Random(seed); k = 5; s = (h-T)/k; m = (y0+y1)/2
    for i in range(k):
        z = T+s*(i+.5)
        for y in (y0+.11, y1-.11): e = r.uniform(0, .10); tint(r.uniform(.42, .62)); box(WOOD, ((.06+x1-.24)/2+e/2, y, z), (x1-.30-e, .22, s-.012))
        for a, b in ((y0+.02, m-.75), (m+.75, y1-.02)): tint(r.uniform(.42, .62)); box(WOOD, (x1-.12, (a+b)/2, z), (.22, b-a, s-.012))   # a gap lets the shovels in
    for x, y in ((.55, y0-.04), (3.4, y0-.04), (.55, y1+.04), (3.4, y1+.04), (x1+.03, m-.82), (x1+.03, m+.82), (x1+.03, y0+.2), (x1+.03, y1-.2)): tint(.66); bar(RUST, (x, y, T), (x, y, h+.10), .10, .08)
    mound(2.12, m, 1.98, (y1-y0)/2-.28, 1.40, T, hue, seed)
    if near(): [stone(V((r.uniform(.3, x1+.8), r.uniform(y0+.4, y1-.4), T+.01)), r.uniform(.03, .06), r, CON, 1.5) for _ in range(24)]
    if port: # A lip at the west edge, so that sand from a belt or trough falls inside.
        tint(.66); box(ZINC, (.04, m, .47), (.06, 2.0, .62)); [bar(RUST, (.05, m+q, T), (.05, m+q, .80), .08) for q in (-1.0, 1.0)]
    else:
        tint(.55); [bar(WOOD, (.12, m-1.2, T+.12+.22*q), (.12, m+1.2, T+.12+.22*q), .16, .21) for q in range(2)]
    tint(.8); bar(WOOD, (x1+.20, m+.95, T+.02), (x1+.07, m+1.5, 1.6), .035); tint(.6); far() or box(IRON, (x1+.22, m+.87, T+.12), (.24, .05, .30))
def barrow(x, y, turn, hue, load):
    with placed(Matrix.Translation(V((x, y, 0))) @ Matrix.Rotation(turn, 4, 'Z')):
        tint(.90, hue); g.hexa(PAINT, [(-.42, -.24, .42), (.28, -.20, .42), (.28, .20, .42), (-.42, .24, .42), (-.55, -.34, .78), (.50, -.32, .74), (.50, .32, .74), (-.55, .34, .78)]); tint(.7); [bar(RUST, (.55, s*.12, .26), (-1.05, s*.27, .58), .045) for s in (-1, 1)]; [bar(RUST, (-.35, s*.20, .46), (-.42, s*.24, T), .04) for s in (-1, 1)]
        if load: tint(1., load); mound(-.02, 0, .40, .24, .16, .72, load)
        with placed(Matrix.Translation(V((.62, 0, .34))) @ AXIS['Y']): wheel(.19, .09, IVORY)
SHED = (.30, 9.15, 15.05, 19.62)
def shed():
    """One long corrugated roof: cement keeps dry on pallets under two bays of it, tools and spares under the third."""
    x0, x1, y0, y1 = SHED; lo, hi = 2.75, 3.65; W = (x1-x0)/3; posts = [x0+W*i for i in range(4)]
    for x in posts:
        for y, h in ((y0, lo), (y1, hi)): tint(.80); bar(WOOD, (x, y, T), (x, y, h), .18); tint(.7); box(CON, (x, y, T+.05), (.38, .38, .12))
    for y, h in ((y0, lo), (y1, hi)): tint(.78); bar(WOOD, (x0-.12, y, h+.06), (x1+.12, y, h+.06), .13, .19); far() or [bar(WOOD, (x+k*.62, y, h-.02), (x, y, h-.62), .08) for x in posts for k in (-1, 1) if x0-.1 < x+k*.62 < x1+.1]
    tint(.72); [bar(WOOD, (x, y0-.35, lo+.10), (x, y1+.18, hi+.18), .09, .13) for x in [x0+(x1-x0)*i/9 for i in range(10)]]; cladding((x0-.20, y0-.42, lo+.18), (0, y1-y0+.66, hi-lo+.12), (x1-x0+.40, 0, 0), .72, .40, 1., 7)
    tint(.75); [bar(WOOD, (x0+.05, y1, z), (x1-.05, y1, z), .05, .20) for z in ((.6, 1.0, 1.4, 1.8, 2.2) if not far() else (1.0, 2.0))]
    for p, x in enumerate((posts[0]+.16, posts[0]+1.58, posts[1]+.16, posts[1]+1.58)):
        a, b = x, x+1.26; planks(a, b, y0+.45, y1-.35, .30, 'x', .16, .035, WOOD, 4); tint(.6); [box(WOOD, (q, (y0+y1)/2+.05, .21), (.10, y1-y0-.9, .12)) for q in (a+.08, (a+b)/2, b-.08)]
        for i in range(2):
            for j in range(6):
                for k in range((5, 5, 3, 1)[p]-(j == 0)*1-(i == 1 and j < 2)): e = random.Random(i*50+j*7+k+p*9); sack(a+.33+i*.62+e.uniform(-.02, .02), y0+.79+j*.62+e.uniform(-.02, .02), .325+k*.175, math.pi/2+e.uniform(-.07, .07), i*50+j*7+k+p*400)
    # The third bay: a bench, spare tyres and a drum of grease for the bearings.
    x = posts[2]; planks(x+.35, x+2.55, y1-1.15, y1-.25, .98, 'x', .18, .06, WOOD, 3); tint(.7); [bar(WOOD, (q, y, T), (q, y, .95), .10) for q in (x+.45, x+2.45) for y in (y1-1.05, y1-.35)]; tint(.75); far() or [box(IRON, (x+.9, y1-.7, 1.10), (.30, .22, .18)), bar(WOOD, (x+1.4, y1-.9, 1.05), (x+1.9, y1-.5, 1.05), .05)]
    for i in range(2):
        with here(x+.95, y0+1.05, T+.32+.64*i): wheel(1.0, .62, RED, True)
    barrel(x+2.35, y0+.95, GREEN, T, True)
TANK = (13., 16.6, 3.05, 1.15)
def water():
    """An old header tank on a timber stand. Its pipe to the pan runs under the paving."""
    cx, cy, h, r = TANK; w = r*.80
    for x, y in SQUARE: tint(.78); bar(WOOD, (cx+x*(w+.10), cy+y*(w+.10), T), (cx+x*w, cy+y*w, h), .17); tint(.7); box(CON, (cx+x*(w+.10), cy+y*(w+.10), T+.05), (.38, .38, .12))
    for a, b in zip([(-1, -1), (1, -1), (1, 1), (-1, 1)], [(1, -1), (1, 1), (-1, 1), (-1, -1)]): far() or [tint(.72) or bar(WOOD, (cx+a[0]*(w+.06), cy+a[1]*(w+.06), z0), (cx+b[0]*(w+.02), cy+b[1]*(w+.02), z1), .08, .06) for z0, z1 in ((.45, 1.6), (1.65, 2.85))]
    planks(cx-r-.08, cx+r+.08, cy-r-.08, cy+r+.08, h+.03, 'x', .22, .07, WOOD, 8)
    with here(cx, cy, h+.07):
        [shell([(a, r), (b, r)], BLUE, 38, 1., stain=.45, turn=i*.5) for i, (a, b) in enumerate(((0, .62), (.62, 1.24), (1.24, 1.86)))]; tint(.75); far() or [hoop(z, r, .06, .03, RUST, 38) for z in (.02, .62, 1.24, 1.86)]; c = lin(BLUE, .95); rev(PAINT, [(1.86, r+.04), (1.91, r+.04), (2.12, .28), (2.12, 0)], 38, [blend(c, STAIN, .4), c, c, blend(c, STAIN, .2)]); tint(.6); rev(RUST, [(2.10, .18), (2.20, .18), (2.20, 0)], 16)
    y = 19.2; top = h+2.55; tint(.74); tube(ZINC, [(cx, 19.6, .65), (cx, y, .65), (cx, y, top), (cx, cy+.62, top), (cx, cy+.62, h+1.95)], .07, 12, .14)
    tint(.76); bar(WOOD, (cx+.20, y, T), (cx+.20, y, top-.25), .13); tint(.6); far() or [box(RUST, (cx+.08, y, z), (.22, .16, .05)) for z in (1.6, 3.2, 4.8)]
    with spot((cx, 19.55, .65), 'Y'): tint(.85); pipe_end(.075, .45, ZINC, .15)
    tint(.8); box(CON, (cx, 19.7, .32), (.26, .20, .34))
    # Down from the tank, through the paving, up at the pan's kerb with a hand valve.
    f = V((cx-.55, cy-r-.35, 0)); d = V((f.x-X, f.y-Y, 0)).normalized(); q = V((X, Y, 0))+d*(OUT+.10); tint(.70); tube(ZINC, [(f.x, cy-.55, h+.05), (f.x, cy-.55, h-.30), (f.x, f.y, h-.45), (f.x, f.y, T)], .06, 10, .14); tube(ZINC, [q+UP*T, q+UP*1.62, q-d*.52+UP*1.62, q-d*.52+UP*1.44], .05, 10, .12); tint(.66); [box(CON, (a.x, a.y, T+.02), (.30, .30, .06)) for a in (q, f)]
    with spot(q+d*.10+UP*1.30, tuple(d)): tint(.95, RED); handwheel(.10, 4, PAINT, .016)
    a, b = f+UP*(T+.005), q+UP*(T+.005); tint(.44); far() or bar(CON, a, b, .34, .012)   # the trench, filled again
def yard():
    for x, y, hue, lid in ((15.35, 19.35, RED, True), (15.42, 18.62, GREEN, True), (14.75, 19.42, BLUE, False)): barrel(x, y, hue, T, lid)
    # Timber for gates and poles, bricks to mend the pan, and what waits to be carted off.
    for j in range(3):
        for i in range(4-j): e = random.Random(j*9+i); tint(e.uniform(.62, .85)); bar(WOOD, (14.75+i*.27+j*.13, 13.0+e.uniform(-.1, .1), T+.20+j*.20), (14.75+i*.27+j*.13, 16.6+e.uniform(-.1, .1), T+.20+j*.20), .22, .18)
    tint(.6); [box(WOOD, (15.15, y, T+.05), (1.2, .12, .10)) for y in (13.5, 14.8, 16.1)]
    for x, y, k in ((1.1, 11.0, 6), (2.45, 10.9, 4)):
        planks(x-.55, x+.55, y-.55, y+.55, .30, 'x', .16, .035, WOOD, 4)
        for i in range(k): tint(.78+.04*(i % 2)); box(BRICKS, (x, y, .39+.15*i), (1.0-.03*(i % 2), 1.0, .142))
    barrow(6.0, 1.05, 0., GREEN, SAND); barrow(4.4, 12.9, 1.9, RED, None)
    tint(.8); [bar(WOOD, (.6+i*.24, 12.6, T+.06), (.62+i*.24, 14.4, T+.06), .20, .06) for i in range(5)]
    if not far(): # Buckets by the shed, one with a skin of mix.
        for x, y in ((6.6, 14.3), (7.1, 14.5), (9.7, 14.6)):
            with here(x, y, T): tint(.75); rev(ZINC, [(0, 0), (0, .12), (.28, .16), (.28, .14), (.06, .11), (.06, 0)], 16)


def fixed():
    ring_ = lambda x, y: max(0, 1-abs(math.hypot(x-(X-8), y-(Y-10))-WALK)/.75)*.55
    spots = [near_to((X-8, Y-OUT-10), 1.6), near_to((4.9-8, 3.-10), 1.9), near_to((4.9-8, 7.05-10), 1.7), near_to((3.5-8, 15.-10), 2.2), near_to((6.2-8, 12.8-10), 2.2)]
    slab(T, lambda x, y: max(ring_(x, y), .5*max(f(x, y) for f in spots)), 5)
    with placed(PLOT_AT): pan(); bridge(); bay(.95, 5.05, SAND, 4, True); bay(5.20, 8.95, '8b8478', 12, False); shed(); water(); yard()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('MixerRotor', None, at(X, Y) , rotor), ('MixerWheelA', 'MixerRotor', Matrix.Translation(V((ROLL, 0, AXLE))), lambda: roller(1)), ('MixerWheelB', 'MixerRotor', Matrix.Translation(V((-ROLL, 0, AXLE))), lambda: roller(-1)), ('MixerFresh', None, PLOT_AT, fresh)]
MARKS = {'Port_loose_in': (-8, -7, .8), 'Port_water_in': (5, 10, .65), 'Port_batch_out': (8, TROUGH-10, .8)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'mixer_wheel_pan.glb').resolve(), pictures, HALF, 5.9)
