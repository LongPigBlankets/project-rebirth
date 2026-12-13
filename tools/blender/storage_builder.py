"""Editable timber storage shed, three runtime LODs, and packed PBR maps.

Run in a fresh Blender: --background --factory-startup --python storage_builder.py
  -- --output /private/tmp/rebirth-storage
Blender -Y is the loading entrance; glTF converts it to Godot +Z.
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True)
parser.add_argument('--kit', default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
parser.add_argument('--skip-renders', action='store_true')
parser.add_argument('--design', choices=('original','rustic'), default='original')
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
OUT = os.path.abspath(args.output)
os.makedirs(OUT, exist_ok=True)
scope = {}
with open(args.kit) as source:
    exec(compile(source.read(), args.kit, 'exec'), scope)
Kit = scope['Kit']
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1400
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.40, 0.48, 1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = 0.45


def image(name, pixels, noncolor=False):
    h, w = pixels.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    img.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = os.path.join(OUT, name + '.png')
    img.file_format = 'PNG'
    img.save()
    return img


# Periodic, directional grain with growth rings, worn fibres and knot distortion.
# Baked once; the runtime uses ordinary shared PBR textures, not procedural shaders.
n = 1024
y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
rng = np.random.default_rng(431)
warp = 0.009 * np.sin(y * math.tau * 3) + 0.004 * np.sin(y * math.tau * 11)
knots = np.zeros_like(x)
for cx, cy in [(0.23, 0.36), (0.73, 0.78)]:
    dx = np.minimum(abs(x - cx), 1 - abs(x - cx))
    dy = np.minimum(abs(y - cy), 1 - abs(y - cy))
    influence = np.exp(-((dx / 0.055) ** 2 + (dy / 0.105) ** 2))
    warp += 0.047 * influence
    knots += influence * (0.5 + 0.5 * np.sin(np.sqrt((dx * 1.8) ** 2 + dy ** 2) * 220))
grain = np.sin((x + warp) * math.tau * 86) * 0.022
grain += np.sin((x + warp * 0.7) * math.tau * 231) * 0.010
cloud = np.sin(x * math.tau * 6 + np.sin(y * math.tau * 2)) * 0.024
weather = np.sin(x * math.tau * 13 + y * math.tau) * 0.014
noise = rng.random((n, n)).astype(np.float32) - 0.5
height = grain + cloud * 0.5 + noise * 0.006 - knots * 0.016
tone = grain + cloud + weather + noise * 0.018 - knots * 0.048
albedo = image('Storage_Timber_Color', np.stack([0.43 + tone, 0.365 + tone * 0.92, 0.285 + tone * 0.75], axis=-1))
if args.design == 'rustic':
    # Brown heartwood and darker grain marks on the split boards.
    rustic_tone = tone * 1.7
    albedo = image('Storage_SplitTimber_Color',np.stack([.29+rustic_tone,.17+rustic_tone*.70,.089+rustic_tone*.43],axis=-1))
roughness = image('Storage_Timber_Roughness', np.repeat(np.clip(0.83 + tone * 0.8, 0.65, 0.96)[:, :, None], 3, axis=2), True)
gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 6
gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 6
norm = np.stack([-gx, -gy, np.ones_like(gx)], axis=-1)
norm /= np.linalg.norm(norm, axis=-1)[:, :, None]
normal = image('Storage_Timber_Normal', norm * 0.5 + 0.5, True)


def material(name, color, rough=0.85, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    return mat


timber = material('Storage_Weathered_Timber', (0.22, 0.16, 0.09))
nodes, links = timber.node_tree.nodes, timber.node_tree.links
bsdf = nodes.get('Principled BSDF')
for img, socket in [(albedo, 'Base Color'), (roughness, 'Roughness')]:
    tex = nodes.new('ShaderNodeTexImage'); tex.image = img
    links.new(tex.outputs['Color'], bsdf.inputs[socket])
tex = nodes.new('ShaderNodeTexImage'); tex.image = normal
nm = nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.5
links.new(tex.outputs['Color'], nm.inputs['Color']); links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
# Vertex colour variation exports cleanly to glTF/Godot and avoids one material per board.
attribute = nodes.new('ShaderNodeVertexColor'); attribute.layer_name = 'Weathering'
multiply = nodes.new('ShaderNodeMixRGB'); multiply.blend_type = 'MULTIPLY'; multiply.inputs[0].default_value = 1
color_node = next(node for node in nodes if node.type == 'TEX_IMAGE' and node.image == albedo)
links.new(color_node.outputs['Color'], multiply.inputs[1]); links.new(attribute.outputs['Color'], multiply.inputs[2])
links.new(multiply.outputs[0], bsdf.inputs['Base Color'])
iron = material('Storage_Reclaimed_Iron', (0.065, 0.073, 0.074), 0.72, 0.65)
cloth = material('Storage_Hessian', (0.29, 0.235, 0.14), 0.98)
rope = material('Storage_Hemp_Rope', (0.19, 0.14, 0.085), 0.98)


def decorate(ob, axes=(0, 2), tint=1.0, bevel=0):
    """UV grain runs along the second axis; random origins prevent visible repeats."""
    mesh = ob.data
    uv = mesh.uv_layers.new(name='Grain')
    off = (random.random(), random.random())
    attr = mesh.color_attributes.new(name='Weathering', type='FLOAT_COLOR', domain='CORNER')
    for poly in mesh.polygons:
        a, b = axes
        if abs(poly.normal[a]) > 0.9:
            a = next(i for i in range(3) if i not in axes)
        if abs(poly.normal[b]) > 0.9:
            b = next(i for i in range(3) if i not in axes)
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (co[a] * 0.8 + off[0], co[b] * 0.32 + off[1])
            attr.data[li].color = (tint, tint, tint, 1)
    if bevel:
        mod = ob.modifiers.new('Worn_edges', 'BEVEL'); mod.width = bevel; mod.segments = 1
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob


def block(K, name, pos, size, mat=timber, lod='near', grain=None, tint=None, bevel=0.008, rotation=None):
    ob = K.box(name, 0, 0, 0, *size, mat)
    long_axis = max(range(3), key=lambda i: size[i])
    axes = grain or ((1 if long_axis == 0 else 0), long_axis)
    decorate(ob, axes, tint if tint is not None else random.uniform(0.78, 1.14), bevel if lod == 'near' else 0)
    ob.location = pos
    if rotation: ob.rotation_euler = rotation
    return ob


def beam(K, name, a, b, thickness, lod):
    a, b = Vector(a), Vector(b)
    ob = block(K, name, (a + b) / 2, (thickness, thickness, (b - a).length), lod=lod)
    ob.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return ob


def crate(K, x, y, z, size, lod):
    w, d, h = size
    block(K, 'Crate_body', (x, y, z + h / 2), size, lod=lod, tint=1.08)
    if lod == 'far': return
    for side in [-1, 1]:
        for offset in [-0.36, 0.36]:
            block(K, 'Crate_batten', (x + w * offset, y + side * (d / 2 + 0.02), z + h / 2), (0.07, 0.055, h + 0.02), lod=lod, tint=0.87)
        for zz in [z + 0.06, z + h - 0.06]:
            block(K, 'Crate_crossrail', (x, y + side * (d / 2 + 0.04), zz), (w, 0.07, 0.09), lod=lod)
    if lod == 'near':
        for i in range(1, 4):
            block(K, 'Crate_plank_seam', (x + w * (i / 4 - 0.5), y, z + h + 0.003), (0.008, d, 0.005), rope, bevel=0)


def barrel(K, x, y, z, lod):
    segments = {'near': 16, 'medium': 12, 'far': 8}[lod]
    rings = [(0, 0.31), (0.13, 0.35), (0.48, 0.395), (0.84, 0.35), (0.96, 0.31)]
    verts, faces = [], []
    # Individual stave seams without transparent materials.
    for i in range(segments):
        base = len(verts)
        for zz, r in rings:
            for a in [(i + 0.025) * math.tau / segments, (i + 0.975) * math.tau / segments]:
                verts.append((x + r * math.cos(a), y + r * math.sin(a), z + zz))
        for j in range(4): faces.append(tuple(base + k for k in [j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2]))
    mesh = bpy.data.meshes.new('Coopered_staves'); mesh.from_pydata(verts, [], faces); mesh.update()
    decorate(K.obj('Barrel_staves', mesh, timber), (0, 2), 0.92)
    for zz, r in [(0.13, 0.355), (0.76, 0.362)]:
        ob = K.cyl('Barrel_hoop', x, y, z + zz, r, 0.055, iron, segments=segments)
        decorate(ob)
    decorate(K.cyl('Barrel_lid', x, y, z + 0.945, 0.313, 0.025, timber, segments=segments))


def build(lod):
    random.seed(887)
    col = bpy.data.collections.new('STORAGE_' + lod.upper()); scene.collection.children.link(col)
    K = Kit(col)
    def box(name, pos, size, **kw): return block(K, name, pos, size, lod=lod, **kw)
    # All parts stay inside the existing 6 x 6m footprint. Timber sleepers seat on terrain.
    for xx in [-2.15, 0, 2.15]: box('Foundation_sleeper', (xx, 0, 0.10), (0.3, 5.25, 0.20), tint=0.65)
    if lod == 'far': box('Raised_deck', (0, 0, 0.245), (5.24, 5.24, 0.13))
    else:
        for i in range(25): box('Floorboard', (0, -2.52 + i * 0.21, 0.245), (5.24, 0.202, 0.13), grain=(1, 0))
    for side in [-1, 1]:
        box('Rim_joist', (side * 2.57, 0, 0.22), (0.15, 5.25, 0.23), tint=0.8)
        for yy in [-2.45, 0, 2.45]:
            box('Mortised_upright', (side * 2.45, yy, 1.395), (0.20, 0.20, 2.43), tint=0.77)
            if lod != 'far':
                for direction in [-1, 1]:
                    if abs(yy + direction * 0.62) < 2.6:
                        beam(K, 'Knee_brace', (side * 2.45, yy, 1.94), (side * 2.45, yy + direction * 0.62, 2.58), 0.12, lod)
        box('Eave_beam', (side * 2.45, 0, 2.54), (0.20, 5.22, 0.16), tint=0.72)
        # Rear half is enclosed; slatted upper front bay lets light into the shelves.
        if lod == 'far':
            box('Side_wall', (side * 2.51, 0, 1.40), (0.10, 4.95, 2.20))
        else:
            for i in range(23):
                yy = -2.42 + i * 0.22
                top = 1.52 if yy < -0.55 else 2.61
                box('Side_weatherboard', (side * 2.51, yy, (top + 0.32) / 2), (0.095, 0.21, top - 0.32))
            for zz in [1.77, 2.05, 2.33]: box('Ventilating_slat', (side * 2.515, -1.57, zz), (0.10, 1.95, 0.10), grain=(0, 1))
    # Rear wall and front wings, leaving a clear 2.3m central loading opening.
    step = 0.22 if lod != 'far' else 0.55
    count = round(4.96 / step)
    for i in range(count):
        xx = -2.48 + (i + 0.5) * 4.96 / count
        top = 3.79 - abs(xx) * 0.44
        for yy in [2.49, -2.49]:
            if yy < 0 and abs(xx) < 1.15:
                plank = box('Front_gable', (xx, yy, (top + 2.62) / 2), (4.96 / count - 0.007, 0.095, top - 2.62))
            else: plank = box('Gable_plank', (xx, yy, (top + 0.32) / 2), (4.96 / count - 0.007, 0.095, top - 0.32))
            # Cut each plank to the actual roof plane, not a centre-sampled height.
            # Especially important on far LOD's wider boards: a flat top protrudes.
            for vertex in plank.data.vertices:
                roof_limit = 3.73 - abs(vertex.co.x + xx) * 0.44
                vertex.co.z = min(vertex.co.z, roof_limit - plank.location.z)
            plank.data.update()
    for yy in [-2.53, 0, 2.53]:
        box('Tie_beam', (0, yy, 2.62), (5.18, 0.15, 0.16), grain=(1, 0), tint=0.72)
        for side in [-1, 1]: beam(K, 'Roof_rafter', (0, yy, 3.68), (side * 2.75, yy, 2.47), 0.15, lod)
        if lod != 'far': beam(K, 'King_post', (0, yy, 2.67), (0, yy, 3.73), 0.12, lod)
    for side in [-1, 1]:
        box('Door_jamb', (side * 1.17, -2.55, 1.44), (0.15, 0.16, 2.27), tint=0.73)
        # Doors are latched flat against the front wings, outside the clear entrance.
        box('Open_loading_door', (side * 1.87, -2.64, 1.39), (1.13, 0.07, 2.10), tint=0.91)
        for zz in [0.58, 2.20]:
            box('Door_rail', (side * 1.87, -2.70, zz), (1.13, 0.09, 0.12), grain=(2, 0), tint=0.75)
            if lod != 'far': box('Forged_hinge', (side * 1.42, -2.76, zz), (0.39, 0.018, 0.047), mat=iron, bevel=0.003)
        if lod != 'far': beam(K, 'Door_diagonal', (side * 1.37, -2.70, 0.63), (side * 2.37, -2.70, 2.15), 0.10, lod)
    box('Loading_step', (0, -2.72, 0.105), (2.2, 0.43, 0.21), grain=(1, 0), tint=0.77)
    # Cedar shakes overlap like real roofing. Medium keeps the rows; far keeps silhouette.
    slope = 0.44; angle = math.atan(slope)
    for side in [-1, 1]:
        box('Roof_deck', (side * 1.445, 0, 3.80 - 1.445 * slope), (2.89 * math.sqrt(1 + slope * slope), 5.72, 0.065), rotation=(0, side * angle, 0), grain=(1, 0), tint=0.74)
        if lod != 'far':
            for row in range(10):
                xx = 2.72 - row * 0.277
                columns = 16 if lod == 'near' else 1
                for j in range(columns + (1 if lod == 'near' and row % 2 else 0)):
                    span = 5.72 / columns
                    stagger = span * 0.5 if lod == 'near' and row % 2 else 0
                    start = max(-2.86, -2.86 + j * span - stagger)
                    end = min(2.86, -2.86 + (j + 1) * span - stagger)
                    yy = (start + end) / 2
                    box('Split_shake' if lod == 'near' else 'Shake_course', (side * xx, yy, 3.80 - xx * slope + 0.055), (0.40, end - start - 0.017, 0.026), rotation=(0, side * (angle - 0.025), 0), grain=(1, 0), tint=random.uniform(0.64, 1.04) if lod == 'near' else 0.84, bevel=0.002)
        for yy in [-2.87, 2.87]:
            beam(K, 'Barge_board', (0, yy, 3.82), (side * 2.89, yy, 2.55), 0.10, lod)
        box('Ridge_cap', (side * 0.07, 0, 3.845), (0.22, 5.78, 0.055), rotation=(0, side * angle, 0), grain=(0, 1), tint=0.80)
    # Interior racks and permanent props communicate storage, not current inventory.
    for yy in [0.70, 2.08]:
        for zz in [0.67, 1.52]: box('Shelf_board', (0, yy, zz), (4.30, 0.65, 0.065), grain=(1, 0), tint=0.95)
        for xx in [-2.07, 0, 2.07]: box('Shelf_leg', (xx, yy, 1.12), (0.075, 0.59, 1.67), tint=0.86)
    for x0, y0, z0, dims in [(-1.63,-1.55,0.32,(0.8,0.8,0.65)),(-1.58,-1.52,0.98,(0.67,0.65,0.55)),(-1.60,0.7,1.56,(0.70,0.55,0.57)),(0.9,2.05,0.71,(0.9,0.52,0.58)),(-0.6,2.05,1.56,(1.00,0.52,0.64))]:
        crate(K, x0, y0, z0, dims, lod)
    for xx, yy in [(1.8, -1.60), (1.72, -0.68), (0.86, -0.75)]: barrel(K, xx, yy, 0.32, lod)
    if lod != 'far':
        # Soft sack profile, gathered neck and visible hemp tie.
        for xx, yy, zz in [(0.20,0.7,1.56),(-0.55,0.7,0.71),(1.4,2.0,1.56)]:
            verts, faces = [], []
            profile = [(0,0.19),(0.08,0.25),(0.30,0.27),(0.48,0.20),(0.56,0.07),(0.61,0.09)]
            for j,(h,r) in enumerate(profile):
                for i in range(12):
                    a=i*math.tau/12; rr=r*(1+0.035*math.sin(i*4+j))
                    verts.append((xx+rr*math.cos(a),yy+rr*math.sin(a),zz+h))
            for j in range(5):
                for i in range(12): faces.append((j*12+i,j*12+(i+1)%12,(j+1)*12+(i+1)%12,(j+1)*12+i))
            faces.append(tuple(range(60,72)))
            mesh=bpy.data.meshes.new('Sack'); mesh.from_pydata(verts,[],faces); mesh.update()
            decorate(K.obj('Gathered_hessian_sack',mesh,cloth, smooth=True))
            decorate(K.cyl('Hemp_tie',xx,yy,zz+0.555,0.08,0.026,rope,segments=12))
    # Small square pegs on the front joints, no expensive tiny geometry at distance.
    if lod == 'near':
        for xx in [-2.45,-1.17,1.17,2.45]:
            for zz in [0.48,2.34,2.62]: box('Joinery_peg',(xx,-2.76,zz),(0.027,0.035,0.027),tint=0.62,bevel=0.002)
    # Geometric guard against wall/post tips punching through sloped roof at any LOD.
    wall_parts = ('Gable_plank', 'Front_gable', 'Side_wall', 'Side_weatherboard',
                  'Mortised_upright', 'Eave_beam', 'Knee_brace')
    bpy.context.view_layer.update()
    for ob in col.objects:
        if not ob.name.startswith(wall_parts): continue
        for vertex in ob.data.vertices:
            co = ob.matrix_world @ vertex.co
            underside = 3.80 - abs(co.x) * 0.44 - 0.065 * 0.5 * math.sqrt(1 + 0.44 ** 2)
            assert co.z <= underside - 0.01, f'{lod}: {ob.name} pokes into roof at {tuple(co)}'
    return col


if args.design == 'rustic':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from storage_rustic import RusticStore, bind_godot_colours
    rustic_store = RusticStore(Kit, timber, material, image, block, decorate)
    build = rustic_store.build

report = {}
collections, runtime = [], []
for lod in ['near','medium','far']:
    col = build(lod); collections.append(col)
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for source in col.objects:
        ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join()
    merged=bpy.context.object; merged.name='Storage_'+lod
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    merged.data.calc_loop_triangles()
    report[lod]={'triangles':len(merged.data.loop_triangles),'materials':len(merged.data.materials),'source_parts':len(col.objects), 'bounds_blender':[[min(v.co[i] for v in merged.data.vertices) for i in range(3)],[max(v.co[i] for v in merged.data.vertices) for i in range(3)]]}
    runtime.append(merged)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
# Godot consumes COLOR_0. Force the authored tints into that slot for the new design.
colour_export = dict(export_vertex_color='MATERIAL',export_all_vertex_colors=True) if args.design=='rustic' else {}
bpy.ops.export_scene.gltf(**colour_export,filepath=os.path.join(OUT,'timber_storage.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
if args.design=='rustic': bind_godot_colours(os.path.join(OUT,'timber_storage.glb'))
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]: col.hide_render=True; col.hide_viewport=True
ground=material('Review_ground',(0.105,0.125,0.095),0.96)
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.name='Review_ground'; bpy.context.object.data.materials.append(ground)
bpy.ops.object.light_add(type='AREA',location=(-5,-7,10)); key=bpy.context.object; key.data.energy=1600; key.data.size=6
key.rotation_euler=(Vector((0,0,1.5))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN'); bpy.context.object.data.energy=1.6; bpy.context.object.rotation_euler=(0.55,-0.4,-0.6)
bpy.ops.object.camera_add(location=(9,-12,8)); camera=bpy.context.object; scene.camera=camera
camera.rotation_euler=(Vector((0,0,1.7))-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.lens=48
for img in [albedo,roughness,normal]: img.pack()
if args.design == 'rustic':
    for img in rustic_store.textures: img.pack()
    for lod,r in report.items():
        low,high=r['bounds_blender']
        assert min(low[0], low[1])>=-3 and max(high[0],high[1])<=3
        assert low[2]>=-.001 and high[2]<=4.0
        assert r['materials']==(2 if lod=='far' else 4), (lod,r)
        assert r['triangles']<=dict(near=30000,medium=7000,far=3500)[lod], (lod,r)
    ground.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.26,.243,.221,1)
    world=scene.world.node_tree.nodes['Background']
    world.inputs[0].default_value=(.67,.70,.73,1); world.inputs[1].default_value=.65
    for location,power,size in [((1,-6.4,3.35),830,5),((4,5,6),1050,6)]:
        bpy.ops.object.light_add(type='AREA',location=location)
        fill=bpy.context.object;fill.data.energy=power;fill.data.size=size
        fill.rotation_euler=(Vector((0,.4,1.55))-fill.location).to_track_quat('-Z','Y').to_euler()
    camera.location=(-7.6,-10.0,5.2)
    camera.rotation_euler=(Vector((0,0,1.75))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO'; camera.data.ortho_scale=9.35
with open(os.path.join(OUT,'storage_metrics.json'),'w') as target: json.dump(report,target,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'timber_storage.blend'))
if not args.skip_renders:
    views = [('overview',(9,-12,8),(0,0,1.7),48),('entry',(4,-9,3.5),(0,-0.7,1.6),48)]
    if args.design=='rustic':
        views=[('overview',(-7.6,-10,5.2),(0,0,1.75),48),
               ('reverse',(8,10,5.5),(0,0,1.75),48),
               ('entry',(-2.6,-11,3.2),(0,-.70,1.55),48)]
    for name,pos,target,lens in views:
        if args.design=='rustic': camera.data.ortho_scale=7.1 if name=='entry' else 9.35
        camera.location=pos; camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.lens=lens
        scene.render.filepath=os.path.join(OUT,'review_'+name+'.png'); bpy.ops.render.render(write_still=True)
print('STORAGE_BUILD_COMPLETE',json.dumps(report))
