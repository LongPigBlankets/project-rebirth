"""The Carbon Source and the Injection Lance, grade 1, rebuilt from 1960s-1990s salvage after the owner's chosen mockups.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/salvage_steelworks_builder.py -- --output assets/buildings/steelworks/salvage

Owner, 24 Dec 2026: both on 12 x 20 m plots; "don't use 2 concrete mixers for the carbon source but one larger one and a single tower";
for the lance "just increase the size of things to fill the yard better instead of just random pipes and then nothing". The drum and its
drive are drawn at the size of a lorry's and enlarged by MILL, the lance's parts by LINE, TOWER and PUMP; ladders, rails, drums and
sacks stay life-size.
At first: both at least 5 m tall, far more machinery, filling their plot; not Victorian but salvaged 1960s-1990s
equipment with corrugated sheet, mixed with wood, brick and forged metal; "use the mixer drum and the silo"; and the silo gets
a visible air pump of leather and iron, the game's grade 1 Compressor: the bellows of its icon, drawn large and in a pair.

Carbon Source. Coal arrives at the north edge (0.8 m) into a long steel bunker down the east side. One grain auger, wound by hand, lifts
it to the hopper of the tower, and a chute drops it into the mouth of the drum: a concrete mixer's, 11 m long and 6 m across, which
turns with steel balls inside. Ground carbon falls through slots round its belly into a pan, and an auger brings it to the box at the
west edge (1.2 m). What is not wanted at once is bagged and kept under the lean-to.
Injection Lance. Powder arrives at the east edge (1.2 m) in a feed box; an auger lifts it into the silo, 5 m across, and a valve drops it
into the blasting pot under it. Two bellows as long as a lorry take turns under a rocking beam and fill a wind box and a railway tank
wagon's barrel, which the north edge's air (1.05 m) enters too. The blast carries the powder straight across the yard to the tail of
the 16 m lance, which a carriage pushes through the sleeve in the south edge (1.2 m).
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from salvage_kit import turned

T = .15          # top of the slab
R3 = Matrix.Rotation


# ================================================================== the Carbon Source
A, B = V((-2.2, -.25, 1.95)), V((1.95, -.25, 3.0)); D = (B-A).normalized(); L = (B-A).length; SLOPE = math.atan2(D.z, D.x)
MILL_X, BELLY, SIZE, LOW = -1.5, .75, 2.6, -1.                # the drum's line, where its slots lie, how much it is enlarged, how far it is let down
MILL = Matrix.Translation(V((MILL_X-SIZE*.25, BELLY-SIZE*(-2.2+4.15*.475), LOW))) @ R3(math.pi/2, 4, 'Z') @ Matrix.Scale(SIZE, 4); G0 = (T-LOW)/SIZE; GZ = .70   # the ground and its girders in the drum's own measure
TILT = Matrix.Translation(A) @ R3(-SLOPE, 4, 'Y')
PROFILE = [(0, .60), (.16, .98), (.42, 1.18), (.62, 1.12), (.86, .76), (1., .60)]; HUES = [YELLOW, YELLOW, IVORY, RED, IVORY]
TRACK, ROLLER = .95, .19                          # the steel ring and the rollers under it
ROLL = [V((.86*L, s*(TRACK+ROLLER)*math.sin(.66), -(TRACK+ROLLER)*math.cos(.66))) for s in (-1, 1)]
CRANK = V((-2.36, -2.45, .995)); LIFT = [V((3.55, 4.6, .95)), V((-.55, 8.35, 9.95))]; WINCH = V((2.16, 4.25, 1.45)); SIDE = -2.76


def drum_radius(t):
    for (t0, r0), (t1, r1) in zip(PROFILE, PROFILE[1:]):
        if t <= t1: return r0+(r1-r0)*(t-t0)/(t1-t0)
def mill_drum():
    """In its own frame: the axis is X, from the gearbox at 0 to the mouth at L."""
    GRAIN[0] = 1.5; drum_plates(); GRAIN[0] = 1.
def drum_plates():
    with placed(AXIS['X']):
        for i, (((t0, r0), (t1, r1)), hue) in enumerate(zip(zip(PROFILE, PROFILE[1:]), HUES)):
            for k in range(2 if near() and t1-t0 > .15 else 1):
                n = 2 if near() and t1-t0 > .15 else 1; u0, u1 = t0+(t1-t0)*k/n, t0+(t1-t0)*(k+1)/n; shell([(u0*L, drum_radius(u0)), (u1*L, drum_radius(u1))], hue, 52, .86, stain=.5 if k in (0,) or n == 1 else .35, turn=i*.7+k*.4)
        tint(.85); [hoop(t*L, drum_radius(t), .075, .04, RUST, 44) for t in (.01, .16, .42, .62)]
        tint(.55); rev(BLACK, [(0, 0), (0, .60)], 28); hoop(.86*L, drum_radius(.86), .17, TRACK-drum_radius(.86), IRON, 44); tint(.8); hoop(.995*L, .60, .07, .035, RUST, 40)
        # The mouth: a dark throat with the mixing blade still welded inside.
        tint(.45); rev(BLACK, [(L, .58), (L-.5, .70), (L-1.15, .86), (L-1.15, 0)], 32)
        if near():
            tint(.8); n = 40
            for h in (0, math.pi):
                pts = [(r*math.cos(h+i*.16), r*math.sin(h+i*.16), L-.04-i*.024) for i in range(n+1) for r in (.36+.0035*i, .59+.0055*i)]; f = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]
                faces(RUST, pts, f, True); faces(RUST, [(x, y, z-.008) for x, y, z in pts], [tuple(reversed(q)) for q in f], True)
        # Slots round the belly, where the ground powder falls out, each in a steel frame.
        z = .475*L; r = drum_radius(.475); k = 16 if not far() else 8; tint(.8); rev(RUST, [(z-.21, r-.02), (z-.21, r+.030), (z+.21, r+.010), (z+.21, r-.03)], 44)
        for i in range(k): t = math.tau*(i+.5)/k; tint(.35); box(BLACK, ((r+.018)*math.cos(t), (r+.018)*math.sin(t), z), (.03, .14 if k == 16 else .2, .30), t); tint(.7); near() and [box(ZINC, ((r+.036)*math.cos(t), (r+.036)*math.sin(t), z+u), (.014, .15, .022), t) for u in (-.08, .0, .08)]
        if not far(): # A manhole, patches and lifting lugs, which also show that it turns.
            for t, u, hue in ((.5, .30, None), (3.5, .27, None), (2.1, .74, None), (5.2, .70, None), (4.4, .36, None)):
                q = drum_radius(u)+.012; tint(.8); m = ZINC if u != .30 else PAINT
                if u == .30: tint(.8, YELLOW)
                box(m, (q*math.cos(t), q*math.sin(t), u*L), (.05 if u == .30 else .03, .46, .40), t); tint(.55); near() and [box(IRON, ((q+.03)*math.cos(t+x*.17), (q+.03)*math.sin(t+x*.17), u*L+y*.16), (.03, .035, .035), t) for x in (-1, 0, 1) for y in (-1, 1)]
            tint(.7); [bar(RUST, V((r1*math.cos(t), r1*math.sin(t), u0*L)), V((r2*math.cos(t), r2*math.sin(t), u1*L)), .05, .05) for t in (.0, 1.57, 3.14, 4.71) for u0, r1, u1, r2 in ((.18, 1.0, .40, 1.17),)]


def roller():
    with placed(AXIS['X']): tint(.75); rev(BLACK, [(-.11, 0), (-.11, ROLLER), (.11, ROLLER), (.11, 0)], 20); tint(.8); rev(RUST, [(-.15, 0), (-.15, .07), (.15, .07), (.15, 0)], 12); near() and [box(IRON, (.12*math.cos(t), .12*math.sin(t), .115), (.03, .03, .02), t) for t in (0, 2.1, 4.2)]


def crank():
    """The lorry wheel the crew turn: tyre, axle, chain wheel and handle, about X."""
    with placed(AXIS['X']): wheel(.53, .20, RED); tint(.75); rev(ZINC, [(-.46, .04), (.10, .04), (.10, 0)], 10)
    with spot((SIDE-CRANK.x, 0, 0), 'X'): sprocket(.17)
    tint(.8); bar(RUST, (.13, 0, 0), (.13, 0, .40), .05, .06); tint(.9); tube(WOOD, [(.13, 0, .37), (.36, 0, .37)], .024, 8)
def gear():
    with placed(AXIS['X']): tint(.9); sprocket(.27, .05, RUST)
def hand_winch():
    with placed(AXIS['X']): tint(.85, None); handwheel(.33, 5); tint(.7); rev(ZINC, [(0, .028), (.35, .028)], 8)
    tint(.9); tube(WOOD, [(-.18, 0, .30), (.02, 0, .30)], .022, 8)


def mill():
    p = lambda x, y=0, z=0: TILT @ V((x, y, z))
    # Two girders on brick and concrete piers carry the drum.
    for y in (-.92, .42):
        tint(.9); ibeam(RUST, (-2.80, y, GZ), (2.55, y, GZ), .22, .15)
        for x in (-2.45, -1.15, .95, 2.30): pier(x, y, G0, GZ-.11, .40, .36, .07)
    tint(.8); [ibeam(RUST, (x, -.92, GZ), (x, .42, GZ), .16, .10) for x in (-2.60, -1.25, .95, 2.45)]
    # Rollers' forks, under the steel ring.
    for q in ROLL:
        w = TILT @ q; tint(.85); foot = V((w.x, w.y, GZ+.11)); [ibeam(RUST, foot+V((x, 0, 0)), (w.x+x, w.y, w.z-.02), .16, .06, .02) for x in (-.21, .21)]; tint(.7); box(IRON, foot+UP*.02, (.62, .30, .05)); bar(RUST, (w.x-.2, w.y, w.z-.42), (w.x+.2, w.y, w.z-.42), .12, .10)
        y = -.92 if w.y < 0 else .42; tint(.8); bar(RUST, (w.x, w.y, GZ+.14), (w.x, y, GZ+.12), .4, .06); bar(RUST, (w.x+.24, w.y, 1.72), (2.52, w.y, GZ+.12), .07, .07)
    # The lorry's gearbox at the low end.
    with placed(TILT):
        tint(.95); box(IRON, (-.27, 0, -.02), (.34, .84, .86)); tint(.9, '5f6a68'); box(PAINT, (-.27, 0, .02), (.24, .92, .60)); box(PAINT, (-.27, 0, .06), (.37, .62, .50)); tint(.75)
        with spot((-.12, 0, 0), 'X'): rev(IRON, [(0, .46), (.12, .40), (.12, 0)], 24); bolts(.09, .42, 10)
        for y in (-.3, 0, .3): small(IRON, (-.46, y, -.38), (-.46, y, .36), .03, .05)
        tint(.6); tube(ZINC, [(-.27, .20, .40), (-.27, .20, .54)], .05, 8)
    tint(.85); c = p(-.27); [bar(RUST, (c.x+x, y, GZ+.11), (c.x+x, y, 1.55), .12, .12) for x in (-.13, .15) for y in (-.62, .12)]; [bar(RUST, (c.x-.2, y, 1.55), (c.x+.24, y, 1.55), .16, .08) for y in (-.62, .12)]
    # Hand drive: its stand, and the chain up to the gearbox.
    tint(.8); pier(CRANK.x-.18, CRANK.y, G0, G0+.10, .42, .66); [bar(RUST, (CRANK.x-.24, CRANK.y+s*.28, G0+.1), (CRANK.x-.24, CRANK.y+s*.03, CRANK.z-.02), .07, .09) for s in (-1, 1)]; tint(.6); box(IRON, (CRANK.x-.24, CRANK.y, CRANK.z), (.12, .16, .16))
    hub = V((SIDE, A.y, p(-.46).z)); chain((SIDE, CRANK.y, CRANK.z), hub, .175, .275, (1, 0, 0)); tint(.7); bar(IRON, hub, hub+V((.30, 0, .06)), .09)
    if near(): tint(.85, RED); m = (V((SIDE, CRANK.y, CRANK.z))+hub)/2; bar(PAINT, m+V((.07, -.45, -.10)), m+V((.07, .40, .10)), .02, .44) # Half a chain guard.
def sacks(x, y, many=8):
    """Ground carbon bagged on a pallet, for hauling."""
    [(tint(.75+.06*(i % 3)), box(WOOD, (x-.42+i*.21, y, .115), (.15, .84, .03))) for i in range(5)]; [(tint(.7), box(WOOD, (x, y+k, .05), (1.0, .09, .10))) for k in (-.36, 0, .36)]; r = random.Random(6)
    for i, (u, v, w) in enumerate([(-.25, -.21, 0), (.25, -.21, 0), (-.25, .21, 0), (.25, .21, 0), (-.22, -.18, 1), (.24, .19, 1), (-.23, .2, 1), (.05, -.02, 2), (-.22, -.18, 1), (.24, .19, 1), (-.23, .2, 1)][:many]):
        with placed(Matrix.Translation(V((x+u, y+v, .14+.15*w))) @ R3(r.uniform(-.12, .12)+(math.pi/2 if w == 2 else 0), 4, 'Z')):
            c = lin(('a59a82', '8f8a78', '9c8f78')[i % 3], r.uniform(.8, 1.)); rows = [(0, .82, .7), (.045, 1., 1.), (.105, 1., 1.), (.15, .78, .95)]; k = [(math.cos(t), math.sin(t)) for t in (math.tau*q/12 for q in range(12))]; k = [(abs(a)**.45*(1 if a > 0 else -1), abs(b)**.45*(1 if b > 0 else -1)) for a, b in k]
            faces(CON, [(a*.24*q, b*.19*q, z) for z, q, _ in rows for a, b in k], [(j*12+q, j*12+(q+1) % 12, (j+1)*12+(q+1) % 12, (j+1)*12+q) for j in range(3) for q in range(12)]+[tuple(range(36, 48))], True, [[h*s for h in c] for _, _, s in rows for _ in k])
def lathe_ball(c, r): g.lathe(IRON, (c.x, c.y), [(c.z-r, .001), (c.z-r*.7, r*.71), (c.z, r), (c.z+r*.7, r*.71), (c.z+r, .001)], 8)


def pan_and_outlet():
    """The pan under the slots, the auger over the girder and the box at the west edge."""
    x0, x1, y0, y1, z = MILL_X-1.55, MILL_X+1.55, BELLY-1.25, BELLY+1.5, 2.30; top = [V((x0, y0, z)), V((x1, y0, z)), V((x1, y1, z)), V((x0, y1, z))]; low = [V((MILL_X+a*.42, 1+b*.32, 1.52)) for a, b in SQUARE]
    tint(.8); quad = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; faces(ZINC, low+top, quad); tint(.4); faces(BLACK, [q+V((0, 0, .012)) for q in low+top], [tuple(reversed(f)) for f in quad]); tint(.35); faces(BLACK, [q.lerp(t, .5) for q, t in zip(low, top)], [(0, 1, 2, 3)]); tint(.8)
    for i in range(4): bar(RUST, top[i], top[(i+1) % 4], .10, .10); bar(RUST, top[i], V((top[i].x, top[i].y, T)), .10); small(RUST, top[i].lerp(top[(i+1) % 4], .5), low[i].lerp(low[(i+1) % 4], .5), .06, .06)
    box(RUST, (MILL_X, 1, 1.46), (1.0, .80, .14)); a, b = V((MILL_X+.75, 1, 1.42)), V((-4.55, 1, 1.42)); tint(.95); tube(ZINC, [a, b], .20, 18); d = (b-a).normalized()
    for t in (.03, .5, .9): c = a+(b-a)*t; tint(.7); tube(RUST, [c-d*.04, c+d*.04], .27, 18)
    # The box: patched sheet over a steel frame, on a pier, with a hatch.
    x, y = -4.98, 1.; tint(.85); box(ZINC, (x, y, 1.42), (1.15, 1.30, 1.25)); tint(.75); box(RUST, (x, y, 2.07), (1.24, 1.38, .06)); [bar(RUST, (x+p*.58, y+q*.65, .78), (x+p*.58, y+q*.65, 2.06), .08) for p, q in SQUARE]; box(RUST, (x, y, .80), (1.24, 1.38, .08)); [pier(x, y+q*.42, T, .77, .9, .34) for q in (-1, 1)]
    if near(): tint(.7); box(RUST, (x, y-.665, 1.45), (.60, .03, .62)); tint(.5); [box(IRON, (x+p*.24, y-.69, 1.45+q*.25), (.05, .03, .05)) for p, q in SQUARE]; tint(.9); box(ZINC, (x-.05, y+.665, 1.55), (.44, .03, .40))
    with spot((x+.02, y+.30, 2.10)): tint(.7); rev(ZINC, [(0, .16), (.42, .16), (.42, .20), (.48, .20), (.48, 0)], 16)
    with spot((-5.52, 1, 1.2), '-X'): tint(.85); pipe_end(.16, .48, ZINC, .27)
    if not far(): heap(-5.9, -4.1, -.55, .28, lambda u, v: T+.16*max(0, 1-math.hypot((u+5.)/.85, (v+.1)/.4))-.02, 0)


def bunker():
    """The long coal bunker: bodies of two tipper lorries welded end to end on concrete, open at the north where the coal arrives."""
    x0, x1, y0, y1, z0, z1 = 2.62, 5.84, .35, 9.55, .48, 2.25; h = .09
    def wall(a, b, lo, hi): tint(rnd.uniform(.80, .98), BLUE); g.hexa(PAINT, [V((*q, z)) for z in (lo, hi) for q in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))])
    mid = (y0+y1)/2
    for a, b in ((y0, mid), (mid, y1)): wall((x0, a), (x0+h, b), z0, z1); wall((x1-h, a), (x1, b), z0, z1)
    wall((x0, y0), (x1, y0+h), z0, z1); wall((x0, y1-h), (4.05, y1), z0, z1); wall((4.05, y1-h), (x1, y1), z0, .72); tint(.7); box(RUST, ((x0+x1)/2, mid, z0), (x1-x0, y1-y0, .10)); k = 12 if near() else 6 if not far() else 0
    for i in range(k+1 if k else 0): y = y0+.06+(y1-y0-.12)*i/k; tint(.80, BLUE); [bar(PAINT, (x, y, z0), (x, y, z1), .12, .12) for x in (x0-.03, x1+.02)]
    for i in range(5 if k else 0): x = x0+.1+(x1-x0-.2)*i/4; tint(.8, BLUE); bar(PAINT, (x, y0-.03, z0), (x, y0-.03, z1), .12, .10)
    tint(.75); [bar(RUST, (x, y0, z1), (x, y1, z1), .16, .10) for x in (x0, x1)]; bar(RUST, (x0, y0, z1), (x1, y0, z1), .16, .10); bar(RUST, (x0, y1-.04, z1), (4.05, y1-.04, z1), .14, .10); bar(RUST, (4.05, y1-.04, .72), (4.05, y1-.04, z1), .10); bar(RUST, (x0-.05, mid, z0), (x0-.05, mid, z1), .10, .22)
    [pier(x, y, T, z0-.04, .55, .5) for x in (x0+.35, x1-.35) for y in (y0+.4, y0+3.2, y0+6., y1-.4)]
    tint(.75); g.hexa(ZINC, [V((4.15, 9.45, .68)), V((5.75, 9.45, .68)), V((5.75, 9.99, .78)), V((4.15, 9.99, .78)), V((4.15, 9.45, .71)), V((5.75, 9.45, .71)), V((5.75, 9.99, .81)), V((4.15, 9.99, .81))]); [bar(RUST, (x, 9.90, T), (x, 9.90, .76), .08) for x in (4.25, 5.65)]
    # Coal lies highest where the crew throw it to the auger's foot.
    top = lambda x, y: min(2.12+.25*math.exp(-((y-6.)/1.6)**2-((x-4.6)/1.)**2), .95+1.2*math.exp(-((y-5.6)/3.4)**2)+.45*math.exp(-((y-1.8)/1.5)**2))-(1.0*max(0, (y-8.)/1.5) if y > 8 else 0)
    for i in range(3): a = y0+h+(y1-y0-2*h)*i/3; heap(x0+h, x1-h, a, a+(y1-y0-2*h)/3, top, 80, .17, 20+i)
    # The hand wheel that turns the auger.
    c = LIFT[0].lerp(LIFT[1], .08); w = WINCH; tint(.8); tube(ZINC, [w+V((.02, 0, 0)), (c.x, w.y, w.z)], .045, 10); tint(.65); bar(RUST, (w.x+.30, w.y, T), (w.x+.30, w.y, w.z), .12, .16); box(IRON, (w.x+.30, w.y, w.z), (.18, .24, .22))


def lift():
    """The one long auger: five lengths of galvanised tube bolted together."""
    a, b = LIFT; d = (b-a).normalized(); tint(.92); tube(ZINC, [a, b], .27, 20); tint(.7); [tube(RUST, [a.lerp(b, t)-d*.06, a.lerp(b, t)+d*.06], .36, 20) for t in (.22, .41, .60, .79, .96)]
    tint(.85); tube(ZINC, [b-d*.10, b+d*.30, b+V((-.62, -.06, .28)), b+V((-.80, -.08, -.35))], .25, 18, .30)
    p = a.lerp(b, .50); foot = V((p.x+.05, p.y, 0)); tint(.75); [pole((2.42, p.y+s*.45, T), p+V((.05, s*.30, -.1)), .055) for s in (-1, 1)]; pole((2.42, p.y-.45, 2.2), (2.42, p.y+.45, 2.2), .04)
    for t, y in ((.72, 6.72), (.88, 6.72)): q = a.lerp(b, t); tint(.7); bar(RUST, q, (MILL_X+1.45, 8.2+(.0 if t < .8 else .3), q.z-.15), .09)


def tower():
    """The one tower: scaffold posts, sheeted below, a deck with the painted hopper over the drum's mouth, and a roof."""
    cx, cy, h = MILL_X, 8.20, 1.45; P = [V((cx+x*h, cy+y*h, 0)) for x, y in SQUARE]; deck = 7.0; roof = 10.55
    for i, p in enumerate(P): tint(.85); (tube if not far() else lambda m, q, r, n: bar(m, *q, r*1.9))(ZINC, [p+UP*T, p+UP*(roof-.02+(.38 if i > 1 else 0))], .085, 12); pier(p.x, p.y, T, T+.30, .62, .62); tint(.6); box(IRON, p+UP*(T+.31), (.34, .34, .04))
    for z in (.6, 2.4, 3.6, 5.3, deck-.12, 8.9, 10.3): tint(.8); [pole(P[i]+UP*z, P[(i+1) % 4]+UP*z, .055, ZINC, True) for i in range(4) if not (i == 0 and z in (8.9,))]
    for z0, z1 in ((.7, 2.3), (3.7, 5.2), (5.4, 6.8)): tint(.7); [pole(P[i]+UP*(z0 if i % 2 else z1), P[(i+1) % 4]+UP*(z1 if i % 2 else z0), .045, ZINC) for i in range(4)]
    # Sheets round its foot keep the rain off the ball store.
    cladding((cx-h-.10, cy-h, .45), (0, 0, 3.1), (0, 2*h, 0), .74, .5, .9, 11); cladding((cx-h, cy+h+.10, .45), (0, 0, 3.1), (2*h, 0, 0), .74, .4, .9, 12)
    # The deck, its rail and the ladder.
    e = h+.42; planks(cx-e, cx+e, cy-h-.05, cy+h+.30, deck, 'x', .24); tint(.7); [bar(RUST, (cx-e, y, deck-.08), (cx+e, y, deck-.08), .10, .12) for y in (cy-h, cy, cy+h)]
    k = [V((cx-e+.03, cy-h, deck)), V((cx-e+.03, cy, deck)), V((cx-e+.03, cy+h+.27, deck)), V((cx, cy+h+.27, deck)), V((cx+e-.03, cy+h+.27, deck)), V((cx+e-.03, cy+.55, deck))]
    for p in k: tint(.85, CRANE); bar(PAINT, p, p+UP*1.05, .055)
    for a, b in zip(k, k[1:]): tint(.85, CRANE); [bar(PAINT, a+UP*z, b+UP*z, .05) for z in (.52, 1.03)]
    rungs((cx-e-.10, cy-h+.10, 0), (cx-e-.10, cy-h+.54, 0), T, deck+1.0)
    # The hopper: a feed bin of painted sheet hung in the scaffold.
    c = V((cx, cy+.02, 0)); levels = [(.30, 8.05), (1.22, 9.25), (1.22, 10.05)]
    for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
        for i in range(4):
            (ax, ay), (bx, by) = SQUARE[i], SQUARE[(i+1) % 4]; tint(rnd.uniform(.82, 1.), GREEN); quad = [c+V((ax*r0, ay*r0, z0)), c+V((bx*r0, by*r0, z0)), c+V((bx*r1, by*r1, z1)), c+V((ax*r1, ay*r1, z1))]
            faces(PAINT, quad, [(0, 1, 2, 3)]); tint(.45); faces(BLACK, [q+(V((c.x, c.y, q.z))-q)*.02 for q in quad], [(3, 2, 1, 0)]); tint(.7); bar(RUST, quad[0], quad[3], .07); bar(RUST, quad[3], quad[2], .10, .09); far() or bar(RUST, quad[0].lerp(quad[1], .5), quad[3].lerp(quad[2], .5), .05)
    heap(c.x-1.16, c.x+1.16, c.y-1.16, c.y+1.16, lambda x, y: 9.70+.25*max(0, 1-math.hypot(x-c.x-.2, y-c.y)/1.1), 40, .13, 9)
    tint(.7); [bar(RUST, c+V((x*1.20, y*1.20, 9.28)), P[i]+UP*9.10, .10, .12) for i, (x, y) in enumerate(SQUARE)]
    # A slide gate, and the chute that bends into the drum's mouth.
    tint(.7); box(RUST, c+UP*8.0, (.80, .80, .14)); tint(.8, RED); box(PAINT, c+V((.62, 0, 8.0)), (.62, .36, .05)); tint(.95); mouth = MILL @ TILT @ V((L-.22, 0, .05))
    path = [c+UP*7.96, c+V((0, -.12, 7.62)), V((cx, cy-1.05, 7.36)), mouth+V((0, .30, .16)), mouth+V((0, -.12, -.12))]; tube(ZINC, path, .27, 20, .30); tint(.75); [tube(RUST, [V(path[i]).lerp(V(path[i+1]), t)-(V(path[i+1])-V(path[i])).normalized()*.05, V(path[i]).lerp(V(path[i+1]), t)+(V(path[i+1])-V(path[i])).normalized()*.05], .34, 20) for i, t in ((1, .55), (2, .6))]
    # The roof.
    cladding((cx-h-.30, cy-h-.35, roof+.02), (0, 2*h+.70, .46), (2*h+.60, 0, 0), .78, .30, 1., 6); tint(.75); [bar(RUST, (cx-h-.2, y, z), (cx+h+.2, y, z), .08, .09) for y, z in ((cy-h, roof), (cy, roof+.20), (cy+h, roof+.38))]


