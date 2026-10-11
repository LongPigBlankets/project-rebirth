"""Mechanical Room G1: manual transmission demonstrator and fitting bench."""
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
spec=json.loads((root/'docs/asset-workflow/reviews/mechanical-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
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

def wheel(b,name,p,r,width,mat,axis='z'):
 ring(b,surface,name+'_rim',p,(0,0,1) if axis=='z' else (1,0,0),r*.82,r,width,mat)
 b.cyl(name+'_hub',p,r*.22,width*1.35,steel,axis=axis)
 for i in range(6):
  t=i*math.tau/6;dx,dy=math.cos(t),math.sin(t)
  q=(p[0]+dx*r*.9,p[1]+dy*r*.9,p[2]) if axis=='z' else(p[0],p[1]+dy*r*.9,p[2]+dx*r*.9)
  b.beam(name+'_spoke',p,q,r*.105,mat,depth=width*.65)

def gear(b,name,p,r,thick,teeth,axis='y'):
 n=teeth*4;verts=[]
 for h in [-thick/2,thick/2]:
  for k in range(n):
   t=k*math.tau/n;rr=r*(1 if k%4 in [1,2] else .83)
   verts.append((p[0]+rr*math.cos(t),p[1]+h,p[2]+rr*math.sin(t)) if axis=='y' else (p[0]+h,p[1]+rr*math.sin(t),p[2]+rr*math.cos(t)))
 o=b.mesh(name,verts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],steel)
 c=b.cyl('Temporary_gear_bore',p,r*.20,thick+.08,iron,axis=axis);cut(o,c);bpy.data.objects.remove(c,do_unlink=True)
 return o

def build(lod):
 random.seed(300901);col=bpy.data.collections['forge_g1_'+lod+'_editable'];col.name='mechanical_g1_'+lod+'_editable';b=Build(lod,col,iron,concrete);B=b.box
 b.cyl=lambda n,p,r,length,m=None,axis='y':cylinder(b,n,p,r,length,m or iron,axis)
 keep=('Independent_concrete_raft','Rear_brick_','Rear_door_','Rear_iron_','Side_brick_','Timber_post','Post_shoe','Eave_beam','Corner_knee','Front_tie','Roof_sheet','Standing_seam','Roof_purlin','Category_fascia')
 for o in list(col.objects):
  if not o.name.startswith(keep):bpy.data.objects.remove(o,do_unlink=True)
 for o in list(col.objects):
  if o.name.startswith('Side_brick_') and bounds(o)[1][0]<0:bpy.data.objects.remove(o,do_unlink=True)
 protected=[o for o in col.objects if not o.name.startswith(('Independent_concrete_raft','Category_fascia'))];before=signature(protected)
 for o in col.objects:
  if o.name.startswith('Independent_concrete_raft'):o['assembly']='Foundation'
  elif o.get('assembly')!='Roof':o['assembly']='RoomShell'
  if o.name.startswith('Category_fascia'):
   o.data.materials.clear();o.data.materials.append(paint)
   for v in o.data.vertices:v.co.z-=.19;v.co.y-=.16
 # Close former chimney hole using the same roof construction.
 b.group='Roof';xa,xb=-1.79,-.91;za,zb=2.81,3.69
 verts=[(x,3.40-z*.13+dy,z) for dy in [-.025,.025] for x,z in [(xa,za),(xb,za),(xb,zb),(xa,zb)]]
 b.mesh('Roof_aperture_infill',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],sheet)
 for x in [-1.75,-1.30]:b.beam('Roof_infill_seam',(x,3.40-za*.13+.04,za),(x,3.40-zb*.13+.04,zb),.025,sheet)
 b.group='RoomShell'
 for z in [.23,3.72]:
  B('Open_side_lower_post',(-1.84,.66,z),(.16,.72,.16),wood)
  B('Open_side_post_foot',(-1.84,.34,z),(.21,.08,.21),iron)
 for x in [1.84]:
  B('Timber_window_sill',(x,1.43,1.98),(.11,.09,3.66),wood)
  B('Timber_boarding',(x,1.22,1.98),(.07,.38,3.66),wood)
  for z in [.82,1.98,3.12]:
   B('Mechanical_casement',(x,2.08,z),(.025,1.16,1.08),glass)
   for zz in [z-.54,z+.54]:B('Casement_stile',(x,2.08,zz),(.06,1.22,.04),iron)
   B('Casement_divider',(x,2.08,z),(.055,.035,1.08),iron)
  B('Casement_head',(x,2.70,1.98),(.09,.07,3.67),wood)
  for z in [.30,1.43,2.55,3.65]:B('Window_support_post',(x,1.86,z),(.065,1.68,.065),wood)
 # Two timber sliding door leaves stay parked beside the front work opening.
 for x in [-1.38,1.38]:
  B('Open_front_door_leaf',(x,1.59,3.82),(.80,2.42,.06),wood)
  for y in [.47,2.65]:B('Door_iron_strap',(x,y,3.86),(.74,.055,.024),iron)
  b.beam('Door_diagonal_brace',(x-.32,.55,3.864),(x+.32,2.56,3.864),.05,iron)
 B('Door_sliding_rail',(0,2.79,3.88),(3.73,.06,.055),iron)
 # Stairs: only change to the shared foundation, not a floating stair on top of a slab.
 b.group='Foundation';c=B('Temporary_steps',(0,.15,3.78),(1.40,.4,.64),iron)
 for o in col.objects:
  if o.name.startswith('Independent_concrete_raft'):cut(o,c)
 bpy.data.objects.remove(c,do_unlink=True)
 B('Entrance_low_step',(0,.075,3.87),(1.36,.15,.24),concrete)
 B('Entrance_high_step',(0,.15,3.605),(1.36,.30,.29),concrete)
 # Left-side rigid test bed: all machinery clear of central walk-through.
 b.group='Static';cx=-1.20
 for x in [-1.65,-.75]:
  for z in [1.06,3.20]:
   B('Bedplate_foot',(x,.335,z),(.20,.07,.22),iron)
   B('Bedplate_pedestal',(x,.46,z),(.15,.18,.16),paint)
 B('Test_bedplate',(cx,.58,2.13),(1.10,.08,2.46),iron)
 for x in [-1.53,-.87]:B('Bedplate_T_slot',(x,.626,2.13),(.034,.012,2.30),steel)
 for z in [1.10,1.98,3.08]:
  B('Spindle_pedestal',(cx,.84,z),(.28,.44,.22),paint)
  ring(b,surface,'Spindle_bearing',(cx,1.18,z),(0,0,1),.047,.105,.15,iron)
  B('Bearing_base',(cx,1.06,z),(.33,.08,.20),steel)
  for x in [cx-.12,cx+.12]:b.cyl('Bearing_bolt',(x,1.11,z),.022,.035,steel)
 # Upper countershaft, bearings and posts behind the belt plane.
 for z in [1.16,1.74]:
  B('Countershaft_foot',(-1.65,.34,z),(.20,.08,.18),iron)
  B('Countershaft_upright',(-1.65,1.38,z),(.075,2.08,.075),iron)
  B('Countershaft_bracket',(-1.425,2.245,z),(.53,.075,.10),iron)
  b.beam('Countershaft_knee',(-1.65,1.90,z),(-1.20,2.245,z),.05,iron)
  ring(b,surface,'Countershaft_bearing',(cx,2.36,z),(0,0,1),.034,.079,.095,steel)
 b.group='Countershaft';b.cyl('Upper_shaft',(cx,2.36,1.45),.033,.83,steel,axis='z');wheel(b,'Upper_pulley',(cx,2.36,1.45),.245,.17,iron)
 b.group='BrakeWheel';b.cyl('Drive_spindle',(cx,1.18,1.96),.045,2.38,steel,axis='z');wheel(b,'Lower_pulley',(cx,1.18,1.45),.245,.17,iron)
 wheel(b,'Brake_drum',(cx,1.18,2.65),.43,.16,iron)
 # Exposed gear pair: lower shaft drives a separate reversing layshaft.
 # It does not gear together the already belt-coupled shafts.
 spur_gear(b,'Drive_spur_gear',(cx,1.18,1.83),.025,32,.07,steel,math.pi/2)
 b.group='GearLayshaft'
 spur_gear(b,'Driven_spur_gear',(cx,1.855,1.83),.025,22,.07,steel,-math.pi/2+math.pi/22,bore=.036)
 b.cyl('Gear_layshaft',(cx,1.855,2.035),.035,.48,steel,axis='z')
 b.group='Static'
 B('Gear_stand_foot',(-1.65,.34,2.18),(.20,.08,.22),iron)
 B('Gear_stand_upright',(-1.65,1.03,2.18),(.08,1.38,.08),iron)
 B('Gear_stand_crossarm',(-1.43,1.735,2.18),(.55,.09,.14),paint)
 b.beam('Gear_stand_knee',(-1.65,1.45,2.18),(cx,1.735,2.18),.045,iron)
 ring(b,surface,'Gear_layshaft_bearing',(cx,1.855,2.18),(0,0,1),.036,.08,.13,iron)
 # Belt is a thin closed capsule with straight vertical runs tangent to equal pulleys.
 b.group='BeltRun';n=20 if lod=='near' else 12;path=[]
 for y,start in [(2.36,0),(1.18,math.pi)]:
  path.extend((cx+.247*math.cos(start+i*math.pi/n),y+.247*math.sin(start+i*math.pi/n)) for i in range(n+1))
 verts=[(x,y,1.45+dz) for dz in [-.068,.068] for x,y in path];nn=len(path)
 b.mesh('Leather_flat_belt',verts,[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)],leather)
 # Hand crank remains low and reachable, on the incoming spindle end.
 b.group='HandCrank';b.cyl('Crank_hub',(cx,1.18,.76),.072,.10,steel,axis='z')
 b.beam('Crank_arm',(cx,1.18,.72),(cx+.32,1.18,.72),.055,iron)
 b.cyl('Crank_grip',(cx+.32,1.18,.62),.045,.22,wood,axis='z')
 # Two independently read spring balances hold the lower semicircular rope wrap.
 b.group='Static'
 for x in [-1.76,-.64]:
  B('Balance_stand_foot',(x,.335,2.86),(.15,.07,.24),iron)
  B('Balance_stand',(x,1.27,2.86),(.05,1.80,.05),iron)
 B('Balance_crosshead',(cx,2.16,2.86),(1.18,.06,.06),iron)
 for x in [cx-.446,cx+.446]:
  b.beam('Balance_hanger',(x,2.16,2.86),(x,2.16,2.65),.025,iron)
  b.cyl('Spring_balance_body',(x,1.91,2.65),.050,.42,brass)
  B('Spring_balance_scale',(x,1.91,2.702),(.042,.29,.009),steel)
  for y in [1.80,1.88,1.96,2.04]:B('Balance_scale_tick',(x,y,2.709),(.030,.006,.004),iron)
  b.beam('Balance_top_eye',(x,2.12,2.65),(x,2.16,2.65),.018,steel)
 ropepath=[(cx-.446,1.70,2.65),(cx-.446,1.18,2.65)]
 ropepath += [(cx+.446*math.cos(math.pi+i*math.pi/(30 if lod=='near' else 16)),1.18+.446*math.sin(math.pi+i*math.pi/(30 if lod=='near' else 16)),2.65) for i in range(1,(30 if lod=='near' else 16)+1)]
 ropepath += [(cx+.446,1.70,2.65)];b.tube('Brake_fibre_rope',ropepath,.016,rope)
 # Right fitting bench, vice, precision plate, spare gears and supported tool board.
 for x in [.80,1.68]:
  for z in [.56,3.25]:B('Bench_leg',(x,.70,z),(.10,.80,.10),wood)
 B('Bench_top',(1.25,1.15,1.90),(1.10,.10,3.03),wood)
 B('Bench_lower_shelf',(1.25,.50,1.90),(.99,.07,2.85),wood)
 for z in [.85,2.97]:B('Bench_crossbar',(1.25,.72,z),(.99,.08,.08),iron)
 B('Vice_base',(.97,1.245,.83),(.42,.09,.40),iron)
 B('Vice_moving_carriage',(.73,1.355,.83),(.09,.20,.32),iron)
 B('Vice_fixed_body',(.99,1.36,.86),(.24,.16,.32),paint)
 for x in [.73,1.04]:B('Vice_jaw',(x,1.48,.83),(.065,.13,.36),steel)
 b.cyl('Vice_screw',(.86,1.32,.83),.028,.65,steel,axis='x')
 b.cyl('Vice_handle',(.57,1.32,.83),.015,.28,steel,axis='y')
 B('Inspection_plate',(1.25,1.235,1.56),(.65,.07,.50),iron)
 for z in [1.40,1.70]:B('Gauge_block',(1.27,1.31,z),(.19,.08,.08),steel)
 gear(b,'Spare_gear_large',(1.18,1.245,2.35),.245,.08,18)
 gear(b,'Spare_gear_small',(1.45,1.235,2.88),.16,.06,12)
 for z in [1.90,3.21]:B('Tool_board_post',(1.70,1.80,z),(.06,1.20,.06),wood)
 B('Tool_board',(1.72,1.92,2.55),(.055,.88,1.38),wood)
 for i,z in enumerate([2.03,2.28,2.53,2.78,3.03]):
  b.cyl('Tool_hook',(1.65,2.154,z),.010,.10,steel,axis='x')
  ring(b,surface,'Spanner_hanging_eye',(1.65,2.14,z),(1,0,0),.025,.045,.025,steel)
  b.beam('Hanging_spanner',(1.65,2.105,z),(1.65,1.725,z),.035,steel)
  ring(b,surface,'Spanner_ring',(1.65,1.69,z),(1,0,0),.025,.045,.025,steel)
 # Externally hung spare pulleys on robust side-wall brackets below glazing.
 b.group='RoomShell'
 for side,z in [(1,1.97)]:
  B('Spare_pulley_mount',(side*1.89,1.25,z),(.08,.17,.18),iron)
  wheel(b,'Wall_spare_pulley',(side*1.96,1.25,z),.265,.04,iron,axis='x')
 assert signature(protected)==before,'Retained shell surfaces changed'
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Retained right/rear brick, timber and roof geometry/UV/weathering; removed left wall, category fascia and stair notch excluded.'}

