"""Assembly G3 on its 16 x 10 m plot: closed bodies on one axis, with only the pressing in the open. 26 December 2026.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/assembly_shell_builder.py -- --output assets/buildings/assembly

How it works. The western section, in brushed stainless steel, takes the parts in from the goods line and winds the copper. The hall along the back passes
housings and rotors to the turntable in the middle. The eastern section presses: a yoke with three jaws rides out on four rods and slides the rotor home.
The oil for the press waits under pressure in the long vessel on the eastern roof. Finished motors leave behind it to the goods line.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly_kit import *

W, D, A = 'd9d5ca', '3b4247', 'c9702a'
S_, STEELY = STAINLESS, 'c8d0d7'
Z = 2.75; Y = 3.05; WZ = 2.52          # the axis of the bodies; that of the work
YOKE = (8.42, CY, WZ)
SKIN = (1.45, 1.35, .34, .45); FANS = [(5.75+1.65*i, 6.45, 7.88, .56) for i in range(3)]; WINGS = [(2.42, 3.05, 5.98, .50), (13.45, 3.05, 5.98, .50)]


def strap(x, cy, cz, hy, hz, cut=.42, w=.30, out=.09): hulk(octo(cy, cz, hy+out, hz+out, cut), x-w/2, x+w/2, 'X', D, .95, .05, skin=(9., 9., .36, 0))
def wires(x, side, y, z, h, k=3, cut=1.48):
    """Cables clipped along a strap, up the front and over the slope."""
    if far(): return
    for i in range(k):
        q = x+side*(.02+.055*i); d = .13; tint(.32+.06*i); tube(BLACK, [(q, y-h-d, .75), (q, y-h-d, z+h-cut*.72), (q, y-h+cut*.72-d*.4, z+h+d), (q, y+.3, z+h+d)], .022, 6 if near() else 4, .12)
    tint(.6, STEEL); near() and [box(ALLOY, (x+side*.07, y-h-.12, b), (.20, .05, .05)) for b in (1.2, 1.9, 2.6, 3.3)]
def side_doors(x, y0, y1, z0, z1, k, m, hue):
    if far(): return
    w = (y1-y0)/k
    for i in range(k): a = y0+w*i; tint(.30); block(x-.008, x, a+.01, a+w-.01, z0, z1, BLACK); [faces(m, [V((x-.026, u, h)) for u, h in ((a+.03, z0+.02+(z1-z0-.04)*r0), (a+.03, z0+.02+(z1-z0-.04)*r1), (a+w-.03, z0+.02+(z1-z0-.04)*r1), (a+w-.03, z0+.02+(z1-z0-.04)*r0))], [(3, 2, 1, 0)], False, [lin(hue, q) for q in (v0, v1, v1, v0)]) for (r0, v0), (r1, v1) in zip(SHEEN, SHEEN[1:])]; tint(.4, D); near() and [block(x-.07, x-.02, a+(.10 if i % 2 else w-.14), a+(.14 if i % 2 else w-.10), (z0+z1)/2-.14, (z0+z1)/2+.14, COAT)]
def pedestal(x, y, z0):
    """The dark base of a fan on a shoulder."""
    hulk([(x-.95, z0), (x+.95, z0), (x+.66, z0+.52), (x-.66, z0+.52)], y-.92, y+.92, 'Y', D, .92, .16, skin=(9., 9., .30, 0))
def fan(x, y, z, r):
    with here(x, y, z):
        tint(.9, STEEL); rev(ALLOY, [(-.05, r+.12), (.16, r+.10), (.20, r+.05), (.20, r-.02), (.02, r-.02)], 36); tint(.12); rev(BLACK, [(.03, r-.01), (.03, 0)], 32); tint(.62, STEEL); near() and [g.torus(COAT, (0, 0), .21, q*r, .011, 30, 4) for q in (.22, .48, .74)]; near() and [bar(COAT, (r*math.cos(t), r*math.sin(t), .21), (-r*math.cos(t), -r*math.sin(t), .21), .018) for t in (0, math.pi/4, math.pi/2, math.pi*3/4)]
def west():
    """Stainless steel: the winding section and the hall end behind it, one body in two heights."""
    hulk([(4.9, T), (8.2, T), (8.2, 5.4), (7.5, 6.1), (5.7, 6.1), (4.9, 5.3)], .35, 4.28, 'X', STEELY, 1., .5, S_, .86, SKIN, [(2, .30, .62, .22, .78)], 3)
    hulk(octo(Y, Z, 2.55, 2.55), .35, 4.35, 'X', STEELY, 1.03, .55, S_, .84, SKIN, [(5, .30, .50, .28, .72), (5, .62, .82, .28, .72)], 5); [strap(x, Y, Z, 2.55, 2.55) for x in (1.15, 3.75)]; hulk(octo(Y, Z, 2.0, 2.0), 4.2, 4.95, 'X', D, .95, .25, skin=(9., 9., .3, 0))
    side_doors(.35, 2.15, 3.95, 1.25, 4.05, 3, S_, STEELY); side_doors(.35, 5.65, 7.4, .5, 4.6, 2, S_, STEELY); wires(1.15, -1, Y, Z, 2.64); wires(3.75, 1, Y, Z, 2.64, 2); pedestal(2.42, Y, 5.24); fan(*WINGS[0]); lit(TEAL, lambda m: box(m, (2.45, Y-2.555, Z+.62), (1.75, .03, .05))); louvres('-y', Y-2.55, 1.62, 3.28, Z-.75, Z+.32, D, .4)
    air_unit(2.2, 6.6, 6.1, 1.9, 1.35, .85, 'c9ccca'); hulk([(Y-2.2, T), (Y+2.2, T), (Y+1.7, 1.0), (Y-1.7, 1.0)], .6, 4.2, 'X', D, .9, .2)
    # A lagged pipe ties the two bodies together over the gap.
    duct([(3.05, 4.3, 5.1), (3.05, 4.3, 5.62), (3.05, 5.2, 5.95), (3.05, 5.75, 5.95)], .17, .3, S_, STEELY)
def hall():
    hulk([(4.9, T), (8.2, T), (8.2, 5.4), (7.5, 6.1), (5.7, 6.1), (4.9, 5.3)], 4.2, 15.65, 'X', W, 1.02, .5, None, .80, SKIN, seed=9)
    hulk([(4.6, 4.6), (8.25, 4.6), (8.25, 7.1), (7.3, 7.9), (5.5, 7.9), (4.35, 6.6)], 4.3, 10.6, 'X', W, 1.05, .6, None, .84, SKIN, [(4, .62, .74, .30, .70), (4, .14, .24, .55, .80), (2, .3, .5, .25, .7)], 7); pan(4.65, 10.25, 4.45, 5.2, T, 4.75, W, None, .06, 1., SKIN)
    for x in (4.35, 10.55): hulk([(6.42+u*1.90, 4.0+v*3.89) for u, v in ((-.66, -1), (.66, -1), (1, -.66), (1, .66), (.5, 1), (-.5, 1), (-1, .66), (-1, -.66))], x-.18, x+.18, 'X', D, .95, .05, skin=(9., 9., .36, 0))
    if near(): # Cables follow the dark frames over the roof.
        for x, s in ((4.35, 1), (10.55, 1)): [(tint(.30+.07*i), tube(BLACK, [(x+s*(.22+.055*i), 4.44, .8), (x+s*(.22+.055*i), 4.44, 6.35), (x+s*(.22+.055*i), 5.38, 7.96), (x+s*(.22+.055*i), 7.2, 7.96)], .022, 6, .15)) for i in range(3)]; tint(.6, STEEL); [box(ALLOY, (x+s*.27, 4.42, b), (.22, .05, .05)) for b in (1.4, 2.4, 3.4, 4.4, 5.4)]
    [fan(*f) for f in FANS]
    cover('-y', 4.45, 5.05, 6.6, 3.0, 4.4, W); cover('-y', 4.45, 8.2, 9.9, 3.0, 4.4, W); way(2., 8.1); way(14., 8.1); tint(.05); block(1.3, 2.7, 8.19, 8.22, .7, 2.1, BLACK); block(13.25, 14.75, 8.19, 8.22, .7, 2.6, BLACK)
    [louvres('y', 8.2, a, a+2.2, 1.0, 2.6, D, .4) for a in (4.9, 7.6)]; [cover('y', 8.2, a, a+1.7, 3.2, 4.9, W) for a in (4.7, 6.6, 8.5, 11.2)]; cover('y', 8.2, 10.4, 12.6, .8, 2.6, W); lit(TEAL, lambda m: [box(m, (a, 8.21, 3.4), (2.2, .02, .06)) for a in (2., 14.)]); tint(.9, D); [(block(a, a+.12, 8.18, 8.34, .62, h, COAT), block(b, b+.12, 8.18, 8.34, .62, h, COAT), block(a, b+.12, 8.18, 8.34, h, h+.12, COAT)) for a, b, h in ((1.18, 2.70, 2.1), (13.13, 14.75, 2.6))]
def oil():
    """Where the two coolers stood: the vessel that keeps the press's oil under pressure, on saddles, with its valves and pipes to the press."""
    x0, x1, y, z, r = 11.35, 15.0, 6.55, 6.98, .60; tint(.9, D); block(11.15, 15.2, 5.85, 7.25, 6.08, 6.18, COAT)
    with lying((x0, y, z), 'X'):
        L = x1-x0; n = 44; tint(1.0, STEELY); rev(S_, [(-.30, 0), (-.27, r*.42), (-.17, r*.75), (0, r), (L, r), (L+.17, r*.75), (L+.27, r*.42), (L+.30, 0)], n); tint(.85, D); [rev(COAT, [(a, r-.01), (a, r+.045), (a+.16, r+.045), (a+.16, r-.01)], n) for a in (.42, L-.58)]
        tint(.8, STEELY); far() or [rev(S_, [(a, r-.01), (a, r+.018), (a+.05, r+.018), (a+.05, r-.01)], n) for a in (.0, L/2-.03, L-.05)]; tint(.9, D); rev(COAT, [(L+.26, r*.34), (L+.36, r*.34), (L+.36, 0)], 24); bolts_round(r*.27, L+.37, 8, .045)
    for x in (x0+.50, x1-.50): hulk([(y-.62, 6.18), (y+.62, 6.18), (y+.52, 6.78), (y-.52, 6.78)], x-.11, x+.11, 'X', D, .95, .04)
    # A valve block with two hand wheels and a gauge; two pipes go down over the shoulder of the pressing section.
    pan(12.55, 13.85, 5.72, 6.02, 6.18, 6.62, 'b7862f', None, .05); [tube_((x, 6.0, 6.45), (x, 6.35, 6.55), .07) for x in (12.8, 13.6)]
    for x in (12.85, 13.55):
        with lying((x, 5.72, 6.42), '-Y'): tint(.8, STEEL); rev(ALLOY, [(0, .05), (.12, .05), (.12, 0)], 12); tint(.95, 'b23a2c'); near() and g.torus(COAT, (0, 0), .12, .12, .018, 20, 6); near() and [bar(COAT, (.12*math.cos(t), .12*math.sin(t), .12), (-.12*math.cos(t), -.12*math.sin(t), .12), .02) for t in (0, math.pi/2)]
    with lying((13.2, 5.72, 6.46), '-Y'): tint(.95, STEEL); far() or rev(ALLOY, [(0, .10), (.05, .10), (.05, 0)], 20); tint(1., 'eceae2'); far() or rev(COAT, [(.052, .08), (.054, .08), (.054, 0)], 18)
    for x in (11.95, 14.45):
        duct([(x, 5.96, 6.62), (x, 5.45, 6.62), (x, 4.9, 6.1), (x, 4.35, 5.62), (x, 4.35, 5.2)], .115, .28, S_, STEELY, 1.02, 3.); tint(.85, D)
        with here(x, 4.35): rev(COAT, [(5.28, .11), (5.28, .22), (5.36, .22), (5.36, .11)], 22); bolts_round(.17, 5.37, 8, .04)
    slim_rail([(11.15, 7.32, 6.1), (12.5, 7.32, 6.1), (13.85, 7.32, 6.1), (15.2, 7.32, 6.1)], .9)
