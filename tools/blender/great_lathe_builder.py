"""Machine Tool G2 on its 16 x 10 m plot: a great lathe, a shaping machine and a radial drill on one overhead shaft. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/great_lathe_builder.py -- --output assets/buildings/cutter

How it works. An open four-cylinder engine turns the overhead shaft by a flat belt from its crankshaft; belts from that shaft turn the lathe, the
shaping machine and the drill. Steel comes and goes on the rollers along the back edge, and every machine reaches them. A hand crane lifts a finished roll
off the lathe on to a broad conveyor of slats that runs north to the rollers. The drill's work slides over a short link on to rollers that fall west to the same
slats. The shaping machine has a short table of rollers of its own. A scraper pulls the shavings out from under the lathe and up into the trough,
which leaves in the middle of the east edge. Only the drill's corner is closed in: a case round its belt and its column's foot, a glazed booth round the gear on its
table, and lids over the scraper's channel.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

GREEN = '65736a'                            # greyer than the other machines' green
LY, LZ = 2.35, 1.95                         # the lathe's axis
SY, SZ = 5.52, 4.75                         # the overhead shaft
POSTS = (.9, 4.8, 9.0, 14.9)
HEAD_X, COUNTER, ENGINE_X, TOP = 1.9, (3.7, 6.7, 2.95), 9.5, (15.25, 2.7, 4.2)   # where its belts run
EY, EZ, THROW, ROD = 6.75, 1.45, .36, 1.2   # the engine's crankshaft
CYL = (11.25, 12.35, 13.45, 14.55)
SLAT = (5.2, 8.6, 3.80, 8.42)
BIT = (13.95, 2.7, 1.42)
SEAT = 1.06                                 # the drill's table


# ------------------------------------------------------------------ what moves
def pulley_x(x, r, w=.22, hue=RED):
    with placed(AXIS['X']): pulley(x, r, w, hue)
def shaft():
    """Drawn round its own middle line, x as in the plot."""
    with placed(AXIS['X']): tint(.85, BRIGHT); rev(ALLOY, [(.55, 0), (.55, .06), (15.5, .06), (15.5, 0)], 14)
    for x, r in ((HEAD_X, .45), (COUNTER[0], .32), (ENGINE_X, .50), (TOP[0], .28)): pulley_x(x, r)
    tint(.6); far() or [rod((0, 0, 0), 'X', .10, x+s*.20-.03, x+s*.20+.03, IRON, 14) for x in POSTS for s in (-1, 1)]
def head_pulley(): pulley_x(0, .42, .24); tint(.6); rod((0, 0, 0), 'X', .06, -.34, .34, IRON)
def counter(): pulley_x(0, .42, .20); tint(.6); rod((0, 0, 0), 'X', .05, -.42, .42, IRON)
def top_pulley(): pulley_x(0, .24, .18); tint(.6); rod((0, 0, 0), 'X', .045, -.22, .22, IRON)
def chuck():
    """The spindle, the faceplate with its jaws, and the roll that is being turned; x as in the plot."""
    with placed(AXIS['X']):
        tint(.62); rev(IRON, [(3.0, 0), (3.0, .42), (3.2, .42), (3.2, 0)], 28); tint(.60, STEEL_); rev(ALLOY, [(3.2, 0), (3.2, 1.55), (3.24, 1.60), (3.44, 1.60), (3.50, 1.55), (3.50, 1.30), (3.48, 1.28), (3.48, .95), (3.50, .93), (3.50, 0)], 64)
        tint(.35); near() and [box(BLACK, (r*math.cos(t), r*math.sin(t), 3.503), (.16, .05, .01), t) for r in (.72, 1.12) for t in (math.tau*i/8+.39 for i in range(8))]
        for i in range(4): t = math.tau*i/4; tint(.55); box(IRON, (.80*math.cos(t), .80*math.sin(t), 3.59), (.86, .26, .18), t); tint(.65, RED); box(PAINT, (.62*math.cos(t), .62*math.sin(t), 3.80), (.30, .24, .26), t)
        path = [(3.5, .47, .85), (4.42, .47, .85), (4.42, .40, .6), (4.62, .40, .8), (4.74, .62, .9)]+passes(4.76, 8.24, .62, random.Random(6))+[(8.25, .634, .40), (8.60, .634, .40), (8.72, .42, .42), (9.00, .42, .42), (9.00, .24, .7), (10.02, .24, .9), (10.02, 0, .8)]   # what the tool has not reached yet is still dark from the forge
        rev(ALLOY, [(q[0], q[1]) for q in path], 48, [lin(BRIGHT, q[2]) for q in path])
def saddle():
    """The tool carriage, drawn from the middle of its width; y and z as in the plot."""
    tint(.74, GREEN); block(-.62, .62, LY-1.12, LY+.85, 1.11, 1.25, PAINT); tint(.70, GREEN); block(-.60, .60, LY-1.16, LY-.94, .52, 1.20, PAINT); block(-.34, .34, LY-1.10, LY-.60, 1.25, 1.52, PAINT); tint(.6); block(-.24, .24, LY-1.02, LY-.66, 1.52, 1.72, IRON); tint(.85, BRIGHT); block(-.045, .045, LY-.92, LY-.625, 1.72, 1.80, ALLOY); block(-.09, .09, LY-1.0, LY-.74, 1.80, 1.90, ALLOY)
    far() or [(tint(.55), rod((x, LY-.98, 1.72), 'Z', .03, 0, .22, IRON, 8)) for x in (-.16, .16)]
    with lying((-.30, LY-1.17, .92), '-Y'): tint(.74, RED); rev(PAINT, [(0, .04), (.10, .04)], 8); handwheel(.24, 5, PAINT, .025)
    with lying((.28, LY-1.17, .96), '-Y'): tint(.7); handwheel(.15, 4, IRON, .02)
    tint(.8); far() or tube(ZINC, [(.05, LY-1.17, .70), (.05, LY-1.32, .62)], .02, 8)
def ram():
    """The shaping machine's ram and tool, drawn from its middle position; y and z as in the plot."""
    y = COUNTER[1]; tint(.72, GREEN); g.hexa(PAINT, [(x, y+u*w, z) for z, w in ((1.86, .30), (2.30, .22)) for x, u in ((1.25, -1), (4.10, -1), (4.10, 1), (1.25, 1))]); tint(.8, BRIGHT); [block(1.30, 4.05, y+s*.33-.03, y+s*.33+.03, 1.86, 1.95, ALLOY) for s in (-1, 1)]
    tint(.68, GREEN); block(1.02, 1.26, y-.26, y+.26, 1.55, 2.45, PAINT); tint(.6); block(.92, 1.03, y-.12, y+.12, 1.38, 1.85, IRON); tint(.9, BRIGHT); block(.95, 1.01, y-.04, y+.04, 1.27, 1.40, ALLOY)
    with lying((1.14, y, 2.62), 'Z'): tint(.7, RED); handwheel(.14, 4, PAINT, .018); tint(.6); rev(IRON, [(-.18, .025), (0, .025)], 8)
