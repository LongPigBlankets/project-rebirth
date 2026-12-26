# Early power buildings

Four independently authored Blender assets, catalogued and integrated into the existing simulation. No changes to saved settlements or existing production rates.

## First-pass balance

These quantities, costs and unlock placement are provisional design defaults; the request specified the conversions and buildings, not their rates.

| Building | Unlock | Construction | Operation |
| --- | --- | --- | --- |
| Coking Furnace | Basic Furnace | 15 Bricks, 48h / 2 builders | 3 Charcoal **or** 3 Coal G1 → 1 Coal G2 per 8 work-hours. 1 operator. |
| Water Wheel | Workshop | 20 Wood, 5 Bricks, 5 Iron; 48h / 2 builders | 10 kW mechanical power, no operators. |
| Shaft: Straight (`piston_chamber`) | Workshop | 5 Bricks, 5 Wood, 10 Iron; 48h / 2 builders | West + east shaft, no operators. |
| Shaft: Corner (`shaft_corner`) | Workshop | 5 Bricks, 5 Wood, 12 Iron; 48h / 2 builders | West + south bevel gearbox, no operators. |
| Shaft: Tee (`shaft_tee`) | Workshop | 5 Bricks, 5 Wood, 14 Iron; 48h / 2 builders | West + east + south bevel gearbox, no operators. |
| Shaft: Cross (`shaft_cross`) | Workshop | 5 Bricks, 5 Wood, 16 Iron; 48h / 2 builders | All four sides, bevel gearbox, no operators. |
| Rudimentary Magnetic Generator | Steelmaking | 10 Bricks, 10 Iron, 5 Parts; 48h / 2 builders | Up to 10 kW mechanical → 8 kW electric, no operators. |

All four appear under Production. Coking has two dropdown recipes, not a combined input recipe. Coal G1 inputs have an explicit maximum grade of 1, so the furnace cannot recycle its own G2 output. G2 remains the existing abstract coal tier (the earlier Lignite grade label is preserved). Coking here is a gameplay grade upgrade, not a chemistry model of charcoal becoming lignite.

The former Rudimentary Electric Turbine is now the **Rudimentary Magnetic Generator**, retaining `electric_turbine` and `generate_electricity` IDs for existing saves. The engineering revision has two 12-pole magnet rotors around one nine-coil, three-phase coreless stator. Its shaft is coaxial with both bearings and the mechanical inlet; no offset gearbox or artificial animation speed-up remains. See [generator engineering review](generator-engineering-review.md) for the 3 mm mechanical clearances, insulated wiring, cutaway convention and unresolved engineering calculations. This is a shaft-driven generator, not a steam turbine. The 10kW → 8kW gameplay balance, costs, research and 1.05m edge connectors are unchanged. A directly attached Water Wheel still works for backward compatibility.

