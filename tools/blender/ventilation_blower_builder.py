"""The grade 1 Ventilation on its 20 x 20 m plot: a snail-shell blower as tall as a house, driven by an electric motor.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/ventilation_blower_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/ventilation_pedal_blower-v1.png, with the owner's change of 24 Dec 2026: "This one can use
a motor. Or power from a nearby water mill", and of 25 Dec: "a power generation chain with cables connected to the ventilator". So the
bicycles and the lorry are gone, and a mast beside the motor's switch takes the cables from the Power Poles. The motor stands at the front right; a bed for an Engine from Storage stands at the front left.

The blower draws air in through the red bell into the middle of a paddle wheel. The wheel's blades stand edge-on to the shaft and fling
the air outwards; the shell, which widens the way the wheel turns (anticlockwise from the front), gathers it and leads it out of the
east edge (1.05 m) to a Process Chamber or a furnace. Smoke comes up the main on the east side and enters an old grain silo high up and
off its middle, so that it swirls and drops its soot into the funnel. It leaves by the top and comes down to the north edge (3.2 m) for an
Exhaust; a jet of the blower's own air joins that pipe at a slant, pointing the way the smoke goes, and draws it along. The main's south
end and a stub on its east side are blanked off until furnaces and the chamber send their smoke here. Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from salvage_kit import turned
from power_pole_builder import landing

T = .15; R3 = Matrix.Rotation; RUST_RED = '7e4a3e'
CX, CZ, Y0, Y1 = -1., 6.35, -3.8, 1.8                 # the shell: its shaft, its front and its back
EYE, LIP, WHEEL = 2.55, 3.05, 3.2; OUT_X, OUT_TOP = 5.0, 3.65     # the intake, the paddle wheel, and the square mouth of the shell
AIR = -1.; MAIN_X, MAIN_R, SMOKE = 8.8, .92, 3.2; SILO = V((7., 5., 0)); SR, S0, S1 = 2.72, 2.9, 8.5; HIGH, OUT_R = 7.1, .80
BELTS = (-5.25, -5.85); BIG, SMALL_ = 1.12, .46; MOTOR = V((5.7, -5.25, 1.55)); ENGINE = V((-7.4, -5.85, 1.45)); FRAME = -6.55


def R(a): return 3.6+2.2*(a+60)/330
def on(a, r): t = math.radians(a); return CX+r*math.cos(t), CZ+r*math.sin(t)
STEP = lambda: 5 if near() else 10 if not far() else 22
def scroll(): k = round(330/STEP()); return [on(-60+330*i/k, R(-60+330*i/k)) for i in range(k+1)], [-60+330*i/k for i in range(k+1)]
def worn(hue, r, v=1., spread=.10): c = lin(hue, v*r.uniform(1-spread, 1+spread*.5)); return c


def shell_():
    """The casing: two cheeks with the intake cut out of the front one, and the plate bent round them."""
    P, A = scroll(); r = random.Random(3); low, tongue = P[-1], P[0]; B1, B2 = (OUT_X, low[1]), (OUT_X, OUT_TOP)
    ring_ = lambda q: (q*.0+0)
    for y, s in ((Y0, -1), (Y1, 1)):
        inner = EYE if s < 0 else .30
        steps = [inner, (inner+3.5)/2, None] if not far() else [inner, None]
        rows = [[on(a, q if q else R(a)) for a in A] for q in steps]; n = len(A); shade = {}
        for j, (lo, hi) in enumerate(zip(rows, rows[1:])):
            pts = [(x, y, z) for x, z in lo+hi]; cols = []
            for k_, line in enumerate((lo, hi)):
                for i in range(n): c = shade.setdefault(int(A[i]//30), worn(IVORY, r, .93, .07)); edge = (k_ == 0 and j == 0) or (k_ == 1 and j == len(rows)-2); cols.append(blend(c, STAIN, (.42 if edge else .06)+r.uniform(0, .10)))
            f = [(i, i+1, n+i+1, n+i) for i in range(n-1)]; faces(PAINT, pts, f if s > 0 else [tuple(reversed(q)) for q in f], False, cols)
        c0, c1 = on(270, inner), on(300, inner); q = [c0, low, B1, B2, tongue, c1]; f = [(0, 1, 2, 4), (2, 3, 4), (0, 4, 5)]; cols = [blend(lin(IVORY, .86), STAIN, t) for t in (.4, .35, .3, .3, .3, .4)]
        faces(PAINT, [(x, y, z) for x, z in q], f if s < 0 else [tuple(reversed(k)) for k in f], False, cols)
    # The bent plate, sheet by sheet; streaks run down it.
    path = P+[B1]; k = 2 if not far() else 1; ys = [Y0+(Y1-Y0)*i/(2*k) for i in range(2*k+1)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            c = worn(IVORY, random.Random(i//6*7+j//k), .92, .09); st = [.30 if (j % k == 0) else .06, .30 if (j % k == k-1) else .06]; SHIFT[:] = [(i//6)*.37, (j//k)*.21]
            faces(PAINT, [(a[0], ya, a[1]), (b[0], ya, b[1]), (b[0], yb, b[1]), (a[0], yb, a[1])], [(0, 1, 2, 3)], False, [blend(c, STAIN, t) for t in (st[0], st[0], st[1], st[1])])
    SHIFT[:] = [0., 0.]; tint(.85, IVORY); faces(PAINT, [(x, y, z) for y in (Y0, Y1) for x, z in (tongue, B2)], [(0, 1, 3, 2)])
    # The cage of ribs.
    rim = P+[B1]; hop = 1 if not far() else 1
    for y in (Y0, (Y0+Y1)/2, Y1): tint(r.uniform(.72, .85)); [bar(RUST, (a[0], y, a[1]), (b[0], y, b[1]), .15, .17) for a, b in zip(rim[::hop], rim[hop::hop])]; bar(RUST, (*((tongue[0], y)), tongue[1]), (OUT_X, y, OUT_TOP), .14, .14)
    for a in range(-40, 270, 31): x, z = on(a, R(a)+.03); tint(r.uniform(.65, .85)); bar(RUST, (x, Y0-.05, z), (x, Y1+.05, z), .13, .13)
    for a in range(-40, 270, 31):
        for y, inner in ((Y0-.03, LIP+.08), (Y1+.03, .75)): tint(r.uniform(.65, .82)); bar(RUST, (on(a, inner)[0], y, on(a, inner)[1]), (on(a, R(a))[0], y, on(a, R(a))[1]), .11, .08)
    # Patches: a corrugated sheet, a rusty plate, a newer one.
    if not far():
        for y, a, q, w, h, m in ((Y0-.04, 172, 4.05, 1.15, 1.7, 'c'), (Y0-.04, 228, 4.35, 1.7, 1.0, RUST), (Y0-.04, 104, 3.85, 1.0, .8, ZINC), (Y1+.04, 60, 2.4, 1.6, 1.5, 'c'), (Y1+.04, 200, 3.2, 1.6, 1.2, RUST)):
            x, z = on(a, q); tint(.82)
            if m == 'c': corrugated((x-w/2, y, z-h/2), (0, 0, h), (w, 0, 0)); [bar(RUST, (x-w/2, y-.03*(1 if y < 0 else -1), zz), (x+w/2, y-.03*(1 if y < 0 else -1), zz), .06, .03) for zz in (z-h/2+.05, z+h/2-.05)]
            else: box(m, (x, y, z), (w, .05, h)); tint(.5); near() and [box(IRON, (x+u*w*.44, y+(-.035 if y < 0 else .035), z+v*h*.42), (.05, .03, .05)) for u in (-1, -.33, .33, 1) for v in (-1, 1)]
    # Footings: brick piers under two steel bearers, and struts up to the ribs.
    for y in (Y0+.35, Y1-.35):
        tint(.75); ibeam(RUST, (CX-3.4, y, .42), (OUT_X-.1, y, .42), .24, .22, .03)
        for a, q in ((222, -3.5), (322, 4.4)): x, z = on(a, R(a)); tint(.8); bar(RUST, (x, y, z), (CX+q*1.02, y, .55), .20, .18)
        tint(.85); box(BRICKS, (CX+1.0, y, .42), (5.6, .9, .55)); box(BRICKS, (OUT_X-.5, y, .42), (1.1, .9, .55)); tint(.8); box(BRICKS, (CX-3.4, y, .60), (1.25, 1.15, .92))
    for y, s in ((Y0, -1), (Y1, 1)):
        for a in (204, 230): x, z = on(a, R(a)); tint(.78); bar(RUST, (x, y, z), (x-.45, y+s*.75, T+.18), .18); pier(x-.45, y+s*.75, T, T+.22, .6, .6)
def bell():
    """The intake: a funnel of red plate edged with old tyre rubber, welded guard bars, and the inside of the shell."""
    n = 40
    with spot((CX, Y0, CZ), '-Y'):
        c = lin(RED, .95); rev(PAINT, [(-.05, EYE), (.35, EYE+.03), (.75, EYE+.22), (.95, LIP)], n, [blend(c, STAIN, t) for t in (.6, .2, .1, .35)]); rev(PAINT, [(.95, LIP-.06), (.75, EYE+.16), (.35, EYE-.03), (-.05, EYE-.05)], n, [blend(c, STAIN, .5)]*4); tint(.50); g.torus(BLACK, (0, 0), .95, LIP-.02, .11, n if not far() else 24, 8)
        tint(.75); hoop(.03, EYE+.10, .10, .08, RUST, n); bolts(.09, EYE+.12, 24, .06); tint(.42); rev(RUST, [(-.05, EYE), (-.06, 3.5), (Y0-Y1+.06, 3.5), (Y0-Y1+.06, 0)], n)
        for i in range(8 if not far() else 0): t = math.tau*(i+.5)/8; tint(.7); bar(RUST, (math.cos(t)*(LIP-.05), math.sin(t)*(LIP-.05), .98), (math.cos(t)*.75, math.sin(t)*.75, .98), .05, .04)
        if near(): tint(.65); [g.torus(RUST, (0, 0), .98, q, .024, n, 6) for q in (.78, 1.55, 2.3)]
def mouth():
    """The square mouth narrows to a round pipe that ends in the east edge."""
    zc = (CZ-R(270)+OUT_TOP)/2; hz = (OUT_TOP-CZ+R(270))/2; hy = (Y1-Y0)/2; n = 32 if near() else 16 if not far() else 8; r = .82; x1 = 7.5; a, b = [], []
    for i in range(n+1):
        t = math.tau*i/n; c, s = math.cos(t), math.sin(t); k = 1/max(abs(c), abs(s)); a.append((OUT_X, AIR+max(-1, min(1, c*k))*hy, zc+max(-1, min(1, s*k))*hz)); b.append((x1, AIR+c*r, 1.05+s*r))
    c0 = lin('8f979a', .95); m = [V(p).lerp(V(q), .5) for p, q in zip(a, b)]
    for p, q in ((a, m), (m, b)): faces(ZINC, p+q, [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [blend(c0, STAIN, .18 if (i % 4) else .4) for i in range(2*(n+1))])
    tint(.9, CRANE); [bar(PAINT, p, q, .18, .16) for p, q in (((OUT_X, Y0, zc-hz), (OUT_X, Y0, zc+hz)), ((OUT_X, Y1, zc-hz), (OUT_X, Y1, zc+hz)), ((OUT_X, Y0, zc+hz), (OUT_X, Y1, zc+hz)), ((OUT_X, Y0, zc-hz), (OUT_X, Y1, zc-hz)))]; tint(.72); far() or [bar(RUST, a[i], b[i], .07, .07) for i in range(n//8, n, n//4)]
    with spot((x1-.05, AIR, 1.05), 'X'): tint(.9); pipe_end(r, 10-x1+.05, ZINC, 1.0); tint(.75); [hoop(z, r, .09, .06, RUST, 28) for z in (.05, 1.0, 1.75)]
    for x in (8.0, 9.5): tint(.8); box(CON, (x, AIR, .22), (.5, 1.3, .18))
def bearings():
    """The shaft rests on a yellow A-frame in front and a shorter one behind; a railed step lets the crew grease the front one."""
    for y, w in ((FRAME, 2.7), (Y1+.95, 2.3)):
        for s in (-1, 1): tint(.95, CRANE); ibeam(PAINT, (CX+s*w, y, T+.35), (CX+s*.16, y, CZ-.28), .32, .24, .035); pier(CX+s*w, y, T, T+.42, .95, .95, .12); tint(.5); box(IRON, (CX+s*w, y, T+.45), (.55, .5, .06))
        tint(.9, CRANE); ibeam(PAINT, (CX-w*.62, y, 2.55), (CX+w*.62, y, 2.55), .24, .18, .03); tint(.65); box(IRON, (CX, y, CZ-.05), (.62, .46, .56)); box(RUST, (CX, y, CZ-.36), (1.0, .56, .12)); near() and [box(IRON, (CX+a*.40, y+b*.18, CZ-.27), (.09, .09, .12)) for a, b in SQUARE]
        tint(.8, RED); box(PAINT, (CX, y, CZ+.30), (.16, .16, .16))
        tint(.75); far() or bar(RUST, (CX, y+(.18 if y < 0 else -.18), 2.6), (CX, y+(.18 if y < 0 else -.18), CZ-.4), .10)
    for s in (-1, 1): tint(.75); bar(RUST, (CX+s*1.72, FRAME, 2.5), (CX+s*1.72, Y0-.02, 2.5), .14, .16) # ties to the shell, between the belts and the blades
    x0, x1, y0, y1, z = CX-2.6, CX-.45, FRAME-1.10, FRAME-.20, CZ-1.45; planks(x0, x1, y0, y1, z, 'x'); tint(.8); [bar(RUST, (x, y0+.05, z-.10), (x, y1+.1, z-.10), .10, .12) for x in (x0+.1, x1-.1)]; [pole((x, y0+.05, T), (x, y0+.05, z), .045) for x in (x0+.1, x1-.1)]
    rail([(x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z)]); tint(.85); rungs((x0+.45, y0-.06, 0), (x0+.90, y0-.06, 0), T, z+.95); [pole((x, y0+.05, 1.2), (x+s*1.0, y0+.05, 3.6), .032) for x, s in ((x0+.1, 1), (x1-.1, -1))]


def ribbed(r, y0, y1, x, z, n=28):
    """A length of road culvert along Y."""
    with spot((x, 0, z), 'Y'):
        k = max(1, round((y1-y0)/.34)) if near() else 1; rings = []
        for i in range(k): a = y0+(y1-y0)*i/k; b = (y1-y0)/k; rings += [(a, r-.035), (a+b*.5, r+.02)]
        rings.append((y1, r-.035)); c = lin('a9b0b1', 1.05); rev(ZINC, rings if near() else [(y0, r), (y1, r)], n, [[v*(1.05 if i % 2 else .80) for v in c] for i in range(len(rings))] if near() else [c, c])
def blank(p, axis, r):
    """A plate bolted over a pipe that nothing joins yet."""
    with spot(p, axis): tint(.72); rev(RUST, [(-.06, 0), (-.06, r*1.10), (.0, r*1.10), (.0, 0)], 28); bolts(-.02, r*1.02, 16, .07); tint(.8, RED); bar(PAINT, (-r*.45, 0, -.10), (r*.45, 0, -.10), .10, .08) if False else None
def upright(r, x, y, z0, z1, n=28):
    """The same culvert, standing."""
    k = max(1, round((z1-z0)/.34)) if near() else 1; h = (z1-z0)/k; c = lin('a9b0b1', 1.05); rings = [q for i in range(k) for q in ((z0+h*i, r-.035), (z0+h*(i+.5), r+.02))]+[(z1, r-.035)] if near() else [(z0, r), (z1, r)]
    with spot((x, y, 0)): rev(ZINC, rings, n, [[v*(1.05 if i % 2 else .80) for v in c] for i in range(len(rings))] if near() else [c, c])
def leg(p, z):
    """A post under a bend, on its own footing."""
    pier(p[0], p[1], T, T+.30, .75, .75); tint(.8, CRANE); tube(PAINT, [(p[0], p[1], T+.30), (p[0], p[1], z)], .17, 14); tint(.6); box(IRON, (p[0], p[1], T+.33), (.55, .55, .06))
def smoke():
    """The main, the silo where the soot settles, the way out over its top, and the jet that draws the smoke along."""
    fine = 28 if near() else 16 if not far() else 10; n = 4; bend = 1.12; turn = .70; end = turn-bend; L = (end+9.9)/n
    for i in range(n): ribbed(MAIN_R, -9.9+L*i, -9.9+L*(i+1), MAIN_X, SMOKE)
    with spot((MAIN_X, 0, SMOKE), 'Y'): tint(.75); [hoop(-9.9+L*i+(.06 if i == 0 else 0), MAIN_R, .13, .07, RUST, 28) for i in range(n+1)]; near() and [box(IRON, ((MAIN_R+.09)*math.cos(t), (MAIN_R+.09)*math.sin(t), -9.9+L*i), (.10, .10, .22), t) for i in range(1, n) for t in (.3, 3.4)]
    # Up, and into the silo along its wall.
    tint(1.0, 'a9b0b1'); tube(ZINC, [(MAIN_X, end-.05, SMOKE), (MAIN_X, turn, SMOKE), (MAIN_X, turn, HIGH), (MAIN_X, SILO.y-.1, HIGH)], MAIN_R-.03, fine, bend); upright(MAIN_R, MAIN_X, turn, SMOKE+bend, HIGH-bend)
    with spot((MAIN_X, turn, 0)): tint(.75); [hoop(z, MAIN_R, .13, .07, RUST, 28) for z in (SMOKE+bend, (SMOKE+HIGH)/2, HIGH-bend)]
    with spot((MAIN_X, 0, HIGH), 'Y'): tint(.75); hoop(turn+bend, MAIN_R, .13, .07, RUST, 28)
    leg((MAIN_X, turn), SMOKE-.55); tint(.8, CRANE); [bar(PAINT, (MAIN_X+a*.1, turn+.80, z), (SILO.x+1.35, SILO.y-2.32, z), .12, .12) for a, z in ((-3, 5.2),)]
    with spot((MAIN_X, -9.84, SMOKE), '-Y'): tint(.75); rev(RUST, [(-.05, MAIN_R+.12), (.08, MAIN_R+.12), (.08, 0)], 28); bolts(.09, MAIN_R*1.02, 14, .06); tint(.7); bar(RUST, (-.55, 0, .085), (.55, 0, .085), .13, .02)
    with spot((MAIN_X, -6.6, SMOKE), 'X'): tint(.85); rev(ZINC, [(.5, .66), (1.02, .66)], 24); tint(.75); rev(RUST, [(1.0, .78), (1.11, .78), (1.11, 0)], 24); bolts(1.11, .70, 12, .05)
    for y in (-8.6, -4.6):
        for s in (-1, 1): x = MAIN_X+s*.72; tint(.95, CRANE); ibeam(PAINT, (x, y, T+.25), (x, y, SMOKE-.62), .22, .18, .028); pier(x, y, T, T+.30, .55, .6)
        k = 6 if not far() else 2; q = [V((MAIN_X+(MAIN_R+.06)*math.sin(t), y, SMOKE-(MAIN_R+.06)*math.cos(t))) for t in (math.radians(-60+120*i/k) for i in range(k+1))]; tint(.8, CRANE); [bar(PAINT, a, b, .22, .08) for a, b in zip(q, q[1:])]; bar(PAINT, (MAIN_X-.8, y, 1.35), (MAIN_X+.8, y, 1.35), .12, .10)
    # Out of the middle of the roof, over and down to the north edge.
    top, out, b2 = 10.28, 8.74, 1.0; tint(1.0, 'a9b0b1'); tube(ZINC, [(SILO.x, SILO.y, 9.1), (SILO.x, SILO.y, top), (SILO.x, out, top), (SILO.x, out, SMOKE), (SILO.x, 9.75, SMOKE)], OUT_R-.03, fine, b2); upright(OUT_R, SILO.x, out, SMOKE+b2, top-b2)
    with spot((SILO.x, out, 0)): tint(.75); [hoop(z, OUT_R, .13, .07, RUST, 28) for z in (SMOKE+b2, (SMOKE+top)/2, top-b2)]
    with spot((SILO.x, 0, top), 'Y'): tint(.75); [hoop(y, OUT_R-.03, .13, .07, RUST, 28) for y in (SILO.y+b2, out-b2)]
    with spot((SILO.x, 9.3, SMOKE), 'Y'): tint(.8); pipe_end(OUT_R, .7, ZINC, MAIN_R+.12)
    leg((SILO.x, out), SMOKE-.50); tint(.8, CRANE); [bar(PAINT, (SILO.x+s*.55, SILO.y+SR-.12, z), (SILO.x+s*.55, out-.45, z), .12, .12) for s in (-1, 1) for z in (5.0, 7.7)]
    # The jet.
    tint(.95, BLUE); tube(PAINT, [(CX+3.0, Y1-.05, 7.9), (CX+3.0, Y1+1.05, 7.9), (3.9, 3.75, top), (SILO.x-.25, 6.85, top)], .36, 24 if near() else 12, .7); tint(.75)
    with spot((CX+3.0, Y1+.03, 7.9), 'Y'): rev(RUST, [(0, .36), (0, .54), (.09, .54), (.09, .36)], 24); bolts(.10, .46, 10, .05)
    tint(.85, RED); tube(IRON, [(CX+3.0, Y1+.42, 8.2), (CX+3.0, Y1+.42, 8.68)], .05, 8)
    with spot((CX+3.0, Y1+.42, 8.68)): handwheel(.30, 4, RUST, .03)
    # The silo.
    with spot(SILO):
        hue = GREEN; shell([(1.25, .32), (S0, SR)], hue, 40, .80, stain=.6)
        k = 4
        for i in range(k): a, b = S0+(S1-S0)*i/k, S0+(S1-S0)*(i+1)/k; shell([(a, SR), (b, SR)], hue, 48, .92, turn=i*.5, stain=.5)
        tint(.8); [hoop(S0+(S1-S0)*i/k, SR, .13, .06, RUST, 48) for i in range(k+1)]; tint(.85); rev(ZINC, [(S1, SR+.14), (S1+.08, SR+.14), (S1+.86, OUT_R+.04)], 40); tint(.75); rev(RUST, [(S1+.80, OUT_R+.12), (S1+1.0, OUT_R+.12), (S1+1.0, OUT_R-.05)], 28)
        for t in range(0, 360, 30): c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); tint(.75); far() or bar(ZINC, (SR*c, SR*s, S1+.13), ((OUT_R+.04)*c, (OUT_R+.04)*s, S1+.89), .06, .06)
        if near(): tint(.62, hue); [bar(PAINT, ((SR+.02)*math.cos(t), (SR+.02)*math.sin(t), S0+.1), ((SR+.02)*math.cos(t), (SR+.02)*math.sin(t), S1-.1), .06, .05) for t in (math.tau*(i+.5)/16 for i in range(16))]
        # Soot gate under the funnel, dark streaks and the barrow it fills.
        tint(.7); rev(RUST, [(1.12, .40), (1.32, .40)], 20); tint(.6); box(IRON, (0, 0, 1.12), (.95, .62, .07)); bar(IRON, (.45, 0, 1.12), (1.05, 0, 1.12), .06)
        for x, y in SQUARE: tint(.95, CRANE); ibeam(PAINT, (x*2.05, y*2.05, T+.3), (x*1.90, y*1.90, S0+.65), .28, .24, .032); pier(x*2.05, y*2.05, T, T+.36, .80, .80); tint(.8); bar(RUST, (x*1.92, y*1.92, S0+.25), (x*1.70, y*1.70, S0+.25), .3, .3)
        for a, b in zip(SQUARE, SQUARE[1:]+SQUARE[:1]): tint(.85, CRANE); (a[0] != b[0] or a[0] < 0) and far() or bar(PAINT, (a[0]*2., a[1]*2., 1.35), (b[0]*2., b[1]*2., 1.35), .14, .12)
    tint(.8); q = V((SILO.x-1.05, SILO.y-SR-.24, 0)); rungs(q, q+V((.46, 0, 0)), T, S1+.95); tint(.9, CRANE); [bar(PAINT, (q.x+k, q.y-.03, T), (q.x+k, q.y-.03, S1+.95), .07, .05) for k in (-.02, .48)]; tint(.8); far() or [bar(RUST, (q.x+k, q.y, z), (q.x+k, q.y+.75, z), .05) for k in (0, .46) for z in (3.4, 5.6, 7.9)]
    if near(): [g.torus(RUST, (q.x+.23, q.y-.30), z, .36, .02, 16, 5) for z in (3.6, 4.6, 5.6, 6.6, 7.6, 8.6)]; [pole((q.x+.23+.36*math.cos(t), q.y-.30+.36*math.sin(t), 3.5), (q.x+.23+.36*math.cos(t), q.y-.30+.36*math.sin(t), 8.7), .018, RUST) for t in (-2.4, -1.57, -.75)]


def motor():
    """The electric motor out of a mine's winding house, on a steel bed. It turns the small belt wheel behind it."""
    x, z = MOTOR.x, MOTOR.z; a, b = -9.35, -6.75; r = .98
    for s in (-1, 1): tint(.8); ibeam(RUST, (x+s*.85, a-.15, T+.30), (x+s*.85, MOTOR.y+.55, T+.30), .26, .20, .03)
    for y in (a+.2, -7.0, MOTOR.y+.2): tint(.8); box(CON, (x, y, T+.09), (2.6, .55, .18)); tint(.75); bar(RUST, (x-.95, y, T+.40), (x+.95, y, T+.40), .22, .12)
    with spot((x, 0, z), 'Y'):
        shell([(a+.42, r), (b-.42, r)], BLUE, 40, .95, stain=.3)
        c = lin(BLUE, .85); d = lin('4c4f52', .9)
        rev(PAINT, [(a, 0), (a, .34), (a+.10, .62), (a+.30, r-.06), (a+.42, r+.05), (a+.50, r+.05)], 36, [d, d, d, c, c, c]); rev(PAINT, [(b-.50, r+.05), (b-.42, r+.05), (b-.30, r-.06), (b-.10, .62), (b, .34), (b, 0)], 36, [c, c, c, d, d, d])
        for i in range(30 if near() else 0):
            t = math.tau*i/30
            if abs(math.sin(t)+1) > .25: tint(.80, BLUE); bar(PAINT, (r*math.cos(t), r*math.sin(t), a+.55), (r*math.cos(t), r*math.sin(t), b-.55), .035, .13)
        tint(.4); near() and [box(BLACK, (.50*math.cos(t), .50*math.sin(t), a+.03), (.20, .07, .06), t) for t in (math.tau*i/8 for i in range(8))]; bolts(a+.46, r+.02, 16, .06); bolts(b-.46, r+.02, 16, .06)
        tint(.75); rev(IRON, [(b, .12), (MOTOR.y+.55, .12), (MOTOR.y+.55, 0)], 16)
    for y in (a+.75, b-.75): tint(.8, BLUE); [box(PAINT, (x+s*.72, y, .82), (.42, .44, .64)) for s in (-1, 1)]
    tint(.9, BLUE); box(PAINT, (x+.30, (a+b)/2, z+r+.16), (.9, 1.0, .38)); tint(.7); box(RUST, (x+.30, (a+b)/2, z+r+.37), (.96, 1.06, .05)); near() and g.torus(IRON, (x-.45, (a+b)/2), z+r+.16, .13, .03, 16, 6)
    tint(.7); [box(IRON, (x, y, z-.45), (.42, .26, 1.1)) for y in (MOTOR.y-.42, MOTOR.y+.42)]; [box(IRON, (x, y, z), (.44, .30, .40)) for y in (MOTOR.y-.42, MOTOR.y+.42)]
    # Its switch: a grey steel cabinet with a lever, dials and a lamp. The mast beside it brings the current.
    cx, cy = 2.7, -8.9; tint(.92, '7d8688'); box(PAINT, (cx, cy, 1.18), (1.25, .55, 2.0)); tint(.8, '7d8688'); [box(PAINT, (cx+s*.31, cy-.29, 1.18), (.56, .04, 1.80)) for s in (-1, 1)]; tint(.75); box(CON, (cx, cy, T+.05), (1.5, .8, .12)); [gauge((cx+q, cy-.31, 1.78), '-Y', .12) for q in (-.42, -.15)]; tint(.85, RED); bar(PAINT, (cx+.62, cy-.1, 1.25), (cx+.80, cy-.30, 1.65), .06); tint(.6); cladding((cx-.85, cy-.55, 2.32), (0, 1.15, .14), (1.7, 0, 0), .85, .5, .9, 5)
