"""The grade 1 Process Tower on its 40 x 40 m plot: two riveted distillation towers, 50 m and 40 m tall, in one crude oil plant.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/process_tower_builder.py -- --output assets/buildings/draft_process_tower

After the owner's sizes (27 Dec 2026: towers 20 m and 15 m across) and the mockup docs/plans/process-tower-g1-mockup-2.jpg, without its water
box and brick hut, as the owner asked. Places and sizes come from docs/plans/process_tower_draft.py.

How it works. Crude comes in at the west edge, through a strainer and the charge pump, and is washed free of salt in the desalter between the
towers. It enters the big tower near its foot. Three cuts leave the big tower at three heights and three leave the small one; all six run over the
pipe rack to a row of valves on the west edge. Vapour leaves the domes, turns liquid in the two coolers in the north-east and gathers in the drums
beside them; pumps send part of it back up. The kettle boils the foot of the small tower. Hot products warm the crude in the four shells in
front. Salt water runs from the desalter into the pit, which skims off the oil. Nothing moves.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

T, HALF = .15, 20.
g.DETAIL = {'near': (0., 1.), 'medium': (.075, .5), 'far': (.15, .35)}
TEAL, CREAM, OXIDE, DARKP, STEELP, GREYP, SEAM = '546a64', '9a907d', '5e2c21', '3d4245', 'b4babb', '7c8383', '433f39'
CLEAN = [(0.061, 0.865), (0.045, 0.732), (0.271, 0.154), (0.084, 0.787), (0.85, 0.67), (0.334, 0.068), (0.24, 0.428)]   # patches of the paint's picture without a chip: the lower left corner, as parts of its width and height from the top left
A = dict(at=(11.4, 28.6), R=10., top=50., rise=8., pipe=.95, hue=TEAL, courses=(6, 6), stair=(-20, -145), seed=3)    # the big tower; its stair starts at -20 degrees and turns 145 to the west
B = dict(at=(31.1, 8.9), R=7.5, top=40., rise=6., pipe=.65, hue=CREAM, courses=(5, 5), stair=(-172, 145), seed=5)
FOOT, WALK, OUT = 4., .35, 1.25                  # top of the skirt; the walkway's inner and outer edge, measured from the shell
RACK, RX, RY = 5.2, (2.5, 19.), (6.4, 14.2)
PRODUCTS = [(13.4, STEELP), (12.6, OXIDE), (11.8, STEELP), (9.4, OXIDE), (8.6, STEELP), (7.8, DARKP)]; PIPE = .22
CRUDE_Y, LOW = 16.2, .65                         # where crude comes in, and the height of every mouth on the edge


def here(x, y, z=0., turn=0.): return placed(Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(turn, 4, 'Z'))
def block(x0, x1, y0, y1, z0, z1, m=PAINT):
    c, size = V(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)), (x1-x0, y1-y0, z1-z0)
    if m != PAINT: return box(m, c, size)
    o = V((23.5, 23.5, 32.)); GRAIN[0] = .05   # clean paint: drawn where the picture has no chips, then put in its place
    with placed(Matrix.Translation(-o)): box(m, c+o, size)
    GRAIN[0] = 1.
def polar(r, a, z=0.): return V((r*math.cos(a), r*math.sin(a), z))
def sizes(t): shell = t['top']-2.2*t['pipe']-.75; hi = shell-t['rise']; return hi, (FOOT, (FOOT+hi)/2, hi)   # where the dome begins; the three flanges


# ------------------------------------------------------------------ pipes
def collar(p, d, r, hue=SEAM, wide=1.42, t=.07):
    if far() or (r < .25 and not near()): return
    keep = TINT[:]; k = ZINC if hue == STEELP else PAINT
    with spot(p, d): tint(.8, hue); rev(k, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 16); tint(.5); near() and r > .4 and bolts(t+.01, r*(1+wide)/2, 10, .06)
    TINT[:] = keep
def pipe(pts, r, hue=None, m=PAINT, bend=None, v=.95, every=5.5, n=16, ends=True):
    """A pipe with a bolted joint near each bend and every few metres."""
    pts = [V(p) for p in pts]; bend = bend or r*2.4; m = ZINC if hue == STEELP else m; n = n if r > .3 else 12
    tint(v, hue) if hue else tint(v); tube(m, pts, r, n, bend) if r > .13 or not far() else None
    if far(): return
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = (b-a).length; d = (b-a).normalized(); lo = 0. if i == 0 else bend+.1; hi = L if i == len(pts)-2 else L-bend-.1
        if hi-lo < .9: continue
        k = max(1, round((hi-lo)/every)); [collar(a+d*(lo+(hi-lo)*q/k), d, r) for q in range(k+1) if ends or 0 < q < k or (q == 0 and i) or (q == k and i < len(pts)-2)]
def mouth(p, d, r, hue):
    """An open flange exactly on the edge of the plot."""
    p, d = V(p), V(d); m = ZINC if hue == STEELP else PAINT
    with spot(p-d*.06, d): tint(.9, hue); rev(m, [(-.06, r), (-.06, r*1.5), (.06, r*1.5), (.06, r*.84)], 18); tint(.12); rev(BLACK, [(.06, r*.84), (-.10, r*.84), (-.10, 0)], 18); tint(.5); near() and bolts(-.075, r*1.24, 8, .045)
def valve(p, away, r, s=.42):
    p, away = V(p), V(away); tint(.7, DARKP); box(PAINT, p, (s, s, s*1.1)); tint(.6); bar(IRON, p, p+away*(s*.5+.22), .06)
    with spot(p+away*(s*.5+.22), away): tint(1., 'a5382c'); far() and rev(PAINT, [(0, r), (.03, r), (.03, 0)], 10); far() or handwheel(r, 5, PAINT, .030)
def saddle(x, y, z, r, axis='X', top=None, w=.55, m=CON):
    """Two concrete feet under a lying shell; `x`, `y` give its middle and `axis` the way it lies."""
    d, e = (w, r*1.7) if axis == 'X' else (r*1.7, w); tint(.72); box(m, (x, y, (T+z-r*.62)/2), (d, e, z-r*.62-T)); tint(.5); far() or box(RUST, (x, y, z-r*.62), (d*.7 if axis == 'X' else e*0+r*1.8, r*1.8 if axis == 'X' else d*0+w*.7, .16))


def vessel(p, L, r, hue, axis='X', m=PAINT, feet=(.2, .8), v=.95, heads=True, seed=1, low=True):
    """A lying pressure vessel: rounded ends, bolted flanges, a belt of plate seams, streaks down its sides."""
    x, y, z = p; e = random.Random(seed); n = 28 if r > 1 else 20; m = ZINC if hue in ('aeb1ad', 'a3a8a6', 'b4ad9b') else m; k = max(2, round(L/2.4))
    if m == PAINT: q = min(.09/(.4*L), .04/(.4*math.tau*r)); a, b = CLEAN[seed % 3]; GRAIN[0] = q; base = [(1-b)/q, a/q]
    else: base = [e.random(), e.random()]
    with spot(p, axis):
        SHIFT[:] = base; dome = [(r*.42*(1-math.cos(t*math.pi/8)), r*math.sin(t*math.pi/8)) for t in range(5)]; c = lin(hue, v)
        tint(v*.95, hue); rev(m, [(a, b) for a, b in dome], n); rev(m, [(L-a, b) for a, b in reversed(dome)], n); a0, a1 = r*.42, L-r*.42
        for i in range(k if not far() else 1):
            q = 1 if far() else k; s0, s1 = a0+(a1-a0)*i/q, a0+(a1-a0)*(i+1)/q; w = lin(hue, v*e.uniform(.88, 1.05))
            rev(m, [(s0, r), (s0+(s1-s0)*.08, r), (s1-(s1-s0)*.08, r), (s1, r)], n, [blend(w, STAIN, .55), w, w, blend(w, STAIN, .55)])
            if i and near(): tint(.55, hue); rev(m, [(s0-.05, r), (s0-.05, r+.025), (s0+.05, r+.025), (s0+.05, r)], n)
        for s in (a0+.1, a1-.1) if heads and not far() else ():
            tint(.75, SEAM); [rev(PAINT, [(s+o-.05, r-.02), (s+o-.05, r+.13), (s+o+.05, r+.13), (s+o+.05, r-.02)], n) for o in (-.07, .07)]; near() and bolts(s+.13, r+.065, round(r*11), .07)
    SHIFT[:] = [0., 0.]; GRAIN[0] = 1.; d = AXIS[axis].col[2].xyz
    for f in feet if low else (): c = V(p)+d*L*f; saddle(c.x, c.y, z, r, axis)


# ------------------------------------------------------------------ the towers
def streaks(R, tops, seed, n):
    """Rust that has run down from flanges, brackets and rivets: (angle, half width in metres, where it starts, length, strength)."""
    e = random.Random(seed); return [(e.uniform(0, math.tau), e.uniform(.35, 1.1), e.choice(tops)-e.choice((0, 0, 0, 2.2, 5.)), e.uniform(1.5, 7.), e.uniform(.25, .8)) for _ in range(n)]
def weather(c, a, z, R, runs):
    for at, w, top, L, much in runs:
        if z > top+.01 or z < top-L: continue
        d = abs((a-at+math.pi) % math.tau-math.pi)*R; t = (top-z)/L
        if d < w: c = blend(c, STAIN, min(.8, much*(1-d/w)**.6*(1-t)**.7))
    return c
def plated(R, z0, z1, n, hue, seed, runs):
    """The shell in courses of curved plate, ten to a round, every plate with a shade of its own and a few let in from elsewhere."""
    e = random.Random(seed); P = 10; nx, ny = (5, 4) if near() else (3, 2) if not far() else (3, 1); h = (z1-z0)/n
    for j in range(n):
        off = math.tau/P*((j % 2)*.5+e.uniform(-.06, .06)); lo = z0+j*h
        for i in range(P):
            pick = e.random(); base = lin(hue, e.uniform(.84, 1.08)); base = blend(base, lin('b9bfb6'), e.uniform(.12, .32)) if pick < .10 else blend(base, lin('4d625f' if hue == TEAL else '8b8171'), e.uniform(.3, .6)) if pick < .20 else base
            worn = e.random() < .10; u, w = (e.random(), e.random()) if worn else e.choice(CLEAN); fine = .30 if worn else .016; pts, cols, uvs = [], [], []
            for k in range(ny+1):
                for q in range(nx+1):
                    a = off+math.tau*(i+q/nx)/P; z = lo+h*k/ny; rim = max(abs(2*q/nx-1), abs(2*k/ny-1)) if not far() else 0
                    pts.append(polar(R, a, z)); cols.append(weather(blend(base, STAIN, .16 if rim > .99 else 0), a, z, R, runs)); uvs.append(((a-off-math.tau*i/P)*R*fine+u, (z-lo)*fine+(w if worn else 1-w)))
            faces(PAINT, pts, [(k*(nx+1)+q, k*(nx+1)+q+1, (k+1)*(nx+1)+q+1, (k+1)*(nx+1)+q) for k in range(ny) for q in range(nx)], True, cols, uvs)
            if near(): a = off+math.tau*i/P; tint(e.uniform(.42, .60), hue); g.box(PAINT, polar(R+.004, a, lo+h/2), (.025, .06, h), a)
        if j and not far():
            tint(e.uniform(.50, .66), hue); rev(PAINT, [(lo-.055, R-.01), (lo-.055, R+.022), (lo+.055, R+.022), (lo+.055, R-.01)], 60)
            if near(): tint(.42); [box(IRON, polar(R+.03, math.tau*(q+.5)/40, lo), (.05, .10, .10), math.tau*(q+.5)/40) for q in range(40)]
def dome(R, z0, rise, hue, seed, runs):
    e = random.Random(seed+9); N, M = (48, 10) if near() else (32, 6) if not far() else (20, 4); prof = [(z0+rise*math.sin(math.pi/2*t/M), R*math.cos(math.pi/2*t/M)) for t in range(M+1)]; shade = [lin(hue, e.uniform(.86, 1.06)) for _ in range(16)]
    for q in range(N):
        a0, a1 = math.tau*q/N, math.tau*(q+1)/N; base = shade[q*16//N]
        for (za, ra), (zb, rb) in zip(prof, prof[1:]):
            p = [(ra, a0, za), (ra, a1, za), (rb, a1, zb), (rb, a0, zb)]; faces(PAINT, [polar(*x) for x in p], [(0, 1, 2, 3)] if rb > .01 else [(0, 1, 2)], False, [weather(base, a, z+e.uniform(0, .4), R, runs) for _, a, z in p], [(CLEAN[q % 3][0]+(a-a0)*R*.016, 1-CLEAN[q % 3][1]+(z-z0+R-r)*.008) for r, a, z in p])
    if far(): return
    S = 8 if near() else 5; rib = [(z0+rise*math.sin(math.pi/2*t/S), R*math.cos(math.pi/2*t/S)) for t in range(S+1)]
    for i in range(16):
        a = math.tau*i/16; tint(e.uniform(.62, .80), hue); [bar(PAINT, polar(r0+.03, a, za+.03), polar(max(r1, 1.6)+.0, a, zb+.03), .13, .10) for (za, r0), (zb, r1) in zip(rib, rib[1:]) if r0 > 1.65]
    for t in (.3, .58, .8): z, r = z0+rise*math.sin(math.pi/2*t), R*math.cos(math.pi/2*t); tint(.58, hue); rev(PAINT, [(z-.06, r+.03), (z-.05, r+.06), (z+.05, r+.03), (z+.05, r-.04)], 48)
    z = z0+rise; tint(.8, SEAM); rev(PAINT, [(z-.36, 1.75), (z+.02, 1.75), (z+.10, 1.6), (z+.10, 0)], 28); tint(.5); bolts(z+.12, 1.55, 24, .09)
def joint(R, z, k):
    """The thick pair of flanges between two sections."""
    if far(): tint(.95, OXIDE); return rev(PAINT, [(z-.45, R), (z-.45, R+.34), (z+.45, R+.34), (z+.45, R)], 30)
    for u, v_ in ((-.45, -.04), (.04, .45)): tint(1., OXIDE); rev(PAINT, [(z+u, R-.02), (z+u, R+.34), (z+v_, R+.34), (z+v_, R-.02)], 60)
    if near(): tint(.42); [box(IRON, polar(R+.22, math.tau*i/k, z+s*.49), (.13, .13, .10), math.tau*i/k) for i in range(k) for s in (-1, 1)]; tint(.6, OXIDE); [box(PAINT, polar(R+.17, math.tau*(i+.5)/k*2, z-.60), (.30, .05, .30), math.tau*(i+.5)/k*2) for i in range(k//2)]
def walkway(R, z, gap, brackets=30):
    """A steel deck round the shell at height z; `gap` is where a stair comes up through it, from and to in radians."""
    g0, g1 = sorted(gap); span = math.tau-(g1-g0); N = 60 if near() else 40 if not far() else 24; r0, r1 = R+.33, R+OUT
    tint(.52); A_ = [g1+span*i/N for i in range(N+1)]
    for a, b in zip(A_, A_[1:]): g.hexa(ZINC, [polar(r, t, q) for q in (z-.09, z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))])
    if far(): tint(.95, YELLOW); [bar(PAINT, polar(r1-.05, a, z+1.05), polar(r1-.05, b, z+1.05), .09) for a, b in zip(A_, A_[1:])]; return
    brackets = brackets if near() else 12
    for i in range(brackets):
        a = g1+span*(i+.5)/brackets; tint(.62, DARKP); bar(PAINT, polar(R, a, z-.18), polar(r1-.03, a, z-.18), .10, .16); bar(PAINT, polar(R, a, z-1.25), polar(r1-.15, a, z-.24), .09)
    n = 44 if near() else 24; P_ = [g1+span*i/n for i in range(n+1)]; w = .05; tint(.95, YELLOW)
    ends = [(polar(r0+.02, a, z), polar(r1-.05, a, z)) for a in (P_[0], P_[-1])]
    for a, b in zip(P_, P_[1:]): [bar(PAINT, polar(r1-.05, a, z+h), polar(r1-.05, b, z+h), w) for h in (.55, 1.1)]; bar(PAINT, polar(r1-.05, a, z), polar(r1-.05, a, z+1.1), w); near() and bar(PAINT, polar(r1-.03, a, z+.07), polar(r1-.03, b, z+.07), .02, .14)
    for p, q in ends[1:] if gap[1] > gap[0] else ends[:1]: [bar(PAINT, p+UP*h, q+UP*h, w) for h in (.55, 1.1)]; bar(PAINT, q, q+UP*1.1, w)   # the far side of the opening; the near side is where one steps off the stair
def flight(R, a0, turn, z0, z1):
    """A stair up the shell; `turn` in radians, negative clockwise."""
    n = round((z1-z0)/(.21 if near() else .5 if not far() else 1.5)); r0, r1 = R+.10, R+1.12; at = lambda i, r, dz=0.: polar(r, a0+turn*i/n, z0+(z1-z0)*i/n+dz); run_ = abs(turn)*(R+.6)/n
    tint(.55); [box(ZINC, at(i+.5, (r0+r1)/2, .02), (r1-r0, run_*.96+.03, .05), a0+turn*(i+.5)/n) for i in range(n)]
    k = max(8, round(abs(turn)*(R+1)/(1.5 if near() else 2.4 if not far() else 5.))); q = [(a0+turn*i/k, z0+(z1-z0)*i/k) for i in range(k+1)]
    for (a, za), (b, zb) in zip(q, q[1:]):
        tint(.62, DARKP); [bar(PAINT, polar(r, a, za-.04), polar(r, b, zb-.04), .07, .30) for r in (r0, r1)]; tint(.95, YELLOW); [bar(PAINT, polar(r1, a, za+h), polar(r1, b, zb+h), .05 if not far() else .09) for h in ((.6, 1.1) if not far() else (1.1,))]
        if not far(): bar(PAINT, polar(r1, a, za), polar(r1, a, za+1.1), .05); tint(.6, DARKP); bar(PAINT, polar(R, a, za-.85), polar(r1, a, za-.2), .08) if za > z0+1.3 else None
def manway(R, a, z, r=.62):
    with spot(polar(R-.05, a, z), polar(1, a)):
        if far(): tint(.6, STEELP); return rev(ZINC, [(0, r), (.3, r), (.3, 0)], 10)
        tint(.75, STEELP); rev(ZINC, [(0, r*.86), (.26, r*.86), (.26, r*1.1), (.34, r*1.1), (.36, r*1.1), (.44, r*1.1), (.48, r*.8), (.48, 0)], 24); tint(.45); bolts(.46, r*.98, 16, .07); near() and bar(IRON, (-.2, 0, .55), (.2, 0, .55), .05)
def climbs(t, a):
    """The heights at which somebody on this tower's stairs or its lower walkway passes the angle `a` (radians)."""
    s0, turn = (math.radians(q) for q in t['stair']); s = math.copysign(1, turn); low = sizes(t)[1][1]+.62; high = sizes(t)[1][2]+.62; out = [low]
    for a0, w, z0, z1 in ((s0, turn, T+.45, low), (s0+turn+s*math.radians(14), turn*.93, low, high)):
        part = ((a-a0)*s % math.tau)/abs(w); part <= 1 and out.append(z0+(z1-z0)*part)
    return out
