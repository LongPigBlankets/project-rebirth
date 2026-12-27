"""The Reformer, grades 1 to 3, on one 20 x 26 m plot: a furnace that heats tubes full of gas and steam, and the heat exchanger that cools what comes out.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build reformer reformer_g2 reformer_g3 --out assets/buildings/reformer

After the owner's three grades (27 Dec 2026: one improvised box, two boxes of that size, one large box) and the mockups
docs/plans/reformer-g1/g2/g3-mockup.jpg. Places come from docs/plans/reformer_draft.py. The other two builders only name their grade.

How it works. Gas comes in at the south-west corner and runs up to the thick pipes on the roof. Thin tubes carry it down through the fire. The hot
gas leaves on the east side for the heat exchanger, whose water turns to steam and gathers in the drum above; the cooled gas leaves by the yellow
pipe in the south-east corner. Fumes go north to the chimney. Both pipes end at the same places in every grade.
G1 patched from scrap, with an old boiler as exchanger and a tank wagon's barrel as steam drum on timber. G2 two boxes of welded plate, each with an
exchanger of its own, fans on a steel frame. G3 enamel and stainless steel with cut corners, tubes behind glass, three tanks that clean the gas
first, a process column 15 m tall. scripts/reformer_model.gd turns the fans.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assembly_kit as fab, process_tower_builder as towers
from process_tower_builder import *
STAINLESS, INOX = fab.STAINLESS, '8f9597'
G, W, D = 1, 20., 26.
IN_Y, OUT_Y, LOW, PORT = 1., 1., .65, .45              # where gas comes in at the west edge and leaves at the east edge, and the height of both
TOP = {1: 20.5, 2: 24., 3: 30.}
SIDE = {'S': ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 'E': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'N': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), 'W': ((0, -1, 0), (0, 0, 1), (-1, 0, 0))}
SCRAP = ('69392e', '5a3026', '74443a', '653d34', '6d382d')
g.DETAIL = {'near': (0., 1.), 'medium': (.05, .55), 'far': (.11, .38)}


def setup(grade):
    towers.setup({1: 1, 2: 2, 3: 4}[grade])
    if grade == 2: towers.CREAM = 'b9bab5'
    if grade == 3: towers.ZINC, towers.RAIL, towers.OXIDE, towers.OUT, towers.SEAM = STAINLESS, YELLOW, '3a2950', .95, '8f9698'; towers.STEELP = '949a9c'; COARSE.update({STAINLESS: .16, COAT: .3})     # their cloudy shine looks blotchy on bodies this large
    globals().update({k: getattr(towers, k) for k in ('PAINT', 'ZINC', 'PLUM', 'CREAM', 'OXIDE', 'DARKP', 'STEELP', 'GREYP', 'FLANGE', 'RAIL', 'SEAM')}); globals().update(G=grade, HOT={1: '69392e', 2: '833c2d', 3: '8d3f2f'}[grade])


# ------------------------------------------------------------------ parts for every grade
def on(side, x, y, z=0.):
    """Draw on an upright wall: local x runs to the right as one looks at it, y goes up, z comes out of it."""
    a, b, c = SIDE[side]; return placed(Matrix.Translation(V((x, y, z))) @ turned(a, b, c))
def walls(x0, x1, y0, y1): return (('S', x0, y0, x1-x0), ('E', x1, y0, y1-y0), ('N', x1, y1, x1-x0), ('W', x0, y1, y1-y0))
def cap(p, axis, r, m, n=16):
    with spot(p, axis): rev(m, [(0, r), (r*.32, r*.72), (r*.42, 0)], n)
def plate(u0, u1, v0, v1, t, hue, seed, wear=0., under='5a3526', rivets=0., m=None):
    """One sheet on a wall, t thick, with its own shade, run-down stains and, where `wear` is above 0, paint gone to the metal beneath."""
    m = m or PAINT; e = random.Random(seed); w, h = u1-u0, v1-v0; step = .30 if near() else .8; nu, nv = (1, 1) if far() else (max(1, round(w/step)), max(1, round(h/step))); base = lin(hue, e.uniform(.88, 1.08) if G == 1 else e.uniform(.97, 1.03)); low = lin(under)
    spots = [(e.uniform(u0, u1), e.uniform(v0, v1), e.uniform(.15, .55)) for _ in range(round(w*h*1.3*wear)+(wear > 0))]; runs = [(e.uniform(u0, u1), v1-e.choice((0, 0, .5))*h, e.uniform(.10, .3), e.uniform(.3, .9)*h, e.uniform(.3, .75)) for _ in range(round(w*(1.0 if G == 1 else .18)))]
    def shade(u, v):
        c = blend(base, STAIN, (.30 if min(u-u0, u1-u, v-v0, v1-v) < .02 else .0) if G == 1 and not far() else 0)
        for a, b, r in spots: c = blend(c, low, .85*max(0, 1-math.hypot(u-a, (v-b)*1.5)/r)**.5*(.6+.4*math.sin(u*31+v*17)))
        for a, b, r, L, k in runs:
            if b-L < v <= b+.01: c = blend(c, STAIN, k*max(0, 1-abs(u-a)/r)*(1-(b-v)/L))
        return c
    q = [(u0+w*i/nu, v0+h*j/nv) for j in range(nv+1) for i in range(nu+1)]; clean = G == 1 and wear < .3; fine = .02 if clean else .22; a, b = CLEAN[seed % 3] if clean else (e.random(), e.random())
    faces(m, [(u, v, t) for u, v in q], [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)], False, [shade(u, v) for u, v in q], [((u-u0)*fine+a, (v-v0)*fine+(1-b if clean else b)) for u, v in q])
    if far(): return
    tint(.5, hue); c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; [faces(m, [(*p, 0), (*r, 0), (*r, t), (*p, t)], [(0, 1, 2, 3)]) for p, r in zip(c, c[1:]+c[:1])]
    if rivets and near():
        tint(.42); k, l = max(1, round(w/rivets)), max(1, round(h/rivets)); [box(IRON, (u, v, t+.012), (.05, .05, .03)) for i in range(k) for u, v in ((u0+.07+(w-.14)*(i+.5)/k, v0+.07), (u0+.07+(w-.14)*(i+.5)/k, v1-.07))]; [box(IRON, (u, v0+.07+(h-.14)*(i+.5)/l, t+.012), (.05, .05, .03)) for i in range(l) for u in (u0+.07, u1-.07)]
def fire_door(u, v, s=.62, hue=None):
    """An open peephole into the fire, in an iron frame with its door swung aside."""
    tint(1.); box(MELT, (u, v, .10), (s, s*.8, .02)); tint(.55, hue or DARKP)
    if far(): return
    for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): bar(PAINT, (u+a*s*.56, v+b*s*.46, .11), (u+c*s*.56, v+d*s*.46, .11), .10, .16)
    tint(.7, hue or DARKP); box(PAINT, (u+s*.62+.05, v, .11+s*.42), (.06, s*.9, s*.84)); [bar(PAINT, (u-s*.5, v+q*s, .12), (u+s*.5, v+q*s, .12), .03) for q in (-.12, .12)]
def roof_tubes(xs, y0, y1, top, lift, n, r=.32, hue=None, thin=None, first=.85):
    """Thick pipes along the roof, each with a row of thin tubes that bend down into the furnace."""
    hue = hue or STEELP; z = top+lift
    for x in xs:
        tint(.95, hue); tube(ZINC, [(x, y0, z), (x, y1, z)], r, 18 if not far() else 9); [cap((x, y, z), a, r, ZINC) for y, a in ((y0, '-Y'), (y1, 'Y'))]
        for k in range(n if not far() else n//2):
            y = y0+first+(y1-y0-first-.35)*k/((n if not far() else n//2)-1); tint(.72 if k % 3 else .62, thin or hue)
            if far(): bar(ZINC, (x+.55, y, top), (x+.35, y, z-.05), .20); continue
            tube(ZINC, [(x+r*.7, y, z), (x+.62, y, z), (x+.62, y, top-.05)], .085, 9 if near() else 6, .28)
            if near(): tint(.6, DARKP); box(PAINT, (x+.62, y, top+.05), (.26, .26, .08))
        if not far(): [collar((x, y0+(y1-y0)*q, z), (0, 1, 0), r, SEAM if G == 1 else hue, 1.2, .05) for q in (.35, .67, .97)]; tint(.6, DARKP); [bar(PAINT, (x, y, top), (x, y, z-r), .12) for y in (y0+.9, y1-.9)]
def header(x0, x1, y, z, r, hue, xs, tube_r, top, posts=()):
    """The cross pipe that feeds the roof pipes `xs`: closed at both ends, wider than they are, with a welded ring where each one leaves it."""
    hue = hue or STEELP; m = ZINC if hue == STEELP else PAINT; tint(.95, hue); tube(m, [(x0, y, z), (x1, y, z)], r, 20 if not far() else 10); [cap((x, y, z), a, r, m, 20) for x, a in ((x0, '-X'), (x1, 'X'))]
    if far(): return
    [collar((x, y+r+.05, z), (0, 1, 0), tube_r, SEAM if G == 1 else hue, 1.22, .06) for x in xs]; [collar((x, y, z), (1, 0, 0), r, SEAM if G == 1 else hue, 1.10, .04) for x in (x0+.06, x1-.06)]; tint(.6, DARKP); [(bar(PAINT, (x, y, top), (x, y, z-r+.03), .14), box(PAINT, (x, y, top+.04), (.34, .34, .06))) for x in posts]
def branch(x, y, z, r, R_, hue, own):
    """A bolted joint on the front of a header at `y`: a short stub of the header's own steel, and two flanges face to face."""
    m = ZINC if own == STEELP else PAINT; tint(.95, own); tube(m, [(x, y, z), (x, y-R_-.16, z)], r*1.04, 16 if not far() else 8)
    if far(): return
    collar((x, y-R_-.02, z), (0, 1, 0), r, own, 1.22, .04); collar((x, y-R_-.17, z), (0, 1, 0), r, own, 1.62, .05); collar((x, y-R_-.28, z), (0, 1, 0), r, hue, 1.62, .05)
    if near(): tint(.5); [box(IRON, (x+r*1.4*math.cos(a), y-R_-.225, z+r*1.4*math.sin(a)), (.06, .28, .06)) for a in (math.tau*(i+.5)/8 for i in range(8))]
