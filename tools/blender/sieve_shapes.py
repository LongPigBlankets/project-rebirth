"""Perforated sieve plates with welded shared edges, metre coordinates.

Hexagonal Voronoi cells exactly tile a triangular drilling grid. Clipping the
cells to the tray perimeter avoids a slow boolean per hole. Only the plate's
outer boundary and hole edges are extruded; there are no internal cell walls.
"""
import math

def sieve_deck(b,name,y,sign,mat):
    pitch={'near':.035,'medium':.070,'far':.140}[b.lod]
    n=12 if b.lod=='near' else 6
    radius=1.183; hole_radius=pitch*(.006/.035)
    vertices=[];faces=[];lookup={};edges={};centres=[]
    def vertex(u,v,yy):
        key=(round(u,8),round(v,8),round(yy,8))
        if key not in lookup:
            lookup[key]=len(vertices)
            vertices.append(((u+v)/math.sqrt(2),yy,(-u+v)/math.sqrt(2)))
        return lookup[key]
    def clip(poly,nx,nz,d):
        result=[]
        for a,c in zip(poly,poly[1:]+poly[:1]):
            da=a[0]*nx+a[1]*nz-d;dc=c[0]*nx+c[1]*nz-d
            if da<=1e-10:result.append(a)
            if (da>1e-10)!=(dc>1e-10):
                t=da/(da-dc);result.append((a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1])))
        return result
    sides=96 if b.lod=='near' else 64 if b.lod=='medium' else 40
    limits=[(math.cos(i*math.tau/sides),math.sin(i*math.tau/sides),radius*math.cos(math.pi/sides)) for i in range(sides)]
    limits.append((sign,0,.92))
    span=math.ceil(radius/pitch)+2
    for row in range(-2*span,2*span+1):
        v=row*pitch*math.sqrt(3)/2
        if abs(v)>radius+pitch:continue
        for col in range(-span,span+1):
            u=col*pitch+(row%2)*pitch/2
            if u*u+v*v>(radius+pitch)**2 or sign*u>.92+pitch:continue
            angles=[math.pi/6+i*math.tau/n for i in range(n)]
            # Alternate hex corners and edge midpoints for the twelve-sided hole.
            poly=[]
            for ang in angles:
                nearest=round(ang/(math.pi/3))*(math.pi/3)
                r=pitch/2/math.cos(ang-nearest)
                poly.append((u+r*math.cos(ang),v+r*math.sin(ang)))
            full=abs(u)+pitch<.80 and math.hypot(u,v)+pitch<1.10
            # Clear drilled holes away from removable-panel joints and stiffeners.
            full=full and abs(v)>.018 and abs(abs(v)-.60)>.018
            # Bottom draw pocket and its tray opening occupy this local region.
            x,z=(u+v)/math.sqrt(2),(-u+v)/math.sqrt(2)
            full=full and math.hypot(x-.90,z)>.24
            for nx,nz,d in limits:
                if not poly:break
                if any(p[0]*nx+p[1]*nz>d+1e-10 for p in poly):poly=clip(poly,nx,nz,d)
            if len(poly)<3:continue
            upper=[vertex(a,c,y) for a,c in poly];lower=[vertex(a,c,y-.003) for a,c in poly]
            if full:
                assert len(poly)==n
                hu=[vertex(u+hole_radius*math.cos(t),v+hole_radius*math.sin(t),y) for t in angles]
                hl=[vertex(u+hole_radius*math.cos(t),v+hole_radius*math.sin(t),y-.003) for t in angles]
                for i in range(n):
                    j=(i+1)%n
                    faces.extend([(upper[i],upper[j],hu[j],hu[i]),(lower[j],lower[i],hl[i],hl[j]),(hu[i],hu[j],hl[j],hl[i])])
                centres.append((x,z))
            else:faces.extend([tuple(upper),tuple(reversed(lower))])
            for i in range(len(upper)):
                j=(i+1)%len(upper);key=tuple(sorted((upper[i],upper[j])))
                if key in edges:edges.pop(key)
                else:edges[key]=(upper[i],upper[j],lower[j],lower[i])
    faces.extend(edges.values())
    ob=b.mesh(name,vertices,faces,mat)
    ob['hole_count']=len(centres);ob['visual_pitch_m']=pitch
    ob['nominal_hole_diameter_m']=.012
    return ob,centres
