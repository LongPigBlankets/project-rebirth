"""Computing G1: sealed air-cooled computer room in the workshop attachment envelope."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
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
spec=json.loads((root/'docs/asset-workflow/reviews/computing-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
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


from modern_room_shell import build as room_shell
from electrical_shapes import insulator,turned
copper=shared_materials.material(root,"Shared_Copper","workshop");cable=shared_materials.material(root,"Accent_CableBlack","workshop");porcelain=shared_materials.material(root,"Local_ElectricalPorcelain","workshop")
clear=shared_materials.material(root,'Local_LabSashGlass','workshop')
clear.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.18
clear.surface_render_method='DITHERED'
screen=shared_materials.material(root,'Local_LabBottleGreen','workshop')
yellow=shared_materials.material(root,"Accent_SafetyYellow","workshop")

# Owner-requested TL3 status lamps: use existing beacon colours at modest emission.
def status_material(token):
 m=shared_materials.material(root,token,'workshop')
 entry=shared_materials.tokens.load(root).material(token)
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Emission Color'].default_value=(*entry['emission'],1)
 bs.inputs['Emission Strength'].default_value=.85
 return m
status_green=status_material('Emissive_BeaconGreen')
status_red=status_material('Emissive_BeaconRed')

def cut(ob,cutter):
 mod=ob.modifiers.new('Service_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)

def ceramic(b,n,p,r,h,m):
 if b.lod=='far':return turned(b,n,p,[(0,r*.67),(.20*h,r),(.40*h,r*.60),(h,r*.48)],m)
 return insulator(b,n,p,r,h,m)

def build(lod):
 random.seed(301001);col=bpy.data.collections['electrical_g1_'+lod+'_editable'];col.name='computing_g1_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 protected=[o for o in col.objects if o.get('assembly')=='Foundation'];before=signature(protected)
 for o in list(col.objects):
  if o not in protected:bpy.data.objects.remove(o,do_unlink=True)
 b.group='RoomShell'
 for x in [-1.87,1.87]:
  for z in [.14,3.78]:
   B('Column_base',(x,.34,z),(.22,.08,.23),steel)
   B('Column',(x,1.67,z),(.12,2.60,.12),steel)
  B('Eave',(x,2.99,1.96),(.15,.14,3.80),steel)
 # Broad sealed viewing wall; panes are separate so the cutaway can remove them.
 for x in [-1.88,1.88]:
  for z in [.77,1.95,3.13]:
   B('Wall_sill',(x,.71,z),(.09,.72,1.12),enamel)
   B('Wall_header',(x,2.77,z),(.09,.35,1.12),paint)
   for y in [1.09,2.57]:B('Window_rail',(x,y,z),(.115,.06,1.14),steel)
   for zz in [z-.58,z+.58]:B('Window_mullion',(x,1.83,zz),(.115,1.54,.04),steel)
   b.group='Glazing';B('Viewing_pane',(x,1.83,z),(.014,1.42,1.11),clear);b.group='RoomShell'
 for x in [-1.41,1.41]:B('Rear_panel',(x,1.64,.10),(.94,2.68,.10),enamel)
 for x in [-.87,.87]:B('Rear_jamb',(x,1.49,.10),(.14,2.38,.16),steel)
 B('Rear_header',(0,2.75,.10),(1.60,.56,.10),enamel)
 for x in [-1.41,1.41]:B('Front_panel',(x,1.64,3.80),(.94,2.68,.10),paint)
 B('Front_header',(0,2.76,3.80),(1.60,.44,.10),paint)
 for x in [-.86,.86]:B('Front_jamb',(x,1.42,3.83),(.145,2.24,.14),steel)
 b.group='EntryDoors'
 for x in [-.394,.394]:
  B('Door_gasket',(x,1.42,3.82),(.787,2.19,.06),cable)
  B('Sealed_door',(x,1.42,3.858),(.751,2.15,.048),enamel)
  B('Door_window',(x,1.90,3.887),(.48,.52,.014),glass)
  B('Door_kickplate',(x,.54,3.889),(.69,.25,.012),steel)
  B('Door_handle',(x+(.23 if x<0 else -.23),1.25,3.927),(.025,.21,.035),steel)
 b.group='Static'
 B('Card_reader',(1.02,1.38,3.89),(.14,.22,.08),dark)
 B('Reader_window',(1.02,1.42,3.935),(.09,.06,.01),screen)
 # Wall-mounted computer screens beside exterior doors and workshop entrance.
 for x,z in [(-1.37,3.89),(1.37,3.89),(1.38,.195)]:
  B('Door_display_frame',(x,1.83,z),(.65,.52,.065),dark)
  B('Door_display_screen',(x,1.85,z+.036),(.56,.40,.008),screen)
  b.group='Indicators'
  for j in range(5):
   B('Door_display_text',(x-.045*(j%3),1.99-j*.061,z+.043),(.40-.075*(j%3),.014,.005),status_green)
  for j in range(3):B('Door_display_status',(x-.19+j*.19,1.65,z+.043),(.06,.023,.005),status_red if j==2 else status_green)
  b.group='Static'
 # Solid load-bearing side service plinths; aisle keeps original floor height.
 for x in [-1.20,1.20]:B('Equipment_plinth',(x,.39,1.93),(1.15,.18,3.25),sheet)
 b.group='ComputerRacks'
 for z in [1.02,2.45]:
  cx=-1.14
  B('Rack_back',(-.68,1.57,z),(.045,2.14,.98),sheet)
  B('Rack_base',(cx,.53,z),(.94,.10,1.02),dark)
  B('Rack_cap',(cx,2.65,z),(.98,.08,1.05),sheet)
  for zz in [z-.50,z+.50]:
   B('Rack_side',(cx,1.59,zz),(.94,2.08,.035),sheet)
   B('Rack_front_rail',(-1.61,1.59,zz),(.06,2.08,.045),dark)
  for j in range(7):
   y=.77+j*.245
   B('Server_drawer',(cx,y,z),(.85,.204,.91),enamel)
   B('Server_face',(-1.584,y,z),(.025,.194,.89),dark)
   for zz in [z-.37,z+.37]:B('Server_handle',(-1.622,y,zz),(.052,.115,.026),steel)
   for k in range(6 if lod=='near' else 3):
    B('Server_vent',(-1.603,y,z-.22+k*(.08 if lod=='near' else .16)),(.012,.125,.023),sheet)
   B('Server_status',(-1.602,y+.06,z+.30),(.014,.015,.03),screen)
  B('Patch_panel',(-1.586,2.49,z),(.05,.12,.88),enamel)
  for k in range(6 if lod!='far' else 3):
   zz=z-.34+k*(.13 if lod!='far' else .26)
   B('Patch_socket',(-1.618,2.49,zz),(.014,.045,.055),dark)
 # Front service faces point into the central aisle; rear grilles face the window.
 for o in col.objects:
  if o.get('assembly')=='ComputerRacks':
   for v in o.data.vertices:v.co.x=-2.28-v.co.x
   # Reflection changes face winding.
   for poly in o.data.polygons:poly.flip()
 for z in [1.02,2.45]:
  B('Rack_rear_exhaust',(-1.627,1.56,z),(.015,1.64,.77),dark)
  for j in range(16 if lod=='near' else 8):
   B('Rack_rear_slat',(-1.642,.80+j*(.10 if lod=='near' else .20),z),(.016,.018,.72),steel)
 # Repeated rear status panels face the windows; each lamp has a dark bezel.
 for z in [1.02,2.45]:
  for j in range(7):
   y=.98+j*.215
   B('Rack_light_panel',(-1.658,y,z),(.025,.10,.66),dark)
   for k in range(5):
    zz=z-.255+k*.1275
    B('Rack_lamp_bezel',(-1.676,y,zz),(.018,.067,.091),steel)
    b.group='Indicators'
    B('Server_window_lamp',(-1.688,y,zz),(.010,.046,.068),status_red if k==4 else status_green)
    b.group='ComputerRacks'
 # Covered distribution tray over rack line, vertical drop behind backs.
 b.group='Static'
 B('Cable_tray',(-.87,2.79,1.9),(.30,.085,3.3),steel)
 for z in [1.02,2.45]:
  B('Tray_bracket',(-1.365,2.79,z),(.95,.05,.05),steel)
  b.tube('Rack_cable_drop',[(-1.02,2.80,z),(-1.72,2.80,z),(-1.72,.54,z),(-1.62,.54,z)],.025,cable)
 # Console workstation on right, reachable from central aisle.
 for x in [.82,1.65]:
  for z in [2.36,3.33]:B('Desk_leg',(x,.78,z),(.06,.60,.06),steel)
 B('Desk_top',(1.22,1.10,2.85),(1.02,.075,1.14),enamel)
 B('Monitor_foot',(1.36,1.16,2.85),(.34,.05,.36),dark)
 B('Monitor_neck',(1.44,1.26,2.85),(.12,.19,.16),steel)
 B('CRT_casing',(1.40,1.51,2.85),(.54,.48,.66),enamel)
 B('CRT_bezel',(1.116,1.51,2.85),(.05,.44,.62),dark)
 B('CRT_screen',(1.087,1.53,2.85),(.012,.33,.49),screen)
 for j in range(6 if lod!='far' else 3):
  B('Screen_text',(1.079,1.64-j*.041,2.85-.055*(j%3)),(.008,.009,.32-.045*(j%3)),enamel)
 B('Keyboard',(.87,1.17,2.85),(.32,.07,.67),sheet)
 if lod!='far':
  for x in [.77,.84,.91,.98]:
   for j in range(10):B('Keycap',(x,1.21,2.58+j*.058),(.045,.015,.040),enamel)
 B('Tower_case',(1.38,.75,3.20),(.49,.50,.36),sheet)
 B('Tower_face',(1.126,.76,3.20),(.015,.43,.31),dark)
 for y in [.73,.84,.92]:B('Drive_slot',(1.113,y,3.20),(.012,.018,.23),steel)
 # Air handler and UPS in their own cabinets, at the back/right.
 for z,height in [(.72,1.95),(1.72,1.25)]:
  B('Utility_cabinet',(1.21,.48+height/2,z),(.95,height,.77),enamel)
  B('Utility_door',(.719,.48+height/2,z),(.025,height-.10,.66),sheet)
  for j in range(5 if lod!='far' else 3):B('Utility_louvre',(.696,.69+j*.075,z),(.02,.027,.48),dark)
  B('Utility_handle',(.682,1.25,z+.25),(.024,.17,.023),steel)
 B('Air_return_grille',(.688,2.14,.72),(.032,.28,.53),dark)
 for j in range(7):B('Return_slat',(.668,2.03+j*.035,.72),(.014,.012,.54),steel)
 B('Air_supply_duct',(1.21,2.64,.72),(.46,.43,.44),sheet)
 B('Air_supply_run',(1.20,2.82,1.79),(.42,.13,2.65),sheet)
 for z in [1.30,2.05,2.80]:
  B('Supply_diffuser',(.978,2.80,z),(.024,.08,.30),dark)
 # Paired refrigerant circuits directly behind each condenser, through bored roof.
 b.group='Roof'
 deck=B('Roof_deck',(0,3.075,1.96),(3.92,.10,3.90),sheet)
 for x in [-.96,-.76,.76,.96]:
  cutter=b.cyl('Temporary_roof_bore',(x,3.075,1.54),.038,.30,dark)
  cut(deck,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
  ring(b,surface,'Roof_flashing',(x,3.135,1.54),(0,1,0),.024,.060,.045,steel)
  b.tube('Refrigerant_roof_run',rounded_path([(x,2.93,1.54),(x,3.30,1.54),(x,3.30,1.375)],.06,3),.022,cable)
  ring(b,surface,'Condenser_gland',(x,3.30,1.369),(0,0,1),.023,.043,.045,steel)
 # Insulated services boxed in overhead trunk back to the air handler.
 b.group='Static'
 B('Refrigerant_trunk',(0,2.92,1.54),(2.06,.10,.12),sheet)
 B('Refrigerant_return',(1.15,2.92,1.12),(.28,.10,.96),sheet)
 B('Refrigerant_header',(.55,2.92,.72),(1.46,.10,.12),sheet)
 B('Refrigerant_drop',(1.21,2.64,.72),(.20,.55,.20),sheet)
 b.group='Roof'
 for x in [-1.93,1.93]:B('Roof_fascia',(x,3.10,1.96),(.07,.18,3.88),paint)
 for z in [.04,3.88]:B('Roof_fascia',(0,3.10,z),(3.84,.18,.07),paint)
 for x in [-1.05,0,1.05]:B('Roof_seam',(x,3.134,1.96),(.025,.02,3.80),steel)
 for z in [.34,1.22]:B('Plant_support_rail',(0,3.18,z),(3.75,.09,.075),steel)
 for x in [-.86,.86]:
  for xx in [x-.45,x+.45]:
   for z in [.34,1.22]:B('Condenser_mount',(xx,3.245,z),(.14,.05,.16),dark)
  B('Condenser_body',(x,3.405,.78),(1.18,.28,1.14),enamel)
  for xx in [x-.60,x+.60]:
   B('Condenser_coil',(xx,3.40,.78),(.018,.23,.95),dark)
   for k in range(12 if lod=='near' else 6):B('Coil_fin',(xx,3.40,.34+k*(.08 if lod=='near' else .16)),(.022,.22,.018),steel)
  ring(b,surface,'Fan_cowl',(x,3.555,.78),(0,1,0),.365,.405,.05,steel)
  # Opaque top opening is dark; separate stopped rotor above it.
  b.cyl('Fan_aperture',(x,3.548,.78),.366,.008,dark)
  b.group='CondenserFans';b.cyl('Fan_hub',(x,3.561,.78),.075,.025,steel)
  for k in range(4):
   a=k*math.pi/2
   b.beam('Fan_blade',(x+.07*math.cos(a),3.565,.78+.07*math.sin(a)),(x+.32*math.cos(a+.30),3.565,.78+.32*math.sin(a+.30)),.085,steel,depth=.013)
  b.group='Roof'
  for off in [-.24,-.12,0,.12,.24]:
   half=math.sqrt(.385**2-off**2)
   B('Fan_guard',(x+off,3.59,.78),(.013,.012,half*2),dark)
  B('Fan_guard_cross',(x,3.59,.78),(.77,.012,.015),dark)
 assert signature(protected)==before,'Approved foundation changed'
 for o in col.objects:
  if o not in protected:
   for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Approved Electrical G1 foundation and stairs only; new computing upper geometry.'}

def check(b):
 obs=list(b.col.objects);errors=[];count=0
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 trees={o.name:tree(o) for o in obs}
 for o in obs:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>3.601:errors.append(o.name+' outside envelope')
  if o.get('assembly') not in ['Foundation','EntryDoors'] and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering')
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for p in obs:
    if o==p or not p.name.startswith(barriers):continue
    count+=1
    if trees[o.name].overlap(trees[p.name]):errors.append(o.name+' intersects '+p.name)
 collision(('Rack_','Server_','Desk_','Utility_','CRT_'),('Wall_','Column','Viewing_pane','Rear_panel','Front_panel'))
 collision(('Refrigerant_riser','Refrigerant_roof_run'),('Roof_deck','Condenser_body','Refrigerant_roof_run','Computer'))
 collision(('Server_window_lamp','Rack_lamp_bezel'),('Viewing_pane','Column','Window_mullion'))
 collision(('Door_display_frame',),('Column','Front_jamb','Rear_jamb','Utility_cabinet'))
 collision(('Fan_blade','Fan_hub'),('Fan_cowl','Fan_guard','Condenser_body'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'Envelope, aisle, equipment/wall, refrigerant/roof and static fan/guard clearances at all LODs. Intentional mount joints excluded.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_computer.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Computing_G1_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_computer.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('COMPUTING_G1_BUILD_COMPLETE',json.dumps(metrics))