def deck(x0, x1, y0, y1, z, rails='SENW', wood=False, t=.07):
    if wood: planks(x0, x1, y0, y1, z-.03, 'y' if y1-y0 > x1-x0 else 'x', .26, v=.55)
    else: tint(.50); block(x0, x1, y0, y1, z-t, z, ZINC)
    C = {'S': ((x0, y0), (x1, y0)), 'E': ((x1, y0), (x1, y1)), 'N': ((x1, y1), (x0, y1)), 'W': ((x0, y1), (x0, y0))}
    for s in rails: fence([(*p, z) for p in C[s]])
def fence(pts, h=1.1):
    w = .05 if not far() else .08; tint(.95, YELLOW if G == 1 else RAIL); out = []
    for a, b in zip(pts, pts[1:]): a, b = V(a), V(b); n = max(1, round((b-a).length/(1.5 if near() else 3.))); out += [a.lerp(b, i/n) for i in range(n)]
    out.append(V(pts[-1])); [bar(PAINT, a+UP*q, b+UP*q, w) for a, b in zip(out, out[1:]) for q in ((h, h*.5) if not far() else (h,))]; [bar(PAINT, p, p+UP*h, w) for p in out]
def climb(x, y, z0, z1, side='E', cage=True, hue=None):
    """A ladder against a wall that looks to `side`, with hoops round it higher up."""
    a, _, c = SIDE[side]; a, c = V(a)*.24, V(c); p = V((x, y, 0))+c*.22; m = PAINT if G == 1 else COAT
    if far(): tint(.8, hue or YELLOW); return bar(m, p+UP*z0, p+UP*(z1+.9), .42, .08)
    ladder(p-a, p+a, z0, z1+1., hue or YELLOW, m, tuple(c) if cage else None); tint(.6, DARKP); [bar(PAINT, p+UP*z-c*.24, p+UP*z, .07) for z in (z0+1.2+2.6*i for i in range(int((z1-z0)/2.6)))]
def cabinets(x0, x1, y0, y1, h, k, hue):
    tint(.72); block(x0-.15, x1+.15, y0-.15, y1+.15, T, .30, CON); w = (x1-x0)/k
    for i in range(k):
        a = x0+w*i; tint(.92+.05*(i % 2), hue); block(a+.01, a+w-.01, y0, y1, .30, h)
        if far(): continue
        tint(1., hue); block(a+.06, a+w-.06, y0-.03, y0, .44, h-.1); tint(.3, DARKP); near() and [block(a+w*.2, a+w*.8, y0-.045, y0-.03, z+.07*j, z+.03+.07*j) for z in (h-.6, .65) for j in range(5)]; tint(.5); near() and block(a+w-.16, a+w-.12, y0-.09, y0-.03, 1.2, 1.55, ZINC)
    tint(.85, hue); block(x0-.05, x1+.05, y0-.05, y1+.05, h, h+.07)
def lamp(x, y, z0, h=1.9):
    if not near(): return
    tint(.5, DARKP); bar(PAINT, (x, y, z0), (x, y, z0+h), .06); bar(PAINT, (x, y, z0+h), (x+.22, y-.12, z0+h), .05); box(PAINT, (x+.25, y-.14, z0+h-.03), (.26, .20, .09)); tint(1.6, 'fff0cf'); box(PAINT, (x+.25, y-.14, z0+h-.085), (.20, .14, .02))
def yellow_out(x, y, z, r=.36, up=1.1):
    """The cooled gas: out of the exchanger's front, down and away at the east edge."""
    pipe([(x, y, z), (x, y, z+up), (x, OUT_Y, z+up), (x, OUT_Y, LOW), (W-.70, OUT_Y, LOW)], r, YELLOW, bend=r*2.2, ends=False); edge(W, OUT_Y, 1, r, YELLOW); [foot(q, OUT_Y, LOW-r) for q in (x+1.6, W-1.05)]; valve((x+2.6, OUT_Y, LOW+r*.4), (0, 0, 1), .30, r*1.9); far() or collar((x, y, z+.1), UP, r, SEAM, 1.6)
def edge(x, y, d, r, hue):
    """The last 70 cm of a gas pipe: it narrows and drops to the height where every gas opening in the game stands."""
    a, b = V((x-d*.72, y, LOW)), V((x-d*.24, y, PORT)); n = .20
    with spot(a, b-a): tint(.9, hue); rev(ZINC if hue == STEELP else PAINT, [(-.04, r), (.05, r), ((b-a).length-.03, n), ((b-a).length+.05, n)], 24 if not far() else 10)
    far() or collar(a, (d, 0, 0), r, hue, 1.36, .07); pipe([b, (x-d*.06, y, PORT)], n, hue, ends=False); mouth((x, y, PORT), (d, 0, 0), n, hue)
def foot(x, y, z, w=.45): tint(.7); box(CON, (x, y, (T+z)/2), (w, w, max(.06, z-T))) if z > T+.03 else None
def ground(spots):
    e = random.Random(2+G); tint(.62); block(.004, W-.004, .004, D-.004, 0, T, CON); step = .65 if near() else 1.3 if not far() else 3.3; nx, ny = round(W/step), round(D/step); bay = [[e.uniform(.74, .90) for _ in range(8)] for _ in range(8)]; pts, cols = [], []
    for j in range(ny+1):
        for i in range(nx+1):
            x, y = min(W-.01, max(.01, W*i/nx)), min(D-.01, max(.01, D*j/ny)); d = sum(k*near_to(p, r)(x, y) for p, r, k in spots)*{1: 1., 2: .6, 3: .4}[G]; blot = {1: .10, 2: .05, 3: .03}[G]*(1+math.sin(x*1.3+2*math.sin(y*.9))*math.sin(y*1.7+1.4*math.sin(x*.7)))
            c = bay[min(7, int(y/3.25))][min(7, int(x/3.34))]*{1: .92, 2: 1., 3: 1.04}[G]*e.uniform(.93, 1.05)*(1-.8*min(1, d+blot)); pts.append((x, y, T+.003)); cols.append([c, c*.98, c*.945])
    faces(CON, pts, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], False, cols)
    if far(): return
    tint(.28); [bar(CON, (.01, 3.25*k, T), (W-.01, 3.25*k, T), .05, .014) for k in range(1, 8)]; [bar(CON, (3.334*k, .01, T), (3.334*k, D-.01, T), .05, .014) for k in range(1, 6)]
    for _ in range({1: 30, 2: 8, 3: 0}[G] if near() else 0):
        p = V((e.uniform(1, W-1), e.uniform(1, D-1), T)); a = e.uniform(0, 6)
        for _ in range(5): a += e.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*e.uniform(.3, .8); q = V((max(.1, min(W-.1, q.x)), max(.1, min(D-.1, q.y)), T)); (q-p).length > .05 and bar(CON, p, q, .03, .012); p = q


# ------------------------------------------------------------------ grade 1
def scrap_box(x0, x1, y0, y1, z0, z1):
    """Walls of odd plates, some from elsewhere, held by angle iron. A worn purple stripe runs round the foot and the top."""
    tint(.35, DARKP); block(x0, x1, y0, y1, z0, z1); e = random.Random(11); rows = [z0+.95, z0+2.6, z0+4.3, z0+5.7, z1-.95]
    for n, (side, x, y, w) in enumerate(walls(x0, x1, y0, y1)):
        with on(side, x, y):
            for k, (v0, v1) in enumerate(((z0, z0+.93), (z1-.93, z1))):
                q = [0, w*e.uniform(.28, .4), w*e.uniform(.6, .75), w]; [plate(a+.01, b-.01, v0, v1, .05, '5b4a6b', n*31+k*7+i, 1.1, SCRAP[0], .42) for i, (a, b) in enumerate(zip(q, q[1:]))]
            for k, (v0, v1) in enumerate(zip(rows, rows[1:])):
                u = 0.
                while u < w-.01:
                    s = e.uniform(1.2, 2.5); s = w-u if w-u-s < .7 else s; pick = e.random(); hue = '85898a' if pick < .10 else 'a59a7e' if pick < .17 else e.choice(SCRAP); plate(u+.015, u+s-.015, v0+.012, v1-.012, e.uniform(.03, .09), hue, e.randrange(999), .55, '4b2c20' if pick > .17 else '6b4632', .36); u += s
    tint(.66, '5c3a2c'); w = .20; f = .10
    for x in (x0-f, x1+f):
        for y in (y0-f, (y0+y1)/2, y1+f): bar(PAINT, (x, y, z0-.25), (x, y, z1+.12), w)
    for y in (y0-f, y1+f): bar(PAINT, ((x0+x1)/2, y, z0-.25), ((x0+x1)/2, y, z1+.12), w)
    for z in (z0-.05, (z0+z1)/2, z1+.05): [bar(PAINT, (x0-f, y, z), (x1+f, y, z), w*.9) for y in (y0-f, y1+f)]; [bar(PAINT, (x, y0-f, z), (x, y1+f, z), w*.9) for x in (x0-f, x1+f)]
    if not far():
        c, m_ = (y0+y1)/2, (z0+z1)/2; [bar(PAINT, a, b, .13, .08) for a, b in (((x0, y0-f-.03, z0), ((x0+x1)/2, y0-f-.03, m_)), (((x0+x1)/2, y0-f-.03, m_), (x1, y0-f-.03, z1)), ((x1+f+.03, y0, z1), (x1+f+.03, c, m_)), ((x1+f+.03, c, m_), (x1+f+.03, y1, z0)), ((x0-f-.03, y0, z0), (x0-f-.03, c, m_)), ((x0-f-.03, c, z1), (x0-f-.03, y1, m_)))]
        with on('S', x0, y0): [(plate(u, u+.8, v, v+.95, .15, '6a3626', 5, .4, rivets=.2), tint(.5), bar(IRON, (u+.62, v+.35, .20), (u+.62, v+.62, .20), .05)) for u, v in ((.9, 4.9), (5.4, 5.6))]
