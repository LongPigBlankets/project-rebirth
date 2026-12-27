"""The grade 1 Heat Source on its 20 x 14 m plot: a strapped brick fire tunnel fed from the top.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/heat_source_tunnel_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/heat_source_tunnel-v1.png: straight brick walls under a flatter crown, fire doors
along the front, a yellow lattice gantry astride the back end with the coal bays at its foot. The owner on the lift, 24 Dec 2026: "do a
hand operated lever lift from ground to the top at an angle and then the coal or solid fuel is fed in from the top"; so the gantry's
pulley hauls the coal bucket up a sloping lattice way from beside the bays instead of lifting it straight.

Fuel arrives at the south or the north edge (0.8 m) and lies in plank bays. The crew shovel it into the bucket at the foot of the way;
two people pump the see-saw lever beside it. The lever rocks on the cable drum's own shaft; two pawls turn the toothed wheel on both
strokes, and a third holds it between them. 24 double strokes of 18 degrees wind up the 7.83 m of cable, and the bucket climbs to the gantry and tips into the hopper on the
crown. Two mine fans at the back blow under the grates. The heat, and the smoke with it, leaves by the brick main in the west edge
(1.05 m), past an iron gate that slides down when the fire is out.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from salvage_kit import turned

T = .15; EMBER = 'Furnace_Ember'
R3 = Matrix.Rotation
X0, X1, HW, SPRING, RISE = -6.9, 5.2, 3.5, 3.35, 2.35      # the tunnel: its ends, half width, straight wall and the crown over it
CROWN = HW-.07; ROUND = (CROWN**2+RISE**2)/(2*RISE); MID = SPRING+RISE-ROUND; OPEN = math.asin(CROWN/ROUND)   # the crown is part of a circle
MAIN, GATE = -10., -8.35                                   # the heat main runs from the plot's edge; the gate crosses it here
POSTS = (-6.65, -4.55, -2.45, -.35, .60, 1.34, 4.95); DOORS = (-5.60, -3.50, -1.40); SILL, LINTEL, WIDE = .50, 1.52, .56
HX = 3.0; HOP = V((HX, 0, 0)); RIM = 6.95                  # the gantry, the way and the hopper on the crown share this line
OUT = Matrix.Translation(HOP) @ R3(-math.pi/2, 4, 'Z')      # the way is drawn with X running out from the hopper to the front
FOOT_, HEAD = V((5.75, 0, .62)), V((1.75, 0, 7.35)); RUN = HEAD-FOOT_; WAY = RUN.normalized(); SIDEWAYS = .62
CLIMB = math.atan2(RUN.z, -RUN.x)                         # the angle of the way
LEVER = V((-.70, -6.20, 1.25)); BARREL, ARM = .2596, 1.90; ROPE = V((-.44, -5.52, 1.25)); END = V((HX-.50, -5.10, 9.92)); SHEAVE = V((HX, -.08, 8.95)); BEAM = 9.62
FANS = (V((8.45, .85, 1.45)), V((8.35, 3.60, 3.02))); TURN = V((9.42, 2.25, 1.10))


def arch(hw, spring, rise, n, z0=T): return [(-hw, z0), (-hw, spring)]+[(-hw*math.cos(math.pi*i/n), spring+rise*math.sin(math.pi*i/n)) for i in range(1, n)]+[(hw, spring), (hw, z0)]
def over(t, r=0.): a = OPEN*(2*t-1); return ((ROUND+r)*math.sin(a), MID+(ROUND+r)*math.cos(a))   # along the crown from the front spring (0) to the back one (1)
def crown_top(y): return MID+math.sqrt(ROUND**2-y*y)
def skin(x0, x1, prof, shade, inward=False, step=.55, m=BRICKS):
    """Brick skin along X over a (y, z) profile, with the courses at one size all over."""
    run = [prof[0][1]]; [run.append(run[-1]+math.dist(a, b)) for a, b in zip(prof, prof[1:])]; k = max(1, round((x1-x0)/(step if near() else step*2.5 if not far() else 6))); n = len(prof); pts, cols, uvs = [], [], []
    for i in range(k+1):
        x = x0+(x1-x0)*i/k
        for (y, z), u in zip(prof, run): pts.append((x, y, z)); cols.append(shade(x, y, z)); uvs.append((x*FINE, u*FINE))
    f = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(k) for j in range(n-1)]; faces(m, pts, f if inward else [tuple(reversed(q)) for q in f], True, cols, uvs)
def side_wall(y, x0, x1, z0, z1, shade, holes=()):
    """An upright wall along X with square openings (x0, x1, z0, z1)."""
    step = .5 if near() else 1.1 if not far() else 6; cut = lambda a, b, own: sorted({a, b, *own, *[a+(b-a)*i/max(1, round((b-a)/step)) for i in range(max(1, round((b-a)/step)))]}); xs = cut(x0, x1, [v for h in holes for v in h[:2]]); zs = cut(z0, z1, [v for h in holes for v in h[2:]]); n = len(xs)
    pts = [(x, y, z) for z in zs for x in xs]; f = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(zs)-1) for i in range(n-1) if not any(h[0] <= (xs[i]+xs[i+1])/2 <= h[1] and h[2] <= (zs[j]+zs[j+1])/2 <= h[3] for h in holes)]
    faces(BRICKS, pts, f if y < 0 else [tuple(reversed(q)) for q in f], False, [shade(*p) for p in pts], [(x*FINE, z*FINE) for x, _, z in pts])
def gable(x, prof, shade, east, hole=None, m=BRICKS):
    """The upright end of a vault, or the ring of brick between it and an opening."""
    n = len(prof); inner = hole or [(y*.0004, 1.2+(z-1.2)*.0004) for y, z in prof]; pts = [(x, y, z) for y, z in prof]+[(x, y, z) for y, z in inner]; f = [(i, i+1, n+i+1, n+i) for i in range(n-1)]+([] if hole else [(n-1, 0, n, 2*n-1)])   # a whole wall is closed along the ground too
    if not hole: # A row of points half way in, so that the soot can vary.
        half = [(y*.5, 1.2+(z-1.2)*.5) for y, z in prof]; pts = pts[:n]+[(x, y, z) for y, z in half]+pts[n:]; f += [(a+n, b+n, c+n, d+n) for a, b, c, d in f]
    faces(m, pts, f if not east else [tuple(reversed(q)) for q in f], False, [shade(*p) for p in pts], [(y*FINE, z*FINE) for _, y, z in pts])
def ring_of_bricks(x, at, deep, out, east, n, wear=1.):
    """Bricks on end round an arch; `at(t, r)` gives the point t along it and r outside it. Each wears one brick of the picture."""
    for i in range(n):
        t0, t1 = (i+.05)/n, (i+.95)/n; q = lambda t, r: V((0, *at(t, r))); s = 1 if east else -1; tint(rnd.uniform(.72, 1.05)*wear)
        row, col = i % 4, (i*7) % 16; u, v = (col+.5+.5*(row % 2))/16, 1-(row+.5)/40; uv = [(u+a*.34/16, v+b*.30/40) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        p = [q(t0, 0), q(t1, 0), q(t1, deep), q(t0, deep)]; faces(BRICKS, [v+V((x+d, 0, 0)) for d in (-s*.02, s*out) for v in p], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)] if s > 0 else [(3, 2, 1, 0), (4, 5, 6, 7), (1, 5, 4, 0), (2, 6, 5, 1), (3, 7, 6, 2), (0, 4, 7, 3)], False, None, (lambda back: back+uv if s > 0 else back+uv)([(u+(a-u)*.55+.1/16, v+(b-v)*.55+.12/40) for a, b in uv]))
def bricks_shade(seed, soot):
    """Brick colour from place to place: a little lighter here, darker there, and black where `soot` says so."""
    r = random.Random(seed); cell = {}
    def shade(x, y, z):
        k = (round(x/.8), round(y/.9), round(z/.7)); c = cell.setdefault(k, (r.uniform(.84, 1.08), r.uniform(-.05, .05), r.uniform(.45, 1.3))); s = max(0., min(.86, soot(x, y, z)*c[2])); v = c[0]*(1-s); return [v*(1+c[1]), v, v*(1-c[1]*.6)]
    return shade
def aged(v): TINT[:] = [v*.70, v*.78, v*.92]   # planks gone grey in the weather
def coals(x0, x1, y0, y1, z, k, size=.09, seed=3):
    r = random.Random(seed); keep = TINT[:]
    for _ in range(k if near() else k//3 if not far() else 0): stone(V((r.uniform(x0, x1), r.uniform(y0, y1), z+r.uniform(0, .05))), size*r.uniform(.7, 1.4), r, BLACK, 1.1)
    TINT[:] = keep


def fixed():
    dirty = [(near_to(p, q), k) for p, q, k in (((-5.6, -4.6), 1.9, .75), ((-3.5, -4.6), 1.9, .7), ((-1.4, -4.6), 1.9, .75), ((5.6, -5.8), 3.2, .7), ((5, 5.8), 2.8, .8), ((3, -5.8), 1.8, .9), ((7.2, -3), 2.4, .4), ((-9.4, 0), 2.6, .5), ((-2, -6), 2.2, .35), ((8, 2), 3., .35))]; slab(T, lambda x, y: max(k*d(x, y) for d, k in dirty), 8)
    tunnel(); main_and_gate(); ash_doors(); hopper(); way(); gantry(); winch(); fans(); bays(); yard(); water_barrel(); outlets()


def tunnel():
    n = 24 if near() else 14 if not far() else 8; fire = lambda x, z: max(math.exp(-((x-d)/.75)**2-((z-2.35)/1.0)**2)*1.05 for d in DOORS)
    soot = bricks_shade(3, lambda x, y, z: max(fire(x, z) if y < -3 else 0, .55*max(0, 1-math.hypot(x-HOP.x, y)/2.8)*(z > 4), .50*math.exp(-((z-SPRING+.1)/.45)**2)*(.35+.65*abs(math.sin(x*1.3+y))), .38 if z < .5 else 0, .4*max(0, 1-(x-X0)/1.1)*(z > 3), .05))
    holes = [(d-WIDE, d+WIDE, SILL, LINTEL) for i, d in enumerate(DOORS) if i != 1] if not far() else ()
    side_wall(-HW, X0, X1, T, SPRING, soot, holes); side_wall(HW, X0, X1, T, SPRING, soot); cap = [over(i/n) for i in range(n+1)]; skin(X0, X1, [(-HW, SPRING), *cap, (HW, SPRING)], soot)
    outline = [(-HW, T), (-HW, 1.2), (-HW, 2.3), (-HW, SPRING), *cap, (HW, SPRING), (HW, 2.3), (HW, 1.2), (HW, T)]; [gable(x, outline, soot, x > 0) for x in (X0, X1)]
    if not far(): [ring_of_bricks(x, lambda t, r: over(t, r-.36), .38, .08, x > 0, 50 if near() else 24, .85) for x in (X0, X1)]
    # A course that stands out where the crown springs, and the footing.
    tint(.80); [box(BRICKS, ((X0+X1)/2, s*(HW+.005), SPRING-.075), (X1-X0+.02, .09, .15)) for s in (-1, 1)]; tint(.5); [box(BRICKS, ((X0+X1)/2, s*(HW+.05), .30), (X1-X0+.2, .2, .30)) for s in (-1, 1)]; box(BRICKS, (X1+.05, 0, .30), (.2, 2*HW+.2, .30))
    # Iron buttresses against the straight walls, each pair tied over the crown by a strap with turnbuckles.
    m = 18 if near() else 10 if not far() else 6
    for x in POSTS:
        for s in (-1, 1):
            c = s*(HW+.15); tint(.62); ibeam(RUST, (x, c, T), (x, c, SPRING+.16), .26, .26, .035); tint(.55); box(RUST, (x, c, SPRING+.18), (.36, .36, .05)); box(RUST, (x, c, T+.03), (.44, .46, .06)); near() and [box(IRON, (x+a*.16, c+b*.17, T+.08), (.045, .045, .05)) for a, b in SQUARE]
            if not far(): e = V((x, s*abs(over(0, .06)[0]), over(0, .06)[1])); tint(.55); bar(RUST, (x, c-s*.05, SPRING+.18), e+UP*.22, .13, .09)
        q = [V((x, *over(i/m, .045))) for i in range(m+1)]; tint(.60); [bar(RUST, a, b, .20, .06) for a, b in zip(q, q[1:])]
        if near(): tint(.45); [box(IRON, V((x, *over(t, .085))), (.05, .05, .05)) for t in (.10, .22, .36, .5, .64, .78, .90)]
        if not far(): [(tint(.5), bar(IRON, V((x, *over(t, .10))), V((x, *over(t+.055, .10))), .10, .09), tint(.8), bar(ZINC, V((x, *over(t-.03, .10))), V((x, *over(t+.085, .10))), .05, .05)) for t in (.075, .87)]
    # The back end: an iron hatch and a thermometer.
    tint(.5); box(IRON, (X1+.09, -1.75, 1.35), (.10, 1.0, 1.3)); tint(.75); box(RUST, (X1+.14, -1.75, 1.35), (.06, .84, 1.14)); tint(.6); [box(IRON, (X1+.19, -1.75, z), (.05, .95, .09)) for z in (.95, 1.75)]; box(IRON, (X1+.20, -1.40, 1.35), (.08, .06, .28)); gauge((X1+.12, -.65, 2.1), 'X', .16)


def main_and_gate():
    n = 18 if near() else 10 if not far() else 6; out, bore = arch(2.1, 1.35, 1.95, n), arch(1.42, 1.0, 1.42, n, T+.02); hot = bricks_shade(5, lambda x, y, z: .12+.22*(z > 2.6)+.3*(x > -7.6)); inside = lambda x, y, z: [c*k*.8 for c, k in zip(hot(x, y, z), (1.0, .72, .5))]
    skin(MAIN+.09, X0+.02, out, hot); gable(MAIN+.09, out, hot, False, bore); skin(MAIN+.09, X0-.35, bore, inside, True); gable(X0-.35, bore, lambda x, y, z: [.12, .08, .06], False); tint(.5); box(BRICKS, ((MAIN+X0)/2-.1, 0, T+.01), (X0-MAIN-.3, 2.80, .03))
    ring = lambda hw, spring, rise: lambda t, r: (-(hw+r)*math.cos(math.pi*t), spring+(rise+r)*math.sin(math.pi*t))
    if not far():
        k = 26 if near() else 13; [ring_of_bricks(MAIN+.09, ring(1.42+d, 1.0, 1.42+d), .33, o, False, k+j*6, .92) for j, (d, o) in enumerate(((0, .08), (.35, .05)))]
        for s in (-1, 1): # The arch's straight feet.
            for i in range(6 if near() else 3): e = .85/(6 if near() else 3); tint(rnd.uniform(.7, 1.)); box(BRICKS, (MAIN+.06, s*1.76, T+e*(i+.5)), (.10, .66, e-.02))
    coals(-8.1, -7.4, -1.2, 1.2, T+.05, 50, .13, 9)
    # The iron collar round the gate's slot, and its frame.
    for x in (GATE-.24, GATE+.24): q = [V((x, -(2.16)*math.cos(math.pi*i/n), 1.35+2.01*math.sin(math.pi*i/n))) for i in range(n+1)]; tint(.6); [bar(IRON, a, b, .10, .10) for a, b in zip(q, q[1:])]; [bar(IRON, (x, s*2.16, T), (x, s*2.16, 1.35), .10, .10) for s in (-1, 1)]
    tint(.7); [box(RUST, (GATE, s*.85, 3.36), (.62, 1.7, .10)) for s in (-1, 1)]
    for s in (-1, 1): tint(.95, CRANE); ibeam(PAINT, (GATE, s*2.48, T+.30), (GATE, s*2.48, 6.72), .34, .30, .035); pier(GATE, s*2.48, T, T+.32, .70, .70); tint(.7); bar(RUST, (GATE, s*1.74, 3.40), (GATE, s*1.74, 6.45), .12, .10); [bar(RUST, (GATE, s*1.74, z), (GATE, s*2.40, z), .10, .10) for z in (3.7, 5.1, 6.4)]
    tint(.95, CRANE); ibeam(PAINT, (GATE, -2.78, 6.90), (GATE, 2.75, 6.90), .36, .30, .035); near() and [bar(PAINT, (GATE, s*2.46, 6.1), (GATE, s*1.8, 6.74), .12, .10) for s in (-1, 1)]
    for y in (-1.1, 1.1):
        with spot((GATE, y, 6.52), 'X'): tint(.7); rev(IRON, [(-.06, 0), (-.06, .18), (-.02, .13), (.02, .13), (.06, .18), (.06, 0)], 20)
        tint(.7); [bar(RUST, (GATE+s*.09, y, 6.52), (GATE+s*.09, y, 6.76), .10, .03) for s in (-1, 1)]
    with spot((GATE, -3.05, 6.78), 'X'): tint(.55); wheel(.46, .13, IVORY); tint(.6); rev(IRON, [(-.22, .05), (.22, .05)], 10) # A lorry wheel over the corner carries the chain to the weight.
    tint(.65); [bar(RUST, (GATE+s*.12, -2.7, 6.78), (GATE+s*.12, -3.10, 6.78), .05, .14) for s in (-1, 1)]; tint(.5); far() or bar(IRON, (GATE, -2.70, 7.12), (GATE, 1.1, 7.12), .045, .045); far() or [bar(IRON, (GATE, y, 6.7), (GATE, y, 7.12), .045, .045) for y in (-1.1, 1.1)]
    # The lorry wheel that winds the gate, on its own stand.
    tint(.8); pier(GATE, -3.62, T, .50, .6, .5); [bar(RUST, (GATE+s*.22, -3.62, .5), (GATE+s*.05, -3.62, .85), .08, .08) for s in (-1, 1)]
    with spot((GATE, -3.90, .85), 'Y'): wheel(.52, .22, RED)
    tint(.6); tube(IRON, [(GATE, -3.75, .85), (GATE, -2.70, .85)], .04, 8)


def ash_doors():
    """Three fire doors in heavy iron frames. The first and the last stand open on the fire; each has its tray for the ash."""
    y, mid = -HW, (SILL+LINTEL)/2; tall = LINTEL-SILL
    for i, x in enumerate(DOORS):
        tint(.42); [box(IRON, (x+s*(WIDE+.10), y-.07, mid), (.22, .20, tall+.42)) for s in (-1, 1)]; box(IRON, (x, y-.07, LINTEL+.10), (2*WIDE, .20, .22)); box(IRON, (x, y-.07, SILL-.10), (2*WIDE, .20, .22)); tint(.6); near() and [box(IRON, (x+a*(WIDE+.12), y-.18, mid+b*(tall/2+.12)), (.06, .04, .06)) for a in (-1, 1) for b in (-1, 0, 1)]
        if i == 1:
            tint(.50); box(IRON, (x, y-.10, mid), (2*WIDE, .12, tall)); tint(.40); box(IRON, (x, y-.19, mid), (2*WIDE-.18, .08, tall-.16)); tint(.6); [box(RUST, (x, y-.24, mid+s*.27), (2*WIDE+.12, .04, .08)) for s in (-1, 1)]; box(IRON, (x+.38, y-.28, mid), (.07, .10, .30)); far() or box(IRON, (x-.05, y-.25, mid), (.12, .05, .12))
        else:
            if far(): tint(.10); box(BLACK, (x, y-.01, mid), (2*WIDE, .06, tall))
            else: # The hole in the wall, lined with firebrick, and its two leaves.
                deep = 1.25; a, b = x-WIDE, x+WIDE; q = [(a, y, SILL), (b, y, SILL), (b, y, LINTEL), (a, y, LINTEL)]; q += [(px, y+deep, pz) for px, _, pz in q]; c = [[.55, .36, .26]]*4+[[.22, .12, .08]]*4; faces(BRICKS, q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], False, c)
                coals(a+.08, b-.08, y+.1, y+deep-.1, SILL+.10, 26, .10, 60+i)
                for s, turn in ((-1, 128), (1, 70)):
                    with placed(Matrix.Translation(V((x+s*WIDE, y-.16, mid))) @ R3(s*math.radians(turn), 4, 'Z')): tint(.58); box(RUST, (-s*WIDE/2, 0, 0), (WIDE, .07, tall)); tint(.42); [box(IRON, (-s*WIDE/2, k*.05, z), (WIDE-.06, .04, .09)) for z in (-.30, .30) for k in (-1, 1)]; box(IRON, (-s*(WIDE-.1), -.06, 0), (.06, .10, .22))
        # The tray under the sill.
        if not far(): px, py = x+(.12 if i else -.05), y-.66; lo, hi = [(px+u*.50, py+w*.34, T+.02) for u, w in SQUARE], [(px+u*.60, py+w*.42, T+.36) for u, w in SQUARE]; f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; tint(.5); faces(IRON, lo+hi, f); tint(.35); faces(BLACK, [(a, b, c+.01) for a, b, c in lo+hi], [tuple(reversed(k)) for k in f]); tint(.6); [bar(IRON, hi[k], hi[(k+1) % 4], .05, .04) for k in range(4)]; tint(.75, '8c867c'); heap(px-.52, px+.52, py-.35, py+.35, lambda a, b: T+.22+.10*max(0, 1-math.hypot(a-px, b-py)/.5), 14, .05, 70+i)
    if not far(): # Rakes and shovels lean between the last door and the ladder.
        for k, (x, lean) in enumerate(((-.12, .10), (.06, -.06), (.24, .08), (.40, -.04))):
            tint(.6 if k % 2 else .85); tube(RUST if k % 2 else WOOD, [(x, y-.72, T+.02), (x+lean, y-.04, 2.2+.2*(k % 2))], .022, 6); tint(.5); box(IRON, (x, y-.74, T+.10), (.26, .05, .20)) if k % 2 == 0 else [box(IRON, (x+j*.05, y-.74, T+.08), (.02, .04, .16)) for j in range(-2, 3)]
        with placed(Matrix.Translation(V((7.70, -3.02, T))) @ R3(.05, 4, 'Z')): chest(1.30, .80, .70)
    for x, yy, hue, a in ((-5.15, -5.85, BLUE, .25), (-7.15, -4.85, GREEN, 1.57)):
        with placed(Matrix.Translation(V((x, yy, T))) @ R3(a, 4, 'Z')): barrow(hue)
def chest(w, d, h):
    """A wooden box bound with iron."""
    k = 3 if near() else 1; [(tint(rnd.uniform(.60, .85)), box(WOOD, (0, 0, h*(i+.5)/k*.82), (w, d, h*.82/k-.01))) for i in range(k)]; tint(.75); box(WOOD, (0, 0, h*.92), (w+.05, d+.05, h*.16)); tint(.55); far() or [box(IRON, (x, 0, h*.5), (.06, d+.07, h+.03)) for x in (-w*.33, w*.33)]; near() and [box(IRON, (x, -d/2-.05, h*.72), (.10, .05, .14)) for x in (-w*.33, 0, w*.33)]
def barrow(hue):
    lo, hi = [(-.42, -.28), (.42, -.28), (.42, .28), (-.42, .28)], [(-.72, -.45), (.66, -.45), (.66, .45), (-.72, .45)]; pts = [(x, y, .42) for x, y in lo]+[(x, y, .92) for x, y in hi]; q = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)]; tint(.85, hue); faces(PAINT, pts, q); tint(.6); faces(RUST, [(x*.97, y*.97, z+.015) for x, y, z in pts], [tuple(reversed(f)) for f in q])
    tint(.7); [bar(RUST, hi_a+(.92,), hi_b+(.92,), .05) for hi_a, hi_b in zip(hi, hi[1:]+hi[:1])]; [bar(RUST, (-.95, s*.20, .36), (1.35, s*.34, .66), .05) for s in (-1, 1)]; [bar(RUST, (.45, s*.28, 0), (.45, s*.28, .5), .05) for s in (-1, 1)]
    with spot((-.88, 0, .30), 'Y'): wheel(.30, .14, IVORY)
    heap(-.60, .56, -.38, .38, lambda x, y: .80+.18*max(0, 1-math.hypot(x, y*1.4)/.6), 26, .07, 31)


def hopper():
    levels = [(.42, 5.30), (1.30, 6.30), (1.30, RIM)]; c = HOP; sq = lambda r, z: [c+V((x*r, y*r, z)) for x, y in SQUARE]; tint(.5); box(IRON, c+UP*5.52, (1.35, 1.35, .22))
    for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
        for i in range(4):
            a, b = sq(r0, z0), sq(r1, z1); j = (i+1) % 4; quad = [a[i], a[j], b[j], b[i]]; tint(rnd.uniform(.82, 1.), GREEN); faces(PAINT, quad, [(0, 1, 2, 3)]); tint(.40); faces(BLACK, [q+(V((c.x, c.y, q.z))-q)*.025 for q in quad], [(3, 2, 1, 0)]); tint(.7); bar(RUST, quad[0], quad[3], .07); bar(RUST, quad[3], quad[2], .10, .09)
            far() or bar(RUST, quad[0].lerp(quad[1], .5), quad[3].lerp(quad[2], .5), .06)
    heap(c.x-1.24, c.x+1.24, -1.24, 1.24, lambda x, y: 6.42+.34*max(0, 1-math.hypot(x-c.x-.3, y)/1.25), 60, .11, 14)
    tint(.75, GREEN); [bar(PAINT, (c.x+x*1.14, y*1.14, crown_top(1.14)-.05), (c.x+x*1.14, y*1.14, 6.34), .16) for x, y in SQUARE]; tint(.6); [box(RUST, (c.x+x*1.14, y*1.14, crown_top(1.14)+.02), (.42, .42, .05)) for x, y in SQUARE]
    if not far(): # A capped pipe that lets the hopper breathe.
        with spot((c.x-1.05, -.85, 5.50), (-.6, -.35, .5)): tint(.7); rev(ZINC, [(0, .22), (.42, .22), (.42, .27), (.50, .27), (.50, 0)], 18)
    # The deck beside it, and the ladder that follows the strap up to it.
    x0, x1, y0, y1, z = .18, 1.62, -2.30, 1.30, 6.02; planks(x0, x1, y0, y1, z, 'y', .24, .045, RUST); tint(.6); [bar(RUST, (x, y0, z-.09), (x, y1, z-.09), .10, .13) for x in (x0+.07, x1-.07)]
    for x in (x0+.07, x1-.07): tint(.65); [bar(RUST, (x, y, crown_top(y)-.05), (x, y, z-.1), .09) for y in (y0+.12, -1.1, .2, y1-.12)]
    ladder = [V((0, -HW-.42, T)), V((0, -HW-.42, SPRING+.25)), *[V((0, *over(t, .30))) for t in (.10, .15, .20)], V((0, y0-.02, z-.02))]; lx = (.75, 1.19)
    for x in lx: tint(.7); o = V((x, 0, 0)); [bar(RUST, a+o, b+o, .06, .05) for a, b in zip(ladder, ladder[1:])]
    if not far():
        step = .30 if near() else .6; tint(.8)
        for a, b in zip(ladder, ladder[1:]): k = max(1, round((b-a).length/step)); [bar(ZINC, a.lerp(b, (i+.5)/k)+V((lx[0], 0, 0)), a.lerp(b, (i+.5)/k)+V((lx[1], 0, 0)), .035) for i in range(k)]
        tint(.6); [bar(RUST, (x, -HW-.42, u), (x, -HW-.02, u), .04) for x in lx for u in (1.0, 2.6)]
    for pts in ([(lx[0]-.08, y0+.03, z), (x0+.03, y0+.03, z), (x0+.03, -1.1, z), (x0+.03, .1, z), (x0+.03, y1-.03, z), (x1-.03, y1-.03, z)], [(lx[1]+.08, y0+.03, z), (x1-.03, y0+.03, z), (x1-.03, -1.5, z)]):
        for p in pts: tint(.9, CRANE); bar(PAINT, p, V(p)+UP*1.0, .05)
        for a, b in zip(pts, pts[1:]): tint(.9, CRANE); [bar(PAINT, V(a)+UP*h, V(b)+UP*h, .045) for h in (.5, 1.)]


def way():
    """Two lattice girders carry the bucket's rails from beside the coal bays, over the crown, to the hopper's lip."""
    with placed(OUT):
        n = V((-WAY.z, 0, WAY.x)); n = -n if n.z < 0 else n; low, high = FOOT_-WAY*.20-n*.45, HEAD+WAY*.25-n*.45
        for s in (-1, 1):
            o = V((0, s*SIDEWAYS, 0)); lattice(low+o, high+o, .18, .44, .50); tint(.75); bar(ZINC, low+o+n*.27, high+o+n*.27, .07, .07)
        k = 10 if near() else 5 if not far() else 2; tint(.6); [bar(RUST, low.lerp(high, (i+.5)/k)+V((0, -SIDEWAYS, 0)), low.lerp(high, (i+.5)/k)+V((0, SIDEWAYS, 0)), .09, .09) for i in range(k)]
        if near(): tint(.65); [bar(RUST, low.lerp(high, (i+.5)/k)+V((0, (-1)**i*SIDEWAYS, 0)), low.lerp(high, (i+1.5)/k)+V((0, -(-1)**i*SIDEWAYS, 0)), .05, .05) for i in range(k-1)]
        # It stands on two posts against the wall and on two feet on the crown.
        on = lambda x: low.z+(x-low.x)*WAY.z/WAY.x-.24
        for s in (-1, 1): tint(.62); ibeam(RUST, (HW+.36, s*SIDEWAYS, T+.2), (HW+.36, s*SIDEWAYS, on(HW+.36)), .20, .18, .025); pier(HW+.36, s*SIDEWAYS, T, T+.22, .42, .44); bar(RUST, (2.35, s*SIDEWAYS, crown_top(2.35)-.05), (2.35, s*SIDEWAYS, on(2.35)), .14); box(RUST, (2.35, s*SIDEWAYS, crown_top(2.35)+.02), (.4, .34, .08))
        # Stops at the foot, and boards for the shovellers.
        tint(.75); box(CON, (6.55, 0, .24), (.62, 1.7, .20)); [box(WOOD, (5.2, s*1.02, .22), (1.9, .30, .08)) for s in (-1, 1)]


def gantry():
    """The lattice gantry astride the tunnel: four legs in two pairs, a girder across, and the pulley that hauls the bucket."""
    y = HW+.95; top = BEAM-.40
    for s in (-1, 1):
        for q in (-1, 1): foot = V((HX+q*1.62, s*y, T+.34)); lattice(foot, (HX+q*.42, s*y, top), .46, .46, .52, end=.86); pier(foot.x, foot.y, T, T+.36, .74, .70); tint(.5); box(IRON, foot+UP*.03, (.60, .56, .05)); near() and [box(IRON, foot+V((a*.24, b*.22, .08)), (.06, .06, .08)) for a, b in SQUARE]
        lean = lambda z: HX_AT(z); z = 6.35; tint(.80, CRANE if s < 0 else RUST_RED); ibeam(PAINT, (HX-lean(z), s*y, z), (HX+lean(z), s*y, z), .24, .20, .03); tint(.9, CRANE); bar(PAINT, (HX-.75, s*y, top-.02), (HX+.75, s*y, top-.02), .56, .12)
    lattice((HX, -y-.50, BEAM), (HX, y+.50, BEAM), .62, .72, .52); tint(.9, CRANE)
    for s in (-1, 1): bar(PAINT, (HX, s*(y+.50), BEAM), (HX, s*(y+.56), BEAM), .66, .76)
    if not far(): [(tint(.45), bar(IRON, (HX+q*.40, -y-.4, BEAM+.46), (HX+q*.40, y+.4, BEAM+.46), .035)) for q in (-1, 1)]; [bar(IRON, (HX+q*.40, k, BEAM+.36), (HX+q*.40, k, BEAM+.47), .05) for q in (-1, 1) for k in (-y-.3, -1.6, 1.6, y+.3)]
    # The cable runs over one sheave above the great pulley and one at the front end, which leans towards the winch below.
    over_ = V((HX-.10, SHEAVE.y, BEAM+.58)); down = (ROPE-END).normalized(); axle = V((0, 1, 0)).cross(down).normalized()
    with spot(over_, 'X'): tint(.6); rev(IRON, [(-.06, 0), (-.06, .27), (-.02, .20), (.02, .20), (.06, .27), (.06, 0)], 20)
    tint(.6); [bar(RUST, over_+V((q*.10, 0, 0)), V((over_.x+q*.10, over_.y, BEAM+.30)), .10, .04) for q in (-1, 1)]
    with spot(END, axle): tint(.6); rev(IRON, [(-.07, 0), (-.07, .32), (-.02, .24), (.02, .24), (.07, .32), (.07, 0)], 22)
    tint(.65); [bar(RUST, END+axle*(q*.12), END+axle*(q*.12)+V((.10, .52, -.10)), .12, .04) for q in (-1, 1)]; bar(RUST, END-axle*.16, END+axle*.16, .07)
    # The great pulley block over the hopper.
    tint(.62); [box(RUST, SHEAVE+V((q*.13, 0, .10)), (.05, .52, .80)) for q in (-1, 1)]; box(RUST, SHEAVE+UP*.42, (.34, .40, .10)); tint(.5); box(IRON, SHEAVE+UP*.30, (.12, .16, .26))
    with spot(SHEAVE, 'X'): tint(.55); rev(IRON, [(-.08, 0), (-.08, .32), (-.02, .25), (.02, .25), (.08, .32), (.08, 0)], 24); tint(.7); rev(RUST, [(-.20, 0), (-.20, .07), (.20, .07), (.20, 0)], 12)
    tint(.45); out = axle.cross(down); out = out if out.y < 0 else -out; [bar(IRON, a, b, .035) for a, b in ((ROPE, END+out*.24), (END+UP*.24, over_+V((0, -.05, .22))), (over_+V((0, .20, 0)), SHEAVE+V((0, .26, .05))))]
def HX_AT(z): u = (z-T-.34)/(BEAM-.40-T-.34); return 1.62+(.42-1.62)*u


def winch():
    """The hand winch: two A-frames carry the shaft of the cable drum. Its lever and toothed wheel move (`lever`, `ratchet`)."""
    x, y, z = LEVER
    for yy in (y+.30, y+1.16):
        tint(.85, CRANE); [bar(PAINT, (x+q*.62, yy, T+.10), (x+q*.07, yy, z+.06), .13, .10) for q in (-1, 1)]; bar(PAINT, (x-.40, yy, .62), (x+.40, yy, .62), .09, .07); tint(.55); box(IRON, (x, yy, z), (.26, .14, .24))
    tint(.70); [bar(RUST, (x+q*.62, y+.16, T+.07), (x+q*.62, y+1.30, T+.07), .20, .14) for q in (-1, 1)]; near() and [box(IRON, (x+q*.62, yy, T+.17), (.07, .07, .07)) for q in (-1, 1) for yy in (y+.20, y+1.26)]
    # The holding pawl on the front frame, and the brake: a band round the drum's rim with a weighted handle.
    tint(.8, RED); bar(PAINT, (x+.66, y+.20, z+.30), (x+.45, y+.17, z+.10), .07, .06); tint(.6); bar(IRON, (x+.66, y+.12, z+.30), (x+.66, y+.34, z+.30), .05); bar(RUST, (x+.66, y+.30, z+.32), (x+.40, y+.30, .62), .06, .06)
    tint(.8, RED); bar(PAINT, (x+.10, y+1.32, .62), (x+1.05, y+1.32, 1.02), .07, .05); tint(.5); box(IRON, (x+1.0, y+1.32, 1.0), (.16, .12, .22)); tint(.6); bar(IRON, (x+.10, y+1.16, .62), (x+.10, y+1.36, .62), .05)
def cable_drum():
    """Cable drum on the lever's shaft, drawn with its axis along Y."""
    a = .42; b = 1.06
    with placed(AXIS['Y']):
        tint(.72); rev(RUST, [(a, 0), (a, .46), (a+.05, .46), (a+.05, BARREL-.02), (b-.05, BARREL-.02), (b-.05, .46), (b, .46), (b, 0)], 26); tint(.42)
        if near(): [g.torus(IRON, (0, 0), a+.08+.043*i, BARREL-.012, .021, 16, 4) for i in range(12)]
        else: rev(IRON, [(a+.06, BARREL), (b-.06, BARREL)], 14)
        tint(.55); rev(IRON, [(-.16, 0), (-.16, .055), (1.24, .055), (1.24, 0)], 12)


