# Gas Reactor focused pipe-junction review — 2026-11-15

Verdict: **ready for owner pipe-junction appearance review** for G1 final-v1, G2 final-v2 and G3 final-v3. **0 remaining critical or major findings in this focused scope.** PJ-01, PJ-02 and PJ-03 are closed. This supersedes the earlier junction verdicts; it does not grant installation or whole-plant engineering acceptance.

Reviewed current source and saved metadata/audit results: `.asset-image/gas-reactors-2026-11-15/builds/g1-v9`, `g2-v8`, `g3-v10`.

## Historical findings — closed in final-v1

| ID | Severity | Evidence | Required correction |
|---|---|---|---|
| PJ-01 | Major | G1 Hot_IsolatedExchangerDrain ends(2,.65,2.40), while Liquid_Drain's rounded elbow at(2,.65,2.35) extends throughZ2.4625. The named intended tee is excluded from unexpected-route intersection testing. | Connect the branch on an actual straight header segment, e.g.(2,.65,2.58), after the elbow and before the port. Verify positive intended-tee contact separately; an exemption from collision testing does not establish that connection. |
| PJ-02 | Major | `candidate_kit.py::rounded_path` reduces fillet trim to45% of neighbouring segment length regardless of tube radius. At a90° corner its minimum centreline curvature radius is trim/√2. G2 regenerated first corner: trim.1035 → radius.0732 for tube radius.17. G2 reactor-head first corner: trim.0495 → radius.035 for tube radius.11. G3 hot-outlet .05m X jog: radius.0159 for tube radius.07. | Remove short unnecessary doglegs; allocate enough straight run and elbow space to keep the inner bend radius positive. Do not merely add straight nozzle spools while retaining self-pinching bends immediately beyond them. Add a curvature-aware gate or an explicit elbow component that cannot silently shrink below its tube radius, then inspect revised elbows. |

Analytical audit results: `.asset-image/batches/modules-1/gas_reactor/reviewer-scratch/bend-radius-results.json`; repeatable script `bend_radius_audit.py` alongside it. Current saved routes contain13/15/14 flagged corners for G1/G2/G3 respectively (pipe radius≥.04m, handles/rods excluded). The JSON provides each route, original corner coordinate, radius, trim and angle. This flags inner-wall folding risk in the mathematical quadratic sweep; it is **not** a claim that a mesh self-intersection tool was run.

## Earlier source-stage junction concerns: historical status

| Concern | Current status and evidence |
|---|---|
| Catalyst flange on an elbow | Protected axial `SOCKETS` spools and paired flanges are implemented. G2 first regenerated flange is outside the fillet now; PJ-02 concerns the remaining tight elbow itself. |
| Cooler connections tangent to a face | Fixed in source. G3 hot inlet and trim-supply outlet use normal Z-axis cooler sockets, with inserted seats, paired flanges and axial route departures. |
| Valve body orientation | Fixed in source. Catalyst body and end collars rotate with the actual diagonal path; X-axis actuator remains perpendicular. |
| Relief pipes in vessel rings/flange | Fixed at named locations. G1 descends atX1.78; G3 usesX1.98/Z-.85 outside closure/gantry envelope. |
| G3 ground-line flanges intersect | Original close parallel lanes removed: compressed feed is atY.85 with outerX2.90 run; recycle is low atY.32/Z2.65. No claim is made that the route-only BVH test includes every flange object. |
| Proposed G2 catalyst/product crossing | Corrected route design. Low product run isY1.95 below the new catalyst lanes, then independently rises toward its knockout nozzle. |
| Unprotected shell endpoint caps | Explicit inserted seats/nozzle necks now cover the principal previously problematic equipment junctions. Actual neck-shell overlap reports pass for the registered connections. |

## Initial re-review checks and limits — historical

Read `tools/blender/gas_reactor_builder.py`, `candidate_kit.py::rounded_path/pipe/lean_tube`, `.asset-image/gas-reactors-2026-11-15/junction_audit.py`, and the matching saved route/junction/access audit JSONs. All three current junction reports pass registered neck-shell overlap and straight-flange length checks, and report no unexpected selected process-route mesh intersections. All three access reports pass. The existing audit excludes intended tee pairs and does not include every `Detail_*` flange in its route trees; its success must be described with those bounds.

The independent reviewer ran only the read-only metadata curvature calculation in this pass. No builder was edited, no geometry was rebuilt, no image was generated, and no new Blender process was launched. New studio views were not yet available at initial re-review. Final render closure and Godot/promotion acceptance remain separate.

## Preserve

Explicit shell seats, normal spools and paired flange faces.
Independent catalyst/product/air/flue circuits and the readable east-side transfers.
Corrected relief lanes and clear ladder approaches.
Owner-approved materials, grade silhouettes and static scope.