def store():
    """The bagged carbon under a lean-to along the south edge, the steel balls, and the crew's things."""
    x0, x1, y0, y1 = -5.75, 2.75, -9.72, -7.0; k = 4
    for i in range(k+1): x = x0+.15+(x1-x0-.3)*i/k; tint(.8); bar(WOOD, (x, y1, T), (x, y1, 3.45), .17); bar(WOOD, (x, y0+.1, T), (x, y0+.1, 2.65), .17); bar(WOOD, (x, y1+.22, 3.55), (x, y0-.12, 2.68), .11, .16); i < k and not far() and [bar(WOOD, (x, y1, 2.75), (x+.65, y1, 3.35), .09), bar(WOOD, (x+(x1-x0-.3)/k, y1, 2.75), (x+(x1-x0-.3)/k-.65, y1, 3.35), .09)]
    tint(.75); [bar(WOOD, (x0, y, z), (x1, y, z), .11, .15) for y, z in ((y1, 3.48), (y0+.1, 2.62))]; cladding((x0-.1, y1+.38, 3.70), (0, -3.22, -.98), (x1-x0+.2, 0, 0), .80, .45, .9, 15); cladding((x0+.05, y0+.06, .30), (0, 0, 2.2), (x1-x0-.1, 0, 0), .80, .6, .85, 16)
    for i, (x, y) in enumerate(((-4.95, -8.75), (-3.7, -8.8), (-2.4, -8.7), (-1.1, -8.8), (.2, -8.7), (1.5, -8.8), (-4.9, -7.6), (-3.65, -7.65), (.25, -7.6))):
        for tier in range(2 if i < 6 else 1):
            if far(): tint(.55, 'a59a82'); box(CON, (x, y, T+.33+.62*tier), (1., .85, .6))
            else:
                with placed(Matrix.Translation(V((x, y, T+.62*tier))) @ R3((-1)**i*.05*(1+tier), 4, 'Z')): sacks(0, 0, (7, 11, 5)[(i+tier) % 3])
    # New balls for the drum, in a box of old plate, and worn ones beside it.
    x, y = 4.55, -1.85; tint(.8); box(RUST, (x, y, .62), (2.5, 1.9, .70)); [bar(RUST, (x+a*1.25, y+b*.95, T), (x+a*1.25, y+b*.95, 1.05), .11) for a, b in SQUARE]; tint(.65); [bar(RUST, (x+a[0]*1.25, y+a[1]*.95, 1.0), (x+b[0]*1.25, y+b[1]*.95, 1.0), .10, .09) for a, b in zip(SQUARE, SQUARE[1:]+SQUARE[:1])]; tint(.35); box(BLACK, (x, y, .98), (2.36, 1.76, .02)); r = random.Random(4); tint(.75)
    for i in range(9 if not far() else 0):
        for j in range(7): (near() or (i+j) % 2) and lathe_ball(V((x-1.04+i*.26+r.uniform(-.02, .02), y-.78+j*.26, 1.05+r.uniform(0, .05))), .135)
    if not far():
        for a, b in ((3.05, -1.2), (2.75, -2.1), (3.0, -2.6)): lathe_ball(V((a, b, T+.13)), .135)
        for p, q in ((2.42, 2.6), (2.40, 3.1)): tint(.9); tube(WOOD, [(p-.32, q, T), (p+.02, q+.08, 1.55)], .024, 6); tint(.7); bar(RUST, (p-.36, q, T+.02), (p-.28, q, .55), .26, .02)
        with spot((-5.2, -1.6, T)): tint(.75); rev(ZINC, [(0, .13), (.32, .18), (.32, .165)], 14); tint(.4); rev(BLACK, [(.27, .17), (.28, 0)], 14)
        with placed(Matrix.Translation(V((-5.3, -3.6, T))) @ R3(1.5, 4, 'Z')): sacks(0, 0, 5)
    for x, y, hue, lid in ((5.45, -9.35, BLUE, True), (4.80, -9.40, RED, True), (5.50, -8.70, GREEN, False), (4.15, -9.45, RUST_RED, True), (4.85, -8.72, BLUE, True), (-5.55, 9.5, GREEN, True), (-4.9, 9.55, RED, True), (-5.6, 8.85, BLUE, True), (-5.55, 4.6, RUST_RED, True), (-5.6, 5.3, BLUE, False)): barrel(x, y, hue, T, lid)


