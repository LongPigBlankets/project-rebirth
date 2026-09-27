# Rolling mill G1 — shared finishes

Appearance candidate; not installed. G2/G3 remain unchanged historical baselines.

## Changes

- Shared WorkingSteel on contact rolls, conveyor rollers, exposed shafts and screwdown shafts; dark ForgedIron on cast machinery and wet-service hardware.
- Shared FineConcrete on machine beds, support feet and wet collection structures. Furnace brick and early manufacturing paint retain their separate roles.
- Roll profiles use the shared chord-error tessellation and split-normal helper. Cardinal extrema preserve pass-line contacts.
- Repaired the tank brace crossing the downpipe; the brace now runs in the rear leg plane. The authored coupling and liquid flange own their fitting bodies, removing duplicate kit geometry.

## Contract and engineering review

The 6×3-tile footprint is 12×6 m. Maximum permitted height remains 5 m. North mechanical input stays at 1.05 m, west hot-stock/east product docks at 0.8 m and south liquid inlet at 0.65 m. Five articulated groups and their pivots remain. No catalogue or live asset replacement.

The existing builder checks all three LODs: roll gaps/pass heights, reduction ratio and direction, flywheel/gear swept envelopes, six tilting-table positions and reachable handles. The closest conservative drive gaps are 60 mm (flywheel) and 43 mm (gear); ground clearance is 130 mm. Twelve focused roll-profile checks pass, plus a selected seven-route pipe surface-contact audit with no unexpected intersections.

The material pass hashes geometry and transforms before/after; retained faces keep their original material, UV and weathering hashes. These checks cover the finish assignment, while the separate curve/support/fitting edits are declared above.

This is not complete working-animation certification. Roll and table-roller rotation are still part of the old static authoring arrangement; six sampled table poses are not a continuous all-component sweep. The low-head tank/spray layout is a visual cooling/rinsing service, not evidence of high-pressure descaling. Historical multi-liquid compatibility and reheating fuel/heat gameplay remain separate contract work.

## Runtime and acceptance

| LOD | Triangles including fittings | Fitting triangles | Surfaces | Production surface cap |
|---|---:|---:|---:|---:|
| near | 17524 | 596 | 13 | 8 |
| medium | 8624 | 484 | 13 | 8 |
| far | 4348 | 308 | 13 | 8 |

Measured visible draw-call delta: **68**. Scene p50/p95: 8.405/8.601 ms on Apple M5 Pro, gl_compatibility; vsync-inclusive scene intervals, not per-asset GPU time.

**Production material acceptance remains open: 13/8 surfaces.** The copied appearance-study spec permits 18 for inspection; the production spec remains unchanged. Triangle totals exceed nominal 16,000/8,000/4,000 but fit the existing 20% legacy allowance. No triangle threshold was increased. Surface accounting excludes the semantic port-band slot under the existing family policy.

Report-only style warnings remain: TL2 paint coverage exceeds its generic 10% maximum and the original brass accent is absent. No style waiver or threshold change was made.

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 167 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

The first Godot preview failed because the new editable-source folder lacked .gdignore and Godot tried importing .blend texture paths. Added the same source exclusion as other families; the GLB import, captures and tests pass. Two builds and three previews are retained. The final build fixes the brace/fitting defects found in the first.

Author inspected Blender isometric/reverse/top and Godot views. No independent review, child agents or image-generation requests. Unknown token counts remain null. Source, kit, texture and tool hashes, scoped JSON and the linked usage ledger accompany the artifact.

## Isometric ladder

<table><tr><td>G1 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g1-v2/rolling_mill-iso.png"></td><td>G2 unchanged<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/baseline-g2/rolling_mill_g2-iso.png"></td><td>G3 unchanged<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/baseline-g3/rolling_mill_g3-iso.png"></td></tr></table>
