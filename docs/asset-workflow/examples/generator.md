# Worked example: magnetic generator

## What was made

The visible Rudimentary Magnetic Generator keeps the legacy building/file ID `electric_turbine`. It depicts a hydro-driven dual-rotor, coreless-stator permanent-magnet alternator, not a steam turbine or motor. Read `tools/blender/magnetic_generator_builder.py`, `scripts/power_factory.gd`, `scripts/power_model.gd` and `docs/generator-engineering-review.md`.

## Modelling from the mechanism

1. Establish a single 1.05 m shaft centreline through both bearings and the mechanical input. Removing a fictitious offset gearbox made the drive path coherent.
2. `annulus()` builds hollow circular rims and discs from inner/outer rings. The two rotor back-iron discs carry twelve alternating poles each; inward-facing corresponding poles are opposite.
3. `stator()` creates one fixed potted winding assembly between the discs. Nine representative continuous spirals have separate start/finish leads, grouped into three series strings and a star connection. The model shows three AC terminals, not positive/negative DC contacts.
4. The explicit geometry contract is a 15 mm stator plus 3 mm clearance on each side: magnet faces are 21 mm apart. `geometry_checks()` measures transformed magnet/conductor vertices rather than trusting constants alone. It also checks 24 magnets and the strengthened fixed-frame ribs.
5. A deep stationary guard frame has wide ribs and full-depth outer bridges while preserving clearance around the active parts. The cream top saddle follows and clamps the stationary rim; it does not clamp a spinning rotor. Cable glands and a two-piece insulated cleat on triangulated brackets support the outgoing leads.

These dimensions explain the visual construction only. The represented winding turns, magnet material and 10 kW mechanical → 8 kW electrical recipe are not a validated electrical design or rating. The earlier engineering-review document records the reference basis and missing physical calculations.

## Moving versus stationary

`moving(b, 'GeneratorRotor', (0, 1.05, 0), rotor)` tags the shaft, hubs, both magnet discs and couplings as one moving assembly. The stator, guard, mounts and cable/terminal hardware remain static. The exporter joins each group separately per LOD and converts rotor geometry to pivot-local coordinates.

The game calls `sync_power(saved_phase)`. `GeneratorRotor.rotation.x = phase`; there is no invented internal 4:1 gearing. The phase is owned by simulation state, so the visual does not need to run an independent time source or manufacture electricity.

## Exploded review is not the gameplay model

`export_review()` derives `generator_exploded_review.glb` from the same near geometry, removes the visual guard, displaces the discs by 0.6 m and exposes winding detail through the potting. This inspection copy must **never replace** `electric_turbine.glb` in the game factory. The operational gap is millimetres, not the large gap shown in the cutaway.

`potted_detail()` excludes hidden conductors from the runtime export while preserving them in the editable source/review. That is an important performance technique: keep explanatory engineering detail in the source, not inside an opaque object on the GPU.

## Rebuild and verify

```sh
./tools/asset-build generator --output .asset-image/builds/generator-v1 --execute
```

Use `magnetic_generator_builder.py`, **not** the older `power_builder.py` turbine design. Runtime target: `assets/buildings/power/electric_turbine.glb`; source/metrics: `art_source/power/`. Keep the engineering JSON and exploded review separately for inspection. The runtime has two groups across three LODs: installed totals **7,840 / 4,324 / 3,416 triangles**, 11 surfaces per complete LOD. Mechanical input is west `(-3, 1.05, 0)` and electricity output east `(3, 1.05, 0)`.

After promotion/import:

```sh
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/magnetic_generator_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --script res://tests/generator_robust_render_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --script res://tests/magnetic_generator_game_render_test.gd
```

Reinforced preview: `/private/tmp/rebirth-generator-robustness/generator-reinforced.png`. Check fixed stator versus rotating discs, unobstructed rotor sweep, cable continuity, bearing alignment, preserved connector positions and all LODs. The real-map test covers the water-wheel/transmission/generator chain; visual spin alone does not demonstrate power production.

**Reuse this pattern for:** shaft-powered devices, flywheels and rotary equipment with distinct fixed/moving parts, plus cutaway-only engineering detail.