def fans():
    """Two mine fans behind the tunnel: a round one on legs and a square one on a stand over its old motor house."""
    k = 28 if near() else 16 if not far() else 8; wall = X1
    # The round one: a white drum, its guard, and a cone into the wall under the grates.
    c = FANS[0]; r = 1.06
    with spot(c, 'X'):
        shell([(-.85, r), (0, r)], IVORY, k, .95, stain=.45); shell([(0, r), (.72, r)], IVORY, k, .95, stain=.45, turn=.8); shell([(-1.55, .58), (-.85, r)], IVORY, k, .88, stain=.5); tint(.55); [hoop(z, r, .09, .05, RUST, k) for z in (-.85, 0, .72)]; tint(.12); rev(BLACK, [(.30, r-.02), (.30, 0)], k); tint(.35); rev(BLACK, [(.72, r-.02), (.30, r-.02)], k)
        tint(.75); rev(ZINC, [(wall-c.x-.05, .58), (-1.55, .58)], 22); tint(.6); [hoop(z, .58, .08, .05, RUST, 22) for z in (-1.60, wall-c.x+.10)]; guard(.76, r)
    tint(.6); [bar(RUST, (c.x+a*.62, c.y+b*.98, T), (c.x+a*.55, c.y+b*.62, c.z-.80), .10, .09) for a, b in SQUARE]; [bar(RUST, (c.x+a*.62, c.y-.98, T+.05), (c.x+a*.62, c.y+.98, T+.05), .10, .08) for a in (-1, 1)]
    # The square one.
    c = FANS[1]; h = .98; x0, x1 = c.x-.90, c.x+.90
    for a, b, lo, hi in ((c.y-h, c.y+h, c.z-h, c.z-h+.07), (c.y-h, c.y+h, c.z+h-.07, c.z+h), (c.y-h, c.y-h+.07, c.z-h, c.z+h), (c.y+h-.07, c.y+h, c.z-h, c.z+h)): tint(rnd.uniform(.86, .98), IVORY); box(PAINT, ((x0+x1)/2, (a+b)/2, (lo+hi)/2), (x1-x0, b-a, hi-lo))
    tint(.88, IVORY); box(PAINT, (x0+.03, c.y, c.z), (.06, 2*h, 2*h)); tint(.12); box(BLACK, (x1-.45, c.y, c.z), (.04, 2*h-.14, 2*h-.14)); tint(.6); [box(RUST, ((x0+x1)/2, c.y+a*h, c.z+b*h), (x1-x0+.02, .08, .08)) for a, b in SQUARE]
    with spot((x1, c.y, c.z), 'X'):
        pts = []; [pts.extend([(.86*math.cos(a), .86*math.sin(a), 0), (h/max(abs(math.cos(a)), abs(math.sin(a)))*math.cos(a), h/max(abs(math.cos(a)), abs(math.sin(a)))*math.sin(a), 0)]) for a in (math.tau*i/k for i in range(k+1))]; tint(.93, IVORY); faces(PAINT, pts, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(k)]); tint(.6); rev(RUST, [(-.30, .86), (.07, .86), (.07, .93), (0, .93)], k); guard(.05, .86)
    tint(.9, IVORY); box(PAINT, (c.x-.10, c.y, 1.02), (1.35, 1.55, 1.42)); tint(.6); [bar(RUST, (c.x+a*.80, c.y+b*.90, T), (c.x+a*.80, c.y+b*.90, c.z-h), .11) for a, b in SQUARE]; [bar(RUST, (c.x-.80, c.y+b*.90, .5), (c.x+.80, c.y+b*.90, 1.7), .06, .05) for b in (-1, 1)]; [bar(RUST, (c.x+a*.80, c.y-.90, 1.95), (c.x+a*.80, c.y+.90, 1.95), .09, .10) for a in (-1, 1)]
    if near(): tint(.35); [box(BLACK, (c.x+.585, c.y, .70+.13*i), (.02, 1.0, .05)) for i in range(6)]
    tint(.62); tube(ZINC, [(x0+.02, c.y, c.z), (6.35, c.y, c.z), (6.35, 2.55, 2.1), (wall+.02, 2.55, 2.1)], .46, 20, .55); tint(.6); [tube(RUST, [(x, c.y if x > 6.5 else 2.55, c.z if x > 6.5 else 2.1), (x+.09, c.y if x > 6.5 else 2.55, c.z if x > 6.5 else 2.1)], .54, 20) for x in (x0-.12, wall+.02)]
    # One crank turns them both by chain.
    t = TURN; tint(.85); pier(t.x-.14, t.y, T, .92, .40, .50, .40); tint(.6); box(IRON, (t.x-.14, t.y, t.z-.02), (.20, .30, .22)); [chain((t.x-.03, t.y, t.z), (t.x-.03, q.y, q.z), .11, .15, (1, 0, 0)) for q in FANS]; tube(IRON, [(FANS[0].x+.4, FANS[0].y, FANS[0].z), (t.x, FANS[0].y, FANS[0].z)], .04, 8); tube(IRON, [(FANS[1].x+.5, FANS[1].y, FANS[1].z), (t.x, FANS[1].y, FANS[1].z)], .04, 8)