def supply(): landing(1.55, -9.45, T, (2.35, -9.18, 1.0))
def engine_bed():
    """The bed for an Engine from Storage, with its own belt wheel. The Engine itself is a separate model the game puts here."""
    x, z = ENGINE.x, ENGINE.z
    for s in (-1, 1): tint(.95, CRANE); ibeam(PAINT, (x+s*.62, -9.5, T+.32), (x+s*.62, ENGINE.y+.55, T+.32), .28, .20, .03)
    for y in (-9.2, -7.3, ENGINE.y+.2): tint(.8); box(CON, (x, y, T+.09), (2.1, .55, .18)); tint(.85, CRANE); bar(PAINT, (x-.72, y, T+.42), (x+.72, y, T+.42), .20, .10)
    for y in (-8.75, -7.45):
        for s in (-1, 1): tint(.75); bar(RUST, (x+s*.62, y, T+.45), (x+s*.52, y, .98), .14, .16); tint(.4); box(BLACK, (x+s*.52, y, 1.0), (.20, .20, .07))
    tint(.7); [box(IRON, (x, y, z-.45), (.34, .22, .92)) for y in (ENGINE.y-.36, ENGINE.y+.36)]; [box(IRON, (x, y, z), (.36, .24, .34)) for y in (ENGINE.y-.36, ENGINE.y+.36)]
    with spot((x, 0, z), 'Y'): tint(.7); rev(IRON, [(-6.75, 0), (-6.75, .30), (-6.66, .30), (-6.66, .09), (ENGINE.y+.5, .09), (ENGINE.y+.5, 0)], 18); bolts(-6.77, .23, 8, .05)
    # Its fuel: a tank on a stand beside the bed.
    with spot((-9.0, 0, 1.75), 'Y'): shell([(-9.2, .48), (-7.0, .48)], GREEN, 28, .9, stain=.4); c = lin(GREEN, .8); rev(PAINT, [(-9.2, .48), (-9.32, .36), (-9.36, 0)][::-1], 28, [c]*3); rev(PAINT, [(-7.0, .48), (-6.88, .36), (-6.84, 0)], 28, [c]*3); tint(.75); [hoop(y, .48, .08, .03, RUST, 28) for y in (-9.0, -8.1, -7.2)]
    for y in (-8.8, -7.4): tint(.8); [bar(RUST, (-9.0+s*.42, y, T), (-9.0+s*.34, y, 1.50), .09) for s in (-1, 1)]; bar(RUST, (-9.4, y, 1.30), (-8.6, y, 1.30), .10, .08)
    tint(.8); near() and tube(RUST, [(-9.0, -7.2, 1.30), (-9.0, -7.2, .55), (x-.5, -7.2, .55)], .035, 8, .1)
