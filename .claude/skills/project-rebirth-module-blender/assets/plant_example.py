"""EXAMPLE: a very small plant on a plot of 12 x 9 m, to copy as the start of a real one.
module.py builds it once it is copied into tools/blender as <name>_builder.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *

TOWER, R = (4., 5.), 1.2                              # places first, so that every pipe can name what it goes to


def slab(): ground([(TOWER, 3., .3)])
def tower():
    column(TOWER, R, 9., STEELP, (4., 7.4), math.radians(-60), (7.8, 8.6))       # height, walkways, where its ladder stands, purple band
def barrel_():
    drum_((7.0, 5., 1.6), 4., .8, CREAM)
def pipes():
    run([(TOWER[0]+R-.06, 5., 3.), (8.2, 5., 3.), (8.2, 5., 2.36)], .16)         # square out of the tower, square down into the drum
    run([(8.4, 5.-.76, 1.6), (8.4, 1., 1.6), (8.4, 1., LOW), (11.4, 1., LOW)], .14, ends=(True, False)); port_at('E', 1., .14); valve((8.4, 2.6, 1.6), UP, .18)
    port_at('W', 5., .16); run([(.6, 5., LOW), (TOWER[0]-R+.06, 5., LOW)], .16, ends=(False, True))
def main(grade=1):
    plot(globals(), 3, 12., 9.)
    finish('plant_example', grade, [slab, tower, barrel_, pipes], {'Port_gas_in': (0, 5., LOW), 'Port_liquor_out': (12., 1., LOW)}, 10.5)
if __name__ == '__main__': main()
