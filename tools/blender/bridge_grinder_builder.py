"""Machine Tool G4 on its 16 x 10 m plot: a bridge that rides on two long walls and grinds large gears. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/bridge_grinder_builder.py -- --output assets/buildings/cutter

How it works. Blocks come in at the north-west corner and go into the stainless steel body that fills the strip along the back edge. Inside it a tunnel takes
them through the back wall, below the bridge's rails. They run along the inside of that wall, where the bridge's gripper lifts them to the round table or the
flat bed, and on through rubber strips into the closed body behind the bridge, which has the bridge's own outline. Finished work leaves that body under the part
that reaches out over the goods line from 2 m up. The bridge carries an arm over the round table that moves five ways: along with the bridge, across on its
carriage, up and down with the ram, round on a turret, and tilting at the wrist. A robot before the closed body changes the arm's heads; spare ones hang in the
glazed bay in front. Coolant is kept, cooled and pumped along the front. An opening in the flat end wall shows the hydraulic set. Mist and chips are drawn off
inside; the chips leave by the trough in the middle of the east edge.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

C, BX = 4.7, 8.45                      # the beds' middle line; where the bridge stands at rest
NORTH, SOUTH, RAIL_Z = 7.95, 1.35, 1.45
RX, RY = BX-1.45, 4.7-1.30             # the ram: over the rim of the gear on the round table
WHEEL, WZ = .80, 2.10
TURN_Z, HINGE = 3.72, 3.42                 # where the turret turns, and the hinge below it
PULL, HOLD = (-.50, .30), (-.44, -.42)   # the wrist's cylinders: (y, z) from the hinge, on the turret and on the wrist's levers
REST = math.hypot(PULL[0]-HOLD[0], PULL[1]-HOLD[1])
FLOOR = .62; IN_X = 3.30             # the machine's bed, and the tunnel in
INNER, OUT_X = 7.13, 13.0              # the inner conveyor's line; where goods leave the closed body
SHELL, SOLID, GRIT = 'd9d6cd', '3b4146', 'cfc8b4'


# ------------------------------------------------------------------ what moves
def bridge():
    """Drawn from its own middle; y and z as in the plot."""
    W, LEG, JOIN = 1.02, .40, 4.86; y0, y1 = SOUTH-LEG, 9.55     # half the width of beam and legs, half a leg's depth, and the joint between them
    for y, s in ((SOUTH, -1), (NORTH, 1)):
        tint(1., SOLID); plated([(x, y+v*.42, z) for z, a in ((RAIL_Z+.02, 1.50), (2.20, 1.50)) for x, v in ((-a, -1), (a, -1), (a, 1), (-a, 1))]); plated([(x, y+v*.41, z) for z, a in ((2.18, 1.49), (2.42, 1.36)) for x, v in ((-a, -1), (a, -1), (a, 1), (-a, 1))])
        # The leg narrows from the carriage to the width of the beam.
        half = lambda z: 1.30+(W-1.30)*(z-2.40)/(JOIN-2.40); tint(.97, SHELL); plated([(x, y+v*LEG, z) for z in (2.40, JOIN) for x, v in ((-half(z), -1), (half(z), -1), (half(z), 1), (-half(z), 1))], .05); joint(-W, W, y-LEG, y+LEG, JOIN, SOLID, 1., .055, .06)
        if not far(): tint(1., SAFETY); [box(COAT, (a, y+q*.424, 1.66), (.22, .012, .12)) for a in (-1.25, 1.25) for q in (-1, 1)]
        for q in (-1, 1):   # woven panels in the leg's sides, following its slope
            if far() or q*s > 0 and s < 0: continue
            for z0, z1 in ((2.62, 3.58), (3.72, 4.62)):
                for d, i, m, hue, v in ((.006, 0., BLACK, None, .3), (.022, .02, CARBON, SLATE, .8)): tint(v, hue) if hue else tint(v); g.hexa(m, [(x, y+q*(LEG+e), z) for z, k in ((z0+i, -1), (z1-i, 1)) for x, e in ((-(half(z)-.22-i), -.01*q), (half(z)-.22-i, -.01*q), (half(z)-.22-i, d), (-(half(z)-.22-i), d))][:8] if q > 0 else [(x, y-LEG-e, z) for z in (z0+i, z1-i) for x, e in ((-(half(z)-.22-i), d), (half(z)-.22-i, d), (half(z)-.22-i, -.01), (-(half(z)-.22-i), -.01))])
        for t, long in ((-s, .50),)+(((s, .62),) if s > 0 else ()):   # braces under the beam: inside both legs, and under the overhang
            i = y+t*LEG; tint(.92, SHELL); plated([(x, q, z) for z, d in ((JOIN-.20, .10), (JOIN+.20, long)) for x, q in ((-.62, i-t*.04), (.62, i-t*.04), (.62, i+t*d), (-.62, i+t*d))])
    beam(W); electronics()
    # The carriage, with sloped cheeks, runs on the beam's rails; two cylinders on it bear the weight of the ram.
    x = RX-BX; tint(1., SOLID); plated([(q, RY+v, z) for z, d in ((4.52, .60), (5.0, .86)) for q, v in ((x-.40, -d), (-1.12, -d), (-1.12, d), (x-.40, d))], .04); plated([(q, RY+v, z) for z, d in ((4.98, .86), (5.95, .86)) for q, v in ((x-.40, -d), (-1.12, -d), (-1.12, d), (x-.40, d))], .04); plated([(q, RY+v, z) for z, d, e in ((5.93, .86, 0), (6.50, .52, .16)) for q, v in ((x-.40+e, -d), (-1.12, -d), (-1.12, d), (x-.40+e, d))], .04)
    cover('-x', x-.40, RY-.34, RY+.34, 5.06, 5.84, SHELL, .95); tint(1., SAFETY); far() or box(COAT, (x-.430, RY, 5.70), (.010, .36, .09)); [louvres(f, q, x-.26, -1.24, 5.15, 5.75, SOLID, .7) for f, q in (('-y', RY-.86), ('y', RY+.86))]
    for s in (-1, 1):
        with here(x-.52, RY+s*.60, 0): tint(.95, ORANGE); rev(COAT, [(4.72, .05), (4.72, .115), (6.42, .115), (6.42, .05), (6.46, 0)], 20); tint(.55, SOLID); far() or [rev(COAT, [(z, .115), (z, .140), (z+.09, .140), (z+.09, .115)], 20) for z in (4.72, 5.56, 6.33)]
        tint(1., SOLID); far() or [block(x-.46, x-.38, RY+s*.60-.10, RY+s*.60+.10, z, z+.10, COAT) for z in (4.95, 6.02)]; tint(.35); far() or tube(BLACK, [(x-.52, RY+s*.72, 6.28), (x-.52, RY+s*.95, 6.28), (x-.10, RY+s*.95, 6.05), (x+.05, RY+s*.84, 5.60)], .030, 8, .12)
    with here(x+.18, RY+.40, 0): tint(.60, SOLID); rev(COAT, [(6.30, .09), (6.80, .09), (6.80, .05)], 16)   # the socket in which the ram's cables slide
    # The gripper on the overhang hangs over the goods line.
    y = 6.55; tint(.90, SOLID); block(x+.02, -1.12, y-.34, y+.34, 5.02, 6.08, COAT); tint(.97, SHELL); block(x-.10, x+.22, y-.17, y+.17, 2.62, 6.35, COAT); gx = x+.06; tint(.92, SOLID); block(gx-.62, gx+.62, y-.24, y+.24, 2.42, 2.64, COAT); tint(.80, STEEL); far() or [rod((0, y+q*.15, 2.30), 'X', .035, gx-.46, gx+.46, ALLOY, 10) for q in (-1, 1)]; tint(.35); far() or [tube(BLACK, [(x+.22, y+q*.08, 4.7), (x+.42, y+q*.08, 4.5), (x+.42, y+q*.08, 2.95), (x+.30, y+q*.08, 2.62)], .028, 8, .12) for q in (-1, 1)]; tint(.97, ORANGE); [block(gx+s*.52-.06, gx+s*.52+.06, y-.22, y+.22, 1.72, 2.42, COAT) for s in (-1, 1)]; tint(.30); far() or [block(gx+s*.43-.03, gx+s*.43+.03, y-.18, y+.18, 1.74, 1.92, BLACK) for s in (-1, 1)]
    # The cabin rides on the front leg, with its ladder.
    a, b, y0, y1 = -1.25, .95, .10, 1.00; tint(.92, SOLID); block(a-.08, b+.08, y0-.04, y1, 2.62, 2.80, COAT); [bar(COAT, (q, .55, 2.64), (q*.8, .98, 2.0), .10) for q in (-.8, .8)]; tint(.95, SHELL); block(a, b, y0, y1-.02, 2.80, 3.30, COAT); block(a-.08, b+.08, y0-.05, y1, 4.62, 4.78, COAT); cabin(a, b, y0, y1); tint(.92, SOLID)
    [bar(COAT, (q, w, 3.28), (q, w, 4.64), .07) for q in (a+.035, (a+b)/2, b-.035) for w in (y0+.035,)]; [bar(COAT, (q, y1-.05, 3.28), (q, y1-.05, 4.64), .07) for q in (a+.035, b-.035)]
    x = b+.28; tint(.92, SOLID); block(b+.08, x+.24, .30, .95, 2.70, 2.78, COAT); [bar(COAT, (x+.10, q, .30), (x+.10, q, 3.75), .05) for q in (.34, .82)]; far() or [bar(COAT, (x+.10, .34, .5+.29*i), (x+.10, .82, .5+.29*i), .035) for i in range(11)]
def cabin(a, b, y0, y1):
    """Three real panes with the driver's place behind them; from afar one dark block will do."""
    if far(): tint(1.); block(a+.05, b-.05, y0+.05, y1-.05, 3.30, 4.62, GLASS); return
    tint(.62, SLATE); block(a+.04, b-.04, y1-.09, y1-.03, 3.28, 4.62, COAT); tint(.45, SLATE); block(a+.04, b-.04, y0+.05, y1-.05, 3.27, 3.31, COAT)
    m = (a+b)/2+.10; tint(.95, SOLID); plated([(x, y, z) for z, d in ((3.31, .30), (3.62, .36)) for x, y in ((a+.22, y0+.10), (b-.22, y0+.10), (b-.22, y0+d), (a+.22, y0+d))], .02)   # the desk
    for x in (m-.62, m, m+.42): tint(.8, SOLID); block(x-.16, x+.16, y0+.17, y0+.20, 3.70, 3.96, COAT); block(x-.02, x+.02, y0+.17, y0+.20, 3.60, 3.72, COAT); lit(TEAL, lambda k: block(x-.135, x+.135, y0+.201, y0+.206, 3.725, 3.935, k))
    tint(.95, ORANGE); block(m-.22, m+.22, y1-.42, y1-.16, 3.52, 3.62, COAT); block(m-.21, m+.21, y1-.20, y1-.12, 3.60, 4.14, COAT); block(m-.11, m+.11, y1-.19, y1-.13, 4.18, 4.34, COAT); tint(.6, SOLID); block(m-.05, m+.05, y1-.34, y1-.24, 3.30, 3.54, COAT)   # the seat
    tint(1.); block(a+.06, b-.06, y0+.045, y0+.057, 3.30, 4.62, PANE); [block(x-.006, x+.006, y0+.06, y1-.09, 3.30, 4.62, PANE) for x in (a+.05, b-.05)]
