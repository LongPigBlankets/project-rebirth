"""Reusable open column-shell sectors and slotted bubble-cap arrays, Godot metre axes."""
import math
from curved_shapes import smooth

def shell_sector(b,name,y0,y1,inner,outer,a0,a1,mat,inner_mat=None):
 n=max(8,round((a1-a0)/math.tau*({'near':96,'medium':64,'far':40}[b.lod])))
 v=[(r*math.cos(a0+i*(a1-a0)/n),y,r*math.sin(a0+i*(a1-a0)/n)) for y,r in [(y0,inner),(y0,outer),(y1,outer),(y1,inner)] for i in range(n+1)]
 stride=n+1;f=[]
 for k in range(4):
  for i in range(n):f.append((k*stride+i,k*stride+i+1,((k+1)%4)*stride+i+1,((k+1)%4)*stride+i))
 f.extend([(0,stride,2*stride,3*stride),(n,3*stride+n,2*stride+n,stride+n)])
 ob=b.mesh(name,v,f,mat)
 if inner_mat is not None:
  ob.data.materials.append(inner_mat)
  for face in ob.data.polygons[3*n:4*n]:face.material_index=1
 return smooth(ob)

def cap_array(b,name,centres,y,mat):
 """Real open riser, gas headspace and slotted inverted skirt; no sealed cylinders."""
 vertices=[];faces=[];n={'near':12,'medium':6,'far':6}[b.lod]
 def profile(cx,cz,levels,close=False):
  start=len(vertices)
  for h,r in levels:
   vertices.extend((cx+r*math.cos(i*math.tau/n),y+h,cz+r*math.sin(i*math.tau/n)) for i in range(n))
  for k in range(len(levels)-1):
   for i in range(n):faces.append(tuple(start+j for j in [k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i]))
  if close:faces.append(tuple(start+i for i in range(n-1,-1,-1)));faces.append(tuple(start+(len(levels)-1)*n+i for i in range(n)))
 for cx,cz in centres:
  # Hollow riser: wall and rim remain open to the tray aperture.
  profile(cx,cz,[(.002,.032),(.076,.032),(.076,.026),(.002,.026),(.002,.032)])
  if b.lod=='far':
   profile(cx,cz,[(.026,.056),(.105,.056),(.123,.003)])
   continue
  # Slotted lower skirt. Alternate angular sectors leave open gas exits.
  for i in range(0,n,2):
   a=i*math.tau/n;c=(i+1)*math.tau/n;st=len(vertices)
   vertices.extend((cx+r*math.cos(t),y+h,cz+r*math.sin(t)) for h in [.026,.056] for r,t in [(.051,a),(.056,a),(.056,c),(.051,c)])
   faces.extend(tuple(st+j for j in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  profile(cx,cz,[(.056,.056),(.105,.056),(.114,.052),(.123,.016),(.123,.004),(.108,.004),(.101,.048),(.056,.051),(.056,.056)])
  # A narrow crossbar carries the tie pin across the open riser mouth.
  st=len(vertices)
  vertices.extend((cx+dx,y+dy,cz+dz) for dx,dy,dz in [(-.034,.074,-.004),(.034,.074,-.004),(.034,.074,.004),(-.034,.074,.004),(-.034,.080,-.004),(.034,.080,-.004),(.034,.080,.004),(-.034,.080,.004)])
  faces.extend(tuple(st+j for j in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  # Centre tie pin is small; mouth annulus and headspace stay open.
  profile(cx,cz,[(.070,.005),(.132,.005)],True)
 ob=b.mesh(name,vertices,faces,mat);smooth(ob);ob['cap_count']=len(centres);return ob

def hole_array(b,name,centres,y,r,depth,mat):
 v=[];f=[];n={'near':16,'medium':12,'far':8}[b.lod]
 for cx,cz in centres:
  base=len(v)
  for yy in [y-depth/2,y+depth/2]:v.extend((cx+r*math.cos(i*math.tau/n),yy,cz+r*math.sin(i*math.tau/n)) for i in range(n))
  f.extend(tuple(base+k for k in [i,(i+1)%n,n+(i+1)%n,n+i]) for i in range(n));f.extend([tuple(base+i for i in range(n-1,-1,-1)),tuple(base+n+i for i in range(n))])
 return b.mesh(name,v,f,mat)
