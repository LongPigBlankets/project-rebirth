# G5/G6 compact build layout — independent pregeometry review

2026-11-13 · batch_design_review. Units metres, Godot coordinates: X east, Y up, Z south. This is a proposed reserved-volume layout, conditional on actual saved-mesh validation; it is not a claim that absent geometry is collision-free.

## Blocking layout defects found and corrections sent

1. G6 main casing centered X=-0.35 with length2.2 ends at X=.75. The initial exciter envelope X1.40..2.30 leaves an unexplained .65m gap and consumes the east bypass. Put its .9m body at X.80..1.70, with a short sealed collar from main end .75. Keep shaft continuous and enclosed.
2. Initial G6 cabinet centerX2.1/width.9 projects to2.55, inside the proposed east path. Use cabinet X[.90,1.80],Z[-2.60,-2.00], east-facing controls, stance(2.30,0,-2.30).
3. East gantry supports atX2.25 would occupy the east passage. Move that portal toX1.95, its two posts atZ±1.00, post width≤.16 and footplate≤.24; largest east extent2.07 stays outside passageX[2.15,2.95]. West portalX−2.25,Z±1.00 clears the central shaft. Bracing must stay within the reserved portal envelopes, above operator headroom where it crosses access.
4. Legacy full plinth rectangles cannot be treated as groundY0 beneath the east route. Use separate support pads/strips and a casing clearance pocket. No unmodelled step over a .35/.45m concrete slab. Reconcile authoritative support/deck fields with the selected layout before modelling.

## Proposed G6 zones and route

- Main body X[-1.45,.75],Z±.95,axisY1.05; shell bottom.10. Pocket floorY.05. Supported foot ribs must actually meet side pads without a soleplate filling the pocket.
- Exciter bodyX[.80,1.70],axisY1.05,R.40; sealed connecting collar at main end. Actual body upper/lower envelopes follow this radius rather than the old approximate placement prose.
- South unobstructed aisle X[-1.50,1.50],Z[1.20,2.00],floorY.45. Floor extends at leastZ[1.16,2.04] to carry rails/toeplates outside the .8m clear band. Terminal chamber endsZ≤1.10. Keep low pipework beneath the floor and clear of stairs.
- Three treads occupyX[1.50,2.40], centeredZ1.60, with .30m goings and tops .45/.30/.15 decreasing eastward. The highest tread joins the deck continuously. Supported tread seats/stringers, grounded lower rail posts and an unobstructed .8m exit must be actual meshes.
- East ground passageX[2.15,2.95]. Start south/east of stairs atX2.65, walk north atX2.55 after clearing their extent, then approach cabinet at(2.30,0,-2.30). No exciter support, cabinet, gantry foot, pipe or door sweep may occupy this passage. The stair may occupy the southwest corner of the passage; the route around its east end must remain body-clear.
- Cooler bank centeredX−.55,Z−1.85, footprint1.8×.7 givesX[-1.45,.35],Z[-2.20,-1.50]. Two shrouded ambient-air fans; service/control faces north, standingZ−2.60. Keep a supported closed water circuit to the internal exchanger. Rotor/stator air recirculates inside the casing, separate from radiator air.
- CabinetX[.90,1.80],Z[-2.60,-2.00],height3.0, controls facingeast at reachableY. The northeast route reaches it without crossing rotating machinery or climbing the south platform.
- Gantry supportstationsX−2.25/1.95,portalpostsZ±1.0. Beam followsshaftaxisZ0,top≤4.2. A short end overhang may preserve the nominal4.8m beam, provided all hardware remains inplot. Beam handles covers/exciter components only. Keep westpost/beamend neutral charcoal; yellow stays at least1m inboard of west dock.

## Proposed G5 zones and route

