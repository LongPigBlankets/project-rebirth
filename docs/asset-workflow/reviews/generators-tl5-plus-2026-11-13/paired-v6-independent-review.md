# Paired Generator G5/G6 — final independent Blender review

2026-11-13 · batch_design_review · exact paired v6 sources.

## Verdict

Ready for owner Blender review. No remaining critical or major findings in the scoped static geometry/contact/access review. All 3,498 checks pass: G5 has 547 checks per LOD and G6 has 619, each tested at near, medium and far. All six final front/reverse/top images were inspected and show complete modules with adequate framing.

The approved footprint is 10×8 m (5×4 tiles). Both packages retain one west mechanical input at (-5,1.05,-1), feeding an enclosed transverse distribution drive and two guarded parallel machine rows. G5 keeps compact PM exteriors with converter/control cabinets; G6 has distinct rear exciter housings, twin-fan banks and two supported maintenance rails over the rows. Segmented casings, lifting eyes, service fittings, closed piping, charcoal access and yellow hazard details make the larger paired assemblies more detailed without copying two complete disconnected modules.

## Verified physical evidence

Reopened saved editable meshes, refreshed all LOD transforms and checked actual triangles/BVH, containment, supported sole samples, body sweeps, reach rays and contact distances. The audit proves the scoped shaft overlaps and enclosed simplified bevel-blank contacts; bearing/guard/pedestal separation; distribution-case, radiator, pump, gauge and stair support joins; coolant and oil circuit endpoint chains; connected field/power trunking clear of G6 portal supports; fan mounts clear of rotating blade meshes; central 0.90 m aisle; stair stances and east ground/cabinet approach; and reachable normal controls/fill points. G6 trolley wheels, hangers and beam seats contact their intended supports.

The final repair batch closes the 190 mm distribution support gap, 10 mm radiator-foot gaps, guard-ring/pedestal intersections, disconnected gauge supports and sensing lines, oil circuit gaps, field/power route collisions and the G5 hot-header gap caused by the scaled casing inlet lying outside its narrower radiator. The last G5 hot-flow dogleg and redundant guard-ring removal pass exact final-source tests.

Two audit assumptions were corrected without relaxing tolerances: a rotating shaft must clear a stationary neck bore rather than touch it, and oil-filter transfer pipes join the can through actual cap hardware. Expansion-cap reach uses a collision-tested raised elbow with two 0.32 m links (unchanged 0.64 m total arm benchmark), rather than pretending a straight line through the vessel is a valid reach. Separate supported oil-filter service stances avoid the pressure-gauge obstruction.

## Scope and limits

This review does not certify thermal capacity, electromagnetic internals, synchronisation logic, equal torque division, structural ratings, gear tooth engagement under load or functioning animation. Internal bevel blanks communicate the enclosed torque topology, not a manufactured/rated tooth design. Moving groups remain articulated rest-pose organization. No full rotor extraction is claimed. Stair support/body/sole checks are not a gait simulation.

Strict source build/export and material-coverage reports passed and are included as coordinator evidence. Runtime contrast/ladder checks and installation are deferred; no installation took place. Historical single-machine v3 reviews remain valid only for their earlier sources and are superseded for the current enlarged design by this paired-v6 receipt.

## Exact final evidence

- **generator_g5**: `.asset-image/generators-tl5-plus-2026-11-13/builds/generator_g5-v6/generator_g5.blend`
  SHA256 `2a42c74325158e6c8cf80d4b8e21b8d4a5abe4b27fa82668315da3050cfc1060`.
- **generator_g6**: `.asset-image/generators-tl5-plus-2026-11-13/builds/generator_g6-v6/generator_g6.blend`
  SHA256 `71ec518e0e4064825d4f55f8e9bd885815a23682e16ff916a9332dff28994ba5`.

Builder SHA256 `75edaa6d82b56bba8fbe7a5f6dbc8465d65b853938b1fa86b2c5696aa67049ec`. All source, artifact, audit and inspected render hashes are recorded in `paired-v6-independent-review.json`.

Final G6 reverse view uses the complete, reinspected `generator_g6-paired-reverse-wide-iso.png`; its exact hash replaces the earlier reverse frame in the receipt. No geometry or audit changes were needed.
