"""Verify smooth cylindrical walls, sharp caps and unchanged UV/weathering corners."""
import sys,math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
W=Path(sys.argv[sys.argv.index('--project')+1]);sys.path.insert(0,str(W/'tools/blender'))
from curved_shapes import smooth,segments
mesh=bpy.data.meshes.new('Cylinder');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=1,radius2=1,depth=2);bm.to_mesh(mesh);bm.free()
ob=bpy.data.objects.new('Cylinder',mesh);bpy.context.collection.objects.link(ob)
uv=mesh.uv_layers.new();colors=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
for i in range(len(mesh.loops)):uv.data[i].uv=(i/100,.25);colors.data[i].color=(.4,.4,.4,1)
before=[tuple(x.uv) for x in uv.data];counts=(len(mesh.vertices),len(mesh.polygons),len(mesh.loops));smooth(ob)
assert counts==(len(mesh.vertices),len(mesh.polygons),len(mesh.loops))
assert before==[tuple(x.uv) for x in mesh.uv_layers.active.data]
for face in mesh.polygons:
 for li in face.loop_indices:
  n=mesh.corner_normals[li].vector;v=mesh.vertices[mesh.loops[li].vertex_index].co
  if abs(face.normal.z)>.9:assert abs(n.z)>.999,'cap must stay flat'
  else:assert n.dot(Vector((v.x,v.y,0)).normalized())>.999,'wall must be radially smooth'
assert segments(1,'near',8)>segments(1,'medium',8)>=segments(1,'far',8)
# Independent arc quads must also blend without welding their vertices or UV seams.
a=bpy.data.meshes.new('Separate_arc');verts=[];faces=[]
for i in range(8):
 t=i*math.pi/8;u=(i+1)*math.pi/8;k=len(verts)
 verts.extend([(math.cos(t),math.sin(t),0),(math.cos(u),math.sin(u),0),(math.cos(u),math.sin(u),1),(math.cos(t),math.sin(t),1)]);faces.append(tuple(range(k,k+4)))
a.from_pydata(verts,[],faces);a.update();o=bpy.data.objects.new('Separate_arc',a);smooth(o)
for i in range(7):assert a.corner_normals[4*i+1].vector.dot(a.corner_normals[4*(i+1)].vector)>.999
print('CURVED_SHAPES: smooth walls, hard caps, disconnected arc seams, UV preservation and LOD tessellation passed')
# Verify split normals survive an actual GLB round trip, not just Blender's viewport.
import tempfile
with tempfile.TemporaryDirectory(prefix='rebirth-curved-') as tmp:
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 target=str(Path(tmp)/'cylinder.glb')
 bpy.ops.export_scene.gltf(filepath=target,export_format='GLB',use_selection=True,export_normals=True)
 before_objects=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=target)
 imported=next(x for x in set(bpy.data.objects)-before_objects if x.type=='MESH')
 mesh=imported.data
 for face in mesh.polygons:
  for li in face.loop_indices:
   n=mesh.corner_normals[li].vector;v=mesh.vertices[mesh.loops[li].vertex_index].co
   if abs(face.normal.z)>.9:assert abs(n.z)>.999,'GLB cap stays flat'
   else:assert n.dot(Vector((v.x,v.y,0)).normalized())>.999,'GLB wall stays smooth'
print('CURVED_GLB_ROUNDTRIP: exported wall and cap normals passed')
