# Advanced Workshop G4 — TL5

Owner direction: add Advanced Workshop as G4, at TL5. The draft ID is `advanced_workshop_g4`: `advanced_workshop` is already the installed G2, so reusing it would replace the wrong building. The four-grade ladder is now documented in `docs/design/buildings-and-modules.md`. The new asset and contract remain staged; no build menu, research or save migration is installed by this appearance pass.

## Upgrade contract

The 8×8 m base, 0.30 m finished floor, 7.4 m maximum envelope, south entrance and all six G3 room socket transforms are retained. Each socket still has the same 1.6×2.15 m doorway and its 4×4 m external room reservation. Existing attachment covers retain their group names and independent LODs. G4 does not force replacement of fitted rooms or occupy extra tiles. Room functionality and actual specialist-room models remain separate work.

The builder reads the exact hashed G3 editable source. Foundation, column, runway, threshold and coupling geometry is preserved; retained material bindings, UVs and weathering are separately hashed and checked. G1–G3 artifacts are not modified. The output G4 Blender file is independently editable and contains all three LODs and the scoped contract.

## Engineering and appearance

Insulated enamel panels replace G3's masonry. Neutral enamel uses the existing CleanEnamel PBR maps through a separately labelled, non-paintable material token. This prevents the game's industry tint from turning the whole shell orange. Manufacturing orange remains on the fascia, selected spines, docking identification strips and machinery. Concrete retains the shared texture/UV convention; structural steel, darker alloy, rough sheet metal and machined contact surfaces keep separate roles.

The new roof has two continuous half-elliptical glazed vaults on curbs, with sealed ends and matching curved ribs. They sit in actual openings in the roof deck. A central air handler has intake louvres, access panels, supported feet, circular fan housings, fan blades and guards. Its rectangular riser passes through a separate roof aperture. Trimmer beams route the roof support around that opening rather than through the duct. Guttering meets clipped downpipes at the perimeter. Glazing is opaque for the current game rendering convention; the cutaway supplies inspection access.

The entrance has a slatted roller shutter coiled on a supported horizontal shaft inside the header. A sectional door stored flat would compete with the gantry's clearance, so it is not used. The static coiled representation has space for the full-height curtain; unrolling and operating-door motion are not implemented.

Two bridge girders carry a cross-slide and rigid vertical handling ram with gripper over a supported rotary fixture table. This replaces G3's hanging hook silhouette. The machining enclosure has side/rear/top guards, a table, spindle and external controls. The adjacent coordinate-measuring/assembly station has a supported bridge, probe and table. These are a TL5 visual capability proposal; no claims are made about working CNC cycles, metrology accuracy or rated lifting capacity. Services, full cable carriers and collision-checked motion belong to an articulation/integration pass.

## Validation and cost

Checks cover all-LOD transformed bounds; six room approaches and the central entrance; actual roof holes; triangle intersections between the ventilation riser, deck and roof supports; and the static gantry's vertical clearance. Godot validates exported bounds, every inherited socket, four orientations, independent covers and non-overlapping external room plots. The inherited G3 mounting structure and retained UV/weathering/material hashes must match. These are scoped checks, not exhaustive all-pairs or animated swept-motion certification.

Appearance budgets remain 50,000 / 22,000 / 10,000 triangles and 32 material surfaces per LOD, without overshoot. Actual geometry is well below those triangle budgets. The old five-surface production cap is still exceeded because multiple materials and independent inspection/attachment groups remain. The report records actual Godot draw-call deltas and scene timings; these timings include scene/vsync and are not isolated GPU asset cost. Batching and animation are unresolved production work.

## Rebuild

Use a fresh output directory from the repository root:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python tools/blender/advanced_workshop_builder.py -- --project . --output .asset-image/workshop-g4/new-review
```

The exact G3 base path and hash are in `scoped-contract.json`. The source archive includes this dependency. The reusable `workshop_mesh.py` provides metre-scale primitives and connected curved tubes, while `curved_shapes.py` controls tessellation and normals. No image API or external geometry kit is used. This is a standalone staged builder, not yet a registered game candidate/promotion route.

`tests/workshop_g4_review.gd` accepts five arguments after `--`: staged G4 GLB, capture directory, G1 GLB, G2 GLB and G3 GLB. Run it in the isolated preview project with Godot's Compatibility renderer. Package those captures with `tools/package_workshop_g4_review.py --stage STAGE --captures CAPTURES`.
