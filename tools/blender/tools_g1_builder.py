"""Tools G1: hand-tool crib and treadle sharpening room."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from mechanical_shapes import cylinder,spur_gear
from contract_checks import anchors
from fabricated_ducts import ring
from curved_shapes import smooth
import shared_materials
from vaulted_rooflight import workshop_glass
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/tools-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
iron=next(m for m in bpy.data.materials if m.get('token')=='Local_ForgedIron');steel=next(m for m in bpy.data.materials if m.get('token')=='Local_WorkingSteel');concrete=next(m for m in bpy.data.materials if m.get('token')=='Local_FineConcrete');sheet=next(m for m in bpy.data.materials if m.get('token')=='Local_ReclaimedSheet');wood=bpy.data.materials['Workshop_Timber'];glass=workshop_glass()
leather=shared_materials.material(root,'Local_Leather','workshop');rope=shared_materials.material(root,'Local_FibreRope','workshop');brass=shared_materials.material(root,'Accent_Brass','workshop');paint=shared_materials.material(root,'Shared_BlueShell','workshop')
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def signature(obs):
 return hashlib.sha256(json.dumps([(o.name,[tuple(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def cut(ob,cutter):
 mod=ob.modifiers.new('Real_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
def surface(b,n,v,f,m,curved):
 o=b.mesh(n,v,f,m)
 if curved:smooth(o)
 return o


stone=shared_materials.material(root,"Local_AbrasiveStone","workshop");slate=shared_materials.material(root,"Local_LabSlate","workshop")

def build(lod):
 random.seed(300930);col=bpy.data.collections['mechanical_g1_'+lod+'_editable'];col.name='tools_g1_'+lod+'_editable';b=Build(lod,col,iron,concrete);B=b.box
 b.cyl=lambda n,p,r,length,m=None,axis='y':cylinder(b,n,p,r,length,m or iron,axis)
 for o in list(col.objects):
  if o.get('assembly') not in ['Foundation','RoomShell','Roof'] or o.name.startswith(('Wall_spare_pulley','Spare_pulley_mount')):bpy.data.objects.remove(o,do_unlink=True)
 # Replace only brick infills with individual vertical timber boards, keep frame and doorway.
 masonry=[o for o in col.objects if o.name.startswith(('Rear_brick_','Side_brick_'))]
 for o in masonry:
  lo,hi=bounds(o);b.group=o.get('assembly','RoomShell');axis=0 if hi[0]-lo[0]>hi[2]-lo[2] else 2
  span=hi[axis]-lo[axis];n=max(1,round(span/.19))
  for i in range(n):
   p=[(lo[j]+hi[j])/2 for j in range(3)];sz=[hi[j]-lo[j] for j in range(3)];p[axis]=lo[axis]+span*(i+.5)/n;sz[axis]=span/n-.007
   B('Tools_timber_infill',p,sz,wood)
  bpy.data.objects.remove(o,do_unlink=True)
 protected=list(col.objects);before=signature(protected)
 b.group='Static'
 # Continuous supported issue counter, wholly within the plot.
 for z in [.58,1.93,3.32]:
  for x in [-1.69,-.76]:B('Counter_leg',(x,.63,z),(.11,.66,.11),wood)
  B('Counter_transom',(-1.225,.64,z),(1.05,.10,.10),wood)
 for x in [-1.69,-.76]:B('Counter_stretcher',(x,.49,1.95),(.08,.10,2.85),wood)
 B('Issue_counter',(-1.22,.995,1.95),(1.14,.10,3.05),wood)
 B('Counter_iron_edge',(-1.795,.998,1.95),(.022,.07,3.05),iron)
 # Board and cubbies are anchored to counter rear posts, readable from open side.
 for z in [.52,3.36]:B('Crib_upright',(-.73,1.57,z),(.10,2.54,.10),wood)
 B('Crib_back',(-.695,1.985,1.94),(.055,1.34,2.78),wood)
 for z in [.52,3.36]:B('Crib_frame',(-.745,1.99,z),(.10,1.43,.08),iron)
 for y in [1.30,2.69]:B('Crib_frame',(-.745,y,1.94),(.10,.07,2.85),iron)
 # Three rows of open pigeonholes toward the rear, individual boxed cutting tools.
 for y in [1.38,1.74,2.10,2.46]:B('Pigeonhole_shelf',(-.98,y,1.135),(.52,.045,1.12),wood)
 for z in [.57,.945,1.32,1.695]:B('Pigeonhole_divider',(-.98,1.92,z),(.52,1.08,.035),wood)
 for j in range(3):
  for i in range(3):
   z=.755+i*.375;y=1.422+j*.36
   B('Tool_tray',(-1.00,y,z),(.43,.035,.30),wood)
   for k in range(2 if lod=='far' else 3):
    zz=z-.075+k*.075
    B('Stored_chisel',(-1.025,y+.032,zz),(.28,.018,.028),steel)
    B('Stored_chisel_grip',(-1.18,y+.042,zz),(.095,.04,.045),wood)
 # Hanging hand tools: eyes and real retaining pegs, not loose shapes.
 for i in range(5):
  z=1.98+i*.255
  b.cyl('Tool_retaining_peg',(-.775,2.38,z),.016,.14,iron,axis='x')
  ring(b,surface,'Tool_hanging_eye',(-.81,2.38,z),(1,0,0),.022,.038,.028,iron)
  if i in [0,3]:
   B('Hammer_handle',(-.81,2.12,z),(.045,.47,.055),wood)
   B('Hammer_head',(-.81,1.89,z),(.105,.09,.22),steel)
  elif i in [1,4]:
   B('File_grip',(-.81,2.24,z),(.058,.21,.065),wood)
   B('File_blade',(-.81,1.99,z),(.026,.34,.042),steel)
  else:
   B('Spanner_shank',(-.81,2.13,z),(.035,.44,.04),steel)
   # Open-ended fork rather than a featureless solid disk.
   for zz in [z-.054,z+.054]:B('Spanner_jaw',(-.81,1.91,zz),(.04,.11,.035),steel)
   B('Spanner_bridge',(-.81,1.985,z),(.04,.05,.135),steel)
 # Return tray and tally slate sit on counter, away from hanging tool sweep.
 B('Return_tray_base',(-1.36,1.073,2.62),(.48,.035,.55),wood)
 for z in [2.35,2.89]:B('Return_tray_end',(-1.36,1.14,z),(.48,.12,.025),wood)
 for x in [-1.59,-1.13]:B('Return_tray_side',(x,1.14,2.62),(.025,.12,.55),wood)
 B('Tally_slate',(-1.40,1.062,1.82),(.43,.027,.40),slate)
 if lod!='far':
  for z in [1.71,1.80,1.89]:
   for x in [-1.52,-1.45,-1.38]:B('Chalk_tally',(x,1.078,z),(.009,.004,.055),stone)
 # Under-counter drawers make the room read as tool storage at exterior zoom.
 B('Tool_chest',(-1.22,.635,1.23),(.84,.53,1.23),wood)
 for z in [.84,1.23,1.62]:
  for y in [.48,.66,.84]:
   B('Drawer_front',(-1.657,y,z),(.035,.16,.36),wood)
   b.tube('Drawer_pull',[(-1.68,y,z-.06),(-1.715,y,z-.06),(-1.715,y,z+.06),(-1.68,y,z+.06)],.012,iron)
 # Right bench stops before the independent grindstone station.
 for x in [.81,1.63]:
  for z in [.58,1.88]:B('Fitting_bench_leg',(x,.66,z),(.12,.72,.12),wood)
  B('Bench_lower_rail',(x,.54,1.23),(.10,.11,1.42),wood)
 B('Fitting_bench_top',(1.22,1.07,1.23),(1.05,.10,1.54),wood)
 for z in [.58,1.88]:B('Bench_crossrail',(1.22,.94,z),(.91,.10,.12),wood)
 # Bench vice clamped through a base plate; jaw opening visible.
 B('Vice_base',(.92,1.15,1.61),(.39,.06,.35),iron)
 B('Vice_body',(.93,1.255,1.61),(.22,.15,.27),iron)
 for x in [.72,1.10]:
  B('Vice_jaw',(x,1.35,1.61),(.065,.13,.34),iron)
  B('Vice_jaw_face',(x+(.035 if x<.9 else -.035),1.375,1.61),(.008,.08,.30),steel)
 b.cyl('Vice_screw',(.93,1.26,1.61),.025,.54,steel,axis='x')
 b.cyl('Vice_hub',(.64,1.26,1.61),.038,.08,iron,axis='x')
 b.cyl('Vice_handle',(.605,1.26,1.61),.014,.30,steel)
 for y in [1.11,1.41]:b.cyl('Vice_handle_knob',(.605,y,1.61),.023,.027,iron)
 # Handsaw stored flat on bench: broad tapered blade and closed timber handle.
 b.mesh('Hand_saw_blade',[(.93,1.125,.80),(1.58,1.125,.69),(1.58,1.125,.90),(.93,1.125,.85),(.93,1.136,.80),(1.58,1.136,.69),(1.58,1.136,.90),(.93,1.136,.85)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],steel)
 ring(b,surface,'Saw_handle',(.865,1.145,.825),(0,1,0),.053,.091,.043,wood)
 B('Saw_tang',(.951,1.135,.825),(.09,.025,.05),steel)
 if lod!='far':
  for j in range(12):
   x=.99+j*.046;z=.85+(x-.93)*(.05/.65)
   b.mesh('Saw_tooth',[(x,1.125,z),(x+.017,1.125,z+.026),(x+.035,1.125,z),(x,1.136,z),(x+.017,1.136,z+.026),(x+.035,1.136,z)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],steel)
 # Carpenter's square rests on bench, material joints are intentional.
 B('Square_stock',(1.36,1.145,1.17),(.30,.05,.055),wood)
 B('Square_blade',(1.50,1.135,1.32),(.025,.025,.35),steel)
 # Treadle grindstone. Wheel is supported on a continuous axle with two bearings.
 gx=1.19;gy=1.39;gz=2.72
 for x in [.79,1.59]:
  for z in [2.37,3.07]:
   b.beam('Grinder_leg',(x,.32,z),(x,1.34,gz),.09,wood)
   B('Grinder_foot',(x,.335,z),(.17,.07,.18),iron)
  B('Grinder_long_sill',(x,.43,gz),(.09,.09,.79),wood)
  ring(b,surface,'Grinder_bearing',(x,gy,gz),(1,0,0),.035,.074,.10,iron)
 for z in [2.38,3.06]:B('Grinder_cross_sill',(gx,.48,z),(.87,.075,.075),wood)
 b.group='Grindstone'
 b.cyl('Grinding_axle',(1.24,gy,gz),.031,1.12,steel,axis='x')
 ring(b,surface,'Natural_grindstone',(gx,gy,gz),(1,0,0),.034,.36,.20,stone,minimum_segments={"near":48,"medium":32,"far":16}[lod])
 for x in [1.072,1.308]:ring(b,surface,'Stone_clamp',(x,gy,gz),(1,0,0),.032,.095,.035,iron)
 # Crank lies beyond right support. Rest position has a 120mm throw.
 b.beam('Crank_web',(1.70,gy,gz),(1.70,gy-.07,gz+.10),.035,iron)
 b.cyl('Crank_pin',(1.725,gy-.07,gz+.10),.017,.08,steel,axis='x')
 b.group='Treadle'
 b.beam('Treadle_board',(1.36,.47,2.36),(1.36,.58,3.38),.30,wood,depth=.05)
 b.cyl('Treadle_pivot',(1.36,.47,2.36),.022,.54,iron,axis='x')
 for x in [1.12,1.60]:B('Pedal_pivot_bracket',(x,.405,2.36),(.065,.18,.09),iron)
 # Outboard rod clears wheel, leg and pedal; pin at pedal end transmits the load.
 b.cyl('Pedal_cross_pin',(1.545,.57,3.28),.017,.42,steel,axis='x')
 b.beam('Treadle_pitman',(1.74,gy-.07,gz+.10),(1.74,.57,3.28),.033,iron)
 for y,z in [(gy-.07,gz+.10),(.57,3.28)]:ring(b,surface,'Pitman_eye',(1.74,y,z),(1,0,0),.019,.035,.028,iron)
 b.group='Static'
 # Front tool rest and catch tray, both mounted on stand; stone remains clear.
 for x in [1.01,1.37]:b.beam('Rest_bracket',(x,.48,3.06),(x,1.35,3.105),.035,iron)
 B('Sharpening_rest',(gx,1.35,3.15),(.44,.03,.11),steel)
 B('Grinding_catch_tray',(gx,.925,gz),(.49,.025,.65),iron)
 for x in [.96,1.42]:B('Catch_tray_lip',(x,.965,gz),(.025,.08,.65),iron)
 for x in [.79,1.59]:b.beam('Tray_support',(x,1.02,gz),(gx,.91,gz),.035,iron)
 # Exterior tool board on the parked left front door: peg-supported tools face +Z.
 # Back spacers bolt into the door, all details remain inside the 4m plot.
 b.group='RoomShell'
 for x in [-1.66,-1.10]:
  for y in [1.46,2.38]:
   B('Front_rack_spacer',(x,y,3.880),(.065,.065,.064),iron)
 B('Front_rack_board',(-1.38,1.93,3.922),(.70,1.02,.024),wood)
 for y in [1.45,2.41]:B('Front_rack_binding',(-1.38,y,3.939),(.72,.035,.01),iron)
 for x in [-1.62,-1.38,-1.14]:
  b.cyl('Front_rack_peg',(x,2.30,3.962),.011,.074,iron,axis='z')
  b.cyl('Front_rack_peg_stop',(x,2.30,3.993),.019,.012,iron,axis='z')
  ring(b,surface,'Front_tool_eye',(x,2.292,3.966),(0,0,1),.019,.035,.021,iron)
 # Carpenter's hammer, large file and open-jaw spanner, with legible silhouettes.
 B('Front_tool_hammer_handle',(-1.62,1.98,3.966),(.043,.58,.036),wood)
 B('Front_tool_hammer_head',(-1.62,1.70,3.966),(.195,.085,.040),steel)
 B('Front_tool_file_grip',(-1.38,2.18,3.966),(.059,.19,.042),wood)
 B('Front_tool_file_tang',(-1.38,2.062,3.966),(.028,.065,.025),steel)
 B('Front_tool_file_blade',(-1.38,1.84,3.966),(.060,.43,.023),steel)
 B('Front_tool_spanner_shank',(-1.14,1.995,3.966),(.037,.55,.033),steel)
 B('Front_tool_spanner_bridge',(-1.14,1.73,3.966),(.145,.058,.034),steel)
 for x in [-1.20,-1.08]:B('Front_tool_spanner_jaw',(x,1.668,3.966),(.034,.11,.034),steel)
 b.group='Static'
 assert signature(protected)==before,'Retained shell/foundation changed'
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Retained foundation, frame, roof and doorway unchanged. Brick infills replaced by timber boards before protected baseline; no new masonry.'}

def check(b):
 obs=list(b.col.objects);errors=[];count=0
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 trees={o.name:tree(o) for o in obs}
 for o in obs:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>3.601:errors.append(o.name+' outside envelope')
  if o.get('assembly')!='Foundation' and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering')
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for p in obs:
    if o==p or not p.name.startswith(barriers):continue
    count+=1
    if trees[o.name].overlap(trees[p.name]):errors.append(o.name+' intersects '+p.name)
 collision(('Natural_grindstone','Stone_clamp'),('Grinder_leg','Grinder_bearing','Sharpening_rest','Grinding_catch','Rest_bracket','Treadle_','Tray_support'))
 collision(('Treadle_pitman',),('Grinder_leg','Grinder_bearing','Timber_','Side_','Grinding_catch'))
 collision(('File_blade','Hammer_head','Spanner_shank'),('Issue_counter','Pigeonhole_','Return_tray'))
 collision(('Fitting_bench_top','Grinder_leg'),('Tools_timber_infill','Timber_post'))
 collision(('Front_tool_',),('Front_rack_board','Front_rack_binding','Open_front_door_leaf','Door_diagonal_brace','Door_iron_strap'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD bounds/aisle/UV/weathering; grindstone/support, treadle/stand, tool/storage and bench/shell clearances. Static idle geometry only.'}

metrics={};checks={};guards={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,guards[lod]=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly','Static')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime);bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_tools.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Tools_G1_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_tools.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('TOOLS_G1_BUILD_COMPLETE',json.dumps(metrics))
