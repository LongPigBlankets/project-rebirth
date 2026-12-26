"""Machine Tool G1 on its 16 x 10 m plot: a log rides a carriage past a great round saw that an old tractor turns. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/great_saw_builder.py -- --output assets/buildings/cutter

How it works. Logs come in on the rollers along the back edge. A chain hoist lifts one across to the carriage; its beam reaches out over the
rollers, so that nothing stands behind them. A rope hauls the carriage east past the saw, whose shaft passes over the log. The saw takes a board
off the side that faces the rollers: the board falls on skids and slides on to them, and leaves by the east edge. The tractor burns wood gas from
the drum behind it and turns the saw's shaft by a flat belt. The same shaft turns a band saw on two car wheels, and the fan. The band saw trims
boards from the pile in front of it on to rollers that fall northwards, over the trough, to the goods line. The fan draws the sawdust through a covered
channel under the rails into a cyclone made from an old tank, which drops it into the trough at the middle of the east edge.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_tool_kit import *

SX, FACE, SZ, R = 8.6, 7.56, 2.2, 1.38               # the saw: where it stands, its plane, its shaft's height, its radius
LOG, LONG, START = .48, 3.6, 4.6                     # the log's radius and length, and where the carriage starts
CUT = .36; LOG_Y, MID = FACE-.01-CUT, 1.42           # how far from its middle the log is cut, and where that middle runs
RAILS = (6.12, 7.28)
DRIVE = (4.1, 2.95, 1.2); FAN = (9.9, 3.30, 1.4)     # the tractor's pulley and the fan's
BX, BY, LOW, HIGH, CAR = 14.38, 2.15, .85, 2.55, .42 # the band saw and its two car wheels
FEED = BX+CAR                                        # its blade, and the middle of the rollers behind it


# ------------------------------------------------------------------ what moves
def blade(r, teeth=44, clean=.95):
    """Round the local Z axis; the teeth lean the way it turns."""
    c, d = lin('c9ced0', clean), lin('a9aaa8', .9*clean); rev(ALLOY, [(-.009, 0), (-.009, r*.5), (-.009, r*.93), (.009, r*.93), (.009, r*.5), (.009, 0)], 56, [d, blend(d, STAIN, .12), c, c, blend(d, STAIN, .12), d]); tint(.62); [rev(IRON, [(-z, 0), (-z, q), (z, q), (z, 0)], 24) for z, q in ((.035, .24), (.06, .15))]
    n = teeth if near() else teeth//2 if not far() else 0; tint(clean, 'c9ced0')
    for i in range(n):
        t, u = math.tau*i/n, math.tau*(i+.7)/n; p = [(r*.92*math.cos(t), r*.92*math.sin(t)), (r*.92*math.cos(u), r*.92*math.sin(u)), (r*math.cos(u), r*math.sin(u))]; q = [(a, b, z) for z in (-.011, .011) for a, b in p]
        faces(ALLOY, q, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    bolts(.06, .11, 6, .035)
def turning():
    """The saw with its shaft and the three pulleys on it, seen from the saw's middle."""
    with placed(AXIS['Y']):
        blade(R); tint(.85, BRIGHT); rev(ALLOY, [(2.35-FACE, 0), (2.35-FACE, .06), (.66, .06), (.66, 0)], 14); pulley(2.95-FACE, .42, .22, GREEN); pulley(2.55-FACE, .30, .18, GREEN); pulley(3.30-FACE, .22, .16, GREEN)
        tint(.6); [rev(IRON, [(z-.05, .06), (z-.05, .11), (z+.05, .11), (z+.05, .06)], 16) for z in (3.52-FACE, 5.62-FACE)]
def engine_wheel():
    with placed(AXIS['Y']): pulley(0., .34, .22, RED); tint(.65); rev(IRON, [(-.72, 0), (-.72, .05), (.14, .05), (.14, 0)], 12)
def fan_wheel():
    with placed(AXIS['Y']): pulley(0., .16, .16, RED); tint(.65); rev(IRON, [(-.10, 0), (-.10, .035), (.36, .035), (.36, 0)], 12)
def carwheel(shaft):
    with placed(AXIS['Y']):
        wheel(CAR, .20); tint(.65); rev(IRON, [(-.16, 0), (-.16, .05), (shaft, .05), (shaft, 0)], 12)
        if shaft > .3: pulley(2.55-BY, .28, .16, GREEN)
