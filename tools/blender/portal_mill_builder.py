"""Machine Tool G3 on its 16 x 10 m plot: a great portal milling machine with one closed body behind it, turned by a large motor. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/portal_mill_builder.py -- --output assets/buildings/cutter

How it works. Steel blocks come in at the north-west corner; a side conveyor climbs from there to the height of the table and hands them over. The table
runs east under the portal, where two heads on the cross rail cut the tops and a third on the front column cuts the sides, and on through rubber strips into
the body behind the portal. Two more milling drives stand on its roof. Finished work leaves by an exit in its north side, under the part that reaches out over
the goods line from 2 m up, and rolls to the port. Open gears show in the body's front and in the cover over the drive. The coolant stands chilled in a tank
on that cover, with a pipe to the body and one back. Chips leave on a belt in the middle of the east edge. The mist goes into the roof.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

BLUE_, RAIL, HEADS = '4a6371', '40525e', PEARL
C, PX = 4.6, 7.6                       # the bed's middle line, and the portal
BED = (1.60, 13.45); TABLE = 1.22      # the bed's ends, the table's top
HX = PX-1.95; TALL = .70               # the line of the two heads; how high the blocks are
ROWS = (C-1.0, C+1.0)
FACE_, END_ = (HX, ROWS[0], TABLE+TALL+.004), (HX, ROWS[1], TABLE+TALL+.004)
SIDE = (6.36, 0., 1.82)
MY, MZ = 1.30, 1.55                    # the motor's axis
IN_X = .78                             # the side conveyor
B, D, SK = BLUE_, '435967', (9., 9., 5., 0)    # the body has the portal's paint, in large plain panels under bolted covers
X0, X1, W0, W1 = 9.28, 15.55, 12.35, 15.02     # the body behind the portal, and the open bay with gears in it
OUT_X = 12.95                          # where finished work leaves it
GX = (9.92, 11.98)                     # the opening in the drive's cover
DX = (9.32, 12.42)                     # that cover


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
def g_block(x, y, h):
    tint(.68, '6e6a68'); g.hexa(ALLOY, [(x+u*.42, y+v*.55, h(y+v*.55)+z) for z in (.004, .66) for u, v in SQUARE])
def motor_set():
    tint(.72, DARK); block(9.45, 15.45, .30, 2.28, T, .42, COAT)
    with lying((8.82, MY, MZ), 'X'): tint(.75, STEEL); rev(ALLOY, [(0, .16), (.95, .16)], 20); tint(.85, 'c08a35'); rev(ALLOY, [(.34, .16), (.34, .29), (.44, .29), (.44, .20), (.50, .20), (.50, .29), (.60, .29), (.60, .16)], 24)
    # The motor: ribbed, closed, 2 m across; its western end is inside the drive's cover.
    with lying((11.10, MY, MZ), 'X'):
        tint(.90, HEADS); rev(COAT, [(1.25, .97), (3.10, .97)], 48); k = 40 if near() else 20 if not far() else 0
        for i in range(k): t = math.tau*(i+.5)/k; tint(.97 if i % 2 else .90, HEADS); bar(COAT, (1.005*math.cos(t), 1.005*math.sin(t), 1.27), (1.005*math.cos(t), 1.005*math.sin(t), 3.08), .045, .10)
        tint(.88, BLUE_); rev(COAT, [(3.08, .9), (3.08, 1.07), (3.28, 1.07), (3.28, .98)], 48); tint(.95, HEADS); rev(COAT, [(3.28, 1.02), (3.80, 1.02), (3.93, .92), (3.96, .82)], 48); tint(.25); rev(BLACK, [(3.94, .84), (3.94, 0)], 40); tint(.6, STEEL); far() or [rev(ALLOY, [(3.94, r), (3.965, r), (3.965, r+.025), (3.94, r+.025)], 32) for r in (.2, .4, .6, .78)]; tint(.40, '8a9096'); near() and [box(ALLOY, (1.02*math.cos(t), 1.02*math.sin(t), 1.33), (.07, .07, .04), t) for t in (math.tau*i/12 for i in range(12))]
    for x in (12.85, 13.95): tint(.88, BLUE_); g.hexa(COAT, [(x+u*.20, MY+v*w, z) for z, w in ((.42, .86), (.80, .66)) for u, v in SQUARE])
    tint(.94, BLUE_); block(12.62, 13.45, MY-.38, MY+.38, 2.50, 2.98, COAT); tint(.75, BLUE_); block(12.58, 13.49, MY-.42, MY+.42, 2.96, 3.03, COAT); tint(1., SAFETY); far() or block(12.90, 13.20, MY-.386, MY-.378, 2.62, 2.86, COAT)
    tint(.4); far() or tube(BLACK, [(12.72, MY-.38, 2.74), (12.72, MY-.58, 2.74), (12.35, MY-.58, 2.74)], .05, 8, .08)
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


# ------------------------------------------------------------------ the body behind the portal
UP_=[(2.42,2.0),(9.55,2.0),(9.55,4.0),(8.72,4.85),(3.35,4.85),(2.42,3.95)]
# The open gears: (x, z, radius, teeth). In the bay the third wheel sits on the shaft of the first; in the drive both small wheels run on the large one.
_a = (13.98, 3.63, .92, 34); _c = (_a[0], _a[1], .38, 14); BAY = (_a, beside(_a, .27, 157)+(.27, 10), _c, beside(_c, .51, 200)+(.51, 19))
_d = (10.76, 1.55, .70, 26); DRIVE = (_d, beside(_d, .296, 28)+(.296, 11), beside(_d, .27, -40)+(.27, 10))
BRASS = 'c08a35'
def shaft(y0, y1, r): tint(.55, STEEL); rod((0, 0, 0), 'Y', r, y0, y1, ALLOY, 14)
def great(): spur(.92, 34, .40, 0., 3.62); spur(.38, 14, .30, 0., 3.17, BRASS); shaft(2.80, 3.93, .108)
def follower(o, w, y, wide, hue, ends): spur(w[2], w[3], wide, mesh((o, w))[1], y, hue); shaft(*ends, max(.06, w[2]*.22))
def gears(): return [great, lambda: follower(_a, BAY[1], 3.62, .40, BRASS, (2.95, 3.93)), lambda: follower(_c, BAY[3], 3.17, .30, BRIGHT, (2.80, 3.93)), lambda: (spur(.70, 26, .36, 0., .72), shaft(.18, .86, .10)),
    lambda: follower(_d, DRIVE[1], .72, .36, BRASS, (.18, .86)), lambda: follower(_d, DRIVE[2], .72, .36, BRASS, (.18, .86))]


def grown(k): return [(2.42-k,2.0-k*.6),(9.55+k,2.0-k*.6),(9.55+k,4.0+k*.4),(8.72+k*.4,4.85+k),(3.35-k*.4,4.85+k),(2.42-k,3.95+k*.4)]
def hall():
    # Below 2 m the walls stand back from the goods line; above, the body reaches over it.
    hulk([(2.42,T),(8.18,T),(8.18,2.15),(2.42,2.15)],X0,X1,'X',B,.98,.12,None,.84,SK,(),5); hulk([(2.36,T),(8.24,T),(8.24,.55),(2.36,.55)],X0-.04,X1+.04,'X',DARK,.80,.04)
    hulk(UP_,X0,W0-.06,'X',B,.98,.18,None,.80,SK,[(4,.22,.52,.22,.80),(4,.58,.90,.22,.80),(2,.22,.52,.2,.8),(2,.58,.90,.2,.8)],3); hulk(UP_,W1+.06,X1,'X',B,.98,.16,None,.80,SK,(),4); [cover('z',4.85,p,q,c,d,B,.92) for p,q in ((9.95,11.0),(11.12,12.17)) for c,d in ((3.5,4.3),(5.95,7.1),(7.25,8.5))]; [cover('x',X0+.0,p,q,3.0,4.3,B,1.05) for p,q in ()]; cover('z',4.85,W0+.25,W1-.25,8.2,8.62,B,.92)
    [hulk(grown(.08),x-w,x+w,'X',D,.95,.05,skin=(9.,9.,.34,0)) for x,w in ((9.70,.13),(W0-.03,.10),(W1+.03,.10))]
    # The open bay: a back wall, a floor and the rest of the roof; its front and slope are left out.
    yb=3.95; hulk([(yb,2.0),(9.55,2.0),(9.55,4.0),(8.72,4.85),(yb,4.85)],W0-.06,W1+.06,'X',B,.98,.04,None,.80,SK); pan(W0-.06,W1+.06,2.42,yb+.1,2.0,2.62,B,None,.03); hulk([(3.28,4.68),(yb+.1,4.68),(yb+.1,4.85),(3.35,4.85)],W0-.06,W1+.06,'X',B,.98,.02); tint(.62,B); block(W0-.05,W1+.05,yb-.03,yb,2.62,4.7,COAT)
    cover('-y',2.42,W0+.15,W1-.15,2.10,2.54,B,1.05); tint(.90,B); block(W0-.05,W1+.05,2.38,2.52,2.60,2.72,COAT); block(W0-.05,W1+.05,3.27,3.44,4.70,4.90,COAT)
    cutting()
    # The mouth for the table, the exit under the overhang and the brackets that bear it.
    curtain('-x',X0,2.53,6.67,.72,2.35,D,12); curtain('y',8.18,OUT_X-.62,OUT_X+.62,.74,1.72,D,5)
    for x in (9.75,11.3,14.35,15.2): tint(.92,D); g.hexa(COAT,[(x+u*.06,p,q) for u in (-1,1) for p,q in ((8.16,1.50),(8.30,1.50),(9.35,1.99),(8.16,1.99))][:8])
    [cover('y',9.55,a,a+1.5,2.2,3.75,B,.97) for a in (10.0,)]; louvres('y',9.55,11.7,12.4,2.35,3.6,D,.45); [cover('y',9.55,a,a+1.05,2.2,3.75,B,.97) for a in (12.75,13.9)]; [cover('y',8.18,a,a+1.4,.75,1.75,B,.95) for a in (9.8,)]
    # East end: doors, vents, the way up, the belt for chips.
    [cover('x',X1,a,a+1.0,.75,1.85,B,.97) for a in (2.65,3.8,5.7)]; [cover('x',X1,a,a+1.6,2.35,3.75,B,.97) for a in (2.75,)]; louvres('x',X1,4.7,6.3,2.45,3.7,D,.45); cover('x',X1,6.45,7.45,2.35,3.75,B,.97); curtain('x',X1,OUT-.42,OUT+.42,.50,1.30,D,4); ladder((X1+.10,7.58,0),(X1+.10,8.03,0),T,4.85,SAFETY,COAT)
    # West wall above the mouth.
    louvres('-x',X0,7.0,8.6,2.5,3.6,D,.45); cover('-x',X0,7.0,8.05,.8,1.85,B,.95); cover('-x',X0,3.2,4.6,3.0,4.3,B,.97); cover('-x',X0,4.9,6.4,3.0,4.3,B,.97)
    roof()
def cutting():
    """The open gears that turn the cutters inside: two stages, the second on the great wheel's shaft."""
    big, q, _, p = BAY
    for x,z,w in ((big[0],big[1],.24),(q[0],q[1],.15),(p[0],p[1],.17)): tint(.86,B); block(x-w,x+w,3.80,3.93,z-w,z+w,COAT)
    tint(.35,'5a4a32'); block(W0+.10,W1-.10,2.60,3.85,2.62,2.66,BLACK); tint(.8,D); [block(W0+.06,W1-.06,a,a+.05,2.62,2.76,COAT) for a in (2.56,3.84)]
