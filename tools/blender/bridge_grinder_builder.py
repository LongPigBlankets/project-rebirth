"""Machine Tool G4 on its 16 x 10 m plot: a bridge that rides on two long walls and grinds large gears. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/bridge_grinder_builder.py -- --output assets/buildings/cutter

How it works. Goods run on rollers along the back edge. Two closed tunnels pass through the back wall, below the bridge's rails: rough blocks go in through
the west one to the flat bed, finished parts come out through the east one. Pieces too large for a tunnel are lifted by the gripper that hangs from the
bridge's overhang, straight above the goods line. The bridge carries a ram with a grinding wheel over the round table; other heads wait on a rack at the
east end. Coolant is kept, cooled and pumped along the front. The mist goes to a filter; its sludge and the chips leave by the trough in the middle of
the east edge.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_tool_kit import *

C, BX = 4.7, 9.4                       # the beds' middle line; where the bridge stands at rest
NORTH, SOUTH, RAIL_Z = 7.95, 1.35, 1.45
RX, RY = BX-1.45, 4.7-1.30             # the ram: over the rim of the gear on the round table
WHEEL, WZ = 1.02, 2.32
FLOOR = .62; IN_X, OUT_X = 3.30, 11.55 # the machine's bed, and the two tunnels
SHELL, SOLID, GRIT = 'd9d6cd', '3b4146', 'cfc8b4'


# ------------------------------------------------------------------ what moves
def bridge():
    """Drawn from its own middle; y and z as in the plot."""
    for y, s in ((SOUTH, -1), (NORTH, 1)):
        tint(.92, SOLID); g.hexa(COAT, [(x, y+v*.40, z) for z, a in ((RAIL_Z+.02, 1.45), (1.95, 1.45), ) for x, v in ((-a, -1), (a, -1), (a, 1), (-a, 1))]); g.hexa(COAT, [(x, y+v*.38, z) for z, a in ((1.95, 1.40), (2.25, .92)) for x, v in ((-a, -1), (a, -1), (a, 1), (-a, 1))]); tint(.96, SHELL); g.hexa(COAT, [(x, y+v*.34, z) for z, a in ((2.25, .84), (4.95, .92)) for x, v in ((-a, -1), (a, -1), (a, 1), (-a, 1))])
        if not far(): tint(.78, SHELL); [bar(COAT, (-.90, y+q*.345, z), (.90, y+q*.345, z), .02, .04) for z in (3.1, 4.0) for q in (-1, 1)]; tint(1., SAFETY); [block(a-.10, a+.10, y-.412, y+.412, 1.60, 1.72, COAT) for a in (-1.25, 1.25)]
    y0, y1 = .85, 9.55; tint(.97, SHELL); block(-1.02, 1.02, y0, y1, 4.92, 6.22, COAT); tint(.86, SHELL); [block(-1.06, 1.06, y-.03, y+.03, 4.88, 6.26, COAT) for y in (y0+.03, (y0+y1)/2+1.6, y1-.03)]; tint(.90, SOLID); block(-1.04, 1.04, y0+.1, y1-.1, 4.86, 5.0, COAT)
    tint(.85, BRIGHT); [block(-1.10, -1.02, y0+.15, y1-.12, z, z+.14, ALLOY) for z in (5.12, 5.92)]; tint(.35); far() or block(-1.045, -1.02, y0+.15, y1-.12, 5.40, 5.72, BLACK)
    # Cables in jointed carriers lie in a tray along the top.
    tint(.85, SOLID); block(-.62, .62, y0+.35, y1-.35, 6.22, 6.27, COAT); [cable_chain([(x, y0+.5, 6.32), (x, y1-.6, 6.32)], .30, .11) for x in (-.32, .32)]; cable_chain([(-.32, RY, 6.40), (-.70, RY, 6.68), (-1.15, RY, 6.82), (-1.45, RY, 6.80)], .18, .08)
    # The ram.
    x = RX-BX; tint(.90, SOLID); block(x-.42, -1.08, RY-.72, RY+.72, 4.55, 6.52, COAT); tint(.97, SHELL); block(x-.35, x+.30, RY-.40, RY+.40, 2.70, 7.25, COAT); tint(.80, SHELL); far() or [bar(COAT, (x-.36, RY+q, 2.75), (x-.36, RY+q, 7.2), .03, .03) for q in (-.36, .36)]; tint(.6, SHELL); far() or block(x-.22, x+.18, RY-.26, RY+.26, 7.25, 7.29, COAT)
    # The wheel hangs between two arms under an orange guard that is open below.
    tint(.90, SOLID); [block(x-.20, x+.20, RY+q*.37-.05, RY+q*.37+.05, WZ-.22, 2.75, COAT) for q in (-1, 1)]; k = 14 if near() else 8 if not far() else 5; a0, a1 = 8, 172; r = WHEEL+.10; tint(.97, ORANGE); p = [(x+r*math.cos(t), WZ+r*math.sin(t)) for t in (math.radians(a0+(a1-a0)*i/k) for i in range(k+1))]
    for q0, q1 in ((-.31, .31),): faces(COAT, [(a, RY+q, z) for q in (q0, q1) for a, z in p], [(i, i+1, k+2+i, k+1+i) for i in range(k)], True); faces(COAT, [(a, RY+q, z) for q in (q0, q1) for a, z in p], [(k+1+i, k+2+i, i+1, i) for i in range(k)], True)
    inner = [(x+(r-.42)*math.cos(t), WZ+(r-.42)*math.sin(t)) for t in (math.radians(a0+(a1-a0)*i/k) for i in range(k+1))]
    for q in (-.31, .31): pts = [(a, RY+q, z) for a, z in p]+[(a, RY+q, z) for a, z in inner]; f = [(i, i+1, k+2+i, k+1+i) for i in range(k)]; faces(COAT, pts, f); faces(COAT, pts, [tuple(reversed(w)) for w in f])
    tint(.75, ORANGE); far() or [bar(COAT, (x+(r+.01)*math.cos(t), RY-.31, WZ+(r+.01)*math.sin(t)), (x+(r+.01)*math.cos(t), RY+.31, WZ+(r+.01)*math.sin(t)), .04, .03) for t in (math.radians(a) for a in (10, 50, 90, 130, 170))]
    tint(.7, STEEL); [tube(ALLOY, [(x+.36, RY+q, 4.5), (x+.62, RY+q, 3.4), (x+.98, RY+q, 1.95)], .035, 8, .1) for q in (-.16, .16)]
    # The gripper on the overhang hangs over the goods line.
    y = LINE; tint(.90, SOLID); block(x+.02, -1.08, y-.34, y+.34, 5.02, 6.08, COAT); tint(.97, SHELL); block(x-.10, x+.22, y-.17, y+.17, 2.62, 6.35, COAT); gx = x+.06; tint(.92, SOLID); block(gx-.62, gx+.62, y-.24, y+.24, 2.42, 2.64, COAT); tint(.97, ORANGE); [block(gx+s*.52-.06, gx+s*.52+.06, y-.22, y+.22, 1.72, 2.42, COAT) for s in (-1, 1)]; tint(.30); far() or [block(gx+s*.43-.03, gx+s*.43+.03, y-.18, y+.18, 1.74, 1.92, BLACK) for s in (-1, 1)]
    # The cabin rides on the front leg, with its ladder.
    a, b, y0, y1 = -1.25, .95, .10, 1.00; tint(.92, SOLID); block(a-.08, b+.08, y0-.04, y1, 2.62, 2.80, COAT); [bar(COAT, (q, .55, 2.64), (q*.8, .98, 2.0), .10) for q in (-.8, .8)]; tint(.95, SHELL); block(a, b, y0, y1-.02, 2.80, 3.30, COAT); block(a-.08, b+.08, y0-.05, y1, 4.62, 4.78, COAT); tint(1.); block(a+.05, b-.05, y0+.05, y1-.05, 3.30, 4.62, GLASS); tint(.92, SOLID)
    [bar(COAT, (q, w, 3.28), (q, w, 4.64), .07) for q in (a+.035, (a+b)/2, b-.035) for w in (y0+.035,)]; [bar(COAT, (q, y1-.05, 3.28), (q, y1-.05, 4.64), .07) for q in (a+.035, b-.035)]; far() or lit(TEAL, lambda m: block(a+.25, a+.65, y0+.5, y0+.52, 3.42, 3.66, m))
    x = b+.28; tint(.92, SOLID); block(b+.08, x+.24, .30, .95, 2.70, 2.78, COAT); [bar(COAT, (x+.10, q, .30), (x+.10, q, 3.75), .05) for q in (.34, .82)]; far() or [bar(COAT, (x+.10, .34, .5+.29*i), (x+.10, .82, .5+.29*i), .035) for i in range(11)]
def wheel_():
    """The grinding wheel, round Y."""
    with placed(AXIS['Y']): tint(1., GRIT); rev(CON, [(-.21, .30), (-.21, WHEEL-.03), (-.18, WHEEL), (.18, WHEEL), (.21, WHEEL-.03), (.21, .30)], 60); tint(.85, BRIGHT); rev(ALLOY, [(-.26, 0), (-.26, .20), (-.22, .30), (.22, .30), (.26, .20), (.26, 0)], 30); bolts(.24, .22, 6, .05); tint(.60, GRIT); far() or [rev(CON, [(z, .62), (z, .66)] if z > 0 else [(z, .66), (z, .62)], 40) for z in (-.212, .212)]
def turntable():
    """The round table and the ring gear on it, from the table's foot."""
    tint(.62, STEEL_); rev(ALLOY, [(.012, 1.90), (.30, 1.90), (.33, 1.89), (.33, 0)], 64); tint(.30); far() or [rev(BLACK, [(.332, r+.02), (.332, r)], 48) for r in (.45, .85, 1.72)]; tint(.62, STEEL_); far() or [box(ALLOY, (1.885*math.cos(t), 1.885*math.sin(t), .20), (.08, .10, .10), t) for t in (math.tau*i/24 for i in range(24))]
    z, h, r, k = .335, .34, 1.55, 48; tint(.62, STEEL_); rev(ALLOY, [(z, r*.90), (z+h, r*.90)], 60); tint(.95, BRIGHT); rev(ALLOY, [(z+h, r*.90), (z+h, r*.70)], 60); tint(.60, STEEL_); rev(ALLOY, [(z+h, r*.70), (z+.04, r*.68)], 60); tint(.75, STEEL_)
    for i in range(k if not far() else 16): t = math.tau*i/(k if not far() else 16); box(ALLOY, (r*.955*math.cos(t), r*.955*math.sin(t), z+h/2), (r*.13, .11 if not far() else .3, h*.98), t)
    for i in range(4): t = math.tau*i/4+.4; tint(.95, ORANGE); box(COAT, (.93*math.cos(t), .93*math.sin(t), z+.13), (.30, .20, .26), t)