def carriage():
    """Drawn round the middle of its load: x along the track, y and z as in the plot."""
    L = 4.0; tint(.74, GREEN); [ibeam(PAINT, (-L/2, y, .70), (L/2, y, .70), .16, .12) for y in (6.05, 7.36)]
    for x in (-1.85, -1.2, 0, 1.2, 1.85): tint(.66, GREEN); bar(PAINT, (x, 6.0, .71), (x, 7.42, .71), .12, .13)
    for x in (-1.2, 0, 1.2):
        tint(.72); bar(RUST, (x, 6.02, .86), (x, 7.42, .86), .20, .16); tint(.80, GREEN); y = LOG_Y-LOG-.01                        # a bunk, and the knee that holds the log against the saw
        g.hexa(PAINT, [(x+u*.09, q, z) for z, a in ((.94, .34), (1.74, .13)) for u, q in ((-1, y-a), (1, y-a), (1, y), (-1, y))]); tint(.6); bar(IRON, (x, y-.10, 1.70), (x, LOG_Y+.05, 1.93), .06, .035); bar(IRON, (x, LOG_Y+.05, 1.94), (x, LOG_Y+.05, 1.84), .04, .04); far() or [box(IRON, (x+u*.05, y-.34, z), (.035, .03, .035)) for u in (-1, 1) for z in (1.0, 1.12)]
    planks(-1.95, 1.95, 6.0, 6.26, .80, 'x', .13, .04, WOOD, 6)
    for x in (-1.5, 1.5):
        tint(.6); tube(IRON, [(x, 6.0, .54), (x, 7.40, .54)], .035, 8)
        for y, s in zip(RAILS, (1, -1)):
            with lying((x, y, .54)): tint(.55); rev(IRON, [(-.075, 0), (-.075, .23 if s < 0 else .18), (-.056, .23 if s < 0 else .18), (-.052, .18), (.052, .18), (.056, .23 if s > 0 else .18), (.075, .23 if s > 0 else .18), (.075, 0)], 20)
            tint(.7, GREEN); far() or box(PAINT, (x, y+(-.10 if y < 7 else .10)*-1, .59), (.20, .05, .16))
    log((-LONG/2, LOG_Y, MID), (LONG/2, LOG_Y, MID), LOG, 3, CUT)
def slice_(): board(LONG, .08, 2*math.sqrt(LOG**2-CUT**2)-.01)


# ------------------------------------------------------------------ what stands still
def track():
    for y in RAILS: tint(.62); ibeam(RUST, (2.0, y, .30), (14.15, y, .30), .13, .10); tint(.95, STEEL_); box(ALLOY, (8.07, y, .357), (12.15, .045, .006))
    tint(.55); [bar(WOOD, (x, 5.86, T+.045), (x, 7.50, T+.045), .20, .09) for x in [2.2+.80*i for i in range(16)] if abs(x-9.25) > .30]
    for x in (2.0, 14.2): tint(.7, RED); [bar(PAINT, (x, y, T), (x, y, .74), .12, .12) for y in RAILS]; bar(PAINT, (x, 6.0, .72), (x, 7.4, .72), .14, .14)
    # A rope hauls the carriage: from a hand winch, under the carriage, round a wheel at the far end.
    tint(.45); [bar(IRON, (1.15, 6.7+q, .47), (13.98, 6.7+q, .47), .018) for q in (-.10, .10)]
    with here(13.95, 6.7, .47): tint(.7); rev(IRON, [(-.03, 0), (-.03, .12), (.03, .12), (.03, 0)], 16)
    tint(.6); bar(IRON, (13.95, 6.7, T), (13.95, 6.7, .44), .08); bar(IRON, (13.95, 6.7, .20), (14.2, 6.7, .5), .06)
    for y in (6.28, 7.12): tint(.72, BLUE); g.hexa(PAINT, [(1.0+u*w, y+v*.05, z) for z, w in ((T, .32), (.86, .12)) for u, v in SQUARE])
    with lying((1.0, 6.7, .62)): tint(.7); rev(WOOD, [(-.36, 0), (-.36, .14), (.36, .14), (.36, 0)], 18); tint(.6); [rev(RUST, [(z-.02, .10), (z-.02, .25), (z+.02, .25), (z+.02, .10)], 20) for z in (-.34, .34)]; rev(IRON, [(-.52, 0), (-.52, .03), (.52, .03), (.52, 0)], 10)
    with lying((1.0, 6.18, .62), '-Y'): tint(.8); handwheel(.36, 5, RUST, .025)
