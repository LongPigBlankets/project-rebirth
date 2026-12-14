"""Build the four upper-grade stockade successors.

blender -b --python tools/blender/upper_fortifications.py -- OUTPUT_DIRECTORY
Run tools/dedupe_textures.py on each staged GLB before installation.
"""
import math
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fortification_builder import FortificationMesh, linear


DECK = 2.25
STONE = ("CAB794", "C8B395", "C0A783", "BDA887", "D2C2A9")
CAP = "DED1B6"
IRON = "544D46"
SAGE = "71857B"
PALE = "CAD0C8"
CONCRETE = "B8BCB3"
BASE = "898F83"
FRAME = "485149"
MORTAR = "8D7E69"


def railing(m, start, end, sections, modern):
    a, b = Vector(start), Vector(end)
    color = SAGE if modern else IRON
    for i in range(sections + 1):
        x, y = a.lerp(b, i / sections)
        m.block(x, y, DECK, .16, .16, .04, color, .02)
        m.post((x, y, DECK), (x, y, DECK + .79), .036, color)
    for level in ((.40, .79) if modern else (.79,)):
        m.post((*a, DECK + level), (*b, DECK + level), .04, color)


def steps(m, modern):
    x = 6.64
    landing = -.56 if modern else -.05
    run = (landing + 2.96) / 12
    for i in range(12):
        y = -2.96 + (i + .5) * run
        top = (i + 1) * DECK / 12
        if modern:
            m.block(x, y, top - .068, 1.28, run - .001, .068, "838D85", .012, top="ACB5AA")
        else:
            m.block(x, y, 0, 1.26, run, top, STONE[i % len(STONE)], .012, top=CAP)
    for sign in (-1, 1):
        edge = x + sign * .66
        if modern:
            m.post((edge, -2.92, .08), (edge, landing, DECK - .08), .096, SAGE, sides=6)
        else:
            def cheek(y, z):
                return [(edge - .09, y, 0), (edge + .09, y, 0),
                        (edge + .09, y, z), (edge - .09, y, z)]
            m.solid([cheek(-.04, DECK + .12), cheek(-2.97, .31)], "C9B89C")
        if modern or sign == 1:
            color = SAGE if modern else IRON
            for t in (0, .5, 1):
                y = -2.86 + t * (landing + 2.86)
                z = .18 + t * (DECK - .18)
                m.post((edge, y, z - .08), (edge, y, z + .79), .037, color)
            for h in ((.4, .79) if modern else (.79,)):
                m.post((edge, -2.86, .18 + h), (edge, landing, DECK + h), .043, color)


def courses(m, rng, x0, x1, y, z, rows, height, width, depth, palette):
    for row in range(rows):
        left = x0
        right = x0 + width * (.5 if row % 2 else 1)
        while left < x1 - .01:
            right = min(x1, right)
            m.block((left + right) / 2, y, z + row * height, right - left - .012,
                    depth, height - .012, rng.choice(palette), .018)
            left, right = right, right + width


