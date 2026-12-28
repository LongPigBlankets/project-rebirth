"""The Contactor, grades 1 to 4, on one 12 x 18 m plot: gas climbs a tower, a cool liquid rains down through it and takes something out of the gas.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build contactor_plant contactor_plant_g2 --out assets/buildings/contactor_plant

After the mockups docs/plans/contactor-g1/g2/g3/g4-mockup.jpg. Places come from docs/plans/contactor_draft.py, whose heights count from a slab of 0.25 m; here it is
0.15 m. The other three builders only name their grade. Tech Levels 2, 3, 4 and 5; nothing of this is in the game yet.

How it works. Gas comes in at the west edge, the blower sends it into the foot of the tower, it leaves at the head, drops its last water in the drum on the east side,
passes the filters and leaves at the east edge. Liquid comes in at the front edge into the tank; the pump under the cooler sends it through the cooler and up the
riser into the head. From G2 the loaded liquid is pumped through the plate exchanger into the stripping column; steam from the north edge boils it clean, and it runs
back through the exchanger into the tank. The column's vapour turns liquid in the air cooler on the frame; what stays gas goes through the sulfur box and out at the north
edge. The retort in the north-west makes coal gas and sends it along the west edge into the blower's inlet.
The rain behind the glass is the telling mechanism: two sheets of bright drops, one behind the other. Each sinks by exactly the length of its own pattern (FALL) and starts again. It is that
much longer than the window and passes through a slit in the lit chamber's ceiling and floor, so that it stays inside the tower. The two lengths fit neither each other nor the panes, so no two
panes show the same drops.
Moving parts: ContactorRain and ContactorRainBehind; at G1 and in G4's second stage ContactorRain1 and ContactorRain1Behind with shorter patterns, because there is less room above the glass;
ContactorBlower; at G1 ContactorEngine. scripts/contactor_model.gd moves them.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
drumkit = liquid.tunnel.drum
A, S, D, TANK = (4.3, 9.4), (10., 13.2), (10.2, 9.4), (7., 3.)       # tower, stripping column, drum or guard bed, liquor tank
AW = -math.pi/4                                       # the way the glass looks: south-east
BX = 1.95                                             # the blower's axis
WET, DROP, PURPLE = 'Contactor_Wet', 'Contactor_Drop', '35224f'
FALL = {'ContactorRain': 3., 'ContactorRainBehind': 1.7, 'ContactorRain1': 1.04, 'ContactorRain1Behind': .79}    # how far each sheet sinks before it starts again; scripts/contactor_model.gd has the same numbers
DEEP, BEHIND = .17, .08                               # the rain falls this far behind the wall, the second sheet this much further
WOOD = 'Contactor_Timber'                             # grey boards, made by plant_kit.grey_timber
Q4 = 2.46
SIZE_ = {1: dict(R=1.80, glass=(4.15, 8.25, 1.35, 3), top=13.9), 2: dict(R=1.80, RH=2.25, z1=11.1, z2=13.3, r1=3.10, decks=(3.4, 10.8), glass=(4.1, 10.1, 1.15, 3), band=(11.85, 12.75), arch=15.75, pipe=.36, top=16.9),
         3: dict(R=2.05, RH=2.55, z1=14.0, z2=16.8, r1=3.15, decks=(3.4, 8.6, 13.7), glass=(4.15, 12.9, 1.40, 4), band=(14.95, 16.1), arch=19.65, pipe=.40, top=20.9), 4: dict(R=Q4, glass=(4.3, 12.3, 1.42, 3), arch=22.95, pipe=.38, top=23.9)}
P = {}


# ------------------------------------------------------------------ shapes for every grade
def walk(c, r0, r1, z, gates=(), a0=0., a1=math.tau, arms=(), shell=None, sides=48):
    """A round walkway, whole or in part: deck, edge beam, toe board, two rails with a gap at each gate (radians). `arms` are the angles of its beams, from the shell to the edge."""
    sides = min(sides, 40) if G == 3 else sides; whole = a1-a0 > 6.2; span = a1-a0; k = max(5, round(sides*span/math.tau*(1. if near() else .6 if not far() else .34))); A_ = [a0+span*i/k for i in range(k+1)]; m = METAL
    with here(*c):
        for a, b in zip(A_, A_[1:]): tint(1., '4b5153'); g.hexa(PAINT, [polar(r, t, q) for q in (z-.07, z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))])
        if near(): tint(.55, '3a4042'); [faces(PAINT, [polar(u, a+s*.012/u, z+.004) for u, s in ((r0+.02, -1), (r1-.03, -1), (r1-.03, 1), (r0+.02, 1))], [(0, 1, 2, 3)]) for a in A_[::2]]; [faces(PAINT, [polar(u, t, z+.004) for u, t in ((q-.01, a), (q+.01, a), (q+.01, b), (q-.01, b))], [(0, 1, 2, 3)]) for a, b in zip(A_, A_[1:]) for q in (r0+(r1-r0)/3, r0+(r1-r0)*2/3)]
        frame(.75); [bar(m, polar(r1, a, z-.10), polar(r1, b, z-.10), .06, .22) for a, b in zip(A_, A_[1:])]
        if shell and not far(): [bar(m, polar(shell-.04, a, z-.15), polar(r1-.05, a, z-.15), .10, .16) for a in arms]
        w = .055 if not far() else .09; e = r1-.05; gap = .40/e; tint(.95, RAIL); near_gate = lambda a: any(abs((a-q+math.pi) % math.tau-math.pi) < gap for q in gates); cuts = sorted(q+s*gap+math.tau*t for q in gates for s in (-1, 1) for t in (-1, 0, 1)); T_ = sorted({*A_, *(q for q in cuts if a0+1e-3 < q < a1-1e-3)})
        for a, b in zip(T_, T_[1:]):
            if near_gate((a+b)/2): continue
            [bar(PAINT, polar(e, a, z+q), polar(e, b, z+q), w) for q in ((1.1, .58) if not far() else (1.1,))]; near() and faces(PAINT, [polar(e+o, t, z+q) for o in (.02, .035) for t, q in ((a, .0), (b, .0), (b, .13), (a, .13))], [(3, 2, 1, 0), (4, 5, 6, 7), (2, 3, 7, 6)])
        n = max(3, round(span*e/(.95 if near() else 1.9 if not far() else 3.6))); posts = [a0+span*i/n for i in range(n+(not whole))]; [bar(PAINT, polar(e, a, z), polar(e, a, z+1.1), w) for a in [q for q in posts if not near_gate(q)]+([q+s*gap for q in gates for s in (-1, 1)] if not far() else [])]
        if not whole: [bar(PAINT, polar(r0+.03, a, z+q), polar(e, a, z+q), w) for a in (a0, a1) for q in ((1.1, .58) if not far() else (1.1,))]; far() or [bar(PAINT, polar(r0+.05, a, z), polar(r0+.05, a, z+1.1), w) for a in (a0, a1)]
def rung_way(c, r, a, stops, hold=None, cage=True): gas.way_up(c, r, a, stops, cage, hold)
def window(at, r, z0, z1, w, panes, edge, slats=False, deep=.85, lip=.15, f=.16, flat=False):
    """The glass on the rain: a bolted frame, thick panes, and behind them a lit chamber with the wet packing. Drawn as if it looked south, then turned."""
    h = w/2; back = -(r-deep); fall = -(r-DEEP); front = -(r+lip); flush = -(r-.03 if flat else math.sqrt(max(.1, r*r-(h+f)**2))-.12)
    with here(*at, 0, AW+math.pi/2):
        lit = lambda v: lin('9cc6c1', v)
        for s in (-1, 1): faces(WET, [(s*h, front+.05, z0), (s*h, back, z0), (s*h, back, z1), (s*h, front+.05, z1)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], False, [lit(q) for q in (.62, .34, .30, .55)])
        for z, up in ((z0, 1), (z1, 0)):       # floor and ceiling, each with a slit for the rain
            for a, b in ((front+.05, fall-.06), (fall+BEHIND+.06, back)): q = [(-h, a, z), (h, a, z), (h, b, z), (-h, b, z)]; faces(WET, q, [(0, 1, 2, 3) if up else (3, 2, 1, 0)], False, [lit(.5 if up else .22)]*4)
        faces(WET, [(-h, back, z0), (h, back, z0), (h, back, z1), (-h, back, z1)], [(0, 1, 2, 3)], False, [lit(q) for q in (.45, .45, .6, .6)]); n = max(2, round((z1-z0)/(.44 if not far() else .9))); e = random.Random(5); step = (z1-z0)/n
        for j in range(n):
            a, b = z0+step*j, z0+step*(j+1)
            if slats or far(): v = e.uniform(.55, .85); faces(WET, [(-h, back-.03, a), (h, back-.03, a), (h, back-.03, b), (-h, back-.03, b)], [(0, 1, 2, 3)], False, [lit(v*q) for q in (.75, .75, 1.1, 1.1)])
            else:       # folded steel sheets, their folds leaning left and right in turn
                k = max(3, round(w/(.115 if near() else .24))); lean = .10*(1 if j % 2 else -1); X = lambda i, t: max(-h, min(h, -h+w*i/k+lean*t))
                for i in range(-1, k+1):
                    d0, d1 = (0, .13) if i % 2 else (.13, 0); v = (.98 if i % 2 else .58)*e.uniform(.92, 1.06); q = [(X(i, -1), back-d0, a), (X(i+1, -1), back-d1, a), (X(i+1, 1), back-d1, b), (X(i, 1), back-d0, b)]
                    if q[1][0]-q[0][0] > .01 or q[2][0]-q[3][0] > .01: faces(WET, q, [(0, 1, 2, 3)], False, [lit(v*s) for s in (.8, .8, 1.1, 1.1)])
            if slats and not far():       # wet laths, laid in rows that leave room for each other
                for t, y in ((.12, .10), (.62, .30)): tint(e.uniform(.75, 1.1), '4f6f70'); block(-h, h, back-y-.10, back-y, a+step*t, a+step*t+.045, COAT)
            elif not far(): tint(.8, '55686a'); block(-h, h, back-.20, back-.0, a-.010, a+.010, COAT)
        tint(1.); far() or faces(PANE, [(-h, front+.07, z0), (h, front+.07, z0), (h, front+.07, z1), (-h, front+.07, z1)], [(0, 1, 2, 3)])
        m = RUST if G == 1 else COAT; tint(.62 if G == 1 else .85, edge); mid = (front+flush)/2; dy = flush-front; short = fall-.07-front       # above and below, the frame ends in front of the rain
        for s in (-1, 1): box(m, (s*(h+f/2), mid, (z0+z1)/2), (f, dy, z1-z0+2*f))
        for i in range(panes+1): z = z0+(z1-z0)*i/panes; t = f if i in (0, panes) else .06; box(m, (0, front+short/2 if i in (0, panes) else front+.06, z+(-f/2 if i == 0 else f/2 if i == panes else 0)), (w, short if i in (0, panes) else .12, t))
        if near(): tint(.55 if G < 4 else .8, STEELP if G > 1 else None); n = round((z1-z0)/.36); [box(ZINC if G > 1 else IRON, (s*(h+f/2), front-.015, z0+(z1-z0)*i/n), (.05, .035, .05)) for i in range(n+1) for s in (-1, 1)]; [box(ZINC if G > 1 else IRON, (-h+w*(i+.5)/5, front-.015, z), (.05, .035, .05)) for i in range(5) for z in (z0-f/2, z1+f/2)]
        if G > 1 and not far(): tint(.6, FRAME); block(-h-f-.04, h+f+.04, front-.05, fall-.07, z1+f, z1+f+.05, METAL)
def rain(r, z0, z1, w, name, seed=4):
    """One sheet of falling liquid. Origin: the tower's middle at the foot of the window. Its pattern repeats after FALL[name] metres and reaches that far above the window; a drop that the
    pattern's end cuts in two goes on at its beginning, so nothing jumps when the sheet starts again."""
    fall = FALL[name]; behind = name.endswith('Behind')
    def draw():
        e = random.Random(seed+7*behind); top = z1-z0+fall; per, wide = (12.5, 1.) if near() else (8, 1.5) if not far() else (5, 2.3); n = round(per*w*fall); at = [(i+e.random())/n-.5 for i in range(n)]; e.shuffle(at); drops = []       # spread evenly across the pane, no clusters
        for x in at: L = min(fall*.8, e.uniform(.60, 1.05) if e.random() < .22 else e.uniform(.13, .52)); drops.append((x*.95*w, e.uniform(0, fall), L, e.uniform(.014, .032)*(.8 if behind else 1.), e.uniform(-.025, .025)+behind*BEHIND, e.uniform(.8, 1.)*(.72 if behind else 1.)))
        with here(0, 0, 0, AW+math.pi/2):
            for x, z, L, q, y, v in drops:
                for k in range(-1, math.ceil(top/fall)+1):
                    a, b = max(0, z+k*fall), min(top, z+k*fall+L)
                    if b-a > .01: u0, u1 = (q*wide*(.5-.28*(t-z-k*fall)/L) for t in (a, b)); y_ = -(r-DEEP)+y; faces(DROP, [(x-u0, y_, a), (x+u0, y_, a), (x+u1, y_, b), (x-u1, y_, b)], [(0, 1, 2, 3)], False, [[v]*3]*4)
    return draw
def stuff():
    """The two materials of the glass, wet, softly lit packing and bright drops, and the grey timber."""
    drumkit.material(WET, (.62, .84, .82), (.075, .135, .13)); drumkit.material(DROP, (.93, .98, .98), (.62, .72, .72)); grey_timber(WOOD)
def motor_on(p, d, r, L, hue):
    """A finned motor that lies along `d`; `p` is its shaft end."""
    with spot(p, d): motor_up((0, 0), 0., r, L, hue)
def arm(a, b, w=.09):
    """A strut with a clamp round the pipe at its far end."""
    if far(): return
    a, b = V(a), V(b); frame(.75); bar(METAL, a, b, w); box(METAL, b, (.16, .16, .20))


# ------------------------------------------------------------------ grades 2 and 3: a clean plant with two columns
PILLARS = (-76, -12, 46, 88, 135, 208, 243)      # the one at 208 leaves room for the coal gas pipe
UPWAY = math.radians(60)
def tower():
    r, rh, z1, z2, r1, decks = (P[k] for k in ('R', 'RH', 'z1', 'z2', 'r1', 'decks')); lo, hi, w, n = P['glass']; f = .16; gap = (AW, math.asin((w/2+f*.6)/r), lo-f*.6, hi+f*.6); body, head_ = (WHITE, STEELP) if G == 2 else (STEELP, WHITE)
    with here(*A):
        tint(.76); rev(CON, [(T, r+.62), (.34, r+.62), (.34, 0)], 60); tint(.75, FRAME); rev(METAL, [(.34, r+.46), (.44, r+.46), (.44, r+.30)], 60); near() and bolts(.47, r+.38, 28, .075)
        wall(r+.30, .40, 1.05, STEELP, 1, 3); bright([(1.05, r+.30), (1.34, r)], None, .9, 60); wall(r, 1.3, z1, body, 5 if G == 2 else 6, 7, gap, None, 1., (.07, .05) if G == 2 else (.035, .02)); tint(.7, FRAME); far() or [ribbon(r, z, .06, .06, METAL, gap) for z in ((1.40, 2.45, 5.05, 6.95, 8.85, z1-.55) if G == 2 else (1.40, 2.45, z1-.55))]
        # The thicker head, in which the liquid is spread and drops are caught.
        cone = [(z1, r), (z1+.5, rh)]; bright(cone, None, .9, 60) if head_ == STEELP else lid(cone, head_); wall(rh, z1+.5, z2, head_, 1, 5); hz = dome(rh, z2, rh*.42, .52, head_); stripe(rh, *P['band'], PURPLE, 60)
        if not far(): tint(.6 if head_ == STEELP else .75, STEELP if head_ == STEELP else FRAME); [ribbon(rh, z, .04, .045, ZINC if head_ == STEELP else METAL) for z in (z1+.5, z2)]
        bright([(hz-.12, .54), (hz+.10, .54), (hz+.10, .78), (hz+.20, .78), (hz+.20, .5)], None, .8, 28); near() and bolts(hz+.21, .68, 14, .07)
        if G == 2: towers.manway(r, math.radians(158), 4.42, .32)      # at the lower walkway: the purple band fills the head's wall above the upper one
    P['neck'] = hz; window(A, r, lo, hi, w, n, FRAME); arms = [math.radians(q) for q in PILLARS]
    for i, z in enumerate(decks):
        half = math.radians(31); open_ = G == 3 and i == 1; walk(A, r+.06 if i < len(decks)-1 else r+.04, r1, z, (UPWAY,), *((AW+half, AW+math.tau-half) if open_ else (0., math.tau)), arms, r, 48)
    pillars(A, r1+.10, decks, arms, .10); rung_way(A, r1+.03, UPWAY, decks)
    [lamp(p.x, p.y, decks[-1], 1.95) for p in (at_c(A, r1-.10, q, 0) for q in (-2.2, .35, 2.4))]; k = math.radians(165); hatch(at_c(A, r-.02, k, 2.05), polar(1, k), .44); relief(tuple(at_c(A, rh*.62, 3.4, on_dome(rh, z2, rh*.42, rh*.62))), 3.4)
    far() or [nozzle(tuple(at_c(A, rh*.6, 1.1, on_dome(rh, z2, rh*.42, rh*.6))), .10, None, .16), gauge(tuple(at_c(A, rh*.6, 1.1, on_dome(rh, z2, rh*.42, rh*.6)+.36)), '-Y', .14)]
    for i, (q, z) in enumerate(((-88, 5.4), (0, 6.2), (-95, 8.0))): junction(tuple(at_c(A, r, math.radians(q), z)), tuple(polar(1, math.radians(q))), i)
    if G == 2 and not far():       # a measuring line up the back, with three boxes that read the temperature of the packing
        a = math.radians(186); p = at_c(A, r+.03, a, 0); tint(.7, STEELP); tube(ZINC, [p+UP*1.7, p+UP*10.7], .025, 6); [box(ZINC, at_c(A, r+.02, a, z), (.07, .12, .05), a) for z in (2.8, 4.4, 5.9, 7.7, 9.6)]; [junction(tuple(at_c(A, r, a+.09, z)), tuple(polar(1, a+.09)), i, .5) for i, z in enumerate((4.6, 7.5, 9.9))]