def carbon_static():
    dirty = [(near_to(p, q), k) for p, q, k in (((-1.5, 1), 3.4, .9), ((-4.8, 0), 2., .8), ((4.2, 8.5), 2.6, .8), ((2.4, 4), 2.4, .9), ((3.6, -5), 2.6, .5), ((-1.5, -8), 4., .5), ((-1.5, 8), 2.6, .6))]
    slab(T, lambda x, y: max(k*d(x, y) for d, k in dirty)**.9)
    with placed(MILL): mill()
    pan_and_outlet(); bunker(); lift(); tower(); store()


# One drum on its line from south to north, gearbox first, mouth under the tower.
CARBON = [('Steel', None, Matrix.Identity(4), carbon_static), ('Mill', None, MILL, None), ('DrumTilt', 'Mill', TILT, None), ('CarbonDrum', 'DrumTilt', Matrix.Identity(4), mill_drum),
          ('CarbonRollerFront', 'DrumTilt', Matrix.Translation(ROLL[0]), roller), ('CarbonRollerBack', 'DrumTilt', Matrix.Translation(ROLL[1]), roller), ('CarbonGrinderCrank', 'Mill', Matrix.Translation(CRANK), crank),
          ('CarbonGearWheel', 'Mill', Matrix.Translation(V((SIDE, A.y, (TILT @ V((-.46, 0, 0))).z))), gear), ('CarbonLoaderCrank', None, Matrix.Translation(WINCH) @ Matrix.Scale(1.45, 4), hand_winch)]