STATIONS = [   # along the beam: y, half width west and east, underside, top, and how far the lower and upper edges are cut back
    (.95, .95, .92, 4.86, 5.66, .10, .12), (1.55, 1.02, 1.02, 4.86, 6.16, .10, .24), (1.85, 1.02, 1.06, 4.86, 6.32, .10, .30), (2.40, 1.02, 1.12, 5.06, 6.52, .10, .40), (4.45, 1.02, 1.12, 5.06, 6.52, .10, .40), (5.20, 1.02, 1.02, 5.06, 6.10, .10, .20),
    (7.05, 1.02, 1.02, 5.06, 6.10, .10, .20), (7.50, 1.02, 1.02, 4.86, 6.10, .10, .20), (8.45, 1.02, 1.02, 4.86, 6.10, .10, .20), (8.90, 1.02, .98, 5.06, 6.08, .08, .18), (9.32, 1.02, .90, 5.08, 6.06, .08, .16), (9.55, .80, .62, 5.24, 5.84, .08, .12)]
def section(q, grow=0.):
    y, w, e, lo, hi, c, d = q; w += grow; e += grow; lo -= grow; hi += grow; return [(-w, y, lo+c), (-w, y, hi-d), (-w+d, y, hi), (e-d, y, hi), (e, y, hi-d), (e, y, lo+c), (e-c, y, lo), (-w+c, y, lo)]
def beam(W):
    """Eight-sided, with cut edges: it rises to a hump where the arm hangs, and its nose and tail slope away."""
    shade = (.90, 1.05, 1.0, 1.05, .90, .78, .70, .78); rows = [section(q) for q in STATIONS]; out = lambda q, k: turned_out(q, sum((V(v) for r in k for v in r), V((0, 0, 0)))/16, .97, SHELL)
    for a, b in zip(rows, rows[1:]):
        for i in range(8): turned_out([a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]], sum((V(v) for v in a+b), V((0, 0, 0)))/16, shade[i]*.95, SHELL)
        if near():
            for i in range(8): tint(min(1.12, shade[i]*1.10), SHELL); bar(COAT, a[i], b[i], .030)
    mid = V((0, 5, 5.5)); turned_out(rows[0], mid, .88, SHELL); turned_out(rows[-1], mid, .88, SHELL)
    # Dark frames where the plates are joined.
    for y in (2.40, 4.45, 7.28) if not far() else ():
        k = next(j for j in range(len(STATIONS)-1) if STATIONS[j][0] <= y <= STATIONS[j+1][0]); p, q = STATIONS[k], STATIONS[k+1]; t = (y-p[0])/(q[0]-p[0]); u = [m+(n-m)*t for m, n in zip(p, q)]; ends = [section([y+d]+u[1:], .028) for d in (-.045, .045)]; c = V((0, y, 5.6))
        for i in range(8): turned_out([ends[0][i], ends[0][(i+1) % 8], ends[1][(i+1) % 8], ends[1][i]], c, 1.05, SOLID)
        [turned_out(e, c, .8, SOLID) for e in ends]
    # The rails that the carriage and the gripper run on, with a toothed rack between them.
    y0, y1 = 1.45, 9.28; m, L = (y0+y1)/2, y1-y0; tint(.60, SOLID); box(COAT, (-W-.012, m, 5.52), (.04, L, .74)); tint(.98, BRIGHT); [block(-1.12, -1.03, y0+.08, y1-.08, z, z+.13, ALLOY) for z in (5.20, 5.71)]; tint(.35); far() or box(BLACK, (-1.036, m, 5.52), (.02, L-.2, .24)); near() and [tint(.60) or box(BLACK, (-1.050, y0+.2+.14*i, 5.52), (.014, .05, .22)) for i in range(int((L-.4)/.14))]
    cover('y', 9.55, -.50, .36, 5.36, 5.72, SOLID, 1.05, screws=False)
