"""Blender integration regression for mixed-material mesh edits and instancing safety."""
import sys
from pathlib import Path
import bpy
project=Path(sys.argv[sys.argv.index('--project')+1]);sys.path.insert(0,str(project/'tools/blender'))
import industrial_finishes as finishes

def material(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m['token']='Local_'+name
 return m
old=material('Old');untouched=material('Untouched')
mesh=bpy.data.meshes.new('Mixed');mesh.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0),(2,0,0),(2,1,0)],[],[(0,1,2,3),(1,4,5,2)])
mesh.materials.append(old);mesh.materials.append(untouched);mesh.polygons[1].material_index=1
uv=mesh.uv_layers.new()
for i,d in enumerate(uv.data):d.uv=(i*.1,.4)
attr=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
for x in attr.data:x.color=(.5,.5,.5,1)
attr.data[0].color=(1,.1,.05,1) # semantic colour must survive even on a changed surface
point=mesh.color_attributes.new(name='PointTest',type='FLOAT_COLOR',domain='POINT')
for x in point.data:x.color=(.5,.5,.5,1)
a=bpy.data.objects.new('A',mesh);b=bpy.data.objects.new('B',mesh)
before_uv=[tuple(d.uv) for d in uv.data];before_colour=[tuple(d.color) for d in attr.data]
choose=lambda ob,m:'SatinSteel' if m==old else None
assert finishes.apply([a],project,material,choose,uv_scale=2,weathering_retention=.2)==1
assert a.data!=b.data
for i in range(8):
 expected=tuple(v*2 for v in before_uv[i]) if i<4 else before_uv[i]
 assert all(abs(x-y)<1e-6 for x,y in zip(a.data.uv_layers.active.data[i].uv,expected))
 if i==0 or i>=4:assert tuple(a.data.color_attributes['Weathering'].data[i].color)==before_colour[i]
 else:assert abs(a.data.color_attributes['Weathering'].data[i].color[0]-.9)<1e-6
 assert tuple(b.data.uv_layers.active.data[i].uv)==before_uv[i]
assert finishes.apply([a],project,material,choose,uv_scale=2,weathering_retention=.2)==0
# POINT attributes: vertices shared with untouched faces must not change.
b.data.color_attributes.remove(b.data.color_attributes['Weathering']);b.data.color_attributes['PointTest'].name='Weathering'
assert finishes.apply([b],project,material,choose,weathering_retention=.2)==1
for i in (1,2,4,5):assert abs(b.data.color_attributes['Weathering'].data[i].color[0]-.5)<1e-6
for i in (0,3):assert abs(b.data.color_attributes['Weathering'].data[i].color[0]-.9)<1e-6
print('FINISH_GUARDS: mixed faces, semantic colours, shared vertices, mesh copies, idempotence passed')

working=finishes.material(project,"WorkingSteel","power","mechanical_transmission",2)
assert working["token"]=="Local_WorkingSteel" and working["finish_label"]
assert finishes.material(project,"WorkingSteel","power","mechanical_transmission",2)==working
for family,tl in [("machine_tool",2),("mechanical_transmission",1)]:
 try: finishes.material(project,"WorkingSteel","power",family,tl)
 except ValueError: pass
 else: raise AssertionError("Legacy finish factory bypassed eligibility")
print("FINISH_ELIGIBILITY: legacy token factory, labels and family/TL guards passed")

# Concrete projection ignores inherited UV size and object scale; unrelated faces survive.
cmesh=mesh.copy();c=bpy.data.objects.new('ConcreteAndBrick',cmesh)
cmesh.materials[0]=old;cmesh.materials[1]=untouched
bpy.context.scene.collection.objects.link(c);c.scale=(2,3,1);bpy.context.view_layer.update()
before=[tuple(d.uv) for d in cmesh.uv_layers.active.data]
assert finishes.apply([c],project,material,lambda ob,m:'FineConcrete' if m==old else None,uv_scale=19,weathering_retention=.8)==1
for face in c.data.polygons:
 for li in face.loop_indices:
  expected=tuple((c.matrix_world @ c.data.vertices[c.data.loops[li].vertex_index].co)[j]*.24 for j in (0,1)) if face.index==0 else before[li]
  assert all(abs(x-y)<1e-6 for x,y in zip(c.data.uv_layers.active.data[li].uv,expected))
print('CONCRETE_UV: world metre scale and untouched brick faces passed')
