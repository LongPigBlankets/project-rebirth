"""The Liquid Reactor, grades 1 to 4, on one 18 x 18 m plot: a great stirred kettle in which liquids are heated until they become something new.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build liquid_reactor liquid_reactor_g2 liquid_reactor_g3 liquid_reactor_g4 --out assets/buildings/liquid_reactor_plant

After the mockups docs/plans/liquid-reactor-g1/g2/g3/g4-mockup.jpg. Places come from docs/plans/liquid_reactor_draft.py. The other three builders only
name their grade. The owner's grades (27 December 2026): Tech Levels 1, 2, 4 and 5+; G1 "a simple wood and reclaimed metal and bricks module using salvaged
equipment", G2 "cleaner and starts to use proper machinery and piping", G3 like the other plants of Tech Level 4, G4 "top of the line".

How it works. The kettle stands in the same place at every grade and its stirrer is the one thing that moves.
G1: a wood and coal fire in a brick ring heats an open iron kettle. Two tanks on a stand feed it by their own weight. A lorry's engine turns the stirrer through
the lorry's own propeller shaft and rear axle: one half of the axle goes down into the mix, on the other the wheel hub turns. The finished mix runs into the
barrel of a tank wagon, and a hand pump sends it to the east edge.
G2: a closed kettle with a steam jacket. Liquid is pumped in at the south-west, solids climb a closed screw. Vapour turns liquid again in the condenser and
gathers in the drum below it; what boils off lightly goes up the slim column. The jacket's water leaves through the small drum behind.
G3 adds a second kettle and the high-pressure vessel, to which a compressor sends hydrogen along the rack and the back of the plot.
G4 adds the sealed section along the front, whose fumes are washed in two lined towers. A window in the kettle's casing shows the real blades.
Colours are the owner's: stainless steel, cream, off-white, white and dark metal; purple, yellow and teal only by exception; no terracotta.
Moving parts: LiquidStirrer0, from G3 LiquidStirrer1 as well, and at G1 LiquidShaft. scripts/liquid_reactor_model.gd turns them.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gas_reactor_builder as gas, mixer_builder as mixer, heat_source_tunnel_builder as tunnel, salvage_kit as kit
from gas_reactor_builder import *
ref, towers = gas.ref, gas.towers
g.DETAIL = {'near': (0., 1.), 'medium': (.05, .55), 'far': (.11, .38)}
G, W, DEPTH = 1, 18., 18.                             # plant_kit.py gives other plots their own size
C = (7.2, 10.2)                                       # the kettle's middle
S = {3: (15.0, 8.2), 4: (14.8, 9.3)}                  # the second kettle's
H = (14.9, 14.7); T2 = ((13.9, 15.1), (16.4, 15.1))   # the high-pressure vessels of G3 and G4
IN_Y, OUT_Y, HOT_Y, GAS_Y = 1., 3., 9., 3.            # liquid in (west), product out (east), steam in (west, from G2), hydrogen in (west, from G3)
TOP = {1: 10.0, 2: 12.7, 3: 18.6, 4: 22.0}
AUDIT, OWNER, RUNS, FITTINGS, LINES, STRAIGHT = False, [''], [], [], [], []                     # with --audit every pipe is followed from end to end
UPWARD, UPWARD_Y = math.pi/2, 0.                      # which angle points up on a barrel that lies along x (more is south), and along y (more is east)
LIP, FLOOR, BEAM = 4.75, 3.75, 6.6                    # G1: the kettle's rim, the timber floor, the beams that carry the axle
LANTERN = {2: (8.45, 1.5, .78), 3: (11.25, 2.0, 1.0), 4: (12.75, 2.5, 1.6)}      # foot, height and radius of the drive's open frame
LANTERN1 = {3: (7.15, 1.2, .58), 4: (7.6, 1.2, .6)}
LADDER = math.radians(-31.5); WET, GRATING = '8fb5b1', '4b5153'; LIT = 'Reactor_Lit'
WINDOW = (1.2, 5.85, 8.55)                            # half its width, foot and top


def setup(grade):
    """G3 wears the finish of the other plants' second grade, with stainless steel laid over it; G4 that of their third."""
    k = (1, 2, 2, 3)[grade-1]; gas.setup(k); towers.RUST = RUST if grade == 1 else gas.PAINT      # no rusty base plates from grade 2
    if grade > 1:
        dark = ('', '4a5256', '353b3e', '3c4245')[grade-1]
        for m in (towers, ref, gas): vars(m).update(OXIDE=dark, DARKP=dark, SEAM=dark, IRONP=dark, FLANGE=dark if grade < 4 else '8d9494')
    v = globals(); v.update({n: getattr(gas, n) for n in ('PAINT', 'ZINC', 'PLUM', 'DARKP', 'STEELP', 'GREYP', 'FLANGE', 'RAIL', 'SEAM', 'BODY', 'CREAM', 'PIPEH', 'TEALP', 'BAND', 'IRONP')}); v['G'] = grade
    v['WHITE'] = ('b3a78c', 'b0afa8', 'b3b1aa', 'aca9a0')[grade-1]; v['CREAM'] = towers.CREAM = gas.CREAM = ref.CREAM = CREAM if grade in (1, 4) else 'b0aa9b'; v['METAL'] = PAINT if grade < 4 else ZINC; v['FRAME'] = IRONP if grade < 4 else STEELP; v['BAND'] = ('', '', '35224f', '35224d')[grade-1]
def shine(n):
    """What polished steel throws back in the direction `n`: dark ground, a skyline, sky, and upright bands as in reformer_builder.bright."""
    a = math.atan2(n.y, n.x)-2.05; up = n.z; k = lambda at, e: max(0, math.cos(a+at))**e
    side = .36+1.75*k(1.95, 22)+.9*k(1.2, 70)+1.3*k(.2, 14)+1.4*k(-2.2, 14)+1.2*k(3.4, 18); tall = .34+1.15*max(0, up)**5+.42*math.exp(-((up-.45)/.16)**2)+.22*max(0, -up)**3
    return side*(1-abs(up))+tall*abs(up)
def fillet(pts, bend, k):
    """The middle line of a pipe with its corners rounded."""
    out = [pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        u, v_ = (a-p), (b-p); lu, lv = u.length, v_.length; u, v_ = u/lu, v_/lv; ang = u.angle(v_)
        if ang > 3.10: out.append(p); continue
        q = min(bend/math.tan(ang/2)*1., lu*.48, lv*.48); s, e = p+u*q, p+v_*q; out += [s.lerp(p, t).lerp(p.lerp(e, t), t) for t in (i/k for i in range(k+1))]
    out.append(pts[-1]); clean = [out[0]]; [clean.append(q) for q in out[1:] if (q-clean[-1]).length > .01]; return clean
def steel_tube(pts, r, bend, v=1.):
    """A smooth stainless pipe that mirrors its surroundings, bends included."""
    line = fillet(pts, bend, 6 if near() else 3 if not far() else 1); n = max(6, round((20 if r > .2 else 14)*(1. if near() else .6 if not far() else .45))); c = lin('b0b5b7', v); at = PLACE[-1].to_3x3()
    d = [(b-a).normalized() for a, b in zip(line, line[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]; x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P, K = [], []
    for p, t in zip(line, along):
        x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
        for i in range(n): a = math.tau*i/n; m = x*math.cos(a)+y*math.sin(a); P.append(p+m*r); q = shine((at @ m).normalized()); K.append([min(1., q*z) for z in c])
    faces(STAINLESS, P, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(line)-1) for i in range(n)], True, K)
def steel(hue): return G > 1 and hue == STEELP
def collar(p, d, r, hue=None, wide=1.42, t=.07):
    hue = hue or SEAM
    if not steel(hue): return towers.collar(p, d, r, hue, wide, t)
    if far() or (r < .25 and not near()): return
    keep = TINT[:]
    with spot(p, d): tint(.62, 'b0b5b7'); rev(STAINLESS, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 20)
    TINT[:] = keep
def pipe(pts, r, hue=None, m=None, bend=None, v=.95, every=5.5, n=16, ends=True):
    """As in process_tower_builder, but stainless pipes are smooth and mirror their surroundings."""
    q = [V(p) for p in pts]; pts = q[:1]; [pts.append(p) for p in q[1:] if (p-pts[-1]).length > .005]; bend = bend or r*2.4; before = {k: len(b.faces) for k, b in g.B.items()} if AUDIT else None; LINES.append((pts, r))
    if not steel(hue): towers.pipe(pts, r, hue, m, bend, v, every, n, ends)
    elif r > .13 or not far():
        steel_tube(pts, r, bend, v+.05)
        for a, b in zip(pts, pts[1:]) if not far() else ():        # a joint every few metres
            L = (b-a).length; d = (b-a).normalized(); k = round(L/every); [collar(a+d*(L*i/k), d, r, hue) for i in range(1, k)]
    if AUDIT: STRAIGHT.append(pts); RUNS.append((OWNER[0], fillet(pts, bend, 5), r, {k: (before.get(k, 0), len(b.faces)) for k, b in g.B.items()}))
def fitting(f):
    """Marks what sits in a pipe on purpose (flanges, valves, pumps), so that the check of the pipes passes over it."""
    def made(*a, **k):
        before = {m: len(b.faces) for m, b in g.B.items()} if AUDIT else None; out = f(*a, **k)
        if AUDIT: FITTINGS.append({m: (before.get(m, 0), len(b.faces)) for m, b in g.B.items()})
        return out
    return made
def valve(p, away, r, s=.42):
    """A cast body between two flanges, its bonnet, and a wheel (a sealed drive at G4) on a stem. Which way the pipe runs is read from the last pipes laid."""
    p, away = V(p), V(away); best = None
    for line, q in LINES[-6:]:
        for a, b in zip(line, line[1:]):
            d = b-a; t = max(0, min(1, (p-a).dot(d)/max(1e-6, d.dot(d)))); k = (a+d*t-p).length
            if k < s and (best is None or k < best[0]): best = (k, a+d*t, d.normalized(), q)
    if far():
        tint(.7, DARKP); box(PAINT, p, (s*.8, s*.8, s*.9)); tint(1., '6b3f38' if G == 1 else 'd8d6cf' if G > 3 else '2b3134')
        with spot(p+away*(s*.5+.22), away): return rev(PAINT, [(0, r), (.03, r), (.03, 0)], 10)
    if best: _, p, d, q = best; [collar(p+d*k, d, q, SEAM if G == 1 else PIPEH, 1.75, .035) for k in (-s*.62, s*.62)]
    w = best[3]*1.2 if best else s*.40; k = w*1.55; tint(.7, DARKP)
    if best:
        with spot(p, d): rev(PAINT, [(-s*.58, w), (-s*.40, w*1.05), (0, w*1.45), (s*.40, w*1.05), (s*.58, w)], 18)
    with spot(p, away):
        tint(.72, DARKP); rev(PAINT, [(0, w*.8), (k, w*.8), (k, w*1.15), (k+.05, w*1.15), (k+.10, w*1.15), (k+.10, w*.5), (k+.26, w*.36), (k+.26, 0)], 16); near() and bolts(k+.11, w*.95, 6, .03); tint(.6); tube(IRON, [(0, 0, k+.2), (0, 0, k+.26+r*.9)], .028, 8)
    h = k+.22+r*.9
    with spot(p+away*h, away):
        if G > 3: tint(1., 'd8d6cf'); rev(PAINT, [(-r*.4, r*.5), (-r*.3, r*.85), (r*.9, r*.85), (r*1.1, r*.6), (r*1.1, 0)], 16); tint(1., TEALP); rev(PAINT, [(r*1.1, r*.3), (r*1.3, r*.3), (r*1.3, 0)], 10)
        else: tint(1., '6b3f38' if G == 1 else '2b3134'); handwheel(r, 5, PAINT, .026)
def gleam(p, q, r, turn=2.05, v=1.):
    """Painted light on a pipe; the steel pipes from grade 2 on carry their own."""
    if G == 1: gas.gleam(p, q, r, turn, v)
collar, valve = fitting(collar), fitting(valve)
def frame(v=.8): tint(v, FRAME); return METAL
def joints(ps, r, hue=None):
    """Bolted flanges, two by two, wherever a pipe is joined to something."""
    if far(): return
    for p, d in ps:
        p, d = V(p), V(d).normalized(); [collar(p+d*q, d, r, hue or (SEAM if G == 1 else PIPEH), 1.55, .045) for q in (-.055, .055)]
        if near() and .13 < r <= .4: tint(.45); [box(IRON, p+a, (.05, .05, .05)) for a in ring_points(d, r*1.33, 6)]
def ring_points(d, r, n):
    m = toward(d).to_3x3(); return [m @ V((r*math.cos(a), r*math.sin(a), 0)) for a in (math.tau*k/n for k in range(n))]
def run(pts, r, hue=None, ends=(True, True), bend=None, **k):
    """A pipe with a pair of flanges at each end that is asked for."""
    pts = [V(p) for p in pts]; pipe(pts, r, hue or PIPEH, bend=bend, ends=False, **k); a, b = (pts[1]-pts[0]).normalized(), (pts[-2]-pts[-1]).normalized(); joints([q for q, yes in (((pts[0]+a*.22, a), ends[0]), ((pts[-1]+b*.22, b), ends[1])) if yes], r, hue)
def at_c(c, r, a, z): return V((c[0]+r*math.cos(a), c[1]+r*math.sin(a), z))
def prop(x, y, z0, z1, w=.12, hue=None):
    """An upright post on a plate."""
    tint(.75, hue or FRAME); bar(METAL, (x, y, z0), (x, y, z1), w); far() or box(METAL, (x, y, z0+.03), (w*2.6, w*2.6, .06))
def into_ground(x, y, r, hue, z=None):
    """A pipe that goes down into the plot through a bolted sleeve."""
    tint(.72); far() or block(x-.3, x+.3, y-.3, y+.3, T, .30, CON); far() or [collar((x, y, q), UP, r, SEAM if G == 1 else STEELP, 1.7, .05) for q in (.36, .47)]
def port(y, r, hue, side=-1, z=LOW, inner=.7):
    """The last piece of a pipe at the west (-1) or east (1) edge."""
    e = 0. if side < 0 else W; pipe([(e-side*inner, y, z), (e-side*.06, y, z)], r, hue, ends=False); mouth((e, y, z), (side, 0, 0), r, hue)
def vapour_out(c, r, z, y):
    """What the small cooler at the column's head cannot turn liquid goes down behind it, along the ground, and leaves at the north edge, three metres from the
    corner: there a Condenser fits against the edge without standing in front of a Mixer on the west side."""
    x, o = 1., 3.; run([(x, c[1]+.36, z), (x, y, z), (x, y, PORT), (o, y, PORT), (o, W-.06, PORT)], .13, bend=.2, ends=(True, False)); joints([((x, y, q), UP) for q in (3.2, 7.4, z-1.4)]+[((1.9, y, PORT), (1, 0, 0))], .13)
    mouth((o, W, PORT), (0, 1, 0), .13, STEELP)
    if not far(): a = math.atan2(y-c[1], x-c[0]); m = frame(.75); [bar(m, at_c(c, r-.04, a, q), (x, y, q), .08) for q in (3.6, 9.2)]
def pillars(c, r, tops, angles, w=.105):
    """Slim round pillars against the edge of a walkway, on small feet."""
    for a in angles:
        p = at_c(c, r, a, 0); tint(.82, FRAME); tube(METAL, [(p.x, p.y, T), (p.x, p.y, tops[-1]+.05)], w, 12 if near() else 6)
        if far(): continue
        with here(p.x, p.y): tint(.7, FRAME); rev(METAL, [(T, .26), (T+.06, .26), (T+.06, w)], 14); near() and bolts(T+.08, .2, 6, .05); [rev(METAL, [(z-.40, w), (z-.40, w+.06), (z-.02, w+.06), (z-.02, w)], 12) for z in tops]
def ringrail(c, r, z, gate=None, h=1.1):
    a0, a1 = (gate+.42/r, gate+math.tau-.42/r) if gate is not None else (0, math.tau); n = 16 if near() else 10 if not far() else 7; ref.fence([at_c(c, r, a0+(a1-a0)*i/n, z) for i in range(n+1)], h)
def motor_up(c, z, r, L, hue):
    """An upright finned motor with a dark cowl."""
    m = PAINT if hue != STEELP else ZINC
    with here(*c, z):
        tint(.9, hue); rev(m, [(0, r*1.2), (.07, r*1.2), (.09, r), (L, r), (L, r*1.07), (L+.10, r*1.05), (L+.16, r*.7), (L+.17, 0)], 24)
        if far(): return
        tint(1., hue); [box(m, polar(r*1.05, a, L*.53), (r*.17, .035, L*.84), a) for a in (math.tau*i/(18 if near() else 9) for i in range(18 if near() else 9))]; tint(.7, hue); box(m, (r*1.12, 0, L*.35), (r*.5, r*.62, r*.7)); tint(.35, DARKP); rev(PAINT, [(L+.165, r*.62), (L+.175, 0)], 16)
def lantern(c, z, h, r, gear, motor, posts=4):
    """The stirrer's drive on a lid: an open frame in which the coupling turns, a gearbox and an upright motor."""
    with here(*c, z):
        m = frame(.85); rev(m, [(-.14, r+.34), (.06, r+.34), (.06, r*.45)], 32); far() or bolts(.09, r+.22, 16, .07); [tube(m, [polar(r, a, .05), polar(r, a, h)], .10 if r < .9 else .12, 10) for a in (math.tau*(k+.5)/posts for k in range(posts))]
        frame(.75); rev(m, [(h-.08, 0), (h-.08, r+.26), (h+.10, r+.26), (h+.10, r*.5)], 32); near() and bolts(h+.13, r+.15, 14, .06)
        k = h+.10; q = PAINT if gear != STEELP else ZINC; tint(.95, gear); rev(q, [(k, r*1.0), (k+r*.30, r*1.0), (k+r*.42, r*.90), (k+r*.62, r*.80), (k+r*.62, r*.92), (k+r*.75, r*.92), (k+r*.75, r*.5)], 32); near() and bolts(k+r*.78, r*.80, 12, .055)
        if not far(): tint(.8, gear); [box(q, polar(r*.98, a, k+r*.2), (.12, .10, r*.42), a) for a in (math.tau*i/8 for i in range(8))]
    motor_up(c, z+h+.10+r*.75, r*.56, r*1.75, motor)
def coupling(h, r):
    """What turns in the open frame: the shaft and two bolted halves, with a stripe of yellow so that the turning shows."""
    def draw():
        tint(.95, STEELP); rev(ZINC, [(-.15, r*.19), (h, r*.19)], 14)
        for lo, hi, q in ((.10, .20, .45), (.20, .28, .66), (.36, .47, .66), (.47, .54, .66), (.54, .74, .45)): tint(.95 if q > .5 else .8, STEELP); rev(ZINC, [(h*lo, 0), (h*lo, r*q), (h*hi, r*q), (h*hi, 0)], 26)
        if far(): return
        tint(.4); [box(IRON, polar(r*.56, a, h*.55), (.09, .09, h*.08), a) for a in (math.tau*k/8 for k in range(8))]; tint(1., YELLOW); [box(COAT, polar(r*.665, a, h*.415), (.03, r*.26, h*.10), a) for a in (0, math.pi)]
    return draw
def hatch(p, out, r=.52):
    """A round manhole with a bolted lid on two hinges."""
    with spot(p, out):
        m = ZINC; tint(.8, STEELP); rev(m, [(-.25, r*.84), (.30, r*.84), (.30, r*1.08), (.385, r*1.08)], 26); tint(.95, STEELP); rev(m, [(.395, r*1.08), (.47, r*1.08), (.53, r*.8), (.56, 0)], 26)
        if far(): return
        tint(.45); bolts(.48, r*.95, 14, .07); tint(.7, FRAME); near() and [bar(METAL, (s*.12, r*1.0, .40), (s*.12, r*1.3, .34), .07) for s in (-1, 1)]; tint(.7, STEELP); bar(m, (-.16, -r*.3, .62), (.16, -r*.3, .62), .045); [bar(m, (s*.16, -r*.3, .5), (s*.16, -r*.3, .62), .045) for s in (-1, 1)]
def nozzle(p, r, hue=None, up=.35):
    """A short neck with a flange on a lid."""
    with here(*p): tint(.85, hue or STEELP); q = PAINT if hue else ZINC; rev(q, [(-.35, r), (up, r), (up, r*1.6), (up+.07, r*1.6), (up+.07, r*.6)], 18); near() and bolts(up+.09, r*1.32, 8, .05)
def exchanger(p, L, r, hue=STEELP, turn=2.05):
    """A lying tube heat exchanger: a bright shell between two thick bolted heads."""
    with spot(p, 'X'):
        bright([(.55, r), (L-.55, r)], None, 1.05, 40, turn); tint(.85, STEELP)
        for a, s in ((0, 1), (L, -1)):
            q = [(a, 0), (a+s*.02, r*.92), (a+s*.22, r*1.0), (a+s*.42, r*1.0)]; rev(ZINC, q if s > 0 else q[::-1], 32)
            for o in (.40, .55): z = a+s*o; rev(ZINC, [(z-.06, r), (z-.06, r*1.20), (z+.06, r*1.20), (z+.06, r)], 32)
            near() and [bolts(a+s*o, r*1.12, 20, .07) for o in (.475,)]
        if not far(): tint(.7, STEELP); [rev(ZINC, [(z-.03, r-.01), (z-.03, r+.03), (z+.03, r+.03), (z+.03, r-.01)], 32) for z in (L*.36, L*.64)]
@fitting
def inline_pump(p, d, k=.8, hue=None, post=True):
    """A pump that sits in the pipe itself: the casing between two flanges, its motor upright on top, a stand below."""
    p, d = V(p), V(d).normalized(); hue = hue or (TEALP if G < 4 else WHITE); joints([(p-d*.42*k, d), (p+d*.42*k, d)], .15*k/.8, STEELP if G > 1 else None)
    with here(p.x, p.y, p.z):
        tint(.8, FRAME); rev(METAL, [(-.24*k, 0), (-.24*k, .24*k), (-.18*k, .38*k), (.16*k, .38*k), (.24*k, .26*k), (.40*k, .20*k), (.40*k, .30*k), (.46*k, .30*k)], 22); near() and bolts(.17*k, .33*k, 10, .045)
    motor_up((p.x, p.y), p.z+.46*k, .26*k, .72*k, hue)
    if post and not far(): prop(p.x, p.y, T, p.z-.22*k, .13); tint(.72); block(p.x-.32, p.x+.32, p.y-.32, p.y+.32, T, .24, CON)
@fitting
def relief(p, turn=0.):
    """A safety valve: it stands on a neck, a spring under its bonnet holds it shut, and it blows off sideways and upwards."""
    nozzle(p, .11, None, .16)
    with here(*p, turn):
        tint(.75, IRONP); rev(PAINT, [(.22, .10), (.26, .15), (.48, .15), (.52, .10), (.80, .085), (.84, .05), (.92, .05), (.92, 0)], 16); far() or steel_tube([V((.10, 0, .38)), V((.42, 0, .38)), V((.42, 0, 1.45))], .075, .16); far() or [box(PAINT, (.20, 0, .38), (.04, .24, .24))]
def top_condenser(c, r, a, top, z0, z1, z_back, R=.42, z_arch=None, r_=.21, gap=.24):
    """What leaves the column at its head turns liquid in this small cooler, which hangs on the column, and runs back into it."""
    q = at_c(c, r+gap+R, a, 0); d = polar(1, a); z_arch = z_arch or top+1.1; run([(*c, top), (*c, z_arch), (q.x, q.y, z_arch), (q.x, q.y, z1+.1)], r_, bend=min(.5, (r+.2+R)*.42))
    with here(q.x, q.y):
        bright([(z0+.26, R), (z1-.26, R)], None, 1., 32, 2.05); tint(.8, STEELP); rev(ZINC, [(z1-.26, R), (z1-.10, R*.86), (z1, .22), (z1, 0)], 28); rev(ZINC, [(z0, 0), (z0, .14), (z0+.10, R*.86), (z0+.26, R)], 28)
        if not far(): tint(.7, FRAME); [rev(METAL, [(z+o-.04, R-.01), (z+o-.04, R*1.2), (z+o+.04, R*1.2), (z+o+.04, R-.01)], 28) for z in (z0+.36, z1-.36) for o in (-.045, .045)]
    if not far(): m = frame(.75); [bar(m, at_c(c, r-.05, a+s*.3/r, z), at_c((q.x, q.y), R*.7, a+math.pi-s*.75, z), .10) for z in (z0+.62, z1-.62) for s in (-1, 1)]; b = V((-d.y, d.x, 0)); [run([V((q.x, q.y, z))+d*(R-.06)+b*s, V((q.x, q.y, z))+d*(R+.2)+b*s, V((q.x, q.y, .25))+d*(R+.2)+b*s], .06, TEALP, (True, False), bend=.13) for z, s in ((z0+.55, .13), (z1-.55, -.13))] if near() else None
    run([(q.x, q.y, z0+.03), (q.x, q.y, z_back), tuple(at_c(c, r-.08, a, z_back))], .085, bend=.16, ends=(False, True))
def out_below(z0, pts, r=.15, at=None):
    """The kettle's own outlet: from the lowest point of its floor through a valve and along the ground."""
    c = at or C; run([(*c, z0+.12), (*c, pts[0][2]), *pts], r, bend=.3, ends=(True, True)); d = (V(pts[0])-V((*c, pts[0][2]))).normalized(); valve(V((*c, pts[0][2]))+d*.95, UP, .2, .34)
def powder(x0, x1, y0, y1, z, rise, hue='f4efdf', seed=4):
    """Pale loose stuff lying in a hopper."""
    e = random.Random(seed); n = 14 if near() else 6 if not far() else 2; xm, ym = (x0+x1)/2, (y0+y1)/2; pts, cols = [], []; c = lin(hue)
    for j in range(n+1):
        for i in range(n+1): x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*j/n; q = e.uniform(.86, 1.05); pts.append((x, y, z+rise*max(0, 1-math.hypot(x-xm, y-ym)/(.62*(x1-x0)))+(e.uniform(-.025, .025) if near() else 0))); cols.append([a*q for a in c])
    faces(CON, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], True, cols)
