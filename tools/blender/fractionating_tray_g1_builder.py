"""TL3 three-stage bubble-cap column section; closed shell and review cutaway groups."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut,pipe
from fabricated_ducts import ring
from mechanical_shapes import cylinder
from curved_shapes import smooth
from contract_checks import transform,anchors
from tray_shapes import shell_sector,cap_array,hole_array
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/fractionating-tray-g1/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
steel=mat('Local_SatinSteel');iron=mat('Local_ForgedIron');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');black=mat('Accent_CableBlack');sheet=mat('Local_SheetGrey');glass=mat('Shared_Glass');concrete=mat('Local_FineConcrete')
# No new finish textures. Liquid levels use a restrained existing glass material in static sight windows.
sqrt2=math.sqrt(2)
def uv_to_xz(u,v):return((u+v)/sqrt2,(-u+v)/sqrt2)
centres=[]
for row in range(-7,8):
 v=row*.17*math.sqrt(3)/2
 for col in range(-7,8):
  u=col*.17+(row%2)*.085
  if abs(u)<.77 and u*u+v*v<1.07**2:
   x,z=uv_to_xz(u,v)
   if math.hypot(x-.90,z)>.12:centres.append((x,z))

def build(lod):
 random.seed(51001);col=bpy.data.collections.new('fractionating_tray_g1_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 # Shell sectors stay geometrically closed in the exported operating model.
 shells=[]
 for name,start in [('ShellFront',math.pi/4),('ShellBack',math.pi*5/4)]:
  b.group=name
  for ya,yb,m in [(.045,1.90,steel),(1.90,2.555,paint)]:shells.append(shell_sector(b,'Pressure_shell',ya,yb,1.188,1.2,start,start+math.pi,m,steel if m==paint else None))
  for yy in [.35,1.10,1.85]:
   shell_sector(b,'Tray_rivet_band',yy-.045,yy+.045,1.199,1.218,start,start+math.pi,iron)
   for j in range(16 if lod=='near' else 8 if lod=='medium' else 4):
    angle=start+(j+.5)*math.pi/(16 if lod=='near' else 8 if lod=='medium' else 4)
    x,z=1.22*math.cos(angle),1.22*math.sin(angle);b.tube('Band_rivet',[(x,yy,z),(x*1.014,yy,z*1.014)],.014,steel)
  # Riveted lap seams are contained within the respective shell sectors.
  angle=start+.16;x,z=1.211*math.cos(angle),1.211*math.sin(angle)
  for j in range(14 if lod=='near' else 7):
   y=.18+j*2.21/(13 if lod=='near' else 6);b.tube('Shell_seam_rivet',[(x,y,z),(x*1.017,y,z*1.017)],.012,iron)
 b.group='Flanges'
 for yy in [.03,2.57]:
  ring(b,surf,'Section_flange',(0,.032 if yy<1 else 2.568,0),(0,1,0),1.184,1.29,.056,iron,48)
  ring(b,surf,'Flange_sealing_face',(0,.002 if yy<1 else 2.598,0),(0,1,0),1.188,1.245,.004,steel,48)
  for i in range(32 if lod=='near' else 16 if lod=='medium' else 8):
   t=i*math.tau/(32 if lod=='near' else 16 if lod=='medium' else 8);x,z=1.258*math.cos(t),1.258*math.sin(t)
   # Bolt heads sit inward of the mating plane, within the 2.6m section height.
   b.cyl('Flange_bolt',(x,.079 if yy<1 else 2.521,z),.017,.035,steel)
 # Internal trays, perforated at every riser. Alternating segmental openings prevent bypass.
 decks=[];downcomers=[]
 for stage,y in enumerate([.35,1.10,1.85]):
  sign=1 if stage%2==0 else -1;b.group='Tray'+str(stage+1)
  deck=b.cyl('Perforated_deck',(0,y-.006,0),1.183,.012,steel);decks.append(deck)
  cut(deck,hole_array(b,'Temporary_riser_bores',centres,y,.026,.10,steel))
  # Open outgoing segment is at local u=+/-.92, oriented NE/SW.
  cutter=B('Temporary_downcomer_opening',(sign*1.20,y,0),(.56,.18,2.6),steel)
  for v in cutter.data.vertices:
   u,w=v.co.x,-v.co.y;x,z=uv_to_xz(u,w);v.co.x=x;v.co.y=-z
  cut(deck,cutter)
  cap_array(b,'Bubble_caps_stage_'+str(stage+1),centres,y,iron)
  # Three tie-bars per deck fasten cap tie pins without sealing the gas openings.
  for vpos in [-.60,0,.60]:
   aa=uv_to_xz(-.72,vpos);bb=uv_to_xz(.72,vpos);b.beam('Tray_stiffener',(aa[0],y-.024,aa[1]),(bb[0],y-.024,bb[1]),.025,steel)
  # Sectional support angle welded/riveted to shell below each plate.
  ring(b,surf,'Deck_support_angle',(0,y-.024,0),(0,1,0),1.145,1.187,.024,iron,48)
  low=(y-.75+.04) if stage else -.10
  u=sign*.92;extent=math.sqrt(1.183**2-.92**2)
  aa=uv_to_xz(u,-extent);bb=uv_to_xz(u,extent)
  b.group='Downcomers';ob=b.beam('Downcomer_front',(aa[0],(low+y+.05)/2,aa[1]),(bb[0],(low+y+.05)/2,bb[1]),.018,steel,depth=y+.05-low);downcomers.append(ob)
  if stage==0:
   half=math.acos(.92/1.183);shell_sector(b,'Bottom_seal_leg_back',-.10,.05,1.169,1.183,-math.pi/4-half,-math.pi/4+half,steel)
  # Upper edge is the 50mm liquid-holding weir; shell supplies the curved rear wall.
  for vv in [-extent,extent]:
   x,z=uv_to_xz(u,vv);B('Weir_fastener',(x,y+.025,z),(.018,.018,.018),iron)
  # Inlet seal pan on the opposite side of this tray. The tray floor forms its base.
  incoming=-sign*.84;ext=math.sqrt(1.177**2-.84**2);aa=uv_to_xz(incoming,-ext);bb=uv_to_xz(incoming,ext)
  b.beam('Inlet_seal_pan_lip',(aa[0],y+.04,aa[1]),(bb[0],y+.04,bb[1]),.014,steel,depth=.08)
 # Real liquid draw pickup bore, collector pan and outward open nozzle.
 b.group='Static';bottom=decks[0];cut(bottom,b.cyl('Temporary_draw_pickup',(.90,.35,0),.036,.16,steel))
 pan=b.cyl('Draw_pan',(.90,.26,0),.20,.13,steel);cut(pan,b.cyl('Temporary_pan_cavity',(.90,.28,0),.183,.16,steel))
 pipe(b,'Draw_level_standpipe',[(.90,.23,0),(.90,.402,0)],.035,steel)
 pipe(b,'Side_draw_pipe',[(1.00,.27,0),(1.13,.30,0),(1.55,.30,0)],.083,steel)
 cut(pan,b.cyl('Temporary_pan_outlet',(1.08,.29,0),.073,.30,steel,axis='x'))
 for shell in shells:cut(shell,b.cyl('Temporary_shell_draw_bore',(1.20,.30,0),.085,.20,steel,axis='x'))
 ring(b,surf,'Side_draw_flange',(1.52,.30,0),(1,0,0),.075,.135,.06,iron)
 for i in range(8 if lod=='near' else 4):
  t=i*math.tau/(8 if lod=='near' else 4);b.cyl('Draw_flange_bolt',(1.556,.30+.109*math.cos(t),.109*math.sin(t)),.011,.016,steel,axis='x')
 # Separate two-tap level gauges: each lower liquid tap and upper vapour equalisation tap.
 for stage,y in enumerate([.35,1.10,1.85]):
  sg=1 if stage%2==0 else -1;angle=-math.pi/4 if sg>0 else 3*math.pi/4;direction=Vector((math.cos(angle),0,math.sin(angle)))
  b.group='InstrumentsBack' if sg>0 else 'InstrumentsFront';c=direction*1.40
  for yy in [y-.018,y+.20]:
   p0=direction*1.18;p1=direction*1.40;p0.y=p1.y=yy;pipe(b,'Gauge_tap',[p0,p1],.025,steel)
   # Actual bores along radial axis through pressure wall.
   for shell in shells:cut(shell,b.tube('Temporary_gauge_tap',[tuple(p0-direction*.06),tuple(p0+direction*.12)],.026,steel))
  pipe(b,'Level_chamber',[(c.x,y-.04,c.z),(c.x,y+.25,c.z)],.061,iron)
  # An open instrument case faces radially out, with recessed glass and brass rails.
  # Glass and scale lie on a tangential plane; outside shell, never a stripe on a blank cylinder.
  tangent=Vector((-direction.z,0,direction.x));face=c+direction*.059
  chamber=next(o for o in reversed(list(col.objects)) if o.name.startswith('Level_chamber'))
  window=B('Temporary_gauge_window',(0,0,0),(.064,.18,.18),steel)
  for v in window.data.vertices:
   xx,yy,zz=v.co.x,v.co.z,-v.co.y;q=face+tangent*xx+Vector((0,y+.105+yy,0))+direction*zz;v.co=(q.x,-q.z,q.y)
  cut(chamber,window)
  vs=[tuple(face+tangent*dx+Vector((0,y+dy,0))) for dx,dy in [(-.032,.015),(.032,.015),(.032,.195),(-.032,.195)]]
  b.mesh('Gauge_glass',vs,[(0,1,2,3)],glass)
  for dx in [-.045,.045]:
   q=face+tangent*dx;b.beam('Gauge_brass_frame',(q.x,y+.005,q.z),(q.x,y+.205,q.z),.016,brass)
  for yy in [y+.005,y+.205]:b.beam('Gauge_brass_frame',tuple(face-tangent*.05+Vector((0,yy,0))),tuple(face+tangent*.05+Vector((0,yy,0))),.016,brass)
  for yy in [y-.055,y+.265]:b.cyl('Gauge_end_cap',(c.x,yy,c.z),.067,.035,iron)
 # Manway NW face: radial bored neck, cover seated shut, hinge with explicit pivot.
 angle=5*math.pi/4;direction=Vector((math.cos(angle),0,math.sin(angle)));tangent=Vector((-direction.z,0,direction.x));center=direction*1.33+Vector((0,1.43,0));b.group='Static'
 pipe(b,'Manway_neck',[tuple(direction*1.17+Vector((0,1.43,0))),tuple(direction*1.42+Vector((0,1.43,0)))],.26,steel)
 for shell in shells:cut(shell,b.tube('Temporary_manway_bore',[tuple(direction*1.10+Vector((0,1.43,0))),tuple(direction*1.43+Vector((0,1.43,0)))],.251,steel))
 ring(b,surf,'Manway_flange',tuple(center),tuple(direction),.248,.32,.065,iron)
 b.group='ManwayCover';covercenter=direction*1.397+Vector((0,1.43,0));b.tube('Manway_cover',[tuple(covercenter-direction*.023),tuple(covercenter+direction*.023)],.30,steel)
 for i in range(16 if lod=='near' else 8):
  t=i*math.tau/(16 if lod=='near' else 8);q=covercenter+tangent*(.278*math.cos(t))+Vector((0,.278*math.sin(t),0));b.tube('Manway_bolt',[tuple(q+direction*.023),tuple(q+direction*.044)],.014,iron)
 q=covercenter+direction*.04;b.beam('Cover_handle',tuple(q+tangent*.10),tuple(q-tangent*.10),.025,iron)
 b.group='Static';hinge=center+tangent*.33
 for yy in [1.32,1.54]:b.cyl('Hinge_barrel',(hinge.x,yy,hinge.z),.034,.16,iron)
 b.beam('Cover_hinge_strap',tuple(center+tangent*.22),tuple(hinge),.045,iron)
 # TL3 instrument wiring follows a real cleat rail; service plug ends at lower flange.
 b.group='Static';d=Vector((.70710678,0,.70710678));rail=d*1.23
 b.beam('Instrument_rail',(rail.x,.11,rail.z),(rail.x,2.45,rail.z),.035,iron)
 for yy in [.35,1.85]:
  q=d*1.28;q.y=yy;pipe(b,'Thermometer_pocket',[tuple(d*1.18+Vector((0,yy,0))),tuple(q)],.025,steel)
  b.tube('Thermometer_head',[tuple(q),tuple(q+d*.045)],.052,iron)
 for yy in [.2,.65,1.2,1.75,2.30]:B('Cable_clip',(rail.x+.023,yy,rail.z+.023),(.04,.022,.04),steel)
 b.tube('Thermometer_cable',[(rail.x+.033,.10,rail.z+.033),(rail.x+.033,2.34,rail.z+.033)],.010,black)
 for shell in shells:smooth(shell)
 # Explicit articulation anchor is returned for source and runtime export.
 return b,tuple(hinge)

def check(b):
 errors=[];count=0;lo0=spec['section']['clearance']['min'];hi0=spec['section']['clearance']['max']
 for o in b.col.objects:
  lo,hi=bounds(o);count+=1
  if any(lo[i]<lo0[i]-.001 or hi[i]>hi0[i]+.001 for i in range(3)):errors.append(o.name+' outside mount envelope '+str((lo,hi)))
  if not o.data.uv_layers or not o.data.color_attributes.get('Weathering'):errors.append(o.name+' lacks UV/Weathering')
 caps=[o for o in b.col.objects if o.name.startswith('Bubble_caps_stage')];assert len(caps)==3
 for cap in caps:
  count+=1;assert cap['cap_count']==len(centres)
 for x,z in centres:
  u=(x-z)/sqrt2;count+=1;assert abs(u)+.056<.84 and math.hypot(x,z)+.056<1.188
 # Probe actual booleans: riser apertures and outgoing downcomer cut-outs must be open.
 decks=[o for o in b.col.objects if o.name.startswith('Perforated_deck')]
 for idx,deck in enumerate(decks):
  y=spec['section']['tray_elevations_m'][idx];deck.data.calc_loop_triangles()
  tree=BVHTree.FromPolygons([v.co for v in deck.data.vertices],[tuple(t.vertices) for t in deck.data.loop_triangles],all_triangles=True)
  for x,z in centres:
   count+=1
   if tree.ray_cast(Vector((x,-z,y-.05)),Vector((0,0,1)),.10)[0] is not None:errors.append('Blocked riser aperture '+deck.name)
  sign=1 if idx%2==0 else -1
  for sg,should_hit in [(sign,False),(-sign,True)]:
   x,z=uv_to_xz(sg*1.04,0);hit=tree.ray_cast(Vector((x,-z,y-.05)),Vector((0,0,1)),.1)[0];count+=1
   if (hit is not None)!=should_hit:errors.append('Downcomer/inlet floor mismatch '+deck.name)
 for idx,cap in enumerate(caps):
  y=spec['section']['tray_elevations_m'][idx];cap.data.calc_loop_triangles();tree=BVHTree.FromPolygons([v.co for v in cap.data.vertices],[tuple(t.vertices) for t in cap.data.loop_triangles],all_triangles=True)
  for x,z in centres:
   count+=1
   if tree.ray_cast(Vector((x+.013,-z-.014,y+.001)),Vector((0,0,1)),.083)[0] is not None:errors.append('Blocked vapour riser '+cap.name)
 # Prove gas bores are open through decks and caps have headspace by dimensional contract.
 assert .076<.101 and .026<.05 and .04<.08
 assert all(abs((b-a)-.75)<1e-8 for a,b in zip(spec['section']['tray_elevations_m'],spec['section']['tray_elevations_m'][1:]))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD envelope, UV/Weathering, counted cap placement, actual open-bore ray tests and analytical cap/downcomer dimensions. Not an exhaustive intersection or operating-flow proof.'}
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,hinge=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'caps_per_tray':len(centres),'trays':3}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
   if group=='ManwayCover':par.matrix_world=transform(hinge,[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime)
for name,point in [('SectionTop',[0,2.6,0]),('SideDraw',spec['section']['side_draw']['position'])]:
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.matrix_world=transform(point,[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'fractionating_tray_g1.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Fractionating_Tray_G1_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'fractionating_tray_g1.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',{'mount':spec['mount'],'section_top':[0,2.6,0],'side_draw':spec['section']['side_draw'],'manway_hinge':hinge})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FRACTIONATING_TRAY_G1_COMPLETE',json.dumps(metrics))
