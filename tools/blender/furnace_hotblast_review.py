"""Hot-blast junction and access evidence from the saved editable near-LOD Blender source."""
import argparse,json,math,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--out',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(Path(a.blend).resolve()))
s=bpy.context.scene;near=next(c for c in bpy.data.collections if c.name.endswith('_near_editable'))
for c in bpy.data.collections:c.hide_render=c.hide_viewport=c!=near
obs=list(near.objects);report={}
services=[o for o in obs if o.get('service_geometry')]
for o in services:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
 verts=[v.co.copy() for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
 pairs={(min(i,j),max(i,j)) for i,j in tree.overlap(tree) if i!=j and not set(faces[i])&set(faces[j])}
 report[o.name]={'nonadjacent_triangle_intersections':len(pairs),'manifold':all(e.is_manifold for e in bm.edges)}
 bm.free()
(out/'junction-checks.json').write_text(json.dumps(report,indent=2)+'\n')
assert all(r['manifold'] and not r['nonadjacent_triangle_intersections'] for r in report.values()),report
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1500;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('JunctionReview');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.36,.40,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.8
for name,location,energy in [('Key',(-5,-6,12),2200),('Fill',(5,4,6),1500),('Under',(0,-2,-5),1400)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=8;ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob);ob.location=location;ob.rotation_euler=(Vector((0,0,2))-ob.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('ServiceCamera',bpy.data.cameras.new('ServiceCamera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO'
for name,prefixes,target,direction,scale in [
 ('hopper-feed-interior',('Loading_hopper_shell',),(-3.34,-3.65,1.0),(.1,.1,1),2.7),
 ('loading-hopper',None,(-3.34,-3.8,1.05),(-1,-1,.9),3.4),
 ('ceramic-hearth',None,(.95,-.4,1.45),(-1,-1,.55),4.8),
 ('stove-pipework',None,(-1.6,2.0,2.9),(-1,-1,.7),8.0),
 ('gas-and-access',None,(3.1,1.5,2.8),(1,1,.55),6.5),
 ('isolated-services',('Cold_blast','Hot_blast','Top_gas','Stove_fuel_gas','Stove_flue'),(0,2,3),(1,1,.7),12.0)
]:
 for o in obs:o.hide_render=prefixes is not None and not o.name.startswith(prefixes)
 target=Vector(target);cam.location=target+Vector(direction).normalized()*30;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
print('JUNCTION_REVIEW',json.dumps(report))
