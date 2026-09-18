# 1. Process animation: every module animation-ready with 10–20 frames

**Verdict.** The project already has the right architecture for process animation (pivot-local moving groups exported from Blender, poses computed in Godot from authoritative recipe progress, no baked clips) but only one asset uses it as a staged sequence, and there is no reusable driver, no data format for phases, and no review artefact that shows the frames. "Animation-ready with 10–20 frames" is therefore a standardisation job, not an engine job: define the phase sheet, write one generic driver, extend the candidate spec and the preview harness, and then author phases per module.

## 1.1 What exists today

| Mechanism | Where | Driven by | Used by |
| --- | --- | --- | --- |
| Staged pose table (12 named phases, `frame = int(p*12)`, sub-frame lerp) | `scripts/casting_model.gd:4-55` | `WorldSnapshot.recipe_progress()` + completed batches | Casting Mould only |
| Continuous lerp of a bar, crank and spray from progress | `scripts/cooling_model.gd:40-63` | recipe progress | Cooling |
| Crank rotation from accumulated loading/milling seconds | `scripts/carbon_model.gd:6-24` | recipe progress × duration | Carbon Source |
| Binary pose (lid open/closed, hot mesh visible) | `scripts/process_chamber_model.gd:5-11` | status string | Process Chamber |
| Rotor phase accumulator saved in `stats.power_phase` | `scripts/power_model.gd:22-36`, `scripts/power_network.gd:95` | power network kW | Water wheel, shafts, generator |
| Wall-clock crank | `scripts/world_view.gd:542` (`state.elapsed*0.03`) | elapsed sim time gated on airflow | Ventilation |
| Real-time flipbook, 5 meshes swapped every 0.12 s | `scripts/campfire_model.gd:70-79` | real `delta`, screen-notifier gated | Campfire |
| Billboard progress bar + label text | `scripts/recipe_progress_view.gd`, `scripts/world_view.gd:436-440,551-555` | recipe progress | every recipe building |
| Hearth light on/off | `scripts/world_view.gd:415-426,548-550` | status begins with "Producing" | kiln, furnace, oven |
| Static scaffold + crates during construction | `scripts/construction_view.gd:3-9` | boolean `under_construction` only | every building |

Facts that shape the design:

- Every one of the 41 GLBs has zero animation clips and zero skins; every builder exports with `export_animations=False`, `tools/asset-build:124` rejects a GLB that contains `animations`, and `docs/asset-workflow/blender.md:114` states the ban is intentional. This is the correct choice for a deterministic simulation game and should stay. "Frames" are poses sampled in Godot, not clips.
- The view learns progress at physics rate through `WorldSnapshot.recipe_progress(b)` (`scripts/world_snapshot.gd:66` → `scripts/world_state.gd:170-181`) and reads production state by matching English status strings (`scripts/world_view.gd:520,529,534,539,550`). There is no phase, stage or `active` field on `BuildingData` (`scripts/data/building_data.gd:5-24`).
- The `sync_*` calls are hard-wired per kind in `scripts/world_view.gd:506-558`; each model script looks up literal node names (`casting_model.gd:59`, `cooling_model.gd:13`, `carbon_model.gd:9-11`). Six kinds receive progress; the other 34 building kinds receive nothing beyond the progress bar.
- Candidate moving groups are exported and validated (`tests/candidate_asset_test.gd:80-82`) but never posed: the preview harness calls `configure()` only, never `create()`, so every candidate is photographed in its rest pose (finding from the tooling scan).
- Timing budget: recipes are 8 baseline work-hours (28,800 game seconds) or 1 hour (casting, cooling). Since the speed change of 2026-09-18 a game hour is 6 real seconds at 1× and 1.2 s at the 5× maximum (before it was 3 s at 1× and 0.3 s at 10×), so an 8-hour cycle is 48 s at 1× and a 1-hour cycle is 6 s. With 16 phases: 3.0 s per phase at 1× and 0.6 s at 5× for the 8-hour recipes; 0.375 s at 1× and 0.075 s (four to five frames) at 5× for the 1-hour recipes. Sixteen phases read well for 8-hour recipes at every speed, with four times the old worst-case margin; 1-hour recipes still need fewer phases and a busy-loop fallback at 5×.

## 1.2 Terminology: sprite sheet → phase sheet

