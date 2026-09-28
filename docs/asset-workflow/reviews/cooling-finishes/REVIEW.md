# Cooling station G1 — material review

[Open before/after and animation](http://127.0.0.1:8734/cooling-finishes/).

Shared dark iron structure, worked steel contact surfaces and concrete foundations. Retained metallurgy-blue tank/guards, water/spray and hot-metal effects. Same 6×6m footprint, 0.8m connections, seven moving groups and production logic.

<table><tr><td>Before<br><img width="480" src="http://127.0.0.1:8734/cooling-finishes/g1-v1/before.png"></td><td>Revised G1<br><img width="480" src="http://127.0.0.1:8734/cooling-finishes/g1-v1/iso.png"></td></tr></table>

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 11,696 | 13 |
| medium | 4,740 | 12 |
| far | 2,820 | 12 |

**Review only:** 13/12/12 surfaces against the unchanged production cap of 11.

## Verification

- COOLING_ASSET_TEST: 284 checks, 0 failures
- COOLING_PRODUCTION_TEST: 31 checks, 0 failures
- COOLING_MATERIAL_TEST: 30 checks, 0 failures
- Per-LOD guards: material assignment preserves geometry, assemblies and untouched-face UVs/weathering.
- Actual pump, spray and billet poses captured over 240 frames at 24 fps. Same camera and lighting for before/after.
- Visible draw delta in the paused game scene: 53; isolated review maximum: 25.
- Scene frame p50/p95: 8.258/8.675ms, including scene/vsync; not per-asset GPU time.
- Brief, builder, texture, kit and tool/output hashes recorded. Token usage unavailable; no child agents or image API requests.

## Limits

- Appearance study permits 13 surfaces; production cap remains 11. Optimization or explicit budget decision required before promotion.
- Author review only; no all-pairs or continuous collision certification.
- The ten-second clip samples existing poses; gameplay recipe duration and water accounting remain unchanged.

[Component rationale](ENGINEERING.md). Staged, not installed.