# ------------------------------------------------------------------ what stands still
def walls():
    for y in (SOUTH, NORTH):
        for a, b in ((.50, 15.30),) if y == SOUTH else ((.50, IN_X-.62), (IN_X+.62, OUT_X-.62), (OUT_X+.62, 15.30)):
            tint(.90, SOLID); block(a, b, y-.37, y+.37, T, .46, COAT); tint(.97, SHELL); block(a, b, y-.34, y+.34, .46, 1.34, COAT)
            if not far(): n = max(1, round((b-a)/2.4)); tint(.74, SHELL); [block(a+(b-a)*i/n-.012, a+(b-a)*i/n+.012, y-.345, y+.345, .48, 1.33, COAT) for i in range(1, n)]; tint(.5); near() and [box(IRON, (a+.25+(b-a-.5)*i/(n*3), y-.375, .38), (.06, .02, .06)) for i in range(n*3+1)]
        if y == NORTH: tint(.97, SHELL); [block(x-.64, x+.64, y-.34, y+.34, 1.26, 1.34, COAT) for x in (IN_X, OUT_X)]
        tint(.92, SOLID); block(.50, 15.30, y-.30, y+.30, 1.34, 1.38, COAT); tint(.85, BRIGHT); block(.60, 15.20, y-.14, y+.14, 1.38, RAIL_Z, ALLOY); tint(.95, ORANGE); [block(a, a+.16, y-.22, y+.22, 1.38, 1.80, COAT) for a in (.52, 15.12)]
