# Carbon Source — installed grinder model

Update: the new [Process Chamber](process-chamber-asset.md) includes a native round
powder inlet. The adapter documented below is now only used with the legacy chamber.

The default `carbon_feeder` now uses the approved rounded hopper, inclined manual
loading screw, enclosed grinder and narrow round powder screw feeder. Its 6×6m
footprint, catalogue ports, recipes, costs, buffer and staffing are unchanged.

## Runtime and source

- Runtime GLBs: `assets/buildings/steelworks/carbon/carbon_grinder.glb` and
  `carbon_chamber_adapter.glb` in the same directory.
- Editable Blender files and triangle metrics: `art_source/steelworks/carbon/`.
- Rebuild script: `tools/blender/carbon_builder.py`. Run Blender in background mode
  with `--python <script> -- --kind carbon_feeder --output <dir> --project <repo>`.
  Uses existing steel-builder helpers, ventilation curved-geometry helpers and the
  Carbon and Capital sprite kit; no Blender MCP was available for this build.
- `scripts/steel_factory.gd` chooses the new model; it adds the adapter only to the
  legacy chamber, which lacks its own round inlet.
- `scripts/carbon_model.gd` animates the controls from published recipe progress,
  called by the existing `world_view.gd` snapshot update. No per-frame timer.

## Mechanical interpretation

The loader handwheel has a shaft and supported reduction housing at the lower
end of the inclined screw. A transfer hood encloses the upper end and discharges
down into the hopper. The hopper neck feeds the grinder; an offset throat drops
powder into the delivery barrel clear of the rear drive bearing. The right drive
has counter-rotating gears and a distribution housing for the grinder/feed screw.

The output barrel is 0.13m outside diameter, with a 0.19m round coupling and a
recessed terminal flight. It is a short enclosed mechanical screw feeder, not a
pneumatic injector. No powder jet, loose Carbon pile, smoke or new gas supply was
added. The connection remains at 1.2m above ground and meets a new circular
adapter in the chamber's existing rectangular inlet. The legacy chamber housing
is retained; this is not a redesign of its interior or validated furnace engineering.

For one worker, the first 20% of the existing production cycle animates loading,
then grinding; two workers animate both controls. This is presentation only,
not an extra work requirement or new simulation phase. Blocked production stops
the animation. Existing perimeter worker slots remain; no exact-hand-contact IK
or new worker path between the controls was introduced.

## Performance

| LOD | Range | Carbon Source triangles | Chamber adapter triangles |
| --- | --- | ---: | ---: |
| Near | 0–40m | 13,796 | 448 |
| Medium | 40–100m | 4,788 | 256 |
| Far | 100m+ | 2,704 | 128 |

Eight opaque surfaces per Carbon Source including both moving controls and the
pinion, versus five in the legacy static model. The adapter adds one chamber
surface; the combined near chamber remains below 16,000 triangles. Geometry is
shared across instances. Exact renderer-managed LOD boundaries, retained mipmaps,
anisotropic filtering, no new lights or particle emitters. Carbon metal and brick
bind to existing ventilation/heat texture resources to share texture memory.
The GLBs retain embedded bakes for portable authoring. No FPS/thermal benchmark
was performed; increased near geometry and surfaces are an explicit art trade-off.

## Verification

All passing:

- Dedicated Carbon asset checks: 158.
- Carbon renderer checks: 41.
- Chamber renderer checks: 35.
- Connected compound and port feedback: 24.
- One-worker steel production integration: 30.
- Construction: 204.
- Shared steel assets: 384; legacy rollback variant: 396.

Checks include whole-assembly budgets and bounds, shared meshes/maps, mipmaps,
an open narrow powder coupling, preserved port height/rotations, animation during
loading/grinding/blocked states, construction completion, cold-start LOD boundaries,
adapter visibility and finished haulable Steel. Headless macOS runs emit a system
CA lookup warning after passing; rendered runs have no script errors.

Review corrections: hopper legs now contact the shell; the right brace no longer
crosses the gears; mill feet and neck meet the casing; the cramped upper pipe bend
became a discharge hood. The initial snapshot `progress` name collision was fixed
by using the established recipe-progress query. No independent review score claimed.

Actual Godot screenshots and logs:
`/Users/crisu/Documents/ChatGPT/Project Rebirth/carbon-build/previews/`.
`carbon_feeder-afternoon.png` shows both controls at 15:00 using game Balanced
lighting; front/back include an unscaled settler. `compound-carbon-connection.png`
shows the mated pipe. Concept history is in the adjacent `carbon-dream/` workspace
folder. The build reuses the earlier imagegen-authored metal texture; no new image
generation was used for this implementation.

Session-only rollback: launch with `-- --carbon-source-legacy`. This restores the
original Carbon Source and removes the chamber adapter. Original assets, approved
Heat Source and Ventilation models are retained unchanged. No save migration required.
