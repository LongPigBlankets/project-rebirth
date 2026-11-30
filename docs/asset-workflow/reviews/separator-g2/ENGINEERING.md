# Separator G2 · TL3 · Pulsating jig

G2 replaces G1's hand-worked baskets with a fixed-screen, air-pulsated twin-cell jig. It retains the 8×6m plot and the exact five endpoint identities and positions. Its maximum permitted height rises from 4.6m to 6.6m. G1 is now TL1–2 without a concrete pad; G2 uses the existing shared industrial concrete raft.

## Mechanism and engineering adaptations

The north feed elevator lifts material into a trestle-supported hopper. A downward feed chute deposits material over the first screen. Two connected water cells share a rear side-air chamber. A local blower supplies low-pressure air to a rotary valve, which alternates supply and venting. The under-wall water connection provides the U-shaped water path. Front openings expose the fixed screens and copper float controls; curved rear hoods have formed sheet thickness, hinges and handles.

Heavy material passes into two hutches, through mechanically controlled gates, then into a powered drag collector and the reject elevator. Its head discharges into a steep metal chute to the concentrate dock. The lighter stream passes the end weir and drain screen to the tailings dock. This is an ore configuration: a coal recipe needs a designed two-stream routing variant. The original brief's single flap cannot swap two independent streams by itself, so this asset does not falsely claim that capability.

Both east dock centres are at 0.8m and spaced 0.9m, matching the connector-area grid and G1. Old prose showing one at 1.4m is superseded. Port markers are individually named but remain associated with the shared bank in the scoped JSON.

The original brief mixes recessed sumps with a higher settling-cone rim while claiming gravity-only drainage. This build uses a visible low receiver and small transfer pump feeding an above-ground cone. Overflow then descends to the south wastewater port. Water transport between buildings remains piped. Sludge draw is a manually serviced valve; no automatic sludge-handling claim is made.

The operating deck is 1.8m high with eight stair treads, instead of the old 2.8m rise and nine treads. The control board, mechanical float linkages and water controls are reachable from the deck. All lift towers have drive brackets, supporting frames and inspection access. This is a visual engineering interpretation rather than a fully dimensioned production-machine design.

## Finishes and source

Shared satin steel, grey sheet, dark alloy, brass gauges, copper floats and clean muted metallurgy-blue enamel. The established fine-concrete material is unchanged. No new image generation, textures or custom brick finish. New geometry has UV and Weathering channels. The shared open-chute, hopper, pipe-bore and surface primitives live in `tools/blender/separation_shapes.py`; editable Blender and runtime GLB retain the main mechanism groups.

The first structural checks caught water-header/frame collisions and an outlet envelope issue. The first visual review then caught the header crossing the slime cone. The header was routed clear, the cone was added to its targeted checks, hood thickness and functional access details were added, and platform grating was tightened.

## Acceptance and limits

All three LODs are checked against the 8×6×6.6m envelope, UV/Weathering requirements and selected pipe-to-frame, stair, hood and cone clearances. Intended bored vessel junctions are excluded from those collision pairs. Godot verifies the exported groups, all markers in four rotations and endpoint equality with G1; the review includes same-scale G1/G2 isometrics, reverse, detail, cutaway and LOD captures. Actual triangles, material surfaces, visible draw-call delta and scene frame samples are recorded in REVIEW.md. Scene samples include vsync and are not isolated GPU measurements.

Static rest pose only. Named air-valve, float and elevator groups do not prove operating animation or swept-motion clearance. No gameplay installation, coal-routing variant or process-column slot form is included. This is author review, not an independent agent review. Token telemetry is unavailable and recorded as null.

## Primary references

- [Air-chamber jig patent CN213792168U](https://patents.google.com/patent/CN213792168U/en): describes side and under-screen air chamber variants using a U-shaped water-pulsation principle.
- [MBE Coal & Mineral Technology, BATAC jigs](https://www.mbecoalandmineral.in/batacjig.php): distinguishes later underpulsated systems from traditional Baum designs. G2 uses the side-chamber visual specified in its brief.

The exact compact layout, receiver pump and two outlet chutes are adaptations to the game contract, not a copy of either reference machine.