def spindle(x,y):
    """The upright drive of a milling head that works inside: slides, a housing, a motor on top."""
    z=4.85; hulk([(x-.66,z-.03),(x+.66,z-.03),(x+.52,z+.20),(x-.52,z+.20)],y-.62,y+.62,'Y',D,.95,.10,skin=(9.,9.,.26,0)); hulk([(x-.40,z+.15),(x+.40,z+.15),(x+.40,z+1.02),(x+.28,z+1.16),(x-.28,z+1.16),(x-.40,z+1.02)],y-.44,y+.44,'Y',B,1.03,.07,None,.88,(9.,.62,.24,0))
    cover('-y',y-.44,x-.28,x+.28,z+.30,z+.92,B,1.03); louvres('-x',x-.40,y-.30,y+.30,z+.34,z+.90,D,.5); tint(1.,SAFETY); far() or block(x-.16,x+.16,y-.475,y-.462,z+.74,z+.86,COAT)
    tint(.9,BRIGHT); [rod((x+s*.52,y-.30,0),'Z',.045,z+.18,z+1.04,ALLOY,12) for s in (-1,1)]; tint(.9,D); [block(x+s*.52-.09,x+s*.52+.09,y-.39,y-.21,z+q,z+q+.09,COAT) for s in (-1,1) for q in (.18,.96)]
    with here(x,y,z+1.16): motor(.27,.72,BLUE_)
