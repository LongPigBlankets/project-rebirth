"""Match curved masonry to an existing wall's measured UV density (Blender Z-up).

Only the supplied mesh is edited. Cylindrical risers use arc length, not a metal
helper's planar projection; horizontal treads retain the wall's planar density.
"""
import math
import statistics


def vertical_density(ob):
    mesh = ob.data
    uv = mesh.uv_layers.active.data
    values = []
    for face in mesh.polygons:
        loops = list(face.loop_indices)
        for a, b in zip(loops, loops[1:] + loops[:1]):
            p = mesh.vertices[mesh.loops[a].vertex_index].co
            q = mesh.vertices[mesh.loops[b].vertex_index].co
            d = q-p
            if abs(d.z) > .03 and abs(d.x)+abs(d.y) < 1e-5:
                values.append((uv[b].uv-uv[a].uv).length/abs(d.z))
    assert values, 'Masonry reference needs vertical edges'
    density = statistics.median(values)
    assert density > 0 and max(abs(v-density) for v in values) < 1e-5
    return density


def match_course_uv(ob, reference, base_y):
    density = vertical_density(reference)
    mesh = ob.data
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        loops = list(face.loop_indices)
        points = [mesh.vertices[mesh.loops[i].vertex_index].co for i in loops]
        if abs(face.normal.z) > .9:
            for i, p in zip(loops, points): uv[i].uv = (p.x*density, p.y*density)
        else:
            angles = [math.atan2(-p.y, p.x) for p in points]
            if max(angles)-min(angles) > math.pi:
                angles = [a+math.tau if a < 0 else a for a in angles]
            for i, p, angle in zip(loops, points, angles):
                uv[i].uv = (angle*math.hypot(p.x,p.y)*density, (p.z-base_y)*density)
    measured = vertical_density(ob)
    assert abs(measured-density) < 1e-5, 'Dome and wall brick heights differ'
    ob['masonry_uv_per_m'] = density
    ob['masonry_reference'] = reference.name
    return {'reference': reference.name, 'uv_per_m': density,
            'measured_dome_uv_per_m': measured, 'riser_mapping': 'circumferential arc length',
            'tread_mapping': 'wall-density planar', 'geometry_changed_by_uv': False}
