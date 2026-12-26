"""The grade 1 Coolant Tank on its 12 x 6 m plot: one oblong tank of corrugated steel on brick piers, braced by five frames.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/coolant_tank_builder.py -- --output assets/buildings/tanks

After the mockup .asset-image/concepts/steelworks-g1/coolant_tank_g1-v1.png. It stands on the outer edge of the works with its north side
against the Cooling Station. Water comes in on the west side at 0.65 m, climbs the end wall and pours over the rim; it runs out by itself
through the floor to the north side. `Pool` (the water) and `Float` (the red pointer on the board) are nodes of their own at z = 0 of
their travel: scripts/coolant_tank_view.gd moves them with what the tank holds. Its numbers FLOOR and FULL are repeated there.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

COAT, GALV, BOARDS = 'Loose_Paint', 'Loose_Galvanised', 'Loose_Timber'   # made in scripts/loose_store.gd
BRICKRED, STRAW = '7c4438', 'c3bba4'            # the posts' old paint
T = .15
LX, LY, R = 5.5, 2.5, 1.35                       # half the tank's length and width, the radius of its corners
FLOOR, TOP_Z, FULL = 1.30, 5.05, 4.80            # the tank's floor, the top of its wall, the water when full
RINGS = (FLOOR, 2.55, 3.80, TOP_Z)
RIB, DEEP = .179, .034                           # the corrugation's pitch and depth
FRAMES = (-3.8, -1.95, -.05, 1.85, 3.75); POST = 2.80
PIERS = (-4.7, -2.35, 0., 2.35, 4.7)
DECK0, DECK1, DECK = -1.83, 4.78, 5.25           # where the deck begins and ends, the middle of its boards
OUT = -1.                                        # the outlet's x
RISER = -5.78
LADDER = 2.80
MOSS, LIME = lin('3f4c28'), lin('cfd0c8')
FRONT = 2*(LX-R)                                 # length of a straight long side
AROUND = 2*FRONT+4*(LY-R)+math.tau*R


def rim(s, o=0.):
    """A point s metres round the wall, counter-clockwise from the west end of the south side, and the way out from there."""
    s %= AROUND; q = math.pi/2*R
    for p, d, l in (((-LX+R, -LY), 0, FRONT), ((LX, -LY+R), 90, 2*(LY-R)), ((LX-R, LY), 180, FRONT), ((-LX, LY-R), 270, 2*(LY-R))):
        a = math.radians(d); h = V((math.cos(a), math.sin(a), 0)); n = V((h.y, -h.x, 0))
        if s <= l: return V((*p, 0))+h*s+n*o, n
        s -= l
        if s <= q: c = V((*p, 0))+h*l-n*R; b = a-math.pi/2+s/R; n = V((math.cos(b), math.sin(b), 0)); return c+n*(R+o), n
        s -= q
def stops(s0, s1, step):
    """Places along the wall from s0 to s1, closer together round the corners."""
    n = max(1, math.ceil((s1-s0)/step)); return [s0+(s1-s0)*i/n for i in range(n+1)]
def wall_step(): return .34 if near() else .45 if not far() else .9
def band(m, prof, step=None, smooth=False):
    """A strip all the way round; `prof` is [(height, distance outside the wall)], going up the outside."""
    at = stops(0, AROUND, step or wall_step())[:-1]; k = len(at)
    for (z0, o0), (z1, o1) in zip(prof, prof[1:]):
        pts = [rim(s, o)[0]+UP*z for z, o in ((z0, o0), (z1, o1)) for s in at]
        faces(m, pts, [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], smooth)


# ------------------------------------------------------------------ the wall
runs = random.Random(11); STREAKS = [(runs.uniform(0, AROUND), runs.uniform(.10, .30), runs.uniform(.25, .75), runs.uniform(.6, 2.6)) for _ in range(34)]
def weather(c, s, z, valley):
    """Ribs in their own shade, lime where water ran down, moss at the foot."""
    c = [x*(.58 if valley else 1.) for x in c]
    for at, w, much, long in STREAKS:
        d = abs((s-at+AROUND/2) % AROUND-AROUND/2)
        if d < w: c = blend(c, LIME, min(1, much*1.2)*(1-d/w)*max(0, 1-(TOP_Z-z)/long)*.8)
    foot = .80+.35*math.sin(s*1.7)+.18*math.sin(s*4.3+1); low = max(0, 1-(z-FLOOR)/foot); return blend(c, [x*(.6 if valley else 1.) for x in MOSS], min(.85, low*1.1))
def sheet(s0, s1, z0, z1, m, hue=None, v=1., out=0.):
    """One corrugated sheet, its ribs lying round the tank."""
    waves = round((z1-z0)/RIB); per = 4 if near() else 2; n = waves*per if not far() else 1; wave = (0, 1, 0, -1) if near() else (-1, 1)
    at = stops(s0, s1, wall_step()); k = len(at); base = lin(hue, v) if hue else [v]*3; pts, cols, uvs = [], [], []
    for j in range(n+1):
        z = z0+(z1-z0)*j/n; w = 0 if far() else wave[j % per]
        for s in at: pts.append(rim(s, out+w*DEEP)[0]+UP*z); cols.append(weather(base, s, z, w < 0)); uvs.append((s*.4, z*.4))
    faces(m, pts, [(j*k+i, j*k+i+1, (j+1)*k+i+1, (j+1)*k+i) for j in range(n) for i in range(k-1)], True, cols, uvs)
def wall():
    r = random.Random(5)
    for ring, (z0, z1) in enumerate(zip(RINGS, RINGS[1:])):
        n = 8 if not far() else 4; shift = (.9, 2.4, .2)[ring]
        for i in range(n):
            a, b = shift+AROUND*i/n, shift+AROUND*(i+1)/n; old = (ring, i) in ((0, 3), (1, 5), (2, 2), (2, 6)); v = r.uniform(.60, .92) if old else r.uniform(.19, .31)
            sheet(a, b+(.10 if not far() else 0), z0, z1, RUST if old else GALV, None, v, .010*(i % 2)+.004)
            if near(): tint(.5); [bolt(a+.05, z0+RIB*(q+.75)) for q in range(int((z1-z0)/RIB))]
    if not far(): # The sheets that were let in later, on the south side.
        for s0, s1, z0, z1, m, hue, v in ((.02, 1.80, 3.90, 4.99, RUST, None, .92), (.42, 1.62, 2.68, 3.74, COAT, '486079', .62), (2.05, 3.42, 2.68, 3.74, COAT, STRAW, .72)):
            s0 += .22; s1 += .22; k = round((z1-z0)/RIB); sheet(s0, s1, z0, z0+k*RIB, m, hue, v, .045); tint(.42)
            if near(): [bolt(s, z0+RIB*(q+.25), .085) for s in (s0+.05, s1-.05) for q in range(k)]; [bolt(s, z, .085) for s in stops(s0+.05, s1-.05, .2) for z in (z0+.045, z0+k*RIB-.14)]
    # Inside, down to the floor, for when the water is low.
    if not far():
        c = [.30, .33, .32]; at = stops(0, AROUND, .6)[:-1]; k = len(at); zs = [TOP_Z-(TOP_Z-FLOOR)*j/12 for j in range(13)]; pts = [rim(s, -.05-(DEEP if j % 2 else 0))[0]+UP*z for j, z in enumerate(zs) for s in at]
        faces(ZINC, pts, [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(12) for i in range(k)], True, [[x*(1.5 if j < 2 else 1 if j % 2 else .8) for x in c] for j in range(13) for _ in at])
        tint(.3, '4a5a50'); faces(CON, [rim(s, -.05)[0]+UP*(FLOOR+.01) for s in at], [tuple(range(k))])
    tint(.42); band(RUST, [(FLOOR-.03, .02), (FLOOR-.03, .075), (FLOOR+.07, .075), (FLOOR+.09, .02)])
    for z in RINGS[1:-1]: # Flat hoops over the joints, each closed with bolted lugs.
        tint(.80); band(RUST, [(z-.055, .02), (z-.055, .062), (z+.055, .062), (z+.055, .02)])
        for s in (2.62, FRONT+3.3, AROUND-2.2) if near() else ():
            for d in (-.06, .06): p, n = rim(s+d, .11); tint(.6); box(RUST, p+UP*z, (.03, .10, .12), math.atan2(n.x, -n.y)) if abs(n.x) < .1 else None
    tint(.60, '4f6272'); band(COAT, [(TOP_Z-.03, .02), (TOP_Z-.03, .085), (TOP_Z+.13, .085), (TOP_Z+.13, -.07), (TOP_Z-.05, -.07)])
    if near(): tint(.5); [bolt(s, TOP_Z+.05, .10) for s in stops(0, AROUND, .42)[:-1]]
def bolt(s, z, o=.052): p, n = rim(s, o); box(IRON, p+UP*z, (.035, .035, .035), math.atan2(n.y, n.x))


# ------------------------------------------------------------------ what carries it
def piers():
    r = random.Random(3)
    for x in PIERS:
        for y in (-2.16, 0, 2.16):
            tint(.55); box(CON, (x, y, T+.05), (.82, .78, .10))
            n = 5 if near() else 1; h = (.92-.25)/n
            for i in range(n): tint(r.uniform(.74, .98)); d = r.uniform(-.004, .004); box(BRICKS, (x+d, y-d, .25+h*(i+.5)), (.66, .64, h-(.012 if n > 1 else 0)))
            if n > 1: tint(.42); box(CON, (x, y, .585), (.64, .62, .66))
        tint(r.uniform(.55, .7)); ibeam(RUST, (x, -2.62, 1.045), (x, 2.62, 1.045), .23, .20, .028)
    b = -5.44; k = 0
    while b < 5.40: # Old floor boards, no two sawn to one length.
        w = r.uniform(.36, .44) if not far() else 1.55; w = min(w, 5.46-b); e0, e1 = (r.uniform(2.55, 2.63) for _ in 'ab'); tint(r.uniform(.9, 1.5), 'c9c6c4'); b0, b1 = b, b+w-.018
        box(BOARDS, ((b0+b1)/2, (e1-e0)/2, 1.215), (b1-b0, e0+e1, .105)); b += w; k += 1
def frames():
    """An I-beam outside each long wall and one across the top, so that the water cannot push the walls apart."""
    r = random.Random(8)
    for i, x in enumerate(FRAMES):
        hue = BRICKRED if i % 2 == 0 else STRAW
        for k in (-1, 1):
            GRAIN[0] = 1.9; tint(r.uniform(.84, .98), hue); ibeam(PAINT, (x, k*POST, T+.03), (x, k*POST, 5.29), .29, .27, .034); GRAIN[0] = 1.
            if far(): continue
            tint(.6); box(RUST, (x, k*POST, T+.02), (.50, .37, .04)); box(RUST, (x, k*POST, 5.30), (.34, .33, .03))
            if near(): tint(.45); [box(IRON, (x+a*.20, k*POST+b*.14, T+.055), (.05, .05, .035)) for a, b in SQUARE]; tint(.62); [box(RUST, (x+.11*s, k*POST, T+.12), (.09, .02, .16)) for s in (-1, 1)]
            for z in RINGS[1:-1]: tint(.55); box(RUST, (x, k*(LY+.095), z), (.24, .075, .10))   # packing between hoop and post
        tint(r.uniform(.62, .80)); ibeam(RUST, (x, -2.96, 5.44), (x, 2.96, 5.44), .25, .22, .03)
        if near(): tint(.55); [box(RUST, (x+s*.06, y, 5.44), (.06, .02, .19)) for s in (-1, 1) for y in (-2.8, 2.8, -1., 1.)]; tint(.42); [box(IRON, (x+a*.08, k*POST+b*.08, 5.34), (.04, .04, .04)) for k in (-1, 1) for a, b in SQUARE]


# ------------------------------------------------------------------ deck, rail, ladder, level board
def reach(x): # Half the width of the wall's rim at x.
    d = abs(x)-(LX-R); return LY if d <= 0 else LY-R+math.sqrt(max(0, R*R-d*d))
def deck():
    r = random.Random(9)
    for y in (-1.25, 1.25): tint(.55); box(WOOD, ((DECK0+DECK1)/2, y, DECK-.13), (DECK1-DECK0-.04, .12, .19))
    x = DECK0
    while x < DECK1-.05:
        w = min(r.uniform(.24, .31) if near() else .56 if not far() else 1.7, DECK1-x); e = min(reach(x), reach(x+w))+.06; a, b = e+r.uniform(-.02, .05), e+r.uniform(-.02, .05); v = r.uniform(.62, 1.02); tint(v*1.9, 'bfc0c6')
        box(BOARDS, (x+w/2, (b-a)/2, DECK), (w-.016, a+b, .055))
        if near():
            for y in (-1.25, 1.25): tint(.3); [box(IRON, (x+w/2+s*.06, y, DECK+.028), (.022, .022, .008)) for s in (-1, 1)]
        x += w
    # The hatch, once the tailboard of a lorry.
    cx, cy, w, d = 2.80, -.35, 1.42, 1.50; z = DECK+.03
    n = 6 if near() else 1
    for i in range(n): tint(r.uniform(.72, .92), GREEN); box(PAINT, (cx, cy-d/2+d*(i+.5)/n, z+.06), (w, d/n-(.016 if n > 1 else 0), .07))
    if not far():
        tint(.62, GREEN); [box(PAINT, (cx+k*(w/2-.05), cy, z+.105), (.09, d, .03)) for k in (-1, 1)]; tint(.5); [box(RUST, (cx+k*.42, cy+d/2+.03, z+.06), (.16, .12, .05)) for k in (-1, 1)]; near() and tube(ZINC, [(cx-.14, cy-d/2+.14, z+.10), (cx-.14, cy-d/2+.14, z+.18), (cx+.14, cy-d/2+.14, z+.18), (cx+.14, cy-d/2+.14, z+.10)], .014, 6)
def fence(pts):
    """Yellow scaffolding tube, clamped together."""
    z = DECK+.025
    for a, b in zip(pts, pts[1:]):
        a, b = V((*a, z)), V((*b, z)); n = max(1, round((b-a).length/1.35))
        for i in range(n+1):
            p = a.lerp(b, i/n); tint(rnd.uniform(.86, 1.), YELLOW); pole(p, p+UP*1.02, .030, PAINT)
            if near(): tint(.62, YELLOW); [box(PAINT, p+UP*h, (.095, .095, .085)) for h in (.52, .99)]; tint(.5); box(RUST, p+UP*.01, (.15, .15, .02))
        for h in (.52, .99): tint(.95, YELLOW); pole(a+UP*h, b+UP*h, .030, PAINT)
def rails():
    x, y = DECK0+.12, 2.47; e = DECK1-.22
    fence([(x, y), (x, -y), (LADDER-.36, -y)]); fence([(LADDER+.36, -y), (e, -min(y, reach(e)-.02))])
def ladder():
    y = -2.80; hw = .23; tint(.42)
    for k in (-1, 1): bar(RUST, (LADDER+k*hw, y, T), (LADDER+k*hw, y, 6.28), .035, .075)
    n = 17 if not far() else 0
    for i in range(n): tint(.50); bar(RUST, (LADDER-hw, y, T+.30*(i+1)), (LADDER+hw, y, T+.30*(i+1)), .032)
    if not far(): tint(.42); [bar(RUST, (LADDER+k*hw, y+.02, z), (LADDER+k*hw, -LY-.05, z), .03, .045) for k in (-1, 1) for z in (RINGS[1], RINGS[2])]; [bar(RUST, (LADDER+k*hw, y+.02, 6.24), (LADDER+k*hw, -2.42, 6.24), .035) for k in (-1, 1)]; [bar(RUST, (LADDER+k*hw, -2.42, 6.24), (LADDER+k*hw, -2.42, DECK+.02), .035) for k in (-1, 1)]
BOARD = .72
def board():
    tint(.74, STRAW); box(COAT, (BOARD, -LY-.125, (1.42+4.98)/2), (.30, .045, 4.98-1.42)); tint(.5); not far() and [box(RUST, (BOARD, -LY-.075, z), (.36, .06, .07)) for z in RINGS[1:-1]]
    if far(): return
    tint(.14)
    for i in range(11): long = i % 5 == 0; box(BLACK, (BOARD-(.03 if long else .06), -LY-.150, FLOOR+.18+(FULL-FLOOR-.18)*i/10), (.22 if long else .14, .008, .035))
def pointer(): # Its middle is the node's origin.
    tint(.8, 'a03a2c'); box(COAT, (0, -LY-.165, 0), (.36, .05, .17)); tint(.6); not far() and [box(PAINT, (k*.19, -LY-.135, 0), (.03, .09, .13)) for k in (-1, 1)]


# ------------------------------------------------------------------ pipes
def ring(p, d, r, wide=1.55, t=.05):
    if far(): return
    with spot(p, d): tint(.74, BLUE); rev(PAINT, [(-t, r), (-t, r*wide), (t, r*wide), (t, r)], 18); tint(.5); near() and bolts(t, r*(1+wide)/2, 8, .032)
def mouth(p, d, r):
    """A flange exactly on the plot's edge, and the lower, smaller one for a Water Pipe under it."""
    p, d = V(p), V(d)
    with spot(p-d*.05, d): tint(.74, BLUE); rev(PAINT, [(-.05, r), (-.05, r*1.55), (.05, r*1.55), (.05, r*.84)], 18); tint(.12); rev(BLACK, [(.05, r*.84), (-.08, r*.84), (-.08, 0)], 18)
    with spot(V((p.x, p.y, .35))-d*.04, d): tint(.74, BLUE); rev(PAINT, [(-.04, .07), (-.04, .125), (.04, .125), (.04, 0)], 14)
