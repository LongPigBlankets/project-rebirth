"""Machine Tool G5 on its 16 x 10 m plot: a glazed cell that scans, saws and cuts by laser, laid out like grades 1 to 4. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/cutting_cell_builder.py -- --output assets/buildings/cutter

Everything passes along the back edge, from the west to the east (0.8 m). A ring scans each piece, saws and laser heads work inside the cell, and an arm
lifts what comes out on to a stack. The plate laser along the front and the machining centre are closed; covered tunnels take their work to the line.
Waste goes to a filter whose belt leaves in the middle of the east edge (0.8 m).
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_tool_kit import *
from mixer_builder import spread
from roof_kit import hall
import machine_tool_kit as K

LONG = 3.8; START = 2.6; BED = .74; SHEETS = '9aa3a8'; HEAD = 7.5
X0, X1, Y0, Y1 = 8.6, 14.0, .55, 2.85          # the plate laser
def pad(x, y, w, d, z1, z0=T, v=.80): tint(v); box(CON, (x, y, (z0+z1)/2), (w, d, z1-z0))
def bed(x0, x1): rollers((x0, LINE, BED+.06), (x1, LINE, BED+.06), 1.0, DARK, None, COAT, .33, ALLOY, .19, .06)


def cabin(x0, x1, y0, y1, h, hue=PEARL, roof='6f787d'):
    """The operator's cabin, glazed towards the line."""
    hall(x0, x1, y0, y1, h-.12, h+.10, hue, '4a5056', 'Y', 1, (('W', y0+.4, y0+1.25, T+.18, T+2.2),), (('N', x0+.25, x1-.25, 1.25, 2.25), ('E', y0+.3, y1-.3, 1.25, 2.25)), roof)
def stack(x0, x1, y0, y1, k, hue=None, t=.05, z0=T, gap=.012, m=None):
    """Boards, or sheets when a colour is given, on bearers."""
    e = random.Random(k); tint(.6); [box(WOOD, (x, (y0+y1)/2, z0+.06), (.12, y1-y0, .12)) for x in (x0+.35, x1-.35)]
    for j in range(k):
        z = z0+.12+t/2+j*(t+gap); n = max(1, round((y1-y0)/.28)) if not hue and not far() else 1; w = (y1-y0)/n
        for i in range(n): tint(e.uniform(.85, 1.03), hue or SAPWOOD); box(m or (ALLOY if hue else CON), ((x0+x1)/2+e.uniform(-.02, .02), y0+w*(i+.5), z), (x1-x0-.05, w-.015, t))


def rev_y(p, r):
    with placed(Matrix.Translation(V(p)) @ AXIS['Y']): rev(COAT, [(-.10, 0), (-.10, r), (.10, r), (.10, 0)], 24)




def log():
    """Drawn as the boards it will be: the blades run in the gaps."""
    n = 9; r = .40; z = BED+r; w = 2*r/n; tint(1.); e = random.Random(4)
    for i in range(n):
        u = -r+w*(i+.5); h = math.sqrt(max(.01, r*r-u*u)); tint(e.uniform(.9, 1.02), SAPWOOD); box(CON, (0, u, z), (LONG, w-.014, 2*h)); tint(.9, BARK); [box(CON, (0, u, z+q*(h+.006)), (LONG, w-.012, .018)) for q in (-1, 1)]
    for q in (-1, 1): tint(.9, BARK); box(CON, (0, q*(r+.004), z), (LONG, .014, .30))
def scan(): lit(TEAL, lambda m: [box(m, (0, q, BED+.50), (.035, .02, 1.0)) for q in (-.70, .70)]); lit(TEAL, lambda m: box(m, (0, 0, BED+1.03), (.035, 1.4, .02)))
def blades():
    """Four thin saws on one shaft over the log."""
    with placed(AXIS['Y']):
        tint(.85, STEEL); rev(ALLOY, [(-.66, 0), (-.66, .07), (.66, .07), (.66, 0)], 14)
        for z in (-.26, -.09, .09, .26): tint(.95, 'd9dcde'); rev(ALLOY, [(z-.006, 0), (z-.006, .74), (z+.006, .74), (z+.006, 0)], 48); near() and [box(ALLOY, (.75*math.cos(t), .75*math.sin(t), z), (.05, .04, .012), t) for t in (math.tau*i/28 for i in range(28))]
