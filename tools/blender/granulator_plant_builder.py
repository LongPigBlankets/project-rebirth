"""The Granulator, grades 1 and 2, on an 18 x 18 m plot: a slurry is sprayed into a long sloping drum that turns on rollers and rolls it into round white granules.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build granulator_plant granulator_plant_g2 --out assets/buildings/granulator_plant

After the mockups docs/plans/granulator-g1-mockup.jpg and -g2-mockup.jpg; where they slip, docs/plans/gauntlet/granulator/brief.md rules. Places come from docs/plans/granulator_draft.py;
heights count from the ground, the slab is 0.15 m. The other builder only names its grade. Tech Levels 4 and 6; nothing of this is in the game yet.

How it works. The slurry comes in at the west edge, passes the stirred tank and is sprayed through three lances into the drum's high end (west). The drum carries its bed up its north wall; hot air
from the heater goes through it against the grains. They fall over the lip into the hopper of the glass hood (east), a vibrating trough brings them to the bucket lift, the lift to the screen. The right size
runs down the long chute into the cooling bed and by the second lift into the silo; coarse grains go through the crusher and, with the fine ones, by the closed conveyor back into the drum. The damp air
leaves through the spray hood's roof for two cyclones, the bag filter, the main fan, the washer and the stack. Plastics take the melt pump, the pipe along the south edge, the cutter under water
and the spin dryer. G2 adds the warm half of the bed, the coating drum under it, the dry-air unit and the tanks for sulfur and wax.
Moving parts: GranulatorDrum with all that turns with it, about its sloping axis; GranulatorPinion against it; GranulatorBuckets behind the lift's window; GranulatorFall, the grains between lip and heap.
scripts/granulator_model.gd moves them; TEETH, PIN, STEP, DROP and FALL are the same there. In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
SHELL, SLEEK, GRAIN_, DEEP, LIT, LAMP, CLEAR, GLARE = ('Granulator_'+k for k in ('Shell', 'Sleek', 'Grains', 'Deep', 'Lit', 'Lamp', 'Clear', 'Glare'))
FOLDER = g.ROOT/'assets/buildings/granulator_plant'
LIQ, GAS, HEAT, BELT = .65, .45, 1.05, .80             # heights of the openings
PIN, STEP, FALL = 13, .5, (.42, 0., -1.)              # teeth of the pinion; one bucket to the next; the way of the falling grains (metres for each metre down)
DROP = .36                                            # one falling grain to the next in its line
TWO = False
def P2(a, b): return b if TWO else a


def measure(grade):
    """The numbers of a grade."""
    v = globals(); v['TWO'] = grade == 2; A = V((3.85, 3.5, P2(4.8, 5.05))); B = V((13.6, 3.5, P2(4.2, 4.45))); R = P2(1.6, 1.8); teeth = P2(80, 88); far_ = R+.32
    v.update(A=A, B=B, R=R, U_=(B-A).normalized(), L_=(B-A).length, RG=far_, TEETH=teeth, RP=far_-.045, S1=P2(8.5, 10.4), S2=P2(11.6, 14.9), C0=P2(7.2, 7.9), C1=P2(7.8, 8.6), T1=P2(16.4, 20.5), T2=P2(13.4, 16.4), RS=P2(1.9, 2.05),
             HW=P2(0, .2), DRUM=P2('c3c1b9', 'cdccc7'), MOT=P2(TEALP, GREYP), DARK=P2('34383b', '2e3335'), G0=P2(4.2, 3.6), G1_=P2(10.6, 17.9),
             SILO=P2('b0a796', 'aca392'), LIFT=P2('b4ac9e', 'b0a99b'), HALL=P2('aaa293', 'a9a192'), CASE=P2('b0a99b', 'ada698'), CREAM=P2('aba393', 'b1a795'))
def AX(s): return A.lerp(B, s)
def ring_at(s, a, r):
    """A point at the share `s` of the drum's length, `r` from its axis; the angle 0 looks north, a quarter turn looks up."""
    w = U_.cross(V((0, 1, 0))); w = w if w.z > 0 else -w; return AX(s)+V((0, 1, 0))*(r*math.cos(a))+w*(r*math.sin(a))


# ------------------------------------------------------------------ small parts of the kit with fewer corners: this plot holds some thirty machines
kit_bar = bar
def heads(P_, s, m=None):
    """Low four-sided bolt heads in the steel of what they sit on, at places (point, outwards, sideways)."""
    Q, F = [], []; m = m if m not in (None, IRON) else PAINT if sum(TINT) < .5 else ZINC
    for c, n, u in P_: t = n.cross(u); k = len(Q); Q += [c+n*s*h+(u*a+t*b)*s*w for h, w in ((-.35, .5), (.26, .42)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(k+4, k+5, k+6, k+7)]+[(k+j, k+(j+1) % 4, k+4+(j+1) % 4, k+4+j) for j in range(4)]
    faces(m, Q, F)
def bolts(z, r, k, s=.035, m=None, turn=0., up=None):
    """A ring of such heads, a little more than half of the `k` a real one would have. They stand on the side the height `z` points to; with `up`=0 on a rim, outwards."""
    if not near(): return
    k = max(4, round(k*.55)); A_ = [turn+math.tau*i/k for i in range(k)]; up = up if up is not None else 1 if z >= 0 else -1
    heads([(polar(r, a, z), UP*up, polar(1, a)) if up else (polar(r, a, z), polar(1, a), polar(1, a+math.pi/2)) for a in A_], s, m)
def bar(m, a, b, w, h=None): return kit_bar(m, a, b, w, h) if near() else rod(m, a, b, w, h)
def fence(pts, h=1.1):
    w = .05 if not far() else .08; tint(.95, RAIL); out = []
    for a, b in zip(pts, pts[1:]): a, b = V(a), V(b); n = max(1, round((b-a).length/(1.5 if near() else 3.))); out += [a.lerp(b, i/n) for i in range(n)]
    out.append(V(pts[-1])); [bar(PAINT, a+UP*h, b+UP*h, w) for a, b in zip(out, out[1:])]; far() or [rod(PAINT, a+UP*h*.52, b+UP*h*.52, w*.9) for a, b in zip(out, out[1:])]; [rod(PAINT, p, p+UP*h, w) for p in out]
def ladder(a, b, z0, z1, hue=STEEL, m=ALLOY, cage=None):
    a, b = V(a), V(b); tint(.9, hue); [bar(m, p+UP*z0, p+UP*z1, .055, .04) for p in (a, b)]; step = .30 if near() else .6
    for i in range(0 if far() else int((z1-z0)/step)): z = z0+step*(i+.6); rod(m, a+UP*z, b+UP*z, .034)
    if cage and near():
        o = V(cage).normalized(); c = (a+b)/2+o*.34; s = (b-a).normalized(); T_ = [math.radians(q) for q in (-62, -22, 22, 62)]; at = lambda z: [a+UP*z]+[c+o*.36*math.cos(t)+s*.36*math.sin(t)+UP*z for t in T_]+[b+UP*z]; tint(.95, hue); n = max(2, int((z1-z0-2.2)/1.1))
        [[rod(m, u, v_, .034) for u, v_ in zip(q, q[1:])] for q in (at(z0+2.2+1.1*i) for i in range(n))]; [rod(m, u, v_, .028) for u, v_ in list(zip(at(z0+2.2), at(z1)))[1:5]]
def fan(x, y, z, r, hue):
    """A cooler's fan: a ring, bright blades over a dark throat, a guard. Its ring reaches 12 cm further than `r`."""
    with here(x, y, z):
        tint(.85, hue); m = COAT if hue != STEELP else ZINC; rev(m, [(0, r+.12), (.10, r+.05), (.38, r+.05), (.38, r-.02), (.05, r-.02)], 22); cover(.05, r, '1c1d1d'); tint(.42, STEELP)
        for i in range(6): a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); q = [u*(r*.18)-s*.08*r+UP*.15, u*(r-.05)-s*.24*r+UP*.12, u*(r-.05)+s*.24*r+UP*(.12+.17*r+.06), u*(r*.18)+s*.08*r+UP*.24]; faces(ZINC, q, [(0, 1, 2, 3)])
        tint(.6, STEELP); rev(ZINC, [(.10, r*.24), (.31, r*.24), (.31, 0)], 12); near() and (tint(.7, STEELP), [rod(ZINC, polar(r, a, .38), polar(r, a+math.pi, .38), .022) for a in (0, math.pi/3, 2*math.pi/3)], g.torus(ZINC, (0, 0), .385, r*.62, .012, 16, 3))
def handwheel(r, spokes=4, m=PAINT, t=.022): g.torus(m, (0, 0), 0, r, t, 14, 4); [rod(m, polar(r, a), polar(r, a+math.pi), t*1.6) for a in (0, math.pi/2)]; rev(m, [(-.03, r*.2), (.04, r*.2), (.04, 0)], 6)
def collar(p, d, r, hue=None, wide=1.42, t=.07):
    if far() or (r < .25 and not near()): return
    keep = TINT[:]
    with spot(p, d): tint(.52, STEEL) if (hue or STEELP) == STEELP else tint(.8, hue); rev(STAINLESS if (hue or STEELP) == STEELP else PAINT, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 20 if r > .3 else 14 if r > .12 else 10)
    TINT[:] = keep
collar = liquid.fitting(collar)
def joints(ps, r, hue=None):
    """One bolted joint: from this far away its two flanges are one."""
    if not (near() or r > .13): return
    for p, d in ps: collar(p, d, r, hue, 1.62 if r < .1 else 1.5, .05)
def steel_tube(pts, r, bend, v=1.):
    """plant_kit.steel_tube with as many corners as its size asks for."""
    line = liquid.fillet(pts, bend, (4 if r > .2 else 3) if near() else 2 if r > .2 and not far() else 1); n = max(5, round((22 if r > .3 else 16 if r > .2 else 11 if r > .1 else 8)*(1. if near() else .6 if not far() else .42))); c = lin(STEEL, v); at = PLACE[-1].to_3x3()
    d = [(b-a).normalized() for a, b in zip(line, line[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]; x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K = [], []
    for p, t in zip(line, along):
        x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
        for i in range(n): a = math.tau*i/n; m = x*math.cos(a)+y*math.sin(a); P_.append(p+m*r); q = shine((at @ m).normalized()); K.append([min(1., q*z) for z in c])
    faces(STAINLESS, P_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(line)-1) for i in range(n)], True, K)
def motor_up(c, z, r, L, hue, side=1):
    """An upright motor: a ribbed body between its flange and a dark fan cover."""
    with here(*c, z):
        n = 11 if near() else 8; tint(.72, hue); rev(PAINT, [(0, r*.30), (0, r*1.2), (.07, r*1.2), (.07, r*.9)][far():], 14)
        if near(): line = [(q, math.tau*(i+o)/n) for i in range(n) for o, q in ((-.32, r*.90), (-.17, r*1.10), (.17, r*1.10), (.32, r*.90))]; m = len(line); K = [lin(hue, 1.04 if q > r else .45) for q, _ in line]; faces(PAINT, [polar(q, a, h) for h in (.07, L) for q, a in line], [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], False, K*2)
        else: tint(.85, hue); rev(PAINT, [(.07, r*1.05), (L, r*1.05)], 14)
        tint(.8, DARKP); rev(PAINT, [(L, r*.9), (L, r*1.12), (L+.12, r*1.10), (L+.16, r*.98)], 14); cover(L+.16, r*.98, DARKP); near() and (tint(.35, DARKP), box(PAINT, (0, 0, L+.165), (r*.7, r*.7, .02))); far() or (tint(.7, hue), box(PAINT, (side*r*1.16, 0, L*.40), (r*.5, r*.66, r*.75)))
def valve(p, away, r, s=.42):
    """A cast body between two flanges with a wheel, at G2 a sealed drive, on its stem. Which way the pipe runs is read from the last pipes laid."""
    p, away = V(p), V(away); best = None
    for line, q in liquid.LINES[-6:]:
        for a, b in zip(line, line[1:]):
            d = b-a; t = max(0, min(1, (p-a).dot(d)/max(1e-6, d.dot(d)))); k = (a+d*t-p).length
            if k < s and (best is None or k < best[0]): best = (k, a+d*t, d.normalized(), q)
    _, p, d, q = best or (0, p, V((1, 0, 0)), r); w = q*1.2
    if far(): tint(.7, DARKP); return box(PAINT, p, (w*3, w*3, w*3))
    [collar(p+d*k, d, q, PIPEH, 1.75, .035) for k in (-s*.62, s*.62)]
    with spot(p, d): tint(.7, DARKP); rev(PAINT, [(-s*.58, w), (-s*.40, w*1.05), (0, w*1.45), (s*.40, w*1.05), (s*.58, w)], 14)
    k = w*1.55
    with spot(p, away): tint(.72, DARKP); rev(PAINT, [(0, w*.8), (k, w*.8), (k, w*1.15), (k+.10, w*1.15), (k+.10, w*.42), (k+.26, w*.3), (k+.26, 0)], 10); near() and bolts(k+.11, w*.95, 6, .035); tint(.6); rod(IRON, (0, 0, k+.2), (0, 0, k+.26+r*.9), .05)
    with spot(p+away*(k+.22+r*.9), away):
        if TWO: tint(1., '9a9c98'); rev(PAINT, [(-r*.4, 0), (-r*.4, r*.5), (-r*.3, r*.85), (r*.9, r*.85), (r*1.1, r*.6), (r*1.1, 0)], 12); tint(1., DARK); rev(PAINT, [(r*1.1, r*.3), (r*1.3, r*.3), (r*1.3, 0)], 8)
        else: tint(1., '2b3134'); handwheel(r, 4, PAINT, .024)
valve = liquid.fitting(valve)
def inline_pump(p, d, k=.8, hue=None, post=True):
    """A pump that sits in the pipe itself, its motor upright on top, a stand below."""
    p, d = V(p), V(d).normalized(); joints([(p-d*.42*k, d), (p+d*.42*k, d)], .15*k/.8, STEELP); tint(.8, DARK)
    with here(p.x, p.y, p.z): rev(PAINT, [(-.24*k, 0), (-.24*k, .24*k), (-.18*k, .38*k), (.16*k, .38*k), (.24*k, .22*k), (.46*k, .22*k)], 16); near() and bolts(.17*k, .33*k, 10, .045); tint(.75, STEELP); steel_tube([-d*.44*k, d*.44*k], .13*k/.8, .1)
    motor_up((p.x, p.y), p.z+.46*k, .26*k, .72*k, hue or MOT)
    if post and not far(): prop(p.x, p.y, T, p.z-.22*k, .13); tint(.72); block(p.x-.32, p.x+.32, p.y-.32, p.y+.32, T, .24, CON)
inline_pump = liquid.fitting(inline_pump)
def relief(p, turn=0.):
    """A safety valve: a spring under its bonnet holds it shut, and it blows off sideways and upwards."""
    with here(*p, turn):
        if far(): tint(.75, DARKP); rod(PAINT, (0, 0, -.2), (0, 0, .9), .18); tint(.9, STEELP); return rod(ZINC, (.42, 0, .30), (.42, 0, 1.35), .13)
        tint(.85, STEELP); rev(ZINC, [(-.20, .11), (.16, .11), (.16, .17), (.23, .17), (.23, .09)], 12); tint(.75, DARKP); rev(PAINT, [(.23, .15), (.48, .15), (.52, .10), (.80, .085), (.84, .05), (.92, .05), (.92, 0)], 10); far() or steel_tube([V((.10, 0, .38)), V((.42, 0, .38)), V((.42, 0, 1.35))], .07, .16)
relief = liquid.fitting(relief)
kit_run = run
def run(pts, r, *a, **k):
    """The kit's pipe between flanges; from far away a thin one stays as square bars, so that its props do not stand alone."""
    kit_run(pts, r, *a, **k)
    if far() and .06 < r <= .13: tint(.95, STEEL); [rod(ZINC, p, q, r*1.9) for p, q in zip(pts, pts[1:])]
def lean():
    """Puts these shapes into the kit's own functions, in memory only, as plant_kit.plot does with its own."""
    mine = {k: globals()[k] for k in ('bar', 'fan', 'bolts', 'fence', 'ladder', 'handwheel', 'collar', 'joints', 'steel_tube', 'motor_up', 'valve', 'inline_pump', 'relief')}
    for m in (liquid, gas, ref, towers, sys.modules['plant_kit']): vars(m).update({k: f for k, f in mine.items() if k in vars(m)})
    g.DETAIL.update(near=(0, P2(1., .90)), medium=(.05, .49), far=(.11, .31))

# ------------------------------------------------------------------ shapes of this file
def girt(a, b, w=.10, h=None, v=.85): bar(frame(v), a, b, w, h)
def post(x, y, z1, w=.20, z0=T, foot=True):
    girt((x, y, z0), (x, y, z1), w)
    if foot and not far(): box(METAL, (x, y, z0+.03), (w*2., w*2., .06)); None
def tone(t, seed):
    """Broad bands of light and dark on a brushed sheet, at the share `t` of its width."""
    at = .16+.5*((seed*.37) % 1); return .62+.10*math.sin(5.1*t+seed)+.44*math.exp(-((t-at)/.085)**2)-.25*math.exp(-((t-at-.21)/.10)**2)+.22*math.exp(-((t-at-.46)/.055)**2)
def plate(q, mid, v=1., seed=1, hue=None, m=None, part=(0., 1.), rise=(0., 1.)):
    """One flat sheet: foot left, foot right, head right, head left. Of brushed steel with bands, or painted if it has a `hue`. It faces away from `mid`.
    `part` and `rise` say which share of a larger wall this is, so that the bands run on past an opening."""
    q = [V(p) for p in q]; w = max((q[1]-q[0]).length, (q[2]-q[3]).length)
    if w < .01: return
    if (q[1]-q[0]).cross(q[2]-q[0]).dot((q[0]+q[1]+q[2]+q[3])/4-V(mid)) < 0: q = [q[1], q[0], q[3], q[2]]; part = part[::-1]
    d = (PLACE[-1].to_3x3() @ (q[1]-q[0]).cross(q[2]-q[0])).normalized(); a = math.atan2(d.y, d.x); flat = abs(d.z) > .3
    if hue: c = lin(hue, v); return faces(m or COAT, q, [(0, 1, 2, 3)], False, [[min(1., x*(.90+.12*r)) for x in c] for r in (rise[0], rise[0], rise[1], rise[1])])
    n = max(1, round(w/(.17 if near() else .45 if not far() else 9.))); side = .74+.20*math.cos(4*(a+math.pi/4))+.10*math.cos(a+2.) if not flat else .36+.08*math.cos(a+2.3) if d.z > 0 else .35; c = lin('cdc9c1' if flat else STEEL, v*side*1.5); P_, K = [], []
    for i in range(n+1):
        s = part[0]+(part[1]-part[0])*i/n; k = tone(s, seed) if n > 1 else .70
        for p, r in ((q[0].lerp(q[1], i/n), rise[0]), (q[3].lerp(q[2], i/n), rise[1])): P_.append(p); K.append([min(1., x*k*(.80+.34*r)) for x in c])
    faces(m or (COAT if flat else STAINLESS), P_, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], False, K)
def outline(x0, x1, y0, y1, K, z, i=0.):
    a, b, c, d = K if isinstance(K, tuple) else (K,)*4; x0, x1, y0, y1 = x0+i, x1-i, y0+i, y1-i; return [V(p) for p in ((x0+a, y0, z), (x1-b, y0, z), (x1, y0+b, z), (x1, y1-c, z), (x1-c, y1, z), (x0+d, y1, z), (x0, y1-d, z), (x0, y0+a, z))]
def housing(x0, x1, y0, y1, K, levels, hue=None, v=1., seed=1, skip=(), top=True, foot=False, m=None):
    """A body whose upright corners are cut off, each in its own way. Sides count from the south one, against the clock: 0 south, 2 east, 4 north, 6 west. `levels` are (height, how far it is drawn in)."""
    rows = [outline(x0, x1, y0, y1, K, z, i) for z, i in levels]; mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2)); z0, z1 = levels[0][0], levels[-1][0]; h = lambda z: (z-z0)/max(.01, z1-z0)
    for n, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(8):
            if (n, i) not in skip: plate([lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]], mid, v, seed+i*3+n, hue, m, (0, 1), (h(levels[n][0]), h(levels[n+1][0])))
    if top: c = lin(hue, v*1.02) if hue else lin('cdc9c1', v*.40); faces(m or COAT, rows[-1], [tuple(range(8))], False, [c]*8)
    if foot: c = lin(hue or STEEL, v*.45); faces(m or COAT, rows[0], [tuple(range(8))[::-1]], False, [c]*8)
    return rows
def belt(line, z0, z1, out=.03, hue=None, v=.8, skip=(), m=None):
    """A flat band round such a body; `skip` leaves out sides."""
    tint(v, hue or DARK)
    if far() and len(line) == 8:
        c = sum(line, V((0, 0, 0)))/8
        for i, (p, q) in enumerate(zip(line, line[1:]+line[:1])):
            if i in skip or (p-q).length < .05: continue
            o = V((q.y-p.y, p.x-q.x, 0)).normalized()*out; k = 1 if o.dot((p+q)/2-c) > 0 else -1; a, b = (p+o, q+o) if k > 0 else (q-o, p-o); faces(m or PAINT, [V((a.x, a.y, z0)), V((b.x, b.y, z0)), V((b.x, b.y, z1)), V((a.x, a.y, z1))], [(0, 1, 2, 3)])
        return
    [rod(m or PAINT, V((*p.xy, (z0+z1)/2)), V((*q.xy, (z0+z1)/2)), out*2, z1-z0) for i, (p, q) in enumerate(zip(line, line[1:]+line[:1])) if i not in skip and (p-q).length > .05]
