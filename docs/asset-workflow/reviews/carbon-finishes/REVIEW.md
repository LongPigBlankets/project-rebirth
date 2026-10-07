# Carbon Source G1 — taller vat, lumpy coal and dust

The cylindrical vat extends upward by **0.85 m**, with its rim at **4.20 m**. The loader rises to discharge above it; its trestle is extended to keep physical contact. The complete source fits **4.8 m** headroom. The 6×6 m footprint, north input, south 1.2 m output, brick supports and lower grinder remain fixed.

Coal has larger irregular chunks and a shallow drawdown depression. Twenty cosmetic coal instances move downward from the loading hood or inward/down into the pile. Thirty-six grey dust puffs expand upward and outward. Existing worker states drive the effect: loading, grinding or both. Paused progress freezes the pose; inactive/unoccupied machinery emits nothing. The two MultiMeshes cull beyond 55 m, cast no shadows and add no simulation, inventory or production work.

[Open the comparison and animation](http://127.0.0.1:8734/carbon-finishes/?v=2).

## Verification

430 Godot checks pass, including downward coal trajectories, upward/outward dust, pause and idle behavior, independent instances, existing drives, bounds and outlet opening. 168 Blender checks pass for unchanged lower assemblies, raised rim/throat datum, all-LOD envelope, static coal clearance and loader/trestle contact. Shared-finish UV/weathering guards still apply only to changed material faces. These are selected checks, not a complete dust-physics or all-pairs collision certification.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 13928 | 10 |
| medium | 4856 | 10 |
| far | 2732 | 10 |

Static geometry stays below its 16,000 / 8,000 / 4,000 triangle budgets. Material consolidation remains open: 10 surfaces versus the unchanged production limit of 8. The motion adds 2 visible draw calls in the isolated capture; full game draw and frame measurements are separate in the manifest.

The package includes editable Blender files, GLBs and the two Godot animation scripts. The GLB alone has no dust animation. The clip is an actual Godot factory-model render with game lighting and explicitly sampled production progress. The effect is cosmetic and does not feed pollution accounting. Previous revisions and failed attempts remain preserved.