def arm():
    """An arm that lifts boards off the line with a row of suction cups."""
    tint(.97, ORANGE); rev(COAT, [(0, .34), (.42, .30), (.42, 0)], 30); bar(COAT, (0, -.10, .40), (0, .55, 1.75), .24, .30); bar(COAT, (0, .55, 1.75), (0, -1.75, 1.62), .20, .24); tint(.93, DARK)
    for p in ((0, .55, 1.75), (0, -.05, .45)):
        with spot(p, 'X'): rev(COAT, [(-.18, 0), (-.18, .19), (.18, .19), (.18, 0)], 22)
    with spot((0, -1.75, 1.60), 'X'): rev(COAT, [(-.14, 0), (-.14, .16), (.14, .16), (.14, 0)], 20)
def grip():
    tint(.85, STEEL); tube(ALLOY, [(0, 0, 1.6), (0, 0, 1.22)], .06, 10); box(ALLOY, (0, 0, 1.20), (1.7, .16, .07)); tint(.3); [rev_at(q, 0, [(1.08, .06), (1.17, .035), (1.17, 0)], BLACK, 10) for q in (-.7, -.25, .25, .7)]
def centre():
    """A computer-controlled machining centre: glazed in front and above, its mist goes to the filter."""
    x0, x1, y0, y1, h = 9.55, 11.15, 5.20, 7.30, 2.45; c, d = (x0+x1)/2, (y0+y1)/2; pad(c, d, x1-x0+.10, y1-y0+.10, T+.10); tint(.97, WHITE); box(COAT, (c, y0+.05, .60), (x1-x0, .10, .84)); box(COAT, (c, y1-.30, 1.30), (x1-x0, .60, 2.24)); tint(.93, DARK); box(COAT, (c, y0-.004, T+.14), (x1-x0, .10, .10))
    for x in (x0+.03, x1-.03): tint(.97, WHITE); box(COAT, (x, d, .60), (.06, y1-y0, .84)); tint(1.); box(GLASS, (x, d-.28, 1.70), (.03, y1-y0-.66, 1.34)); tint(.94, DARK); bar(COAT, (x, y0+.05, .2), (x, y0+.05, h), .09)
    tint(1.); box(GLASS, (c, y0+.05, 1.70), (x1-x0-.12, .03, 1.34)); tint(.94, DARK); [bar(COAT, (x0, y, h-.02), (x1, y, h-.02), .10) for y in (y0+.05, y1-.55)]; [bar(COAT, (x, y0, h-.02), (x, y1-.5, h-.02), .10) for x in (x0+.05, x1-.05)]
    tint(.94, DARK); box(COAT, (c, y1-.66, 1.55), (.62, .14, 1.4)); tint(.96, ORANGE); box(COAT, (c, y1-.98, 1.92), (.34, .56, .54)); tint(.6, DARK); box(COAT, (c, d-.25, .72), (x1-x0-.16, 1.3, .08))
    tint(.93, DARK); box(COAT, (x0+.26, y0-.08, 1.38), (.36, .06, .30)); lit(TEAL, lambda m: box(m, (x0+.26, y0-.115, 1.40), (.28, .008, .20))); duct([(10.75, 7.05, h-.05), (10.75, 7.05, 3.2), (10.75, 5.05, 3.2), (11.45, 5.05, 3.2)], .09); tunnel(c, y1-.05, 8.42)