def tunnels():
    """Closed housings through the back wall; strips hang in their mouths."""
    for x, goes in ((IN_X, -1), (OUT_X, 1)):
        a, b = x-.60, x+.60; y0, y1 = 6.70, 8.40; tint(.90, SOLID); block(a, b, y0, y1, T, .60, COAT); tint(.97, SHELL); [block(q-.05, q+.05, y0, y1, .60, 1.25, COAT) for q in (a+.05, b-.05)]; block(a, b, y0, 7.60, 1.20, 1.32, COAT); block(a, b, 8.30, y1, 1.20, 1.32, COAT); block(a, b, 7.60, 8.30, 1.20, 1.26, COAT)
        rollers((x, y1+.02, TOP_Z), (x, y0+.02, TOP_Z), .98, SOLID, (), COAT, .30, ALLOY, .16, .05)
        tint(.22); [block(a+.10+(b-a-.2)*i/6+.008, a+.10+(b-a-.2)*(i+1)/6-.008, y-.008, y+.008, .86, 1.21, BLACK) for y in (y0+.03, y1-.03) for i in range(6 if not far() else 1)] if not far() else block(a+.1, b-.1, y1-.03, y1-.02, .84, 1.21, BLACK)
        tint(.96, ORANGE); far() or [block(a, b, y-.012, y+.012, 1.22, 1.31, COAT) for y in (y0-.01, y1+.005)]
        far() or lit(TEAL, lambda m: block(x-.12, x+.12, y0-.028, y0-.022, 1.24, 1.29, m))
        rollers((x, y0, TOP_Z), (x, 6.02, TOP_Z), .98, SOLID, (.55,), COAT, .30, ALLOY, .16, .05)   # inside the walls the rollers go on over the bed