def gas_way():
    """In at the west edge, through the blower into the tower's foot; out over the top and down into the drum."""
    r, z = (1.5, 1.80) if G == 2 else (1.62, 1.92); y0, y1 = 2.3, 3.75; L = y1-y0; hue = WHITE if G == 2 else STEELP; duct = .42 if G == 2 else .45; zo = z+.70 if G == 2 else z+.62
    tint(.74); block(BX-1.2, BX+1.2, 2.0, 4.0, T, .46, CON); frame(.7); [block(BX-1.0, BX+1.0, y-.07, y+.07, .46, z-r*.62, METAL) for y in (2.62, 3.44)]; far() or [block(BX-1.1, BX+1.1, y-.17, y+.17, .46, .52, METAL) for y in (2.62, 3.44)]
    with spot((BX, y1, z), '-Y'):
        if G == 2: q = lin(WHITE); rev(COAT, [(0, r), (L*.5, r), (L, r)], 56, [blend(q, STAIN, .06), q, blend(q, STAIN, .06)])
        else: bright([(0, r), (L, r)], None, 1., 56)
        tint(.8, FRAME); rev(METAL, [(-.05, .3), (-.05, r+.02)], 48); [rev(METAL, [(a-.05, r-.02), (a-.05, r+.10), (a+.05, r+.10), (a+.05, r-.02)], 56) for a in (0, L)]; near() and [bolts(a+.06, r+.05, 32, .055) for a in (0, L)]
        frame(.72); rev(METAL, [(L+.02, r), (L+.05, r*.97), (L+.09, .74), (L+.09, .74), (L+.22, .60), (L+.22, .42), (L+.34, .36), (L+.34, 0)], 40); far() or [bar(METAL, polar(.70, a, L+.13), polar(r*.93, a, L+.08), .06, .12) for a in (math.tau*(i+.5)/10 for i in range(10))]; near() and bolts(L+.24, .51, 12, .055)
        if not far(): tint(.7, FRAME); [bar(METAL, polar(r*1.0, a, .1), polar(r*1.0, a, L-.1), .05, .05) for a in (math.tau*(i+.25)/12 for i in range(12))] if G == 2 else None
    m = .42 if G == 2 else .52; tint(.72); block(BX-.58, BX+.58, .42, 1.62, T, z-m*1.32, CON); frame(.7); block(BX-.46, BX+.46, .5, 1.55, z-m*1.32, z-m*1.05, METAL); motor_on((BX, 1.58, z), (0, -1, 0), m, .84, TEALP if G == 2 else STEELP)
    ref.edge(0., 5., -1, .33, PIPEH); run([(.70, 5., LOW), (BX, 5., LOW), (BX, 5., z), (BX, 3.80, z)], .33, bend=.55, ends=(False, True)); joints([((1.22, 5., LOW), (1, 0, 0))], .33)
    pipe([(BX+(.95 if G == 2 else 1.12), 3.02, zo), (A[0], 3.02, zo), (A[0], A[1]-P['R']+.05, zo)], duct, WHITE if G == 2 else STEELP, bend=.85, n=24, ends=False); joints([((A[0], 4.2, zo), (0, 1, 0)), ((A[0], A[1]-P['R']-.16, zo), (0, 1, 0))], duct, STEELP); prop(A[0], 5.2, T, zo-duct+.03, .15); far() or box(frame(.7), (A[0], 5.2, zo-duct), (.62, .16, .08)); gauge((BX+.9, 2.2, z+.9), '-Y', .13)
    a, r = P['arch'], P['pipe']; top = P['drum']; run([(*A, P['neck']+.15), (*A, a), (D[0], A[1], a), (*D, top+.02)], r, bend=1.0, every=99); z_ = P['s_walk'][0]-.10; joints([(((A[0]+D[0])/2, A[1], a), (1, 0, 0)), ((*D, z_-.9 if G == 2 else 13.), UP)], r); arm((D[0], S[1]-P['s_walk'][1]-.02, z_), (D[0], D[1]+r*.9, z_), .11)
    G == 3 and arm((D[0], S[1]-P['s']+.04, 14.22), (D[0], D[1]+r*.9, 14.22), .12)
def coupling_():
    """Between motor and blower: the shaft, a coupling with a yellow mark, and a bladed disc that keeps the heat of the gas from the motor. Local z looks south; origin at the blower's bearing."""
    L = .36; tint(.95, STEELP); rev(ZINC, [(-.06, .085), (L+.06, .085)], 14)
    for a, b, q in ((.17, .235, .30), (.245, .31, .30)): tint(.9, STEELP); rev(ZINC, [(a, 0), (a, q), (b, q), (b, 0)], 24)
    tint(.9, STEELP); rev(ZINC, [(.02, 0), (.02, .20), (.12, .20), (.12, 0)], 18)
    for i in range(6): a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.98, STEELP); g.hexa(ZINC, [u*q+s*w+UP*(.07+w*.30+d) for d in (0, .02) for q, w in ((.16, -.07), (.40, -.13), (.40, .13), (.16, .07))])
    tint(1., YELLOW); [box(COAT, polar(.302, a, .24), (.02, .16, .13), a) for a in (0, math.pi)]
def louvred(x0, x1, y0, y1, z0, z1, fans):
    """An air cooler: pale casing, dark fins between two headers, fans on its flat top. `fans` holds (from x, to x, from y, to y, how many along x, along y)."""
    cut = .10 if G == 2 else .34; h = z1-z0; L = lambda lv, m, hue, o=0., sk=None: loft(x0-o, x1+o, y0-o, y1+o, cut, lv, m, hue, 1., sk)
    L([(z0, .05), (z0+h*.16, .0), (z0+h*.16, 0)], COAT, WHITE); L([(z0+h*.16, .05), (z0+h*.62, .05)], COAT, '2a3033'); rows = L([(z0+h*.62, 0), (z1-.04, 0), (z1, .04)], COAT, WHITE, 0., (1.9, 1.2, .5, .02))
    if not far(): tint(.95, WHITE if G == 2 else STEELP); m = COAT if G == 2 else ZINC; k = 4 if near() else 2; [loft(x0, x1, y0, y1, cut, [(z, .01), (z+.035, .01)], m, WHITE if G == 2 else STEELP, .95, None) for z in (z0+h*(.16+.46*(i+.5)/k) for i in range(k))]
    return sum(roof_fans(a, b, c, d, z1, i, j, FRAME, .74, .02) for a, b, c, d, i, j in fans)
def table(x0, x1, ys, z, w=.20):
    m = frame(.85)
    for x in (x0, x1):
        for y in ys: bar(m, (x, y, T), (x, y, z-.1), w); far() or box(m, (x, y, T+.04), (w*2.2, w*2.2, .08)); near() and [box(IRON, (x+a*w*.8, y+b*w*.8, T+.10), (.05, .05, .05)) for a, b in SQUARE]
        bar(m, (x, ys[0]-w/2, z-.10), (x, ys[-1]+w/2, z-.10), w, .20)
    [bar(m, (x0-w/2, y, z-.10), (x1+w/2, y, z-.10), w*.95, .20) for y in ys]
def liquid_way():
    """In at the front edge into the tank; pump, cooler, riser, the tower's head. What is ready leaves at the east edge."""
    c = TANK; r, z1, k = (1.55, 2.95, .30) if G == 2 else (1.62, 3.65, .35); hue = CREAM if G == 2 else WHITE; q = .17 if G == 2 else .19; e = .14
    with here(*c):
        tint(.74); rev(CON, [(T, r+.20), (.34, r+.20), (.34, 0)], 44); tint(.7, FRAME); rev(METAL, [(.34, r+.10), (.42, r+.10), (.42, r-.02)], 44); near() and bolts(.44, r+.05, 22, .05); wall(r, .40, z1, hue, 3, 11); dome(r, z1, r*k, .16, hue); tint(.72, FRAME)
        far() or [ribbon(r, z, .05, .055, METAL) for z in ((1.25, 2.4) if G == 2 else (1.4, 2.95))]; towers.manway(r, math.radians(-62), 1.55 if G == 2 else 2.0, .34)
    a = math.radians(202); zr = z1+.05; n = 14 if near() else 9; ref.fence([at_c(c, r-.13, a+.34+(math.tau-.68)*i/n, zr) for i in range(n+1)]); steps(5.27 if G == 2 else 5.19, 2.3, T, zr+1.1, 'W', (*c, r)); relief((7.35, 3.3, on_dome(r, z1, r*k, .5)), .6); nozzle((6.6, 2.7, on_dome(r, z1, r*k, .5)), .12, None, .12)
    port_at('S', c[0], q); run([(c[0], .6, LOW), (c[0], c[1]-r+.05, LOW)], q, ends=(False, True)); valve((c[0], .78, LOW), UP, .2, .34)
    run([(c[0]+r-.05, 3., LOW), (10.1, 3., LOW)], q, ends=(True, False)); inline_pump((10.4, 3., LOW), (1, 0, 0), .8, TEALP if G == 2 else STEELP); run([(10.7, 3., LOW), (11.4, 3., LOW)], q, ends=(False, False)); port_at('E', 3., q); valve((9.62, 3., LOW), UP, .18, .32)
    k = .8; x = 10.38; feed_pump(x, 1.5, k, TEALP if G == 2 else '78828a', z=LOW-.98*k); frame(.7); block(x-1.43*k, x+1.43*k, 1.5-.42*k, 1.5+.42*k, T, .275, METAL); px = x-.95*k; run([(9.05, 3., LOW), (9.05, 1.5, LOW), (px-.36, 1.5, LOW)], q, bend=.30, ends=(True, False)); zc = 3.42 if G == 2 else 3.55; run([(px, 1.5, 1.55*k+LOW-.98*k-.03), (px, 1.5, zc-.03)], q, ends=(True, True))
    x0, x1 = (8.95, 11.65) if G == 2 else (8.82, 11.78); y0, y1 = (.62, 4.2) if G == 2 else (.42, 4.3); table(9.02, 11.58, (.72, 4.08), zc-.02, .20 if G == 2 else .24); frame(.75); far() or [bar(METAL, (x_, a, zc-1.05), (x_, a+b*.85, zc-.20), .08) for x_ in (11.58, 9.02) for a, b in ((.72, 1), (4.08, -1))]
    louvred(x0, x1, y0, y1, zc, zc+.95 if G == 2 else zc+1.12, [(x0+.04, x1-.04, y0+.04, y1-.04, 1 if G == 2 else 2, 2)])
    z = zc+.48; y = 5.7; X = 8.2; zh = P['z2']-.42 if G == 2 else P['z2']-.48; run([(9.4, y1-.05, z), (9.4, y, z), (X, y, z), (X, A[1], z), (X, A[1], zh), (A[0]+P['RH']-.05, A[1], zh)], q, bend=.42); prop(9.4, y, T, z-q+.02, .12); prop(X, 7.3, T, z-q+.02, .12); valve((X, 6.6, z), (-1, 0, 0), .2, .34)
    joints([((X, A[1], q_), UP) for q_ in ((6.4, 9.2) if G == 2 else (6.4, 10., 12.8))], q); [arm((A[0]+P['r1']+.02, A[1], d-.12), (X-.06, A[1], d-.12)) for d in P['decks'][1:]]; G == 2 and arm((A[0]+P['R'], A[1], 7.2), (X-.06, A[1], 7.2))
    # A small tank for what is added to the liquid.
    c = (4.75, 1.12); r, h = (.62, 2.5) if G == 2 else (.66, 3.15); upright(c, r, h, STEELP, .38, .12, 2, (1.4,), None, 5, None, .12); relief((*c, h+r*.36), 2.4); run([(c[0]+r-.04, c[1], LOW), (TANK[0]-q+.03, c[1], LOW)], .085, ends=(True, False)); valve((6.1, c[1], LOW), UP, .09, .22); joints([((TANK[0]-q-.36, c[1], LOW), (1, 0, 0))], .085)
def quarter_turn(p, d, r, way=1):
    """A low valve with a lever, for a pipe with no room above it for a wheel."""
    p, d = V(p), V(d); [collar(p+d*k, d, r, PIPEH, 1.55, .035) for k in (-.17, .17)]
    with spot(p, d): tint(.7, DARKP); rev(PAINT, [(-.16, r*1.1), (-.10, r*1.38), (.10, r*1.38), (.16, r*1.1)], 18)
    if not far(): h = r*1.38; tint(.6); bar(IRON, p+UP*(h-.02), p+UP*(h+.09), .07); tint(1., '2b3134'); bar(PAINT, p-d*way*.05+UP*(h+.09), p+d*way*.34+UP*(h+.09), .055, .025)
quarter_turn = liquid.fitting(quarter_turn)
def filters():
    """The drum that catches drops, a guard bed at G3, and two filters; the gas leaves them at their feet and goes to the east edge."""
    if G == 2:
        r = 1.; top = upright(D, r, 5.3, STEELP, .5, .30, 3, (2.9,), None, 4); relief(tuple(at_c(D, .80, .5, on_dome(r, 5.3, r*.5, .80))), .1)
        run([(D[0]-r-.03, D[1], LOW), (8.72, D[1], LOW), (8.72, 10.08, LOW), (8.1+.17, 10.08, LOW)], .06, bend=.14, ends=(True, False))      # the water it caught joins the loaded liquid
    else:
        r = 1.3; top = upright(D, r, 9.0, CREAM, .45, .34, 4, (3.4, 6.2), None, 4); a = math.radians(128); walk(D, r+.05, 1.74, 7.3, (a,), math.radians(-172), math.radians(168), [math.radians(q) for q in (-150, -90, -30, 30, 90, 150)], r, 36); rung_way(D, 1.76, a, (7.3,), r); relief(tuple(at_c(D, 1.0, -.35, on_dome(r, 9.0, r*.45, 1.0))), -.35)
    P['drum'] = top; q, zt = (.72, 5.0) if G == 2 else (.75, 6.2); y, X = 6.72, (9.28, 11.12); hue = WHITE if G == 2 else STEELP; z = 1.72; yh = 7.86 if G == 2 else 7.80
    run([(D[0], D[1]-r+.05, z), (D[0], yh, z)], .22, bend=.2, ends=(False, False)); joints([((D[0], (D[1]-r+yh+.2)/2+.02, z), (0, 1, 0))], .22); run([(X[0]-.32, yh, z), (X[1]+.32, yh, z)], .20, ends=(False, False)); far() or [collar((x, yh, z), (1, 0, 0), .20, STEELP, 1.35, .05) for x in (X[0]-.32, X[1]+.32)]
    for i, x in enumerate(X):
        with here(x, y):
            tint(.72); far() or block(-.62, .62, -.62, .62, T, .26, CON); m = frame(.8); [bar(m, polar(q*.90, a, .24), polar(q*.90, a, 1.75), .13) for a in (math.pi/4+math.pi/2*j for j in range(4))]
            foot_ = [(1.12, .16), (1.20, q*.55), (1.34, q*.86), (1.52, q)]; bright(foot_, None, .9, 36) if hue == STEELP else lid(foot_, hue, 36, .92)
            wall(q, 1.52, zt, hue, 3, 20+i); t = dome(q, zt, q*.55, .12, hue); frame(.72); far() or [ribbon(q, z_, .07, .07, METAL, None, 36) for z_ in (zt-.55, 1.75)]; far() or gauge((0, -q-.03, 2.6), '-Y', .11)
        relief((x, y, t-.02), .4+2.2*i); run([(x, yh, z), (x, y+q-.05, z)], .16, ends=(False, False)); run([(x, y, 1.16), (x, y, LOW), (D[0], y, LOW)], .19, bend=.28, ends=(False, False)); quarter_turn((x+(.42 if i == 0 else -.42), y, LOW), (1, 0, 0), .19, 1-2*i)
    run([(D[0], y, LOW), (D[0], 5., LOW), (12.-.70, 5., LOW)], .24, bend=.42, ends=(False, False)); joints([((D[0], 5.85, LOW), (0, 1, 0))], .24); ref.edge(12., 5., 1, .24, PIPEH); foot(10.9, 5., LOW-.24, .34)
