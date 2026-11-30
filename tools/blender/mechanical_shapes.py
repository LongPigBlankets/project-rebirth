"""Small mechanical cylinders with explicit near-view roundness for shafts and bearings."""
import math
from curved_shapes import segments,smooth

def cylinder(b,n,p,r,length,m,axis='y'):
 count=segments(r,b.lod,16 if b.lod=='near' else 12 if b.lod=='medium' else 8)
 i='xyz'.index(axis);j,k=[v for v in range(3) if v!=i];verts=[]
 for d in [-length/2,length/2]:
  for t in range(count):
   v=list(p);v[i]+=d;v[j]+=r*math.cos(t*math.tau/count);v[k]+=r*math.sin(t*math.tau/count);verts.append(v)
 faces=[(t,(t+1)%count,count+(t+1)%count,count+t) for t in range(count)]+[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
 if i==1:faces=[tuple(reversed(f)) for f in faces]
 ob=b.mesh(n,verts,faces,m);smooth(ob);return ob

def spur_gear(b,name,center,module,teeth,width,material,phase=0,bore=.046):
 """20-degree involute external spur gear, axis Z; backlash included in tooth width.
 Root transitions are radial approximations, not manufacturing cutter fillets.
 """
 pitch=module*teeth/2;base=pitch*math.cos(math.radians(20));tip=pitch+module;root=pitch-1.25*module
 def inv(r):
  t=math.sqrt(max(0,(r/base)**2-1));return t-math.atan(t)
 half=math.pi/(2*teeth)-.0006/pitch
 def half_angle(r):return half+inv(pitch)-inv(max(base,r))
 outline=[];steps=5 if b.lod=='near' else 3 if b.lod=='medium' else 1
 for k in range(teeth):
  c=phase+k*math.tau/teeth
  outline.extend([(root,c-math.pi/teeth),(root,c-half_angle(base))])
  for j in range(steps+1):
   r=base+(tip-base)*j/steps;outline.append((r,c-half_angle(r)))
  outline.append((tip,c+half_angle(tip)))
  for j in range(steps-1,-1,-1):
   r=base+(tip-base)*j/steps;outline.append((r,c+half_angle(r)))
  outline.append((root,c+half_angle(base)))
 n=len(outline);cx,cy,cz=center
 verts=[(cx+r*math.cos(a),cy+r*math.sin(a),cz+d) for d,inner in [(-width/2,False),(width/2,False),(-width/2,True),(width/2,True)] for rr,a in outline for r in [bore if inner else rr]]
 faces=[]
 for i in range(n):
  j=(i+1)%n
  faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
 return b.mesh(name,verts,faces,material)
