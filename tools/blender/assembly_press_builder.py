"""Assembly G2 on its 16 x 10 m plot: a great press pushes a rotor into a motor's housing. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/assembly_press_builder.py -- --output assets/buildings/assembly

How it works. The western third is cased in: a drum in there winds the copper, and parts reach it from the goods line by a tunnel. In the middle a housing
stands on a turntable between two plates that two steel rods hold together; the ram pushes the rotor in from the east. A motor on the deck turns the winding
drum through a shaft into the casing's roof, and with its bare gears the press's oil pump. An electric hoist on a yellow rail brings the next rotor.
Finished motors roll out under the deck.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

B, D, RUSTY, NAVY, SILVER = '5f7079', '3a4349', '78432e', '3f5866', '858c8c'
Z = 2.15; RAIL_Y = 2.55; DRIVE = (6.6, 6.10); SLOW = (5.38, 6.30)
RAM = (8.70, CY, Z); HOIST = 12.45; GEARS = 8.75


def west():
    """The casing of the winder, with the west plate of the press in its east wall."""
    case = [(.45, T), (7.75, T), (7.75, 4.5), (7.15, 5.1), (1.9, 5.1), (.45, 3.9)]
    hulk(case, .35, 4.62, 'X', B, .98, .14, skin=(1.96, 1.25, .30, .55), seed=4)
    hulk([(.38, T), (7.82, T), (7.82, .62), (.38, .62)], .28, 4.69, 'X', D, .9, .05)
    [hulk([(.40, .6), (7.80, .6), (7.80, 4.52), (7.17, 5.16), (1.88, 5.16), (.40, 3.93)], a, a+.22, 'X', D, .92, .05, skin=(9., 9., .34, 0)) for a in (.42, 2.38, 4.34)]
    [cover('-y', .45, a, a+1.45, .85, 1.85, B, .98) for a in (.78, 2.75)]; louvres('-y', .45, 2.8, 4.15, 2.35, 3.5, D, .45); [cover('-x', .35, a, a+1.75, .85, 2.35, B, .98) for a in (.75, 2.75, 5.35)]; [louvres('-x', .35, a, a+1.55, 2.75, 4.0, D, .45) for a in (2.85, 5.45)]
    [cover('x', 4.62, a, b, c, d, B, .96) for a, b, c, d in ((4.75, 5.35, .85, 2.2), (4.75, 5.35, 2.6, 4.2))]
    with lying((1.50, .44, 2.9), 'Y'): tint(.95, D); rev(COAT, [(0, .46), (-.10, .46), (-.13, .50), (-.13, .60), (-.10, .64), (0, .68)], 40); bolts_round(.56, -.135, 14, .05); tint(.5, COPPER); rev(ALLOY, [(.02, 0), (.02, .47)], 36)
    # On its roof: the bevel gear that takes the drive in, a cooler, and the duct that carries off the varnish fumes to the filter below.
    hulk([(1.4, 5.08), (3.2, 5.08), (3.2, 6.2), (2.75, 6.72), (1.85, 6.72), (1.4, 6.2)], 5.75, 7.4, 'Y', D, .85, .14, skin=(9., 9., .32, .5)); tint(.9, D); block(1.25, 3.35, 5.6, 7.55, 5.08, 5.20, COAT); far() or [box(ALLOY, (a, b, 5.22), (.08, .08, .06)) for a in (1.33, 2.3, 3.27) for b in (5.68, 7.47)]
    with here(2.3, 6.55): tint(.7, D); rev(COAT, [(6.70, .24), (6.78, .24), (6.80, .18), (6.80, 0)], 24)
    with lying((3.2, *DRIVE), 'X'): tint(.8, D); rev(COAT, [(0, .30), (.10, .30), (.14, .22), (.14, .13)], 26); bolts_round(.25, .10, 8, .05)
    air_unit(1.35, 3.3, 5.1, 1.5, 1.25, .72, 'c3c5bd'); far() or tube(BLACK, [(2.12, 3.3, 5.25), (2.45, 3.3, 5.18), (3.0, 3.3, 5.18)], .035, 6)
    duct([(3.45, 2.45, 5.0), (3.45, 2.45, 5.85), (3.45, 4.55, 5.85), (3.45, 4.55, 5.0)], .26, .46, COAT, 'd4d5cf', .98, .8)
    for y in (2.45, 4.55):
        with here(3.45, y): tint(.8, 'd4d5cf'); rev(COAT, [(5.08, .27), (5.08, .42), (5.15, .42), (5.15, .27)], 28); bolts_round(.36, 5.16, 10, .05)
    way(2.3, 7.7); tint(.05); block(1.72, 2.88, 7.82, 7.85, .7, 1.75, BLACK); tint(.9, D); [block(a, a+.10, 7.80, 7.92, .62, 1.85, COAT) for a in (1.62, 2.88)]; block(1.62, 2.98, 7.80, 7.92, 1.75, 1.85, COAT); cover('y', 7.75, 3.05, 4.25, .85, 2.9, B); louvres('y', 7.75, 1.0, 2.2, 2.6, 3.8, D); cover('y', 7.75, 2.75, 4.2, 3.2, 4.3, B)
def copper():
    """The wound drum that shows in the casing's round window; it turns."""
    tint(.50, '3a2a22'); rev(ALLOY, [(0, 0), (0, .45)], 36); tint(1., COPPER)
    far() or [rev(ALLOY, [(-.004, r-.028), (-.022, r-.010), (-.022, r+.004), (-.004, r+.020)], 36) for r in (.12, .19, .26, .33, .40)]; tint(.35); [box(BLACK, (.24*math.cos(t), .24*math.sin(t), -.022), (.40, .05, .02), t) for t in (0, math.tau/3, 2*math.tau/3)]
