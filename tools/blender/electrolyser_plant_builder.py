"""The Electrolyser, grades 1 to 3, on one 12 x 18 m plot: strong direct current flows through rows of cells filled with liquid.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build electrolyser_plant_g2 --out assets/buildings/electrolyser_plant

After the mockups docs/plans/electrolyser-g1/g2/g3-mockup.jpg. Places come from docs/plans/electrolyser_draft.py and docs/plans/gauntlet/electrolyser/brief.md; heights count from the ground,
the slab is 0.15 m. The other two builders only name their grade. Tech Levels 2, 3 and 5; nothing of this is in the game yet.

How it works. Current: cables from the mast to the transformers; at G1 a motor turns a generator, from G2 a rectifier makes direct current. Two bundles of bare copper bars carry it over the
aisle and north between the rows, with a strap to every cell. In the open cells of the east row it dissolves raw copper plates and lets pure copper grow beside them. In the closed cells of
the west row it splits water or brine: hydrogen leaves by the western header for the washer at x 3, oxygen or chlorine by the eastern one for the washer at x 1; both go out at the north edge.
Liquid comes in at the west edge into the feed tank; a pump sends it (from G2 through filters) over the aisle and along under the bars to every cell. What is used falls through the drain into the
liquor tank; one pump sends it out at the east edge, another back to the feed tank, from G2 through the air cooler. G3 adds the hot cell for molten metals, fed by a closed screw and a bucket
lift, with three electrodes in its roof, a covered channel for the metal, a box for the waste gas and nitrogen from the south edge.
The telling mechanism is the dripping rack: a crane lifts a rack of copper plates out of the one open cell, lets it drip, carries it to the rinsing place in the south, lowers it, and brings it
back. Moving parts: ElectrolyserBridge, ElectrolyserDrum (G1, G2), ElectrolyserRope (G1, G2) or ElectrolyserMast (G3, the middle length of the telescope), ElectrolyserLoad, ElectrolyserDrops, ElectrolyserRings.
scripts/electrolyser_model.gd moves them; its numbers (LIFT, WAY, FALL, and how much lower the rinsing water stands) are the same as here. The drops hang in the planes of the plates and end inside them and below the liquor, so they show only
in between, however high the rack hangs.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con
drumkit = liquid.tunnel.drum
WET, HALL, SKY, WOOD = 'Electrolyser_Drops', 'Electrolyser_Pane', 'Electrolyser_Sky', con.WOOD
PORC = {1: '6a4d3d', 2: 'bdbbb2', 3: 'bdbbb2'}         # porcelain: brown glaze at G1, pale grey later
SHOE = {1: '5f4638', 2: '8e8b82', 3: '96938a'}         # the shoes under the rods' insulated ends, duller, so that the copper stays the accent
RUBBER = '2d2b29'                                     # what the rods lie on where no current may pass
XW, XE, X0, X1, HX, BZ, FY = 4.45, 11.6, 7.9, 10.6, 9.25, 2.3, 11.88      # the runway's two sides, the plate cells, the hook, foot of the main bars, the feed pipe over the aisle
POSTS = (.7, 4., 7.3, 10.6, 13.45, 17.6)              # the runway's posts, from the south
RINSE, DRAIN = 1.74, .30                              # middle of the rinsing place; the drain's height: it passes under the pipe to the east edge
SPEC = {1: dict(RIM=1.75, H=1.15, N=7, W=1.5, OPEN=1, K=4, Y1=11.75, RAIL_=5.7, HANG=2.90, OVER=.17, END=.77, NIP=0., LEVEL=1.50, POOL=1.46, FALL=.55, TOP=7.7),
        2: dict(RIM=1.95, H=1.30, N=12, W=1.05, OPEN=2, K=6, Y1=11.75, RAIL_=6.5, HANG=3.15, OVER=.17, END=.515, NIP=0., LEVEL=1.66, POOL=1.66, FALL=.95, TOP=10.6),
        3: dict(RIM=2.10, H=1.45, N=18, W=1.05, OPEN=2, K=6, Y1=11.3, RAIL_=6.8, HANG=3.30, OVER=.10, END=.48, NIP=.10, LEVEL=1.80, POOL=1.80, FALL=.95, TOP=13.6)}
Y0 = 2.95


def measure(grade):
    """The sizes of a grade: rim of the cells, the rack (height, plates, width), which cell is open, cells, end of the row, the rail, foot of the raised plates, how far the rods reach
    beyond the plates, where a rod's copper ends at its insulated end, how much of the plates' upper corners is cut off beside the contact bars, the liquor in the cells and in the
    rinsing place, how far the drops sink."""
    v = globals(); v.update(SPEC[grade]); v['PITCH'] = (Y1-Y0)/K; v['CY'] = [Y0+PITCH*(k+.5) for k in range(K)]; v['LIFT'] = HANG-(RIM+.13-H); v['DRUM'] = RAIL_+{1: 1.36, 2: 1.40, 3: 0}[grade]; v['PIPE'] = {1: con.RUSTY, 2: PIPEH, 3: STEELP}[grade]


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
    n = (12 if h > .25 else 9) if near() else 7; sheds = sheds if near() else max(1, sheds//2); prof = [(0, r*.75)]
    for i in range(sheds): a, b = h*i/sheds, h*(i+1)/sheds; prof += [(a+(b-a)*.30, r*.62), (a+(b-a)*.42, r*1.35), (a+(b-a)*.62, r*1.25), (a+(b-a)*.80, r*.62)]
    c = lin(PORC[G])
    if far() or (h < .25 and not near()):
        with spot(p, axis): tint(.8, PORC[G]); return box(COAT, (0, 0, h/2), (r*1.8, r*1.8, h))
    with spot(p, axis): smooth(COAT, prof+[(h, r*.6)], n, lambda a, o, up: [x*(.62+.38*max(0, up)) for x in c]); tint(.9, PORC[G]); faces(COAT, [polar(r*.6, math.tau*i/8, h) for i in range(8)], [tuple(range(8))])
def plates(y, z, v=1., seed=1, cut=None, fresh=False, only=False):
    """One rack: thin copper plates side by side, each under a copper rod that lies across the cell. One rod in two gets its current in the south, the next in the north; at its other end it stops
    6 cm before the bar of the other pole and lies on it in a porcelain shoe. `cut` hides what is below the liquor, `fresh` is the raised rack, `only` draws the rods alone, under a closed cover."""
    e = random.Random(seed); step = (X1-X0-.56)/(N-1); lo = cut or z; hi = z+H; k = 1 if not far() or fresh or N < 10 else 2; t = .016 if not far() else .030 if k > 1 else .022; w = W/2
    for i in range(0, N, k):
        x = X0+.28+step*(i+(k-1)/2); s = (-1)**i; v_ = v*e.uniform(.84, 1.10); only or copper_plate(x, y, lo, hi, W, t, fresh, v_, seed+i, (lo-z)/H, (NIP, NIP*2) if not far() else (0, 0), not cut)
        r = .030 if not far() else .045; a, b = (y-w-OVER, y+END) if s > 0 else (y-END, y+w+OVER); cu(x-r, x+r, a, b, hi-.025, hi+.05, v_, () if near() else (0,), 'rod')
        if not far(): tint(1., SHOE[G]); q = y+s*(END+(w+OVER-END-.02)/2); box(COAT, (x, q, hi+.017), (.085, w+OVER-END+.06, .094))
# ------------------------------------------------------------------ cells
def trough(x0, x1, y0, y1, z0, z1, t, level, m, hue, inner=None, v=1., pale=1.):
    """An open cell: four walls one can look into, darker towards the liquor, with a pale crust where it stood higher."""
    out, in_ = lin(hue, v), lin(inner or hue, v); foot, crust = [q*.80 for q in out], blend(in_, lin('b9cfc6'), .35); R_ = lambda d, z: [(x0+d, y0+d, z), (x1-d, y0+d, z), (x1-d, y1-d, z), (x0+d, y1-d, z)]
    faces(m, R_(0, z0)+R_(0, z1), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [foot]*4+[out]*4); faces(m, R_(0, z1)+R_(t, z1), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [[min(1., q*1.06) for q in out]]*8)
    a = level+(z1-level)*.35; faces(m, R_(t, z1)+R_(t, a)+R_(t, level-.02), [(j*4+i, j*4+(i+1) % 4, j*4+4+(i+1) % 4, j*4+4+i) for j in (0, 1) for i in range(4)], False, [[q*.80 for q in in_]]*4+[crust]*4+[[q*.34 for q in in_]]*4); liquor(x0+t, x1-t, y0+t, y1-t, level, pale, inner or hue)
def rim(x0, x1, y0, y1, z0, z1, w, m, hue, v=1.):
    """A rim round an open cell, its four sides laid between each other."""
    tint(v, hue); [block(a, b, c, d, z0, z1, m) for a, b, c, d in ((x0, x1, y0, y0+w), (x0, x1, y1-w, y1), (x0, x0+w, y0+w, y1-w), (x1-w, x1, y0+w, y1-w))]
def contacts(a, b):
    """The two contact bars on the long rims of a cell, on porcelain, each with a strap to one of the main bars. The one to the western bar passes 10 cm under the eastern one."""
    for y, x in ((a, 7.6), (b, 7.2)):
        far() or [(tint(.85, PORC[G]), box(COAT, (q, y, RIM+.015), (.12, .08, .03))) for q in ((8.15, 9.25, 10.35) if near() else (8.15, 10.35))]
        cu(x-.05, X1-.12, y-.045, y+.045, RIM+.03, RIM+.10, 1.05); cu(x-.05, x+.05, y-.045, y+.045, RIM+.10, BZ, .95, (0, 1))
def mainbars():
    """From the machine that makes the current, over the aisle, past the south end of the rows and north between them. The outer bar is plus, the inner one minus."""
    xs = (3.05, 3.48, 3.53)[G-1]
    if G == 3: hot_bars(xs)
    else: busbar([(xs, 2.25, BZ), (7.6, 2.25, BZ), (7.6, Y1, BZ)]); busbar([(xs, 2.6, BZ), (7.2, 2.6, BZ), (7.2, Y1, BZ)])
    m = RUST if G == 1 else METAL; dark = lambda: tint(.62) if G == 1 else frame(.8)
    for y in ((3.45, 5.85, 9.02, 11.36), (3.81, 6.5, 9.97, 11.42), (3.35, 6.36, 9.6, 11.37, 13.37))[G-1]:
        dark(); [(bar(m, (x, y, T), (x, y, BZ-.17), .08), far() or box(m, (x, y, T+.02), (.12, .18, .04))) for x in (6.97, 7.78)]; bar(m, (6.93, y, BZ-.22), (7.82, y, BZ-.22), .10); [porcelain((x, y, BZ-.17), .17, .085, 2) for x in (7.2, 7.6)]
    for x in (4.95, 6.35):
        dark(); [(bar(m, (x, y, T), (x, y, BZ-.20), .09), far() or box(m, (x, y, T+.02), (.20, .20, .04))) for y in (1.96, 2.90)]; bar(m, (x, 1.92, BZ-.25), (x, 2.94, BZ-.25), .10); [porcelain((x, y, BZ-.20), .20, .085, 2) for y in (2.25, 2.6)]
def cell_strap(x, y, low=0.):
    """From a closed cell to one of the two main bars, 10 cm under the other one; `low` takes it down further, under the contact bars."""
    z = BZ-.18-low; cu(6.58, x+.09, y-.05, y+.05, z, z+.06, 1.); cu(x-.09, x+.09, y-.05, y+.05, z+.06, BZ, .95, (0, 1))
# ------------------------------------------------------------------ pipes that every grade has
def cock(p, d, r, hue=None):
    """A small valve in a branch, with its hand wheel on top."""
    if far(): return
    p, d = V(p), V(d); tint(.75, DARKP) if G > 1 else tint(.55); m = PAINT if G > 1 else RUST; box(m, p, (.16 if d.x else r*2.7, r*2.7 if d.x else .16, r*2.7)); bar(m, p, p+UP*(r+.13), .035)
    with spot(p+UP*(r+.14), 'Z'): tint(1., {1: '6b3f38', 2: '2b3134', 3: 'd8d6cf'}[G]); rev(PAINT if G < 3 else COAT, [(-.012, .02), (-.012, .085), (.012, .085), (.012, .02)], 12)
cock = liquid.fitting(cock)
def feedline(west):
    """One pipe under the bars feeds both rows; the lower one takes the used liquor by its own fall to the liquor tank in the north. `west` lists the closed cells and the wall they are fed through."""
    q = .06; r = .105; mid = [(7.25, y) for y in CY]; cells, wall_ = west
    run([(7.5, Y0+.55, DRAIN), (7.5, 13.6, DRAIN), (6.1, 13.6, DRAIN), (6.1, 14.10 if G < 3 else 14.22, DRAIN)], .10, PIPE, (True, True), .22); joints([((7.25, Y0+.60, 1.2), (0, 1, 0))], r, PIPE)
    for y in CY:
        joints([((7.25, y, 1.2), (0, 1, 0))], r, PIPE); pipe([(7.25+r-.01, y, 1.2), (X0+.03, y, 1.2)], q, PIPE, ends=False); cock((7.62, y, 1.2), (1, 0, 0), q); pipe([(X0+.03, y+.28, .62), (7.5, y+.28, .62), (7.5, y+.28, DRAIN+.09)], q, PIPE, ends=False, bend=.12)
    for y in cells: pipe([(7.25-r+.01, y-.22, 1.2), (wall_-.03, y-.22, 1.2)], q, PIPE, ends=False); cock((7.02, y-.22, 1.2), (1, 0, 0), q); pipe([(wall_-.03, y+.22, .62), (7.5, y+.22, .62), (7.5, y+.22, DRAIN+.09)], q, PIPE, ends=False, bend=.12)
def out(hue):
    """From the liquor tank to two pumps in the line: one to the east edge, one back round to the feed tank, from G2 through the air cooler."""
    r = .15; y = 13.; run([(5.9, 14.12 if G < 3 else 14.22, LOW), (5.9, y, LOW)], r, PIPE, (True, False)); pipe([(5.52, y, LOW), (6.22, y, LOW)], r, PIPE, ends=False); [inline_pump((x, y, LOW), (1, 0, 0), .8, hue) for x in (6.55, 5.2)]
    run([(6.88, y, LOW), (11.4, y, LOW)], r+.01, PIPE, (False, False)); port_at('E', y, r+.01, PIPE); G < 3 and joints([((8.0, y, LOW), (1, 0, 0))], r+.01, PIPE); valve((9.1 if G < 3 else 7.17, y, LOW), UP, .15, .34); [prop(x, y, T, LOW-r, .10) for x in (8.0, 10.2)]
    if G == 1: run([(4.87, y, LOW), (4.0, y, LOW), (4.0, 9., LOW), (3.30, 9., LOW)], .135, PIPE, (False, True), .3)
    else: run([(4.87, y, LOW), (4.7, y, LOW), (4.7, y, 3.55), (5.05, y, 3.55), (5.05, 14.40, 3.55)], .125, PIPE, (False, True), .16); run([(4.78, 15.95, 3.75), (4.0, 15.95, 3.75), (4.0, 15.95, LOW), (4.0, 9., LOW), (3.30, 9., LOW)], .135, PIPE, (True, True), .3); joints([((4.0, 15.95, 2.0), UP)], .135, PIPE)
    [prop(4.0, y_, T, LOW-.13, .10) for y_ in (10.2, 12.2)+((15.2,) if G == 2 else (14.5,) if G == 3 else ())]
def headers(z, r, hue, cells, t, start):
    """Two gas headers over the closed cells: hydrogen on the west side, the other gas on the east side, half a metre higher. They never meet."""
    for x, q in ((5.3, z), (6.4, z+.5)):
        for y in cells:
            if far(): tint(.8, hue); bar(PAINT if G == 1 else ZINC, (x, y, t), (x, y, q-r*.6), r*1.1); continue      # `pipe` leaves out thin steel in the far version
            pipe([(x, y, t), (x, y, q-r*.6)], r*.62, hue, ends=False); joints([((x, y, t+.14), UP), ((x, y, q-r-.13), UP)], r*.62, hue)
    g1, g2 = (r, r*.9)
    if G > 1: run([(5.3, start, z), (5.3, 13.9, z), (3.62, 13.9, z)], g1, hue, (False, True), .42); run([(6.4, start, z+.5), (6.4, 12.97, z+.5), (2.0, 12.97, z+.5), (2.0, 13.9, z+.5), (1.62, 13.9, z+.5)], g2, hue, (False, False), .30, every=99)
    else: run([(5.3, start, z), (5.3, 13.9, z), (3., 13.9, z), (3., 13.9, 3.22)], g1, hue, (False, True), .42); run([(6.4, start, z+.5), (6.4, 12.95, z+.5), (1., 12.95, z+.5), (1., 13.9, z+.5), (1., 13.9, 3.22)], g2, hue, (False, True), .28)
    y0, y1 = cells[0], cells[-1]; joints([((x, y0+(y1-y0)*q, h), (0, 1, 0)) for x, h in ((5.3, z), (6.4, z+.5)) for q in (.3, .72)], g1, hue)
    prop(6.4, 12.45, T, z+.5-g2+.02, .11); prop(*((3.6, 12.95) if G == 1 else (4.4, 12.97)), T, z+.5-g2+.02, .11)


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
    if G == 1: con.beam((-1.3, 0, zs), (1.3, 0, zs), .16, .15, 1.1); tint(.6); far_ or [box(RUST, (x, 0, zs), (.07, .20, .19)) for x in (-1.0, 0, 1.0)]
    else: tint(.95, dark); ibeam(METAL, (-1.32, 0, zs), (1.32, 0, zs), .16, .16, .03) if G == 2 else box(METAL, (0, 0, zs), (1.5, .42, .15))
    if G == 3: return gripper(zs+.075)
    tint(.35, '3a3d3f'); far_ or [bar(PAINT, (s*.92, 0, zs+.08), (s*.07, 0, t+.80), .035) for s in (-1, 1)]; far_ or [box(PAINT, (s*.92, 0, zs+.09), (.10, .10, .08)) for s in (-1, 1)]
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
def rinse_water(ys, z, x0, hue):
    """What the rinsing place needs: a branch with a valve from the south end of the feed line to its spray pipes along the lines `ys`, and a drain from its foot to the pipe of the used liquor."""
    q = .045; y = 2.04; pipe([(7.25, Y0+.60, 1.2), (7.25, y, 1.2), (7.70, y, 1.2), (7.70, y, z)], q, hue, bend=.10, ends=False); cock((7.25, 3.05, 1.2), (0, 1, 0), q); pipe([(7.70, ys[0]-.03, z), (7.70, ys[-1]+.03, z)], q*.8, hue, ends=False)
    pipe([(x0+.04, y-.10, .55), (7.5, y-.10, .55), (7.5, y-.10, DRAIN), (7.5, Y0+.60, DRAIN)], q*1.2, hue, bend=.12, ends=False); cock((7.72, y-.10, .55), (1, 0, 0), q*1.2)
    for s, y in zip((1, -1), ys):
        pipe([(7.70, y, z), (X1-.14, y, z)], .028, hue, ends=False)
        if near(): tint(.7, hue); [bar(ZINC if G > 1 else RUST, (X0+.3+.30*i, y, z-.01), (X0+.3+.30*i, y+s*.05, z-.055), .022) for i in range(8)]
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
    with here(x, y): frame(.7); rev(METAL, [(z-.09, r-.005), (z-.09, r+.045), (z+.05, r+.045), (z+.05, r-.005), (z-.09, r-.005)], 40 if near() else 28)
def pot(c, r, z0, z1, hue, k=.45, neck=.10, legs_=4, hoops=(), band=None, seed=2, foot=.3, turn=.785):
    """A small upright vessel on legs with a dished foot and a round lid. Returns the height of its neck."""
    sides = 32; shiny = hue == STEELP
    with here(*c):
        frame(.75)
        for i in range(legs_): a = turn+math.tau*i/legs_; p = polar(r*.90, a); m = METAL; tint(.75, FRAME); bar(m, (p.x, p.y, T), (p.x, p.y, z0+.22), .09); far() or box(m, (p.x, p.y, T+.02), (.20, .20, .04), a)
        dish = [(z0-r*foot*math.sin(t*math.pi/12), max(.02, r*math.cos(t*math.pi/12))) for t in range(6, -1, -1)]; bright(dish, None, .7, sides) if shiny else lid(dish, hue, sides, .75)
        wall(r, z0, z1, hue, 2, seed, None, sides); top = dome(r, z1, r*k, neck, hue, sides); far() or (tint(.55 if shiny else .72, STEELP if shiny else FRAME), [ribbon(r, z, .035, .035, ZINC if shiny else METAL, None, sides) for z in (*hoops, z1, z0)]); band and stripe(r, *band, band_hue(), sides)
    return top
def band_hue(): return WHITE if G > 1 else con.FADE[0]
def small_relief(p, turn=0., k=.6):
    """The safety valve of a small vessel or a pipe."""
    with placed(Matrix.Translation(V(p)) @ Matrix.Scale(k, 4)): relief((0, 0, 0), turn)
def post_ladder(x, y, z0, z1, out, back, at=None):
    """A ladder in front of a single post: its brackets hold a cross piece that is bolted to the post, `back` behind the rungs."""
    u = V((*EDGES[out], 0)); s = V((-u.y, u.x, 0)); at = at or [z0+.6+(z1-z0-1.)*i/3 for i in range(4)]; steps(x, y, z0, z1, out, back, at=at)
    if not far(): frame(.7); [bar(METAL, V((x, y, z))-u*back-s*.27, V((x, y, z))-u*back+s*.27, .06) for z in at]
def treads(x0, x1, y0, y1, z, n, hue, m=PAINT):
    """A short stair that climbs north to a walk at height `z`; its stringers stand on the slab."""
    tint(.75, hue); h = (z-T)/(n+1); d = (y1-y0)/n; [bar(m, (x, y0-.02, T+.03), (x, y1, z-.10), .05, .16) for x in (x0+.03, x1-.03)]; tint(.95, '4b5153'); [block(x0+.05, x1-.05, y0+d*i, y0+d*(i+1)-.03, T+h*(i+1)-.045, T+h*(i+1), PAINT) for i in range(n)]


# ------------------------------------------------------------------ grade 2: clean concrete and enamel, painted steel, about 1990
GAS2 = [Y0+(k+.5)*1.76 for k in range(5)]
def ground2(): ground([((9.2, 5.), 3.2, .55), ((9.2, 9.5), 3., .5), ((7.4, 13.), 2.4, .5), ((5.8, 6.), 2.5, .35), ((2., 11.), 2., .4), ((2., 5.6), 2.2, .5), ((2, 16.6), 2.2, .35)])
def plate_cells2():
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.025, y+PITCH/2-.025; tint(.62); block(X0+.12, X1-.12, a+.10, b-.10, T, .50, CON); trough(X0, X1, a, b, .50, RIM-.10, .11, LEVEL, COAT, 'b4b2a9', 'c9c9c1'); rim(X0-.03, X1+.03, a-.012, b+.012, RIM-.10, RIM, .135, COAT, WHITE)
        contacts(a+.085, b-.085); k != OPEN and plates(y, RIM+.13-H, 1. if k < 4 else .85, seed=k, cut=LEVEL-.02)
        if not far():       # steel clamps that hold the long walls, a drain cover in the foot
            frame(.8); [bar(METAL, (X1+.035, q, .46), (X1+.035, q, RIM-.12), .05, .07) for q in (a+.28, b-.28)]; near() and (tint(.55, STEELP), [box(ZINC, (X1+.075, q, z), (.03, .05, .05)) for q in (a+.28, b-.28) for z in (.62, 1.72)])
def gas_cells2():
    for k, y in enumerate(GAS2):
        a, b = y-.84, y+.84; tint(.62); block(4.92, 6.72, a+.10, b-.10, T, .50, CON); c = lin('b4b2a9'); faces(COAT, [(x, q, z) for z in (.50, 1.80) for x, q in ((4.78, a), (6.85, a), (6.85, b), (4.78, b))], [f for i, f in enumerate(g.CUBE) if i not in (0, 1)], False, [[q*.8 for q in c]]*4+[c]*4)
        frame(.8); block(4.72, 6.91, a-.03, b+.03, 1.80, 1.93, METAL); tint(.62, STEELP); far() or block(4.75, 6.88, a, b, 1.93, 1.985, ZINC); near() and (tint(.5, STEELP), [box(ZINC, (x, q, 2.0), (.06, .06, .05)) for x in (4.80, 5.31, 5.82, 6.33, 6.83) for q in (a+.05, b-.05)])
        pillow(4.86, 6.77, a+.08, b-.08, 1.98, 2.60, .27, WHITE); near() and [bar(METAL, (5.68, q, 2.61), (6.02, q, 2.61), .05, .06) for _ in (frame(.7),) for q in (y-.42, y+.42)]
        for x, q in ((7.2, y-.52), (7.6, (4.10, y+.52, y+.52, y+.52, 11.2)[k])): cell_strap(x, q); tint(1., PORC[G]); far() or box(COAT, (6.77, q, BZ-.15), (.07, .20, .15))      # clear of the contact bars and of the bars' supports, through a bushing
    headers(3.95, .20, STEELP, GAS2, 2.55, 3.28)
    for x, z, r in ((5.3, 3.95, .20), (6.4, 4.45, .18)):       # their blind ends to the south, each with a safety valve
        with spot((x, 3.33, z), '-Y'): bright([(-.10, r*1.5), (0, r*1.5), (.05, r*1.45)], None, .9, 24); cover(.05, r*1.45, '8a8a88'); bolts(.06, r*1.22, 10, .04)
        small_relief((x, 4.75, z+r-.02), 0. if x > 6 else math.pi)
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
    """Mast, transformer, a closed duct, rectifier; the switches stand south of the closed cells."""
    ref.cabinets(.50, 3.36, .55, 3.15, 3.0, 4, WHITE); house2(); frame(.8); block(.42, 3.44, .47, 3.23, 3.07, 3.17, METAL)
    soft(.72, 3.14, .78, 2.92, .16, [(3.17, .04), (3.30, .04), (3.34, 0), (3.62, 0), (3.74, .10)], COAT, WHITE, 1., None, .05); roof_fans(.90, 2.96, .92, 2.78, 3.72, 2, 1, None, .44, .05)
    tint(.35, DARKP); far() or [block(3.36, 3.375, 1.30, 1.75, z, z+.05, PAINT) for z in (.7, .82, .94, 1.06, 1.18, 1.3)]; tint(1., PORC[G]); block(3.36, 3.45, 2.02, 2.84, BZ-.12, BZ+.42, COAT); steps(3.56, .95, T, 3.95, 'E', .20, at=(.6, 1.7, 2.8))
    near() and [junction((3.36, 1.55, 2.2), (1, 0, 0), 1, 1.5)]; tint(.8, GREYP); block(1.42, 2.42, 3.15, 4.24, 1.52, 2.35, COAT); frame(.7); far() or [block(1.38, 2.46, y-.03, y+.03, 1.48, 2.39, METAL) for y in (3.2, 3.7, 4.2)]
    # The transformer in its sill; cooling fins on both sides, the oil drum on top.
    tint(.66); [block(*q, T, .42, CON) for q in ((.36, 3.42, 3.98, 4.12), (.36, 3.42, 6.83, 6.96), (.36, .50, 4.12, 6.83), (3.28, 3.42, 4.12, 6.83))]; tint(.42); block(.50, 3.28, 4.12, 6.83, T, .24, CON); tint(.7); block(1.2, 2.6, 4.3, 6.75, .20, .46, CON)
    soft(1.18, 2.62, 4.25, 6.80, .10, [(.46, 0), (2.70, 0)], COAT, '6b7478', .9, None, .05); frame(.85); block(1.08, 2.72, 4.15, 6.90, 2.70, 2.80, METAL); near() and (tint(.5, STEELP), [box(ZINC, (x, y, 2.82), (.05, .05, .04)) for x in (1.13, 2.67) for y in (4.3+.35*i for i in range(8))])
    for x0, s in ((.56, 1), (2.70, -1)):
        a, b = (x0, x0+.54) if s > 0 else (x0, x0+.54); k = 14 if near() else 9 if not far() else 5
        for i in range(k): y = 4.36+2.32*i/(k-1); tint((.78, .92)[i % 2], 'a9adac'); block(a, b, y-.022, y+.022, .72, 2.50, COAT)
        frame(.85); [bar(METAL, ((a+b)/2, 4.28, z), ((a+b)/2, 6.76, z), .10) for z in (.72, 2.50)]; far() or [bar(METAL, ((a+b)/2, y, 2.50), (1.9, y, 2.50), .09) for y in (4.75, 6.3)]; [bar(METAL, ((a+b)/2, y, T+.06), ((a+b)/2, y, .72), .07) for y in (4.5, 6.55)]
    r = .30
    with spot((.98, 4.45, 3.40), 'Y'): h = [(.10*(1-math.sin(t*math.pi/8)), r*math.cos(t*math.pi/8)) for t in range(3, -1, -1)]; bright(h+[(2.1-z, q) for z, q in h[::-1]], None, .95, 28); cover(.10*(1-math.sin(3*math.pi/8)), r*math.cos(3*math.pi/8), '7d7c79', None, 0, -1); cover(2.1-.10*(1-math.sin(3*math.pi/8)), r*math.cos(3*math.pi/8), '7d7c79')
    frame(.8); [(bar(METAL, (.98, y, 2.80), (.98, y, 3.12), .16, .10), far() or bar(METAL, (.98, y, 2.86), (1.4, y, 2.80), .08)) for y in (4.95, 6.05)]; pipe([(1.27, 5.5, 3.40), (1.62, 5.5, 3.40), (1.62, 5.5, 2.80)], .05, '6b7478', ends=False); far() or (tint(.9, '6b7478'), box(PAINT, (1.62, 5.5, 3.08), (.16, .16, .2)))
    for y in (4.75, 5.5, 6.25): frame(.7); far() or box(METAL, (2.12, y, 2.84), (.30, .30, .08)); porcelain((2.12, y, 2.88), .92, .125, 6)
    small_relief((2.45, 6.55, 2.72), 0., .45); mast((.38, 7.08), 7.15, 6.42, (1.0, 1.8, 2.6), [(2.12, 4.75+.75*i, 3.80) for i in range(3)])
    # The switches, with two bridges of copper to the main bars.
    ref.cabinets(4.82, 6.70, .82, 1.55, 1.95, 3, WHITE); frame(.8); block(4.74, 6.78, .74, 1.63, 2.02, 2.10, METAL)
    for x, y in ((5.35, 2.25), (6.0, 2.6)): bridge_bar(x, 1.3, y, 2.10, BZ+.28, 2.86)
def bridge_bar(x, y0, y1, za, zb, zt):
    """Two flat bars that rise from a cabinet, cross to a main bar and come down on it, clear of the other one."""
    porcelain((x, y0, za), .10, .10, 1)
    for q in (-.09, .09):
        t = .05; cu(x+q-t, x+q+t, y0-.022, y0+.022, za+.08, zt, .95); cu(x+q-t, x+q+t, y0-.022, y1+.022, zt, zt+.044, 1.05); cu(x+q-t, x+q+t, y1-.022, y1+.022, zb-.01, zt, .95)
    if near(): tint(.5, STEELP); [box(ZINC, (x+q, y, zt+.06), (.05, .05, .035)) for q in (-.09, .09) for y in (y0+.07, y1-.07)]
def mast(c, top, arm_, xs, ends, hue=None):
    """The post on which the cables arrive: a crossarm to the east with three insulators, and a cable from each to the machine."""
    x, y = c; m = METAL; frame(.85); bar(m, (x, y, T), (x, y, top), .20); far() or box(m, (x, y, T+.03), (.40, .40, .06)); near() and [box(IRON, (x+a*.15, y+b*.15, T+.08), (.05, .05, .05)) for a, b in SQUARE]; bar(m, (x, y, arm_), (xs[-1]+.22, y, arm_), .13, .14); far() or bar(m, (x, y, arm_-.85), (xs[0]+.25, y, arm_-.05), .09); box(m, (x, y, top+.02), (.26, .26, .05))
    for q, e in zip(xs, ends): porcelain((q, y, arm_+.07), .36, .08, 3); wire(sag((q, y, arm_+.40), e, .22, 8 if near() else 4), .02)
def feed2():
    """Brine tank, pump, two filters; the feed goes over the aisle, a thin branch of it up to the gas washers."""
    c = (1.9, 9.); r, z1 = 1.42, 3.85
    with here(*c):
        tint(.74); rev(CON, [(T, r+.18), (.32, r+.18), (.32, 0)], 44); frame(.7); rev(METAL, [(.32, r+.09), (.40, r+.09), (.40, r-.02)], 44); near() and bolts(.42, r+.045, 22, .05); wall(r, .38, z1, CREAM, 3, 11); crown(dome(r, z1, r*.32, .16, CREAM)); tint(.72, FRAME); far() or [ribbon(r, z, .05, .055, METAL) for z in (1.40, 3.35)]; towers.manway(r, math.radians(-150), 1.45, .32)
    a = lad = math.radians(-38); n = 14 if near() else 9; zr = z1+.05; ref.fence([at_c(c, r-.13, a+.36+(math.tau-.72)*i/n, zr) for i in range(n+1)])
    gas.way_up(c, r-.02, lad, (z1+.05,), False, r); relief(tuple(at_c(c, .70, 2.2, on_dome(r, z1, r*.32, .70))), 2.2); q = at_c(c, .65, .5, on_dome(r, z1, r*.32, .65)); nozzle(tuple(q), .11, None, .12)
    with here(*q): tint(.9, STEELP); rev(ZINC, [(.18, .085), (.205, .085), (.205, 0)], 16)          # a blank plate closes it
    port_at('W', 9., .15, PIPE, inner=.5); joints([((.55, 9., LOW), (1, 0, 0))], .15, PIPE); run([(1.9, 10.38, LOW), (1.9, 10.58, LOW)], .12, PIPE, (False, False)); inline_pump((1.9, 10.90, LOW), (0, 1, 0), .8, STEELP); y1 = FY-.42
    pipe([(1.9, 11.22, LOW), (1.9, y1+.02, LOW)], .10, PIPE, ends=False); pipe([(1.9, 11.34, LOW), (.85, 11.34, LOW), (.85, y1+.02, LOW)], .09, PIPE, bend=.12, ends=False)
    for x, s in ((.85, 5), (1.9, 6)): top = pot((x, FY), .42, .56, 2.25, WHITE, .5, .11, 4, (), None, s, .3); stripe_at((x, FY), .42, 1.45, 1.56, FRAME); joints([((x, FY, top+.10), UP)], .10, PIPE); small_relief((x-.2, FY+.16, on_dome(.42, 2.25, .21, .26)-.02), math.pi, .5); gauge((x, FY-.42, 1.95), '-Y', .09)
    pipe([(1.9, FY, top-.02), (1.9, FY, 2.92)], .10, PIPE, ends=False); stile(3.50, 3.86, 9.06); run([(.85, FY, top-.02), (.85, FY, 3.0), (4.9, FY, 3.0), (4.9, FY, 1.2), (7.25, FY, 1.2), (7.25, Y0+.55, 1.2)], .105, PIPE, (False, True), .28); joints([((3.3, FY, 3.0), (1, 0, 0)), ((4.9, FY, 2.1), UP), ((6.1, FY, 1.2), (1, 0, 0))], .105, PIPE); valve((4.15, FY, 3.0), UP, .13, .30); prop(3.55, FY, T, 2.91, .09)
def crown(z, r=.16):
    """The bolted lid on the middle of a dome, which ends at a neck and would stay open there."""
    tint(.78, STEELP); rev(ZINC, [(z-.05, r+.07), (z+.05, r+.07), (z+.05, 0)], 24 if near() else 12); near() and (bolts(z+.065, r+.035, 8, .035), tint(.6, STEELP), bar(ZINC, (-.07, 0, z+.09), (.07, 0, z+.09), .025))
def stile(x0, x1, y, z=1.03):
    """Two steps up, a small platform and two steps down, over the pipe that comes back from the liquor tank: the way to the washers' ladder."""
    hue = FRAME if G == 2 else '7e7c79'; a, b = y-.36, y+.36
    for x in (x0+.02, x1-.02): tint(.75, FRAME); [bar(METAL, u, v, .04, .12) for u, v in (((x, a-.42, T+.02), (x, a, z-.08)), ((x, a, z-.08), (x, b, z-.08)), ((x, b, z-.08), (x, b+.42, T+.02)))]
    tint(.95, '4b5153' if G == 2 else hue); block(x0, x1, a, b, z-.04, z, PAINT); [block(x0+.02, x1-.02, q-.09, q+.09, h-.035, h, PAINT) for q, h in ((a-.14, .74), (a-.31, .45), (b+.14, .74), (b+.31, .45))]
    m, h_ = (PAINT, RAIL) if G == 2 else (COAT, '94928e'); tint(.95, h_); w = .045 if not far() else .07; [bar(m, (x1-.02, q, z), (x1-.02, q, z+1.0), w) for q in (a, b)]; bar(m, (x1-.02, a, z+1.0), (x1-.02, b, z+1.0), w); far() or bar(m, (x1-.02, a, z+.5), (x1-.02, b, z+.5), w)
