"""The Process Tower, grades 1 to 4, on one 40 x 40 m plot: two distillation towers in one crude oil plant.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build process_tower process_tower_g2 process_tower_g3 process_tower_g4 --out assets/buildings/process_tower

After the owner's sizes (27 Dec 2026) and the mockups docs/plans/process-tower-g1-mockup-2.jpg and process-tower-g2/g3/g4-mockup.jpg, without
any hut or open water box, as the owner asked. Places come from docs/plans/process_tower_draft.py. The other three builders only name their grade.

How it works. Crude comes in at the west edge, through a strainer and the charge pump, and is washed free of salt in the desalter between the
towers. It enters the big tower near its foot. Three cuts leave the big tower at three heights and three leave the small one; all six run over the
pipe rack to a row of valves on the west edge. Vapour leaves the domes, turns liquid in the two coolers in the north-east and gathers in the drums
beside them; pumps send part of it back up. The kettle boils the foot of the small tower. Hot products warm the crude in the four shells in
front. Salt water runs from the desalter into the pit, which skims off the oil. The pipes end at the same places in every grade.
G1 riveted and patched, a stair up each shell. G2 welded, three sections, fans over the rack. G3 clad in sheet, four sections, a lift instead of
stairs, two decks of fans, a third tank. G4 ceramic panels, sight glasses, robots that inspect the shells. scripts/process_tower_model.gd moves
the fans, the lift and the robots.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advanced_kit import *
import advanced_kit as fine_kit
G = 1

T, HALF = .15, 20.
g.DETAIL = {'near': (0., 1.), 'medium': (.075, .5), 'far': (.15, .35)}
PLUM, CREAM, OXIDE, DARKP, STEELP, GREYP, SEAM = '43354a', '9a907d', '5e2c21', '3d4245', 'b4babb', '7c8383', '433f39'
CLEAN = [(0.061, 0.865), (0.045, 0.732), (0.271, 0.154), (0.084, 0.787), (0.85, 0.67), (0.334, 0.068), (0.24, 0.428)]   # patches of the paint's picture without a chip: the lower left corner, as parts of its width and height from the top left
A = dict(at=(11.4, 28.6), R=10., rise=8., pipe=.95, seed=3, start=-20)     # the big tower; its first stair starts at -20 degrees
B = dict(at=(31.1, 8.9), R=7.5, rise=6., pipe=.65, seed=5, start=-172)
TOPS = {1: (50., 40., 2, 6, 5, -145, 145), 2: (60., 45., 3, 6, 4, -130, 125), 3: (80., 60., 4, 3, 3, 0, 0), 4: (80., 60., 4, 6, 4, 0, 0)}   # both heights, sections, courses in each, turn of each stair
LIFT = (23.4, 19.7)
FOOT, WALK, OUT = 4., .35, 1.25                  # top of the skirt; the walkway's inner and outer edge, measured from the shell
RACK, RX, RY = 5.2, (2.5, 19.), (6.4, 14.2)
PIPE = .22; FLANGE, RAIL = OXIDE, YELLOW
CRUDE_Y, OUT_Y, LOW = 17., 35., .65                         # where crude comes in, and the height of every mouth on the edge


def setup(grade):
    """Colours, sizes and materials of a grade. PLUM marks petrochemicals (owner). From G2 (Tech Level 4) the shared paint and zinc, which are chipped and rusty, give way to enamel and turned steel."""
    v = globals(); v['G'] = grade
    v.update({1: {}, 2: dict(PLUM='402c50', CREAM='a3a39f', OXIDE='63352b', FLANGE=DARKP, STEELP='bcc1c2'), 3: dict(PLUM='3b2a4c', CREAM='a7aaa7', OXIDE='6e3227', DARKP='3c4245', FLANGE='8d9494', STEELP='c3c8c9'),
        4: dict(PLUM='3a2950', CREAM='bfbdb5', OXIDE='c6cacb', DARKP='3a4043', FLANGE='c6cacb', STEELP='c6cacb', GREYP='a3a5a1', RAIL='c6cacb')}[grade])
    if grade > 1: v['PAINT'], v['ZINC'] = COAT, ALLOY
    v['PRODUCTS'] = [(13.4, STEELP), (12.6, v['OXIDE']), (11.8, v['STEELP']), (9.4, v['OXIDE']), (8.6, v['STEELP']), (7.8, v['DARKP'] if grade < 4 else v['STEELP'])]; v['PRODUCTS'][0] = (13.4, v['STEELP'])
    a, b, parts, na, nb, ta, tb = TOPS[grade]; A.update(top=a, parts=parts, courses=na, turn=ta, hue=v['PLUM'] if grade < 4 else v['CREAM']); B.update(top=b, parts=parts, courses=nb, turn=tb, hue=v['CREAM'])


def here(x, y, z=0., turn=0.): return placed(Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(turn, 4, 'Z'))
def block(x0, x1, y0, y1, z0, z1, m=None):
    m = m or PAINT
    c, size = V(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)), (x1-x0, y1-y0, z1-z0)
    if m != PAINT or G > 1: return box(m, c, size)
    o = V((23.5, 23.5, 32.)); GRAIN[0] = min(.05, .16/max(size)); o = V((23.5, 23.5, 32.))*.05/GRAIN[0]   # clean paint: drawn where the picture has no chips, then put in its place
    with placed(Matrix.Translation(-o)): box(m, c+o, size)
    GRAIN[0] = 1.
def polar(r, a, z=0.): return V((r*math.cos(a), r*math.sin(a), z))
def sizes(t):
    """Where the dome begins, and the flanges from the foot up."""
    hi = t['top']-2.2*t['pipe']-.75-t['rise']; return hi, [FOOT+(hi-FOOT)*i/t['parts'] for i in range(t['parts']+1)]


# ------------------------------------------------------------------ pipes
def collar(p, d, r, hue=SEAM, wide=1.42, t=.07):
    if far() or (r < .25 and not near()): return
    keep = TINT[:]; k = ZINC if hue == STEELP else PAINT
    with spot(p, d): tint(.8, hue); rev(k, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 16); tint(.5); near() and r > .4 and bolts(t+.01, r*(1+wide)/2, 10, .06)
    TINT[:] = keep
def pipe(pts, r, hue=None, m=None, bend=None, v=.95, every=5.5, n=16, ends=True):
    """A pipe with a bolted joint near each bend and every few metres."""
    pts = [V(p) for p in pts]; bend = bend or r*2.4; m = ZINC if hue == STEELP else m or PAINT; n = n if r > .3 else 12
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
    if G > 2:
        with spot(p+away*(s*.5+.14), away): tint(1., '3f6f86' if G == 3 else 'd8d6cf'); rev(PAINT, [(0, r*.5), (0, r*.85), (r*1.5, r*.85), (r*1.7, r*.6), (r*1.7, 0)], 14); tint(1., YELLOW if G == 3 else ORANGE); far() or rev(PAINT, [(r*1.7, r*.3), (r*2., r*.3), (r*2., 0)], 10)
        return
    with spot(p+away*(s*.5+.22), away): tint(1., 'a5382c'); far() and rev(PAINT, [(0, r), (.03, r), (.03, 0)], 10); far() or handwheel(r, 5, PAINT, .030)
def saddle(x, y, z, r, axis='X', top=None, w=.55, m=CON):
    """Two concrete feet under a lying shell; `x`, `y` give its middle and `axis` the way it lies."""
    d, e = (w, r*1.7) if axis == 'X' else (r*1.7, w); tint(.72); box(m, (x, y, (T+z-r*.62)/2), (d, e, z-r*.62-T)); tint(.5); far() or box(RUST, (x, y, z-r*.62), (d*.7 if axis == 'X' else e*0+r*1.8, r*1.8 if axis == 'X' else d*0+w*.7, .16))


def vessel(p, L, r, hue, axis='X', m=None, feet=(.2, .8), v=.95, heads=True, seed=1, low=True):
    """A lying pressure vessel: rounded ends, bolted flanges, a belt of plate seams, streaks down its sides."""
    x, y, z = p; e = random.Random(seed); m = m or PAINT; n = 28 if r > 1 else 20; m = ZINC if hue in ('aeb1ad', 'a3a8a6', 'b4ad9b', STEELP) else m; k = max(2, round(L/2.4))
    if m == PAINT and G < 2: q = min(.09/(.4*L), .04/(.4*math.tau*r)); a, b = CLEAN[seed % 3]; GRAIN[0] = q; base = [(1-b)/q, a/q]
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
def courses(R, z0, z1, n, hue, seed, runs):
    """G1 and G2: courses of curved plate, ten to a round. G1 is riveted, every plate has a shade of its own and a few came from elsewhere; G2 is welded."""
    e = random.Random(seed); P = 10; nx, ny = (5, 4) if near() else (3, 2) if not far() else (3, 1); h = (z1-z0)/n; old = G == 1
    for j in range(n):
        off = math.tau/P*((j % 2)*.5+e.uniform(-.06, .06)); lo = z0+j*h
        for i in range(P):
            pick = e.random()+(0 if old else .06); base = lin(hue, e.uniform(.84, 1.08) if old else e.uniform(.94, 1.03)); base = blend(base, lin('7d747c'), e.uniform(.0, .34)) if old and R > 8 else base; base = lin('858a89' if pick < .06 else 'a89a7c', e.uniform(.9, 1.06)) if old and R > 8 and pick < .11 else blend(base, lin('b9b6be' if R > 8 else 'b9bfb6'), e.uniform(.10, .26)*(1 if old else .5)) if pick < .10 and not (old and R > 8) else blend(base, lin('241a30' if R > 8 else '8b8171'), e.uniform(.3, .6)*(1 if old else .6)) if pick < .20 else base   # G1's grey and cream sheets are repairs with whatever was at hand
            worn = old and e.random() < .10; u, w = (e.random(), e.random()) if worn else e.choice(CLEAN); fine = .30 if worn else .016; pts, cols, uvs = [], [], []
            for k in range(ny+1):
                for q in range(nx+1):
                    a = off+math.tau*(i+q/nx)/P; z = lo+h*k/ny; rim = max(abs(2*q/nx-1), abs(2*k/ny-1)) if not far() else 0
                    pts.append(polar(R, a, z)); cols.append(weather(blend(base, STAIN, (.16 if old else .0) if rim > .99 else 0), a, z, R, runs)); uvs.append(((a-off-math.tau*i/P)*R*fine+u, (z-lo)*fine+(w if worn else 1-w)))
            faces(PAINT, pts, [(k*(nx+1)+q, k*(nx+1)+q+1, (k+1)*(nx+1)+q+1, (k+1)*(nx+1)+q) for k in range(ny) for q in range(nx)], True, cols, uvs)
            if near(): a = off+math.tau*i/P; tint(e.uniform(.42, .60) if old else .72, hue); g.box(PAINT, polar(R+.004, a, lo+h/2), (.025, .06 if old else .035, h), a)
        if j and not far():
            w = .055 if old else .03; tint(e.uniform(.50, .66) if old else .82, hue); rev(PAINT, [(lo-w, R-.01), (lo-w, R+.022), (lo+w, R+.022), (lo+w, R-.01)], 60)
            if near() and old: tint(.42); [box(IRON, polar(R+.03, math.tau*(q+.5)/40, lo), (.05, .10, .10), math.tau*(q+.5)/40) for q in range(40)]
def cladding(R, z0, z1, n, hue, seed, runs):
    """G3: narrow upright sheets over the insulation, held by bands. G4: large ceramic panels with even joints."""
    e = random.Random(seed); sheet = G == 3; P = (60 if R > 8 else 48) if sheet else 14; nx = 1 if sheet else 4 if near() else 3 if not far() else 2; ny = (3 if near() else 1) if sheet else 2 if near() else 1; P = P//(1 if not far() else 2) if sheet else P; h = (z1-z0)/n; m = PAINT if sheet else CERAMIC; tone = [e.uniform(.93, 1.04) for _ in range(P)]; odd = R > 8 and G == 3
    for j in range(n):
        lo = z0+j*h; off = 0 if sheet else math.pi/P*(j % 2)
        for i in range(P):
            c = lin(hue, tone[i]*(e.uniform(.97, 1.02) if sheet else e.uniform(.96, 1.02))); q = random.Random(f'{seed} {j} {i//5}').random() if odd else 1; c = blend(c, lin('b9b6be'), .10) if q < .09 else blend(c, lin('241a30'), .45) if q < .22 else c; u, w = e.random(), e.random(); pts, cols, uvs = [], [], []
            for k in range(ny+1):
                for q in range(nx+1): a = off+math.tau*(i+q/nx)/P; z = lo+h*k/ny; pts.append(polar(R, a, z)); cols.append(weather(c, a, z, R, runs)); uvs.append((a*R*.25+u, z*.25+w))
            faces(m, pts, [(k*(nx+1)+q, k*(nx+1)+q+1, (k+1)*(nx+1)+q+1, (k+1)*(nx+1)+q) for k in range(ny) for q in range(nx)], True, cols, uvs)
            if near() and (not sheet or i % 3 == 0): a = off+math.tau*i/P; tint(.80 if sheet else .42, hue if sheet else '6a6a66'); g.box(PAINT, polar(R+.006, a, lo+h/2), (.04 if sheet else .016, .06 if sheet else .035, h), a)
        if j and not far():
            w, o = (.09, .05) if sheet else (.02, .008); tint(.8 if sheet else .42, STEELP if sheet else '6a6a66'); rev(ZINC if sheet else PAINT, [(lo-w, R-.01), (lo-w, R+o), (lo+w, R+o), (lo+w, R-.01)], 60)
def skin(R, z0, z1, n, hue, seed, runs): (courses if G < 3 else cladding)(R, z0, z1, n, hue, seed, runs)
def dome(R, z0, rise, hue, seed, runs):
    e = random.Random(seed+9); H, M = (4, 12) if near() else (3, 9) if not far() else (2, 4); m = CERAMIC if G == 4 else PAINT; clean = G < 2; prof = [(z0+rise*math.sin(math.pi/2*t/M), R*math.cos(math.pi/2*t/M)) for t in range(M+1)]
    for q in range(16):   # sixteen gores, each one smooth sheet between two ribs
        base = lin(hue, e.uniform(.86, 1.06) if G == 1 else e.uniform(.95, 1.03)); pts, cols, uvs = [], [], []
        for z, r in prof:
            for i in range(H+1): a = math.tau*(q+i/H)/16; pts.append(polar(max(r, .02), a, z)); cols.append(weather(base, a, z+e.uniform(0, .4), R, runs)); uvs.append((CLEAN[q % 3][0]+math.tau*i/H/16*R*.016, 1-CLEAN[q % 3][1]+(z-z0+R-r)*.008) if clean else (a*R*.25, (z-z0+R-r)*.25))
        faces(m, pts, [(j*(H+1)+i, j*(H+1)+i+1, (j+1)*(H+1)+i+1, (j+1)*(H+1)+i) for j in range(M) for i in range(H)], True, cols, uvs)
    if far(): return
    S = 8 if near() else 5; rib = [(z0+rise*math.sin(math.pi/2*t/S), R*math.cos(math.pi/2*t/S)) for t in range(S+1)]
    for i in range(16):
        a = math.tau*i/16; tint(e.uniform(.62, .80) if G < 3 else .7, hue if G < 3 else STEELP); [bar(PAINT if G < 3 else ZINC, polar(r0+.03, a, za+.03), polar(max(r1, 1.6)+.0, a, zb+.03), .13, .10) for (za, r0), (zb, r1) in zip(rib, rib[1:]) if r0 > 1.65]
    for t in (.3, .58, .8) if G < 4 else (.45,): z, r = z0+rise*math.sin(math.pi/2*t), R*math.cos(math.pi/2*t); tint(.58, hue); rev(PAINT, [(z-.06, r+.03), (z-.05, r+.06), (z+.05, r+.03), (z+.05, r-.04)], 48)
    z = z0+rise; tint(.8, SEAM); rev(PAINT, [(z-.36, 1.75), (z+.02, 1.75), (z+.10, 1.6), (z+.10, 0)], 28); tint(.5); bolts(z+.12, 1.55, 24, .09)
def joint(R, z, k):
    """The thick pair of flanges between two sections."""
    if far(): tint(.95, FLANGE); return rev(PAINT, [(z-.45, R), (z-.45, R+.34), (z+.45, R+.34), (z+.45, R)], round(30/g.DETAIL[g.LOD][1]))   # as round as the shell, or it would dip in and out of it
    for u, v_ in ((-.45, -.04), (.04, .45)): tint(1., FLANGE); rev(ZINC if G > 2 else PAINT, [(z+u, R-.02), (z+u, R+.34), (z+v_, R+.34), (z+v_, R-.02)], 60)
    if near(): tint(.42); [box(IRON, polar(R+.22, math.tau*i/k, z+s*.49), (.13, .13, .10), math.tau*i/k) for i in range(k) for s in (-1, 1)]; tint(.6, FLANGE); [box(PAINT, polar(R+.17, math.tau*(i+.5)/k*2, z-.60), (.30, .05, .30), math.tau*(i+.5)/k*2) for i in range(k//2)]
def walkway(R, z, gap, brackets=30, door=None):
    """A steel deck round the shell at height z; `gap` is where a stair comes up through it, from and to in radians."""
    whole = gap is None; g0, g1 = sorted(gap or (0., 0.)); open_ = lambda a, b: door is not None and abs((((a+b)/2-door+math.pi) % math.tau)-math.pi) < .85/R; span = math.tau-(g1-g0); N = 60 if near() else 40 if not far() else 24; r0, r1 = R+.33, R+OUT
    tint(.52); A_ = [g1+span*i/N for i in range(N+1)]
    for a, b in zip(A_, A_[1:]): g.hexa(ZINC, [polar(r, t, q) for q in (z-.09, z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))])
    if far(): tint(.95, RAIL); [bar(PAINT, polar(r1-.05, a, z+1.05), polar(r1-.05, b, z+1.05), .09) for a, b in zip(A_, A_[1:])]; return
    brackets = brackets if near() else 12
    for i in range(brackets):
        a = g1+span*(i+.5)/brackets; tint(.62, DARKP); bar(PAINT, polar(R, a, z-.18), polar(r1-.03, a, z-.18), .10, .16); bar(PAINT, polar(R, a, z-1.25), polar(r1-.15, a, z-.24), .09)
    n = 44 if near() else 24; P_ = [g1+span*i/n for i in range(n+1)]; w = .05; tint(.95, RAIL)
    ends = [(polar(r0+.02, a, z), polar(r1-.05, a, z)) for a in (P_[0], P_[-1])]
    for a, b in zip(P_, P_[1:]):
        if open_(a, b): continue
        [bar(PAINT, polar(r1-.05, a, z+h), polar(r1-.05, b, z+h), w) for h in (.55, 1.1)]; bar(PAINT, polar(r1-.05, a, z), polar(r1-.05, a, z+1.1), w); near() and bar(PAINT, polar(r1-.03, a, z+.07), polar(r1-.03, b, z+.07), .02, .14)
    for p, q in () if whole else ends[1:] if gap[1] > gap[0] else ends[:1]: [bar(PAINT, p+UP*h, q+UP*h, w) for h in (.55, 1.1)]; bar(PAINT, q, q+UP*1.1, w)   # the far side of the opening; the near side is where one steps off the stair
def flight(R, a0, turn, z0, z1):
    """A stair up the shell; `turn` in radians, negative clockwise."""
    n = round((z1-z0)/(.21 if near() else .5 if not far() else 1.5)); r0, r1 = R+.10, R+1.12; at = lambda i, r, dz=0.: polar(r, a0+turn*i/n, z0+(z1-z0)*i/n+dz); run_ = abs(turn)*(R+.6)/n
    tint(.55); far() or [box(ZINC, at(i+.5, (r0+r1)/2, .02), (r1-r0, run_*.96+.03, .05), a0+turn*(i+.5)/n) for i in range(n)]
    k = max(8, round(abs(turn)*(R+1)/(1.5 if near() else 2.4 if not far() else 3.))); q = [(a0+turn*i/k, z0+(z1-z0)*i/k) for i in range(k+1)]
    for (a, za), (b, zb) in zip(q, q[1:]):
        if far(): tint(.5); g.hexa(ZINC, [polar(r, t, z+d) for d in (-.07, 0) for r, t, z in ((r0, min(a, b), za if a < b else zb), (r1, min(a, b), za if a < b else zb), (r1, max(a, b), zb if a < b else za), (r0, max(a, b), zb if a < b else za))])   # from afar the steps run together
        tint(.62, DARKP); [bar(PAINT, polar(r, a, za-.04), polar(r, b, zb-.04), .07, .30) for r in (r0, r1)]; tint(.95, YELLOW); [bar(PAINT, polar(r1, a, za+h), polar(r1, b, zb+h), .05 if not far() else .09) for h in ((.6, 1.1) if not far() else (1.1,))]
        if not far(): bar(PAINT, polar(r1, a, za), polar(r1, a, za+1.1), .05); tint(.6, DARKP); bar(PAINT, polar(R, a, za-.85), polar(r1, a, za-.2), .08) if za > z0+1.3 else None
def manway(R, a, z, r=.62):
    with spot(polar(R-.05, a, z), polar(1, a)):
        if far(): tint(.6, STEELP); return rev(ZINC, [(0, r), (.3, r), (.3, 0)], 10)
        tint(.75, STEELP); rev(ZINC, [(0, r*.86), (.26, r*.86), (.26, r*1.1), (.34, r*1.1), (.36, r*1.1), (.44, r*1.1), (.48, r*.8), (.48, 0)], 24); tint(.45); bolts(.46, r*.98, 16, .07); near() and bar(IRON, (-.2, 0, .55), (.2, 0, .55), .05)
def flights(t):
    """The stairs of a tower: (start and turn in radians, from height, to height), one for each section up to G2."""
    out, a, w = [], math.radians(t['start']), math.radians(t['turn']); J = sizes(t)[1]; z = T+.45
    for top in J[1:] if t['turn'] else (): out.append((a, w, z, top+.62)); a += w+math.copysign(math.radians(14), w); z = top+.62
    return out
def climbs(t, a):
    """The heights at which somebody on this tower's stairs or walkways passes the angle `a` (radians)."""
    out = [z+.62 for z in sizes(t)[1][1:]]
    for a0, w, z0, z1 in flights(t): part = ((a-a0)*math.copysign(1, w) % math.tau)/abs(w); part <= 1 and out.append(z0+(z1-z0)*part)
    return out
