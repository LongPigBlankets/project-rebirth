# Generator G5/G6 independent geometry review

2026-11-13 · batch_design_review · current saved geometry v3.

## Geometry verdict

No remaining major findings in the scoped static geometry audit. Exact saved v3 sources pass 118 checks per LOD for G5 and 268 per LOD for G6: 1,158 checks across near/medium/far. The isolated diagnostic is `.asset-image/generators-tl5-plus-2026-11-13/independent-audit.py`; each v3 build stage contains `independent-audit-{near,medium,far}.json` with source hashes and individual evidence. It does not modify the models.

Actual saved meshes establish shaft continuity, bearing bores, guard/pedestal separation, cooler/pump/foot support contacts, tread seats, the 0.80 m G6 aisle, representative supported stair/landing stances, the continuous east bypass/cabinet approach, control and coolant-fill reach, hydraulic endpoint contacts, corrected fan mounting load paths and moving-blade clearance. G6 additionally passes field-trunk/exciter/cabinet contacts, vessel separation, gantry seat contacts and trolley-wheel/hanger/flange contacts. No tolerances were relaxed to close findings.

## Repairs and evidence

The source was corrected after independent review for the 50 mm input shaft gap, guard/pedestal intersections, floating radiator and pump bases, unsupported stair treads, expansion pipe terminating at a motor, field trunk through a vessel, disconnected beam seats and outboard hoist wheels. Subsequent v2 saved meshes identified fan mounting ears inside the rotating blade zone and detached from the rim/frame; v3 moves them outside the blade envelope and connects a real frame crossmember. Suction piping now avoids the motor, discharge piping avoids the radiator frame, and the raised decorative stair-start slab was removed so G6 retains three equal rises from terrain.

G5 retains the compact PM exterior, separate converter and single cooler fan. G6 retains the larger wound-field exterior, separate rear exciter, twin fans and maintenance gantry. Actual shell lengths/axis are controlled by source rather than inferred from the approved raster concepts. Charcoal access materials and yellow edges improve readability without enlarging the machines.

## Limits

This is a static source/model review, not thermal, electrical, structural or dynamic simulation certification. Enclosed rotor construction is represented by an exterior and articulated shaft/group organization rather than a complete manufactured electromagnetic assembly. G6 fan grouping is a rest-pose organization, not proof of correct dual-axis animation. No full rotor extraction is claimed. Continuous walking was sampled along the ground bypass and cabinet approaches; stairs use actual tread/sole/body/support checks rather than a gait simulation.

Godot runtime, ladder/terrain contrast and installation checks are deferred by task scope. Strict source build/export and its material-coverage checks are coordinator-owned. No installation occurred in this review.

## Final views

All six original v3 SW/NE/top images were inspected. SW and top views show distinct compact machines and coherent service arrangements. Both original NE frames clipped foreground cabinet/landing feet; camera-only reframing was requested. Corrected complete reverse-isometric images were reinspected: G5 uses `generator_g5-reverse-iso.png`; G6 uses `generator_g6-reverse-wide-iso.png`. Both show the complete foreground pads and all top hardware. No camera or model correction remains for this scoped Blender review.

## Exact final sources

- generator_g5: `.asset-image/generators-tl5-plus-2026-11-13/builds/generator_g5-v3/generator_g5.blend` — SHA256 `ebe5d0d29a26d55d17808b4040b5be6e9a64ca33f68e6c03982d41967adb74cc`.
- generator_g6: `.asset-image/generators-tl5-plus-2026-11-13/builds/generator_g6-v3/generator_g6.blend` — SHA256 `3f851bca22a2d543211344dbd807fee132c6d98e4a990dd22573ff0ac7479d8a`.

Builder SHA256: `85a4f72d754384783c30b1e917ffedfc455e6ecb7b89634bc61d5349a4598d2a`. Full audit/source/render evidence hashes are bound in `blender-v3-independent-review.json`.
