"""Reusable workshop barrel rooflight, along X with a sloping curb plane.
Godot metre coordinates; caller opens the deck and supplies structural supports.
"""
import math
import bpy
from curved_shapes import segments, smooth


def workshop_glass():
    """Exact established Modern/Advanced Workshop glazing finish."""
    mat = bpy.data.materials.get('Workshop_Monitor_Glass')
    if mat is None:
        mat = bpy.data.materials.new('Workshop_Monitor_Glass')
        mat.use_nodes = True
        bs = mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = (.025, .07, .085, 1)
        bs.inputs['Roughness'].default_value = .22
        bs.inputs['Metallic'].default_value = .22
    return mat


def build(b, x0, x1, zc, radius, rise, deck_y, slope, frame, glass):
    """Metal curb/ribs, closed end glazing and a continuous curved glass shell."""
    n = segments(max(radius, rise), b.lod, minimum=12, span=math.pi)
    base = deck_y + .16
    def point(x, r, h, t):
        z = zc + r * math.cos(t)
        return (x, base + slope * (z-zc) + h * math.sin(t), z)
    def arch(name, xa, xb, r, h, thickness, mat):
        verts = [point(x, r-d, h-d, math.pi*i/n)
                 for x in [xa, xb] for d in [0, thickness] for i in range(n+1)]
        k = n+1
        faces = []
        for i in range(n):
            faces.extend([(i,i+1,2*k+i+1,2*k+i),
                          (k+i,3*k+i,3*k+i+1,k+i+1),
                          (i,k+i,k+i+1,i+1),
                          (2*k+i,2*k+i+1,3*k+i+1,3*k+i)])
        for i in [0,n]: faces.append((i,2*k+i,3*k+i,k+i))
        ob = b.mesh(name,verts,faces,mat);smooth(ob)
        return ob
    arch('Rooflight_glazing',x0,x1,radius,rise,.018,glass)
    for x in [x0, x0+(x1-x0)/3, x0+2*(x1-x0)/3, x1]:
        arch('Rooflight_rib',x-.025,x+.025,radius+.018,rise+.018,.042,frame)
    # Curb starts at the actual deck surface; metal surrounds an open aperture.
    for z in [zc-radius,zc+radius]:
        b.box('Rooflight_curb',( (x0+x1)/2, deck_y+slope*(z-zc)+.075,z),
              (x1-x0+.10,.18,.065),frame)
    for x in [x0,x1]:
        b.beam('Rooflight_end_curb',(x,deck_y+slope*(-radius)+.075,zc-radius),
               (x,deck_y+slope*radius+.075,zc+radius),.065,frame,depth=.18)
        profile=[point(xx,radius,rise,math.pi*i/n) for xx in [x-.009,x+.009] for i in range(n+1)]
        k=n+1
        b.mesh('Rooflight_end_glazing',profile,[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+
               [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],glass)
