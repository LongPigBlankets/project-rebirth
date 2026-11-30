"""Smooth spherical vessel heads with real wall thickness and an optional crown bore."""
import math
from curved_shapes import smooth

def spherical_head(b,name,base_y,radius,rise,thickness,bore_radius,material):
    assert 0 < bore_radius < radius and 0 < thickness < rise <= radius
    sphere_radius=(radius*radius+rise*rise)/(2*rise)
    rings={'near':32,'medium':24,'far':16}[b.lod]
    segments={'near':96,'medium':64,'far':40}[b.lod]
    edge=math.asin(radius/sphere_radius);crown=math.asin(bore_radius/sphere_radius)
    profile=[]
    for i in range(rings+1):
        angle=edge+(crown-edge)*i/rings
        r=sphere_radius*math.sin(angle)
        y=base_y+sphere_radius*math.cos(angle)-(sphere_radius-rise)
        profile.append((r,y))
    profile+= [(r,y-thickness) for r,y in reversed(profile)]
    verts=[(r*math.cos(i*math.tau/segments),y,r*math.sin(i*math.tau/segments)) for r,y in profile for i in range(segments)]
    faces=[]
    for j in range(len(profile)):
        for i in range(segments):
            nj=(j+1)%len(profile);ni=(i+1)%segments
            faces.append((j*segments+i,j*segments+ni,nj*segments+ni,nj*segments+i))
    ob=b.mesh(name,verts,faces,material)
    # A formed head is continuous sheet: per-face random tint would expose the tessellation.
    for value in ob.data.color_attributes['Weathering'].data:value.color=(.99,.99,.99,1)
    return smooth(ob)