def bed_():
    tint(.88, SOLID); block(1.10, 13.10, 2.55, 6.66, T, FLOOR, COAT); tint(.72, SOLID); block(1.06, 13.14, 2.51, 6.70, T, .30, COAT); tint(.80, SOLID); far() or [bar(COAT, (1.10, y, FLOOR+.03), (13.10, y, FLOOR+.03), .08, .08) for y in (2.60, 6.62)]
    with here(RX, C): tint(.82, SOLID); rev(COAT, [(FLOOR, 2.08), (FLOOR+.10, 2.08), (FLOOR+.10, 1.93)], 56); tint(.45, '6f7f80'); far() or rev(COAT, [(FLOOR+.012, 2.5), (FLOOR+.012, 2.05)], 40)
    # The flat bed with a rail that is being drilled; rough blocks come to it from the tunnel.
    tint(.60, STEEL_); block(1.45, 5.60, 2.95, 5.75, FLOOR, .88, ALLOY); tint(.25); far() or [block(1.44, 5.61, y-.035, y+.035, .85, .883, BLACK) for y in (3.2, 3.65, 4.1, 4.55, 5.0, 5.45)]
    tint(.80, BRIGHT); block(1.80, 5.25, 3.55, 4.15, .88, 1.10, ALLOY); tint(.92, BRIGHT); block(1.80, 5.25, 3.68, 4.02, 1.10, 1.55, ALLOY); tint(.22); far() or [rod((2.05+.42*i, 0, 1.33), 'Y', .10, 3.675, 4.025, BLACK, 14) for i in range(8)]; far() or [rod((2.0+.35*i, 3.85, 0), 'Z', .05, 1.545, 1.555, BLACK, 10) for i in range(10)]
    for x in (2.35, 4.70):
        for y in (3.38, 4.32): tint(.95, ORANGE); block(x-.13, x+.13, y-.12, y+.12, .88, 1.32, COAT); block(x-.09, x+.09, min(y, 3.85+(y-3.85)*.45), max(y, 3.85+(y-3.85)*.45), 1.10, 1.20, COAT)
    steel_block(IN_X-.42, IN_X+.42, 6.08, 6.62, TOP_Z, .36); steel_block(2.0, 2.9, 4.85, 5.55, .885, .36, .62)
    # What is finished waits on the east half, beside the tunnel that takes it out.
    tint(.60, STEEL_); block(10.55, 12.45, 2.95, 5.75, FLOOR, .80, ALLOY); far() or [tint(.25) or block(10.54, 12.46, y-.03, y+.03, .775, .803, BLACK) for y in (3.3, 3.9, 4.5, 5.1)]
    for x, y in ((11.05, 3.55), (11.05, 4.75)):
        with here(x, y, .805): gearwheel(.42, .24, 0., ALLOY, 24)
    with here(OUT_X, 6.36, TOP_Z+.005): gearwheel(.30, .22, 0., ALLOY, 20)
