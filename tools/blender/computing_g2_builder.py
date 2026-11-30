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
spec=json.loads((root/'docs/asset-workflow/reviews/computing-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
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
teal=status_material('Emissive_LedTeal')

def cut(ob,cutter):
 mod=ob.modifiers.new('Service_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)

def ceramic(b,n,p,r,h,m):
 if b.lod=='far':return turned(b,n,p,[(0,r*.67),(.20*h,r),(.40*h,r*.60),(h,r*.48)],m)
 return insulator(b,n,p,r,h,m)

def build(lod):
 random.seed(301102);col=bpy.data.collections['computing_g1_'+lod+'_editable'];col.name='computing_g2_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 protected=[o for o in col.objects if o.get('assembly') in ['Foundation','RoomShell','Glazing','EntryDoors'] or o.name.startswith(('Door_display','Card_reader','Reader_window','Equipment_plinth'))];before=signature(protected)
 for o in list(col.objects):
  if o not in protected:bpy.data.objects.remove(o,do_unlink=True)
 # Three front-service compute racks; rear coolant panels visible through west glass.
 b.group='ComputerRacks'
 for z in [.82,1.92,3.02]:
  B('Rack_floor',(-1.18,.53,z),(1.0,.10,.96),dark)
  B('Rack_cap',(-1.18,2.69,z),(1.0,.09,.96),steel)
  for zz in [z-.455,z+.455]:B('Rack_side',(-1.18,1.61,zz),(.98,2.12,.032),sheet)
  B('Rack_rear',(-1.66,1.61,z),(.032,2.12,.88),dark)
  for x in [-1.69,-.69]:
   for zz in [z-.435,z+.435]:B('Rack_stile',(x,1.62,zz),(.045,2.14,.04),steel)
  for j in range(10):
   y=.69+j*.194
   B('Compute_blade',(-1.16,y,z),(.86,.157,.84),dark)
   B('Compute_front',(-.718,y,z),(.018,.148,.80),enamel)
   for zz in ([] if lod=='far' else [z-.34,z+.34]):B('Blade_handle',(-.692,y,zz),(.035,.09,.021),steel)
   # Visible rear service/status strips, with distinct lights rather than a painted stripe.
   B('Rear_blade_strip',(-1.687,y,z),(.020,.143,.77),sheet)
   b.group='Indicators'
   for k in range(4):B('HPC_status',(-1.704,y,z-.27+k*.18),(.01,.035,.050),status_red if k==3 and j%3==0 else status_green)
   b.group='ComputerRacks'
  b.group='Indicators'
  for zz in [z-.426,z+.426]:B('HPC_teal_edge',(-1.722,1.64,zz),(.012,1.94,.018),teal)
  b.group='ComputerRacks'
  # Pair of vertical rack coolant pipes alongside the rear face, clear of status rows.
  for dz in [-.36,.36]:
   b.tube('Rack_coolant_spine',[(-1.752,.62,z+dz),(-1.752,2.60,z+dz)],.020,polish)
   for y in ([] if lod=='far' else [.68,2.50]):ring(b,surface,'Rack_spine_clamp',(-1.752,y,z+dz),(0,1,0),.021,.037,.038,steel)
  B('Leak_tray',(-1.19,.487,z),(1.06,.015,1.00),steel)
 # Paired supply/return overhead manifold, each with an independent rack branch.
 b.group='Static'
 for q,xx in enumerate([-1.60,-1.73]):
  yy=2.82+q*.12
  b.tube('Coolant_header',rounded_path([(1.16,2.58,.40+q*.15),(1.16,yy,.40+q*.15),(xx,yy,.40+q*.15),(xx,yy,3.49)],.075,4 if lod=='near' else 2),.030,steel)
  for z in [.82,1.92,3.02]:
   zz=z+(-.36 if q==0 else .36)
   b.tube('Rack_hose',rounded_path([(xx,yy,zz),(-1.752,yy,zz),(-1.752,2.60,zz)],.04,4 if lod=='near' else 2),.018,cable)
   if lod!='far':ring(b,surface,'Header_branch_collar',(xx,yy,zz),(0,0,1),.030,.041,.05,steel)
   ring(b,surface,'Rack_quick_coupling',(-1.752,2.61,zz),(0,1,0),.019,.033,.064,polish)
  for z in [1.2,2.55]:
   B('Header_hanger',(xx,2.995,z),(.035,.10 if q else .30,.045),steel)
 # CDU enclosure: inner back plate, open inspection side behind clear outer pane.
 b.group='CoolingPlant'
 B('CDU_base',(1.22,.54,1.67),(1.02,.12,1.36),steel)
 B('CDU_back',(.74,1.57,1.67),(.035,1.96,1.28),sheet)
 for z in [1.03,2.31]:B('CDU_end',(1.22,1.57,z),(.96,1.96,.035),enamel)
 cdu_top=B('CDU_top',(1.22,2.57,1.67),(1.02,.075,1.36),enamel)
 for x,z in [(.89,1.43),(.89,1.91),(1.45,1.40),(1.45,1.90)]:
  cutter=b.cyl('CDU_bore',(x,2.57,z),.042,.20,dark);cut(cdu_top,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
 for z in [1.06,2.28]:B('CDU_window_stile',(1.71,1.57,z),(.045,1.96,.045),steel)
 B('CDU_window',(1.73,1.58,1.67),(.012,1.86,1.17),clear)
 # Twin vertical canned pumps on feet, smooth casings and flanged discharge.
 for z in [1.25,2.08]:
  B('Pump_foot',(1.27,.65,z),(.40,.10,.36),dark)
  b.cyl('Pump_body',(1.27,.93,z),.125,.45,steel)
  b.group='CoolantPumps';b.cyl('Pump_motor',(1.27,1.23,z),.108,.14,dark);b.group='CoolingPlant'
  for y in [.74,1.12]:ring(b,surface,'Pump_flange',(1.27,y,z),(0,1,0),.08,.15,.040,polish)
  b.tube('Pump_outlet',rounded_path([(1.27,.85,z),(1.53,.85,z),(1.53,1.49,z)],.07,3),.035,polish)
  b.tube('Pump_inlet',[(1.27,.74,z),(.93,.74,z)],.030,steel)
 b.tube('Pump_return_header',[(.93,.74,1.25),(.93,.74,2.08)],.027,steel)
 b.tube('Pump_return_exchanger',rounded_path([(.93,.74,1.67),(.88,.74,1.67),(.88,1.53,1.67),(.945,1.53,1.67)],.035,3),.025,steel)
 # Plate pack above pumps with visible repeating exchanger plates and bolted frame.
 for z in [1.48,1.86]:B('Exchanger_support',(1.04,1.38,z),(.61,.04,.06),steel)
 B('Exchanger_pack',(1.12,1.77,1.67),(.36,.75,.62),dark)
 for k in range(12 if lod=='near' else 6):B('Exchanger_plate',(1.12,1.43+k*(.06 if lod=='near' else .12),1.67),(.40,.019,.66),polish)
 for z in [1.37,1.97]:
  b.cyl('Exchanger_tie',(1.31,1.77,z),.018,.81,steel)
  b.tube('Pump_exchanger_link',[(1.53,1.49,1.25 if z<1.6 else 2.08),(1.53,1.49,z),(1.32,1.49,z)],.030,polish)
 # Filter / compact expansion vessel in the free side space above pump height.
 b.cyl('Filter_body',(1.48,1.94,2.12),.085,.50,steel)
 b.cyl('Expansion_vessel',(1.44,2.23,1.19),.12,.32,enamel)
 b.tube('Expansion_connection',rounded_path([(1.44,2.07,1.19),(1.44,1.55,1.19),(1.53,1.55,1.19),(1.53,1.49,1.25)],.035,3),.018,steel)
 b.tube('Filter_connection',[(1.48,1.69,2.12),(1.48,1.49,2.12),(1.53,1.49,2.08)],.018,steel)
 b.tube('Filter_return',rounded_path([(1.48,2.19,2.12),(1.48,2.29,2.12),(1.12,2.29,2.12),(1.12,2.29,1.99),(1.12,2.12,1.99)],.04,3),.018,steel)
 # Secondary pipes meet the overhead header at rear bulkhead; primary goes to roof.
 for z in [.40,.55]:
  b.tube('CDU_secondary_riser',rounded_path([(1.16,2.58,z),(1.16,2.69,z),(1.45,2.69,z),(1.45,2.69,1.40 if z<.5 else 1.9),(1.45,2.07,1.40 if z<.5 else 1.9),(1.32,2.07,1.40 if z<.5 else 1.9)],.06,3),.027,steel)
 for z in [1.43,1.91]:
  b.tube('Primary_riser',[(.95,2.10,z),(.89,2.10,z),(.89,3.31,z)],.033,cable)
  ring(b,surface,'Primary_gland',(.89,2.58,z),(0,1,0),.034,.060,.06,steel)
 # Backup power bay behind and twin-panel operator console ahead of CDU.
 b.group='Static'
 B('UPS_cabinet',(1.25,1.24,.64),(.93,1.50,.61),enamel)
 for y in [.70,.78,.86]:B('UPS_vent',(.771,y,.64),(.022,.035,.48),dark)
 B('Console_pedestal',(1.22,.82,2.95),(.53,.68,.55),sheet)
 B('Console_top',(1.20,1.19,2.95),(.94,.07,1.07),enamel)
 for z in [2.68,3.21]:
  B('Display_stand',(1.49,1.44,z),(.05,.44,.055),steel)
  B('Flat_display',(1.42,1.67,z),(.06,.48,.47),dark)
  B('Display_face',(1.384,1.68,z),(.012,.40,.41),screen)
  b.group='Indicators'
  for j in range(4):B('Dashboard_trace',(1.376,1.81-j*.08,z-.015*(j%2)),(.008,.017,.30-.07*(j%2)),teal)
  b.group='Static'
 B('Keyboard',(.93,1.26,2.95),(.32,.055,.77),dark)
 if lod!='far':
  for x in [.84,.92,1.00]:
   for k in range(11):B('Key',(x,1.294,2.62+k*.062),(.046,.016,.04),enamel)
 # Four-fan dry-cooler skid fills the roof, with primary connections in the central gap.
 b.group='Roof'
 deck=B('Roof_deck',(0,3.075,1.96),(3.92,.10,3.90),sheet)
 for z in [1.43,1.91]:
  cutter=b.cyl('Bore',(.89,3.075,z),.045,.30,dark);cut(deck,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
  ring(b,surface,'Roof_flashing',(.89,3.14,z),(0,1,0),.034,.07,.04,steel)
 for x in [-1.93,1.93]:B('Roof_fascia',(x,3.10,1.96),(.07,.18,3.88),paint)
 for z in [.04,3.88]:B('Roof_fascia',(0,3.10,z),(3.84,.18,.07),paint)
 for z in [.30,1.25,2.64,3.60]:B('Skid_rail',(0,3.18,z),(3.75,.09,.07),steel)
 for x in [-.84,.84]:
  for z in [.79,3.08]:
   for xx in [x-.49,x+.49]:
    for zz in [z-.47,z+.47]:B('Skid_mount',(xx,3.245,zz),(.15,.055,.15),dark)
   B('Cooler_body',(x,3.405,z),(1.30,.28,1.20),enamel)
   for xx in [x-.66,x+.66]:
    B('Cooler_coil',(xx,3.40,z),(.018,.24,1.10),dark)
    for k in range(14 if lod=='near' else 7):B('Cooler_fin',(xx,3.40,z-.50+k*(.077 if lod=='near' else .154)),(.022,.23,.014),steel)
   ring(b,surface,'Fan_cowl',(x,3.555,z),(0,1,0),.40,.445,.050,steel)
   b.cyl('Fan_aperture',(x,3.548,z),.40,.008,dark)
   b.group='CondenserFans';b.cyl('Fan_hub',(x,3.561,z),.08,.025,steel)
   for k in range(5):
    a=k*math.tau/5;b.beam('Fan_blade',(x+.08*math.cos(a),3.565,z+.08*math.sin(a)),(x+.36*math.cos(a+.32),3.565,z+.36*math.sin(a+.32)),.09,steel,depth=.012)
   b.group='Roof'
   for off in [-.30,-.15,0,.15,.30]:B('Fan_guard',(x+off,3.59,z),(.012,.012,2*math.sqrt(.423**2-off**2)),dark)
   B('Fan_cross',(x,3.59,z),(.845,.012,.015),dark)
 # Flow/return headers feed both cooler banks, supported above the service deck.
 for j,zz in enumerate([1.58,2.22]):
  b.tube('Primary_roof_header',[(.89,3.31,1.43 if j==0 else 1.91),(.89,3.31,zz),(-1.18,3.31,zz)],.028,steel)
  for x in [-.84,.70]:
   ring(b,surface,'Cooler_gland',(x,3.31,1.40 if j==0 else 2.47),(0,0,1),.026,.045,.06,steel)
   b.tube('Cooler_branch',[(x,3.31,zz),(x,3.31,1.42 if j==0 else 2.45)],.025,cable)
  for x in [-1.05,.25]:B('Header_support',(x,3.235,zz),(.07,.10,.07),steel)
 # Added external ventilation grilles and paired small service pipes above windows.
 b.group='Static'
 for side in [-1,1]:
  for z in [.77,1.95,3.13]:
   B('Wall_vent_frame',(side*1.937,.73,z),(.024,.36,.90),steel)
   B('Wall_vent_recess',(side*1.952,.73,z),(.009,.30,.82),dark)
   for j in range(5 if lod!='far' else 3):
    B('Wall_vent_louvre',(side*1.963,.61+j*(.06 if lod!='far' else .12),z),(.016,.017,.83),steel)
  for y in [2.71,2.86]:
   points=rounded_path([(side*1.920,y,.39),(side*1.962,y,.39),(side*1.962,y,3.51),(side*1.920,y,3.51)],.025,3 if lod=='near' else 2)
   # Small service tubing uses a modest radial count; cross-section retained at every LOD.
   n=10 if lod=='near' else 8 if lod=='medium' else 6
   pts=[Vector(v) for v in points];verts=[]
   for i,v in enumerate(pts):
    tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
    u=Vector((0,1,0));w=tangent.cross(u).normalized()
    verts.extend(tuple(v+.016*(u*math.cos(k*math.tau/n)+w*math.sin(k*math.tau/n))) for k in range(n))
   faces=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pts)-1) for k in range(n)]
   faces += [tuple(range(n-1,-1,-1)),tuple((len(pts)-1)*n+k for k in range(n))]
   smooth(b.mesh('Window_service_pipe',verts,faces,steel))
   for z in [.39,3.51]:B('Window_pipe_entry',(side*1.941,y,z),(.032,.063,.065),steel)
  for z in [.77,1.95,3.13]:
   B('Window_pipe_spacer',(side*1.94,2.785,z),(.030,.245,.042),steel)
   B('Window_pipe_clip',(side*1.982,2.785,z),(.014,.23,.025),dark)
 assert signature(protected)==before,'Approved shell/foundation altered'
 for o in col.objects:
  if o not in protected:
   for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Approved Computing G1 foundation, shell, glazing, doors, wall displays and plinths.'}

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
 collision(('Rack_','CDU_','Pump_','Console_','UPS_'),('Wall_','Column','Viewing_pane','Rear_panel','Front_panel'))
 collision(('Rack_hose',),('Rack_hose','Rack_cap','Rack_side','Viewing_pane'))
 collision(('Coolant_header',),('Roof_deck','Coolant_header','Column','CDU_top'))
 collision(('Primary_riser',),('Roof_deck','CDU_top'))
 collision(('Window_service_pipe',),('Viewing_pane','Window_rail','Column','Window_service_pipe'))
 collision(('Wall_vent_frame','Wall_vent_louvre'),('Column','Viewing_pane'))
 collision(('Fan_blade','Fan_hub'),('Fan_cowl','Fan_guard','Cooler_body'))
 collision(('Pump_body','Pump_motor','Filter_body','Expansion_vessel'),('Exchanger_pack','CDU_window','CDU_end'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD envelopes, aisle, rack/shell, hoses, headers, primary roof bores, pump/exchanger and static fan clearances. Intentional pipe endpoint joins excluded.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_hpc.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Computing_G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_hpc.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('COMPUTING_G2_BUILD_COMPLETE',json.dumps(metrics))
