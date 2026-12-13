"""Verify editable cord meshes are single closed components, with two end caps."""
import argparse,sys,collections
import bpy
p=argparse.ArgumentParser();p.add_argument('--blend',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.open_mainfile(filepath=a.blend)
checks=0;count=0
for ob in bpy.data.objects:
 if not ob.name.startswith('Continuous_reef_knotted_binding') or not any(c.name.endswith('_source') for c in ob.users_collection):continue
 count+=1;adj=collections.defaultdict(set);edges=collections.Counter()
 for face in ob.data.polygons:
  vs=list(face.vertices)
  for u,v in zip(vs,vs[1:]+vs[:1]):
   adj[u].add(v);adj[v].add(u);edges[tuple(sorted((u,v)))]+=1
 assert all(n==2 for n in edges.values()),ob.name+' nonmanifold cord';checks+=1
 seen=set();todo=[0]
 while todo:
  v=todo.pop()
  if v in seen:continue
  seen.add(v);todo.extend(adj[v]-seen)
 assert len(seen)==len(ob.data.vertices),ob.name+' disconnected cord';checks+=1
 assert sum(len(f.vertices)!=4 for f in ob.data.polygons)==2,ob.name+' internal caps';checks+=1
assert count>0
print(f'PIPE_STRING_MESH_TEST: {checks} checks, 0 failures; {count} continuous closed cords')