def engine():
    """The Engine from Storage: a lorry's six-cylinder diesel, its radiator in front, drawn round its crankshaft."""
    tint(.85, '5d6a5c'); box(PAINT, (0, -1.92, .12), (.58, 1.86, .86)); tint(.7, '5d6a5c'); box(PAINT, (0, -1.92, -.30), (.40, 1.6, .26)); tint(.75); box(IRON, (0, -1.92, .66), (.52, 1.80, .24))
    for y in (-2.50, -1.92, -1.34): tint(.9, RED); box(PAINT, (0, y, .84), (.34, .50, .16)); near() and bolts_on(y)
    with spot((0, 0, 0), 'Y'): tint(.65); rev(IRON, [(-1.0, .46), (-.90, .46), (-.90, 0)], 24); rev(IRON, [(-1.0, .46), (-1.0, 0)][::-1], 24); tint(.55); rev(IRON, [(-2.95, 0), (-2.95, .20), (-2.85, .20), (-2.85, 0)], 18)
    # Manifold and stack on the left, filter and pump on the right.
    tint(.8); tube(RUST, [(-.36, -2.7, .62), (-.44, -2.7, .60), (-.44, -1.25, .60), (-.44, -1.25, 2.35)], .075, 12, .16); far() or [bar(RUST, (-.27, y, .62), (-.44, y, .60), .11, .11) for y in (-2.5, -1.92, -1.4)]; tint(.7)
    with spot((-.44, -1.25, 1.35)): shell([(0, .15), (.75, .15)], RUST_RED, 18, .8, m=RUST)
    with spot((.42, -1.5, .52)): shell([(0, .17), (.44, .17)], CRANE, 20, .9); tint(.6); rev(IRON, [(.44, .19), (.50, .19), (.52, 0)], 20)
    tint(.65); box(IRON, (.40, -2.25, .12), (.24, .66, .28)); near() and [tube(IRON, [(.44, -2.5+.13*i, .28), (.36, -2.5+.13*i, .55), (.22, -2.5+.13*i, .74)], .014, 5) for i in range(5)]
    with spot((0, -3.02, .20), 'Y'): tint(.7); [bar(PAINT, (0, 0, 0), (.36*math.cos(t), .36*math.sin(t), 0), .13, .03) for t in (math.tau*i/6 for i in range(6))]
    tint(.7, '3f4648'); box(PAINT, (0, -3.24, .22), (.98, .14, 1.12)); tint(.5); far() or [box(IRON, (0, -3.32, -.24+.105*i), (.80, .02, .035)) for i in range(10)]; tint(.8, BLUE); box(PAINT, (0, -3.24, .84), (.90, .20, .16)); tint(.6); [bar(RUST, (s*.45, -3.24, -.34), (s*.55, -3.24, -.95), .08) for s in (-1, 1)]
    tint(.3); tube(BLACK, [(.2, -3.15, .84), (.2, -2.9, .88), (.12, -2.75, .74)], .05, 8, .06)
