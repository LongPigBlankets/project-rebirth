"""Teaching scaffold, not a shippable building. See docs/asset-workflow/blender.md.
Reuses project geometry helpers and emits editable + merged runtime LODs.
"""
from pathlib import Path
import sys

project = sys.argv[sys.argv.index('--project') + 1]
source = Path(project, 'tools/blender/steel_builder.py').read_text()
# Existing helper bootstrap also parses --kind/--project/--output/--kit and clears
# Blender's startup scene. Keep source authoring in a separate Blender process.
exec(compile(source.split('\nBUILDERS=')[0], 'rebirth_geometry_helpers', 'exec'))
assert a.kind == 'example_module'


def build(b):
    # Replace this function with the approved design. Coordinates are GODOT Y-up.
    b.box('Footing', (0, .10, 0), (3.6, .20, 2.6), concrete)
    for x in [-1.1, 1.1]:
        b.box('Bearing_support', (x, .57, 0), (.22, .74, .36))
    b.cyl('Example_shaft', (0, 1.05, 0), .08, 4.0, axis='x')
    b.cyl('Example_housing', (0, 1.05, 0), .46, 1.4, n=b.n * 2)
    if b.lod != 'far':
        for x in [-.55, .55]:
            b.cyl('Housing_band', (x, 1.05, 0), .49, .08, n=b.n * 2)
    if b.lod == 'near':
        for x in [-1.1, 1.1]:
            for z in [-.13, .13]:
                b.cyl('Anchor_nut', (x, .23, z), .035, .055, n=6)


runtime, editable, metrics = [], [], {}
for lod in ['near', 'medium', 'far']:
    random.seed(1409)
    b = Build(lod)
    build(b)
    editable.append(b.col)
    bpy.context.view_layer.update()
    # Check complete transformed geometry; arbitrary object scaling must not hide
    # a protruding vertex. Bounds are Blender Z-up after helper conversion.
    for original in b.col.objects:
        for v in original.data.vertices:
            p = original.matrix_world @ v.co
            assert -2.001 <= p.x <= 2.001 and -1.5 <= p.y <= 1.5 and -.001 <= p.z <= 2.0
    bpy.ops.object.select_all(action='DESELECT')
    copies = []
    for original in b.col.objects:
        ob = original.copy()
        ob.data = original.data.copy()
        scene.collection.objects.link(ob)
        ob.select_set(True)
        copies.append(ob)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = 'Example_' + lod
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    assert not ob.data.validate(), 'Invalid mesh needs repair'
    ob.data.calc_loop_triangles()
    metrics[lod] = {'triangles': len(ob.data.loop_triangles), 'surfaces': len(ob.data.materials)}
    assert metrics[lod]['triangles'] < 5000
    runtime.append(ob)
for name, point in {'Port_example_in': (-2, 1.05, 0), 'Port_example_out': (2, 1.05, 0)}.items():
    ob = bpy.data.objects.new(name, None)
    scene.collection.objects.link(ob)
    ob.location = xyz(point)
    runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:
    ob.select_set(True)
bpy.context.view_layer.objects.active = runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output, 'example_module.glb')), export_format='GLB',
    use_selection=True, export_yup=True, export_apply=True, export_animations=False,
    export_cameras=False, export_lights=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
for ob in runtime:
    bpy.data.objects.remove(ob, do_unlink=True)
for col in editable:
    col.hide_render = col != editable[0]
    col.hide_viewport = col != editable[0]
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output, 'example_module.blend')))
Path(a.output, 'example_module_metrics.json').write_text(json.dumps(metrics, indent=2))
print('EXAMPLE_ASSET_COMPLETE', json.dumps(metrics))