CARBON_MARKS = {'Port_supply': (5, 10, .8), 'Port_carbon': (-6, 1, 1.2)}


# ================================================================== the Injection Lance
C = V((.42, .80, 0)); HALF = 1.22; AXLE = 1.2; WAY = .30           # the silo's middle, its frame, the lance's height, its rails
# Each part of the lance keeps the axes it was first drawn in. LINE: the lance runs down the west side and out of the south edge.
# TOWER: the silo stands in the north-east, let down into its frame. PUMP: the bellows in the south-east blow north, toward the pot.
SILO = V((2.2, 6.6, 0)); LK, TK, PK = 1.9, 2.2, 2.9                 # where the silo stands; how much each is enlarged
LINE = Matrix.Translation(V((-5, -10+3*LK, 1.2-LK*AXLE))) @ R3(math.pi/2, 4, 'Z') @ Matrix.Scale(LK, 4); FOOT = (T-1.2+LK*AXLE)/LK
GLAND = (SILO.y+10-3*LK)/LK; REST, TIP, TAIL = V((1.6, 0, AXLE)), -2.90, GLAND-.07    # where the lance's tail slides; the carriage; the lance's ends, the first inside the sleeve
TOWER = Matrix.Translation(V((SILO.x-TK*C.y, SILO.y+TK*C.x, -1.94))) @ R3(-math.pi/2, 4, 'Z') @ Matrix.Scale(TK, 4); G1 = (T+1.94)/TK
PUMP = Matrix.Translation(V((3.2-2.12*PK, -5.4, T*(1-PK)))) @ R3(math.pi/2, 4, 'Z') @ Matrix.Scale(PK, 4); BOX = PUMP @ V((1.64, -2.12, .93))
TANK, FAT = V((-2.3, 0, 2.72)), 1.28                               # the wagon's barrel: its line and radius, clear of the silo's west posts


