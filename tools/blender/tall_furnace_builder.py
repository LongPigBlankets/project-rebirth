"""The furnaces of the 80 x 80 m steelworks on their 20 x 24 m plots: grade 1, 30 m tall, and grade 2, 45 m.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/tall_furnace_builder.py -- --output assets/buildings/furnace [--grade 1]

The owner, 25 Dec 2026: "enlarging the furnace ... the same proportions if possible ... same brick coverage but brick sizes should stay the
same", then "30m in g1 and taller in g2 (45m)". So the shell is the approved 19 m furnace (grade_one_furnace_builder.py), enlarged evenly 1.6
and 2.4 times, with its pictures laid at real size; what people use (taps, bins, ramp, lift, sheds) is drawn at its own size round it.
Grade 2 is Tech Level 3, so it has no brick, timber or rust (owner, same day: "no brickwork anymore"): it wears the grey steel plate and the
cooling rings of the owner's furnace B of 23 Dec, without the tanks that stood beside that one.
Two taps, north-east and south-east, let a pair mirror each other without turning: whichever side the Process Chamber is on takes the iron
(the game lays that runner, scripts/molten_runners.gd) and the other lets off the slag (Yard_slag_*, which steps aside for a runner).
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

SHEET, REF, SOOT, HOT = g.SHEET, g.REF, g.SOOT, g.HOT
ORE, PIER, HEARTH = RUST, BRICKS, BRICK
# What each material of grade 1 is at each grade: the drawing below names the first.
WEAR = {1: dict(BRICKS=BRICKS, BRICK=BRICK, WOOD=WOOD, RUST=RUST, PIER=BRICKS, HEARTH=BRICK), 2: dict(BRICKS=SHEET, BRICK=SHEET, WOOD=IRON, RUST=IRON, PIER=CON, HEARTH=REF)}
T = .1; EX, EY = 10., 12.
R, TAPER, TOP0, PEAK0 = 2.2, .667, 15.9, 18.55        # the approved furnace, before it is enlarged
TAP = math.radians(48)
GRADES = {
    1: dict(k=1.6, c=(4.6, 0), lift=(-.6, 9.1, 5.6), way=(1.1, 1.25, .8), turn=(1.5, 1.6), half=.45, run=7.7, shed=(7.0, 2.9, 5.0), bins=1.5, gas=(.5, 21.5), air=.34, mid={0: (0,), 1: (0,), 2: (-2.9, 2.9)}, height=30.2),
    2: dict(k=2.4, c=(2.4, 0), lift=(-5., 9.05, 7.6), way=(1.35, 1.45, .9), turn=(1.75, 1.9), half=.5, run=7.3, shed=(8.95, 2.9, 4.3), bins=1.02, gas=(.72, 32.), air=.42, mid={0: (0,), 1: (0,), 2: (-3.5, 3.5), 3: (0,)}, height=45.2),
}
S = {}
def grade(): return S['grade']
def middle(): return V((*S['c'], 0))
def taps(): return [(s, V((math.cos(s*TAP), math.sin(s*TAP), 0))) for s in (-1, 1)]


def shaft():
    """The shell, in the measures of the 19 m furnace."""
    c, q = (0, 0), V((0, 0, 0)); h0, h1 = .3, 3.75; belt = h1+.55; rt = R*TAPER; ts = TOP0-1.45; p, pt = R*1.1, 2.0; lathe, skin = g.lathe, g.shell
    def around(n, shift=.5):
        for i in range(n):
            t = math.tau*(i+shift)/n; yield t, V((math.cos(t), math.sin(t), 0)), min(abs((t+k+math.pi) % math.tau-math.pi) for k in (TAP, -TAP, 0))
    tint(.8); lathe(CON, c, [(0, p+.3), (h0, p+.3)], 40); disc(CON, c, h0, p+.3, 40); tint(.96); lathe(HEARTH, c, [(h0, R), (h1, R)], 44)
    tint(.90); skin(HEARTH, c, [(h0, p), (pt, p), (pt+.2, R)], 44); tint(.62)
    for z, b in ((h0+.17, .17), (1.0, .11), (pt-.13, .15)): g.hoop(c, z, p, b, .11)
    for t, d, tap in around(14):   # The ribs of the base, clear of the taps and of the flue.
        if tap < .42: continue
        e = V((-d.y, d.x, 0))*.07; k = [d*(p-.03)+UP*h0, d*(p+.27)+UP*h0, d*(p+.13)+UP*pt, d*(p-.03)+UP*pt]; g.hexa(IRON, [k[0]-e, k[1]-e, k[1]+e, k[0]+e, k[3]-e, k[2]-e, k[2]+e, k[3]+e])
    g.hoop(c, h1-.12, R, .09, .1); tint(.85); skin(REF, c, [(h1, R+.02), (h1+.3, R-.02), (belt, R-.05)]); wall = lambda z: (R+.02)+(rt-R-.02)*max(0, (z-belt-.7)/(ts-belt-.7))
    zs = [belt+(ts-belt)*i/11 for i in range(12)]; plate = 8 if grade() == 1 else 0; tint(1.); lathe(BRICK, c, [(z, wall(z)) for z in (zs[:9] if plate else zs)], 44); plate and (tint(.70), lathe(IRON, c, [(z, wall(z)) for z in zs[8:]], 44)); tint(.58)
    for z in zs[:-1]: g.hoop(c, z, wall(z))
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        if i < plate: continue
        for t, d, _ in around(9, .5*(i % 2)): g.beam(IRON, d*(wall(a)+.005)+UP*a, d*(wall(b)+.005)+UP*b, .035)
    if not plate: tint(.85); [g.torus(ZINC, c, zs[i]+.3, wall(zs[i])+.17, .045, 44, 6) for i in (2, 5, 8)]   # Cooling water for the steel shell.
    zb = h1-.65; tint(.80); g.torus(ZINC, c, zb, R+.36, .18)   # The ring that carries the blast, and its nozzles.
    for t, d, tap in around(16):
        if tap < .3: continue
        tint(.72); tube(ZINC, [d*(R+.36)+UP*(zb-.15), d*(R+.34)+UP*(zb-.62), d*(R-.05)+UP*(zb-.85)], .085, 9, .12); tint(.6); box(IRON, d*(R+.06)+UP*(zb-.83), (.12, .34, .34), t)
    for t, d, _ in around(6, .25): g.beam(IRON, d*(R+.36)+UP*(zb+.2), d*(wall(belt)+.02)+UP*(belt+.35), .06)
    rh = rt+.3; tint(.85); skin(REF, c, [(ts, rt), (ts+.28, rt)]); tint(1.); skin(SHEET, c, [(ts+.28, rt+.05), (ts+.75, rh), (TOP0, rh)]); tint(.6); g.hoop(c, TOP0-.05, rh, .05, .08)
    tint(1.); skin(SHEET, c, [(TOP0, rh-.03), (TOP0+.28, rh*.7), (TOP0+.42, rh*.32)]); tint(.6); disc(IRON, c, TOP0+.42, rh*.32); tint(.75); tube(ZINC, [(0, 0, TOP0+.3), (0, 0, TOP0+.8)], .16); tint(.55)
    for s in (-.8, 0, .8): t = -math.pi/2+s; d = V((math.cos(t), math.sin(t), 0)); g.beam(IRON, UP*(TOP0+.72), d*(rh+.02)+UP*(TOP0+.05), .07)
    r = .27
    for s in (-1, 1):   # The twin uptakes over the throat.
        d = V((s, 0, 0)); a = d*(rt-.05)+UP*(ts-.05); o = d*(rh+r+.14); tint(1.); tube(SHEET, [a, o+UP*(ts+.35), o+UP*(PEAK0-.5), UP*PEAK0], r, 14, .42); tint(.55)
        for z in (ts+.9, PEAK0-.95): g.torus(IRON, (o.x, o.y), z, r+.01, .045, 16, 6)
        tube(ZINC, [o+UP*(PEAK0-.6), o+UP*(PEAK0+.12)], .11, 10); lathe(IRON, (o.x, o.y), [(PEAK0+.1, .05), (PEAK0+.1, .2), (PEAK0+.17, .2), (PEAK0+.2, .03)], 14)
    S.update(rh=rh*S['k'], zb=zb*S['k'], ring=(R+.36)*S['k'])


def tower(p, top, half):
    """A lattice tower on four footings."""
    n = max(1, round(top/2.6)); t = .15 if not far() else .2
    for x, y in SQUARE: tint(.58); bar(IRON, (p[0]+x*half, p[1]+y*half, T), (p[0]+x*half, p[1]+y*half, top), t); tint(.75); box(CON, (p[0]+x*half, p[1]+y*half, T+.10), (.36, .36, .28))
    if far(): n = max(1, n//3)
    for k in range(n):
        z0, z1 = top*k/n, top*(k+1)/n; a = [V((p[0]+x*half, p[1]+y*half, max(z0, T+.1))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tint(.52)
        for j in range(4):
            if k: bar(IRON, a[j], a[(j+1) % 4], .08 if not far() else .12)
            u, v = (a[j], a[(j+1) % 4]) if k % 2 else (a[(j+1) % 4], a[j]); bar(IRON, u, V((v.x, v.y, z1)), .065 if not far() else .10)


def gallery(a, b, w, h):
    """An enclosed stretch of the lift: sheet walls, ribs and an under-truss."""
    a, b = V(a), V(b); L = (b-a).length; x, y, z = g.frame(a, b); at = lambda s, u, v: a+y*s+x*u+z*v; tint(1.); bar(SHEET, a, b, w, h); n = max(1, round(L/(1.3 if not far() else 4)))
    for i in range(n+1):
        s = L*i/n; tint(.55)
        for u in (-w/2-.035, w/2+.035): bar(IRON, at(s, u, -h/2-.04), at(s, u, h/2+.06), .08)
        bar(IRON, at(s, -w/2-.07, h/2+.035), at(s, w/2+.07, h/2+.035), .08); g.beam(IRON, at(s, -w/2-.07, -h/2-.4), at(s, w/2+.07, -h/2-.4), .06)
        for u in (-w/2, w/2):
            g.beam(IRON, at(s, u, -h/2), at(s, u, -h/2-.4), .06)
            if i < n: g.beam(IRON, at(s, u, -h/2-.02 if i % 2 else -h/2-.4), at(L*(i+1)/n, u, -h/2-.4 if i % 2 else -h/2-.02), .058)
    for u in (-w/2, w/2): bar(IRON, at(0, u, -h/2-.4), at(L, u, -h/2-.4), .09); bar(IRON, at(0, u, -h/2), at(L, u, -h/2), .09)


def lift():
    """The enclosed bucket lift, a quarter of the way round at each corner, up to the throat."""
    w, h, e = S['way']; W, E, N = S['lift']; c = S['c']; top = TOP0*S['k']; z0, z1 = 1.2, top-.9; side, tall = S['turn']
    legs = [((W, N), (W, -N)), ((W, -N), (E, -N)), ((E, -N), (E, N)), ((E, N), (c[0], N)), ((c[0], N), (c[0], c[1]+S['rh']-.15))]
    run = sum((V(b)-V(a)).length-e*(1 if i in (0, 4) else 2) for i, (a, b) in enumerate(legs)); m = (z1-z0)/run; z = z0; path = [V((W, N, z0))]
    for i, (a, b) in enumerate(legs):
        a, b = V((*a, 0)), V((*b, 0)); u = (b-a).normalized(); s = a+u*(0 if i == 0 else e); t = b-u*(0 if i == 4 else e); L = (t-s).length; gallery(s+UP*z, t+UP*(z+L*m), w, h)
        for k in S['mid'].get(i, ()): p = (s+t)/2+u*k; tower((p.x, p.y), z+L*m/2+k*m-h/2-.45, S['half'])
        z += L*m; path.append(V((t.x, t.y, z)))
        if i == 4: break
        q = (b.x, b.y, z+.1); tint(1.); box(SHEET, q, (side, side, tall)); tint(.55)
        for x, y in SQUARE: bar(IRON, (q[0]+x*side/2, q[1]+y*side/2, q[2]-tall/2-.05), (q[0]+x*side/2, q[1]+y*side/2, q[2]+tall/2+.05), .11)
        for k in (-1, 1): box(IRON, (q[0], q[1], q[2]+k*tall/2), (side+.06, side+.06, .1))
        box(IRON, (q[0], q[1], q[2]+tall/2+.14), (.5, .5, .16)); tower((b.x, b.y), q[2]-tall/2, side/2-.15)
    tint(.6); box(IRON, (W, N, .62), (1.25, 1.25, 1.0)); S['path'] = path


def tap_fronts():
    p = R*1.1*S['k']; c = middle()
    for s, d in taps():
        t = s*TAP; q = c+d*p; tint(.9); box(REF, q+d*.10+UP*1.5, (.8, 2.3, 2.6), t); tint(1.); box(SOOT, q+d*.505+UP*1.35, (.04, 1.35, 1.5), t); box(HOT, q+d*.53+UP*1.15, (.03, .8, .8), t); tint(.55); box(IRON, q+d*.50+UP*2.62, (.18, 2.5, .2), t)
        if not far(): [box(IRON, q+V((-d.y, d.x, 0))*k*1.1+d*.52+UP*1.4, (.10, .14, 2.3), t) for k in (-1, 1)]


def flue():
    """The brick flue that brings the fire of a Heat Source into the hearth."""
    x0 = S['c'][0]+R*1.1*S['k']-.25; n = 14 if near() else 8 if not far() else 4; hw, zs = 1.45, 1.55; arch = lambda w, z, rise: [(-w, T), (-w, z)]+[(-w*math.cos(math.pi*i/n), z+rise*math.sin(math.pi*i/n)) for i in range(1, n)]+[(w, z), (w, T)]
    a, b = arch(hw, zs, 1.2), arch(hw-.36, zs-.1, .85); k = len(a); tint(.9)
    faces(BRICKS, [(x0, *q) for q in a]+[(EX, *q) for q in a], [(i, k+i, k+i+1, i+1) for i in range(k-1)]); faces(BRICKS, [(EX, *q) for q in a]+[(EX, *q) for q in b], [(i, k+i, k+i+1, i+1) for i in range(k-1)])
    tint(.35); faces(BRICKS, [(EX, *q) for q in b]+[(EX-.5, *q) for q in b], [(i, k+i, k+i+1, i+1) for i in range(k-1)]); tint(1.); faces(SOOT, [(EX-.5, *q) for q in b], [tuple(range(k))]); tint(.55)
    for x in (x0+.75, EX-.2):
        for p, q in zip(a, a[1:]): bar(IRON, (x, p[0]*1.02, p[1]*1.015), (x, q[0]*1.02, q[1]*1.015), .14, .07)


def pipes():
    """The gas main down from the top and out to the north, and the blast in beside it and up to the ring."""
    c, k = S['c'], S['k']; r, zf = S['gas']; N = S['lift'][2]; x, y = -1., N+1.75; start, fall = V((*c, PEAK0*k)), V((x, y, zf)); tint(1.); tube(SHEET, [start, fall, (x, y, 3.2), (x, EY, 3.2)], r, 20, r*2.1); tint(.55)
    for t in (.2, .4, .6, .8): g.collar(start, fall, t, r+.06, .14)
    n = max(3, round((zf-5)/4.2))
    for i in range(n): z = 5.8+(zf-9)*i/(n-1); g.collar((x, y, z-.1), (x, y, z+.1), .5, r+.06, .14)
    for t in (.28, .55, .82): z = zf*t; bar(IRON, (c[0], N+S['turn'][0]/2-.15, z), (x, y, z), .13)
    g.collar((x, EY-.14, 3.2), (x, EY, 3.2), .5, r+.14, .12); tint(.6)
    if EY-1.-y > 1.2: [bar(IRON, (x+s*.35, EY-.8, T), (x+s*.35, EY-.8, 3.2-r+.1), .11) for s in (-1, 1)]; bar(IRON, (x-.45, EY-.8, 3.2-r), (x+.45, EY-.8, 3.2-r), .12)
    a = S['air']; q = S['ring']; e = V((c[0]-q*.70, q*.71, S['zb'])); v = N+1.4; tint(.85); tube(ZINC, [(-3, EY, 1.05), (-3, v, 1.05), (-3, v, S['zb']), e], a, 16, a*2.1); tint(.6)
    g.collar((-3, EY-.14, 1.05), (-3, EY, 1.05), .5, a+.12, .12); [g.collar((-3, v, z-.08), (-3, v, z+.08), .5, a+.05, .12) for z in ((2.4,) if grade() == 1 else (2.6, 5.0))]
    if not far(): tint(.8); box(PIER, (-3, EY-.9, (T+1.05-a)/2+.03), (.6, .45, 1.05-a-T+.1))


def pile(m, x, y, r, h, z, seed, hue=None, v=1., lumps=40):
    """A heap of loose stuff, with lumps on it."""
    q = random.Random(seed); n = 20 if near() else 12 if not far() else 7; rows = (1., .72, .42, .16) if not far() else (1., .4); pts, cols = [], []
    for f in rows:
        for i in range(n): w = r*f*(1+q.uniform(-.07, .07)); pts.append((x+w*math.cos(math.tau*i/n), y+w*math.sin(math.tau*i/n), z+h*(1-f)**.85+(q.uniform(-.05, .05) if f < 1 else 0)))
        for i in range(n): c = q.uniform(.6, .95)*v; cols.append(lin(hue, c) if hue else [c]*3)
    pts.append((x, y, z+h)); cols.append(cols[-1]); k = len(rows); faces(m, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k-1) for i in range(n)]+[((k-1)*n+i, (k-1)*n+(i+1) % n, k*n) for i in range(n)], False, cols)
    for i in range(lumps if near() else lumps//3 if not far() else 0): t, f = q.uniform(0, math.tau), q.uniform(.1, .95); p = V((x+r*f*math.cos(t), y+r*f*math.sin(t), z+h*(1-f)**.85+.02)); stone(p, q.uniform(.07, .15), q, m, v*2.)


def stock():
    """Three bins over one belt to the foot of the lift, filled by barrow from a long ramp."""
    x, hw, hy, W, N = -7., S['bins'], 2.3, S['lift'][0], S['lift'][2]; z1 = 4.6; r = random.Random(4); POST = .48 if grade() == 1 else .24
    if hw < 1.2: x = -7.05
    for i, yc in enumerate((-9.2, -4.4, .4)):
        tint(.88)
        for sx in (-1, 1):
            for sy in (-1, 1): box(BRICKS if grade() == 1 else IRON, (x+sx*(hw-.24), yc+sy*(hy-.24), (T+1.95)/2), (POST, POST, 1.95-T))
        tint(.55); box(IRON, (x, yc, 2.04), (2*hw+.14, 2*hy+.14, .18)); tint(r.uniform(.86, 1.))
        for sx in (-1, 1): box(BRICKS, (x+sx*(hw-.15), yc, (2.13+z1)/2), (.30, 2*hy, z1-2.13))
        for sy in (-1, 1): box(BRICKS, (x, yc+sy*(hy-.15), (2.13+z1)/2), (2*hw-.6, .30, z1-2.13))
        tint(.6); [bar(RUST, (x+sx*(hw+.03), yc+k*1.45, 2.1), (x+sx*(hw+.03), yc+k*1.45, z1), .12, .06) for sx in (-1, 1) for k in (-1, 0, 1)]
        for sx in (-1, 1): bar(IRON, (x+sx*(hw-.13), yc-hy, z1+.04), (x+sx*(hw-.13), yc+hy, z1+.04), .36, .09)
        for sy in (-1, 1): bar(IRON, (x-hw+.3, yc+sy*(hy-.13), z1+.04), (x+hw-.3, yc+sy*(hy-.13), z1+.04), .36, .09)
        tint(.5); box(BLACK, (x, yc, z1-.35), (2*hw-.6, 2*hy-.6, .06)); a = hw-.32
        with placed(Matrix.Translation(V((x, yc, 0))) @ Matrix.Diagonal((1, 1.9/a if a > 1 else 1.7, 1, 1))): pile((ORE, BLACK, CON)[i], 0, 0, a, .95, z1-.30, 20+i, ('9a5238', None, 'd8d2c2')[i], (.95, .38, 1.)[i], 46)
        o = [V((x+u*.75, yc+v*.95, 1.96)) for u, v in SQUARE]; b = [V((x+u*.24, yc+v*.24, 1.14)) for u, v in SQUARE]; tint(.9); faces(ZINC, b+o, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); tint(.55); box(IRON, (x, yc, 1.12), (.6, .6, .1))
    a, b = V((x, -EY, .74)), V((x, N+.42, .74)); tint(.45); bar(BLACK, a, b, .72, .06); bar(BLACK, (x, N, .77), (W-.5, N, .77), .72, .06); tint(.62)
    for k in (-.42, .42): bar(RUST, a+V((k, 0, .02)), b+V((k, 0, .02)), .08, .22); bar(RUST, (x+(.42 if k < 0 else -.42), N+k, .79), (W-.6, N+k, .79), .08, .22)
    for i in range(12 if not far() else 0): y = a.y+.4+(b.y-a.y-.8)*i/11; [box(RUST, (x+k, y, (T+.66)/2), (.09, .09, .66-T)) for k in (-.42, .42)]
    if W-x > 3.4 and not far(): [box(RUST, (x+f*(W-x), N+k, (T+.68)/2), (.09, .09, .68-T)) for f in (.38, .68) for k in (-.42, .42)]
    ramp(x-hw)


def ramp(edge):
    """The barrow way along the west edge: old timber at grade 1, steel at grade 2. Level beside the bins."""
    xr, w = -9.28, 1.12; y0, y1, y2, top = 11.6, -.1, -11.4, 4.62; m, post = (WOOD, .17) if grade() == 1 else (RUST, .11); r = random.Random(9); up = lambda y: min(top, T+.06+(top-T-.06)*(y0-y)/(y0-y1)); aged = lambda: tint(r.uniform(.75, 1.1)) if m == WOOD else tint(r.uniform(.6, .75))
    n = 52 if near() else 18 if not far() else 1
    for (a, b) in ((V((xr, y0, up(y0))), V((xr, y1, top))), (V((xr, y1, top)), V((xr, y2, top)))):
        k = max(1, round(n*(b-a).length/24))
        for i in range(k): aged(); p, q = a.lerp(b, i/k), a.lerp(b, (i+.94)/k); bar(m, p, q, w, .055)
        for s in (-1, 1): aged(); bar(m, a+V((s*w*.42, 0, -.12 if a.z > 1 else .06)), b+V((s*w*.42, 0, -.12)), .10, .18)
    # Across to each bin, so that a barrow can be tipped over its rim.
    for yc in (-9.2, -4.4, .4-.9): aged(); L = edge+.12-(xr+w/2); box(m, (xr+w/2+L/2-.01, yc, top+.02), (L+.06, 1.3, .06))
    k = 13 if not far() else 7; ys = [y0+(y2+.1-y0)*i/k for i in range(1, k+1)]
    for i, y in enumerate(ys):
        z = up(y); wide = w*.44
        for s in (-1, 1): aged(); bar(m, (xr+s*wide, y, T), (xr+s*wide, y, z-.05), post)
        if z > 1.4 and not far(): aged(); bar(m, (xr-wide, y, .5), (xr+wide, y, z-.3), .08); aged(); bar(m, (xr+wide, y, .5), (xr-wide, y, z-.3), .08)
        if not far(): aged(); bar(m, (xr-w/2, y, z), (xr-w/2, y, z+1.0), .08); (y > y1-.2 or i == k-1) and bar(m, (xr+w/2, y, z), (xr+w/2, y, z+1.0), .08)
    if not far():
        for h in (.52, .98): aged(); bar(m, (xr-w/2, y0-.6, up(y0-.6)+h), (xr-w/2, y1, top+h), .065); bar(m, (xr-w/2, y1, top+h), (xr-w/2, y2+.1, top+h), .065); bar(m, (xr+w/2, y0-.6, up(y0-.6)+h), (xr+w/2, y1+1.6, up(y1+1.6)+h), .065)


def wall(a, b, h, holes=()):
    """A wall of brick, or of ribbed plate at grade 2, with openings [(where along it, half width, sill, head)]; those with a sill are barred windows."""
    a, b = V((*a, 0)), V((*b, 0)); u = (b-a).normalized(); L = (b-a).length; t = .36 if grade() == 1 else .14; at = 0.; ang = math.atan2(u.y, u.x)
    def piece(p, q, z0, z1, m=BRICKS, d=t):
        if q-p > .01 and z1-z0 > .01: box(m, a+u*(p+q)/2+UP*(z0+z1)/2, (q-p, d, z1-z0), ang)
    for c, w, z0, z1 in sorted(holes):
        tint(.94); piece(at, c-w, T, h); piece(c-w, c+w, T, z0); piece(c-w, c+w, z1, h); tint(.8); piece(c-w-.14, c+w+.14, z1-.04, z1+.22, CON, t+.06); at = c+w
        if z0 > .5:
            tint(.75); piece(c-w-.06, c+w+.06, z0-.10, z0, CON, t+.08); tint(.4); piece(c-w, c+w, z0, z1, BLACK, .05); tint(.6)
            if near(): [piece(c+k*w-.025, c+k*w+.025, z0, z1, RUST, .10) for k in (-.4, .4)]
    tint(.94); piece(at, L, T, h)
    if grade() > 1 and not far():
        n = max(2, round(L/1.1)); tint(.6)
        for i in range(n+1):
            s = L*i/n
            if all(abs(s-c) > w+.1 for c, w, _, _ in holes): p = a+u*s; bar(IRON, p+UP*T, p+UP*h, .20, .12)


def shed(s):
    """A lean-to over a tap's runner. It pours out to the east, or straight on through the outer wall."""
    y0, h, top = S['shed']; y0 *= s; y1 = s*11.6; x0, x1 = (2.4 if grade() == 1 else 2.9), 9.72; OPEN, HALF = (9.6, 1.6) if grade() == 1 else (10.3, .85); run = S['run']; lo, hi = min(y0, y1), max(y0, y1); out = 7.-x0
    wall((x0, y1), (x1, y1), h, [(1.0, .42, 1.25, 2.3), (2.4, .42, 1.25, 2.3), (out, 1.15, T, 1.9)]); wall((x0, lo), (x0, hi), h, [((hi-lo)/2, .60, T, 2.2)]); wall((x1, lo), (x1, hi), h, [(abs(s*OPEN-lo), HALF, T, 1.9)])
    # The cheeks climb to the high side.
    for x in (x0, x1):
        q = [V((x-.18, y1, h-.01)), V((x-.18, y0, h-.01)), V((x-.18, y0, top)), V((x+.18, y1, h-.01)), V((x+.18, y0, h-.01)), V((x+.18, y0, top))]; tint(.9); faces(BRICKS, q, [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    for x in (x0, run-1.35, x1-.1): tint(.8); bar(WOOD, (x, y0, T), (x, y0, top), .22)
    tint(.75); bar(WOOD, (x0-.2, y0, top), (x1+.1, y0, top), .22, .26)
    for i in range(5 if not far() else 0): x = x0+(x1-x0)*i/4; tint(.7); bar(WOOD, (x, y0, top-.02), (x, y1, h+.06), .10, .14)
    down = V((0, s*(11.92-abs(y0)+.35), -(top-h)*(11.92-abs(y0)+.35)/(abs(y1)-abs(y0)))); p = V((x0-.18, y0-s*.35, top+.22+(top-h)*.35/(abs(y1)-abs(y0)))); cladding(p, down, (x1-x0+.40, 0, 0), .85, .42 if grade() == 1 else 0., 1., 30+s)


def slag(s):
    """What the tap that pours no iron is used for: a short clay runner into a pit, and the cooled slag."""
    def draw():
        run = S['run']; c = middle(); d = [d for k, d in taps() if k == s][0]; q = c+d*(R*1.1*S['k']+.35); pts = [V((q.x, q.y, .80)), V((run, s*(abs(q.y)+.95), .76)), V((run, s*(S['shed'][0]+.55), .62))]
        for a, b in zip(pts, pts[1:]):
            u = (b-a).normalized(); x = V((-u.y, u.x, 0)); tint(.55); bar(REF, a-u*.1-UP*.12, b-UP*.12, .62, .10); [bar(RUST, a+x*k*.33-UP*.02, b+x*k*.33-UP*.02, .08, .34) for k in (-1, 1)]
            if not far(): tint(.8); [box(PIER, V(((a+(b-a)*f).x, (a+(b-a)*f).y, .33)), (.42, .42, .50)) for f in (.3, .85)]
        pile(BLACK, run-.35, s*10.05, 1.15, .75, T, 40+s, None, 4.5, 30)
    return draw


def yard():
    """The crew's corner by the south door, and the next loads by the foot of the ramp."""
    N = S['lift'][2]; pile(ORE, -6.3, 10.0, 1.45, 1.25, T, 31, '9a5238', .95, 50); r = random.Random(3)
    for i in range(3): tint(r.uniform(.7, 1.)); bar(WOOD, (-8.15, 11.72, T+.18+.34*i), (-4.5, 11.72, T+.18+.34*i), .12, .30)
    [bar(WOOD, (x, 11.6, T), (x, 11.6, 1.3), .12) for x in (-8.1, -4.55)]
    barrel(-3.7, -11.3, BLUE, T); barrel(-3.0, -11.2, 'a9b0b0', T, False); barrel(-3.35, -10.6, RED, T)
    for i in range(3 if grade() == 1 else 0):
        for j in range(6-i): tint(r.uniform(.7, 1.15)); tube(WOOD, [(-1.6+.30*j+.15*i, -11.6, T+.15+.26*i), (-1.6+.30*j+.15*i, -9.9, T+.15+.26*i)], .14, 8)
    if grade() == 1 and not far():   # Fire rakes on a rack by the south tap, and a bench.
        for i in range(4): tint(.7); tube(WOOD, [(.75+.28*i, -7.3, T), (.8+.28*i, -7.0, 2.3)], .025, 6)
        tint(.7); bar(WOOD, (.55, -6.95, 2.0), (1.85, -6.95, 2.0), .08); [bar(WOOD, (x, -6.95, T), (x, -6.95, 2.05), .09) for x in (.55, 1.85)]


def fixed():
    c = middle(); dirt = near_to((c.x, c.y), 8.); bay = near_to((-7, -3), 6.5); slab(T, lambda x, y: max(.75*dirt(x, y), .55*bay(x, y)))
    with placed(Matrix.Translation(c) @ Matrix.Scale(S['k'], 4)): shaft()
    tap_fronts(); flue(); pipes(); lift(); stock(); shed(-1); shed(1); yard()
    if grade() > 1:   # Its iron runner lies ready, cold: this grade makes nothing yet.
        for s in (-1,): slag(s)()


def make(n, out):
    S.clear(); S.update(GRADES[n], grade=n); globals().update(WEAR[n]); c, k = middle(), S['k']; pictures = g.ROOT/'assets/materials/salvage'
    parts = [('Steel', None, Matrix.Identity(4), fixed)]+[(f'Yard_slag_{"ne" if s > 0 else "se"}', None, Matrix.Identity(4), slag(s)) for s in ((-1, 1) if n == 1 else (1,))]
    W, _, N = S['lift']; d = taps()[0][1]; q = c+d*(R*1.1*k+.4); marks = {'Port_ore': (-7, -EY, .8), 'Port_air': (-3, EY, 1.05), 'Port_heat': (EX, -1, 1.05), 'Port_exhaust': (-1, EY, 3.2), 'Port_molten_iron': (EX, -9, .8), 'TapOutlet': (q.x, q.y, .8),
        'ChargingThroat': (c.x, c.y, TOP0*k), 'LiftFoot': (W, N, 1.2), 'LiftDischarge': (c.x, c.y+(R*TAPER+.3)*k-.15, TOP0*k-.9), 'ExhaustTakeoff': (c.x, c.y, PEAK0*k), 'ExhaustReturn': (-1, N+1.75, 3.2), 'ReceivingBin': (-7, -9.2, 3.1)}
    if n > 1: [marks.pop(p) for p in ('Port_ore', 'Port_heat', 'Port_exhaust', 'Port_molten_iron')]
    export(parts, marks, (out/f'furnace_tall_g{n}.glb').resolve(), pictures, (EX, EY), S['height'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int, default=1); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    materials(g.ROOT/'assets/materials/salvage'); make(q.grade, Path(q.output))
