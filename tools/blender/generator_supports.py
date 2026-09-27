"""Generator saddles matched to the casing's polygonal circular profile."""
import math

def casing_saddle(b,surface,name,x,axis_y,axis_z,radius,bottom,width,segments,material):
    # Match the lower quarter of the same circle used by the casing, avoiding a flat tangent support.
    count=max(1,segments//8)
    angles=[math.pi+i*math.tau/segments for i in range(-count,count+1)]
    arc=[(axis_y+radius*math.cos(t),axis_z+radius*math.sin(t)) for t in angles]
    assert bottom<min(y for y,z in arc)
    cross=[(bottom,arc[0][1])]+arc+[(bottom,arc[-1][1])]
    pts=[(xx,y,z) for xx in (x-width/2,x+width/2) for y,z in cross];n=len(cross)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=surface(b,name,pts,faces,material,False)
    ob['support_contract']='Concave contact face matches casing circle vertices; no flat tangent block'
    return ob