def side_landing(z):
    """Beside the washers' ladder: one steps west from the rungs on to it and walks in between the two washers."""
    x0, x1, y0, y1 = 2.0, 2.68, 12.13, 12.84; hue = '4b5153' if G == 2 else '7e7c79'; tint(1., hue); block(x0, x1, y0, y1, z-.05, z, PAINT); near() and (tint(.55, '3a4042'), [block(x0+.02, x1-.02, y0+.12*i-.01, y0+.12*i+.01, z, z+.005, PAINT) for i in range(1, 6)]); frame(.75); [bar(METAL, u, v, .06, .14) for u, v in (((x0+.03, y0, z-.12), (x0+.03, y1+.8, z-.12)), ((x1-.03, y0, z-.12), (x1-.03, y1, z-.12)), ((x0, y0+.03, z-.12), (x1, y0+.03, z-.12)))]
    return [(x1, y0+.03, z), (x0+.03, y0+.03, z), (x0+.03, 12.89, z)]
def stripe_at(c, r, z0, z1, hue):
    with here(*c): stripe(r, z0, z1, hue, 32)
def tank_n(r, z1, rise, hue):
    """The liquor tank in the north."""
    c = (5.9, 15.3)
    with here(*c): tint(.74); rev(CON, [(T, r+.10), (.19, r+.10), (.19, 0)], 44); wall(r, .18, z1, hue, 2, 8); crown(dome(r, z1, rise, .16, hue)); frame(.72); far() or [ribbon(r, z, .045, .05, METAL) for z in (1.08, z1)]
