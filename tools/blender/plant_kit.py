"""Shared shapes for chemical plants on a plot of any size. All of them come from modules the owner has approved, so a new plant that uses them
matches those in finish: the Liquid Reactors first of all, then the Gas Reactors, Reformers, Process Towers, Mixers and the salvage kit.

    from plant_kit import *
    plot(globals(), style=3, width=18., depth=12.)
    finish('contactor', 3, [ground, tower, pumps], {'Port_gas_in': (0, 9., PORT)}, top=18., moving=[('ContactorFan', (4., 5., 9.), None, fan)])

STYLE is the look, not the grade: 1 salvage of wood, brick and patched plate (Tech Levels 1 and 2), 2 clean painted and stainless steel (2 and 3),
3 a full modern plant (4), 4 cased and driverless (5 and up). It sets every colour below, so call `plot` before drawing and never write a hue by hand
if a name exists for it: BODY CREAM WHITE STEELP (stainless) GREYP DARKP FRAME TEALP BAND (purple) RAIL PIPEH SEAM; materials PAINT ZINC STAINLESS COAT CON IRON METAL WOOD.
In every drawing: x east, y north, z up, metres from the plot's south-west corner; T is the top of the slab; draw with near(), far() in mind.

Pipes      run(pts, r, hue) pipe with flanges at its ends · pipe(...) without · joints(places) · valve(p, away, r) · inline_pump(p, d) · feed_pump(x, y)
           port_at(edge, at, r, hue, z) the last piece at 'W' 'E' 'S' 'N' · into_ground · rack_(x0, x1, ys, z, pipes) · bore(p, d, r) where a pipe enters masonry
Vessels    column(c, r, h, hue, decks, a, band) upright with round walkways · drum_(p, L, r, hue) lying · standing(c, r, h, hue, seed, gate) tank · exchanger(p, L, r)
           top_condenser · hatch · nozzle · relief safety valve · polished_head · bright(profile) polished shell · gas.head · towers.courses painted shell
Access     gas.gallery round walkway · pillars round posts under it · ringrail · gas.way_up caged ladder on a walkway · ref.fence railing along points
Drives     lantern stirrer drive in an open frame · coupling · motor_up · gas.snail fan housing · gas.pump
Cased      soft(...) body with bevelled corners · octo eight-sided · cased(...) low pump house · fan_(x, y, z, r) roof fan · junction box
Salvage    beam timber · brickwork · round_bricks · sheets coloured recovered plate · staves · strap · mended barrels as in liquid.product1 and liquid.feed_stand
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import liquid_reactor_builder as liquid
from liquid_reactor_builder import *
gas, ref, towers = liquid.gas, liquid.ref, liquid.towers
EDGES = {'W': (-1, 0), 'E': (1, 0), 'S': (0, -1), 'N': (0, 1)}
SIZE = [18., 18.]


def plot(caller, style, width, depth):
    """Sets the size of the plot and the colours of a style, here and in the builder that asks."""
    SIZE[:] = [width, depth]; vars(liquid).update(W=width, DEPTH=depth); liquid.setup(style)
    names = ('G', 'PAINT', 'ZINC', 'PLUM', 'DARKP', 'STEELP', 'GREYP', 'FLANGE', 'RAIL', 'SEAM', 'BODY', 'CREAM', 'PIPEH', 'TEALP', 'BAND', 'IRONP', 'WHITE', 'METAL', 'FRAME', 'W')
    for v in (caller, globals()): v.update({n: vars(liquid)[n] for n in names})
def port_at(edge, at, r, hue=None, z=None, inner=.7):
    """The last piece of a pipe at an edge of the plot, with its open flange exactly on the edge. `at` is the distance along that edge from the south-west."""
    dx, dy = EDGES[edge]; e = V((SIZE[0] if dx > 0 else 0 if dx < 0 else at, SIZE[1] if dy > 0 else 0 if dy < 0 else at, liquid.LOW if z is None else z)); d = V((dx, dy, 0)); hue = hue or PIPEH
    pipe([e-d*inner, e-d*.06], r, hue, ends=False); mouth(tuple(e), (dx, dy, 0), r, hue)
def ground(dirt=()):
    """The slab of 3 m bays with its joints. `dirt` is a list of ((x, y), reach, strength) for stains under machines; salvage plants also get cracks."""
    w, d = SIZE; style = liquid.G; e = random.Random(3+style); k = {1: 1., 2: .6}.get(style, .4); blot = {1: .11, 2: .05}.get(style, .03); light = {1: .92, 2: 1.}.get(style, 1.04); step = .6 if near() else 1.2 if not far() else 3.
    tint(.62); block(.004, w-.004, .004, d-.004, 0, T, CON); nx, ny = math.ceil(w/step), math.ceil(d/step); bay = [[e.uniform(.72, .84) for _ in range(math.ceil(w/3)+1)] for _ in range(math.ceil(d/3)+1)]; pts, cols = [], []
    for j in range(ny+1):
        for i in range(nx+1):
            x, y = min(w-.01, max(.01, step*i)), min(d-.01, max(.01, step*j)); q = sum(s*near_to(p, r)(x, y) for p, r, s in dirt)*k+blot*(1+math.sin(x*1.3+2*math.sin(y*.9))*math.sin(y*1.7+1.4*math.sin(x*.7)))
            c = bay[int(y/3)][int(x/3)]*light*e.uniform(.93, 1.05)*(1-.8*min(1, q)); pts.append((x, y, T+.003)); cols.append([c, c*.98, c*.945])
    faces(CON, pts, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], False, cols)
    if far(): return
    tint(.28); [bar(CON, (.01, 3*n, T), (w-.01, 3*n, T), .05, .014) for n in range(1, math.ceil(d/3))]; [bar(CON, (3*n, .01, T), (3*n, d-.01, T), .05, .014) for n in range(1, math.ceil(w/3))]
    for _ in range({1: 26, 2: 6}.get(style, 0) if near() else 0):
        p = V((e.uniform(1, w-1), e.uniform(1, d-1), T)); a = e.uniform(0, 6)
        for _ in range(5): a += e.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*e.uniform(.3, .8); q = V((max(.1, min(w-.1, q.x)), max(.1, min(d-.1, q.y)), T)); (q-p).length > .05 and bar(CON, p, q, .03, .012); p = q
def finish(stem, grade, draws, marks, top, moving=(), prepare=None):
    """Builds the model in its three versions, or with --audit follows every pipe. `marks` and `moving` are in plot coordinates; a moving part is
    (name, place, direction of its own z axis or None, drawing) and is drawn round its own origin, so that the game can turn or slide it there."""
    w, d = SIZE; p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--audit', action='store_true'); p.add_argument('--count', action='store_true')
    q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); names = [getattr(f, '__name__', '?').replace('<lambda>', f'part{i}') for i, f in enumerate(draws)]
    def fixed():
        with here(-w/2, -d/2):
            for name, draw in zip(names, draws):
                liquid.OWNER[0] = name; was = liquid.weight(); before = {k: len(b.faces) for k, b in g.B.items()}; draw()
                if liquid.AUDIT: liquid.PIECES.append((name, {k: (before.get(k, 0), len(b.faces)) for k, b in g.B.items()}))
                if q.count: print('WEIGHT', g.LOD, name, liquid.weight()-was)
    if q.audit: liquid.AUDIT = True; g.LOD = 'near'; g.B.clear(); fixed(); liquid.follow(); return
    middle = V((w/2, d/2, 0)); parts = [('Steel', None, Matrix.Identity(4), fixed)]+[(n, None, Matrix.Translation(V(at)-middle) @ (toward(V(axis)) if axis else Matrix.Identity(4)), draw) for n, at, axis, draw in moving]
    fab.finishes(); prepare and prepare(); export(parts, {n: tuple(V(at)-middle) for n, at in marks.items()}, (Path(q.output)/f'{stem}_g{grade}.glb').resolve(), Pictures(), (w/2, d/2), top+.3)
