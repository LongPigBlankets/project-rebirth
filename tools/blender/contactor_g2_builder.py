"""TL2 brick packed scrubber, fixed four-port contract and inspectable internals."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from access_guards import guard,gate,stair_landing,validate as validate_guards
from separation_shapes import bounds,surf,cut
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from masonry_uv import shared_planar_uv
from tray_shapes import shell_sector
from vessel_heads import spherical_head
from contract_checks import transform
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/contactor-g2';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');satin=mat('Local_SatinSteel');brass=mat('Accent_Brass');paint=mat('Local_CleanEnamel');concrete=mat('Local_FineConcrete');glass=mat('Shared_Glass');black=mat('Accent_CableBlack');sheet=mat('Local_SheetGrey')
ceramic=bpy.data.materials.new('Contactor_Stoneware');ceramic.use_nodes=True;bs=ceramic.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.43,.37,.27,1);bs.inputs['Roughness'].default_value=.64
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r,m=iron):return hollow_path(b,n,rounded_path(pts,max(.10,r*1.5),8 if b.lod=='near' else 5),r,max(.008,r-.014),m)
def flange(b,n,p,d,r):return ring(b,surf,n,p,d,r-.014,r+.07,.055,iron,32 if b.lod=='near' else 16)
def shift_z(ob,dz=-.3):
 for v in ob.data.vertices:v.co.y-=dz
 return ob
def build(lod):
 random.seed(92002);col=bpy.data.collections.new('contactor_g2_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,satin,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 b.group='Foundation';slab=B('Shared_concrete_slab',(0,.175,0),(5.60,.35,5.60),concrete)
 for x,z,w in [(-2.3,0,.46),(2.3,-.15,.76)]:cut(slab,B('Temporary_low_gas_recess',(x,.36,z),(1.65,.28,w),iron))
 from industrial_finishes import concrete_uv
 concrete_uv(slab)
 b.group='Frame'
 for x in [-1.18,1.18]:
  for z in [-1.48,.88]:
   B('Column_foot',(x,.40,z),(.42,.10,.42),iron);B('Column_web',(x,1.24,z),(.07,1.58,.19),iron)
   for dz in [-.10,.10]:B('Column_flange',(x,1.24,z+dz),(.22,1.58,.045),iron)
   for dx in [-.14,.14]:b.cyl('Foot_anchor',(x+dx,.48,z),.025,.09,steel)
 for z in [-1.48,.88]:
  B('Support_crossbeam',(0,2.05,z),(2.55,.18,.16),iron)
  b.beam('Frame_brace',(-1.18,.51,z),(1.18,1.92,z),.075,iron)
 for x in [-1.18,1.18]:B('Support_crossbeam',(x,2.05,-.3),(.16,.18,2.52),iron)
 ring(b,surf,'Vessel_bearing',(0,2.09,-.3),(0,1,0),.86,.99,.10,iron,64)
 for x,z in [(-1.18,-1.48),(-1.18,.88),(1.18,-1.48),(1.18,.88)]:
  d=Vector((x,0,z+.3)).normalized();b.beam('Bearing_spoke',(d.x*.95,2.05,d.z*.95-.3),(x,2.05,z),.10,iron)
 # Sealed circulating inventory under the shell; suction and draw have separate bores.
 b.group='Tank';tank=B('Liquor_tank',(0,.82,-.3),(2,.88,1.4),sheet);cut(tank,B('Temporary_tank_cavity',(0,.87,-.3),(1.94,.91,1.34),iron));B('Tank_bottom',(0,.405,-.3),(1.96,.05,1.36),sheet);B('Tank_lid',(0,1.29,-.3),(2.08,.08,1.48),iron)
 for x in [-.88,-.44,0,.44,.88]:
  for z in [-.96,.36]:b.cyl('Tank_lid_bolt',(x,1.36,z),.025,.06,steel)
 # Hollow curved vessel heads, four bolted barrel courses and lap rivets.
 shells=[]
 for group,start in [('ShellFront',0),('ShellBack',math.pi)]:
  b.group=group
  for y0,y1,m in [(2.1,3.55,satin),(3.55,5.1,satin),(5.1,6.65,satin),(6.65,7.35,satin),(7.35,8,paint)]:shells.append(shift_z(shell_sector(b,'Riveted_shell',y0,y1,.877,.9,start,start+math.pi,m)))
  for y in [2.13,3.55,5.1,6.65,7.98]:
   shift_z(shell_sector(b,'Course_band',y-.045,y+.045,.899,.944,start,start+math.pi,iron))
   for i in range(16 if lod=='near' else 8):
    t=start+(i+.5)*math.pi/(16 if lod=='near' else 8);d=Vector((math.cos(t),0,math.sin(t)));b.tube('Course_bolt',[(d.x*.948,y,d.z*.948-.3),(d.x*.980,y,d.z*.980-.3)],.016,steel)
  for y in [2.4+i*.28 for i in range(20)]:
   t=start+.25;b.tube('Lap_seam_rivet',[(.903*math.cos(t),y,.903*math.sin(t)-.3),(.926*math.cos(t),y,.926*math.sin(t)-.3)],.012,steel)
 b.group='BottomHead';head=shift_z(spherical_head(b,'Curved_bottom_head',2.1,.9,.50,.02,.11,satin))
 for v in head.data.vertices:v.co.z=4.2-v.co.z
 b.group='Roof';dome=shift_z(spherical_head(b,'Curved_mist_dome',8,.9,.38,.02,.065,satin));shells.append(dome)
 pipe(b,'Relief_neck',[(0,8.36,-.3),(0,8.52,-.3)],.065,steel)
 b.group='VentFlap';b.cyl('Weighted_relief_cap',(0,8.55,-.3),.11,.065,iron)
 # True hollow stoneware rings: representative ring size/density for readable internal views.
 b.group='Packing';n={'near':8,'medium':8,'far':6}[lod];layers={'near':22,'medium':16,'far':10}[lod];pitch={'near':.17,'medium':.22,'far':.29}[lod];rr=pitch*.38;hh=3.5/layers/2
 vertices=[];faces=[]
 for layer in range(layers):
  y=2.665+(layer+.5)*3.5/layers
  for ix in range(-6,7):
   for iz in range(-6,7):
    x=ix*pitch;z=iz*pitch
    if math.hypot(x,z)+rr>.81:continue
    centre=Vector((x,y,z-.3));axis=Vector((0,1,0));u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u);off=len(vertices)
    for h,r in [(-hh,rr*.71),(-hh,rr),(hh,rr),(hh,rr*.71)]:
     for i in range(n):vertices.append(tuple(centre+axis*h+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))))
    for j in range(4):
     for i in range(n):faces.append((off+j*n+i,off+j*n+(i+1)%n,off+((j+1)%4)*n+(i+1)%n,off+((j+1)%4)*n+i))
 b.mesh('Hollow_stoneware_rings',vertices,faces,ceramic)
 for y in [2.64,6.24]:
  ring(b,surf,'Packing_support_ring',(0,y,-.3),(0,1,0),.81,.879,.05,iron,48)
  for x in [-.72+i*.12 for i in range(13)]:
   extent=math.sqrt(.85**2-x*x);b.beam('Open_packing_grid',(x,y,-.3-extent),(x,y,-.3+extent),.032,steel,depth=.045)
 # Open distributor troughs and nipples let gas rise through the intervening spaces.
 b.group='Distributor'
 for x in [-.48,-.24,0,.24,.48]:
  length=2*math.sqrt(.78**2-x*x);B('Distributor_trough_floor',(x,6.44,-.3),(.105,.02,length),steel)
  for dx in [-.06,.06]:B('Distributor_trough_wall',(x+dx,6.49,-.3),(.018,.12,length),steel)
  for zz in [-.3-length/2,-.3+length/2]:B('Distributor_trough_end',(x,6.49,zz),(.13,.12,.018),steel)
  for iz in range(-3,4):
   z=-.3+iz*.18
   if abs(iz*.18)>length/2-.06:continue
   floor=next(o for o in reversed(list(col.objects)) if o.name.startswith('Distributor_trough_floor'));cut(floor,b.cyl('Temporary_drip_bore',(x,6.44,z),.013,.08,steel))
   pipe(b,'Drip_nipple',[(x,6.44,z),(x,6.34,z)],.014,steel)
 pipe(b,'Distributor_feed_header',[(-.65,6.59,-.3),(.65,6.59,-.3)],.045,steel)
 for x in [-.48,-.24,0,.24,.48]:pipe(b,'Feed_branch',[(x,6.59,-.3),(x,6.52,-.3)],.020,steel)
 # Demister grid shown as open mesh, not a gas-blocking solid disk.
 b.group='Demister'
 for y in [7.48,7.70]:
  ring(b,surf,'Demister_retaining_ring',(0,y,-.3),(0,1,0),.81,.877,.045,steel,48)
  spacing=.08 if lod=='near' else .13
  for j in range(-10,11):
   x=j*spacing
   if abs(x)>.81:continue
   ext=math.sqrt(.83**2-x*x)
   b.beam('Mist_mesh_x',(x,y,-.3-ext),(x,y,-.3+ext),.008,steel)
   b.beam('Mist_mesh_z',(-ext,y,x-.3),(ext,y,x-.3),.008,steel)
 for t in [i*math.tau/12 for i in range(12)]:pipe(b,'Mist_knitted_wire',[(.77*math.cos(t),7.48,.77*math.sin(t)-.3),(.69*math.cos(t+.2),7.59,.69*math.sin(t+.2)-.3),(.77*math.cos(t),7.70,.77*math.sin(t)-.3)],.009,steel)
 b.group='GasPipes'
 pipe(b,'Gas_inlet',[(-3,.45,0),(-1.80,.45,0),(-1.80,2.35,0),(-.65,2.35,0)],.175,steel)
 pipe(b,'Gas_outlet',[(.70,7.91,-.3),(1.85,7.91,-.3),(1.85,.45,-.3),(1.85,.45,0),(3,.45,0)],.175,steel)
 for ob in shells:
  cut(ob,b.cyl('Temporary_inlet_bore',(-.86,2.35,0),.205,.65,steel,axis='x'))
  cut(ob,b.cyl('Temporary_outlet_bore',(.88,7.91,-.3),.205,.65,steel,axis='x'))
 for p,d in [((-2.965,.45,0),(1,0,0)),((2.965,.45,0),(1,0,0)),((-1.1,2.35,0),(1,0,0)),((1.08,7.91,-.3),(1,0,0))]:flange(b,'Gas_flange',p,d,.175)
 for y in [1.4,3.3,5.4,7.3]:
  flange(b,'Downcomer_union',(1.85,y,-.3),(0,1,0),.175)
  b.beam('Outlet_wall_bracket',(1.18,y-.13,.88) if y<2 else (.885,y-.13,-.3),(1.85,y-.13,-.3),.065,iron)
 b.group='DamperLever';b.beam('Damper_handle',(1.85,1.40,-.51),(2.2,1.4,-.51),.04,brass)
 # Motor and centrifugal pump on one shared bedplate, with a protected belt drive.
 b.group='PumpSkid';B('Pump_bedplate',(1.60,.46,1.70),(1.65,.18,1.10),iron)
 for x in [1.1,2.05]:
  for z in [1.40,1.98]:B('Machine_foot',(x,.61,z),(.24,.16,.14),iron)
 b.cyl('Ribbed_motor',(1.10,.91,1.70),.255,.56,paint,axis='z')
 for i in range(12):
  t=i*math.tau/12;b.beam('Motor_cooling_rib',(1.10+.259*math.cos(t),.91+.259*math.sin(t),1.43),(1.10+.259*math.cos(t),.91+.259*math.sin(t),1.98),.026,iron)
 pump=b.cyl('Pump_volute',(2.05,.91,1.70),.255,.32,steel,axis='z')
 cut(pump,b.cyl('Temporary_pump_suction',(2.05,.91,1.52),.076,.18,steel,axis='z'))
 cut(pump,b.cyl('Temporary_pump_discharge',(2.05,1.13,1.70),.076,.19,steel))
 for x in [1.10,2.05]:b.tube('Drive_shaft',[(x,.91,1.92),(x,.91,2.13)],.035,steel)
 b.group='CirculatingPump'
 for x in [1.10,2.05]:
  b.group='CirculatingPump' if x==1.10 else 'PumpRotor';b.cyl('Drive_pulley',(x,.91,2.10),.17,.06,iron,axis='z')
 b.group='PumpSkid'
 for y in [.735,1.085]:b.beam('Drive_belt',(1.10,y,2.1),(2.05,y,2.1),.04,black,depth=.012)
 for x in [1.10,2.05]:ring(b,surf,'Belt_wrap',(x,.91,2.10),(0,0,1),.169,.182,.04,black,32)
 B('Belt_guard_top',(1.575,1.18,2.18),(1.38,.04,.12),iron)
 for x in [.9,1.18,1.46,1.74,2.02,2.28]:B('Belt_guard_bar',(x,.91,2.20),(.018,.51,.025),iron)
 B('Belt_guard_lower',(1.575,.66,2.18),(1.38,.04,.12),iron)
 for x in [.9,2.28]:b.beam('Belt_guard_foot',(x,.55,2.18),(x,.66,2.18),.045,iron)
 B('Motor_terminal_box',(1.10,1.21,1.70),(.22,.16,.24),iron)
 b.group='LiquidPipes'
 pipe(b,'Pump_suction',[(.65,.91,.35),(.65,.91,1.22),(2.05,.91,1.22),(2.05,.91,1.56)],.06,steel)
 pipe(b,'Pump_delivery',[(2.05,1.08,1.70),(2.05,1.42,1.70),(1.45,1.42,1.20),(1.45,1.42,.2),(1.45,6.59,.2),(.50,6.59,.2),(0,6.59,-.3)],.055,steel)
 for ob in shells:cut(ob,b.cyl('Temporary_recycle_entry',(.78,6.59,.2),.075,.65,steel,axis='x'))
 cut(tank,b.cyl('Temporary_tank_suction',(.65,.91,.40),.078,.25,steel,axis='z'))
 for y in [2.5,4.8,6.35]:b.beam('Recycle_riser_clip',(.735,y,.20),(1.45,y,.20),.04,iron)
 pipe(b,'Fresh_media',[(0,.65,3),(0,.65,.30)],.055,steel);cut(tank,b.cyl('Temporary_media_entry',(0,.65,.40),.073,.3,steel,axis='z'));flange(b,'Media_connection',(0,.65,2.965),(0,0,1),.055)
 pipe(b,'Liquid_seal_leg',[(0,1.67,-.3),(0,.55,-.3)],.105,steel)
 lid=next(o for o in col.objects if o.name.startswith('Tank_lid'));cut(lid,b.cyl('Temporary_seal_lid_bore',(0,1.29,-.3),.126,.2,steel))
 pipe(b,'Spent_draw',[(-.65,.65,-.95),(-.65,.65,-1.85),(-2,.65,-1.85),(-2,.65,-3)],.075,steel);cut(tank,b.cyl('Temporary_spent_entry',(-.65,.65,-1.0),.091,.30,steel,axis='z'));flange(b,'Spent_connection',(-2,.65,-2.965),(0,0,1),.075)
 # Small handwheel on blowdown line and a pressure gauge on pump delivery.
 ring(b,surf,'Draw_valve',(-.65,.65,-1.4),(0,0,1),.060,.11,.15,brass,24)
 b.tube('Valve_stem',[(-.65,.7,-1.4),(-.65,.99,-1.4)],.022,brass);ring(b,surf,'Valve_wheel',(-.65,1.0,-1.4),(0,1,0),.10,.12,.025,iron,24)
 b.group='Access'
 # Gallery at distributor height and a lower manway platform; hatch allows ladder emergence.
 for y in [2.18,6.60]:
  deck=B('Service_platform',(-.52,y,1.0),(1.75,.08,1.15),iron)
  cut(deck,b.cyl('Temporary_vessel_clearance',(0,y,-.3),.935,.30,iron))
  cut(deck,B('Temporary_ladder_hatch',(-1.08,y,1.10),(.56,.3,.67),iron))
  for x in [-1.32,.25]:
   anchor=((-1.18 if x<0 else 1.18),y-.65,.88) if y<3 else ((-.64 if x<0 else .2),y-.65,(.32 if x<0 else .56))
   b.beam('Platform_support',anchor,(x,y-.06,1.45),.065,iron)
  guard(b,'Platform_outer',[(-1.37,.45),(-1.37,1.55),(.33,1.55),(.33,.60)],y+.04,iron)
  guard(b,'Platform_back',[(-1.37,.45),(-.62,.45)],y+.04,iron)
  guard(b,'Ladder_well',[(-.77,.74),(-1.38,.74),(-1.38,1.46),(-.77,1.46)],y+.04,iron,toe=False)
  gate(b,'Ladder_side_gate',(-.77,.76),(-.77,1.44),y+.04,iron)
 for x in [-1.34,-.82]:b.beam('Ladder_upright',(x,.35,1.10),(x,7.63,1.10),.045,iron)
 for i in range(23):b.beam('Ladder_rung',(-1.34,.55+i*.27,1.10),(-.82,.55+i*.27,1.10),.028,iron)
 for y in [1.1,3.6,5.8]:
  b.beam('Ladder_bracket',(-1.18,y,.88) if y<2 else (-.64,y,.33),(-.82,y,1.10),.045,iron)
 # Closed front manway and distributor access; real radial necks bore into the shell.
 b.group='ShellFront'
 for y,r in [(2.55,.235),(6.87,.16)]:
  direction=Vector((-.25,0,.968246));a=direction*.86+Vector((0,y,-.3));q=direction*1.02+Vector((0,y,-.3))
  pipe(b,'Manway_neck',[a,q],r,steel)
  for ob in shells:cut(ob,b.tube('Temporary_manway_bore',[tuple(a-direction*.08),tuple(q+direction*.04)],r-.006,steel))
  flange(b,'Manway_flange',q,direction,r)
  b.tube('Manway_cover',[tuple(q),tuple(q+direction*.055)],r+.045,satin)
  tangent=Vector((direction.z,0,-direction.x))
  for i in range(12 if lod=='near' else 6):
   t=i*math.tau/(12 if lod=='near' else 6);p=q+tangent*((r+.026)*math.cos(t))+Vector((0,(r+.026)*math.sin(t),0));b.tube('Manway_bolt',[tuple(p+direction*.055),tuple(p+direction*.08)],.014,iron)
 b.group='Instruments'
 B('Gauge_board',(-.5,1.48,.61),(.55,.64,.06),sheet)
 for x in [-.7,-.3]:b.beam('Gauge_board_bracket',(x,1.18,.4),(x,1.18,.61),.04,iron)
 b.tube('Tank_gauge_case',[(-.5,1.61,.64),(-.5,1.61,.72)],.115,brass)
 b.tube('Tank_gauge_dial',[(-.5,1.61,.72),(-.5,1.61,.726)],.095,ceramic)
 b.beam('Gauge_needle',(-.5,1.61,.73),(-.54,1.67,.73),.010,iron)
 for y in [.56,1.13]:pipe(b,'Tank_sight_tap',[(-.75,y,.37),(-.75,y,.53)],.018,brass)
 b.tube('Tank_sight_glass',[(-.75,.56,.53),(-.75,1.13,.53)],.026,glass)
 for x in [-.79,-.71]:b.beam('Sight_guard',(x,.53,.53),(x,1.16,.53),.015,brass)
 B('Electrical_box',(1.18,1.42,.94),(.32,.34,.15),iron)
 b.tube('Motor_power_cable',[(1.18,1.42,1.03),(1.18,1.45,1.18),(1.10,1.45,1.70),(1.10,1.28,1.70)],.014,black)
 for y in [2.85,4.5,6.2]:
  pipe(b,'Shell_pressure_tap',[(-.64,y,.30),(-.89,y,.51)],.020,brass)
  b.tube('Shell_gauge',[(-.89,y,.51),(-.94,y,.56)],.06,brass)
 for ob in col.objects:
  if any(m in [satin,steel,paint,sheet] for m in ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.002 or hi[i]>[3,8.6,3][i]+.002 for i in range(3)):errors.append(ob.name+' outside envelope')
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks surface attributes')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 pipes=[o for o in b.col.objects if o.name.startswith(('Gas_inlet','Gas_outlet','Pump_suction','Pump_delivery','Fresh_media','Spent_draw'))]
 targets=[o for o in b.col.objects if o.name.startswith(('Riveted_shell','Curved_mist_dome','Service_platform','Ladder_','Column_','Frame_brace','Support_crossbeam','Ribbed_motor','Shared_concrete_slab'))]
 cache={o.name:tree(o) for o in pipes+targets}
 for p in pipes:
  for t in targets:
   count+=1
   if cache[p.name].overlap(cache[t.name]):errors.append(p.name+' intersects '+t.name)
 for i,p in enumerate(pipes):
  for q in pipes[i+1:]:
   count+=1
   if cache[p.name].overlap(cache[q.name]):errors.append(p.name+' intersects '+q.name)
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD bounds and surface attributes; process pipe pairs and actual shell/access/frame/motor triangle clearances. Intended fitted joints excluded. Static engineering review, not exhaustive process or motion certification.'}

metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0}
 for group in sorted({ob['assembly'] for ob in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src['assembly']!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
   if group in ['CirculatingPump','PumpRotor','DamperLever','VentFlap']:par.matrix_world=transform([1.10,.91,2.10] if group=='CirculatingPump' else [2.05,.91,2.10] if group=='PumpRotor' else [1.85,1.4,-.51] if group=='DamperLever' else [0,8.55,-.3],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'contactor_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('contactor_g2_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'contactor_g2.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CONTACTOR_G2_COMPLETE',json.dumps(metrics))
