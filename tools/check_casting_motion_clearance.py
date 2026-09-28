"""Blender mesh intersection checks driven by actual exported Godot transforms.
Checks chain against fixed machinery and the complete press, plus grab/billet
against the press and elevated fixed frame. Intended mould/roller contacts excluded.
This is dense pose sampling, not a proof of continuous swept collision freedom.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--glb',required=True);p.add_argument('--poses',required=True);p.add_argument('--output',required=True);p.add_argument('--expect-collision',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
data=json.loads(Path(a.poses).read_text())
assert data['glb_sha256']==hashlib.sha256(Path(a.glb).read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=a.glb)
basis=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def mesh(group,lod):
    ob=bpy.data.objects[group+'_'+lod];ob.data.calc_loop_triangles()
    return [ob.matrix_local@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles]
failures=[];checks=0;minimum_chain_vertex_gap=100.0
for lod in ['near','medium','far']:
    geometry={group:mesh(group,lod) for group in ['Steel','PressCarriage','PressRam','CraneChain','CraneGrab','CastingBar']}
    targets={group:BVHTree.FromPolygons(*geometry[group],all_triangles=True) for group in ['Steel','PressCarriage','PressRam']}
    # Above the moulds/output rollers: actual fixed mesh faces of the press
    # frame/rails/shaft and other elevated machinery, not a hand-authored proxy.
    verts,faces=geometry['Steel']
    elevated=[f for f in faces if max(verts[i].z for i in f)>1.2]
    upper=BVHTree.FromPolygons(verts,elevated,all_triangles=True)
    for sample in data['samples']:
        transforms={name:basis@Matrix(value)@basis.inverted() for name,value in sample['transforms'].items()}
        for mover in ['CraneChain','CraneGrab','CastingBar']:
            if mover=='CastingBar' and (not sample['bar_visible'] or sample['phase']<7):continue
            verts,faces=geometry[mover]
            for target in targets:
                transform=transforms[target].inverted()@transforms[mover]
                moved=[transform@v for v in verts]
                obstacle=upper if target=='Steel' and mover!='CraneChain' else targets[target]
                overlap=BVHTree.FromPolygons(moved,faces,all_triangles=True).overlap(obstacle)
                checks+=1
                if overlap:
                    failures.append({'lod':lod,'slot':sample['slot'],'progress':sample['progress'],'mover':mover,'target':target,'triangle_pairs':len(overlap)})
                if mover=='CraneChain':
                    minimum_chain_vertex_gap=min(minimum_chain_vertex_gap,min(obstacle.find_nearest(v)[3] for v in moved))
result={'passed':not failures,'checks':checks,'runtime_poses':len(data['samples']),'lods':3,'intersection_samples':len(failures),'first_intersections':failures[:24],'minimum_sampled_chain_vertex_gap_m':minimum_chain_vertex_gap,'glb_sha256':data['glb_sha256'],'scope':'Actual exported mesh triangles at 601 progress samples per slot, all 3 slots and LODs. Chain versus fixed machinery/press; grab and billet versus elevated machinery/press. Excludes intended low mould/roller contact; no continuous swept-volume claim.'}
Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
print('CASTING_MOTION_CLEARANCE',json.dumps(result))
assert bool(failures)==a.expect_collision,result
