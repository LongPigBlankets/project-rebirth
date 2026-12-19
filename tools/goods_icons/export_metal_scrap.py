"""Export the existing Metal Scrap v3 Blender scene as loose cargo.

From the project root, run
blender -b art_source/goods_icons/kit/metal_scrap/metal_scrap.blend --python tools/goods_icons/export_metal_scrap.py
"""
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

source = Path(bpy.data.filepath)
palette = json.loads(source.with_suffix(".json").read_text())["palette"]
target = source.parents[4] / "assets/goods/props/metal_scrap.glb"
pieces = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
assert len(pieces) == 16

# Retain the icon's paint masks, leaving lighting to the game. The iron pieces
# get one atlas tile each. The wires and their cut ends have solid colours.
colours = np.array([palette[str(i)][1] for i in range(len(palette))]) / 255.0
tile = 256
atlas = np.ones((2*tile, 2*tile, 4), dtype=np.float32)
atlas[tile:, :tile, :3] = colours[2]
atlas[tile:, tile:, :3] = colours[5]
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces:
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if obj.name.startswith("wire"):
        # Preserve each wire's curve at cargo scale without the icon's close-up tessellation.
        modifier = obj.modifiers.new("Cargo", "DECIMATE")
        modifier.ratio = 0.055
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    uv = obj.data.uv_layers["IconProjection"]
    if obj.name in ("bar", "spanner"):
        col = int(obj.name == "spanner")
        mask = obj.active_material.node_tree.nodes["Image Texture"].image
        w, h = mask.size
        rows = np.empty(w*h*4, dtype=np.float32)
        mask.pixels.foreach_get(rows)
        ids = np.rint(rows.reshape(h, w, 4)[:, :, 0] * 255 / 16).astype(int)
        atlas[:tile, col*tile:(col+1)*tile, :3] = colours[ids[::h//tile, ::w//tile]]
        for loop in uv.data:
            loop.uv = (loop.uv + Vector((col, 0))) * 0.5
    else:
        for loop in uv.data:
            loop.uv = (0.25 if obj.name.startswith("wire") else 0.75, 0.75)

image = bpy.data.images.new("metal_scrap_paint", 2*tile, 2*tile)
image.pixels.foreach_set(atlas.ravel())
image.pack()
material = bpy.data.materials.new("Metal Scrap")
material.use_nodes = True
tree = material.node_tree
paint = tree.nodes.new("ShaderNodeTexImage")
paint.image = image
shader = tree.nodes["Principled BSDF"]
tree.links.new(paint.outputs[0], shader.inputs["Base Color"])
shader.inputs["Metallic"].default_value = 0.32
shader.inputs["Roughness"].default_value = 0.64

bpy.ops.object.join()
obj = bpy.context.object
obj.name = "MetalScrap"
obj.data.materials.clear()
obj.data.materials.append(material)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
lo, hi = Vector(obj.bound_box[0]), Vector(obj.bound_box[6])
obj.location = (-(lo.x+hi.x)/2, -(lo.y+hi.y)/2, -lo.z)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
print("Scrap bounds", obj.dimensions, len(obj.data.polygons))
bpy.ops.export_scene.gltf(filepath=str(target), use_selection=True, export_format="GLB", export_extras=False)
