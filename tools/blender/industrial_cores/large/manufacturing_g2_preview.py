"""Render one working cycle, sampled every other frame at 12 fps."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
sc=bpy.context.scene
assert sc['model']=='manufacturing_g2'
infeed_only='infeed' in sys.argv
folder=Path('/private/tmp/mg2-infeed' if infeed_only else '/private/tmp/mg2-working')
cam=sc.objects['front'].copy()
cam.data=cam.data.copy()
cam.name='infeed'
sc.collection.objects.link(cam)
n=Vector((.335,-1,.241)).normalized()
cam.location=Vector((2,-54,9.72))+n*220
cam.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=31.2
if infeed_only:
    sc.camera=cam
    sc.frame_set(205)
    sc.cycles.samples=4
    sc.render.resolution_x=1440
    sc.render.resolution_y=1080
    sc.render.filepath=str(Path(bpy.data.filepath).with_name('infeed.png'))
    bpy.ops.render.render(write_still=True)
folder.mkdir(exist_ok=True,parents=True)
sc.render.resolution_x=768
sc.render.resolution_y=576
sc.cycles.samples=2
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.compression=12
sc.render.use_simplify=True
sc.render.simplify_subdivision_render=0
for ob in sc.objects:
    if ob.type=='MESH':
        for mod in ob.modifiers:
            if mod.type=='BEVEL':mod.show_render=False
sc.frame_step=2
for view,start,stop in [('shaft',1,145),('line',145,193),('infeed',193,241),('press',241,301),('printer',301,361),('shaft',361,481)]:
    if infeed_only and view!='infeed':continue
    if 'shaft' in sys.argv and view!='shaft':continue
    sc.camera=sc.objects[view]
    for ob in sc.objects:
        if ob.name.startswith('Turning centre'):ob.hide_render=view=='press'
    sc.frame_start=start
    sc.frame_end=stop-1
    sc.render.filepath=str(folder/'work_')
    bpy.ops.render.render(animation=True)