def guard(z, r):
    tint(.5); near() and [g.torus(IRON, (0, 0), z, r*q, .016, 28, 4) for q in (.28, .52, .76, .97)]; far() or [bar(IRON, (0, 0, z), (r*math.cos(a), r*math.sin(a), z), .03) for a in (math.tau*i/8 for i in range(8))]
def fan_blades(size):
    with placed(AXIS['X'] @ Matrix.Scale(size, 4)):
        tint(.7); rev(IRON, [(-.10, 0), (-.10, .17), (.10, .15), (.13, 0)], 14)
        for i in range(6 if not far() else 4): a = math.tau*i/(6 if not far() else 4); u, v = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); p = [u*.14-v*.08-UP*.06, u*.14+v*.08+UP*.06, u*.90+v*.21+UP*.08, u*.90-v*.17-UP*.08]; tint(.85); faces(ZINC, p, [(0, 1, 2, 3)]); faces(ZINC, [q-UP*.012 for q in p], [(3, 2, 1, 0)])
def fan_crank():
    with placed(AXIS['X']): tint(.85, RED); handwheel(.40, 5, PAINT, .026)
    tint(.9); tube(WOOD, [(.02, .36, 0), (.26, .36, 0)], .022, 8)


def bays():
    """Plank bays for the coal: two side by side at the gantry's foot in front, one at the back, open where fuel arrives."""
    r = random.Random(4)
    for s, x0, x1, part, y0 in ((-1, 3.98, 8.62, 6.55, 4.98), (1, 3.90, 6.95, None, 4.98)):
        y1, h = 6.90, 1.22; Y = lambda y: s*y; k = 4 if not far() else 1
        def wall(a, b, top=h):
            for i in range(k if top == h else 2 if not far() else 1): q = k if top == h else 2 if not far() else 1; aged(r.uniform(.8, 1.2)); bar(WOOD, V((*a, T+top*(i+.5)/q)), V((*b, T+top*(i+.5)/q)), .10, top/q-.018)
        wall((x0, Y(y0)), (x1, Y(y0))); wall((x1, Y(y0)), (x1, Y(y1))); wall((x0, Y(y0)), (x0, Y(y1)), h if s > 0 else .52); wall((x0, Y(y1-.04)), (4.08, Y(y1-.04))); wall((5.92, Y(y1-.04)), (x1, Y(y1-.04))); wall((4.08, Y(y1-.04)), (5.92, Y(y1-.04)), .46); part and wall((part, Y(y0)), (part, Y(y1)))
        posts = [(x0, y0), (x1, y0), (x1, y1-.04), (x0, y1-.04), (5.98, y1-.04)]+([(part, y0), (part, y1-.04), ((part+x1)/2, y1-.04)] if part else [((x0+x1)/2, y0)]); aged(1.); [bar(WOOD, (x, Y(y+(-.05 if y == y0 else .0)), T), (x, Y(y+(-.05 if y == y0 else .0)), T+h+.12), .18, .18) for x, y in posts]
        if near(): tint(.5); [box(IRON, (x, Y(y+(.10 if y > y0 else -.15)), T+z), (.05, .03, .05)) for x, y in posts for z in (.3, .9) if y+.10 < 6.99]
        ends = [x0, part, x1] if part else [x0, x1]
        for j, (a, b) in enumerate(zip(ends, ends[1:])): c = (a+b)/2; heap(a+.05, b-.05, *sorted((Y(y0+.05), Y(y1-.09))), lambda x, y: T+.30+(.72 if j == 0 else .55)*math.exp(-((x-c)/1.0)**2-((abs(y)-5.85)/.9)**2), 95, .16, 40+s+j)
        tint(.7); g.hexa(ZINC, [V((x, Y(y), z)) for z in (.70, .73) for x, y in ((4.15, 6.50), (5.85, 6.50), (5.85, 6.99), (4.15, 6.99))]); [bar(RUST, (x, Y(6.93), T), (x, Y(6.93), .72), .07) for x in (4.22, 5.78)]