def bit(): tint(.85, STEEL); rev(ALLOY, [(.18, .035), (.18, .08), (.44, .10), (.44, 0)], 18); tint(.95, 'd5d9db'); rev(ALLOY, [(0, 0), (0, .035), (.18, .035)], 12)
def table():
    """A tilting table with a part on it."""
    tint(.85, STEEL); rev(ALLOY, [(-.10, 0), (-.10, .34), (0, .34), (0, 0)], 30); tint(1., 'c3c9cc'); rev(ALLOY, [(0, .20), (.10, .20), (.10, .11), (.20, .11), (.20, 0)], 24); [box(ALLOY, (.21*math.cos(t), .21*math.sin(t), .05), (.07, .07, .10), t) for t in (math.tau*i/6 for i in range(6))]
def laser():
    """A plate cutter under a hood of glass."""
    x0, x1, y0, y1 = X0, X1, Y0, Y1; plasma_bed(); c = (x0+x1)/2; tint(.97, WHITE)
    for x in (x0-.06, x1+.06): box(COAT, (x, (y0+y1)/2, 1.12), (.12, y1-y0+.24, 1.95))
    for y in (y0-.06, y1+.06): tint(.97, WHITE); box(COAT, (c, y, .55), (x1-x0+.24, .12, .82)); tint(1.); box(GLASS, (c, y, 1.45), (x1-x0, .04, .98)); tint(.94, DARK); bar(COAT, (x0-.1, y, 2.02), (x1+.1, y, 2.02), .14); far() or [bar(COAT, (x0+(x1-x0)*i/4, y, .95), (x0+(x1-x0)*i/4, y, 2.0), .07) for i in (1, 2, 3)]
    lit(TEAL, lambda m: box(m, (c, y0-.125, .80), (3.2, .012, .05))); stack(14.5, 15.7, .5, 2.7, 6, SHEETS, .03, T, .008); tunnel(8.98, Y1+.10, CELL[2]+.02)
def plasma_bed():
    x0, x1, y0, y1 = X0, X1, Y0, Y1; tint(.9, DARK); box(COAT, ((x0+x1)/2, (y0+y1)/2, .46), (x1-x0-.02, y1-y0-.02, .60)); tint(.95, SHEETS); box(ALLOY, ((x0+x1)/2, (y0+y1)/2, .80), (x1-x0-.4, 1.9, .03)); tint(.18)
    for i in range(7 if not far() else 0):
        with here(x0+.75+i*.60, (y0+y1)/2-.55, .82): rev(BLACK, [(0, .20), (.004, .20), (.004, .225), (0, .225)], 22)
        with here(x0+.75+i*.60, (y0+y1)/2+.10, .82): rev(BLACK, [(0, .20), (.004, .20), (.004, .225), (0, .225)], 22)
def gantry(): y0, y1 = Y0+.06, Y1-.06; tint(.95, DARK); box(COAT, (0, (y0+y1)/2, 1.55), (.22, y1-y0, .20)); [box(COAT, (0, y, 1.30), (.34, .10, .64)) for y in (y0, y1)]
def torch(): tint(.97, ORANGE); box(COAT, (0, 0, 1.36), (.20, .24, .50)); tint(.8, STEEL); rev(ALLOY, [(.88, .02), (.96, .05), (1.14, .05)], 12)
def spark(): lit(TEAL, lambda m: rev(m, [(.82, .012), (.90, .012)], 6)); lit(MELT, lambda m: rev(m, [(.822, .05), (.835, 0)], 8))
def tunnel(x, y0, y1, w=.78):
    """A covered conveyor that runs north; what it carries cannot be seen."""
    a, b = x-w/2, x+w/2; tint(.92, DARK); block(a, b, y0, y1, .52, .74, COAT); tint(.97, WHITE); [block(q-.03, q+.03, y0, y1, .74, 1.30, COAT) for q in (a+.03, b-.03)]; block(a, b, y0, y1, 1.28, 1.36, COAT); tint(.92, DARK); [bar(COAT, (q, y, T), (q, y, .54), .09) for q in (a+.08, b-.08) for y in ((y0+.3, y1-.3) if y1-y0 > 1.6 else ((y0+y1)/2,))]
    if not far(): n = max(1, round((y1-y0)/1.1)); tint(.80, WHITE); [block(a-.012, b+.012, y0+(y1-y0)*i/n-.03, y0+(y1-y0)*i/n+.03, .74, 1.375, COAT) for i in range(1, n)]; lit(TEAL, lambda m: [block(q-.006, q+.006, y0+.15, y1-.15, 1.18, 1.21, m) for q in (a, b)])
    tint(.2); far() or [block(a+.06, b-.06, y-.004, y+.004, .76, 1.27, BLACK) for y in (y0, y1)]