def walled(p, q, z0, z1, hole, mid, hue=None, v=1., seed=1, m=None):
    """An upright wall from `p` to `q` (seen from outside, left to right) with an opening (from, to, foot, head), in metres from `p`."""
    p, q = V((*p, 0)), V((*q, 0)); w = (q-p).length; d = (q-p)/w; a, b, lo, hi = hole; mid = V((*mid, (z0+z1)/2)); r = lambda z: (z-z0)/(z1-z0)
    for u0, u1, h0, h1 in ((0, a, z0, z1), (b, w, z0, z1), (a, b, z0, lo), (a, b, hi, z1)):
        if u1-u0 > .005 and h1-h0 > .005: plate([p+d*u0+UP*h0, p+d*u1+UP*h0, p+d*u1+UP*h1, p+d*u0+UP*h1], V((mid.x, mid.y, (h0+h1)/2)), v, seed, hue, m, (u0/w, u1/w), (r(h0), r(h1)))
def niche(p, q, hole, deep, hue='23282b', v=1., back=None, m=None, more=0.):
    """The space behind such an opening: four sides and a back. `more` lets it run on above and below, out of sight."""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); n = V((-d.y, d.x, 0)); a, b, lo, hi = hole; lo, hi = lo-more, hi+more; F = [p+d*u+UP*h for u, h in ((a, lo), (b, lo), (b, hi), (a, hi))]; K = [f+n*deep for f in F]; c = lin(hue, v)
    for i in range(4): faces(m or COAT, [F[i], F[(i+1) % 4], K[(i+1) % 4], K[i]], [(3, 2, 1, 0)], False, [[x*k for x in c] for k in (.9, .9, .5, .5)])
    faces(m or COAT, K, [(0, 1, 2, 3)], False, [[x*.55 for x in lin(back or hue, v)]]*4)
def sash(p, q, hole, w=.07, hue=None, pane=None, bars=0, out=.03, v=.8):
    """The frame and the clear pane of such an opening."""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); n = V((d.y, -d.x, 0)); a, b, lo, hi = hole; F = [p+d*u+UP*h+n*out*.3 for u, h in ((a, lo), (b, lo), (b, hi), (a, hi))]; tint(v, hue or DARK); [bar(PAINT, x, y, w, out*2+.02) for x, y in zip(F, F[1:]+F[:1])]
    if bars and not far(): [bar(PAINT, F[0].lerp(F[3], i/(bars+1)), F[1].lerp(F[2], i/(bars+1)), w*.6) for i in range(1, bars+1)]
    see(F, pane)
def glare(q, u, w, lean_):
    """A soft slanting light streak on a pane `q` (foot left, foot right, head right, head left, from outside): from the share `u` of its foot, `w` wide, leaning over by `lean_`."""
    if far(): return
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*.004; tint(1.)
    for i in range(4): a, b = u+w*i/8, u+w*(1-i/8); faces(GLARE, [q[0].lerp(q[1], a)+n*(1+i), q[0].lerp(q[1], b)+n*(1+i), q[3].lerp(q[2], b+lean_)+n*(1+i), q[3].lerp(q[2], a+lean_)+n*(1+i)], [(0, 1, 2, 3)])
def inside(a, b, z0, z1, joints_=()):
    """The inside of a sheet wall from `a` to `b` (seen from inside, left to right): it darkens towards the roof; `joints_` are the shares of its width with a joint."""
    Z = [(0, .95), (.30, .62), (.62, .28), (1, .10)]; L = lambda t, h, o=V((0, 0, 0)): V((*a.lerp(b, t).xy, z0+(z1-z0)*h))+o; faces(LIT, [L(t, h) for h, _ in Z for t in (0, 1)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(3)], False, [[k]*3 for _, k in Z for _ in (0, 1)])
    if far() or not joints_: return
    d = (b-a); d.z = 0; w = .018/d.length; n = V((d.y, -d.x, 0)).normalized()*.004; c = lin('23282a')
    for t in joints_: faces(COAT, [L(t-w, 0, n), L(t+w, 0, n), L(t+w, 1, n), L(t-w, 1, n)], [(0, 1, 2, 3)], False, [[x*k for x in c] for k in (1, 1, .4, .4)])
    h = .52; k = .018/(z1-z0); faces(COAT, [L(0, h-k, n), L(1, h-k, n), L(1, h+k, n), L(0, h+k, n)], [(0, 1, 2, 3)], False, [[x*.7 for x in c]]*4)
def see(q, m=None): tint(1.); faces(m or CLEAR, q, [tuple(range(len(q))), tuple(range(len(q)))[::-1]])
def flange_(p, d, r, hue=None, wide=.10, one=False):
    """A bolted joint of a duct: two dark rings."""
    if far() and r < .3: return
    with spot(p, d):
        tint(.85, hue or DARK); m = PAINT if not hue or hue != STEELP else ZINC; rev(m, [(-.055, r-.01), (-.055, r+wide), (.055, r+wide), (.055, r-.01)], 26 if r > .3 else 18)
        near() and [bolts(z, r+wide*.55, max(8, round(r*26)), .05) for z in (-.064, .064)]
flange_ = liquid.fitting(flange_)
def duct(pts, r, bend=None, at=(), ends=(True, True)):
    """A stainless air duct with bolted joints: at its ends and at the places in `at` (point, direction)."""
    pts = [V(p) for p in pts]; pipe(pts, r, STEELP, bend=bend or r*1.6, every=99, ends=False); a, b = (pts[1]-pts[0]).normalized(), (pts[-1]-pts[-2]).normalized()
    ends[0] and flange_(pts[0]+a*.07, a, r); ends[1] and flange_(pts[-1]-b*.07, b, r); [flange_(p, d, r) for p, d in at]
def motor_on(p, d, r, L, hue=None, foot=None, side=1):
    """A lying motor whose shaft end is at `p`; `foot` is the height it stands on."""
    with spot(p, d): motor_up((0, 0), 0., r, L, hue or MOT, side); far() or (tint(.8, STEELP), rev(ZINC, [(-.16, 0), (-.16, r*.34), (.01, r*.34)], 12))
    if foot is not None: p, d = V(p), V(d).normalized(); c = p+d*L*.5; x = abs(d.x) > .5; tint(.75, DARKP); box(PAINT, (c.x, c.y, (foot+p.z-r*.8)/2), (L*.75 if x else r*1.5, r*1.5 if x else L*.75, max(.03, p.z-r*.8-foot)))
def plinth(x0, x1, y0, y1, z, v=.80):
    """A block of pale concrete with its edges taken off and two joints."""
    if far(): tint(v); return block(x0, x1, y0, y1, T, z, CON)
    c = .05; P_ = [(x, y, h) for h, q in ((T, 0), (z-c, 0), (z, c)) for x, y in ((x0+q, y0+q), (x1-q, y0+q), (x1-q, y1-q), (x0+q, y1-q))]; K = [[v*k*x for x in (1, .985, .955)] for k in (.72, 1., 1.1) for _ in range(4)]
    faces(CON, P_, [(4*j+i, 4*j+(i+1) % 4, 4*j+4+(i+1) % 4, 4*j+4+i) for j in (0, 1) for i in range(4)]+[(8, 9, 10, 11)], False, K)
def grating(x0, x1, y0, y1, z, t=.06):
    tint(.62, P2('565b5d', '8b8e8d')); block(x0, x1, y0, y1, z-t, z, COAT); tint(.85, FRAME)
    if far(): return
    [bar(METAL, a, b, .05, .16) for a, b in (((x0, y0, z-.06), (x1, y0, z-.06)), ((x1, y0, z-.06), (x1, y1, z-.06)), ((x1, y1, z-.06), (x0, y1, z-.06)), ((x0, y1, z-.06), (x0, y0, z-.06)))]
    if near(): tint(.40, P2('565b5d', '8b8e8d')); n = round((x1-x0)/.32); [bar(COAT, (x0+(x1-x0)*i/n, y0+.04, z+.002), (x0+(x1-x0)*i/n, y1-.04, z+.002), .045, .012) for i in range(1, n)]
def louvres(p, q, z0, z1, n, hue=None, slat=None, deep=.05):
    """Broad slats over a dark opening, set in front of the wall from `p` to `q`."""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); o = V((d.y, -d.x, 0)); F = [p+UP*z0, q+UP*z0, q+UP*z1, p+UP*z1]; faces(COAT, [f+o*.012 for f in F], [(0, 1, 2, 3)], False, [lin('16191a')]*4); tint(.8, hue or DARK); [bar(PAINT, a+o*.02, b+o*.02, .07) for a, b in zip(F, F[1:]+F[:1])]
    k = n if not far() else max(2, n//3); h = (z1-z0)/k; tint(.9, slat or STEELP)
    for i in range(k): z = z0+h*(i+.5); u, w = p+o*.015, q+o*.015; g.hexa(COAT, [a+UP*(z+b)+o*c for a in (u, w) for b, c in ((h*.18, 0), (h*.18+.02, 0), (-h*.34+.02, deep), (-h*.34, deep))])
def knobs(P_, s, m=None):
    """Low rivets at single places on the shell."""
    F = []; Q = []
    for p in P_: u = V((p.x, p.y, 0)).normalized(); w = V((-u.y, u.x, 0)); n = len(Q); Q += [p+(w*a+UP*b)*s*.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[p+u*s*.24]; F += [(n+j, n+(j+1) % 4, n+4) for j in range(4)]
    faces(m or SHELL, Q, F)
def lath(m, a, z0, z1, r0, r1, w):
    """A flat strip along the drum at the angle `a`, from the radius r0 to r1."""
    u, s = polar(1, a), polar(1, a+math.pi/2); g.hexa(m, [u*r+s*w*k+UP*z for z in (z0, z1) for r, k in ((r0, -.5), (r0, .5), (r1, .5), (r1, -.5))])


# ------------------------------------------------------------------ granules
TILE = 1.25                                           # metres of heap on one side of the picture
def paint_granules(path, bumps):
    """Round white grains lying close together, and the same as bumps. One stands exactly in the middle: the loose grains take their colour from it."""
    import numpy as np
    n = 512; e = np.random.default_rng(7); H = np.full((n, n), -1.); C = np.zeros((n, n)); S_ = [(.5, .5, .042, .02)]
    for _ in range(9000):
        x, y, r = e.random(), e.random(), e.uniform(.022, .036)
        if all(((abs(x-a)-round(abs(x-a)))**2+(abs(y-b)-round(abs(y-b)))**2)**.5 > .66*(r+q) for a, b, q, _ in S_): S_.append((x, y, r, e.uniform(-.006, .012)))
    ys, xs = np.meshgrid((np.arange(n)+.5)/n, (np.arange(n)+.5)/n, indexing='ij')
    for x, y, r, z in S_:
        dx, dy = xs-x, ys-y; dx, dy = dx-np.round(dx), dy-np.round(dy); q = r*r-dx*dx-dy*dy; h = np.where(q > 0, z+np.sqrt(np.maximum(q, 0)), -1.); up = h > H; k = np.sqrt(np.maximum(q, 0))/r; C = np.where(up, .60+.40*k**.9, C); H = np.where(up, h, H)
    C = np.where(H < 0, .40, C); H = np.maximum(H, 0); tint_ = np.array([1., .975, .925]); write_png(path, C[..., None]*tint_*.985+.0)
    gx, gy = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*n/2, (np.roll(H, -1, 0)-np.roll(H, 1, 0))*n/2; q = np.stack([-np.clip(gx, -1.4, 1.4)*.8, np.clip(gy, -1.4, 1.4)*.8, np.ones_like(gx)], -1); write_png(bumps, q/np.linalg.norm(q, axis=-1, keepdims=True)*.5+.5)
WHITE_ = .80                                          # how white the grains are; full white burns out in the sun
def sheet_of(rows, shade, uv, close=False, m=None):
    """A sheet of granules from rows of points; `shade(j, i)` darkens it, `uv(j, i, p)` gives metres."""
    w = len(rows[0]); n = len(rows); faces(m or GRAIN_, [p for r in rows for p in r], [(j*w+i, j*w+(i+1) % w, (j+1)*w+(i+1) % w, (j+1)*w+i) for j in range(n-1) for i in range(w if close else w-1)], True, [[WHITE_*shade(j, i)]*3 for j in range(n) for i in range(w)], [tuple(c/TILE for c in uv(j, i, p)) for j, r in enumerate(rows) for i, p in enumerate(r)])
HEAP = (14.46, 3.98, 2.57, .80)                       # its tip, 10 cm below the drum's lip, and how steep it falls away
MOUTH = (14.35, 14.95, 1.18)                          # the hopper's outlet, from x to x, and its height
def heap_z(x, y): d = math.hypot(x-HEAP[0], y-HEAP[1]); return HEAP[2]-HEAP[3]*(math.hypot(d, .14)-.14)
def hood_line(z, i=0.): return outline(13.35, 15.6, 1.55-HW, 5.45+HW, (.2, .5, .5, .04), z, i)
def hopper_rows():
    """The hopper under the glass hood: eight sides at its rim, a slot at its foot."""
    k = P2(2.55, 2.45); return hood_line(2.15, .10), outline(MOUTH[0], MOUTH[1], k, 7-k, .05, MOUTH[2])
def in_hopper(p, gap=.012):
    """Inside the hopper's dark inner faces, whichever way each of its bent sides is cut into triangles."""
    top, low = hopper_rows(); mid = V((14.65, 3.5, 0))
    if p.z > top[0].z: return all((b-a).cross(p-a).z > 0 for a, b in zip(top, top[1:]+top[:1]))
    for i in range(8):
        a, b, c, d = low[i], low[(i+1) % 8], top[(i+1) % 8], top[i]
        for u, v, w in ((a, b, c), (a, c, d), (a, b, d), (b, c, d)):
            n = (v-u).cross(w-u).normalized(); n = n if n.dot(mid+UP*p.z-u) > 0 else -n
            if n.dot(p-u) < gap: return False
    return True
def grains_(P_, r, seed, v=1.): grains(P_, r, seed, v*WHITE_*1.05, GRAIN_)
def pile(seed=5):
    """The heap in the hopper: it runs down to where it meets the steel slopes, which stay in sight round it."""
    e = random.Random(seed); n, k = (40, 9) if near() else (20, 5) if not far() else (12, 3); foot = []; x, y = HEAP[:2]
    for i in range(n):
        u = polar(1, math.tau*i/n); lo, hi = .1, 2.2
        for _ in range(14): d = (lo+hi)/2; q = V((x, y, 0))+u*d; q.z = heap_z(q.x, q.y); lo, hi = (d, hi) if in_hopper(q) else (lo, d)
        foot.append((u, lo))
    rows = [[V((x+u.x*d*(1-j/k), y+u.y*d*(1-j/k), heap_z(x+u.x*d*(1-j/k), y+u.y*d*(1-j/k))+(e.uniform(-.024, .024) if near() and 0 < j < k else 0))) for u, d in foot] for j in range(k+1)]
    sheet_of(rows, lambda j, i: .82+.18*j/k, lambda j, i, p: (p.x*1.13, p.y*1.13), True); return foot
REPOSE, FILL = math.radians(-55), 56.                 # the way the bed lies in the drum: low on the north side; half the arc it covers at the lip, about a fifth of the circle
def bed_top(rb, f, d, w=0.):
    """A point of the bed's surface at the share `f` from its low to its high side, `d` metres behind the lip. Behind the lip it sinks away."""
    ph = math.radians(FILL-14*min(1, d/.9)); s = 1-d/L_; a, b = REPOSE-ph, REPOSE+ph; out = ring_at(0, REPOSE+math.pi, 1.)-AX(0); return ring_at(s, a, rb).lerp(ring_at(s, b, rb), f)+out*(.07*math.sin(math.tau*(f-.5))*min(1, 4*f*(1-f))+w)
def bed_front(f): return .05+.22*f**1.3
def bed_(rb):
    """What rolls in the drum, seen from the mouth: a leaning bed that is white at the lip and lost in the dark half a metre behind it."""
    e = random.Random(3); nf, ns, ng = (14, 9, 4) if near() else (7, 5, 2) if not far() else (4, 3, 1); back = 3.2; rough = lambda: e.uniform(-.016, .016) if near() else 0.; dep = lambda j: (j/ns)**2
    rows = [[bed_top(rb, i/nf, bed_front(i/nf)+(back-bed_front(i/nf))*dep(j), rough() if 0 < i < nf else 0) for i in range(nf+1)] for j in range(ns+1)]; sheet_of(rows, lambda j, i: 1.1*math.exp(-((back*dep(j))/.30)**1.3), lambda j, i, p: ((p.y-3.5)*1.2, (1-(p-AX(0)).dot(U_))), m=DEEP)
    ph = math.radians(FILL); low = [rows[0][i].lerp(ring_at(1-.012/L_, REPOSE-ph+2*ph*i/nf, rb), 1) for i in range(nf+1)]; F = [[rows[0][i].lerp(low[i], j/ng)+(U_*rough() if 0 < j < ng else V((0, 0, 0))) for i in range(nf+1)] for j in range(ng+1)]; sheet_of(F[::-1], lambda j, i: .90+.10*j/ng, lambda j, i, p: (p.y, p.z))


# ------------------------------------------------------------------ the drum and what carries it
def drum():
    """Everything that turns, round its own axis from the high end (z 0) to the lip (z L_). Its light is real, not painted: painted bands would turn with it."""
    c = lin(DRUM); s_ = lambda *q: [L_*x for x in q]; STEEL_, GREY_ = P2('9b9a96', 'a8a7a3'), P2('b3b1aa', 'c3c2bd')
    for a, b, k in ((0, .35, .985), (.35, .65, 1.), (.65, 1, .975)): smooth(SHELL, [(L_*a, R), (L_*b, R)], 76, lambda *_: [x*k for x in c])
    def ring(s, w, h, hue, m=SLEEK, v=1., n=68): z = L_*s; tint(v, hue); rev(m, [(z-w, R-.01), (z-w, R+h), (z+w, R+h), (z+w, R-.01)][far():4-far()], n)
    for s, w in ((.015, .10), (.985, .10), (.35, .05), (.65, .05)): ring(s, w, .05, STEEL_, v=.9); near() and w < .1 and bolts(L_*s, R+.052, 30, .05, None, 0., 0)
    for s in (.2, .8):          # two steel tyres on a base band, held by lugs on both sides
        ring(s, .45, .05, P2('3f4345', '2d3133')); z = L_*s; tint(1., P2('313537', '24282a')); rev(SLEEK, [(z-.25, R+.04), (z-.25, R+.19), (z-.22, R+.22), (z+.22, R+.22), (z+.25, R+.19), (z+.25, R+.04)], 76); tint(1., P2('54585a', '3b4042')); near() and rev(SLEEK, [(z-.17, R+.2215), (z+.17, R+.2215)], 76)
        far() or (tint(1., P2('8d8c87', '7d807f')), [lath(SLEEK, math.tau*(k+.5)/18, z+o*.30-.05, z+o*.30+.05, R+.03, R+.11, .10) for k in range(18) for o in (-1, 1)])
    z = L_*.5; gear(RP-.058, RG, R-.01, TEETH, z-.17, z+.17, math.radians(215), P2('26292b', '212427'), P2('83888a', '7b8082'), LIT); tint(1., P2('2d3032', '26292b')); rev(SLEEK, [(z-.30, R-.01), (z-.30, R+.07), (z-.17, R+.10)], 72); rev(SLEEK, [(z+.17, R+.10), (z+.30, R+.07), (z+.30, R-.01)], 72); near() and [bolts(z+o*.235, R+.087, 40, .05, PAINT, 0., 0) for o in (-1, 1)]
    if not far():               # bolted seams between the bands, set off from one course to the next; they show that the drum turns
        for j, (a, b) in enumerate(((.027, .152), (.248, .343), (.357, .467), (.533, .643), (.657, .752), (.848, .973))):
            for k in range(6): a_ = math.tau*(k+.5*(j % 2))/6; tint(.92, GREY_); lath(SHELL, a_, L_*a, L_*b, R-.01, R+.014, .10); tint(.7, STEEL_); near() and knobs([polar(R+.014, a_, L_*a+.10+(L_*(b-a)-.20)*i/5) for i in range(6)], .045)
    for j, s in enumerate((.30, .42, .628, .70)):       # knockers keep the wall clean
        for k in range(8):
            with spot(polar(R-.01, math.tau*(k+.25+.5*(j % 2))/8, L_*s), polar(1, math.tau*(k+.25+.5*(j % 2))/8)):
                if far(): tint(1., '484c4e'); faces(PAINT, [polar(.16, math.tau*(i+.5)/8, .15) for i in range(8)], [tuple(range(8))]); continue
                tint(1., '6f7374'); rev(SLEEK, [(.0, .17), (.05, .16), (.06, .11)], 10); tint(1., '3c4042'); rev(SLEEK, [(.05, .11), (.11, .15), (.18, .145), (.21, .10)], 10); tint(1., '8b8e8e'); faces(SLEEK, [polar(.10, math.tau*i/8, .21) for i in range(8)], [tuple(range(8))])
    # The mouth: a bright lip, the dark inside with its lifters.
    tint(1., 'c9c6bf'); rev(SLEEK, [(L_-.045, R), (L_-.045, R+.03), (L_-.01, R+.03), (L_, R+.02), (L_, R-.075), (L_-.012, R-.085), (L_-.10, R-.085)], 76); d = [[k]*3 for k in (.30, .12, .04, .02, .01, .01)]; rev(LIT, [(L_-.05, R-.072), (L_-.7, R-.072), (L_-1.9, R-.072), (L_-3.4, R-.072), (L_*.09, R-.072), (L_*.09, 0)], 48, d)
    for k in range(10 if not far() else 5): a = math.tau*(k+.3)/(10 if not far() else 5); [(tint(v, '8a8781'), lath(COAT, a, L_-p, L_-q, R-.19, R-.07, .035)) for p, q, v in ((.80, .14, .55), (1.7, .80, .16), (3.0, 1.7, .03))[:3 if near() else 2]]
    tint(.6, STEEL_); rev(SLEEK, [(.05, R-.07), (.05, R-.2), (0, R-.2), (0, R)], 48)       # the raised ring at the high end keeps the bed from running back
def pinion_at():
    d = RP*(1+PIN/TEETH)+.004; return ring_at(.5, math.radians(215), d)
def pinion():
    r = RP*PIN/TEETH; gear(r-.058, r+.045, .06, PIN, -.20, .20, math.radians(35)+math.pi/PIN, P2('2b2f31', '272b2d'), '878c8e', LIT); tint(1., '8d8c88'); rev(SLEEK, [(-.42, 0), (-.42, .08), (.50, .08), (.50, 0)], 16); tint(1., '55595a'); rev(SLEEK, [(.20, .17), (.27, .17), (.27, .08)], 18); rev(SLEEK, [(-.27, .08), (-.27, .17), (-.20, .17)], 18); near() and bolts(.265, .13, 6, .035)
def roller(q, z):
    """One roller between its two bearing blocks."""
    with spot(q, U_): tint(1., P2('2b2e30', '4b4f51')); rev(SLEEK, [(-.32, 0), (-.32, .33), (-.28, .37), (.28, .37), (.32, .33), (.32, 0)], 26); tint(1., P2('4c5052', '777a7a')); near() and rev(SLEEK, [(-.20, .3715), (.20, .3715)], 26); tint(1., '9b9a96'); rev(SLEEK, [(-.54, 0), (-.54, .085), (.54, .085), (.54, 0)], 10)
    for k in (-.44, .44):
        c = q+U_*k; tint(.95, DARK); g.hexa(PAINT, [V((c.x+s*.07, c.y+a, h)) for s in (-1, 1) for a, h in ((-.27, z), (.27, z), (.17, c.z+.05), (-.17, c.z+.05))])
        with spot(c, U_): far() or rev(PAINT, [(-.085, 0), (-.085, .17), (.085, .17), (.085, 0)], 14); near() and bolts(math.copysign(.09, k), .12, 5, .035)
def pedestal(x0, x1, y0, y1, z0, z1, hatch=False):
    """G2: a closed steel pedestal under the rollers, in the light of the lamps above the glass: bright at its head, dark at its foot."""
    c = lin('bdb8ac'); rows = [(z0, .10), (z0+(z1-z0)*.45, .34), (z1, .95)]
    for a, b, k in (((x0, y0), (x1, y0), 1.), ((x1, y0), (x1, y1), .50), ((x0, y1), (x0, y0), .60)): faces(COAT, [(*p, z) for z, _ in rows for p in (a, b)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in (0, 1)], False, [[v*w*k for v in c] for _, w in rows for _ in (0, 1)])
    tint(.8, 'bdb8ac'); faces(COAT, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 2, 3)]); tint(.55, DARK); far() or (block(x0-.05, x1+.05, y0-.04, y0+.3, z0, z0+.08, PAINT), hatch and block((x0+x1)/2-.22, (x0+x1)/2+.22, y0-.02, y0+.02, z0+.35, z1-.30, PAINT))
