"""Blender cross-check of the saved material candidates; no source-file mutations."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
base=Path(sys.argv[sys.argv.index('--')+1]);rows=json.loads((base/'selection.json').read_text())['assets']
for row in rows:
 if row['id'] not in ['process_chamber_industrial','gas_storage_g3']:continue
 bpy.ops.wm.open_mainfile(filepath=row['blend']);scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
 scene.render.resolution_x=1100;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
 for o in list(bpy.data.objects):
  if o.type in ['CAMERA','LIGHT']:bpy.data.objects.remove(o,do_unlink=True)
  elif o.get('assembly')=='ChamberHot':o.hide_render=True
 # Preview-only factory category tint, never saved back into the source blend.
 rgb=(.0273,.147,.0482) if row['industry']=='chemistry' else (.0369,.063,.102)
 for mat in bpy.data.materials:
  if not mat.use_nodes:continue
  if mat.get('token') not in ['Shared_BlueShell','Local_CleanEnamel'] and not mat.name.startswith('Chamber_BlueShell'):continue
  nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');socket=bs.inputs['Base Color']
  if socket.is_linked:
   link=socket.links[0];previous=link.from_socket;nt.links.remove(link);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*rgb,1);nt.links.new(previous,mix.inputs[1]);nt.links.new(mix.outputs[0],socket)
  else:socket.default_value=(*rgb,1)
 world=bpy.data.worlds.new('Neutral daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.72,1);world.node_tree.nodes['Background'].inputs[1].default_value=.6;scene.world=world
 high=3.91 if row['id']=='process_chamber_industrial' else 14.8;target=Vector((0,0,high*.48))
 bpy.ops.object.camera_add(location=target+Vector((-20,-27,18)));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=13 if high<5 else 19;scene.camera=cam
 # Fit the full visible silhouette, including the tall relief vent.
 bpy.context.view_layer.update()
 points=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' and not o.hide_render and o.visible_get() for c in o.bound_box]
 inv=cam.matrix_world.inverted();projected=[inv@p for p in points];lo=Vector(tuple(min(p[i] for p in projected) for i in range(3)));hi=Vector(tuple(max(p[i] for p in projected) for i in range(3)))
 cam.location+=cam.matrix_world.to_quaternion()@Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,0));aspect=scene.render.resolution_x/scene.render.resolution_y;cam.data.ortho_scale=max(hi.x-lo.x,(hi.y-lo.y)*aspect)*1.14
 bpy.ops.object.light_add(type='AREA',location=(-6,-8,23));lamp=bpy.context.object;lamp.data.energy=5500;lamp.data.size=12;lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.mesh.primitive_plane_add(size=200);ground=bpy.context.object;ground.location.z=-.01;mat=bpy.data.materials.new('Ground');mat.diffuse_color=(.23,.31,.27,1);ground.data.materials.append(mat)
 scene.render.filepath=str(base/(row['id']+'-blender.png'));bpy.ops.render.render(write_still=True)