CELL = (5.9, 9.3, 7.45, 9.93)
def machine():
    X = HEAD; x0, x1, y0, y1 = CELL; h = 3.25; bed(0., 16.)
    # Logs wait in front of the line and roll down to it.
    for x in (.8, 2.5, 4.2): tint(.90, DARK); bar(COAT, (x, 8.34, BED-.10), (x, 4.65, BED+.34), .16, .18); [bar(COAT, (x, y, T), (x, y, BED-.15+.11*(8.4-y)), .12) for y in (8.2, 6.5, 4.8)]; bar(COAT, (x, 4.65, BED+.3), (x, 4.65, 1.95), .14)
    for i in range(4): y = 7.90-.84*i; K.log((.65+.07*i, y, BED+.08+.119*(8.34-y)+.36), (.65+.07*i+LONG-.12*i, y, BED+.08+.119*(8.34-y)+.36), .37-.012*(i % 3), 60+i)
    # The ring that reads each log.
    for q in (-1, 1): tint(.97, WHITE); box(COAT, (4.95, LINE+q*.80, 1.05), (.90, .26, 1.8)); tint(.92, DARK); box(COAT, (4.95, LINE+q*.80, T+.08), (1.0, .34, .14))
    tint(.97, WHITE); box(COAT, (4.95, LINE, 2.10), (.90, 1.86, .34)); tint(.5, DARK); far() or box(COAT, (4.95, LINE, 1.925), (.7, 1.3, .02)); lit(TEAL, lambda m: box(m, (4.494, LINE, 2.10), (.012, 1.2, .05)))
    # The cell: a white base, glass above it, and tunnels where the log goes in and the boards come out.
    pad((x0+x1)/2, (y0+y1)/2, x1-x0+.1, y1-y0+.04, T+.10)
    for y in (y0, y1): tint(.97, WHITE); box(COAT, ((x0+x1)/2, y, .68), (x1-x0, .10, .90)); tint(1.); box(GLASS, ((x0+x1)/2, y, 1.85), (x1-x0-.1, .04, 1.45))
    for x in (x0, x1):
        tint(.97, WHITE); block(x-.06, x+.06, y0, LINE-.65, T+.1, 2.58, COAT); block(x-.06, x+.06, LINE+.65, y1, T+.1, 2.58, COAT); box(COAT, (x, LINE, 2.28), (.12, 1.32, .60)); tint(.35); far() or [box(BLACK, (x, LINE-.55+.22*i, 1.86), (.03, .20, .26)) for i in range(6)]
    for x in (x0, (x0+x1)/2, x1):
        for y in (y0, y1): tint(.94, DARK); bar(COAT, (x, y, T+.1), (x, y, h), .14)
    tint(.97, WHITE); [box(COAT, ((x0+x1)/2, y, h-.30), (x1-x0+.14, .13, .62)) for y in (y0, y1)]; [box(COAT, (x, (y0+y1)/2, h-.30), (.16, y1-y0, .62)) for x in (x0, x1)]; tint(.94, DARK); [bar(COAT, (x, y0, h-.02), (x, y1, h-.02), .10) for x in (x0+(x1-x0)*i/4 for i in (1, 2, 3))]   # open above, so that the saws can be seen
    for x in (x0-.25, x1+.35): tint(.95, WHITE); [box(COAT, (x, LINE+q*.72, 1.2), (.42, .08, 1.1)) for q in (-1, 1)]; box(COAT, (x, LINE, 1.79), (.42, 1.52, .08))
    tint(.94, DARK); [box(COAT, (X, LINE+q*.80, 1.75), (.40, .16, .60)) for q in (-1, 1)]; [bar(COAT, (X, LINE+q*.80, 2.0), (X, LINE+q*.80, h-.1), .13) for q in (-1, 1)]
    with lying((X, LINE-.88, 1.80), '-Y'): motor(.22, .45)
    for q in (-.35, .35): tint(.96, ORANGE); box(COAT, (X+1.15, LINE+q, 1.95), (.24, .24, .40)); tint(.8, STEEL); tube(ALLOY, [(X+1.15, LINE+q, 1.76), (X+1.15, LINE+q, 1.62)], .05, 10); tint(.94, DARK); bar(COAT, (X+1.15, LINE+q, 2.1), (X+1.15, LINE+q, h-.1), .09)
    # The filter, and its belt to the east edge.
    a, b, c, d = 11.45, 13.75, 4.22, 5.78; filter_house(a, b, c, d, 2.25, 4.6, WHITE, DARK, 1.12, .18); conveyor((a+.25, .80), (16., .80), OUT, .62, DARK, (a+.55, 14.3, 15.7)); spread(a+.8, 16., OUT, .80, .80, .46, 'd2a970', .10)
    duct([(8.0, y0+.10, 3.20), (8.0, y0+.10, 3.75), (8.0, 4.72, 3.75), (a+.02, 4.72, 3.75)], .17, .3); tint(.85, DARK); bar(COAT, (9.55, 4.72, T), (9.55, 4.72, 3.58), .12); duct([(b-.02, OUT, 4.05), (b+.42, OUT, 4.05), (b+.42, OUT, 5.55)], .15, .22)
    # The arm's plinth and its stack; coolers, cabinets and the cabin.
    pad(12.3, 7.25, .95, .95, T+.45); stack(13.2, 15.7, 6.70, 7.80, 9); cabin(.5, 3.4, .46, 2.30, 3.0, WHITE, '7d8a92'); lockers(4.0, 5.95, .35, 1.25, 2.0, 2, WHITE); laser(); centre()
    for x in (6.55, 7.55): pad(x, 1.3, .86, 1.5, T+.12); tint(.96, WHITE); box(COAT, (x, 1.3, .95), (.78, 1.4, 1.35)); tint(.9, DARK); rev_at(x, 1.3, [(1.625, .33), (1.72, .33), (1.72, .29), (1.64, .05), (1.64, 0)], COAT, 24)