def clear(t, a, z):
    """The height nearest to z where a pipe or bracket is not in the way of whoever climbs past."""
    w = climbs(t, a); ok = lambda v: not any(-.65 < v-q < 2.45 for q in w); return z if ok(z) else min((v for q in w for v in (q-.7, q+2.5) if ok(v)), key=lambda v: abs(v-z))
def stripe(R, z0, z1, hue):
    """A painted band, a little proud of the panels, which are flatter from afar."""
    o = .03 if near() else .10 if not far() else .22; tint(1., hue); rev(PAINT, [(z0, R-.02), (z0, R+o), (z1, R+o), (z1, R-.02)], 72 if near() else 48 if not far() else round(30/g.DETAIL[g.LOD][1]))
def fittings(R, joints, decks, eye):
    """G3: caged ladders from walkway to walkway, cabinets and cables. G4: a duct behind the pipes, a teal band and a sight glass on every section."""
    side = math.radians(-141); foot = [T+.5]+decks
    with here(0, 0, 0, side):
        for z0, z1 in zip(foot, decks): ladder((R+1.40, -.24, 0), (R+1.40, .24, 0), z0, z1+1.1, STEELP, ZINC, (1, 0, 0)); far() or [(tint(.6, DARKP), bar(PAINT, (R, y, q), (R+1.38, y, q), .06)) for q in (z0+(z1-z0)*k for k in (.3, .62)) for y in (-.24, .24)]
    if G == 3:
        for z in ([FOOT+.6]+decks)[:-1] if not far() else ():
            for a in (side+.16, side-.30, eye+.22):
                with here(0, 0, z, a): tint(.95, GREYP); box(PAINT, (R+.17, 0, 1.45), (.30, .8, 1.0)); tint(.5, DARKP); near() and box(PAINT, (R+.325, .3, 1.45), (.02, .06, .2)); tint(.7, STEELP); bar(ZINC, (R+.08, 0, 1.95), (R+.08, 0, 5.2), .12, .06)
        return
    for z in joints[:-1]: stripe(R, z+.32, z+3.32, PLUM)   # three metres tall, below the sight glass
    W = 1.05
    for z0, z1 in zip(joints, joints[1:]):
        a, b = z0+3.6, z1-1.9; n = max(3, round((b-a)/1.15))
        with placed(Matrix.Rotation(eye+math.pi/2, 4, 'Z') @ Matrix.Translation(V((0, -R, 0)))):
            tint(.10); box(BLACK, (0, -.02, (a+b)/2), (2*W, .16, b-a)); tint(.8, STEELP)
            for x0, x1, h0, h1 in ((-W-.2, -W+.06, a-.2, b+.2), (W-.06, W+.2, a-.2, b+.2), (-W, W, a-.2, a+.06), (-W, W, b-.06, b+.2)): box(ZINC, ((x0+x1)/2, -.16, (h0+h1)/2), (x1-x0, .62, h1-h0))
            for i in range(n):
                z = a+.10+(b-a-.2)*i/n; tint(.75, STEELP); box(ZINC, (0, -.22, z+.05), (2*W, .30, .07)); tint(1.05, 'e3a23c'); box(PAINT, (0, -.23, z+.20), (2*W, .28, .22)); near() and [(tint(.5), box(ZINC, (x, -.30, z+.40), (.16, .10, .10))) for x in (-.6, 0, .6)]
            if near(): tint(.4); [box(IRON, (x, -.48, a+(b-a)*k/9), (.09, .06, .09)) for x in (-W-.07, W+.07) for k in range(10)]
            tint(1.); far() or faces(PANE, [V((-W, -.42, a)), V((W, -.42, a)), V((W, -.42, b)), V((-W, -.42, b))], [(0, 1, 2, 3)])
