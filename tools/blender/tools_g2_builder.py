"""Tools G2: steel tool crib, guarded sharpening and precision fitting."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from mechanical_shapes import cylinder,spur_gear
from contract_checks import anchors
from fabricated_ducts import ring
from curved_shapes import smooth
from vaulted_rooflight import build as rooflight,workshop_glass
from pipe_shapes import rounded_path
import shared_materials
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/tools-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
mats={n:shared_materials.material(root,'Local_'+n,'workshop') for n in ['FineConcrete','SatinSteel','PolishedMetal','DarkAlloy','SheetGrey','CleanEnamel','NeutralEnamel']}
concrete=mats['FineConcrete'];steel=mats['SatinSteel'];polish=mats['PolishedMetal'];dark=mats['DarkAlloy'];sheet=mats['SheetGrey'];paint=mats['CleanEnamel'];enamel=mats['NeutralEnamel'];glass=workshop_glass()
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def signature(obs):
 return hashlib.sha256(json.dumps([(o.name,[tuple(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def surface(b,n,v,f,m,curved):
 o=b.mesh(n,v,f,m)
 if curved:smooth(o)
 return o

stone=shared_materials.material(root,"Local_AbrasiveStone","workshop");slate=shared_materials.material(root,"Local_LabSlate","workshop")

def wheel_guard(b,name,x,y,z):
 n={'near':36,'medium':24,'far':16}[b.lod];verts=[]
 # inner left, outer left, outer right, inner right: closed channel around wheel.
 profile=[(-.052,.230),(-.065,.035),(-.077,.035),(-.077,.256),(.077,.256),(.077,.035),(.065,.035),(.052,.230)]
 for off,r in profile:
  for k in range(n+1):
   t=math.radians(135+270*k/n);verts.append((x+off,y+r*math.cos(t),z+r*math.sin(t)))
 faces=[];stride=n+1
 for j in range(len(profile)):
  jj=(j+1)%len(profile)
  for k in range(n):faces.append((j*stride+k,j*stride+k+1,jj*stride+k+1,jj*stride+k))
 faces+=[tuple(j*stride for j in reversed(range(len(profile)))),tuple(j*stride+n for j in range(len(profile)))]
 return surface(b,name,verts,faces,paint,True)
def build(lod):
 random.seed(290929);col=bpy.data.collections['tools_g1_'+lod+'_editable'];col.name='tools_g2_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 b.cyl=lambda n,p,r,length,m=None,axis='y':cylinder(b,n,p,r,length,m or steel,axis)
 protected=[o for o in col.objects if o.get('assembly')=='Foundation'];before=signature(protected)
 for o in list(col.objects):
  if o not in protected:bpy.data.objects.remove(o,do_unlink=True)
 # Modern independent steel shell. Entire test-rig side stays open.
 b.group='RoomShell'
 for x in [-1.86,1.86]:
  for z in [.18,3.78]:
   B('Portal_foot',(x,.34,z),(.24,.08,.24),steel)
   B('Portal_column',(x,1.72,z),(.14,2.76,.14),dark)
   b.beam('Portal_knee',(x,2.62,z),(x,3.08,z+(.40 if z<2 else -.40)),.07,steel)
  B('Portal_eave',(x,3.10,1.98),(.16,.18,3.80),dark)
 for z in [.18,3.78]:B('Portal_crossbeam',(0,3.10,z),(3.74,.18,.16),dark)
 # Right side insulated panels and ribbon windows, framed individually.
 for z in [.80,1.98,3.16]:
  B('Wall_lower_panel',(1.87,1.12,z),(.08,1.52,1.12),enamel)
  B('Wall_window',(1.87,2.29,z),(.025,.72,1.12),glass)
  B('Wall_upper_panel',(1.87,2.84,z),(.08,.30,1.12),sheet)
  for y in [1.90,2.68]:B('Wall_window_rail',(1.85,y,z),(.10,.045,1.12),steel)
  B('Wall_mullion',(1.85,1.68,z+.58),(.10,2.62,.04),steel)
 # Real rear doorway and open front service entry, fixed to G1 dimensions.
 for x in [-1.42,1.42]:
  B('Rear_panel',(x,1.70,.12),(.94,2.78,.08),sheet)
  B('Front_door_leaf',(x,1.57,3.83),(.80,2.44,.065),sheet)
  B('Front_door_inset',(x,1.52,3.87),(.66,1.86,.018),enamel)
  B('Door_handle',(x+(.27 if x<0 else -.27),1.42,3.92),(.026,.22,.03),polish)
 for x in [-.87,.87]:B('Rear_door_jamb',(x,1.49,.10),(.14,2.38,.16),dark)
 B('Rear_header',(0,2.81,.12),(1.60,.52,.10),sheet)
 B('Front_slider_track',(0,2.85,3.88),(3.72,.07,.06),steel)
 B('Category_header',(0,3.04,3.90),(3.72,.21,.07),paint)
 # Split roof deck leaves an actual central rooflight opening.
 b.group='Roof'
 for z in [.53,3.41]:B('Roof_deck_end',(0,3.22,z),(3.94,.09,.98),sheet)
 for x in [-1.66,1.66]:B('Roof_deck_side',(x,3.22,1.97),(.62,.09,1.90),sheet)
 # Curved light spans x; aperture z1.02..2.92, x-1.35..1.35.
 rooflight(b,-1.35,1.35,1.97,.95,.14,3.265,0,steel,glass)
 for x in [-1.95,1.95]:B('Roof_edge',(x,3.27,1.97),(.05,.13,3.94),dark)
 for z in [.03,3.91]:B('Roof_edge',(0,3.27,z),(3.86,.13,.05),dark)
 for x in [-1.56,1.56]:
  for z in [.55,3.39]:B('Roof_seam',(x,3.28,z),(.024,.04,.95),steel)
 # Left steel tool counter and cabinets; flush drawers face the open side.
 b.group='Static'
 for z in [.94,2.98]:
  for x in [-1.63,-.80]:B('Crib_foot',(x,.34,z),(.10,.08,.10),dark)
  B('Crib_cabinet',(-1.22,.71,z),(.95,.67,.89),sheet)
  for i,y in enumerate([.46,.64,.82,1.00]):
   B('Crib_drawer',(-1.708,y,z),(.028,.153,.81),paint if i==3 else enamel)
   B('Crib_drawer_handle',(-1.743,y+.02,z),(.042,.03,.34),steel)
   if lod!='far':B('Crib_label',(-1.727,y-.035,z),(.014,.033,.13),steel)
 B('Crib_rear_rail',(-.76,.78,1.96),(.065,.22,2.86),dark)
 B('Steel_issue_counter',(-1.22,1.10,1.96),(1.13,.09,3.10),steel)
 for z in [.51,3.40]:B('Toolboard_upright',(-.72,1.62,z),(.07,2.53,.07),dark)
 B('Toolboard_back',(-.73,2.08,1.96),(.045,1.18,2.80),sheet)
 for y in [1.48,2.68]:B('Toolboard_binding',(-.765,y,1.96),(.035,.055,2.87),steel)
 # Open cutter bins: raised front lip and label, contents supported on actual trays.
 for row,y in enumerate([1.54,1.89,2.24]):
  for z in [.77,1.14,1.51]:
   B('Cutter_bin_floor',(-1.01,y,z),(.46,.025,.33),sheet)
   B('Cutter_bin_front',(-1.235,y+.075,z),(.022,.15,.33),paint if row==0 else enamel)
   B('Cutter_bin_label',(-1.25,y+.075,z),(.010,.043,.15),steel)
   for zz in [z-.158,z+.158]:B('Cutter_bin_side',(-1.01,y+.105,zz),(.46,.21,.016),sheet)
   for k in range(2 if lod=='far' else 3):
    zz=z-.08+k*.08;b.cyl('Stored_cutter',(-1.015,y+.045,zz),.028,.28,polish,axis='x')
 # Hanging spanners have supported eye ends and open jaws.
 for i in range(5):
  z=1.97+i*.26
  b.cyl('Board_tool_peg',(-.79,2.48,z),.013,.10,dark,axis='x')
  ring(b,surface,'Board_tool_eye',(-.814,2.473,z),(1,0,0),.020,.038,.025,polish)
  length=.41+i*.035
  B('Board_spanner_shank',(-.814,2.46-length/2,z),(.03,length,.038),polish)
  y=2.46-length
  B('Board_spanner_bridge',(-.814,y,z),(.035,.05,.135),polish)
  for zz in [z-.053,z+.053]:B('Board_spanner_jaw',(-.814,y-.065,zz),(.035,.10,.03),polish)
 # Steel issue/return trays rest on counter with low lips.
 for z in [1.92,2.67]:
  B('Parts_tray_base',(-1.31,1.159,z),(.53,.025,.53),dark)
  for zz in [z-.255,z+.255]:B('Parts_tray_end',(-1.31,1.195,zz),(.53,.075,.02),sheet)
  for x in [-1.565,-1.055]:B('Parts_tray_side',(x,1.195,z),(.02,.075,.53),sheet)
 # Right supported workbench, drawers facing clear central aisle.
 for z in [.87,2.95]:
  for x in [.82,1.64]:B('Bench_foot',(x,.34,z),(.11,.08,.11),dark)
  B('Bench_cabinet',(1.23,.71,z),(.97,.67,.89),sheet)
  for y in [.47,.71,.95]:
   B('Bench_drawer',(.735,y,z),(.03,.20,.81),enamel)
   B('Bench_pull',(.70,y+.03,z),(.04,.032,.32),steel)
 B('Bench_back_rail',(1.68,.78,1.96),(.07,.22,2.95),dark)
 B('Bench_worktop',(1.23,1.10,1.96),(1.10,.09,3.10),steel)
 # Conventional motor grinder, self-contained visual equipment, no invented power port.
 gy=1.56;gz=2.83
 B('Grinder_base',(1.23,1.19,gz),(.66,.09,.43),dark)
 for x in [1.07,1.39]:B('Motor_foot',(x,1.30,gz),(.10,.18,.29),steel)
 b.cyl('Grinder_motor',(1.23,gy,gz),.17,.40,enamel,axis='x')
 for x in [1.01,1.45]:b.cyl('Motor_endbell',(x,gy,gz),.155,.075,dark,axis='x')
 for j in range(7 if lod!='far' else 4):
  x=1.06+j*(.34/(6 if lod!='far' else 3))
  ring(b,surface,'Motor_cooling_fin',(x,gy,gz),(1,0,0),.167,.185,.016,steel,minimum_segments={"near":32,"medium":24,"far":16}[lod])
 B('Motor_switch_box',(1.23,1.305,3.03),(.22,.115,.09),dark)
 b.cyl('Start_button',(1.17,1.305,3.086),.022,.02,paint,axis='z')
 b.cyl('Stop_button',(1.29,1.305,3.086),.025,.02,dark,axis='z')
 b.group='GrindingWheels'
 b.cyl('Grinding_shaft',(1.23,gy,gz),.025,1.05,polish,axis='x')
 for x in [.83,1.63]:
  ring(b,surface,'Grinding_wheel',(x,gy,gz),(1,0,0),.026,.215,.075,stone,minimum_segments={'near':48,'medium':32,'far':16}[lod])
  for xx in [x-.045,x+.045]:ring(b,surface,'Wheel_clamp',(xx,gy,gz),(1,0,0),.025,.07,.012,steel)
 b.group='Static'
 for x in [.83,1.63]:
  wheel_guard(b,'Wheel_housing',x,gy,gz)
  # Guard foot meets its rear outer housing, avoiding the wheel's open quadrant.
  B('Guard_support',(x,1.315,2.59),(.12,.34,.065),steel)
  B('Grinder_rest',(x,1.50,3.096),(.235,.025,.10),polish)
  B('Rest_stem',(x,1.325,3.116),(.045,.325,.045),dark)
  # Shield above work opening, fixed to the outer guard, not suspended glass.
  b.beam('Shield_arm',(x,1.74,2.68),(x,1.91,3.01),.023,steel)
  B('Eye_shield',(x,1.875,3.033),(.28,.18,.018),glass)
  for xx in [x-.145,x+.145]:B('Shield_frame',(xx,1.875,3.033),(.015,.20,.024),steel)
  B('Shield_top',(x,1.973,3.033),(.305,.017,.024),steel)
  B('Spark_tray_floor',(x,1.16,3.23),(.28,.025,.25),dark)
  for xx in [x-.14,x+.14]:B('Spark_tray_lip',(xx,1.19,3.23),(.018,.065,.25),sheet)
 # Supported power lead ends at the local stopped machine isolator on right wall.
 B('Grinder_isolator',(1.778,1.43,2.27),(.08,.24,.20),enamel)
 for y in [1.35,1.51]:B('Isolator_mount',(1.825,y,2.27),(.02,.035,.14),steel)
 B('Isolator_handle',(1.726,1.43,2.27),(.035,.10,.032),dark)
 b.tube('Motor_lead',rounded_path([(1.36,1.54,2.70),(1.36,1.22,2.51),(1.74,1.22,2.51),(1.74,1.33,2.27),(1.80,1.33,2.27)],.05,4),.012,dark)
 # Precision fitting vice and metrology plate at the rear end of the bench.
 B('Vice_base',(1.15,1.19,.84),(.49,.08,.42),dark)
 B('Vice_slide',(1.15,1.28,.84),(.46,.10,.22),steel)
 for x in [.965,1.36]:
  B('Vice_jaw',(x,1.405,.84),(.075,.17,.34),dark)
  B('Vice_face',(x+(.04 if x<1 else -.04),1.435,.84),(.009,.09,.30),polish)
 b.cyl('Vice_screw',(.91,1.28,.84),.026,.35,polish,axis='x')
 b.cyl('Vice_hub',(.71,1.28,.84),.035,.07,dark,axis='x')
 b.cyl('Vice_handle',(.68,1.28,.84),.015,.27,steel)
 B('Inspection_plate',(1.24,1.19,1.80),(.77,.09,.64),slate)
 for x in [.98,1.5]:B('Plate_foot',(x,1.155,1.80),(.08,.045,.44),steel)
 B('Height_gauge_base',(1.48,1.27,1.87),(.23,.07,.24),steel)
 B('Height_gauge_column',(1.48,1.58,1.87),(.06,.60,.055),polish)
 B('Height_gauge_slider',(1.48,1.58,1.87),(.16,.14,.10),dark)
 B('Height_gauge_arm',(1.25,1.545,1.87),(.38,.035,.035),steel)
 B('Gauge_stylus',(1.06,1.47,1.87),(.014,.13,.014),polish)
 B('Gauge_block',(1.06,1.32,1.87),(.16,.17,.15),polish)
 if lod!='far':
  for j in range(9):B('Gauge_scale_mark',(1.444,1.34+j*.055,1.903),(.023,.005,.004),dark)
 # Exterior tool board on the parked left front door: peg-supported tools face +Z.
 # Back spacers bolt into the door, all details remain inside the 4m plot.
 b.group='RoomShell'
 for x in [-1.66,-1.10]:
  for y in [1.46,2.38]:
   B('Front_rack_spacer',(x,y,3.880),(.065,.065,.064),dark)
 B('Front_rack_board',(-1.38,1.93,3.922),(.70,1.02,.024),sheet)
 for y in [1.45,2.41]:B('Front_rack_binding',(-1.38,y,3.939),(.72,.035,.01),dark)
 for x in [-1.62,-1.38,-1.14]:
  b.cyl('Front_rack_peg',(x,2.30,3.962),.011,.074,dark,axis='z')
  b.cyl('Front_rack_peg_stop',(x,2.30,3.993),.019,.012,dark,axis='z')
  ring(b,surface,'Front_tool_eye',(x,2.292,3.966),(0,0,1),.019,.035,.021,dark)
 # Carpenter's hammer, large file and open-jaw spanner, with legible silhouettes.
 B('Front_tool_hammer_handle',(-1.62,1.98,3.966),(.043,.58,.036),dark)
 B('Front_tool_hammer_head',(-1.62,1.70,3.966),(.195,.085,.040),polish)
 B('Front_tool_file_grip',(-1.38,2.18,3.966),(.059,.19,.042),dark)
 B('Front_tool_file_tang',(-1.38,2.062,3.966),(.028,.065,.025),polish)
 B('Front_tool_file_blade',(-1.38,1.84,3.966),(.060,.43,.023),polish)
 B('Front_tool_spanner_shank',(-1.14,1.995,3.966),(.037,.55,.033),polish)
 B('Front_tool_spanner_bridge',(-1.14,1.73,3.966),(.145,.058,.034),polish)
 for x in [-1.20,-1.08]:B('Front_tool_spanner_jaw',(x,1.668,3.966),(.034,.11,.034),polish)
 b.group='Static'
 assert signature(protected)==before,'Retained G1 foundation changed'
 for o in col.objects:
  if o in protected:continue
  for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Approved G1 foundation and steps only; shell and machinery replaced with new clean surfaces.'}

def check(b):
 errors=[];count=0;obs=list(b.col.objects)
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 trees={o.name:tree(o) for o in obs}
 for o in obs:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>3.601:errors.append(o.name+' outside envelope')
  if o.get('assembly')!='Foundation' and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for p in obs:
    if o==p or not p.name.startswith(barriers):continue
    count+=1
    if trees[o.name].overlap(trees[p.name]):errors.append(o.name+' intersects '+p.name)
 collision(('Grinding_wheel','Wheel_clamp'),('Wheel_housing','Grinder_rest','Guard_support','Motor_foot','Bench_','Shield_'))
 collision(('Motor_lead',),('Grinding_wheel','Wheel_housing','Bench_worktop','Wall_'))
 collision(('Board_spanner_',),('Cutter_bin_','Steel_issue_counter'))
 collision(('Front_tool_',),('Front_rack_board','Front_rack_binding','Front_door_leaf','Front_door_inset'))
 collision(('Vice_','Height_gauge_','Grinder_'),('Wall_','Portal_column','Roof_'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD envelope and aisle; wheel/guard, rest/support, tools/storage, front rack/door and cable clearances. Static service pose only.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_tools_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Tools_G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_tools_g2.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('TOOLS_G2_BUILD_COMPLETE',json.dumps(metrics))
