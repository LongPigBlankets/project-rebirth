"""TL5 Advanced Workshop: new shell/plant/automation on G3's fixed mounting chassis.
Uses an explicitly hashed, editable G3 source; never mutates or installs prior grades.
"""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
import industrial_finishes as finishes
import curved_shapes
from workshop_mesh import Build
from contract_checks import anchors
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/workshop-g4/scoped-contract.json').read_text());contract=spec['contract'];source=root/spec['base_source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'],'G3 base differs from reviewed source'
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_viewport=False;c.hide_render=False
mats={n:finishes.bind(finishes.material(root,n,'workshop','workshops',5),root,n) for n in ['FineConcrete','SheetGrey','SatinSteel','DarkAlloy','WorkingSteel','CleanEnamel']}
concrete=mats['FineConcrete'];sheet=mats['SheetGrey'];steel=mats['SatinSteel'];dark=mats['DarkAlloy'];working=mats['WorkingSteel'];enamel=finishes.bind(finishes.material(root,'NeutralEnamel','workshop','workshops',5),root,'CleanEnamel')
orange=bpy.data.materials['Workshop_BlueShell'];glass=bpy.data.materials['Workshop_Monitor_Glass'];black=bpy.data.materials['Workshop_CableBlack'];yellow=bpy.data.materials['Workshop_SafetyYellow']

def coords(ob):return [(p.x,p.z,-p.y) for p in (ob.matrix_world@v.co for v in ob.data.vertices)]
def bounds(ob):
 pts=coords(ob);return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
def overlaps(lo,hi,a,b):return all(min(hi[i],b[i])-max(lo[i],a[i])>.003 for i in range(3))
def retained_surfaces(objects):
 return hashlib.sha256(json.dumps([(o.name,[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in objects]).encode()).hexdigest()
def signature(objects):return hashlib.sha256(json.dumps([(o.name,coords(o),[list(p.vertices) for p in o.data.polygons]) for o in objects],sort_keys=True).encode()).hexdigest()

def arch(b,name,cx,y,z0,z1,rx,ry,m):
 """Continuous solid half-elliptical rooflight; no faceted boxes along its arc."""
 n=curved_shapes.segments(max(rx,ry),b.lod,minimum=12,span=math.pi)
 verts=[]
 for z in [z0,z1]:
  for inward in [0,.025]:
   for i in range(n+1):
    t=math.pi*i/n;verts.append((cx+(rx-inward)*math.cos(t),y+(ry-inward)*math.sin(t),z))
 k=n+1;faces=[]
 for i in range(n):
  faces +=[(i,i+1,2*k+i+1,2*k+i),(k+i,3*k+i,3*k+i+1,k+i+1),(i,k+i,k+i+1,i+1),(2*k+i,2*k+i+1,3*k+i+1,3*k+i)]
 for i in [0,n]:faces.append((i,2*k+i,3*k+i,k+i))
 ob=b.mesh(name,verts,faces,m);curved_shapes.smooth(ob);return ob

def ring(b,name,center,inner,outer,height,m):
 n=curved_shapes.segments(outer,b.lod);verts=[]
 for y in [-height/2,height/2]:
  for r in [inner,outer]:
   verts +=[(center[0]+r*math.cos(i*math.tau/n),center[1]+y,center[2]+r*math.sin(i*math.tau/n)) for i in range(n)]
 faces=[]
 for i in range(n):
  j=(i+1)%n;faces.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i)])
 ob=b.mesh(name,verts,faces,m);curved_shapes.smooth(ob);return ob