def rack_(x0, x1, ys, z, pipes, tray=True):
    """A low steel rack along the west edge. `pipes` are (x, radius, colour, from y, to y)."""
    m = frame(.75)
    for y in ys: [bar(m, (x, y, T), (x, y, z+.02), .13) for x in (x0, x1)]; bar(m, (x0-.1, y, z-.02), (x1+.1, y, z-.02), .12, .18); far() or [box(m, (x, y, T+.03), (.3, .3, .06)) for x in (x0, x1)]; far() or bar(m, (x0, y, z*.58), (x1, y, z*.58), .09)
    if not far(): [bar(m, (x, a, z-.12), (x, b, z-.12), .09, .13) for x in (x0, x1) for a, b in zip(ys, ys[1:])]; [bar(m, (x1, a, .5), (x1, b, z*.56), .06) for a, b in list(zip(ys, ys[1:]))[::2]]
    for x, r, hue, a, b in pipes: pipe([(x, a, z+.09+r), (x, b, z+.09+r)], r, hue, ends=False); joints([((x, y, z+.09+r), (0, 1, 0)) for y in ((a*3+b)/4, (a+3*b)/4)], r, hue)
    if tray and not far(): q = z*.58+.08; tint(.6, STEELP); bar(ZINC, ((x0+x1)/2, ys[0], q), ((x0+x1)/2, ys[-1], q), .42, .05); tint(.22); [bar(BLACK, ((x0+x1)/2+o, ys[0], q+.05), ((x0+x1)/2+o, ys[-1], q+.05), .06) for o in (-.13, -.04, .05, .14)]
def standing(c, r, h, hue, seed, gate, ladder_=True, hoops=(2.6, 5.0)):
    """An upright steel tank with a round shoulder, a rail on top and a ladder."""
    z1 = h-.62
    with here(*c):
        tint(.74); rev(CON, [(T, r+.26), (.36, r+.26), (.36, 0)], 40); tint(.7, FRAME); rev(PAINT, [(.36, r+.13), (.46, r+.13), (.46, r-.02)], 40); near() and bolts(.48, r+.07, 20, .06)
        if hue == STEELP: bright([(.45, r), (z1, r)], None, .92, 48, 2.05); prof = [(z1+.62*math.sin(t*math.pi/12), r*math.cos(t*math.pi/12)) for t in range(6)]+[(h, 0)]; bright(prof, None, .92, 48, 2.05)
        else: towers.courses(r, .44, z1, 4, hue, seed, []); q = lin(hue); prof = [(z1+.62*math.sin(t*math.pi/12), r*math.cos(t*math.pi/12)) for t in range(6)]+[(h, 0)]; rev(PAINT, prof, 48, [q]*7)
        if not far(): tint(.72, FRAME); [rev(PAINT, [(z-.05, r-.01), (z-.05, r+.05), (z+.05, r+.05), (z+.05, r-.01)], 48) for z in hoops]; towers.manway(r, gate-.75, 1.35, .38)
        tint(.7, FRAME); rev(PAINT, [(h-.1, .20), (h+.28, .20), (h+.28, .27), (h+.36, .27), (h+.36, 0)], 16)
    ringrail(c, r-.13, z1+.10, gate)
    if ladder_: gas.way_up(c, r, gate, (z1+.15,), h > 7.5, r)
def feed_pump(x, y, k=.85, hue=None, turn=math.pi/2, z=0.):
    """A pump lying along x, its suction to the west at .98k above the ground; `z` sets it lower or on a plinth, so that the pipe meets it in one line."""
    if z > 0: tint(.72); block(x-1.62*k, x+1.62*k, y-.68*k, y+.68*k, T, T+z+.02, CON)
    with here(0, 0, z): gas.pump(x, y, turn, k, hue or TEALP)
def drum_(p, L, r, hue, feet=(.2, .8), v=.95, seed=1):
    """A lying pressure vessel with smooth rounded ends, a bolted flange near each, plate seams and two saddles."""
    x, y, z = p; m = STAINLESS if hue == STEELP else PAINT; e = random.Random(seed); n = max(10, round((44 if r > .9 else 30)*(1. if near() else .6 if not far() else .4))); k = max(2, round(L/2.4)); c = lin(hue, v); h = r*.46
    with spot(p, 'X'):
        for a, s_ in ((h, -1), (L-h, 1)):
            q = [(a+s_*h*math.sin(t*math.pi/16), r*math.cos(t*math.pi/16)) for t in range(9)]; q = q if s_ > 0 else q[::-1]; A = [math.tau*i/n for i in range(n)]
            faces(m, [(w*math.cos(t), w*math.sin(t), z_) for z_, w in q for t in A], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(8) for i in range(n)], True, [[min(1., q_*(.93+.10*math.cos(t-UPWARD))) for q_ in c] for _ in q for t in A])
        if hue == STEELP: bright([(h, r), (L-h, r)], None, 1., 40, 2.05)
        else:
            for i in range(k): a, b = h+(L-2*h)*i/k, h+(L-2*h)*(i+1)/k; w = lin(hue, v*e.uniform(.95, 1.02)); rev(m, [(a, r), (a+.12, r), (b-.12, r), (b, r)], n, [blend(w, STAIN, .22), w, w, blend(w, STAIN, .22)])
        if not far():
            tint(.75, SEAM)
            for a in (h+.10, L-h-.10): [rev(PAINT, [(a+o-.04, r-.02), (a+o-.04, r*1.07+.03), (a+o+.04, r*1.07+.03), (a+o+.04, r-.02)], n) for o in (-.05, .05)]; near() and bolts(a+.10, r*1.04+.015, round(r*14), .05)
    [towers.saddle(x+L*f, y, z, r, 'X') for f in feet]
def cond_drum(x0, y, L, a):
    """What the steam becomes in the jacket gathers in this small drum behind the kettle, and a pump sends it back into the ground main."""
    r = .52; drum_((x0, y, 1.15), L, r, CREAM if G < 4 else STEELP, feet=(.2, .8), seed=6); e = at_c(C, {2: 3.12, 3: 3.55}[G], a, {2: 3.95, 3: 4.75}[G]); d = polar(1, a)
    run([e, (e.x, y, e.z), (e.x, y, 1.6)], .13, PIPEH, bend=.3); tint(.7, IRONP); far() or box(PAINT, (e.x, y, 2.75), (.34, .34, .40)); feed_pump(x0+L+1.25, y, .72, IRONP, z=.214); run([(x0+L-.05, y, .92), (x0+L+.30, y, .92)], .11, PIPEH, (False, False)); q = x0+L+1.25-.95*.72; run([(q, y, 1.12), (q, y, 1.9), (q, y+1.05, 1.9), (q, y+1.05, .3)], .11, PIPEH, (True, False), bend=.25); into_ground(q, y+1.05, .11, PIPEH)
    far() or gauge((x0+.9, y-r-.04, 1.35), '-Y', .13)


# ------------------------------------------------------------------ grade 1: timber, old brick and salvage
def wood(v=1., e=None): q = v*(e or rnd).uniform(.80, 1.10); w = (e or rnd).uniform(-.04, .04); TINT[:] = [.86*q*(1+w), .87*q, .86*q*(1-w)]
def beam(a, b, w=.26, h=None, v=.9): wood(v); bar(WOOD, a, b, w, h)
BRICKHUE = (.56, .76, .86)
SCRAP = ('5f7a63', '5f7b8a', 'b58f48', 'b9b2a0', '8d8d88', '6f8272', '8a5648', '4f6a72', '9a9c94')      # faded paint of whatever each sheet came from, as on Assembly G1
def sheets(p, along, across, wide=.8, seed=1, rusty=.3, order=None):
    """Overlapping corrugated sheets from many roofs and lorries: each in a faded colour of its own, some with none left."""
    e = random.Random(seed); p, along, across = V(p), V(along), V(across); k = max(1, round(across.length/wide)); n = along.cross(across).normalized(); n = -n if n.z < 0 else n; last = None
    for i in range(k):
        old = e.random() < rusty and last != 'old'; hue = order[i % len(order)] if order else e.choice([h for h in SCRAP if h != last]); last = 'old' if old else hue; tone = e.uniform(.70, 1.0)
        if old: TINT[:] = [tone, tone*.94, tone*.88]
        else: tint(e.uniform(.88, 1.08), hue)
        kit.corrugated(p+across*(i/k)+n*(.014*(i % 2)), along*(1+e.uniform(-.05, .03)), across*(1.07 if i < k-1 else 1)/k, RUST if old else PAINT, shift=(e.random()*3, e.random()*3), rust=None if old else kit.rusting(e.random(), e.choice((.6, 1., 1.5))))
def soot_at(p, spots): return min(.85, sum(k*max(0, 1-(V(p)-V(q)).length/r) for q, r, k in spots))
def brickwork(x0, x1, y0, y1, z0, z1, seed=1, spots=(), damp=.5, holes=()):
    """Four walls and a top of old brick. `holes` leaves out faces: 'S', 'E', 'N', 'W', 'T'."""
    e = random.Random(seed); step = .42 if near() else .9 if not far() else 9.; v = e.uniform(.92, 1.06)
    def wall(o, a, b):
        o, a, b = V(o), V(a), V(b); n, m = max(1, round(a.length/step)), max(1, round(b.length/step)); pts = [o+a*(i/n)+b*(j/m) for j in range(m+1) for i in range(n+1)]; cols = []
        for p in pts: k = (1-soot_at(p, spots))*(1-damp*max(0, 1-(p.z-T)/.8))*v*e.uniform(.9, 1.1); cols.append([k*c for c in BRICKHUE])
        faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
    X, Y, Z = V((x1-x0, 0, 0)), V((0, y1-y0, 0)), V((0, 0, z1-z0))
    for s, o, a, b in (('S', (x0, y0, z0), X, Z), ('E', (x1, y0, z0), Y, Z), ('N', (x1, y1, z0), -X, Z), ('W', (x0, y1, z0), -Y, Z), ('T', (x0, y0, z1), X, Y)): s in holes or wall(o, a, b)
def round_bricks(r0, r1, z0, z1, seed, spots, n=64):
    """A ring of old brick, r0 wide at the foot and r1 at the top."""
    e = random.Random(seed); n = n if near() else 36 if not far() else 16; m = max(1, round((z1-z0)/(.34 if near() else .8 if not far() else 9))); pts, cols, uvs = [], [], []
    for j in range(m+1):
        for i in range(n+1): a = math.tau*i/n; r = r0+(r1-r0)*j/m; p = polar(r, a, z0+(z1-z0)*j/m); k = (1-soot_at(p+V((*C, 0)), spots))*(1-.45*max(0, 1-(p.z-T)/.7))*(e.uniform(.88, 1.1) if i < n else 1.); pts.append(p); cols.append([k*c for c in BRICKHUE]); uvs.append((a*3.35*FINE, (p.z+(r0-r))*FINE))
    faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols, uvs)
def strap(x, y, z, r, axis='X', w=.18):
    with spot((x, y, z), axis): tint(.62, '4a3a30'); rev(RUST, [(-w/2, r-.02), (-w/2, r+.05), (w/2, r+.05), (w/2, r-.02)], 32); near() and bolts(0, r+.07, 10, .06)