def yard():
    # Firewood under a long lean-to of patched sheet behind the tunnel.
    x0, x1, y0, y1 = -7.30, .50, 4.10, 6.62; k = 5
    for i in range(k+1):
        x = x0+.1+(x1-x0-.2)*i/k; tint(.8); bar(WOOD, (x, y0, T), (x, y0, 3.55), .15); bar(WOOD, (x, y1, T), (x, y1, 2.72), .15); bar(WOOD, (x, y0-.12, 3.62), (x, y1+.24, 2.74), .10, .15)
        if not far() and i < k: [bar(WOOD, (x, y1, 2.0), (x+.6, y1, 2.62), .08), bar(WOOD, (x+(x1-x0-.2)/k, y1, 2.0), (x+(x1-x0-.2)/k-.6, y1, 2.62), .08)]
    tint(.75); [bar(WOOD, (x0, y, z), (x1, y, z), .10, .14) for y, z in ((y0, 3.55), (y1, 2.66))]; cladding((x0-.12, 6.94, 2.79), (0, -3.0, .93), (x1-x0+.24, 0, 0), .78, .5, .85, 8)
    r = random.Random(9); rows = 6; many = round((x1-x0-.5)/.29)
    for j in range(rows if not far() else 0):
        for i in range(many-(j % 2)):
            if i % 9 == 8 and j > 2: continue
            x = x0+.38+.29*i+.14*(j % 2); q = .138*r.uniform(.8, 1.06); z = T+.17+.25*j; a, b = 4.75+r.uniform(-.1, .1), 6.32+r.uniform(-.14, .14)
            if near(): tint(r.uniform(.55, 1.)); tube(WOOD, [(x, a if j == rows-1 else 5.8, z), (x, b, z)], q, 6 if near() else 5)
            with spot((x, b+.004, z), 'Y'): tint(r.uniform(.55, .95), 'b0915f'); rev(PAINT, [(0, q*.92), (.004, 0)], 7 if near() else 5)
    if not near(): tint(.6); box(WOOD, ((x0+x1)/2, 5.52, .85), (x1-x0-.6, 1.56, 1.38))
    tint(.7); [bar(RUST, (x, y, T), (x, y, 1.75), .07) for x in (x0+.2, x1-.2) for y in (4.9, 6.2)]
    # Six drums and a tool chest in the front corner; more behind.
    for x, y, hue, lid in ((-9.42, -4.75, BLUE, True), (-8.78, -4.88, RUST_RED, True), (-9.46, -5.42, BLUE, True), (-8.82, -5.52, RED, True), (-8.14, -5.02, GREEN, False), (-9.30, -6.12, RUST_RED, True), (9.35, 5.9, RED, True), (8.70, 6.3, BLUE, True), (7.95, 6.45, GREEN, True), (-9.3, 6.2, BLUE, True), (-8.6, 6.35, GREEN, True)): barrel(x, y, hue, T, lid)
    with true((-7.55, -6.25), T): chest(1.95, .70, .66)
    with placed(Matrix.Translation(V((-8.9, 4.6, T))) @ R3(1.4, 4, 'Z')): chest(1.3, .7, .6)
    if not far():
        for x, y in ((9.50, -5.35), (9.10, -5.55)):
            with spot((x, y, T)): tint(.8); rev(ZINC, [(0, .11), (.28, .16), (.28, .145)], 14); tint(.4); rev(BLACK, [(.24, .15), (.25, 0)], 14)
        tint(.95); [box(BRICKS, (-9.2+.30*(i % 5), 3.35+.16*(i//5 % 3), T+.06+.12*(i//15)), (.27, .13, .10)) for i in range(42 if near() else 0)]
RUST_RED = '7e4a3e'


def water_barrel():
    """Water for burning diesel (owner, 27 Dec 2026): a barrel of old staves, 4 m tall and 2.5 m across its middle, on 2 m supports. It
    fills over the rim from the inlet in the east edge and feeds the tunnel by its own weight. The hot water leaves beneath it."""
    x, y, foot, top = 7.70, -3.0, 2.0, 5.95; n = 26 if near() else 16 if not far() else 10; r = random.Random(12); LEG = .84
    swell = lambda z: 1.01+.24*math.sin(math.pi*(z-foot)/(top-foot)); m = 8 if near() else 6 if not far() else 4; zs = [foot+(top-foot)*i/m for i in range(m+1)]
    # The stand: four posts from old rolled steel on footings, braced on every side, two bearers and sleepers across them.
    for u, v in SQUARE:
        a, b = x+u*LEG, y+v*LEG; pier(a, b, T, T+.16, .48, .48); tint(r.uniform(.55, .75)); ibeam(RUST, (a, b, T+.16), (a, b, foot-.42), .20, .18, .025); tint(.5); box(RUST, (a, b, T+.18), (.34, .34, .04))
    for v in (-1, 1):
        tint(r.uniform(.6, .8)); ibeam(RUST, (x-1.12, y+v*LEG, foot-.30), (x+1.12, y+v*LEG, foot-.30), .22, .16, .025)
        if not far(): tint(.6); [bar(RUST, (x+q*LEG, y+v*(LEG+.08), T+.30), (x-q*LEG, y+v*(LEG+.08), foot-.46), .07, .025) for q in (-1, 1)]; [bar(RUST, (x+v*LEG, y+q*LEG, foot-.52), (x+v*LEG, y+q*(LEG-.42), foot-.42), .06, .06) for q in (-1, 1)]
    k = 7 if not far() else 3
    for i in range(k): c = -.96+1.92*i/(k-1); h = math.sqrt(max(.2, 1.16**2-c*c)); aged(r.uniform(.6, 1.)); bar(WOOD, (x+c, y-h, foot-.10), (x+c, y+h, foot-.10), .20 if not far() else .6, .18)
    with spot((x, y, 0)):
        for i in range(n): # Each stave has weathered in its own way; some are newer, and damp darkens the lower ends.
            a0, a1 = math.tau*(i+.015)/n, math.tau*(i+.985)/n; end = top+(r.uniform(-.08, 0) if near() else 0); v = r.uniform(.55, 1.05); warm = r.random() < .3; wet = r.uniform(.6, 1.9)
            up = [*zs[:-1], end]; pts = [(swell(z)*math.cos(a), swell(z)*math.sin(a), z) for z in up for a in (a0, a1)]
            cols = [[c*v*(.50+.50*min(1, (z-foot)/wet)) for c in ((1.05, .88, .70) if warm else (.70, .78, .90))] for z in up for _ in (0, 1)]
            faces(WOOD, pts, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], False, cols, [(e*.13+i*.37, z*.4) for z in up for e in (0, 1)])
        tint(.10); rev(BLACK, [(foot+.02, 0), (foot+.02, swell(foot)-.02)], n); rev(BLACK, [(foot, swell(foot)-.02), *[(z, swell(z)-.02) for z in zs[1:-1]], (top-.12, swell(top)-.02), (top-.12, 0)], n)
        for i, z in enumerate((2.14, 2.46, 2.92, 3.60, 4.38, 5.10, 5.52, 5.80)): # Hoops lie closer where the water presses harder, each drawn tight by a lug.
            tint(r.uniform(.5, .8)); hoop(z, swell(z), .10, .018, RUST, 30)
            if near(): a = -1.9+i*.55; tint(.45); bar(IRON, V((math.cos(a), math.sin(a), 0))*(swell(z)+.05)+UP*z, V((math.cos(a+.16), math.sin(a+.16), 0))*(swell(z)+.04)+UP*z, .05, .07)
        # Sheets nailed over the bad places.
        for a, z, w, h, m_ in ((-1.95, 3.98, .42, .50, ZINC), (-.72, 4.74, .36, .46, RUST), (.75, 3.26, .40, .42, ZINC)) if not far() else ():
            q = [V((math.cos(a+w*i/2), math.sin(a+w*i/2), 0))*(swell(z+h*j/2)+.018)+UP*(z+h*j/2) for j in (-1, 0, 1) for i in (-1, 0, 1)]; tint(r.uniform(.7, .95)); faces(m_, q, [(j*3+i, j*3+i+1, j*3+i+4, j*3+i+3) for j in (0, 1) for i in (0, 1)])
            tint(.45); near() and [box(IRON, q[i]*1.0, (.05, .05, .05)) for i in (0, 1, 2, 3, 5, 6, 7, 8)]
        # A lid of boards with two battens and a hatch.
        k = 9; R = swell(top)-.03; far() and (aged(.95), rev(WOOD, [(top-.02, R), (top+.03, R), (top+.03, 0)], n))
        for i in range(k if not far() else 0): c = -R+2*R*(i+.5)/k; h = math.sqrt(max(.06, R*R-c*c)); aged(r.uniform(.75, 1.15)); box(WOOD, (0, c, top-.01), (2*h, 2*R/k-.014, .05))
        if not far(): aged(.8); [box(WOOD, (c, 0, top+.03), (.10, 1.6, .03)) for c in (-.55, .10)]; aged(1.2); box(WOOD, (.52, .12, top+.025), (.55, .55, .04))
    # In: from the flange in the plot's edge up the east side and over the rim. Out: from its foot to the tunnel's back wall.
    p = .08; side = lambda z, b: x+math.sqrt(max(.01, swell(z)**2-(b-y)**2)); tint(.75); k = 10 if near() else 6
    for low in (.35, .65): # The upper flange meets a store or a tank beside it, the lower one the Water Pipe.
        with spot((9.70, -4., low), 'X'): tint(.7); pipe_end(p, .30, ZINC, .14)
    tint(.7); tube(ZINC, [(9.74, -4., .65), (8.86, -4., .65)], p, k)
    tint(.75); tube(ZINC, [(9.74, -4., .35), (8.86, -4., .35), (8.86, -4., 6.10), (8.24, -3.46, 6.10), (8.24, -3.46, 5.92)], p, k, .14)
    tint(.55); far() or [bar(RUST, (8.86, -4., z), V((x, y, z))+V((1.16, -1., 0)).normalized()*(swell(z)-.02), .06, .04) for z in (2.46, 3.60, 5.10)]
    out = x-swell(2.32)+.04; tint(.7); tube(ZINC, [(out, y, 2.32), (5.62, y, 2.32), (5.62, y, 1.10), (X1-.02, y, 1.10)], p, k, .16)
    wall_joint((X1, y, 1.10), 'X', p)
    if not far():
        with spot((5.62, y, 2.02)): tint(.6); flange(.16, .04); flange_pair(-.62, p)
        with spot((5.62, y, 1.72)): tint(.6); rev(IRON, [(-.15, p), (-.13, .15), (.13, .15), (.15, p)], 14)
        tint(.55); bar(IRON, (5.62, y-.10, 1.72), (5.62, y-.34, 1.72), .05)
        with spot((5.62, y-.34, 1.72), 'Y'): tint(.85, RED); handwheel(.19, 5, PAINT, .024)
        # The ladder to the hatch.
        lx = 9.10; tint(.75); rungs((lx, -3.05, 0), (lx, -2.60, 0), T, 6.75); tint(.6); [bar(RUST, (lx, b, z), (side(z, b)-.02, b, z), .05, .035) for z in (2.46, 3.60, 5.10) for b in (-3.05, -2.60)]


def flange_pair(z, r):
    """Two bolted flanges on a pipe along the local Z axis."""
    big = r*1.35+.06; tint(.62)
    if not near(): return rev(RUST, [(z-.05, r), (z-.05, big), (z+.05, big), (z+.05, r)], 14)
    rev(RUST, [(z-.05, r), (z-.05, big), (z-.006, big), (z-.006, r)], 18); rev(RUST, [(z+.006, r), (z+.006, big), (z+.05, big), (z+.05, r)], 18)
    if near(): tint(.45); [bar(IRON, V((math.cos(a), math.sin(a), 0))*(big-.03)+UP*(z-.08), V((math.cos(a), math.sin(a), 0))*(big-.03)+UP*(z+.08), .03) for a in (math.tau*k/8 for k in range(8))]
def wall_joint(at, axis, r, bricks=True):
    """Where a pipe goes through a wall (owner, 27 Dec 2026: "some sort of join or extra detail"): a ring of bricks on end set in
    mortar, an iron plate bolted to them, and a gland with its packing drawn up by studs, so that the pipe can grow when it is hot."""
    turn = random.Random(round(at[1]*10+at[2]*100))
    with spot(at, axis):
        if bricks and near():
            tint(.42); rev(CON, [(0, r+.372), (.035, r+.366), (.035, r)], 24); k = max(11, round(math.tau*(r+.27)/.125))
            for i in range(k):
                a, half, out = math.tau*i/k, math.pi/k*.90, .085+turn.uniform(-.012, .012); tint(turn.uniform(.62, 1.05)); row, col = i % 4, (i*7) % 16; mu, mv = (col+.5+.5*(row % 2))/16, 1-(row+.5)/40
                faces(BRICKS, [((r+.265+.095*u)*math.cos(a+v*half), (r+.265+.095*u)*math.sin(a+v*half), h) for h in (0, out) for u, v in SQUARE], g.CUBE, uvs=[(mu+u*.34/16, mv+v*.30/40) for _ in (0, 1) for u, v in SQUARE])
        tint(.58); rev(RUST, [(0, r+.18), (.09, r+.18), (.105, r+.165), (.105, r)], 26); bolts(.115, r+.135, 10 if r > .15 else 8, .045)
        if bricks and not near(): tint(.62); rev(BRICKS, [(0, r+.36), (.07, r+.36), (.07, r+.17)], 20)
        if not near(): return
        tint(.70); rev(RUST, [(.10, r+.075), (.24, r+.075), (.26, r+.055), (.26, r)], 20); tint(.85, IVORY); rev(PAINT, [(.25, r+.022), (.33, r+.022)], 16)
        tint(.55); rev(RUST, [(.32, r), (.32, r+.105), (.37, r+.105), (.37, r)], 20)
        if near():
            for a in (math.tau*(q+.5)/6 for q in range(6)): w = V((math.cos(a), math.sin(a), 0))*(r+.085); tint(.8); bar(ZINC, w+UP*.10, w+UP*.45, .022); tint(.45); [box(IRON, w+UP*q, (.05, .05, .035)) for q in (.385, .415)]
def lagging(z0, z1, r, seed):
    """Old canvas over the insulation, stained, held by tin bands."""
    c = random.Random(seed); k = max(1, round((z1-z0)/.42)); step = (z1-z0)/k; tint(.55, IVORY); rev(PAINT, [(z0, r-.09), (z0, r)], 18); rev(PAINT, [(z1, r), (z1, r-.09)], 18)
    for i in range(k): shell([(z0+step*i, r*c.uniform(.985, 1.02)), (z0+step*(i+1), r*c.uniform(.985, 1.02))], IVORY, 18, c.uniform(.62, .84), stain=.6)
    if not far(): [(tint(c.uniform(.55, .85)), hoop(z0+.04+(z1-z0-.08)*i/k, r, .035, .010, ZINC, 18)) for i in range(k+1)]
def stop_valve(x, y, z, r, tall):
    """A gate valve in a pipe along X, its wheel on top."""
    if far(): return
    with spot((x, y, z), 'X'): flange_pair(-.27, r); flange_pair(.27, r); tint(.55, '56606a'); rev(PAINT, [(-.22, r+.01), (-.12, r+.09), (.12, r+.09), (.22, r+.01)], 18)
    with spot((x, y, z)):
        tint(.55, '56606a'); rev(PAINT, [(r, r*.75), (r+.20, r*.62), (r+.20, r*.95), (r+.26, r*.95), (r+.26, 0)], 16); bolts(r+.265, r*.78, 6, .03)
        if not far(): tint(.55); [bar(IRON, (q*r*.6, 0, r+.26), (q*.045, 0, tall-.06), .035, .05) for q in (-1, 1)]
        tint(.85); bar(ZINC, (0, 0, r+.2), (0, 0, tall+.05), .035)
        with placed(Matrix.Translation(V((0, 0, tall)))): tint(.85, RED); handwheel(max(.17, r*1.35), 5, PAINT, .02) if not far() else rev(PAINT, [(-.02, r*1.35), (.02, r*1.35), (.02, 0)], 10)


def outlets():
    """Steam, hot water and smoke leave by pipes with a proper joint at the brickwork, down to the size of the game's own pipes at the edge."""
    # Steam: a joint, bellows that take up the heat, lagging, the stop valve, and a safety valve that blows off over the yard.
    y, z, r = 2., 3.08, .19; wall_joint((X1, y, z), 'X', r)
    with spot((X1, y, z), 'X'):
        tint(.62); rev(ZINC, [(0, r), (3.48, r), (3.76, .105), (3.80, .105)], 20)
        if not far(): tint(.75); rev(ZINC, [(.50, r), *[(.54+.055*i, r+(.075 if i % 2 == 0 else .012)) for i in range(9)], (1.02, r)], 22); flange_pair(1.12, r); flange_pair(3.42, r)
        lagging(1.26, 1.98, .27, 5); lagging(2.24, 2.68, .27, 8)
    stop_valve(X1+3.02, y, z, r, .82)
    with spot((X1+3.80, y, z), 'X'): tint(.62); pipe_end(.105, 10-X1-3.80, ZINC, .17)
    if not far():
        x = X1+2.11; tint(.6); tube(RUST, [(x, y, z), (x, y, z+.36)], .055, 10); tint(.8, 'a07a35')
        with spot((x, y, z+.34)): rev(PAINT, [(0, .06), (.02, .11), (.06, .11), (.10, .075), (.30, .075), (.36, .04), (.44, .04), (.44, 0)], 14)
        tint(.7); tube(ZINC, [(x, y, z+.50), (x, y+.24, z+.50), (x, y+.24, z+1.30)], .045, 8, .08)
        x = X1+3.60; tint(.6); tube(RUST, [(x, y, z+.12), (x, y, z+.40)], .02, 6); gauge((x, y, z+.52), 'X', .13)
    for x, at, reach in ((X1+.90, 1.82, 2.0), (9.74, 1.70, 2.0)): # Two posts carry it, one close to the wall and one at the edge.
        h = z-(.21 if x < 8 else .12); tint(.6); ibeam(RUST, (x, at, T), (x, at, h-.04), .12, .11, .02); box(RUST, (x, at, T+.02), (.26, .26, .03)); bar(RUST, (x, at-.06, h-.02), (x, reach+.14, h-.02), .11, .05)
        if near(): tint(.5); bar(RUST, (x, at, h-.40), (x, reach+.08, h-.05), .05, .03)
    # Hot water: lower and thinner, round the fan, with a cock to drain it.
    y, z, r = -.62, 1.05, .11; wall_joint((X1, y, z), 'X', r); tint(.66); tube(ZINC, [(X1, y, z), (9.36, y, z), (9.36, 0, z), (9.62, 0, z)], r, 14, .22); far() and bar(ZINC, (X1, y, z), (9.36, y, z), .2)
    with spot((9.60, 0, z), 'X'): tint(.62); pipe_end(.105, .40, ZINC, .16)
    with spot((X1, y, z), 'X'): lagging(.62, 1.40, .17, 21); lagging(2.42, 3.55, .17, 24); far() or flange_pair(.52, r)
    stop_valve(X1+1.90, y, z, r, .46)
    if not far():
        x = X1+.47; tint(.8, 'a07a35'); tube(PAINT, [(x+1.03, y, z-.08), (x+1.03, y, z-.34), (x+1.03, y-.12, z-.42)], .028, 7, .05); tint(.7, RED); bar(PAINT, (x+1.03, y-.02, z-.22), (x+1.03, y+.14, z-.22), .025)
        x = X1+2.32; tint(.6); tube(RUST, [(x, y, z+.08), (x, y, z+.30)], .016, 6); gauge((x, y, z+.39), 'X', .09)
    for x in (6.72, 8.92): tint(.6); bar(RUST, (x, y, T), (x, y, z-.17), .09); box(RUST, (x, y, T+.02), (.24, .24, .03)); box(RUST, (x, y, z-.18), (.12, .36, .03)); far() or [bar(RUST, (x, y+q*.17, z-.18), (x, y+q*.185, z-.02), .05, .03) for q in (-1, 1)]
    # Smoke: an iron smokebox on the far side, where the crown springs, and a riveted duct from its face.
    x, z, r, face = 3., 3.2, .28, 3.98; tint(.55); box(RUST, (x, (face+3.05)/2, z-.02), (1.24, face-3.05, 1.24)); tint(.45)
    for u, v in ((0, .60), (0, -.62)): box(RUST, (x, (face+3.05)/2, z+v), (1.34, face-3.05+.06, .07))
    for u in (-.62, .62): box(RUST, (x+u, face-.02, z-.02), (.08, .10, 1.24))
    if near(): tint(.4); [box(IRON, (x+u*.62, face+.035, z-.55+.18*k), (.035, .03, .035)) for u in (-1, 1) for k in range(7)]
    if not far(): tint(.65); [bar(RUST, (x+u, 3.56, 2.0), (x+u, face-.06, z-.62), .09, .07) for u in (-.5, .5)]; tint(.62); box(BRICKS, (x, 3.66, 2.47), (1.0, .28, .16))
    wall_joint((x, face, z), 'Y', r, False); ends = [face+.36, 4.55, 5.35, 6.15, 6.78]
    with spot((x, 0, z), 'Y'):
        for a, b in zip(ends, ends[1:]): tint(r and rnd.uniform(.58, .82)); rev(ZINC, [(a, r), (b, r)], 20); tint(.55); far() or (hoop(b, r, .07, .02, RUST, 20), bolts(b, r+.02, 14, .025))
    with spot((x, 6.74, z), 'Y'): tint(.66); pipe_end(r-.02, .26, ZINC, .40)
    if not far(): tint(.55); bar(IRON, (x-r-.16, 4.95, z), (x+r+.05, 4.95, z), .035); tint(.85, RED); bar(PAINT, (x-r-.15, 4.95, z), (x-r-.15, 4.72, z-.42), .05, .03)
    tint(.6); ibeam(RUST, (x, 6.40, T), (x, 6.40, z-r-.05), .14, .12, .02); box(RUST, (x, 6.40, T+.02), (.30, .30, .03)); box(RUST, (x, 6.40, z-r-.03), (.46, .12, .05))


# ------------------------------------------------------------------ what moves
def gate():
    """The iron plate, about the middle of its lower edge when it is up."""
    tint(.75); box(IRON, (0, 0, 1.30), (.09, 3.30, 2.60)); tint(.8); [bar(RUST, (-.07, -1.6, z), (-.07, 1.6, z), .14, .07) for z in (.25, 1.0, 1.75, 2.45)]; [bar(RUST, (.07, -1.6, z), (.07, 1.6, z), .14, .07) for z in (.25, 1.75)]
    tint(.55); [box(IRON, (0, y, 2.68), (.16, .22, .20)) for y in (-1.1, 1.1)]
def gate_chain(length):
    k = max(4, round(length*4))
    def draw(): tint(.55); bar(IRON, (0, 0, 0), (0, 0, length), .06, .045) if not near() else [bar(IRON, (0, 0, length*(i+.08)/k), (0, 0, length*(i+.92)/k), .075 if i % 2 else .035, .035 if i % 2 else .075) for i in range(k)]
    return draw
def weight(): tint(.75); box(CON, (0, 0, .5), (.62, .56, 1.0)); tint(.6); box(IRON, (0, 0, 1.04), (.30, .30, .08)); [bar(RUST, (s*.33, -.29, .5), (s*.33, .29, .5), .05, .10) for s in (-1, 1)]
def level(): return placed(Matrix.Translation(V((0, 0, .60))) @ turned((math.cos(CLIMB), 0, -math.sin(CLIMB)), (0, 1, 0), (math.sin(CLIMB), 0, math.cos(CLIMB))))   # the skip's body rides upright
def skip():
    """The skip in the track's own frame: X up the slope, Z away from it. A wedge of iron holds its body level."""
    lo, hi = .52, .68; pts = [(-.50, -lo, 0), (.56, -lo, 0), (.56, lo, 0), (-.50, lo, 0), (-.62, -hi, .92), (.80, -hi, .92), (.80, hi, .92), (-.62, hi, .92)]; q = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)]
    with level():
        for f in q: tint(rnd.uniform(.82, 1.), BLUE); faces(PAINT, pts, [f])
        tint(.55); faces(RUST, [(x*.965, y*.965, z+.02) for x, y, z in pts], [tuple(reversed(f)) for f in q]); tint(.75); [bar(RUST, pts[4+i], pts[4+(i+1) % 4], .08, .07) for i in range(4)]; [bar(RUST, pts[i], pts[4+i], .06) for i in range(4)]
        if not far(): [bar(RUST, V(pts[a]).lerp(V(pts[b]), .5), V(pts[4+a]).lerp(V(pts[4+b]), .5), .06) for a, b in ((0, 1), (2, 3))]
    c, k = math.cos(CLIMB), math.sin(CLIMB); under = lambda x: V((x*c, 0, .60-x*k))
    for y in (-.50, .50): o = V((0, y, 0)); tint(.65); bar(IRON, (-.62, y, -.10), (.72, y, -.10), .09, .08); [bar(IRON, under(x)+o, (px, y, -.10), .07, .07) for x, px in ((-.48, -.34), (-.48, -.60), (.05, .15), (.54, .42))]
    for x in (-.46, .56):
        for s in (-1, 1):
            with spot((x, s*SIDEWAYS, -.05), 'Y'): tint(.6); rev(IRON, [(-.05, 0), (-.05, .14), (.05, .14), (.05, 0)], 16)
        tint(.6); bar(IRON, (x, -SIDEWAYS, -.05), (x, SIDEWAYS, -.05), .06)
    tint(.65); [bar(IRON, (.72, y, -.08), (1.18, 0, .30), .06) for y in (-.40, .40)]
def load():
    with level(): heap(-.56, .74, -.60, .60, lambda x, y: .80+.24*max(0, 1-math.hypot(x-.08, y)/.75), 34, .10, 33)
def cable(length):
    def draw(): tint(.45); bar(IRON, (0, 0, 0), (length, 0, 0), .035)
    return draw
def lever():
    """The see-saw, from an old railway handcar: a cross handle for two hands at each end, and two pawls on the toothed wheel."""
    tint(.9, RED); [bar(PAINT, (0, 0, .02), (s*ARM, 0, 0), .12, .15) for s in (-1, 1)]; [bar(PAINT, (s*.75, 0, .05), (0, 0, .30), .07, .06) for s in (-1, 1)]; bar(PAINT, (0, 0, 0), (0, 0, .34), .10, .08)
    tint(.60); box(IRON, (0, 0, 0), (.34, .18, .28)); tint(.95); [tube(WOOD, [(s*ARM, -.46, .02), (s*ARM, .46, .02)], .036, 10) for s in (-1, 1)]; tint(.6); [box(IRON, (s*(ARM-.02), 0, .02), (.16, .20, .13)) for s in (-1, 1)]
    tint(.55); [bar(IRON, (s*.62, .02, -.03), (s*.62, .20, -.03), .06, .06) for s in (-1, 1)]; [bar(IRON, (s*.62, .19, -.03), (s*.47, .19, .12), .06, .05) for s in (-1, 1)]
def ratchet():
    """The toothed wheel and the drum, which turn together."""
    with placed(AXIS['Y']):
        tint(.62); rev(IRON, [(.15, 0), (.15, .46), (.23, .46), (.23, 0)], 24 if near() else 12)
        if near():
            for i in range(24): t = math.tau*i/24; box(IRON, (.475*math.cos(t), .475*math.sin(t), .19), (.09, .05, .08), t+.55)
        tint(.8, CRANE); [box(PAINT, (.28*math.cos(t), .28*math.sin(t), .145), (.12, .12, .012), t) for t in (0, math.pi/2, math.pi, math.pi*1.5)]
    cable_drum()
def glow(pts, f, heat):
    """Lining lit by the fire: pure red tells the shader that this is brick, and how hot."""
    faces(EMBER, pts, f, False, [[heat(*p), 0, 0] for p in pts], [(p[0]*FINE*1.4+p[1]*FINE*1.4, p[2]*FINE*1.4+(p[1]*FINE*1.4 if p[2] < T+.1 else 0)) for p in pts])
def fire():
    """Everything that glows, shown only while it burns."""
    n = 14 if near() else 8; bore = [(y*.985, z-.015 if z > 1 else z+.02) for y, z in arch(1.42, 1.0, 1.42, n, T+.02)]; k = len(bore); xs = [MAIN+.10+(X0-.42-MAIN-.10)*i/5 for i in range(6)]; warm = lambda x, y, z: min(1., .42+.62*(x-MAIN)/2.7)*(1.05-.12*z)
    glow([(x, y, z) for x in xs for y, z in bore], [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(5) for j in range(k-1)], warm); glow([(xs[-1], y, z) for y, z in bore]+[(xs[-1], 0, 1.2)], [(i+1, i, k) for i in range(k-1)]+[(0, k-1, k)], lambda *p: 1.)
    glow([(x, y, T+.035) for x in xs for y in (-1.38, 0, 1.38)], [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(5) for j in (0, 1)], warm); r = random.Random(21)
    for i in range(150 if near() else 40 if not far() else 0): u = r.random(); d = r.uniform(-1.25, 1.25); tint(1.); stone(V((X0-.50-1.5*u, d, T+.14+(1.0-.3*abs(d))*(1-u)**1.2)), .17*r.uniform(.7, 1.4), r, EMBER if r.random() < .5 else BLACK, 1.1)
    for i, d in enumerate(DOORS):
        if i == 1: glow([(d+a*.5, -HW-.18, z) for a, z in ((-1, SILL-.02), (1, SILL-.02), (1, SILL+.02), (-1, SILL+.02))], [(0, 1, 2, 3)], lambda *p: .8); continue
        a, b, y0, y1 = d-WIDE+.012, d+WIDE-.012, -HW+.02, -HW+1.22; s0, l0 = SILL+.012, LINTEL-.012
        if far(): glow([(a, -HW-.05, s0), (b, -HW-.05, s0), (b, -HW-.05, l0), (a, -HW-.05, l0)], [(0, 1, 2, 3)], lambda *p: .8); continue
        q = [(a, y0, s0), (b, y0, s0), (b, y0, l0), (a, y0, l0), (a, y1, s0), (b, y1, s0), (b, y1, l0), (a, y1, l0)]; glow(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], lambda x, y, z: .55 if y < -HW+.5 else 1.)
        for _ in range(46 if near() else 18): u = r.random(); tint(1.); stone(V((r.uniform(a+.1, b-.1), y0+.08+1.0*u, s0+.05+.42*u)), .13*r.uniform(.7, 1.4), r, EMBER if r.random() < .85 else BLACK, 1.1)


