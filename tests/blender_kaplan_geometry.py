"""Check actual imported GLB bores and a complete rotor revolution."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];glb=Path(args[args.index('--glb')+1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(glb))
static=bpy.data.objects['Static_near'];rotor=bpy.data.objects['KaplanRotor'];moving=bpy.data.objects['KaplanRotor_near']
rotor.rotation_mode='XYZ'
def tree(ob):
 ob.data.calc_loop_triangles();return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
fixed=tree(static)
for k in range(72):
 rotor.rotation_euler.x=k*math.tau/72;bpy.context.view_layer.update()
 assert not tree(moving).overlap(fixed),('rotor/static intersection',k)
# These short rays pass through full-size real pipe mouths, including their semantic bands.
for k in range(24):
 a=k*math.tau/24
 for r in (0,.30,.55):
  start=Vector((-3.01,-r*math.sin(a),1.05+r*math.cos(a)))
  assert fixed.ray_cast(start,Vector((1,0,0)),.25)[0] is None,('intake obstructed',k,r)
  start=Vector((r*math.cos(a),-3.01,1.05+r*math.sin(a)))
  assert fixed.ray_cast(start,Vector((0,1,0)),.25)[0] is None,('discharge obstructed',k,r)
# The normal asset must expose its runner from the front, retaining the rear shell.
# Test every runtime LOD, not an inspection-only derivative.
rotor.rotation_euler.x=0;bpy.context.view_layer.update()
for lod in ('near','medium','far'):
 fixed_lod=tree(bpy.data.objects['Static_'+lod]);moving_lod=tree(bpy.data.objects['KaplanRotor_'+lod])
 front=Vector((-1.54,-2.0,1.05));direction=Vector((0,1,0))
 visible=moving_lod.ray_cast(front,direction,4)
 obstruction=fixed_lod.ray_cast(front,direction,4)
 assert visible[0] is not None,('runner missing from front',lod)
 assert obstruction[0] is None or visible[3]<obstruction[3],('front runner occluded',lod)
 back=Vector((-1.54,2.0,1.05));direction=Vector((0,-1,0))
 shell=fixed_lod.ray_cast(back,direction,4);blade=moving_lod.ray_cast(back,direction,4)
 assert shell[0] is not None and blade[0] is not None and shell[3]<blade[3],('rear casing missing',lod)
for image in bpy.data.images:
 if image.name!='Render Result':assert image.packed_file is not None,('unpacked texture',image.name)
print('KAPLAN_GEOMETRY: 72 rotor phases and 144 pipe-mouth rays passed; all-LOD front visibility/rear shell checks passed; textures packed')