def fire_place():
    spots = [((C[0], C[1]-3.9, 1.9), 1.5, .8), ((C[0], C[1]-3.4, 2.4), 1.8, .5), ((C[0]-2, C[1]+2.6, 1.2), 1.5, .5)]
    with here(*C):
        round_bricks(3.35, 3.35, T, 2.30, 3, spots); round_bricks(3.35, 2.72, 2.30, 2.62, 4, [((*C, 2.6), 4.2, .5)])
        for z in (1.02, 2.05): tint(.62); hoop(z, 3.35, .13, .05, RUST, 60); near() and bolts(z, 3.42, 24, .06)
    x0, x1, y0, y1 = C[0]-1.05, C[0]+1.05, C[1]-3.95, C[1]-2.9; brickwork(x0, C[0]-.55, y0, y1, T, 1.95, 5, spots, holes='T'); brickwork(C[0]+.55, x1, y0, y1, T, 1.95, 6, spots, holes='T'); brickwork(C[0]-.55, C[0]+.55, y0, y1, 1.35, 1.95, 7, spots, holes='T'); brickwork(C[0]-.55, C[0]+.55, y0, y1, T, .48, 8, spots); tint(.55); block(x0-.06, x1+.06, y0-.06, y1, 1.95, 2.07, CON)
    # The stoke hole: a dark throat, the fire well back in it, and an iron frame whose door stands open.
    tint(.16); block(C[0]-.55, C[0]+.55, y0+.75, y0+.8, .48, 1.35, BLACK); [block(C[0]+s*.55-.02, C[0]+s*.55+.02, y0, y0+.8, .48, 1.35, BLACK) for s in (-1, 1)]
    tint(1.); e = random.Random(2); box(EMBER, (C[0], y0+.5, .52), (.95, .55, .08)); [stone(V((C[0]+e.uniform(-.42, .42), y0+e.uniform(.22, .72), .58)), .16, e, BLACK if k % 3 else EMBER, 1.3) for k in range(16 if near() else 6 if not far() else 0)]
    tint(.55); [bar(IRON, (C[0]+a, y0-.03, b), (C[0]+c, y0-.03, d), .09, .11) for a, b, c, d in ((-.6, .44, -.6, 1.4), (.6, .44, .6, 1.4), (-.65, 1.4, .65, 1.4), (-.65, .46, .65, .46))]
    if not far():
        with here(C[0]+.62, y0-.06, 0, math.radians(-68)): tint(.6); block(0, .98, -.03, .03, .5, 1.36, RUST); tint(.5); [block(.05, .95, -.05, -.02, z, z+.08, IRON) for z in (.66, 1.12)]; near() and block(.82, .88, -.13, -.03, .85, 1.02, IRON)
    # The flue: a low brick tunnel to the chimney.
    a, b = V((5.35, 12.75, 0)), V((2.1, 16.0, 0)); d = b-a
    with here(a.x, a.y, 0, math.atan2(d.y, d.x)): brickwork(0, d.length, -.42, .42, T, 1.25, 9, (), .5, 'EW'); tint(.6); far() or [block(q, q+.10, -.46, .46, T, 1.30, RUST) for q in (.9, 2.4, 3.9)]
    top = 9.55; e = [((1.75, 16.35, top+.1), 2.4, .75)]; brickwork(.95, 2.55, 15.55, 17.15, T, 1.45, 11, e); brickwork(1.15, 2.35, 15.75, 16.95, 1.45, 9.05, 12, e, 0, 'T'); brickwork(1.02, 2.48, 15.62, 17.08, 9.05, top, 13, e, 0, 'T')
    tint(.4); [block(*q, top-.02, top+.05, CON) for q in ((1.02, 2.48, 15.62, 15.95), (1.02, 2.48, 16.75, 17.08), (1.02, 1.36, 15.95, 16.75), (2.14, 2.48, 15.95, 16.75))]; tint(.07); block(1.36, 2.14, 15.95, 16.75, top-.5, top-.45, BLACK)
    if not far(): tint(.10); [block(*q, top-.45, top-.02, BLACK) for q in ((1.34, 1.37, 15.95, 16.75), (2.13, 2.16, 15.95, 16.75), (1.36, 2.14, 15.93, 15.96), (1.36, 2.14, 16.74, 16.77))]
    for z in (3.7, 6.2, 8.4):
        tint(.55); o = .025
        for x0, x1, y0, y1 in ((1.15-o, 2.35+o, 15.75-o, 15.78-o), (1.15-o, 2.35+o, 16.92+o, 16.95+o), (1.15-o, 1.18-o, 15.75-o, 16.95+o), (2.32+o, 2.35+o, 15.75-o, 16.95+o)): block(x0, x1, y0, y1, z, z+.13, RUST)
        tint(.42); near() and [box(IRON, (x, y, z+.065), (.12, .12, .12)) for x in (1.13, 2.37) for y in (15.73, 16.97)]
def open_kettle():
    r = 2.75; hoops = (3.05, 4.15); runs = streaks(r, hoops+(LIP, LIP, 3.9), 6, 46)
    with here(*C):
        towers.courses(r, 2.55, LIP, 2, 'b4ab97', 5, runs)
        for z in hoops: tint(.6); hoop(z, r, .15, .06, RUST, 60); near() and bolts(z, r+.07, 36, .06)
        tint(.66); rev(RUST, [(LIP-.10, r), (LIP-.10, r+.17), (LIP+.02, r+.17), (LIP+.02, r-.07), (LIP-.05, r-.07)], 60); near() and bolts(LIP+.035, r+.08, 40, .05)
        q = lin('8a7f6b', .8); rev(PAINT, [(LIP, r-.07), (LIP-.25, r-.07), (LIP-.62, r-.07)], 60, [blend(q, STAIN, .5), q, lin('a0957a', .9)]); mixer.surface(r-.07, LIP-.42, '978a69', 4, 8, .95)
    [gas.patch(C, r, *q) for q in ((-1.95, 3.24, 1.5, .84, SCRAP[0]), (-1.38, 3.30, .75, .74, SCRAP[2]), (-.72, 3.24, 1.7, .84, SCRAP[1]), (-2.62, 3.3, 1.2, .76, SCRAP[4]), (.15, 3.3, 1.1, .75, SCRAP[3]), (.85, 3.24, 1.5, .84, SCRAP[5]), (2.2, 3.3, 1.3, .8, SCRAP[6]), (-2.25, 4.24, .8, .38, SCRAP[3]), (-1.15, 4.24, 1.0, .38, SCRAP[7]))]
def floor_():
    """The plank floor round the kettle, on posts; a stair, a rail, and two trestles whose beams carry the axle."""
    x0, x1, y0, y1 = 2.6, 11.8, 5.6, 14.8; r = 2.94; e = random.Random(8); n = round((x1-x0)/(.29 if not far() else 1.15))
    for i in range(n):
        a, b = x0+(x1-x0)*i/n+.012, x0+(x1-x0)*(i+1)/n-.012; q = r*r-max(0, max(abs((a+b)/2-C[0])-(b-a)/2, 0))**2; lo, hi = (C[1]-q**.5, C[1]+q**.5) if q > 0 else (None, None)
        for u, v in ((y0, lo), (hi, y1)) if lo else ((y0, y1),): wood(e.uniform(.72, 1.08)); block(a, b, u-e.uniform(0, .07), v if v != y1 else v+e.uniform(0, .07), FLOOR-.08, FLOOR+e.uniform(-.008, .008), WOOD)
    with here(*C): tint(.6); rev(RUST, [(FLOOR-.10, r-.01), (FLOOR-.10, r+.14), (FLOOR+.03, r+.14), (FLOOR+.03, r-.01)], 60)
    P = [(x, y) for x in (2.85, 11.55) for y in (5.85, 10.2, 14.55)]+[(7.2, 14.55)]
    for x, y in P: tint(.7); block(x-.3, x+.3, y-.3, y+.3, T, .36, CON); beam((x, y, .36), (x, y, FLOOR-.38), .30); near() and [tint(.5), box(RUST, (x, y, .55), (.34, .34, .16))]
    [beam((x, y0, FLOOR-.24), (x, y1, FLOOR-.24), .24, .30) for x in (2.85, 11.55)]; [beam((x0, y, FLOOR-.53), (x1, y, FLOOR-.53), .24, .28) for y in (5.85, 14.55)]
    if not far():
        [beam((x, y0+.05, FLOOR-.17), (x, C[1]-math.sqrt(max(.2, r*r-(x-C[0])**2))-.1 if abs(x-C[0]) < r else y1-.05, FLOOR-.17), .13, .18, .75) for x in (4.0, 5.2, 6.4, 8.0, 9.2, 10.4)]
        for x in (2.85, 11.55):
            for y in (5.85, 10.2, 14.55): [beam((x, y+s*.1, FLOOR-1.55), (x, y+s*1.25, FLOOR-.38), .15) for s in (-1, 1) if y0 < y+s*1.25 < y1]
        for s, x in ((1, 2.85), (-1, 11.55)): [beam((x+s*.1, y, FLOOR-1.75), (x+s*1.2, y, FLOOR-.66), .15) for y in (5.85, 14.55)]
    def railing(pts, h=1.05):
        for a, b in zip(pts, pts[1:]):
            a, b = V(a), V(b); k = max(1, round((b-a).length/1.5)); [beam(p, p+UP*h, .10) for p in (a.lerp(b, i/k) for i in range(k+1))]; [beam(a+UP*z, b+UP*z, .07, .11) for z in ((h, h*.55) if not far() else (h,))]
    railing([(x1-.08, 7.35, FLOOR), (x1-.08, y1-.08, FLOOR), (x0+.08, y1-.08, FLOOR), (x0+.08, y0+.08, FLOOR), (x1-.08, y0+.08, FLOOR), (x1-.08, 6.0, FLOOR)])
    # Sheets of whatever was found, hung along the west and north rails against wind and splashes.
    sheets((x0+.02, y1-.15, FLOOR+.94), (0, 0, -.92), (0, -(y1-y0-.3), 0), .82, 3, .22); sheets((x0+.2, y0-.03, FLOOR+.94), (0, 0, -.92), (3.4, 0, 0), .85, 17, .2); sheets((x0+.2, y1-.02, FLOOR+.94), (0, 0, -.92), (3.5, 0, 0), .86, 12, .25); sheets((8.8, y1-.02, FLOOR+.94), (0, 0, -.92), (2.6, 0, 0), .86, 14, .25)
    # The stair.
    for s in (0, 1): y = 6.12+s*1.1; beam((x1-.02, y, FLOOR-.12), (15.0, y, .22), .09, .30); beam((x1+.05, y, FLOOR+.98), (14.95, y, 1.28), .07, .10); [beam((x1+3.15*q, y, FLOOR-3.5*q), (x1+3.15*q, y, FLOOR-3.5*q+1.05), .09) for q in ((.05, .5, .97) if not far() else (.5,))]
    k = 14 if not far() else 5; [(wood(e.uniform(.8, 1.1)), block(x1+3.15*(i+.6)/k-.14, x1+3.15*(i+.6)/k+.14, 6.14, 7.20, FLOOR-3.5*(i+.6)/k-.03, FLOOR-3.5*(i+.6)/k+.03, WOOD)) for i in range(k)]
    # Trestles and beams.
    for x in (3.4, 11.0):
        [beam((x, C[1]+s*1.55, FLOOR), (x, C[1]+s*.34, BEAM), .26) for s in (-1, 1)]; beam((x, C[1]-1.0, FLOOR+1.75), (x, C[1]+1.0, FLOOR+1.75), .16, .22); s = 1 if x < 7 else -1; beam((x, C[1], FLOOR+1.85), (x+s*1.55, C[1], BEAM), .20)
        if not far(): tint(.5); [box(RUST, (x, C[1]+q*1.52, FLOOR+.10), (.40, .42, .20)) for q in (-1, 1)]; box(RUST, (x, C[1], BEAM-.05), (.36, .95, .08))
    for s in (-1, 1): beam((2.95, C[1]+s*.40, BEAM+.15), (11.45, C[1]+s*.40, BEAM+.15), .24, .34); far() or [(tint(.5), block(x-.07, x+.07, C[1]+s*.40-.15, C[1]+s*.40+.15, BEAM-.04, BEAM+.345, RUST)) for x in (3.4, 5.2, 9.2, 11.0)]
AXLE = BEAM+.86
E0 = FLOOR+.95
def drive_():
    """A lorry's rear axle on end, bolted to the beams; behind it the engine that belongs to it."""
    x, y = C; tint(.6); block(x-.72, x+.72, y-.62, y+.62, BEAM+.32, BEAM+.40, RUST); near() and [box(IRON, (x+a*.6, y+b*.42, BEAM+.43), (.10, .10, .08)) for a in (-1, 0, 1) for b in (-1, 1)]
    with here(x, y): tint(.72, '5b5048'); rev(PAINT, [(BEAM+.02, .16), (BEAM+.02, .24), (BEAM+.40, .24), (AXLE-.42, .17), (AXLE-.30, .34), (AXLE, .47), (AXLE+.30, .34), (AXLE+.42, .17), (AXLE+.72, .15), (AXLE+.72, .24), (AXLE+.80, .24), (AXLE+.80, 0)], 24)
    with spot((x, y-.34, AXLE), '-Y'): tint(.8, '5b5048'); rev(PAINT, [(0, .44), (.06, .44), (.08, .40), (.20, .24), (.22, 0)], 24); bolts(.07, .41, 12, .05)
    d = (ENGINE-PINION).normalized()
    with spot((x, y, AXLE), d): tint(.7, '5b5048'); rev(PAINT, [(.30, .30), (.52, .20), (.66, .20), (.66, .14)], 18)
    e = ENGINE; ez = E0+.70; u, v = 6.72, 7.68; tint(.7); wood(.9); [block(6.45, 7.95, q, q+.24, E0, E0+.30, WOOD) for q in (13.05, 14.2)]; tint(.6); [block(q, q+.10, 12.95, 14.5, E0+.30, E0+.40, RUST) for q in (6.62, 7.68)]
    tint(.62, '4b4a48'); block(u, v, 13.0, 14.3, E0+.40, E0+1.18, PAINT); block(u+.1, v-.1, 13.05, 14.25, E0+1.18, E0+1.42, PAINT); tint(1., '2c5558'); block(u+.2, v-.2, 13.1, 14.2, E0+1.42, E0+1.62, PAINT); tint(.55, '4b4a48'); block(u+.15, v-.15, 13.1, 14.2, E0+.30, E0+.42, PAINT)
    with spot((7.2, 13.02, ENGINE.z), d*-1): tint(.65, '4b4a48'); rev(PAINT, [(-.25, .44), (.02, .42), (.20, .20), (.30, .18), (.30, .11)], 20)
    [beam((i, j, FLOOR), (i, j, E0-.06), .20) for i in (6.5, 7.9) for j in (13.05, 14.4)]; [beam((6.3, j, E0-.16), (8.1, j, E0-.16), .16, .20) for j in (13.05, 14.4)]; [(wood(.9), block(6.3+.30*i, 6.59+.30*i, 12.9, 14.6, E0-.06, E0, WOOD)) for i in range(6)]      # the engine stands on a bench, so that the shaft lies flat enough for its joints
    if far(): return
    [beam((i, 13.1, FLOOR+.1), (i, 14.35, E0-.25), .10) for i in (6.5, 7.9)]
    [(tint(.45), box(IRON, (u-.02, q, E0+1.05), (.14, .16, .22))) for q in (13.25, 13.55, 13.85, 14.1)]; pipe([(u-.12, 13.2, E0+1.05), (u-.12, 14.35, E0+1.05), (u-.12, 14.35, E0+2.6)], .075, '4a3a30', bend=.2, ends=False)
    with spot((7.2, 14.32, E0+.95), 'Y'): tint(.5); rev(IRON, [(0, .20), (.07, .22), (.12, .20), (.12, 0)], 18); tint(.8, 'a59a80'); near() and [box(PAINT, polar(.17, a, .15), (.30, .10, .02), a) for a in (math.tau*k/5 for k in range(5))]
    tint(.75, '2c5558'); near() and [tube(PAINT, [(q, 13.35, E0+1.62), (q, 13.35, E0+1.70)], .06, 10) for q in (7.05, 7.35)]; tint(.6, '7b7d7a'); block(v+.02, v+.36, 13.4, 13.9, E0+.65, E0+1.05, PAINT)
    barrel(8.55, 13.95, '5b5e5e', FLOOR); near() and pipe([(8.55, 13.95, FLOOR+.9), (8.55, 13.95, E0+.95), (7.6, 13.9, E0+.95)], .025, '2c2a28', bend=.1, ends=False)
PINION, ENGINE = V((C[0], C[1]+.62, AXLE-.24)), V((C[0], 12.70, E0+1.55))
def shaft_():
    """The propeller shaft, along local Z from the engine to the axle, with a universal joint at each end."""
    L = (PINION-ENGINE).length; tint(.62); rev(IRON, [(.24, .075), (.24, .085), (L-.24, .085), (L-.24, .075)], 12)
    for z, s in ((.0, 1), (L, -1)):
        tint(.55); rev(IRON, [(z-.05, 0), (z-.05, .17), (z+.05, .17), (z+.05, 0)], 14)
        if far(): continue
        [box(IRON, (0, q*.09, z+s*.13), (.11, .05, .18)) for q in (-1, 1)]; [box(IRON, (q*.09, 0, z+s*.21), (.05, .11, .16)) for q in (-1, 1)]; tint(.75); box(IRON, (0, 0, z+s*.17), (.24, .05, .05)); box(IRON, (0, 0, z+s*.17), (.05, .24, .05))
    tint(.9, 'a59a80'); far() or box(PAINT, (.085, 0, L*.5), (.03, .06, .5))