Real-world distinction: a generator converts mechanical motion to electricity through electromagnetic induction; a turbine is one possible mechanical driver. [EIA: magnets and electricity](https://www.eia.gov/energyexplained/electricity/magnets-and-electricity.php). This model is a readable gameplay abstraction, not a dimensioned electrical engineering design.

## Mechanical network

The water wheel occupies 3×3 tiles. Its western one-tile strip must be in connected river water, while the two eastern columns stay on land. Rotation rotates both these rules and the outlet. Enclosed pond water cannot drive it. Flowing-water topology is flood-filled from the map's north/south boundaries when navigation/module topology rebuilds, not each simulation tick.

The wheel is an overhung undershot wheel: 2.95 m to the paddle tips, axle at the standard 1.05 m shaft height driving the east coupling directly, so roughly its lowest 30% runs below the −0.12 m river surface. Nothing stands in the water; a brick bank pier and two land bearings carry the axle. The factory adds a foam patch and crossed spray sheets (`shaders/wheel_froth.gdshader`): churn where the paddles bite and lift out, lighter bubbles under the wheel and a wake downstream. Foam and spray advance with the saved wheel phase and disappear when the wheel stops. `world_view` compares each wheel's rotation with the river direction (the river runs toward +Z), so the bottom paddles always travel with the current and the wake trails downstream; the froth sits on the river plane whatever the bank's walking height.

Standard mechanical connections meet at 1.05m above the building origin, on the middle tile of a footprint side. The Water Wheel's outlet faces east and the generator's inlet faces west before rotation. Existing green port flashes confirm correct adjacency.

The four shaft pieces (formerly the single Piston Chamber, whose save ID the straight piece keeps) route that power. Their ports use the `shaft` kind: a shaft end pairs with an inlet, an outlet or another shaft end, so power can travel either way and rotation alone gives every layout — two straight orientations, four corners, four tees and one cross. Old saves keep their buildings; the default "Piston Chamber" name migrates to "Shaft: Straight" while custom names stay.

Power settles per connected shaft network, independently of building array order and safe around loops. All running wheels on a network add up. Generators share the result in proportion to what each can take (10 kW each), so a tee never duplicates power and one wheel feeding two generators gives each 5 kW. Shaft pieces have no throughput cap of their own; the worst shaft piece's condition limits the whole network (a 50% piece halves what the wheels deliver). Paused, disabled, damaged, unfinished or research-locked pieces break the network at that point, and a one-sided stale link cannot bridge two networks. The inspector reports what the generators use and how many shaft ends are unconnected. The shared `piston_transfer` recipe is kept for research gating and the recipe row; its quantity is no longer a cap.

Mechanical power and electricity are catalogued energy goods, measured in canonical MWh; the inspector displays instantaneous kW. Recipes describe hourly throughput, and do not invent stackable mechanical energy. Neither good can be carried. The first pass had no electrical consumers, batteries or grid. Since then electric carts, heated housing and the grade 1 Ventilation's motor (5 kW, December 2026) draw on electricity. Carts and housing take it from the settlement's pool, wherever it was generated. The Ventilation takes it only by cable, over Power Poles (`power-lines.md`), and is served before the pool. There are still no batteries. Generated electricity is reported and dissipated, not added to communal storage. The output port is a connection contract for future consumers, not a claim that existing machines are now electrified. The rolling goods ledger records unused generation as produced and dissipated/consumed, keeping net stock zero. The inspector also retains lifetime MWh generated.

## Assets and performance

Source: `tools/blender/power_builder.py` for the Coking Furnace and Water Wheel; **`tools/blender/magnetic_generator_builder.py` for the current generator**; **`tools/blender/shaft_builder.py` for all four shaft pieces** (`./tools/asset-build shafts`). `power_builder.py` still contains the retired Piston Chamber crank-and-crosshead layout for reference only. The latter reuses the former's geometry/export helpers but replaces its generator layout. Editable collections: `art_source/power/*.blend`; runtime GLBs: `assets/buildings/power/`. Generator stator/rotor remain separate articulated groups at all three LODs. No extra lights, particles or textures were added for the redesign; distinct ferrite, machined steel, copper, cable insulation and ceramic materials make the roles readable.

| Asset | Near triangles | Medium | Far | Near draw surfaces |
| --- | ---: | ---: | ---: | ---: |
| Coking Furnace | 5,552 | 2,640 | 1,944 | 4 |
| Water Wheel | 3,568 | 1,680 | 1,168 | 6 |
| Shaft: Straight (existing piston_chamber ID) | 1,836 | 588 | 396 | 3 |
| Shaft: Corner | 2,748 | 892 | 532 | 4 |
| Shaft: Tee | 3,492 | 1,188 | 692 | 4 |
| Shaft: Cross | 4,280 | 1,560 | 912 | 5 |
| Magnetic Generator (existing electric_turbine ID) | 7,840 | 4,324 | 3,416 | 11 |

Totals include every articulated mesh, not just the static housing. Renderer-managed ranges are 0–40m, 40–100m, 100m+. Opaque surfaces use existing shared mipmapped brick, timber, steel and refractory textures. Godot extracts portable GLB textures on import, but runtime material overrides bind the existing shared maps. No extra live lights, physics bodies or particle emitters are introduced. Wheel, gearing, crank, crosshead, connecting rod and generator animation use saved simulation phase rather than independent wall-clock timers. Moving parts remain present in all three LODs.

## Verification

`tests/power_buildings_test.gd`: catalog registration, real G2 production, grade limits, dropdown switching, shoreline rotation, pond/dry rejection, network rates, disconnect/pause/damage/construction, null fields, save/load, shared textures, mipmaps, port rotation and articulated geometry bounds at multiple phases.

`tests/power_render_test.gd`: four-model Godot review sheet and a genuinely placed wheel–piston–generator riverbank chain, including the building inspector. Outputs go to `/private/tmp/rebirth-power/`. The test uses only temporary in-memory world state and does not overwrite user saves.

Existing recipe-row and steel-integration regressions also run. The focused numeric assertions use approximate equality for JSON-round-tripped floats.

Generator redesign: `tests/magnetic_generator_test.gd` checks the existing IDs, fixed copper coils versus moving magnets, opposing pole layout, clearances, direct-drive animation, standard dock height, Piston Chamber feed, missing-power feedback and persistence of a working chain on the real river layout. `tests/magnetic_generator_render_test.gd` captures the assembled asset alongside an exploded potting cutaway; `tests/magnetic_generator_game_render_test.gd` verifies 10kW from the piston and 8kW electricity while capturing the real riverbank chain and inspector.

2026-09-14 engineering revision verification: 388 power-building, 33 focused generator and 87 recipe-row checks passed (508 total). Actual-game capture confirmed a running 10kW piston feed and 8kW generator output. Blender also checked actual magnet and winding coordinates. These are game/geometry tests, not electrical output certification. Previous files are retained in the staging pass's backups; player saves are unchanged.

### Water wheel

Build with `./tools/asset-build water_wheel`. `tests/power_buildings_test.gd` allows geometry below ground only for the wheel rotor inside the wet strip, and checks the froth sheets, that a stopped wheel does not froth, and that the bottom paddles move downstream for both river directions. `tests/water_wheel_render_test.gd` places a wheel and generator on the real riverbank and captures twelve froth frames, the stopped wheel and a strategy view to `/private/tmp/rebirth-water-wheel/`. The previous raised wheel with waterside posts and two-stage gear case is backed up under `waterwheel-froth-pass/backups` in the staging workspace.

### Shaft pieces

Each shaft piece is a 6 × 6 m brick bed shaped like its connections (bar, L, T, plus). Every arm runs exactly along X or Z with a split pedestal bearing and a bolted half-coupling whose face sits on the footprint edge at 1.05 m. Corner, tee and cross use a closed cast-iron bevel gearbox with bolted blank covers on unconnected sides; the straight piece has a half-round sheet guard. Shafts and couplings are pivot-local groups: `DriveRotor` turns about X, `BranchSouthRotor` follows it about Z and `BranchNorthRotor` reverses, as mitre gears meshing on either side of the drive gear would. The builder asserts exact edge reach on connected sides, closed sides, height under 1.8 m and rotor swept radius before export.

Verification: `tests/shaft_network_test.gd` (195 checks) covers two-way port polarity, every rotation of all four pieces, corner turns both ways, tee split and merge, cross, worn-piece limits, loops, order independence, save/load and the old-name migration. `tests/power_buildings_test.gd` (609 checks) now includes the four shaft models' LOD budgets, shared materials, port anchors in all rotations, swept bounds and bevel rotation sense. `tests/shaft_render_test.gd` captures the four pieces and a real riverbank network (wheel → tee → generator, tee → corner → generator, 4 kW each) to `/private/tmp/rebirth-shafts/`. Previous Piston Chamber files are backed up under `shaft-transmission-pass/backups` in the staging workspace.

### Reinforced generator frame

The subsequent visual pass deepens the fixed wheel housing from 0.46 m to 0.96 m. Eight 0.10 m-wide ribs connect both faces through full-depth outer webs, with central relief around the rotor/stator stack. The 3 mm electrical assembly clearances are unchanged. A curved cream saddle follows the rim and is held by steel cheek straps. Larger terminal bushings and a two-piece cable cleat on triangulated brackets support the outgoing wires at the junction-box edge; no transformer functionality is implied.

All winding geometry remains editable in the Blender source and visible in the inspection cutaway. Conductors hidden inside opaque potting are omitted from the runtime GLB, reducing near geometry from 9,612 to 7,840 triangles despite the stronger frame. Runtime copper now depicts exposed stationary terminal contacts. Three LODs and 11 draw surfaces remain. `tests/generator_robust_render_test.gd` shows two assembled views. Blender validates rib depth and internal relief; 388 power-building and 33 focused generator checks were rerun and passed. The previous model is backed up in `generator-robustness-pass/backups` in the staging workspace.
