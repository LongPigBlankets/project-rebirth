"""Actual editable belt mesh intersections against stationary supporting geometry."""
import json,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();checks=0;failures=[]
for grade in [1,2,3,4]:
    for variant in ['single','double']:
        bpy.ops.wm.open_mainfile(filepath=str(folder/f'flat_conveyor_g{grade}_{variant}.blend'))
        for lod in ['near','medium','far']:
            col=bpy.data.collections[f'g{grade}_{variant}_{lod}_editable']
            belts=[ob for ob in col.objects if ob.name.startswith('Endless_flat_belt')]
            for belt in belts:
                # Texture travel follows the real loop: forward on top,
                # backwards on the lower return. Blender -Y is Godot +Z.
                for face in belt.data.polygons:
                    if abs(face.normal.z)<.99 or face.area<.5:continue
                    samples=[(-belt.data.vertices[belt.data.loops[li].vertex_index].co.y,belt.data.uv_layers.active.data[li].uv.y) for li in face.loop_indices]
                    samples.sort();dz=samples[-1][0]-samples[0][0]
                    if dz<1:continue
                    checks+=1;slope=(samples[-1][1]-samples[0][1])/dz
                    if slope*(face.center.z-(min(v.co.z for v in belt.data.vertices)+max(v.co.z for v in belt.data.vertices))/2)<=0:failures.append(f'G{grade}/{variant}/{lod}: reversed belt UV flow')
                tree=BVHTree.FromPolygons([belt.matrix_world@v.co for v in belt.data.vertices],[list(f.vertices) for f in belt.data.polygons])
                for ob in col.objects:
                    # The return rollers intentionally touch the belt underside.
                    if ob==belt or ob.name.startswith('Return_idler'):continue
                    other=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
                    checks+=1
                    if tree.overlap(other):failures.append(f'G{grade}/{variant}/{lod}: belt intersects {ob.name}')
result={'checks':checks,'failures':failures,'scope':'Belt surface versus editable mesh surfaces, except intentional return-idler contact. No deformation/real cargo physics.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('CONVEYOR_GEOMETRY',json.dumps(result));assert not failures
