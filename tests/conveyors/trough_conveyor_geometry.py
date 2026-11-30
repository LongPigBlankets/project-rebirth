"""Actual editable belt mesh intersections against stationary supporting geometry."""
import json,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();checks=0;failures=[]
for grade in [1,2,3,4]:
    for variant in ['single']:
        bpy.ops.wm.open_mainfile(filepath=str(folder/f'trough_conveyor_g{grade}_{variant}.blend'))
        for lod in ['near','medium','far']:
            col=bpy.data.collections[f'g{grade}_{variant}_{lod}_editable']
            belts=[ob for ob in col.objects if ob.name.startswith('Endless_trough_belt')]
            for belt in belts:
                # Texture travel follows the real loop: forward on top,
                # backwards on the lower return. Blender -Y is Godot +Z.
                for face in belt.data.polygons:
                    if abs(face.normal.z)<.80:continue
                    samples=[(-belt.data.vertices[belt.data.loops[li].vertex_index].co.y,belt.data.uv_layers.active.data[li].uv.y) for li in face.loop_indices]
                    samples.sort();dz=samples[-1][0]-samples[0][0]
                    if dz<.15:continue
                    checks+=1;slope=(samples[-1][1]-samples[0][1])/dz
                    if slope*(face.center.z-.665)<=0:failures.append(f'G{grade}/{variant}/{lod}: reversed belt UV flow')
                points=[(v.co.x,v.co.z,-v.co.y) for v in belt.data.vertices]
                top=[p for p in points if abs(p[2])<=1.85601 and p[1]>.79]
                checks+=1
                if not top or any(abs(p[1]-.8)>.0001 for p in top):failures.append('Carrying belt not level at 0.8m')
                walls=[ob for ob in col.objects if ob.name.startswith('Raised_frame_U_side')]
                checks+=1
                if len(walls)!=2:failures.append('Missing raised frame sides')
                for wall in walls:
                    vs=[(v.co.x,v.co.z,-v.co.y) for v in wall.data.vertices]
                    ends=[[p for p in vs if abs(p[2]-z)<.0001] for z in [-2,2]]
                    checks+=3
                    if not all(ends):failures.append('Frame side does not reach both ends')
                    elif sorted((round(p[0],5),round(p[1],5)) for p in ends[0])!=sorted((round(p[0],5),round(p[1],5)) for p in ends[1]):failures.append('U channel varies end to end')
                    if abs(max(p[1] for p in vs)-1.13)>.0001:failures.append('Incorrect sidewall height')
                    if len(set(round(p[1],4) for p in vs))<7:failures.append('Lower corner not rounded')
                # Every edge must have exactly two incident polygons: continuous closed belt.
                edges={}
                for face in belt.data.polygons:
                    vs=list(face.vertices)
                    for i,v in enumerate(vs):
                        e=tuple(sorted((v,vs[(i+1)%len(vs)])));edges[e]=edges.get(e,0)+1
                if any(n!=2 for n in edges.values()):failures.append('Belt is not manifold')
                tree=BVHTree.FromPolygons([belt.matrix_world@v.co for v in belt.data.vertices],[list(f.vertices) for f in belt.data.polygons])
                for ob in col.objects:
                    # The return rollers intentionally touch the belt underside.
                    if ob==belt or ob.name.startswith('Return_idler'):continue
                    other=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
                    checks+=1
                    if tree.overlap(other):failures.append(f'G{grade}/{variant}/{lod}: belt intersects {ob.name}')
result={'checks':checks,'failures':failures,'scope':'Belt surface versus editable mesh surfaces, except intentional return-idler contact. No deformation/real cargo physics.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('CONVEYOR_GEOMETRY',json.dumps(result));assert not failures