def gallows():
    """The hoist: a pair of leaning legs in front, a portal behind the carriage wide enough for a log to pass, and a beam that reaches over the rollers."""
    m = WOOD; X = START; tint(.80)
    [bar(m, (X+s*1.35, 5.35, T), (X+s*.10, 5.35, 5.02), .22) for s in (-1, 1)]; tint(.7); bar(m, (X-.95, 5.35, 1.9), (X+.95, 5.35, 1.9), .13, .16)
    for x in (2.05, 7.0): tint(.78); bar(m, (x, 7.98, T), (x, 7.98, 4.78), .22); tint(.66); s = 1 if x < X else -1; bar(m, (x, 7.98, 3.75), (x+s*.95, 7.98, 4.70), .14); tint(.7); box(CON, (x, 7.98, T+.05), (.42, .42, .10)); tint(.5); far() or [box(IRON, (x, 7.98, z), (.25, .25, .07)) for z in (.42, 4.62)]
    [(tint(.7), box(CON, (X+s*1.35, 5.35, T+.05), (.42, .42, .10))) for s in (-1, 1)]
    tint(.76); bar(m, (1.80, 7.98, 4.84), (7.25, 7.98, 4.84), .20, .24); tint(.82); bar(m, (X, 5.0, 5.08), (X, 9.42, 5.08), .22, .26); tint(.68); far() or bar(m, (X, 7.98, 4.72), (X, 7.98, 4.96), .30, .30)
    tint(.5); far() or [box(IRON, (X, y, 5.08), (.25, .10, .29)) for y in (5.35, 7.98, 9.30)]
    # The hoist, with its chains round the log that is next.
    tint(.6); [box(IRON, (X+s*.13, LINE, 4.93), (.03, .24, .40)) for s in (-1, 1)]; tint(1., YELLOW); box(PAINT, (X, LINE, 4.52), (.34, .30, .40)); tint(.5); rod((X, LINE, 4.52), 'Y', .11, -.19, .19, IRON, 14); z = TOP_Z+LOG
    chain((X, LINE, 4.34), (X, LINE, 3.02), .001, .001, (0, 1, 0)); tint(.6); box(IRON, (X, LINE, 2.94), (.12, .10, .20))
    for s in (-1, 1):
        a, b = V((X+s*.05, LINE, 2.88)), V((X+s*1.0, LINE, z+LOG+.02)); chain(a, b, .001, .001, (0, 1, 0)); k = 12 if near() else 7; p = [(X+s*1.0, LINE+(LOG+.03)*math.sin(t), z+(LOG+.03)*math.cos(t)) for t in (math.tau*i/k for i in range(k+1))]; far() or [bar(IRON, V(u), V(v), .045, .03) for u, v in zip(p, p[1:]) if min(u[2], v[2]) > TOP_Z-.02]
    log((X-LONG/2, LINE, z), (X+LONG/2, LINE, z), LOG-.01, 11)
def line():
    rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, RED, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7))
    # Skids that bring the boards down from the saw.
    for x in (10.45, 11.45, 12.45, 13.35): tint(.7); g.hexa(RUST, [(x+u*.06, y, z) for y, a in ((7.70, .90), (8.40, .81)) for u, z in ((-1, a-.14), (1, a-.14), (1, a), (-1, a))]); tint(.62); bar(RUST, (x, 7.80, T), (x, 7.80, .76), .10)
    tint(.6); bar(RUST, (10.40, 7.80, .50), (13.40, 7.80, .50), .06)
    for i, (y, z, x) in enumerate(((8.74, 0, 7.0), (9.24, 0, 7.12), (8.98, 1, 7.06))): board(2.0, .44, .075, x+1.45, y, TOP_Z+.04+z*.08, .92+.04*i)
