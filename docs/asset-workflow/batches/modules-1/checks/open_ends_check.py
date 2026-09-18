import bpy, bmesh, json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:]
half_x,half_z=float(argv[0]),float(argv[1]); ports=json.loads(argv[2]); out=argv[3]
dg=bpy.context.evaluated_depsgraph_get()
cols=[c for c in bpy.data.collections if not c.hide_render]
objs=[o for c in cols for o in c.objects if o.type=='MESH']
trees={}
for o in objs:
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); trees[o.name]=BVHTree.FromBMesh(bm); bm.free()
def godot(v): return (round(v.x,3),round(v.z,3),round(-v.y,3))
report=[]
for o in objs:
    me=o.data; caps=[p for p in me.polygons if len(p.vertices)>4]
    if len(caps)!=2 or any(len(p.vertices)<4 for p in me.polygons): continue
    mw=o.matrix_world
    for cap in caps:
        c=mw@cap.center; n=(mw.to_3x3()@cap.normal).normalized()
        r=max((mw@me.vertices[i].co-c).length for i in cap.vertices)
        g=godot(c)
        touching=[]
        for name,t in trees.items():
            if name==o.name: continue
            hit=t.find_nearest(c+n*0.02,0.06)
            if hit[0] is not None: touching.append(name)
        edge=abs(abs(g[0])-half_x)<.06 or abs(abs(g[2])-half_z)<.06
        port=any(((g[0]-p[0])**2+(g[1]-p[1])**2+(g[2]-p[2])**2)**.5<.25 for p in ports)
        if not touching and not edge and not port:
            report.append({"object":o.name,"end_godot":g,"radius":round(r,3),"points_toward_godot":godot(n)})
open(out,'w').write(json.dumps(report,indent=1)); print("OPEN_ENDS",len(report))
