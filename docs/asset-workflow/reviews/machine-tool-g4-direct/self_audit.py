"""Reproducible targeted G4 saved-mesh review; discrete motion, all three LODs."""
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
 d=data(bpy.data.collections['machine_tool_g4_'+lod+'_editable']);fixed={n:tree(v) for n,v in d.items()}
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
 group('Trunnion tilt +/-60 degrees','Trunnion',[(a,rotate('X',(-1.2,1.36,-.30),a)) for a in range(-60,61,5)])
 group('Tool changer half turn','ToolChanger',[(a,rotate('Y',(-2.22,2.03,-.64),a)) for a in range(0,181,10)])
 group('Robot parked clearance','RobotArm',[(0,I)],exclude=('Accent_06_Robot_umbilical',),allow=(('Accent_03_Robot_base','Robot_pedestal'),))
 group('EDM wire assembly rest','WireHead',[(0,I)],allow=(('Wire_cutting_wire','EDM_work_blank'),('Wire_upper_slide','EDM_head_mount'),('Wire_lower_nozzle','EDM_wire_return'),('Wire_upper_slide','EDM_wire_feed')))
 group('Chip chain parked clearance','ChipConveyor',[(0,I)],exclude=('Chip_trough',))
 def static(label,prefix,obstacles,allow=()):
  members={n:v for n,v in d.items() if n.startswith(prefix)}
  targets={n:v for n,v in d.items() if n.startswith(obstacles) and n not in members}
  test(label,members,targets,[(0,I)],allow)
 static('Product conveyor versus cell',('Product_out',),('EDM_','Solids_','Metrology_','Chiller','East_transfer'))
 static('Waste tunnel versus equipment',('Solids_tunnel',),('EDM_','Product_out','Metrology_','Chiller','Hero_CNC','Robot_','Accent_03','Guard_','Pallet_'),allow=(('Solids_tunnel','EDM_residue_boot'),))
 tunnel=next(v for n,v in d.items() if n.split('.')[0]=='Solids_tunnel')
 boot=next(v for n,v in d.items() if n.split('.')[0]=='EDM_residue_boot')
 seam=max(min((v-w).length for w in tunnel[1]) for v in sorted(boot[1],key=lambda v:v.z)[:4])
 assert seam<.001,(lod,'receiving boot/tunnel seam',seam)
 checks.append({'lod':lod,'label':'Receiving boot matches open tunnel boundary','max_seam_m':seam,'tolerance_m':.001,'pairs':4,'hits':[]})
 static('Duct supports versus machines',('Mist_cross_support',),('Hero_CNC_rear','Hero_CNC_side','Hero_CNC_left','Hero_CNC_right','CNC_roof_filter','Chiller','Control_'))
 static('Pallet shuttle parked clearance',('Pallet_shuttle',),('Hero_CNC','CNC_door','EDM_','Pallet_rack','Pallet_fixture','West_handoff','Stock_in','Guard_','Control_'))
 static('Robot cell furniture',('Robot_pedestal','Robot_sole','West_handoff','East_handoff'),('Hero_CNC','CNC_door','EDM_','Pallet_','Guard_','Control_'))
result={'asset':'machine_tool_g4','reviewer':'primary assistant; builder self-review','method':'Evaluated saved-mesh BVH surface crossings across all LODs; sampled poses, not continuous motion or containment certification','checks':checks,'intentional_contacts':['EDM wire/workpiece','EDM upper slide/support','robot base/pedestal mounting face','EDM nozzle/return and slide/feed connections','chip chain inside its trough','flexible umbilical attached to robot','receiving boot/tunnel seam; four matched boundary vertices within 1 mm'],'motion_scope':'Articulated geometry only; no operational cycle or IK proof.'}
out.write_text(json.dumps(result,indent=2)+'\n')
if any(c['hits'] for c in checks):raise SystemExit('G4 selected clearance checks failed')