def bit():
    """From the drill's tip."""
    tint(.62); rev(IRON, [(.34, .04), (.34, .11), (.60, .11), (.60, .075), (1.10, .075), (1.10, 0)], 18); tint(.9, BRIGHT); rev(ALLOY, [(0, 0), (.05, .055), (.34, .055)], 12); near() and [box(ALLOY, (.05*math.cos(t), .05*math.sin(t), .06+.045*i), (.04, .03, .03), t) for i, t in ((i, i*1.1) for i in range(6))]
def crank():
    """The crankshaft with its flywheel and belt pulley, seen from the middle of the shaft; x as in the plot."""
    tint(.65); rod((0, 0, 0), 'X', .12, 9.28, CYL[0]-.27, IRON); [rod((0, 0, 0), 'X', .12, a+.27, b-.27, IRON) for a, b in zip(CYL, CYL[1:])]; rod((0, 0, 0), 'X', .12, CYL[3]+.27, 15.42, IRON)
    for x, s in zip(CYL, (1, -1, -1, 1)):
        for q in (-.21, .21): tint(.66, STEEL_); g.hexa(ALLOY, [(x+q+u*.055, a, z) for z, w in ((-s*.30, .30), (s*.50, .17)) for u, a in ((-1, -w), (1, -w), (1, w), (-1, w))])
        tint(.9, BRIGHT); rod((0, 0, s*THROW), 'X', .10, x-.16, x+.16, ALLOY)
    with placed(AXIS['X']):
        x = 10.12; tint(.72, RED); rev(PAINT, [(x-.13, 1.02), (x-.13, 1.22), (x+.13, 1.22), (x+.13, 1.02), (x-.13, 1.02)], 52); rev(PAINT, [(x-.13, .11), (x-.13, .26), (x+.13, .26), (x+.13, .11)], 24); tint(.66, RED)
        for i in range(6): t = math.tau*i/6; bar(PAINT, (.22*math.cos(t), .22*math.sin(t), x), (1.05*math.cos(t), 1.05*math.sin(t), x), .15, .12)
        pulley(ENGINE_X, .62, .24, '6b6a66')
def con_rod(): tint(.85, BRIGHT); bar(ALLOY, (0, 0, .12), (0, 0, ROD-.05), .10, .15); [(rod((0, 0, z), 'X', r, -w, w, ALLOY, 18)) for z, r, w in ((0, .165, .10), (ROD, .10, .09))]
def fan():
    with placed(AXIS['X']):
        tint(.7, RED); rev(PAINT, [(-.05, 0), (-.05, .12), (.05, .12), (.05, 0)], 16)
        for i in range(6):
            with placed(Matrix.Rotation(math.tau*i/6, 4, 'Z')): g.hexa(PAINT, [(r, a, z) for r, w in ((.10, .06), (.72, .15)) for a, z in ((-w, -.045), (w, .035), (w, .05), (-w, -.03))])


