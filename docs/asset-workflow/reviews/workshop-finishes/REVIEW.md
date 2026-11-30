# Workshop G1 material and coherence review

[Open before/after and detail views](http://127.0.0.1:8734/workshop-finishes/).

Shared dark iron, reclaimed iron roofing and natural abrasive stone. Retained timber and brick. Rounded wheel, bearing supports, grinder feet/tie and grounded tool-rack posts. Same 8×8 m footprint and four worker slots.

| Before | Revised G1 |
|---|---|
| ![Before](g1-v2/before.png) | ![Revised](g1-v2/iso.png) |

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 10,896 | 5 |
| medium | 1,424 | 5 |
| far | 648 | 3 |

Original triangles: 10,560 / 1,332 / 648. Revised counts remain below original 30k / 7k / 3.5k limits.
Godot: WORKSHOP_ASSET_TEST: 169 checks, 0 failures. Reopened Blender source: 770 checks.
Isolated review draw delta: 10; frame p50/p95 4.17/14.985 ms, including scene/vsync.

[Engineering and attachment audit](ENGINEERING.md).

- G1 surface count 5/5/3 against production cap 4; review allowance is explicit, no automatic promotion.
- Static machinery only. No new workshop-room attachment runtime or research mechanics.
- Scoped support/roof checks, not exhaustive collision certification.
- Godot 4.6.2 emits material cleanup diagnostics at model.free(); assertions and capture pass, including a repeat with the real renderer.
- G3/room briefs require external footprint, mounting adapter and upgrade-headroom contracts before construction.