def saw_frame():
    # South of the track the shaft runs in two bearings on a crib of sleepers in an iron frame; the third bearing stands beside the skids.
    for y in (3.72, 5.40):
        for s in (-1, 1): tint(.70, GREEN); bar(PAINT, (SX+s*.52, y, T), (SX+s*.24, y, 1.98), .16, .16)
        tint(.74, GREEN); bar(PAINT, (SX-.36, y, 1.98), (SX+.36, y, 1.98), .24, .14); tint(.55); box(IRON, (SX, y, 2.12), (.40, .20, .14)); box(IRON, (SX, y, 2.24), (.26, .19, .16)); far() or [box(IRON, (SX+s*.16, y, 2.22), (.05, .05, .09)) for s in (-1, 1)]; rod((SX, y, 2.34), 'Z', .03, 0, .09, IRON, 8)
        tint(.62, GREEN); bar(PAINT, (SX-.47, y, .55), (SX+.47, y, .55), .10, .12)
    for s in (-1, 1): tint(.66, GREEN); bar(PAINT, (SX+s*.50, 3.72, .32), (SX+s*.50, 5.40, .32), .14, .16); bar(PAINT, (SX+s*.28, 3.72, 1.86), (SX+s*.28, 5.40, 1.86), .12, .12); bar(PAINT, (SX+s*.48, 3.80, .42), (SX+s*.31, 5.32, 1.78), .09)
    tint(.68); [box(WOOD, (SX, 4.56, z), (.62-.10*z, 1.3, .20)) for z in (.27, .49, .71)]
    y = 8.05; tint(.72, GREEN); g.hexa(PAINT, [(SX+u*w, y+v*.12, z) for z, w in ((T, .40), (2.04, .16)) for u, v in SQUARE]); tint(.55); box(IRON, (SX, y, 2.18), (.30, .22, .30)); box(IRON, (SX, y, T+.02), (.96, .34, .04))
    # Behind the saw a wedge keeps the cut open, and a guard of plate covers its top.
    tint(.72, RED); k = 14 if not far() else 6; p = [V((SX+(R+.10)*math.cos(t), FACE+.10, SZ+(R+.10)*math.sin(t))) for t in (math.radians(18+144*i/k) for i in range(k+1))]; [bar(PAINT, a, b, .05, .05) for a, b in zip(p, p[1:])]
    tint(.66, RED); [bar(PAINT, V((SX, FACE+.16, SZ+.12))+V((c*.10, 0, 0)), V((SX+(R+.10)*math.cos(t), FACE+.12, SZ+(R+.10)*math.sin(t))), .06, .03) for t, c in ((math.radians(55), 1), (math.radians(90), 0), (math.radians(125), -1))]; box(PAINT, (SX, FACE+.24, SZ+.12), (.26, .26, .05))
    tint(.7); g.hexa(ZINC, [(SX+1.42, FACE-.007, .80), (SX+1.62, FACE-.007, .80), (SX+1.62, FACE+.007, .80), (SX+1.42, FACE+.007, .80), (SX+1.46, FACE-.007, 1.76), (SX+1.58, FACE-.007, 1.76), (SX+1.58, FACE+.007, 1.76), (SX+1.46, FACE+.007, 1.76)]); tint(.6); bar(RUST, (SX+1.52, FACE, T), (SX+1.52, FACE, .82), .08)
def tyre_at(x, y, r, w, rim, lug):
    with lying((x, y, T+r)): wheel(r, w, rim, lug)
