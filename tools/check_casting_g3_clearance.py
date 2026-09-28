"""Scoped motion/connection review of editable Casting G3 triangles, not all-pairs proof."""
import sys,argparse,json
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--project',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=Path(a.project);stage=Path(a.stage)
sys.path[:0]=[str(root/'tools'),str(root/'tools/blender')]
import asset_motion
from contract_checks import transform,AXES
spec=json.loads((root/'tools/candidates/casting_automated.json').read_text())['candidates'][0]
metrics=json.loads((stage/'casting_mould_g3_metrics.json').read_text());pivots=metrics['pivots']
bpy.ops.wm.open_mainfile(filepath=str(stage/'casting_mould_g3.blend'))
# Saved editable LOD collections are hidden; evaluate their transforms before reading meshes.
for col in bpy.data.collections:col.hide_viewport=False
bpy.context.view_layer.update()
failures=[];checks=0
for lod in ['near','medium','far']:
 objects=list(bpy.data.collections['casting_mould_g3_'+lod+'_editable'].objects)
 geometry={}
 for ob in objects:
  if ob.type!='MESH':continue
  ob.data.calc_loop_triangles();geometry[ob.name]=([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],ob.get('assembly','Static'))
 owners={}
 def joined(names,T=None):
  verts=[];faces=[];labels=[]
  for name in names:
   vs,fs,g=geometry[name];offset=len(verts);verts.extend([(T[g]@v if T else v) for v in vs]);faces.extend([tuple(i+offset for i in f) for f in fs]);labels.extend([name]*len(fs))
  tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
  if T is None:owners[id(tree)]=labels
  return tree
 static=[n for n,(_,_,g) in geometry.items() if g=='Static']
 groups={g:[n for n,(_,_,owner) in geometry.items() if owner==g] for g in spec['moving_groups']}
 exclusions={
 'GantryBridge':('Gantry_longitudinal_guide','Gantry_linear_drive'),
 'GantryCarriage':(), 'ExtractionLift':(),
 'HotCasting':('Precision_cell_ejector_pad','PortFitting_casting_out_band'),
 'MouldLeftJaw':('Precision_cell_fixed_insert','Precision_cell_guide','Precision_cell_servo'),
 'MouldRightJaw':('Precision_cell_fixed_insert','Precision_cell_guide','Precision_cell_servo')}
 obstacles={g:joined([n for n in static if not exclusions[g] or not n.startswith(exclusions[g])]) for g in exclusions}
 phases=sorted(set([i/240 for i in range(241)]+[k['phase'] for k in spec['animation']['keys']]))
 for phase in phases:
  sampled=asset_motion.sample(spec,phase);T={}
  for g in spec['moving_groups']:
   pose=sampled[g];pivot=AXES@Vector(pivots[g]);T[g]=Matrix.Translation(pivot)@transform(pose['pos'],pose['rot_deg'],pose['scale'])@Matrix.Translation(-pivot)
  T['GantryCarriage']=T['GantryBridge']@T['GantryCarriage']
  T['ExtractionLift']=T['GantryCarriage']@T['ExtractionLift']
  for g,obstacle in obstacles.items():
   if g=='HotCasting' and not sampled[g].get('visible',True):continue
   overlaps=joined(groups[g],T).overlap(obstacle);checks+=1
   if overlaps:failures.append({'lod':lod,'phase':phase,'group':g,'pairs':len(overlaps),'targets':sorted(set(owners[id(obstacle)][pair[1]] for pair in overlaps))})
  bridge=joined([n for n in groups['GantryBridge'] if not n.startswith(('Gantry_X_rail','Gantry_X_drive'))],T)
  for g in ['GantryCarriage','ExtractionLift']:
   overlaps=joined(groups[g],T).overlap(bridge);checks+=1
   if overlaps:failures.append({'lod':lod,'phase':phase,'group':g,'pairs':len(overlaps),'targets':['moving_bridge_structure']})

result={'passed':not failures,'checks':checks,'intersections':len(failures),'first_intersections':failures[:35],'target_summary':sorted(set((f['group'],name.split('.')[0]) for f in failures for name in f['targets'])),'lods':3,'scope':'Sampled actual editable triangles: gantry, lift, jaws and payload versus stationary equipment; carriage/lift versus moving bridge structure. Designed guides, gripper, mould mating interfaces and the nonphysical output paint band excluded. Not a continuous or all-pairs collision proof.'}
(stage/'clearance.json').write_text(json.dumps(result,indent=2)+'\n');print('CASTING_G3_CLEARANCE',json.dumps(result));assert result['passed']