def warmth():
    """The plate exchanger: hot clean liquid warms the loaded one, which a pump of its own lifts through it into the stripping column."""
    x0, x1, y0, y1 = 6.65, 8.45, 12.2, 14.2; tint(.72); block(x0-.08, x1+.08, y0-.1, y1+.1, T, .34, CON); q = .18 if G == 2 else .20
    for y in (y0+.07, y1-.07): frame(.85); block(x0, x1, y-.07, y+.07, .34, 2.95, METAL); near() and [box(IRON, (x, y+s*.10, z), (.09, .07, .09)) for s in (-1, 1) for x in (x0+.10, x1-.10) for z in (.6, 1.35, 2.1, 2.8)]
    n = 23 if near() else 11 if not far() else 1; p = (y1-y0-.36)/n; [(tint(.95 if k % 2 else .62, STEELP), block(x0+.14+.02*(k % 2), x1-.14-.02*(k % 2), y0+.18+p*k, y0+.18+p*(k+(.72 if n > 1 else 1)), .52, 2.78, ZINC)) for k in range(n)]
    tint(.7, STEELP); [bar(ZINC, (x, y0-.05, z), (x, y1+.05, z), .055) for x in (x0+.05, x1-.05) for z in (.6, 1.35, 2.1, 2.8)] if not far() else None; frame(.7); bar(METAL, ((x0+x1)/2, y0, 2.88), ((x0+x1)/2, y1, 2.88), .14, .12)
    e = A[0]+P['R']+.25; run([(e, A[1], LOW), (8.1, A[1], LOW), (8.1, 10.7, LOW)], q, bend=.36, ends=(True, False)); inline_pump((8.1, 11., LOW), (0, 1, 0), .8, TEALP if G == 2 else STEELP); run([(8.1, 11.3, LOW), (8.1, y0+.02, LOW)], q, ends=(False, True))
    z = P['feed']; r = P['s']; run([(8., y1-.02, 2.35), (8., 14.62, 2.35), (8., 14.62, z), (8., S[1], z), (S[0]-r+.05, S[1], z)], .15, bend=.26); joints([((8., 14.62, q_), UP) for q_ in ((5.4,) if G == 2 else (5.2, 8.4))], .15); [arm(at_c(S, r-.03, math.radians(145), q_), (8.06, 14.58, q_)) for q_ in ((3.9, 7.) if G == 2 else (4.2, 8.8))]; valve((8., 14.62, 3.2), (-1, 0, 0), .16, .28)
    run([(10.-.10, 14.88, LOW), (7., 14.88, LOW), (7., y1-.02, LOW)], .14, bend=.22, ends=(True, True))      # clean liquid, off the pipe between the column's foot and its boiler
    run([(7., y0+.02, 2.1), (7., TANK[1]+(1.5 if G == 2 else 1.57), 2.1)], q-.01); [prop(7., y, T, 2.1-q+.03, .12) for y in (10.9, 6.2)]; valve((7., 7.3, 2.1), UP, .2, .34); joints([((7., 9.0, 2.1), (0, 1, 0))], q-.01)
def stripping():
    """The second column. Steam boils its foot in the reboiler; the vapour that leaves its head turns liquid in the air cooler on the frame and runs back from the drum below it."""
    r = P['s']; z1, (z_top, r_top), z_low = P['s1'], P['s_walk'], P['s_low']; h = upright(S, r, z1, STEELP, .5, .30, 5, (3.0, z1*.5), (z1-1.75, z1-.55) if G == 3 else None, 9, None, .26, PURPLE); a = math.radians(-52); arms = [math.radians(q) for q in (-100, -20, 40, 100, 140, 190, 230)]
    walk(S, r+.05, r_top, z_low, (a,), math.radians(-112), math.radians(150), [q for q in arms if -1.95 < q < 2.6], r, 34); walk(S, r+.05, r_top, z_top, (a,), 0., math.tau, arms, r, 34); rung_way(S, r_top, a, (z_low, z_top), r)
    with here(*S): far() or [towers.manway(r, math.radians(q), z+1.1, .32) for q, z in ((10, z_low), (-95, z_top))[:2 if G == 2 else 1]]; far() or gauge(polar(r+.03, -1.1, z_low+1.4), polar(1, -1.1), .13)
    relief(tuple(at_c(S, r*.62, 2.6, on_dome(r, z1, r*.5, r*.62))), 2.6); y = 16.45; q = .70 if G == 2 else .80; zb = 1.62; exchanger((7.62, y, zb), 3.90, q); [towers.saddle(x, y, zb, q, 'X', w=.34) for x in (8.90, 10.72)]
    port_at('N', 7., .18, z=1.05); run([(7., 17.35, 1.05), (7., y, 1.05), (7., y, 3.05), (8.55, y, 3.05), (8.55, y, zb+q-.04)], .18, 'a9aaa5' if G == 2 else STEELP, bend=.34, ends=(True, True))
    run([(7., y, 3.05), (6.2, y, 3.05), (6.2, 14.3, 3.05), (5.1, 14.3, 3.05), (5.1, 14.3, 2.62)], .12, 'a9aaa5' if G == 2 else STEELP, bend=.26, ends=(False, True)); run([(8.55, y, zb-q+.03), (8.55, y, .48), (7.42, y, .48), (7.42, y, .24)], .07, bend=.14, ends=(True, False)); into_ground(7.42, y, .07, STEELP); far() or (tint(.7, IRONP), box(PAINT, (8.0, y, .48), (.26, .20, .24)))
    run([(10., y, zb+q-.04), (10., y, 3.25), (10., S[1]+r-.05, 3.25)], .26, bend=.42); run([(10., S[1]+r+.02, LOW), (10., y, LOW), (10., y, zb-q+.06)], .14, bend=.12, ends=(True, False)); joints([((10., y, zb-q-.03), UP)], .14)
    # The frame: the reflux drum on its deck, the air cooler on top.
    X, Y, zd = (7.75, 11.65), (15.45, 17.45), 4.2; m = frame(.85); w = .22 if G == 2 else .26; zt = zd+2.35
    for x in X:
        for q_ in Y: bar(m, (x, q_, T), (x, q_, zt-.02), w); far() or box(m, (x, q_, T+.04), (w*2, w*2, .08)); near() and [box(IRON, (x+a_*w*.75, q_+b*w*.75, T+.10), (.05, .05, .05)) for a_, b in SQUARE]
        [bar(m, (x, Y[0], z), (x, Y[1], z), w*.8, .20) for z in (zd-.16, zt-.12)]
    [bar(m, (X[0], q_, z), (X[1], q_, z), w*.8, .20) for q_ in Y for z in (zd-.16, zt-.12)]; tint(.55, FRAME); block(X[0]-.10, X[1]+.10, Y[0]-.10, Y[1]+.10, zd-.06, zd, PAINT); far() or (frame(.7), [bar(METAL, (X[1], Y[i], .4), (X[1], Y[1-i], zd-.35), .09) for i in (0, 1)], [bar(METAL, (X[1]-.0, Y[i], zd+.1), (X[1]-.0, Y[1-i], zt-.35), .06) for i in (0,)] if G == 3 else None)
    drum_((8.05, y, zd+.84), 3.3, .70, CREAM if G == 2 else WHITE, feet=(), seed=4); frame(.75); [block(x-.09, x+.09, y-.55, y+.55, zd, zd+.45, METAL) for x in (8.9, 10.5)]
    ref.fence([(X[0], 15.60, zd), (X[0], Y[0], zd), (X[1], Y[0], zd), (X[1], Y[1], zd), (X[0], Y[1], zd), (X[0], 16.12, zd)]); frame(.75); far() or bar(METAL, (X[0], Y[0], 2.75), (X[0], Y[1], 2.75), .10, .14); steps(7.44, 15.86, T, zd+1.1, 'W', .28, at=(2.75, zd-.13))
    louvred(7.9, 11.72, 15.42, 17.48, zt, zt+.64, [(8.04, 9.40, 15.46, 17.44, 1, 1), (10.32, 11.68, 15.46, 17.44, 1, 1)]); hz = P['s_arch']; q_ = .24 if G == 2 else .30; run([(*S, h-.04), (*S, hz), (S[0], y, hz), (S[0], y, zt+.60)], q_, bend=.75, every=99, ends=(True, False)); joints([((S[0], (S[1]+y)/2, hz), (0, 1, 0)), ((S[0], y, 7.95), UP)], q_); arm((S[0], S[1]+r_top-.05, z_top-.10), (S[0], y-q_*.9, z_top-.10), .10)
    run([(9.7, y, zt+.03), (9.7, y, zd+1.50)], .12, ends=(False, False)); joints([((9.7, y, (zt+zd+1.54)/2), UP)], .12); run([(10., y-.66, zd+.84), (10., S[1]+r-.05, zd+.84)], .09, ends=(True, True)); run([(8.6, y+.66, zd+.84), (8.6, 17.74, zd+.84), (8.6, 17.74, zd+1.16)], .08, bend=.13, ends=(False, False)); relief((8.6, 17.74, zd+1.20), 0.); relief((10., 15.14, 3.49), 0.); far() or gauge((9.0, y-.70, zd+.95), '-Y', .12)
def coal():
    """Coal falls from a closed hopper into a screw and is pushed through a closed, heated tube; its gas goes to the blower. What stays leaves by a bolted door into an ash bin."""
    zt = 6.3 if G == 2 else 7.3; hue = CREAM if G == 2 else 'b1b2ad'; x0, x1, y0, y1 = 1.98, 4.42, 15.05, 17.45; z0 = zt-3.3; zs = zt-1.65; cut = .14 if G == 2 else .34; y = 14.3; body = loft(x0, x1, y0, y1, cut, [(z0, .92), (zs, 0), (zt, 0)], COAT, hue, .97, (1.3, 1.2, .4, .05), seed=8); trim(body, .07, IRONP, COAT, (False, True)); loft(x0-.02, x1+.02, y0-.02, y1+.02, cut, [(zt-.62, 0), (zt-.16, 0)], COAT, IRONP, .9, None); loft(x0, x1, y0, y1, cut, [(zt, .0), (zt+.05, 0), (zt+.32, .46)], COAT, IRONP if G == 2 else 'a7a8a3', .95, None)
    c = ((x0+x1)/2, (y0+y1)/2); X = (x0+.14, x1-.14); Y = (15.62, y1-.14)
    with here(*c): tint(.8, STEELP); rev(ZINC, [(zt+.30, .40), (zt+.52, .40), (zt+.52, .48), (zt+.60, .48), (zt+.62, 0)], 24); near() and bolts(zt+.62, .42, 10, .05)
    for x in X:
        for q in Y: m = frame(.8); bar(m, (x, q, T), (x, q, zs+.25), .17); far() or box(m, (x, q, T+.04), (.38, .38, .08))
        far() or bar(frame(.75), (x, Y[0], zs-.05), (x, Y[1], zs-.05), .12, .16)
    far() or [bar(frame(.75), (X[0], q, zs-.05), (X[1], q, zs-.05), .12, .16) for q in Y]; far() or [bar(frame(.7), (X[1], Y[0], .5), (X[1], Y[1], zs-.2), .07), bar(frame(.7), (X[0], Y[1], .5), (X[0], Y[0], zs-.2), .07)]
    tint(.75, IRONP); box(PAINT, (c[0], c[1], z0-.12), (.62, .62, .34)); zq = 1.72; pipe([(c[0], c[1], z0-.2), (c[0], c[1], zq)], .27, STEELP, ends=False); joints([((c[0], c[1], z0-.55), UP)], .27, STEELP); pipe([(c[0], 17.0, zq), (c[0], y+.9, zq)], .33, STEELP, n=18, ends=False); far() or [collar((c[0], q, zq), (0, 1, 0), .33, STEELP, 1.35, .05) for q in (16.95, 15.36)]; motor_on((c[0], 17.06, zq), (0, 1, 0), .22, .50, IRONP); prop(c[0], 16.75, T, zq-.3, .13)
    with spot((c[0], 17.0, zq), 'Y'): tint(.6, STEELP); rev(ZINC, [(-.05, .32), (-.05, .46), (.06, .46), (.06, .45)], 20); cover(.06, .455, '77756f'); near() and bolts(.07, .39, 10, .05)      # a blind flange carries the motor and closes the tube
    # The tube itself, its door and its bin.
    a0, a1, r = 1.95, 5.85, .92 if G == 2 else .97; bright_end = lambda: None
    with spot((a0, y, zq), 'X'):
        L = a1-a0; bright([(0, r*.94), (.06, r), (L-.10, r)], None, 1., 44); cover(0, r*.94, '5f5e5c', None, 0, -1); near() and bolts(-.02, r*.80, 18, .07); bright([(L-.10, r), (L-.10, r+.11), (L, r+.11)], None, .8, 40); cover(L, r+.11, '8a8883')
        if not far(): tint(.72, STEELP); [bright([(q-.04, r), (q-.04, r+.05), (q+.04, r+.05), (q+.04, r)], None, .75, 40) for q in (.40, L*.36, L*.64)]
        tint(.62, FRAME); rev(METAL, [(L+.0, r*.80), (L+.12, r*.80), (L+.16, r*.76)], 32); cover(L+.16, r*.76, '46484a'); bolts(L+.05, r*.93, 16, .08); near() and [(tint(.8, STEELP), bar(ZINC, (s*.20, -.28, L+.24), (s*.20, .28, L+.24), .05), [bar(ZINC, (s*.20, k, L+.15), (s*.20, k, L+.24), .05) for k in (-.25, .25)]) for s in (-1, 1)]
    [towers.saddle(q, y, zq, r, 'X', w=.36) for q in (2.75, 4.75)]; tint(.75, IRONP); block(5.32, 6.02, y-.42, y+.42, T, .62, PAINT); far() or (tint(.6, STEELP), block(5.28, 6.06, y-.46, y+.46, .62, .68, ZINC)); pipe([(5.62, y, .60), (5.62, y, zq-r+.10)], .20, STEELP, ends=False)
    run([(4.3, y, zq+r-.05), (4.3, y, 3.95), (1., y, 3.95), (1., y, 2.45), (1., 5., 2.45), (1., 5., LOW+.28)], .22, bend=.45, ends=(True, True)); relief((3.1, y, zq+r-.03), -math.pi/2)
    x = .62; pipe([(x+.12, 5., LOW+.2), (x+.12, 5., 1.6), (x, 5., 1.6), (x, 5., 2.45), (x, y, 2.45), (x, y, zq), (a0+.03, y, zq)], .07, STEELP, bend=.16, ends=False)
    for q in (6.4, 9.0, 11.6, 13.2): m = frame(.75); [bar(m, (x_, q, T), (x_, q, 2.16), .11) for x_ in (.50, 1.42)]; bar(m, (.42, q, 2.17), (1.50, q, 2.17), .12, .12); far() or [box(m, (x_, q, T+.03), (.28, .28, .06)) for x_ in (.50, 1.42)]
    joints([((1., q, 2.45), (0, 1, 0)) for q in (7.6, 10.4)], .22); run([(A[0]-P['R']-.25, A[1], LOW), (1., A[1], LOW), (1., 17.4, LOW)], .16, bend=.34, ends=(True, False)); port_at('N', 1., .16); valve((1., 12.6, LOW), UP, .18, .32); far() or [prop(1., q, T, LOW-.14, .10) for q in (11.2, 15.2)]; frame(.7); far() or [bar(METAL, (X[0], Y[0], z), (X[0], Y[1], z), .08, .10) for z in (1.5, 3.0)]; steps(1.87, 16.46, T, zt+.4, 'W', .25, at=(1.5, 3.0, zs-.05, zt-.35))
    # The sulfur box: sour gas leaves its sulfur here, the carbon dioxide goes on to the north edge.
    b = loft(4.62, 5.66, 15.62, 17.25, .12, [(T, 0), (3.1, 0), (3.22, .1)], COAT, WHITE, .97, (1.3, .9, .4, .03), seed=6); trim(b, .05, IRONP, COAT, (False, True)); far() or [(tint(.8, WHITE), block(5.66, 5.70, 15.78+.70*k, 16.38+.70*k, .5, 2.7, COAT), tint(.5, STEELP), block(5.70, 5.74, 16.30+.70*k, 16.34+.70*k, 1.4, 1.75, ZINC)) for k in range(2)]
    run([(8.08, 16.45, 5.04), (5.14, 16.45, 5.04), (5.14, 16.45, 3.18)], .12, bend=.26); port_at('N', 5., .17, z=PORT, inner=.5); run([(5., 17.22, PORT), (5., 17.55, PORT)], .17, ends=(False, False)); relief((5.0, 16.0, 3.2), 0.)
def slab(): ground([(A, 3.4, .35), ((3.4, 14.8), 3., .4), ((10., 2.4), 2.4, .4), ((9.8, 15.6), 2.6, .3), ((2.2, 2.6), 2.2, .3)])
# ------------------------------------------------------------------ grade 1: recovered metal in many faded colours, timber and old brick
FADE = ('beb397', '60797f', '748a70', '9b9c95', '9c8d6b', '86949a', '4f7170', 'c9c4b2')       # cream, blue, green, grey, ochre, pale blue, teal, off-white
DUCT = '6c7a80'                                       # the pale blue ducts: darker, for the sun burns a big round pipe out to white
RUSTY = '4f4038'                                      # liquid pipes
RUN = lin('4d2c1b')                                   # rust that has run down
def wood(v=1., e=None):
    """Grey, weathered timber: every board has a shade of its own, some are browner, some silver."""
    q = v*(e or rnd).uniform(.84, 1.16); w = (e or rnd).uniform(-.05, .05); TINT[:] = [min(1., .64*q*(1+w)), min(1., .70*q), min(1., .90*q*(1-w))]
def board(q, along):
    """A sawn piece with eight corners (four below, four above, as for g.hexa); its grain runs `along` it."""
    q = [V(p) for p in q]; u = V(along).normalized(); o = (rnd.random(), rnd.random())
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        n = (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]); s = u.cross(n); s = s.normalized() if s.length > 1e-7 else V((1, 0, 0)) if abs(u.x) < .9 else V((0, 1, 0)); faces(WOOD, [q[i] for i in f], [(0, 1, 2, 3)], False, None, [(q[i].dot(s)*.55+o[0], q[i].dot(u)*.55+o[1]) for i in f])
def beam(a, b, w=.26, h=None, v=.9, e=None):
    wood(v, e); a, b = V(a), V(b); h = h or w; x, y, z = g.frame(a, b); board([a+x*i*w/2+z*j*h/2 if k == 0 else b+x*i*w/2+z*j*h/2 for j in (-1, 1) for k, i in ((0, -1), (0, 1), (1, 1), (1, -1))], b-a)