def roof():
    for x in (10.42,11.56): spindle(x,5.05)
    far() or tube(BLACK,[(10.42,5.49,5.75),(10.42,5.95,5.75),(10.42,5.95,4.90)],.05,8,.12); far() or tube(BLACK,[(11.56,5.49,5.75),(11.56,5.95,5.75),(11.56,5.95,4.90)],.05,8,.12)
    # The extractor of the filter, which now stands inside, and two fans.
    hulk([(12.75,4.83),(14.85,4.83),(14.85,5.18),(14.62,5.38),(12.98,5.38),(12.75,5.18)],6.35,8.1,'Y',D,.95,.10,skin=(9.,9.,.34,0)); louvres('-y',6.35,13.05,14.55,4.90,5.14,D,.7)
    for x in (13.32,14.28):
        with here(x,7.2,5.36): tint(.95,B); rev(COAT,[(0,.40),(.12,.40),(.15,.36),(.15,.32),(.03,.32)],30); tint(.14); rev(BLACK,[(.04,.33),(.04,0)],28); tint(.7,STEEL); far() or [box(ALLOY,(.16*math.cos(t),.16*math.sin(t),.07),(.28,.10,.015),t) for t in (math.tau*i/6 for i in range(6))]; near() and [bar(COAT,(.34*math.cos(t),.34*math.sin(t),.15),(-.34*math.cos(t),-.34*math.sin(t),.15),.018) for t in (0,math.pi/2)]
    pan(13.0,14.6,4.35,5.6,4.83,5.0,D,None,.04); cover('z',5.0,13.12,14.48,4.47,5.48,B,.98)
    # Mist from the portal goes into the roof.
    tint(.88,'8a9196'); block(PX+1.02,PX+1.42,C-.9,C+.9,5.15,5.60,COAT); tint(.3); far() or block(PX+1.05,PX+1.39,C-.85,C+.85,5.143,5.15,BLACK); tint(.80,BLUE_); [bar(COAT,(PX+.8,C+q,6.35),(PX+1.22,C+q,5.58),.08) for q in (-.7,.7)]
    duct([(PX+1.41,C+.35,5.38),(9.75,C+.35,5.38),(9.75,7.1,5.38),(9.75,7.1,4.84)],.21,.36); tint(.85,D)
    with here(9.75,7.1): rev(COAT,[(4.84,.21),(4.84,.34),(4.93,.34),(4.93,.21)],26); bolts_round(.28,4.94,8,.05)