def brick_foot(x, y, r):
    """Brickwork added round the foot of the chimney to steady it: a wide base, one step in, a buttress on each side, a cement slope and two iron straps."""
    e = random.Random(12); low = lin('2c2420'); k = .22 if near() else .6 if not far() else 9.; tint(.68); block(x-2.25, x+2.25, y-2.25, y+2.25, T, .34, CON)
    def wall(a, b, z0, z1, h0, h1, turn, seed, hue='c2a496'):
        """One side, `a` to `b` along it, leaning from `h0` out at the foot to `h1` at the top; damp below, sooty in places."""
        n, m = max(1, round((b-a)/k)), max(1, round((z1-z0)/k)); rot = Matrix.Rotation(turn, 3, 'Z'); pts, cols, uvs = [], [], []; f = random.Random(seed); base = lin(hue, f.uniform(.92, 1.06)); blots = [(f.uniform(a, b), f.uniform(z0, z1), f.uniform(.3, .8), f.uniform(.2, .5)) for _ in range(4)]
        for j in range(m+1):
            for i in range(n+1):
                u, z = a+(b-a)*i/n, z0+(z1-z0)*j/m; h = h0+(h1-h0)*j/m; q = max([.55*math.exp(-((z-.34)/.4)**2)]+[w*max(0, 1-math.hypot(u-c, z-d)/g_) for c, d, g_, w in blots]); pts.append(V((x, y, z))+rot @ V((u, -h, 0))); cols.append(blend(base, low, q)); uvs.append((u*FINE+.31*seed, z*FINE))
        faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols, uvs)
    A, B, z0, z1, z2 = 1.98, 1.72, .34, 2.25, 3.45; rot = lambda t, u, h, z: V((x, y, z))+Matrix.Rotation(t, 3, 'Z') @ V((u, -h, 0))
    for i in range(4):
        t = math.pi/2*i; wall(-A, A, z0, z1, A, A, t, 3+i); wall(-B, B, z1, z2, B, B, t, 9+i)
        c = lin('8a857b', e.uniform(.85, 1.)); faces(CON, [rot(t, -A, A, z1), rot(t, A, A, z1), rot(t, B, B, z1+.16), rot(t, -B, B, z1+.16)], [(0, 1, 2, 3)], False, [c]*4)                                      # cement over the step
        faces(CON, [rot(t, -B, B, z2), rot(t, B, B, z2), rot(t, r*.72, r*.72, z2+.42), rot(t, -r*.72, r*.72, z2+.42)], [(0, 1, 2, 3)], False, [c]*4)
        w = .34; q = [rot(t, u, h, z) for z, h in ((z0, A+.26), (z1+.55, B+.24), (z1+.80, B-.02)) for u in (-w, w)]; d = [lin('b09186', v) for v in (.55, .55, .95, .95, .9, .9)]; faces(BRICKS, q, [(0, 1, 3, 2), (2, 3, 5, 4)], False, d, [(u*FINE, p.z*FINE) for p, u in zip(q, (-w, w)*3)])
        for s_ in (-1, 1): p = [rot(t, s_*w, h, z) for h, z in ((A+.26, z0), (A-.02, z0), (B-.02, z1+.80), (B+.24, z1+.55))]; faces(BRICKS, p, [(0, 1, 2, 3) if s_ > 0 else (3, 2, 1, 0)], False, [lin('a08478', .7)]*4, [(h*FINE, z*FINE) for h, z in ((A, z0), (0, z0), (0, z1+.8), (.3, z1+.55))])
        if far(): continue
        for z, h in ((1.15, A), (3.0, B)): tint(.5, '5c3a2c'); [bar(PAINT, rot(t, a, h+.02, z), rot(t, b, h+.02, z), .05, .13) for a, b in ((-h-.04, -w), (w, h+.04))]; tint(.45); near() and [box(IRON, rot(t, a*(h-.12), h+.06, z), (.09, .09, .09)) for a in (-1, 1)]
        for _ in range(9 if near() else 0):          # odd pale bricks from another wall
            row = e.randint(4, 17); z = row*.147; h = A if z < z1-.1 else B; u = e.choice((-1, 1))*e.uniform(.55, h-.25); v = e.uniform(.55, .9); tint(v); TINT[1] = v*.86; TINT[2] = v*.70; bar(CON, rot(t, u-.165, h+.002, z), rot(t, u+.165, h+.002, z), .02, .115) if abs(z-1.15) > .16 and abs(z-3.) > .16 else None