def rack():
    """Heads that the bridge can fetch: a round saw, a face mill, a fine grinding wheel and a drill."""
    x = 12.85; [(tint(.92, SOLID), block(x-.15, x+.15, y-.15, y+.15, FLOOR, 3.42, COAT), block(x-.20, x+.20, y-.20, y+.20, 3.42, 3.90, COAT)) for y in (2.78, 6.45)]; tint(.97, SHELL); block(x-.17, x+.17, 2.95, 6.28, 3.50, 3.84, COAT); tint(.85, BRIGHT); block(x-.22, x-.17, 2.95, 6.28, 3.60, 3.70, ALLOY); cable_chain([(x, 2.98, 3.89), (x, 6.25, 3.89)], .18, .08)
    for y in (3.35, 4.25, 5.10, 5.85): tint(.92, SOLID); block(x-.50, x-.18, y-.18, y+.18, 3.10, 3.72, COAT); tint(.75, STEEL); rod((x-.35, y, 0), 'Z', .09, 2.86, 3.12, ALLOY, 14)
    a = x-.35
    with lying((a, 3.35, 2.40)):
        tint(.90, SOLID); block(-.12, .12, -.10, .10, -.16, .16, COAT); tint(.88, BRIGHT); rev(ALLOY, [(-.03, 0), (-.03, .52), (.03, .52), (.03, 0)], 40); tint(.95, 'c08a35'); far() or [box(ALLOY, (.54*math.cos(t), .54*math.sin(t), 0), (.09, .06, .08), t) for t in (math.tau*i/22 for i in range(22))]; tint(.6, STEEL); rev(ALLOY, [(-.10, 0), (-.10, .16), (.10, .16), (.10, 0)], 20)
    tint(.90, SOLID); [block(a-.09, a+.09, 3.35+s*.14-.03, 3.35+s*.14+.03, 2.34, 2.92, COAT) for s in (-1, 1)]
    with here(a, 4.25, 2.52): mill(.36, .20, 10); tint(.7, STEEL); rev(ALLOY, [(.30, .15), (.40, .15)], 16)
    with here(a, 5.10, 2.60): tint(1., GRIT); rev(CON, [(0, 0), (0, .33), (.22, .33), (.22, 0)], 40); tint(.7, STEEL); rev(ALLOY, [(.22, .15), (.28, .15), (.28, 0)], 18)
    with here(a, 5.85, 2.02): fluted(.075, .72, 2, BRIGHT); tint(.8, SOLID); rev(COAT, [(.70, 0), (.70, .13), (.90, .13), (.90, 0)], 18)
    tint(.85, SHELL); block(x+.20, x+.62, 5.55, 6.10, 3.42, 3.92, COAT); tint(.92, SOLID); bar(COAT, (x+.12, 5.82, 3.60), (x+.3, 5.82, 3.60), .12)   # the hood that draws the mist off, and its hose to the filter
def waste_():
    x0, x1, y0, y1 = 13.72, 15.42, 5.72, 7.42; filter_house(x0, x1, y0, y1, 2.25, 4.45, SHELL, SOLID, 1.22, .16); cx, cy = (x0+x1)/2, (y0+y1)/2; hose([(13.40, 5.82, 3.72), (13.52, 5.82, 3.72), (13.62, 6.30, 3.72), (x0+.02, 6.40, 3.72)], .17, .08, SOLID)
    # A chute takes the filter's cake to the trough; a scraper brings the chips from the bed.
    tint(.88, SOLID); g.hexa(COAT, [(cx+u*.20, y, z) for y, z in ((cy+.18, 1.08), (OUT+.10, .84)) for u, z in ((-1, z), (1, z), (1, z+.03), (-1, z+.03))]); [g.hexa(COAT, [(cx+s*.20+u*.015, y, z) for y, q in ((cy+.18, 1.08), (OUT+.10, .84)) for u, z in ((-1, q), (1, q), (1, q+.20), (-1, q+.20))]) for s in (-1, 1)]; tint(.8, SWARF); far() or shavings(cx-.12, cx+.12, OUT+.35, cy, .98, 18, 3, .04)
    tint(.85, SOLID); bar(COAT, (cx, OUT+.62, T), (cx, OUT+.62, .90), .10); trough(13.02, SOLID, curls=70, m=COAT); tint(.85, SHELL); block(13.12, 13.60, 4.68, 5.32, .98, 1.32, COAT)
    if not far(): tint(.6, SHELL); [block(x1+.012, x1+.03, 5.95+.0, 7.2, 3.35+.10*i, 3.40+.10*i, COAT) for i in range(8)]
