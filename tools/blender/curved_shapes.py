"""Reusable curved-surface tessellation and split normals; no topology/UV welding.
GLB is polygonal: chord error controls silhouettes; split normals keep smooth walls
and hard rims. Coincident corners are considered only within one authored object.
"""
import math
from mathutils import Vector

def segments(radius,lod,minimum=8,span=math.tau):
    error={'near':.006,'medium':.025,'far':.08}[lod]
    step=2*math.acos(max(-1,min(1,1-error/max(abs(radius),error))))
    return max(minimum,min({'near':64,'medium':40,'far':24}[lod],math.ceil(abs(span)/max(step,.01))))

def smooth(ob,angle=math.radians(50)):
    mesh=ob.data;mesh.update();groups={}
    for face in mesh.polygons:
        if face.area<1e-12:continue
        for vi in face.vertices:
            key=tuple(round(v,6) for v in mesh.vertices[vi].co)
            groups.setdefault(key,[]).append(face.normal.copy())
    normals=[(0,0,0)]*len(mesh.loops);threshold=math.cos(angle)
    for face in mesh.polygons:
        face.use_smooth=True
        for li in face.loop_indices:
            key=tuple(round(v,6) for v in mesh.vertices[mesh.loops[li].vertex_index].co)
            normal=sum((n for n in groups.get(key,[]) if n.dot(face.normal)>threshold),Vector())
            normals[li]=tuple(normal.normalized() if normal.length>1e-9 else face.normal)
    mesh.normals_split_custom_set(normals)
    ob['curved_surface']='split normals; hard profile transitions retained'
    return ob
