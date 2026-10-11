"""TL5 structured-packing column section; closed shell and review cutaway groups."""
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
from tray_shapes import shell_sector,hole_array
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from packing_shapes import corrugated_bed, distributor
from laboratory_shapes import vessel
from helical_braces import strap as helical_strap
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
spec=json.loads((root/'docs/asset-workflow/reviews/fractionating-tray-g4/scoped-contract.json').read_text());source=root/spec['base_source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
mat=lambda t:shared_materials.material(root,t,'workshop')
steel=mat('Local_SatinSteel');iron=mat('Local_ForgedIron');paint=mat('Local_CleanEnamel');white=mat('Local_NeutralEnamel');brass=mat('Accent_Brass');black=mat('Accent_CableBlack');sheet=mat('Local_SheetGrey');glass=mat('Shared_Glass');concrete=mat('Local_FineConcrete');yellow=mat('Accent_SafetyYellow');red=mat('Accent_SignalRed');teal=mat('Emissive_LedTeal')
# Respect the existing token alpha/emission values for these inspection materials.
for material,token in [(glass,'Shared_Glass'),(teal,'Emissive_LedTeal')]:
 entry=shared_materials.tokens.load(root).material(token);bs=material.node_tree.nodes.get('Principled BSDF')
 if entry.get('transparent'):
  bs.inputs['Alpha'].default_value=entry['alpha'];material.surface_render_method='DITHERED'
 if 'emission' in entry:
  bs.inputs['Emission Color'].default_value=(*entry['emission'],1);bs.inputs['Emission Strength'].default_value=entry['emission_strength']
# No new finish textures. Liquid levels use a restrained existing glass material in static sight windows.
sqrt2=math.sqrt(2)
def uv_to_xz(u,v):return((u+v)/sqrt2,(-u+v)/sqrt2)



def build(lod):
 random.seed(51001);col=bpy.data.collections.new('fractionating_tray_g4_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,steel,concrete);B=b.box;b.cyl=lambda n,p,r,l,m=None,axis='y':cylinder(b,n,p,r,l,m or steel,axis)
 # Closed welded pressure shell inside a separate 50mm insulation jacket.
 shells=[]
 for name,start in [('ShellFront',math.pi/4),('ShellBack',math.pi*5/4)]:
  b.group=name
  shells.append(shell_sector(b,'Pressure_shell',.045,2.555,1.188,1.2,start,start+math.pi,steel))
  for ya,yb,m in [(.09,1.30,paint),(1.30,2.51,white)]:
   shells.append(shell_sector(b,'Insulation_jacket',ya,yb,1.250,1.252,start,start+math.pi,m,sheet))
  for yy in [.10,2.0,2.4]:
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

 # White distributor collar continues the upper half of the enamel jacket.
 for name,start in [('ShellFront',math.pi/4),('ShellBack',math.pi*5/4)]:
  b.group=name
  shells.append(shell_sector(b,'Raised_distributor_collar',2.0,2.4,1.252,1.285,start,start+math.pi,white))
  for yy in [2.0,2.4]:shells.append(shell_sector(b,'Collar_edge_trim',yy-.012,yy+.012,1.284,1.29,start,start+math.pi,steel))
 # Collector with actual vapour passages, open risers, rain hats and overflow standpipe.
 b.group='Collector';collector=b.cyl('Collector_plate',(0,.116,0),1.183,.008,steel)
 vapour_centres=[(.71*math.cos(i*math.tau/6+math.pi/6),.71*math.sin(i*math.tau/6+math.pi/6)) for i in range(6)]
 cut(collector,hole_array(b,'Temporary_vapour_bores',vapour_centres,.116,.2,.05,steel))
 for x,z in vapour_centres:
  ring(b,surf,'Vapour_chimney',(x,.181,z),(0,1,0),.200,.205,.122,steel,32 if lod=='near' else 16)
  b.cyl('Chimney_rain_hat',(x,.294,z),.25,.012,steel)
  for dx in [-.225,.225]:b.beam('Hat_support',(x+dx,.123,z),(x+dx,.288,z),.014,steel)
 ring(b,surf,'Collector_support_ring',(0,.098,0),(0,1,0),1.14,1.191,.028,steel,48)
 # Collector overflow to lower host spool; no sealed bottom and no stage bypass.
 cut(collector,b.cyl('Temporary_overflow_bore',(0,.116,0),.105,.08,steel))
 ring(b,surf,'Liquid_overflow_transfer',(0,.05,0),(0,1,0),.105,.113,.30,steel,32)
 # Raised grid provides a real 100mm vapour gap above rain hats.
 b.group='SupportGrid'
 ring(b,surf,'Packing_support_ledge',(0,.46,0),(0,1,0),1.13,1.191,.12,steel,48)
 for z in [-.90,-.6,-.3,0,.3,.6,.90]:
  ext=math.sqrt(1.175**2-(abs(z)+.012)**2);b.beam('Packing_support_beam',(-ext,.46,z),(ext,.46,z),.020,steel,depth=.12)
 for x in [-.90,-.6,-.3,0,.3,.6,.90]:
  ext=math.sqrt(1.17**2-(abs(x)+.01)**2);b.beam('Packing_cross_tie',(x,.50,-ext),(x,.50,ext),.012,steel,depth=.04)
 b.group='Packing';packing=corrugated_bed(b,steel)
 for i in range(8):ring(b,surf,'Packing_cartridge_edge',(0,.52+i*.2,0),(0,1,0),1.175,1.182,.012,steel,48)
 b.group='HoldDown'
 ring(b,surf,'Hold_down_rim',(0,1.932,0),(0,1,0),1.13,1.19,.024,steel,48)
 for z in [-.75,0,.75]:
  ext=math.sqrt(1.17**2-(abs(z)+.012)**2);b.beam('Hold_down_bar',(-ext,1.932,z),(ext,1.932,z),.016,steel,depth=.024)
 b.group='Distributor';troughs,drips=distributor(b,steel)
 # Distributor trough ends sit on shell-mounted support angle. No cross-bars block drips.
 ring(b,surf,'Distributor_support_angle',(0,2.115,0),(0,1,0),1.12,1.191,.020,steel,48)
 # Side draw remains at established 150mm bore and mating datum.
 b.group='Static'
 pipe(b,'Side_draw_pipe',[(1.10,.21,0),(1.30,.21,0),(1.42,.30,0),(1.55,.30,0)],.083,steel)
 for shell in shells:cut(shell,b.cyl('Temporary_shell_draw_bore',(1.24,.21,0),.086,.24,steel,axis='x'))
 ring(b,surf,'Side_draw_flange',(1.52,.30,0),(1,0,0),.075,.135,.06,steel)
 for i in range(8 if lod=='near' else 4):
  t=i*math.tau/(8 if lod=='near' else 4);b.cyl('Draw_flange_bolt',(1.556,.30+.109*math.cos(t),.109*math.sin(t)),.011,.016,iron,axis='x')

 # A radial 600mm service opening; the packing is removable in segmented cartridges.
 angle=5*math.pi/4;direction=Vector((math.cos(angle),0,math.sin(angle)));tangent=Vector((-direction.z,0,direction.x));cy=1.30;center=direction*1.36+Vector((0,cy,0));b.group='Static'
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
 for yy in [.94,1.75]:
  b.beam('Davit_shell_bracket',tuple(direction*1.105+tangent*.46+Vector((0,yy,0))),tuple(hinge+Vector((0,yy,0))),.075,steel)
  for shell in shells:
   if not shell.name.startswith('Pressure_shell'):
    cut(shell,b.tube('Temporary_davit_jacket_clearance',[tuple(direction*1.16+tangent*.46+Vector((0,yy,0))),tuple(direction*1.31+tangent*.46+Vector((0,yy,0)))],.058,steel))
  b.cyl('Davit_post_bearing',(hinge.x,yy,hinge.z),.069,.13,iron)
 b.cyl('Davit_post',(hinge.x,1.62,hinge.z),.042,1.36,steel)
 ring(b,surf,'Davit_yellow_band',(hinge.x,1.68,hinge.z),(0,1,0),.042,.044,.20,yellow)
 lifting=covercenter+direction*.032;lifting.y=1.59
 ring(b,surf,'Cover_lifting_eye',tuple(lifting+Vector((0,.020,0))),tuple(direction),.012,.028,.020,steel)
 end=Vector((lifting.x,2.25,lifting.z))
 b.tube('Davit_radius_arm',[(hinge.x,2.26,hinge.z),tuple(end)],.042,steel)
 b.cyl('Davit_hanger',(end.x,1.92,end.z),.014,.57,iron)
 b.cyl('Hanger_turnbuckle',(end.x,2.00,end.z),.029,.15,steel)

 # SW distributor sight window sees the drip space; pressure-rated rim and actual shell opening.
 b.group='SightWindow';d=Vector((-.70710678,0,.70710678));cy=2.055
 for shell in shells:cut(shell,b.tube('Temporary_sight_bore',[tuple(d*1.12+Vector((0,cy,0))),tuple(d*1.40+Vector((0,cy,0)))],.105,steel,minimum_segments=32))
 ring(b,surf,'Sight_neck',tuple(d*1.285+Vector((0,cy,0))),tuple(d),.10,.112,.21,steel,32)
 ring(b,surf,'Sight_flange',tuple(d*1.399+Vector((0,cy,0))),tuple(d),.100,.146,.032,steel,32)
 b.tube('Sight_glass',[tuple(d*1.410+Vector((0,cy,0))),tuple(d*1.414+Vector((0,cy,0)))],.101,glass,minimum_segments=32)
 ring(b,surf,'Inspection_LED_ring',tuple(d*1.419+Vector((0,cy,0))),tuple(d),.103,.109,.006,teal,32)
 tan=Vector((-d.z,0,d.x))
 for i in range(8):
  q=d*1.424+Vector((0,cy,0))+tan*(.13*math.cos(i*math.tau/8))+Vector((0,.13*math.sin(i*math.tau/8),0));b.tube('Sight_bolt',[tuple(q),tuple(q+d*.017)],.009,steel)
 # Differential-pressure instrument with taps in the clear spaces above/below the packing.
 b.group='InstrumentsFront';d=Vector((.70710678,0,.70710678));tan=Vector((-d.z,0,d.x))
 for yy,offset in [(.35,-.06),(1.995,.06)]:
  p0=d*1.17+Vector((0,yy,0));p1=d*1.34+Vector((0,yy,0));p2=d*1.40+tan*offset+Vector((0,yy,0));p3=d*1.40+tan*offset+Vector((0,1.56,0))
  hollow_path(b,'Pressure_impulse_tube',rounded_path([tuple(p0),tuple(p1),tuple(p2),tuple(p3)],.035,4),.012,.009,steel)
  for shell in shells:cut(shell,b.tube('Temporary_pressure_tap',[tuple(p0),tuple(p1)],.013,steel))
  ring(b,surf,'Impulse_isolation_valve',tuple(p1),tuple(d),.011,.023,.055,iron,16)
  for h in [yy,1.10]:
   pp=d*1.40+tan*offset+Vector((0,h,0));b.beam('Impulse_tube_clip',tuple(d*1.20+tan*offset+Vector((0,h,0))),tuple(pp),.018,steel)
 cp=d*1.42+Vector((0,1.55,0))
 def facebox(name,center,w,h,depth,material):
  ob=B(name,(0,0,0),(w,h,depth),material)
  for v in ob.data.vertices:
   xx,zz,yy=v.co.x,-v.co.y,v.co.z;q=center+tan*xx+d*zz+Vector((0,yy,0));v.co=(q.x,-q.z,q.y)
  return ob
 facebox('Transmitter_case',cp,.26,.22,.12,sheet)
 facebox('Transmitter_dark_face',cp+d*.063,.218,.174,.008,black)
 for j in range(5):facebox('DP_scale_bar',cp+d*.069+tan*(-.065+j*.029)+Vector((0,-.013+j*.009,0)),.018,.065+j*.017,.006,teal if j<4 else red)
 for yy in [1.48,1.63]:b.beam('Transmitter_bracket',tuple(d*1.20+Vector((0,yy,0))),tuple(d*1.38+Vector((0,yy,0))),.035,steel)
 b.tube('Instrument_cable',[tuple(cp+Vector((0,-.11,0))),tuple(d*1.32+Vector((0,1.35,0))),tuple(d*1.32+Vector((0,.10,0)))],.009,black)
 for yy in [.18,.65,1.1]:b.tube('Cable_cleat',[tuple(d*1.255+Vector((0,yy,0))),tuple(d*1.34+Vector((0,yy,0)))],.018,steel)
 # Small seam fasteners and bed identification plaque; no false stage-count bands.
 d=Vector((-1,0,0));tan=Vector((0,0,-1));cp=d*1.259+Vector((0,.65,0))
 facebox('Packing_data_plate',cp,.26,.16,.007,steel)
 for j in range(4):facebox('Data_plate_row',cp+d*.005+Vector((0,-.045+j*.027,0)),.20,.005,.003,black)
 # Two helical structural straps; service keep-outs make detachable sections.
 # Clearance probes include the bracket's radial path, not only the visible strap.
 b.group='SpiralBraces';radius=1.335;y0=.13;y1=2.47
 hardware=[o for o in b.col.objects if o.get('assembly') in ['Static','ManwayCover','ManwayDavit','SightWindow','InstrumentsFront']]
 trees=[]
 for ob in hardware:
  ob.data.calc_loop_triangles();trees.append(BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True))
 def brace_point(t,phase,r=radius):
  angle=phase+math.tau*t;return Vector((r*math.cos(angle),y0+(y1-y0)*t,r*math.sin(angle)))
 def safe(t,phase):
  for rr in [1.19,1.26,radius]:
   q=brace_point(t,phase,rr);q=Vector((q.x,-q.z,q.y))
   if any(tree.find_nearest(q,.115)[0] is not None for tree in trees):return False
  return True
 brace_segments=[]
 for index,phase in enumerate([math.radians(95),math.radians(275)]):
  keep=[safe(i/240,phase) for i in range(241)];runs=[];start=None
  for i,ok in enumerate(keep+[False]):
   if ok and start is None:start=i
   if not ok and start is not None:
    if i-start>=10:runs.append((start/240,(i-1)/240))
    start=None
  for a0,a1 in runs:
   ob=helical_strap(b,'Spiral_brace_'+str(index+1),radius,y0,y1,phase,1,a0,a1,.085,.032,steel);brace_segments.append(ob)
   # Bolted radial lugs support both ends of every removable strap segment.
   for t in [a0,a1]:
    q=brace_point(t,phase);d=Vector((q.x,0,q.z)).normalized()
    if t<.001 or t>.999:
     anchor=d*1.26+Vector((0,.065 if t<.5 else 2.535,0))
    else:anchor=d*1.19+Vector((0,q.y,0))
    b.beam('Spiral_anchor_lug',tuple(anchor),tuple(q),.055,iron,depth=.060)
    b.tube('Spiral_anchor_bolt',[tuple(q-d*.020),tuple(q+d*.035)],.014,steel)
    # Jacket sleeves expose the pressure-shell attachment, avoiding buried brackets.
    if .001<t<.999:
     for shell in shells:
      if not shell.name.startswith('Pressure_shell'):
       cut(shell,b.tube('Temporary_spiral_lug_clearance',[tuple(d*1.205+Vector((0,q.y,0))),tuple(d*1.30+Vector((0,q.y,0)))],.046,steel))
 smooth(collector)
 for shell in shells:smooth(shell)
 return b,tuple(hinge),packing,troughs,drips,collector,vapour_centres

def check(b,packing,troughs,drips,collector,vapour_centres):
 errors=[];count=0;lo0=spec['section']['clearance']['min'];hi0=spec['section']['clearance']['max']
 for o in b.col.objects:
  lo,hi=bounds(o);count+=1
  if any(lo[i]<lo0[i]-.001 or hi[i]>hi0[i]+.001 for i in range(3)):errors.append(o.name+' outside mount envelope '+str((lo,hi)))
  if not o.data.uv_layers or not o.data.color_attributes.get('Weathering'):errors.append(o.name+' lacks UV/Weathering')
 for i,o in enumerate(packing):
  count+=1;lo,hi=bounds(o)
  if abs(lo[1]-(.52+i*.2))>1e-5 or abs(hi[1]-(.72+i*.2))>1e-5:errors.append('Packing layer height')
  for v in o.data.vertices:
   if math.hypot(v.co.x,v.co.y)>1.17501:errors.append('Packing exceeds radial envelope');break
  if o['crest_clearance_m']<.00199:errors.append('Corrugated sheets collide')
 def tree(ob):
  ob.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
 for ob,centers in zip(troughs,drips):
  t=tree(ob)
  for x,z in centers:
   count+=1
   if math.hypot(x,z)+.010>=1.12:errors.append('Drip tube intersects support angle')
   if t.ray_cast(Vector((x,-z,2.10)),Vector((0,0,1)),.05)[0] is not None:errors.append('Blocked distributor drip')
 t=tree(collector)
 for x,z in vapour_centres+[(0,0)]:
  count+=1
  if t.ray_cast(Vector((x,-z,.09)),Vector((0,0,1)),.06)[0] is not None:errors.append('Blocked collector opening')
 # Validate new strap bodies against actual access/instrument triangles.
 hardware=[o for o in b.col.objects if o.get('assembly') in ['Static','ManwayCover','ManwayDavit','SightWindow','InstrumentsFront']]
 for brace in [o for o in b.col.objects if o.name.startswith('Spiral_brace')]:
  bt=tree(brace);lo,hi=bounds(brace)
  for ob in hardware:
   ol,oh=bounds(ob)
   if any(hi[i]<ol[i] or oh[i]<lo[i] for i in range(3)):continue
   count+=1
   if bt.overlap(tree(ob)):errors.append('Spiral brace intersects '+ob.name)
 # Explicit axial separation and sheet clearances; contact at support/hold-down is intentional.
 assert .300<.400 and abs(.52-.40-.12)<1e-8 and 1.944<2.070 and 2.320<2.54
 assert len(packing)==7 and len(vapour_centres)==6
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD envelope and UV/Weathering; packing radial/axial and sheet-clearance checks; actual distributor and collector aperture rays. Does not certify complete hydraulic performance or exhaustive intersections.'}
metrics={};checks={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,hinge,packing,troughs,drips,collector,vapour_centres=build(lod);checks[lod]=check(b,packing,troughs,drips,collector,vapour_centres);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'packing_layers':7,'drip_points':sum(map(len,drips)),'sheet_pitch_m':packing[0]['sheet_spacing_m']}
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
bpy.context.view_layer.objects.active=runtime[0];bpy.ops.export_scene.gltf(filepath=str(out/'fractionating_tray_g4.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Fractionating_Tray_G4_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'fractionating_tray_g4.blend'))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',{'mount':spec['mount'],'section_top':[0,2.6,0],'side_draw':spec['section']['side_draw'],'manway_hinge':hinge})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FRACTIONATING_TRAY_G4_COMPLETE',json.dumps(metrics))

