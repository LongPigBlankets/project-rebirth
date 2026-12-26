"""The iron runners of the steelworks: the furnace's tap spout, and the process chamber's iron inlet and steel tap. Each is a piece of the
Molten Metal Channel's own trough, so a channel laid to the port carries straight on.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/iron_runner_builder.py -- --output DIR

Axes are Godot's and the origin is the middle of the module: X east, Y up, Z south. The path runs from the port inwards.
"""
import argparse, json, math, os, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import molten_channel_builder as ch
from workshop_mesh import Build

# The port is at the first point. The last point is inside the wall it runs into.
RUNNERS = {
    # On the 24 x 20 m plot of the tall furnace: from its south-east tap, down the middle of the casting shed and out to the east.
    'furnace_iron_runner': {'path': [(10, 9), (7.88, 9), (7.88, 3.64), (7.21, 2.9)], 'back': (-1, 0), 'piers': [(9.4, 9, 90), (7.88, 7.6, 0), (7.88, 5.6, 0)], 'size': (10, 12)},
    # On the chamber's 40 m plot: iron to the pan of the hoist, and steel from the tap to the south port.
    'chamber_iron_runner': {'path': [(-20, -11), (-19.2, -11), (-19.2, -18.25), (-18.2, -18.25), (-17.5, -17.55)], 'back': (1, 0), 'piers': [(-19.55, -11, 90), (-19.2, -13.4, 0), (-19.2, -16.0, 0)], 'size': (20, 20), 'lip': True},
    'chamber_steel_runner': {'path': [(-11, 20), (-11, 17.4), (-7.0, 12.9), (-6.25, 11.4)], 'back': (0, -1), 'piers': [(-11, 19.4, 0), (-11, 17.6, 0), (-9.0, 15.15, -48), (-7.6, 13.6, -48)], 'size': (20, 20), 'metal': 'steel'},
}


def walls(path):
    """The two sides of a trough along a bent path, each a function: distance from the middle -> points."""
    def side(sign):
        def points(d):
            out = []
            for i, p in enumerate(path):
                dirs = [(path[j+1][0]-path[j][0], path[j+1][1]-path[j][1]) for j in (i-1, i) if 0 <= j < len(path)-1]
                ns = [(-dz/math.hypot(dx, dz), dx/math.hypot(dx, dz)) for dx, dz in dirs]
                nx, nz = sum(n[0] for n in ns), sum(n[1] for n in ns); l = math.hypot(nx, nz); nx /= l; nz /= l
                k = sign*d/(nx*ns[0][0]+nz*ns[0][1]); out.append((p[0]+nx*k, p[1]+nz*k))
            return out
        return points
    return [side(1), side(-1)]


def lip(b, spec):
    """The clay tongue the iron runs off, over the rim of the pan."""
    (x0, z0), (x1, z1) = spec['path'][-2:]; l = math.hypot(x1-x0, z1-z0); dx, dz = (x1-x0)/l, (z1-z0)/l
    ps = [(x1+dx*v-dz*u, z1+dz*v+dx*u) for u, v in ((-.36, -.06), (.36, -.06), (.24, .34), (-.24, .34))]
    b.mesh('Pouring_lip', [(p[0], y, p[1]) for y in (.63, .70) for p in ps], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], ch.M['clay'])


def share_textures(out, names):
    """Point every picture at the file the channel pieces already use, by the picture's name."""
    sys.path.insert(0, str(ch.ROOT/'tools')); import dedupe_textures as D
    pieces = ch.ROOT/'assets/conveyors/molten'; known = {}
    for image in D.read_glb(pieces/'molten_channel_g1.glb')[0]['images']:
        known[image['name']] = Path(os.path.relpath((pieces/image['uri']).resolve(), out)).as_posix()
    for name in names:
        document, binary = D.read_glb(out/(name+'.glb'))
        uris = {i: known[image_name] for i, image_name, _ in D.embedded_images(document, binary)}
        D.write_glb(out/(name+'.glb'), *D.externalise(document, binary, uris))


def main(out):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for name, spec in RUNNERS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); ch.materials(); runtime = []; report[name] = {}
        for lod in ('near', 'medium', 'far'):
            random.seed(7); col = bpy.data.collections.new(lod); bpy.context.scene.collection.children.link(col)
            b = Build(lod, col, ch.M['iron'], ch.M['concrete']); sides = walls(spec['path']); at = spec['path'][0]
            ch.trough(b, sides, False)
            along = 'z' if spec['back'][0] == 0 else 'x'
            ch.end_cap(b, at, along); ch.band(b, at, spec['back'], .045, 4, .006)
            for x, z, turn in spec['piers']: ch.pier(b, x, z, math.radians(turn), .52, .36)
            if spec.get('lip'): lip(b, spec)
            solid = list(col.objects)
            ch.floor(b, 'Metal', sides, ch.METAL, ch.LEVEL, ch.M['metal'])
            hot = [ob for ob in col.objects if ob not in solid]
            for ob in hot: ch.face_up(ob)
            w, d = spec['size']
            for ob in solid+hot:
                for v in ob.data.vertices: assert abs(v.co.x) <= w+.001 and abs(v.co.y) <= d+.001 and v.co.z > -.001, (name, ob.name, tuple(v.co))
            for obs, part in ((solid, 'runner'), (hot, spec.get('metal', 'metal'))):
                ob = ch.joined(obs, part+'_'+lod); runtime.append(ob); report[name][ob.name] = len(ob.data.loop_triangles)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime: ob.select_set(True)
        bpy.context.view_layer.objects.active = runtime[0]
        bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    share_textures(out, RUNNERS)
    print('IRON_RUNNERS', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
