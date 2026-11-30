# Joining G3/G4 independent design review

Reviewer: /root/joining_g1_review; author: /root. 19 November 2026.

Verdict: **ready for owner review** on final v7. All D01–D05 and S01–S10 findings are closed. Earlier findings and intermediate statuses below are retained as an audit trail, superseded by the final v7 result.

| ID | Severity | Lens | Evidence | Required correction / status |
|---|---|---|---|---|
| D01 | Major | G3 mechanism | G3 brief, Welding positioner and PositionerFaceplate motion:135° tilt while the shell is held by a fixed-axis tailstock. | Do not tilt while tailstock is engaged. Author's proposed horizontal supported pose with no tailstock/tilt cycle claim **resolves this at design stage**. Keep separate spindle and tailstock mechanics. |
| D02 | Major | G3 access/port | Author's proposed basketx2.7..3.5,z−0.95..−0.15 with ladderx3.1,z−0.15; current assembly_out is east[3,1], y0.8 on the z0 line. A roughly0.8m-wide outfeed occupies z−0.4..0.4. | Relocate ladder to the basket's north face or another clear side outside the outfeed; align landing opening to that face and keep a usable approach to its foot. |
| D03 | Major | G4 robot reach/door | Author's proposed robot base(−2.9,+1.65), reach2.5m, load-car centre(−1.25,−0.35): plan reach2.59m already exceeds reach before height. Parked door atz+0.85,x≈−2.33..−0.17 also lies between them. | Retract car farther west for loading, e.g centrex−2.65 (1.2m car spans−3.25..−2.05 within proposed rails), giving about2.02m plan reach around door's west edge; or revise base/door geometry and demonstrate equivalent clear reach. Keep all actual pickup/drop targets inside reach. |
| D04 | Major | Grade progression | Installed `art_source/joining/joining_g2_metrics.json`: hero4.5799999m. Author proposes G3 hero≈5.6m and G4≈7.2m. Existing25% growth target implies G3≥5.725m. | Give the actual connected positioner/column foundation or rail assembly at least≈5.75m measured extent, with margin; G4 must then exceed≈7.1875m. Do not count unrelated scenery as hero. Verify final measured extent. |
| D05 | Minor | G4 hinge geometry | Proposed hinge(−0.15,z+0.85), closed door centrez−0.35 gives1.20m hinge-centre distance. A90° west park then has centrex−1.35, not proposed−1.25. | Derive open door and support arm by transforming the actual closed pose about its hinge. A different linkage is acceptable if explicitly connected; do not independently place an open disc that cannot close. |

## Build criteria from the approved concepts

- G3: keep the tall column/boom, separate headstock/tailstock, actual workpiece and screened hand-welding bay. Use butt-joint seams instead of the concept's rivet rows. The wire/flux head meets the seam; no exposed lightning effect for submerged arc. Add a real shell end spider/chuck interface: proposed shell startsx−1.35 while headstock isx−1.95, so this gap must be bridged by connected workholding. Motor-generator leads and work-return braid remain internal.
- G3: do not place free-standing oven/hopper/rack loads on decorative upper conveyor rails as the concept appears to. Support them on independent legs/platforms and retain the upper material lane's loading envelope. Make the overhead hood arms and boom mechanically independent and collision-free in the shown pose. Reserve the oven door/loading approach and hand-bay entry before placing screens and generators.
- G4: reserve chamber bore, fully retracted load car, door sweep and robot envelope first; then fit auxiliaries into the remaining8×6m footprint. Operator-served clean/bake staging is acceptable and avoids falsely claiming the robot serves the entire pad. Keep cabinet service faces and human routes usable.
- G4: trace the chamber quench outlet through exchanger/blower and supported riser back to a second real nozzle. Keep this closed recirculating gas circuit separate from vacuum manifold/foreline and filtered pump exhaust. Water jacket/exchanger utilities need visible connected internal service hardware, not open-ended decorative pipes.
- G4: preserve horizontal open chamber, load basket/hot-zone layers and pumping train to distinguish it from Press G4. Use one lit stack-light state, restrained orange and one small recipe panel. An open-door display pose must not be presented as an active vacuum/quench cycle.
- Both grades: exact current ports are heat north[0,0] at1.05m; exhaust **east**[3,0] at3.20m; assembly east[3,1] at0.80m; scrap south[3,2] at0.80m; west bank slots0/2. Earlier concept north-exhaust prose is superseded. No new external electricity connector.
- Both grades: elevated scrap collection must descend to the0.80m mouth; do not repeat floor-level collection rising to the outlet. Update candidate static placeholders only to the articulated source groups actually authored, preserving honest posed-only scope.

