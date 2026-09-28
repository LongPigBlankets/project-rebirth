# Generator G1 finish review

G1 revised; G2–G4 baseline engineering review only. Owner appearance acceptance pending; no installation.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 7952 | 11 |
| medium | 4372 | 11 |
| far | 3464 | 11 |

Measured visible draw-call delta: **56**. Review caps: 8,500 near triangles, 11 near surfaces and draw delta ≤60. Old near mesh: 7,840 triangles / 11 surfaces. Support geometry adds 112 near triangles without adding a material surface.

## Validation

- MAGNETIC_GENERATOR_TEST: 33 checks, 0 failures
- GENERATOR_FINISH_TEST: 31 checks, 0 failures
- POWER_BUILDINGS_TEST: 586 checks, 0 failures
- PORT_HEIGHTS_TEST: 309 checks, 0 failures
- SHARED_CONCRETE_TEST: 25 checks, 0 failures
- Blender verifies actual rotor/stator clearances, 24 alternating magnets and the fixed-frame structure before export.
- Scoped finish assignment hashes geometry before/after; concrete, iron and working metal get shared maps. Early paint, copper, dielectrics and magnets retain their roles.
- G1 game test covers direct shaft phase, fixed stator, ports and power-chain save/load; it is not a validated physical generator rating or exhaustive collision certification.
- Author visual review includes isometric/reverse Blender views, an exploded inspection copy and a Godot strategy capture.
- Measured single-asset scene cost; frame intervals include presentation overhead, not per-asset GPU time.
- Source/kit/texture/tool hashes and usage ledger included. Token counts are unavailable; no independent reviewer or image API request.

See [engineering findings](ENGINEERING.md) for the grade-by-grade assessment.

<table><tr><td>G1 · Revised magnetic generator<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/g1/electric_turbine-iso.png"></td><td>G2 · Existing twin dynamo<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/baseline/generator_g2/generator_g2-iso.png"></td><td>G3 · Existing AC alternator<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/baseline/generator_g3/generator_g3-iso.png"></td><td>G4 · Existing turbogenerator<br><img width="360" src="http://127.0.0.1:8734/generator-finishes/baseline/generator_g4/generator_g4-iso.png"></td></tr></table>