def lance_static():
    dirty = [(near_to(p, q), k) for p, q, k in (((4.9, 1.2), 2.4, .85), ((2.2, 6.6), 3.2, .4), ((-5, -9), 3., .45), ((-5, -2), 3., .3), ((-5, 5), 3., .4), ((3, -5), 4., .2))]; slab(T, lambda x, y: max(k*d(x, y) for d, k in dirty), 5)
    with placed(LINE): lance_way()
    GRAIN[0] = 1.4
    with placed(TOWER): silo(); blast_pot()
    with placed(PUMP): pump_stand()
    air_tank(); GRAIN[0] = 1.; powder_feed(); lines(); spare_lances()
    for x in (-5.42, -4.18):
        with placed(Matrix.Translation(V((x-2.53, 10.05, 0)))): air_store()
    if not far():
        with placed(Matrix.Translation(V((1.15, 2.1, T))) @ R3(.1, 4, 'Z')): sacks(0, 0)
        with placed(Matrix.Translation(V((2.9, 1.7, T))) @ R3(-.15, 4, 'Z')): sacks(0, 0, 11)
        for x, y in ((5.35, -1.0),):
            with spot((x, y, T)): tint(.8); rev(ZINC, [(0, .11), (.28, .16), (.28, .145)], 14); tint(.4); rev(BLACK, [(.22, .15), (.23, 0)], 14)
        tint(.5); [g.torus(BLACK, (-3.3, .2), T+.05+.075*i, .42-.02*i, .05, 22, 6) for i in range(5)]
    for x, y, hue, lid in ((5.5, 9.5, BLUE, True), (5.52, 8.8, RED, True), (5.5, 8.1, GREEN, False), (5.5, 4.2, BLUE, True), (5.55, 4.9, RUST_RED, True), (.35, -9.5, GREEN, True), (.25, -8.8, RED, True), (5.55, -9.5, BLUE, True)): barrel(x, y, hue, T, lid)


def spare_lances():
    """Lances as long as a bus on a rack of old timber, between the working one and the bellows."""
    x0, x1, y0, y1 = -3.45, -.55, -9.55, -2.55
    for y in (y0+.7, (y0+y1)/2, y1-.7): tint(.85); [bar(WOOD, (x, y, T), (x, y, 1.75), .20) for x in (x0+.10, x1-.10)]; [bar(WOOD, (x0, y, z), (x1, y, z), .16, .20) for z in (.50, 1.28)]; far() or [bar(WOOD, (x0+.1, y+s*.12, .5), (x1-.1, y+s*.12, 1.28), .05, .10) for s in (1,)]
    rows = [(.60, 5), (1.38, 5), (1.80, 4)]; i = 0
    for z, n in rows:
        for k in range(n):
            i += 1; q = .205; x = (x0+x1)/2+(k-(n-1)/2)*.47; z1 = z+q; a, b = y0+.10*(i % 3), y1-.14*(i % 4); tint(.9); tube(ZINC, [(x, a, z1), (x, b, z1)], q, 14); i % 2 and (tint(.95, IVORY), tube(PAINT, [(x, a-.005, z1), (x, a+2.1, z1)], q+.035, 14)); far() or (tint(.7), tube(RUST, [(x, b-1.2, z1), (x, b-1.1, z1)], q+.03, 14))
            with spot((x, a-.012, z1), '-Y'): tint(.3); rev(BLACK, [(0, .16), (0, 0)], 12)


def air_tank():
    """A railway tank wagon's barrel on steel cradles, high enough for the powder line to pass under it."""
    c, R, y0, y1 = TANK, FAT, -1.55, 9.05
    with spot((c.x, 0, c.z), 'Y'):
        n = 5
        for i in range(n): a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; shell([(a, R), (b, R)], IVORY if i != 1 else RED, 40, .92, stain=.45, turn=i*.6)
        for e, s in ((y0, -1), (y1, 1)): col = [blend(lin(IVORY, .86), STAIN, t) for t in (.5, .12, .05, .12, .3)]; ring = [(e, R), (e+s*.22, R*.94), (e+s*.42, R*.74), (e+s*.54, R*.42), (e+s*.58, 0)]; rev(PAINT, ring if s > 0 else ring[::-1], 36, col if s > 0 else col[::-1])
        tint(.7); [hoop(y0+(y1-y0)*i/n, R, .11, .05, RUST, 40) for i in range(n+1)]
    for y in (-.45, 2.85, 7.95): # Cradles, clear of the footings of the silo's frame.
        tint(.75); [ibeam(RUST, (c.x+s*1.0, y, T+.2), (c.x+s*.86, y, c.z-R*.62), .24, .20, .03) for s in (-1, 1)]; [pier(c.x+s*1.0, y, T, T+.22, .5, .6) for s in (-1, 1)]; ibeam(RUST, (c.x-.95, y, 1.72 if y != 7.95 else .75), (c.x+.95, y, 1.72 if y != 7.95 else .75), .16, .14, .02) if y == 7.95 else bar(RUST, (c.x-.95, y, .62), (c.x+.95, y, .62), .12, .14)
        k = 8 if not far() else 3; q = [V((c.x+(R+.05)*math.sin(t), y, c.z-(R+.05)*math.cos(t))) for t in (math.radians(-62+124*i/k) for i in range(k+1))]; [bar(RUST, a, b, .34, .09) for a, b in zip(q, q[1:])]
    # The filling dome with its lid, a gauge and a safety valve on top; a ladder up the side.
    top = c.z+R
    with spot((c.x, 1.4, top-.10)): shell([(0, .46), (.42, .46)], IVORY, 24, .9); tint(.75); hoop(.42, .46, .10, .07, RUST, 24); rev(RUST, [(.44, .50), (.52, .42), (.56, 0)], 24); bolts(.50, .47, 10, .05)
    with spot((c.x, 5.6, top-.05)): tint(.8, RED); rev(PAINT, [(0, .14), (.20, .14), (.20, .20), (.28, .20), (.28, .10), (.62, .10), (.66, 0)], 14)
    gauge((c.x+.62, y0-.50, c.z+.35), '-Y', .20); tint(.8); rungs((c.x-R-.22, 1.2, 0), (c.x-R-.22, 1.64, 0), T, top+.55); far() or [bar(RUST, (c.x-R-.22, y, top-.55), (c.x-R*.72, y, top-.55), .05) for y in (1.2, 1.64)]


def lines():
    """Four joints, all short but one: the blast to the pot, the bellows to the barrel, the north edge's air, and the powder to the lance."""
    c = TANK; pot = SILO; r = .84*TK; z = 3.42
    # From the wind box into the pot, with a stop valve.
    x = 2.75; tint(.9); tube(ZINC, [(x, BOX.y, BOX.z+.5), (x, BOX.y, z), (x, pot.y-math.sqrt(r*r-(x-pot.x)**2)+.10, z)], .27, 18, .5); tint(.7); [tube(RUST, [(x, y, z), (x, y+.12, z)], .37, 18) for y in (.55, 2.0, 2.65, pot.y-r-.02)]; tint(.85, RED); tube(PAINT, [(x, 2.12, z), (x, 2.65, z)], .33, 18); tube(IRON, [(x, 2.38, z+.2), (x, 2.38, z+.62)], .05, 8)
    with spot((x, 2.38, z+.62)): tint(.85, RED); handwheel(.36, 5, PAINT, .03)
    # From the wind box into the barrel.
    tint(.9); tube(ZINC, [(BOX.x-.62*PK, BOX.y, BOX.z), (c.x+FAT-.12, BOX.y, BOX.z)], .24, 18); tint(.7); [tube(RUST, [(q, BOX.y, BOX.z), (q+.12, BOX.y, BOX.z)], .35, 18) for q in (BOX.x-.64*PK-.10, c.x+FAT-.02)]
    # The north edge's air rises into the barrel's end.
    with spot((-1, 9.55, 1.05), 'Y'): tint(.85); pipe_end(.16, .45, ZINC, .27)
    tint(.88); tube(ZINC, [(-1, 9.6, 1.05), (-1.12, 8.72, 1.05), (c.x, 8.72, 1.05), (c.x, 8.72, c.z-FAT+.1)], .16, 16, .3); tint(.7); tube(RUST, [(c.x, 8.72, 1.34), (c.x, 8.72, 1.44)], .26, 16)
    # Powder: down from the pot, under the barrel, into the lance's tail.
    low = (TOWER @ (C+UP*1.74)).z; tint(.60); tube(BLACK, [(pot.x, pot.y, low+.05), (pot.x, pot.y, 1.2), (pot.x-1.2, pot.y, 1.2)], .24, 18, .45); tint(.92); tube(ZINC, [(pot.x-1.1, pot.y, 1.2), (-5+.2*LK, pot.y, 1.2)], .21, 18); tint(.7); [tube(RUST, [(q-.06, pot.y, 1.2), (q+.06, pot.y, 1.2)], .31, 18) for q in (pot.x-1.15, -.9, -2.9, -4.50)]
    for q in (.35, -2.35): pier(q, pot.y, T, .78, .42, .42); tint(.7); bar(RUST, (q, pot.y, .78), (q, pot.y, 1.02), .34, .12)
    # The bottles' header into the barrel, for when nobody pumps.
    tint(.8); tube(ZINC, [(-4.18, 8.4, 1.86), (-4.18, 8.4, 2.75), (c.x-FAT+.1, 8.4, 2.75)], .06, 10, .2)