def stirrer1():
    """Origin: the kettle's middle at the height of its rim. Shaft, four arms with paddles, and on top the wheel hub."""
    top = AXLE+.80-LIP; tint(.72); rev(IRON, [(-.75, .15), (BEAM+.04-LIP, .10)], 14); tint(.62); rev(RUST, [(-.40, .16), (-.40, .30), (-.08, .30), (-.08, .16)], 18); rev(RUST, [(-.08, .20), (.02, .20), (.02, .10)], 18); near() and bolts(-.05, .25, 8, .05)
    for i in range(4):
        a = math.tau*i/4; u = polar(1, a); s = V((-u.y, u.x, 0)); tint(.70); bar(RUST, u*.22+UP*-.22, u*2.42+UP*-.22, .15, .17); far() or bar(RUST, u*.16+UP*.55, u*1.45+UP*-.14, .06)
        for q in ((1.0, 1.65, 2.28) if not far() else (1.7,)):
            tint(.62); bar(RUST, u*q+UP*-.16, u*q+UP*-.75, .09); tint(.55); g.hexa(RUST, [u*(q+a_*.17)+s*(a_*.07+b*.025)+UP*z for z in (-.80, -.30) for a_, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    # The hub: a lorry's rim without its tyre.
    z = top; tint(.6); rev(IRON, [(z, 0), (z, .26), (z+.10, .26), (z+.10, .20), (z+.30, .20), (z+.34, .12), (z+.34, 0)], 18); tint(.55, '5b5048')
    rev(PAINT, [(z+.02, .70), (z+.02, .86), (z+.07, .88), (z+.09, .80), (z+.27, .80), (z+.29, .88), (z+.34, .86), (z+.34, .72), (z+.18, .68), (z+.02, .70)], 36)
    for i in range(6): a = math.tau*i/6; u = polar(1, a); s = V((-u.y, u.x, 0)); tint(.62, '5b5048'); g.hexa(PAINT, [u*r+s*w+UP*q for q in (z+.09, z+.17) for r, w in ((.17, -.10), (.73, -.13), (.73, .13), (.17, .10))])
    tint(.45); near() and bolts(z+.13, .19, 8, .07)
def staves(c, r, z0, z1):
    """An upright tank of weathered staves with iron hoops and a low cone of boards."""
    e = random.Random(12); n = 30 if near() else 18 if not far() else 10; m = 4 if near() else 2 if not far() else 1; zs = [z0+(z1-z0)*i/m for i in range(m+1)]
    with here(*c):
        for i in range(n):
            a0, a1 = math.tau*(i+.02)/n, math.tau*(i+.98)/n; v = e.uniform(.60, 1.05); q = (1.0, .86, .70) if e.random() < .4 else (.84, .82, .80); pts = [polar(r, a, z) for z in zs for a in (a0, a1)]
            faces(WOOD, pts, [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], False, [[k*v*(.62+.38*min(1, (z-z0)/1.2)) for k in q] for z in zs for _ in (0, 1)], [(b*.13+i*.37, z*.4) for z in zs for b in (0, 1)])
        tint(.1); rev(BLACK, [(z0, r-.02), (z1, r-.02), (z1, 0)], n)
        for i, z in enumerate((z0+.22, z0+.85, z0+1.75, z1-.55)): tint(e.uniform(.55, .8)); hoop(z, r, .12, .03, RUST, 40); near() and [tint(.45), box(IRON, polar(r+.05, -1.2+i*.5, z), (.09, .22, .16), -1.2+i*.5)]
        k = 16 if not far() else 8
        for i in range(k): a0, a1 = math.tau*(i+.015)/k, math.tau*(i+.985)/k; wood(e.uniform(.72, 1.08), e); g.hexa(WOOD, [polar(q, a, z) for up in (0, .05) for q, a, z in ((r+.12, a0, z1+up), (r+.12, a1, z1+up), (.16, a1, z1+.62+up), (.16, a0, z1+.62+up))])
        tint(.6); rev(RUST, [(z1+.60, .24), (z1+.70, .24), (z1+.72, 0)], 14)
def feed_stand():
    P = [(x, y) for x in (13.5, 16.75) for y in (9.0, 12.2, 15.4)]
    for i, (x, y) in enumerate(P): brickwork(x-.36, x+.36, y-.36, y+.36, T, 2.12, 20+i); tint(.62); block(x-.42, x+.42, y-.42, y+.42, 2.12, 2.20, CON)
    [beam((x, 8.5, 2.35), (x, 15.9, 2.35), .30, .30) for x in (13.5, 16.75)]; e = random.Random(5); n = 24 if not far() else 6
    for i in range(n): wood(e.uniform(.72, 1.08), e); a = 8.5+7.4*i/n; block(13.0-e.uniform(0, .08), 17.25+e.uniform(0, .08), a+.01, a+7.4/n-.01, 2.50, 2.58, WOOD)
    a, b = (15.1, 10.4), (15.1, 14.0); staves(a, 1.6, 2.58, 5.75); r = 1.55; runs = streaks(r, (3.35, 4.6, 6.15, 6.25), 8, 30)
    with here(*b):
        towers.courses(r, 2.60, 6.25, 3, 'b9b4a6', 9, runs); q = lin('b9b4a6', .95); rev(PAINT, [(6.25, r+.03), (6.45, r*.86), (6.78, .42), (6.80, .36)], 36, [blend(q, STAIN, .5), blend(q, STAIN, .15), blend(q, STAIN, .3), blend(q, STAIN, .5)]); tint(.55); rev(RUST, [(6.76, .40), (6.98, .40), (7.02, .34), (7.02, 0)], 20); near() and bolts(7.03, .3, 8, .05)
        for z in (2.70, 3.42, 4.70, 6.18): tint(.6); hoop(z, r, .13, .05, RUST, 48); near() and bolts(z, r+.06, 22, .055)
        if not far(): tint(.5, 'b9b4a6'); [bar(PAINT, polar(r, a_, 6.29), polar(.42, a_, 6.80), .06, .04) for a_ in (math.tau*k/12 for k in range(12))]
    [gas.patch(b, r, *q) for q in ((-1.2, 3.52, 1.2, 1.08, SCRAP[1]), (-2.2, 4.82, 1.3, 1.2, SCRAP[0]), (-.35, 4.82, 1.1, 1.2, SCRAP[2]), (-1.75, 2.80, .9, .52, SCRAP[6]), (.35, 3.52, 1.2, 1.08, SCRAP[5]), (-2.75, 3.52, 1.1, 1.08, SCRAP[4]))]
    # Both tanks stand lower than the kettle's rim, so a hand pump on the floor lifts what they hold: one line below the floor, a valve at each tank.
    P = '4a3f38'; x = 12.35; run([(13.6, 14.0, 3.05), (x, 14.0, 3.05), (x, 12.6, 3.05), (PUMP1[0], 12.6, 3.05), (*PUMP1, FLOOR+.03)], .11, P, (True, False), bend=.24); run([(13.53, 10.4, 3.05), (11.9, 10.4, 3.05), (11.9, 12.5, 3.05)], .11, P, (True, True), bend=.24); [valve((12.88, y, 3.12), UP, .20, .30) for y in (10.4, 14.0)]
    hand_pump(*PUMP1, FLOOR, 2.7); run([(PUMP1[0]-.16, PUMP1[1], FLOOR+1.12), (10.1, 12.6, FLOOR+1.12), (10.1, 12.6, 5.32), (8.7, 12.6, 5.32), (8.7, 11.75, 5.32), (8.7, 11.75, 4.95)], .10, P, (True, False), bend=.2); far() or beam((9.5, 12.6, FLOOR), (9.5, 12.6, 5.22), .10)
PUMP1 = (10.95, 12.6)
@fitting
def hand_pump(x, y, z0=T, turn=0.):
    """A cast lift pump: foot, barrel, head, and a long handle on a pivot."""
    with here(x, y, z0-T, turn): tint(.6, '3f4244'); rev(PAINT, [(T, .46), (.24, .46), (.26, .24), (.34, .20), (1.35, .20), (1.35, .27), (1.45, .27), (1.50, .12), (1.50, 0)], 22); near() and bolts(.26, .37, 8, .05); tint(.7); tube(IRON, [(0, 0, 1.4), (0, 0, 1.85)], .035, 8); tint(.6); bar(IRON, (-.30, 0, 1.72), (.95, -.10, 2.15), .06); bar(IRON, (-.30, 0, 1.30), (-.30, 0, 1.75), .06, .10); bar(IRON, (-.30, 0, 1.30), (0, 0, 1.30), .06, .10)
BARREL = (2.6, 1.50, 1.15)                             # y, z and radius of the product's barrel: low, so that the mix runs down into it all the way
def product1():
    """The mix runs down by its own weight into the barrel of a tank wagon; a hand pump sends it on."""
    y, z, r = BARREL; top = z+r; old_tank((6.6, y, z), 7.0, r, 'b4ad9c', 'X', [(1.6, .45, .3), (3.5, .3, .35), (3.5, -.35, .35), (5.4, .6, .25), (2.8, -.7, .2)], 4, .95, '6b3f28', feet=(), low=False)
    for x in (8.3, 11.9): brickwork(x-.45, x+.45, y-1.05, y+1.05, T, z-r+.14, 30+round(x)); [brickwork(x-.45, x+.45, a, b, z-r+.14, z-r+.52, 33+round(a)) for a, b in ((y-1.05, y-.62), (y+.62, y+1.05))]; strap(x, y, z, r+.01, w=.26)
    with spot((6.6, y, z), 'X'): [gas.patch((0, 0, 0), r if not far() else r*1.05, UPWARD+q[0], *q[1:]) for q in ((.95, 2.0, 1.4, 1.35, SCRAP[0]), (.30, 2.95, 1.0, .9, SCRAP[2]), (1.15, 3.55, 1.2, .8, SCRAP[1]), (.75, 5.55, 1.3, .85, SCRAP[5]), (-.75, 3.9, 1.5, 1.2, SCRAP[4]), (-.6, 1.9, 1.2, 1.1, SCRAP[6]), (1.35, .85, 1.0, .5, SCRAP[4]))]
    with here(10.55, y): tint(.62); rev(RUST, [(top-.07, .46), (top+.17, .46), (top+.17, .55), (top+.25, .55), (top+.29, .3), (top+.31, 0)], 24); bolts(top+.27, .48, 12, .05); near() and bar(IRON, (-.2, 0, top+.35), (.2, 0, top+.35), .05)
    P = '4a3f38'; pipe([(12.75, y, top-.05), (12.75, y, top+.55), (12.75, y-.35, top+.55), (12.75, y-.35, top+.38)], .05, P, bend=.12, ends=False)      # so that air can get out
    a = math.atan2(-3.3, 1.9); p = at_c(C, 2.70, a, 2.94); run([p, (9.1, p.y-.85, 2.92), (9.1, y, 2.87), (9.1, y, top-.05)], .13, P, bend=.24); valve((9.1, 4.6, 2.95), UP, .22, .34); far() or beam((9.1, 5.1, T), (9.1, 5.1, 2.76), .12)
    pipe([(13.5, y, .80), (14.1, y, .80), (14.1, OUT_Y, LOW), (15.45, OUT_Y, LOW)], .13, P, bend=.22, ends=False); joints([((13.74, y, .80), (1, 0, 0)), ((14.75, OUT_Y, LOW), (1, 0, 0))], .13); hand_pump(15.6, OUT_Y)
    pipe([(15.75, OUT_Y, LOW), (17.4, OUT_Y, LOW)], .13, P, ends=False); joints([((16.15, OUT_Y, LOW), (1, 0, 0))], .13); port(OUT_Y, .15, P, 1, inner=.75); tint(.7); [block(x-.14, x+.14, OUT_Y-.16, OUT_Y+.16, T, LOW-.13, CON) for x in (14.7, 16.9)]
    # Liquid that is brought by pipe runs along the ground to the tanks on the stand; it passes below the product's outlet.
    port(IN_Y, .13, P); y = .55; w = .36; pipe([(.7, IN_Y, LOW), (2.4, IN_Y, LOW), (3.2, y, w), (17.55, y, w), (17.55, 8.0, w), (17.55, 14.0, w), (17.55, 14.0, 5.6), (16.6, 14.0, 5.6)], .11, P, bend=.3, ends=False); pipe([(17.55, 10.4, w), (17.55, 10.4, 5.3), (16.65, 10.4, 5.3)], .11, P, bend=.3, ends=False)
    joints([((x, y, w), (1, 0, 0)) for x in (4.6, 8.4, 12.2, 16.)]+[((17.55, q, w), (0, 1, 0)) for q in (5.4, 9.6)]+[((17.55, q, z_), UP) for q in (10.4, 14.) for z_ in (.78, 3.2)]+[((16.78, 14., 5.6), (1, 0, 0)), ((16.82, 10.4, 5.3), (1, 0, 0))], .11); [valve((17.55, q, 1.5), (0, -1, 0), .16, .28) for q in (10.4, 14.)]
    tint(.7); [block(x-.12, x+.12, y-.14, y+.14, T, w-.09, CON) for x in (3.9, 7.4, 10.8, 14.2)]; [block(17.42, 17.68, q-.12, q+.12, T, w-.09, CON) for q in (6.6, 12.8)]
def bag(p, turn, e):
    """A filled sack in raw jute, tied at one end."""
    if far(): tint(.95, '958a70'); block(p[0]-.33, p[0]+.33, p[1]-.24, p[1]+.24, p[2], p[2]+.2, COAT); return
    with here(*p, turn): tint(e.uniform(.80, 1.08), '958a70'); pts = [(x*k*.38, y*k*.24, z) for z, k in ((0, .85), (.09, 1.), (.17, .95), (.23, .62)) for x, y in ((-1, -1), (0, -1.1), (1, -1), (1.05, 0), (1, 1), (0, 1.1), (-1, 1), (-1.05, 0))]; faces(COAT, pts, [(j*8+i, j*8+(i+1) % 8, (j+1)*8+(i+1) % 8, (j+1)*8+i) for j in range(3) for i in range(8)]+[tuple(24+i for i in range(8))], True); near() and box(HIDE, (.42, 0, .13), (.07, .10, .07))
def finds():
    """What else was recovered: a small water tank with its pipe to the kettle, a stack of coloured sheets, and barrels."""
    x, z = 1.15, 5.62; old_tank((x, 7.5, z), 3.0, .62, '7c919a', 'Y', [(1.2, .4, .3), (2.2, -.3, .3)], 11, .8, '6b3f28', feet=(), low=False)      # above the kettle's rim: the water runs down by itself
    for y in (8.2, 9.8):
        for q in (.52, 1.78): tint(.7); block(q-.24, q+.24, y-.24, y+.24, T, .32, CON); beam((q, y, .3), (q, y, z-.62), .20)
        beam((.36, y, z-.60), (1.94, y, z-.60), .20, .20); [beam((x+k*.50, y-.13, z-.42), (x+k*.50, y+.13, z-.42), .16, .16) for k in (-1, 1)]; strap(x, y, z, .625, 'Y', .13); far() or [beam((.52, y, a), (1.78, y, b), .10) for a, b in ((.8, 2.7), (4.7, 2.9))]
    far() or [beam((q, 8.2, a), (q, 9.8, b), .10) for q in (.52, 1.78) for a, b in ((.8, 2.7), (4.7, 2.9))]
    with spot((x, 7.5, z), 'Y'): [gas.patch((0, 0, 0), .62, *q) for q in ((UPWARD_Y+.75, .75, .7, .55, SCRAP[2]), (UPWARD_Y-.8, 1.25, .8, .8, SCRAP[0]), (UPWARD_Y+.6, 1.75, .7, .6, SCRAP[6]))]
    P = '4a3f38'; run([(x+.50, 9.0, z-.28), (2.75, 9.0, 5.26), (2.75, 8.3, 5.23), (5.5, 8.65, 5.12), (5.5, 8.65, 4.86)], .08, P, (True, False), bend=.16); valve((2.25, 9.0, 5.33), UP, .16, .24); far() or beam((2.80, 9.02, FLOOR), (2.80, 9.02, 5.12), .10)
    run([(1.35, IN_Y, LOW), (1.35, 1.35, LOW), (.24, 1.35, LOW), (.24, 9.0, .36), (.24, 9.0, z+.25), (x-.50, 9.0, z+.25)], .07, P, (False, True), bend=.16); far() or [bar(RUST, (.24, 9.0, q), (.52, 8.25, q), .05) for q in (2.0, 4.2)]
    # Sheets waiting to be used, lying on two baulks.
    e = random.Random(21)
    for q in (4.15, 5.35): beam((12.35, q, T+.09), (14.75, q, T+.09), .16, .18)
    for i in range(6 if not far() else 2): sheets((12.5+e.uniform(-.12, .12), 3.85+e.uniform(-.1, .1), T+.21+.055*i), (0, 1.75, .001), (2.1, 0, 0), 1.05, 60+i, .2)
    [barrel(a, b, h, T) for a, b, h in ((17.1, 4.55, SCRAP[1]), (17.15, 5.25, SCRAP[2]), (16.5, 4.9, SCRAP[0]), (17.05, 5.95, SCRAP[6]), (16.45, 5.6, '5b5e5e'))]
    # The bay under the tank stand, closed towards the east.
    sheets((16.98, 9.36, 2.14), (0, 0, -1.92), (0, 2.5, 0), .83, 31, .25); sheets((16.98, 12.56, 2.14), (0, 0, -1.92), (0, 2.5, 0), .83, 32, .25)
def yard1():
    # The hoist, sacks, barrels, and a low roof over the fuel.
    x, y = 3.3, 4.6; tint(.7); block(x-.4, x+.4, y-.4, y+.4, T, .32, CON); beam((x, y, .3), (x, y, 7.0), .32); q = V((x-.35, y-2.6, 7.05)); beam((x, y+.25, 6.75), q, .22); beam((x, y, 5.2), V((x, y, 6.8)).lerp(q, .62), .17); tint(.5); far() or [box(RUST, (x, y, z), (.38, .38, .12)) for z in (5.1, 6.8)]
    rope = q+V((.02, .12, -.1)); e = 3.0; tint(.8, 'a08a62'); tube(HIDE, [rope, (rope.x, rope.y, e+.35)], .03, 6); tint(.8, 'a08a62'); tube(HIDE, [q.lerp(V((x, y+.25, 6.75)), .06)+UP*.13, (x-.02, y-.2, 6.93), (x+.21, y-.05, 1.55)], .03, 6); tint(.55); far() or tube(IRON, [(rope.x-.12, rope.y, rope.z+.02), (rope.x+.12, rope.y, rope.z+.02)], .13, 14)
    with here(rope.x, rope.y): tint(.6); rev(RUST, [(2.12, 0), (2.12, .33), (2.86, .42), (2.86, .38), (2.45, .34), (2.45, 0)], 24); hoop(2.80, .41, .06, .02, RUST, 24); far() or [bar(IRON, (s*.40, 0, 2.83), (0, 0, e+.38), .035) for s in (-1, 1)]
    with spot((x-.36, y, 1.45), 'X'): wood(.8); rev(WOOD, [(0, .20), (.72, .20)], 14); tint(.5); [rev(RUST, [(z, 0), (z, .27), (z+.04, .27), (z+.04, 0)], 16) for z in (-.02, .70)]; near() and bar(IRON, (0, 0, .74), (.34, 0, .84), .05)
    e = random.Random(4); tint(.9); wood(.9); [block(.45, 2.55, q, q+.18, .27, .33, WOOD) for q in (1.75, 2.25, 2.75, 3.25, 3.75)]; [block(q, q+.13, 1.75, 3.93, T, .27, WOOD) for q in (.5, 1.42, 2.35)]
    [bag((.86+.66*i+e.uniform(-.03, .03), 2.08+.52*j, .33+.23*k), e.uniform(-.12, .12)+(math.pi/2 if k % 2 else 0), e) for k, n in enumerate((4, 4, 3)) for j in range(n) for i in range(3 if k < 2 else 2)]
    [barrel(a, b, h, T) for a, b, h in ((4.55, 1.55, '6a4a38'), (5.25, 1.35, '5f7a78'), (4.95, 2.15, '5b5e5e'))]
    for a in (4.2, 8.0, 11.8): [(tint(.7), block(a-.2, a+.2, b-.2, b+.2, T, .30, CON), beam((a, b, .3), (a, b, z), .19)) for b, z in ((15.4, 2.86), (17.55, 2.28))]; far() or beam((a, 15.4, 1.9), (a, 16.2, 2.62), .11)
    [beam((3.9, b, z), (12.1, b, z), .16, .20) for b, z in ((15.4, 2.92), (17.55, 2.32))]; far() or [beam((a, 15.15, 3.06), (a, 17.8, 2.34), .10, .12) for a in (4.2, 6.1, 8.0, 9.9, 11.8)]; sheets((3.75, 15.05, 3.16), (0, 2.82, -.76), (8.5, 0, 0), .85, 6, .28); far() or sheets((4.1, 17.62, 2.18), (0, 0, -1.9), (7.8, 0, 0), .87, 9, .35)
    L = random.Random(6); k = 0
    for j in range(5 if not far() else 2):
        for i in range(8-(j % 2)):
            a = 15.62+.24*i+.12*(j % 2); wood(L.uniform(.7, 1.1), L); r = L.uniform(.10, .125); u = 4.45+L.uniform(-.08, .08); 
            with spot((u, a, .30+.205*j), 'X'): rev(WOOD, [(0, 0), (0, r), (3.1, r), (3.1, 0)], 8)
    heap(8.35, 11.6, 15.6, 17.35, lambda a, b: .22+1.05*max(0, 1-math.hypot((a-9.95)/1.7, (b-16.5)/1.0)), 90, .13, 7); far() or [bar(IRON, (12.35, 15.5+.35*i, .2), (11.95, 15.5+.35*i, 1.75), .045) for i in (0, 1)]
    if near(): tint(.55); [box(RUST, (12.38, 15.48+.35*i, .28), (.05, .28, .34)) for i in (0, 1)]
def g1():
    gas.ground_([((7.2, 6.2), 3.2, .75), ((7.2, 10.2), 5., .5), ((10, 2.6), 3.8, .5), ((15.6, 3.), 2., .6), ((9.9, 16.4), 2.8, .7), ((15, 12), 3.6, .4), ((2.7, 2.4), 2.4, .45), ((1.8, 16), 2., .5)])
    for draw in (fire_place, open_kettle, floor_, drive_, feed_stand, product1, finds, yard1): yield draw


# ------------------------------------------------------------------ grades 2 and 3: closed kettles
def lid_z(r, z1, rise, q): return z1+rise*math.sqrt(max(0, 1-(q/r)**2))
def kettle_():
    """The main kettle on its legs, with the steam jacket, the hatch, its walkways and the drive."""
    r, z0, z1, legs, ZG, r1 = (3.0, 1.7, 7.0, 6, (6.7,), 4.35) if G == 2 else (3.45, 2.2, 9.6, 8, (6.3, 9.5), 4.75); rise = LANTERN[G][0]-.1-z1; jacket = (3.6, 5.7) if G == 2 else (4.4, 6.1)
    with here(*C):
        tint(.74 if G == 2 else .84); rev(CON, [(T, r+.55), (.50, r+.55), (.56, r+.49), (.56, 0)], 56); m = PAINT; tint(.9, WHITE); q = lin(WHITE)
        rev(m, [(z0, .4), (z0+r*.10, r*.42), (z0+r*.22, r*.70), (z0+r*.36, r*.90), (z0+r*.50, r*.985), (z0+r*.58, r)], 56, [blend(q, STAIN, k) for k in (.35, .2, .12, .06, .03, 0)])
        for a in (math.tau*(k+.5)/legs for k in range(legs)):
            zt = z0+r*(.33 if G == 2 else .34); tint(.8, FRAME); rl = r*.87; tube(m, [polar(rl, a, .56), polar(rl, a, zt+.35)], .20 if G == 2 else .24, 14); far() or (box(m, polar(rl, a, .60), (.66, .66, .08), a), box(m, polar(rl+.10, a, zt+.18), (.10, .62, .62), a)); near() and [box(IRON, polar(rl, a, .67)+polar(.38, a+b), (.08, .08, .07), a) for b in (.785, 2.356, 3.927, 5.498)]
        if G == 2: towers.courses(r, z0+r*.57, z1, 3, WHITE, 7, [])
        else: rev(COAT, [(z0+r*.57, r), (z1, r)], 64, [q, q])
        a, b = jacket; bright([(a-.08, r), (a, r+.17), (b, r+.17), (b+.08, r)], None, .95 if G == 2 else 1.1, 64, 2.05)
        if not far(): tint(.72, STEELP); [rev(ZINC, [(z-.035, r+.16), (z-.035, r+.20), (z+.035, r+.20), (z+.035, r+.16)], 56) for z in ((a+.25, (a+b)/2-.3, (a+b)/2+.35, b-.22) if G == 2 else (a+.2, b-.2))]
        if not far(): tint(.75, FRAME); [rev(m, [(z-.06, r-.01), (z-.06, r+.07), (z+.06, r+.07), (z+.06, r-.01)], 56) for z in ((z1,) if G == 2 else (7.55, z1))]
        if G == 3: gas.wrap(r, 8.0, 9.05, BAND, 3)
        head(r, z1, rise, LANTERN[G][2]*.8, WHITE, 9)
    lantern(C, *LANTERN[G], IRONP if G == 2 else WHITE, TEALP if G == 2 else STEELP)
    a = math.radians(-90 if G == 2 else -112); q = r*.62; z = lid_z(r, z1, rise, q); n = V((math.cos(a)*.42, math.sin(a)*.42, .9)); hatch(at_c(C, q, a, z-.02), n, .55 if G == 2 else .62)
    k = .9; q = lid_z(r, z1, rise, r*.66); far() or (nozzle(tuple(at_c(C, r*.66, k, q)), .14), gauge(tuple(at_c(C, r*.66, k, q+.62)), '-Y', .15), tube(STAINLESS, [at_c(C, r*.66, k, q+.4), at_c(C, r*.66, k, q+.55)], .04, 8)); relief(tuple(at_c(C, r*.60, 3.5, lid_z(r, z1, rise, r*.60))), 3.5)
    [gallery(C, r+.10 if G == 2 else r+.12, r1, z, 48, (LADDER,), r, deck=GRATING) for z in ZG]; pillars(C, r1+.09, ZG, [math.radians(q) for q in ((-67, -103, -146, 146, 118, 66, 24, -9) if G == 2 else (28, -58, -90, -122, -143, 165, 124, 106, 62, 42))]); gas.way_up(C, r1, LADDER, ZG, True, None)
    [lamp(p.x, p.y, ZG[-1], 2.1) for p in (at_c(C, r1-.12, a, 0) for a in (-1.9, .3, 1.75))]
def second_kettle():
    """G3: a smaller kettle in cream with a drive and a walkway of its own; a thick pipe brings it what the first has finished."""
    c = S[3]; r, z0, z1 = 2.0, 1.6, 6.2; foot, h, w = LANTERN1[3]; rise = foot-.1-z1; q = lin(CREAM)
    with here(*c):
        tint(.84); rev(CON, [(T, r+.35), (.44, r+.35), (.50, r+.29), (.50, 0)], 44); rev(COAT, [(z0, .3), (z0+.22, r*.45), (z0+.48, r*.74), (z0+.78, r*.92), (z0+1.1, r)], 48, [blend(q, STAIN, k) for k in (.3, .15, .08, .03, 0)]); rev(COAT, [(z0+1.1, r), (z1, r)], 52, [q, q]); head(r, z1, rise, w*.8, CREAM, 5)
        for a in (math.tau*k/6 for k in range(6)): tint(.8, FRAME); tube(PAINT, [polar(r*.84, a, .5), polar(r*.84, a, z0+.95)], .15, 12); far() or box(PAINT, polar(r*.84, a, .53), (.46, .46, .07), a)
        if not far(): tint(.75, FRAME); [rev(PAINT, [(z-.05, r-.01), (z-.05, r+.06), (z+.05, r+.06), (z+.05, r-.01)], 48) for z in (3.0, 4.5, z1)]; towers.manway(r, math.radians(-70), 3.75, .36)
    relief(tuple(at_c(c, r*.62, 2.4, lid_z(r, z1, rise, r*.62))), 2.4); lantern(c, foot, h, w, IRONP, STEELP); L = math.radians(48); gallery(c, r+.10, 2.80, 5.9, 36, (L,), r, deck=GRATING); pillars(c, 2.80+.08, (5.9,), [math.radians(q) for q in (-75, -30, 26, 95, 150, 205, 230)], .09); gas.way_up(c, 2.80, L, (5.9,), False, None)
    z = 7.78; run([(C[0]+3.42, C[1], z), (c[0], C[1], z), (c[0], c[1]+1.2, z), (c[0], c[1]+1.2, lid_z(r, z1, rise, 1.2)-.05)], .24, bend=.4); nozzle((c[0], c[1]+1.2, lid_z(r, z1, rise, 1.2)), .24, None, .1); far() or prop(12.95, C[1], T, z-.24, .13)
def hopper_(x0, x1, y0, y1, zb, zt, foot, top, land, r):
    """An open hopper of pale powder; a screw pulls it out below, a steep closed one lifts it, and it slides down a chute into the lid."""
    xm, ym = (x0+x1)/2, (y0+y1)/2; k = (x1-x0)/2; zc = zb+(zt-zb)*.46; hue = CREAM if G == 2 else 'b1b2ad'; body = loft(x0, x1, y0, y1, .16 if G == 2 else .34, [(zb, k-.30), (zc, 0), (zt, 0)], COAT, hue, .97, (1.4, 1.2, .4, .12 if G == 2 else .03), seed=8); trim(body, .08, IRONP, COAT, (False, True)); far() or loft(x0-.05, x1+.05, y0-.05, y1+.05, .18 if G == 2 else .36, [(zt-.34, 0), (zt+.02, 0)] if G == 2 else [(zt-.95, 0), (zt-.40, 0)], COAT, IRONP, .9, None)
    far() or loft(x0+.03, x1-.03, y0+.03, y1-.03, .15 if G == 2 else .33, [(zt-.02, 0), (zt+.02, 0)], CON, 'b9b29c', .95, None); k_ = .12 if G == 2 else .22; powder(x0+k_, x1-k_, y0+k_, y1-k_, zt+.045, .42)
    for x in (x0+.14, x1-.14):
        for y in (y0+.14, y1-.14): m = frame(.8); bar(m, (x, y, T), (x, y, zc+.30), .16); far() or box(m, (x, y, zc+.31), (.24, .24, .04)); tint(.72); far() or box(CON, (x, y, .26), (.42, .42, .22))
    far() or [bar(frame(.75), a, b, .13, .16) for z in (zc-.10,) for a, b in (((x0+.14, y0+.14, z), (x1-.14, y0+.14, z)), ((x0+.14, y1-.14, z), (x1-.14, y1-.14, z)), ((x0+.14, y0+.14, z), (x0+.14, y1-.14, z)), ((x1-.14, y0+.14, z), (x1-.14, y1-.14, z)))]      # the ring beam on which the hopper sits
    far() or [bar(frame(.7), a, b, .07) for a, b in (((x0+.14, y0+.14, .6), (x0+.14, y1-.14, zb)), ((x1-.14, y0+.14, zb), (x1-.14, y1-.14, .6)))]
    f, t, l = V(foot), V(top), V(land); a = V((xm, ym, f.z)); d = (f-a).normalized(); tint(.75, IRONP); box(PAINT, (xm, ym, zb-.14), (.56, .56, .40)); far() or box(PAINT, (xm, ym, zb-.02), (.74, .74, .07)); pipe([a-d*.45, f+d*.42], r, STEELP, n=18, ends=False); [cap(tuple(p), tuple(q), r, ZINC) for p, q in ((a-d*.45, -d), (f+d*.42, d))]
    with spot(a-d*.55, -d): tint(1., TEALP); rev(PAINT, [(0, 0), (0, .20), (.62, .20), (.68, .14), (.68, 0)], 16)
    u = (t-f).normalized(); end = t+u*.35; far() or [bar(frame(.75), (f.x+o*(l.y-t.y)/9, f.y-o*(l.x-t.x)/9, z), V((f.x+o*(l.y-t.y)/9, f.y-o*(l.x-t.x)/9, z))+V((l.x-t.x, l.y-t.y, 0)).normalized()*w_, .10) for z, w_ in (((6.62, 1.1) if G == 2 else (5.82, .9)),) for o in (-.5, .5)]; pipe([f, end], r, STEELP, n=20, ends=False); q = (t-f).length; joints([(f+u*(q*k), u) for k in (.12, .42, .70, .93)], r, STEELP); gleam(f+u*(q*.45), f+u*(q*.68), r)
    with spot(end, u): tint(.8, STEELP); rev(ZINC, [(-.02, 0), (-.02, r*1.35), (.08, r*1.35), (.08, 0)], 20); tint(1., TEALP); rev(PAINT, [(.08, .20), (.62, .20), (.66, .24), (.74, .22), (.74, 0)], 18); near() and [box(PAINT, polar(.21, b, .35), (.04, .03, .44), b) for b in (math.tau*i/10 for i in range(10))]
    w = V((l.x-t.x, l.y-t.y, 0)).normalized(); knee = V((l.x, l.y, l.z))+UP*.62-w*.10; pipe([t-u*.1, knee, l], r*.86, STEELP, n=18, bend=.35, ends=False); joints([(t.lerp(knee, .5), (knee-t).normalized())], r*.86, STEELP); nozzle(tuple(l), r*.92, None, .12)
def g2_front():
    Y_ = OUT_Y; exchanger((7.0, Y_, 4.5), 6.4, .74); drum_((7.2, Y_, 2.3), 6.0, 1.1, CREAM, seed=4); m = frame(.8)
    for x in (8.4, 12.0): block(x-.14, x+.14, 2.3, 3.7, 3.25, 3.44, m); [block(x-.10, x+.10, y-.10, y+.10, 3.4, 4.05, m) for y in (2.45, 3.55)]
    run([(9.6, Y_, 3.83), (9.6, Y_, 3.33)], .16); far() or gauge((9.9, 1.88, 2.4), '-Y', .16)
    # Vapour: from the lid over the walkway and down into the condenser's end.
    p = V((8.75, 8.75, 0)); z = lid_z(3.0, 7.0, 1.35, (p-V((*C, 0))).length); nozzle((p.x, p.y, z), .30, None, .22); run([(p.x, p.y, z+.05), (p.x, p.y, 9.35), (p.x, Y_, 9.35), (p.x, Y_, 5.2)], .30, bend=.75)
    far() or (prop(p.x, 6.32, 6.7, 9.05, .11), box(frame(.7), (p.x, 6.32, 9.05), (.5, .5, .06)))
    # The finished liquid leaves the drum, or the foot of the kettle, by the pump at the front.
    out_below(1.7, [(12.1, C[1], .84), (12.1, 4.45, .84), (13.75, 4.45, .84), (13.75, 3.15, .84)]); inline_pump((12.1, 7.4, .84), (0, 1, 0)); far() or [prop(12.1, q, T, .63, .10) for q in (9.6, 5.2)]
    run([(12.45, Y_, 1.26), (12.45, Y_, .84), (14.35, Y_, .84)], .17, bend=.2, ends=(False, True)); far() or joints([((12.45, Y_, 1.13), UP)], .17); feed_pump(15.45, OUT_Y, .85); x = 15.45-.95*.85; run([(x, OUT_Y, 1.30), (x, OUT_Y, 2.15), (17.35, OUT_Y, 2.15), (17.35, OUT_Y, LOW), (17.6, OUT_Y, LOW)], .15, bend=.24, ends=(True, False)); valve((16.2, OUT_Y, 2.2), UP, .24, .40); port(OUT_Y, .16, PIPEH, 1, inner=.5); far() or gauge((15.0, OUT_Y-.2, 2.35), '-Y', .13)
def feed_in(x, top):
    """Liquid in at the south-west corner, through a pump, under the kettle and up into its foot."""
    port(IN_Y, .17, PIPEH, inner=.6); pipe([(.6, IN_Y, LOW), (1.24, IN_Y, LOW)], .17, PIPEH, ends=False); valve((.80, IN_Y, LOW), UP, .24, .38); feed_pump(2.35, IN_Y, .8, TEALP if G == 2 else IRONP, z=-.134); q = 2.35-.95*.8; far() or joints([((1.10, IN_Y, LOW), (1, 0, 0))], .17); n = 9.0 if G == 2 else 8.6
    if G == 2: P = [(q, IN_Y, 1.1), (q, IN_Y, 1.95), (x, IN_Y, 1.95), (x, n, 1.95), (x, n, top)]
    else: run([(q, IN_Y, 1.1), (q, IN_Y, 1.95), (3.38, IN_Y, 1.95), (3.38, IN_Y, .833), (3.78, IN_Y, .833)], .15, bend=.22, ends=(True, False)); feed_pump(4.95, IN_Y, .85, IRONP); q = 4.95-.95*.85; P = [(q, IN_Y, 1.3), (q, IN_Y, 1.95), (x, IN_Y, 1.95), (x, n, 1.95), (x, n, top)]
    run(P, .15, bend=.35); joints([((x, y, 1.95), (0, 1, 0)) for y in (2.4, 5.4)], .15); far() or [prop(x, y, T, 1.80, .10) for y in (1.9, 5.9)]; valve((x, 4.6, 2.0), UP, .24, .38); far() or gauge((q+.5, IN_Y-.18, 2.13), '-Y', .13)
def steam_in(z, r_):
    """Steam from a Heat Source, in thick insulation, to the jacket."""
    x = C[0]-r_; y = C[1]; port(HOT_Y, .22, PIPEH, z=1.05); run([(.7, HOT_Y, 1.05), (2.35, HOT_Y, 1.05), (2.35, y, 1.05), (2.35, y, z), (x+.12, y, z)], .24, 'a9aaa5' if G < 4 else STEELP, (False, True), bend=.5); joints([((.85, HOT_Y, 1.05), (1, 0, 0)), ((2.35, y, 2.35), UP), ((2.35, y, z-.75), UP)], .24, STEELP); valve((1.35, HOT_Y, 1.12), UP, .28, .52); far() or prop(2.35, HOT_Y+.45, T, 1.0, .16)
def column(c, r, h, hue, decks, a, band=None):
    """The slim column in the north-west: light vapour climbs it and turns liquid on the way."""
    with here(*c):
        tint(.76); rev(CON, [(T, r+.5), (.42, r+.5), (.42, 0)], 32); tint(.75, STEELP); rev(ZINC, [(.42, r+.32), (.52, r+.32), (.52, r+.16), (1.3, r)], 36); near() and bolts(.55, r+.24, 16, .07); bright([(1.2, r), (h-r*.62, r)]+[(h-r*.62+r*.62*math.sin(t*math.pi/12), max(.24, r*math.cos(t*math.pi/12))) for t in range(1, 7)], None, .95 if G == 2 else 1.1, 40, 2.05)
        if not far(): tint(.75, STEELP); [rev(ZINC, [(z-.06, r-.01), (z-.06, r+.07), (z+.06, r+.07), (z+.06, r-.01)], 36) for z in (h*.30, h*.55, h-r*.62)]; [towers.manway(r, math.radians(-60), z+1.0, .34) for z in decks]
        if band: gas.wrap(r, *band, BAND, 4)
    [gallery(c, r+.08, r+.95, z, 28, (a,), r, deck=GRATING) for z in decks]; gas.way_up(c, r+.95, a, decks, True, r)
def g2():
    gas.ground_([((7.2, 9), 5., .5), ((10, 2.6), 3.5, .4), ((15.4, 3), 2., .5), ((3, 2), 2.4, .4), ((15.3, 12), 3.4, .3)])
    yield kettle_; yield g2_front
    yield lambda: hopper_(2.0, 4.6, 1.75, 4.35, 2.2, 5.2, (3.3, 6.3, 1.62), (3.3, 6.3, 10.7), tuple(at_c(C, 1.95, math.radians(-135), lid_z(3., 7., 1.35, 1.95))), .27)
    yield lambda: feed_in(5.9, 2.35)
    yield lambda: steam_in(5.3, 3.15)
    def tanks():
        a, b = (15.3, 14.6), (15.3, C[1]); standing(a, 1.9, 8.3, CREAM, 3, math.radians(-38), hoops=(2.6, 5.1)); standing(b, 1.6, 7.0, STEELP, 5, math.radians(-50), hoops=(2.4, 4.6))
        x = 12.55      # one feeds in from the north, the other from the east, each straight at the kettle's middle
        for c, q, tail in ((a, 1.9, [(C[0], a[1], 6.18), (C[0], C[1]+2.96, 6.18)]), (b, 1.6, [(C[0]+2.96, C[1], 6.18)])): run([(c[0]-q+.03, c[1], 1.25), (x, c[1], 1.25), (x, c[1], 6.18), *tail], .15, bend=.36); inline_pump((12.98, c[1], 1.25), (1, 0, 0), .72); valve((x, c[1], 3.3), (-1, 0, 0), .2, .34); joints([((x, c[1], z), UP) for z in (2.3, 4.6)], .15); far() or prop(x, c[1], T, 1.05, .12)
        e = at_c(C, 4.44, math.radians(66), 6.02); far() or bar(frame(.75), e, (e.x, a[1]+.1, 6.0), .10)
    yield tanks
    def filters():
        """Two filter pots between the product pump and the stainless tank; one is cleaned while the other works."""
        y = 6.0; tint(.72); block(13.0, 17.3, 5.25, 6.75, T, .32, CON); header = 1.2
        for x in (13.9, 15.6):
            with here(x, y): tint(.8, FRAME); [tube(METAL, [polar(.40, a, .32), polar(.40, a, 1.0)], .05, 8) for a in (.785, 2.356, 3.927, 5.498)]; bright([(.85, .20), (1.0, .48), (2.35, .48)], None, .95, 32, 2.05); tint(.75, STEELP); [rev(ZINC, [(a, .3), (a, .62), (b, .62), (b, .2)], 28) for a, b in ((2.35, 2.45), (2.48, 2.58))]; rev(ZINC, [(2.58, .5), (2.72, .3), (2.76, 0)], 24); near() and bolts(2.60, .55, 12, .06)
            far() or gauge((x, y-.5, 1.9), '-Y', .12); pipe([(x+.46, y, 1.2), (x+.85, y, 1.2), (x+.85, y-.68, 1.2)], .10, PIPEH, bend=.15, ends=False); joints([((x+.85, y-.42, 1.2), (0, 1, 0))], .10); pipe([(x+.46, y, 2.05), (x+.85, y, 2.05), (x+.85, y+.62, 2.05)], .10, PIPEH, bend=.18, ends=False); valve((x+.85, y+.30, 2.1), UP, .16, .28)
        pipe([(14.65, y-.68, header), (16.95, y-.68, header), (16.95, 4.2, header), (16.95, OUT_Y, header), (16.95, OUT_Y, 2.05)], .12, PIPEH, bend=.24, ends=False); joints([((16.95, 4.9, header), (0, 1, 0))], .12); pipe([(14.75, y+.62, 2.05), (16.45, y+.62, 2.05)], .12, PIPEH, bend=.24, ends=False); run([(15.3, y+.62, 2.05), (15.3, C[1]-1.56, 2.05)], .12, ends=(False, True))
    yield filters
    def back():
        c = (3.0, 15.9); column(c, .85, 11.0, STEELP, (7.6,), math.radians(-62)); x, y = 5.4, 11.6; z = lid_z(3., 7., 1.35, math.hypot(x-C[0], y-C[1])); nozzle((x, y, z), .21, None, .2)
        # Vapour climbs out of the lid, passes over the rail and enters the column from the side; the small cooler at the head sends part of it back.
        run([(x, y, z+.05), (x, y, 9.3), (x, c[1], 9.3), (x, c[1], 4.4), (c[0]+.77, c[1], 4.4)], .21, bend=.45); top_condenser(c, .85, math.pi, 10.8, 8.95, 10.95, 8.55)
        run([(c[0], c[1]-.77, 1.95), (c[0], 8.4, 1.95), (5.77, 8.4, 1.95)], .13, bend=.3); inline_pump((c[0], 13.1, 1.95), (0, 1, 0), .72); far() or prop(4.6, 8.4, T, 1.82, .10)      # what gathers at its foot goes back into the kettle with the feed
        rack_(.55, 1.75, (5.6, 7.8, 11.4, 14.6), 3.6, ((.70, .15, 'b1b2ad', 4.9, 14.95), (1.15, .13, STEELP, 4.9, 14.95), (1.58, .14, TEALP, 4.9, 14.95)))
        for x, r_, hue in ((.70, .15, 'b1b2ad'), (1.15, .13, STEELP), (1.58, .14, TEALP)): z = 3.69+r_; pipe([(x, 14.9, z), (x, 15.4, z), (x, 15.4, .3)], r_, hue, bend=.3, ends=False); into_ground(x, 15.4, r_, hue)
        for x, r_, hue in ((.70, .15, 'b1b2ad'), (1.15, .13, STEELP)): z = 3.69+r_; pipe([(x, 4.95, z), (x, 4.45, z), (x, 4.45, .3)], r_, hue, bend=.3, ends=False); into_ground(x, 4.45, r_, hue); valve((x, 4.45, 1.3+.35*(x > 1)), (0, -1, 0), .2, .32)
        pipe([(1.58, 4.95, 3.83), (1.58, 4.75, 3.83), (1.58, 4.75, 5.75), (6.2, 4.75, 5.75), (6.2, 3.0, 5.75), (6.2, 3.0, 4.5), (7.05, 3.0, 4.5)], .14, TEALP, bend=.3, ends=False); joints([((6.8, 3.0, 4.5), (1, 0, 0)), ((3.0, 4.75, 5.75), (1, 0, 0)), ((5.2, 4.75, 5.75), (1, 0, 0))], .14, TEALP); pipe([(13.35, 3.0, 4.5), (14.6, 3.0, 4.5), (14.6, 4.62, 4.5), (14.6, 4.62, .3)], .14, TEALP, bend=.3, ends=False); joints([((13.62, 3.0, 4.5), (1, 0, 0))], .14, TEALP); into_ground(14.6, 4.62, .14, TEALP)
        with here(18., 33.95, 0, math.pi): cabinets(6.3, 11.7, 16.45, 17.5, 2.35, 4, 'a4a6a2')
        cond_drum(6.4, 14.95, 3.4, math.radians(90))
    yield back


# ------------------------------------------------------------------ grade 3: hydrogen under pressure
def pressure_tower():
    """A thick-walled forged vessel in a square steel frame with crossed braces and three platforms."""
    r = 1.35; w = 2.1; P = 2.72; levels = (5.4, 9.8, 14.0)
    with here(*H):
        tint(.84); block(-2.6, 2.6, -2.6, 2.6, T, .34, CON); tint(.8, STEELP); rev(ZINC, [(.34, r+.42), (.46, r+.42), (1.15, r*.9), (2.2, r*.9)], 44); near() and bolts(.48, r+.3, 20, .09); bright([(2.2, r*.9), (2.6, r), (13.55, r)], None, 1.1, 56, 2.05); bright([(14.8, r), (15.1, r)]+[(15.1+.72*math.sin(t*math.pi/12), max(.75, r*math.cos(t*math.pi/12))) for t in range(1, 7)], None, 1.1, 56, 2.05); gas.wrap(r, 13.5, 14.85, BAND, 5)
        for z in (3.9, 6.6, 8.6, 11.0, 12.7): bright([(z-.17, r), (z-.17, r+.11), (z+.17, r+.11), (z+.17, r)], None, 1.2, 48, 2.05)
        z = 15.7; tint(.8, STEELP); [rev(ZINC, [(a, .70), (a, 1.08), (b, 1.08), (b, .3)], 36) for a, b in ((z, z+.42), (z+.47, z+.86))]
        for a in (math.tau*k/12 for k in range(12)) if not far() else (): tint(.42); tube(IRON, [polar(.90, a, z+.38), polar(.90, a, z+1.12)], .065, 8); near() and tube(IRON, [polar(.90, a, z+.86), polar(.90, a, z+.98)], .115, 6)
        m = frame(.85)
        for a, b in SQUARE: bar(m, (a*w, b*w, .34), (a*w, b*w, levels[-1]+.02), .28); far() or box(m, (a*w, b*w, .38), (.6, .6, .08)); near() and [box(IRON, (a*w+c*.22, b*w+d*.22, .45), (.08, .08, .08)) for c, d in SQUARE]
        for lo, z in zip((.5,)+levels, levels):
            [bar(m, (-w, b*w, z-.25), (w, b*w, z-.25), .18, .28) for b in (-1, 1)]; [bar(m, (a*w, -w, z-.25), (a*w, w, z-.25), .18, .28) for a in (-1, 1)]; lo_ = lo+.25
            if not far(): frame(.72); [bar(m, (w, -w*s, lo_), (w, w*s, z-.45), .10) for s in (-1, 1)]; [bar(m, (-w*s, w, lo_), (w*s, w, z-.45), .10) for s in (-1, 1)]; [box(m, p, (.06, .5, .5) if k else (.5, .06, .5)) for k, p in ((1, (w, 0, (lo_+z-.45)/2)), (0, (0, w, (lo_+z-.45)/2)))]
            i = r+.16; tint(.55, FRAME); [block(*q, z-.08, z, PAINT) for q in ((-P, P, -P, -i), (-P, P, i, P), (-P, -i, -i, i), (i, P, -i, i))]; frame(.7); [bar(m, a, b, .06, .18) for a, b in (((-P, -P, z-.09), (P, -P, z-.09)), ((P, -P, z-.09), (P, P, z-.09)), ((P, P, z-.09), (-P, P, z-.09)), ((-P, P, z-.09), (-P, -P, z-.09)))]
            e = P-.05; ref.fence([(.05, -e, z), (-e, -e, z), (-e, e, z), (e, e, z), (e, -e, z), (.95, -e, z)]); [towers.manway(r, math.radians(-90), z+1.3, .38)] if z < 12 and not far() else None
        for i, z in enumerate(((T,)+levels)[:-1]): climb(.5, -P-.02, z, levels[i], 'S', i > 0)
        [lamp(a, b, levels[-1], 1.9) for a, b in ((-2.5, -2.5), (2.5, 2.5))]
    # Round and round: liquid and gas leave at the top, run down outside and are pumped back into the foot. The main kettle feeds this ring from below.
    x, y = 11.9, H[1]; run([(*H, 16.45), (*H, 17.95), (x, y, 17.95), (x, y, 1.6), (H[0]-1.17, y, 1.6)], .24, bend=.62); inline_pump((12.82, y, 1.6), (1, 0, 0), .95, TEALP); out_below(2.2, [(x, C[1], 1.6), (x, y-.2, 1.6)]); inline_pump((x, 11.3, 1.6), (0, 1, 0), .8, TEALP); joints([((x, y, z), UP) for z in (4.6, 8.4, 12.2, 15.9)], .24); far() or [bar(frame(.7), (x, y+s*.27, z), (12.75, y+s*.27, z), .08) for z in (5.2, 9.6, 13.8) for s in (-1, 1)]
def g3_front():
    drum_((6.6, 2.4, 2.2), 5.8, 1.1, CREAM, seed=4); [exchanger((6.5, 2.4, z), 6.6, .70) for z in (4.32, 6.05)]; m = frame(.85)
    for x in (7.5, 11.5):
        [(bar(m, (x, y, T), (x, y, 7.05), .24), far() or box(m, (x, y, T+.04), (.5, .5, .08))) for y in (.95, 3.85)]; [bar(m, (x, .95, z), (x, 3.85, z), .20, .24) for z in (3.48, 5.21, 6.95)]
        far() or [block(x-.12, x+.12, 2.4+s*.45-.1, 2.4+s*.45+.1, z, z+.24, m) for z in (3.58, 5.31) for s in (-1, 1)]
    [bar(m, (7.5, y, 6.95), (11.5, y, 6.95), .16, .22) for y in (.95, 3.85)]
    run([(8.2, 2.4, 3.65), (8.2, 2.4, 3.24)], .18)      # the lower cooler turns the kettles' vapour to liquid, straight into the drum
    run([(8.2, 1.74, 6.05), (8.2, .70, 6.05), (8.2, .70, 2.2), (8.2, 1.34, 2.2)], .13, bend=.24); valve((8.2, .70, 4.1), (0, -1, 0), .22, .36)      # the upper one cools what comes from the pressure vessel; the valve lets its pressure down
    far() or [gauge((9.6, 1.66, z), '-Y', .15) for z in (4.5, 6.2)]
    x = 12.4; z = 8.72; run([(x, 2.4, 6.72), (x, 2.4, z), (x, H[1], z), (H[0]-1.30, H[1], z)], .26, bend=.65); joints([((x, y, z), (0, 1, 0)) for y in (6.6, 9.2, 12.6)], .26); gleam((x, 6.8, z), (x, 9.0, z), .26); far() or prop(x, 12.0, T, z-.28, .16)
    p = V((9.5, 9.1, 0)); q = lid_z(3.45, 9.6, 1.55, (p-V((*C, 0))).length); nozzle((p.x, p.y, q), .24, None, .2); run([(p.x, p.y, q+.05), (p.x, p.y, 12.15), (9.5, 3.52, 12.15), (9.5, 3.52, 4.32), (9.5, 3.04, 4.32)], .22, bend=.3)
    run([(11.8, 2.4, 1.16), (11.8, 2.4, LOW), (12.85, 2.4, LOW), (12.85, OUT_Y, LOW), (17.4, OUT_Y, LOW)], .18, bend=.25, ends=(False, False)); far() or joints([((11.8, 2.4, 1.02), UP)], .18); valve((14.1, OUT_Y, LOW), UP, .22, .36); inline_pump((17.0, OUT_Y, LOW), (1, 0, 0), .72, TEALP); run([(*S[3], 1.72), (*S[3], LOW), (S[3][0], OUT_Y+.1, LOW)], .14, bend=.3); valve((S[3][0], 5.9, LOW), UP, .2, .34); port(OUT_Y, .19, PIPEH, 1); [foot(q, OUT_Y, LOW-.18, .32) for q in (13.4, 16.2)]
def compressor():
    """Two upright cylinders on a crankcase, driven by a big motor in line with it; hydrogen comes in at the west edge and leaves for the rack."""
    tint(.80); block(.55, 5.05, 2.35, 5.0, T, .55, CON); m = STAINLESS; x0, x1 = .95, 3.0; y = 3.68; body = loft(x0, x1, 2.85, 4.5, .20, [(.55, 0), (1.55, 0), (2.0, .16)], COAT, '8f9698', .95, (1.0, .7, .3, .03), seed=3); trim(body, .05, IRONP, COAT, (True, True))
    for x in (1.5, 2.45):
        with here(x, y):
            tint(.62, 'b0b5b7'); rev(m, [(1.98, .44), (2.10, .44), (2.10, .33), (2.25, .33), (2.25, .42), (3.15, .42), (3.15, .50), (3.30, .50), (3.34, .36), (3.36, 0)], 26); far() or [rev(m, [(z, .41), (z, .47), (z+.05, .47), (z+.05, .41)], 26) for z in (2.38, 2.54, 2.70, 2.86, 3.0)]; bolts(3.33, .43, 10, .06)
    with spot((3.0, y, 1.42), 'X'):
        tint(.7, IRONP); rev(PAINT, [(0, .34), (.35, .34), (.35, .2)], 20); tint(1., TEALP); rev(PAINT, [(.30, 0), (.30, .55), (.40, .62), (.52, .62), (.52, .56), (1.60, .56), (1.60, .62), (1.75, .60), (1.86, .35), (1.86, 0)], 30); near() and [box(PAINT, polar(.585, a, 1.06), (.07, .035, 1.05), a) for a in (math.tau*i/22 for i in range(22))]
    tint(.65, IRONP); block(3.4, 4.7, y-.45, y+.45, .55, .86, PAINT); tint(.9, TEALP); far() or block(3.75, 4.35, y-.25, y+.25, 1.95, 2.25, PAINT)
    port(GAS_Y, .16, PIPEH, z=PORT, inner=.45); pipe([(.45, GAS_Y, PORT), (.45, GAS_Y+.0, PORT), (.45, GAS_Y, 1.2), (.45, y, 1.2), (.45, y, 2.75), (1.1, y, 2.75)], .13, PIPEH, bend=.22, ends=False); joints([((.93, y, 2.75), (1, 0, 0))], .13); run([(1.9, y, 2.75), (2.05, y, 2.75)], .12, PIPEH, (False, False))
    x = 1.52; run([(2.45, y, 3.34), (2.45, y, 4.12), (x, y, 4.12), (x, 5.4, 4.12)], .13, bend=.28, ends=(True, False)); valve((x, 4.75, 4.12), UP, .2, .32)
    y = 17.55; pipe([(x, 5.3, 4.12), (x, y, 4.12), (H[0], y, 4.12), (H[0], H[1]+1.28, 4.12)], .13, PIPEH, bend=.32, ends=False); joints([((q, y, 4.12), (1, 0, 0)) for q in (5.2, 8.6, 12.0)]+[((H[0], 16.35, 4.12), (0, 1, 0))], .13); far() or [prop(q, y, T, 3.99, .10) for q in (4.9, 8.9, 12.2)]; valve((H[0], 17.0, 4.16), UP, .2, .34)
    with here(3.95, 6.3): bright([(.5, .42), (2.6, .42)], None, 1.05, 28); tint(.8, STEELP); rev(m, [(2.6, .42), (2.75, .34), (2.85, .12), (2.85, 0)], 24); rev(m, [(T, .5), (.3, .5), (.3, .36), (.5, .42)], 24)      # a small buffer bottle
    run([(3.95, 6.3, 2.8), (3.95, 6.3, 3.6), (x, 6.3, 3.6), (x, 6.3, 4.0)], .09, bend=.2, ends=(False, False))
def g3():
    gas.ground_([((7.2, 9), 5.5, .4), ((9.6, 2.4), 3.5, .4), ((3, 3), 3., .5), ((15, 8.2), 3., .3), ((15.8, 2.1), 2., .4)])
    yield kettle_; yield second_kettle; yield pressure_tower; yield g3_front; yield compressor
    yield lambda: hopper_(13.5, 16.5, .5, 3.5, 2.3, 5.9, (15.0, 4.6, 1.62), (15.0, 4.6, 8.9), tuple(at_c(S[3], 1.2, -math.pi/2, lid_z(2., 6.2, .85, 1.2))), .28)
    yield lambda: feed_in(5.4, 3.2)
    yield lambda: steam_in(5.72, 3.6)
    def back():
        c = (3.0, 15.7); vapour_out(c, 1.05, 14.6, 17.42); column(c, 1.05, 15.4, STEELP, (6.6, 12.35), math.radians(-60), (13.62, 14.7)); x, y = 5.4, 11.9; z = lid_z(3.45, 9.6, 1.55, math.hypot(x-C[0], y-C[1])); nozzle((x, y, z), .22, None, .12)
        run([(x, y, z), (x, y, 11.3), (x, c[1], 11.3), (c[0]+.97, c[1], 11.3)], .22, bend=.32); top_condenser(c, 1.05, math.pi, 15.2, 13.75, 15.75, 13.4, gap=.53)
        run([(c[0], c[1]-.97, 1.95), (c[0], 7.95, 1.95), (5.27, 7.95, 1.95)], .14, bend=.3); inline_pump((c[0], 12.7, 1.95), (0, 1, 0), .72, TEALP); far() or prop(4.4, 7.95, T, 1.81, .10)
        rack_(.5, 1.68, (5.9, 7.9, 11.4, 14.4), 3.9, ((.62, .15, 'b1b2ad', 5.55, 14.9), (1.08, .14, TEALP, 5.55, 14.9)))
        for x, r_, hue in ((.62, .15, 'b1b2ad'), (1.08, .14, TEALP)): z = 3.99+r_; [pipe([(x, a, z), (x, b, z), (x, b, .3)], r_, hue, bend=.26, ends=False) or into_ground(x, b, r_, hue) for a, b in ((14.85, 15.15), (5.6, 5.38))]
        with here(17.3, 33.35, 0, math.pi): cabinets(6.3, 11.0, 16.15, 17.2, 2.5, 4, 'b1b2ad')
        cond_drum(6.0, 14.75, 3.0, math.radians(90))
    yield back


# ------------------------------------------------------------------ grade 4: cased, glazed and driverless
def soft(x0, x1, y0, y1, cut, levels, m, hue, v=1., skin=None, c=.2, skip=(), seed=1):
    """reformer_builder.loft with its edges taken off: every upright corner and every fold of the profile becomes a narrow bevel, `c` metres wide. Returns its lowest and highest outline."""
    if far(): rows = loft(x0, x1, y0, y1, cut, levels, m, hue, v, None, skip, seed); return rows[0], rows[-1]
    def ring(z, q):
        a, b, e, f = x0+q, x1-q, y0+q, y1-q; k = max(.05, cut-q*.35); P = [V(p) for p in ((a+k, e, z), (b-k, e, z), (b, e+k, z), (b, f-k, z), (b-k, f, z), (a+k, f, z), (a, f-k, z), (a, e+k, z))]; out = []
        for i, p in enumerate(P):
            u, w = P[i-1]-p, P[(i+1) % 8]-p; s = p+u.normalized()*min(c, u.length*.3); t = p+w.normalized()*min(c, w.length*.3); out.append((s, (s+t)/2+(p-(s+t)/2)*.45, t))
        return out
    prof = [V((q, z)) for z, q in levels]; line = [(prof[0], None)]
    for a, p, b in zip(prof, prof[1:], prof[2:]):
        u, w = a-p, b-p
        if u.length < .02 or w.length < .02 or u.angle(w) > 3.10: line.append((p, None)); continue
        s, t = p+u.normalized()*min(c, u.length*.3), p+w.normalized()*min(c, w.length*.3); line += [(s, None), ((s+t)/2+(p-(s+t)/2)*.45, 'fold'), (t, 'fold')]
    if 'top' in skip or len(prof) < 3: line.append((prof[-1], None))
    else: u = (prof[-2]-prof[-1]).normalized(); k = min(c, (prof[-2]-prof[-1]).length*.3); s, t = prof[-1]+u*k, prof[-1]+V((k, 0)); line += [(s, None), ((s+t)/2+(prof[-1]-(s+t)/2)*.45, 'fold'), (t, 'fold')]
    e = random.Random(seed); mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2)); base = lin(hue, v); z0, z1 = levels[0][0], levels[-1][0]; tall = lambda z: .93+.09*(z-z0)/max(.1, z1-z0)
    def put(q, k=1., mat=None):
        k = list(k) if isinstance(k, (list, tuple)) else [k]*len(q)
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q, V((0, 0, 0)))/len(q)-mid) < 0: q, k = q[::-1], k[::-1]
        t = ref.mirror(q, mid, z0, z1) if m == STAINLESS else [tall(p.z) for p in q]; faces(mat or m, q, [tuple(range(len(q)))], False, [[min(1., x*w*t_) for x in base] for t_, w in zip(t, k)])
    rings = [ring(p.y, p.x) for p, _ in line]
    for n, ((_, _), (_, kind)) in enumerate(zip(line, line[1:])):
        lo, hi = rings[n], rings[n+1]
        for i in range(8):
            j = (i+1) % 8; q = [lo[i][2], hi[i][2], hi[j][0], lo[j][0]]
            if (0, i) not in skip: put(q) if kind or not skin or (q[1]-q[0]).length < .3 else ref.fab.plates(q, mid, put, skin, e)
            for a, b in ((0, 1), (1, 2)): put([lo[i][a], hi[i][a], hi[i][b], lo[i][b]], 1.05)      # the corner itself
    flat = lambda R: [p for t in R for p in t]
    'top' in skip or put(flat(rings[-1]), 1.02); 'foot' in skip or put(flat(rings[0]), .5); return flat(rings[0]), flat(rings[-1])
