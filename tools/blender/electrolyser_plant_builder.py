"""The Electrolyser, grades 1 to 3, on one 12 x 18 m plot: strong direct current flows through rows of cells filled with liquid.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build electrolyser_plant_g2 --out assets/buildings/electrolyser_plant

After the mockups docs/plans/electrolyser-g1/g2/g3-mockup.jpg. Places come from docs/plans/electrolyser_draft.py and docs/plans/gauntlet/electrolyser/brief-2.md; heights count from the ground,
the slab is 0.15 m. The other two builders only name their grade. Tech Levels 2, 3 and 5; nothing of this is in the game yet.

How it works. Current: cables from the mast to the transformers; at G1 a motor turns a generator, from G2 a rectifier makes direct current. Two bundles of bare copper bars leave it: plus on the
outside along the south edge, minus inside it; both turn north beside the row of open cells, with a strap to every one. There the current dissolves raw copper plates and lets pure copper grow
beside them. In the hydrogen cell, a long round pack of ribbed plates between two end plates, it splits water: it enters at one end plate and leaves at the other. G1 has a small one made of
boiler lids and three more copper vats, G2 one of 12 x 2 m, G3 two of them with gold-coloured ribs. Hydrogen and the other gas rise from its outlet plate into a drum each (G1: milk churns)
and go north of the open cells to the two washers in the west; both go out at the north edge. The lye falls out of the drums, is cooled, filtered and pumped back into the cell from below.
Liquid comes in at the west edge into the feed tank; a pump sends it (from G2 through filters) along under the raised walk to every open cell and to the hydrogen cell. What is used falls into
the drain on the other side of the row and flows to the liquor tank; one pump sends it out at the east edge, another, from G2, through the air cooler back to the feed tank. G3 adds the hot cell
for molten metals, fed by a closed screw and a bucket lift, with three electrodes and a small davit on its roof, a covered channel for the metal, a box for the waste gas and nitrogen from the
south edge.
The telling mechanism is the dripping rack: a crane lifts a rack of copper plates out of the one open cell, lets it drip, carries it to the rinsing place in the south, lowers it, and brings it
back. Moving parts: ElectrolyserBridge, ElectrolyserDrum (G1, G2), ElectrolyserRope (G1, G2) or ElectrolyserMast (G3, the middle length of the telescope), ElectrolyserLoad, ElectrolyserDrops, ElectrolyserRings.
scripts/electrolyser_model.gd moves them; its numbers (LIFT, FALL, the way from the open cell to RINSE, and how much lower the rinsing water stands) are the same as here. The drops hang in the planes
of the plates and end inside them and below the liquor, so they show only in between, however high the rack hangs.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, plant_kit
drumkit = liquid.tunnel.drum
FILLET = liquid.fillet
liquid.fillet = lambda pts, bend, k=6: FILLET(pts, bend, min(k, 3 if bend < .23 else 5))      # thin pipes get fewer steps in their bends
WET, HALL, SKY, WOOD = 'Electrolyser_Drops', 'Electrolyser_Pane', 'Electrolyser_Sky', con.WOOD
PORC = {1: '6a4d3d', 2: 'bdbbb2', 3: 'bdbbb2'}         # porcelain: brown glaze at G1, pale grey later
SHOE = {1: '5f4638', 2: '8e8b82', 3: '96938a'}         # the shoes under the rods' insulated ends, duller, so that the copper stays the accent
RUBBER = '2d2b29'                                     # what the rods lie on where no current may pass
GOLD = 'cb8a3b'                                       # the gold-coloured ribs of G3: metal with bands of light, not paint
CRANE1 = 'a58443'                                     # the faded crane yellow of the salvage modules; G2 and G3 take the yellow of the railings (owner: a gantry is yellow, its motors may stay teal)
INSU = '8e8d86'                                       # boards of hard insulating sheet
X0, X1, HX, XW, BZ, FY = 4.3, 6.7, 5.5, 3.62, 2.3, 11.88      # the plate cells, the hook, the runway's western side, foot of the main bars, the feed pipe that comes from the west
YP, YM, XN, XP = .75, 1.05, 6.9, 7.15                 # the main bars: plus outside (first along YP, then along XP), minus inside (YM, XN)
YA, YB, YN, ZC = 1.35, 13.35, 13.66, 2.3              # the hydrogen cells from end plate to end plate, the minus bar behind them, their axis
LYE, GASOUT = 5.9, 12.66                              # the thick plates of a hydrogen cell: where the liquid enters below, where the gases leave above
FEEDX, DRAINX, DRAIN = 4.0, 6.86, .40                 # the feed under the raised walk; the drain of the used liquor under the bars
EAST = (7.05, 9.15, 11.25)                             # the second row of copper vats at G1
RINSE = 2.15                                          # middle of the rinsing place
SPEC = {1: dict(RIM=1.75, H=1.15, N=6, W=1.5, OPEN=1, K=4, Y1=11.75, RAIL_=5.7, HANG=2.90, OVER=.17, END=.77, NIP=0., LEVEL=1.50, POOL=1.46, FALL=.55, TOP=7.7, XE=11.55, POSTS=(1.5, 5.3, 8.3, 11.4, 14.92, 17.6), CELLS=(), FEEDZ=.65, WASH=(1., 3., .68)),
        2: dict(RIM=1.95, H=1.30, N=11, W=1.0, OPEN=2, K=6, Y1=11.75, RAIL_=6.5, HANG=3.15, OVER=.175, END=.49, NIP=0., LEVEL=1.66, POOL=1.66, FALL=.95, TOP=10.6, XE=7.42, POSTS=(1.45, 4.6, 7.9, 11.2, 14.4, 17.6), CELLS=(10.75,), FEEDZ=.62, WASH=(.95, 2.67, .58)),
        3: dict(RIM=2.10, H=1.45, N=16, W=1.0, OPEN=2, K=6, Y1=11.4, RAIL_=6.8, HANG=3.30, OVER=.10, END=.465, NIP=.10, LEVEL=1.80, POOL=1.80, FALL=.95, TOP=13.6, XE=7.42, POSTS=(1.42, 4.2, 6.95, 10.15, 13.3), CELLS=(8.62, 10.84), FEEDZ=.62, WASH=(.95, 2.67, .58))}
Y0 = 3.2


def measure(grade):
    """The sizes of a grade: rim of the cells, the rack (height, plates, width), which cell is open, cells, end of the row, the rail, foot of the raised plates, how far the rods reach
    beyond the plates, where a rod's copper ends at its insulated end, how much of the plates' upper corners is cut off beside the contact bars, the liquor in the cells and in the
    rinsing place, how far the drops sink, the washers (their x and radius) and the middle of the gap between them."""
    v = globals(); v.update(SPEC[grade]); v['PITCH'] = (Y1-Y0)/K; v['CY'] = [Y0+PITCH*(k+.5) for k in range(K)]; v['GAPX'] = (WASH[0]+WASH[1])/2; v['LIFT'] = HANG-(RIM+.13-H); v['DRUM'] = RAIL_+{1: 1.36, 2: 1.40, 3: 0}[grade]; v['PIPE'] = {1: con.RUSTY, 2: PIPEH, 3: STEELP}[grade]


# ------------------------------------------------------------------ copper
def cu(x0, x1, y0, y1, z0, z1, v=1., open_=(), skin=None):
    """A piece of copper with a dark and a bright band along it and worn bright edges; at G1 with some green."""
    copper(x0, x1, y0, y1, z0, z1, v, skin or ('old' if G == 1 else 'bar'), open_)
def busbar(P_, h=.28, n=3, joints_=2.3, ends=.09):
    """A bundle of `n` bare flat bars on edge along a level line with square corners, each with a tone of its own, and a bolted joint every few metres."""
    P_ = [V(p) for p in P_]; D = [(b-a).normalized() for a, b in zip(P_, P_[1:])]; P_ = [P_[0]-D[0]*ends, *P_[1:-1], P_[-1]+D[-1]*ends]; side = [V((-d.y, d.x, 0)) for d in D]; e = random.Random(round(P_[0].x*10+P_[0].y*7)); t = .019; skin = 'old' if G == 1 else 'bar'
    turn = [side[0]]+[a+b for a, b in zip(side, side[1:])]+[side[-1]]; up = UP*h
    if far(): n, t = 1, (n-1)*.0375+.02
    def put(q, k, u0, u1, v): faces(COPPER, q, [(0, 1, 2, 3)], False, [[v]*3]*4, [strip_uv(k, *w) for w in ((u0, 0), (u1, 0), (u1, 1), (u0, 1))])
    for k in range(n):
        q = (k-(n-1)/2)*.075 if n > 1 else 0.; rows = [(p+w*(q-t), p+w*(q+t)) for p, w in zip(P_, turn)]; v = (1., 1.10, .92)[k]; at = e.random()
        for (a, b), (c, d) in zip(rows, rows[1:]): to = at+(c-a).length/3; put([a, c, c+up, a+up], skin, at, to, v); put([d, b, b+up, d+up], skin, to, at, v); put([a+up, c+up, d+up, b+up], 'edge', at, to, v); put([b, d, c, a], 'edge', at, to, v*.4); at = to
        for (a, b), w in ((rows[0], 1), (rows[-1], -1)): q = [b, a, a+up, b+up][::w]; faces(COPPER, q, [(0, 1, 2, 3)], False, [[v*1.2]*3]*4, [strip_uv('edge', 0, j) for j in (0, 1, 1, 0)])
    if not near() or not joints_: return
    for a, b, d, s in zip(P_, P_[1:], D, side):
        L = (b-a).length; m = int((L-.6)/joints_)
        for i in range(m): lap(a+d*(L*(i+.5)/m), d, h, n)
def lap(p, d, h=.28, n=3):
    """Where two lengths of bar are bolted together: a dark clamp round the bundle."""
    s = V((-d.y, d.x, 0)); w = (n-1)*.0375+.045; tint(1.); x = abs(d.x) > .5; a = .09
    for q in (-1, 1): c = p+s*q*w; u, v = (a, .016) if x else (.016, a); cu(c.x-u, c.x+u, c.y-v, c.y+v, p.z+.02, p.z+h-.02, .72)
    if near(): tint(.55, STEELP if G > 1 else None); [box(ZINC if G > 1 else IRON, p+s*q*(w+.025)+d*o+UP*z, (.04, .04, .04)) for q in (-1, 1) for o in (-.05, .05) for z in (.08, h-.08)]
def porcelain(p, h, r=.09, sheds=3, axis='Z'):
    """A ribbed insulator that stands on `p`."""
    big = h > .3; n = (11 if big else 8) if near() else 6; sheds = sheds if near() else max(1, sheds//2); prof = [(0, r*.75)]
    for i in range(sheds): a, b = h*i/sheds, h*(i+1)/sheds; prof += [(a+(b-a)*.30, r*.62), (a+(b-a)*.45, r*1.35), (a+(b-a)*.80, r*.66)] if big else [(a+(b-a)*.20, r*.70), (a+(b-a)*.5, r*1.35), (a+(b-a)*.85, r*.70)]
    c = lin(PORC[G])
    if far() or (h < .30 and not near()):
        with spot(p, axis): tint(.8, PORC[G]); return box(COAT, (0, 0, h/2), (r*1.8, r*1.8, h))
    with spot(p, axis): smooth(COAT, prof+[(h, r*.6)], n, lambda a, o, up: [x*(.62+.38*max(0, up)) for x in c]); tint(.9, PORC[G]); faces(COAT, [polar(r*.6, math.tau*i/6, h) for i in range(6)], [tuple(range(6))])
def motor_up(c, z, r, L, hue):
    """An upright finned motor under a dark fan cover, lighter than the one of plant_kit."""
    m = PAINT if hue != STEELP else ZINC; n = 16 if near() else 12
    with here(*c, z):
        tint(.9, hue); rev(m, [(0, r*1.2), (.07, r*1.2), (.09, r), (L, r)], n); tint(.75, DARKP); rev(PAINT, [(L, r*1.07), (L+.14, r*1.03), (L+.16, r*.96)], n); cover(L+.16, r*.96, DARKP, None, 10)
        if far(): return
        k = 12 if near() else 7; tint(1., hue); [box(m, polar(r*1.05, a, L*.51), (r*.17, .035, L*.84), a) for a in (math.tau*i/k for i in range(k))]; tint(.7, hue); box(m, (r*1.12, 0, L*.35), (r*.5, r*.62, r*.7))
def small_fan(x, y, z, r):
    """A small roof cooler: the dark ring, a hub and bright blades of plant_kit.fan, without the guard."""
    n = 20 if near() else 14
    with here(x, y, z):
        tint(.85, STEELP); rev(ZINC, [(0, r+.12), (.10, r+.08), (.30, r+.04), (.30, r-.02), (.05, r-.02)], n); cover(.05, r, '1c1d1d', None, 14); tint(.6, STEELP); rev(ZINC, [(.05, r*.24), (.25, r*.24)], 8); cover(.25, r*.24, '6b6b69', None, 8)
        for i in range(6 if not far() else 3): a = math.tau*i/(6 if not far() else 3); u, s = polar(1, a), polar(1, a+math.pi/2); tint(.95, STEELP); q = [u*q_+s*w*r+UP*(.18+w*.32*r) for q_, w in ((r*.2, -.15), (r-.05, -.26), (r-.05, .26), (r*.2, .15))]; faces(ZINC, q, [(0, 1, 2, 3)])
def seam(line, w=.05, hue='9ba1a3'):
    """A narrow strip where two materials meet: its face and its upper edge only."""
    if far(): return
    P_ = [V(p) for p in line]; q = [p for i, p in enumerate(P_) if (p-P_[i-1]).length > .004]; n = len(q); mid = sum(q, V((0, 0, 0)))/n; o = w*.5; out = []
    for i, p in enumerate(q):
        d = (q[(i+1) % n]-q[i-1]).normalized(); s = V((-d.y, d.x, 0)); s = s if s.dot(p-mid) > 0 else -s; out.append(p+s*o)
    turn = sum(a.x*b.y-b.x*a.y for a, b in ((u-mid, v-mid) for u, v in zip(q, q[1:]+q[:1]))) > 0; f = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i) for i in range(n)]
    tint(.80, hue); faces(STAINLESS, [p-UP*o for p in out]+[p+UP*o for p in out]+[p+UP*o for p in q], f if turn else [t[::-1] for t in f])
plant_kit.seam = seam      # `banded` draws with it too
def soft(x0, x1, y0, y1, cut, levels, m, hue, v=1., skin=None, c=.2, skip=(), seed=1):
    """The soft-edged body of liquid_reactor_builder; from half way off its bevels are too narrow to see and are left away."""
    if near(): return liquid.soft(x0, x1, y0, y1, cut, levels, m, hue, v, skin, c, skip, seed)
    rows = loft(x0, x1, y0, y1, cut, levels, m, hue, v, None if far() else skin, skip, seed); return rows[0], rows[-1]
def plates(y, z, v=1., seed=1, cut=None, fresh=False, only=False, w=None, over=None, x0=None, x1=None):
    """One rack: thin copper plates side by side, each under a copper rod that lies across the cell. One rod in two gets its current in the south, the next in the north; at its other end it stops
    6 cm before the bar of the other pole and lies on it in a porcelain shoe. `cut` hides what is below the liquor, `fresh` is the raised rack, `only` draws the rods alone, under a closed cover."""
    x0, x1, wide, OVER_ = x0 or X0, x1 or X1, w or W, over or OVER; e = random.Random(seed); step = (x1-x0-.56)/(N-1); lo = cut or z; hi = z+H; k = 1 if not far() or fresh or N < 10 else 2; t = .016 if not far() else .030 if k > 1 else .022; w = wide/2; END_ = END-(W-wide)/2
    for i in range(0, N, k):
        x = x0+.28+step*(i+(k-1)/2); s = (-1)**i; v_ = v*e.uniform(.84, 1.10); only or copper_plate(x, y, lo, hi, wide, t, fresh, v_, seed+i, (lo-z)/H, (NIP, NIP*2) if not far() else (0, 0), not cut)
        r = .030 if not far() else .045; a, b = (y-w-OVER_, y+END_) if s > 0 else (y-END_, y+w+OVER_); cu(x-r, x+r, a, b, hi-.025, hi+.05, v_, () if near() else (0,), 'rod')
        if not far(): tint(1., SHOE[G]); q = y+s*(END_+(w+OVER_-END_-.02)/2); box(COAT, (x, q, hi+.017), (.085, w+OVER_-END_+.06, .094))
# ------------------------------------------------------------------ cells
def trough(x0, x1, y0, y1, z0, z1, t, level, m, hue, inner=None, v=1., pale=1.):
    """An open cell: four walls one can look into, darker towards the liquor, with a pale crust where it stood higher."""
    out, in_ = lin(hue, v), lin(inner or hue, v); foot, crust = [q*.80 for q in out], blend(in_, lin('b9cfc6'), .35); R_ = lambda d, z: [(x0+d, y0+d, z), (x1-d, y0+d, z), (x1-d, y1-d, z), (x0+d, y1-d, z)]
    faces(m, R_(0, z0)+R_(0, z1), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [foot]*4+[out]*4); faces(m, R_(0, z1)+R_(t, z1), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [[min(1., q*1.06) for q in out]]*8)
    a = level+(z1-level)*.35; faces(m, R_(t, z1)+R_(t, a)+R_(t, level-.02), [(j*4+i, j*4+(i+1) % 4, j*4+4+(i+1) % 4, j*4+4+i) for j in (0, 1) for i in range(4)], False, [[q*.80 for q in in_]]*4+[crust]*4+[[q*.34 for q in in_]]*4); liquor(x0+t, x1-t, y0+t, y1-t, level, pale, inner or hue)
def rim(x0, x1, y0, y1, z0, z1, w, m, hue, v=1.):
    """A rim round an open cell, its four sides laid between each other."""
    tint(v, hue); [block(a, b, c, d, z0, z1, m) for a, b, c, d in ((x0, x1, y0, y0+w), (x0, x1, y1-w, y1), (x0, x0+w, y0+w, y1-w), (x1-w, x1, y0+w, y1-w))]
def contacts(a, b, x0=None, x1=None, east=False):
    """The two contact bars on the long rims of a cell, on porcelain, each with a strap up to one of the main bars. The one to the outer bar passes 10 cm under the inner one."""
    x0, x1 = x0 or X0, x1 or X1
    for y, x in ((a, XN), (b, XP)):
        far() or [(tint(.85, PORC[G]), box(COAT, (q, y, RIM+.015), (.12, .08, .03))) for q in ((x0+.30, (x0+x1)/2, x1-.25) if near() else (x0+.30, x1-.25))]
        u, v = (x-.05, x1-.12) if east else (x0+.12, x+.05); cu(u, v, y-.045, y+.045, RIM+.03, RIM+.10, 1.05); cu(x-.05, x+.05, y-.045, y+.045, RIM+.10, BZ, .95, (0, 1))
def stand(x, y, at, along='y', m=None, z=None):
    """One post with a short beam that carries main bars on porcelain. `at` lists the places of the bars on the beam."""
    m = RUST if G == 1 else METAL; tint(.62) if G == 1 else frame(.8); z = z or BZ; lo, hi = min(at)-.13, max(at)+.13; hi = max(hi, x+.05) if along == 'x' else hi; bar(m, (x, y, T), (x, y, z-.26), .08); far() or box(m, (x, y, T+.02), (.18, .18, .04)); bar(m, *(((x, lo, z-.215), (x, hi, z-.215)) if along == 'y' else ((lo, y, z-.215), (hi, y, z-.215))), .09)
    [porcelain((x, q, z-.17) if along == 'y' else (q, y, z-.17), .17, .085, 2) for q in at]
def shield(*q):
    """A board of insulating sheet between a bare bar and the steel beside it."""
    tint(1., INSU); block(*q, COAT)
def mainbars():
    """From the machine that makes the current along the south edge. Plus is the outer bar, minus the inner one; both go north beside the copper row. Plus goes on to the south ends of the hydrogen cells,
    minus goes round behind the row to their north ends."""
    if G == 1: return mainbars1()
    xs = 3.44; ye = Y1-.05 if G == 2 else 12.6; end = CELLS[-1]+.33
    if G == 2: busbar([(xs, YP, BZ), (8.2, YP, BZ)]); busbar([(8.8, YP, BZ), (end, YP, BZ)], joints_=0)      # the switch of the hydrogen cell closes the gap
    else: busbar([(xs, YP, BZ), (end, YP, BZ)])
    busbar([(xs, YM, BZ), (XN, YM, BZ), (XN, YN, BZ), (end, YN, BZ)]); busbar([(XP, YP+.092, BZ), (XP, ye, BZ)], ends=0, joints_=2.6); cu(XP-.10, XP+.10, YP-.11, YP+.34, BZ+.28, BZ+.30, .8); near() and (tint(.5, STEELP), [box(ZINC, (XP+q, y, BZ+.31), (.04, .04, .03)) for q in (-.06, .06) for y in (YP-.05, YP+.05, YP+.18, YP+.28)])
    [stand(x, (YP+YM)/2, (YP, YM)) for x in (4.0, 5.5, 6.55)]; [stand(x, YP, (YP,)) for x in ((7.75, 9.55) if G == 2 else (7.75, 9.73))]; [stand((XN+XP)/2, y, (XN, XP), 'x') for y in (2.6, CY[1], CY[3], CY[5]-.02)]; stand((XN+XP)/2, 12.45, (XN,), 'x'); [stand(x, YN, (YN,)) for x in ((8.0, 9.35) if G == 2 else (7.93, 9.45))]
    for y in POSTS:      # where a bar passes close to a column of the runway
        if y < 12.7: shield(XE-.16, XE-.135, y-.24, y+.24, BZ-.10, BZ+.42); frame(.7); far() or [bar(METAL, (XE-.14, q, BZ+.38), (XE-.09, q, BZ+.38), .04) for q in (y-.08, y+.08)]
    for c in CELLS: terminal(c, YP+.094, YA, 1); terminal(c, YN-.094, YB, -1)
def terminal(c, y, face, s):
    """The current of a hydrogen cell: five flat straps from the bar to a pad in the middle of the end plate, which sits in a ring of porcelain and touches no steel."""
    a = face-s*.13; b = face-s*.17; k = lambda p, q: (min(p, q), max(p, q)); [cu(c+q-.022, c+q+.022, *k(y, b), BZ+.02, BZ+.26, (1., .9, 1.08, .94, 1.04)[i]) for i, q in enumerate((-.24, -.12, 0, .12, .24)) if not far() or i % 2 == 0]
    cu(c-.31, c+.31, *k(a, b), BZ-.16, BZ+.29, .9); near() and (tint(.5, STEELP), [box(ZINC, (c+p, b-s*.012, BZ+q), (.05, .03, .05)) for p in (-.24, 0, .24) for q in (-.09,)])
def mainbars1():
    """Out of the generator's box, plus on the outside and minus inside, along the south edge and north between the two rows of vats. Plus has a short branch to the western plate of the improvised
    hydrogen cell; minus climbs over the plus bar and goes round to its eastern plate."""
    p, m, y, ye = 2.90, 3.20, 2.35, 12.2; a, b, yc, zt = 7.75, 10.95, 2.0, 2.95; k = (-.075, 0, .075) if not far() else (0,)
    for x in (p, m): [cu(x+q-.019, x+q+.019, y-.09, y+.09, 1.79, BZ+.01, 1.+q) for q in k]
    busbar([(p, y, BZ), (p, YP, BZ), (XP, YP, BZ), (XP, ye, BZ)]); busbar([(m, y, BZ), (m, YM, BZ), (XN, YM, BZ), (XN, ye, BZ)])
    [stand(x, (YP+YM)/2, (YP, YM)) for x in (4.0, 5.5, 6.55)]; [stand((XN+XP)/2, q, (XN, XP), 'x') for q in (2.6, 5.34, 7.47, 9.61, 11.72)]
    busbar([(XP+.094, yc, BZ), (a-.11, yc, BZ)], ends=0, joints_=0); cu(XP-.10, XP+.30, yc-.11, yc+.11, BZ+.28, BZ+.30, .85); near() and (tint(.5), [box(IRON, (XP+q, yc+s*.06, BZ+.31), (.04, .04, .03)) for q in (-.06, .06, .22) for s in (-1, 1)])
    y = 3.25; [cu(XN+q-.019, XN+q+.019, y-.09, y+.09, BZ+.27, zt+.27, 1.+q) for q in k]; busbar([(XN-.02, y, zt), (11.25, y, zt), (11.25, yc, zt)]); [cu(11.25+q-.019, 11.25+q+.019, yc-.09, yc+.09, BZ, zt+.01, 1.+q) for q in k]; busbar([(11.25+.094, yc, BZ), (b+.11, yc, BZ)], ends=0, joints_=0)
    for x in (7.80, 11.25): con.beam((x, y, T), (x, y, zt-.27), .13, None, .85); porcelain((x, y, zt-.27), .27, .085, 2)
    for x, s in ((a, -1), (b, 1)):
        tint(1., '4a3b33'); block(*sorted((x, x+s*.07)), yc-.32, yc+.32, BZ-.16, BZ+.34, COAT); cu(*sorted((x+s*.07, x+s*.11)), yc-.25, yc+.25, BZ-.09, BZ+.30, .95); near() and (tint(.5), [box(IRON, (x+s*.12, yc+u, h), (.03, .05, .05)) for u in (-.19, .19) for h in (BZ-.04, BZ+.25)])
def blind(p, d, r, hue=None):
    """The closed end of a pipe: a flange with a flat plate on it."""
    ring_joint([(V(p), d)], r, hue or PIPE)
    with spot(V(p)+V(d).normalized()*(.07 if r > .12 else .02), d): far() or cover(.03, r*1.5, '6e6d6a' if G > 1 else '6d5445')
def ring_joint(ps, r, hue=None):
    """liquid_reactor_builder.joints for the thin pipes: one broad flange instead of two."""
    if r > .12: return joints(ps, r, hue)
    near() and [collar(V(p), V(d).normalized(), r, hue or (SEAM if G == 1 else PIPEH), 1.55, .055) for p, d in ps]
# ------------------------------------------------------------------ pipes that every grade has
def cock(p, d, r, hue=None):
    """A small valve in a branch, with its hand wheel on top."""
    if far(): return
    p, d = V(p), V(d); tint(.75, DARKP) if G > 1 else tint(.55); m = PAINT if G > 1 else RUST; box(m, p, (.16 if d.x else r*2.7, r*2.7 if d.x else .16, r*2.7)); bar(m, p, p+UP*(r+.13), .035)
    with spot(p+UP*(r+.14), 'Z'): tint(1., {1: '6b3f38', 2: '2b3134', 3: 'd8d6cf'}[G]); rev(PAINT if G < 3 else COAT, [(-.012, .02), (-.012, .085), (.012, .085), (.012, .02)], 12)
cock = liquid.fitting(cock)
def feedline(way, more=()):
    """The feed runs low under the raised walk and has a branch with a valve to the west side of every cell; what is used falls into the drain on their east side, which flows north to the liquor tank."""
    q = .06; r = .10; z = FEEDZ; run([*way, (FEEDX, FY, z), (FEEDX, CY[0]-.16, z)], r, PIPE, (True, False), .22); blind((FEEDX, CY[0]-.16, z), (0, -1, 0), r)
    for y in CY: pipe([(FEEDX+r-.01, y, z), (X0+.03, y, z)], q, PIPE, ends=False); cock((4.2, y, z), (1, 0, 0), q); ring_joint([((FEEDX, y+.30, z), (0, 1, 0))], r, PIPE) if y in CY[::2] else None; pipe([(X1-.03, y+.22, .66), (DRAINX, y+.22, .66), (DRAINX, y+.22, DRAIN+.06)], q, PIPE, ends=False, bend=.11)
    run([(DRAINX, CY[0]-.10, DRAIN), *more], .10, PIPE, (False, True), .24); ring_joint([((DRAINX, y, DRAIN), (0, 1, 0)) for y in (*((CY[0]-.05, CY[2]-.2) if G < 3 else ()), 12.95)], .10, PIPE)
def headers(z, r, hue, h, o):
    """Both gases go west under the raised rack to the washers: hydrogen to the eastern one, the other gas along y 13 to the western one. `h` and `o` are the ways from the drums."""
    w1, w2, w = WASH; run([*h, (w2+w-.06, 13.9, z)], r, hue, (True, True), .32, every=4.); run([*o, (GAPX, 13.0, z), (GAPX, 13.9, z), (w1+w-.06, 13.9, z)], r-.01, hue, (True, False), .28, every=4.); m = RUST if G == 1 else METAL
    old(.6) if G == 1 else frame(.75); bar(m, (5.2, 13.45, T), (5.2, 13.45, z-r-.10), .10); bar(m, (5.2, 12.84, z-r-.045), (5.2, 14.06, z-r-.045), .09); far() or box(m, (5.2, 13.45, T+.03), (.26, .26, .06))
def ribs(r, L, gold, sides, skip=()):
    """The pack of a hydrogen cell round the local z axis, from 0 to L: thick round ribs in one turned shape each, with deep dark grooves between them. With `gold` every fourth one is broader, prouder and
    of gold-coloured metal. `skip` lists the pieces (from, to) where a thick plate takes their place."""
    core = r-.17; n = round((L-.5)/.3); p = (L-.5)/n; k_ = 1 if not far() else 2; w = lin('2c3134'); smooth(PAINT, [(.19, core), (L-.19, core)], sides, lambda a, o, up: w); last = -1
    for k in range(0, n+1, k_):
        g_ = gold and (k//k_) % 4 == 2; z = .25+p*k+(p/2 if k_ == 2 and k < n else 0); t = p*k_*(.36 if g_ else .30); q = r+(.03 if g_ else 0)
        if any(z+t > a-.02 and z-t < b+.02 for a, b in skip): continue
        v = (1.22 if g_ else (1.10, .86)[k//k_ % 2]) if gold else (1.0, .80)[k//k_ % 2]
        prof = ([(z-t, core), (z-t, q-.028), (z-t*.35, q), (z+t*.35, q), (z+t, q-.028), (z+t, core)] if g_ else [(z-t, core), (z-t, q-.03), (z, q+.004), (z+t, q-.03), (z+t, core)]) if near() else [(z-t*1.15, core), (z-t*.8, q), (z+t*.8, q), (z+t*1.15, core)]
        bright(prof, GOLD if g_ else None, v, sides)
def hydrogen_cell(c):
    """The hydrogen cell: a pack of ribbed plates, 12 m long and 2 m across, pressed together by long rods between two heavy bolted end plates. It lies on saddles that stand on porcelain. Lye enters
    through a thick plate from below, both gases leave through another one above."""
    r, L = 1., YB-YA; gold = G == 3; rods = 16 if gold else 12; sides = (36 if G == 2 else 32) if near() else 30 if not far() else 24; plate_ = (lambda pr, v=1.: lid(pr, WHITE, sides, v)) if gold else (lambda pr, v=1.: smooth(METAL, pr, sides, lambda a, o, up: [q*v*.92 for q in lin(FRAME)])); a, b = LYE-YA, GASOUT-YA; R = r+(.065 if gold else .08)
    with spot((c, YA, ZC), 'Y'):
        ribs(r, L, gold, sides, ((a-.10, a+.10), (b-.14, b+.14)))
        for u, v in ((a-.10, a+.10), (b-.14, b+.14)): plate_([(u, r-.17), (u, r+.03), (u+.02, r+.045), (v-.02, r+.045), (v, r+.03), (v, r-.17)], .95)
        end = [(-.05, .43), (-.05, .70), (0, .72), (0, R-.03), (.03, R), (.20, R), (.20, r-.18)] if near() else [(-.03, .43), (0, .72), (0, R), (.20, R), (.20, r-.18)]; plate_(end); plate_([(L-z, q) for z, q in end[::-1]])
        for z, s in ((0, -1), (L, 1)):
            if gold: bright([(z-.045, .43), (z-.075, .43), (z-.075, .56), (z-.045, .56)] if s < 0 else [(z+.045, .56), (z+.075, .56), (z+.075, .43), (z+.045, .43)], GOLD, 1.25, 36)
            tint(1., PORC[G]); q = [(-.13, .01), (-.13, .36), (-.11, .39), (-.06, .43), (-.03, .43)]; q = q if s < 0 else [(-h, o) for h, o in q[::-1]]; rev(COAT, [(z+h, o) for h, o in q], 28)
            if near(): tint(.55, STEELP); [cyl_nut(polar(r+.035, math.tau*(i+.5)/rods, z+s*.045), .052, .09) for i in range(rods)]; tint(.62, STEELP); bolts(z+s*.012, .84, 20, .05)
            elif not far(): tint(.55, STEELP); [box(ZINC, polar(r+.035, math.tau*(i+.5)/rods, z+s*.045), (.09, .09, .09)) for i in range(rods)]
        for i in range(rods):
            p = polar(r+.035, math.tau*(i+.5)/rods)
            if far() and i % 2: continue
            tint(.78, STEELP); bar(ZINC, p+UP*-.10, p+UP*(L+.10), .042 if not far() else .06)
    for y in (2.6, 5.0, 7.4, 9.8, 12.2):      # foot of concrete, porcelain, saddle; pads of insulating sheet between the rods
        tint(.68); block(c-.66, c+.66, y-.17, y+.17, T, .42, CON); [porcelain((c+s*.44, y, .42), .28, .10, 3 if G == 2 else 2) for s in (-1, 1)]; saddle_(c, y, .70, ZC, r+.075, .64, .13, .11)
        if near(): tint(.85, '55534f'); [g.hexa(COAT, [V((c+q*math.cos(e), y+o, ZC+q*math.sin(e))) for o in (-.12, .12) for q, e in ((r-.03, m-d), (r+.08, m-d), (r+.08, m+d), (r-.03, m+d))]) for m, d in ((-math.pi/2+(math.tau/rods)*k, math.tau/rods*.30) for k in (-1, 0, 1))]
def cyl_nut(p, r, h):
    """A hexagon nut on the local z axis, its middle at `p`."""
    faces(ZINC, [V(p)+V((r*math.cos(math.tau*i/6), r*math.sin(math.tau*i/6), s*h/2)) for s in (-1, 1) for i in range(6)], [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]+[tuple(range(6, 12)), tuple(range(5, -1, -1))])
def weathered(hue, seed, rust=1.):
    """Old paint on something turned: every stretch of its edge has lost another share of it."""
    e = random.Random(seed); n = 24; k = [min(.92, e.random()**2.2*1.15*rust) for _ in range(n)]; c = lin(hue, e.uniform(.85, 1.05))
    return lambda a, o, up: blend(c, con.STAIN, min(.95, k[int(a/math.tau*n) % n]+(.30 if o < .5 else 0.)))
def hydrogen1():
    """The hydrogen cell that somebody made: fourteen boiler lids and wheel rims of many colours with rubber between them, clamped between two old plates by threaded rods, on timber. Its two gases bubble
    through old milk churns on a shelf."""
    z = 1.75; a, b, y = 7.75, 10.95, 2.; e = random.Random(12); sides = 32 if near() else 28 if not far() else 24; F = con.FADE
    with spot((a, y, z), 'X'):
        L = b-a; w = lin('2a2826'); smooth(PAINT, [(.12, .63), (L-.12, .63)], sides, lambda a_, o, up: w); n = 14
        for k in range(n):
            q = .34+(L-.68)*k/(n-1); r = (.80, .72, .84, .75)[k % 4]; t = .066; hue = ('5d4a40', F[1], 'a3a7a6', F[2], F[0], F[4], '8a8d8b', F[5], F[1], F[7], F[2], '5d4a40', F[4], F[0])[k]
            prof = [(q-t, .60), (q-t, r-.015), (q-t*.55, r), (q-t*.25, r-.05), (q+t*.25, r-.05), (q+t*.55, r), (q+t, r-.015), (q+t, .60)] if k % 2 else [(q-t, .60), (q-t*.95, r-.045), (q-t*.4, r), (q+t*.4, r), (q+t*.95, r-.045), (q+t, .60)]      # rims with a groove, lids with a round edge
            smooth(PAINT if 'a' != hue[0] and hue[0] != '8' else ZINC, prof if near() else [(q-t, .60), (q-t, r-.01), (q+t, r-.01), (q+t, .60)], sides, weathered(hue, 70+k))
    for x0, x1, s, hues, i in ((a, a+.16, -1, (F[3], F[5]), 0), (b-.16, b, 1, (F[5], F[7]), 1)):
        old(.55); block(x0, x1, y-.95, y+.95, z-.90, z+.90, RUST); x = x0-.008 if s < 0 else x1+.008; h = 1.78
        plated1((x, y-s*.94, z-.89), (0, s*1.88, 0), (0, 0, h), 2, 2, hues, 31+i); old(.6); [block(*sorted((x, x+s*.055)), y+u-.05, y+u+.05, z-.89, z+.96, RUST) for u in (-.55, .55)]; near() and [box(RUST, (x+s*.065, y+u, z+v), (.03, .06, .06)) for u in (-.55, .55) for v in (-.75, -.3, .3, .75)]
    for u, v in ((-.80, -.80), (-.80, .80), (.80, -.80), (.80, .80), (-.895, 0), (.895, 0)):
        tint(.70, '8f8a84'); bar(ZINC, (a-.20, y+u, z+v), (b+.20, y+u, z+v), .055 if not far() else .07)
        for x, s in ((a, -1), (b, 1)):
            with spot((x, y+u, z+v), 'X' if s > 0 else '-X'): tint(1., PORC[1]); near() and rev(COAT, [(0, .085), (.05, .085), (.05, 0)], 10); old(.62); far() or (cyl_nut((0, 0, .085), .072, .07) if near() else box(RUST, (0, 0, .07), (.12, .12, .10)))
    for x in (a+.09, 9.35, b-.09): [con.beam((x, y-1.05, h), (x, y+1.05, h), .30, .345, e.uniform(.72, .95), e) for h in (T+.175, T+.525)]
    [con.beam((9.35, y+s*.26, .88), (9.35, y+s*.60, .93), .24, .09, .9, e) for s in (-1, 1)]
    # The shelf with the two churns, and a pipe up to each of them.
    X, Y = (8.95, 10.75), (3.75, 4.45); [con.beam((x, q, T), (x, q, 2.44), .13, None, .85, e) for x in X for q in Y]; [con.beam((X[0]-.14, q, 2.49), (X[1]+.14, q, 2.49), .10, .10, .9, e) for q in Y]; far() or [con.beam((x, q, 1.75), (x+s*.55, q, 2.42), .08, None, .85, e) for x, s in ((X[0], 1), (X[1], -1)) for q in Y]; far() or con.beam((X[0], Y[1], .45), (X[1], Y[1], 1.5), .07, None, .8, e)
    k = 10 if not far() else 3; [con.plank(8.80+2.1*(i+.03)/k, 8.80+2.1*(i+.97)/k, 3.65+e.uniform(-.03, .02), 4.55+e.uniform(-.02, .03), 2.54, 2.60, 'y', e.uniform(.75, 1.2), e) for i in range(k)]
    for cx_, hue, i in ((9.3, 'a3a7a6', 0), (10.35, F[1], 1)):
        with here(cx_, 4.1):
            smooth(ZINC if i == 0 else PAINT, [(2.60, .30), (2.63, .32), (3.33, .32), (3.42, .295), (3.58, .185), (3.72, .175)], 24 if near() else 16, weathered(hue, 90+i, .7)); old(.55); rev(RUST, [(3.70, .22), (3.77, .22), (3.80, .19), (3.80, 0)], 20); [con.band(.32, q, .055, .025, None, 24) for q in (2.72, 3.24)]
            near() and [(bar(RUST, (s*.31, -.09, 3.30), (s*.40, -.09, 3.48), .03), bar(RUST, (s*.31, .09, 3.30), (s*.40, .09, 3.48), .03), bar(RUST, (s*.40, -.10, 3.48), (s*.40, .10, 3.48), .03)) for s in (-1, 1)]
        old(.55); block(cx_-.12, cx_+.12, y-.13, y+.13, z+.66, z+.92, RUST); h = F[5]; q = .06; pipe([(cx_, y, z+.90), (cx_, y, 3.66), (cx_, 3.56, 3.66), (cx_, 3.56, 3.02), (cx_, 3.80, 3.02)], q, h, bend=.13, ends=False); ring_joint([((cx_, y, z+1.0), UP), ((cx_, 2.9, 3.66), (0, 1, 0)), ((cx_, 3.74, 3.02), (0, 1, 0))], q, h)
    [drum1(*q) for q in ((8.10, 5.30, 4, 1), (8.80, 5.38, 1, 2), (9.62, 5.22, 6, 3), (10.32, 5.36, 2, 4))]
def board1():
    """The switchboard: slate on timber with two double knife switches of copper and a meter. The left one hangs on the plus bar, the right one on the minus bar."""
    e = random.Random(15); x0, x1 = 7.42, 8.74; y = 3.98; [con.beam((q, y, T), (q, y, 2.14), .13, None, .85, e) for q in (x0+.07, x1-.07)]; far() or [con.beam((q, y+.05, 1.70), (q, y+.55, .25), .08, None, .8, e) for q in (x0+.07, x1-.07)]; f = y-.13; tint(1., '34373a'); block(x0, x1, f, f+.06, .74, 2.08, COAT); old(.55); [block(x0-.03, x1+.03, f-.01, f+.07, *q, RUST) for q in ((2.08, 2.13), (.69, .74))]
    for q in (7.60, 7.84, 8.32, 8.56):
        for h in (1.02, 1.76): cu(q-.05, q+.05, f-.105, f, h, h+.10, 1.)
        cu(q-.022, q+.022, f-.14, f-.09, 1.00, 1.90, 1., (), 'rod')
    for a, b, hue in ((7.51, 7.93, con.FADE[2]), (8.23, 8.65, con.FADE[4])):      # tin boxes over the contacts, which spark: the first gas churn stands only a metre away
        tint(.85, hue); block(a, b, f-.20, f-.004, .95, 1.85, COAT); old(.55); far() or [block(a-.012, b+.012, f-.212, f-.002, *q, RUST) for q in ((1.83, 1.87), (.93, .97))]; near() and [box(RUST, ((a+b)/2, f-.205, 1.10+.07*i), (.26, .012, .025)) for i in range(4)]
    tint(.45, '4a3a30'); [bar(PAINT, (a, f-.14, 1.93), (b, f-.14, 1.93), .05) for a, b in ((7.54, 7.90), (8.26, 8.62))]; gauge((8.08, f, 1.42), '-Y', .12); near() and gauge((8.08, f, 1.80), '-Y', .07)
    y = 3.60; q = 7.72; cu(q-.17, q+.17, f-.045, f, 1.87, 2.04, .9); cu(q-.05, q+.05, y-.022, f-.02, 2.0, 2.04, .95); cu(q-.05, q+.05, y-.022, y+.022, 2.0, BZ+.14, .95); cu(XP+.094, q+.05, y-.022, y+.022, BZ+.04, BZ+.14, 1.05)
    q = 8.44; cu(q-.17, q+.17, f-.045, f, 1.87, 2.04, .9); cu(q-.05, q+.05, y-.022, f-.02, 2.0, 2.04, .95); cu(q-.05, q+.05, y-.022, y+.022, 2.0, 3.06, .95); cu(q-.05, q+.05, 3.344, y+.022, 3.02, 3.06, 1.05)
def saddle_(x, y, z0, zc, r, half, t, rim_, a=62, m=None, paint=None):
    """A saddle from a level foot at `z0` up to the round underside of something that lies along y. It holds it `a` degrees to each side."""
    k = 8 if near() else 5 if not far() else 2; A_ = [math.radians(-90-a+2*a*i/k) for i in range(k+1)]; at = lambda q, e: (x+q*math.cos(e), zc+q*math.sin(e)); low = at(r+rim_, A_[-1])
    if paint: paint()
    elif G == 3: tint(.97, WHITE)
    else: frame(.85)
    slab_(m or (COAT if G == 3 else METAL), [(x-half, z0), (x+half, z0), (x+half, z0+(low[1]-z0)*.35), low, *[at(r, e) for e in A_[::-1]], (2*x-low[0], low[1]), (x-half, z0+(low[1]-z0)*.35)], y-t, y+t)
def gasdrum(x, y0, y1, z, r, hoop, hue=None):
    """The drum over a hydrogen cell in which gas and lye part. A safety valve and a level gauge on each."""
    h = r*.46; L = y1-y0; arc = [(h*(1-math.sin(t*math.pi/10)), max(.01, r*math.cos(t*math.pi/10))) for t in range(6)]
    with spot((x, y0, z), 'Y'):
        lid(arc[::-1]+[(L-q, o) for q, o in arc], hue or CREAM, 28)
        for q in ((.30, 1.25, L-1.25, L-.30) if not far() else (1.25, L-1.25)): (tint(1.25, GOLD) if hoop == GOLD else frame(.8)); ribbon(r, q, .035, .035, STAINLESS if hoop == GOLD else METAL, None, 28)
    small_relief((x, y0+.75, z+r-.02), math.pi/2*(1 if x < 10 else -1), .5)
    if near(): tint(.75, STEELP); s = 1 if G == 3 or x > 10.5 else -1; [bar(ZINC, (x+s*(r-.05), y0+1.9, z+q), (x+s*(r+.10), y0+1.9, z+q), .045) for q in (-.16, .16)]; bar(PAINT, (x+s*(r+.09), y0+1.9, z-.22), (x+s*(r+.09), y0+1.9, z+.22), .035) if tint(1., 'b9d3d0') is None else None
def portal(xs, ys, z, drums, r, zc):
    """The steel frame that carries the gas drums over the cells: it touches nothing of them. At G3 its posts are flat, so that they fit beside and between the two cells."""
    a, b = (.055, .055) if G == 2 else (.03, .10)
    for y in ys:
        for x in xs: frame(.8); block(x-a, x+a, y-b, y+b, T, z, METAL); far() or (block(x-a-.035, x+a+.035, y-.17, y+.17, T, T+.06, METAL), near() and [box(IRON, (x, y+s*.135, T+.08), (.05, .05, .04)) for s in (-1, 1)])
        frame(.8); block(min(xs)-a, max(xs)+a, y-.06, y+.06, z, z+.15, METAL); [saddle_(x, y, z+.15, zc, r+.005, .22, .055, .05, 48) for x in drums]
        if G == 2 and not far(): frame(.7); [bar(METAL, (x, y, z-.42), (x+s*.42, y, z), .06) for x, s in ((min(xs), 1), (max(xs), -1))]
def riser(x, y, z0, z1, r, c):
    """From the thick outlet plate straight up into a drum: a flat boss on the round plate, a flange, the pipe."""
    hi = boss_(x, y, c); pipe([(x, y, hi-.02), (x, y, z1)], r, STEELP, ends=False); ring_joint([((x, y, hi+.07), UP), ((x, y, z1-.16), UP)], r, STEELP); return hi
def lye3():
    """Under the cells: the cooler for the lye and a low cased unit with filters, softeners and two pumps, from which a short pipe rises into each cell. Feed water cools the lye first and joins it inside the unit."""
    z = .62; y = 9.0; exchanger((8.02, y, z), 3.30, .235); [(tint(.68), block(x-.12, x+.12, y-.26, y+.26, T, .30, CON), saddle_x(x, y, .30, z, .24)) for x in (8.86, 10.45)]
    x0, x1, y0, y1 = 7.95, 11.42, 5.26, 7.14; soft(x0+.05, x1-.05, y0+.05, y1-.05, .12, [(T, 0), (.30, 0)], STAINLESS, INOX, 1., None, .04); n_ = ('top', 'foot'); L = lambda p, q, m, hue, o=0.: soft(x0-o, x1+o, y0-o, y1+o, .14, [(p, 0), (q, 0)], m, hue, 1., None, .05, n_); soft(x0, x1, y0, y1, .14, [(.30, 0), (.50, 0)], COAT, WHITE, 1., None, .05); L(.50, .80, COAT, '1c2326', -.015); soft(x0, x1, y0, y1, .14, [(.80, 0), (1.02, 0), (1.10, .08)], COAT, WHITE, 1., None, .05)
    tint(.8, STEELP); far() or [block(x1-.017, x1-.003, y_, y_+.03, .50, .80, ZINC) for y_ in (5.7, 6.2, 6.7)]
    for c in CELLS: pipe([(c, LYE, 1.06), (c, LYE, ZC-1.03)], .09, STEELP, ends=False); ring_joint([((c, LYE, 1.175), UP)], .09, STEELP)
    q = .08; pipe([(9.45, y-.215, z), (9.45, y1-.03, z)], q, STEELP, ends=False); ring_joint([((9.45, 7.9, z), (0, 1, 0))], q, STEELP); q = .06; pipe([(11.30, y, z), (11.56, y, z), (11.56, 6.4, z), (x1-.05, 6.4, z)], q, PIPE, bend=.11, ends=False); ring_joint([((11.56, 7.9, z), (0, 1, 0))], q, PIPE)
    pipe([(FEEDX, CY[0]-.24, FEEDZ), (FEEDX, 3.07, FEEDZ), (7.74, 3.07, FEEDZ), (7.74, y, FEEDZ), (8.04, y, FEEDZ)], q, PIPE, bend=.14, ends=False); ring_joint([((5.4, 3.07, FEEDZ), (1, 0, 0)), ((7.74, 4.6, FEEDZ), (0, 1, 0)), ((7.74, 7.4, FEEDZ), (0, 1, 0))], q, PIPE); cock((FEEDX, 3.40, FEEDZ), (0, 1, 0), q); [prop(*p, T, FEEDZ-q, .07) for p in ((7.74, 3.9), (7.74, 6.2))]
def saddle_x(x, y, z0, zc, r):
    """A low saddle under something that lies along x."""
    A_ = [math.radians(-90-55+110*i/5) for i in range(6)]; tint(.85, STEELP); slab_(ZINC, [(y-.22, z0), (y+.22, z0), *[(y+r*math.cos(e), zc+r*math.sin(e)) for e in A_[::-1]]], x-.06, x+.06, 'X')
def washer_drains():
    """Each washer has a drain of its own with a bend that stays full of water; both fall into the drain of the cells."""
    q = .06; z = .80; w1, w2, w = WASH; m = GAPX; pipe([(w2+w-.04, 13.9, 1.3), (4.02, 13.9, 1.3), (4.02, 13.9, .36), (4.36, 13.9, .36), (4.36, 13.9, z), (DRAINX, 13.9, z), (DRAINX, 13.9, DRAIN+.08)], q, STEELP, bend=.13, ends=False); y, za, zb = (14.72, .56, z) if G == 2 else (14.75, 1.02, 1.02)      # at G3 it passes between washer and drying column
    pipe([(w1+w-.04, 13.9, 1.3), (m, 13.9, 1.3), (m, 13.9, .44), (m, y, .44), (m, y, za), (4.15, y, za), (4.15, 14.10, za), (4.15, 14.10, zb), (DRAINX, 14.10, zb), (DRAINX, 14.10, DRAIN+.08)], q, STEELP, bend=.12, ends=False); ring_joint([((3.62, 13.9, 1.3), (1, 0, 0)), ((w1+w+.07, 13.9, 1.3), (1, 0, 0)), ((5.6, 13.9, z), (1, 0, 0)), ((5.6, 14.10, zb), (1, 0, 0))], q, STEELP); frame(.7); far() or bar(METAL, (4.36, 14.0, T), (4.36, 14.0, z-.06), .05)
def stair(x0, x1, foot, top, z, n, hue, m=PAINT):
    """A short stair from the slab at `foot` to a walk at height `z` that begins at `top`; its stringers stand on the slab."""
    s = 1 if top > foot else -1; tint(.75, hue); h = (z-T)/(n+1); d = (top-foot)/n; [bar(m, (x, foot-s*.02, T+.03), (x, top, z-.10), .05, .16) for x in (x0+.03, x1-.03)]; tint(.95, '4b5153' if G == 2 else '7e7c79'); [block(x0+.05, x1-.05, *sorted((foot+d*i, foot+d*(i+1)-s*.03)), T+h*(i+1)-.045, T+h*(i+1), PAINT) for i in range(n)]
def hood(x0, x1, y0, y1):
    """A board of insulating sheet on pegs of porcelain over the bare bars, where a pipe crosses above them."""
    z = BZ+.32; tint(1., INSU); block(x0, x1, y0, y1, z, z+.02, COAT)
    if not far(): tint(1., PORC[G]); [box(COAT, (x, y, BZ+.30), (.05, .05, .042)) for x in ((x0+x1)/2-.075, (x0+x1)/2+.075) for y in ((y0+y1)/2-.075, (y0+y1)/2+.075)]
# ------------------------------------------------------------------ the crane's load, which every grade has
def load():
    """The raised rack under its spreader. Origin: the middle of the plates at their foot. Everything of it stands above the rods, so that it goes into a cell with them."""
    t = H; dark, m = ('4a4038', RUST) if G == 1 else ('3f4040', METAL); w = .40; far_ = far()
    with here(-HX, 0):
        plates(0., 0., 1., seed=5, fresh=True)
        for s in (-1, 1):                              # two rails lie over the rods, a clamp grips every one of them
            tint(.8, dark); m == RUST and tint(.55); bar(m, (X0+.10, s*w, t+.17), (X1-.10, s*w, t+.17), .07, .08)
            if not far_: tint(1., YELLOW if G == 3 else '6b6a66' if G == 2 else RUBBER); [box(COAT, (X0+.28+(X1-X0-.56)*i/(N-1), s*w, t+.088), (.075, .09, .075)) for i in range(N)]      # clamps of hard rubber: the steel must not join the rods
        tint(.95, dark); m == RUST and tint(.62); [bar(m, (x, -w-.04, t+.25), (x, w+.04, t+.25), .09, .09) for x in (X0+.35, HX, X1-.35)]
    zs = t+.36
    if G == 1: con.beam((-1.16, 0, zs), (1.16, 0, zs), .16, .15, 1.1); tint(.6); far_ or [box(RUST, (x, 0, zs), (.07, .20, .19)) for x in (-.88, 0, .88)]
    else: tint(.95, dark); ibeam(METAL, (-1.15, 0, zs), (1.15, 0, zs), .16, .16, .03) if G == 2 else box(METAL, (0, 0, zs), (1.5, .42, .15))
    if G == 3: return gripper(zs+.075)
    tint(.35, '3a3d3f'); far_ or [bar(PAINT, (s*.80, 0, zs+.08), (s*.07, 0, t+.80), .035) for s in (-1, 1)]; far_ or [box(PAINT, (s*.80, 0, zs+.09), (.10, .10, .08)) for s in (-1, 1)]
    # the hook block
    if G == 1: tint(.55); box(RUST, (0, 0, t+.92), (.26, .16, .26)); far_ or [cyl((0, s*.095-.02, t+.94), 'Y', .10, .04, '4a4038', RUST) for s in (-1, 1)]; tint(.5); bar(IRON, (0, 0, t+.72), (0, 0, t+.80), .07)
    else: tint(1., YELLOW); box(COAT, (0, 0, t+.93), (.30, .22, .28)); tint(.85, YELLOW); far_ or box(COAT, (0, 0, t+1.075), (.36, .14, .05)); tint(.6, '3a3d3f'); bar(PAINT, (0, 0, t+.70), (0, 0, t+.80), .08)
def rope():
    """The ropes, as long as they are when the rack hangs high: the game stretches them. They leave the drum at its side. Origin: the drum's axis."""
    L = DRUM-(HANG+H+1.05); q = .205 if G == 1 else .215; tint(.42, '3a3d3f'); [bar(PAINT, (x, q, 0), (x, y, -L), .024 if near() else .05) for x, y in (((-.08, .0), (.08, .0)) if G == 1 else ((-.10, -.06), (.10, -.06), (-.12, .06), (.12, .06)) if not far() else ((0, 0),))]
