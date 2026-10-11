"""Reusable metre-scale chemistry glassware; lathed continuous smooth bodies."""
import math
from curved_shapes import segments,smooth


def vessel(b,name,center,profile,material,cap_bottom=True,cap_top=False):
    """Profile is a sequence of (height,radius), permitting hollow returned rims."""
    x,y,z=center;n=segments(max(r for h,r in profile),b.lod,16 if b.lod=='near' else 12 if b.lod=='medium' else 8)
    verts=[(x+r*math.cos(i*math.tau/n),y+h,z+r*math.sin(i*math.tau/n)) for h,r in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    if cap_bottom:faces.append(tuple(range(n-1,-1,-1)))
    if cap_top:faces.append(tuple((len(profile)-1)*n+i for i in range(n)))
    ob=b.mesh(name,verts,faces,material);smooth(ob);return ob


def bottle(b,name,p,r,h,glass,stopper):
    vessel(b,name,p,[(0,r*.86),(.05*h,r),(.65*h,r),(.78*h,r*.82),(.88*h,r*.32),(h,r*.32)],glass)
    b.cyl(name+'_stopper',(p[0],p[1]+h+.018,p[2]),r*.36,.04,stopper)