def electronics():
    """What the machine thinks and cools itself with stands out of the beam: cabinets on the back, a cooler and lamps on top, a sensor below."""
    tint(1., SOLID); plated([(x, y, z) for z, q in ((5.10, 1.46), (5.30, 1.66)) for x, y in ((1.08, 2.62), (q, 2.62), (q, 4.24), (1.08, 4.24))], .03); plated([(x, y, z) for z, q in ((5.28, 1.66), (5.84, 1.66)) for x, y in ((1.08, 2.62), (q, 2.62), (q, 4.24), (1.08, 4.24))], .03); plated([(x, y, z) for z, q in ((5.82, 1.66), (6.12, 1.30)) for x, y in ((1.08, 2.62), (q, 2.62), (q, 4.24), (1.08, 4.24))], .03)
    cover('x', 1.66, 2.74, 3.42, 5.36, 5.78, SOLID, 1.2); louvres('x', 1.66, 3.56, 4.12, 5.38, 5.76, SOLID, .8); far() or lit(TEAL, lambda m: box(m, (1.690, 2.95, 5.66), (.008, .26, .05)))
    tint(.97, SHELL); plated([(x, y, z) for z, q in ((5.30, 1.34), (5.86, 1.26)) for x, y in ((.98, 5.62), (q, 5.62), (q, 6.52), (.98, 6.52))], .03); louvres('x', 1.29, 5.74, 6.40, 5.42, 5.72, SHELL)
    tint(.35); far() or [(tube(BLACK, [(1.40, 4.22, z), (1.40, 4.70, z), (1.14, 5.20, z), (1.14, 5.64, z)], .030, 8, .14), tube(BLACK, [(1.16, 6.50, z), (1.16, 6.90, z), (1.10, 7.20, z), (1.10, 8.50, z), (.96, 8.72, z)], .030, 8, .14)) for z in (5.40, 5.50, 5.60)]
    tint(.60, SOLID); far() or [box(COAT, (1.10, y, 5.50), (.12, .05, .30)) for y in (7.45, 8.05)]
    # The cooler, its two fans, and hoses to the hump.
    tint(.97, SHELL); plated([(x, y, z) for z, d, e in ((6.08, 0, 0), (6.52, .10, .16)) for x, y in ((-.58+d, 5.42+e), (.58-d, 5.42+e), (.58-d, 7.0-e*.4), (-.58+d, 7.0-e*.4))], .035); louvres('-x', -.52, 5.72, 6.80, 6.18, 6.42, SHELL)
    for y in (5.95, 6.57):
        with here(0, y, 0): tint(.95, SOLID); rev(COAT, [(6.50, .285), (6.585, .285), (6.585, .245), (6.53, .245)], 28); tint(.30); rev(BLACK, [(6.535, .25), (6.535, 0)], 24); tint(.5, STEEL); far() or [box(ALLOY, (.12*math.cos(t), .12*math.sin(t), 6.55), (.22, .07, .012), t) for t in (math.tau*i/5 for i in range(5))]; tint(.75, SOLID); far() or [box(COAT, (0, 0, 6.580), (.50, .025, .02), t) for t in (0, math.pi/2)]
    tint(.35); far() or [tube(BLACK, [(x, 5.70, 6.36), (x, 5.25, 6.36), (x, 4.95, 6.66), (x, 4.45, 6.70), (x, 4.22, 6.50)], .045, 10, .16) for x in (-.26, -.10)]
    cover('z', 6.52, -.42, .50, 2.62, 4.0, SOLID, 1.05)
    # Cables to the gripper along the tail, then the lamps and an aerial.
    cable_chain([(.10, 7.12, 6.15), (.10, 9.0, 6.14)], .34, .10); tint(.95, SOLID); box(COAT, (.56, 7.9, 6.16), (.34, .60, .14))
    for y, m, hue in ((7.76, COAT, ORANGE), (8.02, TEAL, None)):
        with here(.56, y, 0): tint(.6, SOLID); rev(COAT, [(6.22, .075), (6.27, .075), (6.27, .05)], 12); tint(1., hue) if hue else tint(1.); rev(m, [(6.27, .055), (6.41, .055), (6.44, 0)], 14)
    tint(.7, STEEL); far() or rod((.56, 8.30, 0), 'Z', .016, 6.05, 6.95, ALLOY, 6)
    # The sensor that watches the flat bed.
    tint(1., SOLID); plated([(x, y, z) for z, d in ((4.74, .13), (5.08, .22)) for x, y in ((-.30-d, 5.80-d), (-.30+d, 5.80-d), (-.30+d, 5.80+d), (-.30-d, 5.80+d))], .025); far() or lit(TEAL, lambda m: drumlike((-.30, 5.80, 0), 'Z', .075, 4.725, 4.745, m, 16))


# ------------------------------------------------------------------ the arm, each part drawn from its own joint
def ram():
    """Goes up and down. Drawn from the ram's middle, heights as in the plot."""
    k = .10; q = lambda a, b, z: [(-a, -b+k, z), (-a+k, -b, z), (a-k, -b, z), (a, -b+k, z), (a, b-k, z), (a-k, b, z), (-a+k, b, z), (-a, b-k, z)]; lo, hi = q(.33, .36, 3.98), q(.33, .36, 6.72); cap = q(.24, .27, 6.84); m = V((0, 0, 5.4))
    for i in range(8): j = (i+1) % 8; e = 1.08 if i % 2 else .95; turned_out([lo[i], lo[j], hi[j], hi[i]], m, e, SHELL); turned_out([hi[i], hi[j], cap[j], cap[i]], m, 1.08, SHELL)
    turned_out(cap, m, 1., SHELL); turned_out(lo, m, .6, SHELL)
    tint(.98, BRIGHT); [block(-.345, -.30, s*.17-.035, s*.17+.035, 4.25, 6.60, ALLOY) for s in (-1, 1)]; [cover(f, y, -.20, .20, 4.30, 5.05, SLATE, .8, CARBON) for f, y in (('-y', -.36), ('y', .36))]
    # The collar at its foot, which the two cylinders hold.
    tint(1., SOLID); plated([(x, y, z) for z, d in ((3.86, .44), (4.12, .44)) for x, y in ((-d, -d-.02), (d, -d-.02), (d, d+.02), (-d, d+.02))], .05); [plated([(x, y, z) for z in (3.92, 4.08) for x, y in ((-.66, s*.60-.12), (-.30, s*.60-.12), (-.30, s*.60+.12), (-.66, s*.60+.12))], .03) for s in (-1, 1)]
    for s in (-1, 1): tint(1., 'd5dadd'); rod((-.52, s*.60, 0), 'Z', .055, 4.06, 5.75, ALLOY, 14); tint(.45, '8a9096'); rod((-.52, s*.60, 0), 'Z', .085, 4.06, 4.16, ALLOY, 6)
    # Cables from the socket on the carriage over the top; hoses down to the ring above the turret.
    tint(.35); far() or tube(BLACK, [(.18, .40, 6.40), (.18, .40, 6.98), (.10, .12, 6.98), (.10, .12, 6.78)], .045, 10, .10); tint(.97, SHELL); block(.33, .56, -.24, .24, 4.22, 4.66, COAT); louvres('x', .56, -.17, .17, 4.32, 4.56, SHELL)
    for i, y in enumerate((-.14, 0., .14)): tint(.35 if i != 1 else .8, None if i != 1 else ORANGE); far() or tube(BLACK if i != 1 else COAT, [(.50, y, 4.26), (.50, y, 4.17), (.62, y*1.5, 4.15), (.62, y*1.5, 4.0), (.42, y*1.5, 4.0)], .028, 8, .06)
    tint(.75, SOLID); rev(COAT, [(3.74, .30), (3.74, .47), (3.88, .47)], 40)
