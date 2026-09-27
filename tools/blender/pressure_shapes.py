"""Reusable smoothly tessellated dished vessels with face-assigned finish zones.
The optional bands replace faces; no overlapping decorative shell geometry.
"""
import math
from mathutils import Vector
from curved_shapes import segments

def dished_vessel(b,surface,name,center,radius,length,axis,body,heads=None,zones=()):
    c=Vector(center);a=Vector({'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis])
    u,v={'x':(Vector((0,1,0)),Vector((0,0,1))), 'y':(Vector((1,0,0)),Vector((0,0,1))), 'z':(Vector((1,0,0)),Vector((0,1,0)))}[axis]
    n=segments(radius,b.lod,16);steps={'near':8,'medium':5,'far':3}[b.lod];head=radius*.45
    rings=[(-length/2-head*math.cos(i*math.pi/2/steps),max(.001,radius*math.sin(i*math.pi/2/steps))) for i in range(steps+1)]
    cuts=sorted({p for low,high,m in zones for p in [low,high] if -length/2<p<length/2})
    rings += [(p,radius) for p in cuts]+[(length/2,radius)]
    rings += [(length/2+head*math.sin(i*math.pi/2/steps),max(.001,radius*math.cos(i*math.pi/2/steps))) for i in range(1,steps+1)]
    points=[tuple(c+a*h+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))) for h,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces += [tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
    ob=surface(b,name,points,faces,body,True);materials=[body]
    for m in [heads or body]+[z[2] for z in zones]:
        if m not in materials:materials.append(m);ob.data.materials.append(m)
    for face in ob.data.polygons:
        j=min(face.index//n,len(rings)-2);h=(rings[j][0]+rings[j+1][0])/2
        m=heads or body if abs(h)>length/2 else body
        if abs(h)<=length/2:
            for low,high,zone in zones:
                if low<=h<=high:m=zone
        face.material_index=materials.index(m)
    return ob
