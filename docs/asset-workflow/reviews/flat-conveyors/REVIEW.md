# Flat conveyors G1–G4 review

**Installation update:** Owner-approved build-v5 is now installed as eight Transport-menu prototypes. 136 factory/placement/save-load checks and 911 catalog checks passed. Goods routing remains deferred. The candidate-stage notes below describe the original review, not current installation status. See [installation record](../../installations/flat-conveyors/installed.json).

[HTML review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/flat-conveyors/index.html>) · [Motion demonstration](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/flat-conveyors/build-v5/belt-motion.mp4>)

Owner-requested grade/technology mapping: G1/TL2, G2/TL3, G3/TL4, G4/TL5. Canvas/timber/iron advances to rubber/steel/gearmotor, then clean alloy/sensors, then sealed drum drive and chamfered guards. Eight candidate assets: single and synchronized paired straight belt for every grade.

![Ladder](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/flat-conveyors/build-v5/godot/ladder.png>)

All grades preserve 4m length, 0.8m belt width per lane, 0.8m carrying height and input/output at local Z ±2m. Single footprint is 2×4m; paired footprint is 4×4m, with lane centres at ±0.45m. Larger goods bridge both synchronized lanes; no raised inner guard obstructs them. Very large goods are excluded regardless of grade. Footprints reserve drive/access space as well as belt geometry.

| Grade | Technology | Near triangles, single | Medium | Far | Surfaces |
|---|---|---:|---:|---:|---:|
| G1 | TL2 | 1,664 | 1,548 | 1,260 | 5 |
| G2 | TL3 | 2,156 | 1,776 | 1,320 | 5 |
| G3 | TL4 | 4,032 | 2,260 | 1,804 | 7 |
| G4 | TL5 | 3,956 | 2,268 | 1,764 | 8 |

Review: primary author, not independent. Inspected Blender isometric/reverse and Godot near/medium/far/reverse plus actual rendered motion. 866 runtime checks passed: imports, dimensions, UV/Weathering channels, budgets, ports in four rotations, size gates and synchronized shader phases. 3,663 geometry/UV checks passed: actual belt-surface intersections against stationary components (intentional return-idler contact excluded), top-forward/return-backward UV direction. No unresolved belt/frame intersections remain under that check. It does not prove arbitrary cargo clearance or deformation.

Repairs: narrowed a motor mount to stay inside the fixed footprint, narrowed leg plates to clear the lower return, inset simplified pulley meshes inside their lower-detail belt arcs, exposed the adjustable foot screws, and added structural mounts/flanges to transfer lips and the G1 shaft guard. A geometry test initially read the build before its final file was written; the completed final build was rerun successfully. UV direction checks use height within the loop so inner belt faces are not mistaken for oppositely moving surfaces.

`scripts/conveyors/flat_conveyor_visual.gd` loads these candidates and controls belt travel explicitly; no elapsed-time shader means idle belts can stop. Both paired lanes share one surface and travel phase. `shaders/flat_conveyor_belt.gdshader` scrolls the canvas/rubber pattern around the closed loop. The preview payloads are illustrative boxes, not installed goods simulation; the clip ends before they leave the belt. Plain rollers have no visible rotational markings and no separate rotational physics in this pass.

Preserved relative throughput multipliers 1/3/6/12. Absolute unit-rate and shared weighted-load ceilings remain unbalanced. The 0.35m/s demo speed is separate from throughput. Single/shared inventory and weight rules remain in the [transport contract](../../../design/transport-contract.md).

Straight modules only for this review. Junctions, transfer mechanisms, ramps, elevated routes, power demand, costs, player placement, inventory transport and save/load remain follow-up work. No installation or gameplay throughput is claimed. Editable Blender sources and three-LOD GLBs are linked from the HTML page. Material image generation was procedural in Blender; no paid image requests or child agents were used.

Engineering references: [Dorner flat-belt end drive](https://advancedmotion.dornerconveyors.com/products/2200-series/2200-belted-conveyor/flat-belt-end-drive) informed the drive/bed arrangement; [Interroll transfer conveyor](https://www.interroll.com/products/lcp/lcp-transfer-conveyor) is reserved as a separate future transfer mechanism rather than a sideways-bent flat belt.
