"""Assembly G1 on its 16 x 10 m plot: a timber gantry lowers a rotor into a big motor on a turntable. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/assembly_bench_builder.py -- --output assets/buildings/assembly

How it works. Crates of parts come along the back edge and turn off on to a side line in the west. The winding machine in the south-west corner makes the
copper coils. The housing stands on a turntable; the gantry's trolley carries the rotor to it. Both slings sit behind the end that goes in, so that they
stay clear of the housing. Finished motors go back to the goods line by a second side line in the east.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

OLIVE, MUST, TEAL_ = '6d7a63', 'c08a2c', '6f8272'
Y0 = 4.2; Z0 = 2.18; R0 = 1.27          # the axis of the work
RX = 8.62                                # the west tip of the rotor's shaft as it hangs
HOOK = RX+1.62                           # over the middle of its weight
COIL = (.62, 1.55, 1.42)


def gantry():
    for x in (3.9, 12.1):
        for s in (-1, 1):
            a, b = V((x, Y0+s*2.75, T+.52)), V((x, Y0+s*.55, 6.78)); at_ = lambda t: a.lerp(b, t); tint(1.05); bar(WOOD, a, b, .31, .31)
            tint(.52); [bar(IRON, at_(t-w), at_(t+w), .345, .345) for t, w in ((.045, .045), (.30, .012), (.37, .012), (.67, .012), (.74, .012), (.965, .035))]
            if near(): tint(.8, STEEL_); [box(ALLOY, tuple(at_(t)+V((q*.18, 0, 0))), (.03, .06, .06)) for t in (.02, .07, .335, .705, .95) for q in (-1, 1)]
            y = Y0+s*2.75; tint(.5); block(x-.50, x+.50, y-.20, y+.20, T+.36, T+.56, IRON); [block(x+u-.07, x+u+.07, y+q-.02, y+q+.02, T+.16, T+.40, IRON) for q in (-.15, .15) for u in (-.30, .30)]
            for q in (-.30, .30): tint(.62); drumlike((x+q, 0, T+.25), 'Y', .19, y-.09, y+.09, IRON, 22); tint(.8, STEEL_); drumlike((x+q, 0, T+.25), 'Y', .06, y-.20, y+.20, ALLOY, 12)
        for z, w in ((2.4, 2.03), (4.72, 1.22)): tint(.82); bar(WOOD, (x, Y0-w, z), (x, Y0+w, z), .21, .23); tint(.52); [box(IRON, (x, Y0+s*(w-.12), z), (.25, .34, .30)) for s in (-1, 1)]
        tint(.55); box(IRON, (x, Y0, 6.84), (.52, 1.52, .26))
    for s in (-1, 1): lattice((3.45, Y0+s*.45, 7.18), (12.55, Y0+s*.45, 7.18), .30, .50, m=PAINT, hue=MUST, v=.95); tint(.7, STEEL_); block(3.5, 12.5, Y0+s*.45-.05, Y0+s*.45+.05, 7.43, 7.47, ALLOY)
    tint(.6); [block(3.36, 3.5, Y0-.62, Y0+.62, 6.95, 7.42, IRON), block(12.5, 12.64, Y0-.62, Y0+.62, 6.95, 7.42, IRON)]
    for s in (-1, 1): # the rails it can be rolled along, on sleepers
        y = Y0+s*2.75; tint(.5); [bar(IRON, (2.7, y, T+.03), (13.3, y, T+.03), .07, .10)]; tint(.7); near() and [block(2.8+.86*i, 2.98+.86*i, y-.24, y+.24, T-.02, T+.022, WOOD) for i in range(13)]
    tint(.55, OLIVE); block(3.98, 4.12, Y0-2.62, Y0-2.24, 1.35, 1.95, PAINT); tint(.7, 'c43c2c'); far() or [box(PAINT, (4.13, Y0-2.43, z), (.04, .07, .07)) for z in (1.5, 1.66)]; tint(.3); far() or tube(BLACK, [(4.05, Y0-2.43, 1.95), (4.0, Y0-1.9, 3.4), (3.95, Y0-.7, 6.7)], .022, 6)
def crane():
    """The trolley, its winch, the slings and the rotor; drawn from the axis of the work under the hook."""
    tint(.55); block(-.72, .72, -.66, .66, 5.36, 5.46, IRON); block(-.72, .72, -.70, -.62, 5.30, 5.50, IRON); block(-.72, .72, .62, .70, 5.30, 5.50, IRON); [drumlike((x, 0, 5.40), 'Y', .11, s*.45-.05, s*.45+.05, IRON, 16) for x in (-.5, .5) for s in (-1, 1)]
    with lying((-.62, 0, 5.80), 'X'): electric(.30, .78, '93503f')
    tint(.62, '93503f'); drumlike((0, 0, 5.80), 'X', .20, .20, .52, PAINT, 20); tint(.55); [block(a, a+.06, -.26, .26, 5.44, 5.95, IRON) for a in (.18, .52)]
    tint(.35); [tube(BLACK, [(q, w, 5.70), (q, w, 3.62)], .018, 6) for q in (-.10, .10) for w in (-.10, .10)]; tint(.95, MUST); block(-.20, .20, -.13, .13, 3.24, 3.62, PAINT); tint(.6); rod((0, 0, 3.05), 'Y', .07, -.05, .05, IRON); bar(IRON, (0, 0, 3.24), (0, 0, 3.02), .07)
    for x in (-.42, 1.08): tint(.32); r = .60 if x < 1 else .20; [tube(BLACK, [(0, 0, 3.05), (x, s*r*.55, r*.95), (x, s*r*1.01, 0)], .028, 6) for s in (-1, 1)]; far() or tube(BLACK, [(x, r*1.02*math.cos(t), r*1.02*math.sin(t)) for t in (math.pi+math.pi*i/10 for i in range(11))], .030, 6)
    rotor(RX-HOOK, 0, 0, 1.16)
def winder():
    x0, y = COIL[0], COIL[1]; tint(.52); block(.38, 4.05, .72, 2.40, T, T+.20, IRON); tint(.7); near() and [box(IRON, (a, b, T+.22), (.09, .09, .06)) for a in (.5, 1.5, 2.9, 3.9) for b in (.82, 2.30)]
    G = OLIVE; tint(.86, G); hulk([(.90, T+.2), (1.62, T+.2), (1.62, 1.92), (1.50, 2.08), (1.02, 2.08), (.90, 1.92)], .98, 2.12, 'Y', G, .92, .05, PAINT); hulk([(3.26, T+.2), (3.90, T+.2), (3.82, 1.86), (3.68, 2.0), (3.42, 2.0), (3.32, 1.86)], 1.12, 1.98, 'Y', G, .92, .05, PAINT)
    [cover('-y', .98, .99, 1.53, .50, 1.15, G, .85, PAINT), cover('z', 2.08, 1.06, 1.46, 1.15, 1.95, G, .85, PAINT)]; tint(.9, 'c9c6b8'); block(1.05, 1.50, .90, .98, 1.30, 1.86, PAINT)
    if near(): [(tint(1., h), box(PAINT, (1.13+.115*i, .892, 1.72-.13*j), (.055, .02, .055))) for i in range(4) for j, h in enumerate(('b0392c', '3c7a4a', '2b2d2e'))]
    tint(.55); block(1.62, 3.3, 1.02, 1.10, T+.2, .62, IRON); tint(.75, STEEL_); [rod((0, w, .72), 'X', .05, 1.6, 3.34, ALLOY, 10) for w in (1.2, 1.9)]; tint(.7, G); block(2.30, 2.52, 1.10, 2.0, .62, .84, PAINT) # the wire guide on its two bars
    # A cage of mesh keeps hands off the belt wheel.
    tint(.62, G); [bar(PAINT, a, b, .05) for a, b in (((.42, .98, T+.2), (.42, .98, 2.0)), ((.42, 2.12, T+.2), (.42, 2.12, 2.0)), ((.42, .98, 2.0), (.42, 2.12, 2.0)), ((.42, .98, 2.0), (.9, .98, 2.0)), ((.42, 2.12, 2.0), (.9, 2.12, 2.0)))]; tint(.5)
    if near(): [bar(IRON, (.42, .98+1.14*i/11, .4), (.42, .98+1.14*i/11, 2.0), .012) for i in range(1, 11)]; [bar(IRON, (.42, .98, .4+1.6*i/14), (.42, 2.12, .4+1.6*i/14), .012) for i in range(1, 14)]
    with lying((2.0, 2.72, .56), 'X'): electric(.24, .62, '93503f')
    tint(.6); block(1.9, 2.7, 2.50, 2.94, T, .30, IRON)
    # The coil winder's wire comes off a reel that stands beside it.
    planks(4.35, 5.45, .62, 1.22, .86, 'x', .20, .05); tint(.5); [bar(IRON, (a, b, T), (a, b, .84), .05) for a in (4.42, 5.38) for b in (.68, 1.16)]; tint(.55); bar(IRON, (4.42, .92, .34), (5.38, .92, .34), .04)
    if near(): e = random.Random(5); [(tint(e.uniform(.5, .95), STEEL_), box(ALLOY, (e.uniform(4.5, 5.3), e.uniform(.72, 1.12), .90), (e.uniform(.12, .3), .035, .03), e.uniform(0, 3))) for _ in range(9)]
def coil_():
    """The spindle with the coil being wound and the belt wheel at its west end; it turns."""
    tint(.85, BRIGHT); rev(ALLOY, [(-.10, 0), (-.10, .08), (2.75, .08), (2.75, 0)], 18); tint(.72, '93503f'); rev(PAINT, [(-.14, .10), (-.14, .50), (-.10, .52), (.0, .52), (.04, .50), (.04, .10)], 32); tint(.35)
    far() or [box(BLACK, (.31*math.cos(t), .31*math.sin(t), -.145), (.20, .13, .02), t) for t in (math.tau*i/6 for i in range(6))]
    tint(.72, '7f868a'); [rev(ALLOY, [(a, .08), (a, .60), (a+.05, .60), (a+.05, .08)], 40) for a in (1.12, 2.36)]; k = 21 if near() else 8; tint(1., COPPER); prof = [(1.17, .5)]
    for i in range(k if not far() else 0): z = 1.17+1.19*i/k; w = 1.19/k; prof += [(z+w*.12, .505), (z+w*.5, .53), (z+w*.88, .505)]
    rev(ALLOY, prof+[(2.36, .5)], 40)
    far() or [(tint(.62, COPPER), box(ALLOY, (.62*math.cos(t), .62*math.sin(t), 1.145), (.05, .10, .06), t)) for t in (0, math.pi)]
def store():
    P = (4.75, 8.0, 11.55); tint(.85)
    for x in P:
        for y, h in ((.20, 2.5), (1.42, 2.92)): bar(WOOD, (x, y, T), (x, y, h), .15); far() or [bar(WOOD, (x, y, h-.42), (x+s*.36, y, h-.06), .09) for s in (-1, 1) if not (x == P[0] and s < 0 or x == P[2] and s > 0)]
        bar(WOOD, (x, .06, 2.47), (x, 1.62, 3.02), .12)
    [bar(WOOD, (P[0]-.25, y, h), (P[2]+.25, y, h), .12) for y, h in ((.20, 2.56), (1.42, 2.98))]
    BINS = ('b8923f', '5f7b8a', '6c7d62', '8a5648'); [rack(a, b, .42, 1.12, (.36, .88, 1.40, 1.92), 6, OLIVE, BINS, seed=s) for a, b, s in ((4.98, 7.75, 3), (8.28, 11.25, 8))]
    cladding((4.4, .06, 2.62), (0, 1.66, .58), (7.5, 0, 0), .78, .42, 1., 4)
    crate(11.75, .35, T, (.62, .5, .42), 5)
def bench():
    planks(12.5, 15.7, 1.55, 2.55, .94, 'x', .20, .08); tint(.82); [bar(WOOD, (a, b, T), (a, b, .88), .13) for a in (12.7, 14.1, 15.5) for b in (1.68, 2.42)]; [bar(WOOD, (12.7, b, .36), (15.5, b, .36), .09) for b in (1.68, 2.42)]
    for i, h in enumerate((TEAL_, '93503f', '5f7a63')): small_motor(12.75+1.05*i, 2.06, .94, .27, .60, h)
    crate(13.0, 1.72, .42, (.7, .5, .30), 9); tint(.6, STEEL_); far() or rev_at(15.25, 1.2, [(T, .0), (T, .15), (.55, .18), (.55, .16), (.25, .14)], ZINC)
def spindle():
    with lying((0, 0, 0), 'X'): coil_()
def rev_at(x, y, prof, m):
    with here(x, y): rev(m, prof, 18)
def fixed():
    spots = [near_to((-1., -.8), 4.4), near_to((-5.8, -3.4), 2.4), near_to((5., -1.), 2.4)]; slab(T, lambda x, y: .50*max(f(x, y) for f in spots), 14)
    with placed(PLOT_AT):
        rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, RED, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7), RUST); spur = lambda x, y0, w: rollers((x, y0, TOP_Z+.02), (x, 8.43, TOP_Z+.02), w, OLIVE)
        spur(1.95, 4.92, 1.1); rollers((1.38, 4.32, .82), (4.35, 4.32, .82), 1.1, OLIVE); rollers((12.7, 4.32, .82), (14.72, 4.32, .82), 1.1, OLIVE); spur(14.15, 4.92, 1.1)
        table(2.12, TEAL_, '93503f', (1.45, .82), 1.34, Y0); casing(CX-1.42, Y0, Z0, R0, 2.75, TEAL_, 'fins', PAINT); tint(.95, '84483a'); block(CX-1.5, CX+1.4, Y0-.35, Y0+.35, .84, 1.02, PAINT)
        gantry(); winder(); store(); bench()
        [crate(a, b, .82, s, i) for i, (a, b, s) in enumerate(((2.9, 8.55, (1., .9, .66)), (4.35, 8.55, (1., .9, .66)), (1.5, 6.3, (.95, .85, .6)), (3.2, 3.9, (.95, .85, .6))))]
        [small_motor(a, 9., .80, .40, .92, TEAL_) for a in (8.9, 10.8, 12.75)]; small_motor(13.0, 4.32, .82, .40, .92, TEAL_); tint(.8, STEEL_); [rod((0, 9.0, 1.02), 'X', .20, a, a+.5, ALLOY) for a in (6.3, 7.2)]


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('WorkCrane', None, at(HOOK, Y0, Z0), crane), ('WorkCoil', None, at(COIL[0], COIL[1], COIL[2]), spindle)]
if __name__ == '__main__': build(PARTS, 'assembly_g1', 8.5)
