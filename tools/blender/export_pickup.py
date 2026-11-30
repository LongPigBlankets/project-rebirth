"""Export the four approved pickup review scenes as metre-scale runtime assets.

blender -b -P tools/blender/export_pickup.py -- <source.blend> <output.glb>
"""
import sys
from pathlib import Path
import bpy
from mathutils import Matrix

source, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.open_mainfile(filepath=str(source))
variant = source.stem.removeprefix('pickup_')
scene = bpy.context.scene
parts = bpy.data.collections['Pickup | ' + variant]
wheels = {o.name: o for o in parts.objects if o.name.endswith('wheel pivot')}
centre_y = sum(o.matrix_world.translation.y for o in wheels.values()) / 4
groups = {'Body': (Matrix.Identity(4), [])}
wheel_group = {}
for name, ob in wheels.items():
    key = 'Wheel_' + ('F' if name.startswith('Front') else 'R') + ('R' if 'right' in name else 'L')
    wheel_group[name] = key
    # Keep wheel centres and axes, baking any scale into the mesh.
    pos, rot, _ = ob.matrix_world.decompose()
    groups[key] = (Matrix.LocRotScale(pos, rot, None), [])

runtime = bpy.data.collections.new('Runtime')
scene.collection.children.link(runtime)
graph = bpy.context.evaluated_depsgraph_get()
originals = list(parts.objects)
for ob in originals:
    if ob.type not in {'MESH', 'CURVE'} or ob.hide_render:
        continue
    group = 'Body'
    parent = ob.parent
    while parent:
        if parent.name in wheel_group:
            group = wheel_group[parent.name]
            break
        parent = parent.parent
    pivot, pieces = groups[group]
    evaluated = ob.evaluated_get(graph)
    mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
    mesh.transform(pivot.inverted() @ ob.matrix_world)
    piece = bpy.data.objects.new('Export piece', mesh)
    runtime.objects.link(piece)
    pieces.append(piece)

def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

def triangle_count(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)

def simplify(ob, budget):
    count = triangle_count(ob)
    if count > budget:
        select([ob])
        modifier = ob.modifiers.new('Distance simplification', 'DECIMATE')
        modifier.ratio = budget / count
        modifier.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=modifier.name)

near_meshes = []
for group, (pivot, pieces) in groups.items():
    select(pieces)
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = group + '_near'
    simplify(ob, 75000 if group == 'Body' else 6500)
    ob.matrix_world = pivot
    col = ob.data.color_attributes.new(name='COLOR_0', type='BYTE_COLOR', domain='CORNER')
    ob.data.color_attributes.active_color = col
    near_meshes.append(ob)

# Bake source albedo to vertex colours before replacing Blender-only shader
# graphs with glTF materials. This retains rust, soot, dust and exposed metal.
original_mats = {slot.material for ob in near_meshes for slot in ob.material_slots if slot.material}
finish = {}
for mat in original_mats:
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    trans = bs.inputs['Transmission Weight'].default_value
    glass = trans > .4 or any(n.type == 'BSDF_TRANSPARENT' for n in mat.node_tree.nodes)
    finish[mat] = (round(bs.inputs['Metallic'].default_value*4)/4,
                   round(bs.inputs['Roughness'].default_value*4)/4, glass)
    output_node = next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    emission = mat.node_tree.nodes.new('ShaderNodeEmission')
    base = bs.inputs['Base Color']
    if base.is_linked:
        mat.node_tree.links.new(base.links[0].from_socket, emission.inputs['Color'])
    else:
        emission.inputs['Color'].default_value = base.default_value
    mat.node_tree.links.new(emission.outputs[0], output_node.inputs['Surface'])

for ob in originals:
    ob.hide_render = True
for ob in bpy.data.collections['Review studio'].objects:
    ob.hide_render = True
scene.render.engine = 'CYCLES'
scene.cycles.samples = 1
scene.render.bake.target = 'VERTEX_COLORS'
select(near_meshes)
bpy.ops.object.bake(type='EMIT', target='VERTEX_COLORS', use_selected_to_active=False)

finish[None] = (0.0, 0.75, False)
materials = {}
for key in sorted(set(finish.values())):
    metal, rough, glass = key
    material = bpy.data.materials.new(f'Pickup finish {metal:.2f} {rough:.2f}' + (' glass' if glass else ''))
    material.use_nodes = True
    bs = material.node_tree.nodes.get('Principled BSDF')
    colour = material.node_tree.nodes.new('ShaderNodeVertexColor')
    colour.layer_name = 'COLOR_0'
    material.node_tree.links.new(colour.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = max(.12, rough)
    if glass:
        material.surface_render_method = 'BLENDED'
        bs.inputs['Alpha'].default_value = .25
    materials[key] = material

root = bpy.data.objects.new('Pickup_' + variant.title(), None)
runtime.objects.link(root)
export_objects = [root]
for near in near_meshes:
    group = near.name.removesuffix('_near')
    pivot = groups[group][0]
    indices = []
    used = []
    for slot in near.material_slots:
        material = materials[finish[slot.material]]
        if material not in used:
            used.append(material)
        indices.append(used.index(material))
    remap = [indices[p.material_index] for p in near.data.polygons]
    near.data.materials.clear()
    for mat in used:
        near.data.materials.append(mat)
    near.data.polygons.foreach_set('material_index', remap)
    parent = bpy.data.objects.new(group, None)
    runtime.objects.link(parent)
    parent.parent = root
    parent.matrix_local = Matrix.Translation((0,-centre_y,0)) @ pivot
    near.parent = parent
    near.matrix_local = Matrix.Identity(4)
    export_objects.extend([parent, near])
    for suffix, body_budget, wheel_budget in [('medium',14500,1100),('far',3400,240)]:
        ob = near.copy()
        ob.data = near.data.copy()
        ob.name = group + '_' + suffix
        runtime.objects.link(ob)
        simplify(ob, body_budget if group=='Body' else wheel_budget)
        ob.data.validate()
        export_objects.append(ob)
    print('RUNTIME',variant,group,[(o.name,triangle_count(o)) for o in parent.children],flush=True)
# Export one surface per mesh. This preserves the baked colours on every
# material with Blender versions that whiten secondary glTF primitives.
for mesh_object in tuple(export_objects):
    if mesh_object.type != 'MESH':
        continue
    group, tier = mesh_object.name.rsplit('_', 1)
    select([mesh_object])
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.separate(type='MATERIAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    for index, part in enumerate(list(bpy.context.selected_objects)):
        part.name = f'{group}_surface{index:02d}_{tier}'
        if part != mesh_object:
            export_objects.append(part)
select(export_objects)
bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',use_selection=True,
    export_yup=True,export_animations=False,export_cameras=False,export_lights=False,
    export_vertex_color='NAME',export_vertex_color_name='COLOR_0',export_all_vertex_colors=False)
