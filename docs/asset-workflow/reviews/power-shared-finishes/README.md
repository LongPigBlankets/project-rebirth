# Steam and mechanical transmission — material review

Nine existing assets rebuilt with the reusable industrial finish scheme. Staged for visual approval; no game installation. Machine Tool G1–G4 material approval is recorded separately.

The transmission row contains all four existing G1 forms. Transmission G2 (TL3) and G3 (TL4) have JSON briefs but no built asset in the inspected worktrees; they need a geometry-production task, not a material-only update. Steam covers G1, G2, G3 and both existing G3 sCO₂ alternatives. No G4 steam rung is defined. The G1 steam model is the horizontal mill engine, despite its older beam-engine catalogue label.

## Finishes

Early machinery retains brick, brass, timber and insulation. Static castings/supports use fine dark ForgedIron; exposed shafts and sliding rods use the new labelled WorkingSteel role (roughness 0.29, metallic 0.90). The flywheel and governor spindle retain iron. WorkingSteel is explicitly allowed only for steam_engine, mechanical_transmission and turbines at TL2–TL5.

Later turbines use cleaner industry-red enamel, dark grained alloy, satin pressure/service steel, rough sheet metal and grey cabinet coating as appropriate. Insulation is intentionally matte; it is not chrome. The radial sCO₂ alternative retains its unpainted design. Original refractory stone, brick and insulation maps are preserved. UV scaling and neutral weathering changes use the shared guards and touch only reassigned surfaces.

## Review and validation

The HTML offers one isometric row for transmission, one for steam G1–G3 and a row of the G3 alternatives. New/old isometric renders use identical reflection environments, camera and scale: 10 m for transmission, 19 m for steam. G1 therefore appears smaller in the physical-scale steam row; the actual-game view provides a closer inspection. Reverse, plan and strategy views are included, with editable Blender and GLB downloads.

All nine assets retain every LOD triangle total. Geometry-producing functions, ports, pivots and mechanism construction were preserved; material assignments occur before joining. This does not establish swept-motion clearance or repair old engineering defects.

The second Godot preview passes 2,246 checks including 514 material export/runtime checks. The first preview's unchanged-asset ladder check passes 23 checks. The 31 Python tests and Blender mixed-face, UV/weathering, shared-mesh and family/TL eligibility guards pass. Runtime capture now also measures legacy transmission models: positive draw deltas for all nine assets. Frame intervals include vsync; visible/hidden draw differences include shadows, and legacy building nodes include their game dressing. These are measured costs, not a new performance acceptance budget.

## Known limitations

The existing steam specs use report-only style/legibility enforcement. Warnings remain for G1's literal brass declaration, missing accents in later models, paint coverage on the radial alternative, port-band coverage and some legacy flange/fitting overlaps. Existing triangle overshoot allowances and fitting exclusions remain in force, including the radial alternative's total near count above its nominal-plus-20% threshold before fitting exclusion. A passing preview is not a clean engineering/style approval. Exact warnings, costs and source hashes are in provenance.json and preview-report.json. No thresholds were loosened in this material pass.

Self-review by the primary assistant, no child agents and no new image API calls. Exact assistant token counters are unavailable and are recorded as null rather than estimated. Build and preview usage ledgers retain attempts and artifacts.

| Asset | Near triangles | Near surfaces, old → new | Visible draw delta |
|---|---:|---:|---:|
| G1 · straight | 1,836 | 3 → 3 | 16 |
| G1 · corner | 2,748 | 4 → 4 | 21 |
| G1 · tee | 3,492 | 4 → 4 | 21 |
| G1 · cross | 4,280 | 5 → 5 | 26 |
| G1 · mill engine | 11,880 | 11 → 11 | 60 |
| G2 · steam turbine | 13,928 | 7 → 7 | 40 |
| G3 · supercritical steam | 17,020 | 4 → 6 | 34 |
| G3 alternative · axial sCO₂ | 16,656 | 4 → 7 | 40 |
| G3 alternative · radial sCO₂ | 18,028 | 10 → 7 | 40 |