def plank(x0, x1, y0, y1, z0, z1, along='x', v=1., e=None): wood(v, e); board([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], (1, 0, 0) if along == 'x' else (0, 1, 0) if along == 'y' else UP)
def drip(top, side, out, w, L, base, e, down=V((0, 0, -1))):
    """A narrow run of rust below a bolt or a hoop: strong at its head, thinning to a point."""
    o = V(out)*(.007 if near() else .02); k = e.uniform(.55, .95); bend_ = V(side)*e.uniform(-.3, .3)*w; p = [top+o-side*w/2, top+o+side*w/2, top+o+side*w*.34+bend_+down*L*.45, top+o+bend_*1.6+down*L, top+o-side*w*.30+bend_+down*L*.4]; u, v = CLEAN[0]
    faces(PAINT, p, [(1, 0, 4, 3, 2)] if V(side).cross(down).dot(out) > 0 else [(0, 1, 2, 3, 4)], False, [blend(base, RUN, q) for q in (k, k, k*.75, .15, k*.75)], [(u, 1-v)]*5)
def drips(r, z, n, seed, hue, gap=None, long=(.18, 1.1), wide=(.03, .10)):
    """Runs below a hoop of radius `r` whose lower edge is at `z`; none across the window."""
    if far(): return
    e = random.Random(seed); base = lin(hue, .9)
    for i in range(n if near() else n//2):
        a = math.tau*(i+e.uniform(-.45, .45))/n; L = long[0]+(long[1]-long[0])*e.random()**2; w = e.uniform(*wide)
        if gap and abs((a-gap[0]+math.pi) % math.tau-math.pi) < gap[1]+.1 and z-L < gap[3]+.1 and z > gap[2]: continue
        drip(polar(r, a, z), polar(1, a+math.pi/2), polar(1, a), w, L, base, e)
def weighted(p, turn=0., long=.62):
    """An old safety valve: a lever with an iron weight holds the disc down, and it blows off sideways."""
    with here(*p, turn):
        tint(.6); rev(RUST, [(-.30, .08), (.10, .08), (.10, .15), (.16, .15), (.16, .10), (.34, .10), (.38, .07), (.38, 0)], 14); tint(.55); rev(IRON, [(.36, .025), (.47, .025)], 8); bar(RUST, (-.16, 0, .47), (long, 0, .49), .05, .035); bar(RUST, (-.13, 0, .30), (-.13, 0, .48), .05)
        with spot((long-.12, 0, .48), 'X'): tint(.42); rev(IRON, [(-.07, 0), (-.07, .11), (.07, .11), (.07, 0)], 14)
    far() or pipe([V(p)+UP*.25, V(p)+UP*.25+polar(.34, turn+math.pi/2)], .05, RUSTY, ends=False)
def riveted(r, z0, z1, hue, seed, runs=(), gap=None, odd=.09, P_=10):
    """One course of boiler plates bent to a round. Every plate has its own shade and its own chips, a few came from something else; rust runs down from the hoops."""
    e = random.Random(seed); off = e.uniform(0, .6); nx, ny = (7, 5) if near() else (3, 2) if not far() else (2, 1); step = math.tau/P_; parts = [(z0, z1, False)]
    if gap and z0 < gap[3] and z1 > gap[2]: q = [z0, *(z for z in gap[2:] if z0 < z < z1), z1]; parts = [(a, b, gap[2] <= (a+b)/2 <= gap[3]) for a, b in zip(q, q[1:])]
    for i in range(P_):
        base = lin(e.choice(FADE) if e.random() < odd else hue, e.uniform(.72, 1.06)); whole = e.random() < .25; u, w = e.choice(CLEAN) if whole else (e.random(), e.random()); fine = .016 if whole else .42; a0 = off+step*i
        for lo, hi, cut in parts:
            arcs = [(a0, a0+step)]
            if cut: L = math.tau-2*gap[1]; s = (a0-gap[0]-gap[1]) % math.tau; arcs = [(gap[0]+gap[1]+max(p, 0), gap[0]+gap[1]+min(q, L)) for p, q in ((s, s+step), (s-math.tau, s+step-math.tau)) if min(q, L)-max(p, 0) > .02]
            for b0, b1 in arcs:
                pts, cols, uvs = [], [], []; m = max(1, round(ny*(hi-lo)/(z1-z0)))
                for k in range(m+1):
                    for q in range(nx+1): a, z = b0+(b1-b0)*q/nx, lo+(hi-lo)*k/m; rim = q in (0, nx) or (k == 0 and lo == z0) or (k == m and hi == z1); pts.append(polar(r, a, z)); cols.append(towers.weather(blend(base, STAIN, e.uniform(.18, .5) if rim and not far() else e.uniform(.0, .10)), a, z, r, runs)); uvs.append(((a-a0)*r*fine+u, 1-w+(z-z0)*fine))
                faces(PAINT, pts, [(k*(nx+1)+q, k*(nx+1)+q+1, (k+1)*(nx+1)+q+1, (k+1)*(nx+1)+q) for k in range(m) for q in range(nx)], True, cols, uvs)
        if near() and not (gap and abs((a0-gap[0]+math.pi) % math.tau-math.pi) < gap[1]+.12):
            tint(.55, hue); bar(PAINT, polar(r+.004, a0, z0), polar(r+.004, a0, z1), .07, .025); tint(.5); [box(RUST, polar(r+.018, a0, z0+(z1-z0)*(k+.5)/4), (.035, .04, .04), a0) for k in range(4)]
            [drip(polar(r+.004, a0+t*.05/r, z0+(z1-z0)*(k+.5)/4), polar(1, a0+math.pi/2), polar(1, a0), e.uniform(.02, .045), min(e.uniform(.12, .5), (z1-z0)*(k+.4)/4), base, e) for k in range(4) for t in (-1, 1) if e.random() < .4]
def gores(r, z0, rise, neck, hue, seed, k=10):
    """An old round lid: `k` sheets hammered to a dome, chipped and stained upwards from the rim, with a riveted strap over each joint. Returns the height of its neck."""
    e = random.Random(seed); H, M = (4, 8) if near() else (2, 5) if not far() else (1, 3); end = math.acos(neck/r); prof = [(z0+rise*math.sin(end*t/M), r*math.cos(end*t/M)) for t in range(M+1)]; way = [0.]
    for (za, a), (zb, b) in zip(prof, prof[1:]): way.append(way[-1]+math.hypot(zb-za, b-a))
    for q in range(k):
        base = lin(hue, e.uniform(.74, 1.04)); u, w = e.random(), e.random(); a0 = math.tau*q/k; pts, cols, uvs = [], [], []
        for (z, s), d in zip(prof, way):
            for i in range(H+1): a = a0+math.tau*i/H/k; pts.append(polar(s, a, z)); cols.append(blend(base, STAIN, 0 if far() else min(.75, max(0, 1-d/.30)*e.uniform(.35, .95)+(.25 if i in (0, H) else .06)*e.random()))); uvs.append((u+(a-a0)*s*.42, 1-w+d*.42))
        faces(PAINT, pts, [(j*(H+1)+i, j*(H+1)+i+1, (j+1)*(H+1)+i+1, (j+1)*(H+1)+i) for j in range(M) for i in range(H)], True, cols, uvs)
        if far(): continue
        o = V((-math.sin(a0), math.cos(a0), 0))*.045; up = [polar(s+.012, a0, z+.012) for z, s in prof]; c = [blend(base, RUN, max(.12, min(.8, 1-d/.45))) for d in way]; u, v = CLEAN[q % 3]
        faces(PAINT, [p+o*i for p in up for i in (-1, 1)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(M)], True, [x for x in c for _ in (0, 1)], [(u+i*.002, 1-v+d*.016) for d in way for i in (-1, 1)]); tint(.5); near() and [box(RUST, up[j].lerp(up[j+1], .5), (.035, .035, .03), a0) for j in range(M)]
    return prof[-1][0]
def runs_(r, tops, seed, n):
    """Soft stains under the hoops, as narrow as a hand: (angle, half width in metres, top, length, strength) for process_tower_builder.weather."""
    e = random.Random(seed); return [(e.uniform(0, math.tau), e.uniform(.10, .30), e.choice(tops), e.uniform(.5, 2.2), e.uniform(.35, .85)) for _ in range(n)]
def band(r, z, h=.15, out=.055, gap=None, n=48):
    """An iron hoop with bolts; it stops at the window's frame."""
    tint(.62); ribbon(r, z, h/2, out, RUST, gap, n)
    if near(): [box(RUST, polar(r+out+.005, a, z), (.05, .06, .06), a) for a in (math.tau*i/round(r*13) for i in range(round(r*13))) if not (gap and gap[2]-.2 < z < gap[3]+.2 and abs((a-gap[0]+math.pi) % math.tau-math.pi) < gap[1]+.05)]
def plated(o, a, b, n, m, hues, seed):
    """A flat wall of n x m old plates; it looks towards a x b. Chips in the paint, runs of rust below its upper edge."""
    e = random.Random(seed); o, a, b = V(o), V(a), V(b); c = a.cross(b).normalized(); k = 4 if near() else 2 if not far() else 1
    for i in range(n):
        for j in range(m):
            base = lin(e.choice(hues), e.uniform(.74, 1.06)); whole = e.random() < .25; u, w = e.choice(CLEAN) if whole else (e.random(), e.random()); fine = .016 if whole else .42; pts, cols, uvs = [], [], []; stain_ = e.uniform(.15, .5)
            for q in range(k+1):
                for p in range(k+1): s, t = p/k, q/k; pts.append(o+a*((i+s)/n)+b*((j+t)/m)); rim = p in (0, k) or q in (0, k); cols.append(blend(base, STAIN, 0. if far() else stain_*(1. if rim else .15)*e.uniform(.3, 1.))); uvs.append((u+s*a.length/n*fine, 1-w+t*b.length/m*fine))
            faces(PAINT, pts, [(q*(k+1)+p, q*(k+1)+p+1, (q+1)*(k+1)+p+1, (q+1)*(k+1)+p) for q in range(k) for p in range(k)], False, cols, uvs)
            if not far():
                x = a.normalized(); [drip(o+a*((i+e.uniform(.06, .94))/n)+b*((j+1)/m)-UP*.02, x, c, e.uniform(.025, .08), min(b.length/m*.9, .12+.8*e.random()**2), base, e) for _ in range(round(a.length/n*(4 if near() else 2)))]
    if far(): return
    tint(.58); [bar(RUST, o+a*(i/n)+c*.01, o+a*(i/n)+b+c*.01, .07, .035) for i in range(n+1)]; [bar(RUST, o+b*(j/m)+c*.01, o+a+b*(j/m)+c*.01, .07, .035) for j in range(m+1)]
def chest(x0, x1, y0, y1, z0, z1, hues, seed, n=(3, 2), m=1):
    for i, (o, a, k) in enumerate((((x0, y0, z0), (x1-x0, 0, 0), n[0]), ((x1, y0, z0), (0, y1-y0, 0), n[1]), ((x1, y1, z0), (x0-x1, 0, 0), n[0]), ((x0, y1, z0), (0, y0-y1, 0), n[1]))): plated(o, a, (0, 0, z1-z0), k, m, hues, seed+i)
    tint(.6); block(x0, x1, y0, y1, z1-.02, z1, RUST)
def cone_lid(c, r, z, rise, seed, neck=.16):
    """A low cone of boards with an iron cap. Returns the height of its middle."""
    e = random.Random(seed); k = 40 if near() else 20 if not far() else 12
    with here(*c):
        for i in range(k): a0, a1 = math.tau*(i+.02)/k, math.tau*(i+.98)/k; q_ = r+e.uniform(-.02, .02); wood(e.uniform(.78, 1.30), e); board([polar(q, a, h+up) for up in (0, .05) for q, a, h in ((q_, a0, z), (q_, a1, z), (neck, a1, z+rise), (neck, a0, z+rise))], polar(1, (a0+a1)/2)-UP*(rise/(r-neck)))
        tint(.6); rev(RUST, [(z+rise-.02, neck+.10), (z+rise+.07, neck+.10), (z+rise+.09, 0)], 14); tint(.1); rev(BLACK, [(z+.01, r-.1), (z+.01, 0)], k)
        if near(): tint(.55); [bar(RUST, polar(r*.62, math.tau*i/k, z+rise*(1-(r*.62-neck)/(r-neck))+.055), polar(r*.62, math.tau*(i+1)/k, z+rise*(1-(r*.62-neck)/(r-neck))+.055), .05, .015) for i in range(k)]
    return z+rise
def vat(c, r, z0, z1, hoops):
    """A wine vat of weathered staves."""
    e = random.Random(12); n = 44 if near() else 22 if not far() else 14; m = 3 if near() else 1
    with here(*c):
        for i in range(n):
            a0, a1 = math.tau*(i+.02)/n, math.tau*(i+.98)/n; v = e.uniform(.62, 1.14); w = e.uniform(-.05, .05); q = (.64*(1+w), .70, .90*(1-w)); zs = [z0+(z1-z0)*j/m for j in range(m+1)]
            faces(WOOD, [polar(r, a, z) for z in zs for a in (a0, a1)], [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(m)], False, [[k*v*(.66+.34*min(1, (z-z0)/.9)) for k in q] for z in zs for _ in (0, 1)], [(b*.16+i*.37, z*.55+i*.21) for z in zs for b in (0, 1)])
        tint(.1); rev(BLACK, [(z0, 0), (z0, r-.02), (z1, r-.02)], n)
        for i in range(hoops): z = z0+.18+(z1-z0-.36)*i/(hoops-1); tint(e.uniform(.55, .8)); hoop(z, r, .10, .03, RUST, 40); near() and [tint(.62), box(RUST, polar(r+.05, -1.2+i*.5, z), (.08, .22, .15), -1.2+i*.5)]
def timber_walk(c, r0, r1, z, gate, arms, shell):
    """A round walkway of boards on beams that run from the tower to the posts, with a rail of saplings."""
    e = random.Random(round(z*10)); n = 48 if near() else 26 if not far() else 16
    with here(*c):
        for i in range(n): a, b = math.tau*(i+.03)/n, math.tau*(i+.97)/n; wood(e.uniform(.72, 1.22), e); o = r1+e.uniform(-.05, .03); board([polar(r, t, q) for q in (z-.07, z+e.uniform(-.006, .006)) for r, t in ((r0, a), (o, a), (o, b), (r0, b))], polar(1, (a+b)/2))
        k = 24 if near() else 16 if not far() else 10; A_ = [math.tau*i/k for i in range(k+1)]; [beam(polar(shell-.03, a, z-.18), polar(r1+.12, a, z-.18), .15, .20, .85) for a in arms]; saplings(r1, z, gate)
def saplings(r1, z, gate):
        """The ring beam under a round deck and its rail of saplings; the middle of the circle is the local origin."""
        k = 24 if near() else 16 if not far() else 10; A_ = [math.tau*i/k for i in range(k+1)]; [beam(polar(r1-.10, a, z-.17), polar(r1-.10, b, z-.17), .10, .20, .8) for a, b in zip(A_, A_[1:])]; gap = .36/r1; e1 = r1-.08; q0, q1 = gate+gap, gate+math.tau-gap; B = [q0+(q1-q0)*i/k for i in range(k+1)]
        for h in ((1.08, .58) if not far() else (1.08,)): [beam(polar(e1, a, z+h+.02*math.sin(5*a)), polar(e1, b, z+h+.02*math.sin(5*b)), .075 if near() else .09, None, .9) for a, b in zip(B, B[1:])]
        p = 15 if not far() else 8; [beam(polar(e1, q0+(q1-q0)*i/(p-1), z), polar(e1, q0+(q1-q0)*i/(p-1), z+1.14), .085, None, .85) for i in range(p)]
def wood_ladder(x, y, z0, z1, out, hold=()):
    """`hold` lists the heights of its iron stays and how far each reaches back."""
    u = V((*EDGES[out], 0)); s = V((-u.y, u.x, 0))*.26; p = V((x, y, 0)); [beam(p+q*s+UP*z0, p+q*s+UP*z1, .08, .10, .95) for q in (-1, 1)]; far() or [beam(p-s+UP*z, p+s+UP*z, .05, None, 1.0) for z in (z0+.3*(i+1) for i in range(int((z1-z0-.15)/.3)))]
    if not far(): tint(.55); [bar(RUST, p+q*s+UP*z, p+q*s-u*back+UP*z, .05) for z, back in hold for q in (-1, 1)]
def engine_belt(a, ra, b, rb, y, w):
    """A flat belt round two pulleys, drawn just clear of them."""
    d = math.hypot(b[0]-a[0], b[1]-a[1]); f = math.atan2(b[1]-a[1], b[0]-a[0]); q = math.acos((ra-rb)/d); k = 10 if near() else 5; L = [(a, ra, f+q+(math.tau-2*q)*i/k) for i in range(k+1)]+[(b, rb, f-q+2*q*i/k) for i in range(k+1)]; P_ = [V((c[0]+r*math.cos(t), y, c[1]+r*math.sin(t))) for c, r, t in L]; tint(.75, '3b332c'); [bar(PAINT, p, r, w, .025) if abs((r-p).x) < 1e-6 else hexbar(p, r, y, w) for p, r in zip(P_, P_[1:]+P_[:1])]
def hexbar(p, q, y, w):
    n = V((-(q-p).z, 0, (q-p).x)).normalized()*.0125; s = V((0, w/2, 0)); g.hexa(PAINT, [v+t for t in (-n, n) for v in (p-s, q-s, q+s, p+s)])
P1 = (-76, -12, 45, 90, 135, 203, 243)
HEAD, DECK = 9.42, 9.93                               # tops of the posts, and of the platform that carries the vat
def tower1():
    r = 1.8; lo, hi, w, n = P['glass']; f = .16; gap = (AW, math.asin((w/2+f*.6)/r), lo-f*.6, hi+f*.6); Z = (1.10, 2.85, 4.55, 6.15, 7.70, 9.35)
    with here(*A):
        round_bricks(2.15, 2.12, T, .98, 3, ()); round_bricks(2.12, 1.86, .98, 1.12, 4, ()); [band(2.14, z, .10, .04) for z in (.42, .82)]; runs = runs_(r, Z[1:], 6, 90)
        for i, (a, b) in enumerate(zip(Z, Z[1:])): riveted(r, a, b, FADE[(4, 1, 2, 7, 5)[i]], 11+i, runs, gap)
        for z in Z[:-1]: band(r, z, .16, .07, gap)
        band(r, 9.28, .16, .07); tint(.55); rev(RUST, [(9.36, r+.02), (9.36, 0)], 40); [band(r, (a+b)/2, .08, .03, gap) for a, b in list(zip(Z, Z[1:]))[:1]]; [drips(r+.004, z-.08, 30, 90+i, FADE[(4, 4, 1, 2, 7, 5)[i]], gap) for i, z in enumerate(Z) if i]
    if not far(): e = random.Random(8); [gas.patch(A, r, a, z, e.uniform(.55, .85), e.uniform(.6, 1.0), FADE[k]) for a, z, k in ((-1.75, 1.45, 5), (-.10, 3.55, 4), (.42, 5.1, 1), (-1.62, 5.0, 0), (-1.65, 8.2, 6), (.15, 8.3, 2), (2.4, 3.3, 5), (1.9, 6.6, 1), (2.9, 5.0, 4), (2.2, 8.1, 5), (-2.6, 6.5, 6), (3.3, 8.2, 0))]
    window(A, r, lo, hi, w, n, None, True); arms = [math.radians(q) for q in P1]; gate = math.atan2(10.575-A[1], 7.42-A[0])
    timber_walk(A, r+.09, 3.10, 3.4, gate, arms, r); top = [at_c(A, 3.24, a, HEAD) for a in arms]; e = random.Random(4)
    for i, a in enumerate(arms):
        p = at_c(A, 3.24, a, 0); tint(.7); far() or block(p.x-.20, p.x+.20, p.y-.20, p.y+.20, T, .32, CON); beam(p+UP*.2, p+UP*HEAD, .20, None, .80+.09*(i % 3)); near() and [(tint(.5), box(RUST, p+UP*z, (.25, .25, .10))) for z in (.45, 3.22, HEAD-.16)]
    tint(.7); hatch(at_c(A, r-.02, math.radians(165), 2.0), polar(1, math.radians(165)), .42); wood_ladder(7.42, 10.575, T, DECK+1.1, 'E', ((1.75, 1.72), (3.25, .30), (6.55, 1.80), (DECK-.16, .30)))
    # The posts carry a ring of head beams, those three iron beams, those the boards; so the vat's weight goes past the tower into the ground.
    ring_ = [(p, q, (q-p).normalized()) for p, q in zip(top, top[1:]+top[:1])]; [beam(p-u*.10+UP*.11, q+u*.10+UP*.11, .20, .22, .85) for p, q, u in ring_]
    def reach(x, north):       # where the line at x meets the ring of head beams
        return next(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x) for p, q, _ in ring_ if min(p.x, q.x) <= x <= max(p.x, q.x) and abs(q.x-p.x) > 1e-6 and ((p.y+q.y)/2 > A[1]) == north)
    tint(.6); [block(A[0]+o-.10, A[0]+o+.10, reach(A[0]+o, False)-.14, reach(A[0]+o, True)+.14, HEAD+.22, DECK-.07, RUST) for o in (-.95, 0, .95)]; n = 26 if near() else 14 if not far() else 7; R_ = 3.10
    for i in range(n):       # boards across the beams, sawn off to a true round
        y0, y1 = -R_+2*R_*(i+.03)/n, -R_+2*R_*(i+.97)/n; a, b = (math.sqrt(max(.02, R_*R_-y*y)) for y in (y0, y1)); wood(e.uniform(.72, 1.22), e); up = e.uniform(-.006, .006); board([(A[0]+x, A[1]+y, DECK+z) for z in (-.07, up) for x, y in ((-a, y0), (a, y0), (b, y1), (-b, y1))], (1, 0, 0))
    with here(*A): saplings(R_, DECK, gate)
    [beam((A[0]-q, A[1]+o, DECK+.05), (A[0]+q, A[1]+o, DECK+.05), .16, .10, .8) for o, q in ((-1.3, 1.45), (0, 1.95), (1.3, 1.45))]; vat(A, 2.02, DECK+.10, 12.24, 5); cone_lid(A, 2.14, 12.24, .62, 3)
    x = A[0]+.48; run([(x, A[1], 9.34), (x, A[1], DECK+.12)], .10, RUSTY, ends=(False, False)); valve((x, A[1], 9.66), (0, -1, 0), .15, .20); far() or [(tint(.55), rev_at(x, A[1], [(z, .10), (z, .17), (z+.05, .17), (z+.05, .10)])) for z in (9.36, DECK+.03)]      # what the vat gives to the rain
