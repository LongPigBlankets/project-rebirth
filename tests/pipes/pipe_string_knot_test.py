"""Reference crossing order and nonlocal strand clearance for the G1 reef knot."""
import math,sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/blender'))
from pipe_string_knot import reef_binding
checks=0

def test(ok,label):
    global checks
    checks+=1
    assert ok,label

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def segment_distance(p,q,r,s):
    u,v,w=sub(q,p),sub(s,r),sub(p,r);a,b,c,d,e=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    det=a*c-b*b
    t=max(0,min(1,(b*e-c*d)/det)) if det>1e-20 else 0
    z=(b*t+e)/c
    if z<0:z=0;t=max(0,min(1,-d/a))
    elif z>1:z=1;t=max(0,min(1,(b-d)/a))
    return math.sqrt(sum((w[k]+t*u[k]-z*v[k])**2 for k in range(3)))

radius=lambda x,t:.09+.0025*math.sin(t*5+x*19)+.002*math.sin(x*43+t*3)+.001*math.cos(x*79-t*11)
for lod,marker in itertools.product(('near','medium','far'),(.43,.47,.53,.65,2.65,4.65)):
    points,meta=reef_binding(marker,0,radius,lod);arc=[0.]
    for a,b in zip(points,points[1:]):
        test(math.dist(a,b)>1e-8,lod+' no duplicate joins')
        arc.append(arc[-1]+math.dist(a,b))
    # All non-neighbouring sweeps must remain at least one maximum cord
    # diameter apart. Check segments, not only their sampled vertices.
    for i,(p,q) in enumerate(zip(points,points[1:])):
        for j in range(i+1,len(points)-1):
            if arc[j]-arc[i+1]<.017:continue
            r,s=points[j:j+2]
            if any(max(min(p[k],q[k]),min(r[k],s[k]))-min(max(p[k],q[k]),max(r[k],s[k]))>.0065 for k in range(3)):continue
            test(segment_distance(p,q,r,s)>=.0065-1e-6,f'{lod} strand collision {i}/{j}')
    # The diagram has four red-over-blue side crossings and two blue-over-red
    # middle crossings. This catches unthreaded loops and a reversed crossing.
    crosses=[]
    for p,q in zip(meta['red'],meta['red'][1:]):
        for r,s in zip(meta['blue'],meta['blue'][1:]):
            ux,uy=q[0]-p[0],q[1]-p[1];vx,vy=s[0]-r[0],s[1]-r[1];det=ux*vy-uy*vx
            if abs(det)<1e-14:continue
            t=((r[0]-p[0])*vy-(r[1]-p[1])*vx)/det;u=((r[0]-p[0])*uy-(r[1]-p[1])*ux)/det
            if not (0<=t<1 and 0<=u<1):continue
            x=p[1]+t*uy;dz=p[2]+t*(q[2]-p[2])-r[2]-u*(s[2]-r[2])
            crosses.append((x,dz))
    test(len(crosses)==6,lod+' six crossings from reef-knot reference')
    for x,dz in crosses:test(dz<-.0065 if abs(x)<.005 else dz>.0065,lod+' correct over/under clearance')
print(f'PIPE_STRING_KNOT_TEST: {checks} checks, 0 failures')
