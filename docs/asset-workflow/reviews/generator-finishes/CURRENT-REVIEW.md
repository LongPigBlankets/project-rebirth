# Generator finish ladder: housing bands and G4

G1–G4 appearance approved. G4 now has the same centred 50% burgundy housing band, differentiated metal finishes, shared concrete, curved supports and corrected oil/support connections. Existing 8×6m footprint and 2.4m mechanical input retained.

## Changes

- G1: Centred burgundy band over half the curved housing; metal ends and guard spokes. Rear terminal box stays burgundy.
- G2: Centred 50% burgundy band on each dynamo; metal end lips, satin bearings and dark alloy bases.
- G3: Centred 50% burgundy housing band; satin metal ends, dark gearbox and sheet-metal cabinets. Existing shape and layout retained.
- G4: Centred burgundy band, satin casing and pipework, polished shaft, dark alloy hardware, sheet-metal cabinets and shared concrete. Curved saddles, clear shaft bores and corrected oil connections.

Each main cylindrical housing is split at 25% and 75% of its length using the reusable category_bands.centred_half helper. Only the middle curved outer faces receive burgundy; bores, end caps and end rings remain metal. An area assertion verifies exactly 50% of the curved outer surface is painted. There is no added shell or coplanar overlay. G1–G3 housing dimensions, mechanisms and ports remain unchanged. G4 retains its envelope and ports, with real shaft bores, curved saddles and corrected support/oil connections; see [G4 engineering notes](G4-ENGINEERING.md). G1 retains its rear burgundy box; G2 retains its metal bases.

## Runtime and validation

| Grade | Near triangles | Medium | Far | Surfaces | Surface gate | Draw-call delta |
|---|---:|---:|---:|---:|---|---:|
| G1 | 8064 | 4444 | 3504 | 11 | Pass / 11 | 56 |
| G2 | 11932 | 6096 | 2988 | 16 | Open / 10 | 85 |
| G3 | 8674 | 5632 | 3224 | 13 | Open / 10 | 70 |
| G4 | 19020 | 9976 | 4932 | 9 | Pass / 10 | 50 |

G1:
- MAGNETIC_GENERATOR_TEST: 33 checks, 0 failures
- GENERATOR_FINISH_TEST: 31 checks, 0 failures
- POWER_BUILDINGS_TEST: 586 checks, 0 failures
- PORT_HEIGHTS_TEST: 309 checks, 0 failures
- SHARED_CONCRETE_TEST: 25 checks, 0 failures

G2:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 139 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G3:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 120 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G4:
- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 108 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures

G2/G3 are explicitly isolated material studies, not production surface acceptance. Production caps remain unchanged. G2 far triangles remain within the legacy allowance; medium LOD including fittings is 6,096 versus the legacy 6,000 allowance and remains an explicit report-only warning. Generic coverage warnings remain reported, including low category-colour coverage for the restrained G3 ring and G2 accent coverage. The owner’s reduced-paint direction is recorded rather than silently rewriting the style thresholds.

G1 has dedicated rotor/stator and shaft-phase tests; G2–G4 generic tests cover rest geometry, import, LODs, ports and named moving groups, not complete swept-motion certification. Finish assignment hashes geometry/assembly transforms before and after. Author review inspected Blender isometric/reverse and Godot captures. No independent agent or image-generation calls were used; unavailable agent token counts remain null. Source/kit/tool/texture hashes and scoped contracts accompany each export.

G1–G4 current appearance approvals are recorded against their exact GLB hashes; nothing was installed.

## Isometric grade row

<table><tr><td>G1<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/centre-g1/electric_turbine-iso.png"></td><td>G2<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/centre-g2/generator_g2-iso.png"></td><td>G3<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/centre-g3/generator_g3-iso.png"></td><td>G4<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/finish-g4/generator_g4-iso.png"></td></tr></table>
