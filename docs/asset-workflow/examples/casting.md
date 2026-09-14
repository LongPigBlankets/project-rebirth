# Worked example: animated casting mould

## What was made

Three tapered moulds share a receiving basin (tundish), travelling press and geared transfer crane. Each recipe batch uses one slot; completed batch count chooses left, middle, right in sequence. This is an articulated GLB, **not** a sprite sheet, twelve duplicate meshes or a Blender-baked animation clip.

Read `tools/blender/casting_builder.py` and `scripts/casting_model.gd` together. The builder supplies shape/hierarchy; the Godot script supplies poses from simulation state.

## Shape and structural details

`rounded()` builds successive rounded-rectangle contours: outer wall, upper lip and inner cavity. The moulds are actually hollow. Boolean bores open the basin nozzles. Three ceramic stoppers control represented pours. Rails carry one press carriage rather than duplicating a complete press at every slot.

The crane sits on a wider anchored raft with ballast blocks, retaining straps, backstay and chassis tie. Reinforcement stays outside the moving mould/grab path. Far LOD combines ballast into one mass. The outlet roller bed aligns with Cooling; hot geometry uses one opaque emissive material, no extra point lights or fluid simulation.

## Group hierarchy is the animation contract

`PIVOTS`, `PARENTS` and the `assembly()` tags keep moving pieces separate when joining meshes:

```text
Casting root
├── Steel_near / medium / far       fixed machinery
├── PressCarriage
│   └── PressRam
├── CraneYaw                       pivot at (2.48, 0, 1.55)
│   └── CraneTrolley
│       ├── CraneChain
│       └── CraneGrab
├── Stopper0 / Stopper1 / Stopper2
└── CastingFill / CastingStream / CastingBath / CastingBar / OutputBar
```

Each moving group contains its own near/medium/far mesh children. Export subtracts each group's pivot from its vertices before parenting. Preserve those names: `_cache()` looks them up and safely exits if a legacy/partial asset lacks the 14 expected parts.

## How it moves

`world_view.gd` calls `sync_cycle()` with normalized recipe progress, completed batches, active status, reserved batch, output buffer, building usability and whether Cooling is connected. `cycle()` is a pure pose function:

```text
ready/traverse → pour start → half full → pour stops
→ press down → hold → retract → crane transfer
→ release → retract grab → roll forward → Cooling handoff
```

There are twelve phase intervals per slot, with interpolation inside each interval. `slot = completed_batches % 3`. Fill height scales only the fill mesh; pouring toggles a stream. The press parks before hoisting. The grab approaches the active mould, lowers, closes, lifts, translates and deposits the bar. Crane yaw and trolley reach are derived from the required grab position; the chain changes length and the tongs spread on release.

The final bar travels from `(0, .92, 2.14)` to `(0, .92, 3.90)` only with a usable connected Cooling inlet. That last position is a deliberate **moving handoff corridor outside the fixed 6×6 m footprint**, not permission for fixed machinery to protrude. Without a connection it stays on the output bed. Buffered output remains visible at the appropriate endpoint.

No local `_process()` clock advances production. Blocked work retains progress/pose but stops the stream. Saved batch/progress/buffer data reconstructs the pose after load. High simulation speed can skip intermediate phases. One displayed bar represents the recipe batch and never creates additional inventory. Pressing a freshly cast hot bar is a game abstraction, not a validated solidification sequence.

## Rebuild and review

```sh
./tools/asset-build casting --output .asset-image/builds/casting-v1 --execute
```

Runtime: `assets/buildings/steelworks/casting/casting_press.glb`. Source: `art_source/steelworks/casting/`. Integration: `steel_factory.gd`, `casting_model.gd`, `world_view.gd`. Installed LOD totals: **11,668 / 5,660 / 3,976 triangles**, up to 18 surfaces including mutually hidden hot groups. Preserve renderer-controlled 40/100 m LODs.

After promotion/import:

```sh
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/casting_asset_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/steel_integration_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --script res://tests/steel_render_test.gd -- casting_mould
```

Optional, heavier frame capture: add `--casting-preview` after `casting_mould`. It writes three-slot rollout frames under `/private/tmp/rebirth-steel/rollout/`; normal screenshots use `/private/tmp/rebirth-steel/`. Review all 36 slot/phase combinations plus interpolated motion, blocked/idle states, disconnected Cooling, save reconstruction and every rotation. Watch particularly for middle/right pickup misses, ram/crane collision, premature roller movement and the bar jumping backwards at completion.

**Reuse this pattern for:** presses, loaders, assembly machinery and cranes whose visuals must stay synchronized with authoritative production.
