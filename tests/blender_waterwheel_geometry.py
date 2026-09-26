"""Sample full-cycle rotor/static clearance on the exported near-LOD GLB.
Also verifies the river envelope and packed image portability; no load-capacity claim.
"""
import sys,math,json
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];glb=Path(args[args.index('--glb')+1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(glb))
root=bpy.data.objects['WheelRotor'];root.rotation_mode='XYZ';rotor=bpy.data.objects['WheelRotor_near'];static=bpy.data.objects['Static_near']
def tree(ob):
 ob.data.calc_loop_triangles()
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True,epsilon=0)
fixed=tree(static);worst=0
for phase in range(72):
 root.rotation_euler.x=phase*math.tau/72;bpy.context.view_layer.update()
 overlaps=tree(rotor).overlap(fixed)
 if overlaps:
  pairs=[]
  for ri,si in overlaps[:8]:
   rt=rotor.data.loop_triangles[ri];st=static.data.loop_triangles[si]
   pairs.append(([tuple(round(a,3) for a in rotor.matrix_world@rotor.data.vertices[i].co) for i in rt.vertices],[tuple(round(a,3) for a in static.matrix_world@static.data.vertices[i].co) for i in st.vertices]))
  raise AssertionError(('rotor/static intersections at phase',phase,len(overlaps),pairs))
 for vertex in rotor.data.vertices:
  p=rotor.matrix_world@vertex.co
  assert -3.001<=p.x<=3.001 and abs(p.y)<=3.001,'horizontal footprint'
  assert -.001+(-1.95 if p.x<-.95 else -.16)<=p.z<=4.01,'river envelope'
for im in bpy.data.images:
 if im.name!='Render Result':assert im.packed_file is not None,('external image',im.name)
print('WATERWHEEL_SWEEP: 72 full-cycle phases; no rotor/static surface intersections; river envelope and packed maps pass')