def g1():
    x0, x1, y0, y1, z0, z1 = 1.8, 9.8, 9., 17., 3., 11.; ground([((5.8, 9.), 5., .6), ((10, 5.4), 3., .5), ((15, 5), 3.4, .5), ((3.6, 4.6), 2.6, .4), ((16.5, 20.5), 3., .5), ((6, 21), 3., .4)])
    for x in (2.2, 5.8, 9.4):
        for y in (9.4, 13., 16.6): tint(.62, '5c3a2c'); ibeam(PAINT, (x, y, T), (x, y, z0), .36, .34, .05); tint(.7); box(CON, (x, y, .28), (.8, .8, .28))
    scrap_box(x0, x1, y0, y1, z0, z1); tint(.62, SCRAP[1]); block(x0-.18, x1+.18, y0-.18, y1+.18, z1+.02, z1+.14); tint(.5, SCRAP[0]); far() or [bar(PAINT, (x0-.1, y, z1+.16), (x1+.1, y, z1+.16), .10, .05) for y in (y0+2., y0+4., y0+6.)]
    roof_tubes((2.9, 5., 7.1), y0+1.05, y1-.7, z1+.14, 1.5, 8, .31, '9aa0a0', '7b7f7e'); z = z1+1.64
    # Gas in along the front, up the wall, and over the roof into the three pipes.
    R_ = '6e3527'; edge(0, IN_Y, -1, .27, R_); pipe([(.70, IN_Y, LOW), (8.35, IN_Y, LOW), (8.35, 8.3, LOW), (8.35, 8.3, z), (8.35, y0+1.05, z), (7.5, y0+1.05, z)], .27, R_, bend=.7, ends=False); header(2.35, 7.5, y0+1.05, z, .40, R_, (2.9, 5., 7.1), .31, z1+.14, (3.95, 6.05)); far() or [collar((q, y0+1.05, z), (1, 0, 0), .27, SEAM, 1.6, .05) for q in (7.70, 7.80)]; [foot(x, IN_Y, LOW-.27) for x in (1.6, 5.4)]; valve((2.9, IN_Y, LOW+.1), (0, 0, 1), .30, .5)
    far() or [(tint(.6, DARKP), bar(PAINT, (8.35, 8.3, q), (8.35, y0-.05, q), .10, .12), collar((8.35, 8.3, q), UP, .27, DARKP, 1.25, .08)) for q in (4.2, 7.1, 9.9)]
    deck(x0+.1, 7.7, 7.75, y0-.12, z0+.05, 'SW', True); tint(.6, '5c3a2c'); [bar(PAINT, (x, y0-.1, z0-.1), (x, 7.8, z0-.1), .12) for x in (2.2, 4.8, 7.4)]; far() or [bar(PAINT, (x, y0, z0-1.2), (x, 7.9, z0-.15), .08) for x in (2.2, 4.8, 7.4)]; climb(1.2+.75, 7.72, T, z0+.1, 'S', False)
    deck(x0-1.1, x0-.2, y0, y1, z1+.12, 'SNW', True); tint(.6, '5c3a2c'); [bar(PAINT, (x0, y, z1-1.), (x0-1.05, y, z1), .09) for y in (y0+.3, y0+4., y1-.3)]; fence([(x1+.12, y0+1.2, z1+.14), (x1+.12, y1, z1+.14), (x0, y1+.12, z1+.14)]); climb(x1+.2, y0+.6, T, z1+.1, 'E')
    with on('E', x1, y0): [fire_door(u, z0+1.7, .58) for u in (3.0, 5.1, 7.2)]
    # The burner under the floor, its blower and the gas tank that feeds it.
    tint(.8, '5c3a2c'); block(5.4, 7.7, 9.05, 11.6, T, 2.75); far() or [bar(PAINT, (x, 9., q), (x+.0, 11.6, q), .08) for x in (5.38, 7.72) for q in (.5, 1.6, 2.6)]
    with on('S', 6.55, 9.05): fire_door(0, 1.5, .95, '4a3a34')
    tint(.6, DARKP); far() or [tube(PAINT, [(x, y, 1.9), (x, y, 3.)], .2, 12) for x in (4., 8.6) for y in (11.4, 14.6)]; far() or [pipe([(6.6, 11.6, 1.5), (6.6, 14.6, 1.5)], .2, SCRAP[1]), pipe([(4., 14.6, 1.9), (8.6, 14.6, 1.9)], .16, SCRAP[1]), pipe([(4., 11.4, 1.9), (4., 14.6, 1.9)], .16, SCRAP[1]), pipe([(8.6, 11.4, 1.9), (8.6, 14.6, 1.9)], .16, SCRAP[1])]
    c = (3.6, 4.7)
    with here(*c):
        tint(.72); rev(CON, [(T, 1.95), (.42, 1.95), (.42, 0)], 36); lip = [.42, 2.1, 3.8, 5.3]
        for k, (a, b) in enumerate(zip(lip, lip[1:])): shell([(a, 1.7), (b, 1.7)], '5d4c6d', 40, .92+.05*k, stain=.6)
        q = lin('5d4c6d', .95); rev(PAINT, [(5.3, 1.7), (5.75, 1.25), (6.1, .5), (6.15, 0)], 40, [blend(q, STAIN, .4), q, q, q]); [hoop(k, 1.7, .11, .07, RUST, 40) for k in lip]; far() or gauge((0, -1.74, 3.1), '-Y', .16)
        near() and [bolts(k+.0, 1.76, 30, .05) for k in lip]
    pipe([(3.6, 4.7, 6.1), (3.6, 4.7, 6.8), (3.6, 7.35, 6.8), (7.35, 7.35, 6.8), (7.35, 7.35, 1.9), (7.35, 9.1, 1.9)], .13, YELLOW, bend=.35); valve((3.6, 6.0, 6.8), (0, 0, 1), .22, .32); far() or [(tint(.6, DARKP), bar(PAINT, (x, 7.35, 6.8), (x, y0-.1, 6.8), .07)) for x in (4.4, 7.0)]
    b = (10.1, 5.5, 1.55); tint(.72); block(9.2, 12.05, 4.6, 6.4, T, .42, CON)
    with spot((b[0]-.45, b[1], b[2]), 'X'): q = lin('8d9191', .95); rev(PAINT, [(0, 0), (0, .95), (.06, 1.08), (.84, 1.08), (.9, .95), (.9, .3), (.98, .3), (.98, 0)], 36, [blend(q, STAIN, .35), blend(q, STAIN, .3), q, q, blend(q, STAIN, .3), q, q, q]); tint(.4); near() and bolts(.92, .86, 14, .05); tint(.14); rev(BLACK, [(-.012, .42), (-.012, 0)], 20)
    tint(.6, DARKP); [block(9.75, 10.45, b[1]+s*.7-.08, b[1]+s*.7+.08, .42, 1.2) for s in (-1, 1)]; [tint(1., '4d5a60'), box(PAINT, (11.45, b[1], .62), (1.2, .8, .4))]
    with spot((10.75, b[1], b[2]-.35), 'X'): tint(1., '4d5a60'); rev(PAINT, [(0, 0), (0, .14), (.12, .16), (.14, .42), (1.15, .42), (1.25, .30), (1.25, 0)], 22); near() and [box(PAINT, polar(.43, a, .64), (.06, .03, .9), a) for a in (math.tau*i/12 for i in range(12))]
    pipe([(b[0], 6.3, 1.62), (b[0], 7.5, 1.62), (7.6, 10.1, 1.62)], .34, SCRAP[2], bend=.7)
    # Three barrels that never matched make the chimney; wires hold it.
    s = (5.9, 21.2); tint(.8, SCRAP[0]); GRAIN[0] = 3.; block(4., 7.8, y1, 20.4, 5., 8.2); GRAIN[0] = 1.; far() or [(tint(.5, '5c3a2c'), [bar(PAINT, (x, y, 4.95), (x, y, 8.25), .14) for x in (3.95, 7.85)], [bar(PAINT, (3.9, y, z), (7.9, y, z), .14) for z in (4.95, 8.25)]) for y in (17.5, 18.8)]
    brick_foot(*s, 1.38)
    with here(*s):
        for a, b_, r, hue in ((.35, 4.8, 1.38, SCRAP[2]), (4.8, 9., 1.38, SCRAP[0]), (9., 12., 1.12, '8b9091'), (12., 15., 1.12, '82878a'), (15., 17.6, .92, SCRAP[2]), (17.6, 20.45, .92, SCRAP[4])): shell([(a, r), (b_, r)], hue, 36, stain=.6); near() and bolts(b_-.1, r+.02, 26, .045)
        tint(.14); rev(BLACK, [(20.45, .84), (17.5, .84), (17.5, 0)], 28); tint(.7, SCRAP[0]); rev(PAINT, [(20.3, .9), (20.3, 1.0), (20.46, 1.0), (20.46, .84)], 28)
        for q, r in ((9., 1.38), (15., 1.12)): tint(.6, '5c3a2c'); rev(PAINT, [(q-.12, r-.3), (q-.12, r+.2), (q+.12, r+.2), (q+.12, r-.4)], 36); bolts(q+.13, r+.08, 18, .07)
        tint(.5, '5c3a2c'); rev(PAINT, [(17.9, .9), (17.9, 1.05), (18.1, 1.05), (18.1, .9)], 28)
    for a in ((.8, 25.2), (12.4, 25.2), (.8, 17.7)): d = V((a[0]-s[0], a[1]-s[1], 0)).normalized(); tint(.7); box(CON, (*a, .42), (1., 1., .54)); tint(.45); bar(IRON, (*a, .6), (*a, 1.0), .08); tint(.35); bar(ZINC, V((*s, 18.))+d*1.0, (*a, .98), .05 if not far() else .09)
    # An old locomotive boiler cools the gas; the barrel of a tank wagon holds the steam.
    bx = 15.1; old_tank((bx, 4.8, 2.6), 13.6, 1.55, '73392b', 'Y', [(3.2, 1.3, .3), (9.4, 1.3, .3), (3.2, -1.3, .2), (9.4, -1.3, .2), (6.1, .4, .4), (6.1, -.4, .4)], 3, .8, '3e241b', feet=(.18, .5, .82)); [hoopy(bx, y, 2.6, 1.55) for y in (6.8, 9.6, 12.6, 15.6)]
    if not far():
        with spot((bx, 4.86, 2.6), '-Y'): tint(.7, '5c3a2c'); rev(PAINT, [(0, 1.1), (.12, 1.1), (.22, .95), (.34, 0)], 30); bolts(.13, 1.02, 18, .06); tint(.6); bar(IRON, (-1.0, 0, .30), (1.0, 0, .30), .10); placed_wheel(.3, .46)
    duct_('E', (x1+.05, 9.0+1.9, 5.0), (bx, 9.0+1.9, 5.0), (bx, 9.0+1.9, 3.9), .62, SCRAP[2])
    for y in (6.4, 12.4, 17.2):
        for x in (12.7, 17.6): tint(.40, 'b0906a'); bar(WOOD, (x, y, .4), (x, y, 7.), .36); tint(.7); box(CON, (x, y, .3), (.7, .7, .32)); far() or (tint(.36, 'b0906a'), bar(WOOD, (x, y, 5.4), (x+(1.4 if x < 15 else -1.4), y, 7.), .20))
        tint(.44, 'b0906a'); bar(WOOD, (12.3, y, 7.15), (18., y, 7.15), .34, .38)
    tint(.46, 'b0906a'); [bar(WOOD, (x, 5.9, 7.5), (x, 17.7, 7.5), .32, .32) for x in (13.9, 16.3)]; far() or [(tint(.36, 'b0906a'), bar(WOOD, (17.6, a, .8), (17.6, b, 6.6), .20, .12)) for a, b in ((6.4, 12.4), (12.4, 17.2))]; far() or [(tint(.36, 'b0906a'), bar(WOOD, (12.7, 12.4, .8), (12.7, 17.2, 6.6), .20, .12))]
    old_tank((bx, 6.0, 9.15), 11.4, 1.3, 'a89c80', 'Y', [(2., 1.5, .25), (8.2, 1.5, .25), (2., -1.5, .25), (8.2, -1.5, .25), (5.2, .35, .5), (5.2, -.35, .5)], 6, 1., feet=()); [hoopy(bx, y, 9.15, 1.3) for y in (8.2, 11.7, 15.2)]
    for y in (7., 11.6, 16.4): tint(.40, 'b0906a'); block(13.7, 16.5, y-.18, y+.18, 7.66, 8.35, WOOD)
    with here(bx, 11.2, 10.3): tint(.9, SCRAP[0]); rev(PAINT, [(0, .56), (.72, .56), (.72, .66), (.82, .66), (.86, 0)], 24); bolts(.86, .58, 12, .05)
    far() or [(pipe([(bx, 9.6, 10.35), (bx, 9.6, 11.0)], .09, STEELP), valve((bx, 9.6, 11.1), (0, 0, 1), .14, .22))]
    for y in (8.6, 14.6): pipe([(bx+1.2, y, 3.5), (18.3, y, 3.5), (18.3, y, 9.3), (bx+1.2, y, 9.3)], .20, '9aa0a0', bend=.55)
    yellow_out(bx, 5.9, 4.0, .34, 1.4); far() or [gauge(p, a, .17) for p, a in (((bx+1.32, 7.4, 9.5), 'X'), ((bx-.3, 4.72, 3.9), '-Y'))]
    # Its feed water, and a small pump for the gas tank.
    old_tank((11.4, 23.3, 1.75), 7., .95, '8b9091', 'X', [(1.8, 1.2, .15), (5., .5, .2), (5., -.5, .2)], 5, .8); pump(17.4, 20.6, 0., .95, '5d4c6d'); pipe([(17.4, 21.6, 1.08), (17.4, 22.6, 1.3)], .16, STEELP) if not far() else None; pipe([(17.4, 21.5, 1.6), (17.4, 21.5, 3.), (bx, 21.5, 3.), (bx, 18.3, 3.)], .15, STEELP, bend=.35); valve((16.2, 21.5, 3.05), (0, 0, 1), .22, .32); far() or gauge((13.2, 22.33, 2.1), '-Y', .15)
    pump(12.3, 2.7, math.pi/2, .8, SCRAP[2]); far() or pipe([(11.55, 2.7, 1.3), (11.55, 2.7, 1.9), (13.1, 2.7, 1.9), (13.1, 4.9, 1.9), (13.7, 5.6, 1.9)], .10, STEELP, bend=.25); far() or [barrel(x, y, h, T) for x, y, h in ((10.9, 24.9, '7c4a34'), (18.9, 12.9, '5d6a6c'), (18.9, 13.7, '7c4a34'))]
def old_tank(p, L, r, hue, axis, drips=(), seed=1, much=1., rust='6b3a22', **kw):
    """A second-hand tank. Over the plain vessel lies a skin with chipped paint: scuffs, brown seams, a rusty belly and runs below every pipe joint.
    `drips` are (metres along the tank, how far round from the top in radians, half width)."""
    vessel(p, L, r, hue, axis, seed=seed, **kw); e = random.Random(seed*7+1); o = .008 if near() else r*(.03 if not far() else .07); k = max(2, round(L/2.4)); a0, a1 = r*.42, L-r*.42; seams = [a0+(a1-a0)*i/k for i in range(k+1)]; step = .24 if near() else .5 if not far() else 1.5
    head = [(r*.42*(1-math.cos(t*math.pi/8)), r*math.sin(t*math.pi/8)) for t in range(5)]; zs = sorted({round(q, 3) for a, b in zip(seams, seams[1:]) for q in [a+(b-a)*i/max(1, round((b-a)/step)) for i in range(max(1, round((b-a)/step))+1)]})
    prof = head[:-1]+[(z, r) for z in zs]+[(L-a, b) for a, b in reversed(head[:-1])]; n = max(12, round(math.tau*r/step)); low, base = lin(rust), [lin(hue, e.uniform(.86, 1.06)) for _ in range(k)]
    spots = [(e.uniform(0, L), e.uniform(0, math.tau), e.uniform(.12, .5)*(1.6 if e.random() < .15 else 1)) for _ in range(round(L*r*3.*much))]; runs = [(z, a, w, e.uniform(.8, 1.)) for z, a, w in drips]+[(e.choice(seams)+e.uniform(-.1, .1), e.uniform(-1.3, 1.3), e.uniform(.08, .22), e.uniform(.35, .8)) for _ in range(round(L*.9*much))]
    with spot(p, axis):
        m3 = PLACE[-1].to_3x3(); c0 = m3.col[2]
        def round_(a): u = m3 @ V((math.cos(a), math.sin(a), 0)); h = u.cross(UP).dot(c0); return math.atan2(h, u.z)      # 0 on top, plus or minus pi underneath
        pts, cols, uvs = [], [], []; sx, sy = e.random(), e.random()
        for z, q in prof:
            for i in range(n+1):
                a = math.tau*i/n; t = round_(a); c = base[min(k-1, max(0, int((z-a0)/(a1-a0)*k)))]; j = .5+.5*math.sin(z*9.7+seed)*math.sin(t*5.3+z*3.1)
                w = .55*much*max(0, abs(t)-2.0)*(.5+.6*j)                                                              # the belly, where water hangs
                w = max(w, *(.75*much*max(0, 1-abs(z-q_)/.20)*(.35+.65*j) for q_ in seams), .5*much*max(0, 1-q/r)*(.4+.6*j))      # seams, and the middle of each end
                w = max(w, *(.95*max(0, 1-math.hypot(z-z_, ((a-a_+math.pi) % math.tau-math.pi)*r*1.3)/r_)**.6*(.5+.5*j) for z_, a_, r_ in spots))
                for z_, t_, h, g_ in runs:
                    if t*t_ >= 0 or abs(t_) < .15:
                        d = abs(t)-abs(t_)
                        if d > -.12: w = max(w, g_*max(0, 1-abs(z-z_)/(h*(1+.4*d)))*max(0, 1-d/1.9))
                c = blend(c, STAIN, min(.5, w*.6)); pts.append(((q+o)*math.cos(a), (q+o)*math.sin(a), z+(o if z > L/2 else -o)*(1-q/r))); cols.append(blend(c, low, min(.85, w))); uvs.append((z, abs(t)*r))
        for c_ in range(k):         # each course is a sheet of its own: one in three keeps whole paint, the others are chipped
            js = [j for j in range(len(prof)-1) if (c_ == 0 or prof[j][0] >= seams[c_]-.01) and (c_ == k-1 or prof[j+1][0] <= seams[c_+1]+.01)]; whole = (c_+seed) % 3 == 1; fu, fv = CLEAN[(c_+seed) % 3]; u0 = pts[js[0]*(n+1)][2]; big = .09/(math.tau*r)
            mapped = [(fu+v*big*.5, 1-fv+(u-u0)*big*.5) if whole else (u*.55+sx+c_*.37, -v*.55+sy+c_*.61) for u, v in uvs[js[0]*(n+1):(js[-1]+2)*(n+1)]]; o_ = js[0]*(n+1)
            faces(PAINT, pts[o_:(js[-1]+2)*(n+1)], [(j*(n+1)+i-o_, j*(n+1)+i+1-o_, (j+1)*(n+1)+i+1-o_, (j+1)*(n+1)+i-o_) for j in js for i in range(n)], True, cols[o_:(js[-1]+2)*(n+1)], mapped)
