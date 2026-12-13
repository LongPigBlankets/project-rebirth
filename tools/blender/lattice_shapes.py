"""Reusable connected lattice towers and box trusses, in Godot metre coordinates."""
from mathutils import Vector

def angle_member(b,name,p,q,width,material):
    if b.lod!='near':return b.beam(name,p,q,width*.80,material,depth=width*.40)
    p,q=Vector(p),Vector(q);axis=(q-p).normalized()
    ref=Vector((0,1,0)) if abs(axis.y)<.9 else Vector((1,0,0))
    u=axis.cross(ref).normalized();v=axis.cross(u);w=width/2;t=width*.18
    profile=[(-w,-w),(w,-w),(w,-w+t),(-w+t,-w+t),(-w+t,w),(-w,w)]
    verts=[tuple(c+u*x+v*y) for c in [p,q] for x,y in profile];n=len(profile)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return b.mesh(name,verts,faces,material)

def tower(b,name,levels,steel,dark,centre_x=0,member=.18):
    """Levels are (height, half-width, half-depth). Braces land at leg nodes."""
    nodes=[]
    for y,x,z in levels:nodes.append([(centre_x+sx*x,y,sz*z) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for row in range(len(nodes)-1):
        for i in range(4):angle_member(b,name+'_leg',nodes[row][i],nodes[row+1][i],member,steel)
        for i in range(4):
            j=(i+1)%4
            angle_member(b,name+'_diagonal',nodes[row][i],nodes[row+1][j],member*.62,steel)
            if b.lod!='far':
                normal=Vector([(0,0,-1),(1,0,0),(0,0,1),(-1,0,0)][i])*member*.62
                p=Vector(nodes[row][j]);q=Vector(nodes[row+1][i])
                angle_member(b,name+'_counterbrace',p+normal,q+normal,member*.40,dark)
                for endpoint in [p,q]:b.beam(name+'_brace_shoe',endpoint,endpoint+normal,member*.65,steel)
    for row,points in enumerate(nodes):
        for i in range(4):
            angle_member(b,name+'_ring',points[i],points[(i+1)%4],member*.72,steel)
            if b.lod=='near':b.box(name+'_node_plate',points[i],(member*1.3,member*1.8,member*.85),steel)
    return nodes

def cross_truss(b,name,x0,x1,y0,y1,half_depth,panels,steel,dark,member=.16):
    """Four chords and connected rectangular truss panels."""
    for y in (y0,y1):
        for z in (-half_depth,half_depth):angle_member(b,name+'_chord',(x0,y,z),(x1,y,z),member,steel)
    for i in range(panels+1):
        x=x0+(x1-x0)*i/panels
        for z in (-half_depth,half_depth):
            angle_member(b,name+'_vertical',(x,y0,z),(x,y1,z),member*.65,steel)
            if i<panels:
                nx=x0+(x1-x0)*(i+1)/panels
                angle_member(b,name+'_web',(x,y0 if i%2==0 else y1,z),(nx,y1 if i%2==0 else y0,z),member*.58,dark)
        for y in (y0,y1):angle_member(b,name+'_tie',(x,y,-half_depth),(x,y,half_depth),member*.65,steel)