## Checks performed

Read the modules-1 reviewer protocol, G3/G4 concept briefs, `concept-review.json`, authoritative G3/G4 component placements/circuits/moving-group descriptions in `batches/modules-2/briefs/forming_a.json`, current candidate ports/budgets, and installed G2 hero metrics. Viewed both `.asset-image/joining-2026-11-18/concepts/joining_g{3,4}-v1.png` concepts. Analytically checked proposed ladder/outfeed overlap, robot distance and hinge transform. No builder, render, test, git or installation process run; only this review file written.

G3 has10 physical component groups atTL3; G4 has11 atTL5. Both counts are appropriate; G4's vacuum, quench and automation assemblies earn the extra group. No padded groups. The approved equipment/process identities and detail density should be preserved while resolving these clearances. Awaiting staged source and renders for substantive final review.

## Source and staged-render review

Read `tools/blender/joining_modern.py`, `joining_g4.py`, and relevant `candidate_kit.py` helpers. Viewed mechanism, top and reverse renders under `.asset-image/joining-2026-11-19/renders/g3-v3` and `g4-v2`. These establish convincing, distinct process identities and detailed secondary stations. The following local contact defects need closure; they do not require redesigning the approved compositions.

| ID | Severity | Evidence / consequence | Correction and re-review status |
|---|---|---|---|
| S01 | Major | G3 ArcHeadSlide ends x−0.57 but original boom/rails end −0.48/−0.49: slide floats 8–9 cm beyond its support. | Source now extends boom/rails to 3.5 m. **Source corrected; await final render.** |
| S02 | Major | Original SAW fume hood shares x−0.75,z0.15,y2.60–2.85 with wire feeder/flux hopper, producing intersecting hoods. Offset hood at x0.10,z0.65 still has a horizontal branch at y2.95 crossing the boom/guide rails at z−0.65. | Offset hood is correct; also raise its horizontal branch above boom/guide rails before descending. **Open follow-up sent.** |
| S03 | Major | Tailstock quill floats 6 cm above taper; handwheel hub has an 11 cm unsupported shaft gap; end spider begins 1.75 cm beyond shell and is smaller than its bore. | Bearing seat, connecting shaft and seated x0.85/r0.555 spider now authored. **Source corrected; await final render.** |
| S04 | Major | Three G3 generator bodies bottom at 0.61 above trolley top 0.53. Shared scrap supports all top at 1.00 despite sloping floor ≈1.187/0.861. | Generator feet added; slope-matched supports authored. Final support caps should meet the actual thin chute floor, not leave its 2 cm undersurface offset empty. **Source substantially corrected; inspect final contacts.** |
| S05 | Major | G4 cold-loop riser x1.65,z−2.12 intersects exhaust header y3.20,z−2.42 (0.30 separation versus combined radius0.34); support post also crosses header. | Loop moved to z−1.50 with support z−1.77. Remove left y1.55 clamp/standoff: left pipe only exists above y2.95, and this low clamp intrudes chamber. **Main crossing corrected; low-clamp follow-up open.** |
| S06 | Major | G4 basket lift cable ends at an empty basket centre; upper rails and lower grid lack vertical ties. | Lifting crossbar and basket ties added. **Source corrected; await final render.** |
| S07 | Major | G4 Roots pump hangs >0.30 m above skid; diffusion/backing/blower also lack seated feet. Oil-mist filter bottom1.235 is disconnected from pump housing top1.07. | Pump feet/saddles and discharge spool added. **Source corrected; await final render.** |
| S08 | Major | G4 door hinge seats' nearest YZ corners are radius1.224 from mouth centre, outside flange radius1.18: hinge mast lacks an actual flange load path. Riser feet were offset0.27 m from posts. | Hinge gussets and correctly positioned riser feet added. **Source corrected; await final render.** |
| S09 | Minor | G4 stack uses emissive teal, amber and red, despite claiming a single lit state; v2 reverse visibly lights all three. | Use opaque inactive amber/red lenses. **Open.** |
| S10 | Minor | G3 identical positioner rails authored twice inside concrete-block loop; shared oven door has no hinge leaf bridging door to hinge pin. | Move rails outside duplicate loop; add connected hinge leaves. **Open.** |