def tower(t):
    R = t['R']; hi, joints = sizes(t); runs = streaks(R, joints[1:]+(hi+t['rise']*.8,), t['seed'], 80 if R > 8 else 60); s0, turn = (math.radians(q) for q in t['stair']); s = math.copysign(1, turn); hole = s*math.radians(17 if R > 8 else 21)
    with here(*t['at']):
        tint(.70); rev(CON, [(T-.02, R+1.0), (.55, R+1.0), (.62, R+.92), (.62, R-.4)], 60)
        # The skirt: dark plate with stiffeners, bolted to the concrete, with a doorway.
        r = R*.985; c = lin(DARKP, .62); rev(PAINT, [(.6, r), (1.4, r), (FOOT, r)], 60, [blend(c, STAIN, .5), c, c]); k = 30; door = math.radians(-118 if R > 8 else -118); tint(.5, DARKP); rev(PAINT, [(.6, r), (.6, r+.42), (.72, r+.42), (.72, r)], 60)
        if not far(): tint(.75, DARKP); [bar(PAINT, polar(r+.10, a, .7), polar(r+.10, a, FOOT-.5), .07, .24) for a in (math.tau*(i+.5)/k for i in range(k)) if abs(a-math.tau-door) > .13]; tint(.45); near() and [box(IRON, polar(r+.30, math.tau*i/k, .80), (.13, .13, .22), math.tau*i/k) for i in range(k)]
        with placed(Matrix.Rotation(door+math.pi/2, 4, 'Z') @ Matrix.Translation(V((0, -r, 0)))): tint(.8, GREYP); block(-.75, .75, -.20, .1, .62, 2.95); tint(.40, DARKP); block(-.52, .52, -.24, -.18, .66, 2.72); tint(.7); far() or box(IRON, (.36, -.27, 1.65), (.05, .08, .22))
        plated(R, FOOT, joints[1], t['courses'][0], t['hue'], t['seed'], runs); plated(R, joints[1], hi, t['courses'][1], t['hue'], t['seed']+20, runs); dome(R, hi, t['rise'], t['hue'], t['seed'], runs)
        [joint(R, z, 48 if R > 8 else 40) for z in joints]; decks = [z+.62 for z in joints[1:]]; mid = s0+turn; second = mid+s*math.radians(14); last = second+turn*.93
        walkway(R, decks[0], (mid-hole, mid) if s > 0 else (mid, mid-hole)); walkway(R, decks[1], (last-hole, last) if s > 0 else (last, last-hole)); flight(R, s0, turn, T+.45, decks[0]); flight(R, second, turn*.93, decks[0], decks[1])
        # The vapour pipe's foot on the dome.
        z = hi+t['rise']; tint(.9); p = t['pipe']; far() or rev(ZINC, [(z+.1, p*1.5), (z+.28, p*1.5), (z+.28, p)], 24)
        for z0, z1 in zip(joints, joints[1:]):
            for q in (.24, .60): manway(R, math.radians(-52 if R > 8 else -118), z0+(z1-z0)*q+.4)
