"""Standard Blender review renders for built GLBs (near LOD only).

/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/blender/review_render.py -- --glb A.glb [--glb B.glb ...] --out DIR \
  [--views sw,ne,se,nw,top,south,east,west,north] [--water -0.12] [--show-ports] [--res 1400x1000]

Several GLBs are laid out west to east with a 2 m gap, so a family renders side by side. Port
markers (Port_*) can be shown as small spheres. Writes <label>-<view>.png into --out.
Godot and Blender differ only by axis convention: Godot +Z (south) is Blender -Y.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--glb', action='append', required=True)
p.add_argument('--out', required=True)
p.add_argument('--label')
p.add_argument('--views', default='sw,ne,top,south,east')
p.add_argument('--water', type=float)
p.add_argument('--show-ports', action='store_true')
p.add_argument('--res', default='1400x1000')
args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
label = args.label or Path(args.glb[0]).stem

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cursor = 0.0
lo = Vector((1e9, 1e9, 1e9))
hi = Vector((-1e9, -1e9, -1e9))
ports = []
for path in args.glb:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [ob for ob in bpy.data.objects if ob not in before]
    roots = [ob for ob in added if ob.parent is None]
    for ob in added:
        if ob.type == 'MESH' and (ob.name.endswith('_medium') or ob.name.endswith('_far') or '_medium.' in ob.name or '_far.' in ob.name):
            ob.hide_render = True
            ob.hide_viewport = True
    bpy.context.view_layer.update()
    meshes = [ob for ob in added if ob.type == 'MESH' and not ob.hide_render]
    mlo = Vector((1e9, 1e9, 1e9))
    mhi = Vector((-1e9, -1e9, -1e9))
    for ob in meshes:
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            mlo = Vector(map(min, mlo, w))
            mhi = Vector(map(max, mhi, w))
    shift = cursor - mlo.x if len(args.glb) > 1 else 0.0
    for ob in roots:
        ob.location.x += shift
    bpy.context.view_layer.update()
    cursor = mhi.x + shift + 2.0
    lo = Vector(map(min, lo, mlo + Vector((shift, 0, 0))))
    hi = Vector(map(max, hi, mhi + Vector((shift, 0, 0))))
    ports += [ob for ob in added if ob.type == 'EMPTY' and ob.name.startswith('Port_')]

center = (lo + hi) / 2
size = hi - lo
radius = max(size.length / 2, 1.0)


def material(name, rgb, rough=1.0, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*rgb, 1)
        bsdf.inputs['Emission Strength'].default_value = emission
    return m


bpy.ops.mesh.primitive_plane_add(size=1, location=(center.x, center.y, -0.002))
ground = bpy.context.object
ground.scale = (size.x + 40, size.y + 40, 1)
ground.data.materials.append(material('Review_Ground', (0.19, 0.25, 0.21)))
if args.water is not None:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center.x - size.x / 2 - 6, center.y, args.water))
    water = bpy.context.object
    water.scale = (12, size.y + 40, 1)
    water.data.materials.append(material('Review_Water', (0.15, 0.28, 0.31), 0.3))
if args.show_ports:
    marker_material = material('Review_Port', (0.95, 0.75, 0.1), 0.5, 2.0)
    for empty in ports:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=empty.matrix_world.translation)
        bpy.context.object.data.materials.append(marker_material)

sun = bpy.data.objects.new('Review_Sun', bpy.data.lights.new('Review_Sun', 'SUN'))
sun.data.energy = 3.0
sun.data.angle = math.radians(5)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new('Review_World')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.36, 0.40, 0.39, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
scene.render.engine = 'BLENDER_EEVEE'
scene.view_settings.view_transform = 'Standard'
width, height = map(int, args.res.split('x'))
scene.render.resolution_x = width
scene.render.resolution_y = height
camera = bpy.data.objects.new('Review_Camera', bpy.data.cameras.new('Review_Camera'))
scene.collection.objects.link(camera)
scene.camera = camera
aspect = width / height

# Blender directions for the Godot compass: north is +Y, south -Y, east +X, west -X.
THREE_QUARTER = {'sw': (-1, -1), 'se': (1, -1), 'ne': (1, 1), 'nw': (-1, 1)}
ORTHO = {'south': Vector((0, -1, 0)), 'north': Vector((0, 1, 0)), 'east': Vector((1, 0, 0)), 'west': Vector((-1, 0, 0)), 'top': Vector((0, 0, 1))}
for view in args.views.split(','):
    if view in THREE_QUARTER:
        dx, dy = THREE_QUARTER[view]
        direction = Vector((dx, dy, 1.05)).normalized()
        camera.data.type = 'PERSP'
        camera.data.lens = 40
        distance = radius * 2.35 / min(1.0, aspect * 0.75) + 2
        camera.location = center + direction * distance
    elif view in ORTHO:
        direction = ORTHO[view]
        camera.data.type = 'ORTHO'
        if view == 'top':
            extent = max(size.x, size.y * aspect)
        elif view in ('south', 'north'):
            extent = max(size.x, size.z * aspect)
        else:
            extent = max(size.y, size.z * aspect)
        camera.data.ortho_scale = extent * 1.15 + 1
        camera.location = center + direction * (radius * 4 + 10)
    else:
        raise SystemExit('Unknown view: ' + view)
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    if view == 'top':
        camera.rotation_euler = (0, 0, 0)
    camera.data.clip_end = distance * 4 if view in THREE_QUARTER else radius * 12 + 40
    scene.render.filepath = str(out / f'{label}-{view}.png')
    bpy.ops.render.render(write_still=True)
    print('REVIEW_RENDER', scene.render.filepath)