def silo():
    P = [C+V((x*HALF, y*HALF, 0)) for x, y in SQUARE]; top = 4.45
    for p in P: tint(.95, CRANE); ibeam(PAINT, p+UP*(G1+.16), p+UP*top, .20, .18, .024); pier(p.x, p.y, G1, G1+.17, .46, .46, .06); tint(.8); box(RUST, p+UP*(G1+.18), (.34, .34, .03)); near() and [box(IRON, p+V((x*.13, y*.13, G1+.21)), (.035, .035, .04)) for x, y in SQUARE]
    for z in (2.02, 3.62):
        for i in range(4): tint(.95, CRANE if z > 3 else RED); ibeam(PAINT, P[i]+UP*z, P[(i+1) % 4]+UP*z, .17, .11, .02)
    tint(.8); [bar(RUST, P[i]+UP*z0, P[j]+UP*z1, .07, .05) for i, j, z0, z1 in ((2, 1, 2.1, 3.5), (0, 3, 2.1, 3.5), (3, 2, G1+.3, 1.95))]
    # The silo: a cone, a dented shell with a welded patch, and a roof with a hatch.
    R, z0, z1 = 1.17, 4.42, 5.74
    with spot(C):
        shell([(3.66, .20), (z0, R)], IVORY, 40, .92, stain=.7)
        for a, b in ((z0, (z0+z1)/2), ((z0+z1)/2, z1)): shell([(a, R), (b, R)], IVORY, 44, .98, turn=a, stain=.5)
        tint(.85); [hoop(z, R, .07, .035, RUST, 44) for z in (z0, (z0+z1)/2, z1)]; tint(.85); rev(ZINC, [(z1, R+.05), (z1+.05, R+.05), (z1+.20, .26), (z1+.20, 0)], 40); tint(.8); rev(RUST, [(z1+.18, .20), (z1+.32, .20), (z1+.32, .25), (z1+.36, .25), (z1+.37, 0)], 20)
        for t in range(0, 360, 45): near() and bar(ZINC, V((R*math.cos(math.radians(t)), R*math.sin(math.radians(t)), z1+.055)), V((.26*math.cos(math.radians(t)), .26*math.sin(math.radians(t)), z1+.205)), .03, .03)
        patch = lambda t, z, w, h, m: (tint(.85), box(m, ((R-.012)*math.cos(t), (R-.012)*math.sin(t), z), (.10, w, h), t), tint(.5), near() and [box(IRON, ((R+.042)*math.cos(t)-y*w*.42*math.sin(t), (R+.042)*math.sin(t)+y*w*.42*math.cos(t), z+k*h*.42), (.02, .03, .03), t) for y in (-1, 0, 1) for k in (-1, 1)])
        far() or (patch(-1.35, 5.02, .58, .54, ZINC), patch(-2.55, 4.80, .40, .36, RUST), patch(.35, 5.2, .46, .40, ZINC))
        # Brackets that hold it on the frame, a level tube and lifting eyes.
        for x, y in SQUARE: t = math.atan2(y, x); q = V((R*math.cos(t), R*math.sin(t), 0)); tint(.85); bar(RUST, q*.62+UP*4.10, V((x*HALF, y*HALF, 4.40)), .14, .16); bar(RUST, q*1.0+UP*4.62, V((x*HALF, y*HALF, 4.40)), .12, .10); near() and box(IRON, q*.97+UP*(z1+.12), (.05, .16, .16), t)
        t = -1.95; q = V((math.cos(t), math.sin(t), 0)); tint(.8); near() and (tube(ZINC, [q*(R-.02)+UP*4.55, q*(R+.09)+UP*4.55, q*(R+.09)+UP*5.55, q*(R-.02)+UP*5.55], .018, 6, .04))
    # Cladding that keeps the weather off the pot, walkway, rail and ladder.
    x, y = C.x-HALF-.10, C.y+HALF+.10; cladding((x, C.y-HALF+.05, 2.12), (0, 0, 1.42), (0, 2*HALF-.1, 0), .62, .62, .95, 11); cladding((C.x-HALF+.05, y, 2.12), (0, 0, 1.42), (2*HALF-.1, 0, 0), .62, .35, .95, 4)
    fx0, fx1, fy0, fy1, fz = C.x-HALF-.12, C.x+HALF+.46, C.y-HALF-.74, C.y-HALF-.06, 3.74; planks(fx0, fx1, fy0, fy1, fz+.02, 'x', .11)
    for x in (C.x-HALF, C.x, C.x+HALF, fx1-.05): tint(.9, CRANE); bar(PAINT, (x, fy0, fz-.06), (x, fy1+.06, fz-.06), .07, .10); x < C.x+HALF+.1 and x != C.x and bar(RUST, (x, fy0+.05, fz-.10), (x, fy1+.02, 3.10), .05, .06)
    rail([(fx0+.03, fy1, fz+.04), (fx0+.03, fy0+.03, fz+.04), (C.x, fy0+.03, fz+.04), (C.x+HALF, fy0+.03, fz+.04)]); rail([(fx1-.03, fy0+.03, fz+.04), (fx1-.03, fy1, fz+.04)]); tint(.8); rungs((C.x+HALF+.06, fy0-.05, 0), (C.x+HALF+.42, fy0-.05, 0), (TANK.z+FAT-.02+1.94)/TK, fz+.5)


def blast_pot():
    r, z0, z1 = .84, 2.16, 2.98
    with spot(C):
        shell([(z0, r), (z1, r)], BLUE, 36, .95, stain=.45); c = lin(BLUE, .92); rev(PAINT, [(z0-.34, .16), (z0-.20, r*.62), (z0-.06, r*.93), (z0, r)], 32, [blend(c, STAIN, .4), c, c, blend(c, STAIN, .4)]); rev(PAINT, [(z1, r), (z1+.09, r*.92), (z1+.20, r*.60), (z1+.25, .18)], 32, [blend(c, STAIN, .4), c, c, c])
        tint(.75); [hoop(z, r, .09, .05, RUST, 36) for z in (z0+.02, z1-.02)]; bolts(z1+.035, r+.02, 20, .04)
        # The red valve between silo and pot, and the outlet under it.
        tint(.85, RED); rev(PAINT, [(z1+.22, .17), (z1+.22, .26), (z1+.28, .26), (z1+.28, .19), (z1+.44, .19), (z1+.44, .27), (z1+.50, .27), (3.72, .21)], 20); tint(.65); rev(IRON, [(z0-.44, .10), (z0-.34, .16)], 12); tube(IRON, [(0, -.12, z1+.36), (0, -.52, z1+.36)], .035, 8)
        for t in (math.pi/4+math.pi/2*i for i in range(4)): q = V((math.cos(t), math.sin(t), 0)); tint(.8); bar(RUST, q*(r+.02)+UP*(z0+.45), q*(r+.02)+UP*2.05, .10, .10); bar(RUST, q*(r-.02)+UP*2.06, V((q.x/abs(q.x)*HALF, q.y/abs(q.y)*HALF, 2.06)), .10, .10)
    with spot(C+V((0, -.52, z1+.36)), '-Y'): tint(.85); handwheel(.20, 4)
    gauge(C+V((-.30, -r*.93-.03, 2.72)), '-Y', .10); gauge(C+V((.12, -r-.03, 2.80)), '-Y', .07)