def cradle():
    """Two pairs of rollers under the tyres, two thrust rollers beside the lower one, and the drive."""
    for s in (.2, .8):
        p = AX(s); d = R+.22+.375; y, z = d*math.sin(math.radians(33)), p.z-d*math.cos(math.radians(33)); f = z-.52
        if not TWO: plinth(p.x-.68, p.x+.68, 1.72, 5.28, f-.14)
        else: pedestal(p.x-.50, p.x+.50, 1.80, 5.10, .52, f-.14, True)
        tint(.85, FRAME if not TWO else DARK); block(p.x-.58, p.x+.58, 1.82, 5.18, f-.14, f, PAINT); near() and [box(IRON, (p.x+a, 3.5+b, f+.02), (.07, .07, .05)) for a in (-.52, .52) for b in (-1.58, -.62, .62, 1.58)]
        [roller(V((p.x, 3.5+t*y, z)), f) for t in (-1, 1)]
    p = AX(.8); q = ring_at(.8, -math.pi/2, R+.22); z = p.z-(R+.595)*math.cos(math.radians(33))-.52
    for k in (-.47, .47):        # they keep the drum from sliding down
        with here(q.x+k, 3.5): tint(1., P2('3b3f41', '5b6062')); rev(SLEEK, [(q.z-.17, 0), (q.z-.17, .19), (q.z-.15, .205), (q.z+.025, .205), (q.z+.045, .19), (q.z+.045, 0)], 24); tint(1., '9b9a96'); rev(SLEEK, [(z, .07), (q.z-.1, .07)], 12); tint(.9, DARK); rev(PAINT, [(z, .19), (z+.05, .19), (z+.09, .12), (q.z-.21, .12), (q.z-.21, 0)], 18)
    drive()
    if TWO: casing2()
def drive():
    """Bearing, gearbox and motor in line with the pinion."""
    q = pinion_at(); x, y, z = q; tint(.95, DARK); f = z-.50
    if not TWO: plinth(x-.70, x+2.30, y-.62, y+.52, f-.10)
    else: [pedestal(x+a, x+b, y-.02, y+.28, .52, f-.32) for a, b in ((-.52, .06), (1.50, 2.08))]; tint(.75, 'bdb8ac'); block(x-.56, x+2.13, y-.33, y+.30, f-.32, f-.10, COAT)
    tint(.85, FRAME if not TWO else DARK); block(x-.62, x+2.20, y-.40, y+.38, f-.10, f, PAINT); tint(.95, DARK)
    for k in (-.41,): g.hexa(PAINT, [V((x+k+s*.09, y+a, h)) for s in (-1, 1) for a, h in ((-.27, f), (.27, f), (.18, z+.05), (-.18, z+.05))]); [rev_at((x+k, y, z), (1, 0, 0), [(-.10, 0), (-.10, .18), (.10, .18), (.10, 0)], 18)]
    a, b = y-P2(.40, .30), y+P2(.31, .24); soft(x+.40, x+.97, a, b, .06, [(f, 0), (z+P2(.34, .20), 0)], COAT, P2('4a5053', 'a3a5a1'), 1., None, .05); tint(.7, P2('4a5053', 'a3a5a1')); far() or [block(x+.38, x+.99, a-.02, b+.02, h, h+.05, COAT) for h in (z-.03,)]; near() and [box(IRON, (x+.46+.15*i, a-.03, z+.0), (.04, .03, .09)) for i in range(4)]
    motor_on((x+1.10, y-.09, z-.1), (1, 0, 0), .34, .86, None, f, -1)
def rev_at(p, d, prof, n):
    with spot(p, d): rev(PAINT, prof, n)
def casing2():
    """G2: a low case round the cradle. Behind its band of glass stand the pedestals and the bearings' oil unit in lamplight; over both roller stations its head is open, so that tyres and rollers
    are in plain sight; the drive has a cover in two halves with a slot for the gear ring."""
    x0, x1, y0, y1 = 4.35, 12.95, 1., 5.6; zg, zt, za = 2.7, 3.35, 1.25; hue = 'a5a39c'; mid = V(((x0+x1)/2, 3.3, 1.6)); n = 6; X = [x0+(x1-x0)*i/n for i in range(n+1)]; g0, g1 = 8.30, 9.05; HEAD = ((6.52, 7.92),)
    for a, b in zip(X, X[1:]):      # foot and back in fitted panels
        plate([(a, y0, .50), (b, y0, .50), (b, y0, za), (a, y0, za)], V((mid.x, y0+1, .9)), 1., 1, hue); plate([(a, y1, .50), (b, y1, .50), (b, y1, zt-.06), (a, y1, zt-.06)], V((mid.x, y1-1, 2.)), 1., 1, hue)
    for u, v in HEAD:               # the head, closed all round
        plate([(u, y0, zg), (v, y0, zg), (v, y0+.20, zt), (u, y0+.20, zt)], V((mid.x, y0+1, 2.)), 1.06, 1, hue); tint(1., hue); block(u, v, y0+.20, y0+.55, zt-.03, zt, COAT); c = lin(hue, .75)
        P_ = [(x, y, z) for x in (u, v) for y, z in ((y0, zg), (y0+.55, zg), (y0+.55, zt-.02), (y0+.20, zt-.02))]; faces(COAT, P_, [(3, 2, 1, 0), (4, 5, 6, 7), (1, 2, 6, 5), (0, 1, 5, 4)], False, [c]*8); faces(LAMP, [(u+.06, y0+.40, zg-.01), (v-.06, y0+.40, zg-.01), (v-.06, y0+.50, zg-.01), (u+.06, y0+.50, zg-.01)], [(3, 2, 1, 0)])
    tint(.4, '4a4e50'); far() or [bar(PAINT, p, q, .016, .012) for x in X[1:-1] for p, q in [((x, y0-.001, .5), (x, y0-.001, za)), ((x, y1+.001, .5), (x, y1+.001, zt-.06))]+([((x, y0-.002, zg), (x, y0+.198, zt))] if any(u < x < v for u, v in HEAD) else [])]
    tint(.8, DARK); [block(x0+.02, x1-.02, y+s*.03-.02, y+s*.03+.02, T, .50, PAINT) for y, s in ((y0, 1), (y1, -1))]; [block(x+s*.03-.02, x+s*.03+.02, y0+.03, y1-.03, T, .50, PAINT) for x, s in ((x0, 1), (x1, -1))]
    for x, s in ((x0, 1), (x1, -1)): plate([(x, y0, .5), (x, y1, .5), (x, y1, zg-.15), (x, y0, zg-.15)], V((x+s, 3.3, 1.5)), .95, 1, hue); tint(.8, hue); bar(COAT, (x+s*.03, y0, zg-.16), (x+s*.03, y1, zg-.16), .10)
    tint(1., hue); block(x0, x1, y1-.40, y1-.01, zt-.09, zt-.06, COAT); tint(.6, hue); block(x0+.02, x1-.02, y1-.40, y1-.37, .5, zt-.09, COAT)
    tint(.75, STEELP); [bar(STAINLESS, (x0, y0+.02, z), (x1, y0+.02, z), .07, .06) for z in (za, zg)]; [bar(STAINLESS, (x, y0+.02, za), (x, y0+.02, zg), .06) for x in X]; see([(x0, y0+.03, za), (x1, y0+.03, za), (x1, y0+.03, zg), (x0, y0+.03, zg)])
    [glare([(a, y0-.004, za+.03), (b, y0-.004, za+.03), (b, y0-.004, zg-.03), (a, y0-.004, zg-.03)], .08, .30, .42) for a, b in (X[0:2], X[2:4], X[4:6])]
    w0, w1, yb = x0+.05, x1-.05, y1-.42; q = lambda *k: [[v]*3 for v in k]      # dark floor and walls
    faces(LIT, [(w0, y0+.05, .52), (w1, y0+.05, .52), (w1, yb, .52), (w0, yb, .52)], [(0, 1, 2, 3)], False, q(.24, .24, .04, .04)); faces(LIT, [(w0, yb, .5), (w1, yb, .5), (w1, yb, zt-.12), (w0, yb, zt-.12)], [(0, 1, 2, 3)], False, q(.07, .07, .18, .18)); [faces(LIT, [(x, y0+.05, .5), (x, yb, .5), (x, yb, zg-.2), (x, y0+.05, zg-.2)], [(0, 1, 2, 3)[::s]], False, q(.08, .04, .07, .20)) for x, s in ((w0, -1), (w1, 1))]
    oil(); q = pinion_at().z
    for a, b, k, h, i in ((7.84, g0, .06, .06, .06), (g1, 10.98, .14, .20, .20)):
        housing(a, b, .96, 1.69, k, [(zg-.06, 0), (q+.25, 0), (q+.25+h, i)], None, 1.05, round(a)); w = b-a-.24; louvres((a+.12, .96), (b-.12, .96), zg+.10, q+.16, 4, STEELP, 'a5a29d', .035)
    tint(.7, STEELP); block(g0, g1, 1.0, 1.04, zg-.02, q+.10, ZINC)
def oil():
    """The oil unit for the bearings, between the west pedestal and the drive: a tank with pump, motor and filter, and a pipe to each pair of rollers."""
    a, b, y0, y1 = 6.72, 7.86, 1.36, 2.02; tint(.6, DARK); block(a+.04, b-.04, y0+.04, y1-.04, .52, .62, PAINT); housing(a, b, y0, y1, .06, [(.62, 0), (1.12, 0), (1.17, .03)], CASE, .85)
    motor_on((7.18, 1.60, 1.34), (-1, 0, 0), .13, .30, None, 1.17); tint(.85, DARK); far() or block(7.18, 7.40, 1.50, 1.70, 1.17, 1.44, PAINT)
    with here(7.62, 1.62): tint(.85, STEELP); rev(ZINC, [(1.17, .10), (1.62, .10), (1.66, .07), (1.66, 0)], 14)
    y = 1.93; pipe([(7.50, y, 1.12), (7.50, y, 1.74), (6.28, y, 1.74)], .04, STEELP, ends=False); pipe([(7.72, y, 1.12), (7.72, y, 1.45), (7.72, 2.16, 1.45), (11.17, 2.16, 1.45)], .04, STEELP, bend=.09, ends=False); far() or prop(9.4, 2.16, .52, 1.42, .06)


# ------------------------------------------------------------------ the two hoods
def holed(x, ya, yb, za, zb, rh, out, v=1., seed=1, hue=None, m=None):
    """An upright wall across the plot with the round hole for the drum."""
    n = 60 if near() else 32 if not far() else 16; cz = AX((x-A.x)/(B.x-A.x)).z; at = sorted([math.tau*(i+.5)/n for i in range(n)]+[math.atan2(z-cz, y-3.5) % math.tau for y in (ya, yb) for z in (za, zb)]); H, E_ = [], []
    for a in at: c, e = math.cos(a), math.sin(a); f = min(((yb if c > 0 else ya)-3.5)/(c or 1e-9), ((zb if e > 0 else za)-cz)/(e or 1e-9)); H.append(V((x, 3.5+rh*c, cz+rh*e))); E_.append(V((x, 3.5+f*c, cz+f*e)))
    k = len(at); base = lin(hue or STEEL, v*(1. if hue else .62*1.5)); C = lambda p: [q*(tone((p.y-ya)/(yb-ya), seed)*(.80+.34*(p.z-za)/(zb-za)) if not hue else 1.2-1.05*(p.z-za)/(zb-za)) for q in base]; F = [(i, k+i, k+(i+1) % k, (i+1) % k) for i in range(k)]
    faces(m or STAINLESS, H+E_, F if out > 0 else [f[::-1] for f in F], False, [C(p) for p in H+E_])
def seal(z0, z1, lip):
    """The standing ring that closes a hood round the drum, 5 cm off the seam rib, with a soft lip on the side `lip`."""
    with spot(A, U_):
        tint(.95, DARK); rev(PAINT, [(z0, R+.105), (z0, R+.32), (z1, R+.32), (z1, R+.105), (z0, R+.105)], 56); tint(.55, '26282a'); z = z1 if lip > 0 else z0; q = [(z-.02*lip, R+.13), (z+.05*lip, R+.062), (z+.065*lip, R+.066), (z+.01*lip, R+.15)]; far() or rev(BLACK, q[:2] if lip < 0 else q[:2][::-1], 56)
        tint(.8, STEELP); near() and bolts(z+.012*lip, R+.245, 28, .06, None, 0., lip)
def hoods():
    west_hood(); east_hood()
def west_hood():
    x0, x1, y0, y1 = 1.95, 4.15, 1.55-HW, 5.45+HW; zt = P2(7.3, 7.7); K = (.5, .2, .2, .2); LV = [(2.45, .45), (3.0, 0), (zt-.45, 0), (zt, .35)]; rows = housing(x0, x1, y0, y1, K, LV, None, 1., 2, ((1, 2), (1, 0)), True, True)
    p, q = rows[1][0].xy, rows[1][1].xy; hole = (.15, 1.15, 4.15, 5.75); walled(p, q, 3.0, zt-.45, hole, (3.05, 3.5), None, 1., 2); niche(p, q, hole, .55, '3a4245', 1., '20262a'); sash(p, q, hole, .10, None, None, 0, .05)
    if not far(): tint(.9, STEELP); [box(ZINC, (x0+K[0]+.13, y0-.075, z), (.10, .08, .16)) for z in (4.45, 5.45)]; bar(ZINC, (x0+K[0]+1.17, y0-.11, 4.8), (x0+K[0]+1.17, y0-.11, 5.1), .035); tint(.7, STEELP); [bar(ZINC, (x0+K[0]+.65+t, y0+.44, 5.77), (x0+K[0]+.65+t, y0+.30, 4.95), .05) for t in (-.25, 0, .25)]      # lances behind the pane
    holed(x1, y0+.2, y1-.2, 3.0, zt-.45, R+.11, 1, 1., 5); belt(rows[1], 2.95, 3.06, .03, STEELP, .7, (2,), ZINC); belt(rows[2], zt-.50, zt-.40, .035, None, .8); seal(.02, .36, 1)
    if not far(): tint(.55, STEELP); [bar(ZINC, (x, y0-.008, 3.06), (x, y0-.008, zt-.5), .025, .02) for x in (3.72,)]; [bar(ZINC, (x0-.008, y, 3.06), (x0-.008, y, zt-.5), .02, .025) for y in (2.9, 4.2)]; [bar(ZINC, (x, y1+.008, 3.06), (x, y1+.008, zt-.5), .025, .02) for x in (3.1,)]
    [post(x, y, 2.86, .18) for x in (2.45, 3.7) for y in (y0+.5, y1-.5)]; [girt((x, y0+.5, 1.0), (x, y1-.5, 1.0), .09) for x in (2.45,)]; far() or [girt((2.45, y, .5), (3.7, y, 2.2), .07) for y in (y0+.5,)]
    with here(3.05, 3.5): tint(.75, STEELP); rev(ZINC, [(zt-.02, P2(.62, .70)), (zt+.05, P2(.62, .70)), (zt+.07, P2(.44, .50))], 32); near() and bolts(zt+.06, P2(.56, .63), 18, .05)
    # Inside: the way back for small grains goes on into the drum's high end. In the floor a slide lets spills out into a closed barrel.
    a, b = P2(((2.6, 5.4, 5.65), (3.98, 4.15, 3.72)), ((2.6, 5.6, 6.0), (3.98, 4.25, 4.05))); near() and (tint(.5, STEELP), tube(ZINC, [a, b], P2(.13, .16), 10))
    tint(.8, STEELP); tube(ZINC, [(3.1, 3.5, 2.50), (3.1, 3.5, 1.42)], .14, 14); tint(.7, DARK); far() or box(PAINT, (3.1, 3.5, 2.12), (.42, .36, .09)); tint(.9, GREYP); r = .30
    with here(3.1, 3.5): rev(COAT, [(T, r), (1.30, r), (1.33, r+.02), (1.40, r+.02), (1.42, r-.05), (1.42, 0)], 24); tint(.6, GREYP); far() or [rev(COAT, [(z-.025, r), (z, r+.025), (z+.025, r)], 24) for z in (.55, .95)]
def east_hood():
    x0, x1, y0, y1 = 13.35, 15.6, 1.55-HW, 5.45+HW; zt = P2(6.6, 7.05); zg = 2.5; ze = zt-.65; K = (.2, .5, .5, .04); fr = P2(DARK, '8e908e'); fm = P2(PAINT, STAINLESS); O = outline(x0, x1, y0, y1, K, 0.); mid = V(((x0+x1)/2, 3.5, 4.))
    housing(x0, x1, y0, y1, K, [(2.15, .10), (2.3, 0), (zg, 0)], None, 1., 4, (), False); housing(x0, x1, y0, y1, K, [(ze, 0), (zt-.45, 0), (zt, .45)], None, 1.05, 7); up = lambda p, z: V((p.x, p.y, z)); inn = [p+(V((mid.x, mid.y, 0))-p).normalized()*.05 for p in O]
    GLASS = (0, 1, 2, 7)
    for i in range(8):
        a, b = O[i], O[(i+1) % 8]; c, d = inn[i], inn[(i+1) % 8]
        tint(.8, fr); faces(COAT, [up(a, zg), up(b, zg), up(d, zg), up(c, zg)], [(0, 1, 2, 3)]); faces(COAT, [up(c, zg), up(d, zg), *(hopper_rows()[0][k % 8] for k in (i+1, i))], [(0, 1, 2, 3)[::-1]], False, [lin('70757a', k) for k in (.55, .55, .32, .32)])       # sill, and the hopper's rim inside
        if i == 6: continue
        if i in GLASS: q = [up(a.lerp(c, .4), zg), up(b.lerp(d, .4), zg), up(b.lerp(d, .4), ze), up(a.lerp(c, .4), ze)]; see(q); glare(q, *{0: (.10, .17, .30), 1: (.16, .30, .40)}[i]) if i < 2 else None
        else: plate([up(a, zg), up(b, zg), up(b, ze), up(a, ze)], mid, 1., 11+i); inside(d, c, zg, ze, (.34, .66) if i == 4 else ())
    holed(x0, O[7].y, O[6].y, zg, ze, R+.11, -1, 1., 9); holed(x0+.03, O[7].y, O[6].y, zg, ze, R+.11, 1, 1., 9, '9aa0a2', LIT); faces(LIT, [up(p, ze+.02) for p in inn], [tuple(range(8))[::-1]], False, [[.16]*3]*8)
    tint(.9, fr); w = .085 if not far() else .11
    for i, p in enumerate(O):
        if i != 6: bar(fm, up(p, zg-.04), up(p, ze+.04), w)
        q = O[(i+1) % 8]
        if (q-p).length > .1 and i != 6: [bar(fm, up(p, z), up(q, z), w, .09) for z in (zg, ze)]
        if i in (0, 2) and not far(): bar(fm, up(p.lerp(q, .5), zg), up(p.lerp(q, .5), ze), .06)
    seal(L_-.45, L_-.22, -1); tint(1.); [faces(LAMP, [(a, y, ze-.0), (b, y, ze-.0), (b, y+.09, ze-.0), (a, y+.09, ze-.0)], [(3, 2, 1, 0)]) for a, b, y in ((13.75, 15.0, y0+.30), (13.75, 15.0, y1-.60))]
    # The square neck for the hot air, with its grille inside; it stands clear of the tower's post.
    n0, n1, z0, z1 = 13.27, 14.33, 3.33, 4.47; ya, yb = y1, y1+.45; [plate([(a[0], a[1], a[2]), (b[0], b[1], b[2]), (c[0], c[1], c[2]), (d[0], d[1], d[2])], V((13.8, ya+.2, 3.9)), .95, s) for a, b, c, d, s in (((n0, yb, z0), (n0, ya, z0), (n0, ya, z1), (n0, yb, z1), 1), ((n1, ya, z0), (n1, yb, z0), (n1, yb, z1), (n1, ya, z1), 2), ((n0, ya, z1), (n1, ya, z1), (n1, yb, z1), (n0, yb, z1), 3), ((n0, ya, z0), (n1, ya, z0), (n1, yb, z0), (n0, yb, z0), 4), ((n1, yb, z0), (n0, yb, z0), (n0, yb, z1), (n1, yb, z1), 5))]
    tint(.8, fr); [[bar(PAINT, a, b, .06, .06) for a, b in zip(F, F[1:]+F[:1])] for y in (ya+.04, yb-.02) for F in ([V(p) for p in ((n0, y, z0), (n1, y, z0), (n1, y, z1), (n0, y, z1))],)]
    if not far(): faces(COAT, [(13.46, y1-.062, 3.4), (14.28, y1-.062, 3.4), (14.28, y1-.062, 4.4), (13.46, y1-.062, 4.4)], [(0, 1, 2, 3)], False, [lin('15191a')]*4); tint(.8, STEELP); [bar(ZINC, (13.46, y1-.08, 3.5+.2*k), (14.28, y1-.08, 3.5+.2*k), .03, .07) for k in range(5)]
    # The hopper and, under it, the vibrating trough to the lift.
    top, low = hopper_rows(); b = (low[7].x, low[2].x, low[0].y, low[4].y); mid = V((14.65, 3.5, 1.9))
    for i in range(8): j = (i+1) % 8; plate([low[i], low[j], top[j], top[i]], mid, 1., 3+i); faces(COAT, [p+((mid-p)*V((1, 1, 0))).normalized()*.012 for p in (low[i], low[j], top[j], top[i])], [(3, 2, 1, 0)], False, [lin('7b8082', k) for k in (.12, .12, .62, .62)])
    [girt(p, q, .10, .12) for L in (hood_line(2.09, .045),) for p, q in zip(L, L[1:]+L[:1])]; [post(x, y, 2.04, .17) for x, k in ((13.42, .30), (15.55, .66)) for y in (y0+k, y1-k)]; far() or [girt((13.42, y0+.30, 1.45), (13.42, y1-.30, 1.45), .08)]        # a ring beam under the skirt, on four legs outside the hopper
    trough()
