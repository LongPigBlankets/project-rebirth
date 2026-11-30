"""Electrical G2: precision winding test room and enclosed distribution."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from mechanical_shapes import cylinder,spur_gear
from contract_checks import anchors
from fabricated_ducts import ring
from curved_shapes import smooth
from vaulted_rooflight import build as rooflight,workshop_glass
from pipe_shapes import rounded_path
import shared_materials
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/electrical-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
mats={n:shared_materials.material(root,'Local_'+n,'workshop') for n in ['FineConcrete','SatinSteel','PolishedMetal','DarkAlloy','SheetGrey','CleanEnamel','NeutralEnamel']}
concrete=mats['FineConcrete'];steel=mats['SatinSteel'];polish=mats['PolishedMetal'];dark=mats['DarkAlloy'];sheet=mats['SheetGrey'];paint=mats['CleanEnamel'];enamel=mats['NeutralEnamel'];glass=workshop_glass()
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def signature(obs):
 return hashlib.sha256(json.dumps([(o.name,[tuple(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def surface(b,n,v,f,m,curved):
 o=b.mesh(n,v,f,m)
 if curved:smooth(o)
 return o


from modern_room_shell import build as room_shell
from electrical_shapes import insulator,turned
copper=shared_materials.material(root,"Shared_Copper","workshop");cable=shared_materials.material(root,"Accent_CableBlack","workshop");porcelain=shared_materials.material(root,"Local_ElectricalPorcelain","workshop")
yellow=shared_materials.material(root,"Accent_SafetyYellow","workshop")

def cut(ob,cutter):
 mod=ob.modifiers.new('Service_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)

def ceramic(b,n,p,r,h,m):
 if b.lod=='far':return turned(b,n,p,[(0,r*.67),(.20*h,r),(.40*h,r*.60),(h,r*.48)],m)
 return insulator(b,n,p,r,h,m)

def build(lod):
 random.seed(290933);col=bpy.data.collections['electrical_g1_'+lod+'_editable'];col.name='electrical_g2_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 b.cyl=lambda n,p,r,length,m=None,axis='y':cylinder(b,n,p,r,length,m or steel,axis)
 protected=[o for o in col.objects if o.get('assembly')=='Foundation'];before=signature(protected)
 for o in list(col.objects):
  if o not in protected:bpy.data.objects.remove(o,do_unlink=True)
 room_shell(b,steel,polish,dark,sheet,paint,enamel,glass)
 # Three independently grounded cubicles, fronts toward the open -X service side.
 b.group='Static';cx=-1.18
 for z in [.88,1.90,2.92]:
  for x in [-1.48,-.88]:
   for zz in [z-.32,z+.32]:B('Cabinet_foot',(x,.345,zz),(.16,.09,.16),dark)
  B('Cabinet_plinth',(cx,.47,z),(.87,.16,.91),dark)
  B('Cabinet_floor',(cx,.565,z),(.84,.03,.90),steel)
  B('Cabinet_back',(-.78,1.59,z),(.055,2.02,.90),sheet)
  for zz in [z-.44,z+.44]:B('Cabinet_side',(cx,1.59,zz),(.84,2.02,.035),enamel)
  B('Cabinet_roof',(cx,2.625,z),(.88,.055,.94),sheet)
  for zz in [z-.425,z+.425]:B('Cabinet_front_stile',(-1.61,1.60,zz),(.065,2.02,.045),paint)
  # Recessed header and ventilation below each front.
  B('Cabinet_header',(-1.614,2.51,z),(.05,.15,.80),paint)
  B('Cabinet_lower_panel',(-1.614,.75,z),(.05,.33,.80),sheet)
  for y in [.66,.74,.82]:B('Cabinet_lower_louvre',(-1.645,y,z),(.025,.025,.66),dark)
 # Open transformer bay, visible service pose: closed iron core with three winding limbs.
 for y in [1.04,1.90]:B('Transformer_yoke',(cx,y,.88),(.33,.12,.74),dark)
 for z in [.63,.88,1.13]:
  B('Transformer_limb',(cx,1.47,z),(.10,.76,.08),dark)
  ring(b,surface,'Transformer_bobbin',(cx,1.47,z),(0,1,0),.073,.084,.70,porcelain)
  ring(b,surface,'Transformer_coil',(cx,1.47,z),(0,1,0),.085,.108,.59,copper)
  if lod!='far':
   for j in range(7 if lod=='near' else 4):ring(b,surface,'Transformer_turn',(cx,1.20+j*.54/(6 if lod=='near' else 3),z),(0,1,0),.106,.112,.017,copper)
  ceramic(b,'Transformer_terminal',(cx,1.98,z),.035,.12,porcelain)
  b.cyl('Transformer_stud',(cx,2.11,z),.014,.03,polish)
 for x in [-1.42,-.94]:
  B('Transformer_pedestal',(x,.79,.88),(.10,.42,.69),steel)
  for y in [1.04,1.90]:B('Transformer_clamp',(x,y,.88),(.06,.045,.76),steel)
  for z in [.53,1.23]:b.cyl('Transformer_tie_rod',(x,1.47,z),.012,.94,steel)
 B('Transformer_terminal_strip',(-.97,2.27,.88),(.12,.10,.70),dark)
 for z in [.63,.88,1.13]:
  b.tube('Transformer_lead',rounded_path([(cx,2.12,z),(cx,2.23,z),(-.97,2.23,z)],.025,3),.010,cable)
 # Digital test rack with shelves, instrument faces, cable sockets and restrained traces.
 for j in range(3):
  y=1.10+j*.42
  B('Rack_shelf',(cx,y-.13,1.90),(.80,.045,.77),steel)
  B('Rack_instrument',(cx,y+.015,1.90),(.72,.25,.74),enamel)
  B('Rack_face',(-1.552,y+.015,1.90),(.025,.23,.69),sheet)
  B('Rack_display',(-1.571,y+.045,1.84),(.014,.14,.33),glass)
  # Waveform geometry lies on the screen face, no dynamic light or fake data labels.
  pts=[(-1.581,y+.04+.040*math.sin(k*.9)*math.exp(-k*.055),1.695+k*.018) for k in range(17)]
  if lod!='far':b.tube('Rack_waveform',pts,.003,enamel)
  for zz in [2.11,2.19]:b.cyl('Rack_knob',(-1.583,y+.03,zz),.023,.025,dark,axis='x')
  for zz in ([] if lod=='far' else [1.66,2.12]):ring(b,surface,'Rack_test_socket',(-1.587,y-.065,zz),(1,0,0),.010,.020,.017,dark)
 B('Rack_upper_blank',(-1.585,2.31,1.90),(.055,.17,.78),sheet)
 # Closed disconnect / distribution door with reach-height controls and panel seams.
 B('Switchgear_door',(-1.615,1.69,2.92),(.055,1.48,.80),enamel)
 B('Switchgear_burgundy_panel',(-1.650,1.85,2.92),(.020,.65,.65),paint)
 B('Switchgear_meter',(-1.669,2.01,2.85),(.016,.20,.28),glass)
 b.cyl('Isolator_base',(-1.675,1.59,2.92),.078,.03,dark,axis='x')
 B('Isolator_handle',(-1.704,1.59,2.92),(.04,.035,.12),polish)
 for y in [1.22,2.20]:B('Switchgear_hinge',(-1.66,y,3.27),(.045,.12,.035),steel)
 B('Switchgear_latch',(-1.68,1.30,2.62),(.05,.13,.026),polish)
 # Cabinet top trunk carried by its own uprights; cabinets don't take roof loads.
 for z in [.42,3.40]:
  B('Trunk_foot',(-.67,.33,z),(.16,.06,.16),steel)
  B('Trunk_upright',(-.67,1.60,z),(.055,2.50,.055),dark)
  B('Trunk_cantilever',(-.92,2.82,z),(.55,.07,.07),steel)
 B('Internal_bus_trunk',(-1.12,2.84,1.91),(.22,.15,3.01),sheet)
 for z in [.88,1.90,2.92]:
  B('Cabinet_bus_drop',(-1.12,2.71,z),(.11,.11,.14),dark)
  B('Trunk_joint',(-1.12,2.84,z),(.235,.165,.045),dark)
 # Modern winding-test bench, steel drawers rather than a wood winding stand.
 for z in [.81,3.12]:
  for x in [.81,1.65]:B('Bench_foot',(x,.34,z),(.12,.08,.12),dark)
  B('Bench_cabinet',(1.23,.72,z),(.99,.69,.64),sheet)
  for y in [.49,.72,.95]:
   B('Bench_drawer',(.724,y,z),(.024,.18,.56),paint)
   B('Bench_pull',(.70,y+.02,z),(.032,.027,.25),steel)
 B('Bench_rear_rail',(1.65,.75,1.96),(.07,.25,2.33),dark)
 B('Bench_top',(1.23,1.125,1.96),(1.08,.10,3.00),steel)
 # Coil fixture clamps a toroidal specimen at its outside, away from the through-hole.
 B('Fixture_base',(1.23,1.205,1.01),(.72,.06,.71),dark)
 # Insulating semicircular cradle holds the winding from below without pierced turns.
 B('Fixture_support',(1.23,1.265,1.01),(.19,.06,.16),steel)
 n=32 if lod=='near' else 20 if lod=='medium' else 12
 vs=[(1.23+r*math.cos(math.pi+i*math.pi/n),1.61+r*math.sin(math.pi+i*math.pi/n),1.01+dz) for dz,r in [(-.055,.284),(-.055,.315),(.055,.315),(.055,.284)] for i in range(n+1)]
 fs=[]
 for j in range(4):
  for i in range(n):fs.append((j*(n+1)+i,j*(n+1)+i+1,((j+1)%4)*(n+1)+i+1,((j+1)%4)*(n+1)+i))
 for i in [0,n]:fs.append(tuple(j*(n+1)+i for j in range(4)))
 smooth(b.mesh('Fixture_clamp_pad',vs,fs,dark))
 b.group='TestCoil';c=(1.23,1.61,1.01)
 ring(b,surface,'Test_toroid_core',c,(0,0,1),.16,.24,.09,dark)
 turns=18 if lod=='near' else 8 if lod=='far' else 12;n=turns*12
 pts=[]
 for k in range(n+1):
  phi=k*(math.tau-.20)/n;t=phi*turns;rr=.20+.073*math.cos(t)
  pts.append((c[0]+rr*math.cos(phi),c[1]+rr*math.sin(phi),c[2]+.073*math.sin(t)))
 b.tube('Test_toroid_winding',pts,.007,copper);b.group='Static'
 # Fixture terminals have short pigtails to the actual specimen and two routed test leads.
 for (x,z),end in zip([(1.02,1.36),(1.43,1.36)],[pts[-1],pts[0]]):
  ceramic(b,'Fixture_terminal',(x,1.175,z),.035,.105,porcelain)
  b.cyl('Fixture_terminal_stud',(x,1.292,z),.014,.03,polish)
  b.tube('Fixture_pigtail',rounded_path([(x,1.30,z),(x,1.39,z),(end[0],1.43,1.20),end],.025,3),.009,cable)
 # Digital impedance/insulation test stack and a separate small control console.
 for j in range(2):
  y=1.31+j*.27
  B('Bench_instrument',(1.25,y,2.04),(.78,.24,.66),enamel)
  for xx in [.98,1.52]:B('Instrument_foot',(xx,y-.132,2.04),(.07,.024,.50),dark)
  B('Bench_instrument_face',(.845,y,2.04),(.025,.21,.61),sheet)
  B('Bench_display',(.828,y+.025,1.98),(.014,.13,.28),glass)
  b.cyl('Bench_dial',(.814,y,2.24),.028,.028,dark,axis='x')
  for z in [1.80,2.28]:ring(b,surface,'Bench_socket',(.813,y-.06,z),(1,0,0),.009,.018,.015,dark)
 for x,z in [(1.02,1.36),(1.43,1.36)]:
  # Cable paths stay above the worktop and terminate at lower instrument sockets.
  endz=1.80 if x<1.23 else 2.28
  route_x=.76 if x<1.23 else .69
  route_y=1.22 if x<1.23 else 1.27
  b.tube('Fixture_test_lead',rounded_path([(x,1.30,z),(x,route_y,1.52),(route_x,route_y,1.52),(route_x,1.25,endz),(.82,1.25,endz)],.03,3),.010,cable)
 B('Console_foot',(1.39,1.195,2.99),(.38,.04,.34),dark)
 B('Console_stand',(1.51,1.42,2.99),(.07,.43,.10),steel)
 B('Console_case',(1.48,1.70,2.99),(.09,.43,.59),enamel)
 B('Console_screen',(1.426,1.70,2.99),(.014,.33,.48),glass)
 B('Console_keyboard',(1.05,1.195,2.99),(.35,.04,.54),dark)
 for z in [2.83,2.99,3.15]:B('Keyboard_row',(1.05,1.22,z),(.27,.01,.06),steel)
 # Roof equipment leaves the original rooflight unobstructed.
 b.group='Roof'
 for x in [-1.20,1.20]:
  for z in [3.17,3.65]:B('Roof_equipment_shoe',(x,3.2925,z),(.20,.055,.18),dark)
  B('Roof_equipment_rail',(x,3.335,3.41),(.07,.03,.72),steel)
 B('Roof_distribution_box',(0,3.435,3.41),(2.65,.17,.59),enamel)
 for x in [-.86,0,.86]:
  B('Roof_access_cover',(x,3.532,3.41),(.80,.024,.54),sheet)
  for z in [3.20,3.62]:B('Roof_cover_latch',(x,3.551,z),(.12,.015,.035),dark)
 for x in [-1.34,1.34]:B('Roof_end_band',(x,3.435,3.41),(.035,.17,.60),paint)
 for z in [3.14,3.23,3.32,3.41,3.50,3.59,3.68]:B('Roof_case_fin',(0,3.568,z),(.73,.05,.015),steel)
 # Separate rear cooling enclosure, two stopped fans with narrow metal guards.
 for x in [-.65,.65]:B('Cooler_mount',(x,3.295,.51),(.13,.06,.54),dark)
 B('Roof_cooler',(0,3.395,.51),(1.60,.14,.64),sheet)
 for y in [3.37,3.43]:B('Cooler_louvre',(0,y,.837),(1.39,.022,.015),dark)
 for x in [-.44,.44]:
  ring(b,surface,'Cooler_fan_rim',(x,3.49,.51),(0,1,0),.175,.198,.04,steel)
  b.cyl('Cooler_fan_recess',(x,3.48,.51),.174,.018,dark)
  b.cyl('Cooler_fan_hub',(x,3.50,.51),.043,.022,steel)
  for k in range(5):
   t=k*math.tau/5;b.beam('Cooler_fan_blade',(x+.04*math.cos(t),3.495,.51+.04*math.sin(t)),(x+.15*math.cos(t+.45),3.495,.51+.15*math.sin(t+.45)),.025,dark,depth=.013)
  for zz in [-.10,0,.10]:b.beam('Cooler_guard',(x-.19,3.528,.51+zz),(x+.19,3.528,.51+zz),.012,steel)
 # Roof entry below case, real deck bore and gland. Stops at cabinet roof coupling.
 cutter=b.cyl('Temporary_roof_bore',(-1.12,3.22,3.41),.054,.28,dark)
 for o in list(col.objects):
  if o.name.startswith('Roof_deck_end') and bounds(o)[0][2]>2:cut(o,cutter)
 bpy.data.objects.remove(cutter,do_unlink=True)
 ring(b,surface,'Roof_entry_flashing',(-1.12,3.287,3.41),(0,1,0),.043,.095,.043,steel)
 b.tube('Roof_down_conduit',[(-1.12,3.35,3.41),(-1.12,2.88,3.41)],.040,dark)
 ring(b,surface,'Trunk_entry_gland',(-1.12,2.87,3.41),(0,1,0),.041,.067,.06,steel)
 # Cooling enclosure joins the distribution box through a duct beside the skylight.
 b.tube('Roof_cooler_conduit',rounded_path([(.80,3.39,.51),(1.69,3.39,.51),(1.69,3.39,3.41),(1.325,3.39,3.41)],.10,4),.028,dark)
 for z in [.85,1.80,2.75]:B('Roof_conduit_clip',(1.69,3.32,z),(.09,.11,.08),steel)
 # Opposite wall: recessed junction cabinet with clear electrical-hazard pictogram.
 b.group='Static'
 cutter=B('Temporary_wall_box',(1.87,1.30,2.96),(.32,.94,.80),dark)
 for o in list(col.objects):
  if o.name.startswith('Wall_lower_panel') and bounds(o)[0][2]>2:cut(o,cutter)
 bpy.data.objects.remove(cutter,do_unlink=True)
 B('Side_junction_box',(1.895,1.30,2.96),(.18,.90,.70),sheet)
 B('Side_junction_lid',(1.991,1.30,2.96),(.012,.85,.65),enamel)
 for y in [.98,1.62]:B('Side_box_hinge',(1.990,y,3.28),(.018,.11,.032),dark)
 B('Side_box_latch',(1.991,1.22,2.65),(.012,.13,.035),dark)
 # Layered opaque geometry: black triangle border, yellow field, black lightning bolt.
 def sign_poly(name,points,x,material):return b.mesh(name,[(x,y,z) for y,z in points],[tuple(range(len(points)))],material)
 sign_poly('Electric_sign_border',[(1.64,2.96),(1.08,2.65),(1.08,3.27)],1.9973,dark)
 sign_poly('Electric_sign_yellow',[(1.59,2.96),(1.11,2.70),(1.11,3.22)],1.998,yellow)
 sign_poly('Electric_sign_bolt',[(1.53,2.985),(1.34,2.855),(1.34,2.950),(1.16,2.915),(1.39,3.065),(1.39,2.965)],1.999,dark)
 # Three individually clipped black cable routes below the ribbon glazing.
 B('Side_feed_box',(1.949,.67,.52),(.075,.38,.27),dark)
 for j in range(3):
  yy=.53+j*.105;zz=3.15-j*.23
  points=rounded_path([(1.96,yy,.65),(1.96,yy,zz),(1.96,.825,zz)],.055,3 if lod=='near' else 2 if lod=='medium' else 1)
  # Reduced radial sides at distance; routing and separated bends are retained.
  n=8 if lod=='near' else 6 if lod=='medium' else 4
  pts=[Vector(q) for q in points];verts=[]
  for i,q in enumerate(pts):
   tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
   u=Vector((1,0,0));v=tangent.cross(u).normalized()
   verts += [tuple(q+.014*(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n))) for k in range(n)]
  faces=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pts)-1) for k in range(n)]
  faces += [tuple(range(n-1,-1,-1)),tuple((len(pts)-1)*n+k for k in range(n))]
  smooth(b.mesh('Side_cable_run',verts,faces,cable))
  b.cyl('Side_cable_gland',(1.96,.838,zz),.024,.034,dark)
 for z in [.82,1.28,1.74,2.20]:
  B('Side_cable_spacer',(1.93,.635,z),(.04,.30,.055),steel)
  B('Side_cable_clip',(1.98,.635,z),(.016,.30,.035),dark)
 assert signature(protected)==before,'G1 foundation changed'
 for o in col.objects:
  if o not in protected:
   for c in o.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 bpy.context.view_layer.update()
 return b,{'unchanged':True,'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'scope':'Approved Electrical G1 foundation and stairs only; all upper geometry replaced.'}

def check(b):
 obs=list(b.col.objects);errors=[];count=0
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 trees={o.name:tree(o) for o in obs}
 for o in obs:
  lo,hi=bounds(o);count+=1
  if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>3.601:errors.append(o.name+' outside envelope')
  if o.get('assembly')!='Foundation' and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(o.name+' blocks aisle')
  assert o.data.uv_layers and o.data.color_attributes.get('Weathering')
 def collision(a,barriers):
  nonlocal count
  for o in obs:
   if not o.name.startswith(a):continue
   for p in obs:
    if o==p or not p.name.startswith(barriers):continue
    count+=1
    if trees[o.name].overlap(trees[p.name]):errors.append(o.name+' intersects '+p.name)
 collision(('Test_toroid_winding',),('Test_toroid_core','Fixture_support','Fixture_clamp_pad','Bench_top','Fixture_base'))
 collision(('Transformer_coil','Transformer_bobbin','Transformer_turn'),('Transformer_limb','Transformer_yoke','Transformer_clamp','Cabinet_side','Cabinet_back'))
 collision(('Fixture_test_lead',),('Fixture_test_lead','Bench_top','Fixture_support','Bench_instrument'))
 collision(('Cabinet_','Trunk_','Bench_','Console_'),('Portal_column','Rooflight_','Roof_deck_','Wall_'))
 collision(('Roof_cooler_conduit','Roof_distribution_box','Roof_access_cover'),('Rooflight_','Roof_edge','Roof_seam'))
 collision(('Roof_down_conduit',),('Roof_deck_','Cabinet_roof'))
 collision(('Side_cable_run',),('Side_cable_run','Wall_lower_panel','Side_junction_box','Portal_column'))
 collision(('Side_junction_box',),('Wall_lower_panel','Bench_','Wall_mullion'))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All LOD envelope/aisle; named coil/core/fixture, cabinet/shell, rooflight and cable/conduit clearances. Static inspection only.'}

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
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_electrical_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Electrical_G2_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_electrical_g2.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('ELECTRICAL_G2_BUILD_COMPLETE',json.dumps(metrics))