def cooler2():
    tank_n(1.25, 2.05, .26, WHITE); small_relief((6.25, 14.72, on_dome(1.25, 2.05, .26, .68)-.02), -1.2, .55); con.table(4.82, 6.98, (14.42, 16.40), 3.36, .16); frame(.75); far() or [bar(METAL, (x, 14.5, 2.45), (x, 15.2, 3.2), .07) for x in (4.82, 6.98)]
    con.louvred(4.70, 7.10, 14.33, 16.52, 3.36, 4.25, []); roof_fans(4.76, 7.04, 14.39, 16.46, 4.25, 2, 2, None, .74, .03); steps(7.24, 15.95, T, 5.25, 'E', (5.9, 15.3, 1.25), at=(1.0, 1.9)); tint(.7, FRAME); far() or [bar(METAL, (7.0, 15.95+q, 4.0), (7.24, 15.95+q, 4.0), .05) for q in (-.24, .24)]; tint(.7, FRAME); far() or [bar(METAL, (7.0, 15.95+q, 3.26), (7.24, 15.95+q, 3.26), .05) for q in (-.24, .24)]
def washers2():
    """Two washers with their blowers. Washing liquid comes from the feed pump by the thin riser; each drain has its own bend full of water and its own entry into the liquor tank."""
    top = 9.3; r = .68
    for x in (1., 3.):
        c = (x, 13.9); h = upright(c, r, top, STEELP, .5, .22, 5, (2.4, 4.9), (7.95, 8.50), int(x), 40, .10, WHITE); joints([((x, 13.9, h+.10), UP)], .19, STEELP); hatch(at_c(c, r-.02, math.radians(-100 if x < 2 else -132), 1.75), polar(1, math.radians(-100 if x < 2 else -132)), .26)
        run([(x, 13.9, h-.03), (x, 13.9, 10.12), (x, 15.4, 10.12), (x, 15.4, 2.50)], .19, STEELP, (False, True), .42); joints([((x, 15.4, z), UP) for z in (7.6, 5.0)], .19, STEELP); [con.arm((x, 13.9+r-.03, z), (x, 15.25, z), .08) for z in (4.4, 8.75)]; con.arm((x, 14.78, 6.5), (x, 15.25, 6.5), .08)
        t = pot((x, 15.4), .50, .88, 2.32, WHITE, .45, .20, 4, (), (1.45, 1.56), 3, .3); small_relief((x-.30, 15.22, on_dome(.5, 2.32, .225, .35)-.02), math.pi*1.25, .55); gully((x+.48, 15.4), .98, STEELP); small_relief(tuple(at_c(c, .42, 2.3, on_dome(r, top, r*.5, .42)-.02)), 2.3, .7)
        blower2(x)
    pipe([(3.64, 13.9, 1.3), (4.28, 13.9, 1.3), (4.28, 13.9, .44), (4.28, 14.3, .44), (4.28, 14.3, .95), (4.28, 15.15, .95), (4.68, 15.15, .95)], .06, STEELP, bend=.13, ends=False); pipe([(1.64, 13.9, 1.3), (2.0, 13.9, 1.3), (2.0, 13.9, .44), (2.0, 14.80, .44), (4.46, 14.80, .44), (4.46, 14.80, 1.20), (4.46, 15.45, 1.20), (4.68, 15.45, 1.20)], .06, STEELP, bend=.13, ends=False)
    joints([((3.76, 13.9, 1.3), (1, 0, 0)), ((1.76, 13.9, 1.3), (1, 0, 0))], .06, STEELP)
    z = 6.6; holed(.22, 3.80, 12.84, 14.80, z, [(x, 13.9, r+.07) for x in (1., 3.)]); y0, y1, a, b = 12.89, 14.75, .27, 3.75; ref.fence(side_landing(z)+[(a, y0, z), (a, y1, z), (b, y1, z), (b, y0, z), (2.72, y0, z)])
    frame(.8); [(bar(METAL, (x, y, T), (x, y, z-.2), .11), far() or box(METAL, (x, y, T+.03), (.26, .26, .06))) for x in (.30, 3.72) for y in (13.40, 14.48)]
    steps(2.95, 12.72, T, z+1.1, 'S', (3., 13.9, r), at=(1.5, 3.3, 5.3)); far() or [bar(frame(.7), (2.95+q, 12.72, z-.06), (2.95+q, 12.88, z-.06), .05) for q in (-.24, .24)]
    pipe([(2.36, FY, 3.08), (2.36, FY, 8.78), (2.0, FY, 8.78), (2.0, 13.9, 8.78)], .055, STEELP, bend=.14, ends=False); pipe([(1.62, 13.9, 8.78), (2.38, 13.9, 8.78)], .055, STEELP, ends=False); [con.arm((2.36, 12.88, h), (2.36, FY, h), .06) for h in (6.5,)]
    if near(): lamp(3.6, 14.6, z, 1.95); lamp(.5, 14.6, z, 1.95)
def blower2(x, y=16.65, z=.97):
    """The gas enters at the eye on the east face and leaves at the foot of the rim, straight out over the north edge."""
    tint(.72); block(x-.72, x+.45, y-.42, y+.42, T, .30, CON); frame(.7); block(x-.30, x+.30, y-.36, y+.10, .30, .62, METAL); block(x-.68, x-.38, y-.18, y+.18, .30, .80, METAL); r = .52
    with spot((x-.24, y, z), 'X'): tint(.95, WHITE); q = lin(WHITE); smooth(COAT, [(0, .10), (0, r-.05), (.05, r), (.43, r), (.48, r-.05), (.48, .16)], 36, lambda a, o, up: q); frame(.75); [rev(METAL, [(h-.025, r-.01), (h-.025, r+.04), (h+.025, r+.04), (h+.025, r-.01)], 36) for h in (.03, .45)]; near() and bolts(.485, r-.10, 16, .04)
    tint(.95, WHITE); block(x-.20, x+.20, y, y+.62, PORT-.17, PORT+.20, COAT); frame(.75); block(x-.25, x+.25, y+.60, y+.66, PORT-.22, PORT+.25, METAL); port_at('N', x, .18, STEELP, PORT, .74); motor_on((x-.26, y, z), (-1, 0, 0), .20, .34, TEALP)
    run([(x+.44, 15.4, 1.75), (x+.66, 15.4, 1.75), (x+.66, y, 1.75), (x+.66, y, z), (x+.24, y, z)], .13, STEELP, (False, True), .17)
def motor_on(*a): con.motor_on(*a)
def store2():
    """Two stands with raw plates under the crane, a roller table with strapped sheets, drums."""
    for j, y in enumerate((14.3, 15.75)):
        frame(.85)
        for s in (-1, 1): frame(.85); bar(METAL, (7.95, y+s*.62, RIM+.035), (10.55, y+s*.62, RIM+.035), .10, .10); tint(1., RUBBER); bar(COAT, (8.0, y+s*.62, RIM+.095), (10.5, y+s*.62, RIM+.095), .08, .02); frame(.85); [(bar(METAL, (x, y+s*.62, T), (x, y+s*.62, RIM), .11), far() or box(METAL, (x, y+s*.62, T+.02), (.22, .22, .04))) for x in (8.0, 10.5)]
        [bar(METAL, (x, y-.62, z), (x, y+.62, z), .08) for x in (8.0, 10.5) for z in (.50, 1.2)]; plates(y, RIM+.13-H, 1., seed=20+j)
    frame(.8); [bar(METAL, (7.95, y, .62), (11.3, y, .62), .10, .15) for y in (16.72, 17.58)]; [bar(METAL, (x, y, T), (x, y, .55), .10) for x in (8.05, 9.6, 11.2) for y in (16.72, 17.58)]; k = 16 if near() else 8 if not far() else 0
    for i in range(k):
        with spot((8.05+3.15*i/(k-1), 16.76, .72), 'Y'): bright([(0, .055), (.78, .055)], None, .95, 10)
    for x in (8.15, 9.35):
        e = random.Random(round(x*10)); k = 12 if near() else 6 if not far() else 2
        for i in range(k): o = e.uniform(-.012, .012); a, b = .78+.72*i/k, .78+.72*(i+.90)/k; cu(x+o, x+1.02+o, 16.80, 17.50, a, b, e.uniform(.78, 1.), () if i in (0, k-1) else (0, 1), 'sheet')
        tint(.7, '4c4e4e'); far() or [(block(x+q, x+q+.05, 16.785, 17.515, 1.50, 1.515, PAINT), [block(x+q, x+q+.05, y, y+.015, .76, 1.51, PAINT) for y in (16.77, 17.515)]) for q in (.2, .75)]
    [white_drum(11.10, y) for y in (14.05, 14.75, 15.45)]
def white_drum(x, y, hue=None, z=T):
    with here(x, y, z): c = lin(hue or WHITE); smooth(COAT, [(0, .27), (.03, .29), (.28, .29), (.30, .30), (.32, .29), (.60, .29), (.62, .30), (.64, .29), (.87, .29), (.90, .28)], 24, lambda a, o, up: c); cover(.88, .27, 'b9b7b0', COAT); near() and (tint(.5, DARKP), box(PAINT, (.14, .08, .89), (.07, .07, .03)))
def sheen(s):
    """How light a polished front is at the place `s` (0 to 1) across it: a bright band, a dark one beside it, a thin second light."""
    return .74+.34*math.exp(-((s-.20)/.07)**2)-.30*math.exp(-((s-.36)/.07)**2)+.26*math.exp(-((s-.66)/.05)**2)-.16*math.exp(-((s-.84)/.08)**2)
def rinse2():
    """The washing machine: a box of brushed steel, open on top, where sprays rinse the rack that the crane lets down. It stands ready and empty."""
    a, b = .97, 2.51; frame(.7); block(X0+.03, X1-.03, a+.03, b-.03, T, .46, METAL); t = .055; z1 = RIM-.06; q = lin('cfd0ce'); lo = .42; R_ = lambda d, z: [V((X0+d, a+d, z)), V((X1-d, a+d, z)), V((X1-d, b-d, z)), V((X0+d, b-d, z))]
    for i in range(4):
        j = (i+1) % 4; n = (16 if near() else 8 if not far() else 1) if i < 2 else 1; zs = ((lo, .62), (.62, .84), (z1, 1.)); k_ = (1., .92, .7, .85)[i]; P_ = [R_(0, z)[i].lerp(R_(0, z)[j], k/n) for z, _ in zs for k in range(n+1)]; faces(COAT, P_, [(r*(n+1)+k, r*(n+1)+k+1, (r+1)*(n+1)+k+1, (r+1)*(n+1)+k) for r in (0, 1) for k in range(n)], False, [[min(1., c*w*k_*(sheen(k/n) if n > 1 else .8)) for c in q] for _, w in zs for k in range(n+1)])
        faces(COAT, [R_(t, z)[k] for z in (LEVEL-.02, z1) for k in (i, j)], [(1, 0, 2, 3)], False, [[c*.30 for c in q]]*2+[[c*.72 for c in q]]*2)
    tint(1., 'd9dad8'); rim(X0-.015, X1+.015, a-.015, b+.015, z1-.045, z1, .075, COAT, 'cfd0ce', .95); liquor(X0+t, X1-t, a+t, b-t, POOL, 1., 'cfd0ce'); comb(ZINC, STEELP); rinse_water((a+.10, b-.10), z1+.035, X0, STEELP)
    for y in (RINSE-.66, RINSE+.66): tint(.9, STEELP); bar(ZINC, (X0+.04, y, z1+.07), (X1-.04, y, z1+.07), .055, .14); tint(1., RUBBER); bar(COAT, (X0+.10, y, RIM+.092), (X1-.10, y, RIM+.092), .055, .02)
    z0, zt = .86, 1.56; w = .065; joint((HX, a-.004, lo), (HX, a-.004, z0-w)); joint((HX, a-.004, zt+w), (HX, a-.004, z1-.05)); joint((X1+.004, RINSE, lo), (X1+.004, RINSE, z1-.05)); joint((X0+.02, a-.004, .62), (X1-.02, a-.004, .62), .012)
    tint(1., 'c9cbc8'); [block(*p, COAT) for p in ((8.30, 10.20, a-.035, a, z0-w, z0), (8.30, 10.20, a-.035, a, zt, zt+w), (8.30, 8.37, a-.035, a, z0, zt), (10.13, 10.20, a-.035, a, z0, zt))]; q = [(8.37, a-.012, z0), (10.13, a-.012, z0), (10.13, a-.012, zt), (8.37, a-.012, zt)]; faces(COAT, q, [(0, 1, 2, 3)], False, [lin('2c3b40', v) for v in (.7, .7, 1.8, 1.5)])
    near() and [box(IRON, (x, a-.045, z), (.04, .03, .04)) for _ in (tint(.6),) for x in (8.335, 8.95, 9.55, 10.165) for z in (z0-.035, zt+.035)]
def walk2(z=1.05):
    """The raised walk along the east side of the plate cells, its stair at the south end."""
    tint(1., '4b5153'); block(10.68, 11.38, 2.6, 12.1, z-.05, z, PAINT); near() and (tint(.55, '3a4042'), [block(10.70, 11.36, y-.012, y+.012, z, z+.005, PAINT) for y in (2.72+.24*i for i in range(39))]); frame(.75); [bar(METAL, (x, 2.6, z-.12), (x, 12.1, z-.12), .06, .14) for x in (10.72, 11.34)]
    for y in (2.72, 5.2, 7.8, 9.9, 12.0): [(bar(METAL, (x, y, T), (x, y, z-.12), .07), far() or box(METAL, (x, y, T+.02), (.16, .16, .04))) for x in (10.72, 11.34)]
    treads(10.70, 11.36, 1.85, 2.6, z, 3, FRAME, METAL); ref.fence([(11.34, 2.62, z), (11.34, 12.08, z), (10.72, 12.08, z)]); tint(.95, RAIL); w = .05 if not far() else .08; [bar(PAINT, (11.34, 1.90, T+.05+h), (11.34, 2.62, z+h), w) for h in ((1.1, .55) if not far() else (1.1,))]; bar(PAINT, (11.34, 1.90, T+.05), (11.34, 1.90, T+1.15), w)
