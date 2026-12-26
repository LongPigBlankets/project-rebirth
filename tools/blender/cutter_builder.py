"""The Machine Tools of grades 3 to 5, each on 16 x 10 m like grades 1 and 2 (round_saw_builder.py). First drafts, 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/cutter_builder.py -- --grade 3 --output assets/buildings/cutter

All three pass logs straight through the middle, from the west edge to the east edge (0.8 m), and suck their waste into a filter whose belt ends at the
east edge (0.8 m), four metres further north. In front of the line stands a second machine for sheet and plate, and
behind it one that cuts metal parts: a milling machine, a surface grinder and a computer-controlled machining centre.
Grade 3 (Tech Level 3): a band runs between two wheels, one on each side of the log, and takes the top board; a guillotine cuts sheet.
Grade 4 (Tech Level 4): blades in a frame go up and down and open the whole log at once; a plasma torch cuts plate on a water table.
Grade 5 (Tech Level 5): a ring scans each log, saws and laser heads work in a glazed cell, and an arm stacks what comes out; a laser cuts plate under glass.
Blender's axes: X east, Y north, Z up, metres. Lengths count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixer_builder as M
from mixer_builder import *
from round_saw_builder import log, board, BARK, SAPWOOD

HALF = (8., 5.); PLOT_AT = Matrix.Translation(V((-8., -5., 0))); LINE = 5.; LONG = 3.8; START = 2.6; BED = .74
SHEETS = '9aa3a8'
def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def bed(x0, x1, y, w, z0, z1, hue=DARK, legs=(), step=.40):
    """Driven rollers between two channels."""
    z = lambda x: z0+(z1-z0)*(x-x0)/(x1-x0); tint(.92, hue); [bar(COAT, (x0, y+s*(w/2+.06), z0-.08), (x1, y+s*(w/2+.06), z1-.08), .10, .20) for s in (-1, 1)]; k = max(2, round((x1-x0)/(step if not far() else 1.4))); tint(.80, STEEL)
    for i in range(k): x = x0+(x1-x0)*(i+.5)/k; tube(ALLOY, [(x, y-w/2, z(x)-.06), (x, y+w/2, z(x)-.06)], .06, 10 if near() else 6)
    for x in legs: tint(.80, hue); [bar(COAT, (x, y+s*(w/2+.06), T), (x, y+s*(w/2+.06), z(x)-.17), .11) for s in (-1, 1)]; far() or bar(COAT, (x, y-w/2, T+.2), (x, y+w/2, T+.2), .07)
def deck(hue=DARK, n=4):
    """Logs wait north of the line and roll down to it."""
    for x in (.8, 2.5, 4.2): tint(.90, hue); bar(COAT, (x, 5.66, BED-.10), (x, 9.35, BED+.34), .16, .18); [bar(COAT, (x, y, T), (x, y, BED-.15+.11*(y-5.6)), .12) for y in (5.8, 7.5, 9.2)]; bar(COAT, (x, 9.35, BED+.3), (x, 9.35, 1.95), .14)
    for i in range(n): y = 6.10+.84*i; log((.65+.07*i, y, BED+.08+.119*(y-5.66)+.36), (.65+.07*i+LONG-.12*i, y, BED+.08+.119*(y-5.66)+.36), .37-.012*(i % 3), 60+i)
def waste(x0=11.4, hue=DARK, body='7c868b', high=4.7):
    """A filter house on legs; what it catches falls on a belt that leaves by the east edge."""
    x1, y0, y1 = x0+2.5, 8.08, 9.80; cx, cy = (x0+x1)/2, 9.; conveyor((x0+.15, .80), (16., .80), 9., .62, hue, (x0+.35, 13.95, 15.7)); spread(x0+.7, 16., 9., .80, .80, .46, 'd2a970', .10)
    for x in (x0+.10, x1-.10):
        for y in (y0+.10, y1-.10): tint(.85, hue); bar(COAT, (x, y, T), (x, y, 2.35), .15); tint(.75); box(CON, (x, y, T+.03), (.34, .34, .08))
    far() or [tint(.8, hue) or bar(COAT, (x0+.1, y, .3), (x1-.1, y, 2.2), .07) for y in (y1-.10,)]
    funnel(COAT, body, (cx-.24, cx+.24, cy-.24, cy+.24), 1.16, (x0, x1, y0, y1), 2.35, .92); tint(.95, body); box(COAT, (cx, (y0+y1)/2, (2.35+high)/2), (x1-x0, y1-y0, high-2.35)); tint(.80, body); box(COAT, (cx, (y0+y1)/2, high+.06), (x1-x0+.14, y1-y0+.12, .14))
    if not far():
        for i in range(5): x = x0+.12+(x1-x0-.24)*i/4; tint(.78, body); [bar(COAT, (x, y, 2.4), (x, y, high-.05), .06, .06) for y in (y0-.02, y1+.02)]
        for i in range(4): tint(.7, STEEL); tube(ALLOY, [(x0+.5+.5*i, y1-.3, high+.1), (x0+.5+.5*i, y1-.3, high+.28), (x0+.5+.5*i, y0+.3, high+.28), (x0+.5+.5*i, y0+.3, high+.1)], .04, 6)
    tint(1., SAFETY); far() or box(COAT, (x1+.012, 8.5, 2.75), (.01, .30, .30)); return (x0, 8.6, high-.55)
def filter_fan(x0, to):
    """Clean air leaves by a fan at the filter's east side."""
    with placed(Matrix.Translation(V((x0+2.98, 9., 3.0))) @ AXIS['Y']): tint(.92, SEA); rev(COAT, [(-.18, .10), (-.18, .42), (.18, .42), (.18, .10)], 28)
    tint(.85, DARK); box(COAT, (x0+2.95, 9., 2.52), (.9, .62, .10)); bar(COAT, (x0+2.5, 9., 1.95), (x0+3.25, 9., 2.45), .10); duct([(x0+3.28, 9., 3.0), (x0+3.28, 9., to)], .15, None, ALLOY, STEEL)
    with placed(Matrix.Translation(V((x0+2.98, 9.18, 3.0))) @ AXIS['Y']): motor(.17, .5)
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


