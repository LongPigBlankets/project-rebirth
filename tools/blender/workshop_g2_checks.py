"""Scoped actual-geometry checks for four room approaches and the cut flue aperture."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);stage=Path(a.stage)
bpy.ops.wm.open_mainfile(filepath=str(stage/'workshops.blend'))
for c in bpy.data.collections:c.hide_viewport=False
bpy.context.view_layer.update();checks=0;failures=[]
def bounds(o):
 points=[o.matrix_world@v.co for v in o.data.vertices]
 return [min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]
def overlap(a,b,c,d):return all(min(b[i],d[i])-max(a[i],c[i])>.002 for i in range(3))
def tree(ob):
 ob.data.calc_loop_triangles();return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
for lod in ['near','medium','far']:
 objects=list(bpy.data.collections['workshop_'+lod+'_editable'].objects)
 for ob in objects:
  lo,hi=bounds(ob);checks+=1
  if min(lo[0],lo[1])< -4.001 or max(hi[0],hi[1])>4.001 or lo[2]<-.001 or hi[2]>4:failures.append([lod,ob.name,'host bounds'])
  if ob.get('assembly','Static').startswith('BayCover_'):continue
  for side in [-1,1]:
   for y in [-2.0,2.0]:
    x0,x1=(-4,-2.70) if side<0 else (2.70,4)
    checks+=1
    if overlap(lo,hi,[x0,y-.78,.315],[x1,y+.78,2.43]):failures.append([lod,ob.name,'blocked room approach',side,y])
 roof=[o for o in objects if o.name.startswith(('G2_Roof_sheet','G2_Standing_seam'))]
 flue=[o for o in objects if o.name.startswith('Sheet_flue_wall')]
 for f in flue:
  ft=tree(f)
  for r in roof:
   checks+=1
   if ft.overlap(tree(r)):failures.append([lod,f.name,r.name,'flue through roof'])
 covers={o.get('assembly') for o in objects if str(o.get('assembly','')).startswith('BayCover_')};checks+=1
 if len(covers)!=4:failures.append([lod,'missing independent bay covers'])
report={'passed':not failures,'checks':checks,'failures':failures,'scope':'All-LOD host bounds, conservative passage envelopes with removable covers omitted, and actual triangle intersections of flue walls against roof sheets/seams. Intentional foundation/header/fitting contact allowed. Not exhaustive all-pairs collision proof.'}
(stage/'g2-geometry-checks.json').write_text(json.dumps(report,indent=2)+'\n');print('WORKSHOP_G2_CHECKS',json.dumps(report));assert report['passed']
