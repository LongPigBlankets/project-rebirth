"""Clearance, grounding, deck preservation and port-height geometry checks."""
import json,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();manifest=json.loads((folder/'manifest.json').read_text());checks=0;failures=[]
def expect(ok,label):
 global checks
 checks+=1
 if not ok:failures.append(label)
for name,record in manifest['assets'].items():
 bpy.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
 height=record['carrying_height_m'];variant=record['variant'];family=record['family'];grade=record['grade'];label=name
 for lod in ['near','medium','far']:
  col=bpy.data.collections[f'{family}_g{grade}_{variant}_{height}m_{lod}_editable']
  belts=[ob for ob in col.objects if ob.name.startswith(('Endless_flat_belt','Endless_trough_belt'))]
  expect(len(belts)==(2 if variant=='double' else 1),label+' belt count')
  bases=[ob for ob in col.objects if ob.name.startswith('Elevated_base_plate')]
  expect(len(bases)==4,label+' four anchored feet')
  for base in bases:expect(abs(min((base.matrix_world@v.co).z for v in base.data.vertices))<.001,label+' grounded foot')
  expect(not any(ob.name.startswith(('Ground_shoe','Support_leg','Levelling_screw')) for ob in col.objects),label+' no floating legacy legs')
  for ob in col.objects:
   points=[ob.matrix_world@v.co for v in ob.data.vertices];width=4 if variant=='double' else 2
   expect(all(abs(p.x)<=width/2+.002 and abs(p.y)<=2.002 and -.002<=p.z<=height+.60 for p in points),label+'/'+lod+' bounds '+ob.name)
  for belt in belts:
   points=[belt.matrix_world@v.co for v in belt.data.vertices]
   expect(abs(max(p.z for p in points)-height)<.001,label+' carrying height')
   expect(abs(min(p.z for p in points)-(height-.268))<.001,label+' return loop unscaled')
   tree=BVHTree.FromPolygons(points,[list(f.vertices) for f in belt.data.polygons])
   for ob in col.objects:
    if ob==belt or ob.name.startswith(('Endless_','Return_idler')):continue
    other=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
    expect(not tree.overlap(other),label+'/'+lod+' belt intersects '+ob.name)
  if family=='trough':
   walls=[ob for ob in col.objects if ob.name.startswith('Raised_frame_U_side')]
   expect(len(walls)==2,label+' channel sides retained')
   for wall in walls:expect(abs(max((wall.matrix_world@v.co).z for v in wall.data.vertices)-(height+.33))<.001,label+' fixed trough rim height')
result={'checks':checks,'failures':failures,'scope':'All 36 assets and all three LODs. Belt mesh intersections (return-idler contact excluded), envelopes, grounded feet, height and unchanged loop thickness. Does not certify structural loads or vehicle clearance.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('ELEVATED_GEOMETRY',checks,'checks',len(failures),'failures');print('\n'.join(failures[:30]));assert not failures
