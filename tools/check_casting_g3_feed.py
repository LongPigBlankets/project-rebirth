"""Actual-mesh opening checks along the G3 gravity-fed launder centreline."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);stage=Path(a.stage)
bpy.ops.wm.open_mainfile(filepath=str(stage/'casting_mould_g3.blend'))
for col in bpy.data.collections:col.hide_viewport=False
bpy.context.view_layer.update()
failures=[];checks=0
for lod in ['near','medium','far']:
 vertices=[];faces=[]
 for ob in bpy.data.collections['casting_mould_g3_'+lod+'_editable'].objects:
  if ob.type!='MESH' or not ob.name.startswith(('Inlet_launder','Dosing_','Metered_branch')) or ob.name.startswith('Dosing_bath'):continue
  ob.data.calc_loop_triangles();n=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices);faces.extend(tuple(n+i for i in f.vertices) for f in ob.data.loop_triangles)
 tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
 paths=[[(0,.785,-2.98),(0,.735,-1.90)]]
 for sign in [-1,1]:paths.append([(sign*.28,.72,-1.80),(sign*.28,.72,-1.59),(sign*.85,.70,-.62),(sign*.85,.687,-.48)])
 for path in paths:
  for start,end in zip(path,path[1:]):
   a=Vector((start[0],-start[2],start[1]));b=Vector((end[0],-end[2],end[1]));d=b-a;hit=tree.ray_cast(a,d.normalized(),d.length);checks+=1
   if hit[0] is not None:failures.append({'lod':lod,'from':start,'to':end,'hit':list(hit[0])})
result={'passed':not failures,'checks':checks,'failures':failures,'scope':'All LODs: centreline rays above the descending launder floor through the tundish inlet and both metered branches. Valves and illustrative liquid surfaces excluded. Does not simulate fluid flow.'}
(stage/'feed-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('CASTING_G3_FEED',json.dumps(result));assert result['passed']