class Cutter:
    top = 7.9
    def marks(s): return {'Port_stock_in': (-8, 0, .8), 'Port_product_out': (8, 0, .8), 'Port_waste_out': (8, 4, .8)}
    def fixed(s):
        slab(T, lambda x, y: .30*max(near_to((-1.6, 0), 3.)(x, y), near_to((5, 4), 2.2)(x, y)), 11)
        with placed(PLOT_AT): s.machine()


# ================================================================== grade 3
class G2(Cutter):
    """The band's lower run cuts at z 1.30, so a log on the bed loses its top board."""
    HEAD, CUT, R, WIDE = 6.4, 1.30, .80, 1.78
    def cut(s): return s.CUT-(BED+.38)
    def wheel(s):
        with placed(AXIS['X']):
            R = s.R; c = lin('8d9499', .95); tint(.75, STEEL); rev(ALLOY, [(-.055, R-.13), (-.055, R-.01), (.055, R-.01), (.055, R-.13)], 44); tint(.95, SEA); rev(COAT, [(-.045, 0), (-.045, .20), (.045, .20), (.045, 0)], 24)
            for i in range(6): t = math.tau*i/6; bar(COAT, (.17*math.cos(t), .17*math.sin(t), 0), ((R-.10)*math.cos(t), (R-.10)*math.sin(t), 0), .07, .11)
    def log(s):
        z = BED+.38; k = s.cut(); r = .38
        with placed(Matrix.Translation(V((0, 0, z))) @ Matrix.Rotation(math.pi/2, 4, 'X')): log((-LONG/2, 0, 0), (LONG/2, 0, 0), r, 5, k-.012)
    def slice_(s):
        w = 2*math.sqrt(.38**2-(s.cut()+.03)**2); board(LONG, w, .05); tint(.9, BARK); [box(CON, (0, q*(w/2+.008), 0), (LONG, .016, .05)) for q in (-1, 1)]
    def machine(s):
        X, W, R = s.HEAD, s.WIDE, s.R; Z = s.CUT+R; H = X-.42
        bed(0., X-.12, LINE, 1.0, BED, BED, DARK, (.25, 2.2, 4.2, 5.95)); bed(X+.22, 12.0, LINE, 1.0, BED, BED, DARK, (7.3, 9.6, 11.75)); bed(12.3, 15.98, LINE, 1.0, 1.265, .80, DARK, (12.5, 14.2, 15.8)); deck()
        # Two columns carry the wheels' shafts and a beam over the log.
        for q in (-1, 1):
            y = LINE+q*W; block(X-.55, y, 1.5, 1.05, T+.22); tint(.96, '5b6b72'); box(COAT, (H-.12, y, (T+.22+Z+.45)/2), (.46, .62, Z+.45-T-.22)); tint(.8, STEEL); tube(ALLOY, [(X-.05, y, Z), (H, y, Z)], .075, 12)
            tint(.95, '5b6b72'); box(COAT, (X-.16, y+q*(R+.10), Z), (.36, .10, 1.7)) # An open guard: the wheel stays in sight.
        tint(.96, '5b6b72'); box(COAT, (H-.12, LINE, Z+.62), (.46, 2*W+.62, .52)); tint(1., SAFETY); far() or [box(COAT, (H+.115, LINE+q, Z+.62), (.008, .34, .16)) for q in (-.9, .9)]
        # The band: its lower run goes through the log, its upper run comes back above.
        tint(.90, 'd5d9db'); [box(ALLOY, (X, LINE, z), (.10, 2*W, .010)) for z in (Z-R, Z+R)]
        k = 16 if near() else 8 if not far() else 4
        for q in (-1, 1): p = [V((X, LINE+q*(W+R*math.sin(math.pi*i/k)), Z-R*math.cos(math.pi*i/k))) for i in range(k+1)]; [bar(ALLOY, a, b, .10, .010) for a, b in zip(p, p[1:])]
        if near(): tint(.7, 'd5d9db'); [box(ALLOY, (X-.058, LINE-W+2*W*(i+.5)/44, Z-R), (.02, .03, .009)) for i in range(44)]
        for q in (-.72, .72): tint(.80, SEA); box(COAT, (X-.17, LINE+q, s.CUT+.02), (.36, .10, .22)); bar(COAT, (X-.30, LINE+q, s.CUT+.1), (X-.30, LINE+q, Z+.40), .09)   # guides that keep the band level
        with placed(Matrix.Translation(V((H-.35, LINE-W, Z))) @ AXIS['-X']): motor(.36, 1.05)
        tint(.9, DARK); box(COAT, (H-.92, LINE-W, (T+Z-.36)/2), (.75, .62, Z-.36-T))
        # Sawdust and trimmings.
        to = waste(); tint(.95, '5b6b72'); box(COAT, (X+.34, LINE+1.02, s.CUT+.16), (.46, .34, .46)); duct([(X+.40, LINE+1.02, s.CUT+.36), (X+.40, LINE+1.02, to[2]), (X+.40, 8.6, to[2]), (to[0]+.02, 8.6, to[2])], .16); filter_fan(11.4, 5.5)
        tint(.85, DARK); bar(COAT, (9.4, 8.6, T), (9.4, 8.6, to[2]-.16), .13); bar(COAT, (9.4, 8.32, to[2]-.18), (9.4, 8.88, to[2]-.18), .10)
        cabin(.5, 3.2, .35, 2.15, 2.9); s.mill(); s.guillotine(); stack(4.0, 7.7, .45, 1.45, 9); stack(4.0, 7.7, 1.62, 2.4, 6); cabinet(8.45, 1.2)
    def guillotine(s):
        x0, x1, y = 9.4, 12.6, 1.55
        for x in (x0, x1): tint(.95, SEA); g.hexa(COAT, [(x+u*.10, yy, z) for z, a, b in ((T, -.75, .85), (2.05, -.30, .45)) for u, yy in ((-1, y+a), (1, y+a), (1, y+b), (-1, y+b))])
        tint(.88, SEA); box(COAT, ((x0+x1)/2, y+.25, 1.88), (x1-x0, .34, .42)); box(COAT, ((x0+x1)/2, y+.1, .62), (x1-x0, .9, .34)); tint(.85, STEEL); box(ALLOY, ((x0+x1)/2, y-.55, .80), (x1-x0+.1, 1.35, .05)); tint(.9, DARK); [bar(COAT, (x, y-1.1, T), (x, y-1.1, .78), .10) for x in (x0+.15, x1-.15)]
        tint(.95, SHEETS); box(ALLOY, ((x0+x1)/2, y-.35, .835), (2.4, 1.3, .012)); tint(1., SAFETY); far() or box(COAT, ((x0+x1)/2, y+.075, 1.80), (x1-x0-.2, .012, .08))
        stack(13.3, 15.6, .45, 1.55, 12, SHEETS, .018, T, .006); stack(13.3, 14.4, 1.95, 2.75, 14, '7d868c', .012, T, .006); stack(14.6, 15.7, 1.95, 2.75, 9, '7d868c', .012, T, .006)
    def mill(s):
        """A knee mill north of the line: the table carries the part along under the cutter."""
        x, y = 9.25, 7.0; block(x, 7.35, 1.9, 1.85, T+.16); tint(.95, SEA); g.hexa(COAT, [(x+u*w, 7.85+v*.40, z) for z, w in ((T+.16, .52), (2.40, .40)) for u, v in SQUARE]); box(COAT, (x, 7.35, 2.56), (.58, 1.80, .34)); tint(.90, SEA); box(COAT, (x, y-.12, 2.02), (.46, .50, .78)); tint(.92, DARK); box(COAT, (x, 7.42, 2.76), (.40, 1.4, .06))
        with placed(Matrix.Translation(V((x, y-.12, 2.73)))): motor(.19, .55)
        tint(.90, SEA); box(COAT, (x, 7.10, .72), (.74, .72, .40)); box(COAT, (x, y, .955), (.90, .60, .07)); tint(.8, STEEL); tube(ALLOY, [(x, 7.10, T+.16), (x, 7.10, .55)], .07, 12); [box(ALLOY, (x+q*.30, 7.44, 1.30), (.10, .04, 1.7)) for q in (-1, 1)]; far() or [tube(ALLOY, [(x+.38, 6.95, .72), (x+.55, 6.95, .72)], .13, 16)]; tint(1., SAFETY); far() or box(COAT, (x, y-.376, 2.12), (.30, .008, .12))
        s.done(10.75, 7.85)
    def done(s, x, y):
        """Finished parts on a pallet: wheels, and shafts beside them."""
        tint(.62); [box(WOOD, (x, y+q, T+.06), (.80, .10, .12)) for q in (-.28, 0, .28)]; tint(.75); box(WOOD, (x, y, T+.14), (.82, .74, .04))
        for i, (a, b, r) in enumerate(((-.22, .16, .15), (.14, .17, .13), (-.20, -.19, .14))): tint(.92, STEEL); rev_at(x+a, y+b, [(T+.16, 0), (T+.16, r), (T+.26, r), (T+.26, .05), (T+.32, .05), (T+.32, 0)], ALLOY, 20)
        tint(.85, STEEL); [tube(ALLOY, [(x+.10+.09*i, y-.33, T+.20), (x+.10+.09*i, y+.02, T+.20)], .035, 10) for i in range(3)]
    def cutter(s):
        """Drawn from the cutter's foot."""
        tint(.95, 'd5d9db'); rev(ALLOY, [(0, 0), (0, .15), (.07, .15), (.07, .05), (.24, .05), (.24, 0)], 24); tint(.9, ORANGE); near() and [box(COAT, (.15*math.cos(t), .15*math.sin(t), .02), (.05, .04, .05), t) for t in (math.tau*i/8 for i in range(8))]
    def table(s):
        """Drawn from the middle of its top."""
        tint(.88, STEEL); box(ALLOY, (0, 0, -.05), (2.3, .50, .10)); tint(.4); far() or [box(BLACK, (0, q, .001), (2.2, .025, .004)) for q in (-.13, .13)]; tint(.92, DARK); [box(COAT, (q, 0, .08), (.10, .36, .16)) for q in (-.30, .30)]; tint(.95, SHEETS); box(ALLOY, (0, 0, .11), (.50, .26, .20)); tint(.8, STEEL); far() or tube(ALLOY, [(1.15, 0, -.05), (1.28, 0, -.05)], .11, 14)
    def knife(s): tint(.95, STEEL); box(ALLOY, (0, 0, 0), (2.95, .05, .34)); tint(.85, DARK); box(COAT, (0, .02, .21), (2.95, .10, .12))
    def parts(s):
        Z = s.CUT+s.R; return [('Steel', None, Matrix.Identity(4), s.fixed), ('CutWheelA', None, at(s.HEAD, LINE-s.WIDE, Z), s.wheel), ('CutWheelB', None, at(s.HEAD, LINE+s.WIDE, Z), s.wheel),
            ('CutLog', None, at(START, LINE), s.log), ('CutBoard', None, at(START, LINE, s.CUT+.035), s.slice_), ('CutShear', None, at(11.0, 1.575, 1.42), s.knife),
            ('CutMill', None, at(9.25, 6.88, 1.40), s.cutter), ('CutTable', None, at(9.25, 7.0, 1.10), s.table)]


