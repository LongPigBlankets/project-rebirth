# Modern Workshop G3 — TL3–4

The owner's direction is a modern third workshop grade suitable for TL3–4. This review uses `modern_workshop` as its distinct draft asset ID; it does not replace the installed `advanced_workshop`, which is G2. Entry tech is TL3, with the same chassis intended to remain useful through TL4. No catalogue/research change has been installed.

The authoritative packet is `scoped-contract.json`. It carries the original workshop G3 brief and explicit overrides reflecting the now-approved G2 connections. The base stays 8×8 m and the finished floor stays at 0.30 m. All four existing side socket transforms, doorway widths/heights and cover group names remain identical. Two north sockets are added. All six external room plots are 4×4 m, independently supported and checked for overlap. The south goods entrance is kept free.

A steel portal frame on concrete pads replaces the timber shelter. Three stanchions on each side sit between the door approaches. Brackets support continuous crane runway girders and end stops. The single-girder crane carries an underslung wheeled trolley, drum, two rope falls and an open hook. The bridge and trolley are exported as separate named groups, in a static pose. This is not a load-rated crane design or working animation. Long-travel motors, reeving detail, festoons and collision-checked operating poses belong to the next articulation pass.

The roof has two seamed sheet slopes, a long glazed/louvred monitor, glazed gable infill and three ridge cowls. Its envelope grows to 7.4 m for the crane and monitor (the original brief allowed 8.1 m); measured geometry remains within that limit. Roof ties stay over 0.10 m above the static crane. Existing rooms remain at their old doors and floor, but eventual game upgrades must test new overhead clearance. An external apron is omitted to avoid silently occupying extra tiles.

The south gate uses two telescoping leaves per side. A single pair of sufficiently wide sliding leaves cannot park beside a four-metre entrance inside an eight-metre shell. The review shows the telescoping leaves parked; no working door animation is claimed. The interior contains individually powered electric lathe/drill equipment, an assembly bench and control cabinet. The old line-shaft concept is omitted; room utility delivery is not implemented or implied by these sockets.

Shared FineConcrete uses the existing maps and 0.24 repeats/metre rule. SatinSteel covers structural members; SheetGrey covers cladding/cabinets/doors/roof; DarkAlloy covers fittings and machine bases; WorkingSteel covers machined contact parts. Manufacturing orange is confined mainly to the upper wall band, monitor louvres/end panels and tool housings. New TL3 surfaces use subtle 4% vertex variation rather than early-game grunge. Brick remains brick, and dark opaque glass remains a deliberate readability simplification. Only the required workshop family allowlists are extended; G1/G2 geometry and GLBs are untouched.

## Scope and cost

The Blender checks inspect every source vertex in all LODs, conservative clearance boxes through all six room doorways and the central entrance, and the static crane/roof vertical gap. Godot checks the exported bounds, old/new sockets, outward directions in four rotations, removable cover groups and room plot overlap. These checks do not certify every possible part intersection or swept animation.

The appearance limits were declared before export: 50,000 / 22,000 / 10,000 triangles and 32 material surfaces per LOD, with no overshoot multiplier. This asset is well below those triangle budgets. Independent covers, the roof cutaway and crane groups still make surface cost exceed the old five-surface production cap. The report retains that failed production gate. Do not promote until material batching/LOD cost and the intended articulation scope are resolved.

## Rebuild

From the repository root, use a new output directory:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python tools/blender/modern_workshop_builder.py -- --project . --output .asset-image/workshop-g3/new-review
```

This standalone draft builder uses repository finish/curve/socket helpers, native Blender meshes and no external geometry kit. It is not yet a registered game candidate/promotion route. Keep that registration with the later catalogue integration. `tests/workshop_g3_review.gd` loads an absolute staged GLB in an isolated copy and writes actual Godot views and runtime/check data. It takes four user arguments: G3 GLB, output folder, approved G1 GLB and approved G2 GLB. The review's `package_workshop_g3_review.py` assembles the HTML/Markdown ladder.
