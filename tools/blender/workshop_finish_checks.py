"""Reopen the source and inspect G1 support contacts and retained roof clearance."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);stage=Path(a.stage)
bpy.ops.wm.open_mainfile(filepath=str(stage/'workshops.blend'))
for c in bpy.data.collections:c.hide_viewport=False
bpy.context.view_layer.update();checks=0
for lod in ['near','medium']:
 c=bpy.data.collections['rudimentary_workshop_'+lod+'_editable'];objects=list(c.objects)
 def bounds(o):
  v=[o.matrix_world@Vector(x) for x in o.bound_box];return [min(x[i] for x in v) for i in range(3)],[max(x[i] for x in v) for i in range(3)]
 def named(name):return [o for o in objects if o.name.split('.')[0]==name]
 wheel=named('Grinding_stone')[0];lo,hi=bounds(wheel)
 assert len(wheel.data.vertices)>(24 if lod=='near' else 16),'Wheel must improve on the original LOD ring';checks+=1
 bearings=named('Grinder_bearing');assert len(bearings)==2;checks+=1
 for ob in bearings:
  a,b=bounds(ob);assert b[0]<lo[0] or a[0]>hi[0], 'Bearing must not intersect stone';assert a[2]<=1.08 and b[2]>=1.14;checks+=2
 for ob in named('Tool_rack_post'):
  a,b=bounds(ob);assert abs(a[2]-.30)<.001 and b[2]>=1.6,'Tool rack must stand on timber floor';checks+=1
 assert len(named('Tool_rack_post'))==2 and len(named('Grinder_foot'))==2 and len(named('Grinder_tie'))==1;checks+=1
 for ob in objects:
  if ob.name.startswith(('Upright','Eave_beam','Knee_brace','Cross_beam')):
   for v in ob.data.vertices:
    point=ob.matrix_world@v.co;assert point.z<3.11+point.y*.2-.037;checks+=1
 for ob in objects:
  for material in ob.data.materials:
   if material.get('industrial_finish'):
    maps=[n.image for n in material.node_tree.nodes if n.type=='TEX_IMAGE'];assert len(maps)==3 and all(i.packed_file for i in maps);checks+=1
result={'passed':True,'checks':checks,'scope':'Reopened editable near/medium source: wheel segmentation, bearing/stone clearance, bearing-to-leg contact, grounded rack posts, grinder feet/tie, existing roof support clearance and packed finish channels. Intentional joints allowed; not all-pairs collision proof.'}
(stage/'workshop-geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('WORKSHOP_FINISH_CHECKS',json.dumps(result))