def tube_(a, b, r): tint(.9, STEELY); bar(S_, a, b, r*1.8, r*1.8)
def east():
    hulk(octo(Y, Z, 2.55, 2.55), 11.3, 15.65, 'X', W, 1.03, .55, None, .82, SKIN, [(5, .30, .46, .28, .72), (5, .60, .74, .28, .72)], 11); [strap(x, Y, Z, 2.55, 2.55) for x in (12.0, 14.9)]; hulk(octo(Y, Z, 2.05, 2.05), 10.2, 11.5, 'X', D, .95, .3, skin=(9., 1.4, .3, 0), hatch=[(5, .3, .7, .2, .8), (6, .3, .7, .3, .6)]); hulk(octo(Y, Z, 1.45, 1.45), 9.5, 10.35, 'X', 'a9a69b', 1., .2, ALLOY, skin=(9., 1., .28, 0))
    hulk([(Y-2.2, T), (Y+2.2, T), (Y+1.7, 1.0), (Y-1.7, 1.0)], 11.2, 15.4, 'X', D, .9, .2); pedestal(13.45, Y, 5.24); fan(*WINGS[1]); wires(12.0, 1, Y, Z, 2.64); wires(14.9, 1, Y, Z, 2.64, 2); lit(TEAL, lambda m: box(m, (13.45, Y-2.555, Z+.62), (2.0, .03, .05))); louvres('-y', Y-2.55, 12.62, 14.3, Z-.75, Z+.32, D, .4)
    [cover('x', 15.65, a, a+1.1, 1.35, 3.9, W) for a in (1.85, 3.1)]; louvres('x', 15.65, 5.7, 7.4, .9, 2.4, D, .4); cover('x', 15.65, 5.7, 7.4, 2.8, 4.7, W)
