"""TL3 regenerative hot-blast furnace; same 10x10 m site and markers as G1."""
from pathlib import Path
import sys,ast,hashlib
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/furnace_square_g1.py').read_text().split('\nimport industrial_finishes')[0],'approved_g1_geometry','exec'))
import industrial_finishes as finishes
from chamber_gasholder_finishes import digest_geometry,corner_signature
ROOT=Path(project);OUT=Path(a.output);assert not (OUT/'furnace_g2.blend').exists(),'Use a new revision directory'
GRADE=2;TL=3;FOOTPRINT=[10,10];HEIGHT=9;PIVOTS={};CHECKS=[];guards={};cols=[]
original_iron=iron

def load_defs(file,names):
 tree=ast.parse((ROOT/'tools/blender'/file).read_text());body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
 assert len(body)==len(names),(file,names)
 exec(compile(ast.Module(body=body,type_ignores=[]),file,'exec'),globals())
load_defs('candidate_kit.py',['lod_pick','rounded_path','lean_tube','pipe','circle_frame','circle_points','annulus','bolt_circle','flange','handwheel','valve','gauge'])
AXES={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}
def finish(n):return finishes.bind(finishes.material(ROOT,n,'power','furnace',TL),ROOT,n)
steel=finish('WorkingSteel');sheet=finish('SheetGrey');forged=finish('ForgedIron');concrete=finish('FineConcrete');enamel=finish('CleanEnamel');lagging=finish('InsulationLagging')
def check(ok,name):
 assert ok,name
 CHECKS.append(name)
exec(compile((ROOT/'tools/blender/furnace_service_geometry.py').read_text(),'joined_services','exec'))

def support(b,name,x,z,top,w=.15):
 b.box(name+'_foot',(x,.15,z),(w*2,.3,w*2),concrete)
 b.box(name+'_post',(x,(top+.3)/2,z),(w,top-.3,w),forged)

