"""TL3 manual-closing plate-and-frame filter press, static review asset."""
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
from pipe_shapes import rounded_path
from mechanical_shapes import cylinder
from vessel_heads import spherical_head
from contract_checks import transform
from access_guards import guard,validate as validate_guards
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/liquid-filter-g2';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');satin=mat('Local_SatinSteel');sheet=mat('Local_SheetGrey');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');concrete=mat('Local_FineConcrete');cloth=bpy.data.materials['Filter_Cloth'];stone=mat('Local_AbrasiveStone')
cable=bpy.data.materials.new('Filter_BlackCable');cable.use_nodes=True;bs=cable.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.012,.016,.014,1);bs.inputs['Roughness'].default_value=.78
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r=.06,m=None):return hollow_path(b,n,rounded_path(pts,max(.10,r*1.8),8 if b.lod=='near' else 4),r,max(.005,r-.012),m or iron)
def flange(b,n,p,d,r=.06):return ring(b,surf,n,p,d,r-.012,r+.055,.045,satin,32 if b.lod=='near' else 16)
def head(b,n,x,y,z,w,h,t,m):
 # Cast rectangular plate with clipped corners, bevelled perimeter and a feed-eye bore.
 c=.105;poly=[(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]
 vs=[(x+xx,y+yy,z+zz) for xx in [-t/2,t/2] for zz,yy in poly];fs=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)];o=b.mesh(n,vs,fs,m)
 cut(o,b.cyl('Temporary_feed_eye',(x,y,z),.081,t+.10,iron,'x'));return o