def bolts_on(y): tint(.45); [box(IRON, (x, y+s*.19, .93), (.05, .05, .04)) for x in (-.10, .10) for s in (-1, 1)]
def belts():
    """Two flat rubber belts, crossing in front of the bell like a V."""
    for (p, y) in ((MOTOR, BELTS[0]), (ENGINE, BELTS[1])):
        a, b = V((CX, y, CZ)), V((p.x, y, p.z)); d = (b-a).normalized(); n = V((-d.z, 0, d.x)); L = (b-a).length; s = (BIG-SMALL_)/L
        for k in (-1, 1): u = n*k*math.sqrt(1-s*s)+d*s; tint(.55); bar(BLACK, a+u*(BIG+.02), b+u*(SMALL_+.02), .34, .045)


def yard():
    """The workshop along the back, a spare fan wheel, spare culverts, and the crew's things."""
    x0, x1, y0, y1 = -9.6, 2.6, 4.7, 9.55; k = 5; hi, lo = 4.35, 3.05
    for i in range(k+1):
        x = x0+.15+(x1-x0-.3)*i/k; tint(.8); bar(WOOD, (x, y0, T), (x, y0, hi), .20); bar(WOOD, (x, y1-.1, T), (x, y1-.1, lo), .20); bar(WOOD, (x, y0-.35, hi+.17), (x, y1+.12, lo+.07), .13, .20)
        if i < k and not far(): w = (x1-x0-.3)/k; [bar(WOOD, (x, y0, hi-.8), (x+.75, y0, hi-.05), .10), bar(WOOD, (x+w, y0, hi-.8), (x+w-.75, y0, hi-.05), .10)]
    tint(.75); [bar(WOOD, (x0, y, z), (x1, y, z), .13, .18) for y, z in ((y0, hi), (y1-.1, lo-.02))]; cladding((x0-.12, y0-.50, hi+.34), (0, y1-y0+.72, -1.42), (x1-x0+.24, 0, 0), .82, .5, .85, 8); cladding((x0+.05, y1+.02, .3), (0, 0, lo-.35), (x1-x0-.1, 0, 0), .82, .55, .85, 9); cladding((x0-.02, y0+.2, .3), (0, 0, lo-.2), (0, y1-y0-.3, 0), .82, .4, .85, 10)
    # Bench, shelves, spare blades leaning on the posts, culvert sections.
    planks(-9.1, -5.9, 8.3, 9.2, 1.05, 'x', .22, .08); tint(.7); [bar(WOOD, (x, y, T), (x, y, 1.02), .12) for x in (-9.0, -6.0) for y in (8.4, 9.1)]; tint(.6); far() or [box(IRON, (x, 8.75, 1.18), (.34, .24, .20)) for x in (-8.6, -7.2, -6.4)]
    for i, (x, h, hue) in enumerate(((-4.6, 1.9, BLUE), (-4.0, 1.7, CRANE), (-3.45, 1.95, IVORY), (-2.8, 1.8, RUST_RED))):
        with placed(Matrix.Translation(V((x, 4.55, T))) @ R3(.24, 4, 'X')): tint(.85, hue); box(PAINT, (0, 0, h/2), (.62, .05, h))
    for i, (x, z) in enumerate(((-1.6, .62), (-.55, .62), (.5, .62), (-1.07, 1.5), (0., 1.5))): ribbed(.46, 6.0, 9.1, x, T+z-.12, 20); tint(.12); [disc(BLACK, V((x, y, T+z-.12)), .42, 14) for y in ()] if False else None
    with spot((0, 9.0, 0)): pass
    # The spare fan wheel stands on timbers against the west edge.
    with placed(Matrix.Translation(V((-7.95, .9, T))) @ R3(-.35, 4, 'Z')):
        for x in (-1.05, 1.05): tint(.8); box(WOOD, (x, 0, .24), (.34, 1.7, .48))
        with spot((0, 0, 1.94), 'Y'): paddle_wheel(.92, 1.72, -.60, .60, 12, 5)
    for i, (x, y, hue, lid) in enumerate(((-9.4, -3.3, BLUE, True), (-8.7, -3.5, RED, True), (-9.35, -2.55, GREEN, True), (1.35, -9.3, BLUE, True), (.7, -9.4, GREEN, False), (3.2, 8.9, RED, True), (3.3, 8.15, BLUE, True))): barrel(x, y, hue, T, lid)
    # Spare tyres and a crate of parts by the aisle; the soot barrow.
    for i, (x, y) in enumerate(((-3.9, -9.1), (-3.9, -9.1), (-3.9, -9.1))):
        with spot((x+.03*i, y, T+.16+.32*i)): wheel(.56, .30, IVORY)
    planks(-3.4, -.6, -8.35, -7.35, 1.0, 'x', .24, .08); tint(.7); [bar(WOOD, (a, b, T), (a, b, .96), .13) for a in (-3.25, -.75) for b in (-8.22, -7.48)]; bar(WOOD, (-3.25, -7.85, .42), (-.75, -7.85, .42), .5, .05); tint(.6); far() or [box(IRON, (a, b, 1.05+h/2), (w, .22, h), t) for a, b, w, h, t in ((-3.0, -7.8, .4, .22, .3), (-2.2, -7.6, .5, .06, 1.1), (-1.5, -8.0, .34, .12, .5), (-1.0, -7.7, .22, .30, .1))]
    x, y = -1.9, -9.25; [(tint(rnd.uniform(.6, .9)), box(WOOD, (x, y, T+.1+.2*i), (1.5, .8, .18))) for i in range(4)]; tint(.5); far() or [box(IRON, (x+a*.3, y+b*.18, T+.80), (.26, .2, .16)) for a, b in ((-1.6, 0), (-.4, .6), (.7, -.5), (1.7, .4))]
    with placed(Matrix.Translation(V((SILO.x, SILO.y-.1, T))) @ R3(1.57, 4, 'Z')): soot_barrow()
