"""Height envelopes in metres above the finished core slab datum."""
CORE_HEIGHT = 60
G2_CHIMNEY_HEIGHT = 72
G2_PETROLEUM_TANK_HEIGHT = 72
CHIMNEY_PREFIXES = ('Chimney', 'Clean stack', 'Exhaust chimney')


def height_limit(key, assembly):
    if key == 'refinery_g2':
        return G2_PETROLEUM_TANK_HEIGHT if assembly.startswith('Front process tank ') else CORE_HEIGHT
    if key.endswith('_g2') and any(assembly == name or assembly.startswith(name + ' ')
                                   for name in CHIMNEY_PREFIXES):
        return G2_CHIMNEY_HEIGHT
    return CORE_HEIGHT


def validate_height(key, objects):
    for obj in objects:
        if obj.type != 'MESH' or obj.name == 'Ground':
            continue
        top = max(obj.location.z + corner[2] for corner in obj.bound_box)
        limit = height_limit(key, obj.name)
        assert top <= limit + .001, (key, obj.name, top, limit)
