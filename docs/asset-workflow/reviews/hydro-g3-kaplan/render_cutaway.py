"""Normal inspection image plus a saved-phase rotor sequence, never a runtime water simulation."""
from pathlib import Path
import sys
project=Path(sys.argv[sys.argv.index('--project')+1])
exec(compile((project/'tools/blender/review_render.py').read_text(),'review_render','exec'))
rotor=bpy.data.objects['KaplanRotor'];rotor.rotation_mode='XYZ'
# A closer view of the runner from the inlet side, keeping the guide vanes visible.
target=Vector((-1.52,0,1.05));camera.data.type='ORTHO';camera.data.ortho_scale=3.4
camera.location=target+Vector((-1,-1,1.2)).normalized()*12
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=900;scene.render.resolution_y=700
for phase in range(12):
 rotor.rotation_euler.x=phase*math.tau/12
 scene.render.filepath=str(out/('runner-%02d.png'%phase));bpy.ops.render.render(write_still=True)
print('CUTAWAY_PHASES: 12 saved-phase positions')
