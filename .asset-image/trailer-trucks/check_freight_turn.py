"""Measure continuous level-ground cab clearance over 75 degrees of yaw both ways."""
from pathlib import Path
import math
import sys
import bpy
import numpy as np

base = Path(__file__).resolve().parent
limit = math.radians(75)
for basename in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(base/'builds'/(basename+'.blend')))
    tractor = bpy.data.objects['Tractor']
    trailer = bpy.data.objects['Trailer | kingpin pivot']
    graph = bpy.context.evaluated_depsgraph_get()
    inverse = tractor.matrix_world.inverted()
    pivot = inverse @ trailer.matrix_world.translation

    def points(ob):
        obj = ob.evaluated_get(graph)
        data = obj.to_mesh()
        try:
            coords = np.empty(len(data.vertices)*3,dtype=np.float32)
            data.vertices.foreach_get('co',coords)
            matrix = np.asarray(inverse @ obj.matrix_world)
            return coords.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
        finally:
            obj.to_mesh_clear()

    cab_back = -math.inf
    for ob in tractor.children_recursive:
        if ob.type not in ('MESH','CURVE','FONT') or ob.name.startswith('Suspended coiled service hose'):
            continue
        xyz = points(ob)
        if len(xyz) and max(xyz[:,2])>1.62:
            cab_back = max(cab_back,max(xyz[:,1]))
    assert 2.10 < cab_back < 2.16
    tightest = (math.inf,None,None)
    for ob in trailer.children_recursive:
        if ob.type not in ('MESH','CURVE','FONT'):
            continue
        xyz = points(ob)
        if not len(xyz):continue
        x = xyz[:,0]-pivot.x
        y = xyz[:,1]-pivot.y
        # Projection behind the back plane is x sin(yaw) + y cos(yaw).
        # The minimum is at an endpoint or the stationary minimum inside the interval.
        for angles in (-limit,limit,np.arctan2(-x,-y)):
            distance = pivot.y-cab_back+x*np.sin(angles)+y*np.cos(angles)
            distance = np.where(np.abs(angles)<=limit,distance,np.inf)
            i = np.argmin(distance)
            if distance[i]<tightest[0]:
                ang = angles if np.isscalar(angles) else angles[i]
                tightest = (distance[i],math.degrees(ang),ob.name)
    print(f'CAB_SWEEP {basename}: {tightest[0]:.3f} m at {tightest[1]:+.1f} degrees; {tightest[2]}',flush=True)
    assert tightest[0]>.10,tightest