def spine(t, a, z1, w):
    """G4: a dark duct behind the pipes that come down a shell, cut off at an angle at its ends."""
    R = t['R']; z0 = 4.8 if R > 8 else 6.2   # above the kettle's pipe on the small tower
    with here(*t['at']), placed(Matrix.Rotation(math.radians(a)+math.pi/2, 4, 'Z') @ Matrix.Translation(V((0, -R, 0)))):
        y = R-math.sqrt(R*R-w*w/4)+.02; tint(1., '3a4043'); rows = [z0+(z1-z0)*i/12 for i in range(13)] if not far() else [z0, z1]
        for i, (a0, b0) in enumerate(zip(rows, rows[1:])): cut = .5 if i in (0, len(rows)-2) else 0; tint(.9+.1*(i % 2), '3a4043'); g.hexa(PAINT, [(x*w/2, q, h) for h in (a0+.02, b0-.02) for x, q in ((-1, -.30), (1, -.30), (1, y), (-1, y))])
        for x in (-1, 1): tint(.8, STEELP); far() or bar(ZINC, (x*w/2, -.31, z0), (x*w/2, -.31, z1), .09, .07)
def tower(t):
    R = t['R']; hi, joints = sizes(t); runs = streaks(R, tuple(joints[1:])+(hi+t['rise']*.8,), t['seed'], round((80 if R > 8 else 60)*{1: 1.7 if R > 8 else 1, 2: 0, 3: 0, 4: 0}[G])); stairs = flights(t); hole = math.radians(17 if R > 8 else 21); eye = math.radians(-52 if R > 8 else -118)
    with here(*t['at']):
        tint(.70); rev(CON, [(T-.02, R+1.0), (.55, R+1.0), (.62, R+.92), (.62, R-.4)], 60)
        # The skirt: dark plate with stiffeners, bolted to the concrete, with a doorway.
        r = R*.985; c = lin(DARKP, .62); rev(PAINT, [(.6, r), (1.4, r), (FOOT, r)], 60, [blend(c, STAIN, .5 if G < 2 else .10), c, c]); k = 30; door = math.radians(-118 if R > 8 else -118); tint(.5, DARKP); rev(PAINT, [(.6, r), (.6, r+.42), (.72, r+.42), (.72, r)], 60)
        if not far(): tint(.75, DARKP); [bar(PAINT, polar(r+.10, a, .7), polar(r+.10, a, FOOT-.5), .07, .24) for a in (math.tau*(i+.5)/k for i in range(k)) if abs(a-math.tau-door) > .13]; tint(.45); near() and [box(IRON, polar(r+.30, math.tau*i/k, .80), (.13, .13, .22), math.tau*i/k) for i in range(k)]
        with placed(Matrix.Rotation(door+math.pi/2, 4, 'Z') @ Matrix.Translation(V((0, -r, 0)))): tint(.8, GREYP); block(-.75, .75, -.20, .1, .62, 2.95); tint(.40, DARKP); block(-.52, .52, -.24, -.18, .66, 2.72); tint(.7); far() or box(IRON, (.36, -.27, 1.65), (.05, .08, .22))
        for i, (z0, z1) in enumerate(zip(joints, joints[1:])): skin(R, z0, z1, t['courses'], t['hue'], t['seed']+20*i, runs)
        dome(R, hi, t['rise'], t['hue'], t['seed'], runs); [joint(R, z, 48 if R > 8 else 40) for z in joints]; decks = [z+.62 for z in joints[1:]]; bridge = math.atan2(LIFT[1]-t['at'][1], LIFT[0]-t['at'][0]) if G > 2 else None
        for i, z in enumerate(decks):
            if stairs: e = stairs[i][0]+stairs[i][1]; walkway(R, z, (e-hole, e) if stairs[i][1] > 0 else (e, e-hole))
            else: walkway(R, z, None, door=bridge)
        for a, w, z0, z1 in stairs: flight(R, a, w, z0, z1)
        if G == 2 and R > 8: [stripe(R, z-.38, z+1.62, 'dcdad3') for z in decks[:-1]]; stripe(R, hi-2.05, hi-.05, 'dcdad3')   # two metres of white behind every walkway; the top one lies below the dome
        if G > 2: fittings(R, joints, decks, eye)
        # The vapour pipe's foot on the dome.
        z = hi+t['rise']; tint(.9); p = t['pipe']; far() or rev(ZINC, [(z+.1, p*1.5), (z+.28, p*1.5), (z+.28, p)], 24)
        for z0, z1 in zip(joints, joints[1:]):
            for q in (.24, .60) if G < 4 else (): manway(R, eye, clear(t, eye, z0+(z1-z0)*q+.4))