# ------------------------------------------------------------------ what stands still
def lathe():
    tint(.66); block(3.75, 12.05, LY-.95, LY+.95, T, T+.12, IRON)
    for x in (4.3, 6.7, 9.1, 11.5): tint(.70, GREEN); g.hexa(PAINT, [(x+u*.32, LY+v*w, z) for z, w in ((T+.12, .84), (.62, .72)) for u, v in SQUARE])
    for s in (-1, 1): tint(.74, GREEN); block(3.80, 12.0, LY+s*.62-.18, LY+s*.62+.18, .60, 1.00, PAINT); tint(.9, BRIGHT); block(3.80, 12.0, LY+s*.62-.12, LY+s*.62+.12, 1.00, 1.10, ALLOY); far() or [(tint(.60, GREEN), block(x-.05, x+.05, LY+s*.81-.02, LY+s*.81+.02, .62, .98, PAINT)) for x in (4.4, 5.6, 6.8, 8., 9.2, 10.4, 11.6)]
    tint(.35); block(4.0, 12.0, LY-.44, LY+.44, .30, .36, BLACK); shavings(4.4, 11.8, LY-.36, LY+.36, .37, 60, 8, .07)
    tint(.85, BRIGHT); rod((0, LY-.90, .82), 'X', .045, 3.0, 11.9, ALLOY, 10); rod((0, LY-.90, .66), 'X', .03, 3.0, 11.9, ALLOY, 8); near() and [tint(.6) or rod((0, LY-.90, .82), 'X', .052, 3.9+.10*i, 3.94+.10*i, IRON, 8) for i in range(78)]; tint(.68, GREEN); block(11.86, 12.0, LY-1.0, LY-.80, .58, .92, PAINT)
    # The headstock.
    y0, y1 = LY-.95, LY+.95; tint(.62, GREEN); block(.75, 3.02, y0-.04, y1+.04, T, T+.22, PAINT); tint(.76, GREEN); block(.82, 2.98, y0, y1, T+.22, 2.72, PAINT); g.hexa(PAINT, [(x, y, z) for z, e in ((2.72, 0), (3.02, .22)) for x, y in ((.82+e, y0+e), (2.98-e, y0+e), (2.98-e, y1-e), (.82+e, y1-e))])
    tint(.62, GREEN); block(2.98, 3.03, LY-.55, LY+.55, LZ-.55, LZ+.55, PAINT)
    if not far():
        tint(.60, GREEN); [bar(PAINT, (.80, y0-.01, z), (3.0, y0-.01, z), .04, .05) for z in (1.10, 1.98)]; [bar(PAINT, (x, y0-.01, .40), (x, y0-.01, 2.70), .05, .04) for x in (.84, 1.60, 2.96)]; tint(.55); [box(IRON, (.88+.36*i, y0-.02, z), (.05, .04, .05)) for i in range(6) for z in (.55, 2.6)]; tint(.68, GREEN); block(1.75, 2.78, y0-.03, y0, 1.18, 1.88, PAINT)
        for x, z in ((1.95, 2.30), (2.40, 2.30)):
            with lying((x, y0-.02, z), '-Y'): tint(.6); rev(IRON, [(0, .09), (.05, .09), (.05, 0)], 16); bar(IRON, (0, 0, .06), (.16, .16, .10), .03); tint(.7, RED); rev_ball((.17, .17, .11), .035)
        gauge((1.20, y0-.02, 2.35), '-Y', .10)
    for x in (HEAD_X-.26, HEAD_X+.26): tint(.58); g.hexa(IRON, [(x+u*.05, LY+v*w, z) for z, w in ((2.98, .24), (3.70, .10)) for u, v in SQUARE])
    # The tailstock.
    x0, x1 = 10.30, 11.45; tint(.74, GREEN); g.hexa(PAINT, [(x, LY+u*w, z) for z, w in ((1.10, .74), (1.55, .42)) for x, u in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))]); block(x0, x1, LY-.40, LY+.40, 1.55, 2.30, PAINT); tint(.62, GREEN); block(x0-.03, x0+.05, LY-.43, LY+.43, 1.52, 2.33, PAINT); block(x1-.05, x1+.03, LY-.43, LY+.43, 1.52, 2.33, PAINT); tint(.85, BRIGHT); rod((0, LY, LZ), 'X', .16, 10.05, 10.32, ALLOY); tint(.6); rod((0, LY, LZ), 'X', .06, 11.45, 11.86, IRON)
    with lying((11.78, LY, LZ), 'X'): tint(.72, RED); handwheel(.36, 5, PAINT, .03)
    far() or (tint(.6), bar(IRON, (10.75, LY+.1, 2.30), (10.75, LY-.12, 2.62), .04))
def rev_ball(p, r):
    with spot(p): rev(PAINT, [(-r, 0), (-r*.7, r*.7), (0, r), (r*.7, r*.7), (r, 0)], 10)
def overhead():
    for x in POSTS:
        tint(.88); bar(WOOD, (x, SY, T), (x, SY, 5.08), .24); tint(.6); box(IRON, (x, SY, T+.14), (.34, .34, .28)); block(x-.16, x+.16, SY-.24, SY+.24, SZ-.30, SZ-.10, IRON); tint(.52); block(x-.13, x+.13, SY-.17, SY-.12, SZ-.12, SZ+.18, IRON); block(x-.13, x+.13, SY+.12, SY+.17, SZ-.12, SZ+.18, IRON); far() or [box(IRON, (x, SY, z), (.27, .27, .06)) for z in (1.6, 3.4)]
    tint(.82); bar(WOOD, (.62, SY, 5.18), (15.2, SY, 5.18), .20, .20)