Project Rebirth is a 3D game with LOD meshes, so a sprite sheet is not a texture atlas here. The equivalent artefacts are:

| 2D term | Rebirth equivalent | Where it lives |
| --- | --- | --- |
| Frame | A **phase**: a named key pose of the module's moving groups at a progress value | `animation.keys[]` in the module spec (proposed) |
| Sprite sheet | A **phase sheet**: the 16 process phases plus 4 state frames rendered from the game camera as a 5×4 contact sheet | `phase-sheet.png` written by `tools/asset-preview --phases` (proposed) |
| Flipbook | Mesh-swap frames (`Flame_frame_N`) for effects that cannot be posed: flames, arcs, splashes | `scripts/campfire_model.gd` pattern, generalised |
| Idle/active cels | **State frames**: idle, blocked, construction, disabled | `animation.states[]` |

## 1.3 The standard: 16 phases + 4 states = 20 frames

Adopt the following as the definition of "animation-ready":

1. **Moving groups are exported as pivot-local empties** with `_near/_medium/_far` children (already the contract, `docs/asset-workflow/blender.md:116`). Every group named in the spec's `moving_groups` must exist (already tested).
2. **The spec declares an `animation` block** (schema in 1.4): a driver, a phase count (default 16; allowed 10, 12, 16, 20), an ordered list of keyed poses per group, continuous loops (rotors, belts), effect visibility windows, and the four state frames.
3. **One generic Godot driver** samples the block; no per-module GDScript is needed for ordinary modules. Existing scripts (`casting_model.gd`, `cooling_model.gd`, `carbon_model.gd`, `process_chamber_model.gd`, `ventilation_model.gd`) become data or thin overrides.
4. **The preview harness renders the phase sheet** for every candidate and installed module, and the candidate test samples every phase for bounds and determinism.
5. **A module counts as animation-ready** when its phase sheet is approved, not when its groups exist.

Phase count guidance:

| Recipe duration | Phases | Why |
| --- | --- | --- |
| ≥ 8 work-hours (most modules) | 16 | 3.0 s per phase at 1×; still 0.6 s at the 5× maximum |
| 1–4 hours (casting, cooling, transfers) | 10–12 | keeps each phase at 0.5 s or more at 1× and 0.1 s or more at 5× |
| Continuous (wheel, shafts, generator, turbines, compressors, conveyors) | loops only, plus 4 states | phase is a saved accumulator, as `power_phase` today |
| Construction | continuous reveal (1.7) | one shader parameter, no authored phases |

## 1.4 Spec schema: the `animation` block

Add to each entry in `tools/candidates/<family>.json` and, on promotion, to `data/catalog/buildings.json`. Full example in `templates/module-spec-v2.example.json`.

```json
"animation": {
  "driver": "recipe_progress",
  "phases": 16,
  "rest_pose": "P00",
  "keys": [
    {"phase": 0,  "name": "charge lock open",  "groups": {"ChargeGate": {"pos": [0, 0.9, 0]}}},
    {"phase": 3,  "name": "charge lowered",    "groups": {"ChargeGate": {"pos": [0, 0, 0]}}},
    {"phase": 9,  "name": "tilt to tap",       "groups": {"Tilt": {"rot_deg": [0, 0, 20]}}},
    {"phase": 12, "name": "pour",              "groups": {"Tilt": {"rot_deg": [0, 0, 20]}}, "effects": ["PourStream"]},
    {"phase": 15, "name": "upright",           "groups": {"Tilt": {"rot_deg": [0, 0, 0]}}}
  ],
  "loops": [
    {"group": "DriveRotor", "axis": "x", "turns_per_cycle": 8, "only_when": "active"}
  ],
  "effects": [
    {"node": "PourStream", "kind": "visible"},
    {"node": "HotBath", "kind": "emissive", "from_phase": 4, "to_phase": 13}
  ],
  "states": {
    "idle": "P00",
    "blocked": "hold",
    "disabled": "P00",
    "construction": "reveal"
  },
  "fast_forward": {"above_speed": 5, "mode": "busy_loop"}
}
```

Semantics:

