"""Open sheet-metal lofts and hollow flanges in Godot metres; no capped flow paths."""
import math
from mathutils import Vector
from curved_shapes import segments

def sheet(b,surface,name,points,material,thickness=.008):
    """Closed thickness for a flat fabricated panel; inner face is offset inward."""
    p=[Vector(v) for v in points];normal=(p[1]-p[0]).cross(p[2]-p[0]).normalized()
    n=len(p);verts=[tuple(v) for v in p]+[tuple(v-normal*thickness) for v in p]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return surface(b,name,verts,faces,material,False)

def ring(b,surface,name,center,axis,inner,outer,depth,material,minimum_segments=16):
    """Hollow collar about any axis; flange faces retain a real open bore."""
    c=Vector(center);a=Vector(axis).normalized();u=a.cross(Vector((0,1,0)))
    if u.length<.01:u=a.cross(Vector((1,0,0)))
    u.normalize();v=a.cross(u);n=segments(outer,b.lod,minimum_segments)
    verts=[tuple(c+a*h+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))) for h,r in [(-depth/2,inner),(-depth/2,outer),(depth/2,outer),(depth/2,inner)] for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)]
    return surface(b,name,verts,faces,material,True)

def rectangle_to_round(b,surface,name,center,y0,y1,width,depth,radius,material,wall=.008):
    """Open rectangular throat tapering into a circular nozzle, with an inner skin."""
    x,z=center;n=segments(radius,b.lod,24);n=8*math.ceil(n/8)
    verts=[]
    for w,d,r in [(width,depth,radius),(width-2*wall,depth-2*wall,radius-wall)]:
        for top in [False,True]:
            for i in range(n):
                angle=i*math.tau/n;cx=math.cos(angle);sz=math.sin(angle)
                den=max(abs(cx),abs(sz))
                verts.append((x+(cx*r if top else cx*w/2/den),y1 if top else y0,z+(sz*r if top else sz*d/2/den)))
    faces=[]
    for a,c in [(0,1),(2,3),(0,2),(1,3)]:
        faces.extend((a*n+i,a*n+(i+1)%n,c*n+(i+1)%n,c*n+i) for i in range(n))
    return surface(b,name,verts,faces,material,False)