def hoopy(x, y, z, r):
    if far(): return
    with spot((x, y-.06, z), 'Y'): tint(.55, '5c3a2c'); rev(PAINT, [(0, r-.03), (0, r+.05), (.12, r+.05), (.12, r-.03)], 30)
def placed_wheel(r, z):
    with placed(Matrix.Translation(V((0, 0, z)))): tint(.9, 'a5382c'); handwheel(r, 5, PAINT, .025)
def duct_(side, a, b, c, r, hue):
    """The short thick pipe that brings the hot gas from the furnace to the exchanger."""
    pipe([a, b, c] if c else [a, b], r, hue, bend=r*1.3, n=20); far() or [collar(V(a)+V((.15, 0, 0)), (1, 0, 0), r, SEAM if G == 1 else FLANGE, 1.35, .10), collar(V(c)+UP*.05 if c else V(b)-V((.15, 0, 0)), UP if c else (1, 0, 0), r, SEAM if G == 1 else FLANGE, 1.35, .10)]


# ------------------------------------------------------------------ grade 2
def ribbed_box(x0, x1, y0, y1, z0, z1, cols, rows):
    """Even panels of welded plate between a grid of dark ribs, a purple stripe at foot and top."""
    tint(.4, DARKP); block(x0, x1, y0, y1, z0, z1); lo, hi = z0+.95, z1-.95; f = .07
    for n, (side, x, y, w) in enumerate(walls(x0, x1, y0, y1)):
        with on(side, x, y):
            for i in range(cols):
                u0, u1 = w*i/cols, w*(i+1)/cols; [plate(u0, u1, a, b, .04, PLUM, n*50+i*3+k) for k, (a, b) in enumerate(((z0, lo), (hi, z1)))]; [plate(u0, u1, lo+(hi-lo)*j/rows, lo+(hi-lo)*(j+1)/rows, .03, HOT, n*77+i*9+j) for j in range(rows)]
            tint(.75, DARKP)
            for i in range(cols+1): u = w*i/cols; bar(PAINT, (u, z0-.2, f), (u, z1+.1, f), .15 if i % cols else .26, .16)
            for v, t in [(z0-.05, .26), (lo, .12), (hi, .12), (z1+.02, .24)]+[(lo+(hi-lo)*j/rows, .12) for j in range(1, rows)]: bar(PAINT, (-f, v, f), (w+f, v, f), .15, t)
            if near(): tint(.45); [box(IRON, (w*i/cols+s*.05, v, f+.09), (.05, .05, .03)) for i in range(cols+1) for v in (lo, hi) for s in (-1, 1)]
