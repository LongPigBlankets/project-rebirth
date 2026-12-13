"""Scoped exhaust material revision of saved editable sources; no geometry edits.
blender -b --python this.py -- --asset exhaust_tower --output NEW_DIR
"""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
from mathutils.kdtree import KDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import industrial_finishes as finishes
from chamber_gasholder_finishes import digest_geometry,corner_signature,cloud
ROOT=Path(__file__).resolve().parents[2]

def role(asset,ob,old):
 n=ob.name.split('.')[0]
 if asset=='exhaust_tower':
  if n in ['Foundation','Masonry_coping','Pier_coping']:return 'FineConcrete'
  if old.name.startswith(('Exhaust_Brown','Exhaust_Iron')):
   return 'WorkingSteel' if any(s in n for s in ['handle','handwheel','Damper_link','Gauge_needle']) else 'ForgedIron'
  return None
 if old.name.startswith('Chimney_PolishedSteel'):return 'SatinSteel' if n.startswith(('Tapered_stack','Hatch_face')) else 'PolishedMetal'
 if old.name.startswith('Chimney_AnchorPads'):return 'FineConcrete'
 if old.name.startswith('Chimney_BrushedFittings'):
  return 'DarkAlloy' if n.startswith(('Ladder','Cage','Steel_anchor','Anchor_gusset','Inlet_support')) else 'SatinSteel'
 return None