def draw_off(t, a, z, y, hue, stand):
    """A product leaves the shell at height z, runs straight down beside it and over the rack to its place in the row."""
    (cx, cy), R = t['at'], t['R']; a = math.radians(a); u = polar(1, a); c = V((cx, cy, 0)); foot = c+u*(R+stand); big = R > 8; run_z = RACK+PIPE+.10; cross = 6.45
    with spot(c+u*(R-.1)+UP*z, u): tint(1., OXIDE); far() or rev(PAINT, [(0, .52), (.20, .52), (.20, PIPE), ], 20); tint(.5); bolts(.22, .42, 10, .06)
    if big: pts = [c+u*(R+.05)+UP*z, foot+UP*z, foot+UP*cross, V((foot.x, y, cross)), V((foot.x, y, run_z)), V((.95, y, run_z)), V((.95, y, LOW)), V((.12, y, LOW))]
    else: pts = [c+u*(R+.05)+UP*z, foot+UP*z, foot+UP*cross, V((21.5-(y-7.8)*.85, foot.y, cross)), V((21.5-(y-7.8)*.85, y, cross)), V((21.5-(y-7.8)*.85, y, run_z)), V((.95, y, run_z)), V((.95, y, LOW)), V((.12, y, LOW))]
    pipe(pts, PIPE, hue, bend=.5, every=6.5); mouth((0, y, LOW), (-1, 0, 0), PIPE, hue); valve((.95, y, 2.05), (-1, 0, 0), .27, .40)
    if far(): return
    k = int((z-cross)/5.); tint(.6, DARKP)
    for i in range(1, k+1):
        q = cross+(z-cross)*i/(k+.6)
        if any(-.5 < q-w < 2.3 for w in climbs(t, a)): q = min((w+e for w in climbs(t, a) for e in (-.7, 2.5)), key=lambda v: abs(v-q))   # out of the way of whoever climbs past
        [bar(PAINT, c+u*(R-.02)+UP*q+V((-u.y, u.x, 0))*s*.2, foot+UP*q+V((-u.y, u.x, 0))*s*(PIPE+.03), .07, .10) for s in (-1, 1)]; collar(foot+UP*q, UP, PIPE, DARKP, 1.25, .08)