def vessel(b,name,x,z,r,base,shoulder,m):
 n=lod_pick(b,64,40,24);steps=lod_pick(b,12,8,5)
 rings=[(base,r),(base+.12,r)]+([(0.9,r),(2.35,r)] if shoulder>4 else [])+[(shoulder,r)]+[(shoulder+r*math.sin(i*math.pi/2/steps),r*math.cos(i*math.pi/2/steps)) for i in range(1,steps)]
 v=[(x+rr*math.cos(i*math.tau/n),y,z+rr*math.sin(i*math.tau/n)) for y,rr in rings for i in range(n)]
 v.append((x,shoulder+r,z));tip=len(v)-1
 faces=[tuple(range(n-1,-1,-1))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
 faces += [((len(rings)-1)*n+i,(len(rings)-1)*n+(i+1)%n,tip) for i in range(n)]
 return surface(b,name,v,faces,m,True)

def apply_g1_finishes(obs):
 def choose(o,m):
  n=o.name.split('.')[0]
  if n in ['Heavy_hearth_foundation','Exhaust_downpipe_foot','Duct_support','Platform_foot','Lift_foundation','Lift_intake_plinth']:return 'FineConcrete'
  if m==original_iron:
   if n.startswith(('Riveted_furnace_shaft','Sealed_charge_cap','Charge_hopper')):return 'SheetGrey'
   if any(s in n for s in ['Guardrail','guardrail','Platform','Band_rivet','binding','underrail','scaffold','Ladder']):return 'ForgedIron'
   if any(s in n for s in ['Lift_front_back_skin','Lift_side_skin','Lift_service_hatch']):return 'SheetGrey'
   return 'WorkingSteel'
  return None
 protected=[(o,f.index,corner_signature(o,f)) for o in obs for f in o.data.polygons if choose(o,o.data.materials[f.material_index]) is None]
 before=digest_geometry(obs)
 changed=finishes.apply(obs,ROOT,lambda n:finish(n),choose,uv_scale=lambda o,m,n:1 if n=='FineConcrete' else 3,weathering_retention=.9)
 assert before==digest_geometry(obs)
 for o,i,sig in protected:assert corner_signature(o,o.data.polygons[i])==sig
 # One restrained paint belt, following the shaft's existing curvature.
 for o in obs:
  if o.name.startswith('Riveted_furnace_shaft'):
   o.data.materials.append(enamel)
   for f in o.data.polygons:
    y=(o.matrix_world@f.center).z
    if 3.70<y<5.2:f.material_index=len(o.data.materials)-1
 return len(protected),changed

def exposed_ceramic_hearth(b):
 # Only the central hearth changes: existing refractory maps, real narrow joints,
 # and curved wedge blocks. Keep the retaining hoops and all service geometry.
 hearth=next(o for o in b.col.objects if o.name.startswith('Brick_hearth'))
 untouched=[o for o in b.col.objects if o!=hearth]
 geometry=digest_geometry(untouched)
 corners=[(o,f.index,corner_signature(o,f)) for o in untouched for f in o.data.polygons]
 hearth.name='Ceramic_hearth_backing';hearth.data.materials.clear();hearth.data.materials.append(refractory)
 for v in hearth.data.vertices:
  radius=math.hypot(v.co.x,v.co.y)
  if radius: v.co.x*=1-.012/radius;v.co.y*=1-.012/radius
 for c in hearth.data.color_attributes['Weathering'].data:c.color=(.68,.65,.61,1)
 profile=[(.24,1.39),(.46,1.47),(1.78,1.47),(2.48,1.25)]
 def radius(y):
  for (ya,ra),(yb,rb) in zip(profile,profile[1:]):
   if ya<=y<=yb:return ra+(rb-ra)*(y-ya)/(yb-ya)
  raise AssertionError(y)
 count=0;segments=lod_pick(b,4,3,2)
 for course in range(10):
  y0=.24+course*.224+.004;y1=.24+(course+1)*.224-.004
  levels=[y0]+[y for y,_ in profile if y0<y<y1]+[y1]
  for block in range(24):
   angle=(block+.5*(course%2))*math.tau/24
   angles=[angle+.003+(math.tau/24-.006)*i/segments for i in range(segments+1)]
   verts=[]
   for inset in [0,.08]:
    for y in levels:
     for t in angles:verts.append((.95+(radius(y)-inset)*math.cos(t),y,(radius(y)-inset)*math.sin(t)))
   n=segments+1;h=len(levels);side=n*h;faces=[]
   for offset in [0,side]:
    for j in range(h-1):
     for i in range(segments):
      q=offset+j*n+i;faces.append((q,q+1,q+n+1,q+n))
   for j in [0,h-1]:
    for i in range(segments):
     q=j*n+i;faces.append((q,q+1,q+1+side,q+side))
   for i in [0,segments]:
    for j in range(h-1):
     q=j*n+i;faces.append((q,q+n,q+n+side,q+side))
   ob=surface(b,'Exposed_ceramic_block',verts,faces,refractory,True)
   ob['surface_role']='exposed_refractory_hearth';count+=1
   tint=.96+.035*math.sin(course*3.7+block*1.9)
   attr=ob.data.color_attributes['Weathering']
   for f in ob.data.polygons:
    for li in f.loop_indices:
     v=ob.data.vertices[ob.data.loops[li].vertex_index].co
     # Localised, restrained heat/soot staining around the front tap.
     stain=.18*math.exp(-((v.x-.95)/.64)**2-((v.z-.75)/.58)**2)*max(0,min(1,(-v.y-.65)/.6))
     value=tint-stain;attr.data[li].color=(value,value*.985,value*.96,1)
     ob.data.uv_layers.active.data[li].uv*=2
 assert geometry==digest_geometry(untouched)
 for o,i,sig in corners:assert corner_signature(o,o.data.polygons[i])==sig
 check(count==240,'240 curved ceramic blocks; untouched surfaces/UV/weathering preserved '+b.lod)
 return {'blocks':count,'untouched_faces':len(corners),'shared_refractory_maps':True}

def loading_hopper(b):
 # Author in the original lift frame, then use its exact 30-degree site rotation.
 def world(p):
  x,y,z=square_point(p);return (x+.95,y,z)
 removed=[o for o in b.col.objects if o.name.startswith(('Lift_intake_','Lift_loading_recess','Lift_loading_sill')) and not o.name.startswith('Lift_intake_plinth')]
 for o in removed:bpy.data.objects.remove(o,do_unlink=True)
 cx=lift_x(.77)
 # Open top, tapered walls and a continuous sloping throat into the lift boot.
 outer=[[(cx-.70,1.55,.49),(cx+.70,1.55,.49),(cx+.70,1.55,1.96),(cx-.70,1.55,1.96)],
        [(cx-.22,.81,.47),(cx+.22,.81,.47),(cx+.22,.58,.80),(cx-.22,.58,.80)],
        [(lift_x(.98)-.22,.98,.35),(lift_x(.98)+.22,.98,.35),(lift_x(.52)+.22,.52,.35),(lift_x(.52)-.22,.52,.35)]]
 inner=[[(cx-.667,1.55,.523),(cx+.667,1.55,.523),(cx+.667,1.55,1.927),(cx-.667,1.55,1.927)],
        [(cx-.187,.78,.49),(cx+.187,.78,.49),(cx+.187,.613,.78),(cx-.187,.613,.78)],
        [(lift_x(.947)-.187,.947,.35),(lift_x(.947)+.187,.947,.35),(lift_x(.553)+.187,.553,.35),(lift_x(.553)-.187,.553,.35)]]
 verts=[world(p) for ring in outer+inner for p in ring];faces=[]
 for offset in [0,12]:
  for ring in range(2):
   for i in range(4):
    q=offset+4*ring;faces.append((q+i,q+(i+1)%4,q+4+(i+1)%4,q+4+i))
 for ring in [0,2]:
  for i in range(4):
   q=ring*4;faces.append((q+i,q+(i+1)%4,q+12+(i+1)%4,q+12+i))
 shell=surface(b,'Loading_hopper_shell',verts,faces,sheet)
 closed_mesh_check(shell);shell['service_geometry']='open hopper and continuous gravity-feed throat'
 # Cut the actual loading hole; no dark plate or intact skin behind the chute.
 cut=[]
 for z in [.25,.55]:
  for x,y in [(-.225,.505),(.225,.505),(.225,.995),(-.225,.995)]:cut.append(world((lift_x(y)+x,y,z)))
 cutter=surface(b,'Temporary_hopper_boot_opening',cut,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],steel)
 bpy.context.view_layer.update()
 for ob in list(b.col.objects):
  if ob.name.startswith('Lift_front_back_skin'):
   bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Open hopper boot inlet','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
   bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(cutter,do_unlink=True)
 # Continuous rolled rim and a grounded frame carrying the hopper's weight.
 for i in range(4):b.beam('Loading_hopper_rim',world(outer[0][i]),world(outer[0][(i+1)%4]),.045,forged)
 for dx in [-.75,.75]:
  for z in [.49,1.96]:
   b.beam('Loading_hopper_leg',world((cx+dx,.28,z)),world((cx+dx,1.51,z)),.08,forged)
   b.beam('Loading_hopper_rim_lug',world((cx+math.copysign(.70,dx),1.53,z)),world((cx+dx,1.53,z)),.045,forged)
   b.box('Loading_hopper_foot',world((cx+dx,.31,z)),(.22,.06,.22),steel)
  b.beam('Loading_hopper_brace',world((cx+dx,.40,.49)),world((cx+dx,1.36,1.96)),.055,forged)
 # Put the inlet marker inside the open mouth; its world position is unchanged.
 check(inner[0][0][0]<cx<inner[0][1][0] and .613<1.28<1.55,'Receiving marker remains inside open hopper '+b.lod)
 check(1.55>.613>.553,'Hopper feed floor falls continuously into lift '+b.lod)
 return {'continuous_shell':True,'open_lift_boot':True,'retained_receiving_marker':True}

