"""Owner-requested 10x10m G1 layout; rotated charging lift, shared finishes."""
from pathlib import Path
import sys,hashlib
project=sys.argv[sys.argv.index('--project')+1]
src=Path(project,'tools/blender/blast_furnace_builder.py').read_text().split("\nexport_asset('basic_blast_furnace'")[0]
# Rotate the whole lift and receiving/scaffold assembly, including its mating socket.
src=src.replace("cutter=b.volume('Temporary_direct_lift_socket',points", "points=[square_point(p) for p in points]\n    cutter=b.volume('Temporary_direct_lift_socket',points")
src=src.replace('    enclosed_lift(b)\n','    enclosed_lift(b)\n    bpy.context.view_layer.update()\n    from mathutils import Matrix\n    for ob in b.col.objects:\n        if ob.name.startswith(\'Lift_\'):ob.matrix_world=Matrix.Rotation(math.radians(30),4,\'Z\')@ob.matrix_world\n')
src=src.replace('ob.location.x+=2.0','ob.location.x+=.95').replace("(4,0),(1,0),.55","(4.05,0),(1,0),.55").replace('(3.53,','(3.58,').replace('(3.55,1.05,0)','(3.60,1.05,0)')
def square_point(p):
 import math
 x,y,z=p;c=math.cos(math.pi/6);s=math.sin(math.pi/6);return (c*x+s*z,y,-s*x+c*z)
exec(compile(src,'square_furnace_geometry','exec'))
import industrial_finishes as finishes
from chamber_gasholder_finishes import digest_geometry,corner_signature
from furnace_finishes import role
ROOT=Path(project);OUT=Path(a.output);assert not (OUT/'furnace_g1.blend').exists()
checks=[];metrics={};guards={};cols=[]
for lod in ['near','medium','far']:
 random.seed(925);b=Build(lod);furnace(b);cols.append(b.col);bpy.context.view_layer.update()
 obs=list(b.col.objects);before=digest_geometry(obs);protected=[]
 def choose(o,m):
  if o.name.startswith(('Lift_foundation','Lift_intake_plinth')):return 'FineConcrete'
  return role('basic_blast_furnace',o,m)
 for ob in obs:
  for f in ob.data.polygons:
   if choose(ob,ob.data.materials[f.material_index]) is None:protected.append((ob,f.index,corner_signature(ob,f)))
 changed=finishes.apply(obs,ROOT,lambda n:finishes.material(ROOT,n,'power','furnace',2),choose,uv_scale=lambda o,m,n:1 if n=='FineConcrete' else 3,weathering_retention=.65)
 assert digest_geometry(obs)==before
 for ob,i,state in protected:assert corner_signature(ob,ob.data.polygons[i])==state
 guards[lod]={'protected_faces':len(protected),'changed_faces':changed,'material_pass_geometry_unchanged':True}
 # Recheck the rotated lift against standing decks/rails, using triangle intersections.
 from mathutils.bvhtree import BVHTree
 def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons])
 lifts=[o for o in obs if o.name.startswith('Lift_')];deck=[o for o in obs if o.name.startswith(('Service_walkway','Rear_walkway','Guardrail','Side_guardrail','Rear_guardrail','Platform_'))]
 for x in lifts:
  for y in deck:assert not tree(x).overlap(tree(y)),(lod,x.name,y.name,'rotated lift clearance')
 checks.append('Rotated lift clear of deck/rail/support triangles '+lod)
 for ob in obs:
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co;assert abs(p.x)<=5.001 and abs(p.y)<=5.001 and -.001<=p.z<=9,(lod,ob.name,tuple(p))
markers={'Port_air':(5,1.05,0),'TapOutlet':(.95,.28,2.85),'ChargingThroat':(.95,7.19+TOP_RISE,0),'ExhaustTakeoff':(1.97,EXHAUST_Y,0),'ExhaustSideOutlet':(2.65,EXHAUST_Y,0),'ExhaustReturn':(4.53,1.43,0)}
for name,p in {'LiftDischarge':(lift_x(LIFT_TOP),LIFT_TOP,0),'LiftAxisBase':(lift_x(.77),.77,0),'LiftAxisMid':(lift_x(3.30),3.30,0),'ReceivingBin':(lift_x(.77),1.28,1.15)}.items():
 q=square_point(p);markers[name]=(q[0]+.95,q[1],q[2])
PIVOTS={};CHECKS=checks;GRADE=1;TL=2;FOOTPRINT=[10,10];HEIGHT=9;guards=guards
exec(compile((ROOT/'tools/blender/furnace_export.py').read_text(),'furnace_export','exec'))