LIE = OUT @ Matrix.Translation(FOOT_) @ turned(WAY, (0, -1, 0), V((WAY.z, 0, -WAY.x)))
HANG = SHEAVE+V((0, -.28, -.05)); CABLE = HANG-(LIE @ V((1.18, 0, .30))); PULL = -CABLE.normalized(); ACROSS = V((-1, 0, 0))
PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('HeatGate', None, Matrix.Translation(V((GATE, 0, 3.42))), gate), ('HeatGateChains', None, Matrix.Translation(V((GATE, 0, 6.52))), lambda: [gate_chain_at(y, .42) for y in (-1.1, 1.1)]), ('HeatWeight', None, Matrix.Translation(V((GATE, -3.51, 1.45))), weight), ('HeatWeightChain', None, Matrix.Translation(V((GATE, -3.51, 6.78))), lambda: gate_chain_at(0, 4.27)),
         ('HeatTrack', None, LIE, None), ('HeatSkip', 'HeatTrack', Matrix.Identity(4), skip), ('HeatLoad', 'HeatSkip', Matrix.Identity(4), load), ('HeatCable', None, Matrix.Translation(HANG) @ turned(PULL, ACROSS, PULL.cross(ACROSS)), cable(CABLE.length)),
         ('HeatLever', None, Matrix.Translation(LEVER), lever), ('HeatRatchet', None, Matrix.Translation(LEVER), ratchet), ('HeatCrank', None, Matrix.Translation(TURN+V((.10, 0, 0))), fan_crank), ('HeatFanA', None, Matrix.Translation(FANS[0]+V((.50, 0, 0))), lambda: fan_blades(1.02)), ('HeatFanB', None, Matrix.Translation(FANS[1]+V((.66, 0, 0))), lambda: fan_blades(.86)), ('HeatFire', None, Matrix.Identity(4), fire)]
def gate_chain_at(y, length=1.0):
    with placed(Matrix.Translation(V((0, y, -length)))): gate_chain(length)()
MARKS = {'Port_steam_out': (10, 2, 3.08), 'Port_hot_water_out': (10, 0, 1.05), 'Port_exhaust': (3, 7, 3.2), 'Port_water_in': (10, -4, .65), 'Port_heat_w': (-10, 0, 1.05), 'Port_fuel': (5, 7, .8), 'Port_fuel_s': (5, -7, .8)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); drum.material(EMBER, (.10, .04, .02), (.62, .13, .02)); print('SLOPE', round(math.degrees(CLIMB), 1), 'TRAVEL', round(RUN.length, 3)); export(PARTS, MARKS, (Path(q.output)/'heat_source_tunnel.glb').resolve(), pictures, (10., 7.))