def drops():
    """Clear threads and single drops in the planes of the plates. They sink by FALL and start again: the pattern repeats after that length. Origin: the middle of the rack; z from the ground."""
    e = random.Random(4); top = HANG+FALL+.04; z0 = POOL-.02; per = (1.9 if near() else 1.0 if not far() else .5); C_ = lin('b9dcd8')
    for i in range(N):
        if far() and i % 2: continue
        x = X0+.28+(X1-X0-.56)*i/(N-1)-HX; at = [e.uniform(-.46, .46)*W for _ in range(5)]
        for j in range(max(1, round(W*per*3.2*FALL*(12/N)**.5))):
            thread = e.random() < .30; y = e.choice(at)+e.uniform(-.015, .015); z = e.uniform(0, FALL); L = FALL*e.uniform(.45, .85) if thread else e.uniform(.04, .15); w = e.uniform(.0035, .006) if thread else e.uniform(.005, .009); v = e.uniform(.7, 1.); c = [q*v for q in C_]
            for k in range(-1, math.ceil((top-z0)/FALL)+1):
                a, b = max(z0, z0+z+k*FALL), min(top, z0+z+k*FALL+L)
                if b-a < .01: continue
                w_ = w*(1. if near() else 2. if not far() else 3.); q = [(x+w_*math.cos(t), y+w_*math.sin(t), a+min(.02, (b-a)*.4)) for t in (0, 2.1, 4.2)]+[(x, y, b), (x, y, a)]; faces(WET, q, [(0, 1, 3), (1, 2, 3), (2, 0, 3)]+([(1, 0, 4), (2, 1, 4), (0, 2, 4)] if near() and not thread else []), True, [c]*5)
