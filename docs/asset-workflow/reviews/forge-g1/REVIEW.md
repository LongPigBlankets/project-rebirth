# Forge G1 — TL2

[Interactive review](http://127.0.0.1:8734/forge-g1/).

| Forge G1 · TL2 | Forge G2 · TL3–4 | Forge G3 · TL5 |
|---|---|---|
| ![G1](http://127.0.0.1:8734/forge-g1/g1-v4/standalone.png) | Planned; not built | Planned; not built |

Independent 4×4m room, 0.30m floor, unchanged mount on Workshop G2–G4. Hand-cranked blower, open hood/flue, anvil, vice, quench trough and fuel bunker. Uses the existing Shared_Brick textures and established UV density; 420 non-brick objects unchanged by the correction.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 3,386 | 16 |
| medium | 2,232 | 16 |
| far | 2,172 | 16 |

1,028 scoped Blender checks; 96 Godot checks. 11 Python + 36 shared Godot regressions pass.
Near-view draw-call delta: 32; scene frame p50 4.34ms / p95 14.69ms. Scene/vsync measurement, not isolated GPU cost.

The model is static and staged. Production optimization, placement/research behavior and working animation remain separate. Token counts are unavailable and recorded as null.
