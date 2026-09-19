"""Reproducible targeted G3 saved-mesh review; discrete motion, all three LODs."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);I=Matrix.Identity(4)
for col in bpy.data.collections:col.hide_viewport=False
for ob in bpy.data.objects:ob.hide_viewport=False;ob.hide_set(False)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def data(col):
 result={}
 for o in col.objects:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();result[o.name]=(o,v,f)
 return result
def tree(d,mat=I):return BVHTree.FromPolygons([mat@v for v in d[1]],d[2],epsilon=1e-7)
def rotate(axis,p,a):
 p=Vector((p[0],-p[2],p[1]));return Matrix.Translation(p)@Matrix.Rotation(math.radians(a),4,axis)@Matrix.Translation(-p)
checks=[]
for lod in ('near','medium','far'):
 d=data(bpy.data.collections['machine_tool_g3_'+lod+'_editable']);fixed={n:tree(v) for n,v in d.items()}
 def test(label,members,targets,poses,allow=()):
  hits=[];pairs=0
  for phase,mat in poses:
   for n,v in members.items():
    t=tree(v,mat)
    for name in targets:
     if n==name or any(n.split('.')[0]==a and name.split('.')[0]==b for a,b in allow):continue
     pairs+=1;count=len(t.overlap(fixed[name]))
     if count:hits.append({'phase':phase,'moving':n,'obstacle':name,'face_pairs':count})
  r={'lod':lod,'label':label,'members':len(members),'targets':len(targets),'samples':len(poses),'pairs':pairs,'hits':hits};checks.append(r)
  print(lod,label,'hits',len(hits),sorted(set((h['moving'],h['obstacle']) for h in hits)))
 def group(label,assembly,poses,exclude=(),allow=()):
  members={n:v for n,v in d.items() if v[0].get('assembly')==assembly}
  targets={n:v for n,v in d.items() if n not in members and not n.startswith(tuple(exclude))}
  assert members and targets, (lod,assembly)
  test(label,members,targets,poses,allow)
 group('Cylindrical table +/-0.60 m','GrinderTable',[(i*.05,Matrix.Translation((i*.05,0,0))) for i in range(-12,13)],exclude=('Hero_Bed_way',),allow=(('Hero_Workpiece','Hero_Grinding_wheel'),))
 group('Surface table +/-0.275 m','SurfaceTable',[(i*.025,Matrix.Translation((i*.025,0,0))) for i in range(-11,12)],exclude=('Surface_slide_way','Surface_bellows'),allow=(('Surface_workpiece','Surface_wheel'),))
 group('Cylindrical wheel rotation','GrinderWheel',[(a,rotate('X',(-.70,1.25,.299),a)) for a in range(0,360,20)],allow=(('Hero_Grinding_wheel','Hero_Workpiece'),))
 group('Magnetic drum rotation','SeparatorDrum',[(a,rotate('X',(3.3,2.48,-1.60),a)) for a in range(0,360,20)],allow=(('Separator_drum','Separator_scraper'),('Separator_fines','Separator_scraper')))
 members={n:v for n,v in d.items() if n.startswith(('Inspection_lamp','Accent_04_Inspection'))}
 targets={n:v for n,v in d.items() if n.startswith(('Hero_','Surface_','Inspection_','Gauge_','Mist_')) and n not in members and not n.startswith(('Inspection_leg','Inspection_surface_plate'))}
 test('Inspection lamp and full cable route',members,targets,[(0,I)])
 members={n:v for n,v in d.items() if n.startswith(('Cyl_flood','Surface_flood'))}
 targets={n:v for n,v in d.items() if n.startswith(('Hero_','Surface_','Mist_')) and n not in members}
 test('Flood nozzles versus machines',members,targets,[(0,I)])
 members={n:v for n,v in d.items() if n.startswith(('Sludge_powered_feed','Sludge_chute_','Sludge_outlet_','Sludge_hopper'))}
 targets={n:v for n,v in d.items() if n.startswith(('Washer_','Product_out','Port_product','Stillage_','Inspection_','Gauge_','Surface_'))}
 test('Solids route versus furniture and outfeed',members,targets,[(0,I)])
 members={n:v for n,v in d.items() if n.startswith('Product_out')}
 targets={n:v for n,v in d.items() if n.startswith(('Washer_','Hero_','Surface_','Coolant_','Cyl_','Sludge_','Inspection_','Gauge_'))}
 test('Extended outfeed versus machines and services',members,targets,[(0,I)])
result={'asset':'machine_tool_g3','reviewer':'primary assistant; builder self-review','method':'Evaluated saved-mesh BVH surface intersections in all LODs. Discrete sampled poses; not continuous swept motion or containment certification.','checks':checks,'intentional_contacts':['cylindrical grinding wheel/workpiece','surface grinding wheel/workpiece','separator drum/fines against scraper lip','table sliding ways/bellows','inspection lamp attachment to bench'],'motion_scope':'Articulated candidate geometry. Working animation and deforming hoses are not implemented.'}
out.write_text(json.dumps(result,indent=2)+'\n')
if any(c['hits'] for c in checks):raise SystemExit('G3 physical coherence check failed')
