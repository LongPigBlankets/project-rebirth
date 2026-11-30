"""Editable mesh batches shared by the low-density housing models."""
import math
from math import pi
import bpy
from mathutils import Vector

# Batch repeated parts by architectural element. Each remains editable in the source.
class HousingMesh:
    def __init__(self,lod,collection_prefix,texture_scales):
        self.texture_scales=texture_scales
        self.lod=lod; self.near=lod=='near'; self.far=lod=='far'; self.parts={}
        self.col=bpy.data.collections.new(collection_prefix+'_'+lod);bpy.context.scene.collection.children.link(self.col)
    def mesh(self,name,pts,faces,m):
        vs,fs,ms=self.parts.setdefault(name,([],[],[])); k=len(vs)
        vs.extend(tuple(p) for p in pts)
        fs.extend(tuple(k+i for i in f) for f in faces);ms.extend([m]*len(faces))
    def box(self,name,c,d,m):
        corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
        self.mesh(name,[tuple(c[i]+s[i]*d[i]/2 for i in range(3)) for s in corners],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def rod(self,name,a,b,r,m,n=8,r2=None):
        a,b=Vector(a),Vector(b);axis=(b-a).normalized()
        u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.8 else Vector((1,0,0))).normalized();v=axis.cross(u)
        pts=[c+rad*(u*math.cos(i*2*pi/n)+v*math.sin(i*2*pi/n)) for c,rad in ((a,r),(b,r if r2 is None else r2)) for i in range(n)]
        self.mesh(name,pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    def finish(self):
        for name,(vs,fs,ms) in self.parts.items():
            me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
            ob=bpy.data.objects.new(name,me);self.col.objects.link(ob)
            slots=list(dict.fromkeys(ms));indices={m:i for i,m in enumerate(slots)}
            for m in slots:me.materials.append(m)
            uv=me.uv_layers.new()
            for poly,m in zip(me.polygons,ms):
                poly.material_index=indices[m]; n=poly.normal
                a,b=(0,2) if abs(n.y)>.75 else (1,2) if abs(n.x)>.75 else (0,1)
                scale=self.texture_scales.get(m,1)
                for li in poly.loop_indices:
                    p=vs[me.loops[li].vertex_index];uv.data[li].uv=(p[a]/scale,p[b]/scale)
        self.parts.clear()
