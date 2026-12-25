"""Render a silent demonstration from the animated mounted Blender scene."""
import bpy
from mathutils import Vector
from pathlib import Path

scene=bpy.context.scene
assert scene['model']=='manufacturing_with_forming'
camera=scene.objects['line']
scene.camera=camera
direction=Vector((-.165,-1,1.91)).normalized()
camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
for frame,x,y,size in [(1,8,2.7,15.5),(44,8,2.7,15.5),(96,2,2.4,29.5),
                       (130,3.47,2.36,33.7),(167,8.84,2.02,32.9),(204,12.2,1.98,25.5)]:
    camera.location=Vector((x-40,y+30,2.1))+direction*175
    camera.keyframe_insert(data_path='location',frame=frame)
    camera.data.ortho_scale=size
    camera.data.keyframe_insert(data_path='ortho_scale',frame=frame)
scene.render.resolution_x,scene.render.resolution_y=1152,648
scene.render.resolution_percentage=100
scene.cycles.samples=3
scene.cycles.max_bounces=2
scene.render.use_persistent_data=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.compression=12
scene.frame_step=2
scene.render.filepath='/private/tmp/forming-frames/'
# Check both loaded trays in the actual mounted copy.
scene.frame_set(204)
assert all(abs(scene.objects['Carrier %d'%i].matrix_world.translation.x-x)<.001
           for i,x in enumerate((-26.594,-19.35)))
bpy.ops.render.render(animation=True)