def build(lod):
 random.seed(10052);col=bpy.data.collections.new('liquid_filter_g2_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Foundation';B('Concrete_plinth',(0,.15,0),(5.6,.30,5.6),concrete)
 for z in [-.87,.57]:B('Press_base_rail',(.30,.38,z),(4.18,.16,.25),satin)
 b.group='Frame'
 for x in [-1.55,2.12]:
  for z in [-.78,.48]:
   B('Press_standard',(x,1.23,z),(.19,1.66,.20),satin);B('Press_foot',(x,.43,z),(.40,.12,.45),iron)
   for xx in [x-.14,x+.14]:b.cyl('Foot_anchor',(xx,.51,z),.026,.08,steel)
   b.beam('Press_knee',(x,.73,z),(x+(.40 if x<0 else -.40),1.76,z),.095,iron)
 for z in [-.83,.53]:
  B('Press_side_bar',(.28,2.12,z),(3.90,.15,.14),satin)
  B('Bar_wear_strip',(.28,2.205,z),(3.90,.025,.115),steel)
 fixed=head(b,'Press_fixed_head',-1.46,2.05,-.15,1.52,1.48,.22,iron)
 tail=head(b,'Press_tail_standard',2.12,2.05,-.15,1.52,1.48,.20,iron)
 for x in [-1.46,2.12]:
  B('Cast_upper_paint',(x,2.465,-.15),(.23,.55,1.13),paint)
  for z in [-.64,.34]:B('Head_stiffener',(x+(-.15 if x<0 else .15),2.05,z),(.11,1.18,.10),satin)
  for z in [-.76,.46]:b.cyl('Bar_end_nut',(x+(-.17 if x<0 else .17),2.12,z),.093,.07,steel,'x')
 # 24 closely packed alternating plates/frames, with cloth and matching central feed channel.
 b.group='PlatePack';start=-1.35;pitch=.073
 for i in range(24):
  x=start+(i+.5)*pitch
  if i%2==0:
   o=head(b,'Filter_plate',x,2.05,-.15,1.12,1.12,.060,satin)
   for sg in [-1,1]:
    panel=head(b,'Filter_cloth',x+sg*.033,2.05,-.15,1.12,1.12,.006,cloth)
    for c in panel.data.color_attributes['Weathering'].data:c.color=(.76,.70,.57,1)
   # Twelve gravity drains connect actual plate bores to cocks above the launder.
   pipe(b,'Drain_cock',[(x,1.62,.36),(x,1.62,.78),(x,1.50,.78)],.021,brass)
   b.beam('Drain_cock_handle',(x-.035,1.67,.62),(x+.035,1.67,.62),.015,brass)
   cut(o,b.cyl('Temporary_filtrate_bore',(x,1.62,.39),.028,.12,iron,'z'))
  else:
   o=head(b,'Filter_frame',x,2.05,-.15,1.12,1.12,.073,iron)
   cut(o,B('Temporary_cake_chamber',(x,2.05,-.15),(.08,.88,.88),iron))
   # The centre feed eye is bridged into the hollow frame via an internal boss.
   ring(b,surf,'Frame_feed_boss',(x,2.05,-.15),(1,0,0),.081,.13,.073,iron,24)
   B('Frame_feed_bridge',(x,2.34,-.15),(.073,.39,.045),iron)
  for z in [-.80,.50]:B('Plate_support_lug',(x,2.26,z),(.055,.075,.23),satin)
  B('Plate_lifting_lug',(x,2.655,-.15),(.044,.09,.10),steel)
  if lod=='near':
   for z in [-.67,.37]:B('Cast_edge_rib',(x,2.05,z),(.052,.85,.027),steel)
 b.group='Follower';fx=start+24*pitch+.09;follower=head(b,'Press_follower',fx,2.05,-.15,1.32,1.32,.18,satin)
 # Solid follower thrust pad caps central eye at pack end.
 b.cyl('Follower_thrust_pad',(fx+.10,2.05,-.15),.19,.10,steel,'x')
 for z in [-.80,.50]:B('Follower_lug',(fx,2.26,z),(.18,.075,.23),satin)
 b.group='ClosingScrew';b.cyl('Closing_screw',((fx+.18+2.55)/2,2.05,-.15),.064,2.55-fx-.18,steel,'x')
 if lod!='far':
  pts=[]
  for i in range(520 if lod=='near' else 260):
   t=i/(519 if lod=='near' else 259);angle=t*math.tau*29;pts.append((fx+.20+t*(2.51-fx-.20),2.05+.072*math.cos(angle),-.15+.072*math.sin(angle)))
  b.tube('Square_thread_crest',pts,.012,steel,minimum_segments=5)
 ring(b,surf,'Closing_handwheel',(2.55,2.05,-.15),(1,0,0),.32,.36,.055,iron,48 if lod=='near' else 24)
 for t in [0,math.pi/2]:b.beam('Wheel_spoke',(2.55,2.05-.34*math.cos(t),-.15-.34*math.sin(t)),(2.55,2.05+.34*math.cos(t),-.15+.34*math.sin(t)),.040,satin)
 b.cyl('Wheel_hub',(2.55,2.05,-.15),.12,.15,steel,'x');b.cyl('Crank_grip',(2.67,2.35,-.15),.035,.20,iron,'x')
 b.group='Frame';b.cyl('Threaded_tail_nut',(2.22,2.05,-.15),.13,.20,brass,'x')
 # Cake tray beneath pack; open central south route with manually assisted discharge.
 b.group='CakeTable';trough(b,'Cake_catch',(-1.36,1.19,-.15),(.52,1.19,-.15),1.14,.12,sheet)
 # Side wall split at central chute entrance, so waste does not hit a closed rim.
 for o in list(col.objects):
  if o.name.startswith('Cake_catch_side'):cut(o,B('Temporary_scraper_gate',(0,1.25,.43),(.58,.40,.14),iron))
 b.group='Waste';trough(b,'Cake_chute',(0,1.18,.40),(0,.80,2.99),.55,.14,sheet)
 for z in [1.1,2.4]:
  y=1.18-(z-.4)/2.59*.38
  for x in [-.22,.22]:B('Chute_support',(x,(y+.3)/2,z),(.07,y-.3,.07),iron)
 for x in [-1.27,.40]:
  for z in [-.65,.35]:B('Tray_support',(x,.78,z),(.07,.96,.07),iron)
 B('Manual_scraper_blade',(.35,1.26,-.35),(.12,.12,.35),iron);b.beam('Manual_scraper_handle',(.35,1.29,-.35),(.35,1.68,-1.05),.028,iron)
 # Clean liquid route remains above the waste-chute crossing.
 b.group='Filtrate';trough(b,'Filtrate_launder',(-1.37,1.41,.79),(.57,1.36,.79),.21,.13,sheet)
 B('Launder_west_end',(-1.38,1.48,.79),(.025,.16,.23),sheet);B('Launder_east_end',(.59,1.43,.79),(.025,.16,.23),sheet)
 outlet=pipe(b,'Filtrate_outlet',[(.49,1.38,.79),(.49,1.38,1.12),(2.50,1.38,1.12),(2.50,.65,1.12),(2.50,.65,0),(3,.65,0)],.057)
 for o in list(col.objects):
  if o.name.startswith('Filtrate_launder_side'):cut(o,b.cyl('Temporary_launder_exit',(.49,1.39,.895),.07,.16,iron,'z'))
 for x in [-1.20,.40]:b.beam('Launder_bracket',(x,1.35,.52),(x,1.35,.80),.04,iron)
 flange(b,'Filtrate_port',(2.97,.65,0),(1,0,0),.057)
 # Twin ram pump on its own south-west bed, an electric motor and fully guarded belt.
 b.group='Pump';B('Pump_bed',(-2.0,.44,1.4),(1.25,.28,1.30),satin)
 for z in [1.1,1.62]:
  b.cyl('Ram_cylinder',(-1.90,.88,z),.115,.56,iron,'x');b.cyl('Ram_gland',(-2.19,.88,z),.14,.08,brass,'x');b.cyl('Piston_rod',(-2.34,.88,z),.034,.27,steel,'x')
  B('Ram_foot',(-1.90,.63,z),(.40,.16,.27),iron)
 b.cyl('Crankcase',(-2.5,.88,1.36),.21,.75,iron,'z')
 b.cyl('Motor',(-1.90,.87,2.30),.23,.56,satin,'z')
 b.group='Foundation';B('Motor_plinth',(-1.90,.40,2.30),(.72,.20,.65),concrete);b.group='Pump'
 for i in range(8 if lod=='near' else 5):ring(b,surf,'Motor_cooling_fin',(-1.90,.87,2.08+i*.06),(0,0,1),.225,.26,.022,iron,32)
 B('Motor_foot',(-1.90,.56,2.30),(.64,.12,.52),iron)
 guard_shell=B('Belt_guard',(-2.20,.91,2.68),(.98,.65,.14),paint)
 cut(guard_shell,B('Temporary_belt_cavity',(-2.20,.91,2.68),(.90,.56,.10),iron))
 b.cyl('Crank_drive_shaft',(-2.50,.88,2.13),.038,1.04,steel,'z')
 for x in [-2.50,-1.90]:
  cut(guard_shell,b.cyl('Temporary_guard_shaft',(x,.88,2.62),.06,.16,iron,'z'))
  b.cyl('Belt_pulley',(x,.88,2.675),.19,.045,iron,'z')
 for y in [.69,1.07]:b.beam('Guarded_belt',(-2.50,y,2.675),(-1.90,y,2.675),.022,cable)
 for x in [-2.50,-2.36,-2.22,-2.08,-1.94]:B('Guard_vent',(x,.98,2.758),(.018,.16,.009),iron)
 for x in [-2.56,-1.86]:B('Guard_mount',(x,.47,2.66),(.045,.34,.08),iron)
 pipe(b,'Feed_suction',[(-3,.65,0),(-2.55,.65,0),(-2.55,.65,.80),(-1.54,.65,.80),(-1.54,.65,1.62)],.075)
 for z in [1.10,1.62]:pipe(b,'Pump_inlet_branch',[(-1.54,.65,z),(-1.54,.88,z),(-1.62,.88,z)],.045)
 pipe(b,'Pump_discharge',[(-1.90,1.03,1.10),(-1.90,1.20,1.10),(-1.90,1.20,1.62),(-1.90,1.03,1.62)],.052)
 pipe(b,'Pressure_feed',[(-1.90,1.20,1.1),(-2.16,1.20,1.1),(-2.16,1.20,.30),(-2.16,2.05,.30),(-2.16,2.05,-.15),(-1.55,2.05,-.15)],.072)
 flange(b,'Slurry_port',(-2.97,.65,0),(1,0,0),.075);flange(b,'Head_feed_union',(-1.73,2.05,-.15),(1,0,0),.072)
 # Mast-supported side-branch pulsation bottle with curved metal heads.
 b.group='Accumulator';cx=-2.25;cz=-1.88
 for x in [-2.62,-1.88]:
  for z in [-2.23,-1.53]:
   B('Bottle_mast',(x,2.35,z),(.085,4.10,.085),satin);B('Mast_foot',(x,.35,z),(.24,.10,.24),iron)
 for y in [1.5,3.7,4.45]:
  for z in [-2.23,-1.53]:B('Mast_crossbar',(cx,y,z),(.82,.065,.065),iron)
 for z in [-2.23,-1.53]:b.beam('Mast_diagonal',(-2.62,.4,z),(-1.88,3.67,z),.055,iron)
 b.cyl('Pulsation_bottle',(cx,4.45,cz),.25,1.0,paint)
 ob=spherical_head(b,'Bottle_domed_cap',4.95,.25,.19,.018,.035,paint)
 for v in ob.data.vertices:v.co.x+=cx;v.co.y-=cz
 ob=spherical_head(b,'Bottle_lower_head',0,.25,.19,.018,.04,satin)
 for v in ob.data.vertices:v.co.x+=cx;v.co.y-=cz;v.co.z=3.95-v.co.z
 for y in [4.08,4.83]:ring(b,surf,'Bottle_band',(cx,y,cz),(0,1,0),.253,.28,.06,satin,40)
 pipe(b,'Pulsation_branch',[(-2.16,2.05,-.15),(-2.25,2.05,-.15),(-2.25,2.05,-1.88),(-2.25,3.80,-1.88)],.055)
 b.cyl('Bottle_relief',(cx,5.23,cz),.058,.20,brass);b.cyl('Relief_bonnet',(cx,5.34,cz),.09,.035,iron)
 # Band saddles transfer bottle weight into the mast cross-bracing.
 for x in [-2.62,-1.88]:
  b.beam('Bottle_saddle_cross',(x,4.08,-2.23),(x,4.08,-1.53),.07,iron)
  b.beam('Bottle_band_anchor',(x,4.08,cz),(cx+(-.25 if x<cx else .25),4.08,cz),.075,satin)
 # Reachable control board, gauges and cable path with cleats.
 b.group='Controls';B('Gauge_board',(-2.18,1.65,.88),(.61,.63,.07),sheet)
 for x in [-2.36,-2.01]:
  b.tube('Gauge_case',[(x,1.78,.93),(x,1.78,1.02)],.118,brass);b.tube('Gauge_face',[(x,1.78,1.02),(x,1.78,1.027)],.098,stone);b.beam('Gauge_needle',(x,1.78,1.034),(x-.045,1.84,1.034),.009,iron)
 B('Control_pedestal',(-1.34,.445,2.28),(.13,.29,.13),iron)
 B('Control_box',(-1.34,.92,2.28),(.40,.66,.30),sheet);B('Switch_lever',(-1.34,1.04,2.455),(.04,.16,.06),iron)
 b.tube('Motor_cable',[(-1.7,.87,2.3),(-1.40,.87,2.3),(-1.40,.65,2.3),(-1.34,.65,2.3)],.023,cable)
 for x in [-2.43,-1.95]:B('Gauge_board_leg',(x,1.0,.86),(.045,1.4,.045),iron)
 pipe(b,'Gauge_impulse',[(-2.16,1.45,.30),(-2.01,1.45,.30),(-2.01,1.45,.86),(-2.01,1.78,.86)],.013,brass)
 # North/east service deck connects the plate handles and closing wheel.
 b.group='Access';B('Service_platform',(.54,1.18,-1.42),(4.04,.10,.80),satin);B('Service_platform_east',(2.38,1.18,-.27),(.67,.10,1.55),satin)
 for x in [-1.32,.50,2.42]:
  for z in [-1.73,-1.10]:B('Deck_post',(x,.74,z),(.07,.88,.07),iron)
 for z in [-.70,.38]:B('Deck_post',(2.20,.74,z),(.07,.88,.07),iron)
 guard(b,'Deck_back',[(-1.45,-1.79),(.90,-1.79)],1.23,iron)
 guard(b,'Deck_back_return',[(1.65,-1.79),(2.53,-1.79),(2.68,-1.03),(2.68,.47),(2.08,.47)],1.23,iron)
 guard(b,'Deck_west',[(-1.45,-1.79),(-1.45,-1.05)],1.23,iron)
 for i in range(5):B('Access_step',(1.27,.3+(i+1)*.18,-2.70+i*.19),(.66,.07,.22),satin)
 for x in [.93,1.61]:
  b.beam('Step_stringer',(x,.3,-2.86),(x,1.18,-1.82),.065,iron)
  b.beam('Step_handrail',(x,1.23,-2.86),(x,2.20,-1.80),.035,iron)
  b.beam('Step_midrail',(x,.78,-2.86),(x,1.75,-1.80),.028,iron)
  for y,z in [(.35,-2.8),(1.20,-1.80)]:b.beam('Step_post',(x,y,z),(x,y+.94,z),.04,iron)
 # Plate lifting rail, parked trolley and chain kept north of the press centre channel.
 b.group='Handling'
 for x in [-1.47,1.85]:
  B('Hoist_upright',(x,2.13,-1.00),(.10,3.66,.10),satin);b.beam('Hoist_knee',(x,3.35,-1.00),(x+(.35 if x<0 else -.35),3.90,-1.00),.065,iron)
 B('Hoist_top_flange',(.20,3.98,-1.00),(3.62,.055,.20),satin);B('Hoist_web',(.20,3.88,-1.00),(3.62,.16,.06),satin);B('Hoist_bottom_flange',(.20,3.78,-1.00),(3.62,.055,.20),satin)
 for x in [.95,1.16]:b.cyl('Trolley_wheel',(x,3.82,-1.12),.075,.065,iron,'z')
 B('Trolley_body',(1.055,3.67,-1.10),(.35,.16,.20),paint)
 b.tube('Hoist_chain',[(1.055,3.62,-1.12),(1.055,2.78,-1.12)],.012,iron)
 pts=[(1.055+.08*math.cos(t),2.69+.08*math.sin(t),-1.12) for t in [i*math.pi*1.55/18 for i in range(19)]];b.tube('Lifting_hook',pts,.019,steel)
 # Unpressurised rinse reservoir; blanked fill lid, stand and descending wash line.
 b.group='Wash';B('Wash_reservoir',(.50,2.99,-1.98),(.60,.52,.45),sheet)
 for x in [.23,.77]:B('Wash_tank_leg',(x,1.68,-2.05),(.07,2.74,.07),iron)
 B('Wash_lid',(.50,3.275,-1.98),(.65,.05,.49),paint);b.cyl('Wash_fill_cap',(.50,3.33,-1.98),.075,.07,iron)
 pipe(b,'Wash_line',[(.50,2.74,-1.98),(.50,.95,-1.98),(-1.73,.95,-1.98),(-1.73,.95,-.15),(-1.73,2.50,-.15),(-1.46,2.50,-.15)],.032,brass)
 # Last segment enters a small bored top port in the head, not the clamped plate faces.
 cut(fixed,b.cyl('Temporary_wash_bore',(-1.46,2.50,-.15),.042,.40,iron,'x'))
 for ob in list(col.objects):
  if ob.name.startswith('Cast_upper_paint'):cut(ob,b.cyl('Temporary_paint_wash_bore',(-1.46,2.50,-.15),.042,.40,iron,'x'))
 for ob in col.objects:
  if paint in list(ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.002 or hi[i]>[3,5.4,3][i]+.002 for i in range(3)):errors.append(ob.name+' outside '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks UV/weathering')
 def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False)
 pipes=[o for o in b.col.objects if o.name.startswith(('Feed_suction','Pressure_feed','Pulsation_branch','Filtrate_outlet','Wash_line'))]
 obstacles=[o for o in b.col.objects if o.name.startswith(('Press_standard','Press_fixed_head','Press_tail_standard','Service_platform','Access_step','Hoist_upright','Bottle_mast','Filter_plate','Filter_frame','Deck_post'))]
 for pp in pipes:
  pt=tree(pp)
  for ob in obstacles:
   count+=1
   if pt.overlap(tree(ob)):errors.append(pp.name+' intersects '+ob.name)
 assert not errors,errors
 assert sum(o.name.startswith('Filter_plate') for o in b.col.objects)==12
 assert sum(o.name.startswith('Filter_frame') for o in b.col.objects)==12
 count+=2
 heads=[o for o in b.col.objects if o.name.startswith('Press_fixed_head')];followers=[o for o in b.col.objects if o.name.startswith('Press_follower')]
 plates=[o for o in b.col.objects if o.name.startswith(('Filter_plate','Filter_frame','Filter_cloth'))]
 xmin=min(bounds(o)[0][0] for o in plates);xmax=max(bounds(o)[1][0] for o in plates)
 assert abs(xmin-bounds(heads[0])[1][0])<.002 and abs(xmax-bounds(followers[0])[0][0])<.002,'Closed pack must contact head and follower'
 count+=2
 return {'checks':count,'failures':errors,'scope':'All-LOD envelope/UV/weathering, actual deck support for generated guards, targeted pipe/structure mesh overlap, twelve plates plus twelve frames. Static rest pose, no stroke or hydraulic validation.'}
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
   if group in ['ClosingScrew','Follower','CakeTable']:par.matrix_world=transform([2.12,2.05,-.15] if group=='ClosingScrew' else [.492,2.05,-.15] if group=='Follower' else [0,1.19,.42],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'liquid_filter_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('liquid_filter_g2_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'liquid_filter_g2.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('LIQUID_FILTER_G2_COMPLETE',json.dumps(metrics))