def coolant():
    a, b, y0, y1 = .70, 4.30, .14, .86; tint(.90, SOLID); block(a-.04, b+.04, y0-.02, y1+.02, T, T+.14, COAT); tint(.97, SHELL); block(a, b, y0, y1, T+.14, 1.22, COAT); tint(.84, SHELL); block(a-.03, b+.03, y0-.03, y1+.03, 1.22, 1.29, COAT); far() or [tint(.74, SHELL) or block(a+1.2*i-.01, a+1.2*i+.01, y0-.006, y0, .32, 1.2, COAT) for i in (1, 2)]
    for x in (1.35, 2.50, 3.65):
        with here(x, .50, 1.29): tint(.8, SOLID); rev(COAT, [(0, .27), (.06, .27), (.06, 0)], 22); motor(.20, .62, SOLID)
        tint(.75, STEEL); tube(ALLOY, [(x+.30, .60, 1.29), (x+.30, .60, 1.48), (x+.30, .86, 1.48)], .04, 8, .05)
    tint(.85, STEEL); tube(ALLOY, [(1.60, .90, 1.48), (4.62, .90, 1.48), (4.62, .72, 1.48), (4.62, .72, .70), (4.80, .60, .70)], .055, 10, .10)
    with here(5.15, .50, T): tint(.6); box(IRON, (0, 0, .05), (.86, .76, .10)); tint(.95, BRONZE); rev(ALLOY, [(.10, .33), (1.35, .33), (1.50, .24), (1.56, .10), (1.56, 0)], 30); far() or [ring(z, .33, .06, .025, ALLOY, BRONZE, 30) for z in (.18, .75, 1.32)]; tint(.95, ORANGE); rev(COAT, [(1.56, .05), (1.72, .05), (1.72, 0)], 12)
    tint(.85, STEEL); tube(ALLOY, [(5.45, .55, .55), (5.75, .55, .55), (5.75, .90, .55), (5.75, .90, 1.12)], .05, 10, .08); tint(.96, SHELL); block(5.98, 6.42, .80, .98, .85, 1.55, COAT); far() or lit(TEAL, lambda m: block(6.08, 6.32, .793, .80, 1.32, 1.45, m))
    cable_chain([(6.70, .62, T+.06), (10.9, .62, T+.06)], .34, .10); tint(.75, STEEL); far() or [block(6.65, 11.0, y-.02, y+.02, T, T+.12, ALLOY) for y in (.40, .84)]
    lockers(11.45, 15.45, .14, .92, 1.95, 5, SHELL, SOLID)
def lines():
    rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, SOLID, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7), COAT, .27, ALLOY, .19, .055); tint(.96, ORANGE); far() or [block(x-.04, x+.04, LINE+s*.55-.05, LINE+s*.55+.05, .62, .83, COAT) for x in (.05, 15.95) for s in (-1, 1)]
    for i, x in enumerate((.55, 1.75, 4.35)): steel_block(x, x+.95, LINE-.40, LINE+.40, TOP_Z, .44, .75-.07*i)
    for x in (11.1, 12.5, 13.6, 14.7):
        with here(x, LINE, TOP_Z+.005): gearwheel(.42, .24, 0., ALLOY, 24)
def fixed():
    spots = [near_to((-.05, -.3), 3.6), near_to((5.8, .6), 1.8)]
    slab(T, lambda x, y: .28*max(f(x, y) for f in spots), 17)
    with placed(PLOT_AT): walls(); bed_(); tunnels(); rack(); waste_(); coolant(); lines()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutBridge', None, at(BX, 0.), bridge), ('CutStone', 'CutBridge', Matrix.Translation(V((RX-BX, RY, WZ))), wheel_), ('CutTurn', None, at(RX, C, FLOOR), turntable)]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    advanced_materials(); export(PARTS, MARKS, (Path(q.output)/'machine_tool_g4.glb').resolve(), Pictures(), HALF, 7.5)