def turret():
    """Turns about the upright; its fork carries the hinge. Drawn from the middle of its top face."""
    h = HINGE-TURN_Z; tint(1., SOLID); rev(COAT, [(-.14, 0), (-.14, .50), (-.03, .50), (0, .46), (0, 0)], 44); tint(.90, BRIGHT); far() or rev(ALLOY, [(.0, .44), (.012, .44), (.012, .40), (0, .40)], 40); tint(.40, '8a9096'); near() and [box(ALLOY, (.505*math.cos(t), .505*math.sin(t), -.085), (.03, .05, .05), t) for t in (math.tau*i/16 for i in range(16))]
    far() or lit(TEAL, lambda m: rev(m, [(-.045, .502), (-.035, .502)], 44))
    for s in (-1, 1):
        tint(.97, SHELL); plated([(s*x, y, z) for z, d in ((h-.02, .20), (-.12, .34)) for x, y in ((.36, -d), (.50, -d), (.50, d), (.36, d))], .025); tint(1., SOLID); drumlike((0, 0, h), 'X', .20, s*.35, s*.52, COAT, 28); tint(.95, BRIGHT); drumlike((0, 0, h), 'X', .11, s*.52, s*.545, ALLOY, 20)
        y, z = PULL; z += h; tint(1., SOLID); plated([(s*a, b, c) for c, e in ((-.13, 0), (z+.07, 0)) for a, b in ((.47, y-.09), (.59, y-.09), (.59, y+.20-e), (.47, y+.20-e))], .02); drumlike((0, y, z), 'X', .05, s*.45, s*.75, COAT, 14)   # what the cylinder hangs from
def jack():
    """The two cylinders that tilt the wrist, hanging along -Z from their pins."""
    for s in (-1, 1): tint(.95, ORANGE); x = s*.67; [rev_x(x, c) for c in (((0, .04), (0, .075), (-.46, .075), (-.46, .04)),)]; tint(.55, SOLID); drumlike((0, 0, 0), 'X', .085, x-.05, x+.05, COAT, 14); far() or [rev_x(x, ((z, .07), (z, .092), (z-.05, .092), (z-.05, .07))) for z in (-.08, -.41)]
def rev_x(x, rings):
    with here(x, 0, 0): rev(COAT, sorted(rings, key=lambda q: 0)[::-1], 18)
def plunger():
    """The rods of those cylinders, standing along +Z on the pins of the wrist's levers."""
    for s in (-1, 1): x = s*.67; tint(1., 'd5dadd'); rod((x, 0, 0), 'Z', .036, 0, .52, ALLOY, 12); tint(.55, SOLID); drumlike((0, 0, 0), 'X', .070, x-.045, x+.045, COAT, 14)
def wrist():
    """Tilts about X: the drum of the hinge, levers for the cylinders, a cranked arm, the spindle motor and the guard. Drawn from the hinge."""
    d = WZ-HINGE; tint(.90, BRIGHT); drumlike((0, 0, 0), 'X', .185, -.34, .34, ALLOY, 28); tint(1., SOLID); drumlike((0, 0, 0), 'X', .215, -.24, .24, COAT, 28)
    for s in (-1, 1):
        tint(1., SOLID); drumlike((0, 0, 0), 'X', .10, s*.54, s*.645, COAT, 18); y, z = HOLD; g.hexa(COAT, [(s*a, b, c) for b, c, e in ((0, 0, .09), (y, z, .055)) for a, c, b in ((.585, c-e, b), (.635, c-e, b), (.635, c+e, b), (.585, c+e, b))]); drumlike((0, y, z), 'X', .045, s*.585, s*.735, COAT, 12)
    # The arm bends back round the wheel, to the motor behind it.
    tint(.97, SHELL); plated([(x*w, y, z) for z, a, b, w in ((-.62, .36, .84, .24), (-.14, -.20, .46, .30)) for x, y in ((-1, a), (1, a), (1, b), (-1, b))], .035); plated([(x*w, y, z) for z, a, b, w in ((-.16, -.20, .46, .30), (.10, -.17, .20, .22)) for x, y in ((-1, a), (1, a), (1, b), (-1, b))], .03); tint(1., SOLID); plated([(x, y, z) for z in (d-.20, -.60) for x, y in ((-.24, .36), (.24, .36), (.24, .84), (-.24, .84))], .035)
    tint(.40, '8a9096'); near() and [box(ALLOY, (s*.285, y, z), (.05, .06, .06)) for s in (-1, 1) for y, z in ((.02, -.10), (.28, -.10))]
    with lying((0, .34, d), 'Y'): tint(.85, BRIGHT); rev(ALLOY, [(-.16, .11), (.06, .11)] if AXIS['Y'].to_3x3() @ V((0, 0, 1)) @ V((0, 1, 0)) > 0 else [(-.06, .11), (.16, .11)], 20)
    with lying((0, .40, d), 'Y' if AXIS['Y'].to_3x3() @ V((0, 0, 1)) @ V((0, 1, 0)) > 0 else '-Y'): motor(.27, .82, SOLID)
    # The guard, open below.
    k = 16 if near() else 8 if not far() else 5; a0, a1, r = 14, 166, WHEEL+.08; T_ = [math.radians(a0+(a1-a0)*i/k) for i in range(k+1)]; p = [(r*math.cos(t), d+r*math.sin(t)) for t in T_]; inner = [((r-.36)*math.cos(t), d+(r-.36)*math.sin(t)) for t in T_]; tint(.97, ORANGE); F = [(i, i+1, k+2+i, k+1+i) for i in range(k)]
    rim = [(a, q, z) for q in (-.28, .28) for a, z in p]; faces(COAT, rim, F, True); faces(COAT, rim, [w[::-1] for w in F], True)
    for q in (-.28, .28): pts = [(a, q, z) for a, z in p]+[(a, q, z) for a, z in inner]; faces(COAT, pts, F); faces(COAT, pts, [w[::-1] for w in F])
    tint(.78, ORANGE); far() or [bar(COAT, ((r+.008)*math.cos(t), -.29, d+(r+.008)*math.sin(t)), ((r+.008)*math.cos(t), .29, d+(r+.008)*math.sin(t)), .045, .03) for t in (math.radians(a) for a in (16, 53, 90, 127, 164))]; tint(1., SOLID); block(-.16, .16, -.10, .40, d+r-.02, d+r+.14, COAT)
    # Hoses from the hinge's end, which does not move when the wrist tilts, to the motor; and the pipes that wet the wheel.
    for i, (x, m, hue) in enumerate(((.78, BLACK, None), (.86, COAT, ORANGE), (-.80, BLACK, None))): tint(.35) if hue is None else tint(.9, hue); far() or tube(m, [(math.copysign(.62, x), 0, .0), (x, .0, .0), (x, .62, -.22-.05*i), (x*.8, 1.02, -.75), (math.copysign(.24, x), .98, d+.05)], .034, 8, .18)
    tint(.85, STEEL); far() or [tube(ALLOY, [(.22, q, d+r-.12), (.62, q, d+r-.05), (r+.06, q, d+.30), (r+.02, q, d-.10), (WHEEL-.06, q, d-.42)], .022, 8, .10) for q in (-.12, .12)]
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
        for a, b in ((.50, 10.70),) if y == SOUTH else ((.50, IN_X-.62), (IN_X+.62, 10.70)):
            tint(.90, SOLID); block(a, b, y-.37, y+.37, T, .46, COAT); tint(.97, SHELL); block(a, b, y-.34, y+.34, .46, 1.34, COAT)
            n = max(1, round((b-a)/1.9)); w = (b-a)/n; [cover('-y' if y == SOUTH else 'y', y+(-.34 if y == SOUTH else .34), a+w*i+.10, a+w*(i+1)-.10, .56, 1.22, SHELL, .93) for i in range(n)]; [cover('y' if y == SOUTH else '-y', y+(.34 if y == SOUTH else -.34), a+w*i+.10, a+w*(i+1)-.10, .72, 1.22, SHELL, .93, screws=False) for i in range(n)]
        if y == NORTH: tint(.97, SHELL); [block(x-.64, x+.64, y-.34, y+.34, 1.26, 1.34, COAT) for x in (IN_X,)]
        tint(.92, SOLID); block(.50, 10.70, y-.30, y+.30, 1.34, 1.38, COAT); tint(.85, BRIGHT); block(.60, 10.70, y-.14, y+.14, 1.38, RAIL_Z, ALLOY); tint(.95, ORANGE); [block(a, a+.16, y-.22, y+.22, 1.38, 1.80, COAT) for a in (.52, 10.32)]