roof_holes=[(-2.92,-1.08,-3.25,2.65),(1.08,2.92,-3.25,2.65),(-.32,.32,-3.70,-3.13)]
def build(lod):
 random.seed(709154);col=bpy.data.collections['modern_workshop_'+lod+'_editable'];col.name='advanced_workshop_g4_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
 retained=[o for o in col.objects if o.name.startswith(('Concrete_raft','Stanchion_pad','Column_','Anchor_nut','Runway_','Crane_rail','Door_jamb','Door_lintel','Door_threshold','Room_coupling','Coupling_bolt'))];before=signature(retained);surface_before=retained_surfaces(retained)
 machinery=('Lathe_','Drill_','Workstation_','Assembly_bench','Drawer_','Electric_control','Control_','Service_conduit','Machine_conduit')
 for ob in list(col.objects):
  if ob.get('assembly') in ['Roof','CraneLongTravel','CraneCrabAndHoist','GateLeaves'] or ob.name.startswith(machinery+('Masonry_brick','Masonry_panel','Panel_stiffener','Wall_profile_rib','Gate_track')):bpy.data.objects.remove(ob,do_unlink=True);continue
  if ob.name.startswith(('Masonry_mortar','High_cladding','Continuous_header','Gate_pier','Removable_panel')):
   ob.data.materials.clear();ob.data.materials.append(enamel)
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 # Clean modular panel joints and pillar accents, placed between attachment bays.
 for side in [-1,1]:
  for z in [-3.50,0,3.50]:
   B('Column_extension',(side*3.43,5.43,z),(.36,.24,.36),steel)
   B('External_orange_spine',(side*3.86,3.30,z),(.065,3.98,.13),orange)
  for z in [-.52,.52]:B('Panel_joint',(side*3.846,1.36,z),(.006,2.08,.012),dark)
 for x in [-.52,.52]:B('North_panel_joint',(x,1.36,-3.846),(.012,2.08,.006),dark)
 # Improved room docking cassettes keep the same openings and removal groups.
 for socket in contract['sockets']:
  north=socket['id'].startswith('north');side=-1 if socket['id'].startswith('west') else 1
  def P(u,y,d=0):return (socket['position'][0]+u,y,-3.72+d) if north else(side*(3.72-d),y,socket['position'][2]+u)
  def S(w,h,t):return(w,h,t) if north else(t,h,w)
  b.group=socket['cover_group']
  B('Dock_panel_recess',P(0,1.48,-.07),S(1.24,1.62,.015),enamel)
  b.group='Static'
  B('Dock_identification_strip',P(0,2.60,-.13),S(1.24,.10,.018),orange)
  if lod!='far':
   for u in [-.87,.87]:B('Dock_quarterturn_latch',P(u,1.25,-.09),S(.035,.19,.022),dark)
 b.group='Static'
 # Coiled slatted shutter, with enough roll volume for a full-height door.
 # The roll is inside the header and supported from the existing jambs.
 for x in [-2.11,2.11]:
  B('Shutter_vertical_track',(x,2.40,3.67),(.08,4.12,.09),dark)
  B('Shutter_bearing_bracket',(x,4.74,3.47),(.15,.18,.46),steel)
  b.cyl('Shutter_bearing',(x,4.79,3.33),.09,.14,working,axis='x')
 b.group='GateLeaves'
 b.cyl('Coiled_shutter',(0,4.79,3.33),.24,4.08,enamel,axis='x')
 b.group='Static'
 # Roof deck is genuinely cut around glazing and a north-wall ventilation riser.
 b.group='Roof'
 for side in [-1,1]:
  B('Sealed_eaves_infill',(side*3.72,5.40,0),(.12,.34,7.44),enamel)
  B('Sealed_gable_infill',(0,5.40,side*3.72),(7.44,.34,.12),enamel)
 for z in [0,3.50]:B('Roof_tie',(0,5.48,z),(7.04,.16,.20),steel)
 for side in [-1,1]:
  B('Roof_tie',(side*1.985,5.48,-3.50),(3.07,.16,.20),steel)
  B('Riser_opening_trimmer',(side*.45,5.48,-1.75),(.16,.16,3.50),steel)
 for x in [-3.90,3.90]:B('Roof_edge',(x,5.68,0),(.16,.24,7.92),enamel)
 for z in [-3.90,3.90]:B('Roof_edge',(0,5.68,z),(7.68,.24,.16),enamel)
 xs=sorted(set([-3.9,3.9]+[v for h in roof_holes for v in h[:2]]));zs=sorted(set([-3.9,3.9]+[v for h in roof_holes for v in h[2:]]))
 for xa,xb in zip(xs,xs[1:]):
  for za,zb in zip(zs,zs[1:]):
   cx,cz=(xa+xb)/2,(za+zb)/2
   if any(x0<cx<x1 and z0<cz<z1 for x0,x1,z0,z1 in roof_holes):continue
   B('Roof_deck',(cx,5.65,cz),(xb-xa,.16,zb-za),sheet)
 for cx in [-2,2]:
  for x in [cx-.94,cx+.94]:B('Rooflight_curb',(x,5.79,-.30),(.06,.26,5.96),dark)
  for z in [-3.25,2.65]:B('Rooflight_end_curb',(cx,5.79,z),(1.84,.26,.06),dark)
  arch(b,'Vaulted_rooflight',cx,5.91,-3.23,2.63,.92,.56,glass)
  for z in [-3.24,-1.28,.68,2.64]:arch(b,'Rooflight_rib',cx,5.91,z-.025,z+.025,.94,.58,steel)
  # Vertical end glazing seals the vault; the arc matches the curved surface.
  for z in [-3.235,2.635]:
   n=curved_shapes.segments(.92,lod,minimum=12,span=math.pi)
   profile=[(cx+.92*math.cos(i*math.pi/n),5.91+.56*math.sin(i*math.pi/n),z) for i in range(n+1)]
   # End panes use double-sided thickness instead of relying on backface rendering.
   verts=profile+[(x,y,zz+.012) for x,y,zz in profile];k=len(profile)
   b.mesh('Vault_end_glass',verts,[tuple(range(k-1,-1,-1)),tuple(range(k,k*2))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],glass)
 # Central air handler sits on pads directly over central roof/structural members.
 for x in [-.64,.64]:
  for z in [-2.65,.25]:B('Ventilation_plant_foot',(x,5.84,z),(.17,.22,.24),dark)
 B('Ventilation_base',(0,5.97,-1.20),(1.60,.08,3.30),steel)
 B('Air_handler_casing',(0,6.33,-1.20),(1.56,.64,3.28),enamel)
 for x in [-.79,.79]:
  B('Air_handler_access_panel',(x,6.30,-.90),(.025,.42,1.30),sheet)
  if lod!='far':
   for i in range(8):B('Intake_louvre',(x,6.12+i*.051,-2.25),(.03,.018,.82),dark)
 for z in [-2.05,-.35]:
  ring(b,'Fan_housing',(0,6.72,z),.35,.41,.15,steel)
  b.cyl('Fan_motor_hub',(0,6.70,z),.11,.08,dark)
  count=6 if lod!='far' else 4
  for i in range(count):
   theta=i*math.tau/count;u=Vector((math.cos(theta),0,math.sin(theta)));v=Vector((-math.sin(theta),0,math.cos(theta)))
   verts=[tuple(Vector((0,6.69,z))+u*r+v*t+Vector((0,h,0))) for r,t,h in [(.10,-.04,0),(.33,-.10,0),(.33,.06,.045),(.10,.04,.045)]]
   b.mesh('Fan_blade',verts,[(0,1,2,3),(3,2,1,0)],dark)
  if lod!='far':
   for dx in [-.24,-.12,0,.12,.24]:
    length=2*math.sqrt(.35**2-dx**2);B('Fan_guard',(dx,6.80,z),(.012,.012,length),steel)
 # Rectangular extract duct runs to an actual roof opening on the north wall.
 for x in [-.27,.27]:B('Riser_wall',(x,4.84,-3.42),(.025,2.82,.54),sheet)
 for z in [-3.68,-3.16]:B('Riser_wall',(0,4.84,z),(.52,2.82,.025),sheet)
 B('Duct_crown',(0,6.265,-3.15),(.565,.03,1.08),sheet)
 for x in [-.27,.27]:B('Duct_cheek',(x,6.05,-3.10),(.025,.43,1.0),sheet)
 B('Duct_floor',(0,5.84,-2.99),(.565,.03,.78),sheet)
 B('Riser_return_grille',(0,3.48,-3.14),(.48,.16,.025),dark)
 # The riser gets a curb on four sides of its roof penetration, leaving it open.
 for x in [-.335,.335]:B('Riser_flashing',(x,5.76,-3.415),(.06,.06,.66),sheet)
 for z in [-3.73,-3.10]:B('Riser_flashing',(0,5.76,z),(.61,.06,.06),sheet)
 # Drainage outlets and clipped pipe supports terminate beside the foundation.
 for side in [-1,1]:
  B('Roof_gutter',(side*3.87,5.58,0),(.12,.08,7.55),dark)
  for z in [-3.60,3.55]:
   b.cyl('Roof_downpipe',(side*3.91,2.955,z),.045,5.29,sheet)
   for y in [1,3.75]:b.beam('Downpipe_clip',(side*3.72,y,z),(side*3.94,y,z),.03,dark)
 # Twin girder bridge and rigid servo Z ram replace the manual hook.
 b.group='GantryTravel'
 for z in [-.4,.4]:
  B('Gantry_box_girder',(0,4.86,z),(6.26,.26,.22),steel)
  for y in [4.72,5.0]:B('Gantry_flange',(0,y,z),(6.38,.035,.34),steel)
  B('Gantry_linear_rail',(0,5.025,z),(5.84,.025,.065),working)
 for x in [-3.12,3.12]:
  B('Gantry_endcarriage',(x,4.97,0),(.26,.12,1.30),dark)
  for z in [-.55,.55]:b.cyl('Gantry_runway_wheel',(x,4.81,z),.09,.15,working,axis='x')
  B('Travel_motor',(x,4.93,.79),(.23,.23,.27),orange)
 b.group='GantryCarriage'
 B('Servo_cross_slide',(0,5.215,0),(.82,.10,1.13),enamel)
 for x in [-.25,.25]:
  for z in [-.4,.4]:b.cyl('Carriage_wheel',(x,5.102,z),.065,.10,working,axis='z')
 B('Vertical_ram_sleeve',(0,4.35,0),(.40,1.60,.38),orange)
 B('Rigid_Z_ram',(0,3.14,0),(.23,1.0,.22),working)
 B('Gripper_body',(0,2.64,0),(.48,.18,.29),dark)
 for x in [-.18,.18]:B('Gripper_jaw',(x,2.43,0),(.07,.30,.21),working)
 b.group='Static'
 # Supported work fixture below the handler; central entry approach stays empty.
 B('Fixture_base',(0,.46,0),(1.05,.32,1.14),dark)
 for x in [-.39,.39]:B('Fixture_pedestal',(x,.89,0),(.22,.58,.82),enamel)
 B('Fixture_table',(0,1.24,0),(1.09,.12,1.14),working)
 b.cyl('Fixture_rotary_table',(0,1.34,0),.36,.08,working)
 # Compact machining cell on the west, with a real shell surrounding its tooling.
 B('CNC_machine_base',(-1.72,.54,-.25),(1.76,.48,2.22),dark)
 for x in [-2.55,-.89]:B('CNC_sidewall',(x,1.79,-.25),(.10,2.02,2.22),enamel)
 B('CNC_rearwall',(-1.72,1.79,-1.31),(1.56,2.02,.10),enamel)
 B('CNC_topcap',(-1.72,2.85,-.25),(1.76,.12,2.22),enamel)
 B('CNC_worktable',(-1.72,1.03,-.20),(1.20,.12,1.12),working)
 B('CNC_Z_column',(-1.72,1.79,-.89),(.37,1.45,.30),steel)
 B('CNC_spindle_head',(-1.72,2.03,-.60),(.46,.48,.47),orange)
 b.cyl('CNC_spindle',(-1.72,1.70,-.48),.065,.18,working)
 # Front guard is closed for the standard view and removable only in inspection.
 b.group='MachineGuard'
 B('CNC_door_panel',(-1.72,1.02,.91),(1.56,.48,.055),enamel)
 B('CNC_guard_window',(-1.72,1.97,.91),(1.50,1.40,.03),glass)
 for x in [-2.49,-.95]:B('CNC_guard_frame',(x,1.97,.94),(.045,1.47,.04),dark)
 B('CNC_door_handle',(-1.07,1.64,.99),(.03,.32,.04),dark)
 b.group='Static'
 # Operator controls remain outside the guard, below shoulder height.
 B('HMI_pedestal',(-.69,.83,1.05),(.17,1.06,.17),steel)
 B('HMI_case',(-.69,1.50,1.05),(.48,.38,.17),enamel)
 B('HMI_screen',(-.69,1.54,1.145),(.34,.22,.02),glass)
 # East metrology/assembly station: braced base and bridge probe, no unsupported block.
 B('Metrology_base',(1.77,.55,-.22),(1.55,.50,1.94),dark)
 B('Metrology_cabinet',(1.77,1.02,-.22),(1.41,.44,1.80),enamel)
 B('Metrology_table',(1.77,1.30,-.22),(1.62,.12,1.96),working)
 for x in [1.10,2.44]:
  B('Measuring_bridge_foot',(x,1.40,-.55),(.22,.10,.68),steel)
  B('Measuring_upright',(x,1.95,-.55),(.16,1.0,.19),enamel)
 B('Measuring_crosshead',(1.77,2.48,-.55),(1.50,.18,.24),enamel)
 B('Probe_carriage',(1.68,2.32,-.43),(.25,.28,.22),dark)
 b.cyl('Measuring_probe',(1.68,1.91,-.41),.022,.54,working)
 b.cyl('Probe_tip',(1.68,1.63,-.41),.033,.04,working)
 if lod!='far':
  for z in [-.95,-.62,-.29,.04,.37,.70]:B('Metrology_drawer_joint',(1.77,.94,z),(1.33,.012,.018),dark)
  for x in [1.14,2.40]:B('Precision_rail',(x,1.39,-.22),(.045,.04,1.64),working)
 # Utility cabinet in the north central pier avoids both new room passages.
 B('Utility_cabinet',(0,1.32,-3.31),(1.14,1.94,.46),enamel)
 B('Utility_door',(0,1.32,-3.065),(1.02,1.79,.025),sheet)
 B('Utility_handle',(.39,1.34,-3.04),(.03,.24,.03),dark)
 bpy.context.view_layer.update();assert signature(retained)==before,'G3 mounting structure changed';assert retained_surfaces(retained)==surface_before,'G3 retained UVs/weathering/materials changed'
 return b,{'retained_geometry_sha256':before,'retained_objects':len(retained),'geometry_preserved':True,'retained_surface_sha256':surface_before,'retained_uv_weathering_preserved':True}

