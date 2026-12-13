"""Component-aware material refresh; source geometry, pivots and port nodes preserved."""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import industrial_finishes as finishes
ROOT=Path(__file__).resolve().parents[2]

def role(asset,ob,old):
 n=ob.name.split('.')[0];t=old.get('token','');name=n.lower()
 if asset=='process_chamber_industrial':
  if n in ('Foundation_shoe','Powder_pipe_foot','Air_duct_pedestal','Runner_pier'):return 'FineConcrete'
  if old.name.startswith('Chamber_Iron'):
   return 'WorkingSteel' if any(s in name for s in ('shaft','spindle','winch_drum','hinge_pin')) else 'ForgedIron'
  if old.name.startswith('Chamber_BlueShell') and n!='Curved_access_panel':return 'ForgedIron'
  return None
 g=int(asset[-1])
 if t=='Shared_Concrete':return 'FineConcrete'
 if t=='Shared_BlueShell' and g>=2:return 'CleanEnamel'
 if t in ('Accent_CabinetGrey','Local_ControlGrey') and g>=2:
  return 'SheetGrey' if 'valve_house' in name else 'CoatedCabinet'
 if t not in ('Shared_Iron','Shared_IronBrown','Shared_Stainless'):return None
 if any(s in name for s in ('gauge_face','chart','glass')):return None
 if g==1:
  return 'WorkingSteel' if n.startswith(('Guide_rail','GuideRoller_wheel')) else 'ForgedIron'
 if g==2 and ob.get('assembly') in ('OuterLift','InnerLift'):return 'SatinSteel'
 if n.startswith('Hero_Sphere'):return 'SatinSteel'
 if n.startswith(('Hero_OuterLift_lower','Hero_InnerLift_lower')):return 'SheetGrey'
 if any(s in name for s in ('crown','shell','hood')):return 'SatinSteel'
 if any(s in name for s in ('stem','spindle','coupling','guide_rail','roller_wheel')):return 'PolishedMetal' if g==3 else 'WorkingSteel'
 if any(s in name for s in ('header','pipe','manway','takeoff','relief_')):return 'SatinSteel'
 if any(s in name for s in ('motor','skid','leg','cradle')) and g==3:return 'DarkAlloy'
 return 'ForgedIron'

def digest_geometry(obs):
 return hashlib.sha256(json.dumps([(o.name,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],[list(r) for r in o.matrix_world],o.get('assembly')) for o in obs],sort_keys=True).encode()).hexdigest()
def corner_signature(ob,face):
 uv=ob.data.uv_layers.active;col=ob.data.color_attributes.get('Weathering')
 return [(list(uv.data[i].uv) if uv else None,list(col.data[i if col.domain=='CORNER' else ob.data.loops[i].vertex_index].color) if col else None) for i in face.loop_indices]