def rings():
    """Rings where the drops fall in; the game shows them only while the rack drips. Origin: the middle of the rack, on the liquor."""
    e = random.Random(7); n = 14 if near() else 8; C_ = lin('cfe6e2')
    for i in range(16 if near() else 7 if not far() else 0):
        x = X0+.28+(X1-X0-.56)*e.randrange(N)/(N-1)-HX; y = e.uniform(-.46, .46)*W
        for r, v in (((.035, 1.), (.085, .55)) if near() else ((.06, .8),)): w = .005 if near() else .011; faces(WET, [(x+q*math.cos(math.tau*j/n), y+q*math.sin(math.tau*j/n), 0) for q in (r-w, r+w) for j in range(n)], [(j, n+j, n+(j+1) % n, (j+1) % n) for j in range(n)], False, [[q*v for q in C_]]*(2*n))
def comb(m, hue, w=None):
    """The guide in the rinsing place: two rails under the ends of the plates, with a tooth between every two of them."""
    w = w or W/2+.05; step = (X1-X0-.56)/(N-1); z = POOL+.035; tint(.85, hue); [bar(m, (X0+.12, RINSE+s*w, z), (X1-.12, RINSE+s*w, z), .035, .05) for s in (-1, 1)]; far() or [bar(m, (X0+.28+step*(i+.5), RINSE+s*w, z), (X0+.28+step*(i+.5), RINSE+s*(W/2-.12), z), .018 if near() else .03, .035) for i in range(0, N-1, 1 if near() else 2) for s in (-1, 1)]
def rinse_water(ys, z, x0):
    """What the rinsing place needs: a branch with a valve from the south end of the feed line to its spray pipes along the lines `ys`, and a drain from its foot to the pipe of the used liquor."""
    q = .04; hue = PIPE if G == 1 else STEELP; x = x0+.12; h = RIM+.18; way = [(x, 3.07, FEEDZ), (x, 3.07, h), (x, ys[0], h), (x, ys[0], z)]; pipe(way if G == 3 else [(FEEDX, CY[0]-.24, FEEDZ), (FEEDX, 3.07, FEEDZ), *way], q, hue, bend=.10, ends=False); pipe([(x, ys[1], h), (x, ys[1], z)], q*.8, hue, ends=False); G == 3 or cock((FEEDX, 3.40, FEEDZ), (0, 1, 0), q)      # at G3 the branch leaves the water pipe of the hydrogen cells
    y = 2.35; pipe([(X1-.05, y, .60), (DRAINX, y, .60), (DRAINX, y, DRAIN), (DRAINX, CY[0]-.10, DRAIN)], .055, hue, bend=.12, ends=False)
    for s, y in zip((1, -1), ys):
        pipe([(x, y, z), (X1-.14, y, z)], .028, hue, ends=False)
        if near(): tint(.7, hue); [bar(ZINC if G > 1 else RUST, (X0+.3+.30*i, y, z-.01), (X0+.3+.30*i, y+s*.05, z-.055), .022) for i in range(7)]
def gully(p, z0, hue):
    """The drain of a drip pot: a stub with a valve, bent down over a small gully in the slab, one for each gas."""
    x, y = p; q = .04; pipe([(x, y, z0), (x+.26, y, z0), (x+.26, y, T+.06)], q, hue, bend=.09, ends=False); cock((x+.10, y, z0), (1, 0, 0), q); tint(.55); far() or block(x+.10, x+.42, y-.16, y+.16, T, T+.045, CON); tint(.4, DARKP); near() and [block(x+.12+.055*i, x+.15+.055*i, y-.13, y+.13, T+.045, T+.055, PAINT) for i in range(6)]
# ------------------------------------------------------------------ shapes for the clean grades
def holed(x0, x1, y0, y1, z, holes, hue='4b5153', t=.07):
    """A grating with round holes for the columns, with its edge beams. `holes` is a list of (x, y, r)."""
    k = 10 if near() else 5 if not far() else 2; X = sorted({x0, x1, *(x+r*math.cos(math.pi*i/k) for x, _, r in holes for i in range(k+1))}); X = [x for i, x in enumerate(X) if x0 <= x <= x1 and (i == 0 or x-X[i-1] > 1e-4)]; tint(1., hue)
    for a, b in zip(X, X[1:]):
        cut = sorted((y, x, r) for x, y, r in holes if abs((a+b)/2-x) < r); h = lambda q, x, r: math.sqrt(max(0., r*r-(q-x)**2)); lo = [(y0, y0)]; hi = []
        for y, x, r in cut: hi.append((y-h(a, x, r), y-h(b, x, r))); lo.append((y+h(a, x, r), y+h(b, x, r)))
        hi.append((y1, y1))
        for (p, q), (r, s) in zip(lo, hi): faces(PAINT, [(a, p, z), (b, q, z), (b, s, z), (a, r, z)], [(0, 1, 2, 3)]); faces(PAINT, [(a, p, z-t), (b, q, z-t), (b, s, z-t), (a, r, z-t)], [(3, 2, 1, 0)])
    if near():       # the bars of the grating
        tint(.55, '3a4042'); n = round((y1-y0)/.24)
        for i in range(1, n):
            y = y0+(y1-y0)*i/n; cuts = sorted((x-math.sqrt(r*r-(y-c)**2)-.02, x+math.sqrt(r*r-(y-c)**2)+.02) for x, c, r in holes if abs(y-c) < r); a = x0+.02
            for p, q in cuts+[(x1-.02, None)]: p-a > .04 and faces(PAINT, [(a, y-.012, z+.004), (p, y-.012, z+.004), (p, y+.012, z+.004), (a, y+.012, z+.004)], [(0, 1, 2, 3)]); a = q
    frame(.75); w = .06; [bar(METAL, a, b, w, .20) for a, b in (((x0, y0+w/2, z-.10), (x1, y0+w/2, z-.10)), ((x0, y1-w/2, z-.10), (x1, y1-w/2, z-.10)), ((x0+w/2, y0+w, z-.10), (x0+w/2, y1-w, z-.10)), ((x1-w/2, y0+w, z-.10), (x1-w/2, y1-w, z-.10)))]
    far() or [ring_(x, y, r, z) for x, y, r in holes]
def ring_(x, y, r, z):
    with here(x, y): frame(.7); rev(METAL, [(z-.09, r+.045), (z+.05, r+.045), (z+.05, r-.005)], 32 if near() else 22)
def pot(c, r, z0, z1, hue, k=.45, neck=.10, legs_=4, hoops=(), band=None, seed=2, foot=.3, turn=.785):
    """A small upright vessel on legs with a dished foot and a round lid. Returns the height of its neck."""
    sides = 20 if r < .36 else 26 if r < .45 else 32; shiny = hue == STEELP
    with here(*c):
        frame(.75)
        for i in range(legs_): a = turn+math.tau*i/legs_; p = polar(r*.90, a); m = METAL; tint(.75, FRAME); bar(m, (p.x, p.y, T), (p.x, p.y, z0+.22), .09); far() or box(m, (p.x, p.y, T+.02), (.20, .20, .04), a)
        dish = [(z0-r*foot*math.sin(t*math.pi/12), max(.02, r*math.cos(t*math.pi/12))) for t in (6, 4, 2, 0)]; bright(dish, None, .7, sides) if shiny else lid(dish, hue, sides, .75)
        wall(r, z0, z1, hue, 1 if r < .45 else 2, seed, None, sides); top = dome(r, z1, r*k, neck, hue, sides); far() or (tint(.55 if shiny else .72, STEELP if shiny else FRAME), [ribbon(r, z, .029, .035, ZINC if shiny else METAL, None, sides) for z in (*hoops, z1, z0)]); band and stripe(r, *band, band_hue(), sides)
    return top
def dome(r, z, rise, neck, hue, n=None, v=1.):
    """plant_kit.dome with fewer steps, for the many small vessels of this plant."""
    n = n or sides_of(r); end = math.acos((neck/r)**(1/BOW)); k = 8 if near() else 5 if not far() else 3; prof = [(z+rise*math.sin(end*t/k)**BOW, r*math.cos(end*t/k)**BOW) for t in range(k+1)]
    if hue == STEELP: bright(prof, None, v, n)
    else: lid(prof, hue, n, v)
    return prof[-1][0]
def band_hue(): return WHITE if G > 1 else con.FADE[0]
def small_relief(p, turn=0., k=.6):
    """The safety valve of a small vessel or a pipe: a neck with a flange, a spring under its bonnet, a short outlet that is bent upwards."""
    if far(): return
    n = 10 if near() else 6
    with placed(Matrix.Translation(V(p)) @ Matrix.Scale(k, 4) @ Matrix.Rotation(turn, 4, 'Z')): tint(.85, STEELP); rev(ZINC, [(-.30, .11), (.16, .11), (.16, .18), (.23, .18), (.23, .09)], n); tint(.75, IRONP); rev(PAINT, [(.22, .10), (.28, .15), (.48, .15), (.54, .085), (.80, .08), (.84, .045), (.92, .045), (.92, 0)] if near() else [(.22, .13), (.50, .13), (.86, .05), (.92, 0)], n); tint(.8, STEELP); [bar(ZINC, a, b, .13) for a, b in (((.10, 0, .38), (.42, 0, .38)), ((.36, 0, .32), (.36, 0, 1.30)))]
def post_ladder(x, y, z0, z1, out, back, at=None):
    """A ladder in front of a single post: its brackets hold a cross piece that is bolted to the post, `back` behind the rungs."""
    u = V((*EDGES[out], 0)); s = V((-u.y, u.x, 0)); at = at or [z0+.6+(z1-z0-1.)*i/3 for i in range(4)]; steps(x, y, z0, z1, out, back, at=at)
    if not far(): frame(.7); [bar(METAL, V((x, y, z))-u*back-s*.27, V((x, y, z))-u*back+s*.27, .06) for z in at]
def treads(x0, x1, y0, y1, z, n, hue, m=PAINT):
    """A short stair that climbs north to a walk at height `z`; its stringers stand on the slab."""
    tint(.75, hue); h = (z-T)/(n+1); d = (y1-y0)/n; [bar(m, (x, y0-.02, T+.03), (x, y1, z-.10), .05, .16) for x in (x0+.03, x1-.03)]; tint(.95, '4b5153'); [block(x0+.05, x1-.05, y0+d*i, y0+d*(i+1)-.03, T+h*(i+1)-.045, T+h*(i+1), PAINT) for i in range(n)]


# ------------------------------------------------------------------ grade 2: clean concrete and enamel, painted steel, about 1990
def ground2(): ground([((5.5, 5.), 3., .5), ((5.5, 9.5), 3., .5), ((7.4, 13.), 2.4, .5), ((10.7, 7.), 2.6, .3), ((2., 11.), 2., .4), ((2., 5.6), 2.2, .5), ((2, 16.6), 2.2, .35), ((8.6, 5.6), 1.8, .5)])
def plate_cells2():
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.025, y+PITCH/2-.025; tint(.62); block(X0+.12, X1-.12, a+.10, b-.10, T, .50, CON); trough(X0, X1, a, b, .50, RIM-.10, .11, LEVEL, COAT, 'b4b2a9', 'c9c9c1'); rim(X0-.03, X1+.03, a-.012, b+.012, RIM-.10, RIM, .135, COAT, WHITE)
        contacts(a+.085, b-.085); k != OPEN and plates(y, RIM+.13-H, 1. if k < 4 else .85, seed=k, cut=LEVEL-.02)
        if not far():       # steel clamps that hold the long walls, a drain cover in the foot
            frame(.8); [bar(METAL, (X1+.035, q, .46), (X1+.035, q, RIM-.12), .05, .07) for q in (a+.28, b-.28)]; near() and (tint(.55, STEELP), [box(ZINC, (X1+.075, q, z), (.03, .05, .05)) for q in (a+.28, b-.28) for z in (.62, 1.72)])
def hydrogen2():
    """One hydrogen cell of 12 x 2 m; over its north half two drums on a frame, each with a riser from the cell and a way back for the lye."""
    c = CELLS[0]; hydrogen_cell(c); z, r = 5.0, .40; D_ = (c-.52, c+.52); portal((9.5, 11.88), (8.4, 11.7), 4.32, D_, r, z)
    for x in D_: gasdrum(x, 7.5, 13.1, z, r, FRAME); riser(x, GASOUT, 0, z-r+.05, .11, c)
    # What the drums hold back runs west and down into the cooler.
    y = 11.0; h = 3.95; q = .09; pipe([(D_[1], y, z-r+.04), (D_[1], y, h), (D_[0]-.10, y, h)], q, STEELP, bend=.20, ends=False); pipe([(D_[0], y, z-r+.04), (D_[0], y, h), (8.95, y, h), (8.95, y, 1.74)], q, STEELP, bend=.20, ends=False); ring_joint([((x, y, 4.42), UP) for x in D_]+[((D_[0]+.24, y, h), (1, 0, 0)), ((8.95, y, 2.6), UP), ((8.95, y, 1.86), UP)], q, STEELP)
def lye2():
    """The lye goes round: cooler, two filters, pump, back into the cell from below. Cold feed water cools it, then passes two softening columns and two fine filters and joins the lye before the pump."""
    x = 8.95; za = 1.40; a, b, r = 8.1, 11.6, .34; c = CELLS[0]
    with spot((x, a, za), 'Y'):
        L = b-a; lid([(.10, r), (L-.10, r)], WHITE, 32); [(frame(.85), rev(METAL, [(z-.035, r-.02), (z-.035, r+.07), (z+.035, r+.07), (z+.035, r-.02)], 28)) for z in (.30, .38, L-.80, L-.72)]; h = [(0, .01), (.01, r*.55), (.05, r*.85), (.12, r)]; lid(h, WHITE, 32); lid([(L-z, q) for z, q in h[::-1]], WHITE, 32)
        near() and [bolts(z, r+.045, 14, .04) for z in (.34, L-.76)]
    for y in (8.75, 10.45): tint(.7); far() or block(x-.30, x+.30, y-.12, y+.12, T, .30, CON); saddle_(x, y, .30, za, r+.005, .24, .06, .05, 55)
    q = .085; F_ = (9.4, 8.3); fx = 8.2
    for i, y in enumerate(F_): t = pot((fx, y), .32, .72, 1.95, STEELP, .5, .10, 4, (), None, i+3, .3); crown_at((fx, y), t, .10); small_relief((fx-.13, y, t-.03), math.pi, .35) if i == 0 else None
    pipe([(x-r+.03, 11.25, za), (fx, 11.25, za), (fx, F_[0]+.30, za)], q, STEELP, bend=.2, ends=False); pipe([(fx, F_[0]-.30, 1.05), (fx, F_[1]+.30, 1.05)], q, STEELP, ends=False); pipe([(fx, F_[1]-.30, za), (fx, 7.45, za), (fx, 7.45, LOW), (fx, 6.94, LOW)], q, STEELP, bend=.2, ends=False); ring_joint([((x-r-.12, 11.25, za), (1, 0, 0)), ((fx, F_[0]+.42, za), (0, 1, 0)), ((fx, 8.85, 1.05), (0, 1, 0)), ((fx, F_[1]-.42, za), (0, 1, 0))], q, STEELP); cock((fx, 10.5, za), (0, 1, 0), q)
    inline_pump((fx, 6.6, LOW), (0, -1, 0), .8, TEALP); run([(fx, 6.26, LOW), (fx, LYE, LOW), (c, LYE, LOW), (c, LYE, ZC-1.03)], q, STEELP, (False, True), .22); prop(9.55, LYE, T, LOW-q, .09)
    # cold water: along the north end of the row, through the cooler, then south to the purifiers
    q = .065; w = PIPE; pipe([(FEEDX-.08, FY, FEEDZ), (x, FY, FEEDZ), (x, FY, za), (x, b-.02, za)], q, w, bend=.14, ends=False); ring_joint([((4.62, FY, FEEDZ), (1, 0, 0)), ((7.6, FY, FEEDZ), (1, 0, 0))], q, w); cock((5.0, FY, FEEDZ), (1, 0, 0), q); prop(6.3, FY, T, FEEDZ-q, .07)
    P_ = ((8.15, 4.25), (8.15, 3.05)); K_ = ((9.1, 3.05), (9.1, 4.25)); pipe([(x, a+.02, za), (x, 7.7, za), (x, 7.7, .36), (x, 5.25, .36), (8.15, 5.25, .36), (8.15, 5.25, 1.25), (8.15, 4.63, 1.25)], q, w, bend=.14, ends=False)
    for i, p in enumerate(P_): t = pot(p, .40, .80, 3.10, STEELP, .55, .10, 4, (1.05,), None, i+5, .3); stripe_at(p, .40, 2.35, 2.47, FRAME); crown_at(p, t, .10); near() and gauge((p[0]-.40, p[1], 2.0), '-X', .08)
    t = 3.10+.40*.55; pipe([(8.15, 4.25, t), (8.15, 4.25, 3.86), (8.15, 3.05, 3.86), (8.15, 3.05, t)], .08, STEELP, bend=.28, ends=False); ring_joint([((8.15, y, t+.13), UP) for y in (4.25, 3.05)], .08, STEELP)
    for i, p in enumerate(K_): t = pot(p, .29, .70, 1.62, CREAM, .5, .09, 4, (), None, i+7, .3); crown_at(p, t, .09); small_relief((p[0]+.12, p[1], t-.04), 0., .35)
    z = 1.25; pipe([(8.53, 3.05, z), (8.83, 3.05, z)], q, STEELP, ends=False); pipe([(9.1, 3.32, z), (9.1, 3.98, z)], q, STEELP, ends=False); pipe([(9.1, 4.52, z), (9.1, 7.2, z), (fx+.07, 7.2, z)] if False else [(9.1, 4.52, z), (9.1, 7.05, z), (fx, 7.05, z), (fx, 7.05, LOW+.06)], q, STEELP, bend=.16, ends=False); ring_joint([((8.68, 3.05, z), (1, 0, 0)), ((9.1, 3.65, z), (0, 1, 0)), ((9.1, 4.66, z), (0, 1, 0)), ((9.1, 6.2, z), (0, 1, 0))], q, STEELP); cock((9.1, 5.3, z), (0, 1, 0), q)
def crown_at(p, z, r):
    """A flanged neck closes the lid of a small vessel."""
    with here(*p): tint(.62, STEELP); rev(ZINC, [(z-.04, r+.05), (z+.045, r+.05), (z+.045, 0)], 14)
def louvre(o, a, h, out, n):
    """A dark opening in a wall behind sloping slats. `o` is its lower corner, `a` its width, `h` its height; it looks towards `out`."""
    o, a, out = V(o), V(a), V(out); q = [o+out*.008, o+a+out*.008, o+a+UP*h+out*.008, o+UP*h+out*.008]; w = a.cross(UP).dot(out) > 0; faces(PAINT, q, [(0, 1, 2, 3) if w else (3, 2, 1, 0)], False, [lin(DARKP, .35)]*4); tint(.88, STEELP if G == 3 else WHITE); far() or [bar(COAT, o+UP*(h*(i+.5)/n)+out*.02, o+a+UP*(h*(i+.5)/n)+out*.02, .035, h/n*.42) for i in range(n)]
