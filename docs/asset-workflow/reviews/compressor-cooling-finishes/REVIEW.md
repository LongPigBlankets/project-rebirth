# Compressor and condenser material review

Six candidates staged for appearance review. Existing game assets are preserved. Compressors G2/G3 remain outside its production surface budget; the preview explicitly uses a study allowance.

| Asset | Near / medium / far triangles | Surfaces (same order) | Visible draw-call delta |
|---|---:|---:|---:|
| compressor_g1 | 9920 / 5816 / 1752 | 7 / 6 / 6 | 40 |
| compressor_g2 | 13168 / 6904 / 3192 | 11 / 11 / 10 | 60 |
| compressor_g3 | 13150 / 6824 / 3024 | 14 / 14 / 12 | 75 |
| compressor_g4 | 16992 / 7490 / 3144 | 10 / 10 / 10 | 55 |
| condenser | 16344 / 8708 / 3488 | 3 / 3 / 3 | 15 |
| coolant_valve | 7536 / 3360 / 1632 | 3 / 3 / 3 | 15 |

Compressor surface counts exclude the shared port band under the existing contract; draw-call deltas include the real render passes. Measured on Apple M5 Pro, Godot Compatibility renderer, 1600×900, 60 samples. Scene p95 frame intervals were 6.9–9.0 ms with vsync; these are whole-scene intervals, not per-asset GPU timings or a many-building stress test.

## Validation

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 612 checks, 0 failures
- LEGIBILITY_TEST: 9 checks, 0 failures
- CONDENSER_MODULES_TEST: 132 checks, 0 failures
- POWER_FINISH_TEST: 280 checks, 0 failures
- COOLING_FINISH_TEST: 64 checks, 0 failures
- Offline launcher/provenance tests: 10 passed.
- Blender finish guards passed for changed-face UVs/weathering, semantic colours, shared meshes and idempotence.
- Blender source reopen, colour coverage, analytical compressor checks, and front/reverse visual review completed. Geometry does not establish working compressor animation.
- Godot captures are hash-matched to every downloadable GLB. Source manifests include builders, shared helpers, textures, external kit and Blender version/hash. Legacy cooling builder dependency tracking was added in this pass.

## Explicit limits and changes

- G2/G3 retain a production limit of 10 surfaces; their isolated build/review contracts allow 14. Measured counts are in the table above. A production decision or material consolidation remains required.
- Condenser triangles increase from 14,724 / 6,778 / 2,752 to 16,344 / 8,708 / 3,488. Scoped condenser caps are now 20,000 / 10,000 / 5,000 for non-intersecting coolant sampling and smoother tubing. The user authorised triangle growth for shape/detail; the coolant tank retains its old caps.
- Legibility is still report-only: G1–G3 have low ground-luminance separation; several grades are close in mean colour. Inspect the linked strategy views; passing functional checks is not visual acceptance.
- Condenser/tank remain ungraded prototype utilities. Thermal bonding, condensate drainage and coolant circulation are unresolved, as detailed in [ENGINEERING.md](ENGINEERING.md).
- No independent reviewer or child agent ran. Agent token counts are unavailable, not zero. Tool usage and failed repair attempts remain in the artifact ledgers. No image API requests or new texture sets.

## Review rows

<table><tr><td>compressor_g1<br><img width="300" src="http://127.0.0.1:8734/compressor-cooling-finishes/compressor_g1/compressor_g1-iso.png"></td><td>compressor_g2<br><img width="300" src="http://127.0.0.1:8734/compressor-cooling-finishes/compressor_g2/compressor_g2-iso.png"></td><td>compressor_g3<br><img width="300" src="http://127.0.0.1:8734/compressor-cooling-finishes/compressor_g3/compressor_g3-iso.png"></td><td>compressor_g4<br><img width="300" src="http://127.0.0.1:8734/compressor-cooling-finishes/compressor_g4/compressor_g4-iso.png"></td></tr></table>

<table><tr><td>condenser<br><img width="400" src="http://127.0.0.1:8734/compressor-cooling-finishes/condenser/condenser-iso.png"></td><td>coolant_valve<br><img width="400" src="http://127.0.0.1:8734/compressor-cooling-finishes/coolant_valve/coolant_valve-iso.png"></td></tr></table>
