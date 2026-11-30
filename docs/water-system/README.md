# Surface water, sediment and game integration

See [current gameplay delivery and controls](GAME_COMPLETION.md) for dams, direct-mounted turbines, pump sources and pollution.

A conservative water-and-sediment model with an interactive Godot test map and a bounded integration into the actual settlement river. New games enable the dynamic river corridor; older saves retain their fixed river unless enabled through the new **River water** panel. Launch from the repository root:

```sh
./tools/water-lab
# Override the engine when needed:
./tools/water-lab --godot /path/to/godot
```

The scene is `scenes/water_lab.tscn`. Choose Test river, Branching river or Rain lake. Pause/speed controls, rain rate, dam crest, bank breach, ground editing, flow arrows, inspection and save/load are available. Right-drag orbits; the wheel zooms. A crest is separate from an intake or discharge connection elevation. The lab's terrain tools represent player earthworks/damage for testing; they do not introduce canal transport buildings.

## Scenarios

- **Test river:** an 80 × 112 m catchment on 2 m cells. The bed descends at 3°, with a 12 m bottom, rocky banks and a low floodplain beyond the east levee. Water enters at the upper boundary and exits at the lower boundary. A test dam blocks only the river width. Low banks and open ends can flood or bypass naturally. Breaching the marked bank opens a route into formerly dry terrain.
- **Branching river:** one inlet divides into two symmetric downhill arms. Either arm can be obstructed independently. Lowering the island creates a route between them. A separate numerical test covers two tributaries merging into one downstream reach.
- **Rain lake:** a closed depression with an initial small lake. Rain falls over the whole catchment, runs downslope and accumulates. There is no river source or hidden lake drain. Breaching the bank creates a descending escape route and an explicit boundary outlet. Rain defaults to 60 mm/hour, adjustable to 0–120; use fast-forward to observe accumulation.

All map terrain, water quantities, rates and edits are in metres, seconds and cubic metres. The test source represents the upstream watershed, not water created by an internal building. Saved tests use their own `user://water-lab-v1.json`; this test save remains separate from settlement saves. The game persists its own river state inside its settlement save.

## Model and invariants

`scripts/water/surface_water.gd` owns bed elevation, depth and conserved cell volume. Each shared face computes a single signed Manning-style discharge from the **water-surface slope**, with the higher of both beds and any barrier crest as its sill. A dry bank cannot be climbed before upstream water reaches it. Raised upstream water can legitimately back up over a rising bed: forcing flow to follow bed slope alone would break reservoirs and diversion.

Updates use fixed 0.2 s macro steps with CFL substeps. Local face acceleration and semi-implicit Manning friction replace the old per-face equalisation rate cap. Simultaneous conservative donor limits prevent negative volume. Signed flow is restricted to the current hydraulic gradient in this approximation. Face transfers cancel in the global budget. Rain and sources add measured volume; boundary discharge and pump/drinking withdrawals remove measured volume. Direct turbine flow is an internal transfer and does not change the total. There is no arbitrary maximum-depth clamp that destroys floodwater. Raising ground displaces its retained water upwards; lowering it creates storage without creating water. Subsequent steps redistribute the water. Terrain changes never depend on a pre-painted river mask.

`advance()` carries unprocessed time when the per-frame budget is exhausted. Saved state includes terrain edits, barrier crests, source/outlet settings, rain, stored water, time/backlog and cumulative accounting. Full-precision JSON minimises round-trip error; resumes are checked to 1e-12 m. Invalid saves are rejected rather than repaired by changing water quantities. This is a separate versioned simulation record, not yet a settlement schema migration.

`scripts/water/water_lab_view.gd` reads the same bed, surface and discharge fields. Surface elevation and flow arrows are simulated, while ripples/whitewater are decorative. Rain films darken soil; surfaces render from 2.5 cm depth; the flooded-ground query uses 10 cm. These are rendering/navigation thresholds and never remove water. Mesh refresh is throttled to roughly 7 Hz; terrain geometry changes only after an edit. Shared shaders keep the test scene to a few mesh surfaces.

## Validation

```sh
godot --headless --path . --script tests/water/surface_water_test.gd
godot --path . --script tests/water/water_lab_capture.gd
python3 tools/package_water_review.py
```

The tests cover lake-at-rest equilibrium, dry/wet fronts, downhill transfer, backwater, volume conservation, nonnegative depths, all 1–10 m crests, overtopping/removal, side bypass, symmetric branching, confluence, breached banks, rainfall, outlets, invalid edits/saves, continuation and retained fast-forward backlog. The capture harness verifies the real lab save/load functions and renders ten actual simulation states; a separate harness renders the operating wheel and controls in the main game. `validation.json`, the test log and review metrics record the measured results. The review page is a captured comparison; live interaction runs in Godot.

