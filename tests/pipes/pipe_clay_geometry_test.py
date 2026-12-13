"""Inspect G1 exported cloth/shell clearance and continuous lead lining."""
import argparse,json,sys,math
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--build',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.build);m=json.loads((root/'manifest.json').read_text());checks=0;fail=[]
def test(ok,label):
 global checks
 checks+=1
 if not ok and len(fail)<30:fail.append(label)
def xyz(p):return Vector((p[0],-p[2],p[1]))
def near(p,a,b):
 d=b-a;return a+d*max(0,min(1,(p-a).dot(d)/max(1e-12,d.length_squared)))
for kind,record in m['assets'].items():
 if 'lods' not in record or kind.startswith(('grade_','joint_','support_')) or kind in ('bank_rack','riser_braces'):continue
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/(kind+'.glb')))
 vertices=[];clay=[];lead=[];cloth=[]
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or not ob.name.endswith('_near'):continue
  base=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices);ob.data.calc_loop_triangles()
  for face in ob.data.loop_triangles:
   name=ob.data.materials[face.material_index].name;indices=tuple(base+i for i in face.vertices)
   if name=='Pipe_Clay':clay.append(indices)
   if name=='Pipe_Lead':lead.append(indices)
   if name in ('Pipe_ContentsCloth','Pipe_HempString'):cloth.append(indices)
 clay_tree=BVHTree.FromPolygons(vertices,clay,all_triangles=True);lead_tree=BVHTree.FromPolygons(vertices,lead,all_triangles=True)
 paths=[[xyz(p) for p in path['points']] for path in record.get('paths',[])]
 if kind in ('tee','cross'):paths=[[xyz((-1,.65,0)),xyz((1,.65,0))],[xyz((0,.65,-1 if kind=='cross' else 0)),xyz((0,.65,1))]]
 segments=[(a,b) for path in paths for a,b in zip(path,path[1:])]
 if not segments:continue
 for tri in cloth[::5]:
  for point in [vertices[i] for i in tri]+[sum((vertices[i] for i in tri),Vector())/3]:
   c=min((near(point,a,b) for a,b in segments),key=lambda c:(point-c).length_squared);r=(point-c).length;d=(point-c).normalized()
   hit=clay_tree.ray_cast(c+d*.20,-d,.20)
   test(hit[0] is not None and r>=(hit[0]-c).length-.0005,kind+' cloth penetrates clay at '+str(tuple(point)))
 for a,b in segments:
  tangent=(b-a).normalized();up=Vector((0,0,1));up-=tangent*up.dot(tangent)
  if up.length<.01:up=Vector((0,1,0))
  up.normalize();side=tangent.cross(up)
  for j in range(max(1,math.ceil((b-a).length/.14))):
   c=a.lerp(b,(j+.5)/max(1,math.ceil((b-a).length/.14)))
   if kind in ('tee','cross') and abs(c.x)<.23 and abs(c.y)<.23:continue
   for k in range(8):
    d=up*math.cos(k*math.tau/8+.137)+side*math.sin(k*math.tau/8+.137);hit=lead_tree.ray_cast(c,d,.10)
    test(hit[0] is not None and .066<hit[3]<.081,kind+' continuous lead lining '+str(tuple(c))+' distance '+str(hit[3]))
# The assembled riser must support bare clay, not cut through a socket or cloth.
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/'review_upward_feed.glb'))
vertices=[];clay=[];metal=[]
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 base=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices);ob.data.calc_loop_triangles()
 for face in ob.data.loop_triangles:
  name=ob.data.materials[face.material_index].name;ids=tuple(base+i for i in face.vertices)
  if name=='Pipe_Clay':clay.append(ids)
  if name=='Pipe_ForgedIron' and ob.name.startswith('riser_braces'):metal.append(ids)
tree=BVHTree.FromPolygons(vertices,clay,all_triangles=True)
for tri in metal:
 for p in [vertices[i] for i in tri]+[sum((vertices[i] for i in tri),Vector())/3]:
  if not 1<p.z<4:continue
  centre=Vector((0,0,p.z));radial=p-centre
  if not .085<radial.length<.15:continue
  d=radial.normalized();hit=tree.ray_cast(centre+d*.2,-d,.2)
  test(hit[0] is not None and radial.length>=(hit[0]-centre).length-.0005,'Riser clamp/tie penetrates clay socket')
# Check actual assembled saddle metal against clay sockets and cloth, not only
# fluid-path clearance. The lower-half bearing may touch but must not cut in.
from mathutils import Matrix
for kind in ['review_straight_200','review_tee','review_corner','review_cross','review_branching_network','review_connector_bank','review_upward_feed','review_pillars_2','clear_span_5m']:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/(kind+'.glb')))
 vertices=[];shell=[];metal=[];segments=[]
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or ob.name.endswith(('_medium','_far')):continue
  base=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices);ob.data.calc_loop_triangles()
  for face in ob.data.loop_triangles:
   name=ob.data.materials[face.material_index].name;ids=tuple(base+i for i in face.vertices)
   if name=='Pipe_Clay' or name=='Pipe_ContentsCloth' or name.startswith('Cloth_') or name=='Pipe_HempString':shell.append(ids)
   if name in ['Pipe_ForgedIron','Pipe_WorkingSteel']:metal.append(ids)
 for part,pos,rotation,good in m['assets'][kind].get('placements',[(kind,[0,0,0],0,'water')]):
  matrix=Matrix.Rotation(-math.radians(rotation),4,'Z');paths=[p['points'] for p in m['assets'][part].get('paths',[])]
  if part in ('tee','cross'):paths+=[[[-1,.65,0],[1,.65,0]],[[0,.65,-1 if part=='cross' else 0],[0,.65,1]]]
  for path in paths:
   points=[matrix@xyz(p)+xyz(pos) for p in path];segments.extend(zip(points,points[1:]))
 tree=BVHTree.FromPolygons(vertices,shell,all_triangles=True)
 for tri in metal:
  for point in [vertices[i] for i in tri]+[sum((vertices[i] for i in tri),Vector())/3]:
   c=min((near(point,a,b) for a,b in segments),key=lambda c:(point-c).length_squared);radial=point-c;r=radial.length
   if not .085<r<.132 or radial.z>.001:continue
   d=radial.normalized();hit=tree.ray_cast(c+d*.18,-d,.18)
   test(hit[0] is not None and r>=(hit[0]-c).length-.0005,kind+' saddle penetrates clay or cloth at '+str(tuple(point)))
print(f'PIPE_CLAY_GEOMETRY_TEST: {checks} checks, {len(fail)} failures')
if fail:print('\n'.join(fail));raise SystemExit(1)
