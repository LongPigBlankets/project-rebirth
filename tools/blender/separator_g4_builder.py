"""Standalone TL5 flotation separator with two dewatering presses, editable LODs."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut,pipe,funnel,trough
from fabricated_ducts import ring
from mechanical_shapes import cylinder
from curved_shapes import smooth
from contract_checks import transform
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/separator-g4/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
concrete=mat('Local_FineConcrete');steel=mat('Local_SatinSteel');dark=mat('Local_DarkAlloy');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');copper=mat('Shared_Copper');black=mat('Accent_CableBlack');polish=mat('Local_PolishedMetal');yellow=mat('Accent_SafetyYellow');green=mat('Emissive_BeaconGreen');amber=mat('Emissive_BeaconAmber')
teal=mat('Emissive_LedTeal')
water=bpy.data.materials.new('Separator_ProcessWater');water.use_nodes=True;bs=water.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.07,.15,.14,.7);bs.inputs['Roughness'].default_value=.22;bs.inputs['Alpha'].default_value=.7
library=json.loads((root/'data/catalog/style_tokens.json').read_text());assert not asset_contract.port_problems(spec,library);ends=asset_contract.ports(spec,library)
def bolt(b,p,axis='y',r=.023):return b.cyl('Fastener',p,r,.038,dark,axis)
def flange(b,n,p,axis,r,outer=None):return ring(b,surf,n,p,axis,r,outer or r*1.4,.055,steel)
def motor(b,n,p,r=.20,length=.60):
 x,y,z=p;b.cyl(n+'_body',p,r,length,dark,axis='x')
 for side in [-1,1]:b.cyl(n+'_end',(x+side*length/2,y,z),r*1.08,.06,steel,axis='x')
 for i in range(8 if b.lod=='near' else 5):
  t=i*math.tau/(8 if b.lod=='near' else 5);b.beam(n+'_rib',(x-length*.43,y+(r+.018)*math.cos(t),z+(r+.018)*math.sin(t)),(x+length*.43,y+(r+.018)*math.cos(t),z+(r+.018)*math.sin(t)),.032,sheet)
 b.box(n+'_foot',(x,y-r-.045,z),(length*.8,.09,r*1.7),dark);b.box(n+'_terminal',(x,y+r+.055,z),(.16,.11,.15),sheet)
def grate(b,n,p,w,d):
 x,y,z=p;count=max(8,round(w/(.065 if b.lod=='near' else .10 if b.lod=='medium' else .20)))
 for i in range(count):b.box(n+'_bar',(x-w/2+i*w/(count-1),y,z),(.026,.035,d),steel)
 for j in range(1,6 if b.lod=='near' else 3):b.box(n+'_cross',(x,y-.024,z-d/2+j*d/(6 if b.lod=='near' else 3)),(w,.025,.026),dark)
 for zz in [z-d/2,z+d/2]:b.box(n+'_rim',(x,y,zz),(w,.06,.06),dark)
def gauge(b,p):
 x,y,z=p;b.cyl('Gauge_case',p,.105,.07,brass,axis='z');b.cyl('Gauge_face',(x,y,z+.041),.089,.018,sheet,axis='z');b.beam('Gauge_needle',(x,y,z+.054),(x+.048,y+.038,z+.054),.011,black)
def round_cone(b,n,x,z,bottom,top,rb,rt,m):
 count=40 if b.lod=='near' else 28 if b.lod=='medium' else 16;vs=[]
 for y,r in [(bottom,rb),(top,rt),(bottom,rb-.025),(top,rt-.025)]:
  for i in range(count):t=i*math.tau/count;vs.append((x+r*math.cos(t),y,z+r*math.sin(t)))
 fs=[]
 for i in range(count):
  j=(i+1)%count;fs.extend([(i,j,count+j,count+i),(2*count+i,3*count+i,3*count+j,2*count+j),(count+i,count+j,3*count+j,3*count+i),(i,2*count+i,2*count+j,j)])
 ob=b.mesh(n,vs,fs,m);smooth(ob);return ob

def build(lod):
 random.seed(44001);col=bpy.data.collections.new('separator_g4_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 b.group='Static';B('Shared_concrete_raft',(0,.18,0),(7.6,.36,9.6),concrete)
 def run(n,pts,r=.06,m=steel):return pipe(b,n,pts,r,m)
 def feet(x,z,top):
  B('Frame_foot',(x,.40,z),(.34,.08,.34),dark);B('Frame_column',(x,(top+.44)/2,z),(.12,top-.44,.12),steel)
  if lod!='far':
   for dx in [-.11,.11]:bolt(b,(x+dx,.455,z))
 def port_bore(ob,p,r,axis):cut(ob,b.cyl('Temporary_nozzle_bore',p,r,.30,steel,axis))
 def pump(n,x,z,y=.80):
  B(n+'_skid',(x+.25,.43,z),(.87,.14,.48),steel);motor(b,n+'_motor',(x+.43,y,z),.16,.42)
  ob=b.cyl(n+'_volute',(x-.02,y,z),.21,.18,steel,axis='x');port_bore(ob,(x-.02,y,z),.075,'x')
  B(n+'_coupling_guard',(x+.16,y,z),(.22,.24,.25),yellow)
 def vessel(n,x,z,bottom,top,r):
  shell=round_cone(b,n+'_shell',x,z,bottom+.22,top,r,r,steel)
  round_cone(b,n+'_cone',x,z,bottom,bottom+.22,r*.2,r,steel)
  ring(b,surf,n+'_rim',(x,top,z),(0,1,0),r-.026,r+.045,.05,dark)
  for dx,dz in [(-r*.7,-r*.7),(r*.7,-r*.7),(0,r)]:feet(x+dx,z+dz,bottom+.32)
  return shell
 # Four stepped, genuinely open flotation cells: ore suspension below froth lips.
 cellxs=[-2.45,-.95,.55,2.05]
 for idx,x in enumerate(cellxs):
  top=3.50-idx*.13;floor=1.35;z=-.8;b.group='CellShells'
  B('Cell_floor',(x,floor,z),(1.38,.07,1.50),steel)
  for xx in [x-.69,x+.69]:B('Cell_end',(xx,(floor+top)/2,z),(.045,top-floor,1.5),steel)
  for zz in [z-.75,z+.75]:
   B('Cell_side',(x,(floor+top)/2,zz),(1.38,top-floor,.045),steel)
   B('Blue_crown_band',(x,top-.20,zz+.027*(1 if zz>z else -1)),(1.38,.22,.02),paint)
   B('Cell_overflow_lip',(x,top,zz),(1.43,.04,.085),polish)
  # Bottom inter-cell apertures; only adjacent cells, never four disconnected tanks.
  if idx>0:
   ob=next(o for o in reversed(list(col.objects)) if o.name.startswith('Cell_end') and abs(bounds(o)[0][0]-(x-.7125))<.01)
   port_bore(ob,(x-.69,1.78,z),.15,'x')
  if idx<3:
   ob=[o for o in col.objects if o.name.startswith('Cell_end') and abs(bounds(o)[0][0]-(x+.6675))<.01][-1]
   port_bore(ob,(x+.69,1.78,z),.15,'x');run('Intercell_flow',[(x+.67,1.78,z),(x+.83,1.78,z)],.148)
  if idx==0:
   ob=next(o for o in col.objects if o.name.startswith('Cell_end') and abs(bounds(o)[0][0]-(x-.7125))<.01);north_wall=next(o for o in col.objects if o.name.startswith('Cell_side') and abs(bounds(o)[0][2]+1.5725)<.01);port_bore(north_wall,(-1.95,2.45,-1.55),.11,'z')
  if idx==3:
   ob=[o for o in col.objects if o.name.startswith('Cell_end') and abs(bounds(o)[0][0]-(x+.6675))<.01][-1];port_bore(ob,(x+.69,1.78,z),.10,'x')
  b.group='Static'
  for xx in [x-.57,x+.57]:
   for zz in [-1.38,-.22]:feet(xx,zz,1.32)
  for zz in [-1.42,-.18]:B('Cell_saddle',(x,1.28,zz),(1.4,.12,.11),dark)
  # Motor bridge and shaft: shaft bore and visible stator, not a rod through a solid lid.
  for zz in [-1.55,-.05]:B('Rotor_bridge_leg',(x,top+.18,zz),(.15,.36,.14),steel)
  B('Rotor_bridge',(x,top+.39,z),(.48,.12,1.66),sheet)
  bridge=next(o for o in reversed(list(col.objects)) if o.name.startswith('Rotor_bridge') and not o.name.startswith('Rotor_bridge_leg'));port_bore(bridge,(x,top+.39,z),.08,'y')
  b.group='RotorDrives';b.cyl('Rotor_shaft',(x,(top+.50+1.88)/2,z),.047,top+.50-1.88,polish)
  b.cyl('Rotor_impeller',(x,1.90,z),.25,.065,dark)
  for j in range(8):
   t=j*math.tau/8;b.beam('Rotor_vane',(x+.07*math.cos(t),1.95,z+.07*math.sin(t)),(x+.24*math.cos(t),1.95,z+.24*math.sin(t)),.04,steel,depth=.11)
  b.group='Static'
  ring(b,surf,'Stator_crown',(x,2.08,z),(0,1,0),.29,.35,.05,steel)
  for j in range(8 if lod=='near' else 4):
   t=j*math.tau/(8 if lod=='near' else 4);B('Stator_vane',(x+.32*math.cos(t),1.96,z+.32*math.sin(t)),(.03,.22,.03),steel)
  b.cyl('Rotor_bearing',(x,top+.48,z),.14,.17,dark);b.cyl('Rotor_motor',(x,top+.87,z),.20,.62,steel)
  b.cyl('Rotor_motor_cap',(x,top+1.20,z),.22,.07,dark)
  for i in range(8 if lod=='near' else 4):
   t=i*math.tau/(8 if lod=='near' else 4);B('Motor_vertical_fin',(x+.205*math.cos(t),top+.89,z+.205*math.sin(t)),(.025,.47,.025),dark)
  B('Motor_status',(x-.21,top+.90,z+.04),(.018,.25,.045),teal)
  b.group='ProcessSurface';B('Cell_suspension',(x,top-.12,z),(1.30,.014,1.40),water)
  # Subtle static froth flecks; no simulation/animation claim.
  for j in range(12 if lod=='near' else 5 if lod=='medium' else 2):
   xx=x+random.uniform(-.57,.57);zz=z+random.choice([-.57,.57]);b.cyl('Froth_patch',(xx,top-.102,zz),random.uniform(.03,.065),.013,sheet)
  b.group='Scrapers'
  b.cyl('Skimmer_shaft',(x+.42,top+.11,z),.025,1.90,steel,axis='z')
  for zz in [-1.48,-.12]:B('Skimmer_paddle',(x+.42,top+.055,zz),(.055,.19,.30),dark)
  b.group='Static'
  for zz in [-1.64,.04]:B('Skimmer_bearing',(x+.42,top+.11,zz),(.13,.12,.12),steel)
  b.cyl('Skimmer_gearmotor',(x+.42,top+.11,-1.77),.075,.23,dark,axis='z')
  B('Skimmer_drive_mount',(x+.42,top-.01,-1.67),(.20,.08,.25),steel)
  for sign in [-1,1]:
   v=[(x-.65,top-.018,z+sign*.74),(x+.65,top-.018,z+sign*.74),(x+.65,top-.08,z+sign*.99),(x-.65,top-.08,z+sign*.99)]
   ob=b.mesh('Overflow_apron',v,[(0,1,2,3)],polish);mod=ob.modifiers.new('Sheet_thickness','SOLIDIFY');mod.thickness=.015;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
 # Launders gather both sides of the row. Each rim drains by gravity to collector.
 b.group='Launders'
 for zz in [-1.91,.31]:
  trough(b,'Froth_launder',(-3.16,3.23,zz),(2.98,2.73,zz),.46,.24,steel)
  trough(b,'Launder_cross',(2.98,2.73,zz),(3.28,2.57,-.02),.25,.24,steel)
 b.group='Static'
 collector=vessel('Concentrate_receiver',3.28,-.04,.99,2.58,.38)
 # Last cell underflow level-control valve to its own tailings receiver.
 tail=vessel('Tailings_receiver',2.92,-2.45,.84,2.33,.38)
 run('Tailings_control',[(2.73,1.78,-.80),(3.17,1.78,-.80),(3.17,1.65,-2.45),(3.04,1.65,-2.45)],.09)
 port_bore(tail,(3.24,1.65,-2.45),.10,'x');B('Dart_valve_actuator',(3.17,2.02,-1.60),(.19,.25,.19),sheet)
 # Cell walkway sits behind launders. No railing through the froth channels.
 b.group='Access';grate(b,'Cell_walkway',(-.15,2.82,-2.62),6.45,.78)
 b.group='Static'
 for x in [-3.38,-1.62,0,1.65,3.08]:
  feet(x,-2.85,2.76);B('Rail_post',(x,3.34,-3.03),(.04,1.04,.04),yellow)
 for yy in [3.35,3.85]:B('Walkway_outer_rail',(-.15,yy,-3.03),(6.45,.035,.035),yellow)
 B('Walkway_kickplate',(-.15,2.90,-3.03),(6.45,.16,.025),yellow)
 # Rear feed/conditioning tower, supported clear of the cell row.
 tx=-1.95;tz=-3.80
 for x in [-2.83,-1.07]:
  for z in [-4.60,-3.04]:feet(x,z,6.65)
  B('Tower_top_beam',(x,6.52,tz),(.16,.20,1.80),steel)
 for z in [-4.60,-3.04]:
  B('Tower_crossbeam',(tx,6.52,z),(1.90,.20,.16),steel)
  b.beam('Tower_diagonal',(-2.83,.52,z),(-1.07,3.52,z),.07,dark)
  b.beam('Tower_diagonal',(-2.83,3.52,z),(-1.07,6.4,z),.07,dark)
 b.group='Conditioner';shell=round_cone(b,'Conditioner_barrel',tx,tz,4.40,6.38,.67,.67,steel);round_cone(b,'Conditioner_lower_cone',tx,tz,3.75,4.40,.12,.67,steel)
 for yy in [4.43,6.31]:ring(b,surf,'Conditioner_blue_band',(tx,yy,tz),(0,1,0),.665,.70,.16,paint)
 for yy in [4.45,6.38]:ring(b,surf,'Conditioner_flange',(tx,yy,tz),(0,1,0),.64,.73,.065,dark)
 lid=b.cyl('Conditioner_lid',(tx,6.43,tz),.68,.075,steel);port_bore(lid,(tx+.27,6.43,tz),.135,'y');port_bore(lid,(tx,6.43,tz),.045,'y')
 b.group='Static';b.cyl('Agitator_gearbox',(tx,6.58,tz),.16,.23,dark);b.cyl('Agitator_motor',(tx,6.87,tz),.17,.37,steel)
 for xx in [-2.55,-1.35]:B('Vessel_support_lug',(xx,6.55,tz),(.35,.13,.14),steel)
 run('Conditioned_feed',[(tx,3.75,tz),(tx,2.45,-3.60),(tx,2.45,-1.52)],.105)
 # Feed elevator at exact new north port; head above gravity feed spout.
 b.group='FeedElevator';x=-1;z=-4.68
 B('Elevator_back',(x,3.76,z-.18),(.52,6.82,.04),sheet)
 for xx in [x-.27,x+.27]:B('Elevator_side',(xx,3.76,z),(.04,6.82,.38),steel)
 for yy in [.38,7.18]:B('Elevator_cap',(x,yy,z),(.59,.065,.43),dark)
 for xx in [x-.19,x+.19]:b.tube('Elevator_chain',[(xx,.6,z+.06),(xx,6.98,z+.06)],.013,dark)
 for i in range(23 if lod=='near' else 14 if lod=='medium' else 9):
  n=23 if lod=='near' else 14 if lod=='medium' else 9;trough(b,'Elevator_bucket',(x-.19,.62+i*6.20/(n-1),z+.06),(x+.19,.62+i*6.20/(n-1),z+.06),.13,.10,sheet)
 for yy in [.57,7.02]:b.cyl('Elevator_drum',(x,yy,z),.13,.40,dark,axis='x')
 b.group='Static';B('Elevator_drive_shelf',(-.51,6.76,z),(.63,.08,.43),steel);motor(b,'Elevator_motor',(-.49,6.97,z),.14,.38)
 for yy in [.53,3.54,6.5]:B('Elevator_mount',(-1.15,yy,z),(.55,.12,.15),steel)
 trough(b,'North_feed_dock',(-1,.55,-5),(-1,.54,-4.83),.50,.50,steel)
 trough(b,'Conditioner_feed_spout',(-1,6.98,-4.44),(tx+.27,6.71,tz),.22,.20,sheet)
 run('Conditioner_drop',[(tx+.27,6.71,tz),(tx+.27,6.41,tz)],.13)
 # Automatic sampling lance and service mast share the tower's load path.
 for yy in [3.5,6.5]:B('Mast_bracket',(-2.72,yy,-3.23),(.44,.14,.36),steel)
 B('Sampler_mast',(-2.65,4.94,-3.28),(.20,9.12,.20),steel)
 B('Mast_guide',(-2.53,7.55,-3.28),(.07,3.90,.09),dark)
 B('Sampler_carriage',(-2.48,6.17,-3.28),(.22,.40,.30),sheet)
 run('Sample_probe',[(-2.40,6.17,-3.28),(-2.05,6.17,-3.28),(-2.05,5.55,-3.28)],.03)
 port_bore(shell,(-2.40,6.17,-3.28),.037,'x')
 b.cyl('Mast_beacon',(-2.65,9.52,-3.28),.09,.12,teal)
 # TL5 accessible dosing skid: two hand-filled reagent reservoirs, metering pumps.
 for x in [.15,1.25]:
  B('Dosing_skid',(x,.44,-4.02),(.85,.12,1.05),dark)
  drum=vessel('Reagent_drum',x,-4.03,.58,1.57,.29);b.cyl('Reagent_lid',(x,1.61,-4.03),.30,.06,sheet)
  ring(b,surf,'Drum_blue_band',(x,1.24,-4.03),(0,1,0),.288,.31,.17,paint)
  B('Dosing_pump',(x,1.84,-4.03),(.26,.31,.26),sheet);run('Dosing_suction',[(x,1.58,-4.03),(x,1.74,-4.03)],.023)
  sx=-.86 if x<1 else -.72;dx=.32 if x<1 else .47
  run('Metering_line',[(x,1.92,-4.03),(x,2.28,-4.03),(sx,2.28,-4.40),(sx,7.32,-4.40),(tx+dx,7.32,tz-.25),(tx+dx,6.42,tz-.25)],.019)
  port_bore(lid,(tx+dx,6.43,tz-.25),.023,'y')
  for yy in [2.2,4.1,6.4]:b.beam('Dosing_line_clamp',(sx,yy,-4.40),(-1.07,yy,-4.60),.018,dark)
  gauge(b,(x,1.94,-3.88));B('Dosing_led',(x+.08,1.87,-3.862),(.018,.09,.008),teal)
 # Roots blower/acoustic cabinet supplies a supported header and each hollow stator.
 B('Blower_feet',(2.45,.46,-4.02),(1.13,.15,1.18),steel);B('Blower_acoustic_case',(2.45,1.08,-4.02),(1.08,1.12,1.06),sheet)
 for j in range(8 if lod=='near' else 4):B('Blower_louvre',(2.45,.76+j*.08,-3.473),(.79,.027,.018),dark)
 run('Air_header',[(2.95,1.30,-4.02),(3.57,1.30,-4.02),(3.57,4.10,-4.02),(3.57,4.10,-2.11),(-2.45,4.10,-2.11)],.09)
 for idx,x in enumerate(cellxs):
  top=3.50-idx*.13
  run('Air_branch',[(x,4.10,-2.11),(x,top+.23,-2.11),(x,top+.23,-1.14),(x,2.02,-1.14)],.035)
  B('Header_support',(x,3.73,-2.11),(.04,.73,.04),steel)
 # Filtration pressure pumps and physically separated slurry circuits.
 for n,x,z in [('Concentrate_pressure_pump',-2.75,1.45),('Tailings_pressure_pump',-2.75,3.65)]:pump(n,x,z)
 buried_routes=[('Froth_receiver_draw',[(3.28,.99,-.04),(3.28,.18,-.04),(3.28,.18,.72),(-2.95,.18,.72),(-2.95,.80,1.45),(-2.85,.80,1.45)]),('Tailings_receiver_draw',[(2.92,.84,-2.45),(2.92,.18,-2.45),(3.55,.18,-2.45),(3.55,.18,4.60),(-2.95,.18,4.60),(-2.95,.18,3.65),(-2.95,.80,3.65),(-2.85,.80,3.65)])]
 raft=next(o for o in col.objects if o.name.startswith('Shared_concrete_raft'))
 from pipe_shapes import rounded_path
 for name,points in buried_routes:
  run(name,points,.075);cut(raft,b.tube('Temporary_sleeve',rounded_path(points,.11,5 if lod=='near' else 3),.105,steel))
 # Two compact recessed-chamber presses retain solids output despite flotation slurry.
 for idx,zz in enumerate([1.45,3.65]):
  b.group='Static'
  for xx in [-1.88,2.10]:
   for zside in [zz-.60,zz+.60]:feet(xx,zside,2.62)
   B('Press_end_bearer',(xx,2.52,zz),(.22,.20,1.38),dark)
  for zside in [zz-.67,zz+.67]:B('Press_rail',(.13,3.18,zside),(4.26,.12,.12),polish)
  for xx in [-1.85,2.07]:B('Press_head',(xx,3.10,zz),(.20,1.45,1.29),paint)
  head=[o for o in col.objects if o.name.startswith('Press_head')][-2];port_bore(head,(-1.85,3.10,zz),.078,'x')
  b.group='FilterPlates'
  count=18 if lod=='near' else 12 if lod=='medium' else 8
  for i in range(count):
   xx=-1.68+i*2.10/(count-1)
   plate=B('Filter_plate',(xx,3.10,zz),(2.10/(count-1)-.008,1.14,1.13),sheet)
   port_bore(plate,(xx,3.10,zz),.078,'x')
   for zside in [zz-.63,zz+.63]:B('Plate_slide_ear',(xx,3.28,zside),(.06,.08,.22),steel)
   for zside in [zz-.586,zz+.586]:B('Plate_gasket',(xx,3.10,zside),(.072,1.02,.025),black)
   B('Plate_handle',(xx,3.68,zz),(.065,.07,.48),steel)
   if lod=='near':
    for yy in [2.72,3.48]:B('Plate_recess_rib',(xx+.039,yy,zz),(.018,.04,.87),dark)
  b.group='Static';B('Press_moving_head',(.58,3.10,zz),(.20,1.31,1.22),steel)
  b.cyl('Hydraulic_ram', (1.51,3.10,zz),.16,1.0,dark,axis='x');b.cyl('Polished_ram_rod',(.91,3.10,zz),.09,.73,polish,axis='x')
  flange(b,'Ram_mount',(2.03,3.10,zz),(1,0,0),.15,.24)
  B('Ram_power_pack',(1.96,1.22,zz),(.43,.70,.46),sheet);motor(b,'Hydraulic_motor',(1.96,1.75,zz),.12,.31)
  for dy in [0,.11]:b.tube('Ram_hose',[(1.96,1.49+dy,zz+.24),(2.37,1.49+dy,zz+.24),(2.37,3.10+dy,zz+.24),(1.82,3.10+dy,zz+.15)],.022,black)
  run('Press_feed_'+str(idx),[(-2.75,.98,zz),(-2.75,3.10,zz),(-1.93,3.10,zz)],.074)
  flange(b,'Press_feed_flange',(-2.02,3.10,zz),(1,0,0),.075,.12)
  # Filtrate taps feed separate low side collectors, leaving the cake fall unobstructed.
  for j in range(6 if lod=='near' else 3):
   xx=-1.60+j*1.92/(5 if lod=='near' else 2);run('Filtrate_tap',[(xx,2.57,zz+.49),(xx,2.30,zz+.80)],.024)
  trough(b,'Filtrate_collector',(.58,2.27,zz+.80),(-1.73,2.18,zz+.80),.18,.13,steel)
  run('Filtrate_return_'+str(idx),[(-1.73,2.18,zz+.80),(-2.12,1.05,zz+.80),(-3.21,1.05,zz+.80),(-3.21,.99,4.14)],.044)
  # Batch cake drops from the plate pack to a buffered, powered belt below.
  b.group='CakeConveyors'
  B('Cake_belt',(.25,1.80,zz),(4.65,.045,1.04),black)
  for zside in [zz-.56,zz+.56]:B('Conveyor_side',(.25,1.83,zside),(4.65,.32,.055),steel)
  for xx in [-2.04,2.53]:b.cyl('Conveyor_drum',(xx,1.72,zz),.13,1.10,dark,axis='z')
  if lod!='far':
   for j in range(14):B('Belt_cleat',(-1.85+j*.31,1.84,zz),(.035,.035,.95),dark)
  b.group='Static';B('Conveyor_drive_bracket',(2.51,1.55,zz-.72),(.43,.08,.48),steel);motor(b,'Belt_motor',(2.51,1.75,zz-.72),.14,.33)
  for xx in [-1.95,2.38]:
   for zside in [zz-.60,zz+.60]:feet(xx,zside,1.57)
  lane=1.55 if idx==0 else 2.45
  trough(b,'Product_transition',(2.59,1.78,zz),(3.58,.92,lane),.50,.50,steel)
  trough(b,'Fixed_product_chute',(3.58,.92,lane),(4,.55,lane),.50,.50,steel)
 # Water inlet, wash manifold and collected filtrate outlet at unchanged world sockets.
 run('Fresh_water',[(-4,.65,2),(-3.65,.65,2),(-3.65,.65,-1.0),(-3.65,4.62,-1.0),(-3.65,4.62,-1.70),(2.1,4.62,-1.70)],.055)
 run('Conditioning_water',[(-3.65,4.62,-1.70),(-3.82,4.62,-1.70),(-3.82,4.62,-4.04),(-3.03,4.62,-4.04),(-3.03,6.72,-4.04),(tx-.26,6.72,tz),(tx-.26,6.42,tz)],.038)
 port_bore(lid,(tx-.26,6.43,tz),.042,'y')
 for yy in [4.7,5.7,6.5]:b.beam('Condition_water_clamp',(-3.03,yy,-4.04),(-2.83,yy,-4.04),.025,dark)
 for yy in [1.4,2.7,4.3]:b.beam('Wash_riser_clamp',(-3.65,yy,-1),(-3.14,yy,-1),.025,steel)
 for idx,x in enumerate(cellxs):
  top=3.50-idx*.13;run('Wash_branch',[(x,4.62,-1.70),(x+.28,4.62,-1.70),(x+.28,top+.3,-1.70)],.026)
  b.cyl('Wash_bar',(x+.28,top+.29,-.8),.026,1.76,steel,axis='z')
  for zz in [-1.5,-.1]:b.cyl('Wash_tip',(x+.28,top+.25,zz),.014,.07,dark)
  B('Wash_bar_support',(x+.28,top+.16,-.8),(.035,.20,.035),steel)
 b.group='Receivers';vessel('Wastewater_receiver',-3.15,4.18,.56,1.04,.27)
 b.group='Static';run('Dirty_water_out',[(-3.15,.66,4.18),(-3,.65,4.42),(-3,.65,5)],.095)
 # Fixed ladder with a reachable grab-height and cage; cell walkway to tower landing.
 b.group='Access';grate(b,'Tower_landing',(-3.29,6.46,-3.82),.70,1.65)
 b.group='Static'
 for bottom,top,z in [(.36,2.82,-2.13),(2.82,6.46,-2.92)]:
  for x in [-3.55,-3.07]:B('Ladder_side',(x,(bottom+top+.85)/2,z),(.04,top-bottom+.85,.04),steel)
  for i in range(round((top-bottom)/.28)):b.cyl('Ladder_rung',(-3.31,bottom+.20+i*.28,z),.018,.51,steel,axis='x')
 for yy in [4.1,4.9,5.7,6.4]:b.tube('Ladder_cage',[(-3.31+.34*math.cos(t*math.pi/12),yy,-2.92+.34*math.sin(t*math.pi/12)) for t in range(13)],.017,steel)
 for yy in [3.5,4.8,6.0]:b.beam('Ladder_wall_bracket',(-3.07,yy,-2.92),(-2.83,yy,-3.04),.035,steel)
 for z in [-4.60,-3.10]:
  b.beam('Landing_bracket',(-2.83,6.02,z),(-3.60,6.41,z),.07,steel);B('Upper_rail_post',(-3.66,6.96,z),(.04,1,.04),yellow)
 for yy in [6.98,7.46]:B('Upper_guardrail',(-3.66,yy,-3.85),(.04,.04,1.5),yellow)
 # Front process controls, illuminated level readouts and supported cable routes.
 B('Cabinet_feet',(.1,.46,4.47),(1.05,.16,.45),steel);B('Control_cabinet',(.1,1.18,4.47),(1.0,1.28,.41),sheet)
 B('Control_door',(.1,1.18,4.69),(.93,1.19,.035),sheet);B('Operator_screen',(.0,1.40,4.718),(.57,.33,.025),black)
 for j in range(4):
  B('Level_readout',(-.20+j*.13,1.40,4.735),(.045,.16+(.025*j),.007),teal)
  b.cyl('Control_button',(-.20+j*.17,1.02,4.742),.029,.012,dark,axis='z')
 B('Door_handle',(.50,1.15,4.74),(.02,.19,.035),dark)
 for x in [-3.58,3.53]:
  for z in [-3.7,-1.7,.6,2.9,4.3]:B('Cable_tray_stand',(x,.65,z),(.045,.52,.045),steel)
  B('Cable_tray',(x,.93,.3),(.15,.06,8.05),dark)
 for idx,x in enumerate(cellxs):b.tube('Rotor_cable',[(x,4.27-idx*.13,-.8),(x,4.27-idx*.13,-2.15),(3.53,4.27-idx*.13,-2.15),(3.53,.96,-2.15)],.012,black)
 return b

def check(b):
 obs=list(b.col.objects);errors=[];checks=0
 for o in obs:
  checks+=1;lo,hi=bounds(o)
  if lo[0]<-4.03 or hi[0]>4.03 or lo[2]<-5.03 or hi[2]>5.03 or lo[1]<-.002 or hi[1]>9.601:errors.append(o.name+' outside envelope '+str((lo,hi)))
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 pipes=[o for o in obs if o.name.startswith(('Conditioned_feed','Conditioning_water','Metering_line','Air_header','Air_branch','Fresh_water','Press_feed_','Tailings_control','Froth_receiver_draw','Tailings_receiver_draw'))]
 barriers=[o for o in obs if o.name.startswith(('Frame_column','Tower_diagonal','Tower_crossbeam','Ladder_side','Ladder_rung','Ladder_cage','Control_cabinet','Press_rail','Press_head','Filter_plate','Cell_walkway'))]
 cache={o.name:tree(o) for o in pipes+barriers}
 for p in pipes:
  for q in barriers:
   checks+=1
   if cache[p.name].overlap(cache[q.name]):errors.append(p.name+' intersects '+q.name)
 assert not errors,errors
 return {'checks':checks,'failures':errors,'scope':'All LOD bounds/UV/Weathering, selected process pipes against structure/access/press solids. Static only; not exhaustive or swept motion.'}

metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b=build(lod);checks[lod]=check(b);sources.append(b.col)
 for ob in b.col.objects:
  if ob.get('assembly') in ['Frame','Products','Settling']:ob['assembly']='Static'
 totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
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
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'separator_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Separator_G4_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'separator_g4.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(x,position=asset_contract.position(x,spec['footprint'])) for x in ends])]: (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('SEPARATOR_G4_BUILD_COMPLETE',json.dumps(metrics))