def soot_barrow():
    lo, hi = [(-.46, -.32), (.46, -.32), (.46, .32), (-.46, .32)], [(-.72, -.50), (.70, -.50), (.70, .50), (-.72, .50)]; pts = [(x, y, .34) for x, y in lo]+[(x, y, .80) for x, y in hi]; q = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)]; tint(.8, BLUE); faces(PAINT, pts, q); heap(-.6, .58, -.42, .42, lambda x, y: .72+.16*max(0, 1-math.hypot(x, y*1.4)/.6), 0, .05, 3)
    with spot((-.86, 0, .26), 'Y'): wheel(.26, .13, IVORY)
    tint(.7); [bar(RUST, (-.90, s*.20, .30), (1.35, s*.36, .60), .05) for s in (-1, 1)]; [bar(RUST, (.45, s*.30, 0), (.45, s*.30, .4), .05) for s in (-1, 1)]


HUES = ['b5863a', '62747f', 'cfc8b6', '737f6a', '864840', '8d9598']
def paddle_wheel(r0, r1, z0, z1, k, seed):
    """Deep blades cut from lorry doors and road plates, edge-on to the shaft between a back plate and a front ring, round the local
    Z axis. Each keeps its paint. Their tips trail, so the leading faces throw the air outwards. Open at z0, where the air comes in."""
    q = random.Random(seed); d = z1-z0; tint(.72); rev(RUST, [(z1-d*.30, 0), (z1-d*.30, r1*.12), (z1-d*.06, r1*.19), (z1, r1*.30), (z1, r1), (z1+.05, r1), (z1+.05, 0)], 40)
    tint(.8); rev(RUST, [(z0+.05, r0+(r1-r0)*.62), (z0, r0+(r1-r0)*.62), (z0, r1), (z0+.07, r1), (z0+.07, r0+(r1-r0)*.62)], 40); bolts(z1-.02, r1*.36, k, .06)
    m = 3 if near() else 1; lean = .26
    for i in range(k):
        t = math.tau*i/k; c = lin(HUES[(i*5+seed) % 6], q.uniform(.90, 1.08)); SHIFT[:] = [q.random(), q.random()]
        line = [V((math.cos(t+lean*(j/m)**1.3), math.sin(t+lean*(j/m)**1.3), 0))*(r0+(r1-r0)*j/m) for j in range(m+1)]
        for j, (a, b) in enumerate(zip(line, line[1:])):
            u = (b-a).normalized(); h = V((-u.y, u.x, 0))*.022; ring = [a-h, b-h, b+h, a+h]; pts = [(v.x, v.y, z) for z in (z0+.02, z1) for v in ring]; st = [.35 if j == 0 else .10, .10 if j < m-1 else .3]
            faces(PAINT, pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], False, [blend(c, STAIN, w) for w in (st[0], st[1], st[1], st[0])]*2)
        SHIFT[:] = [0., 0.]
        if not far(): a = line[0]; tint(.65); bar(RUST, (a.x, a.y, z0+.02), (a.x, a.y, z1), .07, .07)
    if not far(): tint(.62); [g.torus(RUST, (0, 0), z0+d*w, r0+.02, .045, 40 if near() else 20, 6) for w in (.03, .5)]