def joint(a, b, w=.018): tint(.42, DARKP); far() or bar(PAINT, a, b, w if near() else w*1.4)
def sash(x, z, w, h, y, m=COAT):
    """A small window in a door that looks south: a bright frame and dark glass that is lighter towards the sky."""
    faces(COAT, [(x-w/2, y-.012, z), (x+w/2, y-.012, z), (x+w/2, y-.012, z+h), (x-w/2, y-.012, z+h)], [(0, 1, 2, 3)], False, [lin('2c3b40', v) for v in (.7, .7, 1.9, 1.5)]); tint(.95, 'b9bbb8'); far() or [block(*q, y-.03, y, *u, m) for q, u in (((x-w/2-.035, x+w/2+.035), (z-.035, z)), ((x-w/2-.035, x+w/2+.035), (z+h, z+h+.035)), ((x-w/2-.035, x-w/2), (z, z+h)), ((x+w/2, x+w/2+.035), (z, z+h)))]
def house2():
    """What breaks the walls of the rectifier house: a window in each front door, doors and louvres in the north, joints, a louvre and a cable duct in the west."""
    [sash(.50+.715*(i+.5), 1.72, .40, .42, .52) for i in range(4)]; n = 7 if near() else 4
    for x in (.60, 1.38, 2.46, 3.26): joint((x, 3.153, .42), (x, 3.153, 2.90))
    [joint((x, 3.153, z), (y, 3.153, z)) for x, y in ((.60, 1.38), (2.46, 3.26)) for z in (.42, 2.90)]; [louvre((x, 3.15, z), (.52, 0, 0), .46, (0, 1, 0), n) for x in (.73, 2.60) for z in (.60, 2.28)]; tint(.5, STEELP); near() and [block(x, x+.04, 3.15, 3.21, 1.4, 1.72, ZINC) for x in (1.27, 2.53)]
    [joint((.497, y, .32), (.497, y, 2.98)) for y in (1.20, 1.85, 2.50)]; [louvre((.50, y, .62), (0, .46, 0), .62, (-1, 0, 0), n) for y in (.64, 1.95)]
    tint(.72, GREYP); block(.36, .50, .75, 2.98, 2.42, 2.62, COAT); block(.36, .50, 2.66, 2.98, T, 2.42, COAT); frame(.75); far() or [block(.345, .50, *q, METAL) for q in ((1.30, 1.36, 2.40, 2.64), (2.00, 2.06, 2.40, 2.64), (2.64, 3.0, 1.0, 1.06), (2.64, 3.0, 1.9, 1.96))]
def current2():
    """Mast, transformer, a closed duct, rectifier; the switch of the hydrogen cell stands beside the bar that it interrupts."""
    ref.cabinets(.50, 3.36, .55, 3.15, 3.0, 4, WHITE); house2(); frame(.8); block(.42, 3.44, .47, 3.23, 3.07, 3.17, METAL)
    soft(.72, 3.14, .78, 2.92, .16, [(3.17, .04), (3.30, .04), (3.34, 0), (3.62, 0), (3.74, .10)], COAT, WHITE, 1., None, .05); roof_fans(.90, 2.96, .92, 2.78, 3.72, 2, 1, None, .44, .05)
    tint(.35, DARKP); far() or [block(3.36, 3.375, 2.45, 2.95, z, z+.05, PAINT) for z in (.7, .82, .94, 1.06, 1.18, 1.3)]; tint(1., PORC[G]); block(3.36, 3.45, .58, 1.22, BZ-.12, BZ+.42, COAT); steps(3.56, 1.95, T, 3.95, 'E', .20, at=(.6, 1.7, 2.8))
    near() and [junction((3.36, 2.6, 2.2), (1, 0, 0), 1, .7)]; tint(.8, GREYP); block(1.42, 2.42, 3.15, 4.24, 1.52, 2.35, COAT); frame(.7); far() or [block(1.38, 2.46, y-.03, y+.03, 1.48, 2.39, METAL) for y in (3.2, 3.7, 4.2)]
    # The transformer in its sill; cooling fins on both sides, the oil drum on top.
    tint(.66); [block(*q, T, .42, CON) for q in ((.36, 3.42, 3.98, 4.12), (.36, 3.42, 6.83, 6.96), (.36, .50, 4.12, 6.83), (3.28, 3.42, 4.12, 6.83))]; tint(.42); block(.50, 3.28, 4.12, 6.83, T, .24, CON); tint(.7); block(1.2, 2.6, 4.3, 6.75, .20, .46, CON)
    soft(1.18, 2.62, 4.25, 6.80, .10, [(.46, 0), (2.70, 0)], COAT, '4a5054', 1., None, .05); frame(.85); block(1.08, 2.72, 4.15, 6.90, 2.70, 2.80, METAL); near() and (tint(.5, STEELP), [box(ZINC, (x, y, 2.82), (.05, .05, .04)) for x in (1.13, 2.67) for y in (4.3+.35*i for i in range(8))])
    for x0, s in ((.56, 1), (2.70, -1)):
        a, b = (x0, x0+.54) if s > 0 else (x0, x0+.54); k = 14 if near() else 9 if not far() else 5
        for i in range(k): y = 4.36+2.32*i/(k-1); tint((.80, 1.)[i % 2], '4f565a'); block(a, b, y-.022, y+.022, .72, 2.50, COAT)
        frame(.85); [bar(METAL, ((a+b)/2, 4.28, z), ((a+b)/2, 6.76, z), .10) for z in (.72, 2.50)]; far() or [bar(METAL, ((a+b)/2, y, 2.50), (1.9, y, 2.50), .09) for y in (4.75, 6.3)]; [bar(METAL, ((a+b)/2, y, T+.06), ((a+b)/2, y, .72), .07) for y in (4.5, 6.55)]
    r = .30
    with spot((.98, 4.45, 3.40), 'Y'): h = [(.10*(1-math.sin(t*math.pi/8)), r*math.cos(t*math.pi/8)) for t in range(3, -1, -1)]; bright(h+[(2.1-z, q) for z, q in h[::-1]], None, .95, 28); cover(.10*(1-math.sin(3*math.pi/8)), r*math.cos(3*math.pi/8), '7d7c79', None, 0, -1); cover(2.1-.10*(1-math.sin(3*math.pi/8)), r*math.cos(3*math.pi/8), '7d7c79')
    frame(.8); [(bar(METAL, (.98, y, 2.80), (.98, y, 3.12), .16, .10), far() or bar(METAL, (.98, y, 2.86), (1.4, y, 2.80), .08)) for y in (4.95, 6.05)]; pipe([(1.27, 5.5, 3.40), (1.62, 5.5, 3.40), (1.62, 5.5, 2.80)], .05, '6b7478', ends=False); far() or (tint(.9, '6b7478'), box(PAINT, (1.62, 5.5, 3.08), (.16, .16, .2)))
    for y in (4.75, 5.5, 6.25): frame(.7); far() or box(METAL, (2.12, y, 2.84), (.30, .30, .08)); porcelain((2.12, y, 2.88), .92, .125, 6)
    small_relief((2.45, 6.55, 2.72), 0., .45); mast((.38, 7.08), 7.15, 6.42, (1.0, 1.8, 2.6), [(2.12, 4.75+.75*i, 3.80) for i in range(3)])
    x0, x1, y0, y1 = 7.72, 9.40, 1.38, 2.06; ref.cabinets(x0, x1, y0, y1, 1.95, 3, WHITE); frame(.8); block(x0-.06, x1+.06, y0-.06, y1+.06, 2.02, 2.10, METAL); [bridge_bar(x, 1.62, YP, 2.10, BZ+.28, 2.86) for x in (8.0, 9.0)]
def bridge_bar(x, y0, y1, za, zb, zt):
    """Two flat bars that rise from a cabinet, cross to a main bar and come down on it, clear of the other one."""
    porcelain((x, y0, za), .10, .10, 1)
    for q in (-.09, .09):
        t = .05; cu(x+q-t, x+q+t, y0-.022, y0+.022, za+.08, zt, .95); cu(x+q-t, x+q+t, y0-.022, y1+.022, zt, zt+.044, 1.05); cu(x+q-t, x+q+t, y1-.022, y1+.022, zb-.01, zt, .95)
    if near(): tint(.5, STEELP); [box(ZINC, (x+q, y, zt+.06), (.05, .05, .035)) for q in (-.09, .09) for y in (y0+.07, y1-.07)]
def mast(c, top, arm_, xs, ends, hue=None):
    """The post on which the cables arrive: a crossarm to the east with three insulators, and a cable from each to the machine."""
    x, y = c; m = METAL; frame(.85); bar(m, (x, y, T), (x, y, top), .20); far() or box(m, (x, y, T+.03), (.40, .40, .06)); near() and [box(IRON, (x+a*.15, y+b*.15, T+.08), (.05, .05, .05)) for a, b in SQUARE]; bar(m, (x, y, arm_), (xs[-1]+.22, y, arm_), .13, .14); far() or bar(m, (x, y, arm_-.85), (xs[0]+.25, y, arm_-.05), .09); box(m, (x, y, top+.02), (.26, .26, .05))
    for q, e in zip(xs, ends): porcelain((q, y, arm_+.07), .36, .08, 3); wire(sag((q, y, arm_+.40), e, .22, 14 if near() else 4), .022, fine=False)
def feed2():
    """Brine tank, pump, two filters; the feed passes the washers' ladder and goes along under the raised walk; a thin branch of it climbs to the gas washers."""
    c = (1.9, 9.); r, z1 = 1.42, 3.85
    with here(*c):
        tint(.74); rev(CON, [(T, r+.18), (.32, r+.18), (.32, 0)], 44); frame(.7); rev(METAL, [(.32, r+.09), (.40, r+.09), (.40, r-.02)], 44); near() and bolts(.42, r+.045, 22, .05); wall(r, .38, z1, CREAM, 3, 11); crown(dome(r, z1, r*.32, .16, CREAM)); tint(.72, FRAME); far() or [ribbon(r, z, .05, .055, METAL) for z in (1.40, 3.35)]; towers.manway(r, math.radians(-150), 1.45, .32)
    a = lad = math.radians(-55); n = 14 if near() else 9; zr = z1+.05; ref.fence([at_c(c, r-.13, a+.36+(math.tau-.72)*i/n, zr) for i in range(n+1)])
    gas.way_up(c, r-.02, lad, (z1+.05,), False, r); relief(tuple(at_c(c, .70, 2.2, on_dome(r, z1, r*.32, .70))), 2.2); q = at_c(c, .65, .5, on_dome(r, z1, r*.32, .65)); nozzle(tuple(q), .11, None, .12)
    with here(*q): tint(.9, STEELP); rev(ZINC, [(.18, .085), (.205, .085), (.205, 0)], 16)          # a blank plate closes it
    port_at('W', 9., .15, PIPE, inner=.5); ring_joint([((.55, 9., LOW), (1, 0, 0))], .15, PIPE); run([(1.9, 10.38, LOW), (1.9, 10.58, LOW)], .12, PIPE, (False, False)); inline_pump((1.9, 10.90, LOW), (0, 1, 0), .8, STEELP); y1 = FY-.42
    pipe([(1.9, 11.22, LOW), (1.9, y1+.02, LOW)], .10, PIPE, ends=False); pipe([(1.9, 11.34, LOW), (.85, 11.34, LOW), (.85, y1+.02, LOW)], .09, PIPE, bend=.12, ends=False)
    for x, s in ((.85, 5), (1.9, 6)): top = pot((x, FY), .42, .56, 2.25, WHITE, .5, .11, 4, (), None, s, .3); stripe_at((x, FY), .42, 1.45, 1.56, FRAME); ring_joint([((x, FY, top+.10), UP)], .10, PIPE); small_relief((x-.2, FY+.16, on_dome(.42, 2.25, .21, .26)-.02), math.pi, .5); gauge((x, FY-.42, 1.95), '-Y', .09)
    pipe([(1.9, FY, top-.02), (1.9, FY, 2.92)], .10, PIPE, ends=False); feedline([(.85, FY, top-.02), (.85, FY, 3.0), (2.80, FY, 3.0), (2.80, FY, FEEDZ)], ((DRAINX, 15.85, DRAIN), (8.97, 15.85, DRAIN))); ring_joint([((2.80, FY, 1.9), UP)], .10, PIPE); valve((3.25, FY, FEEDZ), UP, .12, .28); prop(2.80, FY, T, FEEDZ-.09, .09)
def crown(z, r=.16):
    """The bolted lid on the middle of a dome, which ends at a neck and would stay open there."""
    tint(.78, STEELP); rev(ZINC, [(z-.05, r+.07), (z+.05, r+.07), (z+.05, 0)], 24 if near() else 12); near() and (bolts(z+.065, r+.035, 8, .035), tint(.6, STEELP), bar(ZINC, (-.07, 0, z+.09), (.07, 0, z+.09), .025))
def side_landing(z):
    """Beside the washers' ladder: one steps west from the rungs on to it and walks in between the two washers."""
    x0, x1, y0, y1 = 1.70, 2.38, 12.13, 12.84; hue = '4b5153' if G == 2 else '7e7c79'; tint(1., hue); block(x0, x1, y0, y1, z-.05, z, PAINT); near() and (tint(.55, '3a4042'), [block(x0+.02, x1-.02, y0+.12*i-.01, y0+.12*i+.01, z, z+.005, PAINT) for i in range(1, 6)]); frame(.75); [bar(METAL, u, v, .06, .14) for u, v in (((x0+.03, y0, z-.12), (x0+.03, y1+.8, z-.12)), ((x1-.03, y0, z-.12), (x1-.03, y1, z-.12)), ((x0, y0+.03, z-.12), (x1, y0+.03, z-.12)))]
    return [(x1, y0+.03, z), (x0+.03, y0+.03, z), (x0+.03, 12.89, z)]
def stripe_at(c, r, z0, z1, hue):
    with here(*c): stripe(r, z0, z1, hue, 26 if r < .45 else 32)
def tank_n(r, z1, rise, hue, c=(10.2, 15.85)):
    """The liquor tank in the north."""
    with here(*c): tint(.74); rev(CON, [(T, r+.10), (.19, r+.10), (.19, 0)], 44); wall(r, .18, z1, hue, 2, 8); crown(dome(r, z1, rise, .16, hue)); frame(.72); far() or [ribbon(r, z, .045, .05, METAL) for z in (1.08, z1)]
def cooler2():
    """The liquor tank under its air cooler. One pump sends the liquor under the hydrogen cell to the east edge, the other one through the cooler back to the feed tank."""
    c = (10.2, 15.85); tank_n(1.25, 2.05, .26, CREAM); small_relief((10.65, 15.20, on_dome(1.25, 2.05, .26, .78)-.02), -1.2, .55); x0, x1 = c[0]-1.08, c[0]+1.08; con.table(x0, x1, (14.95, 16.95), 3.36, .16); frame(.75); far() or [bar(METAL, (x, 15.03, 2.45), (x, 15.7, 3.2), .07) for x in (x0, x1)]
    con.louvred(c[0]-1.2, c[0]+1.2, 14.85, 17.05, 3.36, 4.25, []); roof_fans(c[0]-1.14, c[0]+1.14, 14.91, 16.99, 4.25, 2, 2, None, .74, .03); steps(9.6, 17.24, T, 5.25, 'N', .22, at=(3.28, 4.0))
    r = .15; y = 14.2; run([(c[0], 14.62, LOW), (c[0], y, LOW)], r, PIPE, (True, False)); pipe([(9.86, y, LOW), (10.54, y, LOW)], r, PIPE, ends=False); [inline_pump((x, y, LOW), (1, 0, 0), .8, STEELP) for x in (9.52, 10.88)]
    run([(11.21, y, LOW), (11.5, y, LOW), (11.5, 13., LOW), (11.6, 13., LOW)] if False else [(11.21, y, LOW), (11.42, y, LOW), (11.42, 13., LOW), (11.5, 13., LOW)], r, PIPE, (False, False), .20); port_at('E', 13., r, PIPE)
    q = .11; run([(9.19, y, LOW), (8.78, y, LOW), (8.78, 15.4, LOW), (8.78, 15.4, 3.80), (9.04, 15.4, 3.80)], q, PIPE, (False, False), .20); ring_joint([((8.78, 15.4, 2.2), UP), ((8.78, 14.6, LOW), (0, 1, 0))], q, PIPE); z = 1.10; back = [(9.04, 16.4, 3.80), (8.44, 16.4, 3.80), (8.44, 16.4, z), (8.44, 13.18, z), (3.42, 13.18, z), (3.42, 13.18, 2.45), (3.42, 9.0, 2.45), (3.28, 9.0, 2.45)]; run(back, .09, PIPE, (False, False), .135, every=3.); ring_joint([((3.42, 9.35, 2.45), (0, 1, 0)), ((8.44, 16.4, 2.6), UP)], .09, PIPE)
    [prop(x, 13.18, T, z-.09, .08) for x in (7.6, 4.6)]; prop(8.44, 15.2, T, z-.09, .08); frame(.7); far() or [bar(METAL, (3.42, y_, 2.33), (3.62, y_, 2.33), .06) for y_ in (11.2,)]
def washers2():
    """Two washers with their blowers. Washing liquid comes from the feed pump by the thin riser; each drain has its own bend full of water and its own entry into the liquor tank."""
    top = 9.3; r = WASH[2]
    for port, x in zip((1., 3.), WASH):
        c = (x, 13.9); h = upright(c, r, top, STEELP, .5, .22, 4, (2.4, 4.9), (7.95, 8.50), int(port), 36, .10, WHITE); ring_joint([((x, 13.9, h+.10), UP)], .19, STEELP); hatch(at_c(c, r-.02, math.radians(-100 if x < 2 else -132), 1.75), polar(1, math.radians(-100 if x < 2 else -132)), .26)
        run([(x, 13.9, h-.03), (x, 13.9, 10.12), (x, 15.4, 10.12), (x, 15.4, 2.50)], .19, STEELP, (False, True), .42); ring_joint([((x, 15.4, z), UP) for z in (7.6, 5.0)], .19, STEELP); [con.arm((x, 13.9+r-.03, z), (x, 15.25, z), .08) for z in (4.4, 8.75)]; con.arm((x, 14.78, 6.5), (x, 15.25, 6.5), .08)
        t = pot((x, 15.4), .50, .88, 2.32, WHITE, .45, .20, 4, (), (1.45, 1.56), 3, .3); small_relief((x-.30, 15.22, on_dome(.5, 2.32, .225, .35)-.02), math.pi*1.25, .55); gully((x+.48, 15.4), .98, STEELP); small_relief(tuple(at_c(c, .36, 2.3, on_dome(r, top, r*.5, .36)-.02)), 2.3, .7)
        blower2(port, x)
    z = 6.6; holed(.22, 3.37, 12.84, 14.80, z, [(x, 13.9, r+.07) for x in WASH[:2]]); y0, y1, a, b = 12.89, 14.75, .27, 3.32; ref.fence(side_landing(z)+[(a, y0, z), (a, y1, z), (b, y1, z), (b, y0, z), (2.42, y0, z)])
    frame(.8); [(bar(METAL, (x, y, T), (x, y, z-.2), .11), far() or box(METAL, (x, y, T+.03), (.18, .18, .06))) for x in (.30, 3.24) for y in (13.24, 14.56)]
    steps(2.65, 12.72, T, z+1.1, 'S', (WASH[1], 13.9, r), at=(1.5, 3.3, 5.3)); far() or [bar(frame(.7), (2.65+q, 12.72, z-.06), (2.65+q, 12.88, z-.06), .05) for q in (-.24, .24)]
    thin_riser(3.08, 8.78); [con.arm((2.22, 12.88, h), (2.22, FY, h), .06) for h in (6.5,)]
    if near(): lamp(3.2, 14.62, z, 1.95)
def thin_riser(z0, z1):
    """Washing liquid: up from the feed pipe, in between the two washers, and into both."""
    pipe([(2.22, FY, z0), (2.22, FY, z1), (GAPX, FY, z1), (GAPX, 13.9, z1)], .055, STEELP, bend=.14, ends=False); pipe([(WASH[0]+WASH[2]-.06, 13.9, z1), (WASH[1]-WASH[2]+.06, 13.9, z1)], .055, STEELP, ends=False)
def blower2(x, px, y=16.65, z=.97):
    """The gas enters at the eye on the east face and leaves at the foot of the rim, straight out over the north edge."""
    tint(.72); block(x-.72, x+.45, y-.42, y+.42, T, .30, CON); frame(.7); block(x-.30, x+.30, y-.36, y+.10, .30, .62, METAL); block(x-.68, x-.38, y-.18, y+.18, .30, .80, METAL); r = .52
    with spot((x-.24, y, z), 'X'): tint(.95, WHITE); q = lin(WHITE); smooth(COAT, [(0, .10), (0, r-.05), (.05, r), (.43, r), (.48, r-.05), (.48, .16)], 28, lambda a, o, up: q); frame(.75); [rev(METAL, [(h-.025, r-.01), (h-.025, r+.04), (h+.025, r+.04), (h+.025, r-.01)], 28) for h in (.03, .45)]; near() and bolts(.485, r-.10, 16, .04)
    tint(.95, WHITE); block(x-.20, x+.20, y, y+.62, PORT-.17, PORT+.20, COAT); frame(.75); block(x-.25, x+.25, y+.60, y+.66, PORT-.22, PORT+.25, METAL); port_at('N', x, .18, STEELP, PORT, .74); motor_on((x-.26, y, z), (-1, 0, 0), .20, .34, TEALP)
    run([(px+.44, 15.4, 1.75), (x+.66, 15.4, 1.75), (x+.66, y, 1.75), (x+.66, y, z), (x+.24, y, z)], .13, STEELP, (False, True), .17)
def motor_on(*a): con.motor_on(*a)
def store2():
    """Two stands with raw plates in the crane's lane, a roller table with strapped sheets."""
    for j, y in enumerate((14.92, 16.12)):
        for s in (-1, 1): frame(.85); bar(METAL, (4.30, y+s*.46, RIM+.035), (6.70, y+s*.46, RIM+.035), .09, .10); tint(1., RUBBER); bar(COAT, (4.35, y+s*.46, RIM+.095), (6.65, y+s*.46, RIM+.095), .07, .02); frame(.85); [(bar(METAL, (x, y+s*.46, T), (x, y+s*.46, RIM), .10), far() or box(METAL, (x, y+s*.46, T+.02), (.18, .16, .04))) for x in (4.36, 6.58)]
        frame(.8); [bar(METAL, (x, y-.46, z), (x, y+.46, z), .07) for x in (4.36, 6.58) for z in (.95 if j == 0 else .60, 1.45)]; plates(y, RIM+.13-H, 1., seed=20+j, w=.80, over=.16)
    ya, yb = 16.86, 17.62; frame(.8); [bar(METAL, (4.30, y, .62), (7.18, y, .62), .10, .15) for y in (ya, yb)]; [bar(METAL, (x, y, T), (x, y, .55), .10) for x in (4.40, 5.75, 7.08) for y in (ya, yb)]; k = 14 if near() else 7 if not far() else 0
    for i in range(k):
        with spot((4.42+2.64*i/(k-1), ya+.04, .72), 'Y'): bright([(0, .055), (yb-ya-.08, .055)], None, .95, 10)
    for x in (4.45, 5.72):
        e = random.Random(round(x*10)); k = 12 if near() else 6 if not far() else 2
        for i in range(k): o = e.uniform(-.012, .012); a, b = .78+.72*i/k, .78+.72*(i+.90)/k; cu(x+o, x+1.05+o, ya+.06, yb-.06, a, b, e.uniform(.78, 1.), () if i in (0, k-1) else (0, 1), 'sheet')
        tint(.7, '4c4e4e'); far() or [(block(x+q, x+q+.05, ya+.045, yb-.045, 1.50, 1.515, PAINT), [block(x+q, x+q+.05, y, y+.015, .76, 1.51, PAINT) for y in (ya+.03, yb-.045)]) for q in (.2, .78)]
def white_drum(x, y, hue=None, z=T):
    with here(x, y, z): c = lin(hue or WHITE); smooth(COAT, [(0, .27), (.03, .29), (.28, .29), (.30, .30), (.32, .29), (.60, .29), (.62, .30), (.64, .29), (.87, .29), (.90, .28)], 24, lambda a, o, up: c); cover(.88, .27, 'b9b7b0', COAT); near() and (tint(.5, DARKP), box(PAINT, (.14, .08, .89), (.07, .07, .03)))
def sheen(s):
    """How light a polished front is at the place `s` (0 to 1) across it: a bright band, a dark one beside it, a thin second light."""
    return .74+.34*math.exp(-((s-.20)/.07)**2)-.30*math.exp(-((s-.36)/.07)**2)+.26*math.exp(-((s-.66)/.05)**2)-.16*math.exp(-((s-.84)/.08)**2)