def middle():
    """An open steel frame: finished motors roll out beneath it, the drive stands on it."""
    xs, ys = (4.95, 10.25), (5.45, 7.85); [girder((x, y, T), (x, y, 5.0), hue=D) for x in xs for y in ys]; [girder((4.8, y, 4.86), (10.4, y, 4.86), .30, hue=B) for y in ys]; [girder((x, ys[0], 4.86), (x, ys[1], 4.86), .28, hue=B) for x in (4.95, 6.6, 8.45, 10.25)]
    if near(): tint(.5, '8a9096'); [box(ALLOY, (x+q*.09, y-.18, z), (.05, .04, .05)) for x in xs for y in ys for q in (-1, 1) for z in (4.62, 4.74)]; tint(.8, D); [block(x-.26, x+.26, y-.26, y+.26, T, T+.05, COAT) for x in xs for y in ys]
    tint(.8, D); [bar(COAT, V((x, ys[0], 1.0)), V((x, ys[1], 3.9)), .09, .09) for x in xs]; tint(.75, STEEL); far() or [block(4.75+.283*k, 4.75+.283*k+.20, 5.35, 7.95, 5.0, 5.05, COAT) for k in range(20)]; far() and block(4.6, 10.4, 5.35, 7.95, 5.0, 5.05, COAT)
    rollers((CX, CY+2.32, TOP_Z+.02), (CX, 8.43, TOP_Z+.02), 1.5, D, None, COAT, .22, ALLOY); casing(CX-.75, 6.7, 1.52, .64, 1.5, RUSTY, 'grid', None, 14); tint(.8, D); [block(CX-.7, CX+.7, 6.7+s*.42-.09, 6.7+s*.42+.09, .82, 1.06, COAT) for s in (-1, 1)]
    y, z = DRIVE; tint(.8, D); block(5.35, 8.35, 5.85, 7.35, 5.05, 5.24, COAT); near() and [box(ALLOY, (a, b, 5.27), (.09, .09, .07)) for a in (5.5, 6.85, 8.2) for b in (5.95, 7.25)]
    with lying((8.24, y, z), '-X'): electric(.95, 2.75, NAVY, .05); tint(.85, D); rev(COAT, [(.02, .95), (.02, 1.06), (.12, 1.06), (.12, .95)], 40)
    hulk([(4.72, 5.05), (5.36, 5.05), (5.36, 6.5), (5.22, 6.72), (4.86, 6.72), (4.72, 6.5)], 6.05, 7.15, 'Y', D, .92, .08, skin=(9., 9., .3, 0))
    for x, w in ((8.52, SLOW), (9.18, SLOW), (9.18, DRIVE)): tint(.92, D); hulk([(x-.13, 5.05), (x+.13, 5.05), (x+.13, w[1]+.22), (x-.13, w[1]+.22)], w[0]-.24, w[0]+.24, 'Y', D, .95, .05); near() and [box(ALLOY, (x, w[0]+q*.17, w[1]+.25), (.07, .07, .06)) for q in (-1, 1)]
    tint(.95, 'b98a3c'); hulk([(9.42, 5.05), (10.0, 5.05), (10.0, 6.62), (9.42, 6.62)], 5.12, 5.68, 'Y', 'a8803c', .95, .08, skin=(9., 9., .26, 0)) # the oil pump the slow wheel drives
    hose([(9.72, 5.13, 6.3), (9.72, 4.95, 6.3), (9.72, 4.95, 5.35), (10.75, 4.95, 4.6), (11.3, 5.55, 2.6), (11.3, 5.7, 1.75)], .07, .25)
    slim_rail([(4.85, 7.95, 5.05), (6.7, 7.95, 5.05), (8.55, 7.95, 5.05), (10.4, 7.95, 5.05)]); slim_rail([(4.85, 7.95, 5.05), (4.85, 7.3, 5.05)]); slim_rail([(10.4, 7.95, 5.05), (10.4, 6.9, 5.05)]); ladder((10.55, 6.0, 0), (10.55, 6.45, 0), T, 6.0, SAFETY, COAT)
