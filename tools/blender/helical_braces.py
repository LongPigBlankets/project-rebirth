"""Rectangular helical straps in Godot metre axes, with smooth curved radial faces."""
import math
from mathutils import Vector
from curved_shapes import smooth

def strap(b,name,radius,y0,y1,phase,turns,t0,t1,width,thickness,material):
 n=max(4,math.ceil((t1-t0)*{'near':192,'medium':128,'far':80}[b.lod]))
 verts=[];faces=[]
 for i in range(n+1):
  t=t0+(t1-t0)*i/n;a=phase+math.tau*turns*t
  radial=Vector((math.cos(a),0,math.sin(a)));tangent=Vector((-radius*math.sin(a)*math.tau*turns,y1-y0,radius*math.cos(a)*math.tau*turns)).normalized();side=radial.cross(tangent).normalized()
  p=radial*radius+Vector((0,y0+(y1-y0)*t,0))
  verts.extend(tuple(p+radial*dr*thickness/2+side*ds*width/2) for dr,ds in [(-1,-1),(1,-1),(1,1),(-1,1)])
 for i in range(n):
  for k in range(4):faces.append((i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k))
 faces.extend([(3,2,1,0),tuple(n*4+k for k in range(4))])
 return smooth(b.mesh(name,verts,faces,material))