def funnel4(t, z1, b, z0, v=1., seed=1, hue=None):
    """A hopper between two rectangles (x0, x1, y0, y1)."""
    q = lambda r, z: [V(p) for p in ((r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z))]; B_, T_ = q(b, z0), q(t, z1); mid = V(((t[0]+t[1]+b[0]+b[1])/4, (t[2]+t[3]+b[2]+b[3])/4, (z0+z1)/2))
    for i in range(4): j = (i+1) % 4; n = (B_[j]-B_[i]).cross(T_[j]-B_[i]); plate([B_[i], B_[j], T_[j], T_[i]], mid, v, seed+i, hue, STAINLESS if not hue else None)
def trough():
    x0, x1, y0, y1 = 14.35, 14.95, 2.38, 6.52; mid = V((14.65, 4.5, .98)); tint(1., '26282a'); [block(x0-k, x1+k, a, a+.09, .76-k, 1.20+k, BLACK) for k, a in ((.05, 6.44), (.02, 6.53), (.05, 6.62))]; [plate([(x, a, .80), (x, b, .80), (x, b, 1.16), (x, a, 1.16)], mid, 1.1, 2) for x, a, b in ((x0, y1, y0), (x1, y0, y1))]; plate([(x0, y0, .80), (x1, y0, .80), (x1, y0, 1.16), (x0, y0, 1.16)], mid, 1., 3); tint(.4, STEELP); block(x0, x1, y0, y1, .76, .80, ZINC); tint(.95, STEELP); block(x0-.02, x1+.02, 4.62, y1, 1.16, 1.20, ZINC); tint(.75, STEELP); [bar(ZINC, (x, y0, 1.15), (x, y1, 1.15), .04) for x in (x0, x1)]
    far() or [(spring((x, y), .42, .78, .085), tint(.8, FRAME), block(x-.10, x+.10, y-.10, y+.10, T, .42, METAL)) for x in (14.42, 14.88) for y in (3.3, 6.3)]; motor_on((15.18, 5.72, .74), (0, 1, 0), .13, .34); tint(.8, DARK); far() or block(14.95, 15.10, 5.70, 6.10, .62, .92, PAINT)
def granules():
    """The bed in the drum's mouth, the heap below the lip and the grains that lie loose on both. Nothing here moves; the falling ones are a part of their own."""
    rb = R-.088; bed_(rb); e = random.Random(11); foot = pile(); P_ = []
    for _ in range(P2(150, 105)): u, d = e.choice(foot); d *= .97*e.random()**.6; x, y = HEAP[0]+u.x*d, HEAP[1]+u.y*d; P_.append((x, y, heap_z(x, y)+.016))
    grains_(P_, (.038, .058), 2); Q = []; ph = math.radians(FILL)
    for _ in range(P2(48, 34)): u = e.uniform(.02, .98); p = bed_top(rb, u, bed_front(u)); q = ring_at(1-.012/L_, REPOSE-ph+2*ph*u, rb-.03); Q.append(p.lerp(q, e.random())+U_*.012)
    for _ in range(P2(30, 20)): u = e.uniform(.05, .95); Q.append(bed_top(rb, u, bed_front(u)+.22*e.random()**1.5, .012))
    grains_(Q, (.034, .052), 3, .97)
def falling():
    """The falling grains, in lines along their way: moved by DROP each one stands where the next one was. Most fall from the lip to the heap, a thin curtain from the lifters inside the mouth to the bed."""
    e = random.Random(21); d = V(FALL).normalized(); P_ = []; rb = R-.088; out = ring_at(0, REPOSE+math.pi, 1.)-AX(0)
    for i in range(P2(40, 28)):
        a = math.radians(-100+64*e.random()**1.2); q = ring_at(1., a, R-.10-e.random()*.05)+U_*.01; u = DROP*((i*.618) % 1-.7)
        while (q+d*u).z > heap_z(*(q+d*u).xy)-.01: P_.append(q+d*u-B); u += DROP
    for i in range(P2(15, 12)):
        y = R*e.uniform(-.50, .62); q = AX(1)-U_*e.uniform(.75, 1.15)+V((0, y, math.sqrt((R-.28)**2-y*y)*e.uniform(.75, 1.))); u = DROP*(i*.618 % 1)
        while True:
            p = q+d*u; k = (B-p).dot(U_); h = (p-(B-U_*k)).dot(out)+rb*math.cos(math.radians(FILL-14*min(1, max(0, k)/.9)))
            if k < .07 or h < .02: break
            P_.append(p-B); u += DROP
    grains_(P_, (.030, .046), 5)


# ------------------------------------------------------------------ slurry, ammonia, plastics
def slurry():
    """West edge, three-way valve, stirred tank, pump and three lances; what is thick and hot turns south to the melt pump."""
    port_at('W', 3., .14, STEELP, LIQ, .42); run([(.42, 3., LIQ), (.72, 3., LIQ)], .14, STEELP, (False, False)); run([(.7, 3., LIQ), (.7, 9.5, LIQ), (1.74, 9.5, LIQ)], .14, STEELP, (False, True), .3); valve((.7, 3.62, LIQ), UP, .15, .34); valve((.7, 2.45, LIQ), UP, .15, .34); joints([((.7, y, LIQ), (0, 1, 0)) for y in (5.6, 8.2)], .14); [prop(.7, y, T, LIQ-.13, .11) for y in (4.6, 7.4)]
    with here(.7, 3.): tint(.7, DARKP); rev(PAINT, [(LIQ-.24, .10), (LIQ-.20, .20), (LIQ+.18, .20), (LIQ+.18, .25), (LIQ+.25, .25), (LIQ+.25, 0)], 18); near() and bolts(LIQ+.26, .20, 10, .04)      # the three-way valve's body
    c = (2.95, 9.5); r = 1.25
    with here(*c):
        tint(.78); rev(CON, [(T, r+.20), (.30, r+.20), (.32, r+.18), (.32, 0)], 40); bright([(.32, r+.04), (.36, r), (2.16, r)], None, 1., 52); far() or [bright([(z-.05, r), (z-.05, r+.05), (z+.05, r+.05), (z+.05, r)], None, .7, 44) for z in (.9, 1.62)]; lid([(2.155, r-.01), (2.16, r+.04), (2.22, r+.04), (2.38, r*.86), (2.44, .30)], P2('a9a6a0', CASE), 44, .95); near() and bolts(2.24, r-.01, 28, .05)
        tint(.8, STEELP); rev(ZINC, [(2.40, .34), (2.56, .34), (2.56, .20)], 20)
    manhole((3.62, 9.02, 2.24), UP, .22); motor_on((4.50, 9.5, .85), (1, 0, 0), .19, .42, None, .32); tint(.75, DARK); rev_at((4.18, 9.5, .85), (1, 0, 0), [(0, .30), (.05, .30), (.05, .17), (.32, .17), (.32, 0)], 20); tint(.78); block(4.38, 5.02, 9.28, 9.72, T, .34, CON)
    run([(2.95, 8.29, LIQ), (2.95, 7.75, LIQ), (2.42, 7.75, LIQ)], .12, STEELP, (True, False), .22); inline_pump((2.05, 7.75, LIQ), (1, 0, 0), .8, MOT); h = AX(0).z+.5; run([(1.70, 7.75, LIQ), (1.35, 7.75, LIQ), (1.35, 3.5, LIQ), (1.35, 3.5, h), (1.62, 3.5, h)], .12, STEELP, (False, False), .24); prop(1.35, 5.6, T, LIQ-.11, .11); joints([((1.35, 3.5, 2.4), UP), ((1.35, 5.1, LIQ), (0, 1, 0))], .12); [girt((1.97, 3.5, z), (1.35, 3.5, z), .07) for z in (3.4,)]
    pipe([(1.62, 2.98, h), (1.62, 4.02, h)], .135, STEELP, ends=False); far() or [tube(PAINT, [(1.62, 3.5+s*.51, h), (1.62, 3.5+s*.55, h)], .175, 12) for s in (-1, 1)]
    for t in (-.42, 0, .42): pipe([(1.66, 3.5+t, h), (1.97, 3.5+t, h)], .055, STEELP, ends=False); joints([((1.90, 3.5+t, h), (1, 0, 0))], .055)
def melt():
    m = P2(PIPEH, STEELP); y = .62; r = .15; run([(.7, 2.86, LIQ), (.7, 1.72, LIQ)], .13, STEELP, (False, True)); plinth(.32, 1.98, 1.02, 1.78, .50, .78); tint(.9, P2('4a5053', 'a3a5a1')); soft(.42, .98, 1.12, 1.68, .08, [(.50, 0), (1.20, 0)], COAT, P2('4a5053', 'a3a5a1'), 1., None, .05); tint(.6, STEELP); far() or block(.40, 1.0, 1.10, 1.70, .82, .88, ZINC); motor_on((1.14, 1.4, .92), (1, 0, 0), .24, .60, None, .50)
    run([(.7, 1.10, LIQ), (.7, y, LIQ), (.7, y, .56), (.95, y, .56)], r, STEELP, (True, False), .16); run([(.95, y, .56), (12.75, y, .56), (12.75, y, .95), (13.17, y, .95)], r, STEELP, (False, True), .20, every=99); joints([((x, y, .56), (1, 0, 0)) for x in (2.2, 5.1, 8., 10.9)], r, P2(None, STEELP)); saddles([(x, y, .56, r) for x in (1.6, 3.6, 6.5, 9.4, 11.9)])
def saddles(P_, along='x'):
    """Low feet for a pipe near the ground."""
    for x, y, z, r in P_:
        w, d = (.10, min(.22, y*1.0)) if along == 'x' else (.22, .10); tint(.75, FRAME); block(x-w*.6, x+w*.6, y-d*.6, y+d*.6, T, z-r+.03, METAL); far() or box(METAL, (x, y, T+.02), (w*3, d*1.9, .04) if along == 'x' else (w*1.9, d*3, .04))
def ammonia():
    y = 1.55-HW; port_at('S', 3., .09, STEELP, GAS, .20); run([(3., .20, GAS), (3., .27, GAS), (3., .27, 3.5), (3., y+.02, 3.5)], .09, STEELP, (False, True), .16); valve((3., .27, 1.9), (0, 1, 0), .11, .30); joints([((3., .27, 1.1), UP), ((3., .27, 2.7), UP)], .09)
def cutter():
    """The melt is pressed through a plate of holes into water, a knife chops it, the water carries the grains to the spin dryer and comes back cooled."""
    y = .62
    if TWO:
        soft(13.05, 15.3, .20, 1.24, .16, [(T, .04), (.42, .04)], COAT, DARK, .8, None, .05, ('top',)); a = soft(13.05, 15.3, .20, 1.24, .18, [(.42, 0), (.92, 0)], COAT, CASE, 1., None, .06, ('top',)); soft(13.05, 15.3, .20, 1.24, .18, [(.92, .02), (1.22, .02)], COAT, '1c2326', .9, None, .05, ('top', 'foot')); soft(13.05, 15.3, .20, 1.24, .18, [(1.22, 0), (1.52, 0), (1.76, .16)], COAT, CASE, 1., None, .06, ('foot',)); seam(a[1], .04)
        tint(.8, STEELP); far() or [bar(ZINC, (14.95, y+s*.1, 1.77), (14.65, y+s*.1, 1.77), .03) for s in (-1, 1)]
        with here(13.72, y): tint(.85, STEELP); rev(ZINC, [(1.74, .24), (1.80, .24), (1.80, .12)], 18)
        louvres((14.2, .2), (15., .2), .48, .86, 3, DARK, 'a5a29d', .03)
    else:
        tint(.85, FRAME); block(13.08, 15.2, y-.34, y+.34, T, .46, PAINT); tint(.95, DARK); block(13.16, 13.46, y-.28, y+.28, .46, 1.32, PAINT)
        with spot((13.46, y, .95), (1, 0, 0)):
            bright([(0, .36), (.50, .36)], None, .95, 30)
            for z in (.02, .47): tint(.85, DARK); rev(PAINT, [(z-.045, .34), (z-.045, .43), (z+.045, .43), (z+.045, .34)], 28); near() and bolts(z+.05, .39, 12, .04)
            tint(.7, DARK); rev(PAINT, [(.50, .36), (.56, .22), (.70, .22), (.70, 0)], 22)
        with spot((13.72, y-.285, 1.115), (0, -.87, .5)): tint(.8, STEELP); rev(ZINC, [(0, .17), (.10, .17), (.10, .12)], 18); see([polar(.12, math.tau*i/12, .075) for i in range(12)]) if near() else None; tint(.2); rev(BLACK, [(.06, .12), (.06, 0)], 14)
        motor_on((14.18, y, .95), (1, 0, 0), .27, .80, None, .46)
    c = (16.6, 4.2); r = P2(.5, .58); z = 2.05; run([(13.72, y, P2(1.29, 1.78)), (13.72, y, z), (16.6, y, z), (16.6, 4.2-r+.03, z)], .11, STEELP, (True, True), .28); joints([((15.2, y, z), (1, 0, 0)), ((16.6, 2.4, z), (0, 1, 0))], .11); prop(16.6, 1.6, T, z-.10, .10); prop(15.75, y, T, z-.10, .10)
    with here(*c):
        bright([(1.35, .14), (1.62, r), (3.62, r), (3.74, r-.10), (3.80, .16)], None, 1.05, 40); far() or [bright([(q-.045, r), (q-.045, r+.05), (q+.045, r+.05), (q+.045, r)], None, .65, 32) for q in (1.72, 2.62, 3.52)]; near() and bolts(3.58, r+.02, 18, .04)
    [bar(frame(.85), (c[0]+a*r*.72, c[1]+b*r*.72, T), (c[0]+a*r*.72, c[1]+b*r*.72, 1.75), .08) for a, b in SQUARE]; far() or [box(METAL, (c[0]+a*r*.72, c[1]+b*r*.72, T+.02), (.18, .18, .04)) for a, b in SQUARE]; motor_up(c, 3.80, .22, .56, MOT); manhole((c[0]+r*.68, c[1]-r*.68, 2.95), (1, -1, 0), .17)
    w = c[0]-r; a = V((w, 4.2, 2.75+1.04*(w-15.6))); chute([a+V((.16, 0, .16*1.04)), (15.42, 4.2, 2.563)], .15, (.52,), ((a+V((.02, 0, 0)), (-1, 0, 0)), ((15.61, 4.2, 2.75), (1, 0, 0)))); tint(.8, STEELP); block(15.545, 15.61, 3.92, 4.48, 2.50, 3.06, ZINC)        # through a steel panel in the hood's pane, down onto the heap
    y0, y1 = 5., 7.45
    if TWO:
        x0, x1 = 15.98, 17.78; soft(x0, x1, y0-.05, y1+.05, .3, [(T, .04), (.55, .04)], COAT, DARK, .8, None, .06, ('top',)); a = soft(x0, x1, y0-.05, y1+.05, .3, [(.55, 0), (3.4, 0), (3.7, .16)], COAT, CASE, 1., (2.2, 1.6, .5, .04), .09); far() or [belt(outline(x0, x1, y0-.05, y1+.05, .3, 0), h, h+.075, .035, None, .9) for h in (1.95+.21*k for k in range(6))]; [fan(16.88, 5.62+1.22*k, 3.7, .44, STEELP) for k in (0, 1)]
        manhole((x1-.02, 5.55, 1.25), (1, 0, 0), .20)
    else:
        x0, x1 = 16.1, 17.7; mid = V((16.9, 6.2, .7)); [plate(q, mid, 1., 3+i) for i, q in enumerate((((x0, y0, T), (x1, y0, T), (x1, y0, 1.12), (x0, y0, 1.12)), ((x1, y0, T), (x1, y1, T), (x1, y1, 1.12), (x1, y0, 1.12)), ((x1, y1, T), (x0, y1, T), (x0, y1, 1.12), (x1, y1, 1.12)), ((x0, y1, T), (x0, y0, T), (x0, y0, 1.12), (x0, y1, 1.12))))]; steel_lid(x0-.03, x1+.03, y0-.03, y1+.03, 1.18, .04, .8, 'y'); tint(.7, STEELP); [bar(ZINC, a, b, .06, .08) for a, b in (((x0-.02, y0-.02, 1.115), (x1+.02, y0-.02, 1.115)), ((x1+.02, y0-.02, 1.115), (x1+.02, y1+.02, 1.115)), ((x1+.02, y1+.02, 1.115), (x0-.02, y1+.02, 1.115)), ((x0-.02, y1+.02, 1.115), (x0-.02, y0-.02, 1.115)))]
        [girt((x, q, 1.18), (x, q, 2.66), .10) for x in (16.2, 17.6) for q in (y0+.12, y1-.12)]; far() or [girt((x, y0+.12, 1.3), (x, y1-.12, 2.5), .06) for x in (16.2, 17.6)]; k = 5 if not far() else 1; tint(.95, CASE); block(x0-.04, x1+.04, y0-.02, y1+.02, 3.20, 3.30, COAT); tint(.35, '3a4043'); block(x0+.02, x1-.02, y0+.04, y1-.04, 2.68, 3.20, COAT); tint(.95, CASE); [block(x0-.05, x1+.05, y0-.03, y1+.03, 2.64+.115*i, 2.70+.115*i if not far() else 3.2, COAT) for i in range(k)]; [fan(16.9, 5.62+1.2*k, 3.3, .47, DARK) for k in (0, 1)]
    xe = P2(17.7, 17.78); run([(17.4, 8.92, 1.45), (17.4, 8.70, 1.45), (17.4, 8.70, .55), (17.4, y1-.02, .55)], .05, STEELP, (False, True), .12); tint(.7, DARK); far() or box(PAINT, (17.4, 8.25, .55), (.15, .24, .17)); cock((xe+.05, 6.2, .42), (1, 0, 0), .05); pipe([(xe-.02, 6.2, .42), (xe+.14, 6.2, .42), (xe+.14, 6.2, .16)], .045, STEELP, bend=.05, ends=False); tint(.5, DARK); far() or box(PAINT, (xe+.14, 6.2, .16), (.13, .26, .03))        # the drain, into a gully
def cock(p, d, r):
    """A small valve in a branch with its wheel on top."""
    if far(): return
    p = V(p); tint(.8, DARKP); box(PAINT, p, (.13, r*2.5, r*2.6) if d[0] else (r*2.5, .13, r*2.6)); bar(PAINT, p, p+UP*(r+.12), .03); tint(1., P2('2b3134', 'd8d6cf'))
    with here(p.x, p.y, p.z+r+.13): rev(PAINT, [(-.012, .02), (-.012, .08), (.012, .08), (.012, .02)], 12)
cock = liquid.fitting(cock)
def chute(pts, r, at=(), pads=()):
    """A steep closed chute. `at` are the shares of its first length that carry a bolted joint; `pads` (place, outwards) are the rings that close it against a flat wall."""
    pts = [V(p) for p in pts]; a, b = pts[:2]; pipe(pts, r, STEELP, bend=.2, ends=False, every=99); [flange_(a.lerp(b, t), b-a, r) for t in at]
    for p, n in pads:
        with spot(p, n): tint(.85, DARK); rev(PAINT, [(-.03, r*1.42+.07), (.045, r*1.42+.07), (.045, r*.9)], 22)
