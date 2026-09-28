"""Probe the actual exported intake/outlet, not just their named port empties."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--glb',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=a.glb)
bpy.context.view_layer.update()
def xyz(v):return Vector((v[0],-v[2],v[1]))
checks=[]
for lod in ['near','medium','far']:
    objects=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_'+lod)]
    assert objects,lod
    verts=[];faces=[]
    for ob in objects:
        n=len(verts);verts.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        faces.extend([n+i for i in f.vertices] for f in ob.data.polygons)
    tree=BVHTree.FromPolygons(verts,faces)
    for x in [-.20,0,.20]:
        for y in [.64,.70,.76]:
            start=xyz((x,y,-3.01));end=xyz((x,y,-2.58));d=end-start
            hit=tree.ray_cast(start,d.normalized(),d.length)[0]
            checks.append(dict(lod=lod,opening='bulk intake',x=x,y=y,clear=hit is None))
    for x in [-.045,0,.045]:
        for y in [1.245,1.29,1.335]:
            start=xyz((x,y,3.01));end=xyz((x,y,2.39));d=end-start
            hit=tree.ray_cast(start,d.normalized(),d.length)[0]
            checks.append(dict(lod=lod,opening='carbon outlet',x=x,y=y,clear=hit is None))
result=dict(passed=all(c['clear'] for c in checks),checks=checks,scope='54 ray probes through receiving mouth and covered outlet, all three exported LODs; not a particle transport or all-pairs collision proof')
Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
assert result['passed'],[c for c in checks if not c['clear']]
print('CARBON_G2_APERTURES:',len(checks),'checks passed')