def check(b):
 failures=[];count=0
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1
  if min(lo[0],lo[2])< -4.001 or max(hi[0],hi[2])>4.001 or lo[1]<-.001 or hi[1]>contract['height_max']:failures.append(ob.name+' exceeds envelope')
  if ob.get('assembly','').startswith('BayCover_'):continue
  for s in contract['sockets']:
   if s['id'].startswith('north'):a=[s['position'][0]-.78,.315,-4];d=[s['position'][0]+.78,2.44,-2.70]
   else:
    side=s['position'][0];z=s['position'][2];a=[-4 if side<0 else 2.70,.315,z-.78];d=[-2.70 if side<0 else 4,2.44,z+.78]
   count+=1
   if overlaps(lo,hi,a,d):failures.append(ob.name+' blocks '+s['id'])
  count+=1
  if overlaps(lo,hi,[-.70,.315,1.55],[.70,2.45,3.99]):failures.append(ob.name+' blocks entrance')
  if ob.name.startswith('Roof_deck'):
   for x0,x1,z0,z1 in roof_holes:
    count+=1
    if overlaps(lo,hi,[x0,5.50,z0],[x1,5.90,z1]):failures.append(ob.name+' fills a roof aperture')
 gantry=[bounds(o)[1][1] for o in b.col.objects if o.get('assembly') in ['GantryTravel','GantryCarriage']]
 ties=[bounds(o)[0][1] for o in b.col.objects if o.name.startswith('Roof_tie')];gap=min(ties)-max(gantry);count+=1
 if gap<.10:failures.append('Gantry-to-roof clearance <0.10m')
 # Actual triangles: the ventilation riser must clear deck and supporting steel.
 from mathutils.bvhtree import BVHTree
 def tree(o):
  o.data.calc_loop_triangles();return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
 duct=[o for o in b.col.objects if o.name.startswith('Riser_wall')]
 roof=[o for o in b.col.objects if o.name.startswith(('Roof_deck','Roof_tie','Riser_opening_trimmer'))]
 for d in duct:
  dt=tree(d)
  for r in roof:
   count+=1
   if dt.overlap(tree(r)):failures.append(d.name+' intersects '+r.name)
 return {'checks':count,'failures':failures,'gantry_roof_clearance_m':round(gap,3)}
metrics={};checks={};guards={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,guards[lod]=build(lod);sources.append(b.col);checks[lod]=check(b);assert not checks[lod]['failures'],checks[lod]
 totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for source_ob in b.col.objects:
   if source_ob.get('assembly','Static')!=group:continue
   ob=source_ob.copy();ob.data=source_ob.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(contract,runtime)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'advanced_workshop_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('G4_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'advanced_workshop_g4.blend'))
for name,data in [('metrics',metrics),('retained-geometry',guards),('geometry-checks',{'passed':True,'lods':checks,'scope':'All LOD bounds, seven passages, roof apertures, static gantry clearance. No animated swept-motion certification.'})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('ADVANCED_WORKSHOP_BUILD_COMPLETE',json.dumps(metrics))
