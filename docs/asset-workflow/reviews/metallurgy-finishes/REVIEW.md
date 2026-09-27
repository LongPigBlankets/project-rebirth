# Revised chambers, burners and lances

Staged editable Blend/GLB assets, not installed. Injection lance appearance is accepted and unchanged. Revisions pending owner review:

- Burner G1: octagonal brick body, with open iron bands following the shoulders and top. Ties connect to visible lugs. Footprint and connectors unchanged.
- Burner G2–G4: existing power/heating burgundy, suitable for supplying modules across industries. Brick, iron, alloy recuperators and safety colours retain their roles.
- Process Chamber G2: a 2.10 m tall stepped brick dome, with one wall-sized brick course per step. Shaped central retaining hoops clear the crown and avoid the fixed pipework. The 5×5 footprint, connector heights, pivot and −10° to +20° tilt contract are unchanged.
- [Four heat goods, transport and recipe contract](HEAT.md) are implemented in game data/runtime. Prototype burner production recipes remain future work.

## Asset versions and cost

| Asset | Staged version | Near / medium / far triangles | Near surfaces, excluding bands |
| --- | ---: | ---: | ---: |
| process_chamber_g2 | 10 | 19698 / 9904 / 5446 | 18 |
| process_chamber_g3 | 4 | 19458 / 9004 / 4922 | 16 |
| process_chamber_g4 | 2 | 20976 / 10358 / 5704 | 25 |
| burner_g1 | 3 | 5864 / 3212 / 1884 | 7 |
| burner_g2 | 2 | 6700 / 4012 / 2180 | 7 |
| burner_g3 | 3 | 10232 / 5996 / 2956 | 12 |
| burner_g4 | 2 | 8832 / 5536 / 3092 | 8 |
| injection_lance | 1 | 9774 / 5702 / 2732 | 9 |
| electric_injection_lance | 2 | 12366 / 6770 / 3268 | 12 |

The dome adds real geometry. Its triangle counts fit the existing 20% allowance; they exceed nominal budgets. Surface caps are unchanged: Chamber G2 remains 18/16, Chamber G4 25/20, Burner G3 12/10 and Lance G2 12/10. These need consolidation or an explicit accepted allocation before production promotion. Builds requiring the existing material-study allowance run in `/tmp/rebirth-thermal-review-project`; only that isolated project's candidate surface limits are increased. Main-branch production limits remain intact.

## Validation and limits

The five-asset colour/shape preview passes 861 candidate checks, 22 contract checks, 11 legibility checks and 266 finish checks. The subsequent dome revisions receive their own fresh Godot captures and contract/legibility checks, linked by GLB hash in the manifest. Saved Blender sources reopen in a fresh process. Captures and manifest hashes match the exact current GLBs and colour families; stale captures are rejected by the packager.

The G2 builder's sampled vertex/voxel swing check passes −10° to +20°. This is a coarse articulated-geometry check, not continuous collision detection or proof of a working animation. Ports, tap/launder alignment and LOD bounds pass. The material assignment guard preserves the newly authored geometry while assigning finishes; it does not claim that geometry stayed identical to the previous model.

Review performed by the author, not an independent agent. Injection-lance connector/coverage warnings from the previous material review remain documented in [the baseline review](MATERIAL-BASELINE.md). No new texture sets, image-generation requests or child agents. Runtime scene draw counters are linked in the manifest; they are not per-asset GPU times.

Brick-scale correction: the generic curved-surface helper used 0.7 UV/m, while the walls use 0.24 UV/m. The dome now measures its reference wall and uses matching circumferential UVs for risers and planar UVs for treads. A reusable helper checks the vertical density in every LOD. The shared texture has 11 brick courses per vertical repeat; each full step is approximately 0.379 m, with a shorter closing course. UV proof files are included in the source ZIP. Only the dome UVs change.

## Owner appearance approval

Accepted 2026-09-27 at the exact artifact hashes in [approval.json](approval.json). The four production surface gates remain separate from appearance approval.