def rinse2():
    """The washing machine: a box of brushed steel, open on top, where sprays rinse the rack that the crane lets down. It stands ready and empty."""
    a, b = RINSE-.77, RINSE+.77; frame(.7); block(X0+.03, X1-.03, a+.03, b-.03, T, .46, METAL); t = .055; z1 = RIM-.06; q = lin('cfd0ce'); lo = .42; R_ = lambda d, z: [V((X0+d, a+d, z)), V((X1-d, a+d, z)), V((X1-d, b-d, z)), V((X0+d, b-d, z))]
    for i in range(4):
        j = (i+1) % 4; n = (16 if near() else 8 if not far() else 1) if i < 2 else 1; zs = ((lo, .62), (.62, .84), (z1, 1.)); k_ = (1., .92, .7, .85)[i]; P_ = [R_(0, z)[i].lerp(R_(0, z)[j], k/n) for z, _ in zs for k in range(n+1)]; faces(COAT, P_, [(r*(n+1)+k, r*(n+1)+k+1, (r+1)*(n+1)+k+1, (r+1)*(n+1)+k) for r in (0, 1) for k in range(n)], False, [[min(1., c*w*k_*(sheen(k/n) if n > 1 else .8)) for c in q] for _, w in zs for k in range(n+1)])
        faces(COAT, [R_(t, z)[k] for z in (LEVEL-.02, z1) for k in (i, j)], [(1, 0, 2, 3)], False, [[c*.30 for c in q]]*2+[[c*.72 for c in q]]*2)
    tint(1., 'd9dad8'); rim(X0-.015, X1+.015, a-.015, b+.015, z1-.045, z1, .075, COAT, 'cfd0ce', .95); liquor(X0+t, X1-t, a+t, b-t, POOL, 1., 'cfd0ce'); comb(ZINC, STEELP); rinse_water((a+.10, b-.10), z1+.035, X0)
    w = W/2+OVER-.055
    for y in (RINSE-w, RINSE+w): tint(.9, STEELP); bar(ZINC, (X0+.04, y, z1+.07), (X1-.04, y, z1+.07), .055, .14); tint(1., RUBBER); bar(COAT, (X0+.20, y, RIM+.092), (X1-.10, y, RIM+.092), .055, .02)
    z0, zt = .86, 1.56; w = .065; joint((HX, a-.004, lo), (HX, a-.004, z0-w)); joint((HX, a-.004, zt+w), (HX, a-.004, z1-.05)); joint((X1+.004, RINSE, lo), (X1+.004, RINSE, z1-.05)); joint((X0+.02, a-.004, .62), (X1-.02, a-.004, .62), .012); x0, x1 = HX-.88, HX+.88
    tint(1., 'c9cbc8'); [block(*p, COAT) for p in ((x0-w, x1+w, a-.035, a, z0-w, z0), (x0-w, x1+w, a-.035, a, zt, zt+w), (x0-w, x0, a-.035, a, z0, zt), (x1, x1+w, a-.035, a, z0, zt))]; q = [(x0, a-.012, z0), (x1, a-.012, z0), (x1, a-.012, zt), (x0, a-.012, zt)]; faces(COAT, q, [(0, 1, 2, 3)], False, [lin('2c3b40', v) for v in (.7, .7, 1.8, 1.5)])
    near() and [box(IRON, (x, a-.045, z), (.04, .03, .04)) for _ in (tint(.6),) for x in (x0-.035, HX-.3, HX+.3, x1+.035) for z in (z0-.035, zt+.035)]
def walk2(z=1.05):
    """The raised walk along the west side of the plate cells, over the feed pipe, with a stair at each end."""
    a, b = 3.76, 4.24; tint(1., '4b5153'); block(a, b, 3.0, 12.1, z-.05, z, PAINT); near() and (tint(.55, '3a4042'), [block(a+.02, b-.02, y-.012, y+.012, z, z+.005, PAINT) for y in (3.12+.24*i for i in range(38))]); frame(.75); [bar(METAL, (x, 3.0, z-.12), (x, 12.1, z-.12), .05, .14) for x in (a+.03, b-.03)]
    for y in (3.24, 6.05, 8.9, 11.68): [(bar(METAL, (x, y, T), (x, y, z-.12), .06), far() or box(METAL, (x, y, T+.02), (.10, .16, .04))) for x in (a+.03, b-.03)]
    stair(a+.02, b-.02, 2.25, 3.0, z, 3, FRAME, METAL); stair(a+.02, b-.02, 12.85, 12.1, z, 3, FRAME, METAL); ref.fence([(a+.03, 3.02, z), (a+.03, 12.08, z)]); tint(.95, RAIL); w = .05 if not far() else .08
    for u, v in ((2.30, 3.02), (12.80, 12.08)): [bar(PAINT, (a+.03, u, T+.05+h), (a+.03, v, z+h), w) for h in ((1.1, .55) if not far() else (1.1,))]; bar(PAINT, (a+.03, u, T+.05), (a+.03, u, T+1.15), w)
def girder(a, b, h, w, t):
    """A rolled beam in plain paint. Its web lies only 1.5 cm behind the flanges and is painted darker: in a deep, narrow recess the sun's shadow breaks up into steps like a zip."""
    a, b = V(a), V(b); z = g.frame(a, b)[2]; keep = TINT[:]; [bar(COAT, a+z*s*(h-t)/2, b+z*s*(h-t)/2, w, t) for s in (-1, 1)]; TINT[:] = [q*(.62 if not far() else 1.) for q in keep]; bar(COAT, a, b, w-.03, h-2*t); TINT[:] = keep
def runway2():
    """Steel columns, beams and rails; between two of the columns nothing crosses."""
    z = RAIL_
    for x in (XW, XE):
        for y in POSTS:
            frame(.62); girder((x, y, T), (x, y, z-.48), .24, .20, .03) if not far() else bar(COAT, (x, y, T), (x, y, z-.48), .20, .24); frame(.95); far() or (box(METAL, (x, y, T+.03), (.21, .42, .06)), box(METAL, (x, y, z-.50), (.26, .34, .04))); near() and [box(IRON, (x+a*.07, y+b*.17, T+.08), (.05, .05, .05)) for a, b in SQUARE]
            far() or [bar(METAL, (x, y+s*.10, z-1.30), (x, y+s*.78, z-.46), .09) for s in (-1, 1) if 1. < y+s*.78 < 17.8]
        tint(1., YELLOW); girder((x, .85, z-.29), (x, 17.8, z-.29), .38, .20, .035);      # plain paint: the picture of METAL would repeat like a zip on narrow faces
        tint(.62, STEELP); bar(ZINC, (x, .85, z-.05), (x, 17.8, z-.05), .06, .10); frame(.6); [box(METAL, (x, y, z+.14), (.16, .10, .28)) for y in (.90, 17.75)]; tint(1., YELLOW); far() or [box(COAT, (x, y, z+.14), (.12, .06, .12)) for y in (.98, 17.67)]
    post_ladder(XE+.20, 14.4, T, z-.06, 'E', .20); festoon(XE-.24, z-.13, STEELP, METAL)
def festoon(x, w, hue, m):
    """The hoist's cable: it hangs in loops from a wire along the eastern runway."""
    grip = lambda: tint(.5) if G == 1 else frame(.7); grip(); far() or [bar(m, (x, q, w), (XE-.10, q, w), .045) for q in (1.15, *POSTS[1:-1], 17.68)]; tint(.5, STEELP); bar(ZINC, (x, 1.15, w), (x, 17.68, w), .022 if near() else .03); n = 14; L = (17.4-1.4)/n
    for i in range(n):
        a = 1.4+L*i; k = 10 if near() else 5 if not far() else 2; wire([(x, a+L*j/k, w-.07-.36*(1-(2*j/k-1)**2)) for j in range(k+1)], .020, '33302e', .32, None, False); near() and (grip(), box(m, (x, a, w-.04), (.05, .05, .09)))
def bridge2():
    """The travelling bridge. Origin: the hook's line on the rails. It passes every column by at least 5 cm and everything on the plot from above."""
    L0, L1 = XW-HX, XE-HX
    for x in (L0, L1):
        tint(.97, YELLOW); box(COAT, (x, 0, .24), (.26, 1.90, .28)); far() or [cyl((x-.05, s*.72, .165), 'X', .16, .10) for s in (-1, 1)]; far() or [box(METAL, (x, s*.98, .24), (.12, .06, .12)) for _ in (tint(.35),) for s in (-1, 1)]
    for s in (-1, 1):
        soft(L0-.20, L1+.20, s*.55-.16, s*.55+.16, .05, [(.38, 0), (.96, 0)], COAT, YELLOW, 1., None, .035); frame(.7); far() or [box(METAL, (x, s*.55, .37), (.20, .26, .06)) for x in (L0, L1)]; tint(.55, STEELP); far() or bar(ZINC, (L0+.3, s*.55, .98), (L1-.3, s*.55, .98), .05, .04)
    tint(1., '4b5153'); block(L0-.1, L1+.1, .72, 1.05, .86, .90, PAINT); frame(.7); far() or [bar(METAL, (x, .70, .82), (x, 1.05, .84), .05) for x in (L0+.1+i*(L1-L0-.2)/3 for i in range(4))]; ref.fence([(L0-.05, 1.01, .90), (L1+.05, 1.01, .90)], 1.0)
    for x, s in ((L0, 1), (L1, -1)): motor_on((x+s*.13, .72, .27), (s, 0, 0), .10, .26, TEALP); frame(.7); far() or box(METAL, (x+s*.16, .72, .27), (.08, .22, .22))      # each end drives one of its wheels
    tint(.35, '33302e'); far() or (tube(PAINT, sag((L1-.27, -.10, .02), (.55, -.10, 1.16), .12, 8 if near() else 4), .022, 6), bar(METAL, (L1-.27, -.10, .0), (L1-.10, -.10, .30), .05))
    # The trolley: a frame with a gap for the ropes, the winch, its motor and a brake.
    tint(.97, YELLOW); [block(-.62, .66, s*.42-.24 if s < 0 else .27, -.27 if s < 0 else s*.42+.24, 1.00, 1.10, COAT) for s in (-1, 1)]; [block(x-.05, x+.05, -.27, .27, 1.0, 1.10, COAT) for x in (-.57, .61)]; far() or [block(x-.04, x+.04, -.26, .26, 1.10, 1.62, COAT) for x in (-.50, .30)]
    motor_on((.36, 0, 1.40), (1, 0, 0), .20, .42, TEALP); tint(.7, '4c5254'); far() or box(METAL, (.55, -.02, 1.13), (.30, .34, .08)); tint(.95, 'aeb2b0'); box(COAT, (-.62, 0, 1.34), (.20, .34, .42))
def cyl(p, axis, r, L, hue='3a3d3f', m=None, n=18):
    with spot(p, axis): tint(.9, hue); rev(m or PAINT, [(0, 0), (0, r), (L, r), (L, 0)], n)
def winch():
    """The rope drum, round the local z axis, which lies along the bridge; its wound rope shows in rings. Origin: its middle."""
    r = .20 if G == 2 else .19; L = .34 if G == 2 else .34; hue = STEELP if G == 2 else con.FADE[0]; m = ZINC if G == 2 else PAINT; tint(.8, hue); [rev(m, [(z-.02, 0), (z-.02, r+.07), (z+.02, r+.07), (z+.02, 0)], 24) for z in (-L, L)]; rev(m, [(-L, r), (L, r)], 20)
    k = 14 if near() else 5 if not far() else 1; d = 2*(L-.05)/k; [(tint((.38, .55)[i % 2], '6f6c66'), rev(PAINT, [(-L+.05+d*i, r+.012), (-L+.05+d*(i+.5), r+.030), (-L+.05+d*(i+1), r+.012)], 20)) for i in range(k)]; near() and [(tint(1., YELLOW if G == 2 else '2f3337'), box(COAT if G == 2 else PAINT, polar(r+.035, a, s*(L+.022)), (.05, .10, .008), a)) for a in (0, 2.1, 4.2) for s in (-1, 1)]
def g2(): return [ground2, mainbars, plate_cells2, hydrogen2, lye2, current2, feed2, cooler2, washers2, store2, rinse2, walk2, runway2, lines2]
def lines2():
    c = CELLS[0]; headers(2.88, .16, STEELP, ((c-.52, 13.08, 5.0), (c-.52, 13.9, 5.0), (c-.52, 13.9, 2.88)), ((c+.52, 10.4, 5.38), (c+.52, 10.4, 5.76), (c+.52, 13.0, 5.76), (7.74, 13.0, 5.76), (7.74, 13.0, 2.88))); washer_drains(); hood(XN-.19, XN+.19, 12.74, 13.40); hood(c-.90, c-.14, YN-.19, YN+.17); frame(.7); far() or bar(METAL, (XE, 14.28, 2.67), (XE, 13.75, 2.67), .08)
# ------------------------------------------------------------------ grade 3: cased, driverless, under glass
HOT, ROOF = (8.10, 11.40, 14.22, 17.55), 4.2           # the hot cell and its flat roof
def ground3(): ground([((5.5, 5.), 2.6, .3), ((7.4, 13.), 2., .3), ((9.7, 7.), 2.6, .3), ((2., 8.5), 2., .25), ((2, 16.6), 2.2, .25)])
def slab_(m, poly, a, b, axis='Y'):
    """A plate or beam with the outline `poly`, given as (x, z) from y = a to b, or with axis X as (y, z) from x = a to b."""
    at = (lambda q, u, z: (u, q, z)) if axis == 'Y' else (lambda q, u, z: (q, u, z)); n = len(poly); pts = [V(at(q, u, z)) for q in (a, b) for u, z in poly]; mid = sum(pts, V((0, 0, 0)))/len(pts); fs = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    faces(m, pts, [f if (pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[1]]).dot(sum((pts[i] for i in f), V((0, 0, 0)))/len(f)-mid) > 0 else f[::-1] for f in fs])
def basin(x0, x1, y0, y1, z1, t, level, hue, pale=1.):
    """The inside of an open case: its four walls from the edge down into the liquor."""
    in_ = lin(hue); R_ = lambda z: [(x0+t, y0+t, z), (x1-t, y0+t, z), (x1-t, y1-t, z), (x0+t, y1-t, z)]
    faces(COAT, R_(z1)+R_(level-.02), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [[q*.8 for q in in_]]*4+[[q*.36 for q in in_]]*4); liquor(x0+t, x1-t, y0+t, y1-t, level, pale, hue)
def plate_cells3():
    """Six cases. Three have their two sliding halves shut; the third stands open under the crane."""
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.025, y+PITCH/2-.025; t = .11; trough(X0, X1, a, b, .55, RIM-.09, t, LEVEL, COAT, WHITE, 'c9c9c1'); tint(.72, STEELP); block(X0-.02, X1+.02, a, b, T, .55, STAINLESS); tint(1.05, STEELP); [block(*q, RIM-.09, RIM, STAINLESS) for q in ((X0-.03, X1+.03, a-.012, a+.125), (X0-.03, X1+.03, b-.125, b+.012), (X0-.03, X0+.10, a+.125, b-.125), (X1-.10, X1+.03, a+.125, b-.125))]
        for x, s in ((X1, 1), (X0, -1)): q = [(x+s*.012, u, z) for u, z in ((a+.16, .95), (b-.16, .95), (b-.16, 1.55), (a+.16, 1.55))]; faces(COAT, q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], False, [lin('1c2326', v) for v in (.7, .7, 1.7, 1.4)]); tint(.85, STEELP); far() or [block(*sorted((x, x+s*.03)), *q, STAINLESS) for q in ((a+.13, b-.13, .91, .95), (a+.13, b-.13, 1.55, 1.59))]
        contacts(a+.085, b-.085); k != OPEN and plates(y, RIM+.13-H, 1. if k < 4 else .85, seed=k, cut=LEVEL-.02, only=k in (0, 4, 5))
        if k in (0, 4, 5):
            tint(.6, STEELP); [block(x-w, x+w, a+.2, b-.2, RIM-.001, RIM+.205, ZINC) for x, w in ((X0+.07, .04), (HX, .02), (X1-.07, .04))]
            for j, q in enumerate((X0+.04, X0+1.215)): steel_cover(q, q+1.145, a+.17, b-.17, RIM+.205, RIM+.33, .10, 1., 'x', .28+.1*(k % 3), k+j) if (k+j) % 2 else white_cover(q, q+1.145, a+.17, b-.17, RIM+.205)
def hydrogen3():
    """Two hydrogen cells of 12 x 2 m side by side, polished, every fourth rib gold; over each a drum: hydrogen in the western one, the other gas in the eastern one, and each is joined to both cells."""
    a, b = CELLS; z, r = 5.0, .46; hydrogen_cell(a); hydrogen_cell(b); portal((7.53, 9.73, 11.93), (8.4, 11.9), 4.24, CELLS, r, z); [gasdrum(x, 7.5, 13.1, z, r, GOLD, WHITE) for x in CELLS]
    q = .105; lo = z-r+.05; h = riser(a-.30, GASOUT, 0, z-math.sqrt(r*r-.09)+.05, q, a); riser(b+.30, GASOUT, 0, z-math.sqrt(r*r-.09)+.05, q, b); up = lambda x, c: (boss_(x, GASOUT, c), ring_joint([((x, GASOUT, h+.07), UP)], q, STEELP))
    up(b-.30, b); pipe([(b-.30, GASOUT, h-.02), (b-.30, GASOUT, 3.93), (b-.30, 11.1, 3.93), (a, 11.1, 3.93), (a, 11.1, lo)], q, STEELP, bend=.2, ends=False); up(a+.30, a); pipe([(a+.30, GASOUT, h-.02), (a+.30, GASOUT, 3.66), (a+.30, 10.3, 3.66), (b, 10.3, 3.66), (b, 10.3, lo)], q, STEELP, bend=.2, ends=False); ring_joint([((a, 11.1, lo-.16), UP), ((b, 10.3, lo-.16), UP), ((a+1.1, 11.1, 3.93), (1, 0, 0)), ((a+1.1, 10.3, 3.66), (1, 0, 0))], q, STEELP)
    # The lye of both drums falls through the gap between the cells into the cooler below them.
    y = 9.0; q = .065; pipe([(a, y, lo), (a, y, 3.72), (9.73, y, 3.72), (9.73, y, .84)], q, STEELP, bend=.16, ends=False); pipe([(b, y, lo), (b, y, 3.72), (9.79, y, 3.72)], q, STEELP, bend=.16, ends=False); ring_joint([((a, y, lo-.16), UP), ((b, y, lo-.16), UP), ((10.2, y, 3.72), (1, 0, 0))], q, STEELP)
def boss_(x, y, c):
    q = 1.045; d = abs(x-c); lo = ZC+math.sqrt(q*q-(d+.17)**2)-.04; hi = ZC+math.sqrt(q*q-(d-.17)**2)+.05; (tint(.97, WHITE) if G == 3 else frame(.92)); block(x-.17, x+.17, y-.125, y+.125, lo, hi, COAT if G == 3 else METAL); return hi
def white_cover(x0, x1, y0, y1, z): soft(x0, x1, y0, y1, .10, [(z, 0), (z+.085, 0), (z+.145, .07)], COAT, WHITE, 1., None, .05); x = (x0+x1)/2; y = (y0+y1)/2; tint(.45, DARKP); far() or bar(PAINT, (x-.28, y, z+.19), (x+.28, y, z+.19), .028); near() and [bar(PAINT, (x+s*.28, y, z+.13), (x+s*.28, y, z+.19), .028) for s in (-1, 1)]
def current3():
    """Mast with three cables, one long rectifier house with its coolers and fins."""
    x0, x1, y0, y1 = .34, 3.42, .4, 7.02; banded(x0, x1, y0, y1, .40, 3.70, 4.35, .50, WHITE, (1.45, 2.10), COAT, 9); roof_fans(x0+.56, x1-.56, y0+.6, 3.62, 4.34, 1, 2, None, .62, .10)
    tint(1., PORC[G]); block(3.40, 3.50, .56, 1.24, BZ-.12, BZ+.42, COAT); near() and (tint(.5, STEELP), [box(ZINC, (3.505, y, z), (.03, .05, .05)) for y in (.61, 1.19) for z in (BZ-.07, BZ+.37)])
    k = 18 if near() else 10 if not far() else 1; tint(.62, STEELP); block(.24, .36, 3.3, 6.4, 2.38, 2.46, ZINC); block(.24, .36, 3.3, 6.4, 3.46, 3.54, ZINC)
    for i in range(k): tint((.95, .75)[i % 2], STEELP); w = 3.0/k; block(.22, .36, 3.35+w*i+w*.2, 3.35+w*i+w*.7, 2.46, 3.46, ZINC)
    soft(1.0, 2.76, 5.35, 6.42, .10, [(4.33, 0), (4.47, 0), (4.52, .05)], STAINLESS, INOX, 1.1, None, .04); ends = [(1.25, 5.88), (1.88, 5.88), (2.51, 5.88)]; [porcelain((*q, 4.50), .86, .14, 5) for q in ends]; soft(1.0, 2.76, 4.05, 5.05, .14, [(4.33, 0), (4.72, 0), (4.86, .12)], STAINLESS, INOX, 1., None, .06); steel_lid(1.06, 2.70, 5.41, 6.36, 4.523, .07); steel_lid(1.14, 2.62, 4.19, 4.91, 4.863, .08, 1., 'x', .5)
    steps(3.57, 5.42, 1.06, 5.4, 'E', .17, at=(1.3, 2.6, 3.55)); junction((x1, 3.6, 1.35), (1, 0, 0), 0, 1.0); junction((x1, 2.4, 1.35), (1, 0, 0), 1, 1.0)
    mast((.38, 7.26), 7.15, 6.35, (1.0, 1.8, 2.6), [(*q, 5.36) for q in ends])
def turned(at, w, levels, m, hue, v=1., skin=None, **k):
    with here(*at): return octo(w, levels, m, hue, v, skin, **k)
def feed3():
    """Brine tank, the filter house with the pump inside, the pipe that passes the washers' ladder and goes along under the raised walk."""
    c = (1.9, 9.); w = 1.42; sk = (1.9, 1.5, .5, .04); turned(c, w+.03, [(T, 0), (.75, 0)], STAINLESS, INOX, 1.05, None, c=.10); turned(c, w, [(.75, 0), (3.15, 0)], COAT, WHITE, 1., sk, c=.12); glass_ring(c, w-.02, 3.15, 3.75); turned(c, w, [(3.75, 0), (4.35, 0), (4.92, .50)], COAT, WHITE, 1., sk, c=.12, skip=('foot',)); turned(c, .55, [(4.90, 0), (5.02, 0), (5.06, .04)], STAINLESS, INOX, 1.1, None, c=.06)
    far() or [seam_ring(c, w, z) for z in (3.15, 3.75)]; relief((1.60, 9.42, 4.90), 2.2); u = V((1, -1, 0)).normalized(); s = V((1, 1, 0)).normalized()*.24; p = V((*c, 0))+u*(w+.20); ladder(p-s, p+s, T, 6.0, YELLOW, COAT, None); far() or (frame(.7), [bar(METAL, p+s*q+UP*z, p+s*q-u*d+UP*z, .05) for z, d in ((.6, .20), (2.0, .20), (4.1, .20), (4.95, .66)) for q in (-1, 1)])
    port_at('W', 9., .15, PIPE, inner=.55); ring_joint([((.40, 9., LOW), (1, 0, 0))], .15, PIPE); run([(1.9, 10.40, LOW), (1.9, 10.80, LOW)], .12, PIPE, (False, False)); ring_joint([((1.9, 10.57, LOW), (0, 1, 0))], .12, PIPE)
    x0, x1, y0, y1 = .35, 2.55, 10.74, 12.40; banded(x0, x1, y0, y1, .26, 2.35, 2.75, .26, WHITE, (1.25, 1.80), COAT, 5)
    for x in (.98, 1.42): turned((x, 11.12), .19, [(2.73, 0), (2.86, 0), (2.90, .04)], STAINLESS, INOX, 1.1, None, c=.03) if not far() else None
    motor_up((1.0, 11.75), 2.73, .20, .60, STEELP); feedline([(1.9, FY, 2.70), (1.9, FY, 3.30), (2.80, FY, 3.30), (2.80, FY, FEEDZ)], ((DRAINX, 15.72, DRAIN), (6.36, 15.72, DRAIN))); ring_joint([((2.80, FY, 1.9), UP)], .10, PIPE); valve((3.20, FY, FEEDZ), UP, .12, .28); prop(2.80, FY, T, FEEDZ-.09, .09); small_relief((.62, 11.1, 2.72), math.pi, .5)
def glass_ring(c, w, z0, z1):
    with here(*c): line = octo(w, [(z0, 0), (z1, 0)], COAT, '1c2326', .9, None, c=.12)[0]; far() or frame_posts(line, z0, z1, 1.2)
def seam_ring(c, w, z):
    with here(*c): tint(.95, STEELP); [bar(STAINLESS, corner8(w+.005, i, z), corner8(w+.005, i+1, z), .05) for i in range(8)]