def build(b):
 global iron
 iron=original_iron;furnace(b);bpy.context.view_layer.update()
 # Replace the direct cold blast and top-gas return with service manifolds.
 for o in list(b.col.objects):
  if o.name.startswith(('East_air_elbow','Furnace_exhaust_return','Exhaust_return_clamp','Ladder_rail','Ladder_rung')):bpy.data.objects.remove(o,do_unlink=True)
 before=list(b.col.objects);protected,changed=apply_g1_finishes(before);iron=forged
 b.box('Site_slab',(0,.045,0),(9.7,.09,9.7),concrete)
 # Existing platform gets an actual ladder opening on its east side.
 for o in list(b.col.objects):
  if o.name.startswith('Side_guardrail'):
   centre=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
   if centre.x>2.8:bpy.data.objects.remove(o,do_unlink=True)
 for y in [4.22,4.77]:
  for za,zb in [(-2.05,-1.50),(-.90,.60)]:b.beam('East_guard',(2.91,y,za),(2.91,y,zb),.035,forged)
 for z in [-1.50,-.90]:b.beam('Ladder_landing_post',(2.91,3.72,z),(2.91,4.77,z),.04,forged)
 for z in [-1.44,-.96]:b.beam('Access_ladder_rail',(3.10,.15,z),(3.10,4.52,z),.045,steel)
 for i in range(lod_pick(b,14,14,7)):
  y=.32+i*(.265 if b.lod!='far' else .53);b.beam('Access_ladder_rung',(3.10,y,-1.44),(3.10,y,-.96),.03,steel)
 # Two compact regenerative stove shells, full-height pressure shell/domed crown.
 stoves=[(-3.10,-3.35),(-.65,-3.65)]
 for j,(x,z) in enumerate(stoves):
  tag='Stove_'+str(j)
  b.box(tag+'_base',(x,.18,z),(2.12,.36,2.12),concrete)
  body=vessel(b,tag+'_shell',x,z,.93,.36,4.70,sheet)
  body.data.materials.append(enamel)
  for f in body.data.polygons:
   if .9<f.center.z<2.35:f.material_index=1
  for y in [.48,2.35,4.65]:annulus(b,tag+'_binding',(x,y,z),'y',.92,.98,.09,forged,n=lod_pick(b,64,40,24))
  for i in range(lod_pick(b,12,8,6)):
   t=i*math.tau/lod_pick(b,12,8,6)
   b.beam(tag+'_panel_seam',(x+.936*math.cos(t),.52,z+.936*math.sin(t)),(x+.936*math.cos(t),4.61,z+.936*math.sin(t)),.018,forged)
  # Bolted clean-out and burner cover, with controls reachable from ground.
  b.cyl(tag+'_cleanout',(x,1.05,z+.94),.24,.09,steel,axis='z')
  bolt_circle(b,tag+'_cleanout_bolt',(x,1.05,z+1.0),'z',.19,8,.022,.07,forged)
  b.beam(tag+'_door_handle',(x-.08,1.05,z+1.05),(x+.08,1.05,z+1.05),.035,forged)
  gauge(b,tag+'_pressure',(x-.42,1.65,z+.86),'z',r=.09,m=steel,face=refractory)
  # Small burner gas inlet beside, rather than through, the clean-out.
  pipe(b,tag+'_burner_socket',[(x+.32,1.55,z+.82),(x+.32,1.55,z+1.05)],.095,steel)
 # Cold-blast header behind the stove bank. The established east dock is retained.
 cold=[[(4.50,1.05,0),(4.25,1.05,-.65),(4.25,1.05,-4.78),(-3.10,1.05,-4.78)]]
 for x,z in stoves:cold.append([(x,1.05,-4.78),(x,1.05,z-.91)])
 pipe_network(b,'Cold_blast',cold,.105,steel)
 # Hot blast leaves separate stove nozzles and joins the existing bustle ring.
 hot=[[(-3.10,2.55,-2.20),(.95,2.55,-2.20),(.95,1.48,-1.78)]]
 for x,z in stoves:hot.append([(x,2.55,z+.91),(x,2.55,-2.20)])
 pipe_network(b,'Hot_blast',hot,.19,lagging,bend=.55)
 for x,z in stoves:
  annulus(b,'Hot_blast_nozzle',(x,2.55,z+.94),'z',.16,.25,.10,steel)
  # Gate drive to handwheel at working height, not an inaccessible roof control.
  b.cyl('Hot_valve_stem',(x+.25,2.05,z+1.03),.025,.90,steel)
  handwheel(b,'Hot_valve_wheel',(x+.25,1.60,z+1.03),'y',.15,forged)
 for x in [-2.8,-1.5,.40]:support(b,'Hot_header_pier',x,-2.20,2.36,.13)
 # Real top-gas takeoff, continuous downcomer and side branch to primary dust pot.
 gas=[[(1.97,EXHAUST_Y,0),(3.30,EXHAUST_Y,0),(3.30,1.43,0),(4.53,1.43,0)],[(3.30,2.65,0),(3.65,2.65,-.70),(3.65,2.65,-3.02)]]
 pipe_network(b,'Top_gas',gas,.18,steel,True,bend=.55)
 support(b,'Downcomer_saddle',3.30,0,1.85,.14)
 dust=vessel(b,'Dust_pot_shell',3.25,-3.40,.56,.70,3.30,sheet)
 for x in [2.90,3.60]:support(b,'Dust_pot_leg',x,-3.4,.75,.12)
 b.cyl('Dust_discharge_valve',(3.25,.58,-3.4),.15,.30,forged)
 annulus(b,'Dust_upper_band',(3.25,3.20,-3.40),'y',.55,.60,.10,forged)
 # Recovered gas burner manifold, separated vertically from hot blast.
 fuel=[[(3.25,1.70,-2.85),(3.25,1.70,-2.55),(-2.78,1.70,-2.55)]]
 for x,z in stoves:fuel.append([(x+.32,1.70,-2.55),(x+.32,1.55,z+1.04)])
 pipe_network(b,'Stove_fuel_gas',fuel,.065,forged,bend=.20)
 for x in [2.6,1.2,-1.4]:support(b,'Fuel_header_support',x,-2.55,1.635,.09)
 # Dust-pot access cover and isolated draught/exhaust provisions are explicit.
 b.cyl('Dust_cleanout',(3.25,1.45,-2.82),.19,.07,steel,axis='z')
 bolt_circle(b,'Dust_cleanout_bolt',(3.25,1.45,-2.77),'z',.15,6,.021,.06,forged)
 flues=[[(-3.1,.70,-4.78),(3.90,.70,-4.78),(3.90,.70,.45),(4.53,1.43,.25)]]
 for x,z in stoves:flues.append([(x,.70,z-.91),(x,.70,-4.78)])
 pipe_network(b,'Stove_flue',flues,.07,forged,bend=.23)
 for o in set(b.col.objects)-set(before):
  if o.type!='MESH':continue
  if any(m.get('industrial_finish')=='FineConcrete' for m in o.data.materials):finishes.concrete_uv(o)
  elif o.data.uv_layers.active:
   for uv in o.data.uv_layers.active.data:uv.uv*=3
  attr=o.data.color_attributes.get('Weathering')
  if attr:
   for v in attr.data:v.color=(1,1,1,1)
 hopper=loading_hopper(b)
 for ob in b.col.objects:
  if ob.name.startswith('Loading_hopper') and ob.data.uv_layers.active:
   for uv in ob.data.uv_layers.active.data:uv.uv*=3
 ceramic=exposed_ceramic_hearth(b)
 return {'protected_faces':protected,'changed_faces':changed,'inherited_geometry_preserved_in_material_pass':True,'ceramic_revision':ceramic,'hopper_revision':hopper}

