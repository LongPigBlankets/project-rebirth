"""Editable-mesh contact audit for explicitly selected routes.
Allowed contacts are component names, with reasons supplied by each builder.
Surface intersections are tested; complete containment and motion need other checks.
"""
import bpy
from mathutils.bvhtree import BVHTree

def route_contacts(objects, allowed):
    bpy.context.view_layer.update()
    obs=[ob for ob in objects if ob.type=='MESH']
    trees={ob:BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
              [list(p.vertices) for p in ob.data.polygons]) for ob in obs}
    contacts=[];unexpected=[]
    for ob in obs:
        name=ob.name.split('.')[0]
        if name not in allowed:continue
        rules=allowed[name]
        for other in obs:
            if other==ob or 'port_fitting' in other:continue
            if not trees[ob].overlap(trees[other]):continue
            target=other.name.split('.')[0]
            reason=next((why for prefix,why in rules.items() if target==prefix or target.startswith(prefix+'_')),None)
            row={'route':ob.name,'component':other.name,'reason':reason}
            contacts.append(row)
            if reason is None:unexpected.append(row)
    return {'scope':'selected route surface intersections, all authored meshes; tagged dock fittings excluded; not containment or motion certification',
            'contacts':contacts,'unexpected':unexpected}
