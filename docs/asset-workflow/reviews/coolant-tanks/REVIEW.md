# Coolant Tank G1–G4

G4 revised to a compact 2×2 tower bank at the former G2 tank position, about 35% taller, with the Dewar forward on the 8×8 m site. G1–G3 remain 6×6 m. Preserve the northwest placement anchor and north dock tile/height; require clear east/south expansion. New geometry remains staged for appearance review.

<table><tr><td>G1 · Wooden tower<br><img width="400" src="http://127.0.0.1:8734/coolant-tanks/coolant_tank_g1/coolant_tank_g1-iso.png"></td><td>G2 · Metal tank<br><img width="400" src="http://127.0.0.1:8734/coolant-tanks/coolant_valve/coolant_valve-iso.png"></td><td>G3 · Nitrogen Dewar<br><img width="400" src="http://127.0.0.1:8734/coolant-tanks/coolant_tank_g3/coolant_tank_g3-iso.png"></td><td>G4 · Four-container helium bank<br><img width="400" src="http://127.0.0.1:8734/coolant-tanks/coolant_tank_g4/coolant_tank_g4-iso.png"></td></tr></table>

| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |
|---|---|---|---|
| G1 · Wooden tower | 5852 / 3640 / 2948 | 4 / 4 / 4 | 20 |
| G2 · Metal tank | 7536 / 3360 / 1632 | 3 / 3 / 3 | 15 |
| G3 · Nitrogen Dewar | 8852 / 4448 / 3292 | 10 / 10 / 10 | 50 |
| G4 · Four-container helium bank | 21832 / 11724 / 9352 | 11 / 11 / 11 | 55 |

## Upgrade anchoring

The G4 contract declares the 4×4 tile exception. `python3 tools/test_coolant_upgrade_contract.py` verifies both physical socket positions remain unchanged through all four rotations with the northwest placement tile retained. Extra east/south tiles must be clear; future gameplay integration must enforce that requirement.

## Validation

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 306 checks, 0 failures
- LEGIBILITY_TEST: 7 checks, 0 failures
- SHARED_CONCRETE_TEST: 25 checks, 0 failures
- LADDER_TEST: 24 checks, 0 failures
- CONDENSER_MODULES_TEST: 126 checks, 0 failures
- Strict triangle/surface limits, material eligibility and paint coverage apply. Runtime draw-delta cap is 70 per new asset; legacy G2 is measured, not rebuilt.
- Selected new pipe routes pass surface-intersection checks against authored meshes at every LOD. Named intended joints are documented; positive elbow inside radii are asserted. This is not complete volume-containment, load or thermal simulation.
- G1 is an explicit documented primitive wooden first-rung exception to the usual TL2 module rule. The validator still rejects undocumented TL1 modules.
- Source, brief, kit, textures, Blender/tool versions and artifact hashes are recorded. Token usage is unavailable, not zero; no child agents or image-generation calls were used.
- Runtime captures are isolated real-scene measurements, not a many-building benchmark. Frame intervals include presentation overhead and are not asset GPU time.

## Remaining visual diagnostics

- LADDER coolant_tank coolant_tank_g1 -> coolant_valve: silhouettes differ by 35 %
- LADDER coolant_tank coolant_valve -> coolant_tank_g3: silhouettes differ by 52 %
- WARNING: LADDER unmeasured design cues: coolant_tank_g4; overall height is not hero size
- LADDER coolant_tank coolant_tank_g3 -> coolant_tank_g4: silhouettes differ by 37 %
- WARNING: LEGIBILITY coolant_tank_g1 stands 0.01 away from the ground luminance (minimum 0.10)
- WARNING: LEGIBILITY coolant_tank_g4 and coolant_tank_g3 differ by dE 7.9 in mean colour (target 12)
- WARNING: LEGIBILITY industry paints manufacturing and chemistry are closer than the token thresholds
- WARNING: LEGIBILITY industry paints chemistry and power are closer than the token thresholds

Silhouette/legibility diagnostics remain review evidence. G2 predates named hero bounds; no complete measured hero-growth claim is made. Static exterior geometry has no working fluid animation.

See [engineering notes](ENGINEERING.md) for component references and gameplay boundaries.

## G4 appearance approval

Owner approved the compact taller four-tower G4 and forward Dewar, at the exact hash in [approval.json](approval.json). This is appearance approval; no live promotion occurred.
