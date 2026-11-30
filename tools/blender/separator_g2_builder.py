"""Standalone TL3 air-pulsated separator, fixed ore routing, editable LODs."""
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
spec=json.loads((root/'docs/asset-workflow/reviews/separator-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
concrete=mat('Local_FineConcrete');steel=mat('Local_SatinSteel');dark=mat('Local_DarkAlloy');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');copper=mat('Shared_Copper');black=mat('Accent_CableBlack');polish=mat('Local_PolishedMetal')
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
 random.seed(32001);col=bpy.data.collections.new('separator_g2_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 b.group='Static';B('Shared_concrete_raft',(0,.175,0),(7.6,.35,5.6),concrete)
 # Main steel frame and twin-cell hull: lateral bracing leaves the hutch throats clear.
 for x in [-2.5,0,2.5]:
  for z in [-1.20,.88]:
   B('Main_foot',(x,.39,z),(.40,.08,.38),dark);B('Main_column',(x,1.12,z),(.16,1.40,.20),steel)
   for dx in [-.14,.14]:bolt(b,(x+dx,.445,z))
  B('Cross_bearer',(x,1.78,-.16),(.18,.20,2.38),steel)
 for z in [-1.2,.88]:
  B('Long_bearer',(0,1.78,z),(5.25,.20,.18),steel)
  for x in [-1.25,1.25]:b.beam('Back_diagonal',(x-1.20,.47,z),(x+1.20,1.64,z),.07,dark)
 b.group='Body'
 for z in [-1.17,.85]:
  B('Hull_lower_wall',(0,2.09,z),(5.18,.52,.06),sheet);B('Hull_painted_band',(0,2.67,z),(5.18,.64,.065),paint)
  for x in [-2.55,-1.3,0,1.3,2.55]:B('Hull_stiffener',(x,2.4,z+(-.04 if z<0 else .04)),(.065,1.13,.07),steel)
 for x in [-2.58,2.58]:
  B('Hull_end_lower',(x,2.09,-.16),(.065,.52,2.08),sheet);B('Hull_end_upper',(x,2.67,-.16),(.065,.64,2.08),paint)
 B('Cell_division',(0,2.08,-.16),(.045,.43,1.96),steel)
 # The light product leaves a real slot in the east end over a settable weir.
 end=next(o for o in col.objects if o.name.startswith('Hull_end_upper') and bounds(o)[0][0]>2)
 cut(end,B('Temporary_light_slot',(2.58,2.48,.30),(.20,.40,.72),steel))
 for x in [-1.28,1.28]:
  funnel(b,'Hutch_hopper',x,-.16,.93,1.88,(.28,.28),(2.32,1.94),steel)
  b.group='Screens';grate(b,'Fixed_screen',(x,2.12,-.16),2.27,1.83)
  b.group='Water';B('Jig_water',(x,2.30,-.16),(2.30,.008,1.87),water)
  b.group='Body'
  # Inspection hoods cover the rear half; front openings keep screens and floats visible.
  count=22 if lod=='near' else 14 if lod=='medium' else 8;vs=[]
  for xx in [x-1.10,x+1.10]:
   for i in range(count+1):
    t=i/count*math.pi/2;vs.append((xx,2.98+.48*math.sin(t),-.17-1.00*math.cos(t)))
  hood=b.mesh('Curved_hood',vs,[(i,i+1,count+2+i,count+1+i) for i in range(count)],paint);smooth(hood)
  solid=hood.modifiers.new('Formed_hood_sheet','SOLIDIFY');solid.thickness=.022;bpy.context.view_layer.objects.active=hood;bpy.ops.object.modifier_apply(modifier=solid.name)
  for xx in [x-1.11,x+1.11]:b.tube('Hood_edge',[(xx,2.98+.48*math.sin(i/count*math.pi/2),-.17-math.cos(i/count*math.pi/2)) for i in range(count+1)],.025,steel)
  for xx in [x-.7,x+.7]:b.cyl('Hood_hinge',(xx,2.98,-1.20),.045,.20,dark,axis='x')
  # Float well, mechanical gate rod and counterweight outside the walkway boundary.
  b.group='FloatGates';b.cyl('Copper_float',(x,2.36,.42),.14,.20,copper)
  b.cyl('Float_stem',(x,2.72,.42),.018,.70,polish)
  b.beam('Float_rocker',(x,3.06,.42),(x,3.06,1.04),.032,steel)
  b.cyl('Float_counterweight',(x,3.06,1.08),.07,.10,dark,axis='z')
  b.beam('Gate_rod',(x,3.06,.98),(x,1.02,.98),.02,polish)
  B('Hutch_slide_gate',(x,.95,-.16),(.36,.035,.36),dark)
  b.group='Static';b.cyl('Float_bearing',(x,3.06,.83),.04,.18,brass,axis='x');B('Float_bracket',(x,2.98,.87),(.18,.19,.14),steel)
  b.beam('Gate_actuator_link',(x,1.02,.98),(x,.95,-.16),.025,steel)
  pipe(b,'Heavy_draw',[(x,.94,-.16),(x,.76,-.16),(x,.66,1.34)],.10,steel)
  flange(b,'Draw_gate_flange',(x,.94,-.16),(0,1,0),.105,.17)
 # Side air chamber is open beneath the waterline: U-shaped water connection.
 b.group='AirChamber'
 B('Air_chamber_outer',(0,2.25,-1.88),(5.12,1.48,.06),sheet)
 for x in [-2.55,2.55]:B('Air_chamber_end',(x,2.25,-1.52),(.06,1.48,.70),sheet)
 B('Air_chamber_roof',(0,3.01,-1.52),(5.18,.07,.78),paint)
 B('Air_chamber_floor',(0,1.49,-1.52),(5.18,.06,.78),steel)
 for x in [-2.4,-1.2,0,1.2,2.4]:B('Chamber_rib',(x,2.25,-1.93),(.05,1.45,.055),steel)
 # Below-hull slot couples the water cistern to the side chamber, no partition below1.83.
 b.group='Static'
 # Motorised feed elevator at original north dock, visibly taller than G1.
 def elevator(name,x,z,top,width=.58):
  b.group=name
  B(name+'_rear',(x,(top+.35)/2,z-.23),(width,top-.35,.055),sheet)
  for xx in [x-width/2,x+width/2]:B(name+'_side',(xx,(top+.35)/2,z),(.055,top-.35,.50),steel)
  for yy in [.42,top-.04]:B(name+'_cap',(x,yy,z),(width+.10,.08,.58),dark)
  for xx in [x-width/2+.085,x+width/2-.085]:b.tube(name+'_chain',[(xx,.60,z+.08),(xx,top-.25,z+.08)],.013,dark)
  n=17 if lod=='near' else 11 if lod=='medium' else 7
  for i in range(n):
   yy=.67+i*(top-.98)/(n-1);trough(b,name+'_bucket',(x-width*.34,yy,z+.05),(x+width*.34,yy,z+.05),.18,.11,sheet)
  for yy in [.60,top-.20]:b.cyl(name+'_drum',(x,yy,z),.14,width-.09,dark,axis='x')
  # Gear drive on rear side of head, with supported pedestal and covered coupling.
  b.group='Static';B(name+'_motor_bracket',(x+.49,top-.50,z),(.70,.08,.50),steel)
  motor(b,name+'_motor',(x+.48,top-.26,z),.17,.40)
  B(name+'_gearbox',(x+.20,top-.24,z),(.24,.31,.29),dark)
  for yy in [.48,top*.5,top-.60]:B(name+'_stiffening_band',(x,yy,z-.28),(width+.12,.09,.05),dark)
  for xx in [x-width/2,x+width/2]:B(name+'_base_shoe',(xx,.40,z),(.22,.10,.68),steel)
 elevator('FeedElevator',-1,-2.47,6.54)
 trough(b,'North_feed_dock',(-1,.55,-3),(-1,.52,-2.65),.50,.50,steel)
 b.group='Static'
 # Three-leg trestle outside the wet body, with triangulated top frame.
 for x,z in [(-2.83,-1.99),(-2.83,-.54),(-.18,-2.07)]:
  B('Feed_trestle_foot',(x,.39,z),(.38,.08,.38),steel);B('Feed_trestle_post',(x,3.07,z),(.13,5.36,.13),steel)
 b.beam('Feed_trestle_brace',(-2.83,.45,-1.99),(-2.83,5.58,-.54),.075,dark)
 b.beam('Feed_trestle_brace',(-2.83,5.58,-1.99),(-.18,.45,-2.07),.075,dark)
 B('Trestle_top_west',(-2.83,5.57,-1.25),(.18,.18,1.72),steel)
 B('Trestle_top_north',(-1.50,5.57,-2.04),(2.80,.18,.18),steel)
 b.beam('Trestle_cantilever',(-2.83,5.57,-.54),(-.18,5.57,-2.07),.14,steel)
 b.group='FeedDistributor'
 funnel(b,'Distributor_hopper',-1.95,-1.28,5.12,5.85,(.43,.38),(1.50,1.20),paint)
 B('Distributor_rim',(-1.95,5.87,-1.90),(1.58,.08,.08),steel)
 for x in [-2.73,-1.17]:B('Distributor_rim',(x,5.87,-1.28),(.08,.08,1.30),steel)
 B('Distributor_tongue_gate',(-1.95,5.11,-1.28),(.48,.025,.45),dark)
 trough(b,'Feed_head_spout',(-1,6.16,-2.32),(-1.75,5.91,-1.75),.40,.22,sheet)
 # Enclosed downward chute, independent of side chamber and with a real outlet over first cell.
 pipe(b,'Feed_downchute',[(-1.95,5.12,-1.28),(-1.95,4.75,-1.28),(-1.70,3.68,.20),(-1.70,3.10,.20)],.19,sheet)
 flange(b,'Feed_chute_collar',(-1.95,5.10,-1.28),(0,1,0),.19,.25)
 # Refuse drag collector and elevator have a powered path, no uphill gravity duct.
 b.group='Static'
 trough(b,'Heavy_drag_collector',(-1.55,.53,1.34),(2.60,.53,1.34),.35,.30,steel)
 B('Drag_collector_lid',(.52,.84,1.34),(4.20,.035,.39),sheet)
 lid=next(o for o in col.objects if o.name.startswith('Drag_collector_lid'))
 for xx in [-1.28,1.28]:cut(lid,b.cyl('Temporary_draw_opening',(xx,.84,1.34),.115,.30,steel))
 motor(b,'Drag_drive',(-1.91,.64,1.34),.12,.32)
 elevator('RefuseElevator',2.58,1.34,4.54,.54)
 # Heavy elevated head discharges directly to the fixed concentrate lane.
 trough(b,'Heavy_head_chute',(2.62,4.24,1.26),(3.20,2.30,-.45),.40,.24,steel)
 trough(b,'Concentrate_final',(3.20,2.30,-.45),(4,.55,-.45),.50,.50,steel)
 # Washed light product leaves the east weir and drains before its second mouth.
 B('Adjustable_weir',(2.55,2.32,.30),(.055,.13,.69),dark)
 trough(b,'Light_weir_channel',(2.59,2.29,.30),(3.11,1.72,.45),.62,.27,steel)
 b.group='Screens';grate(b,'Light_drain_screen',(2.96,1.96,.42),.36,.57)
 b.group='Static';trough(b,'Tailings_final',(3.11,1.72,.45),(4,.55,.45),.50,.50,steel)
 for x in [2.9,3.15]:
  for z in [-.74,.75]:B('Chute_support',(x,1.07,z),(.09,1.44,.09),steel)
 # Air drive placed NE, away from the feed tower and service stair.
 B('Blower_bed',(1.62,.43,-2.43),(1.85,.15,.62),steel)
 b.cyl('Blower_scroll',(1.12,.98,-2.43),.40,.36,sheet,axis='x')
 motor(b,'Blower_motor',(1.86,.83,-2.43),.23,.73)
 B('Blower_gear_coupling',(1.48,.84,-2.43),(.17,.28,.30),dark)
 ring(b,surf,'Blower_inlet',( .91,.98,-2.43),(1,0,0),.20,.30,.07,steel)
 if lod!='far':
  for d in [-.12,0,.12]:B('Inlet_guard',(.865,.98+d,-2.43),(.025,.024,.35),dark)
 pipe(b,'Air_pressure_riser',[(1.12,1.30,-2.43),(1.12,3.77,-2.43),(1.12,3.77,-1.73)],.115,steel)
 b.group='AirValve';b.cyl('Rotary_valve_body',(1.12,3.76,-1.73),.24,.40,dark,axis='x')
 b.group='Static';motor(b,'Valve_motor',(1.69,3.76,-1.73),.16,.40)
 B('Valve_bracket',(1.36,3.46,-1.73),(1.08,.10,.55),steel)
 for xx in [.90,1.85]:b.beam('Valve_bracket_leg',(xx,3.01,-1.73),(xx,3.46,-1.73),.07,steel)
 pipe(b,'Pulse_air',[(1.12,3.54,-1.73),(1.12,3.01,-1.73)],.105,steel)
 roof=next(o for o in col.objects if o.name.startswith('Air_chamber_roof'));cut(roof,b.cyl('Temporary_pulse_bore',(1.12,3.01,-1.73),.108,.20,steel))
 pipe(b,'Air_vent',[(.96,3.76,-1.73),(.60,3.76,-1.73),(.60,5.13,-1.73),(.83,5.25,-1.73)],.09,steel)
 for yy in [4.1,4.8]:b.beam('Vent_brace',(.60,yy,-1.73),(.60,yy,-2.04),.04,dark)
 B('Vent_mast',(.60,4.03,-2.04),(.055,2.08,.055),steel)
 # Water enters the hutch walls through bored nozzles, rising under fixed decks.
 pipe(b,'West_water_header',[(-4,.65,0),(-2.68,.65,0),(-2.68,1.25,0),(-2.68,1.25,1.12),(1.6,1.25,1.12)],.065,steel)
 for x in [-1.28,1.28]:
  pipe(b,'Hutch_water_branch',[(x,1.25,1.12),(x,1.42,1.12),(x,1.42,.20)],.05,steel)
  for ob in list(col.objects):
   if ob.name.startswith('Hutch_hopper'):
    lo,hi=bounds(ob)
    if lo[0]<x<hi[0] and hi[2]>.4:cut(ob,b.cyl('Temporary_water_bore',(x,1.42,.44),.055,.64,steel,axis='z'))
  b.cyl('Water_valve_stem',(x,1.66,.96),.018,.50,brass)
  ring(b,surf,'Water_handwheel',(x,1.91,.96),(0,1,0),.09,.12,.025,brass)
 flange(b,'Water_dock',(-3.975,.65,0),(1,0,0),.056,.10)
 # Operating platform; stair reaches it with realistic tread rise and clear landing.
 for z in [1.83,2.70]:B('Platform_stringer',(0,1.68,z),(3.85,.15,.12),steel)
 b.group='Platform';grate(b,'Platform',(0,1.79,2.26),3.75,.85);b.group='Static'
 for x in [-1.83,1.83]:
  for z in [1.86,2.68]:B('Platform_post',(x,1.05,z),(.10,1.40,.10),steel)
 for x in [-1.83,0,1.83]:B('Guard_post',(x,2.29,2.73),(.045,1.0,.045),steel)
 for y in [2.30,2.80]:B('Platform_guard',(0,y,2.73),(3.78,.045,.045),steel)
 for z in [1.9,2.64]:
  b.beam('Stair_stringer',(-3.76,.36,z),(-1.76,1.70,z),.095,steel)
  b.beam('Stair_rail',(-3.76,1.31,z),(-1.76,2.72,z),.04,steel)
  for x,y in [(-3.7,.53),(-2.77,1.07),(-1.84,1.79)]:B('Stair_post',(x,y+.46,z),(.045,.92,.045),steel)
 for i in range(8):B('Stair_tread',(-3.60+i*.245,.35+(i+1)*1.45/8-.032,2.27),(.245,.064,.72),sheet)
 B('Control_post',(.30,2.05,1.89),(.08,.55,.08),steel);B('Control_panel',(.30,2.59,1.86),(.62,.69,.18),sheet)
 gauge(b,(.17,2.72,1.975));B('Switch_backplate',(.47,2.47,1.965),(.13,.20,.035),dark);b.beam('Control_lever',(.47,2.47,2.0),(.47,2.57,2.11),.026,black)
 # Drain receiver and explicitly powered lift to the above-ground slime cone.
 B('Drain_receiver',(-2.03,.56,.45),(.62,.42,.45),sheet)
 pipe(b,'Screen_drain',[(2.92,1.75,.42),(2.92,1.45,.42),(2.92,1.05,-.04),(-2.03,.82,-.04),(-2.03,.76,.45)],.055,steel)
 motor(b,'Slime_pump',(-2.50,.60,.45),.13,.29);b.cyl('Pump_volute',(-2.23,.62,.45),.18,.14,steel,axis='x')
 pipe(b,'Slime_pump_suction',[(-2.03,.58,.45),(-2.22,.58,.45)],.055,steel)
 pipe(b,'Slime_pump_riser',[(-2.23,.73,.45),(-2.23,2.18,.45),(-3.02,2.18,1.12)],.055,steel)
 round_cone(b,'Slime_cone',-3.06,.87,.71,2.06,.095,.49,steel)
 ring(b,surf,'Slime_cone_rim',(-3.06,2.06,.87),(0,1,0),.465,.535,.085,dark)
 for angle in [1.05,3.15,5.25]:
  x=-3.06+.43*math.cos(angle);z=.87+.43*math.sin(angle);B('Cone_leg',(x,1.08,z),(.06,1.46,.06),steel)
 b.group='Water';b.cyl('Cone_water',(-3.06,2.025,.87),.45,.007,water);b.group='Static'
 pipe(b,'Cone_overflow',[(-3.06,1.98,1.32),(-3.06,1.98,1.55),(-3,.65,1.67),(-3,.65,2.80),(-3,.65,3)],.075,steel)
 cone=next(o for o in col.objects if o.name.startswith('Slime_cone') and not o.name.startswith('Slime_cone_rim'));cut(cone,b.cyl('Temporary_overflow_bore',(-3.06,1.98,1.32),.079,.24,steel,axis='z'))
 flange(b,'Wastewater_dock',(-3,.65,2.975),(0,0,1),.064,.115)
 B('Sludge_valve',(-3.06,.69,.87),(.20,.17,.20),dark);b.cyl('Sludge_spindle',(-2.87,.69,.87),.018,.20,brass,axis='x');ring(b,surf,'Sludge_handwheel',(-2.76,.69,.87),(1,0,0),.075,.095,.02,brass)
 # Bolted cleanout covers, seam fasteners and hood handles are functional access details.
 for x in [-1.28,1.28]:
  b.cyl('Hutch_access_flange',(x+.38,2.10,.914),.205,.035,dark,axis='z')
  b.cyl('Hutch_access_cover',(x+.38,2.10,.943),.177,.027,steel,axis='z')
  if lod!='far':
   for i in range(8):
    t=i*math.tau/8;bolt(b,(x+.38+.189*math.cos(t),2.10+.189*math.sin(t),.958),'z',.016)
  b.tube('Cover_handle',[(x+.295,2.1,.97),(x+.295,2.1,1.045),(x+.465,2.1,1.045),(x+.465,2.1,.97)],.017,dark)
  for xx in [x-.74,x+.74]:
   b.tube('Hood_handle',[(xx,3.35,-.49),(xx,3.48,-.49),(xx+.20,3.48,-.49),(xx+.20,3.35,-.49)],.018,steel)
  if lod!='far':
   for xx in [x-1.08,x-.54,x,x+.54,x+1.08]:
    for yy in [1.96,2.92]:bolt(b,(xx,yy,.93),'z',.018)
 for z in [-2.75,1.06]:
  x=-1 if z<0 else 2.58
  B('Elevator_cleanout',(x,.83,z),(.37,.46,.035),sheet)
  for xx in [x-.15,x+.15]:
   for yy in [.66,1.00]:bolt(b,(xx,yy,z-.032),'z',.019)
 # Cables follow supports to the drives; no free-floating terminal equipment.
 for pts in [[(.3,2.4,1.80),(.3,1.58,1.80),(.3,1.58,-2.05),(1.86,.97,-2.43)],[(-1,6.18,-2.75),(-1,.80,-2.75),(.3,.80,-2.05)],[(2.9,4.3,1.58),(2.9,1.15,1.58),(1.83,1.15,1.86)],[(1.69,3.93,-1.73),(1.69,3.05,-1.92),(1.86,.97,-2.43)]]:b.tube('Power_cable',pts,.017,black)
 return b

def check(b):
 obs=list(b.col.objects);errors=[];checks=0
 for o in obs:
  checks+=1;lo,hi=bounds(o)
  if lo[0]<-4.03 or hi[0]>4.03 or lo[2]<-3.03 or hi[2]>3.03 or lo[1]<-.002 or hi[1]>6.601:errors.append(o.name+' outside envelope '+str((lo,hi)))
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 pipes=[o for o in obs if o.name.startswith(('Heavy_draw','Feed_downchute','West_water_header','Hutch_water_branch','Air_pressure_riser','Cone_overflow','Slime_pump_riser'))]
 obstacles=[o for o in obs if o.name.startswith(('Main_column','Cross_bearer','Long_bearer','Back_diagonal','Stair_tread','Stair_stringer','Stair_post','Platform_post','Feed_trestle_post','Curved_hood','Slime_cone','Cone_leg'))]
 cache={o.name:tree(o) for o in pipes+obstacles}
 for ob in pipes:
  for barrier in obstacles:
   if ob.name.startswith('Cone_overflow') and barrier.name.startswith('Slime_cone'):continue
   checks+=1
   if cache[ob.name].overlap(cache[barrier.name]):errors.append(ob.name+' intersects '+barrier.name)
 assert not errors,errors
 return {'checks':checks,'failures':errors,'scope':'All LOD bounds/UV/Weathering and selected pipe/frame/stair/hood rest clearances. Not global or swept-motion validation.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'separator_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Separator_G2_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'separator_g2.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(x,position=asset_contract.position(x,spec['footprint'])) for x in ends])]: (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('SEPARATOR_G2_BUILD_COMPLETE',json.dumps(metrics))