- `driver`: `recipe_progress` (default), `power_phase` (continuous machines), `construction_progress`, `airflow`, or `none`.
- `keys`: sparse; the driver interpolates linearly between the nearest keys for each group, per channel (`pos`, `rot_deg`, `scale`). Unlisted groups hold their previous key. Phase indices are integers in `[0, phases)`; the driver samples `p = recipe_progress`, `frame = floor(p·phases)`, `t = frac(p·phases)`, exactly as `casting_model.gd:16-17` does today.
- `loops`: continuous rotation or translation proportional to progress or to the saved phase accumulator; never wall-clock.
- `effects`: visibility or material windows (emissive energy ramps, shader `phase` uniforms as `cooling_spray.gdshader` uses).
- `states`: what to show when not progressing. `hold` means keep the pose at the last sampled progress (the casting rule: blocked work retains its pose and closes the stream).
- `fast_forward`: above the given speed multiplier, show a busy loop (loops and emissives only) instead of stepping through poses that would last under 0.1 s.

## 1.5 Godot side: one driver, one state field

**`scripts/module_pose_model.gd` (new).** Attached by every factory when the catalog entry has an `animation` block. Caches group nodes by name once, exits safely if a group is missing (the `casting_model.gd:65` guard), exposes `sync(progress, state, phase_accumulator, speed)` and a pure `sample(progress) -> Dictionary` for tests and the phase sheet. It replaces the six `sync_*` branches in `scripts/world_view.gd:506-558` with one call. The per-module scripts stay only where behaviour cannot be expressed as keys (the casting crane's derived yaw/reach); those override `sample()`.

**Phase state on the snapshot.** Add `b.stats.phase_state` (`idle | active | blocked | disabled | construction`) set by `scripts/world_state.gd` where the status strings are authored (`world_state.gd:961-1021`), so views stop parsing English. Keep `status` for the inspector.

**Fast-forward smoothing.** Presentation may lag the authoritative progress by at most one phase and catch up at a capped rate, so 5× (the maximum) still shows each phase for a minimum of one physics frame; it never advances production and resets on batch change or load. This addresses `docs/asset-workflow/examples/casting.md:48` ("high simulation speed can skip intermediate phases") without breaking the no-local-clock rule.

**Effects channel.** Standardise three effect kinds, all already present in some form:

| Effect | Mechanism | Precedent |
| --- | --- | --- |
| Hot / cold surfaces | material `emission_energy_multiplier` window | `cooling_model.gd:46-49` |
| Streams, sprays, belts, froth | `ShaderMaterial` `phase` uniform | `cooling_spray.gdshader`, `wheel_froth.gdshader` |
| Flames, arcs, splashes | mesh-swap flipbook `Flip_<name>_frame_N`, real time, screen-notifier gated | `campfire_model.gd` |

Particles remain out of scope until a draw budget is set (`tests/cooling_asset_test.gd:66` asserts their absence today). Smoke and steam plumes are the one effect class with no representation; a 4-frame flipbook of alpha-tested planes at the stack mouth is the cheapest credible option and needs an explicit budget decision.

## 1.6 Blender side

- Builders keep authoring rest pose geometry with `moving(b, group, pivot, fn)`. Add `poses` metadata to the builder so the same key table drives both the Blender review renders and Godot: `export_candidate(..., animation=SPEC['animation'])` writes it into `<id>_metrics.json`, and `review_render.py --phases` poses the groups from the same keys before rendering.
- Move `forming_builder.py:933-943 sweep_group()` into `candidate_kit.py` and run it for every key pose automatically: bounds, clearance from named static parts, and port markers must hold at all 16 phases (the casting example already required this by hand).
- Keep `export_animations=False`. The only reason to export clips is skinned characters, which this pipeline does not produce.

## 1.7 Construction as a free 20-frame sequence

`construction_progress` reaches the view (`scripts/world_state.gd:171`) but only moves a billboard. Replace the fixed scaffold with a **reveal**: the finished LOD mesh rendered through a `construction_reveal.gdshader` that discards fragments above `reveal_height = ground + progress × building_height`, plus the existing scaffold and crates. One shader parameter gives continuous, per-building construction with no authored frames, works for every kind including candidates, and can be captured as a 4-frame row on the phase sheet (25/50/75/100%).

## 1.8 Review artefact: the phase sheet

Extend `tools/asset-preview` (`compose_sheet()` at `tools/asset-preview:146-170`) with `--phases`: for each module, `tests/asset_preview_capture.gd` mounts the model through its factory's `create()` (not `configure()`), calls `ModulePoseModel.sample(p)` for `p = (k+0.5)/phases`, captures from the sw camera, then the four state frames, and writes `phase-sheet.png` (5×4 tiles, 640×360 each) beside `review-sheet.png`. The adversarial reviewer inspects it under lens 3 (`REVIEWER.md`). This is the sprite sheet the owner asked for, generated rather than painted.

## 1.9 Tests

- `tests/candidate_asset_test.gd`: for every phase and state, transformed vertices stay inside footprint and height and clear declared static parts; every `groups` name in `keys` exists in `moving_groups`; every `effects` node exists; `sample()` is deterministic and monotonic in phase index.
- `tests/module_pose_test.gd` (new): given a snapshot with `progress` and `phase_state`, the driver produces the expected pose; blocked holds; load restores the same pose from saved `progress`/`batches`; fast-forward smoothing never exceeds one phase of lag at 1× and never runs backwards.
- Render tests pin `motion_time` for terrain shaders already (`tests/landscape_render_test.gd:56-58`); add a `--phase N` argument so screenshots are reproducible.

## 1.10 Phase library: 16-phase scripts per archetype

Author phases from these scripts so families move consistently. Numbers are phase indices.

| Archetype | Modules | Phases |
| --- | --- | --- |
| **Batch furnace** | kiln, oven, coking furnace, burner G1, heat source | 0 door open · 1–2 charge in · 3 door closed · 4–7 emissive ramp (ember/hot glass) · 8–10 peak + stack shimmer effect · 11–13 cool-down ramp · 14 door open · 15 output on apron |
| **Tilting vessel** | process chamber G2–G4, converter | 0 upright, cover seated · 1–2 CoverLift · 3 charge chute/gate · 4–8 blow (loops: fan, lance ram) · 9–11 Tilt to tap angle · 12 PourStream visible · 13–14 Tilt back · 15 CoverLift down |
| **Press / forming** | casting mould, rolling mill, drawing & extrusion, presses | 0 feed on entry table · 1–3 stock advances (HotStock translate) · 4–6 ram/roll engage · 7–9 stroke · 10–12 release + eject · 13–15 exit table advances; rolls loop throughout |
| **Vessel with condenser** | retort G1–G3, still, boiler | 0 charge hatch open · 1–2 hatch closed · 3–8 heat ramp (cradle ember) · 9–13 output-side emissive/flow effect on the outlet · 14–15 hatch open, drain cock |
| **Rotary machine** | wheel, shafts, generators, turbines, compressors, ventilation | loops only (rotor, pinion, governor spindle, gauge needles); states: stopped = loops frozen, blocked = loops frozen + amber beacon; no phases |
| **Line machine** | cooling conveyor, assembly G2–G4, conveyors | 0 item at inlet · 1–14 item translates along the line with station actions keyed at 4, 8, 12 · 15 item at outlet; belt shader loops |
| **Hand-worked** | workshop, pump, digsite, medical station | 0–15 alternating tool strokes on 2–3 props (grinder wheel, pump lever, windlass) keyed every 2 phases; worker limb animation already covers the settler |

Per-module phase tables for the installed and built modules belong in each module's design doc (section 5, "Mechanism and circuits") under a new heading "Phases"; the template in `templates/phase-sheet-template.md` gives the layout.

## 1.11 Order of work

1. Add `phase_state` to the snapshot and the `animation` block to the spec schema and `data_schema.gd`; write `module_pose_model.gd`; port `casting_model.gd` to data as the proof (its 12 poses become 12 keys) and keep its test green.
2. Add `--phases` to `asset-preview` and phase sampling to `candidate_asset_test.gd`; move `sweep_group` into the kit.
3. Author phases for the installed process modules that have groups but no staged sequence: cooling, carbon source, ventilation, process chamber (lid + hot bath); then the built candidates that already export groups: process chambers G2–G4 (Tilt, PourStream, CoverLift), rolling mills, drawing & extrusion, steam engine, turbines, hydro turbines.
4. Add groups to the static modules that have none (kiln door, oven door and peel, boiler fire door and gauges, furnace lift and bell, retort hatch and stopper, coking furnace lids, workshop tools, pump lever, digsite windlass). Each is one builder change plus a phase table.
5. Construction reveal shader.
6. Effects: stack plumes decision, arc flipbook for the electric lance, pour stream for the chambers.