def match_soot_to_satin():
 # Keep the authored soot mask and cylindrical UVs, but blend into the new shell finish.
 import numpy as np
 old=bpy.data.materials.get('Chimney_RimSoot');assert old
 nodes=[n for n in old.node_tree.nodes if n.type=='TEX_IMAGE']
 orm=next(n.image for n in nodes if n.image.name.startswith('chimney_soot_orm'))
 w,h=orm.size;rgba=np.array(orm.pixels[:],dtype=np.float32).reshape(h,w,4)
 amount=np.clip((rgba[:,:,1]-.29)/.65,0,1)
 rgb,rough,metal,_=finishes.FINISHES['SatinSteel']
 for n in nodes:
  original=n.image;new=np.ones((h,w,4),dtype=np.float32)
  color=original.name.startswith('chimney_soot_color')
  if color:
   # Recover the existing per-pixel soot tone, preserving its texture.
   pixels=np.array(original.pixels[:],dtype=np.float32).reshape(h,w,4)[:,:,:3]
   linear=np.where(pixels<=.04045,pixels/12.92,((pixels+.055)/1.055)**2.4)
   old_base=np.array([.65,.70,.74])[None,None,:]
   linear=np.clip(linear+(np.array(rgb)[None,None,:]-old_base)*(1-amount[:,:,None]),0,1)
   new[:,:,:3]=np.where(linear<=.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)
  else:
   new[:,:,0]=1;new[:,:,1]=rough*(1-amount)+.94*amount;new[:,:,2]=metal*(1-amount)+.025*amount
  im=bpy.data.images.new('exhaust_satin_soot_'+('color' if color else 'orm'),width=w,height=h,alpha=True)
  im.colorspace_settings.name='sRGB' if color else 'Non-Color';im.pixels.foreach_set(new.ravel());im.pack();n.image=im
 old['finish_role']='Localized soot over SatinSteel; original soot distribution'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def error(a,b):
 kd=KDTree(len(a))
 for i,p in enumerate(a):kd.insert(p,i)
 kd.balance();return max(kd.find(p)[2] for p in b)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--asset',choices=['exhaust_tower','exhaust_chimneys'],required=True);parser.add_argument('--output',required=True)
 a=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);aid=a.asset;grade=1 if aid=='exhaust_tower' else 2;tl=grade+1
 out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
 source=ROOT/'art_source/steelworks/exhaust'/f'{aid}.blend';baseline=ROOT/'assets/buildings/steelworks/exhaust'/f'{aid}.glb'
 bpy.ops.wm.open_mainfile(filepath=str(source))
 if grade==2:match_soot_to_satin()
 cols={lod:next(c for c in bpy.data.collections if c.name.endswith('_'+lod+'_editable')) for lod in ['near','medium','far']}
 reports={};parts={}
 for lod,col in cols.items():
  obs=[o for o in col.objects if o.type=='MESH'];before=digest_geometry(obs);protected=[];decisions=[]
  for ob in obs:
   choices={i:role(aid,ob,m) if m else None for i,m in enumerate(ob.data.materials)}
   for f in ob.data.polygons:
    if not choices.get(f.material_index):protected.append((ob,f.index,corner_signature(ob,f)))
   for i,m in enumerate(ob.data.materials):decisions.append({'object':ob.name,'original':m.name if m else None,'finish':choices[i]})
  changed=finishes.apply(obs,ROOT,lambda r:finishes.material(ROOT,r,'power','exhaust',tl),lambda o,m:role(aid,o,m),uv_scale=lambda o,m,r:1 if r=='FineConcrete' else 3,weathering_retention=.65 if grade==1 else .12)
  assert changed>0
  assert digest_geometry(obs)==before,'Geometry changed'
  for ob,i,state in protected:assert corner_signature(ob,ob.data.polygons[i])==state,ob.name+' untouched UV/weathering changed'
  reports[lod]={'geometry_preserved':True,'geometry_sha256':before,'protected_faces_checked':len(protected),'changed_faces':changed,'assignments':decisions};parts[lod]=obs
 for lod,col in cols.items():col.hide_render=col.hide_viewport=lod!='near'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/f'{aid}.blend'))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(baseline));runtime=list(set(bpy.data.objects)-before);bpy.context.view_layer.update()
 marker_matrices={o.name:[list(r) for r in o.matrix_world] for o in runtime if o.type=='EMPTY'}
 metrics={};parity={}
 for lod in ['near','medium','far']:
  targets=[o for o in runtime if o.type=='MESH' and o.name.endswith('_'+lod)];assert len(targets)==1
  target=targets[0];old_cloud=cloud(targets);target.data.calc_loop_triangles();old_tris=len(target.data.loop_triangles)
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in parts[lod]:
   cp=src.copy();cp.data=src.data.copy();cp.hide_viewport=False;cp.hide_render=False;bpy.context.scene.collection.objects.link(cp);cp.select_set(True);copies.append(cp)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();joined=bpy.context.object
  mesh=joined.data.copy();mesh.transform(target.matrix_world.inverted()@joined.matrix_world);target.data=mesh;bpy.data.objects.remove(joined,do_unlink=True)
  bpy.context.view_layer.update();new_cloud=cloud(targets);max_error=max(error(old_cloud,new_cloud),error(new_cloud,old_cloud));assert max_error<.0003,(lod,max_error)
  target.data.calc_loop_triangles();triangles=len(target.data.loop_triangles);surfaces=len(target.data.materials)
  assert triangles==old_tris,(lod,triangles,old_tris)
  assert triangles<{'near':16000,'medium':8000,'far':4000}[lod]
  assert surfaces<=(6 if grade==1 else 7),(lod,surfaces)
  metrics[lod]={'triangles':triangles,'surfaces':surfaces};parity[lod]={'baseline_triangles':old_tris,'max_vertex_error_m':max_error}
 assert marker_matrices=={o.name:[list(r) for r in o.matrix_world] for o in runtime if o.type=='EMPTY'}
 bpy.ops.object.select_all(action='DESELECT')
 for ob in runtime:ob.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in runtime if o.type=='MESH')
 bpy.ops.export_scene.gltf(filepath=str(out/f'{aid}.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
 paths=[Path(__file__),ROOT/'tools/blender/industrial_finishes.py',ROOT/'tools/blender/chamber_gasholder_finishes.py',ROOT/'data/catalog/style_tokens.json',ROOT/'docs/asset-workflow/reviews/exhaust-finishes/BRIEF.md']
 record={'id':aid,'grade':grade,'visual_tech_level':tl,'height_max':8 if grade==1 else 11.3,'footprint_m':[6,6],'baseline':str(baseline),'baseline_hashes':{'blend':sha(source),'glb':sha(baseline)},'metrics':metrics,'geometry_parity':parity,'surface_review':reports,'blender_version':bpy.app.version_string,'artifacts':{ext:sha(out/(aid+ext)) for ext in ['.blend','.glb']},'textures':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file},'sources':{str(p.relative_to(ROOT)):sha(p) for p in paths}}
 (out/'manifest.json').write_text(json.dumps(record,indent=2)+'\n');print('EXHAUST_FINISH_COMPLETE',aid,json.dumps(metrics))
if __name__=='__main__':main()
