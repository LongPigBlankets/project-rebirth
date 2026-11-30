"""Inspect exported G4 ribs, flange chamfers and full collar bearing clearances."""
import argparse,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--build',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.build);m=json.loads((root/'manifest.json').read_text());checks=0

def check(ok,msg):
 global checks
 checks+=1
 assert ok,msg

def xyz(p):return Vector((p[0],-p[2],p[1]))

for kind,record in m['assets'].items():
 if 'lods' not in record or kind.startswith(('grade_','joint_')):continue
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/(kind+'.glb')))
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.endswith('_near')]
 vertices=[];faces=[];black=[]
 for ob in meshes:
  ob.data.calc_loop_triangles();base=len(vertices);vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices)
  faces.extend(tuple(base+i for i in t.vertices) for t in ob.data.loop_triangles)
  for f in ob.data.polygons:
   if ob.data.materials[f.material_index].name=='Pipe_BlackRib':black.extend(ob.matrix_world@ob.data.vertices[i].co for i in f.vertices)
 centres=[]
 for section in record['rib_sections']:
  path=[Vector(x) for x in section['path']];lengths=[(b-a).length for a,b in zip(path,path[1:])]
  check(len(section['centres'])==3,kind+' exactly three collars')
  for fraction,point in zip([.25,.5,.75],section['centres']):
   distance=sum(lengths)*fraction;walked=0
   for start,end,length in zip(path,path[1:],lengths):
    if walked+length>=distance-1e-7:
     expected=start+(end-start).normalized()*(distance-walked);break
    walked+=length
   c=xyz(point);centres.append(c)
   check((Vector(point)-expected).length<1e-5,kind+' quarter arc-length collar')
   near=[(v-c).length for v in black if (v-c).length<.12]
   check(bool(near) and min(near)<.092 and max(near)>.110,kind+' exported collar at expected location')
 if centres:
  check(all(min((v-c).length for c in centres)<.114 for v in black),kind+' no extra or misplaced collars')
 if kind=='straight_200':
  radii=[math.hypot(v.y,v.z-.65) for v in vertices if abs(v.x-1)<1e-5]
  check(any(abs(x-.137)<1e-4 for x in radii),'Actual end-face flange chamfer')
 if kind in ['support_low','support_1','support_5']:
  h=.65 if kind=='support_low' else int(kind[-1]);tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
  for x in [-.045,0,.045]:
   for i in range(32):
    angle=math.tau*i/32;d=xyz((0,math.sin(angle),math.cos(angle)))
    hit=tree.ray_cast(xyz((x,h,0)),d,.2)
    check(hit[0] is not None and hit[3]>.1115,kind+' central recess clears rib OD')
  for i in range(32):
   angle=math.tau*i/32;direction=xyz((0,math.sin(angle),math.cos(angle)))
   hit=tree.ray_cast(xyz((.08,h,0)),direction,.2)
   check(hit[0] is not None and abs(hit[3]-.0905)<.001,kind+' full bearing land contacts around pipe')
  check(max(v.z for v in vertices)>h+.3,kind+' enclosing frame extends above pipe')
print(f'PIPE_G4_DETAILS_TEST: {checks} checks, 0 failures')