def tractor():
    Y = 1.82; far() or [(tint(.66), box(WOOD, (x+s*.62, y, T+.08), (.22, .62, .16))) for x, y in ((2.5, 1.0), (2.5, 2.65)) for s in (-1, 1)]
    for y in (1.0, 2.65): tyre_at(2.5, y, .78, .40, RED, True)
    for y in (1.18, 2.46): tyre_at(5.2, y, .42, .22, IVORY, False)
    tint(.6); rod((2.5, 0, .93), 'Y', .09, 1.0, 2.65, IRON, 12); bar(IRON, (5.2, 1.18, .60), (5.2, 2.46, .60), .10, .12); bar(IRON, (5.2, Y, .60), (5.2, Y, .95), .22, .20)
    tint(.56, RED); g.hexa(PAINT, [(x, Y+s*w, z) for z, w in ((.68, .20), (1.36, .30)) for x, s in ((1.95, -1), (3.2, -1), (3.2, 1), (1.95, 1))]); tint(.55); block(3.2, 5.0, Y-.20, Y+.20, .72, 1.28, IRON); tint(.6); block(5.0, 5.52, Y-.14, Y+.14, .84, 1.06, IRON)
    # The bonnet, open at the sides.
    tint(.62, RED); q = ((-.32, 1.28), (-.33, 1.62), (-.24, 1.80), (0, 1.86), (.24, 1.80), (.33, 1.62), (.32, 1.28)); cap = [(x, Y+u*k, 1.28+(z-1.28)*k) for x, k in ((3.12, 1.05), (5.35, 1.), (5.50, .95)) for u, z in q]; n = len(q); c = [lin(RED, .60*(1.1 if 1 < i % n < 5 else .85)) for i in range(len(cap))]
    faces(PAINT, cap, [(j*n+i, (j+1)*n+i, (j+1)*n+i+1, j*n+i+1) for j in range(2) for i in range(n-1)], True, c); faces(PAINT, cap[-n:], [tuple(range(n))], False, c[-n:]); faces(PAINT, cap[:n], [tuple(reversed(range(n)))], False, c[:n])
    tint(.40); box(BLACK, (5.505, Y, 1.50), (.02, .44, .36)); tint(.7); far() or [box(ZINC, (5.518, Y+.07*i, 1.50), (.012, .018, .36)) for i in range(-3, 4)]; tint(.95, 'e8e2c8'); [drumlike((5.42, Y+s*.42, 1.42), 'X', .09, -.08, .05, PAINT, 14) for s in (-1, 1)]
    if not far():
        for i in range(4): x = 3.45+.38*i; tint(.55); tube(RUST, [(x, Y-.19, 1.16), (x, Y-.33, 1.16)], .035, 8); tint(.6); box(IRON, (x, Y+.24, 1.08), (.10, .09, .22))
        tint(.6); tube(RUST, [(3.40, Y-.34, 1.16), (4.66, Y-.34, 1.16)], .05, 10); drumlike((4.80, Y+.28, .98), 'X', .09, -.16, .16, IRON, 12)
    tint(.6); tube(RUST, [(3.75, Y-.05, 1.82), (3.75, Y-.05, 2.75)], .045, 10); tube(RUST, [(3.75, Y-.05, 2.05), (3.75, Y-.05, 2.45)], .075, 12); tint(.55); drumlike((4.45, Y+.10, 1.84), 'Z', .06, 0, .22, IRON, 12)
    for s, y in ((-1, 1.0), (1, 2.65)):                       # mudguards
        k = 8 if not far() else 4; p = [V((2.5+.88*math.cos(t), 0, .93+.88*math.sin(t))) for t in (math.radians(28+130*i/k) for i in range(k+1))]; tint(.58, RED)
        for a, b in zip(p, p[1:]): d = (b-a).cross(V((0, 1, 0))).normalized()*.012; g.hexa(PAINT, [e+w+V((0, y+u*.23, 0)) for w in (-d, d) for e, u in ((a, -1), (b, -1), (b, 1), (a, 1))])
        tint(.52, RED); c = V((2.5, y-s*.23, .93)); [faces(PAINT, [c+V((0, e, .30)), p[i]+V((0, y-s*.23+e, 0)), p[i+1]+V((0, y-s*.23+e, 0))], [(0, 1, 2)]) for i in range(k) for e in (-.006, .006)]; bar(PAINT, c+V((0, 0, .3)), c+V((0, -s*.32, .1)), .10)
    tint(.6); bar(IRON, (2.35, Y, 1.36), (2.20, Y, 1.66), .06); tint(.56, RED); box(PAINT, (2.15, Y, 1.70), (.42, .46, .05)); g.hexa(PAINT, [(x, Y+u*.23, z) for z, x0, x1 in ((1.70, 1.92, 1.97), (2.02, 1.83, 1.87)) for x, u in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))]); tint(.55); bar(IRON, (3.15, Y, 1.62), (2.84, Y, 2.0), .04)
    with spot((2.84, Y, 2.0), (-.63, 0, .77)): tint(.45); handwheel(.21, 3, BLACK, .018)
    tint(.65); block(DRIVE[0]-.17, DRIVE[0]+.17, Y+.20, Y+.42, 1.05, 1.36, IRON)
    # Wood gas from offcuts, in an old boiler on blocks.
    with here(.82, Y, T):
        tint(.72); [box(CON, (a*.24, b*.24, .09), (.36, .30, .18)) for a, b in SQUARE]; shell([(.20, .42), (1.10, .42)], '6a4a38', 26, .95, RUST, .5); shell([(1.10, .42), (2.05, .42)], '6a4a38', 26, 1.05, RUST, .4); tint(.62); [hoop(z, .42, .06, .025, RUST, 26) for z in (.22, 1.10, 2.02)]; rev(RUST, [(2.05, .44), (2.09, .44), (2.18, .16), (2.18, 0)], 26); tint(.6); rev(IRON, [(2.16, .12), (2.30, .12), (2.30, .08)], 16)
        tint(.5); box(IRON, (0, -.42, .55), (.30, .06, .26)); tint(.2); box(BLACK, (0, -.455, .55), (.20, .02, .16))
    tint(.72); y = 1.33; tube(RUST, [(1.18, Y-.18, 1.95), (1.62, y, 1.95), (4.35, y, 1.95), (4.35, y, 1.52), (4.35, Y-.31, 1.52)], .065, 12, .14); far() or bar(IRON, (2.5, y, 1.80), (2.5, y, 1.90), .05)