def check(b):
 errors=[];count=0;obs=list(b.col.objects)
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 trees={o.name:tree(o) for o in obs}
 for o in obs:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>3.601:errors.append(o.name+' outside envelope')
  if not o.name.startswith(('Independent_concrete_raft','Entrance_')) and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering')
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for p in obs:
    if o==p or not p.name.startswith(barriers):continue
    count+=1
    if trees[o.name].overlap(trees[p.name]):errors.append(o.name+' intersects '+p.name)
 collision(('Leather_flat_belt',),('Countershaft_upright','Countershaft_knee','Countershaft_bracket','Spindle_pedestal','Roof_','Timber_','Side_brick_'))
 collision(('Brake_drum','Brake_fibre_rope'),('Balance_stand','Spindle_pedestal','Test_bedplate','Roof_','Side_brick_'))
 collision(('Bench_','Vice_','Tool_'),('Roof_','Timber_post','Side_brick_','Window_support_'))
 collision(('Crank_arm','Crank_grip'),('Spindle_','Test_bedplate','Side_brick_'))
 collision(('Wall_spare_pulley',),('Side_brick_','Timber_boarding','Mechanical_casement'))
 collision(('Category_fascia',),('Roof_sheet','Roof_aperture','Standing_seam'))
 collision(('Drive_spur_gear',),('Driven_spur_gear',))
 collision(('Drive_spur_gear','Driven_spur_gear'),('Countershaft_','Spindle_','Gear_stand_','Leather_flat_belt','Roof_','Test_bedplate'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD envelope, centre aisle, static belt/support clearance, drum/rope/support and bench/shell clearances; no motion simulation.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_mechanical.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Mechanical_G1_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_mechanical.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('MECHANICAL_G1_BUILD_COMPLETE',json.dumps(metrics))
