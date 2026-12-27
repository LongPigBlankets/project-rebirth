"""The Gas Reactor, grades 1 to 3, on one 18 x 18 m plot: one great upright vessel in which hot gases react over a catalyst.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build gas_reactor gas_reactor_g2 gas_reactor_g3 --out assets/buildings/gas_reactor_plant

After the mockups docs/plans/gas-reactor-g1/g2/g3-mockup.jpg, approved on 27 December 2026 with portholes twice as wide as drawn there. Places come
from docs/plans/gas_reactor_draft.py. The other two builders only name their grade.

How it works. Gas comes in at the south-west corner, through the blower into the ring round the foot, and by its nozzles into the vessel. It leaves over
the top, comes down through the cooler and enters the teal drum, where liquids drop out: they drain at the south edge, the gas goes on to the east edge.
Every grade keeps what the one below has. G2 adds a regenerator, which burns used catalyst clean and has two thick sloping pipes to the vessel, and a
hopper with a closed screw for solids. G3 adds the high-pressure stage: six bottles on one closed case. The yellow cover on the east edge waits for the
Heat Exchanger or the Compressor.
Colours are the owner's: stainless steel, cream, off-white, white and dark metal; purple, yellow and teal only by exception; no terracotta.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reformer_builder as ref
from reformer_builder import *
towers = ref.towers
G, W = 1, 18.
C, R, Z0 = (7.4, 10.), 4.1, 4.4                       # the vessel: its middle, its radius, and where it begins above the skirt
TOP = {1: 20.6, 2: 23., 3: 25.}
K, F = (15.5, 8.4), (14.9, 14.4)                      # the cooler and the regenerator
IN_Y, OUT_Y, DRAIN_X, SIDE_Y = 1., 5., 11., 15.       # gas in, gas out, liquids out, and the flange for an attachment
LADDER = math.radians(-43)
PILLARS = (-92, -20, 52, 105, 155, 205)                # degrees; clear of the portholes, the ladder, the cooler and every pipe
EYES = {1: (-1.05, (6.85, 11.9)), 2: (-1.05, (6.35, 10.6, 15.1)), 3: (-1.1781, (7.4, 14.0))}      # the way the portholes look, and their heights


def setup(grade):
    """Colours of a grade, put into the two builders whose parts are used here."""
    ref.setup(grade); dark = {1: '4b4743', 2: '3d4245', 3: '3c4245'}[grade]; steel = {1: 'a3a6a4', 2: '9da3a5', 3: '949a9c'}[grade]
    for m in (towers, ref): vars(m).update(OXIDE=dark, FLANGE=dark if grade < 3 else '8d9494', DARKP=dark, STEELP=steel, SEAM='3f3b37' if grade < 2 else dark, RAIL=YELLOW if grade < 3 else 'a2a8aa')
    towers.collar.__defaults__ = ('3f3b37' if grade < 2 else steel, 1.42, .07)       # its own colour was fixed when that file was read
    COARSE.update({STAINLESS: .16, COAT: .3})       # finer, their cloudy shine looks blotchy on bodies this large
    globals().update({k: getattr(ref, k) for k in ('PAINT', 'ZINC', 'PLUM', 'DARKP', 'STEELP', 'GREYP', 'FLANGE', 'RAIL', 'SEAM')})
    globals().update(G=grade, BODY={1: 'b9ad92', 2: 'b8b6af', 3: 'b5b2a8'}[grade], CREAM={1: 'b3a78c', 2: 'aea389', 3: 'b0ac9f'}[grade], PIPEH={1: '56504a', 2: steel, 3: steel}[grade], TEALP={1: '2c5558', 2: '1f5f66', 3: '1f666c'}[grade], BAND={1: '43345a', 2: '3a2456', 3: '35224d'}[grade], IRONP=dark)


# ------------------------------------------------------------------ parts
def valve(p, away, r, s=.42):
    """A gate valve with a dark handwheel; at G3 a small sealed drive."""
    p, away = V(p), V(away); tint(.7, IRONP); box(PAINT, p, (s, s, s*1.1)); tint(.6); bar(IRON, p, p+away*(s*.5+.22), .06)
    if far(): return
    with spot(p+away*(s*.5+.22), away):
        if G > 2: tint(.9, STEELP); rev(PAINT, [(-.12, r*.5), (-.12, r*.85), (r*1.2, r*.85), (r*1.4, r*.6), (r*1.4, 0)], 14)
        else: tint(.8, '56595a'); handwheel(r, 5, PAINT, .030)
def gleam(p, q, r, turn=.5, v=1.):
    """Bright bands over a straight length of thick steel pipe."""
    p, q = V(p), V(q)
    if G > 1 and not far():
        with spot(p, q-p): bright([(0, r*1.012), ((q-p).length, r*1.012)], None, v, 32, turn)
def gallery(at, r0, r1, z, n=48, gates=(), shell=None, first=0., h=1.1, slide=0., deck=None):
    """A round or eight-sided walkway: deck, edge, railing with gaps of a metre at the `gates` (radians), brackets to a shell of radius `shell`."""
    with here(*at):
        n = n if n < 9 else n if near() else 24 if not far() else 14; A_ = [first+math.tau*i/n for i in range(n+1)]; tint(.62 if G == 1 else .52, '6a6662' if G == 1 else None)
        deck and tint(1., deck)
        for a, b in zip(A_, A_[1:]): g.hexa(PAINT if G == 1 or deck else ZINC, [polar(r, t, q) for q in (z-.08, z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))])
        w = .05 if not far() else .09; tint(.62, IRONP if G < 3 else STEELP); far() or [bar(PAINT if G < 3 else ZINC, polar(r1, a, z-.07), polar(r1, b, z-.07), .05, .20) for a, b in zip(A_, A_[1:])]
        for a in (first+math.tau*(i+.5)/16 for i in range(16)) if shell and near() else (): tint(.6, IRONP); bar(PAINT, polar(shell-.03, a, z-.17), polar(r1-.06, a, z-.17), .09, .14); bar(PAINT, polar(shell-.03, a, z-.17-(r1-shell)*.75), polar(r1-.25, a, z-.22), .08)
        tint(.95, RAIL); m = PAINT if G < 3 else ZINC; edge_ = (r1-.05)*(math.cos(math.pi/n) if n < 9 else 1.); open_ = [polar(edge_, a, z)+V((-math.sin(a), math.cos(a), 0))*slide for a in gates]
        for a, b in zip(A_, A_[1:]):
            p, q = polar(r1-.05, a, z), polar(r1-.05, b, z); k = max(1, round((q-p).length/(.75 if near() else 1.9 if not far() else 4.)))
            for i in range(k):
                u, v_ = p.lerp(q, i/k), p.lerp(q, (i+1)/k)
                gate = next((o for o in open_ if (u-o).dot(v_-o) < 0 or (u-o).length < .42 or (v_-o).length < .42), None)
                if gate:            # the rail runs on to the post beside the ladder
                    for q_ in (u, v_):
                        t_ = q_-gate
                        if t_.length > .46 and not far(): e_ = min(((v_-u).normalized()*.42*s_+gate for s_ in (-1, 1)), key=lambda w_: (w_-q_).length); [bar(m, q_+UP*e, e_+UP*e, w) for e in (h, h*.52)]
                    continue
                [bar(m, u+UP*e, v_+UP*e, w) for e in ((h, h*.52) if not far() else (h,))]; (i+round(a*50)) % 2 and near() and k > 1 or bar(m, u, u+UP*h, w)
        for a in gates if not far() else (): s = V((-math.sin(a), math.cos(a), 0)); [bar(m, polar(edge_, a, z)+s*(slide+e), polar(edge_, a, z+h)+s*(slide+e), w) for e in (-.42, .42)]
def way_up(at, r, a, stops, cage=True, hold=None):
    """A ladder on the outside of the walkways whose edge has the radius `r`."""
    with here(*at, 0, a):
        x = r+.17; ladder((x, -.24, 0), (x, .24, 0), T, stops[-1]+1.1, YELLOW, PAINT if G == 1 else COAT, (1, 0, 0) if cage else None)
        for z in stops if not far() else (): tint(.6, IRONP); [bar(PAINT, (r-.05, s, z-.06), (x, s, z-.06), .06) for s in (-.24, .24)]
        if hold and not far(): tint(.6, IRONP); [bar(PAINT, (hold, s, z), (x, s, z), .06) for lo, hi in zip((T,)+tuple(stops), stops) for z in ((lo+hi)/2,) for s in (-.24, .24)]
def porthole(p, out):
    """One metre of thick glass in a heavy bolted rim; the light of the hot catalyst behind it."""
    hue = {1: '3d3935', 2: '33383a', 3: 'a2a8aa'}[G]; m = PAINT if G < 3 else ZINC
    with spot(p, out):
        n = 40; tint(.9, hue); rev(m, [(-.45, .74), (.10, .74), (.10, .93), (.27, .93), (.29, .90), (.29, .66), (.27, .62), (.13, .56)], n); tint(1., 'c07a26'); rev(COAT, [(.13, .58), (.14, .46), (.15, .32), (.16, .20)], n, [lin(q) for q in ('5a3010', 'a8621e', 'e89038', 'f29a50')]); tint(1.); rev(MELT, [(.16, .20), (.17, 0)], n)
        if far(): return
        tint(1.); rev(PANE, [(.22, .60), (.24, .3), (.245, 0)], n); tint(.5 if G < 3 else .7); bolts(.30, .79, 16, .075); tint(.8, hue); [box(m, polar(.60, a, .30), (.10, .12, .05), a) for a in (.5, 2.6, 4.7)]
def patch(at, r, a, z, w, h, hue):
    """A bolted repair plate, bent to the shell."""
    n = 5 if near() else 2; o = .035 if near() else .06
    with here(*at):
        c = lin(hue, rnd.uniform(.9, 1.05)); u, v = CLEAN[round(a*10) % 3]; pts = [polar(r+o, a+w*(i/n-.5)/r, z+h*j) for j in (0, .5, 1) for i in range(n+1)]; cols = [blend(c, STAIN, q) for q in (.35, .05, .12) for _ in range(n+1)]
        faces(PAINT, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in (0, 1) for i in range(n)], True, cols, [(u+.02*i/n, 1-v+.02*j) for j in range(3) for i in range(n+1)])
        if far(): return
        tint(.55, hue); [bar(PAINT, polar(r+.01, a+w*(s-.5)/r, z), polar(r+.01, a+w*(s-.5)/r, z+h), .05, .03) for s in (0, 1)]; [bar(PAINT, polar(r+.01, a+w*(i/n-.5)/r, z+h*s), polar(r+.01, a+w*((i+1)/n-.5)/r, z+h*s), .05, .03) for s in (0, 1) for i in range(n)]
        if near(): tint(.4); k, l = max(2, round(w/.26)), max(2, round(h/.26)); [box(IRON, polar(r+.05, a+(w-.14)*(i/k-.5)/r, z+q), (.05, .05, .05), a) for i in range(k+1) for q in (.07, h-.07)]; [box(IRON, polar(r+.05, a+(w-.14)*(s-.5)/r, z+.07+(h-.14)*j/l), (.05, .05, .05), a) for s in (0, 1) for j in range(1, l)]
def head(r, z0, rise, neck, hue, seed, runs=()):
    """A round head that ends at a neck: gores with riveted ribs at G1, one smooth sheet later. Returns the height of the neck."""
    e = random.Random(seed); H, M = (4, 10) if near() else (3, 7) if not far() else (2, 4); end = math.acos(neck/r); prof = [(z0+rise*math.sin(end*t/M), r*math.cos(end*t/M)) for t in range(M+1)]; k = 12
    if G == 3: polished(prof)
    for q in range(k if G < 3 else 0):
        base = lin(hue, e.uniform(.86, 1.05) if G == 1 else 1.); pts, cols, uvs = [], [], []
        for z, s in prof:
            for i in range(H+1): a = math.tau*(q+i/H)/k; pts.append(polar(s, a, z)); cols.append(weather(base, a, z+e.uniform(0, .3), r, runs)); uvs.append((CLEAN[q % 3][0]+math.tau*i/H/k*r*.016, 1-CLEAN[q % 3][1]+(z-z0+r-s)*.008) if G == 1 else (a*r*.25, (z-z0+r-s)*.25))
        faces(PAINT, pts, [(j*(H+1)+i, j*(H+1)+i+1, (j+1)*(H+1)+i+1, (j+1)*(H+1)+i) for j in range(M) for i in range(H)], True, cols, uvs)
        if G == 1 and not far(): tint(e.uniform(.55, .75), hue); a = math.tau*q/k; [bar(PAINT, polar(s0+.01, a, za+.01), polar(s1+.01, a, zb+.01), .09, .05) for (za, s0), (zb, s1) in zip(prof, prof[1:])]
    if G == 1 and not far(): z, s = prof[M//2]; tint(.55, hue); rev(PAINT, [(z-.05, s+.03), (z-.04, s+.06), (z+.05, s+.0), (z+.05, s-.05)], 48)
    return prof[-1][0]
def polished(prof, n=72, turn=.5):
    """A round steel head in one smooth sheet: soft upright bands of light that fade towards the top."""
    n = max(10, round(n*g.DETAIL[g.LOD][1])); c = lin('b6bcbe'); A_ = [math.tau*i/n for i in range(n+1)]; tone = [.44+.95*max(0, math.cos(a-turn+1.95))**14+.8*max(0, math.cos(a-turn+.2))**10+.8*max(0, math.cos(a-turn-2.2))**10+.75*max(0, math.cos(a-turn+3.4))**14 for a in A_]; top = prof[0][1]
    faces(STAINLESS, [(q*math.cos(a), q*math.sin(a), z) for z, q in prof for a in A_], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(len(prof)-1) for i in range(n)], True, [[min(1., x*(t*k+.72*(1-k))) for x in c] for z, q in prof for k in (max(0, q/top)**1.5,) for t in tone], [(q*math.cos(a)*.4, q*math.sin(a)*.4) for z, q in prof for a in A_])
def neck(z, r, hue, up=.55):
    """The bolted joint on top of a head."""
    m = ZINC if hue == STEELP else PAINT; tint(.9, hue); rev(m, [(z-.12, r+.02), (z+up*.5, r+.02), (z+up*.5, r+.30), (z+up*.5+.13, r+.30), (z+up*.5+.13, r if not far() else 0)], 36)
    if far(): return
    tint(.75, hue); rev(m, [(z+up*.5+.15, r), (z+up*.5+.15, r+.30), (z+up*.5+.28, r+.30), (z+up*.5+.28, r*.6)], 36); tint(.45); bolts(z+up*.5+.31, r+.18, 20, .08); bolts(z+up*.5-.03, r+.18, 20, .08)
def wrap(r, z0, z1, hue, seed):
    """A purple band; worn through to the cream at G1."""
    towers.stripe(r, z0, z1, hue)
    if G == 1 and near():
        e = random.Random(seed)
        for _ in range(26): a = e.uniform(0, math.tau); z = e.uniform(z0+.05, z1-.25); w, h = e.uniform(.05, .22), e.uniform(.05, .22); tint(e.uniform(.7, .95), '8d8069'); faces(PAINT, [polar(r+.034, a+s*w/r*q, z+t*h) for s, t, q in ((-1, 0, 1), (.7, .1, 1), (1, .8, 1), (-.4, 1, 1))], [(0, 1, 2, 3)])
def snail(x, y, z, k=1., hue=None):
    """A blower: round housing with its open eye to the south, outlet at the top towards the east, motor behind."""
    hue = hue or BODY; shiny = G == 3 and k == 1.
    with here(x, y), placed(Matrix.Scale(k, 4)):
        t = T/k; z = z/k; tint(.74); block(-1.75, 1.75, -1.15, 2.85, t, t+.30, CON); a = t+.30
        with spot((0, .95, z), '-Y'):
            prof = [(0, 0), (0, 1.45), (.10, 1.68), (.24, 1.82), (.38, 1.86), (1.52, 1.86), (1.66, 1.82), (1.78, 1.66), (1.90, 1.05), (1.96, .78)]
            if shiny: bright(prof, None, 1., 48)
            elif G == 1:       # four sheets of clean paint, each with a shade of its own, stained along the seams and round the eye
                e = random.Random(6); GRAIN[0] = .03
                for i in range(4): SHIFT[:] = [(1-CLEAN[i][1])/.03, CLEAN[i][0]/.03]; q = lin(hue, e.uniform(.80, 1.04)); d = e.uniform(.25, .5); rev(PAINT, prof, 12, [blend(q, STAIN, v) for v in (.4, .1, .05, .3, d, d, .3, .05, .12, .55)], .5+i*math.pi/2, math.pi/2)
                SHIFT[:] = [0., 0.]; GRAIN[0] = 1.; tint(.5, hue); near() and [bar(PAINT, polar(1.67, a, 1.79), polar(.82, a, 1.965), .05, .03) for a in (.5+i*math.pi/2 for i in range(4))]
            else: q = lin(hue, .98); rev(PAINT, prof, 48, [blend(q, STAIN, .30 if G == 1 else .05), q, q, q, blend(q, STAIN, .22 if G == 1 else .03), blend(q, STAIN, .22 if G == 1 else .03), q, q, q, blend(q, STAIN, .30 if G == 1 else .08)])
            tint(.85, IRONP); rev(PAINT, [(1.93, .80), (2.02, .80), (2.02, .52)], 32); tint(.45); bolts(2.03, .68, 14, .07)
            if not far(): tint(.7, hue); [rev(PAINT if not shiny else ZINC, [(q-.04, 1.86), (q-.04, 1.95), (q+.04, 1.95), (q+.04, 1.86)], 48) for q in (.42, 1.48)]; near() and [bolts(q, 1.92, 40, .05) for q in (.36, 1.54)]
        tint(.62, IRONP); [block(s*1.25-.08, s*1.25+.08, -.85, .85, a, z-1.05) for s in (-1, 1)]; [block(s*1.25-.3, s*1.25+.3, -.95, .95, a, a+.08) for s in (-1, 1)]; block(-1.2, 1.2, .72, .82, a, z-.9); block(-1.2, 1.2, -.82, -.72, a, z-.9)
        tint(.62, IRONP); block(-.55, .55, 1.15, 2.7, a, z-.62); tint(.5); far() or tube(PAINT, [(0, .9, z), (0, 1.3, z)], .16, 12)
        with spot((0, 1.25, z), 'Y'): tint(1., '5b6468'); rev(PAINT, [(0, 0), (0, .5), (.06, .62), (.16, .62), (.16, .56), (1.2, .56), (1.2, .62), (1.32, .6), (1.40, .3), (1.40, 0)], 28); near() and [box(PAINT, polar(.585, q, .68), (.07, .035, 1.0), q) for q in (math.tau*i/20 for i in range(20))]
def leg(x, y, z, w=.30, hue=None):
    """An upright I-beam on a concrete foot; a steel box section at G3."""
    if G == 3: tint(.85, hue or STEELP); block(x-w/2, x+w/2, y-w/2, y+w/2, T, z, ZINC); tint(.7, STEELP); far() or block(x-w, x+w, y-w, y+w, T, T+.06, ZINC); return
    tint(.72, hue or IRONP); ibeam(PAINT, (x, y, T), (x, y, z), w*1.05, w, .05); tint(.72); box(CON, (x, y, .27), (w*2.1, w*2.1, .26))


# ------------------------------------------------------------------ the vessel
def ground_(spots=None):
    e = random.Random(3+G); spots = spots or [((3.3, 2.6), 3., .45), ((10., 2.6), 3.5, .45), ((15.5, 8.4), 3.2, .4), ((7.4, 10), 6.6, .45), ((15, 14.4), 3.4, .3), ((15.6, 2.4), 2.6, .5), ((1, 11), 3, .3)]; tint(.62); block(.004, W-.004, .004, W-.004, 0, T, CON); step = .6 if near() else 1.2 if not far() else 3.; n = round(W/step); bay = [[e.uniform(.74, .90) for _ in range(7)] for _ in range(7)]; pts, cols = [], []
    for j in range(n+1):
        for i in range(n+1):
            x, y = min(W-.01, max(.01, step*i)), min(W-.01, max(.01, step*j)); d = sum(k*near_to(p, r)(x, y) for p, r, k in spots)*{1: 1., 2: .6, 3: .4}[G]; blot = {1: .11, 2: .05, 3: .03}[G]*(1+math.sin(x*1.3+2*math.sin(y*.9))*math.sin(y*1.7+1.4*math.sin(x*.7)))
            c = bay[min(5, int(y/3))][min(5, int(x/3))]*{1: .92, 2: 1., 3: 1.04}[G]*e.uniform(.93, 1.05)*(1-.8*min(1, d+blot)); pts.append((x, y, T+.003)); cols.append([c, c*.98, c*.945])
    faces(CON, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], False, cols)
    if far(): return
    tint(.28); [(bar(CON, (.01, 3*k, T), (W-.01, 3*k, T), .05, .014), bar(CON, (3*k, .01, T), (3*k, W-.01, T), .05, .014)) for k in range(1, 6)]
    for _ in range({1: 26, 2: 6, 3: 0}[G] if near() else 0):
        p = V((e.uniform(1, W-1), e.uniform(1, W-1), T)); a = e.uniform(0, 6)
        for _ in range(5): a += e.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*e.uniform(.3, .8); q = V((max(.1, min(W-.1, q.x)), max(.1, min(W-.1, q.y)), T)); (q-p).length > .05 and bar(CON, p, q, .03, .012); p = q
def reactor():
    H = TOP[G]-3.4; turn = math.pi/8; hot = PIPEH; ring_r, thick = (5.25, .42) if G < 3 else (5.42, .38)
    with here(*C):
        tint(.72); rev(CON, [(T, 6.0), (.42, 6.0), (.48, 5.94), (.48, 0)], 48 if G < 3 else 8, turn=0. if G < 3 else 0.)
        r = R*.9; c = lin(IRONP, .75); rev(PAINT, [(.48, r+.35), (.60, r+.35), (.60, r), (1.4, r), (Z0, r)], 48, [c, c, blend(c, STAIN, .5 if G == 1 else .1), c, c]); near() and bolts(.64, r+.2, 32, .11)
        if not far(): tint(.62, IRONP); [bar(PAINT, polar(r+.08, a, .6), polar(r+.08, a, Z0-.2), .06, .2) for a in (math.tau*(i+.5)/20 for i in range(20))]
        z1 = H-1.6; top = 2.6
        if G < 3:
            hoops = (5.65, 9.1, 10.7, 13.1) if G == 1 else (7.75, 12.6); runs = streaks(R, hoops+(z1, z1+1.5, 15.1), 5, 120) if G == 1 else []
            tint(.7, BODY); rev(PAINT, [(Z0-.05, r-.1), (Z0-.05, R-.12), (Z0+.12, R)], 50); towers.courses(R, Z0+.1, z1, 6 if G == 1 else 5, BODY, 7, runs)
            if G == 1:
                for z in hoops: tint(.75, '3d3935'); rev(PAINT, [(z-.14, R-.02), (z-.14, R+.10), (z+.14, R+.10), (z+.14, R-.02)], 50); near() and [box(IRON, polar(R+.12, math.tau*i/36, z), (.05, .09, .09), math.tau*i/36) for i in range(36)]
            else:
                for z in hoops+(z1,): tint(.75, IRONP); far() or rev(PAINT, [(z-.05, R-.02), (z-.05, R+.05), (z+.05, R+.05), (z+.05, R-.02)], 50)
            wrap(R, H-(3.95 if G == 1 else 3.4), H-(2.65 if G == 1 else 2.1), BAND, 3); runs = streaks(R, (z1+.6, z1+1.4, z1+2.2), 8, 60) if G == 1 else []; hz = head(R, z1, top, 1.12, BODY, 9, runs)
            tint(.7, BODY); far() or rev(PAINT, [(z1-.10, R-.01), (z1-.10, R+.06), (z1+.10, R+.06), (z1+.10, R-.03)], 50)
        else:
            with here(0, 0, 0, turn):
                L = lambda w, levels, m, hue, v=1., skin=None, **k: loft(-w, w, -w, w, w*(2-math.sqrt(2)), levels, m, hue, v, skin, **k); a = math.cos(turn)
                foot = L(4.8, [(1.0, 0), (3.5, 0), (4.6, 4.8-4.42)], STAINLESS, INOX, .92, (2.2, 1.6, .55, .03), seed=2); wall = L(4.42, [(4.6, 0), (17.6, 0)], COAT, BODY, 1., (4.4, 4.33, .7, .10), seed=4)
                L(4.47, [(4.6, 0), (5.25, 0)], STAINLESS, INOX, .85); L(4.46, [(15.7, 0), (17.0, 0)], COAT, BAND); L(4.50, [(17.25, 0), (17.7, 0)], STAINLESS, INOX, .95); up = L(4.42, [(17.7, 0), (18.7, .30)], STAINLESS, INOX, 1.); trim(wall, .24, '9ba1a3', ends=(False, False)); trim(up, .12, '9ba1a3'); trim(foot, .12, '9ba1a3', ends=(False, True))
            bright([(18.6, R), (z1, R)], None, 1., 64); tint(.6, STEELP); far() or [rev(ZINC, [(z-.05, R-.01), (z-.05, R+.05), (z+.05, R+.05), (z+.05, R-.01)], 64) for z in (18.85, z1)]
            hz = head(R, z1, top, 1.12, BODY, 9)
        neck(hz, 1.12, hot if G > 1 else '3d3935')
        a, zs = EYES[G]; d = polar(1, a); [porthole(d*((R if G < 3 else 4.42)-(.10 if G < 3 else 0))+UP*z, d) for z in zs]
        # The ring that spreads the gas round the foot, its posts and nozzles.
        tint(.92, hot); m = ZINC if hot == STEELP else PAINT; g.torus(m, (0, 0), 3., ring_r, thick, 72, 14); n = {1: 6, 2: 10, 3: 8}[G]
        for i in range(n):
            a = math.tau*i/n+(.3 if G < 3 else .39); s = (R if G < 3 else 4.1); pipe([polar(ring_r, a, 3.+thick*.6), polar(ring_r, a, 4.95), polar(s-.1, a, 4.95 if G < 3 else 5.0)], .21, hot, bend=.42, ends=False)
            if not far(): collar(polar(ring_r, a, 3.+thick+.14), UP, .21 if not near() else .26, SEAM if G == 1 else hot, 1.5, .05); collar(polar((R if G < 3 else 4.42)+.08, a, 4.95), polar(1, a), .26, SEAM if G == 1 else hot, 1.6, .05)
        for a in (math.tau*(i+.5)/8 for i in range(8)): tint(.65, IRONP); bar(PAINT, polar(ring_r, a, .48), polar(ring_r, a, 3.-thick), .16); far() or box(PAINT, polar(ring_r, a, 3.-thick-.02), (.5, .5, .06), a)
        far() or [collar(polar(ring_r, a, 3.), (-math.sin(a), math.cos(a), 0), thick, SEAM if G == 1 else hot, 1.28, .08) for a in (math.tau*(i+.12)/6 for i in range(6))]
    if G == 1: [patch(C, R, a, z, w, h, hue) for a, z, w, h, hue in ((-1.95, 6.6, 1.3, 1.6, 'cbc4b0'), (-1.62, 11.2, 1.0, 1.7, '8d8d88'), (-.42, 6.9, 1.2, 1.5, 'c9c6bd'), (-.30, 11.3, 1.3, 1.4, '9a988f'), (.5, 7., 1.4, 1.6, 'a59a80'), (-2.4, 14.0-3.2, 1.2, 1.5, 'c9c6bd'), (2.6, 6.6, 1.5, 1.8, '8d8d88'), (1.5, 11.2, 1.3, 1.6, 'c9c6bd'), (-.75, 4.75, 1.1, .9, '9a988f'))]
    return hz
def frame():
    """Walkways round the vessel on a ring of round pillars; at G3 eight-sided ones that hang on the vessel itself."""
    H = TOP[G]-3.4; r1 = 5.75; deck_z = {1: (9.4, H-1.2), 2: (8.4, 13.2, H-1.2), 3: (10.2, 18.)}[G]
    if G == 3:
        for i, z in enumerate(deck_z):
            gallery(C, 4.62, 6.05, z, 8, (-math.pi/8,), slide=.35)
            with here(*C, 0, math.pi/8): far() or [(tint(.7, STEELP), bar(ZINC, polar(4.40, a, z-.16), polar(5.5, a, z-.16), .12, .18), bar(ZINC, polar(4.40, a, z-1.0), polar(5.3, a, z-.2), .09)) for a in (math.tau*k/8 for k in range(8))]
        s = .35; way_up((C[0]+s*math.sin(math.pi/8), C[1]+s*math.cos(math.pi/8)), 6.05*math.cos(math.pi/8), -math.pi/8, deck_z, True, 4.42); return deck_z
    # Owner, 27 December 2026: no square frame. Round pillars stand against the walkways' edge and link them, with curved beams and braces.
    rp, rr, m = r1+.13, .15 if G == 1 else .14, PAINT; A_ = [math.radians(q) for q in PILLARS]; top = deck_z[-1]
    with here(*C):
        for i, q in enumerate(A_):
            old = G == 1 and i == 1; tint(.72); box(CON, polar(rp, q, (T+.52)/2), (.66, .66, .52-T), q); tint(.8 if not old else .95, IRONP if not old else '7f8482'); tube(m, [polar(rp, q, .5), polar(rp, q, top+.12)], rr, 14 if near() else 8 if not far() else 6)
            if far(): continue
            tint(.66, IRONP); rev_at = lambda z, r, h: tube(m, [polar(rp, q, z), polar(rp, q, z+h)], r, 12 if near() else 8); rev_at(.52, .29, .05); rev_at(top+.12, rr+.05, .05)
            for lo, hi in zip((.5,)+deck_z, deck_z): z = (lo+hi)/2+((2.3 if lo < 1 else .9) if i == 1 else .5 if i % 2 else -.4); near() and (rev_at(z, rr+.10, .05), rev_at(z+.065, rr+.10, .05))       # the pipe lengths are bolted together
            for z in deck_z: rev_at(z-.46, rr+.05, .42); box(m, polar(rp-.16, q, z-.25), (.20, .46, .34), q); near() and [box(IRON, polar(rp-.02, q, z-.25+t)+V((-math.sin(q), math.cos(q), 0))*w, (.06, .05, .05), q) for w in (-.19, .19) for t in (-.1, .1)]
    for z in deck_z:
        with here(*C):
            tint(.68, IRONP); rev(m, [(z-.42, r1-.18), (z-.42, r1+.01), (z-.09, r1+.01), (z-.09, r1-.18), (z-.42, r1-.18)], 48)
            if not far(): [bar(m, polar(R+.02, q, z-.2), polar(r1-.12, q, z-.2), .11, .22) for q in (math.radians(PILLARS[0])+math.tau*i/12 for i in range(12 if near() else 6))]
            tint(.7, IRONP); not near() or rev(m, [(z-.34, R-.02), (z-.34, R+.09), (z-.09, R+.09), (z-.09, R-.02)], 48)
        gallery(C, R+.14, r1, z, 48, (LADDER,), None)
    def brace(k, lo, hi, up=True):
        """A flat bar bent to the ring, from one pillar to the next."""
        q0, q1 = math.radians(PILLARS[k]), math.radians((PILLARS+(PILLARS[0]+360,))[k+1]); n = 8 if near() else 4 if not far() else 2; lo, hi = (lo, hi) if up else (hi, lo); tint(.62, IRONP)
        with here(*C): at = [polar(rp, q0+(q1-q0)*i/n, lo+(hi-lo)*i/n) for i in range(n+1)]; [bar(m, a, b, .06, .13 if G == 1 else .10) for a, b in zip(at, at[1:])]
    tiers = [(lo+(.6 if lo > 1 else .4), hi-.6) for lo, hi in zip((.4,)+deck_z, deck_z)]
    if G == 1: brace(2, *tiers[0]); brace(3, *tiers[0], False); brace(5, *tiers[1]); brace(4, *tiers[1], False); brace(2, *tiers[1], False); brace(1, *tiers[1])
    else: [brace(k, *tiers[t], up) for k, ts in ((2, (0, 1, 2)), (3, (0, 1, 2)), (4, (1, 2)), (5, (1, 2))) for t in ts for up in (True, False)]
    way_up(C, r1, LADDER, deck_z, True); return deck_z


# ------------------------------------------------------------------ the way of the gas
def gas_way(hz):
    hot = PIPEH; r = .62; zt = TOP[G]-.95; top = {1: 13.4, 2: 15.6, 3: 17.4}[G]
    # In at the edge, up into the eye of the blower, out at its top into the ring.
    snail(3.3, 3.05, 2.35); edge(0, IN_Y, -1, .36, hot); pipe([(.70, IN_Y, LOW), (3.3, IN_Y, LOW), (3.3, IN_Y, 2.35), (3.3, 2.08, 2.35)], .36, hot, bend=.62, ends=False); collar((3.3, 1.98, 2.35), (0, 1, 0), .36, SEAM if G == 1 else hot, 1.6, .08); valve((1.45, IN_Y, LOW+.12), (0, 0, 1), .30, .66)
    zr = 3.55; u = math.radians(-104); end = V((*C, 3.))+polar(5.25 if G < 3 else 5.42, u); pipe([(3.6, 3.05, zr), (end.x, 3.05, zr), tuple(end)], .50, hot, bend=.9, ends=False); far() or [collar((5.25, 3.05, zr), (1, 0, 0), .50, SEAM if G == 1 else hot, 1.4, .08), collar((5.42, 3.05, zr), (1, 0, 0), .50, SEAM if G == 1 else hot, 1.4, .08)]
    # Over the top and down into the cooler.
    a, b = V((*C, 0)), V((*K, 0)); d = (b-a).normalized(); bend = 1.15; pipe([a+UP*(hz+.45), a+UP*zt, b+UP*zt, b+UP*(top-.1)], r, hot, bend=bend, n=28, ends=False); gleam(a+d*(bend+.1)+UP*zt, b-d*(bend+.1)+UP*zt, r, 2.); gleam(b+UP*(top+.3), b+UP*(zt-bend-.1), r)
    far() or [collar(a.lerp(b, q)+UP*zt, d, r, SEAM if G == 1 else hot, 1.2, .07) for q in (.17, .52, .84)]; far() or [collar(b+UP*z, UP, r, SEAM if G == 1 else hot, 1.2, .07) for z in (zt-1.4, (zt+top)/2+.2)]
    # The cooler.
    if G == 1:
        runs = streaks(1.55, (3., 5.2, 7.5, 9.8, 12.2, 13.), 6, 26)
        with here(*K):
            tint(.72); rev(CON, [(T, 2.0), (.40, 2.0), (.40, 0)], 32); tint(.6, '3d3935'); rev(PAINT, [(.40, 1.75), (.54, 1.75), (.54, 1.5)], 36); bolts(.56, 1.66, 20, .08); towers.courses(1.55, .5, 12.2, 5, CREAM, 14, runs); z = head(1.55, 12.2, 1.05, .66, CREAM, 4, runs); neck(z, .62, '3d3935', .5)
            if not far(): tint(.55, CREAM); [rev(PAINT, [(q-.06, 1.54), (q-.06, 1.60), (q+.06, 1.60), (q+.06, 1.54)], 50) for q in (2.84, 7.52, 12.2)]
        [patch(K, 1.55, *q) for q in ((-1.0, 10.2, 1.1, 1.0, 'c9c6bd'), (-1.9, 3.1, .9, 1.2, '9a988f'), (-.6, 6.3, .9, .9, 'cbc4b0'))]; decks = (4.6, 8.3)
    elif G == 2: can(*K, 1.55, 1.2, 14.35, (), 12, .66); decks = (5.2, 9.7)
    else:
        with here(*K, 0, math.pi/8):
            L = lambda w, levels, skin=None, v=1.35, s=1: loft(-w, w, -w, w, w*(2-math.sqrt(2)), levels, STAINLESS, INOX, v, skin, seed=s); tint(.74); rev(CON, [(T, 2.35), (.36, 2.35), (.36, 0)], 8, turn=math.pi/8); foot = L(1.95, [(.36, 0), (1.3, 0), (1.9, .24)], None, 1.2); body = L(1.71, [(1.9, 0), (top-1.7, 0), (top-.45, .95)], (1.45, 2.6, .5, .02), 1.4, 6); trim(body, .09, '9ba1a3', ends=(False, True)); trim(foot, .09, '9ba1a3', ends=(False, True))
        with here(*K): neck(top-.55, .66, STEELP, .5)
        decks = ()
    if decks: [gallery(K, 1.55+.10, 2.44, z, 30, (math.radians(50),), 1.55) for z in decks]; way_up(K, 2.44, math.radians(50), decks, False, 1.55)
    if G == 2:
        with here(*K): [towers.manway(1.55, math.radians(-62), z, .42) for z in (6.9, 11.6)]
    # Cooled gas into the drum; there it leaves at the top for the east edge, and liquids drain at the south edge.
    y = 5.2; pipe([(K[0], K[1]-1.3, 2.1), (K[0], y, 2.1), (11.6, y, 2.1), (11.6, 3.8, 2.1)], .33, hot, bend=.6, ends=False); far() or [collar(p, q, .33, SEAM if G == 1 else hot, 1.5, .06) for p, q in (((K[0], 6.45 if G == 3 else 6.75, 2.1), (0, 1, 0)), ((11.6, 4.02, 2.1), (0, 1, 0)), ((14.3, y, 2.1), (1, 0, 0)))]
    if G == 1: old_tank((7.3, 2.6, 2.3), 5.8, 1.35, TEALP, 'X', [(1.3, .3, .3), (1.3, -.3, .3), (4., 1.2, .2), (4., -1.2, .2)], 4, .55, '3f382f', feet=(.2, .8))
    else: vessel((7.3, 2.6, 2.3), 5.8, 1.35, TEALP, 'X', feet=(.2, .8), seed=4)
    zo = 4.7 if G == 1 else 5.9; pipe([(8.6, 2.6, 3.55), (8.6, 2.6, zo), (8.6, 3.9, zo), (13.5, 3.9, zo), (13.5, OUT_Y, zo), (17.28, OUT_Y, zo), (17.28, OUT_Y, LOW+.62)], .33, hot, bend=.62, ends=False); far() or [collar((8.6, 2.6, z), UP, .33, SEAM if G == 1 else hot, 1.55, .06) for z in (3.72, 3.86)]; far() or [collar(p, q, .33, SEAM if G == 1 else hot, 1.4, .06) for p, q in (((11., 3.9, zo), (1, 0, 0)), ((15.4, OUT_Y, zo), (1, 0, 0)), ((17.28, OUT_Y, 3.4), (0, 0, 1)))]
    leave(17.28, OUT_Y, .33, hot); tint(.65, IRONP if G < 3 else STEELP); mm = PAINT if G < 3 else ZINC; bar(mm, (12.75, 3.9, T), (12.75, 3.9, zo-.36), .15); far() or (box(mm, (12.75, 3.9, zo-.37), (.26, .5, .07)), box(mm, (12.75, 3.9, T+.03), (.36, .36, .06)))       # its own post
    pipe([(DRAIN_X, 2.6, 1.1), (DRAIN_X, 2.6, LOW), (DRAIN_X, .06, LOW)], .17, IRONP if G < 3 else STEELP, bend=.3, ends=False); mouth((DRAIN_X, 0, LOW), (0, -1, 0), .17, IRONP if G < 3 else STEELP); valve((DRAIN_X, 1.05, LOW+.06), (0, 0, 1), .20, .34); far() or gauge((9.6, 1.22, 2.7), '-Y', .15)
    if not far(): tint(.5, STEELP); [bar(ZINC, (12.2, 1.18, z), (12.2, 1.35, z), .08) for z in (1.6, 3.0)]; tube(ZINC, [(12.2, 1.12, 1.5), (12.2, 1.12, 3.1)], .05, 8)         # the level glass
def leave(x, y, r, hue):
    """Down at the east side and out at the edge, at the height every gas opening has."""
    pipe([(x, y, LOW+.7), (x, y, PORT), (W-.06, y, PORT)], r*.8, hue, bend=.30, ends=False); mouth((W, y, PORT), (1, 0, 0), r*.8, hue)
    if not far(): collar((x, y, LOW+.72), UP, r, SEAM if G == 1 else hue, 1.45, .07); tint(.7); box(CON, (x, y, (T+PORT-r*.7)/2+.0), (.5, .5, max(.05, PORT-r*.7-T)))
def attachment():
    """The closed flange with a yellow cover at the east edge, where the Heat Exchanger or the Compressor bolts on; its pipe joins the ring."""
    hot = PIPEH; r = 5.25 if G < 3 else 5.42; p = V((*C, 0))+polar(r, math.radians(36)); z = 1.05; pipe([(W-.18, SIDE_Y, z), (13.55, SIDE_Y, z), (13.55, p.y, z), (p.x, p.y, z), (p.x, p.y, 2.75)], .28, hot, bend=.55)
    with spot((W-.20, SIDE_Y, z), 'X'):
        tint(.85, hot); rev(ZINC if hot == STEELP else PAINT, [(-.10, .28), (-.10, .50), (0, .50), (0, .28)], 28); tint(1., YELLOW); rev(COAT, [(.01, .50), (.09, .50), (.11, .47), (.11, 0)], 28); tint(.45); bolts(.13, .40, 12, .07)
    [(tint(.62, IRONP), bar(PAINT, (x, SIDE_Y, T), (x, SIDE_Y, z-.26), .16), far() or box(PAINT, (x, SIDE_Y, z-.28), (.2, .5, .06))) for x in (17.2, 15.3)]; valve((16.4, SIDE_Y, z+.12), (0, 0, 1), .28, .56)


# ------------------------------------------------------------------ what G2 and G3 add
def regenerator():
    r = 1.95; z1 = {2: 15.2, 3: 16.3}[G]; tip = {2: 19.9, 3: 21.4}[G]; hot = PIPEH; Q = 2.05; decks = (7.1, 11.0); m = PAINT
    for x in (-Q, Q):
        for y in (-Q, Q): leg(F[0]+x, F[1]+y, decks[1]+.02, .28)
    for z in (5.2,)+decks: tint(.7, IRONP if G < 3 else STEELP); [bar(PAINT if G < 3 else ZINC, a, b, .16, .24) for s in (-Q, Q) for a, b in (((F[0]-Q, F[1]+s, z-.24), (F[0]+Q, F[1]+s, z-.24)), ((F[0]+s, F[1]-Q, z-.24), (F[0]+s, F[1]+Q, z-.24)))]
    if not far(): tint(.6, IRONP if G < 3 else STEELP); [bar(PAINT if G < 3 else ZINC, a, b, .09) for y in (F[1]+Q,) for a, b in (((F[0]-Q, y, .6), (F[0]+Q, y, 4.8)), ((F[0]+Q, y, .6), (F[0]-Q, y, 4.8)))]; [bar(PAINT if G < 3 else ZINC, a, b, .09) for a, b in (((F[0]+Q, F[1]-Q, 1.7), (F[0]+Q, F[1]+Q, 4.8)), ((F[0]+Q, F[1]+Q, 1.7), (F[0]+Q, F[1]-Q, 4.8)))]
    with here(*F):
        q = lin(CREAM, .97); tint(.9, IRONP); rev(m, [(3.45, .42), (3.62, .62), (3.75, .62)], 24); rev(m, [(3.7, .50), (5.6, r)], 44, [blend(q, STAIN, .25), q]); towers.courses(r, 5.6, z1, 4, CREAM, 21, []) if G == 2 else rev(m, [(5.6, r), (8.3, r), (11., r), (13.7, r), (z1, r)], 48, [q, blend(q, STAIN, .03), q, blend(q, STAIN, .03), q])
        prof = [(z1+1.15*math.sin(t*math.pi/16), r*math.cos(t*math.pi/16)) for t in range(7)]; rev(m, prof, 48, [q]*7); far() or [(tint(.8, CREAM), rev(m, [(z-.05, r-.01), (z-.05, r+.045), (z+.05, r+.045), (z+.05, r-.01)], 48)) for z in (5.6, 13.7, z1)]
        neck(prof[-1][0], .72, STEELP, .4); base = prof[-1][0]+.3; bright([(base, .56), (tip-.8, .56)], None, 1., 32) if not far() else (tint(.9, STEELP), rev(ZINC, [(base, .56), (tip-.8, .56)], 24)); tint(1., BAND); rev(PAINT, [(tip-.9, .56), (tip-.9, .76), (tip, .76), (tip, .52)], 32); tint(.14); rev(BLACK, [(tip, .52), (tip-1.8, .50), (tip-1.8, 0)], 28)
        [towers.manway(r, math.radians(a), z, .5) for a, z in ((-52, 9.2), (-52, 13.0))]
    [gallery(F, r+.10, 2.86, z, 32, (math.radians(-90),), r) for z in decks]; way_up(F, 2.86, math.radians(-90), decks, False, r)
    # Used catalyst slides down from the vessel, clean catalyst slides back into its foot: thick pipes with an expansion joint and a slide valve.
    d = V((F[0]-C[0], F[1]-C[1], 0)); far_ = d.length; d.normalize(); at_ = lambda s, z: V((*C, 0))+d*s+UP*z; shell_ = R if G < 3 else 4.44
    hi = (at_(shell_-.15, 15.55 if G == 2 else 15.1), at_(far_-r+.2, 14.45 if G == 2 else 13.7)); lo = (at_(far_-r+.12, 6.05), at_(R-.1 if G < 3 else 4.3, 5.02 if G < 3 else 5.5))
    for a, b in (hi, lo):
        u = (b-a).normalized(); pipe([a, b], .52, CREAM, n=24, ends=False)
        if far(): continue
        collar(a+u*(.36 if a is hi[0] else .30), u, .52, DARKP if G < 3 else STEELP, 1.5, .09); collar(b-u*(.42), u, .52, DARKP if G < 3 else STEELP, 1.5, .09); c = a.lerp(b, .5)
        with spot(c, u): tint(.8, STEELP); rev(ZINC, [(-.34+.085*i, .50+(.12 if i % 2 else .02)) for i in range(9)], 28)
    # A small blower gives it air from below.
    snail(12.3, 16.75, 1.05, .42, CREAM); pipe([(12.45, 16.75, 1.55), (F[0], 16.75, 1.55), (F[0], F[1], 1.55), (*F, 3.5)], .19, hot, bend=.45)
def feeder():
    """Coal, coke or waste: an open hopper on four legs, and a closed screw that lifts it into the vessel."""
    x0, x1, y0, y1 = 13.85, 17.4, .35, 3.9; xm, ym = (x0+x1)/2, (y0+y1)/2; cut = .12 if G == 2 else .85; hue, m = (CREAM, COAT) if G == 2 else (INOX, STAINLESS); z = 6.7
    body = loft(x0, x1, y0, y1, cut, [(2.95, 1.32), (4.45, 0), (z, 0)], m, hue, .95 if G == 2 else 1.6, (1.8, 1.3, .4, .15 if G == 2 else .03), seed=8); loft(x0-.05, x1+.05, y0-.05, y1+.05, cut, [(5.55, 0), (6.15, 0)], COAT, '3a3f42', .9); trim(body, .10, '4a5052' if G == 2 else '9ba1a3', COAT if G == 2 else STAINLESS, (False, False)); rim = [V((p.x, p.y, z+.17)) for p in body[-1]]
    tint(.95, hue if G == 2 else '9ba1a3'); [g.hexa(m, [p, q, q+(c-q)*.09, p+(c-p)*.09, p+UP*.34, q+UP*.34, q+(c-q)*.09+UP*.34, p+(c-p)*.09+UP*.34]) for a, b in zip(rim, rim[1:]+rim[:1]) if (a-b).length > .05 for p, q, c in ((a-UP*.17, b-UP*.17, V((xm, ym, z))),)]
    k = .22 if G == 2 else .42; heap(x0+k, x1-k, y0+k, y1-k, lambda x, y: z+.04+.42*max(0, 1-max(abs(x-xm)/(xm-x0), abs(y-ym)/(ym-y0)))**.8, 130, .13, 6)
    for x in (x0+.24, x1-.24):
        for y in (y0+.24, y1-.24): leg(x, y, 4.75, .24)
    tint(.68, IRONP if G < 3 else STEELP); mm = PAINT if G < 3 else ZINC
    for a, b in (((x0+.24, y0+.24), (x1-.24, y0+.24)), ((x1-.24, y0+.24), (x1-.24, y1-.24)), ((x0+.24, y0+.24), (x0+.24, y1-.24))): bar(mm, (*a, 4.55), (*b, 4.55), .16, .22); far() or bar(mm, (*a, 1.0), (*b, 4.3), .09)
    s = V((xm, ym, 2.35)); a = math.radians(-12 if G == 2 else -35); e = V((*C, 7.35))+polar((R if G < 3 else 4.53)-.5, a); u = (e-s).normalized(); out_ = e-u*(.88/abs(u.dot(polar(1, a)))); q = s-u*.75; pipe([q, e], .40, PIPEH, n=22, ends=False); gleam(s+u*1.6, out_-u*.2, .40); tint(.7, IRONP if G < 3 else STEELP); block(xm-.52, xm+.52, ym-.52, ym+.52, 2.45, 2.98, mm)
    with spot(q-u*.95, u): tint(1., '5b6468'); rev(PAINT, [(0, 0), (0, .26), (.08, .34), (.62, .34), (.66, .44), (.95, .44), (.95, 0)], 22); near() and [box(PAINT, polar(.355, t, .36), (.05, .03, .48), t) for t in (math.tau*i/14 for i in range(14))]
    if far(): return
    [collar(s+u*t, u, .40, SEAM if G < 3 else STEELP, 1.35, .07) for t in (1.5, 3.7, 5.9)]; collar(out_, u, .40, DARKP if G < 3 else STEELP, 1.6, .08); p = s+u*4.35; tint(.65, IRONP if G < 3 else STEELP); [bar(mm, (p.x+n.x*w, p.y+n.y*w, T), p-UP*.3+n*w*.55, .12) for n in (V((-u.y, u.x, 0)).normalized(),) for w in (-.42, .42)]
    p = q-u*.5; tint(.7); box(CON, (p.x, p.y, (T+p.z-.42)/2), (.6, .6, p.z-.42-T))
def pressure_stage():
    """G3: one closed case with the pumps in it, and on it six forged bottles that share one pipe into the vessel."""
    x0, x1, y0, y1 = .25, 1.52, 4.9, 15.8; xm = (x0+x1)/2; case = loft(x0, x1, y0, y1, .28, [(T, .06), (.5, 0), (2.7, 0), (3.05, .22)], STAINLESS, INOX, .95, (1.8, 1.3, .45, .02), seed=5, lids=((1, 2, .2, .32, .15, .22), (1, 2, .2, .32, .45, .52), (1, 2, .2, .32, .75, .82))); trim(case[1:], .07, '9ba1a3', ends=(False, True)); loft(x0-.02, x1+.02, y0-.02, y1+.02, .28, [(1.9, 0), (2.35, 0)], COAT, '3a3f42', .9)
    zm = 8.95; Y = [5.85+1.8*k for k in range(6)]
    for i, y in enumerate(Y):
        with here(xm, y):
            r = .52; prof = [(3.05, r*.9), (3.2, r)]+[(7.7+.55*math.sin(t*math.pi/12), max(.16, r*math.cos(t*math.pi/12))) for t in range(6)]+[(8.3, .15), (8.55, .15)]
            if i % 2: bright(prof, None, 1., 32)
            else: q = lin('c4c1b7', .97); rev(COAT, prof, 32, [q]*len(prof))
            if not far(): tint(.75, STEELP); [rev(ZINC, [(z-.09, r-.01), (z-.09, r+.05), (z+.09, r+.05), (z+.09, r-.01)], 32) for z in (4.1, 6.9)]; rev(ZINC, [(3.0, r+.12), (3.12, r+.12), (3.12, r-.05)], 28); near() and bolts(3.15, r+.06, 12, .06)
        pipe([(xm, y, 8.5), (xm, y, zm)], .11, STEELP, ends=False); valve((xm, y, 8.62), (1, 0, 0), .12, .24)
    pipe([(xm, Y[0]-.35, zm), (xm, Y[-1]+.35, zm)], .17, STEELP); [cap((xm, y, zm), a, .17, ZINC, 14) for y, a in ((Y[0]-.35, '-Y'), (Y[-1]+.35, 'Y'))]
    tint(.7, STEELP); far() or [bar(ZINC, (xm-.0, a, z), (xm-.0, b, z), .07, .12) for z in (4.1, 6.9) for a, b in zip([y+.5 for y in Y], [y-.5 for y in Y[1:]])]
    y = 8.55; t = (y-6.6)/(10-6.6); wall = 7.4-4.42/math.cos(math.pi/8)*(math.cos(math.pi/4)+(1-math.cos(math.pi/4))*((y-(10-4.784*math.sin(math.pi/4)))/(4.784*math.sin(math.pi/4)))); pipe([(xm, y, zm), (wall+.15, y, zm)], .17, STEELP, ends=False); far() or collar((wall-.12, y, zm), (1, 0, 0), .25, STEELP, 1.7, .06)
    pipe([(.88, IN_Y+.2, LOW), (.88, y0+.1, LOW)], .20, STEELP, ends=False); far() or (collar((.88, y0-.08, LOW), (0, 1, 0), .25, STEELP, 1.5, .06), valve((.88, 2.9, LOW+.06), (0, 0, 1), .16, .34), climb(x1-.02, 14.9, T, 3.0, 'E', False))


# ------------------------------------------------------------------ the rest of the yard
def yard(decks):
    hue = {1: '7f8482', 2: 'a9aaa4', 3: 'a9adab'}[G]; cabinets(3., 10.4, 16.25, 17.4, 2.55, 4, hue)
    for i in range(4) if not far() else ():         # vents and doors at the back
        a = 3.+1.85*i; tint(1., hue); block(a+.08, a+1.77, 17.4, 17.43, .46, 2.42); tint(.35, DARKP); near() and [block(a+.35, a+1.5, 17.43, 17.445, z+.08*j, z+.035+.08*j) for z in (.65, 1.85) for j in range(5)]
    if near(): tint(.6); [bar(ZINC, (x, 16.8, 2.6), (x, 16.8, 3.3), .05) for x in (3.9, 9.4)]; bar(ZINC, (3.6, 16.8, 3.32), (9.7, 16.8, 3.32), .34, .07); tint(.25); [bar(BLACK, (3.6, 16.8+q, 3.38), (9.7, 16.8+q, 3.38), .06) for q in (-.1, 0, .1)]; [bar(BLACK, (x+q, 16.4, 3.38), (x+q, 14.6 if G < 3 else 14.3, 4.95), .05) for x in (5.4,) for q in (-.1, 0, .1)]
    if G < 3:
        if G == 1: old_tank((1.0, 8.0, 1.35), 6.6, .76, 'a3a49e', 'Y', [(1.4, .5, .2), (4.8, -.6, .2)], 5, .6, '5b4a3c', feet=(.18, .82))
        else: vessel((1.0, 8.0, 1.35), 6.6, .76, BODY, 'Y', feet=(.18, .82), seed=5)
        pipe([(1.0, 9.6, 2.05), (1.0, 9.6, 2.45), (1.0, 6.9, 2.45), (1.0, 6.9, .6), (2.75, 6.9, .6), (2.75, 6.9, 2.95)], .10, STEELP, bend=.22, ends=False) if not far() else None; far() or (valve((1.0, 9.6, 2.35), (0, 0, 1), .16, .24), gauge((1.0, 7.98, 1.6), '-Y', .14))
    if G == 1:
        pump(15.3, 2.25, math.pi/2, .95, '5b6468'); pipe([(12.85, 2.25, 1.7), (13.5, 2.25, 1.7), (13.5, 2.25, .93), (14.3, 2.25, .93)], .14, PIPEH, bend=.25); pipe([(14.4, 2.25, 1.5), (14.4, 2.25, 3.3), (14.4, 7.4, 3.3)], .13, PIPEH, bend=.35); valve((14.4, 4.2, 3.35), (0, 0, 1), .18, .3); far() or gauge((14.4, 2.08, 2.5), '-Y', .13)
        [barrel(x, y, h, T) for x, y, h in ((14.4, .75, '5b5e5e'), (15.2, .7, 'a9a79f'), (16.0, .78, '2c5558'), (16.8, .72, '7b7d7a'))]
        # Fresh catalyst waits in crates and sacks where the next grade puts its regenerator.
        tint(.9); [block(13.2+.6*i, 13.32+.6*i, 15.95, 17.5, T, .27, WOOD) for i in range(7)]; tint(1.); [block(13.1, 17.0, 16.0+.36*i, 16.24+.36*i, .27, .32, WOOD) for i in range(5)]; tint(1.)
        [fab.crate(x, y, z, (1.05, 1.1, .85), i) for i, (x, y, z) in enumerate(((13.2, 16.2, .32), (14.35, 16.25, .32), (15.5, 16.2, .32), (13.75, 16.25, 1.19)))]
        e = random.Random(4); [sack((15.0+.75*(i % 3)+e.uniform(-.05, .05), 12.3+.0*i+(.55 if i % 2 else 0), .30+.24*(i//3)), e.uniform(-.3, .3), e) for i in range(8)]; tint(1.); block(14.5, 17.1, 11.85, 13.4, T, .30, WOOD)
        far() or [barrel(x, y, h, T) for x, y, h in ((17.45, 16.6, '5b5e5e'), (17.45, 17.3, 'a9a79f'))]
    for a in ((-2.1, 1.2) if G < 3 else (-2.0, 2.0)):
        for z in decks[-1:]: p = V((*C, z))+polar(5.62, a); lamp(p.x, p.y, z, 2.1)
    if G == 3 and not far():
        # Conduits and small cabinets on the panels.
        with here(*C):
            for a, z, w in ((-1.963, 6.6, .5), (-.785+.0, 6.2, 0), (-1.963, 12.6, .45)):
                if w: d = polar(4.42, a); s = V((-math.sin(a), math.cos(a), 0)); tint(.95, GREYP); [g.hexa(COAT, [d+s*(u*w/2+.9)+polar(o, a)+UP*(z+h) for h in (0, .75) for u, o in ((-1, 0), (1, 0), (1, .24), (-1, .24))])]; tint(.8, STEELP); [bar(ZINC, d+s*(.9+q)+polar(.06, a)+UP*(z+.75), d+s*(.9+q)+polar(.06, a)+UP*(z+2.6), .05) for q in (-.12, 0, .12)]
def sack(p, turn, e):
    if far(): return
    with here(*p, turn): tint(e.uniform(.9, 1.1), 'c4bda8'); f = .34; pts = [(x*k*.38, y*k*.24, z) for z, k in ((0, .85), (.09, 1.), (.17, .95), (.23, .62)) for x, y in ((-1, -1), (0, -1.1), (1, -1), (1.05, 0), (1, 1), (0, 1.1), (-1, 1), (-1.05, 0))]; faces(COAT, pts, [(j*8+i, j*8+(i+1) % 8, (j+1)*8+(i+1) % 8, (j+1)*8+i) for j in range(3) for i in range(8)]+[tuple(24+i for i in range(8))], True)
def fixed():
    with here(-W/2, -W/2):
        ground_(); hz = reactor(); decks = frame(); gas_way(hz); attachment(); yard(decks)
        if G > 1: regenerator(); feeder()
        if G > 2: pressure_stage()
def main(grade):
    setup(grade); marks = {'Port_feed_in': (-W/2, IN_Y-W/2, PORT), 'Port_product_out': (W/2, OUT_Y-W/2, PORT), 'Port_liquid_out': (DRAIN_X-W/2, -W/2, LOW)}
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    fab.finishes(); export([('Steel', None, Matrix.Identity(4), fixed)], marks, (Path(q.output)/f'gas_reactor_g{G}.glb').resolve(), Pictures(), (W/2, W/2), TOP[G]+.05)
if __name__ == '__main__': main(1)
