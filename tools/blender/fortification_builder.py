"""Rebuild the approved rampart and stockade from the game checkout.

blender -b --python tools/blender/fortification_builder.py -- OUTPUT_DIRECTORY
Writes editable .blend sources and staged GLBs. Before installation, externalise
the baked albedo with tools/dedupe_textures.py --glb and --install-dir.
"""
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "clay": "8E6F4D", "turf": "697347", "sedge": "828B57",
    "fieldstone": "8D8874", "bark": "594437", "oak": "82664A",
    "heartwood": "AB8A61", "board": "957655", "shingle": "655C48",
    "iron": "494F4C",
}


def linear(channel):
    value = int(channel, 16) / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def make_material(name):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    connect = material.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .9
    color = PALETTE[name]
    rgb = [linear(color[i:i + 2]) for i in (0, 2, 4)]
    material.diffuse_color = (*rgb, 1)
    wood = name in ("bark", "oak", "heartwood", "board", "shingle")
    coordinates = nodes.new("ShaderNodeTexCoord")
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (11, 11, 1.5) if wood else (2.2, 2.2, 2.2)
    connect(coordinates.outputs["Object"], stretch.inputs[0])
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 3 if wood else 2.3
    grain.inputs["Detail"].default_value = 4
    connect(stretch.outputs[0], grain.inputs["Vector"])
    tint = nodes.new("ShaderNodeValToRGB")
    low, high = tint.color_ramp.elements
    low.position, high.position = .23, .77
    for stop, value in ((low, .54), (high, 1.45)):
        stop.color = (*[min(1, channel * value) for channel in rgb], 1)
    connect(grain.outputs["Fac"], tint.inputs["Fac"])
    connect(tint.outputs["Color"], shader.inputs["Base Color"])
    return material