def vapours():
    """Both domes breathe into the coolers; the high pipes hold on to the shells they pass."""
    for t, x, y, k in ((A, 23.9, 31.6, (16.5, 30.)), (B, 37.6, 16.2, (12.5, 22.8))):
        cx, cy = t['at']; r = t['pipe']; hi = sizes(t)[0]; z = t['top']-r*1.18; top = hi+t['rise']
        end = [(x, y, 8.1)] if t is A else [(x, y, 11.), (x, 22.6, 11.), (x, 22.6, 8.1)]
        tint(.92); tube(ZINC, [(cx, cy, top+.1), (cx, cy, z), (x, y, z), *end], r, 24, r*2.); d = (V((x, y, 0))-V((cx, cy, 0))); L = d.length; u = d.normalized(); w = V((-u.y, u.x, 0))
        if far(): continue
        for q in (.38, .72): collar(V((cx, cy, z))+u*L*q, u, r, STEELP, 1.16, .10)
        for q in range(int(top/6)): h = z-3.4-q*5.6; h > 12 and collar((x, y, h), UP, r, STEELP, 1.16, .10)
        for h in k:
            collar((x, y, h), UP, r, DARKP, 1.12, .14); tint(.65, DARKP); [bar(PAINT, V((cx, cy, h+e))+u*(t['R']-.05)+w*s*r*.9, V((x, y, h))+w*s*r*.95, .13, .16) for s in (-1, 1) for e in (0., -1.5)]