def seam(line, w=.05, hue='9ba1a3'):
    """A narrow strip where two materials meet."""
    if not far(): tint(.80, hue); [bar(STAINLESS, a, b, w) for a, b in zip(line, line[1:]+line[:1]) if (b-a).length > .004]
def octo(w, levels, m, hue, v=1., skin=None, **k): return soft(-w, w, -w, w, w*(2-math.sqrt(2)), levels, m, hue, v, skin, **k)
def junction(p, out, seed=0, drop=1.3):
    """A small grey box on a panel with its conduit running down."""
    if not near(): return
    with spot(p, out): 
        u = 1 if abs(V(out).normalized().z) < .9 else 0; tint(.95, 'a6abac'); box(COAT, (0, 0, .11), (.36, .48, .20)); tint(1., '4fa09a' if seed % 2 else 'c9ced0'); box(COAT, (.08, .12, .215), (.07, .05, .02)); tint(.7, STEELP); u and [bar(ZINC, (q, -.24, .07), (q, -.24-drop, .07), .035) for q in (-.08, .04)]; u and box(COAT, (-.02, -.24-drop, .06), (.26, .14, .14))
def fan_(x, y, z, r):
    with here(x, y, z):
        tint(.95, STEELP); rev(ZINC, [(0, r+.10), (.10, r+.10), (.16, r+.03), (.40, r+.03), (.40, r-.02), (.05, r-.02)], 30); tint(.12); rev(BLACK, [(.05, r), (.05, 0)], 24); tint(.75, STEELP); rev(ZINC, [(.16, 0), (.16, .16), (.34, .16), (.38, 0)], 14)
        for i in range(6): a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.9, STEELP); g.hexa(ZINC, [u*q+s*w+UP*(.24+w*.35+d) for d in (0, .025) for q, w in ((.14, -.10), (r-.06, -.17), (r-.06, .17), (.14, .10))])
        if near(): tint(.7, STEELP); [bar(ZINC, polar(r, a, .42), polar(r, a+math.pi, .42), .02) for a in (0, math.pi/3, 2*math.pi/3)]