def bandsaw():
    x0, y = BX-CAR-.56, BY; tint(.62); block(x0-.12, 15.35, y-.55, y+.62, T, T+.10, IRON); tint(.80, GREEN); block(x0, x0+.28, y-.18, y+.18, T+.10, 3.10, PAINT); g.hexa(PAINT, [(x, y+u*.12, z) for x, a, b in ((x0+.27, 2.62, 3.06), (BX+.10, 2.98, 3.10)) for u, z in ((-1, a), (1, a), (1, b), (-1, b))]); tint(.6)
    for z in (LOW, HIGH): tint(.62); bar(IRON, (x0+.26, y+.17, z), (BX+.07, y+.17, z), .14, .14)                                 # arms that hold the wheels
    bar(IRON, (BX, y+.14, 3.0), (BX, y+.14, HIGH), .09); tint(.95, BRIGHT); [bar(ALLOY, (BX+s*(CAR+.004), y, LOW), (BX+s*(CAR+.004), y, HIGH), .006, .05) for s in (-1, 1)]
    k = 10 if near() else 6; [flat_band((BX, y, z), s, k) for z, s in ((LOW, -1), (HIGH, 1))]
    tint(.70); z = 1.40                                                                                                           # the table, with a slot for the blade
    for a, b, c, d in ((x0+.36, FEED-.02, y-.80, y+.85), (FEED+.02, 15.45, y-.80, y+.85), (FEED-.02, FEED+.02, y-.80, y-.05), (FEED-.02, FEED+.02, y+.05, y+.85)): block(a, b, c, d, z-.05, z, RUST)
    tint(.62); [bar(RUST, (a, b, T), (a, b, z-.05), .08) for a in (15.36, x0+.46) for b in (y-.70, y+.75)]; tint(.8, BRIGHT); far() or bar(ZINC, (FEED+.22, y-.75, z+.04), (FEED+.22, y+.75, z+.04), .04, .08)
    tint(.98, SAPWOOD); box(CON, (FEED, y-.36, z+.037), (.34, .62, .07)); tint(.72, RED); far() or block(BX+CAR-.05, BX+CAR+.05, y-.06, y+.06, 1.72, 2.05, PAINT)
    if not far(): # a guard of mesh beside the wheels
        tint(.55); [bar(IRON, (x0+.34+.055*i, y-.16, 1.52), (x0+.34+.055*i, y-.16, 2.0), .012) for i in range(5)]
    # Rollers that fall to the goods line and carry the trimmed boards over the trough.
    rollers((FEED, 3.02, 1.38), (FEED, 8.43, .90), .80, GREEN, (.12, 1.35, 2.70, 4.10, 5.05)); tilted_board()
def flat_band(c, s, k):
    p = [V((c[0]+(CAR+.004)*math.cos(t), c[1], c[2]+s*(CAR+.004)*math.sin(t))) for t in (math.pi*i/k for i in range(k+1))]; tint(.95, BRIGHT); [bar(ALLOY, a, b, .05, .006) for a, b in zip(p, p[1:])]
