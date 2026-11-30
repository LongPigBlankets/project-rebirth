# Water pumps — rebuild and grade progression

Status: owner approved all three tall-v2 concepts for Blender modelling, explicitly including the recorded pipe and ladder corrections. New staged sources, GLBs and Blender renders are in progress. Final installation remains a separate step.

## Current height revision — supersedes the low v1 envelopes below

Owner feedback: “the three have the right elements but need to be taller. The module should be at least 10 tiles/10m tall so a column or tall well would work better”. Use **at least 10 m of world-space height** as the current interpretation; horizontal game tiles are 2 m, so ten horizontal tiles would instead be 20 m. Keep the 4×4 m plot and the elements of each original concept, reorganising them into functional towers rather than extending an empty vent. Human-operated controls and collection points remain at ground level, with a continuous route to elevated service positions.

The original prompts, images, request receipts and contract snapshot remain historical v1 records. The low G1 height and G2/G3 height limits below are superseded design assumptions, not acceptance limits for the requested tall revision. Revised visual approval is required before modelling. Shared candidate contracts and runtime adapters must be updated deliberately when implementing the approved tower designs.

## Fixed gameplay and asset boundaries

G1's actual runtime ID is **`pump`**, not `pump_g1`. It occupies 2×2 tiles (4×4 m), has two worker slots, no visible network ports, produces four units of water after eight work-hours, and places output at the existing entrance for physical hauling. Its trough is decorative, not an inventory buffer. Preserve construction cost, current placement/source-accounting behavior, save ID, entrance rotation and worker assignment. Legacy near-water-only descriptions and tests do not fully describe the current source modes. The current hydrology code already supports explicit river/groundwater modes; visual rebuilding must not rewrite those rules.

G2 (`pump_g2`, TL3) and G3 (`pump_g3`, TL5) are unbuilt designs, each 2×2 tiles, with the same east-facing `water_out` at tile [1,1], height 0.65 m. The derived standard port and fitting back will come from the shared contract helper. G2 reaches a buried aquifer; G3 collects atmospheric moisture. Neither asset adds new processing recipes, production rates, pollution cleanup, virtual electricity connectors or inventory capacity by itself.

## Original v1 plan — G1 substantial craft-quality rebuild within TL1

Keep the low human-operated scale: height below 1.65 m and initial budgets 5,000/2,000/800 triangles. Replace the rudimentary square-box arrangement with a deliberately built timber pump: bored round barrel, pegged support frame, a real pivot cross-shaft, paired rocking levers connected through a tail yoke to the piston rod, removable head and lift-out check-valve service cover. The enclosed wet end has a suction/foot valve and piston valve; its timber intake disappears below the base without inventing an external port or a visible river reaching across the plot.

The two north operating grips stay at 1.08 m and 65 mm diameter, with room for two adult operators. Proposed barrel centre is x=0,z=+0.25; levers run from a cross-yoke near z=+0.25,y=1.55 through a pegged fulcrum near z=−0.40 to grips at z=−1.65,y=1.08, x≈±0.55. Link points must be collinear with the actual lever and pivot; do not repeat the old decorative linkage. The open discharge chute leads south to a separately supported, stave-built collecting trough, with an obvious bucket/collection approach and low timber step. Provide rounded grip ends, worn contact edges, restrained grain, joints and pegs instead of more unrelated props.

Use unpainted shared timber, rope where mechanically needed, and opaque residual water. TL1 requires zero paint and zero visible accent share. The old pale blue finish and three-material expectation are legacy implementation details; they do not override current TL1 style. Any hidden valve seals must not become decorative exterior accent bands. No brass, electrical cabinet, metal motor, industrial gauges or masonry foundation.

## Original v1 plan — G2 vertical-turbine groundwater pump

Follow the authoritative buried-bowl mechanism, not a surface centrifugal pump pretending to suck from a deep aquifer. Tentative machine centres: bore/discharge head around (−0.45,−0.45) in X/Z; independently leg-supported air vessel in the north-east quadrant; low east delivery route to the fixed outlet; south draw-off tap and clear west/south service apron. Exact pipe tangent/nozzle geometry and equipment clearances will be drawn before modelling.

The bowl stages and lower column are below ground and need not be invented as above-ground process vessels. The line shaft, thrust-bearing motor and discharge head share one vertical axis. Show the guarded coupling/adjusting mechanism, not a freely reachable operating handwheel on a running motor. Ground controls, gauge, charging/drain controls and tap should be reachable at roughly 1.0–1.5 m. The air vessel has a trapped gas cushion, real feet, pressure-main branch and separate relief discharge; do not open-vent it. The capped sounding tube belongs to the bore and does not become a pressure-vessel vent. A high relief valve is inspection-only, not represented as a control reachable from the apron.