def cased(x0, x1, y0, y1, cut, z1, z2, back, hue, strip, m=COAT, seed=3, purple=None, v=1.):
    """A closed body with cut corners: a stainless foot, panels, one dark glass strip and a drawn-in roof."""
    L = lambda lv, m_, h_, v_=1., skin=None, o=0., skip=(): soft(x0-o, x1+o, y0-o, y1+o, cut, lv, m_, h_, v_, skin, .16, skip, seed); sk = (2.1, 1.5, .5, .05)
    L([(T, .05), (.75, .05)], STAINLESS, INOX, 1.15); a = L([(.75, 0), (strip[0], 0)], m, hue, v, sk); L([(strip[0], .07), (strip[1], .07)], COAT, '1c2326', .9); b = L([(strip[1], 0), (z1, 0), (z2, back)], m, hue, v, sk); seam(a[1]); seam(b[0])
    if purple: L([(purple[0], 0), (purple[1], 0)], COAT, BAND, 1., None, .025)
    if not far():       # mullions, and faint shapes behind the glass
        tint(.8, STEELP); n = max(2, round((x1-x0-2*cut)/1.5)); [bar(STAINLESS, (x0+cut+(x1-x0-2*cut)*i/n, y0+.05, strip[0]), (x0+cut+(x1-x0-2*cut)*i/n, y0+.05, strip[1]), .05) for i in range(n+1)]; k = max(1, round((y1-y0-2*cut)/1.8)); [bar(STAINLESS, (x, y0+cut+(y1-y0-2*cut)*i/k, strip[0]), (x, y0+cut+(y1-y0-2*cut)*i/k, strip[1]), .05) for i in range(k+1) for x in (x0+.05, x1-.05)]