def lance_way():
    """Rails, the block with its sleeve in the west edge, and the hose from the pot."""
    end = GLAND-.10
    for y in (-WAY, WAY): tint(.9); ibeam(RUST, (-2.42, y, .78), (end, y, .78), .16, .11); tint(.8); bar(ZINC, (-2.40, y, .875), (end-.02, y, .875), .05, .03)
    for x in (-2.2, -.9, .45, 1.8, 3.15, 4.5, end-.12): pier(x, 0, FOOT, .70, .26, .92, 0, .78)
    [bar(RUST, (x, -WAY, .78), (x, WAY, .78), .08, .08) for x in (-1.6, 2.5, 3.8, end-.02)]
    for x in (3.3, 4.7): # Rests that carry the long tail.
        tint(.8, CRANE); [bar(PAINT, (x, s*WAY, .87), (x, s*.13, 1.10), .09, .07) for s in (-1, 1)]; tint(.7); tube(IRON, [(x, -.17, 1.055), (x, .17, 1.055)], .032, 10)
    tint(.72); x0, x1 = -2.86, -2.36; h = .52
    # The block is poured round the sleeve: four pieces leave the bore open.
    box(CON, ((x0+x1)/2, 0, (FOOT+AXLE-.20)/2), (x1-x0, 2*h, AXLE-.20-FOOT)); box(CON, ((x0+x1)/2, 0, (AXLE+.20+1.92)/2), (x1-x0, 2*h, 1.92-AXLE-.20)); [box(CON, ((x0+x1)/2, s*(.20+h)/2, AXLE), (x1-x0, h-.20, .40)) for s in (-1, 1)]
    tint(.7); [bar(RUST, (x0-.012, y, FOOT+.05), (x0-.012, y, 1.80), .03, .10) for y in (-.42, .42)]; bar(RUST, ((x0+x1)/2, -h-.004, 1.55), ((x0+x1)/2, h+.004, 1.55), .16, .05) if not far() else None
    with spot((-2.22, 0, AXLE), '-X'): # The sleeve: its flange ends exactly at the plot's edge.
        tint(.75); rev(RUST, [(0, .165), (0, .30), (.10, .30), (.10, .215), (.64, .215), (.64, .36), (.72, .36), (.72, .36), (.78, .30), (.78, .165)], 28); tint(.4); rev(BLACK, [(.78, .165), (.0, .165)], 24); tint(.55); bolts(.735, .325, 10, .035); [box(IRON, (.255*math.cos(t), .255*math.sin(t), -.012), (.035, .035, .03), t) for t in (math.tau*i/8 for i in range(8) if near())]
    # The fixed gland the lance's tail slides in, fed by the powder line.
    e = GLAND; tint(.8, RED); box(PAINT, (e, 0, 1.16), (.30, .44, .52)); tint(.65); [box(RUST, (e, 0, z), (.36, .50, .04)) for z in (.90, 1.43)]
    with spot((e-.15, 0, AXLE), '-X'): tint(.7); rev(RUST, [(0, .16), (.09, .16), (.09, .09)], 18); bolts(.09, .13, 6, .025)


def carriage():
    """The carriage, its steering wheel and the lance, about the carriage's middle."""
    x = -REST.x; tint(.92, RED); box(PAINT, (0, 0, .02), (.92, .52, .46)); tint(.7); box(RUST, (0, 0, -.22), (1.02, .58, .06)); box(RUST, (0, 0, .27), (.98, .56, .04))
    for s in (-.36, 0, .36): tint(.85, RED); far() or box(PAINT, (s, 0, .02), (.07, .57, .42))
    for u in (-.36, .36):
        for s in (-1, 1):
            with spot((u, s*WAY, -.245), 'Y'): tint(.7); rev(IRON, [(-.05, 0), (-.05, .085), (.05, .085), (.05, 0)], 16)
    if near(): tint(.6); [box(IRON, (u*.40, s*.265, w*.17+.02), (.04, .03, .04)) for u in (-1, 0, 1) for w in (-1, 1) for s in (-1, 1)]; [bar(ZINC, (u, -.18, .30), (u, .18, .30), .04, .03) for u in (-.3, -.15, .15, .3)]
    with placed(Matrix.Translation(V((x, 0, 0)))):
        with placed(AXIS['X']):
            tint(.95); rev(ZINC, [(TIP, .115), (TAIL, .115)], 20); c = lin(IVORY, .92); z = [(-2.20, .115), (-2.18, .165), (-1.60, .172), (-1.05, .166), (-.98, .115)]; rev(PAINT, z, 22, [blend(c, STAIN, t) for t in (.6, .25, .05, .12, .5)])
            tint(.35); rev(BLACK, [(TIP, 0), (TIP, .115)], 16); tint(.7); [rev(RUST, [(u, .11), (u, .165), (u+.06, .165), (u+.06, .11)], 20) for u in (-.72, -.20, 2.5, 4.0, 5.3)]
def steering():
    with placed(AXIS['Y']): tint(.8); handwheel(.33, 3, IRON, .026); tint(.7); rev(ZINC, [(0, .035), (.22, .035)], 10)


def powder_feed():
    """From the inlet into a patched box, and up the auger into the silo's roof."""
    x0, x1, y0, y1, z0, z1 = 3.95, 5.66, .15, 2.05, .30, 2.15; tint(.85); box(ZINC, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0)); tint(.75)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): bar(RUST, (x, y, T), (x, y, z1+.02), .11)
    [bar(RUST, a, b, .11) for z in (z0+.04, z1) for a, b in (((x0, y0, z), (x1, y0, z)), ((x1, y0, z), (x1, y1, z)), ((x1, y1, z), (x0, y1, z)), ((x0, y1, z), (x0, y0, z)))]; tint(.8); box(RUST, ((x0+x1)/2, (y0+y1)/2, z1+.04), (x1-x0+.10, y1-y0+.10, .05))
    if near(): tint(.95); box(ZINC, (x0-.02, .75, 1.25), (.03, .80, .75)); tint(.75); box(RUST, (x0-.02, 1.62, 1.0), (.03, .55, .60)); tint(.5); [box(IRON, (x0-.05, .75+a*.33, 1.25+b*.30), (.04, .05, .05)) for a, b in SQUARE]
    with spot((5.62, 1, 1.2), 'X'): tint(.85); pipe_end(.16, .38, ZINC, .27)
    a, b = V((4.55, 1.45, 2.0)), V((3.92, 4.02, 11.02)); d = (b-a).normalized(); tint(.92); tube(ZINC, [a, b], .27, 20); tint(.7); [tube(RUST, [a.lerp(b, t)-d*.06, a.lerp(b, t)+d*.06], .36, 20) for t in (.04, .24, .44, .64, .84, .965)]
    tint(.88); tube(ZINC, [b-d*.10, b+V((-.03, .10, .34)), b+V((-.62, .95, .30)), b+V((-.80, 1.20, -.25))], .24, 18, .3); tint(.7)
    for t in (.36, .56): m = a.lerp(b, t); bar(RUST, m, (4.4, SILO.y-TK*HALF, m.z+.05), .12)
    # Turned by hand from below: a wheel on a bevel box.
    m = a.lerp(b, .055); tint(.65); box(IRON, m, (.62, .62, .46)); w = V((3.62, m.y, 1.45)); tube(ZINC, [m, (w.x+.12, w.y, m.z), w+V((.12, 0, 0)), w], .04, 8, .1)
    with spot(w, '-X'): tint(.85, RED); handwheel(.42, 5, PAINT, .03)
    tint(.7); bar(RUST, (w.x+.20, w.y, T), (w.x+.20, w.y, w.z), .10, .12)


def air_store():
    """A rack of gas cylinders and the header they share."""
    x0, x1, y0 = 2.36, 2.70, -2.62; tint(.8); planks(2.14, 2.92, -2.82, -.42, T+.03, 'y', .20, .06); hues = [GREEN, RUST_RED, BLUE, IVORY, RUST_RED, GREEN, BLUE, RUST_RED, IVORY, BLUE, GREEN]; r = random.Random(2)
    for i, hue in enumerate(hues): j = i if i < 6 else i-6; cylinder(x1 if i < 6 else x0, y0+(0 if i < 6 else .19)+j*.375, hue, T+.06, 1.42+r.uniform(-.10, .06), .13)
    tint(.8); [pole((x, y, T), (x, y, 1.42), .026) for x in (2.18, 2.90) for y in (-2.84, -.44)]; far() or [pole((x, -2.84, z), (x, -.44, z), .022) for x in (2.18, 2.90) for z in (.62, 1.14)]
    hx, hz = 2.53, 1.86; tint(.85); tube(ZINC, [(hx, -2.72, hz), (hx, -.35, hz)], .045, 12); [pole((hx, y, 1.42), (hx, y, hz-.02), .02) for y in (-2.60, -.62)]
    for i in range(11 if near() else 0): j = i if i < 6 else i-6; x = x1 if i < 6 else x0; y = y0+(0 if i < 6 else .19)+j*.375; tint(.5 if i % 3 else .8); tube(BLACK if i % 3 else RUST, [(x, y, 1.62), (x, y+.05, 1.74), (hx, y+.06, hz)], .016, 6, .05)


# ------------------------------------------------------------------ the air pump: two grade 1 Compressors
HINGE = [V((1.28, y, .98)) for y in (-2.54, -1.70)]; PIVOT = V((-.985, -2.12, 1.98)); ARM = .42       # the hinges, the beam
WIDE, LONG = 1.24, 1.95; LEAN = math.radians(14.5)                                                    # the boards at mid stroke
LEAF = [(0, .075), (.30, .165), (.63, .275), (.72, .291), (.83, .286), (.94, .241), (1.02, .173), (1.065, .085), (1.078, .02)]
FLY = V((-1.275, PIVOT.y+ARM, 1.02)); THROW = .19                                                       # the flywheel and its crank pin
def leaf(size=1., thin=0.): return [V((-x*LONG*(size if x > .2 else 1), s*y*WIDE*size-thin*s, 0)) for s, row in ((-1, LEAF), (1, LEAF[::-1])) for x, y in row]
def board(m, z0, z1, size=1.):
    p = leaf(size); n = len(p); pts = [q+UP*z for z in (z0, z1) for q in p]; faces(m, pts, [tuple(reversed(range(n))), tuple(range(n, 2*n))]); area = sum(p[i].x*p[(i+1) % n].y-p[(i+1) % n].x*p[i].y for i in range(n))
    faces(m, pts, [(i, (i+1) % n, n+(i+1) % n, n+i) if area > 0 else (i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)])