def cloud(obs):
 # Geometry-only point cloud in Blender world space; material vertex splitting is ignored.
 return sorted(set(tuple(round(v,4) for v in o.matrix_world@p.co) for o in obs for p in o.data.vertices))
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--asset',required=True);parser.add_argument('--source',required=True);parser.add_argument('--output',required=True);a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
 source=Path(a.source).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False);asset=a.asset;chamber=asset=='process_chamber_industrial';tl=2 if chamber else int(asset[-1])+1;family='process_chambers' if chamber else 'gas_storage'
 bpy.ops.wm.open_mainfile(filepath=str(source/(asset+'.blend')))
 cols={lod:next(c for c in bpy.data.collections if c.name.endswith('_'+lod+'_editable')) for lod in ['near','medium','far']}
 reports={};groups={}
 for lod,col in cols.items():
  objects=[o for o in col.objects if o.type=='MESH' and not o.name.startswith('Internal_')];before=digest_geometry(objects);protected=[];decisions=[]
  for ob in objects:
   choices={i:role(asset,ob,m) if m else None for i,m in enumerate(ob.data.materials)}
   for face in ob.data.polygons:
    if not choices.get(face.material_index):protected.append((ob,face.index,corner_signature(ob,face)))
   for i,m in enumerate(ob.data.materials):decisions.append({'object':ob.name,'original':m.name if m else None,'token':m.get('token') if m else None,'finish':choices[i]})
  changed=finishes.apply(objects,ROOT,lambda r:finishes.material(ROOT,r,'power',family,tl),lambda ob,old:role(asset,ob,old),uv_scale=lambda ob,old,r:1 if r=='FineConcrete' else 3,weathering_retention=.65 if tl==2 else .2)
  assert digest_geometry(objects)==before,'Geometry changed during material pass'
  for ob,i,state in protected:assert corner_signature(ob,ob.data.polygons[i])==state,ob.name+' retained surface UV/weathering changed'
  reports[lod]={'geometry_sha256':before,'geometry_preserved':True,'protected_faces_checked':len(protected),'changed_faces':changed,'assignments':decisions}
  groups[lod]={}
  for ob in objects:groups[lod].setdefault(ob.get('assembly','Steel' if chamber else 'Static'),[]).append(ob)
 # Save editable sources before importing the baseline runtime hierarchy.
 for col in cols.values():col.hide_render=col.hide_viewport=col!=cols['near']
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(asset+'.blend')))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(source/(asset+'.glb')));runtime=list(set(bpy.data.objects)-before);bpy.context.view_layer.update();metrics={};parity={}
 for lod in ['near','medium','far']:
  meshes=[o for o in runtime if o.type=='MESH' and o.name.endswith('_'+lod)];original_cloud=cloud(meshes)
  original_tris=0
  for ob in meshes:ob.data.calc_loop_triangles();original_tris+=len(ob.data.loop_triangles)
  for target in meshes:
   group=target.name.rsplit('_',1)[0]
   if not chamber and group=='Power':group='Static'
   assert group in groups[lod],(target.name,list(groups[lod]))
   bpy.ops.object.select_all(action='DESELECT');copies=[]
   for src in groups[lod][group]:
    cp=src.copy();cp.data=src.data.copy();cp.hide_viewport=False;cp.hide_render=False;bpy.context.scene.collection.objects.link(cp);cp.select_set(True);copies.append(cp)
   bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();joined=bpy.context.object
   mesh=joined.data.copy();mesh.transform(target.matrix_world.inverted()@joined.matrix_world);target.data=mesh;bpy.data.objects.remove(joined,do_unlink=True)
  bpy.context.view_layer.update();new_cloud=cloud(meshes)
  # Import/export may differ at 1e-4 rounding boundaries; also check nearest point tolerance below.
  from mathutils.kdtree import KDTree
  kd=KDTree(len(original_cloud))
  for i,p in enumerate(original_cloud):kd.insert(p,i)
  kd.balance();max_error=max(kd.find(p)[2] for p in new_cloud)
  assert max_error<.0003,(asset,lod,max_error)
  reverse=KDTree(len(new_cloud))
  for i,p in enumerate(new_cloud):reverse.insert(p,i)
  reverse.balance();reverse_error=max(reverse.find(p)[2] for p in original_cloud);assert reverse_error<.0003
  triangles=0;surfaces=0
  for ob in meshes:ob.data.calc_loop_triangles();triangles+=len(ob.data.loop_triangles);surfaces+=len(ob.data.materials)
  assert triangles==original_tris,(asset,lod,triangles,original_tris)
  metrics[lod]={'triangles':triangles,'surfaces':surfaces};parity[lod]={'baseline_triangles':original_tris,'max_vertex_error_m':max(max_error,reverse_error),'geometry_preserved':True}
 bpy.ops.object.select_all(action='DESELECT')
 for ob in runtime:ob.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in runtime if o.type=='MESH')
 bpy.ops.export_scene.gltf(filepath=str(out/(asset+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME' if chamber else 'MATERIAL',export_vertex_color_name='Weathering')
 budget=({'near':16000,'medium':8000,'far':4000,'surfaces':None} if chamber else next(r['budget'] for r in json.loads((ROOT/'tools/candidates/gas_storage.json').read_text())['candidates'] if r['id']==asset))
 assert all(v['triangles']<=budget[lod] for lod,v in metrics.items())
 if not chamber:assert all(v['surfaces']<=budget['surfaces'] for v in metrics.values())
 record={'asset':asset,'tech_level':tl,'industry':'metallurgy' if chamber else 'chemistry','source':str(source),'baseline_hashes':{ext:hashlib.sha256((source/(asset+ext)).read_bytes()).hexdigest() for ext in ['.blend','.glb']},'metrics':metrics,'geometry_parity':parity,'surface_review':reports,'production_budget':budget,'production_surface_gate':None if chamber else all(v['surfaces']<=budget['surfaces'] for v in metrics.values()),'blender_version':bpy.app.version_string,'artifacts':{ext:hashlib.sha256((out/(asset+ext)).read_bytes()).hexdigest() for ext in ['.blend','.glb']},'textures':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file},'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'tools/blender/industrial_finishes.py',ROOT/'data/catalog/style_tokens.json']}}
 (out/'manifest.json').write_text(json.dumps(record,indent=2)+'\n');print('FINISH_REFRESH_COMPLETE',asset,json.dumps(metrics),'surface_gate',record['production_surface_gate'])
if __name__=='__main__':main()
