"""Assembly G4 on its 16 x 10 m plot: a works of about 2030 that runs without people. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/assembly_robot_builder.py -- --output assets/buildings/assembly

How it works. Two tall shells stand left and right of an open bay. Behind the western glass copper is wound on three spindles; behind the eastern glass
finished motors wait on shelves. A bridge between the shells carries two robots: one rides along it and brings the rotor into the housing, the other
works on the housing from above. A third on the floor bolts it up. The switch cabinet stands out of the western end wall.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

W, D, A, TAN = 'dedbd3', '2f3539', 'd0621f', 'b08d4e'
Z = 2.6; SKIN = (1.9, 1.7, .55, .30)
CARRY = (8.4, CY, 7.02)                 # the carriage that brings the rotor, at the foot of its slide
FLOOR = (9.2, 1.0, T)
SPOOLS = (1.75, 3.75, 5.75)


prof = lambda h, o=0.: [(.5-o, T), (8.1+o, T), (8.1+o, h-.7), (7.4, h+o), (2.9, h+o), (.5-o, h*.66)]
def slice_(x0, x1, h, hatch=()):
    hulk(prof(h), x0, x1, 'X', W, 1., .12, CERAMIC, .84, SKIN, hatch, round(x0*7)); hulk([(.44, T), (8.16, T), (8.16, .62), (.44, .62)], x0-.02, x1+.02, 'X', D, .95, .04)
def band(x, h, w=.17): hulk(prof(h, .07), x-w/2, x+w/2, 'X', D, .95, .03)
def glazed(x0, x1, h, rows):
    """A slice with a glass front; its back wall, floor and roof stand between its neighbours."""
    k = h*.66; hulk([(4.7, T), (8.1, T), (8.1, h-.7), (7.4, h), (4.7, h)], x0, x1, 'X', W, 1., .04, CERAMIC, .84, SKIN); hulk([(2.85, h-.25), (4.9, h-.25), (4.9, h), (2.9, h)], x0, x1, 'X', W, 1., .02, CERAMIC); pan(x0, x1, .44, 4.8, T, .62, D); tint(1.1, 'e8e6dc'); block(x0, x1, 4.64, 4.70, .6, h-.2, COAT)
    pane([(x0, .56, .66), (x1, .56, .66), (x1, .56, k), (x0, .56, k)]); pane([(x0, .56, k), (x1, .56, k), (x1, 2.9, h-.06), (x0, 2.9, h-.06)]); n = 4
    for i in range(n+1): u = x0+.04+(x1-x0-.08)*i/n; w = .045 if i in (0, n) else .022; tint(1., D); block(u-w, u+w, .49, .60, .62, k+.02, COAT); bar(COAT, V((u, .54, k)), V((u, 2.9, h-.02)), w*2, .08)
    [block(x0, x1, .48, .60, q-.045, q+.045, COAT) for q in (.67, *rows, k)]; block(x0, x1, 2.82, 2.98, h-.06, h+.05, COAT); mid = V((0, 1.73, (k+h)/2)); tint(1., D); bar(COAT, (x0, mid.y, mid.z), (x1, mid.y, mid.z), .07, .07)
    tint(1., 'f6efdc'); [block(x0+.1, x1-.1, 4.55, 4.64, q, q+.05, COAT) for q in (rows[-1]+.9,)]
def shells():
    slice_(.52, 1.25, 8.0); glazed(1.33, 3.37, 8.5, (2.5, 4.1)); slice_(3.45, 4.5, 9.2, [(5, .2, .8, .05, .14)]); [band(q, h) for q, h in ((1.29, 8.5), (3.41, 9.2))]
    slice_(10.1, 11.15, 11.2, [(5, .2, .8, .55, .62)]); glazed(11.23, 13.67, 12.0, (2.4, 4.2, 6.0)); slice_(13.75, 15.65, 11.0, [(5, .2, .8, .52, .64), (4, .2, .7, .2, .32)]); [band(q, h) for q, h in ((11.19, 12.0), (13.71, 12.0))]
    tint(.95, D); [block(q, q+.12, 2.05, 2.75, .62, 6.6, COAT) for q in (1.36, 3.22)]; [block(q, q+.10, 1.0, 1.1, .62, 7.4, COAT) for q in (11.3, 13.52)]; [block(q, q+.10, 3.9, 4.0, .62, 11., COAT) for q in (11.3, 13.52)]
    for i, h in enumerate((.95, 2.62, 4.30, 5.98, 7.60)):
        y0 = 1.0 if h < 7 else 2.35; tint(.95, D); block(11.3, 13.62, y0, 4.0, h, h+.10, COAT); tint(1., 'c9a24a'); far() or block(11.3, 13.62, y0-.03, y0, h, h+.10, COAT); y = 1.95 if h < 7 else 3.0
        tint(.8, D); [block(a, a+.12, y-.55, y+.55, h+.10, h+.20, COAT) for a in (11.85, 12.95)]
        with lying((11.68, y, h+.88), 'X'): electric(.66, 1.5, ('cdd2c2', 'a4bccb')[i % 2], .22)
def back():
    pan(4.45, 10.15, 5.7, 8.1, T, 7.5, 'b9b8b1', None, .06, 1., (1.45, 1.6, .5, .5)); far() or [cover('-y', 5.7, a, a+1.6, 4.2, 6.9, '7c8488') for a in (4.7, 8.3)]; louvres('-y', 5.7, 6.6, 8.0, 4.4, 6.7, D, .4)
    louvres('x', 15.65, 1.3, 3.0, 1.0, 3.2, D); [cover('x', 15.65, a, a+1.7, 1.0, 3.2, W) for a in (3.5, 5.7)]; [cover('x', 15.65, a, a+1.7, 3.8, 6.2, W) for a in (1.3, 3.5, 5.7)]; louvres('-y', .5, 14.0, 15.4, .95, 2.3, D, .4)
    louvres('-x', .52, 5.7, 7.5, 1.0, 2.9, D, .4); [cover('-x', .52, a, a+1.5, 3.9, 5.2, 'b9bdbd') for a in (1.9, 3.9, 5.9)]; switches(.52, 1.35, 4.75, .75, 3.3); way(2.35, 8.1); way(14.7, 8.1); tint(.05); [block(a, b, 8.16, 8.18, .7, h, BLACK) for a, b, h in ((1.7, 3.0, 2.1), (14.05, 15.35, 2.6))]
    tint(.9, D); [(block(a-.10, a, 8.12, 8.26, .62, h, COAT), block(b, b+.10, 8.12, 8.26, .62, h, COAT), block(a-.10, b+.10, 8.12, 8.26, h, h+.10, COAT)) for a, b, h in ((1.7, 3.0, 2.1), (14.05, 15.35, 2.6))]
    [cover('y', 8.1, a, a+1.6, .8, 3.2, '7c8488') for a in (4.7, 6.5, 8.3)]; [louvres('y', 8.1, a, a+1.6, 4.0, 6.2, D, .4) for a in (4.7, 8.3)]; [cover('y', 8.1, 11.5, 13.4, a, a+2.4, W) for a in (1.0, 4.0, 7.0)]; [cover('y', 8.1, 14.0, 15.4, a, a+2.6, W) for a in (3.4, 6.6)]; cover('y', 8.1, 1.6, 3.1, 3.2, 6.6, W)
    lit(TEAL, lambda m: [box(m, (q, 8.175, h), (1.2, .02, .05)) for q, h in ((2.35, 2.45), (14.7, 2.95))])
def bridge():
    """It joins the shells behind and above the work and carries the rails of the robots."""
    hulk([(2.3, 7.5), (8.1, 7.5), (8.1, 9.2), (7.4, 9.9), (3.6, 9.9), (2.3, 9.0)], 4.42, 10.18, 'X', W, 1., .10, CERAMIC, .86, (1.92, 1.6, .55, .3), seed=6); hulk([(2.24, 7.36), (8.0, 7.36), (8.0, 7.56), (2.24, 7.56)], 4.42, 10.18, 'X', D, .95, .03); [hulk([(2.24, 7.4), (8.16, 7.4), (8.16, 9.23), (7.43, 9.96), (3.57, 9.96), (2.24, 9.03)], q-.08, q+.08, 'X', D, .95, .03) for q in (6.3, 8.3)]; louvres('-y', 2.3, 6.6, 8.0, 7.9, 8.7, D, .4)
    tint(.95, 'b9bec0'); [block(4.6, 10.0, CY+e*.36-.05, CY+e*.36+.05, 7.26, 7.37, ALLOY) for e in (-1, 1)]; far() or [(tint(.8, D), block(a, b, CY-.95, CY-.72, 7.27, 7.37, COAT), tint(1.15, 'fff6df'), box(COAT, ((a+b)/2, CY-.835, 7.262), (b-a-.08, .15, .02))) for a, b in ((4.8, 6.6), (7.9, 9.7))]
    near() and cable_chain([V((4.7, CY+.72, 7.20)), V((7.4, CY+.72, 7.20))], .16, .08)
    solar(4.65, 6.15, 3.8, 7.3, 9.92, 1); solar(6.45, 8.15, 3.8, 7.3, 9.92, 1); solar(8.45, 10.0, 3.8, 7.3, 9.92, 1); solar(11.45, 13.45, 3.2, 7.2, 12.02, 2); air_unit(14.7, 5.6, 11.0, 1.5, 1.7, .8); air_unit(2.35, 6.0, 8.5, 1.6, 1.5, .75)
def slide_(lo):
    """A carriage under the rails with its mast, drawn from the carriage's foot; the mast's foot is at `lo`."""
    tint(1., W); block(-.62, .62, -.55, .55, 0, .24, COAT); tint(.9, D); block(-.30, .30, -.30, .30, lo, .0, COAT); far() or [block(s*.40-.03, s*.40+.03, -.58, .58, .02, .20, COAT) for s in (-1, 1)]; tint(.75, STEEL); near() and [block(-.31, .31, s*.17-.03, s*.17+.03, lo+.05, -.05, ALLOY) for s in (-1, 1)]
def carry():
    x, y, h = CARRY; p = lambda a, b, c: (a-x, b-y, c-h); slide_(5.9-h); robot(p(8.4, y, 5.9), p(8.4, y, 5.25), p(9.6, y, 4.5), p(9.66, y, Z+.2), p(9.2, y, Z), A, -1, 1.2)
    with lying(p(8.98, y, Z), 'X'): tint(1., D); rev(COAT, [(0, 0), (0, .34), (.05, .38), (.22, .38), (.26, .34), (.26, 0)], 28); bolts_round(.30, -.01, 8, .05); tint(.95, STEEL); far() or [box(ALLOY, (.24*math.cos(t), .24*math.sin(t), -.10), (.10, .12, .24), t) for t in (math.tau*i/3 for i in range(3))]
    rotor(6.05-x, 0, Z-h, 1.30)
def floor_robot():
    x, y, h = FLOOR; p = lambda a, b, c: (a-x, b-y, c-h); robot(p(x, y, T), p(x, y, 1.2), p(8.75, 1.15, 3.1), p(7.6, 1.8, 3.95), p(7.02, 2.1, 3.80), A, 1, .95); a, b = V(p(7.02, 2.1, 3.80)), V(p(6.98, 2.2, 3.62)); tint(.9, D); bar(COAT, a, b, .16, .16); tint(.9, STEEL); bar(ALLOY, b, b+(b-a)*.35, .07, .07)
def work():
    table(2.1, D, TAN, (1.25, .85), 1.40); y = CY; casing(CX-1.9, y, Z, 1.42, 2.1, 'cfc6b2', 'slots'); with_top = [(CX-1.35, .16), (CX-.4, .16)]
    tint(.96, 'cfc6b2'); [block(a-.14, a+w, y-.30, y+.30, Z+1.36, Z+1.52, COAT) for a, w in with_top]
    with placed(Matrix.Translation(V((5.6, CY, CARRY[2])))): slide_(6.3-CARRY[2])
    robot((5.6, y, 6.3), (5.6, y, 5.7), (5.0, y-.5, 5.0), (5.95, y-.15, 4.95), (6.1, y-.05, 4.45), A, -1, .95); tint(.9, D); bar(COAT, (6.1, y-.05, 4.45), (6.1, y-.05, 4.14), .20, .20)
    screen(4.6, 7.9, .54, 3, 1.45, D); tint(1., 'd9a520'); far() or [block(4.6, 10.0, .30, .38, T, T+.012, COAT)]
def switches(x, y0, y1, z0, z1, out=.44):
    """The switch cabinet that stands out of the west end: three doors, a canopy, cables into the wall and a warning triangle."""
    H = '8b9599'; f = x-out; pan(f, x+.02, y0, y1, z0, z1, H, None, .04); pan(f-.03, x, y0-.06, y1+.06, z1, z1+.09, D, None, .02); pan(f+.05, x, y0+.05, y1-.05, z0-.16, z0, D, None, .02); w = (y1-y0)/3
    for i in range(3):
        a, b = y0+w*i+.05, y0+w*(i+1)-.05; tint(1.04, H); block(f-.025, f, a, b, z0+.07, z1-.07, COAT); tint(.4, D); far() or [block(f-.075, f-.025, q, q+.05, (z0+z1)/2-.22, (z0+z1)/2+.22, COAT) for q in ((b-.13,) if i == 2 else (a+.08,) if i == 0 else ())]; near() and [block(f-.032, f-.024, a+.22, b-.12, z0+.22+.09*k, z0+.26+.09*k, BLACK) for k in range(5)]; near() and [block(f-.045, f-.024, (a if i else b)-.02, (a if i else b)+.03, h, h+.14, COAT) for h in (z0+.3, z1-.5)]
    flat_ = lambda m, d, pts: faces(m, [V((f-d, u, z)) for u, z in pts], [tuple(range(len(pts)))]); c, h = (y0+y1)/2, z0+1.42; tri = lambda q: [(c+q, h-q*.577), (c-q, h-q*.577), (c, h+q*1.155)]
    tint(.12); flat_(BLACK, .029, tri(.56)); tint(1., 'f2b705'); flat_(COAT, .034, tri(.46)); tint(.12); bolt = [V((f-.039, c-u, h+z)) for u, z in ((.05, .42), (-.13, .04), (-.01, .06), (-.09, -.24), (.13, .13), (.01, .11))]; faces(BLACK, bolt, [(0, 1, 2, 5), (2, 3, 4, 5)]); faces(BLACK, bolt, [(5, 2, 1, 0), (5, 4, 3, 2)])
    tint(1., 'f2b705'); far() or [block(f-.031, f-.024, y0+.05, y1-.05, z, z+.05, COAT) for z in (z0+.07, z1-.12)]
    tint(.45, D); far() or [tube(COAT, [(f+.2, q, z1+.05), (f+.2, q, z1+.42), (x+.05, q, z1+.42)], .06, 12 if near() else 8, .12) for q in (y0+1.25, y0+1.45, y0+1.65, y0+1.85)]
def fixed():
    slab(T, lambda x, y: .10, 14)
    with placed(PLOT_AT): goods_line(D); shells(); back(); bridge(); work()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('WorkCarry', None, at(*CARRY), carry), ('WorkArm', None, at(*FLOOR), floor_robot)]+[(f'WorkSpool{i}', None, at(1.66, 2.4, z), lambda: spool(0, 0, 0, .74, 1.38)) for i, z in enumerate(SPOOLS)]
if __name__ == '__main__': build(PARTS, 'assembly_g4', 12.3)