def rev_at(x, y, prof, m=None):
    with here(x, y): rev(m or RUST, prof, 14 if m is None else 24)
def blower1():
    """A lorry's fan in a casing of old sheet, turned by the lorry's engine with a belt."""
    z, r, y0, y1 = 1.55, 1.34, 2.3, 3.75; L = y1-y0; [brickwork(BX-1.0, BX+1.0, y-.24, y+.24, T, .46, 40+i) for i, y in enumerate((2.55, 3.5))]; [beam((BX+s*.62, 2.15, .52), (BX+s*.62, 3.9, .52), .22, .16) for s in (-1, 1)]
    with spot((BX, y1, z), '-Y'):
        with placed(Matrix.Rotation(-math.pi/2, 4, 'Z')): riveted(r, 0, L, FADE[1], 5, [(.6, .22, L, 1.2, .5), (2.2, .18, L, 1.4, .6), (-1.2, .25, .9, .8, .5)], None, .2, 7)
        tint(.62); rev(RUST, [(-.05, .3), (-.05, r)], 36); [rev(RUST, [(a-.05, r-.02), (a-.05, r+.09), (a+.05, r+.09), (a+.05, r-.02)], 40) for a in (0, L)]; near() and [bolts(a+.06, r+.045, 26, .055) for a in (0, L)]
        tint(.72, '6a5a4c'); rev(PAINT, [(L+.02, r), (L+.05, r*.97), (L+.07, .62), (L+.16, .52), (L+.16, .24), (L+.30, .20), (L+.30, .10)], 36); near() and bolts(L+.18, .40, 10, .06); far() or [bar(RUST, polar(.62, a, L+.07), polar(r*.94, a, L+.07), .07, .06) for a in (math.tau*(i+.5)/8 for i in range(8))]
    h = FADE[1]; ref.edge(0., 5., -1, .30, h); run([(.70, 5., LOW), (BX, 5., LOW), (BX, 5., z), (BX, 3.80, z)], .30, h, bend=.5, ends=(False, True)); joints([((1.22, 5., LOW), (1, 0, 0))], .30)
    zo = z+.62; pipe([(BX+.78, 3.02, zo), (A[0], 3.02, zo), (A[0], A[1]-1.75, zo)], .40, DUCT, bend=.85, n=20, ends=False); joints([((A[0], q, zo), (0, 1, 0)) for q in (4.3, 6.1, A[1]-1.98)], .40); beam((A[0]-.5, 5.2, T), (A[0]-.5, 5.2, zo-.42), .15); beam((A[0]+.5, 5.2, T), (A[0]+.5, 5.2, zo-.42), .15); beam((A[0]-.7, 5.2, zo-.47), (A[0]+.7, 5.2, zo-.47), .16, .14)
    # The engine on its timbers.
    [beam((x, .45, .27), (x, 1.62, .27), .26, .24) for x in (4.0, 4.7)]; [beam((3.72, y, .455), (4.98, y, .455), .22, .16) for y in (.68, 1.35)]; x0, x1 = 3.96, 4.74; grime = '5b584c'; tint(.62, '4a4b45'); block(x0, x1, .52, 1.54, .52, 1.02, PAINT); tint(.75, grime); block(x0+.08, x1-.08, .56, 1.50, 1.02, 1.42, PAINT); tint(.55, '4a4b45'); block(x0+.03, x1-.03, .53, 1.53, 1.42, 1.50, PAINT); tint(.62, '5f6f66'); block(x0+.22, x1-.22, .62, 1.44, 1.50, 1.66, PAINT)
    if far(): return
    [(tint(.45), box(IRON, (x1-.02, y, 1.30), (.18, .13, .16))) for y in (.68, .92, 1.16, 1.38)]; pipe([(x1+.12, 1.4, 1.30), (x1+.12, .72, 1.30), (x1+.12, .72, 2.75)], .06, RUSTY, bend=.16, ends=False); tint(.7, FADE[4]); block(x0-.16, x0, .72, 1.3, .72, 1.02, PAINT)
    e = random.Random(6); [(tint(e.uniform(.45, .85), grime), block(x0+.02, x1-.02, .60+.115*k, .625+.115*k, 1.06, 1.38, PAINT)) for k in range(8)]      # cooling ribs round the cylinders
    for k in range(4 if near() else 0): y = .70+.21*k; tint(.6, 'b9b2a0'); tube(PAINT, [(x0+.13, y, 1.48), (x0+.13, y, 1.60)], .022, 6)      # spark plugs
    near() and [(tint(.5), box(RUST, (x, y, 1.67), (.05, .05, .04))) for x in (x0+.27, x1-.27) for y in (.70, 1.03, 1.36)]; [drip(V((x0+.08+(x1-x0-.16)*q, .525, 1.02)), V((1, 0, 0)), V((0, -1, 0)), .05, .3*q+.12, lin('4a4b45', .6), e) for q in (.15, .5, .8)]
    with spot((4.35, .52, 1.02), '-Y'): tint(.55); rev(IRON, [(0, .30), (.05, .30), (.07, .24), (.12, .10), (.12, 0)], 18); near() and bolts(.07, .24, 8, .04)
    with spot((4.35, 1.54, 1.25), 'Y'): tint(.6, '4a5250'); rev(PAINT, [(0, .17), (.03, .15), (.05, .08), (.05, 0)], 14)
    engine_belt((BX, z), .745, (4.35, 1.25), .325, 1.71, .13)
def pulley(r, spokes, hue, back):
    """A cast belt wheel, its shaft reaching `back` towards the machine behind it. Local z looks south; origin at its middle."""
    def draw():
        tint(.8, hue); rev(PAINT, [(-.10, r-.07), (-.10, r-.015), (0, r), (.10, r-.015), (.10, r-.07), (0, r-.09), (-.10, r-.07)], 32); rev(PAINT, [(-.12, 0), (-.12, r*.24), (.12, r*.24), (.12, 0)], 14); tint(.55); rev(IRON, [(-back, .07), (.18, .07), (.18, 0)], 10)
        for i in range(spokes): a = math.tau*i/spokes; tint(.72, hue); bar(PAINT, polar(r*.2, a), polar(r-.05, a), .09, .05)
        tint(1., 'cfc6a8'); far() or box(PAINT, polar(r*.62, .0, .035), (r*.45, .06, .02))
    return draw
def tank1():
    c = TANK; r = 1.62; Z = (T, 1.58, 2.92); runs = runs_(r, (1.55, 2.80, 2.80), 9, 34)
    with here(*c): riveted(r, *Z[:2], FADE[2], 21, runs, None, .10, 8); riveted(r, *Z[1:], FADE[7], 22, runs, None, .12, 8); [band(r, z, .13, .05) for z in (.26, 1.58, 2.82)]; drips(r+.004, 1.51, 26, 61, FADE[2]); drips(r+.004, 2.75, 30, 62, FADE[7])
    [gas.patch(c, r, *q) for q in ((-1.05, .62, .7, .72, FADE[4]), (-.35, 1.9, .62, .7, FADE[1]), (-2.3, 1.85, .75, .75, FADE[5]), (.6, .7, .7, .6, FADE[6]))]; cone_lid(c, r+.13, 2.92, .46, 7); q = .15; h = RUSTY
    port_at('S', c[0], q, h); run([(c[0], .6, LOW), (c[0], c[1]-r+.05, LOW)], q, h, ends=(False, True)); valve((c[0], .78, LOW), UP, .2, .34)
    run([(c[0]+r-.05, 3., LOW), (10.25, 3., LOW)], q, h, ends=(True, False)); hand_pump(10.4, 3., T, .35); run([(10.55, 3., LOW), (11.4, 3., LOW)], q, h, ends=(False, False)); port_at('E', 3., q, h); valve((9.62, 3., LOW), UP, .18, .30)
    k = .8; x = 10.38; feed_pump(x, 1.5, k, '55656c', z=LOW-.98*k); [beam((x-1.2, 1.5+s*.30, .21), (x+1.15, 1.5+s*.30, .21), .18, .12) for s in (-1, 1)]; px = x-.95*k; zc = 3.2; run([(9.05, 3., LOW), (9.05, 1.5, LOW), (px-.36, 1.5, LOW)], .13, h, bend=.30, ends=(True, False)); run([(px, 1.5, 1.55*k+LOW-.98*k-.03), (px, 1.5, zc+.05)], .13, h)
    run([(5.95, 9.4, LOW), (7., 9.4, LOW), (7., c[1]+r-.05, LOW)], .14, h, bend=.35); valve((7., 6.6, LOW), UP, .2, .32); tint(.72); far() or [block(6.85, 7.15, y-.12, y+.12, T, LOW-.14, CON) for y in (5.4, 8.2)]
    # Three lorry radiators, each with two fans, on a timber stand.
    X, Y = (9.03, 11.57), (.72, 4.08); [beam((x, y, T), (x, y, zc-.2), .22) for x in X for y in Y]; [beam((x, Y[0]-.2, zc-.11), (x, Y[1]+.2, zc-.11), .20, .22) for x in X]; [beam((X[0]-.15, y, zc-.30), (X[1]+.15, y, zc-.30), .16, .20) for y in Y]; far() or [beam((x, Y[i], zc-1.5), (x, Y[i]+s*1.15, zc-.25), .11) for x in X for i, s in ((0, 1), (1, -1))]
    for i in range(3):
        y0, y1 = .62+1.21*i, .62+1.21*i+1.10; v = (FADE[4], '45494a', FADE[6])[i]; plated((9.0, y0, zc), (2.6, 0, 0), (0, 0, .42), 1, 1, (v,), 60+i); plated((11.6, y0, zc), (0, 1.1, 0), (0, 0, .42), 1, 1, (v,), 63+i); plated((11.6, y1, zc), (-2.6, 0, 0), (0, 0, .42), 1, 1, (v,), 66+i); plated((9.0, y1, zc), (0, -1.1, 0), (0, 0, .42), 1, 1, (v,), 69+i); tint(.55, v); block(9.03, 11.57, y0+.03, y1-.03, zc+.02, zc+.36, PAINT)
        tint(.5, '33383a'); block(9.10, 11.5, y0+.09, y1-.09, zc+.36, zc+.43, PAINT); near() and [(tint(.75, '6d7374'), box(PAINT, (9.16+.12*k, (y0+y1)/2, zc+.435), (.02, .92, .015))) for k in range(20)]
        for x in (9.70, 10.90):
            with here(x, (y0+y1)/2, zc+.42):
                tint(.62); rev(RUST, [(0, .50), (.24, .50), (.24, .44), (0, .44)], 20); tint(.55); rev(RUST, [(.02, .10), (.20, .10), (.20, 0)], 10); [g.hexa(PAINT, [polar(1, a)*q+polar(1, a+math.pi/2)*w+UP*(.12+w*.5+d) for d in (0, .02) for q, w in ((.08, -.05), (.42, -.10), (.42, .10), (.08, .05))]) for a in (math.tau*k/5+i for k in range(5)) if tint(.85, ('6b655a', '7d7566', '5b686d')[i]) is None]; near() and bar(RUST, (-.5, 0, .22), (.5, 0, .22), .05, .03)
    if not far(): [pipe([(9.35, y, zc+.25), (8.86, y, zc+.25), (8.86, y+.34, zc+.25), (9.35, y+.34, zc+.25)], .06, RUSTY, bend=.1, ends=False) for y in (1.55, 2.76)]
    z, X = zc+.20, 8.42; run([(9.4, 4.12, z), (9.4, 5.55, z), (X, 5.55, z), (X, 11.2, z), (X, 11.2, 13.30), (4.7, 11.2, 13.30), (4.7, 11.2, 12.33)], .14, h, bend=.38, ends=(True, True), every=3.); [beam((X, y, T), (X, y, z-.13), .14) for y in (6.6, 9.2, 11.2)]; tint(.6); [bar(RUST, (6.7, 11.2, q), (X-.05, 11.2, q), .08) for q in (4.3, 9.1)]; far() or [box(RUST, (X, 11.2, q), (.34, .34, .10)) for q in (4.3, 9.1)]; far() or bar(RUST, (6.76, 11.2, 3.35), (6.76, 11.2, 4.35), .08)
