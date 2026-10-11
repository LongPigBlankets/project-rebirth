# Chemical Room G1 · TL2–3

G1 is staged for appearance review. G2 is planned at TL4–5; it has not been built.

| G1 exterior | G1 roof cutaway | G1 mounted on Modern Workshop |
|---|---|---|
| ![Exterior](http://127.0.0.1:8734/chemical-g1/g1-v11/standalone.png) | ![Cutaway](http://127.0.0.1:8734/chemical-g1/g1-v11/cutaway.png) | ![Mounted](http://127.0.0.1:8734/chemical-g1/g1-v11/mounted-g3.png) |

4×4m plot, .30m floor, same workshop doorway. Slate bench and balance, counterweighted fume sash, cold-chemistry titration apparatus, full-height side tank, gravity-fed sink and waste receiver. Existing shared timber/dark iron/concrete; chemistry forest-green accents.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 14,718 | 25 |
| medium | 11,018 | 25 |
| far | 9,294 | 25 |

5,986 scoped Blender checks and 108 Godot checks pass.
Visible draw-call delta 50; scene frame p50 6.90ms / p95 7.63ms (Compatibility scene including vsync; not isolated GPU cost).

One thin translucent sash pane; bottles and exterior glazing remain opaque. No new real-time lights.
Static articulated geometry, not working animation or gameplay integration. Author review, no child agents. Token telemetry unavailable.
