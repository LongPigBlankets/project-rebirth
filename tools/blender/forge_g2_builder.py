"""TL3–4 Forge G2: enclosed furnace and powered equipment on the approved mount."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from pipe_shapes import rounded_path
from contract_checks import anchors
import industrial_finishes as finishes
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/forge-g2/scoped-contract.json').read_text());source=root/spec['base_source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
m={n:finishes.bind(finishes.material(root,n,'workshop','workshops',3),root,n) for n in ['FineConcrete','SatinSteel','SheetGrey','WorkingSteel','PolishedMetal']}
concrete=m['FineConcrete'];satin=m['SatinSteel'];sheet=m['SheetGrey'];steel=m['WorkingSteel'];polished=m['PolishedMetal']
iron=next(x for x in bpy.data.materials if x.get('token')=='Local_ForgedIron');blue=bpy.data.materials['Forge_MetallurgyBlue']
blue.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.42

def coords(o):return [(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices]
def bounds(o):
 ps=coords(o);return [min(v[i] for v in ps) for i in range(3)],[max(v[i] for v in ps) for i in range(3)]
def overlap(a,b,c,d,tol=.004):return all(min(b[i],d[i])-max(a[i],c[i])>tol for i in range(3))
def signature(obs):
 return hashlib.sha256(json.dumps([(o.name,coords(o),[list(p.vertices) for p in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs],sort_keys=True).encode()).hexdigest()

def build(lod):
 random.seed(290927);col=bpy.data.collections['forge_g1_'+lod+'_editable'];col.name='forge_g2_'+lod+'_editable';b=Build(lod,col,iron,concrete);B=b.box
 protected=[o for o in col.objects if o.name.startswith(('Independent_concrete_raft','Side_brick_wall','Stack_foundation','Stack_front_below','Flue_inlet_lintel')) or (o.name.startswith('Chimney_iron_strap') and max(v.co.z for v in o.data.vertices)<4.45)];before=signature(protected)
 for o in list(col.objects):
  if o.get('assembly')=='Crank' or o.name.startswith(('Vice_','Hung_tongs','Tool_','Coal_bin_','Stored_coal','Anvil_stump','Hearth_','Ash_tray','Coke_bed','Coal_lump','Hollow_gathering_hood','Hood_','Blower_','Intake_guard','Continuous_blast_pipe','Rear_brick_pier','Rear_door_lintel')):
   bpy.data.objects.remove(o,do_unlink=True);continue
  # Sheet and structural upgrades touch only named surfaces. Shared masonry is retained.
  new=None
  if o.name.startswith(('Timber_post','Eave_beam','Front_tie','Corner_knee','Roof_purlin','Blower_stand','Blower_casing')):new=satin
  if o.name.startswith(('Roof_sheet','Standing_seam','Hollow_gathering_hood','Hood_neck')):new=sheet
  if new:
   o.data.materials.clear();o.data.materials.append(new)
   for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
  # Keep the anvil as a manual finishing station beside the narrower quench tank.
  if o.name.startswith('Anvil_'):
   for v in o.data.vertices:
    x,y,z=v.co.x,v.co.z,-v.co.y;v.co=(.85-(z-2.23),-(3.16+(x-.86)),y)
  if o.name.startswith('Quench_'):
   for v in o.data.vertices:v.co.x=1.55+(v.co.x-1.18)*.5
 b.group='Static'
 # Bolted steel corner posts have bearing plates and clearly connected knees.
 for x in [-1.84,1.84]:
  for z in [.23,3.72]:
   B('Post_bearing_plate',(x,1.035,z),(.22,.03,.22),steel)
   if lod!='far':
    for dx in [-.075,.075]:
     for dz in [-.075,.075]:b.cyl('Post_anchor',(x+dx,1.065,z+dz),.018,.025,steel)
  for z,y in [(.27,3.15),(3.65,2.78)]:B('Roof_knee_plate',(x,y,z),(.18,.20,.035),steel)
 def pipe(name,points,r=.023,mat=None):return b.tube(name,rounded_path(points,.10,6 if lod=='near' else 3),r,mat or iron)
 from forge_furnace import build as furnace
 furnace(b,root,satin,sheet,steel,iron,blue)
 # Frame is independently founded; a compact powered H-press replaces the hand bench.
 B('Press_foundation',(1.14,.36,2.08),(1.20,.12,1.23),concrete)
 B('Press_base',(1.14,.47,2.08),(1.09,.10,1.10),satin)
 for x in [.68,1.60]:
  B('Press_upright',(x,1.48,2.06),(.18,1.92,.48),satin)
  B('Press_blue_column_face',(x,1.64,2.31),(.185,1.36,.025),blue)
  B('Press_column_foot',(x,.55,2.06),(.30,.08,.64),steel)
  for z in [1.79,2.33]:
   if lod!='far':b.cyl('Press_anchor',(x,.615,z),.027,.04,steel)
 # Bolster mechanically spans the columns and supports the lower tool die.
 B('Press_bolster',(1.14,1.09,2.06),(1.02,.18,.52),satin)
 B('Lower_die',(1.14,1.245,2.06),(.34,.13,.36),steel)
 # Four crown pieces leave a genuine through-hole for the piston rod.
 for x in [.84,1.44]:B('Crown_shoulder',(x,2.49,2.06),(.46,.18,.62),satin)
 for z in [1.82,2.30]:B('Crown_bridge',(1.14,2.49,z),(.14,.18,.14),satin)
 b.cyl('Hydraulic_cylinder',(1.14,2.755,2.06),.17,.35,blue)
 # Cylinder's mounting flange is annular so the ram is not drawn through a solid cap.
 from curved_shapes import segments
 n=segments(.22,lod);verts=[]
 for y in [2.58,2.625]:
  for r in [.072,.22]:verts.extend((1.14+r*math.cos(i*math.tau/n),y,2.06+r*math.sin(i*math.tau/n)) for i in range(n))
 faces=[]
 for i in range(n):
  j=(i+1)%n;faces.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i)])
 b.mesh('Cylinder_mount_flange',verts,faces,steel)
 b.cyl('Cylinder_end_cap',(1.14,2.945,2.06),.18,.03,steel)
 if lod!='far':
  for dx in [-.145,.145]:
   for dz in [-.145,.145]:b.cyl('Cylinder_flange_bolt',(1.14+dx,2.64,2.06+dz),.017,.03,steel)
 # Axial piston is intentionally inside the cylinder bore; die space stays open.
 b.group='PressRam'
 b.cyl('Polished_ram',(1.14,2.34,2.06),.055,.62,polished)
 B('Guided_crosshead',(1.14,2.015,2.06),(.70,.15,.38),steel)
 B('Upper_die',(1.14,1.875,2.06),(.34,.13,.36),steel)
 b.group='Static'
 for x in [.766,1.514]:B('Ram_guide',(x,1.96,2.06),(.015,.65,.40),steel)
 # Separate reservoir/pump behind press. Both pressure and return hoses are connected.
 B('Hydraulic_pack_feet',(1.25,.34,1.02),(.83,.08,.68),steel)
 B('Hydraulic_reservoir',(1.25,.61,1.02),(.82,.46,.66),sheet)
 B('Reservoir_lid',(1.25,.855,1.02),(.85,.03,.69),steel)
 b.cyl('Powerpack_motor',(1.39,1.05,.97),.13,.35,blue)
 b.cyl('Oil_fill_cap',(.99,.92,.89),.052,.10,steel)
 B('Hydraulic_pump',(1.38,1.26,.97),(.22,.15,.23),satin)
 B('Hydraulic_valve_block',(.62,1.39,2.53),(.14,.25,.25),satin)
 B('Valve_mount_bracket',(.66,1.31,2.37),(.08,.09,.26),steel)
 pipe('Pump_pressure',[(1.47,1.26,.97),(1.47,1.26,1.43),(.50,1.26,1.43),(.50,1.26,2.53),(.57,1.27,2.53)],.023)
 pipe('Pump_return',[(.69,1.38,2.43),(.50,1.38,2.40),(.50,1.38,1.44),(1.10,1.38,1.44),(1.10,.88,1.15)],.026)
 pipe('Cylinder_pressure',[(.58,1.52,2.48),(.48,1.68,2.48),(.48,2.82,2.48),(1.14,2.82,2.48),(1.14,2.82,2.23)],.023)
 pipe('Cylinder_return',[(.66,1.46,2.65),(.52,1.46,2.72),(.52,2.66,2.72),(1.38,2.66,2.72),(1.38,2.66,2.06),(1.31,2.66,2.06)],.023)
 # Hand lever lies to the side of the hot tooling and has a real valve pivot.
 b.cyl('Control_pivot',(.62,1.39,2.70),.035,.08,steel,axis='z')
 b.beam('Control_lever',(.62,1.39,2.74),(.62,1.60,2.85),.018,steel)
 b.cyl('Lever_grip',(.62,1.62,2.85),.035,.10,iron)
 # Front finishing station and steel pedestal; no timber next to the hot tools.
 B('Anvil_pedestal_base',(.85,.36,3.16),(.63,.12,.65),satin)
 B('Anvil_pedestal',(.85,.61,3.16),(.38,.38,.42),satin)
 B('Anvil_pedestal_cap',(.85,.83,3.16),(.54,.06,.57),steel)
 # Small die/tool shelf on right pier, supported from its own feet.
 for z in [.32,.55]:B('Tool_shelf_leg',(1.62,.63,z),(.07,.66,.07),satin)
 B('Tool_shelf',(1.56,.99,.43),(.58,.08,.40),sheet)
 for x in [1.39,1.59,1.79]:B('Spare_die',(x,1.085,.43),(.13,.11,.19),steel)
 from forge_chimney import upgrade as upgrade_chimney
 upgrade_chimney(b,satin,steel,polished,iron)
 bpy.context.view_layer.update();assert signature(protected)==before,'Protected lower inlet, plinth or foundation changed'
 return b,{'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'unchanged':True}

def check(b):
 errors=[];count=0
 for o in b.col.objects:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>8.401:errors.append(o.name+' outside plot')
  if o.get('assembly')=='ForgeStack':
   if lo[0]<-1.84 or hi[0]>-.86 or lo[2]<2.76 or hi[2]>3.74:errors.append(o.name+' outside stack allowance')
  elif hi[1]>6.301:errors.append(o.name+' outside normal height')
  if not o.name.startswith('Independent_concrete_raft'):
   count+=1
   if overlap(lo,hi,[-.45,.315,0],[.45,2.44,3.70]):errors.append(o.name+' blocks aisle')
 # Distinct engineering zones catch unrelated equipment interpenetrations.
 press=[o for o in b.col.objects if o.name.startswith(('Press_','Crown_','Hydraulic_cylinder','Cylinder_mount','Polished_ram','Guided_crosshead','Upper_die','Lower_die','Ram_guide'))]
 others=[o for o in b.col.objects if o.name.startswith(('Quench_','Anvil_','Roof_','Standing_seam','Front_tie','Eave_beam','Hollow_gathering_hood'))]
 for ob in press:
  a,d=bounds(ob)
  for other in others:
   lo,hi=bounds(other);count+=1
   if overlap(a,d,lo,hi):errors.append(ob.name+' intersects '+other.name)
 # Hydraulic hoses must clear structural steel; only their terminal fittings mate.
 from mathutils.bvhtree import BVHTree
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 hoses=[o for o in b.col.objects if o.name.startswith(('Pump_pressure','Pump_return','Cylinder_pressure','Cylinder_return'))]
 structure=[o for o in b.col.objects if o.name.startswith(('Press_upright','Crown_','Roof_','Eave_beam','Front_tie','Polished_ram','Guided_crosshead','Upper_die','Lower_die'))]
 for hose in hoses:
  ht=tree(hose)
  for ob in structure:
   count+=1
   if ht.overlap(tree(ob)):errors.append(hose.name+' intersects '+ob.name)
 # Test the new furnace using actual triangles: an AABB alone cannot represent
 # the loading bore, the cut burner penetrations or the hollow exhaust loft.
 furnace=[o for o in b.col.objects if o.name.startswith(('Furnace_','Burner_','Gas_manifold','Gas_control_','Gas_cabinet_','Host_gas_','Casing_','Loading_frame_'))]
 barriers=[o for o in b.col.objects if o.name.startswith(('Press_','Crown_','Roof_','Side_brick_wall','Anvil_','Quench_','Hydraulic_'))]
 for ob in furnace:
  ft=tree(ob)
  for other in barriers:
   count+=1
   if ft.overlap(tree(other)):errors.append(ob.name+' intersects '+other.name)
 shell=[o for o in b.col.objects if o.name.startswith(('Furnace_steel_shell','Furnace_refractory_lining','Furnace_loading_frame'))]
 def ray_clear(objects,p,q,label):
  nonlocal count
  start=Vector((p[0],-p[2],p[1]));end=Vector((q[0],-q[2],q[1]));delta=end-start
  for ob in objects:
   count+=1
   if tree(ob).ray_cast(start,delta.normalized(),delta.length)[0] is not None:errors.append(label+' blocked by '+ob.name)
 for y in [1.32,1.52,1.72]:
  for z in [1.98,2.17,2.36]:ray_clear(shell,(-.49,y,z),(-1.51,y,z),'Furnace loading mouth')
 for z in [1.96,2.38]:
  for dx in [-.035,0,.035]:ray_clear(shell,(-1.47+dx,2.5,z),(-1.47+dx,1.6,z),'Burner bore')
 for x in [-1.0,-.92,-.84]:ray_clear(shell,(x,2.30,2.33),(x,1.70,2.33),'Furnace exhaust aperture')
 stacks=[o for o in b.col.objects if o.get('assembly')=='ForgeStack']
 for x in [-1.50,-1.35,-1.20]:
  for y in [2.43,2.49,2.55]:ray_clear(stacks,(x,y,2.80),(x,y,3.14),'Chimney inlet')
 for dx,dz in [(0,0),(.12,0),(-.12,0),(0,.12),(0,-.12)]:ray_clear(stacks,(-1.35+dx,2.65,3.25+dz),(-1.35+dx,8.08,3.25+dz),'Open metal chimney bore')
 ray_clear(stacks,(-1.35,8.12,3.25),(-.89,8.12,3.25),'Rain cap exhaust gap')
 flue=next(o for o in b.col.objects if o.name.startswith('Furnace_hollow_exhaust'))
 for other in b.col.objects:
  if other.name.startswith(('Burner_','Gas_manifold','Furnace_burner')):
   count+=1
   if tree(flue).overlap(tree(other)):errors.append(flue.name+' intersects '+other.name)
 # Crown aperture and lower/upper die opening are real empty space.
 for ob in b.col.objects:
  a,d=bounds(ob)
  if ob.name.startswith('Crown_'):
   count+=1
   if overlap(a,d,[1.08,2.395,2.0],[1.20,2.585,2.12]):errors.append(ob.name+' obstructs cylinder bore')
  if ob.name.startswith(('Press_','Ram_guide','Upper_die','Lower_die')):
   count+=1
   if overlap(a,d,[.99,1.32,1.90],[1.29,1.80,2.22]):errors.append(ob.name+' blocks die opening')
 assert not errors,errors
 return {'checks':count,'failures':errors,'die_gap_m':.50,'roof_clearance_at_cylinder_m':round(3.40-2.06*.13-.025-max(bounds(o)[1][1] for o in b.col.objects if o.name.startswith(('Hydraulic_cylinder','Cylinder_end_cap'))),3),'scope':'Bounds, aisle, furnace/equipment separation, loading mouth, burner and chimney apertures, flue/service separation, die/crown openings and hydraulic hose intersections; static pose only'}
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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_forge_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_forge_g2.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FORGE_G2_BUILD_COMPLETE',json.dumps(metrics))
