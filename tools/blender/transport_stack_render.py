import bpy,sys
from pathlib import Path
from mathutils import Vector
folder=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.open_mainfile(filepath=str(folder/'mixed_utilities.blend'))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=800;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Review daylight');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.72,1);world.node_tree.nodes['Background'].inputs[1].default_value=.6
bpy.ops.object.camera_add(location=(-10,-16,10));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,3.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=9.4;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-3,-4,12));lamp=bpy.context.object;lamp.data.energy=1700;lamp.data.shape='DISK';lamp.data.size=8;lamp.rotation_euler=(Vector((0,0,3))-lamp.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200);plane=bpy.context.object;plane.location.z=-.01;mat=bpy.data.materials.new('Review ground');mat.diffuse_color=(.23,.31,.27,1);plane.data.materials.append(mat)
scene.render.filepath=str(folder/'blender-mixed.png');bpy.ops.render.render(write_still=True)