TL3 character: dark cast/forged iron and appropriate steel, concrete well-head slab, restrained civic limewashed motor bonnet, cleated black motor cable and purposeful brass instruments. No polished modern stainless package or teal status lights. Full hydraulic and cable routes must meet real nozzles with straight tangents and supported elbows, leaving the south collection route clear.

## Original v1 plan — G3 atmospheric collector with separated circuits

Keep the authoritative desiccant-assisted architecture. The visible rotor provides the new identity; it is not a water-treatment filter or a generic tank farm. Tentative layout: rotor/process casing in the north-west; closed regeneration duct across the north; compact refrigeration rack on the east; low condensate receiver and delivery set in the south-east; public draw-off and cabinet on the south-west apron. Preserve the 4×4 m plot and 4.8 m height limit.

Trace four distinct circuits:

1. Ambient process air → filter/louvre → adsorption sector → process fan → high dry-air cowl.
2. Closed regeneration air → heater → rotor regeneration sector → cooled evaporator chamber → regeneration fan → heater.
3. Refrigerant → compressor → heat-rejecting condenser → receiver/drier → expansion valve → evaporator → compressor.
4. Condensate pan → gravity-fed low receiver → delivery pump → mineral cartridge → UV barrel → fixed outlet and draw-off tap.

The last route is a proposed correction to the old low-pan/cartridge/UV-to-higher-vented-tank wording. Water must not climb passively. The receiver is below the pan outlet; the delivery pump supplies the pressure through polishing housings. No claim of extra game processing, quality grade, consumable use or tank inventory is introduced. Independent review will settle elevations and whether the existing product tank can serve this receiver role before geometry.

TL5 character: casing grey and appropriate satin steel, restrained civic limewash on the tall discharge cowl/upper rotor housing, teal status strip, a purposeful inspection/sight window and compact cable trunk. Keep condenser hot-air rejection away from the intake. The tall stack is process dry-air exhaust, never refrigerant or regeneration moisture exhaust. Service panels and cartridge withdrawal space must be reachable without climbing on piping.

## Implementation and checks

Use a new scoped `tools/blender/water_pump_builder.py` and `tools/candidates/water_pump.json`; leave the legacy `pump_builder.py` intact. Candidate IDs are `pump`, `pump_g2`, `pump_g3`, with `retort` used for isolated shared-material previews. The coordinator owns shared ladder registration, material-family allowlists and any later catalog/factory adapter.

Do not register a broken family before its ladder and scoped brief corrections are coordinated. Keep strict material/coverage, budget, port, legibility and ≥20% adjacent silhouette checks. Early views must show complete assets and 1.75–1.84 m review-only operator proxies at G1 grips, public taps and service controls. Measure actual operator, pipe and access envelopes before final renders, then use normal full-family Blender/Godot staging and source provenance.

For G1 installation, update legacy visual tests to the new approved material/LOD architecture only as a deliberate adapter change. Preserve production, water accounting, hauling, workforce, construction and placement regression tests. Do not weaken candidate thresholds. G2/G3 operational gameplay and pipe-network behavior are separate work; report this explicitly.

Next gate: review and dry-run the separate tall-v2 revision prompts, then agree the additional paid edit count and quality. Geometry waits for revised concept approval. No builder/spec registration or live asset change has been made.

## Primary engineering references used during preparation

- [Xylem vertical turbine pump installation manual](https://www.xylem.com/siteassets/brand/bell-amp-gossett/resources/manual/vtp2006-iom.pdf): head, column, lineshaft and submerged bowl arrangement.
- [Xylem vertical pumps](https://www.xylem.com/siteassets/vertical-market-brochures/xb045_xylem_vertical_pumps_sm.pdf): open/enclosed lineshaft options and the distinction between surface driver and submerged wet end.
- [Watergen technology](https://watergen.com/technology/): atmospheric moisture collection and product-water polishing/mineralisation context. It is not evidence that a Watergen product uses the proposed desiccant rotor. The rotor/regeneration architecture comes from the project brief and requires the independent circuit review recorded alongside these prompts.

All coordinates in the concept briefs are proposed art layout dimensions, not equipment capacity, pressure ratings or fabricated performance guarantees.

## Generated concept batch

Owner approved exactly three medium-quality 1536×1024 requests. All three completed through the locked wrapper, with no retries or extra variants. Images and request records: `.asset-image/water-pumps-2026-11-08/concepts/g1-v1.png` through `g3-v1.png`. See `concept-batch.json` for hashes, usage and visual-review notes. Owner requested a height revision before concept approval. G1 image lever arrangement differs from the technical brief and must not be copied literally.
