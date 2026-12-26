"""The grade 1 Power Pole, and the short mast on which its cables land beside a generator.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/power_pole_builder.py -- --output assets/buildings/power

A roadside telegraph pole put back to work: a tarred trunk in a collar of brick, one crossarm on two steel braces, and two insulators,
one white porcelain and one a brown bottle neck. The cables themselves hang from ARM at TOP; scripts/power_lines.gd draws them, turns the
crossarm across their way, and repeats these numbers. `landing` also stands on the Ventilation (ventilation_blower_builder.py).
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *

TOP, ARM = 7.9, .80            # where a cable is tied on a pole
LAND, REACH = 5.2, .42         # and on a mast
TAR, BLEACHED = 'f2e6d6', 'ffffff'


def insulator(x, y, z, hue):
    """A bell on an iron pin; the cable lies in the groove under its cap, at z."""
    with spot((x, y, z)):
        tint(.7); rev(IRON, [(-.26, 0), (-.26, .028), (-.06, .028)], 8)
        c = lin(hue, 1.); d = lin(hue, .62); n = 14 if near() else 8
        rev(PAINT, [(-.15, .03), (-.15, .115), (-.08, .10), (-.03, .062), (.02, .062), (.05, .085), (.10, .07), (.13, 0)], n, [d, d, c, c, d, c, c, c])


def trunk(x, y, z0, z1, r0, r1):
    n = 12 if near() else 7; tint(.95, TAR)
    with spot((x, y, 0)): rev(WOOD, [(z0, r0), (z0+.9, r0*.98), (z1-.12, r1), (z1, r1*.6), (z1, 0)], n)
    if not far():
        for z in (z0+1.15, z1-.95): tint(.62); hoop_at(x, y, z, r0+(r1-r0)*(z-z0)/(z1-z0))


def hoop_at(x, y, z, r):
    with spot((x, y, 0)): hoop(z, r, .07, .018, RUST, 12)


def pole_():
    # A square brick collar with a sloped mortar cap keeps the foot dry.
    tint(.9); box(BRICK, (0, 0, .24), (.92, .92, .48)); tint(.88); box(CON, (0, 0, .52), (1.02, 1.02, .10)); box(CON, (0, 0, .60), (.66, .66, .08))
    trunk(0, 0, .1, TOP+.42, .175, .115)
    z = TOP-.33; tint(1., BLEACHED); bar(WOOD, (-1.02, -.16, z), (1.02, -.16, z), .11, .14)
    if not far():
        for s in (-1, 1): tint(.72); bar(RUST, (s*.66, -.23, z-.02), (0, -.21, z-.72), .05, .018)
        tint(.6); bar(IRON, (0, -.30, z), (0, .22, z), .04)
    for s, hue in ((-1, 'd9d5c8'), (1, '6e4a2c')): insulator(s*ARM, -.16, TOP, hue)
    if near():
        # Climbing irons start above a child's reach, and a tin plate warns people off.
        for i in range(9): a = 1 if i % 2 else -1; tint(.7); bar(RUST, (a*.10, .03, 2.5+i*.45), (a*.30, .03, 2.5+i*.45), .028)
        tint(.95, YELLOW); box(PAINT, (0, -.19, 1.95), (.30, .02, .38)); tint(.35); bar(BLACK, (.04, -.205, 2.06), (-.05, -.205, 1.95), .035, .01); bar(BLACK, (.05, -.205, 1.95), (-.03, -.205, 1.83), .035, .01)


def landing(x, y, z0=0., foot=None):
    """A mast with its insulators at LAND. Two cables drop from them to a fuse box, and one goes on to `foot`, a point on the machine."""
    if z0 <= .2: tint(.88); box(CON, (x, y, z0+.10), (.62, .62, .20))
    trunk(x, y, z0+.05, LAND+.30, .125, .09)
    z = LAND-.30; tint(1., BLEACHED); bar(WOOD, (x-.58, y, z), (x+.58, y, z), .10, .12)
    for s, hue in ((-1, 'd9d5c8'), (1, '6e4a2c')): insulator(x+s*REACH, y, LAND, hue)
    b = z0+1.55; tint(.9, '7d8688'); box(PAINT, (x, y-.21, b), (.44, .20, .62)); tint(.95, YELLOW); far() or box(PAINT, (x, y-.315, b+.12), (.18, .012, .18))
    if far(): return
    tint(.32)
    for s in (-1, 1): tube(BLACK, [(x+s*REACH, y, LAND-.02), (x+s*.30, y-.10, LAND-.75), (x+s*.10, y-.17, b+.95), (x+s*.10, y-.21, b+.30)], .024, 6, .2)
    if foot is not None:
        f = V(foot); tint(.6); tube(RUST, [(x, y-.21, b-.30), (x, y-.21, z0+.42), (f.x, y-.21, z0+.42), (f.x, f.y, z0+.42), tuple(f)], .045, 8, .12)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); out = Path(q.output)
    export([('Steel', None, Matrix.Identity(4), pole_)], {}, (out/'power_pole_g1.glb').resolve(), pictures, (1.1, 1.1), 8.7)
    export([('Steel', None, Matrix.Identity(4), lambda: landing(0, 0))], {}, (out/'power_landing.glb').resolve(), pictures, (1., 1.), 5.8)