def girder(a, b, h, w, t):
    """A rolled beam in plain paint. Its web lies only 1.5 cm behind the flanges and is painted darker: in a deep, narrow recess the sun's shadow breaks up into steps like a zip."""
    a, b = V(a), V(b); z = g.frame(a, b)[2]; keep = TINT[:]; [bar(COAT, a+z*s*(h-t)/2, b+z*s*(h-t)/2, w, t) for s in (-1, 1)]; TINT[:] = [q*(.62 if not far() else 1.) for q in keep]; bar(COAT, a, b, w-.03, h-2*t); TINT[:] = keep
def runway2():
    """Steel columns, beams and rails; between two of the columns nothing crosses."""
    z = RAIL_
    for x in (XW, XE):
        for y in POSTS:
            frame(.62); girder((x, y, T), (x, y, z-.48), .24, .20, .03) if not far() else bar(COAT, (x, y, T), (x, y, z-.48), .20, .24); frame(.95); far() or (box(METAL, (x, y, T+.03), (.36, .40, .06)), box(METAL, (x, y, z-.50), (.30, .34, .04))); near() and [box(IRON, (x+a*.14, y+b*.16, T+.08), (.05, .05, .05)) for a, b in SQUARE]
            far() or [bar(METAL, (x, y+s*.10, z-1.30), (x, y+s*.78, z-.46), .09) for s in (-1, 1) if .5 < y+s*.78 < 17.8]
        frame(.60); girder((x, .5, z-.29), (x, 17.8, z-.29), .38, .20, .035);      # plain paint: the picture of METAL would repeat like a zip on narrow faces
        tint(.62, STEELP); bar(ZINC, (x, .5, z-.05), (x, 17.8, z-.05), .06, .10); frame(.6); [box(METAL, (x, y, z+.14), (.16, .10, .28)) for y in (.55, 17.75)]; tint(1., YELLOW); far() or [box(COAT, (x, y, z+.14), (.12, .06, .12)) for y in (.63, 17.67)]
    post_ladder(4.16, 7.3, T, z-.06, 'W', .20); festoon(XE-.27, z-.13, STEELP, METAL)
def festoon(x, w, hue, m):
    """The hoist's cable: it hangs in loops from a wire along the eastern runway."""
    grip = lambda: tint(.5) if G == 1 else frame(.7); grip(); far() or [bar(m, (x, q, w), (XE-.10, q, w), .045) for q in (.62, 4., 7.3, 10.6, 13.45, 17.68)]; tint(.5, STEELP); bar(ZINC, (x, .62, w), (x, 17.68, w), .022 if near() else .03); n = 15; L = (17.4-.9)/n
    for i in range(n):
        a = .9+L*i; k = 10 if near() else 5 if not far() else 2; wire([(x, a+L*j/k, w-.07-.36*(1-(2*j/k-1)**2)) for j in range(k+1)], .020, '33302e', .32, None, False); near() and (grip(), box(m, (x, a, w-.04), (.05, .05, .09)))
def bridge2():
    """The travelling bridge. Origin: the hook's line on the rails. It passes every column by at least 5 cm and everything on the plot from above."""
    L0, L1 = XW-HX, XE-HX
    for x in (L0, L1):
        tint(.9, '4c5254'); box(METAL, (x, 0, .24), (.26, 1.90, .28)); far() or [cyl((x-.05, s*.72, .165), 'X', .16, .10) for s in (-1, 1)]; far() or [box(METAL, (x, s*.98, .24), (.12, .06, .12)) for _ in (tint(.35),) for s in (-1, 1)]
    for s in (-1, 1):
        soft(L0-.20, L1+.20, s*.55-.16, s*.55+.16, .05, [(.38, 0), (.96, 0)], COAT, WHITE, 1., None, .035); frame(.7); far() or [box(METAL, (x, s*.55, .37), (.20, .26, .06)) for x in (L0, L1)]; tint(.55, STEELP); far() or bar(ZINC, (L0+.3, s*.55, .98), (L1-.3, s*.55, .98), .05, .04)
    tint(1., '4b5153'); block(L0-.1, L1+.1, .72, 1.05, .86, .90, PAINT); frame(.7); far() or [bar(METAL, (x, .70, .82), (x, 1.05, .84), .05) for x in (L0+.1+i*1.39 for i in range(6))]; ref.fence([(L0-.05, 1.01, .90), (L1+.05, 1.01, .90)], 1.0)
    for x, s in ((L0, 1), (L1, -1)): motor_on((x+s*.13, .72, .27), (s, 0, 0), .10, .26, TEALP); frame(.7); far() or box(METAL, (x+s*.16, .72, .27), (.08, .22, .22))      # each end drives one of its wheels
    tint(.35, '33302e'); far() or (tube(PAINT, sag((L1-.27, -.10, .02), (.55, -.10, 1.16), .12, 8 if near() else 4), .022, 6), bar(METAL, (L1-.27, -.10, .0), (L1-.10, -.10, .30), .05))
    # The trolley: a frame with a gap for the ropes, the winch, its motor and a brake.
    frame(.85); [block(-.62, .66, s*.42-.24 if s < 0 else .27, -.27 if s < 0 else s*.42+.24, 1.00, 1.10, METAL) for s in (-1, 1)]; [block(x-.05, x+.05, -.27, .27, 1.0, 1.10, METAL) for x in (-.57, .61)]; far() or [block(x-.04, x+.04, -.26, .26, 1.10, 1.62, METAL) for x in (-.50, .30)]
    motor_on((.36, 0, 1.40), (1, 0, 0), .20, .42, TEALP); tint(.7, '4c5254'); far() or box(METAL, (.55, -.02, 1.13), (.30, .34, .08)); tint(.95, 'aeb2b0'); box(COAT, (-.62, 0, 1.34), (.20, .34, .42))
def cyl(p, axis, r, L, hue='3a3d3f', m=None, n=18):
    with spot(p, axis): tint(.9, hue); rev(m or PAINT, [(0, 0), (0, r), (L, r), (L, 0)], n)
def winch():
    """The rope drum, round the local z axis, which lies along the bridge; its wound rope shows in rings. Origin: its middle."""
    r = .20 if G == 2 else .19; L = .34 if G == 2 else .34; hue = STEELP if G == 2 else con.FADE[0]; m = ZINC if G == 2 else PAINT; tint(.8, hue); [rev(m, [(z-.02, 0), (z-.02, r+.07), (z+.02, r+.07), (z+.02, 0)], 24) for z in (-L, L)]; rev(m, [(-L, r), (L, r)], 20)
    k = 14 if near() else 5 if not far() else 1; d = 2*(L-.05)/k; [(tint((.38, .55)[i % 2], '6f6c66'), rev(PAINT, [(-L+.05+d*i, r+.012), (-L+.05+d*(i+.5), r+.030), (-L+.05+d*(i+1), r+.012)], 20)) for i in range(k)]; near() and [(tint(1., YELLOW if G == 2 else '2f3337'), box(COAT if G == 2 else PAINT, polar(r+.035, a, s*(L+.022)), (.05, .10, .008), a)) for a in (0, 2.1, 4.2) for s in (-1, 1)]
def g2(): return [ground2, mainbars, plate_cells2, gas_cells2, current2, feed2, cooler2, washers2, store2, rinse2, walk2, runway2, lines2]
def lines2(): feedline((GAS2, 6.85)); out(STEELP)


# ------------------------------------------------------------------ grade 3: cased, driverless, under glass
STACK = (4.4, 7.35, 10.3)                             # middles of the three filter-press stacks
HOT, ROOF = (8.15, 11.3, 13.85, 17.45), 4.2           # the hot cell and its flat roof
def ground3(): ground([((9.2, 5.), 2.6, .3), ((7.4, 13.), 2., .3), ((10.2, 15.), 2.2, .35), ((2., 8.5), 2., .25), ((2, 16.6), 2.2, .25)])
def slab_(m, poly, a, b, axis='Y'):
    """A plate or beam with the outline `poly`, given as (x, z) from y = a to b, or with axis X as (y, z) from x = a to b."""
    at = (lambda q, u, z: (u, q, z)) if axis == 'Y' else (lambda q, u, z: (q, u, z)); n = len(poly); pts = [V(at(q, u, z)) for q in (a, b) for u, z in poly]; mid = sum(pts, V((0, 0, 0)))/len(pts); fs = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    faces(m, pts, [f if (pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[1]]).dot(sum((pts[i] for i in f), V((0, 0, 0)))/len(f)-mid) > 0 else f[::-1] for f in fs])
def basin(x0, x1, y0, y1, z1, t, level, hue, pale=1.):
    """The inside of an open case: its four walls from the edge down into the liquor."""
    in_ = lin(hue); R_ = lambda z: [(x0+t, y0+t, z), (x1-t, y0+t, z), (x1-t, y1-t, z), (x0+t, y1-t, z)]
    faces(COAT, R_(z1)+R_(level-.02), [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], False, [[q*.8 for q in in_]]*4+[[q*.36 for q in in_]]*4); liquor(x0+t, x1-t, y0+t, y1-t, level, pale, hue)
def hot_bars(xs):
    """Both bundles go on to the hot cell. Plus climbs its west wall and crosses the roof to the bar of the electrodes; minus goes in low, through a porcelain plate."""
    z = 4.62; x = 7.88; busbar([(xs, 2.25, BZ), (7.6, 2.25, BZ), (7.6, 14.4, BZ), (x+.03, 14.4, BZ)]); busbar([(xs, 2.6, BZ), (7.2, 2.6, BZ), (7.2, 14.8, BZ), (HOT[0]-.005, 14.8, BZ)], ends=0)
    for q in (-.075, 0, .075): cu(x-.09, x+.09, 14.4+q-.019, 14.4+q+.019, BZ+.28, z, 1.+q)
    busbar([(x, 14.4, z), (9.95, 14.4, z), (9.95, 16.25, z)], .24, joints_=1.6); tint(1., PORC[G]); block(HOT[0]-.06, HOT[0]+.02, 14.52, 15.08, BZ-.14, BZ+.42, COAT); near() and (tint(.5, STEELP), [box(ZINC, (HOT[0]-.06, y, h), (.03, .05, .05)) for y in (14.57, 15.03) for h in (BZ-.09, BZ+.37)])
    porcelain((HOT[0]+.01, 14.4, 3.30), .17, .10, 2, '-X'); [porcelain((*q, ROOF-.02), z-ROOF+.02, .10, 3) for q in ((8.85, 14.4), (9.95, 14.95), (9.95, 15.75))]
def plate_cells3():
    """Six cases. Three have their two sliding halves shut; the third stands open under the crane."""
    for k, y in enumerate(CY):
        a, b = y-PITCH/2+.025, y+PITCH/2-.025; t = .11; trough(X0, X1, a, b, .55, RIM-.09, t, LEVEL, COAT, WHITE, 'c9c9c1'); tint(.72, STEELP); block(X0-.02, X1+.02, a, b, T, .55, STAINLESS); tint(1.05, STEELP); [block(*q, RIM-.09, RIM, STAINLESS) for q in ((X0-.03, X1+.03, a-.012, a+.125), (X0-.03, X1+.03, b-.125, b+.012), (X0-.03, X0+.10, a+.125, b-.125), (X1-.10, X1+.03, a+.125, b-.125))]
        faces(COAT, [(X1+.012, a+.16, .95), (X1+.012, b-.16, .95), (X1+.012, b-.16, 1.55), (X1+.012, a+.16, 1.55)], [(0, 1, 2, 3)], False, [lin('1c2326', v) for v in (.7, .7, 1.7, 1.4)]); tint(.85, STEELP); far() or [block(X1, X1+.03, *q, STAINLESS) for q in ((a+.13, b-.13, .91, .95), (a+.13, b-.13, 1.55, 1.59))]
        contacts(a+.085, b-.085); k != OPEN and plates(y, RIM+.13-H, 1. if k < 4 else .85, seed=k, cut=LEVEL-.02, only=k in (0, 4, 5))
        if k in (0, 4, 5):
            tint(.6, STEELP); [block(x-w, x+w, a+.2, b-.2, RIM-.001, RIM+.205, ZINC) for x, w in ((X0+.07, .04), (HX, .02), (X1-.07, .04))]
            for j, q in enumerate((X0+.04, X0+1.36)): steel_cover(q, q+1.30, a+.17, b-.17, RIM+.205, RIM+.33, .10, 1., 'x', .28+.1*(k % 3), k+j) if (k+j) % 2 else white_cover(q, q+1.30, a+.17, b-.17, RIM+.205)
def white_cover(x0, x1, y0, y1, z): soft(x0, x1, y0, y1, .10, [(z, 0), (z+.085, 0), (z+.145, .07)], COAT, WHITE, 1., None, .05); x = (x0+x1)/2; y = (y0+y1)/2; tint(.45, DARKP); far() or bar(PAINT, (x-.28, y, z+.19), (x+.28, y, z+.19), .028); near() and [bar(PAINT, (x+s*.28, y, z+.13), (x+s*.28, y, z+.19), .028) for s in (-1, 1)]
def stacks3():
    """Gas cells as filter-press stacks: thin plates between two heavy end plates, drawn together by long rods. A separator drum lies over each side, on saddles, with a thin pipe back."""
    x0, x1 = 4.80, 6.84; n = 22 if near() else 10 if not far() else 1
    for i, y in enumerate(STACK):
        a, b = y-1.36, y+1.36; tint(.62, DARKP); block(4.95, 6.70, a+.05, b-.05, T, .60, PAINT); [soft(x0, x1, q, q+.20, .10, [(.50, 0), (3.34, 0)], COAT, 'a9a6a1', v, None, .05, seed=7) for q, v in ((a, 1.05), (b-.20, .9))]
        w = 2.32/n
        for k in range(n): q = a+.20+w*k; hue = (WHITE, 'a9aaa5')[k % 2] if n > 1 else 'd0cfc9'; tint((.98, .9)[k % 2], hue); block(4.90+.03*(k % 2), 6.72-.03*(k % 2), q+w*.10*(n > 1), q+w*.90, .62, 3.20-.05*(k % 2), COAT)
        for x in (4.86, 6.77):
            for z in ((.95, 1.65, 2.4, 3.1) if near() else (.95, 3.1)): tint(.62, STEELP); bar(ZINC, (x, a-.05, z), (x, b+.05, z), .06); near() and [box(ZINC, (x, q, z), (.12, .05, .12)) for q in (a-.02, b+.02)]
        cell_strap(7.2, a+.10, .17); cell_strap(7.6, b-(.34 if i == 0 else .10), .17); tint(1., PORC[G]); far() or [box(COAT, (6.765, q, BZ-.32), (.09, .19, .15)) for q in (a+.10, b-(.34 if i == 0 else .10))]      # low enough to pass under the contact bars; the first one also beside the foot of one
        for x, z in ((5.3, 4.05), (6.4, 4.55)):
            for q in (-.62, .62): pipe([(x, y+q, 3.12), (x, y+q, z-.24)], .085, STEELP, ends=False); joints([((x, y+q, 3.38), UP)], .085, STEELP)
            for q in (a+.10, b-.10): tint(.95, STEELP); slab_(ZINC, [(x-.25, z-.34), (x+.25, z-.34), (x+.25, z-.20), (x+.17, z-.245), (x, z-.295), (x-.17, z-.245), (x-.25, z-.20)], q-.05, q+.05); [bar(ZINC, (x+o*.27, q, 3.32), (x+o*.20, q, z-.33), .07) for o in (-1, 1)]; far() or bar(ZINC, (x-.30, q, 3.35), (x+.30, q, 3.35), .10, .05)
    for x, z in ((5.3, 4.05), (6.4, 4.55)):
        r, L = .30, 8.2; h = [(.16*(1-math.sin(t*math.pi/10)), r*math.cos(t*math.pi/10)) for t in range(4, -1, -1)]; c = r*math.cos(.4*math.pi)
        with spot((x, 3.3, z), 'Y'): bright(h+[(L-d, q) for d, q in h[::-1]], None, 1., 32); cover(h[0][0], c, '8a8a88', None, 0, -1); cover(L-h[0][0], c, '8a8a88'); tint(.6, STEELP); far() or [ribbon(r, q, .035, .05, ZINC, None, 32) for q in (.18, 2.6, 5.5, 8.02)]
        vent(x, 9.4 if x > 6 else 5.2, z+r-.02)
        if near(): gauge((x+(.29 if x > 6 else -.29), 4.6, z), 'X' if x > 6 else '-X', .09)
    [(pipe([(x, 3.40, z-.08), (x, 2.90, z-.08), (x, 2.90, 2.95), (x, 3.06, 2.95)], .045, STEELP, bend=.09, ends=False), joints([((x, 3.0, 2.95), (0, 1, 0))], .045, STEELP)) for x, z in ((5.3, 4.05), (6.4, 4.55))]
    run([(5.3, 11.45, 4.05), (5.3, 13.9, 4.05), (3.62, 13.9, 4.05)], .20, STEELP, (False, True), .42); run([(6.4, 11.45, 4.55), (6.4, 12.97, 4.55), (2.0, 12.97, 4.55), (2.0, 13.9, 4.55), (1.62, 13.9, 4.55)], .18, STEELP, (False, False), .30, every=99)
    joints([((5.3, 11.72, 4.05), (0, 1, 0)), ((6.4, 11.72, 4.55), (0, 1, 0))], .19, STEELP); prop(6.4, 12.45, T, 4.39, .11); prop(4.4, 12.97, T, 4.39, .11)
