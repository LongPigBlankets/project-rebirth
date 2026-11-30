# Gas Reactor G1–G3 final Blender appearance review

Verdict: **ready for owner review**. **0 open critical, 0 major, 0 minor findings** in this bounded final appearance/source review. This is approval to present Blender renders, not owner approval or installation acceptance. Godot runtime, terrain contrast, ladder/silhouette and promotion checks remain pending at the installation stage.

Reviewed versions: **G1 v6, G2 v5, G3 v6**.

## Findings

No remaining actionable defect identified in the inspected views and corrected source. The G2 side/detail view now makes both separated catalyst-transfer paths legible; this resolves the prior visibility concern without copying the concept's product/regenerator gas tee.

## Prior findings closure

| Earlier issue | Final status / evidence |
|---|---|
| Concept product/regenerator cross-connection | Fixed. G2 front/reverse and catalyst detail show separate product downcomer, flue and the two catalyst transfers; corrected named routes remain in final source. |
| Incorrect high concept connectors | Fixed in construction. Low boundary gas/liquid fittings and west heat receiver are visible in all grades; canonical contracts remain authoritative. |
| Ladder starts, exits and headroom | Fixed for reviewed volumes. All matching final saved sources pass six actual-mesh starting-stance/forward-exit checks each. G1 header stays north of the top walkway; black flights and low yellow rail caps remain visible. |
| G1 exchanger bypass / drain ambiguity | Fixed. Four-nozzle exchanger, separate hot/cold routes, distinct knockout inlet/outlet/drain and isolated hot-side drain remain in source; exchanger repositioning clears ground approach. |
| G1 hatch/manway/davit conflicts | Fixed. Feed enters separately from closed catalyst hatch, upper manway has a dome neck, and davit has mounting/brace geometry. Final front/reverse show the corrected arrangement. |
| G2 detached cooler fins and hidden transfer valves | Fixed. Fins sit on the actual product downcomer. East-side transfer lanes, valve bodies and flanges are visible in `gas_reactor_g2-catalyst-detail.png`. |
| G3 recuperator and support deficiencies | Fixed. Real four-nozzle recuperator with normal cold outlet, connected gantry mounts and grounded circulator are retained. Reverse view exposes the heat-recovery equipment. |
| G3 stage2 bypass / stage1 rod-axis suction | Fixed. Final source retains separate stage2 top inlet/front outlet, radial stage1 gas inlet, clear compressed-feed drop, recycle riser and connected loop discharge. Front view shows the two reciprocating stages. |
| Material/detail readability | Fixed for owner review. G1 now has dark textured riveted courses and brass instrument framing. G2 has cladding seams/fasteners, distinct valve hardware and local gauges. G3 has forged courses, stud collar, sensor rails, machinery and flange detail. All ladders are black. |

## Checks actually performed

Inspected all six complete studio views:

- `.asset-image/gas-reactors-2026-11-14/renders/g1-v6/gas_reactor_g1-front.png` and `gas_reactor_g1-reverse.png`.
- `.asset-image/gas-reactors-2026-11-14/renders/g2-v5/gas_reactor_g2-front.png` and `gas_reactor_g2-reverse.png`.
- `.asset-image/gas-reactors-2026-11-14/renders/g3-v6/gas_reactor_g3-front.png` and `gas_reactor_g3-reverse.png`.
- Additionally inspected `.asset-image/gas-reactors-2026-11-14/renders/g2-v5/gas_reactor_g2-catalyst-detail.png`.

Read `access-audit.json`, `source-check.json` and relevant `build-report.json` fields in the matching `builds/g1-v6`, `builds/g2-v5`, `builds/g3-v6` folders. All report six passing access checks, passed source checks and empty coverage-problem lists. Confirmed each final build provenance records the current `tools/blender/gas_reactor_builder.py` SHA-256. The independent reviewer did not rerun builds or render images.

The access audit is bounded to starting stances and forward exits; it is not a full navigation or process-safety certification. Hidden vessel internals and off-module basket maintenance remain intentionally outside this static asset scope. No Godot or installation result is claimed.

## Preserve

G1's dark riveted converter, brick receiver, brass instrumentation and low exchanger.
G2's unequal green/clad towers, visible independent catalyst loop and separate air/flue equipment.
G3's broad forged shell, restrained red stud collar, two compressor stages and cooling/separation package.
Consistent low game connectors, black access, forward ladder exits and restrained yellow accents.
The corrected circuits and mounts when responding to owner appearance feedback.

## Reopened 2026-11-15: owner-reported pipe junction defects

The earlier appearance closure is **superseded pending focused junction repair/re-review**. Source inspection of actual fillet construction reveals issues that intended route ordering and ladder stance tests did not validate. `candidate_kit.rounded_path()` trims each corner by the minimum of the requested bend distance and45% of adjacent segment lengths; a flange or branch placed at an original waypoint is therefore not necessarily on the actual straight pipe.

Concrete findings sent to the coordinator (builder not edited by reviewer):

- G2 regenerated catalyst inlet: .20m shell-to-elbow stub is trimmed.09m, so bend beginsX1.96 and flange atX1.98 lies in the bend. Use a protected straight radial nozzle/flange spool before filleting.
- G3 air-cooler hot inlet and trim-supply outlet are tangent Y-axis paths atZ1.30 beside the cooler's Z1.31 face. Replace with normal Z-axis header nozzles, positive shell insertion and elbows outside the straight nozzle spools.
- Catalyst slide-valve bodies are world-axis boxes intersected by diagonal flow paths. Orient body and axial collars to each actual segment tangent; keep actuator perpendicular to that axis.
- G1 relief descent atX1.65/Z-.75 coincides with converter skin and cuts course rings. Move outside the full ring envelope, not just nominal shell OD.
- G3 relief descent atX1.80/Z-.50 intersects closure flange (edgeX1.87). Reroute outside flange and gantry-mount volumes.
- G3 Feed_Compressed and Loop_Recycle bottom lines are .128m apart; their r.0775 automatic flange discs at overlapping axial stations nearX1.185/1.20 intersect despite r.05 tubes clearing. Separate lanes or stagger complete flange volumes.

A proposed G2 regenerated catalyst lane atX2.30 also requires changing the existing low product run atX2.40/Y2.50: the proposed lower catalyst bend atY2.60 would intersect it nearZ-.70. This is a repair-design warning, not a claim about the previous saved mesh.

Required closure: inspect actual normal nozzle/spool attachment, preserved straight stub lengths, oriented flange/valve axes, branch junctions on real straight segments, and complete pipe-plus-collar separation in rebuilt sources/renders. Named circuits and intended waypoint coincidence alone are insufficient evidence.
