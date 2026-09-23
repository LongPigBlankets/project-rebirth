# Asset review: Process Heat Recovery G1 / concept v2

- Reviewer: Claude (coordinator), who wrote the prompt — not independent.
- Reviewed: `.asset-image/concepts/process_heat_recovery/v2.png`, an edit of v1 (record `v2.png.json`).

## Fixed from v1

Square pad in both views (1); ducts shortened, mouths at the pad edge (2, mostly); the east end bend that dove into
the ground is gone and both header ends are flanged (4); three branches into collars in the south-west view (5,
partly); the dome's ventilator removed (7); the stack stands on the pad with a short flue to the dome (8).

## New finding: the source brief's north side cannot be built

v2's north-east view has the stack standing in the line of the header, and neither view joins the header cleanly to
the drum. That is not the image model's fault. Checked in plan against the source brief:

| | Brief | Consequence |
|---|---|---|
| Header outside diameter | 1.70 m (1.20 m bore + lagging + cladding) | needs 1.70 m of depth |
| Space between drum and north edge | 3.0 m - 1.7 m drum radius = **1.30 m** | 0.40 m short |
| Header axis 0.7 m inside the north edge | north face at 3.15 m | **overhangs the footprint by 0.15 m** |
| | south face at 1.45 m from centre | **cuts 0.25 m into the drum** |
| Stack "on the north-east of the crown" | | stands in the header's line |

The defect entered with the review's bore fix (0.6 m to 1.20 m, correct for flow), which nobody re-checked in plan.

**Correction, verified numerically:** drum 3.0 m across (from 3.4 m), centred 0.4 m south of the pad centre; header
axis 0.95 m inside the north edge, spanning 2.90 to 1.20 m north of centre, leaving 0.10 m to the drum; the stack
moves to the **south-east corner of the pad**, the one corner no duct, header or board uses, clear of the drum by
0.43 m and of both ducts; ducts become 1.55 m (west, east) and 1.10 m (south). The header, its bore and its six
branch pads are unchanged.

## Still open from v1

- Header and branches still read as rust-streaked copper rather than flat painted cladding (6).
- The dome cap reads dark grey, the band is absent (9).
- North-east view shows four downpipes, south-west view three (5).
- Pad is still roughly 1.5 x oversize against the worker.

## Decision

Revise once more (v3, the last budgeted request) with the corrected plan, then fold the result into the source brief.