# ================================================================== grade 4
class G3(Cutter):
    HEAD = 6.6; SPAN = 1.15; SHAFT_Z = 4.55; THROW = .24
    def log(s):
        """Drawn as the boards it will be: the blades run in the gaps."""
        n = 9; r = .40; z = BED+r; w = 2*r/n; tint(1.); e = random.Random(4)
        for i in range(n):
            u = -r+w*(i+.5); h = math.sqrt(max(.01, r*r-u*u)); tint(e.uniform(.9, 1.02), SAPWOOD); box(CON, (0, u, z), (LONG, w-.014, 2*h)); tint(.9, BARK); [box(CON, (0, u, z+q*(h+.006)), (LONG, w-.012, .018)) for q in (-1, 1)]
        for q in (-1, 1): tint(.9, BARK); box(CON, (0, q*(r+.004), z), (LONG, .014, .30))
    def sash(s):
        """A stiff frame with eight blades, hung from two rods. z = 0 is the middle of its travel at the foot."""
        W = s.SPAN; lo, hi = .52, 2.55; tint(.96, ORANGE); [box(COAT, (0, 0, z), (.34, 2*W-.02, .22)) for z in (lo, hi)]; [box(COAT, (0, q*(W-.10), (lo+hi)/2), (.30, .16, hi-lo)) for q in (-1, 1)]; r, n = .40, 9; w = 2*r/n; tint(.92, 'd5d9db')
        for i in range(n-1): box(ALLOY, (0, -r+w*(i+1), (lo+hi)/2), (.16, .009, hi-lo-.1))
        tint(.8, STEEL); [bar(ALLOY, (0, q*(W-.10), hi+.1), (0, q*(W-.10), hi+1.74), .10, .16) for q in (-1, 1)]
    def crank(s):
        with placed(AXIS['Y']):
            W = s.SPAN; tint(.85, STEEL); rev(ALLOY, [(-W-.65, 0), (-W-.65, .085), (W+1.15, .085), (W+1.15, 0)], 16)
            for q in (-1, 1): z = q*(W+.48); tint(.96, '3f5561'); rev(COAT, [(z-.10, .10), (z-.10, .62), (z-.12, .64), (z-.12, .78), (z+.12, .78), (z+.12, .64), (z+.10, .62), (z+.10, .10)], 44); tint(.90, ORANGE); far() or [box(COAT, (.40*math.cos(t), .40*math.sin(t), z+q*.115), (.16, .16, .02), t) for t in (.3, .3+math.tau/3, .3+2*math.tau/3)]
            tint(.7, STEEL); [rev(ALLOY, [(q*(W-.10)-.07, 0), (q*(W-.10)-.07, .22), (q*(W-.10)+.07, .22), (q*(W-.10)+.07, 0)], 20) for q in (-1, 1)]
    def machine(s):
        X, W, Z = s.HEAD, s.SPAN, s.SHAFT_Z; bed(0., X-.35, LINE, 1.0, BED, BED, DARK, (.25, 2.2, 4.2, 5.9)); bed(X+.35, 16., LINE, 1.0, BED, BED, DARK, (7.3, 9.6, 11.9, 14.1, 15.8)); deck(DARK, 4); body = PEARL
        for q in (-1, 1):
            y = LINE+q*(W+.17); block(X, y+q*.10, 1.7, .62, T+.25); tint(.96, body); g.hexa(COAT, [(X+u*w, y+v*.15, z) for z, w in ((T+.25, .62), (Z+.40, .34)) for u, v in SQUARE]); tint(.92, DARK); box(COAT, (X, y, Z+.02), (.86, .34, .52)); tint(.8, STEEL); [box(ALLOY, (X+u*.24, LINE+q*(W+.01), 1.6), (.10, .03, 2.6)) for u in (-1, 1)]   # slides
            far() or [tint(.55) or box(IRON, (X+u*.52, y+q*.17, T+.29), (.10, .10, .08)) for u in (-1, 1)]
        tint(.96, body); box(COAT, (X, LINE, Z+.52), (.70, 2*W+.66, .26)); tint(1., SAFETY); far() or box(COAT, (X-.356, LINE, Z+.52), (.01, 1.2, .14))
        # Motor beside the frame, its belt inside a guard.
        y = LINE-W-1.02; block(X+1.65, y, 1.5, 1.0, T+.45); tint(.9, DARK); box(COAT, (X+1.65, y, T+.55), (1.2, .8, .18))
        with placed(Matrix.Translation(V((X+1.65, y+.50, 1.16))) @ AXIS['-Y']): motor(.40, 1.05)
        a, b = V((X+1.65, LINE-W-.48, 1.16)), V((X, LINE-W-.48, Z)); tint(.95, SEA); bar(COAT, a, b, .20, .62); [rev_y(p, .33) for p in (a,)]
        # Feed rollers grip the log before and after the blades.
        for x in (X-1.0, X+1.0):
            tint(.85, STEEL); tube(ALLOY, [(x, LINE-.46, BED+.98), (x, LINE+.46, BED+.98)], .14, 16); tint(.93, DARK); [box(COAT, (x, LINE+q*.62, BED+.45), (.26, .16, 1.45)) for q in (-1, 1)]; box(COAT, (x, LINE, BED+1.30), (.26, 1.40, .20)); tint(.8, STEEL); tube(ALLOY, [(x, LINE, BED+1.38), (x, LINE, BED+1.75)], .07, 10)
        to = waste(11.4, DARK, 'c9c6bc'); tint(.93, DARK); box(COAT, (X+.52, LINE+.98, .72), (.36, .34, .60)); duct([(X+.52, LINE+1.1, .72), (X+.52, 8.6, .72), (X+.52, 8.6, to[2]), (to[0]+.02, 8.6, to[2])], .18); filter_fan(11.4, 5.6)
        tint(.85, DARK); bar(COAT, (9.5, 8.6, T), (9.5, 8.6, to[2]-.18), .13); bar(COAT, (9.5, 8.30, to[2]-.20), (9.5, 8.90, to[2]-.20), .10)
        cabin(.5, 3.3, .35, 2.25, 3.0); stack(3.9, 7.6, .45, 1.55, 13); cabinet(8.15, 1.0, .6, 1.2); s.plasma(); s.grinder()
    X0, X1, Y0, Y1 = 9.0, 14.4, .55, 2.95
    done = G2.done
    def grinder(s):
        """A surface grinder: the table runs to and fro under a wide stone."""
        x, y = 9.4, 6.75; block(x, 7.2, 3.0, 1.95, T+.12); tint(.96, PEARL); box(COAT, (x, y, .56), (2.5, .74, .72)); tint(.92, DARK); box(COAT, (x, y, T+.18), (2.56, .80, .14)); tint(.8, STEEL); [box(ALLOY, (x, y+q*.24, .935), (2.4, .08, .03)) for q in (-1, 1)]
        tint(.96, PEARL); g.hexa(COAT, [(x+u*w, 7.80+v*.38, z) for z, w in ((T+.12, .56), (2.45, .44)) for u, v in SQUARE]); tint(.92, DARK); box(COAT, (x, 7.80, 2.48), (.94, .80, .10)); tint(.96, PEARL); box(COAT, (x, 7.22, 1.55), (.50, .52, .44)); tint(.8, STEEL); [box(ALLOY, (x+q*.30, 7.40, 1.6), (.10, .05, 1.5)) for q in (-1, 1)]
        with placed(Matrix.Translation(V((x, 6.97, 1.42))) @ AXIS['-Y']): tint(.96, ORANGE); [rev(COAT, [(z, 0), (z, .34)] if q else [(z, .34), (z, 0)], 28) for z, q in ((.02, 1),)] # the guard's back plate
        k = 12 if not far() else 5; tint(.96, ORANGE); p = [V((x+.33*math.cos(t), y, 1.42+.33*math.sin(t))) for t in (math.radians(-15+210*i/k) for i in range(k+1))]; [bar(COAT, a, b, .30, .03) for a, b in zip(p, p[1:])]
        # Coolant: a tank with its pump, and the pipe to the stone.
        tint(.92, SEA); box(COAT, (7.95, 8.05, .42), (.62, .60, .50)); tint(.9, DARK); box(COAT, (7.95, 8.05, .69), (.66, .64, .05)); duct([(7.95, 7.9, .7), (7.95, 7.9, 1.95), (x-.52, 7.9, 1.95)], .035, None, ALLOY, STEEL); s.done(10.75, 7.85)
    def stone(s):
        with placed(AXIS['Y']): tint(1., 'b9a58f'); rev(CON, [(-.10, 0), (-.10, .27), (.10, .27), (.10, 0)], 36); tint(.7, STEEL); rev(ALLOY, [(-.13, 0), (-.13, .08), (.16, .08), (.16, 0)], 16)
    def table(s): tint(.88, STEEL); box(ALLOY, (0, 0, -.05), (2.1, .56, .08)); tint(.55, DARK); box(COAT, (0, 0, .02), (1.5, .44, .06)); tint(1., 'c3c9cc'); [box(ALLOY, (q, 0, .075), (.42, .34, .05)) for q in (-.48, 0, .48)]
    def plasma(s):
        """A steel tank of water under slats; the plate lies on the slats."""
        x0, x1, y0, y1 = s.X0, s.X1, s.Y0, s.Y1; tint(.93, DARK); box(COAT, ((x0+x1)/2, (y0+y1)/2, .46), (x1-x0, y1-y0, .60)); tint(.6, SEA); box(COAT, ((x0+x1)/2, (y0+y1)/2, .765), (x1-x0-.16, y1-y0-.16, .02)); tint(.62, STEEL); far() or [box(ALLOY, (x0+.15+(x1-x0-.3)*i/22, (y0+y1)/2, .79), (.02, y1-y0-.2, .08)) for i in range(23)]
        tint(.95, SHEETS); box(ALLOY, ((x0+x1)/2-.1, (y0+y1)/2, .845), (x1-x0-.55, 1.95, .03)); tint(.18); d = 6 if not far() else 0
        for i in range(d-1): # What has been cut so far.
            for j in range(3): x, y = x0+.72+i*.62, y0+.55+j*.62; [bar(BLACK, (x+a, y+b, .862), (x+c, y+e, .862), .022, .006) for a, b, c, e in ((-.25, -.25, .25, -.25), (.25, -.25, .25, .25), (.25, .25, -.25, .25), (-.25, .25, -.25, -.25))]
        for y in (y0-.02, y1+.02): tint(.85, STEEL); box(ALLOY, ((x0+x1)/2, y, .84), (x1-x0+.2, .10, .10))
        stack(14.75, 15.75, .5, 2.8, 8, SHEETS, .03, T, .008)
    def gantry(s):
        y0, y1 = s.Y0-.02, s.Y1+.02; tint(.96, PEARL); [box(COAT, (0, y, 1.14), (.46, .16, .50)) for y in (y0, y1)]; box(COAT, (0, (y0+y1)/2, 1.50), (.26, y1-y0+.16, .26)); tint(.6); box(BLACK, (-.135, (y0+y1)/2, 1.50), (.012, y1-y0-.2, .05)); tint(.92, SEA); box(COAT, (.02, y0-.02, 1.72), (.32, .30, .20))
    def torch(s): tint(.95, ORANGE); box(COAT, (.0, 0, 1.46), (.20, .30, .46)); tint(.8, STEEL); rev(ALLOY, [(.90, .02), (.98, .055), (1.24, .055)], 12); tint(.4); tube(BLACK, [(0, .06, 1.69), (0, .06, 1.95), (.30, .06, 1.95), (.30, .06, 1.62)], .035, 8, .1)
    def spark(s): lit(MELT, lambda m: rev(m, [(.865, .055), (.90, .012)], 8)); lit(MELT, lambda m: [bar(m, (0, 0, .88), (.17*math.cos(t), .17*math.sin(t), .88+.09*math.sin(3*t)**2), .012) for t in (math.tau*i/7 for i in range(7))])
    def parts(s):
        mid = (s.Y0+s.Y1)/2; return [('Steel', None, Matrix.Identity(4), s.fixed), ('CutSash', None, at(s.HEAD, LINE, s.THROW+.02), s.sash), ('CutCrank', None, at(s.HEAD, LINE, s.SHAFT_Z), s.crank), ('CutLog', None, at(START, LINE), s.log),
            ('CutGantry', None, at(s.X0+.62, 0.), s.gantry), ('CutTorch', 'CutGantry', Matrix.Translation(V((-.27, mid, 0))), s.torch), ('CutSpark', 'CutTorch', Matrix.Identity(4), s.spark),
            ('CutStone', None, at(9.4, 6.75, 1.42), s.stone), ('CutTable', None, at(9.4, 6.75, 1.05), s.table)]