def tunnels():
    """Closed housings through the back wall; strips hang in their mouths."""
    for x, goes in ((IN_X, -1),):
        a, b = x-.60, x+.60; y0, y1 = 7.62, 8.40; tint(.90, SOLID); block(a, b, y0, y1, T, .60, COAT); tint(.97, SHELL); [block(q-.05, q+.05, y0, y1, .60, 1.25, COAT) for q in (a+.05, b-.05)];  block(a, b, 8.30, y1, 1.20, 1.32, COAT); block(a, b, 7.62, 8.30, 1.20, 1.26, COAT)
        rollers((x, y1+.02, TOP_Z), (x, y0+.02, TOP_Z), .98, SOLID, (), COAT, .30, ALLOY, .16, .05)
        tint(.22); [block(a+.10+(b-a-.2)*i/6+.008, a+.10+(b-a-.2)*(i+1)/6-.008, y-.008, y+.008, .86, 1.21, BLACK) for y in (y0+.03, y1-.03) for i in range(6 if not far() else 1)] if not far() else block(a+.1, b-.1, y1-.03, y1-.02, .84, 1.21, BLACK)
        tint(.96, ORANGE); far() or [block(a, b, y-.012, y+.012, 1.22, 1.31, COAT) for y in (y0-.01, y1+.005)]
        far() or lit(TEAL, lambda m: block(x-.12, x+.12, y0-.028, y0-.022, 1.24, 1.29, m))
        pass   # inside the walls the rollers go on over the bed
def bed_():
    tint(.88, SOLID); block(1.10, 10.70, 2.55, 6.66, T, FLOOR, COAT); tint(.72, SOLID); block(1.06, 10.70, 2.51, 6.70, T, .30, COAT); tint(.80, SOLID); far() or [bar(COAT, (1.10, y, FLOOR+.03), (10.70, y, FLOOR+.03), .04, .08) for y in (2.575, 6.64)]
    with here(RX, C): tint(.82, SOLID); rev(COAT, [(FLOOR, 2.08), (FLOOR+.10, 2.08), (FLOOR+.10, 1.93)], 56); tint(.80, '4a5056'); far() or rev(COAT, [(FLOOR+.012, 2.5), (FLOOR+.012, 2.05)], 40)
    # The flat bed with a rail that is being drilled; rough blocks come to it from the tunnel.
    tint(.60, STEEL_); block(1.35, 4.70, 2.95, 5.75, FLOOR, .88, ALLOY); tint(.25); far() or [block(1.34, 4.71, y-.035, y+.035, .85, .883, BLACK) for y in (3.2, 3.65, 4.1, 4.55, 5.0, 5.45)]
    tint(.80, BRIGHT); block(1.60, 4.45, 3.55, 4.15, .88, 1.10, ALLOY); tint(.92, BRIGHT); block(1.60, 4.45, 3.68, 4.02, 1.10, 1.55, ALLOY); tint(.22); far() or [rod((1.85+.42*i, 0, 1.33), 'Y', .10, 3.675, 4.025, BLACK, 14) for i in range(6)]; far() or [rod((1.8+.35*i, 3.85, 0), 'Z', .05, 1.545, 1.555, BLACK, 10) for i in range(8)]
    for x in (2.05, 4.0):
        for y in (3.38, 4.32): tint(.95, ORANGE); block(x-.13, x+.13, y-.12, y+.12, .88, 1.32, COAT); block(x-.09, x+.09, min(y, 3.85+(y-3.85)*.45), max(y, 3.85+(y-3.85)*.45), 1.10, 1.20, COAT)
    steel_block(1.7, 2.6, 4.85, 5.55, .885, .36, .62)
def coolant():
    a, b, y0, y1 = .70, 4.30, .14, .86; tint(.90, SOLID); block(a-.04, b+.04, y0-.02, y1+.02, T, T+.14, COAT); tint(.97, SHELL); block(a, b, y0, y1, T+.14, 1.22, COAT); tint(.84, SHELL); block(a-.03, b+.03, y0-.03, y1+.03, 1.22, 1.29, COAT); far() or [tint(.74, SHELL) or block(a+1.2*i-.01, a+1.2*i+.01, y0-.006, y0, .32, 1.2, COAT) for i in (1, 2)]
    for x in (1.35, 2.50, 3.65):
        with here(x, .50, 1.29): tint(.8, SOLID); rev(COAT, [(0, .27), (.06, .27), (.06, 0)], 22); motor(.20, .62, SOLID)
        tint(.75, STEEL); tube(ALLOY, [(x+.30, .60, 1.29), (x+.30, .60, 1.48), (x+.30, .86, 1.48)], .04, 8, .05)
    tint(.85, STEEL); tube(ALLOY, [(1.60, .90, 1.48), (4.62, .90, 1.48), (4.62, .72, 1.48), (4.62, .72, .70), (4.80, .60, .70)], .055, 10, .10)
    with here(5.15, .50, T): tint(.6); box(IRON, (0, 0, .05), (.86, .76, .10)); tint(.95, BRONZE); rev(ALLOY, [(.10, .33), (1.35, .33), (1.50, .24), (1.56, .10), (1.56, 0)], 30); far() or [ring(z, .33, .06, .025, ALLOY, BRONZE, 30) for z in (.18, .75, 1.32)]; tint(.95, ORANGE); rev(COAT, [(1.56, .05), (1.72, .05), (1.72, 0)], 12)
    tint(.85, STEEL); tube(ALLOY, [(5.45, .55, .55), (5.75, .55, .55), (5.75, .90, .55), (5.75, .90, 1.12)], .05, 10, .08); tint(.96, SHELL); block(5.98, 6.42, .80, .98, .85, 1.55, COAT); far() or lit(TEAL, lambda m: block(6.08, 6.32, .793, .80, 1.32, 1.45, m))
    cable_chain([(6.70, .62, T+.06), (10.4, .62, T+.06)], .34, .10); tint(.75, STEEL); far() or [block(6.65, 10.5, y-.02, y+.02, T, T+.12, ALLOY) for y in (.40, .84)]


# ------------------------------------------------------------------ the closed bodies
W, D, A = SHELL, SOLID, 'd0621f'; SK = (1.7, 1.5, .5, .30)
X0, X1 = 10.66, 15.72                           # the body behind the bridge
F,N_,LOW=.95,9.58,2.0                           # its front and its northern edge are the arch's nose and tail; from LOW up it reaches over the line
# The same corners as the beam's stations: nose, hump, shoulder, tail.
MAIN=lambda k=0.:[(F-k,LOW-k*.5),(N_+k,LOW-k*.5),(N_+k,5.62+k*.3),(9.12+k*.4,6.08+k),(1.45-k*.4,6.08+k),(F-k,5.56+k*.3)]
HUMP=lambda k=0.:[(1.45-k,5.9),(5.22+k,5.9),(5.22+k,6.08),(4.45+k*.4,6.50+k),(2.40-k*.4,6.50+k),(1.45-k,6.08)]
def body(x0,x1,seed,hatch=(),c=.14):
    hulk(MAIN(),x0,x1,'X',W,1.,c,CERAMIC,.84,SK,hatch,seed); hulk(HUMP(),x0+.02,x1-.02,'X',W,1.04,c,CERAMIC,.9,(1.7,.9,.5,0),(),seed+1)
def frame(x,w=.10): hulk(MAIN(.075),x-w,x+w,'X',D,.95,.03,skin=(9.,9.,.36,0)); hulk(HUMP(.075),x-w,x+w,'X',D,.95,.03,skin=(9.,9.,.36,0))
BAYS=(12.05,14.30)
def extension():
    # Below 2 m the walls stand back from the goods line, as the arch's rear leg does.
    hulk([(F,T),(8.26,T),(8.26,2.15),(F,2.15)],X0,X1,'X',W,.97,.10,CERAMIC,.86,SK,(),4); hulk([(F-.06,T),(8.32,T),(8.32,.58),(F-.06,.58)],X0-.03,X1+.03,'X',D,.95,.04)
    body(X0,BAYS[0]-.08,4); body(BAYS[0]+.08,BAYS[1]-.08,7); last(); [frame(x) for x in BAYS]
    hulk(MAIN(.05),X0-.05,X0+.20,'X',D,.95,.04,skin=(9.,9.,.36,0)); hulk(HUMP(.05),X0-.05,X0+.20,'X',D,.95,.04,skin=(9.,9.,.36,0))
    west(); bay(); north(); east(); top()