def water():
    """Round and round: dryer, tank, pump, cooler, along the east and south edge back to the cutter."""
    y0, y1 = 5., 7.45; xe = P2(17.7, 17.78)
    if TWO: run([(16.6, 4.32, 1.5), (16.6, 4.99, 1.5)], .10, STEELP, (False, False)); joints([((16.6, 4.80, 1.5), (0, 1, 0))], .10)
    else: run([(16.6, 4.42, 1.62), (16.6, 5.25, 1.62), (16.6, 5.25, 1.17)], .10, STEELP, (False, True), .18)
    e = y1+P2(0, .05); run([(16.5, e-.02, LIQ), (16.5, 7.64, LIQ)], .10, STEELP, (False, False)); inline_pump((16.5, 7.98, LIQ), (0, 1, 0), .74, MOT); run([(16.5, 8.30, LIQ), (16.5, 8.62, LIQ), (16.5, 8.62, 2.95), (16.5, e-.03, 2.95)], .10, STEELP, (False, True), .18); joints([((16.5, 8.62, 1.8), UP)], .10); far() or girt((16.5, 8.62, 2.0), (16.2, 8.95, 2.0), .06)
    s = y0-P2(0, .05)
    if TWO: run([(17.36, s+.03, 2.95), (17.36, 4.6, 2.95), (17.36, 4.6, LIQ), (17.36, .88, LIQ), (15.28, .88, LIQ)], .10, STEELP, (True, True), .18, every=99); joints([((17.36, 4.6, 1.7), UP), ((17.36, 2.3, LIQ), (0, 1, 0))], .10); saddles([(17.36, q, LIQ, .1) for q in (1.5, 3.4)], 'y'); saddles([(16.35, .88, LIQ, .1)])
    else: run([(17.45, s+.03, 2.95), (17.45, 4.6, 2.95), (17.45, 4.6, .5), (17.45, .17, .5), (13.72, .17, .5), (13.72, .17, .95), (13.72, .30, .95)], .10, STEELP, (True, False), .18, every=99); joints([((17.45, 4.6, 1.7), UP), ((17.45, 2.3, .5), (0, 1, 0)), ((15.6, .17, .5), (1, 0, 0))], .10); saddles([(17.45, q, .5, .1) for q in (1.2, 3.4)], 'y'); saddles([(q, .17, .5, .1) for q in (14.6, 16.4)])
    x = P2(17.45, 17.36); far() or girt((x, 4.6, 2.2), (x, s+.03, 2.2), .06)


# ------------------------------------------------------------------ the bucket lift
def lift1():
    x0, x1, y0, y1 = 14.3, 15.7, 6.75, 7.6; zt = T1-1.6; hue = LIFT; K = P2(.03, .14); mid = V((15., 7.17, 0)); k = P2(6, 7); joints_ = [1.75+(T1-3.4)*i/k for i in range(1, k)]; p, q = (x0+K, y0), (x1-K, y0); o = 14.72-x0-K; hole = (o, o+.56, G0, G1_)
    foot = housing(x0-.05, x1+.05, y0-.05, y1+.05, K, [(T, 0), (1.68, 0), (1.75, .05)], P2(None, None), .95, 3, (), False); tint(.6, DARK); far() or block(15.05, 15.5, y0-.075, y0-.05, .5, 1.3, PAINT)
    housing(x0, x1, y0, y1, K, [(1.75, 0), (zt, 0)], hue, 1., 1, ((0, 0),), False); walled(p, q, 1.75, zt, hole, (15., 7.17), hue, .97); niche(p, q, hole, .46, '2a3033', 1., '1d2224', None, STEP+.12); sash(p, q, hole, .075, P2(DARK, STEELP), None, 0, .035); L8 = outline(x0, x1, y0, y1, K, 0)
    tint(.62, '34393b'); block(14.80, 15.20, y0+.43, y0+.45, G0-.3, G1_+.3, COAT)       # the belt behind the buckets
    for z in joints_:
        belt(L8, z, z+.09, .035, P2(DARK, STEELP), .85, (0,), P2(PAINT, ZINC)); tint(.85, P2(DARK, STEELP)); m = P2(PAINT, ZINC)
        if G0-.1 < z < G1_+.05: [bar(m, (a, y0, z+.045), (b, y0, z+.045), .07, .09) for a, b in ((x0+K, 14.70), (15.30, x1-K))]
        else: bar(m, (x0+K, y0, z+.045), (x1-K, y0, z+.045), .07, .09)
    housing(x0-.2, x1+.2, y0-.12, y1+.12, .2, [(zt, .12), (T1-1.35, 0), (T1-.45, 0), (T1-.1, .3)], None, 1.05, 8, (), True, True); belt(outline(x0-.2, x1+.2, y0-.12, y1+.12, .2, 0), T1-.50, T1-.42, .025, STEELP, .6, (), ZINC); far() or (tint(.7, STEELP), [bar(ZINC, (15.+a, y0-.13, T1-1.3), (15.+a, y0-.13, T1-.5), .025, .02) for a in (-.35, .35)])
    z = T1-.75; tint(.9, DARK); block(14.72, 15.28, y1+.10, y1+.46, T1-1.10, T1-.45, PAINT); motor_on((15., y1+.62, z), (0, 1, 0), .20, .46, None); tint(.8, FRAME); block(14.68, 15.32, y1+.08, y1+1.18, T1-1.16, T1-1.10, METAL); far() or [bar(METAL, (a, y1+1.12, T1-1.14), (a, y1-.02, T1-1.95), .06) for a in (14.72, 15.28)]
    girts = [(x0+.03, z_, 13.0) for z_ in (5.5, S1-.18)]+([(x0+.03, S2+.62, 13.1)] if TWO else []); [girt((a, y, z_), (b, y, z_), .10) for a, z_, b in girts for y in (6.95, 7.4)]
    y = 7.2       # the chute to the screen: at G1 it ends upright over the open trough and clear of it, at G2 it goes into the roof's dormer
    if TWO: a, k = V((14.1, y, 19.6)), 1.222; chute([a+V((.26, 0, .26*k)), (12.9, y+.2, a.z-1.2*k)], .26, (.42,), ((a, (-1, 0, 0)), ((13.2, y+.12, a.z-.9*k), (1, 0, 0))))
    else: a = V((14.1, y, 15.54)); chute([a+V((.24, 0, .24)), (12.66, y+.1, 14.10), (12.66, y+.1, 13.97)], .24, (.42,), ((a, (-1, 0, 0)),))
def buckets():
    """The buckets on the belt, drawn round the middle of the window's sill; they rise by STEP and begin again."""
    n = int((G1_-G0+.35)/STEP)+1; c = lin('b9b7b1'); w = .185
    for i in range(n):
        z = -STEP+.06+STEP*i; F = [(-w, -.13, z+.22), (w, -.13, z+.22), (w, .13, z+.24), (-w, .13, z+.24), (-w*.86, .03, z), (w*.86, .03, z), (w*.9, .13, z), (-w*.9, .13, z)]
        faces(COAT, F, [(4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3), (7, 6, 5, 4)][:1 if far() else 4], False, [[x*k for x in c] for k in (1.1, 1.1, .8, .8, .55, .55, .5, .5)]); e = random.Random(i)
        P_ = [(-w+.012, -.12, z+.215), (w-.012, -.12, z+.215), (w-.012, .12, z+.235), (-w+.012, .12, z+.235), (e.uniform(-.03, .03), .01, z+.325)]; faces(GRAIN_, P_, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)][:1 if far() else 4], True, [[.95]*3]*5, [(p[0]/TILE+i*.21, (p[1]+p[2])/TILE) for p in P_])
        near() and grains_([(e.uniform(-.13, .13), e.uniform(-.10, .02), z+.255+.03*e.random()) for _ in range(P2(4, 2))], (.032, .044), i)


# ------------------------------------------------------------------ the screen tower
def slope(x): return S2+1.35+P2(0, -.35)+(x-10.4)*.36
def tower():
    X, Y = (10.3, 13.1), (5.95, 9.95); fx0, fx1, fy0, fy1 = 10.05, 13.22, 5.75, 10.1; [post(x, y, S2-.06, .24) for x in X for y in Y]
    for z in (3.45, S1, S2):
        [girt((x, Y[0], z-.17), (x, Y[1], z-.17), .16, .22) for x in X]; z > 4 and [girt((X[0], y, z-.17), (X[1], y, z-.17), .16, .22) for y in Y]
    girt((13.1, Y[0], 5.5), (13.1, Y[1], 5.5), .16, .20); [grating(fx0, fx1, fy0, fy1, z) for z in (S1, S2)]
    k = .10; Q = [((X[0], Y[0], S1+.1), (X[1], Y[0], S2-.35)), ((X[1], Y[0], S1+.1), (X[0], Y[0], S2-.35)), ((X[0], Y[0], S2-.35), (X[0], Y[1], S1+.1)), ((X[0], Y[0], .4), (X[1], Y[0], C0-.4)), ((X[0], Y[0], C0-.35), (X[0], Y[1], 3.6)), ((X[0], Y[1], 4.3), (X[1], Y[1], S1-.4)), ((X[1], Y[1], 4.3), (X[0], Y[1], S1-.4))]
    [girt(a, b, k, None, .75) for a, b in Q[:3 if far() else 7]]; far() or [(tint(.8, FRAME), box(METAL, (x, y, z), (.05 if ax else .42, .42 if ax else .05, .36))) for x, y, z, ax in ((X[0], Y[0]-.0, S2-.40, 0), (X[1], Y[0]-.0, S2-.40, 0))]
    z = S1; y = fy1-.05; L1, L2 = [(fx1-.05, 9.2, z), (fx1-.05, fy0+.05, z), (fx0+.05, fy0+.05, z), (fx0+.05, y, z)], [(fx1-.05, y, z), (fx1-.05, 9.88, z)]
    if TWO: fence(L1+L2)
    else: fence(L1+[(10.40, y, z)]); fence([(11.30, y, z)]+L2); far() or rod(PAINT, (10.40, y, z+.572), (11.30, y, z+.572), .045)        # the product's chute passes the rail here and closes the gap above the knee rail
    steps(13.3, 9.54, T, S2+1.1, 'E', .16, S2 > 12, 3.2, [1.2, 3.42, 5.5, S1-.05, S1+1.6, S2-.05]); far() or [girt((13.1, 9.24, z), (13.1, 9.95, z), .07) for z in (1.2, S1+1.6)]
    # A platform beside the lift's head, reached from the screen floor.
    z = S2; grating(13.24, 16.08, 7.68, 9.12, z); [girt((x, 8.95, z-.10), (x, 7.60, z-1.35), .08) for x in (14.45, 15.6)]; girt((13.1, 9.02, z-.14), (16.05, 9.02, z-.14), .10); fence([(14.12 if TWO else 13.26, 9.05, z), (16.02, 9.05, z), (16.02, 7.75, z)]); fence([(13.26, 7.73, z), (14.27, 7.73, z)]); steps(15.62, 7.8, z, T1-.5, 'N', .18, False, 2.4, [z+1.6, T1-1.9]); far() or [girt((15.30, 7.62, q), (15.90, 7.62, q), .06) for q in (z+1.6, T1-1.9)]
    ref.cabinets(10.65, 12.85, 8.35, 9.35, 2.3, 5, P2('a3a8a8', CASE))
    if not TWO: fence([(13.17, 7.65, z), (13.17, 5.8, z), (10.1, 5.8, z), (10.1, 10.05, z), (13.17, 10.05, z), (13.17, 9.88, z)]); fence([(13.17, 9.2, z), (13.17, 9.05, z)])
def screen():
    """A flat white trough on springs that leans to the west; grains dance on its three frames of wire mesh."""
    t = slope; h0 = P2(-.52, -.45); xa, xb, ya, yb = 10.4, 13.0, 6.75, 8.55; mid = V((11.7, 7.65, t(11.7)-.2)); hue = P2(LIFT, HALL); up = .15; q = lambda y, h: [V((x, y, t(x)+h)) for x in (xa, xb)]
    for y in (ya, yb): a, b = q(y, h0), q(y, up); plate([a[0], a[1], b[1], b[0]], mid, 1., 1, hue)
    for x in (xa, xb): plate([(x, ya, t(x)+h0), (x, yb, t(x)+h0), (x, yb, t(x)+up), (x, ya, t(x)+up)], mid, .96, 1, hue)
    for s, y in ((1, ya), (-1, yb)): a, b = q(y, up), q(y+s*.06, up); faces(COAT, [a[0], a[1], b[1], b[0]] if s > 0 else [a[1], a[0], b[0], b[1]], [(0, 1, 2, 3)], False, [lin(hue)]*4); c, d = q(y+s*.06, up), q(y+s*.06, .0); faces(COAT, [c[1], c[0], d[0], d[1]] if s > 0 else [c[0], c[1], d[1], d[0]], [(0, 1, 2, 3)], False, [lin(hue, .55)]*4)
    tint(.75, STEELP); [bar(ZINC, a, b, .05, .05) for y in (ya, yb) for a, b in (q(y, up),)]; [bar(ZINC, (x, ya, t(x)+up), (x, yb, t(x)+up), .05) for x in (xa, xb)]
    c = lin('6f7372', .8); faces(COAT, [*q(ya+.06, .03), *q(yb-.06, .03)[::-1]], [(0, 1, 2, 3)], False, [c]*4); tint(.7, STEELP); far() or [bar(ZINC, (x, ya+.06, t(x)+.06), (x, yb-.06, t(x)+.06), .06, .05) for x in (11.25, 12.12)]
    e = random.Random(4); ny, nx = (10, 14) if near() else (5, 7) if not far() else (2, 2); rows = [[V((xa+.05+(xb-xa-.45)*i/nx, ya+.16+(yb-ya-.32)*j/ny+(e.uniform(-.05, .05) if j in (0, ny) else 0), t(xa+.05+(xb-xa-.45)*i/nx)+(.075 if 0 < i < nx and 0 < j < ny else .025)+(e.uniform(-.02, .03) if near() else 0))) for i in range(nx+1)] for j in range(ny+1)]; sheet_of(rows, lambda j, i: P2(.55, 1.), lambda j, i, p: (p.x, p.y))
    grains_([(x, y, t(x)+.10) for x, y in ((e.uniform(xa+.1, xb-.12), e.uniform(ya+.12, yb-.12)) for _ in range(P2(80, 40)))], (.036, .054), 8, P2(.70, 1.))
    for x, y in ((10.75, 6.6), (12.7, 6.6), (11.42, 8.7), (12.7, 8.7)):
        s = 1 if y < 7 else -1; zt = t(x)-.26; tint(.85, FRAME); block(x-.12, x+.12, y-.11, y+.11, S2, S2+.34, METAL); spring((x, y), S2+.34, zt-.06, .11); tint(.85, FRAME); block(x-.16, x+.16, min(y-s*.11, y+s*.15), max(y-s*.11, y+s*.15), zt-.06, zt+.06, METAL)
    for y, d in ((8.55, 1), (6.75, -1)): z = t(11.9)-.22; tint(.8, DARK); far() or block(11.66, 12.14, min(y, y+d*.10), max(y, y+d*.10), z-.22, z+.22, PAINT); motor_on((11.9, y+d*.12, z), (0, d, 0), .16, .34)
    # Closed on every side: from the low end into the product chute, and from the pan into the hopper for fine grains.
    a, b, za, zb = 10.5, 11.18, S2+.45, t(10.84)+P2(-.30, -.20); m_ = V((10.84, 8.82, (za+zb)/2)); y = 8.55; [plate(q_, m_, 1., 3+i) for i, q_ in enumerate((((a, 9.12, za), (a, y, za), (a, y, zb+.12), (a, 9.12, zb-.10)), ((b, y, za), (b, 9.12, za), (b, 9.12, zb-.10), (b, y, zb+.12)), ((b, 9.12, za), (a, 9.12, za), (a, 9.12, zb-.10), (b, 9.12, zb-.10)), ((a, y, zb+.12), (b, y, zb+.12), (b, 9.12, zb-.10), (a, 9.12, zb-.10)), ((a, y, za), (b, y, za), (b, 9.12, za), (a, 9.12, za))))]; tint(.6, DARK); tube(PAINT, [(10.84, 8.83, S2+.24), (10.84, 8.83, za+.02)], .30, 20)
    zf = S2+P2(.60, .40); P_ = [(10.95, ya+.05), (12.95, ya+.05), (12.95, 8.3), (10.95, 8.3)]; mm = V((11.95, 7.5, S2+.8)); [plate([(*P_[i], zf+.08), (*P_[j], zf+.08), (*P_[j], t(P_[j][0])+h0+.02), (*P_[i], t(P_[i][0])+h0+.02)], mm, .9, i) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]; tint(.6, '26282a'); [bar(PAINT, (*P_[i], zf+.06), (*P_[j], zf+.06), .05, .10) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]
def under_screen():
    """The hopper for fine grains, the crusher for coarse ones, both above the conveyor back; and the long chute of the product."""
    zf = S2+P2(.60, .40); funnel4((10.95, 12.95, 6.8, 8.3), zf, (12.0, 12.4, 6.55, 6.95), zf-1.95, 1., 2); flange_((12.2, 6.72, zf-2.0), UP, .20); tint(.9, STEELP); pipe([(12.2, 6.72, zf-1.98), (12.2, 6.66, S1+.2), (12.2, 6.66, C1-.02)], .18, STEELP, ends=False, every=99); flange_((12.2, 6.66, C1+.09), UP, .18)
    if not far():       # curbs where they pass the floors
        f = (zf-S2-.04)/1.95; q = (10.95+1.05*f, 12.95-.55*f, 6.8-.25*f, 8.3-1.35*f); tint(.7, FRAME); [bar(METAL, (*a, S2+.04), (*b, S2+.04), .09, .09) for a, b in (((q[0], q[2]), (q[1], q[2])), ((q[1], q[2]), (q[1], q[3])), ((q[1], q[3]), (q[0], q[3])), ((q[0], q[3]), (q[0], q[2])))]
        for x, y, z, r in ((10.84, 8.83, S2, .27), (12.2, 6.66, S1, .18)):
            with here(x, y, z): rev(METAL, [(-.01, r+.09), (.07, r+.09), (.07, r-.02)], 22)
    z = S1; tint(.85, FRAME); block(10.42, 11.48, 6.17, 7.23, z, z+.16, METAL); soft(10.45, 11.45, 6.2, 7.2, .14, [(z+.16, .05), (z+.34, 0), (z+.86, 0), (z+1.16, .24)], STAINLESS, INOX, 1.1, None, .06); far() or (tint(.7, DARK), block(10.40, 11.50, 6.15, 7.25, z+.58, z+.66, PAINT), near() and [box(IRON, (10.55+.2*i, y, z+.62), (.05, .05, .11)) for i in range(5) for y in (6.14, 7.26)])
    with spot((11.45, 6.62, z+.52), (1, 0, 0)): tint(.8, DARK); rev(PAINT, [(0, .24), (.06, .24), (.06, .12), (.20, .12), (.20, .33), (.28, .33), (.28, 0)], 22)
    motor_on((10.95, 7.34, z+.44), (0, 1, 0), .20, .50, None, z); x = 10.64
    h_ = slope(10.42)-S2+P2(-.52, -.45)+.03; funnel4((10.42, 10.93, 6.78, 7.38), S2+h_, (x-.15, x+.15, 6.90, 7.20), S2+h_-.33, 1., 5); pipe([(x, 7.05, S2+h_-.31), (x, 7.05, S2-.55), (10.95, 6.72, S2-P2(1.25, 1.4)), (10.95, 6.72, z+1.14)], .16, STEELP, bend=.2, ends=False, every=99); flange_((10.95, 6.72, z+1.24), UP, .16); flange_((x, 7.05, S2+.10), UP, .16); pipe([(10.95, 6.65, z-.02), (10.95, 6.65, C1-.02)], .20, STEELP, ends=False); flange_((10.95, 6.65, C1+.09), UP, .20)
    r = .27; zr = P2(6.4, 7.75); d = P2((8.8, 11.5, 10.05), (8.8, 14.2, 11.0)); duct([(10.84, 8.83, S2+.26), (10.84, 8.83, S2-P2(.35, .9)), (10.84, 12.65, zr+P2(.75, 1.25)), (10.84, 12.65, zr-.02)], r, .42, (), (False, True)); a, b = V((10.84, 8.83, S2-P2(.35, .9))), V((10.84, 12.65, zr+P2(.75, 1.25))); [flange_(a.lerp(b, q), b-a, r) for q in (.28, .72)]; p = a.lerp(b, .26); girt((10.3, 9.95, p.z), (10.84, p.y, p.z), .08)
def screen_house():
    """G2: the screen stands behind glass on every side, in the light of two lamps."""
    x0, x1, y0, y1 = 9.95, 13.16, 5.65, 10.2; a, b = S2+1.0, S2+2.75; K = .5; O = outline(x0, x1, y0, y1, K, 0); mid = V(((x0+x1)/2, (y0+y1)/2, 0)); up = lambda p, z: V((p.x, p.y, z)); inn = [p+(mid-p).normalized()*.06 for p in O]; sk = (1.8, 1.4, .85, .05)
    soft(x0, x1, y0, y1, K, [(S2, .02), (S2+.24, .02)], COAT, DARK, .8, None, .08, ('top',)); lo = soft(x0, x1, y0, y1, K, [(S2+.24, 0), (a, 0)], COAT, HALL, 1., sk, .10, ('top', 'foot'), 3); hi = soft(x0, x1, y0, y1, K, [(b, 0), (S2+3.25, 0), (S2+3.95, .75)], COAT, HALL, .80, sk, .10, ('foot',), 5); seam(lo[1]); seam(hi[0])
    for i in range(8):
        p, q, c, d = O[i], O[(i+1) % 8], inn[i], inn[(i+1) % 8]; tint(.9, HALL); faces(COAT, [up(p, a), up(q, a), up(d, a), up(c, a)], [(0, 1, 2, 3)]); tint(.55, HALL); faces(COAT, [up(d, a), up(c, a), up(c, S2+.02), up(d, S2+.02)], [(0, 1, 2, 3), (3, 2, 1, 0)][:1]); see([up(p.lerp(c, .5), a), up(q.lerp(d, .5), a), up(q.lerp(d, .5), b), up(p.lerp(c, .5), b)]); tint(.8, STEELP); n = max(1, round((q-p).length/1.15)); [bar(STAINLESS, up(p.lerp(c, .4).lerp(q.lerp(d, .4), j/n), a), up(p.lerp(c, .4).lerp(q.lerp(d, .4), j/n), b), .06 if not far() else .09) for j in range(n)]
    tint(1.); faces(LIT, [up(p, b+.01) for p in inn], [tuple(range(8))[::-1]]); [faces(LAMP, [(x-.06, 6.3, b), (x+.06, 6.3, b), (x+.06, 9.2, b), (x-.06, 9.2, b)], [(3, 2, 1, 0)]) for x in (10.8, 12.0)]
    # door towards the platform, cooling unit on the roof, square collar for the lift's chute
    tint(.85, STEELP); block(x1-.01, x1+.03, 8.12, 8.98, S2+.26, S2+2.22, ZINC); tint(.6, STEELP); far() or (bar(ZINC, (x1+.07, 8.85, S2+1.1), (x1+.07, 8.85, S2+1.5), .035), block(x1+.03, x1+.045, 8.3, 8.8, S2+1.25, S2+2.0, ZINC)); soft(10.85, 12.15, 8.25, 9.45, .10, [(S2+3.90, 0), (S2+4.22, 0), (S2+4.30, .06)], COAT, HALL, .74, None, .05); far() or fan(11.5, 8.85, S2+4.30, .36, STEELP)
    housing(12.30, 13.20, 6.80, 8.00, .06, [(S2+2.85, 0), (S2+4.05, 0), (S2+4.12, .05)], None, 1., 4); belt(outline(12.30, 13.20, 6.80, 8.00, .06, 0), S2+3.92, S2+4.00, .025, STEELP, .7, (), ZINC)
    pipe([(12.72, 7.4, b-.03), (12.72, 7.4, slope(12.72)+.14)], .27, STEELP, ends=False)