def corner8(q, i, z): return polar(q/math.cos(math.pi/8), math.pi/4*(i-.5), z)
def cooler3():
    """The liquor tank under its air cooler. One pump sends the liquor under the hydrogen cells to the east edge, the other one through the cooler back to the feed tank."""
    c = (5.4, 15.72); w = 1.0; turned(c, w+.02, [(T, 0), (.60, 0)], STAINLESS, INOX, 1., None, c=.08); turned(c, w, [(.60, 0), (1.95, 0), (2.28, .34)], COAT, WHITE, 1., None, c=.10); small_relief((5.72, 15.36, 2.26), -1.2, .5); con.table(4.34, 6.46, (14.86, 16.62), 3.35, .13)
    con.louvred(4.18, 6.62, 14.52, 16.96, 3.35, 4.40, []); roof_fans(4.24, 6.56, 14.58, 16.90, 4.40, 2, 2, None, .74, .03); steps(6.80, 16.05, T, 5.5, 'E', .20, at=(3.55, 4.2)); far() or (frame(.7), [bar(METAL, (6.46, 16.29, z), (6.80, 16.29, z), .05) for z in (1.0, 2.2)])
    r = .125; y = 14.46; run([(c[0], 14.74, LOW), (c[0], y, LOW)], r, PIPE, (False, False)); pipe([(5.04, y, LOW), (5.76, y, LOW)], r, PIPE, ends=False); [inline_pump((x, y, LOW), (1, 0, 0), .8, STEELP) for x in (4.72, 6.10)]
    run([(6.42, y, LOW), (7.62, y, LOW), (7.62, 13., LOW), (11.5, 13., LOW)], r, PIPE, (False, False), .22); port_at('E', 13., .15, PIPE); ring_joint([((9.0, 13., LOW), (1, 0, 0))], r, PIPE); [prop(x, 13., T, LOW-r, .09) for x in (8.4, 10.5)]
    q = .09; run([(4.40, y, LOW), (4.03, y, LOW), (4.03, 16.0, LOW), (4.03, 16.0, 3.85), (4.22, 16.0, 3.85)], q, PIPE, (False, False), .17); ring_joint([((4.03, 16.0, 2.0), UP)], q, PIPE); h = 2.45; run([(4.22, 15.0, 3.85), (3.98, 15.0, 3.85), (3.98, 15.0, h), (3.98, 13.05, h), (3.405, 13.05, h), (3.405, 9.0, h), (3.29, 9.0, h)], .08, PIPE, (False, False), .11, every=3.); ring_joint([((3.405, 9.4, h), (0, 1, 0))], .08, PIPE)
    far() or (frame(.7), [bar(METAL, (3.405, y_, h-.105), (3.60, y_, h-.105), .05) for y_ in (10.15,)], bar(METAL, (3.98, 13.42, h-.105), (3.62, 13.36, h-.105), .05))
def hot_current():
    """The current of the hot cell: minus goes in through its south wall; plus climbs at the end of the copper row and crosses its roof to the bar of the electrodes."""
    x0, y0 = HOT[0], HOT[2]; busbar([(9.73, YN+.092, BZ), (9.73, y0-.005, BZ)], ends=0, joints_=0); tint(1., PORC[G]); block(9.45, 10.01, y0-.06, y0+.02, BZ-.14, BZ+.42, COAT); near() and (tint(.5, STEELP), [box(ZINC, (x, y0-.06, h), (.05, .03, .05)) for x in (9.50, 9.96) for h in (BZ-.09, BZ+.37)])
    z = 4.62; y = 12.6
    for q in (-.075, 0, .075): cu(XP+q-.019, XP+q+.019, y-.17, y+.01, BZ+.28, z, 1.+q)
    x = 8.86; busbar([(XP, y-.17, z), (XP, 14.62, z), (x, 14.62, z), (x, 16.24, z)], .24, joints_=1.6); porcelain((XE-.10, 13.3, z+.12), .08, .085, 1, '-X'); [porcelain((x, q, ROOF-.02), z-ROOF+.02, .10, 3) for q in (14.80, 15.90)]; tint(1., INSU); stand(XP, 12.95, (XP,), 'x', z=z) if False else None
def plug(p, out, r):
    """A flat bolted manhole: a short neck, a flange and its cover, 14 cm deep in all, so that it stays inside the deck's railing."""
    with spot(p, out):
        tint(.72, STEELP); rev(ZINC, [(-.1, r), (.06, r), (.06, r+.07)], 16); tint(.95, STEELP); rev(ZINC, [(.06, r+.07), (.14, r+.07), (.14, 0)], 16); tint(.4, DARKP); near() and [bar(PAINT, ((r+.035)*math.cos(a), (r+.035)*math.sin(a), .135), ((r+.035)*math.cos(a), (r+.035)*math.sin(a), .165), .035) for a in (math.tau*i/6 for i in range(6))]
def washers3():
    """A washer and, behind it, a drying column filled with beads for each gas. Two decks and one ladder serve all four."""
    top, r = 12.0, WASH[2]; X_, Y_ = WASH[:2], (13.9, 15.6)
    for port, x in zip((1., 3.), X_):
        c = (x, 13.9); d = (x, 15.6); n = 3 if near() else 2; sd = 32 if near() else 26 if not far() else 16; h = upright(c, r, top, STEELP, .5, .22, n, (9.3,), (9.45, 10.1), int(port), sd, .10, WHITE); k = upright(d, r, top, WHITE, .5, .22, n, (9.3,), None, int(port)+4, sd, .10)
        run([(x, 13.9, h-.03), (x, 13.9, 13.0), (x, 15.6, 13.0), (x, 15.6, k-.03)], .19, STEELP, (False, False), .42); ring_joint([((x, 13.9, h+.10), UP), ((x, 15.6, k+.10), UP)], .19, STEELP)
        gasbox3(port, x); a = math.radians(-100 if x < 2 else -132); hatch(at_c(c, r-.02, a, 1.75), polar(1, a), .26)
        [plug(at_c(d, r-.02, math.radians(q), z), polar(1, math.radians(q)), .22) for q, z in ((90, 1.9), (90, 8.0))]; small_relief(tuple(at_c(c, .36, 2.3, on_dome(r, top, r*.5, .36)-.02)), 2.3, .7); small_relief(tuple(at_c(d, .36, 2.3, on_dome(r, top, r*.5, .36)-.02)), 2.3, .7)
        [con.arm((x, 13.9+r-.03, z), (x, 15.6-r+.03, z), .09) for z in (3.4, 8.9)]
    y0, y1, a, b = 12.89, 16.40, .27, 3.32
    for z in (6.6, 11.2):
        holed(.22, 3.37, 12.84, 16.45, z, [(x, y, r+.07) for x in X_ for y in Y_], '7e7c79'); con.rails(side_landing(z)+[(a, y0, z), (a, y1, z), (b, y1, z), (b, y0, z), (2.42, y0, z)])
    frame(.8); [(bar(METAL, (x, y, T), (x, y, 11.0), .11), far() or box(METAL, (x, y, T+.03), (.18, .18, .06))) for x in (.30, 3.24) for y in (13.24, 16.30)]
    ladder((2.41, 12.70, 0), (2.89, 12.70, 0), T, 5.0, YELLOW, COAT, None); ladder((2.41, 12.70, 0), (2.89, 12.70, 0), 5.0, 12.3, YELLOW, COAT, (0, -1, 0))
    if not far():
        frame(.7); [bar(METAL, (2.65+q, 12.70, z), (2.65+q, 12.90, z), .05) for q in (-.24, .24) for z in (6.52, 11.12)]
        for z in (2.3, 3.7, 5.2, 8.0, 9.6): [bar(METAL, (2.65+q, 12.70, z), (2.65+q, 13.9-math.sqrt(r*r-(q-.02)**2)+.03, z), .05) for q in (-.24, .24)]
    thin_riser(3.37, 10.88); [con.arm((2.22, 12.88, h), (2.22, FY, h), .06) for h in (6.5,)]
    if near(): lamp(3.2, 16.27, 11.2, 1.95)
def gasbox3(port, x):
    """Behind each drying column a low cased meter and valve, from which the gas leaves straight over the north edge."""
    (a, b), c, d = (.51, 1.44) if port < 2 else (2.37, 3.30), 16.50, 17.14; soft(a+.05, b-.05, c+.05, d-.05, .08, [(T, 0), (.27, 0)], STAINLESS, INOX, 1., None, .03); soft(a, b, c, d, .10, [(.27, 0), (.90, 0), (.98, .08)], COAT, WHITE, 1., None, .04)
    tint(.35, DARKP); near() and [block(b-.004, b+.008, c+.14, d-.14, z, z+.035, PAINT) for z in (.42, .50, .58, .66)]
    pipe([(x, 16.10, .70), (x, c+.05, .70)], .18, STEELP, ends=False); tint(.6, STEELP); far() or towers.collar((x, 16.33, .70), (0, 1, 0), .18, STEELP, 1.5, .10); pipe([(port, d-.05, PORT), (port, 17.52, PORT)], .18, STEELP, ends=False); port_at('N', port, .18, STEELP, PORT, .52)
def lift_doors():
    """Sheet joints, a door at the foot and a hatch higher up on the two sides of the bucket lift that one sees."""
    if near(): tint(.95, 'd8d6d0'); [block(*q, COAT) for q in ((7.30, 7.70, 16.675, 16.70, .35, 1.05), (7.34, 7.66, 16.675, 16.70, 3.9, 4.3), (7.175, 7.20, 16.80, 17.20, 3.9, 4.3))]; tint(.4, DARKP); [box(PAINT, p, (.05, .03, .10)) for p in ((7.64, 16.665, .7), (7.61, 16.665, 4.1))]
def hot3():
    """The hot cell: closed and lined, three electrodes in its roof with a small davit of their own, fed by a closed screw and a bucket lift; the metal leaves by a covered channel, the gas by a box on the north wall."""
    x0, x1, y0, y1 = HOT; ex = 9.36; E_ = (15.06, 15.64, 16.22); banded(x0, x1, y0, y1, .32, 3.55, ROOF, .42, WHITE, (2.72, 3.10), COAT, 21); L = lambda a, b, o, m, h, v: soft(x0-o, x1+o, y0-o, y1+o, .32, [(a, 0), (b, 0)], m, h, v, None, .10)
    L(.75, 1.30, .015, COAT, '4a4c4c', .9)
    for y in E_:
        with here(ex, y): tint(.75, STEELP); rev(ZINC, [(ROOF-.03, .28), (ROOF+.09, .28), (ROOF+.09, .23), (ROOF+.34, .23), (ROOF+.38, .20), (ROOF+.38, .15)], 20); near() and bolts(ROOF+.10, .255, 8, .035); tint(1., PORC[G]); far() or rev(COAT, [(ROOF+.30, .22), (ROOF+.42, .215), (ROOF+.42, .15)], 16); tint(.62, '4a4a4b'); rev(COAT, [(ROOF+.30, .15), (5.28, .15), (5.33, .11), (5.33, 0)], 16)
        for q in ((ex-.19, ex+.19, y-.18, y-.135), (ex-.19, ex+.19, y+.135, y+.18), (ex-.19, ex-.135, y-.135, y+.135), (ex+.135, ex+.19, y-.135, y+.135)): cu(*q, 4.80, 5.04, 1.05)
        cu(8.86-.09, ex-.19, y-.05, y+.05, 4.86, 4.92, 1.1); near() and (tint(.5, STEELP), [box(ZINC, (ex+q, y-.19, 4.92), (.05, .04, .05)) for q in (-.12, .12)])
    # the davit: a post on a turning foot, an arm with a small hoist; it reaches all three electrodes
    dx, dy = 10.45, 15.64; tint(.8, STEELP); block(dx-.26, dx+.26, dy-.26, dy+.26, ROOF-.02, ROOF+.06, ZINC); tint(1., YELLOW)
    with here(dx, dy): rev(COAT, [(ROOF+.06, .17), (ROOF+.30, .17), (ROOF+.34, .10), (7.10, .10), (7.10, 0)], 18); near() and (tint(.5, STEELP), bolts(ROOF+.08, .22, 8, .04))
    tint(1., YELLOW); bar(COAT, (dx+.12, dy, 7.02), (dx-1.36, dy, 7.02), .12, .16); far() or bar(COAT, (dx-.05, dy, 6.35), (dx-.75, dy, 6.96), .08); tint(.75, DARKP); box(PAINT, (ex, dy, 6.86), (.30, .20, .20)); motor_on((ex+.14, dy, 6.84), (1, 0, 0), .075, .20, STEELP); tint(.42, '3a3d3f'); bar(PAINT, (ex, dy, 6.76), (ex, dy, 5.72), .03); tint(1., YELLOW); far() or box(COAT, (ex, dy, 5.66), (.12, .10, .16)); tint(.5, STEELP); far() or bar(ZINC, (ex, dy, 5.60), (ex, dy, 5.48), .05)
    # screw, bucket lift, hopper
    z = 1.3; port_at('W', 17., .24, STEELP, z, .6); pipe([(.5, 17., z), (7.22, 17., z)], .24, STEELP, ends=False); ring_joint([((x, 17., z), (1, 0, 0)) for x in (2.10, 4.15)], .24, STEELP); [prop(x, 17., T, z-.22, .11) for x in (1.95, 5.4)]; tint(.8, STEELP); far() or [block(x, x+.5, 16.84, 17.16, z+.20, z+.30, ZINC) for x in (1.3, 3.4, 5.9)]
    soft(7.2, 7.8, 16.7, 17.3, .07, [(T, 0), (5.72, 0), (5.87, .08)], COAT, 'c4c2bc', 1., None, .03); lift_doors(); tint(.6, STEELP); far() or [block(7.17, 7.83, 16.67, 17.33, h, h+.07, ZINC) for h in (1.75, 3.4, 5.05)]; motor_on((7.2, 17., 5.58), (-1, 0, 0), .13, .34, STEELP); frame(.75); block(7.80, 8.02, 16.90, 17.10, z-.15, z+.15, METAL); block(7.84, 7.99, 16.92, 17.08, T, z-.15, METAL); motor_up((7.92, 17.), z+.15, .09, .30, STEELP);      # the screw's own gearbox and motor stand behind the lift's foot
    con.arm((7.8, 17.0, 3.0), (x0+.04, 17.0, 3.0), .10); a, b = 8.56, 9.18; c, d = 16.62, 17.08
    pipe([(7.72, 16.86, 5.67), (8.62, 16.86, 4.77)], .12, STEELP, ends=False); ring_joint([((8.06, 16.86, 5.33), (1, 0, -1))], .12, STEELP); tint(.8, STEELP); block(a-.04, b+.04, c-.04, d+.04, ROOF-.02, ROOF+.12, ZINC); soft(a, b, c, d, .08, [(ROOF+.12, .06), (4.55, 0), (5.02, 0), (5.10, .06)], STAINLESS, INOX, 1.1, None, .03)
    steps(7.90, 15.9, T, 5.3, 'W', .22, at=(.9, 2.2, 3.3)); far() or (frame(.7), [bar(METAL, (7.90, 15.9+q, ROOF+.03), (8.56, 15.9+q, ROOF+.03), .05) for q in (-.24, .24)])
    # peephole, louvres, waste gas, nitrogen
    with spot((x1-.02, 15., 2.02), 'X'): tint(.7, STEELP); rev(ZINC, [(0, .30), (.10, .30), (.12, .26), (.12, .17), (.05, .15)], 22); near() and bolts(.115, .235, 10, .04); tint(1.); rev(MELT, [(.055, .16), (.056, 0)], 20); far() or rev(PANE, [(.09, .17), (.091, 0)], 20)
    tint(.35, DARKP); block(x1-.01, x1+.01, 15.78, 17.05, 1.45, 2.55, PAINT); k = 9 if near() else 5 if not far() else 2
    for i in range(k): tint(.9, STEELP); block(x1, x1+.085, 15.80+1.23*(i+.2)/k, 15.80+1.23*(i+.75)/k, 1.48, 2.52, ZINC)
    soft(8.52, 9.48, y1-.06, y1+.14, .08, [(2.72, 0), (3.68, 0)], STAINLESS, INOX, 1., None, .04); port_at('N', 9., .29, STEELP, 3.2, .36); small_relief((10.7, 16.75, ROOF-.02), .4, .7); small_relief((10.7, 14.86, ROOF-.02), -.6, .7)
    n = .07; port_at('S', 11., n, STEELP, PORT, .25); w = [(11., .26, PORT), (11.80, .26, PORT), (11.80, .60, PORT), (11.80, .60, .30), (11.80, 13.88, .30), (11.80, 13.88, 1.72), (11.0, 13.88, 1.72), (11.0, y0+.04, 1.72)]; run(w, n, STEELP, (False, False), .12, every=99); ring_joint([((11.80, y, .30), (0, 1, 0)) for y in (4.6, 9.2)]+[((11.0, y0-.12, 1.72), (0, 1, 0))], n, STEELP); valve((11.80, 2.0, .30), UP, .09, .20); [prop(11.80, y, T, .23, .07) for y in (1.2, 3.6, 6.2, 8.0, 10.2, 12.4)]; tint(1., STEELP); far() and [bar(ZINC, u, v, .12) for u, v in zip(w, w[1:])]
    channel3(x1-.04)
def channel3(x):
    """A covered channel, lined with brick, for the liquid metal; its open end stands exactly on the edge."""
    y0, y1 = 14.52, 15.48; zc = PORTM; tint(.55); block(x, 11.99, y0+.14, y1-.14, T, zc-.32, CON); tint(.8, STEELP); block(x, 11.985, y0, y1, zc-.32, zc-.25, ZINC); [block(x, 11.985, *q, zc-.25, zc+.24, ZINC) for q in ((y0, y0+.07), (y1-.07, y1))]; tint(.62, 'a08f7e'); [block(x, 11.99, *q, zc-.25, zc+.20, CON) for q in ((y0+.07, y0+.25), (y1-.25, y1-.07))]; block(x, 11.99, y0+.25, y1-.25, zc-.25, zc-.12, CON)
    tint(1.); block(x, 11.98, y0+.25, y1-.25, zc-.12, zc-.03, MELT); tint(.5, '4a2418'); [block(x, 11.975, *q, zc-.03, zc-.018, PAINT) for q in ((y0+.25, y0+.30), (y1-.30, y1-.25))]; tint(1., STEELP); soft(x, 11.86, y0-.05, y1+.05, .05, [(zc+.24, 0), (zc+.36, 0), (zc+.40, .05)], STAINLESS, INOX, 1., None, .03); far() or (tint(.5, STEELP), [box(IRON, (x+.28, y, zc+.42), (.20, .05, .05)) for y in (14.8, 15.2)])
PORTM = .80
def cases3():
    """The washer in the south, open under the crane, its rolled cover in a drum in front; the plate rack in the north, shut by two sliding halves."""
    a, b = RINSE-.74, RINSE+.74; x0, x1 = 4.27, 6.73; L = lambda p, q, lv, m, hue, o=0., skip=(): soft(x0-o, x1+o, p-o, q+o, .12, lv, m, hue, 1., None, .05, skip); c, d = 11.52, 12.74
    for p, q in ((a, b), (c, d)):
        n_ = ('top', 'foot'); L(p, q, [(T, 0), (.60, 0)], STAINLESS, INOX, .012, n_); lo = L(p, q, [(.60, 0), (.95, 0)], COAT, WHITE, 0., n_); L(p, q, [(.95, 0), (1.55, 0)], COAT, '1c2326', -.015, n_); hi = L(p, q, [(1.55, 0), (RIM-.06, 0)], COAT, WHITE, 0., n_); seam(lo[1]); seam(hi[0])
        w = .10; tint(1.05, STEELP); [block(*r_, RIM-.06, RIM+.06, STAINLESS) for r_ in ((x0-.02, x1+.02, p-.02, p+w), (x0-.02, x1+.02, q-w, q+.02), (x0-.02, x0+w-.05, p+w, q-w), (x1-w+.05, x1+.02, p+w, q-w))]
    basin(x0, x1, a, b, RIM-.05, .065, POOL, 'c9c9c1', 1.); comb(ZINC, STEELP); rinse_water((a+.13, b-.13), RIM-.10, x0)
    for s in (-1, 1): y = RINSE+s*(W/2+OVER-.035); tint(.8, STEELP); bar(ZINC, (x0+.05, y, RIM+.02), (x1-.05, y, RIM+.02), .055, .12); tint(1., RUBBER); bar(COAT, (x0+.28, y, RIM+.09), (x1-.12, y, RIM+.09), .055, .02)
    zc = RIM-.42
    with spot((x0+.06, a-.20, zc), 'X'):       # the rolled cover, well below the bare bars
        w = x1-x0-.12; bright([(.02, .15), (w-.02, .15)], None, 1., 28); tint(.55, DARKP); [rev(PAINT, [(z, .15), (z, .185), (z+.03, .185), (z+.03, .15)], 24) for z in (0, w-.03)]; cover(w, .185, '3a3f41'); cover(0, .185, '3a3f41', None, 0, -1); far() or cyl((0, 0, w), 'Z', .065, .035, '7f8482', ZINC, 14)
        if near(): tint(.55, DARKP); [bar(PAINT, polar(.150, q, .05), polar(.150, q, w-.05), .018, .034) for q in (math.tau*i/7 for i in range(7))]
    frame(.7); far() or [bar(METAL, (x, a+.02, zc-.24), (x, a-.20, zc-.12), .05) for x in (x0+.09, x1-.09)]; motor_on((x0+.06, a-.20, zc), (-1, 0, 0), .09, .20, STEELP)
    m = (x0+x1)/2; white_cover(x0+.08, m-.01, c+.07, d-.07, RIM+.06); steel_cover(m+.01, x1-.08, c+.07, d-.07, RIM+.06, RIM+.20, .10, 1., 'x', .34, 4)
def walk3(z=1.05):
    """The raised walk along the west side of the cells, over the feed pipe, with a stair at each end. From it one climbs to the roof of the rectifier house."""
    a, b = 3.76, 4.24; m = METAL; tint(1., '7e7c79'); block(a, b, 3.0, 12.1, z-.05, z, PAINT); near() and (tint(.6, '636260'), [block(a+.02, b-.02, y-.012, y+.012, z, z+.005, PAINT) for y in (3.12+.24*i for i in range(38))]); frame(.75); [bar(m, (x, 3.0, z-.12), (x, 12.1, z-.12), .05, .14) for x in (a+.03, b-.03)]
    for y in (3.36, 5.9, 8.67, 11.5): [(bar(m, (x, y, T), (x, y, z-.12), .06), far() or box(m, (x, y, T+.02), (.10, .16, .04))) for x in (a+.03, b-.03)]
    stair(a+.02, b-.02, 2.25, 3.0, z, 3, FRAME, METAL); stair(a+.02, b-.02, 12.85, 12.1, z, 3, FRAME, METAL); con.rails([(a+.03, 3.02, z), (a+.03, 5.08, z)]); con.rails([(a+.03, 5.76, z), (a+.03, 12.08, z)]); w = .055 if not far() else .085; tint(1., '94928e')
    for u, v in ((2.30, 3.02), (12.80, 12.08)): [bar(COAT, (a+.03, u, T+.05+h), (a+.03, v, z+h), w) for h in ((1.1, .6) if not far() else (1.1,))]; bar(COAT, (a+.03, u, T+.05), (a+.03, u, T+1.15), w)
