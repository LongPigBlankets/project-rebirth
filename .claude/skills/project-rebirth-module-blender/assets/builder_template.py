"""<Module> G<n> on its 16 x 10 m plot: <what stands on it>. <date>.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build <this file> --out assets/buildings/draft_<name>

How it works. <Where goods come in, what happens to them, where they leave. What drives it. Where dust or shavings go.>

This starter is a plated body with louvres and a pair of open gears beside the goods line. Replace the lot.
"""
import sys
from pathlib import Path
KIT = Path.cwd()/'tools'/'blender'      # builders run from the repository's root
sys.path.insert(0, str(KIT))
from assembly_kit import *

NAME, TOP_ = 'starter_g3', 5.0          # the file's name, and the height it stays under
BLUE_ = '4a6371'
X0, X1, Y0, Y1 = 5.0, 14.0, 1.6, 6.6    # the body
W, FACE = .22, Y0-.30                   # the gears' width, and where their backs stand
R0, K0, K1 = .95, 30, 12; R1 = R0*K1/K0 # as many teeth per metre on both, or they do not mesh
G0 = (8.4, 2.3, R0, K0)                 # a wheel: its middle as (x, z), radius, teeth
G1 = (*beside(G0, R1, 35.), R1, K1)
TURNS = mesh([G0, G1])


def body():
    """An outline seen from the end, carried from west to east; skin = plate length, plate height, stud spacing, streaks."""
    outline = [(Y0, .5), (Y1, .5), (Y1, 3.4), (Y1-1.0, 4.5), (Y0+1.0, 4.5), (Y0, 3.4)]
    hulk(outline, X0, X1, axis='X', hue=BLUE_, skin=(2.2, 1.4, .55, 0))
    tint(.5, DARK); block(X0+.2, X1-.2, Y0+.2, Y1-.2, T, .52, COAT)
    louvres('-y', Y0, 11.2, 13.2, 1.2, 2.4, BLUE_)
    for g_ in (G0, G1): tint(.4, DARK); rod((g_[0], 0, g_[1]), 'Y', .11, FACE+.01, Y0+.1, ALLOY)     # the gears' bearings


def fixed():
    """The plot is drawn round its own middle, everything else from the south-west corner."""
    slab(T, lambda x, y: .2*near_to((0., -3.), 4.)(x, y), 14)
    with placed(PLOT_AT): goods_line(); body()


PARTS = [('Steel', None, Matrix.Identity(4), fixed)]
PARTS += [(f'CutGear{i}', None, at(w[0], FACE, w[1]), lambda w=w, t=t: spur(w[2], w[3], W, t)) for i, (w, t) in enumerate(zip((G0, G1), TURNS))]
if __name__ == '__main__': build(PARTS, NAME, TOP_, shop.MARKS)