def masonry(m, tower):
    rng = random.Random(41)
    m.block(0, 1.46, 0, 15.96, 2.66, 2.07, MORTAR)
    for y in (.115, 2.82):
        courses(m, rng, -7.99, 7.99, y, 0, 1, .30, .80, .20, ("938B72", "90876C", "ACA082"))
        courses(m, rng, -7.99, 7.99, y, .30, 6, .295, .80, .17, STONE)
        y = min(y, 2.74)
        for x in (-7.67, -4.32, -.92, 2.48, 5.88):
            for row in range(7):
                m.block(x, y, row * .295, .47, .39, .289, rng.choice(STONE), .025)
            m.block(x, y, 2.06, .62, .50, .19, CAP, .024)
    for side in (-1, 1):
        for row in range(7):
            for j in range(4):
                m.block(side * 7.946, .52 + j * .64, row * .295, .095, .629, .287,
                        rng.choice(STONE), .01)
    m.block(0, 1.44, 2.055, 15.98, 2.96, .14, "BDAB90", .02)
    for i in range(20):
        for j in range(5):
            m.block(-7.60 + i * .80, .25 + j * .60, DECK - .063, .792, .593,
                    .063, rng.choice((CAP, "D2C3AA", "D7C9B4")), .009)

    # The back wall has a continuous sloping silhouette and staggered facing stones.
    left = -5.02 if tower else -7.99
    span = 7.99 - left
    bays = 9 if tower else 11
    pitch = span / bays
    def stone(a, b, bottom, h, color):
        def ring(t):
            y = 1.94 + .24 * t
            return [(a, y, DECK + t), (b, y, DECK + t),
                    (b, 2.94, DECK + t), (a, 2.94, DECK + t)]
        m.solid([ring(bottom), ring(bottom + h)], color)
    m.block(left + span / 2, 2.54, DECK, span - .02, .06, 1.61, MORTAR)
    for row in range(5):
        for i in range(bays):
            a = left + pitch * i
            b = a + pitch
            center = (a + b) / 2
            if row == 2:
                pieces = [(a, center - .19), (center + .19, b)]
                m.block(center, 2.50, DECK + .64, .40, .035, .32, "343533")
                m.block(center, 2.27, DECK + .64, .40, .42, .028, "97866A")
            else:
                seam = center + (.17 if row % 2 else -.17)
                pieces = [(a, seam), (seam, b)]
            for start, end in pieces:
                stone(start + .004, end - .004, row * .32, .314, rng.choice(STONE))
    for i in range(bays):
        x = left + (i + .5) * pitch
        m.block(x, 2.63, DECK + 1.60, pitch - .012, .72, .12, "B1A78D", .018)
    # A thin decorative looping wire trim, one continuous low-poly ribbon of rings.
    count = bays * 24
    rings = []
    for i in range(count + 1):
        angle = math.tau * i / 12
        center = Vector((left + .08 + (span - .16) * i / count,
                         2.61 + .19 * math.cos(angle), DECK + 1.98 + .205 * math.sin(angle)))
        outward = Vector((0, math.cos(angle), math.sin(angle)))
        rings.append([center + outward * (.018 * math.cos(t)) + Vector((-.018 * math.sin(t), 0, 0))
                      for t in (0, math.tau / 3, 2 * math.tau / 3)])
    m.solid(rings, IRON)
    for i in range(bays + 1):
        x = left + .08 + (span - .16) * i / bays
        m.post((x, 2.61, DECK + 1.70), (x, 2.61, DECK + 2.18), .027, IRON)
    m.post((left, 2.61, DECK + 1.98), (7.98, 2.61, DECK + 1.98), .013, IRON, sides=5)


def bunker(m):
    # Clipped corners and a darker inset along the lower edge.
    def outline(w, d, h, clip):
        x, y = w / 2, d / 2
        return [(a, b + 1.18, h) for a, b in [
            (-x + clip, -y), (x - clip, -y), (x, -y + clip), (x, y - clip),
            (x - clip, y), (-x + clip, y), (-x, y - clip), (-x, -y + clip)]]
    m.solid([outline(15.99, 3.60, 0, .49), outline(15.99, 3.60, .22, .49)], BASE)
    m.solid([outline(15.95, 3.56, .22, .49), outline(15.20, 2.95, 2.02, .39)], CONCRETE)
    m.solid([outline(15.28, 3, 1.94, .39), outline(15.88, 3.50, 2.12, .47),
             outline(15.88, 3.50, DECK, .47)], PALE, "B6B9B1")
    for x in (-4.38, 2.80):
        m.block(x, -.41, .20, .45, .54, 1.83, "A1A89F", .04, .68)
    for x in (-6.25, 4.50):
        m.block(x, -.52, .81, 1.23, .15, .57, BASE, .022)
        m.block(x, -.605, .86, 1.12, .025, .47, "343D39")
        for j in range(4):
            m.block(x, -.634, .895 + j * .108, 1.10, .068, .053, SAGE)
    for x in (-7.10, -5.24, -3.28, -2.1, .14, 1.54, 3.50, 5.37, 7.1):
        m.post((x, -.608, .22), (x, -.304, 1.95), .009, "8E958A", sides=5)
        for z in (.44, 1.70):
            y = -.606 + (z - .22) * .17
            m.post((x + .16, y + .01, z), (x + .16, y - .015, z), .034, "797F76")
    for i in range(1, 10):
        m.block(-7.93 + i * 1.586, 1.18, DECK, .011, 3.40, .003, "8C9589")
    x = -1.01
    m.block(x, -.46, 0, 1.27, .34, 1.90, FRAME, .015)
    m.block(x, -.64, .04, 1.13, .05, 1.80, SAGE, .015)
    m.block(x + .40, -.69, .88, .16, .05, .057, "B59862")
    m.block(x, -.50, 1.94, .54, .25, .21, FRAME, .04)
    m.block(x, -.645, 1.97, .44, .055, .14, "lamp", .022)
    for dx in (-.14, .14):
        m.block(x + dx, -.68, 1.965, .018, .02, .159, FRAME)
    for i in range(12):
        m.block(-7.00 + i * 1.27, 2.75, DECK, 1.26, .29, .48, PALE, .012)
    for side in (-1, 1):
        m.block(side * 7.75, 1.27, DECK, .27, 2.52, .48, PALE, .025)


