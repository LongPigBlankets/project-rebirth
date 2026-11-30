"""Standard Blender review renders for built GLBs (near LOD only).

/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/blender/review_render.py -- --glb A.glb [--glb B.glb ...] --out DIR \
  [--views sw,ne,se,nw,top,south,east,west,north] [--water -0.12] [--show-ports] [--res 1400x1000]
  [--coverage [--spec ID] [--metrics FILE]]

Several GLBs are laid out west to east with a 2 m gap, so a family renders side by side. Port
markers (Port_*) can be shown as small spheres. Writes <label>-<view>.png into --out.
Godot and Blender differ only by axis convention: Godot +Z (south) is Blender -Y.

--coverage measures colour coverage on the first GLB: every material becomes one flat colour per
style-token class (industry paint, each accent, the base families, emissive, port band), the model is
rendered without lights or anti-aliasing from the game's sw, ne and strategy cameras, and the pixels are
counted. Shares of the module's visible pixels go to <label>-coverage.json, into the build's
<id>_metrics.json under "coverage", and are checked against the ranges in data/catalog/style_tokens.json
for the spec's tech_level. A material whose colour differs from its token counts as unknown. Exit code 1
when a range is broken, unless the spec's family opted out with "style_enforcement": "report".
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

p = argparse.ArgumentParser()
p.add_argument('--glb', action='append', required=True)
p.add_argument('--out', required=True)
p.add_argument('--label')
p.add_argument('--views', default='sw,ne,top,south,east')
p.add_argument('--water', type=float)
p.add_argument('--ground-size', type=float, help='Minimum ground-plane side length in metres for tall-asset reviews')
p.add_argument('--ortho-scale', type=float, help='Fixed square-frame metres for an iso ladder row')
p.add_argument('--iso-direction', choices=['sw','se','ne','nw'], default='sw', help='Compass side for fixed-scale isometric views, including component close-ups')
p.add_argument('--target', help='Fixed Blender XYZ camera target, comma-separated')
p.add_argument('--show-ports', action='store_true')
p.add_argument('--pose-json', help='Optional named local Godot transforms/visibility sampled from the actual runtime model')
p.add_argument('--res', default='1400x1000')
p.add_argument('--coverage', action='store_true')
p.add_argument('--finish-environment', action='store_true', help='Shared directional industrial reflection rig for material and sprite reviews')
p.add_argument('--industry', choices=['manufacturing','metallurgy','chemistry','power','agriculture','civic'], help='Preview industry tint without changing the GLB')
p.add_argument('--spec', help='candidate id for the coverage ranges; default is the first GLB name')
p.add_argument('--metrics', help='metrics JSON to receive the coverage block; default <glb folder>/<id>_metrics.json')
p.add_argument('--project', default=str(Path(__file__).resolve().parent.parent.parent))
args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
label = args.label or Path(args.glb[0]).stem
sys.path.insert(0, str(Path(args.project, 'tools/blender')))
import tokens as token_module  # noqa: E402
TOKENS = token_module.load(args.project)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cursor = 0.0
lo = Vector((1e9, 1e9, 1e9))
hi = Vector((-1e9, -1e9, -1e9))
ports = []
for path in args.glb:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [ob for ob in bpy.data.objects if ob not in before]
    roots = [ob for ob in added if ob.parent is None]
    for ob in added:
        if ob.type == 'MESH' and (ob.name.endswith('_medium') or ob.name.endswith('_far') or '_medium.' in ob.name or '_far.' in ob.name):
            ob.hide_render = True
            ob.hide_viewport = True
    if args.pose_json:
        poses=json.loads(Path(args.pose_json).read_text())
        basis=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        for ob in added:
            pose=poses.get(ob.name)
            if pose is None:continue
            ob.matrix_local=basis @ Matrix(pose['matrix']) @ basis.inverted()
            if not pose['visible']:
                for child in [ob]+list(ob.children_recursive):child.hide_render=True
    bpy.context.view_layer.update()
    meshes = [ob for ob in added if ob.type == 'MESH' and not ob.hide_render]
    mlo = Vector((1e9, 1e9, 1e9))
    mhi = Vector((-1e9, -1e9, -1e9))
    for ob in meshes:
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            mlo = Vector(map(min, mlo, w))
            mhi = Vector(map(max, mhi, w))
    shift = cursor - mlo.x if len(args.glb) > 1 else 0.0
    for ob in roots:
        ob.location.x += shift
    bpy.context.view_layer.update()
    cursor = mhi.x + shift + 2.0
    lo = Vector(map(min, lo, mlo + Vector((shift, 0, 0))))
    hi = Vector(map(max, hi, mhi + Vector((shift, 0, 0))))
    ports += [ob for ob in added if ob.type == 'EMPTY' and ob.name.startswith('Port_')]

# Port bands carry their class colour in the vertex colours, as the game shows them.
for m in bpy.data.materials:
    if m.use_nodes and TOKENS.token_for_name(m.name) == 'Port_Band':
        colour = m.node_tree.nodes.new('ShaderNodeVertexColor')
        m.node_tree.links.new(colour.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])

if args.industry and not args.coverage:
    # Review-only industry tint, matching style_tokens.gd linear shell-mean ratio.
    # Applied identically to old/new imported GLBs; does not modify their source artifacts.
    paint_rgb = token_module.hex_to_linear(TOKENS.industries[args.industry]['paint_color'])
    shell_mean = TOKENS.material('Shared_BlueShell').get('shell_mean_linear', .5)
    for mat in bpy.data.materials:
        token = TOKENS.token_for_name(mat.name)
        if not token or not TOKENS.material(token).get('paintable') or not mat.use_nodes:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            continue
        base = bsdf.inputs['Base Color']
        mix = mat.node_tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = (*[c / shell_mean for c in paint_rgb], 1)
        if base.is_linked:
            mat.node_tree.links.new(base.links[0].from_socket, mix.inputs[1])
        else:
            mix.inputs[1].default_value = base.default_value
        mat.node_tree.links.new(mix.outputs[0], base)

center = Vector(tuple(map(float,args.target.split(',')))) if args.target else (lo + hi) / 2
size = hi - lo
radius = max(size.length / 2, 1.0)


def material(name, rgb, rough=1.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*rgb, 1)
        bsdf.inputs['Emission Strength'].default_value = emission
    return m


bpy.ops.mesh.primitive_plane_add(size=1, location=(center.x, center.y, -0.002))
ground = bpy.context.object
ground.name = 'Review_Ground'
ground.scale = (max(size.x + 40, args.ground_size or 0), max(size.y + 40, args.ground_size or 0), 1)
ground.data.materials.append(material('Review_Ground', (0.19, 0.25, 0.21)))
if args.water is not None:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center.x - size.x / 2 - 6, center.y, args.water))
    water = bpy.context.object
    water.name = 'Review_Water'
    water.scale = (12, size.y + 40, 1)
    water.data.materials.append(material('Review_Water', (0.15, 0.28, 0.31), 0.3))
if args.show_ports:
    marker_material = material('Review_Port', (0.95, 0.75, 0.1), 0.5, 2.0)
    for empty in ports:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=empty.matrix_world.translation)
        bpy.context.object.data.materials.append(marker_material)
        bpy.context.object.name = 'Review_Port'

sun = bpy.data.objects.new('Review_Sun', bpy.data.lights.new('Review_Sun', 'SUN'))
sun.data.energy = 3.0
sun.data.angle = math.radians(5)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new('Review_World')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.36, 0.40, 0.39, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
scene.render.engine = 'BLENDER_EEVEE'
scene.view_settings.view_transform = 'Standard'
if args.finish_environment and not args.coverage:
    from reflection_environment import apply as apply_reflection_environment
    apply_reflection_environment(scene.world)
width, height = map(int, args.res.split('x'))
scene.render.resolution_x = width
scene.render.resolution_y = height
camera = bpy.data.objects.new('Review_Camera', bpy.data.cameras.new('Review_Camera'))
scene.collection.objects.link(camera)
scene.camera = camera
aspect = width / height

# Blender directions for the Godot compass: north is +Y, south -Y, east +X, west -X.
THREE_QUARTER = {'sw': (-1, -1), 'se': (1, -1), 'ne': (1, 1), 'nw': (-1, 1)}
ORTHO = {'south': Vector((0, -1, 0)), 'north': Vector((0, 1, 0)), 'east': Vector((1, 0, 0)), 'west': Vector((-1, 0, 0)), 'top': Vector((0, 0, 1))}
for view in [v for v in args.views.split(',') if v and v != 'none']:
    if view == 'iso':
        if not args.ortho_scale or args.ortho_scale <= 0: raise SystemExit('iso requires positive --ortho-scale')
        dx,dy = THREE_QUARTER[args.iso_direction]
        direction = Vector((dx,dy,1)).normalized()
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = args.ortho_scale
        camera.location = center + direction * (radius * 4 + args.ortho_scale * 2 + 10)
    elif view in THREE_QUARTER:
        dx, dy = THREE_QUARTER[view]
        direction = Vector((dx, dy, 1.05)).normalized()
        camera.data.type = 'PERSP'
        camera.data.lens = 40
        distance = radius * 2.35 / min(1.0, aspect * 0.75) + 2
        camera.location = center + direction * distance
    elif view in ORTHO:
        direction = ORTHO[view]
        camera.data.type = 'ORTHO'
        if view == 'top':
            extent = max(size.x, size.y * aspect)
        elif view in ('south', 'north'):
            extent = max(size.x, size.z * aspect)
        else:
            extent = max(size.y, size.z * aspect)
        camera.data.ortho_scale = extent * 1.15 + 1
        camera.location = center + direction * (radius * 4 + 10)
    else:
        raise SystemExit('Unknown view: ' + view)
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    if view == 'top':
        camera.rotation_euler = (0, 0, 0)
    camera.data.clip_end = distance * 4 if view in THREE_QUARTER else radius * 12 + (args.ortho_scale or 0) * 4 + 40
    scene.render.filepath = str(out / f'{label}-{view}.png')
    bpy.ops.render.render(write_still=True)
    print('REVIEW_RENDER', scene.render.filepath)


# -------------------------------------------------------------------- colour coverage (ID pass)
def find_spec(candidate_id):
    for path in sorted(Path(args.project, 'tools/candidates').glob('*.json')):
        family = json.loads(path.read_text())
        for entry in family['candidates']:
            if entry['id'] == candidate_id:
                return family, entry
    return None, None


MISCOLOURED = []


def glb_colours(path):
    """{material name: linear base colour} for the untextured materials of a GLB, straight from its JSON chunk."""
    import struct
    data = Path(path).read_bytes()
    size = struct.unpack_from('<I', data, 12)[0]
    document = json.loads(data[20:20 + size])
    colours = {}
    for material in document.get('materials', []):
        pbr = material.get('pbrMetallicRoughness', {})
        if 'baseColorTexture' not in pbr:
            colours[material.get('name', '')] = list(pbr.get('baseColorFactor', [1, 1, 1, 1])[:3])
    return colours


GLB_COLOURS = glb_colours(args.glb[0])


def coverage_class(material_name):
    token = TOKENS.token_for_name(material_name)
    if token is None:
        return 'unknown'
    entry = TOKENS.material(token)
    # The name is only a claim: an untextured material has to carry its token's colour in the GLB itself
    # (read from the file: the importer's node graph is not a reliable place to look).
    found = GLB_COLOURS.get(material_name)
    if found is not None and token != 'Port_Band':
        if any(abs(a - b) > 0.01 for a, b in zip(found, entry['albedo'])):
            if material_name not in MISCOLOURED:
                MISCOLOURED.append(material_name)
                print('COVERAGE_PROBLEM', Path(args.glb[0]).stem, '%s is named after %s but its colour is %s, not %s' % (material_name, token, [round(v, 3) for v in found], entry['albedo']))
            return 'unknown'
    return 'accent.' + entry['accent'] if entry.get('accent') else entry.get('coverage', 'unknown')


def coverage():
    import numpy
    first = Path(args.glb[0])
    candidate = args.spec or first.stem
    family, spec = find_spec(candidate)
    # Display-space ID colours on an exact 8-bit grid survive the PNG round trip. Four levels give 63 usable
    # colours; three gave 26, which the token library filled exactly, so one more class used to crash here.
    levels = (0, 85, 170, 255)
    grid = [(r, g, b) for r in levels for g in levels for b in levels][1:]
    classes = {}
    flat = {}
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.name.startswith('Review_'):
            continue
        for slot in ob.material_slots:
            if slot.material is None:
                continue
            name = coverage_class(slot.material.name)
            if name not in classes:
                if len(classes) >= len(grid):
                    raise SystemExit('COVERAGE_PROBLEM more colour classes than the ID grid holds (%d); widen the grid.' % len(grid))
                classes[name] = grid[len(classes)]
            if name not in flat:
                m = bpy.data.materials.new('Coverage_' + name)
                m.use_nodes = True
                m.node_tree.nodes.clear()
                emission = m.node_tree.nodes.new('ShaderNodeEmission')
                emission.inputs['Color'].default_value = (*[token_module.srgb_to_linear(c / 255) for c in classes[name]], 1)
                output = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
                m.node_tree.links.new(emission.outputs[0], output.inputs['Surface'])
                flat[name] = m
            slot.material = flat[name]
    for ob in bpy.data.objects:
        if ob.name.startswith('Review_') and ob is not camera:
            ob.hide_render = True   # ground, water, port spheres, sun
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    scene.render.film_transparent = True
    scene.render.filter_size = 0.01
    scene.render.dither_intensity = 0
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.view_settings.look = 'None'
    if hasattr(scene.eevee, 'taa_render_samples'):
        scene.eevee.taa_render_samples = 1
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    camera.data.type = 'PERSP'
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.angle_y = math.radians(42)   # scripts/camera_controller.gd
    footprint = spec['footprint'] if spec else [math.ceil(size.x / 2), math.ceil(size.y / 2)]
    reach = max(footprint) * 2.0
    # tests/asset_preview_capture.gd views(): yaw, tilt, distance around a target 1 m above the centre.
    views = {'sw': (-.65, .50, reach * 1.1 + 3.5), 'ne': (-.65 + math.pi, .50, reach * 1.1 + 3.5), 'strategy': (-.65, .60, reach * 2.2 + 12.0)}
    target = Vector((0.0, 0.0, 1.0)) if len(args.glb) == 1 else Vector((center.x, center.y, 1.0))
    # Match asset_preview_capture.gd aim(): tall assets are framed by actual
    # geometry. Otherwise the ID pass clips their crowns and measures a
    # different subject from the Godot acceptance capture.
    if size.z > 6.0:
        target = (lo + hi) / 2
        minimum_distance = size.length * .5 / math.sin(math.radians(21.0)) * 1.08
        views = {name: (yaw, tilt, max(distance, minimum_distance))
                 for name, (yaw, tilt, distance) in views.items()}
    result = {'classes': {name: '%02x%02x%02x' % rgb for name, rgb in classes.items()}, 'views': {}}
    lookup = {rgb: name for name, rgb in classes.items()}
    for view, (yaw, tilt, distance) in views.items():
        godot = Vector((math.sin(yaw) * math.cos(tilt), math.sin(tilt), math.cos(yaw) * math.cos(tilt))) * distance
        camera.location = target + Vector((godot.x, -godot.z, godot.y))
        camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.clip_end = distance * 4
        path = out / f'{label}-coverage-{view}.png'
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(str(path))
        image.colorspace_settings.name = 'Non-Color'
        pixels = numpy.array(image.pixels[:], dtype=numpy.float32).reshape(-1, 4)
        solid = pixels[pixels[:, 3] > .5]
        codes = numpy.rint(solid[:, :3] * 255).astype(numpy.int32)
        keys, counts = numpy.unique(codes, axis=0, return_counts=True)
        shares = {}
        other = 0
        for key, count in zip(keys, counts):
            name = lookup.get(tuple(int(v) for v in key))
            if name is None:
                other += int(count)
            else:
                shares[name] = shares.get(name, 0) + int(count)
        total = max(1, len(solid) - other)
        result['views'][view] = {'pixels': int(len(solid)), 'unclassified': other, 'shares': {name: round(count / total, 4) for name, count in sorted(shares.items())}}
        bpy.data.images.remove(image)
        print('COVERAGE_RENDER', path)

    def mean(name_test, names=('sw', 'ne')):
        return round(sum(sum(v for k, v in result['views'][n]['shares'].items() if name_test(k)) for n in names) / len(names), 4)

    rules = TOKENS.coverage
    near_shares = {}
    for n in ('sw', 'ne'):
        for k, v in result['views'][n]['shares'].items():
            near_shares[k] = near_shares.get(k, 0) + v / 2
    # An accent that dominates the model (the copper retort) is its base material, not an accent.
    dominant = {k for k, v in near_shares.items() if k.startswith('accent.') and v > rules['accent_dominant_share']}
    # A declared red pressure vessel is judged by its own cap, not as an accent.
    vessel_red = {'accent.signal_red'} if spec and spec.get('pressure_vessel') else set()
    is_accent = lambda k: k.startswith('accent.') and k not in dominant and k not in vessel_red
    summary = {'paint': mean(lambda k: k == 'paint'), 'accent': mean(is_accent), 'signal_red': mean(lambda k: k == 'accent.signal_red'),
               'port_band': mean(lambda k: k == 'port_band'), 'emissive': mean(lambda k: k == 'emissive'), 'unknown': mean(lambda k: k == 'unknown'),
               'strategy_paint': mean(lambda k: k == 'paint', ('strategy',)), 'strategy_accent': mean(is_accent, ('strategy',)),
               'dominant_accents': sorted(dominant)}
    result['summary'] = summary
    problems = []
    if spec is None:
        problems.append('No candidate spec for %s, so no ranges were checked' % candidate)
    else:
        level = TOKENS.tech_levels[str(spec['tech_level'])]
        # coverage_overrides in the spec replace a range or a cap for one candidate, with a reason (an owner-approved exception).
        overrides = spec.get('coverage_overrides', {})
        summary['overrides'] = {k: v for k, v in overrides.items() if k != 'reason'}
        for key, low_high in (('paint', overrides.get('paint_share', level['paint_share'])), ('accent', overrides.get('accent_share', level['accent_share']))):
            if not low_high[0] - 1e-9 <= summary[key] <= low_high[1] + 1e-9:
                problems.append('%s share %.1f %% is outside %.0f-%.0f %% for TL%s' % (key, summary[key] * 100, low_high[0] * 100, low_high[1] * 100, spec['tech_level']))
        red_cap = overrides.get('signal_red_max', rules['signal_red_max_pressure_vessel'] if spec.get('pressure_vessel') else rules['signal_red_max'])
        if summary['signal_red'] > red_cap:
            problems.append('signal red covers %.1f %%, above the %.0f %% cap' % (summary['signal_red'] * 100, red_cap * 100))
        visible_ports = [port for port in token_module.asset_contract.ports(spec,TOKENS.data) if TOKENS.ports[port['transport_class']]['fitting'] != 'none_inboard_box']
        # Expected band share from the fittings themselves; a model fails when less than half of it shows.
        metrics_file = Path(args.metrics) if args.metrics else first.with_name(candidate + '_metrics.json')
        fitted = json.loads(metrics_file.read_text()).get('port_fittings', {}) if metrics_file.is_file() else {}
        area = sum(TOKENS.band_area(port, fitted.get(port['id'], {}).get('own_body_width')) for port in visible_ports)
        expected = rules['port_band_view_factor'] * area / (spec['footprint'][0] * spec['footprint'][1] * 4.0)
        band_min = expected * rules['port_band_visible_fraction']
        summary['port_band_expected'] = round(expected, 4)
        summary['port_band_min'] = round(band_min, 4)
        if visible_ports and summary['port_band'] < band_min:
            problems.append('port bands cover %.2f %%: less than half of the %.2f %% their fittings should present, so some are hidden' % (summary['port_band'] * 100, expected * 100))
        if summary['unknown'] > 0:
            problems.append('%.1f %% of the model uses materials that are not in style_tokens.json' % (summary['unknown'] * 100))
    problems += ['%s carries a colour that is not its token colour' % name for name in MISCOLOURED]
    result['problems'] = problems
    (out / f'{label}-coverage.json').write_text(json.dumps(result, indent=2) + '\n')
    metrics_path = Path(args.metrics) if args.metrics else first.with_name(candidate + '_metrics.json')
    if metrics_path.is_file():
        metrics = json.loads(metrics_path.read_text())
        metrics['coverage'] = result
        metrics_path.write_text(json.dumps(metrics, indent=2))
    for problem in problems:
        print('COVERAGE_PROBLEM', candidate, problem)
    print('COVERAGE', candidate, json.dumps(summary))
    strict = family is not None and family.get('style_enforcement', 'strict') == 'strict'
    if strict and problems:
        raise SystemExit(1)


if args.coverage:
    coverage()
