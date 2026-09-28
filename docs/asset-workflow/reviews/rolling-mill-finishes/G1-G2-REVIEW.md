# Rolling mill ladder — G1 colour revision and G2 finishes

G1 shape is approved; its requested colour reduction is complete. G2 is ready for appearance review. Nothing installed; G3 remains unchanged.

## Changes

- G1: Less orange: dark iron table frames, tank supports, cooling-bed framing and gear guard. Main housings and tank retain orange. Approved shape unchanged.
- G2: Clean orange housing trim, bright contact rolls/shafts, satin motors and plumbing, darker alloy structure, sheet-metal cabinets and shared concrete.

G1 rendered category-paint coverage falls from approximately 26.8% to 14.5%. Geometry and assembly hashes match G1 v2 in all three LODs. Only selected finish surfaces have UV/weathering edits; all retained surface hashes pass.

G2 retains the electric two-high reversing mill, motor-generator set, soaking pits, crane, shear and operator platform. Its existing curves use the shared tessellation/split-normal helper. Fuel and liquid flanges own their bodies instead of overlapping generic kit bodies. Cable insulation now has its existing nonmetal black token, separate from metal trays. Furnace brick, hot-face refractory, copper commutators and hot stock keep their roles.

## Space and connection contract

Both grades occupy 6×3 tiles (12×6 m). G2 retains its existing 6 m height allowance, west stock/east product docks at 0.8 m, and south liquid inlet at 0.65 m. Its established upgrade replaces the north 1.05 m mechanical input with electricity and adds a west gas inlet at 0.45 m. This finish pass does not alter those contracts or implement connection migration.

## Validation and cost

| Grade | Near triangles | Medium | Far | Surfaces / production cap | Visible draw-call delta |
|---|---:|---:|---:|---:|---:|
| G1 | 17524 | 8624 | 4348 | 13 / 8 | 68 |
| G2 | 14440 | 7880 | 4532 | 17 / 10 | 88 |

Triangle totals include fittings; surface accounting uses the legacy exclusion of the port-band slot. G1 remains inside its existing 20% triangle allowance. G2 near/medium are below nominal budgets; its inclusive far total is 4,532 versus 4,500 nominal, while its 4,200 body triangles are below that limit. No production thresholds were increased.

**Production surface acceptance remains open: G1 13/8; G2 17/10.** Isolated source copies permit 18 surfaces for appearance study only. Runtime figures are visible/hidden draw-count differences in the same paused game scene, not GPU-time benchmarks. Detailed scene timing and texture-memory measurements are in the manifest.

G1 retains report-only TL2 warnings for paint coverage and missing brass accent. G2 has no reported style-material or coverage problems.

G2 builder checks pass for all LODs: roll pass alignment, electrical inset, fuel nozzle placement, operator reach, three manipulator positions, thirteen crane slew poses and three shear positions. Twelve focused checks pass; eleven selected fluid/gas/air routes have no unexpected surface intersections. This is sampled motion and selected route review, not full continuous animation or internal-fluid certification. The static-authored roll/motor shafts still need runtime animation work before functional promotion.

G1:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 167 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G2:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 194 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

Author inspected Blender isometric/reverse and Godot captures. Geometry/transform hashes and retained-surface guards pass. One G1 colour build and one G2 finish build in this pass, with one isolated Godot preview each; earlier build/repair history is retained. No independent reviewer, child agents or image API calls; unknown token counts remain null.

## Isometric ladder

<table><tr><td>G1 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g1-v3/rolling_mill-iso.png"></td><td>G2 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g2-v1/rolling_mill_g2-iso.png"></td><td>G3 unchanged<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/baseline-g3/rolling_mill_g3-iso.png"></td></tr></table>
