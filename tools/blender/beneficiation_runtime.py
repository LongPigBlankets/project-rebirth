"""Batch the editable plant by shared rigid motion and retain both maintenance rigs."""
from collections import defaultdict

def plant_parts(scene, plant):
    geometry = [o for o in plant.all_objects if o.type in {'MESH','CURVE','FONT'}]
    groups = defaultdict(list)
    def driver_for(obj):
        while obj:
            if obj.animation_data and obj.animation_data.action:
                return obj
            obj = obj.parent
        return None
    for obj in geometry:
        groups[driver_for(obj)].append(obj)
    fixed = groups.pop(None)
    scene.frame_set(1)
    inverse_rest = {driver: driver.matrix_world.inverted() for driver in groups}
    # The review sources key these frames. Equivalent travel is common across the press plate and cloth parts.
    frames = sorted({1,36,41,55,67,87,95,scene.frame_end})
    signatures = defaultdict(list)
    for f in frames:
        scene.frame_set(f)
        for driver, inv in inverse_rest.items():
            matrix = driver.matrix_world @ inv
            signatures[driver].extend(round(value,5) for row in matrix for value in row)
    buckets = defaultdict(list)
    drivers = {}
    for driver, objects in groups.items():
        signature = tuple(signatures[driver])
        buckets[signature].extend(objects)
        drivers.setdefault(signature,driver)
    nodes = {'ProcessPlant': fixed}
    motion = {}
    for signature, objects in buckets.items():
        key = 'MovingAssembly%02d' % len(motion)
        driver = drivers[signature]
        nodes[key] = objects
        motion[key] = driver, inverse_rest[driver]
    scene.frame_set(1)
    return nodes, motion

def animate_parts(scene, parts, motion):
    by_name = {part.name:part for part in parts}
    # The joined meshes are in world space at rest. Sample relative world transforms
    # to retain nested trolley travel and the changing lengths of both rope falls.
    for f in range(1,scene.frame_end+1):
        scene.frame_set(f)
        for key,(src,inverse_rest) in motion.items():
            dst = by_name[key]
            dst.matrix_world = src.matrix_world @ inverse_rest
            for channel in ('location','rotation_euler','scale'):
                dst.keyframe_insert(data_path=channel, frame=f)
    scene.frame_set(1)
