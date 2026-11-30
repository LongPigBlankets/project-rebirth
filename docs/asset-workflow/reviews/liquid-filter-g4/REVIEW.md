# Filtration G4 · TL5 · Membrane skid

| G3 · approved | G4 · review candidate |
|---|---|
| ![G3](http://127.0.0.1:8734/filtration-g4/g4-v5/g3-comparison.png) | ![G4](http://127.0.0.1:8734/filtration-g4/g4-v5/iso.png) |

Eighteen white composite membrane vessels in a stainless rack, a chemistry-green header, high-pressure feed pump, separate concentrate energy recovery and an isolated cleaning skid.

6×6m footprint, 8m envelope. Feed and permeate keep their physical positions. G4 adds a liquid concentrate outlet and retires the south cake chute; future game upgrades need explicit connection migration and a warning for attached chutes. This is a static review candidate.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
| near | 116,156 | 67 |
| medium | 68,204 | 67 |
| far | 55,548 | 66 |

52,116 scoped Blender checks and 96 Godot checks passed. Includes 18 clear element-withdrawal paths with service gates open, selected pipe/structure crossings, guard-post support, three LOD envelopes, UV/weathering presence and endpoints in four rotations.
Visible draw-call delta: 134; scene frame p50 6.90ms / p95 7.39ms. Scene/vsync included; not isolated GPU cost.

Author review; no independent reviewer. Hydraulic performance, working animation, worker navigation and game integration remain pending. Gate leaves must open for maintenance; closed gates are the production rest pose shown here. No exhaustive collision or safety certification is claimed.

[Engineering notes](ENGINEERING.md) · [Scoped JSON](scoped-contract.json) · [Blender + GLB + reproducible sources](source-and-glb.zip)
