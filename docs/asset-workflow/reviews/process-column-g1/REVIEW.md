# Process Column G1 · TL2–3

G1 at TL2–3: the approved two-module and empty column, plus new lower-only and upper-only variants. The unused slot contains a narrow central trunk and three smaller bypass lines in place of the full cylinder. 8 m shell diameter; 13.75 m filled height including the rounded 3.5 m dome and short vent, 10 m for the open empty frame. Shared brick foundation, riveted iron frame, grey cylinders and chemistry-green bands. A supported pipe from the upper dome descends to a receiver beside the east outlet bank.

1 m permanent base + 4 m lower slot + 1 m intermediary pipe bay + 4 m upper slot + 3.75 m removable dome/vent allowance. Proposed 12 × 12 m floor includes the galleries and stairs.

| Two modules · approved | Lower slot only | Upper slot only | Empty · approved |
|---|---|---|---|
| ![Filled](http://127.0.0.1:8734/process-column-g1/g1-v12/filled-iso.png) | ![Lower only](http://127.0.0.1:8734/process-column-g1/g1-v12/bottom_only-iso.png) | ![Upper only](http://127.0.0.1:8734/process-column-g1/g1-v12/top_only-iso.png) | ![Empty](http://127.0.0.1:8734/process-column-g1/g1-v12/empty-iso.png) |

One-slot variants are for appearance review; the prior two-slot G1 and empty chassis are approved. G2 (18.75 m / 3 slots) and G3 (23.75 m / 4 slots) are planned. The new 8 m section interface preserves lower socket positions; older small sections need purpose-built replacements. Process internals and game integration are pending.

| LOD | Filled triangles / surfaces | Lower only | Upper only | Empty |
|---|---:|---:|---:|---:|
| near | 85,532 / 30 | 88,528 / 28 | 88,528 / 28 | 50,816 / 20 |
| medium | 52,556 / 30 | 55,600 / 28 | 55,600 / 28 | 34,344 / 20 |
| far | 41,047 / 30 | 44,459 / 28 | 44,460 / 28 | 28,448 / 20 |

7,994 scoped Blender checks and 482 Godot checks passed.
Filled near LOD draw-call delta: 60. Scene p50 6.91 ms / p95 7.74 ms including vsync; not isolated GPU timing.

[Engineering](http://127.0.0.1:8734/process-column-g1/g1-v12/ENGINEERING.md) · [Column contract](http://127.0.0.1:8734/process-column-g1/g1-v12/scoped-contract.json) · [Section contract](http://127.0.0.1:8734/process-column-g1/g1-v12/section-contract.json) · [Blender + GLBs + source](http://127.0.0.1:8734/process-column-g1/g1-v12/source-and-glb.zip)

The empty variant keeps the enclosed bottom, full-height structure and intermediary plumbing. The assembled view uses two independently loaded sections mounted through the runtime API. All variants include three LODs.
