"""8m plain-cylinder process column; shared TL2–3 chassis, empty and filled presets."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut,pipe
from fabricated_ducts import ring
from tray_shapes import shell_sector
from vessel_heads import spherical_head
from column_service_bypass import build_bypass
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from curved_shapes import smooth
from masonry_uv import shared_planar_uv
from contract_checks import transform,anchors
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/process-column-g1';spec=json.loads((doc/'scoped-contract.json').read_text());part_spec=json.loads((doc/'section-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
for col in list(bpy.data.collections):bpy.data.collections.remove(col)
VARIANTS={'filled':['EmptyBlanks','BypassLower','BypassUpper'],'empty':['Module1','Module2','DomeCap','BypassLower','BypassUpper'],'bottom_only':['Module2','EmptyBlanks','BypassLower'],'top_only':['Module1','EmptyBlanks','BypassUpper']}
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');sheet=mat('Local_CoatedCabinet');paint=mat('Shared_BlueShell');brick=mat('Shared_Brick');brass=mat('Accent_Brass');concrete=mat('Local_FineConcrete')

def build(lod):
 random.seed(81002);col=bpy.data.collections.new('process_column_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box
 def flange(name,y,ri=3.86,ro=4.11,depth=.08,m=iron):return ring(b,surf,name,(0,y,0),(0,1,0),ri,ro,depth,m,96 if lod=='near' else 64 if lod=='medium' else 40)
 def arc(name,y,r,a0,a1,rad=.025,m=iron):
  n=max(3,math.ceil((a1-a0)*r/(.22 if lod=='near' else .40)));pts=[(r*math.cos(a0+(a1-a0)*i/n),y,r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)];return b.tube(name,pts,rad,m)
 b.group='Foundation';floor=B('Shared_brick_floor',(0,.11,0),(11.9,.22,11.9),brick);shared_planar_uv(floor)
 # A permanent enclosed base exists even when both slots are empty.
 b.group='PermanentBase';base=shell_sector(b,'Permanent_base_shell',.22,.94,3.90,4,0,math.tau,sheet)
 b.cyl('Permanent_base_roof',(0,.95,0),3.95,.10,iron)
 flange('Base_anchor_ring',.28,3.87,4.14,.10)
 for i in range(32 if lod=='near' else 16):
  t=i*math.tau/(32 if lod=='near' else 16);x,z=4.08*math.cos(t),4.08*math.sin(t);b.cyl('Foundation_anchor',(x,.35,z),.04,.11,steel)
 # Low sump access cover; no large person-scale door squeezed into a 1m base.
 ring(b,surf,'Base_cleanout_boss',(0,.62,3.99),(0,0,1),.20,.27,.13,steel,32)
 b.tube('Base_cleanout_cover',[(0,.62,4.045),(0,.62,4.08)],.235,iron,minimum_segments=32)
 for i in range(8):
  t=i*math.tau/8;b.tube('Cleanout_bolt',[(.247*math.cos(t),.62+.247*math.sin(t),4.05),(.247*math.cos(t),.62+.247*math.sin(t),4.105)],.015,steel)
 # Riveted built-up I columns outside the module envelope.
 b.group='Frame'
 for x in [-4.5,4.5]:
  for z in [-4.5,4.5]:
   B('Column_web',(x,5.1,z),(.065,9.76,.30),iron)
   for dz in [-.16,.16]:B('Column_flange',(x,5.1,z+dz),(.34,9.76,.045),iron)
   B('Frame_foot',(x,.28,z),(.66,.12,.65),iron)
   for dx in [-.24,.24]:
    for dz in [-.23,.23]:b.cyl('Frame_anchor_bolt',(x+dx,.38,z+dz),.033,.12,steel)
   for y in [1,3.5,6,8,9.78]:
    B('Column_splice_plate',(x,y,z+.19),(.30,.34,.025),iron)
    for dx in [-.09,.09]:
     for dy in [-.10,.10]:b.tube('Splice_rivet',[(x+dx,y+dy,z+.198),(x+dx,y+dy,z+.228)],.018,steel)
 for y in [.79,5.80,9.77]:
  for z in [-4.5,4.5]:
   # The final stair rises through the north perimeter: frame its opening instead of crossing the treads.
   if y==5.80 and z==-4.5:
    B('Stair_opening_girder_web',(1.525,y,z),(5.95,.28,.05),iron)
    B('Stair_opening_outer_header',(-2.975,y,-5.32),(3.05,.28,.05),iron)
    for yy in [y-.15,y+.15]:
     B('Stair_opening_girder_flange',(1.525,yy,z),(5.95,.035,.28),iron)
     B('Stair_opening_header_flange',(-2.975,yy,-5.32),(3.05,.035,.28),iron)
    for xx in [-4.5,-1.45]:
     B('Stair_opening_return_web',(xx,y,-4.91),(.05,.28,.82),iron)
     for yy in [y-.15,y+.15]:B('Stair_opening_return_flange',(xx,yy,-4.91),(.28,.035,.82),iron)
   else:
    B('Perimeter_girder_web',(0,y,z),(9.0,.28,.05),iron)
    for yy in [y-.15,y+.15]:B('Perimeter_girder_flange',(0,yy,z),(9.0,.035,.28),iron)
  for x in [-4.5,4.5]:
   B('Perimeter_girder_web',(x,y,0),(.05,.28,9.0),iron)
   for yy in [y-.15,y+.15]:B('Perimeter_girder_flange',(x,yy,0),(.28,.035,9.0),iron)
 # Diagonal bracing on east, west and south. North is the stair access face.
 for low,high in [(2.30,5.52),(7.50,9.55)]:
  for x in [-4.5,4.5]:
   b.beam('Diagonal_brace',(x,low,-4.35),(x,high,4.35),.11,iron,depth=.07)
   b.beam('Diagonal_brace',(x+math.copysign(.12,x),high,-4.35),(x+math.copysign(.12,x),low,4.35),.11,iron,depth=.07)
  b.beam('Rear_diagonal',(-4.35,low,4.5),(4.35,high,4.5),.11,iron,depth=.07)
 # Fixed slot support rings, carried by radial spokes out to the frame girders.
 b.group='SlotSupports'
 for y in [.95,5.96]:
  flange('Slot_bearing_ring',y,3.82,4.12,.08)
  for i in range(8):
   t=math.tau*i/8;d=Vector((math.cos(t),0,math.sin(t)));rr=4.5/max(abs(d.x),abs(d.z))
   b.beam('Bearing_ring_spoke',tuple(d*4.07+Vector((0,y-.08,0))),tuple(d*rr+Vector((0,y-.08,0))),.14,iron,depth=.18)
 # One metre of intermediary pipework, owned by the chassis in both variants.
 b.group='Intermediary'
 flange('Intermediary_lower_ring',5.04,3.82,4.12,.08)
 flange('Intermediary_upper_ring',5.96,3.82,4.12,.08)
 ring(b,surf,'Central_vapour_spool',(0,5.5,0),(0,1,0),.54,.60,1.0,steel,48)
 for y in [5.08,5.92]:ring(b,surf,'Spool_flange',(0,y,0),(0,1,0),.54,.73,.09,iron,48)
 for angle in [30,150,270]:
  t=math.radians(angle);x,z=2.6*math.cos(t),2.6*math.sin(t)
  ring(b,surf,'Liquid_transfer_spool',(x,5.5,z),(0,1,0),.12,.16,1,steel,32)
  for y in [5.06,5.94]:ring(b,surf,'Transfer_flange',(x,y,z),(0,1,0),.12,.23,.08,iron,32)
  b.beam('Spool_support_arm',(x,5.5,z),(3.95*math.cos(t),5.5,3.95*math.sin(t)),.07,iron)
 for angle in [90,210,330]:
  t=math.radians(angle);b.beam('Central_spool_support',(.59*math.cos(t),5.5,.59*math.sin(t)),(3.95*math.cos(t),5.5,3.95*math.sin(t)),.07,iron)
 flange('Pipe_bay_support_band',5.5,3.90,4.0,.08)
 for i in range(8):
  t=i*math.tau/8;x,z=4.02*math.cos(t),4.02*math.sin(t);b.tube('Intermediary_tie_rod',[(x,5.04,z),(x,5.96,z)],.045,iron)
  for y in [5.09,5.91]:b.cyl('Tie_rod_nut',(x,y,z),.07,.05,steel)
 # Temporary blanks make empty a safe construction/maintenance presentation.
 b.group='EmptyBlanks'
 for y in [5.005,5.995]:
  b.cyl('Spool_blank',(0,y,0),.54,.01,iron)
  for angle in [30,150,270]:
   t=math.radians(angle);b.cyl('Transfer_blank',(2.6*math.cos(t),y,2.6*math.sin(t)),.12,.01,iron)
 # Fixed gallery floors and guardrails, with gaps for the north stairs and lower entry.
 b.group='Access'
 for y in [1.0,6.0]:
  gallery=flange('Gallery_floor',y-.035,4.15,4.9,.07,iron)
  if y==1:
   for z,r in [(-.8,.17),(0,.22),(.8,.14)]:cut(gallery,b.cyl('Riser_floor_opening',(4.27,y,z),r+.035,.25,steel))
  for i in range(48 if lod=='near' else 24):
   t=math.tau*i/(48 if lod=='near' else 24);d=Vector((math.cos(t),0,math.sin(t)))
   if y==1 and min(t,math.tau-t)<.27:continue
   b.beam('Gallery_tread_rib',tuple(d*4.18+Vector((0,y+.005,0))),tuple(d*4.85+Vector((0,y+.005,0))),.018,steel,depth=.010)
  for a0,a1 in [(0,78),(102,225),(254,360)]:
   if y>1 and a0==0:a1=225
   if y>1 and a0==102:continue
   for yy in [y+.55,y+1.02]:arc('Gallery_rail',yy,4.86,math.radians(a0),math.radians(a1),.028)
   for degrees in range(a0,a1+1,16):
    t=math.radians(degrees);b.beam('Gallery_post',(4.86*math.cos(t),y,4.86*math.sin(t)),(4.86*math.cos(t),y+1.02,4.86*math.sin(t)),.045,iron)
 # Two switchback flights: 2.5m rise per flight, 5.6m run, 0.8m clear treads.
 for flight,(x0,x1,z,y0) in enumerate([(-2.8,2.8,-5.50,1.0),(2.8,-2.8,-4.65,3.5)]):
  for i in range(1,16):
   x=x0+(x1-x0)*(i-.5)/15;y=y0+2.5*i/15
   B('Stair_tread',(x,y-.025,z),(5.6/15+.015,.05,.8),iron)
   if lod=='near':B('Tread_nosing',(x+(1 if x1>x0 else -1)*.15,y+.002,z),(.025,.008,.78),steel)
  for dz in [-.43,.43]:
   b.beam('Stair_stringer',(x0,y0-.16,z+dz),(x1,y0+2.34,z+dz),.065,iron,depth=.20)
   for h in [.55,1.02]:b.tube('Stair_handrail',[(x0,y0+h,z+dz),(x1,y0+2.5+h,z+dz)],.028,iron)
   for i in range(6):
    t=i/5;x=x0+(x1-x0)*t;y=y0+2.5*t;b.beam('Stair_baluster',(x,y-.06,z+dz),(x,y+1.02,z+dz),.04,iron)
 # Landings connect the flights and bridge to the circular galleries.
 for name,x,y,z,w,depth in [('Lower_landing',-3.15,1,-4.85,1.3,2.15),('Turn_landing',3.25,3.5,-5.10,.9,1.8),('Upper_landing',-3.15,6,-4.40,1.3,1.25)]:
  B(name,(x,y-.045,z),(w,.09,depth),iron)
 for x,z,top in [(-3.7,-5.70,1),(3.65,-5.85,3.5),(3.65,-4.35,3.5),(-3.7,-4.8,6)]:b.beam('Stair_landing_column',(x,.22,z),(x,top-.09,z),.12,iron)
 for z in [-5.96,-4.25]:
  b.tube('Turn_landing_guard',[(2.85,4.52,z),(3.70,4.52,z)],.028,iron)
 b.tube('Turn_landing_end_guard',[(3.70,4.52,-5.96),(3.70,4.52,-4.25)],.028,iron)
 for z in [-5.96,-4.25]:b.beam('Landing_guard_post',(3.70,3.5,z),(3.70,4.52,z),.04,iron)
 for y,z0,z1 in [(1,-5.925,-3.80),(6,-5.025,-3.775)]:
  for z in [z0,z1]:b.beam('Landing_outer_post',(-3.78,y,z),(-3.78,y+1.02,z),.04,iron)
  for h in [.55,1.02]:b.tube('Landing_outer_guard',[(-3.78,y+h,z0),(-3.78,y+h,z1)],.028,iron)
 # Four entry steps onto the lower gallery, with handrails.
 for i in range(4):B('Entry_step',(0,.22+(i+1)*.195-.035,5.77-i*.30),(.95,.07,.32),iron)
 for x in [-.55,.55]:
  b.tube('Entry_handrail',[(x,1.24,5.93),(x,2.02,4.73)],.028,iron)
  for z,y in [(5.93,.22),(4.73,1)]:b.beam('Entry_post',(x,y,z),(x,y+1.02,z),.045,iron)
 # Chassis-owned service risers: capped bank, no invented live recipe connections.
 b.group='Services'
 for z,r in [(-.8,.17),(0,.22),(.8,.14)]:
  pipe(b,'Service_riser',[(5.45,.60,z),(4.27,.60,z),(4.27,5.5,z),(3.92,5.5,z)],r,steel)
  ring(b,surf,'Ground_service_flange',(5.45,.60,z),(1,0,0),r-.012,r+.08,.07,iron,32)
  b.tube('Service_blank',[(5.49,.60,z),(5.515,.60,z)],r+.05,iron)
  for y in [.95,5.80]:b.beam('Riser_clamp_standoff',(4.5,y,z),(4.27,y,z),.07,iron)
 # Manual brass gauge at platform height; mounted to riser rack.
 b.beam('Gauge_bracket',(4.27,1.55,0),(4.55,1.55,0),.055,iron)
 b.tube('Brass_pressure_gauge',[(4.55,1.55,0),(4.55,1.55,.07)],.12,brass,minimum_segments=24)
 B('Gauge_needle',(4.55,1.58,.078),(.015,.11,.008),iron)
 # Two copies of one plain module wrapper; no miniature process assets.
 for index,bottom in enumerate([1.0,6.0]):
  b.group='Module'+str(index+1)
  for ya,yb,m in [(0,.40,paint),(.40,3.95,sheet)]:shell_sector(b,'Generic_cylinder_skin',bottom+ya,bottom+yb,3.975,4,0,math.tau,m)
  flange('Module_lower_flange',bottom+.05,3.86,4.10,.10)
  flange('Module_upper_flange',bottom+3.95,3.86,4.10,.10)
  # End diaphragms have open transfer bores aligned with chassis spools.
  for y in [bottom+.025,bottom+3.975]:
   plate=b.cyl('Module_end_plate',(0,y,0),3.98,.04,sheet)
   cut(plate,b.cyl('Temporary_vapour_bore',(0,y,0),.54,.15,steel))
   for angle in [30,150,270]:
    t=math.radians(angle);cut(plate,b.cyl('Temporary_liquid_bore',(2.6*math.cos(t),y,2.6*math.sin(t)),.12,.15,steel))
   smooth(plate)
  for i in range(16 if lod=='near' else 8):
   t=i*math.tau/(16 if lod=='near' else 8);d=Vector((math.cos(t),0,math.sin(t)))
   for j in range(9 if lod=='near' else 5):
    y=bottom+.25+j*3.45/(8 if lod=='near' else 4);b.tube('Shell_seam_rivet',[tuple(d*3.996+Vector((0,y,0))),tuple(d*4.012+Vector((0,y,0)))],.020,steel)
 # Common top service closure is a chassis part, parked above the open frame when empty.
 b.group='TopClosure'
 b.cyl('Crown_transfer_blank',(0,9.975,0),.54,.050,iron)
 for angle in [30,150,270]:
  t=math.radians(angle);b.beam('Crown_blank_support',(.5*math.cos(t),9.92,.5*math.sin(t)),(4*math.cos(t),9.92,4*math.sin(t)),.07,iron,depth=.08);b.cyl('Crown_liquid_blank',(2.6*math.cos(t),9.975,2.6*math.sin(t)),.12,.050,iron)
 # Crown closure plate rests on corner girders through radial ties; remains in empty variant.
 flange('Crown_frame_ring',9.94,4.105,4.18,.12)
 for i in range(8):
  t=i*math.tau/8;d=Vector((math.cos(t),0,math.sin(t)));rr=4.5/max(abs(d.x),abs(d.z));b.beam('Crown_tie',tuple(d*.50+Vector((0,9.92,0))),tuple(d*rr+Vector((0,9.92,0))),.08,iron,depth=.08)
 # Removable chassis-owned head: 3.5m rounded shell, plus flange and short weather vent (3.75m total).
 b.group='DomeCap'
 dome=spherical_head(b,'Rounded_dome_head',10.03,4.0,3.5,.035,.12,sheet)
 flange('Head_seating_flange',10.015,3.88,4.10,.03,iron)
 for i in range(32 if lod=='near' else 16):
  t=i*math.tau/(32 if lod=='near' else 16);b.cyl('Head_flange_bolt',(4.055*math.cos(t),10.065,4.055*math.sin(t)),.027,.07,steel)
 ring(b,surf,'Crown_vent_neck',(0,13.60,0),(0,1,0),.12,.17,.16,steel,32)
 ring(b,surf,'Vent_seating_collar',(0,13.545,0),(0,1,0),.12,.23,.035,iron,32)
 for i in range(3):
  t=i*math.tau/3;x,z=.15*math.cos(t),.15*math.sin(t);b.cyl('Weatherhood_stay',(x,13.695,z),.014,.06,steel)
 b.cyl('Vent_weatherhood',(0,13.73,0),.27,.04,steel)
 # Offtake penetrates the upper dome along its surface normal; smooth elbows lead outside the galleries.
 sphere_r=(4*4+3.5*3.5)/7;takeoff=Vector((1.6,10.03+math.sqrt(sphere_r*sphere_r-1.6*1.6)-(sphere_r-3.5),0))
 normal=Vector((1.6,math.sqrt(sphere_r*sphere_r-1.6*1.6),0)).normalized()
 cut(dome,b.tube('Dome_takeoff_bore',[tuple(takeoff-normal*.15),tuple(takeoff+normal*.45)],.148,steel,minimum_segments=32));smooth(dome)
 ring(b,surf,'Dome_nozzle_reinforcement',tuple(takeoff+normal*.025),tuple(normal),.148,.28,.085,iron,48)
 join=takeoff+normal*.33
 path=rounded_path([tuple(takeoff-normal*.025),tuple(join),(5.35,join.y,0),(5.35,join.y,2.4),(5.35,2.51,2.4)],.40,12 if lod=='near' else 8)
 hollow_path(b,'Overhead_receiver_pipe',path,.16,.148,steel)
 for y in [3.1,7.5,11.5]:ring(b,surf,'Downpipe_union',(5.35,y,2.4),(0,1,0),.148,.225,.08,iron,32)
 # Upper supports leave with the cap in the empty construction view.
 b.beam('Upper_rack_mast',(5.10,9.78,2.75),(5.10,13.35,2.75),.14,iron)
 for y in [11.4,13.0]:
  ring(b,surf,'Upper_pipe_clamp',(5.35,y,2.4),(0,1,0),.16,.205,.06,iron,32)
  b.beam('Upper_clamp_standoff',(5.10,y,2.75),(5.24,y,2.555),.065,iron)
 b.beam('Overhead_pipe_support_mast',(4.5,9.94,.5),(4.5,join.y-.19,.5),.13,iron)
 b.beam('Overhead_pipe_saddle',(4.5,join.y-.185,.5),(4.5,join.y-.185,0),.10,iron,depth=.05)
 ring(b,surf,'Overhead_pipe_clamp',(4.5,join.y,0),(1,0,0),.16,.205,.075,iron,32)
 b.beam('Overhead_support_diagonal',(4.5,10.6,.5),(4.5,12.2,1.25),.08,iron)
 b.beam('Overhead_support_return',(4.5,9.94,1.25),(4.5,12.2,1.25),.10,iron)
 # Receiver and low rack belong to the chassis and remain in the empty variant.
 b.group='Receiver'
 cx,cz=5.35,2.4
 tank=shell_sector(b,'Receiver_tank_wall',.68,2.30,.525,.55,0,math.tau,sheet)
 bottom=b.cyl('Receiver_bottom',(cx,.68,cz),.545,.06,sheet)
 # shell helpers originate on the column axis; translate their mesh in Godot X/Z.
 for v in tank.data.vertices:v.co.x+=cx;v.co.y-=cz
 head=spherical_head(b,'Receiver_rounded_head',2.30,.55,.25,.025,.148,sheet)
 for v in head.data.vertices:v.co.x+=cx;v.co.y-=cz
 ring(b,surf,'Receiver_inlet_collar',(cx,2.54,cz),(0,1,0),.148,.225,.13,iron,32)
 cut(bottom,b.cyl('Receiver_drain_bore',(cx,.68,cz),.088,.3,steel))
 cut(tank,b.tube('Receiver_gas_bore',[(cx,2.1,1.65),(cx,2.1,2.10)],.078,steel,minimum_segments=24));smooth(tank)
 ring(b,surf,'Receiver_gas_nozzle',(cx,2.1,1.85),(0,0,1),.078,.145,.09,iron,32)
 ring(b,surf,'Receiver_lower_band',(cx,.77,cz),(0,1,0),.546,.558,.16,paint,48)
 for dx in [-.32,.32]:
  for dz in [-.32,.32]:
   b.beam('Receiver_leg',(cx+dx,.22,cz+dz),(cx+dx,.68,cz+dz),.09,iron)
   B('Receiver_foot',(cx+dx,.25,cz+dz),(.20,.06,.20),iron)
 # Low liquid draw and high gas takeoff terminate beside the existing bank, without moving its stubs.
 for label,points,r,y in [('Liquid',[(cx,.70,cz),(cx,.46,cz),(cx,.46,1.45),(5.75,.46,1.45)],.10,.46),('Gas',[(cx,2.1,1.94),(cx,2.1,1.40),(5.75,2.1,1.40)],.09,2.1)]:
  hollow_path(b,'Receiver_'+label+'_outlet',rounded_path(points,.22,8 if lod=='near' else 5),r,r-.012,steel)
  z=points[-1][2];ring(b,surf,'Receiver_'+label+'_flange',(5.75,y,z),(1,0,0),r-.012,r+.065,.07,iron,32)
  b.tube('Receiver_'+label+'_blank',[(5.785,y,z),(5.805,y,z)],r+.035,iron)
 b.beam('Receiver_rack_mast',(5.10,.22,2.75),(5.10,9.80,2.75),.14,iron)
 B('Receiver_rack_foot',(5.10,.26,2.75),(.36,.08,.36),iron)
 for y in [.79,5.80,9.77]:b.beam('Rack_frame_tie',(4.5,y,2.75),(5.10,y,2.75),.09,iron)
 for y in [3.8,6.5,9.3]:
  ring(b,surf,'Downpipe_clamp',(5.35,y,2.4),(0,1,0),.16,.205,.06,iron,32)
  b.beam('Downpipe_clamp_standoff',(5.10,y,2.75),(5.24,y,2.555),.065,iron)
 b.group='EmptyBlanks';b.cyl('Empty_receiver_inlet_blank',(cx,2.601,cz),.148,.008,iron)
 for group,bottom in [('BypassLower',1),('BypassUpper',6)]:
  b.group=group;build_bypass(b,bottom,steel,iron)
 return b

def check(b):
 errors=[];count=0
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  ceiling=13.75 if ob.get('assembly')=='DomeCap' else 10
  if any(lo[i]<[-6,0,-6][i]-.002 or hi[i]>[6,ceiling,6][i]+.002 for i in range(3)):errors.append(ob.name+' exceeds envelope '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' missing surface attributes')
  if ob.get('assembly') in ['Module1','Module2','BypassLower','BypassUpper']:
   offset=1 if ob.get('assembly') in ['Module1','BypassLower'] else 6
   if lo[1]<offset-.001 or hi[1]>offset+4.001:errors.append(ob.name+' exceeds slot height')
 # Stair volume must remain outside cylinder wall, and modules inside support frame.
 for ob in b.col.objects:
  if ob.name.startswith(('Stair_tread','Stair_stringer','Stair_handrail','Stair_baluster','Lower_landing','Upper_landing','Turn_landing')):
   count+=1
   if any(math.hypot(v.co.x,v.co.y)<4.13 for v in ob.data.vertices):errors.append(ob.name+' intrudes into module radius')
 # Braces over either circular gallery retain at least two metres of headroom.
 for ob in b.col.objects:
  if not ob.name.startswith(('Diagonal_brace','Rear_diagonal')):continue
  count+=1
  verts=[v.co for v in ob.data.vertices]
  for edge in ob.data.edges:
   aa,bb=[verts[i] for i in edge.vertices]
   for j in range(41):
    pt=aa.lerp(bb,j/40);r=math.hypot(pt.x,pt.y)
    if 4.15<=r<=4.90:
     gallery=1 if pt.z<6 else 6
     if pt.z<gallery+2:errors.append(ob.name+' obstructs gallery headroom');break
 # Test the stair treads against the level-six opening frame (structural contact at a landing is intended).
 tread_obs=[ob for ob in b.col.objects if ob.name.startswith('Stair_tread')]
 frame_obs=[ob for ob in b.col.objects if ob.name.startswith(('Perimeter_girder','Stair_opening'))]
 for tread in tread_obs:
  lo,hi=bounds(tread)
  for frame in frame_obs:
   aa,bb=bounds(frame);count+=1
   if all(min(hi[i],bb[i])-max(lo[i],aa[i])>.005 for i in range(3)):errors.append(tread.name+' intersects '+frame.name)
 # The actual curved delivery pipe must clear the original frame and walking/access geometry.
 def tree(ob):return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons],all_triangles=False)
 delivery=next(ob for ob in b.col.objects if ob.name.startswith('Overhead_receiver_pipe'))
 dtree=tree(delivery);lo,hi=bounds(delivery)
 for ob in b.col.objects:
  if ob.get('assembly') not in ['Frame','Access']:continue
  aa,bb=bounds(ob);count+=1
  if all(min(hi[i],bb[i])>max(lo[i],aa[i]) for i in range(3)) and dtree.overlap(tree(ob)):errors.append('Delivery pipe intersects '+ob.name)
 for ob in b.col.objects:
  if ob.name.startswith(('Receiver_tank_wall','Receiver_rounded_head')):
   count+=1
   if any(math.hypot(v.co.x,v.co.y)<5.15 for v in ob.data.vertices):errors.append('Receiver impinges on circular access gallery')
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD floor/height envelope, module slot bounds, surface attributes, stair radial clearance, gallery brace headroom, tread/frame intersections, delivery-pipe/frame/access surface intersections and receiver/gallery clearance. Intended structural joints touch; not exhaustive whole-asset intersection certification.'}
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b=build(lod);checks[lod]=check(b);sources.append(b.col);costs={}
 for group in sorted({ob.get('assembly','Static') for ob in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();costs[group]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]={variant:{key:sum(v[key] for g,v in costs.items() if g not in excluded) for key in ['triangles','surfaces']} for variant,excluded in VARIANTS.items()}
 for m in metrics[lod].values():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces'],m
anchors(spec,runtime)
def export(path,excluded=()):
 bpy.ops.object.select_all(action='DESELECT')
 for ob in runtime:
  group=ob.parent.name if ob.parent else ob.name
  if group not in excluded:ob.select_set(True)
 bpy.context.view_layer.objects.active=next(ob for ob in runtime if ob.select_get());bpy.ops.export_scene.gltf(filepath=str(out/path),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for variant,excluded in VARIANTS.items():export('process_column_g1_'+variant+'.glb',excluded)
# Extract reusable process wrapper and non-processing bypass at identical local datums.
part=[]
for group,label,filename,contract in [('Module1','Section','process_column_section_v2.glb',part_spec),('BypassLower','Bypass','process_column_bypass_v2.glb',json.loads((doc/'bypass-contract.json').read_text()))]:
 bpy.ops.object.select_all(action='DESELECT');copies=[]
 for ob in runtime:
  if ob.type=='MESH' and ob.parent.name==group:
   cp=ob.copy();cp.data=ob.data.copy();scene.collection.objects.link(cp);cp.parent=None;cp.name=label+'_'+ob.name.split('_')[-1];cp.location.z=-1;cp.select_set(True);copies.append(cp)
 anchors(contract,copies)
 for ob in copies:ob.select_set(True)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.export_scene.gltf(filepath=str(out/filename),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
 for ob in copies:bpy.data.objects.remove(ob,do_unlink=True)
for ob in runtime+part:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
for col in sources:
 for ob in col.objects:
  if ob.get('assembly') in ['EmptyBlanks','BypassLower','BypassUpper']:ob.hide_render=True;ob.hide_viewport=True
bpy.data.texts.new('Process_Column_G1_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'process_column_g1.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',{'sockets':spec['sockets'],'section_mount':part_spec['mount']})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('PROCESS_COLUMN_G1_COMPLETE',json.dumps(metrics))
