"""Removable drop sides and tailgate for the regular flatbed, relative to its deck.

blender -b --factory-startup --python tools/blender/lorry_sides.py -- OUTPUT_DIR
"""
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from fortification_builder import FortificationMesh, linear
from dedupe_textures import read_glb, write_glb, externalise

bpy.ops.wm.read_factory_settings(use_empty=True)
m = FortificationMesh()
steel, cap, shadow, latch = '969591', 'BCBCB9', '424649', '676865'
front, rear = 3.609, -8.026
bay = (front - rear) / 5
panels = {}


def gate(side, center, length, index):
    # Along a bay, outwards from the clear deck, upwards. Side 0 is the tailgate.
    def point(t, d, h):
        if side:
            return side * (1.224 + d), center + t, h
        return t, rear - d, h

    def block(t, d, h, width, depth, height, finish):
        w, l = (depth, width) if side else (width, depth)
        m.block(*point(t, d, h), w, l, height, finish)

    # Two courses of sheet steel in a channel frame.
    key = 'sheet%d' % index
    panels[key] = side, center, length, index
    for base in (.032, .448):
        block(0, .022, base, length - .018, .026, .403, key)
    block(0, .023, .002, length - .005, .046, .043, steel)
    block(0, .022, .427, length - .009, .038, .024, latch)
    block(0, .024, .449, length - .009, .043, .009, cap)
    block(0, .024, .839, length - .005, .048, .042, cap)
    for sign in (-1, 1):
        end = sign * (length / 2 - .023)
        block(end, .024, .018, .041, .048, .847, steel)
        # Over-centre lock, keeper plate and handle.
        block(end - sign * .043, .052, .657, .111, .014, .082, shadow)
        block(end - sign * .078, .064, .676, .145, .018, .034, cap)
        block(end - sign * .143, .061, .669, .021, .025, .053, latch)
        t = sign * length * .326
        block(t, .046, .013, .080, .022, .133, latch)
        block(t, .059, .099, .026, .007, .026, cap)
        m.post(point(t - .084, .055, .028), point(t + .084, .055, .028), .024, steel)
        block(sign * length * .418, .042, .122, .141, .012, .052, shadow)
        block(sign * length * .418, .051, .129, .128, .009, .038, 'EAA044' if side else 'C73325')


for s in (-1, 1):
    for i in range(5):
        gate(s, front - (i + .5) * bay, bay, i + (5 if s > 0 else 0))
gate(0, 0, 2.54, 10)

mesh = bpy.data.meshes.new('Drop sides')
mesh.from_pydata(m.vertices, [], m.faces)
mesh.update()
assert not mesh.validate()
paint = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
uv = mesh.uv_layers.new(name='UVMap')
albedo = here.parents[1] / 'assets/vehicles/trailer_trucks/flatbed_regular_flatbed_regular_Albedo.png'
for name in ('Galvanised fittings', 'Headboard steel'):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes['Principled BSDF']
    if name == 'Headboard steel':
        source = tree.nodes.new('ShaderNodeTexImage')
        source.image = bpy.data.images.load(str(albedo))
    else:
        source = tree.nodes.new('ShaderNodeVertexColor')
        source.layer_name = 'Color'
    tree.links.new(source.outputs[0], shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = .67
    mesh.materials.append(mat)

for face, finish in zip(mesh.polygons, m.finishes, strict=True):
    if finish not in panels:
        rgb = tuple(linear(finish[j:j+2]) for j in (0, 2, 4))
        for i in face.loop_indices:
            paint.data[i].color = (*rgb, 1)
        continue
    # Mirror and crop the front board's exposed face to vary the wear across bays.
    side, center, length, index = panels[finish]
    face.material_index = 1
    for i in face.loop_indices:
        x, y, z = mesh.vertices[mesh.loops[i].vertex_index].co
        p = .5 + ((y if side else x) - center) / length
        if index % 2:
            p = 1 - p
        h = (z - .032) / .819
        if index % 3 == 1:
            h = 1 - h
        p = .08 * (index % 3) + .82 * p
        uv.data[i].uv = (.102889 + .008156*h, 1 - (.81879 + .02618*p))
        paint.data[i].color = (1, 1, 1, 1)

obj = bpy.data.objects.new('lorry_sides', mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.update()
out = Path(sys.argv[sys.argv.index('--') + 1])
out.mkdir(parents=True, exist_ok=True)
glb = out / 'lorry_sides.glb'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'lorry_sides.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB')
doc, binary = read_glb(glb)
write_glb(glb, *externalise(doc, binary, {0: albedo.name}))