def crane():
    """Two arms on the posts carry a beam that runs along them by hand; its hoist takes finished rolls from the lathe to the slats."""
    for x in (POSTS[1], POSTS[2]): tint(.70, RED); ibeam(PAINT, (x, SY-.12, 4.22), (x, 2.0, 4.22), .22, .14); tint(.6); tube(IRON, [(x, SY-.13, 5.02), (x, 2.7, 4.33)], .025, 8); box(IRON, (x, SY-.14, 4.98), (.20, .05, .20)); box(IRON, (x, 2.02, 4.22), (.18, .05, .28)); bar(IRON, (x, SY-.12, 3.55), (x, 4.55, 4.10), .07)
def crane_beam():
    """Drawn from the middle between the arms, at the height of the beam."""
    a = (POSTS[2]-POSTS[1])/2; tint(.70, RED); ibeam(PAINT, (-a-.05, 0, 0), (a+.05, 0, 0), .24, .15); tint(.55); [box(IRON, (s*a, q, .20), (.24, .07, .20)) for s in (-1, 1) for q in (-.12, .12)]
    tint(.55); box(IRON, (0, 0, -.18), (.22, .26, .14)); tint(1., YELLOW); box(PAINT, (0, 0, -.42), (.30, .26, .34)); chain((0, 0, -.58), (0, 0, -.95), .001, .001, (0, 1, 0)); tint(.6); rod((0, 0, -1.0), 'Y', .07, -.05, .05, IRON); tint(.70, RED); bar(PAINT, (-1.15, 0, -1.12), (1.15, 0, -1.12), .09, .14)
    for s in (-1, 1):
        chain((s*1.10, 0, -1.18), (s*1.10, 0, -1.62), .001, .001, (0, 1, 0)); tint(.55); far() or [bar(IRON, (s*1.10, 0, -1.62), (s*1.10, .10, -1.72), .04), bar(IRON, (s*1.10, .10, -1.72), (s*1.10, .02, -1.80), .04)]
def shaper():
    y = COUNTER[1]; tint(.62); block(.30, 4.35, 5.98, 7.42, T, T+.18, IRON); tint(.76, GREEN); g.hexa(PAINT, [(x, y+u*w, z) for z, a, b, w in ((T+.18, 2.05, 4.20, .66), (1.84, 1.95, 4.20, .46)) for x, u in ((a, -1), (b, -1), (b, 1), (a, 1))])
    tint(.66, GREEN); [block(1.95, 4.2, y+s*.41-.05, y+s*.41+.05, 1.84, 1.98, PAINT) for s in (-1, 1)]; far() or [block(2.4, 3.9, y-.665+.02, y-.60, .55, 1.35, PAINT)]
    with lying((3.2, y-.68, 1.0), '-Y'): tint(.70, RED); rev(PAINT, [(0, .10), (.12, .10), (.12, 0)], 14); handwheel(.34, 5, PAINT, .028)
    tint(.70, GREEN); block(.62, 1.52, y-.44, y+.44, .62, 1.06, PAINT); tint(.60); block(1.52, 2.0, y-.34, y+.34, .55, 1.02, IRON); tint(.8, BRIGHT); rod((1.06, y, 0), 'Z', .10, T+.18, .62, ALLOY); tint(.6); far() or [block(.70+.24*i, .74+.24*i, y-.43, y+.43, 1.058, 1.066, BLACK) for i in range(4)]; tint(.80, STEEL_); block(.80, 1.34, y-.30, y+.30, 1.06, 1.26, ALLOY); tint(.65, RED); [block(a, a+.10, y-.10, y+.10, 1.06, 1.25, PAINT) for a in (.68, 1.36)]
    for s in (-1, 1): # brackets that straddle the ram carry the counter shaft
        tint(.62); [block(COUNTER[0]+s*.33-.05, COUNTER[0]+s*.33+.05, y+q*.46-.05, y+q*.46+.05, 1.90, 2.38, IRON) for q in (-1, 1)]; block(COUNTER[0]+s*.33-.05, COUNTER[0]+s*.33+.05, y-.51, y+.51, 2.36, 2.46, IRON); g.hexa(IRON, [(COUNTER[0]+s*.33+u*.05, y+v*w, z) for z, w in ((2.46, .26), (3.05, .10)) for u, v in SQUARE])
    rollers((1.06, 7.18, 1.05), (1.06, 8.43, .86), .62, GREEN, (.35, 1.05)); tint(.85, STEEL_); block(.86, 1.26, 7.55, 7.95, 1.01, 1.20, ALLOY)