def vent(x, y, z, k=.7, xo=4.03, top=12.3):
    """The safety valve of a gas main under the glass roof: it blows off westwards below the crane's rail and up outside the hall's wall. The two stand 4 m apart."""
    with placed(Matrix.Translation(V((x, y, z))) @ Matrix.Scale(k, 4)): nozzle((0, 0, 0), .11, None, .16); tint(.75, IRONP); rev(PAINT, [(.22, .10), (.26, .15), (.48, .15), (.52, .10), (.80, .085), (.84, .05), (.92, .05), (.92, 0)], 16)
    h = z+.38*k; pipe([(x-.08, y, h), (xo, y, h), (xo, y, top)], .055, STEELP, bend=.16, ends=False); joints([((x-.22, y, h), (1, 0, 0))], .055, STEELP); frame(.7); far() or [bar(METAL, (xo, y, q), (4.27, y, q), .045) for q in (7.6, 10.3)]
    with here(xo, y, top): tint(.6, STEELP); far() or rev(ZINC, [(.05, .11), (.12, .02), (.12, 0)], 12); far() or bar(ZINC, (.05, 0, -.05), (.05, 0, .09), .025)
def current3():
    """Mast with three cables, one long rectifier house with its coolers and fins, the cased switches."""
    x0, x1, y0, y1 = .34, 3.42, .4, 7.02; banded(x0, x1, y0, y1, .40, 3.70, 4.35, .50, WHITE, (1.45, 2.10), COAT, 9); roof_fans(x0+.56, x1-.56, y0+.6, 3.62, 4.34, 1, 2, None, .62, .10)
    tint(1., PORC[G]); block(3.40, 3.50, 2.0, 2.85, BZ-.12, BZ+.42, COAT); near() and (tint(.5, STEELP), [box(ZINC, (3.505, y, z), (.03, .05, .05)) for y in (2.05, 2.8) for z in (BZ-.07, BZ+.37)])
    k = 18 if near() else 10 if not far() else 1; tint(.62, STEELP); block(.24, .36, 3.3, 6.4, 2.38, 2.46, ZINC); block(.24, .36, 3.3, 6.4, 3.46, 3.54, ZINC)
    for i in range(k): tint((.95, .75)[i % 2], STEELP); w = 3.0/k; block(.22, .36, 3.35+w*i+w*.2, 3.35+w*i+w*.7, 2.46, 3.46, ZINC)
    soft(1.0, 2.76, 5.35, 6.42, .10, [(4.33, 0), (4.47, 0), (4.52, .05)], STAINLESS, INOX, 1.1, None, .04); ends = [(1.25, 5.88), (1.88, 5.88), (2.51, 5.88)]; [porcelain((*q, 4.50), .86, .13, 6) for q in ends]; soft(1.0, 2.76, 4.05, 5.05, .14, [(4.33, 0), (4.72, 0), (4.86, .12)], STAINLESS, INOX, 1., None, .06); steel_lid(1.06, 2.70, 5.41, 6.36, 4.523, .07); steel_lid(1.14, 2.62, 4.19, 4.91, 4.863, .08, 1., 'x', .5)
    steps(3.62, 1.3, T, 5.4, 'E', .24, at=(.6, 2.9, 3.5)); junction((x1, 4.4, 1.35), (1, 0, 0), 1, 1.0); junction((x1, 3.6, 1.35), (1, 0, 0), 0, 1.0)
    mast((.38, 7.26), 7.15, 6.35, (1.0, 1.8, 2.6), [(*q, 5.36) for q in ends])
    x0, x1, y0, y1 = 4.70, 6.85, .66, 1.68; banded(x0, x1, y0, y1, .20, 1.72, 2.05, .20, WHITE, (.95, 1.35), COAT, 4, .02, .045)
    for x, y in ((5.25, 2.25), (6.15, 2.6)): bridge_bar(x, 1.18, y, 2.03, BZ+.28, 2.86)
def turned(at, w, levels, m, hue, v=1., skin=None, **k):
    with here(*at): return octo(w, levels, m, hue, v, skin, **k)
def feed3():
    """Brine tank, the filter house with the pump inside, the pipe over the aisle."""
    c = (1.9, 9.); w = 1.42; sk = (1.9, 1.5, .5, .04); turned(c, w+.03, [(T, 0), (.75, 0)], STAINLESS, INOX, 1.05, None, c=.10); turned(c, w, [(.75, 0), (3.15, 0)], COAT, WHITE, 1., sk, c=.12); glass_ring(c, w-.02, 3.15, 3.75); turned(c, w, [(3.75, 0), (4.35, 0), (4.92, .50)], COAT, WHITE, 1., sk, c=.12, skip=('foot',)); turned(c, .55, [(4.90, 0), (5.02, 0), (5.06, .04)], STAINLESS, INOX, 1.1, None, c=.06)
    far() or [seam_ring(c, w, z) for z in (3.15, 3.75)]; relief((1.60, 9.42, 4.90), 2.2); u = V((1, -1, 0)).normalized(); s = V((1, 1, 0)).normalized()*.24; p = V((*c, 0))+u*(w+.20); ladder(p-s, p+s, T, 6.0, YELLOW, COAT, None); far() or (frame(.7), [bar(METAL, p+s*q+UP*z, p+s*q-u*d+UP*z, .05) for z, d in ((.6, .20), (2.0, .20), (4.1, .20), (4.95, .66)) for q in (-1, 1)])
    port_at('W', 9., .15, PIPE, inner=.55); joints([((.40, 9., LOW), (1, 0, 0))], .15, PIPE); run([(1.9, 10.40, LOW), (1.9, 10.80, LOW)], .12, PIPE, (False, False)); joints([((1.9, 10.57, LOW), (0, 1, 0))], .12, PIPE)
    stile(3.50, 3.86, 9.06); x0, x1, y0, y1 = .35, 2.55, 10.74, 12.40; banded(x0, x1, y0, y1, .26, 2.35, 2.75, .26, WHITE, (1.25, 1.80), COAT, 5)
    for x in (.98, 1.42): turned((x, 11.12), .19, [(2.73, 0), (2.86, 0), (2.90, .04)], STAINLESS, INOX, 1.1, None, c=.03) if not far() else None
    motor_up((1.0, 11.75), 2.73, .20, .60, STEELP); run([(1.9, FY, 2.70), (1.9, FY, 3.30), (4.9, FY, 3.30), (4.9, FY, 1.2), (7.25, FY, 1.2), (7.25, Y0+.55, 1.2)], .105, PIPE, (False, True), .28); joints([((1.9, FY, 2.84), UP), ((3.3, FY, 3.3), (1, 0, 0)), ((4.9, FY, 2.1), UP), ((6.1, FY, 1.2), (1, 0, 0))], .105, PIPE); valve((4.15, FY, 3.30), UP, .13, .30); prop(3.62, FY, T, 3.21, .09); small_relief((.62, 11.1, 2.72), math.pi, .5)
def glass_ring(c, w, z0, z1):
    with here(*c): line = octo(w, [(z0, 0), (z1, 0)], COAT, '1c2326', .9, None, c=.12)[0]; far() or frame_posts(line, z0, z1, 1.2)
def seam_ring(c, w, z):
    with here(*c): tint(.95, STEELP); [bar(STAINLESS, corner8(w+.005, i, z), corner8(w+.005, i+1, z), .05) for i in range(8)]
def corner8(q, i, z): return polar(q/math.cos(math.pi/8), math.pi/4*(i-.5), z)
def cooler3():
    c = (5.9, 15.3); w = 1.12; turned(c, w+.02, [(T, 0), (.60, 0)], STAINLESS, INOX, 1., None, c=.08); turned(c, w, [(.60, 0), (1.85, 0), (2.18, .34)], COAT, WHITE, 1., None, c=.10); small_relief((6.15, 14.85, 2.16), -1.2, .5); con.table(4.82, 6.90, (14.42, 16.40), 3.35, .14)
    con.louvred(4.60, 7.04, 14.20, 16.64, 3.35, 4.40, []); roof_fans(4.66, 6.98, 14.26, 16.58, 4.40, 2, 2, None, .74, .03); steps(7.24, 16.2, T, 5.5, 'E', .22, at=(3.55, 4.2)); far() or (frame(.7), [bar(METAL, (6.90, 16.40, z), (7.24, 16.40, z), .05) for z in (1.0, 2.2)])
def plug(p, out, r):
    """A manhole from further away."""
    with spot(p, out): tint(.8, STEELP); rev(ZINC, [(-.1, r), (.46, r), (.54, r*.7), (.55, 0)], 16)
def washers3():
    """A washer and, behind it, a drying column filled with beads for each gas. Two decks and one ladder serve all four."""
    top, r = 12.0, .68; X_, Y_ = (1., 3.), (13.9, 15.6)
    for x in X_:
        c = (x, 13.9); d = (x, 15.6); n = 6 if near() else 3; h = upright(c, r, top, STEELP, .5, .22, n, (2.4, 9.3), (9.45, 10.1), int(x), 40, .10, WHITE); k = upright(d, r, top, WHITE, .5, .22, n, (2.4, 9.3), None, int(x)+4, 40, .10)
        run([(x, 13.9, h-.03), (x, 13.9, 13.0), (x, 15.6, 13.0), (x, 15.6, k-.03)], .19, STEELP, (False, False), .42); joints([((x, 13.9, h+.10), UP), ((x, 15.6, k+.10), UP)], .19, STEELP)
        run([(x, 16.20, .84), (x, 16.90, .84), (x, 17.27, PORT), (x, 17.50, PORT)], .18, STEELP, (False, False), .22); port_at('N', x, .18, STEELP, PORT, .52); tint(.6, STEELP); far() or towers.collar((x, 16.32, .84), (0, 1, 0), .18, STEELP, 1.5, .10); a = math.radians(-100 if x < 2 else -132); hatch(at_c(c, r-.02, a, 1.75), polar(1, a), .26)
        [(hatch if near() else plug)(at_c(d, r-.02, math.radians(q), z), polar(1, math.radians(q)), .22) for q, z in ((65 if x < 2 else 115, 1.9), (90, 8.0))]; small_relief(tuple(at_c(c, .42, 2.3, on_dome(r, top, r*.5, .42)-.02)), 2.3, .7); small_relief(tuple(at_c(d, .42, 2.3, on_dome(r, top, r*.5, .42)-.02)), 2.3, .7)
        [con.arm((x, 13.9+r-.03, z), (x, 15.6-r+.03, z), .09) for z in (3.4, 8.9)]
    pipe([(3.64, 13.9, 1.3), (4.24, 13.9, 1.3), (4.24, 13.9, .44), (4.24, 14.3, .44), (4.24, 14.3, .95), (4.24, 15.05, .95), (4.82, 15.05, .95)], .06, STEELP, bend=.13, ends=False); pipe([(1.64, 13.9, 1.3), (2.0, 13.9, 1.3), (2.0, 13.9, .44), (2.0, 14.75, .44), (4.46, 14.75, .44), (4.46, 14.75, 1.20), (4.46, 15.45, 1.20), (4.82, 15.45, 1.20)], .06, STEELP, bend=.13, ends=False)
    joints([((3.76, 13.9, 1.3), (1, 0, 0)), ((1.76, 13.9, 1.3), (1, 0, 0))], .06, STEELP); y0, y1, a, b = 12.89, 16.40, .27, 3.75
    for z in (6.6, 11.2):
        holed(.22, 3.80, 12.84, 16.45, z, [(x, y, r+.07) for x in X_ for y in Y_], '7e7c79'); con.rails(side_landing(z)+[(a, y0, z), (a, y1, z), (b, y1, z), (b, y0, z), (2.72, y0, z)])
    frame(.8); [(bar(METAL, (x, y, T), (x, y, 11.0), .11), far() or box(METAL, (x, y, T+.03), (.26, .26, .06))) for x in (.30, 3.72) for y in (13.40, 16.36)]
    ladder((2.71, 12.70, 0), (3.19, 12.70, 0), T, 5.0, YELLOW, COAT, None); ladder((2.71, 12.70, 0), (3.19, 12.70, 0), 5.0, 12.3, YELLOW, COAT, (0, -1, 0))
    if not far():
        frame(.7); [bar(METAL, (2.95+q, 12.70, z), (2.95+q, 12.90, z), .05) for q in (-.24, .24) for z in (6.52, 11.12)]
        for z in (2.3, 3.7, 5.2, 8.0, 9.6): [bar(METAL, (2.95+q, 12.70, z), (2.95+q, 13.9-math.sqrt(r*r-(q-.05)**2)+.03, z), .05) for q in (-.24, .24)]
    pipe([(2.36, FY, 3.37), (2.36, FY, 10.88), (2.0, FY, 10.88), (2.0, 13.9, 10.88)], .055, STEELP, bend=.14, ends=False); pipe([(1.62, 13.9, 10.88), (2.38, 13.9, 10.88)], .055, STEELP, ends=False); [con.arm((2.36, 12.88, h), (2.36, FY, h), .06) for h in (6.5,)]
    if near(): lamp(3.6, 16.25, 11.2, 1.95); lamp(.5, 16.25, 11.2, 1.95)
def lift_doors():
    """Sheet joints, a door at the foot and a hatch higher up on the two sides of the bucket lift that one sees."""
    if near(): tint(.95, 'd8d6d0'); [block(*q, COAT) for q in ((7.30, 7.70, 16.675, 16.70, .35, 1.05), (7.34, 7.66, 16.675, 16.70, 3.9, 4.3), (7.175, 7.20, 16.80, 17.20, 3.9, 4.3))]; tint(.4, DARKP); [box(PAINT, p, (.05, .03, .10)) for p in ((7.64, 16.665, .7), (7.61, 16.665, 4.1))]
def hot3():
    """The hot cell: closed and lined, three electrodes in its roof, fed by a closed screw and a bucket lift; the metal leaves by a covered channel, the gas by a box on the north wall."""
    x0, x1, y0, y1 = HOT; banded(x0, x1, y0, y1, .32, 3.55, ROOF, .42, WHITE, (2.72, 3.10), COAT, 21); tint(1., DARKP); L = lambda a, b, o, m, h, v: soft(x0-o, x1+o, y0-o, y1+o, .32, [(a, 0), (b, 0)], m, h, v, None, .10)
    L(.75, 1.30, .015, COAT, '4a4c4c', .9)
    for y in (14.82, 15.44, 16.06):
        with here(9.25, y): tint(.75, STEELP); rev(ZINC, [(ROOF-.03, .32), (ROOF+.09, .32), (ROOF+.09, .25), (ROOF+.34, .25), (ROOF+.38, .21), (ROOF+.38, .15)], 28); near() and bolts(ROOF+.10, .285, 10, .04); tint(1., PORC[G]); far() or rev(COAT, [(ROOF+.30, .24), (ROOF+.42, .235), (ROOF+.42, .15)], 20); tint(.62, '4a4a4b'); rev(COAT, [(ROOF+.30, .15), (5.28, .15), (5.33, .11), (5.33, 0)], 22)
        for q in ((9.06, 9.44, y-.18, y-.135), (9.06, 9.44, y+.135, y+.18), (9.06, 9.115, y-.135, y+.135), (9.385, 9.44, y-.135, y+.135)): cu(*q, 4.80, 5.04, 1.05)
        cu(9.44, 10.04, y-.05, y+.05, 4.86, 4.92, 1.1); near() and (tint(.5, STEELP), [box(ZINC, (9.25+q, y-.19, 4.92), (.05, .04, .05)) for q in (-.12, .12)])
    # screw, bucket lift, hopper
    z = 1.3; port_at('W', 17., .24, STEELP, z, .6); pipe([(.5, 17., z), (7.22, 17., z)], .24, STEELP, ends=False); joints([((x, 17., z), (1, 0, 0)) for x in (2.45, 4.9)], .24, STEELP); [prop(x, 17., T, z-.22, .11) for x in (1.95, 5.4)]; tint(.8, STEELP); far() or [block(x, x+.5, 16.84, 17.16, z+.20, z+.30, ZINC) for x in (1.3, 3.4, 5.9)]
    soft(7.2, 7.8, 16.7, 17.3, .07, [(T, 0), (5.72, 0), (5.87, .08)], COAT, 'c4c2bc', 1., None, .03); lift_doors(); tint(.6, STEELP); far() or [block(7.17, 7.83, 16.67, 17.33, h, h+.07, ZINC) for h in (1.75, 3.4, 5.05)]; motor_on((7.2, 17., 5.58), (-1, 0, 0), .13, .34, STEELP); frame(.75); block(7.80, 8.06, 16.86, 17.14, z-.15, z+.15, METAL); block(7.86, 8.04, 16.92, 17.08, T, z-.15, METAL); motor_up((7.94, 17.), z+.15, .10, .34, STEELP);      # the screw's own gearbox and motor stand behind the lift's foot
    con.arm((7.8, 17.0, 3.0), (x0+.04, 17.0, 3.0), .10)
    pipe([(7.72, 16.80, 5.67), (8.68, 16.80, 4.71)], .13, STEELP, ends=False); joints([((8.02, 16.80, 5.37), (1, 0, -1))], .13, STEELP); tint(.8, STEELP); block(8.60, 9.34, 16.44, 17.0, ROOF-.02, ROOF+.12, ZINC); soft(8.64, 9.30, 16.48, 16.96, .08, [(ROOF+.12, .06), (4.55, 0), (5.02, 0), (5.10, .06)], STAINLESS, INOX, 1.1, None, .03)
    steps(7.97, 16.2, T, 5.3, 'W', .20, at=(.9, 2.2, 3.3)); far() or (frame(.7), [bar(METAL, (7.97, 16.2+q, ROOF+.03), (8.62, 16.2+q, ROOF+.03), .05) for q in (-.24, .24)])
    # peephole, louvres, waste gas, nitrogen
    with spot((x1-.02, 15., 2.02), 'X'): tint(.7, STEELP); rev(ZINC, [(0, .30), (.10, .30), (.12, .26), (.12, .17), (.05, .15)], 28); near() and bolts(.115, .235, 10, .04); tint(1.); rev(MELT, [(.055, .16), (.056, 0)], 20); far() or rev(PANE, [(.09, .17), (.091, 0)], 20)
    tint(.35, DARKP); block(x1-.01, x1+.01, 15.78, 17.05, 1.45, 2.55, PAINT); k = 9 if near() else 5 if not far() else 2
    for i in range(k): tint(.9, STEELP); block(x1, x1+.085, 15.80+1.23*(i+.2)/k, 15.80+1.23*(i+.75)/k, 1.48, 2.52, ZINC)
    soft(8.52, 9.48, y1-.06, y1+.14, .08, [(2.72, 0), (3.68, 0)], STAINLESS, INOX, 1., None, .04); port_at('N', 9., .29, STEELP, 3.2, .45); small_relief((10.35, 16.55, ROOF-.02), .4, .7); small_relief((10.55, 14.75, ROOF-.02), -.6, .7); soft(10.25, 10.85, 15.3, 16.1, .08, [(ROOF-.02, 0), (ROOF+.22, 0), (ROOF+.27, .05)], STAINLESS, INOX, 1.1, None, .03)
    port_at('S', 11., .08, STEELP, PORT, .25); run([(11., .26, PORT), (11.84, .26, PORT), (11.84, .60, PORT), (11.84, .60, .30), (11.84, 14.18, .30), (11.84, 14.18, 1.75), (x1-.04, 14.18, 1.75)], .08, STEELP, (False, False), .13, every=99); joints([((11.84, y, .30), (0, 1, 0)) for y in (4.6, 9.2)]+[((x1+.12, 14.18, 1.75), (1, 0, 0))], .08, STEELP); [prop(11.84, y, T, .23, .08) for y in (1.4, 3.6, 5.8, 8.0, 10.2, 12.2)]; tint(1., STEELP); far() and [bar(ZINC, u, v, .13) for u, v in (((11.84, .26, PORT), (11.84, .26, .30)), ((11.84, .26, .30), (11.84, 14.18, .30)), ((11.84, 14.18, .30), (11.84, 14.18, 1.75)), ((11.84, 14.18, 1.75), (x1, 14.18, 1.75)))]
    channel3(x1-.04)
