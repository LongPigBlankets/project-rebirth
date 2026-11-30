"""Grade-owned three/four-slot chassis from the approved G1 editable geometry; preserve lower datums."""
import argparse,hashlib,json,math,random,shutil,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from tray_shapes import shell_sector
from separation_shapes import bounds,surf,cut,pipe
from fabricated_ducts import ring
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
from curved_shapes import smooth
from process_column_hex_frame import rebuild_hex_frame
from industrial_finishes import concrete_uv
from contract_checks import anchors
import shared_materials,asset_contract
p=argparse.ArgumentParser();p.add_argument('--grade',type=int,choices=[2,3],default=2);p.add_argument('--project',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
grade=a.grade;extension=5*(grade-1);shifts=list(range(5,extension+1,5));asset=f'process_column_g{grade}';module_groups=[f'Module{i}' for i in range(1,grade+2)]
doc=root/f'docs/asset-workflow/reviews/process-column-g{grade}';spec=json.loads((doc/'scoped-contract.json').read_text());src=root/spec['base_source'];assert hashlib.sha256(src.read_bytes()).hexdigest()==spec['base_source_sha256'];assert not asset_contract.contract_problems(spec)
bpy.ops.wm.open_mainfile(filepath=str(src));scene=bpy.context.scene;old_cols=list(bpy.data.collections)
mat=lambda token:shared_materials.material(root,token,'workshop')
coated=mat('Local_CoatedCabinet');satin=mat('Local_SatinSteel');green=mat('Local_CleanEnamel');concrete=mat('Local_FineConcrete');steel=mat('Local_WorkingSteel');iron=mat('Local_ForgedIron');stainless=mat('Shared_Stainless') if grade==3 else None

def build(lod):
 random.seed(81003);source=bpy.data.collections['process_column_g1_'+lod+'_editable'];col=bpy.data.collections.new(asset+'_'+lod+'_editable');scene.collection.children.link(col);b=Build(lod,col,coated,concrete)
 def clone(ob,dy=0,group=None):
  cp=ob.copy();cp.data=ob.data.copy();col.objects.link(cp);cp.hide_render=cp.hide_viewport=False
  for v in cp.data.vertices:v.co.z+=dy
  if group:cp['assembly']=group
  return cp
 def stretch_top(ob,dz=extension):
  top=max(v.co.z for v in ob.data.vertices)
  for v in ob.data.vertices:
   if v.co.z>top-.02:v.co.z+=dz
 for ob in list(source.objects):
  g=ob.get('assembly');n=ob.name;lo,hi=bounds(ob);cy=(lo[1]+hi[1])/2
  if g in ['BypassLower','BypassUpper']:continue
  if n.startswith('Overhead_receiver_pipe'):continue
  if g in ['TopClosure']:clone(ob,extension);continue
  if g=='DomeCap':
   if n.startswith('Downpipe_union'):
    clone(ob,extension if cy>9 else 0)
    if 7<cy<8:
     for shift in shifts:clone(ob,shift)
   else:clone(ob,extension+(spec['column']['dome_base_ridge_height_m'] if grade==3 and n.startswith('Head_flange_bolt') else 0))
   continue
  cp=clone(ob)
  if g=='Module2':
   for shift in shifts:clone(ob,shift,'Module'+str(2+shift//5))
  elif g=='Intermediary':
   for shift in shifts:clone(ob,shift)
  elif g=='SlotSupports' and cy>5:
   for shift in shifts:clone(ob,shift)
  elif g=='EmptyBlanks' and not n.startswith('Empty_receiver'):
   for shift in shifts:clone(ob,shift)
  elif g=='Frame':
   if n.startswith(('Column_web','Column_flange')):stretch_top(cp)
   elif n.startswith(('Column_splice_plate','Splice_rivet')):
    if cy>5.7:
     for shift in shifts:clone(ob,shift)
   elif n.startswith(('Diagonal_brace','Rear_diagonal')):
    if lo[1]>6:
     for v in cp.data.vertices:v.co.z+=extension
    else:
     for shift in shifts:clone(ob,shift)
   elif cy>9.4:
    for v in cp.data.vertices:v.co.z+=extension
   elif 5.5<cy<6.1:
    for shift in shifts:clone(ob,shift)
  elif g=='Access':
   if n.startswith('Stair_landing_column'):stretch_top(cp)
   elif n.startswith(('Stair_','Tread_nosing','Turn_landing','Landing_guard_post')):
    for shift in shifts:clone(ob,shift)
   elif n.startswith('Gallery') and lo[1]>5.8:
    for shift in shifts:clone(ob,shift)
   elif n.startswith('Upper_landing') or (n.startswith('Landing_outer') and lo[1]>5.8):
    for shift in shifts:
     upper=clone(ob,shift)
     if shift<extension:
      for v in upper.data.vertices:
       if v.co.y>5.0:v.co.y+=.90
    # Extend the former upper landing into a continuous mezzanine for both flights.
    for v in cp.data.vertices:
     if v.co.y>5.0:v.co.y+=.90
  elif g=='Receiver':
   if n.startswith('Receiver_rack_mast'):stretch_top(cp)
   elif n.startswith('Rack_frame_tie') and cy>9:
    for v in cp.data.vertices:v.co.z+=1.03
    for shift in shifts:
     tie=clone(ob,shift)
     if shift<extension:
      for v in tie.data.vertices:v.co.z+=1.03
   elif n.startswith('Downpipe_clamp') and cy>6.4:
    for shift in shifts:clone(ob,shift)
 # Chassis finishes are grade-owned; process wrappers retain their approved skins.
 for ob in list(col.objects):
  g=ob.get('assembly');n=ob.name;changed=False
  for i,m in enumerate(ob.data.materials):
   token=m.get('token');replacement=None
   if g=='Foundation':replacement=concrete
   elif grade==3 and n.startswith('Rounded_dome_head'):replacement=stainless
   elif grade==3 and n.startswith('Head_seating_flange'):replacement=iron
   elif g not in module_groups:
    if token=='Shared_BlueShell':replacement=green
    elif token=='Local_ForgedIron':
     replacement=satin if (grade==3 and g=='Frame') or g in ['Access','Intermediary','SlotSupports','TopClosure'] or n.startswith(('Diagonal_brace','Rear_diagonal')) else coated
     if g=='Frame' and 'flange' in n and not n.startswith('Column_flange'):replacement=green
   if replacement:
    ob.data.materials[i]=replacement;changed=True
  if changed:
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
   ob['g2_finish_changed']=True
  if g=='Foundation':concrete_uv(ob)
 # Grade-specific wrappers share the exact mounting envelope; replace only skin courses.
 for ob in list(col.objects):
  if ob.get('assembly') in module_groups and ob.name.startswith('Generic_cylinder_skin'):bpy.data.objects.remove(ob,do_unlink=True)
 for index in range(1,grade+2):
  b.group='Module'+str(index);bottom=1+5*(index-1)
  band_height=spec['column']['green_band_height_m']
  for ya,yb,m in [(0,band_height,green),(band_height,3.95,stainless if grade==3 else coated)]:
   ob=shell_sector(b,'Generic_cylinder_skin',bottom+ya,bottom+yb,3.975,4,0,math.tau,m)
   ob['g2_finish_changed']=True
   for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 # New capped riser for the additional tier, beside the unchanged bank.
 b.group='Services'
 pipe(b,'G2_upper_service_riser',[(5.45,.46,-1.6),(4.15,.46,-1.6),(4.15,10.5,-1.6),(3.92,10.5,-1.6)],.12,steel)
 ring(b,surf,'G2_upper_service_flange',(5.45,.46,-1.6),(1,0,0),.108,.20,.07,coated,32)
 b.tube('G2_upper_service_blank',[(5.49,.46,-1.6),(5.515,.46,-1.6)],.17,coated)
 for y in [.95,5.8]:b.beam('G2_riser_clamp',(4.5,y,-1.6),(4.15,y,-1.6),.07,coated)
 b.beam('G2_riser_upper_bracket',(4.5,10.8,-1.6),(4.15,10.35,-1.6),.07,coated)
 ring(b,surf,'G2_upper_bay_flange',(3.92,10.5,-1.6),(-1,0,0),.108,.20,.07,coated,32)
 b.tube('G2_upper_bay_blank',[(3.875,10.5,-1.6),(3.85,10.5,-1.6)],.17,coated)
 for ob in list(col.objects):
  if ob.name.startswith(('Gallery_floor','Gallery_tread_rib')):
   lo,hi=bounds(ob);y=hi[1]
   if y<7 and lo[0]<4.31 and hi[0]>3.99 and lo[2]<-1.44 and hi[2]>-1.76:
    cut(ob,b.cyl('New_riser_gallery_bore',(4.15,y,-1.6),.16,.3,steel))
    for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 if grade==3:
  rebuild_hex_frame(b,satin,green,steel,coated)
  # Formed black collar seats on the head flange and follows the spherical shell inside.
  b.group='DomeCap';height=spec['column']['dome_base_ridge_height_m'];base=10.03+extension
  sr=(16+3.5*3.5)/7
  radius_at=lambda h:math.sqrt(sr*sr-(sr-3.5+h)**2)-.006
  profile=[(radius_at(0),0),(4.10,0),(4.14,.04),(4.14,height-.04),(4.10,height),(radius_at(height),height),(radius_at(height*.5),height*.5)]
  n={'near':128,'medium':80,'far':48}[lod];verts=[];faces=[]
  for r,h in profile:
   verts.extend((r*math.cos(i*math.tau/n),base+h,r*math.sin(i*math.tau/n)) for i in range(n))
  for j in range(len(profile)):
   for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,((j+1)%len(profile))*n+(i+1)%n,((j+1)%len(profile))*n+i))
  ob=surf(b,'G3_black_dome_base_ridge',verts,faces,iron,True);ob['g2_finish_changed']=True
  for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
  # Supported electrical enclosure and external conduit; these do not pierce the process shell.
  b.group='Controls';teal=mat('Emissive_LedTeal')
  b.box('Instrument_cabinet',(-5.12,1.02,4.5),(.82,1.2,.48),coated)
  for x in [-5.43,-4.81]:b.beam('Cabinet_leg',(x,.22,4.5),(x,.45,4.5),.09,satin)
  b.box('Cabinet_door',(-5.12,1.03,4.758),(.73,1.08,.035),satin)
  b.box('Control_screen_recess',(-5.12,1.29,4.782),(.47,.24,.02),iron)
  for y in [1.25,1.30,1.35]:b.box('Control_screen_readout',(-5.12,y,4.795),(.35,.015,.009),teal)
  b.beam('Cabinet_handle',(-4.87,.67,4.795),(-4.87,.90,4.795),.027,steel)
  pipe(b,'Instrument_conduit',[(-4.73,1.45,4.5),(-4.73,1.45,4.77),(-4.5,1.45,4.77),(-4.5,16.65,4.77)],.025,steel)
  for y in [1.6,6.6,11.6,16.6]:
   b.beam('Status_bracket',(-4.5,y,4.61),(-4.5,y,4.78),.08,satin)
   b.box('Status_box',(-4.5,y,4.80),(.28,.24,.10),coated)
   b.box('Status_light',(-4.5,y,4.856),(.17,.065,.018),teal)
  for ob in list(b.col.objects):
   if ob.get('assembly')=='Controls':
    for v in ob.data.vertices:
     v.co.x+=1.65;v.co.y-=5.7*math.sqrt(3)/2-4.5
    for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
 # Dome and upper structure move with the grade; receiver datum stays fixed at ground level.
 b.group='DomeCap';sr=(16+3.5*3.5)/7;takeoff=Vector((1.6,(10.03+extension)+math.sqrt(sr*sr-1.6*1.6)-(sr-3.5),0));normal=Vector((1.6,math.sqrt(sr*sr-1.6*1.6),0)).normalized();join=takeoff+normal*.33
 hollow_path(b,'G2_overhead_receiver_pipe',rounded_path([tuple(takeoff-normal*.025),tuple(join),(5.35,join.y,0),(5.35,join.y,2.4),(5.35,2.51,2.4)],.40,12 if lod=='near' else 8),.16,.148,steel)
 return b

def check(b):
 errors=[];count=0
 for ob in b.col.objects:
  lo,hi=bounds(ob);count+=1;limit=13.75+extension if ob.get('assembly')=='DomeCap' else 10+extension
  if any(lo[i]<[-6,0,-6][i]-.002 or hi[i]>[6,limit,6][i]+.002 for i in range(3)):errors.append(ob.name+' exceeds envelope')
  if not ob.data.uv_layers or not ob.data.color_attributes.get('Weathering'):errors.append(ob.name+' lacks surface attributes')
  if ob.get('assembly') in module_groups:
   y=1+5*(int(ob['assembly'][-1])-1)
   if lo[1]<y-.002 or hi[1]>y+4.002:errors.append(ob.name+' exceeds slot height')
  if ob.get('g2_finish_changed') and any(abs(c.color[0]-1)>.0001 for c in ob.data.color_attributes['Weathering'].data):errors.append(ob.name+' dirty upgraded finish')
 # Stair treads must not cut through the perimeter beams on either storey.
 for ob in b.col.objects:
  if not ob.name.startswith('Stair_tread'):continue
  lo,hi=bounds(ob)
  for frame in b.col.objects:
   if not frame.name.startswith(('Perimeter_girder','Stair_opening','Hex_')):continue
   aa,bb=bounds(frame);count+=1
   if all(min(hi[i],bb[i])-max(lo[i],aa[i])>.005 for i in range(3)):errors.append(ob.name+' intersects '+frame.name)
 def tree(ob):return BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons],all_triangles=False)
 delivery=next(ob for ob in b.col.objects if ob.name.startswith('G2_overhead_receiver_pipe'));dt=tree(delivery);lo,hi=bounds(delivery)
 for ob in b.col.objects:
  if ob.get('assembly') not in ['Frame','Access']:continue
  aa,bb=bounds(ob);count+=1
  if all(min(hi[i],bb[i])>max(lo[i],aa[i]) for i in range(3)) and dt.overlap(tree(ob)):errors.append('Delivery pipe intersects '+ob.name)
 riser=next(ob for ob in b.col.objects if ob.name.startswith('G2_upper_service_riser'));rt=tree(riser);lo,hi=bounds(riser)
 for ob in b.col.objects:
  if ob.get('assembly') not in ['Frame','Access']+module_groups:continue
  aa,bb=bounds(ob);count+=1
  if all(min(hi[i],bb[i])>max(lo[i],aa[i]) for i in range(3)) and rt.overlap(tree(ob)):errors.append('New riser intersects '+ob.name)
 if grade==3:
  # New load paths must clear the fixed service risers; bearing joints are intentional.
  service_meshes=[ob for ob in b.col.objects if ob.name.startswith(('Service_riser','G2_upper_service_riser'))]
  for ob in b.col.objects:
   if not ob.name.startswith(('Hex_bearing_spoke','Hex_crown_tie')):continue
   ot=tree(ob)
   for service in service_meshes:
    count+=1
    if ot.overlap(tree(service)):errors.append(ob.name+' intersects '+service.name)
 assert not errors,errors
 return {'checks':count,'failures':errors,'scope':'All-LOD envelopes, slot heights, UV/weathering attributes, changed-finish weathering, stair/frame and receiver-pipe/frame/access and new-riser/frame/access/module intersections. Intended joints touch; not exhaustive structural certification.'}
