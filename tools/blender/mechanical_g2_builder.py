"""Mechanical G2: modern open service bay, gear test cartridge and metrology bench."""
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
spec=json.loads((root/'docs/asset-workflow/reviews/mechanical-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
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

def build(lod):
 random.seed(290929);col=bpy.data.collections['mechanical_g1_'+lod+'_editable'];col.name='mechanical_g2_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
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
  B('Front_door_window',(x,2.30,3.885),(.50,.45,.012),glass)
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
 # Rigid slotted rig bed, clear of the full-height centre aisle.
 b.group='Static';cx=-1.19
 for x in [-1.62,-.76]:
  for z in [.80,3.16]:
   B('Rig_foot',(x,.35,z),(.25,.10,.25),steel)
   B('Rig_leg',(x,.64,z),(.13,.49,.13),dark)
  B('Rig_longitudinal',(x,.82,1.98),(.11,.16,2.62),dark)
 B('Rig_base',(cx,.94,1.98),(1.10,.10,2.78),paint)
 for i in range(5):B('Rig_Tslot_plate',(cx-.44+i*.22,1.015,1.98),(.205,.05,2.62),steel)
 # Two machines on different shaft elevations; upper machine is the load unit.
 for name,y,z,r,length in [('Drive',1.50,1.12,.275,.64),('Load',2.175,1.25,.22,.52)]:
  if name=='Drive':
   for xx in [cx-.21,cx+.21]:B(name+'_mount',(xx,1.18,z),(.13,.28,.48),dark)
  else:
   for xx in [-1.62,-.76]:
    B('Load_tower',(xx,1.46,1.23),(.09,.84,.09),dark)
   B('Load_shelf',(cx,1.87,1.23),(.97,.10,.70),steel)
   for xx in [cx-.16,cx+.16]:B(name+'_mount',(xx,1.94,z),(.10,.14,.39),dark)
  # Continuous metal shell, middle 50% burgundy sleeve, cooling fins at ends.
  b.cyl(name+'_body',(cx,y,z),r,length,steel,axis='z')
  b.cyl(name+'_category_band',(cx,y,z),r+.006,length*.5,paint,axis='z')
  for zz in [z-length*.44,z+length*.44]:
   for k in range(10 if lod=='near' else 6):
    t=k*math.tau/(10 if lod=='near' else 6)
    b.beam(name+'_fin',(cx+math.cos(t)*r,y+math.sin(t)*r,zz-.055),(cx+math.cos(t)*(r+.035),y+math.sin(t)*(r+.035),zz-.055),.035,sheet,depth=.10)
  b.cyl(name+'_endcap',(cx,y,z+length/2+.025),r*.9,.05,dark,axis='z')
  b.cyl(name+'_spindle',(cx,y,1.86),.044,.98,polish,axis='z')
  ring(b,surface,name+'_flex_coupling',(cx,y,1.78),(0,0,1),.044,.105,.14,dark)
  B(name+'_terminal_box',(cx,y+r+.065,z),(.19,.13,.19),sheet)
 # Gear cartridge perimeter; inner opening clears both swept tip circles.
 for x in [-1.71,-.67]:B('Cartridge_side',(x,1.74,2.52),(.09,1.63,.64),paint)
 for y in [.885,2.595]:B('Cartridge_end',(cx,y,2.52),(1.13,.08,.64),steel)
 for x in [-1.65,-.73]:B('Cartridge_foot',(x,1.01,2.52),(.15,.08,.66),dark)
 # Back bearing plate at z2.22, separated from tooth faces at z2.43..2.51.
 B('Cartridge_back',(cx,1.74,2.20),(1.00,1.63,.06),sheet)
 # Plate has real bores for both shafts; cylinders use exact Boolean openings.
 back=next(o for o in col.objects if o.name.startswith('Cartridge_back'))
 for y in [1.50,2.175]:
  cutter=b.cyl('Temporary_bore',(cx,y,2.20),.052,.20,dark,axis='z')
  mod=back.modifiers.new('Shaft_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.context.view_layer.objects.active=back;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
  for z in [2.14,2.80]:
   ring(b,surface,'Cartridge_bearing',(cx,y,z),(0,0,1),.046,.105,.10,steel)
   if z>2.5:
    # Narrow front bearing strut crosses in front of gears, never through them.
    bridge=B('Front_bearing_bridge',(cx,y,2.84),(1.00,.09,.055),dark)
    cutter=b.cyl('Temporary_bridge_bore',(cx,y,2.84),.047,.16,dark,axis='z')
    mod=bridge.modifiers.new('Bearing_clear_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.context.view_layer.objects.active=bridge;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
  b.cyl('Cartridge_shaft',(cx,y,2.50),.044,.70,polish,axis='z')
 b.group='DriveGear';spur_gear(b,'Drive_spur_gear',(cx,1.50,2.47),.025,32,.08,steel,math.pi/2)
 b.group='LoadGear';spur_gear(b,'Load_spur_gear',(cx,2.175,2.47),.025,22,.08,steel,-math.pi/2+math.pi/22)
 # Lower oil tray under gears; stopped service pose uses no oil simulation.
 b.group='Static'
 B('Cartridge_oil_tray',(cx,.953,2.50),(.96,.055,.47),dark)
 for x in [-1.64,-.74]:B('Oil_tray_lip',(x,.985,2.50),(.025,.075,.47),steel)
 # Front perimeter fasteners and cover location pegs.
 if lod!='far':
  for x in [-1.71,-.67]:
   for y in [1.07,1.67,2.45]:b.cyl('Case_fastener',(x,y,2.851),.019,.024,polish,axis='z')
 # Bench cabinets: human working height 1.12m, open walking aisle.
 for z in [.91,2.97]:
  for x in [.83,1.62]:B('Bench_levelling_foot',(x,.34,z),(.10,.08,.10),dark)
  B('Bench_cabinet',(1.23,.70,z),(.94,.66,.85),sheet)
  for y in [.47,.68,.89]:
   B('Bench_drawer',(.748,y,z),(.022,.17,.78),paint)
   B('Bench_drawer_pull',(.718,y+.02,z),(.045,.035,.33),steel)
 B('Bench_back_rail',(1.65,.72,1.98),(.07,.30,2.86),dark)
 B('Bench_worktop',(1.23,1.075,1.98),(1.07,.09,2.98),steel)
 # Bench vice with moving jaw carried on a real slide.
 B('Vice_base',(1.18,1.155,.89),(.48,.07,.47),dark)
 B('Vice_carriage',(1.18,1.225,.89),(.43,.07,.22),steel)
 for x in [.995,1.365]:B('Vice_jaw',(x,1.34,.89),(.075,.18,.34),dark)
 b.cyl('Vice_screw',(.88,1.225,.89),.028,.32,polish,axis='x')
 b.cyl('Vice_handle',(.70,1.225,.89),.014,.28,steel)
 # Surface plate and digital height gauge with contact stylus over gauge block.
 B('Metrology_plate',(1.20,1.16,2.77),(.82,.08,.70),dark)
 B('Gauge_base',(1.44,1.225,2.85),(.25,.05,.25),steel)
 B('Gauge_column',(1.44,1.58,2.85),(.055,.66,.055),polish)
 B('Gauge_slider',(1.44,1.49,2.85),(.14,.17,.11),sheet)
 B('Gauge_readout',(1.36,1.50,2.85),(.015,.09,.075),glass)
 B('Gauge_arm',(1.22,1.43,2.85),(.40,.03,.03),steel)
 B('Gauge_stylus',(1.03,1.395,2.85),(.016,.055,.016),polish)
 B('Gauge_block',(1.03,1.28,2.85),(.14,.16,.15),polish)
 # Supported terminal; screen faces the aisle, cable routes down rear of bench.
 B('Terminal_foot',(1.43,1.14,1.84),(.34,.04,.28),dark)
 B('Terminal_stand',(1.52,1.50,1.84),(.06,.49,.10),steel)
 B('Terminal_case',(1.50,1.70,1.84),(.10,.43,.52),enamel)
 B('Terminal_screen',(1.441,1.72,1.84),(.014,.33,.42),glass)
 B('Terminal_keypad',(1.04,1.14,1.84),(.34,.04,.42),dark)
 for z in [1.70,1.84,1.98]:B('Key_row',(1.04,1.166,z),(.26,.01,.035),steel)
 # Removed cover parked on wall hooks; clean sophisticated enclosure, visible gears.
 b.group='RoomShell'
 B('Parked_cover',(1.79,2.06,2.83),(.055,1.65,1.03),sheet)
 for z in [2.38,3.28]:
  B('Cover_hook',(1.78,2.20,z),(.17,.05,.08),dark)
  B('Cover_handle',(1.735,1.82,z),(.055,.25,.045),dark)
 B('Cover_category_inset',(1.751,2.15,2.83),(.018,.91,.65),paint)
 # Cable tray and supported internal wiring, contained on rig side of aisle.
 b.group='Static'
 B('Rig_cable_tray',(-1.70,.69,1.91),(.10,.10,2.32),sheet)
 for y,z,r in [(1.50,1.12,.275),(2.175,1.25,.22)]:
  b.tube('Machine_cable',rounded_path([(cx,y+r+.13,z),(-1.53,y+r+.13,z),(-1.73,y+r-.05,z),(-1.73,.76,z)],.07,3),.014,dark)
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
 collision(('Drive_spur_gear',),('Load_spur_gear',))
 collision(('Cartridge_shaft',),('Front_bearing_bridge','Cartridge_back'))
 collision(('Drive_spur_gear','Load_spur_gear'),('Cartridge_side','Cartridge_end','Cartridge_back','Cartridge_bearing','Front_bearing_bridge','Cartridge_oil','Oil_tray','Rig_','Load_shelf'))
 collision(('Drive_body','Load_body'),('Portal_','Wall_','Cartridge_','Rig_base','Rig_Tslot','Load_shelf'))
 collision(('Bench_','Vice_','Gauge_','Terminal_'),('Portal_column','Roof_','Wall_','Parked_cover'))
 collision(('Machine_cable',),('Load_body','Drive_body','Cartridge_'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD envelope and aisle; named gears/case/bearings, machine/support, bench/shell and cable clearances. Static service pose only.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_mechanical_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Mechanical_G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_mechanical_g2.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('MECHANICAL_G2_BUILD_COMPLETE',json.dumps(metrics))
