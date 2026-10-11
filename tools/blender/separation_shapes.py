"""Reusable open hoppers, chutes and bored pipe connections; Godot metre axes."""
import bpy
from mathutils import Vector
from curved_shapes import smooth
from forge_extraction import hollow_path
from pipe_shapes import rounded_path
def bounds(o):
 ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(v[i] for v in ps) for i in range(3)],[max(v[i] for v in ps) for i in range(3)]
def surf(b,n,v,f,m,c=False):
 o=b.mesh(n,v,f,m)
 if c:smooth(o)
 return o
def cut(o,c):
 mod=o.modifiers.new('Real_pipe_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=c;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(c,do_unlink=True)
def pipe(b,n,pts,r=.07,m=None):return hollow_path(b,n,rounded_path(pts,.11,5 if b.lod=='near' else 3),r,r-.012,m or b.default_material)
def funnel(b,n,cx,cz,y0,y1,bottom,top,m):
 # Four thick walls around open upper and lower rectangles.
 rings=[]
 for y,w,d in [(y0,*bottom),(y1,*top)]:rings.append([(cx-w/2,y,cz-d/2),(cx+w/2,y,cz-d/2),(cx+w/2,y,cz+d/2),(cx-w/2,y,cz+d/2)])
 for i in range(4):
  j=(i+1)%4;v=[rings[0][i],rings[0][j],rings[1][j],rings[1][i]];off=Vector((cx,0,cz))-Vector(v[0]);off.y=0;off.normalize();off*=.035
  vs=v+[tuple(Vector(p)+off) for p in v]
  b.mesh(n,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
def trough(b,n,p,q,width,height,m):
 p=Vector(p);q=Vector(q);side=(q-p).cross(Vector((0,1,0))).normalized();lift=Vector((0,height,0))
 b.beam(n+'_floor',p,q,width,m,depth=.035)
 for sg in [-1,1]:
  a=p+side*width/2;c=q+side*width/2
  if sg<0:a=p-side*width/2;c=q-side*width/2
  v=[tuple(a),tuple(c),tuple(c+lift),tuple(a+lift)];off=side*.025
  b.mesh(n+'_side',v+[tuple(Vector(t)+off) for t in v],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
