"""The four water pipes and the pump's outlet spur, from the reviewed Grade 2 pipe kit (pipe_shapes.py).
blender -b --factory-startup --python-exit-code 1 --python tools/blender/water_pipe_builder.py -- --output DIR

Copper with bolted iron flanges on iron and concrete stands (owner, 2026-09-27: Grade 2 is copper). It differs
from the kit in three ways. The pieces stand at the heights the game's ports use (0.35 m cold, 1.05 m hot).
The contents rings carry no flow arrow, because water runs either way through these pipes. And the rings sit
clear of the stand and the flanges, a metre apart along any run.
"""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipe_shapes import PipeShapes, linear, material, rounded_path, xyz

CONTRACT = {'outer_radius_m': .09, 'bore_radius_m': .074, 'band_width_m': .27, 'band_repeat_m': 1.0,
            'band_border_m': 0, 'gas_band_gap_m': .09}
BEND = .4
COLD, HOT = .35, 1.05
PIECES = {'water_pipe': ('straight', COLD), 'water_pipe_elbow': ('elbow', COLD), 'hot_water_pipe': ('straight', HOT),
          'hot_water_pipe_elbow': ('elbow', HOT), 'pump_outlet': ('spur', COLD)}


class Pipes(PipeShapes):
    """The kit's shapes at the weight of a piece the player lays by the dozen."""
    def __init__(self, m, contract, lod):
        super().__init__(m, contract, lod); self.radial = {'near': 24, 'medium': 16, 'far': 8}[lod]

    def weld(self, p, direction, rough=True):
        if self.lod != 'near': return
        self.lod = 'medium'; super().weld(p, direction, rough); self.lod = 'near'


def materials():
    return {'Copper': material('Pipe_Copper', linear('A66A44'), .42, .8), 'ForgedIron': material('Pipe_ForgedIron', linear('34383A'), .72, .6),
            'WorkingSteel': material('Pipe_WorkingSteel', linear('8A8F92'), .45, .8), 'FineConcrete': material('Pipe_FineConcrete', linear('8F8C84'), .9),
            'Water': material('Pipe_Water', linear('58B9DC'), .48), 'HotWater': material('Pipe_HotWater', linear('F09A59'), .48),
            'witness': material('Pipe_IdentifierBorder', linear('D5D0BB'), .65)}


def pipe(s, path, rings, good):
    """One copper wall with painted lengths let into it end to end, so paint and copper never share a surface.
    `rings` are (start, end) distances along the path, all on straight stretches."""
    path = [Vector(p) for p in path]
    length = sum((b-a).length for a, b in zip(path, path[1:]))
    cuts = [0] + [d for ring in rings for d in ring] + [length]
    for k, (start, end) in enumerate(zip(cuts, cuts[1:])):
        points = []; walked = 0
        for a, b in zip(path, path[1:]):
            step = (b-a).length
            for d in (start, end):
                if walked-1e-6 <= d <= walked+step+1e-6: points.append((d, a.lerp(b, max(0, min(1, (d-walked)/step)))))
            if start < walked < end: points.append((walked, a))
            walked += step
        run = []
        for d, p in sorted(points, key=lambda q: q[0]):
            if not run or (p-run[-1]).length > 1e-5: run.append(p)
        ob = s.tube('Contents_ring' if k % 2 else 'Copper_wall', run, bands=False)
        if k % 2:
            ob.data.materials.clear(); ob.data.materials.append(s.m[good])
            for face in ob.data.polygons: face.material_index = 0


def stand(s, x, h, z=0):
    if h > .4: return s.support(x, h, z)
    # A cold pipe lies too low for legs: its saddle bolts to a sleeper.
    s.saddle(x, h, z)
    s.box('Sleeper', (x, .068, z), (.34, .136, .62), 'FineConcrete')
    s.box('Sole_plate', (x, .163, z), (.26, .054, .40))
    if s.lod == 'near':
        for dx in (-.095, .095):
            for dz in (-.165, .165): s.cylinder('Anchor', (x+dx, .188, z+dz), (x+dx, .206, z+dz), .013, vertices=6)


def turned(s, first, at, degrees):
    """Turn everything made since `first` about the upright through `at` (Godot axes)."""
    bpy.context.view_layer.update()
    pivot = Matrix.Translation(xyz(at)); m = pivot @ Matrix.Rotation(math.radians(degrees), 4, 'Z') @ pivot.inverted()
    for ob in s.objects[first:]: ob.matrix_world = m @ ob.matrix_world


def build(s, shape, h, good):
    steps = {'near': 10, 'medium': 6, 'far': 4}[s.lod]
    if shape == 'elbow':
        path = rounded_path([(-1, h, 0), (0, h, 0), (0, h, -1)], BEND, steps)
        end = sum((b-a).length for a, b in zip(path, path[1:]))
        pipe(s, path, [(.20, .47), (end-.47, end-.20)], good)
        # One stand under the middle of the bend, square to the pipe there.
        c = BEND*(1-math.sqrt(.5)); first = len(s.objects)
        stand(s, -c, h, -c); turned(s, first, (-c, h, -c), 45)
    else:
        x0, x1 = (-1, 1) if shape == 'straight' else (-1.8, 0)
        path = [Vector((x0, h, 0)), Vector((x1, h, 0))]
        pipe(s, path, [(.365, .635), (1.365, 1.635)] if shape == 'straight' else [(1.165, 1.435)], good)
        if shape == 'straight': stand(s, 0, h)
    ends = [(path[0], path[0]-path[1]), (path[-1], path[-1]-path[-2])]
    for p, d in ends if shape != 'spur' else ends[1:]: s.flange(p, d.normalized())


def joined(objects, name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects: ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]; bpy.ops.object.join()
    ob = bpy.context.object; ob.name = ob.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # Drop slots no face uses, so every surface is a colour that shows.
    used = {p.material_index for p in ob.data.polygons}
    for i in reversed(range(len(ob.data.materials))):
        if i not in used: ob.active_material_index = i; bpy.ops.object.material_slot_remove()
    ob.data.calc_loop_triangles(); return ob


def main(out):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for kind, (shape, h) in PIECES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        m = materials(); runtime = []; report[kind] = {}
        for lod in ('near', 'medium', 'far'):
            s = Pipes(m, CONTRACT, lod); s.m['contents'] = m['Water']
            build(s, shape, h, 'HotWater' if h == HOT else 'Water')
            ob = joined(s.objects, kind+'_'+lod); runtime.append(ob)
            vs = [v.co for v in ob.data.vertices]
            report[kind][lod] = {'triangles': len(ob.data.loop_triangles), 'surfaces': len(ob.data.materials)}
            lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
            assert abs(lo[2]) < .002 or shape == 'spur', (kind, lod, 'must stand on the ground', lo[2])
            if shape != 'spur':  # Flange faces lie on the tile edges, and nothing crosses them.
                assert abs(lo[0]+1) < .001 and hi[0] < 1.0005 and -1.0005 < lo[1] and hi[1] < 1.0005, (kind, lo, hi)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime: ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(out/(kind+'.glb')), export_format='GLB', use_selection=True, export_yup=True)
    print('WATER_PIPES', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