# ================================================================== grade 5
class G4(G3):
    X0, X1, Y0, Y1 = 8.6, 14.0, .55, 2.85
    def sash(s): pass
    def scan(s): lit(TEAL, lambda m: [box(m, (0, q, BED+.50), (.035, .02, 1.0)) for q in (-.70, .70)]); lit(TEAL, lambda m: box(m, (0, 0, BED+1.03), (.035, 1.4, .02)))
    def blades(s):
        """Four thin saws on one shaft over the log."""
        with placed(AXIS['Y']):
            tint(.85, STEEL); rev(ALLOY, [(-.66, 0), (-.66, .07), (.66, .07), (.66, 0)], 14)
            for z in (-.26, -.09, .09, .26): tint(.95, 'd9dcde'); rev(ALLOY, [(z-.006, 0), (z-.006, .74), (z+.006, .74), (z+.006, 0)], 48); near() and [box(ALLOY, (.75*math.cos(t), .75*math.sin(t), z), (.05, .04, .012), t) for t in (math.tau*i/28 for i in range(28))]
    def arm(s):
        """An arm that lifts boards off the line with a row of suction cups."""
        tint(.97, ORANGE); rev(COAT, [(0, .34), (.42, .30), (.42, 0)], 30); bar(COAT, (0, -.10, .40), (0, .55, 1.75), .24, .30); bar(COAT, (0, .55, 1.75), (0, -1.75, 1.62), .20, .24); tint(.93, DARK)
        for p in ((0, .55, 1.75), (0, -.05, .45)):
            with spot(p, 'X'): rev(COAT, [(-.18, 0), (-.18, .19), (.18, .19), (.18, 0)], 22)
        with spot((0, -1.75, 1.60), 'X'): rev(COAT, [(-.14, 0), (-.14, .16), (.14, .16), (.14, 0)], 20)
    def grip(s):
        tint(.85, STEEL); tube(ALLOY, [(0, 0, 1.6), (0, 0, 1.22)], .06, 10); box(ALLOY, (0, 0, 1.20), (1.7, .16, .07)); tint(.3); [rev_at(q, 0, [(1.08, .06), (1.17, .035), (1.17, 0)], BLACK, 10) for q in (-.7, -.25, .25, .7)]
    def machine(s):
        X = s.HEAD+.9; bed(0., 16., LINE, 1.0, BED, BED, DARK, (.25, 2.2, 5.2, 7.5, 9.6, 11.9, 14.1, 15.8)); deck(DARK, 4)
        # The ring that reads each log.
        for q in (-1, 1): tint(.97, WHITE); box(COAT, (4.75, LINE+q*.95, 1.05), (.90, .34, 1.8)); tint(.92, DARK); box(COAT, (4.75, LINE+q*.95, T+.08), (1.0, .44, .14))
        tint(.97, WHITE); box(COAT, (4.75, LINE, 2.10), (.90, 2.24, .34)); tint(.5, DARK); far() or box(COAT, (4.75, LINE, 1.925), (.7, 1.5, .02)); lit(TEAL, lambda m: box(m, (4.294, LINE, 2.10), (.012, 1.3, .05)))
        # The cell: a white base, glass above it, and tunnels where the log goes in and the boards come out.
        x0, x1, y0, y1, h = 5.9, 9.3, 3.55, 6.45, 3.25; block((x0+x1)/2, LINE, x1-x0+.2, y1-y0+.2, T+.10)
        for y in (y0, y1): tint(.97, WHITE); box(COAT, ((x0+x1)/2, y, .68), (x1-x0, .10, .90)); tint(1.); box(GLASS, ((x0+x1)/2, y, 1.85), (x1-x0-.1, .04, 1.45))
        for x in (x0, x1):
            for q in (-1, 1): tint(.97, WHITE); box(COAT, (x, LINE+q*1.05, 1.40), (.12, .80, 2.35))
            tint(.97, WHITE); box(COAT, (x, LINE, 2.28), (.12, 1.32, .60)); tint(.35); far() or [box(BLACK, (x, LINE-.55+.22*i, 1.86), (.03, .20, .26)) for i in range(6)]
        for x in (x0, (x0+x1)/2, x1):
            for y in (y0, y1): tint(.94, DARK); bar(COAT, (x, y, T+.1), (x, y, h), .14)
        tint(.97, WHITE); [box(COAT, ((x0+x1)/2, y, h-.30), (x1-x0+.14, .16, .62)) for y in (y0, y1)]; [box(COAT, (x, LINE, h-.30), (.16, y1-y0, .62)) for x in (x0, x1)]; tint(.94, DARK); [bar(COAT, (x, y0, h-.02), (x, y1, h-.02), .10) for x in (x0+(x1-x0)*i/4 for i in (1, 2, 3))]   # open above, so that the saws can be seen
        for x in (x0-.35, x1+.35): tint(.95, WHITE); [box(COAT, (x, LINE+q*.72, 1.2), (.62, .08, 1.1)) for q in (-1, 1)]; box(COAT, (x, LINE, 1.79), (.62, 1.52, .08))
        tint(.94, DARK); [box(COAT, (X, LINE+q*.82, 1.75), (.40, .20, .60)) for q in (-1, 1)]; [bar(COAT, (X, LINE+q*.82, 2.0), (X, LINE+q*.82, h-.1), .14) for q in (-1, 1)]
        with placed(Matrix.Translation(V((X, LINE+.92, 1.80))) @ AXIS['Y']): motor(.22, .45)
        for q in (-.35, .35): tint(.96, ORANGE); box(COAT, (X+1.15, LINE+q, 1.95), (.24, .24, .40)); tint(.8, STEEL); tube(ALLOY, [(X+1.15, LINE+q, 1.76), (X+1.15, LINE+q, 1.62)], .05, 10); tint(.94, DARK); bar(COAT, (X+1.15, LINE+q, 2.1), (X+1.15, LINE+q, h-.1), .09)
        to = waste(11.4, DARK, WHITE, 4.6); duct([(8.7, y1+.05, 2.95), (8.7, 8.6, 2.95), (8.7, 8.6, to[2]), (to[0]+.02, 8.6, to[2])], .17); filter_fan(11.4, 5.5); tint(.85, DARK); bar(COAT, (8.7, 8.6, T), (8.7, 8.6, 2.78), .13)
        # The arm's plinth and its stack; coolers, cabinets and the cabin.
        block(12.3, 6.75, .95, .95, T+.45); stack(13.2, 15.7, 6.35, 7.45, 9); cabin(.5, 3.4, .35, 2.25, 3.0, WHITE, '7d8a92'); [cabinet(x, 1.05, .6, 1.2, 2.0, WHITE) for x in (4.6, 5.35)]; s.laser(); s.centre()
        for x in (6.55, 7.55): block(x, 1.3, .86, 1.5, T+.12); tint(.96, WHITE); box(COAT, (x, 1.3, .95), (.78, 1.4, 1.35)); tint(.9, DARK); rev_at(x, 1.3, [(1.625, .33), (1.72, .33), (1.72, .29), (1.64, .05), (1.64, 0)], COAT, 24)
    def centre(s):
        """A computer-controlled machining centre: glazed in front and above, its mist goes to the filter."""
        x0, x1, y0, y1, h = 9.55, 11.15, 6.05, 8.15, 2.45; c, d = (x0+x1)/2, (y0+y1)/2; block(c, d, x1-x0+.10, y1-y0+.10, T+.10); tint(.97, WHITE); box(COAT, (c, y0+.05, .60), (x1-x0, .10, .84)); box(COAT, (c, y1-.30, 1.30), (x1-x0, .60, 2.24)); tint(.93, DARK); box(COAT, (c, y0-.004, T+.14), (x1-x0, .10, .10))
        for x in (x0+.03, x1-.03): tint(.97, WHITE); box(COAT, (x, d, .60), (.06, y1-y0, .84)); tint(1.); box(GLASS, (x, d-.28, 1.70), (.03, y1-y0-.66, 1.34)); tint(.94, DARK); bar(COAT, (x, y0+.05, .2), (x, y0+.05, h), .09)
        tint(1.); box(GLASS, (c, y0+.05, 1.70), (x1-x0-.12, .03, 1.34)); tint(.94, DARK); [bar(COAT, (x0, y, h-.02), (x1, y, h-.02), .10) for y in (y0+.05, y1-.55)]; [bar(COAT, (x, y0, h-.02), (x, y1-.5, h-.02), .10) for x in (x0+.05, x1-.05)]
        tint(.94, DARK); box(COAT, (c, y1-.66, 1.55), (.62, .14, 1.4)); tint(.96, ORANGE); box(COAT, (c, y1-.98, 1.92), (.34, .56, .54)); tint(.6, DARK); box(COAT, (c, d-.25, .72), (x1-x0-.16, 1.3, .08))
        tint(.93, DARK); box(COAT, (x0+.26, y0-.08, 1.38), (.36, .06, .30)); lit(TEAL, lambda m: box(m, (x0+.26, y0-.115, 1.40), (.28, .008, .20))); duct([(10.75, 7.9, h-.05), (10.75, 7.9, 3.1), (10.75, 8.8, 3.1), (11.42, 8.8, 3.1)], .09)
    def bit(s): tint(.85, STEEL); rev(ALLOY, [(.18, .035), (.18, .08), (.44, .10), (.44, 0)], 18); tint(.95, 'd5d9db'); rev(ALLOY, [(0, 0), (0, .035), (.18, .035)], 12)
    def table(s):
        """A tilting table with a part on it."""
        tint(.85, STEEL); rev(ALLOY, [(-.10, 0), (-.10, .34), (0, .34), (0, 0)], 30); tint(1., 'c3c9cc'); rev(ALLOY, [(0, .20), (.10, .20), (.10, .11), (.20, .11), (.20, 0)], 24); [box(ALLOY, (.21*math.cos(t), .21*math.sin(t), .05), (.07, .07, .10), t) for t in (math.tau*i/6 for i in range(6))]
    def laser(s):
        """A plate cutter under a hood of glass."""
        x0, x1, y0, y1 = s.X0, s.X1, s.Y0, s.Y1; s.plasma_bed(); c = (x0+x1)/2; tint(.97, WHITE)
        for x in (x0-.06, x1+.06): box(COAT, (x, (y0+y1)/2, 1.12), (.12, y1-y0+.24, 1.95))
        for y in (y0-.06, y1+.06): tint(.97, WHITE); box(COAT, (c, y, .55), (x1-x0+.24, .12, .82)); tint(1.); box(GLASS, (c, y, 1.45), (x1-x0, .04, .98)); tint(.94, DARK); bar(COAT, (x0-.1, y, 2.02), (x1+.1, y, 2.02), .14); far() or [bar(COAT, (x0+(x1-x0)*i/4, y, .95), (x0+(x1-x0)*i/4, y, 2.0), .07) for i in (1, 2, 3)]
        lit(TEAL, lambda m: box(m, (c, y0-.125, .80), (3.2, .012, .05))); stack(14.5, 15.7, .5, 2.7, 6, SHEETS, .03, T, .008)
    def plasma_bed(s):
        x0, x1, y0, y1 = s.X0, s.X1, s.Y0, s.Y1; tint(.9, DARK); box(COAT, ((x0+x1)/2, (y0+y1)/2, .46), (x1-x0-.02, y1-y0-.02, .60)); tint(.95, SHEETS); box(ALLOY, ((x0+x1)/2, (y0+y1)/2, .80), (x1-x0-.4, 1.9, .03)); tint(.18)
        for i in range(7 if not far() else 0):
            with here(x0+.75+i*.60, (y0+y1)/2-.55, .82): rev(BLACK, [(0, .20), (.004, .20), (.004, .225), (0, .225)], 22)
            with here(x0+.75+i*.60, (y0+y1)/2+.10, .82): rev(BLACK, [(0, .20), (.004, .20), (.004, .225), (0, .225)], 22)
    def gantry(s): y0, y1 = s.Y0+.06, s.Y1-.06; tint(.95, DARK); box(COAT, (0, (y0+y1)/2, 1.55), (.22, y1-y0, .20)); [box(COAT, (0, y, 1.30), (.34, .10, .64)) for y in (y0, y1)]
    def torch(s): tint(.97, ORANGE); box(COAT, (0, 0, 1.36), (.20, .24, .50)); tint(.8, STEEL); rev(ALLOY, [(.88, .02), (.96, .05), (1.14, .05)], 12)
    def spark(s): lit(TEAL, lambda m: rev(m, [(.82, .012), (.90, .012)], 6)); lit(MELT, lambda m: rev(m, [(.822, .05), (.835, 0)], 8))
    def parts(s):
        mid = (s.Y0+s.Y1)/2; X = s.HEAD+.9; return [('Steel', None, Matrix.Identity(4), s.fixed), ('CutLog', None, at(START, LINE), s.log), ('CutScan', None, at(4.75, LINE), s.scan), ('CutBlade', None, at(X, LINE, 1.80), s.blades), ('CutMill', None, at(10.35, 7.02, 1.26), s.bit), ('CutTable', None, at(10.35, 7.02, 1.05), s.table), ('CutArm', None, at(12.3, 6.75, T+.45), s.arm), ('CutGrip', 'CutArm', Matrix.Translation(V((0, -1.75, 0))), s.grip),
            ('CutGantry', None, at(s.X0+.62, 0.), s.gantry), ('CutTorch', 'CutGantry', Matrix.Translation(V((-.22, mid, 0))), s.torch), ('CutSpark', 'CutTorch', Matrix.Identity(4), s.spark)]


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int, required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    s = {3: G2, 4: G3, 5: G4}[q.grade](); advanced_materials(); export(s.parts(), s.marks(), (Path(q.output)/f'machine_tool_g{q.grade}.glb').resolve(), Pictures(), HALF, s.top)
