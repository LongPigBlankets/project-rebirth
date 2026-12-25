"""The grade 1 Large Exhaust Chimney on its 10 x 10 m plot: a plain brick and steel chimney, 40 m tall, on a wide reinforced base.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/exhaust_brick_chimney_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/exhaust_brick_chimney-v1.png. The owner, 24 and 25 Dec 2026: "Exhaust g1 should be a simple
metal and brick chimney with a reinforced wide base", "it should be 40m tall", "The brick support rings
should only go up 3 rings"; the mockup showed 23 m, so the steel stack is longer and the brickwork is as drawn. Nothing moves: the height of the hot chimney draws the smoke. Three smoke pipes (3.2 m up, 1.84 m wide)
enter the base beside the middle of their walls and all turn the smoke the same way round, so that it drops its soot. The south one
meets Ventilation; the north and east ones are blanked off until furnaces and the chamber send their smoke here. The stack's bore, 2.6 m
at the mouth, carries all three. Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T = .15; EDGE = 5.; SMOKE, SIDE, PIPE = 3.2, 2., .92; DOOR = -2.4
FOOT, HEAD, BEAM = 4.0, 3.6, 5.6                 # half widths of the battered base, and where its ring beam lies
STEPS, STEP, ROOF = 5, .42, 5.95                   # brick steps from the ring beam in to the shaft
SHAFT, R0, R1, SEAT = ROOF+STEPS*STEP, 2.50, 2.28, 13.2    # the round brick shaft, three rings high
FEET, MOUTH, S0, S1 = SEAT+.30, 40.0, 1.90, 1.40   # the steel stack
LENGTHS = ('zinc', 'ivory', 'zinc', 'ivory', 'zinc', 'ivory', 'zinc', 'soot')
half = lambda z: FOOT+(HEAD-FOOT)*(z-T)/(BEAM-T)
round_ = lambda z: R0+(R1-R0)*(z-SHAFT)/(SEAT-SHAFT)
stack = lambda z: S0+(S1-S0)*(z-FEET)/(MOUTH-FEET)
def turn(k): return placed(Matrix.Rotation(math.pi/2*k, 4, 'Z'))   # 0 is the south wall, 1 east, 2 north, 3 west


def shades(seed, soot):
    """Brick colour from place to place, blackened where `soot` says so."""
    r = random.Random(seed); cell = {}
    def shade(u, z):
        k = (round(u/.8), round(z/.7)); c = cell.setdefault(k, (r.uniform(.78, 1.04), r.uniform(-.06, .06), r.uniform(.5, 1.3))); s = max(0., min(.86, soot(u, z)*c[2])); v = c[0]*(1-s); return [v*(1+c[1])*.86, v*.94, v*(1-c[1]*.6)]
    return shade
def pale(k, seed, spot_at, within):
    """Salvaged pale bricks let into the wall in small clusters: `spot_at(u, z)` gives the place and the way out of the wall."""
    if not near(): return
    r = random.Random(seed)
    for _ in range(k):
        cu, cz = within(r)
        for _ in range(r.randint(3, 9)):
            row = round((cz+r.uniform(-.42, .42))/.147); u = (round((cu+r.uniform(-.6, .6))/.3676)+.5*(row % 2))*.3676; p, out = spot_at(u, row*.147); v = r.uniform(.62, .95); tint(v); TINT[1] = v*.86; TINT[2] = v*.66
            along = V((-out.y, out.x, 0)).normalized(); bar(CON, p-along*.165, p+along*.165, .02, .115)
def wall(k):
    """One leaning wall of the base, seen from outside as the south one."""
    n, m = (20, 10) if near() else (9, 5) if not far() else (2, 1); pipe = k in (0, 1, 2)
    dirt = lambda u, z: max(.55*math.exp(-((z-T)/.45)**2), .75*max(0, 1-math.hypot(u-SIDE, z-SMOKE-.5)/2.1) if pipe else 0, .85*max(0, 1-math.hypot((u-DOOR)*1.2, (z-2.5)*.8)/1.9) if k == 0 else 0, .30*(z > BEAM-.5), .06)
    c = shades(11+k, dirt); zs = [T+(BEAM-T)*j/m for j in range(m+1)]; us = [-1+2*i/n for i in range(n+1)]; at = lambda u, z: (u*half(z), -half(z), z)
    pts = [at(u, z) for z in zs for u in us]; faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, [c(p[0], p[2]) for p in pts], [(p[0]*FINE+.37*k, p[2]*FINE) for p in pts])
    clear = lambda u, z: abs(u) > .8 and not (pipe and math.hypot(u-SIDE, z-SMOKE) < 1.7) and not (k == 0 and abs(u-DOOR) < 1.2 and z < 3.1)
    def within(r):
        while True:
            u, z = r.uniform(-3.1, 3.1), r.uniform(.6, 5.1)
            if clear(u, z) and abs(z-1.4) > .5 and abs(z-4.7) > .5: return u, z
    pale(7, 40+k, lambda u, z: (V((u, -half(z)-.004, z)), V((0, -1, 0))), within)
    # A buttress of brick in the middle, wide at the foot.
    b = [(z, half(z)+d) for z, d in ((T, .86), (4.35, .20), (4.62, -.03))]; w = .55; tint(.92); d = shades(60+k, lambda u, z: .5*math.exp(-((z-T)/.5)**2)); q = [(s*w, -y, z) for z, y in b for s in (-1, 1)]; back = [(s*w, -half(z)+.1, z) for z, y in b for s in (-1, 1)]
    for i in (0, 1): p = q[i*2:i*2+4]; faces(BRICKS, p, [(0, 1, 3, 2)], False, [d(x, z) for x, _, z in p])
    for s in (0, 1): p = [q[s], q[s+2], q[s+4], back[s+4], back[s+2], back[s]]; faces(BRICKS, p, [(0, 1, 4, 5), (1, 2, 3, 4)] if s else [(5, 4, 1, 0), (4, 3, 2, 1)], False, [[v*.86 for v in d(y, z)] for _, y, z in p])
    # Two steel bands right round, their bolts, and the angle iron on the corner.
    for z in (1.40, 4.70):
        y = half(z)+.03; tint(.80); bar(IRON, (-y-.02, -y, z), (y+.02, -y, z), .07, .26)
        if near(): tint(.55); [box(RUST, (x, -y-.045, z+.0), (.07, .05, .07)) for x in [-3.6+.72*i for i in range(11)] if abs(x) > .7 and not (k == 0 and z < 2 and abs(x-DOOR) < 1.)]
    a, b = V((half(T)+.02, -half(T)-.02, T)), V((half(BEAM)+.02, -half(BEAM)-.02, BEAM)); tint(.72); bar(RUST, a+V((-.17, -.02, 0)), b+V((-.17, -.02, 0)), .42, .05); bar(RUST, a+V((.02, .17, 0)), b+V((.02, .17, 0)), .42, .05)
    tint(.5); box(RUST, (half(T)-.05, -half(T)+.05, T+.04), (.75, .75, .08))
    if near(): tint(.45); [box(IRON, a.lerp(b, t)+V((-.26, -.06, 0)), (.06, .05, .06)) for t in [(i+.5)/11 for i in range(11)]]


def base():
    for k in range(4):
        with turn(k): wall(k)
    # The ring beam, cast in bays, and the brick steps.
    r = random.Random(3); e = HEAD+.17; h = ROOF-BEAM
    for k in range(4):
        with turn(k):
            for i in range(3 if not far() else 1): L = 2*e/(3 if not far() else 1); tint(r.uniform(.66, .82)); box(CON, (-e+L*(i+.5), -e+.4, BEAM+h/2+r.uniform(-.006, .006)), (L-.012, .8, h))
    for i in range(STEPS):
        a = 3.46-.20*i; z = ROOF+STEP*i; c = shades(80+i, lambda u, y: .12+.40*max(0, 1-(3.5-abs(y))/3.)*.4)
        for k in range(4):
            with turn(k):
                n = 10 if near() else 4 if not far() else 1; xs = [-a+2*a*j/n for j in range(n+1)]; pts = [(x, -a, y) for y in (z, z+STEP) for x in xs]+[(x*(a-.5)/a, -a+.5, z+STEP) for x in xs]; m = n+1
                cols = [c(x, i) for x in xs]; low = [[v*.62 for v in q] for q in cols]; faces(BRICKS, pts, [(j, j+1, m+j+1, m+j) for j in range(n)]+[(m+j, m+j+1, 2*m+j+1, 2*m+j) for j in range(n)], False, low+cols+[[v*.8 for v in q] for q in cols], [(p[0]*FINE, (p[2]-p[1]*(j >= 2*m))*FINE) for j, p in enumerate(pts)])
    tint(.7); box(BRICKS, (0, 0, SHAFT-.02), (5.2, 5.2, .06))


def shaft():
    """Round brickwork, with its hoops."""
    n = 48 if near() else 28 if not far() else 14; m = 8 if near() else 4 if not far() else 1; zs = [SHAFT+(SEAT-SHAFT)*j/m for j in range(m+1)]; around = round(math.tau*(R0+R1)/2*FINE*16)/16
    c = shades(7, lambda u, z: max(.55*math.exp(-((z-SHAFT)/.6)**2), .50*math.exp(-((SEAT-z)/1.8)**2)*(.4+.6*abs(math.sin(u*2.3))), .05)); A = [math.tau*i/n for i in range(n+1)]
    pts = [(round_(z)*math.cos(t), round_(z)*math.sin(t), z) for z in zs for t in A]; faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], True, [c((i % n)*math.tau*R0/n, z) for z in zs for i in range(n+1)], [(i/n*around, z*FINE) for z in zs for i in range(n+1)])
    pale(7, 9, lambda u, z: (V((round_(z)*math.cos(u/R0), round_(z)*math.sin(u/R0), z))*1., V((math.cos(u/R0), math.sin(u/R0), 0))), lambda r: (r.uniform(0, math.tau*R0), r.uniform(SHAFT+.4, SEAT-.7)))
    for i in range(3):
        z = SHAFT+.80+1.70*i; tint(.75); hoop(z, round_(z), .20, .045, IRON, 44)
        if not far(): tint(.6); [box(RUST, ((round_(z)+.10)*math.cos(t), (round_(z)+.10)*math.sin(t), z), (.12, .20, .26), t) for t in [math.pi/4*(2*j+i % 2)+.2 for j in range(4)]]
    # The seat: a heavy ring with bolts and gussets for the steel stack.
    tint(.85); rev(IRON, [(SEAT-.22, R1-.05), (SEAT-.22, R1+.14), (SEAT, R1+.14), (SEAT, R1+.34), (FEET, R1+.34), (FEET, S0-.05)], 48); tint(.55); bolts(FEET+.03, R1+.20, 24, .11, RUST)
    for i in range(12 if not far() else 0):
        t = math.tau*i/12; d = V((math.cos(t), math.sin(t), 0)); s = V((-d.y, d.x, 0))*.03; p = [d*(S0-.06)+UP*FEET, d*(R1+.12)+UP*FEET, d*(R1+.12)+UP*(FEET+.10), d*(S0-.02)+UP*(FEET+1.25), d*(S0-.08)+UP*(FEET+1.25)]
        tint(.62); faces(IRON, [q-s for q in p]+[q+s for q in p], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]+[(j, (j+1) % 5, 5+(j+1) % 5, 5+j) for j in range(5)])


def tower():
    """Eight lengths of old tank plate, one on another."""
    n = 44; L = (MOUTH-.12-FEET)/len(LENGTHS); black = [.055, .052, .05]
    for i, kind in enumerate(LENGTHS):
        z0, z1 = FEET+L*i, FEET+L*(i+1); q = 1 if far() else 2     # Each is rolled from two rings of plate.
        for j in range(q):
            a, b = z0+(z1-z0)*j/q, z0+(z1-z0)*(j+1)/q
            if kind == 'ivory': shell([(a, stack(a)), (b, stack(b))], IVORY, n, .98, PAINT, .5, .4*i+.8*j)
            elif kind == 'zinc': shell([(a, stack(a)), (b, stack(b))], 'dfe3e3', n, 1.0, ZINC, .30, .4*i+.8*j)
        if kind == 'soot':
            r = [(z0+(z1-z0)*t, t) for t in (0, .12, .35, .55, .7, 1)]; clean = lin('dfe3e3', .95); rev(ZINC, [(z, stack(z)) for z, _ in r], n, [blend(clean, black, min(1, max(0, (t-.05)/.6))) for _, t in r])
        if i: tint(.72); rev(RUST, [(z0-.11, stack(z0)-.03), (z0-.11, stack(z0)+.17), (z0+.11, stack(z0)+.17), (z0+.11, stack(z0)-.03)], n); tint(.5); bolts(z0+.13, stack(z0)+.10, 20, .07); bolts(z0-.13, stack(z0)+.10, 20, .07)
        if near() and q == 2 and kind != 'soot': tint(.6); z = (z0+z1)/2; rev(ZINC, [(z-.03, stack(z)), (z, stack(z)+.02), (z+.03, stack(z))], n)
    # Riveted patches, an inspection lid at the foot.
    for z, t, w, h, m in ((15.6, -1.15, .62, .95, RUST), (19.4, -2.2, .55, .8, ZINC), (23.1, -.6, .62, .95, RUST), (29.0, -2.5, .5, .7, ZINC), (31.4, .7, .7, 1.1, RUST), (35.4, -1.75, .55, .8, RUST), (26.4, 2.3, .6, .9, ZINC)):
        if far(): break
        tint(.78 if m == RUST else .55); r = lambda y: stack(y)+.025; rev(m, [(z-h/2, stack(z)-.02), (z-h/2, r(z-h/2)), (z+h/2, r(z+h/2)), (z+h/2, stack(z)-.02)], 12*7, None, t-w/2, w)
        if near(): tint(.45); [box(IRON, ((stack(z)+.035)*math.cos(t+a*w*.43), (stack(z)+.035)*math.sin(t+a*w*.43), z+b*h*.42), (.05, .05, .05), t+a*w*.43) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    # The mouth: a thick rim, open and black inside.
    tint(.55); e = stack(MOUTH); rev(RUST, [(MOUTH-.26, e-.02), (MOUTH-.26, e+.20), (MOUTH, e+.20), (MOUTH, e-.10)], n); tint(.30); rev(BLACK, [(MOUTH, e-.10), (MOUTH-1.6, e-.10), (MOUTH-1.6, 0)], n)


def pipes():
    """A stub of culvert through each of three walls, ending exactly at the plot's edge."""
    n = 28
    for k in range(3):
        with turn(k), spot((SIDE, -3.5, SMOKE), '-Y'):
            L = EDGE-3.5; c = lin('a9b0b1', 1.05); w = 5 if near() else 0; z0 = .30; end = L-.30
            rings = [q for i in range(w) for q in ((z0+(end-z0)*i/w, PIPE-.035), (z0+(end-z0)*(i+.5)/w, PIPE+.02))]+[(end, PIPE-.035)] if w else [(0, PIPE), (end, PIPE)]
            rev(ZINC, rings, n, [[v*(1.05 if i % 2 else .80) for v in c] for i in range(len(rings))] if w else [c, c])
            tint(.75); rev(IRON, [(.02, PIPE), (.02, PIPE+.34), (.40, PIPE+.34), (.40, PIPE+.10), (.52, PIPE+.10), (.52, PIPE-.05)], 32); tint(.55); bolts(.42, PIPE+.23, 16, .075, RUST)
            if k == 0:
                with spot((0, 0, end-.35)): tint(.8); pipe_end(PIPE, .65, ZINC, PIPE+.12)
            else: tint(.75); rev(RUST, [(end-.05, PIPE), (end-.05, PIPE+.12), (L, PIPE+.12), (L, 0)], 28); tint(.5); bolts(L-.03, PIPE+.05, 14, .055); tint(.62); bar(RUST, (-.55, 0, L-.02), (.55, 0, L-.02), .13, .035)