def rotor():
    """Everything on the blower's shaft, drawn round the shaft's front bearing with its axis along Y."""
    with placed(AXIS['Y']):
        tint(.72); rev(IRON, [(FRAME-.35, 0), (FRAME-.35, .17), (Y1+1.25, .17), (Y1+1.25, 0)], 18)
        paddle_wheel(1.72, WHEEL, Y0+.42, Y1-.50, 14, 2)
        for y, hue in zip(BELTS, (RUST_RED, '8d9598')):
            with placed(Matrix.Translation(V((0, 0, y)))): pulley(BIG, .42, hue, 6)
def pulley(r, w, hue, k):
    """A belt wheel: a broad rim, cut-out disc and hub."""
    h = w/2; tint(.62); rev(BLACK, [(-h, r-.09), (-h, r), (h, r), (h, r-.09)], 40); c = lin(hue, .95); rev(PAINT, [(-h, r*.80), (-h, r-.05)], 40, [blend(c, STAIN, .3)]*2) if False else None
    for s in (-1, 1): q = [(s*h*.86, r-.05), (s*h*.55, r*.80), (s*h*.30, r*.62), (s*h*.30, r*.30), (s*h*.9, r*.22), (s*h*.9, 0)]; col = [blend(c, STAIN, t) for t in (.5, .2, .12, .1, .3, .35)]; rev(PAINT, q if s > 0 else q[::-1], 36, col if s > 0 else col[::-1])
    if not far():
        for i in range(k): # Dark holes and ribs, so that one sees it turn.
            t = math.tau*(i+.5)/k
            for s in (-1, 1): tint(.14); rev_hole(r*.47*math.cos(t), r*.47*math.sin(t), s*(h*.30+.006), r*.115, s)
            t = math.tau*i/k; tint(.8, hue); [bar(PAINT, (r*.24*math.cos(t), r*.24*math.sin(t), s*h*.42), (r*.86*math.cos(t), r*.86*math.sin(t), s*h*.60), .09, .07) for s in (-1, 1)]