def drum1():
    """The gas leaves under the vat, drops its last water in an old boiler, passes a box of iron rust on wood shavings, and leaves at the east edge."""
    z = 8.35; run([(A[0]+1.75, A[1], z), (D[0], A[1], z), (*D, 5.02)], .36, DUCT, bend=.75); joints([((8.5, A[1], z), (1, 0, 0))], .36); r = 1.08; runs = runs_(r, (2.7, 4.45, 4.45), 4, 30); run([(D[0]-r+.05, D[1], LOW), (7.75, D[1], LOW), (7.75, 8.98, LOW), (7.13, 8.98, LOW)], .055, RUSTY, bend=.12, ends=(False, False))      # the water it caught joins the tower's
    with here(*D):
        round_bricks(1.24, 1.22, T, .58, 6, ()); band(1.23, .5, .10, .04); riveted(r, .58, 2.78, FADE[1], 31, runs, None, .12, 7); riveted(r, 2.78, 4.60, FADE[0], 32, runs, None, .10, 7); [band(r, q, .15, .07) for q in (.70, 2.78, 4.52)]; drips(r+.004, 2.70, 22, 71, FADE[1]); drips(r+.004, 4.44, 24, 72, FADE[0]); gores(r, 4.60, .50, .34, DUCT, 4); band(r-.02, 4.63, .07, .05)
    [gas.patch(D, r, *q) for q in ((-1.0, 1.1, .7, .9, FADE[2]), (.3, 3.1, .7, .8, FADE[4]), (2.6, 1.4, .8, .8, FADE[6]))]; weighted(tuple(at_c(D, .82, math.radians(-52), 4.93)), math.radians(-52)-math.pi/2)
    x0, x1, y0, y1 = 8.75, 11.75, 6.05, 7.85; run([(D[0], D[1]-r+.05, 1.35), (D[0], y1-.05, 1.35)], .26, DUCT); [brickwork(x-.26, x+.26, y0+.08, y1-.08, T, .40, 50+i) for i, x in enumerate((9.3, 11.2))]
    [brickwork(x-.16, x+.16, y-.14, y+.14, .40, 2.24, 53+i+2*j, holes='T') for i, x in enumerate((x0+.14, x1-.14)) for j, y in enumerate((y0+.12, y1-.12))]; chest(x0+.05, x1-.05, y0+.03, y1-.03, .40, 2.24, (FADE[4], FADE[0], FADE[4], FADE[2]), 70); tint(.6); block(x0-.08, x1+.08, y0-.08, y1+.08, 2.24, 2.35, RUST); near() and [box(RUST, (x, y, 2.37), (.07, .07, .06)) for x in (x0+.05+.58*i for i in range(6)) for y in (y0-.02, y1+.02)]
    q = lin(FADE[1]); X, Y = (x0+.06, (x0+x1)/2, x1-.06), (y0+.06, y1-.06); e = random.Random(5); [(tint(e.uniform(.88, 1.02), FADE[1] if i else DUCT), block(X[i]+.01, X[i+1]-.01, *Y, 2.35, 2.49, PAINT)) for i in (0, 1)]; far() or [(tint(.55), bar(RUST, (x, 6.6, 2.58), (x, 7.3, 2.58), .06), [bar(RUST, (x, y, 2.48), (x, y, 2.58), .05) for y in (6.6, 7.3)]) for x in (9.5, 11.0)]
    run([(D[0], y0+.10, LOW), (D[0], 5., LOW), (11.3, 5., LOW)], .23, DUCT, bend=.3, ends=(True, False)); ref.edge(12., 5., 1, .23, DUCT); far() or foot(10.95, 5., LOW-.24, .34)
def retort1():
    """Coal is baked in two iron barrels set in old brick; a closed fire under them, its smoke goes up a flue of riveted pipe. The coal lies beside it."""
    x0, x1, y0, y1 = 2.0, 5.9, 13.3, 17.3; soot = [((x1, 14.3, 1.7), 1.2, .55), ((x1, 16.3, 1.7), 1.2, .55), ((2.7, 16.4, 3.), 1.3, .5)]; brickwork(x0, x1, y0, y1, T, 2.78, 3, soot); brickwork(x0-.10, x1+.10, y0-.10, y1+.10, 2.78, 2.97, 4, soot, 0.); tint(.6)
    for z in (.85, 2.10): far() or [block(*q, z, z+.12, RUST) for q in ((x0-.04, x1+.04, y0-.04, y0+.02), (x0-.04, x1+.04, y1-.02, y1+.04), (x0-.04, x0+.02, y0-.04, y1+.04), (x1-.02, x1+.04, y0-.04, y1+.04))]
    if not far():       # iron stays, tied through the brick
        tint(.58); S_ = [(x, y0-.08) for x in (2.45, 3.95, 5.45)]+[(x, y1+.08) for x in (2.45, 3.95, 5.45)]+[(x0-.08, y) for y in (13.9, 15.3, 16.7)]+[(x1+.08, 15.3)]
        for x, y in S_: bar(RUST, (x, y, T), (x, y, 3.05), .13, .11); near() and [box(IRON, (x, y, z), (.20, .20, .09)) for z in (.42, 1.62, 2.88)]
        tint(.6); [bar(RUST, (x, y0-.08, 3.06), (x, y1+.08, 3.06), .06) for x in (3.95, 5.45)]; bar(RUST, (x0-.08, 15.3, 3.10), (x1+.08, 15.3, 3.10), .06)
    for y in (14.3, 16.3):
        with spot((x1-.05, y, 1.62), 'X'):
            tint(.7, '5d5a57'); rev(PAINT, [(0, .60), (.30, .60), (.30, .72), (.40, .72), (.40, .58), (.48, .55)], 28); cover(.48, .55, '4b4845'); near() and bolts(.41, .65, 12, .07); tint(.5); far() or [bar(RUST, (0, -.66, .51), (0, .66, .51), .10, .07), box(RUST, (0, 0, .57), (.14, .14, .10))]
        tint(.55, '4a4744'); block(x1-.02, x1+.07, y-.34, y+.34, .32, .76, PAINT); far() or (tint(.5), bar(RUST, (x1+.10, y-.28, .54), (x1+.10, y+.28, .54), .05))
    c = (2.7, 16.4); brickwork(1.95, 3.45, 15.65, 17.15, 2.97, 3.5, 5, soot); runs = runs_(.5, (4.9, 6.3, 7.8, 9.3), 4, 14)
    with here(*c):
        for i, (a, b) in enumerate(((3.5, 4.95), (4.95, 6.35), (6.35, 7.9), (7.9, 9.45))): riveted(.50-.03*(i > 1), a, b, FADE[(1, 5, 1, 1)[i]], 80+i, runs, None, .1, 4)
        [band(.5-.03*(i > 2), z, .12, .06, None, 22) for i, z in enumerate((3.56, 4.95, 6.35, 7.9, 9.38))]; [drips(.504 if z < 7 else .474, z-.06, 9, 80+i, FADE[1], None, (.15, .8)) for i, z in enumerate((4.95, 6.35, 7.9, 9.38))]; tint(.08); rev(BLACK, [(9.45, .44), (9.0, .44), (9.0, 0)], 20)
    tint(.55); far() or [bar(RUST, at_c(c, .48, a, 7.9), p, .035) for a, p in ((math.radians(15), (5.75, 16.95, 2.97)), (math.radians(-100), (2.2, 13.45, 2.97)))]
    run([(4.6, 14.3, 2.93), (4.6, 14.3, 4.1), (1., 14.3, 4.1), (1., 14.3, 2.45), (1., 5., 2.45), (1., 5., LOW+.25)], .21, FADE[1], bend=.45); run([(4.6, 16.3, 2.93), (4.6, 16.3, 4.1), (4.6, 14.42, 4.1)], .16, FADE[1], bend=.35, ends=(True, False)); weighted((4.6, 15.35, 4.28), 0.); joints([((1., q, 2.45), (0, 1, 0)) for q in (7.6, 10.4, 12.9)], .21)
    for y in (6.4, 9.0, 11.6): [beam((x, y, T), (x, y, 2.24), .13) for x in (.55, 1.45)]; beam((.42, y, 2.18), (1.58, y, 2.18), .13, .14)
    run([(A[0]-2.0, A[1], LOW), (1., A[1], LOW), (1., 17.4, LOW)], .15, RUSTY, bend=.34, ends=(True, False)); port_at('N', 1., .15, RUSTY); valve((1., 12.6, LOW), UP, .18, .32); tint(.72); far() or [block(.86, 1.14, q-.1, q+.1, T, LOW-.14, CON) for q in (11.0, 14.2, 16.6)]