def lookout(m, modern):
    # The side facing the walkway is open from the paving to the soffit.
    cx, cy = -6.40, 1.32
    frame = FRAME if modern else "48423C"
    sill = DECK + .86
    ceiling = DECK + 2.23
    for y in (.16, 2.48):
        if modern:
            m.block(cx, y, DECK, 2.70, .18, .86, CONCRETE, .06)
        else:
            courses(m, random.Random(87), -7.74, -5.06, y, DECK, 6, .14, .36, .20,
                    ("AF7C58", "BC8C65", "B28161", "B48563"))
        m.block(cx, y, sill - .06, 2.80, .27, .09, BASE if modern else "C1936D", .018)
        m.block(cx, y, sill, 2.65, .05, 1.35, "glass")
        for i in range(5):
            m.block(-7.72 + i * .66, y, sill, .061, .12, 1.37, frame, .008)
        if not modern:
            m.block(cx, y, sill + .64, 2.67, .10, .042, frame)
    m.block(-7.71, cy, DECK, .18, 2.33, .86, CONCRETE if modern else "A77555")
    m.block(-7.71, cy, sill, .056, 2.32, 1.37, "glass")
    for y in (.16, .93, 1.71, 2.48):
        m.block(-7.71, y, sill, .12, .054, 1.37, frame)
    for x in (-7.71, -5.08):
        for y in (.18, 2.46):
            m.block(x, y, DECK, .16, .19, 2.26, frame, .022)
    if modern:
        m.block(cx, cy, ceiling, 3.05, 2.85, .29, PALE, .34, .91)
        m.block(cx, cy, ceiling + .29, 2.74, 2.53, .045, "919F93", .30)
        m.block(cx - .18, cy, ceiling + .33, .25, .25, .23, BASE, .028)
        m.post((cx - .18, cy, ceiling + .50), (cx - .18, cy, ceiling + 1.40), .024, FRAME)
        m.post((cx - .18, cy, ceiling + 1.40), (cx - .18, cy, ceiling + 1.5), .042, "lamp")
    else:
        m.block(cx, cy, ceiling, 3.08, 2.88, .15, frame, .03, top="68615A")
        for y in (-.095, 2.735):
            m.block(cx, y, ceiling + .15, 3.04, .05, .032, "875F45")
        for x in (-7.90, -4.90):
            m.block(x, cy, ceiling + .15, .05, 2.83, .032, "875F45")


def build(modern, tower):
    m = FortificationMesh()
    if modern:
        bunker(m)
    else:
        masonry(m, tower)
    if tower:
        lookout(m, modern)
    steps(m, modern)
    y = -.48 if modern else .02
    start = -7.45 if modern else -7.80
    if tower:
        start = -5.08
        m.post((start, y, DECK + .79), (start, .16, DECK + .79), .04, SAGE if modern else IRON)
    railing(m, (start, y), (5.98, y), 7 if tower else 8, modern)
    railing(m, (7.30, y), (7.30, 2.57 if modern else 1.95), 2, modern)
    if not tower:
        railing(m, (-7.45, y), (-7.45, 2.58 if modern else 1.96), 2, modern)
    return m