# ------------------------------------------------------------------ the yard
def pump(x, y, turn=0., k=1., hue='46565e', up=True):
    """A centrifugal pump and its motor on one concrete foot; drawn along Y, the pump at the north end. Its outlet points up at (0, .95, 1.55)."""
    with here(x, y, 0, turn), placed(Matrix.Scale(k, 4)):
        t = T/k; tint(.72); block(-.62, .62, -1.55, 1.55, t, .42, CON); tint(.5); far() or block(-.40, .40, -1.4, 1.4, .42, .50, RUST)
        with spot((0, -1.42, .98), 'Y'):
            tint(1.05, hue); rev(PAINT, [(0, 0), (0, .30), (.08, .40), (.24, .42), (.24, .37), (1.10, .37), (1.10, .42), (1.22, .40), (1.28, .17), (1.28, 0)], 20)
            if near(): tint(.95, hue); [box(PAINT, polar(.395, q, .67), (.06, .025, .84), q) for q in (math.tau*i/10 for i in range(10))]
        tint(.8, YELLOW); far() or box(PAINT, (0, .12, .98), (.30, .52, .32)); far() or [tint(.6, hue), box(PAINT, (0, -.8, 1.46), (.34, .40, .22)), [box(PAINT, (s*.27, q, .60), (.18, .16, .24)) for s in (-1, 1) for q in (-1.05, -.45)]]
        with spot((0, .40, .98), 'Y'): tint(1.1, OXIDE); rev(PAINT, [(0, 0), (0, .22), (.12, .26), (.14, .50), (.22, .56), (.78, .56), (.84, .48), (.86, .28), (1.05, .26), (1.05, 0)], 24); tint(.45); bolts(.86, .40, 12, .055)
        if up: tint(1., OXIDE); far() or tube(PAINT, [(0, .95, 1.3), (0, .95, 1.62)], .24, 14)
def crude():
    """In at the edge, through the strainer and the pump, up to the desalter and on into the big tower."""
    y = CRUDE_Y; r = .32; mouth((0, y, LOW), (-1, 0, 0), r, DARKP); pipe([(-.0+.05, y, LOW), (2.2, y, LOW)], r, DARKP, ends=False); valve((1.15, y, LOW+.12), (0, 0, 1), .34, .72)
    with here(2.95, y): c = lin('b0b4b2', .9); rev(ZINC, [(T, .62), (.35, .84), (.42, .84), (2.35, .84), (2.7, .60), (2.82, .30), (2.82, 0)], 26, [blend(c, STAIN, .6)]+[c]*6); tint(.7, OXIDE); far() or [rev(PAINT, [(z-.07, .84), (z-.07, 1.0), (z+.07, 1.0), (z+.07, .84)], 26) for z in (2.18, 2.33)]; bolts(2.42, .92, 14, .06)
    pump(5.6, y, math.pi/2, 1.25); pipe([(3.7, y, 1.22), (4.05, y, 1.22)], r, DARKP)   # its pump end looks west, at the strainer
    pipe([(4.42, y, 1.9), (4.42, y, 4.9), (16.4, y, 4.9)], r, DARKP, bend=.8); far() or [(tint(.6, DARKP), bar(PAINT, (x, y, T), (x, y, 4.9-r), .18), tint(.7), box(CON, (x, y, .3), (.6, .6, .3))) for x in (8.4, 12.6)]
    vessel((15.6, 16.5, 5.6), 8.3, 1.4, 'a3a8a6', feet=(), seed=4); tint(.62, DARKP)
    for x in (17.2, 22.3):
        [bar(PAINT, (x, q, T), (x, q, 4.4), .24) for q in (15.5, 17.5)]; bar(PAINT, (x, 15.3, 4.35), (x, 17.7, 4.35), .30, .28); box(PAINT, (x, 16.5, 4.55), (.4, 2.1, .5)); far() or bar(PAINT, (x, 15.5, .5), (x, 17.5, 4.2), .10); far() or [box(CON, (x, q, .28), (.6, .6, .28)) for q in (15.5, 17.5)]
    far() or [bar(PAINT, (17.2, q, a), (22.3, q, b), .10) for q in (15.5, 17.5) for a, b in ((.6, 4.2), (4.2, .6))]; [bar(PAINT, (17.2, q, 4.35), (22.3, q, 4.35), .2) for q in (15.5, 17.5)]
    a = math.radians(-66); e = V((*A['at'], 5.25))+polar(A['R'], a); pipe([(17.0, 17.2, 5.25), e-polar(.1, a)], r, DARKP); far() or collar(e+polar(.15, a), polar(1, a), r, OXIDE, 1.7)
    for x in (18.4, 20.9): far() or [tint(.5), tube(ZINC, [(x, 16.5, 6.9), (x, 16.5, 7.35)], .16, 12), collar((x, 16.5, 7.35), UP, .16)]
    # Its salt water runs along the ground to the pit.
    pipe([(19.6, 16.5, 4.4), (19.6, 16.5, .42), (19.6, 6.0, .42), (19.6, 6.0, 1.85), (19.6, 5.0, 1.85), (19.6, 5.0, 1.45)], .13, '5f6f72', bend=.3)
