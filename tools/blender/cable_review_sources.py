"""Preserve editable Blender snapshots of procedural runtime cable examples."""
import json
import sys
from pathlib import Path

import bpy

folder = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
results = {}
for grade in (1, 2, 3, 4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder / f'overhead-g{grade}.glb'))
    cables = [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob.name.startswith('BlackConductors')]
    assert len(cables) == 1, (grade, [ob.name for ob in cables])
    ob = cables[0]
    ob.data.calc_loop_triangles()
    assert ob.data.uv_layers
    assert len(ob.data.materials) == 1
    bs = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    assert max(bs.inputs['Base Color'].default_value[:3]) < .05
    assert not bs.inputs['Emission Strength'].default_value
    results[str(grade)] = {'cable_triangles': len(ob.data.loop_triangles), 'cable_surfaces': len(ob.data.materials), 'uv': True, 'black_nonemissive': True}
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / f'overhead-g{grade}.blend'))
(folder / 'blender-checks.json').write_text(json.dumps({'blender_version': bpy.app.version_string, 'grades': results}, indent=2) + '\n')
print('CABLE_BLENDER_CHECKS', json.dumps(results))
