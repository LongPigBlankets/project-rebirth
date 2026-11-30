"""Export an approved flatbed with baked finishes and independently pivoted distance meshes.

blender -b -P tools/blender/export_flatbed.py -- <flatbed_condition.blend> <out.glb>
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix

source, output = (Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:])
variant = source.stem.removeprefix('flatbed_')
bpy.ops.wm.open_mainfile(filepath=str(source))
scene = bpy.context.scene
parts = list(bpy.data.collections['Articulated truck | '+variant].objects)
runtime = bpy.data.collections.new('Game geometry')
scene.collection.children.link(runtime)
tractor = bpy.data.objects['Tractor']
trailer = bpy.data.objects['Trailer | kingpin pivot']
groups = {tractor:'Tractor', trailer:'Trailer'}
for ob in parts:
    if ob.type=='EMPTY' and ob.name.endswith(' wheel'):
        axle = ob.name.split(' | ')[0].replace(' axle','').replace(' ','')
        groups[ob] = 'Wheel_'+axle+('_R' if 'right wheel' in ob.name else '_L')
assert len(groups)==14
graph = bpy.context.evaluated_depsgraph_get()
pieces = {pivot:[] for pivot in groups}
pivots = {}
for ob in groups:
    pos,rot,_ = ob.matrix_world.decompose()
    pivots[ob] = Matrix.LocRotScale(pos,rot,None)

def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

def reduce_mesh(ob,budget):
    ob.data.calc_loop_triangles()
    count = len(ob.data.loop_triangles)
    if count>budget:
        select([ob])
        mod = ob.modifiers.new('Distance detail','DECIMATE')
        mod.ratio = budget/count
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.data.validate()

for ob in parts:
    if ob.type not in ('CURVE','MESH') or ob.hide_render:
        continue
    pivot = ob.parent
    while pivot not in groups and pivot is not None:
        pivot = pivot.parent
    if pivot is None:
        raise ValueError('Missing articulation parent for '+ob.name)
    data = bpy.data.meshes.new_from_object(ob.evaluated_get(graph),depsgraph=graph)
    if not data.polygons:
        continue
    uv = data.uv_layers.active
    if uv:
        uv.name = 'SourceUV'
        for layer in list(data.uv_layers):
            if layer.name!='SourceUV':
                data.uv_layers.remove(layer)
    else:
        data.uv_layers.new(name='SourceUV')
    data.transform(pivots[pivot].inverted()@ob.matrix_world)
    piece = bpy.data.objects.new('Export piece',data)
    runtime.objects.link(piece)
    pieces[pivot].append(piece)

def preserve_rolling_radius(ob,pivot):
    # Collapsing narrow tread grooves can push vertices outside the tyre.
    # Every source wheel is grounded, so hub height is its rolling radius.
    if pivot in (tractor,trailer):
        return
    radius = pivots[pivot].translation.z
    for vertex in ob.data.vertices:
        co = vertex.co
        length = math.hypot(co.y,co.z)
        if length>radius:
            co.y *= radius/length
            co.z *= radius/length
    ob.data.update()

near = {}
limits = {tractor:(65000,15000,3400),trailer:(45000,9500,2000)}
for pivot,members in pieces.items():
    select(members)
    if len(members)>1:
        bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = groups[pivot]+'_near'
    reduce_mesh(ob,limits.get(pivot,(5500,950,200))[0])
    preserve_rolling_radius(ob,pivot)
    ob.matrix_world = pivots[pivot]
    ob.data.uv_layers.new(name='Atlas')
    ob.data.uv_layers.active = ob.data.uv_layers['Atlas']
    ob.data.uv_layers.active.active_render = True
    near[pivot] = ob

select(list(near.values()))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.0015)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in parts+list(bpy.data.collections['Review studio'].objects):
    ob.hide_render = True

materials = {m for ob in near.values() for m in ob.data.materials if m}
transparent = set()
for m in materials:
    tree = m.node_tree
    source_uv = tree.nodes.new('ShaderNodeUVMap')
    source_uv.uv_map = 'SourceUV'
    for n in list(tree.nodes):
        if n.type=='TEX_IMAGE' and not n.inputs['Vector'].is_linked:
            tree.links.new(source_uv.outputs['UV'],n.inputs['Vector'])
        if n.type=='TEX_COORD':
            for link in list(n.outputs['UV'].links):
                tree.links.new(source_uv.outputs['UV'],link.to_socket)
    if any(n.type=='BSDF_TRANSPARENT' for n in tree.nodes):
        transparent.add(m)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 1
scene.render.bake.margin = 3
scene.render.bake.use_clear = True

def bake(label):
    img = bpy.data.images.new(source.stem+'_'+label,2048,2048,alpha=False)
    if label=='ORM':
        img.colorspace_settings.name = 'Non-Color'
    for m in materials:
        tree = m.node_tree
        bs = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        out = next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        target = tree.nodes.new('ShaderNodeTexImage')
        target.image = img
        tree.nodes.active = target
        emit = tree.nodes.new('ShaderNodeEmission')
        if label=='ORM':
            comb = tree.nodes.new('ShaderNodeCombineColor')
            comb.inputs[0].default_value = 1
            for i,name in enumerate(('Roughness','Metallic'),1):
                sock = bs.inputs[name]
                if sock.is_linked:
                    tree.links.new(sock.links[0].from_socket,comb.inputs[i])
                else:
                    comb.inputs[i].default_value = sock.default_value
            tree.links.new(comb.outputs[0],emit.inputs[0])
        else:
            sock = bs.inputs['Base Color']
            if sock.is_linked:
                tree.links.new(sock.links[0].from_socket,emit.inputs[0])
            else:
                emit.inputs[0].default_value = sock.default_value
        tree.links.new(emit.outputs[0],out.inputs['Surface'])
    bpy.ops.object.bake(type='EMIT',target='IMAGE_TEXTURES',uv_layer='Atlas')
    img.pack()
    return img

albedo,orm = bake('Albedo'),bake('ORM')
finish = bpy.data.materials.new('Flatbed '+variant+' finish')
finish.use_nodes = True
tree = finish.node_tree
bs = tree.nodes['Principled BSDF']
color = tree.nodes.new('ShaderNodeTexImage')
color.image = albedo
tree.links.new(color.outputs[0],bs.inputs['Base Color'])
packed = tree.nodes.new('ShaderNodeTexImage')
packed.image = orm
channels = tree.nodes.new('ShaderNodeSeparateColor')
tree.links.new(packed.outputs[0],channels.inputs[0])
tree.links.new(channels.outputs[1],bs.inputs['Roughness'])
tree.links.new(channels.outputs[2],bs.inputs['Metallic'])
glass = finish.copy()
glass.name = 'Flatbed glazing'
glass.surface_render_method = 'BLENDED'
glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .55
root = bpy.data.objects.new('Flatbed_'+variant.title(),None)
runtime.objects.link(root)
export = [root]
parents = {}
for pivot,name in groups.items():
    parent = bpy.data.objects.new(name+'_pivot',None)
    runtime.objects.link(parent)
    owner = root if pivot in (tractor,trailer) else parents[pivot.parent]
    parent.parent = owner
    parent.matrix_local = pivots[pivot] if owner==root else pivots[pivot.parent].inverted()@pivots[pivot]
    parents[pivot] = parent
    ob = near[pivot]
    flags = [int(ob.data.materials[p.material_index] in transparent) for p in ob.data.polygons]
    ob.data.materials.clear()
    ob.data.materials.append(finish)
    if any(flags):
        ob.data.materials.append(glass)
    ob.data.polygons.foreach_set('material_index',flags)
    ob.data.uv_layers.remove(ob.data.uv_layers['SourceUV'])
    ob.parent = parent
    ob.matrix_local = Matrix.Identity(4)
    export.extend([ob,parent])
    for tier,budget in zip(('medium','far'),limits.get(pivot,(5500,950,200))[1:]):
        lod = ob.copy()
        lod.data = ob.data.copy()
        lod.name = name+'_'+tier
        runtime.objects.link(lod)
        reduce_mesh(lod,budget)
        preserve_rolling_radius(lod,pivot)
        export.append(lod)
select(export)
bpy.ops.export_scene.gltf(filepath=str(output),use_selection=True,export_format='GLB',
                          export_lights=False,export_cameras=False,export_animations=False)