def west():
    """Toward the arm: a dark face with two mouths, one for the inner conveyor and one for the robot."""
    [cover('-x',X0-.05,p,q,r,s,'59636a',.95) for p,q,r,s in ((1.35,2.9,2.3,4.4),(1.35,2.9,4.6,5.5),(6.9,8.9,2.4,4.6))]; louvres('-x',X0-.05,3.6,6.3,3.75,5.2,D,.5); curtain('-x',X0-.03,3.55,6.25,.80,3.10,D,9); curtain('-x',X0-.03,INNER-.42,INNER+.42,.78,1.62,D,5)
def bay():
    """The driver's cabin of the arch goes on as a glazed bay with the spare heads in it."""
    x0,x1,y0,y1=11.30,15.15,.12,1.0; tint(.92,D); block(x0-.08,x1+.08,y0-.04,y1,2.62,2.80,COAT); [bar(COAT,(q,.55,2.64),(q,.94,2.02),.10) for q in (11.7,13.2,14.75)]; tint(1.,W); block(x0,x1,y0,y1-.02,2.80,3.18,COAT); [cover('-y',y0,q,q+1.1,2.86,3.12,W,.97) for q in (11.45,12.70,13.95)]
    tint(1.02,W); plated([(x,y,z) for z,e in ((4.62,0),(4.80,.05)) for x,y in ((x0-.08+e,y0-.05+e),(x1+.08-e,y0-.05+e),(x1+.08-e,y1),(x0-.08+e,y1))],.03)
    tint(.75,'6b757b'); block(x0+.05,x1-.05,.965,.985,3.18,4.62,COAT); tint(1.2,'f6efdc'); block(x0+.15,x1-.15,.80,.88,4.56,4.61,COAT)
    pane([(x0+.03,y0+.03,3.18),(x1-.03,y0+.03,3.18),(x1-.03,y0+.03,4.62),(x0+.03,y0+.03,4.62)]); [pane([(x,y1-.05,3.18),(x,y0+.05,3.18),(x,y0+.05,4.62),(x,y1-.05,4.62)]) for x in (x0+.03,x1-.03)]
    tint(.95,D); n=5; [bar(COAT,(x0+.035+(x1-x0-.07)*i/n,y0+.035,3.16),(x0+.035+(x1-x0-.07)*i/n,y0+.035,4.64),.07 if i in (0,n) else .045) for i in range(n+1)]
    # a rail with the heads: saw, face mill, grindstone, drill, end mill
    tint(.85,BRIGHT); block(x0+.08,x1-.08,.66,.74,4.40,4.50,ALLOY)
    for i in range(5):
        x=x0+.035+(x1-x0-.07)*(i+.5)/n; tint(.92,D); block(x-.15,x+.15,.38,.70,4.12,4.48,COAT); tint(.8,STEEL); rod((x,.53,0),'Z',.075,3.96,4.13,ALLOY,14); y=.53
        if i==0:
            with lying((x,y,3.68),'-Y'): tint(.92,BRIGHT); rev(ALLOY,[(-.03,0),(-.03,.29),(.03,.29),(.03,0)],36); tint(.95,'c08a35'); far() or [box(ALLOY,(.30*math.cos(t),.30*math.sin(t),0),(.06,.05,.07),t) for t in (math.tau*k/18 for k in range(18))]; tint(.6,STEEL); rev(ALLOY,[(-.07,0),(-.07,.09),(.07,.09),(.07,0)],18)
        else:
            with here(x,y,0):
                if i==1:
                    with placed(Matrix.Translation(V((0,0,3.68)))): mill(.27,.18,10)
                if i==2: tint(1.,GRIT); rev(CON,[(3.60,0),(3.60,.27),(3.86,.27),(3.86,0)],36); tint(.7,STEEL); rev(ALLOY,[(3.86,.12),(3.97,.12)],16)
                if i==3:
                    with placed(Matrix.Translation(V((0,0,3.36)))): fluted(.075,.62,2,BRIGHT)
                if i==4:
                    with placed(Matrix.Translation(V((0,0,3.50)))): fluted(.15,.42)
    # Below it the switchgear, as today; carbon panels like those in the arch's legs beside it.
    lockers(11.35,15.10,.16,.93,1.95,5,W,D)
    for p,q in ((10.95,11.90),(12.25,14.12)):
        if not far(): tint(.3); block(p,q,F-.012,F-.004,4.92,5.42,BLACK); tint(.8,SLATE); block(p+.03,q-.03,F-.022,F-.010,4.95,5.39,CARBON)
    lit(TEAL,lambda m:block(14.55,15.40,F-.02,F-.005,5.16,5.21,m)); louvres('-y',F,14.55,15.40,4.92,5.08,D,.5)
def north():
    """The way out under the overhang, and brackets that bear it."""
    curtain('y',8.26,OUT_X-.60,OUT_X+.60,.72,1.66,D,6); rollers((OUT_X,8.28,TOP_Z),(OUT_X,8.47,TOP_Z),1.05,D,(),COAT,.27,ALLOY,.19,.055)
    for x in (14.30,15.4): tint(.95,D); g.hexa(COAT,[(x+u*.07,p,q) for u in (-1,1) for p,q in ((8.22,1.45),(8.38,1.45),(9.40,1.98),(8.22,1.98))])
    tint(.92,D); block(X0+.1,X1-.1,N_-.10,N_+.03,LOW-.03,LOW+.14,COAT); tint(.95,A); far() or block(OUT_X-.62,16.0-.3,N_+.03,N_+.04,LOW+.02,LOW+.09,COAT)
    for p,q in ((10.95,11.90),(12.25,14.12),(14.50,15.30)):
        if not far(): tint(.3); block(p,q,N_+.004,N_+.012,2.55,5.2,BLACK); tint(.8,SLATE); [block(p+.03,q-.03,N_+.010,N_+.022,r,s,CARBON) for r,s in ((2.58,3.82),(3.90,5.17))]
