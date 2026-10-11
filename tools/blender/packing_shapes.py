"""Open structured-packing and liquid-distribution geometry, Godot metre axes."""
import math
from tray_shapes import hole_array
from separation_shapes import cut

def clip(poly,axis,limit,greater):
 out=[]
 for a,c in zip(poly,poly[1:]+poly[:1]):
  ia=a[axis]>=limit if greater else a[axis]<=limit;ic=c[axis]>=limit if greater else c[axis]<=limit
  if ia:out.append(a)
  if ia!=ic:
   t=(limit-a[axis])/(c[axis]-a[axis]);out.append(tuple(a[j]+t*(c[j]-a[j]) for j in range(3)))
 return out

def corrugated_bed(b,mat):
 """Thin folded sheet facets; adjacent sheet crests separated by 2mm at near LOD.

 Facet prisms meet at intentional folded seams. Each layer is rotated 90 degrees.
 Conservative chord clipping keeps the entire fold inside the cylindrical envelope.
 """
 spacing={'near':.060,'medium':.090,'far':.150}[b.lod];amp=(spacing-.003)/2;pitch=spacing*2;thick=.001
 objects=[]
 for layer in range(7):
  verts=[];faces=[];count=0;y0=.52+.2*layer;y1=y0+.2
  def world(x,y,z):return (x,y,z) if layer%2==0 else (-z,y,x)
  for row in range(-int(1.17/spacing),int(1.17/spacing)+1):
   zc=row*spacing;ext2=1.175**2-(abs(zc)+amp+thick/2)**2
   if ext2<=0:continue
   ext=math.sqrt(ext2);slope=1 if row%2==0 else -1
   count+=1
   for k in range(-int((ext+.3)/(pitch/2))-2,int((ext+.3)/(pitch/2))+3):
    x0=k*pitch/2;x1=(k+1)*pitch/2;za=zc+(amp if k%2==0 else -amp);zb=zc+(-amp if k%2==0 else amp)
    poly=[(x0,y0,za),(x1,y0,zb),(x1-slope*.2,y1,zb),(x0-slope*.2,y1,za)]
    poly=clip(clip(poly,0,-ext,True),0,ext,False)
    if len(poly)<3:continue
    start=len(verts);n=len(poly)
    for dz in [-thick/2,thick/2]:verts.extend(world(x,y,z+dz) for x,y,z in poly)
    faces.extend([tuple(start+i for i in range(n-1,-1,-1)),tuple(start+n+i for i in range(n))])
    faces.extend((start+i,start+(i+1)%n,start+n+(i+1)%n,start+n+i) for i in range(n))
  ob=b.mesh('Corrugated_layer_'+str(layer+1),verts,faces,mat);ob['sheet_count']=count;ob['sheet_spacing_m']=spacing;ob['crest_clearance_m']=spacing-2*amp-thick;objects.append(ob)
 return objects

def distributor(b,mat):
 """Parallel troughs, actual drilled floors and a centre parting box feeding each trough."""
 troughs=[];holes=[];r=1.15
 for i in range(-11,12):
  z=i*.1;ext=math.sqrt(r*r-(abs(z)+.037)**2)
  centers=[(j*.1,z) for j in range(-11,12) if abs(j*.1)<ext-.03 and math.hypot(j*.1,z)<=1.10]
  floor=b.box('Distributor_floor',(0,2.125,z),(2*ext,.008,.064),mat)
  cut(floor,hole_array(b,'Temporary_drip_holes',centers,2.125,.008,.04,mat))
  troughs.append(floor);holes.append(centers)
  for sg in [-1,1]:b.box('Distributor_trough_wall',(0,2.176,z+sg*.034),(2*ext,.11,.004),mat)
  for x in [-ext,ext]:b.box('Distributor_end_wall',(x,2.176,z),(.004,.11,.072),mat)
  # Drip tubes share a mesh per trough. Open ends, real annular bore.
  v=[];f=[];n=8 if b.lod=='near' else 6
  for x,zz in centers:
   start=len(v)
   for y,rad in [(2.129,.008),(2.070,.008),(2.070,.010),(2.129,.010)]:v.extend((x+rad*math.cos(k*math.tau/n),y,zz+rad*math.sin(k*math.tau/n)) for k in range(n))
   for a in range(4):
    for k in range(n):f.append(tuple(start+t for t in [a*n+k,a*n+(k+1)%n,((a+1)%4)*n+(k+1)%n,((a+1)%4)*n+k]))
  b.mesh('Open_drip_tubes',v,f,mat)
 # Elevated open parting box across troughs. One hole per trough connects the two levels.
 floor=b.box('Parting_box_floor',(0,2.239,0),(.15,.012,2.28),mat)
 cut(floor,hole_array(b,'Temporary_feed_holes',[(0,i*.1) for i in range(-11,12)],2.239,.018,.05,mat))
 for x in [-.077,.077]:b.box('Parting_box_side',(x,2.278,0),(.004,.084,2.28),mat)
 for z in [-1.14,1.14]:b.box('Parting_box_end',(0,2.278,z),(.158,.084,.004),mat)
 return troughs,holes