def quick():
    """What the motor turns at full speed: the shaft to the winder and the small gear."""
    tint(.9, BRIGHT); rod((0, 0, 0), 'X', .12, 3.3-GEARS, 5.0-GEARS, ALLOY, 18); rod((0, 0, 0), 'X', .12, 8.20-GEARS, 9.40-GEARS, ALLOY, 18); far() or [box(BLACK, (3.3-GEARS+a, 0, .12), (.30, .035, .02)) for a in (.3, 1.2)]
    with lying((0, 0, 0), 'X'): gearwheel(.36, .36, -.18, ALLOY, 16, '9aa0a2')
def slow():
    tint(.9, BRIGHT); rod((0, 0, 0), 'X', .13, 8.36-GEARS, 9.44-GEARS, ALLOY, 18)
    with lying((0, 0, 0), 'X'): gearwheel(.90, .32, -.16, ALLOY, 38, '8a9092')
def press():
    plate = lambda x0, x1, hue, **k: hulk([(CY-1.6, T), (CY+1.6, T), (CY+1.6, 3.85), (CY+1.1, 4.45), (CY-1.1, 4.45), (CY-1.6, 3.85)], x0, x1, 'X', hue, .95, .08, **k)
    plate(4.6, 4.80, D); plate(9.85, 10.5, D, skin=(9., 9., .32, .5)); tint(.98, 'c6cacb')
    for e in (-1, 1): # Two rods hold the plates together against the push: each runs from plate to plate.
        tint(.98, 'c6cacb'); rod((0, CY+e*1.08, 3.72), 'X', .16, 4.7, 10.75, STAINLESS, 24); tint(.7, STEEL); [rod((0, CY+e*1.08, 3.72), 'X', .29, a, a+.2, ALLOY, 6) for a in (4.80, 9.65, 10.5)]; [rod((0, CY+e*1.08, 3.72), 'X', .34, a, a+.05, ALLOY, 24) for a in (4.80, 9.80, 10.5)]
        tint(.9, D); rod((0, CY+e*1.12, 1.55), 'X', .20, 10.5, 13.0, COAT, 22); [rod((0, CY+e*1.12, 1.55), 'X', .27, a, a+.10, COAT, 22) for a in (9.75, 10.5, 12.9)]
    pressure(10.5, 14.3, CY, Z, 1.0, SILVER, 4); tint(.85, D); rod((0, CY, Z), 'X', .62, 9.70, 9.86, COAT, 36); rod((0, CY, Z), 'X', .30, 14.28, 14.50, COAT, 24)
    with lying((9.70, CY, Z), 'X'): bolts_round(.55, -.02, 12, .05)
    [hulk([(CY-1.1, T), (CY+1.1, T), (CY+.86, 1.42), (CY-.86, 1.42)], a, a+.55, 'X', D, .95, .08, skin=(9., 9., .3, 0)) for a in (11.15, 13.2)]
    table(2.0, DARK, '9c5434', (1.12, .62), 1.18); casing(CX-1.95, CY, Z, 1.12, 2.0, RUSTY, 'grid')
