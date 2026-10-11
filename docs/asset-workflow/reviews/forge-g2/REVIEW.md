# Forge Room G2 — TL3–4

[Open visual review](http://127.0.0.1:8734/forge-g2/).

| G1 · TL2 · approved | G2 · TL3–4 · review | G3 · TL5 |
|---|---|---|
| ![G1](http://127.0.0.1:8734/forge-g2/g2-v9/g1.png) | ![G2](http://127.0.0.1:8734/forge-g2/g2-v9/standalone.png) | Planned; not built |

Enclosed twin-burner gas furnace with refractory lining, open loading mouth and connected hollow flue. Hydraulic forging press, independent power pack and framed sheet wall infill. Same 4×4m plot, floor, Mount and chimney height; modern metal upper flue replaces the upper brick stack. Protected lower inlet, side plinth and foundation guards pass at all LODs; changed rear plinths reuse Shared_Brick.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 8,398 | 20 |
| medium | 7,462 | 20 |
| far | 5,970 | 20 |

13,696 scoped Blender checks; 104 Godot checks. No failures.
Measured near-view draw-call delta: 40; scene frame p50 4.51ms / p95 15.14ms. Includes scene/vsync; not isolated GPU cost.

Static appearance review; gameplay services, research/placement and working animation are not implemented. Parent author reviewed the asset, not an independent agent.