def drill():
    x, y, z = TOP; tint(.62); block(13.30, 15.85, 1.72, 3.62, T, T+.26, IRON); tint(.76, GREEN)
    with here(x, y): shell([(T+.26, .33), (2.2, .33)], GREEN, 28, .95, stain=.4); shell([(2.2, .33), (3.85, .33)], GREEN, 28, .95, stain=.4); tint(.6); rev(IRON, [(T+.26, .50), (T+.50, .50), (T+.54, .36)], 28); rev(IRON, [(3.85, .38), (3.92, .38), (3.98, .10), (3.98, 0)], 28); tint(.85, BRIGHT); far() or rev(ALLOY, [(2.30, .345), (2.44, .345)], 28)
    tint(.72, GREEN); rev_at_(x, y, [(2.50, .44), (3.32, .44), (3.32, .30)], PAINT); rev_at_(x, y, [(2.50, .30), (2.50, .44)], PAINT); g.hexa(PAINT, [(a, y+u*w, q) for a, w, lo, hi in ((x-.30, .22, 2.55, 3.25), (13.12, .16, 2.72, 3.10)) for u, q in ((-1, lo), (1, lo), (1, hi), (-1, hi))]); tint(.85, BRIGHT); block(13.15, x-.38, y-.24, y-.16, 2.98, 3.06, ALLOY)
    bx = BIT[0]; tint(.70, RED); block(bx-.26, bx+.26, y-.48, y-.24, 2.30, 3.35, PAINT); tint(.74, GREEN); block(bx-.24, bx+.24, y-.25, y+.24, 2.36, 2.60, PAINT)
    with lying((bx, y-.50, 2.62), '-Y'): tint(.62); handwheel(.27, 6, IRON, .022)
    tint(.6); block(bx-.12, bx+.12, y-.12, y+.12, 3.18, 3.42, IRON); rod((0, y, 3.36), 'X', .035, bx, x-.02, IRON, 8); rod((x, y, 0), 'Z', .06, 3.95, z-.02, IRON, 10); [block(x+s*.17-.035, x+s*.17+.035, y-.10, y+.10, 3.95, z+.10, IRON) for s in (-1, 1)]
    tint(.72, GREEN); block(13.42, 14.48, 2.18, 3.22, T+.26, SEAT, PAINT); tint(.35); far() or [block(13.42, 14.48, q-.02, q+.02, SEAT, SEAT+.004, BLACK) for q in (2.36, 2.70, 3.04)]
    with here(bx, y, SEAT): gearwheel(.44, .16, 0., ALLOY, 26)
    tint(.62); block(13.62, 14.28, 3.22, 3.30, .95, SEAT, IRON); rollers((bx, 3.28, 1.055), (bx, 3.90, 1.02), .60, GREEN, (.2,))
def engine():
    x0, x1 = 10.55, 15.25; tint(.60); [block(10.25, x1, EY+s*.84-.12, EY+s*.84+.12, T, T+.26, RUST) for s in (-1, 1)]; tint(.70, GREEN); block(x0, x1, EY-.94, EY+.94, T+.26, .66, PAINT); tint(.30); block(x0+.1, x1-.1, EY-.70, EY+.70, .655, .665, BLACK)
    for x in [x0+.10]+[(a+b)/2 for a, b in zip(CYL, CYL[1:])]+[x1-.10]: # bearings between the cranks, open so that these can be seen
        tint(.74, GREEN); g.hexa(PAINT, [(x+u*.10, EY+v*w, z) for z, w in ((.66, .60), (1.40, .24)) for u, v in SQUARE]); tint(.62, GREEN); block(x-.10, x+.10, EY-.24, EY+.24, 1.40, 1.66, PAINT); [bar(PAINT, (x, EY+s*.72, .66), (x, EY+s*.56, 2.12), .16, .20) for s in (-1, 1)]
    for s in (-1, 1): tint(.74, GREEN); block(x0, x1, EY+s*.50-.28, EY+s*.50+.28, 2.10, 2.36, PAINT)
    tint(.70, GREEN); [block(a, b, EY-.24, EY+.24, 2.10, 2.36, PAINT) for a, b in zip([x0]+[c+.24 for c in CYL], [c-.24 for c in CYL]+[x1])]
    for i, x in enumerate(CYL):
        with here(x, EY):
            tint(.72, STEEL_); rev(ALLOY, [(2.36, .32), (3.30, .32)], 26); far() or [rev(ALLOY, [(z-.018, .32), (z-.018, .42), (z+.018, .42), (z+.018, .32)], 26) for z in [2.45+.115*k for k in range(8)]]; tint(.72, RED); rev(PAINT, [(3.30, .30), (3.30, .43), (3.50, .43), (3.56, .36), (3.56, 0)], 26); tint(.55); near() and bolts(3.58, .30, 6, .05)
        for q in (-.15, .15): tint(.85, BRIGHT); far() or rod((x+q, EY-.52, 0), 'Z', .022, 2.36, 3.74, ALLOY, 8); tint(.6); bar(IRON, (x+q, EY-.55, 3.76), (x+q, EY+.14, 3.76), .05, .07); rod((x+q, EY-.14, 0), 'Z', .035, 3.56, 3.74, IRON, 8); tint(.8, 'b08a4a'); rod((x+q, EY+.10, 0), 'Z', .06, 3.56, 3.73, ALLOY, 10)
        tint(.62); tube(RUST, [(x, EY+.38, 3.12), (x, EY+.72, 3.12)], .09, 10); far() or tube(ZINC, [(x, EY-.38, 2.85), (x, EY-.62, 2.85), (x, EY-.62, 2.62)], .04, 8, .06)
    tint(.66); tube(RUST, [(CYL[0]-.25, EY+.72, 3.12), (15.0, EY+.72, 3.12)], .14, 14); tint(.62); tube(RUST, [(14.98, EY+.72, 3.12), (14.98, EY+.72, 5.30)], .13, 14); rod((14.98, EY+.72, 0), 'Z', .19, 3.75, 4.55, RUST, 18); tint(.7); tube(ZINC, [(CYL[0]-.2, EY-.62, 2.60), (CYL[3]+.2, EY-.62, 2.60)], .05, 8)
    # The radiator, with a fan on the end of the crankshaft.
    a, b = 15.52, 15.74; tint(.35); block(a+.04, b-.04, EY-.86, EY+.86, .62, 2.62, BLACK); tint(.70, GREEN); [block(a, b, EY-.92, EY+.92, z, z+w, PAINT) for z, w in ((.42, .22), (2.60, .30))]; [block(a, b, EY+s*.89-.05, EY+s*.89+.05, .6, 2.65, PAINT) for s in (-1, 1)]; tint(.6); [block(a+.02, b-.02, EY+s*.8-.07, EY+s*.8+.07, T, .42, IRON) for s in (-1, 1)]
    tint(.72); far() or [block(q, q+.012, EY-.84, EY+.84, .70+.115*k, .715+.115*k, ZINC) for k in range(17) for q in (a+.02, b-.02)]
    tint(.45); far() or [tube(BLACK, [(a+.10, EY-.62, 2.88), (a+.10, EY-.62, 3.05), (15.15, EY-.62, 3.05), (15.15, EY-.62, 2.60), (CYL[3]+.18, EY-.62, 2.60)], .055, 10, .10)]
