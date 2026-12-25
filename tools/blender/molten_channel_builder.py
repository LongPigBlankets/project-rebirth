"""Molten Metal Channel G1: an open iron trough, lined with fire clay, that runs liquid metal and glass between modules.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/molten_channel_builder.py -- --output DIR

  molten_channel_g1            4 m straight        molten_channel_g1_half      2 m straight
  molten_channel_g1_corner     a quarter turn      molten_channel_g1_splitter  a through trough with a branch to the east

The trough is 1.00 m wide over its rims, in the middle of its 2 m tile, and the metal stands at 0.80 m, the height of every
molten port. Each piece ends in half of a bolted joint on the tile edge, so any two pieces meet without a gap, and nothing
shows which way the metal runs. The metal is a separate mesh (metal_*), shown only while the channel carries some.
Axes are Godot's: X east, Y up, Z south. Unturned, a corner opens north and east.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import curved_shapes, shared_materials
from workshop_mesh import Build

ROOT = Path(__file__).resolve().parents[2]
HALF = .50     # of the 1 m the trough is wide
LEVEL = .80    # the metal
# Half of the cross-section as (distance from the middle, height): the iron shell from below, then the lining inwards.
SHELL = [(0, .500), (.300, .500), (.425, .872), (HALF, .872), (HALF, .916), (.410, .916)]
LINING = [(.410, .916), (.402, .940), (.342, .940), (.215, .690), (0, .690)]
COLLAR = [(0, .452), (.334, .452), (.471, .872)]   # a band round the outside of the shell
METAL = .279
M = {}


def materials():
    M.clear()
    for key, token in {'iron': 'Shared_Iron', 'clay': 'Shared_Refractory', 'brick': 'Shared_Brick', 'concrete': 'Shared_Concrete'}.items():
        M[key] = shared_materials.material(ROOT, token, 'workshop')
    m = bpy.data.materials.new('Molten_Metal'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.10, .035, .01, 1); bs.inputs['Roughness'].default_value = .55
    bs.inputs['Emission Color'].default_value = (1.0, .36, .055, 1); bs.inputs['Emission Strength'].default_value = 1.0
    M['metal'] = m


# ------------------------------------------------------------------ the ways a wall can run
# A side is a function: distance from the middle -> the points of that wall along the trough.
def straight(z0, z1): return [lambda d: [(-d, z0), (-d, z1)], lambda d: [(d, z0), (d, z1)]]


def curve(lod, a0=0., a1=90.):
    n = max(1, round({'near': 12, 'medium': 8, 'far': 4}[lod]*(a1-a0)/90))
    def side(sign):
        def points(d):
            r = 1+sign*d
            return [(1-r*math.cos(math.radians(a0+(a1-a0)*i/n)), -1+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
        return points
    return [side(1), side(-1)]


def tee(): return [lambda d: [(-d, -1), (-d, 1)], lambda d: [(d, -1), (d, -d), (1, -d)], lambda d: [(1, d), (d, d), (d, 1)]]


def eastward(x0, x1): return [lambda d: [(x0, -d), (x1, -d)], lambda d: [(x0, d), (x1, d)]]


def loft(b, name, sides, profile, mat, round_=False):
    """The walls of a profile run along every side. Where it reaches the middle (0), the sides meet as a floor."""
    for side in sides:
        rows = [[(x, y, z) for x, z in side(max(d, 1e-4))] for d, y in profile if d > 0]
        n = len(rows[0]); verts = [p for row in rows for p in row]
        faces = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)]
        ob = b.mesh(name, verts, faces, mat)
        if round_: curved_shapes.smooth(ob, math.radians(40))


def floor(b, name, sides, d, y, mat):
    if len(sides) == 2:
        a, c = sides[0](d), sides[1](d); n = len(a)
        b.mesh(name, [(x, y, z) for x, z in a+c], [(j, j+1, n+j+1, n+j) for j in range(n-1)], mat); return
    for p, q in (((-d, -1), (d, 1)), ((d, -d), (1, d))):
        b.mesh(name, [(p[0], y, p[1]), (q[0], y, p[1]), (q[0], y, q[1]), (p[0], y, q[1])], [(0, 1, 2, 3)], mat)


def face_up(ob):
    """A flat sheet has no inside, so its normals are set by hand."""
    for f in ob.data.polygons:
        if f.normal.z < 0: f.flip()


def trough(b, sides, smooth_):
    loft(b, 'Trough_shell', sides, SHELL, M['iron'], smooth_); floor(b, 'Trough_floor', sides, SHELL[1][0], SHELL[1][1], M['iron'])
    loft(b, 'Fire_clay_lining', sides, LINING, M['clay'], smooth_); floor(b, 'Fire_clay_floor', sides, LINING[3][0], LINING[3][1], M['clay'])


def end_cap(b, at, along):
    """Closes the cut end of the shell and lining, seen only where a channel stops."""
    half = SHELL[1:]+LINING[1:4]
    for sign in (-1, 1):
        verts = [(at[0]+(sign*d if along == 'z' else 0), y, at[1]+(sign*d if along == 'x' else 0)) for d, y in half]
        n = len(half)
        b.mesh('Lining_end', verts, [(0, 1, n-2, n-1), (1, 4, 5, n-2), (1, 2, 3, 4)], M['clay'])
    d, lo, hi = SHELL[1][0], SHELL[1][1], LINING[3][1]; e = LINING[3][0]
    pts = [(-d, lo), (d, lo), (e, hi), (-e, hi)]
    b.mesh('Lining_end', [(at[0]+(u if along == 'z' else 0), y, at[1]+(u if along == 'x' else 0)) for u, y in pts], [(0, 1, 2, 3)], M['clay'])


def band(b, at, along, long, bolts=0, proud=0.):
    """An iron band of length `long` round the outside, starting at `at` and going back into the piece along (dx, dz)."""
    dx, dz = along; across = (dz, dx) if dx == 0 else (0, 1)
    ax, az = (1, 0) if dz else (0, 1)
    outer = [(d+(proud if i else 0), y-(proud if i < 2 else 0)) for i, (d, y) in enumerate(COLLAR)]
    inner = [(0, .505), (.296, .505), (.420, .872)]
    ring = [(-d, y) for d, y in reversed(outer[1:])]+[(d, y) for d, y in outer[1:]]
    core = [(-d, y) for d, y in reversed(inner[1:])]+[(d, y) for d, y in inner[1:]]
    verts = []
    for t in (0, long):
        for pts in (ring, core):
            verts += [(at[0]+dx*t+ax*u, y, at[1]+dz*t+az*u) for u, y in pts]
    n = len(ring); faces = []
    for i in range(n-1):
        faces += [(i, i+1, 2*n+i+1, 2*n+i), (n+i, 3*n+i, 3*n+i+1, n+i+1), (i, n+i, n+i+1, i+1), (2*n+i, 2*n+i+1, 3*n+i+1, 3*n+i)]
    for i in (0, n-1): faces.append((i, 2*n+i, 3*n+i, n+i))
    b.mesh('Joint_band' if bolts else 'Stiffener_band', verts, faces, M['iron'])
    if b.lod != 'near' or not bolts: return
    for sign in (-1, 1):
        for d, y in ((.395, .70), (.435, .83)):
            p = (at[0]+dx*(long+.012)+ax*sign*(d+.004), y, at[1]+dz*(long+.012)+az*sign*(d+.004))
            b.cyl('Joint_bolt', p, .017, .024, M['iron'], 'z' if dz else 'x')


def rivets(b, x_or_z, along, step=.18, start=-.9, count=11, side=(-1, 1)):
    """A row under the rim, near only."""
    if b.lod != 'near': return
    for s in side:
        for i in range(count):
            t = start+i*step
            p = (s*(HALF-.002), .894, t) if along == 'z' else (t, .894, s*(HALF-.002))
            b.cyl('Rim_rivet', p, .0115, .014, M['iron'], 'x' if along == 'z' else 'z')


def pier(b, x, z, turn=0., wide=.52, deep=.42):
    """Bricks on a footing, and the iron saddle the trough sits in."""
    def at(u, v): c, s = math.cos(turn), math.sin(turn); return (x+u*c+v*s, z-u*s+v*c)
    def block(name, w, d, y0, y1, mat):
        ps = [at(u*w/2, v*d/2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b.mesh(name, [(p[0], y, p[1]) for y in (y0, y1) for p in ps], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)
    block('Footing', wide+.20, deep+.20, 0, .085, M['concrete'])
    block('Brick_pier', wide, deep, .085, .420, M['brick'])
    block('Saddle_plate', wide+.06, .20, .420, .455, M['iron'])
    if b.lod == 'far': return
    for s in (-1, 1):   # cheeks that hold the trough upright
        p, q = at(s*.285, 0), at(s*.452, 0)
        for v in (-.045, .045):
            c, e = at(s*.300, v), at(s*.462, v)
            b.beam('Saddle_cheek', (c[0], .445, c[1]), (e[0], .866, e[1]), .030, M['iron'], .050)
        if b.lod == 'near': b.cyl('Saddle_bolt', (at(s*.235, 0)[0], .465, at(s*.235, 0)[1]), .020, .030, M['iron'])


def gate(b, x, z, along):
    """A lifting plate on a screw, drawn up clear of the metal. Its frame stands on the rims."""
    ax, az = (1, 0) if along == 'z' else (0, 1)
    def p(u, y, v=0): return (x+ax*u+az*v, y, z+az*u+ax*v)
    def box(name, u, y, size, mat, v=0):
        b.box(name, p(u, y, v), (size[0], size[1], size[2]) if along == 'z' else (size[2], size[1], size[0]), mat)
    for s in (-1, 1):
        box('Gate_post', s*.448, 1.19, (.064, .55, .085), M['iron'])
        box('Gate_foot', s*.448, .927, (.100, .022, .150), M['iron'])
    box('Gate_head', 0, 1.480, (1.0, .070, .115), M['iron'])
    # The plate is as wide as the lined opening and has the same slope.
    top, low = (1.330, .335), (1.010, .205)
    for lo, hi, w0, w1, t, mat in ((low[0], low[0]+.17, low[1], (low[1]+top[1])/2+.01, .056, M['clay']), (low[0]+.17, top[0], .375, .400, .040, M['iron'])):
        verts = [p(u, y, v) for v in (-t/2, t/2) for u, y in ((-w0, lo), (w0, lo), (w1, hi), (-w1, hi))]
        b.mesh('Gate_plate', verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)
    b.cyl('Gate_screw', p(0, 1.500), .020, .42, M['iron'])
    if b.lod == 'far': return b.cyl('Gate_wheel', p(0, 1.665), .17, .03, M['iron'])
    n = 20 if b.lod == 'near' else 12; ring = [p(.17*math.cos(i*math.tau/n), 1.665, .17*math.sin(i*math.tau/n)) for i in range(n+1)]
    b.tube('Gate_wheel', ring, .017, M['iron'], 6)
    for a in (0, 1):
        u, v = (.17, 0) if a == 0 else (0, .17)
        b.beam('Wheel_spoke', p(-u, 1.665, -v), p(u, 1.665, v), .022, M['iron'])
    b.cyl('Wheel_hub', p(0, 1.665), .036, .055, M['iron'])


def spatter(b, spots):
    """Cold drips and skulls of metal on the rims."""
    if b.lod == 'far': return
    for x, z, r in spots:
        n = 7; ring = [(x+r*random.uniform(.7, 1.15)*math.cos(i*math.tau/n), .936, z+r*random.uniform(.7, 1.15)*math.sin(i*math.tau/n)) for i in range(n)]
        b.mesh('Cold_skull', ring+[(x, .936+r*.38, z)], [(i, (i+1) % n, n) for i in range(n)]+[tuple(reversed(range(n)))], M['iron'])


# ------------------------------------------------------------------ the pieces
def body(b, piece):
    if piece in ('', 'half'):
        h = 2 if piece == '' else 1; s = straight(-h, h); trough(b, s, False)
        ends = [((0, -h), 'z', (0, 1)), ((0, h), 'z', (0, -1))]
        for z in ((-1, 1) if h == 2 else (0,)): pier(b, 0, z)
        for z in ((-1.42, -.58, .58, 1.42) if h == 2 else (-.45, .45)): band(b, (0, z-.02), (0, 1), .04)
        if h == 2: band(b, (0, -.025), (0, 1), .05); rivets(b, 0, 'z', .175, -1.75, 21)
        else: rivets(b, 0, 'z', .175, -.7875, 10)
        spatter(b, [(-.372, -1.1, .035), (.375, .62, .045), (.368, .72, .028), (-.37, 1.55, .03)] if h == 2 else [(.372, -.3, .035), (-.37, .55, .04)])
    elif piece == 'corner':
        s = curve(b.lod); trough(b, s, True); ends = [((0, -1), 'z', (0, 1)), ((1, 0), 'x', (-1, 0))]
        c = 1-math.sqrt(.5); pier(b, c, -c, math.radians(45), .52, .46)
        spatter(b, [(1-1.37*math.cos(.7), -1+1.37*math.sin(.7), .042), (1-.63*math.cos(1.1), -1+.63*math.sin(1.1), .03)])
        if b.lod == 'near':
            for r, n in ((1.498, 13), (.502, 5)):
                for i in range(n):
                    a = math.radians(8+74*i/(n-1)); b.cyl('Rim_rivet', (1-r*math.cos(a), .894, -1+r*math.sin(a)), .0115, .014, M['iron'])
    else:
        s = tee(); trough(b, s, False)
        ends = [((0, -1), 'z', (0, 1)), ((0, 1), 'z', (0, -1)), ((1, 0), 'x', (-1, 0))]
        pier(b, 0, 0, 0, .66, .66); gate(b, 0, .72, 'z'); gate(b, .72, 0, 'x')
        rivets(b, 0, 'z', .175, -.7875, 10, (-1,))
        spatter(b, [(-.372, .1, .04), (-.37, .2, .026), (.40, -.42, .04)])
    for at, along, back in ends: end_cap(b, at, along); band(b, at, back, .045, 4, .006)
    return s


def metal(b, piece, sides):
    n = len(b.col.objects)
    if len(sides) == 2: floor(b, 'Metal', sides, METAL, LEVEL, M['metal'])
    else: floor(b, 'Metal', sides, METAL, LEVEL, M['metal'])
    for ob in list(b.col.objects)[n:]: face_up(ob)


def check(name, obs, half, long):
    for ob in obs:
        for v in ob.data.vertices:
            x, y, z = v.co.x, v.co.z, -v.co.y
            assert abs(x) <= half+.001 and abs(z) <= long+.001 and -.001 <= y <= 1.75, (name, ob.name, x, y, z)
            # One metre wide: everything above the footings keeps to the trough's own width on a straight.
            if name.endswith(('g1', 'half')) and y > .09: assert abs(x) <= HALF+.012, (name, ob.name, x)
    xs = [v.co.z for ob in obs if ob.name.startswith('Metal') for v in ob.data.vertices]
    assert xs and max(xs)-min(xs) < 1e-6 and abs(xs[0]-LEVEL) < 1e-6, (name, 'metal is not level at the ports')


def joined(objects, name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects: ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1: bpy.ops.object.join()
    ob = bpy.context.object; ob.name = ob.data.name = name; ob.data.calc_loop_triangles(); return ob


def main(out):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for piece in ('', 'half', 'corner', 'splitter'):
        name = 'molten_channel_g1'+('_'+piece if piece else ''); report[name] = {}
        bpy.ops.wm.read_factory_settings(use_empty=True); materials(); runtime = []
        for lod in ('near', 'medium', 'far'):
            random.seed(91); col = bpy.data.collections.new(lod); bpy.context.scene.collection.children.link(col)
            b = Build(lod, col, M['iron'], M['concrete']); sides = body(b, piece); solid = list(col.objects)
            metal(b, piece, sides); hot = [ob for ob in col.objects if ob not in solid]
            check(name, solid+hot, 1, 1 if piece else 2)
            for obs, part in ((solid, 'channel'), (hot, 'metal')):
                ob = joined(obs, part+'_'+lod); runtime.append(ob); report[name][ob.name] = (len(ob.data.loop_triangles), len(ob.data.materials))
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime: ob.select_set(True)
        bpy.context.view_layer.objects.active = runtime[0]
        bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    print('MOLTEN_CHANNEL', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
