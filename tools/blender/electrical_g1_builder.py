"""Electrical G1: analogue test room and winding bench."""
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
spec=json.loads((root/'docs/asset-workflow/reviews/electrical-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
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


from electrical_shapes import insulator,turned,dial
from pipe_shapes import rounded_path
copper=shared_materials.material(root,'Shared_Copper','workshop');cable=shared_materials.material(root,'Accent_CableBlack','workshop');slate=shared_materials.material(root,'Local_LabSlate','workshop');porcelain=shared_materials.material(root,'Local_ElectricalPorcelain','workshop')

def build(lod):
 random.seed(291031);col=bpy.data.collections['mechanical_g1_'+lod+'_editable'];col.name='electrical_g1_'+lod+'_editable';b=Build(lod,col,iron,concrete);B=b.box
 b.cyl=lambda n,p,r,length,m=None,axis='y':cylinder(b,n,p,r,length,m or iron,axis)
 for o in list(col.objects):
  if o.get('assembly') not in ['Foundation','RoomShell','Roof'] or o.name.startswith(('Wall_spare_pulley','Spare_pulley_mount')):bpy.data.objects.remove(o,do_unlink=True)
 protected=[o for o in col.objects if not o.name.startswith('Roof_sheet')];before=signature(protected)
 # Low roof distribution set: iron weather enclosures and porcelain bushings.
 # Equipment stays within the existing 3.6m envelope and sits on roof rails.
 b.group='Roof'
 for z in [2.48,2.94]:
  roof_y=3.40-.13*z+.025
  for x in [-1.32,1.32]:
   B('Roof_electric_shoe',(x,(roof_y+3.135)/2,z),(.20,3.135-roof_y,.16),iron)
  B('Roof_electric_rail',(0,3.16,z),(2.86,.05,.07),iron)
  # Under-deck spreader reaches both existing eave beams.
  b.beam('Roof_electric_spreader',(-1.84,roof_y-.08,z),(1.84,roof_y-.08,z),.08,iron)
 B('Roof_terminal_enclosure',(-.40,3.275,2.71),(1.10,.18,.54),iron)
 B('Roof_terminal_lid',(-.40,3.377,2.71),(1.16,.025,.60),iron)
 for x in [-.80,-.40,0.0]:
  insulator(b,'Roof_porcelain_bushing',(x,3.39,2.71),.065,.15,porcelain)
  b.cyl('Roof_bushing_cap',(x,3.555,2.71),.025,.03,iron)
 B('Roof_fuse_enclosure',(.93,3.32,2.71),(.48,.27,.50),iron)
 B('Roof_fuse_access',(.93,3.32,2.967),(.40,.21,.024),iron)
 B('Roof_fuse_rain_hood',(.93,3.472,2.74),(.54,.034,.62),iron)
 for x in [.77,1.09]:
  B('Roof_fuse_hinge',(x,3.32,2.987),(.03,.12,.025),iron)
 b.tube('Roof_link_conduit',[(.15,3.285,2.71),(.69,3.285,2.71)],.022,iron)
 # Sealed roof penetration with a real clearance bore, flashing and supported drop.
 c=b.cyl('Temporary_roof_entry',(-.80,3.01,3.17),.047,.32,iron)
 for o in list(col.objects):
  if o.name.startswith('Roof_sheet'):cut(o,c)
 bpy.data.objects.remove(c,do_unlink=True)
 ring(b,surface,'Roof_entry_flashing',(-.80,3.04,3.17),(0,1,0),.028,.105,.035,iron)
 ring(b,surface,'Roof_entry_gland',(-.80,3.08,3.17),(0,1,0),.027,.045,.085,iron)
 b.tube('Roof_entry_conduit',rounded_path([(-.80,3.275,2.98),(-.80,3.275,3.17),(-.80,2.73,3.17),(-.80,2.73,2.96),(-.79,2.73,2.96)],.06,4),.025,iron)
 b.cyl('Roof_board_gland',(-.795,2.73,2.96),.055,.065,iron,axis='x')
 B('Roof_drop_clip',(-.80,2.74,3.17),(.07,.05,.075),iron)
 b.group='Static'
 # Two benches and central through aisle. Metal-shod timber supports.
 for x in [-1.22,1.22]:
  for xx in [x-.40,x+.40]:
   for z in [.58,3.32]:
    B('Bench_foot',(xx,.34,z),(.13,.08,.13),iron)
    B('Bench_leg',(xx,.715,z),(.105,.67,.105),wood)
   B('Bench_lower_rail',(xx,.57,1.95),(.07,.10,2.80),wood)
  B('Bench_top',(x,1.09,1.95),(1.07,.10,3.08),wood)
  for z in [.58,3.32]:B('Bench_cross_rail',(x,.60,z),(.90,.08,.09),iron)
 # Slate board on independently grounded iron uprights, facing open left wall.
 for z in [.68,3.20]:
  B('Panel_foot',(-.70,.34,z),(.18,.08,.22),iron)
  B('Panel_upright',(-.70,1.52,z),(.07,2.34,.075),iron)
 for y in [1.31,2.78]:B('Panel_crossrail',(-.70,y,1.94),(.08,.07,2.61),iron)
 B('Slate_switchboard',(-.73,2.055,1.94),(.065,1.42,2.52),slate)
 for z in [1.12,2.04]:dial(b,'Analog_meter',(-.817,2.43,z),.205,iron,brass,porcelain,iron)
 # Lower six-lamp load bank. Opaque porcelain bulbs imply unlit idle state.
 for i in range(6):
  z=1.20+i*.225
  b.cyl('Lamp_socket',(-.80,1.65,z),.057,.10,porcelain,axis='x')
  turned(b,'Test_lamp',(-.885,1.65,z),[(-.08,.022),(-.075,.045),(-.045,.064),(0,.054),(.025,.026),(.055,.025)],porcelain,axis='x')
 # Double pole knife switch on porcelain pads, blades lifted outward into open position.
 for z in [2.58,2.82]:
  for y in [1.54,2.00]:
   B('Switch_insulating_pad',(-.795,y,z),(.06,.12,.12),porcelain)
   for zz in [z-.032,z+.032]:B('Switch_contact_jaw',(-.849,y,zz),(.055,.07,.013),copper)
  b.group='KnifeSwitch'
  b.beam('Open_switch_blade',(-.858,1.54,z),(-1.055,1.84,z),.028,copper,depth=.016)
  b.group='Static'
 b.group='KnifeSwitch';B('Switch_handle',(-1.07,1.855,2.70),(.06,.07,.40),cable);b.group='Static'
 # Porcelain fuse carriers above switch, supported by board; covered link ends.
 for z in [2.58,2.82]:
  for y in [2.28,2.59]:B('Fuse_mount',(-.79,y,z),(.05,.055,.095),porcelain)
  b.cyl('Fuse_body',(-.826,2.435,z),.032,.27,porcelain)
  for y in [2.29,2.58]:b.cyl('Fuse_endcap',(-.826,y,z),.036,.035,brass)
 # Compact test transformer, ring windings around two iron limbs; closed magnetic path.
 tx=-1.23;tz=.92
 B('Transformer_base',(tx,1.175,tz),(.67,.07,.57),iron)
 for y in [1.275,1.89]:B('Transformer_yoke',(tx,y,tz),(.60,.115,.31),iron)
 for xx in [tx-.18,tx+.18]:
  B('Transformer_limb',(xx,1.5825,tz),(.14,.50,.20),iron)
  # Hollow bobbin and winding annuli leave a real passage for the core.
  ring(b,surface,'Transformer_bobbin',(xx,1.58,tz),(0,1,0),.135,.151,.47,porcelain)
  ring(b,surface,'Transformer_winding',(xx,1.58,tz),(0,1,0),.151,.173,.39,copper)
  if lod!='far':
   for j in range(9 if lod=='near' else 5):ring(b,surface,'Winding_turn',(xx,1.405+j*(.35/(8 if lod=='near' else 4)),tz),(0,1,0),.170,.179,.015,copper)
 for z in [tz-.18,tz+.18]:
  b.cyl('Transformer_tie_rod',(tx,1.57,z),.012,.79,steel)
  b.cyl('Transformer_tie_nut',(tx,1.965,z),.024,.035,brass)
 # Four electrical terminals: both ends of each independent winding.
 for xx in [tx-.18,tx+.18]:
  for zz in [tz-.10,tz+.10]:
   insulator(b,'Transformer_terminal',(xx,1.95,zz),.037,.105,porcelain)
   b.cyl('Transformer_terminal_stud',(xx,2.063,zz),.014,.032,brass)
 for xx,zz,bz in [(tx-.18,tz-.10,.70),(tx-.18,tz+.10,.91),(tx+.18,tz-.10,1.12),(tx+.18,tz+.10,1.33)]:
  insulator(b,'Board_binding_post',(-.82,2.08,bz),.033,.085,porcelain,axis='x')
  route_y=2.17 if xx<tx else 2.24
  b.tube('Transformer_lead',rounded_path([(xx,2.07,zz),(xx,route_y,zz),(-.96,route_y,bz),(-.86,2.08,bz),(-.80,2.08,bz)],.025,3),.012,cable)
 # Wiring below the slate board, cleated and returning to the bench connection box.
 B('Bench_connection_box',(-.94,1.205,2.75),(.32,.13,.36),iron)
 for z in [2.58,2.82]:
  b.tube('Board_lead',rounded_path([(-.83,1.51,z),(-.88,1.44,z),(-.88,1.18,z)],.025,3),.012,cable)
  B('Cable_cleat',(-.865,1.40,z),(.045,.04,.045),porcelain)
 # Rewinding bench: armature supported on two bearing stands; actual crank/shaft path.
 rx=1.23;ry=1.48
 for z in [.68,1.63]:
  B('Winder_foot',(rx,1.175,z),(.48,.07,.18),iron)
  B('Winder_upright',(rx,1.32,z),(.12,.25,.10),iron)
  ring(b,surface,'Winder_bearing',(rx,ry,z),(0,0,1),.036,.080,.11,steel)
 b.group='WindingArmature'
 b.cyl('Armature_shaft',(rx,ry,1.15),.034,1.34,steel,axis='z')
 b.cyl('Armature_laminations',(rx,ry,1.13),.163,.52,iron,axis='z')
 # Copper end windings and longitudinal conductors; core contacts are intentional.
 for z in [.85,1.41]:ring(b,surface,'Armature_end_windings',(rx,ry,z),(0,0,1),.105,.184,.08,copper)
 for k in range(10 if lod=='near' else 6):
  t=k*math.tau/(10 if lod=='near' else 6)
  b.tube('Armature_conductor',[(rx+.174*math.cos(t),ry+.174*math.sin(t),.85),(rx+.174*math.cos(t),ry+.174*math.sin(t),1.41)],.016,copper)
 b.cyl('Commutator',(rx,ry,1.50),.077,.12,copper,axis='z')
 if lod!='far':
  for k in range(12):
   t=k*math.tau/12;b.tube('Commutator_insulation',[(rx+.077*math.cos(t),ry+.077*math.sin(t),1.445),(rx+.077*math.cos(t),ry+.077*math.sin(t),1.555)],.003,cable)
 b.group='WindingCrank';b.beam('Crank_arm',(rx,ry,1.84),(rx+.23,ry,1.84),.035,iron)
 b.cyl('Crank_hub',(rx,ry,1.81),.055,.07,steel,axis='z')
 b.cyl('Crank_grip',(rx+.23,ry,1.93),.025,.16,wood,axis='z');b.group='Static'
 # Captive wire reel on a stand, not a loose floating spool.
 for z in [2.47,3.09]:
  B('Reel_foot',(rx,1.17,z),(.48,.06,.15),iron)
  B('Reel_upright',(rx,1.40,z),(.07,.43,.07),iron)
 b.cyl('Reel_axle',(rx,1.61,2.78),.025,.76,steel,axis='z')
 b.cyl('Copper_wire_reel',(rx,1.61,2.78),.225,.40,copper,axis='z')
 for z in [2.55,3.01]:b.cyl('Reel_cheek',(rx,1.61,z),.28,.035,wood,axis='z')
 for y in [1.55,1.68]:B('Reel_retaining_strap',(rx+.23,y,2.78),(.025,.035,.45),cable)
 # Portable insulation tester on bench; cream dial and period crank, no digital display.
 B('Hand_tester_case',(1.24,1.27,2.00),(.40,.26,.37),cable)
 dial(b,'Hand_tester_meter',(1.015,1.31,2.00),.095,iron,brass,porcelain,iron)
 b.cyl('Tester_crank_axle',(1.46,1.27,2.00),.017,.09,steel,axis='x')
 b.beam('Tester_crank',(1.51,1.27,2.00),(1.51,1.37,2.00),.022,steel)
 b.cyl('Tester_crank_grip',(1.54,1.37,2.00),.020,.08,wood,axis='x')
 # Spare porcelain bobbins on the lower shelf, visibly resting on a supported tray.
 B('Spares_shelf',(1.22,.62,2.77),(.74,.05,.86),wood)
 for z in [2.50,2.77,3.04]:insulator(b,'Spare_bobbin',(1.22,.645,z),.09,.23,porcelain)
 assert signature(protected)==before,'Retained shell/foundation changed'
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Approved G1 foundation, steps, shell and roof other than Roof_sheet entry bore; stored mechanical pulley removed. Local roof-sheet Boolean is the only retained surface edit.'}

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
 collision(('Armature_','Commutator','Crank_'),('Winder_upright','Bench_top','Timber_','Side_brick_','Hand_tester_','Reel_'))
 collision(('Transformer_winding','Transformer_bobbin','Winding_turn'),('Transformer_limb','Transformer_yoke','Bench_top','Slate_'))
 collision(('Analog_meter','Switch_','Fuse_','Test_lamp'),('Timber_','Roof_','Transformer_'))
 collision(('Transformer_lead',),('Transformer_winding','Transformer_yoke','Analog_meter','Test_lamp','Transformer_lead'))
 collision(('Roof_porcelain_bushing','Roof_fuse_enclosure','Roof_terminal_enclosure'),('Roof_sheet','Standing_seam'))
 collision(('Roof_entry_conduit',),('Roof_sheet','Standing_seam','Slate_switchboard','Roof_purlin'))
 collision(('Copper_wire_reel',),('Reel_upright','Bench_top','Side_brick_','Timber_'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD bounds/aisle/UV/weathering; winding/support, transformer/core, instruments/shell and lead clearances. Static idle geometry only.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_electrical.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Electrical_G1_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_electrical.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('ELECTRICAL_G1_BUILD_COMPLETE',json.dumps(metrics))
