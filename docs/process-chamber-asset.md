# Industrial Process Chamber

Default visual replacement, 2026-09-12. The approved heavy steel-shell concept is
implemented in Blender and Godot; the former brick chamber is retained for rollback.

## Model and exhaust

- Curved blue-gray steel shell, stiffeners, curved bolted inspection panels,
  replaceable refractory lining and insulated hinged lid.
- Ground-level geared lid control, separate tap control and charge-skip winch.
- West: brick-only arched heat channel, matching the Heat Source's .64 m bore
  radius and 1 m spring height. North: .13 m diameter powder inlet with .19 m
  coupling. East: round air duct transitioning to the existing ventilation flange.
- South: refractory molten runner to the unchanged Casting Mould connection.
- Separate fixed upper-chamber exhaust, with a continuous side takeoff, open
  vertical bore, joint collars, brace and reachable damper linkage. It is not the
  air inlet. The outlet is at local (2.05, 3.91, -2.05).
- Exhaust is built in and needs no external connection. This is explained in the
  building inspector. No new exhaust-network requirement or pollution calculation
  was added, and the Ventilation module's existing exhaust is unchanged.

The chamber remains stationary; only its lid changes pose. Cold idle opens the lid
17 degrees; processing or stored Molten Steel closes it. Hot bath/tap/runner meshes
are hidden when cold or unavailable. Presentation updates from the existing world
snapshot, with no per-frame model script. Poses are discrete, not a timed loading
animation. The charge winch/skip and hand controls are static visual machinery.

## Files

- Runtime: `assets/buildings/steelworks/chamber/process_chamber_industrial.glb`
- Editable Blender source and metrics: `art_source/steelworks/chamber/`
- Reproducible builder: `tools/blender/process_chamber_builder.py`
- Runtime state: `scripts/process_chamber_model.gd`
- Integration: `scripts/steel_factory.gd`, `scripts/world_view.gd`,
  `scripts/industrial_view.gd`
- Dedicated regression: `tests/process_chamber_asset_test.gd`

Builder reuses the project geometry kit and bakes the new blue-shell and refractory
materials with Cycles. The .blend packs its texture images. The GLB embeds them;
Godot extracts the normal project import PNGs. Existing brick/iron maps are rebound
to shared texture resources by SteelFactory to avoid duplicate live texture use.
No new image generation was used for this implementation.

## Performance and compatibility

| LOD | Total triangles, including lid and hot parts | Opaque surfaces |
| --- | ---: | ---: |
| Near, under 40 m | 11,864 | 9 |
| Medium, 40–100 m | 6,496 | 9 |
| Far, 100 m onward | 3,952 | 9 |

Cold state hides the hot surface (8 instead of 9 surfaces). Meshes and materials
are shared across instances. Texture filtering retains mipmaps and anisotropy.
No added lights, transparent effects or particles. LOD ranges have zero hysteresis
margins to avoid existing cold-start visibility gaps. These are asset budgets and
render checks, not a claim of measured FPS or GPU temperature improvement.

The 10 x 10 m footprint, height under 4 m (including raised lid), catalogue port
coordinates, rotations, staffing, construction costs/time and steel recipes are
unchanged. The old wide carbon inlet and its temporary adapter are not layered
over the replacement; the new model has its own native round inlet.

Session-only rollback: `-- --process-chamber-legacy`. This restores the old chamber
and its carbon adapter when the current Carbon Source is used. Use both
`--process-chamber-legacy --carbon-source-legacy` for both original models. No save
migration, new research or rebuild of saved buildings is required; reload the game
to pick up the replacement asset.

## Review and verification

Final runs: chamber asset 161 checks; shared steel asset 375; carbon asset 152;
steel production 30; construction 204; actual chamber renderer 42; connected
compound renderer 24; legacy rollback 384. All passed with zero failures.

Local visual review corrected radial UV stretching on the lid/rim, replaced square
pipe holes with fitted bores, aligned the heat opening to its vault, and connected
the lid's lifting arm to a geared hinge axle. No independent reviewer score claimed.

Tests cover all-assembly budgets, shared geometry, mipmaps, cold/open and hot/closed
states, clear exhaust bore and powder mouth, all four rotations, construction,
compound mating anchors, port feedback, single-worker steel production and rollback.
Final logs and actual Godot screenshots are staged in
`/Users/crisu/Documents/ChatGPT/Project Rebirth/chamber-build/`.

This is industrially inspired game art, not an engineering-certified furnace.
It borrows the shell/lining/maintenance architecture of real melting equipment;
it does not add induction heating or electrical power requirements to the game.