def ram():
    """The ram with its crosshead and the rotor in front of it, drawn from the middle of the collar's west face."""
    tint(.98, 'c6cacb'); rod((0, 0, 0), 'X', .46, .25, 2.6, STAINLESS, 36); [rod((0, e*1.12, -.60), 'X', .10, .14, 4.7, STAINLESS, 16) for e in (-1, 1)]; tint(.96, 'c0642c'); block(.02, .26, -1.32, 1.32, -.78, -.42, COAT)
    with lying((0, 0, 0), 'X'): tint(.98, 'c0642c'); rev(COAT, [(0, 0), (0, .78), (.05, .84), (.23, .84), (.28, .78), (.28, 0)], 44); bolts_round(.68, -.012, 10, .06); bolts_round(.68, .29, 10, .06)
    rotor(5.95-RAM[0], 0, 0, 1.10)
def east():
    """The oil tank with its pumps, and the bottles that keep the pressure."""
    hulk([(10.85, T), (15.5, T), (15.5, 1.5), (15.2, 1.8), (11.15, 1.8), (10.85, 1.5)], 5.5, 7.75, 'Y', B, .98, .14, skin=(1.55, 2., .32, .5)); hulk([(10.80, T), (15.55, T), (15.55, .42), (10.80, .42)], 5.44, 7.8, 'Y', D, .9, .04); [cover('-y', 5.5, a, a+1.2, .55, 1.35, B) for a in (11.15, 12.6, 14.05)]; way(14.75, 7.7)
    far() or [(tint(1., 'd8dad4'), block(12.42+q, 12.52+q, 5.47, 5.49, .7, 1.2, COAT)) for q in (0, 1.45)]
    for x in (11.75, 13.35):
        tint(.85, D); block(x-.75, x+.95, 5.72, 6.52, 1.8, 1.92, COAT)
        with lying((x, 6.12, 2.42), 'X'): electric(.42, .98, NAVY)
        tint(.95, 'a8803c'); hulk([(x-.62, 1.92), (x-.14, 1.92), (x-.14, 2.78), (x-.62, 2.78)], 5.86, 6.38, 'Y', 'a8803c', .95, .06); tint(.8, D); block(x+.1, x+.85, 5.9, 6.34, 1.92, 2.05, COAT)
    for k in range(4): x = 11.45+.90*k; tint(.98, SILVER); rev_up(x, 7.25, [(1.86, .30), (1.9, .34), (3.10, .34), (3.34, .25), (3.42, .09)]); tint(.8, D); rev_up(x, 7.25, [(3.40, .09), (3.40, .14), (3.52, .14), (3.52, 0)]); rev_up(x, 7.25, [(1.8, .39), (1.88, .39), (1.88, .33)]); far() or [rev_up(x, 7.25, [(z, .34), (z, .37), (z+.07, .37), (z+.07, .34)]) for z in (2.25, 2.85)]
    pipe = lambda pts, r, hue: (tint(.92, hue), tube(COAT, pts, r, 12 if near() else 7, r*2.6)); pipe([(11.45, 7.25, 3.5), (11.45, 7.25, 3.72), (14.15, 7.25, 3.72), (14.15, 7.25, 3.5)], .06, STEEL); [pipe([(x, 7.25, 3.5), (x, 7.25, 3.72)], .06, STEEL) for x in (12.35, 13.25)]
    for x in (11.35, 12.95): # rubber hoses over to the two ends of the cylinder
        hose([(x, 6.0, 2.75), (x, 6.0, 3.15), (x, 5.2, 3.35), (x, 3.9, 3.35), (x, 3.3, 3.05)], .085, .26); tint(.75, D); rod((x, 3.2, 0), 'Z', .16, 3.02, 3.20, COAT, 16)
    hose([(14.45, CY-.2, Z), (14.9, CY-.2, Z), (15.1, 3.4, 1.0), (15.1, 5.0, .8), (15.1, 5.52, .8)], .085, .30); hose([(14.45, CY+.2, Z+.05), (14.75, CY+.2, Z+.05), (14.85, 3.9, 1.3), (14.85, 5.0, 1.15), (14.85, 5.52, 1.1)], .085, .30)
