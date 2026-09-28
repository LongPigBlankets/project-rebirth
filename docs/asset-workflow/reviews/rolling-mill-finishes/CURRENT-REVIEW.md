# Rolling mill ladder — G1–G3 shared finishes

G1 retained. G2’s requested orange accents are complete. G3 now has approximately 27% more orange than the previous revision and has owner appearance approval. Nothing installed.

## Changes

- G1: Less orange: dark iron table frames, tank supports, cooling-bed framing and gear guard. Main housings and tank retain orange. Approved shape unchanged.
- G2: Added orange on screwdown boxes and shear head; bright working metal and darker structure retained. Shear beam now meets uprights without overlapping faces.
- G3: Approximately 27% more orange than the previous revision, added to the pinion drive casing and flange. Clean orange posts and coiler rings, silver rolls and hydraulic rods, differentiated casings and cabinets. Hollow slotted coilers, curved saddles, clear hydraulic routes and supported motors.

G1 rendered category-paint coverage falls from approximately 26.8% to 14.5%. Geometry and assembly hashes match G1 v2 in all three LODs. Only selected finish surfaces have UV/weathering edits; all retained surface hashes pass.

G2 retains the electric two-high reversing mill, motor-generator set, soaking pits, crane, shear and operator platform. Its existing curves use the shared tessellation/split-normal helper. Fuel and liquid flanges own their bodies instead of overlapping generic kit bodies. Cable insulation now has its existing nonmetal black token, separate from metal trays. Furnace brick, hot-face refractory, copper commutators and hot stock keep their roles.

## Space and connection contract

All grades occupy 6×3 tiles (12×6 m). G2 retains its existing 6 m height allowance, west stock/east product docks at 0.8 m, and south liquid inlet at 0.65 m. Its established upgrade replaces the north 1.05 m mechanical input with electricity and adds a west gas inlet at 0.45 m. G3 keeps the established electricity and stock/product/liquid ports and 6 m height allowance; its electric heating drops G2’s gas inlet. This pass does not change those contracts or implement connection migration.

## Validation and cost

| Grade | Near triangles | Medium | Far | Surfaces / production cap | Visible draw-call delta |
|---|---:|---:|---:|---:|---:|
| G1 | 17524 | 8624 | 4348 | 13 / 8 | 68 |
| G2 | 14440 | 7880 | 4532 | 17 / 10 | 88 |
| G3 | 18112 | 9128 | 5792 | 14 / 10 | 72 |

Triangle totals include fittings; surface accounting uses the legacy exclusion of the port-band slot. G1 remains inside its existing 20% triangle allowance. G2 near/medium are below nominal budgets; its inclusive far total is 4,532 versus 4,500 nominal, while its 4,200 body triangles are below that limit. G3 totals are 18,112 / 9,128 / 5,792; its far body has 5,516 triangles against 5,000 nominal, inside the existing 20% legacy allowance. No production thresholds were increased.

**Production surface acceptance remains open: G1 13/8; G2 17/10; G3 14/10.** Isolated source copies permit 18 surfaces for appearance study only. Runtime figures are visible/hidden draw-count differences in the same paused game scene, not GPU-time benchmarks. Detailed scene timing and texture-memory measurements are in the manifest.

G1 retains report-only TL2 warnings for paint coverage and missing brass accent. G2 has no reported style-material or coverage problems. G3 retains report-only TL5 warnings for missing teal LED accent and 2.2% accent coverage versus the 3% minimum.

G2 builder checks pass for all LODs: roll pass alignment, electrical inset, fuel nozzle placement, operator reach, three manipulator positions, thirteen crane slew poses and three shear positions. Twelve focused checks pass; eleven selected fluid/gas/air routes have no unexpected surface intersections. This is sampled motion and selected route review, not full continuous animation or internal-fluid certification. The static-authored roll/motor shafts still need runtime animation work before functional promotion.


G3 uses real hollow coiler shells and stock openings, bored north end covers, curved saddles and motor mounting feet. The hydraulic risers clear both pump motors. Ninety focused checks pass for the coiler openings, shaft bores and motor support contact; sixteen selected pipe-route names have no unexpected surface intersections. The builder also checks four-high roll contact, strip gap, reel/mandrel envelopes, electrical setbacks and hydraulic valve-block junctions. These are selected geometry checks; working animation, all internal machinery and complete fluid balance remain outside this review.

G1:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 167 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G2:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 194 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G3:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 162 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G3 orange follow-up: category-paint coverage increased from 9.06% to 11.49%, a 26.8% relative increase averaged over SW/NE views. Three material selections were measured and one final Godot preview run. The drive casing and flange gain orange. Geometry and retained-surface hashes match G3 v4 at every LOD; triangle and material-surface counts are unchanged.

Author inspected Blender isometric/reverse and Godot captures. Geometry/transform hashes and retained-surface guards pass. The preceding geometry/material pass used two G2 builds and two previews, and four G3 builds and three previews. G3’s first build exceeded the far-LOD gate and was retained as failed; far coiler tessellation was reduced, followed by pipe-routing and motor-support repairs. G1 was not rebuilt. Earlier history is retained. No independent reviewer, child agents or image API calls; unknown token counts remain null.

## Isometric ladder

<table><tr><td>G1 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g1-v3/rolling_mill-iso.png"></td><td>G2 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g2-v3/rolling_mill_g2-iso.png"></td><td>G3 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g3-v7/rolling_mill_g3-iso.png"></td></tr></table>
