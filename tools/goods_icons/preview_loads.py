"""Preview: the exported coal gas prop on the game's pickup. Full, quarter and single loads.

    blender -b --factory-startup --python tools/goods_icons/preview_loads.py -- <prop glb dir> <pickup_regular.glb> <out dir>

A proportion check rendered outside the game with plain lighting, not an in-game capture.

The pickup is assets/vehicles/pickups/pickup_regular.glb from the machine-tool-g4-direct
worktree, at its own size. Its bay was measured by casting rays down onto the model: 1.60 m wide
and 2.05 m long inside, floor 0.83 m up, sides 0.49 m high, with a low wheel arch each side.
The canister is sized to tile that bay; every one touches its neighbours and faces the same way.
"""
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]; glb_dir = Path(args[0]); pickup_glb = args[1]; out = Path(args[2]); out.mkdir(parents=True, exist_ok=True)
# The bay, in the pickup's own coordinates (front of the truck is -Y).
BAY_X, BAY_Y, FLOOR = (-0.80, 0.80), (0.36, 2.44), 0.832
ARCH_Y, ARCH_X = (1.04, 1.82), 0.55               # the wheel arches run between these Y and reach in to |x| = 0.55
DIAMETER = 0.53                                    # across the rings: three touching across the bay, two between the arches


def scene_base():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1100, 760
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.62, 0.70, 0.80, 1); bg.inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.2; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(50), 0, math.radians(215))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); g = bpy.data.materials.new('ground'); g.use_nodes = True
    b = next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (0.20, 0.17, 0.12, 1); b.inputs['Roughness'].default_value = 0.95
    bpy.context.object.data.materials.append(g)
    return sc


def vertex_colour_material(name, me, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough
    if me.color_attributes:
        vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = me.color_attributes[0].name
        m.node_tree.links.new(vc.outputs['Color'], b.inputs['Base Color'])
    return m


def pickup():
    """The pickup's nearest level of detail, shaded from its baked vertex colours."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=pickup_glb)
    for ob in set(bpy.data.objects) - before:
        if ob.type == 'MESH' and not ob.name.endswith('_near'):
            bpy.data.objects.remove(ob, do_unlink=True)
        elif ob.type == 'MESH':
            glass = any('glass' in (m.name if m else '') for m in ob.data.materials)
            m = vertex_colour_material('pickup_' + ob.name, ob.data, 0.15 if glass else 0.5)
            ob.data.materials.clear(); ob.data.materials.append(m)


def load_prop(tag):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(glb_dir / ('coal_gas_%s.glb' % tag)))
    ob = next(o for o in set(bpy.data.objects) - before if o.type == 'MESH'); me = ob.data
    m = vertex_colour_material('prop_' + tag, me, 0.45); me.materials.clear(); me.materials.append(m)
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def place(me, positions):
    for x, y in positions:
        ob = bpy.data.objects.new('bottle', me); bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, FLOOR); ob.rotation_euler = (0, 0, math.pi)                 # all the same way: mark toward the tailgate


def camera(loc, target, lens=50):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


# Rows from the cab back, every canister touching its neighbours: three across on the clear
# floor, two between the wheel arches, the rows nested into each other where the count changes.
d = DIAMETER; nest = d * math.sqrt(3) / 2
ys = [BAY_Y[0] + d / 2]; ys.append(ys[-1] + nest); ys.append(ys[-1] + d); ys.append(ys[-1] + nest)
across = [3, 2, 2, 3]
assert ys[-1] + d / 2 <= BAY_Y[1] and 3 * d <= BAY_X[1] - BAY_X[0] + 1e-6 and 2 * d <= 2 * ARCH_X + 1e-6
grid = [[((i - (n - 1) / 2) * d, y) for i in range(n)] for n, y in zip(across, ys)]
one = [(x, y) for row in grid for x, y in row]                # one layer only (owner, 2026-11-30)
loads = {'full': one, 'quarter': one[:3], 'single': [one[1]]}
report = {'bay_inside_m': [round(BAY_Y[1] - BAY_Y[0], 2), round(BAY_X[1] - BAY_X[0], 2)], 'rows': across, 'counts': {k: len(v) for k, v in loads.items()},
          'spare_at_tailgate_m': round(BAY_Y[1] - ys[-1] - d / 2, 2)}
REAR, SIDE = ((-3.6, 6.4, 4.3), (0.0, 0.75, 0.95), 52), ((-11.5, 0.2, 2.1), (0.0, 0.2, 1.15), 62)
for name, positions in loads.items():
    sc = scene_base(); pickup(); place(load_prop('lod0'), positions)
    for view, (loc, target, lens) in (('', REAR), ('_side', SIDE)):
        if view and name != 'full':
            continue
        camera(loc, target, lens)
        sc.render.filepath = str(out / ('load_%s%s.png' % (name, view))); bpy.ops.render.render(write_still=True)
sc = scene_base(); sc.render.resolution_x, sc.render.resolution_y = 1100, 420
for k, tag in enumerate(('lod0', 'lod1', 'lod2')):
    ob = bpy.data.objects.new(tag, load_prop(tag)); sc.collection.objects.link(ob); ob.location = ((k - 1) * 0.85, 0, 0); ob.rotation_euler = (0, 0, math.radians(-25))
camera((0.0, -5.4, 1.5), (0.0, 0.0, 0.32), lens=85)
sc.render.filepath = str(out / 'lods.png'); bpy.ops.render.render(write_still=True)
(out / 'loads.json').write_text(json.dumps(report)); print('LOADS', json.dumps(report))
