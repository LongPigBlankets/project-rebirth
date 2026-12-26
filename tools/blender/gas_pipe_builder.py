"""The Gas Pipe: a wide iron pipe near the ground for fuel gas and for the fumes of furnaces, one gas to a line.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/gas_pipe_builder.py -- --output assets/conveyors/gas

Laid like a conveyor (scripts/conveyor_route.gd), so it has the same four pieces: a 4 m length, a 2 m length, a bend and
a tee. Salvaged dark iron pipe, 42 cm across, bolted at worn steel flanges, strapped down on concrete sleepers, with one
sand-coloured ring to say what it is for. Its middle stands 0.45 m up, as high as the gas ports.
Axes as in the game: x east, y up, z south. The lengths run north to south, the bend joins north and east, the tee adds east.
"""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipe_shapes import PipeShapes, linear, material, rounded_path
from water_pipe_builder import joined, turned

H, OUT, IN = .45, .21, .185
CONTRACT = {'outer_radius_m': OUT, 'bore_radius_m': IN, 'band_width_m': .2, 'band_repeat_m': 1., 'band_border_m': 0, 'gas_band_gap_m': .05}
PIECES = {'gas_pipe': 2., 'gas_pipe_half': 1., 'gas_pipe_corner': 1., 'gas_pipe_splitter': 1.}


def materials():
    return {'ForgedIron': material('Pipe_ForgedIron', linear('34383A'), .72, .6), 'WorkingSteel': material('Pipe_WorkingSteel', linear('8A8F92'), .5, .8),
            'FineConcrete': material('Pipe_FineConcrete', linear('8F8C84'), .9), 'Gas': material('Pipe_Gas', linear('D8BA86'), .55)}


class Gas(PipeShapes):
    def __init__(self, m, lod):
        m = dict(m); m['contents'] = m['Gas']; m['witness'] = m['Gas']
        super().__init__(m, CONTRACT, lod); self.radial = {'near': 28, 'medium': 18, 'far': 10}[lod]; self.body_role = 'ForgedIron'

    def ring(self, p, d, outer, half, role, inner=OUT-.004):
        p, d = Vector(p), Vector(d).normalized()
        self.tube('Ring_'+role, [p-d*half, p+d*half], outer, inner, False, role=role)

    def end(self, p, d):
        """A bolted flange whose face lies on the tile's edge."""
        p, d = Vector(p), Vector(d).normalized()
        self.ring(p-d*.03, d, .3, .03, 'WorkingSteel', IN)
        if self.lod == 'far': return
        side = Vector((-d.z, 0, d.x)); up = Vector((0, 1, 0)); n = 10 if self.lod == 'near' else 6
        for k in range(n):
            a = math.tau*(k+.5)/n; q = p+.256*(side*math.cos(a)+up*math.sin(a))
            self.cylinder('Bolt', q-d*.055, q-d*.085, .02, 'ForgedIron', 6)

    def stand(self, p, degrees=0):
        """A concrete sleeper under the pipe and a steel strap round it."""
        first = len(self.objects); x, _, z = p
        self.box('Sleeper', (x, .09, z), (.9, .18, .34), 'FineConcrete')
        self.box('Chair', (x, .205, z), (.42, .07, .2))
        self.ring((x, H, z), (0, 0, 1), OUT+.018, .05, 'WorkingSteel')
        if self.lod != 'far':
            for s in (-1, 1):
                self.box('Lug', (x+s*.26, .215, z), (.16, .05, .13), 'WorkingSteel')
                if self.lod == 'near': self.cylinder('Anchor', (x+s*.29, .235, z), (x+s*.29, .275, z), .02, 'ForgedIron', 6)
        if degrees: turned(self, first, (x, 0, z), degrees)


def build(s, kind):
    half = PIECES[kind]
    if kind == 'gas_pipe_corner':
        path = rounded_path([(0, H, -1), (0, H, 0), (1, H, 0)], .55, {'near': 10, 'medium': 6, 'far': 4}[s.lod])
        s.tube('Wall', path, bands=False)
        s.end((0, H, -1), (0, 0, -1)); s.end((1, H, 0), (1, 0, 0))
        c = .55*(1-math.sqrt(.5)); s.stand((c, 0, -c), 45); s.ring((0, H, -.76), (0, 0, 1), OUT+.006, .06, 'Gas')
        return
    s.tube('Wall', [(0, H, -half), (0, H, half)], bands=False)
    s.end((0, H, -half), (0, 0, -1)); s.end((0, H, half), (0, 0, 1))
    if kind == 'gas_pipe_splitter':
        s.tube('Branch', [(.1, H, 0), (1, H, 0)], bands=False); s.end((1, H, 0), (1, 0, 0))
        s.ring((.25, H, 0), (1, 0, 0), OUT+.022, .035, 'WorkingSteel')  # The collar where the branch is welded on.
        for z in (-.55, .55): s.stand((0, 0, z))
        s.ring((.62, H, 0), (1, 0, 0), OUT+.006, .07, 'Gas')
        return
    for z in ((-1., 1.) if half == 2 else (0.,)): s.stand((0, 0, z))
    if half == 2: s.ring((0, H, .16), (0, 0, 1), .245, .03, 'ForgedIron')  # Two salvaged lengths welded end to end.
    s.ring((0, H, -.3 if half == 2 else -.5), (0, 0, 1), OUT+.006, .07, 'Gas')


def main(out):
    out.mkdir(parents=True, exist_ok=True); report = {}
    for kind, half in PIECES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); m = materials(); runtime = []; report[kind] = {}
        for lod in ('near', 'medium', 'far'):
            s = Gas(m, lod); build(s, kind); ob = joined(s.objects, 'pipe_'+lod); runtime.append(ob)
            vs = [v.co for v in ob.data.vertices]; lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
            report[kind][lod] = len(ob.data.loop_triangles)
            # Blender's y is the game's -z. Flange faces lie on the tile's edges, and nothing crosses them.
            assert abs(lo[2]) < .002 and hi[2] < .8 and lo[0] > -1.001 and hi[0] < 1.001 and abs(hi[1]-half) < .002 and lo[1] > -half-.002, (kind, lod, lo, hi)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime: ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(out/(kind+'.glb')), export_format='GLB', use_selection=True, export_yup=True)
    print('GAS_PIPES', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