def casing_():
    """The main kettle in its casing, with the window on the blades, the glazed drive, two walkways and their pillars."""
    turn = math.pi/4; w = 4.1; half, z0, z1 = WINDOW; side = w*math.tan(math.pi/8); sk = (3.4, 2.1, .6, .06)
    with here(*C, 0, turn):
        B_ = .30; foot_ = octo(4.42, [(T, 0), (1.0, 0), (1.75, .30)], STAINLESS, INOX, 1.0, (1.8, 1.6, .5, .03), seed=2, skip=('top',), c=B_); octo(w, [(1.75, 0), (z0-.35, 0)], COAT, WHITE, 1., sk, seed=4, skip=('top', 'foot'), c=B_); octo(w, [(z0-.35, 0), (z1+.30, 0)], COAT, WHITE, 1., sk, seed=5, skip=((0, 0), 'top', 'foot'), c=B_)
        band = octo(w+.03, [(z1+.33, 0), (9.72, 0)], COAT, BAND, c=B_); octo(w, [(z1+.30, 0), (9.75, 0), (10.5, .10), (11.2, .85)], STAINLESS, INOX, 1.05, c=B_); seam(foot_[1], .06); seam(band[0], .06); seam(band[1], .06)
        # The wall round the window, its heavy frame and the pane.
        c = lin(WHITE, .97); lo, hi = z0-.35, z1+.30; deep = 2.5; wall = side-(B_ if not far() else 0)
        for a, b, d, e in ((-wall, wall, lo, z0-.10), (-wall, wall, z1+.10, hi), (-wall, -half-.10, z0-.10, z1+.10), (half+.10, wall, z0-.10, z1+.10)): faces(COAT, [(a, -w, d), (b, -w, d), (b, -w, e), (a, -w, e)], [(0, 1, 2, 3)], False, [c]*4)
        tint(.8, '30363a'); k = .16; [bar(COAT, a, b, .20, .30) for a, b in (((-half-k, -w, z0-.05), (half+k, -w, z0-.05)), ((-half-k, -w, z1+.05), (half+k, -w, z1+.05)), ((-half-.06, -w, z0), (-half-.06, -w, z1)), ((half+.06, -w, z0), (half+.06, -w, z1)))]
        tint(.6, STEELP); near() and [box(ZINC, p, (.07, .05, .07)) for i in range(7) for p in ((-half+2*half*i/6, -w-.16, z0-.05), (-half+2*half*i/6, -w-.16, z1+.05), (-half-.06, -w-.16, z0+(z1-z0)*i/6), (half+.06, -w-.16, z0+(z1-z0)*i/6))]
        tint(1.); far() or faces(PANE, [(-half, -w+.02, z0), (half, -w+.02, z0), (half, -w+.02, z1), (-half, -w+.02, z1)], [(0, 1, 2, 3)])
        # Inside: the lit wall of the kettle, seen through the liquid.
        n = 24 if near() else 12 if not far() else 6; r = 3.75; A_ = [math.pi*i/n for i in range(n+1)]; tone = lambda a, q: lin(WET, (.40+.60*max(0, math.sin(a))**1.5)*(.75+.35*q))
        faces(LIT, [(r*math.cos(a), r*math.sin(a), z) for z in (deep, (deep+hi)/2, hi) for a in A_], [(j*(n+1)+i+1, j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1) for j in (0, 1) for i in range(n)], True, [tone(a, q) for q in (0, .5, 1) for a in A_])
        for s in (-1, 1): faces(LIT, [(s*r, 0, deep), (s*r, 0, hi), (s*(side-.12), -w+.07, hi), (s*(side-.12), -w+.07, deep)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], False, [lin(WET, q) for q in (.30, .40, .5, .4)])
        for z, f in ((deep, 1), (hi, -1)): P = [(r*math.cos(a), r*math.sin(a), z) for a in A_]+[(-side+.12, -w+.07, z), (side-.12, -w+.07, z)]; faces(LIT, P, [tuple(range(len(P)))[::f]], False, [lin(WET, .34 if f > 0 else .35)]*len(P))
    with here(*C):
        r = 3.1; bright([(11.15, r), (11.3, r)], None, 1., 64); hz = polished_head(r, 11.3, LANTERN[4][0]-.1-11.3, 1.5); foot, h, q = LANTERN[4]; tint(.85, STEELP); rev(ZINC, [(foot-.16, q+.34), (foot+.05, q+.34), (foot+.05, 0)], 40); near() and bolts(foot+.08, q+.2, 24, .07)
        V8 = [polar(q, math.tau*(i+.5)/8) for i in range(8)]; tint(.9, STEELP); [bar(ZINC, p+UP*foot, p+UP*(foot+h), .11) for p in V8]; [bar(ZINC, a+UP*z, b+UP*z, .11) for a, b in zip(V8, V8[1:]+V8[:1]) for z in (foot+.08, foot+h-.05)]; tint(1.); far() or [faces(PANE, [a*.985+UP*foot, b*.985+UP*foot, b*.985+UP*(foot+h), a*.985+UP*(foot+h)], [(0, 1, 2, 3)]) for a, b in zip(V8, V8[1:]+V8[:1])]
    z = LANTERN[4][0]+LANTERN[4][1]
    with here(*C, 0, turn): octo(1.72, [(z-.02, .0), (z+.42, 0), (z+.95, .42)], COAT, WHITE, 1., (1.4, 1., .5, .02), seed=7, c=.16); 
    with here(*C):
        q = lin(WHITE); rev(COAT, [(z+.9, 1.0), (z+1.0, .92), (z+2.45, .92), (z+2.85, .60), (z+2.95, .0)], 40, [q]*5); gas.wrap(.92, z+1.75, z+2.05, BAND, 1); far() or (tint(.8, STEELP), rev(ZINC, [(z+.94, .92), (z+.94, 1.06), (z+1.04, 1.06), (z+1.04, .92)], 36)); near() and bolts(z+1.06, 1.0, 16, .055)
    r1 = 5.36; hi, lo = 10.3, 5.3
    with here(*C, 0, math.pi/8): gallery((0, 0), 4.36, r1, hi, 8, (math.pi/4,), slide=-.95); gallery((0, 0), 4.40, r1, lo, 8, (math.pi/4,), slide=-.95)
    # Eight posts link the walkways. Where the ground is taken they end at the lower one, which a strut there holds to the casing.
    for a in (22.5+45*k for k in range(8)):
        if a in (22.5, 112.5, 292.5, 337.5): pillars(C, r1+.08, (lo, hi), [math.radians(a)]); continue
        t = math.radians(a); p = at_c(C, r1+.08, t, 0); tint(.82, FRAME); tube(METAL, [(p.x, p.y, lo-.40), (p.x, p.y, hi+.05)], .105, 12 if near() else 6); bar(frame(.8), (p.x, p.y, lo-.34), at_c(C, 4.38, t, lo-1.75), .16)
        far() or [bar(frame(.8), (p.x, p.y, lo-.16), at_c(C, 4.38, t, lo-.16), .12), box(METAL, tuple(at_c(C, 4.44, t, lo-1.75)), (.10, .34, .46), t)]
    e = r1*math.cos(math.pi/8)+.17
    with here(*C, 0, math.pi/4): ladder((e, -.24, 0), (e, .24, 0), T, hi+1.1, YELLOW, COAT, (1, 0, 0)); far() or [bar(ZINC, (e-.22, s_, z-.06), (e, s_, z-.06), .06) for z in (lo, hi) for s_ in (-.24, .24)]
    [junction(tuple(at_c(C, w, math.radians(q), z)), tuple(polar(1, math.radians(q))), i) for i, (q, z) in enumerate(((0, 3.6), (0, 7.4), (-90, 7.2), (180, 7.4), (90, 7.8), (135, 3.4)))]
    [lamp(p.x, p.y, hi, 1.9) for p in (at_c(C, r1-.35, math.radians(a_), 0) for a_ in (-134.5, -42.5, 87.5, 179.5))]

def polished_head(r, z0, rise, neck):
    prof = [(z0+rise*math.sin(e), r*math.cos(e)) for e in (math.acos(neck/r)*t/9 for t in range(10))]; gas.polished(prof, 80, 2.05); return prof[-1][0]
def blades():
    """G4's stirrer, seen twice: the coupling in the glass cage, and behind the window two tiers of pitched blades on one shaft. Origin: the foot of the cage."""
    foot, h, r = LANTERN[4]; coupling(h, 1.0)(); z0, z1 = 2.9-foot, WINDOW[2]+.40-foot; tint(1., STEELP); rev(ZINC, [(z0, .17), (z1, .17)], 18)
    for k, z in enumerate((3.75-foot, 5.45-foot, 7.35-foot)):
        rev(ZINC, [(z-.26, 0), (z-.26, .36), (z+.26, .36), (z+.26, 0)], 20)
        for i in range(4): a = math.tau*i/4+k*math.pi/4; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.62, STEELP); g.hexa(ZINC, [u*q+s*(b*w*.8)+UP*(z+b*w*.65+d) for d in (-.03, .03) for q, b, w in ((.30, -1, .22), (3.12, -1, .36), (3.12, 1, .36), (.30, 1, .22))])
def second4():
    c = S[4]; w = 2.2; turn = math.pi/4; foot, h, q = LANTERN1[4]
    with here(*c, 0, turn):
        B_ = .22; a = octo(w+.18, [(T, 0), (.9, 0), (1.4, .18)], STAINLESS, INOX, 1., (1.6, 1.2, .5, .03), seed=3, skip=('top',), c=B_); octo(w, [(1.4, 0), (5.35, 0)], COAT, WHITE, 1., (2.0, 1.9, .55, .06), seed=6, c=B_); b = octo(w+.03, [(5.35, 0), (6.3, 0)], COAT, BAND, c=B_); octo(w, [(6.3, 0), (6.7, 0), (7.05, .35)], STAINLESS, INOX, 1.05, c=B_); [seam(q, .05) for q in (a[1], *b)]
    with here(*c): polished_head(1.75, 7.0, foot-.1-7.0, .6)
    lantern(c, foot, h, q, WHITE, WHITE); L = 0.; 
    with here(*c, 0, math.pi/8): gallery((0, 0), w/math.cos(math.pi/8)-.05, 2.90, 6.75, 8, (-math.pi/2,), slide=.75)
    pillars(c, 2.90+.03, (6.75,), [math.pi/8+math.tau*k/8 for k in (0, 1, 2, 3, 5, 7)], .08)
    with here(*c, 0, -math.pi/4): e = 2.90*math.cos(math.pi/8)+.12; ladder((e, -.24, 0), (e, .24, 0), T, 7.85, YELLOW, COAT, None); far() or [bar(ZINC, (e-.2, s_, 6.69), (e, s_, 6.69), .06) for s_ in (-.24, .24)]
    run([(11.2, 9.55, 3.3), (12.7, 9.55, 3.3)], .30); [junction(tuple(at_c(c, w, math.radians(a_), z)), tuple(polar(1, math.radians(a_))), i) for i, (a_, z) in enumerate(((90, 3.6), (0, 3.2), (-90, 4.2)))]
def twins():
    """Two slim high-pressure vessels under shared platforms; hydrogen goes up the one and down the other."""
    r = 1.05; q = lin(WHITE)
    for i, c in enumerate(T2):
        with here(*c):
            tint(.84); rev(CON, [(T, r+.34), (.34, r+.34), (.34, 0)], 36); tint(.8, STEELP); rev(ZINC, [(.34, r+.24), (.46, r+.24), (.46, r)], 36); near() and bolts(.48, r+.15, 16, .08); bright([(.4, r), (3.9, r)], None, 1.1, 48, 2.05); rev(COAT, [(3.9, r), (3.9, r+.12), (9.2, r+.12), (14.6, r+.12), (14.6, r)], 48, [q]*5); bright([(14.6, r), (17.1, r)], None, 1.1, 48, 2.05); gas.wrap(r, 17.05, 18.35, BAND, 5); bright([(18.35, r), (19.1, r)]+[(19.1+.75*math.sin(t*math.pi/12), max(.55, r*math.cos(t*math.pi/12))) for t in range(1, 7)], None, 1.1, 48, 2.05)
            tint(.8, STEELP); [rev(ZINC, [(a, .5), (a, .84), (b, .84), (b, .2)], 32) for a, b in ((19.75, 20.05), (20.09, 20.39))]; far() or [rev(ZINC, [(z-.05, r+.10), (z-.05, r+.17), (z+.05, r+.17), (z+.05, r+.10)], 40) for z in (3.95, 9.2, 14.55)]
            if near(): tint(.42); [tube(IRON, [polar(.70, a, 19.70), polar(.70, a, 20.52)], .05, 6) for a in (math.tau*k/12 for k in range(12))]
    for z in (9.6, 16.4):
        loft(12.45, 17.85, 13.55, 16.65, .8, [(z-.24, .06), (z-.05, 0), (z, 0)], STAINLESS, INOX, 1.); e = .06; x0, x1, y0, y1 = 12.45+e, 17.85-e, 13.55+e, 16.65-e; k = .8; ref.fence([(15.55, y0, z), (x1-k, y0, z), (x1, y0+k, z), (x1, y1-k, z), (x1-k, y1, z), (x0+k, y1, z), (x0, y1-k, z), (x0, y0+k, z), (x0+k, y0, z), (14.72, y0, z)])
    [prop(x, y, T, 16.2, .20, STEELP) for x in (12.75, 17.55) for y in (14.35, 15.85)]; climb(15.14, 13.52, T, 9.6, 'S', True); climb(15.14, 13.52, 9.6, 16.4, 'S', True)
    run([(*T2[0], 20.3), (*T2[0], 21.55), (*T2[1], 21.55), (*T2[1], 20.3)], .26, bend=.6); gleam((14.6, 15.1, 21.55), (15.7, 15.1, 21.55), .26)
    run([(12.95, 15.1, 2.5), (8.0, 15.1, 2.5), (8.0, 14.2, 2.5)], .26, bend=.4); inline_pump((9.7, 15.1, 2.5), (1, 0, 0), 1.15, WHITE); inline_pump((15.15, 15.1, 1.6), (1, 0, 0), .8, WHITE); valve((11.9, 15.1, 2.6), UP, .3, .5); run([(T2[0][0]+.95, 15.1, 1.6), (T2[1][0]-.95, 15.1, 1.6)], .20)
    [junction((c[0], c[1]-1.17, z), (0, -1, 0), i) for i, (c, z) in enumerate(((T2[0], 5.6), (T2[1], 6.4), (T2[0], 11.8), (T2[1], 12.4)))]