def soot_door():
    """The arched door through which the soot is raked out, its tub and the shovel."""
    x, y = DOOR, -half(1.4); n = 12 if near() else 7 if not far() else 4; W, H, top = .56, 1.30, .66; F = y-.26
    arch = lambda w, r, z0: [(-w, z0), (-w, H)]+[(-w*math.cos(math.pi*i/n), H+r*math.sin(math.pi*i/n)) for i in range(1, n)]+[(w, H), (w, z0)]
    outer, inner = arch(W+.22, top+.20, T), arch(W, top-.02, T+.18); k = len(outer); tint(.80); dark = TINT[:]
    front = [(x+u, F, z) for u, z in outer]+[(x+u, F, z) for u, z in inner]; faces(IRON, front, [(i, k+i, k+i+1, i+1) for i in range(k-1)]+[(k-1, 2*k-1, k, 0)], False)
    tint(.6); faces(IRON, [(x+u, F, z) for u, z in outer]+[(x+u, y+.2, z) for u, z in outer], [(i, i+1, k+i+1, k+i) for i in range(k-1)], False); tint(.10); faces(BLACK, [(x+u, F, z) for u, z in inner]+[(x+u, F+.09, z) for u, z in inner], [(k+i, k+i+1, i+1, i) for i in range(k-1)]+[(k-1, 2*k-1, k, 0)], False)
    tint(.09); faces(BLACK, [(x+u, F+.09, z) for u, z in inner], [tuple(range(k))], False)
    if near(): tint(.5); [box(RUST, (x+(W+.11)*math.cos(t), F-.02, H+(top+.09)*math.sin(t)), (.06, .05, .06)) for t in [math.pi*(i+.5)/7 for i in range(7)]]; [box(RUST, (x+s*(W+.11), F-.02, z), (.06, .05, .06)) for s in (-1, 1) for z in (.45, .9)]
    # The door itself stands open on the right.
    with placed(Matrix.Translation(V((x+W+.10, F-.03, 0))) @ Matrix.Rotation(math.radians(-38), 4, 'Z')):
        leaf = arch(W, top-.02, T+.18); m = len(leaf); tint(.95); p = [(u+W, d, z) for d in (-.03, .03) for u, z in leaf]; faces(IRON, p, [tuple(range(m))[::-1], tuple(range(m, 2*m))]+[(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]); tint(.6); [box(RUST, (W, -.05, z), (2*W-.06, .05, .11)) for z in (.62, 1.25)]; box(IRON, (2*W-.14, -.09, .95), (.05, .08, .30))
    # Tub on wheels, and tools.
    tx, ty = x-.25, -4.65; tint(.85, BLUE); g.hexa(PAINT, [(tx+a*(.52 if z < .5 else .62), ty+b*(.23 if z < .5 else .28), z) for z in (.38, .82) for a, b in SQUARE]); tint(.55, BLUE); [box(PAINT, (tx, ty+s*.28, .80), (1.30, .05, .07)) for s in (-1, 1)]; [box(PAINT, (tx+s*.63, ty, .80), (.05, .56, .07)) for s in (-1, 1)]
    heap(tx-.57, tx+.57, ty-.24, ty+.24, lambda u, v: .81+.16*max(0, 1-math.hypot((u-tx)/.6, (v-ty)/.27)), 26, .05)
    if not far():
        for a in (-.36, .36):
            for s in (-1, 1):
                with spot((tx+a, ty+s*.20, .29), 'Y'): tint(.5); rev(BLACK, [(-.05, 0), (-.05, .14), (.05, .14), (.05, 0)], 14)
        a = V((x-1.02, -4.65, T+.02)); b = V((x-1.10, -4.12, 1.42)); tint(.7); tube(WOOD, [a+(b-a)*.25, b], .022, 8); tint(.6); d = (b-a).normalized(); bar(IRON, a, a+d*.36, .26, .025)


def fixed():
    dirt = near_to((-2.5, -4.5), 2.3); pipe = near_to((SIDE, -4.6), 1.4); slab(T, lambda x, y: max(.9*dirt(x, y), .35*pipe(x, y), .42*max(0, 1-abs(max(abs(x), abs(y))-4.)/.7)*(.6+.4*math.sin(x*1.7+y*2.3)))); base(); shaft(); tower(); pipes(); soot_door()


PARTS = [('Steel', None, Matrix.Identity(4), fixed)]
MARKS = {'Port_exhaust_in': (SIDE, -EDGE, SMOKE), 'StackMouth': (0, 0, MOUTH)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'exhaust_brick_chimney.glb').resolve(), pictures, (EDGE, EDGE), 40.01)
