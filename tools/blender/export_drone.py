"""Export a drone or motorised cart review scene with its procedural finishes baked to a shared atlas.

blender -b -P tools/blender/export_drone.py -- <drone_variant.blend> <output.glb>
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

source, destination = [Path(s).resolve() for s in sys.argv[sys.argv.index('--') + 1:]]
bpy.ops.wm.open_mainfile(filepath=str(source))
scene = bpy.context.scene
variant = source.stem.removeprefix('drone_')
is_cart = source.stem == 'motorised_cart_g1'
collection_name = 'Motorised cart | vehicle' if is_cart else 'Utility drone | ' + variant
originals = list(bpy.data.collections[collection_name].objects)
runtime = bpy.data.collections.new('Game geometry')
scene.collection.children.link(runtime)
graph = bpy.context.evaluated_depsgraph_get()

def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

def simplify(ob, target):
    ob.data.calc_loop_triangles()
    count = len(ob.data.loop_triangles)
    if count <= target:
        return
    select([ob])
    mod = ob.modifiers.new('Distance detail', 'DECIMATE')
    mod.ratio = target / count
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.validate()

pivots = {'Body': Matrix.Identity(4)}
group_names = {}
for ob in originals:
    if is_cart and ob.name in {'Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR'}:
        name = ob.name
    elif variant == 'regular' and ob.name.endswith(' rotor pivot'):
        name = 'Rotor_' + ob.name.removesuffix(' rotor pivot').title().replace(' ', '_')
    elif ob.name.startswith('Front left boom | hanging'):
        name = 'HangingArm'
    elif ob.name.startswith('Detached front right motor'):
        name = 'DetachedMotor'
    elif ob.name == 'Single hanging motor cable':
        name = 'Tether'
    else:
        continue
    group_names[ob] = name
    pivots[name] = ob.matrix_world.copy()
pieces = {name: [] for name in pivots}
for ob in originals:
    if ob.type not in {'MESH', 'CURVE'} or ob.hide_render:
        continue
    ancestor = ob
    while ancestor and ancestor not in group_names:
        ancestor = ancestor.parent
    group = group_names.get(ancestor, 'Body')
    geometry = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph)
    geometry.transform(pivots[group].inverted() @ ob.matrix_world)
    part = bpy.data.objects.new('Export piece', geometry)
    runtime.objects.link(part)
    pieces[group].append(part)

near = {}
for group, members in pieces.items():
    select(members)
    if len(members) > 1:
        bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = group + '_near'
    simplify(ob, 42000 if group == 'Body' else 4000)
    ob.matrix_world = pivots[group]
    near[group] = ob
    for layer in list(ob.data.uv_layers):
        ob.data.uv_layers.remove(layer)
    ob.data.uv_layers.new(name='Atlas')

select(list(near.values()))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(65), island_margin=.0015)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in originals + list(bpy.data.collections['Review studio'].objects):
    ob.hide_render = True
scene.render.engine = 'CYCLES'
scene.cycles.samples = 1
scene.render.bake.margin = 3
scene.render.bake.use_clear = True
source_materials = {m for ob in near.values() for m in ob.data.materials if m}

def bake(label, packed):
    image = bpy.data.images.new(source.stem + '_' + label, 2048, 2048, alpha=False)
    if packed:
        image.colorspace_settings.name = 'Non-Color'
    for mat in source_materials:
        tree = mat.node_tree
        shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        out = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        target = tree.nodes.new('ShaderNodeTexImage')
        target.image = image
        tree.nodes.active = target
        emit = tree.nodes.new('ShaderNodeEmission')
        if packed:
            channels = tree.nodes.new('ShaderNodeCombineColor')
            channels.inputs[0].default_value = 1
            for i, attr in enumerate(['Roughness', 'Metallic'], 1):
                sock = shader.inputs[attr]
                if sock.is_linked:
                    tree.links.new(sock.links[0].from_socket, channels.inputs[i])
                else:
                    channels.inputs[i].default_value = sock.default_value
            tree.links.new(channels.outputs[0], emit.inputs[0])
        else:
            base = shader.inputs['Base Color']
            if base.is_linked:
                tree.links.new(base.links[0].from_socket, emit.inputs[0])
            else:
                emit.inputs[0].default_value = base.default_value
        tree.links.new(emit.outputs[0], out.inputs['Surface'])
    bpy.ops.object.bake(type='EMIT', target='IMAGE_TEXTURES', use_selected_to_active=False)
    image.pack()
    return image

albedo = bake('Albedo', False)
orm = bake('ORM', True)
mat = bpy.data.materials.new(source.stem + ' finish' if is_cart else 'Drone ' + variant + ' finish')
mat.use_nodes = True
tree = mat.node_tree
bs = tree.nodes.get('Principled BSDF')
base_node = tree.nodes.new('ShaderNodeTexImage')
base_node.image = albedo
tree.links.new(base_node.outputs['Color'], bs.inputs['Base Color'])
orm_node = tree.nodes.new('ShaderNodeTexImage')
orm_node.image = orm
channels = tree.nodes.new('ShaderNodeSeparateColor')
tree.links.new(orm_node.outputs['Color'], channels.inputs[0])
tree.links.new(channels.outputs[1], bs.inputs['Roughness'])
tree.links.new(channels.outputs[2], bs.inputs['Metallic'])
root = bpy.data.objects.new('MotorisedCart' if is_cart else 'Drone_' + variant.title(), None)
runtime.objects.link(root)
objects = [root]
if is_cart:
    for name in ('Driver_Seat', 'Cargo_Trunk'):
        marker = bpy.data.objects[name].copy()
        runtime.objects.link(marker)
        original = bpy.data.objects[name]
        original.name = name + ' source'
        marker.name = name
        marker.parent = root
        marker.matrix_world = original.matrix_world.copy()
        objects.append(marker)
    # The source empties otherwise reserve the exported wheel names.
    for pivot in group_names:
        pivot.name += ' source'
for group, ob in near.items():
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    parent = bpy.data.objects.new(group, None)
    runtime.objects.link(parent)
    parent.parent = root
    parent.matrix_local = pivots[group]
    ob.parent = parent
    ob.matrix_local = Matrix.Identity(4)
    objects.extend([ob, parent])
    for tier, budget in [('medium', 8000), ('far', 1500)]:
        lod = ob.copy()
        lod.data = ob.data.copy()
        lod.name = group + '_' + tier
        runtime.objects.link(lod)
        simplify(lod, budget if group == 'Body' else max(100, budget // 10))
        objects.append(lod)
select(objects)
bpy.ops.export_scene.gltf(filepath=str(destination), use_selection=True, export_format='GLB',
                          export_cameras=False, export_lights=False, export_animations=False)
