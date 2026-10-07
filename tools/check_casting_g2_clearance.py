"""Scoped motion/connection review of editable Casting G2 triangles, not all-pairs proof."""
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
spec=json.loads((root/'tools/candidates/casting_precision.json').read_text())['candidates'][0]
metrics=json.loads((stage/'casting_mould_g2_metrics.json').read_text());pivots=metrics['pivots']
bpy.ops.wm.open_mainfile(filepath=str(stage/'casting_mould_g2.blend'))
# Saved editable LOD collections are hidden; evaluate their transforms before reading meshes.
for col in bpy.data.collections:col.hide_viewport=False
bpy.context.view_layer.update()
failures=[];checks=0
for lod in ['near','medium','far']:
 objects=list(bpy.data.collections['casting_mould_g2_'+lod+'_editable'].objects)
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
 # Root bearings and guide rails are intended fitted interfaces. Everything
 # else stationary must clear the carousel and descending gripper.
 rotor_obstacles=joined([n for n in static if not n.startswith('Carousel_bearing')])
 extract_obstacles=joined([n for n in static if not n.startswith(('Extractor_slide_rail','Extractor_rail_end'))])
 groups={g:[n for n,(_,_,owner) in geometry.items() if owner==g] for g in spec['moving_groups']}
 phases=sorted(set([i/240 for i in range(241)]+[k['phase'] for k in spec['animation']['keys']]))
 for phase in phases:
  sampled=asset_motion.sample(spec,phase);T={}
  for g in spec['moving_groups']:
   pose=sampled[g];pivot=AXES@Vector(pivots[g]);T[g]=Matrix.Translation(pivot)@transform(pose['pos'],pose['rot_deg'],pose['scale'])@Matrix.Translation(-pivot)
  for i in range(6):T['DieJaw'+str(i)]=T['CarouselDeck']@T['DieJaw'+str(i)]
  T['ExtractionLift']=T['ExtractionShuttle']@T['ExtractionLift']
  for g in ['CarouselDeck']+['DieJaw'+str(i) for i in range(6)]+['ExtractionLift','ExtractionShuttle','HotCasting']:
   if g=='HotCasting' and sampled[g]['scale'][0]<.1:continue
   obstacle=extract_obstacles if g.startswith('Extraction') else rotor_obstacles
   overlaps=joined(groups[g],T).overlap(obstacle);checks+=1
   if overlaps:failures.append({'lod':lod,'phase':phase,'group':g,'pairs':len(overlaps),'targets':sorted(set(owners[id(obstacle)][pair[1]] for pair in overlaps))})
  tooling=joined(groups['CarouselDeck']+sum([groups['DieJaw'+str(i)] for i in range(6)],[]),T)
  for g in ['ExtractionLift','ExtractionShuttle']:
   overlaps=joined(groups[g],T).overlap(tooling);checks+=1
   if overlaps:failures.append({'lod':lod,'phase':phase,'group':g,'pairs':len(overlaps),'targets':['moving_mould_tooling']})
result={'passed':not failures,'checks':checks,'intersections':len(failures),'first_intersections':failures[:35],'target_summary':sorted(set((f['group'],name.split('.')[0]) for f in failures for name in f['targets'])),'lods':3,'scope':'Sampled actual editable triangles: carousel/moulds and payload versus stationary equipment; extractor versus moving mould tooling and stationary equipment excluding its fitted rails. Designed bearing/guide contacts excluded; not a continuous or all-pairs collision proof.'}
(stage/'clearance.json').write_text(json.dumps(result,indent=2)+'\n');print('CASTING_G2_CLEARANCE',json.dumps(result));assert result['passed']
