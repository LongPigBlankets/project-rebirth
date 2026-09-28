# Animated Casting Mould

Default Blender/Godot replacement, 2026-09-12. Three tapered moulds, a rounded
refractory receiving basin with internal stoppers, one travelling screw press,
manual geared jib/hoist, and an output roller bed. The old asset is retained.

2026-09-13 crane reinforcement: wider concrete foundation raft, anchored steel
base plate, stacked concrete ballast with retaining straps, rear diagonal stay,
chassis tie and thicker lower mast gussets. Ballast remains stationary outside
the mould/hoist paths; no swinging counterweight or change to the crane pivots.
Far LOD merges ballast detail into one block. This is visual reinforcement,
not a certified lifting-capacity calculation or a new construction cost.
Reinforcement verified with 1,047 casting checks and 91 actual renderer checks,
all passing; no added material surfaces, animation groups or dynamic lights.

## Sequence and game state

Twelve authored poses per slot, interpolated from normalized recipe progress:
ready/traverse, pour start, half full, pour stops, press down, press hold,
retract, hot transfer, release bar, retract grab, roll forward, handoff to Cooling.
The press parks clear before the hoist lowers, lifts, transfers and deposits the
hot bar. The tongs open and retract before forward roller motion starts.
Completed batches select slots 1 → 2 → 3
→ 1. One slot represents one existing recipe batch, not three batches at once.

`casting_model.gd` is presentation only. `world_view.gd` supplies the snapshot's
recipe progress, completed batch count, reserved batch, status and hot output
buffer. No local clock, `_process`, fluid simulation or inventory mutation.
Blocked work retains its pose and closes the pouring stream. Save/load restores
the same slot/pose from existing fields; no new save format is needed. At high
simulation speeds intermediate poses may be skipped, matching recipe progress.

The crane grasps each of the left, middle and right mould centres before lifting.
The final two poses advance the bar 1.76 m along the rollers, across the matched
south port to the Cooling inlet. Only the moving/buffered bar enters that narrow
handoff corridor; fixed machinery remains in the original footprint. Without a
usable connected Cooling module, the bar stays at the casting output. Buffered
output stays at the handoff endpoint instead of jumping backwards at completion.

The current 2 Molten Steel → 2 Hot Cast Steel, grade and nominal one-hour recipe
are unchanged. Bars stay emissive/hot through transfer and while buffered on the
output rollers. Cooling remains the next distinct module. The displayed single
bar represents the batch, not an additional inventory item. The instant formed
bar and pressing sequence are game abstractions, not a physically validated
solidification process. No quench, cooling treatment or new skill rule was added.

## Files and rebuild

- `assets/buildings/steelworks/casting/casting_press.glb`
- `art_source/steelworks/casting/casting_press.blend` (packed materials)
- `art_source/steelworks/casting/casting_press_metrics.json`
- `tools/blender/casting_builder.py`
- `scripts/casting_model.gd`, `scripts/steel_factory.gd`, `scripts/world_view.gd`
- `tests/casting_asset_test.gd`, casting branch of `tests/steel_render_test.gd`

Run Blender with `--background --python tools/blender/casting_builder.py --
--kind casting_mould --output OUTPUT_DIRECTORY --project PROJECT_DIRECTORY`.
The builder reuses the repository's steel and ventilation geometry helpers and
the same external SpriteKit dependency as those builders. No AI bitmap generation
was used for this implementation. Existing chamber blue-shell/refractory and
ventilation iron maps are reused and rebound to shared project textures in Godot.

## Performance and compatibility

| LOD | Complete assembly triangles | Maximum surfaces |
| --- | ---: | ---: |
| Near, below 40 m | 11,668 | 18 |
| Medium, 40–100 m | 5,660 | 18 |
| Far, 100 m onward | 3,976 | 18 |

These totals include all articulated and hot groups, including mutually hidden
ones. Idle state hides five hot groups; active phases hide unused pour/bar groups.
Articulation adds draw calls over the former static model. Meshes/materials are
shared between buildings, with one mesh per part per LOD rather than eight full
model copies. Mipmaps, anisotropy, opaque materials and renderer-managed LOD/culling
are retained. No additional lights, particles or transparent effects. These are
asset budgets and rendering checks, not an FPS or GPU-temperature benchmark.

The 6×6 m footprint, height below 4 m throughout motion, north Molten Steel and
south Hot Cast Steel connections at 0.8 m, rotations, two-worker capacity,
construction, costs, research and recipes are unchanged. Reload the game to update
existing buildings. Session rollback: `-- --casting-legacy`.

## Verification

Original shipment, zero failures: casting asset/pose checks 706; actual Godot casting renderer 71;
shared steel asset 363; steel production 30; construction 204; connected steelworks
renderer 24. Tests include all 24 slot/pose combinations, interpolation footprint,
null/nonfinite inputs, shared geometry, mipmaps, cold-start LOD boundaries, blocked
work, JSON save reconstruction, completed output, four rotations, scaffolding and
physical port alignment. Local visual review inspected cold, pouring, pressing,
hoist transfer, medium LOD and assembled compound in the game's lighting.
Rollout revision: 1,047 asset/motion checks and 30 steel-production checks passed.
New checks cover all 36 slot/pose combinations, correct world-space crane pickup
for each mould, opening/retraction before rolling, monotonic rollout, the supported
handoff corridor, blocked work, disconnected Cooling and save reconstruction.
No independent review score or thermal performance claim is made.

Implementation logs and a 12-second, three-slot in-game preview are staged at
`/Users/crisu/Documents/ChatGPT/Project Rebirth/casting-build/`.
The extended, slower preview and new logs are in the sibling `casting-rollout/`.

## Casting finish review: crane pacing

The crane pickup/lift/traverse/lowering phase now occupies 48–84% of the existing recipe cycle (36% total, formerly 8.3%). Named phases use `phase_progress()` for deterministic sampling. Smooth easing, three-slot sequence, connectors, recipe time, pause behavior and save-driven reconstruction remain unchanged. The staged finish review retains the same video playback speed for before/after timing comparisons.

## Crane/frame clearance repair

The hoist is raised by 0.35 m, press rails widened to z = −0.72 / +1.20 m, and the drive screw moved to the rear. The press parks before the empty grab approaches. The bar now rises fully above the frame to y = 2.55 m before transfer and lowers only over the output rollers. The open grab span is limited to avoid the parked crosshead at the rightmost mould. Total recipe time is unchanged; the longer physical route receives 48% of progress (35–83%). Dense actual-mesh sampling reproduced the earlier collision and verifies the corrected route at all LODs, without claiming continuous swept-volume certification.
