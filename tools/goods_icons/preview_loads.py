"""Preview: exported props loaded on the game's pickup, at each step of the payload (loads.FILL_STEPS), and one alone.

    blender -b --factory-startup --python tools/goods_icons/preview_loads.py -- <prop glb dir> <pickup_regular.glb> <out dir> <good>[=bottle|can|drum|cube|tall] ...

A proportion check rendered outside the game with plain lighting, not an in-game capture. The
pickup is assets/vehicles/pickups/pickup_regular.glb from the machine-tool-g4-direct worktree, at
its own size. The bay and the layouts are in loads.py. Several goods share a load if joined with
'+', for example acid+formaldehyde=can. A cube or a bay load (scrap, slag) shows each step by the
prop's look for it, so give one good for those.
"""
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loads
args = sys.argv[sys.argv.index('--') + 1:]; glb_dir = Path(args[0]); pickup_glb = args[1]; out = Path(args[2]); out.mkdir(parents=True, exist_ok=True)
jobs = [(a.split('=') + ['bottle'])[:2] for a in args[3:]]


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


def load_prop(good, tag):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(glb_dir / ('%s_%s.glb' % (good, tag))))
    ob = next(o for o in set(bpy.data.objects) - before if o.type == 'MESH'); me = ob.data
    m = vertex_colour_material('prop_%s_%s' % (good, tag), me, 0.45); m.use_backface_culling = True; me.materials.clear(); me.materials.append(m)
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def place(meshes, positions, layer_height):
    for k, (x, y, layer) in enumerate(positions):
        ob = bpy.data.objects.new('prop', meshes[k * len(meshes) // len(positions)]); bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, loads.BAY['floor'] + layer * layer_height); ob.rotation_euler = (0, 0, math.pi)     # all the same way: mark toward the tailgate


def camera(loc, target, lens=50):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


REAR, SIDE = ((-3.6, 6.4, 4.3), (0.0, 0.75, 0.95), 52), ((-11.5, 0.2, 2.1), (0.0, 0.2, 1.15), 62)
report = {}
for goods, shape in jobs:
    names = goods.split('+'); layout = loads.LAYOUTS[shape]; full = layout['positions'](); assert not loads.problems(shape), loads.problems(shape)
    sets = {}
    for step in loads.FILL_STEPS:                       # (positions, which look of the prop)
        look = (loads.cube_suffix(loads.cube_look(step * loads.CUBE_LITRES)) if shape == 'cube' else loads.bay_suffix(step) if shape == 'bay' else '')
        sets['full' if step == 1.0 else 'fill%d' % round(step * 100)] = (full[:loads.step_count(shape, step)], look)
    if not layout.get('one_prop'):
        sets['single'] = ([(0.0, 1.60, 0) if shape in ('can', 'tall') else full[min(1, len(full) - 1)]], '')       # one canister by the cab would be hidden by the side
    report[goods] = {k: len(v) for k, (v, _) in sets.items()}
    for name, (positions, look) in sets.items():
        sc = scene_base(); pickup(); place([load_prop(g + look, 'lod0') for g in (names if name != 'single' else names[:1])], positions, layout['layer_height'])
        for view, (loc, target, lens) in (('', REAR), ('_side', SIDE)):
            if view and name != 'full':
                continue
            camera(loc, target, lens)
            sc.render.filepath = str(out / ('%s_%s%s.png' % (names[0], name, view))); bpy.ops.render.render(write_still=True)
(out / 'loads.json').write_text(json.dumps(report)); print('LOADS', json.dumps(report))
