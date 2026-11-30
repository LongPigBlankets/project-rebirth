# Filtration G4 — TL5 membrane skid

This is a standalone appearance candidate. G3 v8 was approved by the owner before this build. The editable Blender file, three-LOD GLB, scoped JSON and source hashes accompany the review. There is no game integration or working animation in this pass.

## Mechanism and sources

The pressure-driven membrane separates feed into permeate and liquid concentrate. The [DuPont RO overview](https://www.dupont.com/water/technologies/reverse-osmosis-ro.html) supports that distinction. The [FilmTec technical manual](https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/RO-NF-FilmTec-Manual-45-D01504-en.pdf) informs separate treatment and cleaning circuits, pretreatment needs and removable pressure-vessel elements. These are mechanism references, not a dimensional certification of this stylised machine.

Eighteen composite vessels are arranged in three tiers of six. Each tier operates in parallel, with tier concentrate feeding the next tier. All eighteen permeate takeoffs collect separately. Feed/reject branches sit on opposite sides of each vessel and at different heights to prevent accidental cross-connections. Upper-tier permeate drops use deeper planes than lower ones.

The energy recovery unit follows the common-shaft turbine/pump arrangement described by [Energy Recovery](https://energyrecovery.com/turbochargers/). Separate booster and turbine wet ends share a short guarded shaft. This replaces the brief's long cross-module jackshaft. Concentrate passes through the turbine and throttling valve into a break tank, then leaves through the upper east connection. It never returns to pump suction.

Cartridge prefilters are only one treatment stage. This asset does not imply that arbitrary raw black water can feed RO directly, that one membrane tolerates every catalogue chemical, or that RO alone guarantees ultrapure water. Those require recipe-specific treatment and quality logic.

## Spatial dispositions

- Retain 6×6m and the 8m envelope. Vessels retain the brief's 0.22m diameter and 1.2m length, six on 0.75m centres at 2, 3 and 4m.
- Prefilters move below the rack, between the vessel centre lines, to avoid the west stair. Drain valves, cartridge-lid vents and the differential gauge remain visible.
- The north gallery is widened to 1.55m. Twelve stair treads replace the brief's seven excessive risers. The 2.45m deck serves the upper two tiers; the bottom tier is reached from below. A platform at 4.4m would sit above the top cap and was omitted.
- Each north bay has a hinged safety gate. Element-pull checks use the maintenance configuration with gate leaves open/removed; jambs and other fixed geometry remain obstacles. Opening is not animated. Production rest pose shows gates closed. Personnel access and gate procedures are not safety-certified.
- Each cap has a clear 1.3m straight withdrawal prism. Capsule/tag hardware and its own handle are not obstacles. Entire curved-pipe bounding boxes are not treated as solid geometry; shortlisted obstructions receive mesh intersection tests.
- Cleaning tank, dosing cabinet, pump and lined bund move south-west to leave north service access clear. The separate isolated supply and return are maintenance circuits, not active product recirculation. A dedicated support portal carries the high return.
- The sample/vent mast is outside the north withdrawal corridor. Its low CIP vent is atmospheric and separate from pressurised process lines.

## Connection contract and upgrade limitation

The authoritative scoped JSON retains `filtrate_area`; only the derived render/validation view expands it to endpoints. Shared pipe-area slot 1 yields `(3,0.65,0)` for permeate and slot 4 yields `(3,1.25,0)` for concentrate. West feed remains `(-3,0.65,0)`. The explicit slots resolve ambiguous upper/lower prose in the original brief and preserve the existing physical permeate location.

The permeate ID becomes `filtrate_area__filtrate_out`, and the new reject is `filtrate_area__brine_out`. Future integration must migrate the old filtrate identity and warn/block an upgrade with a south cake chute attached. G4 retires that solid output, as the brief requires. Appearance approval will not constitute permission to silently break a player's connections. No new brine good or gameplay upgrade handler is implemented here.

## Materials and acceptance

Reuse chemistry-green clean enamel, satin and working steel, dark iron, sheet-metal cabinets, safety yellow and the shared fine-concrete raft. The pressure-vessel shells get a labelled nonmetallic white composite finish; they must not inherit concrete grain. Teal is confined to instruments and status accents. The green band spans the rack header rather than covering vessels.

Fixed pre-build budgets: 220,000 / 135,000 / 85,000 triangles for near/medium/far, at most 90 surfaces each. The review reports actual counts and Godot draw-call delta. Frame samples include scene/vsync and are not isolated GPU timings. Bounds, UV/weathering presence, selected pipe/structure intersections, guard-post support, vessel/takeoff counts, element-pull prisms and four-way port rotations are checked. These scoped checks do not claim exhaustive collision proof, worker navigation, membrane throughput, hydraulic losses or animated maintenance clearance. Visual review remains required.