def g2():
    x0, x1, z0, z1, S = 1.6, 9.6, 3., 11., 8.; ground([((5.6, 6), 5, .4), ((5.6, 17), 5, .4), ((13.2, 6), 4, .4), ((17.6, 8), 3, .4), ((13, 17), 4, .4)]); R_ = DARKP; zr = z1+1.75
    for n, y0 in enumerate((1.9, 13.1)):
        y1 = y0+S
        for x in (x0+.4, 5.6, x1-.4):
            for y in (y0+.4, (y0+y1)/2, y1-.4): tint(.7, DARKP); ibeam(PAINT, (x, y, T), (x, y, z0), .34, .32, .05); tint(.74); box(CON, (x, y, .28), (.75, .75, .28))
        ribbed_box(x0, x1, y0, y1, z0, z1, 4, 3); tint(.62, HOT); block(x0, x1, y0, y1, z1, z1+.10); roof_tubes((2.6, 4.5, 6.4, 8.2), y0+1., y1-.7, z1+.10, 1.65, 10, .32)
        header(2.05, 9.25, y0+1., zr, .44, None, (2.6, 4.5, 6.4, 8.2), .32, z1+.10, (3.55, 7.3)); branch((8.9, 3.55)[n], y0+1., zr, (.28, .24)[n], .44, R_, STEELP)
        deck(x0-.95, x0, y0-.2, y1+.2, z1+.08, 'SNW'); tint(.6, DARKP); far() or [bar(PAINT, (x0, y, z1-.9), (x0-.9, y, z1), .08) for y in (y0+.4, y0+4., y1-.4)]; ex = x1+.12
        if n: fence([(x0, y0-.12, z1+.1), (4.5, y0-.12, z1+.1)]); fence([(5.9, y0-.12, z1+.1), (ex, y0-.12, z1+.1), (ex, y0+3.75, z1+.1)]); fence([(ex, y0+4.45, z1+.1), (ex, y1+.12, z1+.1), (x0, y1+.12, z1+.1)])
        else: fence([(x0, y0-.12, z1+.1), (ex, y0-.12, z1+.1), (ex, y0+3.75, z1+.1)]); fence([(ex, y0+4.45, z1+.1), (ex, y1+.12, z1+.1), (5.9, y1+.12, z1+.1)]); fence([(4.5, y1+.12, z1+.1), (x0, y1+.12, z1+.1)])
        with on('E', x1, y0): [fire_door(u, z0+1.75, .55) for u in (1., 5., 7.)]
        if not far(): [tube(PAINT, [(x, y, 1.75), (x, y, z0)], .22, 12) for x in (3.4, 7.6) for y in (y0+2., y0+6.)]; [pipe([(x, y0+1.4, 1.75), (x, y1-1.4, 1.75)], .13, YELLOW) for x in (3.4, 7.6)]; pipe([(3.4, y0+4., 1.75), (7.6, y0+4., 1.75)], .13, YELLOW)
        climb(x1+.10, y0+4.1, T, z1+.1, 'E')
        # Its exchanger: hot gas into the pale upper shell, on into the purple one below, out by the yellow pipe.
        xc = 13.; a = y0+.5; vessel((xc, a, 2.35), 7.8, 1.3, PLUM, 'Y', feet=(.18, .82), seed=4+n); vessel((xc, a+.2, 5.55), 7.4, 1.12, STEELP, 'Y', feet=(), seed=8+n)
        for y in (y0+2.0, y0+6.4):
            tint(.7, DARKP); [bar(PAINT, (q, y, T), (q, y, 4.75), .24) for q in (xc-1.62, xc+1.62)]; bar(PAINT, (xc-1.75, y, 4.55), (xc+1.75, y, 4.55), .28, .34); block(xc-.8, xc+.8, y-.16, y+.16, 4.6, 5.0); [box(CON, (q, y, .25), (.55, .55, .2)) for q in (xc-1.62, xc+1.62)]
        for y in (y0+3.2, y0+5.2): far() or pipe([(xc, y, 3.55), (xc, y, 4.55)], .24, STEELP)
        duct_('E', (x1+.05, y0+2.9, 5.55), (xc-1.05, y0+2.9, 5.55), None, .62, STEELP)
    deck(4.6, 5.8, 9.9+.1, 13.0, z1+.08, 'EW'); tint(.7, DARKP); [bar(PAINT, (x, 9.9, z1-.05), (x, 13.1, z1-.05), .10, .18) for x in (4.65, 5.75)]
    tint(.95, STEELP); block(4.6, 6.6, 9.9, 13.1, 4., 5.9, ZINC); far() or [(tint(.7, STEELP), block(4.52, 6.68, y-.06, y+.06, 3.92, 5.98, ZINC)) for y in (10.4, 11.5, 12.6)]
    # Gas in along the front to both roofs.
    edge(0, IN_Y, -1, .28, R_); pipe([(.70, IN_Y, LOW), (8.9, IN_Y, LOW), (8.9, IN_Y, zr), (8.9, 2.9-.70, zr)], .28, R_, bend=.68, ends=False); [foot(x, IN_Y, LOW-.28) for x in (1.9, 5., 7.8)]; valve((3.4, IN_Y, LOW+.1), (0, 0, 1), .30, .5); far() or [(tint(.6, DARKP), bar(PAINT, (8.9, IN_Y, q), (8.9, 1.9, q), .10, .12), collar((8.9, IN_Y, q), UP, .28, DARKP, 1.25, .08)) for q in (4., 7., 10.)]
    pipe([(1.0, IN_Y, LOW), (1.0, 11.5, LOW), (3.55, 11.5, LOW), (3.55, 11.5, zr), (3.55, 14.1-.70, zr)], .24, R_, bend=.65, ends=False); valve((1., 6., LOW+.1), (0, 0, 1), .27, .44); far() or [(tint(.6, DARKP), bar(PAINT, (3.55, 11.5, q), (3.55, 13.1, q), .10, .12), collar((3.55, 11.5, q), UP, .24, DARKP, 1.25, .08)) for q in (4.5, 8.5)]
    # One chimney for both.
    s = (5.7, 23.45); tint(.95, CREAM); block(4.1, 7.3, 21.1, 22.8, 5.2, 8.8); far() or [(tint(.7, DARKP), [bar(PAINT, (4.05, 21.7, z), (7.35, 21.7, z), .12) for z in (5.2, 8.8)])]
    with here(*s):
        tint(.74); rev(CON, [(T, 2.2), (.5, 2.2), (.5, 0)], 40); r = lambda z: 1.5 if z < 3 else 1.5-.36*(z-3)/21; Z = [.5, 3., 6., 9., 12., 15., 18., 20.6, 23.]; e = random.Random(4)
        for a, b in zip(Z, Z[1:]): hue = PLUM if a in (6., 20.6) else CREAM; c = lin(hue, e.uniform(.95, 1.02)); rev(PAINT, [(a, r(a)), (a+(b-a)*.12, r(a+(b-a)*.12)), (b, r(b))], 44, [blend(c, STAIN, .10), c, c]); tint(.8, hue); far() or rev(PAINT, [(b-.05, r(b)), (b-.05, r(b)+.04), (b+.05, r(b)+.04), (b+.05, r(b))], 44)
        tint(1., CREAM); rev(PAINT, [(23., r(23)), (23.9, r(23.9)), (23.98, r(23.9)+.06), (23.98, r(24)-.12)], 44); tint(.14); rev(BLACK, [(23.98, r(24)-.12), (20., r(24)-.12), (20., 0)], 32); walkway(r(17.), 17., None, 16)
    climb(s[0], s[1]-1.30, 9., 17., 'S'); climb(s[0]-1.08, s[1], 17.2, 23., 'W')
    # The frame with steam drum and fans; underneath, pumps, the condensate tank and its valves.
    fx, fy, fz = (16.3, 19.), (4.2, 12.2, 20.2), 9.
    for y in fy:
        for x in fx: tint(.66, DARKP); ibeam(PAINT, (x, y, T), (x, y, fz-.1), .36, .34, .05); tint(.74); box(CON, (x, y, .28), (.8, .8, .28))
        tint(.62, DARKP); bar(PAINT, (fx[0], y, fz-.3), (fx[1], y, fz-.3), .26, .34); far() or [bar(PAINT, a, b, .12) for a, b in (((fx[0], y, .8), (fx[1], y, 4.6)), ((fx[1], y, .8), (fx[0], y, 4.6)), ((fx[0], y, 4.9), (fx[1], y, 8.6)), ((fx[1], y, 4.9), (fx[0], y, 8.6)), ((fx[0], y, 4.75), (fx[1], y, 4.75)))]
    for x in fx: tint(.62, DARKP); bar(PAINT, (x, fy[0], fz-.3), (x, fy[2], fz-.3), .24, .34); far() or [bar(PAINT, (x, a, 5.6), (x, a+s_*2.4, 8.7), .12) for a, s_ in ((4.2, 1), (12.2, -1), (12.2, 1), (20.2, -1))]
    deck(15.75, 19.55, 3.5, 21., fz, 'SENW'); vessel((17.65, 4.4, 10.75), 10.8, 1.15, STEELP, 'Y', feet=(), seed=5)
    for y in (6.2, 13.2): tint(.7, DARKP); block(16.85, 18.45, y-.16, y+.16, fz, 9.95)
    tint(.55); block(16.45, 18.85, 15.9, 20.7, 9.35, 9.75, ZINC); tint(.95, STEELP); block(16.4, 18.9, 15.85, 20.75, 9.75, 10.2, PAINT); tint(.7, DARKP); [block(x, x+.14, y, y+.14, fz, 9.4) for x in (16.5, 18.65) for y in (16., 20.5)]; [fan_case_on(*f) for f in fans()]
    for y in (5.6, 8.6, 14.4): pipe([(13.7, y, 6.3), (15.2, y, 6.9), (15.2, y, 10.9), (16.6, y, 10.9)], .17, STEELP, bend=.5)
    for y, hue in ((6.6, '3f5f78'), (10.2, '3f5f78')): pump(17.55, y, math.pi/2, 1.05, hue); far() or [pipe([(16.4, y, 1.03), (14.1, y, 1.7)], .18, PLUM), pipe([(16.55, y, 1.7), (16.55, y, 7.6), (17.65, y, 7.6), (17.65, y, 9.7)], .13, STEELP, bend=.3), valve((16.55, y, 3.2), (1, 0, 0), .2, .32)]
    vessel((17.65, 14.3, 1.9), 4.9, .95, CREAM, 'Y', seed=7); far() or [pipe([(17.65, 18.2, 2.8), (17.65, 18.2, 9.4)], .13, STEELP), gauge((18.62, 16., 2.1), 'X', .16)]; climb(19., 21.15, T, fz, 'N'); yellow_out(13., 3.4, 6.55, .36, .95)
    cabinets(14.6, 19., 23.4, 24.8, 2.6, 3, CREAM)
    with here(9.0, 22.): transformer('8b9294')
    [lamp(x, y, z) for x, y, z in ((.75, 9.8, z1), (.75, 21., z1), (15.9, 3.7, fz), (15.9, 20.8, fz), (19.4, 12.2, fz))]
    if near(): tint(.6); bar(ZINC, (15.5, 23.6, 3.1), (15.5, 20.2, 3.1), .34, .07); bar(ZINC, (15.5, 20.2, 3.1), (15.5, 4.2, 3.1), .34, .07); tint(.25); [bar(BLACK, (15.5+q, 23.6, 3.18), (15.5+q, 4.3, 3.18), .06) for q in (-.1, 0, .1)]; tint(.6, DARKP); [bar(PAINT, (15.5, y, 3.0), (16.3, y, 3.0), .10) for y in fy]; [bar(ZINC, (15.5+q, 23.6, 2.6), (15.5+q, 23.6, 3.14), .05) for q in (-.16, .16)]


# ------------------------------------------------------------------ grade 3
def mirror(q, mid, z0, z1):
    """What a flat steel plate throws back: dark ground low down, a bright skyline, then sky; each way it can face has a strength of its own."""
    N_ = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); a = math.atan2(N_.y, N_.x); face = .86+.30*math.cos(2*a+.9)+.14*math.cos(4*a)
    if abs(N_.z) > .2: return [face*(1.02+.34*(p.z-z0)/max(.1, z1-z0)) for p in q]
    return [face*(.56+.80*max(0, min(1, ((p.z-z0)/max(.1, z1-z0)-.12)/.5))**1.6) for p in q]
def loft(x0, x1, y0, y1, cut, levels, m, hue, v=1., skin=(2.4, 1.6, .55, 0), skip=(), seed=1, lids=()):
    """A closed body whose upright corners are cut off; `levels` are (height, how far it is drawn in). Its sides are fitted plates with fine joints."""
    def line(z, q): a, b, e, f = x0+q, x1-q, y0+q, y1-q; k = max(.05, cut-q*.35); return [V(p) for p in ((a+k, e, z), (b-k, e, z), (b, e+k, z), (b, f-k, z), (b-k, f, z), (a+k, f, z), (a, f-k, z), (a, e+k, z))]
    rows = [line(*q) for q in levels]; e = random.Random(seed); mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2)); base = lin(hue, v); z0, z1 = levels[0][0], levels[-1][0]; soft = lambda z: .93+.09*(z-z0)/max(.1, z1-z0)
    def put(q, k=1., mat=None):
        k = list(k) if isinstance(k, (list, tuple)) else [k]*len(q)
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q, V((0, 0, 0)))/len(q)-mid) < 0: q, k = q[::-1], k[::-1]
        t = mirror(q, mid, z0, z1) if m == STAINLESS else [soft(p.z) for p in q]; faces(mat or m, q, [tuple(range(len(q)))], False, [[min(1., x*w*t_) for x in base] for t_, w in zip(t, k)])
    for n, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(8):
            if (n, i) in skip: continue
            q = [lo[i], hi[i], hi[(i+1) % 8], lo[(i+1) % 8]]; flat = abs(levels[n][0]-levels[n+1][0]) < .02
            if far() or not skin or flat: put(q, 1. if not flat else .8); continue
            fab.plates(q, mid, put, skin, e); [fab.lid(q, mid, put, h[2:]) for h in lids if h[:2] == (n, i)] if near() else None
    'top' in skip or put(rows[-1], 1.02); 'foot' in skip or put(rows[0], .5); return rows
def trim(rows, w=.13, hue='b9bebf', m=STAINLESS, ends=(True, True)):
    """Narrow steel strips over the edges of a loft."""
    tint(.95, hue); k = 4 if not far() else 0; pairs = list(zip(rows, rows[1:])); [bar(m, a[i], b[i], w) for a, b in pairs for i in range(8) if not far() or i % 2]
    for line, yes in ((rows[0], ends[0]), (rows[-1], ends[1])): yes and [bar(m, line[i], line[(i+1) % 8], w) for i in range(8)]
def glass(side, x, y, z, w, h, inside):
    """A long window let into a wall: dark behind, `inside` drawn in the gap, a pane and a steel frame in front."""
    with on(side, x, y, z):
        tint(.35, DARKP); box(BLACK, (w/2, h/2, .03), (w, h, .03)); inside(); tint(.9, INOX); [bar(STAINLESS, a, b, .09, .16) for a, b in (((0, 0, .08), (w, 0, .08)), ((w, 0, .08), (w, h, .08)), ((w, h, .08), (0, h, .08)), ((0, h, .08), (0, 0, .08)))]; tint(1.); far() or faces(PANE, [(0, 0, .13), (w, 0, .13), (w, h, .13), (0, h, .13)], [(0, 1, 2, 3)])
def flames(n, w, h):
    def draw(): tint(1.); [box(MELT, (w*(i+.5)/n, h*.5, .055), (w/n*.62, h*.62, .03)) for i in range(n)]
    return draw
def dials(w, h):
    def draw():
        tint(.45, '7f8a90'); box(PAINT, (w/2, h*.3, .055), (w*.96, h*.34, .03)); e = random.Random(3); n = round(w/.42)
        if near(): [(tint(1.3, e.choice(('7fa89c', 'a8a590', '9a6a3a'))), box(PAINT, (w*(i+.5)/n, h*.66, .06), (.16, .12, .03))) for i in range(n) if e.random() < .45]
    return draw