def tilted_board():
    fall = (.90-1.38)/(8.43-3.02); h = lambda y: 1.38+fall*(y-3.02)
    for x, a, b in ((FEED-.18, 5.6, 7.3), (FEED+.19, 5.5, 7.25)): tint(.97, SAPWOOD); g.hexa(CON, [(x+u*.165, y, h(y)+z) for y in (a, b) for u, z in ((-1, .004), (1, .004), (1, .066), (-1, .066))])
def dust():
    tint(.70); g.hexa(ZINC, [(x, y, z) for z, a, b, c, d in ((T, 8.95, 9.50, 7.45, 7.72), (.74, 8.05, 9.50, 7.45, 7.72)) for x, y in ((a, c), (b, c), (b, d), (a, d))]); tint(.35); box(BLACK, (8.78, 7.585, .742), (1.36, .20, .006))
    tint(.60); block(9.0, 9.5, 4.70, 7.46, T, T+.035, RUST); far() or [(tint(.7), box(RUST, (9.25, 4.95+.55*i, T+.04), (.50, .02, .012))) for i in range(5)]                           # the covered channel under the rails
    fx, fy, z = FAN[0], 3.95, FAN[2]; tint(.74); tube(ZINC, [(9.25, 4.95, T), (9.25, 4.95, z), (fx, 4.95, z), (fx, fy+.22, z)], .17, 16, .24)
    with lying((fx, fy, z)): shell([(-.20, .54), (.20, .54)], GREEN, 32, .95, stain=.35); tint(.82, GREEN); rev(PAINT, [(-.20, .05), (-.20, .54)], 32); rev(PAINT, [(.20, .54), (.20, .17)], 32); tint(.6); hoop(-.20, .54, .05, .02, RUST, 32); hoop(.20, .54, .05, .02, RUST, 32); near() and bolts(.21, .48, 12, .03)
    tint(.70, GREEN); [g.hexa(PAINT, [(fx+s*.30+u*w, fy+v*.20, a) for a, w in ((T, .12), (1.05, .06)) for u, v in SQUARE]) for s in (-1, 1)]; tint(.62); block(fx-.50, fx+.50, 3.12, 4.25, T, T+.08, RUST); tint(.66, GREEN); bar(PAINT, (fx, 3.52, T), (fx, 3.52, z-.05), .14, .10); tint(.55); box(IRON, (fx, 3.52, z), (.16, .12, .14)); tint(.8, GREEN); block(fx+.02, fx+.50, fy-.17, fy+.17, z+.30, z+.72, PAINT)
    X, Y, r = 13.30, OUT, .72; tint(.76); tube(ZINC, [(fx+.26, fy, z+.70), (fx+.26, fy, 3.95), (X-.35, Y-r+.18, 3.95)], .155, 18, .45)
    with here(X, Y):
        shell([(2.75, r), (4.45, r)], '9a968c', 36, .95, ZINC, .55); tint(.68); rev(RUST, [(4.45, r+.04), (4.49, r+.04), (4.80, .20), (4.80, .16)], 36); rev(ZINC, [(4.78, .17), (4.98, .17)], 18); rev(RUST, [(5.04, .28), (5.07, .28), (5.16, 0)], 22); [bar(RUST, (.15*math.cos(t), .15*math.sin(t), 4.95), (.15*math.cos(t), .15*math.sin(t), 5.06), .025) for t in (.5, 2.6, 4.7)]
        c = lin('8f7f70', .85); rev(RUST, [(1.35, .17), (2.75, r)], 36, [blend(c, STAIN, .5), c]); tint(.64); [hoop(q, w, .06, .03, RUST, 36) for q, w in ((2.75, r), (4.45, r), (2.05, .45))]; rev(RUST, [(.86, .16), (1.35, .16)], 18)
        for s, u in SQUARE: tint(.70); bar(RUST, (s*.64, u*.62, T), (s*.55, u*.52, 3.35), .09)
        for a, b in ((-1, -1), (1, -1)) if not far() else (): bar(RUST, (a*.63, b*.61, .95), (-a*.58, b*.56, 2.45), .045); bar(RUST, (a*.63, .61, .95), (-a*.58, .56, 2.45), .045)
        for u in (-1, 1): bar(RUST, (-.58, u*.55, 2.62), (.58, u*.55, 2.62), .07); bar(RUST, (u*.58, -.55, 2.62), (u*.58, .55, 2.62), .07)
    trough(12.80, fill='d2a970')
    # What the fan does not catch lies by the saw.
    for x, y, a, h in ((8.7, 6.6, .75, .10), (7.6, 5.55, .50, .06), (10.4, 7.05, .55, .07), (13.95, 2.9, .35, .05)):
        k = 14 if not far() else 7; e = random.Random(int(x*10)); tint(.95, 'cfa56c'); faces(CON, [(x+a*e.uniform(.8, 1.1)*math.cos(math.tau*i/k), y+a*.7*e.uniform(.8, 1.1)*math.sin(math.tau*i/k), T+.004) for i in range(k)]+[(x, y, T+h)], [(i, (i+1) % k, k) for i in range(k)], True)