CX0,CN=2.30,9.66                               # the body that fills the old strip: its west end, its outer face
FILL=lambda k=0.:[(8.43,T),(CN+k,T),(CN+k,1.92+k*.4),(9.10+k*.5,2.66+k),(8.43,2.66+k)]
def fill():
    """Where the conveyor ran: a body in Assembly's stainless steel, straight up, a slope, a flat roof. Blocks enter its west end and cross the wall inside it."""
    S,SY,AO=STAINLESS,'c8d0d7','cf6a25'; SKN=(1.45,1.35,.34,.45); end=OUT_X-.80
    hulk(FILL(),CX0,X0+.02,'X',SY,1.02,.14,S,.86,SKN,(),3); hulk([(8.30,T),(CN-.12,T),(CN-.12,1.95),(8.30,1.95)],X0-.10,end,'X',SY,1.0,.06,S,.86,SKN,(),6)
    hulk([(8.43,T),(CN+.05,T),(CN+.05,.46),(8.43,.46)],CX0-.04,X0+.02,'X',D,.95,.03); hulk([(8.35,T),(CN-.07,T),(CN-.07,.46),(8.35,.46)],X0-.05,end+.03,'X',D,.95,.03)
    # Orange braces: hoops that follow the outline, each on a foot, with a strut between the first and the last two.
    hoops=(2.95,4.85,6.75,8.65,10.42)
    for x in hoops: hulk(FILL(.075),x-.085,x+.085,'X',AO,.98,.03,skin=(9.,9.,.36,0)); tint(.9,D); block(x-.17,x+.17,CN-.05,CN+.17,T,.40,COAT); tint(.5,STEEL); near() and [box(ALLOY,(x+q,CN+.12,.42),(.06,.06,.05)) for q in (-.11,.11)]
    for p,q in zip(hoops,hoops[1:]):
        a,c=p+.085,q-.085; m=(a+c)/2
        cover('y',CN,a+.14,m-.06,.62,1.78,SY,1.0,S); 
        if (hoops.index(p))%2: louvres('y',CN,m+.08,c-.16,.80,1.66,D,.5)
        else: cover('y',CN,m+.06,c-.14,.62,1.78,SY,1.0,S)
        [cover('-y',8.43,u,w,1.72,2.50,SY,1.0,S) for u,w in ((a+.14,m-.06),(m+.06,c-.14))]
        cover('z',2.66,a+.16,c-.16,8.52,9.02,SY,1.0,S)
    cover('y',CN-.12,X0+.28,end-.14,.62,1.72,SY,1.0,S)
    curtain('-x',CX0,LINE-.46,LINE+.46,.72,1.46,D,6); tint(.96,ORANGE); far() or block(CX0-.125,CX0-.11,LINE-.40,LINE+.40,1.49,1.55,COAT); lit(TEAL,lambda m:block(5.1,8.4,CN+.002,CN+.012,1.84,1.88,m))
    # Hydraulic pipes for the bridge along the roof's inner edge.
    for i,y in enumerate((8.50,8.60)): tint(.55,STEEL) ; far() or tube(ALLOY,[(3.2,y,2.70),(3.2,y,2.82),(X0-.05,y,2.82)],.030,8,.06)
HOLE=(4.75,8.65,2.45,4.75); DEEP=.5              # the opening in the flat back: y, z, and how deep it is
def clip(poly,k,lo,hi):
    """The part of a convex outline whose k-th coordinate lies between two values."""
    for s,h in ((1,lo),(-1,hi)):
        out=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            a,c=s*(p[k]-h),s*(q[k]-h)
            if a>=0: out.append(p)
            if a*c<0: u=a/(a-c); out.append(tuple(p[i]+(q[i]-p[i])*u for i in (0,1)))
        poly=out
    return poly
def last():
    """The last section of the extension. Its end wall has a rectangular hole."""
    xa,xb=BAYS[1]+.08,X1-DEEP; c=.30; poly=MAIN(); hulk(poly,xa,xb,'X',W,1.,.02,CERAMIC,.84,SK,(),9); hulk(HUMP(),xa+.02,X1-.02,'X',W,1.04,.30,CERAMIC,.9,(1.7,.9,.5,0),(),10)
    mu,mz=(sum(p[i] for p in poly)/len(poly) for i in (0,1)); hu,hz=(max(abs(p[i]-m) for p in poly) for i,m in ((0,mu),(1,mz))); small=[(mu+(u-mu)*(1-c/hu),mz+(z-mz)*(1-c/hz)) for u,z in poly]; z0,z1=min(p[1] for p in poly),max(p[1] for p in poly); base_=lin(W,1.); mid=V((xb,mu,mz))
    def put(q,k=1.):
        q=[V(p) for p in q]
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q,V((0,0,0)))/len(q)-mid)<0: q=q[::-1]
        faces(CERAMIC,q,[tuple(range(len(q)))],False,[[min(1.,b_*k*(.84+.16*(p.z-z0)/(z1-z0))) for b_ in base_] for p in q])
    n=len(poly)
    for (x0,p0),(x1,p1),k in (((xb-.01,poly),(X1-c,poly),1.),((X1-c,poly),(X1,small),1.12)):
        for j in range(n): a,d=p0[j],p0[(j+1)%n]; e,f=p1[(j+1)%n],p1[j]; put([(x0,*a),(x0,*d),(x1,*e),(x1,*f)],k)
    ya,yb,za,zb=HOLE; whole=(-99,99); band=clip(small,1,za,zb)
    for part in (clip(small,1,-99,za),clip(small,1,zb,99),clip(band,0,-99,ya),clip(band,0,yb,99)): len(part)>2 and put([(X1,*p) for p in part])
def pump_gears():
    """The pump's wheel and the motor's, whose axes look east: (y, z, radius, teeth, the angle at which their teeth mesh)."""
    y, z, r, k = 7.93, 3.26, .47, 24; k2 = 11; r2 = r*k2/k; a = math.radians(62); d = .955*(r+r2); inv = AXIS['X'].to_3x3().inverted(); ang = lambda u, v: math.atan2(*reversed((inv @ V((0, u, v)))[:2]))
    return (y, z, r, k, 0.), (y+d*math.cos(a), z+d*math.sin(a), r2, k2, ang(-math.cos(a), -math.sin(a))+((ang(math.cos(a), math.sin(a))*k/math.tau) % 1.+.5)*math.tau/k2)
PUMP = pump_gears()
def pump_wheel(i):
    r, k, turn = PUMP[i][2:]
    with placed(AXIS['X'] @ Matrix.Rotation(turn, 4, 'Z')): gearwheel(r, .18, 0., ALLOY, k, 'c08a35' if i else BRIGHT); tint(.6, STEEL); rev(ALLOY, [(.18, .055), (.29, .055), (.29, 0)], 14)
def niche():
    """What the hole shows: the hydraulic set that moves the bridge and the arm. Bottles under pressure, a valve block, and the pump's motor with its gears."""
    ya,yb,za,zb=HOLE; x,xb=X1,X1-DEEP
    tint(.55,D); block(xb-.02,xb+.02,ya-.02,yb+.02,za-.02,zb+.02,COAT); tint(.80,D); [block(xb,x-.005,p-.03,p+.03,za,zb,COAT) for p in (ya,yb)]; tint(.75,D); block(xb,x-.005,ya,yb,za-.03,za+.03,COAT); tint(.6,D); block(xb,x-.005,ya,yb,zb-.03,zb+.03,COAT)
    tint(.95,D); [block(x-.03,x+.07,p-.08,p+.08,za-.08,zb+.08,COAT) for p in (ya,yb)]; [block(x-.03,x+.07,ya,yb,q-.08,q+.08,COAT) for q in (za,zb)]; tint(.5,STEEL); near() and [box(ALLOY,(x+.075,p,za+(zb-za)*i/6),(.02,.06,.06)) for p in (ya,yb) for i in range(7)]
    tint(1.25,'fff0d2'); block(xb+.03,xb+.10,ya+.2,yb-.2,zb-.09,zb-.045,COAT); bx=xb+.25; f=za+.03
    # Three bottles on a rail, each strapped to the wall and piped to the valve block.
    ys=(5.08,5.50,5.92); tint(.85,D); block(xb,xb+.42,ys[0]-.24,ys[-1]+.24,f,f+.10,COAT)
    for y in ys:
        with here(bx,y,f+.10): tint(.97,ORANGE); rev(COAT,[(0,.10),(.05,.165),(1.28,.165),(1.40,.12),(1.46,.05)],26); tint(.75,STEEL); rev(ALLOY,[(1.44,.05),(1.56,.05),(1.56,.075),(1.62,.075),(1.62,0)],14); tint(.9,D); far() or [rev(COAT,[(q,.16),(q,.182),(q+.07,.182),(q+.07,.16)],26) for q in (.34,.98)]
        tint(.6,STEEL); far() or tube(ALLOY,[(bx,y,f+1.70),(bx,y,f+1.86),(bx,6.42,f+1.86)],.028,8,.07)
    # The valve block: rows of valves with blue and black coils, two gauges, pipes down to the pump.
    p0,p1=6.36,7.16; tint(.88,BRIGHT); block(xb,xb+.26,p0,p1,3.05,4.42,ALLOY)
    for i in range(4):
        z=3.20+.29*i; tint(.85,STEEL); far() or block(xb+.26,xb+.34,p0+.08,p1-.08,z-.07,z+.07,ALLOY); tint(1.,'2f6f9c' if i%2 else '2a2e31'); [block(xb+.27,xb+.40,q-.09,q+.09,z-.08,z+.08,COAT) for q in (p0+.17,p1-.17)]
    [gauge((xb+.27,q,4.32),'X',.075) for q in (p0+.22,p1-.22)]
    tint(.62,STEEL); far() or [tube(ALLOY,[(xb+.14,q,3.06),(xb+.14,q,2.74-.075*i),(xb+.14,7.50,2.74-.075*i)],.030,8,.07) for i,q in enumerate((p0+.18,p0+.40,p0+.62))]
    # The pump's drive: two wheels in mesh and the motor's end above them.
    c2=PUMP[1]
    with lying((xb,c2[0],c2[1]),'X'): tint(.98,W); rev(COAT,[(0,.33),(.06,.33),(.09,.30),(.09,0)],32); bolts_round(.27,.095,8,.04)
    # The pump below, which the pipes enter; a box with the motor's switch above.
    tint(.95,D); block(xb,xb+.32,7.48,8.42,2.50,2.77,COAT); tint(.6,STEEL); [rod((0,q,2.63),'X',.075,xb+.31,xb+.37,ALLOY,12) for q in (7.72,8.18)]; tint(.92,D); far() or rod((0,7.93,3.26),'X',.10,xb,xb+.135,COAT,14)
    tint(.98,W); block(xb,xb+.20,7.38,7.80,3.98,4.50,COAT); tint(1.,SAFETY); far() or block(xb+.20,xb+.207,7.48,7.70,4.24,4.40,COAT); tint(.35); far() or tube(BLACK,[(xb+.10,7.80,4.10),(xb+.10,c2[0]-.31,4.06)],.025,8,.05)