def draw_off(t, a, z, y, hue, stand, into=None):
    """A product leaves the shell at height z, runs straight down beside it and over the rack to its place in the row."""
    (cx, cy), R = t['at'], t['R']; a = math.radians(a); z = clear(t, a, z); u = polar(1, a); c = V((cx, cy, 0)); foot = c+u*(R+stand); big = R > 8; run_z = RACK+PIPE+.10; cross = 6.45
    with spot(c+u*(R-.1)+UP*z, u): tint(1., OXIDE); far() or rev(PAINT, [(0, .52), (.20, .52), (.20, PIPE), ], 20); tint(.5); bolts(.22, .42, 10, .06)
    if big: pts = [c+u*(R+.05)+UP*z, foot+UP*z, foot+UP*cross, V((foot.x, y, cross)), V((foot.x, y, run_z)), V((.95, y, run_z)), V((.95, y, LOW)), V((.12, y, LOW))]
    else: pts = [c+u*(R+.05)+UP*z, foot+UP*z, foot+UP*cross, V((21.5-(y-7.8)*.85, foot.y, cross)), V((21.5-(y-7.8)*.85, y, cross)), V((21.5-(y-7.8)*.85, y, run_z)), V((.95, y, run_z)), V((.95, y, LOW)), V((.12, y, LOW))]
    if into: pts = [pts[0], pts[1], foot+UP*into[2], V((foot.x, into[1], into[2]))]
    pipe(pts, PIPE, hue, bend=.5, every=6.5)
    if into is None: mouth((0, y, LOW), (-1, 0, 0), PIPE, hue); valve((.95, y, 2.05), (-1, 0, 0), .27, .40)
    if far(): return
    k = int((z-cross)/5.); tint(.6, DARKP)
    for i in range(1, k+1):
        q = cross+(z-cross)*i/(k+.6)
        q = clear(t, a, q)
        [bar(PAINT, c+u*(R-.02)+UP*q+V((-u.y, u.x, 0))*s*.2, foot+UP*q+V((-u.y, u.x, 0))*s*(PIPE+.03), .07, .10) for s in (-1, 1)]; q < z-.6 and collar(foot+UP*q, UP, PIPE, DARKP, 1.25, .08)
