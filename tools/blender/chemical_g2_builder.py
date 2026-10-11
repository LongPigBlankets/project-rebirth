"""Modern Chemical Room G2, derived from approved G1 with fixed attachment interfaces."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from contract_checks import anchors
from fabricated_ducts import ring
from laboratory_shapes import bottle
from pipe_shapes import rounded_path
from curved_shapes import smooth
from vaulted_rooflight import build as rooflight
import shared_materials
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/chemical-g2/scoped-contract.json').read_text());source=root/spec['base_source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
mats={n:shared_materials.material(root,'Local_'+n,'workshop') for n in ['FineConcrete','SatinSteel','PolishedMetal','DarkAlloy','SheetGrey','CleanEnamel','NeutralEnamel']}
concrete=mats['FineConcrete'];steel=mats['SatinSteel'];polish=mats['PolishedMetal'];dark=mats['DarkAlloy'];sheet=mats['SheetGrey'];enamel=mats['NeutralEnamel']
paint=mats['CleanEnamel'];glass=bpy.data.materials['Workshop_Monitor_Glass']
green=next(m for m in bpy.data.materials if m.get('token')=='Local_LabBottleGreen')
slate=next(m for m in bpy.data.materials if m.get('token')=='Local_LabSlate')
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def signature(obs):
 return hashlib.sha256(json.dumps([(o.name,[tuple(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def cut(ob,cutter):
 mod=ob.modifiers.new('Real_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
def remove(ob):bpy.data.objects.remove(ob,do_unlink=True)
def surface(b,n,v,f,m,curved):
 ob=b.mesh(n,v,f,m)
 if curved:smooth(ob)
 return ob

def build(lod):
 random.seed(290942);col=bpy.data.collections['chemical_g1_'+lod+'_editable'];col.name='chemical_g2_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 protected=[o for o in col.objects if o.name.startswith('Independent_concrete_raft')];before=signature(protected)
 for o in protected:o['assembly']='Foundation'
 for o in list(col.objects):
  if ((o.get('assembly') in ['RoomShell','Roof'] and o not in protected) or o.name.startswith(('Balance_','Reagent_shelf','Bench_reagent','Tube_rack','Test_tube','Mortar','Pestle','Side_tank_rivet','Side_tank_hoop','Lab_vent_joint','Lab_vent_roof_brace'))):remove(o)
 # Keep sink/hood/tank geometry and joints; selectively modernise their finishes.
 unchanged=[];changed=[]
 for o in col.objects:
  if o in protected:continue
  altered=False
  for i,m in enumerate(o.data.materials):
   token=m.get('token','')
   dest=None
   if token=='Shared_BlueShell':dest=paint
   elif token=='Local_ForgedIron':dest=dark
   elif token in ['Accent_Brass','Local_LabLead','Local_WorkingSteel']:dest=polish if o.get('assembly')=='SideTank' or token=='Accent_Brass' else steel
   elif 'Timber' in m.name:dest=enamel
   elif token=='Local_ReclaimedSheet':dest=sheet
   if dest:o.data.materials[i]=dest;altered=True
  if altered:
   for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
   changed.append(o.name)
  elif not o.name.startswith('Bench_flask'):unchanged.append(o)
 # Shorten stack only above lower retained joints/inlet, maintaining open topology.
 for o in col.objects:
  if o.get('assembly')=='ChemicalStack':
   for v in o.data.vertices:
    if v.co.z>3.4:v.co.z=3.4+(v.co.z-3.4)*(2.4/5.8)
   if o in unchanged:unchanged.remove(o)
 guard=signature(unchanged)
 # Steel shell with a recessed external tank bay and actual workshop doorway.
 b.group='RoomShell'
 for x in [-1.9,1.9]:
  for z in [.14,1.48,3.82]:B('Modern_frame_post',(x,1.84,z),(.12,3.08,.12),dark)
  B('Modern_eave',(x,3.38,2.68 if x<0 else 1.98),(.14,.18,2.40 if x<0 else 3.80),dark)
  for za,zb in ([(1.48,3.82)] if x<0 else [(.14,1.48),(1.48,2.64),(2.64,3.82)]):
   z=(za+zb)/2;w=zb-za-.04
   B('Modern_base_curb',(x,.43,z),(.16,.26,w),concrete)
   B('Modern_green_panel',(x,1.17,z),(.08,1.20,w),paint)
   B('Modern_ribbon_glass',(x,2.26,z),(.025,.92,w),glass)
   B('Modern_upper_panel',(x,3.04,z),(.08,.58,w),sheet)
   for y in [1.79,2.74]:B('Modern_window_rail',(x,y,z),(.11,.045,w),steel)
   B('Modern_panel_mullion',(x,2.03,zb-.02),(.11,2.7,.045),steel)
 # Front has a large ribbon window, with the same structural panel vocabulary.
 B('Modern_front_curb',(0,.43,3.88),(3.80,.26,.16),concrete)
 for x in [-1.27,0,1.27]:
  B('Modern_front_panel',(x,1.17,3.88),(1.21,1.20,.08),paint)
  B('Modern_front_glass',(x,2.26,3.88),(1.21,.92,.025),glass)
  B('Modern_front_upper',(x,3.04,3.88),(1.21,.58,.08),sheet)
  B('Modern_front_mullion',(x+.625,2.02,3.88),(.04,2.70,.10),steel)
 for x in [-1.43,1.43]:B('Modern_rear_panel',(x,1.84,.10),(.96,3.08,.08),sheet)
 for x in [-.86,.86]:B('Modern_door_jamb',(x,1.475,.10),(.12,2.35,.16),dark)
 B('Modern_door_header',(0,2.94,.10),(1.60,.98,.08),sheet)
 B('Modern_front_beam',(0,3.38,3.84),(3.84,.18,.14),dark)
 B('Modern_rear_beam',(0,3.38,.14),(3.84,.18,.14),dark)
 for z in [.18,1.43]:
  B('Modern_bay_post',(-.68,1.85,z),(.09,3.10,.09),dark)
  B('Modern_bay_tie',(-1.29,3.36,z),(1.22,.12,.09),dark)
 B('Modern_bay_trimmer',(-.68,3.37,.805),(.09,.12,1.34),dark)
 # Low deck, separate rooflight aperture, correctly bored tank and vent penetrations.
 b.group='Roof';deck=B('Modern_roof_deck',(0,3.51,1.99),(3.94,.10,3.94),sheet)
 cutters=[b.cyl('Temporary_tank_hole',(-1.32,3.5,.82),.575,.6,dark),b.cyl('Temporary_vent_hole',(-1.35,3.5,3.25),.23,.6,dark),B('Temporary_rooflight',( .45,3.50,1.87),(2.12,.8,1.20),dark)]
 for c in cutters:cut(deck,c);remove(c)
 rooflight(b,-.61,1.51,1.87,.60,.36,3.56,0,steel,glass)
 for x in [-1.93,1.93]:B('Roof_edge_cap',(x,3.60,1.99),(.055,.12,3.94),dark)
 for z in [.05,3.93]:B('Roof_end_cap',(0,3.60,z),(3.86,.12,.055),dark)
 for cx,cz,ri,ro in [(-1.32,.82,.54,.63),(-1.35,3.25,.20,.30)]:
  ring(b,surface,'Roof_penetration_flashing',(cx,3.58,cz),(0,1,0),ri,ro,.05,steel)
  ring(b,surface,'Roof_penetration_boot',(cx,3.64,cz),(0,1,0),ri,ri+.025,.14,dark)
 # Roof equipment grounded on rails. Louvre unit for room air, distinct from fume vent.
 for x in [.45,1.40]:B('Ventilator_rail',(x,3.64,3.20),(.08,.16,.72),dark)
 B('Room_air_plenum',(.925,3.95,3.20),(1.13,.50,.70),sheet)
 B('Room_air_access',(.925,3.95,3.57),(1.02,.39,.035),paint)
 for y in [3.79,3.90,4.01,4.12]:B('Room_air_louvre',(.925,y,2.835),(.98,.055,.065),dark)
 # Tank precision seams, reachable valve/instrument area, split clamp bands.
 b.group='SideTank'
 for y in [1.03,3.22]:ring(b,surface,'Tank_precision_band',(-1.32,y,.82),(0,1,0),.54,.56,.07,steel)
 # Instrument on exposed tank face, physically bracketed to the curved shell.
 B('Tank_instrument_bracket',(-1.865,1.83,.82),(.09,.14,.14),steel)
 B('Tank_instrument_box',(-1.935,1.85,.82),(.07,.30,.22),sheet)
 B('Tank_instrument_display',(-1.975,1.88,.82),(.009,.15,.15),glass)
 # Thin upper access flange retains head clearance and rounded vessel silhouette.
 ring(b,surface,'Tank_head_flange',(-1.32,3.75,.82),(0,1,0),.475,.57,.055,polish)
 # Modern cabinet faces around retained hood, dark counter, transparent sash.
 b.group='Static'
 B('Header_tank_support_post',(1.80,1.05,.50),(.08,1.50,.09),dark)
 B('Header_tank_support_foot',(1.80,.32,.50),(.18,.04,.20),steel)
 ring(b,surface,'Vent_brace_collar',(-1.35,3.73,3.25),(0,1,0),.20,.235,.07,steel)
 b.beam('Vent_roof_brace',(-1.57,3.73,3.25),(-1.90,3.46,3.25),.045,dark)
 b.beam('Vent_roof_brace',(-1.35,3.73,3.47),(-1.35,3.46,3.84),.045,dark)
 B('Hood_control_panel',(-.595,2.385,2.21),(.035,.12,.70),sheet)
 B('Hood_airflow_display',(-.57,2.39,2.28),(.01,.07,.19),glass)
 for z in [1.92,2.03]:b.cyl('Hood_control_button',(-.57,2.39,z),.017,.016,dark,axis='x')
 # Electronic balance replaces beam balance, true supporting bench at y1.22.
 B('Electronic_balance',(1.23,1.30,2.98),(.58,.16,.48),enamel)
 b.cyl('Balance_weigh_pan',(1.23,1.395,2.98),.18,.03,polish)
 B('Balance_screen',(.933,1.30,2.98),(.012,.065,.21),glass)
 # Stacked analytical instruments, tray and closed solvent reservoirs.
 B('Analyzer_base_pad',(1.27,1.2375,2.11),(.68,.035,.60),dark)
 for j in range(3):
  y=1.39+j*.29
  if j>0:B('Analyzer_module_spacer',(1.27,y-.145,2.11),(.68,.02,.60),dark)
  B('Analyzer_module',(1.27,y,2.11),(.78,.27,.68),enamel)
  B('Analyzer_face',(.871,y,2.11),(.024,.23,.62),sheet)
  B('Analyzer_display',(.854,y+.035,2.13),(.012,.075,.22),glass)
  for z in [1.88,2.34]:b.cyl('Analyzer_fastener',(.85,y-.045,z),.014,.017,dark,axis='x')
 B('Analyzer_solvent_tray',(1.27,2.155,2.11),(.82,.07,.72),dark)
 for z in [1.96,2.28]:
  bottle(b,'Analyzer_solvent',(1.28,2.19,z),.09,.28,green,dark)
  b.tube('Analyzer_sample_line',rounded_path([(1.28,2.47,z),(1.28,2.54,z),(.97,2.54,z),(.82,2.44,z),(.82,1.40,z),(.852,1.40,z)],.035,3),.009,dark)
 # Supported workstation occupies opposite end of the bench, avoids sink and analyser.
 B('Terminal_foot',(1.20,1.24,1.43),(.34,.04,.20),dark)
 B('Terminal_stand',(1.35,1.47,1.43),(.045,.44,.08),steel)
 B('Terminal_casing',(1.35,1.76,1.43),(.065,.38,.45),enamel)
 B('Terminal_screen',(1.312,1.76,1.43),(.01,.30,.37),glass)
 # Retained small flask would sit under monitor support: relocate only that prop.
 for o in col.objects:
  if o.name.startswith('Bench_flask'):
   for v in o.data.vertices:v.co.y-=1.92
   if o in unchanged:unchanged.remove(o)
 # Recompute selective guard without intentionally relocated flask.
 assert signature(unchanged)==guard,'Unchanged equipment UV/weathering/geometry modified'
 # unchanged signature checked against snapshot before additions (all retained refs unchanged).
 assert signature(protected)==before
 from chemical_exterior import build as exterior
 exterior(b,steel,polish,dark,sheet,enamel,paint,glass,concrete)
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected)+len(unchanged),'geometry_uv_weathering_material_hash':before,'unchanged_equipment_hash':guard,'scope':'Pre-exterior guard of concrete raft and unchanged equipment; front stair notch explicitly authorized; side upper panels recessed' ,'changed_finish_objects':len(changed)}

def check(b):
 errors=[];count=0;obs=list(b.col.objects)
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 cache={o.name:tree(o) for o in obs}
 for o in obs:
  count+=1;lo,hi=bounds(o)
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>6.001:errors.append(o.name+' outside envelope')
  if not o.name.startswith('Independent_concrete_raft') and all(min(hi[i],[.53,2.44,3.53][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  if any('brick' in m.name.lower() or 'Timber' in m.name or m.get('token')=='Local_LabLead' for m in o.data.materials):errors.append(o.name+' obsolete finish')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for other in obs:
    if o==other or not other.name.startswith(barriers):continue
    count+=1
    if cache[o.name].overlap(cache[other.name]):errors.append(o.name+' intersects '+other.name)
 collision(('Side_tank_shell',),('Modern_','Cupboard_','Bench_','Rooflight_'))
 collision(('Modern_roof_deck',),('Chemical_stack_iron','Cupboard_','Side_tank_shell','Rooflight_glazing'))
 collision(('Analyzer_','Terminal_','Electronic_balance','Balance_weigh'),('Sash_','Modern_','Gravity_water','Water_supply','Bench_flask','Sink_'))
 collision(('Terminal_',),('Analyzer_',))
 collision(('Cupboard_exhaust',),('Modern_', 'Rooflight_'))
 collision(('Service_line','Service_valve','Service_gauge'),('Modern_ribbon','Modern_upper_panel','Modern_frame','Rooflight_','Cupboard_','Analyzer_'))
 collision(('Exterior_door_',),('Bench_', 'Side_tank_', 'Cupboard_'))
 def clear(prefix,p,q):
  nonlocal count
  start=Vector((p[0],-p[2],p[1]));delta=Vector((q[0],-q[2],q[1]))-start
  for o in obs:
   if not o.name.startswith(prefix):continue
   count+=1
   if cache[o.name].ray_cast(start,delta.normalized(),delta.length)[0] is not None:errors.append('Bore blocked '+o.name)
 clear(('Chemical_stack_iron',),(-1.35,3.2,3.25),(-1.35,5.9,3.25))
 clear(('Sink_','Bench_slate'),(1.20,1.4,.91),(1.20,.88,.91))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'LOD envelope, clear aisle, tank/shell, roof penetrations, instrument and hood clearances, open stack/sink; static scoped checks.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_chemical_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Chemical_G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_chemical_g2.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CHEMICAL_G2_BUILD_COMPLETE',json.dumps(metrics))