def bright(rings, hue=None, v=1., n=48, turn=.5):
    """A round body in brushed steel: it mirrors sky and ground in soft upright bands, which the flat light of the game would not show."""
    n = max(8, round(n*g.DETAIL[g.LOD][1])); c = lin(hue or 'b6bcbe', v); A_ = [math.tau*i/n for i in range(n+1)]; tone = [.36+1.75*max(0, math.cos(a-turn+1.95))**22+.9*max(0, math.cos(a-turn+1.2))**70+1.3*max(0, math.cos(a-turn+.2))**14+1.4*max(0, math.cos(a-turn-2.2))**14+1.2*max(0, math.cos(a-turn+3.4))**18 for a in A_]
    for (z0, r0), (z1, r1) in zip(rings, rings[1:]): faces(STAINLESS, [(r*math.cos(a), r*math.sin(a), z) for z, r in ((z0, r0), (z1, r1)) for a in A_], [(i, i+1, n+2+i, n+1+i) for i in range(n)], True, [[min(1., x*t) for x in c] for _ in (0, 1) for t in tone], [(a*R_*.4, z*.4) for z, R_ in ((z0, r0), (z1+(.0 if abs(z1-z0) > .01 else abs(r1-r0)), r0)) for a in A_])
def can(x, y, R, z0, h, bands, seed, nozzle=.24, foot_=.35):
    """An upright pressure vessel in stainless steel on a flared skirt; `bands` are purple."""
    e = random.Random(seed); n = 48
    with here(x, y):
        tint(.76); rev(CON, [(T, R+.36), (T+.14, R+.36), (T+.14, 0)], n); tint(.80, STEELP); rev(ZINC, [(T+.14, R+.26), (T+.34, R+.26), (T+.62, R+.02), (z0, R)], n); near() and [box(IRON, polar(R+.18, math.tau*i/16, T+.38), (.09, .09, .10), math.tau*i/16) for i in range(16)]
        hi = h; Z = sorted({z0, hi, *(b for b, _ in bands), *(b+k for b, k in bands)}); base = STEELP
        for a, b in zip(Z, Z[1:]):
            purple = any(abs(a-q) < .01 for q, _ in bands); hue = PLUM if purple else base; k = 1 if purple or far() else max(1, round((b-a)/1.8))
            for i in range(k): c = lin(hue, e.uniform(.93, 1.02)); u, w = a+(b-a)*i/k, a+(b-a)*(i+1)/k; o = .018 if purple else 0; rev(PAINT, [(u, R), (u, R+o), (w, R+o), (w, R)], n, [c]*4) if purple else bright([(u, R), (w, R)], None, e.uniform(.95, 1.02), n); tint(.62, base); near() and not purple and rev(ZINC, [(w-.02, R), (w-.02, R+.012), (w+.02, R+.012), (w+.02, R)], n)
        rise = R*.52; bright([(hi+rise*math.sin(t*math.pi/16), R*math.cos(t*math.pi/16)) for t in range(9)], None, 1., n)
        if not far(): tint(.8, STEELP); rev(ZINC, [(hi-.10, R), (hi-.10, R+.07), (hi+.04, R+.07), (hi+.04, R)], n); collar((0, 0, hi+rise+.12), UP, nozzle, STEELP, 1.6, .06)
    return h+R*.52
