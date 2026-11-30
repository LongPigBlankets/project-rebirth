# Separator G3 · TL4 · Dense-medium cyclone

Standalone fixed-ore configuration on the same 8×6m plot and five edge connections as G1/G2. The height envelope increases to 8.4m. The owner explicitly prefers understated connections, with a future blue input/orange output player overlay. No glow is baked into this model.

## Process

The feed elevator lifts solids above the desliming sieve. Its oversize falls into a conditioning hopper, then descends to the correct-medium/mixing receiver. A slurry pump feeds the tilted cyclone. The dense fraction leaves the apex to the rear drain-and-rinse screen; the lighter fraction leaves the vortex finder to the front screen. Each terminates in its own east product chute. This is ore routing: the sinks are concentrate. Coal routing is a separate future variant, not a single decorative flap claiming to interchange two streams.

Each screen has separately collected drain and rinse sections. Correct medium drains to its receiver, while dilute medium goes to a separate receiver and pump. The raised wet magnetic drum recovers magnetite to a small densifier; a return pump sends it back to the correct-medium receiver. Drum effluent falls to the slime thickener, whose overflow runs to the fixed wastewater dock. The hand-charge hopper and inclined screw represent magnetite makeup. No additional external media port or magnetite recipe/inventory implementation is implied.

Fresh water supplies the high sieve and both rinse bars. Spray tips are modelled but particle spray and medium flow are not simulated. The thickener sludge draw is a service valve, not an implemented automatic solids-return circuit.

## Corrections to the legacy brief

- The brief had an elevator/sieve below the mixing box it was meant to feed. The elevator now discharges above the sieve and conditioning hopper.
- A pump-fed cyclone circuit replaces the nominal constant-head claim within this compact tower. No cyclone operating pressure or throughput is inferred from the visual height.
- Correct/dilute receivers are above ground rather than unmodelled underground pits. Upward transfer legs have explicit pumps.
- Both final dock centres remain at 0.8m with 0.9m lateral spacing, as required by the shared connector bank. The old 1.4m product-dock prose is superseded.
- Fixed ladders with two service landings fit within the plot. This is an industrial visual access layout, not a certification of complete maintenance access or lifting procedures.

The first visual review identified support columns passing through the vibrating decks and a recovery pipe crossing the front service area. Columns were moved outside the decks, cyclone pipes moved outside the revised frame, and the recovery line put in a sleeved route under the slab so it does not obstruct the cabinet approach. Hopper rim hangers and feed-pipe supports were added. Targeted clearance checks now include tall support columns against the screen geometry and the recovery pipe against the magnetic drum.

## Materials, source and validation

Reuses the shared concrete texture, satin steel, dark alloy, grey sheet, polished working metal, clean metallurgy-blue enamel, yellow guards/rails and black cables. No new texture generation. Curved vessels are smooth, thick-walled meshes; the cyclone is tilted as one assembly so its rings and lid share its axis. Designed nozzles have bores. Source Blender files retain separate editable assemblies; runtime exports include near/medium/far geometry and named connector markers.

Checks cover LOD bounds, UV/Weathering presence, selected pipe/frame/ladder/cabinet/drum intersections and tall-column/deck interference. They do not constitute an exhaustive all-pairs or swept-motion proof. Godot checks the imported GLB, named groups and all five endpoints under four rotations, including equality with G2. Same-scale G1/G2/G3 views, reverse, details, cutaway and LOD renders are provided. Triangle counts, surfaces, visible draw calls and scene frame samples are recorded; the samples include vsync and are not isolated GPU timings.

Static rest pose only. Elevator, screens, magnetic drum and pumps are not yet animated. No gameplay integration, media-consumption rules, coal route switching or process-column slot form is included. Author review only; no child agents. Unavailable token telemetry is null.

## Primary references

- [Multotec: dense-medium recovery circuit](https://www.multotec.com/public/uploads/files/media_files/file_89a6663e3c2393f5078c948123ee1432.pdf): pump-fed cyclone arrangement with desliming, separate drain/rinse recovery and magnetic separation.
- [Bond Equipment: dense-medium separation plants](https://www.bondquip.com/densemediumseparationplants): separate sinks/floats screens with slurry pumps, densifiers, magnetic separators and control equipment.

The compact tower arrangement is an interpretation for the game footprint, not a replica of either source plant.
