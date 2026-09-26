import bpy,json,numpy as np
from pathlib import Path
out={}
for m in bpy.data.materials:
 if m.name not in ('Workshop_Paint','Workshop_Stainless'):continue
 bs=m.node_tree.nodes.get('Principled BSDF')
 row={'inputs':{k:{'default':list(bs.inputs[k].default_value) if k in ('Base Color','Normal') else bs.inputs[k].default_value,'links':[l.from_node.name+'.'+l.from_socket.name for l in bs.inputs[k].links]} for k in ('Base Color','Roughness','Metallic','Normal')},'images':[]}
 for n in m.node_tree.nodes:
  if n.type!='TEX_IMAGE' or n.image is None:continue
  im=n.image;arr=np.array(im.pixels[:]).reshape(-1,4)[:,:3]
  row['images'].append({'name':im.name,'path':im.filepath,'colorspace':im.colorspace_settings.name,'size':list(im.size),'mean_raw':arr.mean(axis=0).tolist(),'p05_p95_raw':np.percentile(arr,[5,95],axis=0).tolist()})
 out[m.name]=row
Path(__file__).with_name('source-materials.json').write_text(json.dumps(out,indent=2)+'\n')
import struct
R=Path(__file__).resolve().parents[2];raw=(R/'artifacts/machine_tool_g4.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);binary=raw[28+n:]
gltf={}
for mat in doc['materials']:
 if mat['name'] not in ('Workshop_Paint','Workshop_Stainless'):continue
 row={'material':mat};pbr=mat['pbrMetallicRoughness']
 if 'metallicRoughnessTexture' in pbr:
  texture=doc['textures'][pbr['metallicRoughnessTexture']['index']];image=doc['images'][texture['source']];view=doc['bufferViews'][image['bufferView']];start=view.get('byteOffset',0)
  path=R/'review/material-study/exported-paint-orm.png';path.write_bytes(binary[start:start+view['byteLength']]);im=bpy.data.images.load(str(path),check_existing=False);im.colorspace_settings.name='Non-Color';arr=np.array(im.pixels[:]).reshape(-1,4)[:,:3]
  row['orm_mean']=arr.mean(axis=0).tolist();row['orm_p05_p95']=np.percentile(arr,[5,95],axis=0).tolist()
 gltf[mat['name']]=row
Path(__file__).with_name('exported-materials.json').write_text(json.dumps(gltf,indent=2)+'\n')