def channel3(x):
    """A covered channel, lined with brick, for the liquid metal; its open end stands exactly on the edge."""
    y0, y1 = 14.52, 15.48; zc = PORTM; tint(.55); block(x, 11.99, y0+.14, y1-.14, T, zc-.32, CON); tint(.8, STEELP); block(x, 11.985, y0, y1, zc-.32, zc-.25, ZINC); [block(x, 11.985, *q, zc-.25, zc+.24, ZINC) for q in ((y0, y0+.07), (y1-.07, y1))]; tint(.62, 'a08f7e'); [block(x, 11.99, *q, zc-.25, zc+.20, CON) for q in ((y0+.07, y0+.25), (y1-.25, y1-.07))]; block(x, 11.99, y0+.25, y1-.25, zc-.25, zc-.12, CON)
    tint(1.); block(x, 11.98, y0+.25, y1-.25, zc-.12, zc-.03, MELT); tint(.5, '4a2418'); [block(x, 11.975, *q, zc-.03, zc-.018, PAINT) for q in ((y0+.25, y0+.30), (y1-.30, y1-.25))]; tint(1., STEELP); soft(x, 11.86, y0-.05, y1+.05, .05, [(zc+.24, 0), (zc+.36, 0), (zc+.40, .05)], STAINLESS, INOX, 1., None, .03); far() or (tint(.5, STEELP), [box(IRON, (x+.28, y, zc+.42), (.20, .05, .05)) for y in (14.8, 15.2)])
PORTM = .80
def cases3():
    """The washer in the south, open under the crane, its rolled cover in a drum in front; the plate rack in the north, shut by two sliding halves."""
    a, b = .88, 2.57; x0, x1 = 7.86, 10.64; L = lambda p, q, lv, m, hue, o=0., skip=(): soft(x0-o, x1+o, p-o, q+o, .12, lv, m, hue, 1., None, .05, skip)
    for p, q in ((a, b), (11.36, 12.80)):
        n_ = ('top', 'foot'); L(p, q, [(T, 0), (.60, 0)], STAINLESS, INOX, .012, n_); lo = L(p, q, [(.60, 0), (.95, 0)], COAT, WHITE, 0., n_); L(p, q, [(.95, 0), (1.55, 0)], COAT, '1c2326', -.015, n_); hi = L(p, q, [(1.55, 0), (RIM-.06, 0)], COAT, WHITE, 0., n_); seam(lo[1]); seam(hi[0])
        w = .125; tint(1.05, STEELP); [block(*r_, RIM-.06, RIM+.06, STAINLESS) for r_ in ((x0-.02, x1+.02, p-.02, p+w), (x0-.02, x1+.02, q-w, q+.02), (x0-.02, x0+w-.06, p+w, q-w), (x1-w+.06, x1+.02, p+w, q-w))]
    basin(x0, x1, a, b, RIM-.05, .065, POOL, 'c9c9c1', 1.); comb(ZINC, STEELP); rinse_water((a+.14, b-.14), RIM-.11, x0, STEELP)
    for s in (-1, 1): tint(.8, STEELP); bar(ZINC, (x0+.05, RINSE+s*.62, RIM+.02), (x1-.05, RINSE+s*.62, RIM+.02), .055, .12); tint(1., RUBBER); bar(COAT, (x0+.12, RINSE+s*.62, RIM+.09), (x1-.12, RINSE+s*.62, RIM+.09), .055, .02)
    with spot((x0+.06, a-.20, RIM-.02), 'X'):       # the rolled cover
        w = x1-x0-.12; bright([(.02, .15), (w-.02, .15)], None, 1., 28); tint(.55, DARKP); [rev(PAINT, [(z, .15), (z, .185), (z+.03, .185), (z+.03, .15)], 24) for z in (0, w-.03)]; cover(w, .185, '3a3f41'); cover(0, .185, '3a3f41', None, 0, -1); far() or cyl((0, 0, w), 'Z', .065, .035, '7f8482', ZINC, 14)
        if near(): tint(.55, DARKP); [bar(PAINT, polar(.150, q, .05), polar(.150, q, w-.05), .018, .034) for q in (math.tau*i/7 for i in range(7))]
    frame(.7); far() or [bar(METAL, (x, a+.02, RIM-.30), (x, a-.20, RIM-.16), .05) for x in (x0+.09, x1-.09)]; motor_on((x0+.06, a-.20, RIM-.02), (-1, 0, 0), .09, .22, STEELP)
    p, q = 11.36, 12.80; white_cover(x0+.08, x0+1.38, p+.09, q-.09, RIM+.06); steel_cover(x0+1.40, x0+2.70, p+.09, q-.09, RIM+.06, RIM+.20, .10, 1., 'x', .34, 4)
def walk3(z=1.05):
    """The raised walk along the cells, and at its end a stile over the pipe to the east edge."""
    tint(1., '7e7c79'); m = METAL; block(10.68, 11.34, 2.6, 12.62, z-.05, z, PAINT); block(10.68, 11.34, 12.62, 13.70, 1.27, 1.32, PAINT); near() and (tint(.6, '636260'), [block(10.70, 11.32, y-.012, y+.012, z+.27*(y > 12.6), z+.27*(y > 12.6)+.005, PAINT) for y in (2.72+.24*i for i in range(46))]); frame(.75); [bar(m, (x, 2.6, z-.12), (x, 12.62, z-.12), .06, .14) for x in (10.72, 11.31)]; [bar(m, (x, 12.62, 1.20), (x, 13.70, 1.20), .06, .14) for x in (10.72, 11.31)]
    for y in (2.72, 5.2, 7.8, 9.9, 12.56, 13.62): h = z-.12 if y < 13 else 1.20; [(bar(m, (x, y, T), (x, y, h), .07), far() or box(m, (x, y, T+.02), (.10, .16, .04))) for x in (10.72, 11.31)]
    treads(10.70, 11.33, 1.85, 2.6, z, 3, FRAME, METAL); con.rails([(11.31, 2.62, z), (11.31, 12.60, z)]); con.rails([(11.31, 12.64, 1.32), (11.31, 13.67, 1.32), (10.72, 13.67, 1.32)]); far() or con.rails([(10.72, 12.64, 1.32), (10.72, 13.16, 1.32)])
    w = .055 if not far() else .085; tint(1., '94928e'); [bar(COAT, (11.31, 1.90, T+.05+h), (11.31, 2.62, z+h), w) for h in ((1.1, .6) if not far() else (1.1,))]; bar(COAT, (11.31, 1.90, T+.05), (11.31, 1.90, T+1.15), w)
    tint(.75, FRAME); [bar(m, (10.70, y, 1.20), (10.02, y, T+.05), .05, .14) for y in (13.22, 13.66)]; tint(.95, '7e7c79'); [block(10.70-.225*(i+1), 10.70-.225*i-.02, 13.25, 13.63, 1.32-.293*(i+1)-.04, 1.32-.293*(i+1), PAINT) for i in range(3)]
# The hall. Its ribs are drawn between an outer and an inner outline; the crane keeps 5 to 6 cm to them.
OUT_ = [(4.20, T), (4.20, 11.0), (4.65, 11.45), (6.75, 11.45), (11.72, 7.5), (11.72, T)]; IN_ = [(4.45, T), (4.45, 10.85), (4.75, 11.12), (6.60, 11.12), (11.42, 7.3), (11.42, T)]
def under(x): return 10.85+(x-4.45)*.9 if x < 4.75 else 11.12 if x < 6.6 else 11.12-(x-6.6)*3.82/4.82
def slope(q, o=0.): return 11.6+(6.75-11.6)*q+o*.61, 7.5+(11.24-7.5)*q+o*.79
def pane(q, m, v=1.): tint(v); faces(m, q, [tuple(range(len(q))), tuple(range(len(q)))[::-1]])
def hall3():
    """Five pale ribs, a closed strip of roof with coolers over the gas cells, a closed upper wall in the west; glass over the plate cells and in both gables. Below the crane's rails the hall is open."""
    fr = lambda a, b, w=.05: (tint(.85, DARKP), bar(PAINT, a, b, w if not far() else .075)); w = .13; ys = POSTS[:5]
    for y in ys:
        n = len(OUT_); q = [(x, y+s*w, z) for s in (-1, 1) for x, z in OUT_+IN_]; m = 2*n; c = [lin(WHITE, .80 if z < 1 else 1.) for _, _, z in q]
        faces(COAT, q, [f for i in range(n-1) for f in ((i, n+i, n+i+1, i+1), (m+i, m+i+1, m+n+i+1, m+n+i), (i, i+1, m+i+1, m+i), (n+i, m+n+i, m+n+i+1, n+i+1))], False, c); tint(.7, STEELP); far() or [block(a, b, y-.18, y+.18, T, T+.05, ZINC) for a, b in ((4.14, 4.51), (11.36, 11.78))]
        near() and (tint(.5, STEELP), [box(ZINC, (x, y+s*.155, T+.07), (.05, .04, .05)) for x in (4.24, 4.41, 11.48, 11.66) for s in (-1, 1)])
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        a, b = y0+w, y1-w; tint(1., WHITE); block(4.62, 6.70, a, b, 11.20, 11.37, COAT); [block(4.26, 4.41, *q, COAT) for q in ((a, b, 7.30, 8.35), (a, b, 9.55, 10.90), (a, a+.35, 8.35, 9.55), (b-.35, b, 8.35, 9.55))]; g.hexa(COAT, [(4.26, a, 10.90), (4.41, a, 10.90), (4.41, b, 10.90), (4.26, b, 10.90), (4.62, a, 11.37), (4.70, a, 11.22), (4.70, b, 11.22), (4.62, b, 11.37)])
        # a real opening with a slim frame, through which one sees the crane
        c, d = a+.35, b-.35; pane([(4.33, c, 8.35), (4.33, d, 8.35), (4.33, d, 9.55), (4.33, c, 9.55)], HALL); tint(.62, DARKP); far() or [block(4.245, 4.40, *q, PAINT) for q in ((c, d, 8.35, 8.40), (c, d, 9.50, 9.55), (c, c+.05, 8.40, 9.50), (d-.05, d, 8.40, 9.50), *([((c+d)/2-.025, (c+d)/2+.025, 8.40, 9.50)] if near() else []))]; tint(1., STEELP); block(6.62, 6.82, a, b, 11.12, 11.42, STAINLESS)
        k = 3; Y_ = [a+(b-a)*j/k for j in range(k+1)]; e = random.Random(i+2)
        for u, v in zip(Y_, Y_[1:]):
            for q0, q1, m in ((0., .33, HALL), (.33, .66, HALL), (.66, 1., SKY)): (xa, za), (xb, zb) = slope(q0), slope(q1); pane([(xa, u, za), (xa, v, za), (xb, v, zb), (xb, u, zb)], m, e.uniform(.88, 1.06))
            pane([(11.6, u, 6.70), (11.6, v, 6.70), (11.6, v, 7.5), (11.6, u, 7.5)], HALL, e.uniform(.88, 1.06))
        for j, q in enumerate(Y_): q += .025*(j == 0)-.025*(j == k); (xa, za), (xb, zb) = slope(0, .02), slope(1, .02); fr((xa, q, za), (xb, q, zb)); fr((11.61, q, 6.70), (11.61, q, 7.5))
        for q in (0., .33, .66): x, z = slope(q, .02); fr((x, a, z), (x, b, z), .05 if q else .08)
        fr((11.61, a, 6.70), (11.61, b, 6.70))
    for y, z0, zm in ((ys[0], 7., 9.), (ys[-1], 8.5, 9.6)):
        end = lambda z: 11.42 if z <= 7.3 else 6.6+(11.12-z)*4.82/3.82; X = [x for x in (4.45, 4.75, 5.68, 6.6, 7.57, 8.54, 9.5, 10.46) if under(x) > z0+.05]+[end(z0)]
        for lo, hi, m in ((z0, zm, HALL), (zm, 99., SKY)):
            Z = sorted({*(x for x in X if x < end(lo)), min(end(lo), X[-1]), *([end(hi)] if hi < 99 else [])})
            for u, v in zip(Z, Z[1:]):
                p = [(u, y, lo), (v, y, lo), (v, y, min(hi, under(v)))]+([(u, y, min(hi, under(u)))]); p = [q for j, q in enumerate(p) if not j or (V(q)-V(p[j-1])).length > .01]; len(p) > 2 and pane(p, HALL if y > 9 and u > 5.5 else m, .95+.03*(round(u*7) % 3))      # clear glass where the raised rack stands behind it
        fr((4.45, y, z0), (X[-1], y, z0), .09); fr((4.45, y, zm), (end(zm), y, zm)); [fr((x, y, z0), (x, y, under(x))) for x in X[1:-1]]
    for y in (5.65, 8.95): soft(4.78, 6.42, y-.98, y+.98, .20, [(11.35, 0), (11.74, 0), (11.88, .12)], STAINLESS, INOX, 1.1, None, .08); steel_lid(4.92, 6.28, y-.84, y+.84, 11.883, .12, 1., 'y', .5); roof_fans(4.93, 6.27, y-.83, y+.83, 11.87, 1, 2, None, .60, .06)
    y = 7.74; ladder((4.06, y-.24, 0), (4.06, y+.24, 0), T, 5.4, YELLOW, COAT, None); ladder((4.06, y-.24, 0), (4.06, y+.24, 0), 5.4, 12.4, YELLOW, COAT, (-1, 0, 0))
    if not far(): frame(.7); [(bar(METAL, (4.09, y-.27, z), (4.09, y+.27, z), .05), bar(METAL, (4.09, y-.27, z), (4.30, 7.42, z), .05)) for z in (1.2, 3.0, 4.8)]; [bar(METAL, (4.06, y+q, z), (x, y+q, z), .05) for q in (-.24, .24) for z, x in ((6.5, 4.52), (7.8, 4.28), (9.2, 4.28), (10.6, 4.28), (11.33, 4.66))]
def runway3():
    """The crane's two beams on brackets of the ribs; in the north they run on in the open over the hot cell."""
    z = RAIL_; tint(.7, '30373a'); block(11.115, 11.152, .7, 17.4, z-.36, z-.24, PAINT)      # the slim conductor rail from which the bridge takes its current
    for x, a, b, px in ((4.62, 4.53, 4.71, 4.62), (11.24, 11.15, 11.415, 11.29)):
        tint(1., WHITE); block(a, b, .5, 17.8, z-.45, z-.12, COAT); tint(.62, STEELP); block(x-.035, x+.035, .5, 17.8, z-.12, z, ZINC); far() or [block(min(a, 4.46) if x < 5 else a+.03, b if x < 5 else 11.43, y-.11, y+.11, z-.62, z-.45, COAT) for _ in (tint(.9, WHITE),) for y in POSTS[:5]]
        block(px-.12, px+.12, 17.50, 17.74, T, z-.45, COAT) if tint(.95, WHITE) is None else None; tint(.7, STEELP); far() or block(px-.18, px+.12, 17.47, 17.78, T, T+.05, ZINC); tint(.6, DARKP); [block(x-.09, x+.09, *q, z-.12, z+.26, PAINT) for q in ((.55, .64), (17.69, 17.78))]
