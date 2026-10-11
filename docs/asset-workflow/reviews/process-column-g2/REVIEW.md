# Process Column G2 · TL4

G2 at TL4: three 8 m cylindrical modules in a 15 m frame, reaching 18.75 m with the rounded dome and vent. Same proposed 12 × 12 m floor and lower slot positions as G1. A shared concrete foundation, clean coated steel, satin braces and chemistry-green girders modernise the chassis. Owner-requested green cylinder bands now rise 1.2 m, three times their previous height.

Slot bottoms: 1 m, 6 m and 11 m. Each module is 4 m high, with 1 m of transfer pipes between modules. The receiver tank and existing ground connections remain in place. The empty version keeps the permanent bottom, galleries, frame and transfer bays.

| G1 · approved | G2 · filled | G2 · empty |
|---|---|---|
| ![G1](http://127.0.0.1:8734/process-column-g2/g2-v6/g1-comparison.png) | ![G2 filled](http://127.0.0.1:8734/process-column-g2/g2-v6/filled-iso.png) | ![G2 empty](http://127.0.0.1:8734/process-column-g2/g2-v6/empty-iso.png) |

G2 is ready for appearance review. These are generic external module enclosures; process internals, fluid connections and game integration remain pending. G1 is approved. G2 mixed-occupancy presets and G3 are not included in this pass.

| LOD | Filled triangles / surfaces | Empty triangles / surfaces |
|---|---:|---:|
| near | 112,214 / 33 | 69,610 / 20 |
| medium | 70,742 / 33 | 48,810 / 20 |
| far | 57,377 / 33 | 41,914 / 20 |

19,964 scoped Blender checks and 206 Godot checks passed.
Filled near LOD draw-call delta: 66. Scene p50 6.90 ms / p95 7.57 ms; not isolated GPU timing.

[Engineering](http://127.0.0.1:8734/process-column-g2/g2-v6/ENGINEERING.md) · [Column contract](http://127.0.0.1:8734/process-column-g2/g2-v6/scoped-contract.json) · [Section contract](http://127.0.0.1:8734/process-column-g2/g2-v6/section-contract.json) · [Blender + GLBs + source](http://127.0.0.1:8734/process-column-g2/g2-v6/source-and-glb.zip)

The assembled view uses three independently loaded sections mounted through the runtime API. Both exports include three LODs.