SH=[(.17,T),(2.46,T),(2.46,3.45),(1.02,3.45),(.17,2.6)]
def drive():
    """The gearbox and half of the motor under the same blue plates; its front is open and shows the gears."""
    x0,x1=DX; [hulk(SH,p,q,'X',B,.98,.08,None,.80,SK,(),7) for p,q in ((x0,GX[0]),(GX[1],x1))]
    p,q=GX[0]-.05,GX[1]+.05; hulk([(.86,T),(2.46,T),(2.46,2.50),(.86,2.50)],p,q,'X',B,.70,.02); hulk([(.17,2.42),(2.46,2.42),(2.46,3.45),(1.02,3.45),(.17,2.6)],p,q,'X',B,.98,.02,None,.80,SK); hulk([(.17,T),(.95,T),(.95,.66),(.17,.66)],p,q,'X',B,.90,.02)
    hulk([(.13,T),(2.46,T),(2.46,.52),(.13,.52)],x0-.04,x1+.04,'X',DARK,.80,.04)
    out=[(.09,T),(2.46,T),(2.46,3.53),(.99,3.53),(.09,2.63)]; [hulk(out,x-w,x+w,'X',D,.95,.04,skin=(9.,9.,.34,0)) for x,w in ((9.66,.12),(12.20,.12))]
    tint(.9,B); [block(GX[0]-.02,GX[1]+.02,.12,.22,z-.05,z+.05,COAT) for z in (.68,2.42)]; [block(a-.05,a+.05,.12,.22,.63,2.47,COAT) for a in GX]
    with lying((x1,MY,MZ),'X'): tint(.9,D); rev(COAT,[(-.02,1.08),(.10,1.08),(.14,1.04),(.14,.98)],48); tint(.4); rev(BLACK,[(.135,1.04),(.135,.95)],48); bolts_round(1.045,.15,16,.045)
    with lying((x0,MY,MZ),'-X'): tint(.9,D); rev(COAT,[(-.02,.46),(.08,.46),(.12,.40),(.12,.19)],30); bolts_round(.38,.10,8,.05)
    [hose([(x0+.05,.62,z),(x0-.35,.62,z),(8.95,.95,z+.15),(8.82,1.02,z+.15)],.05,.14) for z in (.85,1.05)]