def vapours():
    """Both domes breathe into the coolers; the high pipes hold on to the shells they pass."""
    for t, x, y, k in ((A, 23.9, 31.6, (.4, .72)), (B, 37.6, 16.2, (.4, .68))):
        cx, cy = t['at']; r = t['pipe']; hi = sizes(t)[0]; z = t['top']-r*1.18; top = hi+t['rise']
        end = [(x, y, 8.1)] if t is A else [(x, y, 11.), (x, 22.6, 11.), (x, 22.6, 8.1 if G < 4 else 5.2)] if G < 4 else [(x, y, 9.), (x, 25.2, 9.), (x, 25.2, 4.6), (x, 24.2, 4.6)]
        tint(.92); tube(ZINC, [(cx, cy, top+.1), (cx, cy, z), (x, y, z), *end], r, 24, r*2.); d = (V((x, y, 0))-V((cx, cy, 0))); L = d.length; u = d.normalized(); w = V((-u.y, u.x, 0))
        if far(): continue
        for q in (.38, .72): collar(V((cx, cy, z))+u*L*q, u, r, STEELP, 1.16, .10)
        for q in range(int(top/6)): h = z-3.4-q*5.6; h > 12 and collar((x, y, h), UP, r, STEELP, 1.16, .10)
        around = math.atan2(d.y, d.x)
        for h in k if G < 3 else (.22, .47, .74, .93):
            h = clear(t, around, hi*h); h = h if all(not -.65 < h-1.5-q < 2.45 for q in climbs(t, around)) else clear(t, around, h+4.)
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
    # Gas and vapour from other modules come in at the north-west and enter just above the skirt.
    e = V((1.75, OUT_Y, 0))-V((*A['at'], 0)); u = e.normalized(); q = .22; mouth((0, OUT_Y, .45), (-1, 0, 0), q, STEELP); pipe([(.05, OUT_Y, .45), (1.75, OUT_Y, .45), (1.75, OUT_Y, 6.4), V((*A['at'], 6.4))+u*(A['R']-.1)], q, STEELP, bend=.5, ends=False); far() or collar(V((*A['at'], 6.4))+u*(A['R']+.15), u, q, OXIDE, 1.8); valve((1.75, OUT_Y, 2.2), (-1, 0, 0), .27, .42)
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
    for x, hue, s in ((3.4, CREAM, 6), (11.2, PLUM, 8)):
        vessel((x, 10.6, 6.55), 7., .80, hue, feet=(), seed=s)
        for q in (1.5, 5.5): tint(.6, DARKP); block(x+q-.12, x+q+.12, 9.95, 11.25, RACK, 6.1)
        far() or [tint(.5), tube(ZINC, [(x+3.5, 10.6, 7.3), (x+3.5, 10.6, 7.75)], .13, 10), collar((x+3.5, 10.6, 7.75), UP, .13)]
    gauge((8.2, 9.76, 6.7), '-Y', .16)
    for i, (x, y) in enumerate(((4.6, 13.4), (7.4, 9.4), (10.8, 8.6), (13.8, 7.8), (16.9, 9.4))):
        pump(x, 8.6, 0., 1.15, ('46565e', PLUM)[i % 2]); z = RACK+PIPE+.1-.15
        far() or pipe([(x, 9.69, 1.8), (x, 9.69, 4.35), (x, y, 4.35), (x, y, z)] if abs(y-9.69) > .5 else [(x, 9.69, 1.8), (x, 9.69, 4.6), (x, y, 5.1), (x, y, z)], .14, OXIDE if i % 2 else STEELP, bend=.22)
        far() or pipe([(x, 10.3, 1.12), (x, 11.4, 1.12), (x, 11.4, 4.4), (x, 10.75, 5.0), (x, 10.75, 5.9)], .15, STEELP, bend=.3); valve((x, 11.4, 2.3), (0, 1, 0), .22, .34) if not far() else None
def fan_spots():
    """Middle and radius of every fan over the rack: ten on each deck, eight larger ones at G4."""
    if G == 4: return [(4.6+4.25*i, y, 11.35, 1.62) for i in range(4) for y in (7.6, 12.4)]
    return [(3.9+3.55*i, y, z, 1.36) for z in ((9.35,), (9.35, 13.75))[G-2] for i in range(5) for y in (7.6, 12.4)]
def fan_deck():
    """Fans draw air through finned tubes that hold the products; a walkway runs round the lower deck."""
    x0, x1, y0, y1 = 2.2, 19.8, 5.2, 14.8; X = [RX[0]+(RX[1]-RX[0])*i/4 for i in range(5)]; shell, tall = {2: ('8b8f8d', 1.), 3: (PLUM, 1.), 4: (CREAM, 3.)}[G]; levels = (8.1, 12.5) if G == 3 else (8.1,)
    for x in X:
        for y in RY: tint(.62, DARKP); bar(PAINT, (x, y, RACK), (x, y, levels[-1]), .28); far() or [bar(PAINT, (x, y, 6.6), (x, y+(1.1 if y == RY[0] else -1.1), 7.8), .10)]
    for n, z in enumerate(levels):
        tint(.6, DARKP); [bar(PAINT, (x0, y, z-.12), (x1, y, z-.12), .22, .26) for y in RY]; [bar(PAINT, (x, y0, z-.12), (x, y1, z-.12), .22, .26) for x in X]
        # The finned tubes, open at the sides, between two header boxes; the box above gathers the air for the fans.
        tint(.52); block(x0+.45, x1-.45, y0+.35, y1-.35, z+.02, z+.34, ZINC); k = 64 if near() else 0; tint(.85); [box(ZINC, (x0+.6+(x1-x0-1.2)*i/k, y, z+.18), (.05, .06, .30)) for i in range(k+1 if k else 0) for y in (y0+.33, y1-.33)]
        for x in (x0+.25, x1-.25): tint(1., STEELP); block(x-.25, x+.25, y0+.2, y1-.2, z-.05, z+.55, ZINC)
        h = z+1.15 if G < 4 else z+3.15; tint(.95, shell)
        if G < 4: block(x0+.1, x1-.1, y0+.1, y1-.1, z+.42, h, PAINT); tint(.7, DARKP); block(x0+.08, x1-.08, y0+.08, y1-.08, z+.42, z+.56); far() or [(tint(.75, shell), box(PAINT, (x, y, (z+.56+h)/2), (.10, .05, h-z-.60))) for x in X[1:4]+[4.6, 8.7, 12.8, 16.9] for y in (y0+.09, y1-.09)]
        else:
            for a, b in ((x0+.1, 6.65), (6.75, 10.95), (11.05, 15.15), (15.25, x1-.1)): tint(1., shell); plated([(a, y0+.9, z+.45), (b, y0+.9, z+.45), (b, y1-.9, z+.45), (a, y1-.9, z+.45), (a, y0+.05, z+1.5), (b, y0+.05, z+1.5), (b, y1-.05, z+1.5), (a, y1-.05, z+1.5)], .05, CERAMIC); plated([(a, y0+.05, z+1.5), (b, y0+.05, z+1.5), (b, y1-.05, z+1.5), (a, y1-.05, z+1.5), (a, y0+.45, h), (b, y0+.45, h), (b, y1-.45, h), (a, y1-.45, h)], .05, CERAMIC)
            tint(1., PLUM); block(x0+.12, x1-.12, y0+.03, y0+.09, z+1.44, z+1.56); far() or [(tint(.5, DARKP), box(PAINT, (x, y0+.30, z+2.35), (1.5, .30, .8))) for x in (4.6, 8.85, 13.1, 17.35)]
        if n: continue
        # Walkway with its rail, and the pipes that join the headers to the rack below.
        w = .95; tint(.52); [block(*q, z-.06, z, ZINC) for q in ((x0-w, x1+w, y0-w, y0), (x0-w, x1+w, y1, y1+w), (x0-w, x0, y0, y1), (x1, x1+w, y0, y1))]; c = [(x0-w, y0-w), (x1+w, y0-w), (x1+w, y1+w), (x0-w, y1+w), (x0-w, y0-w)]; pts = [V((*a, z)).lerp(V((*b, z)), i/m) for a, b in zip(c, c[1:]) for m in [max(1, round((V(b+(0,))-V(a+(0,))).length/(1.5 if near() else 3.)))] for i in range(m)]; tint(.95, RAIL)
        for a, b in zip(pts, pts[1:]+pts[:1]): [bar(PAINT, a+UP*q, b+UP*q, .05) for q in ((.55, 1.1) if not far() else (1.1,))]; bar(PAINT, a, a+UP*1.1, .05)
        if not far(): tint(.6, DARKP); [bar(PAINT, (x, y, z-.14), (x, y+s*w, z-.14), .10, .14) for x in X for y, s in ((y0, -1), (y1, 1))]
    for x, y, q in ((x1-.25, 13.4, 5.7), (x1-.25, 8.6, 5.7), (x0+.25, 12.6, 5.7), (x0+.25, 9.4, 5.7)):
        X_ = 18.6 if x > 10 else 3.; far() or pipe([(X_, y, q), (X_, y, 7.3), (x, y, 7.3), (x, y, 8.1)], .17, STEELP, bend=.3)
        if len(levels) > 1: e = x+(.55 if x > 10 else -.55); far() or pipe([(x, y, 8.6), (e, y, 8.6), (e, y, 12.75), (x, y, 12.75)], .15, STEELP, bend=.3)