def rack():
    x0, x1 = RX; y0, y1 = RY; X = [x0+(x1-x0)*i/4 for i in range(5)]
    for x in X:
        for y in (y0, y1): tint(.62, DARKP); ibeam(PAINT, (x, y, T+.2), (x, y, RACK-.3), .30, .30, .04); tint(.72); far() or box(CON, (x, y, .28), (.75, .75, .28))
        tint(.6, DARKP); ibeam(PAINT, (x, y0-.35, RACK-.17), (x, y1+.35, RACK-.17), .34, .24, .04)
        if not far(): bar(PAINT, (x, y0, 1.), (x, y0+2.2, RACK-.35), .10); bar(PAINT, (x, y1, 1.), (x, y1-2.2, RACK-.35), .10)
    for y in (y0, y1):
        tint(.6, DARKP); ibeam(PAINT, (x0, y, RACK-.49), (x1, y, RACK-.49), .30, .22, .035); far() or bar(PAINT, (x0, y, 2.9), (x1, y, 2.9), .12)
        if not far(): tint(.55, DARKP); [(bar(PAINT, (a, y, 2.95), (b, y, RACK-.6), .08), bar(PAINT, (b, y, 2.95), (a, y, RACK-.6), .08)) for a, b in zip(X, X[1:])]
    far() or [(tint(.55, DARKP), bar(PAINT, (x0+(x1-x0)*(i+.5)/8, y0, RACK-.12), (x0+(x1-x0)*(i+.5)/8, y1, RACK-.12), .12, .20)) for i in range(8)]
    # Receivers, and the pumps that send the products on.
    for x, hue, s in ((3.4, CREAM, 6), (11.2, TEAL, 8)):
        vessel((x, 10.6, 6.55), 7., .80, hue, feet=(), seed=s)
        for q in (1.5, 5.5): tint(.6, DARKP); block(x+q-.12, x+q+.12, 9.95, 11.25, RACK, 6.1)
        far() or [tint(.5), tube(ZINC, [(x+3.5, 10.6, 7.3), (x+3.5, 10.6, 7.75)], .13, 10), collar((x+3.5, 10.6, 7.75), UP, .13)]
    gauge((8.2, 9.76, 6.7), '-Y', .16)
    for i, (x, y) in enumerate(((4.6, 13.4), (7.4, 9.4), (10.8, 8.6), (13.8, 7.8), (16.9, 9.4))):
        pump(x, 8.6, 0., 1.15, ('46565e', TEAL)[i % 2]); z = RACK+PIPE+.1-.15
        far() or pipe([(x, 9.69, 1.8), (x, 9.69, 4.35), (x, y, 4.35), (x, y, z)] if abs(y-9.69) > .5 else [(x, 9.69, 1.8), (x, 9.69, 4.6), (x, y, 5.1), (x, y, z)], .14, OXIDE if i % 2 else STEELP, bend=.22)
        far() or pipe([(x, 10.3, 1.12), (x, 11.4, 1.12), (x, 11.4, 4.4), (x, 10.75, 5.0), (x, 10.75, 5.9)], .15, STEELP, bend=.3); valve((x, 11.4, 2.3), (0, 1, 0), .22, .34) if not far() else None
def exchangers():
    x0, L, r = 9.4, 7.4, .74; tops = ((1.45, 'a3a8a6'), (3.25, OXIDE))
    for i, y in enumerate((1.7, 3.8)):
        for z, hue in tops: vessel((x0, y, z), L, r, hue, seed=int(z*3)+i, low=z < 2)
        tint(.55, DARKP); far() or [block(x0+q-.12, x0+q+.12, y-.55, y+.55, 2.05, 2.75) for q in (1.5, 5.9)]
        for q in (2.3, 5.1): far() or pipe([(x0+q, y, 2.05), (x0+q, y, 2.65)], .20, STEELP, ends=True)
    pipe([(x0+1.1, 1.7, 3.9), (x0+1.1, 1.7, 4.55), (x0+1.1, 3.8, 4.55), (x0+1.1, 3.8, 3.9)], .19, STEELP, bend=.35); pipe([(x0+6.2, 3.8, 3.9), (x0+6.2, 3.8, 6.3), (x0+6.2, 7.8, 6.3), (x0+6.2, 7.8, 5.7)], .19, DARKP, bend=.45); pipe([(x0+3.7, 1.7, 3.9), (x0+3.7, 1.7, 4.9), (x0+3.7, 6.1, 4.9), (x0+3.7, 6.1, 6.3), (x0+3.7, 8.6, 6.3), (x0+3.7, 8.6, 5.7)], .19, OXIDE, bend=.4)
    gauge((x0+3., 1.7-.76, 3.35), '-Y', .15)
def kettle():
    """Boils what gathers at the foot of the small tower and sends the vapour back in."""
    vessel((21., 9.8, 1.85), 5., 1., 'b4ad9b', 'Y', feet=(.25, .75), seed=9); cx, cy = B['at']; R = B['R']
    for y, z, r in ((13.3, 5.0, .34), (11.2, 5.0, .22)): x = cx-math.sqrt(R*R-(y-cy)**2); pipe([(21., y, 2.7), (21., y, z), (x+.1, y, z)], r, STEELP, bend=.6); far() or collar((x-.1, y, z), (1, 0, 0), r, OXIDE, 1.7)