# The hall. Its ribs are drawn between an outer and an inner outline; the crane keeps 5 to 6 cm to them.
OUT_ = [(3.52, T), (3.52, 9.3), (4.0, 10.0), (6.3, 10.0), (7.48, 8.72), (7.48, T)]; IN_ = [(3.68, T), (3.68, 9.2), (4.12, 9.75), (6.18, 9.75), (7.32, 8.6), (7.32, T)]
def under(x): return 9.2+(x-3.68)*1.25 if x < 4.12 else 9.75 if x < 6.18 else 9.75-(x-6.18)*1.15/1.14
def slope(q, o=0.): return 7.40+(6.25-7.40)*q+o*.735, 8.63+(9.90-8.63)*q+o*.678
def pane(q, m, v=1.): tint(v); faces(m, q, [tuple(range(len(q))), tuple(range(len(q)))[::-1]])
def hall3():
    """The hall over the copper row: five slim pale ribs, a closed strip of roof with four small coolers, glass on both sides above the crane, on the roof and in the gables. Below the crane's rails it is open."""
    fr = lambda a, b, w=.045: (tint(.85, DARKP), bar(PAINT, a, b, w if not far() else .07)); w = .11; ys = POSTS
    for y in ys:
        n = len(OUT_); q = [(x, y+s*w, z) for s in (-1, 1) for x, z in OUT_+IN_]; m = 2*n; c = [lin(WHITE, .80 if z < 1 else 1.) for _, _, z in q]
        faces(COAT, q, [f for i in range(n-1) for f in ((i, n+i, n+i+1, i+1), (m+i, m+i+1, m+n+i+1, m+n+i), (i, i+1, m+i+1, m+i), (n+i, m+n+i, m+n+i+1, n+i+1))], False, c); tint(.7, STEELP); far() or [block(a, b, y-.16, y+.16, T, T+.05, ZINC) for a, b in ((3.47, 3.73), (7.28, 7.50))]
        near() and (tint(.5, STEELP), [box(ZINC, (x, y+s*.135, T+.07), (.05, .04, .05)) for x in (3.52, 3.68, 7.32, 7.46) for s in (-1, 1)])
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        a, b = y0+w, y1-w; tint(1., WHITE); block(4.04, 4.90, a, b, 9.84, 10.0, COAT); g.hexa(COAT, [(3.54, a, 9.27), (3.66, a, 9.20), (3.66, b, 9.20), (3.54, b, 9.27), (4.04, a, 10.0), (4.10, a, 9.85), (4.10, b, 9.85), (4.04, b, 10.0)]); block(3.54, 3.67, a, b, 9.05, 9.27, COAT); tint(1., STEELP); block(4.86, 4.96, a, b, 9.80, 10.03, STAINLESS)
        k = 3; Y_ = [a+(b-a)*j/k for j in range(k+1)]; e = random.Random(i+2)
        for u, v in zip(Y_, Y_[1:]):
            for q0, q1, m in ((0., .5, HALL), (.5, 1., SKY)): (xa, za), (xb, zb) = slope(q0), slope(q1); pane([(xa, u, za), (xa, v, za), (xb, v, zb), (xb, u, zb)], m, e.uniform(.88, 1.06))
            pane([(6.25, u, 9.91), (6.25, v, 9.91), (4.94, v, 9.91), (4.94, u, 9.91)], SKY, e.uniform(.90, 1.06)); pane([(7.40, u, 7.2), (7.40, v, 7.2), (7.40, v, 8.63), (7.40, u, 8.63)], HALL, e.uniform(.88, 1.06)); pane([(3.60, u, 7.2), (3.60, v, 7.2), (3.60, v, 9.05), (3.60, u, 9.05)], HALL, e.uniform(.88, 1.06))
        for j, q in enumerate(Y_): q += .022*(j == 0)-.022*(j == k); (xa, za), (xb, zb) = slope(0, .02), slope(1, .02); fr((xa, q, za), (xb, q, zb)); fr((7.41, q, 7.2), (7.41, q, 8.63)); fr((3.59, q, 7.2), (3.59, q, 9.05)); fr((6.25, q, 9.93), (4.96, q, 9.93))
        for q in (0., .5, 1.): x, z = slope(q, .02); fr((x, a, z), (x, b, z), .07 if q != .5 else .045)
        [fr((x, a, z), (x, b, z), t) for x, z, t in ((7.41, 7.2, .07), (7.41, 7.92, .045), (3.59, 7.2, .07), (3.59, 8.12, .045), (5.6, 9.93, .045))]
    for y in (ys[0], ys[-1]):
        z0, zm = 7.6, 8.62; end = lambda z: 7.32 if z <= 8.6 else 6.18+(9.75-z)*1.14/1.15; X = [3.68, 4.6, 5.5, 6.4, 7.32]
        pane([(3.68, y, z0), (7.32, y, z0), (7.32, y, 8.6), (3.68, y, 8.6)], HALL, .97); pane([(3.68, y, 8.6), (7.32, y, 8.6), (6.18, y, 9.75), (4.12, y, 9.75), (3.68, y, 9.2)], SKY if y < 5 else HALL, .95)
        fr((3.68, y, z0), (7.32, y, z0), .08); fr((3.68, y, zm), (end(zm), y, zm)); [fr((x, y, z0), (x, y, under(x))) for x in X[1:-1]]
    [small_fan(4.47, y, 9.98, .30) for y in (2.35, 3.25, 11.30, 12.20)]
    y = 10.52; x = 3.26; ladder((x, y-.24, 0), (x, y+.24, 0), T, 5.0, YELLOW, COAT, None); ladder((x, y-.24, 0), (x, y+.24, 0), 5.0, 11.1, YELLOW, COAT, (-1, 0, 0))
    if not far(): frame(.7); [(bar(METAL, (x+.03, y-.27, z), (x+.03, y+.27, z), .05), bar(METAL, (x+.03, y-.27, z), (3.56, 10.2, z), .05)) for z in (1.2, 3.3, 5.0, 6.8)]; [bar(METAL, (x, y+q, z), (h, y+q, z), .05) for q in (-.24, .24) for z, h in ((7.2, 3.57), (9.16, 3.56), (9.95, 4.06))]
def runway3():
    """The crane's two beams on brackets of the ribs."""
    z = RAIL_; y0, y1 = 1.20, 13.46; tint(.7, '30373a'); block(7.085, 7.122, 1.4, 13.2, z-.36, z-.24, PAINT)      # the slim conductor rail from which the bridge takes its current
    for x, a, b in ((3.83, 3.74, 3.92), (7.22, 7.12, 7.31)):
        tint(1., YELLOW); block(a, b, y0, y1, z-.45, z-.12, COAT); tint(.62, STEELP); block(x-.035, x+.035, y0, y1, z-.12, z, ZINC); far() or [block(*((3.66, b) if x < 5 else (a, 7.34)), y-.10, y+.10, z-.62, z-.45, COAT) for _ in (tint(.9, WHITE),) for y in POSTS]
        tint(.6, DARKP); [block(x-.09, x+.09, *q, z-.12, z+.26, PAINT) for q in ((y0, y0+.08), (y1-.08, y1))]
def bridge3():
    """The travelling bridge with its trolley and the fixed outer tubes of the two masts. No cab, no driver."""
    L0, L1 = 3.83-HX, 7.22-HX
    for x in (L0, L1): tint(.97, YELLOW); block(x-.08, x+.08, -.78, .78, .10, .36, COAT); tint(.6, STEELP); far() or [cyl((x-.05, s*.55, .115), 'X', .115, .10, STEELP, ZINC) for s in (-1, 1)]; far() or [block(x-.07, x+.07, *sorted((s*.78, s*.83)), .14, .30, PAINT) for s in (-1, 1)]
    for x, s in ((L0, 1), (L1, -1)): motor_on((x+s*.08, .57, .22), (s, 0, 0), .08, .20, STEELP)      # each end drives one of its wheels
    tint(.7, DARKP); block(L1-.17, L1-.14, -.06, .06, -.36, .24, PAINT); far() or block(L1-.17, L1-.08, -.06, .06, .12, .24, PAINT)
    pr = [(3.75, .28), (7.26, .28), (7.26, .40), (6.66, .90), (4.34, .90), (3.75, .62)]; tint(1., YELLOW); [slab_(COAT, [(x-HX, z) for x, z in pr], s*.45-.11, s*.45+.11) for s in (-1, 1)]; tint(.7, '30373a'); far() or [block(-1.15, 1.15, *sorted((s*.555, s*.572)), .46, .72, COAT) for s in (-1, 1)]; tint(.6, STEELP); [bar(ZINC, (-1.12, s*.45, .925), (1.12, s*.45, .925), .05) for s in (-1, 1)]
    soft(-.62, .62, -.66, .66, .16, [(.95, 0), (1.32, 0), (1.52, .15)], COAT, WHITE, 1., None, .06); soft(-.635, .635, -.675, .675, .16, [(1.06, 0), (1.20, 0)], COAT, '1c2326', .9, None, .06); soft(-.36, .36, -.40, .40, .08, [(1.50, 0), (1.60, 0), (1.63, .04)], STAINLESS, INOX, 1.1, None, .03)
    tint(.8, STEELP); [block(q-.085, q+.085, -.085, .085, -.60, .97, STAINLESS) for q in (-.32, .32)]; tint(.6, DARKP); far() or [block(q-.105, q+.105, -.105, .105, -.62, -.54, PAINT) for q in (-.32, .32)]; far() or bar(PAINT, (-.24, 0, .10), (.24, 0, .10), .07, .10)
def mast3():
    """The middle lengths of the two telescopes: they rise half as fast as the rack. Origin: the middle of the plates at their foot."""
    tint(1.05, STEELP); [block(q-.062, q+.062, -.062, .062, 5.50-HANG, 8.0-HANG, STAINLESS) for q in (-.32, .32)]; tint(.6, DARKP); far() or [block(q-.078, q+.078, -.078, .078, 5.48-HANG, 5.54-HANG, PAINT) for q in (-.32, .32)]
def gripper(z):
    """The gripper's head with the inner tubes of the telescopes."""
    tint(.75, DARKP); block(-.78, .78, -.25, .25, z, z+.12, PAINT); tint(.8, STEELP); [block(q-.042, q+.042, -.042, .042, z+.12, 7.85-HANG, STAINLESS) for q in (-.32, .32)]; tint(1., YELLOW); far() or [block(q-.10, q+.10, -.262, .262, z+.02, z+.10, COAT) for q in (-.62, .62)]
def g3(): return [ground3, mainbars, plate_cells3, hydrogen3, lye3, current3, feed3, cooler3, washers3, hot3, hot_current, cases3, walk3, hall3, runway3, lines3]
def lines3(): a, b = CELLS; headers(2.88, .16, STEELP, ((a, 13.08, 5.0), (a, 13.9, 5.0), (a, 13.9, 2.88)), ((b, 9.55, 5.44), (b, 9.55, 5.82), (b, 13.0, 5.82), (7.58, 13.0, 5.82), (7.58, 13.0, 2.88))); washer_drains(); hood(XN-.19, XN+.19, 12.74, 13.40); hood(a-.38, a+.38, YN-.19, YN+.17)
# ------------------------------------------------------------------ grade 1: vats, bathtub iron and brick under old rails, about 1960
TANKS = (4.45, 7.35, 10.25)                           # middles of the three patched gas cells
ZINCY = '8f9a9c'
def old(v=.6): tint(v)
def old_valve(p, turn, size=1.):
    """A safety valve held down by a weight on an arm."""
    if not far(): return con.weighted(p, turn, size)
    old(.6); bar(RUST, V(p)-UP*.05, V(p)+UP*.45*size, .16*size)
def run1(top, side, out, w, L, base, e):
    """A thin run of rust below a hoop: brown at its head, narrower and fainter downwards. `base` is the paint of the very plate it lies on."""
    o = V(out)*(.007 if near() else .02); k = e.uniform(.70, .95); c = [q*.80 for q in base]; s = V(side); bend_ = s*e.uniform(-.4, .4)*w; d = V((0, 0, -L)); u, v = con.CLEAN[0]; p = [top+o-s*w/2, top+o+s*w/2, top+o+s*w*.30+bend_+d*.45, top+o+bend_*1.6+d, top+o-s*w*.28+bend_+d*.38]
    faces(PAINT, p, [(1, 0, 4, 3, 2)] if s.cross(d).dot(V(out)) > 0 else [(0, 1, 2, 3, 4)], False, [blend(c, con.RUN, q) for q in (k, k, k*.8, .30, k*.8)], [(u, 1-v)]*5)
def shell1(r, z0, z1, hue, seed, runs, odd, n):
    """One course of old plates round a vessel, as contactor_plant_builder.riveted draws it. Returns the paint at a given angle, for the rust that runs over it."""
    e = random.Random(seed); off = e.uniform(0, .6); nx, ny = (7, 5) if near() else (3, 2) if not far() else (2, 1); step = math.tau/n; B_ = []
    for i in range(n):
        base = lin(e.choice(con.FADE) if e.random() < odd else hue, e.uniform(.72, 1.06)); B_.append(base); u, w = e.random(), e.random(); a0 = off+step*i; P_, C_, U_ = [], [], []
        for k in range(ny+1):
            for q in range(nx+1): a, z = a0+step*q/nx, z0+(z1-z0)*k/ny; P_.append(polar(r, a, z)); C_.append(towers.weather(blend(base, con.STAIN, e.uniform(.18, .5) if (q in (0, nx) or k in (0, ny)) and not far() else e.uniform(.0, .10)), a, z, r, runs)); U_.append(((a-a0)*r*.42+u, 1-w+(z-z0)*.42))
        faces(PAINT, P_, [(k*(nx+1)+q, k*(nx+1)+q+1, (k+1)*(nx+1)+q+1, (k+1)*(nx+1)+q) for k in range(ny) for q in range(nx)], True, C_, U_)
        if near(): tint(.55, hue); bar(PAINT, polar(r+.004, a0, z0), polar(r+.004, a0, z1), .07, .025); tint(.5); [box(RUST, polar(r+.018, a0, z0+(z1-z0)*(k+.5)/4), (.035, .04, .04), a0) for k in range(4)]
    return lambda a: B_[int(((a-off) % math.tau)/step) % n]