def fan_case_on(x, y, z, r):
    with spot((x, y, z)):
        h = .62; n = 28; tint(.95, STEELP if G > 2 else '8f9698'); rev(ZINC, [(-.02, r+.16), (.10, r+.05), (h-.06, r), (h, r+.07), (h+.03, r)], n); tint(.45); rev(ZINC, [(h+.03, r), (h+.03, r-.04), (.02, r-.04)], n); tint(.10); rev(BLACK, [(.03, r-.03), (.03, 0)], n)
        if not far(): tint(.5, DARKP); [bar(PAINT, (-r*math.cos(q), -r*math.sin(q), .13), (r*math.cos(q), r*math.sin(q), .13), .10, .07) for q in (.4, .4+math.pi/2)]; rev(PAINT, [(.10, .26), (.34, .26), (.34, 0)], 12)
        if near() and G > 2: tint(.75); [g.torus(ZINC, (0, 0), h+.02, q*r, .014, 28, 5) for q in (.4, .72)]; [bar(ZINC, (r*math.cos(q), r*math.sin(q), h+.02), (-r*math.cos(q), -r*math.sin(q), h+.02), .024) for q in (math.pi*i/4 for i in range(4))]
def blade(r):
    """The turning part of one fan, drawn round its own middle."""
    k = 6 if G < 4 else 8; tint(.8, '4a5052' if G < 4 else '3a4043'); rev(PAINT, [(-.02, r*.2), (.12, r*.2), (.17, 0)], 12)
    for i in range(k):
        t = math.tau*i/k; d, e = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0)); bend = .22 if G == 4 else 0.; q = [d*(a*r)+e*((u*w+bend*(a-.2)**2*2.)*r)+UP*(u*h*r+.06) for a, w, h in ((.18, .11, .07), (.60, .17, .07), (.93, .17, .05)) for u in (-1, 1)]; tint(.95, '565d60' if G < 4 else 'c6cacb')
        for f in ((0, 1, 3, 2), (2, 3, 5, 4)): m = PAINT if G < 4 else ZINC; faces(m, q, [f]); faces(m, [v-UP*.015 for v in q], [f[::-1]])
