# Tall Water Pump G1–G3 — independent geometry review

## Final geometry verdict — 2026-11-08

**Ready for owner review of the Blender sources and renders. No unresolved major geometry/access finding in the reviewed versions.** All **1,810 independent saved-source checks pass** (559 G1, 604 G2, 647 G3). Actual fixed near hardware fits the 4×4 m plot; all three reach at least 10 m. The final G3 pipe reroute clears the UV service operator without moving the audited stance or relaxing the test.

G1/G2 provenance refreshes are complete against the final shared family builder. Their final GLBs are byte-identical to the versions used for the inspected renders, and the exact final saved Blender sources pass repeated access audits. This is not an installation or runtime-preview verdict; runtime style/silhouette preview remains a later stage.

| Model | Reviewed source under `.asset-image/water-pumps-2026-11-08/builds/` | Height | Access checks | Near meshes |
| --- | --- | --- | --- | --- |
| pump | `pump-v6/pump.blend` | 10.50 m | 559/559 | 367 |
| pump_g2 | `pump_g2-v4/pump_g2.blend` | 11.00 m | 604/604 | 383 |
| pump_g3 | `pump_g3-v4/pump_g3.blend` | 10.98 m | 647/647 | 411 |

Source SHA-256:

- `pump-v6/pump.blend`: `f1e981c7b332c3257c5ce6da4319a6ac98997006e3fbb5a35254480f0f3062c8`
- `pump_g2-v4/pump_g2.blend`: `60c19e2f2923fb64411e254314f102d7c408b6ad1694d1da8f24fd5d09621ca0`
- `pump_g3-v4/pump_g3.blend`: `c9a79f82c2d8cf9e4bb72202bee64db3ee73d1dc1f0c8f72da604895af702c07`

The parent reports all three full build gates passing; independently read source reopen records, metrics, build receipts and audit results. Source reopen records preserve editable near/medium/far collections and packed textures. Motion is articulated in the saved source but assessed in its **rest pose**, not a full moving linkage collision simulation.

## Visual and mechanism evidence

Personally inspected the final `iso`, `ne`, `east` and `top` PNGs for each model under `.asset-image/water-pumps-2026-11-08/renders/final/{pump,pump_g2,pump_g3}/`, plus `details/g1-header-iso.png`, `details/g2-ground-iso.png` and `details/g3-rotor-iso.png`. The main iso views show the entire tower. East/top views are supplementary detail crops; NE captures show the whole model at smaller scale. Earlier family renders are superseded.

- **G1:** grounded dual levers and guided piston/force cylinder feed a supported pressure riser to the elevated atmospheric square planked header. Separate gravity downcomer ends at the open controlled trough spout; overflow is distinct. Pipe entries approach the header normally. The compact weather cover, planked walls and tongued landing boards restore the approved timber construction. The concept's impossible free waterfall/long suction-lift interpretation is absent.
- **G2:** grounded bore head/motor feeds the pressure fill main. Check is upstream of the sealed surge branch; the isolation wheel faces the external west standing position. Surge relief and charging fittings are real components on a reachable first-level manifold. High atmospheric header, gravity outlet, bore vent and relief/overflow drains remain separate. Ground public tap is reachable and open-ended.
- **G3:** process air and sealed regeneration legs remain separate, with hot/moist paths on opposite rotor-sector plenums and normal nozzle terminations. The honeycomb face now reads as desiccant media. Refrigerant piping is separate from water. Upper pan→trap→open air break→vented downpipe→lower air break→raw receiver→delivery pump→mineral cartridge→UV→east outlet is legible. The public tap branch is downstream of UV and now runs behind the service stances before reaching the supported spout between them.
- G2/G3 preserve the exact east outlet `(2,0.65,1)`; G1 remains port-free with hauled output. No gameplay, source-mode, worker, production or inventory changes are approved by this review.

## Person traversal and service reach

