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
from contract_checks import transform
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
doc=root/'docs/asset-workflow/reviews/contactor-g1';spec=json.loads((doc/'scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
brick=mat('Shared_Brick');iron=mat('Local_ForgedIron');steel=mat('Local_WorkingSteel');brass=mat('Accent_Brass');paint=mat('Local_CleanEnamel');stone=mat('Local_AbrasiveStone');concrete=mat('Local_FineConcrete');glass=mat('Shared_Glass');wood=bpy.data.materials['Workshop_Timber']
coal=bpy.data.materials.get('Forge_Coal')
if coal is None:
 coal=bpy.data.materials.new('Scrubber_Coke');coal.use_nodes=True;bs=coal.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.018,.022,.019,1);bs.inputs['Roughness'].default_value=.72
library=json.loads((root/'data/catalog/style_tokens.json').read_text());ends=asset_contract.ports(spec,library)
def pipe(b,n,pts,r,m=iron):return hollow_path(b,n,rounded_path(pts,max(.10,r*1.5),8 if b.lod=='near' else 5),r,max(.008,r-.014),m)
def flange(b,n,p,d,r):return ring(b,surf,n,p,d,r-.014,r+.07,.055,iron,32 if b.lod=='near' else 16)
def build(lod):
 random.seed(92001);col=bpy.data.collections.new('contactor_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,iron,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or iron,axis)
 b.group='Foundation';B('Brick_plinth',(0,.15,-.3),(2.94,.30,2.94),brick)
 for x,z in [(-2,-1.95),(-1.8,1.42)]:B('Stone_shoe',(x,.07,z),(.75,.14,.95) if x==-2 else(.7,.14,.8),stone)
 b.group='ShellBack';walls=[]
 for x in [-1.13,1.13]:walls.append(B('Tower_side_wall',(x,3,-.3),(.34,5.4,2.6),brick))
 walls.append(B('Tower_back_wall',(0,3,-1.43),(1.92,5.4,.34),brick))
 b.group='ShellFront';front=B('Tower_front_wall',(0,3,.83),(1.92,5.4,.34),brick);walls.append(front)
 for y in [1.65,3.95]:cut(front,B('Temporary_cleaning_door',(0,y,.83),(.66,.86,.55),iron))
 for x in [-1.32,1.32]:
  for z in [-1.62,1.02]:
   b.group='ShellFront' if z>0 else 'ShellBack';B('Corner_strap',(x,3,z),(.075,5.4,.075),iron)
 for y in [.55,1.85,3.10,4.35,5.55]:
  for z in [-1.635,1.035]:
   b.group='ShellFront' if z>0 else 'ShellBack';B('Tower_tie_band',(0,y,z),(2.72,.065,.035),iron)
   for x in [-1.22,1.22]:B('Tie_washer',(x,y,z),(.15,.15,.045),iron);b.cyl('Tie_nut',(x,y,z+(.035 if z>0 else -.035)),.028,.035,steel,axis='z')
  b.group='ShellBack'
  for x in [-1.335,1.335]:B('Side_tie_band',(x,y,-.3),(.035,.065,2.7),iron)
 # Closed access doors with hinges and clamping dogs; removed with front wall in cutaway.
 b.group='ShellFront'
 for y in [1.65,3.95]:
  for x in [-.38,.38]:B('Door_jamb',(x,y,1.04),(.085,1.02,.10),iron)
  for yy in [y-.47,y+.47]:B('Door_lintel',(0,yy,1.04),(.84,.08,.10),iron)
  B('Cleaning_door',(0,y,1.105),(.69,.87,.045),iron)
  for yy in [y-.27,y+.27]:b.cyl('Door_hinge',(-.39,yy,1.13),.035,.17,steel)
  for x in [-.28,.28]:B('Door_clamp',(x,y,1.155),(.055,.18,.06),steel)
  b.beam('Door_handle',(-.12,y,1.17),(.12,y,1.17),.027,brass)
 # Actual coke chunks on open timber grids. No solid slab masquerading as permeable packing.
 bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1);bm.verts.ensure_lookup_table();template=[v.co.copy() for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
 for y in [1.3,2.1,2.9,3.7,4.5]:
  b.group='Packing';N=9 if lod=='near' else 7
  for j in range(N):
   x=-.87+j*1.74/(N-1);B('Oak_grid_bar',(x,y,-.3),(.095,.10,1.91),wood)
  for z in [-1.16,.56]:B('Oak_grid_bearer',(0,y-.09,z),(2.00,.12,.10),wood)
  verts=[];fs=[];count=8 if lod=='near' else 6 if lod=='medium' else 4;spacing=1.7/count
  for layer in range(2):
   for ix in range(count):
    for iz in range(count):
     centre=Vector((-.85+(ix+.5)*spacing+random.uniform(-.055,.055),y+.13+layer*.14,-1.15+(iz+.5)*spacing+random.uniform(-.055,.055)));off=len(verts)
     for v in template:
      q=centre+Vector((v.x*spacing*.55,v.y*.11,v.z*spacing*.55))*random.uniform(.85,1.1);verts.append(tuple(q))
     fs.extend(tuple(off+i for i in f) for f in faces)
  b.mesh('Broken_coke_bed',verts,fs,coal)
 # Process gas in low west, out high east with flanged downcomer to original edge datum.
 b.group='GasPipes'
 inlet=pipe(b,'Gas_inlet',[(-3,.45,0),(-1.85,.45,0),(-1.85,.88,0),(-.90,.88,0)],.175)
 outlet=pipe(b,'Gas_outlet',[(.92,5.35,-.3),(1.98,5.35,-.3),(1.98,.45,-.3),(1.98,.45,0),(3,.45,0)],.175)
 for wall in walls:
  cut(wall,b.cyl('Temporary_gas_in_bore',(-1.13,.88,0),.205,.7,iron,axis='x'))
  cut(wall,b.cyl('Temporary_gas_out_bore',(1.13,5.35,-.3),.205,.7,iron,axis='x'))
 for pt,d in [((-2.96,.45,0),(1,0,0)),((2.96,.45,0),(1,0,0)),((-1.53,.88,0),(1,0,0)),((1.55,5.35,-.3),(1,0,0))]:flange(b,'Gas_flange',pt,d,.175)
 for y in [1.45,3.15,4.8]:
  flange(b,'Downcomer_union',(1.98,y,-.3),(0,1,0),.175)
  b.beam('Pipe_wall_bracket',(1.30,y-.13,-.3),(1.98,y-.13,-.3),.065,iron)
  ring(b,surf,'Pipe_clamp',(1.98,y-.08,-.3),(0,1,0),.177,.204,.055,steel,24)
 b.group='DamperLever';b.beam('Damper_handle',(1.98,1.3,-.51),(2.32,1.3,-.51),.045,brass)
 b.group='GasPipes';b.tube('Damper_spindle',[(1.98,1.3,-.49),(1.98,1.3,-.56)],.027,steel)
 # Supplied wash liquid rises under pressure, then distributes to the rotating spray.
 b.group='MediaPipes';media=pipe(b,'Wash_water_riser',[(0,.65,3),(0,.65,2.2),(.75,.65,2.2),(.75,.65,1.35),(.75,5.35,1.35),(.75,5.35,-.3),(0,5.35,-.3),(0,5.22,-.3)],.055)
 flange(b,'Media_connection',(0,.65,2.965),(0,0,1),.055)
 for y in [1.05,2.7,4.6]:b.beam('Water_riser_clip',(.75,y,1.0),(.75,y,1.35),.035,iron)
 for wall in walls:cut(wall,b.cyl('Temporary_media_bore',(.75,5.35,.83),.070,.65,iron,axis='z'))
 # Bronze manual stopcock, with a spindle supported by the valve body.
 ring(b,surf,'Water_stopcock_body',(.75,1.2,1.35),(0,1,0),.041,.085,.16,brass,24)
 b.tube('Water_stopcock_spindle',[(.75,1.2,1.41),(.75,1.2,1.56)],.020,brass)
 ring(b,surf,'Water_stopcock_wheel',(.75,1.2,1.58),(0,0,1),.10,.12,.025,iron,24)
 for t in [0,math.pi/2]:b.beam('Stopcock_spoke',(.75-.11*math.cos(t),1.2-.11*math.sin(t),1.58),(.75+.11*math.cos(t),1.2+.11*math.sin(t),1.58),.015,brass)
 b.cyl('Spray_bearing',(0,5.23,-.3),.105,.12,brass)
 b.group='SprayArm';b.cyl('Rotating_water_hub',(0,5.14,-.3),.12,.10,iron)
 b.tube('Spray_cross_arm',[(-.60,5.14,-.3),(.60,5.14,-.3)],.033,iron)
 for sg in [-1,1]:
  for x in [.15,.28,.42,.56]:b.tube('Canted_spray_nozzle',[(sg*x,5.14,-.3),(sg*x,5.10,-.3+sg*.075)],.015,brass)
 # A closed hydraulic seal pot; the inlet dip leg ends below the outlet liquid level.
 b.group='SealPot';pot=b.cyl('Seal_pot_shell',(-2,.57,-1.95),.45,.86,iron);cut(pot,b.cyl('Temporary_seal_cavity',(-2,.6,-1.95),.42,.88,iron))
 b.cyl('Seal_pot_bottom',(-2,.155,-1.95),.43,.035,iron)
 b.cyl('Seal_pot_lid',(-2,1.035,-1.95),.47,.07,iron)
 for i in range(12 if lod=='near' else 6):
  t=i*math.tau/(12 if lod=='near' else 6);b.cyl('Seal_lid_bolt',(-2+.435*math.cos(t),1.09,-1.95+.435*math.sin(t)),.020,.045,steel)
 b.group='LiquorPipes';pipe(b,'Spent_dip_leg',[(-.93,.55,-1.03),(-2,.55,-1.03),(-2,.55,-1.95),(-2,.22,-1.95)],.095)
 for wall in walls:cut(wall,b.cyl('Temporary_liquor_bore',(-1.13,.55,-1.03),.114,.7,iron,axis='x'))
 cut(pot,b.cyl('Temporary_dip_entry',(-2,.55,-1.55),.114,.4,iron,axis='z'))
 pipe(b,'Spent_outlet',[(-2,.65,-1.95),(-2,.65,-3)],.075)
 cut(pot,b.cyl('Temporary_spent_exit',(-2,.65,-2.38),.089,.35,iron,axis='z'))
 flange(b,'Spent_connection',(-2,.65,-2.965),(0,0,1),.075)
 b.group='Water';b.cyl('Seal_liquid_level',(-2,.73,-1.95),.414,.008,glass)
 # Green sealed top cover, service hood and capped relief housing.
 b.group='Roof';B('Top_cover',(0,5.78,-.3),(2.83,.16,2.83),paint)
 B('Sealed_service_hood',(0,6.18,-.3),(1.10,.64,1.10),paint)
 for x in [-.57,.57]:B('Hood_corner_rib',(x,6.18,-.3),(.045,.69,1.19),iron)
 B('Hood_cap',(0,6.54,-.3),(1.24,.08,1.24),iron)
 pipe(b,'Closed_relief_standpipe',[(0,6.55,-.3),(0,6.91,-.3)],.095)
 b.cyl('Relief_closed_bonnet',(0,6.94,-.3),.16,.10,iron)
 for x in [-1.12,1.12]:
  for z in [-1.42,.82]:ring(b,surf,'Cover_lifting_eye',(x,5.93,z),(0,0,1),.055,.081,.035,iron,16)
 for i in range(8):
  x=-1.2+i*2.4/7
  for z in [-1.61,1.01]:b.cyl('Cover_bolt',(x,5.89,z),.021,.06,steel)
 # Front door catwalk and ladder, with water-riser aperture and wall brackets.
 b.group='Access';deck=B('Door_catwalk',(0,3.35,1.46),(2.9,.08,.76),iron)
 cut(deck,b.cyl('Temporary_catwalk_riser',(.75,3.35,1.35),.085,.25,iron))
 for x in [-1.2,1.2]:
  b.beam('Catwalk_bracket',(x,2.8,1.02),(x,3.29,1.78),.07,iron)
 # A short side bridge reaches the ladder outside the west corner.
 B('Ladder_landing',(-1.64,3.35,1.46),(.42,.08,.76),iron)
 for z in [1.18,1.74]:b.beam('Front_ladder_rail',(-1.91,.15,z),(-1.91,4.30,z),.045,iron)
 for i in range(12):b.beam('Front_ladder_rung',(-1.91,.35+i*.265,1.18),(-1.91,.35+i*.265,1.74),.028,iron)
 for y in [.5,2.8]:b.beam('Front_ladder_bracket',(-1.30,y,1.0),(-1.91,y,1.18),.045,iron)
 # Top service access at rear, independent of the seal pot and gas downcomer.
 deck=B('Top_service_deck',(.55,5.70,-2.275),(1.70,.08,1.35),iron)
 cut(deck,B('Temporary_ladder_opening',(.55,5.7,-2.40),(.65,.3,.60),iron))
 for x in [.20,.90]:
  b.beam('Rear_ladder_rail',(x,.14,-2.40),(x,6.64,-2.40),.045,iron)
  for y in [1,3,5.5]:b.beam('Rear_ladder_bracket',(x,y,-1.6),(x,y,-2.40),.05,iron)
 for i in range(20):b.beam('Rear_ladder_rung',(.20,.35+i*.27,-2.40),(.90,.35+i*.27,-2.40),.03,iron)
 for x in [-.10,1.20]:
  b.beam('Top_platform_bracket',(x,5.1,-1.60),(x,5.65,-2.3),.06,iron)
 guard(b,'Front_catwalk',[(-1.83,1.82),(1.43,1.82),(1.43,1.10)],3.39,iron)
 guard(b,'Front_landing_back',[(-1.83,1.10),(-1.32,1.10)],3.39,iron)
 gate(b,'Front_ladder_gate',(-1.83,1.12),(-1.83,1.80),3.39,iron)
 guard(b,'Rear_platform',[(-.27,-1.63),(-.27,-2.92),(1.37,-2.92),(1.37,-1.63)],5.74,iron)
 guard(b,'Rear_ladder_well',[(.18,-2.1),(.18,-2.72),(.92,-2.72),(.92,-2.1)],5.74,iron,toe=False)
 gate(b,'Rear_ladder_gate',(.18,-2.10),(.92,-2.10),5.74,iron)
 # Instruments sit beside the lower door rather than floating off a pipe.
 b.group='Instruments';B('Timber_gauge_board',(-.85,1.65,1.07),(.55,.82,.08),wood)
 b.tube('Pressure_gauge_case',[(-.85,1.87,1.10),(-.85,1.87,1.19)],.15,brass)
 b.tube('Gauge_face',[(-.85,1.87,1.19),(-.85,1.87,1.197)],.124,stone)
 b.beam('Gauge_needle',(-.85,1.87,1.205),(-.91,1.95,1.205),.012,iron)
 pipe(b,'Gauge_impulse_tap',[(-.85,1.60,.98),(-.85,1.60,1.25),(-.85,1.87,1.25),(-.85,1.87,1.16)],.014,brass)
 B('Charge_record_slate',(-.85,1.38,1.121),(.40,.19,.014),iron)
 for ob in col.objects:
  if brick in list(ob.data.materials):shared_planar_uv(ob)
  elif any(m==paint for m in ob.data.materials):
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 return b

def check(b):
 errors=[];count=validate_guards(b)
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if any(lo[i]<[-3,0,-3][i]-.002 or hi[i]>[3,7,3][i]+.002 for i in range(3)):errors.append(ob.name+' exceeds envelope '+str((lo,hi)))
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks UV/weathering')
  if brick in list(ob.data.materials) and abs(ob.get('masonry_uv_per_m',0)-.24)>1e-6:errors.append('Brick scale '+ob.name)
 def tree(ob):return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons],all_triangles=False)
 pipes=[ob for ob in b.col.objects if ob.name.startswith(('Gas_inlet','Gas_outlet','Wash_water_riser','Spent_dip_leg'))]
 obstacles=[ob for ob in b.col.objects if ob.name.startswith(('Tower_','Door_catwalk','Front_ladder','Rear_ladder','Top_service_deck'))]
 for pp in pipes:
  pt=tree(pp)
  for ob in obstacles:
   count+=1
   if pt.overlap(tree(ob)):errors.append(pp.name+' intersects '+ob.name)
 # Sweep the spray in its free chamber; static bearing contact is intentional.
 spray=[o for o in b.col.objects if o.get('assembly')=='SprayArm'];obstacles=[tree(o) for o in b.col.objects if o.get('assembly') in ['ShellFront','ShellBack','Packing','Roof']]
 for step in range(16):
  angle=step*math.tau/16;c=math.cos(angle);s=math.sin(angle)
  for ob in spray:
   vertices=[]
   for v in ob.data.vertices:
    x,z=v.co.x,-v.co.y+.3;vertices.append(Vector((x*c-z*s,-(x*s+z*c-.3),v.co.z)))
   t=BVHTree.FromPolygons(vertices,[list(f.vertices) for f in ob.data.polygons],all_triangles=False)
   for ot in obstacles:
    count+=1
    if t.overlap(ot):errors.append('Spray sweep obstruction at '+str(step))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD envelope and UVs, shared brick density, actual process pipe/wall/access triangle clearance and 16 sampled spray orientations. Intended flange/seal joints excluded; no fluid simulation or exhaustive collision certification.'}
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
   if group in ['SprayArm','DamperLever']:par.matrix_world=transform([0,5.14,-.3] if group=='SprayArm' else [1.98,1.3,-.51],[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod] and totals['surfaces']<=spec['budget']['surfaces'],totals
for port in ends:
 ob=bpy.data.objects.new('Port_'+port['id'],None);scene.collection.objects.link(ob);ob.matrix_world=transform(asset_contract.position(port,spec['footprint']),[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'contactor_g1.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('contactor_g1_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'contactor_g1.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',[dict(p,position=asset_contract.position(p,spec['footprint'])) for p in ends])]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CONTACTOR_G1_COMPLETE',json.dumps(metrics))
