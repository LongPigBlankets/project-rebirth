"""Render-only material/lighting ablation. Never writes the candidate BLEND or GLB."""
from pathlib import Path
import sys,json,math
import bpy,numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
source=(R/'review/render_tinted.py').read_text().split('for view in [v for')[0]
exec(compile(source,'review_setup','exec'))
camera.data.type='ORTHO';camera.data.ortho_scale=14.5
camera.location=center+Vector((-1,-1,1)).normalized()*(radius*4+14.5*2+10)
camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.clip_end=radius*12+14.5*4+40
scene.render.resolution_x=1200;scene.render.resolution_y=900
# Diagnostic texture statistics, read from source maps without modifying them.
stats={}
for suffix in ('color','roughness','normal'):
 path=Path(args.project,'assets/buildings/steelworks/chamber/process_chamber_industrial_Pilot_Chamber_BlueShell_'+suffix+'.png')
 im=bpy.data.images.load(str(path),check_existing=False)
 im.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'
 arr=np.asarray(im.pixels[:],dtype=np.float32).reshape(-1,4)[:,:3]
 stats[suffix]={'dimensions':list(im.size),'colorspace':im.colorspace_settings.name,'mean':arr.mean(axis=0).tolist(),'percentiles':np.percentile(arr,[5,95],axis=0).tolist()}
# Directional environment with the same mean RGB and strength as the baseline.
w,h=1024,512;u=(np.arange(w)+.5)/w*2*np.pi;v=(np.arange(h)+.5)/h*np.pi
xx=np.sin(v)[:,None]*np.cos(u)[None,:];yy=np.sin(v)[:,None]*np.sin(u)[None,:];zz=np.cos(v)[:,None]*np.ones((1,w))
wrap=lambda a,b:np.arctan2(np.sin(a-b),np.cos(a-b))
field=.14+.20*(zz+1)/2
for angle,strength,width in ((.3,2.8,.34),(3.3,1.6,.22)):
 field+=strength*np.exp(-(wrap(u[None,:],angle)/width)**8)*np.exp(-((v[:,None]-1.15)/.62)**8)
weights=np.sin(v)[:,None];mean=float(np.sum(field*weights)/np.sum(np.broadcast_to(weights,field.shape)))
field/=mean
pixels=np.ones((h,w,4),np.float32);pixels[:,:,:3]=field[:,:,None]*np.array([.36,.40,.39])
im=bpy.data.images.new('Diagnostic_directional_environment',width=w,height=h,float_buffer=True)
im.pixels.foreach_set(pixels.ravel());im.update()
world=scene.world.node_tree;bg=world.nodes.get('Background');env=world.nodes.new('ShaderNodeTexEnvironment');env.image=im
worldlink=None
for mode in ('baseline','lighting-only','combined','materials-only'):
 if mode=='lighting-only':worldlink=world.links.new(env.outputs['Color'],bg.inputs['Color'])
 if mode=='combined':
  for m in bpy.data.materials:
   if not m.use_nodes:continue
   token=TOKENS.token_for_name(m.name);nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
   if not bs:continue
   if token=='Shared_BlueShell':
    tint=next(n for n in nt.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY')
    incoming=tint.inputs[1].links[0].from_socket
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.10;mix.inputs[1].default_value=(.5,.5,.5,1)
    nt.links.new(incoming,mix.inputs[2]);nt.links.new(mix.outputs[0],tint.inputs[1])
    for link in list(bs.inputs['Roughness'].links):nt.links.remove(link)
    bs.inputs['Roughness'].default_value=.40;bs.inputs['Metallic'].default_value=0
    for n in nt.nodes:
     if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.035
   if token=='Shared_Stainless':
    bs.inputs['Base Color'].default_value=(.56,.58,.60,1);bs.inputs['Metallic'].default_value=1
    uv=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(2,180,1)
    nt.links.new(uv.outputs['UV'],mapping.inputs[0]);noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2;nt.links.new(mapping.outputs[0],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.24;ramp.inputs['To Max'].default_value=.36;nt.links.new(noise.outputs['Fac'],ramp.inputs['Value']);nt.links.new(ramp.outputs[0],bs.inputs['Roughness'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.10;bump.inputs['Distance'].default_value=.0003;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 if mode=='materials-only':world.links.remove(worldlink)
 scene.render.filepath=str(out/(mode+'.png'));bpy.ops.render.render(write_still=True)
(out/'study.json').write_text(json.dumps({'scope':'Render-only diagnostic; no candidate material changes exported or installed','geometry':'unchanged G4 g4-06','paint_source_maps':stats,'paint_trial':{'albedo_variation_fraction':.10,'roughness':.40,'metallic':0,'normal_scale':.035},'stainless_trial':{'base_color_linear':[.56,.58,.60],'metallic':1,'roughness_range':[.24,.36],'detail':'UV-based directional roughness and fine bump; would require baked maps and per-part grain alignment for GLB'},'lighting_trial':'Directional environment; solid-angle mean RGB equals baseline [0.36,0.40,0.39]; same world strength, sun, camera, exposure and Standard view transform. No local reflection probes added.','reference_caveat':'Generated reference has no measurable BRDF or known physical light rig; this is a visual comparison.'},indent=2)+'\n')