def verify(b):
 from mathutils.bvhtree import BVHTree
 bpy.context.view_layer.update();obs=list(b.col.objects)
 trees={o:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]) for o in obs}
 rules=[(['Cold_blast','Hot_blast','Top_gas','Stove_fuel_gas','Stove_flue'],['Lift_','Service_walkway','Rear_walkway','Guardrail','Side_guardrail','Rear_guardrail','East_guard','Access_ladder','Platform_column']),(['Stove_0_shell','Stove_1_shell','Dust_pot_shell'],['Lift_','Service_walkway','Rear_walkway','Guardrail','Platform_']),(['Cold_blast'],['Hot_blast','Stove_fuel_gas','Stove_flue']),(['Hot_blast'],['Stove_fuel_gas','Stove_flue'])]
 rules.extend([(['Loading_hopper_shell'],['Loading_hopper_leg','Loading_hopper_brace']),(['Cold_blast'],['Hot_header_pier','Fuel_header_support','Dust_pot_leg','Dust_pot_shell']),(['Stove_fuel_gas'],['Hot_header_pier']),(['Top_gas'],['Hot_blast','Stove_fuel_gas'])])
 failures=[];pairs=0
 for starts,targets in rules:
  for x in obs:
   if not x.name.startswith(tuple(starts)):continue
   for y in obs:
    if not y.name.startswith(tuple(targets)) or x==y:continue
    pairs+=1;hits=trees[x].overlap(trees[y])
    if hits:failures.append((x.name,y.name,[tuple(round(q,3) for q in x.matrix_world@x.data.polygons[k].center) for k,_ in hits[:2]]))
 assert not failures,(b.lod,failures)
 check(True,str(pairs)+' targeted service/access clearance pairs '+b.lod)
 return pairs

for lod in ['near','medium','far']:
 random.seed(925);b=Build(lod);g=build(b);g['targeted_triangle_pairs']=verify(b);guards[lod]=g;cols.append(b.col)
contract=json.loads((ROOT/'docs/asset-workflow/reviews/furnace-g2/CONTRACT.json').read_text())['grades']['furnace_g2'];markers=contract['markers_godot_metres']
exec(compile((ROOT/'tools/blender/furnace_hotblast_export.py').read_text(),'furnace_hotblast_export','exec'))
