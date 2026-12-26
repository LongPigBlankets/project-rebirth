"""Reusable metre-scale workshop primitives. Inputs use Godot X/Y/Z axes."""
import math,random
import bpy,bmesh
from mathutils import Vector
import industrial_finishes as finishes
import curved_shapes
def xyz(v):return(v[0],-v[2],v[1])
class Build:
 def __init__(self,lod,collection,default_material,concrete_material):
  self.lod=lod;self.group='Static';self.col=collection;self.default_material=default_material;self.concrete_material=concrete_material
 def mesh(self,name,verts,faces,mat):
  mat=mat or self.default_material
  me=bpy.data.meshes.new(name);me.from_pydata([xyz(v) for v in verts],[],faces);me.materials.append(mat);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();ob=bpy.data.objects.new(name,me);self.col.objects.link(ob);ob['assembly']=self.group
  uv=me.uv_layers.new(name='Surface');weather=me.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
  for f in me.polygons:
   axes=[i for i in range(3) if i!=max(range(3),key=lambda k:abs(f.normal[k]))]
   value=random.uniform(.96,1.0)
   for li in f.loop_indices:
    co=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(co[axes[0]],co[axes[1]]);weather.data[li].color=(value,value,value,1)
  if mat==self.concrete_material:
   finishes.concrete_uv(ob)
   for c in weather.data:c.color=(1,1,1,1)
  return ob
 def box(self,n,p,s,m=None):
  verts=[(p[0]+x*s[0]/2,p[1]+y*s[1]/2,p[2]+z*s[2]/2) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
  return self.mesh(n,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
 def beam(self,n,p,q,w,m=None,depth=None):
  p,q=Vector(p),Vector(q);axis=(q-p).normalized();ref=Vector((0,1,0)) if abs(axis.y)<.9 else Vector((1,0,0));u=axis.cross(ref).normalized()*w/2;v=axis.cross(u.normalized())*(depth or w)/2
  return self.mesh(n,[tuple(c+su*u+sv*v) for c in [p,q] for su,sv in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
 def cyl(self,n,p,r,length,m=None,axis='y'):
  count=curved_shapes.segments(r,self.lod);i='xyz'.index(axis);j,k=[v for v in range(3) if v!=i];verts=[]
  for d in [-length/2,length/2]:
   for t in range(count):
    v=list(p);v[i]+=d;v[j]+=r*math.cos(t*math.tau/count);v[k]+=r*math.sin(t*math.tau/count);verts.append(v)
  # Winding differs for a Y-axis circle; fix orientation by signed axis order.
  faces=[(t,(t+1)%count,count+(t+1)%count,count+t) for t in range(count)]+[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
  if i==1:faces=[tuple(reversed(f)) for f in faces]
  ob=self.mesh(n,verts,faces,m);curved_shapes.smooth(ob);return ob
 def tube(self,name,points,r,m=None,minimum_segments=8):
  points=[Vector(p) for p in points];n=curved_shapes.segments(r,self.lod,minimum_segments);verts=[]
  for i,p in enumerate(points):
   tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized();ref=Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((1,0,0));u=tangent.cross(ref).normalized();v=tangent.cross(u).normalized()
   verts.extend(tuple(p+r*(u*math.cos(t*math.tau/n)+v*math.sin(t*math.tau/n))) for t in range(n))
  faces=[(i*n+t,i*n+(t+1)%n,(i+1)*n+(t+1)%n,(i+1)*n+t) for i in range(len(points)-1) for t in range(n)]
  faces.extend([tuple(range(n-1,-1,-1)),tuple((len(points)-1)*n+t for t in range(n))]);ob=self.mesh(name,verts,faces,m);curved_shapes.smooth(ob);return ob
