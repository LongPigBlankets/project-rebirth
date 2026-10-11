# Forge Room ladder — G3 / TL5 review

| G1 / TL2 / approved | G2 / TL3–4 / approved | G3 / TL5 / review |
|---|---|---|
| ![G1](http://127.0.0.1:8734/forge-g3/g3-v8/g1.png) | ![G2](http://127.0.0.1:8734/forge-g3/g3-v8/g2.png) | ![G3](http://127.0.0.1:8734/forge-g3/g3-v8/standalone.png) |

G3 contains no brick. Advanced Workshop-style vaulted skylight beside the shared wall, with a real roof opening and metal curb/ribs. Three connected pickups at furnace/press/quench, overhead header and wider stack collector. Metal wall framing and cladding, full metal exhaust stack, an electrically heated ceramic-lined chamber with lifting door, and electronically controlled hydraulic press. Same 4×4m plot, floor and mount; same 8.4m stack limit.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 18,066 | 30 |
| medium | 14,938 | 30 |
| far | 12,046 | 29 |

35,801 scoped Blender checks and 199 Godot checks pass. Approved G1/G2 output hashes verified.
Visible draw-call delta: 60; scene frame p50 3.55 ms / p95 14.47 ms. Compatibility scene measurement includes scene/vsync, not isolated GPU cost.

Static review: separate PressRam and FurnaceDoor groups are not operating animations. Gameplay services, placement and research integration remain separate. Author review, not independent review.
