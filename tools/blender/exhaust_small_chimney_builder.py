"""The grade 1 Exhaust Chimney on its 6 x 6 m plot: one straight brick and steel chimney, 22 m tall, for one furnace and its Heat Source.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/exhaust_small_chimney_builder.py -- --output assets/buildings/steelworks/salvage

The owner, 25 Dec 2026: "a single chimney with no reinforced base", "no wedge shape, just a cylinder with the first 3m height made of brick",
"the brick can be a bit thicker than the recovered metal tube". So a straight tube of four recovered lengths stands on a straight brick foot.
One smoke pipe comes in from the south, 3.2 m up like every gas pipe, and rises into the steel just above the brickwork; the soot is raked out
on the north side. Pipes from other sides run on into the brickwork (scripts/port_slide.gd, core).
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from exhaust_brick_chimney_builder import shades, turn

T = .15; EDGE = 3.; SMOKE, PIPE = 3.2, .52
BRICKED, H = 1.20, 3.          # radius of the brick foot, and how high it goes
STEEL, MOUTH = .90, 22.        # radius of the tube, and its top


def brick():
    """The foot: plain round brickwork with one thin band and a concrete ring on top."""
    n = 36 if near() else 20 if not far() else 10; m = 16 if near() else 5 if not far() else 1; zs = [T+(H-T)*j/m for j in range(m+1)]; around = round(math.tau*BRICKED*FINE*16)/16; W = [math.tau*i/n for i in range(n+1)]
    side = lambda t, q: abs((t-q+math.pi) % math.tau-math.pi)*BRICKED
    dirt = lambda t, z: max(.55*math.exp(-((z-T)/.45)**2), .7*max(0, 1-math.hypot(side(t, -math.pi/2), z-9)/1.3), .8*max(0, 1-math.hypot(side(t, math.pi/2)*1.1, (z-1.9)*.8)/1.3), .55*math.exp(-((H-z)/1.2)**2), .05)
    c = shades(17, lambda u, z: dirt(u/BRICKED, z)); pts = [(BRICKED*math.cos(t), BRICKED*math.sin(t), z) for z in zs for t in W]
    faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], True, [c((i % n)*math.tau*BRICKED/n, z) for z in zs for i in range(n+1)], [(i/n*around, z*FINE) for z in zs for i in range(n+1)])
    for z in (1.95,): tint(.72); hoop(z, BRICKED, .16, .04, IRON, 32); tint(.6); far() or [box(RUST, ((BRICKED+.07)*math.cos(q), (BRICKED+.07)*math.sin(q), z), (.10, .16, .20), q) for q in (.6, .6+math.pi)]
    tint(.72); rev(CON, [(H-.02, BRICKED-.05), (H-.02, BRICKED+.06), (H+.14, BRICKED+.06), (H+.14, 0)], 32)


def stack():
    """Four lengths of recovered tube, bolted flange to flange, the top one sooty."""
    z0 = H+.14; n = 28; L = (MOUTH-.1-z0)/4; tint(.8); rev(RUST, [(z0, STEEL-.04), (z0, STEEL+.12), (z0+.08, STEEL+.12), (z0+.08, STEEL)], n); tint(.55); bolts(z0+.10, STEEL+.07, 12, .06)
    for i, kind in enumerate(('plain', 'ivory', 'rust', 'zinc')):
        a, b = z0+L*i, z0+L*(i+1); q = 1 if far() else 2
        for j in range(q):
            c, d = a+(b-a)*j/q, a+(b-a)*(j+1)/q
            if kind == 'ivory': shell([(c, STEEL), (d, STEEL)], IVORY, n, .98, PAINT, .55, .4*i+.8*j)
            elif kind == 'rust': tint(.92-.08*j); rev(RUST, [(c, STEEL), (d, STEEL)], n)
            elif kind == 'plain': tint(.92-.05*j, 'a9b0b1'); rev(ZINC, [(c, STEEL), (d, STEEL)], n)
            else:
                black = [.055, .052, .05]; clean = lin('dfe3e3', .95); rev(ZINC, [(c, STEEL), (d, STEEL)], n, [blend(clean, black, t) for t in ((.15, .55) if j == 0 else (.55, .97))] if q == 2 else [clean, black])
        if i: tint(.66); hoop(a, STEEL, .18, .09, RUST, n); tint(.5); bolts(a+.10, STEEL+.05, 12, .05)
    tint(.5); rev(RUST, [(MOUTH-.18, STEEL-.02), (MOUTH-.18, STEEL+.10), (MOUTH, STEEL+.10), (MOUTH, STEEL-.07)], n); tint(.30); rev(BLACK, [(MOUTH, STEEL-.07), (MOUTH-1.2, STEEL-.07), (MOUTH-1.2, 0)], n)


def breeching():
    """The fumes come in at the plot's edge, 3.2 m up like every gas pipe, and rise into the steel clear of the brickwork."""
    a, b, c = V((0, -EDGE, SMOKE)), V((0, -2.2, SMOKE)), V((0, -.35, SMOKE+1.25)); u = (c-b).normalized(); tint(.95, 'a9b0b1'); tube(ZINC, [a, b, c], PIPE, 22, .7); tint(.7)
    g.collar(a, a+V((0, .14, 0)), .5, PIPE+.14, .14); e = b+u*((STEEL+.02-2.2)/-u.y); tint(.6); g.collar(e-u*.42, e-u*.30, .5, PIPE+.10, .10)
    if not far(): tint(.6); [bar(IRON, (s*.34, -2.45, T), (s*.34, -2.45, SMOKE-PIPE*.72), .09) for s in (-1, 1)]; bar(IRON, (-.44, -2.45, SMOKE-PIPE-.03), (.44, -2.45, SMOKE-PIPE-.03), .10); bar(IRON, (-.34, -2.45, T+.3), (.34, -2.45, SMOKE-PIPE-.3), .06)