Design findings D01–D05 are resolved in the authored layout: horizontal supported G3 pose without a claimed tilt cycle; north ladder with aligned opening and no outfeed conflict; fully retracted G4 car at x−2.78 and west robot approach; real 5.78/7.34 m process rails; geometrically consistent x−1.35 open door centre. Final metrics still require the normal runtime check. Car/chamber loading levels and discrete vacuum, exhaust, gas-charge and quench routes were traced; no additional external connector is invented. Operator-served clean/bake station and the open, isolated G4 display pose remain explicit.

No certification of complete animation, pressure operation, safety guarding or production mechanics is implied. Review is for coherent posed asset geometry and detail. No builds, tests, git or installation actions were run by this reviewer.

### V5 re-review

Viewed both v5 front, mechanism and reverse renders and re-read repaired source. **S01, S02, S03, S05, S07, S08, S09 and S10 closed**: connected boom slide/workholding and generator mountings read clearly; raised hood branch clears boom; quench/exhaust remain separate with appropriate clamps; pump feet and filter spool are seated; door hinge and riser load paths are continuous; only teal stack lens is lit; duplicate rails and oven hinge gap are corrected. No additional major geometry blocker found. The distinct tall-column G3 and horizontal-chamber G4 compositions preserve the approved concept identities and provide appropriate detailed process equipment.

S04 awaits the already planned 2 cm chute cap plates. S06's lifting crossbar/upper ties are corrected; add bottom perimeter rails at y1.27,z−2.40/−1.84 so bottom grid bars actually join corner uprights, including sparse LODs. Two minor presentation/contact follow-ups sent: lower or tab the oven lifting eyes (bottom2.095 versus roof2.05/2.07), and widen G4 front camera framing to include the stack-light cap. These are scheduled for v6, not grounds for layout redesign.

Read `runtime-v5/preview-report.json`: overall passed, 36 contract + 1275 candidate + 23 legibility + 38 ladder checks, all zero failures. These are author-run results read by this reviewer, not independently executed tests. Final verdict awaits the small v6 contact patch and final framing.

### Final V7 closure

Inspected both final v7 front, reverse and mechanism renders, and the final source contact changes. Chute cap plates meet the sloping floor; clean-basket bottom rails connect grid and uprights; oven lifting eyes at y2.11 overlap their roof seats. **S04 and S06 closed**, together with the minor lifting-eye/framing follow-ups. Final full-asset framing includes the G4 stack-light cap. No remaining critical or major issue identified in the reviewed posed geometry. Existing pipe/ladder corrections and concept detail are retained; no further polish pass requested.

Read `.asset-image/joining-2026-11-19/runtime-v7/preview-report.json`: **passed true**, 36 contract + 1275 candidate + 23 legibility + 38 ladder checks = **1372 passed, zero failures**. Final evidence is the v7 builders, these author-run test results, and `renders/g3-v7` / `renders/g4-v7`. Review approves presentation to the owner; it does not install assets or replace the owner's appearance approval.
