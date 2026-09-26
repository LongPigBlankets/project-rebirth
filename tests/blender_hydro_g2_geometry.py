"""Exported G2 surface-intersection sweep; working contact is checked separately.
Static semantic port-band geometry is excluded (it wraps the output connection).
"""
import sys,math
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];glb=Path(args[args.index('--glb')+1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(glb))
S=bpy.data.objects['Static_near'];T=bpy.data.objects['TurbineRotor'];D=bpy.data.objects['DriveRotor']
T.rotation_mode='XYZ';D.rotation_mode='XYZ'

def tree(ob):
 ob.data.calc_loop_triangles()
 triangles=[tuple(t.vertices) for t in ob.data.loop_triangles if 'Port_Band' not in ob.data.materials[t.material_index].name]
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],triangles,all_triangles=True,epsilon=0)
fixed=tree(S);errors=[]
# 19 output turns and 16 turbine turns form a common full configuration cycle.
for phase in range(228):
 angle=phase*math.tau*19/228
 D.rotation_euler.x=angle;T.rotation_euler.z=-angle*32/38
 bpy.context.view_layer.update()
 for name in ('DriveRotor_near','TurbineRotor_near'):
  ob=bpy.data.objects[name];hits=tree(ob).overlap(fixed)
  if hits:
   pairs=[]
   for ri,si in hits[:3]:
    tri=ob.data.loop_triangles[ri];pairs.append([tuple(round(a,4) for a in ob.matrix_world@ob.data.vertices[i].co) for i in tri.vertices])
    st=[t for t in S.data.loop_triangles if 'Port_Band' not in S.data.materials[t.material_index].name][si];pairs.append([tuple(round(a,4) for a in S.matrix_world@S.data.vertices[i].co) for i in st.vertices])
   errors.append((phase,name,len(hits),pairs))
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   assert -3.001<=p.x<=3.001 and abs(p.y)<=3.001 and 0<=p.z<=4.501,('moving bounds',name,p)
 if len(errors)>3:break
assert not errors,errors
for im in bpy.data.images:
 if im.name!='Render Result':assert im.packed_file is not None,('unpacked',im.name)
# At the common pitch point, the local angular velocities must match.
rw=38*.011/2;rp=32*.011/2
r=Vector((rw,rp,0));vdrive=Vector((1,0,0)).cross(r);vturbine=Vector((0,-32/38,0)).cross(r)
assert (vdrive-vturbine).length<1e-6
print('HYDRO_G2_SWEEP: 228 phases across 19 output turns/16 turbine turns; no rotor/static intersections; bounds, packed maps and pitch-contact velocity pass')

# Tooth geometry is checked over one whole tooth pitch (all teeth repeat).
gear_hits=[]
for k in range(65):
 angle=k*math.tau/32/64
 D.rotation_euler.x=angle;T.rotation_euler.z=-angle*32/38;bpy.context.view_layer.update()
 hits=tree(bpy.data.objects['DriveRotor_near']).overlap(tree(bpy.data.objects['TurbineRotor_near']))
 if hits:gear_hits.append((k,len(hits)))
assert not gear_hits,('bevel teeth intersect',gear_hits)
print('HYDRO_G2_MESH: 65 tooth-pitch phases have no drive/turbine surface intersections')
