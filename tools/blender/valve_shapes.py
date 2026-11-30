"""Round floating tray valves: 48mm disc, three retained legs, 9mm travel."""
import math

def valve_centres():
    result=[];pitch=.09
    for row in range(-20,21):
        v=row*pitch*math.sqrt(3)/2
        for col in range(-20,21):
            u=col*pitch+(row%2)*pitch/2;x=(u+v)/math.sqrt(2);z=(-u+v)/math.sqrt(2)
            if abs(u)+.026<.81 and math.hypot(u,v)+.026<1.12 and all(abs(v-w)>.027 for w in [-.6,0,.6]) and math.hypot(x-.90,z)>.24:
                result.append((x,z))
    return result

def valve_array(b,name,centres,y,mat):
    verts=[];faces=[];n={'near':16,'medium':12,'far':8}[b.lod]
    def box(cx,cz,angle,r0,r1,t0,t1,h0,h1):
        start=len(verts)
        for h in [h0,h1]:
            for r,t in [(r0,t0),(r1,t0),(r1,t1),(r0,t1)]:
                verts.append((cx+r*math.cos(angle)-t*math.sin(angle),y+h,cz+r*math.sin(angle)+t*math.cos(angle)))
        faces.extend(tuple(start+j for j in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for x,z in centres:
        start=len(verts)
        for h in [0,.0025]:verts.extend((x+.024*math.cos(i*math.tau/n),y+h,z+.024*math.sin(i*math.tau/n)) for i in range(n))
        faces.extend(tuple(start+j for j in [i,(i+1)%n,n+(i+1)%n,n+i]) for i in range(n))
        faces.extend([tuple(start+i for i in range(n-1,-1,-1)),tuple(start+n+i for i in range(n))])
        if b.lod!='far':
            for k in range(3):
                a=k*math.tau/3
                box(x,z,a,.015,.017,-.0015,.0015,-.015,.001)
                box(x,z,a,.015,.026,-.0015,.0015,-.015,-.012)
    ob=b.mesh(name,verts,faces,mat);ob['valve_count']=len(centres);ob['lift_m']=.009
    return ob