class FortificationMesh:
    def __init__(self):
        self.vertices, self.faces, self.finishes = [], [], []

    def face(self, indices, finish):
        self.faces.append(indices)
        self.finishes.append(finish)

    def solid(self, rings, side, top=None):
        """Loft successive CCW horizontal rings. Ends are closed."""
        start = len(self.vertices)
        n = len(rings[0])
        for ring in rings:
            self.vertices.extend(ring)
        self.face(tuple(reversed(range(start, start + n))), side)
        for level in range(len(rings) - 1):
            a = start + level * n
            for i in range(n):
                j = (i + 1) % n
                self.face((a+i, a+j, a+n+j, a+n+i), side)
        last = start + (len(rings)-1)*n
        self.face(tuple(range(last, last+n)), top or side)

    def block(self, x, y, z, w, d, h, finish, cut=0, taper=1, top=None):
        def outline(scale, height):
            a, b = w*scale/2, d*scale/2
            c = min(cut, a*.8, b*.8)
            points = [(-a,-b),(a,-b),(a,b),(-a,b)] if not c else [
                (-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
            return [(x+u,y+v,height) for u,v in points]
        self.solid([outline(1,z),outline(taper,z+h)], finish, top)

    def post(self, a, b, radius, finish, tip=None, end=None, sides=8):
        a, b = Vector(a), Vector(b)
        direction = (b-a).normalized()
        axis = direction.cross(Vector((1,0,0)) if abs(direction.x)<.8 else Vector((0,1,0))).normalized()
        other = direction.cross(axis)
        def ring(centre, r):
            return [tuple(centre + r*(math.cos(i*math.tau/sides)*axis +
                                     math.sin(i*math.tau/sides)*other)) for i in range(sides)]
        self.solid([ring(a,radius),ring(b,tip if tip is not None else radius)],finish,end)


def export_rampart(directory):
    """The field supplies the turf at runtime. Both end slopes are independently joinable."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bank = FortificationMesh()
    # Section depths and heights in metres. The toe sits just under the field.
    profile = [(-.94, -.025), (-.80, .085), (-.61, .29), (-.40, .58),
               (-.22, .76), (0, .80), (.22, .76), (.40, .58),
               (.61, .29), (.80, .085), (.94, -.025)]
    stride = len(profile)
    for i in range(13):
        x = -1 + i / 6
        for depth, height in profile:
            # Common end sections join in either orientation.
            ripple = math.sin(x * math.pi) * math.cos(depth * 5 + x * 2)
            bank.vertices.append((x, depth + .025 * ripple, height * (1 + .045 * ripple)))
        if i:
            for j in range(stride - 1):
                a = (i - 1) * stride + j
                bank.face((a, a + stride, a + stride + 1, a + 1), "turf")
    bank.face(tuple(range(stride)), "turf")
    bank.face(tuple(reversed(range(12 * stride, 13 * stride))), "turf")

    timber = FortificationMesh()
    for z in (.18, .33, .48):
        depth = .75 - .59 * z
        timber.post((-.98, depth, z), (.98, depth, z), .06, "oak", end="heartwood")
    for x in (-.71, -.18, .51):
        timber.post((x, .70, 0), (x, .51, .62), .052, "bark", end="heartwood")

    for name, shape in (("Embankment", bank), ("Revetment", timber)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(shape.vertices, [], shape.faces)
        finishes = list(dict.fromkeys(shape.finishes))
        for finish in finishes:
            mesh.materials.append(make_material(finish))
        for polygon, finish in zip(mesh.polygons, shape.finishes):
            polygon.material_index = finishes.index(finish)
            polygon.use_smooth = name == "Embankment" and len(polygon.vertices) == 4
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        obj.shape_key_add(name="Basis")
        for sign, key_name in ((-1, "SlopeLeft"), (1, "SlopeRight")):
            key = obj.shape_key_add(name=key_name, from_mix=False)
            for point in key.data:
                x, _, height = point.co
                if x * sign > 0:
                    point.co.x -= x * max(0, height) * .88
            key.value = 1
        if name == "Revetment":
            # Unwrap the timber only. The embankment uses world-space meadow textures.
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(island_margin=.015)
            bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(directory / "fortification_g1.blend"), compress=True)
    bake_albedo(mesh, "fortification_g1", 256)
    # Give GLB-only viewers a simple turf material. Godot binds the live field here.
    sod = bpy.data.objects["Embankment"].data.materials[0]
    base = sod.node_tree.nodes.get("Principled BSDF").inputs["Base Color"]
    sod.node_tree.links.remove(base.links[0])
    base.default_value = sod.diffuse_color
    bpy.ops.export_scene.gltf(filepath=str(directory / "fortification_g1.glb"),
                              export_animations=False, export_morph=True)


def timber(m):
    rng = random.Random(25)
    for i in range(24):
        x = -2.85+i*(5.7/23)
        high = 2.05+rng.uniform(-.11,.11)
        wood = rng.choice(("oak","bark","board"))
        m.post((x,-.58,0),(x,-.58,high),.146,wood)
        m.post((x,-.58,high),(x+.025,-.58,high+.22),.146,"heartwood",.016)
    for h in (.46,1.57):
        m.post((-2.99,-.42,h),(2.99,-.42,h),.12,"oak",end="heartwood")
    for x in (-2.7,-.55,.66,2.68):
        m.post((x,.43,.08),(x,-.41,1.45),.115,"bark",end="heartwood")
    # An open timber lookout with a split-shingle hipped roof.
    cx,cy = -1.56,.23
    for x in (cx-.76,cx+.76):
        for y in (cy-.66,cy+.66):
            m.block(x,y,0,.16,.16,3.63,"bark",.018)
    for y in (cy-.66,cy+.66):
        m.post((cx-.72,y,.32),(cx+.72,y,2.4),.075,"board")
        m.post((cx+.72,y,.32),(cx-.72,y,2.4),.075,"oak")
    m.block(cx,cy,2.30,1.85,1.65,.18,"bark")
    for i in range(10):
        m.block(cx-.83+i*.184,cy,2.48,.173,1.69,.085,"board" if i%3 else "heartwood")
    for x in (cx-.79,cx+.79):
        for z in (2.73,3.08): m.block(x,cy,z,.09,1.42,.09,"oak")
    for y in (cy-.7,cy+.7):
        for z in (2.73,3.08): m.block(cx,y,z,1.67,.09,.09,"heartwood")
    for tier in range(4):
        width = 2.16-tier*.47
        m.block(cx,cy,3.59+tier*.14,width,width*.87,.16,
                "shingle",.06,(width-.53)/width)
    for x in (cx+.59,cx+1.03):
        m.post((x,1.59,0),(x,.95,2.57),.044,"oak")
    for i in range(9):
        t=(i+.5)/9
        m.post((cx+.59,1.59-.64*t,2.57*t),(cx+1.03,1.59-.64*t,2.57*t),.033,"heartwood")
    for h in (.43,1.41):
        m.block(0,-.729,h,5.96,.098,.14,'oak',.012)
        for i in range(-5,6):
            x=i*.52
            m.post((x,-.779,h+.07),(x,-.80,h+.07),.032,'iron',sides=8)
    # The diagonal braces break up the wall's long front elevation.
    for x in (-2.91,.0):
        m.post((x,-.775,.49),(x+2.84,-.775,1.46),.06,'board',sides=6)


def bake_albedo(mesh, name, resolution):
    # Bake albedo only so weather and the day/night system still light the mesh.
    atlas = bpy.data.images.new("albedo", width=resolution, height=resolution, alpha=False)
    for material in mesh.materials:
        nodes = material.node_tree.nodes
        target = nodes.new("ShaderNodeTexImage")
        target.image = atlas
        nodes.active = target
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=3)
    atlas.pack()
    baked = bpy.data.materials.new(name + "_weathered")
    baked.use_nodes = True
    shader = baked.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .92
    texture = baked.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = atlas
    baked.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    mesh.materials.clear()
    mesh.materials.append(baked)


def export_grade(name, build, resolution, directory):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shape = FortificationMesh()
    build(shape)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(shape.vertices, [], shape.faces)
    finishes = list(dict.fromkeys(shape.finishes))
    for finish in finishes:
        mesh.materials.append(make_material(finish))
    for polygon, finish in zip(mesh.polygons, shape.finishes):
        polygon.material_index = finishes.index(finish)
    mesh.update()
    model = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(model)
    model.select_set(True)
    bpy.context.view_layer.objects.active = model
    bevel = model.modifiers.new("Edge highlights", 'BEVEL')
    bevel.width = .012
    bevel.segments = 1
    # Keep the editable procedural materials and bevel in the source file.
    bpy.ops.wm.save_as_mainfile(filepath=str(directory / (name + ".blend")), compress=True)
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    bake_albedo(mesh, name, resolution)
    bpy.ops.export_scene.gltf(filepath=str(directory / (name + ".glb")), use_selection=True)


if __name__ == "__main__":
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    export_rampart(output)
    if "--rampart-only" not in sys.argv:
        export_grade("fortification_g2", timber, 1024, output)