def pit():
    """Water lies still between two walls until the oil floats; a bar skims it off."""
    x0, x1, y0, y1, h, w = 18.6, 22.3, .9, 5.5, 1.35, .28; tint(.74)
    block(x0, x1, y0, y0+w, T, h, CON); block(x0, x1, y1-w, y1, T, h, CON); block(x0, x0+w, y0+w, y1-w, T, h, CON); block(x1-w, x1, y0+w, y1-w, T, h, CON); tint(.6); block(x0+w, x1-w, 3.95, 4.13, T, h-.12, CON)
    e = random.Random(2); n = 8 if near() else 3; pts = [(x0+w+(x1-x0-2*w)*i/n, y0+w+(y1-y0-2*w)*j/n, 1.02) for j in range(n+1) for i in range(n+1)]; cols = [blend(lin('27413f'), lin('1c1712'), e.uniform(0, .5)+(.4 if p[1] > 4.1 else 0)) for p in pts]; faces(PAINT, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], False, cols)
    tint(.55); block(x0-.15, x1+.15, 2.35, 3.25, h, h+.08, ZINC); tint(.95, YELLOW)
    for y in (2.40, 3.20):
        for a in (x0-.1, (x0+x1)/2, x1+.1): bar(PAINT, (a, y, h), (a, y, h+1.1), .05)
        [bar(PAINT, (x0-.1, y, h+q), (x1+.1, y, h+q), .05) for q in (.55, 1.1)]
    far() or [(tint(.6), bar(RUST, (x0-.45-.28*i, 2.4, h-.3-.3*i), (x0-.45-.28*i, 3.2, h-.3-.3*i), .26, .05)) for i in range(3)]
    with spot((x0+.1, 4.7, 1.12), 'X'): tint(.8, OXIDE); rev(PAINT, [(0, 0), (0, .17), (x1-x0-.2, .17), (x1-x0-.2, 0)], 12)
    pipe([(20.4, 1.2, LOW), (20.4, .05, LOW)], .2, '5f6f72', ends=False); mouth((20.4, 0, LOW), (0, -1, 0), .2, '5f6f72')
def trestle(x, y, z, r, w=.8):
    """A braced steel frame under a high shell."""
    top = z-r*.78; hw = r*.86
    for s in (-1, 1):
        for q in (-w, w): tint(.62, DARKP); bar(PAINT, (x+q, y+s*(hw+.1), T), (x+q, y+s*hw, top), .24); tint(.72); far() or box(CON, (x+q, y+s*(hw+.1), .30), (.6, .6, .32))
        tint(.6, DARKP); far() or [bar(PAINT, (x-w, y+s*hw, a), (x+w, y+s*hw, b), .10) for a, b in ((.6, top-.3), (top-.3, .6))]; bar(PAINT, (x-w-.2, y+s*hw, top), (x+w+.2, y+s*hw, top), .22, .26)
    tint(.6, DARKP); [bar(PAINT, (x+q, y-hw-.15, top+.02), (x+q, y+hw+.15, top+.02), .22, .28) for q in (-w, w)]; far() or [bar(PAINT, (x+q, y-hw, .6), (x+q, y+hw, top-.3), .10) for q in (-w, w)]
    with spot((x-.3, y, z), 'X'): tint(.62, DARKP); rev(PAINT, [(0, r-.02), (0, r+.09), (.6, r+.09), (.6, r-.02)], 24)
def coolers():
    """Vapour turns liquid in the high shells, cooled by water; the liquid gathers in the drums beside them."""
    for y, y2, x0, x1, s in ((31.6, 36.2, 22.4, 38.6, 11), (22.6, 26.9, 27.2, 39.2, 13)):
        vessel((x0, y, 6.3), x1-x0, 1.85, 'aeb1ad', feet=(), seed=s); [trestle(x0+(x1-x0)*q, y, 6.3, 1.85) for q in (.2, .8)]; vessel((x0+1.4, y2, 2.35), x1-x0-2.4, 1.35, TEAL if y > 30 else CREAM, feet=(.2, .8), seed=s+1)
        x = x0+(x1-x0)*.42; pipe([(x, y+1.7, 5.6), (x, y2, 5.6), (x, y2, 3.6)], .34, STEELP, bend=.7)
        for q, z in ((.62, 4.6), (.88, 7.9)): X = x0+(x1-x0)*q; w = y-2.5 if z < 5 else y-3.1; up = 3.6 if z < 5 else 8.6; far() or pipe([(X, y, z), (X, y, up), (X, w, up), (X, w, LOW), (39.88, w, LOW)], .17, STEELP, bend=.4); mouth((40, w, LOW), (1, 0, 0), .17, STEELP); far() or valve((39.2, w, LOW+.1), (0, 0, 1), .22, .36)
    # Pumps that return part of it to the small tower.
    for x in (29.4, 33.): pump(x, 19.4, math.pi, 1.1, '46565e')
    y = 19.4-.95*1.1; pipe([(29.4, 20.6, 1.05), (29.4, 21.0, .5), (33., 21.0, .5), (33., 20.7, 1.05)], .16, STEELP) if not far() else None
    far() or pipe([(31.2, 26.9, 1.2), (31.2, 26.9, .5), (31.2, 21.0, .5)], .18, STEELP, bend=.3); far() or pipe([(29.4, y, 1.75), (29.4, y, 2.6), (33., y, 2.6), (33., y, 1.75)], .15, STEELP, bend=.3)
    cx, cy = B['at']; x = 33.; a = math.asin((x-cx)/B['R']); wall = cy+B['R']*math.cos(a); z = 26.; pipe([(x, y, 2.6), (x, y, z), (x, wall-.1, z)], .16, STEELP, bend=.4)
    far() or [(tint(.6, DARKP), bar(PAINT, (x, wall-.05, q), (x, y, q), .09, .12)) for q in (8., 14., 22.5)]