def way_back():
    """The closed conveyor that takes small and crushed grains back to the drum's high end. It begins under the crusher floor and hangs from it."""
    x0, x1, y0, y1 = 2.3, 12.75, 6.25, 6.95; n = 9; X = [x0+(x1-x0)*k/n for k in range(n+1)]; z = (C0+C1)/2
    if TWO:
        r = (C1-C0)/2; c = lin(CREAM)
        with spot((x0, 6.6, z), (1, 0, 0)):
            L = x1-x0; smooth(COAT, [(0, r-.05), (.04, r), (L-.04, r), (L, r-.05)], 40, lambda a, o, u: [q*(.86+.14*max(-.3, math.sin(a))) for q in c]); cover(0, r-.05, CREAM, COAT, 0, -1); cover(L, r-.05, CREAM, COAT)
            tint(.72, STEELP); [rev(ZINC, [(q-.045, r-.01), (q-.045, r+.045), (q+.045, r+.045), (q+.045, r-.01)][far():4-far()], 32) for q in [.10]+[x-x0 for x in X[1:-1]]+[L-.10]]; near() and [bolts(x-x0+.05, r+.02, 11, .035) for x in X[1:-1]]
    else:
        mid = V((7.5, 6.6, z))
        for a, b in zip(X, X[1:]): s = round(a*3); plate([(a, y0, C0), (b, y0, C0), (b, y0, C1), (a, y0, C1)], mid, 1.25, s); plate([(b, y1, C0), (a, y1, C0), (a, y1, C1), (b, y1, C1)], mid, 1.25, s); plate([(a, y0, C1), (b, y0, C1), (b, y1, C1), (a, y1, C1)], mid, .80, s)
        [plate([(x, y0, C0), (x, y1, C0), (x, y1, C1), (x, y0, C1)], mid, 1., 2) for x in (x0, x1)]; plate([(x0, y0, C0), (x1, y0, C0), (x1, y1, C0), (x0, y1, C0)], mid, .6, 1); tint(.85, DARK)
        for x in [x0+.05]+X[1:-1]+[x1-.05]: [bar(PAINT, a, b, .08, .05) for a, b in (((x, y0-.01, C0-.02), (x, y0-.01, C1+.02)), ((x, y1+.01, C0-.02), (x, y1+.01, C1+.02)))]; [bar(PAINT, (x, y0-.03, q), (x, y1+.03, q), .08, .05) for q in (C0-.01, C1+.01)]
    tint(.8, DARK); e = P2(0, .12); block(2.42+e, 2.88+e, 6.93, 7.12, z-.24, z+.24, PAINT); motor_on((2.65+e, 7.22, z), (0, 1, 0), P2(.19, .17), .42, None, None, -1)
    [post(9.4, y, C0-.18, .16) for y in (6.05, 7.15)]; girt((9.4, 5.92, C0-.10), (9.4, 7.28, C0-.10), .18, .18); [girt(a, b, .07) for a, b in (((9.4, 6.05, .5), (9.4, 7.15, 3.4)), ((9.4, 7.15, 3.6), (9.4, 6.05, C0-.4)))]; TWO and [block(x-.14, x+.14, 6.35, 6.85, C0-.03, C0+.12, METAL) for x in (9.4,)]
    for x in (11.62, 12.62): [girt((x, y, C0-.14), (x, y, S1-.05), .06) for y in (6.15, 7.05)]; girt((x, 6.1, C0-.08), (x, 7.1, C0-.08), .10, .12)
    zt = P2(5.65, 6.0); ye = 5.4+P2(0, .2); r = .25; a, b = V((2.6, 6.6, C0-.10-P2(0, .2))), V((2.6, ye, zt)); pipe([(2.6, 6.6, C0+P2(.05, .16)), a, b+(b-a).normalized()*.14], r, STEELP, bend=.1, ends=False, every=99); flange_(a.lerp(b, .5), b-a, r)
    with spot((2.6, 5.45+HW, zt+.05), (0, 1, 0)): tint(.7, STEELP); rev(ZINC, [(0, .46), (.05, .46), (.05, .28)], 26)


# ------------------------------------------------------------------ the air: cyclones, bag filter, fan, washer, stack
def dust():
    CX = (4.0, 5.9); y = 6.6; r = P2(.75, .85); zb, zc, zt = P2((8.35, 10.1, 12.), (9.2, 11.3, 13.8)); zi = P2(11.2, 12.8); H0 = P2(7.3, 7.7); zo = zt+.95; q0 = P2(.36, .42)
    for x in CX:
        with here(x, y):
            bright([(zb, .17), (zc, r), (zt-.06, r), (zt+.02, r-.02), (zt+.10, r*.80), (zt+.12, q0*.9)], None, 1., 56); tint(.75, STEELP); rev(ZINC, [(zt-.17, r-.01), (zt-.17, r+.08), (zt-.05, r+.08), (zt-.05, r-.01)], 48); near() and bolts(zt-.035, r+.04, 28, .045); tint(.85, DARK); rev(PAINT, [(zc-.10, r-.03), (zc-.10, r+.11), (zc+.02, r+.11), (zc+.02, r-.01)], 48)
            far() or [bright([(z-.03, r), (z, r+.03), (z+.03, r)], None, .7, 44) for z in (zi-q0-.18,)]; tint(.8, STEELP); rev(ZINC, [(C1-.02, .19), (C1+.05, .19), (C1+.05, .13), (zb+.02, .13)], 18)
        with spot((x, y-.24, (C1+zb)/2), (0, 1, 0)): tint(.85, DARK); rev(PAINT, [(0, 0), (0, .15), (.05, .19), (.43, .19), (.48, .15), (.48, 0)], 20)
        far() or motor_on((x, y+.32, (C1+zb)/2), (0, 1, 0), .09, .20)
    [post(x, q, zc-.02, .18) for x in (3.1, 4.95, 6.8) for q in (5.85, 7.4)]; [girt((2.97, q, zc-.12), (6.93, q, zc-.12), .18, .20) for q in (5.85, 7.4)]; [girt((x, 5.85, z), (x, 7.4, z), .14, .16) for x in (3.1, 4.95, 6.8) for z in (zc-.12, C0-.12)]; far() or [girt((a, 7.4, .5), (b, 7.4, C0-.4), .08) for a, b in ((3.1, 4.95), (6.8, 4.95))]; far() or [girt((a, 5.85, C1+.35), (b, 5.85, zc-.35), .08) for a, b in ((3.1, 4.95), (6.8, 4.95))]
    rd = P2(.42, .48); ya = 4.95; yb = P2(5.74, 5.69); x2, x3 = CX[1]-r+rd+.02, CX[0]-r+q0+.02; duct([(3.05, 3.5, H0+.05), (3.05, 3.5, zi), (3.05, ya, zi), (x2, ya, zi), (x2, yb+.02, zi)], rd, .72, (((3.05, 3.5, P2(9.3, 10.0)), UP), ((4.55, ya, zi), (1, 0, 0))), (True, True)); duct([(x3, ya+.1, zi), (x3, yb+.02, zi)], q0, None, (), (False, True)); inlet(CX[1], y, r, rd, zi, yb); inlet(CX[0], y, r, q0, zi, yb); [girt((x, 5.85, zc-.05), (x, 5.12, zi-P2(.40, .46)), .08) for x in (4.95,)]; girt((3.1, 5.85, zc-.10), (3.05, 4.22, zi-rd-.02), .08); collar((3.05, 4.22, zi), (0, 1, 0), rd, DARK, 1.12, .06)
    zd = P2(8.95, 10.3); y0, y1 = P2((8.0, 11.0), (7.9, 11.1)); xc = P2(1.75, 1.95); rr = P2(.38, .44); xa, xb, yq = P2(1.08, 1.4), P2(2.4, 2.5), y0-.45
    duct([(CX[1], y, zt+.12), (CX[1], y, zo), (xc, y, zo), (xc, y, zd), (xc, yq+.02, zd)], rr, .72, (((4.95, y, zo), (1, 0, 0)), ((xc, y, P2(11.2, 12.8)), UP))); duct([(CX[0], y, zt+.12), (CX[0], y, zo)], q0, None, (), (True, False)); girt((xc+.1, y, zc+.3), (3.1, y, zc+.3), .08); girt((3.1, 5.85, zc+.3), (3.1, 7.4, zc+.3), .08); [girt((3.1, q, zc-.02), (3.1, q, zc+.3), .10) for q in (5.85, 7.4)]
    shaft(xa, xb, yq, y0, zd)
def inlet(cx, cy, r, rd, zi, yf):
    """The flat-sided box through which the gas meets a cyclone's wall along its tangent; the round duct is bolted to its front."""
    x0, x1, z0, z1 = cx-r+.008, cx-r+2*rd+.05, zi-rd-.03, zi+rd+.03; ye = cy-math.sqrt(r*r-(x1-cx)**2)+.05; mid = V((cx, cy, zi)); q = [(x0, yf), (x1, yf), (x1, ye), (x0, cy)]
    plate([(x0, cy, z0), (x0, yf, z0), (x0, yf, z1), (x0, cy, z1)], mid, 1.1, 3); plate([(x1, yf, z0), (x1, ye, z0), (x1, ye, z1), (x1, yf, z1)], V((x0, yf, zi)), 1., 4); [plate([(*p, z) for p in q], V((cx, cy, zi)), v, 5) for z, v in ((z1, 1.), (z0, .8))]
    tint(.85, DARK); box(PAINT, ((x0+x1)/2, yf, zi), (x1-x0+.14, .06, z1-z0+.14))
def shaft(xa, xb, yq, y0, zd):
    """The flat steel shaft that leads the dusty air down the filter's south face and in below the bags."""
    mid = V(((xa+xb)/2, y0, 7.5)); z0, z1 = 6.5, zd+.66; plate([(xa, yq, z0), (xb, yq, z0), (xb, yq, z1), (xa, yq, z1)], mid, 1., 6); plate([(xb, yq, z0), (xb, y0+.02, z0), (xb, y0+.02, z1), (xb, yq, z1)], mid, 1., 7); plate([(xa, y0+.02, z0), (xa, yq, z0), (xa, yq, z1), (xa, y0+.02, z1)], mid, 1., 8); plate([(xa, yq, z1), (xb, yq, z1), (xb, y0+.02, z1), (xa, y0+.02, z1)], mid, .8, 2)
    plate([(xa, y0-.02, 5.95), (xb, y0-.02, 5.95), (xb, yq, z0), (xa, yq, z0)], mid, .9, 6); far() or [faces(STAINLESS, [(x, y0+.02, 5.95), (x, y0+.02, z0), (x, yq, z0)], [(0, 1, 2)[::s]], False, [lin(STEEL, .3)]*3) for x, s in ((xb, -1), (xa, 1))]; tint(.8, P2(DARK, STEELP)); [bar(P2(PAINT, ZINC), a, b, .06, .08) for z in (z0, 7.9, z1-.05) for a, b in (((xa-.02, yq, z), (xb+.02, yq, z)), ((xb+.01, yq, z), (xb+.01, y0, z)), ((xa-.01, yq, z), (xa-.01, y0, z)))]
def bagfilter():
    x0, x1, y0, y1, z0, z1 = P2((1.0, 4.9, 8.0, 11.0, 4.8, 9.6), (.95, 5.0, 7.9, 11.1, 4.9, 12.1)); m = P2(PAINT, ZINC); hue = HALL
    if TWO:
        K = .45; soft(x0, x1, y0, y1, K, [(z0, .3), (z0+.6, 0), (z1-2.1, 0)], COAT, hue, 1., (1.9, 1.5, .85, .05), .12, ('top',), 2); soft(x0, x1, y0, y1, K, [(z1-2.1, -.012), (z1-1.3, -.012)], COAT, DARK, .9, None, .12, ('top', 'foot')); soft(x0, x1, y0, y1, K, [(z1-1.3, 0), (z1-.8, 0), (z1, .55)], COAT, hue, 1., (1.9, 1.5, .85, .05), .12, ('foot',), 4); O = outline(x0, x1, y0, y1, K, 0); [belt(O, z, z+.08, .03, STEELP, .75, (), ZINC) for z in (z0+.65, 7.3, 9.92, z1-.92)]
    else:
        soft(x0, x1, y0, y1, .06, [(z0, 0), (z1, 0)], COAT, hue, 1., (1.3, 1.2, .85, .05), .04, (), 2); tint(.85, DARK); O = outline(x0, x1, y0, y1, .06, 0); [belt(O, z, z+.10, .045, DARK, .85) for z in (z0+.01, z0+1.8, 8.36, z1-.13)]
        for x in (x0+.05, x0+1.3, x1-1.3, x1-.05): [bar(PAINT, (x, y, z0), (x, y, z1-.05), .10, .08) for y in (y0-.02, y1+.02)]
        for y in (y0+.05, y0+1.0, y1-1.0, y1-.05): [bar(PAINT, (x, y, z0), (x, y, z1-.05), .08, .10) for x in (x0-.02, x1+.02)]
    funnel4((x0+.05+P2(0, .3), x1-.05-P2(0, .3), y0+.05+P2(0, .3), y1-.05-P2(0, .3)), z0+.02, (2.7, 3.2, 9.25, 9.75), 2.98, 1., 2); tint(.8, STEELP); tube(ZINC, [(2.95, 9.5, 2.50), (2.95, 9.5, 3.0)], .19, 16); tint(.8, DARK); far() or block(2.72, 3.18, 9.30, 9.70, 2.62, 2.92, PAINT); motor_on((3.32, 9.5, 2.77), (1, 0, 0), .11, .26)
    [post(x, q, z0+.1+P2(0, .45), .20) for x in (x0+.17+HW, x1-.17-HW) for q in (y0+.17+HW, y1-.17-HW)]; a, b, c, d = x0+.17+HW, x1-.17-HW, y0+.17+HW, y1-.17-HW; far() or [girt(p, q, .08) for p, q in (((a, d, .5), (a, c, 3.6)), ((a, d, 3.8), (b, d, 3.0)))]; [girt((a, y, 3.7), (b, y, 3.7), .10) for y in (c, d)]
    k = P2(.08, .62); steps(x1+.10, 8.7, T, z1+1.1, 'E', (.14, .14), True, 2.6, [z0+.5+1.9*i for i in range(P2(3, 4))])
    girt((b, 8.46, 2.4), (x1+.10, 8.46, 2.4), .05); girt((b, c, 2.4), (b, 8.97, 2.4), .08); girt((b, 8.94, 2.4), (x1+.10, 8.94, 2.4), .05)
    fence([(x1-k, 9.05, z1), (x1-k, y1-k, z1), (x0+k, y1-k, z1), (x0+k, y0+k, z1), (x1-k, y0+k, z1), (x1-k, P2(8.35, 8.46), z1)]); far() or [steel_cover(x0+.8+.95*i, x0+1.5+.95*i, 9., 10.15, z1, z1+.12, .04, .9, 'y', .3, i) for i in range(3)]
def exhaust():
    """Main fan, washer and stack."""
    y1 = P2(11.0, 11.1); w = (1.35, 16.); rw, rk = P2((.95, .42), (1.05, .5)); ze = P2(8.98, 10.6); rf = P2(1.08, 1.22); r = P2(.40, .46); top = P2(16.6, 20.5); z1, z2 = P2((7.6, 8.4), (9.0, 9.9))
    duct([(2.2, y1-.02, ze), (2.2, y1+.62, ze), (2.2, y1+.62, 2.), (2.2, 12.62, 2.)], r, .55, (((2.2, y1+.62, 6.6), UP), ((2.2, y1+.62, 4.0), UP))); [girt((2.2, y1-.02, z), (2.2, y1+.24, z), .10) for z in (5.4, 7.8)]
    plinth(1.36, 3.04, 12.52, 13.68, .92); plinth(1.72, 2.68, 13.74, 14.74, 1.52); blower((2.2, 13.1, 2.0), (0, 1, 0), rf, .90, P2(INOX, None)); motor_on((2.2, 13.86, 2.0), (0, 1, 0), .32, .70, None, 1.52); tint(.8, DARK); rev_at((2.2, 13.55, 2.0), (0, 1, 0), [(0, .30), (.05, .30), (.05, .13), (.31, .13), (.31, 0)], 18)
    x = 1.35; rr = P2(.38, .44); tint(.8, STEELP); funnel4((x-rr, x+rr, 13.1-rr, 13.1+rr), 3.35, (x-rr*.86, x+rr*.86, 12.74, 13.46), 2.0, 1., 3); duct([(x, 13.1, 3.32), (x, 13.1, 4.4), (x, w[1]-rw*.85, 4.4)], rr, .60, (((x, w[1]-rw-.13, 4.4), (0, 1, 0)),), (True, False))
    with here(*w):
        tint(.78); rev(CON, [(T, rw+.22), (.36, rw+.22), (.38, rw+.20), (.38, 0)], 40); tint(.6, STEELP); rev(ZINC, [(.38, rw+.14), (.46, rw+.14), (.46, rw)], 40); near() and bolts(.48, rw+.08, 16, .06); bright([(.46, rw), (z1, rw), (z2, rk), (top, rk)], None, 1., 48); d = lin('5b5853'); rev(COAT, [(top, rk-.05), (top-.5, rk-.05), (top-1.4, rk-.05), (top-1.4, 0)], 32, [[q*k for q in d] for k in (.6, .22, .05, .02)]); tint(1., 'c9c6bf'); rev(STAINLESS, [(top-.06, rk), (top-.06, rk+.035), (top, rk+.035), (top, rk-.052)], 40)
        far() or [bright([(z-.06, rw), (z-.06, rw+.06), (z+.06, rw+.06), (z+.06, rw)], None, .7, 44) for z in (2.1, 5.55, z1-.15)]; [(tint(.8, STEELP), rev(ZINC, [(z-.05, rk-.01), (z-.05, rk+.07), (z+.05, rk+.07), (z+.05, rk-.01)], 32), near() and bolts(z+.06, rk+.04, 14, .04)) for z in P2((8.62, 11.0, 13.8), (10.15, 13., 16.4))]; stripe(rk, P2(14.9, 18.4), P2(15.75, 19.4), DARK, 48)
        manhole(polar(rw-.02, math.radians(-40), 1.25), polar(1, math.radians(-40)), .26)
    yn = w[1]+rw; run([(1.35, yn-.04, 1.05), (1.35, 17.45, 1.05), (1.35, 17.45, LIQ), (1.66, 17.45, LIQ)], .07, STEELP, (True, False), .16) if not TWO else run([(1.35, yn-.04, 1.05), (1.35, 17.45, 1.05), (1.35, 17.45, LIQ), (1.66, 17.45, LIQ)], .07, STEELP, (False, False), .16); joints([((1.35, yn+.07, 1.05), (0, 1, 0))], .07) if TWO else None; inline_pump((2.0, 17.45, LIQ), (1, 0, 0), .72, MOT); zs = P2(6.6, 7.9); run([(2.33, 17.45, LIQ), (2.75, 17.45, LIQ), (2.75, 17.45, zs), (2.75, 16., zs), (1.35+rw-.03, 16., zs)], .07, STEELP, (False, True), .16, every=99); joints([((2.75, 17.45, z), UP) for z in (2.8, 5.4)], .07)
    [girt((w[0]+rw*.72, w[1]+rw*.66, z), (2.75, 17.45, z), .06) for z in (3.4, P2(5.9, 6.9))]; run([(1.35, w[1]-rw+.04, 1.6), (1.35, 14.75, 1.6), (.7, 14.75, 1.6), (.7, 14.75, LIQ), (.7, 9.98, LIQ), (1.86, 9.98, LIQ)], .07, STEELP, (True, False), .16); joints([((1.68, 9.98, LIQ), (1, 0, 0))], .07); [prop(.7, q, T, LIQ-.06, .09) for q in (11.0, 13.2)]        # the washer's overflow runs down into the slurry tank
def blower(p, d, r, w, hue=None):
    """A round fan casing across `d` with two bolted rims, stiffening ribs and a hub plate."""
    p, d = V(p), V(d); m = COAT
    with spot(p-d*w/2, d):
        if hue and hue != INOX: c = lin(hue); smooth(COAT, [(0, r), (w, r)], 48, lambda a, o, u: [q*(.86+.14*math.sin(a)) for q in c])
        else: bright([(0, r), (w, r)], None, 1., 48)
        for z, s in ((0, -1), (w, 1)):
            tint(.85, DARK); rev(PAINT, [(z-.045, r-.02), (z-.045, r+.09), (z+.045, r+.09), (z+.045, r-.02)], 44); near() and bolts(z+s*.05, r+.045, 24, .045); n = 30 if near() else 18 if not far() else 12; c = lin(hue if hue and hue != INOX else STEEL, .9 if hue and hue != INOX else .55)
            P_ = [polar(q, math.tau*i/n, z) for q in (r, r*.55, r*.28) for i in range(n)]; wv = lambda i, k: [q*(1.+(.35*math.cos(2*math.tau*i/n+.8) if not hue or hue == INOX else .06*math.cos(math.tau*i/n)))*k for q in c]; F = [(n*j+i, n*j+(i+1) % n, n*j+n+(i+1) % n, n*j+n+i) for j in (0, 1) for i in range(n)]+[tuple(2*n+i for i in range(n))]; faces(COAT, P_, F if s > 0 else [f[::-1] for f in F], False, [wv(i, k) for k in (.95, 1.1, .7) for i in range(n)])
            if not far(): tint(.8, hue or STEELP); [bar(COAT, polar(r*.36, a, z+s*.012), polar(r*.96, a, z+s*.012), .05, .05) for a in (math.tau*(i+.5)/8 for i in range(8))]