def waste_():
    # The scraper: an open channel whose blades drag the shavings north and up.
    x0, x1, a, b = 12.22, 12.98, 1.45, 4.74; f = lambda y: .26+(.68-.26)*(y-a)/(b-a); tint(.70)
    g.hexa(RUST, [(x, y, f(y)+d) for d in (-.04, 0) for x, y in ((x0, a), (x1, a), (x1, b), (x0, b))]); [g.hexa(RUST, [(x+u*.02, y, f(y)+d) for d in (-.04, .17) for u, y in ((-1, a), (1, a), (1, b), (-1, b))]) for x in (x0, x1)]; block(x0, x1, a-.02, a+.02, T, .46, RUST); tint(.62); [bar(RUST, (x, y, T), (x, y, f(y)), .06) for x in (x0, x1) for y in (2.9, 4.45)]
    tint(.55); far() or [g.hexa(IRON, [(x, y+u, f(y)+d) for d in (.0, .09) for x, u in ((x0+.03, -.012), (x1-.03, -.012), (x1-.03, .012), (x0+.03, .012))]) for y in [a+.2+.40*i for i in range(8)]]
    e = random.Random(6)
    for i in range(70 if near() else 20 if not far() else 0): y = e.uniform(a+.1, b-.1); shavings(x0+.12, x1-.12, y-.03, y+.03, f(y)+.01, 3, i, .06)
    trough(12.15, curls=60, open_to=13.02); tint(.60); block(11.98, 12.24, LY-.40, LY+.40, .26, .34, RUST)
def yard():
    rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, RED, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7), RUST)
    for i, (y, z) in enumerate(((8.76, 0), (9.06, 0), (8.91, 1))): tint(.80-.05*i, STEEL_); rod((0, y, TOP_Z+.14+.25*z), 'X', .14, 1.75+.12*i, 4.85+.1*i, ALLOY, 18)
    for x in (9.9, 11.2):
        with here(x, LINE, TOP_Z+.005): gearwheel(.46, .20, 0., ALLOY, 26)
    for i in range(4): tint(.88, BRIGHT); rod((12.75+.42*i, LINE, TOP_Z+.12), 'Y', .115, -.38, .38, ALLOY, 16)
    slats(*SLAT); [roll_(5.35, 8.45, y, TOP_Z+.40, .40) for y in (5.35, 7.45)]; tint(.75); far() or [block(x-.07, x+.07, y+s*.36-.10, y+s*.36+.10, TOP_Z, TOP_Z+.12, WOOD) for y in (5.35, 7.45) for x in (6.2, 7.6) for s in (-1, 1)]
    rollers((14.35, 4.18, 1.02), (8.72, 4.18, .84), .56, GREEN, (.15, 1.95, 3.7, 5.3)); fall = lambda x: .84+(1.02-.84)*(x-8.72)/(14.35-8.72)
    for x in (10.1, 11.4):
        with here(x, 4.18, fall(x)+.02): gearwheel(.25, .12, 0., ALLOY, 20)
    # A bench with finished parts, bars in a cradle, tool chests, cans.
    planks(8.4, 11.2, .28, 1.02, .92, 'x', .20, .07, WOOD, 8); tint(.62); [bar(RUST, (x, y, T), (x, y, .89), .08) for x in (8.52, 11.08) for y in (.36, .94)]; [bar(RUST, (8.52, y, .35), (11.08, y, .35), .06) for y in (.36, .94)]
    for i, (x, y, r, h) in enumerate(((8.7, .50, .15, .12), (8.72, .82, .12, .20), (9.1, .66, .17, .10), (9.5, .48, .10, .28), (9.52, .82, .12, .16), (9.9, .62, .15, .22), (10.3, .80, .10, .30), (10.32, .48, .13, .14), (10.75, .66, .14, .24))):
        with here(x, y, .955): tint(.92, BRIGHT); rev(ALLOY, [(0, 0), (0, r), (h, r), (h, r*.5), (h*.6, r*.5), (h*.6, 0)], 18)
    tint(.70); far() or [block(9.0+.7*i, 9.55+.7*i, .42, .88, T, .52, WOOD) for i in range(3)]
    bars(13.35, 15.75, .92, 4, 2, .13, T+.22)
    for x, w, h in ((.32, .72, 1.45), (1.12, .80, 1.10), (2.0, .62, 1.30)):
        tint(.66, GREEN); block(x, x+w, .42, 1.02, T, T+h, PAINT); tint(.52, GREEN); far() or [block(x+.05, x+w-.05, .405, .42, T+.08+(h-.12)*i/4, T+.02+(h-.12)*(i+1)/4, PAINT) for i in range(4)]; tint(.6); near() and [block(x+w/2-.07, x+w/2+.07, .385, .405, T+.02+(h-.12)*(i+.5)/4, T+.05+(h-.12)*(i+.5)/4, IRON) for i in range(4)]
    barrel(.55, 4.35, GREEN, T); barrel(1.25, 4.55, RED, T)