def bridge3():
    """The travelling bridge with its trolley and the fixed outer tubes of the two masts. No cab, no driver."""
    L0, L1 = 4.62-HX, 11.24-HX
    for x in (L0, L1): tint(.75, DARKP); block(x-.12, x+.12, -.78, .78, .10, .36, PAINT); tint(.6, STEELP); far() or [cyl((x-.05, s*.55, .115), 'X', .115, .10, STEELP, ZINC) for s in (-1, 1)]; far() or [block(x-.07, x+.07, *sorted((s*.78, s*.83)), .14, .30, PAINT) for s in (-1, 1)]
    for x, s in ((L0, 1), (L1, -1)): motor_on((x+s*.12, .55, .22), (s, 0, 0), .08, .20, STEELP)      # each end drives one of its wheels
    tint(.7, DARKP); block(L1-.17, L1-.14, -.06, .06, -.36, .24, PAINT); far() or block(L1-.17, L1-.10, -.06, .06, .12, .24, PAINT)
    pr = [(4.50, .28), (11.35, .28), (11.35, .36), (10.55, .90), (4.85, .90), (4.50, .62)]; tint(1., WHITE); [slab_(COAT, [(x-HX, z) for x, z in pr], s*.45-.11, s*.45+.11) for s in (-1, 1)]; tint(.7, '30373a'); far() or [block(-4.2, 1.1, *sorted((s*.555, s*.572)), .46, .72, COAT) for s in (-1, 1)]; tint(.6, STEELP); [bar(ZINC, (-4.3, s*.45, .925), (1.2, s*.45, .925), .05) for s in (-1, 1)]
    soft(-.62, .62, -.66, .66, .16, [(.95, 0), (1.32, 0), (1.52, .15)], COAT, WHITE, 1., None, .06); soft(-.635, .635, -.675, .675, .16, [(1.06, 0), (1.20, 0)], COAT, '1c2326', .9, None, .06); soft(-.36, .36, -.40, .40, .08, [(1.50, 0), (1.60, 0), (1.63, .04)], STAINLESS, INOX, 1.1, None, .03)
    tint(.8, STEELP); [block(q-.085, q+.085, -.085, .085, -.60, .97, STAINLESS) for q in (-.32, .32)]; tint(.6, DARKP); far() or [block(q-.105, q+.105, -.105, .105, -.62, -.54, PAINT) for q in (-.32, .32)]; far() or bar(PAINT, (-.24, 0, .10), (.24, 0, .10), .07, .10)
def mast3():
    """The middle lengths of the two telescopes: they rise half as fast as the rack. Origin: the middle of the plates at their foot."""
    tint(1.05, STEELP); [block(q-.062, q+.062, -.062, .062, 5.50-HANG, 8.0-HANG, STAINLESS) for q in (-.32, .32)]; tint(.6, DARKP); far() or [block(q-.078, q+.078, -.078, .078, 5.48-HANG, 5.54-HANG, PAINT) for q in (-.32, .32)]
def gripper(z):
    """The gripper's head with the inner tubes of the telescopes."""
    tint(.75, DARKP); block(-.78, .78, -.25, .25, z, z+.12, PAINT); tint(.8, STEELP); [block(q-.042, q+.042, -.042, .042, z+.12, 7.85-HANG, STAINLESS) for q in (-.32, .32)]; tint(1., YELLOW); far() or [block(q-.10, q+.10, -.262, .262, z+.02, z+.10, COAT) for q in (-.62, .62)]
def g3(): return [ground3, mainbars, plate_cells3, stacks3, current3, feed3, cooler3, washers3, hot3, cases3, walk3, hall3, runway3, lines3]
def lines3(): feedline((STACK, 6.74)); out(STEELP)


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
def ground1(): ground([((9.2, 5.), 3.2, .9), ((9.2, 9.5), 3., .9), ((9.2, 1.6), 2., .9), ((7.4, 13.), 2.4, .8), ((5.8, 6.), 2.5, .6), ((2., 11.), 2.2, .7), ((2., 2.6), 2.4, .8), ((2, 15.), 2.6, .7), ((9.6, 15.6), 2.4, .5), ((8.4, 1.), 1.5, 1.), ((5.4, 14.2), 1.4, .9), ((2.2, 12.8), 1.3, .9), ((11.2, 2.2), 1.1, .8)])
def slats(x0, x1, y0, y1, z0, z1, wide, v, seed, t=.07):
    """Upright boards round a box; each has its own shade and stands a little prouder or lower than the next."""
    e = random.Random(seed); k = 1. if near() else 2. if not far() else 5.
    for a, b, c, along in ((x0, x1, y0, 'x'), (x0, x1, y1-t, 'x'), (y0+t, y1-t, x0, 'y'), (y0+t, y1-t, x1-t, 'y')):
        n = max(2, round((b-a)/(wide*k)))
        for i in range(n): p, q = a+(b-a)*(i+.02)/n, a+(b-a)*(i+.98)/n; o = e.uniform(-.008, .008); h = z1+e.uniform(-.02, .012); con.plank(*((p, q, c+o, c+t+o) if along == 'x' else (c+o, c+t+o, p, q)), z0, h, 'z', v*e.uniform(.78, 1.2), e)
def iron_band(x0, x1, y0, y1, z, h=.08, o=.03):
    """A flat iron strap round a box, bolted at the corners."""
    old(.58); [block(*q, z-h/2, z+h/2, RUST) for q in ((x0-o, x1+o, y0-o, y0+.01), (x0-o, x1+o, y1-.01, y1+o), (x0-o, x0+.01, y0, y1), (x1-.01, x1+o, y0, y1))]; near() and [box(RUST, (x, y, z), (.05, .05, .05)) for x in (x0+.12, HX, x1-.12) for y in (y0-o, y1+o)]+[box(RUST, (x1+o, y, z), (.05, .05, .05)) for y in (y0+.15, (y0+y1)/2, y1-.15)]
def old_lid(x0, x1, y0, y1, z, nx, ny, hues, seed):
    """A flat lid of old plates, chipped and stained along their edges."""
    e = random.Random(seed); k = 4 if near() else 2 if not far() else 1
    for i in range(nx):
        for j in range(ny):
            base = lin(e.choice(hues), e.uniform(.78, 1.06)); u, w = e.random(), e.random(); stain_ = e.uniform(.2, .55); a, b, c, d = x0+(x1-x0)*i/nx, x0+(x1-x0)*(i+1)/nx, y0+(y1-y0)*j/ny, y0+(y1-y0)*(j+1)/ny; P_, K_, U_ = [], [], []
            for q in range(k+1):
                for p in range(k+1): s, t = p/k, q/k; P_.append((a+(b-a)*s, c+(d-c)*t, z)); K_.append(blend(base, con.STAIN, 0. if far() else stain_*(1. if p in (0, k) or q in (0, k) else .22)*e.uniform(.3, 1.))); U_.append((u+(b-a)*s*.42, 1-w+(d-c)*t*.42))
            faces(PAINT, P_, [(q*(k+1)+p, q*(k+1)+p+1, (q+1)*(k+1)+p+1, (q+1)*(k+1)+p) for q in range(k) for p in range(k)], False, K_, U_)
def plate_cells1():
    """A tarred vat, bathtub iron, a brick trough lined with tiles, another tarred vat. The second stands open under the hoist."""
    for k, y in enumerate(CY):
        a, b = y-1., y+1.; z1 = RIM-.09; t = .12
        if k in (0, 3): brickwork_(X0+.15, X1-.15, a+.15, b-.15, T, .50, 60+k); slats(X0, X1, a, b, .50, z1, .19, .40, 70+k); [iron_band(X0, X1, a, b, z) for z in (.74, 1.40)]; inner = '3b3834'; rim(X0-.03, X1+.03, a-.02, b+.02, z1, RIM, .15, COAT, '453f3a')
        elif k == 1:
            [con.beam((x, a+.05, .27), (x, b-.05, .27), .22, .24, .8) for x in (8.3, 9.25, 10.2)]
            for i, (o, u, n) in enumerate((((X0, a, .39), (X1-X0, 0, 0), 2), ((X1, a, .39), (0, b-a, 0), 2), ((X1, b, .39), (X0-X1, 0, 0), 2), ((X0, b, .39), (0, a-b, 0), 2))): plated1(o, u, (0, 0, z1-.39), n, 1, (con.FADE[7], con.FADE[7], con.FADE[0]), 41+i)
            inner = 'c4c0b2'; rim(X0-.05, X1+.05, a-.05, b+.05, z1, RIM, .17, COAT, 'bdb8a9'); far() or plated1((X1+.02, y-.5, .70), (0, .85, 0), (0, 0, .62), 1, 1, (con.FADE[1],), 9)
        else: brickwork_(X0, X1, a, b, T, z1, 63, 'T'); inner = 'a9b0aa'; rim(X0-.02, X1+.02, a-.02, b+.02, z1, RIM, .20, COAT, '8f948d'); t = .18; near() and (tint(.45, '55524c'), [block(x-.008, x+.008, q-.10, q+.10, RIM, RIM+.003, PAINT) for x in (X0+.3*i for i in range(1, 9)) for q in (a+.08, b-.08)])
        basin(X0, X1, a, b, z1+.02, t, LEVEL, inner); contacts(a+.12, b-.12); k != OPEN and plates(y, RIM+.13-H, .85 if k == 3 else 1., seed=k, cut=LEVEL-.02)
def brickwork_(x0, x1, y0, y1, z0, z1, seed, holes=''): liquid.brickwork(x0, x1, y0, y1, z0, z1, seed, (), .5, holes)
def gas_cells1():
    """Three closed tanks of different origin under bolted lids; inside hangs a curtain of cloth between the two gases."""
    x0, x1 = 4.80, 6.83
    for k, y in enumerate(TANKS):
        a, b = y-1.39, y+1.39; brickwork_(x0+.08, x1-.08, a+.12, b-.12, T, .48, 80+k); hues = ((con.FADE[1], con.FADE[5]), ('4b4a47', '5a5751'), (con.FADE[2], con.FADE[6]))[k]
        for i, (o, u, n) in enumerate((((x0, a, .48), (x1-x0, 0, 0), 2), ((x1, a, .48), (0, b-a, 0), 3), ((x1, b, .48), (x0-x1, 0, 0), 2), ((x0, b, .48), (0, a-b, 0), 3))): plated1(o, u, (0, 0, 1.50), n, 1, hues, 90+4*k+i)
        old(.55); block(x0-.07, x1+.07, a-.035, b+.035, 1.97, 2.055, RUST); old_lid(x0-.04, x1+.04, a-.01, b+.01, 2.10, 2, 2, ((con.FADE[5], con.FADE[7]), (con.FADE[3], con.FADE[5]), (con.FADE[7], con.FADE[5]))[k], 30+k); old(.6); block(x0-.045, x1+.045, a-.012, b+.012, 2.05, 2.098, RUST)
        for q in ((.10, .98, 1.80, 2.68) if not far() else (.98, 1.80)): old(.52); block(x0-.07, x1+.07, a+q-.045, a+q+.045, 2.10, 2.135, RUST); near() and [box(RUST, (x, a+q, 2.155), (.06, .06, .05)) for x in (x0+.02, 5.0+.12, 5.82, 6.55, x1-.02)]
        if near(): old(.62); [box(RUST, (x, a+q, 2.12), (.055, .055, .05)) for x in (x0-.005, x1+.005) for q in (.32, .54, 1.2, 1.4, 1.6, 2.24, 2.46)]; [(bar(RUST, (5.62, q-.12, 2.18), (5.62, q+.12, 2.18), .035), [bar(RUST, (5.62, q+s*.12, 2.10), (5.62, q+s*.12, 2.18), .035) for s in (-1, 1)]) for q in (y-.95, y+.95)]
        cell_strap(7.2, y-.60); cell_strap(7.6, y+.70); far() or [(tint(1., PORC[G]), box(COAT, (6.62, q, 2.11), (.16, .20, .03))) for q in (y-.60, y+.70)]
    h = con.FADE[5]; headers(3.7, .17, h, TANKS, 2.12, 3.92)
    for x, z, r in ((5.3, 3.7, .17), (6.4, 4.2, .155)):
        with spot((x, 3.97, z), '-Y'): old(.55); rev(RUST, [(-.10, r*1.6), (.04, r*1.6), (.05, r*1.5)], 20); cover(.05, r*1.5, '6d5445'); bolts(.06, r*1.25, 8, .045)
        old_valve((x, 5.3, z+r+.08), 0. if x > 6 else math.pi, .5)
def pots1():
    """Two old boilers for each gas: in the first it bubbles through water, in the second it leaves its drops."""
    for x, h1, h2, s in ((3., 0, 2, 3), (1., 7, 1, 8)):
        for y, h, z in ((13.9, h1, 0), (15.95, h2, 1)):
            r = .72; H_ = con.FADE[h]; runs = con.runs_(r, (1.6, 2.72, 2.72), s+z, 22)
            with here(x, y): liquid.round_bricks(.82, .80, T, .56, s+z, ()); liquid.round_bricks(.80, .70, .56, .60, s+z, ()); con.band(.81, .47, .08, .03, None, 32); low = shell1(r, .56, 1.68, H_ if z else con.FADE[(h+3) % 8], 20+s+z, runs, .08, 5); high = shell1(r, 1.68, 2.80, H_, 30+s+z, runs, .08, 5); [con.band(r, q, .11, .045, None, 32) for q in (.66, 1.68, 2.74)]; drips1(r+.004, 2.68, 18, 40+s+z, high); drips1(r+.004, 1.62, 16, 50+s+z, low, .95); con.gores(r, 2.80, .30, .22, H_, s+z, 8); old(.55); rev(RUST, [(3.06, .24), (3.06, .33), (3.13, .33), (3.13, .33)], 20); cover(3.13, .33, '5f4a3e'); near() and bolts(3.14, .28, 8, .05)
        run([(x, 14.58, 2.3), (x, 15.27, 2.3)], .15, con.FADE[5]); run([(x, 16.63, 2.3), (x, 17.25, 2.3), (x, 17.25, PORT), (x, 17.4, PORT)], .17, con.FADE[5], (True, False), .26); port_at('N', x, .17, con.FADE[5], PORT, .62); joints([((x, 17.25, 1.35), UP)], .17, con.FADE[5]); old_valve((x+.36, 16.25, 3.10), math.pi/2 if x > 2 else 0., .45); old(.55); far() or bar(RUST, (x, 16.68, 1.35), (x, 17.12, 1.35), .06)
        gauge((x, 13.9-.72, 2.2), '-Y', .10); gully((x+.71, 15.95), .85, con.RUSTY)
    # Washing water from the feed line for the two pots in which the gas bubbles; each of them drains through its own bend full of water into the liquor tank.
    q = .04; h = con.RUSTY; pipe([(2.25, FY, LOW), (2.25, 12.75, LOW), (2., 12.75, LOW), (2., 13.5, LOW), (2., 13.5, 2.45)], q, h, bend=.10, ends=False); pipe([(1.585, 13.5, 2.45), (2.415, 13.5, 2.45)], q, h, ends=False); cock((2.25, 12.35, LOW), (0, 1, 0), q)
    pipe([(3.70, 13.9, 1.3), (4.28, 13.9, 1.3), (4.28, 13.9, .44), (4.28, 14.3, .44), (4.28, 14.3, .95), (4.28, 15.15, .95), (4.74, 15.15, .95)], .05, h, bend=.12, ends=False); pipe([(1.63, 14.2, 1.3), (2., 14.2, 1.3), (2., 14.2, .44), (2., 14.92, .44), (4.46, 14.92, .44), (4.46, 14.92, 1.20), (4.46, 15.45, 1.20), (4.74, 15.45, 1.20)], .05, h, bend=.12, ends=False)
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
    tint(.42, '33302e'); block(2.78, 3.24, 2.02, 2.84, 1.32, 1.76, PAINT); tint(1., PORC[G]); block(2.75, 3.27, 1.99, 2.87, 1.74, 1.79, COAT); [porcelain((3.08, y, 1.78), .07, .15, 1) for y in (2.25, 2.6)]      # the lid is porcelain: two poles, one box
    for y in (2.25, 2.6): [cu(3.02, 3.14, y+q-.019, y+q+.019, 1.79, BZ+.01, 1.) for q in ((-.075, 0, .075) if not far() else (0,))]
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
    # The switchboard: slate on timber, two double knife switches of copper, a meter.
    [con.beam((q, 1.47, T), (q, 1.47, 2.12), .14, None, .85, e) for q in (4.78, 6.72)]; far() or [con.beam((q, 1.52, 1.75), (q, 2.05, .25), .09, None, .8, e) for q in (4.78, 6.72)]; tint(1., '34373a'); block(4.70, 6.80, 1.34, 1.40, .72, 2.06, COAT); old(.55); [block(*q, RUST) for q in ((4.66, 6.84, 1.33, 1.41, 2.06, 2.11), (4.66, 6.84, 1.33, 1.41, .67, .72))]
    for q in (5.06, 5.32, 6.12, 6.38):
        for h in (1.02, 1.76): cu(q-.055, q+.055, 1.235, 1.34, h, h+.10, 1.)
        cu(q-.022, q+.022, 1.20, 1.25, 1.00, 1.90, 1., (), 'rod')
    tint(.45, '4a3a30'); [bar(PAINT, (a, 1.20, 1.93), (b, 1.20, 1.93), .05) for a, b in ((4.99, 5.39), (6.05, 6.45))]; gauge((5.72, 1.34, 1.42), '-Y', .13); near() and gauge((5.72, 1.34, 1.80), '-Y', .07)
    for q, y in ((5.19, 2.25), (6.25, 2.6)):
        for o in (-.10, .10): t = .045; zt = 2.80; cu(q+o-t, q+o+t, 1.44, 1.484, 1.70, zt, .95); cu(q+o-t, q+o+t, 1.44, y+.022, zt, zt+.044, 1.05); cu(q+o-t, q+o+t, y-.022, y+.022, BZ+.27, zt, .95)
        cu(q-.15, q+.15, 1.395, 1.445, 1.70, 1.82, .9)
    [drum1(*q) for q in ((3.80, 1.50, 5, 1), (7.32, .62, 7, 2), (7.32, 1.32, 6, 3))]
