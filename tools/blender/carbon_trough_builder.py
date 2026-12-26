"""Loose carbon on a flat conveyor: side boards that make the belt an open trough, the bed of powder on it, and what
stands at its two ends. The conveyors keep their own models; these parts go on top (scripts/carbon_trough.gd).
blender -b --factory-startup --python-exit-code 1 --python tools/blender/carbon_trough_builder.py -- --output assets/conveyors/carbon

  carbon_trough, _half, _corner, _merge   boards_* and bed_* for each shape of single conveyor, on its belt at 0.80 m
  carbon_trough_end      the board that closes an open end
  carbon_trough_spout    end board, and the elbow that turns a Carbon Source's outlet down onto the belt; fall_* is the powder
  carbon_trough_lip      ploughs that narrow the bed to the hopper it tips into; fall_* again
  chamber_carbon_hopper  the open hopper and hand-turned screw of the grade 1 Process Chamber, rim at 1.20 m like every
                         other carbon hopper. Its origin is the middle of the chamber.

Axes are Godot's: X east, Y up, Z south. End pieces have the tile edge at z = 0 and the belt behind them, at z < 0.
A bed's UV is (distance from the middle, distance along the belt) in metres; a side branch adds 10 to the first.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import curved_shapes, shared_materials
import molten_channel_builder as ch
import iron_runner_builder as runners
from workshop_mesh import Build

ROOT = Path(__file__).resolve().parents[2]
BELT = .80
# Flared boards, inside the rails and sensors of every grade (.455 m).
BOARD = [(.398, .806), (.440, 1.000), (.454, 1.000), (.454, .985), (.410, .806)]
BED = [(.418, .895), (.350, .915), (.230, .945), (.110, .962), (.0, .966)]
M = {}


def materials():
    M.clear(); M['iron'] = shared_materials.material(ROOT, 'Shared_Iron', 'workshop'); M['concrete'] = shared_materials.material(ROOT, 'Shared_Concrete', 'workshop')
    M['board'] = bpy.data.materials.new('Workshop_Timber')   # The game puts its own timber here, or iron on the steel conveyors.
    m = bpy.data.materials.new('Carbon_Powder'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.03, .03, .033, 1); bs.inputs['Roughness'].default_value = 1.; M['carbon'] = m


def up(ob):
    for f in ob.data.polygons:
        if f.normal.z < 0: f.flip()


def bed(b, sides, along, tee=False):
    ch.loft(b, 'Bed', sides, [(max(d, 1e-3), y) for d, y in BED], M['carbon'], False)
    for ob in [o for o in b.col.objects if o.name.startswith('Bed')]:
        up(ob); uv = ob.data.uv_layers['Surface'].data
        for f in ob.data.polygons:
            xs = [(ob.data.vertices[v].co.x, -ob.data.vertices[v].co.y) for v in f.vertices]
            side = tee and sum(p[0] for p in xs)/len(xs) > abs(sum(p[1] for p in xs)/len(xs))
            for li in f.loop_indices:
                co = ob.data.vertices[ob.data.loops[li].vertex_index].co; x, z = co.x, -co.y
                uv[li].uv = (z+10, x) if side else along(x, z)
        for f in ob.data.polygons: f.use_smooth = True


def cleats(b, places):
    """Flat iron straps that hold a board to the frame below it."""
    if b.lod == 'far': return
    for (x, z), (nx, nz) in places:
        b.beam('Board_strap', (x+nx*.412, .795, z+nz*.412), (x+nx*.459, .992, z+nz*.459), .014, M['iron'], .055)
        if b.lod == 'near': b.cyl('Strap_bolt', (x+nx*.462, .945, z+nz*.462), .010, .012, M['iron'], 'x' if abs(nx) > abs(nz) else 'z')


def shape(b, piece):
    if piece == 'corner':
        sides = ch.curve(b.lod); ch.loft(b, 'Board', sides, BOARD, M['board'], True)
        bed(b, sides, lambda x, z: (math.hypot(1-x, 1+z)-1, 4*math.atan2(1+z, 1-x)/math.pi-1))
        cleats(b, [((1-math.cos(math.radians(a)), -1+math.sin(math.radians(a))), (s*-math.cos(math.radians(a)), s*math.sin(math.radians(a)))) for a in (22, 68) for s in (1, -1)])
    elif piece == 'merge':
        sides = ch.tee(); ch.loft(b, 'Board', sides, BOARD, M['board']); bed(b, sides, lambda x, z: (x, z), True)
        cleats(b, [((0, z), (-1, 0)) for z in (-.5, .5)]+[((0, z), (1, 0)) for z in (-.75, .75)]+[((.75, 0), (0, s)) for s in (-1, 1)])
    else:
        half = 1 if piece == 'half' else 2; sides = ch.straight(-half, half)
        ch.loft(b, 'Board', sides, BOARD, M['board']); bed(b, sides, lambda x, z: (x, z))
        cleats(b, [((0, z), (s, 0)) for z in ((-.5, .5) if half == 1 else (-1.7, -.6, .6, 1.7)) for s in (-1, 1)])


def end_board(b):
    b.mesh('End_board', [(x, y, z) for z in (-.030, -.016) for x, y in ((-.400, .806), (.400, .806), (.445, 1.000), (-.445, 1.000))],
           [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['iron'])


def powder(b, name, rows, u=1.):
    """A falling sheet of powder through rows of points, with the bed's kind of UV."""
    n = len(rows[0]); ob = b.mesh(name, [p for r in rows for p in r], [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)], M['carbon'])
    s = [0.]
    for i in range(1, len(rows)): s.append(s[-1]+math.dist(rows[i][n//2], rows[i-1][n//2]))
    uv = ob.data.uv_layers['Surface'].data
    for loop in ob.data.loops: uv[loop.index].uv = (rows[loop.vertex_index//n][loop.vertex_index % n][0]*u, s[loop.vertex_index//n])
    for f in ob.data.polygons: f.use_smooth = True
    return ob


def spout(b):
    end_board(b)
    n = {'near': 7, 'medium': 5, 'far': 3}[b.lod]; r = .17
    arc = [(0, 1.2-r+r*math.cos(a), -(.05+r*math.sin(a))) for a in [i*math.pi/2/(n-1) for i in range(n)]]
    b.cyl('Spout_flange', (0, 1.2, -.012), .108, .024, M['iron'], 'z')
    b.tube('Spout_elbow', [(0, 1.2, -.012)]+arc+[(0, 1.035, -.22)], .078, M['iron'])
    b.cyl('Spout_mouth', (0, 1.040, -.22), .092, .034, M['iron'])
    if b.lod == 'near':
        for i in range(6): a = math.tau*i/6; b.cyl('Flange_bolt', (.090*math.cos(a), 1.2+.090*math.sin(a), -.030), .009, .014, M['iron'], 'z')


def spout_fall(b):
    n = 9; ring = lambda y, r: [(r*math.cos(math.tau*i/(n-1)), y, -.22+r*math.sin(math.tau*i/(n-1))) for i in range(n)]
    powder(b, 'Fall', [ring(1.03, .050), ring(1.0, .056), ring(.965, .085), ring(.930, .20)])


def lip(b):
    for s in (-1, 1):   # A plough: a closed wedge standing on the belt, from the board to the narrow mouth.
        plan = [(s*.436, -.42), (s*.215, -.02), (s*.215, .045), (s*.436, .012)]
        b.mesh('Plough', [(x, y, z) for y in (.812, 1.0) for x, z in plan], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['iron'])


def lip_fall(b):
    rows = []
    for z, y, w in ((-.20, .968, .25), (-.03, .945, .205), (.035, .905, .20), (.075, .82, .19), (.105, .70, .17), (.120, .56, .15)):
        rows.append([(w*u, y-.045*u*u*(1 if z < 0 else .5), z+(.0 if z < 0 else -.02*u*u)) for u in (-1, -.6, -.2, .2, .6, 1)])
    powder(b, 'Fall', rows)


def hopper(b):
    iron = M['iron']; z0, z1 = -4.985, -4.455; t = .012
    top = [(-.42, z0), (.42, z0), (.42, z1), (-.42, z1)]; neck = [(-.075, -4.86), (.075, -4.86), (.075, -4.58), (-.075, -4.58)]
    outer = [(x, 1.2, z) for x, z in top]+[(x, .955, z) for x, z in neck]
    inner = [(x-math.copysign(t, x), 1.2, z+(t if z == z0 else -t)) for x, z in top]+[(x*.82, .958, z+(t if z == -4.86 else -t)) for x, z in neck]
    wall = [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]
    for name, pts in (('Hopper_outside', outer), ('Hopper_inside', inner)):
        ob = b.mesh(name, pts, wall, iron); inside = name.endswith('inside')
        for f in ob.data.polygons:   # Outside walls look away from the middle, inside walls towards it.
            c = f.center; away = c.x*f.normal.x+(c.y-4.72)*f.normal.y
            if (away < 0) != inside: f.flip()
    for p, q in (((-.445, z0+.012), (.445, z0+.012)), ((-.445, z1), (.445, z1)), ((-.43, z0), (-.43, z1)), ((.43, z0), (.43, z1))):
        b.beam('Hopper_rim', (p[0], 1.190, p[1]), (q[0], 1.190, q[1]), .024, iron)
    a, e = (0, .905, -4.90), (0, 1.2, -2.10)
    b.tube('Screw_casing', [a, e], .074, iron); at = lambda z: .905+(z+4.90)/2.80*.295
    for z in (-4.89, -4.50, -3.30): b.tube('Casing_flange', [(0, at(z-.02), z-.02), (0, at(z+.02), z+.02)], .100, iron)
    b.box('Hopper_neck', (0, .945, -4.72), (.150, .055, .28), iron)
    # The hand crank turns the screw through a gearbox beside the hopper, clear of the belt.
    b.box('Crank_gearbox', (.130, .905, -4.80), (.150, .170, .150), iron)
    b.cyl('Crank_shaft', (.365, .905, -4.80), .018, .34, iron, 'x')
    b.beam('Crank_arm', (.535, .905, -4.80), (.535, .745, -4.70), .030, iron); b.cyl('Crank_grip', (.600, .745, -4.70), .020, .13, iron, 'x')
    for x in (-.405, .405):
        for z in (z0+.03, z1-.02):
            b.beam('Hopper_leg', (x, .02, z), (x, 1.185, z), .036, iron); b.box('Leg_plate', (x, .012, z), (.10, .024, .09), iron)
        if b.lod != 'far': b.beam('Leg_brace', (x, .32, z0+.03), (x, .32, z1-.02), .024, iron)
    for z in (-3.90, -2.95):
        b.box('Screw_foot', (0, .09, z), (.36, .18, .34), M['concrete']); b.beam('Screw_support', (0, .18, z), (0, at(z)-.05, z), .05, iron)


def heap(b):
    x, z0, z1 = .335, -4.945, -4.495; zs = [z0+(z1-z0)*i/4 for i in range(5)]
    powder(b, 'Bed', [[(x*u, 1.130+.050*(1-u*u)*(1-(2*i/4-1)**2), z) for u in (-1, -.5, 0, .5, 1)] for i, z in enumerate(zs)]); up(b.col.objects[-1])


PIECES = {**{'carbon_trough'+s: ('boards', 'bed') for s in ('', '_half', '_corner', '_merge')}, 'carbon_trough_end': ('boards',),
          'carbon_trough_spout': ('boards', 'fall'), 'carbon_trough_lip': ('boards', 'fall'), 'chamber_carbon_hopper': ('hopper', 'bed')}


def main(out):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for name, parts in PIECES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); materials(); runtime = []; report[name] = {}
        for lod in ('near', 'medium', 'far'):
            random.seed(17); col = bpy.data.collections.new(lod); bpy.context.scene.collection.children.link(col); b = Build(lod, col, M['iron'], M['concrete'])
            if name == 'carbon_trough_end': end_board(b)
            elif name.endswith('spout'): spout(b); spout_fall(b)
            elif name.endswith('lip'): lip(b); lip_fall(b)
            elif name.endswith('hopper'): hopper(b); heap(b)
            else: shape(b, name.replace('carbon_trough', '').strip('_'))
            loose = [o for o in col.objects if o.name.startswith(('Bed', 'Fall'))]; solid = [o for o in col.objects if o not in loose]
            for obs, part in zip((solid, loose), parts):
                ob = ch.joined(obs, part+'_'+lod); runtime.append(ob); report[name][ob.name] = len(ob.data.loop_triangles)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime: ob.select_set(True)
        bpy.context.view_layer.objects.active = runtime[0]
        bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                                  export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    runners.share_textures(out, PIECES)
    print('CARBON_TROUGH', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