def lift_shaft():
    """From G3 a lift replaces the stairs; a bridge leads from it to every walkway."""
    x, y = LIFT; top = sizes(A)[1][-1]+3.6; w = 1.2; C = [(-w, -w), (w, -w), (w, w), (-w, w)]
    with here(x, y):
        tint(.72); block(-1.42, 1.42, -1.42, 1.42, T, .32, CON)
        if G == 3:
            tint(.62, DARKP); [bar(PAINT, (a, b, .3), (a, b, top), .20) for a, b in C]; n = round(top/2.45) if not far() else 8; h = (top-.3)/n
            for i in range(n):
                for (a, b), (c, d) in zip(C, C[1:]+C[:1]): z = .3+h*i; bar(PAINT, (a, b, z+h), (c, d, z+h), .11); (a, b), (c, d) = ((a, b), (c, d)) if i % 2 else ((c, d), (a, b)); bar(PAINT, (a, b, z), (c, d, z+h), .09)
            far() or [(tint(.8, STEELP), bar(ZINC, (s*1.02, 0, .3), (s*1.02, 0, top), .12, .09)) for s in (-1, 1)]; tint(.9, '50565a'); block(-1.42, 1.42, -1.42, 1.42, top, top+1.9); tint(.6, '50565a'); block(-1.5, 1.5, -1.5, 1.5, top+1.9, top+2.02); far() or [(tint(.35, DARKP), box(PAINT, (0, -1.43, top+.6+.13*i), (1.4, .03, .05))) for i in range(7)]
        else:
            tint(1., CREAM)
            for a, b in C: g.hexa(CERAMIC, [(a+u*.22-math.copysign(.02, a), b+v_*.22-math.copysign(.02, b), z) for z in (.3, top) for u, v_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            n = round(top/4.1); h = (top-.3)/n
            for i in range(n+1):
                for (a, b), (c, d) in zip(C, C[1:]+C[:1]): tint(.9, DARKP); far() and i % 3 or bar(PAINT, (a, b, .3+h*i), (c, d, .3+h*i), .16, .24)
            if far(): tint(.35, '5d7276'); block(-w, w, -w, w, .4, top-.1)
            else:
                tint(1.)
                for (a, b), (c, d) in zip(C, C[1:]+C[:1]): faces(PANE, [V((a*.98, b*.98, .5)), V((c*.98, d*.98, .5)), V((c*.98, d*.98, top)), V((a*.98, b*.98, top))], [(0, 1, 2, 3)])
                [(tint(.8), bar(ZINC, (s*.95, 0, .3), (s*.95, 0, top), .10, .08)) for s in (-1, 1)]
            tint(1., CREAM); plated([(-1.42, -1.42, top), (1.42, -1.42, top), (1.42, 1.42, top), (-1.42, 1.42, top), (-1.42, -.7, top+1.8), (1.42, -.7, top+1.8), (1.42, 1.42, top+1.8), (-1.42, 1.42, top+1.8)], .06, CERAMIC)
    for t in (A, B):
        c = V((*t['at'], 0)); o = V((x, y, 0)); d = (c-o).normalized(); L = (c-o).length-t['R']-OUT; s = V((-d.y, d.x, 0)); a = w/max(abs(d.x), abs(d.y))+.05
        for z in (q+.62 for q in sizes(t)[1][1:]):
            P = lambda f, e, h: o+d*f+s*e+UP*h
            tint(.55); g.hexa(ZINC, [P(f, e, h) for h in (z-.09, z) for f, e in ((a, -.7), (L+.05, -.7), (L+.05, .7), (a, .7))]); tint(.6, DARKP); [bar(PAINT, P(a-.1, e, z-.22), P(L, e, z-.22), .12, .24) for e in (-.62, .62)]
            for e in (-.68, .68):
                tint(.95, RAIL); [bar(PAINT, P(a, e, z+h), P(L+.05, e, z+h), .05) for h in ((.55, 1.1) if not far() else (1.1,))]; far() or [bar(PAINT, P(a+(L-a)*k/3, e, z), P(a+(L-a)*k/3, e, z+(1.1 if G < 4 else 2.3)), .05) for k in range(4)]
                if G == 4 and not far(): tint(1.); faces(PANE, [P(a, e, z), P(L, e, z), P(L, e, z+2.3), P(a, e, z+2.3)], [(0, 1, 2, 3)])
            if G == 4: tint(.95, DARKP); g.hexa(PAINT, [P(f, e, h) for h in (z+2.3, z+2.42) for f, e in ((a, -.76), (L-.1, -.76), (L-.1, .76), (a, .76))])
def cab():
    """The lift's cage, drawn round the middle of its floor."""
    tint(.6, DARKP); block(-.88, .88, -.88, .88, 0, .10); tint(1., YELLOW if G == 3 else CREAM); block(-.88, .88, -.88, .88, 2.2, 2.34)
    for a in (-1, 1):
        for b in (-1, 1): bar(PAINT, (a*.84, b*.84, .1), (a*.84, b*.84, 2.2), .09)
    block(-.86, .86, .80, .86, .1, 2.2); block(-.86, -.80, -.86, .86, .1, 1.15 if G == 3 else 2.2); block(.80, .86, -.86, .86, .1, 1.15 if G == 3 else 2.2); G == 3 and block(-.86, .86, -.86, -.80, .1, 1.15)
    tint(.5, DARKP); block(-.25, .25, -.25, .25, 2.34, 2.6)
def third_tank():
    """The small tank: 10 m tall and 2 m across, for what the towers give least of."""
    x, y = 3.2, 2.6; m = PAINT if G == 3 else CERAMIC; tint(.72); rev_at = here(x, y)
    with rev_at:
        rev(CON, [(T, 1.45), (.45, 1.45), (.45, .7)], 28); tint(.7, DARKP); rev(PAINT, [(.45, .96), (.45, 1.12), (.52, 1.12), (.52, .97), (1.3, .97)], 32); tint(1., CREAM); prof = [(1.3, 1.), (4., 1.), (6.6, 1.), (9.25, 1.)]+[(9.25+.75*math.sin(math.pi/2*k/6), math.cos(math.pi/2*k/6)) for k in range(1, 7)]; rev(m, prof, 40)
        for z in (1.35, 4., 6.6, 9.2): tint(.9, FLANGE); far() or rev(ZINC, [(z-.07, .99), (z-.07, 1.10), (z+.07, 1.10), (z+.07, .99)], 40)
        ladder((-1.32, -.22, 0), (-1.32, .22, 0), T, 9.9, STEELP, ZINC, (-1, 0, 0)); far() or [(tint(.6, DARKP), bar(PAINT, (-.95, q, z), (-1.32, q, z), .05)) for z in (2.6, 5.2, 7.8) for q in (-.22, .22)]
    pipe([(x, y+.95, 6.5), (x, 7.8, 6.5), (x, 7.8, 5.7)], .15, STEELP, bend=.3); pipe([(x+.9, y, .95), (5.2, y, .95), (5.2, y, .5), (5.2, 6.4, .5), (5.2, 6.4, 1.1), (4.9, 7.2, 1.1)], .13, STEELP, bend=.25) if not far() else None; far() or valve((x+1.35, y, .95), (0, -1, 0), .2, .32)
    if G == 3 and not far(): gauge((x, y-1.02, 2.2), '-Y', .16)
def cooling_block():
    """G4: B's vapour is cooled by three fans over a bundle of steel tubes, instead of in a shell full of water."""
    x0, x1, y0, y1, z = 27.2, 39., 20.8, 24.4, 3.4
    for x in (x0+.3, (x0+x1)/2, x1-.3):
        for y in (y0+.25, y1-.25): tint(.8, DARKP); bar(PAINT, (x, y, T), (x, y, z), .24); tint(.72); far() or box(CON, (x, y, .3), (.6, .6, .32))
        tint(.8, DARKP); far() or [bar(PAINT, (x, y0+.25, a), (x, y1-.25, b), .10) for a, b in ((.5, z-.2), (z-.2, .5))]
    far() or [(tint(.8, DARKP), bar(PAINT, (a, y, .6), (b, y, z-.2), .10)) for y in (y0+.25, y1-.25) for a, b in ((x0+.3, (x0+x1)/2), (x1-.3, (x0+x1)/2))]
    tint(.8, DARKP); [bar(PAINT, (x0, y, z), (x1, y, z), .24, .26) for y in (y0+.25, y1-.25)]
    k = 11 if near() else 0; tint(.55); block(x0+.7, x1-.7, y0+.3, y1-.3, z+.15, z+1.9, ZINC); tint(1., STEELP); [tube(ZINC, [(x0+.5, y, z+.35+.26*(i % 6)), (x1-.5, y, z+.35+.26*(i % 6))], .09, 8) for i in range(6 if near() else 0) for y in (y0+.24, y1-.24)]
    for x in (x0+.35, x1-.9): tint(1., STEELP); plated([(x-.3, y0+.1, z+.12), (x+.9, y0+.1, z+.12), (x+.9, y1-.1, z+.12), (x-.3, y1-.1, z+.12), (x-.3, y0+.1, z+2.), (x+.9, y0+.1, z+2.), (x+.9, y1-.1, z+2.), (x-.3, y1-.1, z+2.)], .06, ZINC)
    tint(1., CREAM); plated([(x0, y0, z+2.), (x1, y0, z+2.), (x1, y1, z+2.), (x0, y1, z+2.), (x0+.5, y0+.4, z+3.2), (x1-.5, y0+.4, z+3.2), (x1-.5, y1-.4, z+3.2), (x0+.5, y1-.4, z+3.2)], .06, CERAMIC)
def robot_rail(t, z, a, b):
    """The short rail on which an inspection robot goes round the shell."""
    R = t['R']; k = 24 if near() else 12
    with here(*t['at']):
        for h in (z-.35, z+.35): tint(.85); [bar(ZINC, polar(R+.22, math.radians(a+(b-a)*i/k), h), polar(R+.22, math.radians(a+(b-a)*(i+1)/k), h), .09, .09) for i in range(k)]
        far() or [(tint(.6), box(ZINC, polar(R+.10, math.radians(a+(b-a)*i/8), z), (.24, .10, .85), math.radians(a+(b-a)*i/8))) for i in range(9)]
def robot(R):
    """Drawn round the middle of its tower, so that it only has to turn."""
    tint(1., ORANGE); plated([(R+.30, -.75, -.5), (R+1.0, -.6, -.5), (R+1.0, .6, -.5), (R+.30, .75, -.5), (R+.30, -.75, .55), (R+.85, -.55, .55), (R+.85, .55, .55), (R+.30, .75, .55)], .05, PAINT)
    tint(.7, DARKP); [box(PAINT, (R+.26, y, z), (.16, .30, .24)) for y in (-.5, .5) for z in (-.35, .35)]; tint(.35, DARKP); box(PAINT, (R+1.0, 0, .05), (.06, .7, .36)); tint(1., STEELP); far() or [bar(ZINC, (R+.5, .75, 0), (R+.5, 1.25, -.3), .12), bar(ZINC, (R+.5, 1.25, -.3), (R+.1, 1.35, -.3), .10)]
ROBOTS = (('A', A, 44.5, -222., -123.), ('B', B, 23., -104., 0.))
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
        high = G < 4 or y > 30
        if not high: cooling_block()
        else: vessel((x0, y, 6.3), x1-x0, 1.85, 'aeb1ad', feet=(), seed=s); [trestle(x0+(x1-x0)*q, y, 6.3, 1.85) for q in (.2, .8)]; vessel((x0+1.4, y2, 2.35), x1-x0-2.4, 1.35, PLUM if y > 30 else CREAM, feet=(.2, .8), seed=s+1)
        x = x0+(x1-x0)*.42; pipe([(x, y+1.7, 5.6), (x, y2, 5.6), (x, y2, 3.6)], .34, STEELP, bend=.7)
        for q, z in ((.62, 4.6), (.88, 7.9)) if high else (): X = x0+(x1-x0)*q; w = y-2.5 if z < 5 else y-3.1; up = 3.6 if z < 5 else 8.6; far() or pipe([(X, y, z), (X, y, up), (X, w, up), (X, w, LOW), (39.88, w, LOW)], .17, STEELP, bend=.4); mouth((40, w, LOW), (1, 0, 0), .17, STEELP); far() or valve((39.2, w, LOW+.1), (0, 0, 1), .22, .36)
    # What the drum has gathered leaves at the east edge.
    pipe([(36.6, 36.2, 1.3), (36.6, 36.2, LOW), (36.6, OUT_Y, LOW), (39.95, OUT_Y, LOW)], PIPE, OXIDE, bend=.35, ends=False); mouth((40, OUT_Y, LOW), (1, 0, 0), PIPE, OXIDE); valve((38.6, OUT_Y, LOW+.1), (0, 0, 1), .27, .40)
    # Pumps that return part of it to the small tower.
    for x in (29.4, 33.): pump(x, 19.4, math.pi, 1.1, '46565e')
    y = 19.4-.95*1.1; pipe([(29.4, 20.6, 1.05), (29.4, 21.0, .5), (33., 21.0, .5), (33., 20.7, 1.05)], .16, STEELP) if not far() else None
    far() or pipe([(31.2, 26.9, 1.2), (31.2, 26.9, .5), (31.2, 21.0, .5)], .18, STEELP, bend=.3); far() or pipe([(29.4, y, 1.75), (29.4, y, 2.6), (33., y, 2.6), (33., y, 1.75)], .15, STEELP, bend=.3)
    cx, cy = B['at']; x = 33.; a = math.asin((x-cx)/B['R']); wall = cy+B['R']*math.cos(a); z = clear(B, math.pi/2-a, sizes(B)[0]*.8); pipe([(x, y, 2.6), (x, y, z), (x, wall-.1, z)], .16, STEELP, bend=.4)
    far() or [(tint(.6, DARKP), bar(PAINT, (x, wall-.05, q), (x, y, q), .09, .12)) for q in (clear(B, math.pi/2-a, z*k) for k in (.25, .5, .78))]
def transformer(hue):
    tint(.74); block(*((1.4, 4.9, .8, 3.5) if G < 3 else (1.95, 4.7, .85, 3.3)), T, .42, CON); tint(.95, hue); block(2., 4.3, 1.4, 2.9, .42, 2.25); tint(.8, hue); block(1.92, 4.38, 1.32, 2.98, 2.25, 2.36)
    if not far():
        for i in range(12 if near() else 5): n = 12 if near() else 5; x = 2.1+2.1*i/(n-1); tint(.8, hue); block(x-.03, x+.03, 1.05, 1.4, .65, 2.05); block(x-.03, x+.03, 2.9, 3.25, .65, 2.05)
        tint(.85, hue); [block(2.05, 4.25, q-.05, q+.05, z, z+.09) for q in (1.08, 3.22) for z in (.62, 2.0)]
    with spot((2.3, 2.6, 2.95), 'X'): tint(.9, hue); rev(PAINT, [(0, 0), (0, .24), (1.7, .24), (1.7, 0)], 16)
    far() or [bar(PAINT, (x, 2.6, 2.36), (x, 2.6, 2.75), .08) for x in (2.6, 3.7)]
    for x in (2.45, 3.15, 3.85):
        with here(x, 1.8, 2.36): tint(1., '7c4436'); rev(PAINT, [(0, .09), (0, .13), *[(.08+.11*i+d, r) for i in range(6) for d, r in ((0, .08), (.03, .16), (.07, .08))], (.76, .05), (.92, .05), (.92, 0)] if near() else [(0, .13), (.8, .12), (.9, 0)], 14)
def power():
    """The transformer feeds the switchgear; a tray carries the cables up to the rack and the pumps."""
    hue = '7f878a' if G < 3 else '747b7e' if G < 4 else 'a3a5a1'
    with here(35. if G > 2 else 0., -.75 if G > 2 else 0.): transformer(hue)
    if G > 2 and not far(): tube(BLACK, [(37.2, .5, .24), (36.6, .22, .24), (9.2, .22, .24), (9.2, 1.9, .24), (8.4, 1.9, .24), (8.4, 1.9, .5)], .07, 8)
    x0, x1, y0, y1, h, k = 5.7, 8.5, 1.5, 2.5, 2.35, 4; tint(.72); block(x0-.15, x1+.15, y0-.15, y1+.15, T, .30, CON); w = (x1-x0)/k
    for i in range(k):
        a = x0+w*i; tint(.92+.04*(i % 2), GREYP); block(a+.01, a+w-.01, y0+.03, y1, .30, h)
        if not far(): tint(1., GREYP); block(a+.05, a+w-.05, y0-.01, y0+.03, .42, h-.08); tint(.35, DARKP); [block(a+w*.28, a+w*.72, y0-.02, y0-.009, z+.05*j, z+.022+.05*j) for z in (h-.5, .6) for j in range(4)] if near() else None; tint(.5); near() and block(a+w-.13, a+w-.09, y0-.05, y0-.01, 1.2, 1.5, ZINC)
    tint(.85, GREYP); block(x0-.03, x1+.03, y0-.02, y1+.03, h, h+.06); tint(.5); far() or G > 2 or tube(BLACK, [(4.3, 2.2, 1.6), (5.1, 2.2, 1.6), (5.1, 2.2, .9), (5.7, 2.2, .9)], .08, 8)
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


def cuts():
    """Where the products leave: (tower, angle, height, place in the row, colour), and from G3 one more into a receiver on the rack."""
    hiA, jA = sizes(A); hiB, jB = sizes(B); top = jA[-1]-4. if G < 3 else jA[3]-4.; mid = jA[1]-3.4 if G == 1 else jA[2]-4.; topB = jB[-1]-3. if G < 3 else jB[3]-3.; midB = jB[1]-3. if G == 1 else jB[2]-3.
    return [(A, a, z, *p) for a, z, p in zip((-114, -106.5, -99), (top, mid, 7.8), PRODUCTS)]+[(B, a, z, *p) for a, z, p in zip((172, 165, 158), (topB, midB, 7.), PRODUCTS[:2:-1])]


def fixed():
    with here(-HALF, -HALF):
        ground(); tower(A); tower(B); vapours(); rack(); [draw_off(t, a, z, y, hue, 1.72) for t, a, z, y, hue in cuts()]
        crude(); exchangers(); kettle(); pit(); coolers(); power(); bollards()
        if G > 1: fan_deck(); [fan_case_on(*f) for f in fan_spots()]
        if G > 2: lift_shaft(); third_tank(); draw_off(A, -121.5, sizes(A)[1][-1]-4., 0, STEELP, 1.72, (5.28, 11.2, 6.75))
        if G > 3: [robot_rail(t, z, a, b) for _, t, z, a, b in ROBOTS]; spine(A, -109., sizes(A)[1][-1]-1.2, 5.); spine(B, 165., sizes(B)[1][-1]-1.2, 3.6); [fan_case_on(x, 22.6, 6.62, 1.25) for x in (29.8, 33.1, 36.4)]


edge = lambda x, y, z=LOW: (x-HALF, y-HALF, z)
def main(grade):
    setup(grade); at = lambda x, y, z: Matrix.Translation(V((x-HALF, y-HALF, z))); parts = [('Steel', None, Matrix.Identity(4), fixed)]
    spots = (fan_spots() if G > 1 else [])+([(x, 22.6, 6.62, 1.25) for x in (29.8, 33.1, 36.4)] if G > 3 else [])
    parts += [(f'TowerFan{i}', None, at(x, y, z+.32), lambda r=r_: blade(r*.93)) for i, (x, y, z, r_) in enumerate(spots)]
    if G > 2: parts.append(('TowerLift', None, at(*LIFT, .35), cab))
    if G > 3: parts += [(f'TowerRobot{n}', None, at(*t['at'], z), lambda R=t['R']: robot(R)) for n, t, z, _, _ in ROBOTS]
    marks = {'Port_process_in': edge(0, CRUDE_Y), 'Port_gas_in': edge(0, OUT_Y, .45), 'Port_fraction_out': edge(2*HALF, OUT_Y)}   # as in data/catalog/process_ports.json; the other mouths are for show
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if G > 1: advanced_materials(); pictures = Pictures()
    else: pictures = g.ROOT/'assets/materials/salvage'; materials(pictures)
    export(parts, marks, (Path(q.output)/f'process_tower_g{G}.glb').resolve(), pictures, (HALF, HALF), TOPS[G][0]+.05)
if __name__ == '__main__': main(1)