def rev_hole(x, y, z, r, s):
    n = 14 if near() else 8; pts = [(x+r*math.cos(math.tau*i/n), y+r*math.sin(math.tau*i/n), z) for i in range(n)]; faces(BLACK, pts, [tuple(range(n))[::s]])
def drive(): # The small belt wheels, each round its own shaft.
    with placed(AXIS['Y']): pulley(SMALL_, .46, CRANE, 4)


def fixed():
    dirt = [near_to((SILO.x, SILO.y), 3.2), near_to((MOTOR.x, -7.5), 2.2), near_to((ENGINE.x, -7.8), 2.4), near_to((CX, -7.0), 1.6), near_to((-6., 7.), 3.0)]
    slab(T, lambda x, y: .55*max(f(x, y) for f in dirt)); shell_(); bell(); mouth(); bearings(); smoke(); motor(); supply(); engine_bed(); belts(); yard()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('VentilationRotor', None, Matrix.Translation(V((CX, 0, CZ))), rotor), ('VentilationMotorWheel', None, Matrix.Translation(MOTOR), drive), ('VentilationEngineWheel', None, Matrix.Translation(ENGINE), drive), ('MountedEngine', None, Matrix.Translation(ENGINE), engine)]
MARKS = {'Port_electricity_in': (3, -10, 1.05), 'Port_air': (10, AIR, 1.05), 'Port_exhaust': (SILO.x, 10, SMOKE)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'ventilation_blower.glb').resolve(), pictures, (10., 10.))