def sealed():
    """The lined section for acids and fluorine. Nobody goes in; its fumes are washed in two towers on the roof."""
    x0, x1, y0, y1 = 4.75, 14.6, .5, 4.5; sk = (2.3, 1.5, .5, .04); cut = .7; B_ = .20; L = lambda lv, m, hue, v=1., skin=None, o=0., **k: soft(x0-o, x1+o, y0-o, y1+o, cut, lv, m, hue, v, skin, B_, seed=9, **k)
    L([(T, .05), (.95, .05)], STAINLESS, INOX, 1.15); a = L([(.95, 0), (2.05, 0)], COAT, WHITE, 1., sk); b = L([(3.25, 0), (3.95, 0), (4.8, .55)], COAT, WHITE, 1., sk); L([(3.45, 0), (3.72, 0)], COAT, BAND, 1., None, .025); seam(a[1]); seam(b[0])
    # Behind the long pane: a dark room with four small lined vessels and their pipe.
    if far(): L([(2.05, .05), (3.25, .05)], COAT, '1c2326', .9)
    else:
        L([(2.05, .05), (3.25, .05)], COAT, '1c2326', .9, None, 0., skip=((0, 0),)); u0, u1 = x0+cut, x1-cut; tint(.16, '39454a'); block(u0-.1, u1+.1, y0+1.1, y0+1.15, 2.05, 3.25, COAT); tint(.20, '39454a'); block(u0-.1, u1+.1, y0+.06, y0+1.15, 2.04, 2.06, COAT); [block(q-.03, q+.03, y0+.06, y0+1.15, 2.05, 3.25, COAT) for q in (u0-.02, u1+.02)]
        for i in range(5):
            with here(u0+(u1-u0)*(i+.5)/5, y0+.62): tint(.42, STEELP if i % 2 else WHITE); rev(ZINC if i % 2 else COAT, [(2.06, .34), (2.75, .34), (2.92, .18), (2.98, 0)], 18)
        tint(.8, STEELP); bar(ZINC, (u0+.4, y0+.62, 3.06), (u1-.4, y0+.62, 3.06), .08); tint(1., 'cfe4e2'); bar(LIT, (u0+.3, y0+1.05, 3.18), (u1-.3, y0+1.05, 3.18), .08, .05)
        tint(1.); faces(PANE, [(u0, y0+.03, 2.05), (u1, y0+.03, 2.05), (u1, y0+.03, 3.25), (u0, y0+.03, 3.25)], [(0, 1, 2, 3)]); tint(.8, STEELP); [bar(STAINLESS, (u0+(u1-u0)*i/5, y0+.03, 2.05), (u0+(u1-u0)*i/5, y0+.03, 3.25), .06) for i in range(6)]
    for i, (c, r, top) in enumerate((((6.42, 2.5), .78, 12.1), ((8.46, 2.5), .78, 13.2))):
        with here(*c):
            q = lin(WHITE); tint(.8, STEELP); rev(ZINC, [(4.7, r+.21), (4.92, r+.21), (4.92, r-.02)], 36); near() and bolts(4.95, r+.12, 18, .06); k = top-1.3
            if i: bright([(4.9, r), (k-.5, r), (k, .46), (top, .46)], None, 1.1, 44, 2.05)
            else: rev(COAT, [(4.9, r), (k-.5, r), (k, .46), (top, .46)], 44, [q]*4)
            gas.wrap(.46, top-.62, top, BAND, 2); tint(.10); rev(BLACK, [(top, .46), (top-.4, .42), (top-.4, 0)], 24); far() or [(tint(.75, STEELP), rev(ZINC, [(z-.06, r-.01), (z-.06, r+.07), (z+.06, r+.07), (z+.06, r-.01)], 36)) for z in (6.7, 8.7, k-.5)]
    run([(6.42, 1.76, 10.1), (6.42, 1.12, 10.1), (8.46, 1.12, 10.1), (8.46, 1.12, 5.9), (8.46, 1.76, 5.9)], .19, bend=.34); joints([((8.46, 1.12, 8.0), UP)], .19)
    soft(10.35, 13.95, 1.2, 3.8, .3, [(4.75, 0), (5.72, 0), (5.95, .22)], STAINLESS, INOX, 1.1, (1.2, .9, .4, .02), .12, seed=4); [fan_(11.42+1.46*k, 2.5, 5.93, .60) for k in range(2)]; far() or [block(10.76+.22*i, 10.88+.22*i, 1.16, 1.2, 4.95, 5.55, frame(.45)) for i in range(13)]
    run([(6.7, 4.4, 2.5), (6.7, 6.2, 2.5)], .24); [junction((x, y0, z), (0, -1, 0), i, .9) for i, (x, z) in enumerate(((7.0, 1.65), (10.3, 1.7), (13.3, 1.65)))]
def g4_yard():
    # Solids in the corner; the product leaves beneath them.
    x0, x1, y0, y1 = 15.25, 17.65, .5, 5.7; cased(x0, x1, y0, y1, .6, 3.4, 4.0, .30, INOX, (1.95, 2.65), STAINLESS, 8, v=1.15); c = (16.45, 4.3)
    with here(*c): q = lin(WHITE); rev(COAT, [(3.85, .62), (7.3, .62), (7.85, .32), (8.0, .32)], 36, [q]*4); tint(.8, STEELP); far() or [rev(ZINC, [(z-.05, .61), (z-.05, .69), (z+.05, .69), (z+.05, .61)], 32) for z in (4.05, 5.7, 7.28)]
    e = V((15.6, 8.55, 0)); z = 7.0+.5*math.sqrt(1-((e.x-S[4][0])**2+(e.y-S[4][1])**2)/1.75**2); nozzle((e.x, e.y, z), .24, None, .18); run([(*c, 7.9), (*c, 9.35), (c[0], e.y, 9.35), (e.x, e.y, 9.35), (e.x, e.y, z+.05)], .24, bend=.4); gleam(V((*c, 9.35)).lerp(V((e.x, e.y, 9.35)), .3), V((*c, 9.35)).lerp(V((e.x, e.y, 9.35)), .7), .24)
    soft(15.9, 17.0, .95, 2.4, .16, [(3.9, 0), (4.32, 0), (4.5, .16)], COAT, IRONP, .9, None, .08); tint(.8, STEELP); near() and [bar(ZINC, (16.0+.2*i, 1.1, 4.51), (16.0+.2*i, 2.25, 4.51), .05, .03) for i in range(5)]
    run([(17.55, OUT_Y, LOW), (17.8, OUT_Y, LOW)], .20, None, (False, False)); port(OUT_Y, .20, PIPEH, 1, inner=.4); run([(14.5, OUT_Y, 1.4), (15.35, OUT_Y, 1.4)], .22, None, (True, True)); junction((17.65, 4.2, 1.4), (1, 0, 0), 1, .7)
    # Pumps and coolers along the west side; liquid and hydrogen come into the smaller body in front.
    cased(.25, 2.32, 5.3, 14.3, .36, 3.55, 3.95, .20, INOX, (2.25, 2.95), STAINLESS, 5, v=1.1); [fan_(1.285, y, 3.93, .56) for y in (6.6, 8.2, 9.8, 11.4, 13.0)]; cased(.5, 4.6, 1.85, 4.55, .5, 2.75, 3.45, .5, WHITE, (1.5, 2.2), COAT, 6)
    port(IN_Y, .20, PIPEH, inner=.6); run([(.6, IN_Y, LOW), (3.0, IN_Y, LOW), (3.0, 1.95, LOW)], .20, bend=.35, ends=(False, True)); joints([((1.5, IN_Y, LOW), (1, 0, 0))], .20); foot(1.9, IN_Y, LOW-.2, .3); port(GAS_Y, .16, PIPEH, z=PORT, inner=.5); port(HOT_Y, .22, PIPEH, z=1.05, inner=.4)
    run([(3.6, 4.45, .62), (3.6, 5.12, .62), (6.25, 5.12, .62), (6.25, 5.88, .62)], .20, bend=.3); [run([(2.22, y, .64), (2.88, y, .64)], .22, ends=(False, False)) or joints([((2.55, y, .64), (1, 0, 0))], .22) for y in (9.1, 11.3)]
    x, y = 1.40, 17.74; pipe([(x, 14.2, 1.9), (x, 14.75, 1.9), (x, 14.75, 4.1), (x, y, 4.1), (T2[0][0], y, 4.1), (T2[0][0], y, 3.2), (T2[0][0], 16.06, 3.2)], .14, PIPEH, bend=.32, ends=False); joints([((T2[0][0], 16.30, 3.2), (0, 1, 0)), ((x, 14.45, 1.9), (0, 1, 0)), ((5.0, y, 4.1), (1, 0, 0)), ((9.0, y, 4.1), (1, 0, 0)), ((12.2, y, 4.1), (1, 0, 0))], .14); far() or [prop(q, y, T, 3.96, .10, STEELP) for q in (4.6, 12.1)]
    c = (2.76, 16.1); r = 1.1; vapour_out(c, r, 17.4, 17.66)
    with here(*c):
        tint(.84); rev(CON, [(T, 1.5), (.36, 1.5), (.36, 0)], 36); tint(.8, STEELP); rev(ZINC, [(.36, 1.36), (.48, 1.36), (.48, 1.2), (1.2, r)], 36); near() and bolts(.5, 1.28, 18, .07); bright([(1.1, r), (15.6, r)], None, 1.1, 48, 2.05); gas.wrap(r, 15.55, 16.8, BAND, 4); bright([(16.8, r), (17.5, r), (18.3, .40), (18.6, .34)], None, 1.1, 48, 2.05); far() or [(tint(.75, STEELP), rev(ZINC, [(z-.05, r-.01), (z-.05, r+.06), (z+.05, r+.06), (z+.05, r-.01)], 40)) for z in (4.5, 10.4, 17.45)]
    a = math.radians(-42); [gallery(c, r+.07, 1.78, z, 24, (a,), r) for z in (7.4, 14.4)]; gas.way_up(c, 1.78, a, (7.4, 14.4), True, r); e = V((5.4, 11.9, 0)); z = 11.3+1.35*math.sqrt(1-((e.x-C[0])**2+(e.y-C[1])**2)/3.1**2); nozzle((e.x, e.y, z), .26, None, .12)
    run([(e.x, e.y, z), (e.x, e.y, 13.05), (e.x, c[1], 13.05), (c[0]+r-.08, c[1], 13.05)], .26, bend=.4); top_condenser(c, r, math.pi, 18.4, 16.3, 18.5, 15.9, .42, 19.6, .24); relief(tuple(at_c(C, 2.2, -2.2, 11.3+1.35*math.sqrt(1-(2.2/3.1)**2))), -2.2); relief(tuple(at_c(S[4], 1.15, 2.4, 7.0+.5*math.sqrt(1-(1.15/1.75)**2))), 2.4)
    run([(S[4][0], 7.0, .62), (S[4][0], 4.8, .62), (15.34, 4.8, .62)], .18, bend=.26)      # what the second kettle has finished goes to the pumps under the silo
    cased(5.0, 11.6, 16.0, 17.45, .4, 2.85, 3.35, .35, WHITE, (1.6, 2.25), COAT, 7); far() or [soft(6.0+1.8*i, 7.2+1.8*i, 16.4, 17.05, .12, [(3.3, 0), (3.58, 0), (3.72, .14)], STAINLESS, INOX, 1.1, None, .07) for i in range(3)]
def g4():
    gas.ground_([((7.2, 9), 5.5, .25), ((9.6, 2.4), 3.5, .25), ((15, 14), 3., .25), ((16, 3), 2.5, .3)])
    for draw in (casing_, second4, twins, sealed, g4_yard): yield draw


# ------------------------------------------------------------------ the whole
COUNT = '--count' in sys.argv
def weight(): return sum(len(f.verts)-2 for b in g.B.values() for f in b.faces)
def fixed():
    with here(-W/2, -W/2):
        for i, draw in enumerate((g1, g2, g3, g4)[G-1]()): OWNER[0] = draw.__name__ if draw.__name__ != '<lambda>' else f'part{i}'; was = weight(); before = {k: len(b.faces) for k, b in g.B.items()}; draw(); AUDIT and near() and PIECES.append((OWNER[0], {k: (before.get(k, 0), len(b.faces)) for k, b in g.B.items()})); COUNT and print('WEIGHT', G, g.LOD, draw.__name__ if draw.__name__ != '<lambda>' else i, weight()-was)
PIECES = []
def follow():
    """Follows every pipe from end to end: what crosses its middle or cuts into its side, and which ends touch nothing."""
    from mathutils.bvhtree import BVHTree
    P, F, own, at = [], [], [], {}; shift = V((W/2, DEPTH/2, 0))
    for m, b in g.B.items():
        b.faces.ensure_lookup_table(); b.verts.index_update(); k = len(P); P += [v.co+shift for v in b.verts]; at[m] = len(F)
        for f in b.faces: F.append([k+v.index for v in f.verts]); own.append(['?', None])
    for name, span in PIECES:
        for m, (a, b) in span.items():
            for i in range(a, b): own[at[m]+i][0] = name
    for n, (_, _, _, span) in enumerate(RUNS):
        for m, (a, b) in span.items():
            for i in range(a, b): own[at[m]+i][1] = n
    for span in FITTINGS:
        for m, (a, b) in span.items():
            for i in range(a, b): own[at[m]+i] = ['fitting', own[at[m]+i][1]]
    tree = BVHTree.FromPolygons(P, F); seen = {}
    for n, (name, line, r_, _) in enumerate(RUNS):
        L = [0.]; [L.append(L[-1]+(b-a).length) for a, b in zip(line, line[1:])]; print('AUDIT pipe', n, name, 'r %.2f' % r_, tuple(round(c, 2) for c in line[0]), '->', tuple(round(c, 2) for c in line[-1]))
        for end in (0, -1):
            near_ = [i for _, _, i, d in tree.find_nearest_range(line[end], r_*1.25+.04) if own[i][1] != n]; near_ or print('AUDIT LOOSE END', n, name, tuple(round(c, 2) for c in line[end]))
            e, back = (line[0], line[1]) if end == 0 else (line[-1], line[-2]); d = (e-back).normalized(); at_ = e-d*min(.9, (e-back).length); go = (e-at_).length+.25      # does it meet the wall square on?
            for _ in range(12):
                hit, w, i, q = tree.ray_cast(at_, d, go)
                if hit is None: break
                if own[i][1] == n or own[i][0] == 'fitting' or q < 1e-4: at_ = hit+d*1e-3; go -= q+1e-3; continue
                lean = math.degrees(math.acos(min(1, abs(w.dot(d))))); (lean > (14 if own[i][1] is not None else 8) and not (abs(d.z) > .98 and lean < 40)) and print('AUDIT LEAN %2d' % lean, 'pipe', n, name, 'on', own[i][0], '' if own[i][1] is None else 'pipe %d' % own[i][1], tuple(round(c, 2) for c in hit)); break
        sides = [(b-a).normalized() for a, b in zip(STRAIGHT[n], STRAIGHT[n][1:])]; odd = [tuple(round(c, 2) for c in STRAIGHT[n][i]) for i, d in enumerate(sides) if max(map(abs, d)) < .996]; odd and print('AUDIT SLANT pipe', n, name, 'r %.2f' % r_, odd)
        for (a, b), l in zip(zip(line, line[1:]), L):
            d = b-a; s = d.length
            if s < 1e-4: continue
            u = d/s; x = u.orthogonal().normalized(); y = u.cross(x)
            for o, what in ((V((0, 0, 0)), 'through'),)+tuple(((x*math.cos(t)+y*math.sin(t))*r_*.9, 'side') for t in (0, 1.05, 2.1, 3.14, 4.2, 5.24)):
                p, gone = a+o, 0.
                while gone < s:
                    hit, _, i, q = tree.ray_cast(p, u, s-gone)
                    if hit is None: break
                    gone += q+1e-3; p = hit+u*1e-3; where = l+gone
                    if own[i][1] == n or own[i][0] == 'fitting' or where < .45 or where > L[-1]-.45: continue
                    key = (n, name, own[i][0], own[i][1], tuple(round(c*2)/2 for c in hit)); seen[key] = 'through' if what == 'through' else seen.get(key, 'side')
    for (n, name, other, pipe_, where), what in sorted(seen.items(), key=lambda x: (x[0][0], x[1])): print('AUDIT', what.upper(), 'pipe', n, name, '| meets', other, 'pipe %s' % pipe_ if pipe_ is not None else '', where)
def parts_():
    put = lambda c, z: Matrix.Translation(V((c[0]-W/2, c[1]-W/2, z))); out = [('Steel', None, Matrix.Identity(4), fixed)]
    if G == 1: d = PINION-ENGINE; return out+[('LiquidStirrer0', None, put(C, LIP) @ Matrix.Rotation(.45, 4, 'Z'), stirrer1), ('LiquidShaft', None, Matrix.Translation(ENGINE-V((W/2, W/2, 0))) @ toward(d), shaft_)]
    foot, h, r = LANTERN[G]; out.append(('LiquidStirrer0', None, put(C, foot) @ Matrix.Rotation(-math.pi/4+.6 if G == 4 else .3, 4, 'Z'), blades if G == 4 else coupling(h, r)))
    if G > 2: foot, h, r = LANTERN1[G]; out.append(('LiquidStirrer1', None, put(S[G], foot) @ Matrix.Rotation(.8, 4, 'Z'), coupling(h, r)))
    return out
def main(grade):
    setup(grade); marks = {'Port_process_in': (-W/2, IN_Y-W/2, LOW), 'Port_liquor_out': (W/2, OUT_Y-W/2, LOW)}      # as in data/catalog/process_ports.json
    if grade > 1: marks['Port_heat_in'] = (-W/2, HOT_Y-W/2, 1.05)
    if grade > 2: marks.update(Port_gas_in=(-W/2, GAS_Y-W/2, PORT), Port_vapour_out=(3.-W/2, W/2, PORT))
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--count', action='store_true'); p.add_argument('--audit', action='store_true'); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if q.audit:
        global AUDIT; AUDIT = True; g.LOD = 'near'; g.B.clear(); fixed(); follow(); return
    fab.finishes(); tunnel.drum.material(LIT, (.16, .23, .23), (.26, .44, .42)); export(parts_(), marks, (Path(q.output)/f'liquid_reactor_g{G}.glb').resolve(), Pictures(), (W/2, W/2), TOP[G]+.3)
if __name__ == '__main__': main(1)