def air():
    """Compressed air for the filter's pulses: compressor, vessel, a thin pipe up the filter's north side to a header on its roof."""
    y1, z1 = P2((11.0, 9.6), (11.1, 12.1)); yh = P2(10.6, 10.3); zh = z1+.24; plinth(3.12, 4.68, 15.02, 16.28, .30)
    if TWO: a = soft(3.2, 4.6, 15.1, 16.2, .14, [(.30, 0), (1.62, 0), (1.75, .10)], COAT, CASE, 1., (1.2, .8, .3, .03), .06)
    else: soft(3.2, 4.6, 15.1, 16.2, .06, [(.30, 0), (1.70, 0)], COAT, CASE, 1., (1.2, .8, .3, .03), .05)
    louvres((3.35, 15.1), (4.1, 15.1), .7, 1.4, 5, None, None, .03); louvres((4.2, 16.2), (3.6, 16.2), .7, 1.4, 5, None, None, .03); near() and junction((4.6, 15.5, 1.2), (1, 0, 0), P2(1, 0), .6); far() or fan(3.65, 15.65, P2(1.70, 1.75), .28, DARK); c = (3.45, 17.1)
    with here(*c): bright([(.62, .18), (.72, .42), (2.36, .42), (2.52, .34), (2.60, .10)], None, 1., 30); far() or [bright([(z-.03, .42), (z-.03, .45), (z+.03, .45), (z+.03, .42)], None, .7, 26) for z in (1.0, 2.1)]
    [bar(frame(.8), (c[0]+.33*a, c[1]+.33*b, T), (c[0]+.33*a, c[1]+.33*b, 1.0), .06) for a, b in SQUARE]; relief((c[0], c[1], 2.62), math.radians(180)); pipe([(3.45, 16.18, 1.2), (3.45, 16.72, 1.2)], .04, STEELP, ends=False)
    wire([V(p) for p in ((3.8, 16.90, 2.2), (3.8, 11.9, 2.2), (3.2, 11.9, 2.2), (3.2, y1+.18, 2.2), (3.2, y1+.18, zh), (3.2, yh, zh))], .038, 'a09c98', .9, ZINC); tint(.85, STEELP); tube(ZINC, [(1.7, yh, zh), (4.2, yh, zh)], .085, 14); far() or [block(x-.05, x+.05, yh-.05, yh+.05, z1-.02, zh-.06, METAL) for x in (1.8, 4.1)]; [girt((3.2, y1-.03, z), (3.2, y1+.20, z), .045) for z in P2((5.4, 7.0, 8.9), (5.9, 7.8, 9.6))]; prop(3.8, 14.4, T, 2.18, .08); prop(3.8, 12.3, T, 2.18, .08); near() and [tube(ZINC, [(1.95+.5*i, yh, zh+.02), (1.95+.5*i, yh+.0, zh+.20), (1.95+.5*i, yh-.32, zh+.20), (1.95+.5*i, yh-.32, z1+.10)], .035, 7) for i in range(5)]


# ------------------------------------------------------------------ hot air
def heater():
    """Fresh air through a filter and past steam coils, a fan, and the insulated duct to the drum's low end."""
    if TWO:
        x0, x1, y0, y1 = 5.93, 9.9, 7.65, 10.8; K = .45; sk = (2.0, 1.6, .85, .05); soft(x0, x1, y0, y1, K, [(T, .04), (.62, .04)], COAT, DARK, .8, None, .10, ('top',)); soft(x0, x1, y0, y1, K, [(.62, 0), (3.95, 0)], COAT, HALL, 1., sk, .12, ('top',), 2); soft(x0, x1, y0, y1, K, [(3.95, .02), (4.02, .02)], COAT, DARK, .8, None, .1, ('top', 'foot')); soft(x0, x1, y0, y1, K, [(4.02, 0), (5.0, 0), (5.6, .45)], COAT, HALL, 1., sk, .12, ('foot',), 5)
        louvres((x0, y1-.6), (x0, y0+.6), 1.0, 3.75, 9); louvres((x0+.6, y0), (x0+2.3, y0), 1.0, 3.6, 9, STEELP); tint(.85, STEELP); block(8.55, 9.45, y0-.03, y0+.01, .70, 2.65, ZINC); tint(.55, STEELP); far() or (block(8.62, 9.38, y0-.045, y0-.03, .78, 2.57, ZINC), bar(ZINC, (8.72, y0-.09, 1.5), (8.72, y0-.09, 1.85), .035)); soft(7.55, 8.95, 8.45, 9.95, .14, [(5.5, 0), (6.02, 0), (6.14, .08)], COAT, 'a5a7a4', 1., None, .06); fan(8.25, 9.2, 6.14, .46, STEELP)
        duct([(8.9, y1-.08, 4.38), (8.9, 11.86, 4.38)], .42, None, (((8.9, 11.28, 4.38), (0, 1, 0)),), (False, False)); steps(6.5, y1+.10, T, 6.7, 'N', .14, False, 2.4, [1.0, 2.9, 4.7]); near() and junction((x1, 9.9, 1.7), (1, 0, 0), 0, .9)
    else:
        x0, x1, y0, y1 = 5.8, 7.6, 7.75, 10.65; mid = V((6.7, 9.2, 2.2)); plinth(x0-.05, x1+.05, y0-.05, y1+.05, .38); C_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4): a, b = C_[i], C_[(i+1) % 4]; plate([(*a, .38), (*b, .38), (*b, 4.0), (*a, 4.0)], mid, 1.05, 3+2*i)
        steel_lid(x0-.02, x1+.02, y0-.02, y1+.02, 4.0, .04, .85, 'y'); O = outline(x0, x1, y0, y1, .02, 0); [belt(O, z, z+.10, .045, DARK, .85) for z in (.40, 2.1, 3.92)]; tint(.85, DARK); [bar(PAINT, (x, y, .4), (x, y, 4.), .09) for x, y in C_]; [bar(PAINT, (x, y, .4), (x, y, 4.), .07, .06) for x in (6.7,) for y in (y0-.01, y1+.01)]
        louvres((x0, y1-.2), (x0, y0+.2), .60, 1.98, 5); louvres((x0, y1-.2), (x0, y0+.2), 2.28, 3.80, 5)
        with spot((7.58, 9.2, 1.95), (1, 0, 0)): bright([(0, .98), (.10, .98), (.36, .70), (.42, .70)], None, .95, 36)
        plinth(7.92, 8.94, 8.36, 10.04, .82); plinth(9.0, 9.98, 8.86, 9.54, 1.55); blower((8.42, 9.2, 1.95), (1, 0, 0), 1.18, .86, CASE); motor_on((9.12, 9.2, 1.95), (1, 0, 0), .30, .66, None, 1.55); tint(.8, DARK); rev_at((8.85, 9.2, 1.95), (1, 0, 0), [(0, .28), (.05, .28), (.05, .12), (.27, .12), (.27, 0)], 18)
        funnel4((8.02, 8.82, 7.80, 8.60), 3.10, (8.0, 8.84, 7.98, 8.62), 1.95, 1., 4)
    z = 3.9; r = P2(.38, .40); q = 5.9+P2(0, .2); a = [(8.42, 8.2, 3.06), (8.42, 8.2, z)] if not TWO else [(10.03, 8.2, z)]; TWO and neck(9.5, 10.05, 7.74, 8.66, 3.44, 4.36); duct(a+[(13.8, 8.2, z), (13.8, q+.0, z)], r, .62, (((11.4 if not TWO else 11.7, 8.2, z), (1, 0, 0)),)); tint(.8, STEELP); rev_at_((13.8, q+.05, z), (0, 1, 0), [(-.05, .50), (.0, .50), (.05, r)], 26); girt((10.3, 8.2, z-.45), (13.1, 8.2, z-.45), .10); [girt((x, 8.2, z-.45), (x, 8.2, z-r+.03), .08) for x in (10.62, 12.7)]
def neck(x0, x1, y0, y1, z0, z1):
    """A square steel neck on the heater's east wall. It starts inside the case, so that it closes over the cut corner as well."""
    mid = V((x0, (y0+y1)/2, (z0+z1)/2)); [plate(q, mid, 1., 3+i) for i, q in enumerate((((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))))]; tint(.85, DARK); box(PAINT, (x1, mid.y, mid.z), (.06, y1-y0+.10, z1-z0+.10))
def rev_at_(p, d, prof, n):
    with spot(p, d): rev(ZINC, prof, n)
def steam():
    """East edge, safety valve, up and west through the tower into the heater; what turns to water serves the washer and fills the pellets' tank."""
    xe = P2(7.6, 9.9); z = 3.68; port_at('E', 9., .12, STEELP, HEAT, .30); run([(17.70, 9., HEAT), (17.4, 9., HEAT), (17.4, 9., z), (xe-.03, 9., z)], .12, STEELP, (False, True), .24, every=99); valve((17.4, 9., 1.9), (0, 1, 0), .14, .34); joints([((x, 9., z), (1, 0, 0)) for x in (15.4, 13.6, 11.2)], .12); post(16.1, 9., z-.14, .12); relief((16.8, 9., z+.10), math.radians(90)); girt((13.1, 9., z-.16), (12.9, 9., z-.16), .10); girt((10.3, 9., z-.16), (10.5, 9., z-.16), .10)
    x0 = P2(5.8, 5.93); rw = P2(.95, 1.05); xr = x0-.19; run([(x0+.02, 10.3, .55), (xr, 10.3, .55), (xr, 10.3, 2.25), (xr, 11.4, 2.25), (3.45, 11.4, 2.25), (3.45, 11.4, .55), (3.45, 14.75, .55), (2.95, 14.75, .55), (2.95, 16., .55), (1.35+rw-.02, 16., .55)], .05, STEELP, (False, True), .12); tint(.7, DARK); far() or box(PAINT, (3.45, 12.3, .55), (.17, .26, .18)); prop(4.5, 11.4, T, 2.21, .08); far() or girt((x0+.02, 10.3, 1.75), (xr, 10.3, 1.75), .045); saddles([(3.45, 12.9, .55, .05), (2.95, 15.4, .55, .05)], 'y')


# ------------------------------------------------------------------ the bed, the cold air, the coating drum
def bed():
    """The right size floats on air over a plate with holes: at G1 cold air, at G2 first warm, then cold and dry. Under it a closed screw, at G2 the coating drum."""
    if TWO: return bed2()
    x0, x1, y0, y1 = 6.1, 11.6, 12., 14.; z0, z1, z2 = 3.2, 4.25, 6.; mid = V((8.85, 13, 4.8)); X = [x0, 7.9, 9.7, x1]
    for a, b in zip(X, X[1:]):
        for lo, hi, v in ((z0, z1, .9), (z1, z2, 1.05)): plate([(a, y0, lo), (b, y0, lo), (b, y0, hi), (a, y0, hi)], mid, v, round(a+lo)); plate([(b, y1, lo), (a, y1, lo), (a, y1, hi), (b, y1, hi)], mid, v, round(a+lo)+2)
        plate([(a, y0, z2), (b, y0, z2), (b, y0+.35, z2+.4), (a, y0+.35, z2+.4)], mid, .9, round(a)); plate([(b, y1, z2), (a, y1, z2), (a, y1-.35, z2+.4), (b, y1-.35, z2+.4)], mid, .9, round(a))
    for x, s in ((x0, 1), (x1, -1)): plate([(x, y1, z0), (x, y0, z0), (x, y0, z2), (x, y1, z2)], mid, 1., 5+s); plate([(x, y1, z2), (x, y0, z2), (x+s*.35, y0+.35, z2+.4), (x+s*.35, y1-.35, z2+.4)], mid, .9, 5)
    steel_lid(x0+.35, x1-.35, y0+.35, y1-.35, z2+.4, .02, .8); tint(.4, STEELP); block(x0, x1, y0, y1, z0-.04, z0, ZINC); O = outline(x0, x1, y0, y1, .02, 0); [belt(O, z-.05, z+.05, .045, DARK, .85) for z in (z0+.05, z1, z2)]; tint(.85, DARK); [bar(PAINT, (x, y, z0), (x, y, z2), .08, .07) for x in X for y in (y0-.01, y1+.01)]
    for x in (7.0, 8.8, 10.65):
        for y, s in ((y0, -1), (y1, 1)):          # sight glasses: a short neck, a pane, and the grains that dance behind it
            with spot((x, y, z1+.82), (0, s, 0)):
                tint(.9, DARK); rev(PAINT, [(.0, .33), (.16, .33), (.16, .25)], 26); far() or rev(PAINT, [(.16, .25), (.02, .25)], 24); faces(LIT, [polar(.25, math.tau*i/16, .015) for i in range(16)], [tuple(range(16))]); near() and bolts(.17, .29, 10, .04)
                u = PLACE[-1].to_3x3().inverted() @ UP; a0 = math.atan2(u.y, u.x)+math.pi; F = [polar(.245, a0+math.radians(-75+150*i/12), .03) for i in range(13)]; faces(GRAIN_, F, [tuple(range(13))], False, [[1.]*3]*13, [(p.x/.8+.3, p.y/.8+.3) for p in F]); see([polar(.25, math.tau*i/16, .12) for i in range(16)]) if not far() else None
    [post(x, q, z0-.02, .20) for x in (6.4, 8.8, 11.2) for q in (y0+.45, y1-.45)]; far() or [girt((a, y1-.45, .5), (b, y1-.45, 2.9), .08) for a, b in ((6.4, 8.8), (11.2, 8.8))]; [girt((x, y0+.45, 2.2), (x, y1-.45, 2.2), .10) for x in (6.4, 11.2)]
    housing(x0-.62, x0+.02, 12.5, 13.5, .06, [(2.9, .1), (3.4, 0), (z1+.5, 0), (z1+.8, .12)], None, 1., 3, ((0, 2), (1, 2), (2, 2)), True, True); tint(.8, STEELP); tube(ZINC, [(5.79, 13., 1.32), (5.79, 13., 2.95)], .20, 18); flange_((5.79, 13., 2.72), UP, .20); flange_((5.79, 13., 1.48), UP, .20)
    with spot((5.4, 13., 1.12), (1, 0, 0)):          # the closed screw
        L = 6.70; bright([(0, .24), (L, .24)], None, 1.05, 28); [(tint(.8, DARK), rev(PAINT, [(z-.04, .23), (z-.04, .31), (z+.04, .31), (z+.04, .23)], 24)) for z in (.05, 2.2, 4.4, L-.05)]; cover(0, .24, '6b6b69', None, 0, -1)
    [post(x, 13., .90, .11) for x in (6.6, 9.0, 10.9)]; motor_on((5.22, 13., 1.12), (-1, 0, 0), .19, .46, None, .55); plinth(4.52, 5.30, 12.76, 13.24, .55)
    steps(11.27, y1+.12, T, z2+1.5, 'N', .16, False, 2.4, [3.3, 4.5, 5.7]); k = .4; h = z2+.4; fence([(11.22, 12.4, h), (11.22, 13.05, h)]); fence([(10.85, y1-k, h), (x0+k, y1-k, h), (x0+k, y0+k, h), (10.45, y0+k, h)])
def bed2():
    x0, x1, y0, y1 = 5.2, 11.75, 11.75, 14.25; z0, z1, z2 = 3.75, 4.97, 7.2; K = .4; a, b = z1+.72, z1+1.55; sk = (2.0, 1.4, .85, .05); O = outline(x0, x1, y0, y1, K, 0); mid = V(((x0+x1)/2, 13, 0)); up = lambda p, z: V((p.x, p.y, z)); inn = [p+(mid-p).normalized()*.06 for p in O]
    lo = soft(x0, x1, y0, y1, K, [(z0, .12), (z0+.35, 0), (a, 0)], COAT, HALL, 1., sk, .10, ('top',), 2); hi = soft(x0, x1, y0, y1, K, [(b, 0), (z2, 0), (z2+.55, .5)], COAT, HALL, 1., sk, .10, ('foot',), 4); seam(lo[1]); seam(hi[0]); belt(O, z1-.05, z1+.05, .04, STEELP, .75, (), ZINC)
    for i in range(8):
        p, q, c, d = O[i], O[(i+1) % 8], inn[i], inn[(i+1) % 8]; tint(.9, HALL); faces(COAT, [up(p, a), up(q, a), up(d, a), up(c, a)], [(0, 1, 2, 3)]); see([up(p.lerp(c, .5), a), up(q.lerp(d, .5), a), up(q.lerp(d, .5), b), up(p.lerp(c, .5), b)]); tint(.8, STEELP); n = max(1, round((q-p).length/1.2)); far() and n > 1 or [bar(STAINLESS, up(p.lerp(c, .4).lerp(q.lerp(d, .4), j/n), a), up(p.lerp(c, .4).lerp(q.lerp(d, .4), j/n), b), .06) for j in range(n)]
    tint(1.); faces(LIT, [up(p, b+.01) for p in inn], [tuple(range(8))[::-1]]); [faces(LAMP, [(p, y, b), (q, y, b), (q, y+.07, b), (p, y+.07, b)], [(3, 2, 1, 0)]) for p, q in ((5.7, 7.8), (8.4, 11.2)) for y in (12.0, 13.95)]; e = random.Random(9)
    # the grains float a hand's breadth over the sill; a wall at x 8.1 parts the warm east from the cold west
    n = 44 if near() else 20 if not far() else 12; edge = []; D = [(inn[(i+1) % 8]-inn[i]) for i in range(8)]; whole = sum(v.length for v in D)
    for j in range(n):              # calm along the glass, bubbling in the middle; at its edge the sheet turns down behind the sill
        t = whole*j/n; i = 0
        while t > D[i].length: t -= D[i].length; i += 1
        edge.append(inn[i]+D[i].normalized()*t)
    F_ = [(1., -.16, 0), (1., .035, 0), (.93, .045, .15), (.78, .06, .8), (.55, .06, 1.), (.28, .06, 1.), (0., .06, 1.)] if near() else [(1., -.16, 0), (1., .035, 0), (.75, .08, .5), (0., .08, .5)]
    sheet_of([[V((mid.x+(p.x-mid.x)*k, mid.y+(p.y-mid.y)*k, a+h+w*(.05*math.sin(p.x*k*4.1+p.y*2.3)+(e.uniform(-.03, .05) if near() and k else 0)))) for p in edge] for k, h, w in F_], lambda j, i: .7 if j == 0 else 1., lambda j, i, v: tuple(v.xy) if j else tuple((v+(v-mid).to_2d().normalized().to_3d()*.2).xy), True)
    grains_([(x, y, a+.10+.26*e.random()**2*(1-((y-13)/1.2)**2)) for x, y in ((e.uniform(x0+.6, x1-.6), 13+1.05*e.uniform(-1, 1)) for _ in range(44))], (.034, .05), 12); tint(.8, STEELP); block(8.07, 8.13, y0+.07, y1-.07, a-.3, b, ZINC)
    A0, B0 = 4.45, 11.85; soft(A0, B0, y0, y1, .3, [(T, .04), (.70, .04)], COAT, DARK, .8, None, .08, ('top',)); K_ = .3; rows = housing(A0, B0, y0, y1, K_, [(.70, 0), (3.35, 0), (3.45, .06)], None, 1., 6, ((0, 4),)); O2 = outline(A0, B0, y0, y1, K_, 0); [belt(O2, z, z+.07, .03, STEELP, .7, () if z > 2.7 else (4,), ZINC) for z in (1.28, 2.84)]
    x, zc, r = 5.45, 2.03, .62; p, q = (B0-K_, y1), (A0+K_, y1); u = B0-K_-x; walled(p, q, .70, 3.35, (u-.70, u+.70, zc-.70, zc+.70), (8, 13), None, 1., 7)         # north side: a round window in a square plate, and the drum that coats the grains behind it
    with spot((x, y1, zc), (0, 1, 0)):
        n = 28 if near() else 16 if not far() else 12; at = PLACE[-1].to_3x3().inverted() @ UP; a0 = math.atan2(at.y, at.x); ring = [polar(r, a0+math.pi/4+math.tau*i/n, 0) for i in range(n)]; sq = []
        for v in ring: k = .71/max(abs(v.x), abs(v.y)); sq.append(V((v.x*k, v.y*k, 0)))
        tint(.75, STEELP); faces(ZINC, ring+sq, [(i, n+i, n+(i+1) % n, (i+1) % n)[::1] for i in range(n)]); tint(.85, DARK); rev(PAINT, [(-.02, r+.11), (.08, r+.11), (.08, r)], 32); near() and bolts(.09, r+.055, 18, .045); tint(.7, STEELP); rev(ZINC, [(.08, r), (-.10, r)], 28)
        c = lin('8b8e8d'); m = 24 if near() else 12; rev(COAT, [(-.12, r+.10), (-1.6, r+.10), (-1.6, 0)], m, [[v*.7 for v in c], [v*.25 for v in c], [v*.12 for v in c]]); faces(COAT, [polar(q_, math.tau*i/m, -.10) for q_ in (r, r+.12) for i in range(m)], [(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)], False, [[v*.4 for v in c]]*(2*m)); far() or [(tint(.55, '8b8e8d'), lath(COAT, a0+math.tau*(k+.2)/7, -1.3, -.16, r-.05, r+.09, .03)) for k in range(7)]
        a1 = a0+math.pi+math.radians(24); F = [polar(r+.06, a1+math.radians(-62+124*i/12), -.17) for i in range(13)]; faces(GRAIN_, F, [tuple(range(13))], False, [[.95]*3]*13, [(v.x/TILE+.1, v.y/TILE+.2) for v in F]); lo_, hi_ = F[0], F[-1]; faces(GRAIN_, [lo_, hi_, hi_-UP*1.1, lo_-UP*1.1], [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[1.]*3]*2+[[.35]*3]*2, [(0, 0), (.9, 0), (.9, .9), (0, .9)]); e = random.Random(2); near() and grains_([lo_.lerp(hi_, e.random())-UP*e.random()*.5+V((0, 0, .02)) for _ in range(12)]+[V(polar((r-.08)*e.random()**.5, a1+e.uniform(-.9, .9), -.155)) for _ in range(14)], (.03, .044), 4); see([polar(r, math.tau*i/20, .05) for i in range(20)])
    [post(x, q, z0+.15, .20, 3.40, False) for x in (5.7, 8.5, 11.2) for q in (y0+.45, y1-.45)]; tint(.8, STEELP); housing(11.80, 12.10, 12.7, 13.3, .04, [(.75, 0), (1.5, 0)], None, .9, 2, ((0, 6),)); plinth(3.70, 4.44, 12.72, 13.28, 1.30); tint(.85, DARK); block(4.20, 4.47, 12.70, 13.30, 1.30, 2.05, PAINT); motor_on((4.12, 13., 1.68), (-1, 0, 0), .22, .34, None, 1.30)
    housing(x0-.62, x0+.02, 12.45, 13.55, .10, [(3.30, .02), (z1+.4, 0), (z1+.9, .2)], None, 1., 3, ((0, 2), (1, 2)), True, True); steps(10.92, y1+.12, T, z2+1.65, 'N', .16, True, 2.4, [1.6, 2.9, 4.3, 6.4]); k = .6; h = z2+.55; fence([(11.22, 12.35, h), (11.22, 13.05, h)]); fence([(10.58, y1-k, h), (x0+k, y1-k, h), (x0+k, y0+k, h), (10.45, y0+k, h)])
