"""Render a second, long-lens view of the open frame to match the wide concept."""
import bpy
from mathutils import Vector
from pathlib import Path

sc=bpy.context.scene
assert sc['model']=='manufacturing'
cam=sc.camera
cam.data.type='PERSP'
cam.data.sensor_fit='HORIZONTAL'
axis=Vector((.414,-1,.351)).normalized()
cam.location=Vector((0,0,6))+axis*219
cam.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
inv=cam.matrix_world.inverted()
def projected():
    for ob in sc.objects:
        if ob.type!='MESH' or ob.name=='Ground' or ob.hide_render:continue
        matrix=inv@ob.matrix_world
        for v in ob.data.vertices:
            x,y,z=matrix@v.co
            yield -x/z,-y/z
xs,ys=zip(*projected())
width=max(xs)-min(xs)
height=max(ys)-min(ys)
span=width*1.095
cam.data.lens=cam.data.sensor_width/span
cam.data.shift_x=(max(xs)+min(xs))/(2*span)
cam.data.shift_y=(max(ys)+min(ys))/(2*span)
sc.render.resolution_x=2540
sc.render.resolution_y=round(2540*height/width)
sc.render.filepath=str(Path(bpy.data.filepath).with_name('comparison.png'))
bpy.ops.render.render(write_still=True)