def rev_at(x, y, rings, m=COAT, n=20):
    with here(x, y): rev(m, rings, n)
def fixed():
    slab(T, lambda x, y: .22*max(near_to((-.5, 4.), 3.)(x, y), near_to((5, 0), 2.2)(x, y)), 11)
    with placed(PLOT_AT): machine()


mid = (Y0+Y1)/2
PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutLog', None, at(START, LINE), log), ('CutScan', None, at(4.95, LINE), scan), ('CutBlade', None, at(HEAD, LINE, 1.80), blades), ('CutMill', None, at(10.35, 6.17, 1.26), bit), ('CutTable', None, at(10.35, 6.17, 1.05), table),
    ('CutArm', None, at(12.3, 7.25, T+.45) @ Matrix.Rotation(math.pi, 4, 'Z'), arm), ('CutGrip', 'CutArm', Matrix.Translation(V((0, -1.75, 0))), grip),
    ('CutGantry', None, at(X0+.62, 0.), gantry), ('CutTorch', 'CutGantry', Matrix.Translation(V((-.22, mid, 0))), torch), ('CutSpark', 'CutTorch', Matrix.Identity(4), spark)]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    advanced_materials(); export(PARTS, MARKS, (Path(q.output)/'machine_tool_g5.glb').resolve(), Pictures(), HALF, 7.9)