## Sediment and turbulence

`water_quality.gd` stores suspended and settled/loose sediment mass in kilograms. Suspended mass moves with the exact donor-limited water face transfers. External inflows have explicit concentrations and accounted sediment input; outlets remove their share of suspended mass. A configurable fine-particle settling velocity deposits sediment in calmer water. Current speed and local velocity shear can resuspend the finite loose-bed stock. A wet, operating machine adds a radial mixing source, with decay after it stops; it cannot invent sediment. A clear-water rotor therefore produces disturbed water without sediment haze.

Concentration is displayed in mg/L (not calibrated NTU). Natural sediment is visually hidden below 150 mg/L, fades in smoothly up to 750 mg/L, and is capped at a 12% blend into a similar green water tone plus a small roughness increase. These are adjustable art thresholds, not measured optical thresholds. A separate generic industrial pollutant field now drives a distinct olive/grey tint; natural sediment stays separate. The appearance study adds separate wastewater and red-mud colour/load comparisons; simultaneous species and chemistry remain future work. Sediment still transports and settles below the visibility threshold; foam follows the bounded mixing field independently. The shader interpolates that field so plumes do not have hard cell-shaped colour boundaries. Mixing is an indicative local shear/stirring model, not resolved eddies or a momentum solver. The test lab includes an outlet mixing toggle. The game demonstrations include the actual operating wheel and direct dam-mounted G2/G3 turbines.

## Simple game integration

The dynamic region is tiles X 16–35, Z 0–99 (40 × 200 m), covering the existing river. It preserves the camp, bridge and building layout, using a gentle bed fall of 0.10 m over 200 m; the separate test reach remains at 3°. The fixed water plane and ground are masked only inside this region. A simulation-driven mesh replaces them there. Shoreline geometry is still visibly based on the 2 m grid.

Use **River water** on the game toolbar to focus the river, adjust rain or lower/raise an unoccupied bank cell by 0.5 m. Edits cannot move building foundations or occupied settler cells. These are first-pass terrain controls rather than priced construction jobs. Wet/dry changes update existing navigation, drinking banks and the placement mask. Water-wheel placement checks its dry foundations separately from its submerged wheel strip, and its animation receives the simulated level/direction. Dynamic wheel output follows kinetic flow; direct dam-mounted turbine output follows delivered flow and head. Legacy fixed rivers retain their former behaviour.

Water uses physical/display seconds: one water second per real second at 1×, with the same pause/speed factor as the game. The settlement calendar advances 600 game seconds in that interval. This explicit conversion avoids attempting 3,000 water steps per frame and does not discard pending time. Rain rates therefore apply to the physical water clock, not the accelerated calendar. Hydraulic energy is integrated over physical seconds. Pump goods use catalogue litres and explicit cubic-metre withdrawals.

WorldState owns the water object; render snapshots contain detached array copies. Saves include water, sediment, flow display, bank edits and pending time. Invalid hydraulic records reject the load atomically. Legacy saves are not silently regenerated. The main game’s existing pond and out-of-domain river remain legacy water in this bounded pass.

Validation receipts and measured step/mesh costs are recorded in `validation.json`. Two older tests (`simulation_boundary_test` and `river_water_test`) also fail on unchanged HEAD; baseline logs are retained. They are not reported as passing.

## Limits and next integration

This is a bounded local-inertial approximation with downhill flux restriction, not a full shallow-water momentum solver. It supports pooling, rainfall/runoff, overtopping and rerouting, but does not claim accurate inertial jets, hydraulic jumps, water hammer or dam-break waves. Analytic steady-discharge checks cover multiple spacings and timesteps; transient validation and larger-world profiling remain needed.

The first game pass now includes structural half-face dams, direct turbine transfer/power, pump and drinking withdrawal, finite groundwater parcels and a generic pollutant field. General routed pipes are deliberately deferred. Flooded cells block travel, but flooded-building consequences and rescue/swimming remain unfinished. No Mountain Dam-scale or whole-map performance claim is made. There is no automatic geometric bank erosion, groundwater recharge, infiltration, evaporation, snow, caves or multi-layer water. Sediment exchanges do not deform terrain.

The 10 m ordinary-river limit must be addressed by terrain and overflow/site policy, not by deleting water. Before replacing the main map, establish explicit boundary catchments and preserve legacy saves. Keep the current art and hydraulic connection contracts while integrating these simulation states with them.

See [game completion audit](GAME_COMPLETION.md) for the checked implementation gaps and ordered acceptance milestones.

## Appearance study

See [APPEARANCE.md](APPEARANCE.md) for the shared shoreline, reflection and depth renderer, physical obstacle fixtures and imaginary pollution outlets. Run `./tools/water-lab --appearance`.
