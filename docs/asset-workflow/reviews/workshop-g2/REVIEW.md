# Workshop G2 — roof and room bays

[Open G1–G2 comparison and bay views](http://127.0.0.1:8734/workshop-g2/).

Same 8×8 m rectangular footprint, under 4 m height and four worker slots. Split pitched roof, raised glazed/louvred monitor, seams, gutters and supported downpipes. Four framed side bays have independently removable panels and exported room sockets.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
| near | 22,750 | 12 |
| medium | 5,906 | 12 |
| far | 2,280 | 10 |

WORKSHOP_ASSET_TEST: 196 checks, 0 failures
WORKSHOP_SLOTS_TEST: 66 checks, 0 failures
6,467 scoped Blender geometry checks passed.
Visible draw delta: 24; scene frame p50/p95 8.78/14.899 ms including scene/vsync, not isolated GPU cost.

G1 GLB hash is identical to the approved version. Material-only guards preserve geometry and retained-face UV/weathering.

[Engineering rationale and attachment scope](ENGINEERING.md).

- Original production cap 5 surfaces remains exceeded; review ceiling 14 only.
- Draft sockets and removable covers are implemented visual contracts. Attachment placement, saving, recipes and research remain separate.
- All-LOD sampled passage and roof/flue checks; not all-pairs collision certification.
- Static kiln ember grate is decorative.
- G3 and real tools/forge rooms are not built by this pass.
