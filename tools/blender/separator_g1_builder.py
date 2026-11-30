"""Raised, manually worked two-cell mineral jig; staged standalone Separator G1."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from fabricated_ducts import ring
from curved_shapes import smooth
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from contract_checks import transform
import shared_materials,asset_contract,tokens
from masonry_uv import shared_planar_uv
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/separator-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
concrete=mat('Local_FineConcrete');iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');brass=mat('Accent_Brass');wood=bpy.data.materials['Workshop_Timber'];brick=mat('Shared_Brick');stone=mat('Local_AbrasiveStone')
water=bpy.data.materials.new('Separator_ProcessWater');water.use_nodes=True;bs=water.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.10,.18,.17,.72);bs.inputs['Roughness'].default_value=.2;bs.inputs['Alpha'].default_value=.72
library=json.loads((root/'data/catalog/style_tokens.json').read_text());assert not asset_contract.port_problems(spec,library),asset_contract.port_problems(spec,library)
ends=asset_contract.ports(spec,library)
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(v[i] for v in ps) for i in range(3)],[max(v[i] for v in ps) for i in range(3)]
def surf(b,n,v,f,m,c=False):
 o=b.mesh(n,v,f,m)
 if c:smooth(o)
 return o
def cut(o,c):
 mod=o.modifiers.new('Real_pipe_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=c;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(c,do_unlink=True)
def pipe(b,n,pts,r=.07,m=None):return hollow_path(b,n,rounded_path(pts,.11,5 if b.lod=='near' else 3),r,r-.012,m or iron)
def funnel(b,n,cx,cz,y0,y1,bottom,top,m):
 # Four thick walls around open upper and lower rectangles.
 rings=[]
 for y,w,d in [(y0,*bottom),(y1,*top)]:rings.append([(cx-w/2,y,cz-d/2),(cx+w/2,y,cz-d/2),(cx+w/2,y,cz+d/2),(cx-w/2,y,cz+d/2)])
 for i in range(4):
  j=(i+1)%4;v=[rings[0][i],rings[0][j],rings[1][j],rings[1][i]];off=Vector((cx,0,cz))-Vector(v[0]);off.y=0;off.normalize();off*=.035
  vs=v+[tuple(Vector(p)+off) for p in v]
  b.mesh(n,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
def trough(b,n,p,q,width,height,m):
 p=Vector(p);q=Vector(q);side=(q-p).cross(Vector((0,1,0))).normalized();lift=Vector((0,height,0))
 b.beam(n+'_floor',p,q,width,m,depth=.035)
 for sg in [-1,1]:
  a=p+side*width/2;c=q+side*width/2
  if sg<0:a=p-side*width/2;c=q-side*width/2
  v=[tuple(a),tuple(c),tuple(c+lift),tuple(a+lift)];off=side*.025
  b.mesh(n+'_side',v+[tuple(Vector(t)+off) for t in v],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
def build(lod):
 random.seed(31001);col=bpy.data.collections.new('separator_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Static' # TL1-2: no concrete raft; isolated stone footings only.
 b.group='Frame'
 # Four braced timber bent frames carry the jig cells and operating deck.
 for z in [-1.72,-.2,.2,1.72]:
  for x in [-.25,1.32]:
   B('Frame_iron_shoe',(x,.32,z),(.27,.14,.27),iron);B('Frame_post',(x,1.48,z),(.19,2.20,.19),wood)
  B('Frame_head_beam',(.535,2.56,z),(1.80,.20,.20),wood)
  b.beam('Frame_diagonal',(-.25,.42,z),(1.32,2.45,z),.11,wood)
 for x in [-.25,1.32]:B('Longitudinal_support',(x,2.56,0),(.20,.20,3.62),wood)
 # West operator deck y1.8, with nine-step south stair. Solid treads meet stringers.
 for x in [-2.25,-.55]:
  for z in [-1.7,1.65]:
   B('Deck_post',(x,1.0,z),(.16,1.50,.16),wood);B('Deck_shoe',(x,.30,z),(.24,.10,.24),iron)
  B('Deck_long_beam',(x,1.68,0),(.16,.18,3.55),wood)
 for i in range(18):B('Deck_plank',(-1.4,1.765,-1.7+i*.20),(1.82,.07,.188),wood)
 # Stair runs eastward across south face; arrival joins deck by short landing.
 for i in range(9):
  x=-3.35+i*.30;y=.25+(i+1)*(1.55/9)
  B('Stair_tread',(x,y-.045,2.30),(.30,.09,.84),wood)
 for z in [1.91,2.69]:b.beam('Stair_stringer',(-3.53,.30,z),(-.79,1.72,z),.13,wood)
 B('Upper_stair_landing',(-.83,1.765,1.96),(.88,.07,.58),wood)
 for z in [-1.7,0,1.62]:
  B('Walkway_rail_post',(-2.27,2.3,z),(.07,1.0,.07),wood)
 for y in [2.3,2.79]:B('Walkway_rail',(-2.27,y,0),(.065,.065,3.5),wood)
 for z in [1.9,2.70]:
  for x,y in [(-3.4,.47),(-2.2,1.13),(-.86,1.8)]:B('Stair_rail_post',(x,y+.45,z),(.065,.9,.065),wood)
  b.beam('Stair_hand_rail',(-3.45,1.39,z),(-.81,2.76,z),.065,wood)
 # Raised cells. Heavy fines collect through the screen into high-level hutch outlets.
 for idx,z in enumerate([-.91,.91]):
  x=.55;b.group='Vessels'
  funnel(b,'Jig_hutch',x,z,2.13,2.66,(.30,.30),(1.42,1.42),iron)
  B('Jig_west_wall',(-.17,2.925,z),(.045,.54,1.46),iron)
  B('Jig_east_wall',(1.27,2.925,z),(.045,.54,1.46),iron)
  for zz in [z-.71,z+.71]:B('Jig_end_wall',(x,2.925,zz),(1.44,.54,.045),iron)
  # Outlet apertures: liquid overflow has its own pipe, not an intersecting stub.
  wall=next(o for o in reversed(list(col.objects)) if o.name.startswith('Jig_east_wall'))
  cut(wall,b.cyl('Temporary_overflow_bore',(1.27,3.035,z),.106,.16,iron,axis='x'))
  for yy in [2.70,3.18]:
   for xx in [-.20,1.30]:B('Tub_rim_long',(xx,yy,z),(.085,.07,1.55),iron)
   for zz in [z-.75,z+.75]:B('Tub_rim_end',(x,yy,zz),(1.5,.07,.085),iron)
  if lod!='far':
   for xx in [-.20,1.30]:
    for zz in [z-.55,z,z+.55]:
     for yy in [2.78,3.09]:b.cyl('Tub_rivet',(xx,yy,zz),.015,.052,steel,axis='x')
  b.group='Basket_'+str(idx+1)
  for xx in [-.07,1.17]:B('Basket_side',(xx,2.86,z),(.05,.20,1.26),iron)
  for zz in [z-.61,z+.61]:B('Basket_end',(x,2.86,zz),(1.28,.20,.05),iron)
  count=14 if lod=='near' else 10 if lod=='medium' else 7
  for j in range(count):
   v=-.055+j*(1.21/(count-1));B('Screen_bar_x',(x,2.745,z+v-.55),(1.22,.025,.032),steel)
   B('Screen_bar_z',(v,2.765,z),(.030,.025,1.22),steel)
  for xx in [-.065,1.165]:
   for zz in [z-.60,z+.60]:B('Basket_lift_rod',(xx,3.125,zz),(.025,.76,.025),steel)
   B('Basket_yoke_side',(xx,3.50,z),(.04,.045,1.23),iron)
  B('Basket_cross_yoke',(x,3.50,z),(1.27,.05,.045),iron)
  if lod!='far':
   for j in range(32 if lod=='near' else 16):
    xx=random.uniform(.04,1.05);zz=z+random.uniform(-.52,.52);rr=random.uniform(.035,.065)
    b.cyl('Ragging_gravel',(xx,2.82,zz),rr,.06,stone)
  b.group='Water';B('Calm_jig_water',(x,2.875,z),(1.37,.008,1.37),water)
  b.group='Static'
  # Bearing bridge outside the rim, counterbalanced beam with real pin and clevis link.
  B('Lever_fulcrum_post',(-.62,2.60,z),(.13,1.60,.16),wood)
  b.cyl('Lever_pivot_pin',(-.62,3.42,z),.032,.27,steel,axis='z')
  for zz in [z-.11,z+.11]:B('Lever_bearing',(-.62,3.42,zz),(.14,.15,.04),iron)
  b.group='Lever_'+str(idx+1)
  b.beam('Lever_inner',(-.65,3.43,z),(.55,3.58,z),.10,wood)
  b.beam('Lever_handle_arm',(-.65,3.43,z),(-1.95,2.98,z),.10,wood)
  b.cyl('Lever_handgrip',(-1.95,2.98,z),.035,.32,wood,axis='z')
  for zz in [z-.047,z+.047]:b.beam('Link_clevis',(.55,3.58,zz),(.55,3.50,zz),.025,iron)
  b.cyl('Yoke_link_pin',(.55,3.50,z),.02,.15,steel,axis='z')
  b.group='Static'
  # Heavy draw nozzle falls into the common ore product collector.
  pipe(b,'Hutch_draw',[(x,2.13,z),(x,2.04,z),(1.85,2.01,z),(2.30,1.99,-.60+idx*.30),(2.30,1.84,-.60+idx*.30)],.125)
  ring(b,surf,'Hutch_gate_body',(x,2.15,z),(0,1,0),.13,.195,.11,iron)
  B('Gate_spindle',(-.03,2.17,z),(1.20,.035,.035),steel)
  b.group='DrawGates';B('Gate_slide',(x,2.20,z),(.34,.025,.34),iron);b.group='Static'
  ring(b,surf,'Gate_handwheel',(-.61,2.17,z),(1,0,0),.105,.13,.025,iron)
  for dz in [-.1,.1]:b.beam('Wheel_spoke',(-.61,2.17,z),(-.61,2.17,z+dz),.016,steel)
  # Separate light overflow collectors remain above the heavy line until the draining deck.
  pipe(b,'Light_overflow',[(1.25,3.035,z),(1.64,3.035,z),(1.94,2.65,z),(2.58,2.44,.32+idx*.26),(2.58,1.93,.32+idx*.26)],.10)
 # Water supply manifold below the platform; two open-ended feed pipes enter each hutch through bores.
 b.group='Static'
 pipe(b,'Water_supply',[(-4,.65,0),(-3.48,.65,0),(-3.48,1.15,0),(-.92,1.15,0)],.065)
 for z in [-.91,.91]:
  pipe(b,'Hutch_water_feed',[(-.92,1.15,0),(-.92,1.15,z),(-.42,1.15,z),(-.42,2.40,z),(.25,2.40,z)],.053)
  B('Supply_pipe_support',(-.55,1.35,z),(.08,2.20,.08),wood)
  B('Supply_saddle_arm',(-.48,1.65,z),(.13,.045,.045),iron)
  ring(b,surf,'Water_cock',(-.70,1.15,z),(1,0,0),.053,.085,.12,brass)
  B('Water_valve_extension',(-.70,1.91,z),(.025,1.45,.025),brass)
  B('Water_cock_handle',(-.70,2.65,z),(.23,.025,.03),brass)
  # Bore local tapered west hutch wall rather than allowing pipe through solid sheet.
  candidates=[o for o in col.objects if o.name.startswith('Jig_hutch')]
  for ob in candidates:
   lo,hi=bounds(ob)
   if lo[2]-.02<z<hi[2]+.02 and lo[0]<0:
    cut(ob,b.cyl('Temporary_hutch_bore',(-.09,2.40,z),.056,.55,iron,axis='x'))
 # Feed: manual chain elevator from the unchanged north dock to split timber hopper.
 b.group='Elevator'
 B('Elevator_rear_case',(-1.0,2.44,-2.77),(.58,4.21,.045),wood)
 for x in [-1.30,-.70]:B('Elevator_side',(x,2.44,-2.52),(.06,4.21,.52),wood)
 for y in [.38,4.570]:B('Elevator_cap',(-1,y,-2.52),(.64,.055,.57),iron)
 for x in [-1.23,-.77]:
  b.tube('Chain_rail',[(x,.60,-2.56),(x,4.20,-2.56)],.014,iron)
 for j in range(11 if lod!='far' else 7):
  y=.72+j*(3.56/(10 if lod!='far' else 6))
  trough(b,'Elevator_bucket',(-1.22,y,-2.58),(-.78,y,-2.58),.20,.13,iron)
 # Open front casing exposes stopped buckets for process legibility.
 for x in [-1.3,-.7]:
  B('Elevator_foot',(x,.3,-2.52),(.23,.1,.70),iron)
  b.beam('Elevator_brace',(x,.4,-2.52),(x,2.8,-2.08),.08,wood)
 b.cyl('Elevator_head_axle',(-1,4.41,-2.55),.035,.86,steel,axis='x')
 b.cyl('Elevator_head_drum',(-1,4.41,-2.55),.15,.45,iron,axis='x')
 trough(b,'Feed_dock',(-1,.55,-3),(-1,.52,-2.7),.5,.5,iron)
 b.cyl('Crank_spindle',(-1.4,2.95,-2.55),.025,.35,steel,axis='x')
 b.beam('Elevator_crank',(-1.57,2.95,-2.55),(-1.57,2.72,-2.55),.035,iron)
 b.cyl('Crank_grip',(-1.64,2.72,-2.55),.025,.15,wood,axis='x')
 # Covered chain drive connects the accessible platform crank to the head axle.
 B('Elevator_chain_guard',(-1.36,3.68,-2.55),(.08,1.60,.22),iron)
 for yy in [2.95,4.41]:b.cyl('Elevator_drive_hub',(-1.41,yy,-2.55),.10,.08,iron,axis='x')
 # Twin small hoppers spread the charge without a blind uphill chute.
 b.group='FeedHoppers'
 for z in [-.91,.91]:
  funnel(b,'Wood_feed_hopper',.05,z,3.79,4.28,(.30,.32),(.94,1.22),wood)
  for xx in [-.45,.55]:
   for zz in [z-.62,z+.62]:
    B('Hopper_support',(xx,3.46,zz),(.085,1.68,.085),wood)
  B('Hopper_gate',(.05,3.78,z),(.36,.025,.37),iron)
  # Vertical drop openings from a manually driven screw distributor.
  for side in [-1,1]:B('Feed_drop_side',(.05+side*.14,4.285,z),(.02,.15,.31),iron)
  for zz in [z-.15,z+.15]:B('Feed_drop_end',(.05,4.285,zz),(.28,.15,.02),iron)
 # Low-profile screw trough mechanically carries dry feed horizontally, then drops it.
 trough(b,'Manual_distributor',(.05,4.345,-2.50),(.05,4.345,1.16),.31,.18,iron)
 bottom=next(o for o in col.objects if o.name.startswith('Manual_distributor_floor'))
 for z in [-.91,.91]:cut(bottom,B('Temporary_feed_drop',(.05,4.345,z),(.28,.18,.28),iron))
 b.cyl('Distributor_shaft',(.05,4.44,-.67),.019,3.73,steel,axis='z')
 n=160 if lod=='near' else 96 if lod=='medium' else 48;vs=[]
 for k in range(n+1):
  t=k/n*math.tau*9;z=-2.48+k/n*3.62
  for rr in [.022,.089]:vs.append((.05+rr*math.cos(t),4.44+rr*math.sin(t),z))
 ob=b.mesh('Hand_auger_flight',vs,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)],steel);smooth(ob)
 for z in [-2.54,1.20]:
  ring(b,surf,'Auger_bearing',(.05,4.44,z),(0,0,1),.021,.05,.06,brass)
  B('Auger_bearing_stand',(.05,4.355,z),(.07,.14,.055),iron)
 trough(b,'Elevator_discharge',(-.77,4.48,-2.48),(.05,4.35,-2.48),.27,.11,wood)
 # Hand crank turns a vertical shaft and right-angle gearbox on the deck's north end.
 B('Distributor_gearbox',(.05,4.43,-2.65),(.16,.15,.15),iron)
 b.cyl('Auger_drive_shaft',(.05,3.64,-2.65),.019,1.52,steel)
 B('Lower_drive_gearbox',(.05,2.85,-2.65),(.16,.15,.15),iron)
 b.cyl('Distributor_crank_axle',(-.10,2.85,-2.65),.022,.25,steel,axis='x')
 b.beam('Distributor_crank',(-.23,2.85,-2.65),(-.23,2.65,-2.65),.027,iron)
 b.cyl('Distributor_grip',(-.28,2.65,-2.65),.023,.10,wood,axis='x')
 B('Lower_gearbox_mount',(-.035,2.85,-2.58),(.20,.08,.22),iron)
 B('Upper_gearbox_mount',(-.02,4.34,-2.58),(.22,.06,.26),iron)
 B('Drive_mount_post',(-.12,3.05,-2.60),(.07,2.48,.07),wood)
 B('North_drive_landing',(-.95,1.765,-2.20),(1.82,.07,1.00),wood)
 for x in [-1.75,-.15]:
  B('North_landing_leg',(x,1.0,-2.56),(.12,1.50,.12),wood)
  B('Distributor_trestle',(x,3.05,-2.50),(.10,2.48,.10),wood)
 B('Distributor_crossbeam',(-.88,4.32,-2.50),(1.87,.10,.10),wood)

 # East draining decks and final dry chutes, two mouths on SAME .8m bank row.
 b.group='Products'
 for z in [-.45,.45]:
  for x in [2.21,2.80]:
   B('Product_frame_post',(x,.925,z),(.10,1.35,.10),wood)
   B('Product_frame_foot',(x,.28,z),(.20,.06,.23),iron)
  trough(b,'Draining_box',(2.16,1.62,z),(2.82,1.62,z),.65,.31,wood)
  # Actual spaced drainage bars, no opaque fake perforation plane.
  for j in range(12 if lod=='near' else 8 if lod=='medium' else 5):
   x=2.18+j*(.62/(11 if lod=='near' else 7 if lod=='medium' else 4));B('Drain_screen_bar',(x,1.70,z),(.024,.04,.59),steel)
  trough(b,'Dry_product_chute',(2.82,1.67,z),(4,.55,z),.5,.5,wood)
  # Outlet labels are physically distinct one/two raised brass pips, same bulk transport class.
  for k in range(1 if z<0 else 2):B('Product_lane_label',(3.91,.94,z-.23+k*.09),(.08,.045,.045),brass)
  pipe(b,'Draining_box_return',[(2.49,1.63,z),(2.49,1.43,z),(2.0,1.20,z)],.055)
  floor=next(o for o in reversed(list(col.objects)) if o.name.startswith('Draining_box_floor'))
  cut(floor,b.cyl('Temporary_deck_drain',(2.49,1.62,z),.06,.18,iron))
 pipe(b,'Drain_collector',[(2.0,1.20,-.45),(2.0,1.18,.45),(2.0,.95,1.78),(-2.15,.93,1.78),(-2.15,.91,-1.5),(-2.53,.91,-1.5)],.085)
 # Settling box at NW: known brick finish, three baffles, access lid and closed outlet pipe.
 b.group='Settling'
 for x in [-3.60,-2.38]:B('Settler_brick_side',(x,.78,-1.60),(.14,1.05,1.42),brick)
 for z in [-2.25,-.95]:B('Settler_brick_end',(-2.99,.78,z),(1.22,1.05,.14),brick)
 B('Settler_floor',(-2.99,.32,-1.6),(1.15,.13,1.3),stone)
 for z in [-1.95,-1.60,-1.25]:B('Settler_baffle',(-2.99,.76,z),(1.03,.75,.035),wood)
 B('Settler_lid',(-2.99,1.335,-1.90),(1.36,.075,.60),wood)
 b.group='Water';B('Settler_water',(-2.99,1.06,-1.48),(1.06,.007,.85),water)
 b.group='Static'
 pipe(b,'Wastewater_out',[(-3.53,.97,-1.16),(-3.78,.97,-1.16),(-3.78,.10,-.75),(-3.78,.10,2.86),(-3,.10,2.86),(-3,.65,2.86),(-3,.65,3)],.075)
 for ob in [o for o in col.objects if o.name.startswith('Settler_brick_side')]:
  lo,hi=bounds(ob)
  xx=(lo[0]+hi[0])/2
  cut(ob,b.cyl('Temporary_settler_bore',(xx,.91 if xx>-3 else .97,-1.5 if xx>-3 else -1.16),.087,.28,iron,axis='x'))
 # Buried service section stays below the stair approach; sleeve bores through slab.
 # The low wastewater run follows the outside edge, clear of the stair foot.
 for ob in col.objects:
  if ob.name.startswith('Settler_brick'):shared_planar_uv(ob)
 # Exported physical endpoint collars stay at the exact contract positions.
 ring(b,surf,'Water_in_flange',(-3.975,.65,0),(1,0,0),.055,.10,.05,brass)
 ring(b,surf,'Waste_out_flange',(-3,.65,2.975),(0,0,1),.064,.12,.05,iron)
 # Ground the existing shoes and posts without a continuous pad.
 for ob in list(col.objects):
  if ob.name.startswith(('Frame_iron_shoe','Deck_shoe','Product_frame_foot','Elevator_foot','North_landing_leg','Distributor_trestle','Supply_pipe_support','Drive_mount_post','Settler_brick','Settler_floor')):
   lo,hi=bounds(ob)
   if 0.01<lo[1]<.40:B('Local_stone_footing',((lo[0]+hi[0])/2,lo[1]/2,(lo[2]+hi[2])/2),(hi[0]-lo[0]+.05,lo[1],hi[2]-lo[2]+.05),stone)
 B('First_ground_step',(-3.65,.13,2.30),(.30,.26,.84),wood)
 return b

def check(b):
 obs=list(b.col.objects);errors=[];checks=0
 for o in obs:
  checks+=1;lo,hi=bounds(o)
  if lo[0]<-4.03 or hi[0]>4.03 or lo[2]<-3.03 or hi[2]>3.03 or lo[1]<-.002 or hi[1]>4.601:errors.append(o.name+' outside envelope')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering'),o.name
 # Product lines must clear structural timber; designed vessel junctions are excluded.
 # Rest-pose clearance between basket parts, lever beams and rigid walls/hopper.
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 target=[o for o in obs if o.name.startswith(('Basket_','Lever_inner','Lever_handle_arm','Hopper_feed_branch'))];barriers=[o for o in obs if o.name.startswith(('Jig_west_wall','Jig_east_wall','Jig_end_wall','Wood_feed_hopper','Tub_rim_'))]
 cache={o.name:tree(o) for o in target+barriers}
 for o in target:
  for q in barriers:
   checks+=1
   if cache[o.name].overlap(cache[q.name]):errors.append(o.name+' intersects '+q.name)
 pipes=[o for o in obs if o.name.startswith(('Hutch_draw','Light_overflow'))]
 timber=[o for o in obs if o.name.startswith(('Frame_post','Frame_diagonal','Longitudinal_support','Frame_head_beam','Product_frame_post'))]
 for o in pipes:
  for q in timber:
   checks+=1
   if tree(o).overlap(tree(q)):errors.append(o.name+' intersects '+q.name)
 assert not errors,errors
 return {'checks':checks,'failures':errors,'scope':'All LOD envelope, UV, Weathering; selected basket/lever/hopper wall clearances. Not a global collision or motion proof.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'separator_g1.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Separator_G1_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'separator_g1.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(x,position=asset_contract.position(x,spec['footprint'])) for x in ends])]: (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('SEPARATOR_G1_BUILD_COMPLETE',json.dumps(metrics))
