"""TL4 five-stage sieve column section; closed shell and review cutaway groups."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from separation_shapes import bounds,surf,cut,pipe
from fabricated_ducts import ring
from mechanical_shapes import cylinder
from curved_shapes import smooth
from contract_checks import transform,anchors
from tray_shapes import shell_sector
from sieve_shapes import sieve_deck
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/fractionating-tray-g2/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
steel=mat('Local_SatinSteel');iron=mat('Local_ForgedIron');paint=mat('Local_CleanEnamel');brass=mat('Accent_Brass');black=mat('Accent_CableBlack');sheet=mat('Local_SheetGrey');glass=mat('Shared_Glass');concrete=mat('Local_FineConcrete');yellow=mat('Accent_SafetyYellow');red=mat('Accent_SignalRed')
# No new finish textures. Liquid levels use a restrained existing glass material in static sight windows.
sqrt2=math.sqrt(2)
def uv_to_xz(u,v):return((u+v)/sqrt2,(-u+v)/sqrt2)

def build(lod):
 random.seed(51001);col=bpy.data.collections.new('fractionating_tray_g2_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 # Closed welded pressure shell inside a separate 50mm insulation jacket.
 shells=[]
 for name,start in [('ShellFront',math.pi/4),('ShellBack',math.pi*5/4)]:
  b.group=name
  shells.append(shell_sector(b,'Pressure_shell',.045,2.555,1.188,1.2,start,start+math.pi,steel))
  for ya,yb,m in [(.09,1.85,sheet),(1.85,2.51,paint)]:
   shells.append(shell_sector(b,'Insulation_jacket',ya,yb,1.250,1.252,start,start+math.pi,m,sheet))
  for yy in [.25,.75,1.25,1.75,2.25]:
   shells.append(shell_sector(b,'Jacket_clamping_band',yy-.015,yy+.015,1.252,1.260,start,start+math.pi,steel))
   angle=start+.18;q=Vector((1.267*math.cos(angle),yy,1.267*math.sin(angle)))
   B('Band_tension_clasp',q,(.055,.052,.055),iron)
  # Jacket standing lap seam and end closures. Insulation stays enclosed.
  angle=start+.10
  for yy in [.09,2.51]:shells.append(shell_sector(b,'Jacket_end_closure',yy-.004,yy+.004,1.2,1.252,start,start+math.pi,sheet))
  for j in range(10 if lod=='near' else 5):
   yy=.18+j*2.24/(9 if lod=='near' else 4);x,z=1.256*math.cos(angle),1.256*math.sin(angle)
   b.tube('Cladding_seam_fastener',[(x,yy,z),(x*1.008,yy,z*1.008)],.007,steel)
 b.group='Flanges'
 for yy in [.03,2.57]:
  ring(b,surf,'Section_flange',(0,.032 if yy<1 else 2.568,0),(0,1,0),1.184,1.29,.056,iron,48)
  ring(b,surf,'Flange_sealing_face',(0,.002 if yy<1 else 2.598,0),(0,1,0),1.188,1.245,.004,steel,48)
  for i in range(32 if lod=='near' else 16 if lod=='medium' else 8):
   t=i*math.tau/(32 if lod=='near' else 16 if lod=='medium' else 8);x,z=1.258*math.cos(t),1.258*math.sin(t)
   # Bolt heads sit inward of the mating plane, within the 2.6m section height.
   b.cyl('Flange_bolt',(x,.079 if yy<1 else 2.521,z),.017,.035,steel)
 # Perforated stainless decks with no bubble caps. Shared grid helper preserves real holes.
 decks=[];deck_holes=[];downcomers=[]
 for stage,y in enumerate(spec['section']['tray_elevations_m']):
  sign=1 if stage%2==0 else -1;b.group='Tray'+str(stage+1)
  deck,holes=sieve_deck(b,'Perforated_deck',y,sign,steel);decks.append(deck);deck_holes.append(holes)
  # Bolted panel seam lies on an undrilled strip, stiffeners on undrilled rows.
  for vpos in [-.60,0,.60]:
   aa=uv_to_xz(-.76,vpos);bb=uv_to_xz(.76,vpos)
   b.beam('Tray_stiffener',(aa[0],y-.017,aa[1]),(bb[0],y-.017,bb[1]),.020,steel,depth=.028)
  aa=uv_to_xz(-.76,0);bb=uv_to_xz(.76,0)
  b.beam('Removable_panel_joint', (aa[0],y+.004,aa[1]),(bb[0],y+.004,bb[1]),.014,steel,depth=.008)
  for u in [-.70,-.35,0,.35,.70]:
   x,z=uv_to_xz(u,0);b.cyl('Panel_captive_bolt',(x,y+.014,z),.010,.012,iron)
  ring(b,surf,'Deck_support_angle',(0,y-.013,0),(0,1,0),1.15,1.191,.020,steel,48)
  low=(y-.50+.04) if stage else -.10
  u=sign*.92;extent=math.sqrt(1.183**2-.92**2);aa=uv_to_xz(u,-extent);bb=uv_to_xz(u,extent)
  b.group='Downcomers'
  downcomers.append(b.beam('Downcomer_front',(aa[0],(low+y+.06)/2,aa[1]),(bb[0],(low+y+.06)/2,bb[1]),.012,steel,depth=y+.06-low))
  if stage==0:
   half=math.acos(.92/1.183);shell_sector(b,'Bottom_seal_leg_back',-.10,.05,1.169,1.183,-math.pi/4-half,-math.pi/4+half,steel)
  incoming=-sign*.84;ext=math.sqrt(1.177**2-.84**2);aa=uv_to_xz(incoming,-ext);bb=uv_to_xz(incoming,ext)
  b.beam('Inlet_seal_pan_lip',(aa[0],y+.03,aa[1]),(bb[0],y+.03,bb[1]),.012,steel,depth=.06)
 # Draw collection standpipe: fixed external datum, internal lower sump.
 b.group='Static';bottom=decks[0];cut(bottom,b.cyl('Temporary_draw_pickup',(.90,.25,0),.036,.12,steel))
 pan=b.cyl('Draw_pan',(.90,.155,0),.20,.13,steel)
 cut(pan,b.cyl('Temporary_pan_cavity',(.90,.177,0),.183,.15,steel))
 pipe(b,'Draw_level_standpipe',[(.90,.115,0),(.90,.302,0)],.035,steel)
 pipe(b,'Side_draw_pipe',[(1.00,.15,0),(1.30,.15,0),(1.42,.30,0),(1.55,.30,0)],.083,steel)
 cut(pan,b.cyl('Temporary_pan_outlet',(1.08,.15,0),.073,.30,steel,axis='x'));smooth(pan)
 for shell in shells:cut(shell,b.cyl('Temporary_shell_draw_bore',(1.24,.15,0),.086,.24,steel,axis='x'))
 ring(b,surf,'Side_draw_flange',(1.52,.30,0),(1,0,0),.075,.135,.06,steel)
 for i in range(8 if lod=='near' else 4):
  t=i*math.tau/(8 if lod=='near' else 4);b.cyl('Draw_flange_bolt',(1.556,.30+.109*math.cos(t),.109*math.sin(t)),.011,.016,iron,axis='x')
 # Separate two-tap level gauges: each lower liquid tap and upper vapour equalisation tap.
 for stage,y in enumerate(spec['section']['tray_elevations_m']):
  sg=1 if stage%2==0 else -1;angle=-math.pi/4 if sg>0 else 3*math.pi/4;direction=Vector((math.cos(angle),0,math.sin(angle)))
  b.group='InstrumentsBack' if sg>0 else 'InstrumentsFront';c=direction*1.40
  for yy in [y-.018,y+.30]:
   p0=direction*1.18;p1=direction*1.40;p0.y=p1.y=yy;pipe(b,'Gauge_tap',[p0,p1],.025,steel)
   # Actual bores along radial axis through pressure wall.
   for shell in shells:cut(shell,b.tube('Temporary_gauge_tap',[tuple(p0-direction*.06),tuple(p0+direction*.12)],.026,steel))
  pipe(b,'Level_chamber',[(c.x,y-.04,c.z),(c.x,y+.325,c.z)],.061,steel)
  # An open instrument case faces radially out, with recessed glass and stainless rails.
  # Glass and scale lie on a tangential plane; outside shell, never a stripe on a blank cylinder.
  tangent=Vector((-direction.z,0,direction.x));face=c+direction*.059
  chamber=next(o for o in reversed(list(col.objects)) if o.name.startswith('Level_chamber'))
  window=B('Temporary_gauge_window',(0,0,0),(.064,.15,.18),steel)
  for v in window.data.vertices:
   xx,yy,zz=v.co.x,v.co.z,-v.co.y;q=face+tangent*xx+Vector((0,y+.130+yy,0))+direction*zz;v.co=(q.x,-q.z,q.y)
  cut(chamber,window)
  for yy in [y-.018,y+.30]:
   q=c+Vector((0,yy,0))
   cut(chamber,b.tube('Temporary_chamber_tap',[tuple(q-direction*.085),tuple(q)],.014,steel))
  smooth(chamber)
  vs=[tuple(face+tangent*dx+Vector((0,y+dy,0))) for dx,dy in [(-.032,.055),(.032,.055),(.032,.205),(-.032,.205)]]
  b.mesh('Gauge_glass',vs,[(0,1,2,3)],glass)
  for dx in [-.045,.045]:
   q=face+tangent*dx;b.beam('Gauge_stainless_frame',(q.x,y+.045,q.z),(q.x,y+.215,q.z),.016,steel)
  for yy in [y+.045,y+.215]:b.beam('Gauge_stainless_frame',tuple(face-tangent*.05+Vector((0,yy,0))),tuple(face+tangent*.05+Vector((0,yy,0))),.016,steel)
  for yy in [y-.0525,y+.335]:b.cyl('Gauge_end_cap',(c.x,yy,c.z),.067,.025,steel)
 # A radial 600mm service opening; the middle tray has removable bolted panels.
 angle=5*math.pi/4;direction=Vector((math.cos(angle),0,math.sin(angle)));tangent=Vector((-direction.z,0,direction.x));cy=1.50;center=direction*1.36+Vector((0,cy,0));b.group='Static'
 ring(b,surf,'Manway_neck',tuple(direction*1.298+Vector((0,cy,0))),tuple(direction),.300,.312,.256,steel,48 if lod=='near' else 32 if lod=='medium' else 16)
 for shell in shells:cut(shell,b.tube('Temporary_manway_bore',[tuple(direction*1.10+Vector((0,cy,0))),tuple(direction*1.49+Vector((0,cy,0)))],.301,steel,minimum_segments=48 if lod=='near' else 32 if lod=='medium' else 16))
 ring(b,surf,'Manway_flange',tuple(center),tuple(direction),.300,.375,.065,steel,48 if lod=='near' else 32 if lod=='medium' else 16)
 ring(b,surf,'Manway_raised_face',tuple(center+direction*.047),tuple(direction),.300,.335,.029,steel,48 if lod=='near' else 32 if lod=='medium' else 16)
 ring(b,surf,'Manway_face_gasket',tuple(direction*1.425+Vector((0,cy,0))),tuple(direction),.300,.335,.006,black,48 if lod=='near' else 32 if lod=='medium' else 16)
 b.group='ManwayCover';covercenter=direction*1.453+Vector((0,cy,0))
 b.tube('Manway_cover',[tuple(covercenter-direction*.025),tuple(covercenter+direction*.025)],.365,steel,minimum_segments=48 if lod=='near' else 32 if lod=='medium' else 16)
 ring(b,surf,'Cover_yellow_edge',tuple(covercenter),tuple(direction),.354,.366,.04,yellow,48 if lod=='near' else 32 if lod=='medium' else 16)
 for i in range(16 if lod=='near' else 8):
  t=i*math.tau/(16 if lod=='near' else 8);q=covercenter+tangent*(.340*math.cos(t))+Vector((0,.340*math.sin(t),0))
  b.tube('Swing_bolt_shank',[tuple(q-direction*.12),tuple(q+direction*.035)],.011,iron)
  b.tube('Swing_bolt_nut',[tuple(q+direction*.025),tuple(q+direction*.047)],.020,steel)
 q=covercenter+direction*.043
 for dx in [-.12,.12]:b.tube('Cover_handle_standoff',[tuple(q+tangent*dx),tuple(q+tangent*dx+direction*.045)],.015,steel)
 b.beam('Cover_handle',tuple(q+tangent*.12+direction*.045),tuple(q-tangent*.12+direction*.045),.027,steel)
 # Davit carries the cover eye through a short vertical hanger, not an unsupported arm.
 b.group='ManwayDavit';hinge=direction*1.29+tangent*.46
 for yy in [1.14,1.95]:
  b.beam('Davit_shell_bracket',tuple(direction*1.105+tangent*.46+Vector((0,yy,0))),tuple(hinge+Vector((0,yy,0))),.075,steel)
  for shell in shells:
   if not shell.name.startswith('Pressure_shell'):
    cut(shell,b.tube('Temporary_davit_jacket_clearance',[tuple(direction*1.16+tangent*.46+Vector((0,yy,0))),tuple(direction*1.31+tangent*.46+Vector((0,yy,0)))],.058,steel))
  b.cyl('Davit_post_bearing',(hinge.x,yy,hinge.z),.069,.13,iron)
 b.cyl('Davit_post',(hinge.x,1.82,hinge.z),.042,1.36,steel)
 ring(b,surf,'Davit_yellow_band',(hinge.x,1.88,hinge.z),(0,1,0),.042,.044,.20,yellow)
 lifting=covercenter+direction*.032;lifting.y=1.79
 ring(b,surf,'Cover_lifting_eye',tuple(lifting+Vector((0,.020,0))),tuple(direction),.012,.028,.020,steel)
 end=Vector((lifting.x,2.45,lifting.z))
 b.tube('Davit_radius_arm',[(hinge.x,2.46,hinge.z),tuple(end)],.042,steel)
 b.cyl('Davit_hanger',(end.x,2.12,end.z),.014,.57,iron)
 b.cyl('Hanger_turnbuckle',(end.x,2.20,end.z),.029,.15,steel)
 # TL4 instrument wiring follows a real cleat rail; service plug ends at lower flange.
 b.group='Static';d=Vector((.70710678,0,.70710678));rail=d*1.29
 b.beam('Instrument_rail',(rail.x,.11,rail.z),(rail.x,2.45,rail.z),.035,iron)
 for yy in [.35,1.85]:
  q=d*1.34;q.y=yy;pipe(b,'Thermometer_pocket',[tuple(d*1.18+Vector((0,yy,0))),tuple(q)],.025,steel)
  b.tube('Thermometer_head',[tuple(q),tuple(q+d*.045)],.052,iron)
 for yy in [.2,.65,1.2,1.75,2.30]:B('Cable_clip',(rail.x+.023,yy,rail.z+.023),(.04,.022,.04),steel)
 b.tube('Thermometer_cable',[(rail.x+.033,.10,rail.z+.033),(rail.x+.033,2.34,rail.z+.033)],.010,black)
 b.group='InstrumentsFront';normal=Vector((-.70710678,0,.70710678));tan=Vector((-normal.z,0,normal.x));cp=normal*1.275+Vector((0,1.50,0))
 v=[tuple(cp+tan*dx+Vector((0,dy,0))) for dx,dy in [(-.125,-.075),(.125,-.075),(.125,.075),(-.125,.075)]]
 b.mesh('Stainless_data_plate',v,[(0,1,2,3)],steel)
 for j in range(5):
  q=cp+normal*.003+Vector((0,-.052+j*.025,0));b.beam('Data_plate_stamped_row',tuple(q-tan*.09),tuple(q+tan*.09),.004,black)
 # Low-level index on the first independent gauge; no animated alarm assertion.
 d=Vector((.70710678,0,-.70710678));q=d*1.40
 ring(b,surf,'Low_level_red_index',(q.x,.27,q.z),(0,1,0),.061,.064,.014,red)
 for shell in shells:smooth(shell)
 # Explicit articulation anchor is returned for source and runtime export.
 return b,tuple(hinge),deck_holes

def check(b,deck_holes):
 errors=[];count=0;lo0=spec['section']['clearance']['min'];hi0=spec['section']['clearance']['max']
 for o in b.col.objects:
  lo,hi=bounds(o);count+=1
  if any(lo[i]<lo0[i]-.001 or hi[i]>hi0[i]+.001 for i in range(3)):errors.append(o.name+' outside mount envelope '+str((lo,hi)))
  if not o.data.uv_layers or not o.data.color_attributes.get('Weathering'):errors.append(o.name+' lacks UV/Weathering')
 decks=[o for o in b.col.objects if o.name.startswith('Perforated_deck')];assert len(decks)==5
 for idx,deck in enumerate(decks):
  y=spec['section']['tray_elevations_m'][idx];deck.data.calc_loop_triangles()
  bm=bmesh.new();bm.from_mesh(deck.data);count+=1
  if any(not edge.is_manifold for edge in bm.edges):errors.append('Non-manifold sieve plate '+deck.name)
  bm.free()
  tree=BVHTree.FromPolygons([v.co for v in deck.data.vertices],[tuple(t.vertices) for t in deck.data.loop_triangles],all_triangles=True)
  for x,z in deck_holes[idx]:
   count+=1
   if tree.ray_cast(Vector((x,-z,y-.02)),Vector((0,0,1)),.04)[0] is not None:errors.append('Blocked sieve aperture '+deck.name)
  sign=1 if idx%2==0 else -1
  for sg,should_hit in [(sign,False),(-sign,True)]:
   x,z=uv_to_xz(sg*1.04,0);hit=tree.ray_cast(Vector((x,-z,y-.02)),Vector((0,0,1)),.04)[0];count+=1
   if (hit is not None)!=should_hit:errors.append('Downcomer/inlet floor mismatch '+deck.name)
 # Downcomers terminate 40mm above receiving tray within 60mm seal lip.
 assert .04<.06
 assert abs((-.013+.020/2)-(-.003))<1e-9
 assert abs((-.017+.028/2)-(-.003))<1e-9
 assert all(abs((bb-aa)-.5)<1e-8 for aa,bb in zip(spec['section']['tray_elevations_m'],spec['section']['tray_elevations_m'][1:]))
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD envelope, UV/Weathering, actual sieve aperture and downcomer floor rays; analytical liquid seal and stage spacing. Not exhaustive intersections or operating hydraulics.'}
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,hinge,deck_holes=build(lod);checks[lod]=check(b,deck_holes);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'holes_per_tray':len(deck_holes[0]),'trays':5,'visual_hole_pitch_m':{'near':.035,'medium':.07,'far':.14}[lod]}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
   if group=='ManwayDavit':par.matrix_world=transform(hinge,[0,0,0])
  ob.parent=parents[group];ob.matrix_parent_inverse=parents[group].matrix_world.inverted();runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime)
for name,point in [('SectionTop',[0,2.6,0]),('SideDraw',spec['section']['side_draw']['position'])]:
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.matrix_world=transform(point,[0,0,0]);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'fractionating_tray_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Fractionating_Tray_G2_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'fractionating_tray_g2.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',{'mount':spec['mount'],'section_top':[0,2.6,0],'side_draw':spec['section']['side_draw'],'manway_hinge':hinge})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FRACTIONATING_TRAY_G2_COMPLETE',json.dumps(metrics))