def power():
    """The transformer feeds the switchgear; a tray carries the cables up to the rack and the pumps."""
    tint(.74); block(1.4, 4.9, .8, 3.5, T, .42, CON); hue = '7f878a'; c = lin(hue, .95); tint(.95, hue); block(2., 4.3, 1.4, 2.9, .42, 2.25); tint(.8, hue); block(1.92, 4.38, 1.32, 2.98, 2.25, 2.36)
    if not far():
        for i in range(12 if near() else 5): n = 12 if near() else 5; x = 2.1+2.1*i/(n-1); tint(.8, hue); block(x-.03, x+.03, 1.05, 1.4, .65, 2.05); block(x-.03, x+.03, 2.9, 3.25, .65, 2.05)
        tint(.85, hue); [block(2.05, 4.25, q-.05, q+.05, z, z+.09) for q in (1.08, 3.22) for z in (.62, 2.0)]
    with spot((2.3, 2.6, 2.95), 'X'): tint(.9, hue); rev(PAINT, [(0, 0), (0, .24), (1.7, .24), (1.7, 0)], 16)
    far() or [bar(PAINT, (x, 2.6, 2.36), (x, 2.6, 2.75), .08) for x in (2.6, 3.7)]
    for x in (2.45, 3.15, 3.85):
        with here(x, 1.8, 2.36): tint(1., '7c4436'); rev(PAINT, [(0, .09), (0, .13), *[(.08+.11*i+d, r) for i in range(6) for d, r in ((0, .08), (.03, .16), (.07, .08))], (.76, .05), (.92, .05), (.92, 0)] if near() else [(0, .13), (.8, .12), (.9, 0)], 14)
    x0, x1, y0, y1, h, k = 5.7, 8.5, 1.5, 2.5, 2.35, 4; tint(.72); block(x0-.15, x1+.15, y0-.15, y1+.15, T, .30, CON); w = (x1-x0)/k
    for i in range(k):
        a = x0+w*i; tint(.92+.04*(i % 2), GREYP); block(a+.01, a+w-.01, y0+.03, y1, .30, h)
        if not far(): tint(1., GREYP); block(a+.05, a+w-.05, y0-.01, y0+.03, .42, h-.08); tint(.35, DARKP); [block(a+w*.28, a+w*.72, y0-.02, y0-.009, z+.05*j, z+.022+.05*j) for z in (h-.5, .6) for j in range(4)] if near() else None; tint(.5); near() and block(a+w-.13, a+w-.09, y0-.05, y0-.01, 1.2, 1.5, ZINC)
    tint(.85, GREYP); block(x0-.03, x1+.03, y0-.02, y1+.03, h, h+.06); tint(.5); far() or tube(BLACK, [(4.3, 2.2, 1.6), (5.1, 2.2, 1.6), (5.1, 2.2, .9), (5.7, 2.2, .9)], .08, 8)
    if not far():
        tint(.6); [bar(ZINC, p, q, .36, .07) for p, q in (((7.6, 2.3, 4.75), (7.6, 6.4, 4.75)),)]; [bar(ZINC, (7.6+s, 2.3, h), (7.6+s, 2.3, 4.78), .06) for s in (-.17, .17)]; tint(.3); [bar(BLACK, (7.6+s, 2.32, h), (7.6+s, 2.32, 4.83), .07) for s in (-.08, 0, .08)]; [bar(BLACK, (7.6+s, 2.32, 4.83), (7.6+s, 6.4, 4.83), .07) for s in (-.08, 0, .08)]
def bollards():
    for x, y in ((1.0, .5), (5.2, .5), (9.0, .5), (17.6, .5), (23.2, .7), (23.2, 3.2)): tint(.95, YELLOW); g.lathe(PAINT, (x, y), [(T, .11), (1.0, .11), (1.06, 0)], 12)


# ------------------------------------------------------------------ the ground
SPOTS = [((4.4, 16.2), 3.2, .5), ((10, 8.8), 5.5, .45), ((15.5, 8.8), 5., .45), ((13, 2.8), 4.5, .5), ((21, 12.2), 3., .4), ((.8, 10.6), 4., .4), ((20.4, 3.), 3.4, .35), ((19.6, 16.5), 4., .4), ((31.2, 20), 4.5, .45), ((30, 33.5), 6., .3), ((3, 2.2), 2.4, .3)]
def ground():
    e = random.Random(2); tint(.62); block(.004, 40-.004, .004, 40-.004, 0, T, CON); step = .8 if near() else 1.6 if not far() else 4.; n = round(40/step); bay = [[e.uniform(.72, .90) for _ in range(8)] for _ in range(8)]; pts, cols = [], []
    for j in range(n+1):
        for i in range(n+1):
            x, y = min(39.99, max(.01, step*i)), min(39.99, max(.01, step*j)); d = sum(k*near_to(p, r)(x, y) for p, r, k in SPOTS); ring_ = sum(.35*max(0, 1-abs(math.hypot(x-t['at'][0], y-t['at'][1])-t['R']-1.2)/1.6) for t in (A, B))
            blot = .10*(1+math.sin(x*1.3+2*math.sin(y*.9))*math.sin(y*1.7+1.4*math.sin(x*.7))); c = bay[min(7, int(y/5))][min(7, int(x/5))]*e.uniform(.92, 1.05)*(1-.8*min(1, d+ring_*.7+blot)); pts.append((x, y, T+.003)); cols.append([c, c*.98, c*.945])
    faces(CON, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], False, cols)
    if far(): return
    tint(.28); [(bar(CON, (.01, 5*k, T), (39.99, 5*k, T), .05, .014), bar(CON, (5*k, .01, T), (5*k, 39.99, T), .05, .014)) for k in range(1, 8)]
    for _ in range(46 if near() else 0):
        p = V((e.uniform(1, 39), e.uniform(1, 39), T)); a = e.uniform(0, 6)
        for _ in range(5): a += e.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*e.uniform(.35, .9); q = V((max(.1, min(39.9, q.x)), max(.1, min(39.9, q.y)), T)); (q-p).length > .05 and bar(CON, p, q, .03, .012); p = q


def fixed():
    with here(-HALF, -HALF):
        ground(); tower(A); tower(B); vapours(); rack(); hiA, jA = sizes(A); hiB, jB = sizes(B)
        for a, z, (y, hue) in zip((-114, -106.5, -99), (hiA-4., jA[1]-3.4, 7.8), PRODUCTS): draw_off(A, a, z, y, hue, 1.72)
        for a, z, (y, hue) in zip((172, 165, 158), (hiB-3., jB[1]-3., 7.8), PRODUCTS[:2:-1]): draw_off(B, a, z, y, hue, 1.72)
        crude(); exchangers(); kettle(); pit(); coolers(); power(); bollards()


edge = lambda x, y, z=LOW: (x-HALF, y-HALF, z)
PARTS = [('Steel', None, Matrix.Identity(4), fixed)]
MARKS = {'Port_crude_in': edge(0, CRUDE_Y), 'Port_waste_out': edge(20.4, 0), **{f'Port_product_{i+1}_out': edge(0, y) for i, (y, _) in enumerate(PRODUCTS)}}
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'process_tower_g1.glb').resolve(), pictures, (HALF, HALF), 50.05)