Audit `tools/blender/water_pump_access_audit.py` reopens each saved near source. It uses a 1.84 m tall, 0.50 m shoulder, 0.30 m deep body; triangle BVH intersection plus containment after an AABB broad phase; actual shoe support rays; sampled ascent, exit, walk and turn paths. Gates, handholds, rails, braces and pipes are all obstacles. No named obstacle is excluded to obtain a pass. Ground exterior operators explicitly stand on terrain; elevated operators require actual source floor support.

The shared bay is X[.55,1.95], with ladder centre X=.94 and alternate rung planes Z±1.45. A receiving floor stops at Z±1.25, leaving the body outside the floor during climbing. Through-exit centre is Z±1.05; the person jogs east to X1.65, walks around the next ladder, turns at X1.60/Z∓1.55, then steps to its approach at Z∓1.70. This is a continuous route rather than a collection of visually touching ladders. Actual through opening is approximately .675 m; cross rungs stop below receiving floors and handholds continue above them.

Levels: G1 .18→3.1→6.1→9.1 m; G2 .25→3.1→6.1→9.1 m; G3 .25→2.6→5.3→8.1 m. Service bridges at Z0 have matching inner-guard openings. Actual hardware reach, including an unobstructed reach-line check, covers G1/G2 header access, G2 surge manifold and all three G3 service levels. Some high maintenance fittings use explicitly recorded crouched poses; normal ground controls use standing poses.

Ground checks include both G1 lever grips and trough stopcock, G2/G3 public tap, G2 west isolation wheel and both G3 cartridge service caps. The G3 UV cap now has a clear standing body and .392 m arm reach. No claim is made that every possible maintenance operation, lifting task or articulation sweep is simulated. These are visual engineering and human-clearance checks, not structural, drinking-water, pressure-system or workplace-standards certification.

Audit script frozen SHA-256: `05b5e9928df1656ce61d177e9f585bd36edd42730052bdc8d291039255cf5d05`.

## Baseline findings — all closed in reviewed geometry

| ID | Severity | Original defect | Final correction/evidence |
| --- | --- | --- | --- |
| WP-A01 | Major | Ladder approach beyond opposite floor edge. | Inboard rung planes and deeper landings; sampled approach bodies and both soles pass. |
| WP-A02 | Major | Narrow bay required walking through next-flight rungs. | Wider bay and east bypass/turning pocket; actual-mesh route passes. |
| WP-A03 | Major | Parked gate blocked exit jog; first G2 bridge met continuous guard. | Gate parked at inner jamb X.56 and bridge guard opened; gates included in passing audit. |
| WP-P01 | Major | G3 regeneration legs met same rotor face with wrong nozzle normals. | Opposite front/rear sector plenums and Z-normal endpoints; source trace and renders agree. |
| WP-P02 | Major | G2 air space looked directly vented to drain; surge branch before check. | Actual relief/charging fittings; branch after check and before isolation; distinct relief drain. |
| WP-A04 | Major | G2 surge crown and G3 upper service door were beyond practical reach. | Reachable manifold and east-facing extended service hardware; actual handles, body support and arm lines pass. |
| WP-A05 | Major | G1 stopcock behind trough; G2 isolation faced into core. | South-reaching G1 control and west-facing G2 wheel; supported/exterior ground poses and reach pass. |
| WP-P03 | Major | Exposed outlet ends capped; cowl/funnels solid. | Open public spouts/cowl and hollow air-break funnels; source and close-up evidence inspected. |
| WP-V01 | Major | G1 broad solid timber construction; G3 rotor read as coarse fan. | Square planked header, compact lid and tongued floorboards; honeycomb media with sparse supports. |
| WP-C01 | Minor | Shared crossbearers extended to Z±2.010 m. | Hardware moved inboard; final actual fixed-hardware bounds pass without increased tolerance. |
| WP-A06 | Major | G3 v3 tap supply crossed the UV operator body. | G3 v4 branch moved to Z.34 behind polish-service bodies, supported spout X−.65 between them; same 647 checks now pass. |

First-source evidence remains historical: G1 v3 544 checks, G2 v1 594, G3 v1 632 each had a bounds failure and preceded added ground-service checks. Those versions and cropped initial renders do not establish final approval. The current geometry verdict uses the exact audited sources and final views listed above.