metrics={};checks={};runtime=[];parents={};sources=[]
variants={'filled':['EmptyBlanks'],'empty':module_groups+['DomeCap']}
for lod in ['near','medium','far']:
 b=build(lod);checks[lod]=check(b);sources.append(b.col);costs={}
 for group in sorted({ob['assembly'] for ob in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src['assembly']!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;ob.data.calc_loop_triangles();costs[group]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]={v:{k:sum(m[k] for g,m in costs.items() if g not in excluded) for k in ['triangles','surfaces']} for v,excluded in variants.items()}
 for m in metrics[lod].values():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces'],m
anchors(spec,runtime)
for variant,excluded in variants.items():
 bpy.ops.object.select_all(action='DESELECT')
 for ob in runtime:
  if (ob.parent.name if ob.parent else ob.name) not in excluded:ob.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in runtime if o.select_get());bpy.ops.export_scene.gltf(filepath=str(out/(asset+'_'+variant+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
# Export the same revised section skin for actual runtime assembly.
bpy.ops.object.select_all(action='DESELECT');copies=[]
for ob in runtime:
 if ob.type=='MESH' and ob.parent.name=='Module1':
  cp=ob.copy();cp.data=ob.data.copy();scene.collection.objects.link(cp);cp.parent=None;cp.name='Section_'+ob.name.split('_')[-1];cp.location.z=-1;cp.select_set(True);copies.append(cp)
anchors(json.loads((doc/'section-contract.json').read_text()),copies)
for ob in copies:ob.select_set(True)
bpy.context.view_layer.objects.active=copies[0];bpy.ops.export_scene.gltf(filepath=str(out/'process_column_section_v2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in copies+runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in old_cols:
 for ob in list(col.objects):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.data.collections.remove(col)
for col in sources:
 col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
 for ob in col.objects:
  if ob.get('assembly')=='EmptyBlanks':ob.hide_render=ob.hide_viewport=True
bpy.data.texts.new(asset+'_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/(asset+'.blend')))
for name,data in [('metrics',metrics),('geometry-checks',{'passed':True,'lods':checks}),('endpoints',{'sockets':spec['sockets']})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')

print(asset.upper()+'_COMPLETE',json.dumps(metrics))
