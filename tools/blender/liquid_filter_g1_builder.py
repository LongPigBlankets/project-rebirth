"""TL2 raised sand filter with gravity-fed polishing bags; Godot metre coordinates."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut,trough
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path,textured_material
from mechanical_shapes import cylinder
from masonry_uv import shared_planar_uv
from contract_checks import transform
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/liquid-filter-g1';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
brick=mat('Shared_Brick');iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');brass=mat('Accent_Brass');stone=mat('Local_AbrasiveStone');concrete=mat('Local_FineConcrete');wood=bpy.data.materials['Workshop_Timber']
cloth=textured_material('Filter_Cloth',bpy.data.images.load(str(root/'assets/materials/pipes/ClothWeave.png'),check_existing=True),.98)
for node in cloth.node_tree.nodes:
 if node.type=='TEX_IMAGE':node.image.pack()
sand=stone.copy();sand.name='Filter_Sand';sand['role']='Sand over graded gravel; inherited granular mineral finish'
# Existing stone maps with a warm mineral tint, no new texture generation.
bs=sand.node_tree.nodes.get('Principled BSDF');links=list(bs.inputs['Base Color'].links)
if links:
 sock=links[0].from_socket;sand.node_tree.links.remove(links[0]);mix=sand.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.92,.74,.48,1);sand.node_tree.links.new(sock,mix.inputs[1]);sand.node_tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
# Tint is also encoded in vertex colours below for glTF's simple material subset.
water=bpy.data.materials.new('Filter_Water');water.use_nodes=True;bs=water.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.12,.23,.21,1);bs.inputs['Roughness'].default_value=.36;bs.inputs['Specular IOR Level'].default_value=.18;bs.inputs['Alpha'].default_value=.48;water.surface_render_method='DITHERED'
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r=.065,m=None):return hollow_path(b,n,rounded_path(pts,max(.11,r*1.6),7 if b.lod=='near' else 4),r,max(.006,r-.012),m or iron)
def flange(b,n,p,d,r=.065):return ring(b,surf,n,p,d,r-.012,r+.05,.045,iron,24 if b.lod=='near' else 12)
def box_open(b,n,p,s,m,thick=.055):
 x,y,z=p;w,h,d=s;parts=[b.box(n+'_bottom',(x,y-h/2,z),(w,.06,d),m)]
 for sg in [-1,1]:
  parts += [b.box(n+'_end',(x+sg*(w-thick)/2,y,z),(thick,h,d),m),b.box(n+'_side',(x,y,z+sg*(d-thick)/2),(w-2*thick,h,thick),m)]
 return parts

def build(lod):
 random.seed(941);col=bpy.data.collections.new('liquid_filter_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Foundation'
 for x in [-1.7,0,1.7]:
  for z in [-2.1,.20]:B('Tank_pier',(x,.48,z),(.52,.96,.52),brick);B('Pier_stone_shoe',(x,.07,z),(.65,.14,.65),stone)
 for z in [-2.08,-.95,.20]:B('Tank_underfloor_bearer',(0,.98,z),(4.14,.15,.22),iron)
 b.group='TankBack';floor=B('Tank_floor',(0,1.10,-.95),(4.10,.16,3.0),brick);walls=[]
 for x in [-1.90,1.90]:walls.append(B('Tank_end_wall',(x,1.99,-.95),(.30,1.78,3.00),brick))
 walls.append(B('Tank_back_wall',(0,1.99,-2.30),(3.50,1.78,.30),brick))
 b.group='TankFront';front=B('Tank_front_wall',(0,1.99,.40),(3.50,1.78,.30),brick);walls.append(front)
 for z in [-2.30,.40]:
  b.group='TankFront' if z>0 else 'TankBack';B('Coping_iron',(0,2.89,z),(4.14,.055,.33),iron)
 for x in [-1.90,1.90]:
  b.group='TankBack';B('Coping_iron',(x,2.89,-.95),(.33,.055,2.68),iron)
 for y in [1.28,2.58]:
  for z in [-2.465,.565]:
   b.group='TankFront' if z>0 else 'TankBack';B('Tank_tie',(0,y,z),(4.16,.055,.035),iron)
   for x in [-1.96,-.70,.70,1.96]:B('Strap_anchor',(x,y,z),(.11,.13,.05),iron);b.cyl('Strap_nut',(x,y,z+(.035 if z>0 else -.035)),.025,.04,steel,'z')
  b.group='TankBack'
  for x in [-2.07,2.07]:B('End_tie',(x,y,-.95),(.035,.055,3.04),iron)
 # Four brick load paths continue through sealed bed exclusions, not unsupported posts.
 piers=[(-1.86,-2.16),(-.60,-2.16),(-1.86,-1.26),(-.60,-1.26)]
 b.group='HeadSupport'
 for x,z in piers:
  B('Head_box_pier',(x,1.78,z),(.28,3.56,.28),brick)
  B('Head_box_bearing',(x,3.55,z),(.35,.06,.35),iron)
 b.group='Media';media=[]
 media.append(B('Gravel_band',(0,1.52,-.95),(3.49,.30,2.39),stone));media.append(B('Sand_band',(0,1.935,-.95),(3.49,.55,2.39),sand))
 for ob in media:
  for x,z in piers:cut(ob,B('Temporary_pier_exclusion',(x,1.90,z),(.30,2.0,.30),iron))
 # Open slotted support grid over the underdrain cavity.
 b.group='Underdrain'
 for i in range(17 if lod=='near' else 10):
  x=-1.68+i*3.36/((17 if lod=='near' else 10)-1);ob=B('Slotted_floor_bar',(x,1.34,-.95),(.105,.055,2.37),iron)
  for px,pz in piers:cut(ob,B('Temporary_pier_slot',(px,1.34,pz),(.30,.2,.30),iron))
 for z in [-1.65,-.95,-.30]:
  pipe(b,'Underdrain_lateral',[(-1.65,1.24,z),(1.55,1.24,z)],.045)
  if lod=='near':
   for ix in range(18):B('Drain_slot_mark',(-1.55+ix*.17,1.283,z),(.036,.007,.028),steel)
 pipe(b,'Underdrain_header',[(1.55,1.24,-2.0),(1.55,1.24,-.30),(2.34,1.24,-.30),(2.34,2.15,-.30),(2.34,2.15,1.1),(1.70,2.15,1.1)],.068)
 cut(walls[1],b.cyl('Temporary_outlet_bore',(1.90,1.24,-.30),.085,.50,iron,'x'))
 for y in [1.35,2.05]:b.beam('Header_support',(2.05,y,-.30),(2.34,y,-.30),.04,iron)
 # Visible headwater, grouped separately for dry media/cutaway inspection.
 b.group='Water';w=B('Supernatant',(0,2.60,-.95),(3.48,.008,2.38),water)
 for x,z in piers:cut(w,B('Temporary_water_pier',(x,2.60,z),(.31,.20,.31),iron))
 # Elevated boarded head box with steel liner and true penetrations.
 b.group='HeadBox';hb=box_open(b,'Head_box',(-1.23,3.82,-1.71),(1.62,.52,1.28),wood,.065)
 for x in [-1.95,-.50]:B('Headbox_iron_strap',(x,3.82,-1.71),(.055,.57,1.33),iron)
 for z in [-2.28,-1.14]:B('Headbox_long_band',(-1.23,3.66,z),(1.63,.05,.032),iron)
 for i in range(10):
  x=-1.92+i*.153
  for z in [-2.36,-1.065]:B('Board_joint',(x,3.82,z),(.009,.47,.008),iron)
 # Open exit in east wall, joined to descending, supported timber channel.
 for ob in hb:cut(ob,B('Temporary_launder_opening',(-.42,3.94,-1.70),(.20,.43,.35),iron))
 trough(b,'Feed_launder',(-.50,3.72,-1.70),(.90,3.36,-1.70),.32,.20,wood)
 for x,y in [(-.35,3.68),(.75,3.39)]:b.beam('Launder_brace',(x,2.9,-2.3),(x,y,-1.70),.065,iron)
 B('Splash_plate',(.98,3.31,-1.70),(.45,.045,.55),iron)
 # Pump, inlet sump and dedicated overflow return.
 b.group='Pump';sump=box_open(b,'Pump_sump',(-2.55,.47,-.50),(.65,.65,.66),wood)
 b.cyl('Lift_pump',(-2.55,.91,-.8),.135,1.18,iron)
 for y in [.42,1.46]:flange(b,'Pump_gland',(-2.55,y,-.8),(0,1,0),.135)
 b.cyl('Pump_rod',(-2.55,1.53,-.8),.026,.22,brass)
 pipe(b,'Inlet_pipe',[(-3,.65,0),(-2.55,.65,0),(-2.55,.65,-.30)],.075)
 for ob in sump:cut(ob,b.cyl('Temporary_sump_inlet',(-2.55,.65,-.18),.09,.24,iron,'z'))
 pipe(b,'Suction_pipe',[(-2.55,.23,-.48),(-2.55,.23,-.8),(-2.55,.43,-.8)],.065)
 pipe(b,'Feed_riser',[(-2.55,1.08,-.8),(-2.94,1.08,-.8),(-2.94,1.08,-2.62),(-2.94,4.03,-2.62),(-1.4,4.03,-2.62),(-1.4,4.03,-2.12)],.051)
 for ob in hb:cut(ob,b.cyl('Temporary_feed_entry',(-1.4,4.03,-2.32),.068,.25,iron,'z'))
 pipe(b,'Overflow_return',[(-.95,3.96,-1.95),(-.95,3.96,-2.64),(-.95,.43,-2.64),(-2.45,.43,-2.64),(-2.45,.43,-.50)],.048)
 for ob in hb:cut(ob,b.cyl('Temporary_overflow_bore',(-.95,3.96,-2.32),.06,.25,iron,'z'))
 for ob in sump:
  cut(ob,b.cyl('Temporary_return_entry',(-2.45,.43,-.80),.063,.24,iron,'z'))
  cut(ob,b.cyl('Temporary_suction_exit',(-2.55,.23,-.80),.082,.24,iron,'z'))
 for y in [1.3,2.4,3.3]:b.beam('Riser_clip',(-2.05,y,-2.3),(-2.94,y,-2.62),.03,iron)
 b.group='PumpLever';b.beam('Rocking_handle',(-2.55,1.72,-1.36),(-2.55,1.42,-.18),.06,wood);b.cyl('Pump_lever_pivot',(-2.55,1.58,-.8),.064,.25,brass,'x')
 b.group='Pump';b.beam('Pump_fulcrum',(-2.70,.4,-.8),(-2.70,1.58,-.8),.065,iron)
 flange(b,'Inlet_flange',(-2.97,.65,0),(1,0,0),.075)
 # Twelve hanging bags; sewn bottoms, gathered shoulders, clamped open throats.
 b.group='BagRack'
 for x in [-.12,2.04]:
  for z in [1.02,1.96]:
   B('Rack_foot',(x,.07,z),(.24,.14,.24),stone);B('Rack_upright',(x,1.14,z),(.055,2.14,.055),iron)
 for z in [1.12,1.80]:B('Bag_header_bearer',(.96,2.16,z),(2.25,.065,.065),iron)
 for x in [-.12,2.04]:b.beam('Rack_cross_brace',(x,.40,1.02),(x,1.96,1.96),.032,iron)
 for z in [1.12,1.80]:pipe(b,'Bag_distribution',[(-.05,2.22,z),(2.05,2.22,z)],.043,brass)
 pipe(b,'Bag_header_cross',[(1.70,2.15,1.10),(1.70,2.22,1.10),(2.05,2.22,1.10),(2.05,2.22,1.80)],.043,brass)
 for z in [1.12,1.80]:
  for x in [-.05,2.05]:b.cyl('Header_end_plug',(x,2.22,z),.052,.04,brass,'x')
 b.group='Bags'
 for z in [1.12,1.80]:
  for ix in range(6):
   x=.10+ix*.34;N=24 if lod=='near' else 14 if lod=='medium' else 10;verts=[];faces=[]
   profile=[(1.00,.035),(1.06,.10),(1.20,.127),(1.65,.13),(1.91,.123),(2.06,.084),(2.13,.084)]
   for y,r in profile:
    for i in range(N):
     t=math.tau*i/N;rr=r*(1+.065*math.sin(t*7+ix));verts.append((x+rr*math.cos(t),y,z+rr*math.sin(t)))
   for j in range(len(profile)-1):
    for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
   faces.append(tuple(range(N-1,-1,-1)));ob=b.mesh('Hanging_filter_bag',verts,faces,cloth)
   for f in ob.data.polygons:f.use_smooth=True
   # Texture scale wraps around circumference; warm tint differentiates wet cloth.
   for f in ob.data.polygons:
    for li in f.loop_indices:
     idx=ob.data.loops[li].vertex_index;j,i=divmod(idx,N);ob.data.uv_layers.active.data[li].uv=(i/N*2,profile[j][0]*3)
     ob.data.color_attributes['Weathering'].data[li].color=(.82,.75,.60,1)
   ring(b,surf,'Bag_throat_clamp',(x,2.105,z),(0,1,0),.077,.103,.045,brass,N)
   b.beam('Cloth_bottom_seam',(x-.032,1.015,z),(x+.032,1.015,z),.009,cloth)
   pipe(b,'Bag_feed_nozzle',[(x,2.22,z),(x,2.06,z)],.026,brass)
   if lod=='near':B('Clamp_screw',(x+.105,2.105,z),(.03,.035,.065),iron)
 b.group='Collector';collector=box_open(b,'Lined_trough',(.96,.74,1.49),(2.30,.30,1.15),wood)
 B('Trough_metal_liner',(.96,.62,1.49),(2.14,.02,.99),iron)
 for x in [.10,1.85]:
  for z in [1.07,1.9]:B('Trough_leg',(x,.32,z),(.09,.64,.09),wood)
 pipe(b,'Filtrate_outlet',[(1.85,.72,1.49),(2.48,.72,1.49),(2.48,.65,1.49),(2.48,.65,0),(3,.65,0)],.065)
 for ob in collector:cut(ob,b.cyl('Temporary_collector_outlet',(2.10,.72,1.49),.081,.35,iron,'x'))
 flange(b,'Filtrate_flange',(2.97,.65,0),(1,0,0),.065)
 b.group='Water';B('Head_box_water',(-1.23,3.79,-1.71),(1.47,.008,1.13),water)
 B('Sump_water',(-2.55,.58,-.50),(.51,.008,.52),water)
 B('Collector_water',(.96,.84,1.49),(2.16,.006,1.00),water)
 # Skim receiver at front, loaded by hand during drained maintenance.
 b.group='Waste';box_open(b,'Skim_receiver',(-.70,1.17,.95),(.90,.40,.62),wood)
 trough(b,'Waste_chute',(-.70,1.0,1.12),(0,.80,2.68),.47,.22,wood)
 trough(b,'Waste_terminal',(0,.80,2.64),(0,.80,2.99),.47,.22,wood)
 for z in [1.40,2.60]:
  x=-.70+(z-1.12)/1.86*.70;y=1-(z-1.12)/1.86*.22
  for dx in [-.20,.20]:B('Chute_support',(x+dx,y/2,z),(.065,y,.065),iron)
 # Walkway on west; steps reach it from the south without crossing a process port.
 b.group='Access';deck=B('Service_platform',(-2.49,2.66,-.99),(.77,.10,2.92),wood)
 for x in [-2.78,-2.20]:
  for z in [-2.35,.38]:B('Walk_post',(x,1.29,z),(.11,2.58,.11),wood)
 for z in [-2.3,-.7,.35]:b.beam('Deck_knee',(-2.10,2.05,z),(-2.80,2.58,z),.06,iron)
 # Local explicit rails keep staircase entry at the front open.
 for path in [[(-2.84,.42),(-2.84,-2.40),(-2.16,-2.40)]]:
  for x,z in path:B('Access_rail_post',(x,3.18,z),(.045,.98,.045),iron)
  for (x,z),(xx,zz) in zip(path,path[1:]):
   for y in [3.19,3.67]:b.beam('Access_rail',(x,y,z),(xx,y,zz),.035,iron)
  b.beam('Walk_toeboard',(-2.84,2.76,.42),(-2.84,2.76,-2.40),.028,iron,depth=.12)
  b.beam('Walk_toeboard',(-2.84,2.76,-2.40),(-2.16,2.76,-2.40),.028,iron,depth=.12)
  for z in [-1.46,-.52]:B('Access_rail_post',(-2.84,3.18,z),(.045,.98,.045),iron)
 for i in range(13):
  t=(i+1)/13;z=2.83-t*2.36;y=t*2.64;B('Stair_tread',(-2.49,y,z),(.68,.065,.205),wood)
 for x in [-2.80,-2.18]:
  b.beam('Stair_stringer',(x,.10,2.87),(x,2.61,.44),.065,iron,depth=.13)
  b.beam('Stair_handrail',(x,.98,2.87),(x,3.59,.44),.04,iron)
  b.beam('Stair_midrail',(x,.55,2.87),(x,3.16,.44),.031,iron)
  for y,z in [(.12,2.85),(1.32,1.64),(2.66,.45)]:b.beam('Stair_rail_post',(x,y,z),(x,y+.94,z),.04,iron)
 # Parked transverse rake on runners; no running scrape-through-water claim.
 b.group='SkimmingRake';B('Rake_crosshead',(0,3.03,.03),(3.43,.08,.11),wood)
 for i in range(15):B('Rake_tooth',(-1.55+i*3.1/14,2.96,.03),(.023,.14,.04),iron)
 b.group='RakeRails'
 for x in [-1.87,1.87]:B('Rake_track',(x,2.96,-.85),(.048,.048,2.65),iron);b.beam('Rake_carriage',(x,2.97,.03),(x*.89,3.03,.03),.065,iron)
 # Manual control at platform height, not an unreachable ground crank.
 ring(b,surf,'Rake_handwheel',(-2.14,3.23,.02),(1,0,0),.16,.185,.035,iron,24)
 for t in [0,math.pi/2]:b.beam('Handwheel_spoke',(-2.14,3.23-.17*math.cos(t),.02-.17*math.sin(t)),(-2.14,3.23+.17*math.cos(t),.02+.17*math.sin(t)),.021,brass)
 b.beam('Rake_crank_support',(-1.89,2.88,.02),(-1.89,3.23,.02),.07,iron);b.tube('Crank_axle',[(-2.16,3.23,.02),(-1.85,3.23,.02)],.028,steel)
 # Gauge, isolation valve and maintenance shovel.
 b.group='Controls';B('Gauge_board',(-1.38,2.17,.60),(.29,.85,.05),wood)
 B('Gauge_brass_scale',(-1.38,2.17,.635),(.10,.70,.01),brass)
 for i in range(11):B('Gauge_tick',(-1.36,1.86+i*.058,.645),(.07 if i%5==0 else .04,.009,.006),iron)
 B('Gauge_pointer',(-1.41,2.32,.657),(.14,.025,.01),iron)
 pipe(b,'Outlet_stopcock',[(2.34,1.55,-.30),(2.34,1.55,-.10)],.025,brass)
 b.beam('Stopcock_handle',(2.20,1.55,-.10),(2.48,1.55,-.10),.027,brass)
 b.beam('Shovel_handle',(-1.40,.55,1.10),(-1.40,1.76,1.10),.032,wood);B('Shovel_blade',(-1.40,.42,1.10),(.24,.30,.045),iron)
 for ob in col.objects:
  if brick in list(ob.data.materials):shared_planar_uv(ob)
  if sand in list(ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(.92,.74,.48,1)
 return b

def check(b):
 count=0;errors=[]
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.002 or hi[i]>[3,4.2,3][i]+.002 for i in range(3)):errors.append(ob.name+' exceeds envelope '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks UV/weathering')
  if brick in list(ob.data.materials) and abs(ob.get('masonry_uv_per_m',0)-.24)>1e-6:errors.append('Brick scale '+ob.name)
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 # Targeted pipe-vs-masonry and stair checks; bores are real mesh openings.
 pipes=[o for o in b.col.objects if o.name.startswith(('Underdrain_header','Underdrain_lateral','Feed_riser','Overflow_return','Filtrate_outlet','Inlet_pipe'))]
 blocks=[o for o in b.col.objects if o.name.startswith(('Tank_end_wall','Tank_back_wall','Tank_front_wall','Stair_tread','Service_platform','Walk_post','Head_box_pier'))]
 for pp in pipes:
  for ob in blocks:
   count+=1
   if tree(pp).overlap(tree(ob)):errors.append(pp.name+' intersects '+ob.name)
 bags=[o for o in b.col.objects if o.name.startswith('Hanging_filter_bag')]
 for i,ob in enumerate(bags):
  lo,hi=bounds(ob);count+=1
  assert lo[1]>.90 and hi[1]<=2.15,'Bags must hang above collector and below feed'
  for other in bags[i+1:]:
   count+=1
   if tree(ob).overlap(tree(other)):errors.append('Bag collision')
 h=spec['design']['hydraulics'];assert h['supernatant']>h['bag_feed']>h['bag_bottom']>h['collector_level']>h['outlet'];count+=1
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD bounds/UVs/brick density; targeted pipe vs wall/pier/stair mesh overlaps; bag separation and gravity-height ordering. Static appearance only; not exhaustive collision or hydraulic simulation.'}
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
   if group in ['PumpLever','SkimmingRake']:par.matrix_world=transform([-2.55,1.58,-.8] if group=='PumpLever' else [0,3.03,.03],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'liquid_filter_g1.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('liquid_filter_g1_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'liquid_filter_g1.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('LIQUID_FILTER_G1_COMPLETE',json.dumps(metrics))