def bed_air():
    z2 = P2(6.4, 7.75); zz = P2(7.95, 9.3); xx = P2(6.9, 6.4); r = P2(.32, .38); duct([(xx, 13., z2-.03), (xx, 13., zz), (4.1, 13., zz), (4.1, P2(10.98, 11.08), zz)], r, .5); post(4.1, 12.1, zz-r+.02, .13); girt((4.1, 12.1, P2(5.0, 5.4)), (4.1, P2(10.9, 11.0), P2(5.0, 5.4)), .08)
def cold():
    if TWO:
        a, b, q0, q1 = 6.3, 11.95, 15.16, 17.8; K = .3; sk = (2.0, 1.5, .85, .05); soft(a, b, q0, q1, K, [(T, .04), (.62, .04)], COAT, DARK, .8, None, .10, ('top',)); soft(a, b, q0, q1, K, [(.62, 0), (4.30-.42, 0)], COAT, HALL, 1., sk, .12, ('top',), 6); soft(a, b, q0, q1, K, [(3.88, .02), (3.96, .02)], COAT, DARK, .8, None, .1, ('top', 'foot')); soft(a, b, q0, q1, K, [(3.96, 0), (5.0, 0), (5.55, .45)], COAT, HALL, 1., sk, .12, ('foot',), 7)
        louvres((8.85, q1), (6.85, q1), 1.0, 3.70, 9); louvres((11.4, q1), (9.4, q1), 1.0, 3.70, 9, STEELP); duct([(7.2, 14.14, 4.38), (7.2, 15.25, 4.38)], .45, None, (((7.2, 14.70, 4.38), (0, 1, 0)),), (False, False))
        with here(10.2, 16.48): bright([(5.5, .80), (6.32, .80), (6.46, .70), (6.52, .22)], None, 1., 44); tint(.8, DARK); [rev(PAINT, [(z-.04, .79), (z-.04, .86), (z+.04, .86), (z+.04, .79)], 40) for z in (5.62, 6.20)]; near() and bolts(6.25, .83, 20, .04)
        motor_up((10.2, 16.48), 6.52, .20, .45, MOT); [fan(7.42+1.33*k, 16.48, 5.55, .55, STEELP) for k in (0, 1)]; steps(9.65, 15.04, T, 6.65, 'S', .14, False, 2.4, [1.0, 2.9, 4.7]); near() and junction((a, 16.9, 1.9), (-1, 0, 0), 0, .9); return
    blower((8.42, 16.3, 1.7), (1, 0, 0), .98, .86, CASE); plinth(7.90, 8.95, 15.58, 17.02, .80); plinth(6.88, 7.72, 15.98, 16.62, 1.36); motor_on((7.70, 16.3, 1.7), (-1, 0, 0), .28, .62, None, 1.36); tint(.8, DARK); rev_at((7.99, 16.3, 1.7), (-1, 0, 0), [(0, .26), (.05, .26), (.05, .11), (.29, .11), (.29, 0)], 18)
    with spot((8.85, 16.3, 1.7), (1, 0, 0)): bright([(0, .60), (.10, .60), (.57, .60)], None, 1., 32)
    flange_((9.18, 16.3, 1.7), (1, 0, 0), .60); a, b, q0, q1 = 9.4, 11.3, 15.2, 17.4; housing(a, b, q0, q1, .12, [(T, 0), (2.45, 0), (2.85, .3)], None, 1., 5); O = outline(a, b, q0, q1, .12, 0); [belt(O, z, z+.10, .03, DARK, .85) for z in (T, 2.38)]; louvres((b, 15.45), (b, 17.15), .55, 2.2, 6); louvres((11.05, q1), (9.65, q1), .55, 2.2, 6)
    funnel4((8.06, 8.78, 15.19, 15.91), 2.92, (8.02, 8.82, 15.36, 15.94), 1.75, 1., 4); duct([(8.42, 15.55, 2.88), (8.42, 15.55, 3.72), (8.42, 13.98, 3.72)], .34, .45)


# ------------------------------------------------------------------ the second lift, the silo, the product, the coating tanks
def lift2():
    x0, x1, y0, y1 = 12.05, 13.1, 12.58, 13.42; hue = LIFT; K = P2(.03, .12); housing(x0-.04, x1+.04, y0-.04, y1+.04, K, [(T, 0), (1.54, 0), (1.6, .04)], None, .95, 2, (), False); zt = T2-1.4; housing(x0, x1, y0, y1, K, [(1.6, 0), (zt, 0)], hue, 1., 1, (), False); O = outline(x0, x1, y0, y1, K, 0); [belt(O, z, z+.09, .035, P2(DARK, STEELP), .85, (), P2(PAINT, ZINC)) for z in [1.6+(T2-3.)*q/5 for q in range(1, 5)]]
    housing(x0-.12, x1+.12, y0-.1, y1+.1, .16, [(zt, .10), (T2-1.15, 0), (T2-.4, 0), (T2, .25)], None, 1.05, 3, (), True, True); zb = T2-2.3; grating(11.9, 13.25, 13.46, 14.4, zb); [girt((x, 14.3, zb-.08), (x, 13.42, zb-1.2), .08) for x in (12.1, 13.05)]; fence([(12.85, 14.35, zb), (13.2, 14.35, zb), (13.2, 13.5, zb)]); fence([(12.25, 14.35, zb), (11.95, 14.35, zb), (11.95, 13.5, zb)]); steps(12.55, 14.48, T, zb+1.1, 'N', 1.08, T2 > 14, 2.4, [zb*f for f in (.16, .34, .52, .70)]+[zb-.10])
    motor_on((12.58, 13.72, T2-.8), (0, 1, 0), .17, .38); tint(.85, DARK); block(12.38, 12.78, 13.50, 13.60, T2-1.02, T2-.58, PAINT); tint(.8, FRAME); block(12.33, 12.83, 13.44, 14.16, T2-1.10, T2-1.03, METAL)
    [girt((13.05, 13+t, z), (15.4-math.sqrt(RS**2-t*t)+.02, 13+t, z), .08) for z in P2((4.4, 8.3), (5.2, 10.)) for t in (-.25, .25)]
    top = P2(8.9, 11.6); k = P2(.8, 1.0); a, b = V((13.16, 13., T2-1.2)), V((14.95, 13., top+k+.45)); pipe([a-(b-a).normalized()*.36, b, (14.95, 13., top+k*.55)], .22, STEELP, bend=.2, ends=False, every=99); flange_(a.lerp(b, .22), b-a, .22); flange_(a.lerp(b, .55), b-a, .22); flange_((14.95, 13., top+k*.80+.12), UP, .22)
def silo():
    c = (15.4, 13.); zc, zt = P2((3.6, 8.9), (3.75, 11.6)); k = P2(.8, 1.0); hue = SILO
    with here(*c):
        wall(RS, zc, zt, hue, 3, 5, None, 50, 1.); n = P2(3, 4); prof = [(zt, RS), (zt+.05, RS-.02), (zt+.12, RS-.10), (zt+k*.62, RS*.52), (zt+k*.88, RS*.28), (zt+k, .30)]; lid(prof, hue, 50, 1.); stripe(RS, zt-1.35, zt-.55, DARK, 72); m = P2(PAINT, ZINC); q = P2(DARK, STEELP)
        tint(.85, q); [rev(m, [(z-.06, RS-.01), (z-.06, RS+.06), (z+.06, RS+.06), (z+.06, RS-.01)], 56) for z in P2((6.2, zt-.02), (6.4, 9.0, zt-.02))]; tint(.85, DARK); rev(PAINT, [(zc-.42, RS-.24), (zc-.42, RS+.02), (zc+.12, RS+.07), (zc+.12, RS-.01)], 56); near() and bolts(zc+.13, RS+.035, 32, .05)
        bright([(1.74, .28), (zc-.05, RS-.05)], None, 1., 60); far() or bright([(2.60, .28+(RS-.33)*(2.60-1.74)/(zc-1.79)), (2.64, .32+(RS-.33)*(2.64-1.74)/(zc-1.79)), (2.68, .28+(RS-.33)*(2.68-1.74)/(zc-1.79))], None, .7, 48)
        tint(.85, FRAME)
        for i in range(8): a = math.tau*(i+.5)/8; p = polar(RS-.12, a); bar(METAL, p+UP*T, p+UP*(zc-.1), .20); far() or box(METAL, p+UP*(T+.03), (.42, .42, .06), a)
        far() or [(tint(.75, FRAME), bar(METAL, polar(RS-.12, math.tau*(i+.5)/8, 2.45), polar(RS-.12, math.tau*(i+1.5)/8, 2.45), .09)) for i in range(8) if i not in (3, 7, 0)]; tint(.85, STEELP); rev(ZINC, [(zt+k-.03, .30), (zt+k+.10, .30), (zt+k+.10, 0)], 24)
    a = math.radians(-90); ringrail(c, RS-.06, zt+.10, a); steps(c[0], c[1]-RS-.16, T, zt+1.25, 'S', (c[0], c[1], RS), True, 2.4, P2([4.4, 6.2, 8.2], [4.4, 6.4, 8.4, 10.6])); far() or girt((c[0]-.24, c[1]-RS-.16, 2.45), (c[0]-.24, c[1]-RS+.18, 2.45), .06); far() or girt((c[0]+.24, c[1]-RS-.16, 2.45), (c[0]+.24, c[1]-RS+.18, 2.45), .06)
    x, y = 16.4, 13.4; zv = zt+.38
    with here(x, y): tint(.85, STEELP); rev(ZINC, [(zv-.25, .19), (zv+.45, .19), (zv+.45, .29), (zv+.56, .29), (zv+.60, .10), (zv+.60, 0)], 24)
def product():
    """A rotary valve under the silo and a short closed belt along y 13 to the east edge, where one looks into its open end."""
    z = BELT; tint(.85, DARK); block(15.08, 15.72, 12.70, 13.30, 1.36, 1.76, PAINT); motor_on((15.4, 13.40, 1.56), (0, 1, 0), .13, .30); hue = P2(None, CASE); x0, x1, y0, y1 = 14.85, 17.80, 12.50, 13.50; a, b = z-.34, z+.52; mid = V((16.3, 13, z)); X = [x0, 15.84, 16.82, x1]
    for p, q in zip(X, X[1:]): s = round(p*2); plate([(p, y0, a), (q, y0, a), (q, y0, b), (p, y0, b)], mid, 1.1, s, hue); plate([(q, y1, a), (p, y1, a), (p, y1, b), (q, y1, b)], mid, 1.1, s+1, hue); plate([(p, y0, b), (q, y0, b), (q, y1, b), (p, y1, b)], mid, .85 if not hue else 1., s, hue)
    plate([(x0, y1, a), (x0, y0, a), (x0, y0, b), (x0, y1, b)], mid, 1., 2, hue); tint(.5, DARK); block(x0, x1, y0+.01, y1-.01, a-.03, a, PAINT); tint(.8, P2(DARK, STEELP)); far() or [[bar(P2(PAINT, ZINC), u, v, .05) for u, v in (((x, y0, a), (x, y0, b)), ((x, y1, a), (x, y1, b)), ((x, y0, b), (x, y1, b)))] for x in X[:-1]]
    tint(.8, STEELP); rev_at_((15.4, 13., 0), UP, [(b-.02, .27), (1.37, .27)], 20); e = 17.98
    for u, v in (((e-.07, y0+.02, a-.05), (e-.07, y0+.02, b+.05)), ((e-.07, y1-.02, a-.05), (e-.07, y1-.02, b+.05)), ((e-.07, y0-.03, b+.0), (e-.07, y1+.03, b+.0)), ((e-.07, y0-.03, a), (e-.07, y1+.03, a))): tint(.95, P2(DARK, '3f4446')); bar(PAINT, u, v, .14, .11)
    far() or [plate(q, V((17.6, 13, z)), 1., 2) for q in (((x1-.02, y0+.03, a), (e-.13, y0+.03, a), (e-.13, y0+.03, b), (x1-.02, y0+.03, b)), ((e-.13, y1-.03, a), (x1-.02, y1-.03, a), (x1-.02, y1-.03, b), (e-.13, y1-.03, b)))]
    c = lin('3a3f42'); Y = (y0+.06, y1-.06); far() or [faces(COAT, [(16.2, y, a+.02), (e-.06, y, a+.02), (e-.06, y, b-.04), (16.2, y, b-.04)], [(0, 1, 2, 3)[::s]], False, [[k*v for v in c] for k in (.15, 1.2, 1.2, .15)]) for y, s in zip(Y, (-1, 1))]; faces(COAT, [(16.2, Y[0], b-.04), (e-.06, Y[0], b-.04), (e-.06, Y[1], b-.04), (16.2, Y[1], b-.04)], [(3, 2, 1, 0)], False, [[k*v for v in c] for k in (.1, .7, .7, .1)]); faces(BLACK, [(16.2, Y[0], a), (16.2, Y[1], a), (16.2, Y[1], b), (16.2, Y[0], b)], [(0, 1, 2, 3)])
    ex = random.Random(6); nx, ny = (12, 8) if near() else (6, 4) if not far() else (1, 3); hump = lambda y: .20*(1-((y-13)/.46)**2); rows = [[V((16.2+(e-.05-16.2)*i/nx, y, z-.10+hump(y)+(ex.uniform(-.02, .02) if near() else 0))) for i in range(nx+1)] for y in (Y[0]+(Y[1]-Y[0])*j/ny for j in range(ny+1))]; sheet_of(rows, lambda j, i: .25+.75*i/nx, lambda j, i, p: (p.x, p.y)); tint(.5, '26282a'); block(16.2, e-.04, Y[0], Y[1], a+.0, z-.14, BLACK); faces(GRAIN_, [(e-.05, Y[0], z-.14)]+[(e-.05, r[-1].y, r[-1].z) for r in rows]+[(e-.05, Y[1], z-.14)], [tuple(range(ny+3))], False, [[.9]*3]*(ny+3), [(q/TILE, w/TILE) for q, w in [(Y[0], 0)]+[(r[-1].y, r[-1].z) for r in rows]+[(Y[1], 0)]])
    grains_([(ex.uniform(17.3, e-.07), y, z-.09+hump(y)+.02) for y in (ex.uniform(Y[0]+.06, Y[1]-.06) for _ in range(P2(30, 22)))], (.034, .05), 7); [post(x, 13., a-.02, .16) for x in (15.2, 17.3)]; motor_on((14.72, 13., z+.05), (-1, 0, 0), .15, .32); far() or (tint(.8, DARK), block(14.74, 14.87, 12.82, 13.18, z-.15, z+.24, PAINT))
def coating():
    """G1: a small tank of oil against caking. G2: sulfur and wax, each with its own pump and pipe into the coating drum."""
    P_ = (((14.4, 16.5), .75, 2.2),) if not TWO else (((14.2, 16.55), .9, 3.4), ((16.6, 16.55), .9, 3.4))
    for i, ((x, y), r, h) in enumerate(P_):
        with here(x, y):
            tint(.78); rev(CON, [(T, r+.18), (.32, r+.18), (.34, r+.16), (.34, 0)], 36); bright([(.34, r-.02), (.40, r), (h-.28, r)], None, 1., 44); bright([(h-.28, r), (h-.14, r*.90), (h-.03, r*.62), (h, .20)], None, .95, 44); far() or [(tint(.75, STEELP), rev(ZINC, [(z-.04, r-.01), (z-.04, r+.04), (z+.04, r+.04), (z+.04, r-.01)], 40)) for z in (.72, h-.30)]; stripe(r, h*.45, h*.45+P2(.30, .50), DARK, 44); tint(.8, STEELP); rev(ZINC, [(h-.03, .22), (h+.16, .22), (h+.16, .30), (h+.24, .30), (h+.24, 0)], 22); near() and bolts(h+.25, .24, 8, .04)
        relief((x+r*.42, y+r*.30, h-.08), math.radians(35)); near() and gauge((x-r*.62, y+r*.80, h*.75), (-.6, .8, 0), .11)
    x, y, r = *P_[0][0], P_[0][1]; run([(x-r+.03, y, LIQ), (12.93, y, LIQ)], .06, STEELP, (True, False)); inline_pump((12.6, y, LIQ), (1, 0, 0), .72, MOT); ze = P2(1.9, 2.4)
    if TWO:
        run([(12.27, y, LIQ), (12.12, y, LIQ), (12.12, y, ze), (12.12, 14.74, ze), (11.38, 14.74, ze), (11.38, 14.23, ze)], .055, STEELP, (False, True), .12); run([(16.6, 15.67, LIQ), (16.6, 15.3, LIQ), (16.33, 15.3, LIQ)], .06, STEELP, (True, False), .14); inline_pump((16., 15.3, LIQ), (1, 0, 0), .72, MOT); run([(15.67, 15.3, LIQ), (15.4, 15.3, LIQ), (15.4, 15.3, 2.95), (12.12, 15.3, 2.95), (12.12, 14.74, 2.95), (11.38, 14.74, 2.95), (11.38, 14.23, 2.95)], .055, STEELP, (False, True), .12); prop(13.6, 15.3, T, 2.90, .08)
    else: run([(12.27, y, LIQ), (12.12, y, LIQ), (12.12, y, ze), (12.12, 14.55, ze), (11.6, 14.55, ze), (11.6, 13., ze), (11.6, 13., 1.34)], .055, STEELP, (False, True), .12, every=99)


# ------------------------------------------------------------------ the whole
def slab(): ground([((8.7, 3.5), 4.5, .30), ((14.6, 4.), 2.2, .40), ((2.9, 9.5), 2.4, .40), ((8.8, 13.), 3., .25), ((15.4, 13.), 2.6, .30), ((1.6, 14.8), 2.4, .30), ((16.9, 6.), 1.8, .40), ((13.2, 16.5), 1.8, .35)])
def finishes_():
    """The drum's enamel, dark polished steel, the granules with their picture, clear glass and what is lit behind it."""
    FOLDER.mkdir(parents=True, exist_ok=True); P_ = [FOLDER/f'plant_granules_{k}.png' for k in ('color', 'normal')]; all(p.exists() for p in P_) or paint_granules(*P_); mat = liquid.tunnel.drum.material
    def make(name, colour, metal=0., rough=.5, light=None): m = mat(name, colour, light); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; return m, b
    make(SHELL, (1, 1, 1), 0., .30); make(SLEEK, (1, 1, 1), .55, .34); make(LIT, (.17, .185, .19), 0., .8, (.010, .0115, .012)); make(LAMP, (1, 1, 1), 0., .6, (.90, .92, .90)); m, b = make(CLEAR, (.13, .16, .165), 0., .06); b.inputs['Alpha'].default_value = .10; m.surface_render_method = 'BLENDED'; m, b = make(GLARE, (.92, .96, .97), 0., .5, (.10, .11, .11)); b.inputs['Alpha'].default_value = .05; m.surface_render_method = 'BLENDED'
    for name, light in ((GRAIN_, (.048, .0455, .040)), (DEEP, None)): grainy(*make(name, (1, 1, 1), 0., .62, light))
def grainy(m, b):
    t = m.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, 'plant_granules_color'); t.links.new(q.outputs['Color'], b.inputs['Base Color']); q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, 'plant_granules_normal', 'Non-Color'); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
def main(grade):
    plot(globals(), grade+2, 18., 18.); measure(grade); lean(); draws = [slab, cradle, hoods, granules, slurry, melt, ammonia, cutter, water, lift1, tower, screen, under_screen]+([screen_house] if TWO else [])+[way_back, dust, bagfilter, exhaust, air, heater, steam, bed, bed_air, cold, lift2, silo, product, coating]
    marks = {'Port_slurry_in': (0, 3., LIQ), 'Port_powder_out': (18., 13., BELT), 'Port_heat_in': (18., 9., HEAT), 'Port_ammonia_in': (3., 0, GAS)}
    moving = [('GranulatorDrum', tuple(A), tuple(U_), drum), ('GranulatorPinion', tuple(pinion_at()), tuple(U_), pinion), ('GranulatorBuckets', (15., 6.75+.24, G0), None, buckets), ('GranulatorFall', tuple(B), None, falling)]
    finish('granulator', grade, draws, marks, P2(17., 21.)-.3, moving, finishes_)
if __name__ == '__main__': main(1)