def weathering():
    """Seamless variation shared by stone, paint and concrete across all four models."""
    size = 512
    image = bpy.data.images.new("weathering", width=size, height=size, alpha=False)
    rng = np.random.default_rng(32)
    y, x = np.indices((size, size)) / size
    shade = rng.normal(.86, .04, x.shape)
    for n, weight in [(4, .04), (12, .048), (42, .046), (127, .05)]:
        grid = rng.standard_normal((n, n))
        for i in (0, 1):
            for j in (0, 1):
                u, v = x * n, y * n
                f = (1 - abs(u % 1 - i)) * (1 - abs(v % 1 - j))
                shade += weight * f * grid[(u.astype(int) + i) % n, (v.astype(int) + j) % n]
    pixels = np.ones((size, size, 4), dtype=np.float32)
    pixels[:, :, :3] = np.clip(shade, .38, 1)[:, :, None]
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image


def export(directory, grade, tower):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modern = grade == 4
    name = f"fortification_g{grade}" + ("_tower" if tower else "")
    shape = build(modern, tower)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(shape.vertices, [], shape.faces)
    mesh.update()
    model = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(model)
    model.select_set(True)
    bpy.context.view_layer.objects.active = model

    specials = {}
    for label in ("surface", "glass", "lamp"):
        if label != "surface" and label not in shape.finishes:
            continue
        mat = bpy.data.materials.new(name + "_" + label)
        mesh.materials.append(mat)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        shader = nodes.get("Principled BSDF")
        inputs = shader.inputs
        if label == "surface":
            texture = nodes.new("ShaderNodeTexImage")
            texture.image = weathering()
            surface = mat.node_tree
            base = inputs["Base Color"]
            surface.links.new(texture.outputs["Color"], base)
            inputs["Roughness"].default_value = .92
        elif label == "glass":
            inputs["Base Color"].default_value = (.14, .32, .29, 1) if modern else (.24, .22, .20, 1)
            inputs["Roughness"].default_value = .22
            inputs["Metallic"].default_value = .10
        else:
            inputs["Base Color"].default_value = (1, .64, .23, 1)
            inputs["Emission Color"].default_value = (1, .58, .18, 1)
            inputs["Emission Strength"].default_value = 1.6
        if label != "surface":
            specials[label] = len(mesh.materials) - 1

    uv = mesh.uv_layers.new()
    tint = mesh.color_attributes.new(name="Tint", type='FLOAT_COLOR', domain='CORNER')
    mesh.color_attributes.active_color = tint
    for poly, finish in zip(mesh.polygons, shape.finishes):
        poly.material_index = specials.get(finish, 0)
        axis = max(range(3), key=lambda a: abs(poly.normal[a]))
        if not poly.material_index:
            rgb = [linear(finish[i:i+2]) for i in (0, 2, 4)]
        for index in poly.loop_indices:
            x, y, z = mesh.vertices[mesh.loops[index].vertex_index].co
            uv.data[index].uv = ((y if axis == 0 else x) / 3, (y if axis == 2 else z) / 3)
            shade = .68 + .32 * min(1, z / .62)
            tint.data[index].color = (1, 1, 1, 1) if poly.material_index else (
                rgb[0] * shade, rgb[1] * shade, rgb[2] * shade, 1)
    bpy.ops.export_scene.gltf(filepath=str(directory / (name + ".glb")), use_selection=True,
                              export_vertex_color='ACTIVE', export_animations=False)
    # Mirror glTF's built-in vertex tint multiplication in the editable Blender source.
    color = surface.nodes.new("ShaderNodeVertexColor")
    color.layer_name = tint.name
    mix = surface.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    texture.location = (-850, 250)
    color.location = (-850, -70)
    mix.location = (-490, 230)
    surface.links.new(texture.outputs["Color"], mix.inputs[1])
    surface.links.new(color.outputs["Color"], mix.inputs[2])
    surface.links.new(mix.outputs[0], base)
    bpy.ops.wm.save_as_mainfile(filepath=str(directory / (name + ".blend")), compress=True)


if __name__ == "__main__":
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for grade in (3, 4):
        for tower in (False, True):
            export(output, grade, tower)