def coal_heap(x0, x1, y0, y1, top, lumps, size, seed):
    """salvage_kit.heap in black-grey: the sky turns its even black navy blue, so the coal is a little warm."""
    r = random.Random(seed); grain = .24 if near() else .46 if not far() else 1.3; n, m = max(3, round((x1-x0)/grain)), max(3, round((y1-y0)/grain)); pts, cols = [], []; warm = lambda c: [c, c*.68, c*.40]
    for j in range(m+1):
        for i in range(n+1): x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*j/m; pts.append((x, y, top(x, y)+(0 if far() else r.uniform(-.07, .07)))); cols.append(warm(r.uniform(.06, .30)))
    faces(BLACK, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
    for _ in range(lumps if near() else lumps//2 if not far() else 0):
        x, y = r.uniform(x0+.05, x1-.05), r.uniform(y0+.05, y1-.05); p = V((x, y, top(x, y)+.015)); turn = Matrix.Rotation(r.uniform(0, 6), 3, 'Z') @ Matrix.Rotation(r.uniform(-.7, .7), 3, 'X'); w = [size*r.uniform(.4, 1.2) for _ in 'xyz']; c = r.uniform(.10, .38); c = [c, c*.78, c*.56]
        faces(BLACK, [p+turn @ V([a*k*r.uniform(.55, 1.05) for a, k in zip((a_, b_, c_), w)]) for c_ in (-1, 1) for a_, b_ in SQUARE], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False, [c]*8)
def store1():
    x0, x1, y0, y1 = 7.35, 11.72, 12.1, 17.6; xm = (x0+x1)/2; [beam((x, y, T), (x, y, h), .20) for x in (x0, xm, x1) for y, h in ((y0, 3.1), (y1, 4.12))]; e = random.Random(9)
    for k in range(5): z = .20+.35*k; [plank(*q, z, z+.33, d, e.uniform(.66, 1.12), e) for *q, d in ((x0, x1, y1-.16, y1-.10, 'x'), (x1-.16, x1-.10, y0, y1, 'y'))+(((xm-.1, x1, y0+.10, y0+.16, 'x'),) if k < 3 else ())]
    [beam((x, y0-.15, 3.14), (x, y1+.2, 4.18), .13, .17) for x in (x0, xm, x1)]; [beam((x0-.1, y, z), (x1+.1, y, z), .14, .18) for y, z in ((y0, 2.98), (14.75, 3.52), (y1, 4.0))]; far() or [beam((x1, y1-.1, 2.9), (x1, y1-1.1, 3.82), .10), beam((x1-.1, y1, 2.9), (x1-1.1, y1, 3.9), .10), beam((x0+.1, y1, 2.9), (x0+1.1, y1, 3.9), .10)]
    s = (4.36-3.72)/(17.82-14.6); sheets((7.08, 17.84, 4.36), (0, -3.24, -3.24*s), (4.76, 0, 0), .60, 21, .28, ('6d7c83', '7b878a', '66757c', '80807a'))
    top = lambda x, y: T+.02+max(0, min(1.75, .10+.95*max(0, x-x0-.35)**.75, .25+1.05*max(0, y-y0+.1)**.8, 2.3-.22*abs(y-15.4)-.12*abs(x-10.2)))*(1-.0*x); coal_heap(x0+.15, x1-.17, y0+.18, y1-.17, top, 110, .13, 5)
    for k in range(3): barrel(9.6+.72*k, 11.3+.08*(k % 2), (FADE[6], '7d6a5c', FADE[4])[k], T, h=.92, r=.29)
    for k in range(3): [plank(.35+e.uniform(0, .05), 1.75, .48+.27*j, .70+.27*j, T+.149*k, T+.149*k+.15, 'x', e.uniform(.75, 1.2), e) if not k % 2 else plank(.40+.33*j, .62+.33*j, .5, 1.5, T+.149*k, T+.149*k+.15, 'y', e.uniform(.75, 1.2), e) for j in range(4)]
def slab1(): ground([(A, 3.4, .6), ((3.4, 14.8), 3.4, .7), ((10., 2.4), 2.6, .7), ((9.6, 14.6), 3.4, .9), ((2.6, 2.4), 2.6, .6), (TANK, 2.4, .5), ((8.6, 11.2), 1.8, .6)])


# ------------------------------------------------------------------ grade 4: a driverless plant in casings with bevelled edges
K8 = math.cos(math.pi/8)
Q1, Q2, Q3 = Q4, 1.80, 1.32                         # half widths of the tower, of its second stage and of the stripping column
GLASS1 = (16.72, 19.02, .95, 1)
EDGE4 = .13                                           # how wide the bevels of the towers are
def corner(q, i, z=0.): return polar(q/K8, math.pi/4*(i-.5), z)      # side i of an octagon lies between its corners i and i+1 and looks to i x 45 degrees
def strips(q, z0, z1, n=9):
    """Narrow steel covers on the eight upright edges, bolted."""
    for i in range(8): a = math.pi/4*(i-.5); tint((.62, .95, 1.1, .8, .55, .75, 1., .7)[i], STEELP); box(STAINLESS, polar(q/K8-.035, a, (z0+z1)/2), (.08, .24, z1-z0), a); near() and (tint(.55, STEELP), [box(ZINC, polar(q/K8+.01, a+s*.075/q, z0+(z1-z0)*(k+.5)/n), (.03, .04, .04), a) for k in range(n) for s in (-1, 1)])
def pierced(w, half, z0, z1, lo, hi, hue):
    """The wall of one side round a window; it looks south in local axes."""
    c = lin(hue, .97)
    for a, b, d, e in ((-w, w, z0, lo), (-w, w, hi, z1), (-w, -half, lo, hi), (half, w, lo, hi)): faces(COAT, [(a, 0, d), (b, 0, d), (b, 0, e), (a, 0, e)], [(0, 1, 2, 3)], False, [c]*4)
def rails(pts, m=COAT, h=1.1):
    w = .055 if not far() else .085; tint(1., '94928e'); P_ = [V(p) for p in pts]
    for a, b in zip(P_, P_[1:]):
        [bar(m, a+UP*z, b+UP*z, w) for z in ((h, h*.54) if not far() else (h,))]; near() and bar(m, a+UP*.08, b+UP*.08, .02, .14); k = max(1, round((b-a).length/(1.0 if near() else 2.))); [bar(m, p, p+UP*h, w) for p in (a.lerp(b, i/k) for i in range(k))]
    bar(m, P_[-1], P_[-1]+UP*h, w)
def owalk(c, q0, q1, z, gates=(), gap=False, beams=True):
    """An eight-sided walkway. `gates` holds (side, place along it, depth of a small balcony) where a ladder meets it; with `gap` the side in front of the glass stays open."""
    sides = [i for i in range(8) if not (gap and i == 7)]
    with here(*c):
        for i in sides:
            a, b, k, l = corner(q0, i), corner(q0, i+1), corner(q1, i), corner(q1, i+1); tint(1., '7e7c79'); g.hexa(PAINT, [p+UP*h for h in (z-.08, z) for p in (a, k, l, b)]); tint((.8, 1., .8, .6, .55, .7, .9, 1.05)[i], STEELP); bar(STAINLESS, k+UP*(z-.13), l+UP*(z-.13), .06, .26)
            if near(): tint(.7, '636260'); [bar(PAINT, a.lerp(k, t)+UP*(z+.004), b.lerp(l, t)+UP*(z+.004), .018, .012) for t in (.3, .6)]; n = max(2, round((l-k).length/.42)); [bar(PAINT, a.lerp(b, t)+UP*(z+.004), k.lerp(l, t)+UP*(z+.004), .018, .012) for t in ((j+.5)/n for j in range(n))]
            if beams and not far(): tint(.7, STEELP); bar(ZINC, corner(q0-.05, i, z-.18), corner(q1-.05, i, z-.18), .09, .18)
        lines = [[]]
        for i in sides:
            a, b = corner(q1-.05, i, z), corner(q1-.05, i+1, z); lines[-1].append(a)
            for side, t, out in gates:
                if side != i: continue
                u = (b-a).normalized(); w = V((u.y, -u.x, 0)); h = .52 if out else .36; m = (a+b)/2+u*t; k, l = m-u*h, m+u*h; lines[-1].append(k)
                if out: lines[-1] += [k+w*out, l+w*out, l]; tint(1., '7e7c79'); g.hexa(PAINT, [p+UP*e for e in (-.08, 0) for p in (k-w*.04, k+w*(out+.05), l+w*(out+.05), l-w*.04)]); tint(.8, STEELP); bar(STAINLESS, k+w*(out+.05)-UP*.13, l+w*(out+.05)-UP*.13, .06, .26); far() or [bar(ZINC, p-UP*1.05-w*(q1-.05-q0+.03), p+w*(out+.02)-UP*.16, .07) for p in (k, l)]
                else: lines.append([l])
            lines[-1].append(b)
        if gap: lines[0].insert(0, corner(q0+.08, sides[0], z)); lines[-1].append(corner(q0+.08, sides[-1]+1, z))
        for line in lines: rails([p for j, p in enumerate(line) if not j or (p-line[j-1]).length > .02])
def polished_cap(c, r, z, rise, neck, sides=60):
    """A round steel lid with a bolted joint in its middle. Returns the joint's height."""
    with here(*c): bright([(z-.06, r+.06), (z+.05, r+.06), (z+.05, r-.05)], None, .8, sides); near() and bolts(z+.07, r+.015, round(r*18), .05); h = dome(r, z+.04, rise, neck, STEELP, sides); bright([(h-.1, neck+.03), (h+.10, neck+.03), (h+.10, neck+.24), (h+.20, neck+.24), (h+.20, neck)], None, .8, 28); near() and bolts(h+.21, neck+.15, 14, .06)
    return h+.2
def tower4():
    turn = math.pi/4; lo, hi, w, n = P['glass']; sk = (2.6, 2.1, .55, .05); side = lambda q: q*math.tan(math.pi/8)-EDGE4; c = EDGE4
    with here(*A, 0, turn):
        tint(.76); octo(2.92, [(T, 0), (.30, 0)], CON, 'b5b2ab', .8, None, c=.05); a = octo(2.78, [(.30, 0), (.95, 0), (1.55, .36)], STAINLESS, INOX, 1., (1.7, 1.4, .5, .03), seed=2, skip=('top',), c=c); octo(2.42, [(1.5, 0), (1.95, 0)], STAINLESS, INOX, 1.05, None, skip=('top', 'foot'), c=c); d, e = lo-.45, hi+.35
        octo(Q1, [(1.95, 0), (d, 0)], COAT, WHITE, 1., sk, seed=4, skip=('top', 'foot'), c=c); octo(Q1, [(d, 0), (e, 0)], COAT, WHITE, 1., sk, seed=5, skip=((0, 0), 'top', 'foot'), c=c)
        with here(0, -Q1): pierced(side(Q1), w/2, d, e, lo, hi, WHITE)
        octo(2.40, [(e-.2, 0), (13.0, 0), (13.8, -.46), (13.98, -.46)], STAINLESS, INOX, 1.05, (1.8, 1.4, .5, .03), skip=('top', 'foot'), c=c); b = octo(2.92, [(13.95, 0), (14.95, 0)], COAT, PURPLE, skip=('top', 'foot'), c=c); octo(2.86, [(14.95, 0), (15.10, 0), (16.02, 1.10)], STAINLESS, INOX, 1.05, (1.6, 1.2, .5, .03), skip=('top', 'foot'), c=c); [seam(q, .06) for q in (a[1], *b)]
        l1, h1, w1, n1 = GLASS1; d, e = l1-.32, h1+.35; octo(1.78, [(16.0, 0), (d, 0)], STAINLESS, INOX, 1., None, skip=('top', 'foot'), c=c); octo(Q2, [(d, 0), (e, 0)], COAT, WHITE, 1., (2., 1.8, .5, .05), seed=6, skip=((0, 0), 'top', 'foot'), c=c); octo(Q2, [(e, 0), (19.75, 0)], COAT, WHITE, 1., None, skip=('top', 'foot'), c=c)
        with here(0, -Q2): pierced(side(Q2), w1/2, d, e, l1, h1, WHITE)
        k = octo(1.80, [(19.75, 0), (20.08, 0), (20.72, .50)], STAINLESS, INOX, 1.08, (1.4, 1., .5, .02), skip=('foot',), c=c); seam(k[0], .06)
        strips(Q1, 1.98, 12.66); strips(Q2, 16.42, 19.72, 4)
    P['neck'] = polished_cap(A, 1.20, 20.70, .62, .46); window(A, Q1, lo, hi, w, n, '272d31', f=.13, flat=True); window(A, Q2, *GLASS1, '272d31', deep=.7, f=.12, flat=True)
    owalk(A, Q1, 3.25, 3.5, ((1, .85, 0),)); owalk(A, Q1, 3.25, 8.5, ((1, .85, 0), (2, -.7, .62)), True); owalk(A, Q2, 2.80, 16.12, ((2, -.7, 0),))
    for i in range(1, 9):
        p = V((*A, 0))+corner(3.32, i); z = 2.66 if i in (4, 5) else T; tint(.9, STEELP); tube(ZINC, [p+UP*z, p+UP*8.5], .085, 12 if near() else 6)
        if not far():
            with here(p.x, p.y): tint(.75, STEELP); rev(ZINC, [(z, .23), (z+.06, .23), (z+.06, .08)], 14); [rev(ZINC, [(q-.36, .08), (q-.36, .14), (q-.02, .14), (q-.02, .08)], 12) for q in (3.5, 8.5)]
    v = polar(1, math.pi/4); u = V((-v.y, v.x, 0)); p = V((*A, 0))+v*3.36+u*.85; s = u*.24; ladder(p-s, p+s, T, 9.6, YELLOW, COAT, tuple(v)); far() or (frame(.7), [bar(METAL, p+q*s+UP*z, p+q*s-v*.12+UP*z, .06) for z in (3.4, 8.4) for q in (-1, 1)], [bar(METAL, p+q*s+UP*z, p+q*s-v*.88+UP*z, .05) for z in (1.9, 5.9) for q in (-1, 1)])
    steps(A[0]+.7, A[1]+3.0, 8.5, 17.2, 'N', .18, True, 40.); far() or (frame(.7), [bar(METAL, (A[0]+.7+q*.24, A[1]+3.0, z), (A[0]+.7+q*.24, A[1]+y, z), .05) for z, y in ((10.6, 2.4), (12.7, 2.4), (14.45, 2.9), (16.02, 2.7)) for q in (-1, 1)])
    relief((A[0]-.98, A[1]+.1, on_dome(1.20, 20.74, .62, .985)), math.pi); [lamp(q.x, q.y, z, 1.9) for q, z in ((V((*A, 0))+corner(3.18, 6), 3.5), (V((*A, 0))+corner(3.18, 5), 8.5), (V((*A, 0))+corner(2.72, 6), 16.12), (V((*A, 0))+corner(2.72, 1), 16.12))]
    [junction(tuple(V((*A, 0))+polar(Q1, a, z)), tuple(polar(1, a)), i, 1.0) for i, (a, z) in enumerate(((-math.pi/2, 5.4), (0, 5.2), (0, 10.4), (-math.pi/2, 10.6), (math.pi, 5.2), (3*math.pi/4, 10.2)))]
def shadowy(x, y, z, d, k=1.):
    """A pump and its motor as they look behind dark glass: closed at both ends, on a base of their own."""
    d = V(d); tint(.40, STEELP)
    with spot((x, y, z), d): rev(ZINC, [(0, .20*k), (.05, .30*k), (.26*k, .30*k), (.30*k, .12*k), (.45*k, .12*k), (.45*k, .24*k), (1.0*k, .24*k)], 16); cover(0, .20*k, '3a3a39', None, 0, -1); cover(1.0*k, .24*k, '2c2c2c')
    a, b = V((x, y, z))+d*.02, V((x, y, z))+d*.98*k; tint(.30, STEELP); w = V((abs(d.y), abs(d.x), 0))*.22*k; lo, hi = [min(a[i], b[i])-w[i] for i in (0, 1)], [max(a[i], b[i])+w[i] for i in (0, 1)]; block(lo[0], hi[0], lo[1], hi[1], 1.80, z-.24*k, ZINC)
def footrail(a, b, wall_):
    """A bar along the foot of a house, on brackets; `wall_` is the way back to the house."""
    if far(): return
    a, b, w = V(a), V(b), V(wall_); tint(.75, STEELP); bar(ZINC, a, b, .05); n = max(1, round((b-a).length/1.1)); [bar(ZINC, p, p+w, .045) for p in (a.lerp(b, (i+.12)/(n+.24)) for i in range(n+1))]
def front4():
    """The blower's house with its wheel behind glass, the liquor tank, the small tank, and the pump house with the coolers on its roof."""
    x0, x1, y0, y1, cut = .5, 4.05, .55, 4.35, .55; c = .16; sk = (1.9, 1.5, .5, .05); L = lambda lv, m, hue, v=1., skin=None, skip=(), o=0.: soft(x0-o, x1+o, y0-o, y1+o, cut, lv, m, hue, v, skin, c, skip, 3); wx, wz, r = (x0+x1)/2, 1.70, .90
    L([(T, .05), (.72, .05)], STAINLESS, INOX, 1.1); a = L([(.72, 0), (2.68, 0)], COAT, WHITE, 1., sk, ((0, 0), 'top', 'foot')); L([(2.68, 0), (2.90, 0), (3.60, .42)], COAT, WHITE, 1., sk, ('foot',)); seam(a[0])
    u0, u1, w0, w1 = x0+cut+c, x1-cut-c, .72, 2.68; n = 40 if near() else 24 if not far() else 12; A_ = sorted({*(math.tau*i/n for i in range(n)), *(math.atan2(z-wz, x-wx) % math.tau for x in (u0, u1) for z in (w0, w1))}); out = []
    for t in A_: k = min(abs((u1 if math.cos(t) > 0 else u0)-wx)/max(1e-6, abs(math.cos(t))), abs((w1 if math.sin(t) > 0 else w0)-wz)/max(1e-6, abs(math.sin(t)))); out.append((wx+k*math.cos(t), y0, wz+k*math.sin(t)))
    k = len(A_); faces(COAT, out+[(wx+(r+.04)*math.cos(t), y0, wz+(r+.04)*math.sin(t)) for t in A_], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], False, [lin(WHITE, .97)]*(2*k))
    with spot((wx, y0, wz), '-Y'):       # the throat, the bolted ring and its thick pane
        n = 48; dark = [lin('5f7376', v) for v in (.10, .22, .55, .8)]; rev(COAT, [(-.95, 0), (-.95, r+.04), (-.40, r+.04), (.0, r+.04)], n, dark); bright([(-.02, r+.24), (.12, r+.24), (.16, r+.20), (.30, r+.17), (.33, r+.10), (.33, r), (.20, r-.03), (.0, r-.03)], None, .9, n); tint(.45); bolts(.18, r+.215, 20, .06); near() and (tint(.55, STEELP), bolts(.345, r+.055, 20, .055))
        tint(1.); far() or faces(PANE, [(*polar(r, math.tau*i/n).to_2d(), .21) for i in range(n)], [tuple(range(n))])      # one flat face: a turned one shines in a ring
    steps(4.27, 3.55, T, 4.7, 'E', .22); b = (1.45, 3.15, 1.55, 3.35); soft(*b, .16, [(3.55, 0), (4.02, 0), (4.15, .08)], STAINLESS, INOX, 1.1, None, .06); far() or [(tint(.35, FRAME), block(1.66+.32*k, 1.86+.32*k, 1.72, 3.18, 4.13, 4.17, METAL), tint(.8, STEELP), block(1.86+.32*k, 1.90+.32*k, 1.72, 3.18, 4.13, 4.22, ZINC)) for k in range(4)]
    tint(.3, FRAME); block(4.03, 4.075, 1.35, 2.95, 1.10, 2.40, METAL); far() or (tint(.9, STEELP), [g.hexa(ZINC, [(x, y, z+h) for h in (0, .03) for x, y, z in ((4.06, 1.35, q+.12), (4.17, 1.35, q), (4.17, 2.95, q), (4.06, 2.95, q+.12))]) for q in (1.12+.21*k for k in range(6))], [block(4.03, 4.18, y, y+.05, 1.06, 2.44, ZINC) for y in (1.30, 2.95)], [block(4.03, 4.18, 1.30, 3.0, z, z+.05, ZINC) for z in (1.04, 2.42)])
    q = .33; ref.edge(0., 5., -1, q, PIPEH); run([(.70, 5., LOW), (wx, 5., LOW), (wx, y1-.05, LOW)], q, bend=.36, ends=(False, False)); joints([((1.35, 5., LOW), (1, 0, 0))], q)
    run([(3.02, y1-.05, 1.92), (3.02, 5.38, 1.92), (A[0], 5.38, 1.92), (A[0], A[1]-Q1+.04, 1.92)], .42, bend=.60, ends=(True, True)); prop(A[0], 6.0, T, 1.53, .16, STEELP)
    junction((x0, 2.6, 1.8), (-1, 0, 0), 0, 1.0); footrail((1.2, .47, .30), (3.35, .47, .30), (0, .16, 0)); footrail((4.12, 1.25, .30), (4.12, 3.0, .30), (-.15, 0, 0))
    # Tanks.
    c = TANK
    with here(*c): a = octo(1.72, [(T, 0), (.62, 0), (.95, .16)], STAINLESS, INOX, 1., None, skip=('top',), c=.10); b = octo(1.58, [(.95, 0), (3.35, 0)], COAT, WHITE, 1., (1.9, 1.8, .5, .05), seed=8, c=.10); k = octo(1.56, [(3.35, 0), (3.62, 0), (4.20, .62)], STAINLESS, INOX, 1.05, None, c=.10); [seam(q_, .05) for q_ in (b[0], b[1])]; strips(1.58, .97, 3.33, 4); bright([(4.15, .78), (4.34, .78), (4.40, .72)], None, .9, 36); cover(4.40, .72, '9a9893'); near() and bolts(4.41, .64, 14, .06); bright([(4.40, .30), (4.62, .30), (4.70, .22)], None, .9, 20); cover(4.70, .22, 'a5a39e')
    relief((c[0]+.85, c[1]+.55, 4.02), .4); port_at('S', c[0], .19); run([(c[0], .6, LOW), (c[0], c[1]-1.70, LOW)], .19, ends=(False, True)); valve((c[0], .72, LOW), UP, .18, .32); junction((c[0]-.42, c[1]-1.58, 1.95), (0, -1, 0), 1, .7); junction((c[0]+.42, c[1]-1.58, 1.95), (0, -1, 0), 0, .7)
    p = (4.85, 1.12)
    with here(*p): octo(.62, [(T, 0), (.48, 0), (.62, .09)], STAINLESS, INOX, 1., None, skip=('top',), c=.05); b = octo(.54, [(.62, 0), (2.62, 0)], COAT, WHITE, 1., None, c=.05); octo(.53, [(2.62, 0), (2.88, 0), (3.25, .32)], STAINLESS, INOX, 1.05, None, c=.05); [seam(q_, .035) for q_ in b]; tint(.85, STEELP); rev(ZINC, [(3.22, .14), (3.42, .14), (3.42, .20), (3.48, .20), (3.48, 0)], 16)
    run([(p[0]+.50, p[1], LOW), (TANK[0]-.16, p[1], LOW)], .085, ends=(True, False)); joints([((TANK[0]-.52, p[1], LOW), (1, 0, 0))], .085); inline_pump((6.02, p[1], LOW), (1, 0, 0), .42, STEELP); relief((*p, 3.44), math.pi)      # straight into the inlet pipe, between its valve and the tank
    if not far():       # a small line from the inlet to the pump house
        run([(7.16, p[1], .65), (8.84, p[1], .65)], .065, ends=(False, True)); valve((7.95, p[1], .65), UP, .065, .24); prop(8.30, p[1], T, .59, .07, STEELP); [lamp(x, y, T, 1.5) for x, y in ((.28, .30), (8.35, .32))]
    x0, x1, y0, y1 = 8.75, 11.75, .3, 4.4
    def pumps(): [shadowy(9.75+.95*k, 1.05, 2.24, (0, 1, 0), .9) for k in range(2)]; [shadowy(11.35, 1.65+.85*k, 2.24, (-1, 0, 0), .9) for k in range(3)]; tint(.9, STEELP); bar(ZINC, (9.2, .75, 2.62), (11.1, .75, 2.62), .07); bar(ZINC, (11.45, 1.0, 2.62), (11.45, 3.8, 2.62), .07); tint(1.); bar(DROP, (9.3, 1.9, 2.705), (11.0, 1.9, 2.705), .06, .04)
    glazed(x0, x1, y0, y1, .5, 3.70, 4.20, .20, (1.82, 2.72), 5, (0, 1, 2), pumps); roof_fans(x0+.21, x1-.21, y0+.21, y1-.21, 4.18, 2, 3, gap=.02); steps(10.05, 4.62, T, 5.3, 'N', .24, at=(.65, 1.6, 3.5))
    port_at('E', 3., .19, inner=.32); run([(8.5, 3., LOW), (8.86, 3., LOW)], .26, ends=(False, False)); [junction(p_, d, i, .75) for i, (p_, d) in enumerate((((9.6, y0, 1.35), (0, -1, 0)), ((10.9, y0, 1.35), (0, -1, 0)), ((x1, 1.2, 1.35), (1, 0, 0))))]; footrail((9.35, .22, .28), (11.15, .22, .28), (0, .16, 0)); footrail((11.83, .95, .28), (11.83, 2.55, .28), (-.16, 0, 0))
    z = 2.92; q = .19; zt = 19.40; run([(9.3, 4.35, z), (9.3, 5.15, z), (8.45, 5.15, z), (8.45, A[1], z), (8.45, A[1], zt), (A[0]+Q2-.04, A[1], zt)], q, bend=.38); joints([((8.45, A[1], h), UP) for h in (6.4, 10., 13.4, 17.2)], q); run([(8.45, A[1], 14.45), (A[0]+2.88, A[1], 14.45)], .16, ends=(False, True)); far() or collar((8.45, A[1], 14.45), UP, q, STEELP, 1.5, .22)
    [prop(8.45, y, T, z-q+.02, .12, STEELP) for y in (5.5, 7.4)]; tint(.75, STEELP); far() or [(bar(ZINC, (x, A[1], h), (8.45, A[1], h), .08), box(ZINC, (8.45, A[1], h), (.46, .46, .10))) for x, h in ((A[0]+3.22, 8.38), (A[0]+Q1, 11.5), (A[0]+2.78, 16.0))]
def polishing():
    """Twin columns that take the last traces out of the gas, on a common foot with the filters; behind them the guard bed."""
    r = 1.3
    top = upright(D, r, 9.2, STEELP, .5, .36, 4, (), None, 4); far() or [nozzle(tuple(at_c(D, .8, 2.6, on_dome(r, 9.2, r*.5, .8))), .10, None, .16)]
    with here(*D): q = lin(WHITE); rev(COAT, [(2.15, r), (2.15, r+.05), (7.5, r+.05), (7.5, r)], 44, [q]*4); far() or [ribbon(r+.05, z, .05, .05, ZINC if tint(.6, STEELP) is None else METAL, None, 44) for z in (2.15, 4.85, 7.5)]
    relief(tuple(at_c(D, .75, -.2, on_dome(r, 9.2, r*.5, .75))), -.2); a, z, r = P['arch'], P['neck'], P['pipe']; run([(*A, z-.05), (*A, a), (D[0], A[1], a), (*D, top+.02)], r, bend=1.05, every=99); P['drum'] = top; joints([(((A[0]+D[0])/2, A[1], a), (1, 0, 0)), ((*D, 16.2), UP)], r)
    if not far():       # a light truss from the second stage holds this pipe and the riser half way up
        tint(.7, STEELP); X_ = [A[0]+Q2-.04, 7.35, 8.80, D[0]+.04]
        for s in (-1, 1): y = A[1]+s*(r+.05); [bar(ZINC, (X_[0], y, h), (X_[-1], y, h), .08) for h in (18.30, 18.72)]; [bar(ZINC, (u, y, 18.30 if i % 2 else 18.72), (w_, y, 18.72 if i % 2 else 18.30), .05) for i, (u, w_) in enumerate(zip(X_, X_[1:]))]
        [bar(ZINC, (x, A[1]-r-.05, 18.72), (x, A[1]+r+.05, 18.72), .08) for x in (8.45-.24, 8.45+.24, D[0]-r-.05)]
    x0, x1, y0, y1 = 8.75, 11.8, 6.0, 7.8; cased(x0, x1, y0, y1, .4, 2.35, 2.82, .30, INOX, (1.25, 1.85), STAINLESS, 9, v=1.08)
    F_ = ((9.55, 6.9), (11.05, 6.9)); r = .64; q = lin(WHITE)
    for i, c in enumerate(F_):
        with here(*c):
            tint(.75, STEELP); rev(ZINC, [(2.80, r+.12), (2.92, r+.12), (2.92, r)], 36); near() and bolts(2.94, r+.06, 14, .05); bright([(2.8, r), (4.1, r)], None, 1.05, 36); rev(COAT, [(4.1, r), (4.1, r+.05), (8.4, r+.05), (12.45, r+.05), (12.45, r)], 36, [q]*5); bright([(12.45, r), (15.4, r)], None, 1.05, 36); h = dome(r, 15.4, .42, .19, STEELP); bright([(h-.08, .21), (h+.12, .21), (h+.12, .36), (h+.32, .36), (h+.32, .15)], None, .85, 24); near() and bolts(h+.33, .29, 10, .05)
            if not far(): tint(.62, FRAME); [ribbon(r, z, .06, .06, METAL, None, 36) for z in (13.3, 14.5)]; tint(.6, STEELP); [ribbon(r+.05, z, .04, .04, ZINC, None, 36) for z in (4.1, 6.0, 10.2, 12.45)]
    run([(*F_[0], h+.25), (*F_[0], 16.85), (*F_[1], 16.85), (*F_[1], h+.25)], .16, bend=.38, ends=(False, False)); relief(((F_[0][0]+F_[1][0])/2, F_[0][1], 17.13), -math.pi/2)
    for z in (7.5, 12.8):
        loft(8.72, 11.88, 5.92, 7.88, .45, [(z-.26, .08), (z-.05, 0), (z, 0)], STAINLESS, INOX, 1., None); e = .06; X, Y = (8.72+e, 11.88-e), (5.92+e, 7.88-e); k = .45; rails([(10.32, Y[0], z), (X[1]-k, Y[0], z), (X[1], Y[0]+k, z), (X[1], Y[1]-k, z), (X[1]-k, Y[1], z), (X[0]+k, Y[1], z), (X[0], Y[1]-k, z), (X[0], Y[0]+k, z), (X[0]+k, Y[0], z), (9.50, Y[0], z)])
    steps(9.91, 5.74, T, 13.9, 'S', .16, True, 40.); far() or (frame(.7), [bar(METAL, (9.91+s*.24, 5.74, z), (9.91+s*.24, y, z), .05) for z, y in ((2.2, 6.0), (7.4, 5.95), (12.7, 5.95)) for s in (-1, 1)], [bar(METAL, (9.91+s*.24, 5.74, z), (9.91+s*.24, 6.6, z), .05) for z in (5.0, 10.2) for s in (-1, 1)])
    run([(D[0], D[1]-1.28, 1.05), (D[0], y1-.05, 1.05)], .27, ends=(False, False)); run([(10.75, y0+.10, LOW), (10.75, 5., LOW), (11.32, 5., LOW)], .24, bend=.36, ends=(True, False)); ref.edge(12., 5., 1, .24, PIPEH); arm((D[0], 7.86, 12.66), (D[0], D[1]-.1, 12.66), .10); junction((9.15, y0, 2.15), (0, -1, 0), 1, 1.1); junction((F_[1][0], F_[1][1]-r-.05, 9.4), (0, -1, 0), 0, .9)
def column4():
    """The stripping column in its casing, the exchanger, and the boiler house whose fans cool the column's vapour."""
    q = Q3; sk = (1.9, 2.1, .5, .05)
    with here(*S):
        a = octo(q+.22, [(T, 0), (.72, 0), (1.22, .22)], STAINLESS, INOX, 1., None, skip=('top',), c=.10); octo(q, [(1.2, 0), (4.5, 0)], STAINLESS, INOX, 1.05, (1.4, 1.5, .5, .03), seed=3, c=.10); b = octo(q+.05, [(4.5, 0), (13.3, 0)], COAT, WHITE, 1., sk, seed=9, c=.10); octo(q, [(13.3, 0), (13.75, 0)], STAINLESS, INOX, 1., None, c=.10); d = octo(q+.06, [(13.75, 0), (14.85, 0)], COAT, PURPLE, c=.10); octo(q, [(14.85, 0), (15.25, 0), (16.08, .52)], STAINLESS, INOX, 1.08, (1.4, 1., .5, .02), c=.10); [seam(k, .05) for k in (*b, *d)]; strips(q+.05, 4.54, 13.26, 8)
    h = polished_cap(S, .72, 16.08, .40, .30, 40); owalk(S, q, 1.90, 12.5, ((7, -.25, 0),)); v = polar(1, -math.pi/4); u = V((-v.y, v.x, 0))*.24; p = V((*S, 0))+v*1.99-V((-v.y, v.x, 0))*.25; ladder(p-u, p+u, T, 13.6, YELLOW, COAT, None); far() or (frame(.7), [bar(METAL, p+s*u+UP*z, p+s*u-v*d_+UP*z, .05) for z, d_ in ((2.4, .68), (4.9, .64), (7.4, .64), (9.9, .64), (12.4, .12)) for s in (-1, 1)])
    x0, x1, y0, y1 = 6.5, 8.35, 12.75, 14.75; cased(x0, x1, y0, y1, .25, 2.75, 3.3, .28, WHITE, (1.35, 2.0), COAT, 11); run([(A[0]+2.74, A[1], LOW), (7.94, A[1], LOW), (7.94, y0+.08, LOW)], .165, bend=.34); run([(TANK[0], y0+.05, 2.17), (TANK[0], TANK[1]+1.54, 2.17)], .165); [prop(TANK[0], y, T, 2.02, .11, STEELP) for y in (11.7, 5.6)]; joints([((TANK[0], 6.9, 2.17), (0, 1, 0))], .165); motor_up((7.15, 14.05), 3.28, .26, .82, STEELP)
    X = 7.80; run([(X, S[1], 3.2), (X, S[1], 10.9), (S[0]-q, S[1], 10.9)], .15, bend=.32); tint(.75, STEELP); far() or [(bar(ZINC, (S[0]-q, S[1], z), (X, S[1], z), .08), box(ZINC, (X, S[1], z), (.38, .38, .10))) for z in (5.5, 8.3)]; joints([((X, S[1], 6.8), UP)], .15); run([(8.33, S[1], .52), (S[0]-q-.17, S[1], .52)], .13, ends=(False, False)); joints([((8.40, S[1], .52), (1, 0, 0))], .13)
    x0, x1, y0, y1 = 6.4, 11.75, 15.1, 17.55
    def boiler():
        tint(.36, STEELP)
        with spot((7.4, 16.2, 2.62), 'X'): rev(ZINC, [(0, .1), (.12, .30), (.3, .36), (3.4, .36), (3.6, .30), (3.7, .1)], 18); [rev(ZINC, [(z-.05, .35), (z-.05, .42), (z+.05, .42), (z+.05, .35)], 18) for z in (.5, 1.8, 3.1)]
        tint(.8, STEELP); bar(ZINC, (7.0, 17.0, 3.07), (11.2, 17.0, 3.07), .07); tint(1.); bar(DROP, (7.2, 16.75, 3.085), (11.0, 16.75, 3.085), .06, .04)
    glazed(x0, x1, y0, y1, .35, 3.80, 4.60, .42, (2.2, 3.1), 7, (2, 3, 4), boiler); roof_fans(x0+.44, S[0]-.31, y0+.44, y1-.44, 4.58, 2, 1); relief((10.85, 16.0, 4.60), math.pi/2); steps(11.38, 14.96, T, 5.7, 'S', (.17, .39), at=(.65, 1.95, 3.6)); port_at('N', 7., .18, z=1.05, inner=.5)
    run([(*S, h-.05), (*S, 17.6), (S[0], 16.3, 17.6), (S[0], 16.3, 4.55)], .27, bend=.75, every=99, ends=(True, False)); rev_at(S[0], 16.3, [(4.58, .33), (4.72, .33), (4.72, .27)], ZINC); joints([((S[0], 14.45, 17.6), (0, 1, 0)), ((S[0], 16.3, 10.3), UP)], .27); relief((S[0], 15.15, 17.98), 0.); tint(.75, STEELP); far() or [(bar(ZINC, (S[0], S[1]+d, z), (S[0], 16.3, z), .09), box(ZINC, (S[0], 16.3, z), (.64, .64, .10))) for z, d in ((8.2, q+.05), (12.36, 1.85))]
    run([(S[0], S[1]+q-.03, 3.0), (S[0], y0+.04, 3.0)], .28, ends=(False, False)); joints([((S[0], (S[1]+q+y0)/2, 3.0), (0, 1, 0))], .28); run([(10.35, S[1]+q+.1, .52), (10.35, y0+.08, .52)], .12, ends=(False, False)); junction((x1, 16.3, 1.75), (1, 0, 0), 1, 1.0); junction((9.2, y1, 1.75), (0, 1, 0), 0, 1.0); junction((8.2, y1, 1.75), (0, 1, 0), 1, 1.0)
    [junction(tuple(V((*S, 0))+polar(q+.05, a, z)), tuple(polar(1, a)), i, .9) for i, (a, z) in enumerate(((0, 6.0), (math.pi/2, 9.8), (0, 10.2)))]
def west4():
    """The closed coal gasifier with its silo, and the low house of pipes along the west edge."""
    x0, x1, y0, y1 = 1.9, 5.8, 13.4, 17.5; cased(x0, x1, y0, y1, .55, 3.30, 4.20, .60, WHITE, (1.62, 2.42), COAT, 13); c = (3.66, 15.55)
    with here(*c): octo(1.12, [(4.14, 0), (4.27, 0)], STAINLESS, INOX, .85, None, skip=('foot',), c=.05); near() and [box(IRON, corner(1.05, i).lerp(corner(1.05, i+1), t)+UP*4.29, (.06, .06, .05)) for i in range(8) for t in (.17, .5, .83)]; a = octo(1.02, [(4.20, 0), (4.95, 0)], STAINLESS, INOX, 1.05, None, skip=('foot',), c=.08); b = octo(1.06, [(4.95, 0), (6.25, 0)], COAT, WHITE, 1., None, c=.08); octo(1.02, [(6.25, 0), (6.90, 0), (7.42, .46)], STAINLESS, INOX, 1.08, None, c=.08); [seam(k, .045) for k in b]; bright([(7.40, .40), (7.56, .40), (7.56, .46), (7.64, .46)], None, .85, 24); cover(7.64, .46, '9a9893'); near() and bolts(7.65, .40, 12, .05)
    steps(2.45, 13.27, T, 5.3, 'S', (.41, .17), at=(.65, 1.4, 3.1)); tint(.85, STEELP); block(x1-.03, x1+.07, 14.0, 14.85, .55, 1.40, ZINC); far() or (tint(.5), [box(IRON, (x1+.09, y, z), (.05, .07, .07)) for y in (14.07, 14.42, 14.78) for z in (.62, 1.33)], tint(.7, STEELP), bar(ZINC, (x1+.12, 14.2, .97), (x1+.12, 14.65, .97), .05))
    run([(5.72, 16.3, 2.0), (6.5, 16.3, 2.0)], .27, ends=(False, False)); joints([((6.1, 16.3, 2.0), (1, 0, 0))], .27); port_at('N', 5., .18, z=PORT, inner=.55); relief((4.72, 14.42, 4.18), -math.pi/2); junction((3.4, y1, 1.35), (0, 1, 0), 1, .7); junction((x0, 14.3+1.1, 1.35), (-1, 0, 0), 0, .7)
    x0, x1, y0, y1 = .30, 1.38, 6.2, 12.9; cased(x0, x1, y0, y1, .26, 2.35, 2.70, .22, INOX, (1.25, 1.75), STAINLESS, 15, v=1.05); far() or [soft(.58, 1.1, y, y+.9, .08, [(2.68, 0), (2.88, 0), (2.94, .05)], STAINLESS, INOX, 1.1, None, .04) for y in (8.9,)]
    run([(.84, y1-.05, 1.95), (.84, 14.6, 1.95), (1.96, 14.6, 1.95)], .21, bend=.38); run([(.84, y0+.08, LOW), (.84, 5.2, LOW)], .21, ends=(True, False)); run([(x1-.05, A[1], LOW), (A[0]-2.74, A[1], LOW)], .17, ends=(False, False)); joints([((1.48, A[1], LOW), (1, 0, 0))], .17); run([(1., y1-.05, LOW), (1., 17.4, LOW)], .17, ends=(True, False)); port_at('N', 1., .17); valve((1., 13.8, LOW), UP, .17, .30); [prop(1., y, T, LOW-.15, .10, STEELP) for y in (15.3, 16.8)]
def wheel(r):
    """The blower's wheel: bent blades between a hub and a back plate. Local z looks south, out through the glass."""
    def draw():
        tint(.55, STEELP); rev(ZINC, [(-.10, 0), (-.10, r), (-.06, r), (-.06, 0)], 36); tint(1., STEELP); rev(ZINC, [(-.06, r*.26), (.18, r*.24), (.30, r*.12), (.32, 0)], 24); n = 9; k = 4 if near() else 2
        for i in range(n):
            tint(.92 if i else 1.15, STEELP); a = math.tau*i/n; q = [(r*(.22+.75*j/k), a+.55*(j/k)**1.3) for j in range(k+1)]
            for (r0, a0), (r1, a1) in zip(q, q[1:]): g.hexa(ZINC, [polar(p, t+s*.022/p, z) for z, tw in ((-.06, 0.), (.20, .10)) for p, t, s in ((r0, a0+tw, -1), (r1, a1+tw, -1), (r1, a1+tw, 1), (r0, a0+tw, 1))])
        tint(.8, STEELP); rev(ZINC, [(.17, r-.06), (.17, r), (.22, r), (.22, r-.06)], 36)
    return draw
def slab4(): ground([(A, 3.2, .2), ((3.4, 15), 3., .25), ((10., 2.4), 2.4, .2), ((9.6, 15), 2.6, .2)])


# ------------------------------------------------------------------ the four plants
P2 = {2: dict(s=1.0, s1=11.0, s_walk=(9.5, 1.85), s_low=5.45, feed=8.9, s_arch=12.95), 3: dict(s=1.3, s1=14.5, s_walk=(11.9, 1.92), s_low=6.3, feed=11.2, s_arch=16.45)}
def g1(): liquid.BRICKHUE = (.50, .74, .88); return [slab1, tower1, blower1, tank1, drum1, retort1, store1]
def g4(): return [slab4, tower4, front4, polishing, column4, west4]
def g2(): P.update(P2[G]); return [slab, tower, filters, gas_way, liquid_way, warmth, stripping, coal]


def main(grade=1):
    P.clear(); P.update(SIZE_[grade]); plot(globals(), grade, 12., 18.); gas_, liq = LOW, LOW
    marks = {'Port_gas_in': (0, 5., PORT), 'Port_gas_out': (12., 5., PORT), 'Port_media_in': (7., 0, LOW), 'Port_liquor_out': (12., 3., LOW), 'Port_spent_out': (1., 18., LOW)}
    if grade > 1: marks.update(Port_heat_in=(7., 18., 1.05), Port_carbon_dioxide_out=(5., 18., PORT))
    draws = {1: g1, 2: g2, 3: g2, 4: g4}[grade](); r = P['R']; lo, hi, w, _ = P['glass']; sheet = 'ContactorRain1' if grade == 1 else 'ContactorRain'; moving = [(n, (*A, lo), None, rain(r, lo, hi, w, n)) for n in (sheet, sheet+'Behind')]
    if grade == 1: moving += [('ContactorBlower', (BX, 1.71, 1.55), (0, -1, 0), pulley(.72, 5, '7a5b48', .50)), ('ContactorEngine', (4.35, 1.71, 1.25), (0, -1, 0), pulley(.30, 4, '5d5a57', .14))]
    elif grade == 4: moving += [(n, (*A, GLASS1[0]), None, rain(Q2, *GLASS1[:3], n, 7)) for n in ('ContactorRain1', 'ContactorRain1Behind')]+[('ContactorBlower', (2.275, 1.02, 1.70), (0, -1, 0), wheel(.82))]
    else: moving += [('ContactorBlower', (BX, 1.96, {2: 1.80, 3: 1.92}[grade]), (0, -1, 0), coupling_)]
    finish('contactor', grade, draws, marks, P['top'], moving, stuff)
if __name__ == '__main__': main()