## Final-v1 re-review

Inspected all nine actual final-v1 images: front, reverse and junction-detail for each grade under `.asset-image/gas-reactors-2026-11-15/renders/g{1,2,3}-final-v1/`. Read matching saved engineering-layout, junction-audit and access-audit reports. The principal nozzle joins now read as seated straight necks with paired axial flange faces. G3 cooler connections enter normally; G2 valve bodies follow their inclined pipe axes. Visible primary bends no longer exhibit the former pinched/folded appearance.

PJ-01 is closed: the intended drain connection now has a positive actual-mesh tee-contact check. PJ-02 is closed: the family-local circular sweep enforces centreline radius at least 1.50 times tube radius and asserts sufficient adjacent segment space instead of silently shrinking. Actual sweep/elbow records confirm the bound. The minimum recorded straight terminal length is 0.055 m measured from the declared flange plane; this is not a claim of 0.055 m beyond the outer flange face.

Matching junction reports pass 12/12/21 registered equipment connections for G1/G2/G3, positive intended tees including nozzle spools, and selected pipe/flange envelope separation. All matching access reports pass. These tests do not cover arbitrary structural obstacles. That limit is consequential below.

### PJ-03 — Major in final-v1; closed in final-v2 below

The final G2 detail view leaves the final regenerated nozzle partly occluded by the front diagonal. A focused read-only Blender BVH check confirms real mesh intersections, not just perspective: `Catalyst_Regenerated` intersects `ReactorFrame_Brace`; `Detail_Catalyst_Regenerated_FlangeA`, `FlangeB`, gasket and a bolt intersect `ReactorFrame_Column`. Evidence: `.asset-image/batches/modules-1/gas_reactor/reviewer-scratch/g2-frame-junction-final-v1.json`, repeatable script `g2_frame_junction_audit.py` alongside it. The script loaded the saved final-v1 near mesh and checked the regenerated pipe, its nozzle/flanges and feed riser against all ReactorFrame meshes. It did not rebuild or modify the asset.

Concrete repair: move the transverse approach from Z−0.20 to Z+0.10 at Y2.70 to clear the front column with the complete flange envelope, retaining the normal final approach toward the existing nozzle tip Z−0.55. Replace the single conflicting front diagonal with a supported clear opening or knee-brace arrangement around the nozzle corridor; preserve the vessel legs and remaining bracing. Recheck the actual mesh after repair rather than treating the suggested coordinates as proven.

No other actionable visible junction finding was identified in these nine views. G1/G3 are ready for owner junction-appearance review within this bounded scope. G2 closure remains pending PJ-03. Godot/runtime/promotion checks and installation approval remain separate; this is not whole-plant or pressure-equipment certification.

## G2 final-v2 closure

PJ-03 is closed by saved-source evidence. The regenerated transverse run now uses Z+0.10; the conflicting full front diagonal was replaced by lower/upper portal ties and high knee braces, retaining all four columns and the other three diagonals. The matching `builds/g2-final-v2/frame-junction-audit.json` reports no intersections using the same reviewer script that found PJ-03. Matching junction and access reports pass. The completed build report has no coverage problems and its recorded builder hash matched the source reviewed at this step. Final-v2 front and reverse renders show the opened nozzle bay and retained support structure.

G3 final-v2 is not accepted as a strict build: its coverage log still reports accent0.0288 below0.03 and no completed build report. This is a build-gate issue, not a new pipe junction finding. A further coordinator correction is pending; final reviewed version list and verdict will be updated after its report and replacement render inspection.

## Final bounded closure

Stable reviewed versions are G1 `g1-final-v1`, G2 `g2-final-v2`, G3 `g3-final-v3`, with build/audit evidence beneath `.asset-image/gas-reactors-2026-11-15/builds/` and corresponding views beneath `renders/`. G2 final-v2 front, reverse and junction-detail were inspected; the repaired portal keeps the regenerated branch and flange clear, corroborated by the empty actual-mesh frame intersection result.

G3 final-v3 restores the original red collar and enlarges the existing grey trim-cooling enclosure, retaining its footprint and nozzle-face positions. Its completed build report exists, reports `coverage_problems: []`, and records the exact current builder hash. Matching junction/access reports pass. Its final front, reverse and junction-detail images were inspected and show the functional enclosure change without a new visible junction defect. Earlier G3 final-v1/v2 incomplete wrapper outcomes are superseded, not counted as successful strict builds.

All registered equipment necks overlap their targets; selected independent process pipes and their flange envelopes are separate; intended tees positively contact; actual primary circular elbow radii remain at least1.50×tube radius. These bounded checks do not certify hidden bores, arbitrary plant clearances, pressure suitability or process operation. Godot/promotion tests and owner installation approval remain separate.