def snowflake(c,r,hue='2f86c0'):
    """On a plate that looks south; c is its middle, on the plate's face."""
    P=lambda a,q,s=0.: V((c[0]+q*math.cos(a)-s*math.sin(a),c[1],c[2]+q*math.sin(a)+s*math.cos(a))); tint(1.,hue)
    for i in range(6):
        a=math.pi/2+math.tau*i/6; bar(COAT,P(a,0),P(a,r),r*.13,.014)
        far() or [bar(COAT,P(a,q),P(a,q+r*l*.72,s*r*l*.72),r*.10,.014) for q,l in ((r*.40,.36),(r*.66,.30)) for s in (-1,1)]
def coolant():
    """The chilled coolant stands on the shoulder of the drive's cover, as near to the cut as it can."""
    x,y,z=10.95,1.80,3.45; WH='dfe6ea'; tint(.9,D);
    with here(x,y,z):
        [box(COAT,(.40*math.cos(t),.40*math.sin(t),.14),(.12,.12,.30),t) for t in (math.pi/4+math.pi/2*i for i in range(4))]; tint(.95,D); rev(COAT,[(-.01,.60),(.05,.60),(.05,0)],36)
        tint(1.,WH); rev(COAT,[(.20,0),(.22,.40),(.32,.55),(1.52,.55),(1.68,.46),(1.78,.25),(1.80,0)],44); tint(.9,D); [rev(COAT,[(q,.55),(q,.585),(q+.07,.585),(q+.07,.55)],44) for q in (.36,1.42)]; tint(1.,'4f9ccb'); far() or rev(COAT,[(1.30,.551),(1.30,.557),(1.37,.557),(1.37,.551)],44)
        tint(.9,STEEL); rev(ALLOY,[(1.78,.12),(1.90,.12),(1.90,0)],20)
    # the plate with the snowflake
    with lying((x,y-.52,z+.88),'-Y'): tint(1.,'2f86c0'); rev(COAT,[(0,.36),(.06,.36),(.06,0)],36); tint(1.05,'f6fafc'); rev(COAT,[(.06,.325),(.068,.325),(.068,0)],36)
    snowflake((x,y-.595,z+.88),.27)
    # Lagged pipes: cold into the slope of the extension, warm back from below, with a pump and a valve.
    P_=lambda pts,r=.075: (tint(1.,'c9d3d8'),tube(COAT,pts,r,12 if near() else 7,r*2.4)); P_([(x,y,z+1.88),(x,y,z+2.02),(x,2.45,z+2.02),(x,3.05,z+2.02),(x,3.05,4.50)]); P_([(x+.50,y,z+.48),(x+.95,y,z+.48),(x+.95,2.50,z+.48)])
    tint(.9,D)
    with lying((x,2.98,4.50),'Z'): rev(COAT,[(.02,.08),(.02,.19),(.09,.19),(.09,.08)],22)
    with lying((x+.95,2.42,z+.48),'-Y'): tint(.9,D); rev(COAT,[(0,.07),(0,.18),(.07,.18),(.07,.07)],22)
    with lying((x+.74,y,z+.55),'Z'): tint(.8,STEEL); rod((0,0,0),'Z',.03,0,.16,ALLOY,8); tint(1.,'2f86c0'); near() and g.torus(COAT,(0,0),.17,.10,.018,20,6)
    gauge((x+.30,y-.46,z+.62),'-Y',.07)
