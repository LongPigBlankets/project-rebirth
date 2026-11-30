"""Reusable thick cylindrical arc and convergent discharge chute, Godot metre axes."""
import math
from curved_shapes import smooth

def shell(b,name,x0,x1,y,z,r,thickness,a0,a1,material):
    """X-axis cylinder section; angle zero is up, positive rotates toward +Z."""
    n=max(8,round(abs(a1-a0)/math.tau*{'near':128,'medium':80,'far':48}[b.lod]))
    vs=[]
    for x,rad in [(x0,r),(x1,r),(x0,r-thickness),(x1,r-thickness)]:
        for i in range(n+1):
            a=a0+(a1-a0)*i/n;vs.append((x,y+rad*math.cos(a),z+rad*math.sin(a)))
    k=n+1;fs=[]
    for i in range(n):
        fs.extend([(i,i+1,k+i+1,k+i),(2*k+i,3*k+i,3*k+i+1,2*k+i+1),
                   (i,2*k+i,2*k+i+1,i+1),(k+i,k+i+1,3*k+i+1,3*k+i)])
    if abs(a1-a0)<math.tau-1e-6:
        for i in [0,n]:fs.append((i,k+i,3*k+i,2*k+i))
    ob=b.mesh(name,vs,fs,material);smooth(ob)
    for v in ob.data.color_attributes['Weathering'].data:v.color=(1,1,1,1)
    # Continuous cylindrical UVs on the two large curved faces.
    uv=ob.data.uv_layers.active
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            vi=ob.data.loops[li].vertex_index;section,step=divmod(vi,k)
            uv.data[li].uv=((x0 if section in [0,2] else x1),r*(a0+(a1-a0)*step/n))
    return ob

def convergent_chute(b,name,start,end,width_in,width_out,wall,material,inlet_wall=None,transition=.65,edge_material=None):
    y0,z0=start;y1,z1=end
    points=[(-width_in/2,y0,z0),(width_in/2,y0,z0),(width_out/2,y1,z1),(-width_out/2,y1,z1)]
    floor=b.mesh(name+'_floor',points+[(x,y-.04,z) for x,y,z in points],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],material)
    for i,j in [(0,3),(1,2)]:
        a,c=points[i],points[j]
        # Low cheeks at the scraper clear its hinge, then rise to full containment height.
        t=min(.95,transition/abs(z1-z0));mid=tuple(a[k]+(c[k]-a[k])*t for k in range(3))
        base=[a,mid,c] if inlet_wall is not None else [a,c]
        heights=[inlet_wall,wall,wall] if inlet_wall is not None else [wall,wall]
        tops=[(q[0],q[1]+h,q[2]) for q,h in zip(base,heights)]
        offset=.025 if i==0 else -.025
        for k in range(len(base)-1):
            vs=[base[k],base[k+1],tops[k+1],tops[k]]
            b.mesh(name+'_wall',vs+[(x+offset,y,z) for x,y,z in vs],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],material)
        if edge_material:
            # End the hem just short of the discharge plane; do not close the outlet.
            tops[-1]=tuple(tops[-1][k]+(tops[-2][k]-tops[-1][k])*.025 for k in range(3))
            b.tube(name+'_rolled_edge',tops,.021,edge_material,minimum_segments=8)
    return floor