def east():
    x=X1; niche(); [cover('x',x,a,a+1.25,.75,1.85,W) for a in (1.3,2.75,5.75,7.0)]; louvres('x',x,1.8,4.2,2.6,3.9,D,.5); curtain('x',x,OUT-.48,OUT+.48,.50,1.32,D,4); trough(15.55,D,curls=20,m=COAT); lit(TEAL,lambda m:block(x-.005,x+.012,1.9,4.1,4.25,4.30,m))
def top():
    """On the hump the arch's hatches go on; on the flat back stand the filter's outlets and a cooler."""
    [cover('z',6.50,a,q,2.62,4.0,D,1.05) for a,q in ((11.05,11.85),(12.40,13.95))]
    hulk([(12.35,6.05),(14.0,6.05),(14.0,6.34),(13.8,6.50),(12.55,6.50),(12.35,6.34)],5.85,8.75,'Y',D,.95,.10,skin=(9.,9.,.34,0)); louvres('-x',12.35,6.1,8.5,6.10,6.30,D,.7)
    for y in (6.62,7.98):
        with here(13.17,y,6.48): tint(.95,W); rev(COAT,[(0,.46),(.12,.46),(.15,.42),(.15,.37),(.03,.37)],32); tint(.14); rev(BLACK,[(.04,.38),(.04,0)],28); tint(.6,STEEL); far() or [box(ALLOY,(.19*math.cos(t),.19*math.sin(t),.07),(.34,.10,.015),t) for t in (math.tau*i/6 for i in range(6))]; near() and [bar(COAT,(.39*math.cos(t),.39*math.sin(t),.15),(-.39*math.cos(t),-.39*math.sin(t),.15),.018) for t in (0,math.pi/2)]
    pan(14.55,15.45,6.0,8.6,6.05,6.42,W,None,.06); louvres('-y',6.0,14.65,15.35,6.12,6.34,D,.5); [cover('z',6.42,14.65,15.35,p,p+1.1,W,.95) for p in (6.15,7.35)]
    tint(.35); far() or [tube(BLACK,[(x,5.95,6.28),(x,5.45,6.28),(x,5.05,6.45),(x,4.6,6.62),(x,4.3,6.50)],.045,10,.16) for x in (12.75,12.92)]
TEND = (9.74, 4.75, .74)                        # the robot's foot
def tend():
    """The robot that changes the arm's heads, drawn from its own foot. The game turns it about that foot."""
    robot((0, 0, 0), (0, 0, 1.01), (-.31, .25, 2.71), (-.91, .10, 2.31), (-1.0, .06, 1.88), A, 1, .95); tint(.9, D); bar(COAT, (-1.0, .06, 1.90), (-1.02, .05, 1.68), .18, .18)
    with here(-1.02, .05, 1.36): fluted(.07, .32, 2, BRIGHT)
def footing(): x, y, z = TEND; tint(.9, D); block(x-.42, x+.45, y-.45, y+.45, FLOOR, z, COAT)
def goods():
    """In at the west end, through the wall by the tunnel, along the inside of the wall past the table, through the extension, out under the overhang."""
    ro=lambda p,q,w,legs:rollers(p,q,w,D,legs,COAT,.27,ALLOY,.19,.055); e=CX0+.03; z=TOP_Z
    ro((0,LINE,z),(e,LINE,z),1.0,(.3,1.9))
    for i,x in enumerate((.15,1.30)): steel_block(x,x+.90,LINE-.40,LINE+.40,z,.44,.75-.07*i)
    ro((2.72,INNER,z),(X0+.05,INNER,z),.80,(.2,2.2,4.3,6.4,7.7)); tint(.9,D); block(2.58,2.72,INNER-.46,INNER+.46,T,1.10,COAT); [steel_block(x,x+.85,INNER-.34,INNER+.34,z,.36,.70-.04*i) for i,x in enumerate((2.90,4.75,6.55))]
    with here(9.0,INNER,z+.005): gearwheel(.33,.22,0.,ALLOY,22)
    ro((OUT_X-.62,LINE,z),(16,LINE,z),1.0,(.25,1.7,3.35)); tint(.9,D); block(OUT_X-.78,OUT_X-.62,LINE-.52,LINE+.52,T,1.10,COAT)
    for x in (13.1,14.25,15.35):
        with here(x,LINE,z+.005): gearwheel(.42,.24,0.,ALLOY,24)
    tint(.96,ORANGE); far() or [block(x-.04,x+.04,LINE+s*.55-.05,LINE+s*.55+.05,.62,.83,COAT) for x in (.05,15.95) for s in (-1,1)]
def fixed():
    spots = [near_to((-1., -.3), 3.6)]; slab(T, lambda x, y: .28*max(f(x, y) for f in spots), 17)
    with placed(PLOT_AT): walls(); bed_(); tunnels(); coolant(); goods(); fill(); extension(); footing()


LEAN = Matrix.Rotation(math.atan2(HOLD[0]-PULL[0], PULL[1]-HOLD[1]), 4, 'X')   # the wrist's cylinders at rest
PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutBridge', None, at(BX, 0.), bridge), ('CutSlide', 'CutBridge', Matrix.Translation(V((RX-BX, RY, 0))), ram), ('CutTurret', 'CutSlide', Matrix.Translation(V((0, 0, TURN_Z))), turret), ('CutWrist', 'CutTurret', Matrix.Translation(V((0, 0, HINGE-TURN_Z))), wrist),
    ('CutJack', 'CutTurret', Matrix.Translation(V((0, PULL[0], HINGE-TURN_Z+PULL[1]))) @ LEAN, jack), ('CutPlunger', 'CutTurret', Matrix.Translation(V((0, HOLD[0], HINGE-TURN_Z+HOLD[1]))) @ LEAN, plunger), ('CutStone', 'CutWrist', Matrix.Translation(V((0, 0, WZ-HINGE))), wheel_), ('CutTurn', None, at(RX, C, FLOOR), turntable),
    ('CutTend', None, at(*TEND), tend)]+[(f'CutPump{i}', None, at(X1-DEEP+.13, *PUMP[i][:2]), lambda i=i: pump_wheel(i)) for i in (0, 1)]

if __name__ == '__main__': build(PARTS, 'machine_tool_g4', 7.1, shop.MARKS)