def cu_tail(a, b): tint(1.); cu(min(a.x, b.x)-.012, max(a.x, b.x)+.012, min(a.y, b.y)-.012, max(a.y, b.y)+.012, a.z-.01, a.z+.02)
def bore(p, d, r):
    """The iron ring where a pipe enters timber or old plate."""
    collar(p, V(d), r, SEAM, 1.75, .05)
def drum1(x, y, hue, seed): barrel(x, y, con.FADE[hue], T, h=.90, r=.29)
def feed1():
    """A wine vat for the brine on a foot of old brick, a pump in the line, the pipe over the aisle."""
    c = (1.9, 9.); r = 1.40; h = con.RUSTY
    with here(*c): liquid.round_bricks(1.50, 1.47, T, .72, 4, ()); liquid.round_bricks(1.47, 1.37, .72, .76, 4, ()); con.band(1.485, .60, .09, .03); 
    con.vat(c, r, .72, 3.0, 5); con.cone_lid(c, r+.12, 3.0, .34, 6); a = math.radians(-38); u = polar(1, a); s = V((-u.y, u.x, 0))*.25; p = V((*c, 0))+u*(r+.22); [con.beam(p+q*s+UP*T, p+q*s+UP*3.95, .075, .09, .95) for q in (-1, 1)]; far() or [con.beam(p-s+UP*z, p+s+UP*z, .05, None, 1.) for z in (T+.3*(i+1) for i in range(11))]; old(.55); far() or [bar(RUST, p+q*s+UP*z, p+q*s-u*.24+UP*z, .045) for q in (-1, 1) for z in (1.1, 2.7)]
    port_at('W', 9., .15, h, inner=.45); bore((.43, 9., LOW), (-1, 0, 0), .15); bore((1.9, 10.47, LOW), (0, 1, 0), .13); bore((3.37, 9., LOW), (1, 0, 0), .135); run([(1.9, 10.42, LOW), (1.9, 10.70, LOW)], .12, h, (False, False)); inline_pump((1.9, 11.02, LOW), (0, 1, 0), .8, '6d8068')
    run([(1.9, 11.34, LOW), (1.9, FY, LOW), (3.1, FY, LOW), (3.1, FY, 2.6), (4.9, FY, 2.6), (4.9, FY, 1.2), (7.25, FY, 1.2), (7.25, Y0+.55, 1.2)], .105, h, (False, True), .28); joints([((3.1, FY, 1.5), UP), ((4.0, FY, 2.6), (1, 0, 0)), ((6.1, FY, 1.2), (1, 0, 0))], .105, h); valve((2.5, FY, LOW), UP, .13, .28); con.beam((3.1, FY+.0, T), (3.1, FY, .50), .16); con.beam((4.5, FY, T), (4.5, FY, 2.48), .11)
    [drum1(*q) for q in ((.62, 10.95, 2, 5), (.62, 11.65, 0, 6))]
def tank1():
    """The liquor tank: two courses of boiler plate under a lid of boards."""
    c = (5.9, 15.3); r = 1.21; runs = con.runs_(r, (1.28, 2.3, 2.3), 9, 26)
    with here(*c): old(.5); rev(RUST, [(T, r+.05), (.24, r+.05), (.24, r)], 40); low = shell1(r, T, 1.28, con.FADE[3], 21, runs, .12, 6); high = shell1(r, 1.28, 2.36, con.FADE[0], 22, runs, .10, 6); [con.band(r, z, .11, .045) for z in (1.28, 2.29)]; drips1(r+.004, 1.22, 22, 61, low); drips1(r+.004, 2.23, 26, 62, high, .9)
    [gas.patch(c, r, *q) for q in ((-1.3, .45, .6, .6, con.FADE[1]), (-.2, 1.5, .55, .6, con.FADE[4]), (-2.2, 1.45, .6, .65, con.FADE[5]))]; con.cone_lid(c, r+.11, 2.36, .34, 7)
def yard1():
    """The copper yard under the hoist: raw plates in a timber stand, raw and finished sheets in stacks."""
    e = random.Random(8); [con.beam((7.95, y, .23), (11.3, y, .23), .18, .16, .7, e) for y in (13.6, 14.9, 16.2, 17.35)]; n = 17 if not far() else 6; [con.plank(7.85+3.5*(i+.03)/n, 7.85+3.5*(i+.97)/n, 13.45+e.uniform(-.04, .04), 17.5+e.uniform(-.05, .05), .31, .38, 'y', e.uniform(.72, 1.15), e) for i in range(n)]
    for y in (13.62, 15.38): [con.beam((x, y, .38), (x, y, RIM-.05), .15, None, .85, e) for x in (8.0, 10.5)]; con.beam((7.88, y, RIM+.025), (10.62, y, RIM+.025), .15, .15, .95, e)
    far() or [con.beam((x, 13.70, .55), (x, 15.30, 1.45), .09, None, .85, e) for x in (8.0, 10.5)]; plates(14.5, RIM+.13-H, 1., seed=20)
    for x, k, h, v in ((7.98, 9, .085, .78), (9.66, 17, .055, 1.)):
        k = k if near() else k//2 if not far() else 2; d = (9*.085 if h > .08 else 17*.055)/k
        for i in range(k): a, b = e.uniform(-.025, .025), e.uniform(-.03, .03); cu(x+a, x+1.36+a, 15.78+b, 17.12+b, .47+d*i, .47+d*(i+.72), v*e.uniform(.78, 1.), () if i in (0, k-1) else (0,), 'sheet')
    [con.beam((x, 15.72, .425), (x, 17.18, .425), .11, .09, .85, e) for x in (8.25, 9.05, 9.93, 10.75)]; [drum1(*q) for q in ()]; [barrel(11.02, y, con.FADE[k], .38, h=.88, r=.28) for y, k in ((14.0, 2), (14.75, 5))]
def rinse1():
    """The rinsing stand: two beams on posts take the ends of the rods, the plates hang in a deep zinc trough of old plates. It stands full of water and waits for the rack."""
    a, b = .82, 2.66; e = random.Random(4); [con.beam((x, a+.05, .26), (x, b-.05, .26), .20, .22, .8, e) for x in (8.25, 10.2)]; z0, z1 = .37, 1.53; x0, x1 = X0+.03, X1-.06; t = .03
    R_ = lambda d, z: [(x0+d, a+d, z), (x1-d, a+d, z), (x1-d, b-d, z), (x0+d, b-d, z)]; q = lin(ZINCY)
    for i in range(4): j = (i+1) % 4; plated1(R_(0, z0)[i], V(R_(0, z0)[j])-V(R_(0, z0)[i]), (0, 0, z1-z0), 2 if i % 2 == 0 else 1, 2, (con.FADE[5], con.FADE[3], con.FADE[5]), 20+i); faces(ZINC, [R_(t, z)[u] for z in (POOL-.02, z1) for u in (i, j)], [(1, 0, 2, 3)], False, [[c*.40 for c in q]]*2+[[c*.8 for c in q]]*2)
    tint(.85, ZINCY); [bar(ZINC, u, v, .05) for u, v in zip(R_(.0, z1), R_(.0, z1)[1:]+R_(.0, z1)[:1])]; far() or [bar(ZINC, (x, a-.012, z0), (x, a-.012, z1), .045, .025) for x in (8.5, 10.0)]; liquor(x0+t, x1-t, a+t, b-t, POOL, 1., ZINCY); comb(RUST, ZINCY)
    q = .045; h = con.RUSTY; pipe([(7.25, Y0+.60, 1.2), (7.25, 2.04, 1.2), (7.66, 2.04, 1.2), (7.66, 2.04, 1.78), (8.05, 2.04, 1.78), (8.05, 2.04, 1.62)], q, h, bend=.09, ends=False); cock((7.25, 3.05, 1.2), (0, 1, 0), q); pipe([(8.05, 1.02, 1.62), (8.05, 2.46, 1.62)], .035, h, ends=False); old(.6); near() and [bar(RUST, (8.05, 1.1+.18*i, 1.60), (8.10, 1.1+.18*i, 1.55), .025) for i in range(8)]
    pipe([(x0+.02, 1.94, .55), (7.5, 1.94, .55), (7.5, 1.94, DRAIN), (7.5, Y0+.60, DRAIN)], .055, h, bend=.11, ends=False); cock((7.72, 1.94, .55), (1, 0, 0), .055)
    for y in (.90, 2.58): [con.beam((x, y, T), (x, y, RIM-.05), .14, None, .85, e) for x in (X0-.10, X1+.02)]; con.beam((X0-.22, y, RIM+.025), (X1+.09, y, RIM+.025), .14, .15, .95, e)
    [con.beam((x, .97, RIM-.12), (x, 2.51, RIM-.12), .10, .12, .85, e) for x in (X0-.10, X1+.02)]
def walk1(z=.95):
    """The raised walk of planks along the cells, with a rail of poles and a stair."""
    e = random.Random(11); n = 46 if near() else 24 if not far() else 8; [con.plank(10.70+e.uniform(-.0, .02), 11.36+e.uniform(-.03, .02), 2.6+9.5*(i+.03)/n, 2.6+9.5*(i+.97)/n, z-.06, z+e.uniform(-.006, .006), 'x', e.uniform(.72, 1.22), e) for i in range(n)]; [con.beam((x, 2.62, z-.13), (x, 12.08, z-.13), .09, .14, .8, e) for x in (10.74, 11.30)]
    for y in (2.72, 5.2, 7.8, 9.9, 12.0): [con.beam((x, y, T), (x, y, z-.19), .10, None, .8, e) for x in (10.74, 11.30)]
    Y_ = [2.66+(12.04-2.66)*i/8 for i in range(9)] if not far() else (2.66, 7.35, 12.04); [con.beam((11.30, y, z), (11.30, y, z+1.10), .07, None, .85, e) for y in Y_]; [con.beam((11.30, p, z+h+e.uniform(-.02, .02)), (11.30, q, z+h+e.uniform(-.02, .02)), .07, None, .95, e) for p, q in zip(Y_, Y_[1:]) for h in ((1.08, .56) if not far() else (1.08,))]; [con.beam((10.74, 12.04, z+h), (11.30, 12.04, z+h), .07, None, .9, e) for h in (1.08, .56)]; con.beam((10.74, 12.04, z), (10.74, 12.04, z+1.10), .07, None, .85, e)
    [con.beam((x, 1.86, T+.06), (x, 2.60, z-.08), .06, .18, .8, e) for x in (10.73, 11.31)]; [con.plank(10.76, 11.28, 1.86+.24*i, 1.86+.24*(i+1)+.02, T+.2*(i+1)-.045, T+.2*(i+1), 'x', e.uniform(.8, 1.2), e) for i in range(3)]; con.beam((11.31, 1.90, T+.05), (11.31, 1.90, T+1.10), .07, None, .85, e); con.beam((11.31, 1.90, T+1.08), (11.31, 2.66, z+1.08), .07, None, .95, e)
def runway1():
    """Two rows of old timbers with a railway rail on top; the hoist's cable hangs in loops from a wire along the eastern one."""
    z = RAIL_; e = random.Random(3)
    for x in (XW, XE):
        for y in POSTS:
            con.beam((x, y, T), (x, y, z-.40), .25, None, .80, e); old(.52); block(x-.16, x+.16, y-.16, y+.16, T, .44, RUST); near() and [box(RUST, (x+s*.165, y, q), (.03, .07, .07)) for s in (-1, 1) for q in (.30,)]
            [con.beam((x, y+s*.10, z-1.32), (x, y+s*.86, z-.42), .12, .13, .85, e) for s in (-1, 1) if .5 < y+s*.86 < 17.8]; old(.55); far() or [box(RUST, (x, y, z-.52), (.27, .27, .09))]
        cuts = (.5, 5.65, 11.95, 17.8); [con.beam((x, p, z-.27), (x, q, z-.27), .25, .26, .92, e) for p, q in zip(cuts, cuts[1:])]; far() or [(old(.55), box(RUST, (x+s*.135, q, z-.27), (.025, .60, .14))) for q in cuts[1:3] for s in (-1, 1)]
        tint(.85, '7d756e'); bar(RUST, (x, .5, z-.125), (x, 17.8, z-.125), .11, .03); bar(RUST, (x, .5, z-.08), (x, 17.8, z-.08), .025, .07); tint(.95, '8f9294'); bar(ZINC, (x, .5, z-.022), (x, 17.8, z-.022), .06, .044); old(.5); [block(x-.09, x+.09, *q, z-.14, z+.28, RUST) for q in ((.52, .62), (17.68, 17.78))]
        near() and [(old(.5), box(RUST, (x+s*.075, .8+.85*i, z-.115), (.05, .06, .04))) for i in range(20) for s in (-1, 1)]
    festoon(XE-.27, z-.13, STEELP, RUST)
    y = 7.3; con.wood_ladder(4.10, y, T, z+.85, 'W', ()); far() or [(con.beam((4.17, y-.32, q), (4.17, y+.32, q), .07, .09, .85, e), old(.55), bar(RUST, (4.17, y, q), (4.34, y, q), .06)) for q in (1.1, 2.7, 4.1)]
def bridge1():
    """The bridge: two old rails on timbers and wagon wheels. On its trolley sits the winch with its teal motor; the green motor at the east end drives the wheels."""
    L0, L1 = XW-HX, XE-HX; e = random.Random(6)
    for x in (L0, L1): con.beam((x, -.98, .36), (x, .98, .36), .24, .24, .85, e); far() or [cyl((x-.055, s*.70, .19), 'X', .19, .11, '4a4340', RUST) for s in (-1, 1)]; old(.52); far() or [block(x-.14, x+.14, s*.70-.10, s*.70+.10, .30, .50, RUST) for s in (-1, 1)]
    for s in (-1, 1):
        q = s*.45; con.beam((L0-.22, q, .57), (L1+.20, q, .57), .17, .20, .9, e); tint(.85, '7d756e'); bar(RUST, (L0-.20, q, .685), (L1+.16, q, .685), .12, .03); bar(RUST, (L0-.20, q, .74), (L1+.16, q, .74), .03, .08); tint(.95, '8f9294'); bar(ZINC, (L0-.20, q, .80), (L1+.16, q, .80), .065, .045)
        if not far(): old(.55); [bar(RUST, (a, q, -.02), (a, q, .47), .06) for a in (-2.55, -1.55)]; pts = [(L0+.15, q, .52), (-2.55, q, -.02), (-1.55, q, -.02), (L1-.15, q, .52)]; [bar(RUST, u, v, .035) for u, v in zip(pts, pts[1:])]
    e = random.Random(9); [con.plank(x, x+.145, -.62, .62, .93, 1.0, 'y', e.uniform(.75, 1.15), e) for x in (-.62, -.46, .34, .50)]; [con.beam((-.62, s*.45, .88), (.66, s*.45, .88), .10, .09, .8, e) for s in (-1, 1)]; far() or [cyl((a, s*.45-.04, .885), 'Y', .062, .08, '4a4340', RUST) for a in (-.42, .42) for s in (-1, 1)]
    old(.55); [block(a-.03, a+.03, -.27, .27, 1.0, 1.52, RUST) for a in (-.50, .31)]; con.motor_on((.36, 0, 1.36), (1, 0, 0), .20, .44, '4b7876'); old(.55); far() or block(.40, .78, -.16, .16, 1.0, 1.15, RUST); con.plank(.66, .84, -.40, .40, .93, 1.0, 'y', .9, e)
    y = .78; old(.55); block(L1-.36, L1+.10, y-.16, y+.18, .48, .54, RUST); con.motor_on((L1-.02, y, .70), (-1, 0, 0), .145, .34, '6d8068'); old(.5); block(L1-.02, L1+.13, y-.14, y+.14, .30, .86, RUST)
    tint(.35, '33302e'); far() or (tube(PAINT, sag((L1-.27, -.10, .02), (.78, -.05, 1.30), .10, 8 if near() else 4), .022, 6), tube(PAINT, sag((L1-.27, -.10, .02), (L1-.32, y, .62), .12, 6 if near() else 3), .020, 6)); old(.5); far() or bar(RUST, (L1-.27, -.10, .0), (L1-.10, -.10, .30), .05)
def g1(): return [ground1, mainbars, plate_cells1, gas_cells1, pots1, current1, feed1, tank1, yard1, rinse1, walk1, runway1, lines1]
def lines1(): feedline((TANKS, 6.82)); out('6d8068')


# ------------------------------------------------------------------ materials, the plot, the file
def finishes_():
    """Copper and liquor have pictures of their own, which lie beside the models; the drops are clear; the hall's glass is clear and only dimly shiny, with paler sheets for the sky in it."""
    copper_and_liquor(g.ROOT/'assets/buildings/electrolyser_plant'); grey_timber(WOOD)
    for name, colour, glow_, alpha, rough in ((WET, (.62, .82, .80), (.09, .13, .13), .50, .10), (HALL, (.20, .31, .35), None, .10, .50), (SKY, (.74, .84, .90), None, .33, .45)):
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
