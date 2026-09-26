# Hydro turbine G2 — masonry intake and cast turbine rebuild

Owner request: rebuild G2 after approving G1. Final staging: `.asset-image/hydro-g2/build-05`; G2 remains a candidate for visual approval. The approved G1 build-05 is installed on this branch with an exact pre-install backup. G3 is unchanged.

## Visible rebuild

The timber box is replaced by a brick forebay with separate concrete foundations, coping and a service deck. The intake has an inclined trash rack, a raised metal sluice leaf, paired lifting screws and connected hoist gearboxes. Its water has a separate hydro-only material matched to the river's deep-water palette. The existing off-site weir and 1.52 m head are retained as a site assumption; this model does not simulate a raised upstream river.

The broader burgundy globe has curved cast transitions, a split gasket/flange and bolts. Its inlet passes through an actual opening in the bulkhead; the draft tube has a continuous curved wall and open submerged outlet. Separate casing supports leave its centre clear. The output runs through bored journals, masonry piers, anchors and oilers. Manual wicket-gate controls remain reachable from the bank. A steel gantry and guards replace the visually dominant timber framing.

Shared roles: CleanEnamel for power-painted castings, ForgedIron for structure and hardware, SatinSteel for working shafts and gears, FineConcrete for foundations/coping, and preserved brick/gauge materials. The guarded finish helper changes UV/weathering only for reassigned faces. All source and runtime textures are packed. No generated images, new agents or paid requests.

## Motion and physical checks

`power_model.gd` now drives G2's previously static TurbineRotor about Y at −32/38 times the saved output phase. The existing 38:32 bevel construction is retained. At their common pitch point, both gear surfaces move in the same direction at the same speed. No wall-clock animation is introduced. Runtime tests cover all four orientations, repeat/stopped phase and reconstruction.

The exported GLB passes 228 stationary-clearance samples across the combined 19-output-turn/16-turbine-turn period, plus 65 fine samples over one tooth pitch without intersections between the two rotating assemblies. The check sets the imported Blender roots to XYZ mode before assigning Euler angles. The G1 sweep was corrected to do the same and rerun successfully at all 72 phases; G1 geometry is unchanged. These are sampled surface-intersection checks, not a structural or hydraulic simulation. Intended static assembly joints and semantic port bands are not rotor-clearance defects.

Radial shaft clearances: 12 mm at horizontal journals, 9 mm at the top vertical journal. The draft outlet top/bottom are −0.18/−0.94 m, below −0.12 m tailwater and above the −0.99 m bed. All below-ground structure stays in the western river strip. Output remains east at (3,1.05,0).

## Cost and acceptance

| LOD | Old triangles | Rebuilt triangles | Counted surfaces |
|---|---:|---:|---:|
| near | 8,054 | 11,906 | 8 |
| medium | 4,694 | 6,442 | 8 |
| far | 2,574 | 3,110 | 7 |

No budget or acceptance threshold was raised. Near is below the 12k nominal budget; medium/far exceed their nominal budgets by 7.4%/3.7% and pass the existing family allowance of 20%. Triangle increases pay for the hollow water passage, open bearings, smoother castings and connection hardware. The measured visible draw delta remains 45, matching old G2. Frame intervals and texture memory are whole-scene measurements; consult preview-report.json for exact final values.

The existing legacy report-only style policy remains explicit: this manual turbine has no electrical cable-black accent area, so its generic TL3 accent target warns. Legibility remains report-only: strategy-view luminance separation from the surrounding ground measures 0.01 against a 0.10 target. The burgundy hue, bright steel and silhouette remain visually distinct in the inspected images, but this numeric warning is retained for owner review. Actual warnings are in legibility_test.log. Visual approval is still required.

## Review and production record

Self-review by the primary assistant. Inspect before/after isometric, reverse and plan, actual river/strategy images, the exposed water-path view and the running overview/gear sequences. The static fixture confirms ports, bounds and materials; the custom game sequence demonstrates working motion through the actual power factory/driver.

Build 1 stopped at the material-surface budget. Build 2 consolidated finishes and distant detail. Build 3 corrected the shaft entry opening after the sweep found the casing cap and removed distant fittings. Build 4 corrected the forebay water colour. Build 5 records final clean sources and the preview-harness fix; geometry is unchanged from build 4. The first motion capture faced the intake and obscured the gearing; final captures use the downstream side.

An explicitly requested test name was mistyped during preview-04, and Godot returned zero for the missing script. That report is superseded. The preview harness now treats missing-script/resource errors as failures, with an offline regression test. Final preview-05 runs the correct legibility test and the full required contract suite. Source, brief, texture, kit, tool hashes and usage records accompany this review. Assistant token counters are unavailable (null), rather than estimated.

Final results: 1,266 game/contract checks, 228 clearance samples and 65 tooth-pitch samples pass. Apple M5 Pro / GL compatibility / 1600×900: draw delta 45, whole-scene frame p50/p95 8.398/9.042 ms, scene texture allocation 197,768,340 bytes. Includes the newly approved G1 resources; not a per-G2 texture or GPU measurement.