def run(pts, r, bend=.24, v=.95): tint(v, BLUE); tube(PAINT, pts, r, 16, bend) if not far() else [bar(PAINT, a, b, r*1.9) for a, b in zip(pts, pts[1:])]
def valve(p, away, r):
    p, away = V(p), V(away); tint(.86, RED); box(PAINT, p, (.34, .34, .30)); tint(.6); bar(IRON, p, p+away*.40, .045)
    with spot(p+away*.40, away): tint(.95, RED); handwheel(r, 5, PAINT, .024)
def inlet():
    r = .135; mouth((-6, 0, .65), (-1, 0, 0), r); run([(-5.86, 0, .65), (RISER, 0, .65)], r); run([(RISER, 0, .35), (-6, 0, .35)], .07, .05)
    run([(RISER, 0, T+.05), (RISER, 0, 5.72), (-4.62, 0, 5.72), (-4.62, 0, 5.02)], r, .30)
    tint(.5); box(CON, (RISER, 0, T+.05), (.42, .56, .10))
    ring((RISER, 0, 3.10), (0, 0, 1), r, 1.50); ring((RISER, 0, 5.18), (0, 0, 1), r, 1.45); ring((-5.12, 0, 5.72), (1, 0, 0), r, 1.5); ring((-4.62, 0, 5.24), (0, 0, 1), r, 1.45)
    valve((RISER, 0, 1.62), (0, -1, 0), .185)
    if not far(): tint(.6); [box(RUST, (-5.60, k*.17, z), (.22, .035, .09)) for k in (-1, 1) for z in RINGS[1:-1]]; [box(RUST, (RISER-.12, 0, z), (.03, .37, .09)) for z in RINGS[1:-1]]