def yard():
    # A joiner's bench with a window frame, and the second saw, which is sharpened while the first one cuts.
    planks(9.5, 11.9, .45, 1.35, .98, 'x', .22, .08, WOOD, 8); tint(.68); [bar(WOOD, (x, y, T), (x, y, .95), .13) for x in (9.68, 11.72) for y in (.58, 1.22)]; [bar(WOOD, (9.68, y, .40), (11.72, y, .40), .08) for y in (.58, 1.22)]
    for a, b in (((-.75, -.33), (.75, -.33)), ((.75, -.33), (.75, .33)), ((.75, .33), (-.75, .33)), ((-.75, .33), (-.75, -.33)), ((0, -.33), (0, .33)), ((-.75, 0), (.75, 0))): tint(.98, SAPWOOD); bar(CON, (10.55+a[0], .90+a[1], 1.06), (10.55+b[0], .90+b[1], 1.06), .07, .07)
    tint(.6); far() or [bar(WOOD, (11.55, .62, 1.05), (11.55, 1.0, 1.05), .04), box(IRON, (11.55, 1.02, 1.06), (.16, .06, .06)), bar(ZINC, (9.72, .62, 1.03), (9.72, 1.15, 1.03), .09, .012)]
    x, y, r = 7.35, .98, 1.12
    with lying((x, y, 1.42)): blade(r, 40, .70)
    for s in (-1, 1): tint(.72); [bar(WOOD, (x+q*.62, y+s*.34, T), (x+q*.03, y+s*.10, 1.42), .09) for q in (-1, 1)]; bar(WOOD, (x-.78, y+s*.34, T+.05), (x+.78, y+s*.34, T+.05), .11, .10)
    tint(.6); rod((x, y, 1.42), 'Y', .04, -.17, .17, IRON, 10); far() or bar(WOOD, (x-.55, y-.34, T+.05), (x-.55, y+.34, T+.05), .08)
    pile(13.75, 15.75, .25, 1.10, 6, 2); barrel(11.55, 4.62, BLUE, T); barrel(12.0, 4.10, RED, T)
def belts(): belt(DRIVE, .34, (SX, 2.95, SZ), .42, 'Y', .16); belt((SX, 2.55, SZ), .30, (BX, 2.55, LOW), .28, 'Y', .12); belt((SX, 3.30, SZ), .22, FAN, .16, 'Y', .10)
def fixed():
    spots = [near_to((SX-8, 1.6), 2.6), near_to((3.4-8, 1.8-5), 2.2), near_to((13.3-8, 0.), 1.6), near_to((14.4-8, 2.2-5), 1.6), near_to((2.-8, 1.7), 1.5)]
    slab(T, lambda x, y: .55*max(f(x, y) for f in spots), 6)
    with placed(PLOT_AT): line(); track(); gallows(); saw_frame(); tractor(); bandsaw(); dust(); yard(); belts()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('CutBlade', None, at(SX, FACE, SZ), turning), ('CutEngine', None, at(*DRIVE), engine_wheel), ('CutFan', None, at(*FAN), fan_wheel),
    ('CutWheelA', None, at(BX, BY, LOW), lambda: carwheel(2.55-BY+.10)), ('CutWheelB', None, at(BX, BY, HIGH), lambda: carwheel(.2)), ('CutCarriage', None, at(START, 0.), carriage), ('CutBoard', None, at(START, FACE+.055, MID), slice_)]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); 
    advanced_materials(); export(PARTS, MARKS, (Path(q.output)/'machine_tool_g1.glb').resolve(), Pictures(), HALF, 5.3)
