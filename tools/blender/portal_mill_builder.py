"""Machine Tool G3 on its 16 x 10 m plot: a great portal milling machine, turned by one large enclosed motor. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/portal_mill_builder.py -- --output assets/buildings/cutter

How it works. Steel blocks come in on the rollers along the back edge. At the west end a side conveyor climbs from that line to the height of the
table and hands them over; the table runs east under the portal, where two heads on the cross rail cut the tops and a third on the front column
cuts the sides. At the east end finished blocks roll off the table on to a second side conveyor, which falls back to the line. The motor stands along the
front and drives the gear train in the foot of the front column. Chips fall to the east end of the bed and leave on a belt that passes below the side
conveyor, in the middle of the east edge. The oil mist goes to a filter that stands on this side of the goods line and drains into a drum.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_tool_kit import *

BLUE_, RAIL, HEADS = '4a6371', '40525e', PEARL
C, PX = 4.6, 7.6                       # the bed's middle line, and the portal
BED = (1.60, 13.45); TABLE = 1.22      # the bed's ends, the table's top
HX = PX-1.95; TALL = .70               # the line of the two heads; how high the blocks are
ROWS = (C-1.0, C+1.0)
FACE_, END_ = (HX, ROWS[0], TABLE+TALL+.004), (HX, ROWS[1], TABLE+TALL+.004)
SIDE = (6.36, 0., 1.82)
MY, MZ = 1.30, 1.55                    # the motor's axis
IN_X, OUT_X = .78, 15.15               # the side conveyors


def table():
    """Drawn from its middle; y as in the plot. Four engine blocks are clamped on it."""
    L = 3.0; tint(.58, STEEL_); block(-L, L, C-2.05, C+2.05, .86, TABLE, ALLOY); tint(.45); block(-L-.01, L+.01, C-1.9, C+1.9, .90, 1.02, COAT)
    if not far(): tint(.22); [block(-L-.004, L+.004, C+q-.035, C+q+.035, TABLE-.03, TABLE+.003, BLACK) for q in (-1.8, -1.4, -.6, -.2, .2, .6, 1.4, 1.8)]
    for x in (-1.12, 1.12):
        for y in ROWS:
            with here(x, y, TABLE): casting(1.45, 1.05, TALL)
            for s in (-1, 1):
                for u in (-.50, .50): tint(.85, REDP); block(x+u-.09, x+u+.09, y+s*.70-.08, y+s*.70+.08, TABLE, TABLE+.20, COAT); far() or block(x+u-.05, x+u+.05, min(y+s*.52, y+s*.74), max(y+s*.52, y+s*.74), TABLE+.16, TABLE+.23, COAT)
def face_mill(): mill(.60, .20, 12); tint(.7, STEEL); rev(ALLOY, [(.30, .20), (.62, .20)], 20)
def end_mill(): fluted(.24, .55); tint(.7, STEEL); rev(ALLOY, [(.55, .13), (.60, .22), (.80, .22)], 20)
def side_mill():
    """Turns about Y; its teeth touch the near row of blocks."""
    with placed(AXIS['Y']): y = ROWS[0]-.525-.012; tint(.85, BRIGHT); rev(ALLOY, [(2.20, .10), (y-.16, .10), (y-.16, .34), (y, .34), (y, 0)], 30); tint(.95, 'c08a35'); far() or [box(ALLOY, (.34*math.cos(t), .34*math.sin(t), y-.08), (.07, .06, .17), t) for t in (math.tau*i/12 for i in range(12))]


JOIN = 6.10                            # where the beam is bolted to the pillars
def portal():
    """Two pillars and a beam of the same section, bolted together, with braces in the corners."""
    X0, X1 = PX-.90, PX+1.05
    for s in (-1, 1):
        y = C+s*3.05; y0, y1 = y-.60, y+.60; tint(.80, DARK); plated([(PX+a, y+b, z) for z, e in ((T, .12), (.62, 0)) for a, b in ((-1.10-e, -.72-e*.5), (1.24+e, -.72-e*.5), (1.24+e, .72+e*.5), (-1.10-e, .72+e*.5))])
        tint(.98, BLUE_); plated([(x, q, z) for z in (.62, JOIN) for x, q in ((X0, y0), (X1, y0), (X1, y1), (X0, y1))], .05); joint(X0, X1, y0, y1, JOIN, BLUE_)
        # A brace from the pillar's inner side to the beam.
        i = y-s*.60; tint(.90, BLUE_); plated([(x, q, z) for z, d in ((JOIN-.85, .04), (JOIN+.02, .95)) for x, q in ((PX-.52, i+s*.05), (PX+.68, i+s*.05), (PX+.68, i-s*d), (PX-.52, i-s*d))])
        # The slides on a dark bed, and the screw between them.
        tint(.60, RAIL); block(X0-.03, X0+.01, y0+.06, y1-.06, .92, JOIN-.14, COAT); tint(.95, BRIGHT); [block(X0-.10, X0-.02, y+q*.40-.09, y+q*.40+.09, .95, JOIN-.16, ALLOY) for q in (-1, 1)]; tint(.80, STEEL); rod((PX-1.0, y, 0), 'Z', .07, 2.8, 7.15, ALLOY, 12); far() or [tint(.55) or rod((PX-1.0, y, 0), 'Z', .078, 4.95+.09*i, 4.98+.09*i, IRON, 10) for i in range(24 if near() else 0)]
        tint(.96, HEADS); block(PX-1.42, PX-.62, y-.36, y+.36, 7.10, 7.62, COAT); tint(.55, HEADS); far() or box(COAT, (PX-1.02, y, 7.63), (.56, .48, .02))
        # Covers over what is inside: on the outer side, on the back, and a vent at the foot.
        for z0, z1 in ((2.55, 4.05), (4.25, 5.75)): cover('y' if s > 0 else '-y', y0 if s < 0 else y1, X0+.28, X1-.28, z0, z1, BLUE_, 1.05); cover('x', X1, y0+.20, y1-.20, z0, z1, BLUE_, 1.05)
        louvres('y' if s > 0 else '-y', y0 if s < 0 else y1, X0+.42, X1-.42, 1.55, 2.25, BLUE_); cover('x', X1, y0+.20, y1-.20, .95, 2.35, BLUE_, 1.05)
        tint(.40, '8a9096'); near() and [box(ALLOY, (PX-.85+.42*i, y+q*.80, .50), (.08, .05, .08)) for i in range(5) for q in (-1, 1)]
    y0, y1 = C-3.65, C+3.65; tint(.98, BLUE_); plated([(x, y, z) for z, e in ((JOIN, 0), (6.92, 0)) for x, y in ((X0, y0), (X1, y0), (X1, y1), (X0, y1))], .05, None, .84, .96); plated([(x, y, z) for z, e in ((6.90, 0), (7.28, .30)) for x, y in ((X0+e, y0+e*.6), (X1-e, y0+e*.6), (X1-e, y1-e*.6), (X0+e, y1-e*.6))], .04, None, .96, 1.02)
    for i in range(3): u = C-2.25+1.55*i; cover('-x', X0, u, u+1.40, 6.30, 6.82, BLUE_, 1.05); i or cover('x', X1, u, u+1.40, 6.30, 6.82, BLUE_, 1.05); cover('z', 7.28, X0+.42, X1-.42, u, u+1.40, BLUE_, .92)
    # On the back, one box for the drives takes the place of two covers; it stands 20 cm out (owner).
    u0, u1 = C-.70, C+2.25; tint(.98, BLUE_); plated([(x, y, z) for z, e in ((6.24, .06), (6.88, 0)) for x, y in ((X1-.02, u0), (X1+.20-e, u0), (X1+.20-e, u1), (X1-.02, u1))], .035); cover('x', X1+.17, u0+.12, u0+1.62, 6.36, 6.78, BLUE_, 1.05, out=.03); louvres('x', X1+.17, u0+1.80, u1-.16, 6.38, 6.76, BLUE_); [far() or tube(BLACK, [(X1+.10, y, 6.27), (X1+.10, y, 5.98), (X1-.22, y, 5.98), (X1-.22, y, 6.13)], .028, 8, .08) for y in (u0+.35, u0+.50)]
    for y, f in ((y0, '-y'), (y1, 'y')): cover(f, y, X0+.32, X1-.32, 6.28, 6.84, HEADS, .92)
    for y in (C-2.85, C+2.85): tint(.95, SAFETY); far() or tube(COAT, [(PX-.10, y, 7.26), (PX-.10, y, 7.42), (PX+.25, y, 7.42), (PX+.25, y, 7.26)], .035, 8, .08)   # eyes to lift it by
    # The cross rail, which screws raise and lower.
    x0, x1 = PX-1.55, PX-.97; tint(.90, RAIL); block(x0+.05, x1, C-3.72, C+3.72, 3.72, 4.85, COAT); tint(.85, BRIGHT); [block(x0, x0+.06, C-3.6, C+3.6, z, z+.15, ALLOY) for z in (3.86, 4.55)]; tint(.75, STEEL); far() or rod((x0+.02, 0, 4.28), 'Y', .045, C-3.55, C+3.55, ALLOY, 10); tint(.92, HEADS); far() or [block(x0+.02, x1, C+s*3.80-.10, C+s*3.80+.10, 4.05, 4.52, COAT) for s in (-1, 1)]
    for y, low in ((ROWS[0], 2.54), (ROWS[1], 2.72)):
        tint(.70, DARK); block(x0-.10, x0, y-.52, y+.52, 3.62, 4.95, COAT); tint(1., HEADS); block(HX-.38, x0-.08, y-.43, y+.43, low+.32, 5.45, COAT); cover('-x', HX-.38, y-.33, y+.33, low+.46, 3.92, HEADS, .97); cover('-x', HX-.38, y-.33, y+.33, 4.06, 4.98, HEADS, .97); louvres('-x', HX-.38, y-.28, y+.28, 5.08, 5.34, HEADS); [cover(f, q, HX-.28, x0-.20, 3.5, 5.2, HEADS, .97) for f, q in (('-y', y-.43), ('y', y+.43))]; tint(.60, DARK); block(HX-.30, x0-.12, y-.34, y+.34, low+.20, low+.33, COAT); tint(.6, STEEL); rod((HX, y, 0), 'Z', .27, low, low+.22, ALLOY, 24)
        with here(HX, y, 5.45): motor(.30, .78, BLUE_)
        if not far(): tint(.80, HEADS); tint(1., SAFETY); box(COAT, (HX-.406, y, 4.68), (.008, .32, .12))
    # The head on the front column cuts the sides of the near blocks.
    y = C-3.05; tint(.70, DARK); block(PX-1.02, PX-.96, y-.50, y+.50, 1.35, 2.35, COAT); tint(.96, HEADS); block(SIDE[0]-.32, PX-1.0, y-.42, y+.62, 1.44, 2.22, COAT); tint(.6, STEEL); rod((SIDE[0], 0, SIDE[2]), 'Y', .22, y+.62, y+.70, ALLOY, 20)
    with lying((SIDE[0], y-.42, SIDE[2]), '-Y'): motor(.22, .44, BLUE_)
    # Cables in jointed carriers, from the top of the portal to the cross rail and the heads.
    for s in (-1, 1): y = C+s*2.45; r = .42; cable_chain([(PX-.35, y, 7.33)]+[(PX-.80-r*math.sin(t), y, 7.33-r+.02+r*math.cos(t)) for t in (math.pi*i/8 for i in range(5))]+[(PX-1.22, y, 5.35), (PX-1.22, y, 4.88)], .18, .08)
def bed_():
    x0, x1 = BED; tint(.80, RAIL); block(x0, x1, C-2.18, C+2.18, T, .70, COAT); [cover('-y', C-2.18, x0+.70+1.2*i, x0+1.70+1.2*i, .36, .64, RAIL, .95, screws=False) for i in range(9)]; tint(.66, RAIL); block(x0-.04, x1+.04, C-2.24, C+2.24, T, .30, COAT); tint(.35); block(x0+.05, x1-.05, C-1.30, C+1.30, .70, .705, BLACK)
    for s in (-1, 1): tint(.85, BRIGHT); block(x0, x1, C+s*1.66-.20, C+s*1.66+.20, .70, .855, ALLOY); far() or [(tint(.66, RAIL), block(x-.05, x+.05, min(C+s*2.18, C+s*2.22), max(C+s*2.18, C+s*2.22), .30, .68, COAT)) for x in (x0+.6+1.2*i for i in range(10))]
    tint(.75, STEEL); far() or rod((0, C, .78), 'X', .06, x0+.1, x1-.1, ALLOY, 10); shavings(3.4, 12.8, C-1.2, C-.2, .705, 40, 4, .05); shavings(3.4, 12.8, C+.2, C+1.2, .705, 40, 9, .05)
    tint(.90, RAIL); block(x0-.10, x0, C-1.5, C+1.5, .72, 1.16, COAT)
def lines():
    rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, RAIL, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7), COAT, .33, ALLOY, .19, .06)
    tint(1., SAFETY); far() or [block(x-.04, x+.04, LINE+s*.55-.05, LINE+s*.55+.05, .62, .83, COAT) for x in (.05, 15.95) for s in (-1, 1)]
    for i, x in enumerate((2.0, 3.55, 5.1)): steel_block(x, x+1.25, LINE-.42, LINE+.42, TOP_Z, .66, .75-.08*i)
    for x in (9.9, 11.15):
        with here(x, LINE, TOP_Z+.005): gearwheel(.47, .24, 0., ALLOY, 26)
    with here(12.75, LINE, TOP_Z): casting(1.35, .86, .62)
    # The side conveyors. Pushers move the blocks across the corners.
    rollers((IN_X, 8.42, .84), (IN_X, 2.65, TABLE), 1.05, RAIL, (.35, 2.1, 3.9, 5.5), COAT, .33, ALLOY, .19, .06); fall = lambda y: .84+(TABLE-.84)*(8.42-y)/(8.42-2.65)
    for y in (6.75, 4.95): g_block(IN_X, y, fall)
    rollers((OUT_X, 2.95, TABLE), (OUT_X, 8.42, .84), 1.05, RAIL, (.30, 1.30, 2.75, 4.0, 5.2), COAT, .33, ALLOY, .19, .06); down = lambda y: TABLE+(.84-TABLE)*(y-2.95)/(8.42-2.95)
    slope = math.atan2(.84-TABLE, 8.42-2.95)
    with placed(Matrix.Translation(V((OUT_X, 6.35, down(6.35)))) @ Matrix.Rotation(slope, 4, 'X') @ Matrix.Rotation(math.pi/2, 4, 'Z')): casting(1.35, .95, .62)
    for y in ROWS: rollers((BED[1]+.06, y, TABLE), (OUT_X-.62, y, TABLE), 1.15, RAIL, (.85,) if y > C else (.12, .85), COAT, .33, ALLOY, .19, .06)
    for x, y0, y1, top in ((IN_X, 2.16, 2.58, TABLE),): tint(.88, DARK); block(x-.55, x+.55, y0, y1, T, top+.30, COAT); tint(1., SAFETY); far() or block(x-.55, x+.55, y1-.005, y1+.008, top+.14, top+.26, COAT)
    tint(.88, DARK); block(OUT_X-.55, OUT_X+.55, 2.50, 2.88, T, TABLE+.30, COAT)
def g_block(x, y, h):
    tint(.68, '6e6a68'); g.hexa(ALLOY, [(x+u*.42, y+v*.55, h(y+v*.55)+z) for z in (.004, .66) for u, v in SQUARE])
def motor_set():
    tint(.72, DARK); block(9.45, 15.45, .30, 2.28, T, .42, COAT)
    # The gearbox, its corners cut, and the shaft into the foot of the column.
    q = [(y, z) for y, z in ((.42, .42), (.42, 2.05), (.68, 2.38), (1.92, 2.38), (2.18, 2.05), (2.18, .42))]; tint(.92, BLUE_); faces(COAT, [(x, y, z) for x in (9.75, 11.10) for y, z in q], [(i, 6+i, 6+(i+1) % 6, (i+1) % 6) for i in range(6)]+[tuple(range(6)), tuple(reversed(range(6, 12)))])
    if not far(): tint(.74, BLUE_); [bar(COAT, (x, .41, .45), (x, .41, 2.03), .05, .03) for x in (9.80, 11.05)]; tint(.40, '8a9096'); near() and [box(ALLOY, (9.90+.21*i, .405, z), (.05, .03, .05)) for i in range(6) for z in (.60, 1.90)]; tint(.80, BLUE_); block(10.1, 10.75, 1.0, 1.6, 2.38, 2.42, COAT)
    with lying((8.82, MY, MZ), 'X'): tint(.75, STEEL); rev(ALLOY, [(0, .16), (.95, .16)], 20); tint(.85, 'c08a35'); rev(ALLOY, [(.34, .16), (.34, .29), (.44, .29), (.44, .20), (.50, .20), (.50, .29), (.60, .29), (.60, .16)], 24)
    # The motor: ribbed, closed, 2 m across.
    with lying((11.10, MY, MZ), 'X'):
        tint(.35); rev(BLACK, [(0, .55), (.34, .55)], 30); tint(.88, BLUE_); rev(COAT, [(.32, .5), (.32, 1.06), (.50, 1.06), (.50, .98)], 48); tint(.90, HEADS); rev(COAT, [(.50, .97), (3.10, .97)], 48); k = 40 if near() else 20 if not far() else 0
        for i in range(k): t = math.tau*(i+.5)/k; tint(.97 if i % 2 else .90, HEADS); bar(COAT, (1.005*math.cos(t), 1.005*math.sin(t), .52), (1.005*math.cos(t), 1.005*math.sin(t), 3.08), .045, .10)
        tint(.88, BLUE_); rev(COAT, [(3.08, .9), (3.08, 1.07), (3.28, 1.07), (3.28, .98)], 48); tint(.95, HEADS); rev(COAT, [(3.28, 1.02), (3.80, 1.02), (3.93, .92), (3.96, .82)], 48); tint(.25); rev(BLACK, [(3.94, .84), (3.94, 0)], 40); tint(.6, STEEL); far() or [rev(ALLOY, [(3.94, r), (3.965, r), (3.965, r+.025), (3.94, r+.025)], 32) for r in (.2, .4, .6, .78)]; tint(.40, '8a9096'); near() and [box(ALLOY, (1.02*math.cos(t), 1.02*math.sin(t), .31), (.07, .07, .04), t) for t in (math.tau*i/12 for i in range(12))]
    for x in (12.05, 13.75): tint(.88, BLUE_); g.hexa(COAT, [(x+u*.20, MY+v*w, z) for z, w in ((.42, .86), (.80, .66)) for u, v in SQUARE])
    tint(.94, BLUE_); block(12.40, 13.35, MY-.38, MY+.38, 2.50, 2.98, COAT); tint(.75, BLUE_); block(12.36, 13.39, MY-.42, MY+.42, 2.96, 3.03, COAT); tint(1., SAFETY); far() or block(12.72, 13.02, MY-.386, MY-.378, 2.62, 2.86, COAT)
    tint(.4); far() or tube(BLACK, [(12.60, MY-.38, 2.72), (12.60, MY-.62, 2.72), (11.32, .22, 2.0), (11.32, .22, T+.06)], .05, 8, .15)
def front():
    lockers(.45, 3.60, .38, 1.38, 2.45, 3, HEADS)
    # The desk, and the rack of cutters that wait their turn.
    tint(.80, SEA); block(4.05, 6.10, .45, 1.15, T, 1.02, COAT); tint(.62, SEA); far() or [block(4.12+.49*i, 4.55+.49*i, .43, .455, .30+.23*j, .48+.23*j, COAT) for i in range(4) for j in range(3)]; tint(.95, HEADS); g.hexa(COAT, [(4.12, .47, 1.02), (5.2, .47, 1.02), (5.2, 1.13, 1.02), (4.12, 1.13, 1.02), (4.12, .47, 1.10), (5.2, .47, 1.10), (5.2, 1.13, 1.34), (4.12, 1.13, 1.34)])
    if near(): e = random.Random(3); [(tint(1., e.choice(('3c8a4a', 'b0392c', 'd8c890', '2b2d2e'))), box(COAT, (4.25+.14*i, .57+.12*j, 1.145+.0436*j), (.05, .05, .03))) for i in range(7) for j in range(4)]
    for x in (5.45, 5.80):
        with here(x, .80, 1.02): tint(.7, STEEL); rev(ALLOY, [(0, .10), (.10, .10), (.12, .05), (.34, .05), (.36, .08), (.42, .08), (.42, 0)], 16)
    tint(.88, BLUE_)
    for x in (6.45, 8.65): g.hexa(COAT, [(x+u*.05, y, z) for z, a, b in ((T, .22, .72), (1.95, .50, .68)) for u, y in ((-1, a), (1, a), (1, b), (-1, b))])
    tint(.80, BLUE_); [bar(COAT, (6.45, y, z), (8.65, y, z), .06, .14) for y, z in ((.60, .32), (.60, .98), (.62, 1.72))]
    for x, z, r, hue in ((6.95, 1.36, .37, 'c08a35'), (7.95, 1.36, .37, BRIGHT), (6.80, .60, .25, 'c08a35'), (7.50, .60, .25, 'c08a35'), (8.22, .60, .25, 'c08a35')):
        with lying((x, .56, z), '-Y'): mill(r, .14, 10, BRIGHT, hue); tint(.55); rev(IRON, [(-.05, .06), (.05, .06)], 12)
def waste_():
    """Chips on a belt; the mist to a filter."""
    conveyor((13.62, .46), (15.96, TOP_Z), OUT, .62, RAIL, (13.95, 15.80)); f = lambda x: .46+(TOP_Z-.46)*(x-13.62)/2.38; e = random.Random(8)
    for i in range(80 if near() else 24 if not far() else 0): x = e.uniform(13.75, 15.92); shavings(x-.02, x+.02, OUT-.22, OUT+.22, f(x), 3, i, .05)
    tint(.70, RAIL); g.hexa(COAT, [(x, y, z) for x, z0, z1 in ((13.45, .55, .62), (13.75, .49, .55)) for y, z in ((OUT-.30, z0), (OUT+.30, z0), (OUT+.30, z1), (OUT-.30, z1))])
    filter_house(12.05, 14.30, 7.02, 8.22, 2.30, 4.75, '8a9196', RAIL, 1.32, .14); cx, cy = 13.175, 7.62; barrel(cx, cy, '4d5356', T); tint(.6, STEEL); rod((cx, cy, 0), 'Z', .07, .98, 1.36, ALLOY, 12)
    with here(12.75, 7.62, 4.85): tint(.80, DARK); block(-.35, .95, -.30, .30, 0, .10, COAT)
    with lying((12.55, 7.62, 5.12), 'X'): motor(.20, .62, BLUE_)
    tint(.85, '8a9196'); block(13.22, 13.72, 7.36, 7.88, 4.92, 5.42, COAT)
    # Hoods behind the portal draw the mist over the table; the ducts keep close to the machine.
    tint(.88, '8a9196'); block(PX+1.02, PX+1.42, C-.9, C+.9, 5.15, 5.60, COAT); tint(.3); far() or block(PX+1.05, PX+1.39, C-.85, C+.85, 5.143, 5.15, BLACK); tint(.80, BLUE_); [bar(COAT, (PX+.8, C+q, 6.35), (PX+1.22, C+q, 5.58), .08) for q in (-.7, .7)]
    duct([(PX+1.41, C+.35, 5.38), (10.35, C+.35, 5.38), (10.35, 7.62, 5.38), (10.35, 7.62, 4.05), (12.06, 7.62, 4.05)], .21, .42)
    tint(.80, RAIL); bar(COAT, (10.35, 7.62, T), (10.35, 7.62, 3.86), .13); bar(COAT, (10.35, 7.34, 3.80), (10.35, 7.90, 3.80), .10)
def fixed():
    spots = [near_to((-1., -.4), 4.), near_to((4.5, 3.6-5), 2.2), near_to((6., 0.), 2.)]
    slab(T, lambda x, y: .34*max(f(x, y) for f in spots), 14)
    with placed(PLOT_AT): bed_(); portal(); lines(); motor_set(); front(); waste_()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutTable', None, at(4.75, 0.), table), ('CutMill', None, at(*FACE_), face_mill), ('CutEnd', None, at(*END_), end_mill), ('CutSide', None, at(*SIDE), side_mill)]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    advanced_materials(); export(PARTS, MARKS, (Path(q.output)/'machine_tool_g3.glb').resolve(), Pictures(), HALF, 7.8)
