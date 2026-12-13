"""Check shared support intersections, tier separation and saved editable assets."""
import json,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
folder=Path(sys.argv[sys.argv.index('--')+1]);m=json.loads((folder/'manifest.json').read_text());checks=0;failures=[]
def expect(ok,label):
 global checks
 checks+=1
 if not ok:failures.append(label)
def pts(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
def tree(ob):return BVHTree.FromPolygons(pts(ob),[list(f.vertices) for f in ob.data.polygons])
for name,r in m['assets'].items():
 bpy.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
 wide=any(v['variant']=='double' for v in r['routes']);limit=2 if wide else 1
 for lod in ['near','medium','far']:
  rack=bpy.data.collections[f'Rack_{lod}_editable'];feet=[o for o in rack.objects if o.name.startswith('Rack_ground_foot')]
  expect(len(feet)==4,name+' four shared feet')
  for o in feet:expect(abs(min(p.z for p in pts(o)))<.001,name+' grounded')
  supports=[(o,tree(o)) for o in rack.objects if o.type=='MESH']
  tier_bounds=[]
  for route in r['routes']:
   tier=route['tier'];h=m['contract']['levels_m'][tier];col=bpy.data.collections[f'Tier{tier}_{lod}_editable'];label=f'{name}/{lod}/tier{tier}'
   expect(not any(o.name.startswith(('Support_leg','Ground_shoe','Levelling_screw')) for o in col.objects),label+' no standalone legs')
   points=[p for o in col.objects for p in pts(o)];tier_bounds.append((tier,min(p.z for p in points),max(p.z for p in points)))
   for ob in col.objects:
    expect(bool(ob.data.uv_layers) and ob.data.color_attributes.get('Weathering') is not None,label+' UV/weathering '+ob.name)
    expect(all(abs(p.x)<=limit+.002 and abs(p.y)<=2.03 and p.z>=0 for p in pts(ob)),label+' route envelope')
    if ob.name.startswith('Endless_'):
     expect(abs(max(p.z for p in pts(ob))-h)<.001,label+' carrying plane')
     expect(abs(min(p.z for p in pts(ob))-(h-.268))<.001,label+' unscaled belt return')
     belt=tree(ob)
     for support,st in supports:expect(not belt.overlap(st),label+' belt/rack intersection '+support.name)
   # Columns and full-height side braces may not intersect ANY part of a route.
   for ob in col.objects:
    ot=tree(ob)
    for support,st in supports:
     if support.name.startswith(('Rack_column','Rack_side_diagonal')):expect(not ot.overlap(st),label+' column/brace intersects '+ob.name)
   if route['family']!='pipe':
    # Above the carrying plane, keep the central goods envelope free of rack pieces.
    half=.4 if route['variant']=='single' else .85;clear=m['contract']['cargo_clearance_m'][route['variant']]
    for ob in rack.objects:
     pp=pts(ob);lo=[min(p[i] for p in pp) for i in range(3)];hi=[max(p[i] for p in pp) for i in range(3)]
     intersects=lo[0]<half and hi[0]>-half and lo[1]<2 and hi[1]>-2 and lo[2]<h+clear and hi[2]>h+.002
     expect(not intersects,label+' cargo/rack clearance '+ob.name)
  tier_bounds.sort()
  for lower,upper in zip(tier_bounds,tier_bounds[1:]):expect(upper[1]-lower[2]>.8,name+' adjacent tier clear separation')
  for ob in rack.objects:expect(all(abs(p.x)<=limit+.002 and abs(p.y)<=2.002 and p.z>=-.001 for p in pts(ob)),name+' rack footprint')
result={'checks':checks,'failures':failures,'scope':'Three LODs per scenario; shared feet, slot separation, belt/rack BVH intersections, all route geometry against columns/side braces, central goods clearance. Not structural certification or exhaustive fixed-to-fixed contact validation.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('STACK_GEOMETRY',checks,'checks',len(failures),'failures');print('\n'.join(failures[:35]));assert not failures