def iron_leaf(z, side):
    """One board: painted plate in a riveted iron rim, with two stiffeners along it."""
    tint(.95, YELLOW); board(PAINT, z-.018, z+.018); p = leaf(.985); tint(.75); n = len(p)
    for i in range(n): far() or bar(IRON, p[i]+UP*(z+side*.018), p[(i+1) % n]+UP*(z+side*.018), .055, .028)
    if near(): tint(.55); [box(IRON, p[i].lerp(p[(i+1) % n], t)+UP*(z+side*.036), (.028, .028, .016)) for i in range(n) for t in ((.25, .75) if (p[i]-p[(i+1) % n]).length > .3 else (.5,))]
    tint(.8); [bar(RUST, (-.12, s*.04, z+side*.032), (-1.80, s*.17, z+side*.032), .05, .035) for s in (-1, 1)]
def top_leaf():
    """The board that moves, about its hinge, with the handle the rod pulls."""
    iron_leaf(.02, 1); tint(.8); bar(RUST, (-1.62, 0, .06), (-2.38, 0, .06), .10, .06); tint(.65); box(IRON, (-1.95, 0, .05), (.16, .20, .06)); tube(IRON, [(-2.34, -.08, .06), (-2.34, .08, .06)], .035, 10); tint(.75); tube(RUST, [(0, -.12, 0), (0, .12, 0)], .05, 12)
    if not far(): tint(.4); box(HIDE, (-1.42, 0, .043), (.24, .22, .012)); tint(.7); box(IRON, (-1.30, 0, .052), (.03, .24, .02)) # The flap over its air hole.
def pleats():
    """Leather for a board at LEAN; the game stretches it as the board moves."""
    folds = 5 if near() else 4 if not far() else 2; n = len(leaf()); hue = lin('a99f88'); rows = []
    for k in range(2*folds+1): rows.append((k/(2*folds), 1.02 if k % 2 else .90, 1. if k % 2 else .34))
    pts, cols = [], []
    for f, size, shade in rows:
        for q in leaf(size): pts.append(q+UP*(-q.x*math.tan(LEAN)*f+.004+.0*f)); cols.append([c*shade for c in hue])
    p = leaf(); area = sum(p[i].x*p[(i+1) % n].y-p[(i+1) % n].x*p[i].y for i in range(n)); fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rows)-1) for i in range(n) if i != n-1]
    # Lengths along the edge and up the folds, so that the grain is even.
    run = [0.]; [run.append(run[-1]+(p[i+1]-p[i]).length) for i in range(n-1)]; faces(HIDE, pts, fs if area > 0 else [tuple(reversed(f)) for f in fs], False, cols, [(run[i]*.4, j*.09*.4) for j in range(len(rows)) for i in range(n)])


def pump_stand():
    # The lower boards lie on a frame of old channel iron.
    for h in HINGE:
        with spot(h-UP*.03): iron_leaf(-.02, -1)
        for y in (-.17, .17): tint(.85); ibeam(RUST, (1.60, h.y+y, .80), (-1.02, h.y+y, .80), .13, .08, .016)
        tint(.75); box(IRON, h+V((.02, 0, -.02)), (.16, .30, .20)); tint(.7); tube(ZINC, [h+V((.05, 0, -.04)), h+V((.24, 0, -.04))], .085, 14)
    for x in (1.36, .05, -.92): tint(.8); ibeam(RUST, (x, -2.86, .68), (x, -1.38, .68), .12, .09, .018); [pier(x, y, T, .62, .26, .26) for y in (-2.72, -1.52)]
    # The wind box, with a valve dome over each nozzle, joined to the header and to the pot.
    tint(.85, RED); box(PAINT, (1.64, -2.12, .93), (.30, 1.28, .46)); tint(.7); [box(RUST, (1.64, -2.12, z), (.36, 1.34, .035)) for z in (.70, 1.16)]
    for h in HINGE:
        with spot((1.64, h.y, 1.17)): tint(.8); rev(IRON, [(0, .13), (.07, .13), (.13, .09), (.16, 0)], 18); bolts(.01, .15, 6, .025)
    gauge((1.80, -2.30, .98), 'X', .07)
    # The beam's stand, the flywheel's, and their feet.
    tint(.85); [bar(RUST, (PIVOT.x+s*.10, PIVOT.y+t*.22, T), (PIVOT.x+s*.10, PIVOT.y+t*.03, PIVOT.z), .07, .06) for s in (-1, 1) for t in (-1, 1)]; box(RUST, (PIVOT.x, PIVOT.y, T+.02), (.40, .62, .04)); [bar(RUST, (PIVOT.x-.10, PIVOT.y+t*.13, 1.05), (PIVOT.x+.10, PIVOT.y+t*.13, 1.05), .05) for t in (-1, 1)]; tint(.65); tube(IRON, [PIVOT-V((.17, 0, 0)), PIVOT+V((.17, 0, 0))], .045, 12)
    x = FLY.x-.17; tint(.8); [bar(RUST, (x, FLY.y+t*.24, T+.12), (x, FLY.y+t*.03, FLY.z), .06, .07) for t in (-1, 1)]; pier(x, FLY.y, T, T+.14, .22, .66); tint(.65); box(IRON, (x, FLY.y, FLY.z), (.10, .14, .14))
def beam():
    """The rocking beam, about its pivot; an old leaf spring stiffens it."""
    e = ARM+.10; tint(.95, CRANE); bar(PAINT, (0, -e, 0), (0, e, 0), .10, .13); tint(.75); [bar(RUST, (0, -k, .08+.02*i), (0, k, .08+.02*i), .08, .018) for i, k in enumerate((.42, .30, .18)) if not far()]; tint(.65); box(IRON, (0, 0, 0), (.16, .16, .20)); [tube(IRON, [(-.10, s*ARM, 0), (.10, s*ARM, 0)], .035, 10) for s in (-1, 1)]
def pull_rod(length):
    """Hangs from the beam to a board's handle, drawn from its lower end."""
    def draw(): tint(.8); bar(ZINC, (0, 0, .03), (0, 0, length-.03), .045, .03); tint(.65); [box(IRON, (0, 0, z), (.07, .09, .09)) for z in (0, length)]
    return draw
def flywheel():
    """A lorry wheel about X, with the crank pin on the side of the beam."""
    with placed(AXIS['X']): wheel(.44, .18, BLUE); tint(.75); rev(ZINC, [(-.24, .04), (.12, .04), (.12, 0)], 10)
    tint(.7); bar(RUST, (.12, 0, -.05), (.12, 0, THROW+.05), .07, .045); tube(IRON, [(.11, 0, THROW), (.25, 0, THROW)], .03, 10)
END = [h+V((-2.34*math.cos(LEAN), 0, 2.34*math.sin(LEAN)+.06)) for h in HINGE]; ROD = PIVOT.z-END[0].z   # handles at mid stroke
CRANK_ROD = math.hypot(PIVOT.z-FLY.z, THROW)


RUST_RED = '7e4a3e'
LANCE = [('Steel', None, Matrix.Identity(4), lance_static), ('Pump', None, PUMP, None), ('Line', None, LINE, None), *[(n+k, 'Pump', Matrix.Translation(h) @ m, f) for k, h in zip('AB', HINGE) for n, m, f in (('BellowsBoard', R3(LEAN, 4, 'Y'), top_leaf), ('BellowsLeather', Matrix.Identity(4), pleats))],
         ('BellowsBeam', 'Pump', Matrix.Translation(PIVOT), beam), *[('BellowsRod'+k, 'Pump', Matrix.Translation(V((PIVOT.x, e.y, e.z))), pull_rod(ROD)) for k, e in zip('AB', END)],
         ('BellowsFlywheel', 'Pump', Matrix.Translation(FLY), flywheel), ('BellowsCrankRod', 'Pump', Matrix.Translation(FLY+V((.20, 0, THROW))), pull_rod(PIVOT.z-FLY.z)), ('LanceCarriage', 'Line', Matrix.Translation(REST), carriage), ('LanceWheel', 'LanceCarriage', Matrix.Translation(V((0, -.48, .06))), steering)]
LANCE_MARKS = {'Port_lance_out': (-5, -10, 1.2), 'Port_air_in': (-1, 10, 1.05), 'Port_carbon_in': (6, 1, 1.2)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--only', default='')
    q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'; materials(pictures)
    for name, parts, marks in (('carbon_source_drum', CARBON, CARBON_MARKS), ('injection_lance_silo', LANCE, LANCE_MARKS)):
        if q.only in name: export(parts, marks, (Path(q.output)/(name+'.glb')).resolve(), pictures, (6., 10.))
