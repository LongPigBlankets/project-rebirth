"""Standalone TL4 dense-medium cyclone separator, fixed ore routing, editable LODs."""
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
spec=json.loads((root/'docs/asset-workflow/reviews/separator-g3/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
concrete=mat('Local_FineConcrete');steel=mat('Local_SatinSteel');dark=mat('Local_DarkAlloy');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');copper=mat('Shared_Copper');black=mat('Accent_CableBlack');polish=mat('Local_PolishedMetal');yellow=mat('Accent_SafetyYellow');green=mat('Emissive_BeaconGreen');amber=mat('Emissive_BeaconAmber')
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
 random.seed(33001);col=bpy.data.collections.new('separator_g3_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 b.group='Static';B('Shared_concrete_raft',(0,.20,0),(7.6,.40,5.6),concrete)
 def pipe_run(n,pts,r=.065,m=steel):return pipe(b,n,pts,r,m)
 def feet(x,z,top):
  B('Frame_foot',(x,.44,z),(.38,.08,.38),dark);B('Frame_column',(x,(top+.48)/2,z),(.15,top-.48,.15),steel)
  if lod!='far':
   for dx in [-.13,.13]:bolt(b,(x+dx,.50,z))
 # High tower supports the preparation hopper, and a separate frame supports cyclone/screens.
 for x in [-2.75,-.65]:
  for z in [-1.72,.52]:feet(x,z,7.0)
  for y in [3.05,6.64]:B('Tower_crossbeam',(x,y,-.60),(.18,.18,2.48),steel)
 for z in [-1.72,.52]:
  for y in [3.05,6.64]:B('Tower_crossbeam',(-1.70,y,z),(2.30,.18,.18),steel)
 for low,hi in [(.55,3.0),(3.2,6.52)]:
  b.beam('Tower_diagonal',(-2.75,low,-1.72),(-2.75,hi,.52),.075,dark)
  b.beam('Tower_diagonal',(-2.75,hi,-1.72),(-.65,low,-1.72),.075,dark)
 for x in [-.22,1.30]:
  for z in [-1.35,1.35]:feet(x,z,5.72)
  B('Cyclone_bearer',(x,5.65,0),(.15,.18,2.88),steel)
 for z in [-1.35,1.35]:B('Cyclone_bearer',(.54,5.65,z),(1.68,.18,.15),steel)
 # Tilt the entire open, thick-walled cyclone 15 degrees toward the sinks screen.
 def tilt_point(p):
  x,y,z=p;v=y-5.4;return(.70+x*math.cos(math.pi/12)-v*math.sin(math.pi/12),5.4+x*math.sin(math.pi/12)+v*math.cos(math.pi/12),z)
 def tilted(ob):
  for v in ob.data.vertices:
   q=tilt_point((v.co.x,v.co.z,-v.co.y));v.co=(q[0],-q[2],q[1])
  ob.data.update();return ob
 b.group='Cyclone'
 tilted(round_cone(b,'Cyclone_wear_cone',0,0,4.30,6.00,.125,.46,steel))
 tilted(round_cone(b,'Cyclone_blue_barrel',0,0,6.00,6.67,.46,.46,paint))
 for y,r in [(4.31,.125),(6.0,.46),(6.65,.46)]:
  tilted(ring(b,surf,'Cyclone_girth_flange',(0,y,0),(0,1,0),r-.026,r+.065,.07,dark))
  if lod!='far':
   for i in range(12):t=i*math.tau/12;tilted(b.cyl('Cyclone_flange_bolt',((r+.035)*math.cos(t),y+.055,(r+.035)*math.sin(t)),.02,.07,steel))
 top=tilted(b.cyl('Cyclone_top_lid',(0,6.69,0),.46,.055,paint))
 vortex=tilt_point((0,6.69,0));axis=Vector(tilt_point((0,7,0)))-Vector(tilt_point((0,6,0)))
 # Lid bore follows the tilted axis via the same transform.
 cut(top,tilted(b.cyl('Temporary_vortex_bore',(0,6.69,0),.165,.30,steel)))
 # Tangential nozzle enters the barrel through an actual side aperture.
 inlet=tilt_point((.45,6.35,0));barrel=next(o for o in col.objects if o.name.startswith('Cyclone_blue_barrel'))
 # Tangential entry from the rear at the east quadrant; wear box bridges to the barrel.
 cut(barrel,b.cyl('Temporary_tangential_bore',(inlet[0]-.07,inlet[1],-.23),.12,.62,steel,axis='z'))
 B('Inlet_wear_box',(inlet[0]-.07,inlet[1],-.43),(.27,.30,.35),dark)
 box=next(o for o in col.objects if o.name.startswith('Inlet_wear_box'));cut(box,b.cyl('Temporary_inlet_box_bore',(inlet[0]-.07,inlet[1],-.43),.12,.55,steel,axis='z'))
 # Collar and short brackets carry the shell on the upper frame.
 for z in [-.47,.47]:B('Cyclone_saddle_tab',(.54,5.79,z),(1.68,.12,.18),steel)
 b.group='Static'
 # Hopper rim hangers transfer load to the tower crossbars.
 for zz in [-1.24,0]:
  B('Hopper_load_beam',(-1.70,6.64,zz),(2.25,.15,.13),steel)
  for xx in [-2.55,-1.05]:B('Hopper_rim_hanger',(xx,7.12,zz),(.07,.96,.07),steel)
 # Feed elevator head is above its sieve, unlike the legacy brief.
 x=-1.;z=-2.46;top_y=8.32;b.group='FeedElevator'
 B('Feed_elevator_rear',(x,4.36,z-.24),(.62,7.84,.05),sheet)
 for xx in [x-.32,x+.32]:B('Feed_elevator_side',(xx,4.36,z),(.055,7.84,.50),steel)
 for yy in [.46,8.29]:B('Feed_elevator_cap',(x,yy,z),(.71,.06,.58),dark)
 for xx in [x-.23,x+.23]:b.tube('Feed_chain',[(xx,.63,z+.07),(xx,8.06,z+.07)],.014,dark)
 count=23 if lod=='near' else 15 if lod=='medium' else 10
 for i in range(count):trough(b,'Feed_bucket',(x-.21,.74+i*7.25/(count-1),z+.04),(x+.21,.74+i*7.25/(count-1),z+.04),.18,.12,sheet)
 for yy in [.62,8.08]:b.cyl('Feed_drum',(x,yy,z),.145,.48,dark,axis='x')
 b.group='Static';B('Elevator_motor_bracket',(-.49,7.79,z),(.68,.07,.50),steel);motor(b,'Elevator_motor',(-.48,8.02,z),.17,.42);B('Elevator_gearbox',(-.75,8.03,z),(.22,.29,.29),dark)
 for yy in [.55,3.05,6.60]:B('Elevator_mount',(-1,yy,-2.02),(.62,.12,.46),steel)
 trough(b,'North_feed_dock',(-1,.55,-3),(-1,.53,-2.64),.5,.50,steel)
 # Sieve bend and conditioning hopper, all downhill from the elevator.
 b.group='FeedPreparation';funnel(b,'Conditioning_hopper',-1.80,-.62,6.82,7.56,(.40,.38),(1.58,1.35),paint)
 for zz in [-1.32,.08]:B('Hopper_rim',(-1.80,7.58,zz),(1.69,.065,.07),steel)
 for xx in [-2.63,-.97]:B('Hopper_rim',(xx,7.58,-.62),(.07,.065,1.43),steel)
 trough(b,'Head_feed_spout',(-1,8.10,-2.26),(-1.50,7.96,-1.90),.41,.20,sheet)
 trough(b,'Desliming_pan',(-1.50,7.87,-1.90),(-1.80,7.62,-1.28),.74,.17,steel)
 for i in range(18 if lod=='near' else 10):
  t=i/(17 if lod=='near' else 9);B('Deslime_screen_bar',(-1.50-.30*t,7.91-.25*t,-1.90+.62*t),(.69,.025,.022),polish)
 b.group='Static'
 # Small open receiving tanks model the actual liquid volumes above ground.
 def tank(n,x,z,w,d,top,group='Receivers'):
  b.group=group;floor=.45;B(n+'_floor',(x,floor,z),(w,.10,d),steel)
  for xx in [x-w/2,x+w/2]:B(n+'_side',(xx,(floor+top)/2,z),(.045,top-floor,d),sheet)
  for zz in [z-d/2,z+d/2]:B(n+'_end',(x,(floor+top)/2,zz),(w,top-floor,.045),sheet)
  for zz in [z-d/2,z+d/2]:B(n+'_lip',(x,top,zz),(w+.07,.06,.07),dark)
  b.group='Static'
 tank('Correct_medium',-1.42,-.18,1.42,1.0,1.47)
 tank('Dilute_medium',1.48,-1.96,1.20,.78,1.17)
 pipe_run('Prepared_feed_drop',[(-1.80,6.82,-.62),(-1.80,1.62,-.62),(-1.60,1.53,-.35)],.17)
 # Slurry pumps: bored volutes, visible motor supports, covered couplings.
 def pump(n,x,z,y=.78):
  b.group='Static';B(n+'_skid',(x+.24,.47,z),(1.06,.14,.57),steel)
  motor(b,n+'_motor',(x+.50,y,z),.20,.54)
  b.cyl(n+'_volute',(x-.02,y,z),.24,.18,steel,axis='x')
  B(n+'_coupling_guard',(x+.20,y,z),(.27,.27,.32),yellow)
  ob=next(o for o in reversed(list(col.objects)) if o.name.startswith(n+'_volute'));cut(ob,b.cyl('Temporary_suction_bore',(x-.02,y,z),.09,.30,steel,axis='x'))
  return x-.12,y,z
 feed_suction=pump('Cyclone_feed_pump',-.05,-1.78,.84)
 pipe_run('Feed_pump_suction',[(-1.42,.88,-.71),(-1.42,.84,-2.08),(-.17,.84,-2.08),feed_suction],.09)
 # Pump discharge is distinct from the return line; pressure comes from the pump, not nominal head.
 pipe_run('Cyclone_pressure_feed',[(-.05,1.03,-1.78),(.25,1.30,-1.78),(.25,6.20,-1.78),(inlet[0]-.07,inlet[1],-1.78),(inlet[0]-.07,inlet[1],-.45)],.115)
 flange(b,'Cyclone_feed_flange',(inlet[0]-.07,inlet[1],-.62),(0,0,1),.117,.18)
 gauge(b,(inlet[0]+.20,inlet[1]-.2,-.90))
 # Twin sloped drain-and-rinse assemblies, separated for the two fractions.
 def screen_y(x,grade):return (3.84 if grade==0 else 3.29)-(x-.10)*.215
 for idx,zz in enumerate([-.65,.65]):
  for xx in [.05,2.75]:
   yy=screen_y(xx,idx)
   for zside in [zz-.43,zz+.43]:
    feet(xx,zside,yy-.25);b.cyl('Screen_rubber_mount',(xx,yy-.14,zside),.07,.20,black)
  b.group='ScreenDecks'
  for zside in [zz-.45,zz+.45]:b.beam('Screen_blue_side',(.03,screen_y(.03,idx)+.12,zside),(2.78,screen_y(2.78,idx)+.12,zside),.075,paint,depth=.30)
  n=38 if lod=='near' else 23 if lod=='medium' else 14
  for i in range(n):
   xx=.10+i*2.60/(n-1);B('Rinse_screen_bar',(xx,screen_y(xx,idx),zz),(.025,.035,.83),polish)
  for xx in [.15,1.42,2.65]:B('Screen_crossbar',(xx,screen_y(xx,idx)-.045,zz),(.07,.06,.84),steel)
  # Partial curved splash hood leaves front half and spray bars visible.
  vs=[];steps=18 if lod=='near' else 10
  for xx in [.18,1.20]:
   for i in range(steps+1):t=i/steps*math.pi/2;vs.append((xx,screen_y(xx,idx)+.20+.28*math.sin(t),zz-.08-.38*math.cos(t)))
  ob=b.mesh('Screen_splash_hood',vs,[(i,i+1,steps+2+i,steps+1+i) for i in range(steps)],paint);smooth(ob)
  solid=ob.modifiers.new('Splash_sheet_thickness','SOLIDIFY');solid.thickness=.02;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=solid.name)
  b.group='Static'
  # Drain and rinse catch pans have separate bored sumps.
  for part,(xa,xb) in enumerate([(.10,1.39),(1.43,2.72)]):
   trough(b,'Catch_pan_'+str(idx)+'_'+str(part),(xa,screen_y(xa,idx)-.19,zz),(xb,screen_y(xb,idx)-.19,zz),.83,.13,sheet)
   xx=(xa+xb)/2;floor=next(o for o in reversed(list(col.objects)) if o.name.startswith('Catch_pan_'+str(idx)+'_'+str(part)+'_floor'))
   cut(floor,b.cyl('Temporary_pan_drain',(xx,screen_y(xx,idx)-.19,zz),.055,.26,steel))
   if part==0:pts=[(xx,screen_y(xx,idx)-.19,zz),(xx,2.20,zz),(-.40,1.72,zz),(-1.10,1.58,-.05)]
   else:pts=[(xx,screen_y(xx,idx)-.19,zz),(xx,2.10,zz),(2.22,1.50,-1.46),(1.78,1.27,-1.80)]
   pipe_run('Correct_drain' if part==0 else 'Dilute_drain',pts,.05)
  # Eccentric drive supported on screen bracket; source named separately for later motion.
  B('Screen_drive_bracket',(1.82,screen_y(1.82,idx)-.02,zz+.55),(.66,.07,.27),steel)
  motor(b,'Screen_vibrator',(1.82,screen_y(1.82,idx)+.18,zz+.55),.15,.44)
  lane=-.45 if idx==0 else .45
  trough(b,'Product_transition',(2.78,screen_y(2.78,idx),zz),(3.20,2.05 if idx==0 else 1.80,lane),.50,.32,steel)
  trough(b,'Final_product_chute',(3.20,2.05 if idx==0 else 1.80,lane),(4,.55,lane),.50,.50,steel)
 # Actual sinks and floats delivery routes terminate over their respective decks.
 apex=tilt_point((0,4.30,0));pipe_run('Cyclone_sinks',[apex,(apex[0],4.12,0),(.46,4.10,-.65)],.122)
 pipe_run('Cyclone_overflow',[vortex,(.35,7.03,0),(.35,7.03,1.68),(.35,3.73,1.68),(.35,3.71,.65)],.158)
 # Magnetic recovery tank is raised so both drum products descend to recovery vessels.
 b.group='MagneticTank';tx=-1.17;tz=1.81
 B('Magnetic_tank_floor',(tx,1.78,tz),(1.73,.08,1.03),steel)
 for xx in [tx-.87,tx+.87]:B('Magnetic_tank_end',(xx,2.10,tz),(.05,.64,1.07),paint)
 for zz in [tz-.53,tz+.53]:B('Magnetic_tank_side',(tx,2.10,zz),(1.78,.64,.045),paint)
 b.group='Static'
 for xx in [tx-.75,tx+.75]:
  for zz in [tz-.42,tz+.42]:feet(xx,zz,1.78)
 b.group='MagneticDrum';b.cyl('Magnetite_recovery_drum',(tx,2.37,tz),.41,1.53,polish,axis='x')
 for xx in [tx-.78,tx+.78]:b.cyl('Drum_endplate',(xx,2.37,tz),.42,.06,dark,axis='x')
 b.group='Static';B('Drum_drive_bracket',(-.02,2.12,tz),(.73,.08,.48),steel);motor(b,'Drum_motor',(-.04,2.37,tz),.18,.48)
 B('Drum_scraper',(tx,2.45,1.40),(1.45,.07,.12),dark)
 trough(b,'Magnetite_scraper_pan',(-.48,2.32,1.38),(-1.90,2.28,1.38),.22,.12,steel)
 # Magnetic concentrate densifier and return pump.
 round_cone(b,'Magnetite_densifier',-2.69,1.28,.84,2.08,.08,.34,steel)
 pipe_run('Recovered_magnetite',[(-1.90,2.28,1.38),(-2.69,2.23,1.28)],.085)
 for angle in [.3,2.4,4.5]:feet(-2.69+.29*math.cos(angle),1.28+.29*math.sin(angle),1.80)
 return_suction=pump('Recovered_medium_pump',-2.15,.73,.74)
 pipe_run('Densifier_underflow',[(-2.69,.84,1.28),(-2.69,.74,.73),return_suction],.065)
 pipe_run('Recovered_return',[(-2.15,.94,.73),(-2.15,1.75,.73),(-1.40,1.60,.20)],.065)
 # Dilute slurry is pumped to the drum, preserving an explicit lift.
 dilute_suction=pump('Dilute_slurry_pump',2.59,-1.99,.78)
 pipe_run('Dilute_pump_suction',[(2.06,.78,-1.96),dilute_suction],.065)
 recovery_path=[(2.59,.98,-1.99),(3.38,.20,-1.99),(3.38,.20,2.80),(-.70,.20,2.80),(-.70,2.70,2.80),(-.85,2.70,2.30),(-.85,2.48,2.30)]
 pipe_run('Dilute_to_drum',recovery_path,.065)
 # Sleeved service route below the slab keeps the cabinet approach clear.
 slab=next(o for o in col.objects if o.name.startswith('Shared_concrete_raft'))
 cut(slab,b.tube('Temporary_recovery_sleeve',recovery_path,.09,concrete))
 # Wastewater thickener and final dock; effluent falls from the raised drum.
 round_cone(b,'Slime_thickener',-3.13,-.73,.63,1.90,.09,.43,steel)
 for angle in [.4,2.5,4.6]:feet(-3.13+.38*math.cos(angle),-.73+.38*math.sin(angle),1.62)
 pipe_run('Drum_effluent',[(-1.94,2.27,1.81),(-2.45,2.25,1.81),(-3.13,2.05,-.55)],.075)
 pipe_run('Dirty_water_out',[(-3.13,1.82,-.34),(-3.60,1.70,-.18),(-3.60,.65,2.86),(-3,.65,2.86),(-3,.65,3)],.075)
 ring(b,surf,'Dirty_water_dock',(-3,.65,2.975),(0,0,1),.064,.12,.05,steel)
 B('Thickener_sludge_valve',(-3.13,.63,-.73),(.20,.14,.20),dark)
 # Hand-charged magnetite hopper; no new external media port is implied.
 b.group='MagnetiteScrew';funnel(b,'Magnetite_bag_hopper',-.14,2.34,.88,1.53,(.23,.25),(.76,.75),sheet)
 grate(b,'Bag_slitting_grid',(-.14,1.56,2.34),.70,.68)
 b.group='Static'
 for xx in [-.46,.18]:
  for zz in [2.05,2.66]:feet(xx,zz,1.23)
 pipe_run('Hand_screw_casing',[(-.14,.90,2.34),(-.68,1.40,.27)],.082,dark)
 # The screw is inclined and mechanically driven by its hand crank, not a gravity return.
 b.cyl('Screw_crank_shaft',(-.14,1.04,2.75),.018,.17,steel,axis='z');b.beam('Screw_crank',(-.14,1.04,2.82),(-.34,1.04,2.82),.025,dark)
 # Potable/rinse-water circuit with understated pipe bands and physical spray tips.
 pipe_run('Fresh_water_header',[(-4,.65,0),(-3.65,.65,0),(-3.65,3.20,0),(-3.65,3.20,-2.08),(2.20,3.20,-2.08)],.063)
 flange(b,'Water_in_dock',(-3.975,.65,0),(1,0,0),.055,.10)
 pipe_run('Deslime_water_riser',[(-3.65,3.20,-2.08),(-3.65,7.92,-2.08),(-1.57,7.92,-2.08),(-1.57,8.10,-1.63)],.04)
 b.cyl('Deslime_spray_bar',(-1.57,8.10,-1.63),.034,.73,steel,axis='x')
 for xx in [-1.83,-1.66,-1.49,-1.32]:b.cyl('Spray_nozzle',(xx,8.045,-1.63),.018,.07,dark)
 for idx,zz in enumerate([-.65,.65]):
  yy=screen_y(2.08,idx)+.53
  pipe_run('Rinse_water_branch',[(2.20,3.20,-2.08),(2.20,yy,-1.45),(2.08,yy,zz-.42)],.037)
  b.cyl('Rinse_spray_bar',(2.08,yy,zz),.034,.83,steel,axis='z')
  for zt in [zz-.30,zz-.10,zz+.10,zz+.30]:b.cyl('Rinse_nozzle',(2.08,yy-.054,zt),.017,.065,dark)
  for zt in [zz-.44,zz+.44]:B('Spray_bar_stanchion',(2.08,yy-.22,zt),(.035,.44,.035),steel)
 pipe_run('Deslime_drain',[(-1.66,7.72,-1.70),(-.35,7.48,-2.04),(-.35,1.37,-2.04),(1.12,1.30,-1.96)],.045)
 # Two service landings and fixed ladders fit without a steep, inadequate stair.
 for yy,z0,z1 in [(3.10,.46,2.44),(6.62,-1.80,.50)]:
  b.group='Access';grate(b,'Service_landing',(-3.12,yy,(z0+z1)/2),.72,z1-z0)
  b.group='Static'
  for zz in [z0,z1]:b.beam('Landing_bracket',(-2.75,yy-.40,zz),(-3.47,yy-.05,zz),.075,steel)
  for zz in [z0,(z0+z1)/2,z1]:B('Rail_post',(-3.51,yy+.5,zz),(.045,1.0,.045),yellow)
  for y in [yy+.52,yy+1.0]:B('Landing_outer_rail',(-3.51,y,(z0+z1)/2),(.045,.045,z1-z0),yellow)
  B('Kick_plate',(-3.51,yy+.09,(z0+z1)/2),(.035,.18,z1-z0),yellow)
 for bottom,top,zz in [(.42,3.10,2.60),(3.10,6.62,.69)]:
  for xx in [-3.38,-2.86]:B('Ladder_side',(xx,(bottom+top+.85)/2,zz),(.045,top-bottom+.85,.045),steel)
  n=round((top-bottom)/.28)
  for i in range(n):b.cyl('Ladder_rung',(-3.12,bottom+.22+i*.28,zz),.019,.55,steel,axis='x')
  if top>5:
   for yy in [4.0,4.8,5.6,6.4]:
    pts=[(-3.12+.36*math.cos(t*math.pi/12),yy,zz+.08+.36*math.sin(t*math.pi/12)) for t in range(13)]
    b.tube('Ladder_cage_hoop',pts,.018,steel)
 # Cabinet at ground level, medium density indication and TL4 status light.
 B('Control_feet',(1.2,.49,2.41),(.83,.16,.45),steel);B('Control_cabinet',(1.2,1.16,2.41),(.80,1.22,.40),sheet)
 B('Control_door',(1.2,1.16,2.625),(.74,1.14,.035),sheet);gauge(b,(1.04,1.43,2.665));gauge(b,(1.39,1.43,2.665))
 B('Density_scale',(1.05,.96,2.666),(.12,.32,.035),dark)
 b.tube('Density_U_tube',[(1.015,1.11,2.704),(1.015,.82,2.704),(1.09,.82,2.704),(1.09,1.11,2.704)],.012,polish)
 B('Cabinet_handle',(1.51,1.09,2.68),(.022,.17,.03),dark);B('Beacon_post',(1.2,1.98,2.41),(.045,.40,.045),steel)
 b.cyl('Amber_lens',(1.2,2.18,2.41),.075,.12,amber);b.cyl('Green_lens',(1.2,2.31,2.41),.075,.12,green);b.cyl('Beacon_cap',(1.2,2.39,2.41),.085,.04,dark)
 # Pipe clamps, wear flange bolts, and supported cable trays give readable engineering detail.
 feet(-2.50,-.62,6.64)
 for yy in [2.0,4.2,6.1]:b.beam('Feed_pipe_clamp',(-1.80,yy,-.62),(-2.50,yy,-.62),.045,dark)
 for yy in [2.0,4.2,6.1]:b.beam('Water_riser_clamp',(-3.65,yy,-2.08),(-2.75,yy,-1.72),.045,steel)
 for pts in [[(1.2,1.0,2.20),(1.2,.61,2.20),(2.30,.61,2.20),(2.30,.61,-1.99)],[(2.30,.62,-1.99),(.4,.62,-1.99),(.4,.84,-1.31)],[(-.49,8.1,-2.46),(-.49,.70,-2.46),(.4,.70,-1.99)]]:b.tube('Motor_cable',pts,.016,black)
 # Bore receiving tank junctions instead of pushing stubs through opaque panels.
 for n,x,y,z,r,axis in [('Correct_medium_end',-1.42,.88,-.68,.095,'z'),('Dilute_medium_side',2.08,.78,-1.96,.07,'x'),('Magnetic_tank_end',-2.04,2.27,1.81,.08,'x')]:
  for ob in list(col.objects):
   if ob.name.startswith(n):cut(ob,b.cyl('Temporary_receiver_bore',(x,y,z),r,.22,steel,axis=axis))
 cone=next(o for o in col.objects if o.name.startswith('Slime_thickener'));cut(cone,b.cyl('Temporary_thickener_bore',(-3.13,1.82,-.34),.08,.28,steel,axis='z'))
 return b

def check(b):
 obs=list(b.col.objects);errors=[];checks=0
 for o in obs:
  checks+=1;lo,hi=bounds(o)
  if lo[0]<-4.03 or hi[0]>4.03 or lo[2]<-3.03 or hi[2]>3.03 or lo[1]<-.002 or hi[1]>8.401:errors.append(o.name+' outside envelope '+str((lo,hi)))
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 pipes=[o for o in obs if o.name.startswith(('Prepared_feed_drop','Cyclone_pressure_feed','Cyclone_sinks','Cyclone_overflow','Fresh_water_header','Deslime_water_riser','Dirty_water_out','Dilute_to_drum'))]
 obstacles=[o for o in obs if o.name.startswith(('Frame_column','Tower_crossbeam','Tower_diagonal','Cyclone_bearer','Service_landing','Ladder_side','Control_cabinet','Screen_blue_side','Magnetite_recovery_drum'))]
 cache={o.name:tree(o) for o in pipes+obstacles}
 for ob in pipes:
  for barrier in obstacles:
   if ob.name.startswith('Cone_overflow') and barrier.name.startswith('Slime_cone'):continue
   checks+=1
   if cache[ob.name].overlap(cache[barrier.name]):errors.append(ob.name+' intersects '+barrier.name)
 # Tall support columns must not pierce either active screen deck.
 screens=[o for o in obs if o.name.startswith(('Rinse_screen_bar','Screen_blue_side'))]
 columns=[o for o in obs if o.name.startswith('Frame_column') and bounds(o)[1][1]>5]
 for deck in screens:
  for column in columns:
   checks+=1
   if tree(deck).overlap(tree(column)):errors.append(deck.name+' intersects '+column.name)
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
bpy.ops.export_scene.gltf(filepath=str(out/'separator_g3.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Separator_G3_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'separator_g3.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(x,position=asset_contract.position(x,spec['footprint'])) for x in ends])]: (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('SEPARATOR_G3_BUILD_COMPLETE',json.dumps(metrics))