def goods():
    """In at the west end, up the side to the table, through the machine, out under the overhang."""
    R=RAIL; ro=lambda a,c,w,legs:rollers(a,c,w,R,legs,COAT,.33,ALLOY,.19,.06)
    ro((0,LINE,TOP_Z),(1.42,LINE,TOP_Z),1.0,(.3,1.25)); ro((IN_X,8.42,.84),(IN_X,2.65,TABLE),1.05,(.35,2.1,3.9,5.5)); fall=lambda y:.84+(TABLE-.84)*(8.42-y)/(8.42-2.65); [g_block(IN_X,y,fall) for y in (7.55,5.95,4.35)]; steel_block(.16,1.36,LINE-.42,LINE+.42,TOP_Z,.62,.72)
    tint(.88,D); block(1.42,1.60,LINE-.55,LINE+.55,T,1.12,COAT); tint(1.,SAFETY); far() or block(1.41,1.425,LINE-.50,LINE+.50,.94,1.06,COAT); tint(.88,D); block(IN_X-.55,IN_X+.55,2.16,2.58,T,TABLE+.30,COAT); tint(1.,SAFETY); far() or block(IN_X-.55,IN_X+.55,2.575,2.588,TABLE+.14,TABLE+.26,COAT)
    ro((OUT_X,8.20,TOP_Z),(OUT_X,8.47,TOP_Z),1.1,()); ro((OUT_X-.62,LINE,TOP_Z),(16,LINE,TOP_Z),1.0,(.25,1.5,3.35)); tint(.88,D); block(OUT_X-.80,OUT_X-.62,LINE-.55,LINE+.55,T,1.12,COAT); tint(1.,SAFETY); far() or [block(x-.04,x+.04,LINE+s*.55-.05,LINE+s*.55+.05,.62,.83,COAT) for x in (.05,15.95) for s in (-1,1)]
    with here(13.15,LINE,TOP_Z): casting(1.1,.80,.58)
    for x in (14.35,15.45):
        with here(x,LINE,TOP_Z+.005): gearwheel(.44,.24,0.,ALLOY,26)
def chips():
    conveyor((13.62,.46),(15.96,TOP_Z),OUT,.62,RAIL,(15.80,)); f=lambda x:.46+(TOP_Z-.46)*(x-13.62)/2.38; e=random.Random(8)
    for i in range(30 if near() else 8 if not far() else 0): x=e.uniform(15.6,15.92); shavings(x-.02,x+.02,OUT-.22,OUT+.22,f(x),3,i,.05)
def fixed():
    spots = [near_to((-1., -.4), 4.), near_to((6., 0.), 2.)]; slab(T, lambda x, y: .34*max(f(x, y) for f in spots), 14)
    with placed(PLOT_AT): bed_(); portal(); goods(); motor_set(); front(); chips(); hall(); drive(); coolant()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutTable', None, at(4.75, 0.), table), ('CutMill', None, at(*FACE_), face_mill), ('CutEnd', None, at(*END_), end_mill), ('CutSide', None, at(*SIDE), side_mill)]
PARTS += [(f'CutGear{i}', None, at(w[0], 0., w[1]), f) for i, (w, f) in enumerate(zip((BAY[0], BAY[1], BAY[3])+DRIVE, gears()))]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    finishes(); export(PARTS, shop.MARKS, (Path(q.output)/'machine_tool_g3.glb').resolve(), Pictures(), HALF, 7.8)
