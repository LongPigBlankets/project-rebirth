"""Extend the forward structure of the specialist trailers in tractor design coordinates."""
from mathutils import Vector


def extend_front(tractor, trailer, planked=False):
    inverse = tractor.matrix_world.inverted()
    for ob in list(trailer.children):
        name = ob.name
        if name.startswith('Trailer air line coupling') or (planked and name.startswith('Headboard')):
            ob.location.y -= .90
            continue
        rails = name.startswith(('Main tapered trailer beam', 'Continuous steel rub rail', 'Bed perimeter upper rolled edge'))
        plank = planked and name.startswith('Weathered deck plank')
        fixed = name.startswith(('Deck transverse joist', 'Side marker rubber seal', 'Amber side marker', 'Countersunk deck fixing'))
        if ob.type != 'MESH' or not (rails or plank or fixed):
            continue
        local = inverse @ ob.matrix_world
        if fixed:
            centre = sum((local @ Vector(p)).y for p in ob.bound_box) / 8
            if 4.29 < centre < 4.46:
                ob.location.y -= .90
        else:
            delta = local.to_3x3().inverted() @ Vector((0,-.90,0))
            for vertex in ob.data.vertices:
                if (local @ vertex.co).y < 4.36:
                    vertex.co += delta
    for ob in tractor.children:
        if ob.name.startswith('Suspended coiled service hose'):
            local = inverse @ ob.matrix_world
            delta = local.to_3x3().inverted() @ Vector((0,-.90,0))
            for spline in ob.data.splines:
                for point in spline.points:
                    factor = max(0,min(1,((local @ point.co.xyz).y-2.15)/(4.29-.041-2.15)))
                    point.co.xyz += delta * factor


def follow_service_sockets(tractor, trailer):
    """Blend the free hose coils from a stationary cab to the moving trailer sockets."""
    for hose in tractor.children:
        if not hose.name.startswith('Suspended coiled service hose') or hose.data.shape_keys:
            continue
        basis = hose.shape_key_add(name='Straight ahead')
        cosine = hose.shape_key_add(name='Kingpin radial displacement')
        sine = hose.shape_key_add(name='Kingpin tangential displacement')
        local = tractor.matrix_world.inverted() @ hose.matrix_world
        reverse = local.to_3x3().inverted()
        pivot = tractor.matrix_world.inverted() @ trailer.matrix_world.translation
        for i, point in enumerate(basis.data):
            factor = i/(len(basis.data)-1)
            weight = factor*factor*(3-2*factor)
            dx,dy,_ = local @ point.co - pivot
            cosine.data[i].co += reverse @ Vector((dx,dy,0)) * weight
            sine.data[i].co += reverse @ Vector((-dy,dx,0)) * weight
        for key, expression in ((cosine,'cos(yaw)-1'),(sine,'sin(yaw)')):
            key.slider_min=-2
            driver=key.driver_add('value').driver
            variable=driver.variables.new()
            variable.name='yaw'
            variable.type='SINGLE_PROP'
            variable.targets[0].id=trailer
            variable.targets[0].data_path='rotation_euler[2]'
            driver.expression=expression