def g3():
    x0, x1, y0, y1, cut = 1.2, 11.2, 4.6, 20.6, 1.3; ground([((6, 12), 7, .3), ((16, 8), 5, .3), ((15, 22), 4, .3)]); red = dict(m=COAT, hue=HOT); inox = dict(m=STAINLESS, hue=INOX)
    loft(x0+1., x1-1., y0+1., y1-1., .8, [(T, 0), (1.9, 0)], COAT, '8d9392', .9); loft(x0, x1, y0, y1, cut, [(1.7, 1.1), (3.1, 0)], COAT, '8d9392', .8, None)
    body = loft(x0, x1, y0, y1, cut, [(3.5, 0), (12.0, 0)], **red, skin=(3.35, 4.3, .6, .05), seed=4, lids=((0, 2, .60, .68, .60, .74), (0, 0, .70, .85, .55, .68))); slopes = loft(x0, x1, y0, y1, cut, [(12.4, 0), (15.2, 2.2)], m=COAT, hue='7c2a1b', v=.9, skin=(3.35, 5., .6, .05), seed=7)
    for a, b, hue, m, o in ((3.1, 3.5, INOX, STAINLESS, .10), (3.5, 4.6, PLUM, COAT, .05), (10.8, 12.0, PLUM, COAT, .05), (12.0, 12.4, INOX, STAINLESS, .12)): loft(x0-o, x1+o, y0-o, y1+o, cut, [(a, 0), (b, 0)], m, hue, 1., None if m == STAINLESS else (3.35, 2., .6, 0))
    trim(slopes, .13, ends=(False, True)); w = .24
    for i in range(1, 5):           # flush straps up the long walls and over the shoulders
        y = y0+cut+(y1-y0-2*cut)*i/5
        for x, s in ((x0, -1), (x1, 1)): tint(.92, INOX); bar(STAINLESS, (x+s*.03, y, 4.6), (x+s*.03, y, 10.8), .10, w) if far() else block(min(x, x+s*.06), max(x, x+s*.06), y-w/2, y+w/2, 4.6, 10.8, STAINLESS); bar(STAINLESS, (x+s*.02, y, 12.4), (x-s*2.17, y, 15.2), .16, .10)
    for x in (4.5, 7.9): tint(.92, INOX); block(x-w/2, x+w/2, y0-.06, y0, 4.6, 10.8, STAINLESS); block(x-w/2, x+w/2, y1, y1+.06, 4.6, 5.6, STAINLESS); bar(STAINLESS, (x, y0-.02, 12.4), (x, y0+2.17, 15.2), .16, .10)
    glass('S', 4.75, y0, 6.1, 2.9, .95, flames(4, 2.9, .95)); [glass('E', x1, y, 6.1, 2.2, .95, flames(3, 2.2, .95)) for y in (8.7, 14.2)]; [glass('W', x0, y, 6.1, 2.2, .95, flames(3, 2.2, .95)) for y in (10.9, 16.6)]
    # The hood: closed plates, with the tubes in sight behind one long window.
    a0, a1, b0, b1 = 3.7, 8.7, 7., 18.2; tint(.5); loft(x0+1.75, x1-1.75, y0+1.75, y1-1.75, .7, [(15.12, 0), (15.28, 0)], ALLOY, '7d8486', .8, None); fence([(3.1, 12.8, 15.28), (3.1, 18.1, 15.28), (4.0, 18.75, 15.28), (8.3, 18.75, 15.28), (9.3, 18.1, 15.28), (9.3, 7.3, 15.28), (8.3, 6.45, 15.28), (4.0, 6.45, 15.28), (3.1, 7.4, 15.28), (3.1, 12.0, 15.28)])
    hood = loft(a0, a1, b0, b1, .8, [(15.25, 0), (16.2, 0), (18.0, 1.0)], **inox, skip=((1, 2),), seed=9, skin=(2.4, 2.2, .5, 0)); trim(hood[1:], .11); loft(a0-.04, a1+.04, b0-.04, b1+.04, .8, [(15.55, 0), (15.95, 0)], COAT, PLUM, 1., None)
    s = lambda t, y, o=0.: V((a1-1.0*t+o*.874, y, 16.2+1.8*t+o*.486)); lo, hi = hood[1][2].y, hood[1][3].y; lo2, hi2 = hood[2][2].y, hood[2][3].y
    def strip(t0, t1, y0_, y1_, o, m, hue, v=1.): tint(v, hue); faces(m, [s(t0, y0_, o), s(t0, y1_, o), s(t1, y1_, o), s(t1, y0_, o)], [(0, 1, 2, 3)])
    ya, yb = lo+.45, hi-.45; strip(0, .10, lo, hi, 0, STAINLESS, INOX, .8); strip(.90, 1., lo, hi, 0, STAINLESS, INOX, 1.05); strip(.1, .9, lo, ya, 0, STAINLESS, INOX, .9); strip(.1, .9, yb, hi, 0, STAINLESS, INOX, .9); strip(.02, .98, ya-.2, yb+.2, -.42, BLACK, DARKP, .5)
    n = 17 if not far() else 9
    for k in range(n): y = ya+.3+(yb-ya-.6)*k/(n-1); tint(1. if k % 2 else .85, STEELP); tube(ZINC, [s(.08, y, -.18), s(.92, y, -.18)], .14, 12 if near() else 7)
    tint(1., '9a5a3a'); far() or tube(ZINC, [s(.5, ya, -.33), s(.5, yb, -.33)], .10, 8); tint(1.); far() or faces(PANE, [s(.1, ya, .02), s(.1, yb, .02), s(.9, yb, .02), s(.9, ya, .02)], [(0, 1, 2, 3)]); tint(.95, INOX); [bar(STAINLESS, s(*p, .03), s(*q, .03), .12) for p, q in (((.1, ya), (.1, yb)), ((.9, ya), (.9, yb)), ((.1, ya), (.9, ya)), ((.1, yb), (.9, yb)))]; far() or [bar(STAINLESS, s(.1, ya+(yb-ya)*q/3, .03), s(.9, ya+(yb-ya)*q/3, .03), .06) for q in (1, 2)]
    if not far(): a, b = V((x0+.03, 12.4, 12.45)), V((x0+2.15, 12.4, 15.3)); w_ = V((0, .26, 0)); tint(.9, YELLOW); [bar(PAINT, a+w_*q+UP*.12, b+w_*q+UP*.12, .06) for q in (-1, 1)]; [bar(PAINT, a.lerp(b, (i+.5)/10)+w_+UP*.12, a.lerp(b, (i+.5)/10)-w_+UP*.12, .04) for i in range(10)]
    # Heat recovery, and the chimney on top of it.
    r_ = loft(2.8, 9.6, 20.3, 25.6, .9, [(T, .5), (1.6, .5), (2.4, 0), (10.8, 0), (13.4, 1.5)], **inox, seed=12, lids=((2, 2, .2, .5, .3, .45), (2, 5, .55, .75, .2, .32))); trim(r_[2:], .11, ends=(False, True)); loft(2.75, 9.65, 20.25, 25.65, .9, [(4.0, 0), (5.1, 0)], COAT, PLUM, 1., None)
    c = (6.2, 22.95)
    with here(*c):
        r = lambda z: 1.5 if z < 13.4 else 1.5-.3*min(1, (z-13.4)/1.6) if z < 15 else 1.2-.12*(z-15)/15; Z = [13.2, 15., 17.4, 19.8, 22.2, 24.6, 26.2, 29.]; e = random.Random(6)
        for a, b in zip(Z, Z[1:]): purple = a == 26.2; q = lin(PLUM if purple else INOX, e.uniform(.92, 1.02)); rev(COAT, [(a, r(a)), (b, r(b))], 48, [q, q]) if purple else bright([(a, r(a)), (b, r(b))], None, e.uniform(.95, 1.02)); tint(.66, INOX); far() or rev(STAINLESS, [(b-.04, r(b)-.01), (b-.04, r(b)+.035), (b+.04, r(b)+.035), (b+.04, r(b)-.01)], 48)
        tint(1., INOX); rev(STAINLESS, [(29., r(29)), (29.9, r(29.9)), (29.98, r(29.9)+.05), (29.98, r(30)-.10)], 48); tint(.14); rev(BLACK, [(29.98, r(30)-.10), (26., r(30)-.10), (26., 0)], 32); walkway(r(18.), 18.3, None, 12); walkway(r(22.), 22.6, None, 12)
    climb(c[0]+1.22, c[1], 13.4, 18.3, 'E', hue=GREYP); climb(c[0]+1.18, c[1], 18.6, 22.6, 'E', hue=GREYP); [lamp(*p) for p in ((3.1, 6.6, 15.28), (3.1, 18.6, 15.28), (9.3, 18.4, 15.28))]
    # Three tanks clean the gas before the fire: in at the foot of the first, over the top, into the furnace.
    X = (2.1, 5.55, 9.); zt = 10.; edge(0, IN_Y, -1, .28, STEELP); pipe([(.70, IN_Y, LOW), (1.4, IN_Y, LOW)], .28, STEELP, ends=False)
    for i, (x, h) in enumerate(zip(X, (7.75, 7.75, 6.3))):
        top = can(x, 2.05, 1.45, 1.7, h, ((1.9, .85), (h-1.5, .85)), 20+i)
        with here(x, 2.05): manway(1.45, math.radians(-68), 4.1, .60)
        pipe([(x, 2.05, top+.1), (x, 2.05, zt)] if i == 1 else [(x, 2.05, top+.1), (x, 2.05, zt), (X[1], 2.05, zt)], .24, STEELP, bend=.55)
    pipe([(4., 2.05, zt), (4., y0+.05, zt)], .26, STEELP); far() or collar((4., y0-.08, zt), (0, 1, 0), .26, STEELP, 1.6)
    for a in X[:2]: pipe([(a+1.3, 1.5, LOW+.3), (a+2.1, 1.5, LOW+.3)], .2, STEELP, ends=False); valve((a+1.72, 1.5, LOW+.35), (0, 0, 1), .22, .36)
    # The exchanger lies open under its housing; the housing holds the second shell, the steam drum and the fans.
    duct_('E', (x1+.05, 7.0, 7.4), (13.1, 7.0, 7.4), None, .85, STEELP); vessel((16., 3.3, 2.55), 17.2, 1.62, PLUM, 'Y', feet=(.12, .5, .88), seed=3)
    with spot((16., 3.36, 2.55), '-Y'): far() or (tint(.8, PLUM), rev(PAINT, [(0, 1.05), (.14, 1.05), (.22, .9), (.36, 0)], 32), bolts(.15, .98, 20, .06))
    for y in (6., 12., 18.):
        for x in (13.6, 18.55): loft(x-.32, x+.32, y-.32, y+.32, .12, [(T, 0), (5.6, 0)], COAT, '9a9f9e', .95, None); tint(.76); block(x-.55, x+.55, y-.55, y+.55, T, .34, CON)
    H = (12.9, 19.45, 3.8, 20.4); house = loft(*H, 1., [(5., .7), (5.9, 0), (9.2, 0), (11., 1.3)], **inox, seed=15, skin=(2.6, 1.9, .55, .03), lids=((1, 2, .06, .13, .30, .62), (1, 2, .90, .96, .30, .62), (1, 0, .30, .62, .2, .5))); trim(house[1:], .11, ends=(True, True)); loft(H[0]-.05, H[1]+.05, H[2]-.05, H[3]+.05, 1., [(8.3, 0), (9.0, 0)], COAT, PLUM, 1., None); glass('E', H[1], 6.9, 6.7, 10.2, .85, dials(10.2, .85))
    vessel((14.95, 5.4, 12.15), 13., .92, STEELP, 'Y', feet=(), seed=6)
    with spot((14.95, 5.4, 12.15), 'Y'): [bright([(a, .932), (b, .932)], None, v_) for a, b, v_ in ((.62, 3.2, 1.), (3.2, 5.8, .95), (5.8, 8.4, 1.02), (8.4, 12.38, .97))]
    [(tint(.6, DARKP), block(14.45, 15.45, y-.15, y+.15, 10.98, 11.5)) for y in (7.4, 11.9, 16.4)]; [fan_case_on(*f) for f in fans()]
    for y in (7.4, 16.6): pipe([(16., y, 3.95), (16., y, 5.2)], .5, STEELP)
    for y in (9.4, 14.6): far() or [pipe([(17.4, y, 3.2), (18.9, y, 3.2), (18.9, y, 5.6)], .16, STEELP, bend=.4), pipe([(14.95, y, 10.6), (14.95, y, 11.4)], .18, STEELP)]
    yellow_side(16.2)
    # Cables, sample lines and drains.
    if not far():
        for i, x in enumerate((9.35, 9.5, 9.65)): tint(.8, INOX); tube(ZINC, [(x, y0-.14, .5), (x, y0-.14, 9.4)], .045, 6)
        tint(.6, DARKP); [bar(PAINT, (9.2, y0-.1, z), (9.8, y0-.1, z), .05, .10) for z in (1.6, 3.4, 5.2, 7., 8.8)]; tint(.95, GREYP); box(COAT, (9.5, y0-.16, 9.7), (.75, .34, .9))
        for z, x_ in ((5.2, 19.0), (5.45, 19.15)): tint(.85, STEELP); tube(ZINC, [(x_, 5.4, z-.3), (x_, 19.4, z-.3), (x_-.2, 20.9, z-.3), (18.2, 22.1, z-.3)], .07, 8, .4)
        for y in (7.6, 10.4, 13.4, 16.2): pipe([(17.55, y, 1.9), (19.0, y, 1.9), (19.0, y, .5), (19.0, y+.9, .5)], .11, STEELP, bend=.25); valve((19.0, y, 1.2), (1, 0, 0), .16, .28); tint(.7); box(CON, (19.0, y+.5, .24), (.4, 1., .18))
        for x in X: pipe([(x+.95, .98, 1.5), (x+1.3, .6, 1.5), (x+1.3, .6, .4)], .08, STEELP, bend=.15); valve((x+1.3, .6, 1.05), (0, -1, 0), .11, .2); gauge((x+.2, .56, 5.6), '-Y', .15)
        climb(x0-.02, 12.4, T, 12.4, 'W', hue=GREYP)
    # The process column takes water and heavy gas out; what boils off turns liquid in the small drum beside it.
    C, R = (17.4, 23.3), 1.45; can(*C, R, 1.6, 12.6, ((4.7, .9), (8.6, .9), (11.5, .7)), 31, .32)
    with here(*C): [walkway(R, z, None, 12) for z in (4.1, 7.9, 11.2)]; [manway(R, math.radians(a), z, .5) for a, z in ((-35, 6.4), (-35, 10.2), (120, 3.2))]
    pipe([(*C, 13.35), (C[0], C[1], 14.6), (14.3, C[1], 14.6), (14.3, C[1], 2.6)], .32, STEELP, bend=.8); far() or [(tint(.6, DARKP), bar(PAINT, (14.3, C[1], q), (C[0]-R+.05, C[1], q), .10, .12)) for q in (3.4, 6.6, 9.9)]
    vessel((10.6, 23.3, 1.75), 4.9, .85, PLUM, 'X', seed=8); pipe([(17.4, 20.2, 6.), (17.4, 21.9, 6.)], .26, STEELP); climb(C[0]+R, C[1], 1., 4.1, 'E'); climb(C[0]+R, C[1]-.0, 4.3, 7.9, 'E'); climb(C[0]+R, C[1], 8.1, 11.2, 'E')
    for x in (11.4, 13.2): pump(x, 21.5, math.pi, .85, 'a3a5a1')
    far() or pipe([(12.3, 23.3, .95), (12.3, 23.3, .5), (12.3, 20.3, .5), (11.4, 20.3, .85)], .12, STEELP, bend=.25)
    deck(11.35, 12.75, 8.4, 19.2, 5.2, 'E'); climb(12.05, 19.2, T, 5.2, 'N', cage=False); tint(.6, DARKP); [bar(PAINT, (x1, y, 5.1), (12.75, y, 5.1), .10, .14) for y in (8.6, 11.4, 14.2, 17., 19.)]; [lamp(*p) for p in ((13.6, 4.8, 11.), (18.6, 19.4, 11.), (15.1, 25.4, T))]
def yellow_side(x):
    y = 3.86; z = 6.9; r = .42; pipe([(x, y+.1, z), (x, OUT_Y, z), (x, OUT_Y, LOW), (W-.70, OUT_Y, LOW)], r, YELLOW, bend=1., ends=False); edge(W, OUT_Y, 1, r, YELLOW); collar((x, y-.12, z), (0, 1, 0), r, YELLOW, 1.4, .10); [foot(q, OUT_Y, LOW-r) for q in (x+1.7, W-1.05)]


# ------------------------------------------------------------------
def fans(): return {1: [], 2: [(17.65, y, 10.2, 1.08) for y in (17.1, 19.5)], 3: [(17.05, 6.7+3.*i, 11., 1.02) for i in range(4)]}[G]
def fixed():
    with here(-W/2, -D/2): {1: g1, 2: g2, 3: g3}[G]()
def main(grade):
    setup(grade); parts = [('Steel', None, Matrix.Identity(4), fixed)]+[(f'ReformerFan{i}', None, Matrix.Translation(V((x-W/2, y-D/2, z+.32))), lambda r=r: blade(r*.93)) for i, (x, y, z, r) in enumerate(fans())]
    marks = {'Port_gas_in': (-W/2, IN_Y-D/2, PORT), 'Port_gas_out': (W/2, OUT_Y-D/2, PORT)}
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    fab.finishes(); export(parts, marks, (Path(q.output)/f'reformer_g{G}.glb').resolve(), Pictures(), (W/2, D/2), TOP[G]+.05)
if __name__ == '__main__': main(1)