def drips1(r, z, n, seed, base, most=1.0):
    if far(): return
    e = random.Random(seed)
    for i in range(n if near() else n//2): a = math.tau*(i+e.uniform(-.45, .45))/n; run1(polar(r, a, z), polar(1, a+math.pi/2), polar(1, a), e.uniform(.022, .05), .12+(most-.12)*e.random()**2, base(a), e)
def plated1(o, a, b, n, m, hues, seed):
    """contactor_plant_builder.plated with its rust thinner and browner."""
    o, a, b = V(o), V(a), V(b); keep = con.drip; con.drip = lambda top, side, out, w, L, base, e: run1(top, V(side), out, min(w*.65, .05), L, base, e)
    try: con.plated(o, a, b, n, m, hues, seed)
    finally: con.drip = keep
def ground1(): ground([((9.2, 5.), 3.2, .9), ((9.2, 9.5), 3., .9), ((9.2, 1.6), 2., .9), ((7.4, 13.), 2.4, .8), ((5.8, 6.), 2.5, .6), ((2., 11.), 2.2, .7), ((2., 2.6), 2.4, .8), ((2, 15.), 2.6, .7), ((9.6, 15.6), 2.4, .5), ((5.4, 1.8), 1.7, 1.), ((5.4, 14.2), 1.4, .9), ((2.2, 12.8), 1.3, .9), ((11.2, 2.2), 1.1, .8)])
def slats(x0, x1, y0, y1, z0, z1, wide, v, seed, t=.07):
    """Upright boards round a box; each has its own shade and stands a little prouder or lower than the next."""
    e = random.Random(seed); k = 1. if near() else 2. if not far() else 5.
    for a, b, c, along in ((x0, x1, y0, 'x'), (x0, x1, y1-t, 'x'), (y0+t, y1-t, x0, 'y'), (y0+t, y1-t, x1-t, 'y')):
        n = max(2, round((b-a)/(wide*k)))
        for i in range(n): p, q = a+(b-a)*(i+.02)/n, a+(b-a)*(i+.98)/n; o = e.uniform(-.008, .008); h = z1+e.uniform(-.02, .012); con.plank(*((p, q, c+o, c+t+o) if along == 'x' else (c+o, c+t+o, p, q)), z0, h, 'z', v*e.uniform(.78, 1.2), e)
def iron_band(x0, x1, y0, y1, z, h=.08, o=.03):
    """A flat iron strap round a box, bolted at the corners."""
    old(.58); [block(*q, z-h/2, z+h/2, RUST) for q in ((x0-o, x1+o, y0-o, y0+.01), (x0-o, x1+o, y1-.01, y1+o), (x0-o, x0+.01, y0, y1), (x1-.01, x1+o, y0, y1))]; near() and [box(RUST, (x, y, z), (.05, .05, .05)) for x in (x0+.12, (x0+x1)/2, x1-.12) for y in (y0-o, y1+o)]+[box(RUST, (x1+o, y, z), (.05, .05, .05)) for y in (y0+.15, (y0+y1)/2, y1-.15)]
def plate_cells1():
    """Seven copper vats, each of another origin: tarred timber, bathtub iron, brick lined with tiles. Four stand in the western row, whose second one is open under the hoist, three in the eastern row."""
    for k, (x0, x1, y, east) in enumerate([(X0, X1, y, False) for y in CY]+[(8.0, 10.4, y, True) for y in EAST]):
        a, b = y-1., y+1.; z1 = RIM-.09; t = .12
        if k in (0, 3, 5): brickwork_(x0+.15, x1-.15, a+.15, b-.15, T, .50, 60+k); slats(x0, x1, a, b, .50, z1, .19, .40, 70+k); [iron_band(x0, x1, a, b, z) for z in (.74, 1.40)]; inner = '3b3834'; rim(x0-.03, x1+.03, a-.02, b+.02, z1, RIM, .15, COAT, '453f3a')
        elif k in (1, 6):
            hue, patch = (con.FADE[7], con.FADE[1]) if k == 1 else (con.FADE[1], con.FADE[0]); [con.beam((x0+q, a+.05, .27), (x0+q, b-.05, .27), .22, .24, .8) for q in (.4, 1.2, 2.0)]
            for i, (o, u, n) in enumerate((((x0, a, .39), (x1-x0, 0, 0), 2), ((x1, a, .39), (0, b-a, 0), 2), ((x1, b, .39), (x0-x1, 0, 0), 2), ((x0, b, .39), (0, a-b, 0), 2))): plated1(o, u, (0, 0, z1-.39), n, 1, (hue, hue, con.FADE[0]), 41+i+k)
            inner = 'c4c0b2'; rim(x0-.05, x1+.05, a-.05, b+.05, z1, RIM, .17, COAT, 'bdb8a9' if k == 1 else '8fa0a6'); far() or plated1((x1+.02, y-.5, .70), (0, .85, 0), (0, 0, .62), 1, 1, (patch,), 9)
        else: brickwork_(x0, x1, a, b, T, z1, 63+k, 'T'); inner = 'a9b0aa'; rim(x0-.02, x1+.02, a-.02, b+.02, z1, RIM, .20, COAT, '8f948d'); t = .18; near() and (tint(.45, '55524c'), [block(x-.008, x+.008, q-.10, q+.10, RIM, RIM+.003, PAINT) for x in (x0+.3*i for i in range(1, 8)) for q in (a+.08, b-.08)])
        basin(x0, x1, a, b, z1+.02, t, LEVEL, inner); contacts(a+.12, b-.12, x0, x1, east); k != OPEN and plates(y, RIM+.13-H, .85 if k in (3, 5) else 1., seed=k, cut=LEVEL-.02, x0=x0, x1=x1)
def brickwork_(x0, x1, y0, y1, z0, z1, seed, holes=''): liquid.brickwork(x0, x1, y0, y1, z0, z1, seed, (), .5, holes)
def pots1():
    """Two old boilers for each gas: in the first it bubbles through water, in the second it leaves its drops."""
    for x, h1, h2, s in ((3., 0, 2, 3), (1., 7, 1, 8)):
        for y, h, z in ((13.9, h1, 0), (15.95, h2, 1)):
            r = .72; H_ = con.FADE[h]; runs = con.runs_(r, (1.6, 2.72, 2.72), s+z, 22)
            with here(x, y): liquid.round_bricks(.82, .80, T, .56, s+z, ()); liquid.round_bricks(.80, .70, .56, .60, s+z, ()); con.band(.81, .47, .08, .03, None, 32); low = shell1(r, .56, 1.68, H_ if z else con.FADE[(h+3) % 8], 20+s+z, runs, .08, 5); high = shell1(r, 1.68, 2.80, H_, 30+s+z, runs, .08, 5); [con.band(r, q, .11, .045, None, 32) for q in (.66, 1.68, 2.74)]; drips1(r+.004, 2.68, 18, 40+s+z, high); drips1(r+.004, 1.62, 16, 50+s+z, low, .95); con.gores(r, 2.80, .30, .22, H_, s+z, 8); old(.55); rev(RUST, [(3.06, .24), (3.06, .33), (3.13, .33), (3.13, .33)], 20); cover(3.13, .33, '5f4a3e'); near() and bolts(3.14, .28, 8, .05)
        run([(x, 14.58, 2.3), (x, 15.27, 2.3)], .15, con.FADE[5]); run([(x, 16.63, 2.3), (x, 17.25, 2.3), (x, 17.25, PORT), (x, 17.4, PORT)], .17, con.FADE[5], (True, False), .26); port_at('N', x, .17, con.FADE[5], PORT, .62); ring_joint([((x, 17.25, 1.35), UP)], .17, con.FADE[5]); old_valve((x+.36, 16.25, 3.10), math.pi/2 if x > 2 else 0., .45); old(.55); far() or bar(RUST, (x, 16.68, 1.35), (x, 17.12, 1.35), .06)
        gauge((x, 13.9-.72, 2.2), '-Y', .10); gully((x+.71, 15.95), .85, con.RUSTY)
    # Washing water from the feed line for the two pots in which the gas bubbles.
    q = .04; h = con.RUSTY; pipe([(2.25, FY, LOW), (2.25, 12.45, LOW), (2., 12.45, LOW), (2., 13.5, LOW), (2., 13.5, 2.05)], q, h, bend=.10, ends=False); pipe([(1.585, 13.5, 2.05), (2.415, 13.5, 2.05)], q, h, ends=False); cock((2.25, 12.20, LOW), (0, 1, 0), q)
def current1():
    """The generator of a locomotive, its copper commutator and brushes in the open at the front, turned from behind by an old motor; three transformers on a timber stand; the mast; the switchboard."""
    x, z = 1.95, 1.46; e = random.Random(5); [brickwork_(x-1.02, x+1.02, y-.18, y+.18, T, .44, 5+i) for i, y in enumerate((.95, 2.45, 3.95))]; [con.beam((x+s*.66, .42, .55), (x+s*.66, 4.50, .55), .24, .22, .85) for s in (-1, 1)]
    with spot((x, 1.35, z), 'Y'):
        shell1(.90, 0, .82, con.FADE[5], 5, (), .10, 7); shell1(.90, .82, 1.64, con.FADE[1], 6, (), .10, 7); old(.58); [rev(RUST, [(q-.045, .89), (q-.045, .97), (q+.045, .97), (q+.045, .89)], 40) for q in (0, .82, 1.64)]; near() and [bolts(q+s*.05, .935, 18, .05) for q, s in ((0, -1), (1.64, 1))]
        tint(.62, '5f6a6c'); rev(PAINT, [(-.045, .56), (-.03, .70), (0, .93)], 40); rev(PAINT, [(1.68, .90), (1.72, .62), (1.80, .34), (1.80, .16)], 36); near() and [box(RUST, polar(.76, a, -.03), (.12, .08, .05), a) for a in (math.tau*(i+.5)/8 for i in range(8))]
        n = 36 if near() else 20 if not far() else 10       # the commutator: copper bars side by side, dark mica between them, a shrunk ring
        for i in range(n): a, b = math.tau*i/n, math.tau*(i+.84)/n; q = e.uniform(.62, 1.); faces(COPPER, [polar(.46, t, h) for h in (-.40, -.04) for t in (a, b)]+[polar(.24, t, -.42) for t in (a, b)], [(1, 0, 2, 3), (0, 1, 5, 4)], False, [[q]*3]*4+[[q*.6]*3]*2, [strip_uv('bar', i*.13+u, w) for u, w in ((0, .58), (0, .74), (.12, .58), (.12, .74), (0, .30), (0, .50))])
        tint(.25); rev(BLACK, [(-.39, .20), (-.39, .452), (-.04, .452)], n); far() or [rev(BLACK, [(-.12, .455), (-.12, .485), (-.06, .485), (-.06, .455)], 30)]; old(.5); rev(RUST, [(-.43, .10), (-.43, .225), (-.38, .225)], 24); rev(IRON, [(-.86, 0), (-.86, .10), (2.0, .10)], 16)
        for i in range(6):                              # brush holders on a ring, each with a carbon brush and a copper tail
            a = math.tau*(i+.5)/6; tint(.42, '33302e'); box(PAINT, polar(.53, a, -.24), (.13, .16, .20), a); far() or (old(.6), bar(RUST, polar(.63, a, -.24), polar(.63, a, .0), .045)); near() and cu_tail(polar(.59, a, -.30), polar(.64, a+.35, -.10))
        if not far(): old(.55); [rev(RUST, [(-.03, .60), (-.03, .66), (.0, .66)], 36)]
        tint(.62, '5b5148'); rev(PAINT, [(1.86, .10), (1.86, .33), (1.95, .33), (1.95, .20), (1.99, .20), (1.99, .33), (2.08, .33), (2.08, .10)], 22)
    old(.52); block(x-.26, x+.26, .54, .80, .66, z-.10, RUST); block(x-.20, x+.20, .56, .78, z-.10, z+.20, RUST); block(x-.42, x+.42, .48, .86, .66, .72, RUST); near() and [box(RUST, (x+q, y, .75), (.06, .06, .06)) for q in (-.35, .35) for y in (.54, .80)]
    with spot((x, .54, z+.02), '-Y'): old(.6); rev(RUST, [(0, .17), (.05, .17), (.07, .13), (.07, 0)], 16)
    [(tint(.6, '5f6a6c'), block(x+s*.52-.16, x+s*.52+.16, 1.45, 2.88, .66, 1.00, PAINT)) for s in (-1, 1)]; y0, L = 3.44, .92
    with spot((x, y0, z), 'Y'):                           # the green motor with its cast ribs
        g_ = '6d8068'; tint(.70, g_); rev(PAINT, [(0, .15), (0, .52), (.05, .60), (.10, .66), (L-.08, .66), (L, .58), (L+.05, .40), (L+.05, 0)], 32); far() or [(tint(e.uniform(.62, .95), g_), bar(PAINT, polar(.675, a, .12), polar(.675, a, L-.12), .045, .07)) for a in (math.tau*i/(22 if near() else 12) for i in range(22 if near() else 12))]; old(.5); [rev(RUST, [(q-.03, .66), (q-.03, .715), (q+.03, .715), (q+.03, .66)], 32) for q in (.10, L-.10)]
    tint(.55, '5b6456'); block(x-.42, x+.42, y0+.10, y0+L-.10, .66, .90, PAINT); tint(.7, '6d8068'); block(x-.16, x+.16, y0+.28, y0+.66, z+.62, z+.80, PAINT)
    tint(.42, '33302e'); block(2.70, 3.38, 2.0, 2.70, 1.32, 1.76, PAINT); tint(1., PORC[G]); block(2.67, 3.41, 1.97, 2.73, 1.74, 1.79, COAT); [porcelain((q, 2.35, 1.78), .07, .15, 1) for q in (2.90, 3.20)]      # the lid is porcelain: two poles, one box
    # Transformers on their stand.
    X, Y = (.55, 3.25), (5.2, 6.85); [con.beam((x_, y, T), (x_, y, 1.42), .22, None, .85) for x_ in X for y in Y]; [con.beam((X[0]-.18, y, 1.51), (X[1]+.13, y, 1.51), .20, .18, .9) for y in Y]; far() or [con.beam((x_+s*.05, Y[0]-.0, .62), (x_+s*.80, Y[0], 1.44), .11, None, .85) for x_, s in ((X[0], 1), (X[1], -1))]; far() or [con.beam((x_, Y[0]+.05, .62), (x_, Y[0]+.80, 1.44), .11, None, .85) for x_ in X]
    n = 15 if not far() else 5; [con.plank(X[0]-.20+(X[1]-X[0]+.34)*(i+.03)/n, X[0]-.20+(X[1]-X[0]+.34)*(i+.97)/n, 4.98+e.uniform(-.04, .04), 7.05+e.uniform(-.04, .04), 1.60, 1.68, 'y', e.uniform(.75, 1.2), e) for i in range(n)]
    for i, (c, h) in enumerate(((.92, 0), (1.90, 5), (2.88, 7))):
        hue = con.FADE[h]; r = .40
        with here(c, 6.05):
            own = shell1(r, 1.72, 2.98, hue, 60+i, con.runs_(r, (2.95,), i, 9), 0., 3); [con.band(r, q, .07, .03, None, 24) for q in (1.76, 2.95)]; drips1(r+.004, 2.91, 12, 65+i, own, .75); con.gores(r+.02, 2.98, .12, .10, hue, i, 6); old(.55); rev(RUST, [(3.09, .12), (3.13, .12), (3.13, 0)], 12); tint(.7, hue); near() and [bar(PAINT, (s*.42, q, 1.95), (s*.42, q, 2.75), .035, .08) for s in (-1, 1) for q in (-.14, 0, .14)]
        [porcelain((c+s*.20, 6.05, 3.04), .40, .075, 3) for s in (-1, 1)]
    tint(.40, '3a3d3f'); wire(sag((1.70, 6.05, 3.44), (1.95, 4.0, z+.76), .45, 10 if near() else 5), .028); [wire(sag((.92+.98*i+.20, 6.05, 3.44), (.92+.98*(i+1)-.20, 6.05, 3.44), .10, 6 if near() else 3), .022) for i in (0, 1)]
    # The mast.
    m = (.36, 7.30); con.beam((*m, T), (*m, 7.40), .24, None, .82, e); con.beam((.10, 7.30-.16, 6.80), (2.75, 7.30-.16, 6.80), .13, .15, .9, e); far() or con.beam((.46, 7.14, 6.05), (1.35, 7.14, 6.74), .09, None, .85, e); old(.55); far() or [block(.20, .52, 7.02, 7.45, h, h+.06, RUST) for h in (6.86, 7.28)]; block(.18, .54, 7.12, 7.48, T, .42, RUST)
    for i, q in enumerate((.85, 1.70, 2.55)): porcelain((q, 7.14, 6.87), .32, .085, 3); wire(sag((q, 7.14, 7.17), (.72+.98*i, 6.05, 3.44), .16, 10 if near() else 5), .022)
def cu_tail(a, b): tint(1.); cu(min(a.x, b.x)-.012, max(a.x, b.x)+.012, min(a.y, b.y)-.012, max(a.y, b.y)+.012, a.z-.01, a.z+.02)
def bore(p, d, r):
    """The iron ring where a pipe enters timber or old plate."""
    collar(p, V(d), r, SEAM, 1.75, .05)
def drum1(x, y, hue, seed): barrel(x, y, con.FADE[hue], T, h=.90, r=.29)
def feed1():
    """A wine vat for the brine on a foot of old brick and a pump in the line."""
    c = (1.9, 9.); r = 1.40; h = con.RUSTY
    with here(*c): liquid.round_bricks(1.50, 1.47, T, .72, 4, ()); liquid.round_bricks(1.47, 1.37, .72, .76, 4, ()); con.band(1.485, .60, .09, .03)
    con.vat(c, r, .72, 3.0, 5); con.cone_lid(c, r+.12, 3.0, .34, 6); a = math.radians(-38); u = polar(1, a); s = V((-u.y, u.x, 0))*.25; p = V((*c, 0))+u*(r+.22); [con.beam(p+q*s+UP*T, p+q*s+UP*3.95, .075, .09, .95) for q in (-1, 1)]; far() or [con.beam(p-s+UP*z, p+s+UP*z, .05, None, 1.) for z in (T+.3*(i+1) for i in range(11))]; old(.55); far() or [bar(RUST, p+q*s+UP*z, p+q*s-u*.24+UP*z, .045) for q in (-1, 1) for z in (1.1, 2.7)]
    port_at('W', 9., .15, h, inner=.45); bore((.43, 9., LOW), (-1, 0, 0), .15); bore((1.9, 10.47, LOW), (0, 1, 0), .13); run([(1.9, 10.42, LOW), (1.9, 10.70, LOW)], .12, h, (False, False)); inline_pump((1.9, 11.02, LOW), (0, 1, 0), .8, '6d8068'); valve((3.05, FY, LOW), UP, .12, .28)
    [drum1(*q) for q in ((.62, 10.95, 2, 5), (.62, 11.65, 0, 6))]
def tank1():
    """The liquor tank: two courses of boiler plate under a lid of boards; its pump sends the liquor to the east edge."""
    c = (10.2, 15.85); r = 1.21; runs = con.runs_(r, (1.28, 2.3, 2.3), 9, 26); h = con.RUSTY
    with here(*c): old(.5); rev(RUST, [(T, r+.05), (.24, r+.05), (.24, r)], 40); low = shell1(r, T, 1.28, con.FADE[3], 21, runs, .12, 6); high = shell1(r, 1.28, 2.36, con.FADE[0], 22, runs, .10, 6); [con.band(r, z, .11, .045) for z in (1.28, 2.29)]; drips1(r+.004, 1.22, 22, 61, low); drips1(r+.004, 2.23, 26, 62, high, .9)
    [gas.patch(c, r, *q) for q in ((-1.3, .45, .6, .6, con.FADE[1]), (-.2, 1.5, .55, .6, con.FADE[4]), (-2.2, 1.45, .6, .65, con.FADE[5]))]; con.cone_lid(c, r+.11, 2.36, .34, 7)
    bore((c[0], 14.62, LOW), (0, -1, 0), .14); run([(c[0], 14.68, LOW), (c[0], 14.42, LOW)], .125, h, (False, False)); inline_pump((c[0], 14.10, LOW), (0, -1, 0), .8, '6d8068'); run([(c[0], 13.78, LOW), (c[0], 13., LOW), (11.5, 13., LOW)], .125, h, (False, False), .24); port_at('E', 13., .15, h)
def yard1():
    """The copper yard under the hoist: raw plates in a timber stand, raw and finished sheets in stacks."""
    x0, x1, y0, y1 = 4.2, 8.52, 14.30, 17.6; e = random.Random(8); [con.beam((x0+.08, y, .23), (x1-.08, y, .23), .18, .16, .7, e) for y in (14.42, 15.45, 16.5, 17.46)]; n = 21 if not far() else 7; [con.plank(x0+(x1-x0)*(i+.03)/n, x0+(x1-x0)*(i+.97)/n, y0+e.uniform(-.03, .03), y1+e.uniform(-.05, .03), .31, .38, 'y', e.uniform(.72, 1.15), e) for i in range(n)]
    for y in (14.46, 16.14): [con.beam((x, y, .38), (x, y, RIM-.05), .15, None, .85, e) for x in (4.36, 6.64)]; con.beam((4.24, y, RIM+.025), (6.76, y, RIM+.025), .15, .15, .95, e)
    far() or [con.beam((x, 14.54, .55), (x, 16.06, 1.45), .09, None, .85, e) for x in (4.36, 6.64)]; plates(15.3, RIM+.13-H, 1., seed=20)
    for x, y, k, h, v in ((7.12, 14.52, 11, .07, .78), (7.12, 16.18, 18, .055, 1.), (4.42, 16.34, 8, .055, 1.), (5.80, 16.34, 5, .07, .78)):
        L = k*h; k = k if near() else max(2, k//2) if not far() else 2; d = L/k
        for i in range(k): a, b = e.uniform(-.025, .025), e.uniform(-.03, .03); cu(x+a, x+1.22+a, y+b, y+1.16+b, .462+d*i, .462+d*(i+.72), v*e.uniform(.78, 1.), () if i in (0, k-1) else (0,), 'sheet')
        [con.beam((x+q, y-.05, .425), (x+q, y+1.21, .425), .11, .09, .85, e) for q in (.22, 1.0)]
def rinse1():
    """The rinsing stand: two beams on posts take the ends of the rods, the plates hang in a deep zinc trough of old plates. It stands full of water and waits for the rack."""
    a, b = RINSE-.90, RINSE+.90; e = random.Random(4); [con.beam((x, a+.05, .26), (x, b-.05, .26), .20, .22, .8, e) for x in (4.75, 6.25)]; z0, z1 = .37, 1.53; x0, x1 = X0+.03, X1-.06; t = .03
    R_ = lambda d, z: [(x0+d, a+d, z), (x1-d, a+d, z), (x1-d, b-d, z), (x0+d, b-d, z)]; q = lin(ZINCY)
    for i in range(4): j = (i+1) % 4; plated1(R_(0, z0)[i], V(R_(0, z0)[j])-V(R_(0, z0)[i]), (0, 0, z1-z0), 2 if i % 2 == 0 else 1, 2, (con.FADE[5], con.FADE[3], con.FADE[5]), 20+i); faces(ZINC, [R_(t, z)[u] for z in (POOL-.02, z1) for u in (i, j)], [(1, 0, 2, 3)], False, [[c*.40 for c in q]]*2+[[c*.8 for c in q]]*2)
    tint(.85, ZINCY); [bar(ZINC, u, v, .05) for u, v in zip(R_(.0, z1), R_(.0, z1)[1:]+R_(.0, z1)[:1])]; far() or [bar(ZINC, (x, a-.012, z0), (x, a-.012, z1), .045, .025) for x in (5.0, 6.0)]; liquor(x0+t, x1-t, a+t, b-t, POOL, 1., ZINCY); comb(RUST, ZINCY)
    for y in (RINSE-.84, RINSE+.84): [con.beam((x, y, T), (x, y, RIM-.05), .14, None, .85, e) for x in (X0-.10, X1+.02)]; con.beam((X0-.18, y, RIM+.025), (X1+.09, y, RIM+.025), .14, .15, .95, e)
    [con.beam((x, RINSE-.77, RIM-.12), (x, RINSE+.77, RIM-.12), .10, .12, .85, e) for x in (X0-.10, X1+.02)]
    # From the end of the feed line, between the stand and the first vat: a riser to the spray pipe, and on to the western plate of the hydrogen cell, the last piece a rubber hose.
    q = .045; h = con.RUSTY; y = 3.14; x = X0+.12; z = RIM+.18; pipe([(FEEDX, CY[0]-.24, FEEDZ), (FEEDX, y, FEEDZ), (7.45, y, FEEDZ), (7.45, y, 1.15), (7.45, 2.30, 1.15), (7.58, 2.30, 1.15)], q, h, bend=.10, ends=False); pipe([(7.56, 2.30, 1.15), (7.76, 2.30, 1.15)], q+.012, '33302e', PAINT, ends=False); cock((FEEDX, 3.62, FEEDZ), (0, 1, 0), q); cock((7.45, y, .92), UP, q); ring_joint([((5.6, y, FEEDZ), (1, 0, 0))], q, h)
    pipe([(x, y, FEEDZ), (x, y, z), (x, RINSE-.74, z)], .035, h, bend=.09, ends=False); ring_joint([((x, y, FEEDZ+.10), UP)], .035, h); old(.6); near() and [bar(RUST, (x, RINSE-.66+.19*i, z-.02), (x+.05, RINSE-.66+.19*i, z-.07), .025) for i in range(8)]
    y = 2.35; pipe([(X1-.10, y, .60), (DRAINX, y, .60), (DRAINX, y, DRAIN), (DRAINX, CY[0]-.10, DRAIN)], .055, h, bend=.12, ends=False)
def walk1(z=1.05):
    """The raised walk of planks along the west side of the vats, over the feed line, with a rail of poles and a stair."""
    e = random.Random(11); a, b = 3.755, 4.215; u, v = a+.045, b-.045; n = 46 if near() else 24 if not far() else 8; [con.plank(a+e.uniform(.0, .02), b+e.uniform(-.03, .01), 3.09+9.01*(i+.03)/n, 3.09+9.01*(i+.97)/n, z-.06, z+e.uniform(-.006, .006), 'x', e.uniform(.72, 1.22), e) for i in range(n)]; [con.beam((x, 3.10, z-.12), (x, 12.08, z-.12), .07, .12, .8, e) for x in (u, v)]
    for y in (3.42, 5.70, 7.60, 9.75, 11.10): [con.beam((x, y, T), (x, y, z-.17), .075, None, .8, e) for x in (u, v)]
    Y_ = [3.13+8.90*i/8 for i in range(9)] if not far() else (3.13, 7.5, 12.03); [con.beam((u, y, z), (u, y, z+1.10), .065, None, .85, e) for y in Y_]; [con.beam((u, p, z+h+e.uniform(-.02, .02)), (u, q, z+h+e.uniform(-.02, .02)), .065, None, .95, e) for p, q in zip(Y_, Y_[1:]) for h in ((1.08, .56) if not far() else (1.08,))]; [con.beam((u, 12.04, z+h), (v, 12.04, z+h), .065, None, .9, e) for h in (1.08, .56)]; con.beam((v, 12.04, z), (v, 12.04, z+1.10), .065, None, .85, e)
    [con.beam((x, 2.31, T+.06), (x, 3.09, z-.08), .05, .16, .8, e) for x in (a+.02, b-.13)]; [con.plank(a+.04, b-.15, 2.31+.25*i, 2.31+.25*(i+1)+.02, T+.225*(i+1)-.045, T+.225*(i+1), 'x', e.uniform(.8, 1.2), e) for i in range(3)]; con.beam((u, 2.35, T+.05), (u, 2.35, T+1.10), .065, None, .85, e); con.beam((u, 2.35, T+1.08), (u, 3.13, z+1.08), .065, None, .95, e)
def runway1():
    """Two rows of old timbers with a railway rail on top; the hoist's cable hangs in loops from a wire along the eastern one."""
    z = RAIL_; e = random.Random(3)
    for x in (XW, XE):
        for y in POSTS:
            con.beam((x, y, T), (x, y, z-.40), .25, None, .80, e); old(.52); block(x-.16, x+.16, y-.16, y+.16, T, .44, RUST); near() and [box(RUST, (x+s*.165, y, q), (.03, .07, .07)) for s in (-1, 1) for q in (.30,)]
            [con.beam((x, y+s*.10, z-1.32), (x, y+s*.86, z-.42), .12, .13, .85, e) for s in (-1, 1) if .5 < y+s*.86 < 17.8]; old(.55); far() or [box(RUST, (x, y, z-.52), (.27, .27, .09))]
        cuts = (.5, 5.3, 11.4, 17.8); [con.beam((x, p, z-.27), (x, q, z-.27), .25, .26, .92, e) for p, q in zip(cuts, cuts[1:])]; far() or [(old(.55), box(RUST, (x+s*.135, q, z-.27), (.025, .60, .14))) for q in cuts[1:3] for s in (-1, 1)]
        tint(.85, '7d756e'); bar(RUST, (x, .5, z-.125), (x, 17.8, z-.125), .11, .03); bar(RUST, (x, .5, z-.08), (x, 17.8, z-.08), .025, .07); tint(.95, '8f9294'); bar(ZINC, (x, .5, z-.022), (x, 17.8, z-.022), .06, .044); old(.5); [block(x-.09, x+.09, *q, z-.14, z+.28, RUST) for q in ((.52, .62), (17.68, 17.78))]
        near() and [(old(.5), box(RUST, (x+s*.075, .8+.85*i, z-.115), (.05, .06, .04))) for i in range(20) for s in (-1, 1)]
    festoon(XE-.27, z-.13, STEELP, RUST)
    y = 7.45; con.wood_ladder(3.37, y, T, z+.85, 'W', ()); far() or [(con.beam((3.44, y-.32, q), (3.44, y+.32, q), .07, .09, .85, e), old(.55), bar(RUST, (3.44, y, q), (XW, y, q), .06)) for q in (5.36,)]
def worn(a, b, h, w, e):
    """An old crane girder: its yellow paint has faded in stretches of different tone, and both ends are rust."""
    a, b = V(a), V(b); n = 1 if far() else 5; q = b-a
    for k in range(n): tint(e.uniform(.72, 1.0), CRANE1); girder(a+q*(.03+.94*k/n), a+q*(.03+.94*(k+1)/n), h, w, .035)
    old(.55); [box(RUST, a+q*t, (abs(q.x)*.062+.01, w+.012, h+.012)) for t in (.03, .97)]; near() and [(old(e.uniform(.5, .7)), box(RUST, a+q*t, (e.uniform(.12, .34), w+.008, h+.008))) for t in (.27, .46, .71)]
def bridge1():
    """The bridge: two old rails on timbers and wagon wheels. On its trolley sits the winch with its teal motor; the green motor at the east end drives the wheels."""
    L0, L1 = XW-HX, XE-HX; e = random.Random(6)
    for x in (L0, L1): tint(.80, CRANE1); box(COAT, (x, 0, .36), (.24, 1.96, .24)); old(.55); [box(RUST, (x, s*.95, .36), (.25, .08, .25)) for s in (-1, 1)]; far() or [cyl((x-.055, s*.70, .19), 'X', .19, .11, '4a4340', RUST) for s in (-1, 1)]; old(.52); far() or [block(x-.14, x+.14, s*.70-.10, s*.70+.10, .30, .50, RUST) for s in (-1, 1)]
    for s in (-1, 1):
        q = s*.45; worn((L0-.22, q, .57), (L1+.20, q, .57), .20, .17, e); tint(.85, '7d756e'); bar(RUST, (L0-.20, q, .685), (L1+.16, q, .685), .12, .03); bar(RUST, (L0-.20, q, .74), (L1+.16, q, .74), .03, .08); tint(.95, '8f9294'); bar(ZINC, (L0-.20, q, .80), (L1+.16, q, .80), .065, .045)
        if not far(): old(.55); [bar(RUST, (a, q, -.02), (a, q, .47), .06) for a in (1.3, 2.9)]; pts = [(L0+.15, q, .52), (1.3, q, -.02), (2.9, q, -.02), (L1-.15, q, .52)]; [bar(RUST, u, v, .035) for u, v in zip(pts, pts[1:])]
    e = random.Random(9); [con.plank(x, x+.145, -.62, .62, .93, 1.0, 'y', e.uniform(.75, 1.15), e) for x in (-.62, -.46, .34, .50)]; [(tint(.85, CRANE1), bar(COAT, (-.62, s*.45, .88), (.66, s*.45, .88), .10, .09)) for s in (-1, 1)]; far() or [cyl((a, s*.45-.04, .885), 'Y', .062, .08, '4a4340', RUST) for a in (-.42, .42) for s in (-1, 1)]
    tint(.9, CRANE1); [block(a-.03, a+.03, -.27, .27, 1.0, 1.52, COAT) for a in (-.50, .31)]; con.motor_on((.36, 0, 1.36), (1, 0, 0), .20, .44, '4b7876'); old(.55); far() or block(.40, .78, -.16, .16, 1.0, 1.15, RUST); con.plank(.66, .84, -.40, .40, .93, 1.0, 'y', .9, e)
    y = .78; old(.55); block(L1-.36, L1+.10, y-.16, y+.18, .48, .54, RUST); con.motor_on((L1-.02, y, .70), (-1, 0, 0), .145, .34, '6d8068'); old(.5); block(L1-.02, L1+.13, y-.14, y+.14, .30, .86, RUST)
    tint(.35, '33302e'); far() or (tube(PAINT, sag((L1-.27, -.10, .02), (.78, -.05, 1.30), .10, 8 if near() else 4), .022, 6), tube(PAINT, sag((L1-.27, -.10, .02), (L1-.32, y, .62), .12, 6 if near() else 3), .020, 6)); old(.5); far() or bar(RUST, (L1-.27, -.10, .0), (L1-.10, -.10, .30), .05)
def g1(): return [ground1, mainbars, board1, plate_cells1, hydrogen1, pots1, current1, feed1, tank1, yard1, rinse1, walk1, runway1, lines1]
def lines1():
    """Feed and drain of both rows, the drains of the washing pots, and the two gas pipes from the churns, which lie beside the bars on timber."""
    h = con.RUSTY; feedline([(1.9, 11.34, LOW), (1.9, FY, LOW)], ((DRAINX, 14.12, DRAIN), (8.78, 14.12, DRAIN), (8.78, 15.85, DRAIN), (9.03, 15.85, DRAIN))); bore((8.97, 15.85, DRAIN), (-1, 0, 0), .11)
    q = .075; x = 7.42; z = .86; run([(FEEDX-.08, FY, LOW), (x, FY, LOW), (x, FY, z), (x, EAST[0]+.33, z)], q, h, (False, False), .10); blind((x, EAST[0]+.33, z), (0, -1, 0), q, h); ring_joint([((5.6, FY, LOW), (1, 0, 0)), ((x, 10.6, z), (0, 1, 0)), ((x, 8.6, z), (0, 1, 0))], q, h); prop(5.0, FY, T, LOW-q, .08)
    for y in EAST: pipe([(x+q-.01, y+.45, z), (8.03, y+.45, z)], .05, h, ends=False); cock((7.72, y+.45, z), (1, 0, 0), .05); pipe([(8.04, y+.20, .60), (DRAINX, y+.20, .60), (DRAINX, y+.20, DRAIN+.06)], .055, h, bend=.11, ends=False); ring_joint([((7.80, y+.20, .60), (1, 0, 0))], .055, h)
    q = .05; pipe([(3.70, 13.9, 1.3), (4.08, 13.9, 1.3), (4.08, 13.9, .36), (4.38, 13.9, .36), (4.38, 13.9, .78), (DRAINX, 13.9, .78), (DRAINX, 13.9, DRAIN+.08)], q, h, bend=.12, ends=False); pipe([(1., 13.20, 1.3), (1., 12.70, 1.3), (1., 12.70, .36), (1.30, 12.70, .36), (1.30, 12.70, .95), (DRAINX, 12.70, .95), (DRAINX, 12.70, DRAIN+.08)], q, h, bend=.12, ends=False); [prop(*p, T, w-q, .07) for *p, w in ((3.2, 12.70, .95), (5.4, 12.70, .95), (5.7, 13.9, .78))]
    r = .14; z = 2.55; b = con.FADE[5]; za = 4.15; headers(z, r, b, ((10.35, 4.1, 3.79), (10.35, 4.1, za), (10.35, 4.85, za), (7.90, 4.85, za), (7.90, 4.85, z), (7.90, 13.9, z)), ((9.3, 4.1, 3.79), (9.3, 4.1, za), (9.3, 4.5, za), (7.58, 4.5, za), (7.58, 4.5, z), (7.58, 13.0, z)))
    for y in (5.72, 9.15, 12.45): con.beam((7.74, y, T), (7.74, y, z-r-.10), .12, None, .85); con.beam((7.38, y, z-r-.05), (8.10, y, z-r-.05), .10, .10, .9)
# ------------------------------------------------------------------ materials, the plot, the file
def finishes_():
    """Copper and liquor have pictures of their own, which lie beside the models; the drops are clear; the hall's glass is clear and only dimly shiny, with paler sheets for the sky in it."""
    copper_and_liquor(g.ROOT/'assets/buildings/electrolyser_plant'); grey_timber(WOOD); b = bpy.data.materials[COPPER].node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .66; b.inputs['Metallic'].default_value = .50      # so that stacked sheets do not flare against the sun
    for name, colour, glow_, alpha, rough in ((WET, (.62, .82, .80), (.09, .13, .13), .50, .10), (HALL, (.20, .31, .35), None, .10, .50), (SKY, (.40, .50, .57), None, .36, .45)):
        m = drumkit.material(name, colour, glow_) if glow_ else drumkit.material(name, colour); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alpha; b.inputs['Roughness'].default_value = rough; m.surface_render_method = 'BLENDED'
def main(grade=1):
    style = {1: 1, 2: 2, 3: 4}[grade]; plot(globals(), style, 12., 18.); con.plot(vars(con), style, 12., 18.); globals()['G'] = grade; measure(grade); liquid.BRICKHUE = (.50, .74, .88)
    marks = {'Port_brine_in': (0, 9., LOW), 'Port_liquor_out': (12., 13., LOW), 'Port_hydrogen_out': (3., 18., PORT), 'Port_anode_gas_out': (1., 18., PORT)}
    if grade == 3: marks.update(Port_feed_in=(0, 17., 1.3), Port_offgas_out=(9., 18., 3.2), Port_inert_gas_in=(11., 0, PORT), Port_molten_out=(12., 15., .8))
    y = CY[OPEN]; moving = [('ElectrolyserBridge', (HX, y, RAIL_), None, {1: globals().get('bridge1'), 2: bridge2, 3: globals().get('bridge3')}[grade]), ('ElectrolyserLoad', (HX, y, HANG), None, load), ('ElectrolyserDrops', (HX, y, 0), None, drops), ('ElectrolyserRings', (HX, y, LEVEL+.006), None, rings)]
    if grade < 3: moving += [('ElectrolyserDrum', (HX-.10, y, DRUM), (1, 0, 0), winch), ('ElectrolyserRope', (HX, y, DRUM), None, rope)]
    else: moving += [('ElectrolyserMast', (HX, y, HANG), None, mast3)]
    finish('electrolyser', grade, {1: globals().get('g1'), 2: g2, 3: globals().get('g3')}[grade](), marks, TOP, moving, finishes_)
if __name__ == '__main__': main()