def rev_up(x, y, prof, m=COAT):
    with here(x, y): rev(m, prof, 24)
def crane():
    R = RAIL_Y; posts = (4.95, 10.25); [girder((x, 5.45, 5.0), (x, 5.45, 7.55), hue=D) for x in posts]; girder((15.1, 5.68, 1.75), (15.1, 5.68, 7.55), hue=D); tint(.9, D); [block(x-.24, x+.24, y-.24, y+.24, z, z+.06, COAT) for x, y, z in ((4.95, 5.45, 5.03), (10.25, 5.45, 5.03), (15.1, 5.68, 1.80))]
    for x in (*posts, 15.1): girder((x, 5.9, 7.45), (x, R-.35, 7.45), .32, hue=B); tint(.95, D); bar(COAT, V((x, 5.45, 5.9)), V((x, 3.9, 7.35)), .13, .13); near() and [(tint(.5, '8a9096'), box(ALLOY, (x+q*.15, 5.45, z), (.05, .16, .05))) for q in (-1, 1) for z in (6.9, 7.15)]
    tint(.95, 'c9971f'); ibeam(COAT, V((4.3, R, 7.08)), V((15.6, R, 7.08)), .40, .24, .04); tint(.9, D); far() or [block(a, a+.05, R-.16, R+.16, 6.82, 7.32, COAT) for a in (4.28, 15.57)]
def hoist():
    """The electric hoist with the next rotor, drawn under the rail."""
    tint(.9, D); block(-.62, .62, -.22, .22, .50, .84, COAT); [drumlike((x, 0, .92), 'Y', .09, s*.16-.04, s*.16+.04, IRON, 14) for x in (-.45, .45) for s in (-1, 1)]; [block(x-.05, x+.05, s*.25-.03, s*.25+.03, .5, .95, COAT) for x in (-.45, .45) for s in (-1, 1)]
    with lying((-.50, 0, .34), 'X'): electric(.27, .60, 'c9772b')
    tint(.95, 'c9772b'); drumlike((0, 0, .34), 'X', .22, .16, .62, COAT, 24); tint(.35); [tube(BLACK, [(q, 0, .3), (q, 0, -.62)], .018, 6) for q in (-.08, .08)]; tint(.95, 'c9772b'); block(-.16, .16, -.11, .11, -.86, -.55, COAT); tint(.6); bar(IRON, (0, 0, -.84), (0, 0, -1.05), .07)
    for x in (-.55, .62): tint(.32); [tube(BLACK, [(0, 0, -1.03), (x, s*.36, -1.75), (x, s*.55, -2.20)], .026, 6) for s in (-1, 1)]; far() or tube(BLACK, [(x, .56*math.cos(t), -2.20+.56*math.sin(t)) for t in (math.pi+math.pi*i/10 for i in range(11))], .028, 6)
    rotor(-1.52, 0, -2.20, .98)
def front():
    lockers(5.3, 8.6, .30, .92, 1.25, 6, 'a9ada6', D); BINS = ('5b8597', '5b8597', 'c79a34', '6f8596', 'a8683c', '93a04c')
    rack(11.2, 15.3, .32, 1.05, (.45, 1.12), 8, D, BINS, COAT, 4, 1.95); tint(.9, D); block(11.15, 15.35, .28, 1.09, 1.90, 1.96, COAT)
    tint(1., YELLOW); far() or block(4.9, 9.7, .16, .24, T, T+.012, COAT)
def fixed():
    spots = [near_to((-1., -2.), 3.6), near_to((5., -2.), 3.)]; slab(T, lambda x, y: .30*max(f(x, y) for f in spots), 14)
    with placed(PLOT_AT): goods_line(D); west(); middle(); press(); east(); crane(); front()
def window():
    with lying((0, 0, 0), 'Y'): copper()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('WorkRam', None, at(*RAM), ram), ('WorkQuick', None, at(GEARS, *DRIVE), quick), ('WorkSlow', None, at(GEARS, *SLOW), slow), ('WorkHoist', None, at(HOIST, RAIL_Y, 6.0), hoist), ('WorkDrum', None, at(1.50, .42, 2.9), window)]
if __name__ == '__main__': build(PARTS, 'assembly_g2', 9.)