- Main body centeredX−.35,length1.6 givesX[-1.15,.45],R.75,axisY1.05,shellbottom.30; pocketfloorY.25. Encoder/endcover remains small and enclosed on east end; no exciter pod.
- Single-fan cooler centeredX0,Z1.65,footprint.9×.6; accessible control/level target toward ground stanceZ2.40. Expansion vessel/pump and their pipework must remain outside that stance and its approach. Preserve south service access without forcing the operator between hot/cooling equipment and a rail.
- North service deckX[-1.50,.60],Z[-1.85,-1.05],topY.35. Two equal.175m rises/.30m goings occupyX[.60,1.20] at its east end. Actual floor should extend beyond the clear route to support toeplates/rails without narrowing it. Gate opens clear of its receiving/turning space.
- Converter centerX1.35,Z−2.30,footprint.8×.6,grounded height2.8 with beacon≤3.4. East-facing control approach around(2.30,0,-2.30), reached around the deck's east end. Use contained trunking routed outside the human path; no edge cable/extra port.
- Individual pads and casing pocket preserve the fixed low shaft axis. Do not copy the concept's high pedestal or elongated casing.

## Saved-geometry acceptance proof

At each near/medium/far LOD, reopen the saved source and refresh transforms before testing. Verify full 6×6 bounds, west centered mechanical inletY1.05, maximum heights3.4/4.2, correct casing/pod dimensions, enclosed continuous shafts, aligned bearing/endshield bores, guard coverage through to the docking face and no yellow encroachment. The generator/electrical/coolant contracts gain no physical edge port.

Use an actual .50m-wide/.30m-deep human body and head envelope, foot-support samples and swept turns/step transitions along every stated route. Test doors, parked gates, rails, toeplates, pipework, beam posts and feet as obstacles. Verify each riser/going, floor join, rail opening and load path by actual mesh contacts. Ground may be assumed only where no raised slab/pad occupies the stance. Controls, filling points and normal service handles require reachable unobstructed positions; do not certify full maintenance extraction.

Trace actual jacket/exchanger→radiator→pump→return connections, expansion vessel connection, sealed penetrations, normal nozzle directions, supported bends and distinct internal-air/ambient-air paths. Verify supported internal bus ducts and G6 stationary exciter-field wiring/rotating rectifier topology without exposed decorative live conductors. Confirm intended moving groups and their pivots at all LODs; do not invent simulated operational behaviour.

Final images must show compact bodies, distinct G5 converter versus G6 exciter/beam silhouette, moderated red, charcoal access and clear yellow edges. Strict material shares/terrain contrast and runtime ladder criteria are measured later, not inferred from this layout.

## First source / v1 render review — corrections required

Read the initial complete `generator_advanced_builder.py` and inspected G6 SW and G5 NE v1 renders. Compact body proportions and distinct cabinet/gantry silhouettes are substantially better aligned with the written design than the raster concepts. This is not a closure: the following concrete source defects were relayed as one repair batch.

1. Main rotor starts at X0−.05 while the input shaft ends X0−.10: a50mm disconnected axial gap. Extend a real shaft overlap through the input seal.
2. Input bearing pedestals topY.84 intersect the continuous guard shell atY.77–.80. Split guards at bearing stations with bearing-filled end apertures/support relief, preserving closed coverage.
3. Radiator bottomY.31 stands154mm above pad+sole topY.156. Add real supporting feet. Pump volute bottomY.14 is4mm above soleY.136, with motor clearance34mm; add mounting feet.
4. Stair treads float above sloping stringers. Add real seats/brackets contacting tread undersides and stringers at every step; retain usable foot surfaces.
5. Expansion vessel tee terminates at the pump motor center instead of a hydraulic suction/volute node. Reroute into the actual suction-side pipe or volute.
6. G6 field trunk atX1.35,Y.65,Z−1.30→−2.00 passes through the expansion vessel and does not reach the exciter housing. Route above vessel then descend in clear space and terminate normally at an actual stationary exciter-field nozzle.
7. Gantry crosshead topY3.85 is10mm below beam underside3.86. Add contacting seats. Trolley wheel depth atZ±.10 lies wholly outside the flangeZ±.07. Move wheel contact patches onto the flange, set their lowest point on its top, and connect wheel hangers to the trolley frame.
8. G6 .80m gross deck width loses clearance to the toeplate; usable width is.7625m, and stair rails give.765m. Enlarge floor/treads and move edge hardware outside an explicit .80m clear strip.

Source measurements above are geometric deductions, not claims of a completed saved-mesh BVH/contact audit. The corrected saved source and final images still need review. The v1 metallic deck glare is a material issue already acknowledged by the coordinator, who is applying a matte charcoal access finish.
