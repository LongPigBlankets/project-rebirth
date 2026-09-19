"""G2 evaluated-mesh self-review: discrete motion and complete belt-guard pairs."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);dg=bpy.context.evaluated_depsgraph_get();I=Matrix.Identity(4)
def data(col):
 result={}
 for o in col.objects:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();result[o.name]=(o,v,f)
 return result
def tree(d,mat=I):return BVHTree.FromPolygons([mat@v for v in d[1]],d[2],epsilon=1e-7)
near=data(bpy.data.collections['machine_tool_g2_near_editable']);fixed={n:tree(d) for n,d in near.items()}
def check(label,group,prefixes,poses,exclude=()):
 moving={n:d for n,d in near.items() if d[0].get('assembly')==group};targets={n:d for n,d in near.items() if n.startswith(tuple(prefixes)) and n not in moving and not n.startswith(tuple(exclude))};assert moving and targets
 hits=[]
 for phase,mat in poses:
  for n,d in moving.items():
   t=tree(d,mat)
   for name,target in targets.items():
    if n.startswith('Hero_Mill_workpiece') and name.startswith(('Hero_Cutter_core','Hero_Cutter_tooth')):continue
    count=len(t.overlap(fixed[name]))
    if count:hits.append({'phase':phase,'moving':n,'obstacle':name,'face_pairs':count})
 return {'label':label,'moving':len(moving),'targets':len(targets),'samples':len(poses),'hits':hits}
def rotate(axis,p,a):
 p=Vector((p[0],-p[2],p[1]));return Matrix.Translation(p)@Matrix.Rotation(math.radians(a),4,axis)@Matrix.Translation(-p)
checks=[check('Mill table 0.90 m travel','MillTable',['Hero_','Mill_','Coolant_','Pump_','Shaper_','Lamp_','Chip_'],[(i*.05,Matrix.Translation((i*.05,0,0))) for i in range(-9,10)],exclude=['Hero_Table_feed_screw','Hero_Table_way','Hero_Saddle','Hero_Knee','Hero_Mill_plinth','Hero_Mill_sole','Hero_Column_vertical_way']),
 check('Shaper ram 0.45 m stroke','ShaperRam',['Shaper_','Lamp_Shaper','Vice_bench','Chip_','Product_out'],[(i*.025,Matrix.Translation((i*.025,0,0))) for i in range(-9,10)],exclude=['Shaper_workpiece']),
 check('Mill arbor rotation','MillArbor',['Hero_Arbor_bearing','Hero_Arbor_yoke','Hero_Yoke_neck','Hero_Mill_column','Mill_cutter_guard','Mill_guard_stay','Mill_flood'],[(a,rotate('X',(-.65,1.7375,.30),a)) for a in range(0,360,20)]),
 check('Line shaft rotation','LineShaft',['Line_bearing','Line_cast_post','Power_bevel','Mill_upper_upper_hood','Shaper_upper_upper_hood'],[(a,rotate('X',(0,3.3,-2.12),a)) for a in range(0,360,20)]),
 check('Parked-height jib restricted sector 20-160 deg','JibArm',['Line_','Mill_','Shaper_','Hero_','Jib_post','Jib_collar','Arbor_rack','Lamp_','Power_'],[(a,rotate('Z',(.25,4.05,-1.62),-(a-math.degrees(math.atan2(.543,.84))))) for a in range(20,161,10)])]
# Independent trolley translation along the parked beam; wheel/flange rolling contact is intentional.
v=Vector((.84,-.543,0)).normalized();members={n:d for n,d in near.items() if n.startswith(('Jib_trolley','Jib_chain_block','Jib_load_chain','Jib_hook'))};targets={n:d for n,d in near.items() if n.startswith(('Jib_stop','Jib_I_web','Jib_stay','Jib_post','Jib_collar'))};hits=[]
for radius in [.50+i*(3.34-.50)/20 for i in range(21)]:
 mat=Matrix.Translation(v*(radius-2.64))
 for name,d in members.items():
  t=tree(d,mat)
  for obstacle in targets:
   count=len(t.overlap(fixed[obstacle]))
   if count:hits.append({'phase':radius,'moving':name,'obstacle':obstacle,'face_pairs':count})
checks.append({'label':'Unloaded trolley 0.50-3.34 m along parked beam','moving':len(members),'targets':len(targets),'samples':21,'hits':hits})
belts=[]
for lod in ('near','medium','far'):
 d=data(bpy.data.collections['machine_tool_g2_'+lod+'_editable']);b={n:x for n,x in d.items() if n.startswith(('Mill_upper_belt','Mill_lower_belt','Shaper_upper_belt','Shaper_lower_belt'))};g={n:x for n,x in d.items() if ('_hood' in n or '_back_guard' in n or '_counter_post' in n) and n not in b};assert len(b)==4 and len(g)>8
 gt={n:tree(x) for n,x in g.items()}
 for n,x in b.items():
  t=tree(x)
  for name,tt in gt.items():belts.append({'lod':lod,'belt':n,'guard':name,'face_pairs':len(t.overlap(tt))})
# Lamp poles, shades and full supply cables against the static/moving machinery.
# The short external mount bracket is intentional attachment, not a lamp-path exemption.
lamps=[]
for lod in ('near','medium','far'):
 d=data(bpy.data.collections['machine_tool_g2_'+lod+'_editable'])
 sources={n:x for n,x in d.items() if n.startswith(('Lamp_','Accent_02_')) and not n.startswith(('Lamp_Mill_mount','Lamp_Shaper_mount'))}
 targets={n:x for n,x in d.items() if n.startswith(('Hero_','Mill_','Shaper_','Vice_bench','Jib_','Line_','Power_'))}
 tt={n:tree(x) for n,x in targets.items()}
 for n,x in sources.items():
  t=tree(x)
  for name,target in tt.items():
   # Shaper cable terminates on the rear cast body; this is its supply attachment.
   if n.startswith('Accent_02_Shaper_supply') and name.startswith('Shaper_cast_body'):continue
   count=len(t.overlap(target))
   lamps.append({'lod':lod,'lamp':n,'obstacle':name,'face_pairs':count})
result={'reviewer':'primary assistant, also builder; self-review','method':'BVH surface intersections in evaluated saved meshes; no continuous sweep or containment proof','checks':checks,'belt_guard_pairs':belts,'lamp_machine_pair_count':len(lamps),'lamp_machine_checks_by_lod':{lod:sum(r['lod']==lod for r in lamps) for lod in ('near','medium','far')},'lamp_machine_hits':[r for r in lamps if r['face_pairs']],'intentional_contacts_excluded':['milling cutter/workpiece','shaper tool/workpiece','table sliding guides and feedscrew','belt/pulley contact'],'jib_scope':'Raised parked hook, unloaded; trolley travel and payload handling need separate runtime animation validation','pick_radii_m':{n:round(math.hypot(x-.25,z+1.62),3) for n,x,z in [('infeed',-2.55,0),('mill',-.65,.3),('shaper',2.69,.62)]}}
out.write_text(json.dumps(result,indent=2)+'\n')
for c in checks:print(c['label'],len(c['hits']),sorted(set((h['moving'],h['obstacle']) for h in c['hits'])))
print('LAMP_HITS',[r for r in lamps if r['face_pairs']]);print('BELT_HITS',[r for r in belts if r['face_pairs']]);print('JIB_PICK_RADII',result['pick_radii_m'])

if any(c['hits'] for c in checks) or any(r['face_pairs'] for r in belts+lamps):
 raise SystemExit('G2 physical coherence check failed')