def outlet():
    r = .15; y = 2.33; mouth((OUT, 3, .65), (0, 1, 0), r); run([(OUT, 2.86, .65), (OUT, y, .65), (OUT, y, 1.18)], r, .20); run([(OUT, 2.72, .62), (OUT, 2.72, .35), (OUT, 3, .35)], .07, .06)
    ring((OUT, y, 1.10), (0, 0, 1), r, 1.6); valve((OUT, 2.60, .67), (-1, 0, 0), .16)


def damp(x, y):
    blot = .35+1.1*abs(math.sin(x*2.7+1.3*math.sin(y*1.9))*math.sin(y*3.1+1.7*math.sin(x*1.3)))
    under = max(0, 1-max(abs(x)/6.4, abs(y)/2.9)**4); return blot*(.75*under+.42*near_to((RISER, 0), 1.5)(x, y)+.40*near_to((OUT, 2.8), 1.2)(x, y)+.45*(.5+.5*math.sin(x*2.1+y)*math.sin(y*3.3-x*.7)))
def fixed():
    slab(T, damp); piers(); wall(); frames(); deck(); rails(); ladder(); board(); inlet(); outlet()
def pool():
    tint(1.); at = stops(0, AROUND, .5)[:-1]; faces(PAINT, [rim(s, -.05-DEEP)[0] for s in at], [tuple(range(len(at)))])


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('Float', None, Matrix.Translation((BOARD, 0, FULL)), pointer), ('Pool', None, Matrix.Translation((0, 0, FULL)), pool)]
MARKS = {'Port_liquid_in': (-6, 0, .65), 'Port_coolant_out': (OUT, 3, .65)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); [drum.material(n, (1., 1., 1.)) for n in (COAT, GALV, BOARDS)]; export(PARTS, MARKS, (Path(q.output)/'coolant_tank_salvage.glb').resolve(), pictures, (6., 3.), 6.6)
