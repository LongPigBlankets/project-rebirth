"""Deterministic portable PBR for the G1 timber, slate and paving. No baked lighting."""
from pathlib import Path
import sys
import bpy
import numpy as np
ROLES={'ElectrolyserTimber':([.115,.060,.026],.84),'ElectrolyserSlate':([.075,.086,.083],.86),'ElectrolyserPaving':([.235,.218,.182],.91)}
def generate(project):
 dest=Path(project)/'assets/materials/electrolyser';dest.mkdir(parents=True,exist_ok=True)
 n=512;rng=np.random.default_rng(11426);x,y=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
 def noise(w,h):
  grid=rng.uniform(-1,1,(h,w));u=x*w;v=y*h;ix=u.astype(int);iy=v.astype(int);fx=u-ix;fy=v-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
  return (grid[iy%h,ix%w]*(1-fx)+grid[iy%h,(ix+1)%w]*fx)*(1-fy)+(grid[(iy+1)%h,ix%w]*(1-fx)+grid[(iy+1)%h,(ix+1)%w]*fx)*fy
 def save(path,arr,color=False):
  if arr.ndim==2:arr=np.repeat(arr[:,:,None],3,axis=2)
  if color:arr=np.where(arr<=.0031308,arr*12.92,1.055*np.power(np.clip(arr,0,1),1/2.4)-.055)
  rgba=np.ones((n,n,4),np.float32);rgba[:,:,:3]=np.clip(arr,0,1);im=bpy.data.images.new(path.stem,width=n,height=n);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel());im.filepath_raw=str(path);im.file_format='PNG';im.save();bpy.data.images.remove(im)
 for name,(rgb,rough) in ROLES.items():
  broad=noise(5,7);fine=noise(80,80);grain=rng.uniform(-1,1,(n,n))
  if name.endswith('Timber'):
   fibres=noise(140,5);bands=np.sin((x*48+noise(4,7)*.18)*np.pi*2)
   detail=.25*noise(15,4)+.17*fibres+.09*bands+.04*grain;relief=fibres*.5+bands*.15+grain*.1
  elif name.endswith('Slate'):
   detail=.20*broad+.09*noise(21,35)+.045*grain;relief=noise(40,65)*.65+grain*.17
  else:
   detail=.16*broad+.09*fine+.04*grain;relief=fine*.6+grain*.2
  color=np.array(rgb)[None,None,:]*(1+detail[:,:,None]);r=np.clip(rough+detail*.2,.2,.98)
  dy,dx=np.gradient(relief);normal=np.stack((-dx*.65,-dy*.65,np.ones_like(dx)),axis=2);normal/=np.linalg.norm(normal,axis=2)[:,:,None]
  save(dest/(name+'_color.png'),color,True);save(dest/(name+'_roughness.png'),r);save(dest/(name+'_normal.png'),normal*.5+.5)
 (dest/'README.md').write_text('G1 electrochemical host finishes. Generated locally by tools/blender/electrolyser_finishes.py; seed11426,512px colour/roughness/normal maps. Colour is sRGB; data maps linear. No image API or baked lighting.\n')
def bind(mat,project,name):
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 for suffix in ('color','roughness','normal'):
  im=bpy.data.images.load(str(Path(project)/'assets/materials/electrolyser'/f'{name}_{suffix}.png'),check_existing=True);im.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color';im.pack();tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
  if suffix=='normal':
   node=nt.nodes.new('ShaderNodeNormalMap');node.inputs['Strength'].default_value=.35;nt.links.new(tex.outputs['Color'],node.inputs['Color']);nt.links.new(node.outputs[0],bs.inputs['Normal'])
  else:nt.links.new(tex.outputs['Color'],bs.inputs['Base Color' if suffix=='color' else 'Roughness'])
if __name__=='__main__':generate(sys.argv[sys.argv.index('--project')+1])
