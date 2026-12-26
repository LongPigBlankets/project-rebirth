"""Blender geometry checks on the mounted six-second robot sequence."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def check_tools(sc):
    cars=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(('Unit ','Inspection '))]
    wrists=[o for o in sc.objects if o.name.startswith('Arm ') and o.name.endswith('Wrist')]
    assert len(wrists)==18
    meshes={o.data:([v.co.copy() for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons]) for o in cars+wrists}
    hits={}
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        trees={}
        def tree(o):
            if o not in trees:
                vs,fs=meshes[o.data]
                transform=o.matrix_world.copy()
                trees[o]=BVHTree.FromPolygons([transform@v for v in vs],fs)
            return trees[o]
        for i,w in enumerate(wrists):
            p=w.matrix_world.translation
            for c in cars+wrists[:i]:
                q=c.matrix_world.translation
                if abs(p.x-q.x)>2.31 or abs(p.y-q.y)>2.31:continue
                if (w.name,c.name) not in hits and tree(w).overlap(tree(c)):
                    hits[(w.name,c.name)]=f
    sc.frame_set(44)
    assert not hits,hits
    return len(wrists)*sc.frame_end

def check_dispatch(sc,report):
    """Test the re-opened blend using the real folded picker and tyre meshes."""
    target=sc.objects['Station_west_north'].matrix_world.translation
    parts=[ob for ob in sc.objects if ob.name.startswith('Unit 15 ') and ob.type=='MESH']
    assert len(parts)==4
    top=width=span=passed=0
    for f in range(23,80):
        sc.frame_set(f)
        corners=[obj.matrix_world@v.co-target for obj in parts for v in obj.data.vertices]
        width=max(width,max(abs(v.y) for v in corners)*2)
        top=max(top,max(v.z for v in corners)+target.z)
        span=max(span,max(v.x for v in corners)-min(v.x for v in corners))
        if min(v.x for v in corners)>0:passed+=1
        if f==79:assert min(v.x for v in corners)>.6
        assert width<2. and top<3.46 and span<2.85,(width,top,span)
    assert passed>0
    report['exit_dimensions_m']=[round(v,4) for v in (span,width,top-target.z)]
    report['exit_deck_height_m']=round(target.z,4)
    report['exit_height_m']=round(top,4)
    sc.frame_set(44)

if __name__=='__main__':
    import bpy,json
    from pathlib import Path
    path=Path(bpy.data.filepath).with_name('checks.json')
    results=json.loads(path.read_text())
    check_dispatch(bpy.context.scene,results)
    path.write_text(json.dumps(results,indent=2)+'\n')
    print('Rover dimensions',results['exit_dimensions_m'],'highest point',results['exit_height_m'])
