"""Export the level-walkway study via tools/asset-build fortification_g2_long."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fortification_builder import bake_albedo


def export(project, output):
    name = "fortification_g2_long"
    source = project / "art_source" / "fortification" / (name + ".blend")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Only the named timber assemblies belong in the game. Exclude the studio.
    with bpy.data.libraries.load(str(source)) as (_, target):
        target.objects = ["Stockade face", "Rear wall walk and steps", "Roofed lookout"]
    for obj in target.objects:
        bpy.context.collection.objects.link(obj)
        obj.modifiers.clear()
        obj.select_set(True)
    bpy.context.view_layer.objects.active = target.objects[0]
    bpy.ops.object.join()
    model = bpy.context.object
    model.name = name
    mesh = model.data
    # Face the stairs towards Godot +Z. Keep the logs flush between adjacent sections.
    # Shorten just the end of the roof overhang to fit the last tower post.
    for v in mesh.vertices:
        x, y, z = v.co
        z = max(0.0, z)  # Trim the feet of the slanted stair supports at ground level.
        if z >= 4.05 and x > 7.6:
            x = 7.6 + (x - 7.6) * .60
        v.co = (-x * .996, (1.11 - y) * .985, z)
        assert abs(v.co.x) <= 8 and abs(v.co.y) <= 2 and -.01 <= z <= 5.03, v.co
    mesh.update()
    bpy.context.view_layer.update()
    # Walk from the top stair into the lookout, checking every board and headroom between the two end rails.
    for i in range(83):
        x = (7.87 - 15.74 * i / 82) * .996
        for y in (1.09, .75):
            hit, at, _, _ = model.ray_cast(Vector((x, y, 2.22 if i in (0, 82) else 3.8)), Vector((0, 0, -1)))
            assert hit and abs(at.z - 1.975) < .005, (i, at)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=.003)
    bpy.ops.object.mode_set(mode='OBJECT')
    bake_albedo(mesh, name, 1024)
    bpy.ops.export_scene.gltf(filepath=str(output / (name + ".glb")), use_selection=True,
                              export_animations=False)


if __name__ == "__main__":
    export(Path(sys.argv[sys.argv.index("--project") + 1]),
           Path(sys.argv[sys.argv.index("--output") + 1]))