def soot_door():
    """On the north side: the arched iron door the soot is raked out of, a bucket under it and the rake."""
    with turn(2):
        F = -BRICKED-.20; n = 10 if near() else 6 if not far() else 4; W, H, top = .42, .95, .46
        arch = lambda w, r, z0: [(-w, z0), (-w, H)]+[(-w*math.cos(math.pi*i/n), H+r*math.sin(math.pi*i/n)) for i in range(1, n)]+[(w, H), (w, z0)]
        outer, inner = arch(W+.17, top+.15, T), arch(W, top-.02, T+.14); k = len(outer); tint(.80)
        faces(IRON, [(u, F, z) for u, z in outer]+[(u, F, z) for u, z in inner], [(i, k+i, k+i+1, i+1) for i in range(k-1)]+[(k-1, 2*k-1, k, 0)], False)
        tint(.6); faces(IRON, [(u, F, z) for u, z in outer]+[(u, F+.45, z) for u, z in outer], [(i, i+1, k+i+1, k+i) for i in range(k-1)], False)
        tint(.09); faces(BLACK, [(u, F+.07, z) for u, z in inner], [tuple(range(k))], False); tint(.10); faces(BLACK, [(u, F, z) for u, z in inner]+[(u, F+.07, z) for u, z in inner], [(k+i, k+i+1, i+1, i) for i in range(k-1)]+[(k-1, 2*k-1, k, 0)], False)
        # The door, swung right back against the wall.
        with placed(Matrix.Translation(V((W+.06, F-.02, 0))) @ Matrix.Rotation(math.radians(174), 4, 'Z')):
            leaf = arch(W, top-.02, T+.14); m = len(leaf); tint(.95); p = [(u-W, d, z) for d in (-.025, .025) for u, z in leaf]; faces(IRON, p, [tuple(range(m))[::-1], tuple(range(m, 2*m))]+[(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)])
            tint(.6); [box(RUST, (-W, -.04, z), (2*W-.05, .04, .08)) for z in (.45, .95)]; box(IRON, (-2*W+.12, -.07, .7), (.04, .07, .24))
        if far(): return
        bx = -1.30; by = -2.72
        with spot((bx, by, T)): tint(.75); rev(ZINC, [(0, .15), (.30, .19), (.30, .17), (.26, .16)], 16); tint(.2); rev(BLACK, [(.24, .165), (.24, 0)], 16)
        a, b = V((1.95, -.95, T+.02)), V((1.17, -.41, 1.85)); tint(.7); tube(WOOD, [a, b], .02, 8); tint(.6); bar(IRON, a+V((-.16, 0, .03)), a+V((.16, 0, .03)), .05, .09)


def fixed():
    dirt = near_to((0, 2.75), 1.4); slab(T, lambda x, y: max(.8*dirt(x, y), .4*max(0, 1-abs(math.hypot(x, y)-BRICKED-.05)/.6))); brick(); stack(); breeching(); soot_door()


PARTS = [('Steel', None, Matrix.Identity(4), fixed)]
MARKS = {'Port_exhaust_in': (0, -EDGE, SMOKE), 'StackMouth': (0, 0, MOUTH)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'exhaust_small_chimney.glb').resolve(), pictures, (EDGE, EDGE), 22.01)
