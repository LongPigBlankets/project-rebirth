"""TL4 continuous rotary vacuum filter; scoped static appearance candidate."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from vessel_heads import spherical_head
from rotary_filter_shapes import shell,convergent_chute
from contract_checks import transform
from access_guards import guard,gate,validate as validate_guards
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/liquid-filter-g3';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');satin=mat('Local_SatinSteel');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');concrete=mat('Local_FineConcrete');cloth=bpy.data.materials['Filter_Cloth'];cable=bpy.data.materials['Filter_BlackCable']
def simple(n,color,roughness=.7,metallic=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=roughness;s.inputs['Metallic'].default_value=metallic;return m
yellow=simple('Filter_SafetyYellow',(.92,.56,.025),.44,.15);cake=mat('Local_AbrasiveStone').copy();cake.name='Filter_MineralCake';cake['role']='Fine mineral solids retained on filter cloth; shared granular mineral finish';slurry=simple('Filter_Slurry',(.10,.14,.12),.26);green=simple('Filter_StatusGreen',(.02,.65,.12),.3);amber=simple('Filter_StatusAmber',(.8,.28,.02),.35)
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r=.06,m=None):return hollow_path(b,n,rounded_path(pts,max(.11,r*1.8),7 if b.lod=='near' else 4),r,max(.006,r-.012),m or satin)
def flange(b,n,p,d,r=.06):
 ring(b,surf,n,p,d,r-.012,r+.05,.045,satin,32 if b.lod=='near' else 16)
def vessel_head(b,n,x,y,z,r,rise,m,invert=False):
 ob=spherical_head(b,n,0,r,rise,.02,.065,m)
 for v in ob.data.vertices:v.co.x+=x;v.co.y-=z;v.co.z=y-v.co.z if invert else y+v.co.z
 return ob
def motor(b,n,x,y,z,axis='x',r=.16,length=.48):
 b.cyl(n,(x,y,z),r,length,satin,axis)
 for i in range(8 if b.lod=='near' else 5):
  off=-length*.4+i*length*.8/(7 if b.lod=='near' else 4);pt=(x+off,y,z) if axis=='x' else (x,y,z+off)
  ring(b,surf,n+'_fin',pt,(1,0,0) if axis=='x' else (0,0,1),r,r+.028,.015,iron,24 if b.lod=='near' else 16)
 b.box(n+'_terminal',(x,y+r+.05,z),(.15,.12,.16),sheet)
def foot(b,n,x,z,top,w=.20):
 b.box(n,(x,(top+.35)/2,z),(w,top-.35,w),satin);b.box(n+'_base',(x,.40,z),(w+.17,.10,w+.17),iron)
 for dx in [-.10,.10]:b.cyl(n+'_anchor',(x+dx,.475,z),.022,.05,steel)
def build(lod):
 random.seed(10053);col=bpy.data.collections.new('liquid_filter_g3_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Foundation';B('Concrete_plinth',(0,.175,0),(5.6,.35,5.6),concrete)
 # Low bund with deliberate stair/port openings, rather than a wall across the doorways.
 for x in [-2.73,2.73]:
  for z,length in [(-1.58,2.25),((2.16 if x<0 else 1.76),(1.14 if x<0 else 1.94))]:B('Concrete_kerb',(x,.445,z),(.14,.19,length),concrete)
 B('Concrete_kerb_north',(0,.445,-2.73),(5.35,.19,.14),concrete)
 for x in [-1.65,1.65]:B('Concrete_kerb_south',(x,.445,2.73),(2.00,.19,.14),concrete)
 b.group='Frame'
 for x in [-1.69,1.69]:
  for z in [-.65,.35]:foot(b,'Drum_standard',x,z,2.15,.15)
  B('Bearing_bridge',(x,2.07,-.15),(.38,.18,1.25),satin)
  B('Bearing_pedestal',(x,2.20,-.15),(.25,.30,.39),iron)
  ring(b,surf,'Bearing_cap',(x,2.20,-.15),(1,0,0),.145,.24,.26,satin,40 if lod=='near' else 24)
  for z in [-.56,.26]:b.beam('Standard_knee',(x,.65,z),(x,1.95,z+(.3 if z<0 else -.3)),.09,iron)
 # Central drum, independent from all stationary pipes and the scraper.
 b.group='Drum';shell(b,'Drum_cloth',-1.5,1.5,2.2,-.15,1.20,.020,0,math.tau,cloth)
 for x in [-1.51,1.51]:
  b.cyl('Drum_end_plate',(x,2.2,-.15),1.17,.05,satin,'x')
  ring(b,surf,'Drum_end_rim',(x,2.2,-.15),(1,0,0),1.17,1.215,.055,steel,96 if lod=='near' else 48)
  b.cyl('Drum_hub',(x,2.2,-.15),.30,.12,iron,'x')
  for i in range(8):
   angle=math.tau*i/8
   b.beam('Drum_end_stiffener',(x,2.2+.30*math.cos(angle),-.15+.30*math.sin(angle)),(x,2.2+1.1*math.cos(angle),-.15+1.1*math.sin(angle)),.035,steel)
 b.cyl('Drum_axle',(0,2.2,-.15),.14,4.12,steel,'x')
 for i in range(12):
  t=math.tau*i/12;shell(b,'Drum_sector_seam',-1.48,1.48,2.2,-.15,1.207,.009,t-.003,t+.003,satin)
 for i in range(29 if lod=='near' else 15 if lod=='medium' else 9):
  x=-1.45+2.9*i/(28 if lod=='near' else 14 if lod=='medium' else 8)
  ring(b,surf,'Drum_cloth_wire',(x,2.2,-.15),(1,0,0),1.201,1.207,.009,satin,96 if lod=='near' else 48)
 # Representative cake lies on the upward/north/top sectors and stops at the scraper.
 b.group='CakeState'
 shell(b,'Cake_on_drum',-1.33,1.33,2.2,-.15,1.225,.014,0,math.radians(55),cake)
 if lod=='near':
  for i in range(58):
   x=random.uniform(-1.30,1.30);t=random.uniform(.04,.91)
   shell(b,'Cake_grain',x-.018,x+.018,2.2,-.15,1.231,.009,t,t+.018,cake)
 # Genuine curved trough with open top, below the rotating envelope.
 b.group='Trough';shell(b,'Trough_curved_shell',-1.61,1.61,2.2,-.15,1.34,.045,math.pi/2,math.pi*1.5,paint)
 for x in [-1.625,1.625]:
  end=b.cyl('Trough_end_wall',(x,2.2,-.15),1.34,.045,sheet,'x')
  cut(end,B('Temporary_upper_trough_cut',(x,3.72,-.15),(.15,3.0,3.0),iron))
  cut(end,b.cyl('Temporary_axle_clearance',(x,2.20,-.15),.17,.12,iron,'x'))
 for z in [-1.49,1.19]:B('Trough_top_rim',(0,2.20,z),(3.32,.09,.09),paint)
 for x in [-1.27,1.27]:
  for z in [-.90,.60]:foot(b,'Trough_support',x,z,1.11,.085)
 # Bath volume is a surface with an actual cutout around the submerged drum.
 bath=B('Slurry_surface',(0,1.48,-.15),(3.17,.015,2.12),slurry)
 cut(bath,b.cyl('Temporary_drum_water_clearance',(0,2.2,-.15),1.215,3.03,iron,'x'))
 b.group='TroughAgitator';b.cyl('Agitator_shaft',(0,.92,-.15),.025,2.95,steel,'x')
 for x in [-1.0,-.5,0,.5,1.0]:B('Agitator_rake',(x,.94,-.15),(.026,.03,.28),steel)
 for x in [-1.48,1.48]:
  B('Agitator_support',(x,.895,-.15),(.075,.09,.09),iron)
 # West rotary distribution head: stationary ports on the end of the rotating axle.
 b.group='ValveHead';b.cyl('Rotary_valve_body',(-1.99,2.2,-.15),.30,.28,satin,'x')
 ring(b,surf,'Valve_bridge_ring',(-2.14,2.2,-.15),(1,0,0),.21,.32,.05,iron,48)
 for i in range(8):
  t=i*math.tau/8;b.cyl('Valve_bridge_bolt',(-2.18,2.2+.265*math.cos(t),-.15+.265*math.sin(t)),.027,.035,steel,'x')
 foot(b,'Valve_head_bracket',-1.99,-.15,1.93,.075)
 # East reduction gearbox and enclosed coupling, above a rigid cantilever shelf.
 b.group='Drive';B('Drive_shelf',(2.13,1.84,-.15),(1.02,.11,.74),satin)
 for z in [-.43,.13]:b.beam('Drive_shelf_knee',(1.70,1.10,z),(2.55,1.83,z),.075,iron)
 B('Reduction_gearbox',(2.05,2.2,-.15),(.46,.47,.47),paint)
 motor(b,'Drive_motor',2.52,2.21,-.15,'x',.18,.42)
 B('Motor_mount',(2.52,1.98,-.15),(.45,.12,.41),iron)
 ring(b,surf,'Safety_drive_guard',(2.29,2.2,-.15),(1,0,0),.12,.155,.15,yellow,32)
 # Full-width scraper and converging discharge: clear of trough lip and low outlet pipe.
 b.group='DoctorBlade';tip=(2.2+1.226*math.cos(math.radians(55)),-.15+1.226*math.sin(math.radians(55)))
 b.beam('Doctor_blade',(-1.47,tip[0],tip[1]),(1.47,tip[0],tip[1]),.045,steel,depth=.11)
 b.cyl('Blade_hinge',(0,2.95,1.12),.058,3.20,iron,'x')
 for x in [-1.45,1.45]:
  b.beam('Blade_arm',(x,2.95,1.12),(x,tip[0],tip[1]),.055,satin)
  b.beam('Blade_counterweight_arm',(x,2.95,1.12),(x,2.72,1.43),.035,iron)
  B('Safety_blade_weight',(x,2.70,1.45),(.13,.15,.20),yellow)
  foot(b,'Blade_support',x,1.20,2.95,.08)
 b.group='Waste';convergent_chute(b,'Cake_chute',(tip[0]-.02,tip[1]+.025),(.80,2.995),3.02,.66,.36,sheet,inlet_wall=.10,edge_material=iron)
 for z,y,w in [(1.6,2.13,1.08),(2.65,1.12,.40)]:
  for x in [-w,w]:foot(b,'Chute_leg',x,z,y,.055)
 # Feed system remains west/south, with a gravity box discharging through its bottom.
 b.group='FeedPump';B('Feed_pump_bed',(-1.86,.48,2.13),(1.40,.26,.66),satin)
 b.cyl('Slurry_pump',(-2.29,.86,2.13),.22,.24,paint,'x');motor(b,'Feed_motor',-1.48,.86,2.13)
 b.cyl('Safety_feed_coupling',(-1.90,.86,2.13),.09,.36,yellow,'x')
 for x in [-2.29,-1.48]:B('Feed_pump_foot',(x,.66,2.13),(.37,.14,.41),iron)
 box=B('Feed_box',(-1.94,2.77,.78),(.58,.53,.73),paint)
 cut(box,B('Temporary_feed_box_void',(-1.94,2.84,.78),(.50,.56,.65),iron))
 for x in [-2.18,-1.70]:foot(b,'Feed_box_leg',x,1.09,2.52,.045)
 b.group='ProcessPipes'
 pipe(b,'Feed_inlet',[(-3,.65,0),(-2.17,.65,0),(-2.17,.65,1.61),(-2.43,.65,1.61),(-2.43,.86,2.13)],.075)
 pipe(b,'Feed_riser',[(-2.29,1.06,2.13),(-2.29,1.30,2.13),(-2.14,1.30,2.13),(-2.14,1.30,1.43),(-2.14,3.16,1.43),(-2.14,3.16,.78),(-1.94,3.16,.78),(-1.94,2.91,.78)],.070)
 outlet=pipe(b,'Feed_box_outlet',[(-1.94,2.52,.78),(-1.94,2.22,.78),(-1.94,2.22,1.43),(-1.20,2.22,1.43),(-1.20,1.55,1.43),(-1.20,1.55,.93)],.040)
 for ob in list(col.objects):
  if ob.name.startswith('Trough_curved_shell'):cut(ob,b.cyl('Temporary_trough_feed_bore',(-1.20,1.55,1.06),.054,.42,iron,'z'))
 cut(box,b.cyl('Temporary_feed_box_bore',(-1.94,2.52,.78),.078,.15,iron))
 pipe(b,'Feed_overflow',[(-2.22,2.91,.78),(-2.28,2.91,.78),(-2.28,.65,.78),(-2.17,.65,.78)],.027)
 cut(box,b.cyl('Temporary_feed_overflow_bore',(-2.22,2.91,.78),.043,.12,iron,'x'))
 flange(b,'Slurry_port',(-2.97,.65,0),(1,0,0),.075)
 # Receivers stand over a north service gallery. Legs and cross-bracing carry their weight.
 b.group='Frame'
 for x in [.18,2.48]:
  for z in [-2.62,-1.54]:foot(b,'Receiver_mast',x,z,3.80,.10)
 for z in [-2.62,-1.54]:
  B('Receiver_transom',(1.33,3.75,z),(2.44,.15,.13),satin)
  b.beam('Receiver_brace',(.18,.50,z),(2.48,2.40,z),.045,iron)
 b.group='VacuumPlant'
 for x in [.72,1.85]:
  b.cyl('Receiver_lower_body',(x,4.70,-2.08),.40,1.08,satin)
  b.cyl('Receiver_upper_body',(x,5.78,-2.08),.40,1.08,paint)
  vessel_head(b,'Receiver_crown',x,6.32,-2.08,.40,.26,satin)
  vessel_head(b,'Receiver_bottom',x,4.16,-2.08,.40,.25,satin,True)
  for y in [4.22,5.24,6.28]:ring(b,surf,'Receiver_seam',(x,y,-2.08),(0,1,0),.399,.429,.035,steel,64 if lod=='near' else 32)
  for dx in [-.27,.27]:B('Receiver_saddle_leg',(x+dx,4.08,-2.08),(.075,.48,.28),satin)
  B('Sightglass_back',(x,4.74,-1.665),(.11,.85,.04),iron)
  b.cyl('Sightglass_liquid',(x,4.69,-1.626),.023,.56,green)
  for y in [4.31,5.17]:pipe(b,'Sightglass_union',[(x,y,-1.73),(x,y,-1.61)],.033,brass)
  for dx in [-.07,.07]:b.beam('Sightglass_guard',(x+dx,4.29,-1.60),(x+dx,5.19,-1.60),.017,satin)
  b.cyl('Receiver_top_nozzle',(x,6.66,-2.08),.069,.22,satin)
  flange(b,'Receiver_top_flange',(x,6.69,-2.08),(0,1,0),.069)
  for ob in list(col.objects):
   if ob.name.startswith('Receiver_lower_body') and abs((bounds(ob)[0][0]+bounds(ob)[1][0])/2-x)<.01:cut(ob,b.cyl('Temporary_receiver_nozzle_bore',(x,4.72,-2.48),.079,.20,iron,'z'))
  flange(b,'Receiver_inlet_flange',(x,4.72,-2.55),(0,0,1),.066)
  B('Float_switch',(x+.33,4.48,-1.85),(.16,.19,.16),sheet)
 # Liquid-ring vacuum pump, separate motor and an atmospheric discharge bonnet.
 B('Vacuum_pump_bed',(1.50,.47,-2.15),(1.70,.24,.68),satin)
 b.cyl('Liquid_ring_pump',(.99,.83,-2.15),.23,.40,paint,'x');motor(b,'Vacuum_motor',1.93,.83,-2.15,'x',.17,.52)
 b.cyl('Safety_vacuum_coupling',(1.45,.83,-2.15),.105,.43,yellow,'x')
 for x in [.99,1.93]:B('Vacuum_pump_foot',(x,.63,-2.15),(.42,.15,.45),iron)
 b.cyl('Vacuum_exhaust_pot',(2.49,1.16,-2.26),.14,.70,sheet);B('Exhaust_pot_foot',(2.49,.52,-2.26),(.20,.34,.20),iron)
 pipe(b,'Vacuum_discharge',[(.99,1.03,-2.15),(.99,1.25,-2.15),(2.49,1.25,-2.15),(2.49,1.25,-2.26)],.052)
 b.cyl('Exhaust_neck',(2.49,1.64,-2.26),.065,.25,satin);b.cyl('Exhaust_raincap',(2.49,1.79,-2.26),.125,.045,iron)
 for y in [1.60,3.65]:
  b.beam('Downcomer_bracket',(2.48,y,-2.62),(2.80,y,-2.84),.04,iron)
  ring(b,surf,'Downcomer_clamp',(2.80,y,-2.84),(0,1,0),.064,.083,.05,steel,24)
 b.beam('Downcomer_upper_bracket',(1.85,6.28,-2.49),(2.80,6.28,-2.84),.035,iron)
 ring(b,surf,'Downcomer_upper_clamp',(2.80,6.28,-2.84),(0,1,0),.064,.083,.05,steel,24)
 # Vacuum-rated liquid collection pot and separate pressure-raising extraction pump.
 b.cyl('Filtrate_seal_pot',(2.36,1.35,-1.07),.22,.88,satin);vessel_head(b,'Seal_pot_crown',2.36,1.79,-1.07,.22,.13,satin)
 b.cyl('Seal_pot_blind_cap',(2.36,1.925,-1.07),.080,.055,steel)
 B('Seal_pot_level_switch',(2.57,1.55,-1.07),(.13,.18,.14),sheet)
 for z in [-1.23,-.91]:foot(b,'Seal_pot_leg',2.36,z,.93,.045)
 b.cyl('Extraction_pump',(2.32,.64,.37),.16,.30,paint,'z');motor(b,'Extraction_motor',2.32,.66,.90,'z',.14,.40)
 B('Extraction_bed',(2.32,.42,.63),(.48,.14,1.16),satin);b.cyl('Safety_extraction_coupling',(2.32,.65,.61),.077,.22,yellow,'z')
 b.group='ProcessPipes'
 for x,y,z in [(.72,2.41,-.28),(1.85,2.02,-.30)]:
  # Lines pass just west of drum, then along a high northern header.
  high=4.05 if x<1 else 4.23
  pipe(b,'Valve_receiver_line',[(-2.02,y,z),(-2.14,y,z),(-2.14,high,z),(-2.14,high,-2.57),(x,high,-2.57),(x,4.72,-2.57),(x,4.72,-2.46)],.066)
  pipe(b,'Receiver_drain',[(x,3.92,-2.08),(x,1.68,-2.08),(2.36,1.68,-2.08),(2.36,1.68,-1.07)],.062)
  if x>1:pipe(b,'Receiver_air_branch',[(x,6.77,-2.08),(x,6.84,-2.08),(x,6.84,-2.84)],.058)
 pipe(b,'Vacuum_downcomer',[(.72,6.77,-2.08),(.72,6.84,-2.08),(.72,6.84,-2.84),(2.80,6.84,-2.84),(2.80,1.17,-2.84),(.99,1.17,-2.84),(.99,.83,-2.84),(.99,.83,-2.36)],.065)
 pipe(b,'Pot_pump_suction',[(2.36,.92,-1.07),(2.36,.68,-1.07),(2.32,.68,.22)],.067)
 pipe(b,'Filtrate_outlet',[(2.46,.64,.37),(2.69,.64,.37),(2.69,.65,0),(3,.65,0)],.069)
 flange(b,'Filtrate_port',(2.97,.65,0),(1,0,0),.069)
 # Recycled clarified filtrate for cloth rinse; visible check valve on discharge side.
 pipe(b,'Rinse_riser',[(2.69,.64,.37),(2.69,1.25,.37),(2.69,1.25,-1.30),(2.69,3.68,-1.30),(1.46,3.68,-1.30),(1.46,3.68,-.42)],.031)
 b.cyl('Rinse_check_valve',(2.69,1.03,.37),.065,.16,brass)
 pipe(b,'Vacuum_service_water',[(2.69,1.25,-1.30),(2.69,1.25,-2.45),(1.02,1.25,-2.45),(1.02,.93,-2.36)],.025)
 b.group='Wash';pipe(b,'Top_spray_bar',[(-1.42,3.68,-.42),(1.46,3.68,-.42)],.036,steel)
 b.cyl('Spray_bar_blind_cap',(-1.425,3.68,-.42),.045,.024,steel,'x')
 for i in range(9):
  x=-1.36+i*.34;pipe(b,'Spray_nozzle',[(x,3.68,-.42),(x,3.56,-.42)],.018,brass)
 for x in [-1.57,1.57]:
  foot(b,'Spray_upright',x,-1.33,3.64,.04);b.beam('Spray_bracket',(x,3.65,-1.33),(x,3.65,-.42),.038,satin)
 pipe(b,'Cloth_rinse_bar',[(-1.44,2.10,1.13),(1.44,2.10,1.13)],.025,steel)
 b.cyl('Cloth_rinse_blind_cap',(-1.445,2.10,1.13),.032,.020,steel,'x')
 for i in range(7):pipe(b,'Lower_rinse_nozzle',[(-1.32+i*.44,2.10,1.13),(-1.32+i*.44,2.08,1.07)],.014,brass)
 pipe(b,'Rinse_lower_branch',[(1.46,3.68,-.42),(1.92,3.68,-.42),(1.92,3.68,-.65),(1.92,2.10,-.65),(1.92,2.10,1.13),(1.44,2.10,1.13)],.025)
 for ob in list(col.objects):
  if ob.name.startswith('Trough_end_wall') and bounds(ob)[0][0]>0:cut(ob,b.cyl('Temporary_rinse_feed_bore',(1.625,2.10,1.13),.037,.13,iron,'x'))
 B('Extraction_motor_foot',(2.32,.50,.90),(.30,.07,.32),iron)
 # Real local source for release air, no invisible compressed-air port.
 b.group='AirRelease';B('Release_blower_bed',(-.70,.44,2.43),(.83,.18,.47),satin);b.cyl('Release_blower',(-.92,.72,2.43),.18,.25,sheet,'x');motor(b,'Release_motor',-.40,.72,2.43,'x',.12,.30)
 B('Release_motor_foot',(-.40,.565,2.43),(.26,.07,.25),iron)
 b.cyl('Blower_air_filter',(-1.10,.97,2.43),.083,.28,iron)
 pipe(b,'Release_air_line',[(-.92,.87,2.43),(-.92,1.12,2.43),(-1.19,1.12,2.43),(-1.19,1.12,1.62),(-2.04,1.12,1.62),(-2.04,1.83,.01),(-2.04,2.0,.01)],.025)
 # Service access: full west stair, lower north gallery, gated receiver landing.
 b.group='Access';deck=B('Service_platform',(-1.84,2.65,-2.02),(2.28,.10,1.08),satin)
 topdeck=B('Top_service_deck',(.9925,3.80,-1.88),(3.285,.10,1.66),satin)
 for z in [-2.62,-1.54]:foot(b,'Gallery_upper_post',-.55,z,3.75,.085)
 for z in [-2.42,-1.62]:B('Gallery_underbeam',(-1.84,2.56,z),(2.28,.10,.09),iron)
 for x in [.72,1.85]:
  for ob in [deck,topdeck]:cut(ob,b.cyl('Temporary_receiver_drain_hole',(x,3.1,-2.08),.087,2.3,iron))
 for x in [-2.64,-1.2]:
  for z in [-2.30,-1.62]:foot(b,'Gallery_post',x,z,2.60,.065)
 guard(b,'Safety_lower_back',[(-2.94,-2.51),(-.75,-2.51)],2.70,yellow)
 guard(b,'Safety_lower_front',[(-2.34,-1.53),(-.75,-1.53)],2.70,yellow)
 guard(b,'Safety_lower_east_north',[(-.75,-2.51),(-.75,-2.45)],2.70,yellow)
 guard(b,'Safety_lower_east_south',[(-.75,-1.73),(-.75,-1.53)],2.70,yellow)
 guard(b,'Safety_lower_west',[(-2.94,-2.51),(-2.94,-1.53)],2.70,yellow)
 # Upper west side includes an open ladder gate; rail never closes the ladder path.
 guard(b,'Safety_upper',[(-.60,-2.66),(2.58,-2.66),(2.58,-1.10),(-.60,-1.10)],3.85,yellow)
 guard(b,'Safety_upper_west_north',[(-.60,-2.66),(-.60,-2.45)],3.85,yellow)
 guard(b,'Safety_upper_west_south',[(-.60,-1.73),(-.60,-1.10)],3.85,yellow)
 gate(b,'Safety_ladder_gate',(-.60,-2.45),(-.60,-1.73),3.85,yellow)
 for z in [-2.43,-1.75]:
  b.beam('Ladder_rail',(-.87,2.70,z),(-.87,4.80,z),.035,iron)
  for y in [3.0,3.6]:b.beam('Ladder_anchor',(-.87,y,z),(-.57,y,z),.038,iron)
 for i in range(5):b.beam('Ladder_rung',(-.87,2.86+i*.245,-2.43),(-.87,2.86+i*.245,-1.75),.025,satin)
 for i in range(12):
  z=1.32-(i+1)*.245;y=.35+(i+1)*2.35/12
  B('Access_step',(-2.64,y-.035,z),(.58,.07,.255),satin)
 for x in [-2.94,-2.34]:
  b.beam('Stair_stringer',(x,.35,1.38),(x,2.65,-1.72),.055,iron)
  for h in [.48,.96]:b.beam('Safety_stair_rail',(x,.35+h,1.38),(x,2.70+h,-1.72),.028,yellow)
  for h in [.48,.96]:b.beam('Safety_stair_landing_return',(x,2.70+h,-1.72),(x,2.70+(0.50 if h<.5 else 1.0),-1.53),.028,yellow)
  for y,z in [(.38,1.35),(1.49,-.16),(2.68,-1.70)]:b.beam('Safety_stair_post',(x,y,z),(x,y+.97,z),.034,yellow)
 # Cabinet on the east face, outside the drum sweep and with grounded pedestal.
 b.group='Controls';B('Control_cabinet',(2.27,1.60,1.63),(.70,1.02,.36),sheet);B('Control_pedestal',(2.27,.73,1.63),(.38,.75,.24),iron)
 B('Control_door',(2.27,1.60,1.827),(.62,.93,.024),sheet)
 for x in [2.08,2.42]:
  b.tube('Control_gauge',[(x,1.84,1.85),(x,1.84,1.89)],.076,iron);b.tube('Control_gauge_face',[(x,1.84,1.89),(x,1.84,1.90)],.061,satin)
  b.beam('Control_needle',(x,1.84,1.91),(x-.028,1.88,1.91),.008,iron)
 for x,m in [(2.07,green),(2.27,amber),(2.47,cable)]:b.tube('Control_button',[(x,1.53,1.85),(x,1.53,1.90)],.027,m)
 B('Control_handle',(2.48,1.28,1.86),(.025,.15,.045),iron)
 b.cyl('Beacon_stem',(2.27,2.25,1.63),.022,.26,iron)
 for y,m in [(2.43,green),(2.57,amber)]:b.cyl('Control_beacon',(2.27,y,1.63),.065,.12,m)
 b.cyl('Beacon_cap',(2.27,2.65,1.63),.073,.035,iron)
 pipe(b,'Motor_conduit',[(2.48,2.42,-.15),(2.48,2.55,-.15),(2.75,2.55,-.15),(2.75,1.15,-.15),(2.75,1.15,1.63),(2.59,1.15,1.63)],.020,cable)
 for ob in col.objects:
  if cake in list(ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(.76,.74,.69,1)
  if paint in list(ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.003 or hi[i]>[3,7,3][i]+.003 for i in range(3)):errors.append(ob.name+' outside '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks UV/weathering')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 # Selected routes may terminate intentionally in vessel walls, never in structural supports.
 pipes=[o for o in b.col.objects if o.name.startswith(('Valve_receiver_line','Vacuum_downcomer','Receiver_drain','Feed_riser','Filtrate_outlet','Rinse_riser','Feed_box_outlet','Cloth_rinse_bar','Lower_rinse_nozzle','Rinse_lower_branch'))]
 obstacles=[o for o in b.col.objects if o.name.startswith(('Service_platform','Top_service_deck','Receiver_mast','Drum_cloth','Access_step','Drum_standard','Gallery_post'))]
 for pp in pipes:
  pt=tree(pp)
  for ob in obstacles:
   count+=1
   if pt.overlap(tree(ob)):errors.append(pp.name+' intersects '+ob.name)
 assert not errors,errors
 assert sum(o.name.startswith('Receiver_upper_body') for o in b.col.objects)==2
 assert sum(o.name.startswith('Spray_nozzle') for o in b.col.objects)==9
 count+=2
 return {'checks':count,'failures':errors,'scope':'Bounds, UV/weathering, supported gallery guards, selected process pipe/structure and drum intersections; component counts. Static author validation, not an operating or safety certificate.'}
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
   if group in ['Drum','TroughAgitator','DoctorBlade']:par.matrix_world=transform([0,2.2,-.15] if group=='Drum' else [0,.92,-.15] if group=='TroughAgitator' else [0,2.95,1.12],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'liquid_filter_g3.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('liquid_filter_g3_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'liquid_filter_g3.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('LIQUID_FILTER_G3_COMPLETE',json.dumps(metrics))
