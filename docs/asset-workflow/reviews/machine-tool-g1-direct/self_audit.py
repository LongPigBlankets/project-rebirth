"""Targeted sampled mesh self-review; not continuous collision or runtime animation proof."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
col=bpy.data.collections['machine_tool_g1_near_editable']
obs=[o for o in col.objects if o.type=='MESH'];dg=bpy.context.evaluated_depsgraph_get()
meshes={}
for o in obs:
 e=o.evaluated_get(dg);m=e.to_mesh();meshes[o.name]=([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
def bvh(o,mat):
 v,f=meshes[o.name];return BVHTree.FromPolygons([mat@p for p in v],f,epsilon=1e-6)
I=Matrix.Identity(4);fixed={o.name:bvh(o,I) for o in obs}
def check(label,assembly,targets,transforms):
 moving=[o for o in obs if o.get('assembly')==assembly]
 static=[o for o in obs if o.name.startswith(tuple(targets)) and o not in moving]
 assert moving and static,(label,len(moving),len(static))
 hits=[]
 for phase,mat in transforms:
  for a in moving:
   ba=bvh(a,mat)
   for b in static:
    n=len(ba.overlap(fixed[b.name]))
    if n:hits.append({'phase':phase,'moving':a.name,'static':b.name,'face_pairs':n})
 return {'check':label,'moving_meshes':len(moving),'target_meshes':len(static),'samples':len(transforms),'surface_intersections':hits}
def rot(pivot,angle):
 p=Vector((pivot[0],-pivot[2],pivot[1]));return Matrix.Translation(p)@Matrix.Rotation(math.radians(angle),4,'X')@Matrix.Translation(-p)
checks=[]
checks.append(check('Saddle 1.20 m travel','LatheSaddle',['Hero_Headstock','Hero_Tailstock','Hero_Chuck','Hero_Faceplate','Hero_Bed','Hero_Way','Suds_tank','Drill_','Chip_hopper','Hero_Leadscrew'],[(round(i*.05,2),Matrix.Translation((i*.05,0,0))) for i in range(-12,13)]))
checks.append(check('Drill 0.12 m downfeed','DrillSpindle',['Drill_table','Drill_vice','Drill_column','Drill_head_bridge','Drill_quill_housing','Drill_bevel'],[(i*.02,Matrix.Translation((0,0,-i*.02))) for i in range(7)]))
checks.append(check('Lathe spindle rotation','LatheSpindle',['Hero_Headstock','Hero_Spindle_bearing','Hero_Tailstock_barrel_housing','Hero_Bed','Hero_Way'],[(a,rot((-1.9,1.125,.35),a)) for a in range(0,360,30)]))
checks.append(check('Overhead shaft rotation','LineShaft',['Shaft_bearing','Shaft_hood','Shaft_curved_hood','Shaft_post','Shaft_cast_post','Riser_'],[(a,rot((0,3.30,-.80),a)) for a in range(0,360,30)]))
# Named critical stationary pairs are reported separately.
pairs=[]
for ap,bp in [('Hero_Leadscrew','Lathe_chip_tray'),('Drill_quill','Drill_head_bridge'),('Drill_drive_countershaft','Drill_column'),('Grindstone_wheel','Grindstone_trough')]:
 aa=[o for o in obs if (o.name==ap if ap=='Drill_quill' else o.name.startswith(ap))];bb=[o for o in obs if o.name.startswith(bp)]
 pairs.append({'a':ap,'b':bp,'a_meshes':len(aa),'b_meshes':len(bb),'face_pairs':sum(len(fixed[a.name].overlap(fixed[b.name])) for a in aa for b in bb)})
result={'reviewer':'primary assistant, also the builder; self-review only','method':'evaluated mesh BVH surface intersections at discrete poses; containment/continuous motion not proven','intentional_contacts_excluded':['cutter/workpiece','bit/workpiece','belts/pulleys','spindle/live centre','flexible coolant hose motion requires animation work'],'checks':checks,'static_pairs':pairs,'object_names':[o.name for o in obs]}
out=Path(sys.argv[sys.argv.index('--')+1]);out.write_text(json.dumps(result,indent=2));print('SELF_AUDIT',out, 'collision_hits',sum(len(c['surface_intersections']) for c in checks))
