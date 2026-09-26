"""Regression audit of full belt meshes against guards, separately for every LOD."""
import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);dg=bpy.context.evaluated_depsgraph_get();rows=[]
for lod in ('near','medium','far'):
 col=bpy.data.collections['machine_tool_g1_'+lod+'_editable'];cache={}
 for o in col.objects:
  if o.type!='MESH':continue
  if not (o.name.startswith(('Lathe_leather_belt','Drill_leather_belt','Lathe_belt_guard','Drill_belt_guard','Shaft_curved_hood','Shaft_hood_','Drill_drive_hood'))):continue
  e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices) for p in m.polygons];cache[o.name]=(v,BVHTree.FromPolygons(v,f,epsilon=1e-7));e.to_mesh_clear()
 belts=[n for n in cache if '_leather_belt' in n];guards=[n for n in cache if n not in belts];assert len(belts)==2 and len(guards)>=6
 for belt in belts:
  for guard in guards:
   va,a=cache[belt];vb,b=cache[guard];hits=len(a.overlap(b))
   # Symmetric vertex-to-surface distance is diagnostic, not an exact mesh distance bound.
   distance=min([b.find_nearest(p)[3] for p in va]+[a.find_nearest(p)[3] for p in vb])
   rows.append({'lod':lod,'belt':belt,'guard':guard,'face_intersections':hits,'sampled_surface_distance_m':round(distance,6)})
result={'scope':'full closed belt ribbon vs every orange guard and overhead hood support; all three LODs','method':'evaluated mesh BVH surface intersections; symmetric vertex-to-surface distance is diagnostic only','pairs':rows,'intersection_pairs':sum(r['face_intersections']>0 for r in rows)}
out.write_text(json.dumps(result,indent=2)+'\n');print('BELT_CLEARANCE',result['intersection_pairs'])
for r in rows:
 if r['face_intersections']:print(r)

if result['intersection_pairs']:
 raise SystemExit('Belt/guard interpenetration detected')
