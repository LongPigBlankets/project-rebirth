# Separator G1 · TL1–2 · Engineering review

A standalone, manually operated two-cell mineral jig. Timber frame, dark riveted iron tubs, brass water fittings and the established shared brick and stone finishes. Owner revision: remove the concrete raft. Isolated stone footings support the frame and a stone floor supports the settling box. The plot is 8×6m with a 4.6m height limit. This is an ore/heavy-concentrate arrangement; a coal variant would need its product routing reconsidered.

## Process and layout

The north feed dock supplies a hand bucket elevator. A covered chain drive connects its platform-height crank to the head axle. Lifted feed drops into a manually driven screw distributor over two gated wooden hoppers. Separate hand levers and clevis links support the jig baskets; dense fine particles pass through the ragging and screen into the hutch. Hutch water enters through bored wall openings. Lighter material leaves through the upper overflow pipes.

The original brief placed the hutch outlet below its downstream products. The new frame raises the cells so both fractions can descend to the east draining decks. Each cell discharges independently over the appropriate screen, avoiding coincident pipe branches or blind solid junctions. Two steep timber chutes then descend to the fixed bank: concentrate at (4,0.8,-0.45)m and tailings at (4,0.8,+0.45)m. These are individually identified connections belonging to one connector area. The old prose's mixed heights are superseded by the shared bank grid.

Wastewater from both draining decks collects in a closed line to the settling box. The final outlet line drops into a low perimeter route clear of the stair approach before rising to the fixed south dock; the tank water surface provides static head. This low section would need flushing and maintenance in a real installation. There is no open water transport canal. Manual drive and product handling are illustrative, not a throughput calculation.

## Materials and model

No new texture sets were generated. Materials are reused from the approved workshop/tool assets and shared library. Changed brick surfaces use the established 0.24 UV/m projection with neutral Weathering so the brick scale matches existing modules. Source geometry remains editable, with distinct baskets, levers, elevator, gates, water and vessels. The exported GLB combines static objects by material/group to stay within the declared surface budget.

The wastewater approach, accessible crank, gearbox supports and shared brick UV scale were corrected after visual inspection. All product pipes are checked against frame posts, diagonal bracing and product supports. Pipe/vessel junctions use actual bores; draining boxes have drain openings. Screen decks use spaced bars.

## Validation and limits

Blender checks all three LOD envelopes, UV/Weathering presence, selected basket/lever-to-wall clearances and product pipe-to-frame intersections. These are selected rest-pose tests, not a proof of every contact. Godot imports the exported GLB, checks named groups and all five endpoint markers under four rotations, verifies bank spacing/heights and captures exterior, close-up, cutaway and LOD views. Runtime draw calls and scene frame times are recorded in REVIEW.md. Frame times include the scene and vsync, and are not isolated GPU timings.

This is a staged appearance review. It has no working animation, swept-motion validation, particle transport, column slot form or gameplay integration. Independent agent review and precise agent-token telemetry were unavailable; usage fields are null rather than zero.

## References

- [Cornish Mining World Heritage: dressing the ore](https://www.cornishmining.org.uk/about/mining-in-cornwall-and-west-devon/mining-processes/dressing-the-ore): historical hand and mechanised dressing context.
- [911 Metallurgist: jig plans and principle](https://www.911metallurgist.com/blog/gold-jig-plans/): screen/ragging, hutch and density separation principle.

The raised layout and hand screw distributor are adaptations for this asset's fixed footprint, endpoint heights and legibility; they do not reproduce one particular historical machine.