def belts():
    belt((HEAD_X, SY, SZ), .45, (HEAD_X, LY, 3.6), .42, 'X', .15); belt((COUNTER[0], SY, SZ), .32, COUNTER, .42, 'X', .13); belt((ENGINE_X, SY, SZ), .50, (ENGINE_X, EY, EZ), .62, 'X', .18); belt((TOP[0], SY, SZ), .28, TOP, .24, 'X', .12)


# ------------------------------------------------------------------ what closes in the drill's corner
DK = '46524c'; TX, TY, TZ = TOP
def belt_guard():
    """A flat riveted case round the drill's belt, with a mesh window; it hangs from the last post and stands on the column."""
    x0,x1=15.09,15.47; (ya,za),(yb,zb)=(SY,SZ),(TY,TZ); L=math.hypot(ya-yb,za-zb); d=((ya-yb)/L,(za-zb)/L); n=(-d[1],d[0]); ra,rb=.40,.36; pts=[]
    for (cy,cz),r,t0 in (((ya,za),ra,-1),((yb,zb),rb,1)):
        base=math.atan2(n[1],n[0]); k=5
        for i in range(k+1): t=base+(-math.pi*i/k if t0<0 else math.pi-math.pi*i/k) ; pts.append((cy+r*math.cos(t),cz+r*math.sin(t)))
    hulk(pts,x0,x1,'X',GREEN,.98,.05,PAINT,.82,(9.,9.,.22,.6),seed=4)
    # slots through which one sees the belt, front face (west)
    for s in (-1,1):
        for i in range(7 if not far() else 0):
            t=.42+.36*i; c=(yb+d[0]*t+n[0]*.13*s,zb+d[1]*t+n[1]*.13*s); q=[(c[0]+d[0]*u*.13+n[0]*w*.035,c[1]+d[1]*u*.13+n[1]*w*.035) for u,w in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for x,o in ((x0-.004,-1),(x1+.004,1)): tint(.15); f=[V((x,y,z)) for y,z in q]; faces(BLACK,f,[(0,1,2,3),(3,2,1,0)])
    tint(.6); bar(IRON,(14.98,SY,4.35),(15.2,SY-.25,4.42),.07); [bar(IRON,(x,TY+.02,3.86),(x,TY+.02,4.0),.08) for x in (15.12,15.42)]
def column_case():
    """Gears and the lift of the drill's arm, cased in round the column's foot."""
    x0,x1,y0,y1=14.62,15.86,1.96,3.44; hulk([(x0,.41),(x1,.41),(x1,1.95),(x1-.22,2.30),(x0+.22,2.30),(x0,1.95)],y0,y1,'Y',GREEN,1.,.10,PAINT,.82,(1.2,.9,.24,.8),seed=8); hulk([(x0-.05,.41),(x1+.03,.41),(x1+.03,.62),(x0-.05,.62)],y0-.05,y1+.05,'Y',DK,.95,.03,PAINT)
    tint(.62,DK); [block(x0-.03,x1+.03,y0-.03,y1+.03,z,z+.07,PAINT) for z in (1.90,)]
    cover('-y',y0,14.78,15.32,.72,1.62,GREEN,.92,PAINT); louvres('-y',y0,15.40,15.76,.80,1.55,DK,.5); cover('x',x1,2.15,3.25,.72,1.7,GREEN,.92,PAINT)
    with here(TX,TY): tint(.6); rev(IRON,[(2.28,.37),(2.28,.50),(2.38,.50),(2.42,.36)],26); bolts(2.385,.45,8,.045)
    gauge((14.95,y0-.02,1.76),'-Y',.08); tint(.7,RED)
    with lying((15.60,y0-.06,1.74),'-Y'): handwheel(.13,4,PAINT,.018)
    for x in (14.75,): tint(.5); far() or tube(BLACK,[(x,y1-.1,2.25),(x,y1-.1,2.62),(14.45,2.96,2.72)],.035,8,.1)
def booth():
    """A guard round the drill's table: glass in a steel frame to the south, louvred sheet to the west, the side to the rollers hung with strips."""
    x0,x1,y0,y1,z0,z1=13.30,14.60,2.02,3.34,1.06,2.14; tint(.98,GREEN); hulk([(x0,.41),(x1,.41),(x1,1.06),(x0,1.06)],y0,y1,'Y',GREEN,.96,.05,PAINT,.84,(9.,9.,.22,.6),seed=2)
    tint(.80,DK); [bar(PAINT,(x,y,1.0),(x,y,z1),.08) for x in (x0+.04,x1-.04) for y in (y0+.04,y1-.04)]; [bar(PAINT,(x0,y,z),(x1,y,z),.08) for y in (y0+.04,y1-.04) for z in (z1,)]; [bar(PAINT,(x,y0,z1),(x,y1,z1),.08) for x in (x0+.04,x1-.04)]; bar(PAINT,(x0,y0+.04,1.10),(x1,y0+.04,1.10),.08); bar(PAINT,((x0+x1)/2,y0+.04,1.06),((x0+x1)/2,y0+.04,z1),.05)
    pane([(x0+.05,y0+.03,1.12),(x1-.05,y0+.03,1.12),(x1-.05,y0+.03,z1),(x0+.05,y0+.03,z1)])
    pane([(x0+.03,y1-.05,1.52),(x0+.03,y0+.05,1.52),(x0+.03,y0+.05,z1),(x0+.03,y1-.05,z1)]); tint(.92,GREEN); block(x0+.01,x0+.05,y0+.06,y1-.06,1.06,1.52,PAINT); louvres('-x',x0+.01,y0+.14,y1-.14,1.12,1.46,DK,.5)
    tint(.28); far() or [block(x0+.10+.155*i,x0+.24+.155*i,y1-.03,y1-.015,1.30,z1-.04,BLACK) for i in range(8)]
    tint(.55); far() or [box(IRON,(x,y0-.005,z),(.05,.05,.16)) for x in (x0+.04,) for z in (1.35,1.9)]; tint(.72,RED); far() or bar(PAINT,(x1-.12,y0-.03,1.5),(x1-.12,y0-.03,1.78),.035)
def chip_lids():
    """Sheet lids over the scraper's channel, the last one thrown open."""
    x0,x1,a,c=12.16,13.04,1.45,3.62; f=lambda y:.26+(.68-.26)*(y-1.45)/3.29; n=3
    for i in range(n):
        p,q=a+(c-a)*i/n,a+(c-a)*(i+1)/n; z=lambda y:f(y)+.19
        if i==0: tint(.80,GREEN); continue
        tint(1.,GREEN); plated([(x,y,z(y)+h) for h,e in ((0,0),(.20,.16)) for x,y in ((x0+e,p+.01),(x1-e,p+.01),(x1-e,q-.01),(x0+e,q-.01))],.02,PAINT); tint(.6); far() or [block(x0+.36,x0+.52,(p+q)/2-.02,(p+q)/2+.02,z(q)+.18,z(q)+.26,IRON)]
def fixed():
    spots = [near_to((-1.2, 2.3-5), 3.4), near_to((3., 2.35-5), 3.), near_to((4.9, 1.7), 2.8), near_to((-5.4, 1.7), 2.2), near_to((6.2, 2.7-5), 2.)]
    slab(T, lambda x, y: .58*max(f(x, y) for f in spots), 9)
    with placed(PLOT_AT): lathe(); overhead(); crane(); shaper(); drill(); engine(); waste_(); yard(); belts(); belt_guard(); column_case(); booth(); chip_lids(); shavings(5.6, 8.4, .75, 1.15, T, 40, 4, .07); shavings(1.4, 2.6, 5.7, 5.95, T, 10, 5, .05)
def rev_at_(x, y, rings, m, n=28):
    with here(x, y): rev(m, rings, n)


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutShaft', None, at(0., SY, SZ), shaft), ('CutHead', None, at(HEAD_X, LY, 3.6), head_pulley), ('CutCounter', None, at(*COUNTER), counter), ('CutTop', None, at(*TOP), top_pulley),
    ('CutChuck', None, at(0., LY, LZ), chuck), ('CutSaddle', None, at(5.35, 0.), saddle), ('CutRam', None, at(0., 0.), ram), ('CutDrill', None, at(*BIT), bit), ('CutCrank', None, at(0., EY, EZ), crank), ('CutFan', None, at(15.36, EY, EZ), fan), ('CutCrane', None, at((POSTS[1]+POSTS[2])/2, 4.45, 3.98), crane_beam)] + \
    [(f'CutRod{i}', None, at(x, EY, EZ+s*THROW), con_rod) for i, (x, s) in enumerate(zip(CYL, (1, -1, -1, 1)))]

if __name__ == '__main__': build(PARTS, 'machine_tool_g2', 5.4, shop.MARKS)