def work():
    table(2.0, D, A, (1.22, .72), 1.46); casing(CX-1.9, CY, WZ, 1.20, 2.1, CREAM, 'grid', None, 20); tint(.9, D)
    with lying((9.5, Y, Z), 'X'): bolts_round(1.02, .02, 12, .09)
    tint(.8, D); [rod((0, CY+u*.95, WZ+v*.95), 'X', .16, 9.34, 9.56, COAT, 18) for u, v in SQUARE]; rod((0, CY, WZ), 'X', .46, 9.36, 9.56, COAT, 30); screen(4.7, 9.5, .54, 4)
    hulk([(9.0, T), (9.3, T), (9.3, 1.0), (9.0, 1.0)], .72, 1.0, 'Y', D, .95, .04); tint(.95, STEEL); g.hexa(COAT, [(9.15+u*.24, .86+v*.20, z+v*.08) for z in (1.02, 1.10) for u, v in SQUARE]); near() and [(tint(1., c), box(COAT, (9.02+.09*i, .84, 1.135), (.05, .05, .03))) for i, c in enumerate(('b23a2c', '3c8a4a', 'e0b030'))]
def yoke():
    """The ring with its jaws, its four rods and hoses, and the rotor it holds; drawn from the middle of the ring's west face."""
    tint(1., 'cdd0d1'); [rod((0, u*.95, v*.95), 'X', .105, -.16, 2.5, S_, 18) for u, v in SQUARE]; rod((0, 0, 0), 'X', .34, .46, 2.5, S_, 32); tint(.8, D); [rod((0, u*.95, v*.95), 'X', .17, a, a+.07, COAT, 16) for u, v in SQUARE for a in (-.08, .48)]; drumlike((0, 0, 0), 'X', .62, .44, .56, COAT, 36)
    [bar(COAT, (.50, .5*math.cos(t), .5*math.sin(t)), (.50, 1.1*math.cos(t), 1.1*math.sin(t)), .14, .24) for t in (math.pi/2+math.tau*i/3 for i in range(3))]
    with lying((0, 0, 0), 'X'):
        tint(1., A); rev(COAT, [(0, .90), (0, 1.36), (.09, 1.45), (.39, 1.45), (.48, 1.36), (.48, .90), (0, .90)], 52); bolts_round(1.24, -.012, 18, .06)
        for t in (math.tau*i/3+.52 for i in range(3)): tint(.92, D); box(COAT, (.80*math.cos(t), .80*math.sin(t), .22), (.44, .34, .36), t); tint(.95, STEEL); box(ALLOY, (.96*math.cos(t), .96*math.sin(t), -.05), (.30, .20, .10), t); tint(.9, BRIGHT); box(ALLOY, (.585*math.cos(t), .585*math.sin(t), .20), (.11, .40, .46), t)
    [hose([(2.5, e*.8, 1.02), (.95, e*.8, 1.02), (.66, e*.85, 1.25), (.30, e*.85, 1.32-.38*abs(e)*.55)], .05, .14) for e in (-.62, 0, .62)]; rotor(6.02-YOKE[0], 0, 0, 1.14)
def fixed():
    spots = [near_to((-1., -2.), 3.4)]; slab(T, lambda x, y: .22*max(f(x, y) for f in spots), 14)
    with placed(PLOT_AT): goods_line(D); hall(); west(); east(); oil(); work()


PARTS = [('Steel', None, Matrix.Identity(4), fixed), ('WorkYoke', None, at(*YOKE), yoke)]+[(f'WorkFan{i}', None, at(x, y, z+.11), lambda r=r: blades(r*.94, 6, '555d61')) for i, (x, y, z, r) in enumerate(FANS+WINGS)]
if __name__ == '__main__': build(PARTS, 'assembly_g3', 9.5)
